# DEMO – Imprimerie – Demandes de devis impression

**Make scenario ID:** `8983943` — folder **Client demos** (eu1.make.com) — status **INACTIVE**, scheduling *on-demand*.
**Target:** Imprimerie / atelier d'impression numérique à Djibouti (type d'entreprise — atelier nommé à choisir dans l'annuaire)
**Built:** 2026-12-04 by automation-builder. Zero-cost stack: Make free plan + Hamza's free OpenRouter models + Google Sheets + Gmail.

## Evidence (why this business)
- GoAfrica Djibouti directory — Imprimeries (2 listings) and Impression numérique (posters, flyers, business cards, banners, vinyl, kakemonos, roll-ups produced by local providers): https://www.goafricaonline.com/dj/annuaire/imprimeries and https://www.goafricaonline.com/dj/annuaire/impression-numerique (search results only).
- Djibouti-based designer on graphiste.com offering business cards, logos and banners on quote request: https://graphiste.com/charko1991 (shows quote-by-request is the norm).

## The problem
Print shops receive quote requests like "500 cartes + 2 bâches pour samedi" with sizes, paper, sides and finishing missing, and files in the wrong format. Each quote takes several back-and-forth messages before the shop can price it.

## What the automation does
The free AI splits the request into product lines (quantity, size, sides, paper/support, finishing), detects deadline, whether the file is ready or design work is needed, delivery or pickup, lists missing info and writes a reply in the client's language (including the file rules: PDF 300 dpi, 3 mm bleed). Logged in Google Sheets; Gmail **draft** for the shop with a one-tap WhatsApp reply. The shop only adds its own prices.

Safety rules built into the AI prompt: it never invents prices, availability or arrival times; it never sends anything — the Gmail module only **creates a draft**, and WhatsApp messages are sent by a human tapping the wa.me link.

## Modules
```
Quote request (pasted / Tally / later WhatsApp)
   ▼
[1] OpenRouter (free) → JSON {produits[], résumé, date_limite, fichier_fourni, besoin_graphisme, livraison, infos_manquantes, réponse_client}
   ▼
[2] Set variable (parse JSON)
   ▼
[3] Google Sheets → add row in Imprimerie_Devis
   ▼
[4] Gmail → CREATE DRAFT with wa.me reply link
```
Free models (fallback order): `inclusionai/ling-3.2-flash:free` → `google/gemma-4-31b-it:free` → `baidu/ernie-5.5-flash-preview:free`, via the Make connection *Admin Assistant OpenRouter* (no key in the scenario).

**Operations:** 4 operations per request. 150 requests/month ≈ 600 ops. Make free plan = 1,000 ops/month for the whole account, shared by all of Hamza's scenarios — a paying client should get their own free Make account (or Hamza upgrades).

## Test status
**Not run yet.** Make refuses to run an inactive scenario (`Scenario is not activated`), Hamza's instruction was to keep it inactive, and the free plan's 2 active-scenario slots are already used. All modules passed Make's configuration validator.

To run the test once (Hamza): open the scenario in Make → **Run once** in the editor (works on inactive scenarios), paste the test input below, then check the execution log, the `Imprimerie_Devis` tab in the demo sheet (https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os) and the Gmail draft.

Test input (fictitious data):
```json
{
  "client_name": "TEST – Association Jeunesse Arhiba (fictif)",
  "phone": "77 33 44 55",
  "message": "Bonjour, pour notre tournoi du 15 décembre il nous faut 300 flyers A5 couleur, une bâche 3m x 1m avec oeillets et 50 t-shirts blancs avec logo devant. On n'a pas encore le logo en bonne qualité. Livraison à Arhiba possible ?",
  "owner_email": ""
}
```
Expected: 3 product lines ; date_limite ≈ 2026-12-15 (or earlier) ; besoin_graphisme = oui ; livraison = livraison ; no price ; 1 row in Imprimerie_Devis ; 1 Gmail draft.

## Time saved
≈ 3–4 h/week (estimate) of back-and-forth on ~150 quote requests/month; quotes sent the same day.

## Suggested price
Setup **30,000 DJF** + **6,000 DJF/month** — **SUGGESTED — Hamza to approve.** Not a final price; do not quote it to the client before approval.

## How to copy it for a new client
1. In Make: scenario `8983943` → ⋯ → **Clone** (or *Create new scenario → Import blueprint* with `blueprint.json`).
2. Rename it, drop the "DEMO" wording and the red banner in the Gmail module.
3. Google Sheets module: point to the client's own sheet (copy the `Imprimerie_Devis` tab with its header row).
4. Gmail module: select the client's Gmail connection; set `owner_email` (or replace the default address).
5. Adapt the system prompt (services, neighbourhoods, file rules, tone) to the client.
6. Replace the manual run form by a trigger: Tally form → *Webhooks → Custom webhook*, or a daily schedule + *Search rows*.
7. Test with 2–3 real messages, then activate only after Hamza and the client approve.

## What the client must connect
- **Intake**: Tally quote form (can collect the file upload too) → Make webhook, or paste into the run form.
- **Google Sheet**: their copy of Imprimerie_Devis; optional price-grid tab for a later version that pre-computes the quote.
- **Gmail** of the shop (drafts).
- **OpenRouter**: Hamza's existing connection.
