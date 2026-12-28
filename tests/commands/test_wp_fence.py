"""The production-write fence on a work package (RO-14 act 4, GHI #1206).

A control that holds at launch must hold at re-entry. The fence has to refuse a
blocked, accepted or stopped package, or `gz wp dispatch` refusing it is a
sentence: an agent would simply write the code without a dispatch. Operator
ruling 2026-11-01, by selection: "Fence on the WP surface (Recommended)".

The generated hook runs as a real process here, because a hook whose import or
ordering is wrong fails open silently.
"""

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import override
from unittest import mock

from gzkit.cli import main
from gzkit.hooks import guards
from gzkit.hooks.scripts.routing import _pipeline_gate_script
from gzkit.pipeline_stage_fence import pinned_write_refusal
from gzkit.work_package_fence import (
    FencedPackage,
    fenced_packages,
    work_package_write_message,
)
from tests.commands.common import CliRunner, _quick_init
from tests.governance.test_catalog import seat_starts
from tests.mx.held import open_marker
from tests.test_order_ledger import _raised
from tests.test_stop_record import decision_owed

_PACKAGE = "WP-0001-loop"
#: Today's block, the operator's decision owed (RP-12 ruling 206).
_STOP = ("--trigger", "operator-decision")
_OTHER = "WP-0002-other"
_SOURCE = "src/gzkit/example.py"
_TEST = "tests/test_example.py"
_BOTH_STAGED = f"M\t{_SOURCE}\nM\t{_TEST}\n"
_REQ = "REQ-0007-carry"
_OUTCOME = {
    "id": "OUT-0011-ses1-1",
    "code": "SES1.1",
    "capability": "SES1",
    "source": {"door": "operator", "record": "2026-12-18T09:00:00.000000+00:00"},
    "modules": ["src/"],
    "specification": None,
    "statement": "s",
    "owner": "o",
    "user_facing": False,
    "governed_by": [],
    "depends_on": [],
    "feature": None,
    "retired": False,
}
_CATALOG_REQ = {
    "id": _REQ,
    "specialization": "catalog",
    "member_of": "OUT-0011-ses1-1",
    "statement": "The package carries its frozen requirement.",
    "criteria": [{"state_or_input": "i", "required_outcome": "o", "evidence": "e"}],
    "kind": "BEHAVIOR",
    "revision": 2,
    "derives_from": [],
    "applies_to": [],
    "significant": False,
    "decided_by": None,
}


def _record(package: str) -> dict[str, object]:
    """A work package: a repair package's run is its orders' (RP-12 ruling 44)."""
    return {
        "id": package,
        "kind": "work",
        "outcome": "OUT-0011-ses1-1",
        "issues": [],
        "lane": None,
        "modules": [],
        "initial_conditions": "NA",
        "procedure": "NA",
        "test_and_inspection": "NA",
        "system_restoration": "NA",
        "oqe": [],
        "alterations": [],
        "departures": [],
    }


def _seed_store() -> None:
    catalog = Path("data") / "catalog"
    catalog.mkdir(parents=True, exist_ok=True)
    for kind, entries in (
        ("families", []),
        (
            "capabilities",
            [
                {
                    "code": "SES1",
                    "family": "SES",
                    "name": "Session resume",
                    "scope": "One.",
                    "retired": False,
                }
            ],
        ),
        ("outcomes", [_OUTCOME]),
        ("reqs", [_CATALOG_REQ]),
        ("externals", []),
        ("work_packages", [_record(_PACKAGE), _record(_OTHER)]),
        ("orders", []),
        ("return_to_service", []),
    ):
        text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
        (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
    seat_starts(Path.cwd())


def _seat_frozen_order(modules: list[str]) -> None:
    """Seat a frozen order's row: the fence reads the ledger alone (RP-12 ruling 116)."""
    row = {
        "schema": "gzkit.ledger.v1",
        "event": "order_transitioned",
        "id": "RO-0001-fix",
        "ts": "2026-11-18T00:00:00+00:00",
        "order": "RO-0001-fix",
        "work_package": "RP-0009-repair",
        "from_state": "opened",
        "to_state": "frozen",
        "evidence": "seated",
        "modules": modules,
    }
    with Path(".gzkit/ledger.jsonl").open("a", encoding="utf-8") as ledger:
        ledger.write(json.dumps(row) + "\n")


class _FenceCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        # Acceptance is not this suite's subject: tests/commands/test_wp_acceptance.py is.
        gate = mock.patch("gzkit.commands.wp.acceptance_blockers", return_value=[])
        gate.start()
        self.addCleanup(gate.stop)
        # Nor is the footprint: tests/commands/test_wp_airlock.py is, in a real repository.
        scope = mock.patch("gzkit.commands.wp.footprint_refusal", return_value=None)
        scope.start()
        self.addCleanup(scope.stop)
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _seed_store()

    def _wp(self, *args: str) -> None:
        result = self.runner.invoke(main, ["wp", *args])
        self.assertEqual(result.exit_code, 0, msg=result.output)

    def _commence(self, package: str = _PACKAGE) -> None:
        self._wp("initiate", package, "--operator-text", "go")
        self._wp(
            "freeze", package, "--risk-note", "r", "--review-receipt", "v", "--evidence", "e",
            "--baseline", f"{_REQ}@2",
        )  # fmt: skip
        self._wp("commence", package, "--evidence", "e")

    def _block(self) -> None:
        self._wp(
            "block",
            _PACKAGE,
            "--trigger",
            "operator-decision",
            "--reason",
            "stuck",
            "--next-action",
            "rule",
        )

    def _unblock(self) -> None:
        self._wp("unblock", _PACKAGE, "--operator-text", "go on", "--attestor", "g0")

    def _accept(self) -> None:
        self._wp("accept", _PACKAGE, "--evidence", "e")

    def _close(self) -> None:
        self._wp(
            "close", _PACKAGE, "--decision", "proceed", "--attestor", "g0",
            "--residual-risk", "none", "--evidence", "e",
        )  # fmt: skip

    def _reasons(self) -> dict[str, str]:
        return {fence.work_package: fence.reason for fence in fenced_packages(Path())}


class TestWhoIsFenced(_FenceCase):
    def test_a_commenced_package_is_not_fenced(self) -> None:
        self._commence()
        self.assertEqual(self._reasons(), {})

    def test_a_blocked_package_is_fenced_until_the_operator_clears_it(self) -> None:
        self._commence()
        self._block()
        self.assertEqual(self._reasons(), {_PACKAGE: "blocked"})
        self._unblock()
        self.assertEqual(self._reasons(), {})

    def test_a_block_before_commencement_fences_too(self) -> None:
        self._wp("initiate", _PACKAGE, "--operator-text", "go")
        self._block()
        self.assertEqual(self._reasons(), {_PACKAGE: "blocked"})

    def test_an_accepted_package_is_fenced_until_it_closes(self) -> None:
        self._commence()
        self._accept()
        self.assertEqual(self._reasons(), {_PACKAGE: "accepted"})
        self._close()
        self.assertEqual(self._reasons(), {})

    def test_one_blocked_package_fences_beside_a_working_one(self) -> None:
        self._commence()
        self._commence(_OTHER)
        self._block()
        self.assertEqual(self._reasons(), {_PACKAGE: "blocked"})

    def test_a_damaged_catalog_lifts_no_block(self) -> None:
        self._commence()
        self._block()
        Path("data/catalog/work_packages.json").write_text("{", encoding="utf-8")
        self.assertEqual(self._reasons(), {_PACKAGE: "blocked"})

    def test_an_unreadable_ledger_fences_the_tree(self) -> None:
        self._commence()
        with Path(".gzkit/ledger.jsonl").open("a", encoding="utf-8") as ledger:
            ledger.write("{not a row\n{}\n")
        self.assertEqual(set(self._reasons().values()), {"unreadable"})

    def test_a_transition_row_missing_its_state_fences_the_tree(self) -> None:
        row = {"schema": "gzkit.ledger.v1", "event": "work_package_transitioned"}
        row |= {"id": _PACKAGE, "ts": "2026-11-01T00:00:00+00:00", "work_package": _PACKAGE}
        with Path(".gzkit/ledger.jsonl").open("a", encoding="utf-8") as ledger:
            ledger.write(json.dumps(row) + "\n")
        self.assertEqual(set(self._reasons().values()), {"unreadable"})

    def test_a_missing_ledger_is_a_project_with_no_package(self) -> None:
        Path(".gzkit/ledger.jsonl").unlink()
        self.assertEqual(self._reasons(), {})

    def test_a_torn_final_line_does_not_fence_a_healthy_tree(self) -> None:
        self._commence()
        with Path(".gzkit/ledger.jsonl").open("a", encoding="utf-8") as ledger:
            ledger.write('{"schema": "gzkit.le')
        self.assertEqual(self._reasons(), {})

    def test_a_project_with_no_package_fences_nothing(self) -> None:
        self.assertEqual(self._reasons(), {})


class TestTheExits(_FenceCase):
    """The states `gz wp dispatch` refuses after, or without, a block."""

    def _to_the_bound(self) -> None:
        self._commence()
        self._dispatch("Implementer")
        self._dispatch("SpecReviewer")
        self._dispatch("Implementer")
        self._dispatch("Implementer")

    def _dispatch(self, role: str) -> None:
        self._wp("dispatch", _PACKAGE, "--role", role, "--model", "m", "--req", _REQ)

    def _exit(self, name: str) -> None:
        self._block()
        self._wp("unblock", _PACKAGE, "--operator-text", name, "--attestor", "g0", "--exit", name)

    def _refused(self) -> bool:
        args = ["wp", "dispatch", _PACKAGE, "--role", "Implementer", "--model", "m"]
        return self.runner.invoke(main, [*args, "--req", _REQ]).exit_code != 0

    def test_the_last_admitted_cycle_is_not_fenced(self) -> None:
        self._to_the_bound()
        self.assertTrue(self._refused())
        self.assertEqual(self._reasons(), {})

    def test_terminate_fences_until_the_package_closes(self) -> None:
        self._to_the_bound()
        self._exit("terminate")
        self.assertTrue(self._refused())
        self.assertEqual(self._reasons(), {_PACKAGE: "stopped"})
        self._accept()
        self.assertEqual(self._reasons(), {_PACKAGE: "accepted"})
        self._close()
        self.assertEqual(self._reasons(), {})

    def test_a_hold_leaves_the_package_open(self) -> None:
        self._to_the_bound()
        self._exit("hold")
        self.assertEqual(self._reasons(), {})

    def test_an_accepted_package_refuses_a_block_and_keeps_its_fence(self) -> None:
        """RP-12 ruling 69: an accepted run takes no block; ruling 58 still fences it."""
        self._commence()
        self._accept()
        result = self.runner.invoke(
            main, ["wp", "block", _PACKAGE, *_STOP, "--reason", "stuck", "--next-action", "rule"]
        )
        self.assertEqual(result.exit_code, 3, msg=result.output)
        self.assertEqual(self._reasons(), {_PACKAGE: "accepted"})


class TestTheRecoveryProse(unittest.TestCase):
    """Each refusal gives the next step with the flags its verb requires."""

    def _refusal(self, reason: str) -> str:
        held = [decision_owed(_PACKAGE)] if reason == "blocked" else []
        fence = FencedPackage.model_validate(
            {"work_package": _PACKAGE, "reason": reason, "held_by": held}
        )
        return work_package_write_message(fence, _SOURCE)

    def test_each_reason_names_a_runnable_recovery(self) -> None:
        for reason, *needed in (
            ("blocked", f"gz wp unblock {_PACKAGE}", "--operator-text", "--attestor", "--exit"),
            ("accepted", f"gz wp close {_PACKAGE}", "--decision", "--attestor", "--residual-risk"),
            ("stopped", f"gz wp accept {_PACKAGE}", "--evidence", f"gz wp close {_PACKAGE}"),
            ("unreadable", "gz validate --ledger"),
        ):
            with self.subTest(reason=reason):
                message = self._refusal(reason)
                self.assertIn(_SOURCE, message)
                for text in needed:
                    self.assertIn(text, message)


class TestTheCommitGuard(_FenceCase):
    """The arm no tool choice evades: it reads the staged diff."""

    def _guard(self, staged: str = _BOTH_STAGED) -> int:
        """Run the guard over a staged diff, asserting it answers and never crashes.

        Returns:
            The guard's exit code.

        """
        codes: list[int] = []
        with mock.patch.object(guards, "_run_git", return_value=staged):
            crash = _raised(
                lambda: codes.append(guards.forbid_post_authoring_src_commits(Path.cwd()))
            )
        self.assertIsNone(crash)  # RP-12 ruling 156: a crash fails here, never errors
        return codes[0]

    def test_a_blocked_package_refuses_a_production_commit(self) -> None:
        self._commence()
        self._block()
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(self._guard(), 1)
        self.assertIn(_SOURCE, printed.getvalue())
        self.assertIn(f"{_PACKAGE} is blocked", printed.getvalue())
        self.assertIn(f"gz wp unblock {_PACKAGE}", printed.getvalue())

    def test_a_rename_into_production_is_refused(self) -> None:
        self._commence()
        self._block()
        self.assertEqual(self._guard(f"R100\t{_TEST}\t{_SOURCE}\n"), 1)

    def test_an_unreadable_ledger_refuses_the_commit(self) -> None:
        self._commence()
        with Path(".gzkit/ledger.jsonl").open("a", encoding="utf-8") as ledger:
            ledger.write("{not a row\n{}\n")
        self.assertEqual(self._guard(), 1)

    def test_an_accepted_package_refuses_a_production_commit(self) -> None:
        self._commence()
        self._accept()
        self.assertEqual(self._guard(), 1)

    def test_a_commenced_package_admits_it(self) -> None:
        self._commence()
        self.assertEqual(self._guard(), 0)

    def test_tests_stay_committable_under_a_block(self) -> None:
        self._commence()
        self._block()
        self.assertEqual(self._guard(f"M\t{_TEST}\n"), 0)

    def test_a_deletion_is_not_authoring(self) -> None:
        self._commence()
        self._block()
        self.assertEqual(self._guard(f"D\t{_SOURCE}\n"), 0)

    def test_a_frozen_orders_footprint_refuses_its_paths_alone(self) -> None:
        # given an order frozen on a footprint holding the source path (ruling 116)
        _seat_frozen_order([_SOURCE])
        other = "src/gzkit/elsewhere.py"
        # when
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            held = self._guard(f"M\t{_SOURCE}\nM\t{other}\n")
        outside = self._guard(f"M\t{other}\n")
        # then the footprint path is refused and listed, and a path outside it passes
        self.assertEqual((held, outside), (1, 0))
        self.assertIn(f"  - {_SOURCE}", printed.getvalue())
        self.assertNotIn(f"  - {other}", printed.getvalue())

    def test_it_binds_with_no_plans_directory(self) -> None:
        self._commence()
        self._block()
        shutil.rmtree(".claude/plans", ignore_errors=True)
        self.assertEqual(self._guard(), 1)


class TestThePinnedOrder(_FenceCase):
    """The pinned check reads the fence once and judges unreadable, frozen, then blocked.

    The order is rulings 148, 146 and 230: an unreadable ledger hides every hold, and a
    frozen footprint's refusal names the order a stop's hold would not.
    """

    def test_a_frozen_footprint_outranks_a_stops_hold(self) -> None:
        # given a path held both by a stop on the package and by a frozen order
        self._commence()
        self._block()
        _seat_frozen_order([_SOURCE])
        fences = fenced_packages(Path())
        self.assertEqual([f.reason for f in fences], ["blocked", "frozen"])
        self.assertTrue(all(f.holds(_SOURCE) for f in fences))
        # when
        refusal = pinned_write_refusal(Path(), _SOURCE)
        # then the frozen order's refusal wins, though the read lists the stop first
        self.assertEqual(refusal, work_package_write_message(fences[1], _SOURCE))

    def test_an_unreadable_ledger_outranks_a_hold(self) -> None:
        # given one fence read that lists a stop's hold and a frozen order before an
        # unreadable ledger, all three holding the path
        self._commence()
        self._block()
        _seat_frozen_order([_SOURCE])
        unreadable = FencedPackage(work_package="the ledger", reason="unreadable")
        read = (*fenced_packages(Path()), unreadable)
        # when
        with mock.patch("gzkit.work_package_fence.fenced_packages", return_value=read):
            refusal = pinned_write_refusal(Path(), _SOURCE)
        # then the unreadable ledger's refusal wins (ruling 148)
        self.assertEqual(refusal, work_package_write_message(unreadable, _SOURCE))

    def test_each_call_reads_the_fence_once(self) -> None:
        # given a commenced package, then a stop holding it
        self._commence()
        for blocked in (False, True):
            if blocked:
                self._block()
            with (
                self.subTest(blocked=blocked),
                mock.patch(
                    "gzkit.work_package_fence.fenced_packages", wraps=fenced_packages
                ) as reader,
            ):
                # when
                refusal = pinned_write_refusal(Path(), _SOURCE)
                # then the fence is read once per call, refused or not
                self.assertEqual(refusal is not None, blocked)
                self.assertEqual(reader.call_count, 1)


class TestTheGeneratedHook(_FenceCase):
    """The write arm, run as the process Claude Code runs."""

    def _hook(self, rel_path: str) -> subprocess.CompletedProcess[str]:
        payload = {
            "cwd": str(Path.cwd()),
            "tool_input": {"file_path": str(Path.cwd() / rel_path)},
        }
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "pipeline-gate.py"
            script.write_text(_pipeline_gate_script(), encoding="utf-8")
            return subprocess.run(  # noqa: S603 - this interpreter and a script the test wrote
                [sys.executable, str(script)],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )

    def _crashing_hook(
        self, rel_path: str, check: str, module: str = "gzkit.pipeline_stage_fence"
    ) -> subprocess.CompletedProcess[str]:
        """Run the hook as Claude Code does, the fence check named made to raise.

        The check is replaced on its module before the script runs, which is how a
        defect inside it would reach the hook; nothing in the fence is mocked.

        Returns:
            The hook's completed process.

        """
        payload = {
            "cwd": str(Path.cwd()),
            "tool_input": {"file_path": str(Path.cwd() / rel_path)},
        }
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "pipeline-gate.py"
            script.write_text(_pipeline_gate_script(), encoding="utf-8")
            boot = (
                f"import importlib, runpy, sys\nfence = importlib.import_module({module!r})\n"
                "def crash(*_):\n"
                "    raise RuntimeError('a defect inside the fence check')\n"
                f"setattr(fence, {check!r}, crash)\n"
                "runpy.run_path(sys.argv[1], run_name='__main__')\n"
            )
            return subprocess.run(  # noqa: S603 - this interpreter and a script the test wrote
                [sys.executable, "-c", boot, str(script)],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )

    def test_a_crashing_frozen_check_holds_the_write_under_the_marker(self) -> None:
        # given an open MX marker, the one check above the demotion raising (ruling 157)
        open_marker(Path.cwd())
        # when
        result = self._crashing_hook(_SOURCE, "pinned_write_refusal")
        # then the write is held, exit 2, and the refusal names its cause and next step
        self.assertEqual(result.returncode, 2, msg=result.stderr)
        # output-contract: guardrail-feedback-prose, what failed, why, and the next step
        self.assertIn("RuntimeError: a defect inside the fence check", result.stderr)
        self.assertIn("RP-12 rulings 148 and 157", result.stderr)
        self.assertIn("uv run gz validate --ledger", result.stderr)

    def test_a_crashing_fence_check_holds_the_write_with_no_marker(self) -> None:
        # given no MX marker and the full fence check raising (ruling 157)
        # when
        result = self._crashing_hook(_SOURCE, "work_package_write_refusal")
        # then the write is held as under the marker
        self.assertEqual(result.returncode, 2, msg=result.stderr)
        self.assertIn("RuntimeError: a defect inside the fence check", result.stderr)

    def test_an_unreadable_condition_runs_the_full_fence(self) -> None:
        # given an open MX marker, a frozen footprint, and the advisory reading raising
        open_marker(Path.cwd())
        _seat_frozen_order([_SOURCE])
        # when (ruling 163: the condition unread is the condition off)
        held = self._crashing_hook(_SOURCE, "is_advisory", "gzkit.mx.checkpoint")
        outside = self._crashing_hook(
            "src/gzkit/elsewhere.py", "is_advisory", "gzkit.mx.checkpoint"
        )
        # then the full-strength fence holds the footprint write and passes one outside it
        self.assertEqual((held.returncode, outside.returncode), (2, 0), msg=held.stderr)
        self.assertIn("RO-0001-fix", held.stderr)

    def test_a_crashing_check_still_leaves_tests_writable(self) -> None:
        # given the full fence check raising
        # when a test path is written, which no fence holds (ruling 145)
        result = self._crashing_hook(_TEST, "work_package_write_refusal")
        # then the write passes: the hold is for what the check would have judged
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_a_blocked_package_refuses_the_write_and_says_how_to_recover(self) -> None:
        self._commence()
        self._block()
        result = self._hook(_SOURCE)
        self.assertEqual(result.returncode, 2, msg=result.stderr)
        self.assertIn(f"{_PACKAGE} is blocked", result.stderr)
        self.assertIn(f"gz wp unblock {_PACKAGE}", result.stderr)

    def test_an_accepted_package_refuses_the_write_and_says_how_to_recover(self) -> None:
        self._commence()
        self._accept()
        result = self._hook(_SOURCE)
        self.assertEqual(result.returncode, 2, msg=result.stderr)
        self.assertIn("gz wp close", result.stderr)

    def test_a_frozen_footprint_refuses_the_write_under_the_marker(self) -> None:
        # given an open MX marker and an order frozen on the source path (rulings 116, 146)
        open_marker(Path.cwd())
        _seat_frozen_order([_SOURCE])
        # when
        held, outside = self._hook(_SOURCE), self._hook("src/gzkit/elsewhere.py")
        # then the footprint write is refused before the demotion; one outside passes
        self.assertEqual((held.returncode, outside.returncode), (2, 0), msg=held.stderr)
        self.assertIn("RO-0001-fix", held.stderr)

    def test_a_frozen_footprint_refuses_the_write_with_no_marker(self) -> None:
        # given no MX marker and an order frozen on the source path (ruling 116)
        _seat_frozen_order([_SOURCE])
        # when
        held, outside = self._hook(_SOURCE), self._hook("src/gzkit/elsewhere.py")
        # then the full fence check refuses the footprint write; one outside passes
        self.assertEqual((held.returncode, outside.returncode), (2, 0), msg=held.stderr)
        self.assertIn("RO-0001-fix", held.stderr)

    def test_a_stops_hold_refuses_the_write_under_the_marker(self) -> None:
        # given a stop holding the package and an open MX marker (RP-12 ruling 230)
        self._commence()
        self._block()
        open_marker(Path.cwd())
        # when
        held, test = self._hook(_SOURCE), self._hook(_TEST)
        # then the hold refuses the production write before the demotion; tests stay open
        self.assertEqual((held.returncode, test.returncode), (2, 0), msg=held.stderr)
        self.assertIn(f"{_PACKAGE} is blocked", held.stderr)
        self.assertIn(f"gz wp unblock {_PACKAGE}", held.stderr)

    def test_an_accepted_package_keeps_its_demotion_under_the_marker(self) -> None:
        # given an accepted package, no stop holding it, and an open MX marker
        self._commence()
        self._accept()
        open_marker(Path.cwd())
        # when
        result = self._hook(_SOURCE)
        # then only the stop's hold and the frozen footprint are pinned (rulings 146, 230)
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def _stop_by_terminate(self) -> None:
        """Stop the package by its terminate exit, so no stop holds it (ruling 59)."""
        self._commence()
        for role in ("Implementer", "SpecReviewer", "Implementer", "Implementer"):
            self._wp("dispatch", _PACKAGE, "--role", role, "--model", "m", "--req", _REQ)
        self._block()
        self._wp(
            "unblock", _PACKAGE, "--operator-text", "terminate", "--attestor", "g0",
            "--exit", "terminate",
        )  # fmt: skip
        self.assertEqual(self._reasons(), {_PACKAGE: "stopped"})

    def test_a_stopped_package_refuses_the_write_and_says_how_to_recover(self) -> None:
        # given a package stopped by its terminate exit and no MX marker
        self._stop_by_terminate()
        # when
        result = self._hook(_SOURCE)
        # then the full-strength fence refuses it, so the marker case below is a demotion
        self.assertEqual(result.returncode, 2, msg=result.stderr)
        self.assertIn(f"gz wp accept {_PACKAGE}", result.stderr)

    def test_a_frozen_footprint_outranks_a_stops_hold_under_the_marker(self) -> None:
        # given a stop holding the package, an order frozen on the path, an open marker
        self._commence()
        self._block()
        _seat_frozen_order([_SOURCE])
        open_marker(Path.cwd())
        # when
        result = self._hook(_SOURCE)
        # then the frozen order's refusal is the one printed (rulings 146 and 230)
        self.assertEqual(result.returncode, 2, msg=result.stderr)
        self.assertIn("RO-0001-fix", result.stderr)
        self.assertNotIn(f"{_PACKAGE} is blocked", result.stderr)

    def test_a_stopped_package_keeps_its_demotion_under_the_marker(self) -> None:
        # given a package stopped by its terminate exit, no stop holding it, an open marker
        self._stop_by_terminate()
        open_marker(Path.cwd())
        # when
        result = self._hook(_SOURCE)
        # then only the stop's hold and the frozen footprint are pinned (rulings 146, 230)
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_tests_stay_writable_under_a_block(self) -> None:
        self._commence()
        self._block()
        self.assertEqual(self._hook(_TEST).returncode, 0)

    def test_a_commenced_package_admits_the_write(self) -> None:
        self._commence()
        result = self._hook(_SOURCE)
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_clearing_the_block_reopens_the_write(self) -> None:
        self._commence()
        self._block()
        self._unblock()
        self.assertEqual(self._hook(_SOURCE).returncode, 0)


if __name__ == "__main__":
    unittest.main()
