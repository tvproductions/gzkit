"""Unit tests for gz mx enter (OBPI-0.0.74-04).

Tests the enter handler directly (not through CLI runner) to keep
fixture setup minimal and assertions tight.

REQ-0.0.74-04-01 through 04-04 are BEHAVIOR REQs proven by the
``@covers``-decorated methods below.
REQ-0.0.74-04-05 is a [support] REQ proven by ``gz validate --cli-alignment``
exit 0 + artifact_edited ledger event — verified at Stage 3, not here.
"""

import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from unittest.mock import patch

from gzkit import lock_manager
from gzkit.cli import main
from gzkit.commands.mx_cmd import mx_enter_cmd
from gzkit.dispatch_stamp import STAMP_ID_ENV, STAMP_ROOT_ENV
from gzkit.mx import marker
from gzkit.traceability import covers
from tests.commands.common import CliRunner, SilencedConsoleTestCase
from tests.mx.held import enter_with_rts, seat_rts


def _mk_root(tmp: str) -> Path:
    root = Path(tmp)
    (root / ".gzkit").mkdir(parents=True, exist_ok=True)
    return root


def _read_ledger_events(root: Path, event_type: str) -> list[dict[str, Any]]:
    ledger_path = root / ".gzkit" / "ledger.jsonl"
    if not ledger_path.exists():
        return []
    events = []
    for line in ledger_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("event") == event_type:
            events.append(ev)
    return events


_HARNESS = {
    "CLAUDECODE": "1",
    "CLAUDE_CODE_SESSION_ID": "harness-session-1",
    "CLAUDE_SESSION_ID": "harness-session-1",
}


class TestTheMxSessionIsTheHolder(SilencedConsoleTestCase):
    """RP-12 rulings 3 and 149: enter mints the MX session's own id, and it holds the lease."""

    def _enter(self, tmp: str) -> Path:
        root = _mk_root(tmp)
        with patch.dict(os.environ, _HARNESS):
            enter_with_rts(reason="drydock", attestor="g0", inspection_scope=[], project_root=root)
        return root

    def test_enter_mints_an_id_no_harness_session_carries(self) -> None:
        with TemporaryDirectory() as tmp:
            root = self._enter(tmp)
            held = marker.read(root)
            (opened,) = _read_ledger_events(root, "mx_session_opened")
        assert held is not None
        self.assertNotIn(held.session_id, set(_HARNESS.values()))
        self.assertEqual(opened["session_id"], held.session_id)

    def test_each_entry_mints_its_own_id(self) -> None:
        with TemporaryDirectory() as first, TemporaryDirectory() as second:
            ids = {(marker.read(self._enter(tmp)) or self.fail()).session_id
                   for tmp in (first, second)}  # fmt: skip
        self.assertEqual(len(ids), 2)

    def test_the_lease_is_held_by_the_mx_session(self) -> None:
        with TemporaryDirectory() as tmp:
            root = self._enter(tmp)
            held = marker.read(root)
            lock = lock_manager.read_lock(root, marker.SESSION_LOCK_KEY)
        assert held is not None
        assert lock is not None
        self.assertEqual((lock.agent, lock.session_id), (held.session_id, held.session_id))


class TestMxEnterSetsMarkerAndEvent(SilencedConsoleTestCase):
    """REQ-0.0.74-04-01: enter sets marker, writes mx_session_opened, captures scope."""

    @covers("REQ-0.0.74-04-01")
    def test_enter_sets_marker(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            self.assertFalse(marker.is_active(root))
            enter_with_rts(
                reason="test run", attestor="tester", inspection_scope=[], project_root=root
            )
            self.assertTrue(marker.is_active(root))

    @covers("REQ-0.0.74-04-01")
    def test_enter_writes_mx_session_opened_event(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            enter_with_rts(
                reason="test run", attestor="tester", inspection_scope=[], project_root=root
            )
            events = _read_ledger_events(root, "mx_session_opened")
            self.assertEqual(len(events), 1)

    @covers("REQ-0.0.74-04-01")
    def test_enter_captures_inspection_scope_in_marker(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            scope = ["ADR-0.0.74", "OBPI-0.0.74-04"]
            enter_with_rts(
                reason="test run",
                attestor="tester",
                inspection_scope=scope,
                project_root=root,
            )
            m = marker.read(root)
            self.assertIsNotNone(m)
            assert m is not None
            self.assertEqual(m.inspection_scope, scope)

    @covers("REQ-0.0.74-04-01")
    def test_enter_captures_inspection_scope_in_ledger_event(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            scope = ["ADR-0.0.74"]
            enter_with_rts(
                reason="test run",
                attestor="tester",
                inspection_scope=scope,
                project_root=root,
            )
            events = _read_ledger_events(root, "mx_session_opened")
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0].get("inspection_scope"), scope)


class TestMxEnterRequiresAttestor(SilencedConsoleTestCase):
    """REQ-0.0.74-04-02: no agent-autonomous entry; operator-supplied attestor required."""

    @covers("REQ-0.0.74-04-02")
    def test_enter_without_attestor_exits_1(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="test run", attestor="", inspection_scope=[], project_root=root
                )
            self.assertEqual(ctx.exception.code, 1)

    @covers("REQ-0.0.74-04-02")
    def test_no_marker_written_without_attestor(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit):
                enter_with_rts(
                    reason="test run", attestor="", inspection_scope=[], project_root=root
                )
            self.assertFalse(marker.is_active(root))


class TestMxEnterFailsClosedOnEmpty(SilencedConsoleTestCase):
    """REQ-0.0.74-04-03: empty reason or attestor → exit 1, no marker, no ledger event."""

    @covers("REQ-0.0.74-04-03")
    def test_empty_reason_exits_1(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(reason="", attestor="tester", inspection_scope=[], project_root=root)
            self.assertEqual(ctx.exception.code, 1)

    @covers("REQ-0.0.74-04-03")
    def test_empty_reason_writes_no_marker_or_event(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit):
                enter_with_rts(reason="", attestor="tester", inspection_scope=[], project_root=root)
            self.assertFalse(marker.is_active(root))
            self.assertEqual(_read_ledger_events(root, "mx_session_opened"), [])

    @covers("REQ-0.0.74-04-03")
    def test_empty_attestor_exits_1(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="valid reason", attestor="", inspection_scope=[], project_root=root
                )
            self.assertEqual(ctx.exception.code, 1)

    @covers("REQ-0.0.74-04-03")
    def test_whitespace_only_reason_exits_1(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="   ", attestor="tester", inspection_scope=[], project_root=root
                )
            self.assertEqual(ctx.exception.code, 1)

    @covers("REQ-0.0.74-04-03")
    def test_whitespace_only_attestor_exits_1(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="valid reason", attestor="   ", inspection_scope=[], project_root=root
                )
            self.assertEqual(ctx.exception.code, 1)


class TestMxEnterUsesLockManagerRail(SilencedConsoleTestCase):
    """REQ-0.0.74-04-04: enter acquires session through lock_manager/token rail."""

    @covers("REQ-0.0.74-04-04")
    def test_enter_acquires_lock_via_lock_manager(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            enter_with_rts(
                reason="test run", attestor="tester", inspection_scope=[], project_root=root
            )
            lock = lock_manager.read_lock(root, "mx-session")
            self.assertIsNotNone(lock)

    @covers("REQ-0.0.74-04-04")
    def test_second_enter_while_active_is_rejected(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            enter_with_rts(
                reason="first entry", attestor="tester", inspection_scope=[], project_root=root
            )
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="second entry", attestor="tester", inspection_scope=[], project_root=root
                )
            self.assertEqual(ctx.exception.code, 1)


class TestMxEnterSafeMode(SilencedConsoleTestCase):
    """GHI #1244: ``--mode safe --contract <path>`` opens safe mode."""

    def _contract(self, root: Path) -> str:
        path = root / "docs" / "governance" / "pilotage.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# contract\n", encoding="utf-8")
        return "docs/governance/pilotage.md"

    def test_safe_mode_writes_mode_and_contract_to_marker_and_event(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            contract = self._contract(root)
            enter_with_rts(
                reason="harbor pilotage",
                attestor="g0",
                inspection_scope=[],
                project_root=root,
                mode="safe",
                contract=contract,
            )
            m = marker.read(root)
            self.assertIsNotNone(m)
            assert m is not None
            self.assertEqual((m.level, m.contract), ("drydock", contract))
            events = _read_ledger_events(root, "mx_session_opened")
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0].get("mode"), "safe")
            self.assertEqual(events[0].get("contract"), contract)

    def test_the_default_mode_is_the_hangar(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            enter_with_rts(reason="repair", attestor="g0", inspection_scope=[], project_root=root)
            m = marker.read(root)
            assert m is not None
            self.assertEqual((m.level, m.contract), ("hangar", ""))
            self.assertEqual(_read_ledger_events(root, "mx_session_opened")[0].get("mode"), "mx")

    def test_safe_mode_under_a_package_naming_no_contract_is_refused(self) -> None:
        """Act 4 ruling 6 (A): the drydock reads its contract from an incident's package."""
        import io
        from unittest.mock import patch

        from rich.console import Console

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            buffer = io.StringIO()
            console = Console(file=buffer, width=200, color_system=None)
            with (
                patch("gzkit.commands.mx_cmd.console", console),
                self.assertRaises(SystemExit) as ctx,
            ):
                enter_with_rts(
                    reason="harbor pilotage",
                    attestor="g0",
                    inspection_scope=[],
                    project_root=root,
                    mode="safe",
                )
            self.assertEqual(ctx.exception.code, 3)
            # The refusal names the package's specification, not a file that could not be read.
            self.assertIn(
                "names check level D, not a contract", " ".join(buffer.getvalue().split())
            )
            self.assertNotIn("not a readable file", buffer.getvalue())
            self.assertFalse(marker.is_active(root))
            self.assertEqual(_read_ledger_events(root, "mx_session_opened"), [])

    def test_safe_mode_with_a_missing_contract_file_is_refused(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="harbor pilotage",
                    attestor="g0",
                    inspection_scope=[],
                    project_root=root,
                    mode="safe",
                    contract="docs/governance/absent.md",
                )
            self.assertEqual(ctx.exception.code, 1)
            self.assertFalse(marker.is_active(root))

    def test_a_contract_under_the_hangar_mode_is_refused(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            contract = self._contract(root)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="repair",
                    attestor="g0",
                    inspection_scope=[],
                    project_root=root,
                    contract=contract,
                )
            self.assertEqual(ctx.exception.code, 1)
            self.assertFalse(marker.is_active(root))

    def test_an_unknown_mode_is_refused(self) -> None:

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            # A valid contract rides along, so the refusal can only come from the mode guard.
            contract = self._contract(root)
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="x",
                    attestor="g0",
                    inspection_scope=[],
                    project_root=root,
                    mode="lenient",
                    contract=contract,
                )
            self.assertEqual(ctx.exception.code, 1)
            self.assertFalse(marker.is_active(root))

    def test_a_contract_outside_the_project_is_refused(self) -> None:

        with TemporaryDirectory() as tmp, TemporaryDirectory() as elsewhere:
            root = _mk_root(tmp)
            outside = Path(elsewhere) / "contract.md"
            outside.write_text("# elsewhere\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as ctx:
                enter_with_rts(
                    reason="x",
                    attestor="g0",
                    inspection_scope=[],
                    project_root=root,
                    mode="safe",
                    contract=str(outside),
                )
            self.assertEqual(ctx.exception.code, 1)
            self.assertFalse(marker.is_active(root))


class TestMxExitStampedCallThroughTheCli(unittest.TestCase):
    """RP-12 ruling 224 through the CLI: `cli.main` reads the stamp and the mx parser passes it.

    Here because this module already drives `gzkit.cli.main`; `test_mx_exit.py` calls the
    handler alone.
    """

    def test_a_subagents_stamped_exit_is_refused_at_3_and_nothing_is_written(self) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem():
            root = Path.cwd()
            (root / ".gzkit").mkdir()
            rts = seat_rts(root)
            opened = runner.invoke(
                main, ["mx", "enter", "--rts", rts, "--reason", "r", "--attestor", "g0"]
            )
            self.assertEqual(opened.exit_code, 0, opened.output)
            held = marker.marker_path(root).read_bytes()
            stamp = {STAMP_ROOT_ENV: root.resolve().as_posix(), STAMP_ID_ENV: ""}
            with (
                patch.dict(os.environ, stamp),
                patch("gzkit.commands.mx_cmd._default_run_guards") as guards,
            ):
                result = runner.invoke(
                    main, ["mx", "exit", "--attestor", "g0", "--operator-text", "return it"]
                )
            self.assertEqual(result.exit_code, 3, result.output)
            guards.assert_not_called()
            self.assertEqual(_read_ledger_events(root, "mx_session_closed"), [])
            self.assertEqual(marker.marker_path(root).read_bytes(), held)
            lock_manager.delete_lock(root, marker.SESSION_LOCK_KEY)


class TestMxEnterCliOutputForm(unittest.TestCase):
    """The parser carries ``--mode`` and ``--contract``, and the verb says which mode opened."""

    # output-contract: the opened-mode line and the help example are the operator-facing rendering.

    def test_the_verb_opens_safe_mode_through_its_flags(self) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem():
            root = Path.cwd()
            (root / ".gzkit").mkdir()
            contract = root / "docs" / "governance" / "pilotage.md"
            contract.parent.mkdir(parents=True)
            contract.write_text("# contract\n", encoding="utf-8")
            for number, flags in enumerate((["--level", "drydock"], ["--mode", "safe"])):
                with self.subTest(flags=flags):
                    # one package per opening (W32), so each opening seats its own
                    rts = seat_rts(root, contract="docs/governance/pilotage.md", slug=f"s{number}")
                    result = runner.invoke(
                        main,
                        [
                            "mx",
                            "enter",
                            *flags,
                            "--rts",
                            rts,
                            "--contract",
                            "docs/governance/pilotage.md",
                            "--reason",
                            "harbor pilotage",
                            "--attestor",
                            "g0",
                        ],
                    )
                    self.assertEqual(result.exit_code, 0, result.output)
                    opened = marker.read(root)
                    self.assertIsNotNone(opened)
                    assert opened is not None
                    self.assertEqual(
                        (opened.level, opened.contract),
                        ("drydock", "docs/governance/pilotage.md"),
                    )
                    self.assertIn("Safe mode opened", result.output)
                    self.assertIn("contract=docs/governance/pilotage.md", result.output)
                    self.assertIn(f"rts={rts}", result.output)
                    marker.marker_path(root).unlink()
                    lock_manager.delete_lock(root, marker.SESSION_LOCK_KEY)

    def test_the_help_shows_the_safe_mode_example(self) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(main, ["mx", "enter", "--help"])
            self.assertIn("--level drydock --rts", " ".join(result.output.split()))
            # Safe mode is the sole term (operator ruling 2026-10-16).
            self.assertNotIn("martial", result.output.lower())

    def test_safe_mode_is_the_sole_term_on_the_mode_fields(self) -> None:
        """Operator ruling 2026-10-16, verbatim "safe mode is the sole term, update the
        canon": the marker's ``level`` and the event's ``mode`` descriptions name safe mode
        and no other regime."""
        from gzkit.events import MxSessionOpenedEvent

        for model, field in ((marker.Marker, "level"), (MxSessionOpenedEvent, "mode")):
            with self.subTest(model=model.__name__):
                description = (model.model_fields[field].description or "").lower()
                self.assertIn("safe mode", description)
                self.assertNotIn("martial", description)


class TestMxEnterRequiresItsRts(SilencedConsoleTestCase):
    """GHI #1303: every opening cites its return to service package (W32; act 4 rulings 4, 6)."""

    def _contract(self, root: Path, name: str = "pilotage.md") -> str:
        path = root / "docs" / "governance" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# contract\n", encoding="utf-8")
        return f"docs/governance/{name}"

    def _refused(self, root: Path, code: int, **kwargs: Any) -> None:
        with self.assertRaises(SystemExit) as ctx:
            mx_enter_cmd(
                reason="r", attestor="g0", inspection_scope=[], project_root=root, **kwargs
            )
        self.assertEqual(ctx.exception.code, code)
        self.assertFalse(marker.is_active(root))
        self.assertEqual(_read_ledger_events(root, "mx_session_opened"), [])

    def test_an_opening_without_a_package_is_refused(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            seat_rts(root)
            self._refused(root, 1, rts="")

    def test_a_package_the_store_does_not_hold_is_refused(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            seat_rts(root)
            self._refused(root, 1, rts="RTS-0009-none")

    def test_the_hangar_cites_a_check_level_package(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            rts = seat_rts(root)
            mx_enter_cmd(reason="r", attestor="g0", inspection_scope=[], project_root=root, rts=rts)
            (opened,) = _read_ledger_events(root, "mx_session_opened")
            held = marker.read(root)
        self.assertEqual(opened["rts"], rts)
        self.assertEqual(held.rts if held else None, rts)

    def test_the_drydock_reads_its_contract_from_the_package(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            contract = self._contract(root)
            rts = seat_rts(root, contract=contract)
            mx_enter_cmd(
                reason="r",
                attestor="g0",
                inspection_scope=[],
                project_root=root,
                mode="safe",
                rts=rts,
            )
            (opened,) = _read_ledger_events(root, "mx_session_opened")
        self.assertEqual((opened["contract"], opened["rts"]), (contract, rts))

    def test_a_contract_the_package_does_not_name_is_refused(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            rts = seat_rts(root, contract=self._contract(root))
            other = self._contract(root, "other.md")
            self._refused(root, 3, mode="safe", contract=other, rts=rts)

    def test_the_level_must_agree_with_the_specification(self) -> None:
        """Ruling 6 (A): the drydock needs an incident's contract, the hangar a check level."""
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            check = seat_rts(root, slug="check")
            incident = seat_rts(root, contract=self._contract(root), slug="incident")
            self._refused(root, 3, mode="safe", rts=check)
            self._refused(root, 3, mode="mx", rts=incident)

    def test_a_package_that_backs_an_opening_is_refused(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            rts = seat_rts(root)
            row = {
                "schema": "gzkit.ledger.v1", "event": "mx_session_opened", "id": "s-old",
                "ts": "2026-10-01T00:00:00+00:00", "session_id": "s-old", "reason": "r",
                "attestor": "g0", "rts": rts,
            }  # fmt: skip
            close = {**row, "event": "mx_session_closed", "ts": "2026-10-02T00:00:00+00:00"}
            close.pop("reason")
            with (root / ".gzkit" / "ledger.jsonl").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row) + "\n" + json.dumps(close) + "\n")
            with self.assertRaises(SystemExit) as ctx:
                mx_enter_cmd(
                    reason="r", attestor="g0", inspection_scope=[], project_root=root, rts=rts
                )
            self.assertEqual(ctx.exception.code, 3)
            self.assertFalse(marker.is_active(root))
