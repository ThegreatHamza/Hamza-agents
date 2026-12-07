# -*- coding: utf-8 -*-
"""Planning tools: forward/backward pass (méthode des potentiels), drawing of network, Gantt, histogram."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import figs as F


def solve(tasks):
    """tasks: dict code -> dict(d=durée, pred=[codes], ...). Returns dict with es, ef, ls, lf, mt, ml, level."""
    order, done = [], set()
    while len(order) < len(tasks):
        for k, t in tasks.items():
            if k not in done and all(p in done for p in t["pred"]):
                order.append(k); done.add(k)
    res = {k: {} for k in tasks}
    for k in order:
        t = tasks[k]
        es = max([res[p]["ef"] for p in t["pred"]], default=0)
        res[k]["es"] = es; res[k]["ef"] = es + t["d"]
        res[k]["level"] = max([res[p]["level"] + 1 for p in t["pred"]], default=0)
    end = max(r["ef"] for r in res.values())
    succ = {k: [s for s in tasks if k in tasks[s]["pred"]] for k in tasks}
    for k in reversed(order):
        lf = min([res[s]["ls"] for s in succ[k]], default=end)
        res[k]["lf"] = lf; res[k]["ls"] = lf - tasks[k]["d"]
    for k in tasks:
        res[k]["mt"] = res[k]["ls"] - res[k]["es"]
        res[k]["ml"] = min([res[s]["es"] for s in succ[k]], default=end) - res[k]["ef"]
    return res, end, order, succ


def draw_network(tasks, res, path, names=True, show_dates=True, w=9.5, h=4.8, rows=None):
    levels = {}
    for k in tasks:
        levels.setdefault(res[k]["level"], []).append(k)
    nlev = max(levels) + 1
    fig, ax = plt.subplots(figsize=(w, h))
    ax.axis("off")
    bw, bh = 1.5, 1.05
    pos = {}
    maxn = max(len(v) for v in levels.values())
    for L, ks in levels.items():
        for i, k in enumerate(ks):
            y = ((len(ks) - 1) / 2 - i) * 1.7
            if rows and k in rows:
                y = rows[k] * 1.7
            pos[k] = (L * 2.25, y)
    succ = {k: [s for s in tasks if k in tasks[s]["pred"]] for k in tasks}
    for k in tasks:
        for s in succ[k]:
            x1, y1 = pos[k]; x2, y2 = pos[s]
            crit = show_dates and res[k]["mt"] == 0 and res[s]["mt"] == 0 and res[k]["ef"] == res[s]["es"]
            ax.annotate("", xy=(x2 - bw / 2, y2), xytext=(x1 + bw / 2, y1),
                        arrowprops=dict(arrowstyle="-|>", color=F.RED if crit else "#555", lw=1.6 if crit else 0.9,
                                        mutation_scale=9), zorder=1)
    for k, (x, y) in pos.items():
        crit = show_dates and res[k]["mt"] == 0
        ec = F.RED if crit else F.NAVY
        ax.add_patch(FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc="#FDE8E8" if crit else "white", ec=ec, lw=1.4 if crit else 1.0, zorder=3))
        ax.plot([x - bw / 2, x + bw / 2], [y + bh / 6, y + bh / 6], color=ec, lw=0.6, zorder=4)
        ax.plot([x - bw / 2, x + bw / 2], [y - bh / 6, y - bh / 6], color=ec, lw=0.6, zorder=4)
        t = tasks[k]
        lab = f"{k}  ({t['d']} j)"
        ax.text(x, y, lab, ha="center", va="center", fontsize=8.5, fontweight="bold", color=ec, zorder=5)
        if show_dates:
            r = res[k]
            ax.text(x - bw / 2 + 0.1, y + bh / 3, str(r["es"]), ha="left", va="center", fontsize=7.5, zorder=5)
            ax.text(x + bw / 2 - 0.1, y + bh / 3, str(r["ef"]), ha="right", va="center", fontsize=7.5, zorder=5)
            ax.text(x, y + bh / 3, "tôt", ha="center", va="center", fontsize=6, color="#888", zorder=5)
            ax.text(x - bw / 2 + 0.1, y - bh / 3, str(r["ls"]), ha="left", va="center", fontsize=7.5, zorder=5)
            ax.text(x + bw / 2 - 0.1, y - bh / 3, str(r["lf"]), ha="right", va="center", fontsize=7.5, zorder=5)
            ax.text(x, y - bh / 3, f"MT {r['mt']}", ha="center", va="center", fontsize=6.5, color="#555", zorder=5)
        else:
            ax.text(x, y + bh / 3, "…    …", ha="center", va="center", fontsize=7, color="#aaa", zorder=5)
            ax.text(x, y - bh / 3, "…    …", ha="center", va="center", fontsize=7, color="#aaa", zorder=5)
    xs = [p[0] for p in pos.values()]; ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - 1.0, max(xs) + 1.0); ax.set_ylim(min(ys) - 1.0, max(ys) + 1.0)
    ax.set_aspect("equal")
    return F.save(fig, path)


def draw_legend_box(path):
    fig, ax = plt.subplots(figsize=(3.6, 1.6)); ax.axis("off")
    bw, bh = 1.5, 1.05; x, y = 0, 0
    ax.add_patch(FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="white", ec=F.NAVY, lw=1.0))
    ax.plot([x - bw / 2, x + bw / 2], [y + bh / 6] * 2, color=F.NAVY, lw=0.6)
    ax.plot([x - bw / 2, x + bw / 2], [y - bh / 6] * 2, color=F.NAVY, lw=0.6)
    ax.text(x, y, "Tâche (durée)", ha="center", va="center", fontsize=8, fontweight="bold", color=F.NAVY)
    ax.text(x - 0.65, y + bh / 3, "DTO", fontsize=7, va="center"); ax.text(x + 0.65, y + bh / 3, "FTO", fontsize=7, va="center", ha="right")
    ax.text(x - 0.65, y - bh / 3, "DTA", fontsize=7, va="center"); ax.text(x + 0.65, y - bh / 3, "FTA", fontsize=7, va="center", ha="right")
    ax.text(x, y - bh / 3, "MT", fontsize=6.5, va="center", ha="center", color="#555")
    ax.text(1.0, 0.25, "DTO / FTO : début / fin au plus tôt", fontsize=7.5, va="center")
    ax.text(1.0, 0.0, "DTA / FTA : début / fin au plus tard", fontsize=7.5, va="center")
    ax.text(1.0, -0.25, "MT : marge totale — rouge = critique", fontsize=7.5, va="center")
    ax.set_xlim(-0.9, 4.2); ax.set_ylim(-0.7, 0.7); ax.set_aspect("equal")
    return F.save(fig, path)


def draw_gantt(tasks, res, end, path, labels=None, show_margin=True, w=9.5, row_h=0.32, unit="jours ouvrés"):
    ks = sorted(tasks, key=lambda k: (res[k]["es"], k))
    ks = list(tasks)  # keep given order
    fig, ax = plt.subplots(figsize=(w, 0.9 + row_h * len(ks)))
    for i, k in enumerate(ks):
        r = res[k]; y = len(ks) - 1 - i
        crit = r["mt"] == 0
        ax.add_patch(Rectangle((r["es"], y - 0.3), tasks[k]["d"], 0.6, fc=F.RED if crit else F.BLUE, ec="none"))
        if show_margin and r["mt"] > 0:
            ax.add_patch(Rectangle((r["ef"], y - 0.12), r["mt"], 0.24, fc="none", ec="#888", ls="--", lw=0.8))
        lab = labels[k] if labels else k
        ax.text(-0.5, y, lab, ha="right", va="center", fontsize=8)
    ax.set_xlim(0, end + 1); ax.set_ylim(-0.8, len(ks) - 0.2)
    ax.set_yticks([])
    step = 1 if end <= 30 else 5
    ax.set_xticks(range(0, end + 2, step))
    ax.tick_params(axis="x", labelsize=7.5)
    ax.grid(axis="x", color="#ddd", lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel(f"Temps ({unit}) — rouge : tâches critiques ; pointillés : marge totale", fontsize=8)
    return F.save(fig, path)


def histogram(tasks, res, end, path, shift=None, w=9.5, h=2.6, title=None):
    shift = shift or {}
    eff = [0] * end
    for k, t in tasks.items():
        s = res[k]["es"] + shift.get(k, 0)
        for dday in range(s, s + t["d"]):
            if dday < end:
                eff[dday] += t.get("n", 0)
    fig, ax = plt.subplots(figsize=(w, h))
    ax.bar([i + 0.5 for i in range(end)], eff, width=0.9, color=F.BLUE)
    ax.set_xlim(0, end); ax.set_ylabel("Effectif", fontsize=8)
    ax.set_xticks(range(0, end + 1, 1 if end <= 30 else 5)); ax.tick_params(labelsize=7.5)
    ax.grid(axis="y", color="#ddd"); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("Jours", fontsize=8)
    if title:
        ax.set_title(title, fontsize=9)
    F.save(fig, path)
    return eff
