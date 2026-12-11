"""``Ledger.append`` is one transaction across writers and across a crash (GHI #953).

Two criticals, both surfaced by the OBPI-0.35.0-04 Step-4b round-6 adversary and
both reproduced against the real ``Ledger.append`` before anything was repaired:

1. **A failed append erased another writer's committed row.** The existence
   check, the length probe, the write and the rollback truncation were four
   unserialized steps over one shared file. Writer A probed the length, writer B
   appended and was told SUCCESS, A failed mid-write and truncated back to its
   own probe — deleting B's row after B's caller had already moved on.
2. **A truncated final row wedged every reader.** ``read_history`` raised
   ``JSONDecodeError`` on the fragment, and since ``latest_event`` reads before
   any write, a crash-recovery retry died before it could reach the intact
   journal that would have restored the witness. Measured worse than reported:
   ``append`` itself then WELDED the new row onto the fragment, corrupting a
   second record.

The assertions are on STORED BYTES and on what a reader replays — never on a
helper's return value. A helper agreeing while the file on disk has lost a
committed row is the whole defect.
"""

import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING
from unittest import mock

from gzkit.events import ProjectInitEvent
from gzkit.ledger import BoundaryRepair, Ledger, LedgerEvent, read_corrected_rows
from gzkit.validate_pkg.ledger_check import validate_ledger
from tests.commands.common import _isolated_git_env

if TYPE_CHECKING:
    from collections.abc import Callable

#: How long writer A holds the window open for writer B. Unserialized, B needs
#: microseconds and releases the wait itself; serialized, B cannot run at all
#: until A finishes, so this is the whole cost of the test under the fix.
_INTERLEAVE_WINDOW_SECONDS = 0.5

_SEED = (
    '{"schema":"gzkit.ledger.v1","event":"adr_created","id":"SEED",'
    '"ts":"2026-01-01T00:00:00+00:00"}\n'
)


def _event(artifact_id: str, ts: str) -> LedgerEvent:
    return LedgerEvent(event="adr_created", id=artifact_id, ts=ts)


def _stored_line(artifact_id: str, ts: str) -> str:
    """One record exactly as ``append`` serializes it, WITHOUT its terminator.

    Built from ``LedgerEvent`` rather than hand-written JSON so the fixture
    cannot drift from what the writer actually emits — the claim under test is
    about a record this store really produces, not about a string an author
    thought it produced. ``lane`` is carried because ``adr_created`` requires
    it, which is what lets the coherence test below assert that
    ``validate_ledger`` reports NOTHING against the row the reader was dropping.

    Returns:
        The compact JSON serialization of the ``adr_created`` event, with no trailing newline.

    """
    event = LedgerEvent.model_validate(
        {"event": "adr_created", "id": artifact_id, "ts": ts, "lane": "lite"}
    )
    return json.dumps(event.model_dump(), separators=(",", ":"))


def _ids_on_disk(path: Path) -> list[str]:
    """Every id the FILE carries, parsed independently of the reader under test."""
    ids: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.strip():
            ids.append(json.loads(raw)["id"])
    return ids


class TestConcurrentAppendDoesNotEraseACommittedRow(unittest.TestCase):
    """Critical 1 — the rollback may never truncate another transaction's bytes."""

    def _run_interleaving(self, ledger_path: Path) -> dict[str, str]:
        """Force writer A to fail mid-write while writer B tries to append.

        A's failure is injected at the write itself, which is the only point
        where the rollback can fire. B is released the moment A is inside its
        append, so B reaches the ledger during exactly the window the missing
        lock left open.

        Returns:
            Mapping of writer name (``"A"``, ``"B"``) to ``"success"`` or the ``OSError`` text it
            reported.

        """
        outcomes: dict[str, str] = {}
        a_inside = threading.Event()
        b_done = threading.Event()
        real_open = Path.open

        def failing_open(self: Path, *args: object, **kwargs: object):
            handle = real_open(self, *args, **kwargs)  # ty: ignore[no-matching-overload]
            mode = kwargs.get("mode", args[0] if args else "r")
            if mode == "a" and threading.current_thread().name == "A":
                # A is now past its length probe and about to write. Hold here
                # so B has the whole window the missing lock left open.
                #
                # The wait is BOUNDED because the two outcomes are different
                # shapes, not different timings: unserialized, B finishes in
                # microseconds and releases this immediately; serialized, B is
                # blocked on the lock A holds and can only run once A is done,
                # so the wait must time out for the test to finish at all. A
                # deadlock under the fix is the honest cost of forcing the
                # interleaving the fix prevents.
                a_inside.set()
                b_done.wait(_INTERLEAVE_WINDOW_SECONDS)
                return _FailingWriter(handle)
            return handle

        class _FailingWriter:
            """Writes raise; truncate/flush/close reach the real handle."""

            def __init__(self, inner) -> None:
                self._inner = inner

            def write(self, _text: str) -> int:
                raise OSError("injected partial write")

            def truncate(self, size: int) -> int:
                return self._inner.truncate(size)

            def flush(self) -> None:
                self._inner.flush()

            def __enter__(self):
                return self

            def __exit__(self, *_exc: object) -> bool:
                self._inner.close()
                return False

        def writer_a() -> None:
            try:
                Ledger(ledger_path).append(_event("A-ROW", "2026-01-02T00:00:00+00:00"))
                outcomes["A"] = "success"
            except OSError as exc:
                outcomes["A"] = f"OSError: {exc}"

        def writer_b() -> None:
            a_inside.wait(5)
            try:
                Ledger(ledger_path).append(_event("B-ROW", "2026-01-03T00:00:00+00:00"))
                outcomes["B"] = "success"
            except OSError as exc:
                outcomes["B"] = f"OSError: {exc}"
            finally:
                b_done.set()

        Path.open = failing_open
        try:
            thread_a = threading.Thread(target=writer_a, name="A")
            thread_b = threading.Thread(target=writer_b, name="B")
            thread_a.start()
            thread_b.start()
            thread_a.join(30)
            thread_b.join(30)
        finally:
            Path.open = real_open
        return outcomes

    def test_a_failed_append_leaves_the_other_writers_row_on_disk(self) -> None:
        """B reported success, so B's row must still be there once A rolls back.

        This is the property the missing lock broke, and it is asserted on the
        file rather than on either writer's return: B's caller was told the row
        was durable, and a durability claim that a sibling transaction can undo
        is not a durability claim.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")

            outcomes = self._run_interleaving(path)

            self.assertEqual(outcomes.get("B"), "success")
            self.assertIn("injected partial write", outcomes.get("A", ""))
            self.assertEqual(_ids_on_disk(path), ["SEED", "B-ROW"])

    def test_the_failed_writers_own_row_is_still_rolled_back(self) -> None:
        """Serialization must not cost the rollback GHI #687 established.

        The repair widens the window the rollback runs in; it must not turn a
        failed append into a committed one.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")

            self._run_interleaving(path)

            self.assertNotIn("A-ROW", _ids_on_disk(path))
            self.assertTrue(path.read_text(encoding="utf-8").endswith("\n"))


class TestTrailingFragmentRecovery(unittest.TestCase):
    """Critical 2 — an unterminated final line is residue, and must not wedge the store."""

    def _seeded(self, tmp: str, tail: str) -> Path:
        path = Path(tmp) / "ledger.jsonl"
        path.write_text(_SEED + tail, encoding="utf-8")
        return path

    def test_every_reader_replays_past_an_unterminated_final_line(self) -> None:
        """The strict reader raising here is what stranded crash recovery.

        ``latest_event`` reads BEFORE any write, so a retry died on the fragment
        and never reached the journal holding the witness — and died identically
        on every subsequent retry.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = self._seeded(tmp, '{"schema":"gzkit.ledger.v1","event":"adr_cre')
            ledger = Ledger(path)

            self.assertEqual([event.id for event in ledger.read_history()], ["SEED"])
            self.assertIsNotNone(ledger.latest_event("SEED"))

    def test_append_discards_the_fragment_instead_of_welding_onto_it(self) -> None:
        """Appending after a crash produced TWO broken rows, not one.

        The new line was concatenated onto the fragment, so the recovery attempt
        corrupted a record that would otherwise have been readable.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = self._seeded(tmp, '{"schema":"gzkit.ledger.v1","event":"adr_cre')

            Ledger(path).append(_event("RECOVER", "2026-01-04T00:00:00+00:00"))

            self.assertEqual(_ids_on_disk(path), ["SEED", "RECOVER"])

    def test_a_committed_row_is_never_discarded_as_a_fragment(self) -> None:
        """The boundary must be the terminator, not "the last line looks odd".

        Every row ``append`` reports as written carries its newline, so a clean
        file has nothing past the final one and recovery is a no-op.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = self._seeded(tmp, "")

            self.assertEqual(Ledger(path).restore_record_boundary(), BoundaryRepair("intact", 0))
            self.assertEqual(_ids_on_disk(path), ["SEED"])

    def test_a_file_that_is_entirely_a_fragment_is_emptied_not_half_kept(self) -> None:
        """No newline anywhere means no committed row anywhere."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text('{"schema":"gzkit.ledger', encoding="utf-8")

            repair = Ledger(path).restore_record_boundary()

            self.assertEqual(repair, BoundaryRepair("discarded", 23))
            self.assertEqual(path.read_text(encoding="utf-8"), "")

    def test_recovery_is_reported_rather_than_silent(self) -> None:
        """After the append the fragment is gone and the validator sees nothing.

        ``gz validate --ledger`` reports the fragment as invalid JSON only while
        it exists, so the append that removes it owes the operator the notice —
        otherwise a crash leaves no trace on any surface.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = self._seeded(tmp, '{"schema":"gzkit.led')
            script = (
                "import sys;"
                "from pathlib import Path;"
                "from gzkit.ledger import Ledger, LedgerEvent;"
                f"Ledger(Path({str(path)!r})).append("
                "LedgerEvent(event='adr_created', id='R',"
                " ts='2026-01-04T00:00:00+00:00'))"
            )
            result = subprocess.run(  # noqa: S603
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                errors="replace",
                check=True,
            )

            self.assertIn("interrupted append", result.stderr)
            self.assertIn("20 byte(s)", result.stderr)

    def test_a_killed_writer_leaves_a_store_the_next_writer_can_use(self) -> None:
        """The adversary's named regression: SIGKILL between partial write and rollback.

        A signal-killed process runs no ``except OSError``, so this is the one
        path that can leave a fragment behind at all. Uses a real subprocess and
        a real kill rather than a hand-written fragment, because the claim is
        about what an interrupted APPEND leaves, not about what a fixture says
        it leaves.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")
            # THE KILL IS ABRUPT ON BOTH PLATFORMS; ONLY ITS SPELLING DIFFERS.
            # `signal.SIGKILL` does not exist on Windows, so this raised
            # `AttributeError` there and the process exited 1 -- the assertion
            # below then read `1 != -9` and reported a durability regression
            # where the only difference was the POSIX encoding of a kill
            # (GHI #982). `os._exit` is the portable equivalent for what this
            # test needs: immediate termination with no unwinding, no `finally`,
            # no buffer flush beyond the explicit one above. SIGKILL is kept
            # where it exists because it is the stronger witness -- it cannot be
            # caught by the interpreter at all.
            script = (
                "import os, signal;"
                "from pathlib import Path;"
                "from gzkit.ledger import Ledger, LedgerEvent;"
                "import gzkit.ledger as mod;"
                "real = Path.open;\n"
                "def killing(self, *a, **k):\n"
                "    h = real(self, *a, **k)\n"
                "    mode = k.get('mode', a[0] if a else 'r')\n"
                "    if mode == 'a':\n"
                '        h.write(\'{"schema":"gzkit.ledger.v1","eve\')\n'
                "        h.flush()\n"
                "        kill = getattr(signal, 'SIGKILL', None)\n"
                "        os.kill(os.getpid(), kill) if kill else os._exit(137)\n"
                "    return h\n"
                "Path.open = killing\n"
                f"Ledger(Path({str(path)!r})).append("
                "LedgerEvent(event='adr_created', id='DOOMED',"
                " ts='2026-01-02T00:00:00+00:00'))"
            )
            killed = subprocess.run(  # noqa: S603
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
            )

            # The SUBJECT is what an interrupted append leaves behind, so the
            # binding assertion is that the writer died mid-append -- not which
            # integer the platform uses to say so. The POSIX encoding is still
            # pinned where it exists, so this keeps the stronger claim there
            # rather than trading it for portability.
            self.assertNotEqual(killed.returncode, 0, msg=killed.stderr)
            if hasattr(signal, "SIGKILL"):
                self.assertEqual(killed.returncode, -signal.SIGKILL)
            self.assertFalse(path.read_text(encoding="utf-8").endswith("\n"))

            Ledger(path).append(_event("AFTER", "2026-01-03T00:00:00+00:00"))

            self.assertEqual(_ids_on_disk(path), ["SEED", "AFTER"])
            self.assertEqual([event.id for event in Ledger(path).read_history()], ["SEED", "AFTER"])


class TestACompleteRecordMissingItsSeparatorIsNotResidue(unittest.TestCase):
    """GHI #953 regression — the writer's convention proved nothing about stored bytes.

    The first cut of the fragment repair read *bytes past the final newline* as
    *an interrupted append*, on the reasoning that ``append`` terminates every
    row it writes. That is true of rows ``append`` wrote and says nothing about
    a file an editor, a ``printf``, a partial restore, or a crash between the
    closing brace and the newline left behind. A complete, schema-valid row
    stored without its separator was therefore invisible to ``read_history``
    and DELETED by the next ``append`` — while ``validate_ledger`` and
    ``read_corrected_rows`` both went on reporting it, so no surface said the
    row had gone.

    The discriminator is now the parse, which is exact for this writer: an
    interrupted write leaves a proper prefix of a serialized JSON object, and no
    proper prefix of a JSON object parses as one.
    """

    def _ledger_containing(self, tmp: str, text: str) -> Path:
        path = Path(tmp) / "ledger.jsonl"
        path.write_text(text, encoding="utf-8")
        return path

    def test_a_lone_complete_record_without_its_newline_survives_append(self) -> None:
        """A one-row file whose only row lacks a terminator loses that row.

        This is the smallest possible instance and the worst: the whole ledger
        was replaced by the row being appended.
        """
        with tempfile.TemporaryDirectory() as tmp:
            stored = _stored_line("ADR-0.1.0-only", "2026-01-01T00:00:00+00:00")
            path = self._ledger_containing(tmp, stored)

            Ledger(path).append(_event("ADR-0.9.0-new", "2026-01-05T00:00:00+00:00"))

            self.assertEqual(_ids_on_disk(path), ["ADR-0.1.0-only", "ADR-0.9.0-new"])

    def test_a_complete_record_without_its_newline_after_earlier_rows_survives_append(
        self,
    ) -> None:
        """The same loss with history in front of it, which is the live shape.

        A real ledger is thousands of rows; the one at risk is whichever was
        written last. Asserting only the single-row file would leave the
        backward scan for the record boundary unexercised.
        """
        with tempfile.TemporaryDirectory() as tmp:
            first = _stored_line("ADR-0.1.0-first", "2026-01-01T00:00:00+00:00")
            last = _stored_line("ADR-0.2.0-last", "2026-01-02T00:00:00+00:00")
            path = self._ledger_containing(tmp, f"{first}\n{last}")

            Ledger(path).append(_event("ADR-0.9.0-new", "2026-01-05T00:00:00+00:00"))

            self.assertEqual(
                _ids_on_disk(path),
                ["ADR-0.1.0-first", "ADR-0.2.0-last", "ADR-0.9.0-new"],
            )

    def test_the_file_is_left_parseable_row_by_row_after_append(self) -> None:
        """Every row must stand alone afterwards, terminator included.

        Preserving the row's BYTES while welding the next one onto it would
        satisfy an id census and still corrupt the store, so the check is that
        each line decodes on its own and the file ends on a boundary.
        """
        with tempfile.TemporaryDirectory() as tmp:
            stored = _stored_line("ADR-0.1.0-only", "2026-01-01T00:00:00+00:00")
            path = self._ledger_containing(tmp, stored)

            Ledger(path).append(_event("ADR-0.9.0-new", "2026-01-05T00:00:00+00:00"))

            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.endswith("\n"))
            lines = text.splitlines()
            self.assertEqual(len(lines), 2)
            for line in lines:
                self.assertIsInstance(json.loads(line), dict)

    def test_every_reader_agrees_about_a_complete_record_missing_its_newline(
        self,
    ) -> None:
        """The defect was a DISAGREEMENT between readers, and that is what is fixed.

        ``validate_ledger`` and ``read_corrected_rows`` split on lines and saw
        the row; ``read_history`` skipped it. A row the validator reports as
        clean while the strict reader denies it exists is the state that let the
        writer delete it without any surface objecting.
        """
        with tempfile.TemporaryDirectory() as tmp:
            stored = _stored_line("ADR-0.1.0-only", "2026-01-01T00:00:00+00:00")
            path = self._ledger_containing(tmp, stored)

            self.assertEqual(validate_ledger(path), [])
            self.assertEqual([row["id"] for row in read_corrected_rows(path)], ["ADR-0.1.0-only"])
            self.assertEqual(
                [event.id for event in Ledger(path).read_history()],
                ["ADR-0.1.0-only"],
            )

    def test_the_repair_supplies_the_separator_rather_than_dropping_the_row(self) -> None:
        """Named at the repair itself, so the outcome cannot be inferred from a byte count.

        ``discarded`` and ``terminated`` differ in what they do to the file, not
        in how many bytes they looked at — asserting the count alone would pass
        for either.
        """
        with tempfile.TemporaryDirectory() as tmp:
            stored = _stored_line("ADR-0.1.0-only", "2026-01-01T00:00:00+00:00")
            path = self._ledger_containing(tmp, stored)

            repair = Ledger(path).restore_record_boundary()

            self.assertEqual(repair, BoundaryRepair("terminated", len(stored)))
            self.assertEqual(path.read_text(encoding="utf-8"), f"{stored}\n")

    def test_a_truncated_record_is_still_discarded(self) -> None:
        """The control on the repair: preserving everything is the opposite failure.

        A guard that answered "keep it" unconditionally would pass every test
        above. What separates the two cases is the parse, so the fixture here is
        a genuine PREFIX of the same record the sibling tests store whole.
        """
        with tempfile.TemporaryDirectory() as tmp:
            first = _stored_line("ADR-0.1.0-first", "2026-01-01T00:00:00+00:00")
            partial = _stored_line("ADR-0.2.0-last", "2026-01-02T00:00:00+00:00")[:60]
            path = self._ledger_containing(tmp, f"{first}\n{partial}")

            repair = Ledger(path).restore_record_boundary()

            self.assertEqual(repair, BoundaryRepair("discarded", len(partial)))
            self.assertEqual(_ids_on_disk(path), ["ADR-0.1.0-first"])

    def test_no_prefix_of_a_stored_record_can_pass_the_discriminator(self) -> None:
        """The proof the repair rests on, exercised rather than asserted in prose.

        ``append`` writes ``json.dumps(...) + chr(10)``, so an interrupted write
        leaves a proper prefix of a serialized JSON object. The repair keeps a
        trailing segment only when it parses as an object, which is safe exactly
        because no such prefix does. Sweeping every cut point is what makes that
        a measured property of this writer's output rather than a claim about
        JSON in general.
        """
        stored = _stored_line("ADR-0.1.0-swept", "2026-01-01T00:00:00+00:00")

        for cut in range(1, len(stored)):
            with tempfile.TemporaryDirectory() as tmp:
                path = self._ledger_containing(tmp, stored[:cut])
                repair = Ledger(path).restore_record_boundary()
                self.assertEqual(
                    repair.action,
                    "discarded",
                    f"prefix of length {cut} was kept as a complete record",
                )

        with tempfile.TemporaryDirectory() as tmp:
            path = self._ledger_containing(tmp, stored)
            self.assertEqual(Ledger(path).restore_record_boundary().action, "terminated")

    def test_termination_is_reported_rather_than_silent(self) -> None:
        """A file that ended mid-record is evidence, even when nothing is lost.

        Either a run died between the write and its newline, or a writer that is
        not ``append`` touched the system-of-record. Once the separator is
        supplied there is no trace left on any other surface, so the append that
        supplies it owes the operator the notice.
        """
        with tempfile.TemporaryDirectory() as tmp:
            stored = _stored_line("ADR-0.1.0-only", "2026-01-01T00:00:00+00:00")
            path = self._ledger_containing(tmp, stored)
            script = (
                "from pathlib import Path;"
                "from gzkit.ledger import Ledger, LedgerEvent;"
                f"Ledger(Path({str(path)!r})).append("
                "LedgerEvent(event='adr_created', id='R',"
                " ts='2026-01-04T00:00:00+00:00'))"
            )
            result = subprocess.run(  # noqa: S603
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                errors="replace",
                check=True,
            )

            self.assertIn("missing final newline", result.stderr)
            self.assertIn("no row was discarded", result.stderr)


class TestLockSidecarIsNotCommittable(unittest.TestCase):
    """The sidecar sits beside a TRACKED file, so it must be ignored by name."""

    def test_the_sidecar_the_lock_actually_opens_is_gitignored(self) -> None:
        """Named from the primitive's own construction, never transcribed.

        A hand-written name agrees with its author rather than with the code, so
        a lock that moved its sidecar would leave this witness green while every
        governance event dirtied the tree. ``git check-ignore`` matches on path
        text, so nothing needs to exist.
        """
        repo_root = Path(__file__).resolve().parents[1]
        opened: list[str] = []
        real_open = Path.open

        def spy(self: Path, *args: object, **kwargs: object):
            opened.append(self.name)
            return real_open(self, *args, **kwargs)  # ty: ignore[no-matching-overload]

        with tempfile.TemporaryDirectory() as tmp:
            from gzkit.file_lock import exclusive_file_lock

            probe = Path(tmp) / "ledger.jsonl"
            Path.open = spy
            try:
                with exclusive_file_lock(probe):
                    pass
            finally:
                Path.open = real_open

        self.assertEqual(opened, ["ledger.jsonl.lock"])
        result = subprocess.run(  # noqa: S603
            ["git", "check-ignore", "-q", f".gzkit/{opened[0]}"],
            cwd=repo_root,
            check=False,
            env=_isolated_git_env(),
        )
        self.assertEqual(result.returncode, 0, f".gzkit/{opened[0]} is not gitignored")


def _appended_rows(path: Path) -> list[dict[str, object]]:
    """Every stored row, read back the way a reader replays them."""
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


class TestTsIsFixedUnderTheWriteLock(unittest.TestCase):
    """The value that orders the ledger is stamped by the writer, not the caller.

    ``ts`` was fixed by ``default_factory`` when a caller BUILT an event, while
    the lock that serializes the write is taken later inside ``append``. Any two
    writers whose build order disagreed with their lock order therefore wrote a
    descending pair — the ordering invariant ``validate_ledger`` witnesses
    (GHI #812), broken by its own producer (GHI #1074).
    """

    def test_ts_is_stamped_at_write_not_at_construction(self) -> None:
        """Appending decides ``ts``, so build order cannot invert file order.

        The deterministic cut of the race: build two events, append them in the
        opposite order. Under a construction-time stamp the file is guaranteed
        descending; under a write-time stamp it cannot be.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            built_first = LedgerEvent(event="adr_created", id="BUILT-FIRST")
            time.sleep(0.002)
            built_second = LedgerEvent(event="adr_created", id="BUILT-SECOND")

            self.assertLess(
                datetime.fromisoformat(built_first.ts).astimezone(UTC),
                datetime.fromisoformat(built_second.ts).astimezone(UTC),
                "precondition: the two builds must differ, or this test proves nothing",
            )

            ledger = Ledger(path)
            ledger.append(built_second)
            ledger.append(built_first)

            written = [
                r for r in _appended_rows(path) if r["id"] in {"BUILT-FIRST", "BUILT-SECOND"}
            ]

        self.assertEqual(
            [r["id"] for r in written],
            ["BUILT-SECOND", "BUILT-FIRST"],
            "append order is the file order under test",
        )
        stamps = [datetime.fromisoformat(str(r["ts"])) for r in written]
        self.assertEqual(
            stamps, sorted(stamps), "the row written second must not precede the first"
        )

    def test_concurrent_appends_land_non_decreasing_in_ts(self) -> None:
        """Under real lock contention the stored file is ordered by ``ts``.

        The invariant stated over concurrent writers rather than over one
        mechanism: whichever order the lock is granted in, the bytes on disk
        replay non-decreasing. Builds are staggered so no two writers share an
        instant, which is what made the pre-fix inversion reachable at all;
        ``test_ts_is_stamped_at_write_not_at_construction`` is the deterministic
        control for the same mechanism.
        """
        writers = 8
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            ready = threading.Barrier(writers)
            failures: list[str] = []

            def writer(index: int) -> None:
                # Build order is strictly increasing by index; the race is only
                # over who reaches the lock first once the barrier releases.
                time.sleep(index * 0.002)
                event = LedgerEvent(event="adr_created", id=f"W{index:02d}")
                try:
                    ready.wait(10)
                    Ledger(path).append(event)
                except (OSError, threading.BrokenBarrierError) as exc:
                    failures.append(f"W{index:02d}: {exc}")

            threads = [
                threading.Thread(target=writer, args=(index,), name=f"W{index:02d}")
                for index in range(writers)
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(30)

            rows = _appended_rows(path)

        self.assertEqual(failures, [], "no writer may fail")
        stored = {str(r["id"]) for r in rows}
        self.assertTrue(
            {f"W{index:02d}" for index in range(writers)} <= stored,
            "every writer's row must survive",
        )
        stamps = [datetime.fromisoformat(str(r["ts"])) for r in rows]
        self.assertEqual(stamps, sorted(stamps), "stored rows must replay non-decreasing in ts")

    def test_an_explicitly_supplied_ts_is_preserved(self) -> None:
        """A caller that states ``ts`` keeps it; only an unstated one is stamped.

        Re-parsed rows and deliberate fixtures carry a ``ts`` that means
        something, so the writer may not overwrite it. Without this boundary,
        stamping at write time would silently rewrite history on any
        round-trip.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            stated = "2026-01-02T03:04:05+00:00"
            Ledger(path).append(LedgerEvent(event="adr_created", id="STATED", ts=stated))

            written = [r for r in _appended_rows(path) if r["id"] == "STATED"]

        self.assertEqual([r["ts"] for r in written], [stated])


class TestAppendManyIsOneTransaction(unittest.TestCase):
    """Several rows of one act are one write: one lock, one fsync, one rollback.

    An act that booked its rows one ``append`` at a time stranded the rest when a
    failure struck after the first; ``append_many`` makes the act all-or-nothing.
    """

    def test_a_failed_batch_restores_the_pre_write_length(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")
            events = [LedgerEvent(event="adr_created", id=f"B{index}") for index in range(3)]
            with (
                mock.patch("gzkit.ledger.os.fsync", side_effect=OSError(28, "disk full")),
                self.assertRaises(OSError),
            ):
                Ledger(path).append_many(events)
            self.assertEqual(path.read_text(encoding="utf-8"), _SEED)

    def test_the_batch_is_made_durable_by_one_fsync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")
            events = [LedgerEvent(event="adr_created", id=f"B{index}") for index in range(3)]
            real = os.fsync
            files: list[int] = []

            def fsync(fd: int) -> None:
                # Only the FILE barrier is the row's; the directory-entry barrier is not
                # an ``os.fsync`` on every platform (GHI #982), so it is not counted.
                if stat.S_ISREG(os.fstat(fd).st_mode):
                    files.append(fd)
                real(fd)

            with mock.patch("gzkit.ledger.os.fsync", fsync):
                Ledger(path).append_many(events)
            self.assertEqual(len(files), 1)
            self.assertEqual(_ids_on_disk(path), ["SEED", "B0", "B1", "B2"])

    def test_unstated_ts_are_stamped_under_the_lock_in_non_descending_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            built_first = LedgerEvent(event="adr_created", id="BUILT-FIRST")
            # Read before the write: the write stamps the committed ts back (ruling 278).
            built_first_at = built_first.ts
            time.sleep(0.002)
            built_second = LedgerEvent(event="adr_created", id="BUILT-SECOND")
            stated = _event("STATED", "2026-01-02T03:04:05+00:00")
            Ledger(path).append_many([built_second, stated, built_first])
            rows = _appended_rows(path)
        self.assertEqual([r["id"] for r in rows], ["BUILT-SECOND", "STATED", "BUILT-FIRST"])
        self.assertEqual(rows[1]["ts"], "2026-01-02T03:04:05+00:00")
        stamps = [datetime.fromisoformat(str(rows[i]["ts"])).astimezone(UTC) for i in (0, 2)]
        self.assertEqual(
            stamps, sorted(stamps), "the row written second must not precede the first"
        )
        self.assertLess(
            datetime.fromisoformat(built_first_at).astimezone(UTC),
            stamps[0],
            "an unstated ts is fixed at the write, not at construction",
        )

    def test_an_empty_batch_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger" / "ledger.jsonl"
            Ledger(path).append_many([])
            self.assertFalse(path.parent.exists())


def _built_then_later(event_id: str) -> tuple[LedgerEvent, str]:
    """Build an unstated event and let the clock move, so its build ts cannot be the write's."""
    event = LedgerEvent(event="adr_created", id=event_id)
    built = event.ts
    time.sleep(0.002)
    return event, built


class TestABookedEventCarriesTheCommittedTs(unittest.TestCase):
    """What a producer holds after booking is the row the ledger committed (GHI #1420).

    ``append`` fixes an unstated ``ts`` under its lock (GHI #1074) and returned
    nothing, so a producer that printed, returned or keyed on its event reported a
    construction-time ``ts`` no row carries. RP-12 ruling 278: the writer returns
    its rows as committed and writes each stamp back onto the caller's event, and
    a frozen typed event is booked through ``Ledger.book``.
    """

    def test_append_returns_the_committed_row(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            event, _ = _built_then_later("RETURNED")
            row = Ledger(path).append(event)
            (stored,) = [r for r in _appended_rows(path) if r["id"] == "RETURNED"]
        self.assertEqual(row.ts, stored["ts"])

    def test_append_writes_the_committed_ts_back_onto_the_callers_event(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            event, built = _built_then_later("HELD")
            Ledger(path).append(event)
            (stored,) = [r for r in _appended_rows(path) if r["id"] == "HELD"]
        self.assertNotEqual(built, stored["ts"], "precondition: the write re-stamped the row")
        self.assertEqual(event.ts, stored["ts"])

    def test_append_many_returns_every_row_as_committed_in_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            first, _ = _built_then_later("FIRST")
            stated = _event("STATED", "2026-01-02T03:04:05+00:00")
            second, _ = _built_then_later("SECOND")
            rows = Ledger(path).append_many([first, stated, second])
            stored = _appended_rows(path)
        self.assertEqual([(r.id, r.ts) for r in rows], [(s["id"], s["ts"]) for s in stored])
        self.assertEqual([first.ts, second.ts], [stored[0]["ts"], stored[2]["ts"]])

    def test_a_stated_ts_is_returned_and_kept_as_given(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            stated = "2026-01-02T03:04:05+00:00"
            event = _event("STATED", stated)
            row = Ledger(path).append(event)
        self.assertEqual((row.ts, event.ts), (stated, stated))

    def test_a_failed_write_leaves_the_callers_event_unstamped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")
            event, built = _built_then_later("FAILED")
            with (
                mock.patch("gzkit.ledger.os.fsync", side_effect=OSError(28, "disk full")),
                self.assertRaises(OSError),
            ):
                Ledger(path).append(event)
        self.assertEqual(event.ts, built)
        self.assertNotIn("ts", event.model_fields_set, "a retry is stamped at its own write")

    def test_book_returns_the_typed_event_carrying_the_committed_ts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            typed = ProjectInitEvent(event="project_init", id="TYPED", mode="lite")
            built = typed.ts
            time.sleep(0.002)
            booked = Ledger(path).book(typed)
            (stored,) = [r for r in _appended_rows(path) if r["id"] == "TYPED"]
        self.assertNotEqual(built, stored["ts"], "precondition: the write re-stamped the row")
        self.assertIsInstance(booked, ProjectInitEvent)
        self.assertEqual(booked.ts, stored["ts"])
        self.assertEqual(booked.model_dump() | {"ts": built}, typed.model_dump())

    def test_a_written_back_stamp_is_not_a_stated_ts(self) -> None:
        # Ruling 278 keeps a CALLER-stated ts; the writer's stamp is not one, so a second
        # append of the same object is stamped at its own write (GHI #1074 ordering).
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Ledger(Path(tmp) / "ledger.jsonl")
            event, _ = _built_then_later("AGAIN")
            first = ledger.append(event).ts
            time.sleep(0.002)
            second = ledger.append(event).ts
            typed = ProjectInitEvent(event="project_init", id="TYPED", mode="lite")
            booked = ledger.book(typed)
            time.sleep(0.002)
            rebooked = ledger.book(booked)
            stored = [r["ts"] for r in _appended_rows(Path(tmp) / "ledger.jsonl")]
        self.assertLess(
            datetime.fromisoformat(first).astimezone(UTC),
            datetime.fromisoformat(second).astimezone(UTC),
        )
        self.assertLess(
            datetime.fromisoformat(booked.ts).astimezone(UTC),
            datetime.fromisoformat(rebooked.ts).astimezone(UTC),
        )
        self.assertEqual(stored, [first, second, booked.ts, rebooked.ts])

    def test_book_keeps_a_typed_events_stated_ts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            stated = "2026-01-02T03:04:05+00:00"
            typed = ProjectInitEvent(event="project_init", id="TYPED", mode="lite", ts=stated)
            booked = Ledger(path).book(typed)
            (stored,) = [r for r in _appended_rows(path) if r["id"] == "TYPED"]
        self.assertEqual((booked.ts, stored["ts"]), (stated, stated))


class _RefusedError(Exception):
    """A check's refusal: what ``book_checked`` must let through having written nothing."""


def _only_once(artifact_id: str) -> Callable[[Ledger], ProjectInitEvent]:
    """A check that refuses a second row for *artifact_id* and composes the first.

    Returns:
        The compose callable ``book_checked`` runs under the write lock.

    """

    def compose(ledger: Ledger) -> ProjectInitEvent:
        if any(row.id == artifact_id for row in ledger.read_history()):
            raise _RefusedError(artifact_id)
        return ProjectInitEvent(event="project_init", id=artifact_id, mode="lite")

    return compose


class TestACheckedBookingIsOneActUnderTheWriteLock(unittest.TestCase):
    """``Ledger.book_checked``: the check and the append hold the one write lock (GHI #1451).

    A writer that read and checked the ledger, then appended under a lock taken only
    for the write, booked on a reading another writer had already made stale: two
    orders closed on one landed commit, and a freeze booked on a REQ a landed close
    had just come to hold (RO-0002 review round 2). The assertions are on stored rows.
    """

    def test_a_refusing_check_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")
            before = path.read_bytes()

            def refuse(_ledger: Ledger) -> ProjectInitEvent:
                refusal = "no"
                raise _RefusedError(refusal)

            with self.assertRaises(_RefusedError):
                Ledger(path).book_checked(refuse)
            self.assertEqual(path.read_bytes(), before)

    def test_the_check_reads_a_row_committed_after_this_ledger_cached_its_reading(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")
            ledger = Ledger(path)
            self.assertEqual([row.id for row in ledger.read_history()], ["SEED"])
            Ledger(path).book(ProjectInitEvent(event="project_init", id="ONLY", mode="lite"))
            with self.assertRaises(_RefusedError):
                ledger.book_checked(_only_once("ONLY"))
            self.assertEqual(_ids_on_disk(path), ["SEED", "ONLY"])

    def test_the_booked_event_carries_the_committed_ts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            booked = Ledger(path).book_checked(_only_once("ONLY"))
            (stored,) = [r for r in _appended_rows(path) if r["id"] == "ONLY"]
        self.assertIsInstance(booked, ProjectInitEvent)
        self.assertEqual(booked.ts, stored["ts"])

    def test_two_writers_whose_checks_forbid_a_second_row_book_exactly_one(self) -> None:
        """The first holds the lock inside its check while the second is started.

        Unserialized, the second checks at once, finds no row and books one too;
        serialized, it waits for the lock, so the first's bounded wait runs out, the
        first books, and the second's check reads that row and refuses.
        """
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text(_SEED, encoding="utf-8")
            first_inside = threading.Event()
            second_checked = threading.Event()
            outcomes: dict[str, str] = {}

            def first(ledger: Ledger) -> ProjectInitEvent:
                event = _only_once("ONLY")(ledger)
                first_inside.set()
                second_checked.wait(_INTERLEAVE_WINDOW_SECONDS)
                return event

            def second(ledger: Ledger) -> ProjectInitEvent:
                try:
                    return _only_once("ONLY")(ledger)
                finally:
                    second_checked.set()

            def writer(name: str, compose: Callable[[Ledger], ProjectInitEvent]) -> None:
                try:
                    Ledger(path).book_checked(compose)
                    outcomes[name] = "booked"
                except _RefusedError:
                    outcomes[name] = "refused"

            thread_a = threading.Thread(target=writer, args=("first", first))
            thread_b = threading.Thread(target=writer, args=("second", second))
            thread_a.start()
            first_inside.wait(5)
            thread_b.start()
            thread_a.join(30)
            thread_b.join(30)
            self.assertEqual(_ids_on_disk(path), ["SEED", "ONLY"])
        self.assertEqual(outcomes, {"first": "booked", "second": "refused"})


if __name__ == "__main__":  # pragma: no cover - unittest entry point
    unittest.main()
