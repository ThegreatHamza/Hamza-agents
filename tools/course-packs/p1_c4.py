# -*- coding: utf-8 -*-
"""Pack 1 — Cours 4 : maçonnerie et enduits."""
import os, math
import matplotlib.pyplot as plt
import figs as F
from lib import pf, r2, fri
from common import d1, td_consignes, corr_intro, avant_projet_note

SHORT = "Métré C4 — Maçonnerie et enduits"


def fil_rouge_plan(ax, area=False):
    rooms = [(0.2, 0.2, 3.85, 7.8, "Séjour"), (4.2, 0.2, 6.0, 3.6, "Chambre 1"),
             (4.2, 3.95, 6.0, 4.05, "Chambre 2")]
    ops = [(1.2, 0.0, 0.9, 0.2, "P"),  # P1 entrée bas
           (0.0, 2.0, 0.2, 1.2, "F"), (0.0, 5.2, 0.2, 1.2, "F"),  # 2 F1 séjour
           (10.2, 1.4, 0.2, 1.2, "F"), (10.2, 5.4, 0.2, 1.2, "F"),  # chambres
           (4.05, 1.0, 0.15, 0.8, "P"), (4.05, 5.4, 0.15, 0.8, "P")]
    F.plan(ax, (0, 0, 10.4, 8.2), 0.2, rooms, ops, area=area)
    F.text(ax, 1.65, -0.45, "P1", size=8, bold=True)
    for (x, y) in ((-0.45, 2.6), (-0.45, 5.8), (10.85, 2.0), (10.85, 6.0)):
        F.text(ax, x, y, "F1", size=8, bold=True)
    for y in (1.4, 5.8):
        F.text(ax, 4.6, y, "P2", size=7.5, bold=True)


def figures(fd):
    out = {}
    fig, ax = F.new(7.5, 5.6)
    fil_rouge_plan(ax)
    F.dim(ax, 0, 8.2, 10.4, 8.2, "10,40", off=0.7)
    F.dim(ax, 10.4, 0, 10.4, 8.2, "8,20", off=-1.2)
    F.dim(ax, 0.2, 0.2, 4.05, 0.2, "3,85", off=-1.0)
    F.dim(ax, 4.2, 0.2, 10.2, 0.2, "6,00", off=-1.0)
    F.text(ax, 5.2, -1.75, "Murs ext. agglos 20 — refends agglos 15 — P1 0,90 × 2,10 — F1 1,20 × 1,20 — P2 0,80 × 2,10",
           size=8)
    ax.set_xlim(-1.8, 12.6); ax.set_ylim(-2.1, 9.6)
    out["plan"] = F.save(fig, os.path.join(fd, "p1c4_plan.png"))

    # garage elevation (cours)
    fig, ax = F.new(7, 3.4)
    F.elevation(ax, 20.0, 2.8, [(1.0, 0, 2.4, 2.2, "PG"), (14.0, 1.0, 1.0, 1.0, "F")])
    F.text(ax, 10.0, -0.45, "PG : porte de garage 2,40 × 2,20   —   F : fenêtre 1,00 × 1,00", size=8)
    F.rect(ax, 0, 0, 20.0, 2.8, fc="none", ec=F.NAVY, lw=1.3, z=1)
    for x in (6.0, 10.0, 16.0):
        ax.plot([x, x], [0, 2.8], color=F.NAVY, lw=0.6, ls=":")
    F.dim(ax, 0, 2.8, 20.0, 2.8, "Murs développés à l'axe : P axe = 20,00 m", off=0.55)
    F.dim(ax, 20.0, 0, 20.0, 2.8, "2,80", off=-0.6)
    ax.set_xlim(-1.2, 21.6); ax.set_ylim(-0.8, 4.0)
    out["garage"] = F.save(fig, os.path.join(fd, "p1c4_garage.png"))

    # tableaux (vue en plan d'une baie)
    fig, ax = F.new(6.5, 2.8)
    F.rect(ax, 0, 0, 1.2, 0.20, fc=F.GREY)
    F.rect(ax, 2.4, 0, 1.2, 0.20, fc=F.GREY)
    F.rect(ax, 1.2, 0.09, 1.2, 0.02, fc=F.BLUE, ec=F.BLUE)
    for (x0, x1, y) in ((1.2, 1.2, 0), (2.4, 2.4, 0)):
        pass
    ax.plot([1.2, 1.2], [0, 0.20], color=F.RED, lw=2.5)
    ax.plot([2.4, 2.4], [0, 0.20], color=F.RED, lw=2.5)
    F.text(ax, 1.8, 0.30, "menuiserie au milieu du mur", size=7.5)
    F.text(ax, 0.6, -0.12, "EXTÉRIEUR", size=7.5)
    F.text(ax, 0.6, 0.32, "INTÉRIEUR", size=7.5)
    F.dim(ax, 2.4, 0.0, 2.4, 0.10, "0,10", off=-0.25, size=7)
    F.dim(ax, 2.4, 0.10, 2.4, 0.20, "0,10", off=-0.55, size=7)
    F.dim(ax, 1.2, 0, 2.4, 0, "largeur l", off=-0.12, size=7.5)
    F.text(ax, 3.2, 0.36, "en rouge : tableaux à enduire", size=7.5, color=F.RED)
    ax.set_xlim(-0.1, 3.9); ax.set_ylim(-0.3, 0.45)
    out["tableaux"] = F.save(fig, os.path.join(fd, "p1c4_tableaux.png"))
    return out


AGG = 12.5


def compute():
    R = {}
    # cours garage
    R["g_pax"] = r2(2 * (6.00 + 4.00))
    R["g_brut"] = r2(R["g_pax"] * 2.80)
    R["g_ded"] = r2(2.40 * 2.20 + 1.00 * 1.00)
    R["g_net"] = r2(R["g_brut"] - R["g_ded"])
    R["g_agg"] = math.ceil(r2(R["g_net"] * AGG * 1.05) - 1e-9)
    # Ex1
    R["e1_net"] = r2(6.00 * 2.80 - 1.00 * 1.20)
    R["e1_agg_th"] = r2(R["e1_net"] * AGG)
    R["e1_agg"] = math.ceil(r2(R["e1_agg_th"] * 1.05) - 1e-9)
    R["e1_mort"] = r2(R["e1_net"] * 0.012)
    R["e1_cim"] = r2(R["e1_mort"] * 350)
    R["e1_sacs"] = math.ceil(R["e1_cim"] / 50)
    # Ex2 fil rouge
    R["e2_ext_b"] = r2(36.40 * 3.00)
    R["e2_ext_d"] = r2(0.90 * 2.10 + 4 * 1.20 * 1.20)
    R["e2_ext"] = r2(R["e2_ext_b"] - R["e2_ext_d"])
    R["e2_ref_b"] = r2(13.80 * 3.00)
    R["e2_ref_d"] = r2(2 * 0.80 * 2.10)
    R["e2_ref"] = r2(R["e2_ref_b"] - R["e2_ref_d"])
    R["e2_agg20"] = math.ceil(r2(R["e2_ext"] * AGG * 1.05) - 1e-9)
    R["e2_agg15"] = math.ceil(r2(R["e2_ref"] * AGG * 1.05) - 1e-9)
    R["e2_m20"] = r2(R["e2_ext"] * 0.015); R["e2_m15"] = r2(R["e2_ref"] * 0.012)
    R["e2_m"] = r2(R["e2_m20"] + R["e2_m15"])
    R["e2_cim"] = r2(R["e2_m"] * 350); R["e2_sacs"] = math.ceil(R["e2_cim"] / 50)
    R["e2_sab"] = r2(R["e2_m"] * 1.10)
    R["e2_lint_L"] = r2((0.90 + 0.40) + 4 * (1.20 + 0.40))
    R["e2_lint_V"] = r2(R["e2_lint_L"] * 0.20 * 0.20)
    R["e2_lint_S"] = r2(R["e2_lint_L"] * 0.20)
    R["e2_ext2"] = r2(R["e2_ext"] - R["e2_lint_S"])
    # Ex3 enduit ext
    R["e3_brut"] = r2(37.20 * 3.50)
    R["e3_ded"] = r2(0.90 * 2.10 + 4 * 1.20 * 1.20)
    R["e3_tab_p"] = r2((2 * 2.10 + 0.90) * 0.10)
    R["e3_tab_f"] = r2(4 * (2 * 1.20 + 1.20) * 0.10)
    R["e3_tab"] = r2(R["e3_tab_p"] + R["e3_tab_f"])
    R["e3_net"] = r2(R["e3_brut"] - R["e3_ded"] + R["e3_tab"])
    # Ex4 enduit int chambre 1
    R["e4_brut"] = r2(2 * (6.00 + 3.60) * 3.00)
    R["e4_ded"] = r2(1.20 * 1.20 + 0.80 * 2.10)
    R["e4_tab"] = r2((2 * 1.20 + 1.20) * 0.10)
    R["e4_murs"] = r2(R["e4_brut"] - R["e4_ded"] + R["e4_tab"])
    R["e4_plaf"] = r2(6.00 * 3.60)
    R["e4_tot"] = r2(R["e4_murs"] + R["e4_plaf"])
    R["e4_mort"] = r2(R["e4_tot"] * 0.02)
    R["e4_mortp"] = r2(R["e4_mort"] * 1.10)
    R["e4_cim"] = r2(R["e4_mortp"] * 350); R["e4_sacs"] = math.ceil(R["e4_cim"] / 50)
    R["e4_sab"] = r2(R["e4_mortp"] * 1.10)
    R["e4_prix"] = r2(R["e4_tot"] * 1800)
    return R


def cours(out, F_, R):
    d = d1("COURS", "Maçonnerie et enduits", "Cours 4/5 — Murs en agglos, linteaux, enduits intérieurs et extérieurs", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- métrer une **maçonnerie d'agglos** (m²) en déduisant les baies ;",
                   "- calculer le **nombre d'agglos**, le **mortier**, le **ciment** et le **sable** nécessaires ;",
                   "- métrer les **linteaux** et les **chaînages** ;",
                   "- métrer les **enduits** extérieurs et intérieurs, avec les **tableaux** des baies."])
    d.box("prereq", ["- Cours 1 : périmètre à l'axe, refends entre nus, déduction des vides.",
                     "- Cours 3 : béton armé (pour les linteaux et chaînages)."])
    d.box("info", ["Les murs du fil rouge sont en **agglos creux de ciment** (parpaings) de 40 × 20 cm de face : "
                   "**20 cm** d'épaisseur pour les murs extérieurs, **15 cm** pour les refends. "
                   "Ils sont enduits au mortier de ciment à l'extérieur et à l'intérieur."])

    d.h1("La maçonnerie d'agglos (m²)")
    d.box("method", ["= S nette = L × h – Σ (baies)",
                     "- **Murs extérieurs** : L = **longueur à l'axe** (P axe).",
                     "- **Refends / cloisons** : L = longueur **entre nus**.",
                     "- **h** = hauteur réelle de la maçonnerie (par exemple du dessus du dallage à la sous-face de la dalle).",
                     "- On déduit **toutes** les baies (portes, fenêtres), quelle que soit leur taille.",
                     "- On déduit aussi les éléments en béton intégrés au mur (poteaux, linteaux) **si le CCTP le demande**. "
                     "Dans ce pack, on le précise à chaque fois dans l'énoncé."],
          title="✎ MÉTHODE — Surface de maçonnerie")
    d.h2("Exemple : un garage de 6,20 × 4,20 hors œuvre")
    d.fig(F_["garage"], 14, "Figure 1 — Murs du garage développés (agglos 20, hauteur 2,80 m)")
    d.calc(f"P axe = 2 × (6,00 + 4,00) = {pf(R['g_pax'])} m ; brut = 20,00 × 2,80 = {pf(R['g_brut'])} m²")
    d.calc(f"Déductions = 2,40 × 2,20 + 1,00 × 1,00 = 5,28 + 1,00 = {pf(R['g_ded'])} m²")
    d.result(f"Maçonnerie nette = {pf(R['g_brut'])} – {pf(R['g_ded'])} = {pf(R['g_net'])} m²")

    d.h2("Du m² au nombre d'agglos")
    d.p("Un agglo a une face de 40 × 20 cm **joint compris** (bloc 39 × 19 + joint de 1 cm). Dans 1 m², il y a donc :")
    d.formula("1 ÷ (0,40 × 0,20) = 12,5 agglos par m²")
    d.calc(f"Garage : {pf(R['g_net'])} × 12,5 = {pf(R['g_net']*12.5)} ; avec 5 % de casse : × 1,05 = "
           f"{pf(R['g_net']*12.5*1.05)} → **{R['g_agg']} agglos de 20**")
    d.table(["Matériau (valeurs usuelles, indicatives)", "Quantité"], [
        ["Agglos 40 × 20 (toutes épaisseurs)", "12,5 U/m² + 5 % de casse"],
        ["Mortier de pose, agglos de 15", "≈ 0,012 m³/m²"],
        ["Mortier de pose, agglos de 20", "≈ 0,015 m³/m²"],
        ["1 m³ de mortier dosé à 350 kg/m³", "350 kg de ciment (7 sacs) + 1,10 m³ de sable + ≈ 200 L d'eau"]],
        [9.4, 8.0], align="ll")

    d.h1("Linteaux et chaînages")
    d.bullets(["**Linteau** : poutre en béton armé au-dessus d'une baie. Longueur = largeur de la baie + **2 appuis** "
               "(souvent 20 cm de chaque côté). Métré en **m³** (béton), m² (coffrage), kg (acier) ou en **ml** si le BPU le prévoit.",
               "**Chaînage horizontal** : ceinture en béton armé en haut des murs (et parfois à mi-hauteur). Longueur = P axe.",
               "**Chaînage vertical** : poteau raidisseur dans les angles et les grands murs."])
    d.p("Exemple : fenêtre de 1,20 m, linteau 20 × 20 → L = 1,20 + 2 × 0,20 = 1,60 m ; V = 1,60 × 0,20 × 0,20 = 0,064 m³.")

    d.h1("Les enduits (m²)", page_break=True)
    d.p("Un enduit au mortier de ciment se fait en **3 couches** : gobetis (accrochage), corps d'enduit, couche de finition. "
        "Épaisseur totale : **1,5 à 2 cm**. En zone saline et ventée, l'enduit extérieur protège la maçonnerie : il doit être "
        "complet et bien fait.")
    d.table(["Enduit", "Longueur", "Hauteur", "On déduit", "On ajoute"], [
        ["Extérieur", "**P extérieur**", "du sol fini au sommet (acrotère)", "vides > 1 m²", "tableaux des baies déduites"],
        ["Intérieur (murs)", "**périmètre intérieur de chaque pièce**", "hauteur sous plafond", "vides > 1 m²",
         "tableaux des baies déduites"],
        ["Plafond", "surface intérieure de la pièce", "—", "—", "—"]], [2.8, 4.2, 3.8, 2.6, 4.0], size=9)
    d.fig(F_["tableaux"], 10.5, "Figure 2 — Vue en plan d'une baie : les tableaux (en rouge) sont enduits")
    d.box("method", ["Un **tableau** est la face de la baie dans l'épaisseur du mur. Pour une fenêtre (l × h) on enduit "
                     "**2 côtés + le dessus** (le dessous reçoit un appui) :",
                     "= S tableaux = (2 × h + l) × profondeur",
                     "Pour une porte : 2 côtés + dessus, même formule. Profondeur = distance entre la menuiserie et le nu du mur.",
                     "Convention usuelle : on ne compte les tableaux **que pour les baies déduites** (> 1 m²)."],
          title="✎ MÉTHODE — Tableaux")
    d.p("Quantité de mortier d'enduit : **surface × épaisseur** (0,02 m pour 2 cm), plus **10 %** de pertes.")

    d.h1("Vocabulaire à retenir", number=False)
    d.table(["Mot", "Sens"], [["Agglo (parpaing)", "Bloc creux en béton de ciment, 40 × 20 cm de face."],
                              ["Gobetis", "1ʳᵉ couche d'enduit, très liquide, pour l'accrochage."],
                              ["Tableau", "Face latérale ou supérieure d'une baie, dans l'épaisseur du mur."],
                              ["Appui", "Pièce en bas d'une fenêtre qui rejette l'eau vers l'extérieur."],
                              ["Acrotère", "Petit mur en bordure de toiture-terrasse."]], [4.0, 13.4])

    d.h1("Fiche de synthèse — Cours 4", number=False, page_break=True)
    d.box("retenir", ["- Maçonnerie (m²) = **L × h – baies** ; murs ext. : **P axe** ; refends : **entre nus**.",
                      "- On déduit **toutes** les baies en maçonnerie.",
                      "- **12,5 agglos/m²** (face 40 × 20 joint compris) + 5 % de casse ; arrondir au supérieur.",
                      "- Mortier de pose ≈ 0,012 m³/m² (agglos 15) ; 0,015 m³/m² (agglos 20).",
                      "- 1 m³ de mortier à 350 kg : 7 sacs de ciment + 1,10 m³ de sable.",
                      "- Linteau : L = baie + 2 appuis ; béton en m³.",
                      "- Enduit extérieur : **P ext** × hauteur ; enduit intérieur : **périmètre de chaque pièce** × hauteur.",
                      "- Enduits : on déduit les vides **> 1 m²** et on **ajoute leurs tableaux** : (2h + l) × profondeur.",
                      "- Mortier d'enduit = S × épaisseur (0,02 m) + 10 % de pertes."],
          title="★ L'ESSENTIEL")
    d.table(["Ouvrage", "Longueur à utiliser", "Unité"], [
        ["Maçonnerie murs extérieurs", "P axe", "m²"], ["Maçonnerie refends", "entre nus", "m²"],
        ["Enduit extérieur", "P extérieur", "m²"], ["Enduit intérieur", "périmètre intérieur de chaque pièce", "m²"],
        ["Chaînage horizontal", "P axe", "m³ ou ml"], ["Linteau", "baie + 2 appuis", "m³ ou ml"]], [6.4, 8.0, 3.0], align="lcc")
    return d.save(os.path.join(out, "P1-04_Cours_Maconnerie_et_enduits.docx"))


def td(out, F_):
    d = d1("TRAVAUX DIRIGÉS", "TD 4 — Maçonnerie et enduits", "4 exercices progressifs", SHORT, student=True)
    td_consignes(d, ["- 12,5 agglos/m² + 5 % de casse ; mortier de pose : 0,012 m³/m² (agglos 15), 0,015 m³/m² (agglos 20).",
                     "- 1 m³ de mortier à 350 kg/m³ : 350 kg de ciment + 1,10 m³ de sable ; sac de ciment = 50 kg."])
    d.ex("Exercice 1 ★ — Un mur de clôture de local")
    d.p("Un mur en **agglos de 15** mesure **6,00 m** de long et **2,80 m** de haut. Il comporte une fenêtre de **1,00 × 1,20 m**.")
    d.numbered(["Calculer la surface nette de maçonnerie.", "Calculer le nombre d'agglos à commander.",
                "Calculer le volume de mortier de pose et le nombre de sacs de ciment."])
    d.lines(5)
    d.ex("Exercice 2 ★★ — Maçonnerie du fil rouge")
    d.fig(F_["plan"], 13, "Figure — Plan du fil rouge avec baies")
    d.p("Hauteur de maçonnerie : **3,00 m** (dessus dallage → sous-face dalle), pour les murs extérieurs et les refends. "
        "Rappel : P axe = 36,40 m ; refends entre nus = 13,80 m.")
    d.numbered(["Calculer la maçonnerie nette des murs extérieurs (agglos 20).",
                "Calculer la maçonnerie nette des refends (agglos 15).",
                "Calculer le nombre d'agglos de 20 et de 15 à commander.",
                "Calculer le mortier de pose, les sacs de ciment et le sable.",
                "Les linteaux des baies extérieures sont en BA 20 × 20 avec **20 cm d'appui** de chaque côté. Calculer leur "
                "longueur totale et leur volume. Si le CCTP demande de déduire les linteaux de la maçonnerie, quelle est la "
                "nouvelle surface de maçonnerie extérieure ?"])
    d.lines(8)
    d.ex("Exercice 3 ★★ — Enduit extérieur du fil rouge")
    d.fig(F_["tableaux"], 9, "Figure — Menuiseries posées au milieu du mur : tableaux de 0,10 m")
    d.p("L'enduit extérieur va du sol jusqu'en haut de l'acrotère : **3,50 m**. Le périmètre extérieur est 37,20 m.")
    d.numbered(["Calculer la surface brute d'enduit extérieur.", "Calculer les déductions (vides > 1 m²).",
                "Calculer la surface des tableaux extérieurs (profondeur 0,10 m).", "En déduire la surface nette d'enduit extérieur."])
    d.lines(6)
    d.ex("Exercice 4 ★★★ — Enduits intérieurs de la chambre 1")
    d.p("Chambre 1 : **6,00 × 3,60 m**, hauteur sous plafond **3,00 m**. Elle a une fenêtre F1 (1,20 × 1,20, tableau intérieur "
        "de 0,10 m) et une porte P2 (0,80 × 2,10) dont l'huisserie couvre toute l'épaisseur du refend (pas de tableau).")
    d.numbered(["Calculer la surface nette d'enduit sur les murs (tableaux compris).",
                "Calculer la surface d'enduit du plafond, puis la surface totale.",
                "Enduit de 2 cm : calculer le mortier avec 10 % de pertes, les sacs de ciment et le sable.",
                "Prix unitaire indicatif de l'enduit intérieur : **1 800 DJF/m²**. Calculer le montant."])
    d.lines(8)
    return d.save(os.path.join(out, "P1-04_TD_Maconnerie_et_enduits.docx"))


def corrige(out, F_, R):
    d = d1("CORRIGÉ", "Corrigé TD 4 — Maçonnerie et enduits", "Corrigé détaillé, étape par étape", SHORT)
    corr_intro(d, "TD 4")
    d.ex("Exercice 1 — Mur de local")
    d.step("1.", "S = 6,00 × 2,80 – 1,00 × 1,20 = 16,80 – 1,20")
    d.result(f"{pf(R['e1_net'])} m²")
    d.step("2.", f"{pf(R['e1_net'])} × 12,5 = {pf(R['e1_agg_th'])} agglos ; × 1,05 = {pf(R['e1_agg_th']*1.05)}")
    d.result(f"{R['e1_agg']} agglos de 15")
    d.step("3.", f"Mortier = {pf(R['e1_net'])} × 0,012 = {pf(R['e1_mort'])} m³ ; ciment = {pf(R['e1_mort'])} × 350 = "
                 f"{pf(R['e1_cim'])} kg ; ÷ 50 = {pf(R['e1_cim']/50)}")
    d.result(f"{R['e1_sacs']} sacs de ciment")

    d.ex("Exercice 2 — Maçonnerie du fil rouge")
    d.table(["Désignation", "Nb", "Long.", "Haut.", "Q. partielle (m²)"], [
        ["**Agglos 20 – murs extérieurs**", "1", "36,40", "3,00", pf(R["e2_ext_b"])],
        ["à déduire P1", "–1", "0,90", "2,10", "–1,89"], ["à déduire F1", "–4", "1,20", "1,20", "–5,76"],
        ["**Total agglos 20**", "", "", "", f"**{pf(R['e2_ext'])}**"],
        ["**Agglos 15 – refends**", "1", "13,80", "3,00", pf(R["e2_ref_b"])],
        ["à déduire P2", "–2", "0,80", "2,10", "–3,36"],
        ["**Total agglos 15**", "", "", "", f"**{pf(R['e2_ref'])}**"]],
        [6.6, 1.6, 2.4, 2.4, 4.4], align="lcccr")
    d.step("3.", f"Agglos 20 : {pf(R['e2_ext'])} × 12,5 × 1,05 = {pf(R['e2_ext']*12.5*1.05)} → **{fri(R['e2_agg20'])}** ; "
                 f"agglos 15 : {pf(R['e2_ref'])} × 12,5 × 1,05 = {pf(R['e2_ref']*12.5*1.05)} → **{R['e2_agg15']}**")
    d.step("4.", f"Mortier : {pf(R['e2_ext'])} × 0,015 = {pf(R['e2_m20'])} m³ + {pf(R['e2_ref'])} × 0,012 = {pf(R['e2_m15'])} m³ "
                 f"= {pf(R['e2_m'])} m³")
    d.calc(f"Ciment = {pf(R['e2_m'])} × 350 = {pf(R['e2_cim'])} kg → ÷ 50 = {pf(R['e2_cim']/50)} → {R['e2_sacs']} sacs ; "
           f"sable = {pf(R['e2_m'])} × 1,10 = {pf(R['e2_sab'])} m³")
    d.result(f"{R['e2_sacs']} sacs de ciment et {pf(R['e2_sab'])} m³ de sable")
    d.step("5.", f"Linteaux : P1 → 0,90 + 0,40 = 1,30 m ; F1 → 4 × (1,20 + 0,40) = 6,40 m ; total = {pf(R['e2_lint_L'])} m")
    d.calc(f"V = {pf(R['e2_lint_L'])} × 0,20 × 0,20 = {pf(R['e2_lint_V'])} m³ ; surface dans le mur = {pf(R['e2_lint_L'])} × 0,20 = "
           f"{pf(R['e2_lint_S'])} m²")
    d.result(f"Maçonnerie extérieure linteaux déduits = {pf(R['e2_ext'])} – {pf(R['e2_lint_S'])} = {pf(R['e2_ext2'])} m²")

    d.ex("Exercice 3 — Enduit extérieur")
    d.step("1.", "Brut = P ext × h = 37,20 × 3,50")
    d.result(f"{pf(R['e3_brut'])} m²")
    d.step("2.", f"P1 = 1,89 m² (> 1) ; F1 = 1,44 m² (> 1) × 4 = 5,76 m² → déductions = {pf(R['e3_ded'])} m²")
    d.step("3.", f"P1 : (2 × 2,10 + 0,90) × 0,10 = {pf(R['e3_tab_p'])} m² ; F1 : 4 × (2 × 1,20 + 1,20) × 0,10 = {pf(R['e3_tab_f'])} m²")
    d.calc(f"Tableaux = {pf(R['e3_tab'])} m²")
    d.step("4.", f"S nette = {pf(R['e3_brut'])} – {pf(R['e3_ded'])} + {pf(R['e3_tab'])}")
    d.result(f"Enduit extérieur = {pf(R['e3_net'])} m²")

    d.ex("Exercice 4 — Enduits intérieurs de la chambre 1")
    d.step("1.", f"Brut murs = 2 × (6,00 + 3,60) × 3,00 = {pf(R['e4_brut'])} m²")
    d.calc(f"Déductions : F1 1,44 + P2 1,68 = {pf(R['e4_ded'])} m² ; tableau F1 = (2 × 1,20 + 1,20) × 0,10 = {pf(R['e4_tab'])} m²")
    d.calc(f"Murs = {pf(R['e4_brut'])} – {pf(R['e4_ded'])} + {pf(R['e4_tab'])} = {pf(R['e4_murs'])} m²")
    d.step("2.", f"Plafond = 6,00 × 3,60 = {pf(R['e4_plaf'])} m²")
    d.result(f"Total enduit = {pf(R['e4_tot'])} m²")
    d.step("3.", f"Mortier = {pf(R['e4_tot'])} × 0,02 = {pf(R['e4_mort'])} m³ ; + 10 % = {pf(R['e4_mortp'])} m³")
    d.calc(f"Ciment = {pf(R['e4_mortp'])} × 350 = {pf(R['e4_cim'])} kg → {pf(R['e4_cim']/50)} → {R['e4_sacs']} sacs ; "
           f"sable = {pf(R['e4_mortp'])} × 1,10 = {pf(R['e4_sab'])} m³")
    d.step("4.", f"Montant = {pf(R['e4_tot'])} × 1 800")
    d.result(f"{fri(R['e4_prix'])} DJF")
    avant_projet_note(d)
    return d.save(os.path.join(out, "P1-04_Corrige_TD_Maconnerie_et_enduits.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_), corrige(out, F_, R)], R
