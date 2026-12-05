"""The handoff-documents audit's PASS line names what it did not hold to the full check.

A green that hides what it did not check is the GHI #692 facade one level up, so the
PASS line counts the grandfathered legacy entries and the hollow entries tolerated by
the shrink-only section grandfather, each in the right number.
"""

import unittest

from gzkit.quality import _handoff_audit_summary


class TheAuditSummary(unittest.TestCase):
    """GHI #692: the PASS line states the waived sets, singular and plural."""

    # output-contract: the PASS line is the operator's reading of what was not checked.
    def test_nothing_waived_is_a_bare_pass(self) -> None:
        self.assertEqual(
            _handoff_audit_summary(0, 0), "All post-cutover handoff register entries valid."
        )

    # output-contract: one entry of each waived set reads in the singular.
    def test_one_of_each_reads_singular(self) -> None:
        summary = _handoff_audit_summary(1, 1)
        self.assertIn("(1 pre-cutover legacy entry grandfathered.)", summary)
        self.assertIn("(1 hollow entry tolerated per", summary)

    # output-contract: several of each read in the plural.
    def test_several_of_each_read_plural(self) -> None:
        summary = _handoff_audit_summary(12, 4)
        self.assertIn("(12 pre-cutover legacy entries grandfathered.)", summary)
        self.assertIn("(4 hollow entries tolerated per", summary)

    # output-contract: the PASS line counts the hangar handoffs replayed (RP-12 ruling 19).
    def test_the_replay_count_is_stated(self) -> None:
        self.assertIn("(1 hangar handoff replayed", _handoff_audit_summary(0, 0, 1))
        self.assertIn("(235 hangar handoffs replayed", _handoff_audit_summary(0, 0, 235))
        self.assertNotIn("replayed", _handoff_audit_summary(0, 0, 0))


if __name__ == "__main__":
    unittest.main()
