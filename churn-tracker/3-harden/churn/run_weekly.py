"""Weekly: brief every flagged account. This is the agent part.

Reads out/flagged.json from the nightly score, mounts it with the four exports,
and starts one session. On the hosted paths the session starts with an outcome:
the business owner's rubric from ../2-package/rubric.md goes to a separate
grader, and the agent revises until every brief passes or it runs out of tries.

    python -m churn.run_weekly [--data DIR] [--max-iterations 3] [--budget-usd 10]

Exit code 0 means every brief passed the rubric. Anything else should page the
engineering owner (see ../4-run/RUNBOOK.md).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from churn import OUT_DIR, RUBRIC, SAMPLE_INPUTS, STATE_FILE
from churn.cma import client, download_outputs, is_self_hosted, run_until_idle

INPUTS = ["accounts.csv", "usage_weekly.csv", "tickets.csv", "crm_notes.csv"]
TASK = (
    "Write a churn risk brief for every account in /mnt/session/uploads/flagged.json, "
    "following the churn-brief skill. Save each one as /mnt/session/outputs/brief-<account_id>.md."
)


def hosted_session(c: Any, state: dict[str, Any], data: Path, flagged: Path, budget_usd: int) -> str:
    resources = []
    for path in [flagged, *(data / name for name in INPUTS)]:
        f = c.files.upload(file=path)
        resources.append({"type": "file", "file_id": f.id, "mount_path": f"/{path.name}"})
    session = c.beta.sessions.create(
        # Pinned version: edits to the agent don't reach this run until someone promotes them.
        agent={"type": "agent", "id": state["agent_id"], "version": state["agent_version"]},
        environment_id=state["environment_id"],
        title=f"Churn briefs {date.today().isoformat()}",
        resources=resources,
        budget={"type": "limit", "max_list_cost": {"amount": str(budget_usd * 100), "currency": "USD"}},
    )
    return str(session.id)


def self_hosted_kickoff(data: Path, flagged: Path) -> dict[str, Any]:
    """Path C: no Files API, so the inputs travel in the message as text."""
    parts = [f"## {p.name}\n\n{p.read_text()}" for p in [flagged, *(data / n for n in INPUTS)]]
    text = (
        "The inputs below would normally be mounted in /mnt/session/uploads/. Save each one there "
        "first with the write tool, exactly as given, then do the task. Reply with every brief in "
        "full as your final message.\n\n" + TASK + "\n\n" + "\n\n".join(parts)
    )
    return {"type": "user.message", "content": [{"type": "text", "text": text}]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=SAMPLE_INPUTS, help="folder with the four CSV exports")
    parser.add_argument("--flagged", type=Path, default=OUT_DIR / "flagged.json")
    parser.add_argument("--max-iterations", type=int, default=3, help="grader passes (default 3, max 20)")
    parser.add_argument("--budget-usd", type=int, default=10, help="hard cap for this run at list price")
    args = parser.parse_args()

    if not STATE_FILE.exists():
        sys.exit("Run `python -m churn.setup_agent` first.")
    if not args.flagged.exists():
        sys.exit(f"{args.flagged} not found. Run `python -m churn.score` first.")
    if not json.loads(args.flagged.read_text()):
        print("No accounts flagged this week. Nothing to brief.")
        return

    state = json.loads(STATE_FILE.read_text())
    c = client()
    out = OUT_DIR / "briefs" / date.today().isoformat()

    if is_self_hosted():
        session = c.beta.sessions.create(
            agent={"type": "agent", "id": state["agent_id"], "version": state["agent_version"]},
            environment_id=state["environment_id"],
            title=f"Churn briefs {date.today().isoformat()}",
        )
        result = run_until_idle(c, session.id, self_hosted_kickoff(args.data, args.flagged))
        out.mkdir(parents=True, exist_ok=True)
        (out / "briefs.md").write_text("\n\n".join(result.summary) + "\n")
        print(f"Saved {out / 'briefs.md'}. No grader on this path; review before sending.")
        sys.exit(0 if result.stop_reason == "end_turn" else 1)

    session_id = hosted_session(c, state, args.data, args.flagged, args.budget_usd)
    print(f"Session {session_id}")
    kickoff = {
        "type": "user.define_outcome",
        "description": TASK,
        "rubric": {"type": "text", "content": RUBRIC.read_text()},
        "max_iterations": args.max_iterations,
    }
    result = run_until_idle(c, session_id, kickoff)

    saved = download_outputs(c, session_id, out)
    print(f"\nStopped: {result.stop_reason}. Grader: {', '.join(result.outcome_results) or 'no result'}")
    print(f"Saved {len(saved)} files to {out}")
    if result.denied_approvals:
        print(f"Denied {result.denied_approvals} tool calls that needed approval. Check the tool policy.")

    passed = bool(result.outcome_results) and result.outcome_results[-1] == "satisfied"
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
