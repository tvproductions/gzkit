"""``gz wp`` subparser registrations (drydock RO-5 tranche 2).

The verbs the operator named on 2026-10-28, selection "gz wp <verb> (Recommended)".
Handlers resolve through ``_lazy`` so ``gz --help`` imports none of them. Each leaf
is written out literally, ``p_x = wp_commands.add_parser(...)`` then
``p_x.set_defaults(func=lambda a: _lazy(...)(...))``, because the doc-coverage
scanner discovers commands from that shape.
"""

from typing import TYPE_CHECKING

from gzkit.cli.helpers import add_dry_run_flag, add_json_flag, build_epilog
from gzkit.cli.parser_acceptance import acceptance_handler, configure_acceptance_parser
from gzkit.cli.parser_handler_manifest import _lazy
from gzkit.cli.parser_wp_discrepancy import _register_wp_discrepancy
from gzkit.cli.parser_wp_entry import _register_wp_entry
from gzkit.cli.parser_wp_order import _register_wp_order
from gzkit.cli.parser_wp_req import _register_wp_req
from gzkit.cli.parser_wp_tag import _register_wp_tag

#: A stop's triggers, `gzkit.events.StopTrigger`'s nine kept off the help path (ruling 206).
STOP_TRIGGERS: tuple[str, ...] = (
    "unclear-procedure",
    "rework",
    "tag-discrepancy",
    "surveillance-hold",
    "out-of-specification",
    "destructive",
    "scope-change",
    "inspector-deficiency",
    "operator-decision",
)
#: A resolution's answers, `gzkit.events.StopAnswer`'s ten kept off the help path (rulings
#: 13 and 213 to 217).
STOP_ANSWERS: tuple[str, ...] = (
    "pen-and-ink",
    "escalate",
    "remedy-authorized",
    "rework-done",
    "tag-corrected",
    "change-order",
    "accepted-departure",
    "operator-ruling",
    "surveillance-resolved",
    "buy-back",
)

if TYPE_CHECKING:
    import argparse

    from gzkit.cli.parser import StableArgumentParser

_WITHDRAW_EXAMPLE = (
    "gz wp withdraw-legacy OBPI-0.35.0-11-corpus-shape-witness "
    '--reason "carried to REQ-0007-corpus-shape" --attestor g0'
)
_RUNGS = ("pen_and_ink", "change_order", "attachment", "supplement", "alteration", "departure")


def register_wp_parsers(commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register ``gz wp`` and its subcommands."""
    p_wp = commands.add_parser(
        "wp",
        help="Work packages: the record, its lifecycle and its change ladder",
        description=(
            "Commands over the work packages in data/catalog/work_packages.json\n"
            "and their ledger events. Lifecycle, one step at a time: initiated,\n"
            "frozen, commenced, accepted, closed."
        ),
        epilog=build_epilog(["gz wp show RP-0016-astral"]),
    )
    wp_commands = p_wp.add_subparsers(dest="wp_command")
    wp_commands.required = True
    _register_wp_record(wp_commands)
    _register_wp_lifecycle(wp_commands)
    _register_wp_close_change(wp_commands)
    _register_wp_run(wp_commands)
    _register_wp_acceptance(wp_commands)
    _register_wp_order(wp_commands)
    _register_wp_req(wp_commands)
    _register_wp_tag(wp_commands)
    _register_wp_entry(wp_commands)
    _register_wp_discrepancy(wp_commands)
    _register_wp_withdraw_legacy(wp_commands)


def _register_wp_withdraw_legacy(
    wp_commands: argparse._SubParsersAction[StableArgumentParser],
) -> None:
    """Register ``gz wp withdraw-legacy``, the successor to ``gz obpi withdraw``."""
    p_withdraw = wp_commands.add_parser(
        "withdraw-legacy",
        help="Withdraw a legacy unit, permanently, on a human witness",
        description=(
            "Withdraw a legacy OBPI: one-way, and read as withdrawn everywhere. The\n"
            "successor to gz obpi withdraw, accepting legacy ids (RO-14 act 7)."
        ),
        epilog=build_epilog([_WITHDRAW_EXAMPLE]),
    )
    p_withdraw.add_argument("unit", help="The legacy unit's id, OBPI-<X.Y.Z-NN-slug>")
    p_withdraw.add_argument("--reason", required=True, help="Why, and where its REQs went")
    # Human-act verb (GHI #1036): only a human witnesses a withdrawal, so never defaulted.
    p_withdraw.add_argument("--attestor", required=True, help="The human witness, never defaulted")
    add_dry_run_flag(p_withdraw, help_override="Show the event without booking it")
    add_json_flag(p_withdraw)
    p_withdraw.set_defaults(
        func=lambda a: _lazy("wp_withdraw_legacy_cmd")(
            unit=a.unit,
            reason=a.reason,
            attestor=a.attestor,
            dry_run=a.dry_run,
            as_json=a.as_json,
        )
    )


def _dispatch_or_void(parser: argparse.ArgumentParser, a: argparse.Namespace) -> object:
    """Route ``gz wp dispatch`` to its booking or, with ``--void``, to its void.

    Booking needs ``--role`` and ``--model`` and takes no ``--void``; a void
    takes none of booking's flags. A wrong combination is a usage error, exit 2.

    Returns:
        What the handler returns.

    """
    if a.void is not None:
        booking = ("--role", "--model", "--req", "--root", "--order")
        given = [flag for flag in booking if getattr(a, flag[2:]) is not None]
        if given:
            parser.error(f"--void abandons a dispatch; it takes no {', '.join(given)}")
        return _lazy("wp_dispatch_void_cmd")(
            work_package=a.work_package,
            dispatch_id=a.void,
            reason=a.reason,
            called_by_subagent=bool(getattr(a, "called_by_subagent", False)),
            as_json=a.as_json,
        )
    missing = [flag for flag, value in (("--role", a.role), ("--model", a.model)) if value is None]
    if missing:
        parser.error(f"the following arguments are required: {', '.join(missing)}")
    return _lazy("wp_dispatch_cmd")(
        fields={
            "work_package": a.work_package,
            "role": a.role,
            "model": a.model,
            "req": a.req,
            "reason": a.reason,
            "root": a.root,
            "order": a.order,
        },
        as_json=a.as_json,
    )


def _register_wp_run(wp_commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register ``gz wp dispatch``, ``block`` and ``unblock`` (RO-14 tranche 1)."""
    p_dispatch = wp_commands.add_parser(
        "dispatch",
        help="Record a dispatch on a package or order, holding the fix-cycle bound",
        description=(
            "Record one dispatch on a work package's or an order's run. The cycle past\n"
            "the fix-cycle bound is refused whatever was ruled (GHI #1200). The dispatch\n"
            "is bound to a minted id and its intended root; put the printed line in\n"
            "the dispatched agent's prompt (RP-12 rulings 1 and 35). --void abandons\n"
            "a booked dispatch, refused from a subagent's call (ruling 42). --order\n"
            "dispatches on a commenced order, against a REQ its freeze holds (ruling 57);\n"
            "a repair package's dispatch names its order (RP-12 ruling 44). Repair\n"
            "takes a frozen order and Restoration a commenced one, a repair package's\n"
            "order alone, each naming no REQ, its subject the order (rulings 109, 131, 132)."
        ),
        epilog=build_epilog(
            [
                "gz wp dispatch RP-0001-x --role Implementer --model sonnet --req REQ-0001-z",
                (
                    "gz wp dispatch RP-0001-x --order RO-0001-y --role Implementer --model m"
                    " --req REQ-0001-z"
                ),
                "gz wp dispatch RP-0001-x --order RO-0001-y --role Repair --model m",
                (
                    "gz wp dispatch RP-0001-x --role Implementer --model m --req REQ-0001-z"
                    " --root ../tmp"
                ),
                "gz wp dispatch RP-0001-x --void D-0123456789abcdef --reason 'never spawned'",
            ]
        ),
    )
    p_dispatch.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_dispatch.add_argument(
        "--role",
        default=None,
        help="The dispatched role; QAI is refused (RP-12 ruling 236)",
    )
    p_dispatch.add_argument("--model", default=None, help="The model tier; required to book")
    p_dispatch.add_argument(
        "--req",
        default=None,
        help="The frozen REQ dispatched against; Repair and Restoration name none",
    )
    p_dispatch.add_argument(
        "--reason", default=None, help="Why the run is single-driver, or why a dispatch is voided"
    )
    p_dispatch.add_argument(
        "--void", default=None, metavar="D-ID", help="Abandon this booked dispatch instead"
    )
    p_dispatch.add_argument(
        "--root",
        default=None,
        help="The project root the dispatch is for; defaults to this project's",
    )
    p_dispatch.add_argument(
        "--order", default=None, help="The order dispatched on, RO-/WO-nnnn-<slug>"
    )
    add_json_flag(p_dispatch)
    p_dispatch.set_defaults(func=lambda a: _dispatch_or_void(p_dispatch, a))

    p_inspect = wp_commands.add_parser(
        "inspect",
        help="Mint a QAI dispatch against an owed (I) point and print its brief",
        description=(
            "Mint the one QAI dispatch the runtime books, against an (I) point the\n"
            "order's record owes: a tag's hanging, <TAG-id>/hang, its clearing,\n"
            "<TAG-id>/clear, a red witness, <TAG-id>/red or <order-id>/red/<kind>:<name>,\n"
            "taken with its pair receipt, or the final inspection, <order-id>/final\n"
            "(RP-12 rulings 14, 236, 242, 245, 268, 271 and 274). The coordinator\n"
            "dispatches no inspector, so `gz wp dispatch --role QAI` is refused. It\n"
            "refuses a point not owed, one signed or holding a live QAI dispatch, and an\n"
            "order not a repair package's; it prints the brief, the dispatch line, the\n"
            "point's events, its check and the return contract, to relay unaltered\n"
            "(ruling 246)."
        ),
        epilog=build_epilog(
            [
                "gz wp inspect RP-0001-x --order RO-0001-y --point TAG-0001-z/hang --model sonnet",
                (
                    "gz wp inspect RP-0001-x --order RO-0001-y --point TAG-0001-z/clear --model"
                    " m --json"
                ),
                (
                    "gz wp inspect RP-0001-x --order RO-0001-y --point TAG-0001-z/red --model m"
                    " --pair-receipt artifacts/receipts/arb-pair-<id>.json"
                ),
            ]
        ),
    )
    p_inspect.add_argument("work_package", help="The repair package's id, RP-/WP-nnnn-<slug>")
    p_inspect.add_argument(
        "--order", required=True, help="The order that owes the point, RO-/WO-nnnn-<slug>"
    )
    p_inspect.add_argument(
        "--point",
        required=True,
        help="The (I) point: <TAG-id>/<hang|clear|red>, <order-id>/red/<kind>:<name> or /final",
    )
    p_inspect.add_argument("--model", required=True, help="The model tier the inspector runs on")
    p_inspect.add_argument(
        "--pair-receipt",
        default=None,
        metavar="PATH",
        help="A red-witness point's pair receipt, written by `gz arb pair`",
    )
    p_inspect.add_argument(
        "--root",
        default=None,
        help="The project root the dispatch is for; defaults to this project's",
    )
    add_json_flag(p_inspect)
    p_inspect.set_defaults(
        func=lambda a: _lazy("wp_inspect_cmd")(
            fields={
                "work_package": a.work_package,
                "order": a.order,
                "point": a.point,
                "model": a.model,
                "root": a.root,
            },
            pair_receipt=a.pair_receipt,
            as_json=a.as_json,
        )
    )

    p_block = wp_commands.add_parser(
        "block",
        help="Book a stop: a package or order awaits its resolver",
        description=(
            "Book a stop on its trigger (RP-12 rulings 12 and 206). The runtime writes\n"
            "the fix-cycle count, the exits used, and the stop's reach and resolver,\n"
            "read from its trigger, so the facts are not the agent's. --order holds\n"
            "that order alone (ruling 59); a repair package's stop names its order\n"
            "(ruling 44). The coordinator's unstamped call names --order; a\n"
            "performer's stamped call names its --dispatch and stops its own order\n"
            "(ruling 207). The tag clear books a tag discrepancy itself."
        ),
        epilog=build_epilog(
            [
                (
                    "gz wp block RP-0001-x --trigger operator-decision --reason R "
                    '--next-action "rule on REQ-0001-z"'
                ),
                (
                    "gz wp block RP-0001-x --order RO-0001-y --trigger unclear-procedure "
                    '--reason R --next-action "amend the procedure"'
                ),
            ]
        ),
    )
    p_block.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_block.add_argument(
        "--trigger", required=True, choices=STOP_TRIGGERS, help="The stop's trigger (ruling 206)"
    )
    p_block.add_argument("--reason", required=True, help="Why the package cannot proceed")
    p_block.add_argument("--next-action", required=True, help="The decision the resolver owes")
    p_block.add_argument("--order", default=None, help="The order held alone, RO-/WO-nnnn-<slug>")
    p_block.add_argument(
        "--dispatch",
        default=None,
        help="The live performer stopping its own order, the one this call is stamped with",
    )
    add_json_flag(p_block)
    p_block.set_defaults(
        func=lambda a: _lazy("wp_block_cmd")(
            request={
                "work_package": a.work_package,
                "trigger": a.trigger,
                "reason": a.reason,
                "next_action": a.next_action,
                "order": a.order,
                "dispatch": a.dispatch,
            },
            called_by_subagent=bool(getattr(a, "called_by_subagent", False)),
            stamped_dispatch_id=getattr(a, "stamped_dispatch_id", None),
            as_json=a.as_json,
        )
    )

    p_unblock = wp_commands.add_parser(
        "unblock",
        help="Record a stop's resolution, or the operator's lift of it",
        description=(
            "Record the stop's resolver's answer, one from the closed list its trigger\n"
            "allows, with the evidence it cites (RP-12 ruling 13). The operator's answers\n"
            "carry --attestor and --operator-text; the coordinator's carry neither, its\n"
            "mark the open MX session. escalate and remedy-authorized clear nothing. At\n"
            "the bound the operator's ruling names one exit. --lift is the operator's lift\n"
            "of any stop without a resolution, on their words alone (rulings 222, 223).\n"
            "A subagent's call is refused an operator's act. --order answers that order's\n"
            "stop (ruling 59); a repair package's unblock names its order (ruling 44)."
        ),
        epilog=build_epilog(
            [
                'gz wp unblock RP-0001-x --attestor g0 --operator-text "hold" --exit hold',
                "gz wp unblock RP-0001-x --order RO-0001-y --answer remedy-authorized",
                "gz wp unblock RP-0001-x --order RO-0001-y --answer rework-done --entry ENT-0001-z",
                (
                    "gz wp unblock RP-0001-x --order RO-0001-y --lift --attestor g0"
                    ' --operator-text "go"'
                ),
                "gz wp unblock RP-0001-x --order RO-0001-y --answer buy-back --review <review-id>",
            ]
        ),
    )
    p_unblock.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_unblock.add_argument(
        "--answer",
        default=None,
        choices=STOP_ANSWERS,
        metavar="ANSWER",
        help="The answer, one its trigger allows; operator-ruling by default on a block",
    )
    p_unblock.add_argument(
        "--lift",
        action="store_true",
        help="The operator's lift of the stop, without a resolution (rulings 222, 223)",
    )
    p_unblock.add_argument(
        "--operator-text", default=None, help="The operator's words, verbatim (ruling 225)"
    )
    # Human-act verb (GHI #1036): the ruling is the operator's own, so never defaulted.
    p_unblock.add_argument("--attestor", default=None, help="Who ruled, never defaulted")
    p_unblock.add_argument(
        "--exit",
        dest="exit_taken",
        default=None,
        help="reopen, departure, hold or terminate; required at the bound",
    )
    p_unblock.add_argument("--req", default=None, help="The REQ a reopen or departure names")
    p_unblock.add_argument("--order", default=None, help="The order unblocked, RO-/WO-nnnn-<slug>")
    p_unblock.add_argument("--commit", default=None, help="pen-and-ink: the amending commit")
    p_unblock.add_argument(
        "--entry",
        dest="entries",
        action="append",
        default=[],
        help="rework-done: an entry booked since the remedy, repeatable",
    )
    p_unblock.add_argument(
        "--tag",
        dest="tags",
        action="append",
        default=[],
        help="tag-corrected: a tag on the stopped surface, repeatable",
    )
    p_unblock.add_argument(
        "--departure", default=None, help="accepted-departure: the waiver recorded since"
    )
    p_unblock.add_argument(
        "--review", default=None, help="buy-back: the accepted (I) review that buys back"
    )
    add_json_flag(p_unblock)
    p_unblock.set_defaults(
        func=lambda a: _lazy("wp_unblock_cmd")(
            fields={
                "work_package": a.work_package,
                "answer": a.answer,
                "lift": a.lift,
                "operator_text": a.operator_text,
                "attestor": a.attestor,
                "exit_taken": a.exit_taken,
                "req": a.req,
                "order": a.order,
                "commit": a.commit,
                "entries": tuple(a.entries),
                "tags": tuple(a.tags),
                "departure": a.departure,
                "review": a.review,
            },
            called_by_subagent=bool(getattr(a, "called_by_subagent", False)),
            as_json=a.as_json,
        )
    )


def _register_wp_record(wp_commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register ``gz wp new``, ``attach``, ``resolve``, ``evidence`` and ``show``."""
    p_new = wp_commands.add_parser(
        "new",
        help="Write a new work-package record with the next id",
        description="Write a new work-package record with the next id in the one series.",
        epilog=build_epilog(
            [
                "gz wp new --kind repair --slug astral --issue 1183 --lane lite",
                "gz wp new --kind repair --slug drydock --number 0 --lane heavy",
            ]
        ),
    )
    p_new.add_argument("--kind", required=True, choices=("work", "repair"), help="work or repair")
    p_new.add_argument("--slug", required=True, help="Lowercase words joined by hyphens")
    p_new.add_argument(
        "--outcome", default=None, help="The outcome's OUT- id or short form (work only)"
    )
    p_new.add_argument(
        "--issue", dest="issues", type=int, action="append", default=[], help="Repeatable"
    )
    p_new.add_argument("--lane", choices=("lite", "heavy"), default=None, help="Repair only")
    p_new.add_argument(
        "--number",
        type=int,
        default=None,
        help="A held drydock package's number, 0 to 15 (repair only; § 13.3)",
    )
    p_new.add_argument(
        "--module",
        dest="modules",
        action="append",
        default=[],
        help="A path in a repair package's footprint (repeatable)",
    )
    p_new.add_argument("--initial-conditions", default="NA", help="Section text, or NA")
    p_new.add_argument("--procedure", default="NA", help="Section text, or NA")
    p_new.add_argument("--test-and-inspection", default="NA", help="Section text, or NA")
    p_new.add_argument("--system-restoration", default="NA", help="Section text, or NA")
    p_new.add_argument(
        "--alteration",
        dest="alterations",
        action="append",
        default=[],
        help="ID:reconnected|replaced|retired:description (repeatable)",
    )
    add_json_flag(p_new)
    p_new.set_defaults(
        func=lambda a: _lazy("wp_new_cmd")(
            record={
                "kind": a.kind,
                "slug": a.slug,
                "outcome": a.outcome,
                "issues": a.issues,
                "lane": a.lane,
                "modules": a.modules,
                "initial_conditions": a.initial_conditions,
                "procedure": a.procedure,
                "test_and_inspection": a.test_and_inspection,
                "system_restoration": a.system_restoration,
            },
            alterations=a.alterations,
            number=a.number,
            as_json=a.as_json,
        )
    )

    p_attach = wp_commands.add_parser(
        "attach",
        help="Attach GitHub issues to a repair package",
        description="Attach GitHub issues to a repair package.",
        epilog=build_epilog(["gz wp attach RP-0016-astral --issue 1184"]),
    )
    p_attach.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_attach.add_argument(
        "--issue", dest="issues", type=int, action="append", required=True, help="Repeatable"
    )
    add_json_flag(p_attach)
    p_attach.set_defaults(
        func=lambda a: _lazy("wp_attach_cmd")(
            work_package=a.work_package, issues=a.issues, as_json=a.as_json
        )
    )

    p_resolve = wp_commands.add_parser(
        "resolve",
        help="Record an issue's close against its repair package",
        description=(
            "Record a GitHub issue's close against its repair package (ruling 10).\n"
            "The package itself closes only through Gate 5 (gz wp close)."
        ),
        epilog=build_epilog(
            ["gz wp resolve RP-0016-astral 1183 --commit abc1234 --reviewer spec-reviewer"]
        ),
    )
    p_resolve.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_resolve.add_argument("issue", type=int, help="The GitHub issue number")
    p_resolve.add_argument("--commit", required=True, help="The fix's commit SHA")
    p_resolve.add_argument("--reviewer", required=True, help="Who confirmed the fix")
    add_json_flag(p_resolve)
    p_resolve.set_defaults(
        func=lambda a: _lazy("wp_resolve_cmd")(
            work_package=a.work_package,
            issue=a.issue,
            commit=a.commit,
            reviewer=a.reviewer,
            as_json=a.as_json,
        )
    )

    p_evidence = wp_commands.add_parser(
        "evidence",
        help="Append objective quality evidence to a live work package",
        description=(
            "Append objective quality evidence (receipts, commits, paths) to a live\n"
            "work package's record. Entries are never edited, removed or repeated."
        ),
        epilog=build_epilog(['gz wp evidence RP-0016-astral --oqe "commit abc1234"']),
    )
    p_evidence.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_evidence.add_argument(
        "--oqe", dest="items", action="append", required=True, help="One entry; repeatable"
    )
    add_json_flag(p_evidence)
    p_evidence.set_defaults(
        func=lambda a: _lazy("wp_evidence_cmd")(
            work_package=a.work_package, items=a.items, as_json=a.as_json
        )
    )

    p_show = wp_commands.add_parser(
        "show",
        help="Show a work package's record, state and ledger history",
        description="Show a work package's record, its lifecycle state and its ledger history.",
        epilog=build_epilog(["gz wp show RP-0016-astral --json"]),
    )
    p_show.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    add_json_flag(p_show)
    p_show.set_defaults(
        func=lambda a: _lazy("wp_show_cmd")(work_package=a.work_package, as_json=a.as_json)
    )

    p_runs = wp_commands.add_parser(
        "runs",
        help="Report what the ledger says every run in flight has reached",
        description=(
            "Report every work package commenced and not yet closed, with the last\n"
            "row its run booked. Replayed from the ledger; no marker is read."
        ),
        epilog=build_epilog(["gz wp runs --json"]),
    )
    add_json_flag(p_runs)
    p_runs.set_defaults(func=lambda a: _lazy("wp_runs_cmd")(as_json=a.as_json))


def _register_wp_acceptance(
    wp_commands: argparse._SubParsersAction[StableArgumentParser],
) -> None:
    p_acceptance = wp_commands.add_parser(
        "acceptance",
        help="Execute proof, record independent reviews and derive readiness",
        description=(
            "Run the acceptance runtime on a commenced work package, its frozen\n"
            "REQs, or on a commenced order, its frozen REQs; a repair package's\n"
            "acceptance runs on its orders. `gz wp accept` and `gz wp order accept`\n"
            "refuse until it reads ready, and three adversarial rounds with a mapped\n"
            "finding stop for the operator."
        ),
        epilog=build_epilog(
            [
                "gz wp acceptance RP-0001-x init --author implementing-session",
                "gz wp acceptance RP-0001-x prove --spec controls.json",
                "gz wp acceptance RP-0001-x status --json",
                "gz wp acceptance RO-0001-y init --author implementing-session",
            ]
        ),
    )
    configure_acceptance_parser(p_acceptance)
    p_acceptance.set_defaults(func=acceptance_handler)


def _register_wp_lifecycle(
    wp_commands: argparse._SubParsersAction[StableArgumentParser],
) -> None:
    """Register ``gz wp initiate``, ``freeze``, ``commence`` and ``accept``."""
    p_initiate = wp_commands.add_parser(
        "initiate",
        help="Initiate a work package on the operator's words",
        description="Initiate a work package on the operator's words.",
        epilog=build_epilog(['gz wp initiate RP-0016-astral --operator-text "start it"']),
    )
    p_initiate.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_initiate.add_argument("--operator-text", required=True, help="The operator's words")
    p_initiate.add_argument("--evidence", default="operator initiation", help="Justification")
    add_json_flag(p_initiate)
    p_initiate.set_defaults(
        func=lambda a: _lazy("wp_transition_cmd")(
            fields={
                "work_package": a.work_package,
                "to_state": "initiated",
                "evidence": a.evidence,
                "operator_text": a.operator_text,
            },
            as_json=a.as_json,
        )
    )

    p_freeze = wp_commands.add_parser(
        "freeze",
        help="Freeze the baseline after the nine-criteria review",
        description=(
            "Freeze a work package's baseline after the reviewer's nine-criteria\n"
            "check. A repair package moves only initiated -> closed; its orders\n"
            "carry this state (RP-12 ruling 44)."
        ),
        epilog=build_epilog(
            ["gz wp freeze RP-0001-x --risk-note R --review-receipt V --evidence E"]
        ),
    )
    p_freeze.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_freeze.add_argument("--baseline", action="append", default=[], help="REQ-nnnn-<slug>@<rev>")
    p_freeze.add_argument("--risk-note", required=True, help="The short risk note")
    p_freeze.add_argument("--review-receipt", required=True, help="The reviewer's receipt")
    p_freeze.add_argument(
        "--approve-alteration", dest="approved", action="append", default=[], help="Alteration"
    )
    p_freeze.add_argument("--evidence", required=True, help="What justifies the freeze")
    add_json_flag(p_freeze)
    p_freeze.set_defaults(
        func=lambda a: _lazy("wp_transition_cmd")(
            fields={
                "work_package": a.work_package,
                "to_state": "frozen",
                "evidence": a.evidence,
                "risk_note": a.risk_note,
                "review_receipt": a.review_receipt,
                "approved_alterations": a.approved,
            },
            baseline=a.baseline,
            as_json=a.as_json,
        )
    )

    p_commence = wp_commands.add_parser(
        "commence",
        help="Record that work has commenced on a frozen package",
        description=(
            "Record that work has commenced on a frozen work package.\n"
            "A repair package moves only initiated -> closed; its orders carry this\n"
            "state (RP-12 ruling 44)."
        ),
        epilog=build_epilog(["gz wp commence RP-0016-astral --evidence tags-hung"]),
    )
    p_commence.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_commence.add_argument("--evidence", required=True, help="What justifies the move")
    add_json_flag(p_commence)
    p_commence.set_defaults(
        func=lambda a: _lazy("wp_transition_cmd")(
            fields={
                "work_package": a.work_package,
                "to_state": "commenced",
                "evidence": a.evidence,
            },
            as_json=a.as_json,
        )
    )

    p_accept = wp_commands.add_parser(
        "accept",
        help="Record a work package's own final inspection (C10)",
        description=(
            "Record a commenced work package's own final inspection (C10): the\n"
            "accept itself, not a repair order's QAI point <order-id>/final.\n"
            "A repair package moves only initiated -> closed; its orders carry this\n"
            "state (RP-12 ruling 44)."
        ),
        epilog=build_epilog(["gz wp accept RP-0016-astral --evidence final-inspection"]),
    )
    p_accept.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_accept.add_argument("--evidence", required=True, help="What justifies the move")
    add_json_flag(p_accept)
    p_accept.set_defaults(
        func=lambda a: _lazy("wp_transition_cmd")(
            fields={"work_package": a.work_package, "to_state": "accepted", "evidence": a.evidence},
            as_json=a.as_json,
        )
    )


def _register_wp_close_change(
    wp_commands: argparse._SubParsersAction[StableArgumentParser],
) -> None:
    """Register ``gz wp close`` and ``change``."""
    p_close = wp_commands.add_parser(
        "close",
        help="Close an accepted or repair package through Gate 5",
        description=(
            "Close an accepted work package through Gate 5 with its --decision, or\n"
            "an initiated repair package once every order is closed, with no decision\n"
            "of its own, on the operator's words in --operator-text; a subagent's call\n"
            "is refused (RP-12 rulings 44, 62, 76, 77 and 225)."
        ),
        epilog=build_epilog(
            [
                (
                    "gz wp close RP-0001-x --decision proceed --attestor g0 "
                    "--residual-risk R --evidence E"
                ),
                (
                    'gz wp close RP-0002-repair --attestor g0 --operator-text "close it" '
                    "--residual-risk R --evidence E"
                ),
            ]
        ),
    )
    p_close.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_close.add_argument(
        "--decision",
        choices=("proceed", "redirect", "pause", "terminate"),
        help="The Gate 5 decision, for a work package; a repair package's is its orders'",
    )
    # Human-act verb (GHI #1036): Gate 5 is the operator's own act, so never defaulted.
    p_close.add_argument("--attestor", required=True, help="Gate 5 attestor, never defaulted")
    p_close.add_argument(
        "--operator-text",
        default=None,
        help="The operator's words, verbatim; a repair package's close alone (ruling 225)",
    )
    p_close.add_argument("--residual-risk", required=True, help="The residual risk")
    p_close.add_argument(
        "--account", dest="accounted", action="append", default=[], help="Alteration accounted"
    )
    p_close.add_argument(
        "--open-departure", dest="open_departures", action="append", default=[], help="DFS id"
    )
    p_close.add_argument("--evidence", required=True, help="What justifies the close")
    add_json_flag(p_close)
    p_close.set_defaults(
        func=lambda a: _lazy("wp_transition_cmd")(
            fields={
                "work_package": a.work_package,
                "to_state": "closed",
                "evidence": a.evidence,
                "attestor": a.attestor,
                **({"decision": a.decision} if a.decision is not None else {}),
                **({"operator_text": a.operator_text} if a.operator_text is not None else {}),
                "residual_risk": a.residual_risk,
                "configuration_changes": a.accounted,
                "open_departures": a.open_departures,
            },
            called_by_subagent=bool(getattr(a, "called_by_subagent", False)),
            as_json=a.as_json,
        )
    )

    p_change = wp_commands.add_parser(
        "change",
        help="Record one change on the ladder, or an alteration or departure",
        description=(
            "Record one change on the change ladder, or an alteration or departure. The\n"
            "rung decides who approves: pen and ink is the coordinator's, marked with the\n"
            "open MX session; every other rung is the operator's, on --attestor and their\n"
            "words in --operator-text. A subagent's call is refused (RP-12 221, 226)."
        ),
        epilog=build_epilog(
            [
                'gz wp change RP-0001-x --rung pen_and_ink --change C --superseded "S"',
                (
                    'gz wp change RP-0001-x --rung attachment --attestor g0 --operator-text "add" '
                    "--change C"
                ),
            ]
        ),
    )
    p_change.add_argument("work_package", help="The work package's id, RP-/WP-nnnn-<slug>")
    p_change.add_argument(
        "--rung", required=True, choices=_RUNGS, metavar="RUNG", help=", ".join(_RUNGS)
    )
    p_change.add_argument(
        "--operator-text", default=None, help="The operator's words, verbatim (ruling 225)"
    )
    # Human-act verb (GHI #1036): the operator's rungs are their own act, so never defaulted.
    p_change.add_argument("--attestor", default=None, help="The operator, never defaulted")
    p_change.add_argument("--change", required=True, help="The change made")
    p_change.add_argument("--superseded", default=None, help="The superseded content, kept")
    p_change.add_argument("--work-stopped", action="store_true", help="Change order: work stops")
    p_change.add_argument("--supplement", default=None, help="The supplement's package id")
    p_change.add_argument("--item", default=None, help="Alteration or departure id")
    p_change.add_argument(
        "--stop",
        default=None,
        help="The booking of the stop a change order or departure answers (ruling 232)",
    )
    p_change.add_argument(
        "--configuration-change",
        choices=("reconnected", "replaced", "retired"),
        default=None,
        help="A new alteration's configuration change",
    )
    p_change.add_argument(
        "--form", choices=("deviation", "waiver"), default=None, help="A departure's form"
    )
    p_change.add_argument(
        "--duration",
        choices=("temporary", "permanent"),
        default=None,
        help="A departure's duration",
    )
    p_change.add_argument("--clear-by", default=None, help="A temporary departure's condition")
    p_change.add_argument("--req", default=None, help="The REQ a departure departs on")
    p_change.add_argument(
        "--module",
        dest="modules",
        action="append",
        default=[],
        help="A path a change order adds to the footprint (repeatable)",
    )
    p_change.add_argument(
        "--drop-module",
        dest="dropped",
        action="append",
        default=[],
        help="A path a change order drops before the freeze (repeatable)",
    )
    add_json_flag(p_change)
    p_change.set_defaults(
        func=lambda a: _lazy("wp_change_cmd")(
            fields={
                "work_package": a.work_package,
                "rung": a.rung,
                "attestor": a.attestor,
                "operator_text": a.operator_text,
                "change": a.change,
                "superseded": a.superseded,
                "work_stopped": a.work_stopped,
                "supplement": a.supplement,
                "item": a.item,
                "stop": a.stop,
            },
            item_fields={
                "configuration_change": a.configuration_change,
                "form": a.form,
                "duration": a.duration,
                "clear_by": a.clear_by,
                "req": a.req,
            },
            modules=a.modules,
            dropped=a.dropped,
            called_by_subagent=bool(getattr(a, "called_by_subagent", False)),
            as_json=a.as_json,
        )
    )
