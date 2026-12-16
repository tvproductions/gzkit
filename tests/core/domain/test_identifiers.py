"""The identifier module holds the requirements model § 13.2's one rule for every record id.

Each assertion is read from `docs/governance/ieee/requirements-model.md` § 13.2 (W17, W29, W30,
W34, W78, W82, W88): the form `PREFIX-<n>-<slug>`, the number zero-padded to a minimum width (four,
six for `TASK`) that grows and never wraps, a slug that starts with a letter, the short form
`PREFIX-<n>`, numeric ordering, one class per kind, the table of kinds derived from the classes;
`GZ` keyed by its version, the ADR's edition reference, and the dispatch id a nonce.
"""

import re
import unittest

from gzkit.core.domain.identifiers import (
    KINDS,
    AdrEdition,
    AdrRecordId,
    DispatchId,
    GzRecordId,
    IdentifierKind,
    OutRecordId,
    ReqRecordId,
    RpRecordId,
    TagRecordId,
    TaskRecordId,
    kind_table,
    legacy_order_key,
    package_aliases,
    package_short,
)
from gzkit.kernel import ValidationErrors


class TestRecordIdForm(unittest.TestCase):
    """`PREFIX-<n>-<slug>`: the number is the key, padded to the kind's minimum width."""

    def test_a_record_id_renders_its_padded_number_and_slug(self) -> None:
        # given a catalog requirement numbered 7
        req = ReqRecordId.create(number=7, slug="id-seam")
        # when it renders
        assert isinstance(req, ReqRecordId)
        # then the number is padded to four digits and the short form drops the slug
        self.assertEqual(req.text, "REQ-0007-id-seam")
        self.assertEqual(req.short, "REQ-0007")

    def test_a_task_pads_to_six_digits(self) -> None:
        # given a task numbered 42
        task = TaskRecordId.create(number=42, slug="module")
        # when it renders
        assert isinstance(task, TaskRecordId)
        # then its minimum width is six
        self.assertEqual(task.text, "TASK-000042-module")

    def test_the_number_grows_past_the_minimum_and_never_wraps(self) -> None:
        # given a requirement past 9999
        req = ReqRecordId.create(number=12345, slug="big")
        # when it renders
        assert isinstance(req, ReqRecordId)
        # then the number keeps every digit
        self.assertEqual(req.text, "REQ-12345-big")

    def test_a_slug_must_start_with_a_letter(self) -> None:
        # given a slug that opens with a digit (W17)
        # when the id is created
        result = ReqRecordId.create(number=1, slug="9lives")
        # then it is refused as a value, never raised
        self.assertIsInstance(result, ValidationErrors)


class TestParsing(unittest.TestCase):
    """An id parses from its text only in its canonical form."""

    def test_the_full_form_parses_back_to_its_number_and_slug(self) -> None:
        # given a repair package's id
        # when it is parsed
        rp = RpRecordId.parse("RP-0002-identity-seam")
        # then the number and slug are recovered
        assert isinstance(rp, RpRecordId)
        self.assertEqual((rp.number, rp.slug), (2, "identity-seam"))

    def test_a_bare_old_name_never_matches_a_padded_id(self) -> None:
        # given the old bare name RP-2 (W30: a padded id never matches an old bare name)
        # when it is parsed as a record id or a short form
        # then both refuse it
        self.assertIsInstance(RpRecordId.parse("RP-2-identity-seam"), ValidationErrors)
        self.assertIsInstance(RpRecordId.parse_short("RP-2"), ValidationErrors)

    def test_over_padding_is_not_canonical(self) -> None:
        # given a number padded past the width it needs
        # when it is parsed
        result = ReqRecordId.parse("REQ-00007-x")
        # then it is refused: one number has one spelling
        self.assertIsInstance(result, ValidationErrors)

    def test_the_short_form_resolves_to_its_number(self) -> None:
        # given the short form of a task
        # when it is parsed
        number = TaskRecordId.parse_short("TASK-000042")
        # then the key is its number
        self.assertEqual(number, 42)

    def test_another_kinds_prefix_is_refused(self) -> None:
        # given a return-to-service package's id read as a repair package's
        # when it is parsed
        # then the prefix decides the kind
        self.assertIsInstance(RpRecordId.parse("RTS-0001-harbor-pilotage"), ValidationErrors)


class TestOrdering(unittest.TestCase):
    """Ids order by number, never lexicographically."""

    def test_ids_sort_by_number(self) -> None:
        # given ids whose text sorts differently from their numbers
        ids = [
            ReqRecordId.create(number=n, slug=s) for n, s in ((10000, "a"), (9, "z"), (100, "m"))
        ]
        # when they are sorted
        ordered = sorted(i for i in ids if isinstance(i, ReqRecordId))
        # then the numbers ascend
        self.assertEqual([i.number for i in ordered], [9, 100, 10000])


class TestTheSpecialKinds(unittest.TestCase):
    """GZ is keyed by its version, the ADR has editions, and the dispatch id is a nonce."""

    def test_a_release_package_is_keyed_by_its_version(self) -> None:
        # given the 1.0 Release Package
        gz = GzRecordId.parse("GZ-1.0.0-civil-rule")
        # when it is read
        assert isinstance(gz, GzRecordId)
        # then its short form is the version and it orders by version, not text
        self.assertEqual(gz.short, "GZ-1.0.0")
        later = GzRecordId.parse("GZ-1.10.0-later")
        assert isinstance(later, GzRecordId)
        self.assertLess(gz, later)
        earlier = GzRecordId.parse("GZ-1.9.0-x")
        assert isinstance(earlier, GzRecordId)
        self.assertLess(earlier, later)

    def test_an_adr_edition_names_its_decision_and_file(self) -> None:
        # given the second edition of decision 1
        edition = AdrEdition.parse("ADR-0001-002")
        # when it is read
        assert isinstance(edition, AdrEdition)
        # then it names its decision and the edition file
        self.assertEqual(edition.decision_short, "ADR-0001")
        self.assertEqual(edition.file_name("identity-seam"), "ADR-0001-002-identity-seam.md")

    def test_an_edition_never_parses_as_a_decision_id(self) -> None:
        # given an edition reference, digits where a slug would start (W17's leading letter)
        # when it is parsed as the decision's own id
        # then it is refused, so the two shapes never collide
        self.assertIsInstance(AdrRecordId.parse("ADR-0001-002"), ValidationErrors)
        self.assertIsInstance(AdrRecordId.parse("ADR-0001-identity-seam"), AdrRecordId)

    def test_a_legacy_semver_adr_is_not_a_record_id(self) -> None:
        # given a legacy ADR id, frozen for past work (§ 13.3)
        # when it is parsed as a record id
        # then it is refused
        self.assertIsInstance(AdrRecordId.parse("ADR-0.0.74-mx-mode"), ValidationErrors)

    def test_the_dispatch_id_is_a_sixteen_hex_nonce(self) -> None:
        # given a runtime-minted dispatch id and a sequential look-alike (W88)
        # when each is parsed
        # then only the nonce form is admitted
        self.assertIsInstance(DispatchId.parse("D-0123456789abcdef"), DispatchId)
        self.assertIsInstance(DispatchId.parse("D-0001-dispatch"), ValidationErrors)


class TestTheGrammarBody(unittest.TestCase):
    """Each kind's grammar is the module's, admitting the canonical full form alone (W34)."""

    def test_a_kinds_body_admits_only_its_canonical_full_form(self) -> None:
        # given the tag kind's grammar, written for embedding in a reader's pattern
        body = TagRecordId.body()
        # when ids of each spelling are matched against it

        def admitted(text: str) -> bool:
            return re.fullmatch(body, text) is not None

        # then only the padded number and a letter-led slug are admitted
        self.assertTrue(admitted("TAG-0001-stamp-hook"))
        self.assertTrue(admitted("TAG-12345-stamp-hook"))
        self.assertFalse(admitted("TAG-01-stamp-hook"))
        self.assertFalse(admitted("TAG-00001-stamp-hook"))
        self.assertFalse(admitted("TAG-0001-9lives"))
        self.assertFalse(admitted("ENT-0001-stamp-hook"))

    def test_the_task_body_holds_six_digits(self) -> None:
        # given the task kind's grammar
        body = TaskRecordId.body()
        # when a four-digit and a six-digit task are matched
        # then the six-digit minimum holds
        self.assertIsNone(re.fullmatch(body, "TASK-0042-module"))
        self.assertIsNotNone(re.fullmatch(body, "TASK-000042-module"))

    def test_the_dispatch_body_is_the_nonce(self) -> None:
        # given the dispatch id's grammar
        body = DispatchId.body()
        # when a nonce and a sequential look-alike are matched
        # then only the nonce is admitted
        self.assertIsNotNone(re.fullmatch(body, "D-0123456789abcdef"))
        self.assertIsNone(re.fullmatch(body, "D-0001-dispatch"))


class TestTheTableOfKinds(unittest.TestCase):
    """The table of kinds is derived from the classes, one class per kind (W34)."""

    def test_every_kind_has_exactly_one_class(self) -> None:
        # given the module's classes
        # when their kinds are read
        kinds = [cls.KIND for cls in KINDS]
        # then each kind of the closed set appears once
        self.assertEqual(sorted(kinds), sorted(IdentifierKind))

    def test_the_table_carries_each_kinds_forms_and_widths(self) -> None:
        # given the derived table
        # when its rows are read by kind
        rows = {row.kind: row for row in kind_table()}
        # then the forms and minimum widths are each class's own
        self.assertEqual(rows[IdentifierKind.TASK].forms, ("TASK-nnnnnn-<slug>",))
        self.assertEqual(rows[IdentifierKind.TASK].widths, (6,))
        self.assertEqual(rows[IdentifierKind.ADR].widths, (4, 3))
        self.assertEqual(rows[IdentifierKind.D].widths, ())

    def test_an_outcome_has_its_own_record_id(self) -> None:
        # given the requirements model § 13.6's stable outcome id, `OUT-nnnn-<slug>` (2026-12-16)
        rows = {row.kind: row for row in kind_table()}
        # when an outcome numbered 3 renders
        outcome = OutRecordId.create(number=3, slug="landed-close")
        assert isinstance(outcome, OutRecordId)
        # then it is padded to four digits, its short form drops the slug, and its row is its own
        self.assertEqual(outcome.text, "OUT-0003-landed-close")
        self.assertEqual(outcome.short, "OUT-0003")
        self.assertEqual(rows[IdentifierKind.OUT].forms, ("OUT-nnnn-<slug>",))
        self.assertEqual(rows[IdentifierKind.OUT].widths, (4,))


class TestOldNamesResolve(unittest.TestCase):
    """An old name resolves to its record as an alias, its number kept (§ 13.3; W17, W29, W30)."""

    def test_every_name_of_the_astral_package_keys_rp_0009(self) -> None:
        # given each name § 13.3 gives the package that was WP-01-astral-toolchain
        names = (
            "RP-9", "RO-9", "RP-0009", "RP-0009-astral-toolchain",
            "WP-01", "WP-0001", "WP-01-astral-toolchain",
        )  # fmt: skip
        # when each is read as a package name
        keys = {name: package_short(name) for name in names}
        # then every one keys the repair package numbered 9
        self.assertEqual(set(keys.values()), {"RP-0009"}, keys)

    def test_a_drydock_name_keeps_its_number(self) -> None:
        # given the drydock's packages by their old names, RP-0 to RP-15 and their RO- aliases
        # when they are read
        # then each keys the repair package of the same number
        self.assertEqual(package_short("RP-2"), "RP-0002")
        self.assertEqual(package_short("RO-0"), "RP-0000")
        self.assertEqual(package_short("RO-15"), "RP-0015")

    def test_a_name_past_the_drydocks_packages_keys_nothing(self) -> None:
        # given bare names no drydock package ever held
        # when they are read
        # then neither keys a package, so no new number is reached by an old spelling
        self.assertIsNone(package_short("RP-16"))
        self.assertIsNone(package_short("RO-16"))

    def test_a_padded_ro_is_an_orders_short_form_never_a_package(self) -> None:
        # given a padded RO- short form, a repair order's (W30)
        # when it is read as a package name
        # then it keys no package
        self.assertIsNone(package_short("RO-0009"))

    def test_a_current_id_keys_itself(self) -> None:
        # given a work package and a repair package minted in § 13.2's forms
        # when each is read by its id or short form
        # then each keys its own kind and number
        self.assertEqual(package_short("WP-0002-resume"), "WP-0002")
        self.assertEqual(package_short("WP-0002"), "WP-0002")
        self.assertEqual(package_short("RP-0016-astral"), "RP-0016")

    def test_a_package_lists_the_old_names_that_reach_it(self) -> None:
        # given the drydock package 9, a drydock package 2 and a package minted after them
        # when their old names are asked for
        # then 9 has its drydock names and the retired WP- names, 2 its drydock names, 16 none
        self.assertEqual(package_aliases("RP-0009"), ("RP-9", "RO-9", "WP-01", "WP-0001"))
        self.assertEqual(package_aliases("RP-0002"), ("RP-2", "RO-2"))
        self.assertEqual(package_aliases("RP-0016"), ())
        self.assertEqual(package_aliases("WP-0002"), ())

    def test_every_listed_old_name_resolves_back(self) -> None:
        # given every drydock package's listed old names
        for number in range(16):
            short = f"RP-{number:04d}"
            # when each is read as a package name
            # then it keys the package that lists it
            for name in package_aliases(short):
                self.assertEqual(package_short(name), short, name)

    def test_a_legacy_order_id_reads_to_its_number_and_slug(self) -> None:
        # given an order id of the retired one series, ORD-<NN>-<slug>, and its short form
        # when each is read
        # then its number and slug carry over, for the WO- or RO- id its package's kind gives
        self.assertEqual(legacy_order_key("ORD-03-fix-the-seam"), (3, "fix-the-seam"))
        self.assertEqual(legacy_order_key("ORD-03"), (3, None))
        self.assertIsNone(legacy_order_key("ORD-3"))
        self.assertIsNone(legacy_order_key("RO-0003"))


if __name__ == "__main__":
    unittest.main()
