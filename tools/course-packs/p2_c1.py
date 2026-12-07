# -*- coding: utf-8 -*-
"""Pack 2 — Cours 1 : acteurs et documents du marché."""
import os, datetime as dt
import matplotlib.pyplot as plt
import figs as F
from lib import pf, r2, fri
from common import d2, td_consignes, corr_intro

SHORT = "Chantier C1 — Acteurs et documents"


def figures(fd):
    fig, ax = plt.subplots(figsize=(8.5, 5.0)); ax.axis("off"); ax.set_aspect("equal")
    B = [("MOA\nMaître d'ouvrage\n(le client qui paie)", 3.6, 6.2, F.NAVY, "white"),
         ("MOE\nMaître d'œuvre\n(architecte, BET)", 0.0, 3.6, F.LIGHT, F.NAVY),
         ("Bureau de contrôle", 3.6, 3.6, F.LIGHT, F.NAVY),
         ("Coordonnateur\nSécurité (SPS)", 7.2, 3.6, F.LIGHT, F.NAVY),
         ("ENTREPRISE\ntitulaire du marché", 3.6, 1.0, "#FFF4D6", F.NAVY),
         ("Sous-traitants", 0.6, -1.4, "white", F.NAVY), ("Fournisseurs", 3.6, -1.4, "white", F.NAVY),
         ("Loueurs de matériel", 6.6, -1.4, "white", F.NAVY)]
    W, H = 2.8, 1.25
    for (s, x, y, fc, col) in B:
        F.bbox(ax, x, y, W, H, s, fc=fc, color=col, size=8)
    c = lambda x, y: (x + W / 2, y + H / 2)
    def link(a, b, lab="", col=F.NAVY, ls="-"):
        (x1, y1), (x2, y2) = a, b
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=col, lw=1, ls=ls))
        if lab:
            F.text(ax, (x1 + x2) / 2, (y1 + y2) / 2, lab, size=7, bg="white")
    link((4.2, 6.2), (1.4, 4.85), "contrat de\nmaîtrise d'œuvre")
    link((5.0, 6.2), (5.0, 4.85), "mission de\ncontrôle")
    link((5.8, 6.2), (8.6, 4.85), "mission SPS")
    link((6.4, 6.6), (6.4, 2.25), "MARCHÉ de travaux", col=F.RED)
    link((1.4, 3.6), (4.0, 2.25), "dirige, vérifie,\nordres de service", ls="--")
    link((4.4, 1.0), (2.0, -0.15), "contrat de\nsous-traitance")
    link((5.0, 1.0), (5.0, -0.15), "commandes")
    link((5.6, 1.0), (8.0, -0.15), "location")
    ax.set_xlim(-0.5, 10.5); ax.set_ylim(-1.8, 7.7)
    out = {"acteurs": F.save(fig, os.path.join(fd, "p2c1_acteurs.png"))}

    fig, ax = plt.subplots(figsize=(9.5, 1.9)); ax.axis("off")
    steps = ["Programme\n& études\n(APS, APD)", "DCE &\nappel\nd'offres", "Analyse\n& attribution", "Ordre de\nservice\n(démarrage)",
             "Préparation\nde chantier", "Exécution\n(réunions,\nsituations)", "Réception\n(réserves)", "Garanties"]
    for i, s in enumerate(steps):
        F.bbox(ax, i * 1.25, 0, 1.1, 1.0, s, fc=F.NAVY if i in (3, 6) else F.LIGHT,
               color="white" if i in (3, 6) else F.NAVY, size=7)
        if i:
            F.arrow(ax, i * 1.25 - 0.14, 0.5, i * 1.25 - 0.02, 0.5)
    ax.set_xlim(-0.1, 10.0); ax.set_ylim(-0.1, 1.1); ax.set_aspect("equal")
    out["phases"] = F.save(fig, os.path.join(fd, "p2c1_phases.png"))
    return out


def compute():
    R = {}
    R["e3_lines"] = [("Installation de chantier", "ens", 1, 450000), ("Fouilles en rigole", "m³", 17.47, 3000),
                     ("Béton de semelles filantes", "m³", 4.55, 45000), ("Maçonnerie agglos 20", "m²", 101.55, 6500),
                     ("Enduit extérieur", "m²", 124.50, 2000), ("Carrelage 60 × 60 fourni et posé", "m²", 75.93, 4500)]
    R["e3_m"] = [r2(q * p) for (_, _, q, p) in R["e3_lines"]]
    R["e3_ht"] = r2(sum(R["e3_m"]))
    R["e3_tva"] = r2(R["e3_ht"] * 0.10)
    R["e3_ttc"] = r2(R["e3_ht"] + R["e3_tva"])
    # Ex4 situation
    lots = [("Terrassement – fondations", 2400000, 1.00), ("Gros œuvre", 9600000, 0.60), ("Second œuvre", 6000000, 0.10)]
    R["e4_lots"] = lots
    R["e4_cum_l"] = [r2(m * p) for (_, m, p) in lots]
    R["e4_cum"] = r2(sum(R["e4_cum_l"]))
    R["e4_prev"] = 5220000
    R["e4_per"] = r2(R["e4_cum"] - R["e4_prev"])
    R["e4_rg"] = r2(R["e4_per"] * 0.05)
    R["e4_av"] = r2(R["e4_per"] * 0.10)
    R["e4_net"] = r2(R["e4_per"] - R["e4_rg"] - R["e4_av"])
    R["e4_marche"] = sum(m for (_, m, _) in lots)
    R["e4_avance"] = r2(R["e4_marche"] * 0.10)
    R["e4_pct"] = r2(R["e4_cum"] / R["e4_marche"] * 100)
    # Ex5
    os_ = dt.date(2026, 1, 15)
    R["e5_fin"] = os_ + dt.timedelta(days=240)
    R["e5_reel"] = dt.date(2026, 10, 5)
    R["e5_retard"] = (R["e5_reel"] - R["e5_fin"]).days
    R["e5_pen"] = r2(24500000 * R["e5_retard"] / 1000)
    R["e5_plaf"] = r2(24500000 * 0.05)
    R["e5_jmax"] = int(R["e5_plaf"] // (24500000 / 1000))
    return R


def cours(out, F_, R):
    d = d2("COURS", "Les acteurs et les documents du marché", "Cours 1/5 — Qui fait quoi ? Quel document dit quoi ?", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- nommer les **acteurs** d'une opération de construction et leur rôle ;",
                   "- situer les **phases** d'une opération, de l'étude à la garantie ;",
                   "- utiliser les **pièces du marché** (RC, AE, CCAP, CCTP, BPU, DQE, plans) ;",
                   "- comprendre les **documents de chantier** (OS, compte rendu, attachement, situation, PV de réception) ;",
                   "- calculer un **DQE**, une **situation de travaux** et des **pénalités de retard**."])
    d.box("prereq", ["- Savoir lire un plan et un devis simple.", "- Pourcentages et règle de trois."])
    d.box("info", ["Une mairie veut construire un centre de santé. Elle ne construit pas elle-même : elle choisit un architecte, "
                   "lance un appel d'offres, signe un marché avec une entreprise, puis paie les travaux au fur et à mesure. "
                   "Le conducteur de travaux de l'entreprise doit connaître **chaque acteur** et **chaque document**."])

    d.h1("Les acteurs de l'acte de construire")
    d.fig(F_["acteurs"], 11.5, "Figure 1 — Les acteurs et leurs relations contractuelles")
    d.table(["Acteur", "Rôle", "Exemples"], [
        ["**Maître d'ouvrage (MOA)**", "Commande l'ouvrage, le finance, le réceptionne. C'est le client.",
         "particulier, mairie, ministère, ONG, promoteur"],
        ["**Maître d'œuvre (MOE)**", "Conçoit le projet, prépare le dossier d'appel d'offres, dirige et contrôle les travaux "
                                     "pour le MOA.", "architecte, bureau d'études techniques (BET)"],
        ["**Bureau de contrôle**", "Vérifie la solidité et la sécurité de l'ouvrage (avis sur plans, visites).", "organisme agréé"],
        ["**Coordonnateur SPS**", "Organise la sécurité quand plusieurs entreprises travaillent ensemble (PGC).",
         "ingénieur sécurité indépendant"],
        ["**Entreprise titulaire**", "Exécute les travaux selon le marché, dans le délai et au prix convenus.",
         "entreprise générale, groupement"],
        ["**Sous-traitant**", "Réalise une partie des travaux pour le titulaire (accepté par le MOA).", "électricien, étancheur"],
        ["**Fournisseurs, loueurs**", "Livrent matériaux et matériel ; pas de lien avec le MOA.", "cimenterie, négoce, loueur de grue"]],
        [4.2, 8.6, 4.6], size=9)

    d.h1("Les phases d'une opération")
    d.fig(F_["phases"], 16.5, "Figure 2 — Du programme à la garantie")
    d.bullets(["**Études** : esquisse, avant-projet sommaire (APS), avant-projet détaillé (APD), permis de construire.",
               "**DCE** (dossier de consultation des entreprises) puis **appel d'offres** : les entreprises remettent une offre.",
               "**Attribution** : le MOA choisit l'offre la plus avantageuse et signe le marché.",
               "**Ordre de service (OS)** de démarrage : il fixe la date de début ; **le délai court à partir de cette date**.",
               "**Préparation** (souvent 15 à 30 jours) : installation, plans d'exécution, PIC, planning, PPSPS.",
               "**Exécution** : réunions de chantier hebdomadaires, comptes rendus, situations mensuelles.",
               "**Réception** : le MOA accepte l'ouvrage, avec ou sans **réserves** (défauts à corriger).",
               "**Garanties** : garantie de parfait achèvement (souvent 1 an), puis garanties plus longues selon la loi du pays."])

    d.h1("Les pièces du marché")
    d.table(["Pièce", "Nom complet", "Elle répond à la question…"], [
        ["**RC**", "Règlement de la consultation", "Comment répondre à l'appel d'offres ? (date limite, critères de choix)"],
        ["**AE**", "Acte d'engagement", "Qui s'engage, pour quel prix total et quel délai ? (signé)"],
        ["**CCAP**", "Cahier des clauses administratives particulières", "Quelles règles de paiement, de délai, de pénalités, de garantie ?"],
        ["**CCTP**", "Cahier des clauses techniques particulières", "Quels matériaux, quelle qualité, comment exécuter ?"],
        ["**BPU**", "Bordereau des prix unitaires", "Combien coûte **une unité** de chaque ouvrage ? (en chiffres et en lettres)"],
        ["**DQE**", "Détail quantitatif estimatif", "Quantités × prix unitaires = montant estimé du marché"],
        ["**DPGF**", "Décomposition du prix global et forfaitaire", "Même rôle que le DQE pour un marché à prix forfaitaire"],
        ["**Plans**", "Plans d'architecte et de structure", "Quoi construire, où, avec quelles dimensions ?"]], [1.8, 6.0, 9.6], size=9)
    d.box("method", ["En cas de contradiction entre les pièces, le marché fixe un **ordre de priorité** (souvent : AE, CCAP, CCTP, "
                     "BPU, plans, DQE). Dans un BPU, quand le prix **en chiffres** et le prix **en lettres** sont différents, "
                     "c'est en général **le prix en lettres** qui fait foi. Toujours vérifier dans le CCAP du marché."],
          title="✎ MÉTHODE — Quelle pièce l'emporte ?")
    d.h2("Prix unitaire et prix forfaitaire")
    d.bullets(["**Marché à prix unitaires** : on paie les **quantités réellement exécutées** (métrées) × prix du BPU. "
               "Le DQE n'est qu'une estimation.",
               "**Marché à prix global et forfaitaire** : le prix est fixé une fois pour toutes ; l'entreprise prend le risque "
               "des quantités (sauf modification demandée par le MOA)."])

    d.h1("Les documents du chantier")
    d.table(["Document", "Qui l'établit ?", "À quoi il sert"], [
        ["Ordre de service (OS)", "MOE / MOA", "Donner un ordre officiel : démarrer, arrêter, modifier, travaux en plus"],
        ["Compte rendu de chantier", "MOE (ou conducteur de travaux)", "Garder la trace des décisions de la réunion hebdomadaire"],
        ["Journal de chantier", "Entreprise", "Noter chaque jour : météo, effectifs, livraisons, incidents"],
        ["Attachement", "Entreprise + MOE (contradictoire)", "Constater les quantités exécutées (surtout ouvrages cachés)"],
        ["Situation de travaux", "Entreprise, vérifiée par le MOE", "Demander le paiement mensuel des travaux réalisés"],
        ["PV de réception", "MOA", "Accepter l'ouvrage, lister les réserves"],
        ["DOE", "Entreprise", "Dossier des ouvrages exécutés : plans « tels que construits », notices"]], [4.2, 4.6, 8.6], size=9)

    d.h1("L'argent du marché : avance, situations, retenues, pénalités")
    d.box("method", ["- **Avance de démarrage** : somme versée au début (exemple : 10 % du marché), puis **remboursée** en la retenant "
                     "sur les situations suivantes (exemple : 10 % de chaque situation).",
                     "- **Situation mensuelle** : montant des travaux faits depuis le début (cumul) – cumul de la situation précédente "
                     "= **montant de la période**.",
                     "- **Retenue de garantie** : souvent **5 %** de chaque paiement, rendue à la fin de la garantie de parfait achèvement "
                     "(ou remplacée par une caution bancaire).",
                     "- **Pénalités de retard** : exemple courant **1/1 000 du montant du marché par jour de retard**, avec un plafond "
                     "(exemple : 5 % du marché).",
                     "= Net à payer (HT) = montant de la période – retenue de garantie – remboursement d'avance – pénalités"],
          title="✎ MÉTHODE — Calculer un paiement")
    d.p("*Les pourcentages ci-dessus sont des exemples fréquents. Les vrais taux sont écrits dans le CCAP de chaque marché "
        "et dans la réglementation des marchés de chaque pays.*", size=9, color="555555")

    d.h1("Vocabulaire à retenir", number=False)
    d.table(["Sigle", "Sens"], [["DCE", "Dossier de consultation des entreprises"], ["OS", "Ordre de service"],
                                ["PGC / PPSPS", "Plan général de coordination / plan particulier de sécurité (cours 5)"],
                                ["HT / TTC", "Hors taxes / toutes taxes comprises"], ["DOE", "Dossier des ouvrages exécutés"]],
            [4.0, 13.4])

    d.h1("Fiche de synthèse — Cours 1", number=False, page_break=True)
    d.box("retenir", ["- **MOA** = le client qui paie ; **MOE** = conçoit et dirige pour le MOA ; **entreprise** = exécute.",
                      "- Bureau de contrôle = solidité ; coordonnateur **SPS** = sécurité inter-entreprises.",
                      "- Phases : études → DCE → appel d'offres → attribution → **OS** → préparation → exécution → **réception** → garanties.",
                      "- **CCAP** = règles administratives et financières ; **CCTP** = règles techniques ; **BPU** = prix d'une unité ; "
                      "**DQE** = quantités × PU.",
                      "- BPU : en cas de désaccord chiffres / lettres, en général **les lettres** font foi.",
                      "- Prix unitaires : on paie les quantités réelles ; forfait : prix fixé d'avance.",
                      "- Situation : **cumul – cumul précédent = montant de la période**.",
                      "- Net à payer = période – retenue de garantie (souvent 5 %) – remboursement d'avance – pénalités.",
                      "- Délai : il court à partir de la date de l'**OS** de démarrage."],
          title="★ L'ESSENTIEL")
    return d.save(os.path.join(out, "P2-01_Cours_Acteurs_et_documents.docx"))


def td(out, F_, R):
    d = d2("TRAVAUX DIRIGÉS", "TD 1 — Acteurs et documents du marché", "5 exercices progressifs", SHORT, student=True)
    td_consignes(d)
    d.ex("Exercice 1 ★ — Qui fait quoi ?")
    d.p("Relier chaque action à l'acteur qui la réalise : **MOA, MOE, bureau de contrôle, coordonnateur SPS, entreprise, sous-traitant**.")
    d.table(["Action", "Acteur"], [["a) Signe le PV de réception et paie les travaux", ""],
                                   ["b) Rédige le CCTP et dirige les réunions de chantier", ""],
                                   ["c) Rédige le plan général de coordination (PGC)", ""],
                                   ["d) Rédige le PPSPS et exécute le gros œuvre", ""],
                                   ["e) Donne un avis sur la solidité des plans de structure", ""],
                                   ["f) Pose l'étanchéité pour le compte de l'entreprise générale", ""]], [12.4, 5.0])
    d.ex("Exercice 2 ★ — Dans quelle pièce chercher ?")
    d.p("Pour chaque question du chef de chantier, donner la pièce du marché à consulter.")
    d.table(["Question", "Pièce"], [["a) Quel dosage de béton pour les semelles ?", ""],
                                    ["b) Quel est le montant de la retenue de garantie ?", ""],
                                    ["c) Combien est payé 1 m² de carrelage ?", ""],
                                    ["d) Quelle est la date limite de remise des offres ?", ""],
                                    ["e) Quel délai global l'entreprise a-t-elle signé ?", ""]], [12.4, 5.0])
    d.ex("Exercice 3 ★★ — Établir un DQE")
    d.p("À partir du BPU et des quantités du métré, compléter le DQE (prix en DJF). Taxe : **10 %** (taux d'exemple).")
    d.table(["N°", "Désignation", "U", "Quantité", "PU", "Montant"],
            [[str(i), a, u, pf(q) if u != "ens" else "1", fri(p), ""] for i, (a, u, q, p) in enumerate(R["e3_lines"], 1)] +
            [["", "**Total HT**", "", "", "", ""], ["", "**Taxe 10 %**", "", "", "", ""], ["", "**Total TTC**", "", "", "", ""]],
            [0.9, 6.9, 1.0, 2.3, 2.4, 3.9], align="clccrr")
    d.p("Question complémentaire : dans le BPU, le prix de la maçonnerie est écrit « 6 500 » en chiffres et « six mille cinq "
        "cents francs » en lettres. Si les lettres disaient « six mille francs », quel prix appliquer en général ?")
    d.lines(2)
    d.ex("Exercice 4 ★★ — Situation de travaux n° 3")
    d.p(f"Marché de **{fri(R['e4_marche'])} DJF HT**. Avance de démarrage : 10 %, remboursée en retenant 10 % de chaque situation. "
        "Retenue de garantie : 5 %. Montant cumulé de la situation n° 2 : **5 220 000 DJF HT**.")
    d.table(["Lot", "Montant du lot (DJF HT)", "Avancement cumulé fin du mois 3"],
            [[n, fri(m), f"{int(p*100)} %"] for (n, m, p) in R["e4_lots"]], [6.0, 5.6, 5.8], align="lrc")
    d.numbered(["Calculer le montant de l'avance de démarrage versée au début.",
                "Calculer le montant cumulé des travaux à la fin du mois 3, et le pourcentage d'avancement global.",
                "Calculer le montant de la période (situation n° 3).",
                "Calculer la retenue de garantie, le remboursement d'avance et le net à payer HT."])
    d.lines(6)
    d.ex("Exercice 5 ★★★ — Délai et pénalités de retard")
    d.p("Marché de **24 500 000 DJF HT**, délai d'exécution **240 jours calendaires**. L'OS de démarrage fixe le début au "
        "**15/01/2026**. On admet que la date de fin contractuelle = date de début + 240 jours. Les travaux sont achevés le "
        "**05/10/2026**. CCAP : pénalité de **1/1 000 du montant du marché par jour calendaire** de retard, plafonnée à **5 %** du marché.")
    d.numbered(["Calculer la date de fin contractuelle.", "Calculer le nombre de jours de retard.",
                "Calculer la pénalité et vérifier le plafond.", "À partir de combien de jours de retard le plafond est-il atteint ?",
                "Citer deux raisons qui peuvent justifier une prolongation de délai (sans pénalité) si elles sont acceptées par OS."])
    d.lines(6)
    return d.save(os.path.join(out, "P2-01_TD_Acteurs_et_documents.docx"))


def corrige(out, F_, R):
    d = d2("CORRIGÉ", "Corrigé TD 1 — Acteurs et documents", "Corrigé détaillé, étape par étape", SHORT)
    corr_intro(d, "TD 1")
    d.ex("Exercice 1 — Qui fait quoi ?")
    d.table(["Action", "Acteur"], [["a) PV de réception, paiement", "**MOA**"], ["b) CCTP, réunions de chantier", "**MOE**"],
                                   ["c) PGC", "**Coordonnateur SPS**"], ["d) PPSPS, gros œuvre", "**Entreprise**"],
                                   ["e) Avis sur la solidité", "**Bureau de contrôle**"], ["f) Étanchéité pour l'entreprise", "**Sous-traitant**"]],
            [11.4, 6.0])
    d.ex("Exercice 2 — Dans quelle pièce chercher ?")
    d.p("a) **CCTP** ; b) **CCAP** ; c) **BPU** ; d) **RC** ; e) **AE** (acte d'engagement).")
    d.ex("Exercice 3 — DQE")
    rows = [[str(i), a, u, pf(q) if u != "ens" else "1", fri(p), fri(m)]
            for i, ((a, u, q, p), m) in enumerate(zip(R["e3_lines"], R["e3_m"]), 1)]
    rows += [["", "**Total HT**", "", "", "", f"**{fri(R['e3_ht'])}**"], ["", "Taxe 10 %", "", "", "", fri(R["e3_tva"])],
             ["", "**Total TTC**", "", "", "", f"**{fri(R['e3_ttc'])}**"]]
    d.table(["N°", "Désignation", "U", "Quantité", "PU", "Montant"], rows, [0.9, 6.9, 1.0, 2.3, 2.4, 3.9], align="clccrr", bold_last=True)
    d.calc(f"Exemple ligne 4 : 101,55 × 6 500 = {fri(R['e3_m'][3])} DJF")
    d.result(f"Total TTC = {fri(R['e3_ttc'])} DJF")
    d.step("Complément :", "en général c'est le **prix en lettres** qui fait foi : on appliquerait 6 000 DJF/m² (et l'erreur "
                           "serait corrigée dans le DQE). Vérifier toujours la règle écrite dans le CCAP / RC.")
    d.ex("Exercice 4 — Situation n° 3")
    d.step("1.", f"Avance = {fri(R['e4_marche'])} × 10 %")
    d.result(f"{fri(R['e4_avance'])} DJF")
    d.step("2.", " ; ".join(f"{n} : {fri(m)} × {int(p*100)} % = {fri(c)}" for (n, m, p), c in zip(R["e4_lots"], R["e4_cum_l"])))
    d.calc(f"Cumul = {fri(R['e4_cum'])} DJF ; avancement = {fri(R['e4_cum'])} ÷ {fri(R['e4_marche'])} = {pf(R['e4_pct'])} %")
    d.step("3.", f"Période = {fri(R['e4_cum'])} – 5 220 000")
    d.result(f"{fri(R['e4_per'])} DJF HT")
    d.step("4.", f"Retenue de garantie = {fri(R['e4_per'])} × 5 % = {fri(R['e4_rg'])} ; remboursement d'avance = "
                 f"{fri(R['e4_per'])} × 10 % = {fri(R['e4_av'])}")
    d.result(f"Net à payer = {fri(R['e4_per'])} – {fri(R['e4_rg'])} – {fri(R['e4_av'])} = {fri(R['e4_net'])} DJF HT")
    d.ex("Exercice 5 — Délai et pénalités")
    fin = R["e5_fin"].strftime("%d/%m/%Y")
    d.step("1.", "15/01/2026 + 240 jours : il reste 16 jours en janvier, puis 28 (fév.) + 31 + 30 + 31 + 30 + 31 + 31 = 212 → "
                 "total 228 jours au 31/08 ; il manque 12 jours")
    d.result(f"Fin contractuelle : {fin}")
    d.step("2.", f"Du {fin} au 05/10/2026 : 18 jours (septembre) + 5 jours (octobre)")
    d.result(f"{R['e5_retard']} jours de retard")
    d.step("3.", f"Pénalité = 24 500 000 × {R['e5_retard']} ÷ 1 000 = {fri(R['e5_pen'])} DJF ; plafond = 5 % × 24 500 000 = "
                 f"{fri(R['e5_plaf'])} DJF")
    d.result(f"{fri(R['e5_pen'])} DJF < plafond → pénalité appliquée : {fri(R['e5_pen'])} DJF")
    d.step("4.", f"1 jour = 24 500 DJF ; {fri(R['e5_plaf'])} ÷ 24 500 = {R['e5_jmax']} jours")
    d.result(f"Plafond atteint à partir de {R['e5_jmax']} jours de retard")
    d.step("5.", "Exemples : travaux supplémentaires commandés par OS ; intempéries exceptionnelles prévues au CCAP ; "
                 "retard de paiement ou d'une autre entreprise imputable au MOA ; ajournement ordonné par le MOA.")
    return d.save(os.path.join(out, "P2-01_Corrige_TD_Acteurs_et_documents.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_, R), corrige(out, F_, R)], R
