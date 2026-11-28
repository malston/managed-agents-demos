# Churn tracker: from prototype to production

A worked example of the path a knowledge worker's prototype takes to become a
job Engineering runs unattended on Claude Managed Agents. Each folder is one
stage, owned by one team.

| Stage | Folder | Owner | What comes out |
|---|---|---|---|
| 1. Prototype | [`1-prototype`](1-prototype/) | Business team | A Skill that works by hand in Claude or Claude Code |
| 2. Package | [`2-package`](2-package/) | Business team | **The handoff: the Skill plus a rubric**, sample inputs, one good example |
| 3. Harden | [`3-harden`](3-harden/) | Engineering | Versioned agent, scoped tools, budget, tests, review gates |
| 4. Run unattended | [`4-run`](4-run/) | Engineering | Schedule, alerts, runbook |

## The job

Every night, score every customer account for churn risk. Every Monday, write
a one-page brief for each at-risk account: what changed, why, and one thing
the account manager should do this week.

It splits into two parts, built two different ways on purpose:

```
 nightly                                    weekly
 ┌──────────────────────────────┐           ┌─────────────────────────────────────────┐
 │ WORKFLOW on Amazon Bedrock   │ flagged   │ AGENT on Claude Managed Agents          │
 │ code computes signals        │ ────────▶ │ reads CRM notes, tickets, usage         │
 │ Claude Haiku: risk + reason  │  .json    │ writes one brief per account (Skill)    │
 │ every account, fixed steps   │           │ outcome grader checks briefs vs rubric  │
 └──────────────────────────────┘           └─────────────────────────────────────────┘
```

Scoring has fixed steps and runs on every account, so cost per account matters
and a workflow wins. The briefs need a different path through the sources for
each account, and a good brief is worth a few dollars, so that part earns an agent.

## Where it runs

The nightly score always runs on Bedrock. The weekly agent runs on one of
three paths, chosen at the intake gate from the data class:

- **Path A, Claude Platform on AWS.** Hosted, billed through AWS Marketplace.
- **Path B, Claude API.** Hosted, billed by Anthropic.
- **Path C, self-hosted Managed Agents on Bedrock.** For regulated data. Private
  beta. No Files API, and Skills and outcomes aren't confirmed there, so the
  code sends inputs in the message, puts the Skill in the system prompt and
  skips the grader.

## Try it without credentials

```bash
cd churn-tracker/3-harden
python -m churn.score --dry-run --as-of 2026-11-23
cd .. && python -m unittest discover tests
```

All sample data is synthetic. API shapes were checked against the Managed
Agents docs on 2026-11-28. Managed Agents is in beta, so check the linked
pages before relying on a detail.
