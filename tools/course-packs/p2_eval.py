# -*- coding: utf-8 -*-
"""Pack 2 — Évaluation + corrigé."""
import os, math
import pert
from lib import pf, r2, fri
from common import d2

SHORT = "Chantier — Évaluation"
NET = {"A": dict(d=2, pred=[], nom="Implantation"), "B": dict(d=4, pred=["A"], nom="Fondations"),
       "C": dict(d=3, pred=["A"], nom="Approvisionnement agglos"), "D": dict(d=5, pred=["B"], nom="Élévation des murs"),
       "E": dict(d=2, pred=["B", "C"], nom="Réseaux sous dallage"), "F": dict(d=3, pred=["D", "E"], nom="Chaînage + dalle")}
LOTS = [("Terrassement", 1500000, 1.00), ("Gros œuvre", 7500000, 0.40), ("Finitions", 3000000, 0.00)]


def compute():
    R = {}
    R["cum_l"] = [r2(m * p) for (_, m, p) in LOTS]
    R["cum"] = r2(sum(R["cum_l"])); R["prev"] = 1950000
    R["per"] = r2(R["cum"] - R["prev"]); R["rg"] = r2(R["per"] * 0.05); R["av"] = r2(R["per"] * 0.10)
    R["net"] = r2(R["per"] - R["rg"] - R["av"])
    R["res"], R["end"], R["order"], _ = pert.solve(NET)
    R["crit"] = [k for k in R["order"] if R["res"][k]["mt"] == 0]
    R["h"] = r2(180 * 1.2); R["j"] = math.ceil(R["h"] / 16 - 1e-9); R["n9"] = math.ceil(R["h"] / (9 * 8) - 1e-9)
    R["tf"] = r2(1 * 1e6 / 52800); R["tg"] = r2(12 * 1e3 / 52800)
    return R


def figures(fd, R):
    return {"net": pert.draw_network(NET, R["res"], os.path.join(fd, "p2eval_net.png"), w=8, h=3.2, rows={"C": -1, "E": -1, "B": 0, "D": 0})}


def sujet(out, R):
    d = d2("ÉVALUATION", "Évaluation — Organisation de chantier", "Durée : 2 heures — Noté sur 20", SHORT, student=True)
    d.table(["Durée", "Barème", "Documents", "Matériel"], [["2 h", "A 4 — B 4 — C 6 — D 3 — E 3", "Fiches de synthèse autorisées",
                                                            "Calculatrice"]], [2.0, 6.4, 5.2, 3.8], align="cccc")
    d.box("consigne", ["- Formule → application numérique → résultat avec unité.", "- Les parties sont indépendantes."])
    d.ex("Partie A — Acteurs et documents (4 points)")
    d.numbered(["(1 pt) Définir MOA et MOE ; donner un exemple de chacun.",
                "(1 pt) Différence entre CCAP et CCTP.",
                "(1 pt) À quoi sert un ordre de service de démarrage ?",
                "(1 pt) Qu'est-ce qu'une réserve à la réception ?"])
    d.lines(5)
    d.ex("Partie B — Situation de travaux (4 points)")
    d.p("Marché de **12 000 000 DJF HT**. Retenue de garantie 5 % ; avance de démarrage remboursée en retenant 10 % de chaque "
        "situation. Cumul de la situation n° 1 : **1 950 000 DJF HT**. Avancement cumulé à la fin du mois 2 :")
    d.table(["Lot", "Montant (DJF HT)", "Avancement cumulé"], [[n, fri(m), f"{int(p*100)} %"] for (n, m, p) in LOTS],
            [6.0, 5.6, 5.8], align="lrc")
    d.numbered(["(1,5 pt) Montant cumulé fin du mois 2.", "(1 pt) Montant de la période.",
                "(1,5 pt) Retenue de garantie, remboursement d'avance, net à payer HT."])
    d.lines(5)
    d.ex("Partie C — Planning (6 points)")
    d.table(["Code", "Tâche", "Durée (j)", "Antécédents"], [[k, v["nom"], str(v["d"]), ", ".join(v["pred"]) or "—"] for k, v in NET.items()],
            [1.6, 7.6, 2.6, 5.6], align="clcc")
    d.numbered(["(2 pts) Tracer le réseau et calculer les dates au plus tôt.", "(2 pts) Calculer les dates au plus tard et les marges totales.",
                "(1 pt) Donner la durée et le chemin critique.", "(1 pt) La livraison des agglos (C) prend 6 jours de retard : conséquence ?"])
    d.lines(8)
    d.ex("Partie D — Rendements (3 points)")
    d.p("Carrelage : **180 m²**, temps unitaire **1,2 h/m²**, journée de 8 h.")
    d.numbered(["(1,5 pt) Durée avec 2 carreleurs.", "(1,5 pt) Combien de carreleurs pour finir en 9 jours ?"])
    d.lines(4)
    d.ex("Partie E — Sécurité et qualité (3 points)")
    d.numbered(["(1 pt) Sur un chantier : 52 800 h travaillées, 1 accident avec arrêt de 12 jours. Calculer TF et TG.",
                "(1 pt) Donner deux EPC pour le travail en rive de dalle et en fouille profonde.",
                "(1 pt) Qu'est-ce qu'un point d'arrêt ? Donner un exemple."])
    d.lines(5)
    return d.save(os.path.join(out, "P2-07_Evaluation.docx"))


def corrige(out, F_, R):
    d = d2("CORRIGÉ", "Corrigé — Évaluation organisation de chantier", "Corrigé et barème", SHORT)
    d.ex("Partie A (4 points)")
    d.step("A1.", "**MOA** : celui qui commande et paie l'ouvrage (ex. une mairie, un particulier). **MOE** : celui qui conçoit et "
                  "dirige les travaux pour le MOA (ex. un architecte, un BET).")
    d.step("A2.", "**CCAP** : clauses administratives et financières (délais, paiements, pénalités, garanties). **CCTP** : clauses "
                  "techniques (matériaux, mise en œuvre, contrôles).")
    d.step("A3.", "Il donne l'ordre officiel de commencer et **fixe la date de départ du délai** contractuel.")
    d.step("A4.", "Un défaut ou une non-finition constaté à la réception, que l'entreprise doit corriger (dans un délai fixé).")
    d.ex("Partie B (4 points)")
    d.step("B1.", " ; ".join(f"{n} : {fri(m)} × {int(p*100)} % = {fri(c)}" for (n, m, p), c in zip(LOTS, R["cum_l"])))
    d.result(f"Cumul = {fri(R['cum'])} DJF HT")
    d.step("B2.", f"Période = {fri(R['cum'])} – 1 950 000 = **{fri(R['per'])} DJF HT**")
    d.step("B3.", f"RG = {fri(R['rg'])} ; avance = {fri(R['av'])}")
    d.result(f"Net à payer = {fri(R['per'])} – {fri(R['rg'])} – {fri(R['av'])} = {fri(R['net'])} DJF HT")
    d.ex("Partie C (6 points)")
    d.fig(F_["net"], 14, "Réseau corrigé")
    res = R["res"]
    d.table(["Tâche", "d", "DTO", "FTO", "DTA", "FTA", "MT"],
            [[k, str(NET[k]["d"]), str(res[k]["es"]), str(res[k]["ef"]), str(res[k]["ls"]), str(res[k]["lf"]), str(res[k]["mt"])] for k in NET],
            [2.0, 1.6, 2.4, 2.4, 2.4, 2.4, 2.0], align="c" * 7)
    d.result(f"Durée {R['end']} jours ; chemin critique {' – '.join(R['crit'])}")
    d.step("C4.", f"C a une marge totale de {res['C']['mt']} jours ; 6 jours de retard → la fin recule de 6 – {res['C']['mt']} = "
                  f"**{6 - res['C']['mt']} jours** (nouveau chemin critique A – C – E – F).")
    d.ex("Partie D (3 points)")
    d.step("D1.", f"Heures = 180 × 1,2 = {pf(R['h'])} h ; durée = {pf(R['h'])} ÷ (2 × 8) = {pf(R['h']/16)} → **{R['j']} jours**")
    d.step("D2.", f"n = {pf(R['h'])} ÷ (9 × 8) = {pf(R['h']/72)} → **{R['n9']} carreleurs**")
    d.ex("Partie E (3 points)")
    d.step("E1.", f"TF = 1 × 1 000 000 ÷ 52 800 = **{pf(R['tf'])}** ; TG = 12 × 1 000 ÷ 52 800 = **{pf(R['tg'])}**")
    d.step("E2.", "Rive de dalle : **garde-corps** (ou filet). Fouille profonde : **blindage** ou talutage + balisage.")
    d.step("E3.", "Étape qu'on ne peut pas dépasser sans contrôle et accord écrit. Exemple : réception des armatures avant bétonnage.")
    return d.save(os.path.join(out, "P2-07_Corrige_Evaluation.docx"))


def build(out, fd):
    R = compute()
    F_ = figures(fd, R)
    return [sujet(out, R), corrige(out, F_, R)], R
