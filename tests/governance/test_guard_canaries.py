"""GHI #1154 item 5 — a reviewed mutant is bound to each registered claim.

A claim's proof can be erased without anyone deciding to: the guard changes, or the test that
kills a mutant of it is renamed, weakened or deleted. Operator ruling (defaults taken
2026-10-01, "approve all three"): a canary is bound by a hash of the guard's code (its source
less docstrings and comments, GHI #1311), the claim and the designated failing test id. These
tests derive from that ruling: they hold the live registry to its binding and drive each way a
binding can go stale.

The kill sweep over the whole live registry is the `Guard canary sweep` step of
`gz check --full` (GHI #1191). It ran here as one test, 22 mutants in series, and set the
unit tier's wall time. What stays here drives the sweep's own verdicts on a planted tree.
"""

import contextlib
import functools
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from gzkit import guard_canary as gc
from gzkit.core import exceptions as gz_errors
from gzkit.enforcement import production_enforcement_registry
from gzkit.guard_canary import Canary, CanaryMutation
from gzkit.models.catalog import load_catalog
from gzkit.mx.alarms import alarms_off
from gzkit.red_witness import WITNESS_TREES_ENV, NestedWitnessError
from gzkit.registries import registry_path
from tests.witness_marker import marker_above

_ROOT = Path(__file__).resolve().parents[2]
_GUARD = "gzkit.guard_canary:binding_hash"
_CLAIM = "arb-receipt-red-run-refused"
_PASSING_TEST = "tests.governance.test_guard_canaries.TestBindingHash.test_the_hash_is_stable"


def _resolved(guard: str) -> tuple[str, Path]:
    """Return the guard's (source, file), failing the test when it does not resolve."""
    found = gc.resolve_guard(guard)
    if found is None:
        raise AssertionError(f"guard {guard!r} does not resolve")
    return found


@functools.cache
def _live_copy() -> Path:
    """Return a temporary copy of this tree, made once for the module.

    A sweep never witnesses the tree its own test runs in (GHI #1422): inside a red run of
    this commit that tree is already being witnessed, and the sweep is refused. The copy
    is what the sweep copies, so it carries every canary and test of the live tree.

    Returns:
        The copy's root, removed when the module's tests end.

    """
    tmp = tempfile.TemporaryDirectory()
    # LIFO: the cache is cleared after the copy is removed, so a later suite of this
    # module builds a fresh copy rather than reading a removed one.
    unittest.addModuleCleanup(_live_copy.cache_clear)
    unittest.addModuleCleanup(tmp.cleanup)
    copy = Path(tmp.name)
    gc._copy_tree(_ROOT, copy)
    return copy


_RESOLVE_GUARD = gc.resolve_guard


def _resolve_in_copy(guard: str) -> tuple[str, Path] | None:
    """Resolve *guard* as imported, then name its file in the copy rather than this tree."""
    found = _RESOLVE_GUARD(guard)
    if found is None:
        return None
    source, path = found
    return source, _live_copy() / path.resolve().relative_to(_ROOT)


@contextlib.contextmanager
def _sweeping_the_copy():
    """Point the sweep at the copy: its guard files resolve there, not in this tree.

    Yields:
        The copy's root, to pass to ``run_canaries``.

    """
    with mock.patch.object(gc, "resolve_guard", _resolve_in_copy):
        yield _live_copy()


def _registered() -> set[str]:
    return {r.claim_id for r in production_enforcement_registry()}


def _canary(**overrides) -> Canary:
    """Return a canary bound to ``binding_hash`` itself, with *overrides* applied."""
    source, _ = _resolved(_GUARD)
    fields = {
        "claim_id": _CLAIM,
        "guard": _GUARD,
        "failing_test": _PASSING_TEST,
        "mutation": CanaryMutation(
            find='"\\n".join((guard_source,', replace='"\\n".join((', label="m"
        ),
        "authority": "test",
    }
    fields.update(overrides)
    fields.setdefault(
        "binding_sha256",
        gc.binding_hash(source, str(fields["claim_id"]), str(fields["failing_test"])),
    )
    return Canary.model_validate(fields)


class _Project:
    """A throwaway project root holding a canary registry and its roster."""

    def __init__(self, canaries: list[Canary], roster: list[str]) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        files = {
            "guard_canaries.json": {"canaries": [c.model_dump() for c in canaries]},
            "guard_canary_grandfather.json": {"claims": roster},
        }
        registry_path(self.root, "guard_canaries.json").parent.mkdir()
        for name, payload in files.items():
            registry_path(self.root, name).write_text(json.dumps(payload), encoding="utf-8")

    def __enter__(self) -> Path:
        return self.root

    def __exit__(self, *_exc) -> None:
        self._tmp.cleanup()


def _findings(canaries: list[Canary], roster: list[str] | None = None) -> list[str]:
    registered = _registered()
    covered = {c.claim_id for c in canaries}
    disclosed = sorted(registered - covered) if roster is None else roster
    with _Project(canaries, disclosed) as root:
        return [e.message for e in gc.check_canaries(root, registered)]


class TestBindingHash(unittest.TestCase):
    def test_the_hash_is_stable(self):
        self.assertEqual(gc.binding_hash("g", "c", "t"), gc.binding_hash("g", "c", "t"))

    def test_the_hash_is_the_sha256_of_the_three_subjects_joined_by_newlines(self):
        expected = hashlib.sha256(b"guard\nclaim\ntest").hexdigest()
        self.assertEqual(gc.binding_hash("guard", "claim", "test"), expected)

    def test_each_subject_changes_the_hash(self):
        base = gc.binding_hash("g", "c", "t")
        for variant in (("g2", "c", "t"), ("g", "c2", "t"), ("g", "c", "t2")):
            with self.subTest(variant=variant):
                self.assertNotEqual(gc.binding_hash(*variant), base)


_BOUND = 'def guard(x):\n    """Refuse a negative x."""\n    # the floor\n    return x < 0\n'


class TestTheBindingReadsCodeOnly(unittest.TestCase):
    """GHI #1311: documentation edits keep a binding; code edits move it.

    Operator ruling 2026-11-06, verbatim "yes, bind on code only": a reviewed mutant
    tests the guard's code, so only a change to that code can make it test something
    other than what was reviewed.
    """

    def _bound(self, source: str) -> str:
        return gc.binding_hash(source, "claim", "test")

    def test_documentation_only_edits_keep_the_binding(self):
        edits = {
            "docstring reworded": _BOUND.replace("Refuse a negative x.", "Return True below 0."),
            "docstring removed": _BOUND.replace('    """Refuse a negative x."""\n', ""),
            "comment reworded": _BOUND.replace("# the floor", "# zero is allowed"),
            "comment added": _BOUND.replace("    return", "    # strict\n    return"),
            "indented as a method": "".join(f"    {line}\n" for line in _BOUND.splitlines()),
        }
        for label, edited in edits.items():
            with self.subTest(label):
                self.assertEqual(self._bound(edited), self._bound(_BOUND))

    def test_a_nested_definition_docstring_is_documentation_too(self):
        outer = (
            'def guard(x):\n    def inner():\n        """{doc}"""\n'
            "        return x\n    return inner\n"
        )
        self.assertEqual(self._bound(outer.format(doc="one")), self._bound(outer.format(doc="two")))

    def test_every_documented_definition_sheds_its_docstring(self):
        shapes = {
            "class": 'class Guard:\n    """{doc}"""\n    limit = 0\n',
            "async def": 'async def guard(x):\n    """{doc}"""\n    return x < 0\n',
            "docstring-only body": 'def guard():\n    """{doc}"""\n',
        }
        for label, shape in shapes.items():
            with self.subTest(label):
                self.assertEqual(
                    self._bound(shape.format(doc="one")), self._bound(shape.format(doc="two"))
                )

    def test_a_string_after_the_docstring_is_code(self):
        guard = 'def guard(x):\n    """Doc."""\n    "{tag}"\n    return x < 0\n'
        self.assertNotEqual(
            self._bound(guard.format(tag="one")), self._bound(guard.format(tag="two"))
        )

    def test_source_that_does_not_parse_is_bound_on_its_text(self):
        # No code can be read from it, so every byte counts and any edit stales the binding.
        unparseable = "def guard(x:\n    return x < 0  # the floor\n"
        expected = hashlib.sha256(f"{unparseable}\nclaim\ntest".encode()).hexdigest()
        self.assertEqual(self._bound(unparseable), expected)
        self.assertNotEqual(self._bound(unparseable.replace("the floor", "zero")), expected)

    def test_a_code_edit_moves_the_binding(self):
        edits = {
            "comparison flipped": _BOUND.replace("x < 0", "x <= 0"),
            "statement added": _BOUND.replace("    return", "    x = abs(x)\n    return"),
            "a string that is not a docstring": _BOUND.replace(
                "return x < 0", 'return x < 0 or x == "-"'
            ),
        }
        for label, edited in edits.items():
            with self.subTest(label):
                self.assertNotEqual(self._bound(edited), self._bound(_BOUND))


class TestTheLiveRegistry(unittest.TestCase):
    def test_every_registered_claim_has_a_bound_canary_or_a_disclosure(self):
        found = gc.check_canaries(_ROOT, _registered())
        if alarms_off(_ROOT):
            # Operator ruling 2026-12-17 ("A"): a control landed while the drydock holds the
            # alarms off owes its canary by the exit, booked on the list of discrepancies.
            # Only that finding waits; a stale binding, an unresolved guard or a deleted
            # designated test still fails here.
            found = [e for e in found if "has no guard mutation canary" not in e.message]
        self.assertEqual(found, [])

    def test_a_canary_run_leaves_the_working_tree_as_it_found_it(self):
        with _sweeping_the_copy() as root:
            canary = gc.load_canaries(root)[0]
            found = _resolve_in_copy(canary.guard)
            if found is None:
                self.fail(f"guard {canary.guard!r} does not resolve")
            guard_file = found[1]
            before = guard_file.read_bytes()
            gc.run_canaries(root, claim_ids={canary.claim_id})
        self.assertEqual(guard_file.read_bytes(), before)


_PLANTED_GUARD = "def refuses(value):\n    return value < 0\n"
_KILLING_TEST = (
    "import unittest\n\nfrom ncguard.checks import refuses\n\n\n"
    "class TestPlanted(unittest.TestCase):\n"
    "    def test_it(self):\n        self.assertTrue(refuses(-1))\n"
)
_BLIND_TEST = (
    "import unittest\n\n\nclass TestPlanted(unittest.TestCase):\n"
    "    def test_it(self):\n        self.assertTrue(True)\n"
)


def _sweep(root: Path) -> subprocess.CompletedProcess[str]:
    """Run the step's own command with *root* as the project root.

    The child imports the `gzkit` this test imported, so a mutant of the sweep in
    an isolated copy is the code the child runs.

    Returns:
        The completed sweep process (exit code not checked).

    """
    package_parent = str(Path(gc.__file__).resolve().parents[1])
    return subprocess.run(  # noqa: S603 — this interpreter running what the test names
        [sys.executable, "-c", gc.SWEEP_COMMAND_SOURCE],
        cwd=root,
        env={**os.environ, "PYTHONPATH": package_parent},
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _planted_tree(root: Path, test_source: str) -> None:
    """Write a guard, one designated test and a canary whose mutant disarms the guard."""
    test_id = "tests.test_planted.TestPlanted.test_it"
    for rel, text in (
        ("src/ncguard/__init__.py", ""),
        ("src/ncguard/checks.py", _PLANTED_GUARD),
        ("tests/__init__.py", ""),
        ("tests/test_planted.py", test_source),
    ):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    canary = {
        "claim_id": "planted-claim",
        "guard": "ncguard.checks:refuses",
        "failing_test": test_id,
        "mutation": {"find": "return value < 0", "replace": "return False", "label": "m"},
        "binding_sha256": gc.binding_hash(_PLANTED_GUARD, "planted-claim", test_id),
        "authority": "test",
    }
    registry = root / "data" / "guard_canaries.json"
    registry.parent.mkdir(parents=True, exist_ok=True)
    registry.write_text(json.dumps({"canaries": [canary]}), encoding="utf-8")


class TestTheKillSweepStep(unittest.TestCase):
    """GHI #1191: the sweep is a full-tier step, and only a killed mutant passes it."""

    def test_a_mutant_its_designated_test_kills_passes_the_sweep(self):
        with tempfile.TemporaryDirectory() as tmp:
            _planted_tree(Path(tmp), _KILLING_TEST)
            result = _sweep(Path(tmp))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 canary mutant(s) killed", result.stdout)

    def test_a_mutant_its_designated_test_does_not_kill_fails_the_sweep(self):
        with tempfile.TemporaryDirectory() as tmp:
            _planted_tree(Path(tmp), _BLIND_TEST)
            result = _sweep(Path(tmp))
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("'planted-claim' was not killed (outcome: survived", result.stdout)

    def test_a_project_with_no_canary_registry_has_nothing_to_sweep(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = _sweep(Path(tmp))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_drydock_holds_the_sweep_off_until_the_exit(self):
        """Operator ruling 2026-12-17 ("A"): the step runs no canary while the drydock holds
        the alarms off; once the marker leaves the drydock level it sweeps again."""
        # given
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _planted_tree(root, _BLIND_TEST)
            with (
                mock.patch.object(gc, "alarms_off", return_value=True) as off,
                mock.patch.object(gc, "run_canaries") as runs,
            ):
                # when
                code = gc.sweep_step_main(root)
        # then
        self.assertEqual(code, 0)
        off.assert_called_once_with(root.resolve())
        runs.assert_not_called()

    def test_the_sweep_runs_in_the_full_tier_and_not_per_change(self):
        from gzkit.commands.quality import _select_check_steps  # noqa: PLC0415

        self.assertIn("Guard canary sweep", [n for n, _ in _select_check_steps("full")])
        self.assertNotIn("Guard canary sweep", [n for n, _ in _select_check_steps("change")])


class TestABindingGoesStale(unittest.TestCase):
    def test_a_fresh_canary_is_clean(self):
        self.assertEqual(_findings([_canary()]), [])

    def test_a_changed_guard_code_makes_the_binding_stale(self):
        canary = _canary()  # bound to the guard as it is now
        source, path = _resolved(_GUARD)
        edited = source + "\n_EDITED = 1\n"
        with mock.patch.object(gc, "resolve_guard", lambda _g: (edited, path)):
            messages = _findings([canary])
        self.assertTrue(any("binding is stale" in m for m in messages), messages)

    def test_a_guard_documentation_edit_leaves_the_binding_fresh(self):
        canary = _canary()  # bound to the guard as it is now
        source, path = _resolved(_GUARD)
        edited = source.replace('"""', '"""Reworded. ', 1) + "# a trailing comment\n"
        with mock.patch.object(gc, "resolve_guard", lambda _g: (edited, path)):
            messages = _findings([canary])
        self.assertEqual(messages, [])

    def test_a_different_claim_makes_the_binding_stale(self):
        canary = _canary().model_copy(update={"claim_id": "tidy-breach-exits-three"})
        self.assertTrue(any("binding is stale" in m for m in _findings([canary])))

    def test_a_different_designated_test_makes_the_binding_stale(self):
        other = _PASSING_TEST.replace(
            "test_the_hash_is_stable", "test_each_subject_changes_the_hash"
        )
        canary = _canary().model_copy(update={"failing_test": other})
        self.assertTrue(any("binding is stale" in m for m in _findings([canary])))

    def test_a_deleted_designated_test_is_the_silent_erasure_and_is_refused(self):
        gone = "tests.governance.test_guard_canaries.TestBindingHash.test_no_such_test"
        messages = _findings([_canary(failing_test=gone)])
        self.assertTrue(any("no longer resolves" in m for m in messages), messages)

    def test_a_designated_test_in_a_module_that_does_not_exist_is_refused(self):
        messages = _findings([_canary(failing_test="tests.no_such_module.TestX.test_y")])
        self.assertTrue(any("no longer resolves" in m for m in messages), messages)

    def test_a_designated_test_under_no_importable_package_is_refused(self):
        # No prefix of the id is a module at all, unlike `tests.no_such_module`, whose
        # top-level package resolves and whose miss is a missing definition.
        for test_id in ("no_such_package.TestX.test_y", "no_such_package"):
            with self.subTest(test_id=test_id):
                self.assertFalse(gc.resolves_test_id(test_id))
                messages = _findings([_canary(failing_test=test_id)])
                self.assertTrue(any("no longer resolves" in m for m in messages), messages)

    def test_a_guard_that_does_not_resolve_is_refused(self):
        messages = _findings([_canary(guard="gzkit.guard_canary:no_such_function")])
        self.assertTrue(any("does not resolve" in m for m in messages), messages)

    def test_a_canary_for_a_claim_that_is_not_registered_is_refused(self):
        messages = _findings([_canary(claim_id="no-such-claim")], roster=sorted(_registered()))
        self.assertTrue(any("not registered" in m for m in messages), messages)

    def test_a_no_op_mutation_is_refused(self):
        mutation = CanaryMutation(find="guard_source", replace="guard_source", label="noop")
        messages = _findings([_canary(mutation=mutation)])
        self.assertTrue(any("not a single change" in m for m in messages), messages)

    def test_a_mutation_target_absent_from_the_guard_is_refused(self):
        mutation = CanaryMutation(find="text that is not there", replace="x", label="absent")
        messages = _findings([_canary(mutation=mutation)])
        self.assertTrue(any("not a single change" in m for m in messages), messages)

    def test_a_mutation_target_in_the_guard_but_repeated_in_the_file_is_refused(self):
        # "Return " occurs once in `binding_hash` and again in other docstrings of the file.
        mutation = CanaryMutation(find="Return ", replace="Yield ", label="dup")
        messages = _findings([_canary(mutation=mutation)])
        self.assertTrue(any("not unique" in m for m in messages), messages)

    def test_a_mutation_target_repeated_inside_the_guard_is_refused_as_not_single(self):
        mutation = CanaryMutation(find="claim_id", replace="claim_idx", label="dup")
        messages = _findings([_canary(mutation=mutation)])
        self.assertTrue(any("not a single change" in m for m in messages), messages)


class TestTheRosterIsShrinkOnly(unittest.TestCase):
    def test_a_claim_with_no_canary_and_no_disclosure_is_refused(self):
        messages = _findings([_canary()], roster=[])
        self.assertTrue(any("has no guard mutation canary" in m for m in messages))

    def test_a_claim_that_gained_a_canary_must_leave_the_roster(self):
        everything = sorted(_registered())
        messages = _findings([_canary()], roster=everything)
        self.assertTrue(any("now has a canary" in m for m in messages))

    def test_a_claim_that_is_no_longer_registered_must_leave_the_roster(self):
        roster = [*sorted(_registered() - {_CLAIM}), "retired-claim"]
        messages = _findings([_canary()], roster=roster)
        self.assertTrue(any("no longer registered" in m for m in messages))


class TestARunThatDoesNotKill(unittest.TestCase):
    def test_a_mutant_no_test_catches_survives_and_is_not_reported_killed(self):
        # The designated test is unrelated to the guard, so the mutant is never caught.
        with (
            _sweeping_the_copy() as root,
            mock.patch.object(gc, "load_canaries", lambda _root: [_canary()]),
        ):
            runs = gc.run_canaries(root)
        self.assertEqual([r.outcome for r in runs], ["survived"])

    def test_an_unresolvable_guard_is_invalid_not_killed(self):
        canary = _canary(guard="gzkit.guard_canary:no_such_function")
        with (
            _sweeping_the_copy() as root,
            mock.patch.object(gc, "load_canaries", lambda _root: [canary]),
        ):
            runs = gc.run_canaries(root)
        self.assertEqual([r.outcome for r in runs], ["invalid"])


class TestACanaryRunIsNeverNested(unittest.TestCase):
    """GHI #1422: a canary sweep of a tree a witness above already witnesses is refused."""

    def test_a_sweep_of_the_tree_witnessed_above_is_refused_before_any_run(self):
        # given a run inside a witness of this tree, as this test is inside a red run
        marker = marker_above((_ROOT,))
        with (
            mock.patch.dict(os.environ, marker),
            mock.patch.object(gc, "run_mutation_sweep") as sweep,
        ):
            # when the canary sweep of this tree is asked to run
            # then it is refused and no mutant runs
            with self.assertRaises(NestedWitnessError):
                gc.run_canaries(_ROOT)
            sweep.assert_not_called()

    def test_the_designated_tests_inherit_the_marker(self):
        # given no witness above this run
        seen: list[str] = []

        def sweep(copy_root: Path, *_args: object, **_kwargs: object) -> mock.Mock:
            seen.extend((str(copy_root.resolve()), os.environ.get(WITNESS_TREES_ENV, "[]")))
            return mock.Mock(witnesses=[mock.Mock(outcome="killed", reason="")])

        with (
            mock.patch.dict(os.environ),
            _sweeping_the_copy() as root,
            mock.patch.object(gc, "load_canaries", lambda _root: [_canary()]),
            mock.patch.object(gc, "run_mutation_sweep", sweep),
        ):
            os.environ.pop(WITNESS_TREES_ENV, None)
            # when the sweep runs a canary
            gc.run_canaries(root)
            after = os.environ.get(WITNESS_TREES_ENV)
        # then the canary's test run saw one witness, of the swept tree and the copy its
        # tests run in, and the mark is gone after
        copy_root, marker = seen
        self.assertEqual(json.loads(marker), [[str(root.resolve()), copy_root]])
        self.assertIsNone(after)


class TestTheCopyIsAProject(unittest.TestCase):
    def test_a_designated_test_that_covers_a_catalog_requirement_loads(self):
        """`@covers` reads the catalog of the project it finds itself in, here the copy."""
        req = load_catalog(_ROOT).reqs[0].id
        script = (
            "import sys; sys.path[:0] = ['src', '.']; "
            f"from gzkit.traceability import covers; covers({req!r})"
        )
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp)
            gc._copy_tree(_ROOT, copy)
            loaded = subprocess.run(  # noqa: S603 -- a fixed argv this test builds
                [
                    sys.executable,
                    "-c",
                    script,
                ],
                cwd=copy,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
        self.assertEqual(loaded.returncode, 0, loaded.stderr)


class TestRunsCanBeNarrowed(unittest.TestCase):
    def test_a_run_limited_to_a_claim_runs_only_that_claim(self):
        canaries = [_canary(), _canary(claim_id="tidy-breach-exits-three")]
        with (
            _sweeping_the_copy() as root,
            mock.patch.object(gc, "load_canaries", lambda _root: canaries),
        ):
            runs = gc.run_canaries(root, claim_ids={"tidy-breach-exits-three"})
        self.assertEqual([r.claim_id for r in runs], ["tidy-breach-exits-three"])


_OTHER_CLAIM = "tidy-breach-exits-three"


def _ledger_rows(root: Path) -> list[dict[str, Any]]:
    path = root / ".gzkit" / "ledger.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _review_row(claim_id: str, binding: str) -> dict[str, Any]:
    return {
        "schema": "gzkit.ledger.v1",
        "event": "guard_canary_reviewed",
        "id": claim_id,
        "ts": "2026-10-02T00:00:00+00:00",
        "binding_sha256": binding,
        "attestor": "g0",
        "operator_text": "accept",
    }


class _ReviewProject(_Project):
    """A project whose ledger can carry review events alongside the canary registry."""

    def __init__(self, canaries: list[Canary], rows: list[dict[str, Any]] | None = None) -> None:
        super().__init__(canaries, [])
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir()
        ledger.write_text("".join(json.dumps(r) + "\n" for r in rows or []), encoding="utf-8")


class TestReviewIsWitnessedInTheLedger(unittest.TestCase):
    """A canary is reviewed only when the ledger records the operator's review (GHI #1161).

    ``reviewed_by`` was a writable field any writer could set, so the record could not tell an
    operator's review from an agent's. The witness is a ``guard_canary_reviewed`` event carrying
    the binding the operator saw; a rebind therefore needs a fresh review.
    """

    def test_a_hand_set_reviewed_by_with_no_event_is_still_unreviewed(self):
        canary = _canary().model_copy(update={"reviewed_by": "g0"})
        with _ReviewProject([canary]) as root:
            self.assertEqual(gc.unreviewed(root), [_CLAIM])

    def test_an_event_for_the_current_binding_marks_the_canary_reviewed(self):
        pending, seen = _canary(), _canary(claim_id=_OTHER_CLAIM)
        rows = [_review_row(_OTHER_CLAIM, seen.binding_sha256)]
        with _ReviewProject([pending, seen], rows) as root:
            self.assertEqual(gc.unreviewed(root), [_CLAIM])

    def test_a_review_of_an_earlier_binding_does_not_count(self):
        canary = _canary()
        with _ReviewProject([canary], [_review_row(_CLAIM, "0" * 64)]) as root:
            self.assertEqual(gc.unreviewed(root), [_CLAIM])

    def test_a_review_of_another_claim_does_not_count(self):
        canary = _canary()
        rows = [_review_row(_OTHER_CLAIM, canary.binding_sha256)]
        with _ReviewProject([canary], rows) as root:
            self.assertEqual(gc.unreviewed(root), [_CLAIM])


class TestRecordingAReview(unittest.TestCase):
    """``record_review`` writes the witness; any refusal writes nothing (GHI #1161)."""

    def test_each_claim_gets_one_event_with_the_verbatim_words_and_its_binding(self):
        first, second = _canary(), _canary(claim_id=_OTHER_CLAIM)
        with _ReviewProject([first, second]) as root:
            gc.record_review(
                root,
                [_CLAIM, _OTHER_CLAIM],
                attestor="g0",
                operator_text="accept all 8",
                ruling_source="7f1ace88f",
            )
            rows = [r for r in _ledger_rows(root) if r["event"] == "guard_canary_reviewed"]
            self.assertEqual(
                [(r["id"], r["binding_sha256"]) for r in rows],
                [(_CLAIM, first.binding_sha256), (_OTHER_CLAIM, second.binding_sha256)],
            )
            self.assertTrue(all(r["operator_text"] == "accept all 8" for r in rows))
            self.assertTrue(all(r["ruling_source"] == "7f1ace88f" for r in rows))
            self.assertEqual(gc.unreviewed(root), [])
            self.assertEqual({c.reviewed_by for c in gc.load_canaries(root)}, {"g0"})

    def test_an_empty_operator_text_is_refused_and_nothing_is_written(self):
        with _ReviewProject([_canary()]) as root:
            with self.assertRaises(gz_errors.ValidationError):
                gc.record_review(root, [_CLAIM], attestor="g0", operator_text="   ")
            self.assertEqual(_ledger_rows(root), [])

    def test_an_empty_attestor_is_refused_and_nothing_is_written(self):
        with _ReviewProject([_canary()]) as root:
            with self.assertRaises(gz_errors.ValidationError):
                gc.record_review(root, [_CLAIM], attestor=" ", operator_text="accept")
            self.assertEqual(_ledger_rows(root), [])

    def test_one_unknown_claim_refuses_the_whole_review(self):
        with _ReviewProject([_canary()]) as root:
            with self.assertRaises(gz_errors.ValidationError):
                gc.record_review(
                    root, [_CLAIM, "no-such-claim"], attestor="g0", operator_text="accept"
                )
            self.assertEqual(_ledger_rows(root), [])

    def test_a_guard_that_no_longer_resolves_is_refused_as_stale_not_a_crash(self):
        """A moved or deleted guard cannot be re-read, so reviewing it is a policy breach."""
        gone = _canary(guard="gzkit.guard_canary:no_such_function", binding_sha256="d" * 64)
        with _ReviewProject([gone]) as root:
            try:
                gc.record_review(root, [_CLAIM], attestor="g0", operator_text="accept")
                outcome = "recorded"
            except gz_errors.PolicyBreachError:
                outcome = "policy breach"
            except Exception as exc:
                outcome = f"crash: {type(exc).__name__}"
            self.assertEqual(outcome, "policy breach")
            self.assertEqual(_ledger_rows(root), [])

    def test_a_stale_binding_is_a_policy_breach_and_nothing_is_written(self):
        stale = _canary(binding_sha256="f" * 64)
        with _ReviewProject([stale, _canary(claim_id=_OTHER_CLAIM)]) as root:
            with self.assertRaises(gz_errors.PolicyBreachError):
                gc.record_review(
                    root, [_OTHER_CLAIM, _CLAIM], attestor="g0", operator_text="accept"
                )
            self.assertEqual(_ledger_rows(root), [])


if __name__ == "__main__":
    unittest.main()
