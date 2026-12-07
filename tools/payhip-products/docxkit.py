"""Small python-docx toolkit for styled, fillable construction forms."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
ORANGE = RGBColor(0xE8, 0x79, 0x2B)
GREY_HEX, NAVY_HEX, LIGHT_HEX, INPUT_HEX = "F2F2F2", "1F3A5F", "D9E2F3", "FFFDE7"
BOX = "☐"


def _shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def _field(par, instr, size=8):
    run = par.add_run()
    for tag, extra in (("begin", None), ("instr", instr), ("separate", None), ("text", "1"), ("end", None)):
        if tag == "instr":
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = extra
        elif tag == "text":
            el = OxmlElement("w:t")
            el.text = extra
        else:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        run._r.append(el)
    run.font.size = Pt(size)
    return run


def new_doc(title, subtitle, footer_note, landscape=False, ref_label="Réf. :"):
    d = Document()
    sec = d.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(1.8))
    sec.top_margin, sec.bottom_margin = Cm(1.6), Cm(1.6)
    st = d.styles["Normal"]
    st.font.name = "Arial"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    st.font.size = Pt(10)
    st.paragraph_format.space_after = Pt(3)
    for lvl, size, color in (("Title", 18, NAVY), ("Heading 1", 12.5, NAVY), ("Heading 2", 11, ORANGE)):
        s = d.styles[lvl]
        s.font.name = "Arial"
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.color.rgb = color
        rpr = s.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.append(rf)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), "Arial")
        s.paragraph_format.space_before = Pt(10 if lvl != "Title" else 0)
        s.paragraph_format.space_after = Pt(4)
        s.paragraph_format.keep_with_next = True
    # header
    hp = sec.header.paragraphs[0]
    t = sec.header.add_table(1, 2, width=sec.page_width - Cm(3.6))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = t.rows[0].cells
    c0.width, c1.width = Cm(11), Cm(6.4)
    p = c0.paragraphs[0]
    r = p.add_run("[Votre logo]  Raison sociale de l'entreprise")
    r.font.size, r.font.color.rgb, r.italic = Pt(8), RGBColor(0x80, 0x80, 0x80), True
    p = c1.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run(f"{ref_label} ____________")
    r.font.size = Pt(8)
    hp._p.getparent().remove(hp._p)
    # footer
    fp = sec.footer.paragraphs[0]
    fp.paragraph_format.tab_stops.add_tab_stop(sec.page_width - Cm(3.6), alignment=2)
    r = fp.add_run(footer_note + "\t")
    r.font.size = Pt(7)
    r.font.color.rgb = RGBColor(0x60, 0x60, 0x60)
    r = fp.add_run("Page ")
    r.font.size = Pt(8)
    _field(fp, "PAGE")
    r = fp.add_run(" / ")
    r.font.size = Pt(8)
    _field(fp, "NUMPAGES")
    # title
    p = d.add_paragraph(title, style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if subtitle:
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(subtitle)
        r.italic, r.font.size, r.font.color.rgb = True, Pt(9), RGBColor(0x40, 0x40, 0x40)
    return d


def _fmt_table(t, widths):
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    grid_el = t._tbl.tblGrid
    for i, gc in enumerate(grid_el.findall(qn("w:gridCol"))):
        if i < len(widths):
            gc.set(qn("w:w"), str(int(widths[i] * 567)))
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)


def _cell_text(cell, text, bold=False, size=9, color=None, align=None):
    p = cell.paragraphs[0]
    if align:
        p.alignment = align
    r = p.add_run(text)
    r.bold, r.font.size = bold, Pt(size)
    if color:
        r.font.color.rgb = color
    return r


def fields(d, pairs, cols=2, widths=None):
    """Label/blank pairs laid out in `cols` pairs per row."""
    rows = (len(pairs) + cols - 1) // cols
    t = d.add_table(rows=rows, cols=cols * 2)
    widths = widths or ([3.6, 5.1] * cols if cols == 2 else [4.2, 13.2])
    _fmt_table(t, widths)
    for i, lab in enumerate(pairs):
        r, c = divmod(i, cols)
        lc, vc = t.rows[r].cells[c * 2], t.rows[r].cells[c * 2 + 1]
        _cell_text(lc, lab, bold=True)
        _shade(lc, GREY_HEX)
        _shade(vc, INPUT_HEX)
    for row in t.rows:
        row.height = Cm(0.75)
    d.add_paragraph()
    return t


def grid(d, headers, nrows, widths, prefill=None, height=0.75, numbered=False):
    t = d.add_table(rows=nrows + 1, cols=len(headers))
    _fmt_table(t, widths)
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        _cell_text(c, h, bold=True, size=8.5, color=RGBColor(0xFF, 0xFF, 0xFF), align=WD_ALIGN_PARAGRAPH.CENTER)
        _shade(c, NAVY_HEX)
    tr = t.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    for r in range(1, nrows + 1):
        t.rows[r].height = Cm(height)
        if numbered:
            _cell_text(t.rows[r].cells[0], str(r), size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        if prefill and r - 1 < len(prefill):
            for ci, txt in enumerate(prefill[r - 1]):
                if txt:
                    _cell_text(t.rows[r].cells[ci], txt, size=8.5)
    d.add_paragraph()
    return t


def checks(d, label, options, size=10):
    p = d.add_paragraph()
    if label:
        r = p.add_run(label + "  ")
        r.bold, r.font.size = True, Pt(size)
    for o in options:
        r = p.add_run(f"{BOX} {o}     ")
        r.font.size = Pt(size)
    return p


def lines(d, n=3, label=None):
    if label:
        p = d.add_paragraph()
        r = p.add_run(label)
        r.bold = True
    for _ in range(n):
        p = d.add_paragraph("." * 150)
        p.runs[0].font.size = Pt(8)
        p.runs[0].font.color.rgb = RGBColor(0xA0, 0xA0, 0xA0)
        p.paragraph_format.space_after = Pt(6)


def signatures(d, roles, height=2.4):
    t = d.add_table(rows=2, cols=len(roles))
    w = 17.4 / len(roles)
    _fmt_table(t, [w] * len(roles))
    for i, role in enumerate(roles):
        c = t.rows[0].cells[i]
        _cell_text(c, role, bold=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        _shade(c, GREY_HEX)
        _cell_text(t.rows[1].cells[i], "Nom :\nDate :\nSignature / cachet :", size=8)
    t.rows[1].height = Cm(height)
    return t


def note(d, text, color=RGBColor(0x59, 0x59, 0x59), size=8, italic=True, bold=False):
    p = d.add_paragraph()
    r = p.add_run(text)
    r.italic, r.bold, r.font.size, r.font.color.rgb = italic, bold, Pt(size), color
    return p
