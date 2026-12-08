"""P03 - Landlord Rental Property Tracker (XLSX)"""
import random, datetime as dt
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from common import *

SLUG = "03-landlord-rental-tracker"
NAME = "Landlord-Rental-Property-Tracker"
ACC = SKY
D = pdir(SLUG)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NPROP, PP0 = 10, 12
NCAT, EC0 = 22, 26
NUNIT, U0 = 50, 8
NI, I0 = 1500, 7
NE, E0 = 1000, 7
NM, M0 = 200, 7
CATS = ["Advertising", "Auto and travel", "Cleaning and maintenance", "Commissions", "Insurance", "Legal and professional fees",
        "Management fees", "Mortgage interest", "Other interest", "Repairs", "Supplies", "Property taxes", "Utilities", "HOA fees",
        "Landscaping / snow", "Pest control", "Appliances / capital improvements", "Other",
        "Mortgage principal (cash flow only)", "Depreciation (from your accountant)"]
NON_OP = ("Mortgage interest", "Other interest", "Mortgage principal (cash flow only)", "Depreciation (from your accountant)")
INCTYPES = "Rent,Late fee,Pet rent,Parking,Laundry / vending,Utility reimbursement,Other income"
PROPS = [("Maple Duplex", "14 Maple Ave", 2, 285000, 68000, 1450), ("Oak Street Condo", "220 Oak St #3B", 1, 165000, 41000, 820),
         ("Birch Fourplex", "9 Birch Rd", 4, 520000, 135000, 2650)]
UNITS = [("Maple Duplex", "A", "J. Carter", dt.date(2026, 8, 1), dt.date(2027, 7, 31), 1650, 1650, 1, "Occupied"),
         ("Maple Duplex", "B", "S. Nguyen", dt.date(2026, 3, 1), dt.date(2027, 2, 28), 1600, 1600, 1, "Occupied"),
         ("Oak Street Condo", "3B", "M. Patel", dt.date(2026, 11, 1), dt.date(2027, 10, 31), 1350, 1350, 1, "Occupied"),
         ("Birch Fourplex", "1", "R. Alvarez", dt.date(2026, 6, 1), dt.date(2027, 5, 31), 1250, 1250, 1, "Occupied"),
         ("Birch Fourplex", "2", "K. Johnson", dt.date(2026, 9, 15), dt.date(2027, 9, 14), 1275, 1275, 5, "Occupied"),
         ("Birch Fourplex", "3", "T. Okafor", dt.date(2027, 1, 1), dt.date(2027, 12, 31), 1225, 1225, 1, "Occupied"),
         ("Birch Fourplex", "4", None, None, None, 1250, None, 1, "Vacant")]


def build(example):
    wb = Workbook(); wb.remove(wb.active)
    # ---------- Setup ----------
    ws = wb.create_sheet("Setup")
    sheet_title(ws, "Setup", "Your year, your properties and your expense categories.", ACC, 7)
    widths(ws, {"A": 34, "B": 26, "C": 9, "D": 15, "E": 17, "F": 17, "G": 3})
    ws["A6"] = "Year"; ws["A6"].font = font(10, True); ws["B6"] = 2027; style_input(ws["B6"], "0", "right"); dv_decimal(ws, "B6", 2000, 2100)
    ws["A7"] = "Owner / portfolio name"; ws["A7"].font = font(10, True); style_input(ws["B7"]); ws["B7"] = "Example Rentals LLC" if example else None
    ws["A8"] = "Lease alert: warn this many days before a lease ends"; ws["A8"].font = font(10, True); ws["B8"] = 60; style_input(ws["B8"], "0", "right")
    header_row(ws, 11, ["Property name (short)", "Address", "Units", "Purchase price", "Cash invested (down payment, closing, rehab)", "Monthly mortgage payment (info)"], ACC, height=42)
    for i in range(NPROP):
        r = PP0 + i
        v = PROPS[i] if (example and i < len(PROPS)) else (None,) * 6
        for j in range(6):
            style_input(ws.cell(row=r, column=1 + j, value=v[j]), [None, None, "0", MONEY0, MONEY0, MONEY][j], "right" if j >= 2 else "left")
    header_row(ws, EC0 - 1, ["Expense categories (similar to common rental-expense lines - confirm with your tax pro)"], ACC)
    ws.merge_cells(start_row=EC0 - 1, start_column=1, end_row=EC0 - 1, end_column=3)
    for i in range(NCAT):
        style_input(ws.cell(row=EC0 + i, column=1, value=CATS[i] if i < len(CATS) else None))
    ws.cell(row=EC0, column=4, value="Rows marked 'cash flow only' or 'Depreciation' are kept out of NOI automatically.").font = font(8, False, GREY, True)
    print_setup(ws, False, f"A1:F{EC0+NCAT-1}"); protect(ws)
    PR = f"Setup!$A${PP0}:$A${PP0+NPROP-1}"; CR = f"Setup!$A${EC0}:$A${EC0+NCAT-1}"

    # ---------- Rent Roll ----------
    ws = wb.create_sheet("Rent Roll")
    sheet_title(ws, "Rent Roll", "Every unit, tenant and lease in one place. Lease alerts are automatic.", ACC, 13)
    heads = ["Property", "Unit", "Tenant", "Phone / email", "Lease start", "Lease end", "Monthly rent", "Deposit held", "Due day",
             "Status", "Days to lease end", "Alert", "key"]
    header_row(ws, 7, heads, ACC, height=36)
    widths(ws, {"A": 20, "B": 8, "C": 18, "D": 22, "E": 12, "F": 12, "G": 12, "H": 12, "I": 8, "J": 11, "K": 11, "L": 16, "M": 4})
    for i in range(NUNIT):
        r = U0 + i
        for c_ in range(1, 11):
            style_input(ws.cell(row=r, column=c_), [None, None, None, None, DATE, DATE, MONEY, MONEY, "0", None][c_ - 1],
                        "right" if c_ in (7, 8) else ("center" if c_ in (2, 5, 6, 9, 10) else "left"))
        ws.cell(row=r, column=11, value=f'=IF(F{r}="","",F{r}-TODAY())')
        ws.cell(row=r, column=12, value=f'=IF(A{r}="","",IF(J{r}="Vacant","Vacant",IF(K{r}="","",IF(K{r}<0,"Lease expired",IF(K{r}<=Setup!$B$8,"Renew soon","OK")))))')
        ws.cell(row=r, column=13, value=f'=IF(A{r}="","",A{r}&"|"&B{r})')
        style_calc(ws.cell(row=r, column=11), "0", align="center"); style_calc(ws.cell(row=r, column=12), align="center")
        ws.cell(row=r, column=13).font = font(7, False, "BBBBBB")
        if example and i < len(UNITS):
            u = UNITS[i]
            for c_, v in zip((1, 2, 3, 5, 6, 7, 8, 9, 10), u): ws.cell(row=r, column=c_, value=v)
            if u[2]: ws.cell(row=r, column=4, value="tenant@email.com")
    dv_list(ws, f"={PR}", f"A{U0}:A{U0+NUNIT-1}"); dv_list(ws, '"Occupied,Vacant,Notice given,Renovation"', f"J{U0}:J{U0+NUNIT-1}")
    dv_date(ws, f"E{U0}:F{U0+NUNIT-1}"); dv_decimal(ws, f"G{U0}:H{U0+NUNIT-1}", 0, 1e9)
    ws.conditional_formatting.add(f"L{U0}:L{U0+NUNIT-1}", CellIsRule(operator="equal", formula=['"Renew soon"'], fill=fill("FFF1C9"), font=Font(color="8A6100", bold=True)))
    ws.conditional_formatting.add(f"L{U0}:L{U0+NUNIT-1}", CellIsRule(operator="equal", formula=['"Lease expired"'], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    ws.conditional_formatting.add(f"L{U0}:L{U0+NUNIT-1}", CellIsRule(operator="equal", formula=['"Vacant"'], fill=fill("E8EEF5"), font=Font(color=SKY, bold=True)))
    ws.column_dimensions["M"].hidden = True
    ws.freeze_panes = "C8"; print_setup(ws, True, f"A1:L{U0+NUNIT-1}", "7:7"); protect(ws)

    # ---------- Income ----------
    ws = wb.create_sheet("Income")
    sheet_title(ws, "Income", "Log rent and other income as it arrives. Security deposits are not income - keep them on the Rent Roll.", ACC, 9)
    header_row(ws, 6, ["Date", "Property", "Unit", "Tenant (auto)", "Type", "Amount", "Method", "Notes", "Month"], ACC)
    widths(ws, {"A": 12, "B": 20, "C": 8, "D": 18, "E": 20, "F": 12, "G": 13, "H": 26, "I": 7})
    for i in range(NI):
        r = I0 + i
        for c_ in (1, 2, 3, 5, 6, 7, 8):
            style_input(ws.cell(row=r, column=c_), DATE if c_ == 1 else (MONEY if c_ == 6 else None), "center" if c_ in (1, 3) else ("right" if c_ == 6 else "left"))
        ws.cell(row=r, column=4, value=f"=IF(B{r}=\"\",\"\",IFERROR(INDEX('Rent Roll'!$C${U0}:$C${U0+NUNIT-1},MATCH(B{r}&\"|\"&C{r},'Rent Roll'!$M${U0}:$M${U0+NUNIT-1},0)),\"\"))")
        ws.cell(row=r, column=9, value=f'=IF(A{r}="","",IF(YEAR(A{r})=Setup!$B$6,MONTH(A{r}),0))')
        style_calc(ws.cell(row=r, column=4)); style_calc(ws.cell(row=r, column=9), "0", align="center")
    dv_list(ws, f"={PR}", f"B{I0}:B{I0+NI-1}"); dv_list(ws, f'"{INCTYPES}"', f"E{I0}:E{I0+NI-1}")
    dv_list(ws, '"Bank transfer,Online portal,Check,Cash,Card,Other"', f"G{I0}:G{I0+NI-1}")
    dv_date(ws, f"A{I0}:A{I0+NI-1}"); dv_decimal(ws, f"F{I0}:F{I0+NI-1}", 0, 1e9)
    ws.freeze_panes = "A7"; ws.auto_filter.ref = f"A6:I{I0+NI-1}"; print_setup(ws, True, None, "6:6"); protect(ws)
    if example:
        rnd = random.Random(3); r = I0
        for m in range(1, 13):
            for u in UNITS:
                if u[2] is None: continue
                if u[1] == "B" and m >= 3: tenant_ok = True
                pay = u[5]
                if u[2] == "K. Johnson" and m == 4: pay = 800
                if u[2] == "T. Okafor" and m == 11: pay = 900
                if u[2] == "M. Patel" and m == 12: continue
                day = u[7] + rnd.choice([0, 0, 1, 2, 3])
                for c_, v in {1: dt.date(2027, m, min(day, 28)), 2: u[0], 3: u[1], 5: "Rent", 6: pay, 7: "Online portal"}.items():
                    ws.cell(row=r, column=c_, value=v)
                r += 1
                if u[2] == "K. Johnson" and m == 4:
                    for c_, v in {1: dt.date(2027, 4, 20), 2: u[0], 3: u[1], 5: "Rent", 6: 475, 7: "Bank transfer", 8: "Balance of April rent"}.items(): ws.cell(row=r, column=c_, value=v)
                    r += 1
                    for c_, v in {1: dt.date(2027, 4, 20), 2: u[0], 3: u[1], 5: "Late fee", 6: 50, 7: "Bank transfer"}.items(): ws.cell(row=r, column=c_, value=v)
                    r += 1
            for c_, v in {1: dt.date(2027, m, 28), 2: "Birch Fourplex", 3: "-", 5: "Laundry / vending", 6: round(rnd.uniform(60, 110), 2), 7: "Cash"}.items():
                ws.cell(row=r, column=c_, value=v)
            r += 1

    # ---------- Expenses ----------
    ws = wb.create_sheet("Expenses")
    sheet_title(ws, "Expenses", "Every cost, tagged by property and category. Save receipts!", ACC, 8)
    header_row(ws, 6, ["Date", "Property", "Category", "Vendor", "Description", "Amount", "Receipt saved?", "Month"], ACC)
    widths(ws, {"A": 12, "B": 20, "C": 30, "D": 18, "E": 28, "F": 12, "G": 10, "H": 7})
    for i in range(NE):
        r = E0 + i
        for c_ in range(1, 8):
            style_input(ws.cell(row=r, column=c_), DATE if c_ == 1 else (MONEY if c_ == 6 else None), "center" if c_ in (1, 7) else ("right" if c_ == 6 else "left"))
        ws.cell(row=r, column=8, value=f'=IF(A{r}="","",IF(YEAR(A{r})=Setup!$B$6,MONTH(A{r}),0))'); style_calc(ws.cell(row=r, column=8), "0", align="center")
    dv_list(ws, f"={PR}", f"B{E0}:B{E0+NE-1}"); dv_list(ws, f"={CR}", f"C{E0}:C{E0+NE-1}"); dv_list(ws, '"Yes,No"', f"G{E0}:G{E0+NE-1}")
    dv_date(ws, f"A{E0}:A{E0+NE-1}"); dv_decimal(ws, f"F{E0}:F{E0+NE-1}", 0, 1e9)
    ws.freeze_panes = "A7"; ws.auto_filter.ref = f"A6:H{E0+NE-1}"; print_setup(ws, True, None, "6:6"); protect(ws)
    if example:
        rnd = random.Random(9); r = E0
        def add(d, p, c, v, desc, a):
            nonlocal r
            for c_, val in {1: d, 2: p, 3: c, 4: v, 5: desc, 6: a, 7: "Yes"}.items(): ws.cell(row=r, column=c_, value=val)
            r += 1
        for m in range(1, 13):
            add(dt.date(2027, m, 1), "Maple Duplex", "Mortgage interest", "Bank", "Mortgage - interest part", round(1050 - m * 2.1, 2))
            add(dt.date(2027, m, 1), "Maple Duplex", "Mortgage principal (cash flow only)", "Bank", "Mortgage - principal part", round(400 + m * 2.1, 2))
            add(dt.date(2027, m, 1), "Oak Street Condo", "Mortgage interest", "Bank", "Mortgage - interest part", round(590 - m * 1.2, 2))
            add(dt.date(2027, m, 1), "Oak Street Condo", "Mortgage principal (cash flow only)", "Bank", "Mortgage - principal part", round(230 + m * 1.2, 2))
            add(dt.date(2027, m, 1), "Birch Fourplex", "Mortgage interest", "Bank", "Mortgage - interest part", round(1920 - m * 3.9, 2))
            add(dt.date(2027, m, 1), "Birch Fourplex", "Mortgage principal (cash flow only)", "Bank", "Mortgage - principal part", round(730 + m * 3.9, 2))
            add(dt.date(2027, m, 5), "Oak Street Condo", "HOA fees", "Oak HOA", "Monthly HOA", 285)
            add(dt.date(2027, m, 12), "Birch Fourplex", "Utilities", "City utilities", "Water / sewer common", round(rnd.uniform(180, 260), 2))
            add(dt.date(2027, m, 15), "Birch Fourplex", "Management fees", "PM company", "8% management", 400)
            if m in (4, 5, 6, 7, 8, 9, 10): add(dt.date(2027, m, 20), "Birch Fourplex", "Landscaping / snow", "GreenCo", "Lawn care", 120)
            if m in (1, 2, 12): add(dt.date(2027, m, 20), "Birch Fourplex", "Landscaping / snow", "GreenCo", "Snow removal", 150)
        add(dt.date(2027, 2, 9), "Maple Duplex", "Repairs", "Ace Plumbing", "Water heater repair - unit B", 385)
        add(dt.date(2027, 3, 3), "Maple Duplex", "Cleaning and maintenance", "Sparkle Clean", "Turnover clean - unit B", 240)
        add(dt.date(2027, 3, 1), "All properties" if False else "Maple Duplex", "Insurance", "Insurer", "Annual landlord policy", 1340)
        add(dt.date(2027, 3, 1), "Birch Fourplex", "Insurance", "Insurer", "Annual landlord policy", 2650)
        add(dt.date(2027, 3, 1), "Oak Street Condo", "Insurance", "Insurer", "HO-6 policy", 520)
        add(dt.date(2027, 4, 15), "Maple Duplex", "Property taxes", "County", "Property tax - 1st half", 2100)
        add(dt.date(2027, 10, 15), "Maple Duplex", "Property taxes", "County", "Property tax - 2nd half", 2100)
        add(dt.date(2027, 4, 15), "Birch Fourplex", "Property taxes", "County", "Property tax - 1st half", 3900)
        add(dt.date(2027, 10, 15), "Birch Fourplex", "Property taxes", "County", "Property tax - 2nd half", 3900)
        add(dt.date(2027, 6, 1), "Oak Street Condo", "Property taxes", "County", "Annual property tax", 2350)
        add(dt.date(2027, 5, 22), "Birch Fourplex", "Appliances / capital improvements", "Appliance Depot", "New fridge - unit 3", 899)
        add(dt.date(2027, 7, 8), "Birch Fourplex", "Advertising", "Listing site", "Vacancy ad - unit 4", 45)
        add(dt.date(2027, 8, 30), "Birch Fourplex", "Pest control", "BugAway", "Quarterly treatment", 160)
        add(dt.date(2027, 11, 4), "Oak Street Condo", "Repairs", "HandyPro", "Dishwasher fix", 175)
        add(dt.date(2027, 12, 20), "Maple Duplex", "Legal and professional fees", "CPA", "Bookkeeping review", 300)

    # ---------- Rent Tracker ----------
    ws = wb.create_sheet("Rent Tracker")
    sheet_title(ws, "Rent Tracker", "Rent received per unit per month (from the Income sheet). Green = paid in full, amber = partial, red = nothing yet.", ACC, 18)
    header_row(ws, 7, ["Property", "Unit", "Tenant", "Rent"] + MONTHS + ["Collected", "Expected (12 x rent)"], ACC, height=36)
    widths(ws, {"A": 20, "B": 7, "C": 16, "D": 10, **{L(c): 8.5 for c in range(5, 17)}, "Q": 11, "R": 12})
    for j in range(12): ws.cell(row=6, column=5 + j, value=j + 1).font = font(7, False, "BBBBBB")
    IR = lambda c: f"Income!${c}${I0}:${c}${I0+NI-1}"
    for i in range(NUNIT):
        r = 8 + i; ur = U0 + i
        ws.cell(row=r, column=1, value=f"=IF('Rent Roll'!A{ur}=\"\",\"\",'Rent Roll'!A{ur})")
        ws.cell(row=r, column=2, value=f"=IF(A{r}=\"\",\"\",'Rent Roll'!B{ur})")
        ws.cell(row=r, column=3, value=f"=IF(A{r}=\"\",\"\",'Rent Roll'!C{ur}&\"\")")
        ws.cell(row=r, column=4, value=f"=IF(A{r}=\"\",\"\",N('Rent Roll'!G{ur}))")
        for j in range(12):
            ws.cell(row=r, column=5 + j, value=f'=IF(A{r}="","",SUMIFS({IR("F")},{IR("B")},$A{r},{IR("C")},$B{r},{IR("E")},"Rent",{IR("I")},{L(5+j)}$6))')
            style_calc(ws.cell(row=r, column=5 + j), MONEY0)
        ws.cell(row=r, column=17, value=f'=IF(A{r}="","",SUM(E{r}:P{r}))')
        ws.cell(row=r, column=18, value=f'=IF(A{r}="","",D{r}*12)')
        for c_ in (1, 2, 3): style_calc(ws.cell(row=r, column=c_))
        style_calc(ws.cell(row=r, column=4), MONEY0); style_calc(ws.cell(row=r, column=17), MONEY0, True, SAND); style_calc(ws.cell(row=r, column=18), MONEY0)
    rng = f"E8:P{7+NUNIT}"
    ws.conditional_formatting.add(rng, FormulaRule(formula=['AND($A8<>"",$D8>0,E8>=$D8)'], fill=fill("DFF0E3")))
    ws.conditional_formatting.add(rng, FormulaRule(formula=['AND($A8<>"",E8>0,E8<$D8)'], fill=fill("FFF1C9")))
    ws["Q5"] = "Latest month logged:"; ws["Q5"].font = font(8, False, GREY, True)
    ws["R5"] = f'=MAX({IR("I")})'; ws["R5"].font = font(8, True, GREY); ws["R5"].number_format = "0"
    ws.conditional_formatting.add(rng, FormulaRule(formula=['AND($A8<>"",$C8<>"",E8=0,E$6<=$R$5)'], fill=fill("FBE3E1")))
    ws.freeze_panes = "E8"; print_setup(ws, True, f"A1:R{7+NUNIT}", "7:7"); protect(ws)

    # ---------- Property Summary ----------
    ws = wb.create_sheet("Property Summary")
    sheet_title(ws, "Property Summary", "Year totals per property: income, expenses by category, NOI, cash flow and return estimates.", ACC, 12)
    widths(ws, {"A": 40, **{L(c): 15 for c in range(2, 13)}})
    header_row(ws, 6, ["Line"] + [f"Property {k+1}" for k in range(NPROP)] + ["All properties"], ACC)
    for k in range(NPROP):
        ws.cell(row=7, column=2 + k, value=f'=IF(Setup!A{PP0+k}="","",Setup!A{PP0+k})')
        style_calc(ws.cell(row=7, column=2 + k), bold=True, bg=SAND, align="center"); ws.cell(row=7, column=2 + k).alignment = Alignment(horizontal='center', wrap_text=True)
    ws.cell(row=7, column=1, value="Property").font = font(10, True); ws.cell(row=7, column=12, value="Total").font = font(10, True)
    ER = lambda c: f"Expenses!${c}${E0}:${c}${E0+NE-1}"
    r = 8
    ws.cell(row=r, column=1, value="INCOME").font = font(10, True, ACC); r += 1
    inc0 = r
    for t in INCTYPES.split(","):
        ws.cell(row=r, column=1, value=t)
        for k in range(NPROP):
            col = L(2 + k)
            ws.cell(row=r, column=2 + k, value=f'=IF({col}$7="","",SUMIFS({IR("F")},{IR("B")},{col}$7,{IR("E")},$A{r},{IR("I")},">0"))')
        ws.cell(row=r, column=12, value=f"=SUM(B{r}:K{r})")
        for c_ in range(1, 13): style_calc(ws.cell(row=r, column=c_), MONEY if c_ > 1 else None)
        r += 1
    inc1 = r - 1
    TI = r
    ws.cell(row=r, column=1, value="Total income")
    for c_ in range(2, 13): ws.cell(row=r, column=c_, value=f'=IF({L(c_)}$7="","",SUM({L(c_)}{inc0}:{L(c_)}{inc1}))' if c_ < 12 else f"=SUM(L{inc0}:L{inc1})")
    for c_ in range(1, 13): style_calc(ws.cell(row=r, column=c_), MONEY if c_ > 1 else None, True, SAND)
    r += 2
    ws.cell(row=r, column=1, value="EXPENSES").font = font(10, True, ACC); r += 1
    ex0 = r
    for i in range(NCAT):
        ws.cell(row=r, column=1, value=f'=IF(Setup!A{EC0+i}="","",Setup!A{EC0+i})')
        for k in range(NPROP):
            col = L(2 + k)
            ws.cell(row=r, column=2 + k, value=f'=IF(OR({col}$7="",$A{r}=""),"",SUMIFS({ER("F")},{ER("B")},{col}$7,{ER("C")},$A{r},{ER("H")},">0"))')
        ws.cell(row=r, column=12, value=f'=IF($A{r}="","",SUM(B{r}:K{r}))')
        for c_ in range(1, 13): style_calc(ws.cell(row=r, column=c_), MONEY if c_ > 1 else None)
        r += 1
    ex1 = r - 1
    r += 1
    def nonop(col, name):
        return f'SUMIF($A${ex0}:$A${ex1},"{name}",{col}{ex0}:{col}{ex1})'
    lines = [("Operating expenses (excl. interest, principal, depreciation)",
              lambda c: f"=SUM({c}{ex0}:{c}{ex1})-" + "-".join(nonop(c, n) for n in NON_OP), MONEY),
             ("NET OPERATING INCOME (NOI)", lambda c: f"={c}{TI}-{c}{r}", MONEY),
             ("Mortgage interest + other interest", lambda c: f"={nonop(c, NON_OP[0])}+{nonop(c, NON_OP[1])}", MONEY),
             ("Mortgage principal", lambda c: f"={nonop(c, NON_OP[2])}", MONEY),
             ("CASH FLOW (NOI - debt payments)", lambda c: f"={c}{r+1}-{c}{r+2}-{c}{r+3}", MONEY),
             ("Depreciation (entered)", lambda c: f"={nonop(c, NON_OP[3])}", MONEY),
             ("Net income before tax (NOI - interest - depreciation)", lambda c: f"={c}{r+1}-{c}{r+2}-{c}{r+5}", MONEY),
             ("Cap rate (NOI / purchase price) - estimate", None, PCT),
             ("Cash-on-cash return (cash flow / cash invested) - estimate", None, PCT)]
    base = r
    for k_, (lab, fn, fmt) in enumerate(lines):
        rr = base + k_
        ws.cell(row=rr, column=1, value=lab)
        for c_ in range(2, 13):
            col = L(c_)
            if lab.startswith("Cap rate"):
                pp = f"Setup!D{PP0+c_-2}" if c_ < 12 else f"SUM(Setup!D{PP0}:D{PP0+NPROP-1})"
                fm = f'=IF(OR({col}$7="",N({pp})=0),"",{col}{base+1}/{pp})' if c_ < 12 else f'=IF({pp}=0,"",{col}{base+1}/{pp})'
            elif lab.startswith("Cash-on-cash"):
                ci = f"Setup!E{PP0+c_-2}" if c_ < 12 else f"SUM(Setup!E{PP0}:E{PP0+NPROP-1})"
                fm = f'=IF(OR({col}$7="",N({ci})=0),"",{col}{base+4}/{ci})' if c_ < 12 else f'=IF({ci}=0,"",{col}{base+4}/{ci})'
            else:
                fm = fn(col)
                if c_ < 12: fm = f'=IF({col}$7="","",{fm[1:]})'
            ws.cell(row=rr, column=c_, value=fm)
        bold = lab.split(" (")[0].isupper()
        for c_ in range(1, 13): style_calc(ws.cell(row=rr, column=c_), fmt if c_ > 1 else None, bold, SAND if bold else None)
    SUMROW = dict(NOI=base + 1, CF=base + 4, TI=TI, NET=base + 6)
    ws.conditional_formatting.add(f"B{base}:L{base+8}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    ws.cell(row=base + 10, column=1, value="Estimates for your own tracking - not tax or investment advice. Ask your tax professional how to report rental income.").font = font(8, False, GREY, True)
    ws.freeze_panes = "B8"; print_setup(ws, True, f"A1:L{base+10}", fit_height=1); protect(ws)

    # ---------- Maintenance ----------
    ws = wb.create_sheet("Maintenance Log")
    sheet_title(ws, "Maintenance Log", "Track requests from report to repair. Add the cost to Expenses when paid.", ACC, 10)
    header_row(ws, 6, ["Date reported", "Property", "Unit", "Issue", "Priority", "Vendor", "Cost", "Status", "Date done", "Days open"], ACC)
    widths(ws, {"A": 13, "B": 20, "C": 7, "D": 34, "E": 10, "F": 18, "G": 11, "H": 12, "I": 12, "J": 10})
    exm = [(dt.date(2027, 2, 6), "Maple Duplex", "B", "No hot water", "Urgent", "Ace Plumbing", 385, "Done", dt.date(2027, 2, 9)),
           (dt.date(2027, 5, 18), "Birch Fourplex", "3", "Fridge not cooling", "High", "Appliance Depot", 899, "Done", dt.date(2027, 5, 22)),
           (dt.date(2027, 11, 1), "Oak Street Condo", "3B", "Dishwasher leaking", "Normal", "HandyPro", 175, "Done", dt.date(2027, 11, 4)),
           (dt.date(2027, 12, 2), "Birch Fourplex", "1", "Bathroom fan noisy", "Low", None, None, "Open", None)]
    for i in range(NM):
        r = M0 + i
        for c_ in range(1, 10):
            style_input(ws.cell(row=r, column=c_), DATE if c_ in (1, 9) else (MONEY if c_ == 7 else None), "center" if c_ in (1, 3, 5, 8, 9) else ("right" if c_ == 7 else "left"))
        ws.cell(row=r, column=10, value=f'=IF(A{r}="","",IF(I{r}="",TODAY()-A{r},I{r}-A{r}))'); style_calc(ws.cell(row=r, column=10), "0", align="center")
        if example and i < len(exm):
            for c_, v in enumerate(exm[i]): ws.cell(row=r, column=c_ + 1, value=v)
    dv_list(ws, f"={PR}", f"B{M0}:B{M0+NM-1}"); dv_list(ws, '"Urgent,High,Normal,Low"', f"E{M0}:E{M0+NM-1}")
    dv_list(ws, '"Open,Scheduled,Waiting on parts,Done"', f"H{M0}:H{M0+NM-1}"); dv_date(ws, f"A{M0}:A{M0+NM-1}"); dv_date(ws, f"I{M0}:I{M0+NM-1}")
    ws.conditional_formatting.add(f"H{M0}:H{M0+NM-1}", CellIsRule(operator="notEqual", formula=['"Done"'], fill=fill("FFF1C9")))
    ws.conditional_formatting.add(f"H{M0}:H{M0+NM-1}", CellIsRule(operator="equal", formula=['""'], fill=fill(INPUT_FILL)))
    ws.freeze_panes = "A7"; print_setup(ws, True, None, "6:6"); protect(ws)

    # ---------- Dashboard ----------
    ws = wb.create_sheet("Dashboard", 0)
    sheet_title(ws, "Portfolio Dashboard", "Occupancy, rent collected, expenses, cash flow and alerts - automatic.", ACC, 10)
    widths(ws, {**{L(c): 14 for c in range(1, 11)}})
    ws["A5"] = '=IF(Setup!B7="","",Setup!B7&"  -  "&Setup!B6)'; ws["A5"].font = font(11, True, ACC)
    RR = lambda c: f"'Rent Roll'!${c}${U0}:${c}${U0+NUNIT-1}"
    PS = "'Property Summary'"
    kp = [("Units", f'=COUNTIF({RR("A")},"?*")', "0"), ("Occupied", f'=COUNTIF({RR("J")},"Occupied")+COUNTIF({RR("J")},"Notice given")', "0"),
          ("Occupancy", '=IF(A8=0,"",C8/A8)', PCT), ("Rent roll / month", f"=SUMIFS({RR('G')},{RR('J')},\"<>Vacant\")", MONEY0),
          ("Total income (year)", f"={PS}!L{SUMROW['TI']}", MONEY0),
          ("NOI (year)", f"={PS}!L{SUMROW['NOI']}", MONEY0), ("Cash flow (year)", f"={PS}!L{SUMROW['CF']}", MONEY0),
          ("Leases to renew", f'=COUNTIF({RR("L")},"Renew soon")+COUNTIF({RR("L")},"Lease expired")', "0"),
          ("Vacant units", f'=COUNTIF({RR("L")},"Vacant")', "0"),
          ("Open repairs", f"=COUNTIFS('Maintenance Log'!$A${M0}:$A${M0+NM-1},\"<>\",'Maintenance Log'!$H${M0}:$H${M0+NM-1},\"<>Done\")", "0")]
    for k, (lab, fm, fmt) in enumerate(kp):
        rr = 7 if k < 5 else 10; cc = 1 + (k % 5) * 2
        ws.merge_cells(start_row=rr, start_column=cc, end_row=rr, end_column=cc + 1)
        ws.merge_cells(start_row=rr + 1, start_column=cc, end_row=rr + 1, end_column=cc + 1)
        a = ws.cell(row=rr, column=cc, value=lab); a.font = font(9, True, "FFFFFF"); a.fill = fill(ACC if k % 2 == 0 else INK); a.alignment = Alignment(horizontal="center")
        b = ws.cell(row=rr + 1, column=cc, value=fm); b.font = Font(name=F, size=15, bold=True, color=INK); b.fill = fill(SAND)
        b.alignment = Alignment(horizontal="center", vertical="center"); ws.row_dimensions[rr + 1].height = 30; b.number_format = fmt
    header_row(ws, 13, ["Month", "Income", "Expenses (all)", "Net cash"], INK)
    for m in range(12):
        r = 14 + m
        ws.cell(row=r, column=1, value=MONTHS[m])
        ws.cell(row=r, column=2, value=f'=SUMIF({IR("I")},{m+1},{IR("F")})')
        ws.cell(row=r, column=3, value=f'=SUMIF({ER("H")},{m+1},{ER("F")})-SUMIFS({ER("F")},{ER("H")},{m+1},{ER("C")},"Depreciation (from your accountant)")')
        ws.cell(row=r, column=4, value=f"=B{r}-C{r}")
        for c_ in range(1, 5): style_calc(ws.cell(row=r, column=c_), MONEY0 if c_ > 1 else None)
    ws.cell(row=26, column=1, value="Year")
    for c_ in (2, 3, 4): ws.cell(row=26, column=c_, value=f"=SUM({L(c_)}14:{L(c_)}25)")
    for c_ in range(1, 5): style_calc(ws.cell(row=26, column=c_), MONEY0 if c_ > 1 else None, True, SAND)
    ws.conditional_formatting.add("D14:D26", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    ch = BarChart(); ch.type = "col"; ch.title = "Monthly income vs. expenses"
    ch.add_data(Reference(ws, min_col=2, max_col=3, min_row=13, max_row=25), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=14, max_row=25))
    ch.height = 7.2; ch.width = 15.5; ch.roundedCorners = False; ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.series[0].graphicalProperties.solidFill = SKY; ch.series[1].graphicalProperties.solidFill = TERRA
    ws.add_chart(ch, "F13")
    ws["A28"] = "Expenses include mortgage interest and principal (real cash out), not depreciation."; ws["A28"].font = font(8, False, GREY, True)
    print_setup(ws, True, "A1:J28", fit_height=1); protect(ws)

    guide_sheet(wb, "Landlord Rental Property Tracker", "Up to 10 properties and 50 units. Excel + Google Sheets. Yellow cells = type here.", ACC, [
        ("Quick start", [
            "1. Setup: year, portfolio name, lease-alert days, your properties (purchase price and cash invested are optional - they power the return estimates).",
            "2. Rent Roll: one row per unit with tenant, lease dates, rent, deposit and status. Alerts flag leases ending soon.",
            "3. Income: log each payment (date, property, unit, type, amount). The tenant name fills in automatically.",
            "4. Expenses: log every cost with its property and category. Split mortgage payments into interest and principal (your lender's statement shows both).",
            "5. Rent Tracker, Property Summary and Dashboard are automatic. Maintenance Log keeps repair requests organised."]),
        ("Tips", [
            "Security deposits are not income - keep them in the 'Deposit held' column of the Rent Roll.",
            "Expenses that apply to several properties: split them across properties or pick the main property.",
            "Sheets are protected without a password (Review > Unprotect Sheet to customise). Google Sheets: upload and File > Save as Google Sheets."]),
        ("Important", ["An organisational tool, not tax, legal or investment advice. Category names are common rental-expense lines; confirm with your tax "
                       "professional how to report your rental income and expenses. Return figures are simple estimates."]),
    ])
    wb.active = 0
    return wb


if __name__ == "__main__":
    out = D / "work"
    for ex, fn in [(True, f"{NAME}-EXAMPLE.xlsx"), (False, f"{NAME}.xlsx")]:
        wb = build(ex); p = out / fn; wb.save(p); print(fn, recalc(p))
    ex = out / f"{NAME}-EXAMPLE.xlsx"
    o, _ = sheet_shots(ex, ["Portfolio Dashboard", "Rent Roll", "Rent Tracker", "Property Summary", "Maintenance Log", "Income"], out / "tmp")
    prev = finish_images(D, "Landlord Rental Property Tracker", "Rent roll, rent tracker, income & expenses, NOI, cash flow and repairs for up to 10 properties.",
                         ["Excel", "Google Sheets", "10 properties · 50 units"], ACC,
                         [(o["Portfolio Dashboard"], "Your portfolio at a glance", "Occupancy, rent roll, NOI, cash flow, lease and repair alerts", "laptop"),
                          (o["Rent Tracker"], "Who paid, who didn't", "Green = paid, amber = partial, red = missing - per unit, per month", "laptop"),
                          (o["Property Summary"], "Year-end ready", "Income and expenses by property and category, NOI, cap rate, cash-on-cash", "laptop"),
                          (o["Rent Roll"], "Leases under control", "Automatic alerts when a lease is ending or a unit is vacant", "laptop"),
                          (o["Maintenance Log"], "Repairs, organised", "Priority, vendor, cost, status and days open", "laptop")],
                         [o["Portfolio Dashboard"], o["Rent Tracker"]])
    rd = out / "README.pdf"
    guide_pdf(rd, "Landlord Rental Property Tracker", "Quick-start guide", [
        ("What's in your download", [("table", [["File", "What it is"],
            [f"{NAME}.xlsx", "Your blank tracker (expense categories pre-filled)."],
            [f"{NAME}-EXAMPLE.xlsx", "A full sample year: 3 fictional properties, 7 units, rent, expenses and repairs."],
            ["README.pdf", "This guide."]], [0.45, 0.55])]),
        ("Open it", [("bullets", ["<b>Excel</b> 2010+ / Microsoft 365 (Windows & Mac).",
                                  "<b>Google Sheets</b>: drive.google.com > New > File upload > open > File > Save as Google Sheets.",
                                  "<b>LibreOffice Calc</b>: open directly."])]),
        ("Set up (20 minutes)", [("numbers", [
            "<b>Setup</b>: year, portfolio name, how many days before lease end you want an alert, and your properties. "
            "Purchase price and cash invested are optional - they are only used for the cap rate and cash-on-cash estimates.",
            "<b>Rent Roll</b>: one row per unit - property, unit, tenant, contact, lease start/end, rent, deposit held, due day, status.",
            "<b>Income</b>: log each payment. Pick the property and type the unit exactly as on the Rent Roll - the tenant name appears automatically.",
            "<b>Expenses</b>: log each cost with property and category. Split mortgage payments into interest and principal using your lender's statement.",
            "<b>Maintenance Log</b>: add repair requests and update their status."])]),
        ("What updates by itself", [("bullets", [
            "<b>Rent Tracker</b>: rent received per unit per month; green = paid in full, amber = partial, red = nothing received for a past month.",
            "<b>Property Summary</b>: income by type and expenses by category for each property; operating expenses, NOI, cash flow, net income before tax, cap rate and cash-on-cash (estimates).",
            "<b>Dashboard</b>: units, occupancy, rent roll, income, NOI, cash flow, leases to renew, vacancies, open repairs and a monthly chart."])]),
        ("Good to know", [("bullets", [
            "Security deposits are not income: keep them in the Rent Roll 'Deposit held' column.",
            "NOI excludes mortgage interest, principal and depreciation. Cash flow subtracts interest and principal. Depreciation is only used if you type the figure your accountant gives you.",
            "Yellow = type here. Formula cells are protected without a password (Review > Unprotect Sheet).",
            "New year: save a copy of the blank file, set the year and copy your Rent Roll across."])]),
        ("Important", ["This tracker is an organisational tool. It does not give tax, legal or investment advice and does not promise any return. "
                       "Category names are common rental-expense lines; confirm reporting with your tax professional."]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    names = package(D, SLUG, [out / f"{NAME}.xlsx", ex], rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="Landlord Rental Property Tracker",
        title="Landlord Spreadsheet | Rental Property Tracker, Rent Roll, Rent Tracker, Income & Expense, NOI & Cash Flow | Excel + Google Sheets",
        tagline="Run your rentals like a business: every unit, every rent payment, every expense - and your real cash flow.",
        price="$29 USD", launch="$22 launch week (code LAUNCH25) - suggestion",
        upsell="Pair with the Budget & Debt-Free Planner (#01) for personal finances - 'Landlord + Home Finance' bundle $39.",
        hook="Juggling rent payments in texts, receipts in a shoebox and leases in your inbox? This tracker puts up to 10 properties and 50 units in one file: "
             "rent roll with lease alerts, a colour-coded rent tracker, income and expenses by property, maintenance log and a year-end summary with NOI and cash flow.",
        benefits=["See instantly who paid, who paid partially and who hasn't paid this month.",
                  "Lease-end and vacancy alerts so renewals never sneak up on you.",
                  "Year-end property summary: income and expenses by category, ready to hand to your accountant.",
                  "NOI, cash flow, cap rate and cash-on-cash estimates per property and for the portfolio.",
                  "Maintenance log with priority, vendor, cost and days open.",
                  "One-time purchase. No monthly software fee, no tenant data uploaded anywhere."],
        inside=["Blank tracker (.xlsx) with 20 expense categories (common rental-expense lines)",
                "Example tracker with a full sample year (3 properties, 7 units)",
                "Tabs: Start Here, Dashboard, Setup, Rent Roll, Income, Expenses, Rent Tracker, Property Summary, Maintenance Log",
                "README.pdf quick-start guide"],
        formats=["Excel 2010+ / Microsoft 365 (Windows & Mac)", "Google Sheets", "LibreOffice Calc", "Any currency"],
        notes=["Instant digital download.", "Not tax, legal or investment advice; return figures are estimates."],
        tags=["landlord spreadsheet", "rental property tracker", "rent roll template", "rent tracker", "property management spreadsheet",
              "rental income expense tracker", "landlord bookkeeping", "real estate investor spreadsheet", "cash flow tracker", "noi calculator",
              "airbnb host tracker", "google sheets landlord", "excel rental template", "tenant tracker", "maintenance log"],
        faq=[("How many properties can I track?", "Up to 10 properties and 50 units. Each can have its own income, expenses and summary column."),
             ("Does it do my taxes?", "No. It organises income and expenses by category so your tax professional has everything in one place."),
             ("Can I use it for short-term rentals?", "Yes - use one 'unit' per listing and log each payout as income (type 'Rent' or 'Other income').")],
        pins=["'Landlord rent tracker: see who paid at a glance' - colour-coded Rent Tracker", "'Year-end for landlords in 1 tab' - Property Summary",
              "'Is your rental actually cash-flowing?' - NOI vs cash flow explainer", "'Free your weekends: one spreadsheet for 10 rentals'",
              "'Lease renewal alerts - never miss a date'"],
        hooks=["'My fourplex looked profitable until I split the mortgage into interest and principal.' (show cash flow line)",
               "'Self-managing landlords: this is how I know who paid rent by the 5th.' (Rent Tracker colours)",
               "'Your accountant will love you: year-end rental summary in one tab.'",
               "'Cap rate vs cash-on-cash in 20 seconds - with my own spreadsheet.'"],
        communities=["Reddit r/Landlord and r/realestateinvesting (value posts; links only where self-promo is allowed)", "BiggerPockets forums (follow the self-promotion rules; share the method)",
                     "Facebook groups for small landlords / self-managing landlords (promo days)", "Pinterest boards: real estate investing, landlord tips",
                     "LinkedIn posts for real estate investors"],
        leadmagnet="Free 'Rent Roll + Lease Alert' single-tab sheet on Payhip (email capture); follow-up with the full tracker and a launch code.",
        estimate="Landlord spreadsheets sell from about $4 to $40 on Etsy, with bundles higher. Landlords are a high-value audience. **Estimate**: 5-20 sales/month "
                 "after 2-3 months of steady Pinterest + Reddit value posts (~$145-$580/month at $29). Not guaranteed.",
        files=[f"upload/{SLUG}.zip (blank + example .xlsx + README.pdf)", "upload/README.pdf"], previews=prev))
