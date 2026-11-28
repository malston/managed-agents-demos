---
name: churn-brief
description: Write a one-page churn risk brief for one customer account from its usage, support tickets and CRM notes. Use when asked why an account is at risk of churning or what the account manager should do next.
---

# Churn risk brief

Written by the customer success lead during the prototype stage. Engineering
uses this file as-is in Claude Managed Agents. Change it here, not in code.

## Inputs

For each account you get:

- `accounts.csv`: plan, ARR, seats, renewal date, owning CSM team
- `usage_weekly.csv`: active users per week, oldest week first
- `tickets.csv`: support tickets with severity and status
- `crm_notes.csv`: notes from account managers
- `flagged.json`: the accounts to brief, with the risk level and one-line
  reason from the nightly scoring job

## How to work

1. Read every source for the account before writing. Don't brief from the
   nightly reason alone. It's a starting point.
2. Work out what changed, and when. Compare the last 4 weeks of active users
   with the 4 weeks before. Count open tickets by severity. Note anything in
   the CRM notes about people leaving, competitors, contract terms or budget.
3. Decide the most likely trigger. If two sources point at the same cause,
   say so. If the data can't tell you, say it's a guess.
4. Pick one next step the account manager can do this week. Name who they
   should talk to and what to bring.

## Brief format

Save one file per account as `brief-<account_id>.md`:

```
# <Account name> (<account_id>): <risk level> risk

Renews <date> · ARR $<amount> · CSM <team>

## What changed
Two to four sentences with numbers and dates.

## Why
The likely trigger, with the evidence from at least two sources.
Cite each source like this: [usage], [ticket T101], [note 2026-11-18].

## Next step this week
One action, the person to contact, and what to bring.
```

Keep each brief under 200 words. Use plain language. No jargon about
"health scores" or "signals"; say what the customer did.

## Examples

`examples/brief-A001.md` next to this file is a brief the customer success
lead marked as good. Match its length and tone.
