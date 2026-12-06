#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BIM 3D builder for Hamza's agents.

    modele_bim.json  ->  Maquette_<code>.ifc   (BIM: ArchiCAD, SketchUp Pro, Revit, BIMcollab…)
                         Maquette_<code>.dae   (COLLADA: SketchUp, one named group per element)
                         Maquette_<code>.obj/.mtl (any 3D software)
                         Maquette_<code>.glb   (web / phone)
                         Visionneuse_3D_<code>.html (offline 3D viewer, opens on a phone)
                         Rendu_*.png           (perspective renders)
                         Rapport_BIM_<code>.md (elements, quantities, import guide)

Usage:
    python3 tools/bim3d/build.py livrables/<projet>/3D_BIM/modele_bim.json
            [--schema IFC2X3|IFC4] [--no-renders] [--size 1600x1000]

All coordinates are metres, Z absolute (±0.00 = finished ground-floor level).
The model format is described in tools/bim3d/SCHEMA.md.
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import sys
import time

import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.api.owner.settings as owner_settings
import ifcopenshell.geom
import ifcopenshell.guid

HERE = os.path.dirname(os.path.abspath(__file__))


# =============================================================== utilities
def hex_to_rgb(c):
    if isinstance(c, (list, tuple)):
        v = [float(x) for x in c[:3]]
        return [x / 255.0 for x in v] if max(v) > 1.0 else v
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]


def signed_area(poly):
    a = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return a / 2.0


def ccw(poly):
    poly = [tuple(map(float, p)) for p in poly]
    if len(poly) > 1 and poly[0] == poly[-1]:
        poly = poly[:-1]
    return poly if signed_area(poly) > 0 else poly[::-1]


def cw(poly):
    return ccw(poly)[::-1]


def arch_shape(w, h, shape="rect", seg=14):
    """Opening outline in the wall plane (u along the wall, v up), CCW."""
    if shape == "arch" and h > w / 2 + 0.05:
        hs = h - w / 2
        pts = [(0.0, 0.0), (w, 0.0), (w, hs)]
        for i in range(1, seg):
            a = math.pi * i / seg
            pts.append((w / 2 + (w / 2) * math.cos(a), hs + (w / 2) * math.sin(a)))
        pts.append((0.0, hs))
        return pts
    if shape == "segmental" and h > 0.3:
        rise = min(0.18 * w, 0.25)
        hs = h - rise
        pts = [(0.0, 0.0), (w, 0.0), (w, hs)]
        r = (w * w / 4 + rise * rise) / (2 * rise)
        cy = hs + rise - r
        a0 = math.atan2(hs - cy, w / 2)
        for i in range(1, seg):
            a = a0 + (math.pi - 2 * a0) * i / seg
            pts.append((w / 2 + r * math.cos(a), cy + r * math.sin(a)))
        pts.append((0.0, hs))
        return pts
    return [(0.0, 0.0), (w, 0.0), (w, h), (0.0, h)]


def top_at(u, w, h, shape):
    """Height of the opening outline at abscissa u (for grille bars)."""
    if shape == "arch" and h > w / 2 + 0.05:
        hs, r = h - w / 2, w / 2
        d = u - w / 2
        return hs + math.sqrt(max(r * r - d * d, 0.0))
    if shape == "segmental" and h > 0.3:
        rise = min(0.18 * w, 0.25)
        hs = h - rise
        r = (w * w / 4 + rise * rise) / (2 * rise)
        cy = hs + rise - r
        d = u - w / 2
        return cy + math.sqrt(max(r * r - d * d, 0.0))
    return h


def inset(pts, d_side, d_bottom, d_top):
    """Crude inset of an opening outline: shrink in u by d_side, raise bottom, lower top."""
    us = [p[0] for p in pts]
    vs = [p[1] for p in pts]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    w, h = u1 - u0, v1 - v0
    sx = (w - 2 * d_side) / w
    sy = (h - d_bottom - d_top) / h
    return [(u0 + d_side + (u - u0) * sx, v0 + d_bottom + (v - v0) * sy) for u, v in pts]


# =============================================================== IFC writer
class IfcModel:
    def __init__(self, model, schema):
        self.m = model
        self.schema = schema
        self.is2x3 = schema == "IFC2X3"
        self.f = ifcopenshell.file(schema=schema)
        self.run = ifcopenshell.api.run
        self.materials = {}
        self.styles = {}
        self.layersets = {}
        self.storeys = {}
        self.products = []          # (ifc entity, storey name, material name)
        self.stats = {}
        self._mat_defs = {}
        self._setup()

    # ---------------------------------------------------------- basics
    def P(self, *c):
        return self.f.createIfcCartesianPoint(tuple(float(x) for x in c))

    def D(self, *c):
        n = math.sqrt(sum(x * x for x in c))
        return self.f.createIfcDirection(tuple(float(x) / n for x in c))

    def ax3(self, loc=(0, 0, 0), z=None, x=None):
        return self.f.createIfcAxis2Placement3D(self.P(*loc), self.D(*z) if z else None, self.D(*x) if x else None)

    def lp(self, rel, loc=(0, 0, 0), z=None, x=None):
        return self.f.createIfcLocalPlacement(rel, self.ax3(loc, z, x))

    def polyline(self, pts2d):
        pts = [self.P(*p) for p in pts2d]
        return self.f.createIfcPolyline(pts + [pts[0]])

    def profile(self, outer, holes=()):
        outer = ccw(outer)
        if holes:
            inner = [self.polyline(cw(h)) for h in holes]
            return self.f.createIfcArbitraryProfileDefWithVoids("AREA", None, self.polyline(outer), inner)
        return self.f.createIfcArbitraryClosedProfileDef("AREA", None, self.polyline(outer))

    def rect_profile(self, xdim, ydim, cx=0.0, cy=0.0):
        pos = self.f.createIfcAxis2Placement2D(self.P(cx, cy), None)
        return self.f.createIfcRectangleProfileDef("AREA", None, pos, float(xdim), float(ydim))

    def extrude(self, prof, depth, loc=(0, 0, 0), z=None, x=None):
        return self.f.createIfcExtrudedAreaSolid(prof, self.ax3(loc, z, x), self.D(0, 0, 1), float(depth))

    def bar(self, p0, p1, w, h):
        """Square/rect bar between two points (vertical or horizontal) in the current local frame."""
        dx, dy, dz = (p1[i] - p0[i] for i in range(3))
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        if L < 1e-6:
            return None
        if abs(dx) < 1e-9 and abs(dy) < 1e-9:
            return self.extrude(self.rect_profile(w, h), abs(dz), p0 if dz > 0 else p1, (0, 0, 1), (1, 0, 0))
        hx, hy = dx / L, dy / L
        if abs(dz) > 1e-6:  # sloped bar: generic orientation
            zdir = (dx / L, dy / L, dz / L)
            xdir = (-hy, hx, 0.0) if (abs(hx) + abs(hy)) > 1e-6 else (1, 0, 0)
            return self.extrude(self.rect_profile(w, h), L, p0, zdir, xdir)
        return self.extrude(self.rect_profile(w, h), L, p0, (hx, hy, 0), (-hy, hx, 0))

    # ---------------------------------------------------------- setup
    def _setup(self):
        f, run = self.f, self.run
        pj = self.m["project"]
        person = run("owner.add_person", f, identification="HMM", family_name="Mohamed", given_name="Hamza")
        org = run("owner.add_organisation", f, identification="HAMZA", name=pj.get("author_org", "Ing. Hamza Mohamed"))
        user = run("owner.add_person_and_organisation", f, person=person, organisation=org)
        app = run("owner.add_application", f, application_developer=org, version="1.0",
                  application_full_name="hamza-agents bim3d", application_identifier="hamza-bim3d")
        owner_settings.get_user = lambda ff: user
        owner_settings.get_application = lambda ff: app

        self.project = run("root.create_entity", f, ifc_class="IfcProject", name=pj.get("name", pj["code"]))
        self.project.Description = pj.get("description", "Maquette numérique – avant-projet")
        run("unit.assign_unit", f, length={"is_metric": True, "raw": "METERS"},
            area={"is_metric": True, "raw": "METERS"}, volume={"is_metric": True, "raw": "METERS"})
        self.ctx = run("context.add_context", f, context_type="Model")
        self.body = run("context.add_context", f, context_type="Model", context_identifier="Body",
                        target_view="MODEL_VIEW", parent=self.ctx)
        self.axis_ctx = run("context.add_context", f, context_type="Model", context_identifier="Axis",
                            target_view="GRAPH_VIEW", parent=self.ctx)

        self.site = run("root.create_entity", f, ifc_class="IfcSite", name=pj.get("site", "Parcelle"))
        self.building = run("root.create_entity", f, ifc_class="IfcBuilding", name=pj.get("name", pj["code"]))
        for e in (self.site, self.building):
            e.CompositionType = "ELEMENT"
        if pj.get("address"):
            self.building.Description = pj["address"]
        self.site.ObjectPlacement = self.lp(None)
        self.building.ObjectPlacement = self.lp(self.site.ObjectPlacement)
        run("aggregate.assign_object", f, products=[self.site], relating_object=self.project)
        run("aggregate.assign_object", f, products=[self.building], relating_object=self.site)

        for s in sorted(self.m["storeys"], key=lambda s: s["elevation"]):
            st = run("root.create_entity", f, ifc_class="IfcBuildingStorey", name=s["name"])
            st.CompositionType = "ELEMENT"
            st.Elevation = float(s["elevation"])
            st.ObjectPlacement = self.lp(self.building.ObjectPlacement, (0, 0, s["elevation"]))
            if s.get("long_name"):
                st.LongName = s["long_name"]
            run("aggregate.assign_object", f, products=[st], relating_object=self.building)
            self.storeys[s["name"]] = (st, float(s["elevation"]))

    # ---------------------------------------------------------- materials & styles
    def mat_info(self, name):
        mats = self.m.get("materials", {})
        if name not in mats:
            print(f"  ! material '{name}' not defined, using grey")
            mats[name] = {"color": "#A0A0A0", "label": name}
        return mats[name]

    def style(self, name):
        if name in self.styles:
            return self.styles[name]
        info = self.mat_info(name)
        r, g, b = hex_to_rgb(info.get("color", "#A0A0A0"))
        col = self.f.createIfcColourRgb(None, r, g, b)
        rend = self.f.createIfcSurfaceStyleRendering(col, float(info.get("transparency", 0.0)),
                                                     None, None, None, None, None, None, "NOTDEFINED")
        ss = self.f.createIfcSurfaceStyle(info.get("label", name), "BOTH", [rend])
        self.styles[name] = ss
        return ss

    def styled(self, item, matname):
        ss = self.style(matname)
        if self.is2x3:
            self.f.createIfcStyledItem(item, [self.f.createIfcPresentationStyleAssignment([ss])], None)
        else:
            self.f.createIfcStyledItem(item, [ss], None)

    def material(self, name):
        if name in self.materials:
            return self.materials[name]
        info = self.mat_info(name)
        mat = self.run("material.add_material", self.f, name=info.get("label", name),
                       category=None if self.is2x3 else info.get("category"))
        # material colour for ArchiCAD / Revit surface mapping
        ss = self.style(name)
        sty = ss if not self.is2x3 else self.f.createIfcPresentationStyleAssignment([ss])
        si = self.f.createIfcStyledItem(None, [sty], None)
        rep = self.f.createIfcStyledRepresentation(self.ctx, "Style", "Material", [si])
        self.f.createIfcMaterialDefinitionRepresentation(None, None, [rep], mat)
        self.materials[name] = mat
        return mat

    def layerset(self, matname, t):
        key = (matname, round(t, 4))
        if key in self.layersets:
            return self.layersets[key]
        info = self.mat_info(matname)
        ls = self.run("material.add_material_set", self.f, name=f"{info.get('label', matname)} {int(round(t * 100))} cm",
                      set_type="IfcMaterialLayerSet")
        layer = self.run("material.add_layer", self.f, layer_set=ls, material=self.material(matname))
        layer.LayerThickness = float(t)
        self.layersets[key] = ls
        return ls

    # ---------------------------------------------------------- products
    def storey(self, name):
        if name not in self.storeys:
            raise KeyError(f"unknown storey '{name}' (defined: {list(self.storeys)})")
        return self.storeys[name]

    def new(self, ifc_class, name, storey, loc_abs, z=None, x=None, predefined=None, tag=None,
            container=True, rel_placement=None):
        e = self.run("root.create_entity", self.f, ifc_class=ifc_class, name=name, predefined_type=predefined)
        if tag is not None and hasattr(e, "Tag"):
            e.Tag = str(tag)
        if rel_placement is not None:
            e.ObjectPlacement = self.lp(rel_placement, loc_abs, z, x)
        else:
            st, elev = self.storey(storey)
            e.ObjectPlacement = self.lp(st.ObjectPlacement, (loc_abs[0], loc_abs[1], loc_abs[2] - elev), z, x)
            if container:
                self.run("spatial.assign_container", self.f, products=[e], relating_structure=st)
        self.stats[ifc_class] = self.stats.get(ifc_class, 0) + 1
        return e

    def body_rep(self, e, items_mats):
        items = []
        for it, mat in items_mats:
            if it is None:
                continue
            self.styled(it, mat)
            items.append(it)
        rep = self.f.createIfcShapeRepresentation(self.body, "Body", "SweptSolid", items)
        self.run("geometry.assign_representation", self.f, product=e, representation=rep)
        return rep

    def psets(self, e, name, props):
        ps = self.run("pset.add_pset", self.f, product=e, name=name)
        self.run("pset.edit_pset", self.f, pset=ps, properties={k: v for k, v in props.items() if v is not None})

    def qto(self, e, name, props):
        q = self.run("pset.add_qto", self.f, product=e, name=name)
        self.run("pset.edit_qto", self.f, qto=q, properties={k: float(v) for k, v in props.items()})

    def common(self, e, el, matname, extra=None):
        self.run("material.assign_material", self.f, products=[e], material=self.material(matname))
        props = {"Repere": el.get("id"), "Materiau": self.mat_info(matname).get("label", matname)}
        if el.get("note"):
            props["Note"] = el["note"]
        if extra:
            props.update(extra)
        self.psets(e, "Pset_HamzaBIM", props)
        self.products.append((e, el.get("storey"), matname))

    # ---------------------------------------------------------- walls + openings
    def wall(self, w):
        (sx, sy), (ex, ey) = w["start"], w["end"]
        L = math.hypot(ex - sx, ey - sy)
        ux, uy = (ex - sx) / L, (ey - sy) / L
        t = float(w["thickness"])
        z0, z1 = float(w["z0"]), float(w["z1"])
        cls = "IfcWallStandardCase" if self.is2x3 else "IfcWall"
        pre = None if self.is2x3 else w.get("predefined", "STANDARD")
        e = self.new(cls, w.get("name", w["id"]), w["storey"], (sx, sy, z0), (0, 0, 1), (ux, uy, 0),
                     predefined=pre, tag=w["id"])
        mat = w.get("material", "maconnerie_enduite")
        solid = self.extrude(self.rect_profile(L, t, L / 2, 0.0), z1 - z0)
        items = [(solid, mat)]
        # optional exterior finish band (e.g. coloured plinth) drawn as thin skin on the exterior face
        for band in w.get("bands", []):
            side = 1 if w.get("exterior_side", "right") == "left" else -1
            bt = band.get("thickness", 0.015)
            b0, b1 = band["z0"] - z0, band["z1"] - z0
            yc = side * (t / 2 + bt / 2)
            items.append((self.extrude(self.rect_profile(L + (2 * bt if band.get("wrap", True) else 0), bt, L / 2, yc),
                                       b1 - b0, (0, 0, b0)), band["material"]))
        rep = self.body_rep(e, items)
        axis = self.f.createIfcShapeRepresentation(
            self.axis_ctx, "Axis", "Curve2D",
            [self.f.createIfcPolyline([self.P(0.0, 0.0), self.P(L, 0.0)])])
        e.Representation.Representations = list(e.Representation.Representations) + [axis]
        usage = self.run("material.assign_material", self.f, products=[e], type="IfcMaterialLayerSetUsage",
                         material=self.layerset(mat, t))
        if isinstance(usage, list):
            usage = usage[0]
        if usage is not None and usage.is_a("IfcMaterialLayerSetUsage"):
            usage.OffsetFromReferenceLine = -t / 2
        self.psets(e, "Pset_WallCommon", {"Reference": w["id"], "IsExternal": bool(w.get("external", False)),
                                          "LoadBearing": bool(w.get("load_bearing", False))})
        self.psets(e, "Pset_HamzaBIM", {"Repere": w["id"],
                                        "Materiau": self.mat_info(mat).get("label", mat)})
        self.qto(e, "Qto_WallBaseQuantities", {"Length": L, "Width": t, "Height": z1 - z0,
                                               "GrossSideArea": L * (z1 - z0), "GrossVolume": L * t * (z1 - z0)})
        self.products.append((e, w["storey"], mat))
        return e, L, t, z0, (ux, uy)

    def opening(self, o, wall_e, wall_geom, wall_def):
        L, t, wz0, _ = wall_geom
        w, h = float(o["width"]), float(o["height"])
        off, z0 = float(o["offset"]), float(o["z0"])
        shape = o.get("shape", "rect")
        kind = o.get("kind", "window")
        ext_side = o.get("exterior_side", wall_def.get("exterior_side", "right"))
        op = self.run("root.create_entity", self.f, ifc_class="IfcOpeningElement", name=f"Ouverture {o['id']}")
        if not self.is2x3:
            op.PredefinedType = "OPENING"
        op.ObjectPlacement = self.lp(wall_e.ObjectPlacement, (off, 0.0, z0 - wz0))
        outline = arch_shape(w, h, shape)
        solid = self.f.createIfcExtrudedAreaSolid(self.profile(outline), self.ax3((0, t / 2 + 0.05, 0), (0, -1, 0), (1, 0, 0)),
                                                  self.D(0, 0, 1), t + 0.10)
        rep = self.f.createIfcShapeRepresentation(self.body, "Body", "SweptSolid", [solid])
        self.run("geometry.assign_representation", self.f, product=op, representation=rep)
        self.run("feature.add_feature", self.f, feature=op, element=wall_e)
        self.stats["IfcOpeningElement"] = self.stats.get("IfcOpeningElement", 0) + 1
        if kind == "void":
            return

        cls = "IfcDoor" if kind == "door" else "IfcWindow"
        fill = self.run("root.create_entity", self.f, ifc_class=cls, name=o.get("name", o["id"]))
        fill.Tag = o.get("type_ref", o["id"])
        fill.OverallWidth, fill.OverallHeight = w, h
        fill.ObjectPlacement = self.lp(op.ObjectPlacement)
        st, _ = self.storey(wall_def["storey"])
        self.run("spatial.assign_container", self.f, products=[fill], relating_structure=st)
        self.stats[cls] = self.stats.get(cls, 0) + 1

        frame_m = o.get("frame", "menuiserie_alu")
        glass_m = o.get("glass", "vitrage")
        panel_m = o.get("panel", "porte_bois")
        fw = 0.05
        depth = 0.07
        pos_y = o.get("position", 0.0)  # 0 = wall centre, + toward left side of wall direction
        place = lambda d: self.ax3((0, pos_y + d / 2, 0), (0, -1, 0), (1, 0, 0))
        inner = inset(outline, fw, 0.02 if kind == "door" else fw, fw)
        items = []
        frame = self.f.createIfcExtrudedAreaSolid(self.profile(outline, [inner]), place(depth), self.D(0, 0, 1), depth)
        items.append((frame, frame_m))
        if kind == "door":
            leaf_m = panel_m if not o.get("glazed") else glass_m
            leaf = self.f.createIfcExtrudedAreaSolid(self.profile(inner), place(0.045), self.D(0, 0, 1), 0.045)
            items.append((leaf, leaf_m))
            if o.get("double"):
                items.append((self.bar((w / 2, pos_y, 0.02), (w / 2, pos_y, h - fw), 0.03, 0.05), frame_m))
        else:
            glass = self.f.createIfcExtrudedAreaSolid(self.profile(inner), place(0.012), self.D(0, 0, 1), 0.012)
            items.append((glass, glass_m))
            if w > 0.85:  # central mullion of a 2-leaf sliding window
                items.append((self.bar((w / 2, pos_y, fw), (w / 2, pos_y, top_at(w / 2, w, h, shape) - fw), 0.04, 0.05), frame_m))
        # security grille / decorative grille on the exterior face
        if o.get("grille") and kind != "door":
            g_m = o.get("grille_material", "ferronnerie")
            side = 1 if ext_side == "left" else -1
            yg = side * (t / 2 + 0.035)
            n = max(2, int(round((w - 2 * fw) / 0.12)))
            for i in range(1, n):
                u = fw + (w - 2 * fw) * i / n
                items.append((self.bar((u, yg, 0.0), (u, yg, top_at(u, w, h, shape)), 0.016, 0.016), g_m))
            for frac in (0.33, 0.66):
                v = h * frac
                items.append((self.bar((0.0, yg, v), (w, yg, v), 0.02, 0.016), g_m))
        # sun hood / window head canopy (casquette) above the opening, exterior side
        if o.get("canopy"):
            side = 1 if ext_side == "left" else -1
            c = o["canopy"]
            d = float(c.get("depth", 0.35))
            th = float(c.get("thickness", 0.08))
            ext = float(c.get("overhang", 0.15))
            yc = side * (t / 2 + d / 2)
            items.append((self.extrude(self.rect_profile(w + 2 * ext, d, w / 2, yc), th, (0, 0, h + 0.10)),
                          c.get("material", "beton_peint")))
        # window surround (encadrement) in accent colour
        if o.get("surround"):
            side = 1 if ext_side == "left" else -1
            sw = float(o["surround"].get("width", 0.12))
            outer = [(u + (sw if u > w / 2 else -sw), v + (sw if v > 0.01 else (-sw if kind != "door" else 0.0)))
                     for u, v in outline]
            ys = side * (t / 2 + 0.01)
            sl = self.f.createIfcExtrudedAreaSolid(self.profile(outer, [outline]),
                                                   self.ax3((0, ys + 0.01, 0), (0, -1, 0), (1, 0, 0)),
                                                   self.D(0, 0, 1), 0.02)
            items.append((sl, o["surround"].get("material", "enduit_accent")))
        self.body_rep(fill, items)
        self.run("feature.add_filling", self.f, opening=op, element=fill)
        ext = bool(o.get("external", wall_def.get("external", False)))
        self.psets(fill, "Pset_DoorCommon" if kind == "door" else "Pset_WindowCommon",
                   {"Reference": o.get("type_ref", o["id"]), "IsExternal": ext})
        self.psets(fill, "Pset_HamzaBIM", {"Repere": o["id"], "Type": o.get("type_ref"),
                                           "Designation": o.get("designation"),
                                           "Materiau": self.mat_info(frame_m).get("label", frame_m)})
        self.run("material.assign_material", self.f, products=[fill], material=self.material(frame_m))
        self.products.append((fill, wall_def["storey"], frame_m))

    # ---------------------------------------------------------- other elements
    def slab(self, s):
        z1, th = float(s["z_top"]), float(s["thickness"])
        kind = s.get("kind", "FLOOR")
        e = self.new("IfcSlab", s.get("name", s["id"]), s["storey"], (0, 0, z1 - th), predefined=kind, tag=s["id"])
        mat = s.get("material", "beton_arme")
        solid = self.extrude(self.profile(s["outline"], s.get("holes", [])), th)
        self.body_rep(e, [(solid, mat)])
        area = abs(signed_area(ccw(s["outline"]))) - sum(abs(signed_area(ccw(h))) for h in s.get("holes", []))
        self.psets(e, "Pset_SlabCommon", {"Reference": s["id"], "IsExternal": kind == "ROOF",
                                          "LoadBearing": kind != "BASESLAB"})
        self.qto(e, "Qto_SlabBaseQuantities", {"Width": th, "GrossArea": area, "GrossVolume": area * th})
        self.common(e, s, mat)

    def column(self, c):
        z0, z1 = float(c["z0"]), float(c["z1"])
        e = self.new("IfcColumn", c.get("name", c["id"]), c["storey"], (c["x"], c["y"], z0), tag=c["id"],
                     predefined=None if self.is2x3 else "COLUMN")
        mat = c.get("material", "beton_arme")
        self.body_rep(e, [(self.extrude(self.rect_profile(c["b"], c["h"]), z1 - z0), mat)])
        self.psets(e, "Pset_ColumnCommon", {"Reference": c["id"], "LoadBearing": True})
        self.qto(e, "Qto_ColumnBaseQuantities", {"Length": z1 - z0, "GrossVolume": c["b"] * c["h"] * (z1 - z0)})
        self.common(e, c, mat)

    def beam(self, b):
        (sx, sy), (ex, ey) = b["start"], b["end"]
        L = math.hypot(ex - sx, ey - sy)
        ux, uy = (ex - sx) / L, (ey - sy) / L
        e = self.new("IfcBeam", b.get("name", b["id"]), b["storey"], (sx, sy, b["z_top"]), (0, 0, 1), (ux, uy, 0),
                     tag=b["id"], predefined=None if self.is2x3 else "BEAM")
        mat = b.get("material", "beton_arme")
        prof = self.rect_profile(b["b"], b["h"], 0.0, -b["h"] / 2)
        solid = self.f.createIfcExtrudedAreaSolid(prof, self.ax3((0, 0, 0), (1, 0, 0), (0, 1, 0)), self.D(0, 0, 1), L)
        self.body_rep(e, [(solid, mat)])
        self.psets(e, "Pset_BeamCommon", {"Reference": b["id"], "LoadBearing": True})
        self.qto(e, "Qto_BeamBaseQuantities", {"Length": L, "GrossVolume": L * b["b"] * b["h"]})
        self.common(e, b, mat)

    def footing(self, ft):
        kind = ft.get("kind", "PAD_FOOTING")
        e = self.new("IfcFooting", ft.get("name", ft["id"]), ft["storey"], (ft["x"], ft["y"], ft["z0"]),
                     (0, 0, 1), tuple(ft.get("xdir", (1, 0, 0))), predefined=kind, tag=ft["id"])
        mat = ft.get("material", "beton_arme")
        self.body_rep(e, [(self.extrude(self.rect_profile(ft["bx"], ft["by"]), ft["h"]), mat)])
        self.qto(e, "Qto_FootingBaseQuantities", {"Length": ft["bx"], "Width": ft["by"], "Height": ft["h"],
                                                  "GrossVolume": ft["bx"] * ft["by"] * ft["h"]})
        self.common(e, ft, mat)

    def stair(self, s):
        sx, sy = s["start"]
        dx, dy = s["direction"]
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        r, g, nr = float(s["riser"]), float(s["going"]), int(s["risers"])
        W, waist = float(s["width"]), float(s.get("waist", 0.15))
        e = self.new("IfcStair", s.get("name", s["id"]), s["storey"], (sx, sy, s["z0"]), (0, 0, 1), (dx, dy, 0),
                     tag=s["id"], predefined=None if self.is2x3 else "STRAIGHT_RUN_STAIR")
        if self.is2x3:
            e.ShapeType = "STRAIGHT_RUN_STAIR"
        pts = [(0.0, 0.0)]
        for i in range(1, nr + 1):
            pts.append(((i - 1) * g, i * r))
            if i < nr:
                pts.append((i * g, i * r))
        U = (nr - 1) * g
        k = r / g
        cosa = 1 / math.sqrt(1 + k * k)
        d = waist / cosa + r
        z_end = k * U + r - d
        u0 = (d - r) / k
        pts += [(U, z_end), (u0, 0.0)]
        # profile lies in the (run, up) plane; extrude across the width
        prof = self.profile(pts)
        solid = self.f.createIfcExtrudedAreaSolid(prof, self.ax3((0, W / 2, 0), (0, -1, 0), (1, 0, 0)),
                                                  self.D(0, 0, 1), W)
        mat = s.get("material", "beton_arme")
        self.body_rep(e, [(solid, mat)])
        self.psets(e, "Pset_StairCommon", {"Reference": s["id"], "NumberOfRiser": nr, "NumberOfTreads": nr - 1,
                                           "RiserHeight": r, "TreadLength": g})
        self.common(e, s, mat)

    def railing(self, rl):
        z0, H = float(rl["z0"]), float(rl.get("height", 1.0))
        e = self.new("IfcRailing", rl.get("name", rl["id"]), rl["storey"], (0, 0, z0), tag=rl["id"],
                     predefined=None if self.is2x3 else rl.get("predefined", "GUARDRAIL"))
        mat = rl.get("material", "ferronnerie")
        items = []
        path = rl["path"]
        kind = rl.get("kind", "bars")
        sp = float(rl.get("spacing", 0.11))
        for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-6:
                continue
            if kind == "solid":
                tk = float(rl.get("thickness", 0.15))
                items.append(self.extrude(self.rect_profile(tk, H, 0, H / 2), L, (x0, y0, 0),
                                          ((x1 - x0) / L, (y1 - y0) / L, 0), (-(y1 - y0) / L, (x1 - x0) / L, 0)))
            else:
                items.append(self.bar((x0, y0, H - 0.04), (x1, y1, H - 0.04), 0.05, 0.04))
                items.append(self.bar((x0, y0, 0.10), (x1, y1, 0.10), 0.03, 0.03))
                m = max(1, int(L / sp))
                for i in range(m + 1):
                    px, py = x0 + (x1 - x0) * i / m, y0 + (y1 - y0) * i / m
                    items.append(self.bar((px, py, 0.0), (px, py, H - 0.06), 0.018, 0.018))
        self.body_rep(e, [(it, mat) for it in items])
        self.common(e, rl, mat)

    def space(self, s):
        st, elev = self.storey(s["storey"])
        e = self.run("root.create_entity", self.f, ifc_class="IfcSpace", name=s.get("number", s["id"]))
        e.LongName = s["name"]
        if self.is2x3:
            e.CompositionType = "ELEMENT"
            e.InteriorOrExteriorSpace = "EXTERNAL" if s.get("external") else "INTERNAL"
        else:
            e.PredefinedType = "EXTERNAL" if s.get("external") else "INTERNAL"
        e.ObjectPlacement = self.lp(st.ObjectPlacement, (0, 0, float(s["z0"]) - elev))
        solid = self.extrude(self.profile(s["outline"]), float(s["height"]))
        rep = self.f.createIfcShapeRepresentation(self.body, "Body", "SweptSolid", [solid])
        self.run("geometry.assign_representation", self.f, product=e, representation=rep)
        self.run("aggregate.assign_object", self.f, products=[e], relating_object=st)
        area = abs(signed_area(ccw(s["outline"])))
        self.qto(e, "Qto_SpaceBaseQuantities", {"NetFloorArea": area, "GrossFloorArea": area,
                                                "Height": float(s["height"]),
                                                "NetVolume": area * float(s["height"])})
        self.psets(e, "Pset_SpaceCommon", {"Reference": s["id"]})
        if s.get("finish"):
            self.psets(e, "Pset_HamzaBIM", {"Revetement_sol": s["finish"], "Logement": s.get("unit")})
        self.stats["IfcSpace"] = self.stats.get("IfcSpace", 0) + 1
        return e, area

    def element(self, el):
        cls = el.get("ifc_class", "IfcBuildingElementProxy")
        if self.is2x3 and cls in ("IfcGeographicElement", "IfcShadingDevice", "IfcFurniture"):
            cls = {"IfcFurniture": "IfcFurnishingElement"}.get(cls, "IfcBuildingElementProxy")
        pre = el.get("predefined") if not self.is2x3 else None
        container = el.get("storey") is not None
        if container:
            e = self.new(cls, el.get("name", el["id"]), el["storey"], (0, 0, self.storey(el["storey"])[1]),
                         predefined=pre, tag=el["id"])
            z_ref = self.storey(el["storey"])[1]
        else:  # site-level element (terrain, boundary wall…)
            e = self.run("root.create_entity", self.f, ifc_class=cls, name=el.get("name", el["id"]), predefined_type=pre)
            e.ObjectPlacement = self.lp(self.site.ObjectPlacement)
            self.run("spatial.assign_container", self.f, products=[e], relating_structure=self.site)
            self.stats[cls] = self.stats.get(cls, 0) + 1
            z_ref = 0.0
        mat0 = el.get("material", "beton_peint")
        items = []
        for p in el["parts"]:
            m = p.get("material", mat0)
            if "box" in p:
                x0, y0, z0, x1, y1, z1 = p["box"]
                items.append((self.extrude(self.rect_profile(abs(x1 - x0), abs(y1 - y0), (x0 + x1) / 2, (y0 + y1) / 2),
                                           abs(z1 - z0), (0, 0, min(z0, z1) - z_ref)), m))
            elif "prism" in p:
                q = p["prism"]
                items.append((self.extrude(self.profile(q["outline"], q.get("holes", [])), q["z1"] - q["z0"],
                                           (0, 0, q["z0"] - z_ref)), m))
            elif "cylinder" in p:
                q = p["cylinder"]
                prof = self.f.createIfcCircleProfileDef("AREA", None,
                                                        self.f.createIfcAxis2Placement2D(self.P(*q["center"]), None),
                                                        float(q["radius"]))
                items.append((self.extrude(prof, q["z1"] - q["z0"], (0, 0, q["z0"] - z_ref)), m))
            elif "bar" in p:
                q = p["bar"]
                a = list(q["from"]); b = list(q["to"])
                a[2] -= z_ref; b[2] -= z_ref
                items.append((self.bar(a, b, q.get("w", 0.05), q.get("h", 0.05)), m))
        self.body_rep(e, items)
        self.run("material.assign_material", self.f, products=[e], material=self.material(mat0))
        self.psets(e, "Pset_HamzaBIM", {"Repere": el["id"], "Categorie": el.get("category"),
                                        "Materiau": self.mat_info(mat0).get("label", mat0), "Note": el.get("note")})
        self.products.append((e, el.get("storey"), mat0))

    # ---------------------------------------------------------- build all
    def build(self):
        m = self.m
        walls = {}
        for w in m.get("walls", []):
            e, L, t, z0, u = self.wall(w)
            walls[w["id"]] = (e, (L, t, z0, u), w)
        for o in m.get("openings", []):
            if o["wall"] not in walls:
                print(f"  ! opening {o['id']}: wall {o['wall']} not found — skipped")
                continue
            e, geom, wdef = walls[o["wall"]]
            self.opening(o, e, geom, wdef)
        for s in m.get("slabs", []):
            self.slab(s)
        for c in m.get("columns", []):
            self.column(c)
        for b in m.get("beams", []):
            self.beam(b)
        for ft in m.get("footings", []):
            self.footing(ft)
        for s in m.get("stairs", []):
            self.stair(s)
        for r in m.get("railings", []):
            self.railing(r)
        self.space_areas = []
        for s in m.get("spaces", []):
            _, a = self.space(s)
            self.space_areas.append((s["storey"], s["name"], a))
        for el in m.get("elements", []):
            self.element(el)
        if self.is2x3:  # OwnerHistory is mandatory in IFC2X3; some API relationships leave it empty
            oh = next((r.OwnerHistory for r in self.f.by_type("IfcRoot") if r.OwnerHistory), None)
            if oh is None:
                oh = self.run("owner.create_owner_history", self.f)
            for r in self.f.by_type("IfcRoot"):
                if r.OwnerHistory is None:
                    r.OwnerHistory = oh
        return self.f


# =============================================================== tessellation
def tessellate(ifc_path, f):
    s = ifcopenshell.geom.settings()
    s.set("use-world-coords", True)
    s.set("weld-vertices", False)
    s.set("apply-default-materials", True)
    it = ifcopenshell.geom.iterator(s, f, max(1, os.cpu_count() or 1),
                                    exclude=f.by_type("IfcSpace") + f.by_type("IfcOpeningElement"))
    parts = []   # dict(guid, name, cls, storey, verts, faces, mats=[(name,rgb,alpha)], mat_ids)
    if it.initialize():
        while True:
            sh = it.get()
            el = f.by_guid(sh.guid)
            g = sh.geometry
            v = np.array(g.verts, dtype=float).reshape(-1, 3)
            fc = np.array(g.faces, dtype=np.int64).reshape(-1, 3)
            mats = []
            for mt in g.materials:
                try:
                    d = mt.diffuse
                    rgb = [d.r(), d.g(), d.b()] if callable(getattr(d, "r", None)) else list(d)[:3]
                except Exception:
                    rgb = [0.7, 0.7, 0.7]
                tr = getattr(mt, "transparency", 0.0) or 0.0
                if isinstance(tr, float) and math.isnan(tr):
                    tr = 0.0
                mats.append((mt.name, rgb, 1.0 - float(tr)))
            mids = np.array(g.material_ids, dtype=np.int64) if len(g.material_ids) else np.zeros(len(fc), np.int64)
            storey = None
            try:
                import ifcopenshell.util.element as ue
                c = ue.get_container(el)
                storey = ("Site" if c.is_a("IfcSite") else c.Name) if c else None
            except Exception:
                pass
            parts.append(dict(guid=sh.guid, name=el.Name or el.is_a(), cls=el.is_a(), tag=getattr(el, "Tag", None),
                              storey=storey or "Site", verts=v, faces=fc, mats=mats, mat_ids=mids))
            if not it.next():
                break
    return parts


def safe(s):
    out = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in str(s))
    return out.strip("_") or "x"


# =============================================================== exporters
def material_table(parts):
    table = {}
    for p in parts:
        for name, rgb, a in p["mats"]:
            key = safe(name)
            table.setdefault(key, (rgb, a))
    return table


def export_obj(parts, base):
    mats = material_table(parts)
    mtl = os.path.basename(base) + ".mtl"
    with open(base + ".mtl", "w", encoding="utf-8") as fm:
        for k, (rgb, a) in mats.items():
            fm.write(f"newmtl {k}\nKa 0 0 0\nKd {rgb[0]:.4f} {rgb[1]:.4f} {rgb[2]:.4f}\nKs 0.05 0.05 0.05\nd {a:.3f}\nillum 2\n\n")
    off = 1
    with open(base + ".obj", "w", encoding="utf-8") as fo:
        fo.write(f"# Maquette 3D – hamza-agents bim3d\n# Unites : metres, axe Z vers le haut\nmtllib {mtl}\n")
        for i, p in enumerate(parts):
            fo.write(f"o {safe(p['storey'])}__{safe(p['cls'][3:])}_{safe(p['tag'] or p['name'])}_{i}\n")
            for x, y, z in p["verts"]:
                fo.write(f"v {x:.4f} {y:.4f} {z:.4f}\n")
            cur = None
            for fi, (a, b, c) in enumerate(p["faces"]):
                mid = p["mat_ids"][fi] if fi < len(p["mat_ids"]) else 0
                mn = safe(p["mats"][mid][0]) if p["mats"] else "defaut"
                if mn != cur:
                    fo.write(f"usemtl {mn}\n")
                    cur = mn
                fo.write(f"f {a + off} {b + off} {c + off}\n")
            off += len(p["verts"])


def export_dae(parts, path, title):
    import collada
    from collada import source, geometry, material, scene, asset
    mesh = collada.Collada()
    mesh.assetInfo.unitname = "meter"
    mesh.assetInfo.unitmeter = 1.0
    mesh.assetInfo.upaxis = asset.UP_AXIS.Z_UP
    mesh.assetInfo.title = title
    mats = {}
    for k, (rgb, a) in material_table(parts).items():
        eff = material.Effect(f"{k}-effect", [], "lambert", diffuse=(rgb[0], rgb[1], rgb[2], 1.0),
                              transparency=a if a < 0.999 else None,
                              transparent=(1.0, 1.0, 1.0, 1.0) if a < 0.999 else None,
                              opaque_mode="A_ONE")
        mat = material.Material(f"{k}-material", k, eff)
        mesh.effects.append(eff)
        mesh.materials.append(mat)
        mats[k] = mat
    storey_nodes = {}
    for i, p in enumerate(parts):
        gid = f"g{i}_{safe(p['tag'] or p['name'])}"
        v = p["verts"]
        vsrc = source.FloatSource(gid + "-verts", v.astype(np.float32).ravel(), ("X", "Y", "Z"))
        # flat normals
        fc = p["faces"]
        tri = v[fc]
        nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ln = np.linalg.norm(nrm, axis=1, keepdims=True)
        ln[ln == 0] = 1
        nrm = (nrm / ln).astype(np.float32)
        nsrc = source.FloatSource(gid + "-normals", nrm.ravel(), ("X", "Y", "Z"))
        geom = geometry.Geometry(mesh, gid, safe(p["name"]), [vsrc, nsrc])
        il = source.InputList()
        il.addInput(0, "VERTEX", "#" + gid + "-verts")
        il.addInput(1, "NORMAL", "#" + gid + "-normals")
        matnodes = []
        mids = p["mat_ids"] if len(p["mat_ids"]) == len(fc) else np.zeros(len(fc), np.int64)
        for mid in sorted(set(mids.tolist())):
            sel = np.where(mids == mid)[0]
            k = safe(p["mats"][mid][0]) if p["mats"] else "defaut"
            if k not in mats:
                continue
            idx = np.empty((len(sel), 3, 2), dtype=np.int32)
            idx[:, :, 0] = fc[sel]
            idx[:, :, 1] = sel[:, None]
            ts = geom.createTriangleSet(idx.ravel(), il, k + "-sym")
            geom.primitives.append(ts)
            matnodes.append(scene.MaterialNode(k + "-sym", mats[k], inputs=[]))
        mesh.geometries.append(geom)
        gnode = scene.GeometryNode(geom, matnodes)
        label = f"{p['cls'][3:]} {p['tag'] or ''} {p['name']}".strip()
        node = scene.Node(f"n{i}", children=[gnode])
        node.name = label  # SketchUp shows node names as group names
        storey_nodes.setdefault(p["storey"], []).append(node)
    roots = []
    for sname, nodes in storey_nodes.items():
        sn = scene.Node(f"niveau_{safe(sname)}", children=nodes)
        sn.name = f"Niveau {sname}"
        roots.append(sn)
    top = scene.Node("maquette", children=roots)
    top.name = title
    sc = scene.Scene("scene", [top])
    mesh.scenes.append(sc)
    mesh.scene = sc
    mesh.write(path)


def export_glb(parts, path):
    import trimesh
    from trimesh.visual.material import PBRMaterial
    sc = trimesh.Scene()
    for i, p in enumerate(parts):
        mids = p["mat_ids"] if len(p["mat_ids"]) == len(p["faces"]) else np.zeros(len(p["faces"]), np.int64)
        for mid in sorted(set(mids.tolist())):
            sel = np.where(mids == mid)[0]
            name, rgb, a = p["mats"][mid] if p["mats"] else ("defaut", [0.7, 0.7, 0.7], 1.0)
            mat = PBRMaterial(name=safe(name), baseColorFactor=[int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255), int(a * 255)],
                              metallicFactor=0.0, roughnessFactor=0.85, doubleSided=True,
                              alphaMode="BLEND" if a < 0.999 else "OPAQUE")
            tm = trimesh.Trimesh(vertices=p["verts"], faces=p["faces"][sel], process=False)
            tm.visual = trimesh.visual.TextureVisuals(material=mat)
            sc.add_geometry(tm, node_name=f"{safe(p['storey'])}__{safe(p['tag'] or p['name'])}_{i}_{mid}")
    # glTF is Y-up: rotate Z-up model
    rot = trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0])
    sc.apply_transform(rot)
    data = sc.export(file_type="glb")
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)


# =============================================================== renderer (numpy z-buffer)
def render(parts, path, view, size=(1600, 1000), ground=None, title=None):
    W, H = size
    S = 2  # supersampling
    w, h = W * S, H * S
    core = [p for p in parts if p["storey"] != "Site"] or parts
    allv = np.vstack([p["verts"] for p in core])
    lo, hi = allv.min(0), allv.max(0)
    ctr = (lo + hi) / 2
    rad = np.linalg.norm(hi - lo) / 2
    az, el, dist_k, fov = view["az"], view["el"], view.get("dist", 2.3), view.get("fov", 38)
    a, e = math.radians(az), math.radians(el)
    eye = ctr + rad * dist_k * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    fwd = ctr - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    fpx = (h / 2) / math.tan(math.radians(fov) / 2)

    img = np.zeros((h, w, 3), dtype=np.float32)
    # sky gradient
    t = np.linspace(0, 1, h)[:, None]
    sky_top, sky_bot = np.array([0.55, 0.74, 0.93]), np.array([0.95, 0.93, 0.88])
    img[:] = (sky_top * (1 - t) + sky_bot * t)[:, None, :]
    zbuf = np.full((h, w), np.inf, dtype=np.float32)
    sun = np.array([-0.45, -0.6, 0.66])
    sun /= np.linalg.norm(sun)

    tris, cols = [], []
    if ground is not None:
        gz, gpad, gcol = ground
        g0, g1 = lo[:2] - gpad, hi[:2] + gpad
        n_t = 40  # tiled so that tiles behind the camera can be dropped without losing the horizon
        xs_ = np.linspace(g0[0], g1[0], n_t + 1)
        ys_ = np.linspace(g0[1], g1[1], n_t + 1)
        for i in range(n_t):
            for j in range(n_t):
                q = np.array([[xs_[i], ys_[j], gz], [xs_[i + 1], ys_[j], gz], [xs_[i + 1], ys_[j + 1], gz], [xs_[i], ys_[j + 1], gz]])
                tris += [q[[0, 1, 2]], q[[0, 2, 3]]]
                cols += [np.array(gcol + [1.0])] * 2
    for p in parts:
        v, fc = p["verts"], p["faces"]
        mids = p["mat_ids"] if len(p["mat_ids"]) == len(fc) else np.zeros(len(fc), np.int64)
        mc = np.array([list(m[1]) + [m[2]] for m in p["mats"]] or [[0.7, 0.7, 0.7, 1.0]])
        tris.extend(list(v[fc]))
        cols.extend(list(mc[np.clip(mids, 0, len(mc) - 1)]))
    T = np.array(tris)
    C = np.array(cols)
    # shading
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(nrm, axis=1)
    ok = ln > 1e-12
    T, C, nrm, ln = T[ok], C[ok], nrm[ok], ln[ok]
    nrm /= ln[:, None]
    tocam = eye - T.mean(1)
    flip = np.einsum("ij,ij->i", nrm, tocam) < 0
    nrm[flip] *= -1
    lam = np.clip(nrm @ sun, 0, 1)
    shade = 0.66 + 0.40 * lam + 0.04 * nrm[:, 2]
    rgb = np.clip(C[:, :3] * shade[:, None], 0, 1)
    alpha = C[:, 3]
    # project
    rel = T - eye
    cx = rel @ right
    cy = rel @ up
    cz = rel @ fwd
    keep = (cz > 0.05).all(1)
    T2x = w / 2 + fpx * cx[keep] / cz[keep]
    T2y = h / 2 - fpx * cy[keep] / cz[keep]
    Z = cz[keep]
    rgb, alpha = rgb[keep], alpha[keep]
    order = np.argsort(alpha < 0.99, kind="stable")  # opaque first, then glass
    for i in order:
        xs, ys, zs = T2x[i], T2y[i], Z[i]
        x0, x1 = int(max(math.floor(xs.min()), 0)), int(min(math.ceil(xs.max()), w - 1))
        y0, y1 = int(max(math.floor(ys.min()), 0)), int(min(math.ceil(ys.max()), h - 1))
        if x1 < x0 or y1 < y0:
            continue
        px, py = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax_, bx_, cx_), (ay_, by_, cy_) = xs, ys
        den = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)
        if abs(den) < 1e-9:
            continue
        l1 = ((by_ - cy_) * (px - cx_) + (cx_ - bx_) * (py - cy_)) / den
        l2 = ((cy_ - ay_) * (px - cx_) + (ax_ - cx_) * (py - cy_)) / den
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-4) & (l2 >= -1e-4) & (l3 >= -1e-4)
        if not inside.any():
            continue
        zi = 1.0 / (l1 / zs[0] + l2 / zs[1] + l3 / zs[2])
        zb = zbuf[y0:y1 + 1, x0:x1 + 1]
        m = inside & (zi < zb - 1e-4)
        if not m.any():
            continue
        if alpha[i] >= 0.99:
            zb[m] = zi[m]
            img[y0:y1 + 1, x0:x1 + 1][m] = rgb[i]
        else:
            sub = img[y0:y1 + 1, x0:x1 + 1]
            sub[m] = sub[m] * (1 - alpha[i]) + rgb[i] * alpha[i]
    # subtle edge darkening from depth discontinuities
    dz = np.zeros_like(zbuf)
    zf = np.where(np.isinf(zbuf), 1e4, zbuf)
    dz[1:, :] = np.maximum(dz[1:, :], np.abs(zf[1:, :] - zf[:-1, :]))
    dz[:, 1:] = np.maximum(dz[:, 1:], np.abs(zf[:, 1:] - zf[:, :-1]))
    near = zf < 2.5 * np.linalg.norm(ctr - eye)  # no outlines on the far ground / sky
    edge = ((dz > 0.08 * np.maximum(zf, 1) / 10) & near).astype(np.float32)
    img *= (1 - 0.55 * edge)[:, :, None]
    img = img.reshape(H, S, W, S, 3).mean((1, 3))
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if title:
        d = ImageDraw.Draw(im)
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 26)
        except Exception:
            font = ImageFont.load_default()
        d.rectangle([0, H - 46, W, H], fill=(255, 255, 255))
        d.text((18, H - 38), title, fill=(30, 30, 30), font=font)
    im.save(path)


# =============================================================== viewer + report
VIEWER = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Maquette 3D – @@NAME@@</title>
<style>
/* VOICE calm site-board · IDEA a builder's site panel (panneau de chantier) · PICTURE the turning 3D model
   COLOUR Djibouti white walls, sand, turquoise doors · TYPE system sans · LAYOUT model first, then renders */
:root{color-scheme:light dark;--bg:light-dark(#f4efe4,#16181b);--ink:light-dark(#1d1f22,#ece7dc);
 --soft:light-dark(#5f5a50,#a9a397);--band:#1e7b8e;--card:light-dark(#fffdf8,#202328)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow-x:clip}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style></head><body>
<style>
header{background:var(--band);color:#fff;padding:14px max(4vw,16px)}
header h1{margin:0;font-size:clamp(20px,4.6vw,30px);line-height:1.1;text-wrap:balance}
header p{margin:4px 0 0;font-size:14px;opacity:.92}
.stage{position:relative;height:min(68vh,640px);background:linear-gradient(#8fbbe6,#f1ece2)}
#mv{position:absolute;inset:0;touch-action:none}#mv canvas{display:block;width:100%;height:100%}
#msg{position:absolute;inset:auto 0 12px 0;text-align:center;font-size:14px;color:#1d1f22}
.tips{padding:10px max(4vw,16px);font-size:14px;color:var(--soft)}
h2{font-size:20px;margin:18px max(4vw,16px) 8px}
.gal{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;padding:0 max(4vw,16px) 8px}
.gal figure{flex:0 0 min(88vw,720px);margin:0;scroll-snap-align:start;background:var(--card);border-radius:8px;overflow:hidden}
.gal img{display:block;width:100%;height:auto}
.gal figcaption{padding:8px 10px;font-size:14px}
.nav{display:flex;gap:8px;padding:4px max(4vw,16px)}
.nav button{min-height:44px;min-width:44px;padding:0 16px;border:1px solid var(--soft);border-radius:8px;background:var(--card);color:var(--ink);font-size:16px}
footer{padding:16px max(4vw,16px) 28px;font-size:14px;color:var(--soft)}
footer code{overflow-wrap:anywhere}
</style>
<header><h1>@@NAME@@</h1><p>@@SITE@@ · avant-projet — maquette indicative à vérifier par un bureau d'études</p></header>
<div class="stage">
 <div id="mv" role="img" aria-label="Maquette 3D @@NAME@@"></div>
 <div id="msg">Chargement de la maquette 3D…</div>
</div>
<p class="tips"><b>Tourner :</b> un doigt · <b>Zoomer :</b> pincer · <b>Déplacer :</b> deux doigts.</p>
<h2>Rendus</h2>
<div class="gal" id="gal">@@RENDERS@@</div>
<div class="nav"><button id="prev" aria-label="Rendu précédent">‹</button><button id="next" aria-label="Rendu suivant">›</button></div>
<footer>Fichiers BIM dans le dossier du projet : <code>@@IFC@@</code> (ArchiCAD / SketchUp Pro), <code>@@DAE@@</code> (SketchUp), <code>@@OBJ@@</code>.<br>Réalisé par : Ing. Hamza Mohamed · @@DATE@@</footer>
<script id="glb" type="application/octet-stream">@@GLB@@</script>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
{
 const msg = document.getElementById('msg');
 const gal = document.getElementById('gal');
 const step = d => { const f = gal.querySelector('figure'); if (f) gal.scrollBy({left: d * (f.offsetWidth + 12), behavior: 'smooth'}); };
 document.getElementById('prev').onclick = () => step(-1);
 document.getElementById('next').onclick = () => step(1);
 const fail = () => { msg.textContent = "La 3D ne s'affiche pas ici : voir les rendus ci-dessous."; };
 try {
  const THREE = await import('three');
  const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js');
  const { OrbitControls } = await import('three/addons/controls/OrbitControls.js');
  const box = document.getElementById('mv');
  const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  box.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb9a98a, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.set(-30, 50, 40);
  scene.add(sun);
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 2000);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.8;
  controls.maxPolarAngle = Math.PI * 0.49;
  renderer.domElement.addEventListener('pointerdown', () => { controls.autoRotate = false; });
  const b64 = document.getElementById('glb').textContent.trim();
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  new GLTFLoader().parse(bin.buffer, '', gltf => {
   const root = gltf.scene;
   scene.add(root);
   const bb = new THREE.Box3();
   root.traverse(o => { if (o.isMesh && !/^Site__/.test(o.name)) bb.expandByObject(o); });
   if (bb.isEmpty()) bb.setFromObject(root);
   const c = bb.getCenter(new THREE.Vector3());
   const r = bb.getSize(new THREE.Vector3()).length() / 2;
   controls.target.copy(c);
   camera.position.set(c.x - r * 1.5, c.y + r * 0.9, c.z + r * 1.6);
   controls.minDistance = r * 0.3;
   controls.maxDistance = r * 6;
   msg.textContent = '';
  }, fail);
  const size = () => {
   const w = box.clientWidth, h = box.clientHeight;
   renderer.setSize(w, h, false);
   camera.aspect = w / Math.max(h, 1);
   camera.updateProjectionMatrix();
  };
  const ro = new ResizeObserver(size);
  ro.observe(box);
  size();
  renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
 } catch (e) {
  fail();
 }
}
</script>
</body></html>
"""


def write_viewer(path, title, site, glb_path, renders, files, date):
    from PIL import Image
    import io
    with open(glb_path, "rb") as fh:
        glb64 = base64.b64encode(fh.read()).decode()
    figs = []
    for r in renders:
        im = Image.open(r).convert("RGB")
        im.thumbnail((1280, 1280))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=82)
        cap = os.path.splitext(os.path.basename(r))[0].split("_", 2)[-1].replace("_", " ")
        figs.append(f'<figure><img alt="{cap}" src="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}">'
                    f'<figcaption>{cap.capitalize()}</figcaption></figure>')
    esc = lambda t: str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html = (VIEWER.replace("@@NAME@@", esc(title)).replace("@@SITE@@", esc(site)).replace("@@DATE@@", esc(date))
            .replace("@@IFC@@", files[0]).replace("@@DAE@@", files[1]).replace("@@OBJ@@", files[2])
            .replace("@@RENDERS@@", "".join(figs) or "<p>Aucun rendu.</p>").replace("@@GLB@@", glb64))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)


def write_report(path, model, ifcm, files, parts, warnings):
    pj = model["project"]
    st = model.get("style", {})
    lines = [f"# Maquette BIM 3D – {pj.get('name', pj['code'])}", "",
             f"*Lieu : {pj.get('site', '—')} · Date : {pj.get('date', dt.date.today().strftime('%d/%m/%Y'))} · "
             f"Réalisé par : Ing. Hamza Mohamed · Schéma IFC : {ifcm.schema}*", "",
             "> Avant-projet : maquette indicative, à vérifier par un bureau d'études avant exécution.", "",
             "## Fichiers", ""]
    for label, fn in files:
        size = os.path.getsize(fn) / 1024 if os.path.exists(fn) else 0
        size_txt = f"{size:,.0f}".replace(",", " ")
        lines.append(f"- **{label}** — `{os.path.basename(fn)}` ({size_txt} Ko)")
    lines += ["", "## Parti architectural", ""]
    for k, v in st.get("choices", {}).items():
        lines.append(f"- **{k}** : {v}")
    lines += ["", "## Éléments BIM (IFC)", "", "| Classe IFC | Nombre |", "|---|---|"]
    for k in sorted(ifcm.stats):
        lines.append(f"| {k} | {ifcm.stats[k]} |")
    lines += ["", "## Surfaces des locaux (IfcSpace)", "",
              "*Zones reprises de donnees_projet.json (contours à l'axe des murs) – surfaces indicatives.*", "", "| Niveau | Local | Surface (m²) |", "|---|---|---|"]
    tot = {}
    for s, n, a in ifcm.space_areas:
        lines.append(f"| {s} | {n} | {a:.2f} |".replace(".", ","))
        tot[s] = tot.get(s, 0) + a
    for s, a in tot.items():
        lines.append(f"| **{s}** | **Total** | **{a:.2f}** |".replace(".", ","))
    lines += ["", "## Matériaux et couleurs", "", "| Matériau | Couleur |", "|---|---|"]
    for k, v in model.get("materials", {}).items():
        lines.append(f"| {v.get('label', k)} | {v.get('color')} |")
    lines += ["", "## Importer la maquette", "",
              "**ArchiCAD** : *Fichier › Ouvrir* (ou *Fichier › Interopérabilité › Fusionner*) → choisir le fichier `.ifc`. "
              "Murs, dalles, poteaux, poutres, portes, fenêtres et zones (IfcSpace) arrivent comme éléments ArchiCAD natifs, rangés par niveau.", "",
              "**SketchUp Pro / Studio** : *Fichier › Importer* → `.ifc` (éléments BIM avec classification IFC) "
              "ou `.dae` (géométrie avec un groupe nommé par élément, rangé par niveau). Puis *Fichier › Enregistrer sous* → `.skp`.", "",
              "**SketchUp Go / web** : *Importer* le fichier `.dae` (ou `.obj`).", "",
              "**Téléphone** : ouvrir `Visionneuse_3D_*.html` dans le navigateur (connexion internet nécessaire la première fois).", ""]
    if warnings:
        lines += ["## Points à vérifier", ""] + [f"- {w}" for w in warnings] + [""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


# =============================================================== main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model")
    ap.add_argument("--schema", default="IFC2X3", choices=["IFC2X3", "IFC4"])
    ap.add_argument("--no-renders", action="store_true")
    ap.add_argument("--size", default="1600x1000")
    a = ap.parse_args()

    t0 = time.time()
    with open(a.model, encoding="utf-8") as fh:
        model = json.load(fh)
    out = os.path.dirname(os.path.abspath(a.model))
    code = model["project"]["code"]
    base = os.path.join(out, f"Maquette_{code}")
    warnings = list(model.get("warnings", []))

    print(f"[1/6] IFC {a.schema} …")
    ifcm = IfcModel(model, a.schema)
    f = ifcm.build()
    ifc_path = base + ".ifc"
    f.write(ifc_path)

    print("[2/6] validation …")
    import ifcopenshell.validate
    log = ifcopenshell.validate.json_logger()
    g = ifcopenshell.open(ifc_path)
    ifcopenshell.validate.validate(g, log)
    errors = [s for s in log.statements if s.get("level", "").lower() == "error"]
    print(f"      schema errors: {len(errors)}")
    for s in errors[:10]:
        print("      -", str(s.get("message"))[:200])

    print("[3/6] tessellation …")
    parts = tessellate(ifc_path, g)
    built = {p["guid"] for p in parts}
    missing = [e for e, _, _ in ifcm.products if e.GlobalId not in built]
    for e in missing:
        warnings.append(f"Géométrie non générée pour {e.is_a()} « {e.Name} » – à vérifier")
    print(f"      {len(parts)} shapes, {sum(len(p['faces']) for p in parts)} triangles, missing: {len(missing)}")

    print("[4/6] DAE / OBJ / GLB …")
    title = model["project"].get("name", code)
    export_dae(parts, base + ".dae", title)
    export_obj(parts, base)
    glb_size = export_glb(parts, base + ".glb")

    renders = []
    if not a.no_renders:
        print("[5/6] renders …")
        W, H = (int(x) for x in a.size.split("x"))
        gcol = hex_to_rgb(model.get("materials", {}).get("sol_terrain", {}).get("color", "#d8c7a3"))
        views = model.get("renders") or [
            {"file": "Rendu_1_perspective.png", "az": -125, "el": 22, "dist": 2.5, "title": "Perspective – façade principale"},
            {"file": "Rendu_2_vue_rue.png", "az": -100, "el": 6, "dist": 2.6, "fov": 40, "title": "Vue depuis la rue"},
            {"file": "Rendu_3_facade_laterale.png", "az": -165, "el": 16, "dist": 2.6, "title": "Perspective – façade latérale"},
            {"file": "Rendu_4_vue_aerienne.png", "az": -115, "el": 52, "dist": 2.5, "title": "Vue aérienne – toiture-terrasse"},
        ]
        for v in views:
            pth = os.path.join(out, v["file"])
            render(parts, pth, v, (W, H), ground=(model.get("ground_z", -0.2) - 0.03, 300.0, gcol),
                   title=f"{title} — {v.get('title', '')}")
            renders.append(pth)
            print("      ", os.path.basename(pth))

    viewer = os.path.join(out, f"Visionneuse_3D_{code}.html")
    write_viewer(viewer, title, model["project"].get("site", ""), base + ".glb", renders,
                 [os.path.basename(base + e) for e in (".ifc", ".dae", ".obj")],
                 model["project"].get("date", dt.date.today().strftime("%d/%m/%Y")))

    print("[6/6] report …")
    files = [("Maquette BIM IFC (ArchiCAD, SketchUp Pro, Revit)", base + ".ifc"),
             ("Maquette COLLADA (SketchUp – groupes nommés)", base + ".dae"),
             ("Maquette OBJ + MTL (tout logiciel 3D)", base + ".obj"),
             ("Maquette GLB (web / téléphone)", base + ".glb"),
             ("Visionneuse 3D (HTML, téléphone)", viewer)] + [("Rendu", r) for r in renders]
    rep = os.path.join(out, f"Rapport_BIM_{code}.md")
    write_report(rep, model, ifcm, files, parts, warnings)
    summary = {"ifc": ifc_path, "schema": a.schema, "schema_errors": len(errors), "elements": ifcm.stats,
               "shapes": len(parts), "missing_geometry": len(missing), "glb_bytes": glb_size,
               "renders": renders, "report": rep, "seconds": round(time.time() - t0, 1)}
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0 if not errors and not missing else 2


if __name__ == "__main__":
    sys.exit(main())
