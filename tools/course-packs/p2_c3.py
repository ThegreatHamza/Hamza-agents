# -*- coding: utf-8 -*-
"""Pack 2 — Cours 3 : planning et chemin critique."""
import os, datetime as dt
import figs as F
import pert
from lib import pf
from common import d2, td_consignes, corr_intro

SHORT = "Chantier C3 — Planning et chemin critique"

COURS = {"A": dict(d=3, pred=[], nom="Installation de chantier"), "B": dict(d=4, pred=["A"], nom="Terrassements"),
         "C": dict(d=6, pred=["B"], nom="Fondations"), "D": dict(d=3, pred=["B"], nom="Réseaux enterrés"),
         "E": dict(d=3, pred=["C", "D"], nom="Dallage"), "F": dict(d=10, pred=["E"], nom="Murs du RDC"),
         "G": dict(d=6, pred=["F"], nom="Dalle haute"), "H": dict(d=8, pred=["A"], nom="Clôture définitive")}
TD = {"A": dict(d=2, pred=[], nom="Implantation"), "B": dict(d=3, pred=["A"], nom="Fouilles"),
      "C": dict(d=4, pred=["B"], nom="Propreté + semelles"), "D": dict(d=2, pred=["B"], nom="Réseaux enterrés"),
      "E": dict(d=3, pred=["C"], nom="Soubassement"), "F": dict(d=3, pred=["D", "E"], nom="Remblai + dallage"),
      "G": dict(d=6, pred=["F"], nom="Élévation des murs"), "H": dict(d=5, pred=["G"], nom="Chaînage + dalle"),
      "I": dict(d=12, pred=["A"], nom="Commande et livraison menuiseries"), "J": dict(d=2, pred=["H", "I"], nom="Pose menuiseries"),
      "K": dict(d=6, pred=["H"], nom="Enduits"), "L": dict(d=3, pred=["J", "K"], nom="Peinture")}


ROWS_C = {"D": -1, "H": 1}
ROWS_T = {k: 0 for k in TD}
ROWS_T.update({"D": -1, "I": 1, "J": 1})


def workdays_end(start, n, off=4):
    """Date of the n-th working day (start counts as day 1), weekday `off` (4 = vendredi) not worked."""
    d, k = start, 0
    while True:
        if d.weekday() != off:
            k += 1
            if k == n:
                return d
        d += dt.timedelta(days=1)


def figures(fd):
    out = {}
    rc, ec, *_ = pert.solve(COURS)
    out["c_net"] = pert.draw_network(COURS, rc, os.path.join(fd, "p2c3_net_cours.png"), w=9.5, h=4.2, rows=ROWS_C)
    out["c_gantt"] = pert.draw_gantt(COURS, rc, ec, os.path.join(fd, "p2c3_gantt_cours.png"),
                                     labels={k: f"{k} {v['nom']}" for k, v in COURS.items()})
    out["legend"] = pert.draw_legend_box(os.path.join(fd, "p2c3_legend.png"))
    rt, et, *_ = pert.solve(TD)
    out["t_net_vide"] = pert.draw_network(TD, rt, os.path.join(fd, "p2c3_net_td_vide.png"), show_dates=False, w=10, h=4.6, rows=ROWS_T)
    out["t_net"] = pert.draw_network(TD, rt, os.path.join(fd, "p2c3_net_td.png"), w=10, h=4.6, rows=ROWS_T)
    out["t_gantt"] = pert.draw_gantt(TD, rt, et, os.path.join(fd, "p2c3_gantt_td.png"),
                                     labels={k: f"{k} {v['nom']}" for k, v in TD.items()})
    return out


def compute():
    R = {}
    R["c"], R["c_end"], R["c_order"], _ = pert.solve(COURS)
    R["t"], R["t_end"], R["t_order"], R["t_succ"] = pert.solve(TD)
    R["t_crit"] = [k for k in R["t_order"] if R["t"][k]["mt"] == 0]
    # scénario 1 : I retardée de 20 j
    T2 = {k: dict(v) for k, v in TD.items()}; T2["I"]["d"] = TD["I"]["d"] + 20
    _, R["s1_end"], _, _ = pert.solve(T2)
    # scénario 2 : G passe à 4 j
    T3 = {k: dict(v) for k, v in TD.items()}; T3["G"]["d"] = 4
    _, R["s2_end"], _, _ = pert.solve(T3)
    # calendrier : démarrage samedi 07/03/2026, vendredi non travaillé
    R["start"] = dt.date(2026, 3, 7)
    R["fin"] = workdays_end(R["start"], R["t_end"])
    return R


def cours(out, F_, R):
    d = d2("COURS", "Planning et chemin critique", "Cours 3/5 — Gantt, réseau, dates au plus tôt / au plus tard, marges", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- lire et construire un **planning à barres (Gantt)** ;",
                   "- construire un **réseau** à partir d'un tableau des antériorités ;",
                   "- calculer les **dates au plus tôt et au plus tard** ;",
                   "- calculer les **marges** (totale et libre) et trouver le **chemin critique** ;",
                   "- mesurer l'effet d'un **retard** et convertir des jours ouvrés en **dates calendaires**."])
    d.box("prereq", ["- Cours 4 (rendements) pour calculer les durées — ou durées données.", "- Additions, maximum, minimum."])
    d.box("info", ["Le client demande : « Quand ma maison sera-t-elle finie ? » et « Si le ferrailleur a 3 jours de retard, "
                   "est-ce grave ? ». Le planning et le chemin critique répondent à ces deux questions."])

    d.h1("Les tâches et leurs antériorités")
    d.p("On découpe le chantier en **tâches** ; pour chacune on donne une **durée** (en jours ouvrés) et ses **antécédents** "
        "(les tâches qui doivent être **terminées** avant qu'elle commence).")
    d.table(["Code", "Tâche", "Durée (j)", "Antécédents"],
            [[k, v["nom"], str(v["d"]), ", ".join(v["pred"]) or "—"] for k, v in COURS.items()], [1.6, 7.0, 3.0, 5.8], align="clcc")
    d.box("warn", ["Une antériorité est **technique** (on ne coule pas la dalle avant les murs) ou **organisationnelle** "
                   "(une seule équipe de maçons). Ne pas oublier les **délais d'attente** : livraison, séchage, décoffrage."])

    d.h1("Le réseau (méthode des potentiels)")
    d.p("Chaque tâche est une **case** ; une flèche relie chaque antécédent à la tâche qui le suit. On range les tâches par "
        "**niveaux** : niveau 0 = sans antécédent ; niveau n = tâches dont tous les antécédents sont aux niveaux inférieurs.")
    d.fig(F_["legend"], 8.5, "Lecture d'une case")
    d.fig(F_["c_net"], 16.5, "Figure 1 — Réseau de l'exemple, dates calculées (jour 0 = début du chantier)")

    d.h1("Calcul des dates et des marges")
    d.box("method", ["**1. Aller (de gauche à droite) — dates au plus tôt**",
                     "- DTO = 0 pour les tâches de départ ; sinon **DTO = le plus grand FTO des antécédents**.",
                     "- FTO = DTO + durée. Durée du projet = plus grand FTO.",
                     "**2. Retour (de droite à gauche) — dates au plus tard**",
                     "- FTA = durée du projet pour les tâches finales ; sinon **FTA = le plus petit DTA des successeurs**.",
                     "- DTA = FTA – durée.",
                     "**3. Marges**",
                     "- **Marge totale** MT = DTA – DTO : retard possible **sans retarder la fin du chantier**.",
                     "- **Marge libre** ML = (plus petit DTO des successeurs) – FTO : retard possible **sans gêner aucune autre tâche**.",
                     "**4. Chemin critique** = tâches de **marge totale nulle** (en rouge). Tout retard sur elles retarde le chantier."],
          title="✎ MÉTHODE — Les 4 étapes")
    rows = []
    for k in COURS:
        r = R["c"][k]
        rows.append([k, str(COURS[k]["d"]), str(r["es"]), str(r["ef"]), str(r["ls"]), str(r["lf"]), str(r["mt"]), str(r["ml"]),
                     "oui" if r["mt"] == 0 else ""])
    d.table(["Tâche", "d", "DTO", "FTO", "DTA", "FTA", "MT", "ML", "Critique"], rows, [1.6, 1.4, 1.8, 1.8, 1.8, 1.8, 1.6, 1.6, 2.4],
            align="ccccccccc")
    d.p(f"Durée du chantier : **{R['c_end']} jours ouvrés**. Chemin critique : **A – B – C – E – F – G**. "
        "La tâche D a 3 jours de marge, la clôture H en a 21 : on peut la faire quand une équipe est disponible.")

    d.h1("Le planning à barres (Gantt)")
    d.fig(F_["c_gantt"], 16, "Figure 2 — Gantt de l'exemple (dates au plus tôt)")
    d.bullets(["Chaque tâche = une barre de longueur proportionnelle à sa durée, placée à sa date de début.",
               "On représente souvent les tâches critiques en rouge et la marge en pointillés.",
               "Le Gantt est facile à lire pour le client et les équipes ; le réseau sert à **calculer**.",
               "Mettre à jour le Gantt chaque semaine (avancement réel) : c'est le **planning de suivi**."])
    d.h2("Des jours ouvrés aux dates du calendrier")
    d.p("On compte les jours travaillés en sautant les jours de repos (exemple Djibouti : vendredi ; ailleurs souvent dimanche) "
        "et les jours fériés. Exemple : 32 jours ouvrés à 6 jours par semaine ≈ 5 semaines et 2 jours.")
    d.box("retenir", ["- Réduire la durée du chantier = agir **sur le chemin critique** (renfort d'équipe, travail en parallèle).",
                      "- Raccourcir une tâche non critique ne sert à rien pour la date de fin.",
                      "- Si une tâche consomme plus que sa marge totale, **un autre chemin devient critique**."])

    d.h1("Fiche de synthèse — Cours 3", number=False, page_break=True)
    d.box("retenir", ["- Tableau des tâches : **code, durée, antécédents**. Niveaux : 0 = sans antécédent.",
                      "- **DTO = max(FTO des antécédents)** ; FTO = DTO + d ; durée projet = max(FTO).",
                      "- **FTA = min(DTA des successeurs)** ; DTA = FTA – d.",
                      "- **MT = DTA – DTO** ; **ML = min(DTO successeurs) – FTO** ; toujours ML ≤ MT.",
                      "- **Chemin critique** = tâches avec MT = 0 (du début à la fin, sans interruption).",
                      "- Un retard r sur une tâche : si r ≤ MT, pas d'effet sur la fin ; sinon la fin recule de (r – MT) (si un seul retard).",
                      "- Gantt = communication ; réseau = calcul ; planning mis à jour chaque semaine."], title="★ L'ESSENTIEL")
    d.fig(F_["legend"], 8)
    return d.save(os.path.join(out, "P2-03_Cours_Planning_et_chemin_critique.docx"))


def td(out, F_, R):
    d = d2("TRAVAUX DIRIGÉS", "TD 3 — Planning et chemin critique", "4 exercices progressifs", SHORT, student=True)
    td_consignes(d, ["- Durées en jours ouvrés ; jour 0 = début du chantier."])
    d.ex("Exercice 1 ★ — Lire un Gantt")
    d.fig(F_["c_gantt"], 15, "Figure — Gantt d'un petit bâtiment")
    d.numbered(["Quelle est la durée totale du chantier ?", "Quelles tâches se déroulent en même temps au jour 8 ?",
                "Quelle tâche commence dès que les fondations sont finies ?",
                "La clôture définitive (H) peut-elle commencer au jour 15 sans retarder le chantier ? Justifier."])
    d.lines(5)
    d.ex("Exercice 2 ★★ — Construire le réseau et les dates au plus tôt")
    d.p("Un local technique est décomposé en 12 tâches :")
    d.table(["Code", "Tâche", "Durée (j)", "Antécédents"],
            [[k, v["nom"], str(v["d"]), ", ".join(v["pred"]) or "—"] for k, v in TD.items()], [1.6, 7.6, 2.6, 5.6], align="clcc")
    d.numbered(["Déterminer le niveau de chaque tâche.",
                "Compléter le réseau ci-dessous (cases du haut) avec les DTO et FTO. Quelle est la durée du chantier ?"])
    d.fig(F_["t_net_vide"], 16.5, "Réseau à compléter")
    d.ex("Exercice 3 ★★ — Dates au plus tard, marges, chemin critique")
    d.numbered(["Compléter les DTA et FTA (cases du bas).", "Calculer la marge totale et la marge libre de chaque tâche.",
                "Donner le chemin critique.", "Tracer le Gantt au plus tôt (critique en couleur, marges en pointillés)."])
    d.table(["Tâche"] + list(TD), [["MT"] + [""] * len(TD), ["ML"] + [""] * len(TD)], [1.6] + [1.3] * len(TD), align="c" * 13)
    d.lines(4)
    d.ex("Exercice 4 ★★★ — Retards, accélération et calendrier")
    d.numbered(["Le fournisseur annonce que les menuiseries (I) arriveront avec **20 jours de retard**. Quelle est la nouvelle "
                "durée du chantier ? Quel est le nouveau chemin critique ?",
                "Retour à la situation initiale. Le conducteur ajoute une équipe de maçons : l'élévation des murs (G) passe de "
                "6 à 4 jours. Nouvelle durée du chantier ?",
                "Situation initiale : le chantier démarre le **samedi 07/03/2026** ; on travaille 6 jours par semaine (repos le "
                "vendredi), sans jour férié. À quelle date se termine-t-il ?",
                "La marge libre de D est égale à sa marge totale. Que peut faire le chef de chantier de cette information ?"])
    d.lines(6)
    return d.save(os.path.join(out, "P2-03_TD_Planning_et_chemin_critique.docx"))


def corrige(out, F_, R):
    d = d2("CORRIGÉ", "Corrigé TD 3 — Planning et chemin critique", "Corrigé détaillé", SHORT)
    corr_intro(d, "TD 3")
    c = R["c"]
    d.ex("Exercice 1 — Lire un Gantt")
    d.step("1.", f"Fin de la dernière tâche (G) : **{R['c_end']} jours ouvrés**.")
    d.step("2.", "Au jour 8 (entre 8 et 9) : **C fondations** (7 → 13) et **H clôture** (3 → 11). D (7 → 10) aussi.")
    d.step("3.", "**E dallage** (il attend C et D ; C finit au jour 13, après D).")
    d.step("4.", f"H a une marge totale de {c['H']['mt']} jours (DTO 3, DTA {c['H']['ls']}). Commencer au jour 15 = 12 jours de "
                 "décalage ≤ 21 : **oui, sans retarder** la fin du chantier.")
    t = R["t"]
    d.ex("Exercice 2 — Réseau et dates au plus tôt")
    d.step("1.", "Niveaux : " + " ; ".join(f"{k} → {t[k]['level']}" for k in TD))
    d.step("2.", "Calcul aller : B = 2 → 5 ; C = 5 → 9 ; D = 5 → 7 ; E = 9 → 12 ; F = max(7 ; 12) = 12 → 15 ; G 15 → 21 ; "
                 "H 21 → 26 ; I 2 → 14 ; J = max(26 ; 14) = 26 → 28 ; K 26 → 32 ; L = max(28 ; 32) = 32 → 35.")
    d.result(f"Durée du chantier : {R['t_end']} jours ouvrés")
    d.fig(F_["t_net"], 16.5, "Réseau complété (rouge = chemin critique)")
    d.ex("Exercice 3 — Dates au plus tard et marges")
    rows = [[k, str(TD[k]["d"]), str(t[k]["es"]), str(t[k]["ef"]), str(t[k]["ls"]), str(t[k]["lf"]), str(t[k]["mt"]), str(t[k]["ml"])]
            for k in TD]
    d.table(["Tâche", "d", "DTO", "FTO", "DTA", "FTA", "MT", "ML"], rows, [2.0, 1.6, 2.0, 2.0, 2.0, 2.0, 1.8, 1.8], align="c" * 8)
    d.p("Exemple de retour : L : FTA = 35, DTA = 32 ; K : FTA = 32, DTA = 26 ; J : FTA = 32, DTA = 30 ; "
        "H : FTA = min(DTA de J ; DTA de K) = min(30 ; 26) = 26 ; I : FTA = DTA de J = 30, DTA = 18 → MT = 18 – 2 = 16.", size=10)
    d.result("Chemin critique : " + " – ".join(R["t_crit"]))
    d.fig(F_["t_gantt"], 16, "Gantt au plus tôt")
    d.ex("Exercice 4 — Retards, accélération, calendrier")
    d.step("1.", f"I passe à 32 j : FTO de I = 2 + 32 = 34 > 26 → J = 34 → 36 ; L = max(36 ; 32) = 36 → 39. "
                 f"Retard de 20 j – marge totale 16 j = 4 j.")
    d.result(f"Nouvelle durée : {R['s1_end']} jours ; nouveau chemin critique : A – I – J – L")
    d.step("2.", "G est critique : gagner 2 jours sur G raccourcit le chantier de 2 jours (aucun autre chemin ne devient plus long : "
                 "le chemin par I fait 2 + 12 + 2 + 3 = 19 jours).")
    d.result(f"Nouvelle durée : {R['s2_end']} jours")
    d.step("3.", f"35 jours ouvrés à 6 j/semaine = 5 semaines et 5 jours. Du samedi 07/03/2026, 5 semaines complètes mènent au "
                 "jeudi 09/04/2026 (30 jours) ; on ajoute 5 jours ouvrés (samedi 11 → mercredi 15).")
    d.result(f"Fin du chantier : {R['fin'].strftime('%d/%m/%Y')} (le soir)")
    d.step("4.", "D peut être retardée jusqu'à 5 jours **sans gêner personne** : le chef peut affecter l'équipe des réseaux à une autre "
                 "tâche urgente et faire D plus tard, ou lisser l'effectif (cours 4).")
    return d.save(os.path.join(out, "P2-03_Corrige_TD_Planning_et_chemin_critique.docx"))


def build(out, fd):
    F_ = figures(fd)
    R = compute()
    return [cours(out, F_, R), td(out, F_, R), corrige(out, F_, R)], R
