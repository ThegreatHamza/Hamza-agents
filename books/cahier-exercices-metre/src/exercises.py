#!/usr/bin/env python3
"""100 exercices de métré : énoncés, figures et corrigés. Every number in a corrigé is computed here."""
import math

# ---------------------------------------------------------------- formatting
NB = " "


def f(x, d=2):
    """French number format: 1 234,56"""
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", NB)


def f0(x):
    return f(x, 0)


def eur(x):
    return f(x, 2) + NB + "€"


def up(x):
    """round up (orders: bags, cartons, trucks) with a small tolerance for float noise"""
    return int(math.ceil(x - 1e-9))


def m2(x, d=2):
    return f(x, d) + NB + "m²"


def m3(x, d=3):
    return f(x, d) + NB + "m³"


def ml(x, d=2):
    return f(x, d) + NB + "m"


STEEL = 7850.0  # kg/m3


def kg_per_m(d_mm):
    return math.pi * (d_mm / 1000) ** 2 / 4 * STEEL


# ---------------------------------------------------------------- SVG helpers
def svg_poly(polys, labels=(), w_px=210, h_px=135, pad=24, hatch=False, extra=""):
    """polys: list of point lists in metres (y up). labels: (x, y, text[, anchor])."""
    xs = [p[0] for poly in polys for p in poly] + [l[0] for l in labels]
    ys = [p[1] for poly in polys for p in poly] + [l[1] for l in labels]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    sx = (w_px - 2 * pad) / max(maxx - minx, 1e-6)
    sy = (h_px - 2 * pad) / max(maxy - miny, 1e-6)
    s = min(sx, sy)
    ox = pad + ((w_px - 2 * pad) - s * (maxx - minx)) / 2
    oy = pad + ((h_px - 2 * pad) - s * (maxy - miny)) / 2

    def T(x, y):
        return ox + (x - minx) * s, h_px - (oy + (y - miny) * s)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px}" height="{h_px}" viewBox="0 0 {w_px} {h_px}">',
           '<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           '<line x1="0" y1="0" x2="0" y2="6" stroke="#c9a27a" stroke-width="1.2"/></pattern></defs>']
    for i, poly in enumerate(polys):
        pts = " ".join(f"{T(x, y)[0]:.1f},{T(x, y)[1]:.1f}" for x, y in poly)
        fill = "url(#h)" if (hatch and i == 0) else ("#f3e6d8" if i == 0 else "#ffffff")
        out.append(f'<polygon points="{pts}" fill="{fill}" stroke="#1f3b57" stroke-width="1.4"/>')
    for l in labels:
        x, y, t = l[0], l[1], l[2]
        anchor = l[3] if len(l) > 3 else "middle"
        X, Y = T(x, y)
        out.append(f'<text x="{X:.1f}" y="{Y:.1f}" font-size="9" font-family="NS" fill="#b4500b" text-anchor="{anchor}">{t}</text>')
    out.append(extra)
    out.append("</svg>")
    return "".join(out)


def rect(x0, y0, w, h):
    return [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]


def circle_svg(d_txt, inner_txt=None, w_px=150, h_px=130):
    c = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px}" height="{h_px}"><circle cx="{w_px/2}" cy="{h_px/2}" r="52" fill="#f3e6d8" stroke="#1f3b57" stroke-width="1.4"/>'
    if inner_txt:
        c += f'<circle cx="{w_px/2}" cy="{h_px/2}" r="40" fill="#fff" stroke="#1f3b57" stroke-width="1.4"/>'
        c += f'<line x1="{w_px/2-40}" y1="{h_px/2+6}" x2="{w_px/2+40}" y2="{h_px/2+6}" stroke="#b4500b"/><text x="{w_px/2}" y="{h_px/2+1}" font-size="9" fill="#b4500b" text-anchor="middle" font-family="NS">{inner_txt}</text>'
    c += f'<line x1="{w_px/2-52}" y1="{h_px/2-20}" x2="{w_px/2+52}" y2="{h_px/2-20}" stroke="#b4500b"/><text x="{w_px/2}" y="{h_px/2-24}" font-size="9" fill="#b4500b" text-anchor="middle" font-family="NS">{d_txt}</text></svg>'
    return c


# ---------------------------------------------------------------- exercises
EX = []
CHAPTERS = []


def chapter(title, intro):
    CHAPTERS.append(dict(title=title, intro=intro, ex=[]))


def ex(title, enonce, steps, answer, fig="", values=None):
    ch = CHAPTERS[-1]
    num = f"{len(CHAPTERS)}.{len(ch['ex']) + 1}"
    item = dict(num=num, title=title, enonce=enonce, steps=steps, answer=answer, fig=fig, values=values or {})
    ch["ex"].append(item)
    EX.append(item)


# ===================================================================== 1 SURFACES
chapter("Surfaces", "Calculer des aires planes : pièces, murs, pignons, terrains, toitures. "
        "Unité de résultat : m², arrondi au centième.")

L, l = 4.20, 3.60
A = L * l
ex("Sol d'une chambre",
   f"Une chambre rectangulaire mesure {ml(L)} × {ml(l)} (dimensions intérieures). Calculer la surface du sol à carreler.",
   [f"S = L × l = {f(L)} × {f(l)}", f"S = {m2(A)}"], m2(A),
   svg_poly([rect(0, 0, L, l)], [(L / 2, -0.35, f"{f(L)} m"), (L + 0.2, l / 2, f"{f(l)} m", "start")]), {"S": A})

L1, l1, cx, cy = 6.40, 4.50, 2.10, 1.80
A = L1 * l1 - cx * cy
ex("Séjour en L",
   f"Un séjour a la forme d'un rectangle de {ml(L1)} × {ml(l1)} auquel il manque un angle rectangulaire de "
   f"{ml(cx)} × {ml(cy)} (voir figure). Calculer sa surface.",
   [f"Rectangle complet : {f(L1)} × {f(l1)} = {m2(L1 * l1)}",
    f"Angle à déduire : {f(cx)} × {f(cy)} = {m2(cx * cy)}",
    f"S = {f(L1 * l1)} − {f(cx * cy)} = {m2(A)}"], m2(A),
   svg_poly([[(0, 0), (L1, 0), (L1, l1 - cy), (L1 - cx, l1 - cy), (L1 - cx, l1), (0, l1)]],
            [(L1 / 2, -0.45, f"{f(L1)} m"), (-0.2, l1 / 2, f"{f(l1)} m", "end"),
             (L1 - cx / 2, l1 - cy - 0.45, f"{f(cx)}"), (L1 + 0.15, l1 - cy / 2, f"{f(cy)}", "start")]), {"S": A})

a, b, h = 5.00, 4.00, 2.80
P = 2 * (a + b)
door = 0.90 * 2.10
win = 2 * 1.20 * 1.25
A = P * h - door - win
ex("Murs d'une pièce",
   f"Une pièce mesure {ml(a)} × {ml(b)} à l'intérieur, hauteur sous plafond {ml(h)}. Elle comporte une porte de "
   f"0,90 × 2,10 m et deux fenêtres de 1,20 × 1,25 m. Calculer la surface nette des murs à enduire.",
   [f"Périmètre intérieur : 2 × ({f(a)} + {f(b)}) = {ml(P)}",
    f"Surface brute : {f(P)} × {f(h)} = {m2(P * h)}",
    f"Porte : 0,90 × 2,10 = {m2(door)} ; fenêtres : 2 × 1,20 × 1,25 = {m2(win)}",
    f"S nette = {f(P * h)} − {f(door)} − {f(win)} = {m2(A)}"], m2(A), "", {"S": A})

w, he, hf = 8.00, 3.00, 4.60
A = w * he + w * (hf - he) / 2
ex("Mur pignon",
   f"Un mur pignon a une largeur de {ml(w)}, une hauteur à l'égout de {ml(he)} et une hauteur au faîtage de {ml(hf)}. "
   f"Calculer sa surface.",
   [f"Partie rectangulaire : {f(w)} × {f(he)} = {m2(w * he)}",
    f"Triangle : {f(w)} × ({f(hf)} − {f(he)}) / 2 = {m2(w * (hf - he) / 2)}",
    f"S = {m2(A)}"], m2(A),
   svg_poly([[(0, 0), (w, 0), (w, he), (w / 2, hf), (0, he)]],
            [(w / 2, -0.4, f"{f(w)} m"), (w + 0.15, he / 2, f"{f(he)}", "start"), (w / 2 + 0.25, hf + 0.15, f"faîtage {f(hf)}", "start")]),
   {"S": A})

B, b_, h = 32.00, 24.50, 18.00
A = (B + b_) / 2 * h
ex("Terrain trapézoïdal",
   f"Un terrain a la forme d'un trapèze : grande base {ml(B)}, petite base {ml(b_)}, distance entre les bases {ml(h)}. "
   f"Calculer sa surface.",
   [f"S = (B + b) / 2 × h = ({f(B)} + {f(b_)}) / 2 × {f(h)}", f"S = {m2(A)}"], m2(A),
   svg_poly([[(0, 0), (B, 0), (B - 3, h), (B - 3 - b_, h)]],
            [(B / 2, -2.2, f"B = {f(B)} m"), (B - 3 - b_ / 2, h + 1.0, f"b = {f(b_)} m"), (B + 0.5, h / 2, f"h = {f(h)}", "start")]),
   {"S": A})

pts = [(0.0, 0.0), (42.0, 3.5), (38.5, 30.0), (-2.0, 26.0)]
s = 0
terms = []
for i in range(4):
    x1, y1 = pts[i]
    x2, y2 = pts[(i + 1) % 4]
    s += x1 * y2 - x2 * y1
    terms.append(f"({f(x1, 1)} × {f(y2, 1)} − {f(x2, 1)} × {f(y1, 1)}) = {f(x1 * y2 - x2 * y1)}")
A = abs(s) / 2
ex("Terrain par coordonnées",
   "Un géomètre a relevé les sommets d'une parcelle (en mètres) : A(0,0 ; 0,0), B(42,0 ; 3,5), C(38,5 ; 30,0), D(−2,0 ; 26,0). "
   "Calculer la surface par la méthode des coordonnées (formule de Gauss) : S = ½ |Σ (x<sub>i</sub>·y<sub>i+1</sub> − x<sub>i+1</sub>·y<sub>i</sub>)|.",
   ["On parcourt A → B → C → D → A :"] + terms + [f"Somme = {f(s)} ; S = {f(s)} / 2 = {m2(A)}"], m2(A),
   svg_poly([pts], [(0, -2.5, "A"), (42, 1.0, "B"), (38.5, 31.5, "C"), (-2, 27.5, "D")]), {"S": A})

a, b, c = 25.0, 31.0, 40.0
p = (a + b + c) / 2
A = math.sqrt(p * (p - a) * (p - b) * (p - c))
ex("Triangle par la formule de Héron",
   f"Une parcelle triangulaire a des côtés de {ml(a)}, {ml(b)} et {ml(c)}. Calculer sa surface "
   "(formule de Héron : S = √[p(p−a)(p−b)(p−c)], p = demi-périmètre).",
   [f"p = ({f(a)} + {f(b)} + {f(c)}) / 2 = {f(p)}",
    f"S = √[{f(p)} × {f(p - a)} × {f(p - b)} × {f(p - c)}] = √{f(p * (p - a) * (p - b) * (p - c))}",
    f"S = {m2(A)}"], m2(A), "", {"S": A})

D = 6.40
A = math.pi * D ** 2 / 4
ex("Radier circulaire",
   f"Le radier d'un château d'eau est un disque de diamètre {ml(D)}. Calculer sa surface.",
   [f"S = π × D² / 4 = π × {f(D)}² / 4", f"S = {m2(A)}"], m2(A), circle_svg(f"D = {f(D)} m"), {"S": A})

De, Di = 1.40, 1.00
A = math.pi / 4 * (De ** 2 - Di ** 2)
ex("Couronne d'un regard",
   f"Un regard circulaire a un diamètre extérieur de {ml(De)} et un diamètre intérieur de {ml(Di)}. "
   "Calculer la surface de la couronne (section de la paroi).",
   [f"S = π/4 × (De² − Di²) = π/4 × ({f(De ** 2, 4)} − {f(Di ** 2, 4)})", f"S = {m2(A, 3)}"], m2(A, 3),
   circle_svg(f"De = {f(De)} m", f"Di = {f(Di)} m"), {"S": A})

Lb, lb, deb, pente = 12.00, 8.00, 0.40, 0.30
Lh, lh = Lb + 2 * deb, lb + 2 * deb
Ah = Lh * lh
k = math.sqrt(1 + pente ** 2)
A = Ah * k
ex("Toiture à deux pans",
   f"Un bâtiment de {ml(Lb)} × {ml(lb)} est couvert par une toiture à deux pans de pente {f0(pente * 100)} %, "
   f"avec un débord de {ml(deb)} sur tout le pourtour. Calculer la surface de couverture (surface en rampant).",
   [f"Projection horizontale : ({f(Lb)} + 2 × {f(deb)}) × ({f(lb)} + 2 × {f(deb)}) = {f(Lh)} × {f(lh)} = {m2(Ah)}",
    f"Coefficient de pente : √(1 + p²) = √(1 + {f(pente)}²) = {f(k, 4)}",
    f"S = {f(Ah)} × {f(k, 4)} = {m2(A)}"], m2(A),
   svg_poly([[(0, 0), (lh, 0), (lh / 2, lh / 2 * pente)]],
            [(lh / 2, -0.45, f"{f(lh)} m (débords compris)"), (lh * 0.8, lh * 0.18, "p = 30 %", "start")], h_px=120),
   {"S": A})

# ===================================================================== 2 VOLUMES
chapter("Volumes", "Calculer des volumes : dalles, réservoirs, tas, fossés, troncs de pyramide. "
        "Unité : m³ arrondi au millième ; 1 m³ = 1 000 L.")

a, b, e = 6.00, 4.50, 0.15
V = a * b * e
ex("Volume d'une dalle", f"Une dalle mesure {ml(a)} × {ml(b)}, épaisseur {ml(e)}. Calculer le volume de béton.",
   [f"V = {f(a)} × {f(b)} × {f(e)}", f"V = {m3(V)}"], m3(V), "", {"V": V})

D, h = 2.50, 3.00
V = math.pi * D ** 2 / 4 * h
ex("Citerne cylindrique",
   f"Une citerne cylindrique a un diamètre intérieur de {ml(D)} et une hauteur d'eau utile de {ml(h)}. "
   "Calculer sa capacité en m³ et en litres.",
   [f"V = π × D² / 4 × h = π × {f(D)}² / 4 × {f(h)}", f"V = {m3(V)} = {f0(V * 1000)} L"],
   f"{m3(V)} soit {f0(V * 1000)} L", circle_svg(f"D = {f(D)} m"), {"V": V})

D, h = 4.00, 1.50
V = math.pi * D ** 2 / 4 * h / 3
ex("Tas de gravier conique",
   f"Un tas de gravier a la forme d'un cône : diamètre de base {ml(D)}, hauteur {ml(h)}. Calculer son volume.",
   [f"V = (π × D² / 4) × h / 3 = (π × {f(D)}² / 4) × {f(h)} / 3", f"V = {m3(V)}"], m3(V),
   svg_poly([[(0, 0), (D, 0), (D / 2, h)]], [(D / 2, -0.25, f"D = {f(D)} m"), (D / 2 + 0.1, h / 2, f"h = {f(h)}", "start")], h_px=120),
   {"V": V})

bp, bg, h, Lf = 0.60, 1.80, 0.80, 45.0
S = (bp + bg) / 2 * h
V = S * Lf
ex("Fossé trapézoïdal",
   f"Un fossé de {f0(Lf)} m de long a une section trapézoïdale : largeur au fond (plafond) {ml(bp)}, largeur en haut "
   f"(gueule) {ml(bg)}, profondeur {ml(h)}. Calculer le volume de terre à extraire.",
   [f"Section : ({f(bp)} + {f(bg)}) / 2 × {f(h)} = {m2(S, 3)}", f"V = {f(S, 3)} × {f(Lf)} = {m3(V)}"], m3(V),
   svg_poly([[(-(bg - bp) / 2, h), (bp + (bg - bp) / 2, h), (bp, 0), (0, 0)]],
            [(bp / 2, h + 0.1, f"gueule {f(bg)} m"), (bp / 2, -0.15, f"plafond {f(bp)} m"), (bp + 0.7, h / 2, f"h = {f(h)}", "start")], h_px=120),
   {"V": V})

a, b, h, conso = 3.20, 2.40, 1.80, 450
V = a * b * h
days = V * 1000 / conso
ex("Réservoir et autonomie",
   f"Un réservoir enterré mesure intérieurement {ml(a)} × {ml(b)} × {ml(h)} (hauteur d'eau). Une famille consomme "
   f"{conso} L par jour. Calculer la capacité en litres et le nombre de jours d'autonomie.",
   [f"V = {f(a)} × {f(b)} × {f(h)} = {m3(V)} = {f0(V * 1000)} L",
    f"Autonomie = {f0(V * 1000)} / {conso} = {f(days, 1)} jours"],
   f"{f0(V * 1000)} L ; {f(days, 1)} jours (soit 30 jours complets)", "", {"V": V, "jours": days})

A1, A2, h = 1.60 ** 2, 0.40 ** 2, 0.30
V = h / 3 * (A1 + A2 + math.sqrt(A1 * A2))
ex("Semelle en tronc de pyramide",
   "La partie supérieure d'une semelle forme un tronc de pyramide : base inférieure 1,60 × 1,60 m, base supérieure "
   f"0,40 × 0,40 m (pied du poteau), hauteur {ml(h)}. Calculer son volume avec V = h/3 × (A1 + A2 + √(A1·A2)).",
   [f"A1 = 1,60² = {m2(A1, 4)} ; A2 = 0,40² = {m2(A2, 4)} ; √(A1·A2) = {f(math.sqrt(A1 * A2), 4)}",
    f"V = {f(h)} / 3 × ({f(A1, 4)} + {f(A2, 4)} + {f(math.sqrt(A1 * A2), 4)})", f"V = {m3(V)}"], m3(V),
   svg_poly([[(0, 0), (1.6, 0), (1.0, h), (0.6, h)]], [(0.8, -0.1, "1,60 m"), (0.8, h + 0.05, "0,40 m"), (1.45, h / 2, f"{f(h)}", "start")], h_px=110),
   {"V": V})

Di, ep, Lb_ = 0.80, 0.08, 2.50
De = Di + 2 * ep
V = math.pi / 4 * (De ** 2 - Di ** 2) * Lb_
M = V * 2.5
ex("Buse en béton",
   f"Une buse en béton a un diamètre intérieur de {ml(Di)}, une épaisseur de paroi de {ml(ep)} et une longueur de {ml(Lb_)}. "
   "Calculer le volume de béton et la masse de la buse (béton : 2,5 t/m³).",
   [f"De = {f(Di)} + 2 × {f(ep)} = {ml(De)}",
    f"V = π/4 × ({f(De)}² − {f(Di)}²) × {f(Lb_)} = {m3(V)}",
    f"Masse = {f(V, 3)} × 2,5 = {f(M, 3)} t"], f"{m3(V)} ; {f(M, 2)} t", "", {"V": V, "M": M})

b, h, Lp, g = 0.20, 0.40, 5.00, 25.0
V = b * h * Lp
P = V * g
ex("Poids propre d'une poutre",
   f"Une poutre en béton armé mesure {ml(b)} × {ml(h)} × {ml(Lp)}. Le poids volumique du béton armé est {f0(g)} kN/m³. "
   "Calculer son volume et son poids.",
   [f"V = {f(b)} × {f(h)} × {f(Lp)} = {m3(V)}", f"P = {f(V, 3)} × {f0(g)} = {f(P)} kN (≈ {f(P / 10, 2)} t)"],
   f"{m3(V)} ; {f(P)} kN", "", {"V": V, "P": P})

v1, v2, v3 = 2500, 0.35, 12500
ex("Conversions de volumes",
   "Convertir : a) 2 500 L en m³ ; b) 0,35 m³ en litres ; c) 12 500 cm³ en litres ; d) 750 dm³ en m³.",
   [f"a) 2 500 L = 2 500 / 1 000 = {f(v1 / 1000, 3)} m³", f"b) 0,35 m³ = 0,35 × 1 000 = {f0(v2 * 1000)} L",
    f"c) 12 500 cm³ = 12 500 / 1 000 = {f(v3 / 1000, 1)} L (1 L = 1 dm³ = 1 000 cm³)",
    f"d) 750 dm³ = {f(0.75, 3)} m³"],
   "a) 2,500 m³ ; b) 350 L ; c) 12,5 L ; d) 0,750 m³", "", {})

w, he, hf, e = 8.00, 3.00, 4.60, 0.20
S = w * he + w * (hf - he) / 2
Sw = 1.00 * 1.20
V = (S - Sw) * e
ex("Volume d'un mur pignon",
   f"On reprend le pignon de l'exercice 1.4 (largeur {ml(w)}, égout {ml(he)}, faîtage {ml(hf)}). Le mur a une épaisseur de "
   f"{ml(e)} et une fenêtre de 1,00 × 1,20 m. Calculer le volume de maçonnerie.",
   [f"Surface brute (ex. 1.4) = {m2(S)}", f"Surface nette = {f(S)} − {f(Sw)} = {m2(S - Sw)}",
    f"V = {f(S - Sw)} × {f(e)} = {m3(V)}"], m3(V), "", {"V": V})

# ===================================================================== 3 TERRASSEMENTS
chapter("Terrassements", "Déblais, remblais, foisonnement, compactage, transport. "
        "Volume en place × coefficient de foisonnement = volume foisonné (à transporter).")

a, b, e, kf, cam = 25.0, 18.0, 0.20, 1.25, 10.0
Vp = a * b * e
Vf = Vp * kf
n = up(Vf / cam)
ex("Décapage de terre végétale",
   f"On décape la terre végétale d'une plateforme de {f0(a)} × {f0(b)} m sur {ml(e)} d'épaisseur. Coefficient de foisonnement "
   f"{f(kf)}. Les camions transportent {f0(cam)} m³ foisonnés. Calculer le volume en place, le volume foisonné et le nombre de rotations.",
   [f"V en place = {f0(a)} × {f0(b)} × {f(e)} = {m3(Vp)}", f"V foisonné = {f(Vp, 3)} × {f(kf)} = {m3(Vf)}",
    f"Rotations = {f(Vf, 3)} / {f0(cam)} = {f(Vf / cam)} → {n} rotations (on arrondit toujours au-dessus)"],
   f"{m3(Vp)} en place ; {m3(Vf)} foisonnés ; {n} rotations", "", {"Vp": Vp, "Vf": Vf, "n": n})

a, b, sl, h = 12.0, 9.0, 0.50, 2.20
V = (a + 2 * sl) * (b + 2 * sl) * h
ex("Fouille en pleine masse",
   f"Un sous-sol de {f(a)} × {f(b)} m (dimensions extérieures) est réalisé en fouille en pleine masse à parois verticales, "
   f"profondeur {ml(h)}. On prévoit une surlargeur de travail de {ml(sl)} de chaque côté. Calculer le volume de déblai en place.",
   [f"Dimensions de fouille : ({f(a)} + 2 × {f(sl)}) × ({f(b)} + 2 × {f(sl)}) = {f(a + 2 * sl)} × {f(b + 2 * sl)} m",
    f"V = {f(a + 2 * sl)} × {f(b + 2 * sl)} × {f(h)} = {m3(V)}"], m3(V), "", {"V": V})
V_pm = V

lt, ht, Lt = 0.60, 0.80, 64.40
V = lt * ht * Lt
ex("Tranchée pour semelles filantes",
   f"Les semelles filantes d'une maison sont posées dans une tranchée de {ml(lt)} de large et {ml(ht)} de profondeur. "
   f"La longueur totale mesurée aux axes est de {ml(Lt)}. Calculer le volume de déblai.",
   [f"V = {f(lt)} × {f(ht)} × {f(Lt)} = {m3(V)}"], m3(V), "", {"V": V})

bp, h, fr, Lt = 0.80, 1.50, 1.0, 30.0
bg = bp + 2 * fr * h
S = (bp + bg) / 2 * h
V = S * Lt
ex("Tranchée talutée",
   f"Une tranchée pour canalisation a une largeur au fond de {ml(bp)}, une profondeur de {ml(h)} et des talus inclinés à 1/1 "
   f"(1 m horizontal pour 1 m vertical). Longueur : {f0(Lt)} m. Calculer la largeur en tête et le volume de déblai.",
   [f"Largeur en tête = {f(bp)} + 2 × {f(h)} × 1 = {ml(bg)}", f"Section = ({f(bp)} + {f(bg)}) / 2 × {f(h)} = {m2(S, 3)}",
    f"V = {f(S, 3)} × {f0(Lt)} = {m3(V)}"], f"gueule {ml(bg)} ; {m3(V)}",
   svg_poly([[(-fr * h, h), (bp + fr * h, h), (bp, 0), (0, 0)]],
            [(bp / 2, h + 0.15, "largeur en tête ?"), (bp / 2, -0.25, f"{f(bp)} m"), (bp + 0.9, h / 2, "talus 1/1", "start")], h_px=120),
   {"V": V})

Vc, kc, kf, cam = 150.0, 0.90, 1.20, 12.0
Vp = Vc / kc
Vf = Vp * kf
n = up(Vf / cam)
ex("Remblai compacté",
   f"On doit réaliser {f0(Vc)} m³ de remblai compacté. Le matériau d'emprunt, une fois compacté, occupe 0,90 fois son volume en place ; "
   f"il foisonne de 20 % au chargement. Les camions portent {f0(cam)} m³ foisonnés. Calculer le volume en place à extraire, "
   "le volume transporté et le nombre de rotations.",
   [f"V en place = {f0(Vc)} / {f(kc)} = {m3(Vp)}", f"V foisonné = {f(Vp, 3)} × {f(kf)} = {m3(Vf)}",
    f"Rotations = {f(Vf, 3)} / {f0(cam)} = {f(Vf / cam)} → {n}"],
   f"{m3(Vp)} en place ; {m3(Vf)} transportés ; {n} rotations", "", {"Vp": Vp, "Vf": Vf, "n": n})

Vd, Vr, kc, kf = 420.0, 260.0, 0.92, 1.25
need = Vr / kc
exc = Vd - need
evac = exc * kf
ex("Équilibre déblai / remblai",
   f"Un chantier produit {f0(Vd)} m³ de déblai (en place). Il faut réaliser {f0(Vr)} m³ de remblai compacté avec ces terres "
   f"(1 m³ en place donne {f(kc)} m³ compacté). Le surplus est évacué ; coefficient de foisonnement {f(kf)}. "
   "Calculer le volume foisonné à évacuer.",
   [f"Volume en place nécessaire au remblai : {f0(Vr)} / {f(kc)} = {m3(need)}",
    f"Excédent en place : {f0(Vd)} − {f(need, 3)} = {m3(exc)}", f"À évacuer (foisonné) : {f(exc, 3)} × {f(kf)} = {m3(evac)}"],
   m3(evac), "", {"evac": evac})

A1, A2, A3, d12, d23 = 4.20, 6.80, 5.10, 25.0, 20.0
V12 = (A1 + A2) / 2 * d12
V23 = (A2 + A3) / 2 * d23
V = V12 + V23
ex("Méthode de la moyenne des aires",
   f"Sur une route, trois profils en travers donnent des aires de déblai : P1 = {m2(A1)}, P2 = {m2(A2)}, P3 = {m2(A3)}. "
   f"Distances : P1–P2 = {f0(d12)} m, P2–P3 = {f0(d23)} m. Calculer le volume de déblai entre P1 et P3.",
   [f"P1–P2 : ({f(A1)} + {f(A2)}) / 2 × {f0(d12)} = {m3(V12)}", f"P2–P3 : ({f(A2)} + {f(A3)}) / 2 × {f0(d23)} = {m3(V23)}",
    f"V = {f(V12, 3)} + {f(V23, 3)} = {m3(V)}"], m3(V), "", {"V": V})

corners = [0.40, 0.60, 0.80, 0.50]
edges = [0.55, 0.70, 0.65, 0.45]
center = 0.62
Asq = 10.0 * 10.0
V = Asq / 4 * (sum(corners) + 2 * sum(edges) + 4 * center)
grid_svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="190" height="178">'
            + "".join(f'<line x1="{25 + 70 * i}" y1="20" x2="{25 + 70 * i}" y2="160" stroke="#1f3b57"/><line x1="25" y1="{20 + 70 * i}" x2="165" y2="{20 + 70 * i}" stroke="#1f3b57"/>' for i in range(3))
            + "".join(f'<text x="{x}" y="{y}" font-size="9" fill="#b4500b" font-family="NS" text-anchor="middle">{t}</text>' for x, y, t in
                      [(25, 14, "0,40"), (165, 14, "0,60"), (165, 172, "0,80"), (25, 172, "0,50"), (95, 14, "0,55"), (178, 93, "0,70"), (95, 172, "0,65"), (12, 93, "0,45"), (108, 86, "0,62")])
            + "</svg>")
ex("Volume par la méthode des carreaux",
   "Une plateforme de 20 × 20 m est découpée en 4 carreaux de 10 × 10 m. Les profondeurs de déblai aux 9 nœuds sont données "
   "sur la figure (m). Calculer le volume avec V = (A/4) × (Σh<sub>1</sub> + 2Σh<sub>2</sub> + 4Σh<sub>4</sub>), où h<sub>1</sub> = nœuds d'angle "
   "(1 carreau), h<sub>2</sub> = nœuds de bord (2 carreaux), h<sub>4</sub> = nœud central (4 carreaux), A = aire d'un carreau.",
   [f"Σh1 = {' + '.join(f(x) for x in corners)} = {f(sum(corners))}",
    f"Σh2 = {' + '.join(f(x) for x in edges)} = {f(sum(edges))} → × 2 = {f(2 * sum(edges))}",
    f"Σh4 = {f(center)} → × 4 = {f(4 * center)}",
    f"V = 100 / 4 × ({f(sum(corners))} + {f(2 * sum(edges))} + {f(4 * center)}) = {m3(V)}"], m3(V), grid_svg, {"V": V})

rend, rate = 45.0, 85.0
hrs = V_pm / rend
cost = hrs * rate
ex("Durée et coût d'une fouille à la pelle",
   f"On reprend le volume de l'exercice 3.2 ({m3(V_pm)}). La pelle hydraulique a un rendement réel de {f0(rend)} m³/h et coûte "
   f"{eur(rate)} de l'heure (avec conducteur). Calculer la durée en heures, en journées de 8 h, et le coût.",
   [f"Durée = {f(V_pm, 3)} / {f0(rend)} = {f(hrs)} h", f"En journées : {f(hrs)} / 8 = {f(hrs / 8)} j → prévoir 1 journée",
    f"Coût = {f(hrs)} × {f(rate)} = {eur(cost)}"], f"{f(hrs)} h ; {eur(cost)}", "", {"h": hrs, "cout": cost})

n_s, a, sl, h, kf = 8, 1.20, 0.30, 1.00, 1.25
side = a + 2 * sl
V1 = side * side * h
V = V1 * n_s
Vf = V * kf
ex("Fouilles de semelles isolées",
   f"On exécute {n_s} fouilles pour des semelles de {f(a)} × {f(a)} m, avec une surlargeur de {ml(sl)} de chaque côté, "
   f"profondeur {ml(h)}. Calculer le volume total en place et le volume foisonné (k = {f(kf)}).",
   [f"Côté de fouille = {f(a)} + 2 × {f(sl)} = {ml(side)}", f"Une fouille : {f(side)} × {f(side)} × {f(h)} = {m3(V1)}",
    f"Total : {n_s} × {f(V1, 3)} = {m3(V)}", f"Foisonné : {f(V, 3)} × {f(kf)} = {m3(Vf)}"],
   f"{m3(V)} en place ; {m3(Vf)} foisonnés", "", {"V": V, "Vf": Vf})

# ===================================================================== 4 FONDATIONS
chapter("Fondations", "Semelles isolées et filantes, béton de propreté, longrines, radiers, gros béton. "
        "Méthode des axes : pour un ouvrage filant, longueur aux axes × section.")

a, h, bp, dep = 1.20, 0.35, 0.05, 0.05
V = a * a * h
Vp = (a + 2 * dep) ** 2 * bp
ex("Semelle isolée et béton de propreté",
   f"Une semelle isolée mesure {f(a)} × {f(a)} × {f(h)} m. Elle repose sur un béton de propreté de {ml(bp)} d'épaisseur qui déborde "
   f"de {ml(dep)} de chaque côté. Calculer les deux volumes.",
   [f"Semelle : {f(a)} × {f(a)} × {f(h)} = {m3(V)}", f"Propreté : ({f(a)} + 2 × {f(dep)})² × {f(bp)} = {f(a + 2 * dep)}² × {f(bp)} = {m3(Vp, 4)}"],
   f"semelle {m3(V)} ; propreté {m3(Vp, 4)}",
   svg_poly([rect(0.05, 0.05, a, h), rect(0, 0, a + 0.1, 0.05), rect(0.05 + a / 2 - 0.125, 0.05 + h, 0.25, 0.35)],
            [(0.65, -0.12, "propreté 0,05"), (a + 0.2, 0.2, f"h = {f(h)}", "start"), (0.65, 0.95, "poteau")], h_px=130), {"V": V, "Vp": Vp})

La, lb, wr, ws, hs = 10.00, 8.00, 0.50, 0.50, 0.30
P = 2 * (La + lb)
Lr = lb - ws
Lt = P + Lr
V = Lt * ws * hs
ex("Semelles filantes par la méthode des axes",
   f"Une maison mesure {ml(La)} × {ml(lb)} aux axes des murs. Un mur de refend intérieur traverse la largeur au milieu. "
   f"Toutes les semelles filantes ont une section de {f(ws)} × {f(hs)} m. Calculer la longueur totale de semelle et le volume de béton.",
   [f"Périmètre aux axes : 2 × ({f(La)} + {f(lb)}) = {ml(P)} (les angles se compensent avec la méthode des axes)",
    f"Refend : longueur entre les faces des semelles périphériques = {f(lb)} − 2 × {f(ws)}/2 = {ml(Lr)}",
    f"Longueur totale = {f(P)} + {f(Lr)} = {ml(Lt)}", f"V = {f(Lt)} × {f(ws)} × {f(hs)} = {m3(V)}"],
   f"{ml(Lt)} ; {m3(V)}",
   svg_poly([rect(0, 0, La, lb), [(La / 2, 0), (La / 2, lb)]], [(La / 2, -0.7, f"{f(La)} m (axes)"), (La + 0.3, lb / 2, f"{f(lb)} m", "start"), (La / 2 + 0.2, lb / 2, "refend", "start")]),
   {"L": Lt, "V": V})

wp, ep = 0.60, 0.05
Lr2 = lb - wp
Lt2 = P + Lr2
Vp = Lt2 * wp * ep
ex("Béton de propreté sous semelles filantes",
   f"Pour la maison de l'exercice 4.2, le béton de propreté a une largeur de {ml(wp)} et une épaisseur de {ml(ep)}. Calculer son volume.",
   [f"Refend : {f(lb)} − {f(wp)} = {ml(Lr2)}", f"Longueur totale : {f(P)} + {f(Lr2)} = {ml(Lt2)}",
    f"V = {f(Lt2)} × {f(wp)} × {f(ep)} = {m3(Vp)}"], m3(Vp), "", {"V": Vp})

La_, npot, cp, b, h = 46.0, 10, 0.20, 0.20, 0.40
Ln = La_ - npot * cp
V = Ln * b * h
C = Ln * h * 2
ex("Longrines",
   f"Un réseau de longrines de section {f(b)} × {f(h)} m a une longueur totale aux axes de {ml(La_)}. Les longrines sont coulées entre "
   f"{npot} poteaux de {f(cp)} × {f(cp)} m déjà en place. Calculer le volume de béton et la surface de coffrage (2 joues, fond sur béton de propreté).",
   [f"Longueur nette = {f(La_)} − {npot} × {f(cp)} = {ml(Ln)}", f"V = {f(Ln)} × {f(b)} × {f(h)} = {m3(V)}",
    f"Coffrage = {f(Ln)} × {f(h)} × 2 = {m2(C)}"], f"{m3(V)} ; {m2(C)}", "", {"V": V, "C": C})

V1 = 6 * 1.00 * 1.00 * 0.30
V2 = 6 * 1.40 * 1.40 * 0.35
V = V1 + V2
ex("Tableau de semelles",
   "Un bâtiment comporte 6 semelles S1 de 1,00 × 1,00 × 0,30 m et 6 semelles S2 de 1,40 × 1,40 × 0,35 m. Dresser le métré du béton.",
   [f"S1 : 6 × 1,00 × 1,00 × 0,30 = {m3(V1)}", f"S2 : 6 × 1,40 × 1,40 × 0,35 = {m3(V2)}", f"Total = {m3(V)}"], m3(V), "", {"V": V})

C1 = 4 * 1.40 * 0.35
C = 6 * C1
ex("Coffrage de semelles",
   "On coffre les 4 faces latérales des 6 semelles S2 de l'exercice 4.5 (1,40 × 1,40 × 0,35 m). Calculer la surface de coffrage.",
   [f"Une semelle : 4 × 1,40 × 0,35 = {m2(C1)}", f"Total : 6 × {f(C1)} = {m2(C)}"], m2(C), "", {"C": C})

a, b, e, dos = 12.40, 9.20, 0.30, 350
V = a * b * e
cim = V * dos
sacs = up(cim / 50)
ex("Radier général",
   f"Un radier mesure {f(a)} × {f(b)} m, épaisseur {ml(e)}. Le béton est dosé à {dos} kg de ciment par m³. "
   "Calculer le volume de béton et le nombre de sacs de 50 kg.",
   [f"V = {f(a)} × {f(b)} × {f(e)} = {m3(V)}", f"Ciment = {f(V, 3)} × {dos} = {f(cim, 1)} kg", f"Sacs = {f(cim, 1)} / 50 = {f(cim / 50)} → {sacs} sacs"],
   f"{m3(V)} ; {sacs} sacs", "", {"V": V, "sacs": sacs})

D, h, n, dos = 1.00, 2.50, 4, 250
V1 = math.pi * D ** 2 / 4 * h
V = n * V1
cim = V * dos
sacs = up(cim / 50)
ex("Puits en gros béton",
   f"Quatre puits de fondation cylindriques (Ø {ml(D)}, profondeur {ml(h)}) sont remplis de gros béton dosé à {dos} kg/m³. "
   "Calculer le volume de béton et le nombre de sacs de ciment de 50 kg.",
   [f"Un puits : π × {f(D)}² / 4 × {f(h)} = {m3(V1)}", f"Total : {n} × {f(V1, 3)} = {m3(V)}",
    f"Ciment : {f(V, 3)} × {dos} = {f(cim, 1)} kg → {f(cim / 50)} sacs → {sacs} sacs"], f"{m3(V)} ; {sacs} sacs", "", {"V": V, "sacs": sacs})

V1 = 1.60 * 1.60 * 0.25
V2 = 1.00 * 1.00 * 0.25
ex("Semelle à redans",
   "Une semelle à redans est formée de deux blocs superposés : 1,60 × 1,60 × 0,25 m en bas et 1,00 × 1,00 × 0,25 m au-dessus. Calculer le volume.",
   [f"Bloc inférieur : 1,60 × 1,60 × 0,25 = {m3(V1)}", f"Bloc supérieur : 1,00 × 1,00 × 0,25 = {m3(V2)}", f"V = {m3(V1 + V2)}"],
   m3(V1 + V2), svg_poly([rect(0, 0, 1.6, 0.25), rect(0.3, 0.25, 1.0, 0.25)], [(0.8, -0.08, "1,60 m"), (0.8, 0.55, "1,00 m")], h_px=110), {"V": V1 + V2})

Vf = 1.60 * 1.60 * 1.10
Vs = 1.20 * 1.20 * 0.30
Vprop = 1.60 * 1.60 * 0.05
Va = 0.25 * 0.25 * (1.10 - 0.05 - 0.30)
Vr = Vf - Vs - Vprop - Va
ex("Remblai autour d'une semelle",
   "Une fouille de 1,60 × 1,60 m, profonde de 1,10 m, reçoit : un béton de propreté de 0,05 m sur tout le fond, une semelle de "
   "1,20 × 1,20 × 0,30 m et une amorce de poteau de 0,25 × 0,25 m qui monte jusqu'au terrain naturel. Calculer le volume de remblai à remettre.",
   [f"Fouille : 1,60 × 1,60 × 1,10 = {m3(Vf)}", f"Propreté : 1,60 × 1,60 × 0,05 = {m3(Vprop)}", f"Semelle : 1,20 × 1,20 × 0,30 = {m3(Vs)}",
    f"Amorce : 0,25 × 0,25 × (1,10 − 0,05 − 0,30) = 0,25 × 0,25 × 0,75 = {m3(Va, 4)}",
    f"Remblai = {f(Vf, 3)} − {f(Vprop, 3)} − {f(Vs, 3)} − {f(Va, 4)} = {m3(Vr)}"], m3(Vr), "", {"V": Vr})

# ===================================================================== 5 BETON ARME
chapter("Béton armé", "Poteaux, poutres, dalles, aciers, cadres, dosages, escaliers, planchers. "
        "Masse linéique d'une barre : π × d² / 4 × 7 850 kg/m³ (d en m).")

n, c, h = 14, 0.25, 2.65
V = n * c * c * h
C = n * 4 * c * h
ex("Poteaux d'un niveau",
   f"Un niveau comporte {n} poteaux de {f(c)} × {f(c)} m, de hauteur coulée {ml(h)}. Calculer le volume de béton et la surface de coffrage (4 faces).",
   [f"V = {n} × {f(c)} × {f(c)} × {f(h)} = {m3(V)}", f"Coffrage = {n} × 4 × {f(c)} × {f(h)} = {m2(C)}"], f"{m3(V)} ; {m2(C)}", "", {"V": V, "C": C})

spans = [3.80, 4.20, 3.60]
b, hr = 0.20, 0.25
Ls = sum(spans)
V = b * hr * Ls
C = b * Ls + 2 * hr * Ls
ex("Poutre continue sous dalle",
   f"Une poutre de {f(b)} m de large et 0,40 m de hauteur totale porte une dalle de 0,15 m coulée en même temps. Les travées entre nus "
   f"des poteaux mesurent {', '.join(f(x) for x in spans)} m. Calculer le volume de la retombée (partie sous la dalle) et son coffrage (fond + 2 joues).",
   [f"Retombée = 0,40 − 0,15 = {ml(hr)}", f"Longueur entre nus = {' + '.join(f(x) for x in spans)} = {ml(Ls)}",
    f"V = {f(b)} × {f(hr)} × {f(Ls)} = {m3(V)}", f"Coffrage = fond {f(b)} × {f(Ls)} + joues 2 × {f(hr)} × {f(Ls)} = {m2(C)}"],
   f"{m3(V)} ; {m2(C)}",
   svg_poly([rect(0, 0, 11.6 + 0.75, 0.15), rect(0.25, -0.25, 3.8, 0.25), rect(0.25 + 3.8 + 0.25, -0.25, 4.2, 0.25), rect(0.25 + 3.8 + 0.25 + 4.2 + 0.25, -0.25, 3.6, 0.25)],
            [(2.15, -0.5, "3,80"), (6.4, -0.5, "4,20"), (10.5, -0.5, "3,60")], h_px=90), {"V": V, "C": C})

a, b, e, ratio = 8.40, 6.20, 0.16, 85
V = a * b * e
acier = V * ratio
V_dalle = V
ex("Dalle pleine et ratio d'acier",
   f"Une dalle pleine mesure {f(a)} × {f(b)} m, épaisseur {ml(e)}. Le bureau d'études estime le ratio d'acier à {ratio} kg/m³. "
   "Calculer le volume de béton et la masse d'acier estimée.",
   [f"V = {f(a)} × {f(b)} × {f(e)} = {m3(V)}", f"Acier ≈ {f(V, 3)} × {ratio} = {f(acier, 1)} kg"], f"{m3(V)} ; {f(acier, 1)} kg", "", {"V": V, "acier": acier})

bars = [(12, 8, 6.00), (10, 12, 4.50), (8, 40, 1.10)]
rows, tot = [], 0
for d, nb, lg in bars:
    km = kg_per_m(d)
    m = km * nb * lg
    tot += m
    rows.append(f"HA{d} : {f(km, 3)} kg/m × {nb} × {f(lg)} m = {f(m, 2)} kg")
ex("Nomenclature d'aciers",
   "Calculer la masse d'acier de la nomenclature suivante : 8 HA12 de 6,00 m ; 12 HA10 de 4,50 m ; 40 cadres HA8 de 1,10 m. "
   "(Masse linéique = π × d² / 4 × 7 850.)",
   rows + [f"Total = {f(tot, 2)} kg"], f"{f(tot, 2)} kg", "", {"kg": tot})

Lp, s, ext = 4.20, 0.15, 0.05
n = math.floor((Lp - 2 * ext) / s + 1e-9) + 1
lc = 2 * (0.15 + 0.35) + 2 * 0.10
m = n * lc * kg_per_m(6)
ex("Cadres d'une poutre",
   f"Une poutre de {ml(Lp)} et de section 0,20 × 0,40 m reçoit des cadres HA6 espacés de {ml(s)}, le premier et le dernier à {ml(ext)} "
   "des extrémités. Enrobage 2,5 cm. Chaque cadre a deux crochets de 0,10 m. Calculer le nombre de cadres, la longueur d'un cadre et la masse d'acier.",
   [f"Nombre d'espaces = ({f(Lp)} − 2 × {f(ext)}) / {f(s)} = {f((Lp - 2 * ext) / s)} → {n - 1} espaces entiers", f"Nombre de cadres = {n - 1} + 1 = {n}",
    "Dimensions du cadre : (0,20 − 2 × 0,025) × (0,40 − 2 × 0,025) = 0,15 × 0,35 m",
    f"Longueur d'un cadre = 2 × (0,15 + 0,35) + 2 × 0,10 = {ml(lc)}",
    f"Masse = {n} × {f(lc)} × {f(kg_per_m(6), 3)} = {f(m, 2)} kg"], f"{n} cadres ; {ml(lc)} ; {f(m, 2)} kg", "", {"n": n, "kg": m})

Vb = 0.30 * 0.30 * 3.00
m_long = 4 * 3.60 * kg_per_m(14)
nc = 21
m_cad = nc * 1.12 * kg_per_m(6)
ratio = (m_long + m_cad) / Vb
ex("Ratio d'acier d'un poteau",
   "Un poteau de 0,30 × 0,30 m, hauteur 3,00 m, est armé de 4 HA14 de 3,60 m (attentes comprises) et de 21 cadres HA6 de 1,12 m. "
   "Calculer le ratio d'acier en kg/m³.",
   [f"Béton : 0,30 × 0,30 × 3,00 = {m3(Vb)}", f"HA14 : 4 × 3,60 × {f(kg_per_m(14), 3)} = {f(m_long, 2)} kg",
    f"HA6 : 21 × 1,12 × {f(kg_per_m(6), 3)} = {f(m_cad, 2)} kg", f"Ratio = ({f(m_long, 2)} + {f(m_cad, 2)}) / {f(Vb, 3)} = {f(ratio, 1)} kg/m³"],
   f"{f(ratio, 1)} kg/m³", "", {"ratio": ratio})

V = V_dalle
cim = V * 350
sacs = up(cim / 50)
sable = V * 0.400
grav = V * 0.800
eau = V * 175
ex("Matériaux pour béton dosé à 350",
   f"Pour la dalle de l'exercice 5.3 ({m3(V)}), le béton est dosé par m³ à : 350 kg de ciment, 400 L de sable, 800 L de gravier et 175 L d'eau. "
   "Calculer les quantités de matériaux (ciment en sacs de 50 kg).",
   [f"Ciment : {f(V, 3)} × 350 = {f(cim, 1)} kg → {f(cim / 50)} → {sacs} sacs", f"Sable : {f(V, 3)} × 0,400 = {m3(sable)}",
    f"Gravier : {f(V, 3)} × 0,800 = {m3(grav)}", f"Eau : {f(V, 3)} × 175 = {f0(eau)} L"],
   f"{sacs} sacs ; sable {m3(sable)} ; gravier {m3(grav)} ; eau {f0(eau)} L", "", {"sacs": sacs})

nm, hm, gm, lg, ep = 16, 0.17, 0.28, 1.10, 0.12
H, G = nm * hm, nm * gm
R = math.sqrt(H ** 2 + G ** 2)
Vp = R * ep * lg
Vm = nm * gm * hm / 2 * lg
V = Vp + Vm
ex("Escalier droit",
   f"Un escalier droit compte {nm} marches de hauteur {ml(hm)} et de giron {ml(gm)}, largeur {ml(lg)}. La paillasse a une épaisseur de {ml(ep)} "
   "(mesurée perpendiculairement). Calculer le volume de béton (paillasse + marches triangulaires).",
   [f"Hauteur à monter = {nm} × {f(hm)} = {ml(H)} ; longueur horizontale = {nm} × {f(gm)} = {ml(G)}",
    f"Longueur en rampant = √({f(H)}² + {f(G)}²) = {ml(R, 3)}", f"Paillasse = {f(R, 3)} × {f(ep)} × {f(lg)} = {m3(Vp)}",
    f"Marches = {nm} × ({f(gm)} × {f(hm)} / 2) × {f(lg)} = {m3(Vm)}", f"V = {m3(V)}"], m3(V),
   svg_poly([[(0, 0)] + [p for i in range(4) for p in ((i * 0.28, (i + 1) * 0.17), ((i + 1) * 0.28, (i + 1) * 0.17))] + [(1.12 + 0.1, 0.68 - 0.06), (0.1, -0.06)]],
            [(0.56, -0.15, "giron 0,28"), (-0.05, 0.1, "0,17", "end")], h_px=120), {"V": V})

La, lp, ent, appui = 7.20, 5.00, 0.60, 0.10
npt = round(La / ent)
lpt = lp + 2 * appui
nh = npt * round(lp / 0.20)
S = La * lp
Vb = S * 0.075
ex("Plancher à poutrelles et hourdis 16+4",
   f"Un plancher de {f(La)} × {f(lp)} m (portée des poutrelles {ml(lp)}) est réalisé en poutrelles et hourdis de 0,20 m de long, entraxe {ml(ent)}. "
   f"On compte une poutrelle par entraxe, avec {ml(appui)} d'appui à chaque extrémité, et 0,075 m³ de béton par m² de plancher. "
   "Calculer le nombre de poutrelles, leur longueur, le nombre d'hourdis et le volume de béton.",
   [f"Poutrelles : {f(La)} / {f(ent)} = {npt} poutrelles", f"Longueur : {f(lp)} + 2 × {f(appui)} = {ml(lpt)}",
    f"Hourdis par rangée : {f(lp)} / 0,20 = {round(lp / 0.20)} ; total : {npt} × {round(lp / 0.20)} = {nh}",
    f"Béton : {f(S)} m² × 0,075 = {m3(Vb)}"], f"{npt} poutrelles de {ml(lpt)} ; {nh} hourdis ; {m3(Vb)}", "", {"np": npt, "nh": nh, "V": Vb})

e, g, rev = 0.16, 25.0, 1.20
G = e * g + rev
S = 8.40 * 6.20
Q = G * S
ex("Charge permanente d'une dalle",
   f"La dalle de l'exercice 5.3 (8,40 × 6,20 m, épaisseur {ml(e)}) reçoit un revêtement de {f(rev)} kN/m². Poids volumique du béton armé : "
   f"{f0(g)} kN/m³. Calculer la charge permanente G en kN/m² et la charge totale sur la dalle.",
   [f"Poids propre = {f(e)} × {f0(g)} = {f(e * g)} kN/m²", f"G = {f(e * g)} + {f(rev)} = {f(G)} kN/m²",
    f"Charge totale = {f(G)} × {f(S)} m² = {f(Q, 1)} kN"], f"G = {f(G)} kN/m² ; {f(Q, 1)} kN", "", {"G": G, "Q": Q})

# ===================================================================== 6 MACONNERIE
chapter("Maçonnerie", "Parpaings, briques, mortier, chaînages, rendements. "
        "Parpaing 50 × 20 cm (joint compris) : 10 blocs au m². On ajoute en général 5 % de casse.")

L, h = 12.00, 2.80
S = L * h
n = S * 10
n5 = up(n * 1.05)
ex("Mur simple en parpaings",
   f"Un mur de {ml(L)} de long et {ml(h)} de haut est monté en parpaings de 50 × 20 cm. Calculer le nombre de parpaings, casse de 5 % comprise.",
   [f"S = {f(L)} × {f(h)} = {m2(S)}", f"Parpaings = {f(S)} × 10 = {f0(n)}", f"Avec 5 % : {f0(n)} × 1,05 = {f(n * 1.05)} → {n5}"], f"{n5} parpaings", "", {"n": n5})

L, h = 15.40, 3.00
Sb = L * h
So = 1.00 * 2.20 + 3 * 1.20 * 1.00
S = Sb - So
n = S * 10
n5 = up(n * 1.05)
S_mur62 = S
N_62 = n5
ex("Mur avec ouvertures",
   f"Un mur de {ml(L)} × {ml(h)} comporte une porte de 1,00 × 2,20 m et trois fenêtres de 1,20 × 1,00 m. Calculer la surface nette et le nombre de parpaings (5 % de casse).",
   [f"Surface brute = {f(L)} × {f(h)} = {m2(Sb)}", f"Ouvertures = 1,00 × 2,20 + 3 × 1,20 × 1,00 = {m2(So)}",
    f"Surface nette = {m2(S)}", f"Parpaings = {f(S)} × 10 × 1,05 = {f(n * 1.05)} → {n5}"], f"{m2(S)} ; {n5} parpaings", "", {"S": S, "n": n5})

Vm = S_mur62 * 0.012
cim = Vm * 300
sacs = up(cim / 50)
SACS_63 = sacs
ex("Mortier de pose",
   f"Pour le mur de l'exercice 6.2 ({m2(S_mur62)}), on compte 0,012 m³ de mortier par m² de maçonnerie. Le mortier est dosé à 300 kg de ciment "
   "et 1 m³ de sable par m³. Calculer le volume de mortier, le ciment (sacs de 50 kg) et le sable.",
   [f"Mortier = {f(S_mur62)} × 0,012 = {m3(Vm, 4)}", f"Ciment = {f(Vm, 4)} × 300 = {f(cim, 1)} kg → {f(cim / 50)} → {sacs} sacs",
    f"Sable = {m3(Vm, 3)}"], f"{m3(Vm, 3)} ; {sacs} sacs ; {m3(Vm, 3)} de sable", "", {"Vm": Vm, "sacs": sacs})

P, h, So = 36.0, 2.80, 9.60
S = P * h - So
n = up(S * 10 * 1.05)
S_maison = S
ex("Murs d'une maison",
   f"Les murs extérieurs d'une maison mesurent {f0(P)} m de long aux axes, hauteur {ml(h)}. Les ouvertures totalisent {m2(So)}. "
   "Calculer la surface de maçonnerie et le nombre de parpaings (5 % de casse).",
   [f"S = {f0(P)} × {f(h)} − {f(So)} = {f(P * h)} − {f(So)} = {m2(S)}", f"Parpaings = {f(S)} × 10 × 1,05 = {f(S * 10.5)} → {n}"],
   f"{m2(S)} ; {n} parpaings", "", {"S": S, "n": n})

L, H, hc = 20.0, 3.00, 0.20
Sm = L * (H - hc)
n = Sm * 10
Vc = L * 0.20 * hc
ex("Déduction du chaînage",
   f"Un mur de {f0(L)} m de long a une hauteur totale de {ml(H)}, dont un chaînage haut en béton armé de 0,20 × {f(hc)} m. "
   "Calculer le nombre de parpaings (sans casse) et le volume de béton du chaînage.",
   [f"Hauteur maçonnée = {f(H)} − {f(hc)} = {ml(H - hc)}", f"Parpaings = {f0(L)} × {f(H - hc)} × 10 = {f0(n)}",
    f"Chaînage = {f0(L)} × 0,20 × {f(hc)} = {m3(Vc)}"], f"{f0(n)} parpaings ; {m3(Vc)}", "", {"n": n, "Vc": Vc})

lb, hb, j = 0.22, 0.055, 0.01
per = 1 / ((lb + j) * (hb + j))
S = 8.00 * 2.50
n = S * per
n5 = up(n * 1.05)
ex("Mur en briques pleines",
   f"Un mur de 8,00 × 2,50 m est monté en briques pleines de 22 × 10,5 × 5,5 cm posées en panneresse (face vue 22 × 5,5 cm), joints de 1 cm. "
   "Calculer le nombre de briques par m² puis pour le mur (5 % de casse).",
   [f"Module : ({f(lb)} + {f(j)}) × ({f(hb, 3)} + {f(j)}) = {f(lb + j)} × {f(hb + j, 3)} = {f((lb + j) * (hb + j), 5)} m²",
    f"Briques par m² = 1 / {f((lb + j) * (hb + j), 5)} = {f(per)}", f"Mur : {f(S)} × {f(per)} = {f(n)}",
    f"Avec casse : {f(n)} × 1,05 = {f(n * 1.05)} → {n5}"], f"{f(per)} briques/m² ; {n5} briques", "", {"per": per, "n": n5})

w, he, hf = 6.00, 2.70, 4.20
S = w * he + w * (hf - he) / 2
n5 = up(S * 10 * 1.05)
ex("Pignon en parpaings",
   f"Un pignon a une largeur de {ml(w)}, une hauteur à l'égout de {ml(he)} et au faîtage de {ml(hf)}. Calculer la surface et le nombre de parpaings (5 %).",
   [f"S = {f(w)} × {f(he)} + {f(w)} × ({f(hf)} − {f(he)}) / 2 = {f(w * he)} + {f(w * (hf - he) / 2)} = {m2(S)}",
    f"Parpaings = {f(S)} × 10 × 1,05 = {f(S * 10.5)} → {n5}"], f"{m2(S)} ; {n5} parpaings", "", {"S": S, "n": n5})

n_p, pu_p, sacs_, pu_s, mo = N_62, 0.85, SACS_63, 9.50, 6.50
S = S_mur62
cost = n_p * pu_p + sacs_ * pu_s + S * mo
ex("Coût d'un mur",
   f"Pour le mur de l'exercice 6.2 ({m2(S)}, {n_p} parpaings, {sacs_} sacs de ciment), calculer le coût : parpaing {eur(pu_p)}, sac de ciment "
   f"{eur(pu_s)}, main-d'œuvre {eur(mo)} par m² (sable fourni par le client).",
   [f"Parpaings : {n_p} × {f(pu_p)} = {eur(n_p * pu_p)}", f"Ciment : {sacs_} × {f(pu_s)} = {eur(sacs_ * pu_s)}",
    f"Main-d'œuvre : {f(S)} × {f(mo)} = {eur(S * mo)}", f"Total = {eur(cost)}"], eur(cost), "", {"cout": cost})

rend = 12.0
jours = S_maison / rend
ex("Durée de maçonnerie",
   f"Une équipe (1 maçon + 1 manœuvre) monte {f0(rend)} m² de parpaings par jour. Combien de jours faut-il pour la maison de l'exercice 6.4 ({m2(S_maison)}) ?",
   [f"Durée = {f(S_maison)} / {f0(rend)} = {f(jours)} jours → prévoir {up(jours)} jours"], f"{up(jours)} jours", "", {"j": jours})

Lc, hv, he_, port = 120.0, 2.00, 0.60, 4.00
S = Lc * (hv + he_) - port * hv
n5 = up(S * 10 * 1.05)
ex("Mur de clôture",
   f"Un mur de clôture de {f0(Lc)} m de long a {ml(hv)} de hauteur hors sol et 3 rangs enterrés ({ml(he_)}). Un portail de {ml(port)} de large interrompt "
   "la partie hors sol (les rangs enterrés sont continus). Parpaings de 50 × 20 cm. Calculer la surface et le nombre de parpaings (5 %).",
   [f"Surface continue = {f0(Lc)} × ({f(hv)} + {f(he_)}) = {m2(Lc * (hv + he_))}", f"Portail = {f(port)} × {f(hv)} = {m2(port * hv)}",
    f"S = {m2(S)}", f"Parpaings = {f(S)} × 10 × 1,05 = {f(S * 10.5)} → {n5}"], f"{m2(S)} ; {n5} parpaings", "", {"S": S, "n": n5})
S_cloture_hs = Lc * hv - port * hv

# ===================================================================== 7 ENDUITS
chapter("Enduits", "Surfaces à enduire, tableaux, volumes et dosages de mortier, plâtre, monocouche. "
        "On ajoute en général 10 % de pertes sur le mortier.")

a, b, h = 4.00, 3.50, 2.70
Sm = 2 * (a + b) * h - 0.90 * 2.10 - 1.20 * 1.20
Sp = a * b
S71 = Sm + Sp
ex("Enduit intérieur d'une chambre",
   f"Une chambre de {f(a)} × {f(b)} m, hauteur {ml(h)}, comporte une porte de 0,90 × 2,10 m et une fenêtre de 1,20 × 1,20 m. "
   "Calculer la surface d'enduit des murs et du plafond.",
   [f"Murs bruts = 2 × ({f(a)} + {f(b)}) × {f(h)} = {m2(2 * (a + b) * h)}", f"Ouvertures = 1,89 + 1,44 = {m2(1.89 + 1.44)}",
    f"Murs nets = {m2(Sm)}", f"Plafond = {f(a)} × {f(b)} = {m2(Sp)}", f"Total = {m2(S71)}"], m2(S71), "", {"S": S71})

tw = (2 * 1.20 + 1.20) * 0.20
td = (2 * 2.10 + 0.90) * 0.20
S72 = S71 + tw + td
ex("Tableaux et voussures",
   "Dans la chambre de l'exercice 7.1, le mur a 0,20 m d'épaisseur. On enduit les tableaux et le linteau (voussure) de la fenêtre et de la porte "
   "(l'appui de fenêtre n'est pas enduit). Calculer la surface totale à enduire.",
   [f"Fenêtre : (2 × 1,20 + 1,20) × 0,20 = {m2(tw)}", f"Porte : (2 × 2,10 + 0,90) × 0,20 = {m2(td)}",
    f"Total = {f(S71)} + {f(tw)} + {f(td)} = {m2(S72)}"], m2(S72), "", {"S": S72})

ep = 0.015
Vm = S72 * ep
Vm10 = Vm * 1.10
ex("Volume de mortier d'enduit",
   f"L'enduit de l'exercice 7.2 a une épaisseur moyenne de 1,5 cm. Calculer le volume de mortier, pertes de 10 % comprises.",
   [f"V = {f(S72)} × 0,015 = {m3(Vm)}", f"Avec pertes : {f(Vm, 3)} × 1,10 = {m3(Vm10)}"], m3(Vm10), "", {"V": Vm10})

cim = Vm10 * 400
sacs = up(cim / 50)
ex("Ciment et sable pour l'enduit",
   "Le mortier de l'exercice 7.3 est dosé à 400 kg de ciment et 1 m³ de sable par m³. Calculer le ciment (sacs de 50 kg) et le sable.",
   [f"Ciment = {f(Vm10, 3)} × 400 = {f(cim, 1)} kg → {f(cim / 50)} → {sacs} sacs", f"Sable = {m3(Vm10)}"], f"{sacs} sacs ; {m3(Vm10)} de sable", "", {"sacs": sacs})

Sf = 9.40 * 6.00 - 6 * 1.20 * 1.40
kgm2 = 0.005 * 500 + 0.015 * 400 + 0.005 * 350
cim = Sf * kgm2
sacs = up(cim / 50)
S_facade = Sf
SACS_75 = sacs
ex("Enduit de façade en trois couches",
   "Une façade de 9,40 × 6,00 m comporte 6 ouvertures de 1,20 × 1,40 m. L'enduit comprend : gobetis 0,5 cm dosé à 500 kg/m³, corps d'enduit 1,5 cm dosé à 400 kg/m³, "
   "finition 0,5 cm dosée à 350 kg/m³. Calculer la surface et le ciment nécessaire (sans pertes).",
   [f"S = 9,40 × 6,00 − 6 × 1,20 × 1,40 = {f(56.4)} − {f(10.08)} = {m2(Sf)}",
    f"Ciment par m² = 0,005 × 500 + 0,015 × 400 + 0,005 × 350 = {f(kgm2)} kg/m²",
    f"Ciment total = {f(Sf)} × {f(kgm2)} = {f(cim, 1)} kg → {f(cim / 50)} → {sacs} sacs"], f"{m2(Sf)} ; {sacs} sacs", "", {"S": Sf, "sacs": sacs})

mo, ps, pc, vs, psab = 7.80, SACS_75, 9.50, 0.65, 38.0
cost = Sf * mo + ps * pc + vs * psab
ex("Prix de l'enduit de façade",
   f"Pour la façade de l'exercice 7.5, calculer le coût : main-d'œuvre {eur(mo)}/m², {ps} sacs de ciment à {eur(pc)}, {f(vs)} m³ de sable à {eur(psab)}/m³.",
   [f"Main-d'œuvre : {f(Sf)} × {f(mo)} = {eur(Sf * mo)}", f"Ciment : {ps} × {f(pc)} = {eur(ps * pc)}", f"Sable : {f(vs)} × {f(psab)} = {eur(vs * psab)}",
    f"Total = {eur(cost)} ; soit {eur(cost / Sf)} par m²"], f"{eur(cost)} ({eur(cost / Sf)}/m²)", "", {"cout": cost})

S = 8.40 * 6.20
kg = S * 10
sac = up(kg / 25)
ex("Enduit plâtre sous plafond",
   "On enduit au plâtre le dessous de la dalle de 8,40 × 6,20 m (exercice 5.3), épaisseur 1 cm. Consommation : 10 kg de plâtre par m² et par cm. "
   "Calculer la quantité de plâtre et le nombre de sacs de 25 kg.",
   [f"S = 8,40 × 6,20 = {m2(S)}", f"Plâtre = {f(S)} × 10 × 1 = {f(kg, 1)} kg", f"Sacs = {f(kg, 1)} / 25 = {f(kg / 25)} → {sac}"], f"{f(kg, 1)} kg ; {sac} sacs", "", {"sacs": sac})

rend = 18.0
tot = S72 + S_facade
j = tot / rend
ex("Planning d'enduit",
   f"Une équipe réalise {f0(rend)} m² d'enduit par jour. Combien de jours pour la chambre (exercice 7.2) et la façade (exercice 7.5) ?",
   [f"Surface totale = {f(S72)} + {f(S_facade)} = {m2(tot)}", f"Durée = {f(tot)} / {f0(rend)} = {f(j)} jours → {up(j)} jours"], f"{up(j)} jours", "", {"j": j})

S = 2 * S_cloture_hs
ex("Enduit d'un mur de clôture",
   f"On enduit les deux faces de la partie hors sol du mur de clôture de l'exercice 6.10 ({f0(120)} m × 2,00 m, portail de 4,00 m). Calculer la surface.",
   [f"Une face = 120 × 2,00 − 4,00 × 2,00 = {m2(S_cloture_hs)}", f"Deux faces = {m2(S)}"], m2(S), "", {"S": S})
S_cloture_2f = S

kgcm = 15.0
kg = S_facade * 1.5 * kgcm
sac = up(kg / 25)
cost_m = sac * 12.0
ex("Enduit monocouche prêt à l'emploi",
   f"On remplace l'enduit de la façade (exercice 7.5, {m2(S_facade)}) par un monocouche de 1,5 cm. Consommation : {f0(kgcm)} kg/m² par cm d'épaisseur ; "
   "sacs de 25 kg à 12,00 €. Calculer le nombre de sacs et le coût du produit.",
   [f"Produit = {f(S_facade)} × 1,5 × {f0(kgcm)} = {f(kg, 1)} kg", f"Sacs = {f(kg, 1)} / 25 = {f(kg / 25)} → {sac}",
    f"Coût = {sac} × 12,00 = {eur(cost_m)}"], f"{sac} sacs ; {eur(cost_m)}", "", {"sacs": sac})

# ===================================================================== 8 CARRELAGE
chapter("Carrelage", "Surfaces, pertes de coupe, cartons, plinthes, faïence, colle et joints. "
        "On commande toujours un nombre entier de cartons et de sacs.")

S = 25.02
Sp = S * 1.08
ct = up(Sp / 1.44)
CT_81 = ct
ex("Carrelage du séjour",
   f"Le séjour de l'exercice 1.2 ({m2(S)}) reçoit un carrelage de 60 × 60 cm. Pertes : 8 %. Cartons de 1,44 m². Combien de cartons commander ?",
   [f"Surface à commander = {f(S)} × 1,08 = {m2(Sp)}", f"Cartons = {f(Sp)} / 1,44 = {f(Sp / 1.44)} → {ct}"], f"{ct} cartons", "", {"ct": ct})

S = 4.20 * 3.60
n = S / 0.16
n10 = up(n * 1.10)
ex("Nombre de carreaux",
   "La chambre de l'exercice 1.1 (4,20 × 3,60 m) est carrelée en 40 × 40 cm. Pertes : 10 %. Calculer le nombre de carreaux.",
   [f"S = {m2(S)} ; un carreau = 0,40 × 0,40 = 0,16 m²", f"Carreaux = {f(S)} / 0,16 = {f(n)}", f"Avec 10 % : {f(n)} × 1,10 = {f(n * 1.10)} → {n10}"],
   f"{n10} carreaux", "", {"n": n10})

P = 2 * (4.20 + 3.60) - 0.90
P5 = P * 1.05
npl = up(P5 / 0.60)
ex("Plinthes",
   "La chambre de 4,20 × 3,60 m a une porte de 0,90 m. On pose des plinthes de 0,60 m de long ; pertes 5 %. Calculer la longueur et le nombre de plinthes.",
   [f"Longueur = 2 × (4,20 + 3,60) − 0,90 = {ml(P)}", f"Avec 5 % : {f(P)} × 1,05 = {ml(P5, 3)}", f"Plinthes = {f(P5, 3)} / 0,60 = {f(P5 / 0.60)} → {npl}"],
   f"{ml(P)} ; {npl} plinthes", "", {"n": npl})

a, b, h = 2.40, 1.80, 2.10
Sb = 2 * (a + b) * h
S = Sb - 0.80 * 2.10 - 0.60 * 0.60
S10 = S * 1.10
ct = up(S10 / 1.50)
S_faience = S
ex("Faïence de salle de bains",
   f"Une salle de bains de {f(a)} × {f(b)} m est faïencée sur {ml(h)} de hauteur. Elle comporte une porte de 0,80 × 2,10 m et une fenêtre de 0,60 × 0,60 m "
   "située dans la zone faïencée. Pertes 10 %, cartons de 1,50 m². Calculer la surface et le nombre de cartons.",
   [f"Murs = 2 × ({f(a)} + {f(b)}) × {f(h)} = {m2(Sb)}", f"Déductions = 0,80 × 2,10 + 0,60 × 0,60 = {m2(1.68 + 0.36)}", f"S = {m2(S)}",
    f"Avec pertes = {m2(S10, 3)} → cartons = {f(S10 / 1.5)} → {ct}"], f"{m2(S)} ; {ct} cartons", "", {"S": S, "ct": ct})

kg = S_faience * 5
sacs = up(kg / 25)
ex("Colle à carrelage",
   f"Pour la faïence de l'exercice 8.4 ({m2(S_faience)}), on applique la colle en double encollage : 5 kg/m². Sacs de 25 kg. Combien de sacs ?",
   [f"Colle = {f(S_faience)} × 5 = {f(kg, 1)} kg", f"Sacs = {f(kg, 1)} / 25 = {f(kg / 25)} → {sacs}"], f"{sacs} sacs", "", {"sacs": sacs})

Lc, lc, e, j = 300, 300, 8, 3
C = (Lc + lc) / (Lc * lc) * e * j * 1.6
S = 4.20 * 3.60
kg = C * S
sacs = up(kg / 5)
ex("Mortier de joint",
   "On jointoie un carrelage de 30 × 30 cm, épaisseur 8 mm, joints de 3 mm, sur 15,12 m². Consommation (kg/m²) = (L + l) / (L × l) × e × j × 1,6 "
   "(dimensions en mm). Sacs de 5 kg. Calculer la consommation et le nombre de sacs.",
   [f"C = ({Lc} + {lc}) / ({Lc} × {lc}) × {e} × {j} × 1,6 = {f(C, 3)} kg/m²", f"Joint = {f(C, 3)} × {f(S)} = {f(kg, 2)} kg",
    f"Sacs = {f(kg, 2)} / 5 = {f(kg / 5)} → {sacs}"], f"{f(C, 3)} kg/m² ; {sacs} sac", "", {"C": C, "sacs": sacs})

S, pd, pr, pu = 30.0, 0.15, 0.08, 14.0
Sd, Sr = S * (1 + pd), S * (1 + pr)
diff = (Sd - Sr) * pu
ex("Pose droite ou en diagonale",
   f"Pour {f0(S)} m² de carrelage à {eur(pu)}/m², comparer la quantité à acheter en pose droite (pertes 8 %) et en pose diagonale (pertes 15 %). Quel est le surcoût du diagonal ?",
   [f"Pose droite : {f0(S)} × 1,08 = {m2(Sr)}", f"Diagonale : {f0(S)} × 1,15 = {m2(Sd)}",
    f"Surcoût = ({f(Sd)} − {f(Sr)}) × {f(pu)} = {eur(diff)}"], f"{eur(diff)}", "", {"diff": diff})

nm, lg, g, h = 16, 1.10, 0.28, 0.17
S = nm * lg * (g + h)
S10 = S * 1.10
ex("Carrelage d'escalier",
   f"Un escalier de {nm} marches (largeur {ml(lg)}, giron {ml(g)}, hauteur {ml(h)}) est carrelé sur les marches et les contremarches. Pertes 10 %. Calculer la surface à commander.",
   [f"Une marche + contremarche = {f(lg)} × ({f(g)} + {f(h)}) = {m2(lg * (g + h), 3)}", f"Total = {nm} × {f(lg * (g + h), 3)} = {m2(S)}",
    f"Avec pertes = {m2(S10, 3)}"], m2(S10, 3), "", {"S": S10})

a, b, p, emin = 6.00, 4.00, 0.015, 0.03
d = b * p
emax = emin + d
emoy = (emin + emax) / 2
V = a * b * emoy
ex("Chape de terrasse en pente",
   f"Une terrasse de {f(a)} × {f(b)} m reçoit une chape avec une pente de 1,5 % dans le sens des {f(b)} m. Épaisseur minimale {f0(emin * 100)} cm côté haut. "
   "Calculer l'épaisseur côté bas, l'épaisseur moyenne et le volume de chape.",
   [f"Dénivelé = {f(b)} × 0,015 = {ml(d, 3)}", f"Épaisseur côté bas = {f(emin)} + {f(d, 3)} = {ml(emax, 3)}",
    f"Épaisseur moyenne = ({f(emin)} + {f(emax, 3)}) / 2 = {ml(emoy, 3)}", f"V = {f(a)} × {f(b)} × {f(emoy, 3)} = {m3(V)}"],
   f"{f(emax * 100, 0)} cm ; {m3(V)}",
   svg_poly([[(0, 0), (b, 0), (b, emax * 12), (0, emin * 12)]], [(b / 2, -0.12, f"{f(b)} m"), (-0.05, emin * 6, "3 cm", "end"), (b + 0.05, emax * 6, "?", "start")], h_px=100), {"V": V})

S = 25.02
cart, pc = CT_81, 18.0
colle = S * 5
sacs = up(colle / 25)
cost = cart * 1.44 * pc + sacs * 11.0 + 2 * 8.0 + S * 15.0
ex("Coût complet du carrelage du séjour",
   f"Pour le séjour de l'exercice 8.1 ({m2(S)}, {cart} cartons de 1,44 m²), calculer : carrelage {eur(pc)}/m², colle 5 kg/m² en sacs de 25 kg à 11,00 €, "
   "2 sacs de joint à 8,00 €, main-d'œuvre 15,00 €/m² posé.",
   [f"Carrelage : {cart} × 1,44 × {f(pc)} = {eur(cart * 1.44 * pc)}", f"Colle : {f(S)} × 5 = {f(colle, 1)} kg → {f(colle / 25, 3)} → {sacs} sacs × 11,00 = {eur(sacs * 11)}",
    "Joint : 2 × 8,00 = 16,00 €", f"Main-d'œuvre : {f(S)} × 15,00 = {eur(S * 15)}", f"Total = {eur(cost)}"], eur(cost), "", {"cout": cost})

# ===================================================================== 9 PEINTURE
chapter("Peinture", "Surfaces à peindre, couches, rendements, pots, menuiseries, ferronneries, coûts et temps. "
        "Quantité (L) = surface × nombre de couches / rendement (m²/L).")

S = S71
L_ = S * 2 / 10
pots = up(L_ / 5)
POTS_91 = pots
ex("Peinture d'une chambre",
   f"La chambre de l'exercice 7.1 ({m2(S)} murs + plafond) reçoit 2 couches de peinture ; rendement 10 m²/L par couche ; pots de 5 L. Combien de pots ?",
   [f"Litres = {f(S)} × 2 / 10 = {f(L_, 3)} L", f"Pots = {f(L_, 3)} / 5 = {f(L_ / 5)} → {pots}"], f"{pots} pots", "", {"pots": pots})

Li = S / 12
Lf = S * 2 / 10
ex("Impression et finition",
   f"Même chambre ({m2(S)}) : une couche d'impression (rendement 12 m²/L) puis 2 couches de finition (10 m²/L). Calculer les litres de chaque produit.",
   [f"Impression = {f(S)} / 12 = {f(Li, 2)} L", f"Finition = {f(S)} × 2 / 10 = {f(Lf, 2)} L"], f"impression {f(Li, 2)} L ; finition {f(Lf, 2)} L", "", {"Li": Li, "Lf": Lf})

S = 6 * 2 * 0.90 * 2.10 * 1.2
L_ = S * 2 / 12
pots = up(L_ / 2.5)
ex("Portes en bois",
   "On peint 6 portes de 0,90 × 2,10 m sur les 2 faces. On majore la surface de 20 % pour les chants et moulures. Peinture glycéro : 2 couches, 12 m²/L, pots de 2,5 L.",
   [f"S = 6 × 2 × 0,90 × 2,10 × 1,20 = {m2(S, 3)}", f"Litres = {f(S, 3)} × 2 / 12 = {f(L_, 3)} L", f"Pots = {f(L_ / 2.5)} → {pots}"],
   f"{m2(S, 3)} ; {pots} pots", "", {"pots": pots})

S = 12.0 * 1.00 * 1.5
L_ = S * 3 / 14
ex("Garde-corps métallique",
   "Un garde-corps à barreaudage de 12,00 m de long et 1,00 m de haut est peint : 1 couche antirouille + 2 couches de finition. On compte une surface développée "
   "égale à 1,5 fois la surface apparente. Rendement de chaque couche : 14 m²/L. Calculer la quantité totale de peinture.",
   [f"S = 12,00 × 1,00 × 1,5 = {m2(S)}", f"Litres = {f(S)} × 3 couches / 14 = {f(L_, 3)} L (dont antirouille {f(S / 14, 3)} L)"], f"{f(L_, 2)} L", "", {"L": L_})

L_ = S_facade * 2 / 6
seaux = up(L_ / 15)
ex("Peinture de façade",
   f"La façade de l'exercice 7.5 ({m2(S_facade)}) reçoit 2 couches de peinture pliolite ; rendement 6 m²/L sur support rugueux ; seaux de 15 L.",
   [f"Litres = {f(S_facade)} × 2 / 6 = {f(L_, 2)} L", f"Seaux = {f(L_, 2)} / 15 = {f(L_ / 15)} → {seaux}"], f"{seaux} seaux", "", {"seaux": seaux})

S = S71
cost = POTS_91 * 32.0 + S * 4.50
ex("Coût de la peinture d'une chambre",
   f"Pour la chambre de l'exercice 9.1 ({m2(S)}, {POTS_91} pots), calculer le coût : pot de 5 L à 32,00 €, main-d'œuvre 4,50 €/m² (les 2 couches comprises).",
   [f"Peinture : {POTS_91} × 32,00 = {eur(POTS_91 * 32)}", f"Main-d'œuvre : {f(S)} × 4,50 = {eur(S * 4.5)}", f"Total = {eur(cost)}"], eur(cost), "", {"cout": cost})

t = S71 * 2 * 0.12
ex("Temps de peinture",
   f"Un peintre met 0,12 h par m² et par couche. Combien d'heures et de journées de 8 h pour 2 couches dans la chambre de l'exercice 9.1 ({m2(S71)}) ?",
   [f"Temps = {f(S71)} × 2 × 0,12 = {f(t)} h", f"Journées = {f(t)} / 8 = {f(t / 8)} → {up(t / 8)} jours"], f"{f(t)} h ; {up(t / 8)} jours", "", {"h": t})

rooms = [("Chambre 1", 3.50, 3.20), ("Chambre 2", 3.20, 3.00), ("Séjour", 5.40, 4.20), ("Cuisine", 3.00, 2.60)]
H, So = 2.70, 18.50
Pm = sum(2 * (a + b) for _, a, b in rooms)
Sp = sum(a * b for _, a, b in rooms)
Sm = Pm * H - So
St = Sm + Sp
L_ = St * 2 / 10
ex("Métré de peinture d'un appartement",
   "Un appartement comporte : " + ", ".join(f"{n} {f(a)} × {f(b)} m" for n, a, b in rooms) +
   f". Hauteur sous plafond {ml(H)}. Les ouvertures totalisent {m2(So)}. Calculer la surface murs + plafonds et les litres pour 2 couches (10 m²/L).",
   [f"Périmètres : " + " + ".join(f"2 × ({f(a)} + {f(b)})" for _, a, b in rooms) + f" = {ml(Pm)}",
    f"Murs = {f(Pm)} × {f(H)} − {f(So)} = {m2(Sm)}", "Plafonds = " + " + ".join(f"{f(a * b)}" for _, a, b in rooms) + f" = {m2(Sp)}",
    f"Total = {m2(St)}", f"Litres = {f(St)} × 2 / 10 = {f(L_, 2)} L"], f"{m2(St)} ; {f(L_, 2)} L", "", {"S": St, "L": L_})

L_ = S_cloture_2f * 2 / 8
seaux = up(L_ / 15)
ex("Peinture d'un mur de clôture",
   f"Le mur de clôture de l'exercice 7.9 ({m2(S_cloture_2f)}) est peint en 2 couches, rendement 8 m²/L, seaux de 15 L.",
   [f"Litres = {f(S_cloture_2f)} × 2 / 8 = {f(L_, 1)} L", f"Seaux = {f(L_, 1)} / 15 = {f(L_ / 15)} → {seaux}"], f"{seaux} seaux", "", {"seaux": seaux})

S = 200.0
LA, LB = S * 2 / 10, S * 2 / 14
cA, cB = LA * 4.20, LB * 5.10
best = "B" if cB < cA else "A"
ex("Choix entre deux peintures",
   "Pour 200 m² en 2 couches : peinture A (rendement 10 m²/L, 4,20 €/L) ou peinture B (rendement 14 m²/L, 5,10 €/L). Laquelle revient le moins cher ?",
   [f"A : {f0(S)} × 2 / 10 = {f(LA, 2)} L × 4,20 = {eur(cA)}", f"B : {f0(S)} × 2 / 14 = {f(LB, 2)} L × 5,10 = {eur(cB)}",
    f"La peinture {best} est la moins chère (économie {eur(abs(cA - cB))}) bien que son prix au litre soit plus élevé."],
   f"peinture {best} ({eur(min(cA, cB))})", "", {"A": cA, "B": cB})

# ===================================================================== 10 DQE
chapter("Petit DQE et prix", "Montants, totaux, TVA, sous-détail de prix, coefficient de vente, comparaison d'offres, situations de travaux. "
        "Montant = quantité × prix unitaire.")

lines = [("Fouilles en tranchée", "m³", 30.91, 18.50), ("Béton de propreté", "m³", 1.30, 145.00), ("Béton armé pour semelles", "m³", 6.53, 260.00),
         ("Maçonnerie de parpaings de 20", "m²", 91.20, 32.00), ("Enduit ciment intérieur", "m²", 52.91, 14.50)]
steps = []
tot = 0
for d, u, q, pu in lines:
    m = round(q * pu, 2)
    tot += m
    steps.append(f"{d} : {f(q)} {u} × {f(pu)} = {eur(m)}")
steps.append(f"Total HT = {eur(tot)}")
tot101 = tot
tbl = "<table class='dqe'><tr><th>Désignation</th><th>U</th><th>Qté</th><th>PU (€)</th><th>Montant</th></tr>" + "".join(
    f"<tr><td>{d}</td><td>{u}</td><td>{f(q)}</td><td>{f(pu)}</td><td></td></tr>" for d, u, q, pu in lines) + "<tr><td colspan='4'><b>Total HT</b></td><td></td></tr></table>"
ex("Compléter un DQE", "Compléter les montants et le total hors taxes du DQE suivant." + tbl, steps, f"Total HT = {eur(tot)}", "", {"HT": tot})

t10, t20 = tot101 * 0.10, tot101 * 0.20
ex("TVA et TTC",
   f"Le total HT de l'exercice 10.1 est de {eur(tot101)}. Calculer le TTC avec une TVA de 10 % (exemple : taux appliqué à Djibouti) puis de 20 % (exemple : France).",
   [f"TVA 10 % = {eur(t10)} → TTC = {eur(tot101 + t10)}", f"TVA 20 % = {eur(t20)} → TTC = {eur(tot101 + t20)}"],
   f"{eur(tot101 + t10)} (10 %) ; {eur(tot101 + t20)} (20 %)", "", {"TTC10": tot101 + t10, "TTC20": tot101 + t20})

# guard house mini-project
P = 12.0
q = {
    "fouille": 0.50 * 0.60 * P,
    "semelle": 0.50 * 0.30 * P,
    "macon": P * 2.80 - 0.90 * 2.10 - 1.00 * 1.00,
    "dalle": 3.20 * 3.20 * 0.15,
    "carrelage": 2.80 * 2.80,
    "enduit": 4 * 2.80 * 2.80 - 0.90 * 2.10 - 1.00 * 1.00 + 2.80 * 2.80,
}
q["peinture"] = q["enduit"]
pu = {"fouille": 18.50, "semelle": 260.00, "macon": 32.00, "dalle": 310.00, "carrelage": 38.00, "enduit": 14.50, "peinture": 9.00}
lab = {"fouille": ("Fouilles en tranchée 0,50 × 0,60", "m³"), "semelle": ("Béton armé semelle filante 0,50 × 0,30", "m³"),
       "macon": ("Maçonnerie parpaings 20, h = 2,80", "m²"), "dalle": ("Dalle BA 3,20 × 3,20 × 0,15", "m³"),
       "carrelage": ("Carrelage intérieur 2,80 × 2,80", "m²"), "enduit": ("Enduit intérieur murs + plafond", "m²"),
       "peinture": ("Peinture intérieure", "m²")}
steps = [f"Périmètre aux axes = 4 × 3,00 = {ml(P)} ; intérieur = 4 × 2,80 = {ml(11.2)}"]
tot = 0
for k in ["fouille", "semelle", "macon", "dalle", "carrelage", "enduit", "peinture"]:
    m = round(q[k] * pu[k], 2)
    tot += m
    steps.append(f"{lab[k][0]} : {f(q[k], 3)} {lab[k][1]} × {f(pu[k])} = {eur(m)}")
steps.append(f"Total HT = {eur(tot)} ; TVA 10 % = {eur(tot * 0.1)} ; TTC = {eur(tot * 1.1)}")
ex("DQE d'une guérite de gardien",
   "Une guérite carrée mesure 3,00 × 3,00 m aux axes (murs de 0,20 m, donc 2,80 × 2,80 m intérieur), hauteur 2,80 m, une porte de 0,90 × 2,10 m et une fenêtre de 1,00 × 1,00 m. "
   "Établir le DQE avec : fouilles 0,50 × 0,60 m sous les murs (18,50 €/m³) ; semelle filante 0,50 × 0,30 m (260 €/m³) ; maçonnerie aux axes (32 €/m²) ; "
   "dalle 3,20 × 3,20 × 0,15 m (310 €/m³) ; carrelage intérieur (38 €/m²) ; enduit intérieur murs + plafond (14,50 €/m²) ; peinture, même surface que l'enduit (9 €/m²). "
   "TVA 10 %.",
   steps, f"HT {eur(tot)} ; TTC {eur(tot * 1.1)}", "", {"HT": tot})

ds = [("Ciment : 7 sacs × 9,50 €", 7 * 9.50), ("Sable : 0,400 m³ × 35,00 €", 0.4 * 35), ("Gravier : 0,800 m³ × 40,00 €", 0.8 * 40),
      ("Eau : forfait", 1.00), ("Main-d'œuvre : 6 h × 15,00 €", 6 * 15.0), ("Bétonnière : 0,5 j × 30,00 €", 0.5 * 30)]
DS = sum(v for _, v in ds)
K = 1.35
ex("Sous-détail de prix d'un m³ de béton",
   "Établir le déboursé sec d'un m³ de béton dosé à 350 kg puis son prix de vente HT avec un coefficient K = 1,35 : ciment 7 sacs à 9,50 € ; sable 0,400 m³ à 35 €/m³ ; "
   "gravier 0,800 m³ à 40 €/m³ ; eau 1,00 € ; main-d'œuvre 6 h à 15 €/h ; bétonnière 0,5 jour à 30 €/j.",
   [f"{d} = {eur(v)}" for d, v in ds] + [f"Déboursé sec DS = {eur(DS)}", f"Prix de vente = {f(DS)} × 1,35 = {eur(DS * K)}"],
   f"DS {eur(DS)} ; PV {eur(DS * K)}", "", {"DS": DS, "PV": DS * K})

Kc = 1.10 * 1.12 * 1.08
ex("Calcul du coefficient K",
   "Une entreprise applique sur le déboursé sec : frais de chantier 10 %, puis frais généraux 12 %, puis bénéfice 8 % (en cascade). Calculer K et le prix de vente du m³ de béton "
   f"de l'exercice 10.4 (DS = {eur(DS)}).",
   [f"K = 1,10 × 1,12 × 1,08 = {f(Kc, 5)}", f"PV = {f(DS)} × {f(Kc, 5)} = {eur(DS * Kc)}"], f"K = {f(Kc, 4)} ; {eur(DS * Kc)}", "", {"K": Kc})

items = [("Béton armé", "m³", 42.0, 255.0, 270.0), ("Maçonnerie", "m²", 380.0, 31.0, 28.5), ("Enduits", "m²", 760.0, 14.0, 13.2), ("Carrelage", "m²", 210.0, 36.0, 39.0)]
TA = sum(qq * a for _, _, qq, a, _ in items)
TB = sum(qq * b for _, _, qq, _, b in items)
best = "A" if TA < TB else "B"
diff = abs(TA - TB) / min(TA, TB) * 100
tbl = "<table class='dqe'><tr><th>Ouvrage</th><th>U</th><th>Qté</th><th>PU A</th><th>PU B</th></tr>" + "".join(
    f"<tr><td>{d}</td><td>{u}</td><td>{f(qq)}</td><td>{f(a)}</td><td>{f(b)}</td></tr>" for d, u, qq, a, b in items) + "</table>"
ex("Comparer deux offres",
   "Deux entreprises ont remis des prix unitaires (€ HT) pour les mêmes quantités. Calculer chaque total, désigner l'offre la moins-disante et l'écart en %." + tbl,
   [f"{d} : A = {eur(qq * a)} ; B = {eur(qq * b)}" for d, _, qq, a, b in items] + [f"Total A = {eur(TA)} ; total B = {eur(TB)}",
                                                                                   f"Offre la moins-disante : {best} ; écart = {eur(abs(TA - TB))} soit {f(diff)} %"],
   f"Offre {best} ; écart {f(diff)} %", "", {"TA": TA, "TB": TB})

lots = [("Gros œuvre", 85000.0, 0.70), ("Second œuvre", 52000.0, 0.25), ("VRD", 18000.0, 0.10)]
cum = sum(m * p for _, m, p in lots)
prev = 48000.0
mois = cum - prev
rg = mois * 0.05
net = mois - rg
ex("Situation de travaux",
   "Un marché comprend trois lots : gros œuvre 85 000 € (avancement cumulé 70 %), second œuvre 52 000 € (25 %), VRD 18 000 € (10 %). "
   "La situation précédente cumulait 48 000 €. Retenue de garantie : 5 %. Calculer le montant cumulé, le montant du mois et le net à payer HT.",
   [f"{n} : {f0(m)} × {f0(p * 100)} % = {eur(m * p)}" for n, m, p in lots] + [f"Cumul = {eur(cum)}", f"Montant du mois = {f(cum)} − {f(prev)} = {eur(mois)}",
                                                                              f"Retenue 5 % = {eur(rg)}", f"Net à payer = {eur(net)}"],
   f"net {eur(net)}", "", {"net": net})

M, sit = 120000.0, 32000.0
av = M * 0.15
remb = sit * 0.20
rg = sit * 0.05
net = sit - remb - rg
ex("Avance de démarrage",
   f"Un marché de {eur(M)} prévoit une avance de démarrage de 15 %, remboursée par une retenue de 20 % sur chaque situation, et une retenue de garantie de 5 %. "
   f"Calculer l'avance, puis le net à payer de la situation n° 1 de {eur(sit)}.",
   [f"Avance = {f0(M)} × 15 % = {eur(av)}", f"Remboursement d'avance = {f0(sit)} × 20 % = {eur(remb)}", f"Retenue de garantie = {f0(sit)} × 5 % = {eur(rg)}",
    f"Net = {f(sit)} − {f(remb)} − {f(rg)} = {eur(net)}"], f"avance {eur(av)} ; net {eur(net)}", "", {"net": net})

S, r = 120.0, 620.0
T = S * r
parts = [("Gros œuvre", 0.38), ("Second œuvre", 0.47), ("VRD et extérieurs", 0.15)]
ex("Estimation par ratio",
   f"Une villa de {f0(S)} m² habitables est estimée à {eur(r)} HT par m² (ratio local, à titre d'exemple). Répartition habituelle : gros œuvre 38 %, second œuvre 47 %, "
   "VRD et extérieurs 15 %. Calculer le budget total et par poste.",
   [f"Budget = {f0(S)} × {f(r)} = {eur(T)}"] + [f"{n} : {f0(p * 100)} % × {f0(T)} = {eur(T * p)}" for n, p in parts], f"{eur(T)}", "", {"T": T})

err = [("Béton armé poteaux", "m³", 2.32, 280.0, 649.60), ("Coffrage poteaux", "m²", 37.10, 22.0, 861.20), ("Maçonnerie", "m²", 91.20, 32.0, 2918.40)]
steps = []
for d, u, qq, p_, m_ in err:
    ok = round(qq * p_, 2)
    steps.append(f"{d} : {f(qq)} × {f(p_)} = {eur(ok)} " + ("(correct)" if abs(ok - m_) < 0.005 else f"(erreur : le devis indique {eur(m_)}, écart {eur(m_ - ok)})"))
tot_ok = sum(round(qq * p_, 2) for _, _, qq, p_, _ in err)
tot_bad = sum(m_ for *_, m_ in err)
tbl = "<table class='dqe'><tr><th>Désignation</th><th>U</th><th>Qté</th><th>PU</th><th>Montant</th></tr>" + "".join(
    f"<tr><td>{d}</td><td>{u}</td><td>{f(qq)}</td><td>{f(p_)}</td><td>{f(m_)}</td></tr>" for d, u, qq, p_, m_ in err) + "</table>"
steps.append(f"Total corrigé = {eur(tot_ok)} (au lieu de {eur(tot_bad)})")
ex("Trouver l'erreur dans un devis",
   "Vérifier chaque ligne de cet extrait de devis, trouver l'erreur et donner le total corrigé." + tbl, steps, f"total corrigé {eur(tot_ok)}", "", {"total": tot_ok})

assert len(CHAPTERS) == 10 and all(len(c["ex"]) == 10 for c in CHAPTERS), [len(c["ex"]) for c in CHAPTERS]
assert len(EX) == 100
