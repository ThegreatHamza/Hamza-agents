#!/usr/bin/env bash
# Rebuild all 6 Payhip products, recalculate with LibreOffice, then covers/previews/README/zips.
set -euo pipefail
cd "$(dirname "$0")"
P=/home/user/Hamza-agents/products
RECALC=${RECALC:-/root/.claude/skills/synced/33623065-699a-4711-9bd9-a98a80a9b6bd_c4a5b016-8597-41e7-93d0-1311b29a0186/xlsx/scripts/recalc.py}
python3 build_dqe.py $P/dqe-villa-auto/DQE-Villa-Auto-FR-EN.xlsx
python3 build_sdp.py $P/sous-detail-prix/Sous-Detail-Prix-BTP.xlsx
python3 build_gantt.py $P/planning-gantt-chantier/Planning-Gantt-Chantier-FR-EN.xlsx
python3 build_situations.py $P/situations-travaux
python3 build_docs_pack.py $P/pack-documents-chantier/Documents-Word
python3 build_hse.py $P/checklists-hse-chantier/Fichiers
for f in $P/*/*.xlsx $P/checklists-hse-chantier/Fichiers/*.xlsx; do python3 "$RECALC" "$f" 180 | tr -d '\n'; echo "  <- $f"; done
for d in $P/pack-documents-chantier/Documents-Word $P/checklists-hse-chantier/Fichiers; do
  (cd $d && for f in *.docx; do zip -d "$f" '*/' >/dev/null 2>&1 || true; done)
done
(cd $P/pack-documents-chantier/Documents-Word && soffice --headless --convert-to pdf --outdir ../PDF *.docx >/dev/null 2>&1)
(cd $P/checklists-hse-chantier/Fichiers && soffice --headless --convert-to pdf *.docx >/dev/null 2>&1)
python3 build_assets.py
python3 build_listings.py
