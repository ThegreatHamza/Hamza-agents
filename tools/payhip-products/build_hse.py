"""Product 6 — checklists-hse-chantier : 13 checklists (FR+EN docx), incident register (xlsx), A4 posters (PDF)."""
import sys, os, datetime as dt
from docx.enum.text import WD_BREAK
from docxkit import *
from hse_data import CHECKLISTS, POSTERS

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

L10N = {
    "fr": dict(title="CHECK-LISTS HSE CHANTIER", sub="13 fiches de contrôle sécurité — à imprimer et à utiliser sur le terrain",
               foot="The Thinking Shelf — check-list HSE (aide au contrôle, ne remplace pas la réglementation applicable)",
               fields=["Chantier :", "Date / heure :", "Contrôleur :", "Zone / entreprise :"],
               heads=["N°", "Point de contrôle", "C", "NC", "S.O.", "Observation / action"],
               legend="C = conforme · NC = non conforme · S.O. = sans objet. Toute NC doit donner lieu à une action corrective avec responsable et échéance.",
               act="Actions correctives", ahead=["N° point", "Action corrective", "Responsable", "Échéance", "Faite le"],
               result="Résultat global :", res=["Satisfaisant", "À améliorer", "Arrêt des travaux nécessaire"],
               sign=["Le contrôleur", "Le responsable de la zone"], toc="Sommaire", ref="Fiche n° :",
               intro=("Mode d'emploi : imprimez la fiche adaptée au contrôle, cochez chaque point, notez les écarts et les actions. "
                      "Archivez les fiches avec le registre des incidents. Ces check-lists sont une aide : elles ne remplacent ni la "
                      "réglementation de votre pays, ni les notices des fabricants, ni l'avis d'un préventeur qualifié."),
               disc="Document d'aide — à adapter à votre chantier et à la réglementation locale.", n="Fiche"),
    "en": dict(title="SITE HSE CHECKLISTS", sub="13 safety inspection sheets — print and use on site",
               foot="The Thinking Shelf — HSE checklist (inspection aid, does not replace applicable regulations)",
               fields=["Site:", "Date / time:", "Inspector:", "Area / contractor:"],
               heads=["No.", "Check point", "OK", "NOK", "N/A", "Remark / action"],
               legend="OK = compliant · NOK = non-compliant · N/A = not applicable. Every NOK needs a corrective action with an owner and a due date.",
               act="Corrective actions", ahead=["Point no.", "Corrective action", "Owner", "Due date", "Done on"],
               result="Overall result:", res=["Satisfactory", "Needs improvement", "Work must stop"],
               sign=["Inspector", "Area supervisor"], toc="Contents", ref="Sheet no.:",
               intro=("How to use: print the relevant sheet, tick each point, record findings and actions. File the sheets with the "
                      "incident register. These checklists are an aid: they do not replace your local regulations, manufacturers' "
                      "instructions or the advice of a qualified safety professional."),
               disc="Aid document — adapt to your site and local regulations.", n="Sheet"),
}


def checklists_doc(lang):
    t = L10N[lang]
    d = new_doc(t["title"], t["sub"], t["foot"], ref_label=t["ref"])
    note(d, t["intro"], size=9, italic=False, color=RGBColor(0x26, 0x26, 0x26))
    d.add_heading(t["toc"], level=1)
    for i, (fr, en, _) in enumerate(CHECKLISTS, 1):
        p = d.add_paragraph(f"{t['n']} {i:02d} — {fr if lang == 'fr' else en}")
        p.paragraph_format.space_after = Pt(1)
    for i, (fr, en, items) in enumerate(CHECKLISTS, 1):
        d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        d.add_heading(f"{t['n']} {i:02d} — {fr if lang == 'fr' else en}", level=1)
        fields(d, t["fields"])
        rows = [[None, a if lang == "fr" else b] for a, b in items]
        tb = grid(d, t["heads"], len(rows) + 2, [1.0, 8.6, 1.1, 1.1, 1.1, 4.5], prefill=rows, height=0.85, numbered=True)
        note(d, t["legend"])
        d.add_heading(t["act"], level=2)
        grid(d, t["ahead"], 3, [1.8, 8.0, 3.0, 2.2, 2.4], height=0.75)
        checks(d, t["result"], t["res"])
        signatures(d, t["sign"], height=1.6)
    return d


# ------------------------------------------------------------------ register (xlsx)
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font
from common import *

REG = {
    "fr": dict(title="REGISTRE DES INCIDENTS ET ACCIDENTS DU CHANTIER",
               sub="Tout événement est enregistré : presqu'accident, soins, accident, dommage, environnement.",
               heads=["N°", "Date", "Heure", "Zone / lieu", "Type d'événement", "Gravité\n(1 à 4)", "Personne(s) concernée(s)",
                      "Entreprise", "Description des faits", "Cause(s) identifiée(s)", "Mesures immédiates",
                      "Action corrective", "Responsable", "Échéance", "Statut", "Jours d'arrêt", "Alerte"],
               types=["Presqu'accident", "Soins sur place", "Accident sans arrêt", "Accident avec arrêt", "Dommage matériel", "Environnement"],
               status=["Ouvert", "En cours", "Clos"], late="EN RETARD",
               s_ref="Date de référence (vide = aujourd'hui)", s_hours="Heures travaillées cumulées", s_total="Nombre total d'événements",
               s_days="Jours d'arrêt cumulés", s_tf="Taux de fréquence (TF)", s_tg="Taux de gravité (TG)",
               s_open="Actions non closes", s_late="Actions en retard", tf_note="TF = accidents avec arrêt × 1 000 000 / heures",
               tg_note="TG = jours d'arrêt × 1 000 / heures", by="Répartition par type", disc=DISCLAIMER_FR.replace("Modèle d'aide au calcul", "Modèle d'aide au suivi")),
    "en": dict(title="SITE INCIDENT AND ACCIDENT REGISTER",
               sub="Record every event: near miss, first aid, injury, property damage, environmental.",
               heads=["No.", "Date", "Time", "Area / location", "Event type", "Severity\n(1 to 4)", "Person(s) involved",
                      "Company", "What happened", "Cause(s) identified", "Immediate measures",
                      "Corrective action", "Owner", "Due date", "Status", "Lost days", "Alert"],
               types=["Near miss", "First aid", "Injury without lost time", "Lost-time injury", "Property damage", "Environmental"],
               status=["Open", "In progress", "Closed"], late="OVERDUE",
               s_ref="Reference date (blank = today)", s_hours="Cumulative hours worked", s_total="Total number of events",
               s_days="Cumulative lost days", s_tf="Frequency rate (FR)", s_tg="Severity rate (SR)",
               s_open="Actions not closed", s_late="Overdue actions", tf_note="FR = lost-time injuries × 1,000,000 / hours",
               tg_note="SR = lost days × 1,000 / hours", by="Events by type", disc=DISCLAIMER_EN.replace("Calculation aid", "Monitoring aid")),
}

EX = [  # date, time, zone, type idx, sev, who, company, what, cause, immediate, action, owner, due, status idx, days
    ("2027-01-12", "09:30", "Zone fondations", 0, 1, "—", "Entreprise GO", "Bloc d'agglo tombé d'une palette près d'un manœuvre", "Palette mal cerclée", "Zone balisée, palette recerclée", "Contrôler le cerclage à la livraison", "Chef de chantier", "2027-01-15", 2, 0),
    ("2027-01-20", "11:10", "Fouille axe B", 1, 1, "Manœuvre 1", "Entreprise GO", "Coupure superficielle à la main (fer)", "Gants non portés", "Soins trousse de secours", "Rappel port des gants — quart d'heure sécurité", "Chef d'équipe", "2027-01-21", 2, 0),
    ("2027-02-03", "14:45", "Dalle RDC", 4, 2, "—", "Location engins", "Rétroviseur de la pelle cassé contre un poteau", "Manœuvre sans guide", "Engin arrêté", "Guide obligatoire pour manœuvres en marche arrière", "Conducteur de travaux", "2027-02-05", 2, 0),
    ("2027-02-17", "13:20", "Base vie", 1, 2, "Ferrailleur 2", "Sous-traitant acier", "Malaise lié à la chaleur", "Travail en plein soleil sans pause", "Mis à l'ombre, hydratation, surveillance", "Horaires décalés 6 h–13 h, pauses eau toutes les heures", "Conducteur de travaux", "2027-02-20", 2, 0),
    ("2027-03-02", "10:05", "Échafaudage façade nord", 0, 3, "—", "Entreprise GO", "Garde-corps manquant découvert à 4 m", "Démontage partiel non signalé", "Accès interdit, garde-corps reposé", "Vérification échafaudage chaque matin, fiche signée", "Chef de chantier", "2027-03-03", 2, 0),
    ("2027-03-18", "15:40", "Escalier", 3, 3, "Maçon 3", "Entreprise GO", "Chute de plain-pied sur gravats, entorse de la cheville", "Encombrement des circulations", "Premiers secours, transport vers clinique", "Nettoyage quotidien des circulations, bennes supplémentaires", "Chef de chantier", "2027-03-25", 2, 6),
    ("2027-04-07", "08:50", "Stockage carburant", 5, 2, "—", "Location engins", "Fuite de gasoil au sol (≈ 20 L)", "Bidon percé, pas de bac de rétention", "Kit absorbant, terre souillée évacuée", "Bac de rétention pour tout stockage de carburant", "Responsable HSE", "2027-04-14", 1, 0),
    ("2027-04-22", "16:15", "Étage — trémie escalier", 0, 3, "—", "Électricien", "Trémie non protégée découverte", "Protection retirée pour passage de gaines", "Trémie recouverte et balisée", "Procédure d'autorisation avant retrait d'une protection", "Conducteur de travaux", "2027-04-25", 0, 0),
    ("2027-05-05", "10:30", "Zone levage", 2, 2, "Grutier aide", "Location engins", "Main coincée entre élingue et charge", "Guidage de la charge à la main", "Soins, reprise du travail", "Utiliser des cordes de guidage", "Chef de chantier", "2027-06-10", 0, 0),
]


def register_sheet(wb, name, lang, filled, nrows=200):
    t = REG[lang]
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    title_block(ws, t["title"], t["sub"], 17, t["disc"])
    widths = [6, 11, 7, 16, 18, 8, 18, 16, 36, 26, 26, 30, 16, 11, 11, 8, 11]
    # summary
    style(ws["A5"], bold=True, border=False).value = t["s_ref"]
    ws.merge_cells("A5:D5")
    inp(ws["E5"], fmt="dd/mm/yyyy", align="center").value = dt.datetime(2027, 5, 31) if filled else None
    style(ws["F5"], fmt="dd/mm/yy", align="center", bg=GREY).value = '=IF(E5="",TODAY(),E5)'
    style(ws["A6"], bold=True, border=False).value = t["s_hours"]
    ws.merge_cells("A6:D6")
    inp(ws["E6"], fmt="#,##0", align="center").value = 38000 if filled else None
    fr, lr = 13, 13 + nrows - 1
    E = f"$E${fr}:$E${lr}"
    stats = [
        ("H5", t["s_total"], f"=COUNTA(A{fr}:A{lr})", "0", None),
        ("H6", t["s_days"], f"=SUM(P{fr}:P{lr})", "0", None),
        ("H7", t["s_tf"], f'=IF(N(E6)=0,0,COUNTIF({E},"{t["types"][3]}")*1000000/E6)', "0.00", t["tf_note"]),
        ("H8", t["s_tg"], f"=IF(N(E6)=0,0,H6_*1000/E6)", "0.00", t["tg_note"]),
        ("H9", t["s_open"], f'=COUNTA(A{fr}:A{lr})-COUNTIF(O{fr}:O{lr},"{t["status"][2]}")', "0", None),
        ("H10", t["s_late"], f'=COUNTIF(Q{fr}:Q{lr},"{t["late"]}")', "0", None),
    ]
    for ref, lab, frm, fmt, nt in stats:
        r = int(ref[1:])
        ws.merge_cells(f"G{r}:H{r}")
        style(ws[f"G{r}"], bold=True, align="right").value = lab
        style(ws[f"I{r}"], bold=True, fmt=fmt, align="center", bg=TOTFILL).value = frm.replace("H6_", "I6")
        if nt:
            style(ws[f"J{r}"], size=8, italic=True, border=False).value = nt
    style(ws["K5"], bold=True, color="FFFFFF", bg=NAVY).value = t["by"]
    style(ws["L5"], bold=True, color="FFFFFF", bg=NAVY, align="center").value = "#"
    for k, ty in enumerate(t["types"]):
        style(ws.cell(row=6 + k, column=11, value=ty))
        style(ws.cell(row=6 + k, column=12, value=f'=COUNTIF({E},K{6+k})'), align="center")
    header_row(ws, 12, t["heads"], widths, height=36)
    rows = EX if filled else []
    for i in range(nrows):
        r = fr + i
        ex = rows[i] if i < len(rows) else None
        vals = [None] * 16
        if ex:
            (dte, tm, zone, ti, sev, who, comp, what, cause, imm, act, own, due, si, days) = ex
            vals = [i + 1, dt.datetime.fromisoformat(dte), tm, zone, t["types"][ti], sev, who, comp, what, cause, imm, act, own,
                    dt.datetime.fromisoformat(due), t["status"][si], days]
            if lang == "en":
                vals[3], vals[6:13] = ("Site area " + str(i + 1)), ["—"] * 7
                vals[8] = ["Block fell from a pallet near a labourer", "Minor hand cut (rebar)", "Excavator mirror broken against a column",
                           "Heat illness", "Missing guardrail found at 4 m", "Trip on rubble, sprained ankle", "Diesel spill (≈ 20 L)",
                           "Unprotected floor opening found", "Hand caught between sling and load"][i]
                vals[11] = ["Check strapping on delivery", "Toolbox talk on gloves", "Banksman for reversing", "Shifted hours, hourly water breaks",
                            "Daily scaffold check", "Daily housekeeping, more skips", "Drip trays for all fuel", "Permit before removing protection",
                            "Use tag lines"][i]
        fmts = [None, "dd/mm/yyyy", None, None, None, "0", None, None, None, None, None, None, None, "dd/mm/yyyy", None, "0"]
        for c in range(16):
            inp(ws.cell(row=r, column=c + 1, value=vals[c]), fmt=fmts[c], wrap=c in (8, 9, 10, 11),
                align="center" if c in (0, 1, 2, 5, 13, 14, 15) else "left")
        style(ws.cell(row=r, column=17, value=(
            f'=IF(OR(A{r}="",N(N{r})=0),"",IF(AND(O{r}<>"{t["status"][2]}",N{r}<$F$5),"{t["late"]}",""))')),
            bold=True, color="C00000", align="center", size=9)
    list_validation(ws, '"' + ",".join(t["types"]) + '"', f"E{fr}:E{lr}")
    list_validation(ws, '"' + ",".join(t["status"]) + '"', f"O{fr}:O{lr}")
    list_validation(ws, '"1,2,3,4"', f"F{fr}:F{lr}", "1 = mineur … 4 = très grave / 1 = minor … 4 = very serious")
    number_validation(ws, f"P{fr}:P{lr}", 0, 3650, "whole")
    ws.conditional_formatting.add(f"A{fr}:Q{lr}", FormulaRule(formula=[f'$Q{fr}="{t["late"]}"'], fill=fill("FDE9E7")))
    ws.conditional_formatting.add(f"E{fr}:E{lr}", FormulaRule(formula=[f'$E{fr}="{t["types"][3]}"'],
                                                                font=Font(name=FONT, bold=True, color="C00000")))
    ws.freeze_panes = f"B{fr}"
    ws.auto_filter.ref = f"A12:Q{lr}"
    protect(ws)
    print_setup(ws, landscape=True, title_rows="12:12", footer=f"{BRAND} — {t['disc']}")
    return ws


def register_xlsx(path):
    wb = Workbook()
    wb.remove(wb.active)
    register_sheet(wb, "Registre Exemple", "fr", True)
    register_sheet(wb, "Registre Vierge", "fr", False)
    register_sheet(wb, "EN Register Example", "en", True)
    register_sheet(wb, "EN Register Blank", "en", False)
    guide_sheet(wb, "Registre des incidents — mode d'emploi / user guide", [
        ("1. Pourquoi enregistrer tout événement ?", [
            "Les presqu'accidents annoncent les accidents : les enregistrer et les traiter permet d'agir avant le blessé.",
        ]),
        ("2. Utilisation", [
            "Onglet « Registre Vierge » : une ligne par événement (200 lignes). Type, gravité et statut se choisissent dans des listes.",
            "Saisissez les heures travaillées cumulées (E6) pour obtenir automatiquement le taux de fréquence (TF) et le taux de gravité (TG).",
            "Une action dont l'échéance est dépassée et non « Clos » passe en rouge (« EN RETARD »). Date de référence : E5 (vide = aujourd'hui).",
            "Filtres automatiques sur la ligne d'en-tête : triez par type, entreprise, statut…",
            "Version anglaise : onglets « EN Register ». Feuilles protégées sans mot de passe.",
        ]),
        ("3. Confidentialité", [
            "Le registre contient des données personnelles (noms, blessures) : limitez l'accès aux personnes habilitées et respectez la loi locale "
            "sur la protection des données. L'exemple fourni est fictif.",
        ]),
        ("4. Compatibilité et licence", [
            "Excel 2010+, LibreOffice Calc 7+, Google Sheets. Aucune macro.",
            "Licence d'utilisation personnelle ou interne à une entreprise. Revente ou redistribution interdite. © The Thinking Shelf.",
        ]),
    ], disclaimer="Outil d'aide au suivi HSE — ne remplace pas les obligations légales de déclaration des accidents du travail.")
    wb.active = 0
    wb.save(path)


# ------------------------------------------------------------------ posters (PDF)
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white, black

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"))


def _wrap(c, text, font, size, maxw):
    words, out, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if c.stringWidth(t, font, size) <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    return out


def sign(c, kind, col, cx, cy, s):
    c.setLineWidth(s * 0.06)
    if kind == "warning":
        c.setFillColor(HexColor("#" + col))
        c.setStrokeColor(black)
        p = c.beginPath()
        p.moveTo(cx, cy + s * 0.9)
        p.lineTo(cx - s, cy - s * 0.8)
        p.lineTo(cx + s, cy - s * 0.8)
        p.close()
        c.drawPath(p, fill=1, stroke=1)
        c.setFillColor(black)
        c.roundRect(cx - s * 0.08, cy - s * 0.25, s * 0.16, s * 0.75, s * 0.06, fill=1, stroke=0)
        c.circle(cx, cy - s * 0.48, s * 0.1, fill=1, stroke=0)
    elif kind == "mandatory":
        c.setFillColor(HexColor("#" + col))
        c.circle(cx, cy, s, fill=1, stroke=0)
        c.setFillColor(white)  # simple helmet: dome + brim
        p = c.beginPath()
        p.arc(cx - s * 0.5, cy - s * 0.35, cx + s * 0.5, cy + s * 0.65, 0, 180)
        p.close()
        c.drawPath(p, fill=1, stroke=0)
        c.rect(cx - s * 0.65, cy - s * 0.02, s * 1.3, s * 0.16, fill=1, stroke=0)
        c.rect(cx - s * 0.06, cy + s * 0.14, s * 0.12, s * 0.5, fill=0, stroke=0)
    elif kind == "fire":
        c.setFillColor(HexColor("#" + col))
        c.roundRect(cx - s, cy - s, 2 * s, 2 * s, s * 0.15, fill=1, stroke=0)
        c.setFillColor(white)
        p = c.beginPath()  # stylised flame
        p.moveTo(cx, cy + s * 0.7)
        p.curveTo(cx + s * 0.55, cy + s * 0.1, cx + s * 0.5, cy - s * 0.6, cx, cy - s * 0.6)
        p.curveTo(cx - s * 0.5, cy - s * 0.6, cx - s * 0.55, cy, cx - s * 0.2, cy + s * 0.25)
        p.curveTo(cx - s * 0.1, cy, cx, cy + s * 0.2, cx, cy + s * 0.7)
        c.drawPath(p, fill=1, stroke=0)
    elif kind == "water":
        c.setFillColor(HexColor("#" + col))
        c.roundRect(cx - s, cy - s, 2 * s, 2 * s, s * 0.15, fill=1, stroke=0)
        c.setFillColor(white)
        p = c.beginPath()  # water drop
        p.moveTo(cx, cy + s * 0.72)
        p.curveTo(cx + s * 0.15, cy + s * 0.35, cx + s * 0.5, cy - s * 0.05, cx + s * 0.5, cy - s * 0.3)
        p.curveTo(cx + s * 0.5, cy - s * 0.6, cx + s * 0.28, cy - s * 0.78, cx, cy - s * 0.78)
        p.curveTo(cx - s * 0.28, cy - s * 0.78, cx - s * 0.5, cy - s * 0.6, cx - s * 0.5, cy - s * 0.3)
        p.curveTo(cx - s * 0.5, cy - s * 0.05, cx - s * 0.15, cy + s * 0.35, cx, cy + s * 0.72)
        c.drawPath(p, fill=1, stroke=0)
    else:  # safe
        c.setFillColor(HexColor("#" + col))
        c.roundRect(cx - s, cy - s, 2 * s, 2 * s, s * 0.15, fill=1, stroke=0)
        c.setFillColor(white)
        c.rect(cx - s * 0.18, cy - s * 0.6, s * 0.36, s * 1.2, fill=1, stroke=0)
        c.rect(cx - s * 0.6, cy - s * 0.18, s * 1.2, s * 0.36, fill=1, stroke=0)


def posters_pdf(path):
    W, H = A4
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle("Affiches sécurité chantier / Site safety posters — The Thinking Shelf")
    for kind, col, tfr, ten, lfr, len_ in POSTERS:
        c.setFillColor(HexColor("#" + col))
        c.rect(0, H - 70, W, 70, fill=1, stroke=0)
        c.rect(0, 0, W, 28, fill=1, stroke=0)
        c.setFillColor(white if kind != "warning" else black)
        c.setFont("DVB", 13)
        c.drawCentredString(W / 2, H - 42, "SÉCURITÉ CHANTIER  ·  SITE SAFETY")
        sign(c, kind, col, W / 2, H - 220, 120)
        y = H - 400
        for txt, font, size, color in ((tfr, "DVB", 30, black), (ten, "DVI", 20, HexColor("#555555"))):
            for ln in _wrap(c, txt, font, size, W - 80):
                c.setFont(font, size)
                c.setFillColor(color)
                c.drawCentredString(W / 2, y, ln)
                y -= size + 8
        y -= 14
        c.setStrokeColor(HexColor("#" + col))
        c.setLineWidth(3)
        c.line(60, y + 10, W - 60, y + 10)
        y -= 26
        for a, b in zip(lfr, len_):
            c.setFillColor(black)
            c.setFont("DVB", 21)
            c.drawCentredString(W / 2, y, a)
            c.setFont("DVI", 15)
            c.setFillColor(HexColor("#555555"))
            c.drawCentredString(W / 2, y - 22, b)
            y -= 64
        c.setFillColor(white if kind != "warning" else black)
        c.setFont("DV", 7.5)
        c.drawCentredString(W / 2, 11, "The Thinking Shelf — affiche à adapter à la réglementation locale / adapt to local regulations")
        c.showPage()
    c.save()


if __name__ == "__main__":
    for lang, nm in (("fr", "Check-lists-HSE-chantier-FR.docx"), ("en", "Site-HSE-checklists-EN.docx")):
        checklists_doc(lang).save(os.path.join(OUT, nm))
    register_xlsx(os.path.join(OUT, "Registre-incidents-HSE-FR-EN.xlsx"))
    posters_pdf(os.path.join(OUT, "Affiches-securite-A4-FR-EN.pdf"))
    print("done")
