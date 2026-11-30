"""What a re-inspection may carry, read once for its dispatch, brief and import (RP-12 O6 task 3).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a `buy_back` belongs to the
accepted re-inspection of a point holding an open inspector's line while the order's
inspector's deficiency stands (rulings 254, 260 and 265); a `stop` to the refuted
re-inspection of such a point while that deficiency stands unescalated (rulings 257 and
258); and a refuted review carrying none books its findings as lines that join a standing
deficiency, stand alone on an order that takes no block, or take a new deficiency, refused
while another stop stands on an order that takes a block (rulings 59, 252, 263 and 264).
The QAI dispatch admits, the brief offers and the import refuses by these terms alone, so
none of them can admit what another refuses. A bar refuses: a bar no branch knows is
refused, never admitted.

The terms take the ledger and the order's open lines as parameters and read no file
(`.gzkit/rules/hexagonal-architecture.md` rule 4).
"""

from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict, Field

from gzkit.mx.record_rows import OpenLine
from gzkit.order_ledger import order_work_package
from gzkit.work_package_ledger import Hold, is_inspector_deficiency, standing_stop
from gzkit.work_package_run import order_takes_no_block

if TYPE_CHECKING:
    from collections.abc import Sequence

    from gzkit.ledger import Ledger

#: Why a re-inspection may not carry a `buy_back` (rulings 254, 260 and 265).
BuyBackBar = Literal["point-holds-no-line", "no-deficiency"]
#: Why it may not carry a `stop` (rulings 257 and 258).
StopBar = Literal["no-deficiency", "another-stop", "escalated", "point-holds-no-line"]
#: What a refuted review carrying no `stop` books beside its lines (59, 252, 263 and 264).
RefutedBooks = Literal["joins-the-deficiency", "alone", "new-deficiency", "refused"]


class ReinspectionBarredError(ValueError):
    """The import refused a `buy_back` or `stop` the re-inspection's terms bar; nothing written."""

    def __init__(self, message: str, bar: BuyBackBar | StopBar) -> None:
        """Carry the refusal's message and the bar that refused it."""
        super().__init__(message)
        self.bar = bar


class ReinspectionTerms(BaseModel):
    """What one point's re-inspection may carry and what a refuted one books (ruling 265)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    standing: Hold | None = Field(..., description="The stop standing on the order itself")
    point: str | None = Field(..., description="The (I) point re-inspected")
    lines: tuple[OpenLine, ...] = Field(..., description="The order's open inspector's lines")
    takes_block: bool = Field(..., description="The order takes a block (ruling 69)")

    @property
    def own_lines(self) -> tuple[OpenLine, ...]:
        """The open inspector's lines of the point itself (ruling 260)."""
        return tuple(item for item in self.lines if item.line.point == self.point)

    @property
    def held(self) -> bool:
        """Whether the point holds an open inspector's line (rulings 254 and 257)."""
        return self.point is not None and bool(self.own_lines)

    @property
    def buy_back_bar(self) -> BuyBackBar | None:
        """Why a `buy_back` is refused, or None when it is admitted (254, 260 and 265)."""
        if not self.held:
            return "point-holds-no-line"
        if not is_inspector_deficiency(self.standing):
            return "no-deficiency"
        return None

    @property
    def stop_bar(self) -> StopBar | None:
        """Why a `stop` is refused, or None when it is admitted (rulings 257 and 258)."""
        standing = self.standing
        if standing is None:
            return "no-deficiency"
        if not is_inspector_deficiency(standing):
            return "another-stop"
        if standing.escalated:
            return "escalated"
        if not self.held:
            return "point-holds-no-line"
        return None

    @property
    def buy_back(self) -> bool:
        """Whether an accepted re-inspection may carry a `buy_back`."""
        return self.buy_back_bar is None

    @property
    def stop(self) -> bool:
        """Whether a refuted re-inspection may carry a `stop`."""
        return self.stop_bar is None

    @property
    def refuted_books(self) -> RefutedBooks:
        """What a refuted review with no `stop` books beside its lines (59, 252, 263, 264)."""
        if is_inspector_deficiency(self.standing):
            return "joins-the-deficiency"
        if not self.takes_block:
            return "alone"
        if self.standing is not None:
            return "refused"
        return "new-deficiency"


def reinspection_terms(
    ledger: Ledger, order: str, point: str | None, lines: Sequence[OpenLine]
) -> ReinspectionTerms:
    """Read the terms of *point*'s re-inspection on *order*, *lines* the order's open lines.

    Returns:
        The terms, read from the stop standing on the order itself.

    """
    package = order_work_package(ledger, order)
    return ReinspectionTerms(
        standing=standing_stop(ledger, package, order) if package is not None else None,
        point=point,
        lines=tuple(lines),
        takes_block=not order_takes_no_block(ledger, order),
    )
