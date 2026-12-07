# -*- coding: utf-8 -*-
"""Pack 2 — Cours 4 : gestion des ressources et rendements."""
import os, math, itertools
import figs as F
import pert
from lib import pf, r2, fri
from common import d2, td_consignes, corr_intro, avant_projet_note

SHORT = "Chantier C4 — Ressources et rendements"

TU = [("Fouille manuelle, terre ordinaire", "m³", 2.0), ("Coffrage bois (pose + dépose)", "m²", 1.2),
      ("Ferraillage (façonnage + pose)", "kg", 0.06), ("Béton : fabrication bétonnière + mise en place", "m³", 3.0),
      ("Maçonnerie d'agglos (maçon + manœuvre)", "m²", 1.6), ("Enduit ciment 3 couches", "m²", 0.8),
      ("Carrelage de sol scellé / collé", "m²", 1.2), ("Peinture intérieure (impression + 2 couches)", "m²", 0.35)]
HIST = {"T1": dict(d=4, pred=[], n=6, nom="Fouilles"), "T2": dict(d=5, pred=["T1"], n=8, nom="Fondations"),
        "T3": dict(d=3, pred=["T1"], n=3, nom="Réseaux enterrés"), "T4": dict(d=3, pred=["T2", "T3"], n=6, nom="Dallage"),
        "T5": dict(d=6, pred=[], n=4, nom="Clôture")}
TAUX = 900


def eff_profile(shift, res, end):
    eff = [0] * end
    for k, t in HIST.items():
        s = res[k]["es"] + shift.get(k, 0)
        for dd in range(s, s + t["d"]):
            eff[dd] += t["n"]
    return eff


def compute():
    R = {}
    R["g_h"] = r2(49.72 * 1.6); R["g_j"] = r2(R["g_h"] / 16); R["g_jr"] = math.ceil(R["g_j"] - 1e-9)
    # Ex1
    R["e1_r_maco"] = r2(2 * 8 / 1.6); R["e1_tu_end"] = r2(8 / 10); R["e1_r_carr"] = r2(8 / 1.2)
    # Ex2
    R["e2_Q"] = r2(101.55 + 38.04); R["e2_h"] = r2(R["e2_Q"] * 1.6)
    R["e2_j"] = r2(R["e2_h"] / (4 * 8)); R["e2_jr"] = math.ceil(R["e2_j"])
    R["e2_n5"] = r2(R["e2_h"] / (5 * 8)); R["e2_n5r"] = math.ceil(R["e2_n5"])
    # Ex3 dalle
    R["e3_hc"] = r2(83.58 * 1.2); R["e3_hf"] = r2(1023.20 * 0.06); R["e3_hb"] = r2(12.79 * 3.0)
    R["e3_h"] = r2(R["e3_hc"] + R["e3_hf"] + R["e3_hb"])
    R["e3_cout"] = r2(R["e3_h"] * TAUX)
    R["e3_bet_h"] = r2(12.79 / 1.8)
    R["e3_prod"] = r2(0.25 * 12 * 0.6)
    # Ex4 histogramme
    res, end, _, _ = pert.solve(HIST)
    R["h_res"], R["h_end"] = res, end
    R["h_eff0"] = eff_profile({}, res, end)
    R["h_peak0"] = max(R["h_eff0"])
    R["h_hj"] = sum(t["d"] * t["n"] for t in HIST.values())
    R["h_h"] = R["h_hj"] * 8
    R["h_moy"] = r2(R["h_hj"] / end)
    best = None
    for s3 in range(0, res["T3"]["mt"] + 1):
        for s5 in range(0, res["T5"]["mt"] + 1):
            e = eff_profile({"T3": s3, "T5": s5}, res, end)
            key = (max(e), sum(abs(e[i] - e[i - 1]) for i in range(1, end)), s3, s5)
            if best is None or key < best[0]:
                best = (key, {"T3": s3, "T5": s5}, e)
    R["h_shift"], R["h_eff1"] = best[1], best[2]
    R["h_peak1"] = max(R["h_eff1"])
    return R


def figures(fd, R):
    out = {}
    res, end = R["h_res"], R["h_end"]
    out["gantt"] = pert.draw_gantt(HIST, res, end, os.path.join(fd, "p2c4_gantt.png"),
                                   labels={k: f"{k} {v['nom']} ({v['n']} pers.)" for k, v in HIST.items()}, w=8.5)
    pert.histogram(HIST, res, end, os.path.join(fd, "p2c4_h0.png"), title="Histogramme au plus tôt")
    out["h0"] = os.path.join(fd, "p2c4_h0.png")
    pert.histogram(HIST, res, end, os.path.join(fd, "p2c4_h1.png"), shift=R["h_shift"], title="Histogramme lissé")
    out["h1"] = os.path.join(fd, "p2c4_h1.png")
    return out


def cours(out, F_, R):
    d = d2("COURS", "Gestion des ressources et rendements", "Cours 4/5 — Main-d'œuvre, matériel, matériaux", SHORT)
    d.box("comp", ["À la fin de ce chapitre, je suis capable de :",
                   "- utiliser un **temps unitaire** et un **rendement** ;",
                   "- calculer la **durée** d'une tâche ou l'**effectif** nécessaire ;",
                   "- estimer le **coût de main-d'œuvre** et la production d'un matériel ;",
                   "- tracer et **lisser** un **histogramme des effectifs**."])
    d.box("prereq", ["- Pack Métré : quantités d'ouvrage.", "- Cours 3 : dates au plus tôt et marges."])
    d.box("info", ["Le planning a besoin de **durées**. Une durée ne se devine pas : elle se calcule à partir de la **quantité** "
                   "(métré), du **temps unitaire** (expérience de l'entreprise) et de l'**effectif** affecté."])

    d.h1("Temps unitaire et rendement")
    d.bullets(["**Temps unitaire (Tu)** : nombre d'**heures d'ouvrier** pour réaliser **une unité** d'ouvrage (h/m², h/m³, h/kg).",
               "**Rendement** : quantité réalisée par unité de temps (m²/h, ou m²/jour pour une équipe). C'est l'**inverse** du Tu.",
               "**Équipe** : groupe d'ouvriers qui travaillent ensemble (ex. 1 maçon + 1 manœuvre = 1 binôme)."])
    d.formula("Heures = Q × Tu        Durée (j) = Heures ÷ (n × h/j)        n = Heures ÷ (Durée × h/j)")
    d.p("Q : quantité ; n : nombre d'ouvriers ; h/j : heures travaillées par jour (souvent 8). Arrondir la durée au **jour supérieur** "
        "(ou à la demi-journée si l'entreprise planifie ainsi).")
    d.table(["Ouvrage", "Unité", "Tu indicatif (h d'ouvrier / unité)"], [[a, u, pf(t)] for a, u, t in TU], [9.4, 2.4, 5.6], align="lcc")
    d.box("warn", ["Ces temps unitaires sont des **ordres de grandeur pédagogiques**. Chaque entreprise doit utiliser **ses propres "
                   "relevés** (journal de chantier). La chaleur, la hauteur, l'accès et la qualification les font varier fortement."])
    d.h2("Exemple : maçonnerie du garage (pack Métré, 49,72 m²)")
    d.calc(f"Heures = 49,72 × 1,6 = {pf(R['g_h'])} h ; avec 1 binôme (2 ouvriers × 8 h = 16 h/j) : {pf(R['g_h'])} ÷ 16 = {pf(R['g_j'])} j")
    d.result(f"Durée = {R['g_jr']} jours")

    d.h1("Le coût de la main-d'œuvre")
    d.formula("Coût MO = Heures × taux horaire moyen chargé")
    d.p("Le **taux horaire chargé** comprend le salaire et les charges (sécurité sociale, congés, transport…). C'est un élément du "
        f"**déboursé sec** (cours d'étude de prix). Dans ce pack on prend **{fri(TAUX)} DJF/h** comme exemple.")

    d.h1("Le matériel")
    d.p("Le matériel a lui aussi un rendement. Exemple : bétonnière de 350 L (≈ 250 L de béton utile par gâchée), cycle de 5 minutes "
        "→ 12 gâchées par heure.")
    d.calc(f"Production pratique = 0,25 m³ × 12 × 0,6 (coefficient d'utilisation) = {pf(R['e3_prod'])} m³/h")
    d.p("Le coefficient d'utilisation (ici 0,6) tient compte des attentes, du chargement, des pauses. Pour couler une dalle **sans "
        "reprise de bétonnage**, la production doit suivre : sinon, commander du **béton prêt à l'emploi (BPE)**.")

    d.h1("L'histogramme des effectifs et le lissage", page_break=True)
    d.p("On additionne, jour par jour, les effectifs des tâches en cours (planning au plus tôt). On obtient l'**histogramme des "
        "effectifs**. Il sert à dimensionner la base vie (cours 2) et à prévoir les recrutements.")
    d.fig(F_["gantt"], 14, "Figure 1 — Planning d'un début de chantier (effectif de chaque tâche entre parenthèses)")
    d.fig(F_["h0"], 14, "Figure 2 — Effectifs au plus tôt")
    d.box("method", ["Un histogramme avec des **pics** est coûteux : ouvriers embauchés pour quelques jours, base vie surdimensionnée.",
                     "**Lisser**, c'est déplacer les tâches **non critiques** dans leur **marge** pour abaisser le pic, sans changer "
                     "la date de fin.",
                     "Règle : un décalage ≤ marge libre ne gêne aucune autre tâche ; ≤ marge totale ne retarde pas la fin."],
          title="✎ MÉTHODE — Lissage")
    d.p("La suite de cet exemple (lissage) est traitée dans l'exercice 4 du TD.")

    d.h1("Les matériaux : approvisionner au bon moment")
    d.bullets(["Quantités = métré + pertes (pack Métré) ; **dates** = planning (on livre quelques jours **avant** la tâche).",
               "Délais de livraison : ciment et agglos (quelques jours), aciers façonnés, menuiseries sur mesure (plusieurs semaines) : "
               "ils deviennent des **tâches** du planning (ex. « commande et livraison menuiseries »).",
               "Stock tampon raisonnable : trop de stock immobilise de l'argent et de la place (PIC) ; pas assez arrête le chantier."])

    d.h1("Fiche de synthèse — Cours 4", number=False, page_break=True)
    d.box("retenir", ["- **Tu** = heures d'ouvrier par unité ; **rendement** = unités par heure (ou par jour d'équipe) = 1 / Tu.",
                      "- **Heures = Q × Tu** ; **Durée = Heures ÷ (n × 8)** ; **n = Heures ÷ (Durée × 8)** ; arrondis au supérieur.",
                      "- Coût MO = heures × taux horaire chargé.",
                      "- Matériel : production pratique = production théorique × coefficient d'utilisation.",
                      "- Histogramme = somme des effectifs jour par jour ; **lissage** = décaler les tâches non critiques dans leur marge.",
                      "- Approvisionnements = quantités du métré + dates du planning + délais de livraison."], title="★ L'ESSENTIEL")
    d.table(["Ouvrage", "Tu (h/unité)", "≈ par jour et par ouvrier (8 h)"],
            [[a, pf(t), f"{pf(8 / t, 1)} {u}"] for a, u, t in TU], [8.6, 3.2, 5.6], align="lcc")
    return d.save(os.path.join(out, "P2-04_Cours_Ressources_et_rendements.docx"))


def td(out, F_, R):
    d = d2("TRAVAUX DIRIGÉS", "TD 4 — Ressources et rendements", "4 exercices progressifs", SHORT, student=True)
    td_consignes(d, ["- Journée de **8 h**. Utiliser les temps unitaires du cours. Taux horaire chargé : 900 DJF/h (exemple)."])
    d.ex("Exercice 1 ★ — Temps unitaire et rendement")
    d.numbered(["Maçonnerie : Tu = 1,6 h/m². Quelle surface un binôme (2 ouvriers) monte-t-il par jour ?",
                "Un enduiseur réalise 10 m² par jour. Quel est son temps unitaire ?",
                "Carrelage : Tu = 1,2 h/m². Quelle surface un carreleur pose-t-il par jour ?"])
    d.lines(4)
    d.ex("Exercice 2 ★★ — Durée et effectif : maçonnerie du fil rouge")
    d.p("Le fil rouge (pack Métré) compte **101,55 m²** d'agglos 20 et **38,04 m²** d'agglos 15 (même Tu = 1,6 h/m²).")
    d.numbered(["Calculer le nombre total d'heures.", "Durée avec **2 binômes** (4 ouvriers) ?",
                "Le client veut que les murs soient finis en **5 jours**. Combien d'ouvriers faut-il ?"])
    d.lines(5)
    d.ex("Exercice 3 ★★ — Main-d'œuvre et matériel pour une dalle")
    d.p("Dalle pleine du fil rouge : béton **12,79 m³** ; coffrage **83,58 m²** ; acier mis en œuvre **1 023,20 kg**.")
    d.numbered(["Calculer les heures de coffrage, de ferraillage et de béton, puis le total.",
                "Calculer le coût de main-d'œuvre.",
                "Avec une bétonnière produisant 1,8 m³/h, combien d'heures faut-il pour couler la dalle ? "
                "Est-ce compatible avec une journée de 8 h ? Que conseiller ?"])
    d.lines(5)
    d.ex("Exercice 4 ★★★ — Histogramme et lissage")
    d.p("On donne le début de planning suivant :")
    d.table(["Tâche", "Durée (j)", "Effectif", "Antécédents"],
            [[f"{k} {v['nom']}", str(v["d"]), str(v["n"]), ", ".join(v["pred"]) or "—"] for k, v in HIST.items()],
            [6.0, 3.2, 3.2, 5.0], align="lccc")
    d.numbered(["Calculer les dates au plus tôt, la durée et les marges totales.",
                "Tracer l'histogramme des effectifs au plus tôt. Quel est le pic ?",
                "Calculer le nombre total de jours-ouvriers, d'heures et l'effectif moyen.",
                "Proposer un décalage des tâches non critiques qui abaisse le pic sans retarder la fin. Nouveau pic ?"])
    d.lines(7)
    return d.save(os.path.join(out, "P2-04_TD_Ressources_et_rendements.docx"))


def corrige(out, F_, R):
    d = d2("CORRIGÉ", "Corrigé TD 4 — Ressources et rendements", "Corrigé détaillé", SHORT)
    corr_intro(d, "TD 4")
    d.ex("Exercice 1")
    d.step("1.", f"2 ouvriers × 8 h = 16 h ; 16 ÷ 1,6 = **{pf(R['e1_r_maco'])} m²/jour**")
    d.step("2.", f"Tu = 8 h ÷ 10 m² = **{pf(R['e1_tu_end'])} h/m²**")
    d.step("3.", f"8 ÷ 1,2 = **{pf(R['e1_r_carr'])} m²/jour**")
    d.ex("Exercice 2")
    d.step("1.", f"Q = 101,55 + 38,04 = {pf(R['e2_Q'])} m² ; heures = {pf(R['e2_Q'])} × 1,6 = **{pf(R['e2_h'])} h**")
    d.step("2.", f"{pf(R['e2_h'])} ÷ (4 × 8) = {pf(R['e2_j'])} → **{R['e2_jr']} jours**")
    d.step("3.", f"n = {pf(R['e2_h'])} ÷ (5 × 8) = {pf(R['e2_n5'])} → **{R['e2_n5r']} ouvriers** (3 binômes)")
    d.ex("Exercice 3")
    d.step("1.", f"Coffrage 83,58 × 1,2 = {pf(R['e3_hc'])} h ; ferraillage 1 023,20 × 0,06 = {pf(R['e3_hf'])} h ; "
                 f"béton 12,79 × 3,0 = {pf(R['e3_hb'])} h")
    d.result(f"Total = {pf(R['e3_h'])} h")
    d.step("2.", f"{pf(R['e3_h'])} × 900")
    d.result(f"Coût MO ≈ {fri(R['e3_cout'])} DJF")
    d.step("3.", f"12,79 ÷ 1,8 = {pf(R['e3_bet_h'])} h : juste en dessous de 8 h, **sans aucune marge** (panne, retard de livraison "
                 "de sable…). Une dalle se coule **sans interruption**. Conseil : commencer très tôt (chaleur), prévoir une 2ᵉ "
                 "bétonnière en secours, ou commander du **BPE** (3 toupies de 6 m³, voir pack Métré).")
    d.ex("Exercice 4")
    res = R["h_res"]
    d.step("1.", " ; ".join(f"{k} : {res[k]['es']} → {res[k]['ef']} (MT {res[k]['mt']})" for k in HIST) +
           f". Durée : **{R['h_end']} jours**. Critiques : T1, T2, T4.")
    d.fig(F_["h0"], 14)
    d.step("2.", "Effectifs par jour : " + " ; ".join(f"j{i} = {v}" for i, v in enumerate(R["h_eff0"])))
    d.result(f"Pic = {R['h_peak0']} personnes (jours 4 et 5 : T2 + T3 + T5)")
    d.step("3.", f"Jours-ouvriers = Σ (durée × effectif) = 4×6 + 5×8 + 3×3 + 3×6 + 6×4 = {R['h_hj']} ; heures = {R['h_hj']} × 8 = "
                 f"{fri(R['h_h'])} h ; effectif moyen = {R['h_hj']} ÷ {R['h_end']} = {pf(R['h_moy'])} personnes")
    sh = R["h_shift"]
    d.step("4.", f"Décaler T3 de {sh['T3']} jour(s) et T5 de {sh['T5']} jour(s) (dans leurs marges totales : T3 = 2 j, T5 = 6 j).")
    d.fig(F_["h1"], 14)
    d.calc("Effectifs : " + " ; ".join(f"j{i} = {v}" for i, v in enumerate(R["h_eff1"])))
    d.result(f"Nouveau pic = {R['h_peak1']} personnes au lieu de {R['h_peak0']}, fin inchangée (jour {R['h_end']})")
    avant_projet_note(d)
    return d.save(os.path.join(out, "P2-04_Corrige_TD_Ressources_et_rendements.docx"))


def build(out, fd):
    R = compute()
    F_ = figures(fd, R)
    return [cours(out, F_, R), td(out, F_, R), corrige(out, F_, R)], R
