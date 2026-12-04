# DEMO – Salon de beauté – Demandes de rendez-vous WhatsApp

**Make scenario ID:** `8983954` — folder **Client demos** (eu1.make.com) — status **INACTIVE**, scheduling *on-demand*.
**Target:** Salon de beauté / coiffure pour femmes à Djibouti (type d'entreprise — salon nommé à choisir par Hamza)
**Built:** 2026-12-04 by automation-builder. Zero-cost stack: Make free plan + Hamza's free OpenRouter models + Google Sheets + Gmail.

## Evidence (why this business)
- Job ad for a hairdresser at an "Aesthetic Clinic & Beauty Salon" in Djibouti (natural and chemical hair treatments): https://etcareers.com/jobs/hair-dresser-8fb8508a
- Beauty therapist job ad in Djibouti: https://www.corporatestaffing.co.ke/job/beauty-therapist-job-djibouti/
- GoAfrica lists 0 beauty salons for Djibouti and booking platforms (Fresha, Planity) cover other African cities but not Djibouti — salons here book by phone/WhatsApp (inference from absence of online booking, not a measured fact).

## The problem
Salons get booking requests by WhatsApp at all hours, often in Arabic or Somali with relative dates ("demain", "غدا", "berri"). The owner answers between clients, forgets some, and no-shows are common because nobody sends a reminder the day before.

## What the automation does
The free AI extracts services, wished date (relative dates converted), time, preferred stylist, home service or not, occasion (wedding…) and missing info; it writes a warm reply (never confirming the slot itself) and a reminder message for the day before, both in the client's language. Logged in Google Sheets; Gmail **draft** to the owner with two one-tap WhatsApp links (reply + reminder).

Safety rules built into the AI prompt: it never invents prices, availability or arrival times; it never sends anything — the Gmail module only **creates a draft**, and WhatsApp messages are sent by a human tapping the wa.me link.

## Modules
```
Client message (pasted / Tally / later WhatsApp)
   ▼
[1] OpenRouter (free) → JSON {prestations, date, heure, coiffeuse, domicile, occasion, infos_manquantes, réponse_cliente, rappel_veille}
   ▼
[2] Set variable (parse JSON)
   ▼
[3] Google Sheets → add row in Salon_RDV
   ▼
[4] Gmail → CREATE DRAFT with 2 wa.me links (reply now, reminder the day before)
```
Free models (fallback order): `inclusionai/ling-3.2-flash:free` → `google/gemma-4-31b-it:free` → `baidu/ernie-5.5-flash-preview:free`, via the Make connection *Admin Assistant OpenRouter* (no key in the scenario).

**Operations:** 4 operations per request. 150 bookings/month ≈ 600 ops. Make free plan = 1,000 ops/month for the whole account, shared by all of Hamza's scenarios — a paying client should get their own free Make account (or Hamza upgrades).

## Test status
**Not run yet.** Make refuses to run an inactive scenario (`Scenario is not activated`), Hamza's instruction was to keep it inactive, and the free plan's 2 active-scenario slots are already used. All modules passed Make's configuration validator.

To run the test once (Hamza): open the scenario in Make → **Run once** in the editor (works on inactive scenarios), paste the test input below, then check the execution log, the `Salon_RDV` tab in the demo sheet (https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os) and the Gmail draft.

Test input (fictitious data):
```json
{
  "client_name": "TEST – Amina (fictif)",
  "phone": "77 44 55 66",
  "message": "السلام عليكم، أريد موعد يوم الخميس الساعة 4 العصر لتسريحة وحناء، عندي عرس أختي يوم الجمعة. هل ممكن نفس الكوافيرة فاطمة؟",
  "owner_email": ""
}
```
Expected: langue = ar ; prestations = coiffure + henné ; date = Thursday 2026-12-10 ; heure = 16:00 ; coiffeuse = Fatima ; occasion = mariage ; reply + reminder in Arabic ; 1 row in Salon_RDV ; 1 Gmail draft.

## Time saved
≈ 3–5 h/week (estimate) of answering and writing reminders for ~150 bookings/month, and fewer no-shows thanks to the day-before reminder.

## Suggested price
Setup **25,000 DJF** + **5,000 DJF/month** — **SUGGESTED — Hamza to approve.** Not a final price; do not quote it to the client before approval.

## How to copy it for a new client
1. In Make: scenario `8983954` → ⋯ → **Clone** (or *Create new scenario → Import blueprint* with `blueprint.json`).
2. Rename it, drop the "DEMO" wording and the red banner in the Gmail module.
3. Google Sheets module: point to the client's own sheet (copy the `Salon_RDV` tab with its header row).
4. Gmail module: select the client's Gmail connection; set `owner_email` (or replace the default address).
5. Adapt the system prompt (services, neighbourhoods, file rules, tone) to the client.
6. Replace the manual run form by a trigger: Tally form → *Webhooks → Custom webhook*, or a daily schedule + *Search rows*.
7. Test with 2–3 real messages, then activate only after Hamza and the client approve.

## What the client must connect
- **Intake**: Tally booking form (link in Instagram bio / WhatsApp status) or paste the message in the run form.
- **Google Sheet**: their copy of Salon_RDV (works as the appointment book). Optional: Google Calendar module to create the slot once the owner confirms.
- **Gmail** of the owner (drafts).
- **OpenRouter**: Hamza's existing connection.
