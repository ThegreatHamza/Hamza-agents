# -*- coding: utf-8 -*-
"""Pack 1 — Modèle Excel « feuille de métré » avec formules."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

NAVY = "1F3A5F"
F_IN = PatternFill("solid", fgColor="FFF4D6")
F_HEAD = PatternFill("solid", fgColor=NAVY)
F_TOT = PatternFill("solid", fgColor="E8EEF5")
F_ART = PatternFill("solid", fgColor="EEF3EA")
TH = Side(style="thin", color="8A9BB0")
B = Border(left=TH, right=TH, top=TH, bottom=TH)
FONT = "Arial"


def f(bold=False, color="000000", size=10, italic=False):
    return Font(name=FONT, bold=bold, color=color, size=size, italic=italic)


def head(ws, row, labels, widths=None):
    for i, lab in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=lab)
        c.font = f(True, "FFFFFF"); c.fill = F_HEAD; c.border = B
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + i)].width = w


def title(ws, text, sub):
    ws["A1"] = text; ws["A1"].font = f(True, NAVY, 14)
    ws["A2"] = sub; ws["A2"].font = f(False, "555555", 9, True)


# Exemple : fil rouge du pack (bâtiment 10,40 × 8,20, murs 20)
METRE = [
    # (art, désignation, unité, signe, nb, L, l, h)
    ("1.1", "Fouille en rigole — murs extérieurs (L = P axe)", "m³", "+", 1, 36.40, 0.60, 0.80),
    ("1.2", "Béton de propreté ép. 5 cm", "m³", "+", 1, 36.40, 0.60, 0.05),
    ("1.3", "Béton de semelle filante 0,50 × 0,25", "m³", "+", 1, 36.40, 0.50, 0.25),
    ("2.1", "Maçonnerie agglos 20 — murs extérieurs", "m²", "+", 1, 36.40, None, 3.00),
    ("2.1", "   à déduire : porte P1", "m²", "-", 1, 0.90, None, 2.10),
    ("2.1", "   à déduire : fenêtres F1", "m²", "-", 4, 1.20, None, 1.20),
    ("2.2", "Maçonnerie agglos 15 — refends (entre nus)", "m²", "+", 1, 13.80, None, 3.00),
    ("2.2", "   à déduire : portes P2", "m²", "-", 2, 0.80, None, 2.10),
    ("3.1", "Carrelage 60 × 60 — séjour", "m²", "+", 1, 3.85, 7.80, None),
    ("3.1", "Carrelage 60 × 60 — chambre 1", "m²", "+", 1, 6.00, 3.60, None),
    ("3.1", "Carrelage 60 × 60 — chambre 2", "m²", "+", 1, 6.00, 4.05, None),
]
ARTS = [("1.1", "Fouille en rigole", "m³", 3000), ("1.2", "Béton de propreté", "m³", 35000),
        ("1.3", "Béton de semelle filante", "m³", 45000), ("2.1", "Maçonnerie agglos 20", "m²", 6500),
        ("2.2", "Maçonnerie agglos 15", "m²", 5500), ("3.1", "Carrelage 60 × 60 fourni et posé", "m²", 4500)]
N_METRE = 120


def build(path):
    wb = Workbook()
    # ---------------- Mode d'emploi
    ws = wb.active; ws.title = "Mode d'emploi"
    title(ws, "FEUILLE DE MÉTRÉ — Modèle Excel", "Pack « Métré du bâtiment » — The Thinking Shelf — v1")
    lines = [
        ("1. Onglet « Métré »", "Une ligne = un calcul partiel. Tapez le N° d'article sur CHAQUE ligne (même pour les déductions)."),
        ("", "Colonne Signe : « + » pour un plein, « - » pour une déduction (porte, fenêtre…)."),
        ("", "Laissez vide une dimension inutile : elle vaut 1 (ex. un mur en m² n'a pas de largeur)."),
        ("", "La quantité partielle est calculée et arrondie à 2 décimales automatiquement."),
        ("2. Onglet « Récap-DQE »", "Tapez les N° d'articles, la désignation, l'unité et le prix unitaire (PU)."),
        ("", "La quantité totale de chaque article est additionnée automatiquement depuis « Métré » (SOMME.SI)."),
        ("", "Montant = Quantité × PU. Taux de taxe modifiable (cellule jaune)."),
        ("3. Onglet « Aciers »", "Nomenclature : repère, diamètre, nombre, longueur → masse (0,006165 × d²) et barres de 12 m."),
        ("4. Onglet « Matériaux »", "Petits calculateurs : béton dosé, agglos, carrelage, peinture."),
        ("Code couleur", "Cellules JAUNES = à remplir. Cellules blanches = formules (ne pas effacer)."),
        ("Exemple", "Les lignes déjà remplies reprennent le « fil rouge » du pack (bâtiment 10,40 × 8,20). Effacez-les "
                    "(cellules jaunes seulement) pour votre projet."),
        ("Attention", "Prix unitaires et ratios = valeurs indicatives pédagogiques, à remplacer par vos prix. "
                      "Un avant-métré doit être vérifié avant toute utilisation commerciale."),
    ]
    for i, (a, b) in enumerate(lines, 4):
        ws.cell(row=i, column=1, value=a).font = f(True, NAVY)
        c = ws.cell(row=i, column=2, value=b); c.font = f(); c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 100
    ws["A18"] = "Légende"; ws["A18"].font = f(True, NAVY)
    ws["B18"] = "Cellule à remplir"; ws["B18"].fill = F_IN; ws["B18"].font = f()

    # ---------------- Métré
    m = wb.create_sheet("Métré")
    title(m, "FEUILLE DE MÉTRÉ", "Projet : ……………………………   Lot : ……………………   Établi par : ……………   Date : ……/……/20……")
    head(m, 4, ["N° art.", "Désignation", "U", "Signe", "Nb", "Long. (m)", "Larg. (m)", "Haut./Ép. (m)", "Q. partielle"],
         [9, 48, 7, 7, 7, 11, 11, 13, 14])
    m.row_dimensions[4].height = 30
    dv = DataValidation(type="list", formula1='"+,-"', allow_blank=True)
    m.add_data_validation(dv)
    for r in range(5, 5 + N_METRE):
        data = METRE[r - 5] if r - 5 < len(METRE) else None
        for col in range(1, 9):
            c = m.cell(row=r, column=col)
            c.fill = F_IN; c.border = B; c.font = f()
            if col >= 5:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="center")
            if col in (1, 3, 4):
                c.alignment = Alignment(horizontal="center")
        dv.add(f"D{r}")
        if data:
            for col, v in enumerate(data, 1):
                if v is not None:
                    m.cell(row=r, column=col, value=v)
        q = m.cell(row=r, column=9, value=(f'=IF(COUNT(E{r}:H{r})=0,"",ROUND(IF(D{r}="-",-1,1)*IF(E{r}="",1,E{r})'
                                           f'*IF(F{r}="",1,F{r})*IF(G{r}="",1,G{r})*IF(H{r}="",1,H{r}),2))'))
        q.number_format = '0.00;-0.00;""'; q.border = B; q.font = f(True)
    m.freeze_panes = "A5"
    m["E4"].comment = Comment("Nombre d'éléments identiques.", "The Thinking Shelf")
    m["D4"].comment = Comment("« + » plein ; « - » déduction (vide).", "The Thinking Shelf")

    # ---------------- Récap-DQE
    r_ = wb.create_sheet("Récap-DQE")
    title(r_, "RÉCAPITULATIF DES QUANTITÉS ET DQE", "Quantités totalisées automatiquement depuis l'onglet « Métré »")
    head(r_, 4, ["N° art.", "Désignation", "U", "Quantité", "PU (DJF)", "Montant (DJF)"], [9, 48, 7, 13, 14, 17])
    n_art = 40
    for i in range(n_art):
        rr = 5 + i
        a = ARTS[i] if i < len(ARTS) else None
        for col in (1, 2, 3, 5):
            c = r_.cell(row=rr, column=col); c.fill = F_IN; c.border = B; c.font = f()
        if a:
            r_.cell(row=rr, column=1, value=a[0]); r_.cell(row=rr, column=2, value=a[1])
            r_.cell(row=rr, column=3, value=a[2]); r_.cell(row=rr, column=5, value=a[3])
        q = r_.cell(row=rr, column=4, value=f'=IF(A{rr}="","",ROUND(SUMIF(\'Métré\'!$A$5:$A${4+N_METRE},A{rr},\'Métré\'!$I$5:$I${4+N_METRE}),2))')
        q.number_format = '0.00'; q.border = B; q.font = f()
        mt = r_.cell(row=rr, column=6, value=f'=IF(OR(D{rr}="",E{rr}=""),"",ROUND(D{rr}*E{rr},0))')
        mt.number_format = '#,##0'; mt.border = B; mt.font = f()
        r_.cell(row=rr, column=5).number_format = '#,##0'
        r_.cell(row=rr, column=1).alignment = Alignment(horizontal="center")
        r_.cell(row=rr, column=3).alignment = Alignment(horizontal="center")
    t = 5 + n_art
    r_.cell(row=t, column=5, value="Total HT").font = f(True)
    r_.cell(row=t, column=6, value=f"=SUM(F5:F{t-1})").number_format = '#,##0'
    r_.cell(row=t + 1, column=4, value="Taux de taxe").font = f()
    r_.cell(row=t + 1, column=5, value=0.10).fill = F_IN
    r_.cell(row=t + 1, column=5).number_format = "0%"
    r_.cell(row=t + 1, column=5).comment = Comment("Taux indicatif : à adapter à votre pays / marché.", "The Thinking Shelf")
    r_.cell(row=t + 1, column=6, value=f"=ROUND(F{t}*E{t+1},0)").number_format = '#,##0'
    r_.cell(row=t + 2, column=5, value="Total TTC").font = f(True)
    r_.cell(row=t + 2, column=6, value=f"=F{t}+F{t+1}").number_format = '#,##0'
    for rr in range(t, t + 3):
        for col in (5, 6):
            r_.cell(row=rr, column=col).fill = F_TOT; r_.cell(row=rr, column=col).border = B
        r_.cell(row=rr, column=6).font = f(True)
    r_.cell(row=t + 4, column=2, value="Prix unitaires = exemples pédagogiques. Remplacez-les par vos prix.").font = f(italic=True, color="555555", size=9)
    r_.freeze_panes = "A5"

    # ---------------- Aciers
    a = wb.create_sheet("Aciers")
    title(a, "NOMENCLATURE DES ACIERS", "Masse linéique = 0,006165 × d² (kg/m) — barres commerciales de 12 m")
    head(a, 4, ["Repère", "Élément", "Ø (mm)", "Nb", "L unit. (m)", "L totale (m)", "kg/m", "Masse (kg)", "Barres 12 m*"],
         [9, 30, 9, 8, 11, 12, 9, 12, 12])
    ex = [("1", "Poteaux — barres longitudinales", 12, 24, 3.60), ("2", "Poteaux — cadres", 6, 126, 0.76),
          ("3", "Poutres — barres inférieures", 14, 12, 4.60), ("4", "Poutres — barres supérieures", 10, 8, 4.60),
          ("5", "Poutres — cadres", 6, 84, 1.16)]
    for i in range(30):
        rr = 5 + i
        for col in range(1, 6):
            c = a.cell(row=rr, column=col); c.fill = F_IN; c.border = B; c.font = f()
        if i < len(ex):
            for col, v in enumerate(ex[i], 1):
                a.cell(row=rr, column=col, value=v)
        a.cell(row=rr, column=5).number_format = "0.00"
        a.cell(row=rr, column=6, value=f'=IF(OR(D{rr}="",E{rr}=""),"",ROUND(D{rr}*E{rr},2))').number_format = "0.00"
        a.cell(row=rr, column=7, value=f'=IF(C{rr}="","",ROUND(0.006165*C{rr}^2,3))').number_format = "0.000"
        a.cell(row=rr, column=8, value=f'=IF(OR(F{rr}="",G{rr}=""),"",ROUND(F{rr}*G{rr},2))').number_format = "0.00"
        a.cell(row=rr, column=9, value=f'=IF(F{rr}="","",ROUNDUP(F{rr}/12,0))').number_format = "0"
        for col in range(6, 10):
            a.cell(row=rr, column=col).border = B; a.cell(row=rr, column=col).font = f()
    a["G36"] = "Total (kg)"; a["G36"].font = f(True)
    a["H36"] = "=SUM(H5:H34)"; a["H36"].number_format = "0.00"; a["H36"].font = f(True)
    a["G37"] = "Chutes"; a["H37"] = 0.08; a["H37"].fill = F_IN; a["H37"].number_format = "0%"
    a["G38"] = "À commander (kg)"; a["G38"].font = f(True)
    a["H38"] = "=ROUND(H36*(1+H37),2)"; a["H38"].number_format = "0.00"; a["H38"].font = f(True)
    for c in ("G36", "H36", "G37", "G38", "H38"):
        a[c].border = B
    a["B40"] = ("* Barres 12 m : estimation par la longueur totale, sans optimisation des chutes. "
                "Vérifier la découpe réelle (ex. 3 morceaux de 4,50 m ne tiennent pas dans 12 m).")
    a["B40"].font = f(italic=True, size=9, color="555555")
    a.freeze_panes = "A5"

    # ---------------- Matériaux
    mt = wb.create_sheet("Matériaux")
    title(mt, "CALCULATEURS DE MATÉRIAUX", "Valeurs usuelles indicatives — modifiables (cellules jaunes)")
    mt.column_dimensions["A"].width = 44; mt.column_dimensions["B"].width = 14; mt.column_dimensions["C"].width = 14
    rows = [
        ("BÉTON DOSÉ", None, None),
        ("Volume de béton (m³)", 12.79, "in"), ("Dosage ciment (kg/m³)", 350, "in"),
        ("Sable (m³ par m³ de béton)", 0.40, "in"), ("Gravier (m³ par m³ de béton)", 0.80, "in"),
        ("Eau (L par m³ de béton)", 175, "in"), ("Ciment (kg)", "=ROUND(B5*B6,2)", ""),
        ("Ciment (sacs de 50 kg, arrondi sup.)", "=ROUNDUP(B10/50,0)", ""), ("Sable (m³)", "=ROUND(B5*B7,2)", ""),
        ("Gravier (m³)", "=ROUND(B5*B8,2)", ""), ("Eau (L)", "=ROUND(B5*B9,0)", ""),
        ("", None, None),
        ("AGGLOS", None, None),
        ("Surface nette de maçonnerie (m²)", 101.55, "in"), ("Agglos par m² (face 40 × 20)", 12.5, "in"),
        ("Casse (%)", 0.05, "in"), ("Nombre d'agglos à commander", "=ROUNDUP(ROUND(B17*B18*(1+B19),2),0)", ""),
        ("", None, None),
        ("CARRELAGE", None, None),
        ("Surface à carreler (m²)", 75.93, "in"), ("Pertes (%)", 0.05, "in"), ("Surface d'un carton (m²)", 1.44, "in"),
        ("Nombre de cartons", "=ROUNDUP(ROUND(B23*(1+B24),2)/B25,0)", ""),
        ("Colle (kg/m²)", 5, "in"), ("Sacs de colle de 25 kg", "=ROUNDUP(B23*B27/25,0)", ""),
        ("", None, None),
        ("PEINTURE", None, None),
        ("Surface à peindre (m²)", 93.03, "in"), ("Nombre de couches", 2, "in"), ("Rendement (m²/L par couche)", 10, "in"),
        ("Pertes (%)", 0.05, "in"), ("Litres", "=ROUND(B31*B32/B33*(1+B34),2)", ""), ("Contenance d'un seau (L)", 5, "in"),
        ("Nombre de seaux", "=ROUNDUP(B35/B36,0)", ""),
    ]
    for i, (lab, val, kind) in enumerate(rows, 4):
        ca = mt.cell(row=i, column=1, value=lab or None)
        if val is None and lab:
            ca.font = f(True, NAVY, 11)
            continue
        ca.font = f()
        if val is not None:
            cb = mt.cell(row=i, column=2, value=val); cb.border = B; cb.font = f(kind != "in")
            if kind == "in":
                cb.fill = F_IN
            if isinstance(val, float) and val < 1 and "%" in lab:
                cb.number_format = "0%"
    wb.save(path)
    return path


if __name__ == "__main__":
    import sys
    build(sys.argv[1])
