# -*- coding: utf-8 -*-
"""Génère Plans_maison_r1_2apparts.dxf (R2010, unités : mètres, dessin 1:1)
à partir de donnees_projet.json (via geometrie.py), puis les aperçus PNG.
Avant-projet : à vérifier par un ingénieur qualifié avant construction."""
import math
import os
import sys

import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment as TA
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DOSSIER)
import geometrie as G  # noqa: E402

D = G.D
NIV = G.NIV
PROJET = D["projet"]
FICHIER_DXF = os.path.join(DOSSIER, "Plans_maison_r1_2apparts.dxf")

# ============================================================ document
doc = ezdxf.new("R2010", setup=True)
doc.units = units.M
doc.header["$INSUNITS"] = 6
doc.header["$MEASUREMENT"] = 1
doc.header["$LUNITS"] = 2
doc.header["$LTSCALE"] = 1.0
doc.header["$DIMDSEP"] = ord(",")

if "AXE_POINTILLE" not in doc.linetypes:
    doc.linetypes.add("AXE_POINTILLE", pattern=[0.94, 0.70, -0.12, 0.0, -0.12],
                      description="Axe (trait mixte pointillé) ____ . ____")
if "CACHE" not in doc.linetypes:
    doc.linetypes.add("CACHE", pattern=[0.30, 0.20, -0.10], description="Parties cachées __ __ __")

CALQUES = [  # nom, couleur ACI, type de ligne, épaisseur (1/100 mm)
    ("AXES", 1, "AXE_POINTILLE", 13),
    ("MURS", 7, "Continuous", 50),
    ("POTEAUX", 5, "Continuous", 50),
    ("POUTRES", 4, "Continuous", 35),
    ("FONDATIONS", 3, "Continuous", 35),
    ("MENUISERIES", 6, "Continuous", 18),
    ("COTATION", 2, "Continuous", 13),
    ("TEXTES", 7, "Continuous", 18),
    ("HACHURES", 8, "Continuous", 9),
    ("FERRAILLAGE", 1, "Continuous", 35),
    ("MOBILIER", 9, "Continuous", 13),
    ("CARTOUCHE", 7, "Continuous", 25),
    ("CADRE", 7, "Continuous", 70),
    ("VRD", 3, "Continuous", 18),
]
for nom, coul, lt, lw in CALQUES:
    doc.layers.add(nom, color=coul, linetype=lt, lineweight=lw)

doc.styles.new("TXT", dxfattribs={"font": "arial.ttf"})
msp = doc.modelspace()


def creer_style_cote(echelle):
    k = echelle / 1000.0
    nom = f"COTE_{echelle}"
    if nom in doc.dimstyles:
        return nom
    ds = doc.dimstyles.new(nom)
    ds.dxf.dimtxt = 2.0 * k
    ds.dxf.dimasz = 1.5 * k
    ds.dxf.dimtsz = 1.0 * k          # traits obliques (cotation architecturale)
    ds.dxf.dimexo = 1.0 * k
    ds.dxf.dimexe = 1.2 * k
    ds.dxf.dimgap = 0.6 * k
    ds.dxf.dimdec = 2
    ds.dxf.dimdsep = ord(",")
    ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0
    ds.dxf.dimtxsty = "TXT"
    ds.dxf.dimlunit = 2
    ds.dxf.dimzin = 0
    ds.dxf.dimscale = 1.0
    ds.dxf.dimlfac = 1.0
    return nom


for e in (20, 50, 100):
    creer_style_cote(e)


# ============================================================ outil de dessin
class F:
    """Feuille : translation (ox, oy) + échelle d'impression (hauteurs de texte)."""

    def __init__(self, ox, oy, echelle):
        self.ox, self.oy, self.ech = ox, oy, echelle
        self.k = echelle / 1000.0
        self.ds = f"COTE_{echelle}"

    def P(self, x, y):
        return (self.ox + x, self.oy + y)

    def decal(self, dx, dy):
        f = F(self.ox + dx, self.oy + dy, self.ech)
        return f

    # ---- primitives
    def ligne(self, x1, y1, x2, y2, calque, **kw):
        a = {"layer": calque}
        a.update(kw)
        return msp.add_line(self.P(x1, y1), self.P(x2, y2), dxfattribs=a)

    def poly(self, pts, calque, ferme=True, **kw):
        a = {"layer": calque}
        a.update(kw)
        return msp.add_lwpolyline([self.P(x, y) for x, y in pts], close=ferme, dxfattribs=a)

    def rect(self, x1, y1, x2, y2, calque, **kw):
        return self.poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], calque, True, **kw)

    def cercle(self, x, y, r, calque, **kw):
        a = {"layer": calque}
        a.update(kw)
        return msp.add_circle(self.P(x, y), r, dxfattribs=a)

    def arc(self, x, y, r, a1, a2, calque, **kw):
        a = {"layer": calque}
        a.update(kw)
        return msp.add_arc(self.P(x, y), r, a1, a2, dxfattribs=a)

    def texte(self, s, x, y, h_mm, calque="TEXTES", align=TA.MIDDLE_CENTER, rot=0.0, **kw):
        a = {"layer": calque, "style": "TXT", "rotation": rot}
        a.update(kw)
        t = msp.add_text(s, height=h_mm * self.k, dxfattribs=a)
        t.set_placement(self.P(x, y), align=align)
        return t

    def mtexte(self, s, x, y, h_mm, largeur, calque="TEXTES"):
        m = msp.add_mtext(s, dxfattribs={"layer": calque, "style": "TXT", "char_height": h_mm * self.k,
                                          "width": largeur})
        m.set_location(self.P(x, y), attachment_point=1)
        return m

    def hachure_pts(self, anneaux, motif="ANSI31", echelle=None, couleur=None, angle=0.0, calque="HACHURES"):
        a = {"layer": calque}
        h = msp.add_hatch(color=couleur if couleur is not None else 256, dxfattribs=a)
        if motif != "SOLID":
            h.set_pattern_fill(motif, scale=echelle if echelle else 0.02, angle=angle)
        for i, r in enumerate(anneaux):
            pts = [self.P(x, y) for x, y in r]
            h.paths.add_polyline_path(pts, is_closed=True, flags=1 if i == 0 else 0)
        return h

    def hachure_geom(self, geom, **kw):
        geoms = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
        for g in geoms:
            if g.geom_type != "Polygon" or g.area < 1e-6:
                continue
            anneaux = [list(g.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in g.interiors]
            self.hachure_pts(anneaux, **kw)

    def contour_geom(self, geom, calque, **kw):
        geoms = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
        for g in geoms:
            if g.geom_type != "Polygon" or g.area < 1e-6:
                continue
            self.poly(list(g.exterior.coords)[:-1], calque, True, **kw)
            for i in g.interiors:
                self.poly(list(i.coords)[:-1], calque, True, **kw)

    # ---- cotation
    def cote(self, p1, p2, base, angle=0.0):
        d = msp.add_linear_dim(base=self.P(*base), p1=self.P(*p1), p2=self.P(*p2), angle=angle,
                               dimstyle=self.ds, dxfattribs={"layer": "COTATION"})
        d.render()
        return d

    def chaine(self, valeurs, fixe, sens="H"):
        """Chaîne de cotes. sens 'H' : valeurs = abscisses, fixe = ordonnée de la ligne de cote."""
        v = sorted(set(round(x, 3) for x in valeurs))
        for a, b in zip(v[:-1], v[1:]):
            if b - a < 0.005:
                continue
            if sens == "H":
                self.cote((a, fixe), (b, fixe), (a, fixe), 0)
            else:
                self.cote((fixe, a), (fixe, b), (fixe, a), 90)

    # ---- symboles
    def bulle(self, x, y, txt):
        r = 5.0 * self.k
        self.cercle(x, y, r, "AXES", linetype="Continuous")
        self.texte(txt, x, y, 4.0, "TEXTES")

    def niveau(self, x, z, txt, cote_gauche=True):
        s = 2.2 * self.k
        self.poly([(x, z), (x - s, z + 1.6 * s), (x + s, z + 1.6 * s)], "TEXTES", True)
        self.ligne(x - 3 * s, z, x + 3 * s, z, "TEXTES")
        self.texte(txt, x + (3.4 * s if not cote_gauche else -3.4 * s), z + 1.0 * s, 2.5, "TEXTES",
                   align=TA.MIDDLE_LEFT if not cote_gauche else TA.MIDDLE_RIGHT)

    def fleche(self, x1, y1, x2, y2, calque="TEXTES", taille_mm=2.5):
        self.ligne(x1, y1, x2, y2, calque)
        a = math.atan2(y2 - y1, x2 - x1)
        s = taille_mm * self.k
        p1 = (x2 - s * math.cos(a - 0.35), y2 - s * math.sin(a - 0.35))
        p2 = (x2 - s * math.cos(a + 0.35), y2 - s * math.sin(a + 0.35))
        self.hachure_pts([[(x2, y2), p1, p2]], motif="SOLID", calque=calque)


def fmt(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


# ============================================================ cadre et cartouche
PLANCHES = []


def cadre(ox, oy, format_mm, echelle, numero, titre, sous_titre=""):
    k = echelle / 1000.0
    W, H = format_mm[0] * k, format_mm[1] * k
    f = F(ox, oy, echelle)
    f.rect(0, 0, W, H, "CADRE")
    m = 10 * k
    f.rect(m, m, W - m, H - m, "CADRE")
    # cartouche 180 x 62 mm
    cw, ch = 180 * k, 62 * k
    x0, y0 = W - m - cw, m
    f.rect(x0, y0, x0 + cw, y0 + ch, "CARTOUCHE")
    lignes = [y0 + ch - 10 * k, y0 + ch - 18 * k, y0 + ch - 32 * k, y0 + ch - 42 * k, y0 + ch - 52 * k]
    for yl in lignes:
        f.ligne(x0, yl, x0 + cw, yl, "CARTOUCHE")
    # colonnes de la ligne échelle/date/indice/planche
    for xc in (45, 90, 125):
        f.ligne(x0 + xc * k, lignes[3], x0 + xc * k, lignes[2], "CARTOUCHE")
    f.ligne(x0 + 90 * k, lignes[4], x0 + 90 * k, lignes[3], "CARTOUCHE")
    t = f.texte
    t("MAISON R+1 - RDC FAMILIAL + 2 APPARTEMENTS F2", x0 + cw / 2, y0 + ch - 5 * k, 4.0, "CARTOUCHE")
    t(f"Maître d'ouvrage : à compléter   -   Lieu : {PROJET['lieu']}   -   {PROJET['phase']}",
      x0 + cw / 2, y0 + ch - 14 * k, 2.4, "CARTOUCHE")
    t(titre, x0 + cw / 2, y0 + ch - 23 * k, 4.5, "CARTOUCHE")
    if sous_titre:
        t(sous_titre, x0 + cw / 2, y0 + ch - 28.5 * k, 2.4, "CARTOUCHE")
    yy = (lignes[2] + lignes[3]) / 2
    t(f"Échelle : 1/{echelle}", x0 + 22.5 * k, yy, 2.6, "CARTOUCHE")
    t(f"Date : {PROJET['date']}", x0 + 67.5 * k, yy, 2.6, "CARTOUCHE")
    t(f"Indice : {PROJET['indice']}", x0 + 107.5 * k, yy, 2.6, "CARTOUCHE")
    t(f"Planche {numero}", x0 + 152.5 * k, yy, 3.2, "CARTOUCHE")
    yy = (lignes[3] + lignes[4]) / 2
    t("Dessiné par : Ingénieur génie civil (IA)", x0 + 45 * k, yy, 2.4, "CARTOUCHE")
    t("Vérifié par : ………………", x0 + 135 * k, yy, 2.4, "CARTOUCHE")
    t("AVANT-PROJET - À VÉRIFIER PAR UN INGÉNIEUR QUALIFIÉ AVANT CONSTRUCTION", x0 + cw / 2,
      (lignes[4] + y0) / 2 + 2.2 * k, 2.4, "CARTOUCHE")
    t("Cotes en mètres - Prédimensionnement indicatif (BAEL / Eurocodes)", x0 + cw / 2,
      (lignes[4] + y0) / 2 - 2.4 * k, 2.2, "CARTOUCHE")
    # titre sous le dessin (en bas à gauche)
    t(f"{titre}  -  Éch. 1/{echelle}", m + 8 * k, m + 14 * k, 6.0, "TEXTES", align=TA.MIDDLE_LEFT)
    PLANCHES.append({"numero": numero, "titre": titre, "x": ox, "y": oy, "W": W, "H": H})
    return f, W, H


# ============================================================ éléments de plan
POT_A = G.ST["poteau"][0]


def dessiner_axes(f, xmin=-1.6, ymin=-2.9, xmax=None, ymax=8.9, bulles_g=-4.6):
    for nom, x in G.AX.items():
        f.ligne(x, ymin + 5 * f.k, x, ymax, "AXES", ltscale=f.ech / 50)
        f.bulle(x, ymin, nom)
    for nom, y in G.AY.items():
        f.ligne(bulles_g + 5 * f.k, y, (xmax if xmax else 12.9), y, "AXES", ltscale=f.ech / 50)
        f.bulle(bulles_g, y, nom)


def dessiner_poteaux(f, avec_noms=False, escalier=False):
    lst = list(G.poteaux()) + (D["poteaux_escalier"] if escalier else [])
    for p in lst:
        a = POT_A / 2
        pts = [(p["x"] - a, p["y"] - a), (p["x"] + a, p["y"] - a), (p["x"] + a, p["y"] + a), (p["x"] - a, p["y"] + a)]
        f.hachure_pts([pts], motif="SOLID", couleur=5, calque="POTEAUX")
        f.poly(pts, "POTEAUX")
        if avec_noms:
            f.texte(p["id"], p["x"] + 0.16, p["y"] + 0.22, 2.2, "TEXTES", align=TA.MIDDLE_LEFT)


def symbole_ouverture(f, o):
    m = G.mur_par_id(o["mur"])
    x1, y1, x2, y2 = G.rect_ouverture(o)
    ori = G.orientation(m)
    w = G.largeur(o)
    rep = o["repere"]
    if not G.est_porte(o):
        # fenêtre : appuis + double trait de vitrage
        if ori == "H":
            ym = (y1 + y2) / 2
            f.ligne(x1, y1, x2, y1, "MENUISERIES")
            f.ligne(x1, y2, x2, y2, "MENUISERIES")
            f.ligne(x1, ym - 0.02, x2, ym - 0.02, "MENUISERIES")
            f.ligne(x1, ym + 0.02, x2, ym + 0.02, "MENUISERIES")
        else:
            xm = (x1 + x2) / 2
            f.ligne(x1, y1, x1, y2, "MENUISERIES")
            f.ligne(x2, y1, x2, y2, "MENUISERIES")
            f.ligne(xm - 0.02, y1, xm - 0.02, y2, "MENUISERIES")
            f.ligne(xm + 0.02, y1, xm + 0.02, y2, "MENUISERIES")
        return
    sens = o.get("sens", 1)
    ch = o.get("charniere", "debut")
    vantaux = []
    if ch == "double":
        vantaux = [("debut", w / 2), ("fin", w / 2)]
    else:
        vantaux = [(ch, w)]
    for cote_ch, lv in vantaux:
        if ori == "H":
            xh = x1 if cote_ch == "debut" else x2
            yh = y2 if sens > 0 else y1
            ferme = 0 if cote_ch == "debut" else 180
            ouvert = 90 if sens > 0 else 270
            f.ligne(xh, yh, xh, yh + sens * lv, "MENUISERIES")
        else:
            yh = y1 if cote_ch == "debut" else y2
            xh = x2 if sens > 0 else x1
            ferme = 90 if cote_ch == "debut" else 270
            ouvert = 0 if sens > 0 else 180
            f.ligne(xh, yh, xh + sens * lv, yh, "MENUISERIES")
        if (ouvert - ferme) % 360 == 90:
            a1, a2 = ferme, ouvert
        else:
            a1, a2 = ouvert, ferme
        f.arc(xh, yh, lv, a1, a2, "MENUISERIES")
    # seuil
    if ori == "H":
        f.ligne(x1, (y1 + y2) / 2, x2, (y1 + y2) / 2, "MENUISERIES", linetype="CACHE", ltscale=0.2)
    else:
        f.ligne((x1 + x2) / 2, y1, (x1 + x2) / 2, y2, "MENUISERIES", linetype="CACHE", ltscale=0.2)


def etiquette_ouverture(f, o):
    m = G.mur_par_id(o["mur"])
    x1, y1, x2, y2 = G.rect_ouverture(o)
    xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
    ori = G.orientation(m)
    d = 0.32
    if G.est_exterieure(o):
        if ori == "H":
            ym = y1 - d if ym < 4 else y2 + d
        else:
            xm = -1.40 if xm < 6 else x2 + d
    else:
        s = -o.get("sens", 1) if G.est_porte(o) else 1
        if ori == "H":
            ym = ym + s * 0.28
        else:
            xm = xm + s * 0.28
    f.texte(o["repere"], xm, ym, 2.0, "MENUISERIES")


def dessiner_murs(f, niveau):
    g = G.murs_coupes(niveau)
    f.hachure_geom(g, motif="ANSI31", echelle=0.018)
    f.contour_geom(g, "MURS")


# ---------------------------------------------------------------- mobilier
def lit(f, x1, y1, x2, y2, tete):
    f.rect(x1, y1, x2, y2, "MOBILIER")
    w = x2 - x1
    h = y2 - y1
    if tete in ("N", "S"):
        yo = y2 - 0.45 if tete == "N" else y1 + 0.05
        n = 2 if w > 1.2 else 1
        lw = (w - 0.15) / n
        for i in range(n):
            f.rect(x1 + 0.05 + i * lw + 0.03, yo, x1 + 0.05 + (i + 1) * lw - 0.03, yo + 0.40, "MOBILIER")
        yd = y2 - 0.7 if tete == "N" else y1 + 0.7
        f.ligne(x1, yd, x2, yd, "MOBILIER")
    else:
        xo = x2 - 0.45 if tete == "E" else x1 + 0.05
        n = 2 if h > 1.2 else 1
        lh = (h - 0.15) / n
        for i in range(n):
            f.rect(xo, y1 + 0.05 + i * lh + 0.03, xo + 0.40, y1 + 0.05 + (i + 1) * lh - 0.03, "MOBILIER")
        xd = x2 - 0.7 if tete == "E" else x1 + 0.7
        f.ligne(xd, y1, xd, y2, "MOBILIER")


def canape(f, x1, y1, x2, y2, dos):
    f.rect(x1, y1, x2, y2, "MOBILIER")
    e = 0.18
    if dos == "N":
        f.ligne(x1, y2 - e, x2, y2 - e, "MOBILIER")
    elif dos == "S":
        f.ligne(x1, y1 + e, x2, y1 + e, "MOBILIER")
    elif dos == "E":
        f.ligne(x2 - e, y1, x2 - e, y2, "MOBILIER")
    else:
        f.ligne(x1 + e, y1, x1 + e, y2, "MOBILIER")


def table(f, x1, y1, x2, y2, chaises=True):
    f.rect(x1, y1, x2, y2, "MOBILIER")
    if chaises:
        cx = (x1 + x2) / 2
        for dx in ((-0.25, 0.25) if x2 - x1 > 0.9 else (0,)):
            f.rect(cx + dx - 0.2, y2 + 0.05, cx + dx + 0.2, y2 + 0.42, "MOBILIER")
            f.rect(cx + dx - 0.2, y1 - 0.42, cx + dx + 0.2, y1 - 0.05, "MOBILIER")


def wc(f, x, y, orient):
    """x, y = milieu du mur d'adossement ; orient = direction vers la pièce."""
    vx, vy = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[orient]
    px, py = -vy, vx
    r = [(x + px * 0.2, y + py * 0.2), (x - px * 0.2, y - py * 0.2),
         (x - px * 0.2 + vx * 0.18, y - py * 0.2 + vy * 0.18), (x + px * 0.2 + vx * 0.18, y + py * 0.2 + vy * 0.18)]
    f.poly(r, "MOBILIER")
    cx, cy = x + vx * 0.42, y + vy * 0.42
    maj = (vx * 0.24, vy * 0.24, 0)
    msp.add_ellipse(f.P(cx, cy), major_axis=maj, ratio=0.72, dxfattribs={"layer": "MOBILIER"})


def lavabo(f, x1, y1, x2, y2):
    f.rect(x1, y1, x2, y2, "MOBILIER")
    f.cercle((x1 + x2) / 2, (y1 + y2) / 2, min(x2 - x1, y2 - y1) * 0.32, "MOBILIER")


def douche(f, x1, y1, x2, y2):
    f.rect(x1, y1, x2, y2, "MOBILIER")
    f.ligne(x1, y1, x2, y2, "MOBILIER")
    f.ligne(x1, y2, x2, y1, "MOBILIER")
    f.cercle((x1 + x2) / 2, (y1 + y2) / 2, 0.04, "MOBILIER")


def plan_travail(f, x1, y1, x2, y2, evier=None, plaque=None):
    f.rect(x1, y1, x2, y2, "MOBILIER")
    if evier:
        ex, ey = evier
        f.rect(ex - 0.25, ey - 0.2, ex + 0.25, ey + 0.2, "MOBILIER")
        f.cercle(ex, ey, 0.03, "MOBILIER")
    if plaque:
        px, py = plaque
        for dx in (-0.13, 0.13):
            for dy in (-0.13, 0.13):
                f.cercle(px + dx, py + dy, 0.09, "MOBILIER")


def armoire(f, x1, y1, x2, y2):
    f.rect(x1, y1, x2, y2, "MOBILIER")
    f.ligne(x1, y1, x2, y2, "MOBILIER")


def mobilier_rdc(f):
    # WC / douche
    douche(f, 0.20, 0.20, 1.00, 1.00)
    wc(f, 0.55, 1.95, "S")
    lavabo(f, 1.40, 0.20, 1.85, 0.55)
    # cuisine
    plan_travail(f, 0.20, 2.05, 0.80, 3.925, evier=(0.50, 3.00), plaque=(0.50, 2.45))
    f.rect(1.35, 2.05, 1.95, 2.65, "MOBILIER")
    f.texte("Réfr.", 1.65, 2.35, 1.6, "MOBILIER")
    # hall
    table(f, 3.30, 1.75, 4.50, 2.55)
    # chambre parentale
    lit(f, 1.55, 5.80, 3.15, 7.80, "N")
    f.rect(1.05, 7.35, 1.50, 7.80, "MOBILIER")
    f.rect(3.20, 7.35, 3.65, 7.80, "MOBILIER")
    armoire(f, 0.20, 4.40, 0.80, 6.20)
    # salon
    canape(f, 6.80, 6.95, 9.40, 7.80, "N")
    canape(f, 10.95, 4.50, 11.80, 6.40, "E")
    canape(f, 5.00, 5.20, 5.85, 6.80, "W")
    table(f, 7.50, 5.60, 8.70, 6.20, chaises=False)
    # chambre 2
    lit(f, 7.00, 1.05, 8.925, 2.45, "E")
    armoire(f, 7.30, 3.325, 8.90, 3.925)
    # chambre 1
    lit(f, 9.875, 1.05, 11.80, 2.45, "E")
    armoire(f, 10.40, 3.325, 11.80, 3.925)


def mobilier_apt(f, miroir=False):
    def X(x):
        return 12.0 - x if miroir else x

    def R(x1, y1, x2, y2):
        a, b = sorted((X(x1), X(x2)))
        return a, y1, b, y2

    # chambre
    lit(f, *R(0.30, 2.025, 1.70, 3.925), "N")
    armoire(f, *R(2.325, 0.70, 2.925, 2.30))
    # séjour + cuisine
    canape(f, *R(3.075, 0.70, 3.925, 2.70), "E" if miroir else "W")
    table(f, *R(4.30, 1.40, 4.90, 2.00), chaises=False)
    table(f, *R(4.40, 2.85, 5.50, 3.45))
    plan_travail(f, *R(5.30, 4.40, 5.90, 6.525), evier=(X(5.60), 5.60), plaque=(X(5.60), 4.85))
    plan_travail(f, *R(4.20, 5.925, 5.30, 6.525))
    # SDB / WC
    douche(f, *R(0.20, 5.725, 1.00, 6.525))
    wc(f, X(1.15), 4.075, "N")
    lavabo(f, *R(0.20, 4.90, 0.60, 5.45))


def escalier_plan(f, niveau):
    E = G.escalier()
    x1, x2 = E["x1"], E["x2"]
    ys = E["y_depart"]
    marches = G.marches()
    py = E["palier"]
    if niveau == "RDC":
        coupe = 1.10
        vis = [m for m in marches if m[2] <= coupe]
        y_cut = vis[-1][1] + 0.14
        f.ligne(x1, ys, x2, ys, "MURS")
        for m in vis:
            f.ligne(x1, m[1], x2, m[1], "MURS")
        f.ligne(x1, ys, x1, y_cut, "MURS")
        f.ligne(x2, ys, x2, y_cut, "MURS")
        # ligne de coupe en zigzag
        f.poly([(x1, y_cut - 0.15), (x1 + 0.5, y_cut - 0.15), (x1 + 0.6, y_cut + 0.05),
                (x1 + 0.7, y_cut - 0.2), (x1 + 0.8, y_cut), (x2, y_cut)], "MURS", ferme=False)
        # partie au-dessus du plan de coupe (cachée)
        for m in marches:
            if m[2] > coupe:
                f.ligne(x1, m[1], x2, m[1], "MURS", linetype="CACHE", ltscale=0.4)
        f.ligne(x1, y_cut, x1, 8.0, "MURS", linetype="CACHE", ltscale=0.4)
        f.ligne(x1, 8.0, x2, 8.0, "MURS", linetype="CACHE", ltscale=0.4)
        f.ligne(x1, py[1], x2, py[1], "MURS", linetype="CACHE", ltscale=0.4)
        f.fleche((x1 + x2) / 2, ys + 0.10, (x1 + x2) / 2, y_cut - 0.25)
        f.texte("Monte", (x1 + x2) / 2 + 0.05, ys - 0.22, 2.2, align=TA.MIDDLE_CENTER)
        f.texte("Escalier extérieur BA", x1 - 0.55, 4.20, 2.2, rot=90)
        f.texte("19 CM de 16,9 / giron 28", x1 - 0.80, 4.20, 2.0, rot=90)
    else:
        f.rect(x1, ys, x2, 8.0, "MURS")
        for m in marches:
            f.ligne(x1, m[1], x2, m[1], "MURS")
        # garde-corps (côté extérieur + bout du palier)
        f.poly([(x1 + 0.05, ys + 0.1), (x1 + 0.05, 7.95), (x2 - 0.05, 7.95)], "MENUISERIES", ferme=False)
        f.poly([(x1 + 0.09, ys + 0.1), (x1 + 0.09, 7.91), (x2 - 0.05, 7.91)], "MENUISERIES", ferme=False)
        f.fleche((x1 + x2) / 2, py[1] - 0.2, (x1 + x2) / 2, ys + 0.35)
        f.texte("Descend", (x1 + x2) / 2, ys - 0.22, 2.2)
        f.texte("Palier +3,06", (x1 + x2) / 2, 7.35, 2.0)
        f.texte("Escalier extérieur BA - garde-corps h = 1,00", x1 - 0.60, 4.00, 2.2, rot=90)
    # poteaux de l'escalier
    for p in D["poteaux_escalier"]:
        a = POT_A / 2
        pts = [(p["x"] - a, p["y"] - a), (p["x"] + a, p["y"] - a), (p["x"] + a, p["y"] + a), (p["x"] - a, p["y"] + a)]
        f.hachure_pts([pts], motif="SOLID", couleur=5, calque="POTEAUX")
        f.poly(pts, "POTEAUX")


def ligne_coupe(f, nom, axe, c, debut, fin, vers):
    """vers : +1 / -1 direction du regard (perpendiculaire à la ligne de coupe)."""
    L = 0.7
    if axe == "Y":
        for x0, x1 in ((debut, debut + L), (fin - L, fin)):
            f.ligne(x0, c, x1, c, "TEXTES", lineweight=70)
        f.ligne(debut + L, c, fin - L, c, "TEXTES", linetype="AXE_POINTILLE", ltscale=0.6)
        for x in (debut + 0.15, fin - 0.15):
            f.fleche(x, c, x, c + vers * 0.55, "TEXTES", 3.0)
            f.texte(nom, x + 0.3, c + vers * 0.45, 4.0)
    else:
        for y0, y1 in ((debut, debut + L), (fin - L, fin)):
            f.ligne(c, y0, c, y1, "TEXTES", lineweight=70)
        f.ligne(c, debut + L, c, fin - L, "TEXTES", linetype="AXE_POINTILLE", ltscale=0.6)
        for y in (debut + 0.15, fin - 0.15):
            f.fleche(c, y, c + vers * 0.55, y, "TEXTES", 3.0)
            f.texte(nom, c + vers * 0.45, y + 0.3, 4.0)


POSITIONS_ETIQ = {
    "RDC": {"WC / douche": (1.38, 0.64), "Cuisine": (1.35, 3.35), "Hall d'entrée": (4.0, 3.15),
            "Chambre parentale": (2.0, 4.95), "Salon": (8.1, 4.75), "Chambre 2": (7.5, 2.85),
            "Chambre 1": (10.45, 2.85)},
    "R+1": {"Chambre A": (1.30, 1.40), "Séjour + cuisine A": (4.55, 0.95), "Entrée A": (2.65, 4.95),
            "SDB / WC A": (0.88, 5.15), "Chambre B": (10.70, 1.40), "Séjour + cuisine B": (7.45, 0.95),
            "Entrée B": (9.35, 4.95), "SDB / WC B": (11.12, 5.15), "Couloir commun": (6.9, 7.22),
            "Courette": (11.0, 7.45)},
}


def etiquettes_pieces(f, niveau):
    for p in G.pieces(niveau):
        s = G.surface_piece(p, niveau)
        x, y = POSITIONS_ETIQ[niveau][p["nom"]]
        petit = s < 5.0
        nom = p["nom"]
        if nom == "Courette":
            f.texte("Courette", 11.66, 7.24, 1.6, rot=90)
            continue
        if petit and "/" in nom:
            a, b = nom.split(" / ")
            f.texte(a + " /", x, y + 0.40, 1.8)
            f.texte(b, x, y + 0.20, 1.8)
            f.texte(f"{fmt(s)} m²", x, y, 1.6)
        else:
            f.texte(nom, x, y + 0.14, 3.0 if not petit else 2.4)
            f.texte(f"S = {fmt(s)} m²", x, y - 0.18, 2.2)


def cotes_plan(f, niveau):
    # façade principale : ouvertures / axes / total
    ouv_av = [o for o in G.ouvertures(niveau) if o["mur"] in ("M1", "N1")]
    pts = [0, 12] + [o["debut"] for o in ouv_av] + [o["fin"] for o in ouv_av]
    f.chaine(pts, -0.75, "H")
    f.chaine([0] + list(G.AX.values()) + [12], -1.35, "H")
    f.cote((0, -1.95), (12, -1.95), (0, -1.95), 0)
    # façade gauche
    ouv_g = [o for o in G.ouvertures(niveau) if o["mur"] in ("M2", "N2")]
    pts = [0, 8] + [o["debut"] for o in ouv_g] + [o["fin"] for o in ouv_g]
    f.chaine(pts, -2.30, "V")
    f.chaine([0] + list(G.AY.values()) + [8], -2.90, "V")
    f.cote((-3.50, 0), (-3.50, 8), (-3.50, 0), 90)
    # arrière et droite (axes)
    f.chaine([0] + list(G.AX.values()) + [12], 8.75, "H")
    f.chaine([0] + list(G.AY.values()) + [8], 12.75, "V")


def cotes_interieures(f, niveau):
    if niveau == "RDC":
        for a, b in ((2.05, 5.925), (6.075, 8.925), (9.075, 11.80)):
            f.cote((a, 0.75), (b, 0.75), (a, 0.75))
        for a, b in ((0.20, 4.425), (4.575, 11.80)):
            f.cote((a, 6.55), (b, 6.55), (a, 6.55))
        f.cote((3.90, 4.075), (3.90, 7.80), (3.90, 4.075), 90)
        for a, b in ((0.20, 3.925), (4.075, 7.80)):
            f.cote((6.55, a), (6.55, b), (6.55, a), 90)
    else:
        for a, b in ((0.20, 2.925), (3.075, 5.90), (6.10, 8.925), (9.075, 11.80)):
            f.cote((a, 0.55), (b, 0.55), (a, 0.55))
        for a, b in ((1.95, 3.35), (8.65, 10.05)):
            f.cote((a, 4.40), (b, 4.40), (a, 4.40))
        for a, b in ((0.20, 3.925), (4.075, 6.525), (6.675, 7.80)):
            f.cote((5.70, a), (5.70, b), (5.70, a), 90)
        for xv in (1.85, 10.15):
            f.cote((xv, 0.20), (xv, 3.925), (xv, 0.20), 90)


def tableau_surfaces(f, x0, y0, niveau):
    k = f.k
    lst = G.tableau_surfaces()[niveau]
    lignes = [(n, s) for n, s, _, _ in lst]
    h = 0.42
    w1, w2 = 5.2, 1.9
    f.texte(f"TABLEAU DES SURFACES - {niveau}", x0, y0 + 0.35, 3.2, align=TA.MIDDLE_LEFT)
    y = y0
    f.rect(x0, y - h, x0 + w1 + w2, y, "TEXTES")
    f.texte("Pièce", x0 + 0.1, y - h / 2, 2.4, align=TA.MIDDLE_LEFT)
    f.texte("Surface (m²)", x0 + w1 + w2 / 2, y - h / 2, 2.4)
    y -= h
    tot = 0
    sous = {}
    for n, s in lignes:
        f.rect(x0, y - h, x0 + w1 + w2, y, "TEXTES")
        f.ligne(x0 + w1, y - h, x0 + w1, y + h, "TEXTES")
        f.texte(n, x0 + 0.1, y - h / 2, 2.2, align=TA.MIDDLE_LEFT)
        f.texte(fmt(s), x0 + w1 + w2 / 2, y - h / 2, 2.2)
        y -= h
        tot += s
    totaux = [("Total surfaces intérieures nettes", tot)]
    if niveau == "R+1":
        sa = sum(s for n, s, lg, _ in lst if lg == "A")
        sb = sum(s for n, s, lg, _ in lst if lg == "B")
        totaux = [("Appartement A (type F2)", sa), ("Appartement B (type F2)", sb),
                  ("Total R+1 (avec couloir et courette)", tot)]
    for n, s in totaux:
        f.rect(x0, y - h, x0 + w1 + w2, y, "TEXTES")
        f.ligne(x0 + w1, y - h, x0 + w1, y, "TEXTES")
        f.texte(n, x0 + 0.1, y - h / 2, 2.4, align=TA.MIDDLE_LEFT)
        f.texte(fmt(s), x0 + w1 + w2 / 2, y - h / 2, 2.4)
        y -= h
    f.texte("Emprise bâtie : 12,00 × 8,00 = 96,00 m² (hors escalier)", x0, y - 0.35, 2.2, align=TA.MIDDLE_LEFT)
    return y - 0.6


def legende_plan(f, x0, y0, lignes, titre="NOTES"):
    f.texte(titre, x0, y0, 3.0, align=TA.MIDDLE_LEFT)
    y = y0 - 0.45
    for l in lignes:
        f.texte(l, x0, y, 2.1, align=TA.MIDDLE_LEFT)
        y -= 0.36
    return y


# ============================================================ planches
def planche_plan(ox, oy, niveau, numero):
    titre = "PLAN DU REZ-DE-CHAUSSÉE" if niveau == "RDC" else "PLAN DE L'ÉTAGE (R+1) - 2 APPARTEMENTS F2"
    st = "Niveau fini ±0,00 - HSP 2,80" if niveau == "RDC" else "Niveau fini +3,06 - HSP 2,80"
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, titre, st)
    f = fc.decal(5.6, 6.2)
    dessiner_axes(f)
    dessiner_murs(f, niveau)
    dessiner_poteaux(f)
    for o in G.ouvertures(niveau):
        symbole_ouverture(f, o)
        etiquette_ouverture(f, o)
    escalier_plan(f, niveau)
    if niveau == "RDC":
        mobilier_rdc(f)
        x1, y1, x2, y2 = D["lanterneau"]["rect"]
        f.rect(x1, y1, x2, y2, "MENUISERIES", linetype="CACHE", ltscale=0.3)
        f.ligne(x1, y1, x2, y2, "MENUISERIES", linetype="CACHE", ltscale=0.3)
        f.ligne(x1, y2, x2, y1, "MENUISERIES", linetype="CACHE", ltscale=0.3)
        f.texte("Lanterneau LT au-dessus", (x1 + x2) / 2 - 0.1, y1 - 0.20, 1.8)
    else:
        mobilier_apt(f, False)
        mobilier_apt(f, True)
        f.texte("APPARTEMENT A", 4.55, 2.25, 2.6)
        f.texte("APPARTEMENT B", 7.45, 2.25, 2.6)
        x1, y1, x2, y2 = D["lanterneau"]["rect"]
        f.rect(x1, y1, x2, y2, "MENUISERIES")
        f.ligne(x1, y1, x2, y2, "MENUISERIES")
        f.ligne(x1, y2, x2, y1, "MENUISERIES")
        f.cercle(10.33, 7.62, 0.06, "MENUISERIES")
        f.texte("LT", (x1 + x2) / 2, (y1 + y2) / 2 + 0.12, 1.8)
    etiquettes_pieces(f, niveau)
    cotes_plan(f, niveau)
    cotes_interieures(f, niveau)
    ligne_coupe(f, "A", "Y", 5.50, -2.15, 12.45, +1)
    ligne_coupe(f, "B", "X", 5.00, -1.05, 9.25, -1)
    # nord / façades
    f.texte("FAÇADE PRINCIPALE", 6.0, -2.55, 3.0)
    f.texte("FAÇADE GAUCHE (disponible)", -4.05, 6.0, 2.6, rot=90)
    f.texte("MITOYEN - aucune ouverture", 9.0, 9.40, 2.6)
    f.texte("MITOYEN - aucune ouverture", 13.40, 4.0, 2.6, rot=90)
    # colonne de droite
    xr = 15.2
    y = tableau_surfaces(f, xr, 13.2, niveau)
    if niveau == "RDC":
        notes = ["Murs extérieurs : agglos creux 20 cm ; refends 15 cm ;",
                 "cloisons 10 cm. Poteaux BA 20×20 (repères : voir coffrage).",
                 "Chambres 1 et 2 réorganisées côte à côte (3 m × 4 m)",
                 "pour avoir une fenêtre chacune (À CONFIRMER).",
                 "Chambre 1 accessible depuis le salon.",
                 "Salon sans façade : porte vitrée PV 1,20 sur le hall",
                 "+ lanterneau ouvrant LT 1,00×1,00 dans la courette R+1",
                 "+ extracteur d'air (ventilation).",
                 "Cloison chambre parentale / salon placée à X = 4,50 pour",
                 "créer le passage hall / salon (À CONFIRMER).",
                 "Fenêtre cuisine F4 longeant l'escalier : verre imprimé."]
    else:
        notes = ["2 appartements F2 identiques (A et B en miroir) :",
                 "séjour + cuisine ouverte et chambre en façade principale,",
                 "entrée et SDB/WC côté arrière.",
                 "Accès par l'escalier extérieur (façade gauche), palier",
                 "+3,06 puis couloir commun (largeur utile 1,13 m).",
                 "SDB B ventilée sur courette ; SDB A sur façade gauche.",
                 "Cuisines : hotte à extraction + ventilation par le séjour.",
                 "Mur séparatif A/B : agglos 20 cm (acoustique).",
                 "Aucune ouverture sur les côtés mitoyens (arrière, droit).",
                 "Courette à ciel ouvert 1,63 × 1,13 : éclaire le salon RDC",
                 "par le lanterneau ; siphon EP + porte de service PS."]
    legende_plan(f, xr, y - 0.1, notes)
    return f


def planche_masse(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (420, 297), 100, numero, "PLAN DE MASSE ET D'IMPLANTATION",
                     "Limites de parcelle et voirie : hypothèses À CONFIRMER par le géomètre")
    f = fc.decal(12.0, 13.0)
    px1, py1, px2, py2 = D["parcelle_hypothese"]["rect"]
    # voisins
    f.hachure_pts([[(12.0, -2.0), (16.0, -2.0), (16.0, 11.5), (12.0, 11.5)]], motif="ANSI37", echelle=0.06)
    f.hachure_pts([[(-6.0, 8.0), (12.0, 8.0), (12.0, 11.5), (-6.0, 11.5)]], motif="ANSI37", echelle=0.06)
    f.texte("Construction voisine (mitoyenneté)", 14.0, 4.0, 2.5, rot=90)
    f.texte("Construction voisine (mitoyenneté)", 3.0, 9.8, 2.5)
    # parcelle
    f.rect(px1, py1, px2, py2, "VRD", linetype="CACHE", ltscale=1.5, lineweight=50)
    f.texte("Limite de parcelle supposée (À CONFIRMER)", px1 + 0.4, 3.0, 2.2, rot=90)
    # voie
    f.ligne(-6.0, -2.0, 12.0, -2.0, "VRD")
    f.ligne(-6.0, -7.5, 10.5, -7.5, "VRD")
    f.texte("VOIE DE DESSERTE (À CONFIRMER)", 3.0, -5.3, 4.0)
    # bâtiment
    f.hachure_pts([[(0, 0), (12, 0), (12, 8), (0, 8)]], motif="ANSI31", echelle=0.08)
    f.rect(0, 0, 12, 8, "MURS", lineweight=70)
    E = G.escalier()
    f.rect(E["x1"], E["y_depart"], E["x2"], 8.0, "MURS")
    for m in G.marches()[::3]:
        f.ligne(E["x1"], m[1], E["x2"], m[1], "MURS")
    f.texte("Escalier ext.", -0.6, 4.6, 2.0, rot=90)
    f.rect(10.10, 6.60, 12.0, 8.0, "MURS")
    f.texte("BÂTIMENT R+1", 6.0, 4.6, 4.5)
    f.texte("RDC : logement familial - R+1 : 2 appartements F2", 6.0, 3.6, 2.6)
    f.texte("Emprise : 96,00 m² - Plancher ±0,00 (NGF à fixer)", 6.0, 2.8, 2.6)
    f.texte("Toiture-terrasse acrotère +6,86", 6.0, 2.0, 2.6)
    # accès
    f.fleche(4.0, -1.8, 4.0, -0.05, "TEXTES", 4)
    f.texte("Entrée RDC", 4.0, -2.4 + 0.1, 2.2)
    f.fleche(-0.6, -1.8, -0.6, 1.5, "TEXTES", 4)
    f.texte("Accès étage", -1.6, -1.3, 2.2)
    # VRD
    f.rect(6.6, -1.75, 9.1, -0.45, "VRD")
    f.texte("Fosse septique", 7.85, -0.95, 1.8)
    f.texte("8 m³ (À CONFIRMER)", 7.85, -1.30, 1.6)
    f.cercle(10.6, -1.1, 0.6, "VRD")
    f.texte("Puisard", 10.6, -1.1, 1.6)
    f.ligne(9.1, -1.1, 10.0, -1.1, "VRD")
    for xr in (1.2, 5.2):
        f.rect(xr - 0.25, -0.75, xr + 0.25, -0.25, "VRD")
    f.poly([(1.2, -0.5), (5.2, -0.5), (6.6, -1.1)], "VRD", ferme=False)
    f.texte("Regards EU/EV + canalisation PVC DN110", 3.2, -1.15, 1.6)
    # cotes d'implantation
    f.cote((px1, -3.0), (0, -3.0), (px1, -3.0))
    f.cote((0, -3.0), (12, -3.0), (0, -3.0))
    f.cote((-4.2, py1), (-4.2, 0), (-4.2, py1), 90)
    f.cote((-4.2, 0), (-4.2, 8), (-4.2, 0), 90)
    # coordonnées des angles
    for (x, y, n) in ((0, 0, "A1"), (12, 0, "A2"), (12, 8, "A3"), (0, 8, "A4")):
        f.cercle(x, y, 0.12, "TEXTES")
        dx = -0.35 if x == 0 else 0.35
        dy = -0.35 if y == 0 else 0.35
        f.texte(n, x + dx, y + dy, 2.2)
    xt, yt = 18.5, 9.5
    f.texte("REPÈRES D'IMPLANTATION (repère local, m)", xt, yt, 2.6, align=TA.MIDDLE_LEFT)
    for i, (n, x, y) in enumerate((("A1", 0, 0), ("A2", 12, 0), ("A3", 12, 8), ("A4", 0, 8))):
        f.texte(f"{n} : X = {fmt(x)}  Y = {fmt(y)}", xt, yt - 0.7 - i * 0.55, 2.2, align=TA.MIDDLE_LEFT)
    f.texte("Rattachement au cadastre / NGF : par géomètre", xt, yt - 3.1, 2.2, align=TA.MIDDLE_LEFT)
    # nord
    xn, yn = 21.0, 1.5
    f.cercle(xn, yn, 1.0, "TEXTES")
    f.hachure_pts([[(xn, yn + 1.0), (xn - 0.35, yn - 0.6), (xn, yn - 0.2)]], motif="SOLID", calque="TEXTES")
    f.poly([(xn, yn + 1.0), (xn + 0.35, yn - 0.6), (xn, yn - 0.2)], "TEXTES")
    f.texte("N", xn, yn + 1.5, 4.0)
    f.texte("Orientation à confirmer", xn, yn - 1.4, 2.0)


# ---------------------------------------------------------------- fondations
def planche_fondations(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, "PLAN DES FONDATIONS",
                     "Semelles isolées + longrines + semelles filantes sous cloisons")
    f = fc.decal(5.6, 6.2)
    dessiner_axes(f)
    S = G.ST["semelles"]
    # longrines
    lo = []
    xs, ys = sorted(G.AX.values()), sorted(G.AY.values())
    for x in xs:
        lo.append(box(x - 0.1, ys[0] - 0.1, x + 0.1, ys[-1] + 0.1))
    for y in ys:
        lo.append(box(xs[0] - 0.1, y - 0.1, xs[-1] + 0.1, y + 0.1))
    lo.append(box(-1.2, 3.9, 0.2, 4.1))
    lo.append(box(-1.2, 7.8, 0.2, 8.0))
    lo.append(box(-1.2, 3.9, -1.0, 8.0))
    ul = unary_union(lo)
    f.hachure_geom(ul, motif="SOLID", couleur=253, calque="FONDATIONS")
    f.contour_geom(ul, "FONDATIONS")
    # semelles filantes sous cloisons RDC (hors files)
    sf = []
    for m in G.murs("RDC"):
        if G.poutre_sur_mur(m) is None:
            x1, y1, x2, y2 = m["rect"]
            if G.orientation(m) == "H":
                yc = (y1 + y2) / 2
                sf.append(box(x1, yc - 0.2, x2, yc + 0.2))
            else:
                xc = (x1 + x2) / 2
                sf.append(box(xc - 0.2, y1, xc + 0.2, y2))
    usf = unary_union(sf).difference(ul)
    f.contour_geom(usf, "FONDATIONS", linetype="CACHE", ltscale=0.3)
    # semelles isolées
    for p in list(G.poteaux()) + D["poteaux_escalier"]:
        x1, y1, x2, y2 = G.rect_semelle(p)
        f.rect(x1, y1, x2, y2, "FONDATIONS", lineweight=50)
        for (cx, cy, px, py) in ((x1, y1, -0.1, -0.1), (x2, y1, 0.1, -0.1), (x1, y2, -0.1, 0.1), (x2, y2, 0.1, 0.1)):
            f.ligne(cx, cy, p["x"] + px, p["y"] + py, "FONDATIONS")
        lab = p["semelle"] + (" exc." if G.est_excentree(p) else "")
        if p["y"] > 7:
            f.texte(lab, x2 + 0.05 if x2 < 11.9 else x1 - 0.05, y1 + 0.12, 2.2,
                    align=TA.MIDDLE_LEFT if x2 < 11.9 else TA.MIDDLE_RIGHT)
        elif p["y"] < 1:
            f.texte(lab, x2 + 0.05 if x2 < 11.9 else x1 - 0.05, y2 - 0.12, 2.2,
                    align=TA.MIDDLE_LEFT if x2 < 11.9 else TA.MIDDLE_RIGHT)
        else:
            f.texte(lab, x2 + 0.05 if x2 < 11.9 else x1 - 0.05, y1 + 0.12, 2.2,
                    align=TA.MIDDLE_LEFT if x2 < 11.9 else TA.MIDDLE_RIGHT)
    dessiner_poteaux(f, avec_noms=False, escalier=True)
    # massif de départ de l'escalier
    E = G.escalier()
    f.rect(E["x1"], E["y_depart"] - 0.30, E["x2"], E["y_depart"] + 0.25, "FONDATIONS", lineweight=50)
    f.texte("Massif de départ", -2.1, 1.55, 1.8, rot=90)
    # repères
    for (x, y, t, r) in ((1.5, 0.1, "L1", 0), (4.5, 4.0, "L1", 0), (7.5, 7.9, "L1", 0), (3.0, 2.0, "L1", 90),
                          (9.0, 6.0, "L1", 90), (-1.1, 5.4, "L2", 90)):
        if r == 0:
            f.texte(t, x, y + 0.25, 2.4)
        else:
            f.texte(t, x - 0.25, y, 2.4, rot=90)
    f.texte("SF1", 2.32, 1.0, 2.2, rot=90)
    f.texte("SF1", 1.0, 1.75, 2.2)
    f.texte("SF1", 4.78, 6.0, 2.2, rot=90)
    f.chaine([0] + list(G.AX.values()) + [12], -1.35, "H")
    f.cote((0, -1.95), (12, -1.95), (0, -1.95), 0)
    f.chaine([0] + list(G.AY.values()) + [8], -2.55, "V")
    f.chaine([-1.2, -1.0, 0.0], -0.75, "H")
    # cotes de quelques semelles
    for p in (G.poteaux()[6], G.poteaux()[1], G.poteaux()[0], G.poteaux()[14]):
        x1, y1, x2, y2 = G.rect_semelle(p)
        if y2 > 7.9:
            f.cote((x1, y1), (x2, y1), (x1, y1 - 0.3))
        else:
            f.cote((x1, y2), (x2, y2), (x1, y2 + 0.3))
    # tableau des semelles
    xr, yr = 15.2, 13.2
    f.texte("TABLEAU DES FONDATIONS (prédimensionnement)", xr, yr + 0.35, 3.2, align=TA.MIDDLE_LEFT)
    cols = [("Repère", 1.1), ("Dimensions (m)", 2.4), ("Nb", 0.7), ("Ferraillage indicatif", 3.6)]
    nb = {}
    for p in list(G.poteaux()) + D["poteaux_escalier"]:
        nb[p["semelle"]] = nb.get(p["semelle"], 0) + 1
    fer = {"S1": "HA12 e=15 (2 sens)", "S2": "HA12 e=15 (2 sens)", "S3": "HA12 e=15 (2 sens)",
           "S4": "HA10 e=15 (2 sens)"}
    rows = [[c for c, _ in cols]]
    for k_, v in S.items():
        rows.append([k_, f"{fmt(v['B'])}×{fmt(v['B'])}×{fmt(v['h'])}", str(nb.get(k_, 0)), fer[k_]])
    rows.append(["L1", "0,20×0,40 (b×h)", "-", "3HA12 inf + 3HA12 sup, cad. HA6 e=20"])
    rows.append(["L2", "0,20×0,40 escalier", "-", "idem L1"])
    rows.append(["SF1", "0,40×0,25 (b×h)", "-", "4HA10 + épingles HA6 e=25"])
    y = yr
    h = 0.42
    for r in rows:
        x = xr
        for (c, w), val in zip(cols, r):
            f.rect(x, y - h, x + w, y, "TEXTES")
            f.texte(val, x + 0.08, y - h / 2, 2.0, align=TA.MIDDLE_LEFT)
            x += w
        y -= h
    notes = ["Contrainte admissible du sol supposée : 0,15 MPa (1,5 bar)",
             "- À CONFIRMER PAR ÉTUDE DE SOL (G1/G2) -",
             "Fond de fouille : -1,20 (≥ 1,00 m sous TN -0,20), ancrage",
             "dans le bon sol ; purge des poches de remblai.",
             "Béton de propreté dosé 150 kg/m³ ép. 5 cm.",
             "Béton de fondation dosé 350 kg/m³ (CEM résistant aux",
             "sulfates conseillé - sol salin), enrobage 5 cm.",
             "Dessus longrines -0,10 ; dessous -0,50.",
             "Hérisson 20 cm + film polyane + dallage BA 10 cm (TS).",
             "Traitement anti-termites du fond de forme.",
             "S4 / L2 : fondations des poteaux PE de l'escalier.",
             "Côtés mitoyens (files 5 et C) : semelles EXCENTRÉES (exc.),",
             "nu aligné sur la limite ; longrines L1 = longrines de",
             "redressement (moment d'excentrement) - À VÉRIFIER PAR BE.",
             "Semelles filantes SF1 (pointillés) sous cloisons RDC."]
    legende_plan(f, xr, y - 0.5, notes)


# ---------------------------------------------------------------- coffrage
def planche_coffrage(ox, oy, numero, niveau_plancher):
    if niveau_plancher == "RDC":
        titre = "COFFRAGE DU PLANCHER HAUT RDC"
        st = "Dessus dalle +3,00 - plancher corps creux 16+4"
    else:
        titre = "COFFRAGE DU PLANCHER HAUT R+1 (TERRASSE)"
        st = "Dessus dalle +6,06 - plancher corps creux 16+4"
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, titre, st)
    f = fc.decal(5.6, 6.2)
    dessiner_axes(f)
    pt = G.poutres_niveau("terrasse" if niveau_plancher != "RDC" else "RDC")
    polys = []
    for (rep, x1, y1, x2, y2, b, h, L, nom) in pt:
        if x1 == x2:
            polys.append(box(x1 - b / 2, y1 - 0.1, x2 + b / 2, y2 + 0.1))
        else:
            polys.append(box(x1 - 0.1, y1 - b / 2, x2 + 0.1, y2 + b / 2))
    if niveau_plancher == "RDC":
        # poutres de l'escalier (palier)
        for (x1, y1, x2, y2) in ((-1.2, 3.9, 0.0, 4.1), (-1.2, 6.5, 0.0, 6.7), (-1.2, 7.8, 0.0, 8.0), (-1.2, 6.5, -1.0, 8.0)):
            polys.append(box(x1, y1, x2, y2))
    up = unary_union(polys)
    f.contour_geom(up, "POUTRES")
    # étiquettes poutres
    for (rep, x1, y1, x2, y2, b, h, L, nom) in pt:
        lab = f"{rep} ({int(b*100)}×{int(h*100)})"
        if x1 == x2:
            f.texte(lab, x1 - 0.22, 2.0 if x1 < 11 else 2.0, 2.0, rot=90)
        else:
            if rep.startswith("Pc"):
                f.texte(lab, 10.5, y1 - 0.25, 1.8)
            else:
                f.texte(lab, 1.55, y1 + 0.22 if y1 < 7 else y1 - 0.25, 2.0)
    if niveau_plancher != "RDC":
        f.texte("Pc2", 10.35, 7.25, 1.6, rot=90)
    dessiner_poteaux(f, avec_noms=True, escalier=(niveau_plancher == "RDC"))
    # panneaux et sens de portée des hourdis
    xs, ys = sorted(G.AX.values()), sorted(G.AY.values())
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if i == 3 and j == 1:
                cy = 5.3
            lg = (xs[i + 1] - xs[i]) / 2 - 0.35
            f.ligne(cx - lg, cy, cx + lg, cy, "POUTRES")
            f.fleche(cx, cy, cx - lg, cy, "POUTRES", 2.0)
            f.fleche(cx, cy, cx + lg, cy, "POUTRES", 2.0)
            f.texte("16+4", cx, cy + 0.22, 2.2)
            f.texte(f"Portée {fmt(xs[i+1]-xs[i]-0.2)}", cx, cy - 0.22, 1.8)
    if niveau_plancher == "RDC":
        x1, y1, x2, y2 = D["lanterneau"]["rect"]
        f.rect(x1, y1, x2, y2, "POUTRES")
        f.ligne(x1, y1, x2, y2, "POUTRES")
        f.ligne(x1, y2, x2, y1, "POUTRES")
        f.texte("Trémie lanterneau", (x1 + x2) / 2, y1 - 0.2, 1.8)
        f.texte("1,00×1,00 + chevêtres", (x1 + x2) / 2, y1 - 0.45, 1.8)
        # palier escalier
        f.rect(-1.2, 6.7, 0.0, 8.0, "POUTRES")
        f.texte("Dalle pleine", -0.6, 7.45, 1.6)
        f.texte("ép. 15", -0.6, 7.2, 1.6)
        f.texte("Pe1", -0.6, 4.3, 1.8)
        f.texte("Pe (20×30)", -1.65, 6.9, 1.8, rot=90)
        E = G.escalier()
        f.rect(E["x1"], E["y_depart"], E["x2"], 6.7, "POUTRES", linetype="CACHE", ltscale=0.3)
        f.texte("Paillasse ép. 15", -0.6, 2.9, 1.6, rot=90)
        notes = ["Plancher à corps creux 16+4 (hourdis 16 + table 4 cm,",
                 "treillis soudé), poutrelles BA précontraintes ou coulées.",
                 "Portée des poutrelles suivant X (≤ 2,80 m).",
                 "Pt1 : poutres porteuses suivant Y (20×40) ;",
                 "Pt2 : poutres/chaînages suivant X (20×35).",
                 "Poteaux P1 à P15 : 20×20 - 4HA12, cad. HA6 e=15.",
                 "Poutrelles doublées sous les cloisons R+1 parallèles",
                 "aux poutrelles (mur du couloir Y = 6,60).",
                 "Palier escalier : dalle pleine 15 cm sur poutres Pe",
                 "(20×30) et poteaux PE1 à PE3 - joint avec le bâtiment.",
                 "Béton dosé 350 kg/m³ - enrobage 3 cm (4 cm en façade).",
                 "Prédimensionnement à vérifier par un bureau d'études."]
    else:
        f.hachure_pts([[(10.2, 6.7), (11.8, 6.7), (11.8, 7.8), (10.2, 7.8)]], motif="ANSI37", echelle=0.03)
        f.texte("Vide courette", 11.0, 7.25, 1.8)
        # acrotère
        f.rect(0.0, 0.0, 12.0, 8.0, "POUTRES")
        f.rect(0.15, 0.15, 11.85, 7.85, "POUTRES", linetype="CACHE", ltscale=0.3)
        notes = ["Plancher terrasse à corps creux 16+4.",
                 "Portée des poutrelles suivant X (≤ 2,80 m).",
                 "Chevêtres Pc1 / Pc2 (20×35) autour de la courette.",
                 "Acrotère BA 15 cm, h = 0,80 au-dessus de la dalle,",
                 "sur tout le périmètre et autour de la courette.",
                 "Réservoirs d'eau 3 × 1 000 L posés au droit des",
                 "poteaux P7, P8, P9 (charge à vérifier).",
                 "Poteaux R+1 identiques au RDC (20×20 - 4HA12).",
                 "Béton dosé 350 kg/m³ - enrobage 3 cm (4 cm en façade).",
                 "Prédimensionnement à vérifier par un bureau d'études."]
    f.chaine([0] + list(G.AX.values()) + [12], -1.35, "H")
    f.chaine([0] + list(G.AY.values()) + [8], -2.55, "V")
    legende_plan(f, 15.2, 13.2, notes)


# ---------------------------------------------------------------- toiture
def planche_toiture(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, "PLAN DE TOITURE-TERRASSE",
                     "Terrasse non accessible (accès technique) - pentes 1,5 %")
    f = fc.decal(5.6, 6.2)
    dessiner_axes(f)
    ext = box(0, 0, 12, 8)
    cour = box(10.10, 6.60, 12.0, 8.0)
    acro1 = ext.difference(box(0.15, 0.15, 11.85, 7.85))
    acro2 = box(10.025, 6.525, 11.85, 6.675).union(box(10.025, 6.675, 10.175, 7.85))
    for acro in (acro1, acro2):
        f.hachure_geom(acro, motif="SOLID", couleur=253)
    f.contour_geom(acro1.union(acro2), "MURS")
    f.texte("Acrotère BA ép. 15 - arase +6,86", 6.0, 0.42, 2.0)
    # courette
    f.texte("COURETTE (vide)", 11.0, 7.25, 1.8)
    x1, y1, x2, y2 = D["lanterneau"]["rect"]
    f.rect(x1, y1, x2, y2, "MENUISERIES", linetype="CACHE", ltscale=0.3)
    # ligne de partage des eaux et pentes
    f.ligne(6.0, 0.15, 6.0, 6.525, "TEXTES", linetype="CACHE", ltscale=0.5)
    f.ligne(6.0, 6.525, 6.0, 7.85, "TEXTES", linetype="CACHE", ltscale=0.5)
    f.texte("Ligne de faîte (partage des eaux)", 6.25, 2.3, 1.8, rot=90)
    for xe in (3.0, 9.0):
        f.cercle(xe, 0.35, 0.12, "VRD")
        f.texte("EP DN100", xe, 0.75, 1.8)
        f.texte("+ trop-plein", xe, 1.0, 1.6)
        for (xa, ya) in ((xe - 2.2, 6.6), (xe + 2.2, 6.6), (xe, 6.9)):
            if xe == 9.0 and xa > 10:
                ya = 5.8
            f.fleche(xa, ya, xe + (xa - xe) * 0.15, 1.35, "TEXTES", 2.5)
        f.texte("Pente 1,5 %", xe + 0.45, 3.6, 2.2, rot=90)
    f.cercle(10.33, 7.62, 0.08, "VRD")
    f.texte("Siphon EP DN75 (en gaine)", 9.0, 7.45, 1.6)
    f.ligne(9.75, 7.5, 10.25, 7.6, "TEXTES")
    # réservoirs
    for xr in (3.0, 6.0, 9.0):
        f.cercle(xr, 4.0, 0.55, "MOBILIER")
        f.rect(xr - 0.65, 3.35, xr + 0.65, 4.65, "MOBILIER", linetype="CACHE", ltscale=0.3)
    f.texte("Réservoirs PEHD 1 000 L sur socles (×3)", 4.5, 4.85, 1.8)
    # escalier vu
    E = G.escalier()
    f.rect(E["x1"], E["y_depart"], E["x2"], 8.0, "MURS")
    for m in G.marches():
        f.ligne(E["x1"], m[1], E["x2"], m[1], "MURS")
    f.texte("Escalier + palier +3,06 (vus)", -1.65, 4.6, 1.8, rot=90)
    f.texte("Accès technique", -0.6, 7.55, 1.5)
    f.texte("(échelle)", -0.6, 7.3, 1.5)
    f.chaine([0, 3.0, 6.0, 9.0, 12], -0.75, "H")
    f.cote((0, -1.35), (12, -1.35), (0, -1.35))
    f.cote((-2.55, 0), (-2.55, 8), (-2.55, 0), 90)
    notes = ["Complexe de toiture (de bas en haut) :",
             "- dalle 16+4 (+6,06) ;",
             "- forme de pente en béton 1,5 % (ép. 4 à 12 cm) ;",
             "- enduit d'imprégnation à froid (EIF) ;",
             "- étanchéité bicouche bitume élastomère SBS ;",
             "- protection lourde : gravillons roulés 4 cm ;",
             "- relevés d'étanchéité h ≥ 0,15 + bande solin et",
             "  couvertine / goutte d'eau en tête d'acrotère.",
             "Évacuation : 2 descentes EP DN100 en façade principale",
             "+ trop-pleins ; courette : siphon + EP DN75 en gaine.",
             "Toiture non accessible : circulation limitée à",
             "l'entretien (réservoirs, EP) - accès par échelle.",
             "Charge des réservoirs pleins à vérifier (BE)."]
    legende_plan(f, 15.2, 13.2, notes)


# ---------------------------------------------------------------- coupes
def segments_coupe(niveau, axe, c):
    """Murs coupés : liste (u1, u2, z_bas, z_haut, ouverture ou None, ext, retombee)."""
    res = []
    for m in G.murs(niveau):
        x1, y1, x2, y2 = m["rect"]
        ori = G.orientation(m)
        if axe == "Y" and ori == "V" and y1 <= c <= y2:
            u1, u2 = x1, x2
        elif axe == "X" and ori == "H" and x1 <= c <= x2:
            u1, u2 = y1, y2
        else:
            continue
        ret = G.poutre_sur_mur(m)
        if niveau == "RDC":
            zb = NIV["dessus_longrine"] if ret else 0.0
            zh = NIV["dessus_dalle_PH_RDC"] - (ret if ret else NIV["ep_plancher"])
            zsol = 0.0
        else:
            zb = NIV["dessus_dalle_PH_RDC"]
            zh = NIV["dessus_dalle_terrasse"] - (ret if ret else NIV["ep_plancher"])
            zsol = NIV["sol_fini_R1"]
        ouv = None
        for o in G.ouvertures(niveau):
            if o["mur"] == m["id"] and o["debut"] <= c <= o["fin"]:
                ouv = o
        res.append((u1, u2, zb, zh, ouv, zsol, m))
    return res


def dessiner_coupe(f, axe, c, Lu, titre_pieces):
    """Lu = longueur du bâtiment suivant u (12 ou 8)."""
    ys_ax = sorted(G.AY.values()) if axe == "X" else sorted(G.AX.values())
    zN = [NIV["dessus_dalle_PH_RDC"], NIV["dessus_dalle_terrasse"]]
    # terrain
    umin = -2.0 if axe == "Y" else -1.2
    f.hachure_pts([[(umin, -1.45), (Lu + 1.2, -1.45), (Lu + 1.2, -0.30), (umin, -0.30)]], motif="EARTH",
                  echelle=0.05, couleur=9)
    f.ligne(umin, NIV["TN"], Lu + 1.2, NIV["TN"], "TEXTES", lineweight=50)
    # hérisson + dallage
    f.hachure_pts([[(0.2, -0.30), (Lu - 0.2, -0.30), (Lu - 0.2, -0.10), (0.2, -0.10)]], motif="GRAVEL",
                  echelle=0.03, couleur=8)
    f.rect(0.2, -0.30, Lu - 0.2, -0.10, "FONDATIONS")
    beton = [box(0.0, -0.10, Lu, 0.0)]
    # longrines
    for a in ys_ax:
        beton.append(box(a - 0.1, -0.50, a + 0.1, -0.10))
    if axe == "Y" and 3.9 <= c <= 8.0:
        beton.append(box(-1.2, -0.50, -1.0, -0.10))
    # semelles filantes (cloisons RDC hors files)
    maco = []
    for (u1, u2, zb, zh, ouv, zsol, m) in segments_coupe("RDC", axe, c):
        if G.poutre_sur_mur(m) is None:
            uc = (u1 + u2) / 2
            beton.append(box(uc - 0.2, -0.55, uc + 0.2, -0.30))
            maco.append(box(u1, -0.30, u2, -0.10))
    # planchers et poutres
    for zt in zN:
        plancher = box(0.0, zt - NIV["ep_plancher"], Lu, zt)
        if zt > 5 and axe == "Y" and 6.6 <= c <= 8.0:
            plancher = plancher.difference(box(10.1, zt - 1, 12.0, zt + 1))
        beton.append(plancher)
        h = G.ST["poutre_Pt1"]["h"] if axe == "Y" else G.ST["poutre_Pt2"]["h"]
        for a in ys_ax:
            beton.append(box(a - 0.1, zt - h, a + 0.1, zt))
    # acrotère
    zt = zN[1]
    beton.append(box(0.0, zt, 0.15, NIV["acrotere_haut"]))
    beton.append(box(Lu - 0.15, zt, Lu, NIV["acrotere_haut"]))
    # murs coupés
    vitrages = []
    for niv in ("RDC", "R+1"):
        for (u1, u2, zb, zh, ouv, zsol, m) in segments_coupe(niv, axe, c):
            if ouv is None:
                maco.append(box(u1, zb, u2, zh))
            else:
                z1 = zb if G.est_porte(ouv) else zsol + ouv["allege"]
                z2 = zsol + ouv["allege"] + ouv["h"]
                if z1 - zb > 0.01:
                    maco.append(box(u1, zb, u2, z1))
                zl = min(z2 + 0.20, zh)
                beton.append(box(u1, z2, u2, zl))  # linteau
                if zh - zl > 0.01:
                    maco.append(box(u1, zl, u2, zh))
                vitrages.append((u1, u2, z1, z2, G.est_porte(ouv)))
    ub = unary_union(beton)
    um = unary_union(maco).difference(ub)
    f.hachure_geom(ub, motif="SOLID", couleur=252)
    f.contour_geom(ub, "MURS")
    f.hachure_geom(um, motif="ANSI31", echelle=0.018)
    f.contour_geom(um, "MURS")
    for (u1, u2, z1, z2, porte) in vitrages:
        um_ = (u1 + u2) / 2
        if porte:
            f.ligne(u1 + 0.03, z1, u1 + 0.03, z2, "MENUISERIES")
        else:
            for d in (-0.02, 0.02):
                f.ligne(um_ + d, z1, um_ + d, z2, "MENUISERIES")
            f.ligne(u1, z1, u2, z1, "MENUISERIES")
    # forme de pente + étanchéité + relevés
    f.rect(0.15, zt, Lu - 0.15, zt + 0.10, "TEXTES")
    f.hachure_pts([[(0.15, zt), (Lu - 0.15, zt), (Lu - 0.15, zt + 0.10), (0.15, zt + 0.10)]], motif="AR-CONC",
                  echelle=0.004, couleur=8)
    f.poly([(0.15, zt + 0.32), (0.15, zt + 0.12), (Lu - 0.15, zt + 0.12), (Lu - 0.15, zt + 0.32)], "TEXTES",
           ferme=False, lineweight=50)
    # couvertines
    for u in (0.0, Lu - 0.15):
        f.rect(u - 0.03, NIV["acrotere_haut"], u + 0.18, NIV["acrotere_haut"] + 0.03, "MENUISERIES")
    # semelles vues au-delà (cachées)
    S = G.ST["semelles"]
    fond = NIV["fond_fouille"] + NIV["ep_beton_proprete"]
    for p in G.poteaux():
        if axe == "Y" and abs(p["y"] - 7.9) < 0.01:
            u = p["x"]
        elif axe == "X" and abs(p["x"] - 3.0) < 0.01:
            u = p["y"]
        else:
            continue
        sm = S[p["semelle"]]
        rx1, ry1, rx2, ry2 = G.rect_semelle(p)
        ua, ub = (rx1, rx2) if axe == "Y" else (ry1, ry2)
        f.rect(ua, fond, ub, fond + sm["h"], "FONDATIONS", linetype="CACHE", ltscale=0.2)
        f.rect(ua - 0.05, fond - 0.05, ub + 0.05, fond, "FONDATIONS", linetype="CACHE", ltscale=0.2)
        f.rect(u - 0.1, fond + sm["h"], u + 0.1, -0.50, "FONDATIONS", linetype="CACHE", ltscale=0.2)
    # niveaux
    xn = umin - 0.5
    for z, t in ((NIV["fond_fouille"], "-1,20 fond de fouille"), (NIV["TN"], "-0,20 TN"), (0.0, "±0,00 (NGF à fixer)"),
                 (NIV["sol_fini_R1"], "+3,06 sol fini R+1"), (NIV["dessus_dalle_terrasse"], "+6,06 dalle terrasse"),
                 (NIV["acrotere_haut"], "+6,86 acrotère")):
        f.niveau(xn, z, t, cote_gauche=True)
    # HSP
    uh = titre_pieces[0][0] + 0.9
    f.cote((uh, 0.0), (uh, 2.80), (uh, 0.0), 90)
    f.cote((uh, 3.06), (uh, 5.86), (uh, 3.06), 90)
    f.texte("HSP", uh + 0.25, 1.4, 1.8, rot=90)
    f.texte("HSP", uh + 0.25, 4.46, 1.8, rot=90)
    # chaîne verticale de droite
    f.chaine([NIV["fond_fouille"], NIV["TN"], 0.0, 3.0, 3.06, 6.06, NIV["acrotere_haut"]], Lu + 0.9, "V")
    f.chaine([0.0] + ys_ax + [Lu], -1.95, "H")
    for (u, z, t) in titre_pieces:
        f.texte(t, u, z, 2.6)


def planche_coupe_AA(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, "COUPE A-A (TRANSVERSALE, PAR L'ESCALIER)",
                     "Coupe au droit de Y = 5,50 - vue vers le mur mitoyen arrière")
    f = fc.decal(6.5, 8.0)
    pieces = [(2.3, 1.6, "Chambre parentale"), (8.0, 1.6, "Salon"), (0.95, 4.2, "SDB A"), (2.65, 4.2, "Entrée A"),
              (4.6, 4.2, "Cuisine A"), (7.3, 4.2, "Cuisine B"), (9.35, 4.2, "Entrée B"), (11.0, 4.2, "SDB B")]
    dessiner_coupe(f, "Y", 5.50, 12.0, pieces)
    # escalier coupé (marche 14)
    E = G.escalier()
    c = 5.50
    m = [mm for mm in G.marches() if mm[0] <= c <= mm[1]][0]
    alpha = math.atan2(E["hauteur_marche"], E["giron"])
    z_nez = E["niveau_depart"] + (c - E["y_depart"]) / E["giron"] * E["hauteur_marche"]
    z_sous = z_nez - E["hauteur_marche"] - E["ep_paillasse"] / math.cos(alpha)
    pts = [(E["x1"], z_sous), (E["x2"], z_sous), (E["x2"], m[2]), (E["x1"], m[2])]
    f.hachure_pts([pts], motif="SOLID", couleur=252)
    f.poly(pts, "MURS")
    # palier vu + poteaux PE vus
    f.rect(E["x1"], NIV["sol_fini_R1"] - 0.15, E["x2"], NIV["sol_fini_R1"], "MURS", lineweight=18)
    f.rect(E["x1"], NIV["sol_fini_R1"] - 0.30, E["x1"] + 0.2, NIV["sol_fini_R1"] - 0.15, "MURS", lineweight=18)
    f.rect(E["x1"], NIV["TN"], E["x1"] + 0.2, NIV["sol_fini_R1"] - 0.30, "POTEAUX", lineweight=18)
    # garde-corps
    for zz, zt in ((m[2], m[2] + 1.0), (NIV["sol_fini_R1"], NIV["sol_fini_R1"] + 1.0)):
        f.ligne(E["x1"] + 0.03, zz, E["x1"] + 0.03, zt, "MENUISERIES")
    f.ligne(E["x1"] - 0.02, m[2] + 1.0, E["x1"] + 0.08, m[2] + 1.0, "MENUISERIES")
    f.poly([(E["x1"] + 0.03, NIV["sol_fini_R1"] + 1.0), (E["x2"], NIV["sol_fini_R1"] + 1.0)], "MENUISERIES",
           ferme=False)
    f.texte("Escalier", -0.6, 1.1, 2.0)
    f.texte("coupé", -0.6, 0.8, 2.0)
    f.texte("Garde-corps h 1,00", -1.75, 3.6, 1.8, rot=90)
    f.texte("Palier +3,06 (vu)", -0.6, 3.25 + 0.0, 1.6)
    # lanterneau / notes
    notes = ["Plancher bas : dallage BA 10 cm sur hérisson 20 cm + polyane.",
             "Planchers : corps creux 16+4 (épaisseur 20 cm) - poutres Pt1 20×40 coupées.",
             "Toiture : forme de pente 1,5 %, étanchéité bicouche, protection gravillons,",
             "relevés sous couvertine ; acrotère BA 15 cm h = 0,80.",
             "Fondations : longrines L1 20×40 coupées ; semelles de la file C vues (pointillés).",
             "Hauteur d'étage 3,06 m (À CONFIRMER) - escalier 19 CM de 16,9 cm / giron 28 cm."]
    legende_plan(fc, 20.4, 19.0, notes, "NOTES")


def planche_coupe_BB(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, "COUPE B-B (LONGITUDINALE)",
                     "Coupe au droit de X = 5,00 - hall / salon et séjour A / couloir")
    f = fc.decal(7.5, 8.0)
    pieces = [(2.0, 1.6, "Hall d'entrée"), (6.0, 1.6, "Salon"), (2.0, 4.6, "Séjour A"), (5.2, 4.6, "Cuisine A"),
              (7.25, 4.4, "Couloir")]
    dessiner_coupe(f, "X", 5.00, 8.0, pieces)
    f.texte("PV 1,20 (vitrée)", 4.0, 2.45, 1.8)
    f.texte("Façade principale", 0.1, -2.6, 2.4)
    f.texte("Mitoyen arrière", 7.9, -2.6, 2.4)
    notes = ["Coupe passant par la fenêtre du hall (F3), la porte vitrée PV hall / salon,",
             "la fenêtre du séjour A (F2) et le couloir commun du R+1.",
             "Poutres Pt2 (20×35) coupées en files A, B et C ; semelles de la file 2 vues.",
             "L'escalier extérieur est situé derrière la façade gauche (non visible)."]
    legende_plan(fc, 18.5, 19.0, notes, "NOTES")


# ---------------------------------------------------------------- façades
def dessiner_ouv_facade(f, u1, u2, z1, z2, porte):
    f.rect(u1, z1, u2, z2, "MENUISERIES", lineweight=35)
    e = 0.05
    f.rect(u1 + e, z1 + e if not porte else z1, u2 - e, z2 - e, "MENUISERIES")
    if porte:
        f.cercle(u2 - 0.12, (z1 + z2) / 2, 0.025, "MENUISERIES")
    else:
        um = (u1 + u2) / 2
        f.ligne(um, z1 + e, um, z2 - e, "MENUISERIES")
        # appui
        f.rect(u1 - 0.05, z1 - 0.05, u2 + 0.05, z1, "MENUISERIES")


def facade_base(f, Lu, umin, umax):
    f.ligne(umin, NIV["TN"], umax, NIV["TN"], "TEXTES", lineweight=70)
    f.rect(0, NIV["TN"], Lu, NIV["acrotere_haut"], "MURS", lineweight=50)
    for z in (2.65, 3.00, 5.66, 6.06):
        f.ligne(0, z, Lu, z, "MURS", lineweight=13)
    f.ligne(0, 0.30, Lu, 0.30, "MURS", lineweight=13)
    f.rect(-0.03, NIV["acrotere_haut"], Lu + 0.03, NIV["acrotere_haut"] + 0.04, "MURS", lineweight=13)
    xn = umin - 0.2
    for z, t in ((NIV["TN"], "-0,20 TN"), (0.0, "±0,00"), (NIV["sol_fini_R1"], "+3,06"),
                 (NIV["dessus_dalle_terrasse"], "+6,06"), (NIV["acrotere_haut"], "+6,86")):
        f.niveau(xn, z, t, cote_gauche=True)


def planche_facade_principale(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, "FAÇADE PRINCIPALE", "Vue depuis la voie (Y = 0)")
    f = fc.decal(6.5, 8.0)
    facade_base(f, 12.0, -2.6, 13.0)
    for o in G.ouvertures():
        if o["mur"] in ("M1", "N1"):
            zs = 0.0 if o["niveau"] == "RDC" else NIV["sol_fini_R1"]
            dessiner_ouv_facade(f, o["debut"], o["fin"], zs + o["allege"], zs + o["allege"] + o["h"], G.est_porte(o))
            f.texte(o["repere"], (o["debut"] + o["fin"]) / 2, zs + o["allege"] + o["h"] + 0.18, 2.0)
    # descentes EP
    for xe in (3.0, 9.0):
        f.rect(xe - 0.05, NIV["TN"] + 0.1, xe + 0.05, 6.06, "VRD")
        f.texte("EP DN100", xe + 0.22, 6.35, 1.6)
    # escalier vu de face
    E = G.escalier()
    for i in range(1, E["n_contremarches"] + 1):
        z = E["niveau_depart"] + i * E["hauteur_marche"]
        f.ligne(E["x1"], z, E["x2"], z, "MURS", lineweight=13)
    f.rect(E["x1"], E["niveau_depart"], E["x2"], NIV["sol_fini_R1"], "MURS", lineweight=25)
    f.rect(E["x1"], NIV["TN"], E["x1"] + 0.2, NIV["sol_fini_R1"] - 0.30, "POTEAUX", lineweight=25)
    f.poly([(E["x1"] + 0.02, 0.85), (E["x1"] + 0.02, NIV["sol_fini_R1"] + 1.0), (E["x2"], NIV["sol_fini_R1"] + 1.0)],
           "MENUISERIES", ferme=False, lineweight=35)
    f.texte("Escalier ext.", -0.6, -0.6, 2.0)
    f.chaine([0, 12] + [o["debut"] for o in G.ouvertures("RDC") if o["mur"] == "M1"] +
             [o["fin"] for o in G.ouvertures("RDC") if o["mur"] == "M1"], -0.9, "H")
    f.chaine([-1.2, 0, 12], -1.5, "H")
    f.chaine([NIV["TN"], 0.0, 1.0, 2.2, 3.06, 4.06, 5.26, 6.06, NIV["acrotere_haut"]], 13.0, "V")
    notes = ["Finitions : enduit ciment 2 couches + peinture acrylique façade (teinte claire",
             "à choisir) ; soubassement h 0,50 enduit taloché ; couvertine d'acrotère.",
             "Menuiseries aluminium + grilles de défense ; portes métalliques peintes.",
             "Descentes EP DN100 PVC en façade, protégées en pied (h 1,00)."]
    legende_plan(fc, 20.4, 19.0, notes, "NOTES")


def planche_facade_gauche(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, "FAÇADE GAUCHE (CÔTÉ ESCALIER)",
                     "Vue depuis X < 0 - façade principale à droite")
    f = fc.decal(8.5, 8.0)
    facade_base(f, 8.0, -1.2, 9.6)
    for o in G.ouvertures():
        if o["mur"] in ("M2", "N2"):
            zs = 0.0 if o["niveau"] == "RDC" else NIV["sol_fini_R1"]
            u1, u2 = 8.0 - o["fin"], 8.0 - o["debut"]
            dessiner_ouv_facade(f, u1, u2, zs + o["allege"], zs + o["allege"] + o["h"], G.est_porte(o))
            f.texte(o["repere"], (u1 + u2) / 2, zs + o["allege"] + o["h"] + 0.18, 2.0)
    # escalier en élévation (devant la façade)
    E = G.escalier()
    prof = [(8.0 - E["y_depart"], E["niveau_depart"])]
    for (y0, y1, z) in G.marches():
        prof.append((8.0 - y0, z))
        prof.append((8.0 - y1, z))
    zp = NIV["sol_fini_R1"]
    prof.append((8.0 - E["palier"][1], zp))
    prof.append((0.0, zp))
    alpha = math.atan2(E["hauteur_marche"], E["giron"])
    dz = E["ep_paillasse"] / math.cos(alpha)
    pente = E["hauteur_marche"] / E["giron"]

    def zs(y):  # sous-face de la paillasse
        return E["niveau_depart"] + (y - E["y_depart"]) * pente - E["hauteur_marche"] - dz

    y_p = E["palier"][1]
    y_tn = E["y_depart"] + (NIV["TN"] - E["niveau_depart"] + E["hauteur_marche"] + dz) / pente
    poly = Polygon(prof + [(0.0, zp - 0.15), (8.0 - y_p, zp - 0.15), (8.0 - y_p, zp - 0.30),
                           (8.0 - y_p + 0.2, zp - 0.30), (8.0 - y_p + 0.2, zs(y_p - 0.2)),
                           (8.0 - y_tn, NIV["TN"]), (8.0 - E["y_depart"], NIV["TN"])])
    if not poly.is_valid:
        poly = poly.buffer(0)
    f.hachure_geom(poly, motif="SOLID", couleur=254)
    f.contour_geom(poly, "MURS")
    # poteaux PE (devant)
    for p in D["poteaux_escalier"]:
        u = 8.0 - p["y"]
        zt = zs(p["y"] - 0.1) if p["id"] == "PE1" else zp - 0.30
        pts = [(u - 0.1, NIV["TN"]), (u + 0.1, NIV["TN"]), (u + 0.1, zt), (u - 0.1, zt)]
        if p["id"] == "PE3":
            pts = [(max(u - 0.1, 0.0), NIV["TN"]), (u + 0.1, NIV["TN"]), (u + 0.1, zt), (max(u - 0.1, 0.0), zt)]
        f.hachure_pts([pts], motif="SOLID", couleur=253)
        f.poly(pts, "POTEAUX")
        f.texte(p["id"], u, NIV["TN"] - 0.25, 1.8)
    # garde-corps (main courante parallèle à la ligne de foulée)
    z0 = E["niveau_depart"] + E["hauteur_marche"]
    lg = [(8.0 - E["y_depart"], z0 + 1.0), (8.0 - y_p, zp + 1.0), (0.0, zp + 1.0)]
    f.poly(lg, "MENUISERIES", ferme=False, lineweight=50)
    lb = [(8.0 - E["y_depart"], z0 + 0.12), (8.0 - y_p, zp + 0.12), (0.0, zp + 0.12)]
    f.poly(lb, "MENUISERIES", ferme=False)
    for i in range(0, 13):
        u = 8.0 - E["y_depart"] - i * 0.5
        if u < 0.02:
            break
        if u >= 8.0 - y_p:
            zb = E["niveau_depart"] + (8.0 - u - E["y_depart"]) / E["giron"] * E["hauteur_marche"] + 0.12
            f.ligne(u, zb, u, zb + 0.88, "MENUISERIES")
        else:
            f.ligne(u, zp + 0.12, u, zp + 1.0, "MENUISERIES")
    f.texte("Garde-corps métallique h 1,00", 4.2, 2.50, 2.0, rot=-math.degrees(alpha))
    f.texte("Façade principale", 8.0, -0.75, 2.2)
    f.texte("Mitoyen arrière", 0.0, -0.75, 2.2)
    f.chaine([0, 8.0 - E["palier"][1], 8.0 - E["y_depart"], 8.0], -1.35, "H")
    f.cote((0, -1.95), (8, -1.95), (0, -1.95))
    f.chaine([NIV["TN"], 0.0, 3.06, 6.06, NIV["acrotere_haut"]], 9.6, "V")
    notes = ["Escalier extérieur BA : 19 contremarches de 16,9 cm, giron 28 cm (2h + g = 61,8 cm),",
             "emmarchement 1,20 m, paillasse 15 cm, palier 1,20 × 1,30 à +3,06, poteaux PE1 à PE3.",
             "Fenêtre cuisine RDC F4 longée par la volée : verre imprimé + grille (intimité).",
             "Fenêtre chambre parentale F3 sous le palier ; SDB A (F5) en imposte au-dessus de la volée.",
             "Revêtement des marches : carreaux antidérapants R11 + nez de marche ; joint de 2 cm",
             "entre l'escalier et la façade (structure indépendante liée aux poteaux du bâtiment)."]
    legende_plan(fc, 19.4, 19.0, notes, "NOTES")


# ---------------------------------------------------------------- tableau des menuiseries
def planche_menuiseries(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 50, numero, "TABLEAU DES MENUISERIES",
                     "Quantités issues des plans RDC et R+1")
    f = fc
    cols = [("Repère", 1.4), ("Désignation", 9.6), ("L × H (m)", 2.6), ("Allège (m)", 2.0), ("RDC", 1.3),
            ("R+1", 1.3), ("Total", 1.4), ("Matériau / observations", 6.4)]
    x0, y0, h = 1.5, 19.6, 0.55
    f.texte("TABLEAU DES MENUISERIES", x0, y0 + 0.5, 4.0, align=TA.MIDDLE_LEFT)
    x = x0
    for c, w in cols:
        f.rect(x, y0 - h, x + w, y0, "TEXTES")
        f.hachure_pts([[(x, y0 - h), (x + w, y0 - h), (x + w, y0), (x, y0)]], motif="SOLID", couleur=254)
        f.texte(c, x + w / 2, y0 - h / 2, 2.6)
        x += w
    y = y0 - h
    M = D["menuiseries"]
    for rep, info in M.items():
        n_r = sum(1 for o in G.ouvertures("RDC") if o["repere"] == rep)
        n_e = sum(1 for o in G.ouvertures("R+1") if o["repere"] == rep)
        if rep == "LT":
            n_r, n_e = 0, 1
        al = sorted(set(o["allege"] for o in G.ouvertures() if o["repere"] == rep))
        vals = [rep, info["designation"], f"{fmt(info['L'])} × {fmt(info['H'])}",
                "-" if not al or al == [0.0] else " / ".join(fmt(a) for a in al), str(n_r), str(n_e),
                str(n_r + n_e), info["materiau"]]
        x = x0
        for (c, w), v in zip(cols, vals):
            f.rect(x, y - h, x + w, y, "TEXTES")
            centre = c in ("Repère", "L × H (m)", "Allège (m)", "RDC", "R+1", "Total")
            f.texte(v, x + (w / 2 if centre else 0.1), y - h / 2, 2.2,
                    align=TA.MIDDLE_CENTER if centre else TA.MIDDLE_LEFT)
            x += w
        y -= h
    # élévations schématiques (1/50)
    f.texte("ÉLÉVATIONS TYPES (vues de l'extérieur, 1/50)", x0, y - 0.7, 3.0, align=TA.MIDDLE_LEFT)
    reps = list(M.keys())
    for i, rep in enumerate(reps):
        info = M[rep]
        rang = i // 7
        col = i % 7
        bx = x0 + 0.4 + col * 2.55
        by = (y - 3.9) if rang == 0 else (y - 7.4)
        L, Hh = info["L"], info["H"]
        porte = rep.startswith("P")
        dessiner_ouv_facade(f, bx, bx + L, by, by + Hh, porte)
        f.texte(rep, bx + L / 2, by - 0.3, 2.6)
    notes = ["Menuiseries extérieures aluminium thermolaqué, vitrage 6 mm, joints adaptés au climat (sable, sel).",
             "Grilles de défense métalliques sur toutes les fenêtres du RDC et du R+1 (à confirmer avec le MO).",
             "Cotes de tableau à vérifier sur site avant fabrication. Quincaillerie inox ou zamak traité."]
    legende_plan(f, x0, 3.5, notes, "NOTES")


# ---------------------------------------------------------------- détails
def barre(f, x, y, d):
    f.hachure_pts([[(x + d / 2 * math.cos(a), y + d / 2 * math.sin(a)) for a in
                    [i * math.pi / 8 for i in range(16)]]], motif="SOLID", couleur=1, calque="FERRAILLAGE")


def planche_details(ox, oy, numero):
    fc, W, H = cadre(ox, oy, (594, 420), 20, numero, "DÉTAILS TYPES - FERRAILLAGE INDICATIF",
                     "Semelle S1, poteau, poutres, longrine, acrotère")
    f = fc
    # --- semelle S1 (coupe)
    S1 = G.ST["semelles"]["S1"]
    bx, by = 0.8, 4.3
    B, h = S1["B"], S1["h"]
    f.hachure_pts([[(bx - 0.05, by - 0.05), (bx + B + 0.05, by - 0.05), (bx + B + 0.05, by), (bx - 0.05, by)]],
                  motif="AR-CONC", echelle=0.002, couleur=8)
    f.rect(bx - 0.05, by - 0.05, bx + B + 0.05, by, "FONDATIONS")
    f.rect(bx, by, bx + B, by + h, "FONDATIONS", lineweight=50)
    cx = bx + B / 2
    f.rect(cx - 0.1, by + h, cx + 0.1, by + h + 1.10, "POTEAUX", lineweight=50)
    e = 0.05
    f.ligne(bx + e, by + e, bx + B - e, by + e, "FERRAILLAGE", lineweight=50)
    for i in range(9):
        barre(f, bx + e + 0.02 + i * (B - 2 * e - 0.04) / 8, by + e + 0.018, 0.014)
    for dx in (-0.06, 0.06):
        xx = cx + dx
        f.poly([(xx + (0.25 if dx > 0 else -0.25), by + e + 0.03), (xx, by + e + 0.03), (xx, by + h + 1.10)],
               "FERRAILLAGE", ferme=False, lineweight=50)
    for i in range(8):
        zz = by + h + 0.08 + i * 0.13
        f.rect(cx - 0.07, zz, cx + 0.07, zz + 0.005, "FERRAILLAGE")
    f.texte("COUPE SEMELLE S1 (1,40 × 1,40 × 0,35)", bx + B / 2 + 0.6, by + 1.85, 3.5)
    tx = bx + B + 0.25
    for i, t in enumerate(["Attentes poteau 4HA12 (recouvrement 50 diamètres)", "Cadres HA6 e = 15 cm",
                           "Nappe inférieure HA12 e = 15 (2 sens)", "Enrobage 5 cm",
                           "Béton dosé 350 kg/m³ (ciment résistant", "aux sulfates conseillé)",
                           "Béton de propreté 5 cm (150 kg/m³)", "Fond de fouille -1,20 (bon sol)"]):
        f.texte(t, tx, by + 1.40 - i * 0.17, 2.5, align=TA.MIDDLE_LEFT)
    f.cote((bx, by - 0.2), (bx + B, by - 0.2), (bx, by - 0.2))
    f.cote((bx - 0.25, by), (bx - 0.25, by + h), (bx - 0.25, by), 90)

    def section(x0, y0, b, hh, inf, sup, titre, lignes):
        f.rect(x0, y0, x0 + b, y0 + hh, "POTEAUX", lineweight=50)
        f.hachure_pts([[(x0, y0), (x0 + b, y0), (x0 + b, y0 + hh), (x0, y0 + hh)]], motif="ANSI31", echelle=0.004)
        c = 0.03
        f.rect(x0 + c, y0 + c, x0 + b - c, y0 + hh - c, "FERRAILLAGE", lineweight=35)
        for (n, d, zz) in ((inf[0], inf[1], y0 + c + 0.012), (sup[0], sup[1], y0 + hh - c - 0.012)):
            for i in range(n):
                xx = x0 + c + 0.012 + i * (b - 2 * c - 0.024) / max(n - 1, 1)
                barre(f, xx, zz, d)
        f.texte(titre, x0 + b / 2 + 0.5, y0 + hh + 0.22, 3.2)
        for i, t in enumerate(lignes):
            f.texte(t, x0 + b + 0.15, y0 + hh - 0.05 - i * 0.15, 2.4, align=TA.MIDDLE_LEFT)
        f.cote((x0, y0 - 0.12), (x0 + b, y0 - 0.12), (x0, y0 - 0.12))
        f.cote((x0 - 0.12, y0), (x0 - 0.12, y0 + hh), (x0 - 0.12, y0), 90)

    section(0.9, 2.80, 0.20, 0.20, (2, 0.012), (2, 0.012), "POTEAU P 20×20",
            ["4HA12", "Cadres HA6 e = 15 cm", "(e = 10 cm en zone nodale)", "Enrobage 3 cm (4 cm en façade)"])
    section(4.9, 5.2, 0.20, 0.40, (3, 0.014), (2, 0.010), "POUTRE Pt1 20×40",
            ["3HA14 inférieurs", "2HA10 supérieurs + chapeaux HA12", "  sur appuis (L = 0,25 × portée)",
             "Cadres HA6 e = 15 cm", "Enrobage 3 cm"])
    section(4.9, 3.75, 0.20, 0.35, (3, 0.012), (2, 0.010), "POUTRE Pt2 20×35",
            ["3HA12 inférieurs", "2HA10 supérieurs", "Cadres HA6 e = 15 cm"])
    section(4.9, 2.2, 0.20, 0.40, (3, 0.012), (3, 0.012), "LONGRINE L1 20×40",
            ["3HA12 inf. + 3HA12 sup.", "Cadres HA6 e = 20 cm", "Enrobage 5 cm"])
    # --- acrotère
    ax0, ay0 = 8.6, 4.4
    f.rect(ax0, ay0, ax0 + 1.4, ay0 + 0.20, "POUTRES", lineweight=50)
    f.hachure_pts([[(ax0, ay0), (ax0 + 1.4, ay0), (ax0 + 1.4, ay0 + 0.2), (ax0, ay0 + 0.2)]], motif="SOLID",
                  couleur=252)
    f.rect(ax0, ay0 + 0.20, ax0 + 0.15, ay0 + 1.00, "POUTRES", lineweight=50)
    f.hachure_pts([[(ax0, ay0 + 0.2), (ax0 + 0.15, ay0 + 0.2), (ax0 + 0.15, ay0 + 1.0), (ax0, ay0 + 1.0)]],
                  motif="SOLID", couleur=252)
    f.poly([(ax0 + 0.15, ay0 + 0.20), (ax0 + 1.4, ay0 + 0.20), (ax0 + 1.4, ay0 + 0.26), (ax0 + 0.15, ay0 + 0.32)],
           "TEXTES")
    f.poly([(ax0 + 0.17, ay0 + 0.52), (ax0 + 0.17, ay0 + 0.34), (ax0 + 1.4, ay0 + 0.28)], "TEXTES", ferme=False,
           lineweight=50)
    f.rect(ax0 + 0.17, ay0 + 0.34, ax0 + 1.4, ay0 + 0.38, "TEXTES")
    f.poly([(ax0 - 0.04, ay0 + 0.95), (ax0 - 0.04, ay0 + 1.04), (ax0 + 0.21, ay0 + 1.04), (ax0 + 0.21, ay0 + 0.95)],
           "MENUISERIES", ferme=False, lineweight=35)
    f.poly([(ax0 + 0.05, ay0 + 0.05), (ax0 + 0.05, ay0 + 0.95), (ax0 + 0.10, ay0 + 0.95), (ax0 + 0.10, ay0 + 0.05)],
           "FERRAILLAGE", ferme=False)
    f.texte("DÉTAIL ACROTÈRE / RELEVÉ", ax0 + 0.7, ay0 + 1.45, 3.2)
    yy = ay0 - 0.25
    for t in ["Couvertine aluminium avec goutte d'eau", "Acrotère BA 15 cm, h 0,80 (HA8 e = 20 + 2HA10)",
              "Relevé d'étanchéité h ≥ 0,15 + bande solin", "Protection : gravillons roulés 4 cm",
              "Étanchéité bicouche bitume SBS", "Forme de pente 1,5 % (4 à 12 cm)", "Plancher 16+4 (+6,06)"]:
        f.texte(t, ax0, yy, 2.2, align=TA.MIDDLE_LEFT)
        yy -= 0.14
    notes = ["Ferraillage INDICATIF (prédimensionnement BAEL 91 mod. 99 / EC2) : plans d'exécution et notes de",
             "calcul à établir par un bureau d'études. Aciers HA FeE500, béton C25/30 dosé 350 kg/m³, eau douce",
             "non saumâtre, granulats lavés (sable de mer interdit), cure humide 7 jours minimum (climat chaud",
             "et salin). Escalier : paillasse 15 cm, HA10 e = 15 (porteurs) + HA8 e = 20 (répartition)."]
    yy = 1.75
    f.texte("NOTES", 0.4, yy + 0.2, 3.0, align=TA.MIDDLE_LEFT)
    for t in notes:
        f.texte(t, 0.4, yy - 0.05, 2.2, align=TA.MIDDLE_LEFT)
        yy -= 0.14


# ============================================================ assemblage
def assembler():
    # rangée 1 : A3 1/100 (42 × 29,7)  puis planches A2 1/50 (29,7 × 21)
    g = 3.0
    w50, h50 = 29.7, 21.0
    planche_masse(0.0, 0.0, "01")
    x = 42.0 + g
    planche_plan(x, 0.0, "RDC", "02"); x += w50 + g
    planche_plan(x, 0.0, "R+1", "03"); x += w50 + g
    planche_fondations(x, 0.0, "04"); x += w50 + g
    y2 = -(h50 + g + 8.7)
    x = 0.0
    planche_coffrage(x, y2, "05", "RDC"); x += w50 + g
    planche_coffrage(x, y2, "06", "R+1"); x += w50 + g
    planche_coupe_AA(x, y2, "07"); x += w50 + g
    planche_coupe_BB(x, y2, "08"); x += w50 + g
    y3 = y2 - (h50 + g)
    x = 0.0
    planche_facade_principale(x, y3, "09"); x += w50 + g
    planche_facade_gauche(x, y3, "10"); x += w50 + g
    planche_toiture(x, y3, "11"); x += w50 + g
    planche_menuiseries(x, y3, "12"); x += w50 + g
    planche_details(x, y3, "13")


assembler()

# ============================================================ audit et sauvegarde
auditeur = doc.audit()
print("Audit DXF : erreurs =", len(auditeur.errors), "- corrections =", len(auditeur.fixes))
doc.saveas(FICHIER_DXF)
print("Fichier écrit :", FICHIER_DXF)


# ============================================================ aperçus PNG
def apercus(dossier_png=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy

    d2 = ezdxf.readfile(FICHIER_DXF)
    m2 = d2.modelspace()
    fig = plt.figure(figsize=(40, 28))
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR,
                        lineweight_scaling=1.0)
    Frontend(RenderContext(d2), MatplotlibBackend(ax), config=cfg).draw_layout(m2, finalize=True)
    ax.set_aspect("equal")
    fig.savefig(os.path.join(DOSSIER, "apercu_plans.png"), dpi=60, facecolor="white")
    sorties = {"02": "apercu_RDC.png", "03": "apercu_R1.png"}
    for p in PLANCHES:
        nom = sorties.get(p["numero"])
        cible = None
        if nom:
            cible = os.path.join(DOSSIER, nom)
        elif dossier_png:
            cible = os.path.join(dossier_png, f"planche_{p['numero']}.png")
        if not cible:
            continue
        ax.set_xlim(p["x"], p["x"] + p["W"])
        ax.set_ylim(p["y"], p["y"] + p["H"])
        fig.set_size_inches(23.4, 23.4 * p["H"] / p["W"])
        fig.savefig(cible, dpi=110, facecolor="white")
        if nom and dossier_png:
            fig.savefig(os.path.join(dossier_png, f"planche_{p['numero']}.png"), dpi=110, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    apercus(sys.argv[1] if len(sys.argv) > 1 else None)
    print("Aperçus PNG générés.")
