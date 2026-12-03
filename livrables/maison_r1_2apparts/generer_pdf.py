"""Assemble toutes les planches du DXF dans un seul PDF (une page par planche, format papier réel)."""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import ezdxf
from ezdxf import bbox
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy

sys.argv = sys.argv[:1]
import generer_plans as gp  # régénère le DXF et remplit gp.PLANCHES

doc = ezdxf.readfile(gp.FICHIER_DXF)
msp = doc.modelspace()
cache = bbox.Cache()
centres = {}
for e in msp:
    b = bbox.extents([e], cache=cache)
    if b.has_data:
        centres[e.dxf.handle] = (b.center.x, b.center.y)

cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR,
                    lineweight_scaling=1.0)
sortie = os.path.join(gp.DOSSIER, "Plans_maison_r1_2apparts.pdf")
with PdfPages(sortie) as pdf:
    for p in sorted(gp.PLANCHES, key=lambda q: q["numero"]):
        x0, y0, W, H = p["x"], p["y"], p["W"], p["H"]
        ech = 100 if p["numero"] == "01" else 50
        def dans(e):
            c = centres.get(e.dxf.handle)
            return c is not None and x0 <= c[0] <= x0 + W and y0 <= c[1] <= y0 + H
        fig = plt.figure(figsize=(W / ech * 1000 / 25.4, H / ech * 1000 / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(
            msp, finalize=True, filter_func=dans)
        ax.set_xlim(x0, x0 + W); ax.set_ylim(y0, y0 + H); ax.set_aspect("equal"); ax.axis("off")
        pdf.savefig(fig, facecolor="white")
        plt.close(fig)
        print("Page", p["numero"], p["titre"])
print("PDF écrit :", sortie)
