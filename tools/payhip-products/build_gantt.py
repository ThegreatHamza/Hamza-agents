"""Product 3 — planning-gantt-chantier : Excel Gantt for building sites (FR + EN)."""
import sys, datetime as dt
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from common import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "planning.xlsx"
START = dt.date(2027, 1, 4)
SUIVI = dt.date(2027, 5, 3)
NWEEKS = 52
WC = 12  # first week column (L)

# (fr, en, lot, duration, pred, lag)
TASKS = [
    ("Installation de chantier", "Site set-up", "Entreprise", 7, None, 0),
    ("Implantation et piquetage", "Setting out", "Géomètre", 3, 1, 0),
    ("Terrassements et fouilles", "Earthworks and excavation", "GO", 10, 2, 0),
    ("Béton de propreté et semelles", "Blinding and footings", "GO", 10, 3, 0),
    ("Longrines et soubassement", "Ground beams and plinth", "GO", 10, 4, 0),
    ("Remblai et hérisson", "Backfill and hardcore", "GO", 6, 5, 0),
    ("Dallage RDC", "Ground floor slab", "GO", 5, 6, 0),
    ("Poteaux RDC", "Ground floor columns", "GO", 8, 7, 0),
    ("Maçonnerie RDC", "Ground floor blockwork", "GO", 18, 8, 0),
    ("Coffrage et ferraillage plancher haut RDC", "First floor slab formwork and rebar", "GO", 15, 9, 0),
    ("Coulage plancher haut RDC", "First floor slab pour", "GO", 2, 10, 0),
    ("Poteaux étage (après 7 j de durcissement)", "First floor columns (after 7-day cure)", "GO", 8, 11, 7),
    ("Maçonnerie étage", "First floor blockwork", "GO", 18, 12, 0),
    ("Plancher terrasse (coffrage, ferraillage, coulage)", "Roof slab (formwork, rebar, pour)", "GO", 16, 13, 0),
    ("Acrotère et escalier", "Parapet and staircase", "GO", 8, 14, 0),
    ("JALON — Gros œuvre terminé", "MILESTONE — Structure complete", "—", 0, 15, 0),
    ("Étanchéité toiture-terrasse", "Roof waterproofing", "Étanchéité", 6, 16, 14),
    ("Réseaux encastrés plomberie", "Embedded plumbing", "Plomberie", 12, 16, 0),
    ("Réseaux encastrés électricité", "Embedded electrical", "Électricité", 12, 16, 0),
    ("Enduits intérieurs", "Internal plastering", "Enduits", 25, 19, 0),
    ("Enduits extérieurs", "External rendering", "Enduits", 20, 16, 0),
    ("Chapes", "Screeds", "Carrelage", 8, 20, 0),
    ("Carrelage et faïence", "Floor and wall tiling", "Carrelage", 20, 22, 0),
    ("Menuiseries extérieures (pose)", "External doors and windows", "Menuiserie", 8, 21, 0),
    ("Menuiseries intérieures", "Internal doors", "Menuiserie", 6, 23, 0),
    ("Appareils sanitaires", "Sanitary fittings", "Plomberie", 7, 23, 0),
    ("Appareillage électrique", "Electrical fittings", "Électricité", 6, 23, 0),
    ("Peinture intérieure", "Internal painting", "Peinture", 15, 25, 0),
    ("Peinture façades", "Facade painting", "Peinture", 12, 24, 0),
    ("VRD, clôture et portail", "External works, fence and gate", "VRD", 15, 21, 0),
    ("Nettoyage et levée des réserves", "Cleaning and snagging", "Entreprise", 5, 28, 0),
    ("JALON — Réception provisoire", "MILESTONE — Provisional acceptance", "MOA", 0, 31, 0),
]

T = {
    "fr": dict(title="PLANNING DE CHANTIER — DIAGRAMME DE GANTT",
               sub="Durées en jours calendaires · liens fin → début avec décalage · barres hebdomadaires automatiques",
               start="Début du chantier :", suivi="Date de suivi (vide = aujourd'hui) :", ref="Date de référence :",
               end="Fin prévue :", dur="Durée totale (j) :", prog="Avancement global :",
               heads=["N°", "Tâche", "Lot / responsable", "Durée\n(j)", "Prédé-\ncesseur", "Décalage\n(j)",
                      "Début imposé\n(option)", "Début", "Fin", "% avance-\nment", "Statut"],
               st=("Terminé", "À venir", "En retard", "En cours"), today="Aujourd'hui", week="S",
               legend="Légende : bleu = durée prévue · vert = réalisé · orange = jalon · colonne rouge = semaine de la date de référence",
               disc=DISCLAIMER_FR),
    "en": dict(title="CONSTRUCTION SCHEDULE — GANTT CHART",
               sub="Durations in calendar days · finish-to-start links with lag · automatic weekly bars",
               start="Project start:", suivi="Status date (blank = today):", ref="Reference date:",
               end="Planned finish:", dur="Total duration (d):", prog="Overall progress:",
               heads=["No.", "Task", "Trade / owner", "Duration\n(d)", "Prede-\ncessor", "Lag\n(d)",
                      "Forced start\n(optional)", "Start", "Finish", "%\ncomplete", "Status"],
               st=("Complete", "Not started", "Late", "In progress"), today="Today", week="W",
               legend="Legend: blue = planned · green = done · orange = milestone · red column = week of the reference date",
               disc=DISCLAIMER_EN),
}


def schedule():
    """Python mirror of the sheet formulas (used for example % progress and for checks)."""
    s, e = {}, {}
    for i, (_, _, _, d, p, lag) in enumerate(TASKS, 1):
        s[i] = (START if p is None else e[p] + dt.timedelta(days=1)) + dt.timedelta(days=lag)
        e[i] = s[i] + dt.timedelta(days=max(d - 1, 0))
    return s, e


def progress_values():
    s, e = schedule()
    out = []
    for i, t in enumerate(TASKS, 1):
        d = max(t[3], 1)
        x = (SUIVI - s[i]).days + 1
        p = min(1, max(0, x / d))
        p = round(p * 20) / 20
        if 0 < p < 1 and not any(0 < q < 1 for q in out):   # show one late task in the example
            p = max(0.05, p - 0.35)
        out.append(p)
    return out


def gantt_sheet(wb, name, lang, filled, nrows=45):
    t = T[lang]
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    last_col = WC + NWEEKS - 1
    title_block(ws, t["title"], t["sub"], last_col, t["disc"])
    widths = [5, 40, 13, 8, 9, 9, 11, 10, 10, 9, 10]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[L(i)].width = w
    for c in range(WC, last_col + 1):
        ws.column_dimensions[L(c)].width = 3.2
    # parameters
    style(ws["B5"], bold=True, border=False, align="right").value = t["start"]
    inp(ws["C5"], fmt="dd/mm/yyyy", align="center").value = START
    style(ws["B6"], bold=True, border=False, align="right").value = t["suivi"]
    inp(ws["C6"], fmt="dd/mm/yyyy", align="center").value = SUIVI if filled else None
    style(ws["B7"], bold=True, border=False, align="right").value = t["ref"]
    style(ws["C7"], fmt="dd/mm/yyyy", align="center", bg=GREY).value = '=IF(C6="",TODAY(),C6)'
    hr, fr = 9, 10
    lr = fr + nrows - 1
    for col, lab, frm, fmt in [("E5", t["end"], f'=IF(COUNT(I{fr}:I{lr})=0,"",MAX(I{fr}:I{lr}))', "dd/mm/yyyy"),
                               ("E6", t["dur"], f"=IF(COUNT(H{fr}:H{lr})=0,0,MAX(I{fr}:I{lr})-MIN(H{fr}:H{lr})+1)", "0"),
                               ("E7", t["prog"], f"=IF(SUM(D{fr}:D{lr})=0,0,SUMPRODUCT(D{fr}:D{lr},J{fr}:J{lr})/SUM(D{fr}:D{lr}))", "0%")]:
        ws.merge_cells(f"{col}:{'G' + col[1:]}")
        style(ws[col], bold=True, border=False, align="right").value = lab
        style(ws["H" + col[1:]], bold=True, fmt=fmt, align="center", bg=TOTFILL).value = frm
    ws.merge_cells(start_row=8, start_column=1, end_row=8, end_column=11)
    style(ws.cell(row=8, column=1, value=t["legend"]), size=8, italic=True, border=False)
    header_row(ws, hr, t["heads"], height=62)
    # week header: row 8 = week start dates (rotated), row 9 = week number
    for k in range(NWEEKS):
        c = WC + k
        cell = ws.cell(row=8, column=c)
        cell.value = "=$C$5-WEEKDAY($C$5,2)+1" if k == 0 else f"={L(c-1)}8+7"
        style(cell, size=7, fmt="dd/mm", align="center", bg=GREY)
        cell.alignment = Alignment(text_rotation=90, horizontal="center", vertical="center")
        style(ws.cell(row=hr, column=c, value=f"{t['week']}{k+1}"), size=7, bold=True, color="FFFFFF", bg=NAVY, align="center")
        ws.cell(row=hr, column=c).alignment = Alignment(text_rotation=90, horizontal="center", vertical="center")
    ws.row_dimensions[8].height = 34
    prog = progress_values() if filled else []
    for i in range(nrows):
        r = fr + i
        tk = TASKS[i] if filled and i < len(TASKS) else None
        inp(ws.cell(row=r, column=1, value=i + 1 if tk else None), align="center")
        inp(ws.cell(row=r, column=2, value=(tk[0] if lang == "fr" else tk[1]) if tk else None))
        inp(ws.cell(row=r, column=3, value=tk[2] if tk else None))
        inp(ws.cell(row=r, column=4, value=tk[3] if tk else None), align="center", fmt="0")
        inp(ws.cell(row=r, column=5, value=tk[4] if tk else None), align="center")
        inp(ws.cell(row=r, column=6, value=(tk[5] or None) if tk else None), align="center", fmt="0")
        inp(ws.cell(row=r, column=7), fmt="dd/mm/yy", align="center")
        style(ws.cell(row=r, column=8, value=(
            f'=IF(B{r}="","",MAX(IF(G{r}="",0,G{r}),'
            f'IF(E{r}="",$C$5,IFERROR(INDEX($I${fr}:$I${lr},MATCH(E{r},$A${fr}:$A${lr},0))+1,$C$5))+N(F{r})))')),
            fmt="dd/mm/yy", align="center")
        style(ws.cell(row=r, column=9, value=f'=IF(H{r}="","",H{r}+MAX(N(D{r})-1,0))'), fmt="dd/mm/yy", align="center")
        inp(ws.cell(row=r, column=10, value=prog[i] if tk else None), fmt="0%", align="center")
        st = t["st"]
        style(ws.cell(row=r, column=11, value=(
            f'=IF(B{r}="","",IF(N(J{r})>=1,"{st[0]}",IF($C$7<H{r},"{st[1]}",'
            f'IF(OR($C$7>I{r},N(J{r})<MIN(1,($C$7-H{r}+1)/MAX(D{r},1))-0.1),"{st[2]}","{st[3]}"))))')),
            size=9, align="center")
        for c in range(WC, last_col + 1):
            style(ws.cell(row=r, column=c), size=6)
    number_validation(ws, f"D{fr}:D{lr}", 0, 3650, "whole")
    number_validation(ws, f"E{fr}:E{lr}", 1, 999, "whole")
    number_validation(ws, f"F{fr}:F{lr}", -365, 365, "whole")
    number_validation(ws, f"J{fr}:J{lr}", 0, 1)
    # conditional formatting
    rng = f"{L(WC)}{fr}:{L(last_col)}{lr}"
    c0 = L(WC)
    ws.conditional_formatting.add(rng, FormulaRule(
        formula=[f'AND($B{fr}<>"",$D{fr}=0,{c0}$8<=$H{fr},{c0}$8+6>=$H{fr})'], fill=fill(ORANGE), stopIfTrue=True))
    ws.conditional_formatting.add(rng, FormulaRule(
        formula=[f'AND($B{fr}<>"",N($J{fr})>0,{c0}$8<=$I{fr},{c0}$8+6>=$H{fr},{c0}$8<=$H{fr}+($I{fr}-$H{fr}+1)*$J{fr}-1)'],
        fill=fill("70AD47"), stopIfTrue=True))
    ws.conditional_formatting.add(rng, FormulaRule(
        formula=[f'AND($B{fr}<>"",{c0}$8<=$I{fr},{c0}$8+6>=$H{fr})'], fill=fill("5B9BD5"), stopIfTrue=True))
    ws.conditional_formatting.add(f"{c0}{fr - 2}:{L(last_col)}{lr}", FormulaRule(
        formula=[f'AND($C$7>={c0}$8,$C$7<={c0}$8+6)'], fill=fill("F4B6B6")))
    ws.conditional_formatting.add(f"K{fr}:K{lr}", FormulaRule(
        formula=[f'K{fr}="{t["st"][2]}"'], font=Font(name=FONT, bold=True, color="C00000")))
    ws.conditional_formatting.add(f"K{fr}:K{lr}", FormulaRule(
        formula=[f'K{fr}="{t["st"][0]}"'], font=Font(name=FONT, color="008000")))
    ws.freeze_panes = ws.cell(row=fr, column=WC)
    protect(ws)
    print_setup(ws, landscape=True, title_rows=f"8:{hr}", footer=f"{BRAND} — {t['disc']}")
    ws.print_area = f"A1:{L(last_col)}{lr}"
    return ws


from openpyxl.styles import Font
wb = Workbook()
wb.remove(wb.active)
gantt_sheet(wb, "Planning Exemple", "fr", True)
gantt_sheet(wb, "Planning Vierge", "fr", False)
gantt_sheet(wb, "EN Schedule Example", "en", True)
gantt_sheet(wb, "EN Schedule Blank", "en", False)
guide_sheet(wb, "Planning Gantt de chantier — mode d'emploi", [
    ("1. Démarrer", [
        "1) Onglet « Planning Vierge » (ou « EN Schedule Blank ») : saisissez la date de début du chantier (C5).",
        "2) Date de suivi (C6) : laissez vide pour utiliser la date du jour, ou saisissez la date de votre point d'avancement.",
        "3) Saisissez vos tâches : N° (unique), nom, lot/responsable, durée en jours calendaires (0 = jalon).",
    ]),
    ("2. Enchaîner les tâches", [
        "Prédécesseur : N° de la tâche qui doit être terminée avant (lien fin → début). Vide = démarre au début du chantier.",
        "Décalage (j) : délai d'attente après la fin du prédécesseur (ex. 7 j de durcissement du béton). Peut être négatif pour un chevauchement.",
        "Début imposé : date « pas avant » (approvisionnement, autorisation…). Le début retenu est le plus tardif des deux.",
        "Début et Fin se calculent seuls ; les barres hebdomadaires (52 semaines) se dessinent automatiquement.",
    ]),
    ("3. Suivre l'avancement", [
        "Saisissez le % d'avancement de chaque tâche : la partie réalisée s'affiche en vert.",
        "Statut automatique : Terminé / À venir / En cours / En retard (fin dépassée, ou avancement inférieur de plus de 10 points à l'avancement théorique).",
        "La colonne rose indique la semaine de la date de référence (« ligne du jour »). Avancement global pondéré par les durées en H7.",
    ]),
    ("4. Bon à savoir", [
        "L'exemple est une villa R+1 d'environ 240 m² : durées indicatives, à adapter à vos équipes, au climat et aux approvisionnements.",
        "Un seul prédécesseur par tâche (le plus contraignant). Pour plusieurs contraintes, utilisez aussi le « Début imposé ».",
        "Ne référencez jamais une tâche à elle-même (référence circulaire). 45 lignes disponibles ; feuilles protégées sans mot de passe.",
        "Impression A4 paysage, ajustée à 1 page en largeur. Pour un affichage mural, choisissez A3 dans les options d'impression.",
    ]),
    ("5. Compatibilité et licence", [
        "Excel 2010+, LibreOffice Calc 7+, Google Sheets (mise en forme conditionnelle conservée). Aucune macro.",
        "Licence d'utilisation personnelle ou interne à une entreprise. Revente ou redistribution du fichier interdite. © The Thinking Shelf.",
    ]),
])
wb.active = 0
wb.save(OUT)
print("saved", OUT)
