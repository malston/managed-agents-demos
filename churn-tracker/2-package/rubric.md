# Churn brief rubric

Written by the business owner (customer success lead). Engineering passes this
file to the Managed Agents outcome grader unchanged, so it is also the quality
gate in production. Keep each criterion checkable from the files alone.

The deliverables are the files `/mnt/session/outputs/brief-<account_id>.md`,
one for every account in `/mnt/session/uploads/flagged.json`.

1. **One brief per flagged account.** Every account ID in flagged.json has a
   brief file, and there are no briefs for other accounts.
2. **Format.** Each brief has the title line, the renewal line, and the three
   sections in order: What changed, Why, Next step this week.
3. **Numbers are right.** Every number in What changed (active users, ticket
   counts, dates, ARR) matches the input files. Re-check at least the active
   user numbers against usage_weekly.csv.
4. **Trigger backed by two sources.** Why names one likely trigger and cites
   at least two different sources ([usage], [ticket ...], [note ...]). Each
   cited ticket ID or note date exists in the input files.
5. **Guesses are labeled.** If the inputs can't confirm the trigger, the brief
   says it is a guess.
6. **One concrete next step.** Next step this week names one action, the
   person or role to contact, and what to bring. "Follow up" alone fails.
7. **Short and plain.** Each brief is under 200 words and uses plain language.
