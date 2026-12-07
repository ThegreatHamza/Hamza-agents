"""Shared helpers for The Thinking Shelf Payhip products (openpyxl styling, protection, print)."""
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

FONT = "Arial"
NAVY = "1F3A5F"
ORANGE = "E8792B"
GREY = "F2F2F2"
INPUT = "FFF9C4"      # light yellow = cells to fill
LOTFILL = "D9E2F3"
TOTFILL = "FCE4D6"

DISCLAIMER_FR = ("Modèle d'aide au calcul — les résultats doivent être vérifiés "
                 "par un professionnel qualifié.")
DISCLAIMER_EN = ("Calculation aid template — results must be checked by a "
                 "qualified professional.")
BRAND = "The Thinking Shelf"

thin = Side(style="thin", color="A6A6A6")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
fill = lambda c: PatternFill("solid", start_color=c, end_color=c)


def f(size=10, bold=False, color="000000", italic=False):
    return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)


def style(c, size=10, bold=False, color="000000", bg=None, align="left",
          wrap=False, border=True, fmt=None, italic=False, valign="center"):
    c.font = f(size, bold, color, italic)
    if bg:
        c.fill = fill(bg)
    c.alignment = Alignment(horizontal=align, vertical=valign, wrap_text=wrap)
    if border:
        c.border = BORDER
    if fmt:
        c.number_format = fmt
    return c


def inp(c, fmt=None, align="left", wrap=False):
    """Mark a cell as user input: yellow, blue text, unlocked."""
    style(c, color="0000FF", bg=INPUT, align=align, fmt=fmt, wrap=wrap)
    c.protection = Protection(locked=False)
    return c


def header_row(ws, row, labels, widths=None, bg=NAVY, height=30):
    for i, lab in enumerate(labels, 1):
        style(ws.cell(row=row, column=i, value=lab), bold=True, color="FFFFFF",
              bg=bg, align="center", wrap=True)
        if widths:
            ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
    ws.row_dimensions[row].height = height


def title_block(ws, title, subtitle, ncols, disclaimer=DISCLAIMER_FR):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    style(ws.cell(row=1, column=1, value=title), size=15, bold=True,
          color="FFFFFF", bg=NAVY, border=False)
    ws.row_dimensions[1].height = 28
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    style(ws.cell(row=2, column=1, value=subtitle), size=9, italic=True,
          color="404040", border=False)
    if disclaimer:
        ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=ncols)
        style(ws.cell(row=3, column=1, value=disclaimer), size=8, italic=True,
              color="C00000", border=False)


def protect(ws):
    ws.protection.sheet = True
    ws.protection.formatColumns = False
    ws.protection.formatRows = False
    ws.protection.formatCells = False
    ws.protection.autoFilter = False
    ws.protection.sort = False


def print_setup(ws, landscape=True, fit_width=True, title_rows=None, footer=""):
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    if fit_width:
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = ws.page_margins.bottom = 0.6
    ws.print_options.horizontalCentered = True
    if title_rows:
        ws.print_title_rows = title_rows
    ws.oddFooter.left.text = footer or BRAND
    ws.oddFooter.left.size = 7
    ws.oddFooter.right.text = "Page &P / &N"
    ws.oddFooter.right.size = 7


def list_validation(ws, formula, rng, prompt=None):
    dv = DataValidation(type="list", formula1=formula, allow_blank=True)
    if prompt:
        dv.prompt = prompt
        dv.showInputMessage = True
    ws.add_data_validation(dv)
    dv.add(rng)
    return dv


def number_validation(ws, rng, mn=0, mx=1e12, typ="decimal"):
    dv = DataValidation(type=typ, operator="between", formula1=str(mn),
                        formula2=str(mx), allow_blank=True)
    dv.error = "Valeur numérique attendue / numeric value expected"
    dv.showErrorMessage = True
    ws.add_data_validation(dv)
    dv.add(rng)
    return dv


def guide_sheet(wb, title, sections, disclaimer=DISCLAIMER_FR, name="Mode d'emploi",
                index=0):
    """sections: list of (heading, [lines])."""
    ws = wb.create_sheet(name, index)
    ws.column_dimensions["A"].width = 3
    ws.column_dimensions["B"].width = 110
    ws.sheet_view.showGridLines = False
    style(ws["B1"], size=16, bold=True, color="FFFFFF", bg=NAVY, border=False)
    ws["B1"].value = title
    ws.row_dimensions[1].height = 30
    r = 2
    style(ws.cell(row=r, column=2, value=BRAND + " — modèle original / original template"),
          size=9, italic=True, color="404040", border=False)
    r += 1
    if disclaimer:
        style(ws.cell(row=r, column=2, value="⚠ " + disclaimer), size=10, bold=True,
              color="C00000", border=False)
        r += 1
    # legend
    r += 1
    style(ws.cell(row=r, column=2, value="Légende / Legend :"), bold=True, border=False)
    r += 1
    c = ws.cell(row=r, column=2, value="Cellule jaune, texte bleu = à saisir / yellow cell, blue text = input")
    style(c, color="0000FF", bg=INPUT)
    r += 1
    c = ws.cell(row=r, column=2, value="Cellule blanche, texte noir = formule protégée / white cell, black text = protected formula")
    style(c)
    r += 2
    for head, lines in sections:
        style(ws.cell(row=r, column=2, value=head), size=12, bold=True, color=NAVY,
              border=False)
        r += 1
        for ln in lines:
            style(ws.cell(row=r, column=2, value=ln), wrap=True, border=False,
                  valign="top")
            ws.row_dimensions[r].height = 15 * max(1, len(ln) // 120 + 1)
            r += 1
        r += 1
    print_setup(ws, landscape=False)
    return ws
