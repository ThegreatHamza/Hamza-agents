# -*- coding: utf-8 -*-
"""Build an IFC4 BIM model — building + facade beautification + paint + landscaping —
from the civil engineer's data (livrables/<code>/donnees_projet.json).

Usage:
    python tools/bim3d/build_ifc.py livrables/<code> [--style djibouti-contemporain]
                                    [--amenagement livrables/<code>/amenagement.json]
                                    [--out livrables/<code>/3d]

Writes:
    <out>/<code>.ifc       IFC4 model (ArchiCAD, SketchUp Pro, Revit, Solibri, BIMvision…)
    <out>/scene_meta.json  render data: materials -> recipes, vegetation, context, facades

Everything is a real IFC entity in the spatial tree (IfcSite / IfcBuilding / storeys):
walls, slabs, openings (IfcRelVoidsElement) filled by windows/doors (IfcRelFillsElement),
stair + railing, spaces, facade elements (IfcCovering / IfcShadingDevice / IfcMember),
boundary wall + grille + gate, paving, planting beds and vegetation (IfcGeographicElement).
Paint and finishes are IfcMaterial + IfcSurfaceStyle + a "Pset_Finition" (colour, RAL).
Units: metres. Repère = the engineer's (X along main façade, Y depth, Z up, ±0 = RDC fini).
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import ifcopenshell
import ifcopenshell.api.aggregate
import ifcopenshell.api.context
import ifcopenshell.api.feature
import ifcopenshell.api.geometry
import ifcopenshell.api.material
import ifcopenshell.api.project
import ifcopenshell.api.pset
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.style
import ifcopenshell.api.unit
from ifcopenshell.util.shape_builder import ShapeBuilder
from shapely.geometry import LineString, MultiLineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
EPS = 1e-6

# Materials not defined by a style preset (interior / hidden).
BASE_MATERIALS = {
    "enduit_interieur": {"name": "Enduit intérieur + peinture blanche", "hex": "#ECE8E1", "ral": "RAL 9016", "recipe": "plaster"},
    "porte_interieure": {"name": "Porte isoplane bois", "hex": "#B08A62", "ral": "-", "recipe": "wood"},
    "rideau": {"name": "Voilage (rendu)", "hex": "#F3EFE6", "ral": "-", "recipe": "fabric"},
}


# ============================================================== small mesh kit
class Mesh:
    """Collects vertices/faces for ONE IfcFacetedBrep item."""

    def __init__(self):
        self.v, self.f = [], []

    def empty(self):
        return not self.f

    def _add(self, verts, faces):
        o = len(self.v)
        self.v.extend([tuple(map(float, p)) for p in verts])
        self.f.extend([[i + o for i in face] for face in faces])

    def box(self, x1, y1, z1, x2, y2, z2):
        x1, x2 = sorted((x1, x2)); y1, y2 = sorted((y1, y2)); z1, z2 = sorted((z1, z2))
        if x2 - x1 < EPS or y2 - y1 < EPS or z2 - z1 < EPS:
            return self
        v = [(x1, y1, z1), (x2, y1, z1), (x2, y2, z1), (x1, y2, z1),
             (x1, y1, z2), (x2, y1, z2), (x2, y2, z2), (x1, y2, z2)]
        f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        self._add(v, f)
        return self

    def prism(self, poly2d, z1, z2):
        """Vertical prism from a simple 2D polygon (any orientation)."""
        p = list(orient(Polygon(poly2d), 1.0).exterior.coords)[:-1]
        n = len(p)
        v = [(x, y, z1) for x, y in p] + [(x, y, z2) for x, y in p]
        f = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            f.append([i, j, n + j, n + i])
        self._add(v, f)
        return self

    def bar(self, p1, p2, w, h=None):
        """Square/rect section bar between two 3D points (w = horizontal width, h = height)."""
        h = h or w
        p1, p2 = np.array(p1, float), np.array(p2, float)
        d = p2 - p1
        L = np.linalg.norm(d)
        if L < EPS:
            return self
        d /= L
        up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
        s = np.cross(d, up); s /= np.linalg.norm(s)
        u = np.cross(s, d)
        c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        v = [p1 + s * a + u * b for a, b in c] + [p2 + s * a + u * b for a, b in c]
        f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        self._add(v, f)
        return self

    def extrude_x(self, prof_yz, x1, x2):
        """Extrude a (y, z) profile polygon along X (used for stair flights)."""
        p = list(orient(Polygon(prof_yz), 1.0).exterior.coords)[:-1]
        n = len(p)
        v = [(x1, y, z) for y, z in p] + [(x2, y, z) for y, z in p]
        f = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            f.append([i, j, n + j, n + i])
        self._add(v, f)
        return self

    def cylinder(self, x, y, z1, z2, r, seg=10):
        v = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((x + r * math.cos(a), y + r * math.sin(a), z1))
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((x + r * math.cos(a), y + r * math.sin(a), z2))
        f = [list(range(seg - 1, -1, -1)), list(range(seg, 2 * seg))]
        for i in range(seg):
            j = (i + 1) % seg
            f.append([i, j, seg + j, seg + i])
        self._add(v, f)
        return self

    def blob(self, x, y, zc, rx, rz, seg=8):
        """Low-poly ellipsoid (octahedron-ish) used as an IFC proxy for plant crowns."""
        top, bot = (x, y, zc + rz), (x, y, zc - rz)
        ring = [(x + rx * math.cos(2 * math.pi * k / seg), y + rx * math.sin(2 * math.pi * k / seg), zc) for k in range(seg)]
        v = [top, bot] + ring
        f = []
        for k in range(seg):
            a, b = 2 + k, 2 + (k + 1) % seg
            f.append([0, a, b])
            f.append([1, b, a])
        self._add(v, f)
        return self


def rects_of(geom, min_area=0.01):
    """Decompose an axis-aligned (multi)polygon into rectangles (x1, y1, x2, y2)."""
    if geom.is_empty:
        return []
    polys = [geom] if geom.geom_type == "Polygon" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "Polygon"]
    out = []
    for poly in polys:
        if poly.area < min_area:
            continue
        xs, ys = set(), set()
        for ring in [poly.exterior] + list(poly.interiors):
            for x, y in ring.coords:
                xs.add(round(x, 4)); ys.add(round(y, 4))
        xs, ys = sorted(xs), sorted(ys)
        for j in range(len(ys) - 1):
            run = None
            for i in range(len(xs) - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                inside = poly.buffer(1e-7).contains(box(cx - 1e-4, cy - 1e-4, cx + 1e-4, cy + 1e-4))
                if inside and run is None:
                    run = xs[i]
                if (not inside or i == len(xs) - 2) and run is not None:
                    xe = xs[i + 1] if inside else xs[i]
                    if (xe - run) * (ys[j + 1] - ys[j]) >= min_area:
                        out.append((run, ys[j], xe, ys[j + 1]))
                    run = None
    return out


# ============================================================== the builder
class Builder:
    def __init__(self, data, style_name, amenagement):
        self.D = data
        self.A = amenagement or {}
        presets = json.load(open(os.path.join(HERE, "styles.json"), encoding="utf-8"))
        self.species = presets["_species"]
        if style_name not in presets:
            sys.exit(f"Unknown style '{style_name}'. Choose one of: {[k for k in presets if not k.startswith('_')]}")
        self.style_name = style_name
        st = json.loads(json.dumps(presets[style_name]))
        # amenagement.json may override palette entries, facade options, fence, vegetation
        for k, v in (self.A.get("palette") or {}).items():
            st["materials"].setdefault(k, {}).update(v)
        st["facade"].update(self.A.get("facade") or {})
        st["cloture"].update(self.A.get("cloture") or {})
        if self.A.get("vegetation_palette"):
            st["vegetation"]["palette"] = self.A["vegetation_palette"]
        self.ST = st
        self.mats_def = dict(BASE_MATERIALS)
        self.mats_def.update(st["materials"])
        self.meta = {"style": style_name, "label": st["label"], "materials": {}, "vegetation": [],
                     "context": [], "facades": [], "windows": [], "bbox": None, "parcel": None}

        f = ifcopenshell.api.project.create_file(version="IFC4")
        self.f = f
        p = self.D["projet"]
        self.project = ifcopenshell.api.root.create_entity(f, ifc_class="IfcProject", name=p.get("nom", p.get("code")))
        ifcopenshell.api.unit.assign_unit(f, length={"is_metric": True, "raw": "METERS"})
        model = ifcopenshell.api.context.add_context(f, context_type="Model")
        self.body = ifcopenshell.api.context.add_context(f, context_type="Model", context_identifier="Body",
                                                         target_view="MODEL_VIEW", parent=model)
        self.site = ifcopenshell.api.root.create_entity(f, ifc_class="IfcSite", name=p.get("lieu", "Site"))
        self.building = ifcopenshell.api.root.create_entity(f, ifc_class="IfcBuilding", name=p.get("nom", "Bâtiment"))
        ifcopenshell.api.aggregate.assign_object(f, products=[self.site], relating_object=self.project)
        ifcopenshell.api.aggregate.assign_object(f, products=[self.building], relating_object=self.site)
        self._styles, self._mats = {}, {}

    # ---------------------------------------------------------------- materials / styles
    def mat(self, key):
        if key in self._mats:
            return self._mats[key], self._styles[key]
        d = self.mats_def[key]
        f = self.f
        m = ifcopenshell.api.material.add_material(f, name=d["name"], category=d.get("recipe"))
        s = ifcopenshell.api.style.add_style(f, name=key)
        r, g, b = (int(d["hex"][i:i + 2], 16) / 255 for i in (1, 3, 5))
        attrs = {"SurfaceColour": {"Name": None, "Red": r, "Green": g, "Blue": b},
                 "Transparency": 0.7 if d.get("recipe") == "glass" else 0.0,
                 "ReflectanceMethod": "NOTDEFINED"}
        ifcopenshell.api.style.add_surface_style(f, style=s, ifc_class="IfcSurfaceStyleRendering", attributes=attrs)
        ifcopenshell.api.style.assign_material_style(f, material=m, style=s, context=self.body)
        ps = ifcopenshell.api.pset.add_pset(f, product=m, name="Pset_Finition")
        ifcopenshell.api.pset.edit_pset(f, pset=ps, properties={"Couleur_hex": d["hex"], "Reference_RAL": d.get("ral", "-"),
                                                                "Rendu": d.get("recipe", "-"), "Style": self.style_name})
        self._mats[key], self._styles[key] = m, s
        self.meta["materials"][key] = d
        return m, s

    # ---------------------------------------------------------------- products
    def _container(self, product, container):
        if container is not None:
            ifcopenshell.api.spatial.assign_container(self.f, products=[product], relating_structure=container)

    def place(self, product, origin=(0, 0, 0), xdir=(1, 0, 0)):
        x = np.array(xdir, float); x /= np.linalg.norm(x)
        z = np.array([0, 0, 1.0]); y = np.cross(z, x)
        m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, origin
        ifcopenshell.api.geometry.edit_object_placement(self.f, product=product, matrix=m)

    def mesh_rep(self, items):
        """One IfcPolygonalFaceSet per (Mesh, material) item, grouped in one Body representation."""
        sb = ShapeBuilder(self.f)
        its = [sb.polygonal_face_set(np.array(m.v, dtype=np.float64), m.f) for m, _ in items]
        return self.f.create_entity("IfcShapeRepresentation", self.body, "Body", "Tessellation", its)

    def mesh_product(self, ifc_class, name, items, container, predefined=None, object_type=None, psets=None):
        """items: list of (Mesh, material_key). Placement = world origin, geometry in world coords."""
        items = [(m, k) for m, k in items if m is not None and not m.empty()]
        if not items:
            return None
        f = self.f
        el = ifcopenshell.api.root.create_entity(f, ifc_class=ifc_class, name=name, predefined_type=predefined)
        if object_type:
            el.ObjectType = object_type
        self.place(el)
        rep = self.mesh_rep(items)
        ifcopenshell.api.geometry.assign_representation(f, product=el, representation=rep)
        keys = [k for _, k in items]
        for it, k in zip(rep.Items, keys):
            ifcopenshell.api.style.assign_item_style(f, item=it, style=self.mat(k)[1])
        main = max(set(keys), key=keys.count)
        ifcopenshell.api.material.assign_material(f, products=[el], type="IfcMaterial", material=self.mat(main)[0])
        self._container(el, container)
        for pname, props in (psets or {}).items():
            ps = ifcopenshell.api.pset.add_pset(f, product=el, name=pname)
            ifcopenshell.api.pset.edit_pset(f, pset=ps, properties=props)
        return el

    # ---------------------------------------------------------------- levels
    def compute_levels(self):
        N = self.D["niveaux"]
        names = list(self.D["murs"].keys())
        ep = N.get("ep_plancher", 0.20)
        chape = N.get("ep_chape_carrelage", 0.06)
        hsp = N.get("HSP", 2.80)
        levels, z_floor, ffl = [], N.get("dallage_RDC_fini", 0.0), N.get("dallage_RDC_fini", 0.0)
        for i, name in enumerate(names):
            tag = name.replace("+", "")
            last = i == len(names) - 1
            keys = ["dessus_dalle_terrasse"] if last else [f"dessus_dalle_PH_{name}", f"dessus_dalle_PH_{tag}"]
            top = next((N[k] for k in keys if k in N), None)
            if top is None:
                top = ffl + hsp + ep
            levels.append({"name": name, "z_floor": z_floor, "ffl": ffl, "wall_top": top - ep, "slab_top": top})
            z_floor = top
            if not last:
                ffl = N.get(f"sol_fini_{names[i + 1].replace('+', '')}", top + chape)
        self.levels = levels
        self.TN = N.get("TN", -0.20)
        self.yard_z = self.TN + 0.05

    # ---------------------------------------------------------------- geometry analysis
    def analyse(self):
        D = self.D
        lv0 = self.levels[0]["name"]
        rects = [box(*m["rect"]) for m in D["murs"][lv0]]
        u = unary_union(rects)
        big = max(getattr(u, "geoms", [u]), key=lambda g: g.area)
        self.footprint = Polygon(big.exterior)
        bx1, by1, bx2, by2 = self.footprint.bounds
        self.meta["bbox"] = [bx1, by1, 0, bx2, by2, self.levels[-1]["slab_top"] + 0.8]
        par = D.get("parcelle_hypothese", {}).get("rect") or [bx1 - 3, by1 - 3, bx2 + 3, by2 + 3]
        self.parcel = box(*par)
        self.meta["parcel"] = par
        c = self.footprint.centroid
        openings_by_wall = {}
        for o in D.get("ouvertures", []):
            openings_by_wall.setdefault(o["mur"], []).append(o)
        self.openings_by_wall = openings_by_wall
        # wall info: orientation, outward side, facade/mitoyen
        self.walls = {}
        for lvl in self.levels:
            hw = [m for m in D["murs"][lvl["name"]] if (m["rect"][2] - m["rect"][0]) >= (m["rect"][3] - m["rect"][1])]
            for m in D["murs"][lvl["name"]]:
                x1, y1, x2, y2 = m["rect"]
                H = (x2 - x1) >= (y2 - y1)
                joins = []
                if not H:
                    # butt joint: a wall along Y stops at the face of a wall along X it overlaps at its ends
                    for h in hw:
                        hx1, hy1, hx2, hy2 = h["rect"]
                        if hx1 < x2 - 1e-6 and hx2 > x1 + 1e-6:
                            if hy1 - 1e-6 <= y1 < hy2 - 1e-6 < y2:
                                y1 = hy2; joins.append((h["id"], "ATSTART"))
                            elif y1 < hy1 + 1e-6 < y2 <= hy2 + 1e-6:
                                y2 = hy1; joins.append((h["id"], "ATEND"))
                info = {"m": m, "lvl": lvl, "H": H, "ext": bool(m.get("ext")), "rect": (x1, y1, x2, y2), "joins": joins}
                if H:
                    out = -1 if (y1 + y2) / 2 < c.y else 1
                    info["face"] = y1 if out < 0 else y2
                    info["normal"] = (0, out)
                    info["span"] = (x1, x2)
                else:
                    out = -1 if (x1 + x2) / 2 < c.x else 1
                    info["face"] = x1 if out < 0 else x2
                    info["normal"] = (out, 0)
                    info["span"] = (m["rect"][1], m["rect"][3])  # full facade length incl. the corner
                self.walls[m["id"]] = info
        # facade walls = exterior walls whose outer face is not on the parcel boundary
        px1, py1, px2, py2 = par
        for wid, w in self.walls.items():
            if not w["ext"]:
                w["kind"] = "interior"
                continue
            nx, ny = w["normal"]
            on_bound = (nx < 0 and abs(w["face"] - px1) < 0.05) or (nx > 0 and abs(w["face"] - px2) < 0.05) or \
                       (ny < 0 and abs(w["face"] - py1) < 0.05) or (ny > 0 and abs(w["face"] - py2) < 0.05)
            w["kind"] = "mitoyen" if on_bound else "facade"
        # main facade = facade wall (first level) with most openings
        fac0 = [w for w in self.walls.values() if w["kind"] == "facade" and w["lvl"] is self.levels[0]]
        if not fac0:
            fac0 = [w for w in self.walls.values() if w["ext"] and w["lvl"] is self.levels[0]]
        self.main = max(fac0, key=lambda w: len(self.openings_by_wall.get(w["m"]["id"], [])))
        # main entrance door = widest exterior door on the main facade (first level)
        doors = [o for o in self.openings_by_wall.get(self.main["m"]["id"], []) if o.get("allege", 1) < 0.05]
        self.entrance = max(doors, key=lambda o: o["fin"] - o["debut"]) if doors else None
        for w in self.walls.values():
            if w["kind"] == "facade" and w["lvl"] is self.levels[0]:
                self.meta["facades"].append({"wall": w["m"]["id"], "normal": w["normal"], "face": w["face"],
                                             "span": w["span"], "H": w["H"], "main": w is self.main})
        self.stair_zone = None
        E = D.get("escalier")
        if E and "x1" in E:
            n = E["n_contremarches"]
            y_end = E["y_depart"] + (n - 1) * E["giron"]
            zone = box(E["x1"], E["y_depart"], E["x2"], y_end)
            if E.get("palier"):
                zone = zone.union(box(*E["palier"]))
            self.stair_zone = zone

    # ---------------------------------------------------------------- spatial structure
    def storeys(self):
        f = self.f
        self.storey = {}
        for lvl in self.levels:
            s = ifcopenshell.api.root.create_entity(f, ifc_class="IfcBuildingStorey", name=lvl["name"])
            s.Elevation = lvl["ffl"]
            self.place(s, (0, 0, lvl["z_floor"]))
            ifcopenshell.api.aggregate.assign_object(f, products=[s], relating_object=self.building)
            self.storey[lvl["name"]] = s
        t = ifcopenshell.api.root.create_entity(f, ifc_class="IfcBuildingStorey", name="Terrasse")
        t.Elevation = self.levels[-1]["slab_top"]
        self.place(t, (0, 0, self.levels[-1]["slab_top"]))
        ifcopenshell.api.aggregate.assign_object(f, products=[t], relating_object=self.building)
        self.storey["Terrasse"] = t

    # ---------------------------------------------------------------- walls, openings, windows, doors
    def walls_and_openings(self):
        f = self.f
        for wid, w in self.walls.items():
            m, lvl = w["m"], w["lvl"]
            x1, y1, x2, y2 = w["rect"]
            ep = m.get("ep", min(x2 - x1, y2 - y1))
            z0, z1 = lvl["z_floor"], lvl["wall_top"]
            wall = ifcopenshell.api.root.create_entity(f, ifc_class="IfcWall", name=f"{wid} — {m.get('nom', '')}",
                                                       predefined_type="SOLIDWALL")
            if w["H"]:
                origin, xdir, length = (x1, y1, z0), (1, 0, 0), x2 - x1
            else:
                origin, xdir, length = (x2, y1, z0), (0, 1, 0), y2 - y1
            self.place(wall, origin, xdir)
            rep = ifcopenshell.api.geometry.add_wall_representation(f, context=self.body, length=length,
                                                                    height=z1 - z0, thickness=ep)
            ifcopenshell.api.geometry.assign_representation(f, product=wall, representation=rep)
            key = "peinture_facade" if w["ext"] else "enduit_interieur"
            ifcopenshell.api.material.assign_material(f, products=[wall], type="IfcMaterial", material=self.mat(key)[0])
            self._container(wall, self.storey[lvl["name"]])
            ps = ifcopenshell.api.pset.add_pset(f, product=wall, name="Pset_WallCommon")
            ifcopenshell.api.pset.edit_pset(f, pset=ps, properties={"IsExternal": w["ext"], "LoadBearing": ep >= 0.15})
            # local frame helpers: exterior face side in local y
            ext_local_y = None
            if w["ext"]:
                if w["H"]:
                    ext_local_y = 0.0 if w["normal"][1] < 0 else ep
                else:  # local y = -X ; origin at x2
                    ext_local_y = ep if w["normal"][0] < 0 else 0.0
            w["ifc"] = wall
            for o in self.openings_by_wall.get(wid, []):
                self.opening(wall, w, o, origin, xdir, ep, ext_local_y)
        # corner / T joints as IfcRelConnectsPathElements (what Bonsai creates for joined walls)
        for wid, w in self.walls.items():
            for hid, where in w.get("joins", []):
                other = self.walls.get(hid)
                if other is not None and "ifc" in other:
                    try:
                        ifcopenshell.api.geometry.connect_path(self.f, relating_element=w["ifc"], related_element=other["ifc"],
                                                               relating_connection=where, related_connection="ATPATH",
                                                               description="BUTT")
                    except Exception:
                        pass

    def opening(self, wall, w, o, origin, xdir, ep, ext_local_y):
        f = self.f
        lvl = w["lvl"]
        x1, y1, x2, y2 = w["rect"]
        start = x1 if w["H"] else y1
        a, b = o["debut"] - start, o["fin"] - start
        width, h = b - a, o["h"]
        zs = lvl["ffl"] + o.get("allege", 0)
        X = np.array(xdir, float); Y = np.cross([0, 0, 1.0], X)
        op_origin = np.array(origin, float) + X * a + np.array([0, 0, zs - origin[2]])
        op = ifcopenshell.api.root.create_entity(f, ifc_class="IfcOpeningElement", name=f"Ouverture {o['id']}",
                                                 predefined_type="OPENING")
        self.place(op, op_origin, xdir)
        rep = ifcopenshell.api.geometry.add_wall_representation(f, context=self.body, length=width, height=h,
                                                                thickness=ep + 0.1, offset=-0.05)
        ifcopenshell.api.geometry.assign_representation(f, product=op, representation=rep)
        ifcopenshell.api.feature.add_feature(f, feature=op, element=wall)

        is_door = o.get("allege", 1) < 0.05
        rep_code = o.get("repere", "")
        info = self.D.get("menuiseries", {}).get(rep_code, {})
        # depth position of the frame inside the wall (local y)
        if ext_local_y is None:
            yf1, yf2 = ep / 2 - 0.03, ep / 2 + 0.03
        elif ext_local_y == 0.0:
            yf1, yf2 = 0.05, 0.11
        else:
            yf1, yf2 = ep - 0.11, ep - 0.05
        frame, panel, glass, hw = Mesh(), Mesh(), Mesh(), Mesh()
        fw = 0.055
        if is_door:
            # frame (3 sides) + leaves
            frame.box(0, yf1, 0, fw, yf2, h).box(width - fw, yf1, 0, width, yf2, h).box(0, yf1, h - fw, width, yf2, h)
            mat_txt = (info.get("materiau") or "").lower()
            double = o.get("charniere") == "double" or width >= 1.15
            glazed = "verre" in mat_txt or rep_code == "PV"
            leaves = [(fw, width / 2 - 0.005), (width / 2 + 0.005, width - fw)] if double else [(fw, width - fw)]
            ym1, ym2 = (yf1 + yf2) / 2 - 0.022, (yf1 + yf2) / 2 + 0.022
            for la, lb in leaves:
                if glazed:
                    s = 0.07
                    panel.box(la, ym1, 0, lb, ym2, s).box(la, ym1, h - fw - s, lb, ym2, h - fw)
                    panel.box(la, ym1, 0, la + s, ym2, h - fw).box(lb - s, ym1, 0, lb, ym2, h - fw)
                    glass.box(la + s, (ym1 + ym2) / 2 - 0.004, s, lb - s, (ym1 + ym2) / 2 + 0.004, h - fw - s)
                else:
                    panel.box(la, ym1, 0.01, lb, ym2, h - fw)
                    # decorative horizontal grooves (raised strips) on exterior doors
                    if ext_local_y is not None:
                        yo = ym1 - 0.006 if ext_local_y == 0.0 else ym2
                        for zz in (0.45, 1.0, 1.55):
                            hw.box(la + 0.08, yo, zz, lb - 0.08, yo + 0.006, zz + 0.02)
                # handle
                hx = lb - 0.09 if (lb - la) < width - 0.2 or not double else la + 0.06
                yo = ym1 - 0.04 if (ext_local_y in (None, 0.0)) else ym2 + 0.02
                hw.box(hx, yo, 0.85, hx + 0.025, yo + 0.02, 1.35)
            ext = ext_local_y is not None
            leaf_key = ("porte_entree" if ext else "porte_interieure") if not glazed else "menuiserie"
            fill = self.mesh_product_local("IfcDoor", f"{rep_code} — {info.get('designation', 'Porte')}",
                                           [(frame, "menuiserie"), (panel, leaf_key), (glass, "vitrage"), (hw, "ferronnerie")],
                                           op_origin, xdir, self.storey[lvl["name"]], predefined="DOOR")
            if fill is not None:
                fill.OverallWidth, fill.OverallHeight = width, h
        else:
            frame.box(0, yf1, 0, width, yf2, fw).box(0, yf1, h - fw, width, yf2, h)
            frame.box(0, yf1, 0, fw, yf2, h).box(width - fw, yf1, 0, width, yf2, h)
            panes = [(fw, width - fw)]
            if width > 0.9:
                mid = width / 2
                frame.box(mid - 0.03, yf1, 0, mid + 0.03, yf2, h)
                panes = [(fw, mid - 0.03), (mid + 0.03, width - fw)]
            ym = (yf1 + yf2) / 2
            for pa, pb in panes:
                # sash frame + glass
                frame.box(pa, ym - 0.02, fw, pa + 0.035, ym + 0.02, h - fw).box(pb - 0.035, ym - 0.02, fw, pb, ym + 0.02, h - fw)
                frame.box(pa, ym - 0.02, fw, pb, ym + 0.02, fw + 0.035).box(pa, ym - 0.02, h - fw - 0.035, pb, ym + 0.02, h - fw)
                glass.box(pa + 0.035, ym - 0.004, fw + 0.035, pb - 0.035, ym + 0.004, h - fw - 0.035)
            fill = self.mesh_product_local("IfcWindow", f"{rep_code} — {info.get('designation', 'Fenêtre')}",
                                           [(frame, "menuiserie"), (glass, "vitrage")],
                                           op_origin, xdir, self.storey[lvl["name"]], predefined="WINDOW")
            if fill is not None:
                fill.OverallWidth, fill.OverallHeight = width, h
        if fill is not None:
            ifcopenshell.api.feature.add_filling(f, opening=op, element=fill)
        # remember exterior openings for facade decoration + render curtains
        if w["kind"] in ("facade", "mitoyen") and w["ext"]:
            n = w["normal"]
            self.meta["windows"].append({"id": o["id"], "wall": w["m"]["id"], "door": is_door, "H": w["H"],
                                         "a": o["debut"], "b": o["fin"], "z1": zs, "z2": zs + h,
                                         "face": w["face"], "normal": n, "level": lvl["name"],
                                         "facade": w["kind"] == "facade"})

    def mesh_product_local(self, ifc_class, name, items, origin, xdir, container, predefined=None):
        items = [(m, k) for m, k in items if not m.empty()]
        if not items:
            return None
        f = self.f
        el = ifcopenshell.api.root.create_entity(f, ifc_class=ifc_class, name=name, predefined_type=predefined)
        self.place(el, origin, xdir)
        rep = self.mesh_rep(items)
        ifcopenshell.api.geometry.assign_representation(f, product=el, representation=rep)
        for it, (_, k) in zip(rep.Items, items):
            ifcopenshell.api.style.assign_item_style(f, item=it, style=self.mat(k)[1])
        ifcopenshell.api.material.assign_material(f, products=[el], type="IfcMaterial", material=self.mat(items[0][1])[0])
        self._container(el, container)
        return el

    # ---------------------------------------------------------------- slabs, roof, skylight
    def slabs(self):
        f = self.f
        N = self.D["niveaux"]
        lv = self.levels
        ep = N.get("ep_plancher", 0.20)

        def slab(poly, z_top, depth, name, container, key, ptype="FLOOR"):
            s = ifcopenshell.api.root.create_entity(f, ifc_class="IfcSlab", name=name, predefined_type=ptype)
            self.place(s, (0, 0, z_top - depth))
            pts = [tuple(p) for p in list(orient(poly, 1.0).exterior.coords)[:-1]]
            rep = ifcopenshell.api.geometry.add_slab_representation(f, context=self.body, depth=depth, polyline=pts)
            ifcopenshell.api.geometry.assign_representation(f, product=s, representation=rep)
            ifcopenshell.api.material.assign_material(f, products=[s], type="IfcMaterial", material=self.mat(key)[0])
            self._container(s, container)
            return s

        slab(self.footprint, lv[0]["z_floor"], N.get("ep_dallage", 0.10), "Dallage RDC", self.storey[lv[0]["name"]], "beton", "BASESLAB")
        cour = self.D.get("courette", {}).get("rect")
        lant = self.D.get("lanterneau", {}).get("rect")
        for i, l in enumerate(lv):
            last = i == len(lv) - 1
            poly = self.footprint
            if last and cour:
                poly = poly.difference(box(*cour))
                poly = max(getattr(poly, "geoms", [poly]), key=lambda g: g.area)
            key = "dallage_terrasse" if last else "beton"
            s = slab(poly, l["slab_top"], ep, ("Dalle terrasse" if last else f"Plancher haut {l['name']}"),
                     self.storey["Terrasse" if last else lv[i + 1]["name"]], key, "ROOF" if last else "FLOOR")
            if lant and i == 0:
                lx1, ly1, lx2, ly2 = lant
                op = ifcopenshell.api.root.create_entity(f, ifc_class="IfcOpeningElement", name="Trémie lanterneau", predefined_type="OPENING")
                self.place(op, (lx1, ly1, l["slab_top"] - ep - 0.05))
                rep = ifcopenshell.api.geometry.add_wall_representation(f, context=self.body, length=lx2 - lx1, height=ep + 0.1, thickness=ly2 - ly1)
                ifcopenshell.api.geometry.assign_representation(f, product=op, representation=rep)
                ifcopenshell.api.feature.add_feature(f, feature=op, element=s)
                up, gl = Mesh(), Mesh()
                z = l["slab_top"]
                up.box(lx1 - 0.1, ly1 - 0.1, z, lx2 + 0.1, ly1, z + 0.3).box(lx1 - 0.1, ly2, z, lx2 + 0.1, ly2 + 0.1, z + 0.3)
                up.box(lx1 - 0.1, ly1, z, lx1, ly2, z + 0.3).box(lx2, ly1, z, lx2 + 0.1, ly2, z + 0.3)
                gl.box(lx1 - 0.12, ly1 - 0.12, z + 0.3, lx2 + 0.12, ly2 + 0.12, z + 0.34)
                sk = self.mesh_product("IfcWindow", "Lanterneau (puits de lumière)", [(up, "couvertine"), (gl, "vitrage")],
                                       self.storey[lv[1]["name"]] if len(lv) > 1 else self.storey["Terrasse"],
                                       predefined="SKYLIGHT")
                if sk is not None:
                    ifcopenshell.api.feature.add_filling(f, opening=op, element=sk)
        # parapet (acrotère) + coping on the terrace outline
        top = lv[-1]["slab_top"]
        h_acro = N.get("acrotere_haut", top + 0.8)
        t = N.get("acrotere_ep", 0.15)
        terr = self.footprint.difference(box(*cour)) if cour else self.footprint
        terr = max(getattr(terr, "geoms", [terr]), key=lambda g: g.area)
        self.terrace = terr
        acro, cov = Mesh(), Mesh()
        for r in rects_of(terr.difference(terr.buffer(-t, join_style=2))):
            acro.box(r[0], r[1], top, r[2], r[3], h_acro)
        if self.ST["facade"].get("acrotere_couvertine", True):
            ring_c = terr.buffer(0.03, join_style=2).difference(terr.buffer(-(t + 0.03), join_style=2))
            for r in rects_of(ring_c):
                cov.box(r[0], r[1], h_acro, r[2], r[3], h_acro + 0.05)
        self.mesh_product("IfcWall", "Acrotère terrasse", [(acro, "peinture_facade")], self.storey["Terrasse"],
                          predefined="PARAPET")
        self.mesh_product("IfcCovering", "Couvertine acrotère", [(cov, "couvertine")], self.storey["Terrasse"],
                          predefined="COPING")
        self.h_acro = h_acro

    # ---------------------------------------------------------------- stair, railing, claustra
    def stair(self):
        E = self.D.get("escalier")
        if not E or "x1" not in E:
            return
        z0, h, g, n = E["niveau_depart"], E["hauteur_marche"], E["giron"], E["n_contremarches"]
        yd, x1, x2 = E["y_depart"], E["x1"], E["x2"]
        t = E.get("ep_paillasse", 0.15)
        slope = h / g
        tv = t / math.cos(math.atan(slope))
        y_end = yd + (n - 1) * g
        z_top = z0 + n * h
        prof = [(yd, z0)]
        for i in range(n - 1):
            prof += [(yd + i * g, z0 + (i + 1) * h), (yd + (i + 1) * g, z0 + (i + 1) * h)]
        prof += [(y_end, z_top)]
        z_under_end = z0 + (y_end - yd) * slope + h - tv
        prof += [(y_end, min(z_under_end, z_top - t))]
        y_hit = yd + max(0.0, (tv - h) / slope)
        prof += [(y_hit, z0)]
        clean = [prof[0]]
        for p in prof[1:]:
            if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
                clean.append(p)
        flight = Mesh().extrude_x(clean, x1, x2)
        land = Mesh()
        if E.get("palier"):
            a, b, c, d = E["palier"]
            land.box(a, b, z_top - t, c, d, z_top)
        cont = self.storey[self.levels[0]["name"]]
        st = self.mesh_product("IfcStair", "Escalier extérieur béton armé", [(flight, "couvertine"), (land, "couvertine")],
                               cont, predefined="STRAIGHT_RUN_STAIR",
                               psets={"Pset_StairCommon": {"NumberOfRiser": n, "NumberOfTreads": n - 1,
                                                           "RiserHeight": h, "TreadLength": g, "IsExternal": True}})
        cols = Mesh()
        for p in self.D.get("poteaux_escalier", []):
            cols.box(p["x"] - 0.1, p["y"] - 0.1, self.TN, p["x"] + 0.1, p["y"] + 0.1, p.get("haut", 1.0))
        self.mesh_product("IfcColumn", "Poteaux escalier", [(cols, "peinture_facade")], cont, predefined="COLUMN")
        # guard rail on the open side (side away from the building)
        gh = E.get("garde_corps_h", 1.0)
        cx = self.footprint.centroid.x
        xo = x1 + 0.04 if abs(x1 - cx) > abs(x2 - cx) else x2 - 0.04
        rail = Mesh()
        rail.bar((xo, yd, z0 + h + gh), (xo, y_end, z_top + gh), 0.05, 0.04)
        rail.bar((xo, yd, z0 + h + 0.12), (xo, y_end, z_top + 0.12), 0.03, 0.03)
        k = 0
        while True:
            yy = yd + 0.06 + k * 0.12
            if yy >= y_end:
                break
            zst = z0 + (math.floor((yy - yd) / g) + 1) * h
            rail.bar((xo, yy, zst), (xo, yy, z0 + h + gh + (yy - yd) * slope), 0.02)
            k += 1
        rail.bar((xo, yd, z0), (xo, yd, z0 + h + gh), 0.05)
        self.mesh_product("IfcRailing", "Garde-corps escalier", [(rail, "ferronnerie")], cont, predefined="GUARDRAIL")
        # claustra screen on the landing outer side (privacy + ventilation)
        if self.ST["facade"].get("claustra_escalier") and E.get("palier"):
            a, b, c, d = E["palier"]
            xs = a + 0.03 if abs(a - cx) > abs(c - cx) else c - 0.03
            cl = Mesh()
            zt = z_top + 2.3
            cl.bar((xs, b, z_top), (xs, d, z_top), 0.06, 0.06).bar((xs, b, zt), (xs, d, zt), 0.06, 0.06)
            yy = b + 0.05
            while yy < d - 0.02:
                cl.box(xs - 0.03, yy, z_top, xs + 0.03, yy + 0.045, zt)
                yy += 0.11
            self.mesh_product("IfcMember", "Claustra bois palier", [(cl, "claustra")], self.storey[self.levels[-1]["name"]],
                              predefined="USERDEFINED", object_type="CLAUSTRA")
        self.stair_info = {"x1": x1, "x2": x2, "y1": yd, "y2": y_end, "z_top": z_top}

    # ---------------------------------------------------------------- facade beautification
    def facade(self):
        F = self.ST["facade"]
        lv = self.levels
        enc, app, cas, ail, acc, auv, plinth, band = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
        b, p = 0.09, 0.03

        def face_box(w_or, face, s1, s2, z1, z2, out1, out2):
            """Box on a wall face: along-span s1..s2, outward distance out1..out2."""
            H, n = w_or
            if H:
                y_a, y_b = face + n[1] * out1, face + n[1] * out2
                return (s1, min(y_a, y_b), z1, s2, max(y_a, y_b), z2)
            x_a, x_b = face + n[0] * out1, face + n[0] * out2
            return (min(x_a, x_b), s1, z1, max(x_a, x_b), s2, z2)

        for o in self.meta["windows"]:
            if not o["facade"]:
                continue
            k = (o["H"], o["normal"])
            a, bb, z1, z2 = o["a"], o["b"], o["z1"], o["z2"]
            if F.get("encadrements"):
                enc.box(*face_box(k, o["face"], a - b, a, z1 - (0 if o["door"] else b), z2 + b, 0, p))
                enc.box(*face_box(k, o["face"], bb, bb + b, z1 - (0 if o["door"] else b), z2 + b, 0, p))
                enc.box(*face_box(k, o["face"], a, bb, z2, z2 + b, 0, p))
                if not o["door"]:
                    enc.box(*face_box(k, o["face"], a, bb, z1 - b, z1, 0, p))
            if F.get("appuis") and not o["door"]:
                app.box(*face_box(k, o["face"], a - b - 0.03, bb + b + 0.03, z1 - b - 0.05, z1 - b + 0.01, 0, p + 0.05))
            if F.get("casquettes") and not o["door"]:
                cas.box(*face_box(k, o["face"], a - b - 0.06, bb + b + 0.06, z2 + b + 0.04, z2 + b + 0.12, 0, 0.42))
            if F.get("ailettes") and not o["door"]:
                for s in (a - b - 0.07, bb + b + 0.01):
                    ail.box(*face_box(k, o["face"], s, s + 0.06, z1 - b - 0.06, z2 + b + 0.12, 0, 0.36))
        # bands at slab edges + plinth, on facade walls of the first level (full building height faces)
        for fdesc in self.meta["facades"]:
            k = (fdesc["H"], tuple(fdesc["normal"]))
            s1, s2 = fdesc["span"]
            if F.get("bandeaux"):
                ext_ = 0.04 if fdesc["H"] else 0.0
                for l in lv:
                    band.box(*face_box(k, fdesc["face"], s1 - ext_, s2 + ext_, l["slab_top"] - 0.24, l["slab_top"] + 0.04, 0, 0.04))
            if F.get("soubassement"):
                cuts = sorted((o["a"] - 0.0, o["b"]) for o in self.meta["windows"]
                              if o["wall"] == fdesc["wall"] and o["door"] and o["level"] == lv[0]["name"])
                cur = s1
                for ca, cb in cuts + [(s2, s2)]:
                    if ca - cur > 0.05:
                        plinth.box(*face_box(k, fdesc["face"], cur, ca, self.TN, 0.45, 0, 0.025))
                    cur = cb
        # entrance: accent panel + canopy
        if self.entrance is not None:
            m = self.main
            k = (m["H"], m["normal"])
            a, bb = self.entrance["debut"], self.entrance["fin"]
            zt = lv[0]["ffl"] + self.entrance["h"]
            s1, s2 = m["span"]
            pa, pb = max(s1, a - 0.85), min(s2, bb + 0.85)
            ztop = lv[0]["slab_top"] - 0.24
            acc.box(*face_box(k, m["face"], pa, a - b, 0.45, ztop, 0, 0.02))
            acc.box(*face_box(k, m["face"], bb + b, pb, 0.45, ztop, 0, 0.02))
            acc.box(*face_box(k, m["face"], a - b, bb + b, zt + b, ztop, 0, 0.02))
            if F.get("auvent_entree"):
                auv.box(*face_box(k, m["face"], a - 0.75, bb + 0.75, zt + 0.28, zt + 0.40, 0, 1.10))
            self.meta["entrance"] = {"a": a, "b": bb, "face": m["face"], "normal": m["normal"], "H": m["H"]}
        cont = self.storey[lv[0]["name"]]
        self.mesh_product("IfcCovering", "Encadrements de baies", [(enc, "encadrement")], cont, predefined="CLADDING")
        self.mesh_product("IfcCovering", "Appuis de fenêtres", [(app, "couvertine")], cont, predefined="COPING")
        self.mesh_product("IfcShadingDevice", "Casquettes brise-soleil", [(cas, "couvertine")], cont, predefined="SHUTTER")
        self.mesh_product("IfcShadingDevice", "Ailettes verticales bois", [(ail, "claustra")], cont, predefined="LOUVER")
        self.mesh_product("IfcCovering", "Bandeaux de nez de dalle", [(band, "peinture_bandeau")], cont, predefined="CLADDING")
        self.mesh_product("IfcCovering", "Soubassement pierre", [(plinth, "soubassement")], cont, predefined="CLADDING")
        self.mesh_product("IfcCovering", "Panneau d'entrée (peinture accent)", [(acc, "peinture_accent")], cont, predefined="CLADDING")
        self.mesh_product("IfcShadingDevice", "Auvent d'entrée", [(auv, "couvertine")], cont, predefined="AWNING")

        # pergola + planters on the terrace
        if F.get("pergola_terrasse"):
            x1, y1, x2, y2 = self.terrace.bounds
            top = lv[-1]["slab_top"]
            mf = self.main
            # put the pergola on the main-facade side, at the end away from the stair landing
            px1, px2 = x1 + 0.6, min(x1 + 0.6 + 4.2, x2 - 0.6)
            if mf["H"]:
                py1, py2 = (y1 + 0.6, y1 + 0.6 + 3.2) if mf["normal"][1] < 0 else (y2 - 3.8, y2 - 0.6)
            else:
                py1, py2 = y1 + 0.6, min(y1 + 3.8, y2 - 0.6)
            per = Mesh()
            hp = 2.5
            for xx in (px1, px2 - 0.12):
                for yy in (py1, py2 - 0.12):
                    per.box(xx, yy, top, xx + 0.12, yy + 0.12, top + hp)
            per.box(px1 - 0.15, py1, top + hp, px2 + 0.15, py1 + 0.08, top + hp + 0.2)
            per.box(px1 - 0.15, py2 - 0.08, top + hp, px2 + 0.15, py2, top + hp + 0.2)
            xx = px1
            while xx < px2:
                per.box(xx, py1 - 0.2, top + hp + 0.2, xx + 0.05, py2 + 0.2, top + hp + 0.35)
                xx += 0.25
            self.mesh_product("IfcBuildingElementProxy", "Pergola terrasse", [(per, "pergola")], self.storey["Terrasse"],
                              predefined="USERDEFINED", object_type="PERGOLA")
            pots, soil = Mesh(), Mesh()
            for (cx, cy) in ((px2 + 0.5, py1 + 0.3), (px2 + 0.5, py2 - 0.3)):
                if self.terrace.contains(box(cx - 0.35, cy - 0.35, cx + 0.35, cy + 0.35)):
                    pots.box(cx - 0.35, cy - 0.35, top, cx + 0.35, cy + 0.35, top + 0.55)
                    soil.box(cx - 0.3, cy - 0.3, top + 0.5, cx + 0.3, cy + 0.3, top + 0.52)
                    self.add_plant("frangipanier" if cy < (py1 + py2) / 2 else "laurier_rose", cx, cy, top + 0.52, scale=0.75)
            self.mesh_product("IfcFurnishingElement", "Jardinières terrasse", [(pots, "jardiniere"), (soil, "terre")],
                              self.storey["Terrasse"], object_type="JARDINIERE")

    # ---------------------------------------------------------------- landscape
    def add_plant(self, species, x, y, z=None, scale=1.0, context=False, rot=0.0):
        sp = self.species[species]
        z = self.yard_z if z is None else z
        rec = {"species": species, "kind": sp["kind"], "x": round(x, 3), "y": round(y, 3), "z": round(z, 3),
               "h": round(sp["h"] * scale, 2), "crown": round(sp["crown"] * scale, 2), "leaf": sp["leaf"],
               "flower": sp.get("flower"), "context": context, "rot": rot}
        self.meta["vegetation"].append(rec)
        return rec

    def landscape(self):
        f = self.f
        C = self.ST["cloture"]
        px1, py1, px2, py2 = self.meta["parcel"]
        TN, yz = self.TN, self.yard_z
        t = 0.2
        # ---- boundary wall: parcel boundary minus building footprint
        ring = LineString(list(self.parcel.exterior.coords))
        free = ring.difference(self.footprint.buffer(0.02))
        segs = []
        for g in getattr(free, "geoms", [free]):
            cs = list(g.coords)
            for p, q in zip(cs[:-1], cs[1:]):
                if math.dist(p, q) > 0.05:
                    segs.append((p, q))
        mn = self.main["normal"]
        street_edge = ("y", py1) if mn == (0, -1) else ("y", py2) if mn == (0, 1) else ("x", px1) if mn == (-1, 0) else ("x", px2)

        def on_street(p, q):
            ax, v = street_edge
            i = 1 if ax == "y" else 0
            return abs(p[i] - v) < 0.01 and abs(q[i] - v) < 0.01

        wallm, cop, grille, piers, caps, gate_frame, gate_bars, gate_plate, plinth = (Mesh() for _ in range(9))
        hh, hp = C.get("hauteur", 2.0), C.get("partie_pleine", 1.1)
        gate = None
        ent = self.entrance
        cxp, cyp = self.parcel.centroid.x, self.parcel.centroid.y
        self.fence_segments = []
        for p, q in segs:
            p, q = np.array(p), np.array(q)
            d = (q - p) / np.linalg.norm(q - p)
            nin = np.array([cxp, cyp]) - (p + q) / 2
            nrm = np.array([-d[1], d[0]])
            if np.dot(nrm, nin) < 0:
                nrm = -nrm
            street = on_street(tuple(p), tuple(q))
            kind = C.get("type", "mixte") if street else "pleine"
            self.fence_segments.append({"p": p.tolist(), "q": q.tolist(), "n": nrm.tolist(), "street": street})
            L = np.linalg.norm(q - p)
            cuts = []
            if street and ent is not None and gate is None:
                c = (ent["debut"] + ent["fin"]) / 2
                axis = 0 if abs(d[0]) > 0.5 else 1
                s = (c - p[axis]) / d[axis] if abs(d[axis]) > 0.5 else None
                if s is not None and 0.8 < s < L - 0.8:
                    gw = 1.3
                    cuts = [(s - gw / 2, s + gw / 2)]
                    gate = (p + d * (s - gw / 2), p + d * (s + gw / 2), nrm)
            # pieces between cuts
            parts, cur = [], 0.0
            for a, b in cuts + [(L, L)]:
                if a - cur > 0.02:
                    parts.append((cur, a))
                cur = b
            top_solid = hh if kind == "pleine" else hp
            for a, b in parts:
                A, B = p + d * a, p + d * b
                quad = [A, B, B + nrm * t, A + nrm * t]
                wallm.prism(quad, TN, TN + top_solid)
                if street:
                    plinth.prism([A - nrm * 0.025, B - nrm * 0.025, B, A], TN, TN + 0.42)
                cop.prism([A - nrm * 0.03, B - nrm * 0.03, B + nrm * (t + 0.03), A + nrm * (t + 0.03)], TN + top_solid, TN + top_solid + 0.05)
                if kind == "mixte":
                    mid = nrm * (t / 2)
                    z1, z2 = TN + top_solid + 0.05, TN + hh
                    grille.bar(np.r_[A + mid, z2 - 0.02], np.r_[B + mid, z2 - 0.02], 0.05, 0.04)
                    grille.bar(np.r_[A + mid, z1 + 0.05], np.r_[B + mid, z1 + 0.05], 0.04, 0.03)
                    k = 0.08
                    while k < (b - a) - 0.05:
                        P = A + d * k + mid
                        grille.bar(np.r_[P, z1], np.r_[P, z2], 0.022)
                        k += 0.12
            # piers
            if C.get("piliers", True) or kind == "mixte":
                stations = {0.0, L} | {c for ab in cuts for c in ab}
                if street:
                    n_int = max(0, int(L // 3.2))
                    for i in range(1, n_int + 1):
                        s = i * L / (n_int + 1)
                        if all(abs(s - c) > 0.9 for ab in cuts for c in ab):
                            stations.add(s)
                for s in stations:
                    P = p + d * s + nrm * (t / 2)
                    piers.prism([P + (-0.19, -0.19), P + (0.19, -0.19), P + (0.19, 0.19), P + (-0.19, 0.19)], TN, TN + hh + 0.12)
                    caps.prism([P + (-0.24, -0.24), P + (0.24, -0.24), P + (0.24, 0.24), P + (-0.24, 0.24)], TN + hh + 0.12, TN + hh + 0.18)
        self.mesh_product("IfcWall", "Mur de clôture", [(wallm, "cloture")], self.site, predefined="USERDEFINED", object_type="MUR DE CLOTURE")
        self.mesh_product("IfcCovering", "Couvertine clôture", [(cop, "couvertine")], self.site, predefined="COPING")
        self.mesh_product("IfcCovering", "Soubassement pierre clôture", [(plinth, "soubassement")], self.site, predefined="CLADDING")
        self.mesh_product("IfcRailing", "Grille de clôture", [(grille, "ferronnerie")], self.site, predefined="BALUSTRADE")
        self.mesh_product("IfcColumn", "Piliers de clôture", [(piers, "cloture"), (caps, "couvertine")], self.site, predefined="COLUMN")
        if gate is not None:
            A, B, nrm = gate
            d = (B - A) / np.linalg.norm(B - A)
            mid = nrm * 0.1
            z1, z2 = TN + 0.03, TN + hh - 0.05
            W = np.linalg.norm(B - A)
            for s1, s2 in ((0.02, W / 2 - 0.01), (W / 2 + 0.01, W - 0.02)):
                P1, P2 = A + d * s1 + mid, A + d * s2 + mid
                gate_frame.bar(np.r_[P1, z1], np.r_[P1, z2], 0.05).bar(np.r_[P2, z1], np.r_[P2, z2], 0.05)
                gate_frame.bar(np.r_[P1, z2], np.r_[P2, z2], 0.05).bar(np.r_[P1, z1], np.r_[P2, z1], 0.05)
                q1, q2 = P1 + d * 0.02, P2 - d * 0.02
                gate_plate.prism([q1 - nrm * 0.008, q2 - nrm * 0.008, q2 + nrm * 0.008, q1 + nrm * 0.008], z1 + 0.04, z1 + 1.0)
                k = 0.06
                while k < (s2 - s1) - 0.04:
                    P = P1 + d * k
                    gate_bars.bar(np.r_[P, z1 + 1.0], np.r_[P, z2], 0.02)
                    k += 0.11
            g = self.mesh_product("IfcDoor", "Portillon d'entrée (acier)", [(gate_frame, "ferronnerie"), (gate_bars, "ferronnerie"),
                                                                          (gate_plate, "ferronnerie")], self.site, predefined="GATE")
            self.gate = (A.tolist(), B.tolist(), nrm.tolist())
        else:
            self.gate = None
        self.meta["fence"] = {"segments": self.fence_segments, "h": hh, "solid": hp, "t": t, "TN": TN,
                              "type": C.get("type", "mixte")}

        # ---- yard: paving, path, planting beds
        inner = self.parcel.buffer(-t, join_style=2)
        yard = inner.difference(self.footprint)
        if self.stair_zone is not None:
            yard = yard.difference(self.stair_zone.buffer(0.05, join_style=2))
        path = None
        if self.gate is not None and self.entrance is not None:
            A, B, nrm = (np.array(v) for v in self.gate)
            c = (A + B) / 2
            m = self.main
            if m["H"]:
                path = box(c[0] - 0.75, min(c[1], m["face"]), c[0] + 0.75, max(c[1], m["face"]))
            else:
                path = box(min(c[0], m["face"]), c[1] - 0.75, max(c[0], m["face"]), c[1] + 0.75)
        # beds along facade walls (under windows) and along the fence
        beds = []
        for fd in self.meta["facades"]:
            s1, s2 = fd["span"]
            n = fd["normal"]
            depth_avail = self._yard_depth(fd)
            dep = min(0.75, (depth_avail - 0.9) / 2) if depth_avail < 3.2 else 0.9
            if dep < 0.35:
                continue
            if fd["H"]:
                y_a = fd["face"] + n[1] * dep
                bed = box(s1, min(fd["face"], y_a), s2, max(fd["face"], y_a))
            else:
                x_a = fd["face"] + n[0] * dep
                bed = box(min(fd["face"], x_a), s1, max(fd["face"], x_a), s2)
            for o in self.meta["windows"]:
                if o["wall"] == fd["wall"] and o["door"]:
                    if fd["H"]:
                        bed = bed.difference(box(o["a"] - 0.5, -1e3, o["b"] + 0.5, 1e3))
                    else:
                        bed = bed.difference(box(-1e3, o["a"] - 0.5, 1e3, o["b"] + 0.5))
            beds.append(("facade", bed, fd))
        for sg in self.fence_segments:
            p, q, n = np.array(sg["p"]), np.array(sg["q"]), np.array(sg["n"])
            fdep = 0.7
            P1, Q1 = p + n * t, q + n * t
            bed = Polygon([P1, Q1, Q1 + n * fdep, P1 + n * fdep]).buffer(0)
            beds.append(("fence", bed, sg))
        bed_geoms = []
        for kind, bed, ref in beds:
            g2 = bed.intersection(yard)
            if path is not None:
                g2 = g2.difference(path.buffer(0.05, join_style=2))
            if self.gate is not None:
                A, B, _ = (np.array(v) for v in self.gate)
                g2 = g2.difference(LineString([A, B]).buffer(0.9, cap_style=2))
            if not g2.is_empty and g2.area > 0.2:
                bed_geoms.append((kind, g2, ref))
        bed_union = unary_union([g for _, g, _ in bed_geoms]) if bed_geoms else Polygon()
        paving = yard.difference(bed_union)
        self.q_land = {"pavage": paving.area + (self.stair_zone.intersection(inner).area if self.stair_zone is not None else 0),
                       "massifs": bed_union.area,
                       "bordures": sum(g.length for _, g, _ in bed_geoms)}
        pav, soil, curb = Mesh(), Mesh(), Mesh()
        for r in rects_of(paving):
            pav.box(r[0], r[1], TN, r[2], r[3], yz)
        for r in rects_of(bed_union, min_area=0.05):
            soil.box(r[0], r[1], TN, r[2], r[3], yz + 0.06)
        for _, g, _ in bed_geoms:
            for poly in getattr(g, "geoms", [g]):
                if poly.geom_type != "Polygon":
                    continue
                cs = list(orient(poly, 1.0).exterior.coords)
                for a, b in zip(cs[:-1], cs[1:]):
                    a, b = np.array(a), np.array(b)
                    dd = (b - a) / max(np.linalg.norm(b - a), 1e-9)
                    nn = np.array([-dd[1], dd[0]])
                    curb.prism([a, b, b + nn * 0.06, a + nn * 0.06], TN, yz + 0.14)
        # stair foot area paved too
        if self.stair_zone is not None:
            for r in rects_of(self.stair_zone.intersection(inner)):
                pav.box(r[0], r[1], TN, r[2], r[3], yz - 0.001)
        self.mesh_product("IfcSlab", "Pavage cour", [(pav, "pavage")], self.site, predefined="USERDEFINED", object_type="PAVAGE")
        self.mesh_product("IfcGeographicElement", "Massifs plantés (terre végétale)", [(soil, "terre")], self.site,
                          predefined="USERDEFINED", object_type="MASSIF")
        self.mesh_product("IfcBuildingElementProxy", "Bordures de massifs", [(curb, "jardiniere")], self.site,
                          predefined="USERDEFINED", object_type="BORDURE")
        terr = Mesh().box(px1, py1, TN - 0.3, px2, py2, TN - 0.001)
        self.mesh_product("IfcGeographicElement", "Terrain naturel (parcelle)", [(terr, "terrain")], self.site, predefined="TERRAIN")

        # ---- plants
        self.place_plants(bed_geoms)
        veg_items = []
        for v in self.meta["vegetation"]:
            if v["context"]:
                continue
            trunk, crown = Mesh(), Mesh()
            if v["kind"] in ("palm", "tree"):
                trunk.cylinder(v["x"], v["y"], v["z"], v["z"] + v["h"] * 0.8, 0.12 if v["kind"] == "palm" else 0.1, 8)
                crown.blob(v["x"], v["y"], v["z"] + v["h"] * 0.82, v["crown"] / 2, v["h"] * 0.18 if v["kind"] == "palm" else v["h"] * 0.3)
            else:
                crown.blob(v["x"], v["y"], v["z"] + v["h"] / 2, v["crown"] / 2, v["h"] / 2)
            label = self.species[v["species"]]["label"]
            el = self.mesh_product("IfcGeographicElement", label, [(trunk, "pergola"), (crown, "gazon")], self.site,
                                   predefined="USERDEFINED", object_type="VEGETATION",
                                   psets={"Pset_Vegetation": {"Espece": label, "Hauteur": v["h"], "Diametre_couronne": v["crown"]}})
        # ---- context (render only): street, sidewalks, neighbours, street trees
        self.context()

    def _yard_depth(self, fd):
        px1, py1, px2, py2 = self.meta["parcel"]
        n = fd["normal"]
        if fd["H"]:
            return (fd["face"] - py1) if n[1] < 0 else (py2 - fd["face"])
        return (fd["face"] - px1) if n[0] < 0 else (px2 - fd["face"])

    def place_plants(self, bed_geoms):
        pal = self.ST["vegetation"]["palette"]
        has = lambda s: s in pal
        palms = [s for s in pal if s.startswith("palmier")]
        shrubs = [s for s in pal if self.species[s]["kind"] in ("shrub", "succulent")] or ["laurier_rose"]
        climbers = [s for s in pal if self.species[s]["kind"] == "climber"]
        trees = [s for s in pal if self.species[s]["kind"] == "tree" and s != "neem"]
        placed = []

        def free(x, y, r):
            return all(math.hypot(x - v["x"], y - v["y"]) > r + 0.35 * v["crown"] for v in placed)

        def put(sp, x, y, **kw):
            placed.append(self.add_plant(sp, x, y, **kw))

        # palms near parcel corners inside fence beds
        corners = [(x, y) for x in self.parcel.bounds[0::2] for y in self.parcel.bounds[1::2]]
        cands = []
        for kind, g, ref in bed_geoms:
            if kind != "fence":
                continue
            for poly in getattr(g, "geoms", [g]):
                if poly.geom_type != "Polygon" or poly.area < 0.45:
                    continue
                x1, y1, x2, y2 = poly.bounds
                for cx, cy in ((x1 + 0.4, y1 + 0.35), (x2 - 0.4, y2 - 0.35), (x1 + 0.4, y2 - 0.35), (x2 - 0.4, y1 + 0.35)):
                    if poly.buffer(1e-6).contains(box(cx - 0.05, cy - 0.05, cx + 0.05, cy + 0.05)):
                        dmin = min(math.hypot(cx - a, cy - b) for a, b in corners)
                        cands.append((dmin, cx, cy))
        cands.sort()
        n_palm = 0
        for _, cx, cy in cands:
            if palms and n_palm < 3 and free(cx, cy, 1.6):
                put(palms[n_palm % len(palms)], cx, cy, scale=1.0 - 0.08 * n_palm, rot=0.7 * n_palm)
                n_palm += 1
        # a flowering tree in the largest side-yard bed
        best = None
        for kind, g, ref in bed_geoms:
            if kind == "fence" and not ref["street"]:
                for poly in getattr(g, "geoms", [g]):
                    if poly.geom_type == "Polygon" and (best is None or poly.area > best.area):
                        best = poly
        if best is not None and trees:
            c = best.representative_point()
            if free(c.x, c.y, 1.4):
                put(trees[0], c.x, c.y)
        # climbers along fence beds (first), then shrubs along facade beds
        for kind, g, ref in sorted(bed_geoms, key=lambda b: 0 if b[0] == "fence" else 1):
            for poly in getattr(g, "geoms", [g]):
                if poly.geom_type != "Polygon" or poly.area < 0.15:
                    continue
                x1, y1, x2, y2 = poly.bounds
                along_x = (x2 - x1) >= (y2 - y1)
                L = (x2 - x1) if along_x else (y2 - y1)
                step = 2.6 if kind == "fence" else 1.25
                k = step / 2
                i = 0
                while k < L - 0.2:
                    x = x1 + k if along_x else (x1 + x2) / 2
                    y = (y1 + y2) / 2 if along_x else y1 + k
                    if poly.buffer(1e-6).contains(box(x - 0.05, y - 0.05, x + 0.05, y + 0.05)):
                        if kind == "fence" and climbers and free(x, y, 0.55):
                            put(climbers[i % len(climbers)], x, y, rot=i * 1.3)
                        elif kind == "facade" and free(x, y, 0.45):
                            put(shrubs[i % len(shrubs)], x, y, scale=0.9 + 0.1 * (i % 2), rot=i * 0.9)
                    k += step
                    i += 1

    def context(self):
        px1, py1, px2, py2 = self.meta["parcel"]
        TN = self.TN
        ctx = self.meta["context"]
        mn = self.main["normal"]
        # Street in front of the main facade (assumes main facade faces -Y, the usual case; other cases rotate later in render)
        if tuple(mn) == (0, -1):
            ctx += [
                {"name": "trottoir", "box": [px1 - 25, py1 - 2.2, TN - 0.2, px2 + 25, py1, TN + 0.12], "mat": "sidewalk"},
                {"name": "bordure", "box": [px1 - 25, py1 - 2.35, TN - 0.2, px2 + 25, py1 - 2.2, TN + 0.14], "mat": "curb"},
                {"name": "chaussee", "box": [px1 - 25, py1 - 10.35, TN - 0.3, px2 + 25, py1 - 2.35, TN - 0.02], "mat": "asphalt"},
                {"name": "bordure_face", "box": [px1 - 25, py1 - 10.5, TN - 0.2, px2 + 25, py1 - 10.35, TN + 0.14], "mat": "curb"},
                {"name": "trottoir_face", "box": [px1 - 25, py1 - 12.7, TN - 0.2, px2 + 25, py1 - 10.5, TN + 0.12], "mat": "sidewalk"},
                {"name": "sol_lointain", "box": [px1 - 400, py1 - 400, TN - 0.5, px2 + 400, py2 + 400, TN - 0.31], "mat": "sand"},
                {"name": "voisin_droit", "box": [px2, py1 + 3.0, TN, px2 + 11, py2 + 1.0, 5.9], "mat": "neighbour_a"},
                {"name": "voisin_droit_acro", "box": [px2, py1 + 3.0, 5.9, px2 + 11, py1 + 3.15, 6.6], "mat": "neighbour_a"},
                {"name": "cloture_voisin_droit", "box": [px2 + 0.01, py1 - 0.2, TN, px2 + 11, py1, TN + 1.9], "mat": "neighbour_a"},
                {"name": "voisin_arriere", "box": [px1 - 1, py2 + 0.01, TN, px2 + 1, py2 + 9, 7.4], "mat": "neighbour_b"},
                {"name": "voisin_gauche", "box": [px1 - 12, py1 + 3.0, TN, px1 - 0.25, py2 + 1.0, 3.4], "mat": "neighbour_c"},
                {"name": "cloture_voisin_gauche", "box": [px1 - 12, py1 - 0.2, TN, px1 - 0.25, py1, TN + 1.9], "mat": "neighbour_c"},
            ]
            self.add_plant("neem", px1 - 3.2, py1 - 1.1, z=TN + 0.12, context=True, rot=0.4)
            self.add_plant("neem", px2 + 3.5, py1 - 1.1, z=TN + 0.12, scale=0.92, context=True, rot=2.1)


def quantities(b):
    """Finishes + landscaping quantities (avant-métré) for the DQE lots 'Peinture', 'Façades', 'VRD / Aménagements'."""
    M = b.meta["materials"]
    rows = []
    lv = b.levels
    paint_ext = paint_mit = 0.0
    for wid, w in b.walls.items():
        if not w["ext"]:
            continue
        x1, y1, x2, y2 = w["m"]["rect"]
        L = (x2 - x1) if w["H"] else (y2 - y1)
        H = w["lvl"]["slab_top"] - w["lvl"]["z_floor"] + (0.2 if w["lvl"] is lv[0] else 0)
        holes = sum((o["fin"] - o["debut"]) * o["h"] for o in b.openings_by_wall.get(wid, []))
        if w["kind"] == "facade":
            paint_ext += L * H - holes
        else:
            paint_mit += L * H - holes
    perim = b.terrace.exterior.length
    acro_h = b.h_acro - lv[-1]["slab_top"]
    paint_ext += perim * acro_h * 2
    rows.append(("Peinture façades extérieures (impression + 2 couches)", "m²", paint_ext, M["peinture_facade"]["name"] + " " + M["peinture_facade"].get("ral", "")))
    rows.append(("Enduit + peinture murs mitoyens", "m²", paint_mit, M["peinture_facade"]["name"]))
    win = [o for o in b.meta["windows"] if o["facade"]]
    enc = sum(2 * (o["b"] - o["a"]) + 2 * (o["z2"] - o["z1"]) if not o["door"] else (o["b"] - o["a"]) + 2 * (o["z2"] - o["z1"]) for o in win)
    F = b.ST["facade"]
    if F.get("encadrements"):
        rows.append(("Encadrements de baies en relief", "ml", enc, M["encadrement"]["name"]))
    if F.get("appuis"):
        rows.append(("Appuis de fenêtres préfabriqués", "u", sum(1 for o in win if not o["door"]), M["couvertine"]["name"]))
    if F.get("casquettes"):
        rows.append(("Casquettes brise-soleil BA au-dessus des baies", "u", sum(1 for o in win if not o["door"]), M["couvertine"]["name"]))
    if F.get("ailettes"):
        rows.append(("Ailettes verticales bois", "u", 2 * sum(1 for o in win if not o["door"]), M["claustra"]["name"]))
    fac_len = sum(f["span"][1] - f["span"][0] for f in b.meta["facades"])
    if F.get("bandeaux"):
        rows.append(("Bandeaux de nez de dalle (peinture contrastée)", "ml", fac_len * len(lv), M["peinture_bandeau"]["name"]))
    if F.get("soubassement"):
        rows.append(("Soubassement parement pierre h = 0,65 m", "m²", fac_len * 0.65, M["soubassement"]["name"]))
    rows.append(("Couvertine d'acrotère", "ml", perim, M["couvertine"]["name"]))
    if F.get("pergola_terrasse"):
        rows.append(("Pergola terrasse bois (env. 4,2 x 3,2 m)", "u", 1, M["pergola"]["name"]))
    if F.get("claustra_escalier"):
        rows.append(("Claustra bois palier escalier", "u", 1, M["claustra"]["name"]))
    if F.get("auvent_entree") and b.entrance is not None:
        rows.append(("Auvent d'entrée BA", "u", 1, M["couvertine"]["name"]))
    fence = b.meta.get("fence", {})
    seg_len = [math.dist(sg["p"], sg["q"]) for sg in fence.get("segments", [])]
    street_len = sum(L for L, sg in zip(seg_len, fence.get("segments", [])) if sg["street"])
    rows.append(("Mur de clôture maçonné (agglos 20 + enduit)", "ml", sum(seg_len), M["cloture"]["name"]))
    rows.append(("Peinture clôture (2 faces)", "m²", sum(seg_len) * fence.get("h", 2) * 2, M["cloture"]["name"]))
    if fence.get("type") == "mixte":
        rows.append(("Grille acier sur muret (côté rue)", "ml", street_len, M["ferronnerie"]["name"]))
    rows.append(("Soubassement pierre clôture côté rue", "m²", street_len * 0.42, M["soubassement"]["name"]))
    if b.gate:
        rows.append(("Portillon acier 2 vantaux", "u", 1, M["ferronnerie"]["name"]))
    q = getattr(b, "q_land", {})
    rows.append(("Pavage de cour (pavés béton sur lit de sable)", "m²", q.get("pavage", 0), M["pavage"]["name"]))
    rows.append(("Massifs plantés : terre végétale 30 cm + paillage", "m²", q.get("massifs", 0), M["terre"]["name"]))
    rows.append(("Bordures de massifs", "ml", q.get("bordures", 0), M["jardiniere"]["name"]))
    counts = {}
    for v in b.meta["vegetation"]:
        if not v["context"]:
            counts[v["species"]] = counts.get(v["species"], 0) + 1
    for sp, n in counts.items():
        rows.append((f"Fourniture et plantation — {b.species[sp]['label']}", "u", n, f"h ≈ {b.species[sp]['h']} m"))
    rows.append(("Arrosage goutte-à-goutte des massifs", "ens", 1, "programmateur + gaines"))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projet", help="dossier livrables/<code> contenant donnees_projet.json")
    ap.add_argument("--style", default=None, help="djibouti-contemporain | djibouti-traditionnel | sable-moderne")
    ap.add_argument("--amenagement", default=None, help="amenagement.json (palette/facade/clôture/végétation overrides)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    data = json.load(open(os.path.join(a.projet, "donnees_projet.json"), encoding="utf-8"))
    am_path = a.amenagement or os.path.join(a.projet, "amenagement.json")
    am = json.load(open(am_path, encoding="utf-8")) if os.path.exists(am_path) else {}
    style = a.style or am.get("style") or "djibouti-contemporain"
    out = a.out or os.path.join(a.projet, "3d")
    os.makedirs(out, exist_ok=True)
    b = Builder(data, style, am)
    b.compute_levels()
    b.analyse()
    b.storeys()
    b.walls_and_openings()
    b.slabs()
    b.stair()
    b.facade()
    b.landscape()
    code = data["projet"].get("code", "projet")
    path = os.path.join(out, f"{code}.ifc")
    b.f.write(path)
    b.meta["levels"] = b.levels
    b.meta["code"] = code
    b.meta["stair"] = getattr(b, "stair_info", None)
    b.meta["gate"] = b.gate
    with open(os.path.join(out, "scene_meta.json"), "w", encoding="utf-8") as fh:
        json.dump(b.meta, fh, ensure_ascii=False, indent=1, default=float)
    rows = quantities(b)
    with open(os.path.join(out, "quantites_amenagement.csv"), "w", encoding="utf-8-sig") as fh:
        fh.write("Poste;Unité;Quantité;Finition / référence\n")
        for r in rows:
            qty = f"{r[2]:.2f}".replace(".", ",")
            fh.write(f"{r[0]};{r[1]};{qty};{r[3]}\n")
    counts = {}
    for e in b.f.by_type("IfcProduct"):
        counts[e.is_a()] = counts.get(e.is_a(), 0) + 1
    print("IFC written:", path)
    print("Elements:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print("Plants:", len([v for v in b.meta["vegetation"] if not v["context"]]), "+ context", len([v for v in b.meta["vegetation"] if v["context"]]))


if __name__ == "__main__":
    main()
