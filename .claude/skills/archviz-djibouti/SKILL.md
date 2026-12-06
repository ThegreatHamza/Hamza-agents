---
name: archviz-djibouti
description: Turn a building project (livrables/<code>/donnees_projet.json from the civil engineer) into an IFC BIM model with facade beautification, paint palette, landscaping and greenery, then photoreal renders and an A3 presentation board that look like an architect's work, using tools/bim3d. Use for 3D, maquette, BIM/IFC, perspective, rendu, façade, peinture, aménagement paysager or végétalisation of a Djibouti house. Not for 2D plans, DXF or DQE (that is the civil engineer's job).
---

# Archviz Djibouti — BIM + facade + paint + landscape + renders

The pipeline lives in `tools/bim3d/`. It runs headless in a cloud session (Blender 5.1 as a Python
module + IfcOpenShell). It reads the engineer's `donnees_projet.json` (walls as rectangles,
openings with sills, levels, stair, rooms, parcel, courtyard) plus an optional `amenagement.json`.

```bash
bash tools/bim3d/setup.sh                                    # ~15 s when cached, ~2 min first time
python3 tools/bim3d/make_3d.py livrables/<code> --quality preview --no-export   # ~30 s per view
python3 tools/bim3d/make_3d.py livrables/<code> --quality final --titre "…"    # ~4 min per view
```
Steps can also run alone with `~/.bim3d-venv/bin/python tools/bim3d/{build_ifc,render,board}.py`
(`render.py --views hero,entree` re-renders only those views).

## Outputs (`livrables/<code>/3d/`)
- `<code>.ifc`: the BIM master. Walls (butt joints + IfcRelConnectsPathElements), slabs,
  openings voiding walls and filled by windows/doors, stair, railing, parapet, facade claddings,
  sunshades, boundary wall, gate, paving, planting beds, plants (IfcGeographicElement + Pset_Vegetation).
  Paint = IfcMaterial + IfcSurfaceStyle + `Pset_Finition` (colour, RAL). Opens in ArchiCAD,
  SketchUp Pro, Revit, BIMvision.
- `rendus/hero|droite|frontale|aerienne|entree.{png,jpg}`: 1920×1080, two-point perspective.
- `Planche_<code>.{png,pdf}`: A3 board with renders, finishes palette (RAL), plant palette.
- `quantites_amenagement.csv`: paint m², surrounds ml, plinth, boundary wall, paving, beds, plant counts.
  Give it to the DQE lots "Peinture", "Façades", "VRD / Aménagements extérieurs".
- `<code>.blend`, `.glb`, `.fbx`, `.obj`: for Blender, Twinmotion/Lumion, web viewers, SketchUp importers.

## Design decisions you own
Choose a style preset in `tools/bim3d/styles.json`: `djibouti-contemporain` (default),
`djibouti-traditionnel` (lime wash, Djibouti blue joinery, coral stone, carved wood) or `sable-moderne`.
Write client wishes into `livrables/<code>/amenagement.json` (template: `tools/bim3d/amenagement.exemple.json`).
Only override what the client asked for. Apply these rules when you choose:
- **Facade = base / body / crown.** Stone plinth, painted body with slab bands, parapet with coping.
  One body colour, one accent (entrance panel, surrounds), one dark detail colour (joinery, metalwork),
  roughly 60/30/10. No more than three paint colours on one building.
- **Climate first.** Djibouti sun is high and hot. Keep light, warm body colours (high albedo).
  Use sunshades over openings exposed to the sun, a canopy at the entrance, a wood claustra for
  privacy and air, and a pergola for the roof terrace.
- **Planting that survives Djibouti.** Date or Washingtonia palms, neem, bougainvillea on the
  boundary wall, oleander, frangipani, agave. Mulched beds with drip irrigation, no lawns.
  Keep plants clear of doors, the path to the gate and the stair foot.
- **Boundary wall.** On the street side a solid low wall plus a steel railing (`mixte`) lets the house be seen.
  Neighbour sides stay solid. Align the gate with the entrance door.
- Paint references are indicative RAL; the client confirms on a sample.

## Quality loop (required before final)
1. Run `--quality preview`. Open **every** image with Read and check it:
   - no black stripes or dark seams (they come from coincident faces: fix the geometry, never the light);
   - building fills about 50–70 % of the frame, vertical lines straight, nothing cut off at the top;
   - no plant through a wall, window, door or the stair; nothing floating; gate on the path;
   - paint and joinery colours match the chosen palette; the entrance reads clearly.
2. Fix the cause in `amenagement.json` or the tool code, re-render only the affected views, and look again.
3. Only then run `--quality final` and look at the final images and the board.
If the data has a shape the tools do not handle (curved walls, several buildings, main facade not
facing -Y for the street context), say so in the report. Do not hide it.

## Two working modes
- **Cloud (default):** the pipeline above. No GUI, no Bonsai add-on.
- **Hamza's PC with Blender + Bonsai + BlenderMCP:** use the `bonsai-*` skills to model natively
  in Bonsai (or to open and refine the IFC from this pipeline). The same rules apply.
  Their checks (mitred corners, equal window spacing, IFC clipping for roofs, IDS/BCF audit) also
  guide edits to `build_ifc.py`.

Images are *images d'ambiance non contractuelles* (avant-projet). Structure stays the engineer's
responsibility and must be verified by a qualified engineer before construction.
