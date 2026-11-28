"""Nightly: score every account for churn risk. A workflow, not an agent.

Code computes the signals. One Claude Haiku call per account on Amazon Bedrock
turns them into a risk level and a one-line reason, with structured output so
the result always parses. The steps never change, so there's no agent loop.

    python -m churn.score [--data DIR] [--as-of 2026-11-23] [--dry-run]

--dry-run skips Bedrock and scores with a simple rule, for tests and demos.
For very large account lists, Bedrock batch inference (CreateModelInvocationJob)
is cheaper than one call at a time. The Claude Message Batches API isn't
offered on Bedrock.
"""

from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

from churn import OUT_DIR, SAMPLE_INPUTS, SCORING_MODEL_BEDROCK, TOP_N
from churn.features import AccountSignals, load_signals, pick_flagged

SYSTEM = """You score B2B customer accounts for churn risk from signals that code
already computed. Use only the numbers given.

high: a clear sign the customer is leaving or the renewal is in danger, such as
a large usage drop, unresolved sev1 issues, or notes about a competitor, a
champion leaving, or contract exit questions.
medium: one worrying sign, or several small ones.
low: nothing worrying.

The reason is one plain sentence a customer success manager can act on."""

SCHEMA = {
    "type": "object",
    "properties": {
        "risk": {"type": "string", "enum": ["high", "medium", "low"]},
        "reason": {"type": "string"},
    },
    "required": ["risk", "reason"],
    "additionalProperties": False,
}


def score_with_rule(s: AccountSignals) -> dict[str, str]:
    """No-model fallback used by --dry-run and the tests."""
    if s.usage_change_pct <= -20 or s.open_sev1 > 0:
        return {"risk": "high", "reason": "Large usage drop or an open sev1 ticket."}
    if s.usage_change_pct <= -10 or s.open_sev2 >= 2 or s.tickets_last_30d >= 3:
        return {"risk": "medium", "reason": "Usage slipping or several recent tickets."}
    return {"risk": "low", "reason": "No warning signs in the last 4 weeks."}


def score_with_claude(client: Any, s: AccountSignals) -> dict[str, str]:
    response = client.messages.create(
        model=SCORING_MODEL_BEDROCK,
        max_tokens=1000,
        system=SYSTEM,
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": json.dumps(s.to_dict())}],
    )
    if response.stop_reason == "refusal":
        return {"risk": "medium", "reason": "Model declined to score; review by hand."}
    text = next(b.text for b in response.content if b.type == "text")
    result: dict[str, str] = json.loads(text)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", default=str(SAMPLE_INPUTS), help="folder with the four CSV exports")
    parser.add_argument("--as-of", default=date.today().isoformat(), help="date to score from (YYYY-MM-DD)")
    parser.add_argument("--region", default=os.environ.get("AWS_REGION", "us-east-1"))
    parser.add_argument("--top", type=int, default=TOP_N, help="how many accounts to flag for briefs")
    parser.add_argument("--dry-run", action="store_true", help="score with a rule, no model calls")
    args = parser.parse_args()

    signals = load_signals(Path(args.data), date.fromisoformat(args.as_of))

    if args.dry_run:
        results = [score_with_rule(s) for s in signals]
    else:
        from anthropic import AnthropicBedrockMantle

        # Credentials come from the AWS default chain (profile, SSO, role).
        client = AnthropicBedrockMantle(aws_region=args.region)
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda s: score_with_claude(client, s), signals))

    scores = [{**s.to_dict(), **r} for s, r in zip(signals, results)]
    flagged = pick_flagged(scores, args.top)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "scores.json").write_text(json.dumps(scores, indent=2) + "\n")
    (OUT_DIR / "flagged.json").write_text(json.dumps(flagged, indent=2) + "\n")

    for s in scores:
        print(f'{s["account_id"]} {s["name"]:<16} {s["risk"]:<6} {s["reason"]}')
    print(f"\nFlagged {len(flagged)} of {len(scores)} accounts. Wrote {OUT_DIR / 'flagged.json'}")


if __name__ == "__main__":
    main()
