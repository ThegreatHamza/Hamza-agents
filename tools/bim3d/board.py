# -*- coding: utf-8 -*-
"""A3 landscape presentation board ("planche d'ambiance") from the renders + scene_meta.json.

Usage: python tools/bim3d/board.py livrables/<code>/3d [--titre "Maison R+1 — Balbala"]
Writes <dir>/Planche_<code>.png and .pdf (A3 paysage, ~200 dpi).
"""
import argparse
import glob
import json
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 3308, 2339  # A3 landscape at 200 dpi
M = 70
INK = (38, 38, 40)
MUTED = (120, 116, 108)
SAND = (201, 165, 122)
PAPER = (250, 248, 244)

FONT_DIRS = ["/usr/share/fonts/truetype/google-fonts", "/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/dejavu",
             "/usr/share/fonts", "/Library/Fonts", "C:/Windows/Fonts"]


def font(size, bold=False):
    names = (["Montserrat-SemiBold.ttf", "Montserrat-Bold.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["Montserrat-Regular.ttf", "Lato-Regular.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"])
    for n in names:
        for d in FONT_DIRS:
            hits = glob.glob(os.path.join(d, "**", n), recursive=True)
            if hits:
                return ImageFont.truetype(hits[0], size)
    return ImageFont.load_default()


def fit(im, w, h):
    """Cover-crop an image into w x h."""
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 0.5), int(im.height * r + 0.5)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--titre", default=None)
    ap.add_argument("--sous-titre", default=None)
    a = ap.parse_args()
    meta = json.load(open(os.path.join(a.dir, "scene_meta.json"), encoding="utf-8"))
    code = meta["code"]
    rd = os.path.join(a.dir, "rendus")

    def img(name):
        for ext in (".png", ".jpg"):
            p = os.path.join(rd, name + ext)
            if os.path.exists(p):
                return Image.open(p).convert("RGB")
        return None

    board = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(board)
    title = a.titre or code.replace("_", " ").upper()
    d.text((M, M - 8), title, font=font(74, True), fill=INK)
    sub = a.sous_titre or f"Perspectives d'ambiance — style « {meta['label'].split(' — ')[0]} »"
    d.text((M, M + 86), sub, font=font(38), fill=MUTED)
    d.rectangle((M, M + 150, W - M, M + 154), fill=SAND)

    top = M + 185
    side_w = 760
    main_w = W - 2 * M - side_w - 40
    main_h = int(main_w * 9 / 16)
    hero = img("hero")
    if hero:
        board.paste(fit(hero, main_w, main_h), (M, top))
    small_y = top + main_h + 30
    small_w = (main_w - 30) // 2
    small_h = H - M - 90 - small_y
    for i, nm in enumerate(["entree", "aerienne"]):
        im = img(nm) or img(["droite", "frontale"][i])
        if im:
            board.paste(fit(im, small_w, small_h), (M + i * (small_w + 30), small_y))
    # side column: second view + palette + plants
    sx = M + main_w + 40
    y = top
    alt = img("droite") or img("frontale")
    if alt:
        hh = int(side_w * 9 / 16)
        board.paste(fit(alt, side_w, hh), (sx, y))
        y += hh + 40
    d.text((sx, y), "PALETTE DES FINITIONS", font=font(34, True), fill=INK)
    y += 56
    order = ["peinture_facade", "peinture_accent", "peinture_bandeau", "encadrement", "soubassement", "menuiserie",
             "porte_entree", "ferronnerie", "claustra", "pavage", "dallage_terrasse"]
    mats = meta["materials"]
    f_name, f_ref = font(25, True), font(22)
    for k in order:
        if k not in mats:
            continue
        m = mats[k]
        hx = m["hex"]
        rgb = tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))
        d.rounded_rectangle((sx, y, sx + 74, y + 54), radius=8, fill=rgb, outline=(200, 196, 188), width=2)
        d.text((sx + 92, y - 2), m["name"], font=f_name, fill=INK)
        ral = m.get("ral", "-")
        d.text((sx + 92, y + 28), (f"{ral}   ·   " if ral and ral != "-" else "") + hx.upper(), font=f_ref, fill=MUTED)
        y += 70
        if y > H - 520:
            break
    y += 16
    d.text((sx, y), "PALETTE VÉGÉTALE", font=font(34, True), fill=INK)
    y += 54
    seen = []
    for v in meta["vegetation"]:
        if v["species"] not in seen:
            seen.append(v["species"])
    species = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles.json"), encoding="utf-8"))["_species"]
    for sp in seen:
        info = species.get(sp, {})
        col = tuple(int((info.get("flower") or info.get("leaf", "#5A7A3A"))[i:i + 2], 16) for i in (1, 3, 5))
        d.ellipse((sx, y + 6, sx + 26, y + 32), fill=col)
        d.text((sx + 42, y), info.get("label", sp), font=font(25), fill=INK)
        y += 42
        if y > H - 140:
            break
    note = ("Images d'ambiance non contractuelles — avant-projet. Teintes RAL indicatives à valider sur échantillon. "
            "Structure et dimensions à vérifier par un ingénieur qualifié avant exécution.")
    d.text((M, H - M - 36), note, font=font(24), fill=MUTED)
    d.text((W - M - 760, H - M - 36), "Hamza Mohamed — Ingénieur génie civil, Djibouti", font=font(24, True), fill=INK)
    png = os.path.join(a.dir, f"Planche_{code}.png")
    board.save(png, optimize=True)
    board.save(os.path.join(a.dir, f"Planche_{code}.pdf"), resolution=200)
    print("board:", png)


if __name__ == "__main__":
    main()
