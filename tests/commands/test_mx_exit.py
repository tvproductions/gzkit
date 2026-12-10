"""Unit tests for gz mx exit (OBPI-0.0.74-05).

Tests the exit handler directly (not through CLI runner) to keep
fixture setup minimal and assertions tight.

REQ-0.0.74-05-01, 05-02, 05-03, 05-06 are BEHAVIOR REQs proven by the
``@covers``-decorated methods below.
REQ-0.0.74-05-04 is a [support] REQ proven by ``gz validate --cli-alignment``
exit 0 + artifact_edited ledger event — verified at Stage 3, not here.
REQ-0.0.74-05-05 is a [structural-fence] REQ; proof channel is parent ADR
Boundary Invariant #4 — no @covers test required.
"""

import io
import json
import unittest
from contextlib import AbstractContextManager, chdir
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, Any
from unittest import mock

from rich.console import Console

from gzkit.commands.mx_cmd import mx_exit_cmd
from gzkit.events import MxSessionClosedEvent
from gzkit.ledger import Ledger
from gzkit.mx import marker
from gzkit.mx.rts import bound_event
from gzkit.traceability import covers
from tests.commands.common import SilencedConsoleTestCase
from tests.mx.held import enter_with_rts, git_project, open_marker

if TYPE_CHECKING:
    from collections.abc import Callable


def _mk_root(tmp: str) -> Path:
    root = Path(tmp)
    (root / ".gzkit").mkdir(parents=True, exist_ok=True)
    git_project(root)
    return root


def _mk_root_with_session(tmp: str) -> Path:
    """Create a temp root with an active MX session (marker + ledger event)."""

    root = _mk_root(tmp)
    enter_with_rts(
        reason="test session",
        attestor="tester",
        inspection_scope=["ADR-0.0.74"],
        project_root=root,
    )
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


def _green_guard(root: Path) -> int:
    return 0


def _red_guard(root: Path) -> int:
    return 1


def _answer(case: unittest.TestCase, act: Callable[[], object]) -> int | str | None:
    """Return the exit code *act* answers with; any other exception fails by assertion.

    RP-12 ruling 156's form (rulings 100 and 107): a crash in place of the answer
    fails the test by assertion, never escaping as an error.

    Returns:
        The code *act* exited with, or 0 when it returned without exiting.

    """
    try:
        act()
    except SystemExit as exc:
        return exc.code
    except Exception as exc:  # a crash in place of the answer must fail, not error
        case.fail(f"raised {type(exc).__name__}: {exc}")
    return 0


class TestMxExitFullStrengthRerun(SilencedConsoleTestCase):
    """REQ-0.0.74-05-01: guards re-run at full strength (no advisory demotion during run).

    Amended at the surface (GHI #1257, operator ruling 2026-10-18 "exit keeps state
    through its checks"): the re-run once reached full strength by deleting the
    marker, which manufactured the "ledger open, marker missing" dangling state on
    every exit. Exit now holds the marker, marked ``exiting``, as ``gz obpi
    complete`` holds its lock through its checks. The REQ asserts full strength,
    not an absent marker, so the assertion moved to the checkpoint's verdict.
    """

    @covers("REQ-0.0.74-05-01")
    def test_exit_rerun_is_full_strength_with_the_marker_held(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd
        from gzkit.mx import checkpoint, disposition, hardening, levels

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            self.assertTrue(marker.is_active(root))

            seen: list[tuple[bool, bool, bool]] = []

            def capturing_guard(r: Path) -> int:
                route = checkpoint.resolve("lint", levels.ERROR, r)
                seen.append(
                    (
                        disposition.grounds(route),
                        marker.is_active(r),
                        hardening.dangling_state_status(r).dangling,
                    )
                )
                return 0

            mx_exit_cmd(
                attestor="tester",
                operator_text="return it to service",
                project_root=root,
                _run_guards=capturing_guard,
            )

            self.assertEqual(len(seen), 1)
            grounds, held, dangling = seen[0]
            # An ERROR grounds during the re-run: no in-hangar advisory demotion.
            self.assertTrue(grounds)
            # The marker is held through the checks, so exit is no dangling state.
            self.assertTrue(held)
            self.assertFalse(dangling)

    @covers("REQ-0.0.74-05-01")
    def test_exit_passes_project_root_to_guards(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)

            received: list[Path] = []

            def capturing_guard(r: Path) -> int:
                received.append(r)
                return 0

            mx_exit_cmd(
                attestor="tester",
                operator_text="return it to service",
                project_root=root,
                _run_guards=capturing_guard,
            )

            self.assertEqual(len(received), 1)
            self.assertEqual(received[0], root)


class TestMxExitHardRefuseOnRed(SilencedConsoleTestCase):
    """REQ-0.0.74-05-02: any guard red → exit 3, marker stays, no mx_session_closed."""

    @covers("REQ-0.0.74-05-02")
    def test_exit_red_raises_exit3(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            with self.assertRaises(SystemExit) as ctx:
                mx_exit_cmd(
                    attestor="tester",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_red_guard,
                )
            self.assertEqual(ctx.exception.code, 3)

    def test_an_interrupted_exit_leaves_the_marker_not_exiting(self) -> None:
        def _interrupted(_root: Path) -> int:
            raise KeyboardInterrupt

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            with self.assertRaises(KeyboardInterrupt):
                mx_exit_cmd(
                    attestor="tester",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_interrupted,
                )
            self.assertTrue(marker.condition(root).on)

    def test_a_failure_after_green_guards_leaves_the_marker_not_exiting(self) -> None:
        for failure in (KeyboardInterrupt, ValueError):
            with (
                self.subTest(failure=failure.__name__),
                TemporaryDirectory() as tmp,
                mock.patch("gzkit.mx.log.assemble_and_render", side_effect=failure),
            ):
                root = _mk_root_with_session(tmp)
                with self.assertRaises(failure):
                    mx_exit_cmd(
                        attestor="tester",
                        operator_text="return it to service",
                        project_root=root,
                        _run_guards=_green_guard,
                    )
                self.assertTrue(marker.condition(root).on)
                self.assertEqual(_read_ledger_events(root, "mx_session_closed"), [])

    def test_a_red_retry_cannot_restore_a_stuck_exiting_marker(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            held = marker.read(root)
            assert held is not None
            marker.write(held.model_copy(update={"exiting": True}), root)
            with self.assertRaises(SystemExit):
                mx_exit_cmd(
                    attestor="tester",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_red_guard,
                )
            self.assertTrue(marker.condition(root).on)

    @covers("REQ-0.0.74-05-02")
    def test_exit_red_leaves_marker_in_place(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            with self.assertRaises(SystemExit):
                mx_exit_cmd(
                    attestor="tester",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_red_guard,
                )
            # Marker MUST remain after a red refuse, back in its demoting state.
            self.assertTrue(marker.is_active(root))
            held = marker.read(root)
            self.assertIsNotNone(held)
            assert held is not None
            self.assertFalse(held.exiting)

    @covers("REQ-0.0.74-05-02")
    def test_exit_red_writes_no_closed_event(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            with self.assertRaises(SystemExit):
                mx_exit_cmd(
                    attestor="tester",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_red_guard,
                )
            # No mx_session_closed event may be written when guards are red.
            events = _read_ledger_events(root, "mx_session_closed")
            self.assertEqual(events, [])


class TestMxExitGreenPath(SilencedConsoleTestCase):
    """REQ-0.0.74-05-03: all-green + attestor → write mx_session_closed, remove marker."""

    @covers("REQ-0.0.74-05-03")
    def test_exit_green_writes_mx_session_closed_event(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            # Ruling 156: a crash past green guards fails by assertion, never as an error.
            code = _answer(
                self,
                lambda: mx_exit_cmd(
                    attestor="g0",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_green_guard,
                ),
            )
            self.assertEqual(code, 0)
            events = _read_ledger_events(root, "mx_session_closed")
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0].get("attestor"), "g0")

    @covers("REQ-0.0.74-05-03")
    def test_exit_green_removes_marker(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            code = _answer(
                self,
                lambda: mx_exit_cmd(
                    attestor="g0",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_green_guard,
                ),
            )
            self.assertEqual(code, 0)
            # Marker MUST be gone after a green close.
            self.assertFalse(marker.is_active(root))

    @covers("REQ-0.0.74-05-03")
    def test_exit_empty_attestor_exits1(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            with self.assertRaises(SystemExit) as ctx:
                mx_exit_cmd(
                    attestor="",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_green_guard,
                )
            self.assertEqual(ctx.exception.code, 1)
            # Marker MUST still be active after an empty-attestor refuse.
            self.assertTrue(marker.is_active(root))

    @covers("REQ-0.0.74-05-03")
    def test_exit_whitespace_attestor_exits1(self) -> None:
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            with self.assertRaises(SystemExit) as ctx:
                mx_exit_cmd(
                    attestor="   ",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_green_guard,
                )
            self.assertEqual(ctx.exception.code, 1)


class TestReturnToServiceIsTheOperatorsAct(SilencedConsoleTestCase):
    """RP-12 rulings 32, 224 and 225: `gz mx exit` is return to service, the operator's act.

    It takes the attestor and the operator's words verbatim, fails closed when the words
    are blank, refuses a call stamped as a subagent's at exit 3 with nothing written, and
    records the words on `mx_session_closed`; its full-strength re-run is unchanged.
    """

    def _exit(self, root: Path, *, words: str, stamped: bool = False) -> int | str | None:
        guards = mock.Mock(return_value=0)
        code = _answer(
            self,
            lambda: mx_exit_cmd(
                attestor="g0",
                operator_text=words,
                project_root=root,
                _run_guards=guards,
                called_by_subagent=stamped,
            ),
        )
        self.ran_guards = guards.called
        return code

    def test_the_operators_words_are_recorded_on_the_close(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            self.assertEqual(self._exit(root, words="  return it to service "), 0)
            (closed,) = _read_ledger_events(root, "mx_session_closed")
            self.assertEqual(
                (closed["attestor"], closed["operator_text"]), ("g0", "return it to service")
            )

    def test_blank_words_are_refused_and_nothing_is_written(self) -> None:
        for words in ("", "   "):
            with self.subTest(words=words), TemporaryDirectory() as tmp:
                root = _mk_root_with_session(tmp)
                self.assertEqual(self._exit(root, words=words), 1)
                self.assertFalse(self.ran_guards, "the refusal precedes the re-run")
                self.assertEqual(_read_ledger_events(root, "mx_session_closed"), [])
                self.assertTrue(marker.is_active(root))

    def test_a_blank_attestor_is_refused_and_nothing_is_written(self) -> None:
        for attestor in ("", "   "):
            with self.subTest(attestor=attestor), TemporaryDirectory() as tmp:
                root = _mk_root_with_session(tmp)
                guards = mock.Mock(return_value=0)
                code = _answer(
                    self,
                    partial(
                        mx_exit_cmd,
                        attestor=attestor,
                        operator_text="return it to service",
                        project_root=root,
                        _run_guards=guards,
                    ),
                )
                self.assertEqual(code, 1)
                guards.assert_not_called()
                self.assertEqual(_read_ledger_events(root, "mx_session_closed"), [])
                self.assertTrue(marker.is_active(root))

    def test_the_stamped_refusal_comes_before_the_blank_words(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            self.assertEqual(self._exit(root, words="  ", stamped=True), 3)

    def test_a_subagents_stamped_call_is_refused_at_3_and_nothing_is_written(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            held = marker.marker_path(root).read_bytes()
            self.assertEqual(self._exit(root, words="return it to service", stamped=True), 3)
            self.assertFalse(self.ran_guards, "the refusal precedes the re-run")
            self.assertEqual(_read_ledger_events(root, "mx_session_closed"), [])
            self.assertEqual(marker.marker_path(root).read_bytes(), held, "marker untouched")

    def test_a_close_booked_before_task_4_still_parses(self) -> None:
        old = {"event": "mx_session_closed", "id": "s", "session_id": "s", "attestor": "g0"}
        self.assertIsNone(MxSessionClosedEvent.model_validate(old).operator_text)


class TestMxExitLiveNegativeControl(SilencedConsoleTestCase):
    """REQ-0.0.74-05-06: known violation at exit time IS still caught (not a stub)."""

    @covers("REQ-0.0.74-05-06")
    def test_live_exit_nc_catches_known_violation(self) -> None:
        """A known violation injected as a red guard MUST be caught — exit hard-refuses.

        This is the live exit negative-control: the guard (a real enforcement
        mechanism) sees a violation and returns non-zero; exit MUST refuse with
        exit 3 and leave the marker in place.  A stub that auto-greens would
        pass here instead of refusing.
        """
        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)

            # The "known violation": a guard that represents a failing check.
            violation_caught: list[bool] = []

            def violation_guard(r: Path) -> int:
                violation_caught.append(True)
                return 1  # violation: non-zero = red

            with self.assertRaises(SystemExit) as ctx:
                mx_exit_cmd(
                    attestor="tester",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=violation_guard,
                )

            # Guard MUST have been invoked (re-run happened, not skipped).
            self.assertTrue(violation_caught)
            # Exit MUST be 3 (hard refuse, not 0/1/2).
            self.assertEqual(ctx.exception.code, 3)
            # Marker MUST remain — no clearing on a red violation.
            self.assertTrue(marker.is_active(root))


class TestMxExitSafeModeOutputForm(unittest.TestCase):
    """GHI #1244: closing a safe-mode marker says so, through the same hard gate."""

    # output-contract: the closing line is the operator-facing rendering of the mode.

    def test_exit_names_safe_mode(self) -> None:
        import io
        from unittest.mock import patch

        from rich.console import Console

        from gzkit.commands.mx_cmd import mx_exit_cmd

        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            contract = root / "docs" / "governance" / "pilotage.md"
            contract.parent.mkdir(parents=True)
            contract.write_text("# contract\n", encoding="utf-8")
            buffer = io.StringIO()
            console = Console(file=buffer, width=200, color_system=None)
            with patch("gzkit.commands.mx_cmd.console", console):
                enter_with_rts(
                    reason="harbor pilotage",
                    attestor="g0",
                    inspection_scope=[],
                    project_root=root,
                    mode="safe",
                    contract="docs/governance/pilotage.md",
                )
                mx_exit_cmd(
                    attestor="g0",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_green_guard,
                )
            self.assertFalse(marker.is_active(root))
            self.assertIn("Safe mode closed", buffer.getvalue())


def _console() -> tuple[io.StringIO, AbstractContextManager[object]]:
    """Route the verb's console to a buffer, wide enough that no line wraps."""
    buffer = io.StringIO()
    console = Console(file=buffer, width=300, color_system=None)
    return buffer, mock.patch("gzkit.commands.mx_cmd.console", console)


class TestMxExitThroughTheCli(unittest.TestCase):
    """``gz mx exit --attestor g0 --operator-text WORDS`` as the operator runs it: no test seam.

    The CLI's dispatch calls ``mx_exit_cmd(attestor=..., operator_text=...)`` with the
    attestor and the operator's words alone, so the handler is called that way; going
    through ``gzkit.cli.main`` would place this module under the hexagon test rules for
    one test.
    """

    def test_the_cli_closes_the_hangar_running_the_full_strength_guards(self) -> None:
        # docs/user/manpages/mx-exit.md: usage `gz mx exit --attestor ATTESTOR
        # --operator-text WORDS`; "Runs every
        # guard at full strength against the project"; exit 0, "Hangar closed successfully";
        # the close books one `mx_session_closed` and only then removes the marker.
        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            buffer, patched = _console()
            guards = mock.Mock(return_value=0)
            # Run from the project, as the operator does, so no path the verb resolves
            # from the working directory can reach the repository running the test.
            with (
                chdir(root),
                patched,
                mock.patch("gzkit.commands.mx_cmd.get_project_root", return_value=root),
                mock.patch("gzkit.commands.mx_cmd._default_run_guards", guards),
            ):
                code = _answer(
                    self, lambda: mx_exit_cmd(attestor="g0", operator_text="return it to service")
                )
            printed = buffer.getvalue()
            self.assertEqual(code, 0, printed)
            guards.assert_called_once_with(root)
            closed = _read_ledger_events(root, "mx_session_closed")
            self.assertEqual([event.get("attestor") for event in closed], ["g0"])
            self.assertFalse(marker.is_active(root))
        # output-contract: GHI #1244, the closing line names the mode it closed
        self.assertIn("MX session closed.", printed)
        self.assertNotIn("Safe mode closed", printed)


class TestMxExitRefusalsNameTheirRecovery(unittest.TestCase):
    """RP-12 ruling 97: a refusal's recovery step is its contract, not wording."""

    def _exit(self, root: Path) -> tuple[int | str | None, str]:
        buffer, patched = _console()
        with patched:
            code = _answer(
                self,
                lambda: mx_exit_cmd(
                    attestor="g0",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_green_guard,
                ),
            )
        return code, " ".join(buffer.getvalue().split())

    def test_with_no_session_open_it_refuses_at_1_naming_gz_mx_enter(self) -> None:
        # docs/user/manpages/mx-exit.md: "Checks the hangar is open (`marker.is_active`).
        # Fails closed (exit 1) if not"; Exit Codes 1, "no active session".
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            code, printed = self._exit(root)
            self.assertEqual(_read_ledger_events(root, "mx_session_closed"), [])
        self.assertEqual(code, 1, printed)
        # output-contract: ruling 97, the refusal names the verb that opens a session
        self.assertIn("gz mx enter", printed)
        self.assertNotIn("gz mx repair", printed)

    def test_an_unreadable_marker_refuses_at_1_naming_gz_mx_repair(self) -> None:
        # docs/user/manpages/mx-repair.md: an unreadable marker is what `gz mx repair`
        # repairs; ruling 156: the refusal is asserted, a crash fails by assertion.
        with TemporaryDirectory() as tmp:
            root = _mk_root_with_session(tmp)
            marker.marker_path(root).write_text("{not json", encoding="utf-8")
            code, printed = self._exit(root)
            self.assertEqual(_read_ledger_events(root, "mx_session_closed"), [])
        self.assertEqual(code, 1, printed)
        # output-contract: ruling 97, the refusal names the verb that recovers the marker
        self.assertIn("gz mx repair", printed)


if __name__ == "__main__":
    unittest.main()


class TestTheCloseNamesItsRts(SilencedConsoleTestCase):
    """Act 4 decision 5: `mx_session_closed` carries the return to service package it closes."""

    def _exit(self, root: Path) -> None:
        mx_exit_cmd(
            attestor="g0",
            operator_text="return it to service",
            project_root=root,
            _run_guards=_green_guard,
        )

    def test_the_close_carries_the_package_its_opening_cites(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            rts = enter_with_rts(reason="r", attestor="g0", inspection_scope=[], project_root=root)
            self._exit(root)
            (closed,) = _read_ledger_events(root, "mx_session_closed")
        self.assertEqual(closed["rts"], rts)

    def test_the_close_carries_the_package_its_binding_names(self) -> None:
        """A session opened before act 4 closes the package it was bound to (decision 4)."""
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            open_marker(root, marker.Marker(session_id="s-legacy", reason="r", attestor="g0"))
            Ledger(root / ".gzkit" / "ledger.jsonl").append(
                bound_event("s-legacy", "RTS-0001-harbor", "g0", "bind it")
            )
            self._exit(root)
            (closed,) = _read_ledger_events(root, "mx_session_closed")
        self.assertEqual(closed["rts"], "RTS-0001-harbor")


class TestTheExitNamesItsRtsOutputContract(SilencedConsoleTestCase):
    """GHI #1303's acceptance: `gz mx exit` names the package it closes."""

    # output-contract: the close line naming the package is the operator-facing rendering.

    def test_the_close_line_names_the_package(self) -> None:
        with TemporaryDirectory() as tmp:
            root = _mk_root(tmp)
            rts = enter_with_rts(reason="r", attestor="g0", inspection_scope=[], project_root=root)
            buffer = io.StringIO()
            with mock.patch(
                "gzkit.commands.mx_cmd.console", Console(file=buffer, width=400, color_system=None)
            ):
                mx_exit_cmd(
                    attestor="g0",
                    operator_text="return it to service",
                    project_root=root,
                    _run_guards=_green_guard,
                )
        self.assertIn(f"closes {rts}", buffer.getvalue())
