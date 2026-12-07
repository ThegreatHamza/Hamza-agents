# -*- coding: utf-8 -*-
"""Pack 2 — Cours 2 : installation de chantier et PIC."""
import os, math
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import figs as F
from lib import pf, r2
from common import d2, td_consignes, corr_intro

SHORT = "Chantier C2 — Installation de chantier (PIC)"
GRUE = (6.0, 12.0)


def pic(ax, labels=True, grue=True):
    F.rect(ax, 0, 0, 30, 24, fc="#F7F4EC", ec=F.NAVY, lw=1.6)
    ax.plot([0, 30], [0, 0], color="white", lw=0)
    # route
    F.rect(ax, -2, -6, 34, 4.5, fc="#D5D8DC", ec="none")
    F.text(ax, 15, -3.8, "RUE (accès)", size=9, bold=True, color="#555")
    # portail
    F.rect(ax, 12, -0.3, 6, 0.6, fc="white", ec=F.RED, lw=1.2, z=4)
    F.text(ax, 15, 0.9, "Portail 6 m", size=7.5, color=F.RED)
    # bâtiment
    F.rect(ax, 9, 7, 12, 10, fc=F.GREY, ec=F.NAVY, lw=1.4)
    F.text(ax, 15, 12, "VILLA R+1\n12,00 × 10,00", size=9, bold=True, color="white")
    items = [("1", 0.5, 18.5, 7.0, 5.0, "#E8EEF5"),   # base vie
             ("2", 22.5, 18.0, 7.0, 5.5, "#EEF3EA"),  # stockage agglos
             ("3", 23.0, 9.0, 6.5, 6.0, "#FFF4D6"),   # ferraillage
             ("4", 1.0, 3.0, 5.0, 4.5, "#E8F4FA"),    # bétonnière + granulats
             ("5", 24.0, 1.5, 5.0, 3.5, "#FDE8E8"),   # déchets
             ("6", 1.0, 9.5, 3.5, 3.5, "#F3F3F3")]    # ciment abri
    for (n, x, y, w, h, c) in items:
        F.rect(ax, x, y, w, h, fc=c, ec=F.NAVY, lw=0.9)
        if labels:
            F.text(ax, x + w / 2, y + h / 2, n, size=12, bold=True)
    # circulation
    ax.annotate("", xy=(15, 6.5), xytext=(15, 0.5), arrowprops=dict(arrowstyle="-|>", color=F.GREEN, lw=2))
    ax.plot([7.5, 22.5], [5.2, 5.2], color=F.GREEN, lw=1.2, ls="--")
    if grue:
        ax.add_patch(Circle(GRUE, 0.6, fc=F.NAVY))
        ax.add_patch(Circle(GRUE, 25, fc="none", ec=F.RED, ls="--", lw=1))
        F.text(ax, GRUE[0] + 1.5, GRUE[1] - 1.0, "G", size=11, bold=True, color=F.NAVY)
    ax.set_aspect("equal"); ax.axis("off")


def figures(fd):
    out = {}
    fig, ax = plt.subplots(figsize=(8, 7))
    pic(ax)
    ax.set_xlim(-3, 33); ax.set_ylim(-6.5, 27)
    out["pic"] = F.save(fig, os.path.join(fd, "p2c2_pic.png"))
    fig, ax = plt.subplots(figsize=(6.5, 6))
    pic(ax, labels=False, grue=False)
    F.text(ax, 15, 26.5, "Parcelle 30 × 24 m — à compléter", size=9, bold=True)
    for k in range(0, 31, 5):
        ax.plot([k, k], [0, 24], color="#ddd", lw=0.4, zorder=0)
    ax.set_xlim(-3, 33); ax.set_ylim(-7, 28)
    out["vierge"] = F.save(fig, os.path.join(fd, "p2c2_pic_vierge.png"))
    return out


def compute():
    R = {}
    n = 24
    R["wc"] = math.ceil(n / 20); R["lav"] = math.ceil(n / 10); R["dou"] = math.ceil(n / 10)
    R["vest"] = r2(n * 1.0); R["refe"] = r2(n * 1.5)
    R["b_vest"] = math.ceil(R["vest"] / 14.40); R["b_refe"] = math.ceil(R["refe"] / 14.40)
    R["eau"] = n * 5; R["eau5"] = R["eau"] * 5
    # clôture
    R["P"] = r2(2 * (30 + 24)); R["Lc"] = r2(R["P"] - 6)
    R["pan"] = math.ceil(R["Lc"] / 3.50); R["plots"] = R["pan"] + 1
    # stockage agglos cours
    R["pal20"] = math.ceil(1333 / 60); R["pal15"] = math.ceil(500 / 80)
    R["S_pal"] = r2((R["pal20"] + R["pal15"]) * 1.20)
    R["S_stock"] = r2(R["S_pal"] * 1.30)
    # grue
    gx, gy = GRUE
    pts = {"Angle le plus éloigné de la villa (21 ; 17)": (21, 17), "Zone de stockage 2, coin (29,5 ; 23,5)": (29.5, 23.5),
           "Aire de ferraillage 3, centre (26,25 ; 12)": (26.25, 12), "Bétonnière 4, centre (3,5 ; 5,25)": (3.5, 5.25)}
    R["grue"] = {k: r2(math.hypot(x - gx, y - gy)) for k, (x, y) in pts.items()}
    R["benne"] = r2(0.5 * 2.4 + 0.15)
    return R


LEG = ("**Légende** — 1 base vie (bureau, vestiaires, réfectoire, sanitaires) ; 2 stockage agglos ; 3 aire de ferraillage ; "
       "4 bétonnière + granulats ; 5 bennes de tri des déchets ; 6 abri à ciment ; G grue, flèche 25 m (cercle rouge, "
       "coupé par le cadre) ; flèche verte : accès camions ; tirets verts : piste de circulation. Origine des coordonnées : "
       "coin bas gauche de la parcelle.")


def cours(out, F_, R):
    d = d2("COURS", "Installation de chantier et PIC", "Cours 2/5 — Organiser l'espace du chantier", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- lister les **éléments** d'une installation de chantier ;",
                   "- lire et dessiner un **plan d'installation de chantier (PIC)** ;",
                   "- **dimensionner** la base vie, les stockages et la clôture ;",
                   "- vérifier qu'un engin de levage **atteint** les zones utiles (rayon d'action, charge)."])
    d.box("prereq", ["- Lire un plan de masse (parcelle, voirie, bâtiment).", "- Théorème de Pythagore ; arrondis à l'unité supérieure."])
    d.box("info", ["Avant le premier coup de pelle, le conducteur de travaux dessine le **PIC** : où entrent les camions, où "
                   "stocker les agglos, où mettre la bétonnière, où les ouvriers se changent et boivent. Un bon PIC fait gagner "
                   "du temps chaque jour et **évite des accidents**."])

    d.h1("Les éléments d'une installation de chantier")
    d.table(["Famille", "Éléments", "Points d'attention"], [
        ["**Limites et accès**", "clôture, portail, panneau de chantier, signalisation", "un seul accès contrôlé ; visibilité sur la rue"],
        ["**Base vie**", "bureau, vestiaires, réfectoire, sanitaires, point d'eau, premiers secours",
         "à l'ombre, loin des zones de levage et de la poussière"],
        ["**Stockages**", "agglos, sable, gravier, ciment (à l'abri), aciers (sur cales), coffrages",
         "près du poste d'utilisation, accessibles aux camions"],
        ["**Ateliers**", "aire de ferraillage, aire de fabrication du béton (bétonnière), menuiserie de coffrage",
         "sous le rayon de la grue si possible"],
        ["**Levage**", "grue, potence, monte-charge", "rayon d'action, charges, survol interdit de la rue et de la base vie"],
        ["**Réseaux provisoires**", "eau, électricité (coffret de chantier), évacuation des eaux usées", "câbles protégés"],
        ["**Circulations**", "piste camions, cheminements piétons séparés", "sens unique ou aire de retournement"],
        ["**Déchets**", "bennes de tri (gravats, bois, ferraille, emballages)", "près de l'accès pour l'enlèvement"]],
        [3.4, 7.2, 6.8], size=9)
    d.box("warn", ["**Climat chaud** : prévoir de l'**ombre** (auvent, bâche), de l'**eau fraîche potable** en quantité suffisante, "
                   "des pauses, et adapter les horaires (travaux pénibles tôt le matin). Le coup de chaleur est un accident grave."])

    d.h1("Le plan d'installation de chantier (PIC)")
    d.fig(F_["pic"], 12, "Figure 1 — Exemple de PIC pour une villa R+1 (parcelle 30 × 24 m)")
    d.p(LEG, size=9)
    d.box("method", ["1. Reporter la parcelle, la rue, le bâtiment (plan de masse) à l'échelle.",
                     "2. Placer l'**accès** et la **piste** camions (largeur ≥ 3,50 m, retournement ou sortie).",
                     "3. Placer l'**engin de levage** et tracer son rayon : il doit couvrir le bâtiment et les stockages lourds.",
                     "4. Placer les **stockages** et **ateliers** sous le rayon, près de la piste.",
                     "5. Placer la **base vie** à l'écart des charges levées, près de l'entrée.",
                     "6. Ajouter réseaux, déchets, extincteurs, affichage, point de rassemblement. Faire une **légende**."],
          title="✎ MÉTHODE — Dessiner un PIC")

    d.h1("Dimensionner la base vie et les stockages", page_break=True)
    d.p("Les besoins dépendent de l'**effectif maximal** présent en même temps (voir l'histogramme du cours 4). "
        "Les ratios ci-dessous sont **indicatifs** ; la réglementation du travail de chaque pays fixe les minimums.")
    d.table(["Équipement", "Ratio indicatif utilisé dans ce pack"], [
        ["WC", "1 pour 20 personnes (arrondi supérieur)"], ["Lavabos / robinets", "1 pour 10 personnes"],
        ["Douches (travaux salissants)", "1 pour 10 personnes"], ["Vestiaire", "1,0 m² par personne"],
        ["Réfectoire (repas à l'abri)", "1,5 m² par personne"],
        ["Eau potable fraîche", "au moins 3 L par personne et par jour ; **5 L en climat chaud** (valeur de ce pack)"],
        ["Bungalow de chantier type", "6,00 × 2,40 m = 14,40 m²"]], [6.4, 11.0], align="ll")
    d.h2("Exemple : stockage des agglos du fil rouge (pack Métré)")
    d.calc(f"Agglos 20 : 1 333 U, palettes de 60 → 1 333 ÷ 60 = 22,2 → {R['pal20']} palettes")
    d.calc(f"Agglos 15 : 500 U, palettes de 80 → 500 ÷ 80 = 6,25 → {R['pal15']} palettes")
    d.calc(f"Surface au sol (palette 1,20 m², 1 seul niveau) = {R['pal20'] + R['pal15']} × 1,20 = {pf(R['S_pal'])} m²")
    d.result(f"Avec 30 % pour circuler : {pf(R['S_pal'])} × 1,30 = {pf(R['S_stock'])} m²")
    d.h2("La clôture")
    d.formula("Longueur de clôture = périmètre de la parcelle – largeur du portail")
    d.p("Clôture en panneaux de 3,50 m : nombre de panneaux = longueur ÷ 3,50 (arrondi au supérieur). "
        "Sur une ligne ouverte (d'un côté du portail à l'autre), il faut **un plot de plus** que de panneaux.")

    d.h1("Les engins de levage")
    d.bullets(["**Rayon d'action** : un point est atteint si sa distance au pied de la grue est **≤ longueur de flèche**. "
               "Distance = √(Δx² + Δy²) (Pythagore).",
               "**Courbe de charge** : plus la charge est loin, plus elle doit être légère. Lire la plaque de la grue : "
               "ex. 1,2 t en bout de flèche (25 m), 2,0 t à 15 m.",
               "Charge levée = matériau + accessoire (benne, palonnier, élingues). Béton frais : ≈ 2,4 t/m³.",
               "**Interdit** : survoler la voie publique, la base vie ou un autre chantier avec une charge."])
    d.box("retenir", ["Un PIC se vérifie **à chaque phase** : terrassement, gros œuvre, second œuvre. Les stockages et la piste "
                      "changent ; le PIC doit être mis à jour et affiché dans la base vie."])

    d.h1("Fiche de synthèse — Cours 2", number=False, page_break=True)
    d.box("retenir", ["- Installation = **accès + base vie + stockages + ateliers + levage + réseaux + circulations + déchets**.",
                      "- PIC : parcelle, rue, bâtiment, accès, piste, grue et rayon, stockages, ateliers, base vie, réseaux, légende.",
                      "- Grue : point atteint si **√(Δx² + Δy²) ≤ flèche** ; vérifier la **charge** au rayon considéré.",
                      "- Base vie dimensionnée sur l'**effectif maximal** : WC 1/20, lavabos 1/10, vestiaire 1 m²/pers, réfectoire 1,5 m²/pers "
                      "(ratios indicatifs).",
                      "- Eau fraîche : **≥ 5 L/personne/jour** en climat chaud (valeur du pack) ; ombre et pauses.",
                      "- Clôture = périmètre – portail ; panneaux arrondis au supérieur ; ligne ouverte : plots = panneaux + 1.",
                      "- Stockage : nombre de palettes × surface + ≈ 30 % de circulation.",
                      "- Le PIC évolue : une version par phase de chantier."], title="★ L'ESSENTIEL")
    return d.save(os.path.join(out, "P2-02_Cours_Installation_de_chantier_PIC.docx"))


def td(out, F_, R):
    d = d2("TRAVAUX DIRIGÉS", "TD 2 — Installation de chantier et PIC", "4 exercices progressifs", SHORT, student=True)
    td_consignes(d)
    d.ex("Exercice 1 ★ — Lire un PIC")
    d.fig(F_["pic"], 11, "Figure — PIC de la villa R+1")
    d.p(LEG, size=9)
    d.numbered(["Citer les 6 zones numérotées et dire pourquoi l'abri à ciment (6) est couvert.",
                "Pourquoi la base vie (1) est-elle placée près du portail et loin de l'aire de ferraillage ?",
                "Citer **trois éléments obligatoires ou utiles** qui manquent sur ce PIC.",
                "Les camions toupies doivent-ils faire marche arrière dans la rue ? Proposer une amélioration."])
    d.lines(6)
    d.ex("Exercice 2 ★★ — Dimensionner la base vie")
    d.p("L'histogramme des effectifs montre un **maximum de 24 personnes** présentes en même temps. Utiliser les ratios du cours.")
    d.numbered(["Nombre de WC, de lavabos et de douches.", "Surfaces du vestiaire et du réfectoire, puis nombre de bungalows de 14,40 m² "
                "pour chacun.", "Quantité d'eau potable fraîche par jour ; quelle réserve pour 5 jours ?"])
    d.lines(6)
    d.ex("Exercice 3 ★★ — La clôture")
    d.p("La parcelle mesure **30 × 24 m**. Le portail fait **6 m**. Clôture en panneaux de **3,50 m** posés sur plots béton.")
    d.numbered(["Longueur de clôture.", "Nombre de panneaux.", "Nombre de plots (la clôture part d'un côté du portail et revient "
                "de l'autre côté : c'est une ligne ouverte)."])
    d.lines(4)
    d.ex("Exercice 4 ★★★ — La grue est-elle bien placée ?")
    d.p(f"La grue G est au point ({pf(GRUE[0], 1)} ; {pf(GRUE[1], 1)}) (origine : coin bas gauche de la parcelle, cotes en m). "
        "Flèche : **25 m**. Plaque de charge : **1,2 t à 25 m**, **2,0 t à 15 m**.")
    d.numbered(["Calculer la distance de G à chacun des points suivants et dire s'ils sont atteints : angle de la villa (21 ; 17), "
                "coin de la zone 2 (29,5 ; 23,5), centre de l'aire de ferraillage (26,25 ; 12), centre de la bétonnière (3,5 ; 5,25).",
                "Une benne à béton de 500 L pèse 150 kg à vide. Calculer la charge levée quand elle est pleine (béton 2,4 t/m³).",
                "Peut-on lever cette benne pleine en bout de flèche (25 m) ? à 15 m ?",
                "Proposer une correction du PIC pour la zone 2."])
    d.lines(7)
    d.p("**Bonus** : sur le plan vierge ci-dessous, dessiner votre propre PIC pour la phase **gros œuvre**.")
    d.fig(F_["vierge"], 10.5, "Plan de masse vierge (quadrillage 5 m)")
    return d.save(os.path.join(out, "P2-02_TD_Installation_de_chantier_PIC.docx"))


def corrige(out, F_, R):
    d = d2("CORRIGÉ", "Corrigé TD 2 — Installation de chantier et PIC", "Corrigé détaillé", SHORT)
    corr_intro(d, "TD 2")
    d.ex("Exercice 1 — Lire un PIC")
    d.step("1.", "1 base vie ; 2 stockage agglos ; 3 aire de ferraillage ; 4 bétonnière et granulats ; 5 bennes de tri ; 6 abri à "
                 "ciment. Le ciment craint l'humidité (il durcit dans le sac) : il est stocké **à l'abri, sur palettes**.")
    d.step("2.", "Près du portail : les ouvriers et visiteurs y arrivent **sans traverser le chantier**. Loin du ferraillage et de la "
                 "grue : pas de charges levées au-dessus, moins de bruit et de poussière.")
    d.step("3.", "Exemples : panneau de chantier / affichage réglementaire ; extincteurs ; trousse et point de premiers secours ; "
                 "point de rassemblement ; coffret électrique et point d'eau ; zone d'ombre ; cheminement piétons séparé.")
    d.step("4.", "Oui, la piste est une impasse : marche arrière dangereuse. Amélioration : **aire de retournement** devant la villa "
                 "ou **deuxième accès** pour un sens unique.")
    d.ex("Exercice 2 — Base vie (24 personnes)")
    d.calc(f"WC : 24 ÷ 20 = 1,2 → **{R['wc']}** ; lavabos : 24 ÷ 10 = 2,4 → **{R['lav']}** ; douches : **{R['dou']}**")
    d.calc(f"Vestiaire : 24 × 1,0 = {pf(R['vest'])} m² → {pf(R['vest'])} ÷ 14,40 = {pf(R['vest']/14.40)} → **{R['b_vest']} bungalows**")
    d.calc(f"Réfectoire : 24 × 1,5 = {pf(R['refe'])} m² → {pf(R['refe'])} ÷ 14,40 = {pf(R['refe']/14.40)} → **{R['b_refe']} bungalows**")
    d.result(f"Eau : 24 × 5 = {R['eau']} L/jour ; réserve 5 jours = {R['eau5']} L (ex. une citerne de 1 000 L)")
    d.ex("Exercice 3 — Clôture")
    d.step("1.", f"Périmètre = 2 × (30 + 24) = {pf(R['P'])} m ; clôture = {pf(R['P'])} – 6 = {pf(R['Lc'])} m")
    d.step("2.", f"{pf(R['Lc'])} ÷ 3,50 = {pf(R['Lc']/3.5)} → **{R['pan']} panneaux**")
    d.step("3.", f"Ligne ouverte : plots = panneaux + 1 = **{R['plots']} plots**")
    d.ex("Exercice 4 — La grue")
    rows = []
    for k, v in R["grue"].items():
        rows.append([k, f"{pf(v)} m", "oui" if v <= 25 else "**NON**"])
    d.table(["Point", "Distance à G", "Atteint (≤ 25 m) ?"], rows, [9.4, 3.8, 4.2], align="lcc")
    d.p("Exemple de calcul : coin zone 2 → Δx = 29,5 – 6 = 23,5 ; Δy = 23,5 – 12 = 11,5 → √(23,5² + 11,5²) = √(552,25 + 132,25) "
        "= √684,5 = 26,16 m > 25 m.", size=10)
    d.step("2.", f"Béton : 0,5 m³ × 2,4 t/m³ = 1,20 t ; + benne 0,15 t = **{pf(R['benne'])} t**")
    d.step("3.", f"À 25 m : {pf(R['benne'])} t > 1,2 t → **interdit**. À 15 m : {pf(R['benne'])} t ≤ 2,0 t → **possible**. "
                 "Il faut placer la bétonnière (ou la zone de remplissage de la benne) assez près de la grue.")
    d.step("4.", "Rapprocher la zone 2 de la grue (ex. la décaler de 2 m vers la gauche et vers le bas), ou réduire sa profondeur, "
                 "pour que tout le stockage soit à moins de 25 m — et que les palettes lourdes soient dans la zone de charge autorisée.")
    return d.save(os.path.join(out, "P2-02_Corrige_TD_Installation_de_chantier_PIC.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_, R), corrige(out, F_, R)], R
