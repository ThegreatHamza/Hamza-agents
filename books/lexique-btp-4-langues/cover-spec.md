# Cover spec — Lexique du BTP en 4 langues

- Trim 6 × 9 in, 57 pages, black & white on white paper (0.002252 in/page)
- Spine width: 57 × 0.002252 = **0.1284 in**. That is below KDP's 79-page minimum for spine text, so the spine is plain orange with no text.
- Full wrap with 0.125 in bleed: width = 0.125 + 6 + 0.1284 + 6 + 0.125 = **12.3784 in**; height = 9 + 0.25 = **9.25 in**
- `cover-wrap.pdf` is exactly 12.3784 × 9.25 in, fonts embedded. Back cover on the left, front cover on the right.
- Barcode area: white 2 × 1.2 in box, bottom right of the back cover, 0.25 in from the trim and the spine. KDP prints the barcode there.
- Text stays at least 0.375 in inside the trim edges.
- `cover-front.png`: 1600 × 2560 px (1:1.6), for the Kindle ebook and for marketing.
- Artwork: original vector drawing generated with code (blueprint grid and house outline). No photos, no third-party images, no brands.
- Fonts: Montserrat, Noto Sans, Noto Naskh Arabic (SIL Open Font License).
- Rebuild: `python3 books/_covers/make_covers.py`. It reads the page count from `interior.pdf`.
