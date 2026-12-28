"""Unit tests for scripts/session_orientation.py (GHI #326, SPEC-uplift CAP-13).

The orientation script aggregates session-boot sections into a markdown
digest used by SessionStart hooks. These tests pin the operator-facing
contract:

- All canonical sections appear in the rendered output, in canonical order.
- Freshness classification honors the gz-session-handoff Fresh / Slightly-Stale
  / Stale / Very-Stale buckets.
- Empty state degrades gracefully — every section emits a "no data" line
  rather than disappearing or crashing the hook.
- Output is deterministic for a given (state, now) pair.
- Git-remote-state surfacing (GHI #338) names ahead/behind counts and emits
  a binding nudge when the local clone is behind origin.
"""

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, override
from unittest import mock

from gzkit.guard_canary import load_canaries
from gzkit.traceability import covers
from tests.commands.common import _isolated_git_env, argv_by_tool_name

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "session_orientation.py"


def _load_orientation_module():
    spec = importlib.util.spec_from_file_location("session_orientation", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None, f"cannot load {SCRIPT_PATH}"
    module = importlib.util.module_from_spec(spec)
    sys.modules["session_orientation"] = module
    spec.loader.exec_module(module)
    return module


SECTION_HEADINGS = (
    "## Active campaign — Magna Carta",
    "## Git remote state",
    "## Most-recent handoff",
    "## Open session-handoff GHIs",
    "## Active OBPI claims",
    "## Active ADR pipeline state",
    "## Skill-awareness re-injection",
)


class TestFreshnessClassification(unittest.TestCase):
    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 25, 12, 0, 0, tzinfo=UTC)

    def test_fresh_under_24h(self):
        ts = self.now - timedelta(hours=23)
        self.assertEqual(self.mod.classify_freshness(self.now, ts), "Fresh")

    def test_slightly_stale_24_to_72h(self):
        ts = self.now - timedelta(hours=48)
        self.assertEqual(self.mod.classify_freshness(self.now, ts), "Slightly-Stale")

    def test_stale_72h_to_7d(self):
        ts = self.now - timedelta(days=4)
        self.assertEqual(self.mod.classify_freshness(self.now, ts), "Stale")

    def test_very_stale_over_7d(self):
        ts = self.now - timedelta(days=10)
        self.assertEqual(self.mod.classify_freshness(self.now, ts), "Very-Stale")


class TestRenderEmitsAllSections(unittest.TestCase):
    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 25, 12, 0, 0, tzinfo=UTC)

    def test_all_canonical_sections_present_with_empty_state(self):
        empty_state = {
            "remote_state": None,
            "handoff": None,
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }
        rendered = self.mod.render(empty_state, self.now)
        for heading in SECTION_HEADINGS:
            self.assertIn(heading, rendered, f"missing section: {heading}")

    def test_skill_awareness_points_skill_selection_at_gz_how(self):
        """Every session starts told where to go when no skill clearly fits (GHI #1106).

        The agent chooses skills on its own; the flow guide only helps if the
        agent is steered to it at the moment of choosing, and session start is
        the one surface every session receives.
        """
        rendered = self.mod.render({}, self.now)
        section = rendered.split("## Skill-awareness re-injection", 1)[1]
        self.assertIn("`gz-how`", section)

    def test_session_start_names_the_drydock_page_while_it_stands(self):
        """The normal contract is not named while the drydock's page replaces it."""
        for page, named, absent in (
            (True, "AGENTS.override.md", "AGENTS.md § Behavior Rules"),
            (False, "AGENTS.md § Behavior Rules", "AGENTS.override.md"),
        ):
            with self.subTest(page=page):
                rendered = self.mod.render({"drydock_page": page}, self.now)
                self.assertIn(named, rendered)
                self.assertNotIn(absent, rendered)

    def test_sections_appear_in_canonical_order(self):
        empty_state = {
            "remote_state": None,
            "handoff": None,
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }
        rendered = self.mod.render(empty_state, self.now)
        positions = [rendered.find(h) for h in SECTION_HEADINGS]
        self.assertEqual(
            positions,
            sorted(positions),
            "section headings must appear in canonical order",
        )

    def test_handoff_block_includes_freshness_and_resume_action(self):
        state = {
            "remote_state": None,
            "handoff": {
                "path": ".gzkit/handoffs/2026-04-25-test.md",
                "freshness": "Fresh",
                "first_action": "Continue OBPI-X.Y.Z-01",
            },
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }
        rendered = self.mod.render(state, self.now)
        self.assertIn("2026-04-25-test.md", rendered)
        self.assertIn("Fresh", rendered)
        self.assertIn("Continue OBPI-X.Y.Z-01", rendered)

    def test_render_is_deterministic(self):
        state = {
            "remote_state": None,
            "handoff": None,
            "session_handoff_ghis": [{"number": 325, "title": "Session handoff X"}],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }
        a = self.mod.render(state, self.now)
        b = self.mod.render(state, self.now)
        self.assertEqual(a, b, "render must be deterministic for fixed state")


class TestCollectHandoff(unittest.TestCase):
    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 25, 12, 0, 0, tzinfo=UTC)

    @staticmethod
    def _handoff(ts: str, action: str, *, adr_id: str = "ADR-0.0.1") -> str:
        return (
            f"---\nmode: CREATE\nadr_id: {adr_id}\ntimestamp: {ts}\nagent: claude-code\n---\n\n"
            f"## Immediate Next Steps\n\n1. {action}\n"
        )

    def test_returns_none_when_no_handoffs_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.mod.collect_handoff(Path(tmp), self.now)
            self.assertIsNone(result)

    def test_picks_latest_handoff_and_classifies_freshness(self):
        with tempfile.TemporaryDirectory() as tmp:
            handoffs = Path(tmp) / ".gzkit" / "handoffs"
            handoffs.mkdir(parents=True)
            recent_ts = (self.now - timedelta(hours=2)).isoformat()
            stale_ts = (self.now - timedelta(days=4)).isoformat()
            (handoffs / "old-handoff.md").write_text(
                self._handoff(stale_ts, "Old action"), encoding="utf-8"
            )
            (handoffs / "new-handoff.md").write_text(
                self._handoff(recent_ts, "Resume new work"), encoding="utf-8"
            )
            result = self.mod.collect_handoff(Path(tmp), self.now)
            self.assertIsNotNone(result)
            assert result is not None
            self.assertIn("new-handoff.md", result["path"])
            self.assertEqual(result["freshness"], "Fresh")
            self.assertEqual(result["first_action"], "Resume new work")

    def test_excludes_non_handoff_markdown_in_handoffs_dir(self):
        """A non-handoff `.md` (no `adr_id` frontmatter, e.g. AGENTS.md) is never
        surfaced as the most-recent handoff even when newest by mtime (GHI #529)."""
        with tempfile.TemporaryDirectory() as tmp:
            handoffs = Path(tmp) / ".gzkit" / "handoffs"
            handoffs.mkdir(parents=True)
            ts = (self.now - timedelta(hours=2)).isoformat()
            (handoffs / "real-handoff.md").write_text(
                self._handoff(ts, "Resume work"), encoding="utf-8"
            )
            # AGENTS.md: generated subtree-rules file, no frontmatter; written last
            # so it is newest by mtime — must still be excluded.
            (handoffs / "AGENTS.md").write_text(
                "<!-- Generated -->\n# Handoffs subtree rules\n", encoding="utf-8"
            )
            result = self.mod.collect_handoff(Path(tmp), self.now)
            self.assertIsNotNone(result)
            assert result is not None
            self.assertIn("real-handoff.md", result["path"])
            self.assertNotIn("AGENTS.md", result["path"])

    def test_non_utf8_sibling_does_not_abort_handoff_scan(self):
        """A single non-UTF-8 `.md` in the handoffs dir cannot abort the scan.

        File-read side of the GHI #582 class (GHI #688): `UnicodeDecodeError`
        is a `ValueError`, so it escapes `except OSError` and propagates out
        of `collect_handoff`, crashing the SessionStart boot hook. The valid
        handoff must still be surfaced.
        """
        with tempfile.TemporaryDirectory() as tmp:
            handoffs = Path(tmp) / ".gzkit" / "handoffs"
            handoffs.mkdir(parents=True)
            ts = (self.now - timedelta(hours=2)).isoformat()
            (handoffs / "real-handoff.md").write_text(
                self._handoff(ts, "Resume work"), encoding="utf-8"
            )
            # 0xE9 is 'é' in cp1252 and an illegal UTF-8 continuation byte.
            (handoffs / "cp1252-note.md").write_bytes(b"# Caf\xe9 notes\n")
            result = self.mod.collect_handoff(Path(tmp), self.now)
            self.assertIsNotNone(result)
            assert result is not None
            self.assertIn("real-handoff.md", result["path"])

    @covers("REQ-0.0.65-04-01")
    def test_candidate_handoff_dirs_is_single_gzkit_location(self):
        """`_candidate_handoff_dirs()` scans ONLY `.gzkit/handoffs/` — the GHI #529
        dual-scan union with per-ADR `handoffs/` dirs is removed (OBPI-0.0.65-01
        migrated all per-ADR handoffs into the canonical store)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # An ADR-package handoffs/ dir exists — it must NOT be scanned.
            (root / "docs" / "design" / "adr" / "foundation" / "ADR-x" / "handoffs").mkdir(
                parents=True
            )
            dirs = self.mod._candidate_handoff_dirs(root)
            self.assertEqual(dirs, [root / ".gzkit" / "handoffs"])

    @covers("REQ-0.0.65-04-02")
    def test_ignores_adr_package_handoffs_single_scan(self):
        """A newer handoff in a per-ADR `handoffs/` dir is NOT surfaced; the
        newest `.gzkit/handoffs/` entry is reported (single-location scan)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gzkit_handoffs = root / ".gzkit" / "handoffs"
            gzkit_handoffs.mkdir(parents=True)
            adr_handoffs = (
                root / "docs" / "design" / "adr" / "foundation" / "ADR-0.0.63-x" / "handoffs"
            )
            adr_handoffs.mkdir(parents=True)
            gzkit_ts = (self.now - timedelta(hours=10)).isoformat()
            adr_ts = (self.now - timedelta(hours=1)).isoformat()  # newer, but off-surface
            (gzkit_handoffs / "gzkit-handoff.md").write_text(
                self._handoff(gzkit_ts, "Canonical gzkit-dir action"), encoding="utf-8"
            )
            (adr_handoffs / "adr-handoff.md").write_text(
                self._handoff(adr_ts, "Off-surface ADR-package action", adr_id="ADR-0.0.63"),
                encoding="utf-8",
            )
            result = self.mod.collect_handoff(root, self.now)
            self.assertIsNotNone(result)
            assert result is not None
            self.assertIn("gzkit-handoff.md", result["path"])
            self.assertEqual(result["first_action"], "Canonical gzkit-dir action")
            # REQ-0.0.65-04-02 names the *rendered* "Most-recent handoff" section,
            # not just collect_handoff's dict — drive render() and prove the
            # single-surface entry is reported and the newer off-surface ADR
            # handoff is absent from the operator-visible output.
            # output-contract: the rendered handoff section IS the REQ-02 behavior.
            state = {
                "remote_state": None,
                "handoff": result,
                "session_handoff_ghis": [],
                "obpi_locks": [],
                "adr_pipeline": [],
                "recent_events": [],
                "blockers": [],
            }
            rendered = self.mod.render(state, self.now)
            self.assertIn("## Most-recent handoff", rendered)
            self.assertIn("gzkit-handoff.md", rendered)
            self.assertIn("Canonical gzkit-dir action", rendered)
            self.assertNotIn("adr-handoff.md", rendered)
            self.assertNotIn("Off-surface ADR-package action", rendered)

    @covers("REQ-0.0.65-04-03")
    def test_orientation_source_has_no_dual_scan_markers(self):
        """The GHI #529 dual-scan fallback is gone: an ADR-package handoff is never
        surfaced, even when the canonical `.gzkit/handoffs/` holds nothing to report."""
        for canonical_dir_exists in (False, True):
            with (
                self.subTest(canonical_dir_exists=canonical_dir_exists),
                tempfile.TemporaryDirectory() as tmp,
            ):
                root = Path(tmp)
                if canonical_dir_exists:
                    (root / ".gzkit" / "handoffs").mkdir(parents=True)
                adr_handoffs = (
                    root / "docs" / "design" / "adr" / "foundation" / "ADR-0.0.63-x" / "handoffs"
                )
                adr_handoffs.mkdir(parents=True)
                (adr_handoffs / "adr-handoff.md").write_text(
                    self._handoff(
                        (self.now - timedelta(hours=1)).isoformat(),
                        "Off-surface ADR-package action",
                        adr_id="ADR-0.0.63",
                    ),
                    encoding="utf-8",
                )
                self.assertIsNone(self.mod.collect_handoff(root, self.now))


class TestCollectRemoteState(unittest.TestCase):
    """GHI #338 — orientation surfaces git-remote-divergence at session start."""

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 26, 12, 0, 0, tzinfo=UTC)

    def _fake_run(self, mapping):
        """Return a subprocess.run side-effect that maps argv prefix → CompletedProcess."""

        def side_effect(args, **_kwargs):
            for prefix, result in mapping.items():
                if argv_by_tool_name(args)[: len(prefix)] == list(prefix):
                    return result
            raise AssertionError(f"unexpected git invocation: {args}")

        return side_effect

    def _completed(self, stdout="", returncode=0):
        return subprocess_completed(stdout=stdout, returncode=returncode)

    def test_clean_clone_reports_zero_behind(self):
        mapping = {
            ("git", "fetch"): self._completed(),
            ("git", "rev-parse", "--abbrev-ref"): self._completed(stdout="main\n"),
            ("git", "rev-list", "--left-right", "--count"): self._completed(stdout="0\t0\n"),
        }
        with (
            mock.patch.object(self.mod.subprocess, "run", side_effect=self._fake_run(mapping)),
            mock.patch.dict(self.mod.os.environ, {}, clear=False),
        ):
            self.mod.os.environ.pop("GZKIT_ORIENTATION_NO_FETCH", None)
            state = self.mod.collect_remote_state()
        self.assertIsNotNone(state)
        assert state is not None
        self.assertEqual(state["branch"], "main")
        self.assertEqual(state["ahead"], 0)
        self.assertEqual(state["behind"], 0)
        self.assertFalse(state["is_behind"])

    def test_behind_clone_reports_count_and_marks_behind(self):
        mapping = {
            ("git", "fetch"): self._completed(),
            ("git", "rev-parse", "--abbrev-ref"): self._completed(stdout="main\n"),
            # rev-list --left-right --count A...B prints "<left>\t<right>"
            # left = ahead, right = behind for HEAD...origin/main? we ordered origin/main...HEAD
            # so left = behind (commits in origin not in local), right = ahead
            ("git", "rev-list", "--left-right", "--count"): self._completed(stdout="10\t0\n"),
        }
        with (
            mock.patch.object(self.mod.subprocess, "run", side_effect=self._fake_run(mapping)),
            mock.patch.dict(self.mod.os.environ, {}, clear=False),
        ):
            self.mod.os.environ.pop("GZKIT_ORIENTATION_NO_FETCH", None)
            state = self.mod.collect_remote_state()
        self.assertIsNotNone(state)
        assert state is not None
        self.assertEqual(state["behind"], 10)
        self.assertEqual(state["ahead"], 0)
        self.assertTrue(state["is_behind"])

    def test_no_fetch_env_var_skips_fetch_subprocess(self):
        called: list[tuple[str, ...]] = []

        def record_run(args, **_kwargs):
            args = argv_by_tool_name(args)
            called.append(tuple(args[:2]))
            if args[:2] == ["git", "fetch"]:
                raise AssertionError("fetch must be skipped when GZKIT_ORIENTATION_NO_FETCH=1")
            if args[:3] == ["git", "rev-parse", "--abbrev-ref"]:
                return self._completed(stdout="main\n")
            if args[:4] == ["git", "rev-list", "--left-right", "--count"]:
                return self._completed(stdout="0\t0\n")
            raise AssertionError(f"unexpected git invocation: {args}")

        with (
            mock.patch.object(self.mod.subprocess, "run", side_effect=record_run),
            mock.patch.dict(
                self.mod.os.environ,
                {"GZKIT_ORIENTATION_NO_FETCH": "1"},
                clear=False,
            ),
        ):
            state = self.mod.collect_remote_state()
        self.assertIsNotNone(state)
        self.assertNotIn(("git", "fetch"), called)

    def test_git_unavailable_returns_none(self):
        with mock.patch.object(
            self.mod.subprocess,
            "run",
            side_effect=FileNotFoundError("git not on PATH"),
        ):
            state = self.mod.collect_remote_state()
        self.assertIsNone(state)


class TestRenderRemoteStateBlock(unittest.TestCase):
    """GHI #338 — render emits a binding nudge when the clone is behind origin."""

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 26, 12, 0, 0, tzinfo=UTC)

    def _state(self, remote_state):
        return {
            "remote_state": remote_state,
            "handoff": None,
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }

    def test_clean_clone_shows_synced_line_no_nudge(self):
        rendered = self.mod.render(
            self._state(
                {
                    "branch": "main",
                    "ahead": 0,
                    "behind": 0,
                    "is_behind": False,
                }
            ),
            self.now,
        )
        self.assertIn("## Git remote state", rendered)
        self.assertIn("ahead=0 behind=0", rendered)
        # Binding nudge text MUST NOT appear when the clone is current.
        self.assertNotIn("git pull --ff-only", rendered)

    def test_behind_clone_includes_binding_nudge(self):
        rendered = self.mod.render(
            self._state(
                {
                    "branch": "main",
                    "ahead": 0,
                    "behind": 10,
                    "is_behind": True,
                }
            ),
            self.now,
        )
        self.assertIn("ahead=0 behind=10", rendered)
        # The nudge names the remediation command and the binding language.
        self.assertIn("git pull --ff-only", rendered)
        self.assertIn("10 commits behind", rendered)

    def test_remote_state_unavailable_emits_no_data_line(self):
        rendered = self.mod.render(self._state(None), self.now)
        self.assertIn("## Git remote state", rendered)
        self.assertIn("(no remote state available)", rendered)


CAMPAIGN_FIXTURE = """\
# Build-to-1.0 Campaign, 2026-06-10

Status: **ACTIVE — the one canonical plan** (operator-ratified 2026-06-10).

## Phases

### Phase A — In-flight closure

- [x] A.1 OBPI-0.0.69-02 (structural-fence channel)
- [ ] A.2 OBPI-0.0.69-03 (closeout-proof derived view)
- [ ] A.3 OBPI-0.0.69-04 (retire ln surface)

### Phase B — MOTD build

- [ ] B.1 workplan store + schema
"""


# Same shape as CAMPAIGN_FIXTURE but carrying the machine-readable topmost
# marker — the ratified pull-order that overrides naive document-order.
CAMPAIGN_FIXTURE_WITH_TOPMOST = CAMPAIGN_FIXTURE.replace(
    "## Phases\n",
    "## Phases\n\n> **Topmost (sequenced):** confirm green floor (#621) -> "
    "ADR-0.0.73 meta-audit (0/7) -> B.1 rebuild -> Phase 0 core (0.2-0.8).\n",
    1,
)


class TestCollectCampaign(unittest.TestCase):
    """The Magna Carta surfacing contract (operator ruling, 2026-06-10).

    The active campaign is the one canonical plan; orientation MUST surface
    it at every session start with the topmost unchecked items so no session
    can begin without the campaign in view.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()

    def test_fronts_reach_session_digest_and_follow_campaign_edits(self):
        """Boot context must consume the same narrative that status exposes."""
        with tempfile.TemporaryDirectory() as tmp:
            fronts = "handoff system; ghi triage; adr/obpi campaign; new R&D"
            root = self._repo_with_campaign(
                tmp, f"## Workflow fronts\n\n{fronts}\n\n## Other\nDo not copy this tail\n"
            )
            for expected in (fronts, "Changed front guidance"):
                if expected != fronts:
                    (root / self._PLAN).write_text(
                        f"## Workflow fronts\n\n{expected}\n", encoding="utf-8"
                    )
                campaign = self.mod.collect_campaign(root)
                rendered = self.mod.render({"campaign": campaign}, datetime.now(UTC))
                self.assertIn(expected, rendered)
                self.assertIn(f"{self._PLAN}#workflow-fronts", rendered)
                self.assertNotIn("Do not copy this tail", rendered)

    _PLAN = "docs/governance/build-to-1.0-campaign-2026-06-10.md"

    def _repo_with_campaign(self, tmp: str, text: str | None, *, declare: bool = True) -> Path:
        """Build a repo whose registry declares the written plan ACTIVE.

        The registry, not the plan's prose, is what `collect_campaign` reads
        (operator ruling 2026-08-16), so a fixture that writes only the markdown
        is describing the superseded contract.

        Returns:
            The temporary repo root.

        """
        root = Path(tmp)
        (root / "docs" / "governance").mkdir(parents=True)
        if text is not None:
            (root / self._PLAN).write_text(text, encoding="utf-8")
        if declare:
            (root / "data").mkdir(parents=True, exist_ok=True)
            (root / "data" / "active_campaign.json").write_text(
                json.dumps({"active": self._PLAN}), encoding="utf-8"
            )
        return root

    def test_returns_none_when_no_campaign_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, None)
            self.assertIsNone(self.mod.collect_campaign(root))

    def test_malformed_registry_cannot_crash_session_boot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, CAMPAIGN_FIXTURE)
            for declared in ([], None, 0, "", "../outside.md"):
                with self.subTest(declared=declared):
                    (root / "data/active_campaign.json").write_text(
                        json.dumps({"active": declared}), encoding="utf-8"
                    )
                    self.assertIsNone(self.mod.collect_campaign(root))

    def test_front_map_does_not_swallow_other_campaign_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, "")
            for heading in ("## Later", "##\tLater", "##", "  ## Later", "# Appendix"):
                with self.subTest(heading=heading):
                    (root / self._PLAN).write_text(
                        f"## Workflow fronts\n\nThe front map\n\n{heading}\nPRIVATE TAIL\n",
                        encoding="utf-8",
                    )
                    campaign = self.mod.collect_campaign(root)
                    self.assertEqual(campaign["workflow_fronts"], "The front map")

    def test_returns_none_when_no_registry_declares_a_plan(self):
        """Undeclared is not surfaced, however current the plan looks.

        The boot hook degrades rather than guessing: picking a plan nobody
        declared is how the previous two shapes went wrong.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, CAMPAIGN_FIXTURE, declare=False)
            self.assertIsNone(self.mod.collect_campaign(root))

    def test_prose_saying_active_does_not_make_a_plan_active(self):
        """The core of the 2026-08-16 ruling, pinned.

        A plan whose banner reads ACTIVE while the registry names a different
        file must NOT be surfaced. Under the prior regex contract this exact
        corpus resolved to the wrong plan, and nothing could report it.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, CAMPAIGN_FIXTURE, declare=False)
            impostor = root / "docs" / "governance" / "build-to-1.0-campaign-2027-01-01.md"
            impostor.write_text(CAMPAIGN_FIXTURE, encoding="utf-8")
            (root / "data").mkdir(parents=True, exist_ok=True)
            (root / "data" / "active_campaign.json").write_text(
                json.dumps({"active": self._PLAN}), encoding="utf-8"
            )
            campaign = self.mod.collect_campaign(root)
        assert campaign is not None
        self.assertIn("build-to-1.0-campaign-2026-06-10.md", campaign["path"])

    def test_non_utf8_sibling_does_not_abort_campaign_resolution(self):
        """A non-UTF-8 `*-campaign-*.md` sibling cannot break the boot hook.

        Originally (GHI #688) this guarded a *scan*: the site caught `OSError`,
        which does not catch `UnicodeDecodeError` (a `ValueError`), so one
        undecodable campaign file crashed the hook its docstring promises never
        to crash. The scan is gone — resolution is now a direct registry lookup
        — so the sibling is structurally unreachable rather than merely
        tolerated. Kept because that is a property worth holding, not an
        accident to rediscover: the fixture still plants the file that used to
        break it.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, CAMPAIGN_FIXTURE)
            # Sorts before "build-to-1.0-..." so the old scan read it first.
            (root / "docs" / "governance" / "archived-campaign-2020-01-01.md").write_bytes(
                b"Status: **SUPERSEDED 2020-06-01**\n# Caf\xe9 retrospective\n"
            )
            campaign = self.mod.collect_campaign(root)
        self.assertIsNotNone(campaign)
        assert campaign is not None
        self.assertIn("build-to-1.0-campaign-2026-06-10.md", campaign["path"])

    def test_extracts_progress_and_topmost_unchecked_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, CAMPAIGN_FIXTURE)
            campaign = self.mod.collect_campaign(root)
        self.assertIsNotNone(campaign)
        self.assertEqual(campaign["path"], "docs/governance/build-to-1.0-campaign-2026-06-10.md")
        self.assertEqual(campaign["done"], 1)
        self.assertEqual(campaign["total"], 4)
        self.assertEqual(
            campaign["next_items"],
            [
                "A.2 OBPI-0.0.69-03 (closeout-proof derived view)",
                "A.3 OBPI-0.0.69-04 (retire ln surface)",
                "B.1 workplan store + schema",
            ],
        )

    def test_topmost_marker_absent_yields_none(self):
        # No marker in the base fixture: topmost is None, document-order
        # next_items is unchanged — the honest fallback.
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, CAMPAIGN_FIXTURE)
            campaign = self.mod.collect_campaign(root)
        self.assertIsNone(campaign["topmost"])

    def test_topmost_marker_is_extracted_as_pull_order(self):
        # The ratified sequencing marker is parsed verbatim and overrides the
        # naive document-order surfacing (the Finding-1 defect).
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo_with_campaign(tmp, CAMPAIGN_FIXTURE_WITH_TOPMOST)
            campaign = self.mod.collect_campaign(root)
        self.assertEqual(
            campaign["topmost"],
            "confirm green floor (#621) -> ADR-0.0.73 meta-audit (0/7) -> "
            "B.1 rebuild -> Phase 0 core (0.2-0.8).",
        )
        # document-order items remain available as subordinate context
        self.assertEqual(
            campaign["next_items"][0], "A.2 OBPI-0.0.69-03 (closeout-proof derived view)"
        )


class TestHandoffSelectionUnderBehindClone(unittest.TestCase):
    """The handoff selection reads the WORKING TREE; `behind` is a ref fact.

    `collect_remote_state` fetches, so the report knows the clone is behind — but
    a fetch updates refs, never the working tree, so `.gzkit/handoffs/` on disk is
    still the pre-pull set. The selection was rendered with the same confidence
    either way, which pinned a live session to a handoff three generations stale
    while the section directly above it said `behind=20`.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 6, 10, 12, 0, 0, tzinfo=UTC)

    def _state(self, behind: int) -> dict[str, Any]:
        return {
            "remote_state": {
                "branch": "main",
                "ahead": 0,
                "behind": behind,
                "is_behind": behind > 0,
            },
            "handoff": {
                "path": ".gzkit/handoffs/20260610T000000Z-x.md",
                "freshness": "Fresh",
                "first_action": "Do the thing",
            },
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }

    def test_behind_clone_caveats_the_handoff_selection(self):
        # output-contract: the rendered caveat IS the operator-visible behavior.
        rendered = self.mod.render(self._state(behind=20), self.now)
        section = rendered.split("## Most-recent handoff", 1)[1].split("\n## ", 1)[0]
        self.assertIn("behind", section.lower())
        self.assertIn("git pull --ff-only", section)

    def test_level_clone_does_not_caveat_the_selection(self):
        # Negative control — a caveat on every session is a caveat nobody reads.
        # output-contract: absence of the caveat is the contract's other half.
        rendered = self.mod.render(self._state(behind=0), self.now)
        section = rendered.split("## Most-recent handoff", 1)[1].split("\n## ", 1)[0]
        self.assertNotIn("git pull --ff-only", section)


class TestRenderCampaignBlock(unittest.TestCase):
    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 6, 10, 12, 0, 0, tzinfo=UTC)

    def test_campaign_block_is_first_section_and_names_authority(self):
        state = {
            "campaign": {
                "path": "docs/governance/build-to-1.0-campaign-2026-06-10.md",
                "done": 1,
                "total": 4,
                "next_items": ["A.2 OBPI-0.0.69-03 (closeout-proof derived view)"],
            },
            "remote_state": None,
            "handoff": None,
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }
        rendered = self.mod.render(state, self.now)
        self.assertIn("## Active campaign — Magna Carta", rendered)
        self.assertLess(
            rendered.find("## Active campaign — Magna Carta"),
            rendered.find("## Git remote state"),
            "the campaign section must outrank every other section",
        )
        self.assertIn("1/4 checklist items done", rendered)
        self.assertIn("A.2 OBPI-0.0.69-03 (closeout-proof derived view)", rendered)
        self.assertIn("the campaign governs", rendered)

    def test_missing_campaign_emits_flagged_no_data_line(self):
        rendered = self.mod.render({"campaign": None}, self.now)
        self.assertIn("## Active campaign — Magna Carta", rendered)
        self.assertIn("no ACTIVE campaign found", rendered)

    def test_topmost_marker_renders_as_authoritative_pull_order(self):
        # When the ratified marker is present it is surfaced as the pull order,
        # and the document-order checkboxes are demoted to subordinate context.
        state = {
            "campaign": {
                "path": "docs/governance/build-to-1.0-campaign-2026-06-10.md",
                "done": 7,
                "total": 39,
                "next_items": ["0.2 Source + Config-First AST guard"],
                "topmost": "ADR-0.0.73 meta-audit (0/7) -> B.1 rebuild",
            },
            "remote_state": None,
            "handoff": None,
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }
        rendered = self.mod.render(state, self.now)
        self.assertIn("Topmost (sequenced): ADR-0.0.73 meta-audit (0/7) -> B.1 rebuild", rendered)
        # the misleading document-order item is present but explicitly NOT the pull order
        self.assertIn("document order", rendered)
        self.assertLess(
            rendered.find("Topmost (sequenced)"),
            rendered.find("document order"),
            "the ratified pull order must outrank the document-order context line",
        )

    def test_no_topmost_marker_falls_back_with_sequencing_caveat(self):
        # Without a marker the digest must NOT assert bare "Next:" precision it
        # cannot back — it flags that prose sequencing governs.
        state = {
            "campaign": {
                "path": "docs/governance/build-to-1.0-campaign-2026-06-10.md",
                "done": 7,
                "total": 39,
                "next_items": ["0.2 Source + Config-First AST guard"],
                "topmost": None,
            },
            "remote_state": None,
            "handoff": None,
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }
        rendered = self.mod.render(state, self.now)
        self.assertIn("0.2 Source + Config-First AST guard", rendered)
        self.assertIn("document order", rendered)


class TestCampaignBlockIsBounded(unittest.TestCase):
    """The campaign block is a pointer, bounded regardless of the plan's size.

    Campaign § Amendments 2026-10-04 (2), item 4 "Load": *the orientation's
    open-checkboxes line as a pointer*. Measured 2026-10-15 the block was
    19,431 of the orientation's ~22,500 bytes because the Topmost line, three
    checkboxes and the Workflow fronts section were injected verbatim.
    """

    CAP = 2500

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 10, 15, 12, 0, 0, tzinfo=UTC)

    @staticmethod
    def _base_state(campaign):
        return {
            "campaign": campaign,
            "remote_state": None,
            "handoff": None,
            "session_handoff_ghis": [],
            "obpi_locks": [],
            "adr_pipeline": [],
            "recent_events": [],
            "blockers": [],
        }

    @staticmethod
    def _campaign_section(rendered: str) -> str:
        start = rendered.index("## Active campaign — Magna Carta")
        end = rendered.index("## Git remote state")
        return rendered[start:end]

    def test_long_plan_prose_renders_as_bounded_pointers(self):
        topmost = "ADR-0.35.0 is TOPMOST. " + (
            "AMENDED 2026-10-05 (operator-ratified) prose. " * 140
        )
        item = "**Install the critic.** " + ("Carried design rulings that bind the build. " * 70)
        fronts = "\n".join(
            [
                "- **handoff system** — " + ("preserve the session's model. " * 40),
                "- **ghi triage** — " + ("read the live issue queue. " * 40),
                "- **adr/obpi campaign** — " + ("honor the lowest feature ADR. " * 40),
                "- **new R&D** — " + ("the headwater of most design. " * 40),
                "",
                "### Three-pillars continuity — 2026-09-19",
                "Repairs delivered; " * 60,
            ]
        )
        campaign = {
            "path": "docs/governance/build-to-1.0-campaign-2026-09-20.md",
            "done": 7,
            "total": 30,
            "next_items": [item, item, item],
            "topmost": topmost,
            "workflow_fronts": fronts,
        }
        rendered = self.mod.render(self._base_state(campaign), self.now)
        section = self._campaign_section(rendered)
        self.assertLess(
            len(section.encode("utf-8")),
            self.CAP,
            f"campaign block is {len(section.encode('utf-8'))} bytes; it must be bounded",
        )
        self.assertNotIn(topmost, rendered, "the full Topmost prose must not be injected")
        self.assertNotIn(item, rendered, "a full checkbox paragraph must not be injected")
        self.assertIn("7/30 checklist items done", section)
        self.assertIn("ADR-0.35.0 is TOPMOST.", section)
        for front in ("handoff system", "ghi triage", "adr/obpi campaign", "new R&D"):
            self.assertIn(front, section)
        self.assertIn("#workflow-fronts", section)
        self.assertIn("3 open checkboxes", section)
        self.assertIn("the campaign governs", section)

    def test_short_topmost_still_renders_whole(self):
        campaign = {
            "path": "docs/governance/build-to-1.0-campaign-2026-09-20.md",
            "done": 1,
            "total": 4,
            "next_items": ["0.2 Source + Config-First AST guard"],
            "topmost": "ADR-0.0.73 meta-audit (0/7) -> B.1 rebuild",
            "workflow_fronts": "- **handoff system** — short.\n- **ghi triage** — short.",
        }
        rendered = self.mod.render(self._base_state(campaign), self.now)
        self.assertIn(
            "Topmost (sequenced): ADR-0.0.73 meta-audit (0/7) -> B.1 rebuild (read § Topmost",
            rendered,
            "a short Topmost renders whole, with no truncation mark, then the pointer",
        )
        self.assertIn("0.2 Source + Config-First AST guard", rendered)
        self.assertNotIn("…", rendered)

    def test_long_prose_stops_at_its_first_sentence(self):
        topmost = "ADR-0.35.0 is TOPMOST. AMENDED 2026-10-05 (operator-ratified) and more. " * 4
        campaign = {
            "path": "docs/governance/build-to-1.0-campaign-2026-09-20.md",
            "done": 1,
            "total": 4,
            "next_items": [],
            "topmost": topmost,
            "workflow_fronts": "",
        }
        rendered = self.mod.render(self._base_state(campaign), self.now)
        self.assertIn("Topmost (sequenced): ADR-0.35.0 is TOPMOST. (read § Topmost", rendered)
        self.assertNotIn("AMENDED 2026-10-05", rendered, "the second sentence is not injected")

    def test_long_prose_with_no_sentence_break_is_truncated_with_a_mark(self):
        item = "checkbox " * 40  # 360 characters, no sentence break
        campaign = {
            "path": "docs/governance/build-to-1.0-campaign-2026-09-20.md",
            "done": 1,
            "total": 4,
            "next_items": [item],
            "topmost": None,
            "workflow_fronts": "",
        }
        rendered = self.mod.render(self._base_state(campaign), self.now)
        self.assertNotIn(item.strip(), rendered, "the full checkbox is not injected")
        line = next(ln for ln in rendered.splitlines() if ln.startswith("- Next (document order"))
        self.assertTrue(line.endswith(" …"), line)
        head = line.split(": ", 1)[1]
        self.assertLessEqual(len(head), self.mod.CAMPAIGN_CHECKBOX_HEAD_CHARS + 2)
        self.assertIn("checkbox checkbox", head)

    def test_campaign_head_flattens_whitespace_and_keeps_short_text_whole(self):
        head = self.mod._campaign_head("line one\n   line two", 100)
        self.assertEqual(head, "line one line two")


class TestCollectObpiLocks(unittest.TestCase):
    """Defect 5: SessionStart orientation reaps past-TTL locks and surfaces
    held ones — the auto-reap cadence token-block-discipline § Sub-Invariant 4
    promises, instead of the prior hardcoded ``obpi_locks: []`` fiction."""

    @override
    def setUp(self):
        self.mod = _load_orientation_module()

    @staticmethod
    def _write_lock(root: Path, obpi_id: str, claimed_at: str, ttl_minutes: int) -> Path:
        locks = root / ".gzkit" / "locks" / "obpi"
        locks.mkdir(parents=True, exist_ok=True)
        path = locks / f"{obpi_id}.lock.json"
        path.write_text(
            json.dumps(
                {
                    "obpi_id": obpi_id,
                    "claimed_at": claimed_at,
                    "ttl_minutes": ttl_minutes,
                    "agent": "agent-a",
                    "pid": 0,
                    "session_id": "test",
                    "branch": "main",
                }
            ),
            encoding="utf-8",
        )
        return path

    @covers("REQ-0.0.41-05-02")
    def test_expired_lock_is_booked_and_kept(self):
        """Amended 2026-10-18: REQ-0.0.41-05-02 keeps its attested text; the operator
        ruled expiry is never an eviction ("Amend in place (Rec.)"). SessionStart still
        invokes the canonical reaper at full TTL, which now books the expiry and leaves
        the lock held, surfaced as lease-expired."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            expired = (datetime.now(UTC) - timedelta(hours=30)).isoformat()
            lock_path = self._write_lock(root, "OBPI-0.2.0-01", expired, 1440)

            result = self.mod.collect_obpi_locks(root)

            self.assertEqual(
                result,
                [
                    {
                        "obpi_id": "OBPI-0.2.0-01",
                        "agent": "agent-a",
                        "ttl_warning": False,
                        "lease_expired": True,
                    }
                ],
            )
            self.assertTrue(lock_path.exists())
            ledger_text = (root / ".gzkit" / "ledger.jsonl").read_text(encoding="utf-8")
            self.assertIn("obpi_lock_lease_expired", ledger_text)
            self.assertNotIn("obpi_lock_released", ledger_text)

    @covers("REQ-0.0.41-05-02")
    def test_an_expired_lock_renders_its_booked_expiry(self):
        state = {"obpi_locks": [{"obpi_id": "OBPI-0.2.0-01", "agent": "a", "lease_expired": True}]}
        text = self.mod.render(state, datetime.now(UTC))
        self.assertIn("lease expired; booked, never evicted", text)

    def test_active_lock_is_surfaced_not_reaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fresh = datetime.now(UTC).isoformat()
            lock_path = self._write_lock(root, "OBPI-0.3.0-01", fresh, 1440)

            result = self.mod.collect_obpi_locks(root)

            self.assertEqual(
                result,
                [{"obpi_id": "OBPI-0.3.0-01", "agent": "agent-a", "ttl_warning": False}],
            )
            # Active lock is left in place — no premature surrender, no event.
            self.assertTrue(lock_path.exists())
            ledger = root / ".gzkit" / "ledger.jsonl"
            if ledger.exists():
                ledger_text = ledger.read_text(encoding="utf-8")
                self.assertNotIn("obpi_lock_released", ledger_text)
                self.assertNotIn("obpi_lock_ttl_warning", ledger_text)

    @covers("REQ-0.0.41-05-01")
    def test_lock_past_warn_threshold_is_flagged_and_logged(self):
        """Sub-Invariant 4: >=50% TTL (not yet expired) warns to console + ledger."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # 60 minutes elapsed of a 100-minute TTL: 60% — past warn, not expired.
            past_warn = (datetime.now(UTC) - timedelta(minutes=60)).isoformat()
            lock_path = self._write_lock(root, "OBPI-0.4.0-01", past_warn, 100)

            result = self.mod.collect_obpi_locks(root)

            self.assertEqual(
                result,
                [{"obpi_id": "OBPI-0.4.0-01", "agent": "agent-a", "ttl_warning": True}],
            )
            # Still held — a warning is not a reap.
            self.assertTrue(lock_path.exists())
            ledger_text = (root / ".gzkit" / "ledger.jsonl").read_text(encoding="utf-8")
            self.assertIn("obpi_lock_ttl_warning", ledger_text)
            self.assertIn("OBPI-0.4.0-01", ledger_text)

    def test_no_locks_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.mod.collect_obpi_locks(Path(tmp)), [])


class TestCollectPipelineRuns(unittest.TestCase):
    """GHI #1168: the pipeline section reports the runs the markers record.

    ``collect_state`` carried ``"adr_pipeline": []`` as a constant, so a session
    resuming after ``/clear`` or compaction was told no pipeline was in flight
    while a marker and a lock both said otherwise.
    """

    OBPI = "OBPI-0.3.0-01-example"
    RESUME = f"uv run gz obpi pipeline {OBPI} --from=verify"

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 10, 4, 12, 0, 0, tzinfo=UTC)

    @staticmethod
    def _write_marker(root: Path, name: str, payload: object) -> None:
        plans = root / ".claude" / "plans"
        plans.mkdir(parents=True, exist_ok=True)
        text = payload if isinstance(payload, str) else json.dumps(payload)
        (plans / name).write_text(text, encoding="utf-8")

    def _marker(self, obpi_id: str, stage: str = "implement") -> dict[str, Any]:
        return {
            "obpi_id": obpi_id,
            "parent_adr": "ADR-0.3.0-example",
            "current_stage": stage,
            "resume_point": "verify",
            "next_command": f"uv run gz obpi pipeline {obpi_id} --from=verify",
        }

    def test_no_markers_reports_no_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.mod.collect_adr_pipeline(Path(tmp)), [])

    def test_one_marker_reports_obpi_stage_and_resume_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))

            runs = self.mod.collect_adr_pipeline(root)

        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0]["obpi_id"], self.OBPI)
        self.assertEqual(runs[0]["parent_adr"], "ADR-0.3.0-example")
        self.assertEqual(runs[0]["stage"], "implement")
        self.assertEqual(runs[0]["resume_command"], self.RESUME)

    def test_legacy_marker_duplicating_a_per_obpi_marker_is_reported_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))
            self._write_marker(root, ".pipeline-active.json", self._marker(self.OBPI))

            runs = self.mod.collect_adr_pipeline(root)

        self.assertEqual([run["obpi_id"] for run in runs], [self.OBPI])

    def test_legacy_marker_alone_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, ".pipeline-active.json", self._marker(self.OBPI, "verify"))

            runs = self.mod.collect_adr_pipeline(root)

        self.assertEqual([(run["obpi_id"], run["stage"]) for run in runs], [(self.OBPI, "verify")])

    def test_two_markers_report_two_runs(self):
        other = "OBPI-0.4.0-02-other"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))
            self._write_marker(root, f".pipeline-active-{other}.json", self._marker(other))

            runs = self.mod.collect_adr_pipeline(root)

        self.assertEqual(sorted(run["obpi_id"] for run in runs), [self.OBPI, other])

    def test_unreadable_marker_is_skipped_and_the_readable_one_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, ".pipeline-active-OBPI-0.1.0-01-broken.json", "{not json")
            self._write_marker(
                root, ".pipeline-active-OBPI-0.2.0-01-list.json", ["not", "a", "run"]
            )
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))

            runs = self.mod.collect_adr_pipeline(root)

        self.assertEqual([run["obpi_id"] for run in runs], [self.OBPI])

    def test_per_obpi_marker_is_the_reading_when_the_legacy_marker_disagrees(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(
                root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI, "verify")
            )
            self._write_marker(root, ".pipeline-active.json", self._marker(self.OBPI, "implement"))

            runs = self.mod.collect_adr_pipeline(root)

        self.assertEqual([(run["obpi_id"], run["stage"]) for run in runs], [(self.OBPI, "verify")])

    def test_marker_naming_no_obpi_is_not_a_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, ".pipeline-active-anonymous.json", {"current_stage": "verify"})

            self.assertEqual(self.mod.collect_adr_pipeline(root), [])

    def test_a_failing_marker_read_degrades_to_no_runs(self):
        """The boot hook never raises: a collector failure reports nothing."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))
            with mock.patch(
                "gzkit.pipeline_markers.load_pipeline_json", side_effect=RuntimeError("boom")
            ):
                runs = self.mod.collect_adr_pipeline(root)

        self.assertEqual(runs, [])

    def test_the_boot_state_carries_the_collected_runs(self):
        """The defect was the constant in ``collect_state``, not a missing renderer."""
        others = [
            name
            for name in dir(self.mod)
            if name.startswith("collect_") and name not in {"collect_state", "collect_adr_pipeline"}
        ]
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            root = Path(tmp)
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))
            for name in others:
                stack.enter_context(mock.patch.object(self.mod, name, return_value=None))
            state = self.mod.collect_state(root, self.now)

        self.assertEqual([run["obpi_id"] for run in state["adr_pipeline"]], [self.OBPI])

    def _pipeline_section(self, rendered: str) -> str:
        section = rendered.split("## Active ADR pipeline state", 1)[1]
        return section.split("\n## ", 1)[0]

    def test_render_names_obpi_stage_and_resume_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))
            runs = self.mod.collect_adr_pipeline(root)

        section = self._pipeline_section(self.mod.render({"adr_pipeline": runs}, self.now))

        self.assertIn(self.OBPI, section)
        self.assertIn("ADR-0.3.0-example", section)
        self.assertIn("implement", section)
        self.assertIn(self.RESUME, section)

    def test_render_reports_absence_only_when_no_run_is_in_flight(self):
        empty = self._pipeline_section(self.mod.render({"adr_pipeline": []}, self.now))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_marker(root, f".pipeline-active-{self.OBPI}.json", self._marker(self.OBPI))
            runs = self.mod.collect_adr_pipeline(root)
        live = self._pipeline_section(self.mod.render({"adr_pipeline": runs}, self.now))

        absence = [line for line in empty.splitlines() if line.startswith("- (no ")]
        self.assertEqual(len(absence), 1)
        self.assertNotIn(absence[0], live)
        # With nothing in flight the section says so and says nothing else.
        self.assertEqual([line for line in empty.splitlines() if line.strip()], absence)


class TestLiveAdrCountsOverrideCampaignProse(unittest.TestCase):
    """A count transcribed into campaign prose rots; the banner must not carry the rot.

    The Movement A capstone line hand-copied `gz adr status`'s OBPI count, and
    `render` quotes that line verbatim — so every OBPI completion re-staled the
    top of every session, and clearing it cost an operator ruling, because
    campaign amendments are operator-ratified. It recurred on the same line
    twice inside four days (amendments 2026-07-25 and 2026-07-29).

    The prose is NOT rewritten: it is operator-ratified canon, and a banner that
    silently disagreed with the document it quotes would be a worse defect. The
    banner instead carries the count resolved from the governed read alongside
    it, so Layer-2 truth is present without any session holding a ruling.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 7, 29, 12, 0, 0, tzinfo=UTC)

    def _status_json(self, completed: int, total: int, lifecycle: str = "Pending") -> str:
        return json.dumps(
            {
                "adr": "ADR-0.0.73-meta-audit",
                "lifecycle_status": lifecycle,
                "obpi_summary": {"total": total, "completed": completed},
            }
        )

    def _campaign_state(self, topmost: str, live: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "campaign": {
                "path": "docs/governance/build-to-1.0-campaign-2026-07-18.md",
                "done": 1,
                "total": 4,
                "next_items": [],
                "topmost": topmost,
                "live_adr_counts": live,
            }
        }

    def test_stale_prose_count_does_not_stand_alone_in_the_banner(self):
        """The contract: prose claims 0/7, Layer-2 says 4/7, banner carries 4/7."""
        state = self._campaign_state(
            "ADR-0.0.73 meta-audit (0/7) -> B.1 rebuild.",
            [{"adr": "ADR-0.0.73", "completed": 4, "total": 7, "lifecycle": "Pending"}],
        )
        out = self.mod.render(state, self.now)
        line = next(ln for ln in out.splitlines() if "Live OBPI counts" in ln)
        self.assertIn("ADR-0.0.73 4/7", line)
        self.assertIn("gz adr status", line)  # the line names its own authority
        # The ratified prose survives verbatim — the fix adds truth, it does not
        # edit canon in a derived view.
        self.assertIn("ADR-0.0.73 meta-audit (0/7)", out)

    def test_live_count_is_read_from_the_governed_read(self):
        with mock.patch.object(
            self.mod.subprocess,
            "run",
            return_value=subprocess_completed(stdout=self._status_json(3, 5)),
        ):
            counts = self.mod.collect_live_adr_counts(["ADR-0.34.0"])
        self.assertEqual(
            counts,
            [{"adr": "ADR-0.34.0", "completed": 3, "total": 5, "lifecycle": "Pending"}],
        )

    def test_refs_are_deduplicated_order_preserved_and_capped(self):
        """Boot-hook cost is bounded by construction, not by luck."""
        refs = self.mod._campaign_adr_refs(
            "ADR-0.34.0 then ADR-0.35.0 then ADR-0.34.0 again then ADR-0.1.0 then ADR-0.2.0",
            limit=3,
        )
        self.assertEqual(refs, ["ADR-0.34.0", "ADR-0.35.0", "ADR-0.1.0"])

    def test_no_refs_spawns_no_subprocess(self):
        """No reference to resolve means no process to pay for."""
        with mock.patch.object(self.mod.subprocess, "run") as run:
            self.assertEqual(self.mod.collect_live_adr_counts([]), [])
        run.assert_not_called()

    def test_unusable_output_degrades_without_raising_or_fabricating(self):
        """Boot-hook contract: never crash the session, never invent a count."""
        for outcome in (
            subprocess_completed(stdout="not json", returncode=0),
            subprocess_completed(stdout="{}", returncode=1),
            subprocess_completed(stdout=json.dumps({"obpi_summary": "wrong-type"})),
            subprocess_completed(stdout=json.dumps({"no_summary": True})),
        ):
            with mock.patch.object(self.mod.subprocess, "run", return_value=outcome):
                self.assertEqual(self.mod.collect_live_adr_counts(["ADR-0.34.0"]), [])

    def test_missing_binary_and_timeout_degrade(self):
        import subprocess as _sp

        for boom in (FileNotFoundError(), _sp.TimeoutExpired("gz", 1)):
            with mock.patch.object(self.mod.subprocess, "run", side_effect=boom):
                self.assertEqual(self.mod.collect_live_adr_counts(["ADR-0.34.0"]), [])

    def test_absent_layer2_data_renders_no_line_rather_than_implying_zero(self):
        state = self._campaign_state("ADR-0.0.73 meta-audit (0/7).", [])
        out = self.mod.render(state, self.now)
        self.assertNotIn("Live OBPI counts", out)

    def test_campaign_collection_records_refs_without_spawning_a_subprocess(self):
        """`collect_campaign` stays filesystem-only; resolution happens in `collect_state`.

        Keeping the split means the campaign parser remains cheap and testable
        with no process mocking, and the subprocess cost is paid once, in one
        place, where it can be bounded.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gov = root / "docs" / "governance"
            gov.mkdir(parents=True)
            plan = "docs/governance/build-to-1.0-campaign-2026-07-18.md"
            (root / plan).write_text(CAMPAIGN_FIXTURE_WITH_TOPMOST, encoding="utf-8")
            (root / "data").mkdir(parents=True)
            (root / "data" / "active_campaign.json").write_text(
                json.dumps({"active": plan}), encoding="utf-8"
            )
            with mock.patch.object(self.mod.subprocess, "run") as run:
                campaign = self.mod.collect_campaign(root)
            run.assert_not_called()
        assert campaign is not None
        self.assertEqual(campaign["adr_refs"], ["ADR-0.0.73"])


class TestChoreStalenessAnnouncement(unittest.TestCase):
    """Overdue chores reach session start without anyone running a chore (GHI #936).

    A chore's currency gate was readable only by running the chore it gates, so
    nothing a session reads before choosing work ever said a chore was overdue.
    The section is conditional: absent when nothing is due or overdue, so a clean
    registry costs no orientation budget; the band itself is read from
    ``gz chores status --json``, never recomputed here.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 9, 14, 12, 0, 0, tzinfo=UTC)

    @staticmethod
    def _payload(bands: dict[str, str]) -> dict[str, Any]:
        order = ("overdue", "due", "unmeasured", "paused", "current")
        return {
            "chores": [{"slug": slug, "band": band} for slug, band in bands.items()],
            "counts": {band: sum(1 for b in bands.values() if b == band) for band in order},
        }

    def _render(self, payload) -> str:
        return self.mod.render({"chore_staleness": payload}, self.now)

    def test_due_and_overdue_chores_are_announced_by_name(self):
        out = self._render(
            self._payload({"late-one": "overdue", "soon-one": "due", "fine-one": "current"})
        )
        self.assertIn("## Chores due or overdue", out)
        self.assertIn("late-one", out)
        self.assertIn("soon-one", out)
        self.assertNotIn("fine-one", out)
        self.assertIn("gz chores status", out)

    def test_nothing_due_renders_no_section(self):
        for label, payload in (
            ("all current", self._payload({"a": "current", "b": "paused", "c": "unmeasured"})),
            ("status unavailable", None),
        ):
            with self.subTest(label):
                self.assertNotIn("Chores due or overdue", self._render(payload))

    def test_long_overdue_list_names_a_bounded_set_and_states_the_rest(self):
        """The count is always the true total; overflow is stated, never dropped."""
        bands = {f"chore-{i:02d}": "overdue" for i in range(self.mod.CHORE_ANNOUNCE_LIMIT + 5)}
        out = self._render(self._payload(bands))
        self.assertIn(f"{self.mod.CHORE_ANNOUNCE_LIMIT + 5} overdue", out)
        self.assertIn("chore-00", out)
        self.assertNotIn(f"chore-{self.mod.CHORE_ANNOUNCE_LIMIT + 4:02d}", out)
        self.assertIn("+5 more", out)

    def test_collection_reads_the_governed_verb_out_of_process(self):
        payload = self._payload({"late-one": "overdue"})
        completed = subprocess_completed(stdout=json.dumps(payload))
        with mock.patch.object(self.mod.subprocess, "run", return_value=completed) as run:
            self.assertEqual(self.mod.collect_chore_staleness(), payload)
        self.assertEqual(run.call_args.args[0][-3:], ["chores", "status", "--json"])

    def test_every_collection_failure_degrades_to_silence(self):
        import subprocess as _sp

        for label, effect in (
            ("missing binary", FileNotFoundError()),
            ("timeout", _sp.TimeoutExpired("gz", 1)),
        ):
            with (
                self.subTest(label),
                mock.patch.object(self.mod.subprocess, "run", side_effect=effect),
            ):
                self.assertIsNone(self.mod.collect_chore_staleness())
        for label, completed in (
            ("non-zero exit", subprocess_completed(stdout="{}", returncode=1)),
            ("unparseable", subprocess_completed(stdout="not json")),
            ("unexpected shape", subprocess_completed(stdout=json.dumps({"chores": "x"}))),
        ):
            with (
                self.subTest(label),
                mock.patch.object(self.mod.subprocess, "run", return_value=completed),
            ):
                self.assertIsNone(self.mod.collect_chore_staleness())


class TestUnreviewedCanariesReachSessionStart(unittest.TestCase):
    """A seeded guard canary no human has reviewed is named at session start (GHI #1154).

    ``reviewed_by`` was provenance nothing read back: no surface told the operator a
    canary awaited review, so a seeded mutant could stay unreviewed indefinitely. The
    section is conditional, like the chore one: absent when every canary is reviewed.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 10, 2, 12, 0, 0, tzinfo=UTC)

    def test_orientation_reports_exactly_what_the_canary_module_reports(self):
        """One predicate, one implementation (GHI #1161): orientation does not re-derive it."""
        with mock.patch("gzkit.guard_canary.unreviewed", return_value=["pending-one"]) as owner:
            found = self.mod.collect_unreviewed_canaries(Path("/repo"))
        self.assertEqual(found, ["pending-one"])
        owner.assert_called_once_with(Path("/repo"))

    def test_the_drydock_silences_the_pending_review_list(self):
        """Operator ruling 2026-12-17 ("A"): canaries are off out of service, their reviews
        included; the list returns with the alarms at `gz mx exit`."""
        with (
            mock.patch("gzkit.mx.alarms.alarms_off", return_value=True) as off,
            mock.patch("gzkit.guard_canary.unreviewed", return_value=["pending-one"]) as owner,
        ):
            found = self.mod.collect_unreviewed_canaries(Path("/repo"))
        self.assertIsNone(found)
        off.assert_called_once_with(Path("/repo"))
        owner.assert_not_called()

    def test_a_hand_set_reviewed_by_does_not_silence_the_announcement(self):
        """The field is a projection; only a ledger review event counts (GHI #1161)."""
        live = load_canaries(REPO_ROOT)[0].model_dump()
        live["reviewed_by"] = "g0"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / "data" / "guard_canaries.json").write_text(
                json.dumps({"canaries": [live]}), encoding="utf-8"
            )
            found = self.mod.collect_unreviewed_canaries(root)
        self.assertEqual(found, [live["claim_id"]])

    def test_an_unreadable_registry_degrades_to_silence(self):
        for label, body in (("unparseable", "not json"), ("wrong shape", '{"canaries": 3}')):
            with self.subTest(label), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "data").mkdir()
                (root / "data" / "guard_canaries.json").write_text(body, encoding="utf-8")
                self.assertIsNone(self.mod.collect_unreviewed_canaries(root))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(self.mod.collect_unreviewed_canaries(Path(tmp)))

    def test_pending_canaries_are_announced_by_name_with_the_count(self):
        out = self.mod.render({"unreviewed_canaries": ["pending-one", "pending-two"]}, self.now)
        self.assertIn("## Guard canaries awaiting operator review", out)
        self.assertIn("2 canar", out)
        self.assertIn("pending-one", out)
        self.assertIn("pending-two", out)

    def test_the_announcement_names_the_verb_that_records_a_review(self):
        # output-contract: the section tells the operator how to clear it (GHI #1161); a
        # pending list with no recording verb sends them back to hand-editing reviewed_by.
        out = self.mod.render({"unreviewed_canaries": ["pending-one"]}, self.now)
        self.assertIn("gz canary review", out)
        self.assertNotIn("reviewed_by: null", out)

    def test_nothing_pending_renders_no_section(self):
        for label, payload in (("all reviewed", []), ("registry unavailable", None)):
            with self.subTest(label):
                out = self.mod.render({"unreviewed_canaries": payload}, self.now)
                self.assertNotIn("Guard canaries awaiting", out)

    def test_a_long_list_names_a_bounded_set_and_states_the_rest(self):
        limit = self.mod.CANARY_ANNOUNCE_LIMIT
        pending = [f"claim-{i:02d}" for i in range(limit + 3)]
        out = self.mod.render({"unreviewed_canaries": pending}, self.now)
        self.assertIn(f"{limit + 3} canar", out)
        self.assertIn("claim-00", out)
        self.assertNotIn(f"claim-{limit + 2:02d}", out)
        self.assertIn("+3 more", out)

    def test_the_boot_state_carries_the_pending_canaries(self):
        others = [
            name
            for name in dir(self.mod)
            if name.startswith("collect_")
            and name not in {"collect_state", "collect_unreviewed_canaries"}
        ]
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            stack.enter_context(
                mock.patch("gzkit.guard_canary.unreviewed", return_value=["pending-one"])
            )
            for name in others:
                stack.enter_context(mock.patch.object(self.mod, name, return_value=None))
            state = self.mod.collect_state(Path(tmp), self.now)
        self.assertEqual(state.get("unreviewed_canaries"), ["pending-one"])

    def test_the_boot_hook_agrees_with_the_library_on_the_live_registry(self):
        from gzkit import guard_canary  # noqa: PLC0415

        # The predicate's agreement is the subject, whatever condition the live tree is in.
        with mock.patch("gzkit.mx.alarms.alarms_off", return_value=False):
            found = self.mod.collect_unreviewed_canaries(REPO_ROOT)
        self.assertEqual(found, guard_canary.unreviewed(REPO_ROOT))


def subprocess_completed(stdout: str = "", returncode: int = 0):
    """Tiny stand-in for subprocess.CompletedProcess covering the fields we use."""
    import subprocess as _sp

    return _sp.CompletedProcess(args=[], returncode=returncode, stdout=stdout, stderr="")


class TestSessionStartBudgetIsReadAndSelfChecked(unittest.TestCase):
    """The orientation reads its budget from the budget file and measures itself.

    Operator ruling A, 2026-10-18 (drydock RO-1 act f, GHI #1249): the validator
    cannot run the orientation, which reaps locks and appends ledger rows, so the
    orientation checks its own rendered size against
    ``data/instructions_files_budget.json`` § injected_hook_text at every boot.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()

    def _root_with_budget(self, tmp: str, payload: object) -> Path:
        root = Path(tmp)
        target = root / "data" / "instructions_files_budget.json"
        target.parent.mkdir(parents=True)
        target.write_text(json.dumps(payload), encoding="utf-8")
        return root

    def test_the_budget_is_read_from_the_budget_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root_with_budget(tmp, {"injected_hook_text": {"max_bytes": 1234}})
            self.assertEqual(self.mod.load_session_start_budget(root), 1234)

    def test_the_live_budget_file_sets_the_session_start_budget(self):
        config = json.loads(
            (REPO_ROOT / "data" / "instructions_files_budget.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            self.mod.load_session_start_budget(REPO_ROOT),
            config["injected_hook_text"]["max_bytes"],
        )

    def test_an_absent_or_malformed_budget_falls_back_without_crashing_the_boot(self):
        with tempfile.TemporaryDirectory() as tmp:
            fallback = self.mod.load_session_start_budget(Path(tmp))
            root = self._root_with_budget(tmp, {"injected_hook_text": "nope"})
            self.assertEqual(self.mod.load_session_start_budget(root), fallback)
        self.assertGreater(fallback, 0)

    def test_text_over_budget_carries_a_warning_naming_its_size_and_budget(self):
        checked = self.mod.check_session_start_budget("x" * 120, 100)
        warning = checked[120:]
        self.assertTrue(checked.startswith("x" * 120))
        self.assertIn("120", warning)
        self.assertIn("100", warning)
        self.assertIn("instructions_files_budget.json", warning)

    def test_text_within_budget_is_unchanged(self):
        self.assertEqual(self.mod.check_session_start_budget("x" * 100, 100), "x" * 100)

    def test_the_budget_counts_utf8_bytes(self):
        self.assertNotEqual(self.mod.check_session_start_budget("é" * 60, 100), "é" * 60)

    def test_main_applies_the_check_to_what_it_prints(self):
        with (
            mock.patch.object(self.mod, "collect_state", return_value={}),
            mock.patch.object(self.mod, "render", return_value="y" * 50),
            mock.patch.object(self.mod, "load_session_start_budget", return_value=10),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            self.mod.main([])
        printed = out.getvalue()
        self.assertTrue(printed.startswith("y" * 50))
        self.assertIn("50", printed[50:])


if __name__ == "__main__":
    unittest.main()


class TestFloorBookmarksDoNotShadowAuthoredHandoffs(unittest.TestCase):
    """Orientation must not surface a mechanical bookmark as "the" handoff (GHI #758).

    This is the THIRD reader over the handoff corpus, after the resume gate's
    `newest_handoff` and the release path's `find_exchange_for_release`. GHI #758's
    fix hardened the gate; this selector kept its own `max(candidates, key=ts)` and
    went on shadowing — and this is the one whose output an operator actually reads
    at session start.

    Observed 2026-08-05: rendered "Most-recent handoff:
    20260805T221056Z-session-exit-bookmark.md" (1,765 bytes, "Unknown to the
    writer") while a 24,877-byte authored handoff sat 48 minutes beneath it.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 25, 12, 0, 0, tzinfo=UTC)

    def _write(self, root: Path, name: str, ts: datetime, agent: str) -> Path:
        handoffs = root / ".gzkit" / "handoffs"
        handoffs.mkdir(parents=True, exist_ok=True)
        path = handoffs / name
        path.write_text(
            f"---\nmode: CHECKPOINT\nadr_id: ADR-0.0.65\ntimestamp: {ts.isoformat()}\n"
            f"agent: {agent}\n---\n\n## Immediate Next Steps\n\n1. Do the thing\n",
            encoding="utf-8",
        )
        return path

    def test_authored_handoff_outranks_a_newer_floor_bookmark(self):
        """Both are `mode: CHECKPOINT` — a mode filter here would pick the wrong one."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "authored.md", self.now - timedelta(hours=2), "claude-code")
            self._write(
                root,
                "20260425T115900Z-session-exit-bookmark.md",
                self.now - timedelta(minutes=1),
                "gzkit-session-exit",
            )
            result = self.mod.collect_handoff(root, self.now)
            assert result is not None
            self.assertIn("authored.md", result["path"])

    def test_floor_bookmark_still_surfaces_when_it_is_the_only_record(self):
        """Deprioritize, never drop — the crashed-before-authoring case is the point."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(
                root,
                "20260425T115900Z-session-exit-bookmark.md",
                self.now - timedelta(minutes=1),
                "gzkit-session-exit",
            )
            result = self.mod.collect_handoff(root, self.now)
            assert result is not None
            self.assertIn("session-exit-bookmark", result["path"])


class TestExitBookmarkSensemakingSection(unittest.TestCase):
    """Bookmarks are discovered, offered for sensemaking, and flagged for inclusion.

    The exit beat fires after the session's last chance to commit, so it
    structurally cannot land its own output. Once GHI #758 stopped bookmarks
    winning the "Most-recent handoff" slot they became invisible rather than
    merely misleading — this section is the half that keeps them visible.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 25, 12, 0, 0, tzinfo=UTC)

    def _write(self, root: Path, name: str, ts: datetime, agent: str) -> Path:
        handoffs = root / ".gzkit" / "handoffs"
        handoffs.mkdir(parents=True, exist_ok=True)
        path = handoffs / name
        path.write_text(
            f"---\nmode: CHECKPOINT\nadr_id: null\ntimestamp: {ts.isoformat()}\n"
            f"agent: {agent}\n---\n\n## Immediate Next Steps\n\n1. Read it\n",
            encoding="utf-8",
        )
        return path

    def test_bookmarks_newer_than_the_last_authored_handoff_are_surfaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "authored.md", self.now - timedelta(hours=3), "claude-code")
            self._write(root, "bm-new.md", self.now - timedelta(minutes=5), "gzkit-session-exit")
            with mock.patch.object(self.mod, "_tracked_handoff_paths", return_value=set()):
                payload = self.mod.collect_exit_bookmarks(root, self.now)
            assert payload is not None
            paths = [e["path"] for e in payload["entries"]]
            self.assertEqual(len(paths), 1)
            self.assertIn("bm-new.md", paths[0])

    def test_a_bookmark_older_than_the_last_authored_handoff_is_already_processed(self):
        """Scoping keeps the section bounded; an unbounded list trains readers to skip it."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "bm-old.md", self.now - timedelta(days=2), "gzkit-session-exit")
            self._write(root, "authored.md", self.now - timedelta(hours=1), "claude-code")
            with mock.patch.object(self.mod, "_tracked_handoff_paths", return_value=set()):
                self.assertIsNone(self.mod.collect_exit_bookmarks(root, self.now))

    def test_an_untracked_bookmark_is_flagged_for_inclusion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "bm.md", self.now - timedelta(minutes=5), "gzkit-session-exit")
            with mock.patch.object(self.mod, "_tracked_handoff_paths", return_value=set()):
                payload = self.mod.collect_exit_bookmarks(root, self.now)
            assert payload is not None
            self.assertIn("needs inclusion", payload["entries"][0]["inclusion"])

    def test_a_tracked_bookmark_is_not_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "bm.md", self.now - timedelta(minutes=5), "gzkit-session-exit")
            tracked = {".gzkit/handoffs/bm.md"}
            with mock.patch.object(self.mod, "_tracked_handoff_paths", return_value=tracked):
                payload = self.mod.collect_exit_bookmarks(root, self.now)
            assert payload is not None
            self.assertEqual(payload["entries"][0]["inclusion"], "tracked")

    def test_an_unanswerable_git_query_is_unknown_not_clean(self):
        """None != empty set. Collapsing them makes a real omission look fine, or
        raises a false alarm every session until nobody reads the section."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "bm.md", self.now - timedelta(minutes=5), "gzkit-session-exit")
            with mock.patch.object(self.mod, "_tracked_handoff_paths", return_value=None):
                payload = self.mod.collect_exit_bookmarks(root, self.now)
            assert payload is not None
            self.assertTrue(payload["unknown_tracking"])

    def test_the_section_renders_the_offer_and_the_inclusion_flag(self):
        # output-contract: this section's whole value is the operator-facing text —
        # the offer to make sense of the bookmarks and the inclusion flag. A payload
        # that renders neither has no consumer.
        lines: list[str] = []
        self.mod._render_exit_bookmarks(
            lines,
            {
                "entries": [
                    {"path": ".gzkit/handoffs/bm.md", "age": "Fresh", "inclusion": "UNTRACKED"}
                ],
                "unknown_tracking": False,
            },
        )
        rendered = "\n".join(lines)
        self.assertIn("## Session-exit bookmarks awaiting sensemaking", rendered)
        self.assertIn("OFFER THE OPERATOR SENSEMAKING", rendered)
        entry = next(line for line in rendered.splitlines() if ".gzkit/handoffs/bm.md" in line)
        self.assertIn("UNTRACKED", entry)

    def test_nothing_renders_when_there_is_nothing_to_say(self):
        """An empty section every session is noise that teaches the reader to skip it."""
        lines: list[str] = []
        self.mod._render_exit_bookmarks(lines, None)
        self.mod._render_exit_bookmarks(lines, {"entries": []})
        self.assertEqual(lines, [])


class TestHandoffAccountSynthesis(unittest.TestCase):
    """SessionStart assembles the account rather than prompting an agent to (GHI #761).

    The operator ruled that SessionStart 'looks for those, looks at ledger, and
    develops a handoff account based on all evidence'. Half landed: bookmarks are
    found and flagged. The other half — joining bookmarks, ledger, and commits
    against the handoff and saying whether it still describes reality — was left
    to whichever agent read three unrelated lists.

    The anchor is the last AUTHORED handoff, and 'since' is measured in each
    evidence source's own units: a commit range for git, the anchor timestamp for
    the ledger. Not a fixed 24h clock, which measures elapsed time and cannot
    answer whether a document is still true.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 4, 25, 12, 0, 0, tzinfo=UTC)

    def _repo(self, tmp: str) -> Path:
        root = Path(tmp)
        (root / ".gzkit" / "handoffs").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(root)], check=True, env=_isolated_git_env())  # noqa: S603 — git argv this test builds
        for key, val in (("user.email", "t@e.com"), ("user.name", "t")):
            subprocess.run(  # noqa: S603 — git argv this test builds
                ["git", "-C", str(root), "config", key, val], check=True, env=_isolated_git_env()
            )
        return root

    def _commit(self, root: Path, message: str) -> None:
        subprocess.run(["git", "-C", str(root), "add", "-A"], check=True, env=_isolated_git_env())  # noqa: S603 — git argv this test builds
        subprocess.run(  # noqa: S603 — git argv this test builds
            ["git", "-C", str(root), "commit", "-qm", message], check=True, env=_isolated_git_env()
        )

    def _handoff(self, root: Path, name: str, ts: datetime, agent: str = "claude-code") -> Path:
        path = root / ".gzkit" / "handoffs" / name
        path.write_text(
            f"---\nmode: CREATE\nadr_id: ADR-0.0.65\nbranch: main\n"
            f"timestamp: '{ts.isoformat()}'\nagent: {agent}\n---\n\n"
            "## Decisions Made\n\n- [agent-chose] body\n",
            encoding="utf-8",
        )
        return path

    def _ledger(self, root: Path, *events: tuple[str, datetime]) -> None:
        path = root / ".gzkit" / "ledger.jsonl"
        path.write_text(
            "".join(
                json.dumps({"event_type": kind, "timestamp": ts.isoformat()}) + "\n"
                for kind, ts in events
            ),
            encoding="utf-8",
        )

    def test_no_authored_handoff_yields_no_account(self):
        """Nothing to anchor on. The bookmarks section already covers that corpus."""
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            self._handoff(root, "bm.md", self.now - timedelta(minutes=5), "gzkit-session-exit")
            self._commit(root, "land bookmark")
            self.assertIsNone(self.mod.collect_handoff_account(root, self.now))

    def test_the_account_reports_current_when_nothing_landed_since(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            self._handoff(root, "authored.md", self.now - timedelta(hours=1))
            self._commit(root, "land handoff")
            account = self.mod.collect_handoff_account(root, self.now)
            assert account is not None
            self.assertTrue(account["current"], "nothing landed, so the handoff is still true")
            self.assertEqual(account["commits_total"], 0)

    def test_commits_after_the_handoff_are_named_not_merely_counted(self):
        """A count says something is unaccounted; the subjects say what."""
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            self._handoff(root, "authored.md", self.now - timedelta(hours=2))
            self._commit(root, "land handoff")
            (root / "src.py").write_text("x = 1\n", encoding="utf-8")
            self._commit(root, "fix(thing): a real change")
            account = self.mod.collect_handoff_account(root, self.now)
            assert account is not None
            self.assertFalse(account["current"])
            self.assertEqual(account["commits_total"], 1)
            self.assertEqual(account["commits"][0]["subject"], "fix(thing): a real change")

    def test_the_handoffs_own_landing_commit_is_not_unaccounted_work(self):
        """GHI #760's lesson on this surface: `gz git-sync` bundles `.gzkit/**`, so
        the commit that lands a handoff carries adjacent files. Measuring 'since'
        by timestamp would report the handoff's own arrival as work it failed to
        describe — every session, on every handoff."""
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            self._handoff(root, "authored.md", self.now - timedelta(hours=1))
            (root / ".gzkit" / "insights.jsonl").write_text("{}\n", encoding="utf-8")
            self._commit(root, "chore: update .gzkit (2 files) (gz git-sync)")
            account = self.mod.collect_handoff_account(root, self.now)
            assert account is not None
            self.assertEqual(account["commits_total"], 0, "its own arrival is not a delta")
            self.assertTrue(account["current"])

    def test_ledger_is_measured_from_the_handoff_not_a_fixed_clock(self):
        """The 24h section cannot answer this question: an event three hours before
        the handoff is inside a 24h window and outside the account."""
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            anchor = self.now - timedelta(hours=6)
            self._handoff(root, "authored.md", anchor)
            self._commit(root, "land handoff")
            self._ledger(
                root,
                ("gate_checked", anchor - timedelta(hours=3)),
                ("validator_run", anchor + timedelta(hours=1)),
                ("validator_run", anchor + timedelta(hours=2)),
            )
            account = self.mod.collect_handoff_account(root, self.now)
            assert account is not None
            self.assertEqual(account["events_total"], 2)
            self.assertEqual(dict(account["events"]), {"validator_run": 2})
            self.assertFalse(account["current"])

    def test_a_capped_commit_list_says_what_it_dropped(self):
        """A silent truncation reads as 'this is everything'."""
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            self._handoff(root, "authored.md", self.now - timedelta(hours=3))
            self._commit(root, "land handoff")
            for index in range(self.mod.ACCOUNT_COMMIT_LIMIT + 3):
                (root / f"f{index}.py").write_text(f"x = {index}\n", encoding="utf-8")
                self._commit(root, f"work {index}")
            account = self.mod.collect_handoff_account(root, self.now)
            assert account is not None
            self.assertEqual(account["commits_total"], self.mod.ACCOUNT_COMMIT_LIMIT + 3)
            self.assertEqual(len(account["commits"]), self.mod.ACCOUNT_COMMIT_LIMIT)
            lines: list[str] = []
            self.mod._render_handoff_account(lines, account)
            self.assertIn("not shown", "\n".join(lines))

    def test_the_section_states_a_verdict_not_just_lists(self):
        # output-contract: the verdict IS the synthesis this section exists to add —
        # three lists without it are what the surface already did before GHI #761.
        lines: list[str] = []
        self.mod._render_handoff_account(
            lines,
            {
                "anchor": ".gzkit/handoffs/a.md",
                "anchor_age": "Fresh",
                "landed": "abc1234",
                "commits": [{"sha": "def5678", "subject": "fix(x): y"}],
                "commits_total": 1,
                "events": [("validator_run", 2)],
                "events_total": 2,
                "bookmarks": 1,
                "dirty": False,
                "current": False,
            },
        )
        rendered = "\n".join(lines)
        self.assertIn("## Account since the last authored handoff", rendered)
        self.assertIn("VERDICT", rendered)
        self.assertIn("fix(x): y", rendered)
        self.assertIn("validator_run", rendered)

    def test_nothing_renders_without_an_account(self):
        lines: list[str] = []
        self.mod._render_handoff_account(lines, None)
        self.assertEqual(lines, [])

    def test_both_readers_agree_on_which_handoff_is_authored(self):
        """Differential fence. If the account and the bookmarks section disagreed
        about the newest authored handoff, one would report bookmarks as unprocessed
        while the other counted them as covered — GHI #758's shadowing defect wearing
        a second costume. They read one corpus scan, and this asserts it."""
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            self._handoff(root, "old-authored.md", self.now - timedelta(days=2))
            self._handoff(root, "new-authored.md", self.now - timedelta(hours=2))
            self._handoff(root, "bm.md", self.now - timedelta(minutes=5), "gzkit-session-exit")
            self._commit(root, "land all")
            account = self.mod.collect_handoff_account(root, self.now)
            bookmarks = self.mod.collect_exit_bookmarks(root, self.now)
            assert account is not None and bookmarks is not None
            self.assertIn("new-authored.md", account["anchor"])
            self.assertEqual(account["bookmarks"], len(bookmarks["entries"]))


class LiveCampaignCarriesItsSteeringMarkerTests(unittest.TestCase):
    """The ACTIVE campaign plan must carry a machine-readable topmost marker.

    Every other test in this module exercises the extractor against FIXTURES,
    so they pass whether or not the real Magna Carta carries the marker. That
    gap is not theoretical: on 2026-08-14 an amendment rewrote the banner from
    `**Topmost (sequenced):**` to `**Topmost (sequenced) - AMENDED ...:**`,
    the regex stopped matching, `topmost` silently became None, and the
    orientation fell back to document order - surfacing the HELD movement's
    items ahead of the ratified one. Nothing failed; the steering line just
    vanished from every future session's boot digest.

    That is the exact defect the campaign's own 2026-08-12 ordering note names
    (*"a transcribed view is Layer 3 and never source-of-truth ... the stale one
    read first"*) reappearing one layer down - in the transcriber rather than
    the transcript. `AGENTS.md` section Architectural Boundaries 6 governs.

    The assertion is deliberately about PRESENCE, not content: which movement is
    topmost is an operator ruling that changes by amendment, and pinning the text
    would make every legitimate amendment fail this test. What must never change
    silently is that the line remains machine-readable.
    """

    def test_the_active_campaign_plan_exposes_a_topmost_line(self) -> None:
        mod = _load_orientation_module()
        campaign = mod.collect_campaign(REPO_ROOT)
        self.assertIsNotNone(campaign, "no active campaign plan discovered")
        assert campaign is not None
        self.assertIsNotNone(
            campaign.get("topmost"),
            "the active campaign plan carries no extractable "
            "`**Topmost (sequenced):**` marker - the orientation script would "
            "fall back to document order and hand every session the wrong "
            "next item. Restore the exact marker; amendment prose goes AFTER it.",
        )
        self.assertTrue(str(campaign["topmost"]).strip())


class TestSessionStartIsOneChannelUnderBudget(unittest.TestCase):
    """The orientation is the one session-start channel, under 4 KB (drydock RO-1 act a).

    Measured 2026-10-17: the agent received the handoff advisement twice
    (``additionalContext`` and ``initialUserMessage``, 1,743 B each), the
    orientation repeated the handoff a third time, and the orientation itself ran
    6,362 B, past Codex's 6,000-char ``additionalContextLimit``. Operator ruling:
    the orientation is the one channel. The handoff section therefore carries what
    the advisement alone carried — every advised step and the ruling verb — and
    the whole text fits the contract's per-turn hook-text number.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 10, 17, 12, 0, 0, tzinfo=UTC)

    @staticmethod
    def _advisement(steps: list[str]):
        """The advisement as the shared renderer builds it, not a hand-written body."""
        from types import SimpleNamespace

        from gzkit.session_start import Advisement, _render

        path = ".gzkit/handoffs/20261017T114454Z-drydock.md"
        chain = [f".gzkit/handoffs/2026101{i:02d}-ancestor.md" for i in range(19)] + [path]
        result = SimpleNamespace(
            path=path, staleness="Fresh", next_steps=steps, chain=chain, chain_truncated=True
        )
        return Advisement(present=True, text=_render(result), handoff_path=path, staleness="Fresh")

    #: Filler that brings the fixture to the measured 2026-10-17 boot (3,974 B on
    #: the real tree once cut), so the fixed text has no slack: any of the cut
    #: prose growing back pushes the whole past the budget.
    STEP_FILLER = 720

    def _heavy_state(self, *, current: bool = False) -> dict[str, Any]:
        """A state as large as the measured 2026-10-17 boot, section for section."""
        steps = [
            "Cheaper session: RO-1, in this order, one commit per act: " + "x" * self.STEP_FILLER,
            "Session that specifies: RO-2, the identity seam, " + "y" * 80,
            "Operator: the handback is drafted at the drydock's exit, " + "z" * 60,
        ]
        return {
            "campaign": {
                "path": "docs/governance/build-to-1.0-campaign-2026-09-20.md",
                "done": 7,
                "total": 30,
                "topmost": "**AMENDED 2026-10-05 (operator-ratified)** " + "t" * 900,
                "next_items": ["a" * 300, "b" * 300, "c" * 300],
                "workflow_fronts": "**handoff system** **ghi triage** **adr/obpi campaign**",
            },
            "remote_state": {"branch": "main", "ahead": 0, "behind": 0, "is_behind": False},
            "handoff": {
                "path": ".gzkit/handoffs/20261017T114454Z-drydock.md",
                "freshness": "Fresh",
                "first_action": steps[0],
            },
            "advisement": self._advisement(steps),
            "handoff_steps": steps,
            "handoff_account": {
                "anchor": ".gzkit/handoffs/20261017T114454Z-drydock.md",
                "anchor_age": "Fresh",
                "landed": "eae913ff8",
                "commits_total": 0,
                "commits": [],
                "events_total": 2,
                "events": [("obpi_lock_ttl_warning", 1), ("session_exit_bookmark_skipped", 1)],
                "bookmarks": 1,
                "dirty": not current,
                "current": current,
            },
            "exit_bookmarks": {
                "entries": [
                    {
                        "path": ".gzkit/handoffs/20261017T115019Z-session-exit-bookmark.md",
                        "age": "Fresh",
                        "inclusion": "tracked",
                    }
                ]
            },
            "session_handoff_ghis": [],
            "obpi_locks": [
                {"obpi_id": "mx-session", "agent": "claude-code-696ca9a4", "ttl_warning": True}
            ],
            "adr_pipeline": [],
            "chore_staleness": {
                "chores": [{"slug": f"chore-number-{i:02d}", "band": "overdue"} for i in range(27)]
                + [{"slug": f"due-chore-{i}", "band": "due"} for i in range(3)],
                "counts": {"overdue": 27, "due": 3, "unmeasured": 3, "paused": 0},
            },
            "blockers": [],
        }

    def test_the_handoff_section_carries_every_advised_step_and_the_ruling_verb(self):
        state = self._heavy_state()
        rendered = self.mod.render(state, self.now)
        section = rendered.split("## Most-recent handoff", 1)[1].split("\n## ", 1)[0]
        for number, step in enumerate(state["handoff_steps"], start=1):
            self.assertIn(f"{number}. {step}", section)
        self.assertIn("gz handoff decide", section)
        self.assertIn("Chained from", section)
        # One heading per section: the advisement's own heading is not nested in,
        # and neither is a sub-heading of its own.
        self.assertNotIn("Resumed handoff — review before acting", rendered)
        self.assertNotIn("\n### ", section)

    def test_without_an_advisement_the_selection_still_renders(self):
        state = self._heavy_state()
        state["advisement"] = None
        rendered = self.mod.render(state, self.now)
        section = rendered.split("## Most-recent handoff", 1)[1].split("\n## ", 1)[0]
        self.assertIn("20261017T114454Z-drydock.md", section)
        self.assertIn("Cheaper session: RO-1", section)

    def test_a_measured_boot_fits_the_session_start_budget(self):
        budget = self.mod.load_session_start_budget(REPO_ROOT)
        for current in (False, True):
            with self.subTest(account_current=current):
                rendered = self.mod.render(self._heavy_state(current=current), self.now)
                size = len(rendered.encode("utf-8"))
                self.assertLessEqual(size, budget, f"session-start text is {size} B")

    def test_the_fronts_line_names_its_label_once_when_the_plan_has_none(self):
        state = self._heavy_state()
        state["campaign"]["workflow_fronts"] = ""
        rendered = self.mod.render(state, self.now)
        section = rendered.split("## Active campaign", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(section.count("Workflow fronts"), 1)
        self.assertIn("#workflow-fronts", section)

    def test_the_advisement_is_collected_against_the_measured_divergence(self):
        """The caveat comes from the remote state already measured, not a second probe."""
        from gzkit.handoff_api import create_handoff
        from gzkit.handoff_validation import REQUIRED_SECTIONS

        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root / ".gzkit" / "handoffs").mkdir(parents=True)
        sections = {section: f"Seeded {section}." for section in REQUIRED_SECTIONS}
        sections["Decisions Made"] = "- [operator-ruled] Seeded."
        sections["Immediate Next Steps"] = "1. Land act (a)."
        create_handoff(
            adr_id=None,
            branch="main",
            agent="g0",
            slug="seeded",
            sections=sections,
            base_path=root,
            timestamp="2026-10-17T11:00:00Z",
        )
        remote = {"branch": "main", "ahead": 0, "behind": 3, "is_behind": True}
        with mock.patch("gzkit.session_start.probe_remote_divergence") as probe:
            advisement = self.mod.collect_advisement(root, self.now, remote)
        probe.assert_not_called()
        assert advisement is not None
        self.assertTrue(advisement.present)
        self.assertIn("Land act (a).", advisement.text)
        self.assertIn("3 commits behind", advisement.text)
        level = self.mod.collect_advisement(root, self.now, dict(remote, behind=0))
        assert level is not None
        self.assertNotIn("commits behind", level.text)

    def test_a_collection_failure_degrades_to_no_advisement(self):
        with mock.patch("gzkit.session_start.build_advisement", side_effect=RuntimeError):
            self.assertIsNone(self.mod.collect_advisement(Path("."), self.now, None))

    def test_collect_state_hands_the_advisement_the_remote_state(self):
        remote = {"branch": "main", "ahead": 0, "behind": 0, "is_behind": False}
        collectors = {
            name: mock.patch.object(self.mod, name, return_value=None)
            for name in dir(self.mod)
            if name.startswith("collect_") and name not in {"collect_state", "collect_advisement"}
        }
        with contextlib.ExitStack() as stack:
            for patcher in collectors.values():
                stack.enter_context(patcher)
            probe = stack.enter_context(
                mock.patch.object(self.mod, "collect_remote_state", return_value=remote)
            )
            collect = stack.enter_context(
                mock.patch.object(self.mod, "collect_advisement", return_value="ADVICE")
            )
            state = self.mod.collect_state(Path("."), self.now)
        self.assertEqual(state["advisement"], "ADVICE")
        self.assertEqual(collect.call_args.args[2], remote)
        self.assertEqual(state["remote_state"], remote)
        self.assertEqual(probe.call_count, 1, "the remote is fetched once per boot")

    def test_the_orientation_does_not_repeat_the_per_turn_mx_banner(self):
        """The mx-awareness hook prints the banner on every prompt; a second copy here
        was the banner's second channel."""
        out = io.StringIO()
        with (
            mock.patch.object(self.mod, "collect_state", return_value={}),
            mock.patch("gzkit.mx.awareness.get_banner", return_value="SAFE MODE ACTIVE — x"),
            contextlib.redirect_stdout(out),
        ):
            self.mod.main([])
        self.assertNotIn("SAFE MODE ACTIVE", out.getvalue())

    def test_no_ledger_window_summary_repeats_the_account(self):
        rendered = self.mod.render(self._heavy_state(), self.now)
        self.assertNotIn("Recent ledger events", rendered)


class TestMxHangarReachesSessionStart(unittest.TestCase):
    """The hangar's bounds are announced at session start, and expiry is booked (GHI #1257).

    The TTL, debt-aging and dangling-state guards shipped with no caller, so a hangar
    past its lease raised no signal; the only 24h event was the reaping of its lock.
    Operator ruling 2026-10-18: at expiry, book a status and notify, never evict.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 10, 18, 12, 0, 0, tzinfo=UTC)

    def _root(self, tmp: str, opened: datetime, *, with_marker: bool) -> Path:
        from gzkit.mx import marker  # noqa: PLC0415
        from gzkit.mx.marker import Marker  # noqa: PLC0415

        root = Path(tmp)
        (root / ".gzkit").mkdir(parents=True)
        row = {
            "schema": "gzkit.ledger.v1",
            "event": "mx_session_opened",
            "id": "s1",
            "ts": opened.isoformat(),
            "session_id": "s1",
            "reason": "test",
            "attestor": "g0",
        }
        (root / ".gzkit" / "ledger.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        if with_marker:
            marker.write(Marker(session_id="s1", level="drydock"), root)
        return root

    def _ledger_events(self, root: Path) -> list[str]:
        text = (root / ".gzkit" / "ledger.jsonl").read_text(encoding="utf-8")
        return [json.loads(line)["event"] for line in text.splitlines() if line.strip()]

    def test_a_hangar_past_its_lease_is_booked_once_and_announced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, self.now - timedelta(hours=30), with_marker=True)
            first = self.mod.collect_mx_hangar(root, self.now)
            second = self.mod.collect_mx_hangar(root, self.now + timedelta(hours=1))
            events = self._ledger_events(root)
        self.assertEqual(events.count("mx_session_lease_expired"), 1)
        self.assertEqual(first["booked"], ["s1"])
        self.assertEqual(second["booked"], [])
        self.assertEqual(
            {f["guard"] for f in first["findings"]}, {"mx-ttl-max-open", "mx-debt-aging"}
        )

    def test_the_announcement_is_the_scope_s_own_rendering(self):
        """One rendering for the boot hook and `gz validate --mx-hardening`."""
        from gzkit.governance.trust_audits import mx_hardening  # noqa: PLC0415

        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, self.now - timedelta(hours=30), with_marker=True)
            found = self.mod.collect_mx_hangar(root, self.now)
            expected = [f.message for f in mx_hardening.mx_hardening_findings(root, now=self.now)]
        self.assertEqual([f["message"] for f in found["findings"]], expected)

    def test_the_section_names_each_finding_with_its_level(self):
        payload = {
            "booked": ["s1"],
            "findings": [
                {"guard": "mx-ttl-max-open", "level": "WARNING", "message": "past its lease"}
            ],
        }
        out = self.mod.render({"mx_hangar": payload}, self.now)
        self.assertIn("## MX hangar", out)
        self.assertIn("WARNING", out)
        self.assertIn("past its lease", out)
        self.assertIn("mx_session_lease_expired", out)

    def test_a_failure_degrades_to_silence(self):
        with mock.patch("gzkit.mx.lease.book_lease_expiries", side_effect=OSError("disk")):
            self.assertIsNone(self.mod.collect_mx_hangar(Path("/repo"), self.now))

    def test_every_conditional_heading_rendered_is_in_the_roster_in_order(self):
        """SECTION_HEADINGS is the canonical roster; a section missing from it is drift.

        Measured 2026-10-18: the guard-canary section (GHI #1154) rendered with no
        roster entry, so the roster claimed a canonical order it did not hold.
        """
        state = {
            "unreviewed_canaries": ["pending-one"],
            "mx_hangar": {
                "booked": [],
                "findings": [{"guard": "mx-debt-aging", "level": "NOTICE", "message": "aged"}],
            },
        }
        out = self.mod.render(state, self.now)
        rendered = [line[3:] for line in out.splitlines() if line.startswith("## ")]
        roster = list(self.mod.SECTION_HEADINGS)
        for heading in rendered:
            self.assertIn(heading, roster)
        positions = [roster.index(h) for h in rendered]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("MX hangar", rendered)
        self.assertIn("Guard canaries awaiting operator review", rendered)

    def test_a_quiet_hangar_renders_no_section(self):
        for label, payload in (
            ("nothing found", {"booked": [], "findings": []}),
            ("unavailable", None),
        ):
            with self.subTest(label):
                out = self.mod.render({"mx_hangar": payload}, self.now)
                self.assertNotIn("## MX hangar", out)

    def test_the_boot_state_carries_the_hangar(self):
        others = [
            name
            for name in dir(self.mod)
            if name.startswith("collect_") and name not in {"collect_state", "collect_mx_hangar"}
        ]
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            root = self._root(tmp, self.now - timedelta(hours=30), with_marker=True)
            for name in others:
                stack.enter_context(mock.patch.object(self.mod, name, return_value=None))
            state = self.mod.collect_state(root, self.now)
        self.assertEqual(state["mx_hangar"]["booked"], ["s1"])


_GATE_CONFIG = """\
default_install_hook_types: [pre-commit, pre-push, post-commit]
repos:
  - repo: local
    hooks:
      - id: gz-check-pre-push
        name: gz check
        entry: uv run gz check
        language: unsupported
        pass_filenames: false
        stages: [pre-push]
"""


class TestUndeliveredHooksReachSessionStart(unittest.TestCase):
    """A clone with no hooks says so at session start, before the first commit (GHI #1330).

    On 2026-11-19 a clone with no hook files oriented clean, passed `gz check --full`
    under safe mode, and committed unhooked; only the push blocked. Operator ruling,
    by selection: session-start orientation reports undelivered hooks.
    """

    @override
    def setUp(self):
        self.mod = _load_orientation_module()
        self.now = datetime(2026, 11, 19, 12, 0, 0, tzinfo=UTC)

    def _worktree(self, tmp: str, *, hooked: bool) -> Path:
        root = Path(tmp)
        hooks = root / ".git" / "hooks"
        hooks.mkdir(parents=True)
        (root / ".pre-commit-config.yaml").write_text(_GATE_CONFIG, encoding="utf-8")
        if hooked:
            for hook_type in ("pre-commit", "pre-push"):
                (hooks / hook_type).write_text("# installed by pre-commit\n", encoding="utf-8")
        return root

    def test_an_unhooked_clone_names_every_missing_gate_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            found = self.mod.collect_hook_delivery(self._worktree(tmp, hooked=False))
        self.assertIsNotNone(found)
        joined = "\n".join(found or [])
        self.assertIn("'pre-commit' hook is not delivered", joined)
        self.assertIn("'pre-push' hook is not delivered", joined)
        self.assertIn("uv tool install pre-commit", joined)

    def test_a_missing_recording_hook_is_reported_too(self):
        """The commit-locus recorder records nothing while absent, so it is named as well."""
        with tempfile.TemporaryDirectory() as tmp:
            found = self.mod.collect_hook_delivery(self._worktree(tmp, hooked=True))
        self.assertTrue(any("'post-commit' hook is not delivered" in line for line in found or []))
        self.assertFalse(any(line.startswith("[advisory]") for line in found or []))

    def test_a_fully_hooked_clone_reports_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._worktree(tmp, hooked=True)
            (root / ".pre-commit-config.yaml").write_text(
                _GATE_CONFIG.replace(", post-commit", ""), encoding="utf-8"
            )
            self.assertEqual(self.mod.collect_hook_delivery(root), [])

    def test_the_section_names_each_missing_hook(self):
        out = self.mod.render({"hook_delivery": ["'pre-push' hook is not delivered"]}, self.now)
        self.assertIn("## Hooks not delivered", out)
        self.assertIn("'pre-push' hook is not delivered", out)
        rendered = [line[3:] for line in out.splitlines() if line.startswith("## ")]
        self.assertIn("Hooks not delivered", self.mod.SECTION_HEADINGS)
        positions = [list(self.mod.SECTION_HEADINGS).index(h) for h in rendered]
        self.assertEqual(positions, sorted(positions))

    def test_nothing_missing_renders_no_section(self):
        for label, payload in (("delivered", []), ("unavailable", None)):
            with self.subTest(label):
                out = self.mod.render({"hook_delivery": payload}, self.now)
                self.assertNotIn("## Hooks not delivered", out)

    def test_a_failure_degrades_to_silence(self):
        target = "gzkit.governance.trust_audits.session_green_gate.audit_session_green_gate"
        with mock.patch(target, side_effect=OSError("disk")):
            self.assertIsNone(self.mod.collect_hook_delivery(Path("/repo")))

    def test_the_boot_state_carries_the_hook_reading(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            root = self._worktree(tmp, hooked=False)
            for name in dir(self.mod):
                if name.startswith("collect_") and name not in {
                    "collect_state",
                    "collect_hook_delivery",
                }:
                    stack.enter_context(mock.patch.object(self.mod, name, return_value=None))
            state = self.mod.collect_state(root, self.now)
        self.assertTrue(state["hook_delivery"])
