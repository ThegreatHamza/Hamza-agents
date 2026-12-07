#!/usr/bin/env python3
"""Build the interior PDF of 'Lexique du BTP en 4 langues' (6 x 9 in, KDP paperback).

Usage: python3 build_interior.py   -> ../interior.pdf  + ../somali-review.csv
"""
import csv
import html
import os
import unicodedata

from weasyprint import HTML

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
FONTS = os.path.join(os.path.dirname(BOOK), "_fonts")

GENRE = {"m": "n.m.", "f": "n.f.", "mpl": "n.m.pl.", "fpl": "n.f.pl.", "v": "v.",
         "interj": "interj.", "loc": "loc."}

NOTES = {
"materiaux": """Sur les chantiers de la Corne de l'Afrique, beaucoup de noms de matériaux viennent de l'italien,
de l'anglais ou de l'arabe : <i>sibidh</i> (ciment), <i>blook</i> (parpaing), <i>taayl</i> (carreau), <i>bool</i> (boulon).
Les ouvriers les comprennent souvent mieux qu'un mot somali savant. En arabe standard, le ciment se dit
<span class="ar">إسمنت</span> (ismant) ; on entend aussi <span class="ar">سمنت</span> (samant) en dialecte.
<b>Prononciation somalie :</b> la lettre <b>c</b> note un son de gorge (le ʿayn arabe) : <i>ciid</i> (sable) se dit [ʕiːd].
Les voyelles doublées sont longues : <i>biyo</i>, <i>biyaha</i>.
<b>Point technique :</b> le sable de mer (<i>ciid badeed</i>, <span class="ar">رمل البحر</span>) contient des chlorures
qui font rouiller les armatures ; il doit être lavé à l'eau douce avant tout emploi dans le béton armé.""",
"grosoeuvre": """<b>Prononciation somalie :</b> <b>x</b> correspond au <span class="ar">ح</span> arabe (h soufflé du fond de la gorge) :
<i>xadhig</i> (corde). <b>dh</b> est un d rétroflexe, proche d'un r roulé bref : <i>dhagax</i> (pierre).
En somali, <i>shub</i> (du verbe <i>shub</i>, verser) désigne à la fois le béton et l'action de couler.
En arabe, <span class="ar">خرسانة</span> (kharasāna) est le terme standard ; au Proche-Orient on entend aussi
<span class="ar">باطون</span> (bāṭūn). <b>Usage :</b> ne confondez pas semelle isolée (sous un poteau) et semelle filante
(sous un mur). Sur les plans, le chaînage est souvent noté CH et les poteaux P1, P2…""",
"secondoeuvre": """Les termes de plomberie et d'électricité sont très souvent empruntés : <i>koronto</i> (de l'italien
<i>corrente</i>), <i>fiilo</i> (de <i>filo</i>, fil), <i>rubinto</i> (de <i>rubinetto</i>, robinet).
En arabe parlé de la mer Rouge et du Golfe, la prise se dit couramment <span class="ar">فيش</span> ou
<span class="ar">بريزة</span>. <b>Prononciation arabe :</b> <span class="ar">ق</span> (q) est un k très profond ;
<span class="ar">ح</span> (ḥ) un h soufflé ; <span class="ar">ع</span> (ʿ) une contraction de la gorge sans équivalent français.
Le somali possède aussi q et kh : <i>quful</i> (serrure) vient de l'arabe <span class="ar">قفل</span> (qufl).""",
"outils": """Beaucoup d'outils portent un nom emprunté : <i>kiyaawe</i> (clé, de l'italien <i>chiave</i>), <i>biinso</i> (pince),
<i>baaldi</i> (seau). Sur le chantier, montrer l'outil en disant son nom reste la meilleure méthode.
<b>Faux ami :</b> en français, « échelle » désigne l'outil (<span class="ar">سلّم</span>, <i>sallaan</i>) et aussi l'échelle
d'un plan (<span class="ar">مقياس الرسم</span>) : voir la section « Plans ». En arabe comme en somali, le mètre ruban
se dit simplement <span class="ar">متر</span> / <i>mitir</i>.""",
"securite": """Ces mots doivent être compris de tous dès le premier jour : utilisez-les pendant l'accueil sécurité.
Les interjections (<i>iska jir !</i>, <span class="ar">انتبه!</span>, « attention ! ») se crient : apprenez-les par cœur.
En climat chaud (Djibouti, Golfe, Sahel), le coup de chaleur et la déshydratation (<i>fuuq-bax</i>,
<span class="ar">جفاف</span>) sont des risques majeurs : eau potable, ombre et pauses régulières.
Le mot somali <i>khatar</i> (danger) vient de l'arabe <span class="ar">خطر</span> (khaṭar) : il est compris dans les deux langues.""",
"plans": """Chiffres et unités sont presque toujours internationaux : <i>mitir, kiilo, tan, litir</i>.
En somali, <i>labajibbaaran</i> signifie « au carré » et <i>saddexjibbaaran</i> « au cube » : <i>mitir labajibbaaran</i> = m².
En arabe, le texte se lit de droite à gauche mais les nombres s'écrivent de gauche à droite (12,50 m).
<b>Usage :</b> DQE = devis quantitatif estimatif ; l'équivalent anglais courant est BoQ (<i>Bill of Quantities</i>),
en arabe <span class="ar">جدول الكميات</span>. Une ligne de métré suit toujours l'ordre : désignation, unité, quantité,
prix unitaire, montant.""",
"engins": """Les noms d'engins viennent presque tous de l'anglais : <i>loodar, buldoosar, gareedar, fooklif</i>.
En arabe de chantier, on entend aussi <span class="ar">لودر</span> et <span class="ar">بلدوزر</span>.
En somali, <i>wiish</i> (de l'anglais <i>winch</i>) désigne couramment la grue ; vérifiez le terme utilisé par votre équipe.
<b>Règle d'or :</b> personne dans le rayon d'action d'un engin ni sous une charge levée ; seul le signaleur
(<i>calaamadiye</i>, <span class="ar">مرشد الإشارات</span>) guide le conducteur.""",
"administration": """Ces termes servent dans les réunions, les courriers et les marchés publics.
En arabe administratif, <span class="ar">محضر</span> (maḥḍar) désigne un procès-verbal et <span class="ar">مستخلص</span>
(mustakhlaṣ) la situation de travaux (Égypte, Golfe). En somali, <i>qandaraas</i> (contrat, marché) vient de l'italien
<i>contratto</i> ; <i>qandaraasle</i> = entrepreneur. <b>Attention :</b> ce lexique aide à comprendre et à communiquer ;
il ne remplace pas une traduction juridique certifiée d'un contrat.""",
}


def esc(s):
    return html.escape(s, quote=True)


def sort_key(s):
    s = s.lower().replace("œ", "oe").replace("æ", "ae")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return "".join(c for c in s if c.isalnum() or c == " ")


def load():
    sections, cur = [], None
    for line in open(os.path.join(HERE, "terms.txt"), encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("# "):
            continue
        if line.startswith("## "):
            key, fr, en, ar, so = [x.strip() for x in line[3:].split("|")]
            cur = dict(key=key, fr=fr, en=en, ar=ar, so=so, terms=[], phrases=[])
            sections.append(cur)
            continue
        fr, g, en, ar, so, flag = [x.strip() for x in line.split("|")]
        cur["terms"].append(dict(fr=fr, g=g, en=en, ar=ar, so=so, flag=flag))
    bykey = {s["key"]: s for s in sections}
    for line in open(os.path.join(HERE, "phrases.txt"), encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        k, fr, en, ar, so = [x.strip() for x in line.split("|")]
        bykey[k]["phrases"].append(dict(fr=fr, en=en, ar=ar, so=so))
    n = 0
    for s in sections:
        for t in s["terms"]:
            n += 1
            t["n"] = n
            t["id"] = f"t{n}"
    return sections


CSS = """
@font-face { font-family: 'NS'; src: url('FONTS/NotoSans-400.ttf'); font-weight: 400; }
@font-face { font-family: 'NS'; src: url('FONTS/NotoSans-700.ttf'); font-weight: 700; }
@font-face { font-family: 'NS'; src: url('FONTS/NotoSans-400i.ttf'); font-style: italic; }
@font-face { font-family: 'NSerif'; src: url('FONTS/NotoSerif-400.ttf'); font-weight: 400; }
@font-face { font-family: 'NSerif'; src: url('FONTS/NotoSerif-700.ttf'); font-weight: 700; }
@font-face { font-family: 'NSerif'; src: url('FONTS/NotoSerif-400i.ttf'); font-style: italic; }
@font-face { font-family: 'Naskh'; src: url('FONTS/NotoNaskhArabic-400.ttf'); font-weight: 400; }
@font-face { font-family: 'Naskh'; src: url('FONTS/NotoNaskhArabic-700.ttf'); font-weight: 700; }
@font-face { font-family: 'Amiri'; src: url('FONTS/Amiri-400.ttf'); font-weight: 400; }
@font-face { font-family: 'Amiri'; src: url('FONTS/Amiri-700.ttf'); font-weight: 700; }
@font-face { font-family: 'Mont'; src: url('FONTS/Montserrat-800.ttf'); font-weight: 800; }
@font-face { font-family: 'Mont'; src: url('FONTS/Montserrat-500.ttf'); font-weight: 500; }

@page {
  size: 6in 9in;
  margin: 0.62in 0.5in 0.68in 0.75in;
  @bottom-center { content: counter(page); font: 8pt 'NS'; color: #444; }
}
@page :left {
  margin: 0.62in 0.75in 0.68in 0.5in;
  @top-left { content: string(sect); font: italic 7.5pt 'NS'; color: #666; }
}
@page :right {
  @top-right { content: string(sect); font: italic 7.5pt 'NS'; color: #666; }
}
@page front { @bottom-center { content: none; } @top-left { content: none; } @top-right { content: none; } }
@page blank { @bottom-center { content: none; } @top-left { content: none; } @top-right { content: none; } }

html { font-family: 'NS', 'Naskh', sans-serif; font-size: 8.6pt; line-height: 1.38; color: #111; }
body { margin: 0; }
.ar { font-family: 'Naskh', serif; direction: rtl; unicode-bidi: isolate; font-size: 1.12em; }
.front { page: front; }
.pb { break-before: page; }
h1 { font-family: 'Mont'; font-weight: 800; font-size: 17pt; line-height: 1.15; margin: 0 0 4pt 0; color: #b4500b; }
h2 { font-family: 'Mont'; font-weight: 800; font-size: 11.5pt; margin: 12pt 0 5pt 0; color: #1f3b57; }
h3 { font-family: 'NS'; font-weight: 700; font-size: 9pt; margin: 8pt 0 3pt; color: #1f3b57; }
p { margin: 0 0 5pt 0; text-align: justify; hyphens: auto; }

/* title page */
.titlepage { text-align: center; padding-top: 1.1in; }
.titlepage .t1 { font-family: 'Mont'; font-weight: 800; font-size: 24pt; color: #b4500b; line-height: 1.1; }
.titlepage .t2 { font-family: 'Mont'; font-weight: 500; font-size: 12pt; color: #1f3b57; margin-top: 10pt; }
.titlepage .langs { margin-top: 26pt; font-size: 11pt; line-height: 1.9; }
.titlepage .langs .ar { font-size: 14pt; }
.titlepage .author { margin-top: 70pt; font-family: 'Mont'; font-weight: 800; font-size: 13pt; letter-spacing: 2pt; }

.copyright { font-size: 7.4pt; color: #333; padding-top: 4.2in; }
.copyright p { text-align: left; margin-bottom: 4pt; }

/* TOC */
.toc a { color: #111; text-decoration: none; }
.toc li { list-style: none; margin: 0 0 5pt 0; font-size: 9pt; }
.toc ul { padding: 0; }
.toc a::after { content: leader('.') target-counter(attr(href), page); }
.toc .sub { font-size: 7.4pt; color: #555; display: block; }

/* section opener */
.sect-head { break-before: page; border-bottom: 2pt solid #b4500b; padding-bottom: 5pt; margin-bottom: 7pt; string-set: sect content(text); }
.sect-head h1 { string-set: sect content(text); }
.sect-langs { font-size: 8.4pt; color: #1f3b57; margin-bottom: 7pt; }
.sect-langs .ar { font-size: 10.5pt; }
.note { background: #f6efe6; border-left: 3pt solid #b4500b; padding: 5pt 7pt; font-size: 7.9pt; margin-bottom: 9pt; }
.note p { margin: 0; }

/* term table */
table.lex { width: 100%; border-collapse: collapse; table-layout: fixed; }
table.lex thead th { font-size: 7pt; font-weight: 700; color: #fff; background: #1f3b57; padding: 2.5pt 3pt; text-align: left; }
table.lex thead th.arh { text-align: right; font-family: 'Naskh'; font-size: 8pt; }
table.lex td { padding: 2.4pt 3pt; vertical-align: top; font-size: 8.1pt; line-height: 1.25; border-bottom: 0.4pt solid #d8d8d8; }
table.lex tr:nth-child(even) td { background: #f4f6f9; }
table.lex td.n { color: #888; font-size: 6.2pt; padding-top: 3.2pt; }
table.lex td.fr { font-weight: 700; }
table.lex td.fr .g { font-weight: 400; font-style: italic; color: #777; font-size: 6.6pt; }
table.lex td.so { font-style: italic; }
table.lex td.ar { text-align: right; font-size: 10.2pt; line-height: 1.25; padding-top: 0.6pt; padding-bottom: 1pt; }
table.lex tr { break-inside: avoid; }
col.c-n { width: 0.27in; } col.c-fr { width: 1.27in; } col.c-en { width: 1.13in; } col.c-so { width: 1.1in; } col.c-ar { width: 0.98in; }
.star { color: #b4500b; font-style: normal; font-weight: 700; }

/* phrases */
.phr { break-inside: avoid; margin: 0 0 4pt 0; padding: 3pt 6pt; line-height: 1.3; border: 0.5pt solid #cfd6de; border-radius: 3pt; }
.phr .fr { font-weight: 700; }
.phr .en { color: #333; }
.phr .so { font-style: italic; color: #333; }
.phr .ar { display: block; text-align: right; font-size: 10pt; line-height: 1.35; }
.phr span.lab { font-size: 6pt; color: #888; font-weight: 700; display: inline-block; width: 16pt; font-style: normal; }

/* guides */
table.guide { width: 100%; border-collapse: collapse; margin: 3pt 0 8pt 0; }
table.guide th, table.guide td { border: 0.4pt solid #bbb; padding: 2.5pt 4pt; font-size: 7.6pt; vertical-align: top; text-align: left; }
table.guide th { background: #1f3b57; color: #fff; }
table.guide td.ar { font-size: 11pt; text-align: center; padding: 1pt 4pt; }

/* index */
.idx { columns: 2; column-gap: 0.22in; font-size: 7.4pt; line-height: 1.3; }
.idx .letter { font-family: 'Mont'; font-weight: 800; color: #b4500b; font-size: 10pt; margin: 5pt 0 2pt; break-after: avoid; }
.idx .e { margin: 0 0 1pt 0; padding-left: 8pt; text-indent: -8pt; }
.idx a { color: #111; text-decoration: none; }
.idx a::after { content: ", p. " target-counter(attr(href), page); color: #555; }
.idx-head { string-set: sect content(text); }
.small { font-size: 7.4pt; color: #444; }
.center { text-align: center; }
"""


def term_rows(sec):
    out = []
    for t in sec["terms"]:
        g = GENRE.get(t["g"], t["g"])
        star = '<span class="star">*</span>' if "B" in t["flag"] else ""
        out.append(
            f'<tr id="{t["id"]}"><td class="n">{t["n"]}</td>'
            f'<td class="fr">{esc(t["fr"])} <span class="g">{g}</span></td>'
            f'<td class="en">{esc(t["en"])}</td>'
            f'<td class="so">{esc(t["so"])}{star}</td>'
            f'<td class="ar" dir="rtl" lang="ar">{esc(t["ar"])}</td></tr>')
    return "\n".join(out)


def section_html(i, sec):
    rows = term_rows(sec)
    phr = "\n".join(
        f'<div class="phr"><div class="fr"><span class="lab">FR</span>{esc(p["fr"])}</div>'
        f'<div class="en"><span class="lab">EN</span>{esc(p["en"])}</div>'
        f'<div class="so"><span class="lab">SO</span>{esc(p["so"])}</div>'
        f'<div class="ar" dir="rtl" lang="ar">{esc(p["ar"])}</div></div>' for p in sec["phrases"])
    return f"""
<div class="sect-head" id="s-{sec['key']}"><h1>{i}. {esc(sec['fr'])}</h1></div>
<div class="sect-langs">{esc(sec['en'])} &nbsp;·&nbsp; <i>{esc(sec['so'])}</i> &nbsp;·&nbsp; <span class="ar" dir="rtl">{esc(sec['ar'])}</span></div>
<div class="note"><p>{NOTES[sec['key']]}</p></div>
<h2 id="p-{sec['key']}">Phrases utiles sur le chantier</h2>
{phr}
<h2>Vocabulaire</h2>
<table class="lex">
<colgroup><col class="c-n"><col class="c-fr"><col class="c-en"><col class="c-so"><col class="c-ar"></colgroup>
<thead><tr><th>N°</th><th>Français</th><th>English</th><th>Soomaali</th><th class="arh">العربية</th></tr></thead>
<tbody>
{rows}
</tbody></table>
"""


def index_html(sections, lang):
    entries = []
    for s in sections:
        for t in s["terms"]:
            if lang == "fr":
                entries.append((sort_key(t["fr"]), t["fr"], t["id"], ""))
            else:
                for en in [e.strip() for e in t["en"].split(",")]:
                    entries.append((sort_key(en), en, t["id"], t["fr"]))
    entries.sort(key=lambda e: (e[0], e[1]))
    out, letter = [], None
    for key, label, tid, fr in entries:
        L = key[:1].upper()
        if L != letter:
            letter = L
            out.append(f'<div class="letter">{L}</div>')
        extra = f' <span class="small">— {esc(fr)}</span>' if fr else ""
        out.append(f'<div class="e"><a href="#{tid}">{esc(label)}</a>{extra}</div>')
    return "\n".join(out)


def build():
    sections = load()
    total = sum(len(s["terms"]) for s in sections)
    nphr = sum(len(s["phrases"]) for s in sections)
    toc_items = "\n".join(
        f'<li><a href="#s-{s["key"]}">{i}. {esc(s["fr"])}</a><span class="sub">{esc(s["en"])} · {len(s["terms"])} termes</span></li>'
        for i, s in enumerate(sections, 1))
    body = f"""
<section class="front">
<div class="titlepage">
  <div class="t1">LEXIQUE DU BTP<br>EN 4 LANGUES</div>
  <div class="t2">Dictionnaire thématique de la construction</div>
  <div class="langs">Français · English · Soomaali<br><span class="ar" dir="rtl">العربية</span></div>
  <div class="t2" style="font-size:10pt;margin-top:20pt">{total} termes · {nphr} phrases de chantier · index alphabétique</div>
  <div class="author">DICIN</div>
</div>
</section>

<section class="front pb">
<div class="copyright">
<p><b>Lexique du BTP en 4 langues</b> — Français · English · Soomaali · العربية</p>
<p>© 2026 Dicin. Tous droits réservés. Aucune partie de cet ouvrage ne peut être reproduite sans l'autorisation écrite de l'auteur, sauf courtes citations.</p>
<p>Première édition, 2026. ISBN : attribué lors de la publication.</p>
<p>À titre pédagogique — ne remplace pas une étude par un professionnel qualifié. Les traductions sont données pour faciliter la communication sur chantier ;
elles ne remplacent pas une traduction juridique ou technique certifiée.</p>
<p>Polices : Noto Sans, Noto Serif, Noto Naskh Arabic, Montserrat (SIL Open Font License).</p>
</div>
</section>

<section class="front pb toc">
<h1>Sommaire</h1>
<ul>
<li><a href="#howto">Comment utiliser ce lexique</a></li>
<li><a href="#pron">Guide de prononciation (somali et arabe)</a></li>
{toc_items}
<li><a href="#idx-fr">Index alphabétique français</a></li>
<li><a href="#idx-en">English index</a></li>
</ul>
</section>

<section class="pb">
<h1 id="howto" class="idx-head">Comment utiliser ce lexique</h1>
<p>Ce lexique réunit <b>{total} termes</b> du bâtiment et des travaux publics en <b>français, anglais, somali et arabe</b>,
classés par thème, du matériau jusqu'à la réception des travaux. Il s'adresse aux ingénieurs, conducteurs de travaux, chefs de chantier,
métreurs, enseignants et étudiants de la filière BTP, ainsi qu'aux traducteurs et ONG qui travaillent dans la Corne de l'Afrique,
au Moyen-Orient ou avec des équipes multilingues.</p>
<h3>Organisation</h3>
<p>Chaque thème commence par une <b>note de prononciation et d'usage</b>, suivie du tableau des termes, puis de <b>six phrases utiles</b>
sur le chantier dans les quatre langues. Les termes sont numérotés de 1 à {total}. En fin d'ouvrage, un <b>index alphabétique français</b>
et un <b>index anglais</b> renvoient à la page de chaque terme.</p>
<h3>Conventions</h3>
<table class="guide">
<tr><th>Signe</th><th>Signification</th></tr>
<tr><td>n.m. / n.f.</td><td>nom masculin / nom féminin (pl. = pluriel)</td></tr>
<tr><td>v.</td><td>verbe ; en arabe, on donne le nom d'action (maṣdar), en somali la forme impérative, qui est la forme du dictionnaire.</td></tr>
<tr><td><span class="star">*</span></td><td>terme somali <b>emprunté</b> (à l'italien, à l'anglais, à l'arabe ou au français), d'usage courant sur les chantiers.</td></tr>
<tr><td>( )</td><td>variante, précision ou abréviation courante.</td></tr>
</table>
<h3>Variantes régionales</h3>
<p>Le somali des chantiers varie entre Djibouti, le Somaliland, la Somalie et la région somalie d'Éthiopie ; les techniciens utilisent
souvent le mot emprunté plutôt qu'un équivalent somali. Nous donnons la forme la plus compréhensible ; en cas de doute, montrez l'objet
ou le plan. L'arabe est donné en <b>arabe standard moderne</b>, avec entre parenthèses une variante usuelle lorsque le terme de chantier
diffère (par exemple <span class="ar">كمرة</span> / <span class="ar">جسر</span> pour « poutre »).</p>
<h3>In English</h3>
<p>This four-language construction glossary (French, English, Somali, Arabic) is arranged by trade. Each section opens with a short
pronunciation and usage note, followed by the term table and six useful site phrases. An English index at the back sends you from the
English term to its page.</p>
<p><b>Astuce :</b> pour être compris rapidement sur un chantier multilingue, combinez le mot, le geste et le plan. Un croquis vaut mieux qu'une longue phrase.</p>
<p class="small"><i>À titre pédagogique — ne remplace pas une étude par un professionnel qualifié.</i></p>
</section>

<section class="pb">
<h1 id="pron" class="idx-head">Guide de prononciation</h1>
<h2>Le somali</h2>
<p>Le somali s'écrit en alphabet latin depuis 1972. La plupart des lettres se prononcent comme en français, sauf :</p>
<table class="guide">
<tr><th>Lettre</th><th>Son</th><th>Exemple</th></tr>
<tr><td><b>c</b></td><td>son de gorge, comme le ʿayn arabe <span class="ar">ع</span></td><td><i>ciid</i> (sable), <i>carro</i> (terre)</td></tr>
<tr><td><b>x</b></td><td>h fortement soufflé, comme <span class="ar">ح</span></td><td><i>xadhig</i> (corde), <i>xagal</i> (angle)</td></tr>
<tr><td><b>dh</b></td><td>d rétroflexe (langue retournée), proche d'un r bref</td><td><i>dhagax</i> (pierre)</td></tr>
<tr><td><b>q</b></td><td>k prononcé au fond de la gorge, comme <span class="ar">ق</span></td><td><i>quful</i> (serrure)</td></tr>
<tr><td><b>kh</b></td><td>comme la jota espagnole, <span class="ar">خ</span></td><td><i>khatar</i> (danger)</td></tr>
<tr><td><b>sh</b></td><td>comme « ch » dans « chantier »</td><td><i>shub</i> (béton)</td></tr>
<tr><td><b>j</b></td><td>comme « dj » dans « Djibouti »</td><td><i>jaranjaro</i> (escalier)</td></tr>
<tr><td><b>g</b></td><td>toujours dur, comme dans « gare »</td><td><i>goob</i> (lieu)</td></tr>
<tr><td><b>w, y</b></td><td>comme en anglais</td><td><i>wiish</i> (grue)</td></tr>
<tr><td><b>aa, ee, ii, oo, uu</b></td><td>voyelles longues : à tenir deux fois plus longtemps</td><td><i>loox</i> (planche)</td></tr>
<tr><td><b>'</b></td><td>coup de glotte (petite pause)</td><td><i>go'</i> (pièce de tissu)</td></tr>
</table>
<h2>L'arabe</h2>
<p>L'arabe s'écrit et se lit <b>de droite à gauche</b> ; les lettres se lient entre elles. Les chiffres, eux, se lisent de gauche à droite.
Les sons difficiles pour un francophone :</p>
<table class="guide">
<tr><th>Lettre</th><th>Translit.</th><th>Son</th><th>Exemple</th></tr>
<tr><td class="ar">ح</td><td>ḥ</td><td>h soufflé, gorge serrée</td><td><span class="ar">حديد</span> ḥadīd (fer)</td></tr>
<tr><td class="ar">خ</td><td>kh</td><td>jota espagnole, r raclé</td><td><span class="ar">خرسانة</span> kharasāna (béton)</td></tr>
<tr><td class="ar">ع</td><td>ʿ</td><td>contraction de la gorge</td><td><span class="ar">عمود</span> ʿamūd (poteau)</td></tr>
<tr><td class="ar">غ</td><td>gh</td><td>r grasseyé parisien</td><td><span class="ar">غبار</span> ghubār (poussière)</td></tr>
<tr><td class="ar">ق</td><td>q</td><td>k très profond</td><td><span class="ar">قفل</span> qufl (serrure)</td></tr>
<tr><td class="ar">ص ض ط ظ</td><td>ṣ ḍ ṭ ẓ</td><td>s, d, t, z « emphatiques », langue large</td><td><span class="ar">طوب</span> ṭūb (brique)</td></tr>
<tr><td class="ar">ث ذ</td><td>th, dh</td><td>th anglais de « think » / « this »</td><td><span class="ar">ثقل</span> thiql (poids)</td></tr>
<tr><td class="ar">ة</td><td>-a</td><td>terminaison féminine, prononcée « a »</td><td><span class="ar">بلاطة</span> balāṭa (dalle)</td></tr>
</table>
</section>

{''.join(section_html(i, s) for i, s in enumerate(sections, 1))}

<section class="pb">
<h1 id="idx-fr" class="idx-head">Index alphabétique français</h1>
<div class="idx">{index_html(sections, 'fr')}</div>
</section>

<section class="pb">
<h1 id="idx-en" class="idx-head">English index</h1>
<p class="small">Each English term points to the French entry and its page.</p>
<div class="idx">{index_html(sections, 'en')}</div>
</section>

<section class="pb">
<h1 class="idx-head">Notes</h1>
<p class="small">Notez ici les termes propres à votre chantier, à votre région ou à votre entreprise.</p>
<table class="guide">
<tr><th style="width:25%">Français</th><th style="width:25%">English</th><th style="width:25%">Soomaali</th><th style="width:25%">العربية</th></tr>
{''.join('<tr><td style="height:17pt"></td><td></td><td></td><td></td></tr>' for _ in range(21))}
</table>
</section>
"""
    doc = f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{CSS.replace('FONTS', 'file://' + FONTS)}</style></head><body>{body}</body></html>"
    with open(os.path.join(HERE, "interior.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    out = os.path.join(BOOK, "interior.pdf")
    HTML(string=doc, base_url=HERE).write_pdf(out, pdf_variant=None)
    # Review list for Hamza (Somali terms flagged V)
    with open(os.path.join(BOOK, "somali-review.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "section", "francais", "english", "somali_propose", "emprunt", "a_verifier", "correction"])
        for s in sections:
            for t in s["terms"]:
                w.writerow([t["n"], s["key"], t["fr"], t["en"], t["so"], "oui" if "B" in t["flag"] else "",
                            "oui" if "V" in t["flag"] else "", ""])
        for s in sections:
            for p in s["phrases"]:
                w.writerow(["phrase", s["key"], p["fr"], p["en"], p["so"], "", "oui", ""])
    print("terms", total, "phrases", nphr, "->", out)


if __name__ == "__main__":
    build()
