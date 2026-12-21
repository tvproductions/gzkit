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


def register_catalog_parsers(commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register ``gz catalog`` and its subcommands."""
    p_catalog = commands.add_parser(
        "catalog",
        help="The requirements catalog: capabilities, admission and approval",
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
