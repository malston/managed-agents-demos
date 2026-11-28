# Runbook: weekly churn briefs

Engineering owner: _name_ · Business owner: _name_ · Budget per run: $10

| What you see | Likely cause | What to do |
|---|---|---|
| Grader ended `needs_revision` or `max_iterations_reached` | Briefs keep failing one rubric criterion | Read the grader explanation in the log. If the rubric is too strict, the business owner edits `rubric.md`. If the agent misreads data, fix the Skill and promote a new version |
| Grader ended `failed` | The rubric doesn't fit what the agent produced, often a missing input | Check that all five input files were mounted. Look for `ERROR.md` in the outputs |
| Stop reason is a budget stop | Too many flagged accounts or too many revisions | Lower `TOP_N` or raise `--budget-usd` with Finance's OK |
| Denied approvals above zero | The `auto` policy paused on a tool call | Find the call in the log. Allow it on purpose in the agent's tool config, or leave it denied |
| `No accounts flagged` | Nightly score found nothing, or it didn't run | Check the nightly job's last run and `out/scores.json` |
| Run never finishes | A tool call is waiting for approval | Shouldn't happen: the runner denies pauses. Check the runner is the current version |

## Promoting a new agent version

1. `python -m churn.setup_agent --update` creates the new version.
2. Run `python -m churn.run_weekly` against the sample inputs with the new
   version pinned in a copy of `.agent.json`.
3. Business owner reads the briefs. If good, set `agent_version` in
   `.agent.json` to the new version and commit.
