# -*- coding: utf-8 -*-
"""Pack 2 — Étude de cas complète : villa R+1 (sujet + corrigé)."""
import os, math, datetime as dt
import matplotlib.pyplot as plt
import figs as F
import pert
from lib import pf, r2, fri
from common import d2, avant_projet_note
from p2_c2 import pic
from p2_c3 import workdays_end

SHORT = "Chantier — Étude de cas villa R+1"
# code: (nom, Q, unité, Tu, n, pred, forfait_j)
T = {
    "A": ("Installation de chantier", None, "", None, 4, [], 5),
    "B": ("Terrassements (fouilles)", 85, "m³", 2.0, 6, ["A"], None),
    "C": ("Fondations BA (global)", 22, "m³", 12.0, 8, ["B"], None),
    "D": ("Réseaux enterrés", None, "", None, 3, ["B"], 4),
    "E": ("Soubassement + dallage RDC", 120, "m²", 1.2, 6, ["C", "D"], None),
    "F": ("Poteaux + maçonnerie RDC", 190, "m²", 1.6, 8, ["E"], None),
    "G": ("Poutres + dalle haute RDC", 26, "m³", 14.0, 10, ["F"], None),
    "H": ("Poteaux + maçonnerie étage", 175, "m²", 1.6, 8, ["G"], None),
    "I": ("Dalle terrasse", 24, "m³", 14.0, 10, ["H"], None),
    "J": ("Étanchéité terrasse", 130, "m²", 0.5, 3, ["I"], None),
    "K": ("Plomberie + électricité (encastrés)", None, "", None, 4, ["H"], 10),
    "L": ("Enduits intérieurs et extérieurs", 900, "m²", 0.8, 8, ["I", "K"], None),
    "M": ("Menuiseries (pose)", None, "", None, 3, ["L"], 4),
    "N": ("Carrelage + faïence", 260, "m²", 1.2, 6, ["L"], None),
    "O": ("Peinture", 1000, "m²", 0.35, 6, ["M", "N", "J"], None),
    "P": ("Nettoyage + réception", None, "", None, 4, ["O"], 2),
}
START = dt.date(2027, 1, 2)
TAUX = 900


def compute():
    R = {"h": {}, "dur": {}}
    for k, (nom, Q, u, tu, n, pred, fj) in T.items():
        if Q is None:
            R["dur"][k] = fj
        else:
            h = r2(Q * tu)
            R["h"][k] = h
            R["dur"][k] = math.ceil(r2(h / (n * 8)) - 1e-9)
    R["tasks"] = {k: dict(d=R["dur"][k], pred=T[k][5], n=T[k][4], nom=T[k][0]) for k in T}
    R["res"], R["end"], R["order"], R["succ"] = pert.solve(R["tasks"])
    R["crit"] = [k for k in R["order"] if R["res"][k]["mt"] == 0]
    eff = [0] * R["end"]
    for k, t in R["tasks"].items():
        for dd in range(R["res"][k]["es"], R["res"][k]["ef"]):
            eff[dd] += t["n"]
    R["eff"] = eff; R["peak"] = max(eff)
    R["peak_days"] = [i for i, v in enumerate(eff) if v == R["peak"]]
    R["hj"] = sum(t["d"] * t["n"] for t in R["tasks"].values())
    R["heures"] = R["hj"] * 8
    R["cout"] = r2(R["heures"] * TAUX)
    R["fin"] = workdays_end(START, R["end"])
    R["semaines"] = R["end"] // 6; R["reste"] = R["end"] % 6
    n = R["peak"]
    R["wc"] = math.ceil(n / 20); R["lav"] = math.ceil(n / 10)
    R["vest"] = r2(n * 1.0); R["refe"] = r2(n * 1.5)
    R["bung"] = math.ceil(R["vest"] / 14.4) + math.ceil(R["refe"] / 14.4) + 1
    R["eau"] = n * 5
    return R


def figures(fd, R):
    out = {}
    rows = {k: 0 for k in T}; rows.update({"D": -1, "K": 1, "J": -1, "M": 1})
    out["net"] = pert.draw_network(R["tasks"], R["res"], os.path.join(fd, "p2cas_net.png"), w=11, h=3.6, rows=rows)
    out["gantt"] = pert.draw_gantt(R["tasks"], R["res"], R["end"], os.path.join(fd, "p2cas_gantt.png"),
                                   labels={k: f"{k} {v[0]}" for k, v in T.items()}, w=10)
    pert.histogram(R["tasks"], R["res"], R["end"], os.path.join(fd, "p2cas_hist.png"), w=10)
    out["hist"] = os.path.join(fd, "p2cas_hist.png")
    # plan villa (RDC schématique)
    fig, ax = F.new(6.5, 5.4)
    rooms = [(0.2, 0.2, 5.6, 5.4, "Séjour"), (6.0, 0.2, 5.8, 3.4, "Cuisine"), (6.0, 3.8, 2.8, 2.0, "WC / SdE"),
             (9.0, 3.8, 2.8, 2.0, "Escalier"), (0.2, 5.8, 5.6, 4.0, "Chambre 1"), (6.0, 6.0, 5.8, 3.8, "Chambre 2")]
    F.plan(ax, (0, 0, 12, 10), 0.2, rooms, [(2.4, 0, 1.0, 0.2, "P"), (8.0, 0, 1.4, 0.2, "F"), (0, 2.0, 0.2, 1.4, "F"),
                                             (0, 7.0, 0.2, 1.4, "F"), (11.8, 7.0, 0.2, 1.4, "F")])
    F.dim(ax, 0, 10, 12, 10, "12,00", off=0.7); F.dim(ax, 12, 0, 12, 10, "10,00", off=-0.7)
    F.text(ax, 6, -1.0, "Villa R+1 — plan schématique du RDC (étage identique en emprise)", size=8)
    ax.set_xlim(-1.5, 13.6); ax.set_ylim(-1.5, 11.4)
    out["plan"] = F.save(fig, os.path.join(fd, "p2cas_plan.png"))
    fig, ax = plt.subplots(figsize=(6.5, 6))
    pic(ax, labels=False, grue=False)
    for k in range(0, 31, 5):
        ax.plot([k, k], [0, 24], color="#ddd", lw=0.4, zorder=0)
    ax.set_xlim(-3, 33); ax.set_ylim(-7, 27)
    out["vierge"] = F.save(fig, os.path.join(fd, "p2cas_vierge.png"))
    fig, ax = plt.subplots(figsize=(7, 6.2))
    pic(ax)
    ax.set_xlim(-3, 33); ax.set_ylim(-6.5, 27)
    out["pic"] = F.save(fig, os.path.join(fd, "p2cas_pic.png"))
    return out


def sujet(out, F_, R):
    d = d2("ÉTUDE DE CAS", "Étude de cas — Préparer le chantier d'une villa R+1", "Synthèse des 5 cours — durée conseillée 6 à 8 h (en plusieurs séances)",
           SHORT, student=True)
    d.box("info", ["M. et Mme Ali font construire une **villa R+1** (12,00 × 10,00 m d'emprise) sur une parcelle de **30 × 24 m** "
                   "en bord de rue. L'architecte (maître d'œuvre) a fait le métré. Votre entreprise a gagné le marché "
                   "(prix unitaires) ; vous êtes l'**assistant du conducteur de travaux** et vous préparez le chantier."],
          title="ℹ — Situation")
    d.fig(F_["plan"], 10, "Plan schématique du RDC")
    d.box("data", ["- Journée de **8 h**, **6 jours par semaine** (repos le vendredi), sans jour férié. Démarrage : **samedi 02/01/2027**.",
                   "- Temps unitaires et effectifs donnés ci-dessous (valeurs de l'entreprise). Taux horaire chargé : 900 DJF/h (exemple).",
                   "- Ratios base vie : cours 2. Les durées calculées sont arrondies au **jour supérieur**."])
    d.table(["Code", "Tâche", "Quantité", "Tu (h/u)", "Effectif", "Antécédents", "Durée (j)"],
            [[k, v[0], (f"{fri(v[1])} {v[2]}" if v[1] else "forfait"), (pf(v[3]) if v[3] else "—"), str(v[4]),
              ", ".join(v[5]) or "—", ("" if v[1] else str(v[6]))] for k, v in T.items()],
            [1.2, 5.6, 2.2, 1.8, 1.7, 2.4, 2.5], size=9, align="clcccccc")
    d.ex("Partie 1 — Acteurs et documents (cours 1)")
    d.numbered(["Qui est le MOA ? le MOE ? Qui rédige le PPSPS ?",
                "Dans quelle pièce du marché trouver : le dosage du béton ; le prix du m² d'enduit ; le délai ; la retenue de garantie ?",
                "Le marché est à **prix unitaires**. Que se passe-t-il si l'on exécute 950 m² d'enduit au lieu de 900 m² ?"])
    d.lines(4)
    d.ex("Partie 2 — Durées (cours 4)")
    d.numbered(["Calculer les heures et la durée de chaque tâche non forfaitaire. Compléter la dernière colonne du tableau.",
                "Pourquoi utilise-t-on pour C, G et I un temps unitaire « global » ? Quelle est la limite de cette méthode ?"])
    d.lines(5)
    d.ex("Partie 3 — Réseau, dates et chemin critique (cours 3)")
    d.numbered(["Déterminer les niveaux et tracer le réseau.", "Calculer DTO, FTO, DTA, FTA, marges totales et libres.",
                "Donner la durée du chantier et le chemin critique.",
                "Calculer la date de fin du chantier dans le calendrier.",
                "Les plombiers-électriciens (K) annoncent 3 jours de retard. Conséquence ? Et si c'est l'étanchéité (J) ?"])
    d.lines(6)
    d.ex("Partie 4 — Gantt, effectifs et base vie (cours 2 et 4)")
    d.numbered(["Tracer le Gantt au plus tôt.", "Tracer l'histogramme des effectifs. Quel est le pic et quand ?",
                "Calculer le nombre total de jours-ouvriers, d'heures et le coût de main-d'œuvre prévisionnel.",
                "Dimensionner la base vie (WC, lavabos, vestiaire, réfectoire, bungalows, eau)."])
    d.lines(6)
    d.ex("Partie 5 — Plan d'installation de chantier (cours 2)")
    d.p("Sur le plan de masse ci-dessous (la villa est au centre ; la rue est au sud), dessiner le PIC de la phase **gros œuvre** : "
        "accès et piste, engin de levage et rayon, stockages, aire de ferraillage, bétonnière, base vie, déchets, réseaux, légende.")
    d.fig(F_["vierge"], 10.5, "Plan de masse (quadrillage 5 m)")
    d.ex("Partie 6 — Sécurité et qualité (cours 5)")
    d.numbered(["Pour les tâches B, G et L, citer un risque majeur et la mesure collective associée.",
                "Citer deux **points d'arrêt** qualité de ce chantier et le contrôle à faire.",
                "Il fait 40 °C à 13 h en juillet : quelles mesures d'organisation prendre ?"])
    d.lines(6)
    return d.save(os.path.join(out, "P2-06_Etude_de_cas_Villa_R+1.docx"))


def corrige(out, F_, R):
    d = d2("CORRIGÉ", "Corrigé — Étude de cas villa R+1", "Corrigé détaillé et commenté", SHORT)
    res = R["res"]
    d.ex("Partie 1 — Acteurs et documents")
    d.step("1.", "MOA : **M. et Mme Ali** (ils commandent et paient). MOE : **l'architecte**. PPSPS : **chaque entreprise** "
                 "(ici la nôtre, et chaque sous-traitant).")
    d.step("2.", "Dosage : **CCTP** ; prix du m² d'enduit : **BPU** ; délai : **acte d'engagement** (et CCAP) ; retenue de garantie : **CCAP**.")
    d.step("3.", "Prix unitaires : on paie la quantité **réellement exécutée et constatée** (attachement) : 950 m² × PU du BPU. "
                 "L'écart doit être justifié (plans, métré contradictoire).")
    d.ex("Partie 2 — Durées")
    rows = []
    for k, v in T.items():
        if v[1]:
            rows.append([k, v[0], f"{fri(v[1])} × {pf(v[3])} = {pf(R['h'][k])} h", f"{pf(R['h'][k])} ÷ ({v[4]} × 8) = {pf(R['h'][k]/(v[4]*8))}",
                         f"**{R['dur'][k]}**"])
        else:
            rows.append([k, v[0], "forfait", "—", f"**{R['dur'][k]}**"])
    d.table(["Code", "Tâche", "Heures = Q × Tu", "Durée = h ÷ (n × 8)", "Durée (j)"], rows, [1.2, 5.2, 4.4, 4.4, 2.2], size=9,
            align="clccc")
    d.step("Question 2.", "Pour le béton armé, coffrage, ferraillage et bétonnage s'enchaînent avec la même équipe : un Tu global "
                          "(h/m³) simplifie. Limite : il dépend beaucoup du type d'ouvrage (poteaux très coffrés ou dalle simple) ; "
                          "pour un planning détaillé, on sépare coffrage (m²), acier (kg) et béton (m³).")
    d.ex("Partie 3 — Réseau, dates, chemin critique")
    d.fig(F_["net"], 17, "Réseau (rouge = chemin critique)")
    rows = [[k, str(R["dur"][k]), str(res[k]["es"]), str(res[k]["ef"]), str(res[k]["ls"]), str(res[k]["lf"]), str(res[k]["mt"]),
             str(res[k]["ml"])] for k in T]
    d.table(["Tâche", "d", "DTO", "FTO", "DTA", "FTA", "MT", "ML"], rows, [2.0, 1.6, 2.0, 2.0, 2.0, 2.0, 1.8, 1.8], size=9, align="c" * 8)
    d.result(f"Durée : {R['end']} jours ouvrés — chemin critique : {' – '.join(R['crit'])}")
    d.p(f"Remarque : après H, la branche K (10 j) est plus longue que la branche I (5 j) : ce sont les **réseaux encastrés** qui "
        f"pilotent le début des enduits. J a {res['J']['mt']} jours de marge, M en a {res['M']['mt']}, D en a {res['D']['mt']}.", size=10)
    d.step("4.", f"{R['end']} jours = {R['semaines']} semaines de 6 jours + {R['reste']} jours, à partir du samedi 02/01/2027 "
                 "(vendredis non travaillés).")
    jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
    d.result(f"Fin du chantier : {jours[R['fin'].weekday()]} {R['fin'].strftime('%d/%m/%Y')} (le soir)")
    d.step("5.", f"K est critique (MT = {res['K']['mt']}) : 3 jours de retard sur K = **3 jours de retard sur le chantier**. "
                 f"J a une marge totale de {res['J']['mt']} jours : 3 jours de retard ne changent pas la fin.")
    d.ex("Partie 4 — Gantt, effectifs, base vie")
    d.fig(F_["gantt"], 16.5, "Gantt au plus tôt")
    d.fig(F_["hist"], 16.5, "Histogramme des effectifs au plus tôt")
    d.step("2.", f"Pic = **{R['peak']} personnes**, les jours {', '.join(str(x) for x in R['peak_days'])} (tâches en parallèle "
                 "à ces dates, voir Gantt).")
    d.step("3.", f"Jours-ouvriers = Σ (d × n) = {R['hj']} ; heures = {R['hj']} × 8 = {fri(R['heures'])} h ; "
                 f"coût = {fri(R['heures'])} × 900 = **{fri(R['cout'])} DJF** (estimation).")
    d.step("4.", f"Base vie pour {R['peak']} personnes : WC {R['wc']} ; lavabos {R['lav']} ; vestiaire {pf(R['vest'])} m² ; "
                 f"réfectoire {pf(R['refe'])} m² ; bungalows : {math.ceil(R['vest']/14.4)} (vestiaire) + {math.ceil(R['refe']/14.4)} "
                 f"(réfectoire) + 1 (bureau) = **{R['bung']}** ; eau fraîche ≥ {R['eau']} L/jour.")
    d.ex("Partie 5 — PIC (exemple de solution)")
    d.fig(F_["pic"], 11, "Exemple de PIC phase gros œuvre")
    d.p("1 base vie près du portail, à l'ombre ; 2 agglos ; 3 ferraillage ; 4 bétonnière et granulats ; 5 déchets ; 6 ciment à "
        "l'abri ; G grue au plus près du bâtiment et des stockages lourds. À vérifier : rayon et charges (cours 2, exercice 4), "
        "aire de retournement des camions, cheminement piétons séparé, coffret électrique, extincteurs, affichage.", size=10)
    d.ex("Partie 6 — Sécurité et qualité")
    d.table(["Tâche", "Risque majeur", "Mesure collective"], [
        ["B Terrassements", "ensevelissement, engins", "talutage/blindage au-delà de 1,30 m, balisage, séparation piétons/engins"],
        ["G Dalle haute RDC", "chute de hauteur, effondrement d'étaiement", "garde-corps en rive, trémies couvertes, étaiement vérifié"],
        ["L Enduits", "chute depuis l'échafaudage", "échafaudage conforme avec garde-corps et plinthes, monté par du personnel formé"]],
        [3.6, 5.2, 8.6], size=9)
    d.step("2.", "Points d'arrêt : **réception des fonds de fouille** avant béton de propreté ; **réception des armatures** "
                 "(diamètres, espacements, enrobages) avant chaque bétonnage ; **essai d'étanchéité** (mise en eau) de la terrasse "
                 "avant protection.")
    d.step("3.", "Décaler les horaires (début très tôt, pause aux heures chaudes), eau fraîche et ombre, rotation des postes "
                 "exposés, pas de bétonnage en pleine chaleur (cure renforcée), surveillance mutuelle des signes de coup de chaleur.")
    avant_projet_note(d)
    return d.save(os.path.join(out, "P2-06_Corrige_Etude_de_cas_Villa_R+1.docx"))


def build(out, fd):
    R = compute()
    F_ = figures(fd, R)
    return [sujet(out, F_, R), corrige(out, F_, R)], R
