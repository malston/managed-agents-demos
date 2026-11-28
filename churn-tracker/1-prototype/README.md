# Stage 1. Prototype

**Owner: the business team** (here, a customer success lead). No code.

The goal is to prove the job works by hand, in tools the team already has, and
to write down what "good" looks like while doing it.

## Steps

1. **Pull the data once.** Export accounts, weekly usage, tickets and CRM notes
   as CSV. The four files in [`../2-package/sample-inputs/`](../2-package/sample-inputs/)
   show the shape (they're synthetic).
2. **Start in Claude or Claude Code.** In a Claude project (Enterprise plan),
   attach the CSVs and ask for a brief on one account. In Claude Code, put the
   CSVs in a folder and ask the same thing. Use [`prompt.md`](prompt.md) as a
   starting point.
3. **Turn what works into a Skill.** Once the briefs look right, ask Claude to
   write the instructions as a Skill. Save it as
   [`../2-package/churn-brief/SKILL.md`](../2-package/churn-brief/SKILL.md).
   Upload it to Claude and run it on three or four more accounts.
4. **Keep a log.** Note what went wrong and how you fixed the instructions in
   [`prototype-log.md`](prototype-log.md). Those notes become the rubric.
5. **Mark one brief as good.** Save it next to the Skill in `examples/`.

## When to move on

- The Skill produces briefs you'd send to an account manager without edits,
  on at least five accounts.
- You can say in a numbered list what makes a brief good. That list is the
  rubric in stage 2.

## What not to build here

No scheduling, no connectors to live systems, no automation. Custom Skills
don't sync between Claude, Claude Code and the Claude Platform, so Engineering
uploads the same `SKILL.md` again in stage 3. That's expected.
