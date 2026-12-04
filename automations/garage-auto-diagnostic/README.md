# DEMO – Garage auto – Demandes de diagnostic & devis

**Make scenario ID:** `8983932` — folder **Client demos** (eu1.make.com) — status **INACTIVE**, scheduling *on-demand*.
**Target:** Garage automobile à Djibouti (type d'entreprise — garage nommé à identifier par Hamza)
**Built:** 2026-12-04 by automation-builder. Zero-cost stack: Make free plan + Hamza's free OpenRouter models + Google Sheets + Gmail.

## Evidence (why this business)
- Dahaboo (Djibouti classifieds) ad: "Car Maintenance and Repair Services – Oil Changes, Tire Services, Diagnostics and More! à Djibouti": https://dahaboo.com/ad/car-maintenance-and-repair-services-oil-changes-tire-services-diagnostics-and-more-277451.html (seen in search results; page blocked from this session, so the garage's name/phone were NOT verified — Hamza should open it and pick the garage).
- No named garage with online booking or quotes was found for Djibouti (search results were mostly Abidjan), which suggests requests still arrive by phone/WhatsApp — this is an inference, not a measured fact.

## The problem
Garages get WhatsApp voice notes and messages like "ma voiture chauffe et fait un bruit" without make, model, year or mileage. The owner calls back several times before he can plan a diagnostic. Safety cases (brakes, overheating, oil light) are not always flagged.

## What the automation does
The free AI extracts make/model/year/mileage, symptoms, category (maintenance, brakes, engine, AC, electrical, tyres…), urgency (immobilised / risky to drive / not urgent), a list of points for the mechanic to check (no final diagnosis, no prices), missing info and a reply to the client in his language. Logged in Google Sheets; Gmail **draft** to the owner with a one-tap WhatsApp reply link.

Safety rules built into the AI prompt: it never invents prices, availability or arrival times; it never sends anything — the Gmail module only **creates a draft**, and WhatsApp messages are sent by a human tapping the wa.me link.

## Modules
```
Client message (pasted / Tally / later WhatsApp)
   ▼
[1] OpenRouter (free) → JSON {marque, modèle, année, km, catégorie, urgence, points_à_vérifier, conseil_sécurité, infos_manquantes, réponse_client}
   ▼
[2] Set variable (parse JSON)
   ▼
[3] Google Sheets → add row in Garage_Diagnostics
   ▼
[4] Gmail → CREATE DRAFT with wa.me reply link
```
Free models (fallback order): `inclusionai/ling-3.2-flash:free` → `google/gemma-4-31b-it:free` → `baidu/ernie-5.5-flash-preview:free`, via the Make connection *Admin Assistant OpenRouter* (no key in the scenario).

**Operations:** 4 operations per request. 120 requests/month ≈ 480 ops. Make free plan = 1,000 ops/month for the whole account, shared by all of Hamza's scenarios — a paying client should get their own free Make account (or Hamza upgrades).

## Test status
**Not run yet.** Make refuses to run an inactive scenario (`Scenario is not activated`), Hamza's instruction was to keep it inactive, and the free plan's 2 active-scenario slots are already used. All modules passed Make's configuration validator.

To run the test once (Hamza): open the scenario in Make → **Run once** in the editor (works on inactive scenarios), paste the test input below, then check the execution log, the `Garage_Diagnostics` tab in the demo sheet (https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os) and the Gmail draft.

Test input (fictitious data):
```json
{
  "client_name": "TEST – Moussa (fictif)",
  "phone": "77 22 33 44",
  "message": "Bonjour, ma Toyota Land Cruiser 2014 (environ 210 000 km) chauffe beaucoup depuis hier sur la route d'Arta, l'aiguille monte dans le rouge et la clim ne refroidit plus. Je peux passer demain matin ? Combien ça coûte ?",
  "owner_email": ""
}
```
Expected: marque = Toyota ; modele = Land Cruiser ; categorie = moteur ; urgence = risque (do not drive, tow) ; no price given ; 1 row in Garage_Diagnostics ; 1 Gmail draft.

## Time saved
≈ 3–5 h/week (estimate) of call-backs and note-taking for ~120 requests/month; fewer no-shows because the client gets a clear answer fast.

## Suggested price
Setup **30,000 DJF** + **6,000 DJF/month** — **SUGGESTED — Hamza to approve.** Not a final price; do not quote it to the client before approval.

## How to copy it for a new client
1. In Make: scenario `8983932` → ⋯ → **Clone** (or *Create new scenario → Import blueprint* with `blueprint.json`).
2. Rename it, drop the "DEMO" wording and the red banner in the Gmail module.
3. Google Sheets module: point to the client's own sheet (copy the `Garage_Diagnostics` tab with its header row).
4. Gmail module: select the client's Gmail connection; set `owner_email` (or replace the default address).
5. Adapt the system prompt (services, neighbourhoods, file rules, tone) to the client.
6. Replace the manual run form by a trigger: Tally form → *Webhooks → Custom webhook*, or a daily schedule + *Search rows*.
7. Test with 2–3 real messages, then activate only after Hamza and the client approve.

## What the client must connect
- **Intake**: Tally form link on the garage's Facebook/WhatsApp status, or paste the message in the Make run form.
- **Google Sheet**: their copy of Garage_Diagnostics (doubles as a simple job list).
- **Gmail** of the owner (drafts).
- **OpenRouter**: Hamza's existing connection.
- Option: add a second scenario later for service reminders (next oil change) using the mileage collected.
