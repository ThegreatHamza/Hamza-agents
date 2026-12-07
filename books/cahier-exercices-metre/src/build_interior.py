#!/usr/bin/env python3
"""Build interior PDF of 'Métré du bâtiment — 100 exercices corrigés' (8.5 x 11 in, KDP paperback).
Usage: python3 build_interior.py  -> ../interior.pdf + ../answers.csv"""
import csv
import math
import os

from weasyprint import HTML

import exercises as E

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
FONTS = os.path.join(os.path.dirname(BOOK), "_fonts")
f = E.f

CSS = """
@font-face { font-family: 'NS'; src: url('FONTS/NotoSans-400.ttf'); font-weight: 400; }
@font-face { font-family: 'NS'; src: url('FONTS/NotoSans-700.ttf'); font-weight: 700; }
@font-face { font-family: 'NS'; src: url('FONTS/NotoSans-400i.ttf'); font-style: italic; }
@font-face { font-family: 'Mont'; src: url('FONTS/Montserrat-800.ttf'); font-weight: 800; }
@font-face { font-family: 'DV'; src: url('file:///usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'); }
@font-face { font-family: 'DV'; src: url('file:///usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'); font-weight: 700; }
@font-face { font-family: 'Mont'; src: url('FONTS/Montserrat-500.ttf'); font-weight: 500; }
@page { size: 8.5in 11in; margin: 0.75in 0.65in 0.8in 0.9in;
  @bottom-center { content: counter(page); font: 9pt 'NS', 'DV'; color: #444; } }
@page :left { margin: 0.75in 0.9in 0.8in 0.65in;
  @top-left { content: string(part) " " string(chap); font: italic 8pt 'NS'; color: #666; } }
@page :right { @top-right { content: string(part) " " string(chap); font: italic 8pt 'NS'; color: #666; } }
@page front { @bottom-center { content: none; } @top-left { content: none; } @top-right { content: none; } }
html { font-family: 'NS', 'DV', sans-serif; font-size: 10pt; line-height: 1.42; color: #111; }
.front { page: front; }
.pb { break-before: page; }
h1 { font-family: 'Mont'; font-weight: 800; font-size: 22pt; color: #b4500b; margin: 0 0 8pt; line-height: 1.15; }
h2 { font-family: 'Mont'; font-weight: 800; font-size: 14pt; color: #1f3b57; margin: 14pt 0 6pt; }
h3 { font-size: 10.5pt; color: #1f3b57; margin: 10pt 0 4pt; }
p { margin: 0 0 6pt; text-align: justify; hyphens: auto; }
.part { string-set: part content(text), chap ""; }
.chapset { string-set: chap "· " content(text); }
.titlepage { text-align: center; padding-top: 1.6in; }
.titlepage .t1 { font-family: 'Mont'; font-weight: 800; font-size: 34pt; color: #b4500b; line-height: 1.1; }
.titlepage .t2 { font-family: 'Mont'; font-weight: 500; font-size: 17pt; color: #1f3b57; margin-top: 14pt; }
.titlepage .t3 { font-size: 11pt; margin-top: 30pt; color: #333; line-height: 1.7; }
.titlepage .author { margin-top: 110pt; font-family: 'Mont'; font-weight: 800; font-size: 16pt; letter-spacing: 3pt; }
.copyright { font-size: 8.5pt; padding-top: 6.2in; color: #333; }
.toc a { color: #111; text-decoration: none; }
.toc a::after { content: leader('.') target-counter(attr(href), page); }
.toc li { list-style: none; margin: 0 0 4pt; }
.toc ul { padding: 0; }
.toc .lvl2 { padding-left: 16pt; font-size: 9.5pt; }
.chap-open { break-before: page; border-bottom: 3pt solid #b4500b; padding-bottom: 6pt; margin-bottom: 10pt; }
.chap-intro { background: #f6efe6; padding: 7pt 10pt; border-left: 4pt solid #b4500b; margin-bottom: 12pt; font-size: 9.5pt; }
.ex { break-inside: avoid; border: 0.8pt solid #c9d2dc; border-radius: 4pt; padding: 7pt 10pt 5pt; margin: 0 0 10pt; }
.ex .hd { font-family: 'Mont'; font-weight: 800; color: #1f3b57; font-size: 11pt; margin-bottom: 4pt; }
.ex .hd .num { color: #fff; background: #b4500b; padding: 1pt 6pt; border-radius: 3pt; margin-right: 6pt; }
.ex .fig { float: right; margin: 0 0 2pt 10pt; background: #fff; padding: 2pt; border: 0.5pt solid #e4e8ee; }
.ex .calc { margin-top: 5pt; height: 1.35in;
  background-image: linear-gradient(#e4e8ee 0.6pt, transparent 0.6pt); background-size: 100% 0.2in; border-top: 0.6pt solid #c9d2dc; }
.ex .calc span { font-size: 7.5pt; color: #8a96a3; background: #fff; padding-right: 4pt; }
.ex .rep { clear: both; font-size: 9pt; margin-top: 3pt; color: #333; }
.cor { break-inside: avoid; margin: 0 0 10pt; padding-bottom: 6pt; border-bottom: 0.6pt dashed #c9d2dc; }
.cor .hd { font-family: 'Mont'; font-weight: 800; color: #1f3b57; font-size: 10.5pt; margin-bottom: 2pt; }
.cor .hd .num { color: #b4500b; margin-right: 6pt; }
.cor ol { margin: 2pt 0 4pt 16pt; padding: 0; font-size: 9.4pt; }
.cor li { margin-bottom: 1pt; }
.ans { display: inline-block; background: #1f3b57; color: #fff; font-weight: 700; padding: 2pt 8pt; border-radius: 3pt; font-size: 9.4pt; }
table.dqe { border-collapse: collapse; margin: 6pt 0; font-size: 9pt; width: 100%; }
table.dqe th, table.dqe td { border: 0.6pt solid #9aa7b5; padding: 3pt 5pt; text-align: left; }
table.dqe th { background: #1f3b57; color: #fff; }
table.form { border-collapse: collapse; width: 100%; margin: 4pt 0 10pt; font-size: 9pt; }
table.form th, table.form td { border: 0.6pt solid #b9c3ce; padding: 3pt 6pt; text-align: left; vertical-align: top; }
table.form th { background: #1f3b57; color: #fff; }
table.form tr:nth-child(even) td { background: #f4f6f9; }
table.quick { border-collapse: collapse; width: 100%; font-size: 8.2pt; }
table.quick td { border-bottom: 0.5pt solid #ddd; padding: 2pt 4pt; vertical-align: top; }
table.quick td.n { font-weight: 700; color: #b4500b; width: 0.4in; }
.small { font-size: 8.5pt; color: #444; }
.warn { border: 1pt solid #b4500b; padding: 6pt 9pt; font-size: 9pt; margin: 8pt 0; }
"""


def formulaire():
    bars = "".join(f"<tr><td>HA{d}</td><td>{f(E.kg_per_m(d), 3)}</td><td>{f(math.pi * d * d / 4 / 100, 2)}</td></tr>"
                   for d in (6, 8, 10, 12, 14, 16, 20, 25))
    return f"""
<h1 id="formulaire" class="part">Formulaire</h1>
<h2>Surfaces</h2>
<table class="form"><tr><th>Figure</th><th>Formule</th><th>Figure</th><th>Formule</th></tr>
<tr><td>Rectangle</td><td>S = L × l</td><td>Cercle</td><td>S = π × D² / 4 = π × R²</td></tr>
<tr><td>Triangle</td><td>S = b × h / 2</td><td>Couronne</td><td>S = π/4 × (De² − Di²)</td></tr>
<tr><td>Trapèze</td><td>S = (B + b) / 2 × h</td><td>Triangle (Héron)</td><td>S = √[p(p−a)(p−b)(p−c)], p = (a+b+c)/2</td></tr>
<tr><td>Polygone (coordonnées)</td><td>S = ½ |Σ (x<sub>i</sub>·y<sub>i+1</sub> − x<sub>i+1</sub>·y<sub>i</sub>)|</td><td>Surface en pente</td><td>S = S<sub>horizontale</sub> × √(1 + p²)</td></tr>
</table>
<h2>Volumes</h2>
<table class="form"><tr><th>Solide</th><th>Formule</th><th>Solide</th><th>Formule</th></tr>
<tr><td>Parallélépipède</td><td>V = L × l × h</td><td>Cylindre</td><td>V = π × D² / 4 × h</td></tr>
<tr><td>Prisme (tranchée, fossé)</td><td>V = section × longueur</td><td>Cône</td><td>V = π × D² / 4 × h / 3</td></tr>
<tr><td>Tronc de pyramide</td><td>V = h/3 × (A1 + A2 + √(A1·A2))</td><td>Pyramide</td><td>V = A<sub>base</sub> × h / 3</td></tr>
<tr><td>Entre deux profils</td><td>V = (A1 + A2) / 2 × d</td><td>Méthode des carreaux</td><td>V = A/4 × (Σh1 + 2Σh2 + 3Σh3 + 4Σh4)</td></tr>
</table>
<h2>Conversions</h2>
<p>1 m³ = 1 000 L = 1 000 dm³ ; 1 L = 1 dm³ = 1 000 cm³ ; 1 m² = 10 000 cm² ; 1 t = 1 000 kg ; 1 kN ≈ 100 kg (g ≈ 10 m/s²) ; pente 1,5 % = 1,5 cm par mètre.</p>
<h2>Valeurs indicatives utilisées dans ce cahier</h2>
<table class="form"><tr><th>Ouvrage</th><th>Valeur indicative</th></tr>
<tr><td>Béton courant dosé à 350 kg/m³</td><td>350 kg de ciment, 400 L de sable, 800 L de gravier, 175 L d'eau par m³</td></tr>
<tr><td>Béton de propreté / gros béton</td><td>150 à 250 kg de ciment par m³</td></tr>
<tr><td>Poids volumique béton armé</td><td>25 kN/m³ (2,5 t/m³)</td></tr>
<tr><td>Acier</td><td>7 850 kg/m³</td></tr>
<tr><td>Parpaings 50 × 20 cm</td><td>10 blocs/m² ; mortier ≈ 0,012 m³/m² (variable selon l'épaisseur)</td></tr>
<tr><td>Foisonnement des terres</td><td>1,10 à 1,40 selon le sol (terre végétale ≈ 1,25 ; roche ≈ 1,50 et plus)</td></tr>
<tr><td>Pertes courantes</td><td>parpaings 5 % ; carrelage droit 8 à 10 % ; diagonale 15 % ; mortier 10 %</td></tr>
<tr><td>Peinture</td><td>8 à 12 m²/L par couche sur support lisse ; 5 à 7 m²/L sur support rugueux</td></tr>
</table>
<h2>Masse des aciers HA</h2>
<table class="form" style="width:60%"><tr><th>Barre</th><th>kg/m</th><th>Section (cm²)</th></tr>{bars}</table>
<div class="warn">Ces valeurs sont des ordres de grandeur pédagogiques. Sur un vrai projet, utilisez les valeurs du CCTP, des fiches techniques
des fabricants et des normes en vigueur. <b>À titre pédagogique — ne remplace pas une étude par un professionnel qualifié.</b></div>
"""


def ex_block(e):
    fig = f'<div class="fig">{e["fig"]}</div>' if e["fig"] else ""
    return (f'<div class="ex" id="ex-{e["num"]}"><div class="hd"><span class="num">{e["num"]}</span>{e["title"]}</div>{fig}'
            f'<div>{e["enonce"]}</div><div class="calc"><span>Calculs</span></div>'
            f'<div class="rep">Réponse : ……………………………………………… &nbsp; <span class="small">Corrigé p. <a href="#c-{e["num"]}" class="pref"></a></span></div></div>')


def cor_block(e):
    steps = "".join(f"<li>{s}</li>" for s in e["steps"])
    return (f'<div class="cor" id="c-{e["num"]}"><div class="hd"><span class="num">{e["num"]}</span>{e["title"]}</div>'
            f'<ol>{steps}</ol><span class="ans">Réponse : {e["answer"]}</span></div>')


def build():
    toc = []
    for i, c in enumerate(E.CHAPTERS, 1):
        toc.append(f'<li class="lvl2"><a href="#ch-{i}">{i}. {c["title"]} (exercices {i}.1 à {i}.10)</a></li>')
    exercises_html, cor_html = [], []
    for i, c in enumerate(E.CHAPTERS, 1):
        exercises_html.append(f'<div class="chap-open" id="ch-{i}"><h1 class="chapset" data-x="1">{i}. {c["title"]}</h1></div>'
                              f'<div class="chap-intro">{c["intro"]}</div>' + "".join(ex_block(e) for e in c["ex"]))
        cor_html.append(f'<h2 class="chapset" id="cc-{i}" style="break-before: {"auto" if i == 1 else "auto"}">{i}. {c["title"]} — corrigés</h2>'
                        + "".join(cor_block(e) for e in c["ex"]))
    quick = "".join(f'<tr><td class="n">{e["num"]}</td><td>{e["answer"]}</td></tr>' for e in E.EX)
    body = f"""
<section class="front"><div class="titlepage">
<div class="t1">MÉTRÉ DU BÂTIMENT</div>
<div class="t2">100 exercices corrigés</div>
<div class="t3">Surfaces · Volumes · Terrassements · Fondations · Béton armé<br>Maçonnerie · Enduits · Carrelage · Peinture · Petit DQE</div>
<div class="author">DICIN</div></div></section>

<section class="front pb"><div class="copyright">
<p><b>Métré du bâtiment — 100 exercices corrigés</b></p>
<p>© 2026 Dicin. Tous droits réservés. Aucune partie de cet ouvrage ne peut être reproduite sans l'autorisation écrite de l'auteur, sauf pour un usage
personnel de l'acheteur (photocopie des pages d'exercices pour ses propres calculs) et de courtes citations.</p>
<p>Première édition, 2026. ISBN : attribué lors de la publication.</p>
<p>Les prix, dosages et rendements sont des valeurs d'exemple pour l'entraînement au calcul ; ils varient selon les pays, les fournisseurs et les normes.
<b>À titre pédagogique — ne remplace pas une étude par un professionnel qualifié.</b></p>
<p class="small">Tous les résultats des corrigés ont été calculés et vérifiés par programme informatique.</p>
</div></section>

<section class="front pb toc"><h1>Sommaire</h1><ul>
<li><a href="#mode">Mode d'emploi</a></li><li><a href="#formulaire">Formulaire</a></li>
<li><a href="#partie1"><b>Partie 1 — Exercices</b></a></li>{''.join(toc)}
<li><a href="#partie2"><b>Partie 2 — Corrigés détaillés</b></a></li>
<li><a href="#quick">Réponses en bref</a></li></ul></section>

<section class="pb"><h1 id="mode" class="part">Mode d'emploi</h1>
<p>Ce cahier propose <b>100 exercices de métré</b> progressifs, répartis en <b>10 chapitres</b> de 10 exercices : surfaces, volumes, terrassements, fondations,
béton armé, maçonnerie, enduits, carrelage, peinture et petit DQE (devis quantitatif estimatif). Il s'adresse aux élèves de Bac Pro et BTS du bâtiment,
aux étudiants en génie civil, aux futurs métreurs et économistes de la construction, ainsi qu'aux artisans et chefs de chantier qui veulent chiffrer
leurs travaux avec méthode.</p>
<h3>Comment travailler</h3>
<p>1. Lisez l'énoncé et repérez les données (dimensions, épaisseurs, déductions). 2. Faites un croquis coté. 3. Écrivez la formule <i>avant</i> de remplacer
par les nombres. 4. Posez le calcul dans la zone « Calculs » en gardant les unités. 5. Comparez avec le corrigé détaillé de la partie 2 : chaque exercice
renvoie à la page de son corrigé.</p>
<h3>Règles d'or du métreur</h3>
<p>• Toujours la même unité dans un calcul (mètres pour les longueurs). • Déduire les ouvertures et ajouter les tableaux quand c'est demandé.
• Distinguer volume en place, foisonné et compacté. • Arrondir les commandes <b>au nombre entier supérieur</b> (sacs, cartons, rotations).
• Noter les hypothèses : un métré doit pouvoir être relu et vérifié par un tiers.</p>
<p>Certains exercices réutilisent le résultat d'un exercice précédent (par exemple le séjour de l'exercice 1.2 est carrelé à l'exercice 8.1) :
c'est ainsi que l'on travaille sur un vrai dossier.</p>
<p>Les montants sont exprimés en euros à titre d'exemple ; la méthode est la même en francs Djibouti, francs CFA, dirhams ou dinars.</p>
</section>

<section class="pb">{formulaire()}</section>

<section class="pb"><h1 id="partie1" class="part">Partie 1 — Exercices</h1>
<p>Les 100 exercices sont présentés par chapitre, du plus simple au plus complet. Utilisez la zone quadrillée pour vos calculs.</p>
{''.join(exercises_html)}
</section>

<section class="pb"><h1 id="partie2" class="part">Partie 2 — Corrigés détaillés</h1>
<p>Chaque corrigé donne la méthode, les calculs intermédiaires et le résultat. Les résultats sont arrondis à l'affichage ; les calculs internes
conservent toute la précision.</p>
{''.join(cor_html)}
</section>

<section class="pb"><h1 id="quick" class="part">Réponses en bref</h1>
<p class="small">Pour vérifier rapidement un résultat avant de lire le corrigé détaillé.</p>
<table class="quick">{quick}</table></section>
"""
    css = CSS.replace("FONTS", "file://" + FONTS) + ".pref::after { content: target-counter(attr(href), page); } a.pref { color:#444; text-decoration:none; }"
    doc = f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>"
    with open(os.path.join(HERE, "interior.html"), "w", encoding="utf-8") as fh:
        fh.write(doc)
    HTML(string=doc, base_url=HERE).write_pdf(os.path.join(BOOK, "interior.pdf"))
    with open(os.path.join(BOOK, "answers.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["exercice", "titre", "reponse", "valeurs_brutes"])
        for e in E.EX:
            w.writerow([e["num"], e["title"], e["answer"].replace(" ", " "), "; ".join(f"{k}={v:.6g}" for k, v in e["values"].items())])
    print("ok", len(E.EX))


if __name__ == "__main__":
    build()
