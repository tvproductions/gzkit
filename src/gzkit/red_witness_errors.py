"""Typed RED-witness failures (RO-9, TRY003).

Kept beside :mod:`gzkit.red_witness` because that module was over the
600-line module size limit then in ``.gzkit/rules/pythonic.md``.
"""


class BaseCommitUnresolvedError(RuntimeError):
    """``git rev-parse HEAD`` could not resolve the base commit."""

    def __init__(self, stderr: str) -> None:
        """Build the message from ``stderr``."""
        super().__init__(f"cannot resolve base commit: {stderr}")


class BaseWorktreeError(RuntimeError):
    """``git worktree add`` could not create the base-tree worktree."""

    def __init__(self, stderr: str) -> None:
        """Build the message from ``stderr``."""
        super().__init__(f"cannot create base worktree: {stderr}")


class NoCoveringTestsError(ValueError):
    """A RED witness was requested for a REQ with no covering tests."""

    def __init__(self, req_id: str) -> None:
        """Build the message from ``req_id``."""
        self.req_id = req_id
        super().__init__(f"no covering tests supplied for {req_id}; nothing to witness")


class NestedWitnessError(RuntimeError):
    """A witness was asked for with two witnesses already above this run."""

    def __init__(self, target: str, held: str) -> None:
        """Build the three-part recovery message for *target*, under the witnesses *held*."""
        self.target = target
        self.held = held
        super().__init__(
            f"refused to witness {target}: two witnesses are already above this run "
            f"({held}), and a witness started that deep is the runaway a witness inside its "
            "own witness becomes, each level reverting and re-running the same tests "
            "(GHI #1422). A test that reaches run_commit_witness, run_red_witness, run_pair "
            "or run_canaries must witness a temporary repository of its own, or patch the "
            "runner it reaches."
        )
