"""P07 - Social Media Content Kit: content planner XLSX + Hook & Caption Library PDF"""
import re, html, random, datetime as dt
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
                                KeepTogether, NextPageTemplate)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from common import *
from p07_content import HOOKS, CAPTIONS, CTAS, WEEKLY

SLUG = "07-social-media-content-kit"
NAME = "Social-Media-Content-Planner"
PDFNAME = "Hook-and-Caption-Library.pdf"
ACC = PLUM
D = pdir(SLUG)
N = 500; R0 = 7; R1 = R0 + N - 1
NH = sum(len(v) for v in HOOKS.values()); NC = sum(len(v) for v in CAPTIONS.values())
PLATFORMS = ["Instagram", "TikTok", "Facebook", "Pinterest", "LinkedIn", "YouTube", "Threads / X", "Email newsletter"]
PILLARS = [("Educate", .30), ("Behind the scenes", .20), ("Community", .20), ("Promote", .20), ("Inspire", .10)]
FORMATS = ["Reel / short video", "Carousel", "Single image", "Story", "Text post", "Pin", "Live", "Long video", "Newsletter"]
STATUSES = ["Idea", "Drafting", "Ready", "Scheduled", "Posted", "Repurpose"]
CAL = "Calendar"
def rng(col): return f"{CAL}!${col}${R0}:${col}${R1}"


def pillar_of(idea):
    s = idea.lower()
    if re.search(r"behind|is made|workspace|process|packing|day in|tool|working on|sneak|time-lapse|unboxing", s): return "Behind the scenes"
    if re.search(r"customer|review|poll|thank|community|comment|collab|milestone|local|win", s): return "Community"
    if re.search(r"product spotlight|gift|new this|holiday|free resource|get the most|shipping|what's coming|plan for next", s): return "Promote"
    if re.search(r"tip|myth|tutorial|how to|checklist|faq|care|fix|choose|trend|comparison|steps|question", s): return "Educate"
    return "Inspire"


FMT_FOR = {"Educate": ["Carousel", "Reel / short video"], "Behind the scenes": ["Reel / short video", "Story"],
           "Community": ["Single image", "Story"], "Promote": ["Reel / short video", "Carousel"], "Inspire": ["Single image", "Text post"]}

# ---------------- example data ----------------
TOPICS = {
 "Educate": [("3 glazing mistakes beginners make", "3 glazing mistakes I see every week:"), ("How to care for handmade mugs", "Save this before you put your mug in the dishwasher."),
             ("Stoneware vs. earthenware", "Stoneware or earthenware - which one should you buy?"), ("Myth: handmade means fragile", "Myth: handmade pottery is fragile."),
             ("Centering clay in 60 seconds", "How to center clay in 60 seconds:"), ("Pottery terms explained", "The pottery terms you should know:")],
 "Behind the scenes": [("Kiln opening day", "Wait until you see the last one."), ("Trimming a bowl - time-lapse", "It took 4 tries to get this right."),
             ("Packing a fragile order", "Here's how we pack a mug so it survives the post."), ("Studio tour", "What's in my studio:"),
             ("Mixing a new glaze", "This started as a mistake.")],
 "Community": [("Customer photo of the week", "This order made my week."), ("Poll: next glaze colour", "Help us choose: sage or midnight?"),
             ("Thank you for 5k followers", "Small win, big feelings:"), ("Answer a comment: dishwasher-safe?", "You asked: is it dishwasher-safe?"),
             ("Workshop students' first bowls", "Meet the people who made their first bowl this week.")],
 "Promote": [("Restock: speckled mugs", "Back in stock - and it went fast last time."), ("Gift guide under $40", "The gift they'll actually use:"),
             ("Saturday wheel workshop", "Book your spot - only 6 wheels per class."), ("New collection: Dune", "Something new is coming on Friday..."),
             ("Holiday shipping deadlines", "Order by Dec 15 for delivery before the holidays.")],
 "Inspire": [("Why we make slow pottery", "Less plastic, more clay."), ("One year of the studio", "One year ago today, I signed the lease."),
             ("Quote: made by hand", "Good things take time. So does a mug.")],
}
PLAT_W = [("Instagram", 5), ("TikTok", 3), ("Pinterest", 2), ("Facebook", 1), ("Email newsletter", 1)]
PLAT_FMT = {"Instagram": ["Reel / short video", "Carousel", "Single image", "Story"], "TikTok": ["Reel / short video"], "Pinterest": ["Pin"],
            "Facebook": ["Single image", "Reel / short video"], "Email newsletter": ["Newsletter"]}
HASHSETS = [("Pottery core", "Instagram", "#pottery #ceramics #handmadepottery #potterylove #wheelthrown", 5),
            ("Mugs", "Instagram", "#handmademugs #mugshot #coffeemug #ceramicmug #slowliving", 5),
            ("Studio life", "Instagram", "#potterystudio #makersgonnamake #behindthescenes #claylife", 5),
            ("Local", "Instagram", "#shopsmall #shoplocal #smallbusiness #makersmarket", 5),
            ("TikTok pottery", "TikTok", "#pottery #potterytok #satisfying #ceramics", 5),
            ("Gifts", "Pinterest", "#giftideas #handmadegifts #giftsforher #homedecor", 10),
            ("Workshops", "Facebook", "#potteryclass #thingstodo #dateidea", 5)]


def example_rows():
    random.seed(7)
    rows = []; today = dt.date(2026, 12, 8)
    d = dt.date(2026, 1, 1); pil_cycle = []
    for p, w in PILLARS: pil_cycle += [p] * int(w * 10)
    k = 0; used = {p: 0 for p, _ in PILLARS}
    while d <= dt.date(2026, 12, 31):
        if d.weekday() in (0, 2, 4) or (d.weekday() == 1 and d.day % 2 == 0):
            pil = pil_cycle[k % len(pil_cycle)]; k += 1
            plat = random.choices([p for p, _ in PLAT_W], [w for _, w in PLAT_W])[0]
            fmt = random.choice(PLAT_FMT[plat])
            t, h = TOPICS[pil][used[pil] % len(TOPICS[pil])]; used[pil] += 1
            hs = next((n for n, pl, _, _ in HASHSETS if pl == plat), "Pottery core")
            if d <= today: st = "Posted"
            elif d <= dt.date(2026, 12, 20): st = "Scheduled"
            elif d <= dt.date(2026, 12, 26): st = "Ready"
            else: st = "Drafting"
            cta = {"Educate": "Save this for later.", "Behind the scenes": "Follow for more studio days.", "Community": "Tell me in the comments!",
                   "Promote": "Tap the link in bio to shop.", "Inspire": "Share with a friend who needs it."}[pil]
            met = [None] * 7
            if st == "Posted":
                g = 1 + (d.month - 1) * 0.09
                base = {"Instagram": 900, "TikTok": 1600, "Pinterest": 700, "Facebook": 400, "Email newsletter": 600}[plat]
                if fmt == "Reel / short video": base *= 1.6
                reach = int(base * g * random.uniform(0.6, 1.5))
                likes = int(reach * random.uniform(0.03, 0.07)); com = int(reach * random.uniform(0.002, 0.008))
                sh = int(reach * random.uniform(0.002, 0.01)); sv = int(reach * random.uniform(0.004, 0.02) * (2 if pil == "Educate" else 1))
                cl = int(reach * random.uniform(0.002, 0.01) * (3 if pil == "Promote" else 1)); fol = int(reach * random.uniform(0.001, 0.006))
                if plat == "Email newsletter": likes, sh, sv = 0, 0, 0
                met = [reach, likes, com, sh, sv, cl, fol]
            rows.append([d, plat, pil, fmt, t, h, "Draft caption in Hook Bank style; add 1 tip + 1 question." if st != "Posted" else "Posted - see link.",
                         cta, hs, st, None] + met)
        d += dt.timedelta(days=1)
    for t, pil in [("Glaze test tiles reveal", "Behind the scenes"), ("Mug vs. tumbler: what to gift", "Educate"), ("Valentine's two-mug set", "Promote"),
                   ("Ask me anything: pottery edition", "Community"), ("Winter studio playlist", "Inspire"), ("How to start pottery at home", "Educate")]:
        rows.append([None, "Instagram", pil, "Carousel", t, None, None, None, None, "Idea", None] + [None] * 7)
    return rows


# ---------------- workbook ----------------
def build(example):
    wb = Workbook(); wb.remove(wb.active)
    # Setup
    s = wb.create_sheet("Setup")
    sheet_title(s, "Setup", "Your brand, platforms, content pillars and formats. Every dropdown in the planner reads from here.", ACC, 9)
    widths(s, {"A": 24, "B": 22, "C": 3, "D": 22, "E": 13, "F": 3, "G": 22, "H": 3, "I": 16})
    for i, (lab, v, fmt) in enumerate([("Brand / account", "Juniper & Clay Studio" if example else None, None),
                                       ("Plan start month", dt.date(2026, 1, 1) if example else None, MON),
                                       ("Posting goal (posts / week)", 3 if example else None, "0")]):
        s.cell(row=5 + i, column=1, value=lab).font = font(10, True); style_input(s.cell(row=5 + i, column=2, value=v), fmt)
    dv_date(s, "B6"); dv_decimal(s, "B7", 0, 100)
    header_row(s, 10, ["Platforms"], ACC, 1); header_row(s, 10, ["Content pillars", "Target share"], ACC, 4)
    header_row(s, 10, ["Formats"], ACC, 7); header_row(s, 10, ["Status (fixed)"], INK, 9)
    for i in range(10): style_input(s.cell(row=11 + i, column=1, value=PLATFORMS[i] if i < len(PLATFORMS) else None))
    for i in range(8):
        p, w = PILLARS[i] if i < len(PILLARS) else (None, None)
        style_input(s.cell(row=11 + i, column=4, value=p)); style_input(s.cell(row=11 + i, column=5, value=w), PCT, "right")
    s.cell(row=19, column=4, value="Total (aim for 100%)").font = font(10, True)
    c = s.cell(row=19, column=5, value="=SUM(E11:E18)"); style_calc(c, PCT, True, SAND)
    s.conditional_formatting.add("E19", FormulaRule(formula=["ROUND(E19,4)<>1"], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    dv_decimal(s, "E11:E18", 0, 1)
    for i in range(12): style_input(s.cell(row=11 + i, column=7, value=FORMATS[i] if i < len(FORMATS) else None))
    for i, st in enumerate(STATUSES): style_calc(s.cell(row=11 + i, column=9, value=st))
    s.cell(row=24, column=1, value="Tip: rename platforms, pillars and formats to fit your brand. Statuses are fixed because the dashboard counts them.").font = font(9, False, GREY, True)
    print_setup(s, False); protect(s)

    # Calendar
    c_ = wb.create_sheet(CAL)
    sheet_title(c_, "Content Calendar", "One row per post. Plan on the left, add results on the right after posting.", ACC, 21)
    heads = ["Date", "Day", "Platform", "Pillar", "Format", "Topic / idea", "Hook (first line)", "Caption notes", "CTA", "Hashtag set", "Status",
             "Link / file", "Reach", "Likes", "Comments", "Shares", "Saves", "Link clicks", "New followers", "Engagements", "Engage. rate", "rank"]
    header_row(c_, 6, heads, ACC)
    for col in range(13, 20): c_.cell(row=6, column=col).fill = fill(INK)
    for col in range(20, 23): c_.cell(row=6, column=col).fill = fill(GREY)
    c_.cell(row=5, column=13, value="RESULTS (fill after posting)").font = font(9, True, INK)
    widths(c_, {"A": 12, "B": 6, "C": 14, "D": 16, "E": 16, "F": 30, "G": 34, "H": 30, "I": 22, "J": 15, "K": 11, "L": 14,
                "M": 9, "N": 8, "O": 9, "P": 8, "Q": 8, "R": 8, "S": 9, "T": 10, "U": 9, "V": 6})
    rows = example_rows() if example else []
    for i in range(N):
        r = R0 + i; v = rows[i] if i < len(rows) else [None] * 18
        for j, col in enumerate([1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
            style_input(c_.cell(row=r, column=col, value=v[j]), DATE if col == 1 else None)
        for j, col in enumerate(range(13, 20)):
            style_input(c_.cell(row=r, column=col, value=v[11 + j]), "#,##0", "right")
        style_calc(c_.cell(row=r, column=2, value=f'=IF(A{r}="","",TEXT(A{r},"ddd"))'), align="center")
        style_calc(c_.cell(row=r, column=20, value=f'=IF(COUNT(N{r}:Q{r})=0,"",SUM(N{r}:Q{r}))'), "#,##0")
        style_calc(c_.cell(row=r, column=21, value=f'=IF(OR(T{r}="",N(M{r})=0),"",T{r}/M{r})'), PCT)
        style_calc(c_.cell(row=r, column=22, value=f'=IF(T{r}="","",T{r}+ROW()/1000000)'), "0.00")
    c_.column_dimensions["V"].hidden = True
    dv_date(c_, f"A{R0}:A{R1}"); dv_decimal(c_, f"M{R0}:S{R1}", 0, 1e9)
    dv_list(c_, "=Setup!$A$11:$A$20", f"C{R0}:C{R1}"); dv_list(c_, "=Setup!$D$11:$D$18", f"D{R0}:D{R1}")
    dv_list(c_, "=Setup!$G$11:$G$22", f"E{R0}:E{R1}"); dv_list(c_, "=Hashtags!$A$7:$A$36", f"J{R0}:J{R1}")
    dv_list(c_, "=Setup!$I$11:$I$16", f"K{R0}:K{R1}")
    for st, col in [("Posted", "D8EBDD"), ("Scheduled", "DCE7F5"), ("Ready", "FFF1C9"), ("Drafting", "F7E1D5"), ("Idea", "EEEAE4"), ("Repurpose", "EADCEB")]:
        c_.conditional_formatting.add(f"K{R0}:K{R1}", CellIsRule(operator="equal", formula=[f'"{st}"'], fill=fill(col)))
    c_.conditional_formatting.add(f"U{R0}:U{R1}", DataBarRule(start_type="num", start_value=0, end_type="max", color="B79AB8"))
    c_.freeze_panes = "C7"; c_.auto_filter.ref = f"A6:U{R1}"
    print_setup(c_, True, f"A1:U{R1}", "6:6"); protect(c_)

    # Hashtags
    h = wb.create_sheet("Hashtags")
    sheet_title(h, "Hashtag Bank", "Save tested hashtag sets once, pick them by name in the calendar.", ACC, 6)
    header_row(h, 6, ["Set name", "Platform", "Hashtags (separate with spaces)", "# count", "Max you want", "Notes"], ACC)
    widths(h, {"A": 20, "B": 16, "C": 70, "D": 9, "E": 11, "F": 30})
    for i in range(30):
        r = 7 + i; v = HASHSETS[i] if example and i < len(HASHSETS) else (None, None, None, None)
        style_input(h.cell(row=r, column=1, value=v[0])); style_input(h.cell(row=r, column=2, value=v[1]))
        style_input(h.cell(row=r, column=3, value=v[2])); style_input(h.cell(row=r, column=5, value=v[3]), "0", "center")
        style_input(h.cell(row=r, column=6))
        style_calc(h.cell(row=r, column=4, value=f'=IF(C{r}="","",LEN(C{r})-LEN(SUBSTITUTE(C{r},"#","")))'), "0", align="center")
    dv_list(h, "=Setup!$A$11:$A$20", "B7:B36"); dv_decimal(h, "E7:E36", 0, 100)
    h.conditional_formatting.add("D7:D36", FormulaRule(formula=['AND(D7<>"",E7<>"",D7>E7)'], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    h.cell(row=38, column=1, value="Hashtag rules change often - check each platform's current limit and type it in 'Max you want'. Red = over your max.").font = font(9, False, GREY, True)
    print_setup(h, True); protect(h)

    # Analytics
    a = wb.create_sheet("Analytics")
    sheet_title(a, "Analytics", "Automatic. Monthly trend, plus what works best by platform, pillar and format (posts with status 'Posted').", ACC, 8)
    widths(a, {"A": 22, "B": 12, "C": 12, "D": 13, "E": 13, "F": 12, "G": 12, "H": 13})
    a["A5"] = "Plan starts"; a["A5"].font = font(10, True)
    c = a.cell(row=5, column=2, value='=IF(Setup!B6="",DATE(YEAR(TODAY()),1,1),DATE(YEAR(Setup!B6),MONTH(Setup!B6),1))'); style_calc(c, MON, True, SAND)
    D_, S_, M_, T_, R_, SF = rng("A"), rng("K"), rng("M"), rng("T"), rng("R"), rng("S")
    header_row(a, 7, ["Month", "Planned", "Posted", "Reach", "Engagements", "Engage. rate", "Link clicks", "New followers"], ACC)
    for i in range(12):
        r = 8 + i
        style_calc(a.cell(row=r, column=1, value=f"=EDATE($B$5,{i})"), MON)
        crit = f'{D_},">="&$A{r},{D_},"<"&EDATE($A{r},1)'
        style_calc(a.cell(row=r, column=2, value=f"=COUNTIFS({crit})"), "0")
        style_calc(a.cell(row=r, column=3, value=f'=COUNTIFS({crit},{S_},"Posted")'), "0")
        for col, src in [(4, M_), (5, T_), (7, R_), (8, SF)]:
            style_calc(a.cell(row=r, column=col, value=f'=SUMIFS({src},{crit},{S_},"Posted")'), "#,##0")
        style_calc(a.cell(row=r, column=6, value=f'=IF(D{r}=0,"",E{r}/D{r})'), PCT)
    style_calc(a.cell(row=20, column=1, value="Total"), None, True, SAND)
    for col in "BCDEGH":
        style_calc(a[f"{col}20"], "#,##0", True, SAND); a[f"{col}20"] = f"=SUM({col}8:{col}19)"
    style_calc(a["F20"], PCT, True, SAND); a["F20"] = '=IF(D20=0,"",E20/D20)'

    def block(top, title, src_rng, n, src_col):
        header_row(a, top, [title, "Posts", "Reach", "Engagements", "Engage. rate", "Avg reach / post", "Link clicks", "New followers"], ACC)
        for i in range(n):
            r = top + 1 + i
            style_calc(a.cell(row=r, column=1, value=f'=IF({src_rng}{11+i}="","",{src_rng}{11+i})'))
            cr = f'{rng(src_col)},$A{r},{S_},"Posted"'
            style_calc(a.cell(row=r, column=2, value=f'=IF($A{r}="","",COUNTIFS({cr}))'), "0")
            for col, src in [(3, M_), (4, T_), (7, R_), (8, SF)]:
                style_calc(a.cell(row=r, column=col, value=f'=IF($A{r}="","",SUMIFS({src},{cr}))'), "#,##0")
            style_calc(a.cell(row=r, column=5, value=f'=IF(OR($A{r}="",N(C{r})=0),"",D{r}/C{r})'), PCT)
            style_calc(a.cell(row=r, column=6, value=f'=IF(OR($A{r}="",N(B{r})=0),"",C{r}/B{r})'), "#,##0")
        a.conditional_formatting.add(f"E{top+1}:E{top+n}", DataBarRule(start_type="num", start_value=0, end_type="max", color="B79AB8"))
    block(23, "Platform", "Setup!$A$", 10, "C")
    block(35, "Pillar", "Setup!$D$", 8, "D")
    block(45, "Format", "Setup!$G$", 12, "E")
    header_row(a, 59, ["Top 5 posts", "Date", "Platform", "Engagements", "Engage. rate", "Reach", "Topic", ""], ACC)
    a.merge_cells("G59:H59")
    for k in range(5):
        r = 60 + k
        style_calc(a.cell(row=r, column=1, value=f"#{k+1}"), None, True)
        m = f"MATCH(LARGE({rng('V')},{k+1}),{rng('V')},0)"
        for col, src, fmt in [(2, "A", DATE), (3, "C", None), (4, "T", "#,##0"), (5, "U", PCT), (6, "M", "#,##0"), (7, "F", None)]:
            style_calc(a.cell(row=r, column=col, value=f'=IFERROR(INDEX({rng(src)},{m}),"")'), fmt)
        a.merge_cells(f"G{r}:H{r}")
    ch = LineChart(); ch.title = "Reach and engagements by month"; ch.height = 7.5; ch.width = 17
    ch.add_data(Reference(a, min_col=4, max_col=5, min_row=7, max_row=19), titles_from_data=True)
    ch.set_categories(Reference(a, min_col=1, min_row=8, max_row=19)); ch.x_axis.number_format = "mmm"
    for x in (ch.legend, ch.title): x.overlay = False
    ch.legend.position = "b"; ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False; ch.y_axis.scaling.min = 0
    [setattr(x, "smooth", False) for x in ch.series]; ch.series[0].graphicalProperties.line.solidFill = ACC; ch.series[1].graphicalProperties.line.solidFill = TERRA
    a.add_chart(ch, "J7")
    b = BarChart(); b.type = "bar"; b.title = "Engagement rate by pillar"; b.height = 7.5; b.width = 17
    b.add_data(Reference(a, min_col=5, min_row=35, max_row=40), titles_from_data=True)
    b.set_categories(Reference(a, min_col=1, min_row=36, max_row=40)); b.legend = None
    b.title.overlay = False; b.roundedCorners = False; b.x_axis.delete = False; b.y_axis.delete = False; b.y_axis.number_format = "0%"
    b.series[0].graphicalProperties.solidFill = ACC; b.y_axis.scaling.min = 0
    a.add_chart(b, "J23")
    print_setup(a, True, "A1:S65", fit_height=1); protect(a)

    # Month grid
    g = wb.create_sheet("Month Grid")
    sheet_title(g, "Month at a Glance", "Pick a month - see what is planned each day (first post shown, + more).", ACC, 8)
    widths(g, {"A": 3, **{L(c): 24 for c in range(2, 9)}})
    g["B5"] = "Month to show"; g["B5"].font = font(10, True)
    style_input(g["C5"], MON); g["C5"].value = dt.date(2026, 12, 1) if example else None; dv_date(g, "C5")
    g["D5"] = "Showing:"; g["D5"].font = font(10, True); g["D5"].alignment = Alignment(horizontal="right")
    g["E5"] = '=IF(C5="",IF(Setup!B6="",DATE(YEAR(TODAY()),MONTH(TODAY()),1),DATE(YEAR(Setup!B6),MONTH(Setup!B6),1)),DATE(YEAR(C5),MONTH(C5),1))'
    style_calc(g["E5"], 'mmmm yyyy', True, SAND)
    header_row(g, 7, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], ACC, 2, 22)
    for w in range(6):
        rd, rc = 8 + w * 2, 9 + w * 2
        for d in range(7):
            col = L(2 + d)
            c = g[f"{col}{rd}"]; c.value = f"=$E$5-WEEKDAY($E$5,2)+1+{7*w+d}"; c.number_format = "d"
            c.font = font(11, True); c.alignment = Alignment(horizontal="left", vertical="top"); c.fill = fill(SAND); c.border = BORDER
            n = f"COUNTIF({rng('A')},{col}{rd})"; m = f"MATCH({col}{rd},{rng('A')},0)"
            c2 = g[f"{col}{rc}"]
            c2.value = (f'=IF({n}=0,"",INDEX({rng("C")},{m})&": "&INDEX({rng("F")},{m})&" ("&INDEX({rng("K")},{m})&")"'
                        f'&IF({n}>1,CHAR(10)&"+"&({n}-1)&" more",""))')
            c2.font = font(9); c2.alignment = Alignment(wrap_text=True, vertical="top"); c2.border = BORDER
        g.row_dimensions[rc].height = 62
    g.conditional_formatting.add("B8:H19", FormulaRule(formula=["AND(ISNUMBER(B8),MONTH(B8)<>MONTH($E$5))"], font=Font(color="C9C3B8")))
    g.conditional_formatting.add("B8:H19", FormulaRule(formula=['AND(NOT(ISNUMBER(B8)),B8<>"")'], fill=fill("F1E8F1")))
    print_setup(g, True, "A1:H19"); protect(g)

    # Dashboard
    db = wb.create_sheet("Dashboard", 0)
    sheet_title(db, "Content Dashboard", "Pick a month. Everything updates from the Calendar.", ACC, 11)
    widths(db, {"A": 3, "B": 20, "C": 14, "D": 14, "E": 14, "F": 3, "G": 18, "H": 12, "I": 12, "J": 12, "K": 12})
    db["B5"] = "Month to show"; db["B5"].font = font(10, True)
    style_input(db["C5"], MON); db["C5"].value = dt.date(2026, 11, 1) if example else None; dv_date(db, "C5")
    db["D5"] = "Showing:"; db["D5"].font = font(10, True); db["D5"].alignment = Alignment(horizontal="right")
    db["E5"] = '=IF(C5="",IF(Setup!B6="",DATE(YEAR(TODAY()),MONTH(TODAY()),1),DATE(YEAR(Setup!B6),MONTH(Setup!B6),1)),DATE(YEAR(C5),MONTH(C5),1))'
    style_calc(db["E5"], "mmmm yyyy", True, SAND)
    D_ = rng("A"); crit = f'{D_},">="&$E$5,{D_},"<"&EDATE($E$5,1)'
    tiles = [("Planned", f"=COUNTIFS({crit})", "0"), ("Posted", f'=COUNTIFS({crit},{S_},"Posted")', "0"),
             ("Scheduled", f'=COUNTIFS({crit},{S_},"Scheduled")', "0"), ("Drafting + ready", f'=COUNTIFS({crit},{S_},"Drafting")+COUNTIFS({crit},{S_},"Ready")', "0"),
             ("Reach", f'=SUMIFS({M_},{crit},{S_},"Posted")', "#,##0"), ("Engagement rate", f'=IFERROR(SUMIFS({T_},{crit},{S_},"Posted")/SUMIFS({M_},{crit},{S_},"Posted"),"")', PCT),
             ("New followers", f'=SUMIFS({SF},{crit},{S_},"Posted")', "#,##0"), ("Ideas waiting", f'=COUNTIF({S_},"Idea")', "0")]
    pos = ["B", "C", "D", "E", "G", "H", "I", "J"]
    for (lab, f, fmt), col in zip(tiles, pos):
        c = db[f"{col}7"]; c.value = lab; c.font = font(9, True, "FFFFFF"); c.fill = fill(ACC); c.alignment = Alignment(horizontal="center", wrap_text=True)
        c = db[f"{col}8"]; c.value = f; style_calc(c, fmt, True, CREAM, "center"); c.font = Font(name=F, size=16, bold=True, color=INK)
    db.row_dimensions[8].height = 32
    db["B9"] = "Monthly goal"; db["B9"].font = font(9, False, GREY, True)
    db["C9"] = '=IF(Setup!B7="","",ROUND(Setup!B7*DAY(EOMONTH($E$5,0))/7,0))'; style_calc(db["C9"], "0", False, None, "center")
    db["D9"] = '=IF(C9="","",IF(B8>=C9,"On track","Add "&(C9-B8)&" more"))'; style_calc(db["D9"], None, True, None, "center")
    db.merge_cells("D9:E9")
    db.conditional_formatting.add("D9", FormulaRule(formula=['D9="On track"'], font=Font(color="2E7D4F", bold=True)))
    db.conditional_formatting.add("D9", FormulaRule(formula=['LEFT(D9,3)="Add"'], font=Font(color="C0392B", bold=True)))
    header_row(db, 11, ["Pillar mix", "Planned", "Share", "Target"], ACC, 2)
    for i in range(8):
        r = 12 + i
        style_calc(db.cell(row=r, column=2, value=f'=IF(Setup!D{11+i}="","",Setup!D{11+i})'))
        style_calc(db.cell(row=r, column=3, value=f'=IF(B{r}="","",COUNTIFS({crit},{rng("D")},B{r}))'), "0", align="center")
        style_calc(db.cell(row=r, column=4, value=f'=IF(OR(B{r}="",N($B$8)=0),"",C{r}/$B$8)'), PCT)
        style_calc(db.cell(row=r, column=5, value=f'=IF(B{r}="","",Setup!E{11+i})'), PCT)
    db.conditional_formatting.add("D12:D19", FormulaRule(formula=['AND(D12<>"",E12<>"",ABS(D12-E12)>0.1)'], font=Font(color="C0392B", bold=True)))
    header_row(db, 11, ["Platform", "Planned", "Posted", "Reach", "Engage. rate"], ACC, 7)
    for i in range(10):
        r = 12 + i
        style_calc(db.cell(row=r, column=7, value=f'=IF(Setup!A{11+i}="","",Setup!A{11+i})'))
        cp = f'{crit},{rng("C")},$G{r}'
        style_calc(db.cell(row=r, column=8, value=f'=IF(G{r}="","",COUNTIFS({cp}))'), "0", align="center")
        style_calc(db.cell(row=r, column=9, value=f'=IF(G{r}="","",COUNTIFS({cp},{S_},"Posted"))'), "0", align="center")
        style_calc(db.cell(row=r, column=10, value=f'=IF(G{r}="","",SUMIFS({M_},{cp},{S_},"Posted"))'), "#,##0")
        style_calc(db.cell(row=r, column=11, value=f'=IF(OR(G{r}="",N(J{r})=0),"",SUMIFS({T_},{cp},{S_},"Posted")/J{r})'), PCT)
    bc = BarChart(); bc.type = "bar"; bc.title = "Pillar mix: planned share vs. target"; bc.height = 7.5; bc.width = 12
    bc.add_data(Reference(db, min_col=4, max_col=5, min_row=11, max_row=16), titles_from_data=True)
    bc.set_categories(Reference(db, min_col=2, min_row=12, max_row=16))
    bc.title.overlay = False; bc.legend.overlay = False; bc.legend.position = "b"; bc.roundedCorners = False
    bc.x_axis.delete = False; bc.y_axis.delete = False; bc.y_axis.number_format = "0%"; bc.y_axis.scaling.min = 0
    bc.series[0].graphicalProperties.solidFill = ACC; bc.series[1].graphicalProperties.solidFill = "D9C6D9"
    db.add_chart(bc, "B23")
    db["G24"] = "How to read this"; db["G24"].font = font(10, True, ACC)
    for i, t in enumerate(["Share in red = more than 10 points away from your target mix.", "Engagement = likes + comments + shares + saves.",
                           "Engagement rate = engagement / reach (posts marked Posted).", "Change the month in C5 - or leave it empty to start at your plan month."]):
        db.cell(row=25 + i, column=7, value=t).font = font(9, False, INK)
    print_setup(db, True, "A1:K40", fit_height=1); protect(db)

    # Hook bank
    hb = wb.create_sheet("Hook Bank")
    sheet_title(hb, "Hook & Caption Bank", f"{NH} hooks, {NC} caption templates, {len(CTAS)} CTAs and {len(WEEKLY)} weekly ideas. Filter, star, rewrite.", ACC, 6)
    header_row(hb, 6, ["#", "Type", "Category", "Template (replace the [BRACKETS])", "Favourite?", "My version"], ACC)
    widths(hb, {"A": 7, "B": 12, "C": 18, "D": 80, "E": 11, "F": 50})
    items = []
    for cat, v in HOOKS.items(): items += [("Hook", cat, x) for x in v]
    for cat, v in CAPTIONS.items(): items += [("Caption", cat, x) for x in v]
    items += [("CTA", "Call to action", x) for x in CTAS]
    items += [("Weekly idea", pillar_of(x), f"Week {i+1}: {x}") for i, x in enumerate(WEEKLY)]
    for i, (t, cat, txt) in enumerate(items):
        r = 7 + i
        for col, v in enumerate([f"{i+1:03d}", t, cat, txt], 1):
            cc = hb.cell(row=r, column=col, value=v); style_calc(cc); cc.alignment = Alignment(wrap_text=True, vertical="top")
        style_input(hb.cell(row=r, column=5), None, "center"); style_input(hb.cell(row=r, column=6))
        hb.cell(row=r, column=6).alignment = Alignment(wrap_text=True, vertical="top")
        hb.row_dimensions[r].height = 15 * (txt.count("\n") + len(txt) // 85 + 1) + 3
    last = 6 + len(items)
    dv_list(hb, '"Yes,Try next"', f"E7:E{last}")
    hb.conditional_formatting.add(f"A7:F{last}", FormulaRule(formula=['$E7="Yes"'], fill=fill("FFF1C9")))
    hb.freeze_panes = "D7"; hb.auto_filter.ref = f"A6:F{last}"
    print_setup(hb, True, None, "6:6"); protect(hb)

    wb._sheets = [wb["Dashboard"], wb[CAL], wb["Month Grid"], wb["Analytics"], wb["Hashtags"], wb["Hook Bank"], wb["Setup"]]
    guide_sheet(wb, "Social Media Content Planner", "Plan a year of posts, track what works, and never stare at a blank caption again.", ACC, [
        ("Start in 3 steps", ["1. Setup: type your brand, plan start month and weekly goal. Rename platforms, content pillars (with target %) and formats.",
                              "2. Calendar: one row per post - date, platform, pillar, format, topic, hook, CTA, hashtag set and status. Use the Hook Bank for ideas.",
                              "3. After posting: set Status to 'Posted' and add reach, likes, comments, shares, saves, clicks and new followers."]),
        ("What updates by itself", ["Dashboard: month KPIs, goal check, pillar mix vs. target, per-platform results.",
                                    "Month Grid: a calendar view of any month.", "Analytics: 12-month trend, best platform, pillar and format, top 5 posts."]),
        ("Tips", ["Batch: plan a whole month in one sitting with the 52 weekly ideas in the Hook Bank (one per week of the year).",
                  "Use Google Sheets to share the plan with a VA or team (File > Save as Google Sheets).",
                  "Results are only as good as what you type in - take numbers from each platform's insights page.",
                  "Sheets are protected without a password so formulas stay safe (Review > Unprotect Sheet to customise)."]),
    ])
    wb.active = 0
    return wb


# ---------------- PDF ----------------
def hl(s, col):
    s = html.escape(s)
    return re.sub(r"\[([^\]]+)\]", lambda m: f'<font color="#{col}"><b>[{m.group(1)}]</b></font>', s)


PAGES = {}
class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("sec", "sub2"):
            txt = f.getPlainText(); key = "k_" + re.sub(r"\W", "_", txt); lvl = 0 if f.style.name == "sec" else 1
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(txt, key, lvl, lvl == 1)
            self.notify("TOCEntry", (lvl, txt, self.page, key)); PAGES.setdefault(txt, self.page)


def mark(txt, lvl=0):
    return Paragraph(html.escape(txt), ParagraphStyle("sec" if lvl == 0 else "sub2", fontName="Body", fontSize=1, leading=1, textColor=rl("FFFFFF")))


CC = [PLUM, TERRA, SKY, SAGE, "B5894E", ROSE, "4A8F8C", "8E6C9C"]


def build_pdf(path):
    register_fonts()
    st = dict(body=ParagraphStyle("body", fontName="Body", fontSize=10.5, leading=15, textColor=rl(INK), spaceAfter=6),
              h1=ParagraphStyle("h1", fontName="Head-Bold", fontSize=24, leading=29, textColor=rl(INK), spaceAfter=8),
              h2=ParagraphStyle("h2", fontName="Head-Bold", fontSize=15, leading=19, textColor=rl(ACC), spaceBefore=10, spaceAfter=6),
              band=ParagraphStyle("band", fontName="Head-Bold", fontSize=22, leading=26, textColor=rl("FFFFFF")),
              cell=ParagraphStyle("cell", fontName="Body", fontSize=10.3, leading=13.5, textColor=rl(INK)),
              num=ParagraphStyle("num", fontName="Body-Bold", fontSize=9, leading=13.5, textColor=rl(GREY)),
              cap=ParagraphStyle("cap", fontName="Body", fontSize=10, leading=14, textColor=rl(INK)))
    def cover(c, d):
        c.saveState(); c.setFillColor(rl(INK)); c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(rl(ACC)); c.circle(W * 0.98, H * 0.86, 250, stroke=0, fill=1)
        c.setFillColor(rl(TERRA)); c.circle(W * 0.9, -20, 110, stroke=0, fill=1)
        c.setFillColor(rl("FFFFFF")); c.setFont("Body-Bold", 12); c.drawString(72, H - 120, BRAND.upper())
        c.setFont("Head-Bold", 46); c.drawString(70, H - 230, "The Hook &"); c.drawString(70, H - 284, "Caption Library")
        c.setFont("Body", 17); c.setFillColor(rl("E8E2D6"))
        c.drawString(72, H - 332, f"{NH} hooks  |  {NC} caption templates  |  {len(CTAS)} CTAs")
        c.drawString(72, H - 356, f"{len(WEEKLY)} weekly content ideas  |  planning worksheets")
        c.setFont("Body-Bold", 12); c.setFillColor(rl(MUSTARD))
        c.drawString(72, H - 404, "For Instagram, TikTok, Facebook, Pinterest, LinkedIn, Threads and email")
        y = 300
        for i, k in enumerate(list(HOOKS)):
            c.setFillColor(rl(CC[i])); c.roundRect(72, y - i * 19, 10, 10, 2, stroke=0, fill=1)
            c.setFillColor(rl("FFFFFF")); c.setFont("Body", 11); c.drawString(92, y - i * 19 + 1, f"{k} hooks")
        c.restoreState()
    def page(c, d):
        c.saveState(); c.setFillColor(rl(ACC)); c.rect(0, H - 8, W, 8, stroke=0, fill=1)
        c.setFont("Body", 8.5); c.setFillColor(rl(GREY))
        c.drawString(0.75 * inch, 0.5 * inch, f"{BRAND}  |  The Hook & Caption Library"); c.drawRightString(W - 0.75 * inch, 0.5 * inch, f"Page {d.page}")
        c.restoreState()
    W, H = LETTER
    doc = Doc(str(path), pagesize=LETTER, leftMargin=0.8 * inch, rightMargin=0.8 * inch, topMargin=0.8 * inch, bottomMargin=0.8 * inch,
              title="The Hook & Caption Library", author=BRAND)
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="cover", frames=[fr], onPage=cover), PageTemplate(id="p", frames=[fr], onPage=page)])
    Wd = doc.width
    def band(txt, sub, col):
        t = Table([[Paragraph(html.escape(txt), st["band"])], [Paragraph(sub, ParagraphStyle("x", fontName="Body", fontSize=11, leading=14, textColor=rl("FFFFFF")))]], colWidths=[Wd])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), rl(col)), ("LEFTPADDING", (0, 0), (-1, -1), 16),
                               ("TOPPADDING", (0, 0), (0, 0), 16), ("BOTTOMPADDING", (0, -1), (-1, -1), 14)]))
        return t
    def grid(rows, cw, head=None, zebra=True):
        data = ([[Paragraph(x, ParagraphStyle("hh", fontName="Body-Bold", fontSize=9.5, leading=12, textColor=rl("FFFFFF"))) for x in head]] if head else []) + rows
        t = Table(data, colWidths=[w * Wd for w in cw], repeatRows=1 if head else 0)
        sty = [("GRID", (0, 0), (-1, -1), 0.4, rl(LINE)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
               ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]
        if head: sty.append(("BACKGROUND", (0, 0), (-1, 0), rl(INK)))
        if zebra: sty.append(("ROWBACKGROUNDS", (0, 1 if head else 0), (-1, -1), [rl("FFFFFF"), rl(CREAM)]))
        t.setStyle(TableStyle(sty)); return t
    s = [NextPageTemplate("p"), PageBreak(), Paragraph("Contents", st["h1"])]
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle("t0", fontName="Body-Bold", fontSize=12, leading=19, textColor=rl(INK)),
                       ParagraphStyle("t1", fontName="Body", fontSize=10.5, leading=15, leftIndent=18, textColor=rl(INK))]
    s += [toc, PageBreak()]
    # how to
    s += [mark("How to use this library"), Paragraph("How to use this library", st["h1"]),
          Paragraph("Every good post has three parts: a <b>hook</b> that stops the scroll, a <b>body</b> that delivers on the hook, and a <b>call to action</b> "
                    "that tells people what to do next. This library gives you a starting point for each part. Replace the parts in "
                    f"<font color='#{TERRA}'><b>[BRACKETS]</b></font> with your own words - specific details (numbers, names, places) make any template feel like you.", st["body"]),
          Paragraph("The 3-part post formula", st["h2"]),
          grid([[Paragraph("<b>Hook</b>", st["cell"]), Paragraph("First line or first 2 seconds. Promise one clear thing.", st["cell"]), Paragraph("3 glazing mistakes I see every week:", st["cell"])],
                [Paragraph("<b>Body</b>", st["cell"]), Paragraph("Deliver the promise fast. Short lines, one idea each.", st["cell"]), Paragraph("1. Too thick... 2. ... 3. ...", st["cell"])],
                [Paragraph("<b>CTA</b>", st["cell"]), Paragraph("One action only. Match it to the goal of the post.", st["cell"]), Paragraph("Save this for your next firing.", st["cell"])]],
               [0.14, 0.48, 0.38], ["Part", "Job", "Example"]),
          Paragraph("Content pillars: what to post about", st["h2"]),
          Paragraph("Pick 4-5 themes you rotate through, so your feed has variety without guesswork. A common starting mix (adjust it to your goals):", st["body"]),
          grid([[Paragraph(f"<b>{p}</b>", st["cell"]), Paragraph(f"{int(w*100)}%", st["cell"]), Paragraph(t, st["cell"])] for (p, w), t in zip(PILLARS, [
              "Tips, how-tos, myths, answers to questions. Builds trust and gets saves.", "Process, workspace, people, packing orders. Builds connection.",
              "Questions, polls, customer stories, thank-yous. Builds conversation.", "Products, offers, launches, restocks. Turns followers into customers.",
              "Values, stories, milestones, quotes. Builds the brand."])], [0.24, 0.1, 0.66], ["Pillar", "Mix", "What it covers"]),
          Paragraph("Batch a month in about two hours", st["h2"]),
          grid([[Paragraph(f"<b>{a}</b>", st["cell"]), Paragraph(b, st["cell"])] for a, b in [
              ("20 min", "Pick 4 weekly ideas (section 4) and decide which pillar and format each post uses."),
              ("30 min", "Choose a hook for every post (section 1). Write 2 options and keep the stronger one."),
              ("45 min", "Draft captions with the templates (section 2). Add one CTA each (section 3)."),
              ("25 min", "Put everything in the Content Planner spreadsheet, set status to Ready or Scheduled.")]], [0.15, 0.85]),
          Spacer(1, 8),
          Paragraph("<i>Honest note: no template can guarantee views, followers or sales. Results depend on your niche, consistency, offer and each platform's "
                    "algorithm. Use these as a starting point and keep what works for your audience.</i>", st["body"]), PageBreak()]
    # hooks
    s += [mark(f"1. {NH} scroll-stopping hooks"), Paragraph(f"1. {NH} scroll-stopping hooks", st["h1"]),
          Paragraph("Use a hook as the first line of a caption, the on-screen text in the first 2 seconds of a video, or the title of a pin or carousel.", st["body"])]
    n = 0
    for i, (cat, items) in enumerate(HOOKS.items()):
        rows = []
        for x in items:
            n += 1; rows.append([Paragraph(f"H{n:03d}", st["num"]), Paragraph(hl(x, CC[i]), st["cell"])])
        s += [KeepTogether([mark(f"{cat} hooks", 1), band(f"{cat} hooks", f"H{n-len(items)+1:03d} - H{n:03d}", CC[i]), Spacer(1, 4), grid(rows, [0.11, 0.89])]), Spacer(1, 14)]
    s.append(PageBreak())
    # captions
    s += [mark(f"2. {NC} caption templates"), Paragraph(f"2. {NC} caption templates", st["h1"]),
          Paragraph("Start from a template, then cut anything that doesn't sound like you. Read it out loud before posting.", st["body"])]
    n = 0
    for i, (cat, items) in enumerate(CAPTIONS.items()):
        col = CC[i]; s += [mark(f"{cat} captions", 1), band(f"{cat} captions", f"C{n+1:03d} - C{n+len(items):03d}", col), Spacer(1, 8)]
        for x in items:
            n += 1
            t = Table([[Paragraph(f"C{n:03d}", st["num"]), Paragraph(hl(x, col).replace("\n", "<br/>"), st["cap"])]], colWidths=[0.1 * Wd, 0.9 * Wd])
            t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, rl(LINE)), ("LINEBEFORE", (0, 0), (0, -1), 3.5, rl(col)),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
            s += [KeepTogether([t, Spacer(1, 6)])]
        s.append(PageBreak())
    # CTAs
    s += [mark(f"3. {len(CTAS)} calls to action"), Paragraph(f"3. {len(CTAS)} calls to action", st["h1"]),
          Paragraph("One CTA per post. Saves and shares tell platforms your post is useful; comments start conversations; link clicks bring buyers.", st["body"]),
          grid([[Paragraph(f"A{i+1:02d}", st["num"]), Paragraph(hl(x, ACC), st["cell"])] for i, x in enumerate(CTAS)], [0.11, 0.89]), PageBreak()]
    # weekly
    s += [mark(f"4. {len(WEEKLY)} weekly content ideas"), Paragraph(f"4. {len(WEEKLY)} weekly content ideas (one year)", st["h1"]),
          Paragraph("One idea per week of the year. Each idea can become 3-5 posts: a video, a carousel, a story and an email. "
                    "Pillar and format are suggestions - change them freely.", st["body"])]
    rows = []
    for i, x in enumerate(WEEKLY):
        p = pillar_of(x); rows.append([Paragraph(f"W{i+1:02d}", st["num"]), Paragraph(html.escape(x), st["cell"]), Paragraph(p, st["cell"]),
                                       Paragraph(" / ".join(FMT_FOR[p]), st["cell"])])
    s += [grid(rows, [0.09, 0.47, 0.19, 0.25], ["Week", "Idea", "Pillar", "Try as"]), PageBreak()]
    # worksheets
    s += [mark("5. Planning worksheets"), Paragraph("5. Planning worksheets (print as many as you need)", st["h1"]),
          mark("Content pillar worksheet", 1), Paragraph("Content pillar worksheet", st["h2"]),
          Paragraph("For each pillar: what problems or questions does your audience have, and what could you show, teach or share?", st["body"]),
          Table([[Paragraph(f"<b>Pillar {i+1}:</b> ______________________", st["cell"]), "", ""] for i in range(5)] , colWidths=[Wd * 0.34, Wd * 0.33, Wd * 0.33], rowHeights=[92] * 5,
                style=TableStyle([("GRID", (0, 0), (-1, -1), 0.6, rl(LINE)), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (0, -1), rl(CREAM))])),
          Paragraph("Columns 2 and 3: post ideas for this pillar.", ParagraphStyle("sm", parent=st["body"], fontSize=9, textColor=rl(GREY))), PageBreak(),
          mark("Monthly content plan", 1), Paragraph("Monthly content plan", st["h2"]),
          Paragraph("Month: ____________________     Goal this month: ________________________________", st["body"])]
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    t = Table([days] + [[""] * 7 for _ in range(5)], colWidths=[Wd / 7] * 7, rowHeights=[18] + [88] * 5)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, rl(LINE)), ("BACKGROUND", (0, 0), (-1, 0), rl(ACC)), ("TEXTCOLOR", (0, 0), (-1, 0), rl("FFFFFF")),
                           ("FONTNAME", (0, 0), (-1, 0), "Body-Bold"), ("ALIGN", (0, 0), (-1, 0), "CENTER")]))
    s += [t, Spacer(1, 10), Paragraph("Key dates / launches: ________________________________________________________________", st["body"]), PageBreak(),
          mark("Post planner", 1), Paragraph("Post planner", st["h2"])]
    rows = [["Date", "Platform / format", "Hook", "CTA", "Done"]] + [[""] * 5 for _ in range(14)]
    t = Table(rows, colWidths=[Wd * x for x in (0.12, 0.2, 0.42, 0.18, 0.08)], rowHeights=[18] + [38] * 14)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, rl(LINE)), ("BACKGROUND", (0, 0), (-1, 0), rl(INK)), ("TEXTCOLOR", (0, 0), (-1, 0), rl("FFFFFF")),
                           ("FONTNAME", (0, 0), (-1, 0), "Body-Bold")]))
    s += [t, PageBreak(), mark("Licence"), Paragraph("Licence", st["h1"])]
    s += [Paragraph(LICENSE_BLOCK[1][0], st["body"]),
          Paragraph("You may use the hooks, captions and ideas (edited or as they are) in your own posts and in posts you write for your own clients. "
                    "You may not resell, share or repackage this library or the spreadsheet as a product.", st["body"]),
          Paragraph("No results are guaranteed. Follow each platform's rules, disclose paid partnerships, and only share customer reviews or photos with permission.", st["body"]),
          Paragraph("Questions? Message The Thinking Shelf through the Payhip shop with your order number.", st["body"])]
    doc.multiBuild(s)


def verify(xl):
    """independent check of the example numbers vs. the recalculated workbook"""
    import openpyxl
    rows = example_rows(); wb = openpyxl.load_workbook(xl, data_only=True)
    nov = [r for r in rows if r[0] and r[0].year == 2026 and r[0].month == 11]
    posted = [r for r in nov if r[9] == "Posted"]
    reach = sum(r[11] for r in posted); eng = sum(sum(r[12:16]) for r in posted)
    db = wb["Dashboard"]
    exp = [len(nov), len(posted), reach, eng / reach]
    got = [db["B8"].value, db["C8"].value, db["G8"].value, db["H8"].value]
    print("dashboard Nov expected", exp, "got", got)
    assert got[:3] == exp[:3] and abs(got[3] - exp[3]) < 1e-9
    a = wb["Analytics"]
    tot_posted = sum(1 for r in rows if r[9] == "Posted"); tot_reach = sum(r[11] for r in rows if r[9] == "Posted")
    print("analytics totals", a["C20"].value, a["D20"].value, "expected", tot_posted, tot_reach)
    assert a["C20"].value == tot_posted and a["D20"].value == tot_reach
    best = max((r for r in rows if r[9] == "Posted"), key=lambda r: sum(r[12:16]))
    print("top post", a["G60"].value, a["D60"].value, "expected", best[4], sum(best[12:16]))
    assert a["D60"].value == sum(best[12:16])
    print("month grid Dec 1..", [wb["Month Grid"].cell(row=9, column=c).value for c in range(2, 9)])


if __name__ == "__main__":
    out = D / "work"
    for ex, fn in [(True, f"{NAME}-EXAMPLE.xlsx"), (False, f"{NAME}.xlsx")]:
        wb = build(ex); p = out / fn; wb.save(p); print(fn, recalc(p))
    ex = out / f"{NAME}-EXAMPLE.xlsx"; verify(ex)
    pdf = out / PDFNAME; build_pdf(pdf); print("pdf pages", PAGES)

    o, _ = sheet_shots(ex, ["Content Dashboard", "Content Calendar", "Month at a Glance", "Analytics", "Hook & Caption Bank"], out / "tmp")
    pg = render_pages(pdf, [1, PAGES["1. 120 scroll-stopping hooks"], PAGES["2. 60 caption templates"], PAGES["4. 52 weekly content ideas"]], str(out / "tmp" / "lib"), 110)
    from PIL import Image as _I
    k = 110 / 72; im = _I.open(pg[0]); im.crop((0, int(150 * k), im.width, int(150 * k + im.width * 0.75))).save(out / "tmp" / "libcover-crop.png")
    prev = finish_images(D, "Social Media Content Kit", f"Content planner spreadsheet + {NH} hooks, {NC} caption templates, {len(CTAS)} CTAs and 52 weekly ideas.",
                         ["Excel", "Google Sheets", "PDF library"], ACC,
                         [(o["Content Dashboard"], "Know what's working", "Monthly KPIs, goal check, pillar mix vs. target and results per platform", "laptop"),
                          (o["Content Calendar"], "Plan every post in one place", "Platform, pillar, format, hook, CTA, hashtags, status - then results", "laptop"),
                          (o["Month at a Glance"], "Month at a glance", "Pick any month and see what's planned each day", "laptop"),
                          ((pg[1], pg[2]), f"{NH} hooks + {NC} caption templates", "Original, fill-in-the-blank, sorted by type", "paper"),
                          (o["Analytics"], "12-month analytics", "Best platform, pillar and format, plus your top 5 posts", "laptop")],
                         [o["Content Dashboard"], out / "tmp" / "libcover-crop.png"], cover_kinds=("laptop", "tablet"))
    rd = out / "README.pdf"
    guide_pdf(rd, "Social Media Content Kit", "Quick-start guide", [
        ("What's in your download", [("table", [["File", "What it is"],
            [f"{NAME}.xlsx", "Blank content planner: calendar (500 posts), month grid, dashboard, analytics, hashtag bank, hook bank."],
            [f"{NAME}-EXAMPLE.xlsx", "The same planner filled with a fictional pottery studio's year, so you can see every feature working."],
            [PDFNAME, f"{NH} hooks, {NC} caption templates, {len(CTAS)} calls to action, {len(WEEKLY)} weekly ideas and printable planning worksheets."],
            ["README.pdf", "This guide."]], [0.42, 0.58])]),
        ("Open the files", [("bullets", [
            "<b>Excel</b> 2010+ / Microsoft 365: double-click and 'Enable Editing'.",
            "<b>Google Sheets</b>: drive.google.com > New > File upload > open the file > File > Save as Google Sheets. Share it with a VA or teammate.",
            "<b>LibreOffice / Numbers</b>: open the .xlsx directly.",
            "<b>The PDF</b>: any PDF reader. The contents page is clickable. Print the worksheets as often as you like."])]),
        ("Start in 15 minutes", [("numbers", [
            "<b>Setup</b>: brand name, plan start month and weekly posting goal. Rename platforms, pillars (with target %) and formats.",
            "<b>Hashtags</b>: save your hashtag sets once (optional).",
            "<b>Calendar</b>: one row per post. Use the Hook Bank sheet or the PDF to write hooks fast. Set the status as you go.",
            "<b>After posting</b>: set status to 'Posted' and copy reach, likes, comments, shares, saves, clicks and new followers from the platform's insights.",
            "<b>Dashboard / Analytics / Month Grid</b> update by themselves. Change the month in the yellow cell."])]),
        ("Good to know", [("bullets", [
            "Engagement = likes + comments + shares + saves. Engagement rate = engagement / reach, for posts marked 'Posted'.",
            "Platforms count metrics differently. Compare a platform with itself over time rather than across platforms.",
            "Hashtag limits change - check each platform and type your own maximum in the Hashtag Bank.",
            "Yellow = type here. Other cells are protected without a password (Review > Unprotect Sheet to customise).",
            "No template can guarantee views, followers or sales."])]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    names = package(D, SLUG, [out / f"{NAME}.xlsx", ex, pdf], rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="Social Media Content Kit",
        title="Social Media Content Planner + 120 Hooks & 60 Caption Templates | Content Calendar Spreadsheet, Analytics Tracker | Google Sheets & Excel",
        tagline="Plan a year of posts, write captions faster, and see what actually works - in one spreadsheet and one PDF.",
        price="$24 USD", launch="$17 launch week - suggestion",
        upsell="Upsell idea: bundle with the AI Prompt Vault (#06) as a 'Small Business Marketing Kit' for $35.",
        hook="Posting consistently is hard when every post starts with a blank screen. This kit gives you a content planner that tracks your results, "
             "plus a library of original hooks and caption templates so you always know what to say next.",
        benefits=["Plan every post: date, platform, pillar, format, topic, hook, caption notes, CTA, hashtag set and status.",
                  "See the month at a glance in a calendar grid that fills itself.",
                  "Dashboard with monthly KPIs, a posting-goal check and your pillar mix vs. target.",
                  "12-month analytics: reach, engagement rate, clicks and new followers by platform, pillar and format, plus your top 5 posts.",
                  f"{NH} hooks, {NC} caption templates, {len(CTAS)} CTAs and {len(WEEKLY)} weekly ideas - all original, fill-in-the-blank.",
                  "Printable worksheets: content pillars, monthly plan and post planner."],
        inside=[f"{NAME}.xlsx (blank) and {NAME}-EXAMPLE.xlsx (filled example)",
                "Tabs: Start Here, Dashboard, Calendar (500 posts), Month Grid, Analytics, Hashtags, Hook Bank, Setup",
                f"{PDFNAME} ({PAGES and max(PAGES.values())} pages, clickable contents)", "README.pdf quick-start guide"],
        formats=["Google Sheets", "Excel 2010+ / Microsoft 365", "LibreOffice Calc", "PDF (any reader, printable on US Letter or A4 with 'fit to page')"],
        notes=["Instant digital download.", "Works for any platform: Instagram, TikTok, Facebook, Pinterest, LinkedIn, YouTube, Threads/X, email.",
               "No results are guaranteed - the kit helps you plan and measure; your content does the work."],
        tags=["social media planner", "content calendar template", "instagram content planner", "social media content calendar", "caption templates",
              "instagram hooks", "tiktok hooks", "content planner spreadsheet", "social media manager template", "google sheets content calendar",
              "small business marketing", "instagram analytics tracker", "content creator planner", "social media templates", "marketing planner"],
        faq=[("Do I need Canva or any other app?", "No. You need Excel, Google Sheets or LibreOffice for the planner and any PDF reader for the library."),
             ("Is it dated?", "No. Type your start month and every month, chart and grid follows. Reuse it every year."),
             ("Can I use the hooks and captions for my clients' accounts?", "Yes, you can use them in posts you write for your own business or your clients. "
              "You may not resell or share the library or spreadsheet itself.")],
        pins=["'120 hooks to start your next post' (show 6 hooks)", "'The 5 content pillars every small business needs' - pillar table",
              "'How to batch a month of content in 2 hours'", "'Free content calendar? Here's what ours tracks' - dashboard mockup",
              "'52 content ideas for a full year' (list 10 + link)"],
        hooks=["'I never run out of things to post. Here's my system.' (scroll the calendar, then the hook bank)",
               "'Steal these 3 hooks for your next Reel.' (read 3 hooks on screen)",
               "'This is how I know which posts actually sell.' (Analytics tab: top 5 posts)",
               "'POV: you planned a whole month of content before lunch.' (time-lapse of filling the calendar)"],
        communities=["Reddit r/socialmedia and r/smallbusiness (value posts only; link only where allowed)", "Facebook groups for small business owners and VAs",
                     "Pinterest boards: 'Social media tips', 'Instagram marketing', 'Small business tips'", "Threads / X: post 5 free hooks a week with a link in profile",
                     "LinkedIn: carousel of 10 hooks for B2B posts"],
        leadmagnet="Free '30 hooks' mini-PDF (first 30 hooks) as a Payhip free product with email capture, then a follow-up email with a launch code for the full kit.",
        estimate="Social media and content calendar templates sell from about $10 to $49 (Etsy, Stan Store, Payhip). Social media managers and small business owners "
                 "are the buyers. **Estimate**: 10-30 sales/month with daily Pinterest pins and short videos (~$240-$720/month at $24). Not guaranteed.",
        files=[f"upload/{SLUG}.zip (blank + example .xlsx, Hook & Caption Library PDF, README.pdf)", "upload/README.pdf"], previews=prev))
