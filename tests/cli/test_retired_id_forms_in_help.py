"""No help text offers a retired id form (RP-0002's old-names line; RP-0005's U3 row merged).

The requirements model § 13.3 (`docs/governance/ieee/requirements-model.md`) keeps the drydock's
`RP-n` and `RO-n`, `WP-01` and `ORD-<NN>-<slug>` only as old names that resolve to their record;
no record is minted in them. An operator copies the form a flag's help names or an example passes,
so a help string offering one of them as input steers new work onto a retired form. The guard
reads every parser in the `gz` tree. A citation of a drydock package in prose ("RP-12 ruling 44")
offers no input; its rewrite rides the minting (§ 13.3, *No sub-id remains*).
"""

import argparse
import re
import unittest
from typing import TYPE_CHECKING

from gzkit.cli.main import _get_parser

if TYPE_CHECKING:
    from collections.abc import Iterator

#: A retired form written as a template for the operator to fill: `RO-<n>`, `WP-<NN>`, `ORD-<NN>`.
_RETIRED_TEMPLATE = re.compile(r"\b(?:RP|RO|WP|ORD)-<[^>]+>")
#: A line of an example: a `gz` command or a `--flag` continuation of one.
_EXAMPLE_LINE = re.compile(r"^\s*(?:\$\s+)?(?:uv run\s+)?(?:gz\s|--[a-z])")
#: An old name passed as a value: a bare `RP-n` or `RO-n`, `WP-<NN>` or an `ORD-` id.
_OLD_NAME = re.compile(r"(?<![\w-])(?:(?:RP|RO)-\d{1,3}|WP-\d{2}|ORD-\d+)(?![\d])")


def _parsers(parser: argparse.ArgumentParser) -> Iterator[tuple[str, argparse.ArgumentParser]]:
    """Yield every parser in the tree with its program name."""
    yield parser.prog, parser
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            for child in action.choices.values():
                yield from _parsers(child)


def _help_texts() -> Iterator[tuple[str, str]]:
    """Every epilog, description and option help string the CLI prints."""
    for prog, parser in _parsers(_get_parser()):
        for text in (parser.epilog, parser.description):
            if text not in {None, ""}:
                yield prog, str(text)
        for action in parser._actions:
            if action.help not in {None, ""}:
                yield prog, str(action.help)


def _offered(text: str) -> list[str]:
    """The retired forms a help string offers as input: templates, and old names in examples."""
    offers = _RETIRED_TEMPLATE.findall(text)
    for line in text.splitlines():
        if _EXAMPLE_LINE.match(line):
            offers.extend(_OLD_NAME.findall(line))
    return offers


class TestNoHelpOffersARetiredForm(unittest.TestCase):
    def test_the_detector_sees_each_retired_shape(self) -> None:
        self.assertEqual(_offered("RO-<n>"), ["RO-<n>"])
        self.assertEqual(_offered("gz wp show RO-9"), ["RO-9"])
        self.assertEqual(_offered("gz wp order show ORD-03-seam"), ["ORD-03"])
        self.assertEqual(_offered("gz wp show WP-01-astral-toolchain"), ["WP-01"])

    def test_the_detector_passes_current_forms_and_citations(self) -> None:
        self.assertEqual(_offered("gz wp show RP-0016-astral"), [])
        self.assertEqual(_offered("The order's id, RO-/WO-nnnn-<slug>"), [])
        self.assertEqual(_offered("Refused by a subagent (RP-12 ruling 44)."), [])

    def test_no_parser_offers_one(self) -> None:
        offers = [(prog, form) for prog, text in _help_texts() for form in _offered(text)]
        self.assertEqual(offers, [])


if __name__ == "__main__":
    unittest.main()
