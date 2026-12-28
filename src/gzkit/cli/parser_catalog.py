"""``gz catalog`` subparser registrations (RP-11 ruling 1).

``gz catalog`` is the catalog's verb group: the capability records now, and the entry verb
and RO-5's verbs after entry as they land (RP-11 ruling 1,
`docs/governance/harbor-ro11-intake.md`). The handler resolves through ``_lazy`` so
``gz --help`` imports none of it. The leaf is written out literally,
``p_x = catalog_commands.add_parser(...)`` then
``p_x.set_defaults(func=lambda a: _lazy(...)(...))``, because the doc-coverage scanner
discovers commands from that shape.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from gzkit.cli.helpers import add_json_flag, build_epilog
from gzkit.cli.parser_handler_manifest import _lazy

if TYPE_CHECKING:
    import argparse

    from gzkit.cli.parser import StableArgumentParser

_EXAMPLE = (
    'gz catalog capability --family SES --name "session resume" '
    '--scope "Resuming a session from its handoff."'
)


_ADMIT_EXAMPLE = (
    'gz catalog admit --capability RQW1 --slug intake --statement "The operator admits an '
    'outcome." --owner g0 --source operator:<insight ts> --module src/gzkit/commands/'
    "catalog_intake.py --reqs reqs.json"
)


_REQ_EXAMPLE = (
    "gz catalog req --outcome OUT-0001 --slug admit-books-first --statement "
    '"An admission books before it writes." --criterion '
    "'a failed store write|the rows stay booked|the ledger' --kind BEHAVIOR"
)


_TRANSITION_EXAMPLE = (
    'gz catalog transition OUT-0001 --to designing --operator-text "Start its specification."'
)


_REOPEN_EXAMPLE = (
    'gz catalog reopen OUT-0001 --req REQ-0012 --reason "Its evidence names the wrong test." '
    '--attestor g0 --operator-text "<the operator\'s words>"'
)


_WITHDRAW_EXAMPLE = (
    'gz catalog withdraw OUT-0001 --attestor g0 --operator-text "<the operator\'s words>"'
)


_APPROVE_EXAMPLE = (
    "gz catalog approve OUT-0001 --specification docs/design/outcomes/OUT-0001-intake.md "
    '--attestor g0 --operator-text "<the operator\'s words>"'
)


_EDIT_EXAMPLE = (
    'gz catalog edit REQ-0012 --field statement --value "An admission books first." '
    "--editor claude-code --approver g0"
)


def register_catalog_parsers(commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register ``gz catalog`` and its subcommands."""
    p_catalog = commands.add_parser(
        "catalog",
        help="The requirements catalog: capabilities, admission, edits, moves, approval",
        description=(
            "Commands over the requirements catalog in data/catalog/ (RP-11 ruling 1).\n"
            "A capability and an admission are written on the operator's word."
        ),
        epilog=build_epilog([_EXAMPLE]),
    )
    catalog_commands = p_catalog.add_subparsers(dest="catalog_command")
    catalog_commands.required = True

    p_capability = catalog_commands.add_parser(
        "capability",
        help="Write a capability with its family's next code",
        description=(
            "Write one capability to data/catalog/capabilities.json: its family, name and\n"
            "scope, its code the family's code and next number, never typed (RP-11 ruling 7).\n"
            "Exit 1 for a family the legend does not hold; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog([_EXAMPLE, f"{_EXAMPLE} --json"]),
    )
    p_capability.add_argument(
        "--family", required=True, help="The family's three-letter code, one the legend holds"
    )
    p_capability.add_argument("--name", required=True, help="The capability's name")
    p_capability.add_argument("--scope", required=True, help="The capability's scope, one sentence")
    add_json_flag(p_capability)
    p_capability.set_defaults(
        func=lambda a: _lazy("catalog_capability_cmd")(
            family=a.family, name=a.name, scope=a.scope, as_json=a.as_json
        )
    )
    _register_catalog_intake(catalog_commands)
    _register_catalog_edit(catalog_commands)
    _register_catalog_lifecycle(catalog_commands)


def _register_catalog_intake(
    catalog_commands: argparse._SubParsersAction[StableArgumentParser],
) -> None:
    """Register ``gz catalog admit`` and ``gz catalog req`` (RP-11 ruling 1; Path 1)."""
    p_admit = catalog_commands.add_parser(
        "admit",
        help="Admit an outcome with its REQs on the operator's word",
        description=(
            "Admit one outcome under a capability, with its source, modules and REQs, possibly\n"
            "none (RP-11 ruling 1; Path 1). The intake and each REQ are booked on the ledger\n"
            "before data/catalog/ is written; --resume finishes a booked admission.\n"
            "Exit 1 for a missing store or flag; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog([_ADMIT_EXAMPLE, "gz catalog admit --resume OUT-0001"]),
    )
    p_admit.add_argument("--capability", help="The capability's code, one the catalog holds")
    p_admit.add_argument("--slug", help="The outcome id's last part, frozen at minting")
    p_admit.add_argument("--statement", help="What the outcome delivers")
    p_admit.add_argument("--owner", help="Who owns the outcome")
    p_admit.add_argument("--source", help="The door and its record, as <door>:<record>")
    p_admit.add_argument(
        "--module", action="append", default=[], help="A path the outcome owns (repeatable)"
    )
    p_admit.add_argument(
        "--user-facing", action="store_true", help="A user observes it (decision 10)"
    )
    p_admit.add_argument(
        "--governed-by", action="append", default=[], help="An ADR governing it (repeatable)"
    )
    p_admit.add_argument(
        "--depends-on", action="append", default=[], help="An outcome, gate or external it needs"
    )
    p_admit.add_argument("--feature", help="Its feature file, when user-facing")
    p_admit.add_argument("--reqs", type=Path, help="A JSON list of REQ drafts admitted with it")
    p_admit.add_argument("--resume", help="Finish the booked admission of this OUT- id")
    add_json_flag(p_admit)
    p_admit.set_defaults(
        func=lambda a: _lazy("catalog_admit_cmd")(
            resume=a.resume,
            capability=a.capability,
            slug=a.slug,
            outcome={
                "statement": a.statement,
                "owner": a.owner,
                "modules": a.module,
                "user_facing": a.user_facing,
                "governed_by": a.governed_by,
                "depends_on": a.depends_on,
                "feature": a.feature,
            },
            source=a.source,
            reqs_file=a.reqs,
            as_json=a.as_json,
        )
    )

    p_req = catalog_commands.add_parser(
        "req",
        help="Admit one catalog REQ into an admitted outcome",
        description=(
            "Admit one catalog REQ into an outcome already admitted, at revision 1 (RP-11 Path\n"
            "1). It is booked as catalog_req_admitted before data/catalog/reqs.json is written;\n"
            "--resume finishes a booked admission.\n"
            "Exit 1 for a missing outcome, store or flag; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog([_REQ_EXAMPLE, "gz catalog req --resume REQ-0012"]),
    )
    p_req.add_argument("--outcome", help="The admitted outcome's OUT- id or short form")
    p_req.add_argument("--slug", help="The REQ id's last part, frozen at minting")
    p_req.add_argument("--statement", help="The obligation: effect and rationale")
    p_req.add_argument(
        "--criterion",
        action="append",
        default=[],
        help="'<state>|<outcome>|<evidence>' (repeatable; at least one)",
    )
    p_req.add_argument(
        "--kind", choices=("BEHAVIOR", "SUPPORT", "STRUCTURAL-FENCE"), help="The REQ's kind"
    )
    p_req.add_argument(
        "--significant", action="store_true", help="Architecturally significant (an ASR)"
    )
    p_req.add_argument("--decided-by", help="The ADR deciding a significant REQ")
    p_req.add_argument(
        "--derives-from", action="append", default=[], help="A PRD need it derives from"
    )
    p_req.add_argument(
        "--applies-to", action="append", default=[], help="A target, for a Q-family NFR"
    )
    p_req.add_argument("--supersedes", help="The REQ this one supersedes")
    p_req.add_argument("--resume", help="Finish the booked admission of this REQ id")
    add_json_flag(p_req)
    p_req.set_defaults(
        func=lambda a: _lazy("catalog_req_cmd")(
            resume=a.resume,
            outcome=a.outcome,
            slug=a.slug,
            record={
                "statement": a.statement,
                "kind": a.kind,
                "significant": a.significant,
                "decided_by": a.decided_by,
                "derives_from": a.derives_from,
                "applies_to": a.applies_to,
                "supersedes": a.supersedes,
            },
            criteria=a.criterion,
            as_json=a.as_json,
        )
    )


def _register_catalog_edit(
    catalog_commands: argparse._SubParsersAction[StableArgumentParser],
) -> None:
    """Register ``gz catalog edit`` (REQ-0024; RP-5's rulings of 2026-10-31)."""
    p_edit = catalog_commands.add_parser(
        "edit",
        help="Edit one field of an admitted outcome or REQ, on the record",
        description=(
            "Edit one field of an outcome, a catalog REQ or a repair REQ. It is booked as\n"
            "catalog_edited, with who made it and who approved it, before data/catalog/ is\n"
            "written (REQ-0024). An edit to a REQ's statement or criteria is a clarification\n"
            "and raises its counter; a changed obligation is a new REQ that supersedes it.\n"
            "--resume finishes a booked edit whose store write failed, booking nothing.\n"
            "Exit 1 for a missing record or flag; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog(
            [
                _EDIT_EXAMPLE,
                "gz catalog edit OUT-0001 --field depends_on --clear ...",
                "gz catalog edit REQ-0012 --resume",
            ]
        ),
    )
    p_edit.add_argument("record", help="The outcome's or REQ's id or short form")
    p_edit.add_argument("--field", help="The field to edit, one of a closed list")
    p_edit.add_argument(
        "--value",
        dest="values",
        action="append",
        default=[],
        help="The new content; repeat it for each entry of a list or criterion",
    )
    p_edit.add_argument(
        "--clear", action="store_true", help="Empty a list or an optional field instead"
    )
    p_edit.add_argument("--editor", help="Who makes the edit")
    p_edit.add_argument("--approver", help="Who approved it")
    p_edit.add_argument(
        "--resume", action="store_true", help="Write the booked edit whose store write failed"
    )
    add_json_flag(p_edit)
    p_edit.set_defaults(
        func=lambda a: _lazy("catalog_edit_cmd")(
            record=a.record,
            field=a.field,
            values=a.values,
            clear=a.clear,
            editor=a.editor,
            approver=a.approver,
            resume=a.resume,
            as_json=a.as_json,
        )
    )


def _register_catalog_lifecycle(
    catalog_commands: argparse._SubParsersAction[StableArgumentParser],
) -> None:
    """Register ``gz catalog transition``, ``reopen``, ``withdraw`` and ``approve``."""
    p_transition = catalog_commands.add_parser(
        "transition",
        help="Move an admitted outcome into designing or a side state",
        description=(
            "Book one lifecycle move for an admitted outcome on the operator's words: designing,\n"
            "blocked or deferred, or the return to a side state's origin (requirements model\n"
            "§ 13.6 correction 4). Other states have their own writers.\n"
            "Exit 1 for an outcome the store does not hold; exit 3 when the grammar refuses it."
        ),
        epilog=build_epilog([_TRANSITION_EXAMPLE]),
    )
    p_transition.add_argument("outcome", help="The admitted outcome's OUT- id or short form")
    p_transition.add_argument(
        "--to",
        dest="to_state",
        required=True,
        choices=("designing", "blocked", "deferred", "queued", "specified", "verified"),
        help="The state to move into; a return names the side state's origin",
    )
    p_transition.add_argument(
        "--operator-text", required=True, help="The operator's words, booked as evidence"
    )
    add_json_flag(p_transition)
    p_transition.set_defaults(
        func=lambda a: _lazy("catalog_transition_cmd")(
            outcome=a.outcome,
            to_state=a.to_state,
            operator_text=a.operator_text,
            as_json=a.as_json,
        )
    )

    p_reopen = catalog_commands.add_parser(
        "reopen",
        help="Reopen an outcome to change bound requirements it names",
        description=(
            "Return an outcome with a bound requirement to designing, on the operator's words,\n"
            "naming the requirements to change and why (REQ-0026). It unlocks those and the\n"
            "outcome's own locked fields, once no open order or package holds them.\n"
            "Exit 1 for a record the store does not hold; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog([_REOPEN_EXAMPLE]),
    )
    p_reopen.add_argument("outcome", help="The admitted outcome's OUT- id or short form")
    p_reopen.add_argument(
        "--req",
        dest="reqs",
        action="append",
        required=True,
        help="A bound requirement of the outcome to change (repeatable)",
    )
    p_reopen.add_argument("--reason", required=True, help="Why they change")
    p_reopen.add_argument(
        "--attestor", required=True, help="The human reopening it (never an agent)"
    )
    p_reopen.add_argument("--operator-text", required=True, help="The operator's words, verbatim")
    add_json_flag(p_reopen)
    p_reopen.set_defaults(
        func=lambda a: _lazy("catalog_reopen_cmd")(
            outcome=a.outcome,
            reqs=a.reqs,
            reason=a.reason,
            attestor=a.attestor,
            operator_text=a.operator_text,
            as_json=a.as_json,
        )
    )

    p_withdraw = catalog_commands.add_parser(
        "withdraw",
        help="Withdraw an outcome that was never released, for good",
        description=(
            "Move an outcome never released to the terminal withdrawn on the operator's words,\n"
            "once no open package names it, and set it retired (REQ-0027). It and its\n"
            "requirements stay in the catalog, locked. --resume writes a failed store write.\n"
            "Exit 1 for a missing outcome, store or flag; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog([_WITHDRAW_EXAMPLE, "gz catalog withdraw OUT-0001 --resume"]),
    )
    p_withdraw.add_argument("outcome", help="The admitted outcome's OUT- id or short form")
    p_withdraw.add_argument("--attestor", help="The human withdrawing it (never an agent)")
    p_withdraw.add_argument("--operator-text", help="The operator's words, verbatim")
    p_withdraw.add_argument(
        "--resume", action="store_true", help="Write the retired field from the withdrawal"
    )
    add_json_flag(p_withdraw)
    p_withdraw.set_defaults(
        func=lambda a: _lazy("catalog_withdraw_cmd")(
            outcome=a.outcome,
            resume=a.resume,
            attestor=a.attestor,
            operator_text=a.operator_text,
            as_json=a.as_json,
        )
    )

    p_approve = catalog_commands.add_parser(
        "approve",
        help="Book the operator's approval of an outcome's specification",
        description=(
            "Book the operator's approval of an outcome's committed specification with its REQ\n"
            "set, at least one (requirements model § 13.6 correction 2); the first approval\n"
            "moves the outcome from designing into specified. --resume writes the field.\n"
            "Exit 1 for a missing outcome, store or flag; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog([_APPROVE_EXAMPLE, "gz catalog approve OUT-0001 --resume"]),
    )
    p_approve.add_argument("outcome", help="The admitted outcome's OUT- id or short form")
    p_approve.add_argument(
        "--specification", help="The committed specification under docs/design/outcomes/"
    )
    p_approve.add_argument("--attestor", help="The human approving it (never an agent)")
    p_approve.add_argument("--operator-text", help="The operator's words, verbatim")
    p_approve.add_argument(
        "--resume", action="store_true", help="Write the specification field from the approval"
    )
    add_json_flag(p_approve)
    p_approve.set_defaults(
        func=lambda a: _lazy("catalog_approve_cmd")(
            outcome=a.outcome,
            resume=a.resume,
            specification=a.specification,
            attestor=a.attestor,
            operator_text=a.operator_text,
            as_json=a.as_json,
        )
    )
