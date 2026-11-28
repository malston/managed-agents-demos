# Handoff: weekly churn briefs

The business team fills this in at the end of stage 2. Engineering reads it at
the intake gate. Everything Engineering needs to rebuild the job sits in this
folder, so nobody has to dig through a chat history.

## The job

| | |
|---|---|
| What it does | Every Monday, write a one-page brief for each account the nightly score flags as at risk |
| Who reads the result | Account managers, through their CSM team lead |
| Business owner | _Name, customer success lead_ |
| How often | Weekly, Monday 6 AM local time, before the CSM stand-up |
| What happens today | A CSM lead spends half a day pulling the same data by hand |

## What's in the package

| File | What it is | Who owns it |
|---|---|---|
| [`churn-brief/SKILL.md`](churn-brief/SKILL.md) | The instructions Claude followed in the prototype | Business owner |
| [`churn-brief/examples/brief-A001.md`](churn-brief/examples/brief-A001.md) | A brief the business owner marked as good | Business owner |
| [`rubric.md`](rubric.md) | How to tell a good brief from a bad one. Becomes the outcome grader | Business owner |
| [`sample-inputs/`](sample-inputs/) | The four exports used in the prototype (synthetic here) | Business owner |

## Data sources

Fill in one row per system. Security uses this to pick the hosting mode.

| Source | System | How the prototype got it | Data class | Personal data? |
|---|---|---|---|---|
| Accounts | CRM | CSV export | Confidential | Business contacts |
| Weekly usage | Product analytics | CSV export | Confidential | No |
| Tickets | Support desk | CSV export | Confidential | Ticket text may hold names |
| CRM notes | CRM | CSV export | Confidential | Names of customer staff |

If any source holds regulated data (health, card, financial account records),
say so here. That moves the job to self-hosted Managed Agents on Bedrock.

## Tools the job needs

- Read the four sources. No writes to any system.
- No web access.
- Write the briefs as files. Delivery (email, Slack, CRM task) is a later step.

## What we learned in the prototype

- The nightly one-line reason was wrong for 1 of 4 accounts we checked by hand.
  The brief has to read the raw sources, not trust the score.
- Briefs over 200 words didn't get read.
- The best briefs tied two sources together (for example a usage drop plus a
  CRM note about a competitor).

## Sign-off

- [ ] Business owner: rubric matches what "good" means to us
- [ ] Business owner: example brief attached
- [ ] Engineering: package received, intake gate booked
