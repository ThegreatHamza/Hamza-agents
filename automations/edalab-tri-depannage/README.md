# DEMO – EDalab – Tri des demandes de dépannage à domicile

**Make scenario ID:** `8983925` — folder **Client demos** (eu1.make.com) — status **INACTIVE**, scheduling *on-demand*.
**Target:** EDalab – services à domicile (Djibouti-Ville & Balbala)
**Built:** 2026-12-04 by automation-builder. Zero-cost stack: Make free plan + Hamza's free OpenRouter models + Google Sheets + Gmail.

## Evidence (why this business)
- VC4A venture page "EDalab – Fast, reliable home services in Djibouti": connects individuals and families to vetted professionals for plumbing, electrical and cleaning in Djibouti-Ville and Balbala: https://vc4a.com/ventures/edalab/ (seen in search results; page could not be opened from this session).
- Note: an earlier demo (2026-12-03) targeted "Dalab Online" (WhatsApp orders & delivery). Hamza should check whether EDalab and Dalab Online are the same company before pitching, to avoid two pitches to one owner.

## The problem
A home-services dispatcher receives messy WhatsApp/phone requests in French, Somali and Arabic ("biyo ayaa ka daadanaya musqusha", "plus de courant"...). Someone must work out the trade, the urgency, the neighbourhood and landmarks, ask missing questions and brief the technician. Urgent safety cases (sparks, burning smell, flooding) can get lost in the queue.

## What the automation does
The free AI reads the message in any of the 4 languages, extracts trade, urgency (urgent / normal / can be planned), quartier and landmark, preferred time, probable materials, missing questions, a safety tip if dangerous, a 3–4 line technician brief in French, and a reply to the client in the client's language. Logged in Google Sheets; Gmail **draft** to the dispatcher with the urgency in the subject and a one-tap WhatsApp reply link.

Safety rules built into the AI prompt: it never invents prices, availability or arrival times; it never sends anything — the Gmail module only **creates a draft**, and WhatsApp messages are sent by a human tapping the wa.me link.

## Modules
```
Request text (pasted, Tally form, or later WhatsApp)
   ▼
[1] OpenRouter (free) → JSON {metier, urgence, quartier, repère, créneau, matériel, questions, conseil_sécurité, fiche_technicien, réponse_client}
   ▼
[2] Set variable (parse JSON)
   ▼
[3] Google Sheets → add row in EDalab_Interventions
   ▼
[4] Gmail → CREATE DRAFT "[URGENTE] plomberie – Balbala – …" with wa.me reply link
```
Free models (fallback order): `inclusionai/ling-3.2-flash:free` → `google/gemma-4-31b-it:free` → `baidu/ernie-5.5-flash-preview:free`, via the Make connection *Admin Assistant OpenRouter* (no key in the scenario).

**Operations:** 4 operations per request. 150 requests/month ≈ 600 ops. Make free plan = 1,000 ops/month for the whole account, shared by all of Hamza's scenarios — a paying client should get their own free Make account (or Hamza upgrades).

## Test status
**Not run yet.** Make refuses to run an inactive scenario (`Scenario is not activated`), Hamza's instruction was to keep it inactive, and the free plan's 2 active-scenario slots are already used. All modules passed Make's configuration validator.

To run the test once (Hamza): open the scenario in Make → **Run once** in the editor (works on inactive scenarios), paste the test input below, then check the execution log, the `EDalab_Interventions` tab in the demo sheet (https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os) and the Gmail draft.

Test input (fictitious data):
```json
{
  "client_name": "TEST – Hodan (fictif)",
  "phone": "77 11 22 33",
  "message": "Salaan, biyo badan ayaa ka daadanaya tuubada musqusha, dabaqa hoose ayaa biyo galay. Balbala, xaafadda Hayableh, agagaarka masjidka. Fadlan maanta haddii ay suurtagal tahay. Merci",
  "owner_email": ""
}
```
Expected: metier = plomberie ; urgence = urgente ; quartier ≈ Balbala / Hayableh ; reply in Somali ; safety tip = cut the water supply ; 1 row in EDalab_Interventions ; 1 Gmail draft.

## Time saved
≈ 5–7 h/week (estimate) of reading, translating and re-typing requests for ~150 requests/month, plus faster handling of urgent cases.

## Suggested price
Setup **40,000 DJF** + **8,000 DJF/month** — **SUGGESTED — Hamza to approve.** Not a final price; do not quote it to the client before approval.

## How to copy it for a new client
1. In Make: scenario `8983925` → ⋯ → **Clone** (or *Create new scenario → Import blueprint* with `blueprint.json`).
2. Rename it, drop the "DEMO" wording and the red banner in the Gmail module.
3. Google Sheets module: point to the client's own sheet (copy the `EDalab_Interventions` tab with its header row).
4. Gmail module: select the client's Gmail connection; set `owner_email` (or replace the default address).
5. Adapt the system prompt (services, neighbourhoods, file rules, tone) to the client.
6. Replace the manual run form by a trigger: Tally form → *Webhooks → Custom webhook*, or a daily schedule + *Search rows*.
7. Test with 2–3 real messages, then activate only after Hamza and the client approve.

## What the client must connect
- **Intake**: start with a free Tally form (link in WhatsApp status / Facebook) → Make webhook, or the dispatcher pastes the message in the Make run form. Later: WhatsApp Cloud API (needs Meta business verification).
- **Google Sheet**: their own copy of the EDalab_Interventions tab.
- **Gmail** of the dispatcher (drafts) — or Telegram group for technicians (Hamza already has a Telegram bot connection).
- **OpenRouter**: Hamza's existing connection.
