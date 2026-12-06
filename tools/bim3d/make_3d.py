# -*- coding: utf-8 -*-
"""One command: engineer's data -> BIM (IFC) -> landscaped, painted, beautified 3D -> renders -> A3 board.

    bash tools/bim3d/setup.sh                       # once per session (~2 min)
    python3 tools/bim3d/make_3d.py livrables/<code> [--style djibouti-contemporain]
                                   [--quality preview|final|hd] [--views hero,droite,frontale,aerienne,entree]
                                   [--titre "..."] [--no-export]

Style + client choices are read from livrables/<code>/amenagement.json when present
(see tools/bim3d/amenagement.exemple.json). Output goes to livrables/<code>/3d/.
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
VENV_PY = os.path.join(os.environ.get("BIM3D_VENV", os.path.expanduser("~/.bim3d-venv")), "bin", "python")


def run(args):
    print("$", " ".join(args), flush=True)
    t = time.time()
    r = subprocess.run(args)
    if r.returncode:
        sys.exit(f"step failed ({r.returncode}): {' '.join(args)}")
    print(f"  ok in {time.time() - t:.0f}s", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projet")
    ap.add_argument("--style", default=None)
    ap.add_argument("--quality", default="final", choices=["preview", "final", "hd"])
    ap.add_argument("--views", default="hero,droite,frontale,aerienne,entree")
    ap.add_argument("--titre", default=None)
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(VENV_PY):
        run(["bash", os.path.join(HERE, "setup.sh")])
    out = os.path.join(a.projet, "3d")
    b = [VENV_PY, os.path.join(HERE, "build_ifc.py"), a.projet, "--out", out]
    if a.style:
        b += ["--style", a.style]
    run(b)
    r = [VENV_PY, os.path.join(HERE, "render.py"), out, "--quality", a.quality, "--views", a.views]
    if a.no_export:
        r.append("--no-export")
    run(r)
    bd = [VENV_PY, os.path.join(HERE, "board.py"), out]
    if a.titre:
        bd += ["--titre", a.titre]
    run(bd)
    print("Done ->", out)


if __name__ == "__main__":
    main()
