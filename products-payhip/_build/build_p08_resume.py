"""P08 - Resume & Cover Letter Kit: 4 ATS-friendly resumes, 2 cover letters, references (DOCX, Letter + A4),
Job Search Guide PDF, Job Application Tracker XLSX"""
import random, subprocess, datetime as dt
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from common import *

SLUG = "08-resume-cover-letter-kit"
NAME = "Job-Application-Tracker"
ACC = SKY
D = pdir(SLUG)
N, R0 = 300, 7; R1 = R0 + N - 1
NI, I0 = 100, 7; I1 = I0 + NI - 1
STAT = ["Saved", "Applied", "Interviewing", "Offer", "Rejected", "Withdrawn", "No response"]
SOURCES = ["LinkedIn", "Indeed", "Company website", "Referral", "Recruiter", "Job fair", "Glassdoor", "Other"]
RESV = ["Resume v1 - general", "Resume v2 - analytics", "Resume v3 - operations"]
COS = ["Brightline Analytics", "Northfield Supply Co.", "Greenway Transit", "Harbor Bank", "Meridian Health", "Pixel & Pine", "Lakeshore Retail",
       "Crestview Insurance", "Oakridge University", "Summit Logistics", "BlueRiver Energy", "Juniper Foods", "Atlas Media", "Corner Market Group",
       "Riverside City Council", "Nova Robotics", "Tandem Travel", "Clearwater Labs", "Maple & Co.", "Keystone Credit Union"]
ROLES = ["Data Analyst", "Junior Data Analyst", "Business Analyst", "Reporting Analyst", "Operations Analyst", "Marketing Analyst"]


def ex_apps():
    random.seed(8); rows = []; d0 = dt.date(2026, 9, 1)
    for i in range(40):
        d = d0 + dt.timedelta(days=int(i * 2.2) + random.randint(0, 1))
        st = random.choices(STAT[1:], [10, 5, 1, 9, 1, 8])[0] if d < dt.date(2026, 11, 20) else "Applied"
        last = d + dt.timedelta(days=random.randint(3, 14)) if st in ("Interviewing", "Offer", "Rejected") else (d if random.random() < .6 else None)
        rows.append([d, COS[i % len(COS)], random.choice(ROLES), random.choice(["Chicago, IL", "Remote", "Madison, WI", "Milwaukee, WI"]),
                     random.choice(["On-site", "Hybrid", "Remote"]), random.choices(SOURCES, [8, 5, 6, 2, 2, 1, 2, 1])[0], None,
                     random.choice(["$55k-$65k", "$60k-$70k", "Not listed", "$50k-$60k"]), random.choice(RESV), st, last,
                     "Taylor Kim" if st in ("Interviewing", "Offer") else None, None, None])
    for r_ in rows:
        if r_[9] == "Applied" and r_[0] < dt.date(2026, 10, 20): r_[9] = "No response"
    for idx, st in [(3, "Offer"), (6, "Rejected"), (9, "Interviewing"), (12, "Interviewing")]:
        rows[idx][9] = st; rows[idx][10] = rows[idx][0] + dt.timedelta(days=12); rows[idx][11] = "Taylor Kim" if st != "Rejected" else None
    for c in ["Atlas Media", "Nova Robotics", "Clearwater Labs"]:
        rows.append([None, c, "Data Analyst", "Remote", "Remote", "LinkedIn", None, None, None, "Saved", None, None, None, "Apply by end of month"])
    return rows


def build(example):
    wb = Workbook(); wb.remove(wb.active)
    s = wb.create_sheet("Setup")
    sheet_title(s, "Setup", "Your follow-up rule, weekly goal and lists for the dropdowns.", ACC, 6)
    widths(s, {"A": 30, "B": 14, "C": 3, "D": 30, "E": 3, "F": 18})
    for i, (lab, v) in enumerate([("Follow up after (days)", 7), ("Weekly application goal", 4 if example else 5)]):
        s.cell(row=5 + i, column=1, value=lab).font = font(10, True); style_input(s.cell(row=5 + i, column=2, value=v), "0", "center")
    dv_decimal(s, "B5:B6", 0, 365)
    header_row(s, 9, ["Sources"], ACC, 1); header_row(s, 9, ["Resume versions"], ACC, 4); header_row(s, 9, ["Status (fixed)"], INK, 6)
    for i in range(12): style_input(s.cell(row=10 + i, column=1, value=SOURCES[i] if i < len(SOURCES) else None))
    for i in range(8): style_input(s.cell(row=10 + i, column=4, value=(RESV[i] if example else ["Resume - general"][i] if i == 0 else None) if i < len(RESV) else None))
    for i, st in enumerate(STAT): style_calc(s.cell(row=10 + i, column=6, value=st))
    print_setup(s, False); protect(s)

    a = wb.create_sheet("Applications")
    sheet_title(a, "Applications", "One row per job. Status and dates drive the follow-up reminders and the dashboard.", ACC, 16)
    heads = ["Date applied", "Company", "Role", "Location", "Work type", "Source", "Job link", "Salary / range", "Resume used", "Status",
             "Last contact", "Next follow-up", "Follow-up?", "Contact name", "Contact email", "Notes", "Days since applied"]
    header_row(a, 6, heads, ACC)
    widths(a, {"A": 12, "B": 22, "C": 22, "D": 15, "E": 10, "F": 15, "G": 16, "H": 13, "I": 20, "J": 13, "K": 12, "L": 13, "M": 11, "N": 15, "O": 22, "P": 26, "Q": 10})
    rows = ex_apps() if example else []
    for i in range(N):
        r = R0 + i; v = rows[i] if i < len(rows) else [None] * 14
        for j, col in enumerate(list(range(1, 12)) + [14, 15, 16]):
            style_input(a.cell(row=r, column=col, value=v[j]), DATE if col in (1, 11) else None)
        style_calc(a.cell(row=r, column=12, value=f'=IF(AND(OR(J{r}="Applied",J{r}="Interviewing"),A{r}<>""),IF(K{r}<>"",K{r},A{r})+Setup!$B$5,"")'), DATE)
        style_calc(a.cell(row=r, column=13, value=f'=IF(L{r}="","",IF(L{r}<=TODAY(),"Due",""))'), None, True, None, "center")
        style_calc(a.cell(row=r, column=17, value=f'=IF(A{r}="","",TODAY()-A{r})'), "0", align="center")
    dv_date(a, f"A{R0}:A{R1}"); dv_date(a, f"K{R0}:K{R1}")
    dv_list(a, '"On-site,Hybrid,Remote"', f"E{R0}:E{R1}"); dv_list(a, "=Setup!$A$10:$A$21", f"F{R0}:F{R1}")
    dv_list(a, "=Setup!$D$10:$D$17", f"I{R0}:I{R1}"); dv_list(a, "=Setup!$F$10:$F$16", f"J{R0}:J{R1}")
    for st, col in [("Interviewing", "DCE7F5"), ("Offer", "D8EBDD"), ("Rejected", "F3DEDC"), ("Saved", "EEEAE4"), ("Applied", "FFF1C9"), ("No response", "EEEAE4")]:
        a.conditional_formatting.add(f"J{R0}:J{R1}", CellIsRule(operator="equal", formula=[f'"{st}"'], fill=fill(col)))
    a.conditional_formatting.add(f"M{R0}:M{R1}", CellIsRule(operator="equal", formula=['"Due"'], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    a.freeze_panes = "C7"; a.auto_filter.ref = f"A6:Q{R1}"
    print_setup(a, True, f"A1:Q{R1}", "6:6"); protect(a)

    iv = wb.create_sheet("Interviews")
    sheet_title(iv, "Interview Log", "Prepare, record the questions you were asked, and never forget a thank-you note.", ACC, 10)
    header_row(iv, 6, ["Date", "Company", "Role", "Round", "Format", "Interviewer(s)", "Questions they asked", "How it went (1-5)", "Thank-you sent?", "Next step"], ACC)
    widths(iv, {"A": 12, "B": 22, "C": 20, "D": 15, "E": 11, "F": 20, "G": 44, "H": 11, "I": 11, "J": 26})
    exi = [(dt.date(2026, 9, 18), 3, "Phone screen", "Phone", "Recruiter", "Tell me about yourself; salary expectations", 4, "Yes", "Technical round"),
           (dt.date(2026, 9, 29), 3, "Technical", "Video", "Lead analyst", "SQL joins; explain a dashboard you built", 4, "Yes", "Final round"),
           (dt.date(2026, 10, 9), 3, "Final", "In person", "Head of data + HR", "Conflict example (STAR); why us?", 5, "Yes", "Offer received"),
           (dt.date(2026, 10, 2), 6, "Phone screen", "Phone", "Recruiter", "Availability; remote experience", 3, "Yes", "Waiting"),
           (dt.date(2026, 10, 21), 9, "Phone screen", "Video", "Hiring manager", "Excel skills; biggest data mistake", 4, "No", "Send thank-you!"),
           (dt.date(2026, 11, 4), 12, "Assessment", "Video", "Take-home task", "Clean and summarise a sales dataset", 4, "Yes", "Results in 1 week")]
    exr = ex_apps()
    for i in range(NI):
        r = I0 + i
        v = [exi[i][0], exr[exi[i][1]][1], exr[exi[i][1]][2]] + list(exi[i][2:]) if example and i < len(exi) else [None] * 10
        for j in range(10): style_input(iv.cell(row=r, column=j + 1, value=v[j]), DATE if j == 0 else None)
    dv_date(iv, f"A{I0}:A{I1}"); dv_list(iv, '"Phone screen,First round,Technical,Assessment,Final,Other"', f"D{I0}:D{I1}")
    dv_list(iv, '"Phone,Video,In person"', f"E{I0}:E{I1}"); dv_list(iv, '"1,2,3,4,5"', f"H{I0}:H{I1}"); dv_list(iv, '"Yes,No"', f"I{I0}:I{I1}")
    iv.conditional_formatting.add(f"I{I0}:I{I1}", CellIsRule(operator="equal", formula=['"No"'], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    iv.freeze_panes = "C7"; print_setup(iv, True, None, "6:6"); protect(iv)

    db = wb.create_sheet("Dashboard", 0)
    sheet_title(db, "Job Search Dashboard", "Updates automatically from Applications and Interviews.", ACC, 11)
    widths(db, {"A": 3, "B": 20, "C": 13, "D": 13, "E": 13, "F": 3, "G": 18, "H": 12, "I": 13, "J": 12, "K": 13})
    A_, J_, F_ = f"Applications!$A${R0}:$A${R1}", f"Applications!$J${R0}:$J${R1}", f"Applications!$F${R0}:$F${R1}"
    sent = f'COUNTIFS({A_},">0",{J_},"<>Saved")'
    tiles = [("Applications sent", f"={sent}", "0"), ("Active", f'=COUNTIF({J_},"Applied")+COUNTIF({J_},"Interviewing")', "0"),
             ("Interviews logged", f'=COUNT(Interviews!$A${I0}:$A${I1})', "0"), ("Offers", f'=COUNTIF({J_},"Offer")', "0"),
             ("Response rate", f'=IFERROR((COUNTIF({J_},"Interviewing")+COUNTIF({J_},"Offer")+COUNTIF({J_},"Rejected"))/{sent},"")', PCT),
             ("Interview rate", f'=IFERROR((COUNTIF({J_},"Interviewing")+COUNTIF({J_},"Offer"))/{sent},"")', PCT),
             ("Follow-ups due", f'=COUNTIF(Applications!$M${R0}:$M${R1},"Due")', "0"),
             ("Thank-yous missing", f'=COUNTIFS(Interviews!$A${I0}:$A${I1},">0",Interviews!$I${I0}:$I${I1},"No")', "0")]
    for (lab, f, fmt), col in zip(tiles, ["B", "C", "D", "E", "G", "H", "I", "J"]):
        c = db[f"{col}6"]; c.value = lab; c.font = font(9, True, "FFFFFF"); c.fill = fill(ACC); c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c = db[f"{col}7"]; c.value = f; style_calc(c, fmt, True, CREAM, "center"); c.font = Font(name=F, size=16, bold=True, color=INK)
    db.row_dimensions[6].height = 30; db.row_dimensions[7].height = 32
    for col in ("I", "J"):
        db.conditional_formatting.add(f"{col}7", CellIsRule(operator="greaterThan", formula=["0"], font=Font(color="C0392B", bold=True, size=16)))
    header_row(db, 10, ["Status", "Count", "Share"], ACC, 2)
    for i, st in enumerate(STAT):
        r = 11 + i
        style_calc(db.cell(row=r, column=2, value=f"=Setup!F{10+i}"))
        style_calc(db.cell(row=r, column=3, value=f'=COUNTIF({J_},B{r})'), "0", align="center")
        style_calc(db.cell(row=r, column=4, value=f'=IF(SUM($C$11:$C$17)=0,"",C{r}/SUM($C$11:$C$17))'), PCT)
    header_row(db, 10, ["Source", "Sent", "Interviews", "Offers", "Interview rate"], ACC, 7)
    for i in range(12):
        r = 11 + i
        style_calc(db.cell(row=r, column=7, value=f'=IF(Setup!A{10+i}="","",Setup!A{10+i})'))
        cs = f'{F_},$G{r}'
        style_calc(db.cell(row=r, column=8, value=f'=IF(G{r}="","",COUNTIFS({cs},{A_},">0",{J_},"<>Saved"))'), "0", align="center")
        style_calc(db.cell(row=r, column=9, value=f'=IF(G{r}="","",COUNTIFS({cs},{J_},"Interviewing")+COUNTIFS({cs},{J_},"Offer"))'), "0", align="center")
        style_calc(db.cell(row=r, column=10, value=f'=IF(G{r}="","",COUNTIFS({cs},{J_},"Offer"))'), "0", align="center")
        style_calc(db.cell(row=r, column=11, value=f'=IF(OR(G{r}="",N(H{r})=0),"",I{r}/H{r})'), PCT)
    db.conditional_formatting.add("K11:K22", DataBarRule(start_type="num", start_value=0, end_type="max", color="9DB7D5"))
    header_row(db, 25, ["Week starting", "Applications", "Goal"], ACC, 2)
    db["E25"] = "Last 8 weeks (up to your latest application)"; db["E25"].font = font(9, False, GREY, True)
    last = f'IF(MAX({A_})=0,TODAY(),MAX({A_}))'
    for k in range(8):
        r = 26 + k
        style_calc(db.cell(row=r, column=2, value=f"={last}-WEEKDAY({last},2)+1-{7*(7-k)}"), DATE)
        style_calc(db.cell(row=r, column=3, value=f'=COUNTIFS({A_},">="&B{r},{A_},"<"&B{r}+7)'), "0", align="center")
        style_calc(db.cell(row=r, column=4, value="=Setup!$B$6"), "0", align="center")
    ch = BarChart(); ch.title = "Applications per week vs. goal"; ch.height = 7; ch.width = 15
    ch.add_data(Reference(db, min_col=3, max_col=4, min_row=25, max_row=33), titles_from_data=True)
    ch.set_categories(Reference(db, min_col=2, min_row=26, max_row=33)); ch.x_axis.number_format = "d mmm"
    ch.title.overlay = False; ch.legend.overlay = False; ch.legend.position = "b"; ch.roundedCorners = False
    ch.x_axis.delete = False; ch.y_axis.delete = False; ch.y_axis.scaling.min = 0
    ch.series[0].graphicalProperties.solidFill = ACC; ch.series[1].graphicalProperties.solidFill = "C9D6E6"
    db.add_chart(ch, "G25")
    print_setup(db, True, "A1:K40", fit_height=1); protect(db)
    wb._sheets = [wb["Dashboard"], wb["Applications"], wb["Interviews"], wb["Setup"]]
    guide_sheet(wb, "Job Application Tracker", "Every application, follow-up and interview in one place.", ACC, [
        ("Start in 3 steps", ["1. Setup: choose how many days to wait before following up and your weekly goal. Edit sources and resume versions.",
                              "2. Applications: one row per job. Leave 'Date applied' empty and use status 'Saved' for jobs you plan to apply to.",
                              "3. Update the status and 'Last contact' date whenever you hear back. Log every interview on the Interviews sheet."]),
        ("What updates by itself", ["Next follow-up date and a red 'Due' flag when it is time to follow up (for status Applied or Interviewing).",
                                    "Dashboard: applications sent, response and interview rates, results by source, weekly progress vs. goal."]),
        ("Tips", ["Response rate = (Interviewing + Offer + Rejected) / applications sent. Interview rate = (Interviewing + Offer) / applications sent.",
                  "Use 'Resume used' to see which version gets more interviews (filter the Applications sheet).",
                  "Sheets are protected without a password (Review > Unprotect Sheet to customise)."])])
    wb.active = 0
    return wb


def verify(p):
    import openpyxl
    rows = [r for r in ex_apps()]; wb = openpyxl.load_workbook(p, data_only=True); db = wb["Dashboard"]
    sent = sum(1 for r in rows if r[0] and r[9] != "Saved")
    resp = sum(1 for r in rows if r[9] in ("Interviewing", "Offer", "Rejected"))
    exp = [sent, sum(1 for r in rows if r[9] == "Offer"), resp / sent]
    got = [db["B7"].value, db["E7"].value, db["G7"].value]
    print("expected", exp, "got", got); assert got[0] == exp[0] and got[1] == exp[1] and abs(got[2] - exp[2]) < 1e-9
    li = sum(1 for r in rows if r[5] == "LinkedIn" and r[0] and r[9] != "Saved")
    print("LinkedIn sent", db["H11"].value, li); assert db["H11"].value == li
    print("weeks", [(db.cell(row=r, column=2).value, db.cell(row=r, column=3).value) for r in range(26, 34)])


GUIDE = [
 ("How to use this kit", [
  "This kit gives you four resume designs, two cover letters, a references page, a job application tracker and this guide. "
  "The sample person, <b>Alex Morgan</b>, is fictional - every name, company, number and contact detail is an example to replace.",
  ("numbers", ["Pick the resume design that suits your field (see the table below). Both US Letter and A4 versions are included.",
               "Replace the sample text with your own. Keep the headings - applicant tracking systems (ATS) look for them.",
               "Tailor the summary, skills and top bullets for each job using the checklist in section 3.",
               "Save as PDF unless the job post asks for Word (File > Save As / Download > PDF).",
               "Log the application in the tracker and follow up when it says 'Due'."]),
  ("table", [["Design", "Best for", "Font"], ["1 Classic", "Operations, finance, healthcare, public sector, any traditional field", "Cambria"],
             ["2 Modern", "Marketing, tech, creative and start-up roles", "Calibri"], ["3 Executive", "Managers and senior roles with longer histories", "Cambria + Calibri"],
             ["4 Compact", "Students, graduates, career changers (education first)", "Arial"]], [0.2, 0.58, 0.22]),
  ("note", "Fonts are standard Office/Google Docs fonts and are not embedded. If a font is missing on your computer, Word or Docs replaces it with a similar one - "
           "or choose any clean font yourself (Calibri, Arial, Cambria, Garamond, Georgia).")]),
 ("1. Make your resume ATS-friendly", [
  "Many employers use software (an applicant tracking system) to store and search applications. Simple, well-structured resumes are easiest for both software and people to read. These templates already follow these rules:",
  ("bullets", ["One column, real text - no text boxes, tables for layout, images or icons.", "Standard headings: Summary, Experience, Education, Skills.",
               "Dates on the same line as each job title, in one consistent format.", "Contact details in the body of the page, not in the header or footer.",
               "Keywords from the job post written exactly as the post writes them (e.g. 'project management', not only 'PM')."]),
  ("note", "No tool or template can guarantee that an application passes a specific employer's system or gets an interview. Relevant experience and tailoring matter most.")]),
 ("2. Write bullets that show results", [
  "Use the <b>Action + Task + Result</b> formula: start with a strong verb, say what you did, and finish with the result - a number if you have one.",
  ("table", [["Weak", "Stronger"], ["Responsible for social media.", "Planned and published 20+ posts a month across 3 platforms, growing followers by 35% in a year."],
             ["Helped with customer complaints.", "Resolved 40+ customer issues a week, keeping satisfaction scores above 4.6/5."],
             ["Did reports.", "Built a weekly sales report in Excel that cut preparation time from 4 hours to 30 minutes."]], [0.35, 0.65]),
  ("h3", "Numbers to look for"),
  ("bullets", ["How many: people, customers, projects, products, orders.", "How much: money saved, revenue, budget managed.",
               "How fast: time saved, deadlines met, turnaround.", "How well: errors reduced, ratings, rankings, awards."]),
  ("h3", "60 action verbs"),
  "<b>Lead:</b> led, managed, supervised, coached, mentored, directed, coordinated, delegated, hired, trained.  "
  "<b>Build:</b> created, designed, launched, built, developed, introduced, set up, wrote, produced, established.  "
  "<b>Improve:</b> improved, reduced, increased, streamlined, simplified, automated, upgraded, fixed, resolved, saved.  "
  "<b>Analyse:</b> analysed, measured, tracked, forecast, evaluated, researched, tested, audited, identified, reported.  "
  "<b>Communicate:</b> presented, negotiated, persuaded, trained, explained, wrote, edited, promoted, advised, partnered.  "
  "<b>Deliver:</b> achieved, completed, delivered, exceeded, won, secured, shipped, organised, scheduled, prioritised."]),
 ("3. Tailor in 15 minutes per job", [
  ("numbers", ["Copy the job post into a document. Highlight skills, tools and duties that appear more than once.",
               "Rewrite your summary's first sentence to match the job title and the top 2 requirements.",
               "Reorder your Skills line so the highlighted skills come first (only list skills you really have).",
               "Move your most relevant bullet to the top of each job. Add the post's wording where it is true for you.",
               "Check the file name: Firstname-Lastname-Resume-Company.pdf.",
               "Log it in the tracker with the resume version you used."])]),
 ("4. Cover letters that get read", [
  "Keep it under one page and about 250-350 words. Use the structure in the two templates:",
  ("table", [["Paragraph", "What to write"], ["Opening", "The role you're applying for and one line on why you're a strong match."],
             ["Proof", "One or two results that match the job's top requirements."], ["Why them", "A specific reason you want this company (a project, value, product)."],
             ["Close", "Thank them, invite a conversation, give your contact details."]], [0.22, 0.78]),
  "Classic letter: formal tone for traditional employers. Modern letter: friendlier tone with three result bullets - good for start-ups and creative roles."]),
 ("5. Prepare for interviews", [
  "Use the <b>STAR</b> method for behaviour questions: <b>S</b>ituation, <b>T</b>ask, <b>A</b>ction, <b>R</b>esult. Prepare 6-8 stories you can adapt.",
  ("h3", "20 common interview questions to practise"),
  ("numbers", ["Tell me about yourself.", "Why do you want this job?", "Why are you leaving your current role?", "What are your strengths?",
               "What is a weakness you are working on?", "Tell me about a time you solved a difficult problem.", "Describe a conflict at work and how you handled it.",
               "Tell me about a mistake you made.", "Describe a time you worked under pressure.", "Tell me about a time you led a team or project.",
               "How do you prioritise when everything is urgent?", "Tell me about a time you had to learn something quickly.",
               "Describe a time you disagreed with your manager.", "What achievement are you most proud of?", "How do you handle feedback?",
               "Where do you see yourself in a few years?", "Why should we hire you?", "What do you know about our company?",
               "What are your salary expectations?", "What questions do you have for us?"]),
  ("h3", "5 good questions to ask them"),
  ("bullets", ["What would success look like in the first 90 days?", "What are the biggest challenges for this team right now?",
               "How do you measure performance in this role?", "What do people enjoy most about working here?", "What are the next steps in the process?"])]),
 ("6. Email templates", [
  ("h3", "Follow-up after applying (7-10 days later)"),
  ("code", "Subject: Application for [Job Title] - [Your Name]\nHi [Name],\nI applied for the [Job Title] role on [date] and wanted to confirm you received my application. "
           "I'm excited about [one specific thing] and believe my experience in [skill] would help your team [goal].\nThank you for your time,\n[Your Name]  |  [Phone]"),
  ("h3", "Thank-you note (same day as the interview)"),
  ("code", "Subject: Thank you - [Job Title] interview\nHi [Name],\nThank you for taking the time to talk with me today about the [Job Title] role. "
           "I enjoyed learning about [topic you discussed], and it confirmed my interest in the team.\nIf helpful, I'm happy to share more about [relevant example].\nBest regards,\n[Your Name]"),
  ("h3", "Accepting an offer"),
  ("code", "Subject: Offer acceptance - [Your Name]\nDear [Name],\nThank you for the offer for the [Job Title] position. I'm pleased to accept, with a start date of [date] and a salary of [amount] as discussed. "
           "Please let me know if you need anything from me before I start.\nSincerely,\n[Your Name]"),
  ("h3", "Politely declining"),
  ("code", "Subject: [Job Title] offer\nDear [Name],\nThank you for offering me the [Job Title] role. After careful thought, I have decided to accept another position that better matches my current goals. "
           "I enjoyed meeting the team and hope our paths cross again.\nKind regards,\n[Your Name]")]),
 ("7. Using the job application tracker", [
  ("bullets", ["Open it in Excel, Google Sheets (File > Save as Google Sheets) or LibreOffice.", "Applications: one row per job; change the Status as things move.",
               "Next follow-up is calculated from the last contact (or application) date plus your follow-up days. 'Due' turns red when it is time.",
               "Interviews: log every round, the questions asked, and whether you sent a thank-you note.",
               "Dashboard: applications sent, response and interview rates, results by source, and weekly progress vs. your goal."]),
  ("note", "Response and interview rates depend on your field, location and the job market. Use them to compare your own approaches over time, not as a promise of results.")]),
]


if __name__ == "__main__":
    out = D / "work"; docs = out / "docs"
    for ex, fn in [(True, f"{NAME}-EXAMPLE.xlsx"), (False, f"{NAME}.xlsx")]:
        wb = build(ex); p = out / fn; wb.save(p); print(fn, recalc(p))
    ex = out / f"{NAME}-EXAMPLE.xlsx"; verify(ex)
    for f in docs.glob("*.docx"): f.unlink()
    r = subprocess.run(["node", str(ROOT / "_build" / "p08_docs.js"), str(docs)], capture_output=True, text=True); print(r.stdout[-300:], r.stderr[-500:])
    for f in docs.glob("*.docx"): subprocess.run(["zip", "-d", str(f), "*/"], capture_output=True)
    guide = out / "Job-Search-Guide.pdf"
    guide_pdf(guide, "The Job Search Guide", "Resumes that get read, cover letters, interviews and follow-ups", GUIDE + [LICENSE_BLOCK], accent=ACC)
    tmp = out / "tmp"; tmp.mkdir(exist_ok=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(tmp)] + [str(f) for f in sorted(docs.glob("*-Letter.docx"))], capture_output=True, timeout=300)
    shots = {}
    for f in sorted(tmp.glob("*-Letter.pdf")):
        shots[f.stem] = render_pages(f, [1], str(tmp / ("pg-" + f.stem)), 110)[0]
    gp = render_pages(guide, [1, 2, 3], str(tmp / "guide"), 110)
    o, _ = sheet_shots(ex, ["Job Search Dashboard", "Applications"], tmp)
    prev = finish_images(D, "Resume & Cover Letter Kit", "4 ATS-friendly resume templates, 2 cover letters, references page, job search guide and application tracker.",
                         ["Word", "Google Docs", "US Letter + A4"], ACC,
                         [((shots["Resume-1-Classic-Letter"], shots["Resume-2-Modern-Letter"]), "4 clean, ATS-friendly designs", "Classic and Modern shown - plus Executive and Compact", "paper"),
                          ((shots["Resume-3-Executive-Letter"], shots["Resume-4-Compact-Letter"]), "For every stage of your career", "Executive for senior roles, Compact for graduates", "paper"),
                          ((shots["Cover-Letter-1-Classic-Letter"], shots["References-Page-Letter"]), "Matching cover letters + references", "Fill-in-the-blank letters that are easy to tailor", "paper"),
                          (o["Job Search Dashboard"], "Job application tracker", "Follow-up reminders, response rates, results by source", "laptop"),
                          ((gp[1], gp[2]), "The Job Search Guide", "ATS tips, bullet formula, 60 verbs, STAR, 20 questions, email scripts", "paper")],
                         [shots["Resume-2-Modern-Letter"], shots["Resume-1-Classic-Letter"]], cover_kinds=("paper",))
    rd = out / "README.pdf"
    guide_pdf(rd, "Resume & Cover Letter Kit", "Read me first", [
        ("What's in your download", [("table", [["File", "What it is"],
            ["Resume-1-Classic / 2-Modern / 3-Executive / 4-Compact (.docx)", "Four one-page resume designs, each in US Letter and A4."],
            ["Cover-Letter-1-Classic / 2-Modern (.docx)", "Two matching cover letters with fill-in prompts, Letter and A4."],
            ["References-Page (.docx)", "A matching references page, Letter and A4."],
            [f"{NAME}.xlsx + -EXAMPLE.xlsx", "Job application tracker (blank and filled example)."],
            ["Job-Search-Guide.pdf", "How to tailor, write results-focused bullets, prepare for interviews and follow up."],
            ["README.pdf", "This guide."]], [0.5, 0.5])]),
        ("Open and edit", [("bullets", [
            "<b>Microsoft Word</b> (2010+, Word for Mac, Word online): double-click the .docx.",
            "<b>Google Docs</b>: drive.google.com > New > File upload > right-click > Open with > Google Docs. Then File > Download > PDF.",
            "<b>Pages / LibreOffice</b>: open the .docx directly (check spacing after opening).",
            "US Letter = USA/Canada. A4 = most other countries.",
            "Alex Morgan is fictional. Replace every name, number, company and contact detail with your own."])]),
        ("Good to know", [("bullets", [
            "Fonts (Cambria, Calibri, Arial) are standard in Word and Google Docs. They are not included or embedded.",
            "Delete any section you don't need; the layout adjusts.", "Send your resume as a PDF unless the employer asks for Word.",
            "No template can guarantee interviews or job offers."])]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    files = sorted(docs.glob("*.docx")) + [out / f"{NAME}.xlsx", ex, guide]
    names = package(D, SLUG, files, rd); print(len(names), names[:3], prev)
    write_listing(D / "listing.md", dict(
        short="Resume & Cover Letter Kit",
        title="Resume Template Kit for Word & Google Docs | 4 ATS-Friendly Resumes, Cover Letters, References, Job Tracker & Job Search Guide | US Letter + A4",
        tagline="Four clean resume designs, matching cover letters, a job tracker and a practical job search guide - edit in Word or Google Docs.",
        price="$19 USD", launch="$14 launch week - suggestion",
        upsell="Upsell idea: offer a 'Career Reset' bundle with the Focus Digital Planner (#05) for $29.",
        hook="Job hunting is stressful enough without fighting a fancy template that breaks when you edit it. These resumes are simple, clean and easy for "
             "both people and applicant tracking systems to read - and the kit includes the cover letters, tracker and guide to finish the job.",
        benefits=["4 one-page resume designs: Classic, Modern, Executive and Compact (graduates and career changers).",
                  "ATS-friendly structure: one column, real text, standard headings, no text boxes or images.",
                  "2 matching cover letters with fill-in prompts, plus a references page.",
                  "US Letter and A4 versions of every document.",
                  "Job application tracker with follow-up reminders, interview log and a dashboard of response rates by source.",
                  "Job Search Guide: bullet formula, 60 action verbs, tailoring checklist, STAR method, 20 practice questions and 4 email scripts."],
        inside=["14 .docx files (4 resumes, 2 cover letters, 1 references page - each in US Letter and A4)",
                f"{NAME}.xlsx (blank) + example", "Job-Search-Guide.pdf", "README.pdf"],
        formats=["Microsoft Word 2010+ / Word for Mac / Word online", "Google Docs", "Apple Pages and LibreOffice (check spacing)", "Excel / Google Sheets for the tracker"],
        notes=["Instant digital download. Edit as many times as you like.", "Sample content is fictional.", "No template can guarantee interviews or offers."],
        tags=["resume template", "ats resume template", "resume template word", "google docs resume", "cover letter template", "professional resume",
              "modern resume template", "simple resume", "job application tracker", "job search planner", "student resume", "executive resume",
              "one page resume", "a4 resume template", "career change resume"],
        faq=[("Will this get me through ATS?", "The layout follows widely shared ATS-friendly practices (one column, real text, standard headings). "
              "No template can guarantee results - your experience and tailoring matter most."),
             ("Do I need Microsoft Word?", "No. Google Docs is free and opens all files. Pages and LibreOffice also work."),
             ("Can I change colours and fonts?", "Yes - everything is editable. Keep a clean, readable font for best results.")],
        pins=["'Resume bullet formula: Action + Task + Result' (before/after)", "'60 action verbs for your resume'", "'Classic vs. Modern resume: which one fits your job?'",
              "'20 interview questions to practise' (list)", "'How to tailor your resume in 15 minutes'"],
        hooks=["'Your resume bullet is boring. Let's fix it in 10 seconds.' (weak vs. strong bullet)",
               "'I tracked every job application. Here's my response rate by source.' (tracker dashboard, example data)",
               "'Stop using two-column resumes for online applications - here's why.'",
               "'The thank-you email I send after every interview.' (show template)"],
        communities=["Reddit r/resumes and r/jobs (give feedback and advice; link only where allowed)", "LinkedIn posts: bullet formula carousels",
                     "Facebook groups for job seekers and new graduates", "University career groups (ask moderators first)", "Pinterest boards: 'Resume tips', 'Job search', 'Career advice'"],
        leadmagnet="Free '60 resume action verbs' one-page PDF with email capture, followed by a launch code for the full kit.",
        estimate="Resume bundles sell from about $7-$10 on Etsy and $15-$40 on creative marketplaces. Demand is steady all year with peaks in January and graduation season. "
                 "**Estimate**: 10-40 sales/month with Pinterest and short videos (~$190-$760/month at $19). Not guaranteed.",
        files=[f"upload/{SLUG}.zip (14 .docx + tracker .xlsx x2 + guide PDF + README.pdf)", "upload/README.pdf"], previews=prev))
