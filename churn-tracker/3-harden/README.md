# Stage 3. Harden

**Owner: Engineering.** Turns the handoff package into a versioned job with
scoped tools, a budget and tests. The business team's files in
[`../2-package`](../2-package/) are read in place, never copied.

## Two parts, two tools

| Part | Runs | Built as | Why |
|---|---|---|---|
| [`churn/score.py`](churn/score.py) | Nightly | **Workflow**: code computes signals, one Claude Haiku call per account on Bedrock | Fixed steps, every account, cost per account matters |
| [`churn/run_weekly.py`](churn/run_weekly.py) | Weekly | **Agent** on Managed Agents, graded by the rubric | Each account needs a different path through the sources |

## Setup

```bash
cd churn-tracker
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cd 3-harden
python -m churn.score --dry-run --as-of 2026-11-23   # no credentials needed
python -m unittest discover ../tests                  # offline tests
```

Then pick a path for the agent. Same code, different client:

| Path | Set | Data processor | Notes |
|---|---|---|---|
| A. Claude Platform on AWS | `CMA_PLATFORM=aws`, `AWS_REGION`, `ANTHROPIC_AWS_WORKSPACE_ID` | Anthropic, on AWS | AWS Marketplace bill, IAM, PrivateLink |
| B. Claude API | `ANTHROPIC_API_KEY` | Anthropic | Anthropic invoice |
| C. Self-hosted on Bedrock | `CMA_SELF_HOSTED_URL`, `CMA_SELF_HOSTED_API_KEY` | AWS (Bedrock) only | Private beta. No Files API, no Skills API confirmed, no grader confirmed |

```bash
python -m churn.setup_agent            # uploads the Skill, creates environment and agent
python -m churn.score                  # nightly, needs AWS credentials for Bedrock
python -m churn.run_weekly             # weekly, exit 0 only if every brief passed the rubric
```

## What Engineering added on top of the package

- **Tools scoped down.** Agent toolset only, web search and fetch off, `auto`
  permission policy. Any call the server pauses on is denied, because nobody
  is there to answer it. See [`churn/setup_agent.py`](churn/setup_agent.py).
- **No network.** The cloud environment has limited networking with package
  managers off. The agent reads mounted files only.
- **Budget per run.** `--budget-usd` sets a hard cap on the session.
- **Pinned versions.** Each run uses the agent version in `.agent.json`.
  `setup_agent --update` creates a new version, and production moves to it
  only when someone changes the pinned version. That's the launch gate.
- **Rubric as the test.** The outcome grader runs the business owner's rubric
  on every run. A run that doesn't end `satisfied` exits non-zero.
- **Offline tests.** [`../tests`](../tests/) check the signals, the flag list
  and that the package files are present.

## Review gates

Fill in [`GATES.md`](GATES.md) as the job moves from intake to launch.
