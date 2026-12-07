"""Product 1 — dqe-villa-auto : DQE / BoQ for villas and small buildings (FR + EN)."""
import sys
from openpyxl import Workbook
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font
from common import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "dqe-villa-auto.xlsx"

# (code, fr, en, [ (fr, en, unit, qty, pu_djf) ])
LOTS = [
    ("1", "TERRASSEMENT", "EARTHWORKS", [
        ("Décapage de la terre végétale, ép. 20 cm", "Topsoil stripping, 20 cm thick", "m²", 180, 350),
        ("Fouilles en rigoles et en puits pour fondations", "Trench and pit excavation for footings", "m³", 65, 2800),
        ("Remblai compacté par couches de 20 cm", "Backfill compacted in 20 cm layers", "m³", 40, 2200),
        ("Évacuation des terres excédentaires", "Removal of surplus soil", "m³", 30, 1800),
    ]),
    ("2", "GROS ŒUVRE — BÉTON ARMÉ", "STRUCTURAL WORK — REINFORCED CONCRETE", [
        ("Béton de propreté dosé à 150 kg/m³, ép. 5 cm", "Blinding concrete 150 kg/m³, 5 cm", "m³", 4, 28000),
        ("Béton armé en fondations (semelles, longrines) dosé à 350 kg/m³", "RC foundations (footings, ground beams) 350 kg/m³", "m³", 28, 75000),
        ("Hérisson en moellons, ép. 20 cm", "Hardcore bed, 20 cm", "m²", 120, 3500),
        ("Dallage BA ép. 10 cm sur hérisson", "RC ground slab 10 cm on hardcore", "m²", 120, 9500),
        ("Poteaux et poutres en béton armé dosé à 350 kg/m³", "RC columns and beams 350 kg/m³", "m³", 22, 95000),
        ("Plancher à corps creux 16+4", "Hollow-block floor slab 16+4", "m²", 135, 16500),
        ("Escalier en béton armé", "RC staircase", "m³", 3.5, 110000),
    ]),
    ("3", "MAÇONNERIE", "BLOCKWORK", [
        ("Maçonnerie en agglos creux de 20 (murs extérieurs)", "20 cm hollow blockwork (external walls)", "m²", 260, 6200),
        ("Maçonnerie en agglos creux de 15 (cloisons)", "15 cm hollow blockwork (partitions)", "m²", 180, 5300),
        ("Chaînages et linteaux en béton armé", "RC tie beams and lintels", "ml", 140, 4800),
        ("Acrotère en agglos de 15, h = 60 cm", "Parapet in 15 cm blocks, h = 60 cm", "ml", 55, 4200),
    ]),
    ("4", "ENDUITS", "PLASTERING / RENDERING", [
        ("Enduit ciment intérieur 2 couches", "Internal cement plaster, 2 coats", "m²", 720, 2300),
        ("Enduit ciment extérieur 3 couches taloché", "External cement render, 3 coats, floated", "m²", 330, 3000),
        ("Enduit sous plafond", "Ceiling plaster", "m²", 240, 2600),
    ]),
    ("5", "CARRELAGE — REVÊTEMENTS", "TILING — FINISHES", [
        ("Chape de ragréage, ép. 4 cm", "Levelling screed, 4 cm", "m²", 225, 2400),
        ("Carrelage sol en grès cérame 60x60", "Porcelain floor tiles 60x60", "m²", 205, 7500),
        ("Plinthes assorties", "Matching skirting", "ml", 210, 1200),
        ("Faïence murale (salles d'eau, cuisine)", "Wall tiles (bathrooms, kitchen)", "m²", 75, 6500),
        ("Étanchéité de toiture-terrasse multicouche + protection", "Flat roof multi-layer waterproofing + protection", "m²", 125, 8500),
    ]),
    ("6", "MENUISERIE", "JOINERY / DOORS & WINDOWS", [
        ("Porte d'entrée métallique sécurisée 100x220", "Steel security entrance door 100x220", "u", 1, 180000),
        ("Portes intérieures bois isoplane 80x210", "Internal flush timber doors 80x210", "u", 9, 42000),
        ("Fenêtres aluminium coulissantes vitrées 120x120", "Aluminium sliding windows 120x120", "u", 12, 55000),
        ("Garde-corps métallique (escalier, balcon)", "Steel balustrade (stairs, balcony)", "ml", 14, 18000),
        ("Portail métallique 300x200", "Steel gate 300x200", "u", 1, 250000),
    ]),
    ("7", "PLOMBERIE — SANITAIRES", "PLUMBING — SANITARY", [
        ("Réseau d'alimentation eau froide/chaude PPR (forfait)", "Hot/cold water supply network PPR (lump sum)", "ens", 1, 280000),
        ("Réseau d'évacuation PVC EU/EV (forfait)", "PVC drainage network (lump sum)", "ens", 1, 220000),
        ("WC à l'anglaise complet", "Complete WC suite", "u", 3, 38000),
        ("Lavabo avec robinetterie", "Washbasin with taps", "u", 3, 28000),
        ("Douche (receveur + mitigeur)", "Shower (tray + mixer)", "u", 3, 45000),
        ("Évier de cuisine 2 bacs", "Double-bowl kitchen sink", "u", 1, 35000),
        ("Chauffe-eau électrique 100 L", "Electric water heater 100 L", "u", 2, 65000),
        ("Fosse septique + puisard (forfait)", "Septic tank + soakaway (lump sum)", "ens", 1, 450000),
    ]),
    ("8", "ÉLECTRICITÉ", "ELECTRICAL", [
        ("Tableau électrique équipé (disjoncteurs, différentiels)", "Distribution board (breakers, RCDs)", "ens", 1, 160000),
        ("Points lumineux (gaines, câbles, appareillage)", "Lighting points (conduits, cables, switches)", "u", 38, 7500),
        ("Prises de courant 16 A", "16 A socket outlets", "u", 45, 6500),
        ("Prises spécialisées climatisation 20/32 A", "Dedicated A/C outlets 20/32 A", "u", 8, 12000),
        ("Mise à la terre (piquet + câblette cuivre)", "Earthing (rod + copper conductor)", "ens", 1, 60000),
    ]),
    ("9", "PEINTURE", "PAINTING", [
        ("Peinture vinylique intérieure murs et plafonds, 2 couches", "Interior vinyl paint, walls and ceilings, 2 coats", "m²", 960, 1300),
        ("Peinture acrylique de façade, 2 couches", "Exterior acrylic facade paint, 2 coats", "m²", 330, 1900),
        ("Peinture glycéro sur menuiseries métalliques", "Alkyd paint on steelwork", "m²", 45, 2200),
    ]),
]

UNITS = '"m²,m³,ml,m,kg,t,u,ens,fft,h,j"'

T = {
    "fr": dict(
        title="DEVIS QUANTITATIF ESTIMATIF (DQE)",
        sub="Villa / petit bâtiment — sous-totaux par lot, TVA et TTC automatiques",
        heads=["N°", "Désignation des ouvrages", "Unité", "Quantité",
               "PU HT saisi\n(devise de saisie)", None, None, "Observations"],
        lot="LOT", subtotal="Sous-total", ht="TOTAL HT", tva="TVA", ttc="TOTAL TTC",
        recap="RÉCAPITULATIF PAR LOT", pct="% du total HT", amount="Montant HT",
        project="Projet :", client="Maître d'ouvrage :", place="Lieu :", date="Date :",
        cur="Devise d'affichage :", pu="PU HT", mt="Montant HT", disc=DISCLAIMER_FR,
        note="Prix d'exemple indicatifs (Djibouti, 2026) — à adapter à votre marché.",
        sign="Établi par :",
    ),
    "en": dict(
        title="BILL OF QUANTITIES (BoQ)",
        sub="Villa / small building — automatic subtotals per trade, VAT and grand total",
        heads=["No.", "Description of works", "Unit", "Quantity",
               "Unit rate entered\n(input currency)", None, None, "Remarks"],
        lot="BILL", subtotal="Subtotal", ht="TOTAL (excl. VAT)", tva="VAT", ttc="GRAND TOTAL (incl. VAT)",
        recap="SUMMARY BY TRADE", pct="% of total", amount="Amount excl. VAT",
        project="Project:", client="Client:", place="Location:", date="Date:",
        cur="Display currency:", pu="Rate", mt="Amount", disc=DISCLAIMER_EN,
        note="Indicative sample rates (Djibouti, 2026) — adjust to your market.",
        sign="Prepared by:",
    ),
}


def params_sheet(wb):
    ws = wb.create_sheet("Paramètres")
    ws.sheet_view.showGridLines = False
    title_block(ws, "PARAMÈTRES / SETTINGS", "Renseignez les cellules jaunes / fill in the yellow cells", 4)
    ws.column_dimensions["A"].width = 3
    ws.column_dimensions["B"].width = 42
    ws.column_dimensions["C"].width = 26
    ws.column_dimensions["D"].width = 50
    rows = [
        (5, "Projet / Project", "Villa R+1 — exemple", None),
        (6, "Maître d'ouvrage / Client", "M. et Mme Exemple", None),
        (7, "Lieu / Location", "Djibouti-ville", None),
        (8, "Date", "07/12/2026", None),
        (9, "Établi par / Prepared by", "Votre nom / Your name", None),
        (11, "Devise de saisie des prix / Input currency", "DJF", "Devise dans laquelle vous saisissez les PU"),
        (12, "Devise d'affichage / Display currency", "DJF", "Devise utilisée pour les montants et totaux"),
        (13, "Taux de TVA / VAT rate", 0.10, "Djibouti : 10 % (à vérifier selon votre cas)"),
    ]
    for r, lab, val, note in rows:
        style(ws.cell(row=r, column=2, value=lab), bold=True)
        c = ws.cell(row=r, column=3, value=val)
        inp(c, fmt="0.0%" if r == 13 else None, align="center")
        if note:
            style(ws.cell(row=r, column=4, value=note), size=8, italic=True, color="595959", border=False)
    list_validation(ws, '"DJF,USD,EUR"', "C11:C12")
    number_validation(ws, "C13", 0, 1)

    style(ws["B15"], bold=True, color="FFFFFF", bg=NAVY).value = "Devise / Currency"
    style(ws["C15"], bold=True, color="FFFFFF", bg=NAVY, align="center").value = "Valeur en DJF / Value in DJF"
    style(ws["D15"], bold=True, color="FFFFFF", bg=NAVY).value = "Source / note"
    for r, (cur, rate, note) in enumerate([
            ("DJF", 1, "Référence"),
            ("USD", 177.721, "Parité fixe DJF/USD (Banque Centrale de Djibouti)"),
            ("EUR", 205, "Taux indicatif — METTRE À JOUR avant usage")], start=16):
        style(ws.cell(row=r, column=2, value=cur), bold=True)
        inp(ws.cell(row=r, column=3, value=rate), fmt="#,##0.000", align="center")
        style(ws.cell(row=r, column=4, value=note), size=8, italic=True)
    style(ws["B20"], bold=True).value = "Facteur de conversion (calculé) / Conversion factor"
    c = ws["C20"]
    c.value = "=INDEX($C$16:$C$18,MATCH($C$11,$B$16:$B$18,0))/INDEX($C$16:$C$18,MATCH($C$12,$B$16:$B$18,0))"
    style(c, fmt="0.000000", align="center", bg=GREY)
    style(ws["D20"], size=8, italic=True, border=False).value = "Montant affiché = PU saisi × facteur"
    for nm, ref in [("Facteur", "$C$20"), ("TauxTVA", "$C$13"), ("Devise", "$C$12"),
                    ("DeviseSaisie", "$C$11"), ("Projet", "$C$5"), ("Client", "$C$6"),
                    ("Lieu", "$C$7"), ("DateDQE", "$C$8"), ("Auteur", "$C$9")]:
        wb.defined_names[nm] = DefinedName(nm, attr_text=f"'Paramètres'!{ref}")
    protect(ws)
    print_setup(ws, landscape=False)
    return ws


def dqe_sheet(wb, name, lang, filled, blank_rows=8):
    t = T[lang]
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    ncol = 8
    title_block(ws, t["title"], t["sub"] + ("" if not filled else "  —  " + t["note"]), ncol, t["disc"])
    widths = [7, 58, 8, 11, 16, 16, 18, 22]
    for lab, frm, r in [(t["project"], "=Projet", 5), (t["client"], "=Client", 6)]:
        style(ws.cell(row=r, column=1, value=lab), bold=True, border=False)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        style(ws.cell(row=r, column=2, value=frm), border=False)
    for lab, frm, r in [(t["place"], "=Lieu", 5), (t["date"], "=DateDQE", 6)]:
        style(ws.cell(row=r, column=5, value=lab), bold=True, border=False, align="right")
        style(ws.cell(row=r, column=6, value=frm), border=False)
    style(ws.cell(row=5, column=7, value=t["cur"]), bold=True, border=False, align="right")
    style(ws.cell(row=5, column=8, value="=Devise"), bold=True, color=ORANGE, border=False)
    style(ws.cell(row=6, column=7, value=t["sign"]), bold=True, border=False, align="right")
    style(ws.cell(row=6, column=8, value="=Auteur"), border=False)
    heads = list(t["heads"])
    hr = 8
    header_row(ws, hr, heads, widths, height=34)
    ws.cell(row=hr, column=5).value = f'="{t["heads"][4].split(chr(10))[0]}"&CHAR(10)&"("&DeviseSaisie&")"'
    ws.cell(row=hr, column=6).value = f'="{t["pu"]}"&CHAR(10)&"("&Devise&")"'
    ws.cell(row=hr, column=7).value = f'="{t["mt"]}"&CHAR(10)&"("&Devise&")"'
    r = hr + 1
    first = r
    sub_cells = []
    for code, fr, en, items in LOTS:
        lotname = fr if lang == "fr" else en
        style(ws.cell(row=r, column=1, value=code), bold=True, bg=LOTFILL, align="center")
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=ncol)
        style(ws.cell(row=r, column=2, value=f"{t['lot']} {code} — {lotname}"), bold=True, bg=LOTFILL)
        for col in range(3, ncol + 1):
            style(ws.cell(row=r, column=col), bg=LOTFILL)
        r += 1
        start = r
        rows = items if filled else [None] * blank_rows
        for i, it in enumerate(rows, 1):
            if it:
                d_fr, d_en, u, q, pu = it
                vals = (f"{code}.{i}", d_fr if lang == "fr" else d_en, u, q, pu)
            else:
                vals = (None, None, None, None, None)
            inp(ws.cell(row=r, column=1, value=vals[0]), align="center")
            inp(ws.cell(row=r, column=2, value=vals[1]), wrap=True)
            inp(ws.cell(row=r, column=3, value=vals[2]), align="center")
            inp(ws.cell(row=r, column=4, value=vals[3]), fmt="#,##0.00", align="right")
            inp(ws.cell(row=r, column=5, value=vals[4]), fmt="#,##0.00", align="right")
            style(ws.cell(row=r, column=6, value=f'=IF(E{r}="","",E{r}*Facteur)'), fmt="#,##0.00", align="right")
            style(ws.cell(row=r, column=7, value=f'=IF(OR(D{r}="",E{r}=""),"",ROUND(D{r}*E{r}*Facteur,2))'),
                  fmt="#,##0.00", align="right")
            inp(ws.cell(row=r, column=8), wrap=True)
            r += 1
        end = r - 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        style(ws.cell(row=r, column=1, value=f"{t['subtotal']} {t['lot']} {code} — {lotname}"),
              bold=True, bg=GREY, align="right")
        for col in range(2, 7):
            style(ws.cell(row=r, column=col), bg=GREY)
        style(ws.cell(row=r, column=7, value=f"=SUBTOTAL(9,G{start}:G{end})"), bold=True, bg=GREY,
              fmt="#,##0.00", align="right")
        style(ws.cell(row=r, column=8), bg=GREY)
        sub_cells.append((code, lotname, r))
        r += 1
    last = r - 1
    r += 1
    tot = {}
    for key, frm in [("ht", f"=SUBTOTAL(9,G{first}:G{last})"), ("tva", None), ("ttc", None)]:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        lab = t[key]
        if key == "tva":
            ws.cell(row=r, column=1).value = f'="{t["tva"]} "&TEXT(TauxTVA,"0.0%")'
            frm = f"=ROUND(G{tot['ht']}*TauxTVA,2)"
        else:
            ws.cell(row=r, column=1).value = lab
        if key == "ttc":
            frm = f"=G{tot['ht']}+G{tot['tva']}"
        style(ws.cell(row=r, column=1), bold=True, bg=TOTFILL if key == "ttc" else GREY, align="right",
              size=11 if key == "ttc" else 10)
        for col in range(2, 7):
            style(ws.cell(row=r, column=col), bg=TOTFILL if key == "ttc" else GREY)
        style(ws.cell(row=r, column=7, value=frm), bold=True, fmt="#,##0.00", align="right",
              bg=TOTFILL if key == "ttc" else GREY, size=11 if key == "ttc" else 10)
        style(ws.cell(row=r, column=8, value="=Devise"), bold=True, bg=TOTFILL if key == "ttc" else GREY)
        tot[key] = r
        r += 1
    # recap
    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    style(ws.cell(row=r, column=1, value=t["recap"]), bold=True, color="FFFFFF", bg=NAVY, align="center")
    r += 1
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
    style(ws.cell(row=r, column=1, value=t["lot"]), bold=True, bg=GREY, align="center")
    style(ws.cell(row=r, column=2, value=""), bg=GREY)
    style(ws.cell(row=r, column=7, value=f'="{t["amount"]} ("&Devise&")"'), bold=True, bg=GREY, align="center")
    style(ws.cell(row=r, column=8, value=t["pct"]), bold=True, bg=GREY, align="center")
    r += 1
    for code, lotname, sr in sub_cells:
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
        style(ws.cell(row=r, column=1, value=code), align="center")
        style(ws.cell(row=r, column=2, value=lotname))
        style(ws.cell(row=r, column=7, value=f"=G{sr}"), fmt="#,##0.00", align="right")
        style(ws.cell(row=r, column=8, value=f"=IF($G${tot['ht']}=0,0,G{r}/$G${tot['ht']})"), fmt="0.0%", align="center")
        r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    style(ws.cell(row=r, column=1, value=t["ht"]), bold=True, bg=GREY, align="right")
    style(ws.cell(row=r, column=7, value=f"=SUM(G{r-len(sub_cells)}:G{r-1})"), bold=True, bg=GREY, fmt="#,##0.00", align="right")
    style(ws.cell(row=r, column=8, value=f"=SUM(H{r-len(sub_cells)}:H{r-1})"), bold=True, bg=GREY, fmt="0.0%", align="center")
    r += 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
    style(ws.cell(row=r, column=1, value="Visa / Signature :"), bold=True, border=False)
    style(ws.cell(row=r, column=5, value="Cachet / Stamp :"), bold=True, border=False)
    list_validation(ws, UNITS, f"C{first}:C{last}")
    number_validation(ws, f"D{first}:E{last}", 0, 1e12)
    ws.freeze_panes = ws.cell(row=hr + 1, column=1)
    protect(ws)
    print_setup(ws, landscape=False, title_rows=f"{hr}:{hr}",
                footer=f"{BRAND} — {t['disc']}")
    ws.print_area = f"A1:H{r}"
    return ws, tot


wb = Workbook()
wb.remove(wb.active)
params_sheet(wb)
dqe_sheet(wb, "DQE Exemple", "fr", True)
dqe_sheet(wb, "DQE Vierge", "fr", False)
dqe_sheet(wb, "EN BoQ Example", "en", True)
dqe_sheet(wb, "EN BoQ Blank", "en", False)
guide_sheet(wb, "DQE automatique — Villa / petit bâtiment : mode d'emploi", [
    ("1. Démarrer", [
        "1) Onglet « Paramètres » : saisissez le projet, le client, le lieu, la date et votre nom (cellules jaunes).",
        "2) Choisissez la devise de saisie des prix (DJF, USD ou EUR) et la devise d'affichage des montants. "
        "Mettez à jour le taux EUR/DJF avant usage (le taux USD/DJF est une parité fixe).",
        "3) Vérifiez le taux de TVA (10 % par défaut pour Djibouti — à adapter à votre pays/marché).",
    ]),
    ("2. Remplir le DQE", [
        "Onglet « DQE Vierge » : 9 lots prêts (terrassement, gros œuvre, maçonnerie, enduits, carrelage, menuiserie, "
        "plomberie, électricité, peinture), 8 lignes par lot. Saisissez N°, désignation, unité (liste), quantité et PU HT.",
        "Les colonnes PU affiché, Montant HT, sous-totaux par lot, total HT, TVA, TTC et le récapitulatif par lot se calculent seuls.",
        "L'onglet « DQE Exemple » montre une villa R+1 complète avec des prix indicatifs — à adapter à votre marché.",
        "Version anglaise : onglets « EN BoQ Example » et « EN BoQ Blank » (mêmes calculs, mêmes paramètres).",
    ]),
    ("3. Ajouter des lignes ou des lots", [
        "Les feuilles sont protégées SANS mot de passe pour éviter d'effacer une formule par erreur. "
        "Excel : Révision > Ôter la protection de la feuille. LibreOffice : Outils > Protéger la feuille (décocher). Google Sheets : la protection n'est pas importée.",
        "Pour ajouter une ligne : insérez-la AU MILIEU d'un lot (pas après la dernière ligne), puis recopiez une ligne complète au-dessus — "
        "le sous-total SUBTOTAL l'inclura automatiquement. Reprotégez ensuite la feuille.",
    ]),
    ("4. Imprimer / exporter en PDF", [
        "Mise en page A4 portrait, ajustée à 1 page en largeur, en-têtes de colonnes répétés sur chaque page. "
        "Fichier > Imprimer > choisir l'onglet, ou Exporter au format PDF.",
    ]),
    ("5. Compatibilité", [
        "Microsoft Excel 2010 et plus récent, LibreOffice Calc 7+, Google Sheets (importer le fichier .xlsx). Aucune macro.",
    ]),
    ("6. Licence", [
        "Licence d'utilisation personnelle ou interne à une entreprise. Vous pouvez utiliser le modèle pour vos propres projets et clients. "
        "Revente, redistribution ou partage du fichier vierge interdits. © The Thinking Shelf.",
    ]),
])
wb.active = 0
wb.save(OUT)
print("saved", OUT)
