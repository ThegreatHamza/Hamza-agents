---
description: Build the 3D model and BIM (IFC for ArchiCAD / SketchUp, DAE, OBJ, GLB, viewer, renders) of a project already drawn by the civil engineer, in a Djibouti style
argument-hint: "<projet> [moderne | traditionnel | contemporain] [IFC4] [extra wishes]"
---

Make the 3D / BIM model of a project for Hamza. Arguments: $ARGUMENTS

1. Read the project name (a folder in `livrables/`). If it is missing, list the folders in `livrables/` that
   contain `donnees_projet.json` and ask Hamza which one. Read the optional style (`moderne` →
   `djibouti_moderne`, `traditionnel` → `djibouti_traditionnel`, `contemporain` → `djibouti_contemporain`;
   default `djibouti_moderne`), `IFC4` if given (default IFC2X3) and any extra wishes (colours, arches,
   pergola, no boundary wall…).
2. If `livrables/<projet>/donnees_projet.json` does not exist but Hamza gave a sketch, run
   `ingenieur-genie-civil` first, check its plans, then continue. Never let `bim-3d-architecte` start
   without the engineer's dossier.
3. Delegate to `bim-3d-architecte` with: the project, style, schema, wishes and today's date. Include:
   *"First, check the skills listed in your session and load every one relevant to this work with the Skill
   tool (Hamza adds new skills often); report which skills you used."*
4. Check the result yourself: open 2 renders with Read, confirm `"schema_errors": 0` and
   `"missing_geometry": 0`, and that the files are in `livrables/<projet>/3D_BIM/`.
5. Report in the agent's short format with GitHub links to the `.ifc`, `.dae`, the viewer `.html` and one
   render. Remind Hamza: ArchiCAD → *File › Open* the `.ifc`; SketchUp → *File › Import* the `.ifc` (Pro)
   or the `.dae`, then *Save as* `.skp`.
