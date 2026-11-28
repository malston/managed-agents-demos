# Stage 4. Run unattended

**Owner: Engineering.** Something starts the jobs on a schedule, and alerts,
budgets and traces watch them.

## Schedules

| Job | When | How to start it |
|---|---|---|
| `python -m churn.score` | Every night, 1 AM | Your scheduler. It's plain code plus Bedrock calls |
| `python -m churn.run_weekly` | Monday, 6 AM local | Your scheduler today, see below |

Both jobs read and write files, so they need somewhere to run with the
exports and `out/` on disk: a Kubernetes CronJob ([`k8s-cronjob.yaml`](k8s-cronjob.yaml)),
an ECS scheduled task, or a CI schedule.

### Why not a Managed Agents scheduled deployment yet?

Hosted Managed Agents can run an agent on a cron schedule by itself
(`client.beta.deployments.create` with `schedule`, `initial_events` and
`budget`). The catch for this job is the input: the flagged list changes every
night, and the docs don't yet show how a deployment attaches new files on each
run. Two ways to get there:

1. Give the agent read access to the sources through an MCP server (CRM,
   support desk, analytics) and let it pull the flagged list itself. Then the
   deployment's kickoff can be the same `user.define_outcome` with the rubric.
2. Keep the scheduler and `run_weekly.py`. It works on every path, including
   self-hosted, which has no scheduled deployments.

Start with option 2 in the pilot.

## Signals to watch

- **Exit code.** `run_weekly` exits non-zero unless the grader ends `satisfied`. Alert on it.
- **Denied approvals.** Printed at the end of each run. More than zero means the tool policy needs a look.
- **Cost.** The session's `usage` and `list_cost`, plus Bedrock spend for the nightly score.
- **Traces.** Send Managed Agents OpenTelemetry traces (beta) to your collector.

See [`RUNBOOK.md`](RUNBOOK.md) for what to do when one fires.
