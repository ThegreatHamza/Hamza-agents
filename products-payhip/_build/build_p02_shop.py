"""P02 - Small Shop Profit & Bookkeeping Tracker (Etsy / Shopify / markets) XLSX"""
import random, datetime as dt
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from common import *

SLUG = "02-shop-profit-tracker"
NAME = "Shop-Profit-and-Bookkeeping-Tracker"
ACC = TERRA
D = pdir(SLUG)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NCH, CH0 = 8, 12
NEC, EC0 = 20, 23
NP, PR0 = 100, 8
NO, OR0 = 1500, 7
NE, ER0 = 1000, 7
CHANNELS = [("Etsy", 0.095, 0.25, 0.20, "Example: 6.5% transaction + ~3% payment processing + listing renewal. CHECK current fees."),
            ("Shopify", 0.029, 0.30, 0, "Example card rate - depends on your plan and country."),
            ("Craft market / in person", 0.026, 0.15, 0, "Example card-reader rate. Cash = 0."),
            ("Wholesale", 0, 0, 0, "Invoice directly - no platform fee."),
            ("Instagram / DM", 0.029, 0.30, 0, "Payment link fees (example).")]
EXPCATS = ["Supplies & materials (not per-item)", "Packaging supplies", "Shipping supplies", "Equipment & tools", "Software & subscriptions",
           "Advertising & marketing", "Photography", "Market / booth fees", "Website & domain", "Education & courses",
           "Office supplies", "Bank & payment fees", "Professional services", "Travel & mileage", "Other"]
PRODUCTS = [("CND-01", "Lavender soy candle 8oz", 3.10, 0.85, 12, 24), ("CND-02", "Cedar & smoke candle 8oz", 3.25, 0.85, 12, 24),
            ("CND-03", "Citrus grove candle 12oz", 4.40, 1.05, 15, 32), ("CND-04", "Travel tin trio", 3.60, 0.90, 14, 22),
            ("MLT-01", "Wax melts 6-pack", 1.40, 0.55, 8, 9.5), ("MLT-02", "Seasonal wax melts", 1.55, 0.55, 8, 11),
            ("GFT-01", "Gift box (2 candles + matches)", 7.80, 2.60, 20, 54), ("ACC-01", "Wick trimmer", 3.20, 0.40, 2, 14),
            ("ACC-02", "Matchbox - illustrated", 0.90, 0.20, 2, 6), ("CND-05", "Custom label candle", 3.40, 0.95, 18, 34)]


def build(example):
    wb = Workbook(); wb.remove(wb.active)
    # ---------- Setup ----------
    ws = wb.create_sheet("Setup")
    sheet_title(ws, "Setup", "Your shop details, sales channels and fees. Fill once - every sheet uses these numbers.", ACC, 6)
    widths(ws, {"A": 30, "B": 16, "C": 14, "D": 16, "E": 62, "F": 4})
    rows = [("Shop name", "Juniper & Wick Candle Co." if example else None, None), ("Year", 2027, "0"),
            ("Your hourly rate (labor)", 18 if example else 0, MONEY), ("Target profit margin for pricing", 0.35, PCT),
            ("Tax set-aside % (your choice)", 0.25 if example else 0, PCT)]
    for i, (lab, v, fmt) in enumerate(rows):
        r = 5 + i
        ws.cell(row=r, column=1, value=lab).font = font(10, True)
        c = ws.cell(row=r, column=2, value=v); style_input(c, fmt, "right" if fmt else "left")
    ws.cell(row=9, column=3, value="Not tax advice - ask a tax professional what % to keep aside.").font = font(8, False, GREY, True)
    header_row(ws, 11, ["Sales channel", "% fee per order", "Fixed fee per order", "Fee per item sold", "Notes (fees change - check your platform)"], ACC)
    for i in range(NCH):
        r = CH0 + i
        vals = CHANNELS[i] if i < len(CHANNELS) else (None, None, None, None, None)
        for j, v in enumerate(vals):
            c = ws.cell(row=r, column=1 + j, value=v)
            style_input(c, [None, PCT, MONEY, MONEY, None][j], ["left", "right", "right", "right", "left"][j])
    dv_decimal(ws, f"B{CH0}:B{CH0+NCH-1}", 0, 1)
    header_row(ws, EC0 - 1, ["Expense categories"], ACC)
    for i in range(NEC):
        style_input(ws.cell(row=EC0 + i, column=1, value=EXPCATS[i] if i < len(EXPCATS) else None))
    print_setup(ws, False, f"A1:E{EC0+NEC-1}"); protect(ws)
    CHR = f"Setup!$A${CH0}:$A${CH0+NCH-1}"

    # ---------- Products ----------
    ws = wb.create_sheet("Products & Pricing")
    sheet_title(ws, "Products & Pricing", "Know your true cost and profit per item - and the price you need for your target margin.", ACC, 15)
    heads = ["SKU", "Product", "Materials per item", "Packaging per item", "Other cost per item", "Labor minutes",
             "Cost of goods (auto)", "Labor cost (auto)", "Main channel", "Your price", "Fees per item (auto)",
             "Profit per item (auto)", "Margin (auto)", "Profit after paying yourself", "Price for target margin"]
    header_row(ws, 7, heads, ACC, height=42)
    widths(ws, {"A": 10, "B": 30, **{L(c): 12 for c in range(3, 16)}, "I": 18})
    for i in range(NP):
        r = PR0 + i
        for c_ in (1, 2, 3, 4, 5, 6, 9, 10):
            style_input(ws.cell(row=r, column=c_), MONEY if c_ in (3, 4, 5, 10) else ("0" if c_ == 6 else None),
                        "right" if c_ in (3, 4, 5, 6, 10) else "left")
        idx = f"MATCH(I{r},{CHR},0)"
        pct = f"IFERROR(INDEX(Setup!$B${CH0}:$B${CH0+NCH-1},{idx}),0)"
        fx = f"IFERROR(INDEX(Setup!$C${CH0}:$C${CH0+NCH-1},{idx}),0)"
        it = f"IFERROR(INDEX(Setup!$D${CH0}:$D${CH0+NCH-1},{idx}),0)"
        f_ = {7: f'=IF(A{r}="","",N(C{r})+N(D{r})+N(E{r}))',
              8: f'=IF(A{r}="","",N(F{r})/60*Setup!$B$7)',
              11: f'=IF(OR(A{r}="",N(J{r})=0),"",J{r}*{pct}+{fx}+{it})',
              12: f'=IF(K{r}="","",J{r}-G{r}-K{r})',
              13: f'=IF(L{r}="","",L{r}/J{r})',
              14: f'=IF(L{r}="","",L{r}-H{r})',
              15: f'=IF(A{r}="","",IFERROR((G{r}+H{r}+{fx}+{it})/(1-{pct}-Setup!$B$8),""))'}
        for c_, fm in f_.items():
            ws.cell(row=r, column=c_, value=fm); style_calc(ws.cell(row=r, column=c_), PCT if c_ == 13 else MONEY)
        if example and i < len(PRODUCTS):
            sku, nm, mat, pk, mins, price = PRODUCTS[i]
            for c_, v in zip((1, 2, 3, 4, 6, 9, 10), (sku, nm, mat, pk, mins, "Etsy", price)): ws.cell(row=r, column=c_, value=v)
    dv_list(ws, f"={CHR}", f"I{PR0}:I{PR0+NP-1}")
    ws.conditional_formatting.add(f"M{PR0}:M{PR0+NP-1}", CellIsRule(operator="lessThan", formula=["0.2"], fill=fill("FBE3E1"), font=Font(color="C0392B")))
    ws.conditional_formatting.add(f"N{PR0}:N{PR0+NP-1}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    ws.freeze_panes = "C8"; print_setup(ws, True, f"A1:O{PR0+NP-1}", "7:7"); protect(ws)
    SKR = f"'Products & Pricing'!$A${PR0}:$A${PR0+NP-1}"

    # ---------- Orders ----------
    ws = wb.create_sheet("Orders")
    sheet_title(ws, "Orders", "One row per product line. Fees, cost of goods and profit are calculated for you.", ACC, 16)
    heads = ["Date", "Order #", "Channel", "SKU", "Product (auto)", "Qty", "Price each", "Shipping charged", "Discount",
             "Item revenue (auto)", "Shipping label cost", "Platform fees (auto)", "Ads / other fees", "Cost of goods (auto)", "Net profit (auto)", "Month"]
    header_row(ws, 6, heads, ACC, height=42)
    widths(ws, {"A": 12, "B": 11, "C": 16, "D": 10, "E": 28, "F": 6, **{L(c): 11.5 for c in range(7, 16)}, "P": 7})
    for i in range(NO):
        r = OR0 + i
        for c_ in (1, 2, 3, 4, 6, 7, 8, 9, 11, 13):
            style_input(ws.cell(row=r, column=c_), DATE if c_ == 1 else (MONEY if c_ in (7, 8, 9, 11, 13) else ("0" if c_ == 6 else None)),
                        "center" if c_ in (1, 6) else ("right" if c_ > 6 else "left"))
        idx = f"MATCH(C{r},{CHR},0)"
        pidx = f"MATCH(D{r},{SKR},0)"
        f_ = {5: f'=IF(D{r}="","",IFERROR(INDEX(\'Products & Pricing\'!$B${PR0}:$B${PR0+NP-1},{pidx}),"Unknown SKU"))',
              10: f'=IF(A{r}="","",N(F{r})*N(G{r})-N(I{r}))',
              12: f'=IF(A{r}="","",(J{r}+N(H{r}))*IFERROR(INDEX(Setup!$B${CH0}:$B${CH0+NCH-1},{idx}),0)+IFERROR(INDEX(Setup!$C${CH0}:$C${CH0+NCH-1},{idx}),0)+N(F{r})*IFERROR(INDEX(Setup!$D${CH0}:$D${CH0+NCH-1},{idx}),0))',
              14: f'=IF(A{r}="","",N(F{r})*IFERROR(INDEX(\'Products & Pricing\'!$G${PR0}:$G${PR0+NP-1},{pidx}),0))',
              15: f'=IF(A{r}="","",J{r}+N(H{r})-N(K{r})-L{r}-N(M{r})-N{r})',
              16: f'=IF(A{r}="","",IF(YEAR(A{r})=Setup!$B$6,MONTH(A{r}),0))'}
        for c_, fm in f_.items():
            ws.cell(row=r, column=c_, value=fm); style_calc(ws.cell(row=r, column=c_), None if c_ in (5, 16) else MONEY)
    dv_list(ws, f"={CHR}", f"C{OR0}:C{OR0+NO-1}"); dv_list(ws, f"={SKR}", f"D{OR0}:D{OR0+NO-1}", "Pick a SKU from Products & Pricing")
    dv_date(ws, f"A{OR0}:A{OR0+NO-1}"); dv_decimal(ws, f"F{OR0}:F{OR0+NO-1}", 0, 100000)
    ws.conditional_formatting.add(f"O{OR0}:O{OR0+NO-1}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    ws.conditional_formatting.add(f"E{OR0}:E{OR0+NO-1}", CellIsRule(operator="equal", formula=['"Unknown SKU"'], fill=fill("F8D7DA")))
    ws.freeze_panes = "A7"; ws.auto_filter.ref = f"A6:P{OR0+NO-1}"; print_setup(ws, True, None, "6:6"); protect(ws)
    if example:
        rnd = random.Random(11); r = OR0; on = 1001
        weights = [14, 12, 10, 6, 10, 5, 7, 3, 4, 5]
        season = [0.6, 0.8, 0.7, 0.7, 0.9, 0.8, 0.7, 0.8, 1.0, 1.3, 1.9, 2.2]
        for m in range(12):
            for _ in range(int(26 * season[m])):
                day = dt.date(2027, m + 1, rnd.randint(1, 28))
                ch = rnd.choices(["Etsy", "Shopify", "Craft market / in person", "Wholesale"], [62, 20, 14, 4])[0]
                k = rnd.choices(range(len(PRODUCTS)), weights)[0]
                qty = rnd.choice([1, 1, 1, 2, 2, 3]) if ch != "Wholesale" else rnd.choice([12, 24])
                price = PRODUCTS[k][5] if ch != "Wholesale" else round(PRODUCTS[k][5] * 0.5, 2)
                vals = {1: day, 2: f"#{on}", 3: ch, 4: PRODUCTS[k][0], 6: qty, 7: price,
                        8: (4.95 if ch in ("Etsy", "Shopify") and rnd.random() < 0.6 else 0),
                        9: (round(price * qty * 0.1, 2) if rnd.random() < 0.15 else 0),
                        11: (round(rnd.uniform(4.2, 7.9), 2) if ch in ("Etsy", "Shopify") else 0),
                        13: (round(price * qty * 0.15, 2) if ch == "Etsy" and rnd.random() < 0.1 else 0)}
                for c_, v in vals.items(): ws.cell(row=r, column=c_, value=v)
                r += 1; on += 1
        # sort rows by date not required

    # ---------- Expenses ----------
    ws = wb.create_sheet("Expenses")
    sheet_title(ws, "Expenses", "Business costs that are not per-item: supplies in bulk, software, ads, booth fees...", ACC, 8)
    header_row(ws, 6, ["Date", "Category", "Vendor", "Description", "Amount", "Paid with", "Receipt saved?", "Month"], ACC)
    widths(ws, {"A": 12, "B": 30, "C": 18, "D": 32, "E": 12, "F": 14, "G": 10, "H": 7})
    ECR = f"Setup!$A${EC0}:$A${EC0+NEC-1}"
    for i in range(NE):
        r = ER0 + i
        for c_ in range(1, 8):
            style_input(ws.cell(row=r, column=c_), DATE if c_ == 1 else (MONEY if c_ == 5 else None), "center" if c_ in (1, 7) else ("right" if c_ == 5 else "left"))
        ws.cell(row=r, column=8, value=f'=IF(A{r}="","",IF(YEAR(A{r})=Setup!$B$6,MONTH(A{r}),0))'); style_calc(ws.cell(row=r, column=8))
    dv_list(ws, f"={ECR}", f"B{ER0}:B{ER0+NE-1}"); dv_list(ws, '"Yes,No"', f"G{ER0}:G{ER0+NE-1}")
    dv_date(ws, f"A{ER0}:A{ER0+NE-1}"); dv_decimal(ws, f"E{ER0}:E{ER0+NE-1}", 0, 1e9)
    ws.freeze_panes = "A7"; ws.auto_filter.ref = f"A6:H{ER0+NE-1}"; print_setup(ws, True, None, "6:6"); protect(ws)
    if example:
        rnd = random.Random(5); r = ER0
        for m in range(12):
            items = [("Software & subscriptions", "Etsy Plus / website", 10), ("Software & subscriptions", "Design app", 12.99),
                     ("Supplies & materials (not per-item)", "Wax supplier - bulk", round(rnd.uniform(40, 120), 2)),
                     ("Shipping supplies", "Boxes + tape", round(rnd.uniform(20, 55), 2))]
            if m in (3, 5, 8, 10, 11): items.append(("Market / booth fees", "Weekend craft fair", 65))
            if m in (9, 10, 11): items.append(("Advertising & marketing", "Holiday promo ads", round(rnd.uniform(40, 90), 2)))
            if m == 1: items.append(("Equipment & tools", "Pouring pitcher + thermometer", 58.4))
            if m == 4: items.append(("Photography", "Lightbox + props", 46))
            for cat, desc, amt in items:
                for c_, v in {1: dt.date(2027, m + 1, rnd.randint(1, 28)), 2: cat, 3: desc.split(" ")[0], 4: desc, 5: amt, 6: "Business card", 7: "Yes"}.items():
                    ws.cell(row=r, column=c_, value=v)
                r += 1

    # ---------- Monthly P&L ----------
    ws = wb.create_sheet("Profit & Loss")
    sheet_title(ws, "Profit & Loss", "Automatic monthly and yearly profit statement.", ACC, 14)
    widths(ws, {"A": 36, **{L(c): 11 for c in range(2, 14)}, "N": 13})
    header_row(ws, 6, ["Line"] + MONTHS + ["Year"], ACC)
    O = lambda col: f"Orders!${col}${OR0}:${col}${OR0+NO-1}"
    lines = [("Orders (lines)", lambda m: f'=COUNTIF({O("P")},{m})', "0"),
             ("Items sold", lambda m: f'=SUMIF({O("P")},{m},{O("F")})', "0"),
             ("Product revenue", lambda m: f'=SUMIF({O("P")},{m},{O("J")})', MONEY),
             ("Shipping charged to customers", lambda m: f'=SUMIF({O("P")},{m},{O("H")})', MONEY),
             ("GROSS REVENUE", lambda m, c=None: None, MONEY),
             ("Platform fees", lambda m: f'=SUMIF({O("P")},{m},{O("L")})', MONEY),
             ("Ads / other order fees", lambda m: f'=SUMIF({O("P")},{m},{O("M")})', MONEY),
             ("Shipping labels", lambda m: f'=SUMIF({O("P")},{m},{O("K")})', MONEY),
             ("Cost of goods", lambda m: f'=SUMIF({O("P")},{m},{O("N")})', MONEY),
             ("GROSS PROFIT", None, MONEY)]
    r = 7
    for lab, fn, fmt in lines:
        ws.cell(row=r, column=1, value=lab)
        for m in range(12):
            col = L(2 + m)
            if lab == "GROSS REVENUE": fm = f"={col}9+{col}10"
            elif lab == "GROSS PROFIT": fm = f"={col}11-SUM({col}12:{col}15)"
            else: fm = fn(m + 1)
            ws.cell(row=r, column=2 + m, value=fm)
        ws.cell(row=r, column=14, value=f"=SUM(B{r}:M{r})")
        bold = lab.isupper()
        for c_ in range(1, 15): style_calc(ws.cell(row=r, column=c_), fmt if c_ > 1 else None, bold, SAND if bold else None)
        r += 1
    ws.cell(row=r, column=1, value="Operating expenses").font = font(10, True, ACC); r += 1
    e0 = r
    for i in range(NEC):
        ws.cell(row=r, column=1, value=f'=IF(Setup!A{EC0+i}="","",Setup!A{EC0+i})')
        for m in range(12):
            ws.cell(row=r, column=2 + m, value=f'=IF($A{r}="","",SUMIFS(Expenses!$E${ER0}:$E${ER0+NE-1},Expenses!$B${ER0}:$B${ER0+NE-1},$A{r},Expenses!$H${ER0}:$H${ER0+NE-1},{m+1}))')
        ws.cell(row=r, column=14, value=f'=IF($A{r}="","",SUM(B{r}:M{r}))')
        for c_ in range(1, 15): style_calc(ws.cell(row=r, column=c_), MONEY if c_ > 1 else None)
        r += 1
    e1 = r - 1
    tot = [("TOTAL EXPENSES", lambda c: f"=SUM({c}{e0}:{c}{e1})", MONEY), ("NET PROFIT", lambda c: f"={c}16-{c}{e1+1}", MONEY),
           ("Net margin", lambda c: f'=IF({c}11=0,"",{c}{e1+2}/{c}11)', PCT),
           ("Tax set-aside (your % on Setup)", lambda c: f"=MAX(0,{c}{e1+2})*Setup!$B$9", MONEY)]
    for lab, fn, fmt in tot:
        ws.cell(row=r, column=1, value=lab)
        for c_ in range(2, 15): ws.cell(row=r, column=c_, value=fn(L(c_)))
        for c_ in range(1, 15): style_calc(ws.cell(row=r, column=c_), fmt if c_ > 1 else None, True, SAND if lab.isupper() else None)
        r += 1
    NETROW = e1 + 2
    ws.conditional_formatting.add(f"B{NETROW}:N{NETROW}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    ws.freeze_panes = "B7"; print_setup(ws, True, f"A1:N{r}", fit_height=1); protect(ws)

    # ---------- Product performance ----------
    ws = wb.create_sheet("Best Sellers")
    sheet_title(ws, "Best Sellers", "Which products bring in the money - and which ones just keep you busy.", ACC, 7)
    header_row(ws, 6, ["SKU", "Product", "Units sold", "Revenue", "Net profit", "Profit per unit", "Profit rank"], ACC)
    widths(ws, {"A": 10, "B": 32, "C": 11, "D": 13, "E": 13, "F": 13, "G": 11})
    for i in range(NP):
        r = 7 + i; pr = PR0 + i
        ws.cell(row=r, column=1, value=f"=IF('Products & Pricing'!A{pr}=\"\",\"\",'Products & Pricing'!A{pr})")
        ws.cell(row=r, column=2, value=f"=IF(A{r}=\"\",\"\",'Products & Pricing'!B{pr})")
        ws.cell(row=r, column=3, value=f'=IF(A{r}="","",SUMIFS({O("F")},{O("D")},A{r},{O("P")},">0"))')
        ws.cell(row=r, column=4, value=f'=IF(A{r}="","",SUMIFS({O("J")},{O("D")},A{r},{O("P")},">0"))')
        ws.cell(row=r, column=5, value=f'=IF(A{r}="","",SUMIFS({O("O")},{O("D")},A{r},{O("P")},">0"))')
        ws.cell(row=r, column=6, value=f'=IF(OR(A{r}="",N(C{r})=0),"",E{r}/C{r})')
        ws.cell(row=r, column=7, value=f'=IF(OR(A{r}="",N(C{r})=0),"",COUNTIF($E$7:$E${6+NP},">"&E{r})+1)')
        for c_ in range(1, 8): style_calc(ws.cell(row=r, column=c_), [None, None, "0", MONEY, MONEY, MONEY, "0"][c_ - 1], c_ == 7, align="center" if c_ in (3, 7) else None)
    ws.conditional_formatting.add(f"E7:E{6+NP}", DataBarRule(start_type="min", end_type="max", color="C8693F"))
    ws.conditional_formatting.add(f"G7:G{6+NP}", CellIsRule(operator="between", formula=["1", "3"], fill=fill("FCEBD9")))
    print_setup(ws, False, f"A1:G{6+NP}", "6:6"); protect(ws)

    # ---------- Dashboard ----------
    ws = wb.create_sheet("Dashboard", 0)
    sheet_title(ws, "Shop Dashboard", "Your shop's year at a glance - updates as you log orders and expenses.", ACC, 10)
    widths(ws, {"A": 16, **{L(c): 14 for c in range(2, 11)}})
    ws["A5"] = '=IF(Setup!B5="","",Setup!B5&"  -  "&Setup!B6)'; ws["A5"].font = font(11, True, ACC)
    PL = "'Profit & Loss'"
    kp = [("Gross revenue", f"={PL}!N11", MONEY0), ("Net profit", f"={PL}!N{NETROW}", MONEY0), ("Net margin", f"={PL}!N{NETROW+1}", PCT),
          ("Order lines", f"=COUNTIFS({O('P')},\">0\",{O('B')},\"<>\")", "0"), ("Items sold", f"={PL}!N8", "0"),
          ("Avg revenue / item", f'=IF(N(I8)=0,"",A8/I8)', MONEY),
          ("Best month", f'=IF(MAX({PL}!B{NETROW}:M{NETROW})<=0,"-",INDEX({{"Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"}},MATCH(MAX({PL}!B{NETROW}:M{NETROW}),{PL}!B{NETROW}:M{NETROW},0)))', None),
          ("Top product (profit)", f"=IFERROR(INDEX('Best Sellers'!B7:B{6+NP},MATCH(1,'Best Sellers'!G7:G{6+NP},0)),\"-\")", None),
          ("Tax set-aside", f"={PL}!N{NETROW+2}", MONEY0)]
    for k, (lab, fm, fmt) in enumerate(kp):
        col = 2 + (k % 5) * 2 - 1 if False else None
    # 2 rows of KPI tiles
    for k, (lab, fm, fmt) in enumerate(kp):
        rr = 7 if k < 5 else 10; cc = 2 + (k if k < 5 else k - 5) * 2 - 1
        cc = 1 + (k if k < 5 else k - 5) * 2
        ws.merge_cells(start_row=rr, start_column=cc, end_row=rr, end_column=cc + 1)
        ws.merge_cells(start_row=rr + 1, start_column=cc, end_row=rr + 1, end_column=cc + 1)
        a = ws.cell(row=rr, column=cc, value=lab); a.font = font(9, True, "FFFFFF"); a.fill = fill(ACC if k % 2 == 0 else INK)
        a.alignment = Alignment(horizontal="center")
        b = ws.cell(row=rr + 1, column=cc, value=fm); b.font = Font(name=F, size=15, bold=True, color=INK); b.fill = fill(SAND)
        b.alignment = Alignment(horizontal="center", vertical="center"); ws.row_dimensions[rr + 1].height = 30
        if fmt: b.number_format = fmt
        if lab.startswith("Top product"):
            b.font = Font(name=F, size=10, bold=True, color=INK); b.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    # helper table for charts
    header_row(ws, 13, ["Month", "Revenue", "Net profit"], INK)
    for m in range(12):
        r = 14 + m
        ws.cell(row=r, column=1, value=MONTHS[m])
        ws.cell(row=r, column=2, value=f"={PL}!{L(2+m)}11"); ws.cell(row=r, column=3, value=f"={PL}!{L(2+m)}{NETROW}")
        for c_ in (1, 2, 3): style_calc(ws.cell(row=r, column=c_), MONEY0 if c_ > 1 else None)
    header_row(ws, 28, ["Channel", "Revenue"], INK, 1)
    for i in range(NCH):
        r = 29 + i
        ws.cell(row=r, column=1, value=f'=IF(Setup!A{CH0+i}="","",Setup!A{CH0+i})')
        ws.cell(row=r, column=2, value=f'=IF(A{r}="","",SUMIFS({O("J")},{O("C")},A{r},{O("P")},">0")+SUMIFS({O("H")},{O("C")},A{r},{O("P")},">0"))')
        style_calc(ws.cell(row=r, column=1)); style_calc(ws.cell(row=r, column=2), MONEY0)
    ch = BarChart(); ch.type = "col"; ch.title = "Revenue and net profit by month"
    ch.add_data(Reference(ws, min_col=2, max_col=3, min_row=13, max_row=25), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=14, max_row=25))
    ch.height = 7; ch.width = 15; ch.roundedCorners = False; ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.series[0].graphicalProperties.solidFill = TERRA; ch.series[1].graphicalProperties.solidFill = INK
    ws.add_chart(ch, "E13")
    cb = BarChart(); cb.type = "bar"; cb.title = "Revenue by channel"
    cb.add_data(Reference(ws, min_col=2, min_row=28, max_row=28 + len(CHANNELS)), titles_from_data=True)
    cb.set_categories(Reference(ws, min_col=1, min_row=29, max_row=28 + len(CHANNELS)))
    cb.height = 6; cb.width = 15; cb.roundedCorners = False; cb.legend = None; cb.title.overlay = False
    cb.x_axis.delete = False; cb.y_axis.delete = False; cb.series[0].graphicalProperties.solidFill = SAGE
    ws.add_chart(cb, "E28")
    ws["A38"] = "Tip: add more channels on the Setup sheet; the chart shows the first 5."; ws["A38"].font = font(8, False, GREY, True)
    print_setup(ws, True, "A1:J43", fit_height=1); protect(ws)

    guide_sheet(wb, "Shop Profit & Bookkeeping Tracker", "For Etsy, Shopify, markets and handmade or digital shops. Yellow cells = type here.", ACC, [
        ("Quick start", [
            "1. Setup: shop name, year, your hourly rate, target margin and your sales channels with their fees (example fees are included - check your platform's current fees).",
            "2. Products & Pricing: one row per product with its material, packaging and other costs and your price. You instantly see fees, profit, margin and the price you'd need for your target margin.",
            "3. Orders: log each sale (one row per product line). Fees, cost of goods and net profit calculate automatically.",
            "4. Expenses: log business costs that are not per item (software, booth fees, bulk supplies, ads).",
            "5. Profit & Loss and Dashboard update themselves. Best Sellers ranks your products by profit."]),
        ("Tips", [
            "Fees: '% fee per order' applies to item revenue + shipping charged. Add a 'Fee per item' for listing/renewal fees.",
            "Digital products: leave material costs at 0 and shipping blank.",
            "Monthly routine (15 min): export your orders from your platform, paste/type them in Orders, add expenses, check the dashboard.",
            "Sheets are protected without a password. Excel: Review > Unprotect Sheet. Google Sheets: File > Save as Google Sheets."]),
        ("Important", ["Organisational tool only - not tax or accounting advice. Fee examples change; use your platform's current fees. "
                       "The tax set-aside is a simple % you choose, not a tax calculation."]),
    ])
    wb.active = 0
    return wb, NETROW


if __name__ == "__main__":
    out = D / "work"
    for ex, fn in [(True, f"{NAME}-EXAMPLE.xlsx"), (False, f"{NAME}.xlsx")]:
        wb, NETROW = build(ex); p = out / fn; wb.save(p); print(fn, recalc(p))
    ex = out / f"{NAME}-EXAMPLE.xlsx"
    o, _ = sheet_shots(ex, ["Shop Dashboard", "Products & Pricing", "Profit & Loss", "Orders", "Best Sellers"], out / "tmp")
    prev = finish_images(D, "Shop Profit & Bookkeeping Tracker", "Know your real profit on every order - fees, shipping, materials and expenses done for you.",
                         ["Excel", "Google Sheets", "Etsy · Shopify · Markets"], ACC,
                         [(o["Shop Dashboard"], "Your shop at a glance", "Revenue, net profit, margin, best month, top product", "laptop"),
                          (o["Products & Pricing"], "Price with confidence", "True cost, fees, profit per item and the price for your target margin", "laptop"),
                          (o["Orders"], "Fees calculated for you", "Log an order - platform fees, cost of goods and profit appear instantly", "laptop"),
                          (o["Profit & Loss"], "Monthly profit & loss", "A clean P&L for every month and the year - plus a tax set-aside", "laptop"),
                          (o["Best Sellers"], "Find your winners", "Rank products by real profit, not just sales", "laptop")],
                         [o["Shop Dashboard"], o["Products & Pricing"]])
    rd = out / "README.pdf"
    guide_pdf(rd, "Shop Profit & Bookkeeping Tracker", "Quick-start guide", [
        ("What's in your download", [("table", [["File", "What it is"],
            [f"{NAME}.xlsx", "Your blank tracker (example sales channels and expense categories pre-filled)."],
            [f"{NAME}-EXAMPLE.xlsx", "A full sample year for a fictional candle shop - see how every tab works."],
            ["README.pdf", "This guide."]], [0.45, 0.55])]),
        ("Open it", [("bullets", ["<b>Excel</b> 2010+ / Microsoft 365: double-click the file and click 'Enable Editing'.",
                                  "<b>Google Sheets</b>: drive.google.com > New > File upload > open the file > File > Save as Google Sheets.",
                                  "<b>LibreOffice Calc</b>: open the .xlsx directly."])]),
        ("Set up in 15 minutes", [("numbers", [
            "<b>Setup</b>: shop name, year, your hourly rate (optional), target margin, tax set-aside % and your sales channels. "
            "Each channel has a % fee per order, a fixed fee per order and a fee per item. Example values are filled in - <b>check your platform's current fees</b> and update them.",
            "<b>Products & Pricing</b>: add each product with a SKU, its material, packaging and other costs per item, labor minutes and your price. "
            "You see fees per item, profit, margin, profit after paying yourself and the price you would need for your target margin.",
            "<b>Orders</b>: one row per product line (date, order #, channel, SKU, qty, price, shipping charged, discount, label cost, ads/other fees).",
            "<b>Expenses</b>: costs that are not per item - software, booth fees, bulk supplies, ads, equipment.",
            "<b>Dashboard, Profit & Loss, Best Sellers</b>: automatic."])]),
        ("Monthly 15-minute routine", [("bullets", [
            "Export your orders from your platform as CSV and copy the columns you need into Orders (or type them).",
            "Add the month's expenses and save receipts (tick 'Receipt saved?').",
            "Check the Dashboard: margin, best month and which products really make money.",
            "Move the 'Tax set-aside' amount into a separate savings account if that is your habit."])]),
        ("Good to know", [("bullets", [
            "Yellow cells = type here. Formula cells are protected without a password (Review > Unprotect Sheet to customise).",
            "Cost of goods uses materials + packaging + other cost per item. Your labor is shown separately so you can see profit before and after paying yourself.",
            "Orders dated outside the year on Setup are ignored in the totals - start a fresh copy each year."])]),
        ("Important", ["This tracker is an organisational tool, not tax or accounting advice. Platform fees change often - always use your platform's current fee pages. "
                       "The tax set-aside is a simple percentage you choose, not a tax calculation."]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    names = package(D, SLUG, [out / f"{NAME}.xlsx", ex], rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="Shop Profit & Bookkeeping Tracker",
        title="Etsy Seller Spreadsheet | Shop Profit Tracker, Fee Calculator, Pricing Calculator & Bookkeeping | Excel + Google Sheets (Etsy, Shopify, Markets)",
        tagline="Stop guessing. See the real profit on every order and every product - fees, shipping and materials included.",
        price="$24 USD", launch="$17 for launch week (code LAUNCH30) - suggestion",
        upsell="Upsell: AI Prompt Vault for Small Business (#06) - bundle both for $35; included in the Mega Bundle.",
        hook="Selling on Etsy, Shopify or at markets but not sure what you actually keep? This tracker calculates platform fees, cost of goods and net profit "
             "for every order, builds your monthly profit & loss automatically and shows which products are worth your time.",
        benefits=["Pricing calculator: true cost per item, fees, profit, margin and the price you need for your target margin.",
                  "Order log with automatic platform fees (works with any platform - you set the fee rules).",
                  "Monthly and yearly profit & loss statement, ready for your accountant.",
                  "Best Sellers ranking by real profit, not just number of sales.",
                  "Dashboard with revenue, net profit, margin, best month, top product and revenue by channel.",
                  "Tax set-aside line so tax season is not a surprise (you choose the %)."],
        inside=["Blank tracker (.xlsx) with example channels and 15 expense categories",
                "Example tracker filled with a full sample year (fictional candle shop)",
                "Tabs: Start Here, Dashboard, Setup, Products & Pricing (100 products), Orders (1,500 rows), Expenses (1,000 rows), Profit & Loss, Best Sellers",
                "README.pdf quick-start guide with a monthly routine"],
        formats=["Excel 2010+ / Microsoft 365 (Windows & Mac)", "Google Sheets (upload, then Save as Google Sheets)", "LibreOffice Calc", "Any currency"],
        notes=["Instant digital download.", "Not tax or accounting advice. Example fee values must be checked against your platform's current fees."],
        tags=["etsy seller spreadsheet", "etsy profit tracker", "small business bookkeeping", "etsy fee calculator", "pricing calculator",
              "handmade business planner", "shopify profit tracker", "sales tracker spreadsheet", "inventory pricing", "small business spreadsheet",
              "profit and loss template", "craft business tracker", "google sheets business", "etsy shop planner", "expense tracker"],
        faq=[("Does it connect to Etsy automatically?", "No - it is a private spreadsheet. You paste or type orders (exporting a CSV from your platform makes it quick)."),
             ("I sell digital products. Does it work?", "Yes. Set material costs to 0 and leave shipping blank; fees and profit still calculate."),
             ("Can I change the fee rates?", "Yes. Every channel's % fee, fixed fee and per-item fee is editable on the Setup tab.")],
        pins=["'How much does Etsy really take? (fee calculator inside)'", "'Price your handmade products the right way' - Products & Pricing screenshot",
              "'My candle shop's real profit in 2027' - dashboard mockup (clearly marked example)", "'Monthly P&L for small shops in 15 minutes'",
              "'Which product actually makes you money?' - Best Sellers ranking"],
        hooks=["'I sold 300 orders and thought I was doing great... then I added the fees.' (show net profit column)",
               "'Price your product in 10 seconds: type your costs, get the price for a 35% margin.'",
               "'Etsy sellers: this is the only spreadsheet you need for tax season.' (P&L scroll)",
               "'Stop working for $3 an hour - check profit after paying yourself.'"],
        communities=["Reddit r/EtsySellers and r/Etsy (self-promo only in allowed threads; share pricing tips first)", "Reddit r/smallbusiness (weekly promo thread)",
                     "Facebook groups for handmade sellers / craft fair vendors (promo days)", "Pinterest boards: Etsy seller tips, small business tips",
                     "TikTok #etsyseller #smallbusinesstips"],
        leadmagnet="Free 'Etsy Fee & Price Calculator' (single-tab Google Sheet) on Payhip with email capture; email 1 delivers it, email 2 shows the full tracker with a 30% code.",
        estimate="Similar trackers sell from $3 to $40+ on Etsy (bundles higher). **Estimate** for a new Payhip store driven by Pinterest/TikTok: 5-25 sales/month "
                 "after 2-3 months of consistent posting (~$120-$600/month at $24). Not guaranteed.",
        files=[f"upload/{SLUG}.zip (blank + example .xlsx + README.pdf)", "upload/README.pdf"], previews=prev))
