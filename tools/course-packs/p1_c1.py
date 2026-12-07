# -*- coding: utf-8 -*-
"""Pack 1 — Cours 1 : principes et conventions du métré."""
import os
import figs as F
from lib import pf, r2, fr
from common import d1, td_consignes, corr_intro

SHORT = "Métré C1 — Principes et conventions"


def figures(fd):
    out = {}
    # plan Pext / Pint / Pax
    fig, ax = F.new(7.5, 5.2)
    F.rect(ax, 0, 0, 10.4, 8.2, fc=F.GREY)
    F.rect(ax, 0.2, 0.2, 10.0, 7.8, fc="white")
    ax.plot([0.1, 10.3, 10.3, 0.1, 0.1], [0.1, 0.1, 8.1, 8.1, 0.1], color=F.RED, lw=1.1, ls="--", zorder=5)
    F.text(ax, 5.2, 4.6, "Pièce intérieure", size=9)
    F.text(ax, 5.2, 3.9, "— — axe des murs (rouge)", size=8.5, color=F.RED)
    F.dim(ax, 0, 8.2, 10.4, 8.2, "L ext = 10,40", off=0.7)
    F.dim(ax, 0.2, 0.2, 10.2, 0.2, "L int = 10,00", off=0.9)
    F.dim(ax, 10.4, 0, 10.4, 8.2, "l ext = 8,20", off=-0.7)
    F.dim(ax, 0.2, 0.2, 0.2, 8.0, "l int = 7,80", off=-0.9)
    F.text(ax, 1.6, 7.55, "e = 0,20", size=8.5, bg="white")
    ax.set_xlim(-1.8, 12.2); ax.set_ylim(-1.6, 9.6)
    out["axes"] = F.save(fig, os.path.join(fd, "p1c1_axes.png"))

    # Ex2 dalle en L
    fig, ax = F.new(6, 4.6)
    F.poly(ax, [(0, 0), (7.5, 0), (7.5, 3.5), (4.5, 3.5), (4.5, 6.0), (0, 6.0)], fc=F.LIGHT)
    F.dim(ax, 0, 0, 7.5, 0, "7,50", off=-0.6)
    F.dim(ax, 0, 0, 0, 6.0, "6,00", off=0.6)
    F.dim(ax, 4.5, 6.0, 0, 6.0, "4,50", off=-0.6)
    F.dim(ax, 7.5, 0, 7.5, 3.5, "3,50", off=-0.6)
    F.dim(ax, 7.5, 3.5, 4.5, 3.5, "3,00", off=-0.5)
    F.dim(ax, 4.5, 3.5, 4.5, 6.0, "2,50", off=-0.5)
    F.text(ax, 2.6, 2.6, "Terrasse\népaisseur 12 cm", size=9)
    ax.set_xlim(-1.4, 8.8); ax.set_ylim(-1.4, 7.2)
    out["dalleL"] = F.save(fig, os.path.join(fd, "p1c1_dalleL.png"))

    # Ex4 elevation façade
    fig, ax = F.new(8, 3.6)
    ops = [(1.0, 0.0, 0.9, 2.1, "P1"), (3.2, 0.9, 1.2, 1.2, "F1"), (6.4, 0.9, 1.2, 1.2, "F1"),
           (8.9, 1.5, 0.6, 0.6, "F2")]
    F.elevation(ax, 10.4, 3.0, ops)
    F.dim(ax, 0, 3.0, 10.4, 3.0, "10,40 (longueur à l'axe)", off=0.55)
    F.dim(ax, 10.4, 0, 10.4, 3.0, "3,00", off=-0.55)
    F.text(ax, 5.2, -0.7, "P1 : 0,90 × 2,10   —   F1 : 1,20 × 1,20 (×2)   —   F2 : 0,60 × 0,60", size=8.5)
    out["facade"] = F.save(fig, os.path.join(fd, "p1c1_facade.png"))

    # Ex5 plan avec refends
    fig, ax = F.new(7.5, 5.6)
    rooms = [(0.2, 0.2, 3.85, 7.8, "Séjour"), (4.2, 0.2, 6.0, 3.6, "Chambre 1"),
             (4.2, 3.95, 6.0, 4.05, "Chambre 2")]
    ops = [(4.05, 1.0, 0.15, 0.8, "P"), (4.05, 5.4, 0.15, 0.8, "P")]
    F.plan(ax, (0, 0, 10.4, 8.2), 0.2, rooms, ops)
    F.dim(ax, 0, 8.2, 10.4, 8.2, "10,40", off=0.7)
    F.dim(ax, 10.4, 0, 10.4, 8.2, "8,20", off=-0.7)
    F.dim(ax, 0.2, 0.2, 4.05, 0.2, "3,85", off=-0.9)
    F.dim(ax, 4.2, 0.2, 10.2, 0.2, "6,00", off=-0.9)
    F.dim(ax, 10.2, 0.2, 10.2, 3.8, "3,60", off=1.0)
    F.dim(ax, 10.2, 3.95, 10.2, 8.0, "4,05", off=1.0)
    F.text(ax, 5.2, -1.45, "Murs extérieurs : 20 cm — Refends : 15 cm — Hauteur des refends : 2,80 m", size=8.5)
    ax.set_xlim(-1.8, 12.4); ax.set_ylim(-1.9, 9.6)
    out["plan"] = F.save(fig, os.path.join(fd, "p1c1_plan.png"))
    return out


def compute():
    R = {}
    # exemple cours
    R["c_pext"] = 2 * (10.40 + 8.20)
    R["c_pint"] = 2 * (10.00 + 7.80)
    R["c_pax"] = R["c_pext"] - 4 * 0.20
    # Ex2
    R["e2_A_glob"] = r2(7.50 * 6.00 - 3.00 * 2.50)
    R["e2_A1"] = r2(7.50 * 3.50); R["e2_A2"] = r2(4.50 * 2.50)
    R["e2_V"] = r2(R["e2_A_glob"] * 0.12)
    # Ex3
    L, l, e = 12.60, 9.40, 0.20
    R["e3_pext"] = r2(2 * (L + l)); R["e3_pint"] = r2(2 * (L - 2 * e + l - 2 * e))
    R["e3_pax"] = r2(2 * (L - e + l - e))
    R["e3_shob"] = r2(L * l); R["e3_sint"] = r2((L - 2 * e) * (l - 2 * e))
    # Ex4
    R["e4_brut"] = r2(10.40 * 3.00)
    R["e4_p1"] = r2(0.90 * 2.10); R["e4_f1"] = r2(2 * 1.20 * 1.20); R["e4_f2"] = r2(0.60 * 0.60)
    R["e4_ded"] = r2(R["e4_p1"] + R["e4_f1"] + R["e4_f2"])
    R["e4_net"] = r2(R["e4_brut"] - R["e4_ded"])
    # Ex5
    R["e5_pax"] = r2(2 * (10.20 + 8.00))
    R["e5_ref"] = r2(7.80 + 6.00)
    R["e5_ref_brut"] = r2(R["e5_ref"] * 2.80)
    R["e5_portes"] = r2(2 * 0.80 * 2.10)
    R["e5_ref_net"] = r2(R["e5_ref_brut"] - R["e5_portes"])
    R["e5_s1"] = r2(3.85 * 7.80); R["e5_s2"] = r2(6.00 * 3.60); R["e5_s3"] = r2(6.00 * 4.05)
    R["e5_stot"] = r2(R["e5_s1"] + R["e5_s2"] + R["e5_s3"])
    R["e5_check"] = r2(10.00 * 7.80 - 7.80 * 0.15 - 6.00 * 0.15)
    return R


UNITS = [("Installation de chantier", "ens (forfait)"), ("Décapage de terre végétale", "m²"),
         ("Fouilles (pleine masse, rigoles, puits)", "m³"), ("Béton (propreté, semelles, poteaux, dalles)", "m³"),
         ("Coffrage", "m²"), ("Aciers pour béton armé", "kg"), ("Maçonnerie d'agglos", "m²"),
         ("Enduits, carrelage, faïence, peinture", "m²"), ("Plinthes, appuis de fenêtre, chaînages (option)", "ml"),
         ("Portes, fenêtres, appareils sanitaires", "U")]


def cours(fd, out, F_):
    d = d1("COURS", "Principes et conventions du métré", "Cours 1/5 — Lire un plan, mesurer, présenter une feuille de métré",
           SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- expliquer la différence entre **métré, avant-métré, DQE et BPU** ;",
                   "- choisir la **bonne unité** pour chaque ouvrage élémentaire ;",
                   "- présenter des calculs sur une **feuille de métré** (nombre, longueur, largeur, hauteur) ;",
                   "- appliquer les **règles d'arrondi** et de **déduction** des vides ;",
                   "- calculer le **périmètre à l'axe** d'un bâtiment et la longueur des refends."])
    d.box("prereq", ["- Lire un plan coté (vue en plan, coupe, façade).",
                     "- Calculer l'aire d'un rectangle, d'un triangle, d'un cercle ; le volume d'un pavé.",
                     "- Convertir des cm en m (15 cm = 0,15 m)."])
    d.box("info", ["Une entreprise de Dakar, Abidjan ou Djibouti répond à un appel d'offres pour une petite villa. "
                   "Avant de donner un prix, le **métreur** doit calculer les **quantités** de chaque ouvrage : "
                   "m³ de fouilles, m³ de béton, m² de maçonnerie, kg d'acier… Une erreur de quantité, "
                   "c'est une erreur de prix : l'entreprise perd de l'argent ou perd le marché."])

    d.h1("Vocabulaire du métré")
    d.table(["Terme", "Définition simple"], [
        ["**Métré**", "Calcul des quantités d'ouvrage à partir de mesures (sur plan ou sur le chantier)."],
        ["**Avant-métré**", "Métré fait **sur les plans, avant les travaux**, pour établir le prix (étude de prix)."],
        ["**Métré d'attachement**", "Métré fait **sur le chantier**, après exécution, pour payer les travaux réellement faits."],
        ["**Ouvrage élémentaire**", "Partie d'ouvrage que l'on peut mesurer et payer seule : ex. « béton de semelle filante »."],
        ["**Lot / corps d'état**", "Groupe de travaux d'un même métier : terrassement, gros œuvre, carrelage, peinture…"],
        ["**BPU**", "Bordereau des Prix Unitaires : liste des ouvrages avec leur prix pour **une** unité."],
        ["**DQE**", "Devis Quantitatif et Estimatif : quantité × prix unitaire = montant de chaque ouvrage, puis total."],
        ["**CCTP**", "Cahier des Clauses Techniques Particulières : décrit les matériaux et la façon de faire."],
    ], [4.2, 13.2])

    d.h1("Les unités de mesure")
    d.p("Chaque ouvrage a **une seule unité**, fixée par le BPU. On choisit l'unité qui représente le mieux "
        "la façon dont l'ouvrage est exécuté et payé.")
    d.table(["Ouvrage élémentaire", "Unité"], [[a, b] for a, b in UNITS], [12.4, 5.0], align="lc")
    d.box("warn", ["Ne jamais mélanger les unités : un mur se paie au **m²**, pas au m³. "
                   "Le béton des poteaux se paie au **m³**, le coffrage des poteaux au **m²**, l'acier au **kg**."])

    d.h1("La feuille de métré")
    d.p("Les calculs sont présentés dans un tableau normalisé. Chaque ligne est un calcul partiel ; on additionne "
        "les lignes d'un même ouvrage pour obtenir la quantité totale.")
    d.table(["N°", "Désignation", "Nb", "Long.", "Larg.", "Haut./Ép.", "Q. partielle", "Q. totale", "U"], [
        ["2.1", "Maçonnerie agglos 20 – façade Sud", "1", "10,40", "", "3,00", "31,20", "", ""],
        ["", "à déduire : porte P1", "–1", "0,90", "", "2,10", "–1,89", "", ""],
        ["", "à déduire : fenêtres F1", "–2", "1,20", "", "1,20", "–2,88", "", ""],
        ["", "**Total article 2.1**", "", "", "", "", "", "**26,43**", "**m²**"],
    ], [1.0, 5.6, 1.0, 1.4, 1.4, 1.7, 1.9, 1.8, 1.2], size=9, align="clcccccrc")
    d.box("method", ["- **Nb** : nombre d'éléments identiques (3 poteaux pareils → Nb = 3 ; une déduction → Nb négatif).",
                     "- Ordre des dimensions : **longueur × largeur × hauteur (ou épaisseur)**.",
                     "- On écrit toujours les dimensions **en mètres**, avec 2 décimales : 0,20 et non 20.",
                     "- Les colonnes vides valent 1 : un mur (m²) n'a que longueur × hauteur.",
                     "- On termine chaque article par son **total** et son **unité**."])

    d.h2("Règles d'arrondi")
    d.bullets(["Dimensions et quantités : **2 chiffres après la virgule** (au centimètre / au centième).",
               "Arrondi au plus proche : 2,344 → 2,34 ; 2,345 → 2,35 ; 12,3449 → 12,34.",
               "On arrondit chaque **quantité partielle**, puis on fait la somme. Le total n'est pas ré-arrondi différemment.",
               "Aciers : en kg avec 2 décimales ; nombre d'objets (agglos, sacs, pots) : **arrondi à l'unité supérieure**."])

    d.h2("Ordre de travail")
    d.bullets(["On suit **l'ordre d'exécution** du chantier : terrassements → fondations → béton armé → "
               "maçonnerie → enduits → revêtements → peinture.",
               "Dans un plan, on tourne toujours **dans le même sens** (sens horaire, en partant du coin en haut à gauche) "
               "pour ne rien oublier et ne rien compter deux fois.",
               "On mesure d'abord les **murs extérieurs**, puis les **murs intérieurs (refends, cloisons)**.",
               "On compte d'abord le « plein » (surface brute), puis on **déduit les vides** (portes, fenêtres)."])

    d.h1("Déduction des vides : conventions usuelles")
    d.table(["Ouvrage", "Convention usuelle (à confirmer dans le CCTP / le mode de métré du marché)"], [
        ["Maçonnerie", "On déduit **toutes** les baies (portes, fenêtres) quelle que soit leur taille."],
        ["Enduits, peinture", "On déduit les vides de **plus de 1 m²** ; les petits vides ne sont pas déduits, "
                              "mais on ne compte pas non plus leurs tableaux."],
        ["Carrelage de sol", "On mesure la surface intérieure des pièces ; on ne déduit pas les petits vides (< 0,25 m²)."],
        ["Béton armé", "On ne compte **qu'une seule fois** les volumes communs (intersections poteau / poutre / dalle)."],
    ], [3.6, 13.8])
    d.box("warn", ["Les conventions changent d'un pays et d'un marché à l'autre. Lire **toujours** le CCTP et le "
                   "mode de métré avant de commencer : c'est lui qui fait foi."])

    d.h1("Longueurs à l'axe : la méthode des périmètres")
    d.p("Pour les **fondations filantes** et la **maçonnerie** des murs extérieurs, on mesure les longueurs **à l'axe** "
        "des murs (ligne au milieu de l'épaisseur). Ainsi, chaque angle est compté une seule fois.")
    d.fig(F_["axes"], 12.5, "Figure 1 — Périmètre extérieur, intérieur et périmètre à l'axe (rouge)")
    d.box("method", ["Pour un bâtiment rectangulaire fermé, de murs d'épaisseur e :",
                     "= P ext = 2 × (L ext + l ext)        P int = 2 × (L int + l int)",
                     "= P axe = P ext – 4 × e = P int + 4 × e",
                     f"**Exemple** : P ext = 2 × (10,40 + 8,20) = {pf(37.2)} m ; P axe = 37,20 – 4 × 0,20 = **{pf(36.4)} m**.",
                     f"Vérification : P int = 2 × (10,00 + 7,80) = {pf(35.6)} m ; 35,60 + 4 × 0,20 = **36,40 m** ✓"],
          title="✎ MÉTHODE — Périmètre à l'axe")
    d.h2("Les murs intérieurs (refends)")
    d.p("Un refend se mesure **entre les faces intérieures** des murs qu'il rejoint (« entre nus »). "
        "Ainsi, la partie du refend qui entre dans le mur extérieur n'est pas comptée deux fois.")
    d.box("retenir", ["- Murs extérieurs : longueur **à l'axe** (P axe).",
                      "- Refends et cloisons : longueur **entre faces** (entre nus) des murs qu'ils touchent.",
                      "- Surfaces de pièces (carrelage, peinture) : **dimensions intérieures**."])

    d.h1("Formulaire géométrique")
    d.table(["Figure", "Aire (m²)", "Solide", "Volume (m³)"], [
        ["Rectangle L × l", "A = L × l", "Pavé (semelle, dalle)", "V = L × l × h"],
        ["Triangle base b, hauteur h", "A = b × h / 2", "Prisme (pignon, talus)", "V = A base × longueur"],
        ["Trapèze B, b, h", "A = (B + b) × h / 2", "Cylindre (pieu, citerne)", "V = π × r² × h"],
        ["Cercle de rayon r", "A = π × r²", "Pyramide / cône", "V = A base × h / 3"],
    ], [4.2, 3.8, 4.4, 5.0], align="lclc")
    d.p("Pour une forme compliquée, on la **décompose** en rectangles et triangles, ou on calcule le rectangle "
        "englobant et on **retire** les parties vides. Faire les deux méthodes permet de se vérifier.")

    d.h1("Coefficients : pertes et foisonnement")
    d.bullets(["**Pertes** : les matériaux se cassent ou se gaspillent. On ajoute un pourcentage à la quantité "
               "théorique pour commander : agglos + 5 %, carrelage + 5 à 10 %, peinture + 5 %.",
               "**Foisonnement** : la terre extraite augmente de volume (elle « gonfle »). Le volume à transporter "
               "est plus grand que le volume du trou (voir cours 2).",
               "Ces coefficients servent à **commander** et à **prix**. Dans le DQE, on met en général la quantité "
               "théorique ; les pertes sont incluses dans le prix unitaire."])

    d.h1("Vocabulaire à retenir", number=False)
    d.table(["Mot", "Sens"], [["Nu (d'un mur)", "Face finie d'un mur ; « entre nus » = entre faces."],
                              ["Baie", "Ouverture dans un mur (porte, fenêtre)."],
                              ["Tableau", "Face latérale d'une baie, dans l'épaisseur du mur."],
                              ["Refend", "Mur intérieur porteur qui divise le bâtiment."],
                              ["Hors œuvre", "Mesuré à l'extérieur des murs."]], [4.0, 13.4])

    # fiche de synthèse
    d.h1("Fiche de synthèse — Cours 1", number=False, page_break=True)
    d.box("retenir", ["- **Avant-métré** = quantités sur plan, avant travaux → sert au **DQE** (quantité × PU).",
                      "- **Une unité par ouvrage** : m³ (terre, béton), m² (murs, enduits, sols, coffrage), kg (acier), "
                      "ml (plinthes), U (menuiseries), ens (forfait).",
                      "- Feuille de métré : **Nb × L × l × h** → quantité partielle → total de l'article + unité.",
                      "- Dimensions en mètres, **2 décimales** ; arrondi au plus proche (2,345 → 2,35).",
                      "- Nombre d'objets (agglos, sacs, pots) : **arrondi à l'unité supérieure**.",
                      "- Ordre : comme sur le chantier, et toujours **le même sens de rotation** sur le plan.",
                      "- **Plein puis vides** : surface brute – déductions = surface nette.",
                      "- Maçonnerie : on déduit toutes les baies ; enduits/peinture : vides > 1 m² (convention usuelle).",
                      "- **P axe = P ext – 4e = P int + 4e** (bâtiment rectangulaire).",
                      "- Refends : longueur **entre nus** des murs qu'ils rejoignent."],
          title="★ L'ESSENTIEL EN 10 POINTS")
    d.table(["Je vérifie toujours…", "Pourquoi"], [
        ["que mes dimensions sont en mètres", "15 au lieu de 0,15 = erreur × 100"],
        ["que l'unité finale est la bonne", "m² au lieu de m³ = prix faux"],
        ["que je n'ai rien compté deux fois", "angles, intersections, poteaux dans les murs"],
        ["que j'ai bien déduit les vides", "surface nette = brute – vides"],
        ["par une 2ᵉ méthode quand c'est possible", "P axe par l'extérieur ET par l'intérieur"],
    ], [8.7, 8.7])
    return d.save(os.path.join(out, "P1-01_Cours_Principes_et_conventions.docx"))


def td(out, F_):
    d = d1("TRAVAUX DIRIGÉS", "TD 1 — Principes et conventions du métré", "5 exercices progressifs", SHORT, student=True)
    td_consignes(d)
    d.ex("Exercice 1 ★ — Vocabulaire et unités")
    d.p("**1.** Pour chaque ouvrage, donner l'unité de métré (m³, m², ml, kg, U ou ens).")
    d.table(["Ouvrage", "Unité"], [["a) Fouille en rigole sous mur", ""], ["b) Maçonnerie d'agglos de 15", ""],
                                   ["c) Plinthe carrelée", ""], ["d) Acier HA 12 d'une semelle", ""],
                                   ["e) Porte isoplane 0,80 × 2,10", ""], ["f) Installation de chantier", ""],
                                   ["g) Coffrage d'un poteau", ""], ["h) Béton d'une dalle", ""]], [12.4, 5.0])
    d.p("**2.** Expliquer en une phrase la différence entre un **avant-métré** et un **métré d'attachement**.")
    d.lines(2)
    d.p("**3.** Quelle est la différence entre un **BPU** et un **DQE** ?")
    d.lines(2)

    d.ex("Exercice 2 ★ — Conversions, arrondis et surface composée")
    d.p("**1.** Convertir en mètres : 20 cm ; 7,5 cm ; 125 mm ; 2 450 mm.")
    d.p("**2.** Arrondir à 2 décimales : 3,456 ; 12,3449 ; 0,995 ; 27,0750.")
    d.p("**3.** Une terrasse en béton a la forme ci-dessous. Calculer sa surface par **deux méthodes** "
        "(décomposition en 2 rectangles ; rectangle englobant moins la partie vide).")
    d.fig(F_["dalleL"], 9, "Figure — Terrasse en L (cotes en m)")
    d.p("**4.** L'épaisseur est de 12 cm. Calculer le volume de béton.")
    d.lines(5)

    d.ex("Exercice 3 ★★ — Périmètre à l'axe")
    d.p("Un magasin de stockage a pour dimensions **hors œuvre 12,60 m × 9,40 m**. Les murs extérieurs ont **20 cm** "
        "d'épaisseur.")
    d.numbered(["Calculer le périmètre extérieur P ext.", "Calculer les dimensions intérieures puis le périmètre intérieur P int.",
                "Calculer le périmètre à l'axe P axe par **deux méthodes** et vérifier.",
                "Calculer la surface hors œuvre et la surface intérieure (sans refend)."])
    d.lines(6)

    d.ex("Exercice 4 ★★ — Première feuille de métré")
    d.p("On donne la façade d'une boutique (mur en agglos de 20). La longueur est mesurée à l'axe.")
    d.fig(F_["facade"], 15, "Figure — Façade principale (cotes en m)")
    d.p("Remplir la feuille de métré ci-dessous pour obtenir la **surface nette de maçonnerie** de la façade.")
    d.table(["Désignation", "Nb", "Long.", "Haut.", "Q. partielle"],
            [["Façade brute", "", "", "", ""], ["à déduire P1", "", "", "", ""], ["à déduire F1", "", "", "", ""],
             ["à déduire F2", "", "", "", ""], ["**Total maçonnerie façade (m²)**", "", "", "", ""]],
            [6.4, 1.8, 2.6, 2.6, 4.0])

    d.ex("Exercice 5 ★★★ — Plan avec refends")
    d.fig(F_["plan"], 13, "Figure — Plan d'un logement (cotes en m)")
    d.numbered(["Calculer la longueur à l'axe des murs extérieurs (20 cm).",
                "Calculer la longueur totale des refends de 15 cm (mesurés entre nus).",
                "Les refends ont 2,80 m de hauteur et comportent 2 portes de 0,80 × 2,10. "
                "Calculer la surface nette de maçonnerie des refends.",
                "Calculer la surface de chaque pièce, puis la surface habitable totale.",
                "Vérifier le résultat de la question 4 avec : surface intérieure totale – emprise des refends."])
    d.lines(8)
    return d.save(os.path.join(out, "P1-01_TD_Principes_et_conventions.docx"))


def corrige(out, F_, R):
    d = d1("CORRIGÉ", "Corrigé TD 1 — Principes et conventions", "Corrigé détaillé, étape par étape", SHORT)
    corr_intro(d, "TD 1")
    d.ex("Exercice 1 — Vocabulaire et unités")
    d.table(["Ouvrage", "Unité", "Pourquoi"], [
        ["a) Fouille en rigole", "m³", "on enlève un volume de terre"],
        ["b) Maçonnerie agglos 15", "m²", "l'épaisseur est fixée par le bloc"],
        ["c) Plinthe carrelée", "ml", "élément linéaire, hauteur constante"],
        ["d) Acier HA 12", "kg", "l'acier s'achète et se paie au poids"],
        ["e) Porte isoplane", "U", "objet compté à l'unité"],
        ["f) Installation de chantier", "ens", "forfait (ensemble)"],
        ["g) Coffrage d'un poteau", "m²", "surface de contact béton / coffrage"],
        ["h) Béton d'une dalle", "m³", "volume coulé"]], [6.0, 2.0, 9.4], align="lcl")
    d.step("2.", "L'**avant-métré** se fait **sur plans, avant** les travaux (pour faire le prix). Le **métré "
                 "d'attachement** se fait **sur le chantier, après** exécution (pour payer ce qui a été réellement fait).")
    d.step("3.", "Le **BPU** donne le **prix d'une unité** de chaque ouvrage. Le **DQE** multiplie chaque prix unitaire par "
                 "la **quantité** et donne le **montant total** estimé.")

    d.ex("Exercice 2 — Conversions, arrondis, surface composée")
    d.step("1.", "20 cm = **0,20 m** ; 7,5 cm = **0,075 m** ; 125 mm = **0,125 m** ; 2 450 mm = **2,45 m**.")
    d.step("2.", "3,456 → **3,46** ; 12,3449 → **12,34** (on regarde seulement le 3ᵉ chiffre : 4 < 5) ; "
                 "0,995 → **1,00** ; 27,0750 → **27,08**.")
    d.step("3.", "Méthode 1 — décomposition (rectangle bas + rectangle haut-gauche) :")
    d.calc(f"A1 = 7,50 × 3,50 = {pf(R['e2_A1'])} m²      A2 = 4,50 × 2,50 = {pf(R['e2_A2'])} m²")
    d.calc(f"A = {pf(R['e2_A1'])} + {pf(R['e2_A2'])} = {pf(R['e2_A_glob'])} m²")
    d.step("", "Méthode 2 — rectangle englobant moins le vide :")
    d.calc(f"A = 7,50 × 6,00 – 3,00 × 2,50 = 45,00 – 7,50 = {pf(R['e2_A_glob'])} m²")
    d.result(f"Surface de la terrasse = {pf(R['e2_A_glob'])} m² (les deux méthodes concordent)")
    d.step("4.", f"V = A × e = {pf(R['e2_A_glob'])} × 0,12")
    d.result(f"V = {pf(R['e2_V'])} m³")

    d.ex("Exercice 3 — Périmètre à l'axe")
    d.step("1.", "P ext = 2 × (12,60 + 9,40)")
    d.result(f"P ext = {pf(R['e3_pext'])} m")
    d.step("2.", "L int = 12,60 – 2 × 0,20 = 12,20 m ; l int = 9,40 – 2 × 0,20 = 9,00 m")
    d.calc("P int = 2 × (12,20 + 9,00)")
    d.result(f"P int = {pf(R['e3_pint'])} m")
    d.step("3.", f"Méthode 1 : P axe = P ext – 4e = {pf(R['e3_pext'])} – 4 × 0,20 = {pf(R['e3_pax'])} m")
    d.calc(f"Méthode 2 : P axe = P int + 4e = {pf(R['e3_pint'])} + 0,80 = {pf(R['e3_pax'])} m")
    d.calc("Méthode 3 (contrôle) : axes 12,40 × 9,20 → 2 × (12,40 + 9,20) = 43,20 m")
    d.result(f"P axe = {pf(R['e3_pax'])} m")
    d.step("4.", f"Surface hors œuvre = 12,60 × 9,40 = **{pf(R['e3_shob'])} m²** ; "
                 f"surface intérieure = 12,20 × 9,00 = **{pf(R['e3_sint'])} m²**.")

    d.ex("Exercice 4 — Première feuille de métré")
    d.table(["Désignation", "Nb", "Long.", "Haut.", "Q. partielle"], [
        ["Façade brute", "1", "10,40", "3,00", pf(R["e4_brut"])],
        ["à déduire P1", "–1", "0,90", "2,10", "–" + pf(R["e4_p1"])],
        ["à déduire F1", "–2", "1,20", "1,20", "–" + pf(R["e4_f1"])],
        ["à déduire F2", "–1", "0,60", "0,60", "–" + pf(R["e4_f2"])],
        ["**Total maçonnerie façade**", "", "", "", f"**{pf(R['e4_net'])} m²**"]],
        [6.4, 1.8, 2.6, 2.6, 4.0], align="lcccr", bold_last=True)
    d.calc(f"Total des déductions = {pf(R['e4_p1'])} + {pf(R['e4_f1'])} + {pf(R['e4_f2'])} = {pf(R['e4_ded'])} m²")
    d.result(f"Surface nette = {pf(R['e4_brut'])} – {pf(R['e4_ded'])} = {pf(R['e4_net'])} m²")
    d.p("*Remarque : en maçonnerie on déduit **toutes** les baies, même la petite F2 (0,36 m²).*", size=10)

    d.ex("Exercice 5 — Plan avec refends")
    d.step("1.", "Axes des murs : 10,40 – 0,20 = 10,20 m et 8,20 – 0,20 = 8,00 m")
    d.result(f"P axe = 2 × (10,20 + 8,00) = {pf(R['e5_pax'])} m")
    d.step("2.", "Refend vertical : entre nus des murs extérieurs = 8,20 – 2 × 0,20 = 7,80 m. "
                 "Refend horizontal : entre le nu du refend vertical et le nu du mur droit = 6,00 m.")
    d.result(f"Longueur des refends = 7,80 + 6,00 = {pf(R['e5_ref'])} m")
    d.step("3.", f"Surface brute = {pf(R['e5_ref'])} × 2,80 = {pf(R['e5_ref_brut'])} m²")
    d.calc(f"Déduction portes = 2 × 0,80 × 2,10 = {pf(R['e5_portes'])} m²")
    d.result(f"Surface nette refends = {pf(R['e5_ref_brut'])} – {pf(R['e5_portes'])} = {pf(R['e5_ref_net'])} m²")
    d.step("4.", f"Séjour = 3,85 × 7,80 = {pf(R['e5_s1'])} m² ; Chambre 1 = 6,00 × 3,60 = {pf(R['e5_s2'])} m² ; "
                 f"Chambre 2 = 6,00 × 4,05 = {pf(R['e5_s3'])} m²")
    d.result(f"Surface habitable = {pf(R['e5_stot'])} m²")
    d.step("5.", "Surface intérieure totale = 10,00 × 7,80 = 78,00 m² ; emprise des refends = 7,80 × 0,15 + 6,00 × 0,15 "
                 "= 1,17 + 0,90 = 2,07 m²")
    d.result(f"78,00 – 2,07 = {pf(R['e5_check'])} m² ✓ identique à la question 4")
    return d.save(os.path.join(out, "P1-01_Corrige_TD_Principes_et_conventions.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(fd, out, F_), td(out, F_), corrige(out, F_, R)], R
