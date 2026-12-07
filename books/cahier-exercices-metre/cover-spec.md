# Cover spec — Métré du bâtiment : 100 exercices corrigés

- Trim 8.5 × 11 in, 67 pages, black & white on white paper (0.002252 in/page)
- Spine width: 67 × 0.002252 = **0.1509 in**. That is below 79 pages, so there is no spine text (KDP rule) and the spine is plain orange.
- Full wrap with 0.125 in bleed: width = 0.125 + 8.5 + 0.1509 + 8.5 + 0.125 = **17.4009 in**; height = 11 + 0.25 = **11.25 in**
- `cover-wrap.pdf` is exactly 17.4009 × 11.25 in, fonts embedded. Back cover on the left, front cover on the right.
- Barcode area: white 2 × 1.2 in box, bottom right of the back cover.
- `cover-front.png`: 1600 × 2560 px, for the ebook and for marketing.
- Artwork: original vector plan drawn with code. No photos, no brands.
- Fonts: Montserrat, Noto Sans (SIL OFL).
- Rebuild: `python3 books/_covers/make_covers.py`
