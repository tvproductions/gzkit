"""Base-tree RED witness for BEHAVIOR-REQ tests (GHI #642).

The OBPI pipeline *instructs* Red-Green-Refactor but ships no mechanical witness
that a BEHAVIOR test was ever observed failing before its implementation existed.
The only mechanical test gate is ``@covers`` parity — coverage, not falsifiability.
A test written after the production code, passing on its first run, is
byte-indistinguishable from a genuine RED-first test.

This module supplies the witness. It reconstructs the base tree in a throwaway
git worktree, copies in **only** the test files (never the production files), and
runs the scoped test there. Four outcomes, and they are not equivalent:

  * ``assertion`` — the test failed on an assertion. A strong RED: the test
    genuinely depends on the implementation under test.
  * ``error``     — the test failed on an ImportError/exception. A *weak* RED:
    it failed for the wrong reason (usually the new symbol does not exist yet).
    Never silently equate this with an assertion RED.
  * ``none``      — the test PASSED without the production code. It cannot fail.
    This is exactly the ``AGENTS.md`` § DO IT RIGHT Rule 6 test "that can't fail
    when business logic changes," and it is rejected.
  * ``not-applicable`` — the run could not tell. NOT a verdict on the test
    (GHI #839). Five causes, each named in ``output_tail``:

    - nothing was withheld, so the experiment never ran. The premise of every
      class above is that the implementation is ABSENT from the base tree, and
      ``resolve_base_commit`` returns HEAD — so once the production code lands,
      the base tree already carries it, every covering test passes, and a
      ``none`` would be a confident accusation against a test never tested;
    - the base run executed no test (a crashed runner, all skipped, none
      collected — GHI #1154);
    - the baseline is invalid: the covering tests do not pass on the CURRENT
      tree, so a failure on the base tree witnesses nothing about the withheld
      code (GHI #1154);
    - a covering name matched no test that executed in the base graft — the
      source/test identity is mismatched, e.g. a test module the graft never
      carried (GHI #1154);
    - the run failed, but only in tests the REQ does not name, so the
      designated discriminator itself was never observed failing (GHI #1154).

Why a base-tree run and not superpowers' commit-the-failing-test witness: gzkit
keeps ``main`` green (the pre-push ``gz check`` runs the tests a change touches and
CI runs the full suite), so a RED commit does not belong on ``main``. The witness
must be an isolated base-tree run, not a RED commit.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict, Field

from gzkit.executables import resolve_argv, resolve_executable
from gzkit.git_spawn_boundary import isolated_git_env
from gzkit.red_witness_errors import (
    BaseCommitUnresolvedError,
    BaseWorktreeError,
    NestedWitnessError,
    NoCoveringTestsError,
)
from gzkit.unit_run_provenance import judge_executed, read_test_observations

if TYPE_CHECKING:
    from collections.abc import Generator

FailureClass = Literal["assertion", "error", "none", "not-applicable"]

#: WHICH tree the test was run against, and it changes what a class MEANS (GHI #849).
#:
#: * ``working-tree`` — the base is HEAD and the implementation is still uncommitted,
#:   so the withheld hunk is the ONLY difference. An ImportError here can only be the
#:   missing implementation, which is why it counts as a weak RED.
#: * ``reconstructed`` — the base is the parent of the commit that introduced the
#:   covering test, months old on a live repository. A grafted modern test meets an
#:   old tree, so an ImportError here is as likely to be unrelated drift as the
#:   implementation under test, and it witnesses nothing either way.
BaseProvenance = Literal["working-tree", "reconstructed"]

# `FAILED (failures=2, errors=1)` — unittest's own summary line.
_FAILED_SUMMARY_RE = re.compile(r"FAILED\s*\((?P<body>[^)]*)\)")
_FAILURES_RE = re.compile(r"failures=(\d+)")
_ERRORS_RE = re.compile(r"errors=(\d+)")

# unittest's `-v` failure blocks, and the header of a test module it could not import.
_FAILURE_BLOCK_SEPARATOR = "=" * 70
_FAILED_IMPORT_RE = re.compile(r"^ImportError: Failed to import test module: (\w+)$", re.MULTILINE)
_NO_MODULE_RE = re.compile(r"No module named '([\w.]+)'")

_GIT_TIMEOUT_S = 120
#: What the witnesses above a run are witnessing, a JSON list with one list of paths per
#: witness (its tree, its repository, the trees its tests run in); a witness's test runs
#: inherit it, so a witness of anything already witnessed above is refused, and any
#: witness two deep (GHI #1422).
WITNESS_TREES_ENV = "GZKIT_WITNESS_TREES"
_TEST_TIMEOUT_S = 600


class RedWitness(BaseModel):
    """The observed result of running a test against the base tree."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    req_id: str = Field(..., min_length=1, description="BEHAVIOR REQ under witness")
    base_commit: str = Field(..., min_length=1, description="Commit the test ran against")
    test_names: list[str] = Field(..., description="unittest-addressable names executed")
    exit_status: int = Field(..., description="Exit code of the base-tree test run")
    failure_class: FailureClass = Field(..., description="assertion | error | none")
    base_provenance: BaseProvenance = Field(
        default="working-tree", description="working-tree (HEAD) | reconstructed (pre-test parent)"
    )
    output_tail: str = Field(default="", description="Tail of the base-tree run's output")

    @property
    def is_red(self) -> bool:
        """True when the test demonstrably fails without its implementation.

        ``none`` means the test proves nothing and ``not-applicable`` means the RUN
        proves nothing — different findings, and neither is a RED. Enumerated
        positively rather than as ``!= "none"`` so a future class cannot default into
        counting as falsifiability (GHI #839).

        A weak RED (``error``) counts ONLY on the working-tree base (GHI #849). There
        the withheld hunk is the sole difference, so an ImportError can only be the
        missing implementation. On a reconstructed base — months of unrelated drift
        between the tree and the test — an ImportError is not evidence about this
        test at all, and counting it would let a genuinely hollow test in old code
        clear the gate. That is a fail-OPEN direction, which is why it is decided
        here rather than left to each caller.
        """
        if self.failure_class == "assertion":
            return True
        return self.failure_class == "error" and self.base_provenance == "working-tree"

    @property
    def is_conclusive(self) -> bool:
        """True when the run can support ANY verdict — RED or hollow — about the test.

        Kept apart from :attr:`is_red` because ``not is_red`` has two very different
        causes, and GHI #839's whole lesson is that conflating them turns a run that
        could not tell into a confident accusation. ``none`` on either base is a real
        finding; ``not-applicable``, and ``error`` on a reconstructed base, are the
        run reporting that it could not tell.
        """
        if self.failure_class == "not-applicable":
            return False
        return not (self.failure_class == "error" and self.base_provenance == "reconstructed")


def classify_failure(exit_status: int, output: str) -> FailureClass:
    """Classify a base-tree test run into its RED failure class.

    ``errors`` dominates ``failures``: a run that raised (ImportError, TypeError)
    failed for the wrong reason even if some other test in the scope failed on an
    assertion. Collapsing the two would launder a weak RED into a strong one — the
    exact equivalence GHI #642 forbids.

    Returns:
        "none" for a zero exit status; "error" when the run reported errors, crashed without a
        unittest summary, or failed without a failure count; "assertion" when it reported failures
        and no errors.

    """
    if exit_status == 0:
        return "none"
    match = _FAILED_SUMMARY_RE.search(output)
    if match is None:
        # Non-zero with no unittest summary: a crash or a collection error. A run that
        # exceeds the hang bound raises before any exit status exists and is voided
        # by the caller.
        return "error"
    body = match.group("body")
    errors = _ERRORS_RE.search(body)
    if errors and int(errors.group(1)) > 0:
        return "error"
    failures = _FAILURES_RE.search(body)
    if failures and int(failures.group(1)) > 0:
        return "assertion"
    return "error"


def _git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run a git command, capturing text output with a decode fallback."""
    return subprocess.run(  # noqa: S603 — git argv this module builds, never user text; executable resolved
        [resolve_executable("git"), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
        timeout=_GIT_TIMEOUT_S,
    )


def resolve_base_commit(project_root: Path) -> str:
    """Return the commit the working tree's changes sit on top of (HEAD)."""
    result = _git(["rev-parse", "HEAD"], project_root)
    if result.returncode != 0:
        raise BaseCommitUnresolvedError(result.stderr.strip())
    return result.stdout.strip()


def resolve_introducing_base(
    project_root: Path, req_id: str, tests_dir: str = "tests"
) -> str | None:
    """Return the commit BEFORE the covering test for ``req_id`` first appeared.

    The base :func:`resolve_base_commit` returns is HEAD, which is right while work is
    in flight and vacuous once it lands: HEAD already carries the implementation, so
    nothing is withheld and the experiment has no premise. `--from=verify` — the
    pipeline's supported entry point for already-implemented work — runs entirely on
    that path, so the falsifiability check it mandates could never execute there
    (GHI #849).

    ``git log -S`` finds the commit where the ``@covers`` string entered the test tree;
    its PARENT is the last tree that predates both the test and its implementation,
    which is the premise the experiment needs.

    Returns ``None`` rather than guessing — a wrong base is worse than no base, because
    the run would then report a confident class about a tree with no relationship to
    the REQ. Two ways to get None: the string never appears in history, or the
    introducing commit is a root commit and no earlier tree exists.

    Returns:
        The full hash of the parent of the commit where `@covers("<req_id>")` first entered
        `tests_dir`, or None when git fails, the string never appears in history, or that commit has
        no parent.

    """
    found = _git(
        ["log", "-S", f'@covers("{req_id}")', "--format=%H", "--reverse", "--", tests_dir],
        project_root,
    )
    if found.returncode != 0:
        return None
    commits = found.stdout.split()
    if not commits:
        return None
    parent = _git(["rev-parse", f"{commits[0]}^"], project_root)
    if parent.returncode != 0:
        return None
    resolved = parent.stdout.strip()
    return resolved or None


def changed_test_files(
    project_root: Path, base_commit: str, tests_dir: str = "tests"
) -> list[Path]:
    """Return repo-relative test files that differ from the base tree.

    Both arms matter: a modified test file appears in ``git diff``, and a brand-new
    test file appears only in ``ls-files --others``. Missing the second arm would
    silently witness nothing for every new test module.

    Returns:
        Sorted repo-relative paths of the `.py` files under `tests_dir` that differ from
        `base_commit` or are untracked; empty when none do or git fails.

    """
    paths: set[str] = set()
    diff = _git(["diff", "--name-only", base_commit, "--", tests_dir], project_root)
    if diff.returncode == 0:
        paths.update(line for line in diff.stdout.splitlines() if line.strip())
    untracked = _git(["ls-files", "--others", "--exclude-standard", "--", tests_dir], project_root)
    if untracked.returncode == 0:
        paths.update(line for line in untracked.stdout.splitlines() if line.strip())
    return sorted(Path(p) for p in paths if p.endswith(".py"))


def withheld_production_files(
    project_root: Path, base_commit: str, tests_dir: str = "tests"
) -> list[Path]:
    """Return the repo-relative Python files the graft deliberately leaves behind.

    This is the exact complement of :func:`changed_test_files`: the graft copies in
    changed TEST modules, so everything else that differs from the base tree is what
    the experiment withholds. Defined by exclusion rather than by a source directory
    because the withheld set is a property of the graft, not of any one repository's
    layout — a project with production modules outside ``src/`` withholds those too.

    The experiment's premise — the implementation under test is ABSENT from the base
    tree — is checked here, never assumed. It holds while work is in flight and fails
    the moment the production code lands, because ``resolve_base_commit`` returns
    HEAD. An empty result means nothing was withheld, so the run cannot tell a hollow
    test from a present implementation and must report neither (GHI #839).

    Deliberately keyed on the PRODUCTION side rather than on ``changed_test_files``:
    with the code committed and the tests still uncommitted, the changed-test list is
    non-empty while the implementation is present anyway, and a check keyed there
    would still hand back a false ``none``.

    Scoped to ``.py`` for the same reason the graft is: a dirty ledger, a receipt, or
    a scratch file is not a withheld production hunk, and counting one would restore
    the premise on a tree that has none.

    Returns:
        Sorted repo-relative paths of the `.py` files outside `tests_dir` that differ from
        `base_commit` or are untracked; empty when nothing was withheld or both git queries
        fail.

    """
    prefix = f"{tests_dir.rstrip('/')}/"
    paths: set[str] = set()
    diff = _git(["diff", "--name-only", base_commit], project_root)
    if diff.returncode == 0:
        paths.update(line for line in diff.stdout.splitlines() if line.strip())
    untracked = _git(["ls-files", "--others", "--exclude-standard"], project_root)
    if untracked.returncode == 0:
        paths.update(line for line in untracked.stdout.splitlines() if line.strip())
    return sorted(Path(p) for p in paths if p.endswith(".py") and not p.startswith(prefix))


def _identities(root: Path) -> list[str]:
    """Name what a witness of *root* witnesses: the tree, then its repository if it has one.

    The repository is git's common directory, which a linked worktree shares with the
    checkout it was added from, so a red tree and the live checkout name one repository.
    Git runs scrubbed of repo-local variables, so a hook's ``GIT_DIR`` cannot rename it.

    Returns:
        The resolved tree, followed by the resolved common directory when *root* is in a
        git repository.

    """
    tree = root.resolve()
    found = [str(tree)]
    common = subprocess.run(  # noqa: S603 — git argv this module builds; executable resolved
        [resolve_executable("git"), "rev-parse", "--git-common-dir"],
        cwd=tree,
        env=isolated_git_env(os.environ),
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
        timeout=_GIT_TIMEOUT_S,
    )
    if common.returncode == 0 and common.stdout.strip():
        found.append(str((tree / common.stdout.strip()).resolve()))
    return found


def _inherited_witnesses() -> list[list[str]]:
    """Read the witnesses above this run from the marker it inherited or opened.

    A marker that does not parse counts as one witness of nothing nameable, so the
    depth bound still holds on it.

    Returns:
        One list of witnessed paths per witness above this run.

    """
    raw = os.environ.get(WITNESS_TREES_ENV, "")
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = None
    valid = isinstance(parsed, list) and all(
        isinstance(entry, list) and all(isinstance(path, str) for path in entry) for entry in parsed
    )
    return parsed if valid else [[]]


def refuse_nested_witness(target: Path) -> None:
    """Refuse a witness of a repository or tree a witness above this run already witnesses.

    A witness run never starts a nested witness of what it is witnessing: a test that
    reaches a runner on its own tree, inside a red run of its commit, is the 2026-12-02
    runaway. A test's own temporary repository is something else, and its witness runs.
    Two witnesses deep is refused whatever the target, as a backstop. A witness this
    process opened counts like an ancestor's: a second witness of the same repository or
    tree is refused, and one of another repository runs one deep under it (GHI #1422).

    Raises:
        NestedWitnessError: *target* is already witnessed above this run, or two witnesses
            are.

    """
    held = _inherited_witnesses()
    if not held:
        return
    shown = "; ".join(entry[0] if entry else "an unreadable marker" for entry in held)
    if len(held) > 1:
        raise NestedWitnessError(str(target.resolve()), shown, same=False)
    mine = [Path(path) for path in _identities(target)]
    for path in map(Path, held[0]):
        if path in mine or mine[0].is_relative_to(path):
            raise NestedWitnessError(str(mine[0]), shown, same=True)


@contextmanager
def witnessing(project_root: Path, *trees: Path) -> Generator[None]:
    """Witness *project_root*, its tests run in *trees*: refused, or marked while it runs.

    The refusal is :func:`refuse_nested_witness`'s, made before anything is marked, so
    no runner marks a witness it did not first check. The marker names the repository
    and every tree the witness's tests run in, is published in the environment the
    processes this run starts inherit, and is restored exactly as it was when the
    witness ends (GHI #1422). A refusal is ``NestedWitnessError``, raised before the
    marker changes.

    Within one process, witnesses open and close one inside another, as nested ``with``
    blocks do: each restores the marker it found, so a witness that closed while a later
    one on another thread stayed open would leave that one unmarked. Opening witnesses
    concurrently on threads of one process is unsupported; ``gz check`` runs its canary
    sweep as a subprocess, and nothing in gzkit opens witnesses on concurrent threads.
    """
    refuse_nested_witness(project_root)
    before = os.environ.get(WITNESS_TREES_ENV)
    entry = [*_identities(project_root), *(str(tree.resolve()) for tree in trees)]
    os.environ[WITNESS_TREES_ENV] = json.dumps([*_inherited_witnesses(), entry])
    try:
        yield
    finally:
        if before is None:
            os.environ.pop(WITNESS_TREES_ENV, None)
        else:
            os.environ[WITNESS_TREES_ENV] = before


@contextmanager
def base_tree_worktree(project_root: Path, base_commit: str) -> Generator[Path]:
    """Check out ``base_commit`` into a throwaway detached worktree, then remove it.

    The worktree is removed with ``--force`` because the test run leaves artifacts
    (``__pycache__``, receipts) that would otherwise make git refuse. A witness of a
    repository a witness above this run already witnesses is refused before the worktree
    is added, its empty temporary directory removed, and the tree's test runs inherit the
    marker that bounds theirs (GHI #1422).

    Raises:
        BaseWorktreeError: the base worktree could not be created.

    """
    tmp = Path(tempfile.mkdtemp(prefix="gzkit-red-"))
    worktree = tmp / "base"
    try:
        with witnessing(project_root, worktree):
            created = _git(
                ["worktree", "add", "--detach", str(worktree), base_commit], project_root
            )
            if created.returncode != 0:
                raise BaseWorktreeError(created.stderr.strip())
            try:
                yield worktree
            finally:
                _git(["worktree", "remove", "--force", str(worktree)], project_root)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _graft_test_files(project_root: Path, worktree: Path, test_files: list[Path]) -> None:
    """Copy ONLY the test files into the base worktree.

    The production hunks are deliberately left behind. That asymmetry is the whole
    experiment: the test meets the code as it was before the implementation landed.
    """
    for rel in test_files:
        source = project_root / rel
        if not source.is_file():
            continue
        target = worktree / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        source.copy(target, preserve_metadata=True)


#: Default runner. Parameterized rather than hard-coded so the core can be exercised
#: without naming the technology it shells out to (Cockburn, Hexagonal § 1.1).
DEFAULT_TEST_RUNNER: tuple[str, ...] = ("uv", "run", "-m", "unittest")


def _resolve_base(
    project_root: Path, req_id: str, base_commit: str | None, tests_dir: str
) -> tuple[str, BaseProvenance] | None:
    """Pick the tree to run against, and say which KIND of tree it is.

    Three cases, in order:

    * An explicit ``base_commit`` is the caller's choice and is taken as given. Its
      provenance is a FACT about the commit rather than a flag — HEAD means the
      working tree's own base, anything else is a reconstruction.
    * The REQ's ``@covers`` string is IN the test tree's history: the work landed, so
      the base is the parent of the commit that introduced it (GHI #849).
    * The string is absent: the covering test is itself uncommitted, which is what
      "in flight" means, and HEAD is the tree that lacks the implementation.

    **The reconstruction is tried FIRST, and the order is the load-bearing part.**
    Asking ``withheld_production_files`` first reads *"is ANY production file
    uncommitted"* as if it meant *"is THIS REQ's implementation withheld"* — so while
    any unrelated edit sits in the tree, a landed REQ's test grafts onto a HEAD that
    already contains its implementation, passes, and is classed ``none``: a confident
    accusation against a test that was never tested. Observed on this repository
    2026-09-06 with a receipt (`REQ-0.35.0-09-01`, `base_provenance=working-tree`,
    `failure_class=none`, while the only dirty files belonged to an unrelated fix).
    Whether the covering test is in history is the exact discriminator and needs no
    heuristic, because a test cannot be in flight and already committed.

    The premise is re-checked against whichever base is resolved rather than assumed (an
    explicit ``base_commit`` is the caller's and is not re-checked) —
    a base that withholds nothing is as vacuous as HEAD was. ``None`` means no tree
    satisfies it, and the caller reports ``not-applicable`` rather than a verdict.

    Returns:
        `(base, provenance)`: the explicit `base_commit` ("working-tree" when it is HEAD, else
        "reconstructed"); else the reconstructed introducing base when it withholds production files
        ("reconstructed"); else HEAD when it withholds them ("working-tree"). None when no tree
        withholds anything.

    """
    head = resolve_base_commit(project_root)
    if base_commit is not None:
        return base_commit, ("working-tree" if base_commit == head else "reconstructed")
    reconstructed = resolve_introducing_base(project_root, req_id, tests_dir)
    if reconstructed is not None and withheld_production_files(
        project_root, reconstructed, tests_dir
    ):
        return reconstructed, "reconstructed"
    if withheld_production_files(project_root, head, tests_dir):
        return head, "working-tree"
    return None


def _run_tests(runner: list[str], test_names: list[str], cwd: Path) -> tuple[int, str]:
    """Run ``test_names`` verbosely in ``cwd``, returning the exit code and output.

    Verbose so every executed and failing test is printed by id; the aggregate
    summary alone cannot say WHICH test failed (GHI #1154).

    Returns:
        `(exit_code, output)`: the runner's exit code and its stdout followed by its stderr.

    """
    result = subprocess.run(  # noqa: S603 — the test runner argv over the commit's tests
        resolve_argv([*runner, "-v", *test_names]),
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
        timeout=_TEST_TIMEOUT_S,
    )
    return int(result.returncode), (result.stdout or "") + (result.stderr or "")


def run_tests_on_tree(tree: Path, test_names: list[str]) -> tuple[int, str]:
    """Run ``test_names`` on ``tree`` with the default runner, under the red witness's bound.

    The pair's green run (RP-12 ruling 274) reads the commit's tests on its own tree
    through this seam, so both halves of a pair share one test-run bound.

    Returns:
        `(exit_code, output)`, as `_run_tests` returns them.

    """
    return _run_tests(list(DEFAULT_TEST_RUNNER), test_names, tree)


def _falls_under(test_id: str, name: str) -> bool:
    """Report whether ``test_id`` is ``name`` itself, or lies inside a module/class ``name``."""
    return test_id == name or test_id.startswith(name + ".")


def _baseline_void(exit_status: int, output: str) -> str | None:
    """Return why the current-tree run invalidates the experiment, or ``None``.

    The RED premise is a test that passes WITH its implementation and fails
    without it. A test already failing on the current tree fails on the base
    tree too, for reasons that have nothing to do with the withheld code.

    Returns:
        None when the current-tree run executed tests and exited 0; otherwise a sentence saying the
        baseline is invalid and why.

    """
    executed = judge_executed(output)
    if executed is None and exit_status == 0:
        return None
    cause = executed or f"the run exited {exit_status}"
    return (
        f"the baseline is invalid — the covering tests do not pass on the current tree "
        f"({cause}), so a failure on the base tree would witness nothing"
    )


def _import_failed_names(output: str, test_names: list[str]) -> set[str]:
    """Return the requested names whose PRESENT test module raised while importing.

    unittest reports both a missing test module and a test module that raised on
    import as ``ImportError: Failed to import test module: <leaf>``. They differ in
    the cause: ``No module named`` the requested name (or a package holding it)
    means the graft never carried the test, so nothing executed; any other cause —
    ``No module named`` a production module, or an ImportError raised inside the
    module — is the test meeting the withheld implementation, the GHI #849 weak RED.

    Returns:
        The requested test names whose present module raised while importing; names whose own module
        is absent from the graft are excluded. Empty when no import failed.

    """
    failed: set[str] = set()
    for block in output.split(_FAILURE_BLOCK_SEPARATOR):
        header = _FAILED_IMPORT_RE.search(block)
        if header is None:
            continue
        missing = _NO_MODULE_RE.findall(block)
        for name in test_names:
            if header.group(1) not in name.split("."):
                continue
            if missing and _falls_under(name, missing[-1]):
                continue  # the test module itself is absent from the base graft
            failed.add(name)
    return failed


def _unexecuted_names(output: str, test_names: list[str], import_failed: set[str]) -> list[str]:
    """Return the requested names that match no test executed in the base run."""
    executed, _, _ = read_test_observations(output)
    return [
        name
        for name in test_names
        if name not in import_failed and not any(_falls_under(test, name) for test in executed)
    ]


def _identity_void(output: str, test_names: list[str], failure_class: FailureClass) -> str | None:
    """Return why the base run is not the NAMED tests' own result, or ``None``.

    Two checks, both GHI #1154:

    * **Identity.** Each requested name must match a test that executed — exactly
      for a ``module.Class.method`` id, by prefix for a module or class name. A
      loader stand-in (``unittest.loader._FailedTest.<leaf>``) never counts as
      executed: its id lies under no requested name, so it matches by construction
      no name a caller can pass.
      One exception keeps the GHI #849 weak-RED policy intact: a present test
      module that raised while importing (see :func:`_import_failed_names`)
      counts, because on a working-tree base that import can only have failed for
      the withheld implementation. On a reconstructed base the resulting ``error``
      is already inconclusive (:attr:`RedWitness.is_conclusive`).
    * **Attribution.** A RED (``assertion`` or ``error``) must include a failure
      under a requested name. A run that failed only elsewhere never observed the
      designated discriminator fail.

    Returns:
        None when every requested name executed (or failed on import) and either the class is not
        a RED, a requested module failed on import, or the RED includes a failure under a
        requested name; otherwise the reason the run is not the named tests' own result.

    """
    import_failed = _import_failed_names(output, test_names)
    unexecuted = _unexecuted_names(output, test_names, import_failed)
    if unexecuted:
        return (
            f"covering test(s) {', '.join(unexecuted)} did not execute in the base graft — "
            "the source/test identity is mismatched, so the run says nothing about them"
        )
    if failure_class not in ("assertion", "error") or import_failed:
        return None
    _, failing, _ = read_test_observations(output)
    if any(_falls_under(test, name) for test in failing for name in test_names):
        return None
    return (
        f"the base run failed only in tests the REQ does not name "
        f"({', '.join(failing) or 'no failing test id was reported'}); none of "
        f"{', '.join(test_names)} failed there"
    )


def run_red_witness(
    *,
    project_root: Path,
    req_id: str,
    test_names: list[str],
    base_commit: str | None = None,
    tests_dir: str = "tests",
    test_runner: list[str] | None = None,
) -> RedWitness:
    """Run ``test_names`` against the base tree and classify how they fail.

    The covering tests run first on the current tree: the baseline must be green
    before a failure on the base tree can be laid at the withheld code's door. The
    base run's class then stands only when the NAMED tests produced it
    (:func:`_identity_void`); otherwise the witness is ``not-applicable``.

    Returns:
        The RedWitness for the run: its failure class from the base-tree run when the named tests
        produced it, or "not-applicable" with the reason in `output_tail` when no base withholds
        anything, the current-tree baseline is not green, a run hangs, no test executed or the
        identity check voids it.

    Raises:
        NoCoveringTestsError: when no covering test names were supplied — a BEHAVIOR REQ with
            no covering test is a coverage defect, not a falsifiability one, and the
            ``@covers`` parity gate is what must report it.

    A witness above this run of the same repository, or two witnesses above it, refuses
    the run with ``NestedWitnessError`` before either test run (GHI #1422).

    """
    if not test_names:
        raise NoCoveringTestsError(req_id)

    resolved = _resolve_base(project_root, req_id, base_commit, tests_dir)
    if resolved is None:
        head = base_commit or resolve_base_commit(project_root)
        return RedWitness(
            req_id=req_id,
            base_commit=head,
            test_names=sorted(test_names),
            exit_status=0,
            failure_class="not-applicable",
            output_tail=(
                f"RED witness did not run: no production hunks were withheld against "
                f"base {head[:12]}, and no earlier tree could be reconstructed for "
                f"{req_id} — its `@covers` string is absent from the test tree's history, "
                f"or the commit that introduced it has no parent. The base tree already "
                f"carries the implementation under test, so the covering test would pass "
                f"there no matter what it asserts. This is NOT a finding about the test."
            ),
        )
    base, provenance = resolved
    runner = (
        list(test_runner)
        if test_runner is not None and len(test_runner) > 0
        else list(DEFAULT_TEST_RUNNER)
    )

    def void(exit_status: int, reason: str, output: str) -> RedWitness:
        """Report a run that could not tell, carrying its reason (GHI #839, #1154)."""
        note = f"RED witness did not run: {reason}. This is NOT a finding about the test."
        return RedWitness(
            req_id=req_id,
            base_commit=base,
            test_names=sorted(test_names),
            exit_status=exit_status,
            failure_class="not-applicable",
            base_provenance=provenance,
            output_tail=f"{note}\n{output}"[-4000:],
        )

    hung = f"exceeded the {_TEST_TIMEOUT_S}s hang bound and was stopped, so the experiment is void"
    # The current-tree run is a witness of the live tree as much as the base-tree run
    # is: refused under a witness of it, and marked for the tests it runs. The two runs
    # are witnessed one after the other, never nested, so the base tree's tests inherit
    # one witness (GHI #1422).
    try:
        with witnessing(project_root):
            baseline_exit, baseline_output = _run_tests(runner, test_names, project_root)
    except subprocess.TimeoutExpired:
        return void(0, f"the covering tests' run on the current tree {hung}", "")
    baseline_reason = _baseline_void(baseline_exit, baseline_output)
    if baseline_reason is not None:
        # No base-tree run happened, so its exit status is recorded as the void runs' 0.
        return void(0, baseline_reason, baseline_output)

    test_files = changed_test_files(project_root, base, tests_dir)
    with base_tree_worktree(project_root, base) as worktree:
        _graft_test_files(project_root, worktree, test_files)
        try:
            exit_status, output = _run_tests(runner, test_names, worktree)
        except subprocess.TimeoutExpired:
            # A hang without the implementation is not the assertion a RED needs, and
            # no exit status exists to classify (GHI #1179).
            return void(0, f"the covering tests' run on the base tree {hung}", "")

    failure_class = classify_failure(exit_status, output)
    # A run that executed no test cannot witness anything either way: a crash before
    # any test ran is not the missing implementation, and an exit 0 with nothing
    # executed did not show the test passes without it (GHI #1154, as GHI #839).
    reason = judge_executed(output) or _identity_void(output, test_names, failure_class)
    if reason is not None:
        return void(exit_status, reason, output)
    return RedWitness(
        req_id=req_id,
        base_commit=base,
        test_names=sorted(test_names),
        exit_status=exit_status,
        failure_class=failure_class,
        base_provenance=provenance,
        output_tail=output[-4000:],
    )


def resolve_covering_test_names(project_root: Path, req_id: str) -> list[str]:
    """Return unittest-addressable names for the tests covering ``req_id``.

    Mirrors ``gzkit.commands.quality._resolve_obpi_test_names`` but scoped to one
    REQ rather than a whole OBPI.

    Returns:
        Sorted unittest-addressable names of the tests under `tests/` that carry `@covers` for
        `req_id`; empty when none do.

    """
    from gzkit.commands.quality import _test_name_from_record
    from gzkit.traceability import EdgeType, scan_test_tree
    from gzkit.triangle import ReqId

    names: set[str] = set()
    for record in scan_test_tree(project_root / "tests"):
        if record.edge_type != EdgeType.COVERS:
            continue
        try:
            target = ReqId.parse(record.target.identifier)
        except ValueError:
            continue
        if str(target) != req_id:
            continue
        name = _test_name_from_record(record, project_root)
        if name is not None:
            names.add(name)
    return sorted(names)


__all__ = [
    "DEFAULT_TEST_RUNNER",
    "WITNESS_TREES_ENV",
    "BaseProvenance",
    "FailureClass",
    "NestedWitnessError",
    "RedWitness",
    "base_tree_worktree",
    "changed_test_files",
    "classify_failure",
    "refuse_nested_witness",
    "resolve_base_commit",
    "resolve_covering_test_names",
    "resolve_introducing_base",
    "run_red_witness",
    "run_tests_on_tree",
    "withheld_production_files",
    "witnessing",
]
