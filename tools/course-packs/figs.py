# -*- coding: utf-8 -*-
"""Drawing primitives for simple technical figures (plans, coupes, réseaux)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyBboxPatch, FancyArrowPatch, Circle

NAVY = "#1F3A5F"
BLUE = "#2A6F97"
GREY = "#9AA5B1"
LIGHT = "#E8EEF5"
CONC = "#C9CED6"
EARTH = "#D9C3A0"
RED = "#C1121F"
GREEN = "#4F7942"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})


def new(w=8, h=5):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, path, dpi=170):
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)
    return path


def rect(ax, x, y, w, h, fc="white", ec=NAVY, lw=1.2, hatch=None, z=1, alpha=1):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z, alpha=alpha))


def poly(ax, pts, fc="white", ec=NAVY, lw=1.2, hatch=None, z=1):
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z))


def text(ax, x, y, s, size=9, color=NAVY, ha="center", va="center", bold=False, rot=0, z=6, bg=None):
    kw = {}
    if bg:
        kw["bbox"] = dict(fc=bg, ec="none", pad=1.2)
    ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, rotation=rot,
            fontweight="bold" if bold else "normal", zorder=z, **kw)


def dim(ax, x1, y1, x2, y2, label, off=0.4, size=8.5, color="#333333"):
    """Cotation between (x1,y1)-(x2,y2), offset perpendicular by off."""
    import math
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    a1 = (x1 + nx * off, y1 + ny * off)
    a2 = (x2 + nx * off, y2 + ny * off)
    ax.plot([x1, a1[0]], [y1, a1[1]], color=color, lw=0.5, zorder=5)
    ax.plot([x2, a2[0]], [y2, a2[1]], color=color, lw=0.5, zorder=5)
    ax.annotate("", xy=a2, xytext=a1, arrowprops=dict(arrowstyle="<|-|>", color=color, lw=0.7,
                                                      mutation_scale=7), zorder=5)
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 90 or ang < -90:
        ang += 180
    mx, my = (a1[0] + a2[0]) / 2, (a1[1] + a2[1]) / 2
    ax.text(mx, my, label,
            fontsize=size, color=color, ha="center", va="center", rotation=ang, zorder=6,
            bbox=dict(fc="white", ec="none", pad=0.6))


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=1.2, style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, color=color, lw=lw,
                                 mutation_scale=10, connectionstyle=f"arc3,rad={rad}", zorder=4))


def bbox(ax, x, y, w, h, s, fc=LIGHT, ec=NAVY, size=8.5, bold=False, color=NAVY, round_=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12" if round_ else "square,pad=0.0",
                                fc=fc, ec=ec, lw=1.1, zorder=3))
    text(ax, x + w / 2, y + h / 2, s, size=size, bold=bold, color=color)


def plan(ax, ext, e, rooms, openings=(), labels=True, area=False):
    """ext=(X0,Y0,W,H) outer box; rooms = [(x,y,w,h,name)] clear inner rectangles.
    walls appear between rooms. openings = [(x,y,w,h,kind)] drawn white with symbol."""
    X0, Y0, W, H = ext
    rect(ax, X0, Y0, W, H, fc=GREY, ec=NAVY, lw=1.3, z=1)
    for (x, y, w, h, name) in rooms:
        rect(ax, x, y, w, h, fc="white", ec=NAVY, lw=0.9, z=2)
        if labels and name:
            s = name
            if area:
                s += f"\n{w*h:.2f} m²".replace(".", ",")
            text(ax, x + w / 2, y + h / 2, s, size=8.5)
    for (x, y, w, h, kind) in openings:
        rect(ax, x, y, w, h, fc="white", ec="white", lw=0, z=3)
        if kind == "F":  # fenêtre : double trait
            if w > h:
                ax.plot([x, x + w], [y + h * 0.35, y + h * 0.35], color=BLUE, lw=0.9, zorder=4)
                ax.plot([x, x + w], [y + h * 0.65, y + h * 0.65], color=BLUE, lw=0.9, zorder=4)
                ax.plot([x, x], [y, y + h], color=NAVY, lw=0.9, zorder=4)
                ax.plot([x + w, x + w], [y, y + h], color=NAVY, lw=0.9, zorder=4)
            else:
                ax.plot([x + w * 0.35, x + w * 0.35], [y, y + h], color=BLUE, lw=0.9, zorder=4)
                ax.plot([x + w * 0.65, x + w * 0.65], [y, y + h], color=BLUE, lw=0.9, zorder=4)
                ax.plot([x, x + w], [y, y], color=NAVY, lw=0.9, zorder=4)
                ax.plot([x, x + w], [y + h, y + h], color=NAVY, lw=0.9, zorder=4)
        else:  # porte : trait fin
            if w > h:
                ax.plot([x, x], [y, y + h], color=NAVY, lw=0.9, zorder=4)
                ax.plot([x + w, x + w], [y, y + h], color=NAVY, lw=0.9, zorder=4)
            else:
                ax.plot([x, x + w], [y, y], color=NAVY, lw=0.9, zorder=4)
                ax.plot([x, x + w], [y + h, y + h], color=NAVY, lw=0.9, zorder=4)
    ax.set_xlim(X0 - 1.6, X0 + W + 1.6)
    ax.set_ylim(Y0 - 1.6, Y0 + H + 1.6)


def elevation(ax, L, H, openings, ground=True):
    """Wall elevation: openings = [(x, y, w, h, label)]."""
    rect(ax, 0, 0, L, H, fc=LIGHT, ec=NAVY, lw=1.3, hatch="", z=1)
    for (x, y, w, h, lab) in openings:
        rect(ax, x, y, w, h, fc="white", ec=NAVY, lw=1.1, z=2)
        text(ax, x + w / 2, y + h / 2, lab, size=8.5, bold=True)
    if ground:
        ax.plot([-0.5, L + 0.5], [0, 0], color="#6b4f2a", lw=2, zorder=3)
    ax.set_xlim(-1.2, L + 1.2)
    ax.set_ylim(-1.2, H + 1.0)
