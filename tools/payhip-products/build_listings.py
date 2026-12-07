"""Writes products/<slug>/listing.md and products/bundle-btp-pro/listing.md."""
import os

ROOT = "/home/user/Hamza-agents/products"
COMPAT = ("Excel 2010+ / Word 2010+, LibreOffice 7+, Google Sheets / Google Docs (import). No macros, no subscription.")
COMPET = ("Similar construction templates on Etsy / Gumroad / Payhip usually sell between **$5 and $30** "
          "(general market knowledge — not re-checked online in this run; Hamza can confirm in 5 minutes before setting the price).")

L = {
"dqe-villa-auto": dict(
    title="DQE Automatique Villa — Devis Quantitatif Estimatif Excel (FR + EN)",
    subtitle="Chiffrez une villa ou un petit bâtiment en 30 minutes : sous-totaux par lot, TVA, TTC et devise DJF/EUR/USD automatiques.",
    fr="""**Arrêtez de refaire vos totaux à la main.** Ce DQE Excel calcule tout seul les montants, les sous-totaux par lot, le total HT, la TVA, le TTC et le récapitulatif par lot — vous ne saisissez que les quantités et les prix.

**Pour qui ?** Ingénieurs, métreurs, entreprises de BTP, auto-entrepreneurs, étudiants en génie civil, particuliers qui font construire.

**Ce que vous obtenez**
- 9 lots prêts : terrassement, gros œuvre, maçonnerie, enduits, carrelage, menuiserie, plomberie, électricité, peinture
- Sous-totaux automatiques par lot, total HT, TVA (taux modifiable), total TTC
- Choix de la devise : saisie en DJF, EUR ou USD et affichage dans la devise de votre choix
- Récapitulatif par lot avec % du total
- Un exemple complet (villa R+1, 44 postes) + un DQE vierge
- Version anglaise (BoQ) avec les mêmes calculs
- Listes déroulantes d'unités, cellules de saisie en jaune, formules protégées, impression A4 prête
- Mode d'emploi intégré + README PDF

**Formats :** 1 fichier .xlsx (6 onglets) + README PDF. **Compatibilité :** """ + COMPAT + """

*Modèle d'aide au calcul — les résultats doivent être vérifiés par un professionnel qualifié. Prix d'exemple indicatifs, à adapter.*""",
    en="""**Stop re-typing totals.** This Excel Bill of Quantities computes line amounts, trade subtotals, total excl. VAT, VAT and grand total automatically — you only enter quantities and rates.

**What's inside:** 9 ready trades (earthworks to painting), automatic subtotals, adjustable VAT, input/display currency switch (DJF / EUR / USD), summary by trade with %, a complete example (two-storey villa, 44 items) and a blank BoQ, French + English tabs, unit drop-downs, protected formulas, A4 print layout, built-in guide.

**Formats:** 1 .xlsx file + README PDF. **Works with:** """ + COMPAT + """

*Calculation aid — results must be checked by a qualified professional. Sample rates are indicative.*""",
    tags="DQE, devis quantitatif estimatif, BoQ, bill of quantities, métré, estimation BTP, Excel construction, villa, gros œuvre, chiffrage, quantity surveying, Djibouti, Afrique",
    price=14, bundle="Pack Étude de prix (DQE + Sous-détail de prix) — suggestion **$22**",
    faq=[("Puis-je ajouter des lignes ?", "Oui : ôtez la protection (sans mot de passe), insérez une ligne au milieu du lot et recopiez une ligne existante. Le sous-total l'inclut automatiquement."),
         ("Les prix sont-ils valables pour mon pays ?", "Non, ce sont des exemples indicatifs (Djibouti 2026). Remplacez-les par vos prix."),
         ("Ça marche sur Google Sheets ?", "Oui, importez le fichier .xlsx. La protection des feuilles n'est pas importée, le reste fonctionne.")],
    posts=["FR — Vous faites encore vos DQE à la calculatrice ? Mon modèle Excel calcule sous-totaux, TVA et TTC tout seul, en DJF, EUR ou USD. Exemple villa R+1 inclus. Lien en bio.",
           "EN — Pricing a villa? My Excel BoQ does the subtotals, VAT and grand total for you, in DJF, EUR or USD. Example + blank template. Link in bio.",
           "FR — Étudiants en génie civil : apprenez à structurer un DQE par lots avec un vrai exemple de villa R+1 (44 postes). Modèle Excel prêt à l'emploi, lien en bio."],
    buyers="Petites entreprises BTP, métreurs et ingénieurs freelances, étudiants (BTS/licence génie civil, Bac Pro), particuliers qui font construire et veulent comparer des devis.",
    promo="LinkedIn (posts « avant/après » d'un DQE), groupes Facebook BTP Afrique francophone (Djibouti, Sénégal, Côte d'Ivoire, Cameroun, Maroc), groupes WhatsApp d'ingénieurs et d'anciens étudiants, vidéo TikTok/Shorts de 20 s montrant le changement de devise DJF → EUR en direct.",
    upsell="DQE personnalisé à partir des plans du client (service métré HAMZAMETREUR / `ingenieur-genie-civil`), version avec logo de l'entreprise, formation 1 h en visio.",
    estimate="**Estimation (hypothèse, non garantie) :** 3 à 10 ventes/mois après 2–3 mois de publications régulières (2 posts/semaine), soit ~$40–140/mois ; 1 commande de DQE sur mesure tous les 1–2 mois rapporterait davantage que le template lui-même."),

"sous-detail-prix": dict(
    title="Sous-Détail de Prix BTP — Calculateur de prix unitaires Excel (coefficient K)",
    subtitle="Matériaux + main-d'œuvre + matériel → déboursé sec × K → prix de vente HT. 17 ouvrages pré-remplis.",
    fr="""**Sachez enfin si votre prix vous fait gagner de l'argent.** Ce calculateur Excel décompose chaque prix unitaire en matériaux, main-d'œuvre et matériel, applique votre coefficient K et génère tout seul votre bordereau des prix.

**Ce que vous obtenez**
- Coefficient K calculé depuis vos frais de chantier, frais généraux, aléas et bénéfice
- Bibliothèque de 80 ressources (33 pré-remplies : ciment, sable, gravier, acier, agglos, carrelage, peinture, taux horaires, bétonnière, pelle…)
- 17 sous-détails prêts : béton dosé 150/300/350, armatures HA, coffrage, agglos 15 et 20, enduits intérieur/extérieur, chape, carrelage, faïence, fouilles, remblai, hérisson, peintures
- 10 fiches vierges : choisissez la ressource dans une liste, l'unité et le prix se remplissent seuls
- Bordereau des prix unitaires automatique (matériaux / MO / matériel / DS / K / PV)
- Tous les prix d'exemple sont marqués « à adapter »

**Formats :** 1 fichier .xlsx + README PDF. **Compatibilité :** """ + COMPAT + """

*Modèle d'aide au calcul — les résultats doivent être vérifiés par un professionnel qualifié.*""",
    en="""**Know whether your rates actually make money.** This Excel unit-rate build-up splits every rate into materials, labour and plant, applies your mark-up coefficient K and builds your rate schedule automatically.

**Inside:** K coefficient from site overheads, head-office overheads, contingency and profit; an 80-line resource library (33 sample prices); 17 ready build-ups (concrete mixes, rebar, formwork, blockwork, plaster, screed, tiling, excavation, backfill, painting); 10 blank sheets with drop-down resources; automatic unit rate schedule. Labels in French.

**Formats:** 1 .xlsx + README PDF. **Works with:** """ + COMPAT + """

*Calculation aid — results must be checked by a qualified professional.*""",
    tags="sous-détail de prix, prix unitaire, déboursé sec, coefficient K, étude de prix, BTP, Excel, bordereau des prix, BPU, unit rate analysis, estimation, entreprise de construction",
    price=12, bundle="Pack Étude de prix (DQE + Sous-détail de prix) — suggestion **$22**",
    faq=[("Les taux horaires sont-ils chargés ?", "Saisissez des taux chargés (salaire + charges). Les valeurs fournies sont des exemples à remplacer."),
         ("Comment calculer un béton armé complet ?", "Béton (SD02) + armatures (SD04 × kg/m³) + coffrage (SD05 × m²/m³) — expliqué dans le mode d'emploi."),
         ("Puis-je utiliser une autre devise ?", "Oui, changez le libellé de devise et saisissez vos prix dans cette devise.")],
    posts=["FR — Votre prix du m³ de béton couvre-t-il vraiment ciment, sable, gravier, main-d'œuvre ET bétonnière ? Mon calculateur Excel le décompose en 1 minute. Lien en bio.",
           "EN — Underpricing kills small contractors. Break every unit rate into materials, labour and plant, then apply your mark-up. Excel template, link in bio.",
           "FR — Coefficient K, déboursé sec, prix de vente : je vous montre la méthode en 30 secondes avec un exemple d'agglos de 15. #BTP #étudedeprix"],
    buyers="Entreprises BTP qui répondent à des appels d'offres, chargés d'études de prix, étudiants et enseignants en économie de la construction, artisans qui veulent fixer leurs prix.",
    promo="LinkedIn (carrousel « décomposer le prix d'un m³ de béton »), groupes Facebook « Étude de prix BTP », « Génie civil Afrique », WhatsApp d'entrepreneurs locaux, TikTok : écran partagé saisie → prix de vente.",
    upsell="Bibliothèque de prix locale mise à jour (lien avec `materials-price-bulletin`), étude de prix d'un appel d'offres pour le client, séance de formation pour une équipe.",
    estimate="**Estimation (hypothèse) :** 2 à 8 ventes/mois une fois le contenu régulier en place (~$25–95/mois) ; meilleur levier : le vendre en pack avec le DQE."),

"planning-gantt-chantier": dict(
    title="Planning Gantt Chantier — Diagramme de Gantt Excel automatique (FR + EN)",
    subtitle="Tâches, durées, prédécesseurs : les barres, le % d'avancement, le statut et la ligne du jour se dessinent tout seuls.",
    fr="""**Un planning de chantier clair, sans logiciel coûteux.** Saisissez vos tâches, durées et liens : Excel calcule les dates et dessine le Gantt semaine par semaine.

**Ce que vous obtenez**
- Barres hebdomadaires automatiques sur 52 semaines (mise en forme conditionnelle, sans macro)
- Liens fin → début avec décalage (ex. 7 jours de durcissement du béton) et « début imposé » optionnel
- % d'avancement affiché en vert, jalons en orange, colonne de la date du jour en rouge
- Statut automatique : Terminé / En cours / En retard / À venir
- Date de fin, durée totale et avancement global pondéré
- Exemple complet villa R+1 (32 tâches, du terrassement à la réception) + planning vierge (45 lignes)
- Onglets anglais identiques

**Formats :** 1 fichier .xlsx + README PDF. **Compatibilité :** """ + COMPAT + """

*Modèle d'aide au calcul — les résultats doivent être vérifiés par un professionnel qualifié. Durées d'exemple indicatives.*""",
    en="""**A clear site schedule without expensive software.** Enter tasks, durations and links; Excel computes the dates and draws a weekly Gantt chart.

**Inside:** 52-week automatic bars (conditional formatting, no macros), finish-to-start links with lag and optional forced start, progress in green, milestones, today column, automatic status (complete / in progress / late / not started), overall weighted progress, two-storey villa example (32 tasks) + blank schedule, French and English tabs.

**Formats:** 1 .xlsx + README PDF. **Works with:** """ + COMPAT,
    tags="planning chantier, Gantt Excel, diagramme de Gantt, planning de travaux, construction schedule, Gantt chart template, conducteur de travaux, suivi de chantier, villa, BTP",
    price=9, bundle="Pack Suivi de chantier (Gantt + Situations de travaux) — suggestion **$22**",
    faq=[("Les week-ends sont-ils exclus ?", "Non, les durées sont en jours calendaires (plus simple et adapté aux semaines de 6 jours). Ajoutez une marge si besoin."),
         ("Puis-je mettre plusieurs prédécesseurs ?", "Un seul par tâche ; utilisez la colonne « Début imposé » pour une deuxième contrainte."),
         ("Ça s'imprime en A3 ?", "Oui : la mise en page est ajustée à 1 page en largeur, choisissez A3 paysage à l'impression.")],
    posts=["FR — Votre planning tient dans une tête ? Mettez-le dans Excel : tâches, liens, et le Gantt se dessine tout seul avec la ligne du jour. Lien en bio.",
           "EN — Free yourself from MS Project for small jobs. Excel Gantt for building sites: dependencies, progress bars, today line. Link in bio.",
           "FR — 32 tâches pour construire une villa R+1, du terrassement à la réception : voici le planning type (et le modèle Excel pour le vôtre)."],
    buyers="Conducteurs de travaux, petites entreprises générales, maîtres d'œuvre, étudiants (organisation de chantier), particuliers qui suivent leur construction.",
    promo="TikTok/Shorts : changer une durée et voir tout le Gantt se décaler (effet « waouh »), LinkedIn, groupes Facebook de conducteurs de travaux, cours de Hamza (exemple pédagogique au LIC).",
    upsell="Planning réalisé sur mesure pour le client (avec ChiefPlanner), version avec plusieurs prédécesseurs, accompagnement au suivi hebdomadaire.",
    estimate="**Estimation (hypothèse) :** produit d'appel à petit prix ; 4 à 12 ventes/mois possibles avec une vidéo démo virale (~$35–110/mois)."),

"situations-travaux": dict(
    title="Situations de Travaux Excel — Attachements, situation mensuelle et décompte",
    subtitle="Du métré exécuté au NET À PAYER TTC : retenue de garantie, avance forfaitaire et remboursement calculés automatiquement.",
    fr="""**Facturez vos travaux chaque mois sans erreur.** Saisissez les quantités exécutées : le classeur produit la situation de travaux cumulée et le décompte complet, prêts à signer.

**Ce que vous obtenez**
- Onglet Marché : parties, TVA, retenue de garantie (ou caution), avance forfaitaire, seuils de remboursement
- Bordereau contractuel (60 postes)
- Attachements mensuels sur 12 mois, cumul et % exécuté, alerte rouge si le cumul dépasse le marché
- Valorisation mensuelle automatique
- Historique des décomptes : travaux cumulés, retenue de garantie, avance versée, remboursement linéaire, pénalités, net du mois, TVA, TTC
- Situation imprimable : choisissez le n° de situation, tout se met à jour (précédent / mois / cumulé), avec ligne de contrôle
- Fichier EXEMPLE (villa R+1, 20 postes, 6 mois) + fichier VIERGE

**Formats :** 2 fichiers .xlsx + README PDF. **Compatibilité :** """ + COMPAT + """

*Modèle d'aide au calcul — les résultats doivent être vérifiés par un professionnel qualifié. Les règles de calcul (avance, retenue, TVA) doivent être conformes à votre contrat.*""",
    en="""**Monthly progress billing without mistakes.** Enter executed quantities; the workbook builds the cumulative valuation and the full payment certificate.

**Inside:** contract data (VAT, retention or bank guarantee, advance payment and recovery thresholds), 60-item contract BoQ, 12-month measurement sheets with over-run alert, automatic monthly valuation, payment history (cumulative works, retention, advance, linear recovery, penalties, net this month, VAT, total), printable certificate selected by number with a control line. Example file (6 months) + blank file. Labels in French.

**Formats:** 2 .xlsx + README PDF. **Works with:** """ + COMPAT + """

*Calculation aid — check the rules against your contract.*""",
    tags="situation de travaux, décompte, attachement, facturation BTP, retenue de garantie, avance forfaitaire, progress billing, payment certificate, interim valuation, marché de travaux, Excel",
    price=17, bundle="Pack Suivi de chantier (Gantt + Situations de travaux) — suggestion **$22**",
    faq=[("Mon contrat rembourse l'avance autrement ?", "Modifiez les seuils (début/fin) dans l'onglet Marché ; pour une règle très différente, demandez une version sur mesure."),
         ("Combien de postes et de mois ?", "60 postes et 12 situations. Une version étendue peut être faite sur demande."),
         ("La TVA s'applique-t-elle à l'avance ?", "Le modèle applique la TVA au net du mois ; vérifiez avec votre comptable selon votre réglementation.")],
    posts=["FR — Retenue de garantie, avance, remboursement, net à payer… La situation de travaux vous prend une journée ? Avec ce classeur Excel : 15 minutes. Lien en bio.",
           "EN — Interim payment certificates in Excel: measurements in, net amount due out. Retention and advance recovery handled. Link in bio.",
           "FR — Erreur classique en situation de travaux : oublier de déduire le net des situations précédentes. Ce modèle a une ligne de contrôle = 0. #BTP #facturation"],
    buyers="Entreprises BTP titulaires de marchés publics/privés, maîtres d'œuvre et bureaux de contrôle qui vérifient les situations, comptables d'entreprises de construction.",
    promo="LinkedIn (post « les 5 erreurs dans une situation de travaux »), groupes Facebook marchés publics Afrique, WhatsApp de chefs d'entreprise, démonstration vidéo du sélecteur de n° de situation.",
    upsell="Paramétrage sur le contrat réel du client (DQE + règles d'avance), vérification de situations pour un maître d'ouvrage, abonnement mensuel de préparation des situations.",
    estimate="**Estimation (hypothèse) :** niche mais à forte valeur ; 2 à 6 ventes/mois (~$35–100/mois) et surtout des demandes de paramétrage sur mesure."),

"pack-documents-chantier": dict(
    title="Pack Documents de Chantier — 5 modèles Word (journal, CR de réunion, OS, PV de réception, non-conformité)",
    subtitle="Les 5 documents que tout conducteur de travaux remplit chaque semaine, propres, numérotés et prêts à imprimer.",
    fr="""**Des documents de chantier professionnels en 2 minutes.** Mettez votre logo une fois, remplissez à l'écran ou à la main, archivez.

**Ce que vous obtenez (Word .docx modifiables + PDF)**
1. **Journal de chantier** — météo, effectifs par corps d'état, matériel, travaux réalisés, livraisons, visites, sécurité
2. **Compte rendu de réunion de chantier** — présents/absents/diffusion, avancement par lot, tableau d'actions (responsable, échéance, statut)
3. **Ordre de service** — démarrage, arrêt, reprise, travaux modificatifs, incidences coût/délai, accusé de réception
4. **PV de réception provisoire / définitive** — opérations préalables, tableau des réserves, décision, date d'effet, signatures
5. **Fiche de non-conformité** — description, gravité, analyse des causes (5M), actions curatives/correctives, clôture

Titres stylés, champs à remplir en jaune, cases à cocher, numéros de page, en-tête avec emplacement logo.

**Formats :** 5 .docx + 5 .pdf + README PDF. **Compatibilité :** Word 2010+, LibreOffice Writer, Google Docs.

*Modèles à adapter à votre contrat (CCAG/CCAP, FIDIC ou contrat privé).*""",
    en="""**Professional site paperwork in 2 minutes.** Five editable Word templates (in French): daily site diary, site meeting minutes with action log, site instruction / order, provisional or final acceptance certificate with snag list, non-conformance report. Styled headings, yellow fill-in fields, tick boxes, page numbers, logo placeholder. Includes print-ready PDFs.

**Formats:** 5 .docx + 5 .pdf + README PDF. **Works with:** Word 2010+, LibreOffice Writer, Google Docs.""",
    tags="journal de chantier, compte rendu de chantier, ordre de service, PV de réception, réserves, fiche de non-conformité, modèle Word BTP, conducteur de travaux, documents de chantier, site diary",
    price=12, bundle="Pack Conducteur de travaux (Documents + HSE) — suggestion **$22**",
    faq=[("Puis-je mettre mon logo ?", "Oui, remplacez « [Votre logo] Raison sociale » dans l'en-tête de chaque document."),
         ("Y a-t-il une version anglaise ?", "Pas dans la v1 (documents en français). Une version EN peut être ajoutée en v2."),
         ("Le PV de réception est-il juridiquement valable ?", "C'est un modèle : adaptez les mentions à votre contrat et à votre droit local, et faites-le valider si nécessaire.")],
    posts=["FR — Journal de chantier, CR de réunion, ordre de service, PV de réception, fiche de non-conformité : les 5 modèles Word que j'utilise, prêts à imprimer. Lien en bio.",
           "EN — Five clean site document templates (French): diary, meeting minutes, site instruction, acceptance certificate, NCR. Editable Word. Link in bio.",
           "FR — Réception de travaux : n'oubliez jamais le tableau des réserves avec délai de levée. Voici le modèle que je donne à mes étudiants. #chantier"],
    buyers="Conducteurs de travaux, chefs de chantier, petites entreprises, maîtres d'œuvre, étudiants en stage, enseignants Bac Pro / BTS.",
    promo="Groupes Facebook BTP, LinkedIn, WhatsApp d'anciens élèves et de collègues enseignants, Pinterest (aperçus PDF), carrousel TikTok photo mode.",
    upsell="Personnalisation au logo et aux couleurs de l'entreprise, version anglaise ou arabe, pack étendu (bon de livraison, fiche d'auto-contrôle, registre des visites).",
    estimate="**Estimation (hypothèse) :** 3 à 10 ventes/mois (~$35–120/mois) ; produit simple à expliquer, bon pour les packs."),

"checklists-hse-chantier": dict(
    title="Pack HSE Chantier — 13 check-lists sécurité, registre des incidents Excel, 6 affiches A4 (FR + EN)",
    subtitle="Contrôlez, enregistrez, affichez : tout le kit sécurité d'un petit chantier, adapté aux fortes chaleurs.",
    fr="""**Un chantier plus sûr, des contrôles traçables.** Imprimez les check-lists, suivez chaque incident dans Excel, affichez les consignes.

**Ce que vous obtenez**
- **13 check-lists** (FR et EN, Word + PDF) : EPI, échafaudages, fouilles et tranchées, électricité de chantier, levage, incendie, accueil sécurité, travail en hauteur, base vie, engins, coffrage/bétonnage, produits dangereux, **travail par forte chaleur** — 10 points chacune + actions correctives + signatures
- **Registre des incidents Excel** (FR + EN, exemple + vierge, 200 lignes) : types, gravité, actions, échéances, alerte « EN RETARD », taux de fréquence (TF) et taux de gravité (TG) automatiques, répartition par type
- **6 affiches A4 bilingues** : port des EPI, charges suspendues, fouille ouverte, forte chaleur, incendie, numéros utiles (pictogrammes originaux)

**Formats :** 2 .docx + 3 .pdf + 1 .xlsx + README PDF. **Compatibilité :** """ + COMPAT + """

*Documents d'aide : ils ne remplacent ni la réglementation applicable ni l'avis d'un préventeur qualifié.*""",
    en="""**Safer sites, traceable inspections.** 13 bilingual checklists (PPE, scaffolding, excavations, site electrics, lifting, fire, induction, work at height, welfare, plant, formwork/concreting, hazardous substances, extreme heat), an Excel incident register with automatic frequency and severity rates and overdue-action alerts, and 6 bilingual A4 posters with original pictograms.

**Formats:** 2 .docx + 3 .pdf + 1 .xlsx + README PDF. **Works with:** """ + COMPAT + """

*Aid documents — they do not replace applicable regulations or a qualified safety professional.*""",
    tags="HSE chantier, check-list sécurité, sécurité BTP, registre des accidents, taux de fréquence, EPI, échafaudage, safety checklist, construction safety, toolbox, affiches sécurité, forte chaleur",
    price=15, bundle="Pack Conducteur de travaux (Documents + HSE) — suggestion **$22**",
    faq=[("Les check-lists sont-elles conformes à la loi de mon pays ?", "Elles reprennent des bonnes pratiques générales ; complétez-les selon votre réglementation locale."),
         ("Comment sont calculés TF et TG ?", "TF = accidents avec arrêt × 1 000 000 / heures travaillées ; TG = jours d'arrêt × 1 000 / heures. Saisissez les heures en E6."),
         ("Puis-je modifier les affiches ?", "Les affiches sont en PDF prêtes à imprimer ; les numéros d'urgence se complètent à la main. Version modifiable sur demande.")],
    posts=["FR — 45 °C sur le chantier ? Check-list « travail par forte chaleur », affiche « buvez de l'eau » et 12 autres check-lists HSE, en FR et EN. Lien en bio.",
           "EN — Site safety kit: 13 checklists, an Excel incident register with frequency/severity rates, 6 bilingual posters. Print and use today. Link in bio.",
           "FR — Un presqu'accident non noté, c'est un accident qui attend. Le registre Excel calcule votre TF et vous alerte sur les actions en retard. #HSE #BTP"],
    buyers="Responsables HSE, entreprises sous-traitantes des grands projets (ports, routes, bâtiments), ONG qui gèrent des chantiers, écoles techniques, organismes de formation.",
    promo="LinkedIn (groupes HSE Afrique / Moyen-Orient), groupes Facebook sécurité au travail, WhatsApp des chefs de chantier, TikTok : « 3 erreurs de sécurité par forte chaleur ».",
    upsell="Formation sécurité / quart d'heure sécurité animé par Hamza, version aux couleurs de l'entreprise, audit HSE simple de chantier, traduction AR/SO des affiches.",
    estimate="**Estimation (hypothèse) :** 3 à 8 ventes/mois (~$45–120/mois) ; meilleure valeur perçue avec les entreprises qui doivent prouver leurs contrôles à un client."),
}


def write(slug, d):
    md = [f"# {d['title']}", "", f"**Subtitle / sous-titre :** {d['subtitle']}", "",
          f"**Suggested price (SUGGESTION — Hamza approves): ${d['price']} USD**", "",
          f"{COMPET}", "",
          f"**Suggested bundle:** {d['bundle']} · Full bundle « BTP Pro » (6 products) — see `products/bundle-btp-pro/listing.md`.", "",
          "## Files to upload on Payhip", "",
          f"- Product file: `{slug}-v1.zip`",
          "- Cover: `images/cover-1280x720.png`",
          "- Gallery: `images/preview-*.png`", "",
          "## Description (FR)", "", d["fr"], "",
          "## Description (EN)", "", d["en"], "",
          "## Tags", "", d["tags"], "",
          "## FAQ", ""]
    for q, a in d["faq"]:
        md += [f"**{q}**  ", a, ""]
    md += ["## Social posts (drafts — Hamza publishes)", ""]
    md += [f"{i}. {p}" for i, p in enumerate(d["posts"], 1)]
    md += ["", "## How to make money with this", "",
           f"- **Target buyers:** {d['buyers']}",
           f"- **Where to promote:** {d['promo']}",
           f"- **Upsells:** {d['upsell']}",
           f"- {d['estimate']}",
           "- Respect each platform's rules: no spam in groups (read group rules, post value first), no fake reviews, no bulk unsolicited messages.", "",
           "## Licence (shown to buyers)", "",
           "Personal or internal company use. Reselling, redistributing or sharing the files is not allowed. © The Thinking Shelf.", ""]
    with open(os.path.join(ROOT, slug, "listing.md"), "w") as f:
        f.write("\n".join(md))


BUNDLE = """# Bundle BTP Pro — 6 outils Excel & Word pour chiffrer, planifier, facturer et sécuriser vos chantiers

**Subtitle / sous-titre :** DQE automatique, sous-détail de prix, planning Gantt, situations de travaux, pack documents de chantier et pack HSE — en un seul téléchargement.

**Suggested bundle price (SUGGESTION — Hamza approves): $39 USD** (instead of $79 if bought separately — about 50 % off).
Launch idea (suggestion): $29 for the first 2 weeks or first 20 buyers, then $39.

## What's included

| # | Product | Separate price (suggestion) | Files |
|---|---|---|---|
| 1 | DQE Automatique Villa (FR + EN) | $14 | `dqe-villa-auto-v1.zip` |
| 2 | Sous-Détail de Prix BTP | $12 | `sous-detail-prix-v1.zip` |
| 3 | Planning Gantt Chantier (FR + EN) | $9 | `planning-gantt-chantier-v1.zip` |
| 4 | Situations de Travaux | $17 | `situations-travaux-v1.zip` |
| 5 | Pack Documents de Chantier (Word) | $12 | `pack-documents-chantier-v1.zip` |
| 6 | Pack HSE Chantier (FR + EN) | $15 | `checklists-hse-chantier-v1.zip` |
| | **Total if bought separately** | **$79** | |

Smaller bundles (suggestions): Pack Étude de prix (1 + 2) $22 · Pack Suivi de chantier (3 + 4) $22 · Pack Conducteur de travaux (5 + 6) $22.

On Payhip: create a **Bundle** product that groups the 6 existing products (Payhip delivers each file), or upload the 6 zips. Cover: reuse the 6 covers in a grid (`products/*/images/cover-1280x720.png`) or ask `content-studio` for a bundle visual.

## Description (FR)

**Toute la chaîne d'un chantier, du chiffrage à la réception.**
1. **Chiffrez** : DQE automatique par lots avec TVA, TTC et devise DJF/EUR/USD, et sous-détails de prix avec coefficient K.
2. **Planifiez** : diagramme de Gantt Excel qui se dessine tout seul, avec avancement et ligne du jour.
3. **Facturez** : attachements, situations de travaux et décomptes avec retenue de garantie et avance.
4. **Documentez** : journal de chantier, CR de réunion, ordre de service, PV de réception, fiche de non-conformité.
5. **Sécurisez** : 13 check-lists HSE, registre des incidents (TF/TG), 6 affiches A4.

Fichiers Excel avec formules protégées, cellules de saisie en jaune, exemples remplis + modèles vierges, mode d'emploi intégré. Compatibles Excel 2010+, LibreOffice 7+, Google Sheets/Docs. Aucune macro.

*Modèles d'aide au calcul — les résultats doivent être vérifiés par un professionnel qualifié. Prix et durées d'exemple indicatifs, à adapter.*

## Description (EN)

**The whole construction workflow, from pricing to handover.** Bill of quantities (FR + EN) with VAT and currency switch, unit-rate build-up with mark-up coefficient, automatic Excel Gantt (FR + EN), progress billing with retention and advance recovery, five site document templates, and a bilingual HSE kit (13 checklists, incident register, 6 posters). Works with Excel 2010+, LibreOffice 7+, Google Sheets/Docs. No macros.

## Tags

BTP, construction templates, DQE, BoQ, étude de prix, sous-détail de prix, planning Gantt, situation de travaux, décompte, journal de chantier, PV de réception, HSE, sécurité chantier, conducteur de travaux, Excel construction

## FAQ

**Puis-je acheter un seul produit ?** Oui, chaque outil est aussi vendu séparément.
**Les mises à jour sont-elles incluses ?** Les corrections de la v1 sont envoyées gratuitement aux acheteurs via Payhip (suggestion à confirmer par Hamza).
**Puis-je l'utiliser pour mes clients ?** Oui (usage interne/professionnel), mais pas revendre ni partager les fichiers.

## Social posts (drafts — Hamza publishes)

1. FR — Chiffrer, planifier, facturer, documenter, sécuriser : 6 outils Excel/Word pour vos chantiers dans un seul pack. Lien en bio.
2. EN — Six construction templates in one bundle: BoQ, unit rates, Gantt, progress billing, site documents, HSE kit. Link in bio.
3. FR — Étudiants en génie civil : le pack que j'aurais aimé avoir en stage. Exemples remplis + modèles vierges. #BTP #génieCivil

## How to make money with this

- **Target buyers:** small and mid-size contractors, freelance engineers and quantity surveyors, site managers, civil engineering students and teachers (Bac Pro, BTS, licence), NGOs managing construction projects.
- **Where to promote:** LinkedIn (weekly carousel showing one tool), Facebook BTP groups in francophone Africa and the Middle East (follow group rules), WhatsApp groups of engineers / alumni / LIC colleagues, TikTok/Shorts demos (each tool = one 20-second video, made by `content-studio`), Pinterest previews, link in Hamza's portfolio sites.
- **Upsells:** custom DQE / métré from the client's plans (main income stream 1), custom version with the company's logo and lots, set-up of situations on a real contract, HSE awareness session, schedule made in ChiefPlanner.
- **Realistic estimate (assumption, not a promise):** 1 to 5 bundle sales/month after 2–3 months of regular content (~$40–195/month), plus single-product sales. The bundle mainly raises the average basket; the real money is in the custom services it brings.
"""

if __name__ == "__main__":
    for slug, d in L.items():
        write(slug, d)
        print("listing", slug)
    os.makedirs(os.path.join(ROOT, "bundle-btp-pro"), exist_ok=True)
    with open(os.path.join(ROOT, "bundle-btp-pro", "listing.md"), "w") as f:
        f.write(BUNDLE)
    print("bundle done")
