# -*- coding: utf-8 -*-
"""Génère DQE_maison_r1_2apparts.xlsx : page de garde, avant-métré (formules visibles),
DQE (quantités liées à l'avant-métré), récapitulatif (HT, TVA paramétrable, TTC).
Les quantités sont calculées à partir de donnees_projet.json via geometrie.py
(mêmes dimensions que le DXF). Prix unitaires : estimations DJF à actualiser."""
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from shapely.geometry import box

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DOSSIER)
import geometrie as G  # noqa: E402

D = G.D
NIV = G.NIV
ST = G.ST
SORTIE = os.path.join(DOSSIER, "DQE_maison_r1_2apparts.xlsx")

LOTS = [
    ("00", "Installation de chantier"),
    ("01", "Terrassements"),
    ("02", "Fondations"),
    ("03", "Gros œuvre (béton armé)"),
    ("04", "Maçonnerie"),
    ("05", "Toiture-terrasse et étanchéité"),
    ("06", "Enduits"),
    ("07", "Revêtements sols et murs"),
    ("08", "Menuiseries bois / alu / métal"),
    ("09", "Plomberie sanitaire"),
    ("10", "Électricité"),
    ("11", "Peinture"),
    ("12", "Divers et VRD"),
]


def r2(x):
    return round(x, 3)


def arrondi(x, n=2):
    """Arrondi commercial (comme Excel ROUND)."""
    from decimal import Decimal, ROUND_HALF_UP
    return float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


# ====================================================================== métré
class Article:
    def __init__(self, code, designation, unite, prix, details=None, note=""):
        self.code = code
        self.lot = code.split(".")[0]
        self.designation = designation
        self.unite = unite
        self.prix = prix
        self.details = details or []   # (libellé, nombre, L, l, h) ou ("=", libellé, fonction python, modèle de formule)
        self.note = note

    def ligne(self, lib, n=None, L=None, l=None, h=None):
        self.details.append((lib, n, L, l, h))
        return self

    def formule(self, lib, valeur, modele):
        """Ligne calculée à partir d'autres articles. modele : texte avec {CODE} remplacé par la cellule total."""
        self.details.append(("=", lib, valeur, modele))
        return self

    def quantite(self):
        q = 0.0
        for d in self.details:
            if d[0] == "=":
                q += d[2]
            else:
                p = 1.0
                vide = True
                for v in d[1:]:
                    if v is not None:
                        p *= round(v, 3)
                        vide = False
                q += 0 if vide else p
        return q


ARTICLES = []
INDEX = {}


def art(code, designation, unite, prix, note=""):
    a = Article(code, designation, unite, prix, note=note)
    ARTICLES.append(a)
    INDEX[code] = a
    return a


def Q(code):
    """Quantité arrondie à 2 décimales (comme le total d'article Excel)."""
    return arrondi(INDEX[code].quantite(), 2)


# ---------------------------------------------------------------- données dérivées
SEM = ST["semelles"]
tous_poteaux = list(G.poteaux()) + D["poteaux_escalier"]
nb_sem = {}
for p in tous_poteaux:
    nb_sem[p["semelle"]] = nb_sem.get(p["semelle"], 0) + 1
H_FOUILLE = NIV["TN"] - NIV["fond_fouille"]  # 1,00 m
FOND = NIV["fond_fouille"] + NIV["ep_beton_proprete"]  # dessous semelle -1,15
L_L1 = 5 * 7.40 + 3 * 11.00                       # longrines du bâtiment (nettes entre poteaux)
L_L2 = (3.90 - 0.40) + 1.00 + 1.00               # longrines de l'escalier
cloisons_sf = [m for m in G.murs("RDC") if G.poutre_sur_mur(m) is None]
L_SF = sum(r["L"] for r in G.metre_murs("RDC") if not r["sous_poutre"])
S_PLANCHER = G.panneaux_plancher()                # 81,40 m²
LT = D["lanterneau"]["rect"]
S_LT = (LT[2] - LT[0]) * (LT[3] - LT[1])
vide_cour, chev_cour = G.surface_courette_plancher()
E = G.escalier()
L_PAIL, LX, LZ = G.longueur_paillasse()
N_MARCHES = E["n_contremarches"] - 1

# ---------------------------------------------------------------- LOT 00
art("00.1", "Installation et repli de chantier (clôture, baraque, magasin, branchements provisoires eau / électricité)",
    "ens", 900000).ligne("Forfait", 1)
art("00.2", "Panneau de chantier réglementaire", "U", 60000).ligne("Panneau", 1)
art("00.3", "Implantation de l'ouvrage par géomètre, piquetage, nivellement de référence (NGF)", "ens", 150000) \
    .ligne("Forfait", 1)
art("00.4", "Provision pour étude géotechnique (sondages + essais, mission G2) si non fournie", "ens", 350000) \
    .ligne("Forfait", 1)

# ---------------------------------------------------------------- LOT 01
art("01.1", "Décapage de la terre végétale ép. 0,20 m (emprise + escalier + 1,00 m sur côtés libres)", "m²", 500) \
    .ligne("Emprise X de -2,20 à 12,00 ; Y de -1,00 à 8,00", 1, 14.20, 9.00)
a = art("01.2", "Fouilles en puits pour semelles isolées (sur-largeur 0,20 m par côté), profondeur 1,00 m sous TN",
        "m³", 4500)
for t in ("S1", "S2", "S3", "S4"):
    B = SEM[t]["B"] + 0.40
    a.ligne(f"Semelles {t} ({SEM[t]['B']:.2f} + 0,40)".replace(".", ","), nb_sem[t], B, B, H_FOUILLE)
a = art("01.3", "Fouilles en rigole pour longrines et semelles filantes", "m³", 4000)
a.ligne("Longrines L1 (bâtiment) - largeur 0,50, de -0,20 à -0,55", 1, L_L1, 0.50, 0.35)
a.ligne("Longrines L2 (escalier)", 1, L_L2, 0.50, 0.35)
a.ligne("Semelles filantes SF1 sous cloisons - largeur 0,60, de -0,20 à -0,60", 1, r2(L_SF), 0.60, 0.40)
art("01.4", "Déblai en masse pour fond de forme du dallage (de -0,20 à -0,30)", "m³", 2500) \
    .ligne("Surface intérieure entre longrines", 1, S_PLANCHER, None, 0.10)
art("01.7", "Traitement anti-termites du fond de forme et des fouilles", "m²", 900) \
    .ligne("Surface du dallage", 1, S_PLANCHER) \
    .ligne("Fonds de fouilles (forfait périphérie)", 1, 12 + 8 + 12 + 8, 0.50)

# ---------------------------------------------------------------- LOT 02
a = art("02.1", "Béton de propreté dosé à 150 kg/m³, ép. 0,05 m", "m³", 30000)
for t in ("S1", "S2", "S3", "S4"):
    B = SEM[t]["B"] + 0.10
    a.ligne(f"Sous semelles {t}", nb_sem[t], r2(B), r2(B), 0.05)
a.ligne("Sous longrines L1 + L2", 1, L_L1 + L_L2, 0.30, 0.05)
a.ligne("Sous semelles filantes SF1", 1, r2(L_SF), 0.50, 0.05)
a = art("02.2", "Béton armé dosé à 350 kg/m³ pour semelles isolées (y compris armatures ≈ 60 kg/m³ et coffrage)",
        "m³", 85000)
for t in ("S1", "S2", "S3", "S4"):
    a.ligne(f"Semelles {t}", nb_sem[t], SEM[t]["B"], SEM[t]["B"], SEM[t]["h"])
a = art("02.3", "Béton armé dosé à 350 kg/m³ pour amorces de poteaux 20×20 (semelle → dessous longrine -0,50)",
        "m³", 120000)
for t in ("S1", "S2", "S3", "S4"):
    hh = round(NIV["dessous_longrine"] - (FOND + SEM[t]["h"]), 2)
    a.ligne(f"Amorces sur {t} (h = {hh:.2f})".replace(".", ","), nb_sem[t], 0.20, 0.20, hh)
a = art("02.4", "Béton armé dosé à 350 kg/m³ pour longrines 20×40 (y compris armatures ≈ 90 kg/m³ et coffrage)",
        "m³", 100000)
a.ligne("Longrines L1 - files 1 à 5 (5 × 7,40 m nets)", 5, 7.40, 0.20, 0.40)
a.ligne("Longrines L1 - files A à C (3 × 11,00 m nets)", 3, 11.00, 0.20, 0.40)
a.ligne("Longrines L2 - escalier", 1, L_L2, 0.20, 0.40)
a = art("02.5", "Béton armé dosé à 350 kg/m³ pour semelles filantes SF1 40×25 sous cloisons", "m³", 80000)
for r in G.metre_murs("RDC"):
    if not r["sous_poutre"]:
        a.ligne(f"SF1 sous {r['mur']['nom']}", 1, r["L"], 0.40, 0.25)
art("02.6", "Maçonnerie d'agglos pleins 15 cm en soubassement sur SF1 (de -0,30 à -0,10)", "m²", 6500) \
    .ligne("Longueur des semelles filantes", 1, r2(L_SF), None, 0.20)
art("02.7", "Hérisson de pierres sèches compacté ép. 0,20 m", "m²", 3000) \
    .ligne("Surface intérieure entre longrines", 1, S_PLANCHER)
art("02.8", "Dallage en béton armé ép. 0,10 m (treillis soudé) sur film polyane", "m²", 8000) \
    .ligne("Surface intérieure entre longrines", 1, S_PLANCHER)
art("02.9", "Massif de départ de l'escalier extérieur en béton armé", "m³", 85000) \
    .ligne("Massif sous première marche", 1, 1.20, 0.55, 0.50)
# remblai et évacuation (dépendent des volumes ci-dessus) -> lot 01
v_enterre = (Q("02.1") + Q("02.2") + Q("02.3") + Q("02.5")
             + round(L_L1 + L_L2, 3) * 0.2 * 0.3)
a = Article("01.5", "Remblai compacté par couches de 0,20 m avec les terres du site autour des fondations", "m³", 2500)
a.formule("Fouilles 01.2 + 01.3 - béton enterré (02.1 + 02.2 + 02.3 + 02.5 + longrines sous TN)",
          Q("01.2") + Q("01.3") - v_enterre,
          "={01.2}+{01.3}-{02.1}-{02.2}-{02.3}-{02.5}-" + f"{r2(L_L1 + L_L2)}*0.2*0.3")
ARTICLES.insert(ARTICLES.index(INDEX["01.7"]), a)
INDEX["01.5"] = a
a = Article("01.6", "Chargement et évacuation des terres excédentaires (foisonnement 1,25) à la décharge agréée",
            "m³", 2500)
a.formule("(Fouilles + déblai - remblai) × 1,25", (Q("01.2") + Q("01.3") + Q("01.4") - Q("01.5")) * 1.25,
          "=({01.2}+{01.3}+{01.4}-{01.5})*1.25")
ARTICLES.insert(ARTICLES.index(INDEX["01.7"]), a)
INDEX["01.6"] = a

# ---------------------------------------------------------------- LOT 03
h_pot_rdc = round(NIV["dessus_dalle_PH_RDC"] - ST["poutre_Pt1"]["h"] - NIV["dessous_longrine"], 2)   # 3,10
h_pot_r1 = round(NIV["dessus_dalle_terrasse"] - ST["poutre_Pt1"]["h"] - NIV["dessus_dalle_PH_RDC"], 2)  # 2,66
art("03.1", "Béton armé dosé à 350 kg/m³ pour poteaux 20×20 du RDC (y compris armatures ≈ 120 kg/m³ et coffrage)",
    "m³", 120000).ligne("Poteaux P1 à P15 (de -0,50 à +2,60)", 15, 0.20, 0.20, h_pot_rdc)
art("03.2", "Béton armé dosé à 350 kg/m³ pour poteaux 20×20 du R+1", "m³", 120000) \
    .ligne("Poteaux P1 à P15 (de +3,00 à +5,66)", 15, 0.20, 0.20, h_pot_r1)
a = art("03.3", "Béton armé dosé à 350 kg/m³ pour poteaux de l'escalier PE1 à PE3", "m³", 120000)
for p in D["poteaux_escalier"]:
    a.ligne(f"{p['id']} (de -0,50 à +{p['haut']:.2f})".replace(".", ","), 1, 0.20, 0.20,
            round(p["haut"] - NIV["dessous_longrine"], 2))
for code, niv, nom in (("03.4", "RDC", "plancher haut RDC"), ("03.5", "terrasse", "plancher haut R+1 (terrasse)")):
    a = art(code, f"Béton armé dosé à 350 kg/m³ pour poutres du {nom} (y compris armatures ≈ 110 kg/m³ et coffrage)",
            "m³", 115000)
    for (rep, x1, y1, x2, y2, b, h, L, nomp) in G.poutres_niveau(niv):
        a.ligne(f"{rep} {int(b*100)}×{int(h*100)} - {nomp}", 1, L, b, h)
art("03.6", "Béton armé dosé à 350 kg/m³ pour poutres de l'escalier Pe 20×30", "m³", 115000) \
    .ligne("Pe1 (Y = 4,00), Pe3 (Y = 7,90), Pe4 (Y = 6,60)", 3, 1.00, 0.20, 0.30) \
    .ligne("Pe2 (X = -1,10, entre PE2 et PE3)", 1, 1.10, 0.20, 0.30)
art("03.7", "Plancher haut RDC à corps creux 16+4 (poutrelles, hourdis, dalle de compression armée TS, étaiement)",
    "m²", 15000) \
    .ligne("Panneaux entre nus des poutres (8 panneaux)", 1, S_PLANCHER) \
    .ligne("À déduire : trémie du lanterneau", -1, LT[2] - LT[0], LT[3] - LT[1])
art("03.8", "Plancher haut R+1 (terrasse) à corps creux 16+4", "m²", 15000) \
    .ligne("Panneaux entre nus des poutres", 1, S_PLANCHER) \
    .ligne("À déduire : vide de la courette (entre chevêtres)", -1, 1.60, 1.10) \
    .ligne("À déduire : emprise des chevêtres Pc1 / Pc2", -1, chev_cour)
art("03.9", "Dalle pleine en béton armé ép. 0,15 m du palier de l'escalier", "m³", 110000) \
    .ligne("Palier 1,20 × 1,30", 1, 1.20, 1.30, 0.15)
art("03.10", "Escalier extérieur en béton armé : paillasse ép. 0,15 m et marches (19 CM de 16,9 / giron 28)", "m³",
    140000) \
    .ligne("Paillasse (longueur rampante × emmarchement × ép.)", 1, r2(L_PAIL), E["largeur"], E["ep_paillasse"]) \
    .ligne("Marches (triangles 0,5 × 0,28 × 0,169)", N_MARCHES, 0.5 * E["giron"], E["largeur"], E["hauteur_marche"])
art("03.11", "Acrotère en béton armé ép. 0,15 m, h 0,80 (périmètre et pourtour de courette)", "m³", 110000) \
    .ligne("Périmètre (axe) 2 × (11,85 + 7,85)", 1, 39.40, 0.15, 0.80) \
    .ligne("Pourtour de la courette (1,75 + 1,25)", 1, 3.00, 0.15, 0.80)
a = art("03.12", "Linteaux en béton armé au-dessus des baies (débord 0,15 m de chaque côté, h 0,20)", "m³", 110000)
grp = {}
for o in G.ouvertures():
    m = G.mur_par_id(o["mur"])
    k = (o["niveau"], o["repere"], m["ep"], G.largeur(o))
    grp[k] = grp.get(k, 0) + 1
for (niv, rep, ep, w), n in sorted(grp.items()):
    a.ligne(f"{niv} - {rep} (L = {w:.2f} + 0,30) mur ép. {ep:.2f}".replace(".", ","), n, r2(w + 0.30), ep, 0.20)

# ---------------------------------------------------------------- LOT 04
for code, ep, prix in (("04.1", 0.20, 6000), ("04.2", 0.15, 5200), ("04.3", 0.10, 4300)):
    a = art(code, f"Maçonnerie d'agglos creux de ciment {int(ep*100)} cm hourdés au mortier de ciment "
                  f"(y compris chaînages verticaux et raidisseurs)", "m²", prix)
    for niv in G.NIVEAUX:
        for r in G.metre_murs(niv):
            if abs(r["ep"] - ep) < 0.001:
                a.ligne(f"{niv} - {r['mur']['nom']}", 1, r["L"], None, r["h"])
        grp = {}
        for o in G.ouvertures(niv):
            m = G.mur_par_id(o["mur"])
            if abs(m["ep"] - ep) < 0.001:
                k = (o["repere"], G.largeur(o), o["h"])
                grp[k] = grp.get(k, 0) + 1
        for (rep, w, h), n in sorted(grp.items()):
            a.ligne(f"{niv} - à déduire : baies {rep}", -n, w, None, h)
fen_ext = [o for o in G.ouvertures() if not G.est_porte(o) and G.est_exterieure(o)]
fen_ext += [o for o in G.ouvertures() if o["id"] == "o29"]
a = art("04.4", "Appuis de fenêtres en béton préfabriqué avec rejingot et goutte d'eau", "ml", 5000)
grp = {}
for o in fen_ext:
    k = (o["repere"], G.largeur(o))
    grp[k] = grp.get(k, 0) + 1
for (rep, w), n in sorted(grp.items()):
    a.ligne(f"Fenêtres {rep} (L + 0,10)", n, r2(w + 0.10))

# ---------------------------------------------------------------- LOT 05
terrasse = box(0.15, 0.15, 11.85, 7.85).difference(box(10.025, 6.525, 11.85, 7.85))
S_TER = round(terrasse.area, 3)
S_COUR = round((11.80 - 10.175) * (7.80 - 6.675) - S_LT, 3)
P_TER = round(terrasse.exterior.length, 2)
art("05.1", "Forme de pente en béton léger dosé à 250 kg/m³, pente 1,5 % (ép. 4 à 12 cm)", "m²", 3500) \
    .ligne("Terrasse entre acrotères (courette déduite)", 1, S_TER) \
    .ligne("Fond de la courette (lanterneau déduit)", 1, S_COUR)
art("05.2", "Étanchéité bicouche bitume élastomère SBS sur EIF (y compris équerres et renforts)", "m²", 8500) \
    .ligne("Terrasse", 1, S_TER).ligne("Fond de la courette", 1, S_COUR)
art("05.3", "Relevés d'étanchéité développé 0,30 m avec bande solin", "ml", 4000) \
    .ligne("Pourtour de la terrasse (intérieur acrotères)", 1, P_TER) \
    .ligne("Pourtour de la courette", 1, round(2 * (1.625 + 1.125), 2)) \
    .ligne("Costière du lanterneau", 1, 4.00)
art("05.4", "Protection lourde en gravillons roulés ép. 4 cm", "m²", 1500).ligne("Terrasse", 1, S_TER)
art("05.5", "Couvertine aluminium avec goutte d'eau sur acrotère", "ml", 3500) \
    .ligne("Périmètre + courette", 1, 42.40)
art("05.6", "Descentes d'eaux pluviales PVC DN100 avec colliers et dauphins en pied", "ml", 3500) \
    .ligne("2 descentes en façade principale (+6,06 → -0,20)", 2, 6.30)
art("05.7", "Évacuation de la courette : siphon + descente PVC DN75 en gaine maçonnée + raccordement", "ml", 3000) \
    .ligne("Vertical + horizontal sous dallage jusqu'au regard", 1, 11.50)
art("05.8", "Naissances (moignons) EP, trop-pleins et crapaudines", "U", 8000) \
    .ligne("2 naissances + 2 trop-pleins + 1 siphon courette", 5)

# ---------------------------------------------------------------- LOT 06
ouv_fac = [o for o in G.ouvertures() if o["mur"] in ("M1", "N1", "M2", "N2")]
a = art("06.1", "Enduit extérieur au mortier de ciment 2 couches (gobetis + corps d'enduit taloché fin)", "m²", 3000)
a.ligne("Façade principale (de -0,20 à +6,86)", 1, 12.00, None, 7.06)
a.ligne("Façade gauche", 1, 8.00, None, 7.06)
grp = {}
for o in ouv_fac:
    k = (o["repere"], G.largeur(o), o["h"])
    grp[k] = grp.get(k, 0) + 1
for (rep, w, h), n in sorted(grp.items()):
    a.ligne(f"À déduire : baies {rep}", -n, w, None, h)
for (rep, w, h), n in sorted(grp.items()):
    a.ligne(f"Retours de tableaux et linteaux {rep} (développé × 0,20)", n, r2(2 * h + w), 0.20)
a.ligne("Faces intérieures des acrotères (au-dessus du relevé)", 1, 39.40, None, 0.50)
a.ligne("Faces extérieures des acrotères côtés mitoyens", 1, 20.00, None, 0.80)
a.ligne("Murs de la courette (R+1 + acrotère)", 1, round(2 * (1.625 + 1.125), 2), None, 3.66)
a.ligne("Escalier : sous-face de paillasse + joues + palier", 1, r2(L_PAIL * 1.20 + 2 * L_PAIL * 0.30 + 1.56))
a.ligne("Poteaux PE de l'escalier", 3, 0.80, None, 2.80)
# enduits intérieurs : par pièce
pieces_int = [(niv, p) for niv in G.NIVEAUX for p in G.pieces(niv) if not p.get("exterieur")]


def ouvertures_piece(niv, p):
    poly = G.poly_piece(p, niv)
    res = []
    for o in G.ouvertures(niv):
        r = box(*G.rect_ouverture(o))
        if poly.distance(r) < 0.06:
            res.append(o)
    return res


a = art("06.2", "Enduit intérieur au mortier de ciment 2 couches sur murs (HSP 2,80)", "m²", 2500)
for niv, p in pieces_int:
    a.ligne(f"{niv} - {p['nom']} : périmètre × HSP", 1, G.perimetre_piece(p, niv), None, NIV["HSP"])
    grp = {}
    for o in ouvertures_piece(niv, p):
        k = (o["repere"], G.largeur(o), o["h"])
        grp[k] = grp.get(k, 0) + 1
    for (rep, w, h), n in sorted(grp.items()):
        a.ligne(f"   à déduire : {rep}", -n, w, None, h)
a = art("06.3", "Enduit au mortier de ciment en sous-face de plancher (plafonds)", "m²", 2800)
for niv, p in pieces_int:
    a.ligne(f"{niv} - {p['nom']}", 1, G.surface_piece(p, niv))
a.ligne("À déduire : lanterneau (salon RDC)", -1, LT[2] - LT[0], LT[3] - LT[1])

# ---------------------------------------------------------------- LOT 07
a = art("07.1", "Chape de pose + carrelage grès cérame 40×40 1er choix (antidérapant dans les pièces humides)", "m²",
        8500)
for niv, p in pieces_int:
    a.ligne(f"{niv} - {p['nom']}", 1, G.surface_piece(p, niv))
a = art("07.2", "Plinthes assorties au carrelage h 8 cm", "ml", 1500)
for niv, p in pieces_int:
    if p.get("faience_h", 0) >= 2.0:
        continue
    portes = [o for o in ouvertures_piece(niv, p) if G.est_porte(o)]
    a.ligne(f"{niv} - {p['nom']} : périmètre", 1, G.perimetre_piece(p, niv))
    grp = {}
    for o in portes:
        grp[G.largeur(o)] = grp.get(G.largeur(o), 0) + 1
    for w, n in sorted(grp.items()):
        a.ligne(f"   à déduire : portes L = {w:.2f}".replace(".", ","), -n, w)
a = art("07.3", "Faïence murale 20×30 (SDB / WC h 2,00 ; crédences de cuisine h 0,60)", "m²", 7500)
for niv, p in pieces_int:
    fh = p.get("faience_h", 0)
    if fh >= 2.0:
        a.ligne(f"{niv} - {p['nom']} : périmètre × 2,00", 1, G.perimetre_piece(p, niv), None, 2.00)
        for o in ouvertures_piece(niv, p):
            hh = min(2.0, o["allege"] + o["h"]) - o["allege"]
            if hh > 0:
                a.ligne(f"   à déduire : {o['repere']}", -1, G.largeur(o), None, round(hh, 2))
a.ligne("RDC - Cuisine : crédence le long du plan de travail", 1, 1.875, None, 0.60)
a.ligne("R+1 - Cuisines A et B : crédence en L (2,125 + 1,10)", 2, 3.225, None, 0.60)
art("07.4", "Revêtement de l'escalier extérieur et du palier en carreaux antidérapants (R11) + nez de marche",
    "m²", 12000) \
    .ligne("Marches + contremarches (girons 0,28 + CM 0,169)", N_MARCHES, E["largeur"], 0.449) \
    .ligne("Palier + dernière contremarche", 1, 1.20, 1.469)

# ---------------------------------------------------------------- LOT 08
cnt = {}
for o in G.ouvertures():
    cnt[o["repere"]] = cnt.get(o["repere"], 0) + 1
cnt["LT"] = 1
PRIX_MEN = {"PE1": 120000, "PP": 95000, "PA": 75000, "P1": 45000, "P2": 40000, "PV": 120000, "PS": 55000,
            "F1": 65000, "F2": 80000, "F3": 55000, "F4": 45000, "F5": 22000, "LT": 150000}
for i, (rep, info) in enumerate(D["menuiseries"].items(), start=1):
    a = art(f"08.{i}", f"{rep} - {info['designation']} ({info['L']:.2f} × {info['H']:.2f}) - {info['materiau']}"
            .replace(".", ","), "U", PRIX_MEN[rep])
    nr = sum(1 for o in G.ouvertures("RDC") if o["repere"] == rep)
    ne = sum(1 for o in G.ouvertures("R+1") if o["repere"] == rep) + (1 if rep == "LT" else 0)
    if nr:
        a.ligne("RDC", nr)
    if ne:
        a.ligne("R+1", ne)
n_men = len(D["menuiseries"])
art(f"08.{n_men + 1}", "Garde-corps métallique h 1,00 (escalier et palier), main courante, peint antirouille + finition",
    "ml", 30000) \
    .ligne("Volée (longueur rampante)", 1, r2(L_PAIL)) \
    .ligne("Palier (côté extérieur + about)", 1, 2.50)

# ---------------------------------------------------------------- LOT 09
LOG = 3  # 1 logement RDC + 2 appartements
art("09.1", "WC à l'anglaise complet (cuvette, réservoir, abattant, robinet d'arrêt)", "U", 50000) \
    .ligne("1 par logement", LOG)
art("09.2", "Lavabo / lave-mains avec robinetterie mitigeuse", "U", 28000).ligne("1 par logement", LOG)
art("09.3", "Douche : receveur ou siphon de sol + mitigeur + pomme", "U", 40000).ligne("1 par logement", LOG)
art("09.4", "Évier inox 1 bac 1 égouttoir avec robinetterie", "U", 35000).ligne("1 par logement", LOG)
art("09.5", "Chauffe-eau électrique 50 L (sécurité, groupe de sécurité)", "U", 55000).ligne("1 par logement", LOG)
art("09.6", "Réseaux intérieurs eau froide / eau chaude (PPR) et évacuations EU / EV (PVC), ventilations primaires",
    "ens", 200000).ligne("1 par logement", LOG)
art("09.7", "Réservoir PEHD 1 000 L sur socle béton en terrasse + raccordements", "U", 75000) \
    .ligne("1 par logement", LOG)
art("09.8", "Surpresseur (pompe + ballon) pour alimentation depuis les réservoirs", "ens", 90000).ligne("Commun", 1)

# ---------------------------------------------------------------- LOT 10
art("10.1", "Tableau de répartition avec disjoncteur différentiel 30 mA et disjoncteurs divisionnaires", "U", 60000) \
    .ligne("1 par logement", LOG)
art("10.2", "Point lumineux simple allumage / va-et-vient (y compris fourreaux, câbles, appareillage)", "U", 8000) \
    .ligne("RDC (9 intérieurs + 1 extérieur)", 10).ligne("R+1 appartements (5 × 2)", 10) \
    .ligne("Couloir commun et escalier", 5)
art("10.3", "Prise de courant 2P+T 16 A", "U", 6000) \
    .ligne("RDC", 20).ligne("R+1 appartements (11 × 2)", 22)
art("10.4", "Prise spécialisée 20 / 32 A (climatiseurs, chauffe-eau, cuisson)", "U", 12000) \
    .ligne("Attentes climatiseurs RDC (3 chambres + salon)", 4).ligne("Attentes climatiseurs R+1 (2 × 2)", 4) \
    .ligne("Chauffe-eau", LOG).ligne("Cuisson", LOG)
art("10.5", "Brasseur d'air (ventilateur plafonnier) avec commande", "U", 20000) \
    .ligne("RDC (3 chambres + 2 salon)", 5).ligne("R+1 (2 × 2)", 4)
art("10.6", "Extracteur d'air (salon RDC, SDB B) et hottes aspirantes (cuisines R+1)", "U", 18000) \
    .ligne("Salon RDC + SDB B + 2 hottes", 4)
art("10.7", "Branchement EDD, coffrets compteurs (3) et colonne montante", "ens", 250000).ligne("Forfait", 1)
art("10.8", "Mise à la terre (câblette, piquet, barrette de coupure)", "ens", 60000).ligne("Forfait", 1)
art("10.9", "Sonnette / interphone par logement", "U", 8000).ligne("1 par logement", LOG)

# ---------------------------------------------------------------- LOT 11
a = Article("11.1", "Peinture vinylique intérieure 2 couches sur murs (après impression)", "m²", 1500)
a.formule("Enduit intérieur (06.2) - faïence (07.3)", Q("06.2") - Q("07.3"), "={06.2}-{07.3}")
ARTICLES.append(a)
INDEX["11.1"] = a
a = Article("11.2", "Peinture vinylique sur plafonds 2 couches", "m²", 1600)
a.formule("Égal à l'enduit des plafonds (06.3)", Q("06.3"), "={06.3}")
ARTICLES.append(a)
INDEX["11.2"] = a
a = Article("11.3", "Peinture acrylique de façade (pliolite) 2 couches", "m²", 2000)
a.formule("Égal à l'enduit extérieur (06.1)", Q("06.1"), "={06.1}")
ARTICLES.append(a)
INDEX["11.3"] = a

# ---------------------------------------------------------------- LOT 12
art("12.1", "Fosse septique en béton armé 8 m³ (3 logements) avec tampons de visite", "U", 750000) \
    .ligne("Fosse", 1)
art("12.2", "Puisard d'épandage (buses perforées + gravier)", "U", 300000).ligne("Puisard", 1)
art("12.3", "Regards de visite 40×40 en béton avec tampons", "U", 25000).ligne("Regards EU / EV / EP", 4)
art("12.4", "Canalisations PVC DN110 / DN125 enterrées (EU, EV, EP) y compris fouilles et lit de sable", "ml", 5000) \
    .ligne("Réseau extérieur", 1, 22.0)
art("12.5", "Branchement au réseau d'eau ONEAD et compteurs divisionnaires (3)", "ens", 150000).ligne("Forfait", 1)
art("12.6", "Trottoir périphérique en béton dosé à 300 kg/m³ ép. 8 cm (façades libres)", "m²", 6000) \
    .ligne("Façade principale", 1, 12.00, 1.00).ligne("Façade gauche (hors escalier)", 1, 1.66, 1.20)
art("12.7", "Nettoyage général, repli et dossier des ouvrages exécutés", "ens", 150000).ligne("Forfait", 1)

# ordre final : par lot puis par code
ORDRE_LOT = {c: i for i, (c, _) in enumerate(LOTS)}


def cle(a):
    lot, num = a.code.split(".")
    return (ORDRE_LOT[lot], int(num))


ARTICLES.sort(key=cle)

# ====================================================================== Excel
FONT = "Arial"
GRIS = PatternFill("solid", fgColor="D9D9D9")
BLEU = PatternFill("solid", fgColor="1F4E78")
BLEU_C = PatternFill("solid", fgColor="DDEBF7")
JAUNE = PatternFill("solid", fgColor="FFFF00")
VERT_C = PatternFill("solid", fgColor="E2EFDA")
fin = Side(style="thin", color="808080")
BORD = Border(left=fin, right=fin, top=fin, bottom=fin)
F_DJF = '#,##0 "DJF"'
F_Q = '#,##0.00'
F_D = '0.00'


def style_cellule(c, gras=False, fond=None, fmt=None, align=None, couleur=None, taille=10, italique=False):
    c.font = Font(name=FONT, bold=gras, size=taille, color=couleur, italic=italique)
    c.border = BORD
    if fond:
        c.fill = fond
    if fmt:
        c.number_format = fmt
    if align:
        c.alignment = align


AL_G = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
AL_D = Alignment(horizontal="right", vertical="center")


def mise_en_page(ws, paysage=False, titres=None):
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "landscape" if paysage else "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.5
    ws.page_margins.top = ws.page_margins.bottom = 0.6
    if titres:
        ws.print_title_rows = titres
    ws.oddFooter.center.text = "Page &P / &N"
    ws.oddFooter.left.text = "Maison R+1 - 2 appartements F2 - Avant-projet"
    ws.oddFooter.right.text = "Prix estimatifs à actualiser"


wb = Workbook()
ws_g = wb.active
ws_g.title = "Page de garde"
ws_m = wb.create_sheet("Avant-métré")
ws_d = wb.create_sheet("DQE")
ws_r = wb.create_sheet("Récapitulatif")

# ---------------------------------------------------------------- Avant-métré
ws = ws_m
largeurs = [9, 62, 7, 10, 11, 11, 11, 13, 30]
for i, w in enumerate(largeurs, start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.merge_cells("A1:I1")
ws["A1"] = "AVANT-MÉTRÉ - Maison R+1 (RDC familial + 2 appartements F2) - Djibouti"
ws["A1"].font = Font(name=FONT, bold=True, size=14, color="1F4E78")
ws.merge_cells("A2:I2")
ws["A2"] = ("Dimensions issues de donnees_projet.json (identiques aux plans DXF). Quantité = produit des facteurs "
            "renseignés (formule visible). Unités : m, m², m³, ml, U, ens.")
ws["A2"].font = Font(name=FONT, italic=True, size=9)
ent = ["N°", "Désignation / détail du calcul", "Unité", "Nombre", "Longueur (m)", "Largeur (m)", "Hauteur (m)",
       "Quantité", "Observations"]
for j, t in enumerate(ent, start=1):
    c = ws.cell(row=4, column=j, value=t)
    style_cellule(c, gras=True, fond=BLEU, align=AL_C, couleur="FFFFFF")
ws.row_dimensions[4].height = 30
ws.freeze_panes = "C5"
# pré-calcul des lignes « Total article » (pour les formules croisées)
CELLULE_TOTAL = {}
_r = 5
for code_lot, _ in LOTS:
    _r += 1
    for a in [x for x in ARTICLES if x.lot == code_lot]:
        _r += 1 + len(a.details)
        CELLULE_TOTAL[a.code] = f"'Avant-métré'!H{_r}"
        _r += 1
row = 5
QTE_PY = {}
for code_lot, nom_lot in LOTS:
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=9)
    c = ws.cell(row=row, column=1, value=f"LOT {code_lot} - {nom_lot.upper()}")
    for j in range(1, 10):
        style_cellule(ws.cell(row=row, column=j), gras=True, fond=BLEU_C)
    c.font = Font(name=FONT, bold=True, size=11, color="1F4E78")
    row += 1
    for a in [x for x in ARTICLES if x.lot == code_lot]:
        ws.cell(row=row, column=1, value=a.code)
        ws.cell(row=row, column=2, value=a.designation)
        ws.cell(row=row, column=3, value=a.unite)
        for j in range(1, 10):
            style_cellule(ws.cell(row=row, column=j), gras=True, fond=GRIS, align=AL_G if j == 2 else AL_C)
        ws.row_dimensions[row].height = 28 if len(a.designation) > 70 else 16
        row += 1
        debut = row
        for d in a.details:
            if d[0] == "=":
                ws.cell(row=row, column=2, value=d[1])
                f = d[3]
                for k, cel in CELLULE_TOTAL.items():
                    f = f.replace("{" + k + "}", cel)
                ws.cell(row=row, column=8, value=f)
                ws.cell(row=row, column=9, value="Calcul à partir d'autres articles")
            else:
                lib, n, L, l, h = d
                ws.cell(row=row, column=2, value="   " + lib)
                for j, v in zip((4, 5, 6, 7), (n, L, l, h)):
                    if v is not None:
                        ws.cell(row=row, column=j, value=round(v, 3))
                ws.cell(row=row, column=8, value=f"=PRODUCT(D{row}:G{row})")
            for j in range(1, 10):
                cc = ws.cell(row=row, column=j)
                style_cellule(cc, align=AL_G if j in (2, 9) else AL_D,
                              fmt=F_Q if j == 8 else (F_D if j in (5, 6, 7) else None))
            ws.cell(row=row, column=9).font = Font(name=FONT, size=8, italic=True)
            row += 1
        fin_ = row - 1
        ws.cell(row=row, column=2, value=f"Total article {a.code}")
        ws.cell(row=row, column=3, value=a.unite)
        ws.cell(row=row, column=8, value=f"=ROUND(SUM(H{debut}:H{fin_}),2)")
        for j in range(1, 10):
            style_cellule(ws.cell(row=row, column=j), gras=True, fond=VERT_C,
                          align=AL_D if j != 2 else Alignment(horizontal="right"), fmt=F_Q if j == 8 else None)
        assert CELLULE_TOTAL[a.code] == f"'Avant-métré'!H{row}"
        QTE_PY[a.code] = arrondi(a.quantite(), 2)
        row += 1
mise_en_page(ws, paysage=True, titres="4:4")

# ---------------------------------------------------------------- DQE
ws = ws_d
largeurs = [8, 70, 7, 12, 16, 18, 24]
for i, w in enumerate(largeurs, start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.merge_cells("A1:G1")
ws["A1"] = "DEVIS QUANTITATIF ESTIMATIF (DQE) - Maison R+1 (RDC + 2 appartements F2) - Djibouti"
ws["A1"].font = Font(name=FONT, bold=True, size=14, color="1F4E78")
ws.merge_cells("A2:G2")
ws["A2"] = ("Quantités liées à l'onglet « Avant-métré ». Cellules jaunes : Prix estimatif à actualiser "
            "(estimations DJF, fin 2026, hors aléas). Montants en francs djiboutiens (DJF).")
ws["A2"].font = Font(name=FONT, italic=True, size=9)
ent = ["N°", "Désignation des ouvrages", "Unité", "Quantité", "Prix unitaire (DJF)", "Montant (DJF)", "Observation"]
for j, t in enumerate(ent, start=1):
    style_cellule(ws.cell(row=4, column=j, value=t), gras=True, fond=BLEU, align=AL_C, couleur="FFFFFF")
ws.row_dimensions[4].height = 30
ws.freeze_panes = "C5"
row = 5
SOUS_TOTAL = {}
for code_lot, nom_lot in LOTS:
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=7)
    ws.cell(row=row, column=1, value=f"LOT {code_lot} - {nom_lot.upper()}")
    for j in range(1, 8):
        style_cellule(ws.cell(row=row, column=j), gras=True, fond=BLEU_C)
    ws.cell(row=row, column=1).font = Font(name=FONT, bold=True, size=11, color="1F4E78")
    row += 1
    debut = row
    for a in [x for x in ARTICLES if x.lot == code_lot]:
        ws.cell(row=row, column=1, value=a.code)
        ws.cell(row=row, column=2, value=a.designation)
        ws.cell(row=row, column=3, value=a.unite)
        ws.cell(row=row, column=4, value=f"={CELLULE_TOTAL[a.code]}")
        ws.cell(row=row, column=5, value=a.prix)
        ws.cell(row=row, column=6, value=f"=ROUND(D{row}*E{row},0)")
        ws.cell(row=row, column=7, value="Prix estimatif à actualiser")
        for j in range(1, 8):
            style_cellule(ws.cell(row=row, column=j), align=AL_G if j in (2, 7) else (AL_C if j in (1, 3) else AL_D),
                          fmt={4: F_Q, 5: F_DJF, 6: F_DJF}.get(j))
        ws.cell(row=row, column=5).fill = JAUNE
        ws.cell(row=row, column=7).font = Font(name=FONT, size=8, italic=True, color="7F6000")
        ws.row_dimensions[row].height = 30 if len(a.designation) > 75 else 16
        row += 1
    ws.cell(row=row, column=2, value=f"Sous-total lot {code_lot} - {nom_lot}")
    ws.cell(row=row, column=6, value=f"=SUM(F{debut}:F{row-1})")
    for j in range(1, 8):
        style_cellule(ws.cell(row=row, column=j), gras=True, fond=VERT_C, fmt=F_DJF if j == 6 else None,
                      align=AL_D if j == 6 else AL_G)
    SOUS_TOTAL[code_lot] = f"DQE!F{row}"
    row += 2
ws.cell(row=row, column=2, value="TOTAL GÉNÉRAL HORS TAXES (HT)")
ws.cell(row=row, column=6, value="=" + "+".join(v.replace("DQE!", "") for v in SOUS_TOTAL.values()))
for j in range(1, 8):
    style_cellule(ws.cell(row=row, column=j), gras=True, fond=GRIS, fmt=F_DJF if j == 6 else None, taille=11,
                  align=AL_D if j == 6 else AL_G)
TOTAL_HT_DQE = f"DQE!F{row}"
mise_en_page(ws, paysage=False, titres="4:4")

# ---------------------------------------------------------------- Récapitulatif
ws = ws_r
for i, w in enumerate([10, 52, 22, 12], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.merge_cells("A1:D1")
ws["A1"] = "RÉCAPITULATIF PAR LOT"
ws["A1"].font = Font(name=FONT, bold=True, size=14, color="1F4E78")
ws.merge_cells("A2:D2")
ws["A2"] = "Maison R+1 (RDC familial + 2 appartements F2) - Djibouti - Avant-projet"
ws["A2"].font = Font(name=FONT, italic=True, size=10)
for j, t in enumerate(["Lot", "Désignation", "Montant HT (DJF)", "Part (%)"], start=1):
    style_cellule(ws.cell(row=4, column=j, value=t), gras=True, fond=BLEU, align=AL_C, couleur="FFFFFF")
row = 5
r0 = row
n_lots = len(LOTS)
for code_lot, nom_lot in LOTS:
    ws.cell(row=row, column=1, value=code_lot)
    ws.cell(row=row, column=2, value=nom_lot)
    ws.cell(row=row, column=3, value=f"={SOUS_TOTAL[code_lot]}")
    ws.cell(row=row, column=4, value=f"=C{row}/$C${r0 + n_lots}")
    for j in range(1, 5):
        style_cellule(ws.cell(row=row, column=j), fmt={3: F_DJF, 4: "0.0%"}.get(j),
                      align=AL_C if j in (1, 4) else (AL_D if j == 3 else AL_G))
    row += 1
R_HT = row
ws.cell(row=row, column=2, value="TOTAL HORS TAXES (HT)")
ws.cell(row=row, column=3, value=f"=SUM(C{r0}:C{row-1})")
ws.cell(row=row, column=4, value=f"=SUM(D{r0}:D{row-1})")
for j in range(1, 5):
    style_cellule(ws.cell(row=row, column=j), gras=True, fond=GRIS, fmt={3: F_DJF, 4: "0.0%"}.get(j), align=AL_D)
row += 1
R_TX = row
ws.cell(row=row, column=2, value="Taux de TVA (paramètre - À CONFIRMER selon le régime applicable)")
ws.cell(row=row, column=3, value=D["prix"]["TVA"])
for j in range(1, 5):
    style_cellule(ws.cell(row=row, column=j), fmt="0.0%" if j == 3 else None, align=AL_D if j == 3 else AL_G)
ws.cell(row=row, column=3).fill = JAUNE
row += 1
R_TVA = row
ws.cell(row=row, column=2, value="Montant de la TVA")
ws.cell(row=row, column=3, value=f"=ROUND(C{R_HT}*C{R_TX},0)")
for j in range(1, 5):
    style_cellule(ws.cell(row=row, column=j), fmt=F_DJF if j == 3 else None, align=AL_D if j == 3 else AL_G)
row += 1
R_TTC = row
ws.cell(row=row, column=2, value="TOTAL TOUTES TAXES COMPRISES (TTC)")
ws.cell(row=row, column=3, value=f"=C{R_HT}+C{R_TVA}")
for j in range(1, 5):
    style_cellule(ws.cell(row=row, column=j), gras=True, fond=BLEU_C, fmt=F_DJF if j == 3 else None, taille=12,
                  align=AL_D if j == 3 else AL_G)
row += 2
R_CTRL = row
ws.cell(row=row, column=2, value="Contrôle : total HT de l'onglet DQE")
ws.cell(row=row, column=3, value=f"={TOTAL_HT_DQE}")
ws.cell(row=row, column=4, value=f'=IF(ABS(C{row}-C{R_HT})<1,"OK","ÉCART")')
for j in range(2, 5):
    style_cellule(ws.cell(row=row, column=j), fmt=F_DJF if j == 3 else None, align=AL_D if j == 3 else AL_G,
                  italique=True)
row += 1
S_PLANCHER_BRUTE = 2 * 96.0
ws.cell(row=row, column=2, value="Surface de plancher brute (2 niveaux × 96,00 m²)")
ws.cell(row=row, column=3, value=S_PLANCHER_BRUTE)
for j in range(2, 4):
    style_cellule(ws.cell(row=row, column=j), fmt='0.00 "m²"' if j == 3 else None, align=AL_D if j == 3 else AL_G)
row += 1
ws.cell(row=row, column=2, value="Ratio indicatif HT / m² de plancher")
ws.cell(row=row, column=3, value=f"=ROUND(C{R_HT}/C{row-1},0)")
for j in range(2, 4):
    style_cellule(ws.cell(row=row, column=j), fmt='#,##0 "DJF/m²"' if j == 3 else None, align=AL_D if j == 3 else AL_G)
row += 2
for t in ["Prix unitaires : estimations en DJF (marché djiboutien, fin 2026) à actualiser par consultation d'entreprises.",
          "Avant-projet : quantités à recaler sur les plans d'exécution validés par un bureau d'études.",
          "Non compris : étude de sol (provision au lot 00), honoraires, permis, raccordements définitifs des "
          "concessionnaires, aléas."]:
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    ws.cell(row=row, column=1, value=t).font = Font(name=FONT, italic=True, size=9)
    ws.cell(row=row, column=1).alignment = AL_G
    ws.row_dimensions[row].height = 26
    row += 1
ws.freeze_panes = "A5"
mise_en_page(ws, paysage=False, titres="4:4")

# ---------------------------------------------------------------- Page de garde
ws = ws_g
ws.column_dimensions["A"].width = 4
ws.column_dimensions["B"].width = 34
ws.column_dimensions["C"].width = 58
ws.merge_cells("B2:C2")
ws["B2"] = "DOSSIER D'AVANT-PROJET"
ws["B2"].font = Font(name=FONT, bold=True, size=18, color="1F4E78")
ws.merge_cells("B3:C3")
ws["B3"] = "AVANT-MÉTRÉ ET DEVIS QUANTITATIF ESTIMATIF (DQE)"
ws["B3"].font = Font(name=FONT, bold=True, size=14)
infos = [
    ("Projet", D["projet"]["nom"]),
    ("Maître d'ouvrage", "À compléter"),
    ("Lieu", D["projet"]["lieu"]),
    ("Phase", D["projet"]["phase"]),
    ("Date", D["projet"]["date"]),
    ("Indice", D["projet"]["indice"]),
    ("Emprise bâtie", "12,00 × 8,00 = 96,00 m² (escalier extérieur en plus)"),
    ("Niveaux", "RDC (logement familial) + R+1 (2 appartements F2 identiques) + toiture-terrasse"),
    ("Montant total HT", f"='Récapitulatif'!C{R_HT}"),
    ("Taux de TVA (à confirmer)", f"='Récapitulatif'!C{R_TX}"),
    ("Montant total TTC", f"='Récapitulatif'!C{R_TTC}"),
    ("Établi par", "Ingénieur génie civil (IA) - à vérifier"),
    ("Vérifié par", "………………………"),
]
r = 6
for k, v in infos:
    a1 = ws.cell(row=r, column=2, value=k)
    b1 = ws.cell(row=r, column=3, value=v)
    style_cellule(a1, gras=True, fond=BLEU_C, align=AL_G)
    style_cellule(b1, align=AL_G, fmt=F_DJF if "Montant" in k else ("0.0%" if "TVA" in k else None),
                  gras="Montant" in k)
    ws.row_dimensions[r].height = 20
    r += 1
r += 1
ws.merge_cells(start_row=r, start_column=2, end_row=r + 2, end_column=3)
ws.cell(row=r, column=2, value=("AVANT-PROJET : quantités et prix estimatifs. Le prédimensionnement doit être vérifié "
                                "par un ingénieur qualifié / bureau d'études avant toute construction. Prix unitaires "
                                "à actualiser par consultation d'entreprises."))
ws.cell(row=r, column=2).font = Font(name=FONT, bold=True, size=10, color="C00000")
ws.cell(row=r, column=2).alignment = AL_G
mise_en_page(ws)

wb.save(SORTIE)

# ---------------------------------------------------------------- contrôle Python
total_ht = 0
par_lot = {}
for a in ARTICLES:
    m = arrondi(arrondi(a.quantite(), 2) * a.prix, 0)
    par_lot[a.lot] = par_lot.get(a.lot, 0) + m
    total_ht += m
RESUME = {
    "total_ht": total_ht,
    "tva": round(total_ht * D["prix"]["TVA"], 0),
    "par_lot": par_lot,
    "qte": QTE_PY,
}
RESUME["total_ttc"] = RESUME["total_ht"] + RESUME["tva"]
beton = sum(QTE_PY[c] for c in ("02.2", "02.3", "02.4", "02.5", "02.9", "03.1", "03.2", "03.3", "03.4", "03.5",
                                "03.6", "03.9", "03.10", "03.11", "03.12"))
plancher_cc = QTE_PY["03.7"] + QTE_PY["03.8"]
RESUME["beton_arme_m3"] = round(beton, 2)
RESUME["plancher_cc_m2"] = round(plancher_cc, 2)
RESUME["maconnerie_m2"] = round(QTE_PY["04.1"] + QTE_PY["04.2"] + QTE_PY["04.3"], 2)

if __name__ == "__main__":
    print("Fichier écrit :", SORTIE)
    print("Articles :", len(ARTICLES))
    for code_lot, nom in LOTS:
        print(f"  Lot {code_lot} {nom:35s} {par_lot.get(code_lot, 0):>14,.0f} DJF")
    print(f"Total HT  : {total_ht:,.0f} DJF")
    print(f"TVA       : {RESUME['tva']:,.0f} DJF")
    print(f"Total TTC : {RESUME['total_ttc']:,.0f} DJF")
    print("Béton armé (fondations + élévations, hors propreté et dalles à corps creux) :", RESUME["beton_arme_m3"], "m³")
    print("Planchers corps creux :", RESUME["plancher_cc_m2"], "m² ; maçonnerie agglos :", RESUME["maconnerie_m2"], "m²")
