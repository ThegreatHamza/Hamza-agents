"""Product 2 — sous-detail-prix : unit-rate build-up calculator (FR, with EN labels)."""
import sys
from openpyxl import Workbook
from openpyxl.workbook.defined_name import DefinedName
from common import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "sous-detail-prix.xlsx"

MAT, MO, MAT_E = "Matériau", "Main-d'œuvre", "Matériel"
LIB = [
    ("M01", "Ciment CEM II 42.5 — sac 50 kg", MAT, "sac", 1700),
    ("M02", "Sable lavé", MAT, "m³", 4500),
    ("M03", "Gravier concassé 5/15 – 15/25", MAT, "m³", 6500),
    ("M04", "Eau de gâchage (livrée)", MAT, "m³", 400),
    ("M05", "Acier HA Fe E500", MAT, "kg", 180),
    ("M06", "Fil d'attache recuit", MAT, "kg", 400),
    ("M07", "Bois de coffrage (amorti sur 4 réemplois)", MAT, "m²", 1200),
    ("M08", "Pointes", MAT, "kg", 350),
    ("M09", "Huile de décoffrage", MAT, "L", 500),
    ("M10", "Agglo creux 15x20x40", MAT, "u", 140),
    ("M11", "Agglo creux 20x20x40", MAT, "u", 170),
    ("M12", "Moellons", MAT, "m³", 5000),
    ("M13", "Carreau grès cérame 40x40 (casse incluse)", MAT, "m²", 3500),
    ("M14", "Faïence murale 25x40", MAT, "m²", 3000),
    ("M15", "Colle carrelage — sac 25 kg", MAT, "sac", 1800),
    ("M16", "Joint carrelage", MAT, "kg", 500),
    ("M17", "Peinture vinylique", MAT, "L", 900),
    ("M18", "Impression / sous-couche", MAT, "L", 800),
    ("M19", "Enduit de rebouchage", MAT, "kg", 300),
    ("M20", "Peinture glycéro", MAT, "L", 1600),
    ("M21", "Primaire antirouille", MAT, "L", 1400),
    ("O01", "Chef d'équipe", MO, "h", 700),
    ("O02", "Maçon / coffreur qualifié", MO, "h", 500),
    ("O03", "Ferrailleur", MO, "h", 500),
    ("O04", "Carreleur", MO, "h", 550),
    ("O05", "Peintre", MO, "h", 500),
    ("O06", "Manœuvre", MO, "h", 300),
    ("E01", "Bétonnière 350 L (carburant compris)", MAT_E, "h", 1800),
    ("E02", "Aiguille vibrante", MAT_E, "h", 800),
    ("E03", "Plaque vibrante / compacteur", MAT_E, "h", 1200),
    ("E04", "Pelle hydraulique avec conducteur", MAT_E, "h", 15000),
    ("E05", "Camion benne 10 m³ avec chauffeur", MAT_E, "h", 8000),
    ("E06", "Petit matériel et outillage (forfait en DJF)", MAT_E, "DJF", 1),
]
N = {code: name for code, name, *_ in LIB}

ITEMS = [
    ("SD01", "Béton de propreté dosé à 150 kg/m³", "m³", [("M01", 3), ("M02", 0.45), ("M03", 0.85), ("M04", 0.15), ("O01", 0.5), ("O02", 2), ("O06", 6), ("E01", 0.7), ("E06", 300)]),
    ("SD02", "Béton dosé à 350 kg/m³ pour BA (hors acier et coffrage)", "m³", [("M01", 7), ("M02", 0.40), ("M03", 0.80), ("M04", 0.18), ("O01", 1), ("O02", 3), ("O06", 8), ("E01", 0.8), ("E02", 0.8), ("E06", 500)]),
    ("SD03", "Béton dosé à 300 kg/m³ pour dallage", "m³", [("M01", 6), ("M02", 0.42), ("M03", 0.82), ("M04", 0.17), ("O01", 0.8), ("O02", 3), ("O06", 7), ("E01", 0.8), ("E02", 0.5), ("E06", 400)]),
    ("SD04", "Armatures HA façonnées et posées", "kg", [("M05", 1.05), ("M06", 0.01), ("O03", 0.04), ("O06", 0.03)]),
    ("SD05", "Coffrage bois ordinaire (fondations, poteaux, poutres)", "m²", [("M07", 1), ("M08", 0.15), ("M09", 0.1), ("O02", 1.2), ("O06", 0.8), ("E06", 100)]),
    ("SD06", "Maçonnerie en agglos creux de 15", "m²", [("M10", 12.5), ("M01", 0.35), ("M02", 0.03), ("M04", 0.01), ("O02", 0.8), ("O06", 0.8), ("E06", 50)]),
    ("SD07", "Maçonnerie en agglos creux de 20", "m²", [("M11", 12.5), ("M01", 0.45), ("M02", 0.04), ("M04", 0.012), ("O02", 0.9), ("O06", 0.9), ("E06", 50)]),
    ("SD08", "Enduit ciment intérieur 2 couches, ép. 15 mm", "m²", [("M01", 0.18), ("M02", 0.02), ("M04", 0.005), ("O02", 0.45), ("O06", 0.35), ("E06", 40)]),
    ("SD09", "Enduit ciment extérieur 3 couches, ép. 20 mm", "m²", [("M01", 0.22), ("M02", 0.025), ("M04", 0.006), ("O02", 0.6), ("O06", 0.45), ("E06", 60)]),
    ("SD10", "Chape ciment dosée à 350 kg/m³, ép. 4 cm", "m²", [("M01", 0.28), ("M02", 0.045), ("M04", 0.008), ("O02", 0.3), ("O06", 0.3), ("E06", 40)]),
    ("SD11", "Carrelage sol grès cérame 40x40 collé, joints compris", "m²", [("M13", 1), ("M15", 0.2), ("M16", 0.4), ("O04", 0.8), ("O06", 0.4), ("E06", 60)]),
    ("SD12", "Faïence murale 25x40 collée, joints compris", "m²", [("M14", 1.05), ("M15", 0.2), ("M16", 0.3), ("O04", 1.0), ("O06", 0.4), ("E06", 60)]),
    ("SD13", "Fouilles en rigoles à l'engin, terrain ordinaire", "m³", [("O01", 0.02), ("O06", 0.3), ("E04", 0.06)]),
    ("SD14", "Remblai compacté par couches de 20 cm", "m³", [("M04", 0.05), ("O01", 0.05), ("O06", 0.8), ("E03", 0.15)]),
    ("SD15", "Hérisson en moellons, ép. 20 cm", "m²", [("M12", 0.22), ("O02", 0.3), ("O06", 0.6)]),
    ("SD16", "Peinture vinylique 2 couches sur enduit (impression comprise)", "m²", [("M18", 0.12), ("M17", 0.25), ("M19", 0.1), ("O05", 0.25), ("O06", 0.05)]),
    ("SD17", "Peinture glycéro 2 couches sur métal (antirouille compris)", "m²", [("M21", 0.12), ("M20", 0.25), ("O05", 0.4), ("E06", 30)]),
]

LIB_FIRST, LIB_ROWS = 6, 80   # library rows 6..85


def lib_sheet(wb):
    ws = wb.create_sheet("Bibliothèque")
    ws.sheet_view.showGridLines = False
    title_block(ws, "BIBLIOTHÈQUE DES RESSOURCES / RESOURCE LIBRARY",
                "Prix unitaires HT de base — EXEMPLES INDICATIFS (Djibouti, 2026) : À ADAPTER à vos fournisseurs et à votre marché.", 6)
    header_row(ws, 5, ["Code", "Désignation / Resource", "Type", "Unité / Unit",
                       "Prix unitaire HT\n(devise)", "Source / date du prix"],
               [9, 50, 16, 11, 17, 34])
    for i in range(LIB_ROWS):
        r = LIB_FIRST + i
        row = LIB[i] if i < len(LIB) else (None,) * 5
        inp(ws.cell(row=r, column=1, value=row[0]), align="center")
        inp(ws.cell(row=r, column=2, value=row[1]))
        inp(ws.cell(row=r, column=3, value=row[2]))
        inp(ws.cell(row=r, column=4, value=row[3]), align="center")
        inp(ws.cell(row=r, column=5, value=row[4]), fmt="#,##0.00", align="right")
        inp(ws.cell(row=r, column=6, value="Exemple — à adapter" if row[0] else None))
    end = LIB_FIRST + LIB_ROWS - 1
    list_validation(ws, f'"{MAT},{MO},{MAT_E}"', f"C{LIB_FIRST}:C{end}")
    number_validation(ws, f"E{LIB_FIRST}:E{end}", 0, 1e12)
    for nm, col in [("LibNom", "B"), ("LibType", "C"), ("LibUnite", "D"), ("LibPrix", "E")]:
        wb.defined_names[nm] = DefinedName(nm, attr_text=f"'Bibliothèque'!${col}${LIB_FIRST}:${col}${end}")
    ws.freeze_panes = "A6"
    protect(ws)
    print_setup(ws, landscape=False, title_rows="5:5")


def k_sheet(wb):
    ws = wb.create_sheet("Coefficient K")
    ws.sheet_view.showGridLines = False
    title_block(ws, "COEFFICIENT DE VENTE K / MARK-UP COEFFICIENT",
                "Prix de vente HT = Déboursé sec × K", 4)
    for col, w in zip("ABCD", [3, 52, 16, 60]):
        ws.column_dimensions[col].width = w
    rows = [
        (5, "Devise des prix / Currency", "DJF", None, "Libellé affiché dans les feuilles"),
        (6, "Frais de chantier (installation, encadrement, gardiennage…)", 0.08, "0.0%", "Frais propres au chantier"),
        (7, "Frais généraux de l'entreprise (siège)", 0.07, "0.0%", "Loyer, administration, assurances…"),
        (8, "Aléas et imprévus", 0.03, "0.0%", "Risques prix / quantités"),
        (9, "Bénéfice", 0.10, "0.0%", "Marge nette visée"),
    ]
    for r, lab, v, fmt, note in rows:
        style(ws.cell(row=r, column=2, value=lab), bold=True)
        inp(ws.cell(row=r, column=3, value=v), fmt=fmt, align="center")
        style(ws.cell(row=r, column=4, value=note), size=8, italic=True, color="595959")
    number_validation(ws, "C6:C9", 0, 2)
    style(ws["B11"], bold=True, bg=TOTFILL, size=12).value = "Coefficient K = (1+FC)×(1+FG)×(1+A)×(1+B)"
    style(ws["C11"], bold=True, bg=TOTFILL, size=12, fmt="0.0000", align="center").value = "=(1+C6)*(1+C7)*(1+C8)*(1+C9)"
    style(ws["D11"], size=8, italic=True).value = "Calculé automatiquement — formule protégée"
    style(ws["B13"], bold=True).value = "Contrôle : marge totale sur prix de vente"
    style(ws["C13"], fmt="0.0%", align="center").value = "=1-1/C11"
    style(ws["D13"], size=8, italic=True).value = "Part du prix de vente qui n'est pas du déboursé sec"
    ws["B15"].value = ("Variante courante : certains bureaux d'études utilisent K = 1/(1 − (FG + B)). "
                       "Adaptez les taux ci-dessus pour retrouver le K habituel de votre entreprise.")
    style(ws["B15"], size=9, italic=True, wrap=True, border=False)
    ws.merge_cells("B15:D15")
    ws.row_dimensions[15].height = 30
    wb.defined_names["CoefK"] = DefinedName("CoefK", attr_text="'Coefficient K'!$C$11")
    wb.defined_names["DeviseSDP"] = DefinedName("DeviseSDP", attr_text="'Coefficient K'!$C$5")
    protect(ws)
    print_setup(ws, landscape=False)


def block(ws, r, code, name, unit, comps, spare):
    """Write one sous-détail block starting at row r. Returns (next_row, refs)."""
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    inp(ws.cell(row=r, column=1, value=code), align="center")
    ws.cell(row=r, column=1).font = f(11, True, "0000FF")
    inp(ws.cell(row=r, column=2, value=name))
    ws.cell(row=r, column=2).font = f(11, True, "0000FF")
    for c in (3, 4):
        style(ws.cell(row=r, column=c), bg=INPUT)
    style(ws.cell(row=r, column=5, value="Unité d'ouvrage :"), bold=True, bg=LOTFILL, align="right")
    inp(ws.cell(row=r, column=6, value=unit), align="center")
    ws.cell(row=r, column=6).font = f(11, True, "0000FF")
    ws.row_dimensions[r].height = 20
    hr = r + 1
    for i, lab in enumerate(["Type", "Ressource (liste)", "Unité", "Quantité pour\n1 unité d'ouvrage",
                             "Prix unitaire", "Montant"], 1):
        style(ws.cell(row=hr, column=i, value=lab), bold=True, color="FFFFFF", bg=NAVY, align="center", wrap=True)
    ws.cell(row=hr, column=5).value = '="Prix unitaire ("&DeviseSDP&")"'
    ws.cell(row=hr, column=6).value = '="Montant ("&DeviseSDP&")"'
    ws.row_dimensions[hr].height = 28
    first = hr + 1
    rows = list(comps) + [None] * spare
    for i, comp in enumerate(rows):
        rr = first + i
        nm, q = (N[comp[0]], comp[1]) if comp else (None, None)
        style(ws.cell(row=rr, column=1, value=f'=IF(B{rr}="","",IFERROR(INDEX(LibType,MATCH(B{rr},LibNom,0)),"?"))'), size=9)
        inp(ws.cell(row=rr, column=2, value=nm))
        style(ws.cell(row=rr, column=3, value=f'=IF(B{rr}="","",IFERROR(INDEX(LibUnite,MATCH(B{rr},LibNom,0)),"?"))'), align="center")
        inp(ws.cell(row=rr, column=4, value=q), fmt="#,##0.000", align="right")
        style(ws.cell(row=rr, column=5, value=f'=IF(B{rr}="","",IFERROR(INDEX(LibPrix,MATCH(B{rr},LibNom,0)),0))'), fmt="#,##0.00", align="right")
        style(ws.cell(row=rr, column=6, value=f'=IF(OR(B{rr}="",D{rr}=""),0,D{rr}*E{rr})'), fmt="#,##0.00", align="right")
    last = first + len(rows) - 1
    list_validation(ws, "LibNom", f"B{first}:B{last}", "Choisissez une ressource de la Bibliothèque")
    number_validation(ws, f"D{first}:D{last}", 0, 1e9)
    r = last + 1
    refs = {}
    for key, lab, frm in [
        ("mat", "Matériaux", f'=SUMIF(A{first}:A{last},"{MAT}",F{first}:F{last})'),
        ("mo", "Main-d'œuvre", f'=SUMIF(A{first}:A{last},"{MO}",F{first}:F{last})'),
        ("eq", "Matériel", f'=SUMIF(A{first}:A{last},"{MAT_E}",F{first}:F{last})'),
        ("ds", "DÉBOURSÉ SEC (DS) par unité", f"=SUM(F{first}:F{last})"),
        ("k", "Coefficient K", "=CoefK"),
        ("pv", "PRIX DE VENTE HT par unité = DS × K", None),
    ]:
        if key == "pv":
            frm = f"=ROUND(F{refs['ds']}*F{refs['k']},0)"
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
        bg = TOTFILL if key == "pv" else (GREY if key in ("ds", "k") else None)
        style(ws.cell(row=r, column=1, value=lab), bold=key in ("ds", "pv"), align="right", bg=bg)
        for c in range(2, 6):
            style(ws.cell(row=r, column=c), bg=bg)
        style(ws.cell(row=r, column=6, value=frm), bold=key in ("ds", "pv"), bg=bg, align="right",
              fmt="0.0000" if key == "k" else "#,##0.00", size=11 if key == "pv" else 10)
        refs[key] = r
        r += 1
    if comps and spare is not None:
        pass
    refs["head"] = hr - 1
    return r + 1, refs


def sd_sheet(wb, name, items, spare, blanks=0, blank_rows=10):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    title_block(ws, "SOUS-DÉTAILS DE PRIX / UNIT RATE BUILD-UP",
                "Matériaux + main-d'œuvre + matériel = déboursé sec ; × coefficient K = prix de vente HT. "
                "Prix d'exemple « À ADAPTER ».", 6)
    for col, w in zip("ABCDEF", [14, 52, 9, 16, 16, 18]):
        ws.column_dimensions[col].width = w
    r = 5
    out = []
    for code, nm, unit, comps in items:
        r, refs = block(ws, r, code, nm, unit, comps, spare)
        out.append(refs)
    for i in range(blanks):
        r, refs = block(ws, r, None, None, None, [], blank_rows)
        out.append(refs)
    ws.freeze_panes = "A5"
    protect(ws)
    print_setup(ws, landscape=False, footer=f"{BRAND} — {DISCLAIMER_FR}")
    return ws, out


def bpu_sheet(wb, sections):
    ws = wb.create_sheet("Bordereau des prix")
    ws.sheet_view.showGridLines = False
    title_block(ws, "BORDEREAU DES PRIX UNITAIRES / UNIT RATE SCHEDULE",
                "Synthèse automatique des sous-détails (aucune saisie dans cette feuille)", 9)
    heads = ["Code", "Désignation", "Unité", "Matériaux", "Main-d'œuvre", "Matériel",
             "Déboursé sec", "K", "Prix de vente HT"]
    header_row(ws, 5, heads, [8, 50, 8, 13, 13, 13, 14, 8, 16])
    ws["I5"].value = '="Prix de vente HT ("&DeviseSDP&")"'
    r = 6
    for sheet, refs in sections:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
        style(ws.cell(row=r, column=1, value=sheet), bold=True, bg=LOTFILL)
        r += 1
        q = f"'{sheet}'!"
        for rf in refs:
            h = rf["head"]
            style(ws.cell(row=r, column=1, value=f'=IF({q}A{h}="","",{q}A{h})'), align="center")
            style(ws.cell(row=r, column=2, value=f'=IF({q}B{h}="","",{q}B{h})'), wrap=True)
            style(ws.cell(row=r, column=3, value=f'=IF({q}F{h}="","",{q}F{h})'), align="center")
            for col, key in zip("DEFGHI", ["mat", "mo", "eq", "ds", "k", "pv"]):
                style(ws[f"{col}{r}"], fmt="0.0000" if key == "k" else "#,##0", align="right",
                      bold=key == "pv", bg=TOTFILL if key == "pv" else None, color="008000").value = f"={q}F{rf[key]}"
            r += 1
    ws.freeze_panes = "A6"
    protect(ws)
    print_setup(ws, landscape=True, title_rows="5:5", footer=f"{BRAND} — {DISCLAIMER_FR}")


wb = Workbook()
wb.remove(wb.active)
k_sheet(wb)
lib_sheet(wb)
_, ex = sd_sheet(wb, "Sous-détails Exemple", ITEMS, spare=2)
_, bl = sd_sheet(wb, "Sous-détails Vierge", [], spare=0, blanks=10, blank_rows=12)
bpu_sheet(wb, [("Sous-détails Exemple", ex), ("Sous-détails Vierge", bl)])
guide_sheet(wb, "Sous-détail de prix — mode d'emploi / user guide", [
    ("1. Principe", [
        "Pour chaque ouvrage (1 m³ de béton, 1 m² de maçonnerie…), listez les ressources consommées pour UNE unité d'ouvrage : "
        "matériaux, heures de main-d'œuvre, heures de matériel. Le total est le DÉBOURSÉ SEC (DS).",
        "Prix de vente HT = DS × K. Le coefficient K regroupe frais de chantier, frais généraux, aléas et bénéfice (onglet « Coefficient K »).",
    ]),
    ("2. Étapes", [
        "1) Onglet « Coefficient K » : saisissez la devise et vos taux (cellules jaunes). K se calcule seul.",
        "2) Onglet « Bibliothèque » : remplacez les prix d'exemple par VOS prix fournisseurs et VOS taux horaires (main-d'œuvre chargée). "
        "Ajoutez vos ressources dans les lignes vides (jusqu'à 80 ressources). Notez la source et la date de chaque prix.",
        "3) Onglet « Sous-détails Exemple » : 17 ouvrages pré-remplis (bétons dosés 150/300/350, armatures, coffrage, agglos 15/20, enduits, chape, "
        "carrelage, faïence, fouilles, remblai, hérisson, peintures). Modifiez les quantités/rendements selon vos méthodes.",
        "4) Onglet « Sous-détails Vierge » : 10 fiches vides de 12 lignes pour vos propres ouvrages. Choisissez la ressource dans la liste déroulante : "
        "type, unité et prix se remplissent automatiquement.",
        "5) Onglet « Bordereau des prix » : synthèse automatique de tous les prix (à copier dans votre DQE ou BPU).",
    ]),
    ("3. Bon à savoir", [
        "Les prix d'exemple sont INDICATIFS (Djibouti, 2026) et doivent être adaptés : ils ne constituent pas une offre de prix.",
        "Un « ? » dans la colonne Type ou Unité signifie que la ressource n'existe plus dans la Bibliothèque (nom modifié).",
        "Le béton armé complet = béton (SD02) + armatures (SD04 × kg/m³) + coffrage (SD05 × m²/m³).",
        "Feuilles protégées sans mot de passe (Révision > Ôter la protection) pour ajouter des lignes si besoin.",
    ]),
    ("4. Compatibilité et licence", [
        "Excel 2010+, LibreOffice Calc 7+, Google Sheets. Aucune macro.",
        "Licence d'utilisation personnelle ou interne à une entreprise. Revente ou redistribution du fichier interdite. © The Thinking Shelf.",
    ]),
])
wb.active = 0
wb.save(OUT)
print("saved", OUT)
