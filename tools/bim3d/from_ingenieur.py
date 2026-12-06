#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert the civil engineer's livrables/<projet>/donnees_projet.json into a BIM model
(modele_bim.json) dressed in a Djibouti architectural style.

Usage:
    python3 tools/bim3d/from_ingenieur.py livrables/<projet>/donnees_projet.json
            [--preset djibouti_moderne|djibouti_traditionnel|djibouti_contemporain]
            [--set arches=ground_floor --set water_tank=false ...]
            [--out livrables/<projet>/3D_BIM/modele_bim.json]

Then: python3 tools/bim3d/build.py livrables/<projet>/3D_BIM/modele_bim.json

What it reads (keys written by ingenieur-genie-civil): projet, niveaux (+ optional etages),
axes, structure, poteaux, poteaux_escalier, escalier, murs{niveau:[rect…]}, ouvertures,
menuiseries, pieces, lanterneau, courette, parcelle_hypothese, terrasse_accessible.
Anything it cannot read is reported in "warnings"; the agent then edits modele_bim.json by hand.

Levels: projects with RDC or RDC + R+1 are read from the 'niveaux' keys. For any other case the dossier
needs an 'etages' list, lowest first (metres, ±0.00 = finished ground floor):
    "etages": [{"nom": "RDC", "sol_fini": 0.00, "dalle_haute": 3.00, "ep_dalle": 0.20, "hsp": 2.80},
               {"nom": "R+1", "sol_fini": 3.06, "dalle_haute": 6.06, "ep_dalle": 0.20, "hsp": 2.80}]
'murs' must then have one key per 'nom'.
"""
import argparse
import json
import math
import os
import sys

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 0.011


def load_style(preset, overrides):
    with open(os.path.join(HERE, "djibouti_style.json"), encoding="utf-8") as fh:
        kit = json.load(fh)
    if preset not in kit["presets"]:
        sys.exit(f"Unknown preset {preset}. Choose: {', '.join(kit['presets'])}")
    opt = dict(kit["presets"][preset])
    for kv in overrides:
        k, v = kv.split("=", 1)
        try:
            v = json.loads(v)
        except Exception:
            pass
        opt[k] = v
    return kit["materials"], opt


# ------------------------------------------------------------------ storeys
def storeys_from(d, warnings):
    """Return list of dict(name, floor (finished floor), struct (top of structural floor),
    top (top of slab above), slab (slab thickness above), hsp)."""
    n = d.get("niveaux", {})
    if d.get("etages"):
        out = []
        for e in d["etages"]:
            out.append(dict(name=e["nom"], floor=float(e["sol_fini"]),
                            struct=float(e.get("dessus_structure", e["sol_fini"] - n.get("ep_chape_carrelage", 0.06))),
                            top=float(e["dalle_haute"]), slab=float(e.get("ep_dalle", n.get("ep_plancher", 0.20))),
                            hsp=float(e.get("hsp", n.get("HSP", 2.80)))))
        return out
    levels = list(d["murs"].keys())
    chape = float(n.get("ep_chape_carrelage", 0.06))
    ep = float(n.get("ep_plancher", 0.20))
    if levels == ["RDC"]:
        top = float(n.get("dessus_dalle_PH_RDC", n.get("dessus_dalle_terrasse", 3.0)))
        return [dict(name="RDC", floor=0.0, struct=-chape, top=top, slab=ep, hsp=float(n.get("HSP", top - ep)))]
    if levels == ["RDC", "R+1"]:
        return [dict(name="RDC", floor=0.0, struct=-chape, top=float(n["dessus_dalle_PH_RDC"]), slab=ep,
                     hsp=float(n.get("HSP", 2.8))),
                dict(name="R+1", floor=float(n["sol_fini_R1"]), struct=float(n["dessus_dalle_PH_RDC"]),
                     top=float(n["dessus_dalle_terrasse"]), slab=ep, hsp=float(n.get("HSP", 2.8)))]
    sys.exit("donnees_projet.json: add an 'etages' list "
             "[{nom, sol_fini, dalle_haute, ep_dalle, hsp}] for this number of levels.")


# ------------------------------------------------------------------ helpers
def wall_axis(rect):
    x1, y1, x2, y2 = rect
    if (x2 - x1) >= (y2 - y1):
        yc = (y1 + y2) / 2
        return "H", (x1, yc), (x2, yc), y2 - y1, x1
    xc = (x1 + x2) / 2
    return "V", (xc, y1), (xc, y2), x2 - x1, y1


def is_door(rep):
    return rep.upper().startswith("P")


def side_of(fp, ext_zones, mid, normal_left, dist):
    """'left' / 'right' = side of the wall (relative to its direction) that is outdoors, or None."""
    res = []
    for side, sgn in (("left", 1), ("right", -1)):
        p = Point(mid[0] + sgn * normal_left[0] * dist, mid[1] + sgn * normal_left[1] * dist)
        outdoor = (not fp.contains(p)) or any(z.contains(p) for z in ext_zones)
        res.append((side, outdoor))
    outs = [s for s, o in res if o]
    return outs[0] if len(outs) == 1 else None


# ------------------------------------------------------------------ main conversion
def convert(d, preset, overrides):
    mats, opt = load_style(preset, overrides)
    W = []  # warnings
    pj = d["projet"]
    n = d.get("niveaux", {})
    ST = d.get("structure", {})
    code = pj["code"]
    storeys = storeys_from(d, W)
    by_name = {s["name"]: s for s in storeys}
    TN = float(n.get("TN", -0.20))
    menus = d.get("menuiseries", {})

    # footprint
    all_rects = [m["rect"] for m in d["murs"][storeys[0]["name"]]]
    if d.get("emprise"):
        fp = Polygon(d["emprise"])
    else:
        fp = unary_union([box(*r) for r in all_rects]).envelope
    fpx0, fpy0, fpx1, fpy1 = fp.bounds
    ext_zones = []
    for lvl, ps in d.get("pieces", {}).items():
        for p in ps:
            if p.get("exterieur"):
                ext_zones.append(Polygon(p["zone"]))
    court = box(*d["courette"]["rect"]) if d.get("courette") else None

    model = {
        "project": {"code": code, "name": pj.get("nom", code), "site": pj.get("lieu", "Djibouti"),
                    "date": pj.get("date"), "description": f"Maquette BIM – {pj.get('phase', 'avant-projet')}",
                    "source": "livrables/%s/donnees_projet.json" % code},
        "style": {"preset": preset, "options": opt, "choices": {}},
        "materials": mats,
        "storeys": [],
        "walls": [], "openings": [], "slabs": [], "columns": [], "beams": [], "footings": [],
        "stairs": [], "railings": [], "spaces": [], "elements": [],
        "ground_z": TN,
        "warnings": W,
    }
    ch = model["style"]["choices"]
    ch["Style"] = opt["description"]

    # storeys (+ foundations + roof)
    fond = float(n.get("fond_fouille", -1.20))
    model["storeys"].append({"name": "Fondations", "elevation": fond, "long_name": "Fondations et longrines"})
    for s in storeys:
        model["storeys"].append({"name": s["name"], "elevation": s["floor"]})
    roof_name = "Terrasse"
    model["storeys"].append({"name": roof_name, "elevation": storeys[-1]["top"], "long_name": "Toiture-terrasse"})

    # ------------------------------------------------ structure grid
    axes_x = sorted(d.get("axes", {}).get("X", {}).values())
    axes_y = sorted(d.get("axes", {}).get("Y", {}).values())
    pt1 = ST.get("poutre_Pt1", {"b": 0.2, "h": 0.4, "sens": "Y"})
    pt2 = ST.get("poutre_Pt2", {"b": 0.2, "h": 0.35})
    beam_y = pt1 if pt1.get("sens", "Y") == "Y" else pt2
    beam_x = pt2 if beam_y is pt1 else pt1

    def beam_depth_over(orient, axis_coord):
        lines = axes_x if orient == "V" else axes_y
        if any(abs(axis_coord - v) < TOL for v in lines):
            return (beam_y if orient == "V" else beam_x)["h"]
        return None

    # ------------------------------------------------ walls + openings
    wall_index = {}
    facade_walls = {}
    for s in storeys:
        for m in d["murs"][s["name"]]:
            orient, a, b, t, origin = wall_axis(m["rect"])
            axis_c = a[1] if orient == "H" else a[0]
            bd = beam_depth_over(orient, axis_c)
            z1 = s["top"] - (bd if bd else s["slab"])
            direction = (1, 0) if orient == "H" else (0, 1)
            nl = (-direction[1], direction[0])
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            ext = bool(m.get("ext"))
            mitoyen = "mitoyen" in m.get("nom", "").lower()
            esid = side_of(fp, ext_zones, mid, nl, t / 2 + 0.25) if ext else None
            w = {"id": m["id"], "name": m.get("nom", m["id"]), "storey": s["name"], "start": list(a), "end": list(b),
                 "thickness": t, "z0": s["struct"], "z1": z1, "external": ext,
                 "load_bearing": ext or t >= 0.15, "material": opt["wall_material"]}
            if esid:
                w["exterior_side"] = esid
            if ext and not mitoyen and esid:
                bands = []
                if z1 < s["top"] - 0.01:  # rendered skin over the beam / slab edge, flush with the facade
                    bands.append({"z0": z1, "z1": s["top"], "material": opt["wall_material"], "thickness": 0.012})
                if s is storeys[0] and opt.get("plinth_height"):
                    bands.append({"z0": TN, "z1": opt["plinth_height"], "material": opt["plinth_material"], "thickness": 0.02})
                if s is not storeys[0] and opt.get("floor_band"):
                    prev = storeys[storeys.index(s) - 1]
                    bands.append({"z0": prev["top"] - prev["slab"], "z1": s["struct"] + 0.25,
                                  "material": opt["accent_material"], "thickness": 0.025})
                if bands:
                    w["bands"] = bands
                    if s is storeys[0]:
                        w["z0"] = min(w["z0"], TN)
                facade_walls.setdefault(s["name"], []).append(m["id"])
            model["walls"].append(w)
            wall_index[m["id"]] = (w, orient, origin, s)

    for o in d.get("ouvertures", []):
        if o["mur"] not in wall_index:
            W.append(f"Ouverture {o['id']} : mur {o['mur']} introuvable")
            continue
        w, orient, origin, s = wall_index[o["mur"]]
        rep = o.get("repere", o["id"])
        door = is_door(rep)
        width = o["fin"] - o["debut"]
        off = o["debut"] - origin
        direction = (1, 0) if orient == "H" else (0, 1)
        nl = (-direction[1], direction[0])
        c = (o["debut"] + o["fin"]) / 2
        mid = (c, w["start"][1]) if orient == "H" else (w["start"][0], c)
        esid = side_of(fp, ext_zones, mid, nl, w["thickness"] / 2 + 0.25)
        info = menus.get(rep, {})
        des = info.get("designation", "")
        ob = {"id": o["id"], "wall": o["mur"], "kind": "door" if door else "window", "offset": round(off, 4),
              "width": round(width, 4), "z0": s["floor"] + float(o.get("allege", 0.0)), "height": float(o["h"]),
              "name": f"{rep} – {o.get('local', '')}".strip(" –"), "type_ref": rep, "designation": des or None,
              "external": bool(esid), "frame": opt["window_frame"]}
        if esid:
            ob["exterior_side"] = esid
        imprime = "imprim" in des.lower() or rep in ("F5",)
        ob["glass"] = "vitrage_imprime" if imprime else "vitrage"
        if door:
            ob["panel"] = "porte_bois"
            if esid:
                ob["panel"] = opt["external_door_material"]
                ob["frame"] = opt["external_door_material"]
            if "vitr" in des.lower():
                ob["glazed"] = True
            if o.get("charniere") == "double" or "2 vantaux" in des:
                ob["double"] = True
        if esid:
            arches = opt.get("arches", "none")
            entrance = door and s is storeys[0] and rep.upper().startswith("PE")
            if (arches == "entrance" and entrance) or (arches == "ground_floor" and s is storeys[0]) or arches == "all":
                ob["shape"] = "arch" if (ob["height"] - width / 2) > 0.9 * ob["height"] / 2 else "segmental"
            if not door:
                if opt.get("grilles") == "exterior" and ("grille" in des.lower() or opt.get("grilles_all", True)) and ob["height"] >= 0.8:
                    ob["grille"] = True
                    ob["grille_material"] = opt["grille_material"]
                if opt.get("window_canopy") and opt.get("canopy_depth", 0) > 0:
                    ob["canopy"] = {"depth": opt["canopy_depth"], "material": "beton_peint"}
            elif opt.get("entrance_canopy_depth", 0) > 0:
                ob["canopy"] = {"depth": opt["entrance_canopy_depth"], "overhang": 0.3, "material": "beton_peint"}
            if opt.get("window_surround"):
                ob["surround"] = {"width": 0.12, "material": opt["accent_material"]}
        model["openings"].append(ob)

    ch["Ouvertures"] = {"entrance": "arc en plein cintre sur la porte d'entrée",
                        "ground_floor": "arcs sur toutes les ouvertures extérieures du RDC",
                        "all": "arcs sur toutes les ouvertures extérieures", "none": "baies rectangulaires"}[opt["arches"]]
    if opt.get("window_canopy"):
        ch["Protection solaire"] = f"casquettes béton de {opt['canopy_depth']:.2f} m au-dessus des fenêtres extérieures"
    if opt.get("grilles") == "exterior":
        ch["Sécurité"] = "grilles de défense sur les fenêtres extérieures"

    # ------------------------------------------------ slabs
    fp_outline = [list(c) for c in list(fp.exterior.coords)[:-1]]
    base = storeys[0]
    model["slabs"].append({"id": "DALLAGE", "name": "Dallage RDC sur hérisson", "storey": base["name"], "kind": "BASESLAB",
                           "outline": fp_outline, "z_top": base["struct"],
                           "thickness": float(n.get("ep_dallage", 0.10)), "material": "beton_arme"})
    holes_by_level = {}
    if d.get("lanterneau"):
        lt = d["lanterneau"]["rect"]
        holes_by_level.setdefault(storeys[0]["name"], []).append(lt)
    if court is not None:
        # courtyard open to the sky above the level(s) where it is an exterior room
        lvl_c = [lvl for lvl, ps in d.get("pieces", {}).items() if any(p.get("exterieur") for p in ps)]
        for lvl in lvl_c:
            holes_by_level.setdefault(lvl, []).append(list(court.bounds))
    for i, s in enumerate(storeys):
        last = i == len(storeys) - 1
        holes = [[[h[0], h[1]], [h[2], h[1]], [h[2], h[3]], [h[0], h[3]]] for h in holes_by_level.get(s["name"], [])]
        model["slabs"].append({"id": f"PH_{s['name']}", "storey": roof_name if last else storeys[i + 1]["name"],
                               "name": "Dalle de toiture-terrasse (corps creux 16+4)" if last else f"Plancher haut {s['name']} (corps creux 16+4)",
                               "kind": "ROOF" if last else "FLOOR", "outline": fp_outline, "holes": holes,
                               "z_top": s["top"], "thickness": s["slab"],
                               "material": "dalle_terrasse" if last else "beton_arme"})
        if not last:
            # finished floor screed of the next level (visual)
            nxt = storeys[i + 1]
            if nxt["floor"] - s["top"] > 0.01:
                model["slabs"].append({"id": f"CHAPE_{nxt['name']}", "storey": nxt["name"], "kind": "FLOOR",
                                       "name": f"Chape + carrelage {nxt['name']}", "outline": fp_outline, "holes": holes,
                                       "z_top": nxt["floor"], "thickness": nxt["floor"] - s["top"],
                                       "material": "chape_carrelage"})

    # ------------------------------------------------ columns, footings, beams, longrines
    sem = ST.get("semelles", {})
    pot = ST.get("poteau", [0.2, 0.2])
    ep_prop = float(n.get("ep_beton_proprete", 0.05))
    cols = d.get("poteaux", [])
    for p in cols + d.get("poteaux_escalier", []):
        S = sem.get(p.get("semelle"), {"B": 1.0, "h": 0.30})
        zf = fond + ep_prop
        model["footings"].append({"id": f"{p.get('semelle', 'S')}-{p['id']}", "name": f"Semelle {p.get('semelle', '')} sous {p['id']}",
                                  "storey": "Fondations", "kind": "PAD_FOOTING", "x": p["x"], "y": p["y"],
                                  "bx": S["B"], "by": S["B"], "z0": zf, "h": S["h"], "material": "beton_arme"})
        z0 = zf + S["h"]
        if "haut" in p:
            model["columns"].append({"id": p["id"], "name": f"Poteau {p['id']} (escalier)", "storey": storeys[0]["name"],
                                     "x": p["x"], "y": p["y"], "b": pot[0], "h": pot[1], "z0": z0, "z1": float(p["haut"])})
            continue
        for i, s in enumerate(storeys):
            model["columns"].append({"id": f"{p['id']}-{s['name']}", "name": f"Poteau {p['id']} {s['name']}",
                                     "storey": s["name"], "x": p["x"], "y": p["y"], "b": pot[0], "h": pot[1],
                                     "z0": z0 if i == 0 else s["struct"], "z1": s["top"] - s["slab"]})

    def grid_beams(z_top, storey, prefix, bx_, by_, label):
        out = []
        rows = {}
        for p in cols:
            rows.setdefault(round(p["y"], 3), []).append(p)
        for y, ps in rows.items():
            ps = sorted(ps, key=lambda p: p["x"])
            for a, b in zip(ps[:-1], ps[1:]):
                out.append({"id": f"{prefix}-{a['id']}-{b['id']}", "name": f"{label} {a['id']}–{b['id']}", "storey": storey,
                            "start": [a["x"], y], "end": [b["x"], y], "b": bx_["b"], "h": bx_["h"], "z_top": z_top})
        colsx = {}
        for p in cols:
            colsx.setdefault(round(p["x"], 3), []).append(p)
        for x, ps in colsx.items():
            ps = sorted(ps, key=lambda p: p["y"])
            for a, b in zip(ps[:-1], ps[1:]):
                out.append({"id": f"{prefix}-{a['id']}-{b['id']}", "name": f"{label} {a['id']}–{b['id']}", "storey": storey,
                            "start": [x, a["y"]], "end": [x, b["y"]], "b": by_["b"], "h": by_["h"], "z_top": z_top})
        return out

    lg = ST.get("longrine_L1", {"b": 0.2, "h": 0.4})
    model["beams"] += grid_beams(float(n.get("dessus_longrine", -0.10)), "Fondations", "L1", lg, lg, "Longrine")
    for i, s in enumerate(storeys):
        st_name = roof_name if i == len(storeys) - 1 else storeys[i + 1]["name"]
        model["beams"] += grid_beams(s["top"], st_name, f"PT-{s['name']}", beam_x, beam_y, f"Poutre PH {s['name']}")

    # ------------------------------------------------ stairs + landing + guards
    es = d.get("escalier")
    claustra = opt.get("claustra_guards")
    if es:
        x1, x2 = es["x1"], es["x2"]
        width = abs(x2 - x1)
        nr, r, g = int(es["n_contremarches"]), float(es["hauteur_marche"]), float(es["giron"])
        z0 = float(es.get("niveau_depart", 0.0))
        model["stairs"].append({"id": "ESC", "name": es.get("type", "Escalier"), "storey": storeys[0]["name"],
                                "start": [(x1 + x2) / 2, es["y_depart"]], "direction": [0, 1], "width": width,
                                "risers": nr, "riser": r, "going": g, "z0": z0,
                                "waist": float(es.get("ep_paillasse", 0.15)), "material": "beton_peint"})
        top_z = z0 + nr * r
        if es.get("palier"):
            px1, py1, px2, py2 = es["palier"]
            model["slabs"].append({"id": "PALIER", "name": "Palier d'arrivée de l'escalier", "storey": storeys[0]["name"],
                                   "kind": "LANDING", "outline": [[px1, py1], [px2, py1], [px2, py2], [px1, py2]],
                                   "z_top": top_z, "thickness": float(es.get("ep_paillasse", 0.15)), "material": "beton_peint"})
        hg = float(es.get("garde_corps_h", 1.0))
        xo = min(x1, x2) + 0.03  # outer edge (away from the building)
        # sloped guard along the flight
        parts = []
        y_st = es["y_depart"]
        for i in range(0, nr, 2):
            yy = y_st + i * g + g / 2
            zz = z0 + (i + 1) * r
            parts.append({"bar": {"from": [xo, yy, zz], "to": [xo, yy, zz + hg - 0.05], "w": 0.025, "h": 0.025}})
        parts.append({"bar": {"from": [xo, y_st + g / 2, z0 + r + hg - 0.03], "to": [xo, y_st + (nr - 1) * g, top_z + hg - 0.03],
                              "w": 0.05, "h": 0.04}})
        model["elements"].append({"id": "GC-ESC", "name": "Garde-corps de l'escalier", "storey": storeys[0]["name"],
                                  "ifc_class": "IfcRailing", "material": opt["grille_material"] if claustra else "ferronnerie",
                                  "parts": parts})
        if es.get("palier"):
            px1, py1, px2, py2 = es["palier"]
            path = [[px1 + 0.05, py1], [px1 + 0.05, py2 - 0.05], [px2, py2 - 0.05]]
            if claustra:
                model["elements"].append(claustra_panel("GC-PALIER", "Garde-corps du palier en claustra",
                                                        storeys[0]["name"], path, top_z, hg))
            else:
                model["railings"].append({"id": "GC-PALIER", "name": "Garde-corps du palier", "storey": storeys[0]["name"],
                                          "path": path, "z0": top_z, "height": hg, "material": opt["grille_material"]})

    # ------------------------------------------------ roof: parapets, coping, courtyard guard
    top = storeys[-1]["top"]
    acro_h = float(n.get("acrotere_haut", top + 0.8)) - top
    acro_t = float(n.get("acrotere_ep", 0.15))
    ring = list(fp.exterior.coords)
    k = 0
    for (xa, ya), (xb, yb) in zip(ring[:-1], ring[1:]):
        k += 1
        L = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / L, (yb - ya) / L
        nx, ny = -uy, ux  # inward for a CCW footprint
        if fp.exterior.is_ccw is False:
            nx, ny = -nx, -ny
        o = acro_t / 2
        model["walls"].append({"id": f"ACR{k}", "name": "Acrotère", "storey": roof_name,
                               "start": [xa + nx * o, ya + ny * o], "end": [xb + nx * o, yb + ny * o],
                               "thickness": acro_t, "z0": top, "z1": top + acro_h, "external": True,
                               "load_bearing": False, "material": opt["wall_material"], "predefined": "PARAPET"})
    for hl in holes_by_level.get(storeys[-1]["name"], []):
        hp = box(*hl)
        for (xa, ya), (xb, yb) in zip(list(hp.exterior.coords)[:-1], list(hp.exterior.coords)[1:]):
            seg = LineString([(xa, ya), (xb, yb)])
            if fp.exterior.buffer(0.02).contains(seg):
                continue
            k += 1
            L = seg.length
            ux, uy = (xb - xa) / L, (yb - ya) / L
            right = Point((xa + xb) / 2 + uy * 0.2, (ya + yb) / 2 - ux * 0.2)
            # put the parapet on the roof side of the hole edge (left normal = (-uy, ux))
            nx, ny = (-uy, ux) if hp.contains(right) else (uy, -ux)
            o = acro_t / 2
            model["walls"].append({"id": f"ACR{k}", "name": "Acrotère autour de la courette", "storey": roof_name,
                                   "start": [xa + nx * o, ya + ny * o], "end": [xb + nx * o, yb + ny * o],
                                   "thickness": acro_t, "z0": top, "z1": top + acro_h, "external": True,
                                   "load_bearing": False, "material": opt["wall_material"], "predefined": "PARAPET"})
    if opt.get("parapet_coping"):
        parts = []
        for wl in model["walls"]:
            if wl["storey"] != roof_name:
                continue
            (xa, ya), (xb, yb) = wl["start"], wl["end"]
            t = wl["thickness"] + 0.06
            if abs(ya - yb) < 1e-6:
                parts.append({"box": [min(xa, xb) - 0.03, ya - t / 2, wl["z1"], max(xa, xb) + 0.03, ya + t / 2, wl["z1"] + 0.05]})
            else:
                parts.append({"box": [xa - t / 2, min(ya, yb) - 0.03, wl["z1"], xa + t / 2, max(ya, yb) + 0.03, wl["z1"] + 0.05]})
            if opt.get("parapet_merlons"):
                L = math.hypot(xb - xa, yb - ya)
                m = int(L / 0.9)
                for i in range(m):
                    f0 = (i + 0.25) / m
                    f1 = (i + 0.65) / m
                    pa = (xa + (xb - xa) * f0, ya + (yb - ya) * f0)
                    pb = (xa + (xb - xa) * f1, ya + (yb - ya) * f1)
                    tt = wl["thickness"] / 2
                    parts.append({"box": [min(pa[0], pb[0]) - (tt if abs(ya - yb) > 1e-6 else 0), min(pa[1], pb[1]) - (tt if abs(ya - yb) < 1e-6 else 0),
                                          wl["z1"] + 0.05, max(pa[0], pb[0]) + (tt if abs(ya - yb) > 1e-6 else 0),
                                          max(pa[1], pb[1]) + (tt if abs(ya - yb) < 1e-6 else 0), wl["z1"] + 0.35]})
        model["elements"].append({"id": "COUVERTINE", "name": "Couvertine / chaperon d'acrotère" + (" crénelé" if opt.get("parapet_merlons") else ""),
                                  "storey": roof_name, "ifc_class": "IfcCovering" if not opt.get("parapet_merlons") else "IfcBuildingElementProxy",
                                  "predefined": "COPING", "material": opt["accent_material"], "parts": parts})
        ch["Acrotère"] = "acrotère enduit avec couvertine ocre" + (" et créneaux décoratifs" if opt.get("parapet_merlons") else "")

    # skylight
    if d.get("lanterneau"):
        x1, y1, x2, y2 = d["lanterneau"]["rect"]
        zt = storeys[0]["top"]
        parts = [{"box": [x1 - 0.1, y1 - 0.1, zt, x2 + 0.1, y1, zt + 0.3]}, {"box": [x1 - 0.1, y2, zt, x2 + 0.1, y2 + 0.1, zt + 0.3]},
                 {"box": [x1 - 0.1, y1, zt, x1, y2, zt + 0.3]}, {"box": [x2, y1, zt, x2 + 0.1, y2, zt + 0.3]},
                 {"box": [x1 - 0.05, y1 - 0.05, zt + 0.3, x2 + 0.05, y2 + 0.05, zt + 0.42], "material": "polycarbonate"}]
        model["elements"].append({"id": "LT", "name": "Lanterneau (éclairage zénithal du salon)",
                                  "storey": storeys[1]["name"] if len(storeys) > 1 else roof_name,
                                  "ifc_class": "IfcBuildingElementProxy",
                                  "material": "beton_peint", "parts": parts})

    # water tank on the roof, away from holes
    if opt.get("water_tank"):
        holes_roof = [box(*h) for h in holes_by_level.get(storeys[-1]["name"], [])]
        cands = [(fpx0 + 1.1, fpy1 - 1.1), (fpx1 - 1.1, fpy1 - 1.1), (fpx0 + 1.1, fpy0 + 1.1), (fpx1 - 1.1, fpy0 + 1.1)]
        for cx, cy in cands:
            if not any(h.buffer(0.9).contains(Point(cx, cy)) for h in holes_roof):
                parts = [{"box": [cx - 0.75, cy - 0.75, top, cx + 0.75, cy + 0.75, top + 0.40], "material": "beton_peint"},
                         {"cylinder": {"center": [cx, cy], "radius": 0.65, "z0": top + 0.40, "z1": top + 1.85}, "material": "citerne"},
                         {"cylinder": {"center": [cx, cy], "radius": 0.22, "z0": top + 1.85, "z1": top + 1.95}, "material": "citerne"}]
                model["elements"].append({"id": "CIT", "name": "Citerne d'eau 2 m³ sur socle béton", "storey": roof_name,
                                          "ifc_class": "IfcBuildingElementProxy", "category": "équipement",
                                          "material": "citerne", "parts": parts})
                ch["Toiture"] = "toiture-terrasse avec citerne de réserve d'eau sur socle (usage courant à Djibouti)"
                break

    accessible = bool(d.get("terrasse_accessible"))
    if opt.get("pergola") == "always" or (opt.get("pergola") == "if_accessible" and accessible):
        px0, py0 = fpx0 + 0.6, fpy0 + 0.6
        px1, py1 = min(px0 + 4.5, fpx1 - 0.6), min(py0 + 3.2, fpy1 - 0.6)
        parts = []
        for x in (px0, px1):
            for y in (py0, py1):
                parts.append({"box": [x - 0.06, y - 0.06, top, x + 0.06, y + 0.06, top + 2.5]})
        for y in (py0, py1):
            parts.append({"box": [px0 - 0.2, y - 0.04, top + 2.5, px1 + 0.2, y + 0.04, top + 2.7]})
        x = px0
        while x <= px1 + 1e-6:
            parts.append({"box": [x - 0.025, py0 - 0.25, top + 2.7, x + 0.025, py1 + 0.25, top + 2.8]})
            x += 0.30
        model["elements"].append({"id": "PERG", "name": "Pergola bois sur terrasse", "storey": roof_name,
                                  "ifc_class": "IfcBuildingElementProxy", "material": "bois_pergola", "parts": parts})
        ch["Terrasse"] = "pergola bois pour l'ombre (terrasse accessible)"

    # ------------------------------------------------ spaces
    for lvl, ps in d.get("pieces", {}).items():
        if lvl not in by_name:
            continue
        s = by_name[lvl]
        for i, p in enumerate(ps, 1):
            if p.get("exterieur"):
                continue
            model["spaces"].append({"id": f"{lvl}-{i:02d}", "number": f"{lvl}-{i:02d}", "name": p["nom"], "storey": lvl,
                                    "outline": p["zone"], "z0": s["floor"], "height": s["hsp"],
                                    "finish": p.get("sol"), "unit": p.get("logement")})

    # ------------------------------------------------ site: terrain, boundary wall, gate
    parc = d.get("parcelle_hypothese", {}).get("rect")
    if parc and opt.get("terrain"):
        X0, Y0, X1, Y1 = parc
        model["elements"].append({"id": "TERRAIN", "name": "Terrain naturel (parcelle – hypothèse)", "storey": None,
                                  "ifc_class": "IfcBuildingElementProxy", "category": "site", "material": "sol_terrain",
                                  "parts": [{"prism": {"outline": [[X0 - 4, Y0 - 6], [X1 + 4, Y0 - 6], [X1 + 4, Y1 + 4], [X0 - 4, Y1 + 4]],
                                                       "holes": [[[X0, Y0], [X1, Y0], [X1, Y1], [X0, Y1]]], "z0": TN - 0.3, "z1": TN}}]})
        model["elements"].append({"id": "COUR", "name": "Cour / dallage extérieur", "storey": None,
                                  "ifc_class": "IfcBuildingElementProxy", "category": "site", "material": "sol_cour",
                                  "parts": [{"prism": {"outline": [[X0, Y0], [X1, Y0], [X1, Y1], [X0, Y1]], "z0": TN - 0.3, "z1": TN + 0.02}}]})
    if parc and opt.get("boundary_wall"):
        X0, Y0, X1, Y1 = parc
        H = float(opt.get("boundary_wall_height", 2.2))
        tk = 0.15
        bw = []
        # door x of the main entrance → gate opposite it on the street side (front = min y)
        ent = [o for o in model["openings"] if o["kind"] == "door" and o.get("external") and o["type_ref"].upper().startswith("PE")]
        gx = X0 + (X1 - X0) / 2
        if ent:
            w0 = next(w for w in model["walls"] if w["id"] == ent[0]["wall"])
            gx = w0["start"][0] + ent[0]["offset"] + ent[0]["width"] / 2
        gate_w = 3.0
        g0, g1 = max(X0 + 0.3, gx - gate_w / 2), min(X1 - 0.3, gx + gate_w / 2)
        edges = [((X0, Y0), (g0, Y0)), ((g1, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))]
        bld = fp.buffer(0.05)
        parts = []
        for (xa, ya), (xb, yb) in edges:
            seg = LineString([(xa, ya), (xb, yb)]).difference(bld)
            segs = [seg] if seg.geom_type == "LineString" else list(getattr(seg, "geoms", []))
            for sg in segs:
                if sg.is_empty or sg.length < 0.2:
                    continue
                (ax_, ay_), (bx_, by_) = sg.coords[0], sg.coords[-1]
                if abs(ay_ - by_) < 1e-6:
                    parts.append({"box": [min(ax_, bx_), ay_ - tk / 2, TN, max(ax_, bx_), ay_ + tk / 2, TN + H]})
                    parts.append({"box": [min(ax_, bx_) - 0.02, ay_ - tk / 2 - 0.03, TN + H, max(ax_, bx_) + 0.02, ay_ + tk / 2 + 0.03, TN + H + 0.05],
                                  "material": opt["accent_material"]})
                else:
                    parts.append({"box": [ax_ - tk / 2, min(ay_, by_), TN, ax_ + tk / 2, max(ay_, by_), TN + H]})
                    parts.append({"box": [ax_ - tk / 2 - 0.03, min(ay_, by_) - 0.02, TN + H, ax_ + tk / 2 + 0.03, max(ay_, by_) + 0.02, TN + H + 0.05],
                                  "material": opt["accent_material"]})
        # gate pillars
        for gxp in (g0, g1):
            parts.append({"box": [gxp - 0.15, Y0 - 0.15, TN, gxp + 0.15, Y0 + 0.15, TN + H + 0.25]})
            parts.append({"box": [gxp - 0.19, Y0 - 0.19, TN + H + 0.25, gxp + 0.19, Y0 + 0.19, TN + H + 0.33],
                          "material": opt["accent_material"]})
        model["elements"].append({"id": "CLOTURE", "name": "Mur de clôture enduit (agglos 15)", "storey": None,
                                  "ifc_class": "IfcBuildingElementProxy", "category": "site",
                                  "material": opt["wall_material"], "parts": parts})
        gp = []
        gp.append({"box": [g0 + 0.15, Y0 - 0.03, TN + 0.05, g1 - 0.15, Y0 + 0.03, TN + H - 0.1]})
        x = g0 + 0.3
        while x < g1 - 0.2:
            gp.append({"box": [x - 0.01, Y0 - 0.05, TN + 0.05, x + 0.01, Y0 - 0.03, TN + H - 0.1], "material": "ferronnerie"})
            x += 0.25
        model["elements"].append({"id": "PORTAIL", "name": f"Portail acier 2 vantaux {g1 - g0 - 0.3:.2f} m",
                                  "storey": None, "ifc_class": "IfcBuildingElementProxy",
                                  "category": "site", "material": opt["gate_material"], "parts": gp})
        ch["Clôture"] = f"mur de clôture enduit h = {H:.2f} m avec portail acier de {g1 - g0 - 0.3:.2f} m face à l'entrée"
        W.append("Parcelle, clôture et portail : hypothèses graphiques (limites à confirmer par le géomètre)")

    ch["Couleurs"] = ", ".join(f"{mats[k]['label']} ({mats[k]['color']})" for k in
                               (opt["wall_material"], opt["accent_material"], opt["plinth_material"], opt["external_door_material"]))
    return model


def claustra_panel(eid, name, storey, path, z0, H, cell=0.20, web=0.05, tk=0.10):
    """Decorative concrete claustra (pierced block) guard along a polyline."""
    parts = []
    for (xa, ya), (xb, yb) in zip(path[:-1], path[1:]):
        L = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / L, (yb - ya) / L
        horiz = abs(uy) < 1e-6
        nlin = max(1, int(round(L / cell)))
        step = L / nlin
        def bx(s0, s1, zlo, zhi):
            ax_, ay_ = xa + ux * s0, ya + uy * s0
            bx_, by_ = xa + ux * s1, ya + uy * s1
            if horiz:
                return {"box": [min(ax_, bx_), ay_ - tk / 2, zlo, max(ax_, bx_), ay_ + tk / 2, zhi]}
            return {"box": [ax_ - tk / 2, min(ay_, by_), zlo, ax_ + tk / 2, max(ay_, by_), zhi]}
        parts.append(bx(0, L, z0, z0 + 0.10))                 # base
        parts.append(bx(0, L, z0 + H - 0.08, z0 + H))         # top rail
        for i in range(nlin + 1):                              # vertical webs
            s = min(max(i * step - web / 2, 0), L - web)
            parts.append(bx(s, s + web, z0 + 0.10, z0 + H - 0.08))
        nz = max(1, int(round((H - 0.18) / cell)))
        for j in range(1, nz):                                 # horizontal webs
            z = z0 + 0.10 + j * (H - 0.18) / nz
            parts.append(bx(0, L, z - web / 2, z + web / 2))
    return {"id": eid, "name": name, "storey": storey, "ifc_class": "IfcRailing", "predefined": "GUARDRAIL",
            "material": "claustra", "parts": parts}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("donnees")
    ap.add_argument("--preset", default="djibouti_moderne")
    ap.add_argument("--set", action="append", default=[], help="override a style option, e.g. --set arches=ground_floor")
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(a.donnees, encoding="utf-8") as fh:
        d = json.load(fh)
    model = convert(d, a.preset, a.set)
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.donnees)), "3D_BIM", "modele_bim.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(model, fh, ensure_ascii=False, indent=1)
    cnt = {k: len(v) for k, v in model.items() if isinstance(v, list)}
    print(json.dumps({"out": out, "preset": a.preset, "counts": cnt, "warnings": model["warnings"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
