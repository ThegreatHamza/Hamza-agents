# -*- coding: utf-8 -*-
"""Génère Planning_maison_r1_2apparts.xlsx : rendements (durées calculées à partir des quantités du DQE),
planning (dates par WORKDAY.INTL, vendredi non travaillé), Gantt (mise en forme conditionnelle), ressources."""
import datetime as dt
import math
import os
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DOSSIER)
import geometrie as G  # noqa: E402
import generer_dqe as DQE  # noqa: E402  (régénère aussi le DQE, identique)

SORTIE = os.path.join(DOSSIER, "Planning_maison_r1_2apparts.xlsx")
Q = DQE.QTE_PY
DEBUT = dt.date(2027, 1, 3)        # date de démarrage (paramètre, À CONFIRMER)
WEEKEND = "0000100"                # lundi..dimanche : seul le vendredi est chômé


def maconnerie(niveau):
    s = 0.0
    for r in G.metre_murs(niveau):
        s += r["L"] * r["h"]
    for o in G.ouvertures(niveau):
        s -= G.largeur(o) * o["h"]
    return round(s, 2)


MAC_RDC, MAC_R1 = maconnerie("RDC"), maconnerie("R+1")
N_MEN = sum(Q[c] for c in Q if c.startswith("08.") and c != f"08.{len(G.D['menuiseries']) + 1}")

# tâche : (n°, libellé, lot, quantité, unité, rendement/j/équipe, équipes, durée forfait, prédécesseurs, décalage,
#          ressources, base)
T = [
    (1, "Démarrage du chantier (ordre de service)", "00", None, "", None, None, 0, [], 0, "-", "Jalon"),
    (2, "Installation de chantier, implantation, piquetage", "00", None, "ens", None, None, 5, [1], 0,
     "Chef de chantier + géomètre + 4 manœuvres", "Forfait"),
    (3, "Décapage, fouilles en puits et en rigole, déblai", "01", Q["01.2"] + Q["01.3"] + Q["01.4"], "m³", 15, 1,
     None, [2], 0, "Équipe terrassement : 6 manœuvres (+ mini-pelle conseillée)", "Articles 01.2 + 01.3 + 01.4"),
    (4, "Béton de propreté, semelles isolées et amorces de poteaux", "02", Q["02.2"] + Q["02.3"], "m³", 2.0, 1,
     None, [3], 0, "Équipe BA : 1 chef + 2 ferrailleurs + 2 coffreurs + 4 manœuvres", "Articles 02.2 + 02.3"),
    (5, "Longrines, semelles filantes, soubassement", "02", Q["02.4"] + Q["02.5"], "m³", 1.0, 1, None, [4], 0,
     "Équipe BA", "Articles 02.4 + 02.5"),
    (6, "Remblai, anti-termites, hérisson et dallage BA", "02", Q["02.8"], "m²", 20, 1, None, [5], 2,
     "Équipe BA + 4 manœuvres", "Article 02.8 (décalage : 2 j de durcissement)"),
    (7, "Poteaux du RDC (coffrage, ferraillage, coulage)", "03", Q["03.1"], "m³", 0.5, 1, None, [5], 0,
     "Équipe BA", "Article 03.1"),
    (8, "Maçonnerie d'agglos du RDC", "04", MAC_RDC, "m²", 9, 2, None, [6, 7], 0,
     "2 équipes maçons (1 maçon + 1 aide chacune)", "Murs RDC nets (04.1 à 04.3, part RDC)"),
    (9, "Poutres et plancher haut RDC 16+4 (étaiement, coulage)", "03", Q["03.7"], "m²", 8, 1, None, [8], 0,
     "Équipe BA + 4 manœuvres (bétonnière, vibreur)", "Article 03.7"),
    (10, "Escalier extérieur : poteaux PE, paillasse, palier", "03",
     Q["03.3"] + Q["03.6"] + Q["03.9"] + Q["03.10"], "m³", 0.3, 1, None, [9], 0, "Équipe BA (2e équipe coffreurs)",
     "Articles 03.3 + 03.6 + 03.9 + 03.10"),
    (11, "Poteaux du R+1", "03", Q["03.2"], "m³", 0.5, 1, None, [9], 7, "Équipe BA",
     "Article 03.2 (décalage : 7 j de durcissement du plancher)"),
    (12, "Maçonnerie d'agglos du R+1", "04", MAC_R1, "m²", 9, 2, None, [11], 0, "2 équipes maçons",
     "Murs R+1 nets (04.1 à 04.3, part R+1)"),
    (13, "Poutres et plancher terrasse 16+4 (chevêtres courette)", "03", Q["03.8"], "m²", 8, 1, None, [12], 0,
     "Équipe BA + 4 manœuvres", "Article 03.8"),
    (14, "Acrotères et costières", "03", Q["03.11"], "m³", 1.0, 1, None, [13], 3, "Équipe BA",
     "Article 03.11"),
    (15, "Fin du gros œuvre", "03", None, "", None, None, 0, [10, 14], 0, "-", "Jalon"),
    (16, "Forme de pente, étanchéité, protection, EP", "05", Q["05.2"], "m²", 20, 1, None, [15], 10,
     "Équipe étancheur (2 compagnons + 2 aides)", "Article 05.2 (décalage : séchage de la dalle)"),
    (17, "Réseaux encastrés plomberie et électricité (saignées, fourreaux)", "09-10", 3, "logement", 0.25, 2, None,
     [12], 0, "1 plombier + 1 électricien + 2 aides", "3 logements × 4 j / équipe"),
    (18, "Enduits intérieurs murs et plafonds", "06", Q["06.2"] + Q["06.3"], "m²", 15, 3, None, [17, 13], 0,
     "3 équipes enduiseurs (1 maçon + 1 aide)", "Articles 06.2 + 06.3"),
    (19, "Enduits extérieurs (échafaudage)", "06", Q["06.1"], "m²", 12, 2, None, [15], 0,
     "2 équipes enduiseurs + échafaudage", "Article 06.1"),
    (20, "Chapes, carrelage des sols et plinthes", "07", Q["07.1"], "m²", 10, 2, None, [18], 0,
     "2 carreleurs + 2 aides", "Article 07.1"),
    (21, "Faïence murale et revêtement de l'escalier", "07", Q["07.3"] + Q["07.4"], "m²", 8, 1, None, [20], 0,
     "1 carreleur + 1 aide", "Articles 07.3 + 07.4"),
    (22, "Pose des menuiseries, grilles et garde-corps", "08", N_MEN, "U", 4, 1, None, [18], 0,
     "Menuisier alu + serrurier + 2 aides", "Articles 08.1 à 08.13"),
    (23, "Peinture intérieure et extérieure", "11", Q["11.1"] + Q["11.2"] + Q["11.3"], "m²", 35, 2, None,
     [21, 22, 19], 0, "2 équipes peintres (2 compagnons chacune)", "Articles 11.1 + 11.2 + 11.3"),
    (24, "Appareillages sanitaires et électriques, chauffe-eau, réservoirs, essais", "09-10", 3, "logement", 0.5, 2,
     None, [23, 16], 0, "1 plombier + 1 électricien + 2 aides", "3 logements × 2 j / équipe"),
    (25, "VRD : fosse septique, puisard, regards, réseaux, trottoir", "12", None, "ens", None, None, 12, [6], 0,
     "1 maçon + 3 manœuvres", "Forfait (en temps masqué)"),
    (26, "Nettoyage, levée des réserves, dossier des ouvrages exécutés", "12", None, "ens", None, None, 4, [24, 25],
     0, "4 manœuvres + chef de chantier", "Forfait"),
    (27, "Réception des travaux", "12", None, "", None, None, 0, [26], 0, "Maître d'ouvrage + BET", "Jalon"),
]


# ---------------------------------------------------------------- ordonnancement Python (contrôle)
def ouvre(d):
    return d.weekday() != 4  # vendredi


def workday(d, n):
    pas = 1 if n >= 0 else -1
    k = abs(n)
    while k:
        d += dt.timedelta(days=pas)
        if ouvre(d):
            k -= 1
    return d


DUREE = {}
for t in T:
    n, lib, lot, qte, u, rdt, eq, forfait, pred, dec, res, base = t
    DUREE[n] = forfait if forfait is not None else math.ceil(round(qte / (rdt * eq), 6))
DEB, FIN = {}, {}
for t in T:
    n, pred, dec = t[0], t[8], t[9]
    if not pred:
        d0 = workday(DEBUT - dt.timedelta(days=1), 1)
        DEB[n] = d0
    else:
        m = max(FIN[p] for p in pred)
        DEB[n] = m if DUREE[n] == 0 else workday(m, 1 + dec)
    FIN[n] = DEB[n] if DUREE[n] == 0 else workday(DEB[n], DUREE[n] - 1)
FIN_CHANTIER = FIN[27]
JOURS_OUVRES = sum(1 for i in range((FIN_CHANTIER - DEBUT).days + 1) if ouvre(DEBUT + dt.timedelta(days=i)))
SEMAINES = math.ceil(((FIN_CHANTIER - DEBUT).days + 1) / 7)

# ---------------------------------------------------------------- Excel
FONT = "Arial"
BLEU = PatternFill("solid", fgColor="1F4E78")
BLEU_C = PatternFill("solid", fgColor="DDEBF7")
JAUNE = PatternFill("solid", fgColor="FFFF00")
GRIS = PatternFill("solid", fgColor="F2F2F2")
fin = Side(style="thin", color="808080")
BORD = Border(left=fin, right=fin, top=fin, bottom=fin)
AL_G = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
F_DATE = "dd/mm/yyyy"


def st(c, gras=False, fond=None, fmt=None, al=AL_C, coul=None, taille=10):
    c.font = Font(name=FONT, bold=gras, color=coul, size=taille)
    c.border = BORD
    if fond:
        c.fill = fond
    if fmt:
        c.number_format = fmt
    c.alignment = al


def page(ws, paysage=True, titres=None):
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "landscape" if paysage else "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    if titres:
        ws.print_title_rows = titres
    ws.oddFooter.center.text = "Page &P / &N"
    ws.oddFooter.left.text = "Maison R+1 - 2 appartements F2 - Planning prévisionnel"


wb = Workbook()
wp = wb.active
wp.title = "Planning"
wg = wb.create_sheet("Gantt")
wr = wb.create_sheet("Rendements")
wres = wb.create_sheet("Ressources")

# ---------------------------------------------------------------- Rendements
ws = wr
cols = ["N°", "Tâche", "Base de calcul (DQE)", "Quantité", "Unité", "Rendement (unité / jour / équipe)",
        "Nb d'équipes", "Durée calculée (j ouvrés)"]
wid = [6, 50, 40, 12, 9, 16, 10, 14]
for i, (c, w) in enumerate(zip(cols, wid), start=1):
    wr.column_dimensions[get_column_letter(i)].width = w
    st(ws.cell(row=3, column=i, value=c), gras=True, fond=BLEU, coul="FFFFFF")
ws["A1"] = "RENDEMENTS ET DURÉES - quantités issues du DQE (DQE_maison_r1_2apparts.xlsx)"
ws["A1"].font = Font(name=FONT, bold=True, size=13, color="1F4E78")
ws.row_dimensions[3].height = 42
LIGNE_DUREE = {}
r = 4
for t in T:
    n, lib, lot, qte, u, rdt, eq, forfait, pred, dec, res, base = t
    vals = [n, lib, base, round(qte, 2) if qte is not None else None, u, rdt, eq]
    for j, v in enumerate(vals, start=1):
        st(ws.cell(row=r, column=j, value=v), al=AL_G if j in (2, 3) else AL_C,
           fmt="#,##0.00" if j == 4 else None)
    if forfait is not None:
        ws.cell(row=r, column=8, value=forfait)
    else:
        ws.cell(row=r, column=8, value=f"=ROUNDUP(D{r}/(F{r}*G{r}),0)")
        ws.cell(row=r, column=6).fill = JAUNE
    st(ws.cell(row=r, column=8), gras=True)
    LIGNE_DUREE[n] = r
    r += 1
r += 1
for txt in ["Rendements moyens retenus (équipe type Djibouti, chaleur : horaires 6 h - 13 h en saison chaude) :",
            "- terrassement manuel : 15 m³/j pour 6 manœuvres ; béton armé fondations : 1 à 2 m³/j/équipe "
            "(coffrage + ferraillage + coulage) ;",
            "- poteaux : 0,5 m³/j ; plancher corps creux : 8 m²/j/équipe y compris poutres ; escalier : 0,3 m³/j ;",
            "- maçonnerie d'agglos : 9 m²/j par équipe (1 maçon + 1 aide), dans la fourchette 8 à 10 m²/j ;",
            "- enduits : 12 à 15 m²/j/équipe ; carrelage : 10 m²/j ; faïence : 8 m²/j ; peinture : 35 m²/j/équipe ;",
            "- étanchéité : 20 m²/j/équipe (forme de pente comprise) ; menuiseries : 4 unités/j.",
            "Cellules jaunes : rendements modifiables - les durées et les dates se recalculent automatiquement."]:
    ws.cell(row=r, column=2, value=txt).font = Font(name=FONT, size=9, italic=True)
    r += 1
ws.freeze_panes = "C4"
page(ws, titres="3:3")

# ---------------------------------------------------------------- Planning
ws = wp
ws["A1"] = "PLANNING PRÉVISIONNEL DES TRAVAUX - Maison R+1 (RDC + 2 appartements F2) - Djibouti"
ws["A1"].font = Font(name=FONT, bold=True, size=13, color="1F4E78")
ws["A2"] = "Date de démarrage (paramètre - À CONFIRMER) :"
ws["A2"].font = Font(name=FONT, bold=True)
ws["E2"] = DEBUT
st(ws["E2"], gras=True, fond=JAUNE, fmt=F_DATE)
ws["F2"] = "Week-end : vendredi (code WORKDAY.INTL « 0000100 »)"
ws["F2"].font = Font(name=FONT, italic=True, size=9)
ws["H2"] = WEEKEND
ws["H2"].font = Font(name=FONT, size=9, color="808080")
cols = ["N°", "Tâche", "Lot", "Durée (jours ouvrés)", "Prédécesseur(s)", "Début", "Fin", "Ressources (équipe)",
        "Décalage (j ouvrés)"]
wid = [6, 52, 8, 11, 14, 13, 13, 44, 11]
for i, (c, w) in enumerate(zip(cols, wid), start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
    st(ws.cell(row=4, column=i, value=c), gras=True, fond=BLEU, coul="FFFFFF")
ws.row_dimensions[4].height = 32
LIGNE = {t[0]: 5 + i for i, t in enumerate(T)}
for t in T:
    n, lib, lot, qte, u, rdt, eq, forfait, pred, dec, res, base = t
    r = LIGNE[n]
    ws.cell(row=r, column=1, value=n)
    ws.cell(row=r, column=2, value=lib)
    ws.cell(row=r, column=3, value=lot)
    ws.cell(row=r, column=4, value=f"=Rendements!H{LIGNE_DUREE[n]}")
    ws.cell(row=r, column=5, value=", ".join(str(p) for p in pred) if pred else "-")
    ws.cell(row=r, column=9, value=dec)
    if not pred:
        deb = f'=WORKDAY.INTL($E$2-1,1,"{WEEKEND}")'
    else:
        mx = "MAX(" + ",".join(f"G{LIGNE[p]}" for p in pred) + ")"
        deb = f'=IF(D{r}=0,{mx},WORKDAY.INTL({mx},1+I{r},"{WEEKEND}"))'
    ws.cell(row=r, column=6, value=deb)
    ws.cell(row=r, column=7, value=f'=IF(D{r}=0,F{r},WORKDAY.INTL(F{r},D{r}-1,"{WEEKEND}"))')
    ws.cell(row=r, column=8, value=res)
    jalon = (forfait == 0)
    for j in range(1, 10):
        st(ws.cell(row=r, column=j), gras=jalon, fond=BLEU_C if jalon else None,
           fmt=F_DATE if j in (6, 7) else None, al=AL_G if j in (2, 8) else AL_C)
r = 5 + len(T) + 1
R_FIN = r
ws.cell(row=r, column=2, value="Fin prévisionnelle du chantier (réception)")
ws.cell(row=r, column=7, value=f"=G{LIGNE[27]}")
ws.cell(row=r + 1, column=2, value="Durée totale (jours ouvrés, vendredis exclus)")
ws.cell(row=r + 1, column=7, value=f'=NETWORKDAYS.INTL(E2,G{r},"{WEEKEND}")')
ws.cell(row=r + 2, column=2, value="Durée totale (jours calendaires)")
ws.cell(row=r + 2, column=7, value=f"=G{r}-E2+1")
ws.cell(row=r + 3, column=2, value="Durée totale (mois, ≈ 30,4 j)")
ws.cell(row=r + 3, column=7, value=f"=ROUND(G{r + 2}/30.4,1)")
for k in range(4):
    st(ws.cell(row=r + k, column=2), gras=True, al=AL_G)
    st(ws.cell(row=r + k, column=7), gras=True, fmt=F_DATE if k == 0 else "0.0" if k == 3 else "0")
r += 5
for txt in ["Dates calculées par WORKDAY.INTL : tâche suivante = lendemain ouvré de la fin du (des) prédécesseur(s) "
            "+ décalage ; vendredi non travaillé.",
            "Jours fériés (fêtes religieuses, 27 juin) non déduits : prévoir une marge de 2 à 3 semaines. "
            "Planning indicatif d'avant-projet.",
            "Durées liées aux quantités du DQE et aux rendements de l'onglet « Rendements »."]:
    ws.cell(row=r, column=2, value=txt).font = Font(name=FONT, size=9, italic=True)
    r += 1
ws.freeze_panes = "C5"
page(ws, titres="4:4")

# ---------------------------------------------------------------- Gantt
ws = wg
NB_SEM = SEMAINES + 2
ws["A1"] = "DIAGRAMME DE GANTT (1 colonne = 1 semaine ; ◆ = jalon)"
ws["A1"].font = Font(name=FONT, bold=True, size=13, color="1F4E78")
hdr = ["N°", "Tâche", "Début", "Fin", "Durée"]
wid = [5, 46, 11, 11, 7]
for i, (c, w) in enumerate(zip(hdr, wid), start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
    st(ws.cell(row=4, column=i, value=c), gras=True, fond=BLEU, coul="FFFFFF")
    st(ws.cell(row=3, column=i), fond=BLEU)
C0 = 6
for k in range(NB_SEM):
    col = C0 + k
    L = get_column_letter(col)
    ws.column_dimensions[L].width = 4.2
    c3 = ws.cell(row=3, column=col, value=f"S{k + 1}")
    st(c3, gras=True, fond=BLEU, coul="FFFFFF", taille=8)
    if k == 0:
        c4 = ws.cell(row=4, column=col, value="=Planning!$E$2")
    else:
        c4 = ws.cell(row=4, column=col, value=f"={get_column_letter(col - 1)}4+7")
    st(c4, fmt="dd/mm", taille=7, al=Alignment(text_rotation=90, horizontal="center"))
ws.row_dimensions[4].height = 38
last_col = get_column_letter(C0 + NB_SEM - 1)
for t in T:
    n = t[0]
    r = LIGNE[n]
    ws.cell(row=r, column=1, value=f"=Planning!A{r}")
    ws.cell(row=r, column=2, value=f"=Planning!B{r}")
    ws.cell(row=r, column=3, value=f"=Planning!F{r}")
    ws.cell(row=r, column=4, value=f"=Planning!G{r}")
    ws.cell(row=r, column=5, value=f"=Planning!D{r}")
    for j in range(1, 6):
        st(ws.cell(row=r, column=j), fmt=F_DATE if j in (3, 4) else None, al=AL_G if j == 2 else AL_C, taille=9)
    for k in range(NB_SEM):
        col = C0 + k
        L = get_column_letter(col)
        c = ws.cell(row=r, column=col, value=f'=IF(AND($E{r}=0,$C{r}>={L}$4,$C{r}<={L}$4+6),"◆","")')
        c.border = Border(left=Side(style="hair", color="BFBFBF"), right=Side(style="hair", color="BFBFBF"),
                          top=fin, bottom=fin)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.font = Font(name=FONT, bold=True, color="C00000", size=10)
rng = f"{get_column_letter(C0)}{LIGNE[1]}:{last_col}{LIGNE[T[-1][0]]}"
f0 = get_column_letter(C0)
r0 = LIGNE[1]
ws.conditional_formatting.add(rng, FormulaRule(
    formula=[f"AND(${'E'}{r0}=0,$C{r0}>={f0}$4,$C{r0}<={f0}$4+6)"],
    fill=PatternFill("solid", fgColor="FCE4D6"), stopIfTrue=True))
ws.conditional_formatting.add(rng, FormulaRule(
    formula=[f"AND($E{r0}>0,$C{r0}<={f0}$4+6,$D{r0}>={f0}$4,$A{r0}<15)"],
    fill=PatternFill("solid", fgColor="2E75B6")))
ws.conditional_formatting.add(rng, FormulaRule(
    formula=[f"AND($E{r0}>0,$C{r0}<={f0}$4+6,$D{r0}>={f0}$4)"],
    fill=PatternFill("solid", fgColor="70AD47")))
r = LIGNE[T[-1][0]] + 2
for txt in ["Bleu : gros œuvre (tâches 1 à 14) ; vert : second œuvre, finitions et VRD ; ◆ : jalons "
            "(démarrage, fin du gros œuvre, réception).",
            "Barres calculées par mise en forme conditionnelle à partir des dates de l'onglet « Planning »."]:
    ws.cell(row=r, column=2, value=txt).font = Font(name=FONT, size=9, italic=True)
    r += 1
ws.freeze_panes = ws.cell(row=5, column=C0)
page(ws, titres="3:4")

# ---------------------------------------------------------------- Ressources
ws = wres
ws["A1"] = "RESSOURCES PRÉVISIONNELLES"
ws["A1"].font = Font(name=FONT, bold=True, size=13, color="1F4E78")
cols = ["Corps d'état / fonction", "Effectif moyen", "Effectif en pointe", "Période principale (tâches)",
        "Observations"]
wid = [36, 12, 12, 30, 52]
for i, (c, w) in enumerate(zip(cols, wid), start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
    st(ws.cell(row=3, column=i, value=c), gras=True, fond=BLEU, coul="FFFFFF")
res = [
    ("Chef de chantier", 1, 1, "1 à 27", "Présence permanente ; réception des matériaux, sécurité"),
    ("Manœuvres", 6, 10, "2 à 9, 13, 26", "Terrassement manuel, bétonnage, approvisionnement"),
    ("Coffreurs", 2, 4, "4 à 14", "Fondations, poteaux, poutres, planchers, escalier"),
    ("Ferrailleurs", 2, 3, "4 à 14", "Façonnage sur aire de ferraillage abritée"),
    ("Maçons (+ aides)", 2, 4, "8, 12, 18, 19, 25", "Équipes de 2 (1 maçon + 1 aide), maçonnerie et enduits"),
    ("Enduiseurs", 3, 5, "18, 19", "Enduits intérieurs et extérieurs"),
    ("Étancheurs", 2, 4, "16", "Entreprise spécialisée conseillée"),
    ("Carreleurs (+ aides)", 2, 4, "20, 21", "Sols, faïence, escalier extérieur"),
    ("Plombier (+ aide)", 1, 2, "17, 24", "Réseaux, appareils, réservoirs, surpresseur"),
    ("Électricien (+ aide)", 1, 2, "17, 24", "Encastrés, tableaux, appareillage, essais"),
    ("Menuisier aluminium / serrurier", 2, 3, "22", "Pose menuiseries, grilles, garde-corps"),
    ("Peintres", 2, 4, "23", "Intérieur et façades"),
]
r = 4
for ligne in res:
    for j, v in enumerate(ligne, start=1):
        st(ws.cell(row=r, column=j, value=v), al=AL_G if j in (1, 4, 5) else AL_C)
    r += 1
ws.cell(row=r, column=1, value="Effectif total (somme)")
ws.cell(row=r, column=2, value=f"=SUM(B4:B{r-1})")
ws.cell(row=r, column=3, value=f"=SUM(C4:C{r-1})")
for j in range(1, 4):
    st(ws.cell(row=r, column=j), gras=True, fond=BLEU_C, al=AL_G if j == 1 else AL_C)
ws.cell(row=r, column=5, value="Les effectifs en pointe ne sont pas simultanés pour tous les corps d'état")
ws.cell(row=r, column=5).font = Font(name=FONT, size=8, italic=True)
r += 2
for i, c in enumerate(["Matériel principal", "Quantité", "Période (tâches)", "Observations"], start=1):
    st(ws.cell(row=r, column=[1, 2, 4, 5][i - 1], value=c), gras=True, fond=BLEU, coul="FFFFFF")
st(ws.cell(row=r, column=3), fond=BLEU)
r += 1
mat = [
    ("Bétonnière 350 L", 1, "4 à 14, 16", "Béton dosé 350 kg/m³ - eau douce obligatoire"),
    ("Mini-pelle (location)", 1, "3", "Optionnelle ; sinon terrassement manuel (durée × 1,5)"),
    ("Vibreur à béton (aiguille)", 2, "4 à 14", ""),
    ("Étais métalliques + coffrages (bois / contreplaqué)", "≈ 120 étais", "9, 13", "Rotation RDC → R+1"),
    ("Échafaudage de façade", "≈ 150 m²", "12 à 19, 23", "Façades principale et gauche"),
    ("Cisaille-plieuse à béton armé", 1, "4 à 14", ""),
    ("Compacteur (plaque vibrante)", 1, "6, 25", "Remblais, hérisson, trottoir"),
    ("Citerne d'eau 5 m³ + pompe", 1, "1 à 27", "Cure humide des bétons (climat chaud)"),
    ("Groupe électrogène 10 kVA", 1, "1 à 17", "En attente du branchement EDD"),
]
for ligne in mat:
    vals = [ligne[0], ligne[1], ligne[2], ligne[3]]
    for j, v in zip((1, 2, 4, 5), vals):
        st(ws.cell(row=r, column=j, value=v), al=AL_G if j in (1, 4, 5) else AL_C)
    st(ws.cell(row=r, column=3))
    r += 1
page(ws, paysage=False, titres="3:3")

wb.save(SORTIE)

if __name__ == "__main__":
    print("Fichier écrit :", SORTIE)
    for t in T:
        print(f"{t[0]:>3} {t[1][:60]:60s} {DUREE[t[0]]:>4} j  {DEB[t[0]]:%d/%m/%Y} -> {FIN[t[0]]:%d/%m/%Y}")
    print("Maçonnerie RDC / R+1 :", MAC_RDC, MAC_R1, "m² ; menuiseries :", N_MEN, "U")
    print("Fin :", FIN_CHANTIER, "- jours ouvrés :", JOURS_OUVRES, "- jours calendaires :",
          (FIN_CHANTIER - DEBUT).days + 1, "- semaines :", SEMAINES)
