# -*- coding: utf-8 -*-
"""Module géométrique commun : lit donnees_projet.json et calcule les grandeurs
utilisées à la fois par les plans (generer_plans.py) et par le DQE (generer_dqe.py).
Unités : mètres."""
import json
import math
import os

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

DOSSIER = os.path.dirname(os.path.abspath(__file__))
FICHIER = os.path.join(DOSSIER, "donnees_projet.json")


def charger():
    with open(FICHIER, encoding="utf-8") as f:
        return json.load(f)


D = charger()
NIV = D["niveaux"]
AX = D["axes"]["X"]
AY = D["axes"]["Y"]
ST = D["structure"]
NIVEAUX = ["RDC", "R+1"]


# ---------------------------------------------------------------- murs
def murs(niveau):
    return D["murs"][niveau]


def mur_par_id(mid):
    for niv in NIVEAUX:
        for m in D["murs"][niv]:
            if m["id"] == mid:
                return m
    raise KeyError(mid)


def orientation(m):
    """'H' = mur parallèle à X (le long de la façade principale), 'V' = parallèle à Y."""
    x1, y1, x2, y2 = m["rect"]
    return "H" if (x2 - x1) >= (y2 - y1) else "V"


def axe_mur(m):
    x1, y1, x2, y2 = m["rect"]
    return (y1 + y2) / 2 if orientation(m) == "H" else (x1 + x2) / 2


def poutre_sur_mur(m):
    """Retourne la retombée de poutre au-dessus du mur (None si cloison hors file)."""
    a = axe_mur(m)
    if orientation(m) == "V":
        for v in AX.values():
            if abs(a - v) < 0.011:
                return ST["poutre_Pt1"]["h"]
    else:
        for v in AY.values():
            if abs(a - v) < 0.011:
                return ST["poutre_Pt2"]["h"]
    return None


def poly_mur(m):
    return box(*m["rect"])


# ---------------------------------------------------------------- poteaux
def poteaux():
    return D["poteaux"]


def poly_poteau(p):
    a, b = ST["poteau"]
    return box(p["x"] - a / 2, p["y"] - b / 2, p["x"] + a / 2, p["y"] + b / 2)


def union_poteaux():
    return unary_union([poly_poteau(p) for p in poteaux()])


def rect_semelle(p):
    """Emprise de la semelle ; côtés mitoyens (X = 12 et Y = 8) : semelle excentrée,
    nu extérieur aligné sur la limite séparative (pas de débord chez le voisin)."""
    B = ST["semelles"][p["semelle"]]["B"]
    x1, x2 = p["x"] - B / 2, p["x"] + B / 2
    y1, y2 = p["y"] - B / 2, p["y"] + B / 2
    if x2 > 12.0:
        x1, x2 = 12.0 - B, 12.0
    if y2 > 8.0:
        y1, y2 = 8.0 - B, 8.0
    return (round(x1, 3), round(y1, 3), round(x2, 3), round(y2, 3))


def est_excentree(p):
    x1, y1, x2, y2 = rect_semelle(p)
    B = ST["semelles"][p["semelle"]]["B"]
    return abs((x1 + x2) / 2 - p["x"]) > 0.01 or abs((y1 + y2) / 2 - p["y"]) > 0.01


# ---------------------------------------------------------------- ouvertures
def ouvertures(niveau=None):
    return [o for o in D["ouvertures"] if niveau is None or o["niveau"] == niveau]


def rect_ouverture(o):
    m = mur_par_id(o["mur"])
    x1, y1, x2, y2 = m["rect"]
    if orientation(m) == "H":
        return (o["debut"], y1, o["fin"], y2)
    return (x1, o["debut"], x2, o["fin"])


def largeur(o):
    return round(o["fin"] - o["debut"], 3)


def est_porte(o):
    return o["repere"].startswith("P")


def est_exterieure(o):
    return bool(mur_par_id(o["mur"]).get("ext"))


# ---------------------------------------------------------------- unions
def union_murs(niveau, avec_poteaux=True):
    polys = [poly_mur(m) for m in murs(niveau)]
    if avec_poteaux:
        polys.append(union_poteaux())
    return unary_union(polys)


def murs_coupes(niveau):
    """Murs (maçonnerie) en plan, ouvertures et poteaux déduits."""
    u = unary_union([poly_mur(m) for m in murs(niveau)])
    trous = [box(*rect_ouverture(o)) for o in ouvertures(niveau)]
    u = u.difference(unary_union(trous + [union_poteaux()]))
    return u


# ---------------------------------------------------------------- pièces
def pieces(niveau):
    return D["pieces"][niveau]


def poly_piece(p, niveau):
    z = Polygon(p["zone"])
    net = z.difference(union_murs(niveau))
    if net.geom_type == "MultiPolygon":
        net = max(net.geoms, key=lambda g: g.area)
    return net


def surface_piece(p, niveau):
    return round(poly_piece(p, niveau).area, 2)


def perimetre_piece(p, niveau):
    return round(poly_piece(p, niveau).exterior.length, 2)


def tableau_surfaces():
    res = {}
    for niv in NIVEAUX:
        res[niv] = [(p["nom"], surface_piece(p, niv), p.get("logement", "RDC"), p) for p in pieces(niv)]
    return res


# ---------------------------------------------------------------- longueurs nettes des murs
def metre_murs(niveau):
    """Pour chaque mur : longueur nette (poteaux et murs précédents déduits),
    épaisseur, hauteur de maçonnerie. Retourne une liste de dicts."""
    deja = union_poteaux()
    res = []
    for m in murs(niveau):
        p = poly_mur(m).difference(deja)
        L = round(p.area / m["ep"], 2)
        deja = unary_union([deja, poly_mur(m)])
        retombee = poutre_sur_mur(m)
        if niveau == "RDC":
            base = NIV["dessus_longrine"] if retombee else 0.0
            haut = NIV["dessus_dalle_PH_RDC"] - (retombee if retombee else NIV["ep_plancher"])
        else:
            base = NIV["dessus_dalle_PH_RDC"]
            haut = NIV["dessus_dalle_terrasse"] - (retombee if retombee else NIV["ep_plancher"])
        res.append({"mur": m, "L": L, "ep": m["ep"], "h": round(haut - base, 2),
                    "sous_poutre": retombee is not None})
    return res


# ---------------------------------------------------------------- escalier
def escalier():
    return D["escalier"]


def marches():
    """Liste des marches (y0, y1, z_dessus)."""
    E = escalier()
    res = []
    n = E["n_contremarches"]
    for i in range(1, n):  # n-1 marches, la dernière contremarche arrive sur le palier
        y0 = E["y_depart"] + (i - 1) * E["giron"]
        y1 = y0 + E["giron"]
        z = E["niveau_depart"] + i * E["hauteur_marche"]
        res.append((round(y0, 3), round(y1, 3), round(z, 3)))
    return res


def longueur_paillasse():
    E = escalier()
    n = E["n_contremarches"]
    lx = (n - 1) * E["giron"]
    lz = n * E["hauteur_marche"]
    return math.hypot(lx, lz), lx, lz


# ---------------------------------------------------------------- poutres (axes)
def poutres_niveau(niveau_plancher):
    """Poutres du plancher : liste (repere, x1, y1, x2, y2, b, h, longueur nette)."""
    a = ST["poteau"][0]
    res = []
    xs = sorted(AX.values())
    ys = sorted(AY.values())
    for nom, x in AX.items():  # Pt1 suivant Y
        Lnet = (ys[-1] - ys[0]) - a * (len(ys) - 1)
        res.append(("Pt1", x, ys[0], x, ys[-1], ST["poutre_Pt1"]["b"], ST["poutre_Pt1"]["h"], round(Lnet, 2), "file " + nom))
    for nom, y in AY.items():  # Pt2 suivant X
        Lnet = (xs[-1] - xs[0]) - a * (len(xs) - 1)
        res.append(("Pt2", xs[0], y, xs[-1], y, ST["poutre_Pt2"]["b"], ST["poutre_Pt2"]["h"], round(Lnet, 2), "file " + nom))
    if niveau_plancher == "terrasse":
        res.append(("Pc1", 9.00, 6.60, 11.90, 6.60, 0.20, 0.35, round(2.90 - 0.10 - 0.10, 2), "chevêtre courette (Y = 6,60)"))
        res.append(("Pc2", 10.10, 6.60, 10.10, 7.90, 0.20, 0.35, round(1.30 - 0.10 - 0.10, 2), "chevêtre courette (X = 10,10)"))
    return res


def panneaux_plancher():
    """Surfaces nettes de plancher (entre nus de poutres)."""
    b = 0.20
    xs = sorted(AX.values())
    ys = sorted(AY.values())
    S = 0.0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            S += (xs[i + 1] - xs[i] - b) * (ys[j + 1] - ys[j] - b)
    return round(S, 3)


def surface_courette_plancher():
    """Vide de la courette + emprise des chevêtres dans le plancher terrasse."""
    vide = (11.80 - 10.20) * (7.80 - 6.70)
    chev = (11.80 - 9.10) * 0.20 + (7.80 - 6.70) * 0.20
    return round(vide, 3), round(chev, 3)


if __name__ == "__main__":
    for niv, lst in tableau_surfaces().items():
        tot = 0
        for nom, s, lg, _ in lst:
            print(f"{niv:4s} {nom:25s} {s:7.2f} m2")
            tot += s
        print(niv, "total", round(tot, 2))
    for niv in NIVEAUX:
        for r in metre_murs(niv):
            print(niv, r["mur"]["id"], r["L"], r["ep"], r["h"])
    print("panneaux", panneaux_plancher(), surface_courette_plancher())
    print("paillasse", longueur_paillasse())
