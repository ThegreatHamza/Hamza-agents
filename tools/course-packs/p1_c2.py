# -*- coding: utf-8 -*-
"""Pack 1 — Cours 2 : terrassements et fondations."""
import os, math
import figs as F
from lib import pf, r2
from common import d1, td_consignes, corr_intro

SHORT = "Métré C2 — Terrassements et fondations"


def figures(fd):
    out = {}
    # coupe semelle filante
    fig, ax = F.new(7, 5.2)
    F.poly(ax, [(-2.2, 0), (2.2, 0), (2.2, -1.6), (-2.2, -1.6)], fc=F.EARTH, ec="none")
    F.rect(ax, -0.30, -0.80, 0.60, 0.80, fc="white", ec=F.NAVY, lw=0.8, z=2)  # fouille
    F.rect(ax, -0.30, -0.80, 0.60, 0.05, fc="#AAB2BD", z=3)
    F.rect(ax, -0.25, -0.75, 0.50, 0.25, fc=F.CONC, hatch="..", z=3)
    F.rect(ax, -0.10, -0.50, 0.20, 0.70, fc="#B8C4D6", hatch="//", z=3)
    F.rect(ax, 0.10, 0.10, 1.9, 0.10, fc=F.CONC, z=3)
    F.rect(ax, 0.10, -0.10, 1.9, 0.20, fc="#E9DFC9", hatch="oo", z=2)
    ax.plot([-2.2, -0.30], [0, 0], color="#6b4f2a", lw=1.5)
    ax.plot([0.30, 2.2], [0, 0], color="#6b4f2a", lw=1.5, ls=":")
    ax.plot([0, 0], [-1.0, 0.45], color=F.RED, lw=0.8, ls="-.")
    F.text(ax, 0.0, 0.55, "axe du mur", size=7.5, color=F.RED)
    F.text(ax, -1.25, 0.12, "TN ±0,00", size=8)
    F.text(ax, 1.05, 0.35, "dallage 10 cm", size=7.5)
    F.text(ax, 1.05, -0.32, "hérisson 20 cm", size=7.5)
    F.text(ax, 0.95, -0.62, "soubassement agglos pleins 20", size=7.5, ha="left")
    ax.plot([0.1, 0.9], [-0.35, -0.6], color="#555", lw=0.5)
    F.text(ax, 0.95, -0.98, "semelle 0,50 × 0,25", size=7.5, ha="left")
    ax.plot([0.25, 0.9], [-0.62, -0.95], color="#555", lw=0.5)
    F.text(ax, 0.95, -1.25, "béton de propreté 5 cm", size=7.5, ha="left")
    ax.plot([0.2, 0.9], [-0.78, -1.22], color="#555", lw=0.5)
    F.dim(ax, -0.30, -0.80, 0.30, -0.80, "0,60", off=-0.25, size=7.5)
    F.dim(ax, -0.30, 0.0, -0.30, -0.80, "0,80", off=-0.3, size=7.5)
    F.text(ax, -1.25, -0.62, "fond de fouille −0,80", size=7.5)
    ax.set_xlim(-2.3, 2.6); ax.set_ylim(-1.7, 0.8)
    out["coupe"] = F.save(fig, os.path.join(fd, "p1c2_coupe.png"))

    # plan fondation Ex2 (rigoles + refend)
    fig, ax = F.new(7.5, 5.4)
    L, l = 12.6, 9.4
    F.rect(ax, 0, 0, L, l, fc=F.EARTH, ec=F.NAVY, lw=0.8)
    F.rect(ax, 0.4, 0.4, L - 0.8, l - 0.8, fc="white", ec=F.NAVY, lw=0.8)
    # refend trench centred x=6.3
    F.rect(ax, 6.0, 0.4, 0.6, l - 0.8, fc=F.EARTH, ec=F.NAVY, lw=0.8)
    ax.plot([0.1, L - 0.1, L - 0.1, 0.1, 0.1], [0.1, 0.1, l - 0.1, l - 0.1, 0.1], color=F.RED, ls="--", lw=0.9)
    ax.plot([6.3, 6.3], [0.1, l - 0.1], color=F.RED, ls="--", lw=0.9)
    F.dim(ax, 0, l, L, l, "12,60 (hors œuvre)", off=0.7)
    F.dim(ax, L, 0, L, l, "9,40", off=-0.7)
    F.dim(ax, 6.6, 0.4, 6.6, l - 0.4, "8,60 (entre bords de fouilles)", off=-1.4, size=8)
    F.text(ax, 3.0, 4.7, "Fouilles en rigole\nlargeur 0,60 — profondeur 0,80\n(centrées sur l'axe des murs)", size=8.5)
    F.text(ax, 6.3, -0.75, "murs 20 cm — refend transversal au milieu", size=8)
    ax.set_xlim(-1.5, 14.2); ax.set_ylim(-1.4, 10.9)
    out["rigoles"] = F.save(fig, os.path.join(fd, "p1c2_rigoles.png"))

    # semelles isolées plan + coupe
    fig, (a1, a2) = __import__("matplotlib.pyplot").pyplot.subplots(1, 2, figsize=(9.5, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})
    for a in (a1, a2):
        a.set_aspect("equal"); a.axis("off")
    for i in range(3):
        for j in range(3):
            x, y = i * 4.0, j * 3.5
            F.rect(a1, x - 0.7, y - 0.7, 1.4, 1.4, fc=F.EARTH, ec=F.NAVY, lw=0.6)
            F.rect(a1, x - 0.5, y - 0.5, 1.0, 1.0, fc=F.CONC, ec=F.NAVY, lw=0.8)
            F.rect(a1, x - 0.125, y - 0.125, 0.25, 0.25, fc=F.NAVY)
    for i, n in enumerate("ABC"):
        a1.plot([i * 4.0] * 2, [-1.3, 8.3], color=F.RED, ls="-.", lw=0.6)
        F.text(a1, i * 4.0, 8.6, n, size=9, bold=True, color=F.RED)
    for j in range(3):
        a1.plot([-1.3, 9.3], [j * 3.5] * 2, color=F.RED, ls="-.", lw=0.6)
        F.text(a1, -1.6, j * 3.5, str(j + 1), size=9, bold=True, color=F.RED)
    F.dim(a1, 0, -1.0, 4.0, -1.0, "4,00", off=-0.3)
    F.dim(a1, 4.0, -1.0, 8.0, -1.0, "4,00", off=-0.3)
    F.dim(a1, 9.0, 0, 9.0, 3.5, "3,50", off=-0.4)
    F.dim(a1, 9.0, 3.5, 9.0, 7.0, "3,50", off=-0.4)
    a1.set_xlim(-2.2, 10.2); a1.set_ylim(-2.0, 9.2)
    F.text(a1, 4.0, -2.0, "Vue en plan : 9 semelles isolées", size=8.5)
    # coupe
    F.poly(a2, [(-1.6, 0), (1.6, 0), (1.6, -1.5), (-1.6, -1.5)], fc=F.EARTH, ec="none")
    F.rect(a2, -0.7, -1.10, 1.4, 1.10, fc="white", ec=F.NAVY, lw=0.8)
    F.rect(a2, -0.6, -1.10, 1.2, 0.05, fc="#AAB2BD")
    F.rect(a2, -0.5, -1.05, 1.0, 0.30, fc=F.CONC, hatch="..")
    F.rect(a2, -0.125, -0.75, 0.25, 0.75, fc="#B8C4D6", hatch="//", z=4)
    a2.plot([-1.6, 1.6], [0, 0], color="#6b4f2a", lw=1.5)
    F.dim(a2, -0.7, -1.10, 0.7, -1.10, "1,40", off=-0.25, size=7.5)
    F.dim(a2, -0.5, -0.75, 0.5, -0.75, "1,00", off=0.18, size=7)
    F.dim(a2, -0.7, 0, -0.7, -1.10, "1,10", off=-0.3, size=7.5)
    F.dim(a2, 0.5, -1.05, 0.5, -0.75, "0,30", off=-0.3, size=7)
    F.text(a2, 0.0, 0.35, "amorce de poteau 25 × 25 (jusqu'au TN)", size=7.5)
    F.text(a2, 1.0, -1.32, "béton de propreté 1,20 × 1,20 × 0,05", size=7, ha="center")
    F.text(a2, -1.15, 0.12, "TN", size=8)
    a2.set_xlim(-1.7, 1.9); a2.set_ylim(-1.8, 0.9)
    F.text(a2, 0, -1.75, "Coupe sur une semelle", size=8.5)
    out["isolees"] = F.save(fig, os.path.join(fd, "p1c2_isolees.png"))
    return out


def compute():
    R = {}
    # cours (fil rouge 10,40 x 8,20, e=0,20)
    R["c_L"] = 36.40
    R["c_fouille"] = r2(36.40 * 0.60 * 0.80)
    R["c_bp"] = r2(36.40 * 0.60 * 0.05)
    R["c_sem"] = r2(36.40 * 0.50 * 0.25)
    # Ex1
    R["e1_S"] = r2((10.40 + 4.0) * (8.20 + 4.0))
    R["e1_V"] = r2(R["e1_S"] * 0.20)
    R["e1_Vf"] = r2(R["e1_V"] * 1.25)
    R["e1_voy"] = math.ceil(R["e1_Vf"] / 8)
    # Ex2
    R["e2_pax"] = r2(2 * (12.40 + 9.20))
    R["e2_Lref"] = r2(9.40 - 2 * (0.10 + 0.30))
    R["e2_Lf"] = r2(R["e2_pax"] + R["e2_Lref"])
    R["e2_Vf"] = r2(R["e2_Lf"] * 0.60 * 0.80)
    R["e2_bp"] = r2(R["e2_Lf"] * 0.60 * 0.05)
    R["e2_Lsref"] = r2(9.40 - 2 * (0.10 + 0.25))
    R["e2_Ls"] = r2(R["e2_pax"] + R["e2_Lsref"])
    R["e2_sem"] = r2(R["e2_Ls"] * 0.50 * 0.25)
    # Ex3
    R["e3_f"] = r2(9 * 1.40 * 1.40 * 1.10)
    R["e3_bp"] = r2(9 * 1.20 * 1.20 * 0.05)
    R["e3_s"] = r2(9 * 1.00 * 1.00 * 0.30)
    R["e3_h_am"] = r2(1.10 - 0.05 - 0.30)
    R["e3_am"] = r2(9 * 0.25 * 0.25 * R["e3_h_am"])
    R["e3_ouv"] = r2(R["e3_bp"] + R["e3_s"] + R["e3_am"])
    R["e3_remb"] = r2(R["e3_f"] - R["e3_ouv"])
    R["e3_evac"] = r2(R["e3_ouv"] * 1.25)
    R["e3_cim"] = r2(R["e3_s"] * 350)
    R["e3_sacs"] = math.ceil(R["e3_cim"] / 50)
    # Ex4 (fil rouge)
    R["e4_soubT"] = r2(36.40 * 0.20 * 0.50)
    R["e4_ouv"] = r2(R["c_bp"] + R["c_sem"] + R["e4_soubT"])
    R["e4_remb"] = r2(R["c_fouille"] - R["e4_ouv"])
    R["e4_evac"] = r2(R["e4_ouv"] * 1.25)
    R["e4_soub_m2"] = r2(36.40 * 0.70)
    R["e4_S"] = r2(10.00 * 7.80)
    R["e4_her"] = r2(R["e4_S"] * 0.20)
    R["e4_dal"] = r2(R["e4_S"] * 0.10)
    R["e4_poly"] = r2(R["e4_S"] * 1.10)
    R["e4_ts"] = r2(R["e4_S"] * 1.15)
    R["e4_nts"] = math.ceil(R["e4_ts"] / 14.40)
    R["e4_cim"] = r2(R["e4_dal"] * 350)
    R["e4_sacs"] = math.ceil(R["e4_cim"] / 50)
    return R


def cours(out, F_, R):
    d = d1("COURS", "Terrassements et fondations", "Cours 2/5 — Du décapage au dallage sur terre-plein", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- métrer un **décapage**, des **fouilles** en pleine masse, en rigole et en puits ;",
                   "- calculer un **remblai** et un volume d'**évacuation** avec le **foisonnement** ;",
                   "- métrer le **béton de propreté**, les **semelles filantes et isolées**, le **soubassement** ;",
                   "- métrer un **dallage sur terre-plein** (hérisson, film polyane, béton, treillis soudé)."])
    d.box("prereq", ["- Cours 1 : feuille de métré, unités, **périmètre à l'axe** (P axe = P ext – 4e).",
                     "- Lire une **coupe** de fondation et ses niveaux (TN, fond de fouille)."])
    d.box("info", ["Le fil rouge du pack : un **bâtiment de 10,40 m × 8,20 m hors œuvre**, murs extérieurs en agglos de 20 cm, "
                   "fondé sur **semelles filantes**. Le sol est une terre ordinaire. On prépare l'avant-métré du lot "
                   "**terrassement – fondations** avant de remettre l'offre."])

    d.h1("Les travaux de terrassement")
    d.table(["Ouvrage", "Description", "Unité", "Calcul"], [
        ["Décapage", "Enlever la terre végétale (10 à 30 cm) sur l'emprise du bâtiment + abords",
         "m² (ou m³)", "S = L × l  (V = S × ép.)"],
        ["Fouille en pleine masse", "Grand volume pour un sous-sol, une citerne, un bassin", "m³", "V = L × l × h"],
        ["Fouille en rigole", "Tranchée longue et étroite sous les murs (semelles filantes)", "m³",
         "V = L axe × b × h"],
        ["Fouille en puits", "Trou isolé sous un poteau (semelle isolée)", "m³", "V = Nb × a × b × h"],
        ["Remblai", "Remettre de la terre autour des fondations et la compacter", "m³",
         "V = V fouille – V ouvrages"],
        ["Évacuation", "Charger et transporter la terre en trop à la décharge", "m³", "V excédent × Cf"],
    ], [3.3, 7.6, 2.2, 4.3], size=9)
    d.box("method", ["Une tranchée de largeur b **centrée sur l'axe du mur** se mesure avec la **longueur à l'axe** :",
                     "= V fouille en rigole = P axe × b × h",
                     "Dans les angles, ce qui dépasse à l'extérieur compense exactement ce qui manque à l'intérieur : "
                     "le calcul est juste.",
                     "Pour une tranchée sous un refend : longueur **entre les bords des tranchées** extérieures."],
          title="✎ MÉTHODE — Fouilles en rigole")

    d.h1("Le foisonnement")
    d.p("Quand on creuse, la terre se décompacte : **1 m³ en place donne plus de 1 m³ de terre en tas ou dans le camion**. "
        "C'est le **foisonnement**. On le prend en compte pour l'**évacuation** (nombre de camions) et pour le stockage.")
    d.formula("V foisonné = V en place × Cf")
    d.table(["Nature du sol", "Coefficient de foisonnement Cf (valeurs usuelles)"], [
        ["Sable, gravier", "1,10 à 1,15"], ["Terre ordinaire", "1,20 à 1,25"], ["Argile, marne", "1,25 à 1,35"],
        ["Roche (basalte) après minage ou brise-roche", "1,40 à 1,60"]], [8.0, 9.4], align="lc")
    d.box("warn", ["Dans ce pack, on admet que **la terre extraite et remise en remblai compacté retrouve son volume en place**. "
                   "Le volume en trop (à évacuer) est donc égal, en place, au **volume des ouvrages enterrés**. "
                   "On le multiplie par Cf pour obtenir le volume à transporter."])
    d.formula("V à évacuer (foisonné) = (V fouille – V remblai) × Cf = V ouvrages enterrés × Cf")

    d.h1("Les ouvrages de fondation")
    d.fig(F_["coupe"], 13, "Figure 1 — Coupe type sur semelle filante (fil rouge)")
    d.table(["Ouvrage", "Unité", "Calcul", "Remarque"], [
        ["Béton de propreté", "m³", "L × b × 0,05", "5 cm en fond de fouille ; protège le béton de la terre"],
        ["Semelle filante", "m³", "L axe × b × h", "sous refend : longueur **entre nus des semelles**"],
        ["Semelle isolée", "m³", "Nb × a × b × h", "sous chaque poteau"],
        ["Amorce de poteau", "m³", "Nb × a × b × h", "du dessus de semelle jusqu'au niveau prévu"],
        ["Longrine", "m³", "L entre semelles × b × h", "poutre de liaison entre semelles isolées"],
        ["Soubassement", "m²", "L axe × h", "agglos pleins ou béton, du dessus de semelle au dallage"],
        ["Hérisson", "m³", "S int × ép.", "pierres cassées 20 cm sous dallage"],
        ["Film polyane", "m²", "S int (+ recouvrements)", "barrière contre l'humidité et le sel"],
        ["Dallage béton", "m³", "S int × ép.", "souvent 10 à 12 cm, armé d'un treillis soudé"],
        ["Treillis soudé", "m² ou U", "S × (1 + recouvrement)", "panneaux de 2,40 × 6,00 = 14,40 m²"],
    ], [3.3, 1.6, 4.2, 8.3], size=9, align="lcll")
    d.box("warn", ["En zone côtière (Djibouti, Dakar, Nouakchott…), le sol et l'air sont **salins** : béton de propreté "
                   "obligatoire, enrobage suffisant des aciers, film polyane sous dallage. Ce sont des quantités à ne pas oublier."])

    d.h1("Exemple résolu : fondations du fil rouge", page_break=True)
    d.p("Bâtiment 10,40 × 8,20 hors œuvre, murs de 20 cm. Fouille en rigole 0,60 × 0,80 ; béton de propreté 5 cm ; "
        "semelle filante 0,50 × 0,25 (voir figure 1).")
    d.table(["N°", "Désignation", "Nb", "Long.", "Larg.", "Haut.", "Q. partielle", "U"], [
        ["1.1", "Fouille en rigole (L = P axe)", "1", "36,40", "0,60", "0,80", pf(R["c_fouille"]), "m³"],
        ["1.2", "Béton de propreté", "1", "36,40", "0,60", "0,05", pf(R["c_bp"]), "m³"],
        ["1.3", "Béton semelle filante", "1", "36,40", "0,50", "0,25", pf(R["c_sem"]), "m³"],
    ], [1.0, 5.6, 1.0, 1.6, 1.6, 1.6, 2.4, 1.0], align="clcccccc")
    d.p(f"P axe = 2 × (10,20 + 8,00) = 36,40 m (cours 1). Fouille : 36,40 × 0,60 × 0,80 = 17,472 → **{pf(R['c_fouille'])} m³**.")

    d.h2("Remblai et évacuation (méthode)")
    d.numbered(["Calculer le volume de la fouille.",
                "Calculer le volume des **ouvrages enterrés** (sous le terrain naturel) : propreté + semelle + partie enterrée du soubassement.",
                "Remblai = V fouille – V ouvrages enterrés.",
                "Évacuation = V ouvrages enterrés × Cf (si toute la terre restante sert au remblai)."])
    d.box("retenir", ["- On métre les terres **en place** (volume du trou) ; le foisonnement ne sert qu'au transport.",
                      "- Les ouvrages enterrés « prennent la place » de la terre : c'est ce volume qu'on évacue.",
                      "- Nombre de camions = V foisonné ÷ capacité du camion, **arrondi à l'unité supérieure**."])

    d.h1("Dallage sur terre-plein")
    d.p("Le dallage se métre sur la **surface intérieure** (entre nus intérieurs des soubassements). "
        "Ordre d'exécution : remblai compacté → hérisson → film polyane → treillis soudé → béton.")
    d.box("method", ["Fil rouge : S int = 10,00 × 7,80 = 78,00 m²",
                     "- Hérisson 20 cm : 78,00 × 0,20 = 15,60 m³",
                     "- Polyane : 78,00 m² au métré ; à commander avec 10 % de recouvrement → 85,80 m²",
                     "- Dallage 10 cm : 78,00 × 0,10 = 7,80 m³",
                     "- Treillis soudé : 78,00 × 1,15 (recouvrements) = 89,70 m² → 89,70 ÷ 14,40 = 6,23 → **7 panneaux**"],
          title="✎ EXEMPLE — Dallage du fil rouge")

    d.h1("Vocabulaire à retenir", number=False)
    d.table(["Mot", "Sens"], [["TN", "Terrain naturel : niveau du sol avant travaux."],
                              ["Fond de fouille", "Niveau bas de la tranchée ou du trou."],
                              ["Foisonnement", "Augmentation de volume de la terre extraite."],
                              ["Hérisson", "Couche de pierres sèches sous le dallage (drainage)."],
                              ["Soubassement", "Partie basse du mur entre la semelle et le dallage."]], [4.0, 13.4])

    d.h1("Fiche de synthèse — Cours 2", number=False, page_break=True)
    d.box("retenir", ["- Décapage : **m²** (ou m³ = S × épaisseur) sur l'emprise + abords.",
                      "- Fouilles : **m³** ; en rigole → **P axe × b × h** ; en puits → Nb × a × b × h.",
                      "- Sous refend : longueur **entre bords de fouilles** (fouilles) ou **entre nus des semelles** (béton).",
                      "- **Remblai = V fouille – V ouvrages enterrés.**",
                      "- **Évacuation = V ouvrages enterrés × Cf** (Cf terre ordinaire ≈ 1,25).",
                      "- Béton de propreté 5 cm, semelles, amorces, longrines : **m³**.",
                      "- Soubassement : **m²** (P axe × hauteur).",
                      "- Dallage : surface **intérieure** ; hérisson et béton en m³, polyane en m², treillis en m² ou panneaux.",
                      "- Objets à commander (camions, sacs, panneaux) : **arrondi à l'unité supérieure**."],
          title="★ L'ESSENTIEL")
    d.table(["Ouvrage", "Formule", "Unité"], [
        ["Fouille en rigole", "P axe × b × h", "m³"], ["Fouille en puits", "Nb × a × b × h", "m³"],
        ["Béton de propreté", "L × b × 0,05", "m³"], ["Semelle filante", "L axe × b × h", "m³"],
        ["Remblai", "V fouille – V ouvrages", "m³"], ["Évacuation", "V ouvrages × Cf", "m³"],
        ["Hérisson / dallage", "S int × ép.", "m³"], ["Ciment (béton dosé à 350)", "V × 350 kg ÷ 50", "sacs"]],
        [6.0, 8.0, 3.4], align="lcc")
    return d.save(os.path.join(out, "P1-02_Cours_Terrassements_et_fondations.docx"))


def td(out, F_):
    d = d1("TRAVAUX DIRIGÉS", "TD 2 — Terrassements et fondations", "4 exercices progressifs", SHORT, student=True)
    td_consignes(d, ["- Coefficient de foisonnement de la terre : **Cf = 1,25**. Béton dosé à **350 kg de ciment/m³** ; sac de 50 kg."])
    d.ex("Exercice 1 ★ — Décapage et évacuation")
    d.p("Avant d'implanter le fil rouge (10,40 × 8,20 hors œuvre), on décape la terre végétale sur **20 cm** d'épaisseur, "
        "sur l'emprise du bâtiment **augmentée de 2,00 m de chaque côté**.")
    d.numbered(["Calculer la surface décapée (m²).", "Calculer le volume de terre en place (m³).",
                "Calculer le volume foisonné à évacuer.", "Combien de voyages de camion de **8 m³** faut-il ?"])
    d.lines(6)

    d.ex("Exercice 2 ★★ — Fouilles en rigole et semelles filantes")
    d.p("Un magasin mesure **12,60 × 9,40 m** hors œuvre (murs de 20 cm). Un **refend transversal** de 20 cm, au milieu, "
        "est aussi fondé sur semelle filante. Fouilles : **0,60 × 0,80** ; béton de propreté **5 cm** sur toute la largeur "
        "de la fouille ; semelles : **0,50 × 0,25**.")
    d.fig(F_["rigoles"], 12.5, "Figure — Plan des fouilles en rigole")
    d.numbered(["Calculer la longueur à l'axe des murs extérieurs.",
                "Justifier la longueur de fouille sous le refend : **8,60 m**.",
                "Calculer le volume total de fouilles en rigole.",
                "Calculer le volume de béton de propreté.",
                "Calculer la longueur de semelle sous le refend (entre nus des semelles extérieures) puis le volume total "
                "de béton de semelles."])
    d.lines(8)

    d.ex("Exercice 3 ★★ — Semelles isolées")
    d.p("Un hangar repose sur **9 poteaux** de 25 × 25 cm, chacun sur une semelle isolée.")
    d.fig(F_["isolees"], 16, "Figure — Plan des semelles et coupe type (cotes en m)")
    d.numbered(["Calculer le volume des fouilles en puits (1,40 × 1,40 × 1,10).",
                "Calculer le volume de béton de propreté (1,20 × 1,20 × 0,05).",
                "Calculer le volume de béton des semelles (1,00 × 1,00 × 0,30).",
                "Les amorces de poteaux vont du dessus de la semelle jusqu'au TN. Calculer leur hauteur puis leur volume.",
                "Calculer le volume de remblai et le volume foisonné à évacuer.",
                "Combien de sacs de ciment faut-il pour le béton des **semelles** ?"])
    d.lines(8)

    d.ex("Exercice 4 ★★★ — Infrastructure complète du fil rouge")
    d.p("On reprend le fil rouge (cours 2, figure 1 et exemple résolu) : fouille 17,47 m³ ; béton de propreté 1,09 m³ ; "
        "semelle 4,55 m³. Le soubassement en agglos pleins de 20 cm va de –0,50 à +0,20 (hauteur 0,70 m).")
    d.numbered(["Calculer le volume de soubassement **situé sous le TN** (de –0,50 à ±0,00).",
                "En déduire le volume de remblai des fouilles et le volume foisonné à évacuer.",
                "Calculer la surface de maçonnerie de soubassement (m²).",
                "Dallage sur la surface intérieure 10,00 × 7,80 : calculer le hérisson (20 cm), le dallage (10 cm), "
                "la surface de polyane à commander (+10 %).",
                "Treillis soudé : surface + 15 % de recouvrements, panneaux de 2,40 × 6,00 m. Nombre de panneaux ?",
                "Nombre de sacs de ciment pour le béton du dallage (dosage 350 kg/m³)."])
    d.lines(10)
    return d.save(os.path.join(out, "P1-02_TD_Terrassements_et_fondations.docx"))


def corrige(out, F_, R):
    d = d1("CORRIGÉ", "Corrigé TD 2 — Terrassements et fondations", "Corrigé détaillé, étape par étape", SHORT)
    corr_intro(d, "TD 2")
    d.ex("Exercice 1 — Décapage et évacuation")
    d.step("1.", "Dimensions décapées : (10,40 + 2 × 2,00) × (8,20 + 2 × 2,00) = 14,40 × 12,20")
    d.result(f"S = {pf(R['e1_S'])} m²")
    d.step("2.", f"V en place = {pf(R['e1_S'])} × 0,20")
    d.result(f"V = {pf(R['e1_V'])} m³")
    d.step("3.", f"V foisonné = {pf(R['e1_V'])} × 1,25")
    d.result(f"V foisonné = {pf(R['e1_Vf'])} m³")
    d.step("4.", f"{pf(R['e1_Vf'])} ÷ 8 = {pf(R['e1_Vf']/8)} → on arrondit à l'unité supérieure")
    d.result(f"{R['e1_voy']} voyages de camion")

    d.ex("Exercice 2 — Fouilles en rigole et semelles filantes")
    d.step("1.", "Axes : 12,60 – 0,20 = 12,40 m ; 9,40 – 0,20 = 9,20 m")
    d.result(f"P axe = 2 × (12,40 + 9,20) = {pf(R['e2_pax'])} m")
    d.step("2.", "L'axe d'un mur extérieur est à 0,10 m de la face extérieure ; la fouille (0,60) déborde de 0,30 de chaque "
                 "côté de l'axe. Son bord intérieur est donc à 0,10 + 0,30 = 0,40 m de la face extérieure.")
    d.calc(f"L fouille refend = 9,40 – 2 × 0,40 = {pf(R['e2_Lref'])} m ✓")
    d.step("3.", f"L totale = {pf(R['e2_pax'])} + {pf(R['e2_Lref'])} = {pf(R['e2_Lf'])} m")
    d.calc(f"V = {pf(R['e2_Lf'])} × 0,60 × 0,80")
    d.result(f"V fouilles = {pf(R['e2_Vf'])} m³")
    d.step("4.", f"V = {pf(R['e2_Lf'])} × 0,60 × 0,05")
    d.result(f"V béton de propreté = {pf(R['e2_bp'])} m³")
    d.step("5.", "La semelle extérieure (0,50) déborde de 0,25 de l'axe : son nu intérieur est à 0,10 + 0,25 = 0,35 m.")
    d.calc(f"L semelle refend = 9,40 – 2 × 0,35 = {pf(R['e2_Lsref'])} m ; L totale = {pf(R['e2_pax'])} + {pf(R['e2_Lsref'])} "
           f"= {pf(R['e2_Ls'])} m")
    d.calc(f"V = {pf(R['e2_Ls'])} × 0,50 × 0,25")
    d.result(f"V béton de semelles = {pf(R['e2_sem'])} m³")

    d.ex("Exercice 3 — Semelles isolées")
    d.table(["Désignation", "Nb", "a", "b", "h", "Q. partielle (m³)"], [
        ["Fouilles en puits", "9", "1,40", "1,40", "1,10", pf(R["e3_f"])],
        ["Béton de propreté", "9", "1,20", "1,20", "0,05", pf(R["e3_bp"])],
        ["Béton de semelles", "9", "1,00", "1,00", "0,30", pf(R["e3_s"])],
        ["Amorces de poteaux", "9", "0,25", "0,25", pf(R["e3_h_am"]), pf(R["e3_am"])]],
        [5.6, 1.4, 1.8, 1.8, 1.8, 3.4], align="lccccr")
    d.step("4.", f"Hauteur d'amorce = profondeur – propreté – semelle = 1,10 – 0,05 – 0,30 = {pf(R['e3_h_am'])} m")
    d.step("5.", f"V ouvrages enterrés = {pf(R['e3_bp'])} + {pf(R['e3_s'])} + {pf(R['e3_am'])} = {pf(R['e3_ouv'])} m³")
    d.calc(f"Remblai = {pf(R['e3_f'])} – {pf(R['e3_ouv'])} = {pf(R['e3_remb'])} m³")
    d.calc(f"Évacuation = {pf(R['e3_ouv'])} × 1,25 = {pf(R['e3_evac'])} m³")
    d.result(f"Remblai {pf(R['e3_remb'])} m³ — évacuation {pf(R['e3_evac'])} m³ foisonnés")
    d.step("6.", f"Ciment = {pf(R['e3_s'])} × 350 = {pf(R['e3_cim'])} kg ; {pf(R['e3_cim'])} ÷ 50 = {pf(R['e3_cim']/50)}")
    d.result(f"{R['e3_sacs']} sacs de ciment")

    d.ex("Exercice 4 — Infrastructure complète du fil rouge")
    d.step("1.", f"Soubassement sous TN : 36,40 × 0,20 × 0,50 = {pf(R['e4_soubT'])} m³")
    d.step("2.", f"V ouvrages enterrés = {pf(R['c_bp'])} + {pf(R['c_sem'])} + {pf(R['e4_soubT'])} = {pf(R['e4_ouv'])} m³")
    d.calc(f"Remblai = {pf(R['c_fouille'])} – {pf(R['e4_ouv'])} = {pf(R['e4_remb'])} m³")
    d.calc(f"Évacuation = {pf(R['e4_ouv'])} × 1,25 = {pf(R['e4_evac'])} m³")
    d.result(f"Remblai {pf(R['e4_remb'])} m³ ; évacuation {pf(R['e4_evac'])} m³")
    d.step("3.", f"Soubassement = P axe × h = 36,40 × 0,70")
    d.result(f"{pf(R['e4_soub_m2'])} m²")
    d.step("4.", f"S int = 10,00 × 7,80 = {pf(R['e4_S'])} m²")
    d.calc(f"Hérisson = 78,00 × 0,20 = {pf(R['e4_her'])} m³ ; dallage = 78,00 × 0,10 = {pf(R['e4_dal'])} m³")
    d.calc(f"Polyane à commander = 78,00 × 1,10 = {pf(R['e4_poly'])} m²")
    d.step("5.", f"Treillis = 78,00 × 1,15 = {pf(R['e4_ts'])} m² ; {pf(R['e4_ts'])} ÷ 14,40 = {pf(R['e4_ts']/14.40)}")
    d.result(f"{R['e4_nts']} panneaux")
    d.step("6.", f"Ciment = {pf(R['e4_dal'])} × 350 = {pf(R['e4_cim'], 0)} kg ; ÷ 50 = {pf(R['e4_cim']/50)}")
    d.result(f"{R['e4_sacs']} sacs de ciment")
    return d.save(os.path.join(out, "P1-02_Corrige_TD_Terrassements_et_fondations.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_), corrige(out, F_, R)], R
