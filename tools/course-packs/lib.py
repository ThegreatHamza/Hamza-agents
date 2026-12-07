# -*- coding: utf-8 -*-
"""Helpers to build course documents in the style of Hamza's own lessons
(cours/technologie-structure/descente-de-charge): 3-cell header, dark-blue title
banner, coloured boxes, numbered headings, blue tables, page footer."""
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = "1F3A5F"
BOXES = {  # kind: (fill, title colour, default title)
    "comp": ("EEF3EA", "4F7942", "Compétences visées"),
    "prereq": ("F3F3F3", "888888", "Prérequis"),
    "info": ("E8F4FA", "2A6F97", "ℹ — Situation professionnelle"),
    "warn": ("FDE8E8", "C1121F", "⚠ ATTENTION"),
    "method": ("EEF0FA", "4B4E9E", "✎ MÉTHODE"),
    "retenir": ("FFF4D6", "E0A800", "★ À RETENIR"),
    "consigne": ("F5F7FA", NAVY, "Consignes"),
    "data": ("E8F4FA", "2A6F97", "ℹ — Données utiles"),
    "corr": ("EEF3EA", "4F7942", "Résultat"),
}
BRAND = "The Thinking Shelf"


def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def _borders(cell, color="BFBFBF", sz=4, left=None):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        if side == "left" and left:
            e.set(qn("w:sz"), "24")
            e.set(qn("w:color"), left)
        else:
            e.set(qn("w:sz"), str(sz))
            e.set(qn("w:color"), color)
        b.append(e)
    tcPr.append(b)


def _cell_margins(cell, top=60, bottom=60, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    m = OxmlElement("w:tcMar")
    for k, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        m.append(e)
    tcPr.append(m)


def _no_split(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit")
    trPr.append(e)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader")
    trPr.append(e)


def _set_widths(table, widths_cm):
    table.autofit = False
    tbl = table._tbl
    grid = tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(widths_cm):
            gc.set(qn("w:w"), str(int(widths_cm[i] * 567)))
    for row in table.rows:
        for i, c in enumerate(row.cells):
            if i < len(widths_cm):
                c.width = Cm(widths_cm[i])


def add_runs(par, text, size=None, color=None, bold_all=False, italic_all=False):
    """**bold**, *italic*, ^sup^ markup."""
    parts = re.split(r"(\*\*.+?\*\*|\*[^*]+?\*|\^[^^]+?\^)", text)
    for part in parts:
        if not part:
            continue
        bold = bold_all
        ital = italic_all
        sup = False
        if part.startswith("**") and part.endswith("**"):
            part, bold = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 1:
            part, ital = part[1:-1], True
        elif part.startswith("^") and part.endswith("^"):
            part, sup = part[1:-1], True
        r = par.add_run(part)
        r.bold = bold
        r.italic = ital
        if sup:
            r.font.superscript = True
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
    return par


def _field(run, instr):
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "1"
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    for e in (f1, it, f2, t, f3):
        run._r.append(e)


class Doc:
    """kind: COURS / TRAVAUX DIRIGÉS / CORRIGÉ / ÉVALUATION / ÉTUDE DE CAS ..."""

    def __init__(self, pack_title, discipline, kind, title, subtitle="", short="",
                 student_fields=False, level="Bac Pro / BTS Bâtiment"):
        self.d = Document()
        self.short = short or title
        self.kind = kind
        self.h1n = 0
        self.h2n = 0
        sec = self.d.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(1.8)
        sec.top_margin = Cm(1.4)
        sec.bottom_margin = Cm(1.6)
        sec.footer_distance = Cm(0.8)
        st = self.d.styles["Normal"]
        st.font.name = "Calibri"
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        st.font.size = Pt(11)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.line_spacing = 1.08
        self._footer()
        self._header(pack_title, discipline, level)
        if student_fields:
            self._student()
        self._banner(title, subtitle)

    # ---------- page furniture
    def _footer(self):
        p = self.d.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(f"{self.short} — {self.kind.capitalize()} — © {BRAND} — page ")
        r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string("888888")
        r2 = p.add_run(); r2.font.size = Pt(8); r2.font.color.rgb = RGBColor.from_string("888888")
        _field(r2, "PAGE")
        r3 = p.add_run(" / "); r3.font.size = Pt(8); r3.font.color.rgb = RGBColor.from_string("888888")
        r4 = p.add_run(); r4.font.size = Pt(8); r4.font.color.rgb = RGBColor.from_string("888888")
        _field(r4, "NUMPAGES")

    def _header(self, pack_title, discipline, level):
        t = self.d.add_table(rows=1, cols=3)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        txt = [f"**{BRAND}**\n{pack_title}", f"**{level}**\n{discipline}",
               f"Date : ……/……/20……\n{self.kind}"]
        for i, c in enumerate(t.rows[0].cells):
            _borders(c, "1F3A5F", 6)
            _shade(c, "F5F7FA")
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            lines = txt[i].split("\n")
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for j, ln in enumerate(lines):
                par = c.paragraphs[0] if j == 0 else c.add_paragraph()
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                par.paragraph_format.space_after = Pt(0)
                add_runs(par, ln, size=9, color=NAVY)
        _set_widths(t, [5.4, 6.6, 5.4])
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def _student(self):
        t = self.d.add_table(rows=1, cols=2)
        for i, c in enumerate(t.rows[0].cells):
            _borders(c, "BFBFBF", 4)
            add_runs(c.paragraphs[0], ["Nom : ………………………………………", "Prénom : ………………………………… Classe : ………"][i], size=10)
        _set_widths(t, [8.0, 9.4])
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def _banner(self, title, subtitle):
        t = self.d.add_table(rows=1, cols=1)
        c = t.rows[0].cells[0]
        _shade(c, NAVY)
        _borders(c, NAVY, 4)
        _cell_margins(c, 120, 120)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        add_runs(p, title.upper(), size=17, color="FFFFFF", bold_all=True)
        if subtitle:
            p2 = c.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p2.paragraph_format.space_after = Pt(0)
            add_runs(p2, subtitle, size=10.5, color="FFFFFF", italic_all=True)
        _set_widths(t, [17.4])
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---------- content
    def h1(self, text, number=True, page_break=False):
        if page_break:
            self.page_break()
        self.h1n += 1; self.h2n = 0
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        label = f"{self.h1n}. {text.upper()}" if number else text.upper()
        add_runs(p, label, size=13, color=NAVY, bold_all=True)
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr"); bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single"); bt.set(qn("w:sz"), "8"); bt.set(qn("w:color"), "2A6F97")
        bdr.append(bt); pPr.append(bdr)
        return p

    def h2(self, text, number=True):
        self.h2n += 1
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.keep_with_next = True
        label = f"{self.h1n}.{self.h2n} {text}" if number else text
        add_runs(p, label, size=11.5, color="2A6F97", bold_all=True)
        return p

    def ex(self, text):
        """Exercise heading (EXERCICE n ★ — TITLE)."""
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.keep_with_next = True
        add_runs(p, text.upper(), size=12, color=NAVY, bold_all=True)
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr"); bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single"); bt.set(qn("w:sz"), "6"); bt.set(qn("w:color"), "BFBFBF")
        bdr.append(bt); pPr.append(bdr)

    def p(self, text, align=None, size=None, keep=False, italic=False, color=None):
        par = self.d.add_paragraph()
        if align == "center":
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "justify":
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if keep:
            par.paragraph_format.keep_with_next = True
        add_runs(par, text, size=size, italic_all=italic, color=color)
        return par

    def bullets(self, items, size=None):
        for it in items:
            par = self.d.add_paragraph(style="List Bullet")
            par.paragraph_format.space_after = Pt(2)
            add_runs(par, it, size=size)

    def numbered(self, items, start=1):
        for i, it in enumerate(items, start):
            par = self.d.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.6)
            par.paragraph_format.first_line_indent = Cm(-0.6)
            par.paragraph_format.space_after = Pt(3)
            add_runs(par, f"**{i}.** {it}")

    def formula(self, text):
        par = self.d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(6)
        add_runs(par, text, size=12, color=NAVY, bold_all=True)

    def box(self, kind, lines, title=None):
        fill, col, deft = BOXES[kind]
        t = self.d.add_table(rows=1, cols=1)
        c = t.rows[0].cells[0]
        _shade(c, fill); _borders(c, "D0D0D0", 4, left=col); _cell_margins(c)
        _no_split(t.rows[0])
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2)
        add_runs(p, title if title is not None else deft, color=col, bold_all=True, size=10.5)
        if isinstance(lines, str):
            lines = [lines]
        for ln in lines:
            par = c.add_paragraph(); par.paragraph_format.space_after = Pt(1)
            if ln.startswith("- "):
                par.paragraph_format.left_indent = Cm(0.5)
                par.paragraph_format.first_line_indent = Cm(-0.35)
                add_runs(par, "• " + ln[2:], size=10.5)
            elif ln.startswith("= "):
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_runs(par, ln[2:], size=11.5, color=NAVY, bold_all=True)
            else:
                add_runs(par, ln, size=10.5)
        _set_widths(t, [17.4])
        sp = self.d.add_paragraph(); sp.paragraph_format.space_after = Pt(0)
        sp.paragraph_format.line_spacing = 0.6

    def table(self, headers, rows, widths, size=9.5, align=None, bold_last=False, header_fill=NAVY):
        t = self.d.add_table(rows=1, cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(headers):
            c = t.rows[0].cells[i]
            _shade(c, header_fill); _borders(c, "8A9BB0", 4)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            add_runs(p, h, size=size, color="FFFFFF", bold_all=True)
        _repeat_header(t.rows[0])
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            _no_split(t.rows[-1])
            for i, v in enumerate(row):
                c = cells[i]
                _borders(c, "8A9BB0", 4)
                if ri % 2 == 1:
                    _shade(c, "F5F7FA")
                if bold_last and ri == len(rows) - 1:
                    _shade(c, "FFF4D6")
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
                a = (align[i] if align else "l")
                if a == "c":
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif a == "r":
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                add_runs(p, str(v), size=size, bold_all=(bold_last and ri == len(rows) - 1))
        _set_widths(t, widths)
        sp = self.d.add_paragraph(); sp.paragraph_format.space_after = Pt(2)
        return t

    def fig(self, path, width_cm=14, caption=None):
        par = self.d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = bool(caption)
        par.paragraph_format.space_after = Pt(2)
        par.add_run().add_picture(path, width=Cm(width_cm))
        if caption:
            c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(c, caption, size=9, italic_all=True, color="555555")

    def lines(self, n=4):
        for _ in range(n):
            par = self.d.add_paragraph()
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.space_before = Pt(0)
            r = par.add_run(" "); r.font.size = Pt(15)
            pPr = par._p.get_or_add_pPr()
            bdr = OxmlElement("w:pBdr"); bt = OxmlElement("w:bottom")
            bt.set(qn("w:val"), "dotted"); bt.set(qn("w:sz"), "6"); bt.set(qn("w:space"), "1"); bt.set(qn("w:color"), "999999")
            bw = OxmlElement("w:between")
            for k, v in (("w:val", "dotted"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "999999")):
                bw.set(qn(k), v)
            bdr.append(bt); bdr.append(bw); pPr.append(bdr)
        self.d.add_paragraph().paragraph_format.space_after = Pt(0)

    def step(self, label, text):
        """Corrigé step: bold label then working."""
        par = self.d.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.4)
        par.paragraph_format.space_after = Pt(3)
        add_runs(par, (f"**{label}** " if label else "") + text)

    def calc(self, text):
        par = self.d.add_paragraph()
        par.paragraph_format.left_indent = Cm(1.0)
        par.paragraph_format.space_after = Pt(2)
        add_runs(par, text, color="1F3A5F")

    def result(self, text):
        par = self.d.add_paragraph()
        par.paragraph_format.left_indent = Cm(1.0)
        par.paragraph_format.space_after = Pt(5)
        add_runs(par, "➜ " + text, color="4F7942", bold_all=True)

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def save(self, path):
        self.d.core_properties.author = BRAND
        self.d.core_properties.title = self.short
        self.d.save(path)
        return path


# ---------- number formatting (French)
def fr(x, n=2):
    s = f"{x:,.{n}f}".replace(",", " ").replace(".", ",")
    return s


def fri(x):
    return f"{round(x):,}".replace(",", " ")


from decimal import Decimal, ROUND_HALF_UP


def r2(x, n=2):
    """Arrondi commercial (au plus proche, 0,5 vers le haut) comme sur une feuille de métré."""
    q = Decimal(1).scaleb(-n)
    # round(x, 9) first removes float noise (7.14*1.25 = 8.924999... -> 8.925 -> 8.93)
    return float(Decimal(repr(round(x, 9))).quantize(q, rounding=ROUND_HALF_UP))


def pf(x, n=2):
    """round then French format"""
    return fr(r2(x, n), n)
