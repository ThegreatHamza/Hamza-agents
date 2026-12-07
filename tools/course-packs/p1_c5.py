# -*- coding: utf-8 -*-
"""Pack 1 — Cours 5 : revêtements et peinture."""
import os, math
import figs as F
from lib import pf, r2, fri
from common import d1, td_consignes, corr_intro, avant_projet_note
from p1_c4 import fil_rouge_plan

SHORT = "Métré C5 — Revêtements et peinture"


def figures(fd):
    out = {}
    fig, ax = F.new(7.5, 5.6)
    fil_rouge_plan(ax)
    F.dim(ax, 0.2, 8.0, 4.05, 8.0, "3,85", off=0.9)
    F.dim(ax, 4.2, 8.0, 10.2, 8.0, "6,00", off=0.9)
    F.dim(ax, 0.2, 0.2, 0.2, 8.0, "7,80", off=1.3)
    F.dim(ax, 10.2, 0.2, 10.2, 3.8, "3,60", off=-1.3)
    F.dim(ax, 10.2, 3.95, 10.2, 8.0, "4,05", off=-1.3)
    F.text(ax, 5.2, -1.2, "Hauteur sous plafond 3,00 m — tableaux intérieurs des baies : 0,10 m", size=8)
    ax.set_xlim(-2.0, 12.8); ax.set_ylim(-1.6, 9.7)
    out["plan"] = F.save(fig, os.path.join(fd, "p1c5_plan.png"))

    # SDB développé
    fig, ax = F.new(8, 3.2)
    x = 0
    walls = [(2.40, "Mur A"), (1.80, "Mur B"), (2.40, "Mur C"), (1.80, "Mur D")]
    for i, (L, n) in enumerate(walls):
        F.rect(ax, x, 0, L, 2.10, fc="#DCEBF5", hatch="++")
        F.rect(ax, x, 2.10, L, 0.70, fc="white")
        F.text(ax, x + L / 2, 2.45, n, size=8)
        if i == 0:
            F.rect(ax, x + 0.3, 0, 0.70, 2.10, fc="white", z=3)
            F.text(ax, x + 0.65, 1.0, "Porte\n0,70 × 2,10", size=7)
        if i == 2:
            F.rect(ax, x + 0.9, 1.50, 0.60, 0.60, fc="white", z=3)
            F.text(ax, x + 1.2, 1.80, "F\n0,60²", size=6.5)
        F.dim(ax, x, 0, x + L, 0, pf(L), off=-0.3, size=7.5)
        x += L
    F.dim(ax, x, 0, x, 2.10, "2,10", off=-0.4, size=7.5)
    F.dim(ax, x, 0, x, 2.80, "2,80", off=-1.0, size=7.5)
    F.text(ax, 4.2, 3.1, "Murs de la salle d'eau 2,40 × 1,80 « déroulés » — faïence (hachures) jusqu'à 2,10 m", size=8)
    ax.set_xlim(-0.4, 10.0); ax.set_ylim(-0.8, 3.4)
    out["sdb"] = F.save(fig, os.path.join(fd, "p1c5_sdb.png"))
    return out


def compute():
    R = {}
    # cours bureau 4,00 x 3,50
    R["b_S"] = r2(4.00 * 3.50)
    R["b_cart"] = math.ceil(r2(R["b_S"] * 1.05) / 1.44)
    R["b_pl"] = r2(2 * (4.00 + 3.50) - 0.80)
    R["b_murs"] = r2(2 * (4.00 + 3.50) * 2.80 - 0.80 * 2.10 - 1.20 * 1.20 + (2 * 1.20 + 1.20) * 0.10)
    R["b_tot"] = r2(R["b_murs"] + R["b_S"])
    R["b_L"] = r2(R["b_tot"] * 2 / 10)
    # rooms
    rooms = {"Séjour": (3.85, 7.80), "Chambre 1": (6.00, 3.60), "Chambre 2": (6.00, 4.05)}
    R["S"] = {k: r2(a * b) for k, (a, b) in rooms.items()}
    R["P"] = {k: r2(2 * (a + b)) for k, (a, b) in rooms.items()}
    # Ex1 chambre 2
    R["e1_S"] = R["S"]["Chambre 2"]
    R["e1_Sc"] = r2(R["e1_S"] * 1.05)
    R["e1_cart"] = math.ceil(R["e1_Sc"] / 1.44)
    R["e1_colle"] = r2(R["e1_S"] * 5); R["e1_sacs"] = math.ceil(R["e1_colle"] / 25)
    # Ex2 plinthes + total carrelage
    R["pl_ded"] = {"Séjour": r2(0.90 + 2 * 0.80), "Chambre 1": 0.80, "Chambre 2": 0.80}
    R["pl"] = {k: r2(R["P"][k] - R["pl_ded"][k]) for k in rooms}
    R["e2_pl"] = r2(sum(R["pl"].values()))
    R["e2_plc"] = r2(R["e2_pl"] * 1.05)
    R["e2_npl"] = math.ceil(R["e2_plc"] / 0.60)
    R["e2_S"] = r2(sum(R["S"].values()))
    R["e2_Sc"] = r2(R["e2_S"] * 1.05)
    R["e2_cart"] = math.ceil(R["e2_Sc"] / 1.44)
    R["e2_colle"] = r2(R["e2_S"] * 5); R["e2_sacs"] = math.ceil(R["e2_colle"] / 25)
    # Ex3 SDB
    R["e3_brut"] = r2(2 * (2.40 + 1.80) * 2.10)
    R["e3_ded"] = r2(0.70 * 2.10 + 0.60 * 0.60)
    R["e3_tab"] = r2((2 * 0.60 + 0.60) * 0.10)
    R["e3_net"] = r2(R["e3_brut"] - R["e3_ded"] + R["e3_tab"])
    R["e3_c"] = r2(R["e3_net"] * 1.10)
    R["e3_cart"] = math.ceil(R["e3_c"] / 1.50)
    R["e3_sol"] = r2(2.40 * 1.80)
    # Ex4 peinture séjour
    R["e4_brut"] = r2(R["P"]["Séjour"] * 3.00)
    R["e4_ded"] = r2(0.90 * 2.10 + 2 * 1.20 * 1.20 + 2 * 0.80 * 2.10)
    R["e4_tab"] = r2(2 * (2 * 1.20 + 1.20) * 0.10 + (2 * 2.10 + 0.90) * 0.10)
    R["e4_murs"] = r2(R["e4_brut"] - R["e4_ded"] + R["e4_tab"])
    R["e4_tot"] = r2(R["e4_murs"] + R["S"]["Séjour"])
    R["e4_imp"] = r2(R["e4_tot"] / 10 * 1.05)
    R["e4_fin"] = r2(R["e4_tot"] * 2 / 10 * 1.05)
    R["e4_bimp"] = math.ceil(R["e4_imp"] / 5); R["e4_bfin"] = math.ceil(R["e4_fin"] / 5)
    # Ex5 DQE
    def murs(k, ded, tab):
        return r2(R["P"][k] * 3.00 - ded + tab)
    R["e5_ch1"] = r2(murs("Chambre 1", 1.44 + 1.68, 0.36) + R["S"]["Chambre 1"])
    R["e5_ch2"] = r2(murs("Chambre 2", 1.44 + 1.68, 0.36) + R["S"]["Chambre 2"])
    R["e5_int"] = r2(R["e4_tot"] + R["e5_ch1"] + R["e5_ch2"])
    R["e5_ext"] = 124.50
    R["e5_lines"] = [("Carrelage grès 60 × 60 fourni et posé", "m²", R["e2_S"], 4500),
                     ("Plinthes assorties", "ml", R["e2_pl"], 800),
                     ("Peinture intérieure acrylique (impression + 2 couches)", "m²", R["e5_int"], 1200),
                     ("Peinture extérieure façade (fixateur + 2 couches)", "m²", R["e5_ext"], 1500)]
    R["e5_mont"] = [r2(q * pu) for (_, _, q, pu) in R["e5_lines"]]
    R["e5_tot"] = r2(sum(R["e5_mont"]))
    R["e5_ext_L"] = r2(R["e5_ext"] * 2 / 6)
    return R


def cours(out, F_, R):
    d = d1("COURS", "Revêtements de sol, faïence et peinture", "Cours 5/5 — Les finitions, de la pièce au devis", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- métrer un **carrelage de sol** et des **plinthes** pièce par pièce ;",
                   "- métrer une **faïence murale** avec le développé des murs ;",
                   "- métrer une **peinture** (murs, plafonds, tableaux) ;",
                   "- passer des m² au **nombre de cartons, sacs de colle, litres et seaux** ;",
                   "- établir un **DQE** des finitions."])
    d.box("prereq", ["- Cours 1 : surfaces intérieures, déduction des vides.",
                     "- Cours 4 : enduits et tableaux (la peinture suit les mêmes règles)."])
    d.box("info", ["Les finitions sont ce que le client **voit**. Une erreur de quantité de carrelage donne des carreaux "
                   "de lots différents (teinte différente) : il vaut mieux commander juste et en une fois."])

    d.h1("Le carrelage de sol (m²)")
    d.bullets(["Surface = **dimensions intérieures** de chaque pièce (entre nus des murs enduits ; on néglige l'épaisseur "
               "de l'enduit). On calcule **pièce par pièce**.",
               "On ne déduit pas les petits vides (< 0,25 m²) : poteau, gaine…",
               "On ajoute les **seuils** de portes seulement si le CCTP le demande.",
               "Commande : surface × (1 + pertes). Pertes usuelles : **5 %** en pose droite, **10 à 15 %** en pose en diagonale.",
               "Les carreaux sont vendus en **cartons** : 60 × 60 → 4 carreaux = **1,44 m²** ; 40 × 40 → 9 carreaux = 1,44 m² ; "
               "20 × 30 (faïence) → 25 carreaux = 1,50 m²."])
    d.box("method", ["= Nb de cartons = S × (1 + pertes) ÷ surface d'un carton → arrondi à l'unité supérieure",
                     "Colle (indicatif) : **≈ 5 kg/m²** pour grands carreaux, sacs de 25 kg."],
          title="✎ MÉTHODE — Du m² aux cartons")
    d.h2("Les plinthes (ml)")
    d.formula("L plinthes = périmètre intérieur de la pièce – largeur des portes")
    d.p("Les plinthes sont souvent découpées dans les carreaux (7 cm × 60 cm) ou achetées en éléments de 60 cm.")

    d.h1("La faïence murale (m²)")
    d.p("On « déroule » les murs de la pièce (figure 1) : surface = **périmètre × hauteur de faïence**, moins les portes et "
        "fenêtres situées dans la zone carrelée, plus les tableaux carrelés.")
    d.fig(F_["sdb"], 14.5, "Figure 1 — Développé des murs d'une salle d'eau")

    d.h1("La peinture (m²)")
    d.table(["Support", "Surface", "Règles usuelles"], [
        ["Murs intérieurs", "périmètre de la pièce × hauteur sous plafond", "vides > 1 m² déduits ; tableaux ajoutés"],
        ["Plafond", "surface intérieure de la pièce", "même surface que le carrelage de sol"],
        ["Façades", "= surface d'enduit extérieur", "peinture adaptée au climat (UV, sel)"],
        ["Menuiseries bois / métal", "m² (2 faces) ou U", "selon le BPU"]], [3.6, 6.8, 7.0], size=9.5)
    d.box("method", ["= Litres = S × nombre de couches ÷ rendement (m²/L par couche) × 1,05 (pertes)",
                     "Rendements indicatifs : impression / fixateur **10 m²/L** ; acrylique intérieure **10 m²/L/couche** ; "
                     "peinture de façade **6 m²/L/couche** (lire la fiche technique du fabricant).",
                     "Nombre de seaux = litres ÷ contenance → arrondi supérieur."],
          title="✎ MÉTHODE — Quantité de peinture")
    d.box("warn", ["En bord de mer, les façades reçoivent sel et UV : utiliser un **fixateur** puis une peinture de façade "
                   "adaptée, et ne pas peindre sur un enduit frais (attendre le séchage indiqué par le fabricant)."])

    d.h1("Exemple résolu : un bureau 4,00 × 3,50 m", page_break=True)
    d.p("Hauteur 2,80 m ; une porte 0,80 × 2,10 ; une fenêtre 1,20 × 1,20 (tableau intérieur 0,10 m). Carrelage 60 × 60.")
    d.table(["Ouvrage", "Calcul", "Résultat"], [
        ["Carrelage", "4,00 × 3,50", f"{pf(R['b_S'])} m²"],
        ["Cartons", f"14,00 × 1,05 = 14,70 ÷ 1,44 = {pf(14.70/1.44)}", f"{R['b_cart']} cartons"],
        ["Plinthes", "2 × (4,00 + 3,50) – 0,80", f"{pf(R['b_pl'])} ml"],
        ["Peinture murs", "15,00 × 2,80 – 1,68 – 1,44 + 0,36", f"{pf(R['b_murs'])} m²"],
        ["Peinture plafond", "4,00 × 3,50", "14,00 m²"],
        ["Litres de finition (2 couches)", f"{pf(R['b_tot'])} × 2 ÷ 10", f"{pf(R['b_L'])} L (+ 5 % de pertes)"]],
        [4.4, 8.4, 4.6], align="lcr")

    d.h1("Le DQE des finitions")
    d.p("Le DQE reprend les quantités du métré, les multiplie par les prix unitaires du BPU, et fait le total. "
        "Les prix unitaires « fourni et posé » comprennent les matériaux, les pertes, la main-d'œuvre et la marge.")
    d.table(["N°", "Désignation", "U", "Quantité", "PU (DJF)", "Montant (DJF)"], [
        ["5.1", "Carrelage 60 × 60 fourni et posé", "m²", "14,00", "4 500", "63 000"],
        ["5.2", "Plinthes assorties", "ml", "14,20", "800", "11 360"],
        ["", "**Total (exemple du bureau)**", "", "", "", "**74 360**"]],
        [1.0, 7.0, 1.0, 2.2, 2.6, 3.6], align="clccrr", bold_last=True)
    avant_projet_note(d)

    d.h1("Fiche de synthèse — Cours 5", number=False, page_break=True)
    d.box("retenir", ["- Carrelage sol : **dimensions intérieures, pièce par pièce** ; petits vides non déduits.",
                      "- Commande : **S × (1 + pertes) ÷ m² par carton** → arrondi supérieur (5 % pose droite, 10–15 % diagonale).",
                      "- Plinthes (ml) = **périmètre – portes**.",
                      "- Faïence = développé des murs × hauteur de faïence – baies + tableaux.",
                      "- Peinture murs = périmètre × hauteur – vides > 1 m² + tableaux ; plafond = surface de la pièce.",
                      "- **Litres = S × couches ÷ rendement × 1,05** ; seaux arrondis au supérieur.",
                      "- DQE = Σ (quantité × PU) ; les pertes sont dans le prix unitaire, pas dans la quantité."],
          title="★ L'ESSENTIEL")
    d.table(["Produit", "Conditionnement courant (indicatif)"], [
        ["Carreaux 60 × 60", "carton de 4 = 1,44 m²"], ["Carreaux 40 × 40", "carton de 9 = 1,44 m²"],
        ["Faïence 20 × 30", "carton de 25 = 1,50 m²"], ["Colle carrelage", "sac de 25 kg (≈ 5 kg/m²)"],
        ["Peinture", "seaux de 5 L, 15 L ou 20 L"]], [8.0, 9.4])
    return d.save(os.path.join(out, "P1-05_Cours_Revetements_et_peinture.docx"))


def td(out, F_):
    d = d1("TRAVAUX DIRIGÉS", "TD 5 — Revêtements et peinture", "5 exercices progressifs", SHORT, student=True)
    td_consignes(d, ["- Carreaux 60 × 60 : carton = 1,44 m², pertes 5 %. Faïence 20 × 30 : carton = 1,50 m², pertes 10 %.",
                     "- Colle : 5 kg/m², sacs de 25 kg. Peinture : 10 m²/L par couche à l'intérieur, + 5 % de pertes, seaux de 5 L."])
    d.fig(F_["plan"], 12.5, "Figure — Plan du fil rouge (dimensions intérieures des pièces)")
    d.ex("Exercice 1 ★ — Carrelage de la chambre 2")
    d.numbered(["Calculer la surface à carreler.", "Calculer le nombre de cartons de 60 × 60.", "Calculer le nombre de sacs de colle."])
    d.lines(4)
    d.ex("Exercice 2 ★★ — Carrelage et plinthes du logement")
    d.numbered(["Calculer la surface de carrelage de chaque pièce et le total.",
                "Calculer les plinthes de chaque pièce (déduire les portes P1 = 0,90 et P2 = 0,80 ; chaque porte P2 est "
                "comptée une fois dans le séjour et une fois dans la chambre).",
                "Plinthes en éléments de 60 cm, + 5 % : combien d'éléments ?",
                "Nombre total de cartons et de sacs de colle."])
    d.lines(7)
    d.ex("Exercice 3 ★★ — Faïence d'une salle d'eau")
    d.fig(F_["sdb"], 13.5, "Figure — Développé des murs de la salle d'eau")
    d.numbered(["Calculer la surface brute de faïence (périmètre × 2,10).",
                "Déduire la porte et la fenêtre ; ajouter les tableaux carrelés de la fenêtre (2 côtés + dessus, profondeur 0,10).",
                "Calculer le nombre de cartons de faïence.", "Quelle est la surface du carrelage de sol de cette salle d'eau ?"])
    d.lines(6)
    d.ex("Exercice 4 ★★ — Peinture du séjour")
    d.p("Le séjour (3,85 × 7,80 ; h = 3,00) a : la porte d'entrée P1 (tableau 0,10), 2 fenêtres F1 (tableaux 0,10) et "
        "2 portes P2 (huisseries sans tableau).")
    d.numbered(["Calculer la surface nette des murs à peindre (vides > 1 m² déduits, tableaux ajoutés).",
                "Ajouter le plafond : surface totale à peindre.",
                "Calculer les litres d'impression (1 couche) et de finition (2 couches), pertes comprises.",
                "Calculer le nombre de seaux de 5 L de chaque produit."])
    d.lines(7)
    d.ex("Exercice 5 ★★★ — DQE des finitions du fil rouge")
    d.p("On donne : peinture intérieure des chambres (murs + plafond) — chambre 1 : murs 54,84 m² ; chambre 2 : murs 57,54 m². "
        "Surface de façade à peindre = surface d'enduit extérieur = **124,50 m²**.")
    d.numbered(["Calculer la surface totale de peinture intérieure (séjour + chambres, murs + plafonds).",
                "Compléter le DQE ci-dessous et calculer le total.",
                "Peinture de façade : 2 couches à 6 m²/L. Combien de litres (sans pertes) ?"])
    d.table(["N°", "Désignation", "U", "Quantité", "PU (DJF)", "Montant (DJF)"], [
        ["1", "Carrelage grès 60 × 60 fourni et posé", "m²", "", "4 500", ""],
        ["2", "Plinthes assorties", "ml", "", "800", ""],
        ["3", "Peinture intérieure (impression + 2 couches)", "m²", "", "1 200", ""],
        ["4", "Peinture façade (fixateur + 2 couches)", "m²", "", "1 500", ""],
        ["", "**TOTAL**", "", "", "", ""]], [0.9, 7.4, 1.0, 2.2, 2.2, 3.7], align="clccrr")
    d.lines(4)
    return d.save(os.path.join(out, "P1-05_TD_Revetements_et_peinture.docx"))


def corrige(out, F_, R):
    d = d1("CORRIGÉ", "Corrigé TD 5 — Revêtements et peinture", "Corrigé détaillé, étape par étape", SHORT)
    corr_intro(d, "TD 5")
    d.ex("Exercice 1 — Chambre 2")
    d.step("1.", "S = 6,00 × 4,05")
    d.result(f"{pf(R['e1_S'])} m²")
    d.step("2.", f"{pf(R['e1_S'])} × 1,05 = {pf(R['e1_Sc'])} m² ; ÷ 1,44 = {pf(R['e1_Sc']/1.44)}")
    d.result(f"{R['e1_cart']} cartons")
    d.step("3.", f"Colle = {pf(R['e1_S'])} × 5 = {pf(R['e1_colle'])} kg ; ÷ 25 = {pf(R['e1_colle']/25)}")
    d.result(f"{R['e1_sacs']} sacs de colle")

    d.ex("Exercice 2 — Carrelage et plinthes")
    rows = []
    for k in ("Séjour", "Chambre 1", "Chambre 2"):
        rows.append([k, f"{pf(R['S'][k])} m²", f"{pf(R['P'][k])} – {pf(R['pl_ded'][k])}", f"{pf(R['pl'][k])} ml"])
    rows.append(["**Total**", f"**{pf(R['e2_S'])} m²**", "", f"**{pf(R['e2_pl'])} ml**"])
    d.table(["Pièce", "Carrelage", "Périmètre – portes", "Plinthes"], rows, [4.0, 4.0, 5.4, 4.0], align="lccc", bold_last=True)
    d.p("Séjour : portes déduites = P1 0,90 + 2 × P2 0,80 = 2,50 m. Chambres : P2 = 0,80 m.", size=10)
    d.step("3.", f"{pf(R['e2_pl'])} × 1,05 = {pf(R['e2_plc'])} ml ; ÷ 0,60 = {pf(R['e2_plc']/0.60)}")
    d.result(f"{R['e2_npl']} éléments de plinthe")
    d.step("4.", f"{pf(R['e2_S'])} × 1,05 = {pf(R['e2_Sc'])} m² ; ÷ 1,44 = {pf(R['e2_Sc']/1.44)} → **{R['e2_cart']} cartons**")
    d.calc(f"Colle : {pf(R['e2_S'])} × 5 = {pf(R['e2_colle'])} kg ; ÷ 25 = {pf(R['e2_colle']/25)} → {R['e2_sacs']} sacs")
    d.result(f"{R['e2_cart']} cartons et {R['e2_sacs']} sacs de colle")

    d.ex("Exercice 3 — Faïence")
    d.step("1.", f"Brut = 2 × (2,40 + 1,80) × 2,10 = {pf(R['e3_brut'])} m²")
    d.step("2.", f"Déductions = 0,70 × 2,10 + 0,60 × 0,60 = 1,47 + 0,36 = {pf(R['e3_ded'])} m² ; "
                 f"tableaux = (2 × 0,60 + 0,60) × 0,10 = {pf(R['e3_tab'])} m²")
    d.result(f"Faïence = {pf(R['e3_brut'])} – {pf(R['e3_ded'])} + {pf(R['e3_tab'])} = {pf(R['e3_net'])} m²")
    d.step("3.", f"{pf(R['e3_net'])} × 1,10 = {pf(R['e3_c'])} m² ; ÷ 1,50 = {pf(R['e3_c']/1.50)}")
    d.result(f"{R['e3_cart']} cartons de faïence")
    d.step("4.", f"Sol = 2,40 × 1,80 = **{pf(R['e3_sol'])} m²**")

    d.ex("Exercice 4 — Peinture du séjour")
    d.step("1.", f"Brut = 2 × (3,85 + 7,80) × 3,00 = {pf(R['e4_brut'])} m²")
    d.calc(f"Déductions (> 1 m²) : P1 1,89 + 2 F1 2,88 + 2 P2 3,36 = {pf(R['e4_ded'])} m²")
    d.calc(f"Tableaux : 2 F1 → 2 × (2 × 1,20 + 1,20) × 0,10 = 0,72 ; P1 → (2 × 2,10 + 0,90) × 0,10 = 0,51 ; total {pf(R['e4_tab'])} m²")
    d.result(f"Murs = {pf(R['e4_brut'])} – {pf(R['e4_ded'])} + {pf(R['e4_tab'])} = {pf(R['e4_murs'])} m²")
    d.step("2.", f"Plafond = {pf(R['S']['Séjour'])} m²")
    d.result(f"Total = {pf(R['e4_tot'])} m²")
    d.step("3.", f"Impression : {pf(R['e4_tot'])} ÷ 10 × 1,05 = {pf(R['e4_imp'])} L ; "
                 f"finition : {pf(R['e4_tot'])} × 2 ÷ 10 × 1,05 = {pf(R['e4_fin'])} L")
    d.step("4.", f"{pf(R['e4_imp'])} ÷ 5 = {pf(R['e4_imp']/5)} → **{R['e4_bimp']} seaux** ; "
                 f"{pf(R['e4_fin'])} ÷ 5 = {pf(R['e4_fin']/5)} → **{R['e4_bfin']} seaux**")

    d.ex("Exercice 5 — DQE des finitions")
    d.step("1.", f"Chambre 1 : 54,84 + 21,60 = {pf(R['e5_ch1'])} m² ; chambre 2 : 57,54 + 24,30 = {pf(R['e5_ch2'])} m² ; "
                 f"séjour : {pf(R['e4_tot'])} m²")
    d.result(f"Peinture intérieure = {pf(R['e5_int'])} m²")
    d.step("2.", "DQE :")
    rows = []
    for i, ((des, u, q, pu), m) in enumerate(zip(R["e5_lines"], R["e5_mont"]), 1):
        rows.append([str(i), des, u, pf(q), fri(pu), fri(m)])
    rows.append(["", "**TOTAL HT**", "", "", "", f"**{fri(R['e5_tot'])}**"])
    d.table(["N°", "Désignation", "U", "Quantité", "PU (DJF)", "Montant (DJF)"], rows,
            [0.9, 7.4, 1.0, 2.2, 2.2, 3.7], align="clccrr", bold_last=True)
    d.step("3.", f"124,50 × 2 ÷ 6 = {pf(R['e5_ext_L'])} L")
    d.result(f"≈ {pf(R['e5_ext_L'])} L de peinture de façade (+ fixateur et pertes à prévoir)")
    avant_projet_note(d)
    return d.save(os.path.join(out, "P1-05_Corrige_TD_Revetements_et_peinture.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_), corrige(out, F_, R)], R
