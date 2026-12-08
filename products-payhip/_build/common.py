"""Shared helpers for The Thinking Shelf Payhip products.

Fonts used (all free for commercial use, embedded/subset in PDFs):
  - Carlito (SIL OFL 1.1)  - body text in PDFs
  - Caladea (Apache 2.0)   - headings in PDFs
  - Inter (SIL OFL 1.1)    - cover and preview images
Spreadsheets use Arial (system font on buyer side, nothing embedded).
"""
import os, subprocess, zipfile, json, shutil, glob, textwrap
from pathlib import Path

ROOT = Path("/home/user/Hamza-agents/products-payhip")
BRAND = "The Thinking Shelf"
RECALC = glob.glob("/root/.claude/skills/synced/*/xlsx/scripts/recalc.py")[0]

# ---------- palette ----------
INK = "1F3A3D"      # deep teal ink
SAND = "F5EFE6"     # warm paper
CREAM = "FBF8F3"
TERRA = "C8693F"    # terracotta
SAGE = "7E9F8A"
MUSTARD = "D9A441"
PLUM = "6D4C6F"
SKY = "4F7CAC"
ROSE = "C98B8B"
INPUT_FILL = "FFF6D5"  # light yellow = type here
GREY = "8A8F8C"
LINE = "D9D2C5"

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# ---------- fonts ----------
FONT_DIR = "/usr/share/fonts/truetype/crosextra"
INTER = "/usr/share/fonts/opentype/inter"
_reg = False
def register_fonts():
    global _reg
    if _reg: return
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.fonts import addMapping
    for name, f in [("Body", "Carlito-Regular"), ("Body-Bold", "Carlito-Bold"),
                    ("Body-Italic", "Carlito-Italic"), ("Body-BoldItalic", "Carlito-BoldItalic"),
                    ("Head", "Caladea-Regular"), ("Head-Bold", "Caladea-Bold"),
                    ("Head-Italic", "Caladea-Italic")]:
        pdfmetrics.registerFont(TTFont(name, f"{FONT_DIR}/{f}.ttf"))
    addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-Bold")
    addMapping("Body", 0, 1, "Body-Italic"); addMapping("Body", 1, 1, "Body-BoldItalic")
    addMapping("Head", 0, 0, "Head"); addMapping("Head", 1, 0, "Head-Bold")
    addMapping("Head", 0, 1, "Head-Italic"); addMapping("Head", 1, 1, "Head-Bold")
    _reg = True

def rl(h):
    from reportlab.lib.colors import HexColor
    return HexColor("#" + h.lstrip("#"))

# ---------- product dirs ----------
def pdir(slug):
    d = ROOT / slug
    for sub in ("upload", "images", "work"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    return d

# ---------- README / guide PDF (platypus) ----------
def guide_pdf(path, title, subtitle, sections, accent=TERRA, pagesize=None, footer_note=None):
    """sections: list of (heading, [blocks]) ; block = str paragraph | ("bullets",[..]) |
    ("table", rows, colwidths) | ("note", str) | ("pagebreak",) | ("h3", str) | ("code", str)"""
    register_fonts()
    from reportlab.lib.pagesizes import LETTER
    from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                                    Table, TableStyle, PageBreak, KeepTogether, ListFlowable, ListItem)
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    pagesize = pagesize or LETTER
    W, H = pagesize
    st = {
        "body": ParagraphStyle("body", fontName="Body", fontSize=10.5, leading=15, textColor=rl(INK), spaceAfter=6),
        "h1": ParagraphStyle("h1", fontName="Head-Bold", fontSize=26, leading=31, textColor=rl(INK), spaceAfter=4),
        "sub": ParagraphStyle("sub", fontName="Body-Italic", fontSize=13, leading=17, textColor=rl(accent), spaceAfter=14),
        "h2": ParagraphStyle("h2", fontName="Head-Bold", fontSize=16, leading=20, textColor=rl(accent), spaceBefore=12, spaceAfter=6),
        "h3": ParagraphStyle("h3", fontName="Body-Bold", fontSize=11.5, leading=15, textColor=rl(INK), spaceBefore=6, spaceAfter=3),
        "note": ParagraphStyle("note", fontName="Body-Italic", fontSize=9.5, leading=13, textColor=rl(INK),
                               backColor=rl(SAND), borderPadding=8, spaceBefore=6, spaceAfter=10),
        "cell": ParagraphStyle("cell", fontName="Body", fontSize=9.5, leading=12.5, textColor=rl(INK)),
        "cellb": ParagraphStyle("cellb", fontName="Body-Bold", fontSize=9.5, leading=12.5, textColor=rl("FFFFFF")),
        "code": ParagraphStyle("code", fontName="Body", fontSize=10, leading=14, textColor=rl(INK),
                               backColor=rl(CREAM), borderColor=rl(LINE), borderWidth=0.6, borderPadding=7,
                               spaceBefore=4, spaceAfter=10, leftIndent=4, rightIndent=4),
    }
    def deco(c, doc):
        c.saveState()
        c.setFillColor(rl(accent)); c.rect(0, H - 10, W, 10, stroke=0, fill=1)
        c.setFont("Body", 8.5); c.setFillColor(rl(GREY))
        c.drawString(0.75 * inch, 0.5 * inch, f"{BRAND}  |  {title}")
        c.drawRightString(W - 0.75 * inch, 0.5 * inch, f"Page {doc.page}")
        if footer_note:
            c.drawCentredString(W / 2, 0.32 * inch, footer_note)
        c.restoreState()
    doc = BaseDocTemplate(str(path), pagesize=pagesize, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                          topMargin=0.85 * inch, bottomMargin=0.85 * inch, title=title, author=BRAND)
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[fr], onPage=deco)])
    story = [Paragraph(BRAND.upper(), ParagraphStyle("brand", fontName="Body-Bold", fontSize=9, textColor=rl(GREY), spaceAfter=10)),
             Paragraph(title, st["h1"]), Paragraph(subtitle, st["sub"])]
    for head, blocks in sections:
        if head: story.append(Paragraph(head, st["h2"]))
        for b in blocks:
            if isinstance(b, str):
                story.append(Paragraph(b, st["body"]))
            elif b[0] == "bullets":
                story.append(ListFlowable([ListItem(Paragraph(x, st["body"]), leftIndent=12, bulletColor=rl(accent)) for x in b[1]],
                                          bulletType="bullet", start="•", leftIndent=12, bulletFontSize=10))
            elif b[0] == "numbers":
                story.append(ListFlowable([ListItem(Paragraph(x, st["body"]), leftIndent=14) for x in b[1]],
                                          bulletType="1", leftIndent=14, bulletFontName="Body-Bold", bulletColor=rl(accent)))
            elif b[0] == "note":
                story.append(Paragraph(b[1], st["note"]))
            elif b[0] == "h3":
                story.append(Paragraph(b[1], st["h3"]))
            elif b[0] == "code":
                story.append(Paragraph(b[1].replace("\n", "<br/>"), st["code"]))
            elif b[0] == "pagebreak":
                story.append(PageBreak())
            elif b[0] == "table":
                rows = b[1]; cw = b[2] if len(b) > 2 else None
                data = [[Paragraph(str(x), st["cellb"] if i == 0 else st["cell"]) for x in r] for i, r in enumerate(rows)]
                if cw: cw = [w * doc.width for w in cw]
                t = Table(data, colWidths=cw, repeatRows=1)
                t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), rl(INK)),
                                       ("ROWBACKGROUNDS", (0, 1), (-1, -1), [rl("FFFFFF"), rl(CREAM)]),
                                       ("GRID", (0, 0), (-1, -1), 0.4, rl(LINE)),
                                       ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                       ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
                story.append(t); story.append(Spacer(1, 8))
    doc.build(story)

LICENSE_BLOCK = ("Licence", [
    "Your purchase gives you a <b>personal licence</b>: use these files for yourself, your household or your own business. "
    "You may print as many copies as you need for your own use.",
    ("bullets", ["You may NOT resell, share, re-upload or give away the files (edited or not), or include them in another product, course or bundle.",
                 "You may NOT claim the design as your own.",
                 "Business/team licence (more than one person using the files at work): contact the shop for a multi-user licence."]),
    "Fonts and graphics: all fonts are open-licence (SIL Open Font Licence / Apache 2.0). No third-party images or logos are used.",
])

def support_block(extra=None):
    blocks = ["Questions or a problem opening a file? Send a message through the Payhip shop page of "
              "<b>The Thinking Shelf</b> and include your order number. You will get a reply within 2 business days."]
    if extra: blocks += extra
    return ("Help and support", blocks)

DISCLAIMER_FIN = ("This template is an organisational tool. It does not give financial, tax, legal or investment advice, "
                  "and it does not promise any result. Check important figures with a qualified professional.")

# ---------- XLSX helpers ----------
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule, DataBarRule

F = "Arial"
thin = Side(style="thin", color=LINE)
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
def fill(h): return PatternFill("solid", start_color=h, end_color=h)
def font(size=10, bold=False, color=INK, italic=False): return Font(name=F, size=size, bold=bold, color=color, italic=italic)
MONEY = '#,##0.00;[Red]-#,##0.00;"-"'
MONEY0 = '#,##0;[Red]-#,##0;"-"'
PCT = '0.0%;[Red]-0.0%;"-"'
DATE = 'dd mmm yyyy'
MON = 'mmm yyyy'

def sheet_title(ws, title, subtitle, accent, width_cols=10):
    ws.sheet_view.showGridLines = False
    ws["A1"].value = BRAND.upper(); ws["A1"].font = font(8, True, GREY)
    ws["A2"].value = title; ws["A2"].font = Font(name=F, size=18, bold=True, color=INK)
    ws["A3"].value = subtitle; ws["A3"].font = font(10, False, accent, italic=True)
    ws.row_dimensions[2].height = 28
    for c in range(1, width_cols + 1):
        ws.cell(row=4, column=c).fill = fill(accent)
    ws.row_dimensions[4].height = 4

def header_row(ws, row, headers, accent=INK, start_col=1, height=30):
    for i, h in enumerate(headers):
        c = ws.cell(row=row, column=start_col + i, value=h)
        c.font = font(10, True, "FFFFFF"); c.fill = fill(accent)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = BORDER
    ws.row_dimensions[row].height = height

def style_input(c, fmt=None, align="left"):
    c.fill = fill(INPUT_FILL); c.border = BORDER; c.font = font(10)
    c.protection = Protection(locked=False)
    c.alignment = Alignment(horizontal=align, vertical="center")
    if fmt: c.number_format = fmt

def style_calc(c, fmt=None, bold=False, bg=None, align=None):
    c.border = BORDER; c.font = font(10, bold)
    if bg: c.fill = fill(bg)
    if fmt: c.number_format = fmt
    if align: c.alignment = Alignment(horizontal=align, vertical="center")

def widths(ws, d):
    for k, v in d.items(): ws.column_dimensions[k].width = v

def dv_list(ws, formula, rng, prompt=None, allow_blank=True):
    dv = DataValidation(type="list", formula1=formula, allow_blank=allow_blank, showDropDown=False)
    dv.error = "Please pick a value from the list."; dv.errorTitle = "Pick from list"
    if prompt: dv.prompt = prompt; dv.showInputMessage = True
    ws.add_data_validation(dv); dv.add(rng); return dv

def dv_decimal(ws, rng, mn=0, mx=1e12):
    dv = DataValidation(type="decimal", operator="between", formula1=str(mn), formula2=str(mx), allow_blank=True)
    dv.error = f"Enter a number between {mn} and {mx}."; ws.add_data_validation(dv); dv.add(rng); return dv

def dv_date(ws, rng):
    dv = DataValidation(type="date", operator="greaterThan", formula1="36526", allow_blank=True)  # > 1 Jan 2000
    dv.error = "Enter a valid date (e.g. 2027-01-15)."; ws.add_data_validation(dv); dv.add(rng); return dv

def protect(ws):
    """Lock formula cells, leave input cells editable. No password so buyers can customise."""
    ws.protection.sheet = True
    ws.protection.formatCells = False; ws.protection.formatColumns = False; ws.protection.formatRows = False
    ws.protection.sort = False; ws.protection.autoFilter = False
    ws.protection.insertRows = True; ws.protection.deleteRows = True

def print_setup(ws, landscape=True, area=None, title_rows=None, fit_height=0):
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = fit_height
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = ws.page_margins.bottom = 0.5
    ws.oddFooter.center.text = f"{BRAND}  -  Page &P of &N"; ws.oddFooter.center.size = 8
    if area: ws.print_area = area
    if title_rows: ws.print_title_rows = title_rows

def guide_sheet(wb, title, subtitle, accent, blocks, index=0):
    """'Start Here' sheet. blocks: list of (heading, [lines])"""
    ws = wb.create_sheet("Start Here", index)
    sheet_title(ws, title, subtitle, accent, 2)
    ws.column_dimensions["A"].width = 3; ws.column_dimensions["B"].width = 110
    r = 6
    for head, lines in blocks:
        c = ws.cell(row=r, column=2, value=head); c.font = Font(name=F, size=12, bold=True, color=accent); r += 1
        for ln in lines:
            c = ws.cell(row=r, column=2, value=ln); c.font = font(10)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            ws.row_dimensions[r].height = 15 * max(1, (len(ln) // 115) + 1); r += 1
        r += 1
    # legend
    c = ws.cell(row=r, column=2, value="Yellow cells = type here.   White/grey cells = automatic formulas (locked so you can't break them).")
    c.fill = fill(INPUT_FILL); c.font = font(10, True); c.border = BORDER
    r += 2
    ws.cell(row=r, column=2, value=f"© {BRAND}. Personal licence: do not resell or share this file.").font = font(8, False, GREY, True)
    print_setup(ws, landscape=False)
    protect(ws)
    return ws

def recalc(path):
    out = subprocess.run(["python3", RECALC, str(path), "90"], capture_output=True, text=True)
    try:
        res = json.loads(out.stdout)
    except Exception:
        raise RuntimeError(out.stdout + out.stderr)
    return res

# ---------- conversions / rendering ----------
def soffice_pdf(src, outdir):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(src)],
                   capture_output=True, timeout=240)
    return outdir / (Path(src).stem + ".pdf")

def render_pages(pdf, pages, outprefix, dpi=110):
    """render 1-based page numbers to PNGs; returns list of paths"""
    outs = []
    for p in pages:
        pre = f"{outprefix}-p{p}"
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(p), "-l", str(p), "-singlefile", str(pdf), pre], check=True)
        outs.append(pre + ".png")
    return outs

def zip_files(zpath, files, arc_prefix=""):
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, arc_prefix + Path(f).name)
    with zipfile.ZipFile(zpath) as z:
        bad = z.testzip(); assert bad is None, bad
        return z.namelist()

# ---------- images (Pillow) ----------
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

def ifont(weight="Bold", size=40, display=False):
    fam = "InterDisplay" if display else "Inter"
    return ImageFont.truetype(f"{INTER}/{fam}-{weight}.otf", size)

def _shadow(base, box, radius=24, offset=(0, 18), blur=28, opacity=90):
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle((x0 + offset[0], y0 + offset[1], x1 + offset[0], y1 + offset[1]), radius, fill=(20, 30, 30, opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh)

def fit(img, w, h, crop_top=True):
    img = img.convert("RGB")
    r = max(w / img.width, h / img.height)
    im = img.resize((int(img.width * r + .5), int(img.height * r + .5)), Image.LANCZOS)
    left = 0; top = 0 if crop_top else (im.height - h) // 2
    return im.crop((left, top, left + w, top + h))

def contain(img, w, h):
    img = img.convert("RGB"); r = min(w / img.width, h / img.height)
    return img.resize((max(1, int(img.width * r)), max(1, int(img.height * r))), Image.LANCZOS)

def device(base, shot, box, kind="tablet"):
    """paste screenshot `shot` (PIL) into a device frame occupying box"""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(base)
    if kind == "tablet":
        _shadow(base, box, 36)
        d.rounded_rectangle(box, 36, fill=(28, 30, 32, 255))
        b = int((x1 - x0) * 0.035)
        inner = (x0 + b, y0 + b, x1 - b, y1 - b)
        scr = fit(shot, inner[2] - inner[0], inner[3] - inner[1])
        m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, scr.width, scr.height), 14, fill=255)
        base.paste(scr, inner[:2], m)
    elif kind == "laptop":
        lid = (x0 + int((x1 - x0) * 0.08), y0, x1 - int((x1 - x0) * 0.08), y1 - int((y1 - y0) * 0.07))
        _shadow(base, (lid[0], lid[1], lid[2], y1), 20)
        d.rounded_rectangle(lid, 18, fill=(30, 32, 34, 255))
        b = int((lid[2] - lid[0]) * 0.025)
        inner = (lid[0] + b, lid[1] + b, lid[2] - b, lid[3] - b)
        base.paste(fit(shot, inner[2] - inner[0], inner[3] - inner[1]), inner[:2])
        d.rounded_rectangle((x0, lid[3], x1, y1), 10, fill=(196, 198, 200, 255))
        cx = (x0 + x1) // 2
        d.rounded_rectangle((cx - 70, lid[3], cx + 70, lid[3] + 9), 5, fill=(160, 162, 165, 255))
    else:  # paper
        _shadow(base, box, 4, (0, 12), 20, 70)
        d.rectangle(box, fill=(255, 255, 255, 255))
        pad = int((x1 - x0) * 0.0)
        scr = fit(shot, x1 - x0 - 2 * pad, y1 - y0 - 2 * pad, crop_top=True)
        base.paste(scr, (x0 + pad, y0 + pad))
        d.rectangle(box, outline=(220, 214, 204, 255), width=1)

def wrap_text(draw, text, fnt, maxw):
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def _badges(d, x, y, items, accent, fnt):
    for it in items:
        w = d.textlength(it, font=fnt) + 30
        d.rounded_rectangle((x, y, x + w, y + 40), 20, fill=hexrgb(accent) + (255,))
        d.text((x + 15, y + 8), it, font=fnt, fill=(255, 255, 255))
        x += w + 10
    return y + 40

def make_cover(out, title, sub, badges, shots, accent, kinds=("tablet",), size=(1280, 720), kicker=None):
    W, H = size
    im = Image.new("RGBA", size, hexrgb(SAND) + (255,))
    d = ImageDraw.Draw(im)
    # accent shape
    if W == H:
        d.ellipse((W * 0.30, H * 0.42, W * 1.45, H * 1.55), fill=hexrgb(accent) + (255,))
    else:
        d.ellipse((W * 0.52, -H * 0.35, W * 1.35, H * 1.05), fill=hexrgb(accent) + (255,))
    d.rectangle((0, 0, W, 10), fill=hexrgb(INK))
    square = W == H
    if not square:
        tx, maxw = 64, int(W * 0.47)
        d.text((tx, 58), (kicker or BRAND).upper(), font=ifont("SemiBold", 20), fill=hexrgb(accent))
        tf = ifont("ExtraBold", 58, True)
        y = 98
        for ln in wrap_text(d, title, tf, maxw):
            d.text((tx, y), ln, font=tf, fill=hexrgb(INK)); y += 66
        y += 14
        sf = ifont("Medium", 25)
        for ln in wrap_text(d, sub, sf, maxw):
            d.text((tx, y), ln, font=sf, fill=(70, 80, 82)); y += 34
        y += 22
        _badges(d, tx, y, badges, INK, ifont("SemiBold", 18))
        d.text((tx, H - 56), BRAND, font=ifont("Bold", 20), fill=hexrgb(INK))
        # devices
        if kinds[0] == "paper":
            def pbox(x, y, h, sh):
                w = int(h * sh.width / sh.height); return (x, y, x + w, y + h)
            if len(shots) >= 2:
                device(im, shots[1], pbox(int(W * 0.76), 60, 440, shots[1]), "paper")
            device(im, shots[0], pbox(int(W * 0.56), 120, 520, shots[0]), "paper")
        elif len(shots) >= 2:
            device(im, shots[1], (int(W * 0.60), 70, int(W * 0.60) + 420, 70 + 315), kinds[1 % len(kinds)])
            device(im, shots[0], (int(W * 0.55), 250, int(W * 0.55) + 520, 250 + 390), kinds[0])
        else:
            device(im, shots[0], (int(W * 0.54), 130, int(W * 0.54) + 560, 130 + 420), kinds[0])
    else:
        d.text((70, 60), (kicker or BRAND).upper(), font=ifont("SemiBold", 24), fill=hexrgb(accent))
        tf = ifont("ExtraBold", 66, True); y = 100
        for ln in wrap_text(d, title, tf, W - 140):
            d.text((70, y), ln, font=tf, fill=hexrgb(INK)); y += 74
        sf = ifont("Medium", 28); y += 6
        for ln in wrap_text(d, sub, sf, W - 140)[:2]:
            d.text((70, y), ln, font=sf, fill=(70, 80, 82)); y += 38
        y += 16
        y = _badges(d, 70, y, badges, INK, ifont("SemiBold", 20)) + 40
        if kinds[0] == "paper":
            bh = H - y - 50; bw = int(bh * shots[0].width / shots[0].height)
        else:
            bw = 820; bh = int(bw * 0.72)
            if bh > H - y - 60: bh = H - y - 60; bw = int(bh / 0.72)
        device(im, shots[0], ((W - bw) // 2, y, (W + bw) // 2, y + bh), kinds[0])
    im.convert("RGB").save(out, "PNG", optimize=True)

def make_preview(out, heading, caption, shot, accent, kind="tablet", size=(1280, 720), shot2=None):
    W, H = size
    im = Image.new("RGBA", size, hexrgb(CREAM) + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=hexrgb(accent))
    d.text((48, 22), heading, font=ifont("ExtraBold", 40, True), fill=(255, 255, 255))
    d.text((50, 74), caption, font=ifont("Medium", 22), fill=(255, 255, 255))
    d.text((W - 48 - d.textlength(BRAND, font=ifont("SemiBold", 18)), H - 36), BRAND, font=ifont("SemiBold", 18), fill=hexrgb(GREY))
    if shot2 is not None:
        device(im, shot, (60, 160, 60 + 560, 160 + 500), kind)
        device(im, shot2, (660, 160, 660 + 560, 160 + 500), kind)
    elif kind == "paper":
        # portrait page
        ph = 540; pw = int(ph * shot.width / shot.height)
        if pw > W - 120: pw = W - 120; ph = int(pw * shot.height / shot.width)
        device(im, shot, ((W - pw) // 2, 150, (W + pw) // 2, 150 + ph), "paper")
    else:
        bw = 1040; bh = 530
        if kind == "tablet": bw = int(bh * 4 / 3)
        device(im, shot, ((W - bw) // 2, 150, (W + bw) // 2, 150 + bh), kind)
    im.convert("RGB").save(out, "PNG", optimize=True)

# ---------- listing.md ----------
COMMON_REFUND = ("**Refunds:** Because this is an instant digital download, all sales are final once the files are downloaded. "
                 "If a file is faulty or does not open, message the shop and we will fix it or send a replacement quickly.")

def write_listing(path, L_):
    s = []
    s.append(f"# Payhip listing — {L_['short']}\n")
    s.append(f"**Product title (SEO):** {L_['title']}\n")
    s.append(f"**Tagline:** {L_['tagline']}\n")
    s.append(f"**Suggested price (SUGGESTION — Hamza approves):** {L_['price']}  \n**Launch discount:** {L_['launch']}  \n"
             f"**Upsell / bundle:** {L_['upsell']}\n")
    s.append("## Description (paste into Payhip)\n")
    s.append(L_["hook"] + "\n")
    s.append("### Why you'll love it\n" + "\n".join(f"- {b}" for b in L_["benefits"]) + "\n")
    s.append("### What's inside\n" + "\n".join(f"- {b}" for b in L_["inside"]) + "\n")
    s.append("### Formats & compatibility\n" + "\n".join(f"- {b}" for b in L_["formats"]) + "\n")
    s.append("### Good to know\n" + "\n".join(f"- {b}" for b in L_["notes"]) + "\n")
    s.append("## Tags / keywords\n" + ", ".join(L_["tags"]) + "\n")
    s.append("## FAQ\n" + "\n".join(f"**Q: {q}**  \nA: {a}\n" for q, a in L_["faq"]))
    s.append("## Refund note\n" + COMMON_REFUND + "\n")
    s.append("## How to sell this fast\n")
    s.append("### Pinterest pin ideas (link each pin to the Payhip product page)\n" + "\n".join(f"{i+1}. {p}" for i, p in enumerate(L_["pins"])) + "\n")
    s.append("### TikTok / Reels hook scripts (faceless screen recording of the file works)\n" +
             "\n".join(f"{i+1}. {p}" for i, p in enumerate(L_["hooks"])) + "\n")
    s.append("### Communities that allow promotion (read each group's rules first; post value, not spam)\n" +
             "\n".join(f"- {p}" for p in L_["communities"]) + "\n")
    s.append("### Email / lead magnet idea\n" + L_["leadmagnet"] + "\n")
    s.append("### Income estimate (ESTIMATE ONLY — not a promise)\n" + L_["estimate"] + "\n")
    s.append("## Files to upload\n" + "\n".join(f"- `{f}`" for f in L_["files"]) + "\n")
    s.append("## Images\n- Cover: `images/cover-1280x720.png`\n- Square: `images/cover-1080x1080.png`\n- Previews: "
             + ", ".join(f"`images/{p}`" for p in L_["previews"]) + "\n")
    Path(path).write_text("\n".join(s))

# ---------- per-sheet snapshot keeping cached values ----------
import re as _re, tempfile as _tf
def xlsx_sheet_png(xlsx, sheet_name, outpng, dpi=110, page=1, workdir=None):
    """Hide every sheet except sheet_name by editing workbook.xml in the zip (keeps cached values),
    convert to PDF with LibreOffice, render one page to PNG."""
    workdir = Path(workdir or _tf.mkdtemp()); workdir.mkdir(parents=True, exist_ok=True)
    tmp = workdir / ("snap_" + _re.sub(r"\W", "_", sheet_name) + ".xlsx")
    with zipfile.ZipFile(xlsx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "xl/workbook.xml":
                x = data.decode("utf8")
                sheets = _re.findall(r"<sheet [^>]*/>", x)
                idx = None
                for i, s in enumerate(sheets):
                    nm = _re.search(r'name="([^"]*)"', s).group(1)
                    s2 = _re.sub(r'\sstate="[^"]*"', "", s)
                    if nm.replace("&amp;", "&") != sheet_name:
                        s2 = s2.replace("<sheet ", '<sheet state="hidden" ')
                    else:
                        idx = i
                    x = x.replace(s, s2, 1)
                x = _re.sub(r'activeTab="\d+"', f'activeTab="{idx}"', x)
                x = _re.sub(r'firstSheet="\d+"', f'firstSheet="{idx}"', x)
                data = x.encode("utf8")
            zout.writestr(item, data)
    pdf = soffice_pdf(tmp, workdir)
    pre = str(Path(outpng).with_suffix(""))
    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(page), "-l", str(page), "-singlefile", str(pdf), pre], check=True)
    return pre + ".png"

def trim_white(path, pad=20):
    im = Image.open(path).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    from PIL import ImageChops
    diff = ImageChops.difference(im, bg).convert("L").point(lambda p: 255 if p > 12 else 0)
    bb = diff.getbbox()
    if bb:
        im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)))
    im.save(path); return im

def xlsx_full_pdf(xlsx, workdir):
    return soffice_pdf(xlsx, workdir)

def find_page(pdf, needle):
    n = int(subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0])
    for p in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), str(pdf), "-"], capture_output=True, text=True).stdout
        if needle in t[:160]: return p
    raise ValueError(f"{needle} not found in {pdf}")

def sheet_shots(xlsx, titles, workdir, dpi=120):
    """titles: list of sheet title texts (A2 value). returns dict title->png (trimmed)"""
    workdir = Path(workdir); workdir.mkdir(parents=True, exist_ok=True)
    pdf = xlsx_full_pdf(xlsx, workdir); out = {}
    for t in titles:
        p = find_page(pdf, t)
        png = render_pages(pdf, [p], str(workdir / ("shot-" + _re.sub(r"\W", "_", t))), dpi)[0]
        trim_white(png); out[t] = png
    return out, pdf

def finish_images(D, title, sub, badges, accent, previews, cover_shots, cover_kinds=("laptop", "tablet"), kicker=None):
    """previews: list of (png_path, heading, caption, kind). Writes images/ files, returns names."""
    img = D / "images"
    shots = [Image.open(p) for p in cover_shots]
    make_cover(img / "cover-1280x720.png", title, sub, badges, shots, accent, cover_kinds, (1280, 720), kicker)
    make_cover(img / "cover-1080x1080.png", title, sub, badges, shots[:1], accent, cover_kinds[:1], (1080, 1080), kicker)
    names = []
    for i, (p, h, c, k) in enumerate(previews):
        n = f"preview-{i+1}.png"
        sh2 = None
        if isinstance(p, (list, tuple)):
            p, p2 = p; sh2 = Image.open(p2)
        make_preview(img / n, h, c, Image.open(p), accent, k, shot2=sh2); names.append(n)
    return names

def package(D, slug, files, readme):
    up = D / "upload"
    for f in up.glob("*"): f.unlink()
    shutil.copy(readme, up / "README.pdf")
    names = zip_files(up / f"{slug}.zip", list(files) + [readme])
    return names
