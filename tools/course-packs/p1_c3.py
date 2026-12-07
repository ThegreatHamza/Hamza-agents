# -*- coding: utf-8 -*-
"""Pack 1 — Cours 3 : béton armé (béton, coffrage, acier)."""
import os, math
import matplotlib.pyplot as plt
import figs as F
from lib import pf, r2
from common import d1, td_consignes, corr_intro

SHORT = "Métré C3 — Béton armé"
ML = {6: 0.222, 8: 0.395, 10: 0.617, 12: 0.888, 14: 1.208, 16: 1.578, 20: 2.466}


def figures(fd):
    out = {}
    # poteau : élévation + section
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.5, 4.6), gridspec_kw={"width_ratios": [1, 1.1]})
    for a in (a1, a2):
        a.set_aspect("equal"); a.axis("off")
    F.rect(a1, 0, 0, 0.30, 3.0, fc=F.LIGHT)
    for k in range(21):
        y = k * 0.15
        a1.plot([0.03, 0.27], [y, y], color=F.BLUE, lw=0.6)
    for x in (0.05, 0.25):
        a1.plot([x, x], [-0.3, 3.3], color=F.RED, lw=1.2)
    a1.plot([-0.4, 0.7], [0, 0], color="#555", lw=1)
    a1.plot([-0.4, 0.7], [3.0, 3.0], color="#555", lw=1)
    F.dim(a1, 0.30, 0, 0.30, 3.0, "h = 3,00", off=-0.35, size=7.5)
    F.text(a1, -0.55, 3.05, "sous-face\npoutre", size=7, ha="right")
    F.text(a1, -0.55, 0.05, "dessus\ndallage", size=7, ha="right")
    F.text(a1, 0.15, -0.6, "Élévation\n(cadres HA6 tous les 15 cm)", size=7.5)
    a1.set_xlim(-1.4, 1.2); a1.set_ylim(-1.0, 3.5)
    F.rect(a2, 0, 0, 0.30, 0.20, fc=F.LIGHT)
    F.rect(a2, 0.03, 0.03, 0.24, 0.14, fc="none", ec=F.BLUE, lw=1.2)
    for (x, y) in ((0.05, 0.05), (0.25, 0.05), (0.05, 0.15), (0.25, 0.15)):
        a2.add_patch(plt.Circle((x, y), 0.012, color=F.RED, zorder=5))
    F.dim(a2, 0, 0.20, 0.30, 0.20, "0,30", off=0.05, size=7.5)
    F.dim(a2, 0.30, 0, 0.30, 0.20, "0,20", off=-0.05, size=7.5)
    F.text(a2, 0.15, -0.07, "Section : 4 HA12 + cadres HA6\nenrobage 3 cm", size=7.5)
    a2.set_xlim(-0.1, 0.42); a2.set_ylim(-0.15, 0.3)
    out["poteau"] = F.save(fig, os.path.join(fd, "p1c3_poteau.png"))

    # poutre : élévation + coupe
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6), gridspec_kw={"width_ratios": [2.6, 1]})
    for a in (a1, a2):
        a.set_aspect("equal"); a.axis("off")
    F.rect(a1, -0.2, 0.25, 4.6, 0.15, fc=F.CONC, hatch="..")  # dalle
    F.rect(a1, -0.2, -1.0, 0.2, 1.25, fc=F.GREY)  # poteau gauche
    F.rect(a1, 4.0, -1.0, 0.2, 1.25, fc=F.GREY)
    F.rect(a1, 0, 0, 4.0, 0.25, fc=F.LIGHT)
    a1.plot([-0.1, -0.1], [-1.2, 0.7], color=F.RED, ls="-.", lw=0.7)
    a1.plot([4.1, 4.1], [-1.2, 0.7], color=F.RED, ls="-.", lw=0.7)
    F.dim(a1, -0.1, 0.4, 4.1, 0.4, "4,20 entre axes", off=0.5, size=7.5)
    F.dim(a1, 0, 0, 4.0, 0, "4,00 entre nus des poteaux", off=-0.3, size=7.5)
    F.text(a1, 2.0, 0.12, "retombée", size=7.5)
    F.text(a1, 2.0, 0.55, "dalle 15 cm", size=7.5)
    a1.set_xlim(-0.6, 4.6); a1.set_ylim(-1.3, 1.1)
    F.rect(a2, -0.5, 0.25, 1.2, 0.15, fc=F.CONC, hatch="..")
    F.rect(a2, 0, 0, 0.20, 0.25, fc=F.LIGHT)
    F.rect(a2, 0, 0, 0.20, 0.40, fc="none", ec=F.NAVY, lw=0.8, z=4)
    F.rect(a2, 0.03, 0.03, 0.14, 0.34, fc="none", ec=F.BLUE, lw=1.1, z=5)
    for x in (0.05, 0.10, 0.15):
        a2.add_patch(plt.Circle((x, 0.05), 0.012, color=F.RED, zorder=6))
    for x in (0.05, 0.15):
        a2.add_patch(plt.Circle((x, 0.35), 0.010, color=F.RED, zorder=6))
    F.dim(a2, 0, 0, 0.2, 0, "0,20", off=-0.07, size=7)
    F.dim(a2, 0.2, 0, 0.2, 0.40, "0,40", off=-0.12, size=7)
    F.dim(a2, -0.02, 0, -0.02, 0.25, "0,25", off=0.07, size=6.5)
    F.text(a2, 0.1, -0.27, "Coupe : 3 HA14 (bas)\n2 HA10 (haut), cadres HA6", size=7)
    a2.set_xlim(-0.55, 0.75); a2.set_ylim(-0.4, 0.5)
    out["poutre"] = F.save(fig, os.path.join(fd, "p1c3_poutre.png"))
    return out


def compute():
    R = {}
    # masse linéique formule
    R["ml10"] = r2(0.006165 * 10 ** 2, 3)
    # cours exemple poteau 20x30 h3
    R["c_b"] = r2(0.20 * 0.30 * 3.00)
    R["c_cof"] = r2(2 * (0.20 + 0.30) * 3.00)
    R["c_Lcad"] = r2(2 * (0.14 + 0.24) + 0.20)
    R["c_ncad"] = math.ceil(3.00 / 0.15 - 1e-9) + 1
    R["c_ha12"] = r2(4 * 3.60 * ML[12])
    R["c_ha6"] = r2(R["c_ncad"] * R["c_Lcad"] * ML[6])
    R["c_tot"] = r2(R["c_ha12"] + R["c_ha6"])
    R["c_ratio"] = r2(R["c_tot"] / R["c_b"])
    # Ex1
    R["e1_L"] = r2(12 * 4.50)
    R["e1_m"] = r2(R["e1_L"] * ML[12])
    R["e1_barres"] = math.ceil(12 / math.floor(12 / 4.50))
    R["e1_chute"] = r2(R["e1_barres"] * 12 - R["e1_L"])
    # Ex2 6 poteaux 20x20 h3
    R["e2_b"] = r2(6 * 0.20 * 0.20 * 3.00)
    R["e2_cof"] = r2(6 * 2 * (0.20 + 0.20) * 3.00)
    R["e2_L12"] = r2(6 * 4 * 3.60)
    R["e2_m12"] = r2(R["e2_L12"] * ML[12])
    R["e2_Lcad"] = r2(2 * (0.14 + 0.14) + 0.20)
    R["e2_ncad"] = math.ceil(3.00 / 0.15 - 1e-9) + 1
    R["e2_L6"] = r2(6 * R["e2_ncad"] * R["e2_Lcad"])
    R["e2_m6"] = r2(R["e2_L6"] * ML[6])
    R["e2_tot"] = r2(R["e2_m12"] + R["e2_m6"])
    R["e2_ratio"] = r2(R["e2_tot"] / R["e2_b"])
    # Ex3 4 poutres
    R["e3_b"] = r2(4 * 4.00 * 0.20 * 0.25)
    R["e3_fond"] = r2(4.00 * 0.20); R["e3_joues"] = r2(2 * 4.00 * 0.25)
    R["e3_cof"] = r2(4 * (R["e3_fond"] + R["e3_joues"]))
    R["e3_Lcad"] = r2(2 * (0.14 + 0.34) + 0.20)
    R["e3_ncad"] = math.ceil(4.00 / 0.20 - 1e-9) + 1
    R["e3_m14"] = r2(4 * 3 * 4.60 * ML[14])
    R["e3_m10"] = r2(4 * 2 * 4.60 * ML[10])
    R["e3_L6"] = r2(4 * R["e3_ncad"] * R["e3_Lcad"])
    R["e3_m6"] = r2(R["e3_L6"] * ML[6])
    R["e3_tot"] = r2(R["e3_m14"] + R["e3_m10"] + R["e3_m6"])
    # Ex4 dalle fil rouge
    R["e4_b"] = r2(10.40 * 8.20 * 0.15)
    R["e4_sf"] = r2(10.00 * 7.80); R["e4_rive"] = r2(2 * (10.40 + 8.20) * 0.15)
    R["e4_cof"] = r2(R["e4_sf"] + R["e4_rive"])
    R["e4_ac"] = r2(R["e4_b"] * 80)
    R["e4_acc"] = r2(R["e4_ac"] * 1.08)
    R["e4_cim"] = r2(R["e4_b"] * 350); R["e4_sacs"] = math.ceil(R["e4_cim"] / 50)
    R["e4_sab"] = r2(R["e4_b"] * 0.40); R["e4_grav"] = r2(R["e4_b"] * 0.80)
    R["e4_eau"] = r2(R["e4_b"] * 175)
    R["e4_toupies"] = math.ceil(R["e4_b"] / 6)
    return R


def cours(out, F_, R):
    d = d1("COURS", "Le béton armé : béton, coffrage, acier", "Cours 3/5 — Poteaux, poutres, dalles", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- métrer le **béton** (m³) des poteaux, poutres et dalles sans compter deux fois les intersections ;",
                   "- métrer le **coffrage** (m²) : surfaces de contact béton / coffrage ;",
                   "- établir une **nomenclature d'aciers** (kg) et utiliser la **méthode des ratios** ;",
                   "- calculer les **matériaux** du béton (ciment, sable, gravier, eau)."])
    d.box("prereq", ["- Cours 1 et 2 : feuille de métré, longueurs à l'axe et entre nus.",
                     "- Connaître les éléments porteurs : semelle, poteau, poutre, chaînage, dalle."])
    d.box("info", ["Sur un chantier de R+1, le béton armé représente souvent **30 à 40 % du prix** du gros œuvre. "
                   "Le chef d'équipe doit commander le bon nombre de sacs de ciment, de barres d'acier et de planches : "
                   "trop, c'est de l'argent immobilisé ; pas assez, c'est le chantier qui s'arrête."])

    d.h1("Le béton (m³)")
    d.p("Un ouvrage en béton armé est payé en trois ouvrages élémentaires : **béton (m³)**, **coffrage (m²)**, "
        "**acier (kg)**. Pour le béton, on calcule le volume géométrique.")
    d.box("method", ["Pour ne **compter qu'une fois** les volumes communs, on adopte une convention (à vérifier dans le CCTP) :",
                     "- **Dalle** : comptée en entier (sur toute sa surface et son épaisseur).",
                     "- **Poutre** : seulement la **retombée** sous la dalle, **entre nus des poteaux**.",
                     "- **Poteau** : du dessus de l'élément inférieur (semelle, dallage, dalle) jusqu'à la **sous-face** de la poutre ou de la dalle."],
          title="✎ MÉTHODE — Règle des intersections")
    d.table(["Élément", "Volume de béton", "Coffrage", "Ratio d'acier usuel*"], [
        ["Semelle", "a × b × h", "côtés : 2(a + b) × h (souvent sans coffrage en fouille)", "40 à 60 kg/m³"],
        ["Longrine", "L × b × h", "2 joues : 2 × L × h", "80 à 100 kg/m³"],
        ["Poteau", "a × b × h", "2(a + b) × h", "100 à 150 kg/m³"],
        ["Poutre", "L × b × (h – ép. dalle)", "fond L × b + 2 joues L × (h – ép.)", "100 à 130 kg/m³"],
        ["Dalle pleine", "S × ép.", "sous-face + rives (P × ép.)", "70 à 90 kg/m³"],
        ["Chaînage", "L × b × h", "2 joues (si coffré)", "80 à 100 kg/m³"]], [2.6, 3.8, 6.8, 4.2], size=9, align="lccc")
    d.p("*Ratios indicatifs pour bâtiment courant (R+1, R+2). Le bureau d'études donne les vrais plans de ferraillage.",
        size=9, italic=True, color="555555")

    d.h2("Composition d'un béton dosé à 350 kg/m³ (valeurs usuelles)")
    d.table(["Constituant", "Pour 1 m³ de béton", "Remarque"], [
        ["Ciment", "350 kg = 7 sacs de 50 kg", "CPJ 42,5 ; sac à commander à l'unité supérieure"],
        ["Sable 0/5", "400 L = 0,40 m³", "sable de rivière lavé (pas de sable de mer non lavé !)"],
        ["Gravier 5/25", "800 L = 0,80 m³", "concassé propre"],
        ["Eau", "175 L environ", "eau potable ; ajuster selon l'humidité du sable"]], [3.4, 5.2, 8.8], align="lcl")
    d.box("warn", ["En climat chaud (plus de 35 °C), bétonner tôt le matin ou en fin de journée et **arroser (cure) "
                   "au moins 7 jours**. Le sable de mer non lavé apporte du sel qui fait rouiller les aciers."])

    d.h1("Le coffrage (m²)")
    d.p("On mesure la **surface de béton en contact avec le coffrage** (planches, contreplaqué, banches). "
        "On ne compte pas les faces coulées contre la terre ou contre un autre béton.")
    d.bullets(["Poteau : les 4 faces → **2 × (a + b) × h**.",
               "Poutre sous dalle : **le fond + les 2 joues** (hauteur des joues = h – épaisseur de dalle).",
               "Dalle : **la sous-face** (surface intérieure entre appuis) **+ les rives** (périmètre extérieur × épaisseur)."])

    d.h1("Les aciers (kg)")
    d.h2("Masse linéique des barres HA")
    d.formula("m (kg/m) = 0,006165 × d²     (d = diamètre en mm)")
    d.table(["Ø (mm)"] + [f"HA{k}" for k in ML], [["kg/m"] + [f"{v:.3f}".replace(".", ",") for v in ML.values()]],
            [2.6] + [2.1] * 7, align="c" * 8)
    d.p("Cette formule vient de la masse volumique de l'acier : 7 850 kg/m³ × π × d² / 4 (d en m), soit 0,006165 × d² avec d en mm. Les barres sont livrées en "
        "**12 m** : il faut prévoir les **chutes** (5 à 10 %).")
    d.h2("La nomenclature (méthode détaillée)")
    d.p("Pour chaque **repère** d'armature : nombre × longueur unitaire = longueur totale ; longueur totale × masse linéique = masse.")
    d.box("method", ["- Longueur d'une barre droite = longueur de l'élément + **ancrages / recouvrements** (donnés par le plan).",
                     "- Longueur d'un cadre (simplifiée) = **périmètre du cadre + 2 crochets de 10 cm**. "
                     "Les côtés du cadre = dimensions de la section – 2 × enrobage.",
                     "- Nombre de cadres = (longueur ÷ espacement, arrondi au supérieur) **+ 1**."],
          title="✎ MÉTHODE — Longueurs d'armatures")
    d.h2("La méthode des ratios (méthode rapide)")
    d.formula("Masse d'acier (kg) = Volume de béton (m³) × ratio (kg/m³)")
    d.p("On l'utilise en **avant-projet**, quand les plans de ferraillage n'existent pas encore.")

    d.h1("Exemple résolu : un poteau 20 × 30", page_break=True)
    d.fig(F_["poteau"], 12, "Figure 1 — Poteau 20 × 30, hauteur 3,00 m, 4 HA12 (longueur 3,60 m) et cadres HA6 / 15 cm")
    d.table(["Ouvrage", "Calcul", "Résultat"], [
        ["Béton", "0,20 × 0,30 × 3,00", f"{pf(R['c_b'])} m³"],
        ["Coffrage", "2 × (0,20 + 0,30) × 3,00", f"{pf(R['c_cof'])} m²"],
        ["HA12", "4 × 3,60 = 14,40 m × 0,888", f"{pf(R['c_ha12'])} kg"],
        ["Cadre HA6 : longueur", "côtés 0,14 et 0,24 → 2 × (0,14 + 0,24) + 0,20", f"{pf(R['c_Lcad'])} m"],
        ["Cadres : nombre", "3,00 ÷ 0,15 = 20 → 20 + 1", f"{R['c_ncad']} cadres"],
        ["HA6", f"{R['c_ncad']} × {pf(R['c_Lcad'])} = {pf(R['c_ncad']*R['c_Lcad'])} m × 0,222", f"{pf(R['c_ha6'])} kg"],
        ["Total acier", f"{pf(R['c_ha12'])} + {pf(R['c_ha6'])}", f"**{pf(R['c_tot'])} kg**"],
        ["Ratio", f"{pf(R['c_tot'])} ÷ {pf(R['c_b'])}", f"{pf(R['c_ratio'])} kg/m³"]],
        [4.0, 9.0, 4.4], align="lcr")
    d.box("retenir", ["- Toujours vérifier le **ratio** obtenu : s'il sort des valeurs usuelles, chercher l'erreur.",
                      f"- Ici {pf(R['c_ratio'])} kg/m³ : un peu faible pour un poteau, normal pour un petit poteau peu armé."])

    d.h1("Vocabulaire à retenir", number=False)
    d.table(["Mot", "Sens"], [["Enrobage", "Épaisseur de béton entre l'acier et la surface (2,5 à 4 cm, plus en zone saline)."],
                              ["Retombée", "Partie de la poutre qui dépasse sous la dalle."],
                              ["Cadre / étrier", "Armature transversale fermée qui tient les barres longitudinales."],
                              ["Chapeau", "Barre du haut, au-dessus des appuis."],
                              ["BPE", "Béton prêt à l'emploi, livré par camion toupie (6 à 8 m³)."]], [4.0, 13.4])

    d.h1("Fiche de synthèse — Cours 3", number=False, page_break=True)
    d.box("retenir", ["- Un ouvrage BA = **béton (m³) + coffrage (m²) + acier (kg)**.",
                      "- Intersections : dalle entière ; poutre = **retombée entre nus des poteaux** ; poteau jusqu'à la **sous-face**.",
                      "- Coffrage = **surfaces de contact** : poteau 2(a + b)h ; poutre fond + 2 joues ; dalle sous-face + rives.",
                      "- **m = 0,006165 × d²** (kg/m) : HA6 0,222 ; HA8 0,395 ; HA10 0,617 ; HA12 0,888 ; HA14 1,208 ; HA16 1,578.",
                      "- Cadre = périmètre (section – 2 enrobages) + 2 crochets ; nombre = L/e (arrondi sup.) + 1.",
                      "- Ratios : semelles 40–60 ; poteaux 100–150 ; poutres 100–130 ; dalles 70–90 kg/m³.",
                      "- Béton 350 : **7 sacs de ciment, 0,40 m³ de sable, 0,80 m³ de gravier, 175 L d'eau** par m³.",
                      "- Climat chaud et salin : cure 7 jours, sable lavé, enrobage suffisant."],
          title="★ L'ESSENTIEL")
    d.table(["Élément", "Béton (m³)", "Coffrage (m²)"], [
        ["Poteau a × b, haut. h", "a × b × h", "2(a + b) × h"],
        ["Poutre b × h, dalle e, L entre nus", "L × b × (h – e)", "L × b + 2 × L × (h – e)"],
        ["Dalle S, ép. e, périmètre P", "S × e", "S sous-face + P × e"]], [6.4, 5.0, 6.0], align="lcc")
    return d.save(os.path.join(out, "P1-03_Cours_Beton_arme.docx"))


def td(out, F_):
    d = d1("TRAVAUX DIRIGÉS", "TD 3 — Béton armé : béton, coffrage, acier", "4 exercices progressifs", SHORT, student=True)
    td_consignes(d, ["- Masses linéiques : HA6 0,222 — HA10 0,617 — HA12 0,888 — HA14 1,208 kg/m. Enrobage 3 cm.",
                     "- Béton dosé à 350 kg/m³ : 0,40 m³ de sable, 0,80 m³ de gravier, 175 L d'eau par m³."])
    d.ex("Exercice 1 ★ — Masses et découpe des barres")
    d.numbered(["Retrouver la masse linéique d'une barre HA10 avec la formule du cours.",
                "Une semelle filante demande **12 barres HA12 de 4,50 m**. Calculer la longueur totale et la masse.",
                "Les barres sont vendues en 12 m. Combien de barres faut-il acheter (on ne raboute pas les chutes) ? "
                "Quelle longueur de chute ?"])
    d.lines(5)
    d.ex("Exercice 2 ★★ — Six poteaux 20 × 20")
    d.p("Un garage comporte **6 poteaux identiques** de 20 × 20 cm, hauteur **3,00 m** (dessus dallage → sous-face poutre). "
        "Armatures par poteau : **4 HA12 de 3,60 m** ; cadres **HA6 espacés de 15 cm**.")
    d.numbered(["Calculer le volume de béton des 6 poteaux.", "Calculer la surface de coffrage.",
                "Calculer la longueur d'un cadre (section 20 × 20, enrobage 3 cm, 2 crochets de 10 cm) et le nombre de cadres par poteau.",
                "Établir la nomenclature des aciers et la masse totale.", "Calculer le ratio en kg/m³ et commenter."])
    d.lines(8)
    d.ex("Exercice 3 ★★ — Quatre poutres sous dalle")
    d.fig(F_["poutre"], 15.5, "Figure — Poutre 20 × 40 sous dalle de 15 cm, entre poteaux 20 × 20")
    d.p("Le plancher comporte **4 poutres identiques** (figure). Armatures par poutre : **3 HA14** et **2 HA10** de "
        "**4,60 m** ; cadres **HA6 espacés de 20 cm** sur la longueur entre nus.")
    d.numbered(["Calculer le volume de béton des retombées (convention du cours).",
                "Calculer le coffrage d'une poutre (fond + 2 joues) puis des 4 poutres.",
                "Calculer la longueur d'un cadre et le nombre de cadres par poutre.",
                "Établir la nomenclature (HA14, HA10, HA6) pour les 4 poutres et la masse totale."])
    d.lines(8)
    d.ex("Exercice 4 ★★★ — Dalle pleine du fil rouge")
    d.p("Le fil rouge (10,40 × 8,20 hors œuvre, murs de 20) est couvert par une **dalle pleine de 15 cm** qui repose sur toute "
        "l'épaisseur des murs. Il n'y a pas de refend.")
    d.numbered(["Calculer le volume de béton de la dalle.",
                "Calculer le coffrage : sous-face (dimensions intérieures) + rives (périmètre extérieur × 0,15).",
                "Calculer la masse d'acier par la méthode des ratios (**80 kg/m³**), puis la masse à commander avec **8 %** de chutes.",
                "Calculer les quantités de ciment (en sacs), de sable, de gravier et d'eau.",
                "Si l'on commande du **BPE** en toupies de **6 m³**, combien de toupies faut-il ?"])
    d.lines(8)
    return d.save(os.path.join(out, "P1-03_TD_Beton_arme.docx"))


def corrige(out, F_, R):
    d = d1("CORRIGÉ", "Corrigé TD 3 — Béton armé", "Corrigé détaillé, étape par étape", SHORT)
    corr_intro(d, "TD 3")
    d.ex("Exercice 1 — Masses et découpe")
    d.step("1.", "m = 0,006165 × 10² = 0,6165 → arrondi à 3 décimales")
    d.result(f"HA10 : {pf(R['ml10'], 3)} kg/m")
    d.step("2.", f"L = 12 × 4,50 = {pf(R['e1_L'])} m ; m = {pf(R['e1_L'])} × 0,888")
    d.result(f"Masse = {pf(R['e1_m'])} kg")
    d.step("3.", "Dans une barre de 12 m on coupe 12 ÷ 4,50 = 2,67 → **2 morceaux** (9,00 m) ; il reste 3,00 m de chute par barre.")
    d.calc(f"12 morceaux ÷ 2 = {R['e1_barres']} barres ; chute = {R['e1_barres']} × 12 – {pf(R['e1_L'])} = {pf(R['e1_chute'])} m")
    d.result(f"{R['e1_barres']} barres de 12 m — {pf(R['e1_chute'])} m de chutes (réutilisables pour des petites pièces)")

    d.ex("Exercice 2 — Six poteaux 20 × 20")
    d.step("1.", f"V = 6 × 0,20 × 0,20 × 3,00")
    d.result(f"{pf(R['e2_b'])} m³")
    d.step("2.", "Coffrage = 6 × 2 × (0,20 + 0,20) × 3,00")
    d.result(f"{pf(R['e2_cof'])} m²")
    d.step("3.", f"Côtés du cadre : 0,20 – 2 × 0,03 = 0,14 m ; L = 2 × (0,14 + 0,14) + 2 × 0,10 = {pf(R['e2_Lcad'])} m")
    d.calc(f"Nombre : 3,00 ÷ 0,15 = 20 espaces → 20 + 1 = {R['e2_ncad']} cadres par poteau")
    d.step("4.", "Nomenclature :")
    d.table(["Repère", "Ø", "Nb", "L unit. (m)", "L totale (m)", "kg/m", "Masse (kg)"], [
        ["Barres long.", "HA12", "6 × 4 = 24", "3,60", pf(R["e2_L12"]), "0,888", pf(R["e2_m12"])],
        ["Cadres", "HA6", f"6 × {R['e2_ncad']} = {6*R['e2_ncad']}", pf(R["e2_Lcad"]), pf(R["e2_L6"]), "0,222", pf(R["e2_m6"])],
        ["**Total**", "", "", "", "", "", f"**{pf(R['e2_tot'])}**"]],
        [2.6, 1.4, 2.6, 2.2, 2.6, 1.8, 2.6], align="lcccccr", bold_last=True)
    d.step("5.", f"Ratio = {pf(R['e2_tot'])} ÷ {pf(R['e2_b'])}")
    d.result(f"{pf(R['e2_ratio'])} kg/m³ — dans la fourchette usuelle des poteaux (100 à 150 kg/m³) ✓")

    d.ex("Exercice 3 — Quatre poutres")
    d.step("1.", "Retombée : hauteur 0,40 – 0,15 = 0,25 m ; longueur entre nus 4,00 m.")
    d.calc("V = 4 × 4,00 × 0,20 × 0,25")
    d.result(f"{pf(R['e3_b'])} m³")
    d.step("2.", f"Fond = 4,00 × 0,20 = {pf(R['e3_fond'])} m² ; joues = 2 × 4,00 × 0,25 = {pf(R['e3_joues'])} m²")
    d.calc(f"1 poutre = {pf(R['e3_fond'] + R['e3_joues'])} m² ; 4 poutres = 4 × {pf(R['e3_fond'] + R['e3_joues'])}")
    d.result(f"Coffrage = {pf(R['e3_cof'])} m²")
    d.step("3.", f"Côtés du cadre : 0,20 – 0,06 = 0,14 et 0,40 – 0,06 = 0,34 → L = 2 × (0,14 + 0,34) + 0,20 = {pf(R['e3_Lcad'])} m")
    d.calc(f"Nombre : 4,00 ÷ 0,20 = 20 → 20 + 1 = {R['e3_ncad']} cadres par poutre")
    d.step("4.", "Nomenclature pour 4 poutres :")
    d.table(["Repère", "Ø", "Nb", "L unit. (m)", "L totale (m)", "kg/m", "Masse (kg)"], [
        ["Barres inf.", "HA14", "4 × 3 = 12", "4,60", pf(12 * 4.60), "1,208", pf(R["e3_m14"])],
        ["Barres sup.", "HA10", "4 × 2 = 8", "4,60", pf(8 * 4.60), "0,617", pf(R["e3_m10"])],
        ["Cadres", "HA6", f"4 × {R['e3_ncad']} = {4*R['e3_ncad']}", pf(R["e3_Lcad"]), pf(R["e3_L6"]), "0,222", pf(R["e3_m6"])],
        ["**Total**", "", "", "", "", "", f"**{pf(R['e3_tot'])}**"]],
        [2.6, 1.4, 2.6, 2.2, 2.6, 1.8, 2.6], align="lcccccr", bold_last=True)

    d.ex("Exercice 4 — Dalle pleine du fil rouge")
    d.step("1.", "V = 10,40 × 8,20 × 0,15")
    d.result(f"{pf(R['e4_b'])} m³")
    d.step("2.", f"Sous-face = 10,00 × 7,80 = {pf(R['e4_sf'])} m² ; rives = 2 × (10,40 + 8,20) × 0,15 = {pf(R['e4_rive'])} m²")
    d.result(f"Coffrage = {pf(R['e4_cof'])} m²")
    d.step("3.", f"Acier = {pf(R['e4_b'])} × 80 = {pf(R['e4_ac'])} kg ; à commander : × 1,08")
    d.result(f"{pf(R['e4_acc'])} kg à commander")
    d.step("4.", f"Ciment = {pf(R['e4_b'])} × 350 = {pf(R['e4_cim'])} kg → ÷ 50 = {pf(R['e4_cim']/50)} → **{R['e4_sacs']} sacs**")
    d.calc(f"Sable = {pf(R['e4_b'])} × 0,40 = {pf(R['e4_sab'])} m³ ; gravier = {pf(R['e4_b'])} × 0,80 = {pf(R['e4_grav'])} m³")
    d.calc(f"Eau = {pf(R['e4_b'])} × 175 = {pf(R['e4_eau'])} L (≈ {pf(R['e4_eau']/1000)} m³)")
    d.step("5.", f"{pf(R['e4_b'])} ÷ 6 = {pf(R['e4_b']/6)} → arrondi supérieur")
    d.result(f"{R['e4_toupies']} toupies (la dernière partiellement remplie : prévenir la centrale à béton)")
    return d.save(os.path.join(out, "P1-03_Corrige_TD_Beton_arme.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_), corrige(out, F_, R)], R
