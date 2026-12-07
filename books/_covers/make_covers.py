#!/usr/bin/env python3
"""Full-wrap KDP paperback covers (PDF) + ebook front covers (PNG 1600x2560) for the Dicin books.
Usage: python3 make_covers.py   (reads page counts from each interior.pdf)"""
import os

import pymupdf
from pypdf import PdfReader
from weasyprint import HTML

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # books/
FONTS = os.path.join(ROOT, "_fonts")
BLEED = 0.125
WHITE_PAPER = 0.002252  # in/page, KDP black & white on white paper

FONT_CSS = f"""
@font-face {{ font-family: 'NS'; src: url('file://{FONTS}/NotoSans-400.ttf'); }}
@font-face {{ font-family: 'NS'; src: url('file://{FONTS}/NotoSans-700.ttf'); font-weight: 700; }}
@font-face {{ font-family: 'Mont'; src: url('file://{FONTS}/Montserrat-800.ttf'); font-weight: 800; }}
@font-face {{ font-family: 'Mont'; src: url('file://{FONTS}/Montserrat-500.ttf'); font-weight: 500; }}
@font-face {{ font-family: 'Naskh'; src: url('file://{FONTS}/NotoNaskhArabic-700.ttf'); font-weight: 700; }}
@font-face {{ font-family: 'Naskh'; src: url('file://{FONTS}/NotoNaskhArabic-400.ttf'); font-weight: 400; }}
"""

NAVY, ORANGE, SAND = "#1f3b57", "#e0711c", "#f3e6d8"


def blueprint_svg(kind):
    """Original vector artwork: blueprint grid + simple building section / plan."""
    grid = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="600" stroke="#2c5175" stroke-width="1"/>' for x in range(0, 401, 20))
    grid += "".join(f'<line x1="0" y1="{y}" x2="400" y2="{y}" stroke="#2c5175" stroke-width="1"/>' for y in range(0, 601, 20))
    if kind == "lexique":
        art = (f'<g fill="none" stroke="{SAND}" stroke-width="3">'
               '<polyline points="60,470 60,300 200,200 340,300 340,470"/><line x1="40" y1="470" x2="360" y2="470"/>'
               '<rect x="100" y="370" width="50" height="100"/><rect x="230" y="340" width="70" height="55"/>'
               '<line x1="200" y1="200" x2="200" y2="120"/><line x1="200" y1="120" x2="330" y2="120"/><line x1="320" y1="120" x2="320" y2="175"/>'
               f'<rect x="305" y="175" width="30" height="22" fill="{ORANGE}" stroke="none"/></g>'
               f'<g font-family="NS" font-size="16" fill="{ORANGE}"><text x="70" y="295">béton</text><text x="250" y="330">window</text>'
               '<text x="85" y="365">albaab</text></g>'
               '')
    else:
        art = (f'<g fill="none" stroke="{SAND}" stroke-width="3">'
               '<rect x="60" y="150" width="280" height="300"/><line x1="200" y1="150" x2="200" y2="330"/><line x1="60" y1="330" x2="260" y2="330"/>'
               '<line x1="60" y1="110" x2="340" y2="110"/><line x1="60" y1="100" x2="60" y2="120"/><line x1="340" y1="100" x2="340" y2="120"/>'
               '<line x1="380" y1="150" x2="380" y2="450"/><line x1="370" y1="150" x2="390" y2="150"/><line x1="370" y1="450" x2="390" y2="450"/></g>'
               f'<rect x="200" y="330" width="140" height="120" fill="{ORANGE}" opacity="0.85"/>'
               f'<g font-family="NS" font-size="17" fill="{ORANGE}"><text x="165" y="100">8,40 m</text></g>'
               f'<text x="372" y="310" font-family="NS" font-size="17" fill="{ORANGE}" transform="rotate(-90 372 310)">6,20 m</text>'
               f'<text x="215" y="400" font-family="Mont" font-weight="800" font-size="22" fill="{NAVY}">S = ? m²</text>')
    return grid, art


def grid_svg():
    grid = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="800" stroke="#2c5175" stroke-width="1"/>' for x in range(0, 801, 20))
    grid += "".join(f'<line x1="0" y1="{y}" x2="800" y2="{y}" stroke="#2c5175" stroke-width="1"/>' for y in range(0, 801, 20))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 600" preserveAspectRatio="xMidYMid slice" '
            f'style="position:absolute;left:0;top:0;width:100%;height:100%"><rect width="800" height="800" fill="{NAVY}"/>{grid}</svg>')


def art_svg(kind):
    _, art = blueprint_svg(kind)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="30 80 370 410" preserveAspectRatio="xMidYMid meet" style="width:100%;height:100%">{art}</svg>'


BOOKS = {
    "lexique-btp-4-langues": dict(
        trim=(6.0, 9.0), art="lexique",
        title="LEXIQUE DU BTP<br>EN 4 LANGUES",
        subtitle="Dictionnaire thématique du chantier",
        langs='Français · English · Soomaali · <span style="font-family:Naskh">العربية</span><br><span style="font-family:Naskh">معجم مصطلحات البناء</span>',
        badges=["631 termes en 8 thèmes", "48 phrases de chantier", "Index français et anglais"],
        back_title="Parlez la langue du chantier",
        back=("Sur un chantier de Djibouti, de Hargeisa, du Golfe ou de France, l'ingénieur, le chef de chantier et les ouvriers "
              "ne parlent pas toujours la même langue. Ce lexique réunit <b>631 termes du BTP</b> en <b>français, anglais, somali et arabe</b>, "
              "classés par thème : matériaux, gros œuvre, second œuvre, outils, sécurité, plans et métré, engins, administration du chantier."
              "<br><br>• Une note de prononciation et d'usage par thème<br>• 48 phrases utiles sur le chantier dans les 4 langues"
              "<br>• Les emprunts somaliens signalés (sibidh, blook, taayl…)<br>• Arabe standard, avec les variantes de chantier"
              "<br>• Index alphabétique français et index anglais"
              "<br><br>Pour ingénieurs, conducteurs de travaux, métreurs, enseignants et élèves du BTP, traducteurs et ONG."),
    ),
    "cahier-exercices-metre": dict(
        trim=(8.5, 11.0), art="metre",
        title="MÉTRÉ<br>DU BÂTIMENT",
        subtitle="100 exercices corrigés",
        langs="Surfaces · Volumes · Terrassements · Fondations · Béton armé · Maçonnerie · Enduits · Carrelage · Peinture · DQE",
        badges=["100 exercices progressifs", "Corrigés détaillés pas à pas", "Formulaire + zones de calcul"],
        back_title="Apprenez à quantifier comme un métreur",
        back=("Combien de parpaings pour ce mur ? Quel volume de béton pour ces semelles ? Combien de sacs de ciment, de cartons de carrelage, "
              "de pots de peinture ? Ce cahier vous entraîne sur <b>100 exercices concrets de métré</b>, du calcul de surface jusqu'au petit DQE."
              "<br><br>• 10 chapitres de 10 exercices, du plus simple au plus complet<br>• Figures cotées et zones de calcul quadrillées"
              "<br>• Corrigés détaillés, chaque résultat vérifié par programme<br>• Foisonnement, ratios d'acier, dosages, pertes, TVA, sous-détail de prix"
              "<br>• Formulaire et valeurs indicatives en début d'ouvrage"
              "<br><br>Pour les élèves de Bac Pro et BTS bâtiment, les étudiants en génie civil, les futurs métreurs et les artisans qui veulent chiffrer juste."),
    ),
}


def front_html(b):
    badges = "".join(f'<div class="badge">{x}</div>' for x in b["badges"])
    return f"""<div class="front-inner">{grid_svg()}<div class="col">
<div class="band"></div>
<div class="ttl">{b['title']}</div>
<div class="sub">{b['subtitle']}</div>
<div class="langs">{b['langs']}</div>
<div class="art">{art_svg(b['art'])}</div>
<div class="badges">{badges}</div>
<div class="auth">DICIN</div></div></div>"""


def front_css(unit, height_in):
    """unit = 1/40 of the front width, so the same design scales to print and ebook sizes."""
    u = unit
    return f"""
.front-inner {{ position:absolute; inset:0; overflow:hidden; color:#fff; }}
.col {{ position:absolute; left:{u*3.2}in; right:{u*3.2}in; top:0; bottom:0; display:flex; flex-direction:column; }}
.band {{ height:{u*0.55}in; background:{ORANGE}; margin:{u*3.4}in {-u*3.2}in {u*2.2}in {-u*3.2}in; flex:none; }}
.ttl {{ font-family:Mont; font-weight:800; font-size:{u*3.5}in; line-height:1.05; flex:none; }}
.sub {{ font-family:Mont; font-weight:500; font-size:{u*1.75}in; color:{ORANGE}; margin-top:{u*1.2}in; line-height:1.2; flex:none; }}
.langs {{ font-family:NS; font-size:{u*1.2}in; line-height:1.5; color:{SAND}; margin-top:{u*0.8}in; flex:none; }}
.langs span {{ font-size:1.25em; }}
.art {{ flex:none; height:{max(height_in / u - 41, 8) * u:.3f}in; margin:{u*1.2}in 0; }}
.badges {{ flex:none; padding-bottom:{u*0.8}in; }}
.badge {{ display:inline-block; margin:0 {u*0.5}in {u*0.6}in 0; padding:{u*0.35}in {u*0.8}in; border:{u*0.12}in solid {ORANGE};
  border-radius:{u*0.4}in; font-family:NS; font-weight:700; font-size:{u*1.05}in; background:{NAVY}; }}
.auth {{ text-align:center; font-family:Mont; font-weight:800; font-size:{u*2.2}in; letter-spacing:0.3em; margin:{u*1.6}in 0 {u*3.4}in; flex:none; }}
"""


def page_count(slug):
    return len(PdfReader(os.path.join(ROOT, slug, "interior.pdf")).pages)


def build(slug):
    b = BOOKS[slug]
    W, H = b["trim"]
    pages = page_count(slug)
    spine = pages * WHITE_PAPER
    total_w = BLEED + W + spine + W + BLEED
    total_h = H + 2 * BLEED
    u = W / 40
    back_x = 0
    front_x = BLEED + W + spine
    css = f"""{FONT_CSS}
@page {{ size: {total_w:.4f}in {total_h:.4f}in; margin: 0; }}
html, body {{ margin:0; }}
.wrap {{ position:relative; width:{total_w:.4f}in; height:{total_h:.4f}in; background:{NAVY}; }}
.front {{ position:absolute; left:{front_x:.4f}in; top:0; width:{W + BLEED:.4f}in; height:{total_h:.4f}in; overflow:hidden; }}
.back {{ position:absolute; left:0; top:0; width:{BLEED + W:.4f}in; height:{total_h:.4f}in; background:{NAVY}; color:#fff; }}
.spine {{ position:absolute; left:{BLEED + W:.4f}in; top:0; width:{spine:.4f}in; height:{total_h:.4f}in; background:{ORANGE}; }}
.back .bt {{ position:absolute; left:{BLEED + 0.55:.3f}in; right:0.55in; top:{BLEED + 0.7:.3f}in; font-family:Mont; font-weight:800; font-size:{u*2.0}in; color:{ORANGE}; line-height:1.15; }}
.back .bd {{ position:absolute; left:{BLEED + 0.55:.3f}in; right:0.55in; top:{BLEED + 0.7 + u*6:.3f}in; font-family:NS; font-size:{u*1.08}in; line-height:1.5; color:#f4f1ec; text-align:justify; }}
.back .note {{ position:absolute; left:{BLEED + 0.55:.3f}in; bottom:{BLEED + 0.55:.3f}in; width:{W - 2.0 - 1.2:.3f}in; font-family:NS; font-size:{u*0.75}in; color:{SAND}; }}
.barcode {{ position:absolute; right:{0.25:.3f}in; bottom:{BLEED + 0.25:.3f}in; width:2in; height:1.2in; background:#fff; }}
{front_css(u, total_h)}
.front .front-inner {{ right:auto; width:{W + BLEED:.4f}in; }}
"""
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="wrap">
<div class="back"><div class="bt">{b['back_title']}</div><div class="bd">{b['back']}</div>
<div class="note">Dicin · À titre pédagogique — ne remplace pas une étude par un professionnel qualifié.</div>
<div class="barcode"></div></div>
<div class="spine"></div>
<div class="front">{front_html(b)}</div></div></body></html>"""
    out_pdf = os.path.join(ROOT, slug, "cover-wrap.pdf")
    HTML(string=html).write_pdf(out_pdf)

    # ebook / marketing front cover 1600 x 2560 px (5 x 8 in at 320 dpi)
    eW, eH = 5.0, 8.0
    ecss = f"""{FONT_CSS}@page {{ size:{eW}in {eH}in; margin:0; }} html,body{{margin:0}}
.p {{ position:relative; width:{eW}in; height:{eH}in; overflow:hidden; background:{NAVY}; }} {front_css(eW / 40, eH)}"""
    ehtml = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{ecss}</style></head><body><div class="p">{front_html(b)}</div></body></html>'
    tmp = os.path.join(ROOT, slug, "_front_tmp.pdf")
    HTML(string=ehtml).write_pdf(tmp)
    d = pymupdf.open(tmp)
    pix = d[0].get_pixmap(dpi=320)
    pix.save(os.path.join(ROOT, slug, "cover-front.png"))
    d.close()
    os.remove(tmp)
    # small preview of the wrap
    d = pymupdf.open(out_pdf)
    d[0].get_pixmap(dpi=60).save(os.path.join(ROOT, slug, "cover-wrap-preview.png"))
    print(f"{slug}: {pages} pages, spine {spine:.4f} in, wrap {total_w:.4f} x {total_h:.4f} in, ebook {pix.width}x{pix.height}px")
    return dict(pages=pages, spine=spine, w=total_w, h=total_h)


if __name__ == "__main__":
    for s in BOOKS:
        build(s)
