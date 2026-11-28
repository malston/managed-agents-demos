# Review gates: weekly churn briefs

Keep these light so business teams don't route around them. Each gate has one
output that the next stage depends on.

## 1. Intake

Signed by Security and Engineering. Output: **hosting path**.

- [ ] Data class for every source in [`../2-package/HANDOFF.md`](../2-package/HANDOFF.md)
- [ ] Any regulated data? If yes, Path C (self-hosted on Bedrock)
- [ ] Systems touched, read-only confirmed
- [ ] Who reads the briefs, and where they'll be delivered
- Hosting path chosen: ______

## 2. Design

Signed by Engineering. Output: **agent definition in git**.

- [ ] Tool list: agent toolset only, web off
- [ ] Permission policy set on purpose (`auto`; pauses denied by the runner)
- [ ] Environment networking: limited, no package managers
- [ ] Secrets: none in the sandbox. Exports arrive as mounted files
- [ ] Budget per run agreed: $______

## 3. Quality

Signed by the business owner. Output: **signed-off rubric**.

- [ ] [`../2-package/rubric.md`](../2-package/rubric.md) passes on the sample inputs
- [ ] Business owner read three agent briefs and would send them unedited
- [ ] Failure cases tried: empty flagged list, missing export, account with no notes

## 4. Launch

Signed by Engineering and Finance. Output: **pinned agent version**.

- [ ] Agent version pinned in `.agent.json`: v____
- [ ] Schedule set (see [`../4-run`](../4-run/))
- [ ] Alert on non-zero exit routes to the engineering owner
- [ ] Runbook reviewed: [`../4-run/RUNBOOK.md`](../4-run/RUNBOOK.md)
- [ ] Monthly cost estimate agreed with Finance: $______
