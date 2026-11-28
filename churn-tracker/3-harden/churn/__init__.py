"""Churn tracker: a nightly scoring workflow on Bedrock feeds a weekly briefing agent.

Engineering owns this package (stage 3). It reads the business team's handoff
package in ../2-package and never copies it, so a change to the Skill or the
rubric there reaches production without a code change.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # churn-tracker/
PACKAGE_DIR = ROOT / "2-package"
SKILL_DIR = PACKAGE_DIR / "churn-brief"
RUBRIC = PACKAGE_DIR / "rubric.md"
SAMPLE_INPUTS = PACKAGE_DIR / "sample-inputs"
SYSTEM_PROMPT = Path(__file__).resolve().parent / "system-prompt.md"
OUT_DIR = ROOT / "out"
STATE_FILE = ROOT / "3-harden" / ".agent.json"  # IDs from setup_agent, git-ignored

# Nightly scoring: high volume, fixed steps, so the small model.
SCORING_MODEL_BEDROCK = "anthropic.claude-haiku-5-5"  # Claude in Amazon Bedrock (bedrock-mantle)
# Weekly briefs: open-ended reading across sources, so the larger model.
AGENT_MODEL = "claude-sonnet-5-5"  # Claude API, Claude Platform on AWS, self-hosted CMA

TOP_N = 20  # accounts briefed each week
