"""Load the four exports and compute churn signals in plain code.

Everything here is deterministic and costs no tokens. The model only sees the
numbers this module produces, which keeps the nightly score cheap and repeatable.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any

# Notes move slower than usage: a competitor mention two months ago still matters.
NOTES_WINDOW_DAYS = 60


@dataclass
class AccountSignals:
    account_id: str
    name: str
    plan: str
    arr_usd: int
    seats: int
    renewal_date: str
    days_to_renewal: int
    active_users_last_4w: float  # average weekly active users, last 4 weeks
    active_users_prev_4w: float  # average for the 4 weeks before that
    usage_change_pct: float  # negative means fewer users
    seat_utilization_pct: float  # last week's active users / seats
    open_tickets: int
    open_sev1: int
    open_sev2: int
    tickets_last_30d: int
    recent_notes: list[str]  # CRM notes from the last NOTES_WINDOW_DAYS

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def load_signals(data_dir: Path, as_of: date) -> list[AccountSignals]:
    """Read the exports in data_dir and return one AccountSignals per account."""
    usage: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for row in _read(data_dir / "usage_weekly.csv"):
        usage[row["account_id"]].append((row["week_start"], int(row["active_users"])))

    tickets: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in _read(data_dir / "tickets.csv"):
        tickets[row["account_id"]].append(row)

    notes: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in _read(data_dir / "crm_notes.csv"):
        notes[row["account_id"]].append(row)

    signals = []
    for acct in _read(data_dir / "accounts.csv"):
        aid = acct["account_id"]
        weeks = [n for _, n in sorted(usage[aid])]
        last4, prev4 = weeks[-4:], weeks[-8:-4]
        last_avg = sum(last4) / len(last4) if last4 else 0.0
        prev_avg = sum(prev4) / len(prev4) if prev4 else 0.0
        change = (last_avg - prev_avg) / prev_avg * 100 if prev_avg else 0.0
        seats = int(acct["seats"])

        acct_tickets = tickets[aid]
        open_t = [t for t in acct_tickets if t["status"] == "open"]
        recent_t = [t for t in acct_tickets if (as_of - date.fromisoformat(t["opened"])).days <= 30]
        recent_notes = [
            f'{n["date"]}: {n["note"]}'
            for n in notes[aid]
            if (as_of - date.fromisoformat(n["date"])).days <= NOTES_WINDOW_DAYS
        ]

        signals.append(
            AccountSignals(
                account_id=aid,
                name=acct["name"],
                plan=acct["plan"],
                arr_usd=int(acct["arr_usd"]),
                seats=seats,
                renewal_date=acct["renewal_date"],
                days_to_renewal=(date.fromisoformat(acct["renewal_date"]) - as_of).days,
                active_users_last_4w=round(last_avg, 1),
                active_users_prev_4w=round(prev_avg, 1),
                usage_change_pct=round(change, 1),
                seat_utilization_pct=round(weeks[-1] / seats * 100, 1) if weeks and seats else 0.0,
                open_tickets=len(open_t),
                open_sev1=sum(t["severity"] == "sev1" for t in open_t),
                open_sev2=sum(t["severity"] == "sev2" for t in open_t),
                tickets_last_30d=len(recent_t),
                recent_notes=recent_notes,
            )
        )
    return signals


RISK_ORDER = {"high": 0, "medium": 1, "low": 2}


def pick_flagged(scores: list[dict[str, Any]], top_n: int) -> list[dict[str, Any]]:
    """Accounts to brief this week: high, then medium risk, larger ARR first."""
    at_risk = [s for s in scores if s["risk"] in ("high", "medium")]
    at_risk.sort(key=lambda s: (RISK_ORDER[s["risk"]], -s["arr_usd"]))
    return at_risk[:top_n]
