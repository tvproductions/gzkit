"""``gz mx rts new``, ``carry`` and ``bind``: the minting's act 4, task 3.

Contract § Rulings of 2026-12-10, *Act 4's design*: `gz mx rts new` writes the next
`RTS-nnnn-<slug>` with its why, its specification and the packages it carries
(decisions 2 and 3); `gz mx rts carry` adds packages, add-only, refusing a package the
store does not hold, one carried by another RTS not closed, and a closed RTS (decision 3);
`gz mx rts bind` books `mx_session_bound` once, for an open session whose opening cites
no RTS (decision 4), as the operator's act carrying their words (RP-12 rulings 32 and
225). A refusal writes nothing.
"""

import json
import os
import unittest
from pathlib import Path
from typing import Any, override
from unittest.mock import patch

from gzkit.cli import main
from gzkit.dispatch_stamp import STAMP_ID_ENV, STAMP_ROOT_ENV
from gzkit.ledger import Ledger, LedgerEvent
from gzkit.mx import marker
from gzkit.mx.marker import Marker
from gzkit.mx.rts import session_rts
from tests.commands.common import CliRunner, _quick_init
from tests.commands.test_wp_order import _seed_catalog

_CONTRACT = "docs/contract.md"
_LEDGER = Path(".gzkit") / "ledger.jsonl"


def _records() -> list[dict[str, Any]]:
    text = (Path("data") / "catalog" / "return_to_service.json").read_text(encoding="utf-8")
    return json.loads(text)["return_to_service"]


def _rows(event: str) -> list[dict[str, Any]]:
    text = _LEDGER.read_text(encoding="utf-8") if _LEDGER.is_file() else ""
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    return [row for row in rows if row["event"] == event]


def _book(event: str, session_id: str, **fields: object) -> None:
    extra: dict[str, object] = {"session_id": session_id, **fields}
    Ledger(_LEDGER).append(LedgerEvent(event=event, id=session_id, extra=extra))


def _open_session(session_id: str = "s-legacy", rts: str = "") -> None:
    """Seat an open session as `gz mx enter` books it, citing ``rts`` or none."""
    fields: dict[str, object] = {
        "reason": "test",
        "attestor": "g0",
        "inspection_scope": [],
        "mode": "safe",
        "contract": _CONTRACT,
    }
    if rts:
        fields["rts"] = rts
    _book("mx_session_opened", session_id, **fields)
    marker.write(
        Marker(
            session_id=session_id,
            opened_at=_rows("mx_session_opened")[-1]["ts"],
            reason="test",
            attestor="g0",
            level="drydock",
            contract=_CONTRACT,
        ),
        Path.cwd(),
    )


class _RtsCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _seed_catalog()
        Path(_CONTRACT).parent.mkdir(parents=True, exist_ok=True)
        Path(_CONTRACT).write_text("# Contract\n", encoding="utf-8")

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["mx", "rts", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return result.output if code == 0 else " ".join(result.output.split())

    def new(self, slug: str = "harbor", *extra: str, code: int = 0) -> str:
        spec = (
            ()
            if any(flag in extra for flag in ("--check", "--contract"))
            else (
                "--contract",
                _CONTRACT,
            )
        )
        return self.gz(
            "new", "--slug", slug, "--why", "The guards are down.", *spec, *extra, code=code
        )


class TestNew(_RtsCase):
    """Decisions 2 and 3: the next id, its why, its one specification and its packages."""

    def test_new_writes_the_first_number_with_its_contract_and_packages(self):
        self.new("harbor", "--carry", "RP-0001-stamp", "--carry", "WP-0002-resume")
        self.assertEqual(
            _records(),
            [
                {
                    "id": "RTS-0001-harbor",
                    "why": "The guards are down.",
                    "specification": {"contract": _CONTRACT},
                    "packages": ["RP-0001-stamp", "WP-0002-resume"],
                }
            ],
        )

    def test_a_scheduled_check_names_its_level(self):
        self.new("c-check", "--check", "C")
        self.assertEqual(_records()[0]["specification"], {"check": "C"})

    def test_a_contract_and_a_check_together_is_a_usage_error(self):
        self.new("both", "--contract", _CONTRACT, "--check", "D", code=2)
        self.assertEqual(_records(), [])

    def test_json_mode_prints_the_record(self):
        record = json.loads(self.new("harbor", "--json"))
        self.assertEqual(record["id"], "RTS-0001-harbor")

    def test_the_number_passes_every_id_the_ledger_names(self):
        """GHI #1351: a number the ledger names is never minted again."""
        _book("mx_session_opened", "s-old", reason="r", attestor="g0", rts="RTS-0004-gone")
        self.new("harbor")
        self.assertEqual(_records()[0]["id"], "RTS-0005-harbor")

    def test_a_package_the_store_does_not_hold_is_refused_and_nothing_written(self):
        output = self.new("harbor", "--carry", "RP-0009-gone", code=3)
        self.assertIn("RP-0009-gone", output)
        self.assertEqual(_records(), [])

    def test_a_contract_that_is_no_readable_file_is_refused(self):
        self.new("harbor", "--contract", "docs/missing.md", code=3)
        self.assertEqual(_records(), [])

    def test_a_slug_the_form_refuses_is_refused(self):
        self.new("Harbor Pilotage", code=3)
        self.assertEqual(_records(), [])

    def test_a_package_another_open_rts_carries_is_refused(self):
        self.new("first", "--carry", "RP-0001-stamp")
        self.new("second", "--carry", "RP-0001-stamp", code=3)
        self.assertEqual([r["id"] for r in _records()], ["RTS-0001-first"])


class TestCarry(_RtsCase):
    """Decision 3: add-only, a held package, one open RTS at a time, never a closed RTS."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.new("harbor", "--carry", "RP-0001-stamp")

    def test_carry_adds_packages_to_the_record(self):
        self.gz("carry", "RTS-0001-harbor", "WP-0002-resume", "RP-0003-idle")
        self.assertEqual(
            _records()[0]["packages"], ["RP-0001-stamp", "WP-0002-resume", "RP-0003-idle"]
        )

    def test_carry_reads_the_rts_by_its_short_form(self):
        self.gz("carry", "RTS-0001", "RP-0003-idle")
        self.assertIn("RP-0003-idle", _records()[0]["packages"])

    def test_an_unknown_rts_exits_1(self):
        self.gz("carry", "RTS-0009-none", "RP-0003-idle", code=1)

    def test_a_package_already_carried_is_refused(self):
        self.gz("carry", "RTS-0001-harbor", "RP-0001-stamp", code=3)
        self.assertEqual(_records()[0]["packages"], ["RP-0001-stamp"])

    def test_a_package_another_open_rts_carries_is_refused(self):
        self.new("other", "--check", "D")
        output = self.gz("carry", "RTS-0002-other", "RP-0001-stamp", code=3)
        self.assertIn("RTS-0001-harbor", output)

    def test_a_package_a_closed_rts_carried_may_ride_another(self):
        _open_session("s-1", "RTS-0001-harbor")
        _book("mx_session_closed", "s-1", attestor="g0", operator_text="rts", rts="RTS-0001-harbor")
        self.new("other", "--check", "D")
        self.gz("carry", "RTS-0002-other", "RP-0001-stamp")
        self.assertEqual(_records()[1]["packages"], ["RP-0001-stamp"])

    def test_a_closed_rts_carries_nothing_more(self):
        _open_session("s-1", "RTS-0001-harbor")
        _book("mx_session_closed", "s-1", attestor="g0", operator_text="rts", rts="RTS-0001-harbor")
        self.gz("carry", "RTS-0001-harbor", "RP-0003-idle", code=3)
        self.assertEqual(_records()[0]["packages"], ["RP-0001-stamp"])


class TestBind(_RtsCase):
    """Decision 4: one binding, for an open session whose opening cites none."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.new("harbor", "--carry", "RP-0001-stamp")

    def bind(self, rts: str = "RTS-0001-harbor", *extra: str, code: int = 0) -> str:
        words = ("--attestor", "g0", "--operator-text", "bind it")
        return self.gz("bind", rts, *words, *extra, code=code)

    def test_bind_books_the_binding_for_the_open_session(self):
        _open_session()
        self.bind()
        (row,) = _rows("mx_session_bound")
        self.assertEqual(
            (row["session_id"], row["rts"], row["attestor"], row["operator_text"]),
            ("s-legacy", "RTS-0001-harbor", "g0", "bind it"),
        )
        self.assertEqual(session_rts(Ledger(_LEDGER), "s-legacy"), "RTS-0001-harbor")
        held = marker.read(Path.cwd())
        self.assertEqual(held.rts if held else None, "RTS-0001-harbor")

    def test_no_open_session_exits_1_and_books_nothing(self):
        self.bind(code=1)
        self.assertEqual(_rows("mx_session_bound"), [])

    def test_a_second_binding_is_refused(self):
        _open_session()
        self.bind()
        self.bind(code=3)
        self.assertEqual(len(_rows("mx_session_bound")), 1)

    def test_an_opening_that_cites_an_rts_is_refused(self):
        self.new("other", "--check", "D")
        _open_session("s-new", "RTS-0002-other")
        self.bind(code=3)
        self.assertEqual(_rows("mx_session_bound"), [])

    def test_an_rts_that_backs_another_opening_is_refused(self):
        _book("mx_session_opened", "s-gone", reason="r", attestor="g0", rts="RTS-0001-harbor")
        _open_session()
        self.bind(code=3)
        self.assertEqual(_rows("mx_session_bound"), [])

    def test_an_unknown_rts_exits_1(self):
        _open_session()
        self.bind("RTS-0009-none", code=1)

    def test_the_binding_is_the_operators_act(self):
        """RP-12 rulings 32 and 225: blank words exit 1; nothing is booked."""
        _open_session()
        self.gz("bind", "RTS-0001-harbor", "--attestor", "g0", "--operator-text", " ", code=1)
        self.assertEqual(_rows("mx_session_bound"), [])


class TestBindRefusesASubagent(_RtsCase):
    """RP-12 rulings 17 and 32: a call stamped as a subagent's exits 3."""

    def test_a_stamped_call_is_refused(self):
        self.new("harbor")
        _open_session()
        stamp = {STAMP_ROOT_ENV: Path.cwd().resolve().as_posix(), STAMP_ID_ENV: ""}
        with patch.dict(os.environ, stamp):
            output = self.gz(
                "bind", "RTS-0001-harbor", "--attestor", "g0", "--operator-text", "go", code=3
            )
        self.assertIn("subagent", output)
        self.assertEqual(_rows("mx_session_bound"), [])


if __name__ == "__main__":
    unittest.main()
