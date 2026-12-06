# `modele_bim.json` — format read by `tools/bim3d/build.py`

One JSON file describes the whole building. `from_ingenieur.py` writes it from the civil engineer's
`donnees_projet.json`; you can also write or edit it by hand (or with a small script).

Rules: metres; **Z is absolute** (±0.00 = finished ground-floor level); X/Y are the engineer's plan
coordinates. Every element has an `id` (its *repère*) and a `storey` (name from `storeys`).
Every `material` is a key of `materials`.

```jsonc
{
  "project":  {"code": "villa_balbala", "name": "Villa F4 Balbala", "site": "Balbala, Djibouti", "date": "06/12/2026"},
  "style":    {"preset": "djibouti_moderne", "options": {…}, "choices": {"Style": "…", "Ouvertures": "…"}},  // "choices" goes in the report
  "materials": {"maconnerie_enduite": {"label": "Agglos enduits blanc cassé", "color": "#F2EDE2", "transparency": 0}},
  "storeys":  [{"name": "Fondations", "elevation": -1.2}, {"name": "RDC", "elevation": 0.0},
               {"name": "R+1", "elevation": 3.06}, {"name": "Terrasse", "elevation": 6.06}],
  "ground_z": -0.20,                       // natural ground level (renders)

  "walls": [{"id": "M1", "name": "Façade principale", "storey": "RDC",
             "start": [0, 0.1], "end": [12, 0.1], "thickness": 0.20, "z0": -0.06, "z1": 2.65,
             "external": true, "load_bearing": true, "material": "maconnerie_enduite",
             "exterior_side": "right",     // side of start→end that is outdoors ("left" | "right")
             "predefined": "PARAPET",      // optional (IFC4 only), e.g. acrotère
             "bands": [{"z0": -0.2, "z1": 0.6, "material": "soubassement", "thickness": 0.02}]}],  // painted skins on the exterior face

  "openings": [{"id": "o2", "wall": "M1", "kind": "door",          // door | window | void
                "offset": 3.5,             // distance from the wall start to the opening edge
                "width": 1.0, "z0": 0.0, "height": 2.2,
                "shape": "arch",           // rect | arch (plein cintre) | segmental (arc surbaissé)
                "name": "PE1 – Hall", "type_ref": "PE1", "designation": "Porte d'entrée…",
                "external": true, "exterior_side": "right",
                "frame": "porte_metal", "panel": "porte_metal", "glass": "vitrage",
                "glazed": false, "double": false,
                "grille": true, "grille_material": "ferronnerie",                  // windows
                "canopy": {"depth": 0.4, "overhang": 0.15, "material": "beton_peint"},  // casquette / auvent
                "surround": {"width": 0.12, "material": "enduit_accent"}}],       // encadrement

  "slabs":    [{"id": "PH_RDC", "storey": "R+1", "kind": "FLOOR",          // FLOOR | ROOF | BASESLAB | LANDING
                "outline": [[0,0],[12,0],[12,8],[0,8]], "holes": [[[10.1,6.6],[12,6.6],[12,8],[10.1,8]]],
                "z_top": 3.00, "thickness": 0.20, "material": "beton_arme"}],
  "columns":  [{"id": "P1-RDC", "storey": "RDC", "x": 0.1, "y": 0.1, "b": 0.2, "h": 0.2, "z0": -0.8, "z1": 2.8}],
  "beams":    [{"id": "PT-1", "storey": "R+1", "start": [0.1,0.1], "end": [3,0.1], "b": 0.2, "h": 0.35, "z_top": 3.0}],
  "footings": [{"id": "S1-P7", "storey": "Fondations", "kind": "PAD_FOOTING", "x": 3, "y": 4, "bx": 1.4, "by": 1.4, "z0": -1.15, "h": 0.35}],
  "stairs":   [{"id": "ESC", "storey": "RDC", "start": [-0.6, 1.66], "direction": [0, 1], "width": 1.2,
                "risers": 19, "riser": 0.169, "going": 0.28, "z0": -0.15, "waist": 0.15}],
  "railings": [{"id": "GC1", "storey": "R+1", "path": [[x,y],…], "z0": 3.06, "height": 1.0,
                "kind": "bars", "spacing": 0.11, "material": "ferronnerie"}],         // bars | solid
  "spaces":   [{"id": "RDC-01", "number": "RDC-01", "name": "Salon", "storey": "RDC",
                "outline": [[4.5,4],[12,4],[12,8],[4.5,8]], "z0": 0.0, "height": 2.8, "finish": "carrelage", "unit": "A"}],

  // anything else: decoration, equipment, site works — built from simple parts
  "elements": [{"id": "CIT", "name": "Citerne 2 m³", "storey": "Terrasse",   // storey null = site element
                "ifc_class": "IfcBuildingElementProxy",   // or IfcRailing, IfcCovering, IfcSlab, IfcFurnishingElement…
                "predefined": "COPING", "material": "citerne",
                "parts": [{"box": [x0,y0,z0,x1,y1,z1], "material": "beton_peint"},
                          {"prism": {"outline": [[x,y],…], "holes": [], "z0": 6.06, "z1": 6.46}},
                          {"cylinder": {"center": [x,y], "radius": 0.65, "z0": 6.46, "z1": 7.9}},
                          {"bar": {"from": [x,y,z], "to": [x,y,z], "w": 0.05, "h": 0.04}}]}],

  "renders":  [{"file": "Rendu_1.png", "az": -125, "el": 22, "dist": 2.5, "fov": 38, "title": "…"}],  // optional
  "warnings": ["… À CONFIRMER"]            // copied to the report
}
```

## What becomes what

| JSON | IFC class | ArchiCAD after import | SketchUp (.dae) |
|---|---|---|---|
| walls | IfcWallStandardCase (2x3) / IfcWall (4), axis + layer set | Wall | group "WallStandardCase M1 …" |
| openings | IfcOpeningElement + IfcWindow / IfcDoor | Window / Door in the wall | group per window/door |
| slabs | IfcSlab FLOOR/ROOF/BASESLAB/LANDING | Slab | group |
| columns, beams | IfcColumn, IfcBeam | Column, Beam | group |
| footings | IfcFooting | Object / Slab | group |
| stairs | IfcStair | Stair (or Morph) | group |
| railings, claustra | IfcRailing | Railing / Object | group |
| spaces | IfcSpace + Qto_SpaceBaseQuantities | Zone (name + area) | not exported (invisible) |
| elements | the class you give | Object / Morph | group |

Groups in the `.dae` are nested by level: `Niveau RDC`, `Niveau R+1`, `Niveau Terrasse`, `Niveau Fondations`, `Niveau Site`.
