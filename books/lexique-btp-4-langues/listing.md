# KDP listing — Lexique du BTP en 4 langues

**Status:** ready for Hamza's review. Nothing has been uploaded or published.

## Book details
- **Title:** Lexique du BTP en 4 langues
- **Subtitle:** Français · English · Soomaali · العربية — 631 termes de chantier, 48 phrases utiles, index français et anglais
- **Author:** Dicin
- **Language (KDP field):** French (main text language)
- **Format:** paperback 6 × 9 in, black & white interior, white paper, no bleed, matte cover suggested
- **Pages:** 57 · **ISBN:** use the free KDP ISBN
- **Files:** `interior.pdf` (interior), `cover-wrap.pdf` (full-wrap cover), `cover-front.png` (ebook and marketing, 1600 × 2560 px)

## Description (paste into KDP, HTML allowed)
```html
<p><b>Parlez la langue du chantier, en français, en anglais, en somali et en arabe.</b></p>
<p>Sur les chantiers de Djibouti, du Somaliland, de Somalie, d'Éthiopie, du Golfe ou de France, l'ingénieur, le chef de chantier et les ouvriers ne parlent pas toujours la même langue. Ce dictionnaire thématique réunit <b>631 termes du BTP</b> en <b>français, anglais, somali et arabe</b> pour que toute l'équipe se comprenne.</p>
<p><i>A four-language construction glossary (French, English, Somali, Arabic) with an English index.</i></p>
<h4>Contenu</h4>
<ul>
<li>8 thèmes : matériaux, gros œuvre, second œuvre, outils, sécurité, plans et métré, engins, administration du chantier</li>
<li>Une note de prononciation et d'usage pour chaque thème</li>
<li>48 phrases utiles sur le chantier, traduites dans les 4 langues</li>
<li>Les emprunts somaliens signalés (sibidh, blook, taayl…) et l'arabe standard avec les variantes de chantier</li>
<li>Guide de prononciation du somali et de l'arabe</li>
<li>Index alphabétique français et index anglais avec renvoi à la page</li>
</ul>
<p><b>Pour :</b> ingénieurs, conducteurs de travaux, chefs de chantier, métreurs, enseignants et élèves du BTP, traducteurs, ONG et entreprises qui travaillent avec des équipes multilingues dans la Corne de l'Afrique et au Moyen-Orient.</p>
<p><i>À titre pédagogique : ne remplace pas une étude par un professionnel qualifié ni une traduction juridique certifiée.</i></p>
```

## 7 keywords (no brand or author names)
1. lexique btp français anglais
2. vocabulaire chantier somali
3. dictionnaire construction arabe français
4. construction glossary french english somali arabic
5. termes techniques bâtiment génie civil
6. vocabulaire multilingue chantier Djibouti
7. apprendre somali arabe pour le travail

## Categories (choose 3 in KDP)
1. Foreign Language Study & Reference › Dictionaries & Thesauruses
2. Technology & Engineering › Construction › General
3. Foreign Language Study & Reference › African Languages (for Somali)

## Price (**suggestion, Hamza approves**)
- **Paperback:** **$12.99 / 11,99 € (suggestion)**
- **Ebook:** **$6.99 / 6,49 € (suggestion)**. The ebook has to be a *print replica* made with Kindle Create from `interior.pdf`, because a 4-column table with Arabic does not reflow well. Check that Kindle Create keeps the Arabic text correct before publishing.

## How to make money with this
All numbers below are **estimates**. Check them with the KDP royalty calculator before setting prices.

1. **KDP paperback royalty:** 60 % of list price minus print cost (for list prices of $9.99 and up; KDP pays 50 % below $9.99). A 57-page B&W 6×9 book costs about **$2.30** to print in the US (estimate). At $12.99: 0.60 × 12.99 − 2.30 ≈ **$5.49 per copy** (estimate). On amazon.fr at 11,99 € the result is about the same in euros.
2. **KDP ebook royalty:** 70 % when the price is $2.99–$9.99, minus a small delivery fee per MB. At $6.99 this is about **$4.70 per copy** (estimate; a print-replica PDF is several MB, so the delivery fee matters).
3. **Amazon Ads:** start a **Sponsored Products** campaign at about $3–5 per day with automatic targeting. After 2 weeks, keep the search terms that sell, cut the rest, and add exact-match keywords such as "vocabulaire chantier", "lexique btp" and "dictionnaire construction".
4. **Payhip:** sell the PDF (with a "personal use / 1 site" licence) in The Thinking Shelf for about **$7–9 (suggestion)**. Bundle it with the *Métré* workbook for about **$15 (suggestion)**.
5. **Schools, NGOs and training centres:** offer printed copies or a site PDF licence to LIC Djibouti, technical lycées, construction firms, NGOs running WASH or shelter projects, and training centres in Djibouti, Somaliland and Hargeisa. A class set of 20 copies at a group price is one sale of about 20 books. Quote prices only after Hamza approves them.
6. **TikTok and LinkedIn:** post a daily "mot du chantier" (one term in 4 languages, 15 s, faceless) with `content-studio` or `comic-shorts-maker`. On LinkedIn, post 1–2 times a week about site safety and multilingual teams, with the Amazon link. Hamza publishes; nothing is auto-posted.

## KDP AI-generated content question (answer truthfully)
KDP asks whether texts, images or translations are AI-generated. For this book:
- **Text: yes, AI-generated.** Claude (an Anthropic AI) wrote the term lists, notes, phrases and indexes. If Hamza reviews and corrects them, choose the option that says AI-generated with substantial human editing; otherwise choose AI-generated with minimal or no editing.
- **Translations: yes, AI-generated.** All English, Somali and Arabic equivalents were produced by AI. The Somali terms flagged in `somali-review.csv` must be checked by Hamza, who speaks Somali.
- **Images: yes, AI-generated.** An AI agent drew the cover artwork and layout with code (vector shapes). There are no stock photos and no third-party images.

## Before publishing, Hamza must check
- `somali-review.csv`: 294 Somali terms and 48 phrases are marked `a_verifier = oui`. Correct them in `src/terms.txt` / `src/phrases.txt`, then run `python3 src/build_interior.py` and `python3 ../_covers/make_covers.py` again.
- Spot-check the Arabic (a native reader, ideally) and the English technical terms.
- Proofread KDP's online previewer. After any change in page count, regenerate the cover, because the spine width changes.
- The white rectangle on the back cover is the barcode area: leave it empty.
