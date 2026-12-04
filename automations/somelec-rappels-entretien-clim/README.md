# DEMO – SOMELEC – Rappels entretien clim & relances factures

**Make scenario ID:** `8983913` — folder **Client demos** (eu1.make.com) — status **INACTIVE**, scheduling *on-demand*.
**Target:** SOMELEC (Djibouti) – froid & climatisation
**Built:** 2026-12-04 by automation-builder. Zero-cost stack: Make free plan + Hamza's free OpenRouter models + Google Sheets + Gmail.

## Evidence (why this business)
- GoAfrica Djibouti listing "261442 SOMELEC Djibouti" — category Froid / Climatisation, avenue Nelson Mandela, Djibouti-ville, phone 21 34 17 78, site somelecdjib.com: https://www.goafricaonline.com/dj/261442-somelec-djibouti-djibouti (seen in search results only; the page could not be opened from this session, contact details not verified as current).

## The problem
A cooling/AC company with maintenance contracts has to remember, for every client, when the next service is due (every ~3 months in Djibouti heat) and chase unpaid invoices. This is usually done by memory, an Excel file and many phone calls. Missed services = breakdowns in the hot season; late invoices = cash-flow problems.

## What the automation does
For one client record (units, last service date, unpaid invoice, due date) Make computes the next service date and the days late (no AI maths), then the free AI writes (1) a polite maintenance reminder and (2) a payment reminder whose tone depends on how late it is (friendly / polite / firm), in the client's language (fr/ar/so/en). Everything is logged in Google Sheets and a Gmail **draft** is prepared for the manager with one-tap WhatsApp links (wa.me) to send each message himself.

Safety rules built into the AI prompt: it never invents prices, availability or arrival times; it never sends anything — the Gmail module only **creates a draft**, and WhatsApp messages are sent by a human tapping the wa.me link.

## Modules
```
Run form / Sheet row (client record)
   │
   ▼
[1] Set variables  → next_service = last + N months ; days_late = today − due date
   ▼
[2] OpenRouter (free models) → JSON {langue, message_entretien, message_relance, ton_relance, resume_gerant}
   ▼
[3] Set variable (parse JSON)
   ▼
[4] Google Sheets → add row in Somelec_Rappels
   ▼
[5] Gmail → CREATE DRAFT to the manager (2 one-tap WhatsApp links)
```
Free models (fallback order): `inclusionai/ling-3.2-flash:free` → `google/gemma-4-31b-it:free` → `baidu/ernie-5.5-flash-preview:free`, via the Make connection *Admin Assistant OpenRouter* (no key in the scenario).

**Operations:** 5 operations per client record. 100 reminders/month ≈ 500 ops. Make free plan = 1,000 ops/month for the whole account, shared by all of Hamza's scenarios — a paying client should get their own free Make account (or Hamza upgrades).

## Test status
**Not run yet.** Make refuses to run an inactive scenario (`Scenario is not activated`), Hamza's instruction was to keep it inactive, and the free plan's 2 active-scenario slots are already used. All modules passed Make's configuration validator.

To run the test once (Hamza): open the scenario in Make → **Run once** in the editor (works on inactive scenarios), paste the test input below, then check the execution log, the `Somelec_Rappels` tab in the demo sheet (https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os) and the Gmail draft.

Test input (fictitious data):
```json
{
  "client_name": "TEST – Bureau Ali Transit (fictif)",
  "phone": "77 00 00 00",
  "language": "fr",
  "units": "3 splits 18 000 BTU (bureaux), 1 armoire 48 000 BTU (salle serveur)",
  "last_service_date": "2026-08-20",
  "interval_months": "3",
  "invoice_ref": "TEST-FAC-2026-118",
  "amount_due_djf": "85000",
  "due_date": "2026-11-10",
  "owner_email": ""
}
```
Expected: next_service = 2026-11-20 ; days_late ≈ 24 → ton_relance = relance_polie ; two French messages ; 1 new row in Somelec_Rappels ; 1 Gmail draft.

## Time saved
≈ 4–6 h/week (estimate) for a team with 100+ contract clients: no more manual follow-up list, messages pre-written in the right language, faster payment collection.

## Suggested price
Setup **45,000 DJF** + **10,000 DJF/month** — **SUGGESTED — Hamza to approve.** Not a final price; do not quote it to the client before approval.

## How to copy it for a new client
1. In Make: scenario `8983913` → ⋯ → **Clone** (or *Create new scenario → Import blueprint* with `blueprint.json`).
2. Rename it, drop the "DEMO" wording and the red banner in the Gmail module.
3. Google Sheets module: point to the client's own sheet (copy the `Somelec_Rappels` tab with its header row).
4. Gmail module: select the client's Gmail connection; set `owner_email` (or replace the default address).
5. Adapt the system prompt (services, neighbourhoods, file rules, tone) to the client.
6. Replace the manual run form by a trigger: Tally form → *Webhooks → Custom webhook*, or a daily schedule + *Search rows*.
7. Test with 2–3 real messages, then activate only after Hamza and the client approve.

## What the client must connect
- **Client data**: their maintenance/billing list (Excel → Google Sheet). For production, add a *Google Sheets → Search rows* module + daily schedule to loop over clients whose service is due or invoice is late.
- **Gmail**: the manager's Gmail (or keep drafts in Hamza's account during the trial).
- **WhatsApp**: nothing to connect — the manager taps the wa.me link and sends from his own WhatsApp Business. (Optional later: WhatsApp Cloud API, needs Meta business verification.)
- **OpenRouter**: Hamza's existing connection (free models).
