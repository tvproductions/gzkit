"""``gz catalog`` subparser registrations (RP-11 ruling 1).

``gz catalog`` is the catalog's verb group: the capability records now, and the entry verb
and RO-5's verbs after entry as they land (RP-11 ruling 1,
`docs/governance/harbor-ro11-intake.md`). The handler resolves through ``_lazy`` so
``gz --help`` imports none of it. The leaf is written out literally,
``p_x = catalog_commands.add_parser(...)`` then
``p_x.set_defaults(func=lambda a: _lazy(...)(...))``, because the doc-coverage scanner
discovers commands from that shape.
"""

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


def register_catalog_parsers(commands: argparse._SubParsersAction[StableArgumentParser]) -> None:
    """Register ``gz catalog`` and its ``capability`` subcommand."""
    p_catalog = commands.add_parser(
        "catalog",
        help="The requirements catalog: its capability records",
        description=(
            "Commands over the requirements catalog in data/catalog/ (RP-11 ruling 1).\n"
            "A capability is written on the operator's word (ruling 7)."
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
