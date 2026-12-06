---
description: Prepare a batch of job applications for one of Hamza's two profiles (engineer or tech) with one-click WhatsApp links and Gmail drafts for approval
argument-hint: "<number of applications> <engineer|tech> [scope, e.g. Djibouti | remote | Ethiopia] [optional field]"
---

Prepare job applications for Hamza. Arguments: $ARGUMENTS

Hamza has two profiles, each with its own portfolio, CV and agent:

| Track | Agent | Portfolio | CV PDFs | Default scope |
|---|---|---|---|---|
| `engineer` (civil engineering, site, BoQ/métré, design, BTP teaching) | `job-applicant-engineer` | https://ingenieurhamza.vercel.app (repo `ThegreatHamza/MyCivilPortfolio`) | `cv/Hamza-Mohamed-Mahamoud-CV-FR.pdf`, `-EN.pdf` | Djibouti only |
| `tech` (web developer, AI agents, automation) | `job-applicant-tech` | https://hamza-mahamoud.vercel.app (repo `ThegreatHamza/portfo`) | `cv/Hamza-Mohamed-Mahamoud-CV-Dev-EN.pdf`, `-Dev-FR.pdf` | Djibouti + fully remote roles open to Djibouti |

1. Read the number, the track and the scope from the arguments.
   - No number → ask Hamza "How many applications should I prepare?" before doing anything else.
   - No track → ask "Engineer jobs, tech jobs, or both?" ("both" = run both agents, each with the number given).
   - No scope → use the track's default scope above. Go further only if the arguments name the place.
2. Delegate to the track's agent with the number, the scope, any field preference and today's date. Tell it to
   check the skills listed in its session and load the relevant ones first.
3. When it returns, check its output yourself: open `APPROVE.md` (`candidatures/` for engineer,
   `candidatures-tech/` for tech), confirm every WhatsApp link has a number with country code and a filled
   message, every email item has a Gmail draft (or a mailto link), no message contains placeholders, and every
   CV and portfolio link belongs to the right track.
4. Give Hamza the short report and the path to `APPROVE.md` / `approve.html`.
5. Email items: Hamza opens the Gmail draft and presses Send. If he instead says "approved #N", send exactly
   that message with the Gmail tool (same recipient, subject, body and CV attachment), then delete the draft so
   it is not sent twice, and set its status to `sent` in `revenue/applications.csv`. For WhatsApp items, Hamza
   sends them himself; mark them `sent` when he confirms.
6. Commit and push the batch folder and `revenue/applications.csv`.
