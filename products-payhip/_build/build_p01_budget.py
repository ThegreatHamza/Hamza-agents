"""P01 - Paycheck Budget & Debt-Free Planner (XLSX, Excel + Google Sheets)"""
import random, datetime as dt, sys
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from common import *

SLUG = "01-budget-debt-free-planner"
NAME = "Budget-and-Debt-Free-Planner"
ACC = SAGE
D = pdir(SLUG)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
CATS = [("Salary / Paycheck", "Income"), ("Side income", "Income"), ("Other income", "Income"),
        ("Rent / Mortgage", "Fixed"), ("Utilities", "Fixed"), ("Phone & Internet", "Fixed"), ("Insurance", "Fixed"),
        ("Subscriptions", "Fixed"), ("Childcare", "Fixed"),
        ("Groceries", "Variable"), ("Dining out", "Variable"), ("Fuel / Transit", "Variable"), ("Household", "Variable"),
        ("Personal care", "Variable"), ("Clothing", "Variable"), ("Entertainment", "Variable"), ("Gifts", "Variable"),
        ("Health", "Variable"), ("Pets", "Variable"), ("Miscellaneous", "Variable"),
        ("Emergency fund", "Savings"), ("Sinking funds", "Savings"), ("Retirement / investing", "Savings"),
        ("Credit card payment", "Debt"), ("Car loan", "Debt"), ("Student loan", "Debt")]
NCAT = 50; C0 = 11  # Setup category rows 11..60
NTX = 1000; T0 = 7   # Transactions rows 7..1006
P0 = 8               # plan/actual rows 8..57
NDEBT = 10; DB0 = 8  # debts rows 8..17
NM = 240             # schedule months
PLAN = {"Salary / Paycheck": 4300, "Side income": 250, "Rent / Mortgage": 1450, "Utilities": 190, "Phone & Internet": 85,
        "Insurance": 120, "Subscriptions": 45, "Groceries": 480, "Dining out": 110, "Fuel / Transit": 120,
        "Household": 60, "Personal care": 40, "Clothing": 50, "Entertainment": 60, "Gifts": 40, "Health": 35,
        "Pets": 45, "Miscellaneous": 40, "Emergency fund": 200, "Sinking funds": 150, "Retirement / investing": 250,
        "Credit card payment": 380, "Car loan": 285, "Student loan": 210}
TXR = f"Transactions!$D${T0}:$D${T0+NTX-1}"; TXC = f"Transactions!$C${T0}:$C${T0+NTX-1}"
TXM = f"Transactions!$F${T0}:$F${T0+NTX-1}"; TXT = f"Transactions!$E${T0}:$E${T0+NTX-1}"


def build(example):
    wb = Workbook(); wb.remove(wb.active)
    # ---------------- Setup ----------------
    ws = wb.create_sheet("Setup")
    sheet_title(ws, "Setup", "Set your year and your categories once. Everything else updates itself.", ACC, 6)
    widths(ws, {"A": 3, "B": 30, "C": 16, "D": 4, "E": 12, "F": 50})
    ws["B6"] = "Budget year"; ws["B6"].font = font(10, True)
    ws["C6"] = 2027; style_input(ws["C6"], "0", "center")
    dv_decimal(ws, "C6", 2000, 2100)
    ws["B7"] = "Household / name (optional)"; ws["B7"].font = font(10, True)
    style_input(ws["C7"]); ws["C7"] = "The Rivera household" if example else None
    header_row(ws, 10, ["Category", "Type"], ACC, 2)
    header_row(ws, 10, ["Months"], ACC, 5)
    ws["F10"] = "Type meanings"; ws["F10"].font = font(10, True)
    notes = ["Income = money coming in", "Fixed = same bill every month", "Variable = spending that changes",
             "Savings = money you set aside", "Debt = payments on loans/cards", "",
             "Add, rename or delete categories in the yellow cells.", "Keep each category name unique.",
             "Renaming a category does not rename old transactions -", "update them too (use Find & Replace)."]
    for i, n in enumerate(notes):
        ws.cell(row=11 + i, column=6, value=n).font = font(9, False, INK, True)
    for i in range(NCAT):
        r = C0 + i
        a, b = (CATS[i] if i < len(CATS) else (None, None))
        style_input(ws.cell(row=r, column=2, value=a)); style_input(ws.cell(row=r, column=3, value=b), align="center")
    dv_list(ws, '"Income,Fixed,Variable,Savings,Debt"', f"C{C0}:C{C0+NCAT-1}")
    for i, m in enumerate(MONTHS):
        c = ws.cell(row=11 + i, column=5, value=m); style_calc(c, align="center")
    print_setup(ws, False, f"A1:F{C0+NCAT-1}")
    protect(ws)

    # ---------------- Transactions ----------------
    ws = wb.create_sheet("Transactions")
    sheet_title(ws, "Transactions", "Log every money movement. Amounts are always positive - the category decides if it is income or spending.", ACC, 7)
    widths(ws, {"A": 13, "B": 34, "C": 24, "D": 13, "E": 12, "F": 10, "G": 30})
    header_row(ws, 6, ["Date", "Description", "Category", "Amount", "Type (auto)", "Month (auto)", "Notes"], ACC)
    catrng = f"Setup!$B${C0}:$B${C0+NCAT-1}"
    for i in range(NTX):
        r = T0 + i
        style_input(ws.cell(row=r, column=1), DATE, "center"); style_input(ws.cell(row=r, column=2))
        style_input(ws.cell(row=r, column=3)); style_input(ws.cell(row=r, column=4), MONEY, "right")
        ws.cell(row=r, column=5, value=f'=IF(C{r}="","",IFERROR(INDEX(Setup!$C${C0}:$C${C0+NCAT-1},MATCH(C{r},{catrng},0)),"Check category"))')
        ws.cell(row=r, column=6, value=f'=IF(A{r}="","",IF(YEAR(A{r})=Setup!$C$6,MONTH(A{r}),"Other year"))')
        style_calc(ws.cell(row=r, column=5), align="center"); style_calc(ws.cell(row=r, column=6), "0", align="center")
        style_input(ws.cell(row=r, column=7))
    dv_list(ws, f"={catrng}", f"C{T0}:C{T0+NTX-1}", "Pick a category (edit the list on Setup)")
    dv_date(ws, f"A{T0}:A{T0+NTX-1}"); dv_decimal(ws, f"D{T0}:D{T0+NTX-1}", 0, 1e9)
    ws.conditional_formatting.add(f"E{T0}:F{T0+NTX-1}", FormulaRule(formula=[f'OR(E{T0}="Check category",F{T0}="Other year")'], fill=fill("F8D7DA")))
    ws.freeze_panes = "A7"; ws.auto_filter.ref = f"A6:G{T0+NTX-1}"
    print_setup(ws, True, None, "6:6")
    if example:
        rnd = random.Random(7); rows = []
        for m in range(1, 13):
            d = lambda day: dt.date(2027, m, min(day, 28))
            rows += [(d(1), "Paycheck - employer", "Salary / Paycheck", 2150), (d(15), "Paycheck - employer", "Salary / Paycheck", 2150),
                     (d(3), "Rent", "Rent / Mortgage", 1450), (d(6), "Electric + water", "Utilities", round(rnd.uniform(160, 215), 2)),
                     (d(8), "Mobile + home internet", "Phone & Internet", 85), (d(10), "Car + renters insurance", "Insurance", 120),
                     (d(12), "Streaming + cloud storage", "Subscriptions", 42.97), (d(2), "Emergency fund transfer", "Emergency fund", 200),
                     (d(16), "Sinking funds transfer", "Sinking funds", 150), (d(16), "Retirement contribution", "Retirement / investing", 250),
                     (d(18), "Visa card payment", "Credit card payment", 380), (d(20), "Car loan", "Car loan", 285),
                     (d(22), "Student loan", "Student loan", 210)]
            for w in (4, 11, 18, 25):
                rows.append((d(w), "Supermarket", "Groceries", round(rnd.uniform(95, 130), 2)))
            for w in (7, 21):
                rows.append((d(w), "Gas station", "Fuel / Transit", round(rnd.uniform(42, 60), 2)))
            for w in rnd.sample(range(1, 28), 3):
                rows.append((d(w), rnd.choice(["Pizza night", "Coffee + brunch", "Takeout"]), "Dining out", round(rnd.uniform(18, 45), 2)))
            rows += [(d(rnd.randint(1, 27)), "Cleaning supplies", "Household", round(rnd.uniform(25, 70), 2)),
                     (d(rnd.randint(1, 27)), "Haircut / toiletries", "Personal care", round(rnd.uniform(20, 55), 2)),
                     (d(rnd.randint(1, 27)), "Movie / games", "Entertainment", round(rnd.uniform(20, 70), 2)),
                     (d(rnd.randint(1, 27)), "Pet food", "Pets", round(rnd.uniform(35, 50), 2))]
            if m % 2 == 0: rows.append((d(rnd.randint(1, 27)), "Clothes", "Clothing", round(rnd.uniform(30, 110), 2)))
            if m % 3 == 0: rows.append((d(rnd.randint(1, 27)), "Freelance design job", "Side income", round(rnd.uniform(300, 650), 2)))
            if m in (5, 12): rows.append((d(rnd.randint(1, 27)), "Birthday / holiday gifts", "Gifts", round(rnd.uniform(60, 180), 2)))
            if m in (2, 9): rows.append((d(rnd.randint(1, 27)), "Pharmacy / co-pay", "Health", round(rnd.uniform(20, 60), 2)))
        rows.sort(key=lambda x: x[0])
        for i, (a, b, c, amt) in enumerate(rows):
            r = T0 + i
            ws.cell(row=r, column=1, value=a); ws.cell(row=r, column=2, value=b)
            ws.cell(row=r, column=3, value=c); ws.cell(row=r, column=4, value=amt)
    protect(ws)

    # ---------------- Budget Plan + Actuals ----------------
    for name, sub in [("Budget Plan", "Type what you PLAN to earn and spend in each category, month by month (yellow cells)."),
                      ("Actuals", "Automatic: what really happened, summed from the Transactions sheet.")]:
        ws = wb.create_sheet(name)
        sheet_title(ws, name, sub, ACC, 15)
        widths(ws, {"A": 26, "B": 10, **{L(c): 10.5 for c in range(3, 15)}, "O": 13})
        for j in range(12): ws.cell(row=6, column=3 + j, value=j + 1).font = font(7, False, "BBBBBB")
        header_row(ws, 7, ["Category", "Type"] + MONTHS + ["Year total"], ACC)
        for i in range(NCAT):
            r = P0 + i; sr = C0 + i
            ws.cell(row=r, column=1, value=f'=IF(Setup!B{sr}="","",Setup!B{sr})')
            ws.cell(row=r, column=2, value=f'=IF(Setup!C{sr}="","",Setup!C{sr})')
            style_calc(ws.cell(row=r, column=1)); style_calc(ws.cell(row=r, column=2), align="center")
            for j in range(12):
                c = ws.cell(row=r, column=3 + j)
                if name == "Budget Plan":
                    style_input(c, MONEY, "right")
                    if example and i < len(CATS) and CATS[i][0] in PLAN:
                        c.value = PLAN[CATS[i][0]]
                else:
                    c.value = f'=IF($A{r}="","",SUMIFS({TXR},{TXC},$A{r},{TXM},{L(3+j)}$6))'
                    style_calc(c, MONEY)
            ws.cell(row=r, column=15, value=f'=IF($A{r}="","",SUM(C{r}:N{r}))'); style_calc(ws.cell(row=r, column=15), MONEY, True, SAND)
        if name == "Budget Plan": dv_decimal(ws, f"C{P0}:N{P0+NCAT-1}", 0, 1e9)
        ws.freeze_panes = "C8"
        print_setup(ws, True, f"A1:O{P0+NCAT-1}", "7:7")
        protect(ws)

    # ---------------- Monthly View ----------------
    ws = wb.create_sheet("Monthly View")
    sheet_title(ws, "Monthly View", "Pick a month in the yellow cell: plan vs. actual for every category.", ACC, 9)
    widths(ws, {"A": 26, "B": 11, "C": 13, "D": 13, "E": 14, "F": 11, "G": 3, "H": 36, "I": 14, "J": 14})
    ws["A6"] = "Month"; ws["A6"].font = font(11, True)
    ws["B6"] = "Jan"; style_input(ws["B6"], None, "center"); ws["B6"].font = font(12, True)
    dv_list(ws, f"=Setup!$E$11:$E$22", "B6")
    ws["C6"] = '=MATCH(B6,Setup!$E$11:$E$22,0)'; ws["C6"].font = font(7, False, "BBBBBB")
    header_row(ws, 8, ["Category", "Type", "Planned", "Actual", "Remaining / extra", "% used"], ACC)
    R0, R1 = 9, 9 + NCAT - 1
    for i in range(NCAT):
        r = R0 + i; pr = P0 + i
        ws.cell(row=r, column=1, value=f"='Budget Plan'!A{pr}")
        ws.cell(row=r, column=2, value=f"='Budget Plan'!B{pr}")
        ws.cell(row=r, column=3, value=f'=IF(A{r}="","",INDEX(\'Budget Plan\'!$C{pr}:$N{pr},$C$6))')
        ws.cell(row=r, column=4, value=f'=IF(A{r}="","",INDEX(Actuals!$C{pr}:$N{pr},$C$6))')
        ws.cell(row=r, column=5, value=f'=IF(A{r}="","",IF(B{r}="Income",D{r}-C{r},C{r}-D{r}))')
        ws.cell(row=r, column=6, value=f'=IF(OR(A{r}="",N(C{r})=0),"",D{r}/C{r})')
        for c_ in range(1, 7):
            style_calc(ws.cell(row=r, column=c_), [None, None, MONEY, MONEY, MONEY, PCT][c_ - 1], align="center" if c_ == 2 else None)
    ws.conditional_formatting.add(f"E{R0}:E{R1}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True), fill=fill("FBE3E1")))
    ws.conditional_formatting.add(f"F{R0}:F{R1}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1.5, color="7E9F8A"))
    header_row(ws, 8, ["Summary", "Planned", "Actual"], INK, 8)
    labels = ["Income", "Fixed", "Variable", "Savings", "Debt"]
    for k, t in enumerate(labels):
        r = 9 + k
        ws.cell(row=r, column=8, value=t if t == "Income" else f"{t} spending" if t in ("Fixed", "Variable") else f"{t}")
        ws.cell(row=r, column=9, value=f'=SUMIF($B${R0}:$B${R1},"{t}",$C${R0}:$C${R1})')
        ws.cell(row=r, column=10, value=f'=SUMIF($B${R0}:$B${R1},"{t}",$D${R0}:$D${R1})')
        for c_ in (8, 9, 10): style_calc(ws.cell(row=r, column=c_), MONEY if c_ > 8 else None)
    r = 14
    ws.cell(row=r, column=8, value="Left to assign (income - all outflows)")
    ws.cell(row=r, column=9, value="=I9-SUM(I10:I13)"); ws.cell(row=r, column=10, value="=J9-SUM(J10:J13)")
    for c_ in (8, 9, 10): style_calc(ws.cell(row=r, column=c_), MONEY if c_ > 8 else None, True, SAND)
    ws.cell(row=15, column=8, value="Zero-based tip: aim for a planned 'Left to assign' of 0 - every dollar gets a job.").font = font(8, False, GREY, True)
    ws.conditional_formatting.add("I14:J14", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    ws.freeze_panes = "A9"
    print_setup(ws, True, f"A1:J{R1}", "8:8")
    protect(ws)

    # ---------------- Dashboard ----------------
    ws = wb.create_sheet("Dashboard", 0)
    sheet_title(ws, "Year Dashboard", "Your whole year at a glance. Fully automatic.", ACC, 9)
    widths(ws, {"A": 12, **{L(c): 14 for c in range(2, 10)}})
    ws["A5"] = '=IF(Setup!C7="","",Setup!C7)'; ws["A5"].font = font(10, True, ACC)
    header_row(ws, 7, ["Month", "Income", "Fixed", "Variable", "Savings", "Debt payments", "Total out", "Net (in - out)", "Savings rate"], ACC)
    for m in range(12):
        r = 8 + m
        ws.cell(row=r, column=1, value=MONTHS[m])
        for k, t in enumerate(["Income", "Fixed", "Variable", "Savings", "Debt"]):
            ws.cell(row=r, column=2 + k, value=f'=SUMIFS({TXR},{TXM},{m+1},{TXT},"{t}")')
        ws.cell(row=r, column=7, value=f"=SUM(C{r}:F{r})")
        ws.cell(row=r, column=8, value=f"=B{r}-G{r}")
        ws.cell(row=r, column=9, value=f'=IF(B{r}=0,"",E{r}/B{r})')
        for c_ in range(1, 10): style_calc(ws.cell(row=r, column=c_), ([None] + [MONEY] * 7 + [PCT])[c_ - 1], align="center" if c_ == 1 else None)
    r = 20
    ws.cell(row=r, column=1, value="Year")
    for c_ in range(2, 9): ws.cell(row=r, column=c_, value=f"=SUM({L(c_)}8:{L(c_)}19)")
    ws.cell(row=r, column=9, value='=IF(B20=0,"",E20/B20)')
    for c_ in range(1, 10): style_calc(ws.cell(row=r, column=c_), ([None] + [MONEY] * 7 + [PCT])[c_ - 1], True, SAND)
    ws.conditional_formatting.add("H8:H20", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    # KPI tiles
    kp = [("Total income", "=B20"), ("Total spending", "=C20+D20"), ("Saved", "=E20"), ("Debt paid", "=F20"),
          ("Avg monthly net", '=IF(COUNTIF(B8:B19,">0")=0,0,H20/COUNTIF(B8:B19,">0"))')]
    # simpler: KPI rows
    for k, (lab, f_) in enumerate(kp):
        ws.cell(row=22, column=2 + k, value=lab).font = font(9, True, GREY)
        c = ws.cell(row=23, column=2 + k, value=f_); c.number_format = MONEY0; c.font = Font(name=F, size=15, bold=True, color=INK)
        ws.cell(row=22, column=2 + k).alignment = Alignment(horizontal="center"); c.alignment = Alignment(horizontal="center")
    ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.title = "Income vs. money out"
    ch.add_data(Reference(ws, min_col=2, min_row=7, max_row=19), titles_from_data=True)
    ch.add_data(Reference(ws, min_col=7, min_row=7, max_row=19), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=8, max_row=19))
    ch.height = 7.5; ch.width = 15.5; ch.y_axis.scaling.min = 0; ch.roundedCorners = False; ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.series[0].graphicalProperties.solidFill = SAGE; ch.series[1].graphicalProperties.solidFill = TERRA
    ws.add_chart(ch, "A25")
    pie = PieChart(); pie.title = "Where the money went (year)"
    pie.add_data(Reference(ws, min_col=3, max_col=6, min_row=20), from_rows=True, titles_from_data=False)
    pie.set_categories(Reference(ws, min_col=3, max_col=6, min_row=7))
    pie.height = 7.5; pie.width = 9.5; pie.roundedCorners = False; pie.legend.overlay = False; pie.title.overlay = False
    from openpyxl.chart.series import DataPoint
    for i_, col_ in enumerate([INK, MUSTARD, SAGE, TERRA]):
        pt = DataPoint(idx=i_); pt.graphicalProperties.solidFill = col_; pie.series[0].dPt.append(pt)
    ws.add_chart(pie, "F25")
    print_setup(ws, True, "A1:J40", fit_height=1)
    protect(ws)

    # ---------------- Bills ----------------
    ws = wb.create_sheet("Bills & Subscriptions")
    sheet_title(ws, "Bills & Subscriptions", "List every recurring bill - see its true monthly cost, even yearly ones.", ACC, 8)
    widths(ws, {"A": 28, "B": 18, "C": 12, "D": 15, "E": 12, "F": 10, "G": 15, "H": 26})
    header_row(ws, 6, ["Bill / subscription", "Category", "Amount", "How often", "Due (day/date)", "Autopay?", "Monthly cost (auto)", "Notes"], ACC)
    ex = [("Rent", "Rent / Mortgage", 1450, "Monthly", "1st", "No"), ("Electric", "Utilities", 120, "Monthly", "6th", "Yes"),
          ("Water", "Utilities", 210, "Quarterly", "Jan/Apr/Jul/Oct", "Yes"), ("Mobile + internet", "Phone & Internet", 85, "Monthly", "8th", "Yes"),
          ("Car insurance", "Insurance", 720, "Yearly", "Mar 10", "No"), ("Streaming", "Subscriptions", 15.49, "Monthly", "12th", "Yes"),
          ("Cloud storage", "Subscriptions", 2.99, "Monthly", "12th", "Yes"), ("Gym", "Health", 9.5, "Every 2 weeks", "Fri", "Yes")]
    for i in range(40):
        r = 7 + i
        for c_ in range(1, 7):
            style_input(ws.cell(row=r, column=c_), MONEY if c_ == 3 else None, "right" if c_ == 3 else "left")
        style_input(ws.cell(row=r, column=8))
        ws.cell(row=r, column=7, value=f'=IF(OR(C{r}="",D{r}=""),"",C{r}*IF(D{r}="Weekly",52/12,IF(D{r}="Every 2 weeks",26/12,IF(D{r}="Monthly",1,IF(D{r}="Quarterly",1/3,IF(D{r}="Twice a year",1/6,1/12))))))')
        style_calc(ws.cell(row=r, column=7), MONEY)
        if example and i < len(ex):
            for c_, v in enumerate(ex[i]): ws.cell(row=r, column=c_ + 1, value=v)
    dv_list(ws, '"Weekly,Every 2 weeks,Monthly,Quarterly,Twice a year,Yearly"', "D7:D46")
    dv_list(ws, '"Yes,No"', "F7:F46"); dv_decimal(ws, "C7:C46", 0, 1e9)
    ws["F48"] = "Total per month"; ws["F48"].font = font(10, True)
    ws["G48"] = "=SUM(G7:G46)"; style_calc(ws["G48"], MONEY, True, SAND)
    ws["F49"] = "Total per year"; ws["F49"].font = font(10, True)
    ws["G49"] = "=G48*12"; style_calc(ws["G49"], MONEY, True, SAND)
    print_setup(ws, True, "A1:H49", "6:6")
    protect(ws)

    # ---------------- Savings & Sinking Funds ----------------
    ws = wb.create_sheet("Savings Goals")
    sheet_title(ws, "Savings Goals & Sinking Funds", "Big expenses coming? Split them into a small monthly amount.", ACC, 8)
    widths(ws, {"A": 28, "B": 13, "C": 14, "D": 13, "E": 12, "F": 14, "G": 12, "H": 22})
    header_row(ws, 6, ["Goal / fund", "Target", "Target date", "Saved so far", "Months left", "Save per month", "Progress", "Notes"], ACC)
    ex = [("Emergency fund (3 months)", 9000, dt.date(2027, 12, 31), 2400), ("Car repairs", 1200, dt.date(2027, 9, 30), 350),
          ("Holiday gifts", 800, dt.date(2027, 11, 30), 150), ("Summer trip", 2500, dt.date(2027, 7, 1), 900),
          ("New laptop", 1100, dt.date(2028, 2, 28), 100)]
    for i in range(20):
        r = 7 + i
        style_input(ws.cell(row=r, column=1)); style_input(ws.cell(row=r, column=2), MONEY, "right")
        style_input(ws.cell(row=r, column=3), DATE, "center"); style_input(ws.cell(row=r, column=4), MONEY, "right")
        style_input(ws.cell(row=r, column=8))
        ws.cell(row=r, column=5, value=f'=IF(OR(B{r}="",C{r}=""),"",MAX(1,(YEAR(C{r})-YEAR(TODAY()))*12+MONTH(C{r})-MONTH(TODAY())))')
        ws.cell(row=r, column=6, value=f'=IF(E{r}="","",MAX(0,(B{r}-N(D{r}))/E{r}))')
        ws.cell(row=r, column=7, value=f'=IF(N(B{r})=0,"",MIN(1,N(D{r})/B{r}))')
        style_calc(ws.cell(row=r, column=5), "0", align="center"); style_calc(ws.cell(row=r, column=6), MONEY); style_calc(ws.cell(row=r, column=7), PCT)
        if example and i < len(ex):
            for c_, v in enumerate(ex[i]): ws.cell(row=r, column=c_ + 1, value=v)
    dv_date(ws, "C7:C26"); dv_decimal(ws, "B7:B26", 0, 1e10); dv_decimal(ws, "D7:D26", 0, 1e10)
    ws.conditional_formatting.add("G7:G26", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color="7E9F8A"))
    ws["D28"] = "Total to save per month"; ws["D28"].font = font(10, True)
    ws["F28"] = "=SUM(F7:F26)"; style_calc(ws["F28"], MONEY, True, SAND)
    ws["A30"] = "Months left counts from today's date, so 'Save per month' updates automatically as time passes."; ws["A30"].font = font(8, False, GREY, True)
    print_setup(ws, True, "A1:H30", "6:6")
    protect(ws)

    # ---------------- Debt Payoff ----------------
    ws = wb.create_sheet("Debt Payoff")
    sheet_title(ws, "Debt Payoff Planner", "Snowball or avalanche: see your debt-free date and the order to pay.", ACC, 11)
    widths(ws, {"A": 30, "B": 13, "C": 10, "D": 13, "E": 12, "F": 14, "G": 15, "H": 3, "I": 12, "J": 3, "K": 3})
    header_row(ws, 7, ["Debt name", "Balance now", "APR %", "Minimum payment", "Pay-off order", "Paid off in (month #)", "Paid off around", "", "key"], ACC)
    exd = [("Visa card", 3200, 0.229, 95), ("Store card", 850, 0.2699, 35), ("Car loan", 9800, 0.069, 285), ("Student loan", 14500, 0.055, 210)]
    for i in range(NDEBT):
        r = DB0 + i
        style_input(ws.cell(row=r, column=1)); style_input(ws.cell(row=r, column=2), MONEY, "right")
        style_input(ws.cell(row=r, column=3), "0.00%", "right"); style_input(ws.cell(row=r, column=4), MONEY, "right")
        if example and i < len(exd):
            for c_, v in enumerate(exd[i]): ws.cell(row=r, column=c_ + 1, value=v)
        ws.cell(row=r, column=9, value=f'=IF(N(B{r})>0,IF($C$21="Avalanche (highest interest first)",-N(C{r}),N(B{r})),1E+15+ROW())')
        ws.cell(row=r, column=9).font = font(7, False, "BBBBBB")
        ws.cell(row=r, column=5, value=f'=IF(N(B{r})>0,COUNTIF($I${DB0}:$I${DB0+NDEBT-1},"<"&I{r})+COUNTIF($I${DB0}:I{r},I{r}),"")')
        ws.cell(row=r, column=6, value=f'=IF(E{r}="","",INDEX(\'Payoff Schedule\'!$D$5:$M$5,E{r}))')
        ws.cell(row=r, column=7, value=f'=IF(F{r}="","",IF(ISNUMBER(F{r}),EDATE($C$22,F{r}-1),F{r}))')
        style_calc(ws.cell(row=r, column=5), "0", True, align="center"); style_calc(ws.cell(row=r, column=6), "0", align="center")
        style_calc(ws.cell(row=r, column=7), MON, align="center")
    dv_decimal(ws, f"B{DB0}:B{DB0+NDEBT-1}", 0, 1e10); dv_decimal(ws, f"C{DB0}:C{DB0+NDEBT-1}", 0, 1); dv_decimal(ws, f"D{DB0}:D{DB0+NDEBT-1}", 0, 1e9)
    lab = [("Extra payment you can add each month", 20), ("Method", 21), ("First payment month", 22)]
    for t, r in lab:
        ws.cell(row=r, column=1, value=t).font = font(10, True)
    style_input(ws["C20"], MONEY, "right"); ws["C20"] = 250 if example else 0
    style_input(ws["C21"]); ws["C21"] = "Snowball (smallest balance first)"
    ws.merge_cells("C21:F21")
    dv_list(ws, '"Snowball (smallest balance first),Avalanche (highest interest first)"', "C21")
    style_input(ws["C22"], MON, "center"); ws["C22"] = dt.date(2027, 1, 1) if example else None
    dv_date(ws, "C22")
    res = [("Total debt today", f"=SUM(B{DB0}:B{DB0+NDEBT-1})", MONEY),
           ("Total paid towards debt each month", "='Payoff Schedule'!C3", MONEY),
           ("Months until debt-free", "='Payoff Schedule'!F3", "0"),
           ("Debt-free around", '=IF(ISNUMBER(C27),IF(C22="",C27&" months from start",EDATE(C22,C27-1)),C27)', MON),
           ("Total interest with this plan (estimate)", "='Payoff Schedule'!H3", MONEY),
           ("Interest if you paid minimums only (estimate)", f"=IFERROR(SUMPRODUCT((B{DB0}:B{DB0+NDEBT-1}>0)*1,J{DB0}:J{DB0+NDEBT-1}),0)", MONEY),
           ("Interest you could save (estimate)", '=IF(ISNUMBER(C29),MAX(0,C30-C29),"")', MONEY)]
    for k, (t, f_, fmt) in enumerate(res):
        r = 25 + k
        ws.cell(row=r, column=1, value=t).font = font(10, True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        c = ws.cell(row=r, column=3, value=f_); style_calc(c, fmt, True, SAND, "right")
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
    ws["A24"] = "Results"; ws["A24"].font = Font(name=F, size=12, bold=True, color=ACC)
    # minimum-only interest per debt (helper col J)
    for i in range(NDEBT):
        r = DB0 + i
        ws.cell(row=r, column=10, value=f'=IF(N(B{r})=0,0,IF(N(C{r})=0,0,IFERROR(MAX(0,NPER(C{r}/12,-D{r},B{r})*D{r}-B{r}),0)))')
        ws.cell(row=r, column=10).font = font(7, False, "BBBBBB"); ws.cell(row=r, column=10).number_format = MONEY
    ws.column_dimensions["I"].hidden = True; ws.column_dimensions["J"].hidden = True
    notes = ["How it works: every month you pay the minimum on every debt. Everything left in your debt budget (minimums + extra) goes to the",
             "debt that is first in line. When a debt is paid off, its minimum 'rolls' to the next one - that is the snowball effect.",
             "Snowball = smallest balance first (quick wins).  Avalanche = highest APR first (usually less interest).",
             "Estimates assume a fixed APR, no new charges and monthly compounding. Your lender's figures are the real ones.",
             "If a minimum payment is lower than the monthly interest, that debt will never shrink - the warning column shows it."]
    for k, n in enumerate(notes):
        ws.cell(row=33 + k, column=1, value=n).font = font(9, False, INK, True)
    ws["H7"] = "Warning"; ws["H7"].font = font(9, True, "C0392B")
    ws.column_dimensions["H"].width = 18
    for i in range(NDEBT):
        r = DB0 + i
        ws.cell(row=r, column=8, value=f'=IF(N(B{r})=0,"",IF(N(D{r})<=N(B{r})*N(C{r})/12,"Min < interest!",""))').font = font(9, True, "C0392B")
    print_setup(ws, True, "A1:H55", fit_height=1)
    protect(ws)

    # ---------------- Payoff Schedule ----------------
    ws = wb.create_sheet("Payoff Schedule")
    sheet_title(ws, "Payoff Schedule", "Automatic month-by-month plan (up to 20 years). Debts are shown in pay-off order.", ACC, 12)
    ws.sheet_view.showGridLines = False
    S0 = 9  # first month row; row 8 = starting balances
    FIRSTC = 4
    # summary cells
    ws["B3"] = "Monthly debt budget"; ws["C3"] = f"=SUM('Debt Payoff'!D{DB0}:D{DB0+NDEBT-1})+N('Debt Payoff'!C20)"
    ws["E3"] = "Months"; ws["F3"] = f'=IF(SUM(\'Debt Payoff\'!B{DB0}:B{DB0+NDEBT-1})=0,"Add debts",IFERROR(MATCH(1,{L(FIRSTC+NDEBT*4+3)}{S0}:{L(FIRSTC+NDEBT*4+3)}{S0+NM-1},0),"20+ years: pay more"))'
    ws["G3"] = "Interest"; ws["H3"] = f"=SUM({L(FIRSTC+NDEBT*4+2)}{S0}:{L(FIRSTC+NDEBT*4+2)}{S0+NM-1})"
    for c in ("C3", "H3"): ws[c].number_format = MONEY
    for c in ("B3", "E3", "G3"): ws[c].font = font(9, True)
    ws["B5"] = "Paid off in month #"; ws["B5"].font = font(9, True)
    ws["B6"] = "Debt (pay-off order)"; ws["B6"].font = font(9, True)
    widths(ws, {"A": 8, "B": 11, "C": 12})
    ws.cell(row=7, column=1, value="Month #"); ws.cell(row=7, column=2, value="Date"); ws.cell(row=7, column=3, value="Left after minimums")
    pool = "$C$3"
    for k in range(NDEBT):
        c0 = FIRSTC + k * 4
        # sorted debt k+1
        idx = f"MATCH({k+1},'Debt Payoff'!$E${DB0}:$E${DB0+NDEBT-1},0)"
        nm = f"IFERROR(INDEX('Debt Payoff'!$A${DB0}:$A${DB0+NDEBT-1},{idx}),\"\")"
        ws.cell(row=6, column=c0, value=f"={nm}").font = font(9, True, ACC)
        ws.merge_cells(start_row=6, start_column=c0, end_row=6, end_column=c0 + 3)
        for j, h in enumerate(["Owed", "Min", "Paid", "Balance"]):
            ws.cell(row=7, column=c0 + j, value=h)
            ws.column_dimensions[L(c0 + j)].width = 10
        # hidden helpers: APR and min for sorted k in row 4
        ws.cell(row=4, column=c0, value=f"=IFERROR(INDEX('Debt Payoff'!$C${DB0}:$C${DB0+NDEBT-1},{idx}),0)")
        ws.cell(row=4, column=c0 + 1, value=f"=IFERROR(INDEX('Debt Payoff'!$D${DB0}:$D${DB0+NDEBT-1},{idx}),0)")
        ws.cell(row=8, column=c0 + 3, value=f"=IFERROR(INDEX('Debt Payoff'!$B${DB0}:$B${DB0+NDEBT-1},{idx}),0)")
        for cc in (ws.cell(row=4, column=c0), ws.cell(row=4, column=c0 + 1)): cc.font = font(7, False, "BBBBBB")
        balc = L(c0 + 3)
        ws.cell(row=5, column=FIRSTC + k, value=f'=IF(N({balc}8)<=0,"",IF(COUNTIF({balc}{S0}:{balc}{S0+NM-1},">0.004")>={NM},"20+ yrs",COUNTIF({balc}{S0}:{balc}{S0+NM-1},">0.004")+1))')
    TB, TI, FL = FIRSTC + NDEBT * 4, FIRSTC + NDEBT * 4 + 2, FIRSTC + NDEBT * 4 + 3
    ws.cell(row=7, column=TB, value="Total balance"); ws.cell(row=7, column=TB + 1, value="Total paid")
    ws.cell(row=7, column=TI, value="Interest"); ws.cell(row=7, column=FL, value="Done?")
    ws.cell(row=8, column=TB, value=f"=SUM({','.join(L(FIRSTC+k*4+3)+'8' for k in range(NDEBT))})")
    for c_ in range(1, FL + 1):
        h = ws.cell(row=7, column=c_)
        h.font = font(9, True, "FFFFFF"); h.fill = fill(ACC); h.alignment = Alignment(horizontal="center", wrap_text=True)
    ws.cell(row=8, column=1, value="Start")
    for m in range(NM):
        r = S0 + m; p = r - 1
        ws.cell(row=r, column=1, value=m + 1)
        ws.cell(row=r, column=2, value=f"=IF('Debt Payoff'!$C$22=\"\",\"\",EDATE('Debt Payoff'!$C$22,{m}))").number_format = MON
        mins = ",".join(f"{L(FIRSTC+k*4+1)}{r}" for k in range(NDEBT))
        ws.cell(row=r, column=3, value=f"=MAX(0,{pool}-SUM({mins}))").number_format = MONEY
        for k in range(NDEBT):
            c0 = FIRSTC + k * 4
            O, Mi, Pd, B = (L(c0 + j) for j in range(4))
            ws.cell(row=r, column=c0, value=f"=ROUND({B}{p}*(1+{O}$4/12),2)")
            ws.cell(row=r, column=c0 + 1, value=f"=MIN({O}{r},{Mi}$4)")
            if k == 0:
                used = "0"
            else:
                used = "(" + "+".join(f"{L(FIRSTC+q*4+2)}{r}-{L(FIRSTC+q*4+1)}{r}" for q in range(k)) + ")"
            ws.cell(row=r, column=c0 + 2, value=f"={Mi}{r}+MIN({O}{r}-{Mi}{r},MAX(0,$C{r}-{used}))")
            ws.cell(row=r, column=c0 + 3, value=f"=MAX(0,ROUND({O}{r}-{Pd}{r},2))")
            for j in range(4): ws.cell(row=r, column=c0 + j).number_format = MONEY0
        bals = ",".join(f"{L(FIRSTC+k*4+3)}{r}" for k in range(NDEBT))
        pays = ",".join(f"{L(FIRSTC+k*4+2)}{r}" for k in range(NDEBT))
        owes = ",".join(f"{L(FIRSTC+k*4)}{r}" for k in range(NDEBT))
        prevb = ",".join(f"{L(FIRSTC+k*4+3)}{p}" for k in range(NDEBT))
        ws.cell(row=r, column=TB, value=f"=SUM({bals})").number_format = MONEY0
        ws.cell(row=r, column=TB + 1, value=f"=SUM({pays})").number_format = MONEY0
        ws.cell(row=r, column=TI, value=f"=SUM({owes})-SUM({prevb})").number_format = MONEY
        ws.cell(row=r, column=FL, value=f"=IF({L(TB)}{r}<0.01,1,0)")
        for c_ in range(1, FL + 1): ws.cell(row=r, column=c_).font = font(9)
    ws.column_dimensions[L(TB)].width = 12; ws.column_dimensions[L(TI)].width = 10
    ws.freeze_panes = "D9"
    lc = LineChart(); lc.title = "Total debt balance over time"; lc.height = 7.5; lc.width = 22
    lc.add_data(Reference(ws, min_col=TB, min_row=7, max_row=S0 + 120 - 1), titles_from_data=True)
    lc.set_categories(Reference(ws, min_col=1, min_row=S0, max_row=S0 + 120 - 1))
    lc.roundedCorners = False; lc.legend = None; lc.title.overlay = False
    lc.x_axis.delete = False; lc.y_axis.delete = False; lc.x_axis.title = "Month #"
    lc.series[0].graphicalProperties.line.solidFill = TERRA; lc.series[0].graphicalProperties.line.width = 28000
    wb["Debt Payoff"].add_chart(lc, "A40")
    print_setup(ws, True, None, "6:7"); ws.page_setup.fitToWidth = 3
    protect(ws)

    # ---------------- Start Here ----------------
    guide_sheet(wb, "Budget & Debt-Free Planner", "Excel + Google Sheets. Yellow cells = type here. Everything else is automatic.", ACC, [
        ("Quick start (10 minutes)", [
            "1. Setup: type your budget year. Check the category list - rename, add or delete categories (keep the Type column filled).",
            "2. Budget Plan: type how much you plan to earn and spend in each category for each month.",
            "3. Transactions: every few days, add what you earned and spent (date, description, category, amount). Amounts are always positive.",
            "4. Monthly View: pick a month to compare plan vs. actual. Red = over budget.",
            "5. Dashboard: your whole year in one place - income, spending, savings, debt payments and savings rate."]),
        ("The extra tools", [
            "Bills & Subscriptions: list recurring bills, including yearly ones, to see their true monthly cost.",
            "Savings Goals: sinking funds for big expenses - the sheet tells you how much to save each month.",
            "Debt Payoff: enter your debts, an extra monthly amount and a method (snowball or avalanche). You get the pay-off order, "
            "a debt-free date estimate and a month-by-month schedule (Payoff Schedule tab)."]),
        ("Tips", [
            "Use the drop-down lists - they keep your categories consistent so the totals are right.",
            "Red cells in Transactions mean a category that is not in Setup, or a date outside your budget year.",
            "Sheets are protected (no password) so formulas are safe. To change the design: Review > Unprotect Sheet (Excel) or Data > Protect sheets (Google Sheets).",
            "Google Sheets: upload the file to Google Drive, then File > Save as Google Sheets.",
            "Any currency works: the sheet shows plain numbers with 2 decimals."]),
        ("Important", ["This planner is an organisational tool. It does not give financial advice and does not promise results. "
                       "Debt figures are estimates; your lender's statements are the official numbers."]),
    ])
    wb.active = 0
    return wb


if __name__ == "__main__":
    out = D / "work"
    for ex, fn in [(True, f"{NAME}-EXAMPLE.xlsx"), (False, f"{NAME}.xlsx")]:
        wb = build(ex); p = out / fn; wb.save(p)
        print(fn, recalc(p))

    # ---------- images ----------
    ex = out / f"{NAME}-EXAMPLE.xlsx"
    o, _ = sheet_shots(ex, ["Year Dashboard", "Debt Payoff Planner", "Monthly View", "Savings Goals", "Transactions", "Bills & Sub"], out / "tmp")
    prev = finish_images(D, "Budget & Debt-Free Planner", "Paycheck budget, bills, sinking funds and a snowball/avalanche debt payoff plan in one spreadsheet.",
                         ["Excel", "Google Sheets", "Instant download"], ACC,
                         [(o["Year Dashboard"], "Your year at a glance", "Income, spending, savings and debt - all automatic", "laptop"),
                          (o["Debt Payoff Planner"], "Your debt-free date", "Snowball or avalanche - pay-off order, interest saved, month-by-month plan", "laptop"),
                          (o["Monthly View"], "Plan vs. actual, every month", "Pick a month - over-budget categories turn red", "laptop"),
                          ((o["Savings Goals"], o["Bills & Sub"]), "Sinking funds + bills", "Know exactly what to set aside each month", "paper"),
                          (o["Transactions"], "Log spending in seconds", "Drop-down categories, automatic month and type", "laptop")],
                         [o["Year Dashboard"], o["Debt Payoff Planner"]])
    # ---------- README ----------
    rd = out / "README.pdf"
    guide_pdf(rd, "Budget & Debt-Free Planner", "How to use your spreadsheet - start here", [
        ("What's in your download", [("table", [["File", "What it is"],
            [f"{NAME}.xlsx", "Your blank planner - start here. Categories are pre-filled; everything else is empty."],
            [f"{NAME}-EXAMPLE.xlsx", "The same planner filled with a full sample year so you can see how every tab works."],
            ["README.pdf", "This guide."]], [0.42, 0.58])]),
        ("Open it in 1 minute", [("bullets", [
            "<b>Excel (Windows/Mac, 2010 or newer, or Microsoft 365):</b> double-click the .xlsx file. If you see 'Enable Editing', click it.",
            "<b>Google Sheets (free):</b> go to drive.google.com, click New > File upload, choose the .xlsx file, open it, then File > Save as Google Sheets.",
            "<b>LibreOffice / Numbers:</b> open the .xlsx file directly. Apple Numbers opens it but some drop-downs may look different."])]),
        ("Set it up (10 minutes)", [("numbers", [
            "<b>Setup tab:</b> type your budget year. Rename, add or delete categories in the yellow cells and give each a Type (Income, Fixed, Variable, Savings, Debt).",
            "<b>Budget Plan tab:</b> type the amount you plan for each category in each month. Tip: type January, then copy it across to the other months.",
            "<b>Transactions tab:</b> every few days, log what came in and went out. Amounts are always positive; the category decides the rest.",
            "<b>Monthly View tab:</b> choose a month in the yellow cell to see plan vs. actual. Red = over budget.",
            "<b>Dashboard:</b> your year in numbers and charts - nothing to type."])]),
        ("The extra tools", [
            ("h3", "Debt Payoff + Payoff Schedule"),
            "Enter each debt (balance, APR, minimum payment), the extra amount you can add each month, the method and the first payment month. "
            "You get the pay-off order, the month each debt is gone, an estimated debt-free date and the interest you could save compared with paying only minimums. "
            "The Payoff Schedule tab shows every month for up to 20 years.",
            ("note", "Snowball = smallest balance first (fast wins, motivating). Avalanche = highest interest first (usually costs less). "
                     "Figures are estimates that assume a fixed APR, no new charges and monthly interest. Your lender's statements are the official numbers."),
            ("h3", "Bills & Subscriptions"),
            "List every recurring bill with how often it is paid. The sheet converts weekly, quarterly and yearly bills into a true monthly cost.",
            ("h3", "Savings Goals & Sinking Funds"),
            "Add a goal, a target amount and a date. The sheet calculates how much to set aside each month from today."]),
        ("Good to know", [("bullets", [
            "Yellow cells are for typing. Other cells hold formulas and are protected (no password) so you cannot break them by accident. "
            "To customise the design: Excel > Review > Unprotect Sheet. Google Sheets: Data > Protect sheets and ranges.",
            "Need more rows? Unprotect the sheet, insert rows inside the table, and copy the formulas down from the row above.",
            "Any currency works: amounts are plain numbers with 2 decimals.",
            "Start a new year: save a copy of the blank file, set the new year on Setup, and start logging."])]),
        ("Important", [DISCLAIMER_FIN]),
        LICENSE_BLOCK, support_block(),
    ], accent=ACC)
    names = package(D, SLUG, [out / f"{NAME}.xlsx", ex], rd)
    print("zip:", names, "previews:", prev)
    write_listing(D / "listing.md", dict(
        short="Budget & Debt-Free Planner",
        title="Budget & Debt Payoff Spreadsheet | Paycheck Budget, Bills, Sinking Funds, Debt Snowball & Avalanche | Excel + Google Sheets",
        tagline="One spreadsheet for your whole money life: plan every paycheck, track spending, and see your debt-free date.",
        price="$19 USD", launch="$14 for the first 7 days (code LAUNCH25 = 25% off) - suggestion",
        upsell="Add the Meal Planner & Grocery Kit (#09) at checkout for $7 (cross-sell); part of the Mega Bundle.",
        hook="Tired of wondering where your paycheck went? This planner gives every dollar a job, shows you plan vs. actual each month, "
             "and builds a month-by-month plan to pay off your debts with the snowball or avalanche method - no apps, no subscriptions, no bank logins.",
        benefits=["See your whole year on one dashboard: income, spending, savings, debt payments and savings rate - all automatic.",
                  "Debt payoff planner: pay-off order, debt-free date estimate and the interest you could save vs. minimum payments.",
                  "Monthly plan vs. actual with red alerts when a category goes over budget.",
                  "Sinking funds that tell you exactly what to set aside each month for big expenses.",
                  "Bills tracker that turns yearly and quarterly bills into a true monthly cost.",
                  "Private: your data stays in your own file. No bank connection, no subscription."],
        inside=["Blank planner (.xlsx) with 26 ready-made categories you can rename",
                "Example planner filled with a full sample year so you can learn by looking",
                "10 tabs: Start Here, Dashboard, Setup, Transactions (1,000 rows), Budget Plan, Actuals, Monthly View, Bills & Subscriptions, Savings Goals, Debt Payoff + Payoff Schedule (20 years)",
                "README.pdf quick-start guide"],
        formats=["Microsoft Excel 2010 or newer (Windows/Mac), Microsoft 365", "Google Sheets (free) - upload and 'Save as Google Sheets'",
                 "LibreOffice Calc", "Any currency (plain number format)"],
        notes=["Digital download - nothing is shipped.", "Formulas are protected (no password) so you can't break them by mistake.",
               "This is an organisational tool, not financial advice. Debt figures are estimates."],
        tags=["budget spreadsheet", "budget planner", "debt payoff tracker", "debt snowball", "debt avalanche", "paycheck budget",
              "sinking funds tracker", "google sheets budget", "excel budget template", "monthly budget", "zero based budget",
              "savings tracker", "bill tracker", "personal finance spreadsheet", "2027 budget"],
        faq=[("Do I need Excel?", "No. It works in free Google Sheets and LibreOffice as well as Excel."),
             ("Can I use my own categories and currency?", "Yes. Rename up to 50 categories on the Setup tab. Amounts are plain numbers, so any currency works."),
             ("Is it dated? Can I use it next year?", "You type the year on the Setup tab, so you can reuse the blank file every year.")],
        pins=["Before/after pin: 'I didn't know where my paycheck went' vs. dashboard screenshot",
              "'Debt-free date calculator' - screenshot of the Debt Payoff tab with the date highlighted",
              "'Snowball vs Avalanche: which saves more?' infographic pointing to the planner",
              "'5 sinking funds everyone needs' list pin with the Savings Goals tab",
              "'Budget with me for January 2027' pin with Monthly View screenshot"],
        hooks=["'I put my 4 debts into this spreadsheet and it told me the exact month I'll be debt-free.' (show the date cell changing when you switch to avalanche)",
               "'POV: you finally know where your paycheck goes.' (scroll Transactions, cut to the Dashboard)",
               "'Stop paying for budgeting apps. This one-time spreadsheet does it all.' (quick tour, 15 s)",
               "'Your yearly car insurance is a monthly bill - here's the math.' (Bills tab demo)"],
        communities=["Reddit r/povertyfinance and r/personalfinance: share the method/math as a helpful post; most ban links - put the link only where self-promo threads allow it",
                     "Reddit r/budget and r/DaveRamsey (weekly/self-promo threads only)", "Facebook groups on budgeting and debt-free journeys (check 'promo day' rules)",
                     "Pinterest boards: budgeting, debt free, money tips (main traffic source - 5 pins/day)", "TikTok #budgettok / #debtfreejourney"],
        leadmagnet="Free 'Debt-Free Date Mini Calculator' (Google Sheet with only the debt tab, 3 debts max) in exchange for an email on Payhip "
                   "(free product with email capture). Follow-up email 2 days later with the full planner and the launch code.",
        estimate="Comparable budget/debt spreadsheets sell from $2 to $30 on Etsy; on your own Payhip store sales come mostly from Pinterest/TikTok traffic. "
                 "A realistic **estimate** for a new store with daily posting: 0-5 sales in month 1, 10-30 sales/month after 3 months of consistent pins and videos "
                 "(about $150-$550/month at $19). Not guaranteed - depends entirely on traffic.",
        files=[f"upload/{SLUG}.zip (blank + example .xlsx + README.pdf)", "upload/README.pdf"], previews=prev))
