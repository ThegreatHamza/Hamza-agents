# bim3d — 3D / BIM engine

Turns the civil engineer's plans (`livrables/<projet>/donnees_projet.json`) into a Djibouti-style
3D model and BIM files that open in **ArchiCAD** and **SketchUp**. Used by the `bim-3d-architecte` agent.

```bash
pip install --break-system-packages -q -r tools/bim3d/requirements.txt

# 1. plans → BIM model (Djibouti style preset)
python3 tools/bim3d/from_ingenieur.py livrables/<projet>/donnees_projet.json --preset djibouti_moderne
#    options: --preset djibouti_traditionnel | djibouti_contemporain
#             --set arches=ground_floor --set water_tank=false --set pergola=always …

# 2. model → files
python3 tools/bim3d/build.py livrables/<projet>/3D_BIM/modele_bim.json            # IFC2X3 (default)
python3 tools/bim3d/build.py livrables/<projet>/3D_BIM/modele_bim.json --schema IFC4
```

Output in `livrables/<projet>/3D_BIM/`:

| File | Opens in |
|---|---|
| `Maquette_<projet>.ifc` | ArchiCAD (File › Open), SketchUp Pro (File › Import › IFC), Revit, BIMcollab Zoom, any BIM viewer |
| `Maquette_<projet>.dae` | SketchUp (File › Import › COLLADA) — one named group per element, nested by level |
| `Maquette_<projet>.obj` + `.mtl` | SketchUp, Blender, 3ds Max, Lumion, Twinmotion… |
| `Maquette_<projet>.glb` | web, Windows 3D Viewer, phones |
| `Visionneuse_3D_<projet>.html` | one file: 3D model (three.js from jsDelivr, GLB embedded) + the renders. The orchestrator publishes it as a private claude.ai artifact so it opens on a phone; it also works when opened from a computer's browser |
| `Rendu_*.png` | perspective renders (front, street, side, aerial) |
| `Rapport_BIM_<projet>.md` | elements count, room areas, materials, style choices, import guide |

`build.py` exits with code 0 only when the IFC has **0 schema errors** and **every element has geometry**.

Files: `build.py` (IFC writer, mesh exporters, renderer), `from_ingenieur.py` (converter + style),
`djibouti_style.json` (materials, colours, presets), `SCHEMA.md` (model format).
No native `.skp` writer exists on Linux: SketchUp users import the `.ifc` or `.dae` and *Save as* `.skp`.
