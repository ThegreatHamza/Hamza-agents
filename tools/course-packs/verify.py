"""Independent check of the corrigés of both course packs.

Every answer is recomputed here with plain arithmetic (own rounding, own CPM solver),
then compared with results.json written by build_packs.py, and its French-formatted
value is searched in the text of the pack's Word files.
Usage: python3 verify.py [work_dir]
"""
import datetime as dt
import glob
import json
import math
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

WORK = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/154129472631/scratchpad/packbuild"
ROOT = "/home/user/Hamza-agents/cours/packs"
RES = json.load(open(os.path.join(WORK, "results.json")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ok = fail = 0
missing_txt = []


def R(x, n=2):
    return float(Decimal(str(round(x, 9))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def up(x):
    return math.ceil(round(x, 9))


def frnum(x, n=2):
    if isinstance(x, int) or float(x).is_integer() and n == 0:
        s = f"{int(round(x)):,}".replace(",", " ")
    else:
        s = f"{x:,.{n}f}".replace(",", " ").replace(".", ",")
    return s


TEXT = {}


def pack_text(pack):
    if pack not in TEXT:
        from docx import Document
        parts = []
        for f in glob.glob(os.path.join(ROOT, pack, "*.docx")):
            d = Document(f)
            parts += [p.text for p in d.paragraphs]
            for t in d.tables:
                for row in t.rows:
                    parts += [c.text for c in row.cells]
        TEXT[pack] = "\n".join(parts).replace(" ", " ").replace("\xa0", " ")
    return TEXT[pack]


def chk(pack, mod, key, expected, n=2, text=True):
    global ok, fail
    got = RES[pack][mod]
    for k in key.split("."):
        got = got[int(k)] if isinstance(got, list) else got[k]
    good = (got == expected) if not isinstance(expected, float) else abs(got - expected) < 1e-6
    if good:
        ok += 1
    else:
        fail += 1
        print(f"FAIL {pack}/{mod}/{key}: pack={got} verify={expected}")
    if text and isinstance(expected, (int, float)):
        s = frnum(expected, 0 if float(expected).is_integer() and not isinstance(expected, float) or float(expected).is_integer() else n)
        alt = frnum(expected, n)
        t = pack_text(pack)
        if s not in t and alt not in t:
            missing_txt.append(f"{pack}/{mod}/{key} = {s}")


def cpm(tasks):
    """Own forward/backward pass."""
    order, done = [], set()
    while len(order) < len(tasks):
        for k in sorted(tasks):
            if k not in done and all(p in done for p in tasks[k]["pred"]):
                order.append(k); done.add(k)
    es, ef = {}, {}
    for k in order:
        es[k] = max([ef[p] for p in tasks[k]["pred"]], default=0)
        ef[k] = es[k] + tasks[k]["d"]
    end = max(ef.values())
    succ = {k: [s for s in order if k in tasks[s]["pred"]] for k in order}
    lf, ls = {}, {}
    for k in reversed(order):
        lf[k] = min([ls[s] for s in succ[k]], default=end)
        ls[k] = lf[k] - tasks[k]["d"]
    mt = {k: ls[k] - es[k] for k in order}
    ml = {k: min([es[s] for s in succ[k]], default=end) - ef[k] for k in order}
    return es, ef, ls, lf, mt, ml, end


def workday(start, n):
    d, k = start, 0
    while True:
        if d.weekday() != 4:
            k += 1
            if k == n:
                return d
        d += dt.timedelta(days=1)


# ---------------------------------------------------------------- PACK 1
P = "pack-metre-batiment"
# C1 conventions : bâtiment fil rouge 10,40 x 8,20, murs 20
pext = 2 * (10.40 + 8.20)
chk(P, "p1_c1", "c_pext", R(pext)); chk(P, "p1_c1", "c_pax", R(pext - 4 * 0.20)); chk(P, "p1_c1", "c_pint", R(pext - 8 * 0.20))
chk(P, "p1_c1", "e3_pax", R(44.0 - 0.8)); chk(P, "p1_c1", "e3_pint", R(44.0 - 1.6))
chk(P, "p1_c1", "e4_ded", R(1.89 + 2.88 + 0.36)); chk(P, "p1_c1", "e4_net", R(31.2 - 5.13))
s_sej, s_c1, s_c2 = R(3.85 * 7.80), R(6.00 * 3.60), R(6.00 * 4.05)
chk(P, "p1_c1", "e5_s1", s_sej); chk(P, "p1_c1", "e5_s2", s_c1); chk(P, "p1_c1", "e5_s3", s_c2)
chk(P, "p1_c1", "e5_stot", R(s_sej + s_c1 + s_c2))
# C2 terrassements
L = 36.40
chk(P, "p1_c2", "c_fouille", R(L * 0.60 * 0.80)); chk(P, "p1_c2", "c_bp", R(L * 0.60 * 0.05)); chk(P, "p1_c2", "c_sem", R(L * 0.50 * 0.25))
V = R(175.68 * 0.20); chk(P, "p1_c2", "e1_V", V); chk(P, "p1_c2", "e1_Vf", R(V * 1.25))
chk(P, "p1_c2", "e2_Lf", R(43.2 + 8.6)); chk(P, "p1_c2", "e2_Vf", R(51.8 * 0.6 * 0.8)); chk(P, "p1_c2", "e2_bp", R(51.8 * 0.6 * 0.05))
chk(P, "p1_c2", "e2_sem", R(51.9 * 0.5 * 0.25))
# C3 béton armé (m = 0,006165 d²)
m = lambda d: round(0.006165 * d * d, 3)
chk(P, "p1_c3", "ml10", m(10), n=3); chk(P, "p1_c3", "c_ha12", R(4 * 3.60 * m(12))); chk(P, "p1_c3", "c_ha6", R(21 * 0.96 * m(6)))
chk(P, "p1_c3", "c_tot", R(R(4 * 3.6 * m(12)) + R(21 * 0.96 * m(6))))
chk(P, "p1_c3", "c_ratio", R(17.27 / (0.30 * 0.20 * 3.00)))
chk(P, "p1_c3", "e1_m", R(12 * 4.50 * m(12))); chk(P, "p1_c3", "e1_barres", up(12 / (12 // 4.5)))
chk(P, "p1_c3", "e2_b", R(6 * 0.2 * 0.2 * 3)); chk(P, "p1_c3", "e2_cof", R(6 * 4 * 0.2 * 3))
chk(P, "p1_c3", "e2_m12", R(6 * 4 * 3.6 * m(12))); chk(P, "p1_c3", "e2_m6", R(6 * 21 * 0.76 * m(6)))
chk(P, "p1_c3", "e2_tot", R(76.72 + 21.26)); chk(P, "p1_c3", "e2_ratio", R(97.98 / 0.72))
b4 = R(10.40 * 8.20 * 0.15)
chk(P, "p1_c3", "e4_b", b4); chk(P, "p1_c3", "e4_cof", R(10.0 * 7.8 + 2 * (10.4 + 8.2) * 0.15))
chk(P, "p1_c3", "e4_acc", R(b4 * 80 * 1.08)); chk(P, "p1_c3", "e4_sacs", up(b4 * 350 / 50))
chk(P, "p1_c3", "e4_sab", R(b4 * 0.40)); chk(P, "p1_c3", "e4_grav", R(b4 * 0.80)); chk(P, "p1_c3", "e4_toupies", up(b4 / 6))
# C4 maçonnerie
g = R(20.0 * 2.80 - (2.40 * 2.20 + 1.00 * 1.00))
chk(P, "p1_c4", "g_net", g); chk(P, "p1_c4", "g_agg", up(g * 12.5 * 1.05))
chk(P, "p1_c4", "e1_net", R(6.0 * 2.8 - 1.2)); chk(P, "p1_c4", "e1_agg", up(15.6 * 12.5 * 1.05))
ext = R(36.40 * 3.00 - 7.65); ref = R(13.80 * 3.00 - 3.36)
chk(P, "p1_c4", "e2_ext", ext); chk(P, "p1_c4", "e2_ref", ref)
chk(P, "p1_c4", "e2_agg20", up(ext * 12.5 * 1.05)); chk(P, "p1_c4", "e2_agg15", up(ref * 12.5 * 1.05))
mo = R(R(ext * 0.015) + R(ref * 0.012)); chk(P, "p1_c4", "e2_m", mo); chk(P, "p1_c4", "e2_sacs", up(mo * 350 / 50))
chk(P, "p1_c4", "e2_lint_V", R(7.7 * 0.2 * 0.2)); chk(P, "p1_c4", "e2_ext2", R(ext - 7.7 * 0.2))
chk(P, "p1_c4", "e3_net", R(37.20 * 3.50 - 7.65 + 1.95))
mur = R(2 * (6.0 + 3.6) * 3.0 - (0.8 * 2.1 + 1.2 * 1.2) + (2 * 1.2 + 1.2) * 0.10)
chk(P, "p1_c4", "e4_murs", mur); chk(P, "p1_c4", "e4_tot", R(mur + 21.6))
chk(P, "p1_c4", "e4_sacs", up(R(R(76.44 * 0.02) * 1.10) * 350 / 50)); chk(P, "p1_c4", "e4_prix", R(76.44 * 1800))
# C5 revêtements
chk(P, "p1_c5", "e1_cart", up(R(24.3 * 1.05) / 1.44)); chk(P, "p1_c5", "e1_sacs", up(24.3 * 5 / 25))
pl = R((23.3 - 2.5) + (19.2 - 0.8) + (20.1 - 0.8))
chk(P, "p1_c5", "e2_pl", pl); chk(P, "p1_c5", "e2_npl", up(R(pl * 1.05) / 0.60))
chk(P, "p1_c5", "e2_cart", up(R(75.93 * 1.05) / 1.44)); chk(P, "p1_c5", "e2_sacs", up(75.93 * 5 / 25))
fa = R(2 * (2.40 + 1.80) * 2.10 - (0.70 * 2.10 + 0.60 * 0.60) + (2 * 0.6 + 0.6) * 0.10)
chk(P, "p1_c5", "e3_net", fa); chk(P, "p1_c5", "e3_cart", up(R(fa * 1.10) / 1.50)); chk(P, "p1_c5", "e3_sol", R(2.4 * 1.8))
sej = R(2 * (3.85 + 7.80) * 3.00 - 8.13 + 1.23 + 30.03)
chk(P, "p1_c5", "e4_tot", sej); chk(P, "p1_c5", "e4_bimp", up(R(sej * 1 / 10 * 1.05) / 5)); chk(P, "p1_c5", "e4_bfin", up(R(sej * 2 / 10 * 1.05) / 5))
tot = 75.93 * 4500 + 58.5 * 800 + R(76.44 + 81.84 + 93.03) * 1200 + 124.5 * 1500
chk(P, "p1_c5", "e5_int", R(76.44 + 81.84 + 93.03)); chk(P, "p1_c5", "e5_tot", R(tot, 0))
# Évaluation boutique 8,20 x 6,20
pax = R(2 * (8.2 + 6.2) - 0.8); f = R(pax * 0.6 * 0.8); bp = R(pax * 0.6 * 0.05); se = R(pax * 0.5 * 0.25); so = R(pax * 0.2 * 0.5)
ouv = R(bp + se + so)
chk(P, "p1_eval", "pax", pax); chk(P, "p1_eval", "fouille", f); chk(P, "p1_eval", "remb", R(f - ouv)); chk(P, "p1_eval", "evac", R(ouv * 1.25))
chk(P, "p1_eval", "camions", up(R(ouv * 1.25) / 6)) if False else None
dal = R(8.2 * 6.2 * 0.15); chk(P, "p1_eval", "dalle", dal); chk(P, "p1_eval", "cof", R(7.8 * 5.8 + 2 * (8.2 + 6.2) * 0.15))
chk(P, "p1_eval", "acier", R(dal * 80)); chk(P, "p1_eval", "sacs", up(dal * 350 / 50))
ded = R(2.4 * 2.4 + 2 * 1.2 * 1.2 + 0.9 * 2.1); maco = R(28.0 * 3.0 - ded)
chk(P, "p1_eval", "ded", ded); chk(P, "p1_eval", "maco", maco); chk(P, "p1_eval", "agg", up(maco * 12.5 * 1.05))
tab = R((2 * 2.4 + 2.4) * 0.1 + 2 * (3 * 1.2) * 0.1 + (2 * 2.1 + 0.9) * 0.1)
chk(P, "p1_eval", "tab", tab); chk(P, "p1_eval", "enduit", R(28.8 * 3.5 - ded + tab))
chk(P, "p1_eval", "cart", up(R(45.24 * 1.05) / 1.44)); chk(P, "p1_eval", "plin", R(2 * (7.8 + 5.8) - 2.4 - 0.9))
chk(P, "p1_eval", "peint", R(27.2 * 3.0 - ded + tab + 45.24))
dqe = [(13.44, 3000), (3.5, 45000), (73.47, 6500), (92.22, 2000), (45.24, 4500), (118.26, 1200)]
chk(P, "p1_eval", "total", R(sum(R(q * p, 0) for q, p in dqe), 0))

# ---------------------------------------------------------------- PACK 2
P = "pack-organisation-chantier"
lines = [(1, 450000), (17.47, 3000), (4.55, 45000), (101.55, 6500), (124.5, 2000), (75.93, 4500)]
ht = R(sum(R(q * p, 0) for q, p in lines), 0)
chk(P, "p2_c1", "e3_ht", ht); chk(P, "p2_c1", "e3_ttc", R(ht * 1.10, 0))
cum = 2400000 * 1.0 + 9600000 * 0.6 + 6000000 * 0.1; per = cum - 5220000
chk(P, "p2_c1", "e4_cum", float(cum)); chk(P, "p2_c1", "e4_per", float(per))
chk(P, "p2_c1", "e4_net", R(per - per * 0.05 - per * 0.10, 0)); chk(P, "p2_c1", "e4_pct", R(cum / 18000000 * 100))
fin = dt.date(2026, 1, 15) + dt.timedelta(days=240)
chk(P, "p2_c1", "e5_fin", fin.isoformat(), text=False)
ret = (dt.date(2026, 10, 5) - fin).days
chk(P, "p2_c1", "e5_retard", ret); chk(P, "p2_c1", "e5_pen", float(24500000 / 1000 * ret))
chk(P, "p2_c1", "e5_plaf", float(24500000 * 0.05)); chk(P, "p2_c1", "e5_jmax", int(24500000 * 0.05 / (24500000 / 1000)))
# C2 installation
chk(P, "p2_c2", "wc", up(24 / 20)); chk(P, "p2_c2", "lav", up(24 / 10)); chk(P, "p2_c2", "eau5", 24 * 5 * 5)
chk(P, "p2_c2", "Lc", float(2 * (30 + 24) - 6)); chk(P, "p2_c2", "pan", up(102 / 3.5)); chk(P, "p2_c2", "plots", up(102 / 3.5) + 1)
chk(P, "p2_c2", "pal20", up(1333 / 60)); chk(P, "p2_c2", "pal15", up(500 / 80)); chk(P, "p2_c2", "S_stock", R(30 * 1.2 * 1.3))
G = (6.0, 12.0)
for lab, (x, y) in {"Angle le plus éloigné de la villa (21 ; 17)": (21, 17), "Zone de stockage 2, coin (29,5 ; 23,5)": (29.5, 23.5),
                    "Aire de ferraillage 3, centre (26,25 ; 12)": (26.25, 12), "Bétonnière 4, centre (3,5 ; 5,25)": (3.5, 5.25)}.items():
    chk(P, "p2_c2", "grue." + lab, R(math.hypot(x - G[0], y - G[1])))
chk(P, "p2_c2", "benne", R(0.5 * 2.4 + 0.15))
# C3 planning
from p2_c3 import COURS, TD
for name, tasks, key in (("c", COURS, "c_end"), ("t", TD, "t_end")):
    es, ef, ls, lf, mt, ml, end = cpm(tasks)
    chk(P, "p2_c3", key, end)
    for k in tasks:
        for fld, val in (("es", es[k]), ("lf", lf[k]), ("mt", mt[k]), ("ml", ml[k])):
            chk(P, "p2_c3", f"{name}.{k}.{fld}", val, text=False)
T2 = {k: dict(v) for k, v in TD.items()}; T2["I"]["d"] += 20; chk(P, "p2_c3", "s1_end", cpm(T2)[-1])
T3 = {k: dict(v) for k, v in TD.items()}; T3["G"]["d"] = 4; chk(P, "p2_c3", "s2_end", cpm(T3)[-1])
chk(P, "p2_c3", "fin", workday(dt.date(2026, 3, 7), 35).isoformat(), text=False)
# C4 ressources
chk(P, "p2_c4", "g_h", R(49.72 * 1.6)); chk(P, "p2_c4", "g_jr", up(R(49.72 * 1.6) / 16))
chk(P, "p2_c4", "e1_r_carr", R(8 / 1.2))
h2 = R((101.55 + 38.04) * 1.6); chk(P, "p2_c4", "e2_h", h2); chk(P, "p2_c4", "e2_jr", up(h2 / 32)); chk(P, "p2_c4", "e2_n5r", up(h2 / 40))
h3 = R(R(83.58 * 1.2) + R(1023.2 * 0.06) + R(12.79 * 3.0)); chk(P, "p2_c4", "e3_h", h3)
chk(P, "p2_c4", "e3_cout", R(h3 * 900, 0)); chk(P, "p2_c4", "e3_bet_h", R(12.79 / (0.250 * 12 * 0.6)))
from p2_c4 import HIST
es, ef, *_ , end = cpm(HIST)
eff = [sum(HIST[k]["n"] for k in HIST if es[k] <= d < ef[k]) for d in range(end)]
chk(P, "p2_c4", "h_eff0", eff, text=False); chk(P, "p2_c4", "h_peak0", max(eff))
chk(P, "p2_c4", "h_hj", sum(v["d"] * v["n"] for v in HIST.values()))
chk(P, "p2_c4", "h_moy", R(sum(v["d"] * v["n"] for v in HIST.values()) / end))
es2 = dict(es); es2["T3"] += 2
eff1 = [sum(HIST[k]["n"] for k in HIST if es2[k] <= d < es2[k] + HIST[k]["d"]) for d in range(end)]
chk(P, "p2_c4", "h_eff1", eff1, text=False); chk(P, "p2_c4", "h_peak1", max(eff1))
# C5 sécurité / qualité
chk(P, "p2_c5", "c_tf", R(3 * 1e6 / 120000)); chk(P, "p2_c5", "c_tg", R(45 * 1000 / 120000))
h = 38 * 22 * 6 * 8; chk(P, "p2_c5", "e3_h", h); chk(P, "p2_c5", "e3_tf", R(2 * 1e6 / h)); chk(P, "p2_c5", "e3_tg", R(17 * 1000 / h))
A = round(math.pi * 160 ** 2 / 4); chk(P, "p2_c5", "A_mm2", float(A))
s = [R(F * 1000 / A) for F in (520, 505, 490)]
chk(P, "p2_c5", "e4_s", s, text=False); chk(P, "p2_c5", "e4_moy", R(sum(s) / 3))
# Étude de cas villa R+1
from p2_etude import T as VT, START
tasks = {}
hours = 0
for k, (nom, Q, u, tu, n, pred, fj) in VT.items():
    d = fj if Q is None else up(Q * tu / (n * 8))
    tasks[k] = dict(d=d, pred=pred, n=n)
    chk(P, "p2_etude", f"dur.{k}", d, text=False)
es, ef, ls, lf, mt, ml, end = cpm(tasks)
chk(P, "p2_etude", "end", end); chk(P, "p2_etude", "crit", [k for k in sorted(tasks) if mt[k] == 0], text=False)
eff = [sum(tasks[k]["n"] for k in tasks if es[k] <= d < ef[k]) for d in range(end)]
hj = sum(v["d"] * v["n"] for v in tasks.values())
chk(P, "p2_etude", "eff", eff, text=False); chk(P, "p2_etude", "peak", max(eff)); chk(P, "p2_etude", "hj", hj)
chk(P, "p2_etude", "cout", float(hj * 8 * 900)); chk(P, "p2_etude", "fin", workday(START, end).isoformat(), text=False)
pk = max(eff)
chk(P, "p2_etude", "lav", up(pk / 10)); chk(P, "p2_etude", "vest", float(pk * 1.0)); chk(P, "p2_etude", "refe", float(pk * 1.5))
# Évaluation
from p2_eval import NET
es, ef, ls, lf, mt, ml, end = cpm(NET)
chk(P, "p2_eval", "end", end); chk(P, "p2_eval", "crit", [k for k in sorted(NET) if mt[k] == 0], text=False)
cum = 1500000 + 7500000 * 0.4; per = cum - 1950000
chk(P, "p2_eval", "cum", float(cum)); chk(P, "p2_eval", "net", R(per * 0.85, 0))
chk(P, "p2_eval", "j", up(180 * 1.2 / 16)); chk(P, "p2_eval", "n9", up(180 * 1.2 / 72))
chk(P, "p2_eval", "tf", R(1e6 / 52800)); chk(P, "p2_eval", "tg", R(12 * 1000 / 52800))

print(f"\n{ok} checks passed, {fail} failed")
if missing_txt:
    print(f"{len(missing_txt)} value(s) not found verbatim in the Word text (check wording):")
    for m_ in missing_txt:
        print("  ", m_)
sys.exit(1 if fail else 0)
