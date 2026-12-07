"""Covers (1280x720), preview images, README-client.pdf and v1 zips for the 6 Payhip products."""
import os, glob, subprocess, zipfile, shutil, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = "/home/user/Hamza-agents/products"
TMP = tempfile.mkdtemp(prefix="assets_", dir="/tmp/claude-0/s/154129472631/scratchpad")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR_ = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NAVY, ORANGE = (31, 58, 95), (232, 121, 43)
pdfmetrics.registerFont(TTFont("DV", FR_))
pdfmetrics.registerFont(TTFont("DVB", FB))

LIC_FR = ("Licence : usage personnel ou interne à une entreprise (vous pouvez l'utiliser pour vos propres projets et pour vos clients). "
          "Interdit : revendre, redistribuer, partager ou publier les fichiers, même modifiés. © The Thinking Shelf.")
LIC_EN = ("Licence: personal or internal company use (you may use it for your own projects and your clients' projects). "
          "Not allowed: reselling, redistributing, sharing or publishing the files, even modified. © The Thinking Shelf.")
DISC = "Modèle d'aide au calcul — les résultats doivent être vérifiés par un professionnel qualifié."

P = {
    "dqe-villa-auto": dict(
        title="DQE Automatique Villa", sub="Devis quantitatif estimatif Excel — FR + EN",
        bullets=["9 lots prêts, sous-totaux automatiques", "TVA + TTC + récapitulatif par lot", "Devise DJF / EUR / USD au choix", "Exemple villa R+1 + modèle vierge"],
        badges=["XLSX", "FR", "EN"], files=["DQE-Villa-Auto-FR-EN.xlsx"],
        src=["DQE-Villa-Auto-FR-EN.xlsx"],
        previews=[("DEVIS QUANTITATIF", "Exemple rempli : villa R+1, 9 lots, sous-totaux automatiques", 0.62),
                  ("RÉCAPITULATIF PAR LOT", "Total HT, TVA, TTC et récapitulatif par lot", 0.75),
                  ("BILL OF QUANTITIES", "English BoQ tab — same formulas, same settings", 0.62)],
        steps=["Ouvrez l'onglet « Mode d'emploi ».", "Onglet « Paramètres » : projet, client, devise de saisie, devise d'affichage, taux de TVA.",
               "Onglet « DQE Vierge » (ou « EN BoQ Blank ») : saisissez désignation, unité, quantité et prix unitaire dans les cellules jaunes.",
               "Sous-totaux, TVA, TTC et récapitulatif se calculent seuls. Imprimez ou exportez en PDF (A4)."],
        contents=["DQE-Villa-Auto-FR-EN.xlsx : 6 onglets (Mode d'emploi, Paramètres, DQE Exemple, DQE Vierge, EN BoQ Example, EN BoQ Blank)"],
        eng=True),
    "sous-detail-prix": dict(
        title="Sous-Détail de Prix BTP", sub="Calculateur de prix unitaires Excel",
        bullets=["Matériaux + main-d'œuvre + matériel", "Coefficient K automatique", "17 ouvrages pré-remplis", "Bordereau des prix généré seul"],
        badges=["XLSX", "FR"], files=["Sous-Detail-Prix-BTP.xlsx"], src=["Sous-Detail-Prix-BTP.xlsx"],
        previews=[("SOUS-DÉTAILS DE PRIX", "Sous-détail : béton dosé 150 / 350 kg/m³ — déboursé sec × K", 0.62),
                  ("BORDEREAU DES PRIX UNITAIRES", "Bordereau des prix généré automatiquement (17 ouvrages)", 0.75),
                  ("BIBLIOTHÈQUE DES RESSOURCES", "Bibliothèque : vos prix matériaux, taux horaires, matériel", 0.62)],
        steps=["Onglet « Coefficient K » : saisissez vos frais de chantier, frais généraux, aléas et bénéfice.",
               "Onglet « Bibliothèque » : remplacez les prix d'exemple (« à adapter ») par vos prix fournisseurs et taux horaires.",
               "Onglet « Sous-détails Exemple » ou « Vierge » : choisissez les ressources dans la liste, saisissez les quantités par unité d'ouvrage.",
               "Onglet « Bordereau des prix » : tous vos prix de vente HT, prêts à copier dans un DQE."],
        contents=["Sous-Detail-Prix-BTP.xlsx : Mode d'emploi, Coefficient K, Bibliothèque (80 ressources), Sous-détails Exemple (17 ouvrages), Sous-détails Vierge (10 fiches), Bordereau des prix"],
        eng=True),
    "planning-gantt-chantier": dict(
        title="Planning Gantt Chantier", sub="Diagramme de Gantt Excel automatique — FR + EN",
        bullets=["Barres hebdomadaires automatiques", "Prédécesseurs + décalages", "% avancement + ligne du jour", "Exemple villa R+1 (32 tâches)"],
        badges=["XLSX", "FR", "EN"], files=["Planning-Gantt-Chantier-FR-EN.xlsx"], src=["Planning-Gantt-Chantier-FR-EN.xlsx"],
        previews=[("PLANNING DE CHANTIER", "Villa R+1 : 32 tâches, jalons, avancement et statut automatiques", 0.62),
                  ("CONSTRUCTION SCHEDULE", "English tab — same engine", 0.62)],
        steps=["Onglet « Planning Vierge » : date de début du chantier (C5) et date de suivi (C6, vide = aujourd'hui).",
               "Saisissez N°, tâche, durée (jours calendaires), prédécesseur et décalage éventuel.",
               "Début, fin, barres, statut et avancement global se calculent seuls. Saisissez le % d'avancement pour le suivi.",
               "Impression A4 ou A3 paysage."],
        contents=["Planning-Gantt-Chantier-FR-EN.xlsx : Mode d'emploi, Planning Exemple, Planning Vierge, EN Schedule Example, EN Schedule Blank"],
        eng=False),
    "situations-travaux": dict(
        title="Situations de Travaux", sub="Attachements, situation mensuelle, décompte — Excel",
        bullets=["Attachements mensuels cumulés", "Retenue de garantie + avance", "Décompte jusqu'au net à payer TTC", "Exemple 6 mois + fichier vierge"],
        badges=["XLSX", "FR"], files=["Situations-Travaux-EXEMPLE.xlsx", "Situations-Travaux-VIERGE.xlsx"],
        src=["Situations-Travaux-EXEMPLE.xlsx"],
        previews=[("SITUATION DE TRAVAUX ET DÉCOMPTE", "Situation n° 4 : quantités précédentes, du mois, cumulées", 0.62),
                  ("Contrôle (doit être 0)", "Décompte : retenue de garantie, avance, net à payer TTC", 0.42),
                  ("DÉCOMPTES — HISTORIQUE", "Historique des décomptes mois par mois", 0.62)],
        steps=["Onglet « Marché » : parties, TVA, retenue de garantie, avance forfaitaire et seuils de remboursement.",
               "Onglet « Bordereau » : recopiez votre DQE contractuel.",
               "Onglet « Attachements » : chaque mois, les quantités exécutées dans le mois.",
               "Onglet « Situation » : choisissez le n° de situation, imprimez / exportez en PDF."],
        contents=["Situations-Travaux-EXEMPLE.xlsx : classeur rempli (villa R+1, 20 postes, 6 mois)",
                  "Situations-Travaux-VIERGE.xlsx : le même classeur, vide"],
        eng=True),
    "pack-documents-chantier": dict(
        title="Pack Documents de Chantier", sub="5 modèles Word modifiables",
        bullets=["Journal de chantier", "Compte rendu de réunion", "Ordre de service", "PV de réception + réserves", "Fiche de non-conformité"],
        badges=["DOCX", "PDF", "FR"], files=["Documents-Word", "PDF"], src=[],
        previews=[("PDF/04-PV-reception-provisoire-definitive.pdf", "PV de réception provisoire / définitive avec tableau des réserves", 0.62),
                  ("PDF/02-Compte-rendu-reunion-chantier.pdf", "Compte rendu de réunion de chantier", 0.62),
                  ("PDF/01-Journal-de-chantier.pdf", "Journal de chantier quotidien", 0.62)],
        steps=["Ouvrez le document voulu dans Word, LibreOffice Writer ou Google Docs.",
               "Remplacez « [Votre logo] Raison sociale » dans l'en-tête par votre logo et le nom de votre entreprise.",
               "Remplissez à l'écran (cellules jaunes) ou imprimez la version PDF pour un remplissage à la main.",
               "Adaptez les mentions contractuelles à votre marché (CCAG, CCAP, FIDIC ou contrat privé)."],
        contents=["Documents-Word/ : 5 fichiers .docx modifiables", "PDF/ : les mêmes documents en PDF prêts à imprimer"],
        eng=False),
    "checklists-hse-chantier": dict(
        title="Pack HSE Chantier", sub="13 check-lists + registre + affiches — FR + EN",
        bullets=["13 check-lists de sécurité", "Registre des incidents Excel (TF/TG)", "6 affiches A4 bilingues", "Spécial forte chaleur"],
        badges=["DOCX", "XLSX", "PDF", "FR", "EN"], files=["Fichiers"], src=["Fichiers/Registre-incidents-HSE-FR-EN.xlsx"],
        previews=[("POSTERS", "6 affiches A4 bilingues FR / EN", 0.0),
                  ("Fichiers/Check-lists-HSE-chantier-FR.pdf#2", "13 check-lists terrain (FR + EN)", 0.62),
                  ("REGISTRE DES INCIDENTS", "Registre des incidents : TF, TG, actions en retard", 0.62)],
        steps=["Imprimez la check-list adaptée (EPI, échafaudages, fouilles, électricité, levage, incendie…) et cochez chaque point.",
               "Notez chaque événement (même un presqu'accident) dans le registre Excel ; saisissez les heures travaillées pour obtenir TF et TG.",
               "Imprimez et affichez les affiches A4 ; complétez les numéros d'urgence à la main.",
               "Adaptez le contenu à la réglementation de votre pays."],
        contents=["Check-lists-HSE-chantier-FR.docx / .pdf et Site-HSE-checklists-EN.docx / .pdf : 13 check-lists",
                  "Registre-incidents-HSE-FR-EN.xlsx : registre FR + EN, exemple + vierge",
                  "Affiches-securite-A4-FR-EN.pdf : 6 affiches A4"],
        eng=False),
}


def to_pdf(src):
    out = os.path.join(TMP, os.path.basename(src).rsplit(".", 1)[0] + ".pdf")
    if not os.path.exists(out):
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", TMP, src],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return out


def page_with(pdf, needle):
    n = int([l for l in subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout.splitlines()
             if l.startswith("Pages")][0].split()[-1])
    for i in range(1, n + 1):
        txt = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True).stdout
        if needle in txt:
            return i
    return 1


def render(pdf, page, dpi=130):
    base = os.path.join(TMP, f"pg_{abs(hash((pdf, page)))}")
    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(page), "-l", str(page), "-singlefile", pdf, base], check=True)
    return Image.open(base + ".png").convert("RGB")


def trim(im, frac):
    """Crop white margins; keep top `frac` of the content (0 = whole)."""
    g = im.convert("L").point(lambda v: 255 if v < 245 else 0)
    box = g.getbbox() or (0, 0, im.width, im.height)
    im = im.crop((max(box[0] - 10, 0), max(box[1] - 10, 0), min(box[2] + 10, im.width), min(box[3] + 10, im.height)))
    if frac:
        im = im.crop((0, 0, im.width, int(im.height * frac)))
    return im


def font(sz, bold=True):
    return ImageFont.truetype(FB if bold else FR_, sz)


def preview_canvas(shot, caption, n):
    W, H = 1280, 720
    can = Image.new("RGB", (W, H), (244, 246, 250))
    d = ImageDraw.Draw(can)
    d.rectangle([0, 0, W, 64], fill=NAVY)
    d.text((28, 16), f"Aperçu {n}  ·  {caption}", font=font(24), fill="white")
    d.rectangle([0, H - 30, W, H], fill=NAVY)
    d.text((28, H - 25), "The Thinking Shelf", font=font(15, False), fill=(220, 225, 235))
    maxw, maxh = W - 80, H - 64 - 30 - 40
    s = min(maxw / shot.width, maxh / shot.height)
    shot = shot.resize((int(shot.width * s), int(shot.height * s)), Image.LANCZOS)
    x, y = (W - shot.width) // 2, 64 + 20
    sh = Image.new("RGBA", (shot.width + 30, shot.height + 30), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([15, 15, shot.width + 15, shot.height + 15], fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    can.paste(sh, (x - 9, y - 9), sh)
    can.paste(shot, (x, y))
    return can


def cover(slug, meta, shot):
    W, H = 1280, 720
    can = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(can)
    # decorative grid lines (blueprint feel)
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill=(38, 67, 106))
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill=(38, 67, 106))
    d.rectangle([0, 0, 560, H], fill=NAVY)
    d.rectangle([0, 0, 12, H], fill=ORANGE)
    d.text((48, 40), "THE THINKING SHELF  ·  BTP", font=font(18), fill=ORANGE)
    # title wrap
    y = 86
    words, line = meta["title"].split(), ""
    for w in words:
        t = (line + " " + w).strip()
        if d.textlength(t, font=font(54)) > 470:
            d.text((48, y), line, font=font(54), fill="white")
            y += 64
            line = w
        else:
            line = t
    d.text((48, y), line, font=font(54), fill="white")
    y += 76
    words, line = meta["sub"].split(), ""
    for w in words:
        t = (line + " " + w).strip()
        if d.textlength(t, font=font(21, False)) > 480:
            d.text((48, y), line, font=font(21, False), fill=(210, 220, 235))
            y += 30
            line = w
        else:
            line = t
    d.text((48, y), line, font=font(21, False), fill=(210, 220, 235))
    y += 52
    for b in meta["bullets"][:5]:
        d.rounded_rectangle([48, y + 6, 60, y + 18], 3, fill=ORANGE)
        d.text((74, y), b, font=font(21, False), fill="white")
        y += 38
    x = 48
    for bd in meta["badges"]:
        w = d.textlength(bd, font=font(18)) + 28
        d.rounded_rectangle([x, H - 78, x + w, H - 42], 8, fill="white")
        d.text((x + 14, H - 74), bd, font=font(18), fill=NAVY)
        x += w + 12
    # screenshot mock (tilted card with shadow)
    s = min(640 / shot.width, 560 / shot.height)
    shot = shot.resize((int(shot.width * s), int(shot.height * s)), Image.LANCZOS)
    card = Image.new("RGB", (shot.width + 16, shot.height + 16), "white")
    card.paste(shot, (8, 8))
    card = card.convert("RGBA").rotate(3, expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 110), mask=card.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    cx = 560 + (W - 560 - card.width) // 2
    cy = (H - card.height) // 2
    can.paste(shadow, (cx + 14, cy + 18), shadow)
    can.paste(card, (cx, cy), card)
    return can


def readme(slug, meta, path):
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontName="DVB", fontSize=18, textColor=HexColor("#1F3A5F"))
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="DVB", fontSize=12, textColor=HexColor("#E8792B"))
    body = ParagraphStyle("b", parent=ss["Normal"], fontName="DV", fontSize=9.5, leading=13)
    red = ParagraphStyle("r", parent=body, textColor=HexColor("#C00000"), fontName="DVB")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=50, rightMargin=50, topMargin=50, bottomMargin=50,
                            title=f"{meta['title']} — README", author="The Thinking Shelf")
    st = [Paragraph(meta["title"], h1), Paragraph(meta["sub"] + " — The Thinking Shelf", body), Spacer(1, 10)]
    if meta["eng"]:
        st += [Paragraph("⚠ " + DISC, red), Spacer(1, 6)]
    st.append(Paragraph("Contenu du fichier / What's inside", h2))
    st.append(ListFlowable([ListItem(Paragraph(c, body)) for c in meta["contents"]], bulletType="bullet"))
    st.append(Paragraph("Démarrage rapide / Quick start", h2))
    st.append(ListFlowable([ListItem(Paragraph(c, body)) for c in meta["steps"]], bulletType="1"))
    st.append(Paragraph("Cellules jaunes = à remplir. Feuilles Excel protégées sans mot de passe (Révision &gt; Ôter la protection) "
                        "pour éviter d'effacer une formule. Yellow cells = inputs; sheets are protected without a password.", body))
    st.append(Paragraph("Compatibilité / Compatibility", h2))
    st.append(Paragraph("Microsoft Excel / Word 2010 ou plus récent, LibreOffice 7+, Google Sheets / Google Docs (import). Aucune macro, "
                        "aucun abonnement. Works with Excel/Word 2010+, LibreOffice 7+, Google Sheets/Docs. No macros.", body))
    st.append(Paragraph("Licence", h2))
    st.append(Paragraph(LIC_FR, body))
    st.append(Spacer(1, 4))
    st.append(Paragraph(LIC_EN, body))
    st.append(Paragraph("Important", h2))
    st.append(Paragraph("Les valeurs d'exemple (prix, durées, quantités) sont indicatives et doivent être adaptées à votre projet et à votre marché. "
                        "Les modèles sont des outils d'aide : ils ne remplacent ni le contrat, ni la réglementation, ni l'avis d'un professionnel qualifié. "
                        "Sample values are indicative only; adapt them to your project and market.", body))
    st.append(Paragraph("Besoin d'une version sur mesure (votre logo, vos lots, vos prix) ou d'un métré / DQE réalisé pour votre projet ? "
                        "Contactez-nous via la boutique The Thinking Shelf sur Payhip.", body))
    doc.build(st)


def zip_product(slug, meta):
    base = os.path.join(ROOT, slug)
    zp = os.path.join(base, f"{slug}-v1.zip")
    if os.path.exists(zp):
        os.remove(zp)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in meta["files"] + ["README-client.pdf"]:
            p = os.path.join(base, f)
            if os.path.isdir(p):
                for g in sorted(glob.glob(os.path.join(p, "*"))):
                    if g.endswith(".pdf") or g.endswith(".docx") or g.endswith(".xlsx"):
                        z.write(g, os.path.join(slug, f, os.path.basename(g)))
            else:
                z.write(p, os.path.join(slug, f))
    return zp


def posters_strip():
    pdf = os.path.join(ROOT, "checklists-hse-chantier/Fichiers/Affiches-securite-A4-FR-EN.pdf")
    ims = [trim(render(pdf, i, 60), 0) for i in range(1, 7)]
    w, h = ims[0].size
    S = Image.new("RGB", (w * 3 + 40, h * 2 + 20), "white")
    for i, im in enumerate(ims):
        S.paste(im.resize((w, h)), ((i % 3) * (w + 20), (i // 3) * (h + 20)))
    return S


if __name__ == "__main__":
    for slug, meta in P.items():
        base = os.path.join(ROOT, slug)
        img = os.path.join(base, "images")
        os.makedirs(img, exist_ok=True)
        shots = []
        for i, (needle, cap, frac) in enumerate(meta["previews"], 1):
            if needle == "POSTERS":
                shot = posters_strip()
            elif needle.endswith(".pdf") or ".pdf#" in needle:
                f, _, pg = needle.partition("#")
                shot = trim(render(os.path.join(base, f), int(pg or 1)), frac)
            else:
                pdf = to_pdf(os.path.join(base, meta["src"][0]))
                pg = page_with(pdf, needle)
                im = render(pdf, pg)
                shot = trim(im, frac)
            shots.append(shot)
            preview_canvas(shot, cap, i).save(os.path.join(img, f"preview-{i}.png"))
        cover(slug, meta, shots[0]).save(os.path.join(img, "cover-1280x720.png"))
        readme(slug, meta, os.path.join(base, "README-client.pdf"))
        print(slug, "->", zip_product(slug, meta))
    shutil.rmtree(TMP, ignore_errors=True)
