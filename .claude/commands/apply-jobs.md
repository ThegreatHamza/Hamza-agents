---
description: Prepare a batch of job applications (Djibouti by default) with one-click WhatsApp links and Gmail drafts for approval
argument-hint: "<number of applications> [scope, e.g. Djibouti | Ethiopia | remote] [optional field]"
---

Prepare job applications for Hamza. Arguments: $ARGUMENTS

1. Read the number of applications and the scope from the arguments.
   - No number → ask Hamza "How many applications should I prepare?" before doing anything else.
   - No scope → Djibouti only. Look outside Djibouti only if the arguments name another place.
2. Delegate to the `job-applicant` agent with the number, the scope, any field preference, and today's date.
3. When it returns, check its output yourself: open `APPROVE.md`, confirm every WhatsApp link has a
   number with country code and a filled message, every email item has a Gmail draft (or a mailto link),
   and no message contains placeholders.
4. Give Hamza the short report and the path to `APPROVE.md` / `approve.html`.
5. Email items: Hamza opens the Gmail draft and presses Send. If he instead says "approved #N", send
   exactly that message with the Gmail tool (same recipient, subject, body and CV attachment), then delete
   the draft so it is not sent twice, and set its status to `sent` in `revenue/applications.csv`. For WhatsApp items, Hamza sends them himself;
   mark them `sent` when he confirms.
6. Commit and push the batch folder and `revenue/applications.csv`.
