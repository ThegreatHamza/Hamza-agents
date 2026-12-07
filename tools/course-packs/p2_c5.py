# -*- coding: utf-8 -*-
"""Pack 2 — Cours 5 : sécurité et qualité."""
import os, math
import matplotlib.pyplot as plt
import figs as F
from lib import pf, r2, fri
from common import d2, td_consignes, corr_intro

SHORT = "Chantier C5 — Sécurité et qualité"
RISKS = [("Chute de hauteur (dalle sans garde-corps)", 4, 3), ("Ensevelissement en fouille de 1,60 m", 4, 2),
         ("Coup de chaleur (travail en plein soleil)", 3, 3), ("Coupure / écrasement de main (ferraillage)", 2, 3),
         ("Poussière de ciment (yeux, peau)", 1, 4)]


def figures(fd):
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    cols = {1: "#C8E6C9", 2: "#C8E6C9", 3: "#FFF4D6", 4: "#FFF4D6", 6: "#FFE0B2", 8: "#FFCDD2", 9: "#FFCDD2",
            12: "#EF9A9A", 16: "#E57373"}
    for g in range(1, 5):
        for p in range(1, 5):
            c = g * p
            col = "#C8E6C9" if c <= 2 else "#FFF4D6" if c <= 4 else "#FFE0B2" if c <= 6 else "#FFCDD2" if c <= 9 else "#E57373"
            ax.add_patch(plt.Rectangle((p - 1, g - 1), 1, 1, fc=col, ec="white", lw=2))
            ax.text(p - 0.5, g - 0.5, str(c), ha="center", va="center", fontsize=10, fontweight="bold", color=F.NAVY)
    ax.set_xlim(0, 4); ax.set_ylim(0, 4)
    ax.set_xticks([0.5, 1.5, 2.5, 3.5]); ax.set_xticklabels(["1 rare", "2 possible", "3 fréquent", "4 très fréquent"], fontsize=7.5)
    ax.set_yticks([0.5, 1.5, 2.5, 3.5]); ax.set_yticklabels(["1 légère", "2 sérieuse", "3 grave", "4 mortelle"], fontsize=7.5)
    ax.set_xlabel("Probabilité (P)", fontsize=8.5); ax.set_ylabel("Gravité (G)", fontsize=8.5)
    ax.set_title("Criticité C = G × P", fontsize=9)
    return {"matrice": F.save(fig, os.path.join(fd, "p2c5_matrice.png"))}


def compute():
    R = {}
    R["c_tf"] = r2(3 * 1e6 / 120000); R["c_tg"] = r2(45 * 1e3 / 120000)
    R["e2"] = [(n, g, p, g * p) for (n, g, p) in RISKS]
    R["e2_sorted"] = sorted(R["e2"], key=lambda x: -x[3])
    # Ex3 TF / TG
    R["e3_h"] = 38 * 22 * 8 * 6
    R["e3_tf"] = r2(2 * 1e6 / R["e3_h"]); R["e3_tg"] = r2(17 * 1e3 / R["e3_h"])
    # Ex4 éprouvettes
    A = math.pi * 0.16 ** 2 / 4
    R["A_mm2"] = r2(A * 1e6, 0)
    R["e4_F"] = [520, 505, 490]
    R["e4_s"] = [r2(f * 1e3 / (A * 1e6)) for f in R["e4_F"]]
    R["e4_moy"] = r2(sum(R["e4_s"]) / 3)
    R["e4_min"] = min(R["e4_s"])
    return R


def cours(out, F_, R):
    d = d2("COURS", "Sécurité et qualité sur le chantier", "Cours 5/5 — Prévenir les accidents, maîtriser la qualité", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- appliquer les **principes de prévention** et distinguer **EPC** et **EPI** ;",
                   "- **évaluer un risque** (gravité × probabilité) et choisir une mesure ;",
                   "- calculer les **taux de fréquence et de gravité** ;",
                   "- citer les documents **sécurité** (PGC, PPSPS) et **qualité** (PAQ, fiches d'autocontrôle) ;",
                   "- exploiter un **contrôle du béton** (affaissement, éprouvettes)."])
    d.box("prereq", ["- Cours 1 (acteurs) et cours 2 (PIC).", "- Calcul d'une aire de disque ; moyenne."])
    d.box("info", ["Le BTP est l'un des secteurs où l'on se blesse le plus. Un accident grave arrête le chantier, coûte cher et "
                   "détruit une famille. La qualité, elle, évite de **refaire** : une malfaçon coûte toujours plus cher à réparer "
                   "qu'à prévenir."])

    d.h1("Les principes de prévention")
    d.numbered(["**Éviter** le risque (ex. préfabriquer au sol plutôt que travailler en hauteur).",
                "**Évaluer** les risques qui ne peuvent pas être évités.",
                "**Combattre le risque à la source** (ex. blinder la fouille plutôt que demander de « faire attention »).",
                "**Adapter le travail à l'homme** (horaires en climat chaud, charges limitées).",
                "Tenir compte de l'**évolution de la technique**.",
                "**Remplacer** ce qui est dangereux par ce qui l'est moins.",
                "**Planifier** la prévention (PIC, planning, PPSPS).",
                "Donner la priorité aux **protections collectives (EPC)** sur les **protections individuelles (EPI)**.",
                "Donner des **instructions** et **former** les travailleurs."])
    d.table(["EPC — protection collective", "EPI — protection individuelle"], [
        ["Garde-corps, filets, trémies fermées", "Casque, chaussures de sécurité"],
        ["Blindage ou talutage des fouilles", "Gants, lunettes, masque anti-poussière"],
        ["Échafaudage conforme, balisage", "Harnais (si l'EPC est impossible)"],
        ["Abri d'ombre, point d'eau fraîche", "Gilet haute visibilité, protection auditive"]], [8.7, 8.7])

    d.h1("Les risques principaux du gros œuvre")
    d.table(["Risque", "Exemples de mesures"], [
        ["**Chute de hauteur** (1ʳᵉ cause d'accident grave)", "garde-corps en rive de dalle, trémies couvertes, échafaudages montés par des personnes formées"],
        ["**Ensevelissement**", "fouille de plus de 1,30 m de profondeur (seuil fréquent, à vérifier dans la réglementation) : "
                                "talutage ou blindage ; pas de stock au bord"],
        ["**Chute d'objets / levage**", "casque, zone balisée sous la grue, élingues contrôlées, pas de survol des personnes"],
        ["**Engins**", "conducteurs autorisés, gilets, séparation piétons / engins, avertisseur de recul"],
        ["**Électricité**", "coffret de chantier avec différentiel 30 mA, câbles protégés"],
        ["**Chaleur**", "eau fraîche, ombre, pauses, horaires décalés, surveillance mutuelle (signes : maux de tête, confusion)"],
        ["**Poussières, ciment**", "gants, lunettes ; le ciment humide provoque des brûlures de la peau"]], [5.4, 12.0], size=9)

    d.h1("Évaluer un risque", page_break=True)
    d.fig(F_["matrice"], 9, "Figure 1 — Matrice de criticité (exemple à 4 niveaux)")
    d.box("method", ["= Criticité C = Gravité G × Probabilité P",
                     "On traite d'abord les risques de **plus forte criticité** ; un risque de gravité 4 (mortel) est toujours prioritaire.",
                     "Pour chaque risque : mesure **collective** d'abord, puis **organisationnelle** (procédure, formation), puis **EPI**."],
          title="✎ MÉTHODE — Hiérarchiser les risques")
    d.h2("Indicateurs d'accidents")
    d.formula("TF = nombre d'accidents avec arrêt × 1 000 000 ÷ heures travaillées")
    d.formula("TG = nombre de jours d'arrêt × 1 000 ÷ heures travaillées")
    d.p(f"Exemple : 3 accidents avec arrêt, 45 jours d'arrêt, 120 000 h travaillées → TF = {pf(R['c_tf'])} ; TG = {pf(R['c_tg'])}.")
    d.h2("Les documents de sécurité")
    d.bullets(["**PGC** (plan général de coordination) : rédigé par le coordonnateur SPS, il organise la sécurité commune "
               "(accès, levage, base vie partagée).",
               "**PPSPS** (plan particulier de sécurité et de protection de la santé) : rédigé par **chaque entreprise** avant "
               "d'intervenir : ses risques, ses mesures, ses secours.",
               "**Registre / affichage** : consignes, numéros d'urgence, plan d'évacuation, point de rassemblement.",
               "**Accueil sécurité** de chaque nouvel arrivant ; **quart d'heure sécurité** régulier."])

    d.h1("La qualité")
    d.p("La qualité, c'est **livrer ce qui est demandé au marché (CCTP, plans), du premier coup**. On l'organise avec :")
    d.bullets(["**PAQ** (plan d'assurance qualité) : comment l'entreprise s'organise pour respecter le marché.",
               "**Contrôle interne** : **autocontrôle** par l'équipe (fiches) + contrôle par l'encadrement.",
               "**Contrôle externe** : MOE, bureau de contrôle, laboratoire.",
               "**Point d'arrêt** : étape qu'on ne peut pas dépasser sans accord écrit (ex. **réception des armatures avant bétonnage**).",
               "**Fiche de non-conformité** : constater un défaut, décider (reprendre, accepter, démolir), corriger la cause."])
    d.table(["Contrôle avant bétonnage d'une dalle (extrait de fiche d'autocontrôle)", "OK / non"], [
        ["Diamètres et nombre de barres conformes au plan de ferraillage", ""],
        ["Espacements respectés ; recouvrements suffisants", ""],
        ["Cales d'enrobage en place (enrobage prévu au CCTP, renforcé en zone saline)", ""],
        ["Coffrage étanche, étaiement contrôlé, réservations en place", ""],
        ["Coffrage propre et humidifié (temps chaud)", ""]], [14.2, 3.2])
    d.h2("Contrôler le béton")
    d.bullets(["**Affaissement au cône d'Abrams** (consistance) : classes S1 (1 à 4 cm), S2 (5 à 9 cm), **S3 (10 à 15 cm)**, "
               "S4 (16 à 21 cm). On compare au CCTP ; on n'ajoute **pas d'eau** sur le chantier pour « fluidifier ».",
               "**Éprouvettes** cylindriques 16 × 32 cm, écrasées à 7 et 28 jours. Résistance σ = F ÷ S "
               "(1 MPa = 1 N/mm²). S = π × 160² / 4 ≈ 20 106 mm².",
               "La conformité réelle suit des critères statistiques de la norme ; dans ce pack on utilise une **règle simplifiée** : "
               "moyenne ≥ résistance demandée et aucune valeur très en dessous."])

    d.h1("Fiche de synthèse — Cours 5", number=False, page_break=True)
    d.box("retenir", ["- 9 principes de prévention : **éviter, évaluer, combattre à la source**… et **EPC avant EPI**.",
                      "- Risques majeurs : **chute de hauteur, ensevelissement, levage, engins, électricité, chaleur**.",
                      "- **Criticité = G × P** ; traiter d'abord les plus fortes et toujours les risques mortels.",
                      "- **TF = accidents avec arrêt × 10⁶ ÷ heures** ; **TG = jours d'arrêt × 10³ ÷ heures**.",
                      "- PGC (coordonnateur SPS) ; **PPSPS** (chaque entreprise) ; accueil et quart d'heure sécurité.",
                      "- Qualité : PAQ, autocontrôle, **points d'arrêt**, fiches de non-conformité.",
                      "- Béton : cône d'Abrams (S3 = 10–15 cm) ; éprouvettes 16 × 32 : **σ = F ÷ 20 106 mm²**."], title="★ L'ESSENTIEL")
    return d.save(os.path.join(out, "P2-05_Cours_Securite_et_qualite.docx"))


def td(out, F_, R):
    d = d2("TRAVAUX DIRIGÉS", "TD 5 — Sécurité et qualité", "4 exercices progressifs", SHORT, student=True)
    td_consignes(d)
    d.ex("Exercice 1 ★ — EPC ou EPI ?")
    d.p("Classer : garde-corps ; casque ; filet sous plancher ; harnais ; blindage de fouille ; gants ; bâche d'ombre ; "
        "lunettes ; balisage de la zone de levage ; chaussures de sécurité.")
    d.lines(3)
    d.ex("Exercice 2 ★★ — Hiérarchiser les risques d'une phase gros œuvre")
    d.table(["Situation", "Gravité G", "Probabilité P", "C = G × P", "Mesure prioritaire"],
            [[n, str(g), str(p), "", ""] for (n, g, p) in RISKS], [6.4, 2.0, 2.4, 2.2, 4.4], align="lcccl")
    d.numbered(["Calculer la criticité de chaque situation.", "Classer les risques par ordre de priorité.",
                "Proposer pour chacun une mesure (collective de préférence)."])
    d.lines(4)
    d.ex("Exercice 3 ★★ — Taux de fréquence et de gravité")
    d.p("Une entreprise a employé en moyenne **38 ouvriers** pendant **6 mois**, à raison de **22 jours par mois** et **8 h par jour**. "
        "Il y a eu **2 accidents avec arrêt**, totalisant **17 jours d'arrêt**.")
    d.numbered(["Calculer le nombre d'heures travaillées.", "Calculer TF et TG.",
                "Le TF du semestre précédent était 45. Commenter."])
    d.lines(4)
    d.ex("Exercice 4 ★★★ — Contrôle du béton d'une dalle")
    d.p("Le CCTP demande un béton de résistance **25 MPa à 28 jours** et une consistance **S3**. Sur le chantier :")
    d.bullets(["l'affaissement mesuré au cône d'Abrams est de **13 cm** ;",
               "trois éprouvettes 16 × 32 sont écrasées à 28 jours sous les forces de **520 kN, 505 kN et 490 kN**."])
    d.numbered(["La consistance est-elle conforme ?", "Calculer la section d'une éprouvette en mm².",
                "Calculer la résistance de chaque éprouvette (MPa) et la moyenne.",
                "Avec la règle simplifiée du cours (moyenne ≥ 25 MPa et aucune valeur inférieure à 25 – 4 = 21 MPa), le béton est-il conforme ?",
                "Un ouvrier propose d'ajouter un seau d'eau dans la toupie suivante « pour que ça coule mieux ». Que répondre ?"])
    d.lines(6)
    return d.save(os.path.join(out, "P2-05_TD_Securite_et_qualite.docx"))


def corrige(out, F_, R):
    d = d2("CORRIGÉ", "Corrigé TD 5 — Sécurité et qualité", "Corrigé détaillé", SHORT)
    corr_intro(d, "TD 5")
    d.ex("Exercice 1")
    d.p("**EPC** : garde-corps, filet sous plancher, blindage de fouille, bâche d'ombre, balisage de la zone de levage.")
    d.p("**EPI** : casque, harnais, gants, lunettes, chaussures de sécurité.")
    d.ex("Exercice 2")
    meas = {"Chute de hauteur (dalle sans garde-corps)": "garde-corps en rive avant tout travail sur la dalle",
            "Ensevelissement en fouille de 1,60 m": "blindage ou talutage, stocks à distance du bord",
            "Coup de chaleur (travail en plein soleil)": "eau fraîche, ombre, pauses, horaires décalés",
            "Coupure / écrasement de main (ferraillage)": "établi de façonnage, gants, cisaille adaptée",
            "Poussière de ciment (yeux, peau)": "gants, lunettes, lavage des mains"}
    d.table(["Situation", "G", "P", "C", "Mesure prioritaire"],
            [[n, str(g), str(p), f"**{c}**", meas[n]] for (n, g, p, c) in R["e2"]], [6.0, 1.0, 1.0, 1.2, 8.2], align="lcccl")
    d.step("2.", "Ordre : " + " > ".join(f"{n.split(' (')[0]} ({c})" for (n, g, p, c) in R["e2_sorted"]) + ".")
    d.p("À criticité proche, on traite d'abord les risques **mortels** (G = 4) : chute de hauteur et ensevelissement.", size=10)
    d.ex("Exercice 3")
    d.step("1.", f"Heures = 38 × 22 × 8 × 6 = **{fri(R['e3_h'])} h**")
    d.step("2.", f"TF = 2 × 1 000 000 ÷ {fri(R['e3_h'])} = **{pf(R['e3_tf'])}** ; TG = 17 × 1 000 ÷ {fri(R['e3_h'])} = **{pf(R['e3_tg'])}**")
    d.step("3.", f"Le TF baisse de 45 à {pf(R['e3_tf'])} : progrès, mais il faut rester prudent (petit nombre d'accidents, "
                 "un seul accident de plus change beaucoup le taux).")
    d.ex("Exercice 4")
    d.step("1.", "S3 = 10 à 15 cm ; 13 cm → **conforme**.")
    d.step("2.", f"S = π × 160² ÷ 4 = **{fri(R['A_mm2'])} mm²**")
    d.step("3.", " ; ".join(f"{f} 000 N ÷ {fri(R['A_mm2'])} = {pf(s)} MPa" for f, s in zip(R["e4_F"], R["e4_s"])))
    d.result(f"Moyenne = {pf(R['e4_moy'])} MPa ; plus faible = {pf(R['e4_min'])} MPa")
    ok = R["e4_moy"] >= 25 and R["e4_min"] >= 21
    d.step("4.", f"Moyenne {pf(R['e4_moy'])} ≥ 25 et minimum {pf(R['e4_min'])} ≥ 21 → **{'conforme' if ok else 'non conforme'}** "
                 "(selon la règle simplifiée du pack ; le laboratoire applique les critères de la norme).")
    d.step("5.", "**Refuser** : l'eau ajoutée augmente le rapport E/C et **fait baisser la résistance** et la durabilité. Si le béton "
                 "est trop ferme, prévenir le chef de chantier : seul un adjuvant prévu (fluidifiant) peut être utilisé, selon la "
                 "fiche de la centrale.")
    return d.save(os.path.join(out, "P2-05_Corrige_TD_Securite_et_qualite.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_, R), corrige(out, F_, R)], R
