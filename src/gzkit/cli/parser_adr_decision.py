"""Parser for the classic ADR verbs under ``gz adr`` (operator, 2026-12-22).

``new``, ``revise``, ``approve``, ``retire`` and ``show``: the ADR returned to its true purpose,
one architecture decision per record, made Current only by the operator's approval of an
identified edition (the classic ADR rulings of 2026-11-08). Handlers live in
``gzkit.commands.adr_decision``.
"""

from typing import TYPE_CHECKING

from gzkit.cli.helpers import add_json_flag, build_epilog
from gzkit.cli.parser_handler_manifest import _lazy

if TYPE_CHECKING:
    import argparse

    from gzkit.cli.parser import StableArgumentParser

_APPROVE_EXAMPLE = (
    'gz adr approve ADR-0001 --edition 001 --attestor g0 --operator-text "approve edition 001"'
)
_RETIRE_EXAMPLE = (
    'gz adr retire ADR-0001 --reason "Superseded." --replaced-by ADR-0002 --attestor g0 '
    '--operator-text "retire it"'
)


def _register_adr_decision(adr_commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register the classic ADR's verbs on the ``gz adr`` group."""
    p_new = adr_commands.add_parser(
        "new",
        help="Write a proposed classic ADR's first edition, taking the next number",
        description=(
            "Write a proposed architecture decision, ADR-nnnn-<slug>, as its first edition\n"
            "under docs/design/decisions/ from the classic template. Exit 1 for a bad title\n"
            "or slug."
        ),
        epilog=build_epilog(['gz adr new --title "Ledger first" --slug ledger-first']),
    )
    p_new.add_argument("--title", required=True, help="The decision's title")
    p_new.add_argument("--slug", required=True, help="The decision's slug, frozen at minting")
    add_json_flag(p_new)
    p_new.set_defaults(
        func=lambda a: _lazy("adr_new_cmd")(title=a.title, slug=a.slug, as_json=a.as_json)
    )

    p_revise = adr_commands.add_parser(
        "revise",
        help="Write a decision's next edition for an editorial change",
        description=(
            "Write the next edition of a classic ADR from its newest, for an editorial change;\n"
            "a different choice is a new ADR. Exit 1 for an unknown decision; exit 3 when it\n"
            "is Retired."
        ),
        epilog=build_epilog(["gz adr revise ADR-0001"]),
    )
    p_revise.add_argument("decision", help="The decision's ADR-nnnn-<slug> id or ADR-nnnn")
    add_json_flag(p_revise)
    p_revise.set_defaults(
        func=lambda a: _lazy("adr_revise_cmd")(decision=a.decision, as_json=a.as_json)
    )

    p_approve = adr_commands.add_parser(
        "approve",
        help="Book the operator's approval of one edition, making the decision Current",
        description=(
            "Book the operator's approval of one committed edition of a classic ADR, which\n"
            "alone makes it Current, then write the edition's approval fields. --resume\n"
            "writes them from the ledger. Exit 1 for an unknown decision, edition or flag;\n"
            "exit 3 when the edition is uncommitted or the decision Retired."
        ),
        epilog=build_epilog([_APPROVE_EXAMPLE, "gz adr approve ADR-0001 --resume"]),
    )
    p_approve.add_argument("decision", help="The decision's ADR-nnnn-<slug> id or ADR-nnnn")
    p_approve.add_argument("--edition", help="The edition approved, 001 or ADR-nnnn-001")
    p_approve.add_argument("--attestor", help="The human approving it (never an agent)")
    p_approve.add_argument("--operator-text", help="The operator's words, verbatim")
    p_approve.add_argument(
        "--resume", action="store_true", help="Write the edition's fields from the ledger"
    )
    add_json_flag(p_approve)
    p_approve.set_defaults(
        func=lambda a: _lazy("adr_approve_cmd")(
            decision=a.decision,
            edition=a.edition,
            attestor=a.attestor,
            operator_text=a.operator_text,
            resume=a.resume,
            as_json=a.as_json,
        )
    )

    p_retire = adr_commands.add_parser(
        "retire",
        help="Book a decision's retirement with its reason and replacement",
        description=(
            "Book the operator's retirement of a classic ADR with its reason and, if any, the\n"
            "decision replacing it, then write its retirement fields. --resume writes them\n"
            "from the ledger. Exit 1 for an unknown decision or a missing flag; exit 3 when it\n"
            "is already Retired."
        ),
        epilog=build_epilog([_RETIRE_EXAMPLE, "gz adr retire ADR-0001 --resume"]),
    )
    p_retire.add_argument("decision", help="The decision's ADR-nnnn-<slug> id or ADR-nnnn")
    p_retire.add_argument("--reason", help="Why the decision no longer applies")
    p_retire.add_argument("--replaced-by", help="The decision that replaces it, if any")
    p_retire.add_argument("--attestor", help="The human retiring it (never an agent)")
    p_retire.add_argument("--operator-text", help="The operator's words, verbatim")
    p_retire.add_argument(
        "--resume", action="store_true", help="Write the retirement fields from the ledger"
    )
    add_json_flag(p_retire)
    p_retire.set_defaults(
        func=lambda a: _lazy("adr_retire_cmd")(
            decision=a.decision,
            reason=a.reason,
            replaced_by=a.replaced_by,
            attestor=a.attestor,
            operator_text=a.operator_text,
            resume=a.resume,
            as_json=a.as_json,
        )
    )

    p_show = adr_commands.add_parser(
        "show",
        help="Show a decision, its state from the ledger and the ASRs it decides",
        description=(
            "Show a classic ADR: its state as the ledger holds it, its editions, and the\n"
            "significant catalog REQs whose decided_by names it. Exit 1 for an unknown decision."
        ),
        epilog=build_epilog(["gz adr show ADR-0001", "gz adr show ADR-0001 --json"]),
    )
    p_show.add_argument("decision", help="The decision's ADR-nnnn-<slug> id or ADR-nnnn")
    add_json_flag(p_show)
    p_show.set_defaults(
        func=lambda a: _lazy("adr_show_cmd")(decision=a.decision, as_json=a.as_json)
    )
