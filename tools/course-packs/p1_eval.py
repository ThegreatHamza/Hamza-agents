# -*- coding: utf-8 -*-
"""Pack 1 — Évaluation finale + corrigé : avant-métré complet d'une boutique."""
import os, math
import figs as F
from lib import pf, r2, fri
from common import d1, avant_projet_note

SHORT = "Métré — Évaluation finale"


def figures(fd):
    fig, ax = F.new(7.5, 5.6)
    rooms = [(0.2, 0.2, 7.8, 5.8, "Boutique\n(une seule pièce)")]
    ops = [(2.9, 0.0, 2.4, 0.2, "P"), (0.0, 2.3, 0.2, 1.2, "F"), (8.0, 2.3, 0.2, 1.2, "F"), (5.8, 6.0, 0.9, 0.2, "P")]
    F.plan(ax, (0, 0, 8.2, 6.2), 0.2, rooms, ops)
    F.text(ax, 4.1, -0.45, "R : rideau métallique 2,40 × 2,40", size=8, bold=True)
    F.text(ax, -0.5, 2.9, "F", size=8.5, bold=True); F.text(ax, 8.7, 2.9, "F", size=8.5, bold=True)
    F.text(ax, 6.25, 6.6, "P : 0,90 × 2,10", size=8, bold=True)
    F.dim(ax, 0, 6.2, 8.2, 6.2, "8,20", off=1.1)
    F.dim(ax, 8.2, 0, 8.2, 6.2, "6,20", off=-1.3)
    F.text(ax, 4.1, -1.25, "Murs agglos 20 — F : 1,20 × 1,20 (×2) — tableaux 0,10 m — hauteur de maçonnerie 3,00 m", size=8)
    ax.set_xlim(-1.6, 10.2); ax.set_ylim(-1.6, 7.8)
    return F.save(fig, os.path.join(fd, "p1eval_plan.png"))


PU = {"fouille": 3000, "beton_sem": 45000, "maco": 6500, "enduit": 2000, "carrelage": 4500, "peint": 1200}


def compute():
    R = {}
    R["pax"] = r2(2 * (8.00 + 6.00)); R["pext"] = r2(2 * (8.20 + 6.20)); R["pint"] = r2(2 * (7.80 + 5.80))
    R["fouille"] = r2(R["pax"] * 0.60 * 0.80)
    R["bp"] = r2(R["pax"] * 0.60 * 0.05)
    R["sem"] = r2(R["pax"] * 0.50 * 0.25)
    R["soubT"] = r2(R["pax"] * 0.20 * 0.50)
    R["ouv"] = r2(R["bp"] + R["sem"] + R["soubT"])
    R["remb"] = r2(R["fouille"] - R["ouv"])
    R["evac"] = r2(R["ouv"] * 1.25)
    R["camions"] = math.ceil(R["evac"] / 6)
    R["dalle"] = r2(8.20 * 6.20 * 0.15)
    R["Sint"] = r2(7.80 * 5.80)
    R["rives"] = r2(R["pext"] * 0.15)
    R["cof"] = r2(R["Sint"] + R["rives"])
    R["acier"] = r2(R["dalle"] * 80)
    R["cim"] = r2(R["dalle"] * 350); R["sacs"] = math.ceil(R["cim"] / 50)
    R["her"] = r2(R["Sint"] * 0.20); R["dallage"] = r2(R["Sint"] * 0.10)
    R["brut"] = r2(R["pax"] * 3.00)
    R["ded"] = r2(2.40 * 2.40 + 2 * 1.20 * 1.20 + 0.90 * 2.10)
    R["maco"] = r2(R["brut"] - R["ded"])
    R["agg"] = math.ceil(r2(R["maco"] * 12.5 * 1.05) - 1e-9)
    R["tab"] = r2((2 * 2.40 + 2.40) * 0.10 + 2 * (2 * 1.20 + 1.20) * 0.10 + (2 * 2.10 + 0.90) * 0.10)
    R["enduit"] = r2(R["pext"] * 3.50 - R["ded"] + R["tab"])
    R["carr"] = R["Sint"]
    R["cart"] = math.ceil(r2(R["carr"] * 1.05) / 1.44)
    R["plin"] = r2(R["pint"] - 2.40 - 0.90)
    R["peint"] = r2(R["pint"] * 3.00 - R["ded"] + R["tab"] + R["Sint"])
    R["dqe"] = [("1", "Fouilles en rigole", "m³", R["fouille"], PU["fouille"]),
                ("2", "Béton de semelles filantes", "m³", R["sem"], PU["beton_sem"]),
                ("3", "Maçonnerie agglos 20", "m²", R["maco"], PU["maco"]),
                ("4", "Enduit extérieur", "m²", R["enduit"], PU["enduit"]),
                ("5", "Carrelage 60 × 60 fourni et posé", "m²", R["carr"], PU["carrelage"]),
                ("6", "Peinture intérieure murs + plafond", "m²", R["peint"], PU["peint"])]
    R["mont"] = [r2(q * p) for (_, _, _, q, p) in R["dqe"]]
    R["total"] = r2(sum(R["mont"]))
    return R


def sujet(out, fig):
    d = d1("ÉVALUATION", "Évaluation finale — Avant-métré d'une boutique", "Durée : 3 heures — Noté sur 20", SHORT, student=True)
    d.table(["Durée", "Barème", "Documents", "Matériel"], [
        ["3 h", "A : 3 pts — B : 5 pts — C : 4 pts\nD : 4 pts — E : 4 pts", "Fiches de synthèse du pack autorisées",
         "Calculatrice"]], [2.0, 6.4, 5.2, 3.8], align="cccc")
    d.box("consigne", ["- Pour chaque calcul : **formule → application numérique → résultat avec unité**. Un résultat sans unité perd des points.",
                       "- Quantités arrondies à 2 décimales ; objets (agglos, sacs, cartons, camions) arrondis au supérieur.",
                       "- Les parties sont indépendantes : si un résultat manque, utiliser une valeur plausible et le signaler."])
    d.box("comp", ["- Choisir l'unité et la méthode de métré adaptées (A).",
                   "- Métrer terrassements et fondations, avec le foisonnement (B).",
                   "- Métrer le béton armé et les matériaux (C).",
                   "- Métrer maçonnerie et enduits avec déductions et tableaux (D).",
                   "- Métrer les finitions et établir un DQE (E)."], title="Critères d'évaluation")
    d.box("info", ["Un commerçant fait construire une **boutique** de **8,20 × 6,20 m hors œuvre** (plan ci-dessous). "
                   "Votre entreprise vous demande l'avant-métré pour préparer le devis."], title="ℹ — Situation")
    d.fig(fig, 12.5, "Plan de la boutique (cotes en m)")
    d.box("data", ["- Murs extérieurs agglos 20, maçonnerie de 3,00 m de haut (dessus dallage → sous-face dalle). Pas de refend.",
                   "- Fondations (identiques à la coupe du cours 2) : fouille en rigole 0,60 × 0,80 ; béton de propreté 5 cm sur 0,60 ; "
                   "semelle 0,50 × 0,25 ; soubassement agglos pleins 20 de –0,50 à +0,20.",
                   "- Dallage : hérisson 20 cm + béton 10 cm sur la surface intérieure. Dalle pleine 15 cm sur toute l'emprise hors œuvre.",
                   "- Cf = 1,25 ; camion de 6 m³ ; béton dosé à 350 kg/m³ ; ratio d'acier de la dalle 80 kg/m³.",
                   "- Enduit extérieur sur 3,50 m de haut ; tableaux de 0,10 m pour toutes les baies (2 côtés + dessus), "
                   "intérieur comme extérieur. Hauteur sous plafond 3,00 m. Carreaux 60 × 60 (1,44 m²/carton, 5 % de pertes)."])

    d.ex("Partie A — Questions de cours (3 points)")
    d.p("**A1.** (1 pt) Donner l'unité de métré : fouille ; enduit ; acier ; plinthe ; rideau métallique.")
    d.lines(2)
    d.p("**A2.** (1 pt) Pourquoi mesure-t-on les murs extérieurs à l'axe ? Donner la formule de P axe en fonction de P ext.")
    d.lines(2)
    d.p("**A3.** (1 pt) Expliquer le foisonnement et dire à quoi il sert dans un devis.")
    d.lines(2)
    d.ex("Partie B — Terrassements et fondations (5 points)")
    d.numbered(["(0,5 pt) Calculer P axe.", "(1 pt) Calculer le volume de fouilles en rigole.",
                "(1 pt) Calculer les volumes de béton de propreté et de semelle.",
                "(1,5 pt) Calculer le volume de soubassement sous TN, le remblai et le volume foisonné à évacuer.",
                "(1 pt) Combien de voyages de camion faut-il ?"])
    d.lines(8)
    d.ex("Partie C — Béton armé et dallage (4 points)")
    d.numbered(["(1 pt) Volume de béton de la dalle pleine.", "(1 pt) Coffrage de la dalle (sous-face + rives).",
                "(1 pt) Masse d'acier (ratio) et nombre de sacs de ciment pour la dalle.",
                "(1 pt) Volumes de hérisson et de béton de dallage."])
    d.lines(8)
    d.ex("Partie D — Maçonnerie et enduits (4 points)")
    d.numbered(["(2 pts) Surface nette de maçonnerie (feuille de métré) et nombre d'agglos à commander.",
                "(2 pts) Surface nette d'enduit extérieur (déductions et tableaux détaillés)."])
    d.lines(8)
    d.ex("Partie E — Finitions et DQE (4 points)")
    d.numbered(["(1 pt) Surface de carrelage et nombre de cartons.", "(0,5 pt) Longueur de plinthes.",
                "(1 pt) Surface de peinture intérieure (murs + plafond).",
                "(1,5 pt) Compléter le DQE et calculer le total."])
    d.table(["N°", "Désignation", "U", "Quantité", "PU (DJF)", "Montant (DJF)"],
            [[n, des, u, "", fri(p), ""] for (n, des, u, q, p) in compute()["dqe"]] + [["", "**TOTAL HT**", "", "", "", ""]],
            [0.9, 7.2, 1.0, 2.3, 2.3, 3.7], align="clccrr")
    d.lines(3)
    return d.save(os.path.join(out, "P1-06_Evaluation_finale.docx"))


def corrige(out, fig, R):
    d = d1("CORRIGÉ", "Corrigé — Évaluation finale", "Corrigé détaillé et barème", SHORT)
    d.box("info", ["Barème indicatif : la **méthode** compte autant que le résultat. Une erreur reportée n'est pénalisée qu'une fois. "
                   "Un résultat juste sans unité : moitié des points."], title="ℹ — Conseils de correction")
    d.ex("Partie A — Questions de cours (3 points)")
    d.step("A1.", "Fouille : **m³** ; enduit : **m²** ; acier : **kg** ; plinthe : **ml** ; rideau métallique : **U**. (0,2 pt chacun)")
    d.step("A2.", "À l'axe, chaque angle n'est compté **qu'une fois** (ni oublié, ni compté deux fois). **P axe = P ext – 4e.**")
    d.step("A3.", "La terre extraite augmente de volume (elle se décompacte). On en tient compte pour **le transport** "
                  "(nombre de camions) et le stockage : V foisonné = V en place × Cf.")

    d.ex("Partie B — Terrassements et fondations (5 points)")
    d.step("B1.", f"Axes : 8,00 × 6,00 → P axe = 2 × (8,00 + 6,00) = **{pf(R['pax'])} m** (0,5)")
    d.step("B2.", f"V = {pf(R['pax'])} × 0,60 × 0,80 = **{pf(R['fouille'])} m³** (1)")
    d.step("B3.", f"Propreté = {pf(R['pax'])} × 0,60 × 0,05 = **{pf(R['bp'])} m³** ; semelle = {pf(R['pax'])} × 0,50 × 0,25 = "
                  f"**{pf(R['sem'])} m³** (0,5 + 0,5)")
    d.step("B4.", f"Soubassement sous TN = {pf(R['pax'])} × 0,20 × 0,50 = {pf(R['soubT'])} m³")
    d.calc(f"Ouvrages enterrés = {pf(R['bp'])} + {pf(R['sem'])} + {pf(R['soubT'])} = {pf(R['ouv'])} m³")
    d.calc(f"Remblai = {pf(R['fouille'])} – {pf(R['ouv'])} = **{pf(R['remb'])} m³** ; évacuation = {pf(R['ouv'])} × 1,25 = "
           f"**{pf(R['evac'])} m³** (1,5)")
    d.step("B5.", f"{pf(R['evac'])} ÷ 6 = {pf(R['evac']/6)} → **{R['camions']} voyages** (1)")

    d.ex("Partie C — Béton armé et dallage (4 points)")
    d.step("C1.", f"V = 8,20 × 6,20 × 0,15 = **{pf(R['dalle'])} m³** (1)")
    d.step("C2.", f"Sous-face = 7,80 × 5,80 = {pf(R['Sint'])} m² ; rives = 2 × (8,20 + 6,20) × 0,15 = {pf(R['rives'])} m² → "
                  f"**{pf(R['cof'])} m²** (1)")
    d.step("C3.", f"Acier = {pf(R['dalle'])} × 80 = **{pf(R['acier'])} kg** ; ciment = {pf(R['dalle'])} × 350 = {pf(R['cim'])} kg "
                  f"→ {pf(R['cim']/50)} → **{R['sacs']} sacs** (0,5 + 0,5)")
    d.step("C4.", f"Hérisson = {pf(R['Sint'])} × 0,20 = **{pf(R['her'])} m³** ; dallage = {pf(R['Sint'])} × 0,10 = "
                  f"**{pf(R['dallage'])} m³** (0,5 + 0,5)")

    d.ex("Partie D — Maçonnerie et enduits (4 points)")
    d.table(["Désignation", "Nb", "Long.", "Haut.", "Q. partielle (m²)"], [
        ["Murs à l'axe", "1", pf(R["pax"]), "3,00", pf(R["brut"])],
        ["à déduire R", "–1", "2,40", "2,40", "–5,76"], ["à déduire F", "–2", "1,20", "1,20", "–2,88"],
        ["à déduire P", "–1", "0,90", "2,10", "–1,89"], ["**Maçonnerie nette**", "", "", "", f"**{pf(R['maco'])}**"]],
        [6.4, 1.6, 2.4, 2.4, 4.6], align="lcccr", bold_last=True)
    d.calc(f"Agglos : {pf(R['maco'])} × 12,5 × 1,05 = {pf(R['maco']*12.5*1.05)} → **{R['agg']} agglos** (2 pts pour D1)")
    d.step("D2.", f"Brut = P ext × 3,50 = {pf(R['pext'])} × 3,50 = {pf(R['pext']*3.5)} m² ; déductions (toutes > 1 m²) = {pf(R['ded'])} m²")
    d.calc("Tableaux : R (2 × 2,40 + 2,40) × 0,10 = 0,72 ; F 2 × (2 × 1,20 + 1,20) × 0,10 = 0,72 ; P (2 × 2,10 + 0,90) × 0,10 = 0,51")
    d.calc(f"Tableaux = {pf(R['tab'])} m²")
    d.result(f"Enduit extérieur = {pf(R['pext']*3.5)} – {pf(R['ded'])} + {pf(R['tab'])} = {pf(R['enduit'])} m² (2 pts)")

    d.ex("Partie E — Finitions et DQE (4 points)")
    d.step("E1.", f"Carrelage = 7,80 × 5,80 = **{pf(R['carr'])} m²** ; {pf(R['carr'])} × 1,05 = {pf(R['carr']*1.05)} ÷ 1,44 = "
                  f"{pf(r2(R['carr']*1.05)/1.44)} → **{R['cart']} cartons** (1)")
    d.step("E2.", f"Plinthes = 2 × (7,80 + 5,80) – 2,40 – 0,90 = {pf(R['pint'])} – 3,30 = **{pf(R['plin'])} ml** (0,5)")
    d.step("E3.", f"Murs = {pf(R['pint'])} × 3,00 – {pf(R['ded'])} + {pf(R['tab'])} = {pf(R['peint'] - R['Sint'])} m² ; "
                  f"+ plafond {pf(R['Sint'])} m² = **{pf(R['peint'])} m²** (1)")
    d.step("E4.", "DQE (1,5) :")
    rows = [[n, des, u, pf(q), fri(p), fri(m)] for (n, des, u, q, p), m in zip(R["dqe"], R["mont"])]
    rows.append(["", "**TOTAL HT**", "", "", "", f"**{fri(R['total'])}**"])
    d.table(["N°", "Désignation", "U", "Quantité", "PU (DJF)", "Montant (DJF)"], rows,
            [0.9, 7.2, 1.0, 2.3, 2.3, 3.7], align="clccrr", bold_last=True)
    avant_projet_note(d)
    return d.save(os.path.join(out, "P1-06_Corrige_Evaluation_finale.docx"))


def build(out, fd):
    fig = figures(fd)
    R = compute()
    return [sujet(out, fig), corrige(out, fig, R)], R
