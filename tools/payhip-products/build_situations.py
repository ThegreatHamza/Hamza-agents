"""Product 4 — situations-travaux : progress billing pack (attachements, situation, décompte)."""
import sys
from openpyxl import Workbook
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as L
from common import *

NM = 12          # months
NI = 60          # item capacity
B0 = 6           # first item row in Bordereau / Attachements / Valorisation
BL = B0 + NI - 1

# (N°, désignation, unité, qté, PU, {month: fraction})
ITEMS = [
    ("1.1", "Décapage et fouilles en rigoles", "m³", 65, 2800, {1: 1}),
    ("1.2", "Remblai compacté", "m³", 40, 2200, {1: .5, 2: .5}),
    ("2.1", "Béton de propreté dosé 150", "m³", 4, 28000, {1: 1}),
    ("2.2", "Béton armé en fondations dosé 350", "m³", 28, 75000, {1: .4, 2: .6}),
    ("2.3", "Dallage BA ép. 10 cm sur hérisson", "m²", 120, 13000, {2: 1}),
    ("2.4", "Poteaux et poutres BA dosé 350", "m³", 22, 95000, {2: .3, 3: .4, 4: .3}),
    ("2.5", "Plancher à corps creux 16+4", "m²", 135, 16500, {3: .5, 4: .5}),
    ("2.6", "Escalier en béton armé", "m³", 3.5, 110000, {4: 1}),
    ("3.1", "Maçonnerie agglos creux de 20", "m²", 260, 6200, {2: .2, 3: .4, 4: .4}),
    ("3.2", "Maçonnerie agglos creux de 15", "m²", 180, 5300, {3: .3, 4: .4, 5: .3}),
    ("4.1", "Enduit ciment intérieur 2 couches", "m²", 720, 2300, {5: .5, 6: .3}),
    ("4.2", "Enduit ciment extérieur 3 couches", "m²", 330, 3000, {5: .4, 6: .4}),
    ("5.1", "Chape + carrelage sol grès cérame 60x60", "m²", 205, 9900, {6: .3}),
    ("5.2", "Étanchéité toiture-terrasse", "m²", 125, 8500, {5: 1}),
    ("6.1", "Menuiseries aluminium 120x120", "u", 12, 55000, {6: .5}),
    ("6.2", "Portes intérieures isoplane", "u", 9, 42000, {}),
    ("7.1", "Réseaux plomberie (alimentation + évacuation)", "ens", 1, 500000, {4: .3, 6: .4}),
    ("7.2", "Appareils sanitaires (WC, lavabos, douches)", "ens", 1, 333000, {}),
    ("8.1", "Électricité complète (tableau, points, prises)", "ens", 1, 980000, {4: .3, 5: .2}),
    ("9.1", "Peinture intérieure et façades", "m²", 1290, 1450, {}),
]
MONTHS = ["Janvier 2027", "Février 2027", "Mars 2027", "Avril 2027", "Mai 2027", "Juin 2027",
          "Juillet 2027", "Août 2027", "Septembre 2027", "Octobre 2027", "Novembre 2027", "Décembre 2027"]

MARCHE = [  # (row, label, example value, fmt, name)
    (5, "Maître d'ouvrage", "M. et Mme Exemple", None, "M_MOA"),
    (6, "Entreprise titulaire", "Entreprise BTP Exemple SARL", None, "M_Entreprise"),
    (7, "Maître d'œuvre / bureau de contrôle", "Bureau d'études Exemple", None, "M_MOE"),
    (8, "Objet du marché", "Construction d'une villa R+1 à Djibouti", None, "M_Objet"),
    (9, "N° du marché / contrat", "2027/001", None, "M_NumMarche"),
    (10, "Date de l'ordre de service de démarrage", "04/01/2027", None, "M_DateOS"),
    (11, "Devise", "DJF", None, "M_DeviseSit"),
    (12, "Taux de TVA", 0.10, "0.0%", "M_TVA"),
    (13, "Retenue de garantie (% des travaux)", 0.05, "0.0%", "M_RGpct"),
    (14, "Retenue remplacée par une caution bancaire ? (Oui/Non)", "Non", None, "M_Caution"),
    (15, "Avance forfaitaire (% du marché HT)", 0.10, "0.0%", "M_AvPct"),
    (16, "Situation n° de versement de l'avance", 1, "0", "M_AvMois"),
    (17, "Début du remboursement de l'avance (% d'exécution)", 0.20, "0%", "M_S1"),
    (18, "Fin du remboursement de l'avance (% d'exécution)", 0.80, "0%", "M_S2"),
]


def name(wb, nm, sheet, ref):
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'{sheet}'!{ref}")


def build(out, filled):
    wb = Workbook()
    wb.remove(wb.active)
    # ---------- Marché
    ws = wb.create_sheet("Marché")
    ws.sheet_view.showGridLines = False
    title_block(ws, "DONNÉES DU MARCHÉ", "Saisissez une fois les données contractuelles — elles alimentent toutes les feuilles.", 4)
    for col, w in zip("ABCD", [3, 55, 34, 46]):
        ws.column_dimensions[col].width = w
    for r, lab, v, fmt, nm in MARCHE:
        style(ws.cell(row=r, column=2, value=lab), bold=True)
        if not filled and r <= 10:
            v = None
        inp(ws.cell(row=r, column=3, value=v), fmt=fmt, align="center")
        name(wb, nm, "Marché", f"$C${r}")
    list_validation(ws, '"DJF,USD,EUR"', "C11")
    list_validation(ws, '"Oui,Non"', "C14")
    number_validation(ws, "C12:C13", 0, 1)
    number_validation(ws, "C15", 0, 1)
    number_validation(ws, "C16", 1, NM, "whole")
    number_validation(ws, "C17:C18", 0, 1)
    notes = {13: "Usuellement 5 % — selon le contrat", 15: "Selon le contrat (souvent 10 à 20 %)",
             17: "Remboursement linéaire entre les deux seuils", 18: "Avance totalement remboursée à ce seuil",
             12: "Djibouti : 10 % — à vérifier"}
    for r, n in notes.items():
        style(ws.cell(row=r, column=4, value=n), size=8, italic=True, color="595959", border=False)
    style(ws["B20"], bold=True, bg=TOTFILL).value = "Montant du marché HT (calculé depuis le Bordereau)"
    style(ws["C20"], bold=True, bg=TOTFILL, fmt="#,##0", align="center").value = f"=SUM('Bordereau'!F{B0}:F{BL})"
    style(ws["B21"], bold=True).value = "Montant de l'avance forfaitaire HT"
    style(ws["C21"], fmt="#,##0", align="center").value = "=ROUND(C20*M_AvPct,0)"
    style(ws["B22"], bold=True).value = "Montant du marché TTC"
    style(ws["C22"], fmt="#,##0", align="center").value = "=ROUND(C20*(1+M_TVA),0)"
    name(wb, "M_MarcheHT", "Marché", "$C$20")
    name(wb, "M_Avance", "Marché", "$C$21")
    protect(ws)
    print_setup(ws, landscape=False)

    # ---------- Bordereau
    ws = wb.create_sheet("Bordereau")
    ws.sheet_view.showGridLines = False
    title_block(ws, "BORDEREAU / DQE DU MARCHÉ", "Quantités et prix unitaires contractuels", 6)
    header_row(ws, 5, ["N°", "Désignation", "Unité", "Quantité marché", "PU HT", "Montant marché HT"],
               [8, 52, 8, 14, 14, 18])
    for i in range(NI):
        r = B0 + i
        it = ITEMS[i] if filled and i < len(ITEMS) else None
        inp(ws.cell(row=r, column=1, value=it[0] if it else None), align="center")
        inp(ws.cell(row=r, column=2, value=it[1] if it else None))
        inp(ws.cell(row=r, column=3, value=it[2] if it else None), align="center")
        inp(ws.cell(row=r, column=4, value=it[3] if it else None), fmt="#,##0.00", align="right")
        inp(ws.cell(row=r, column=5, value=it[4] if it else None), fmt="#,##0", align="right")
        style(ws.cell(row=r, column=6, value=f"=ROUND(N(D{r})*N(E{r}),0)"), fmt="#,##0", align="right")
    r = BL + 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    style(ws.cell(row=r, column=1, value="TOTAL MARCHÉ HT"), bold=True, bg=TOTFILL, align="right")
    style(ws.cell(row=r, column=6, value=f"=SUM(F{B0}:F{BL})"), bold=True, bg=TOTFILL, fmt="#,##0", align="right")
    list_validation(ws, '"m²,m³,ml,m,kg,t,u,ens,fft,h,j"', f"C{B0}:C{BL}")
    number_validation(ws, f"D{B0}:E{BL}", 0, 1e12)
    ws.freeze_panes = f"A{B0}"
    protect(ws)
    print_setup(ws, landscape=False, title_rows="5:5")

    # ---------- Attachements
    ws = wb.create_sheet("Attachements")
    ws.sheet_view.showGridLines = False
    nc = 4 + NM + 2
    title_block(ws, "ATTACHEMENTS — QUANTITÉS EXÉCUTÉES PAR MOIS",
                "Saisissez chaque mois la quantité exécutée DANS LE MOIS (pas le cumul). Contrôle : rouge si le cumul dépasse la quantité du marché.", nc)
    heads = ["N°", "Désignation", "Unité", "Qté marché"] + [f"Mois {m}" for m in range(1, NM + 1)] + ["Cumul", "% exécuté"]
    header_row(ws, 5, heads, [8, 40, 7, 11] + [9] * NM + [11, 9])
    for m in range(NM):
        ws.cell(row=4, column=5 + m).value = f"=IF('Décomptes'!B{7+m}=\"\",\"\",'Décomptes'!B{7+m})"
        style(ws.cell(row=4, column=5 + m), size=7, italic=True, align="center", wrap=True)
    ws.row_dimensions[4].height = 24
    for i in range(NI):
        r = B0 + i
        it = ITEMS[i] if filled and i < len(ITEMS) else None
        for c, col in zip(range(1, 5), "ABCD"):
            style(ws.cell(row=r, column=c, value=f"=IF('Bordereau'!{col}{r}=\"\",\"\",'Bordereau'!{col}{r})"),
                  color="008000", fmt="#,##0.00" if col == "D" else None, align="left" if col == "B" else "center")
        for m in range(NM):
            v = None
            if it and (m + 1) in it[5]:
                v = round(it[3] * it[5][m + 1], 2)
            inp(ws.cell(row=r, column=5 + m, value=v), fmt="#,##0.00", align="right")
        cu = L(5 + NM)
        style(ws.cell(row=r, column=5 + NM, value=f"=SUM(E{r}:{L(4+NM)}{r})"), fmt="#,##0.00", align="right", bold=True)
        style(ws.cell(row=r, column=6 + NM, value=f"=IF(N('Bordereau'!D{r})=0,0,{cu}{r}/'Bordereau'!D{r})"), fmt="0%", align="center")
    cu, pc = L(5 + NM), L(6 + NM)
    ws.conditional_formatting.add(f"{cu}{B0}:{pc}{BL}", FormulaRule(
        formula=[f"${pc}{B0}>1.0001"], fill=fill("F8CBAD"), font=Font(name=FONT, bold=True, color="C00000")))
    number_validation(ws, f"E{B0}:{L(4+NM)}{BL}", -1e9, 1e12)
    ws.freeze_panes = f"E{B0}"
    protect(ws)
    print_setup(ws, landscape=True, title_rows="5:5")

    # ---------- Valorisation
    ws = wb.create_sheet("Valorisation")
    ws.sheet_view.showGridLines = False
    title_block(ws, "VALORISATION MENSUELLE HT (quantités du mois × PU)", "Calcul automatique — aucune saisie", 4 + NM + 1)
    heads = ["N°", "Désignation", "PU HT", "—"] + [f"Mois {m}" for m in range(1, NM + 1)] + ["Cumul HT"]
    header_row(ws, 5, heads, [8, 40, 12, 3] + [12] * NM + [14])
    for i in range(NI):
        r = B0 + i
        style(ws.cell(row=r, column=1, value=f"=Attachements!A{r}"), color="008000", align="center")
        style(ws.cell(row=r, column=2, value=f"=Attachements!B{r}"), color="008000")
        style(ws.cell(row=r, column=3, value=f"=N('Bordereau'!E{r})"), color="008000", fmt="#,##0")
        style(ws.cell(row=r, column=4))
        for m in range(NM):
            c = L(5 + m)
            style(ws.cell(row=r, column=5 + m, value=f"=ROUND(N(Attachements!{c}{r})*$C{r},0)"), fmt="#,##0;-#,##0;-", align="right")
        style(ws.cell(row=r, column=5 + NM, value=f"=SUM(E{r}:{L(4+NM)}{r})"), fmt="#,##0;-#,##0;-", align="right", bold=True)
    tr = BL + 1
    ws.merge_cells(start_row=tr, start_column=1, end_row=tr, end_column=4)
    style(ws.cell(row=tr, column=1, value="TOTAL TRAVAUX DU MOIS HT"), bold=True, bg=TOTFILL, align="right")
    for m in range(NM + 1):
        c = L(5 + m)
        style(ws.cell(row=tr, column=5 + m, value=f"=SUM({c}{B0}:{c}{BL})"), bold=True, bg=TOTFILL, fmt="#,##0", align="right")
    ws.freeze_panes = f"E{B0}"
    protect(ws)
    print_setup(ws, landscape=True, title_rows="5:5")

    # ---------- Décomptes
    ws = wb.create_sheet("Décomptes")
    ws.sheet_view.showGridLines = False
    heads = ["N° situation", "Période (mois)", "Travaux du mois HT", "Travaux cumulés HT", "% d'exécution",
             "Retenue de garantie cumulée", "Avance versée cumulée", "Remboursement avance cumulé",
             "Pénalités du mois", "Pénalités cumulées", "Net cumulé HT", "NET DU MOIS HT", "TVA du mois", "NET À PAYER TTC"]
    title_block(ws, "DÉCOMPTES — HISTORIQUE MENSUEL CUMULÉ",
                "Net cumulé = travaux cumulés − retenue de garantie + avance versée − remboursement d'avance − pénalités. Net du mois = net cumulé (n) − net cumulé (n−1).",
                len(heads))
    header_row(ws, 6, heads, [9, 16, 15, 15, 10, 15, 15, 15, 13, 13, 15, 16, 13, 17], height=44)
    for m in range(NM):
        r = 7 + m
        vc = L(5 + m)
        style(ws.cell(row=r, column=1, value=m + 1), align="center", bold=True)
        inp(ws.cell(row=r, column=2, value=MONTHS[m] if filled else None), align="center")
        style(ws.cell(row=r, column=3, value=f"=Valorisation!{vc}{tr}"), color="008000", fmt="#,##0")
        style(ws.cell(row=r, column=4, value=f"=SUM($C$7:C{r})"), fmt="#,##0")
        style(ws.cell(row=r, column=5, value=f"=IF(M_MarcheHT=0,0,D{r}/M_MarcheHT)"), fmt="0.0%", align="center")
        style(ws.cell(row=r, column=6, value=f'=IF(M_Caution="Oui",0,ROUND(D{r}*M_RGpct,0))'), fmt="#,##0")
        style(ws.cell(row=r, column=7, value=f"=IF(A{r}>=M_AvMois,M_Avance,0)"), fmt="#,##0")
        style(ws.cell(row=r, column=8, value=f"=IF(M_S2<=M_S1,0,ROUND(M_Avance*MIN(1,MAX(0,(E{r}-M_S1)/(M_S2-M_S1))),0))"), fmt="#,##0")
        inp(ws.cell(row=r, column=9, value=0 if filled else None), fmt="#,##0", align="right")
        style(ws.cell(row=r, column=10, value=f"=SUM($I$7:I{r})"), fmt="#,##0")
        style(ws.cell(row=r, column=11, value=f"=D{r}-F{r}+G{r}-H{r}-J{r}"), fmt="#,##0")
        prev = "0" if m == 0 else f"K{r-1}"
        style(ws.cell(row=r, column=12, value=f"=K{r}-{prev}"), fmt="#,##0;-#,##0", bold=True, bg=LOTFILL)
        style(ws.cell(row=r, column=13, value=f"=ROUND(L{r}*M_TVA,0)"), fmt="#,##0;-#,##0")
        style(ws.cell(row=r, column=14, value=f"=L{r}+M{r}"), fmt="#,##0;-#,##0", bold=True, bg=TOTFILL)
    style(ws["A20"], size=8, italic=True, border=False).value = (
        "Note : le traitement fiscal de l'avance et de la retenue de garantie dépend du contrat et de la réglementation locale — "
        "faites valider la méthode par votre maître d'ouvrage / comptable.")
    number_validation(ws, "I7:I18", 0, 1e12)
    protect(ws)
    print_setup(ws, landscape=True, footer=f"{BRAND} — {DISCLAIMER_FR}")

    # ---------- Situation (printable)
    ws = wb.create_sheet("Situation")
    ws.sheet_view.showGridLines = False
    title_block(ws, "SITUATION DE TRAVAUX ET DÉCOMPTE MENSUEL", "Choisissez le n° de situation en C5 — tout le reste se met à jour.", 12)
    widths = [7, 34, 6, 10, 11, 10, 10, 10, 7, 13, 13, 14]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[L(i)].width = w
    style(ws["A5"], bold=True, border=False).value = "Situation n° :"
    ws.merge_cells("A5:B5")
    inp(ws["C5"], fmt="0", align="center").value = 4 if filled else 1
    ws["C5"].font = f(14, True, "0000FF")
    number_validation(ws, "C5", 1, NM, "whole")
    style(ws["D5"], bold=True, border=False, align="right").value = "Période :"
    ws.merge_cells("E5:F5")
    style(ws["E5"], bold=True, border=False).value = "=IF(INDEX('Décomptes'!B7:B18,C5)=\"\",\"\",INDEX('Décomptes'!B7:B18,C5))"
    info = [("Maître d'ouvrage :", "=M_MOA"), ("Entreprise :", "=M_Entreprise"), ("Objet :", "=M_Objet"),
            ("Marché n° :", "=M_NumMarche")]
    for k, (lab, frm) in enumerate(info):
        r = 6 + k
        style(ws.cell(row=r, column=1, value=lab), bold=True, border=False)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=8)
        style(ws.cell(row=r, column=3, value=f'=IF({frm[1:]}="","",{frm[1:]})'), border=False)
    style(ws["J6"], bold=True, border=False, align="right").value = "Marché HT :"
    style(ws["K6"], bold=True, border=False, fmt="#,##0").value = "=M_MarcheHT"
    style(ws["L6"], border=False).value = "=M_DeviseSit"
    hr = 11
    heads = ["N°", "Désignation", "U", "Qté marché", "PU HT", "Qté cumul précédent", "Qté du mois",
             "Qté cumulée", "%", "Montant précédent HT", "Montant du mois HT", "Montant cumulé HT"]
    header_row(ws, hr, heads, height=40)
    first = hr + 1
    for i in range(NI):
        r = first + i
        a = B0 + i
        rng = f"Attachements!$E{a}:${L(4+NM)}{a}"
        style(ws.cell(row=r, column=1, value=f"=Attachements!A{a}"), size=8, align="center")
        style(ws.cell(row=r, column=2, value=f"=Attachements!B{a}"), size=8)
        style(ws.cell(row=r, column=3, value=f"=Attachements!C{a}"), size=8, align="center")
        style(ws.cell(row=r, column=4, value=f"=IF(A{r}=\"\",\"\",N('Bordereau'!D{a}))"), size=8, fmt="#,##0.00")
        style(ws.cell(row=r, column=5, value=f"=IF(A{r}=\"\",\"\",N('Bordereau'!E{a}))"), size=8, fmt="#,##0")
        style(ws.cell(row=r, column=6, value=f"=IF(A{r}=\"\",\"\",SUMPRODUCT({rng}*((COLUMN({rng})-COLUMN(Attachements!$E{a})+1)<$C$5)))"), size=8, fmt="#,##0.00")
        style(ws.cell(row=r, column=7, value=f"=IF(A{r}=\"\",\"\",N(INDEX({rng},1,$C$5)))"), size=8, fmt="#,##0.00", bold=True)
        style(ws.cell(row=r, column=8, value=f"=IF(A{r}=\"\",\"\",F{r}+G{r})"), size=8, fmt="#,##0.00")
        style(ws.cell(row=r, column=9, value=f"=IF(A{r}=\"\",\"\",IF(N(D{r})=0,0,H{r}/D{r}))"), size=8, fmt="0%", align="center")
        style(ws.cell(row=r, column=10, value=f"=IF(A{r}=\"\",\"\",ROUND(F{r}*E{r},0))"), size=8, fmt="#,##0;-#,##0;-")
        style(ws.cell(row=r, column=11, value=f"=IF(A{r}=\"\",\"\",ROUND(G{r}*E{r},0))"), size=8, fmt="#,##0;-#,##0;-", bold=True)
        style(ws.cell(row=r, column=12, value=f"=IF(A{r}=\"\",\"\",J{r}+K{r})"), size=8, fmt="#,##0;-#,##0;-")
    last = first + NI - 1
    r = last + 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
    style(ws.cell(row=r, column=1, value="TOTAL TRAVAUX HT"), bold=True, bg=TOTFILL, align="right")
    for c in "JKL":
        style(ws[f"{c}{r}"], bold=True, bg=TOTFILL, fmt="#,##0").value = f"=SUM({c}{first}:{c}{last})"
    tot = r
    # décompte block
    r += 2
    ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=12)
    style(ws.cell(row=r, column=7, value="DÉCOMPTE"), bold=True, color="FFFFFF", bg=NAVY, align="center")
    r += 1
    D = "'Décomptes'!"
    lines = [
        ("Travaux cumulés HT", f"=INDEX({D}D7:D18,$C$5)", False),
        ("− Retenue de garantie cumulée", f"=-INDEX({D}F7:F18,$C$5)", False),
        ("+ Avance forfaitaire versée (cumul)", f"=INDEX({D}G7:G18,$C$5)", False),
        ("− Remboursement de l'avance (cumul)", f"=-INDEX({D}H7:H18,$C$5)", False),
        ("− Pénalités (cumul)", f"=-INDEX({D}J7:J18,$C$5)", False),
        ("Net cumulé HT", f"=INDEX({D}K7:K18,$C$5)", True),
        ("− Net cumulé HT des situations précédentes", f"=-IF($C$5=1,0,INDEX({D}K7:K18,$C$5-1))", False),
        ("NET DU MOIS HT", f"=INDEX({D}L7:L18,$C$5)", True),
        ('="TVA "&TEXT(M_TVA,"0%")', f"=INDEX({D}M7:M18,$C$5)", False),
        ("NET À PAYER TTC", f"=INDEX({D}N7:N18,$C$5)", True),
        ("Contrôle (doit être 0)", f"=ROUND(L{r+5}+L{r+6}-L{r+7},0)", False),
    ]
    dec0 = r
    for lab, frm, bold in lines:
        ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=11)
        bg = TOTFILL if lab.startswith("NET À") else (GREY if bold else None)
        style(ws.cell(row=r, column=7, value=lab), bold=bold, bg=bg, align="right",
              size=8 if lab.startswith("Contrôle") else 10, italic=lab.startswith("Contrôle"))
        for c in range(8, 12):
            style(ws.cell(row=r, column=c), bg=bg)
        style(ws.cell(row=r, column=12, value=frm), bold=bold, bg=bg, fmt="#,##0;-#,##0;0", align="right",
              size=8 if lab.startswith("Contrôle") else 10)
        r += 1
    style(ws.cell(row=dec0, column=1, value="Avancement cumulé :"), bold=True, border=False)
    ws.merge_cells(start_row=dec0, start_column=1, end_row=dec0, end_column=2)
    style(ws.cell(row=dec0, column=3, value=f"=INDEX({D}E7:E18,$C$5)"), bold=True, fmt="0.0%", border=False)
    r += 1
    for c, lab in [(1, "L'entreprise (date, signature, cachet)"), (5, "Le maître d'œuvre (vérifié le)"),
                   (10, "Le maître d'ouvrage (bon pour paiement)")]:
        style(ws.cell(row=r, column=c, value=lab), bold=True, size=9, border=False)
    ws.row_dimensions[r + 1].height = 50
    protect(ws)
    print_setup(ws, landscape=False, title_rows=f"{hr}:{hr}", footer=f"{BRAND} — {DISCLAIMER_FR}")
    ws.print_area = f"A1:L{r+2}"

    guide_sheet(wb, "Situations de travaux — mode d'emploi", [
        ("1. Ordre de saisie", [
            "1) « Marché » : parties, objet, devise, TVA, retenue de garantie, avance forfaitaire et seuils de remboursement.",
            "2) « Bordereau » : recopiez le DQE contractuel (N°, désignation, unité, quantité, PU HT) — jusqu'à 60 postes.",
            "3) « Décomptes » colonne B : nom des périodes (ex. « Janvier 2027 »), et pénalités éventuelles du mois (colonne I).",
            "4) « Attachements » : chaque mois, saisissez la quantité exécutée DANS LE MOIS pour chaque poste (le cumul est calculé). "
            "Une ligne rouge signale un cumul supérieur à la quantité du marché (travaux supplémentaires à régulariser par avenant).",
            "5) « Situation » : choisissez le n° de situation (C5) puis imprimez / exportez en PDF : quantités précédentes, du mois, cumulées, "
            "montants et décompte complet jusqu'au NET À PAYER TTC.",
        ]),
        ("2. Règles de calcul (modifiables dans « Marché »)", [
            "Retenue de garantie = % × travaux cumulés HT (0 si remplacée par une caution bancaire).",
            "Avance forfaitaire = % × montant du marché HT, versée avec la situation choisie ; remboursement linéaire entre le seuil de début et le seuil de fin "
            "(en % d'exécution du marché).",
            "Net du mois = net cumulé du mois − net cumulé du mois précédent ; TVA appliquée au net du mois.",
            "Ces règles sont courantes mais chaque contrat (CCAG, CCAP, FIDIC, contrat privé) peut prévoir autre chose : vérifiez votre contrat.",
        ]),
        ("3. Fichiers fournis", [
            "Situations-Travaux-EXEMPLE.xlsx : villa R+1, 20 postes, 6 mois d'attachements, situation n° 4 affichée.",
            "Situations-Travaux-VIERGE.xlsx : même classeur, vide, prêt pour votre chantier.",
        ]),
        ("4. Compatibilité et licence", [
            "Excel 2010+, LibreOffice Calc 7+, Google Sheets. Aucune macro. Feuilles protégées sans mot de passe.",
            "Licence d'utilisation personnelle ou interne à une entreprise. Revente ou redistribution du fichier interdite. © The Thinking Shelf.",
        ]),
    ])
    wb.active = 0
    wb.save(out)
    print("saved", out)
    return tot, dec0


from openpyxl.styles import Font
if __name__ == "__main__":
    d = sys.argv[1]
    build(f"{d}/Situations-Travaux-EXEMPLE.xlsx", True)
    build(f"{d}/Situations-Travaux-VIERGE.xlsx", False)
