"""``gz wp req`` subparser registrations (RP-12 O2 task 2).

The verb the operator ruled on 2026-11-05 (RP-12 ruling 48, *"a"*). The leaf is
written out literally, ``p_x = req_commands.add_parser(...)`` then
``p_x.set_defaults(func=lambda a: _lazy(...)(...))``, and the group hangs from a
parameter named ``wp_commands``, the name ``register_wp_parsers`` binds to the
``gz wp`` subparsers, because the doc-coverage scanner discovers commands from
that shape.
"""

from typing import TYPE_CHECKING

from gzkit.cli.helpers import add_json_flag, build_epilog
from gzkit.cli.parser_handler_manifest import _lazy

if TYPE_CHECKING:
    import argparse

    from gzkit.cli.parser import StableArgumentParser

_EXAMPLE = (
    "gz wp req new RP-0001-stamp --slug import --statement 'The hook imports a public name.' "
    "--criterion 'the hook is generated|it imports a public name|the import ratchet test' "
    "--kind BEHAVIOR --problem-report 1301"
)

_RESUME_EXAMPLE = "gz wp req new RP-0001-stamp --resume REQ-0005-import"
_RECORD_START_EXAMPLE = "gz wp req record-start REQ-0005-import --commit 1632337c0"
_ACCEPT_START_EXAMPLE = (
    'gz wp req accept-start REQ-0005-import --attestor g0 --operator-text "<their words>"'
)


def _register_wp_req(wp_commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register ``gz wp req`` and its subcommands."""
    p_req = wp_commands.add_parser(
        "req",
        help="Repair requirements, held on their repair package",
        description=(
            "Commands over the repair requirements in data/catalog/reqs.json,\n"
            "each held on its repair package (RP-12 rulings 45 and 48), its start on the\n"
            "ledger (REQ-0024)."
        ),
        epilog=build_epilog([_EXAMPLE]),
    )
    req_commands = p_req.add_subparsers(dest="req_command")
    req_commands.required = True

    p_req_new = req_commands.add_parser(
        "new",
        help="Write a repair REQ with the next id, held on its repair package",
        description=(
            "Write one repair REQ with the next REQ-nnnn-<slug>, held on a repair package\n"
            "that is initiated and not closed, answering an issue it carries. Its start is\n"
            "booked before the store is written; --resume finishes a booked one.\n"
            "Exit 1 for a missing package or flag; exit 3 when a rule refuses it."
        ),
        epilog=build_epilog(
            [
                _EXAMPLE,
                (
                    "gz wp req new RP-0001-stamp --slug import ... --supersedes REQ-0005-import "
                    "--aligns-to REQ-0004-resume"
                ),
                _RESUME_EXAMPLE,
            ]
        ),
    )
    p_req_new.add_argument("work_package", help="The repair package's id, RP-/WP-nnnn-<slug>")
    p_req_new.add_argument("--slug", help="The id's last part: lowercase words joined by hyphens")
    p_req_new.add_argument("--statement", help="Effect and rationale")
    p_req_new.add_argument(
        "--criterion",
        dest="criteria",
        action="append",
        default=[],
        help="STATE|OUTCOME|EVIDENCE (repeatable, at least one)",
    )
    p_req_new.add_argument(
        "--kind",
        choices=("BEHAVIOR", "SUPPORT", "STRUCTURAL-FENCE"),
        help="Which proof channel binds it",
    )
    p_req_new.add_argument(
        "--problem-report",
        type=int,
        help="The issue it answers, one the package carries",
    )
    p_req_new.add_argument("--aligns-to", default=None, help="A catalog REQ of design it aligns to")
    p_req_new.add_argument("--supersedes", default=None, help="The REQ it supersedes")
    p_req_new.add_argument("--resume", help="Finish the booked write of this REQ id")
    add_json_flag(p_req_new)
    p_req_new.set_defaults(
        func=lambda a: _lazy("wp_req_new_cmd")(
            work_package=a.work_package,
            resume=a.resume,
            slug=a.slug,
            record={
                "statement": a.statement,
                "kind": a.kind,
                "problem_report": a.problem_report,
                "aligns_to": a.aligns_to,
                "supersedes": a.supersedes,
            },
            criteria=a.criteria,
            as_json=a.as_json,
        )
    )

    p_req_start = req_commands.add_parser(
        "record-start",
        help="Book an existing repair REQ's start from the commit that holds it",
        description=(
            "Book the start of a repair REQ written before starts were booked (REQ-0024). The\n"
            "record is read from the commit, never from the store, and must be the REQ's\n"
            "earliest committed form.\n"
            "Exit 1 for an unknown REQ; exit 3 when the commit or the ledger refuses it."
        ),
        epilog=build_epilog([_RECORD_START_EXAMPLE, f"{_RECORD_START_EXAMPLE} --unverified"]),
    )
    p_req_start.add_argument("req", help="The repair REQ's id or short form")
    p_req_start.add_argument(
        "--commit", required=True, help="A commit holding the REQ's earliest form"
    )
    p_req_start.add_argument(
        "--unverified", action="store_true", help="Mark a start its history cannot prove"
    )
    add_json_flag(p_req_start)
    p_req_start.set_defaults(
        func=lambda a: _lazy("wp_req_record_start_cmd")(
            req=a.req, commit=a.commit, unverified=a.unverified, as_json=a.as_json
        )
    )

    p_req_accept = req_commands.add_parser(
        "accept-start",
        help="Clear the unverified mark on a REQ's start, on the operator's words",
        description=(
            "Accept a start marked unverified: the operator's act, booked with their words. It\n"
            "clears the mark and changes no content (REQ-0024).\n"
            "Exit 1 for an unknown REQ; exit 3 when a mark is missing or there is none to clear."
        ),
        epilog=build_epilog([_ACCEPT_START_EXAMPLE]),
    )
    p_req_accept.add_argument("req", help="The repair REQ's id or short form")
    p_req_accept.add_argument("--attestor", help="The human accepting it (never an agent)")
    p_req_accept.add_argument("--operator-text", help="The operator's words, verbatim")
    add_json_flag(p_req_accept)
    p_req_accept.set_defaults(
        func=lambda a: _lazy("wp_req_accept_start_cmd")(
            req=a.req,
            attestor=a.attestor,
            operator_text=a.operator_text,
            called_by_subagent=bool(getattr(a, "called_by_subagent", False)),
            as_json=a.as_json,
        )
    )
