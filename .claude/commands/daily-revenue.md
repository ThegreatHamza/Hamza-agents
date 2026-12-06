---
description: Daily money-making run — find opportunities, delegate to specialist agents, prepare drafts for approval
argument-hint: "[optional focus, e.g. upwork, boq, websites]"
---

Run Hamza's daily revenue routine. Focus for today (may be empty): $ARGUMENTS

Follow the rules in CLAUDE.md, especially: nothing is sent, published or invoiced without Hamza's approval.

## Step 1 — Check the pipeline
Read `revenue/pipeline.csv`. List anything waiting on Hamza (approvals, deliveries due, unpaid invoices older than 7 days).

## Step 2 — Find new opportunities (about 15 minutes of work, not more)
- **Upwork** (if the Upwork tools are connected): search jobs posted in the last 48 h for: quantity surveying, bill of quantities, construction estimating, French translation, French–English construction documents, Make.com automation. Keep the best 5 that fit Hamza's skills and have a real budget.
- **Gmail** (if connected): look for client replies, new requests, and payment notifications.
- **Local leads**: if a focus is given (e.g. `websites`, `automations`), ask Hamza how many leads to research, then delegate.
- Other focus words: `tenders` → `tender-hunter` (search), `upwork` → `upwork-scout`, `ngo` → `ngo-document-services` (search),
  `products` → `digital-product-maker` (ideas), `books` → `kdp-book-builder` (ideas), `content` → `content-studio`, `shorts` → `comic-shorts-maker` (1 comic short, new topic, no questions), `followup` → `pipeline-manager`,
  `cyber` → `cyber-checkup` (leads), `prices` → `materials-price-bulletin`, `seo` → `local-seo-optimizer`. Show the ideas/leads, ask which to build, then delegate.

## Step 3 — Ask, then delegate
Show Hamza a short numbered list of opportunities. Ask which ones to work on (and batch sizes for websites/automations/apps).
Then delegate each one to the right agent from CLAUDE.md, passing all answers in the task. Run independent agents in parallel.
Every task you give a specialist must include this line: *"First, check the skills listed in your session
and load every one relevant to this work with the Skill tool (Hamza adds new skills often); report which
skills you used."* Name the obvious ones too (e.g. websites → frontend-design, design-elevation,
design-critique, accessibility-audit, ux-writing, humanizer). When the specialist reports back, check that
it actually loaded them; if it didn't, send the work back.

## Step 4 — Prepare drafts
For each opportunity, save drafts in `revenue/outbox/YYYY-MM-DD/`:
- `proposal-<lead>.md` — Upwork proposal or client email (in the client's language)
- `invoice-<lead>.md` — invoice details (client, description, amount, currency) ready for a PayPal invoice
- the deliverable files from the specialist agents

## Step 4 bis — Outreach (one-tap links + email batch)
Follow "Outreach" in CLAUDE.md §5: make sure every proposal has the front matter, run
`python3 tools/outreach.py revenue/outbox/<today> <older folders with waiting leads>`, then put the
WhatsApp links and the email batch list in the report.

## Step 5 — Report (keep it short — Hamza reads on his phone)

```
## Today's revenue run — <date>
📲 Send now on WhatsApp (tap → Send):
1. <Lead> → <wa.me link>
✉️ Emails ready — reply "approved" to send all N:
1. <Lead> · <address> · <subject>
Waiting for your approval:
1. ...
Ready to deliver:
1. ...
Money: invoiced <X> · paid this month <Y>
```

Update `revenue/pipeline.csv`, commit and push the changes, then stop.
