#!/usr/bin/env bash
# One-time setup of the 3D/BIM toolchain (Blender as a Python module + IfcOpenShell).
# Idempotent: re-running is fast once installed. Venv lives outside the repo (~/.bim3d-venv).
set -euo pipefail
VENV="${BIM3D_VENV:-$HOME/.bim3d-venv}"
if [ -x "$VENV/bin/python" ] && "$VENV/bin/python" -c "import bpy, ifcopenshell" 2>/dev/null; then
  echo "bim3d venv ready: $VENV"; exit 0
fi
if command -v python3.13 >/dev/null 2>&1; then
  PY=python3.13; BPY="bpy==5.1.2"        # Blender 5.1 (matches the Bonsai skills)
elif command -v python3.11 >/dev/null 2>&1; then
  PY=python3.11; BPY="bpy==4.5.*"        # fallback: Blender 4.5 LTS wheel
else
  echo "Need python3.13 (or 3.11) for the bpy wheel" >&2; exit 1
fi
"$PY" -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q "$BPY" "ifcopenshell==0.8.5" shapely numpy pillow
"$VENV/bin/python" -c "import bpy, ifcopenshell; print('Blender', bpy.app.version_string, '| IfcOpenShell', ifcopenshell.version)"
echo "bim3d venv ready: $VENV"
