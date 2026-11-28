# Stage 2. Package

**Owner: the business team.** This folder is the handoff artifact: a Skill
plus a rubric, with sample inputs and one good example. Both the Skill and the
rubric move between Claude and Managed Agents without a rewrite.

| File | Becomes in production |
|---|---|
| [`churn-brief/SKILL.md`](churn-brief/SKILL.md) | A custom Skill attached to the agent |
| [`churn-brief/examples/brief-A001.md`](churn-brief/examples/brief-A001.md) | Part of the Skill, shows the target length and tone |
| [`rubric.md`](rubric.md) | The outcome rubric the grader checks every run against |
| [`sample-inputs/`](sample-inputs/) | Test data for the quality gate (synthetic here) |
| [`HANDOFF.md`](HANDOFF.md) | What Engineering reads at the intake gate |

The business owner keeps owning the Skill and the rubric after handoff. To
change how briefs read, edit these files and ask Engineering to promote a new
agent version.
