"""Offline tests. No credentials and no model calls.

    cd churn-tracker && python -m unittest discover tests
"""

from __future__ import annotations

import csv
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "3-harden"))

from churn import RUBRIC, SAMPLE_INPUTS, SKILL_DIR, SYSTEM_PROMPT  # noqa: E402
from churn.features import load_signals, pick_flagged  # noqa: E402
from churn.score import score_with_rule  # noqa: E402

AS_OF = date(2026, 11, 23)


class SignalsTest(unittest.TestCase):
    signals = {s.account_id: s for s in load_signals(SAMPLE_INPUTS, AS_OF)}

    def test_every_account_scored(self) -> None:
        self.assertEqual(len(self.signals), 10)

    def test_usage_drop_for_acme(self) -> None:
        a = self.signals["A001"]
        self.assertEqual(a.active_users_prev_4w, 371.2)  # 380, 375, 370, 360
        self.assertEqual(a.active_users_last_4w, 262.5)  # 320, 280, 240, 210
        self.assertEqual(a.usage_change_pct, -29.3)

    def test_open_tickets(self) -> None:
        self.assertEqual(self.signals["A007"].open_sev1, 1)
        self.assertEqual(self.signals["A008"].open_sev2, 3)

    def test_recent_notes_only(self) -> None:
        notes = self.signals["A001"].recent_notes
        self.assertEqual(len(notes), 2)  # 2026-10-20 and 2026-11-18, both inside 60 days
        self.assertEqual(self.signals["A009"].recent_notes, ["2026-10-25: Owner said the team is shrinking."])

    def test_old_notes_dropped(self) -> None:
        later = {s.account_id: s for s in load_signals(SAMPLE_INPUTS, date(2027, 3, 1))}
        self.assertEqual(later["A001"].recent_notes, [])


class FlaggingTest(unittest.TestCase):
    def test_high_risk_first_then_by_arr(self) -> None:
        signals = load_signals(SAMPLE_INPUTS, AS_OF)
        scores = [{**s.to_dict(), **score_with_rule(s)} for s in signals]
        flagged = pick_flagged(scores, top_n=20)
        ids = [f["account_id"] for f in flagged]
        self.assertEqual(ids[:3], ["A001", "A007", "A003"])  # high risk, by ARR
        self.assertNotIn("A006", ids)  # growing account

    def test_top_n_caps_the_list(self) -> None:
        signals = load_signals(SAMPLE_INPUTS, AS_OF)
        scores = [{**s.to_dict(), **score_with_rule(s)} for s in signals]
        self.assertEqual(len(pick_flagged(scores, top_n=2)), 2)


class PackageTest(unittest.TestCase):
    """The handoff package must be complete before Engineering can build on it."""

    def test_skill_has_frontmatter(self) -> None:
        text = (SKILL_DIR / "SKILL.md").read_text()
        self.assertTrue(text.startswith("---\nname: churn-brief\n"))
        self.assertIn("\ndescription: ", text.split("---")[1])

    def test_example_and_rubric_present(self) -> None:
        self.assertTrue((SKILL_DIR / "examples" / "brief-A001.md").exists())
        self.assertIn("One brief per flagged account", RUBRIC.read_text())
        self.assertTrue(SYSTEM_PROMPT.exists())

    def test_example_brief_cites_real_sources(self) -> None:
        brief = (SKILL_DIR / "examples" / "brief-A001.md").read_text()
        with (SAMPLE_INPUTS / "tickets.csv").open() as f:
            ticket_ids = {r["ticket_id"] for r in csv.DictReader(f)}
        for tid in ("T101", "T102"):
            self.assertIn(f"[ticket {tid}]", brief)
            self.assertIn(tid, ticket_ids)


if __name__ == "__main__":
    unittest.main()
