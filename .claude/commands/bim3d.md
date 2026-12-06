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
5. **Phone link:** publish `livrables/<projet>/3D_BIM/Visionneuse_3D_<projet>.html` as a private artifact with
   the Artifact tools (`publish_files`, served as `index.html`, title "Maquette 3D – <nom du projet>", icon
   `house`). On a re-run of the same project, republish to the same artifact (find it with `list_artifacts`)
   instead of making a new one. Hamza opens the link in the Claude app or a browser on his phone: the model
   turns with one finger, zooms with two, and the renders are below it. The link stays private until he
   shares it himself.
6. Report in the agent's short format with the phone link first, then GitHub links to the `.ifc`, `.dae` and one
   render. Remind Hamza: ArchiCAD → *File › Open* the `.ifc`; SketchUp → *File › Import* the `.ifc` (Pro)
   or the `.dae`, then *Save as* `.skp`.
