# -*- coding: utf-8 -*-
"""Photoreal architectural renders + exchange formats from the IFC built by build_ifc.py.

Usage (inside the bim3d venv — see setup.sh):
    python tools/bim3d/render.py livrables/<code>/3d [--quality preview|final|hd]
                                 [--views hero,droite,frontale,aerienne,entree] [--no-export]

Reads <dir>/<code>.ifc + scene_meta.json. Writes:
    <dir>/rendus/<view>.png (+ .jpg)        professional perspectives (two-point, verticals straight)
    <dir>/<code>.blend                      full Blender scene (materials, plants, lights, cameras)
    <dir>/<code>.glb / .fbx / .obj(+.mtl)   for SketchUp (via importer), Twinmotion, Lumion, 3ds Max, web viewers
The IFC stays the BIM master (ArchiCAD / SketchUp Pro / Revit open it directly).
"""
import argparse
import json
import math
import os
import random
import sys
import time

import bpy  # must come before bmesh/mathutils
import bmesh
import numpy as np
import ifcopenshell
import ifcopenshell.geom
from mathutils import Vector

RNG = np.random.default_rng(7)
random.seed(7)


# ====================================================================== helpers
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(h, mul=1.0):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return (srgb_to_lin(r) * mul, srgb_to_lin(g) * mul, srgb_to_lin(b) * mul, 1.0)


def mesh_object(name, verts, faces, mat=None, coll=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(clean_customdata=False)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


# ====================================================================== materials
class Mats:
    def __init__(self, meta):
        self.meta = meta
        self.cache = {}

    def _new(self, name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        return m, nt, out

    @staticmethod
    def _coords(nt, mode="wall"):
        """Object coords (= world, objects sit at origin). 'wall': (x+y, z) for vertical faces; 'floor': (x, y)."""
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        if mode == "wall":
            add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
            nt.links.new(sep.outputs[0], add.inputs[0]); nt.links.new(sep.outputs[1], add.inputs[1])
            nt.links.new(add.outputs[0], comb.inputs[0]); nt.links.new(sep.outputs[2], comb.inputs[1])
        else:
            nt.links.new(sep.outputs[0], comb.inputs[0]); nt.links.new(sep.outputs[1], comb.inputs[1])
        return tc, comb

    def _bsdf(self, nt, out, color, rough=0.8, metal=0.0, spec=0.5, coat=0.0):
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        if isinstance(color, tuple):
            b.inputs["Base Color"].default_value = color
        else:
            nt.links.new(color, b.inputs["Base Color"])
        if isinstance(rough, float):
            b.inputs["Roughness"].default_value = rough
        else:
            nt.links.new(rough, b.inputs["Roughness"])
        b.inputs["Metallic"].default_value = metal
        b.inputs["Specular IOR Level"].default_value = spec
        b.inputs["Coat Weight"].default_value = coat
        nt.links.new(b.outputs[0], out.inputs["Surface"])
        return b

    def _variation(self, nt, base, scale=2.5, amount=0.06, detail=6.0, coords=None):
        """Base colour * (1 ± amount) driven by noise → lively, non-CG surfaces."""
        tc = coords or nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = detail
        nt.links.new(tc, nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = 1 - amount
        ramp.inputs["To Max"].default_value = 1 + amount
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs[6].default_value = base
        nt.links.new(ramp.outputs[0], mix.inputs[7])
        return mix.outputs[2]

    def _bump(self, nt, bsdf, scale=60.0, strength=0.08, distance=0.004, coords=None, kind="noise"):
        if kind == "noise":
            t = nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale
            t.inputs["Detail"].default_value = 10.0
            h = t.outputs["Fac"]
        else:
            t = nt.nodes.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value = scale
            h = t.outputs["Distance"]
        if coords is not None:
            nt.links.new(coords, t.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = strength
        bp.inputs["Distance"].default_value = distance
        nt.links.new(h, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
        return bp

    def _bricks(self, nt, coords, c1, c2, mortar, bw, rh, mortar_size=0.008, offset=0.5):
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Color1"].default_value = c1
        br.inputs["Color2"].default_value = c2
        br.inputs["Mortar"].default_value = mortar
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = mortar_size
        br.inputs["Brick Width"].default_value = bw
        br.inputs["Row Height"].default_value = rh
        br.offset = offset
        nt.links.new(coords, br.inputs["Vector"])
        return br

    def get(self, key, hex_=None, recipe=None):
        if key in self.cache:
            return self.cache[key]
        d = self.meta["materials"].get(key, {})
        hex_ = hex_ or d.get("hex", "#CCCCCC")
        recipe = recipe or d.get("recipe", "plaster")
        m, nt, out = self._new(key)
        base = hex_rgba(hex_)
        m.diffuse_color = base
        if recipe in ("plaster", "plaster_smooth"):
            col = self._variation(nt, base, scale=1.8, amount=0.045 if recipe == "plaster" else 0.02)
            b = self._bsdf(nt, out, col, rough=0.88 if recipe == "plaster" else 0.6, spec=0.35)
            self._bump(nt, b, scale=90 if recipe == "plaster" else 40, strength=0.12 if recipe == "plaster" else 0.04)
        elif recipe == "coral_stone":
            _, co = self._coords(nt, "wall")
            c2 = tuple(min(1, x * 0.86) for x in base[:3]) + (1,)
            br = self._bricks(nt, co.outputs[0], base, c2, hex_rgba("#BDB29E"), 0.42, 0.21, 0.012)
            col = self._variation(nt, (1, 1, 1, 1), scale=6, amount=0.08)
            mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
            mul.inputs["Factor"].default_value = 1.0
            nt.links.new(br.outputs["Color"], mul.inputs[6]); nt.links.new(col, mul.inputs[7])
            b = self._bsdf(nt, out, mul.outputs[2], rough=0.92, spec=0.3)
            self._bump(nt, b, scale=35, strength=0.45, kind="voronoi")
        elif recipe in ("pavers", "tiles"):
            _, co = self._coords(nt, "floor")
            c2 = tuple(x * (0.9 if recipe == "pavers" else 0.95) for x in base[:3]) + (1,)
            mort = tuple(x * 0.78 for x in base[:3]) + (1,)
            if recipe == "pavers":
                br = self._bricks(nt, co.outputs[0], base, c2, mort, 0.30, 0.15, 0.006)
            else:
                br = self._bricks(nt, co.outputs[0], base, c2, mort, 0.60, 0.60, 0.004, offset=0.0)
            b = self._bsdf(nt, out, br.outputs["Color"], rough=0.82 if recipe == "pavers" else 0.45, spec=0.4)
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
            bp.invert = True
            nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
        elif recipe == "glass":
            b = nt.nodes.new("ShaderNodeBsdfPrincipled")
            b.inputs["Base Color"].default_value = base
            b.inputs["Roughness"].default_value = 0.02
            b.inputs["Transmission Weight"].default_value = 0.55
            b.inputs["IOR"].default_value = 1.5
            b.inputs["Metallic"].default_value = 0.15
            nt.links.new(b.outputs[0], out.inputs["Surface"])
        elif recipe in ("metal_painted",):
            col = self._variation(nt, base, scale=4, amount=0.02)
            self._bsdf(nt, out, col, rough=0.38, metal=0.35, spec=0.6, coat=0.25)
        elif recipe in ("wood", "wood_painted"):
            tc = nt.nodes.new("ShaderNodeTexCoord")
            wave = nt.nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"; wave.bands_direction = "Z"
            wave.inputs["Scale"].default_value = 9.0
            wave.inputs["Distortion"].default_value = 7.0
            wave.inputs["Detail"].default_value = 4.0
            nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
            dark = tuple(x * 0.62 for x in base[:3]) + (1,)
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
            mix.inputs[6].default_value = base; mix.inputs[7].default_value = dark
            fac = nt.nodes.new("ShaderNodeMath"); fac.operation = "MULTIPLY"; fac.inputs[1].default_value = 0.55 if recipe == "wood" else 0.12
            nt.links.new(wave.outputs["Fac"], fac.inputs[0]); nt.links.new(fac.outputs[0], mix.inputs["Factor"])
            b = self._bsdf(nt, out, mix.outputs[2], rough=0.5 if recipe == "wood" else 0.45, spec=0.45, coat=0.3)
        elif recipe in ("concrete", "concrete_smooth"):
            col = self._variation(nt, base, scale=3.5, amount=0.07 if recipe == "concrete" else 0.03)
            b = self._bsdf(nt, out, col, rough=0.85 if recipe == "concrete" else 0.55, spec=0.35)
            self._bump(nt, b, scale=120, strength=0.1)
        elif recipe in ("soil",):
            col = self._variation(nt, base, scale=14, amount=0.25)
            b = self._bsdf(nt, out, col, rough=0.97, spec=0.2)
            self._bump(nt, b, scale=45, strength=0.8, kind="voronoi")
        elif recipe in ("gravel",):
            col = self._variation(nt, base, scale=60, amount=0.15)
            b = self._bsdf(nt, out, col, rough=0.9)
            self._bump(nt, b, scale=70, strength=0.9, kind="voronoi")
        elif recipe in ("sand",):
            col = self._variation(nt, base, scale=0.4, amount=0.08, detail=3)
            b = self._bsdf(nt, out, col, rough=0.95, spec=0.25)
            self._bump(nt, b, scale=150, strength=0.25)
        elif recipe == "grass":
            col = self._variation(nt, base, scale=8, amount=0.22)
            b = self._bsdf(nt, out, col, rough=0.8)
            self._bump(nt, b, scale=200, strength=0.6)
        elif recipe == "asphalt":
            col = self._variation(nt, base, scale=90, amount=0.25)
            b = self._bsdf(nt, out, col, rough=0.88, spec=0.3)
            self._bump(nt, b, scale=300, strength=0.3)
        elif recipe in ("leaf", "flower"):
            info = nt.nodes.new("ShaderNodeObjectInfo")
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
            nt.links.new(nz.outputs["Fac"], add.inputs[0]); nt.links.new(info.outputs["Random"], add.inputs[1])
            rng = nt.nodes.new("ShaderNodeMapRange")
            rng.inputs["From Min"].default_value = 0.4; rng.inputs["From Max"].default_value = 1.6
            rng.inputs["To Min"].default_value = 0.72; rng.inputs["To Max"].default_value = 1.18
            nt.links.new(add.outputs[0], rng.inputs["Value"])
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0; mix.inputs[6].default_value = base
            nt.links.new(rng.outputs[0], mix.inputs[7])
            pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
            nt.links.new(mix.outputs[2], pb.inputs["Base Color"])
            pb.inputs["Roughness"].default_value = 0.55 if recipe == "leaf" else 0.6
            pb.inputs["Specular IOR Level"].default_value = 0.45
            tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
            nt.links.new(mix.outputs[2], tr.inputs["Color"])
            ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs["Fac"].default_value = 0.28
            nt.links.new(pb.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2])
            nt.links.new(ms.outputs[0], out.inputs["Surface"])
        elif recipe == "bark":
            col = self._variation(nt, base, scale=12, amount=0.25)
            b = self._bsdf(nt, out, col, rough=0.9)
            self._bump(nt, b, scale=25, strength=0.6, kind="voronoi")
        elif recipe == "fabric":
            pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
            pb.inputs["Base Color"].default_value = base
            pb.inputs["Roughness"].default_value = 0.9
            pb.inputs["Sheen Weight"].default_value = 0.4
            tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = base
            ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs["Fac"].default_value = 0.35
            nt.links.new(pb.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2])
            nt.links.new(ms.outputs[0], out.inputs["Surface"])
        else:
            self._bsdf(nt, out, base, rough=0.7)
        self.cache[key] = m
        return m


# ====================================================================== IFC import
def import_ifc(ifc_path, mats, coll_by_class):
    f = ifcopenshell.open(ifc_path)
    # map IfcSurfaceStyleRendering id -> style key (IfcSurfaceStyle.Name)
    rid_to_key = {}
    for s in f.by_type("IfcSurfaceStyle"):
        for st in s.Styles:
            rid_to_key[st.id()] = s.Name
    settings = ifcopenshell.geom.settings()
    settings.set("use-world-coords", True)
    it = ifcopenshell.geom.iterator(settings, f, max(1, os.cpu_count() or 1),
                                    exclude=("IfcOpeningElement", "IfcSpace"))
    objs = []
    if not it.initialize():
        sys.exit("IFC geometry iterator failed to initialise")
    while True:
        sh = it.get()
        el = f.by_id(sh.id)
        skip = el.is_a("IfcGeographicElement") and (el.ObjectType or "") == "VEGETATION"
        if not skip:
            g = sh.geometry
            v = np.array(g.verts, dtype=float).reshape(-1, 3)
            fc = np.array(g.faces, dtype=int).reshape(-1, 3)
            mids = list(g.material_ids)
            keys = []
            for m in g.materials:
                try:
                    rid = int(m.name.rsplit("-", 1)[1])
                except Exception:
                    rid = None
                keys.append(rid_to_key.get(rid, "beton"))
            coll = coll_by_class(el)
            ob = mesh_object(el.Name or el.is_a(), v, fc, coll=coll)
            me = ob.data
            slot_of = {}
            for k in keys:
                if k not in slot_of:
                    slot_of[k] = len(me.materials)
                    me.materials.append(mats.get(k))
            for p, mi in zip(me.polygons, mids):
                p.material_index = slot_of[keys[mi]] if 0 <= mi < len(keys) else 0
            ob["ifc_class"] = el.is_a()
            ob["ifc_guid"] = el.GlobalId
            objs.append(ob)
        if not it.next():
            break
    return objs


def tidy_and_bevel(objs):
    """Merge coplanar triangles back into n-gons and add a hair-line bevel: crisp, real-looking edges."""
    for ob in objs:
        cls = ob.get("ifc_class", "")
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
        if cls in ("IfcWall", "IfcSlab", "IfcCovering", "IfcShadingDevice", "IfcColumn", "IfcStair", "IfcBuildingElementProxy", "IfcMember"):
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = 0.006 if cls != "IfcMember" else 0.003
            md.segments = 2
            md.limit_method = "ANGLE"
            md.angle_limit = math.radians(40)
            md.harden_normals = False
        ob.data.shade_flat() if hasattr(ob.data, "shade_flat") else None


# ====================================================================== vegetation
def leaf_cards(points, dirs, L, W, fold=0.25):
    """Diamond leaves: base at point, pointing along dirs. Returns verts, faces (quads)."""
    n = len(points)
    d = dirs / np.linalg.norm(dirs, axis=1, keepdims=True)
    up = np.tile([0, 0, 1.0], (n, 1))
    up[np.abs(d[:, 2]) > 0.9] = [1, 0, 0]
    s = np.cross(d, up); s /= np.linalg.norm(s, axis=1, keepdims=True)
    nrm = np.cross(s, d)
    L = np.broadcast_to(np.asarray(L, float), (n,))[:, None]
    W = np.broadcast_to(np.asarray(W, float), (n,))[:, None]
    base = points
    tip = points + d * L
    mid = points + d * (L * 0.45) + nrm * (W * fold)
    left = mid + s * (W / 2)
    right = mid - s * (W / 2)
    V = np.stack([base, left, tip, right], axis=1).reshape(-1, 3)
    F = (np.arange(n)[:, None] * 4 + np.array([0, 1, 2, 3])[None, :])
    return V, F


def petals(points, size, n_pet=5):
    """Small star flowers facing up/out."""
    allv, allf = [], []
    o = 0
    for p in points:
        c = np.array(p)
        ring = []
        a0 = RNG.uniform(0, 2 * np.pi)
        for k in range(n_pet * 2):
            r = size if k % 2 == 0 else size * 0.35
            a = a0 + k * np.pi / n_pet
            ring.append(c + np.array([r * np.cos(a), r * np.sin(a), RNG.uniform(-0.2, 0.2) * size]))
        allv += [c] + ring
        allf += [[o, o + 1 + k, o + 1 + (k + 1) % (2 * n_pet)] for k in range(2 * n_pet)]
        o += 1 + 2 * n_pet
    return np.array(allv), allf


def tube(path, radii, seg=8):
    """Tapered tube along a polyline path (N,3) with radii (N,)."""
    path = np.asarray(path, float)
    V, F = [], []
    n = len(path)
    for i in range(n):
        t = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        t /= np.linalg.norm(t) + 1e-9
        a = np.array([1.0, 0, 0]) if abs(t[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(t, a); u /= np.linalg.norm(u); w = np.cross(t, u)
        for k in range(seg):
            ang = 2 * np.pi * k / seg
            V.append(path[i] + radii[i] * (np.cos(ang) * u + np.sin(ang) * w))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append([a, b, b + seg, a + seg])
    F.append(list(range(seg - 1, -1, -1)))
    F.append([(n - 1) * seg + k for k in range(seg)])
    return np.array(V), F


def merge(parts):
    V, F, o = [], [], 0
    for v, f in parts:
        v = np.asarray(v)
        if len(v) == 0:
            continue
        V.append(v)
        F += [[i + o for i in face] for face in (f.tolist() if isinstance(f, np.ndarray) else f)]
        o += len(v)
    return (np.vstack(V) if V else np.zeros((0, 3))), F


class Plants:
    def __init__(self, meta, mats, coll):
        self.meta, self.mats, self.coll = meta, mats, coll
        self.bark = mats.get("_bark", "#6E5A48", "bark")
        self.palm_bark = mats.get("_palm_bark", "#8A7660", "bark")

    def leafmat(self, hexc, tag):
        return self.mats.get(f"_leaf_{tag}_{hexc}", hexc, "leaf")

    def flowermat(self, hexc):
        return self.mats.get(f"_flower_{hexc}", hexc, "flower")

    def build(self, v, fence):
        k = v["kind"]
        fn = {"palm": self.palm, "tree": self.tree, "shrub": self.shrub, "succulent": self.agave,
              "climber": self.climber}.get(k)
        if fn is None:
            return
        if k == "climber":
            fn(v, fence)
        else:
            fn(v)

    def _add(self, name, parts, mat):
        V, F = merge(parts)
        if len(V):
            mesh_object(name, V, F, mat, self.coll)

    # ---------------------------------------------------------- palm
    def palm(self, v):
        x, y, z, h, cr = v["x"], v["y"], v["z"], v["h"], v["crown"]
        lean = RNG.uniform(-0.25, 0.25, 2) * (h / 7)
        n = 14
        t = np.linspace(0, 1, n)
        path = np.stack([x + lean[0] * t ** 1.6, y + lean[1] * t ** 1.6, z + h * 0.86 * t], 1)
        radii = 0.17 - 0.05 * t + 0.015 * np.sin(t * 60)
        trunk = tube(path, radii, 10)
        top = path[-1]
        self._add(f"palm_trunk_{x:.1f}_{y:.1f}", [trunk], self.palm_bark)
        # crown boss
        boss = tube(np.array([top - [0, 0, 0.35], top + [0, 0, 0.25]]), np.array([0.22, 0.08]), 10)
        self._add(f"palm_boss_{x:.1f}", [boss], self.palm_bark)
        nfr = 30
        pts, dirs, Ls, Ws = [], [], [], []
        rach = []
        fl = cr / 2 * 1.15
        for i in range(nfr):
            az = i * 2.399 + v.get("rot", 0)
            el = np.radians(RNG.uniform(-20, 55) if i % 3 else RNG.uniform(30, 70))
            L = fl * RNG.uniform(0.8, 1.05)
            hd = np.array([np.cos(az), np.sin(az), 0.0])
            ts = np.linspace(0, 1, 26)
            droop = L * 0.55
            P = top + hd[None, :] * (L * np.cos(el) * ts[:, None]) + np.array([0, 0, 1.0])[None, :] * (L * np.sin(el) * ts - droop * ts ** 2)[:, None]
            rach.append(tube(P, 0.022 * (1 - 0.8 * ts) + 0.004, 4))
            side = np.cross(hd, [0, 0, 1.0])
            for j in range(3, 26):
                tt = ts[j]
                tang = P[min(j + 1, 25)] - P[j - 1]; tang /= np.linalg.norm(tang)
                ll = (0.62 * (1 - 0.75 * tt) + 0.1) * (L / 2.6)
                for sgn in (1, -1):
                    d = sgn * side * 0.85 + tang * 0.55 + np.array([0, 0, 0.32 if j % 2 else -0.15])
                    pts.append(P[j]); dirs.append(d); Ls.append(ll); Ws.append(0.045)
        lv, lf = leaf_cards(np.array(pts), np.array(dirs), np.array(Ls), np.array(Ws), fold=0.6)
        self._add(f"palm_leaves_{x:.1f}", [(lv, lf)], self.leafmat(v["leaf"], "palm"))
        self._add(f"palm_rachis_{x:.1f}", rach, self.leafmat("#7A8A4A", "rachis"))
        if v["species"] == "palmier_dattier":
            fr = []
            for k in range(4):
                a = RNG.uniform(0, 2 * np.pi)
                c = top + np.array([0.22 * np.cos(a), 0.22 * np.sin(a), -0.3])
                fr.append(tube(np.array([c, c + [0, 0, -0.28]]), np.array([0.07, 0.03]), 8))
            self._add(f"palm_dates_{x:.1f}", fr, self.mats.get("_dates", "#9A5A22", "leaf"))

    # ---------------------------------------------------------- broadleaf tree (neem, frangipani)
    def tree(self, v):
        x, y, z, h, cr = v["x"], v["y"], v["z"], v["h"], v["crown"]
        fr = v["species"] == "frangipanier"
        parts = []
        base = np.array([x, y, z])
        trunk_top = base + [RNG.uniform(-0.15, 0.15), RNG.uniform(-0.15, 0.15), h * (0.38 if not fr else 0.3)]
        parts.append(tube(np.array([base, (base + trunk_top) / 2 + [0.05, 0, 0], trunk_top]),
                          np.array([0.16, 0.13, 0.11]) * (h / 6) ** 0.6, 9))
        nb = 6 if not fr else 7
        tips = []
        for i in range(nb):
            a = i * 2.39 + v.get("rot", 0)
            rr = cr * (0.33 if not fr else 0.42) * RNG.uniform(0.7, 1.0)
            tip = trunk_top + [rr * np.cos(a), rr * np.sin(a), h * RNG.uniform(0.28, 0.45)]
            mid = (trunk_top + tip) / 2 + [0, 0, 0.25]
            parts.append(tube(np.array([trunk_top, mid, tip]), np.array([0.08, 0.06, 0.035]) * (h / 6) ** 0.6, 7))
            tips.append(tip)
        self._add(f"tree_wood_{x:.1f}_{y:.1f}", parts, self.bark)
        if fr:
            pts, dirs, L, W = [], [], [], []
            fl = []
            for tip in tips:
                for k in range(70):
                    d = np.array([RNG.normal(), RNG.normal(), RNG.uniform(0.0, 1.2)])
                    pts.append(tip + RNG.normal(0, 0.12, 3)); dirs.append(d); L.append(RNG.uniform(0.26, 0.36)); W.append(0.09)
                for k in range(6):
                    fl.append(tip + [RNG.normal() * 0.06, RNG.normal() * 0.06, 0.1 + RNG.uniform(0, 0.08)])
            lv, lf = leaf_cards(np.array(pts), np.array(dirs), np.array(L), np.array(W), fold=0.15)
            self._add(f"tree_leaves_{x:.1f}", [(lv, lf)], self.leafmat(v["leaf"], "tree"))
            pv, pf = petals(fl, 0.045)
            self._add(f"tree_flowers_{x:.1f}", [(pv, pf)], self.flowermat(v.get("flower") or "#F7F1E1"))
            return
        # neem: several leaf clusters around the branch tips, leaves on a thick shell
        crown_c = trunk_top + [0, 0, h * 0.34]
        centers = [crown_c] + [crown_c + (t_ - crown_c) * 0.8 for t_ in tips]
        pts = []
        for i, c in enumerate(centers):
            r = cr * (0.42 if i == 0 else RNG.uniform(0.26, 0.33))
            m = 3200 if i == 0 else 1500
            u = RNG.normal(size=(m, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True)
            rad = r * np.cbrt(RNG.uniform(0.35, 1.0, m))
            p = c + u * rad[:, None] * np.array([1, 1, 0.68])
            pts.append(p)
        pts = np.vstack(pts)
        # leaf clumps: 4 leaves per twig point -> dense, lumpy, readable crown
        pts = np.repeat(pts, 4, axis=0) + RNG.normal(0, 0.05, (len(pts) * 4, 3))
        dirs = RNG.normal(size=pts.shape) + np.array([0, 0, -0.25])
        lv, lf = leaf_cards(pts, dirs, RNG.uniform(0.1, 0.16, len(pts)), 0.045, fold=0.2)
        self._add(f"tree_leaves_{x:.1f}", [(lv, lf)], self.leafmat(v["leaf"], "tree"))

    # ---------------------------------------------------------- shrub (oleander)
    def shrub(self, v):
        x, y, z, h, cr = v["x"], v["y"], v["z"], v["h"], v["crown"]
        m = 1400
        u = RNG.normal(size=(m, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True)
        u[:, 2] = np.abs(u[:, 2]) * 0.9 + 0.1
        rad = 1 - RNG.uniform(0, 0.5, m) ** 2
        c = np.array([x, y, z + 0.05])
        p = c + u * rad[:, None] * np.array([cr / 2, cr / 2, h])
        dirs = u * 0.6 + RNG.normal(size=u.shape) * 0.6 + [0, 0, 0.7]
        lv, lf = leaf_cards(p, dirs, RNG.uniform(0.11, 0.16, m), 0.028, fold=0.3)
        self._add(f"shrub_{x:.1f}_{y:.1f}", [(lv, lf)], self.leafmat(v["leaf"], "shrub"))
        stems = [tube(np.array([c, c + [RNG.normal() * 0.15, RNG.normal() * 0.15, h * 0.7]]), np.array([0.02, 0.01]), 5) for _ in range(5)]
        self._add(f"shrub_stems_{x:.1f}", stems, self.bark)
        if v.get("flower"):
            top = p[p[:, 2] > z + h * 0.55]
            sel = top[RNG.choice(len(top), size=min(len(top), 110), replace=False)] if len(top) else top
            pv, pf = petals(sel + [0, 0, 0.03], 0.03)
            self._add(f"shrub_flowers_{x:.1f}", [(pv, pf)], self.flowermat(v["flower"]))

    # ---------------------------------------------------------- agave
    def agave(self, v):
        x, y, z, h, cr = v["x"], v["y"], v["z"], v["h"], v["crown"]
        parts = []
        nl = 22
        for i in range(nl):
            a = i * 2.399 + v.get("rot", 0)
            el = np.radians(20 + 55 * (i / nl))
            L = (cr / 2) * (0.6 + 0.4 * (1 - i / nl)) / max(np.cos(el), 0.3)
            d = np.array([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)])
            side = np.cross(d, [0, 0, 1.0]); side /= np.linalg.norm(side) + 1e-9
            b = np.array([x, y, z + 0.05])
            tip = b + d * L + [0, 0, -0.12 * L * np.cos(el)]
            w = 0.09
            parts.append(([b + side * w, b - side * w, tip, b + d * L * 0.4 + [0, 0, 0.03]], [[0, 3, 2], [3, 1, 2], [0, 1, 3]]))
        self._add(f"agave_{x:.1f}_{y:.1f}", parts, self.leafmat(v["leaf"], "agave"))

    # ---------------------------------------------------------- bougainvillea on the fence
    def climber(self, v, fence):
        x, y, z, h, cr = v["x"], v["y"], v["z"], v["h"], v["crown"]
        seg = None
        best = 1e9
        for s in (fence or {}).get("segments", []):
            p, q = np.array(s["p"]), np.array(s["q"])
            d = q - p; L = np.linalg.norm(d); d /= L
            tt = np.clip(np.dot([x, y] - p, d), 0, L)
            dist = np.linalg.norm(p + d * tt - [x, y])
            if dist < best:
                best, seg = dist, (p, d, np.array(s["n"]))
        if seg is None:
            return self.shrub(dict(v, kind="shrub"))
        p, d, nin = seg
        TN = fence["TN"]
        wall_top = TN + fence["h"]
        thick = fence.get("t", 0.2)
        # outer face of the fence is at the boundary line; inside face = boundary + nin * t
        c2 = np.array([x, y])
        along = np.dot(c2 - p, d)
        base2 = p + d * along
        # clumps: cluster centres along the wall, spilling over the coping to the street side
        nc = 26
        cs_ = RNG.normal(0, cr * 0.5, nc)
        cz = TN + 0.5 + (wall_top + 0.35 - TN - 0.5) * RNG.uniform(0.25, 1.0, nc) ** 0.6
        coff = np.where(cz > wall_top - 0.25, RNG.uniform(-0.35, thick + 0.15, nc), thick + RNG.uniform(0.1, 0.45, nc))
        cz = np.where(coff < 0, wall_top - RNG.uniform(0.1, 0.9, nc), cz)
        pts_l, pts_b = [], []
        for i in range(nc):
            centre = np.array([*(base2 + d * cs_[i] + nin * coff[i]), cz[i]])
            r = RNG.uniform(0.22, 0.38)
            k = 260
            u3 = RNG.normal(size=(k, 3)); u3 /= np.linalg.norm(u3, axis=1, keepdims=True)
            P = centre + u3 * (r * np.cbrt(RNG.uniform(0.2, 1, k)))[:, None] * np.array([1.3, 1.3, 0.9])
            top_bias = (P[:, 2] - TN) / (wall_top + 0.4 - TN)
            is_b = RNG.uniform(0, 1, k) < np.clip(0.35 + 0.55 * top_bias, 0, 0.9)
            pts_b.append(P[is_b]); pts_l.append(P[~is_b])
        PL, PB = np.vstack(pts_l), np.vstack(pts_b)
        lv, lf = leaf_cards(PL, RNG.normal(size=PL.shape), RNG.uniform(0.07, 0.1, len(PL)), 0.05, fold=0.2)
        self._add(f"bougainvillea_leaves_{x:.1f}_{y:.1f}", [(lv, lf)], self.leafmat(v["leaf"], "climber"))
        bv, bf = leaf_cards(PB, RNG.normal(size=PB.shape), RNG.uniform(0.05, 0.07, len(PB)), 0.055, fold=0.55)
        self._add(f"bougainvillea_bracts_{x:.1f}_{y:.1f}", [(bv, bf)], self.flowermat(v.get("flower") or "#C2236B"))
        stems = []
        for k in range(6):
            a = base2 + d * RNG.normal(0, cr * 0.25) + nin * (thick + 0.15)
            b = base2 + d * RNG.normal(0, cr * 0.5) + nin * (thick + 0.05)
            stems.append(tube(np.array([[*a, TN], [*b, wall_top - 0.4], [*b, wall_top + 0.1]]), np.array([0.03, 0.02, 0.01]), 5))
        self._add(f"bougainvillea_stems_{x:.1f}", stems, self.bark)


# ====================================================================== context, curtains
def build_context(meta, mats, coll):
    recipes = {"sidewalk": ("#ADA495", "pavers"), "curb": ("#C4BDB1", "concrete_smooth"), "asphalt": ("#38383A", "asphalt"),
               "sand": ("#C4AE8C", "sand"), "neighbour_a": ("#D5BC97", "plaster"), "neighbour_b": ("#E2D9CA", "plaster"),
               "neighbour_c": ("#C9BEAC", "plaster")}
    for c in meta.get("context", []):
        hx, rc = recipes.get(c["mat"], ("#CCCCCC", "plaster"))
        m = mats.get("_ctx_" + c["mat"], hx, rc)
        x1, y1, z1, x2, y2, z2 = c["box"]
        v = [(x1, y1, z1), (x2, y1, z1), (x2, y2, z1), (x1, y2, z1), (x1, y1, z2), (x2, y1, z2), (x2, y2, z2), (x1, y2, z2)]
        f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        mesh_object("ctx_" + c["name"], v, f, m, coll)
    # simple facade detail on neighbours (dark recessed windows + band) so context never reads as blank boxes
    win = mats.get("_ctx_win", "#2F3236", "metal_painted")
    band = mats.get("_ctx_band", "#B9AD98", "plaster")
    for c in meta.get("context", []):
        if not c["name"].startswith("voisin") or c["name"].endswith("acro"):
            continue
        x1, y1, z1, x2, y2, z2 = c["box"]
        if z2 - z1 < 4.5:
            continue
        V, F, VB, FB = [], [], [], []
        floors = max(1, int((z2 - z1) // 3.0))
        for k in range(floors):
            zb = z1 + 1.0 + 3.0 * k
            xx = x1 + 1.2
            while xx < x2 - 1.4:
                o = len(V)
                V += [(xx, y1 - 0.01, zb), (xx + 1.1, y1 - 0.01, zb), (xx + 1.1, y1 - 0.01, zb + 1.25), (xx, y1 - 0.01, zb + 1.25)]
                F.append([o, o + 1, o + 2, o + 3])
                xx += 2.6
            ob = len(VB); zz = z1 + 3.0 * (k + 1) - 0.25
            VB += [(x1, y1 - 0.02, zz), (x2, y1 - 0.02, zz), (x2, y1 - 0.02, zz + 0.25), (x1, y1 - 0.02, zz + 0.25)]
            FB.append([ob, ob + 1, ob + 2, ob + 3])
        if V:
            mesh_object("ctx_fen_" + c["name"], V, F, win, coll)
            mesh_object("ctx_band_" + c["name"], VB, FB, band, coll)
    # road markings: dashed centre line
    road = next((c for c in meta.get("context", []) if c["name"] == "chaussee"), None)
    if road:
        x1, y1, z1, x2, y2, z2 = road["box"]
        yc = (y1 + y2) / 2
        m = mats.get("_ctx_marking", "#E8E6DF", "concrete_smooth")
        V, F = [], []
        xx = x1 + 1
        while xx < x2 - 3:
            o = len(V)
            V += [(xx, yc - 0.06, z2 + 0.003), (xx + 3, yc - 0.06, z2 + 0.003), (xx + 3, yc + 0.06, z2 + 0.003), (xx, yc + 0.06, z2 + 0.003)]
            F.append([o, o + 1, o + 2, o + 3])
            xx += 6
        mesh_object("ctx_marquage", V, F, m, coll)


def build_curtains(meta, mats, coll):
    m = mats.get("rideau", "#F3EFE6", "fabric")
    V, F = [], []
    for w in meta.get("windows", []):
        if w["door"] or not w["facade"]:
            continue
        n = np.array(w["normal"], float)
        depth = 0.2 + 0.15
        cols = max(6, int((w["b"] - w["a"] + 0.3) / 0.05))
        z1, z2 = w["z1"] - 0.15, w["z2"] + 0.2
        o = len(V)
        for i in range(cols + 1):
            s = w["a"] - 0.15 + (w["b"] - w["a"] + 0.3) * i / cols
            wob = 0.03 * math.sin(i * 1.7)
            if w["H"]:
                yv = w["face"] - n[1] * (depth + wob)
                V += [(s, yv, z1), (s, yv, z2)]
            else:
                xv = w["face"] - n[0] * (depth + wob)
                V += [(xv, s, z1), (xv, s, z2)]
        for i in range(cols):
            a = o + 2 * i
            F.append([a, a + 2, a + 3, a + 1])
    if V:
        mesh_object("voilages", V, F, m, coll)


# ====================================================================== lighting / world
def lighting(meta, quality):
    sc = bpy.context.scene
    fac = next((f for f in meta["facades"] if f["main"]), meta["facades"][0] if meta["facades"] else None)
    n = np.array(fac["normal"] if fac else (0, -1), float)
    u = np.array([-n[1], n[0]])  # along the facade = viewer's right when facing the building from the street
    el = math.radians(28)          # late-afternoon sun: long, readable shadows under sills, canopies, sunshades
    h = n * 0.52 - u * 0.85        # sun from front-left, raking across the facade so every relief casts a shadow
    h /= np.linalg.norm(h)
    sun_dir = Vector((h[0] * math.cos(el), h[1] * math.cos(el), math.sin(el))).normalized()
    sun = bpy.data.lights.new("Soleil", "SUN")
    sun.energy = 5.6
    sun.angle = math.radians(0.6)
    sun.color = (1.0, 0.92, 0.80)
    so = bpy.data.objects.new("Soleil", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = sun_dir.to_track_quat("Z", "Y").to_euler()
    w = bpy.data.worlds.new("Ciel")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    sky = nt.nodes.new("ShaderNodeTexSky")
    for t in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try:
            sky.sky_type = t
            break
        except Exception:
            continue
    try:
        sky.sun_disc = False
        sky.sun_elevation = el
        sky.sun_rotation = math.atan2(h[0], h[1])
        sky.altitude = 0
        sky.air_density = 1.0
        sky.aerosol_density = 0.45
        sky.ozone_density = 2.2
    except Exception:
        pass
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.6
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return n, u


def render_settings(quality):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    final = quality in ("final", "hd")
    cy.samples = {"preview": 24, "final": 64, "hd": 160}[quality]
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02 if final else 0.08
    cy.use_denoising = True
    cy.max_bounces = 8 if final else 4
    cy.diffuse_bounces = 3 if final else 2
    cy.glossy_bounces = 3 if final else 2
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 8
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.blur_glossy = 1.0
    sc.render.resolution_x = 1920 if final else 960
    sc.render.resolution_y = 1080 if final else 540
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception:
        pass
    for look in ("AgX - Medium High Contrast", "AgX - High Contrast", "AgX - Base Contrast"):
        try:
            sc.view_settings.look = look
            break
        except Exception:
            continue
    print("colour look:", sc.view_settings.look)
    sc.view_settings.exposure = -0.45


# ====================================================================== cameras
def fit_camera(name, target, az_vec, eye_z, lens, pts, aspect, margin=0.06, pitch=0.0, dist0=None):
    """Two-point perspective: horizontal camera + lens shift. Finds the distance that frames all pts."""
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_width = 36
    cam.sensor_fit = "HORIZONTAL"
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    az = np.array([az_vec[0], az_vec[1], 0.0]); az /= np.linalg.norm(az)
    fwd = -az
    fwd3 = np.array([fwd[0] * math.cos(pitch), fwd[1] * math.cos(pitch), -math.sin(pitch)])
    right = np.cross(fwd3, [0, 0, 1.0]); right /= np.linalg.norm(right)
    upv = np.cross(right, fwd3)
    k = lens / 36.0
    P = np.asarray(pts, float)

    def project(D):
        pos = np.array([target[0], target[1], 0]) + az * D
        pos[2] = eye_z if pitch == 0 else target[2] + D * math.tan(pitch)
        rel = P - pos
        zc = rel @ fwd3
        if np.any(zc <= 0.3):
            return None, pos
        xs = k * (rel @ right) / zc
        ys = k * (rel @ upv) / zc
        return (xs, ys), pos

    lo, hi = 2.0, 200.0
    for _ in range(60):
        D = (lo + hi) / 2
        pr, pos = project(D)
        if pr is None:
            lo = D
            continue
        xs, ys = pr
        okx = max(abs(xs.min()), abs(xs.max())) <= 0.5 - margin
        oky = (ys.max() - ys.min()) <= (1 / aspect) * (1 - 2 * margin * aspect)
        if okx and oky:
            hi = D
        else:
            lo = D
    D = dist0 or hi
    pr, pos = project(D)
    xs, ys = pr
    cam.shift_x = float((xs.max() + xs.min()) / 2)
    cam.shift_y = float((ys.max() + ys.min()) / 2)
    ob.location = Vector(pos.tolist())
    ob.rotation_euler = Vector(fwd3.tolist()).to_track_quat("-Z", "Y").to_euler()
    return ob


def make_cameras(meta, n, u, aspect, views):
    bx1, by1, bz1, bx2, by2, bz2 = meta["bbox"]
    px1, py1, px2, py2 = meta["parcel"]
    top = bz2 + 2.8  # pergola
    TN = meta["levels"][0]["z_floor"] - 0.2
    corners = [(x, y, z) for x in (bx1, bx2) for y in (by1, by2) for z in (TN, top)]
    front = [(x, y, TN) for x in (px1, px2) for y in (py1, py2)
             if abs(np.dot([x - (px1 + px2) / 2, y - (py1 + py2) / 2], n)) > 0.1 and np.dot([x - (px1 + px2) / 2, y - (py1 + py2) / 2], n) > 0]
    pts = corners + front
    c = np.array([(bx1 + bx2) / 2, (by1 + by2) / 2, (bz2 + TN) / 2])
    cams = {}

    def rot(vec, deg):
        a = math.radians(deg)
        return np.array([vec[0] * math.cos(a) - vec[1] * math.sin(a), vec[0] * math.sin(a) + vec[1] * math.cos(a)])

    # u points to the viewer's right when looking at the main facade
    left_side = rot(n, -38) if np.dot(rot(n, -38), -u) > 0 else rot(n, 38)
    right_side = rot(n, 34) if np.dot(rot(n, 34), u) > 0 else rot(n, -34)
    if "hero" in views:
        cams["hero"] = fit_camera("Cam_hero", c, left_side, 1.65, 24, pts, aspect)
    if "droite" in views:
        cams["droite"] = fit_camera("Cam_droite", c, right_side, 1.65, 26, pts, aspect)
    if "frontale" in views:
        cams["frontale"] = fit_camera("Cam_frontale", c, n, 1.65, 30, pts, aspect)
    if "aerienne" in views:
        az = rot(n, -42) if np.dot(rot(n, -42), -u) > 0 else rot(n, 42)
        cams["aerienne"] = fit_camera("Cam_aerienne", c, az, 0, 30, pts + [(px1, py2, TN), (px2, py2, TN)], aspect,
                                      pitch=math.radians(32))
    if "entree" in views and meta.get("entrance"):
        e = meta["entrance"]
        s = (e["a"] + e["b"]) / 2
        tgt = np.array([s, e["face"], 1.7]) if e["H"] else np.array([e["face"], s, 1.7])
        az = rot(n, -16) if np.dot(rot(n, -16), -u) > 0 else rot(n, 16)
        yard_depth = abs(np.dot([px1 - tgt[0], py1 - tgt[1]], n))  # facade -> boundary wall
        ob = fit_camera("Cam_entree", tgt, az, 1.6, 24, [tuple(tgt + [0, 0, 2.3]), tuple(tgt + [0, 0, -1.9])], aspect,
                        dist0=yard_depth + 5.2)
        cams["entree"] = ob
    return cams


# ====================================================================== photographic finish
def finish(png_path):
    """Studio-style finish: gentle S-contrast, +8% colour, crisp detail, soft vignette. Writes PNG + JPG."""
    from PIL import Image, ImageEnhance, ImageFilter
    im = Image.open(png_path).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    vig = np.clip(1 - 0.16 * np.clip(r - 0.55, 0, None) ** 1.6, 0.8, 1)[..., None]
    arr = (np.asarray(im, dtype=np.float32) * vig).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    im.save(png_path)
    im.save(png_path[:-4] + ".jpg", quality=92, optimize=True)


# ====================================================================== main
def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--quality", default="preview", choices=["preview", "final", "hd"])
    ap.add_argument("--views", default="hero,droite,frontale,aerienne,entree")
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args(argv)
    meta = json.load(open(os.path.join(a.dir, "scene_meta.json"), encoding="utf-8"))
    code = meta["code"]
    ifc_path = os.path.join(a.dir, f"{code}.ifc")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backups
    mats = Mats(meta)
    groups = {}

    def coll_by_class(el):
        cls = el.is_a()
        name = {"IfcGeographicElement": "Paysage", "IfcSlab": "Dalles", "IfcWall": "Murs", "IfcWindow": "Menuiseries",
                "IfcDoor": "Menuiseries", "IfcCovering": "Façade", "IfcShadingDevice": "Façade", "IfcRailing": "Ferronnerie",
                "IfcMember": "Façade", "IfcStair": "Escalier", "IfcColumn": "Structure"}.get(cls, "Divers")
        if el.is_a("IfcGeographicElement") or (el.Name or "").startswith(("Pavage", "Bordures", "Mur de clôture", "Couvertine clôture", "Grille", "Piliers", "Portillon")):
            name = "Aménagements extérieurs"
        if name not in groups:
            groups[name] = collection(name)
        return groups[name]

    t0 = time.time()
    objs = import_ifc(ifc_path, mats, coll_by_class)
    tidy_and_bevel(objs)
    ctx = collection("Contexte urbain")
    build_context(meta, mats, ctx)
    build_curtains(meta, mats, collection("Intérieur (rideaux)"))
    veg = collection("Végétation")
    pl = Plants(meta, mats, veg)
    for v in meta["vegetation"]:
        pl.build(v, meta.get("fence"))
    print(f"scene built in {time.time() - t0:.1f}s — {len(bpy.data.objects)} objects")
    render_settings(a.quality)
    n, u = lighting(meta, a.quality)
    sc = bpy.context.scene
    aspect = sc.render.resolution_x / sc.render.resolution_y
    views = [v.strip() for v in a.views.split(",") if v.strip()]
    cams = make_cameras(meta, n, u, aspect, views)
    outdir = os.path.join(a.dir, "rendus")
    os.makedirs(outdir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.dir, f"{code}.blend"), compress=True)
    for name in views:
        if name not in cams:
            continue
        sc.camera = cams[name]
        sc.render.filepath = os.path.join(outdir, f"{name}.png")
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        finish(sc.render.filepath)
        print(f"render {name}: {time.time() - t1:.0f}s")
    if not a.no_export:
        bpy.ops.object.select_all(action="SELECT")
        try:
            bpy.ops.export_scene.gltf(filepath=os.path.join(a.dir, f"{code}.glb"), export_format="GLB", export_apply=True)
        except Exception as e:
            print("glTF export failed:", e)
        try:
            bpy.ops.export_scene.fbx(filepath=os.path.join(a.dir, f"{code}.fbx"), apply_scale_options="FBX_SCALE_ALL",
                                     use_mesh_modifiers=True, object_types={"MESH", "CAMERA", "LIGHT"})
        except Exception as e:
            print("FBX export failed:", e)
        try:
            bpy.ops.wm.obj_export(filepath=os.path.join(a.dir, f"{code}.obj"), apply_modifiers=True,
                                  export_materials=True, forward_axis="Y", up_axis="Z")
        except Exception as e:
            print("OBJ export failed:", e)
    print("done")


if __name__ == "__main__":
    main()
