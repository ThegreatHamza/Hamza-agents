# -*- coding: utf-8 -*-
"""Build both course packs: docx + xlsx + cover PNG + guide/sommaire + combined PDF + zip.
Usage: python3 build_packs.py [repo_root]"""
import os, sys, json, glob, shutil, subprocess, zipfile, datetime as dt
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader, PdfWriter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p1_c1, p1_c2, p1_c3, p1_c4, p1_c5, p1_eval, p1_xlsx
import p2_c1, p2_c2, p2_c3, p2_c4, p2_c5, p2_etude, p2_eval
from common import d1, d2
from lib import BRAND

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("PACK_WORK", "/tmp/claude-0/s/154129472631/scratchpad/packbuild")

PACKS = {
    "pack-metre-batiment": dict(
        title="Métré du bâtiment", sub="De zéro à l'avant-métré", maker=d1,
        modules=[p1_c1, p1_c2, p1_c3, p1_c4, p1_c5, p1_eval],
        lines=["5 cours + 5 fiches de synthèse", "5 TD (22 exercices progressifs)", "5 corrigés détaillés",
               "1 évaluation finale + corrigé", "Feuille de métré Excel avec formules"],
        color=(31, 58, 95), accent=(224, 168, 0)),
    "pack-organisation-chantier": dict(
        title="Organisation de chantier", sub="Acteurs, PIC, planning, ressources, sécurité", maker=d2,
        modules=[p2_c1, p2_c2, p2_c3, p2_c4, p2_c5, p2_etude, p2_eval],
        lines=["5 cours + 5 fiches de synthèse", "5 TD (21 exercices progressifs)", "5 corrigés détaillés",
               "Étude de cas complète : villa R+1", "1 évaluation + corrigé"],
        color=(23, 74, 68), accent=(224, 168, 0)),
}


def font(bold, size):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size)


def to_pdf(docx, outdir):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", outdir, docx],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return os.path.join(outdir, os.path.splitext(os.path.basename(docx))[0] + ".pdf")


def thumbs(pdf, prefix, pages):
    out = []
    for p in pages:
        subprocess.run(["pdftoppm", "-png", "-r", "45", "-f", str(p), "-l", str(p), pdf, prefix], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cands = sorted(glob.glob(prefix + "*.png"))
        out.append(cands[-1])
    return out


def cover(slug, cfg, page_imgs, path):
    W, H = 1600, 1200
    im = Image.new("RGB", (W, H), cfg["color"])
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 14], fill=cfg["accent"])
    dr.text((80, 70), "PACK DE COURS — BAC PRO / BTS BÂTIMENT", font=font(True, 34), fill=cfg["accent"])
    dr.text((80, 130), cfg["title"], font=font(True, 92), fill="white")
    dr.text((84, 250), cfg["sub"], font=font(False, 40), fill=(220, 228, 238))
    y = 360
    for ln in cfg["lines"]:
        dr.ellipse([88, y + 14, 104, y + 30], fill=cfg["accent"])
        dr.text((124, y), ln, font=font(False, 36), fill="white")
        y += 62
    dr.text((84, y + 30), "Word modifiable + PDF prêt à imprimer", font=font(True, 34), fill=cfg["accent"])
    dr.text((84, H - 90), f"{BRAND} — en français — v1", font=font(False, 30), fill=(200, 210, 225))
    # page mockups
    x0, y0 = 900, 380
    for i, p in enumerate(page_imgs[:3]):
        pg = Image.open(p).convert("RGB")
        pg = pg.resize((360, int(360 * pg.height / pg.width)))
        sh = Image.new("RGB", pg.size, (0, 0, 0))
        ox, oy = x0 + i * 120, y0 + i * 70
        im.paste(Image.blend(sh, Image.new("RGB", pg.size, cfg["color"]), 0.6), (ox + 12, oy + 12))
        im.paste(pg, (ox, oy))
    im.save(path)
    return path


def guide(slug, cfg, entries, outdir, cover_png, start_pages=None):
    d = cfg["maker"]("GUIDE", f"Pack {cfg['title']}", "Guide d'utilisation, sommaire et licence", f"Pack {cfg['title']} — Guide")
    d.fig(cover_png, 15)
    d.h1("Contenu du pack", number=False)
    rows = []
    for i, (name, label) in enumerate(entries):
        rows.append([label, name, str(start_pages[i]) if start_pages else "…"])
    d.table(["Document", "Fichier Word", "Page du PDF complet"], rows, [7.6, 7.4, 2.4], size=8.5, align="llc")
    if slug == "pack-metre-batiment":
        d.p("Plus le fichier Excel **P1-07_Feuille_de_metre.xlsx** : feuille de métré, récapitulatif et DQE automatiques, "
            "nomenclature d'aciers, calculateurs de matériaux.")
    d.h1("Comment utiliser ce pack", number=False)
    d.bullets(["**Enseignant / formateur** : chaque cours tient en 1 à 2 séances. Projeter ou distribuer le cours, faire le TD en "
               "classe, distribuer le corrigé ensuite. Les fichiers Word sont modifiables : changez l'en-tête, les valeurs, les prix.",
               "**Élève / apprenant** : lire le cours, faire le TD seul, puis comparer avec le corrigé étape par étape. "
               "Relire la fiche de synthèse avant l'évaluation.",
               "Les exercices utilisent des situations d'Afrique francophone (prix en DJF à titre d'exemple : remplacez-les par "
               "votre monnaie et vos prix locaux, la méthode reste la même).",
               "Toutes les valeurs (ratios, rendements, prix) sont **indicatives et pédagogiques**. Sur un vrai chantier, suivre le "
               "CCTP, les normes et la réglementation du pays, et faire vérifier les calculs par une personne qualifiée."])
    d.h1("Licence d'utilisation", number=False)
    d.bullets(["**Version élève / individuelle** : usage personnel uniquement. Ne pas partager, revendre ni publier les fichiers.",
               "**Licence enseignant / établissement** : impression et distribution autorisées aux élèves de l'acheteur, "
               "dans son établissement, sans limite de nombre d'élèves. Pas de revente, pas de mise en ligne publique.",
               "Contenu original. © " + str(dt.date.today().year) + f" {BRAND}. Tous droits réservés."])
    name = f"00_Guide_et_sommaire_{slug}.docx"
    return d.save(os.path.join(outdir, name))


LABELS = {
    "Cours": "Cours", "TD": "TD", "Corrige": "Corrigé", "Evaluation": "Évaluation", "Etude": "Étude de cas",
}


def label_of(fn):
    base = os.path.splitext(fn)[0]
    parts = base.split("_", 1)
    kind = parts[1].split("_")[0]
    rest = parts[1][len(kind) + 1:].replace("_", " ")
    if kind == "Corrige" and rest.startswith("TD "):
        return f"{parts[0]} — Corrigé du TD : {rest[3:]}"
    if kind == "Corrige":
        return f"{parts[0]} — Corrigé : {rest}"
    if kind == "Evaluation":
        return f"{parts[0]} — Évaluation {rest}".strip()
    if kind == "Etude":
        return f"{parts[0]} — Étude de cas : {rest.replace('de cas ', '')}"
    return f"{parts[0]} — {LABELS.get(kind, kind)} : {rest}"


def build_pack(slug, cfg):
    outdir = os.path.join(ROOT, "cours", "packs", slug)
    if os.path.isdir(outdir):
        shutil.rmtree(outdir)
    os.makedirs(outdir)
    work = os.path.join(WORK, slug); shutil.rmtree(work, ignore_errors=True)
    fd = os.path.join(work, "fig"); pdfd = os.path.join(work, "pdf"); os.makedirs(fd); os.makedirs(pdfd)
    docs, results = [], {}
    for m in cfg["modules"]:
        files, R = m.build(outdir, fd)
        docs += files
        results[m.__name__] = R
    extra = []
    if slug == "pack-metre-batiment":
        x = p1_xlsx.build(os.path.join(outdir, "P1-07_Feuille_de_metre.xlsx"))
        # store computed values in the file (phone previewers do not recalculate)
        rc = glob.glob("/root/.claude/skills/synced/*/xlsx/scripts/recalc.py")
        if rc:
            out = subprocess.run([sys.executable, rc[0], x, "90"], capture_output=True, text=True).stdout
            print("xlsx recalc:", " ".join(out.split())[:160])
        extra.append(x)
    # PDFs
    pdfs = [to_pdf(dx, pdfd) for dx in docs]
    pages = [len(PdfReader(p).pages) for p in pdfs]
    # cover
    t = thumbs(pdfs[0], os.path.join(work, "th1"), [1]) + thumbs(pdfs[1], os.path.join(work, "th2"), [2]) + \
        thumbs(pdfs[2], os.path.join(work, "th3"), [1])
    cov = cover(slug, cfg, t, os.path.join(outdir, f"{slug}-cover.png"))
    entries = [(os.path.basename(p), label_of(os.path.basename(p))) for p in docs]
    g = guide(slug, cfg, entries, outdir, cov)
    gp = to_pdf(g, pdfd); gn = len(PdfReader(gp).pages)
    starts, s = [], gn + 1
    for n in pages:
        starts.append(s); s += n
    g = guide(slug, cfg, entries, outdir, cov, starts)
    gp = to_pdf(g, pdfd)
    assert len(PdfReader(gp).pages) == gn, "guide page count changed"
    # merge with bookmarks
    w = PdfWriter()
    w.append(gp, outline_item="Guide d'utilisation et sommaire")
    for p, (_, lab) in zip(pdfs, entries):
        w.append(p, outline_item=lab)
    w.add_metadata({"/Title": f"Pack {cfg['title']} — {BRAND}", "/Author": BRAND})
    full = os.path.join(outdir, f"{slug}-v1-complet.pdf")
    with open(full, "wb") as fh:
        w.write(fh)
    # zip
    zp = os.path.join(outdir, f"{slug}-v1.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(full, f"{slug}-v1/{os.path.basename(full)}")
        for f in [g] + docs + extra:
            z.write(f, f"{slug}-v1/Word/{os.path.basename(f)}" if f.endswith(".docx") else f"{slug}-v1/{os.path.basename(f)}")
    total = sum(pages) + gn
    # Payhip listing (seller document, not inside the zip)
    lst = os.path.join(HERE, "listings", f"{slug}.md")
    if os.path.exists(lst):
        shutil.copy(lst, os.path.join(outdir, "listing.md"))
    return dict(outdir=outdir, docs=[g] + docs, extra=extra, pdf=full, zip=zp, cover=cov, pages=total,
                per_doc=dict(zip([os.path.basename(x) for x in docs], pages)), results=results, pdfdir=pdfd)


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (dt.date,)):
        return o.isoformat()
    return o


if __name__ == "__main__":
    summary = {}
    for slug, cfg in PACKS.items():
        info = build_pack(slug, cfg)
        summary[slug] = info
        print(slug, "pages:", info["pages"], "docs:", len(info["docs"]), "pdf:", info["pdf"])
    with open(os.path.join(WORK, "results.json"), "w") as fh:
        json.dump(jsonable({k: v["results"] for k, v in summary.items()}), fh, ensure_ascii=False, indent=1)
    with open(os.path.join(WORK, "summary.json"), "w") as fh:
        json.dump(jsonable({k: {kk: vv for kk, vv in v.items() if kk != "results"} for k, v in summary.items()}), fh,
                  ensure_ascii=False, indent=1)
