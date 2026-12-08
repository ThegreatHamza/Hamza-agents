"""P10 - Student Study Planner (printable PDF, Letter + A4) + GPA & Grade Calculator (XLSX)"""
import datetime as dt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import LETTER, A4
from reportlab.lib.units import inch
from reportlab.lib.colors import white
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from common import *

SLUG = "10-student-study-planner"
ACC = SKY
D = pdir(SLUG)
XL = "GPA-and-Grade-Calculator"
PAGES = ["Semester at a Glance", "Class Schedule", "Course Information", "Assignment Tracker", "Exam Planner", "Weekly Planner",
         "Daily Planner", "Study Log", "Reading Log", "Semester Goals", "Cornell Notes", "Grade Tracker"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def build_pdf(path, size):
    register_fonts(); W, H = size; c = canvas.Canvas(str(path), pagesize=size); c.setTitle("Student Study Planner"); c.setAuthor(BRAND)
    m = 0.55 * inch; cw = W - 2 * m
    def hdr(i, sub):
        c.bookmarkPage(f"pg{i+2}"); c.addOutlineEntry(PAGES[i], f"pg{i+2}", 0)
        c.setFillColor(rl(ACC)); c.rect(0, H - 0.95 * inch, W, 0.95 * inch, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Head-Bold", 24); c.drawString(m, H - 0.58 * inch, PAGES[i])
        c.setFont("Body", 10.5); c.drawString(m, H - 0.8 * inch, sub)
        c.setFont("Body-Bold", 8.5); c.drawRightString(W - m, H - 0.58 * inch, BRAND.upper())
        c.setFillColor(rl(GREY)); c.setFont("Body", 8); c.drawCentredString(W / 2, 0.32 * inch, f"{BRAND}  |  Student Study Planner  |  Personal use only")
        c.setFont("Body", 9); c.setFillColor(rl(INK))
        return H - 0.95 * inch - 0.28 * inch
    def lab(x, y, t, s=9.5, b=True, col=INK):
        c.setFillColor(rl(col)); c.setFont("Body-Bold" if b else "Body", s); c.drawString(x, y, t)
    def line(x, y, w): c.setStrokeColor(rl(LINE)); c.setLineWidth(0.6); c.line(x, y, x + w, y)
    def table(y, heads, ws, rows, bottom=0.6 * inch, rh=None):
        xs = [m]
        for w_ in ws[:-1]: xs.append(xs[-1] + w_ * cw)
        for j, h_ in enumerate(heads):
            c.setFillColor(rl(INK)); c.rect(xs[j], y - 17, ws[j] * cw - 2, 18, stroke=0, fill=1)
            c.setFillColor(white); c.setFont("Body-Bold", 9); c.drawString(xs[j] + 4, y - 11.5, h_)
        rh = rh or (y - 21 - bottom) / rows; yy = y - 21
        c.setStrokeColor(rl(LINE)); c.setLineWidth(0.6)
        for r in range(rows):
            if r % 2: c.setFillColor(rl(CREAM)); c.rect(m, yy - rh, cw - 2, rh, stroke=0, fill=1)
            yy -= rh; c.line(m, yy, m + cw - 2, yy)
        for x in xs[1:]: c.line(x - 1, y - 21, x - 1, yy)
        return yy, xs
    def box(x, y, w, h, title=None, fillc=CREAM, lines=True):
        c.setFillColor(rl(fillc)); c.setStrokeColor(rl(LINE)); c.roundRect(x, y - h, w, h, 6, stroke=1, fill=1)
        if title: lab(x + 8, y - 15, title, 9.5)
        if lines:
            yy = y - 30
            while yy > y - h + 8: line(x + 8, yy, w - 16); yy -= 18
    def check(x, y, s=8): c.setStrokeColor(rl(ACC)); c.setLineWidth(0.8); c.rect(x, y, s, s, stroke=1, fill=0)

    # cover
    c.setFillColor(rl(SAND)); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(rl(ACC)); c.circle(W * 0.95, H * 0.9, W * 0.42, stroke=0, fill=1)
    c.setFillColor(rl(MUSTARD)); c.circle(W * 1.0, 0, W * 0.2, stroke=0, fill=1)
    c.setFillColor(rl(INK)); c.setFont("Body-Bold", 11); c.drawString(m + 10, H * 0.72, BRAND.upper())
    c.setFont("Head-Bold", 46); c.drawString(m + 8, H * 0.72 - 60, "Student"); c.drawString(m + 8, H * 0.72 - 112, "Study Planner")
    c.setFont("Body", 15); c.drawString(m + 10, H * 0.72 - 148, "Undated  |  print as many pages as you need")
    y = H * 0.72 - 200; c.setFont("Body-Bold", 12); c.drawString(m + 10, y, "Inside (click to jump)"); y -= 20; c.setFont("Body", 11.5)
    for i, t in enumerate(PAGES):
        c.drawString(m + 10, y, f"{i+2:>2}   {t}"); c.linkRect("", f"pg{i+2}", (m + 5, y - 4, m + 260, y + 12), relative=0, thickness=0); y -= 18
    y -= 10; c.setFont("Body", 10.5)
    for t in ["Name: ______________________________", "School / year: ________________________", "Semester: ____________________________"]:
        c.drawString(m + 10, y, t); y -= 20
    c.bookmarkPage("pg1"); c.addOutlineEntry("Cover", "pg1", 0); c.showPage()

    # 1 semester at a glance: 6 month boxes
    y = hdr(0, "Key dates, deadlines, exams and breaks for the whole term.")
    bw = (cw - 12) / 2; bh = (y - 0.55 * inch) / 3 - 8
    for k in range(6):
        x0 = m + (k % 2) * (bw + 12); y0 = y - (k // 2) * (bh + 8)
        box(x0, y0, bw, bh, "Month: ____________________", "FFFFFF")
    c.showPage()
    # 2 class schedule
    y = hdr(1, "Your weekly timetable. Colour-code by class.")
    hours = [f"{h}:00" for h in range(7, 22)]; lw = 44; colw = (cw - lw) / 7
    for j, d in enumerate(DAYS):
        c.setFillColor(rl(INK)); c.rect(m + lw + j * colw, y - 17, colw - 2, 18, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Body-Bold", 9); c.drawCentredString(m + lw + j * colw + colw / 2, y - 11.5, d[:3])
    rh = (y - 21 - 0.6 * inch) / len(hours); yy = y - 21
    for h_ in hours:
        lab(m + 2, yy - 12, h_, 8.5, False); c.setStrokeColor(rl(LINE))
        for j in range(7): c.rect(m + lw + j * colw, yy - rh, colw - 2, rh, stroke=1, fill=0)
        yy -= rh
    c.showPage()
    # 3 course info: 6 cards
    y = hdr(2, "Everything about each class in one place.")
    bw = (cw - 12) / 2; bh = (y - 0.55 * inch) / 3 - 8
    for k in range(6):
        x0 = m + (k % 2) * (bw + 12); y0 = y - (k // 2) * (bh + 8); box(x0, y0, bw, bh, None, "FFFFFF", False)
        yy = y0 - 18
        for t in ["Course", "Instructor", "Email", "Office hours", "Room / link", "Grading", "Textbook"]:
            lab(x0 + 8, yy, t, 9); line(x0 + 78, yy - 2, bw - 88); yy -= (bh - 24) / 7
    c.showPage()
    # 4 assignment tracker
    y = hdr(3, "Every assignment, sorted by due date. Tick when submitted.")
    yy, xs = table(y, ["Due", "Course", "Assignment", "Priority", "Grade", "Done"], [0.11, 0.17, 0.42, 0.11, 0.11, 0.08], 26)
    rh = (y - 21 - yy) / 26
    for r in range(26): check(xs[5] + 14, y - 21 - (r + 1) * rh + rh / 2 - 4)
    c.showPage()
    # 5 exam planner: 4 exam boxes
    y = hdr(4, "Plan revision backwards from the exam date.")
    bh = (y - 0.55 * inch) / 4 - 8
    for k in range(4):
        y0 = y - k * (bh + 8); box(m, y0, cw, bh, None, "FFFFFF", False)
        lab(m + 8, y0 - 16, "Exam: ______________________   Date: __________   Time: ______   Room: ________", 9.5)
        lab(m + 8, y0 - 34, "Topics to cover", 9); lab(m + cw * 0.55, y0 - 34, "Study plan (days before)", 9)
        yy = y0 - 50
        while yy > y0 - bh + 8:
            check(m + 10, yy - 2); line(m + 24, yy - 2, cw * 0.5 - 30); yy -= 16
        for j, t in enumerate(["7 days", "5 days", "3 days", "2 days", "1 day"]):
            ty = y0 - 50 - j * ((bh - 56) / 5); lab(m + cw * 0.55, ty, t, 8.5, False); line(m + cw * 0.55 + 42, ty - 2, cw * 0.45 - 52)
    c.showPage()
    # 6 weekly planner
    y = hdr(5, "Week of: ______________     Top 3 priorities this week below.")
    pw = cw; box(m, y, pw, 62, "Top 3 priorities", SAND, False)
    for k in range(3): check(m + 10, y - 32 - k * 12, 7); line(m + 22, y - 32 - k * 12, pw - 34)
    y -= 72; bw = (cw - 12) / 2; bh = (y - 0.55 * inch) / 4 - 8
    for k, d in enumerate(DAYS + ["To-do / notes"]):
        x0 = m + (k % 2) * (bw + 12); y0 = y - (k // 2) * (bh + 8); box(x0, y0, bw, bh, d, "FFFFFF")
    c.showPage()
    # 7 daily planner
    y = hdr(6, "Date: ______________     Today I will focus on: ________________________________")
    lw = cw * 0.42
    c.setFillColor(rl(INK)); c.rect(m, y - 17, lw, 18, stroke=0, fill=1); lab(m + 6, y - 12, "Schedule", 9, True, "FFFFFF")
    hrs = [f"{h}:00" for h in range(6, 23)]; rh = (y - 21 - 0.6 * inch) / len(hrs); yy = y - 21
    for h_ in hrs: lab(m + 2, yy - 12, h_, 8.5, False); line(m, yy - rh, lw); yy -= rh
    x0 = m + lw + 12; w0 = cw - lw - 12
    box(x0, y, w0, 90, "Top 3", SAND, False)
    for k in range(3): check(x0 + 10, y - 36 - k * 18, 8); line(x0 + 24, y - 36 - k * 18, w0 - 34)
    box(x0, y - 100, w0, 190, "To-do")
    box(x0, y - 300, w0, 110, "Study blocks  (subject / minutes)")
    box(x0, y - 420, w0, y - 420 - 0.55 * inch, "Notes / wins today")
    c.showPage()
    # 8 study log
    y = hdr(7, "Track what you studied, how, and how focused you felt.")
    table(y, ["Date", "Subject", "Topic", "Minutes", "Method", "Focus 1-5"], [0.12, 0.18, 0.32, 0.1, 0.16, 0.12], 26); c.showPage()
    # 9 reading log
    y = hdr(8, "Required and extra reading.")
    yy, xs = table(y, ["Course", "Title / chapter", "Pages", "Due", "Key idea", "Done"], [0.15, 0.3, 0.09, 0.1, 0.28, 0.08], 26)
    rh = (y - 21 - yy) / 26
    for r in range(26): check(xs[5] + 14, y - 21 - (r + 1) * rh + rh / 2 - 4)
    c.showPage()
    # 10 goals
    y = hdr(9, "Set 3 goals for the term and break them into steps.")
    bh = (y - 0.55 * inch) / 3 - 8
    for k in range(3):
        y0 = y - k * (bh + 8); box(m, y0, cw, bh, None, "FFFFFF", False)
        lab(m + 8, y0 - 16, f"Goal {k+1}: ______________________________________________     By: ____________", 10)
        lab(m + 8, y0 - 36, "Why it matters", 9); line(m + 90, y0 - 38, cw - 100)
        lab(m + 8, y0 - 56, "Steps", 9)
        yy = y0 - 74
        while yy > y0 - bh + 22: check(m + 10, yy - 2); line(m + 24, yy - 2, cw - 36); yy -= 17
        lab(m + 8, y0 - bh + 8, "Progress:   25%  [  ]     50%  [  ]     75%  [  ]     Done  [  ]", 9, False)
    c.showPage()
    # 11 Cornell notes
    y = hdr(10, "Course: ______________   Topic: ______________________   Date: __________")
    cue = cw * 0.3; bottom = 0.55 * inch + 120
    c.setStrokeColor(rl(ACC)); c.setLineWidth(1.2); c.line(m + cue, y, m + cue, bottom); c.line(m, bottom, m + cw, bottom)
    lab(m + 4, y - 12, "Cues / questions", 9, True, ACC); lab(m + cue + 8, y - 12, "Notes", 9, True, ACC)
    yy = y - 30
    while yy > bottom + 10: line(m + cue + 6, yy, cw - cue - 6); line(m, yy, cue - 6); yy -= 20
    lab(m + 4, bottom - 14, "Summary (in your own words)", 9, True, ACC)
    yy = bottom - 32
    while yy > 0.6 * inch: line(m, yy, cw); yy -= 20
    c.showPage()
    # 12 grade tracker
    y = hdr(11, "Record each grade. Use the GPA & Grade Calculator spreadsheet for the maths.")
    table(y, ["Course", "Assessment", "Weight %", "Score", "Out of", "%", "Notes"], [0.16, 0.26, 0.1, 0.09, 0.09, 0.09, 0.21], 26); c.showPage()
    c.save()


SCALE = [("F", 0, 0.0), ("D-", 60, 0.7), ("D", 63, 1.0), ("D+", 67, 1.3), ("C-", 70, 1.7), ("C", 73, 2.0), ("C+", 77, 2.3), ("B-", 80, 2.7),
         ("B", 83, 3.0), ("B+", 87, 3.3), ("A-", 90, 3.7), ("A", 93, 4.0), ("A+", 97, 4.0)]
NCRS, NA, BH = 8, 10, 15  # courses, assessments per course, rows per block
EXC = [("Biology 101", 4, 90, [("Lab reports", 20, 172, 200), ("Quizzes", 15, 41, 50), ("Midterm exam", 25, 81, 100), ("Group project", 10, 46, 50), ("Final exam", 30, None, 100)]),
       ("Calculus I", 4, 85, [("Homework", 15, 270, 300), ("Midterm 1", 20, 74, 100), ("Midterm 2", 20, 79, 100), ("Final exam", 45, None, 100)]),
       ("English Composition", 3, 90, [("Essay 1", 20, 88, 100), ("Essay 2", 20, 92, 100), ("Participation", 10, 10, 10), ("Research paper", 30, None, 100), ("Portfolio", 20, None, 100)]),
       ("Intro to Psychology", 3, 83, [("Quizzes", 20, 85, 100), ("Midterm", 30, 77, 100), ("Final", 40, None, 100), ("Reflection journal", 10, 9, 10)]),
       ("Spanish I", 3, 87, [("Homework", 20, 95, 100), ("Oral exam", 20, 18, 20), ("Midterm", 25, 84, 100), ("Final", 35, None, 100)])]


def build_xlsx(example):
    wb = Workbook(); wb.remove(wb.active)
    s = wb.create_sheet("Grading Scale")
    sheet_title(s, "Grading Scale", "Edit to match your school. Keep the minimum % in ascending order.", ACC, 4)
    widths(s, {"A": 12, "B": 14, "C": 14, "D": 50})
    header_row(s, 6, ["Letter", "Minimum %", "Grade points"], ACC)
    for i, (l_, mn, gp) in enumerate(SCALE):
        r = 7 + i; style_input(s.cell(row=r, column=1, value=l_), None, "center"); style_input(s.cell(row=r, column=2, value=mn / 100), PCT, "center")
        style_input(s.cell(row=r, column=3, value=gp), "0.00", "center")
    for i in range(2):
        r = 20 + i; style_input(s.cell(row=r, column=1), None, "center"); style_input(s.cell(row=r, column=2), PCT, "center"); style_input(s.cell(row=r, column=3), "0.00", "center")
    s["D7"] = "Common US 4.0 scale shown. Many schools differ - check your syllabus."; s["D7"].font = font(9, False, GREY, True)
    s["D8"] = "Extra rows 20-21 are for scales with more grades."; s["D8"].font = font(9, False, GREY, True)
    dv_decimal(s, "B7:B21", 0, 1); print_setup(s, False); protect(s)
    SC_L, SC_P, SC_G = "'Grading Scale'!$A$7:$A$21", "'Grading Scale'!$B$7:$B$21", "'Grading Scale'!$C$7:$C$21"

    g = wb.create_sheet("Grade Calculator")
    sheet_title(g, "Course Grade Calculator", "One block per course. Type weights and scores - see your grade and what you need on the rest.", ACC, 11)
    widths(g, {"A": 26, "B": 10, "C": 11, "D": 11, "E": 10, "F": 11, "G": 3, "H": 31, "I": 26})
    for k in range(NCRS):
        t = 6 + k * BH; ex = EXC[k] if example and k < len(EXC) else None
        g.cell(row=t, column=1, value="Course").font = font(10, True, ACC)
        style_input(g.cell(row=t, column=2, value=ex[0] if ex else None)); g.merge_cells(start_row=t, start_column=2, end_row=t, end_column=4)
        g.cell(row=t, column=5, value="Credits").font = font(10, True); style_input(g.cell(row=t, column=6, value=ex[1] if ex else None), "0.0", "center")
        header_row(g, t + 1, ["Assessment", "Weight %", "Points earned", "Points possible", "Score %", "Weighted"], ACC, 1, 28)
        a0, a1 = t + 2, t + 1 + NA
        for i in range(NA):
            r = a0 + i; v = ex[3][i] if ex and i < len(ex[3]) else (None, None, None, None)
            style_input(g.cell(row=r, column=1, value=v[0])); style_input(g.cell(row=r, column=2, value=v[1] / 100 if v[1] else None), PCT, "center")
            style_input(g.cell(row=r, column=3, value=v[2]), "0.##", "center"); style_input(g.cell(row=r, column=4, value=v[3]), "0.##", "center")
            style_calc(g.cell(row=r, column=5, value=f'=IF(OR(C{r}="",N(D{r})=0),"",C{r}/D{r})'), PCT)
            style_calc(g.cell(row=r, column=6, value=f'=IF(E{r}="","",B{r}*E{r})'), PCT)
        dv_decimal(g, f"B{a0}:B{a1}", 0, 1); dv_decimal(g, f"C{a0}:D{a1}", 0, 1e6)
        rows = [("Total weight entered", f"=SUM(B{a0}:B{a1})", PCT),
                ("Weight graded so far", f'=SUMPRODUCT(B{a0}:B{a1},--(E{a0}:E{a1}<>""))', PCT),
                ("Current grade (graded work)", f'=IF(I{t+3}=0,"",SUM(F{a0}:F{a1})/I{t+3})', PCT),
                ("Current letter", f'=IF(I{t+4}="","",INDEX({SC_L},MATCH(I{t+4},{SC_P},1)))', None),
                ("Target grade for the course", None, PCT),
                ("Needed on remaining work", f'=IF(OR(I{t+6}="",I{t+2}=0),"",IF(I{t+2}-I{t+3}<=0,"All graded",(I{t+6}*I{t+2}-SUM(F{a0}:F{a1}))/(I{t+2}-I{t+3})))', PCT),
                ("Status", f'=IF(OR(I{t+7}="",I{t+7}="All graded"),"",IF(I{t+7}<=0,"Target already secured",IF(I{t+7}>1,"Above 100% - adjust target","Reachable - keep going")))', None),
                ("Final grade if remaining = current", f'=IF(I{t+4}="","",I{t+4})', PCT)]
        for i, (lab, f, fmt) in enumerate(rows):
            r = t + 2 + i; g.cell(row=r, column=8, value=lab).font = font(10, True)
            c = g.cell(row=r, column=9)
            if f is None: style_input(c, fmt, "center"); c.value = ex[2] / 100 if ex else None; dv_decimal(g, f"I{r}", 0, 1.2)
            else: c.value = f; style_calc(c, fmt, i in (2, 3, 5), SAND if i in (2, 3, 5) else None, "center")
        g.conditional_formatting.add(f"I{t+2}", FormulaRule(formula=[f'AND(I{t+2}<>"",ROUND(I{t+2},4)<>1)'], font=Font(color="C0392B", bold=True)))
        g.cell(row=t + 11, column=8, value="Total weight should be 100% (red if not).").font = font(8, False, GREY, True)
    g.freeze_panes = "A6"; print_setup(g, False, None, None); protect(g)

    p = wb.create_sheet("GPA")
    sheet_title(p, "GPA Calculator", "This term's GPA from your courses, plus cumulative GPA and a what-if planner.", ACC, 7)
    widths(p, {"A": 26, "B": 10, "C": 14, "D": 10, "E": 13, "F": 15, "G": 3, "H": 30, "I": 13})
    header_row(p, 6, ["Course (this term)", "Credits", "Grade %", "Letter", "Grade points", "Quality points"], ACC)
    for k in range(NCRS):
        r = 7 + k; t = 6 + k * BH
        style_calc(p.cell(row=r, column=1, value=f"=IF('Grade Calculator'!B{t}=\"\",\"\",'Grade Calculator'!B{t})"))
        style_calc(p.cell(row=r, column=2, value=f"=IF(A{r}=\"\",\"\",N('Grade Calculator'!F{t}))"), "0.0", align="center")
        style_calc(p.cell(row=r, column=3, value=f"=IF(A{r}=\"\",\"\",'Grade Calculator'!I{t+4})"), PCT, align="center")
        style_calc(p.cell(row=r, column=4, value=f'=IF(OR(A{r}="",C{r}=""),"",INDEX({SC_L},MATCH(C{r},{SC_P},1)))'), None, align="center")
        style_calc(p.cell(row=r, column=5, value=f'=IF(D{r}="","",INDEX({SC_G},MATCH(C{r},{SC_P},1)))'), "0.00", align="center")
        style_calc(p.cell(row=r, column=6, value=f'=IF(E{r}="","",B{r}*E{r})'), "0.00", align="center")
    r = 15
    style_calc(p.cell(row=r, column=1, value="Term GPA"), None, True, SAND)
    style_calc(p.cell(row=r, column=2, value='=SUMIFS(B7:B14,E7:E14,"<>")'), "0.0", True, SAND, "center")
    style_calc(p.cell(row=r, column=6, value="=SUM(F7:F14)"), "0.00", True, SAND, "center")
    style_calc(p.cell(row=r, column=5, value='=IF(B15=0,"",F15/B15)'), "0.00", True, SAND, "center")
    for col in (3, 4): style_calc(p.cell(row=r, column=col), None, True, SAND)
    p["A16"] = "Uses each course's current grade (graded work so far). Courses with no grades yet are left out."; p["A16"].font = font(8, False, GREY, True)
    header_row(p, 18, ["Past terms", "Credits", "GPA", "", "Quality points"], ACC)
    past = [("Fall 2025", 15, 3.40), ("Spring 2026", 16, 3.55)]
    for i in range(8):
        rr = 19 + i; v = past[i] if example and i < len(past) else (None, None, None)
        style_input(p.cell(row=rr, column=1, value=v[0])); style_input(p.cell(row=rr, column=2, value=v[1]), "0.0", "center")
        style_input(p.cell(row=rr, column=3, value=v[2]), "0.00", "center")
        style_calc(p.cell(row=rr, column=5, value=f'=IF(OR(B{rr}="",C{rr}=""),"",B{rr}*C{rr})'), "0.00", align="center")
    dv_decimal(p, "B19:B26", 0, 100); dv_decimal(p, "C19:C26", 0, 5)
    style_calc(p["A27"], None, True, SAND); p["A27"] = "Past total"
    style_calc(p["B27"], "0.0", True, SAND, "center"); p["B27"] = '=SUMIFS(B19:B26,E19:E26,"<>")'
    style_calc(p["E27"], "0.00", True, SAND, "center"); p["E27"] = "=SUM(E19:E26)"
    # summary + what-if
    out = [("Term GPA", "=E15", "0.00"), ("Cumulative GPA (past + this term)", '=IF(B27+B15=0,"",(E27+F15)/(B27+B15))', "0.00"),
           ("Total credits", "=B27+B15", "0.0")]
    p["H6"] = "Summary"; p["H6"].font = font(12, True, ACC)
    for i, (lab, f, fmt) in enumerate(out):
        p.cell(row=7 + i, column=8, value=lab).font = font(10, True); c = p.cell(row=7 + i, column=9, value=f); style_calc(c, fmt, True, SAND, "center")
    p["H12"] = "What-if planner"; p["H12"].font = font(12, True, ACC)
    p["H13"] = "Target cumulative GPA"; p["H13"].font = font(10, True); style_input(p["I13"], "0.00", "center"); p["I13"].value = 3.4 if example else None
    p["H14"] = "Credits in your next term"; p["H14"].font = font(10, True); style_input(p["I14"], "0.0", "center"); p["I14"].value = 15 if example else None
    p["H15"] = "GPA needed next term"; p["H15"].font = font(10, True)
    p["I15"] = '=IF(OR(I13="",N(I14)=0),"",(I13*(I9+I14)-(E27+F15))/I14)'; style_calc(p["I15"], "0.00", True, SAND, "center")
    p["H16"] = '=IF(I15="","",IF(I15>MAX(' + SC_G + '),"Not reachable in one term - plan over 2+ terms",IF(I15<=0,"Already above target","Reachable")))'
    style_calc(p["H16"], None, True); p.merge_cells("H16:I16")
    dv_decimal(p, "I13", 0, 5); dv_decimal(p, "I14", 0, 100)
    ch = BarChart(); ch.title = "Current grade by course"; ch.height = 7; ch.width = 14
    ch.add_data(Reference(p, min_col=3, min_row=6, max_row=11), titles_from_data=True); ch.set_categories(Reference(p, min_col=1, min_row=7, max_row=11))
    ch.legend = None; ch.title.overlay = False; ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.y_axis.number_format = "0%"; ch.y_axis.scaling.min = 0; ch.y_axis.scaling.max = 1; ch.series[0].graphicalProperties.solidFill = ACC
    p.add_chart(ch, "H19")
    print_setup(p, True, "A1:N36", fit_height=1); protect(p)
    wb._sheets = [wb["GPA"], wb["Grade Calculator"], wb["Grading Scale"]]
    guide_sheet(wb, "GPA & Grade Calculator", "Know your grade in every class - and what you need on the final.", ACC, [
        ("Start in 3 steps", ["1. Grading Scale: check the letters, minimum % and grade points match your school (US 4.0 scale is pre-filled).",
                              "2. Grade Calculator: for each course type the name, credits, each assessment's weight (from the syllabus), and points earned / possible as grades come in.",
                              "3. Type a target grade - the calculator shows the average you need on the remaining work."]),
        ("What updates by itself", ["Score %, weighted score, current grade and letter for each course.", "GPA: term GPA, cumulative GPA (add past terms), and a what-if planner for next term."]),
        ("Good to know", ["Leave 'Points earned' empty for work that is not graded yet - it is then counted as remaining.",
                          "Results are estimates based on what you type. Your school's official grades and rounding rules always win.",
                          "Sheets are protected without a password (Review > Unprotect Sheet to customise)."])])
    wb.active = 0
    return wb


def verify(xl):
    import openpyxl
    wb = openpyxl.load_workbook(xl, data_only=True); g = wb["Grade Calculator"]; p = wb["GPA"]
    qp = cr = 0
    for k, (nm, crd, tgt, items) in enumerate(EXC):
        tw = sum(w for _, w, e, _ in items) / 100; gw = sum(w for _, w, e, _ in items if e is not None) / 100
        earned = sum(w / 100 * e / pp for _, w, e, pp in items if e is not None); cur = earned / gw
        need = (tgt / 100 * tw - earned) / (tw - gw)
        t = 6 + k * BH; got = (g[f"I{t+4}"].value, g[f"I{t+7}"].value)
        assert abs(got[0] - cur) < 1e-9 and abs(got[1] - need) < 1e-9, (nm, got, cur, need)
        pts = [gp for l_, mn, gp in SCALE if cur * 100 >= mn - 1e-9][-1]; qp += pts * crd; cr += crd
        print(nm, round(cur * 100, 2), "need", round(need * 100, 2), p.cell(row=7 + k, column=4).value)
    print("term GPA", p["E15"].value, "expected", qp / cr); assert abs(p["E15"].value - qp / cr) < 1e-9
    cum = (15 * 3.4 + 16 * 3.55 + qp) / (31 + cr); print("cum", p["I8"].value, cum); assert abs(p["I8"].value - cum) < 1e-9
    print("need next term", p["I15"].value, p["H16"].value)


if __name__ == "__main__":
    out = D / "work"; files = []
    for nm, sz in [("Letter", LETTER), ("A4", A4)]:
        f = out / f"Student-Study-Planner-{nm}.pdf"; build_pdf(f, sz); files.append(f)
        print(f.name, subprocess.run(["pdfinfo", str(f)], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0])
    for ex, fn in [(True, f"{XL}-EXAMPLE.xlsx"), (False, f"{XL}.xlsx")]:
        wb = build_xlsx(ex); p_ = out / fn; wb.save(p_); print(fn, recalc(p_))
    exl = out / f"{XL}-EXAMPLE.xlsx"; verify(exl)
    tmp = out / "tmp"; tmp.mkdir(exist_ok=True)
    pg = render_pages(files[0], range(1, 14), str(tmp / "pg"), 110)
    o, _ = sheet_shots(exl, ["GPA Calculator", "Course Grade Calculator"], tmp)
    prev = finish_images(D, "Student Study Planner", "Printable planner (12 page types) + GPA & Grade Calculator spreadsheet.",
                         ["Printable PDF", "Letter + A4", "Excel + Google Sheets"], ACC,
                         [((pg[2], pg[4]), "Schedule + assignments", "Weekly timetable and an assignment tracker with tick boxes", "paper"),
                          ((pg[6], pg[7]), "Weekly + daily planning", "Top 3 priorities, time blocks, to-dos and study blocks", "paper"),
                          ((pg[5], pg[11]), "Exam planner + Cornell notes", "Revision countdown and the classic note-taking layout", "paper"),
                          (o["Course Grade Calculator"], "What do I need on the final?", "Weighted grade calculator for up to 8 courses", "laptop"),
                          (o["GPA Calculator"], "GPA calculator + what-if", "Term and cumulative GPA, plus the GPA you need next term", "laptop")],
                         [pg[0], pg[2]], cover_kinds=("paper",))
    rd = out / "README.pdf"
    guide_pdf(rd, "Student Study Planner", "Read me first", [
        ("What's in your download", [("table", [["File", "What it is"],
            ["Student-Study-Planner-Letter.pdf", "13-page printable planner, US Letter. Clickable contents on the cover."],
            ["Student-Study-Planner-A4.pdf", "The same planner in A4."],
            [f"{XL}.xlsx", "Blank grade and GPA calculator (8 courses, 10 assessments each)."],
            [f"{XL}-EXAMPLE.xlsx", "A filled example with 5 fictional courses."], ["README.pdf", "This guide."]], [0.45, 0.55])]),
        ("Printing tips", [("bullets", ["Print one semester set (pages 2-5, 11) and weekly/daily pages as needed.",
                                        "Choose 'Fit' or 'Actual size'. Double-sided printing works well for the weekly and daily pages.",
                                        "Tablet: import the PDF into GoodNotes, Notability or Xodo and write with a stylus."])]),
        ("Using the calculator", [("numbers", ["Open in Excel, Google Sheets (File > Save as Google Sheets) or LibreOffice.",
                                               "Grading Scale: check it matches your school.", "Grade Calculator: type weights from your syllabus and points as grades arrive.",
                                               "Type a target to see the average you need on the remaining work.", "GPA: add past terms for your cumulative GPA and try the what-if planner."]),
                                  ("note", "Calculations are estimates from what you type. Your school's official grading and rounding rules always apply.")]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    names = package(D, SLUG, files + [out / f"{XL}.xlsx", exl], rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="Student Study Planner + GPA Calculator",
        title="Student Planner Printable + GPA & Grade Calculator | Class Schedule, Assignment Tracker, Exam Planner, Cornell Notes | Undated | Letter + A4",
        tagline="Plan the semester, never miss a deadline, and always know the grade you need on the final.",
        price="$14 USD", launch="$10 launch week (back-to-school) - suggestion",
        upsell="Upsell idea: 'Study Smarter' bundle with the Focus Digital Planner (#05) for $25.",
        hook="Between classes, deadlines and exams, it's easy to lose track. This kit gives students a printable planner for every part of the term and a calculator "
             "that answers the big question: 'What do I need on the final?'",
        benefits=["12 printable page types: semester at a glance, class schedule, course info, assignment tracker, exam planner, weekly, daily, study log, reading log, goals, Cornell notes, grade tracker.",
                  "Undated - start any term, print as many pages as you need.", "Clickable contents page on the PDF.",
                  "Grade calculator for up to 8 courses with weights, points and 'needed on remaining work'.", "Term GPA, cumulative GPA and a what-if planner for next term.",
                  "US Letter and A4 included."],
        inside=["Student-Study-Planner-Letter.pdf (13 pages)", "Student-Study-Planner-A4.pdf (13 pages)", f"{XL}.xlsx (blank) + example", "README.pdf"],
        formats=["Any PDF reader / printer", "GoodNotes, Notability, Xodo for tablets", "Excel, Google Sheets, LibreOffice for the calculator"],
        notes=["Instant digital download.", "Grading scale is editable to match your school.", "Calculator results are estimates; your school's official grades apply."],
        tags=["student planner", "study planner printable", "college planner", "gpa calculator", "grade calculator", "assignment tracker", "academic planner",
              "cornell notes template", "exam planner", "class schedule template", "high school planner", "university planner", "back to school",
              "homework planner", "study schedule"],
        faq=[("Is it dated?", "No - it's undated so you can use it for any semester or school year."),
             ("Does the GPA calculator work for my school?", "The grading scale is editable (letters, minimum % and grade points). The US 4.0 scale is pre-filled."),
             ("Can I use it on an iPad?", "Yes - import the PDF into GoodNotes, Notability or any PDF annotation app.")],
        pins=["'What do I need on my final? (free formula)'", "'Cornell notes template + how to use it'", "'Semester planning checklist'",
              "'Study log: track minutes, not hours'", "'Back to school printable planner' mockup"],
        hooks=["'POV: you know exactly what you need on the final.' (type target, watch the result)", "'How I plan a whole semester in one afternoon.'",
               "'Cornell notes in 30 seconds.'", "'My study log showed me I study best before noon.' (example)"],
        communities=["Reddit r/college, r/GetStudying, r/studytips (value posts, links only where allowed)", "TikTok #studytok #studywithme",
                     "Pinterest boards: 'Study tips', 'College organization', 'Back to school'", "Student Facebook groups and Discord study servers (ask mods first)"],
        leadmagnet="Free Cornell notes page with email capture, then a back-to-school code for the full kit.",
        estimate="Student planners sell from about $1-$5 on Etsy, with bundles to about $30; demand peaks in August-September and January. "
                 "**Estimate**: 10-40 sales/month in back-to-school peaks, fewer mid-term (~$140-$560/month at $14). Not guaranteed.",
        files=[f"upload/{SLUG}.zip (Letter + A4 PDFs, calculator .xlsx x2, README.pdf)", "upload/README.pdf"], previews=prev))
