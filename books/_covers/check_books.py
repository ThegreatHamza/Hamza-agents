#!/usr/bin/env python3
"""Pre-flight check: trim size, page count, embedded fonts, cover dimensions vs page count."""
import os, subprocess
from pypdf import PdfReader
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = {"lexique-btp-4-langues": (6.0, 9.0), "cahier-exercices-metre": (8.5, 11.0)}
ok = True
for slug, (W, H) in SPEC.items():
    d = os.path.join(ROOT, slug)
    r = PdfReader(os.path.join(d, "interior.pdf")); n = len(r.pages)
    sizes = {(round(float(p.mediabox.width) / 72, 3), round(float(p.mediabox.height) / 72, 3)) for p in r.pages}
    fonts = subprocess.run(["pdffonts", os.path.join(d, "interior.pdf")], capture_output=True, text=True).stdout.splitlines()[2:]
    not_emb = [l for l in fonts if l.split()[-5] != "yes"]
    c = PdfReader(os.path.join(d, "cover-wrap.pdf")).pages[0]
    cw, ch = float(c.mediabox.width) / 72, float(c.mediabox.height) / 72
    spine = n * 0.002252; ew = 2 * W + spine + 0.25; eh = H + 0.25
    cfonts = subprocess.run(["pdffonts", os.path.join(d, "cover-wrap.pdf")], capture_output=True, text=True).stdout.splitlines()[2:]
    cnot = [l for l in cfonts if l.split()[-5] != "yes"]
    good = sizes == {(W, H)} and not not_emb and abs(cw - ew) < 0.005 and abs(ch - eh) < 0.005 and not cnot and 24 <= n <= 828
    ok &= good
    print(f"{slug}: {n} pages, interior sizes {sizes}, fonts {len(fonts)} all embedded={not not_emb}; "
          f"cover {cw:.4f} x {ch:.4f} in (expected {ew:.4f} x {eh:.4f}), spine {spine:.4f} in, cover fonts embedded={not cnot} -> {'PASS' if good else 'FAIL'}")
raise SystemExit(0 if ok else 1)
