"""P04 - Wedding Planner Spreadsheet (budget, vendors, guests/RSVP, seating, checklist)"""
import random, datetime as dt
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from common import *

SLUG = "04-wedding-planner-spreadsheet"
NAME = "Wedding-Planner-Spreadsheet"
ACC = ROSE
D = pdir(SLUG)
CATS = [("Venue & catering", .45), ("Photography & video", .12), ("Attire & beauty", .08), ("Flowers & decor", .08),
        ("Music & entertainment", .07), ("Planner / coordinator", .05), ("Rings", .03), ("Contingency", .03),
        ("Stationery", .02), ("Cake & desserts", .02), ("Transportation", .02), ("Favors & gifts", .02), ("Officiant & licence", .01)]
NC, C0 = 20, 13
NV, V0 = 80, 7
NG, G0 = 300, 7
NT = 30
MEALS = ["Chicken", "Fish", "Vegetarian", "Vegan", "Kids meal"]
TASKS = [(12, "Set the overall budget and who contributes"), (12, "Draft the guest list (first version)"), (12, "Choose a date and season"),
         (12, "Research and visit venues"), (11, "Book the ceremony and reception venue"), (11, "Hire a planner or day-of coordinator (optional)"),
         (11, "Start a wedding email and shared folder"), (10, "Book photographer"), (10, "Book videographer"), (10, "Book caterer (if not with venue)"),
         (10, "Choose the wedding party"), (9, "Book band / DJ"), (9, "Book officiant"), (9, "Start shopping for wedding attire"),
         (9, "Create wedding website"), (8, "Send save-the-dates"), (8, "Reserve hotel room blocks for guests"), (8, "Book florist"),
         (7, "Order wedding attire (allow time for alterations)"), (7, "Plan honeymoon and check passports"), (7, "Register for gifts"),
         (6, "Book hair and makeup artists"), (6, "Book transportation"), (6, "Order cake / desserts tasting"), (6, "Choose wedding party outfits"),
         (5, "Plan rehearsal dinner"), (5, "Book rentals (tables, chairs, linens, tent)"), (5, "Order invitations"), (4, "Buy wedding rings"),
         (4, "Plan ceremony structure and readings"), (4, "Order favors and welcome bags"), (4, "Book first dress fitting"),
         (3, "Finalise menu with caterer"), (3, "Write vows"), (3, "Plan reception timeline"), (3, "Buy accessories and shoes"),
         (2.5, "Mail invitations"), (2, "Apply for marriage licence (check local rules)"), (2, "Make playlists: must-play / do-not-play"),
         (2, "Final hair and makeup trial"), (1.5, "RSVP deadline - chase missing replies"), (1, "Create seating chart"), (1, "Confirm all vendors and final payments"),
         (1, "Final dress fitting"), (1, "Give final headcount to caterer"), (1, "Prepare vendor tip envelopes"), (0.5, "Create day-of timeline for wedding party"),
         (0.5, "Pack for honeymoon"), (0.25, "Rehearsal and rehearsal dinner"), (0.25, "Prepare emergency kit"), (0, "Wedding day - enjoy it!"),
         (-0.5, "Send thank-you cards"), (-1, "Return rentals / preserve dress"), (-1, "Change name on documents (if applicable)")]
FIRST = ["Olivia", "Liam", "Emma", "Noah", "Ava", "Elijah", "Sophia", "James", "Mia", "Lucas", "Amara", "Mateo", "Chloe", "Kofi", "Zara", "Ethan",
         "Leila", "Omar", "Grace", "Hiro", "Nora", "Diego", "Ivy", "Samir", "Ruby", "Theo", "Lena", "Felix", "Maya", "Rafael"]
LAST = ["Smith", "Garcia", "Chen", "Brown", "Okafor", "Martin", "Rossi", "Khan", "Silva", "Novak", "Murphy", "Haddad", "Kim", "Dubois", "Lopez"]


def build(example):
    wb = Workbook(); wb.remove(wb.active)
    ws = wb.create_sheet("Setup")
    sheet_title(ws, "Setup", "The basics. Change anything later - every sheet follows.", ACC, 5)
    widths(ws, {"A": 34, "B": 22, "C": 4, "D": 24, "E": 30})
    rows = [("Couple", "Sam & Jordan" if example else None, None), ("Wedding date", dt.date(2027, 9, 18) if example else None, DATE),
            ("Total budget", 30000 if example else None, MONEY0), ("Estimated guests", 120 if example else None, "0"),
            ("Venue / city", "The Orchard Barn" if example else None, None)]
    for i, (lab, v, fmt) in enumerate(rows):
        r = 5 + i; ws.cell(row=r, column=1, value=lab).font = font(10, True)
        style_input(ws.cell(row=r, column=2, value=v), fmt, "left")
    dv_date(ws, "B6"); dv_decimal(ws, "B7", 0, 1e9)
    header_row(ws, 12, ["Budget category", "% of budget (starting point)"], ACC)
    for i in range(NC):
        r = C0 + i; c, p = CATS[i] if i < len(CATS) else (None, None)
        style_input(ws.cell(row=r, column=1, value=c)); style_input(ws.cell(row=r, column=2, value=p), PCT, "right")
    ws.cell(row=C0 + NC, column=1, value="Total (should be 100%)").font = font(10, True)
    c = ws.cell(row=C0 + NC, column=2, value=f"=SUM(B{C0}:B{C0+NC-1})"); style_calc(c, PCT, True, SAND)
    ws.conditional_formatting.add(f"B{C0+NC}", FormulaRule(formula=[f"ROUND(B{C0+NC},4)<>1"], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    header_row(ws, 12, ["Meal options"], ACC, 4)
    for i in range(8):
        style_input(ws.cell(row=13 + i, column=4, value=MEALS[i] if i < len(MEALS) else None))
    ws.cell(row=22, column=4, value="Percentages are common starting points - adjust to your priorities.").font = font(8, False, GREY, True)
    print_setup(ws, False, f"A1:E{C0+NC}"); protect(ws)
    CR = f"Setup!$A${C0}:$A${C0+NC-1}"

    # Vendors
    ws = wb.create_sheet("Vendors & Payments")
    sheet_title(ws, "Vendors & Payments", "Every quote, deposit and final payment in one place.", ACC, 14)
    heads = ["Vendor", "Category", "Contact / phone / email", "Status", "Contract total", "Deposit paid", "Payment 2 paid", "Final payment paid",
             "Paid so far", "Balance due", "Final due date", "Days until due", "Notes"]
    header_row(ws, 6, heads, ACC, height=36)
    widths(ws, {"A": 22, "B": 22, "C": 26, "D": 13, "E": 12, "F": 12, "G": 12, "H": 12, "I": 12, "J": 12, "K": 13, "L": 10, "M": 26})
    exv = [("Orchard Barn", "Venue & catering", "events@orchard.example", "Booked", 13200, 3000, 4000, None, dt.date(2027, 8, 18)),
           ("Lumen Photo Co.", "Photography & video", "hello@lumen.example", "Booked", 3400, 1000, None, None, dt.date(2027, 9, 1)),
           ("Bloom & Bough", "Flowers & decor", "bloom@example.com", "Booked", 2350, 500, None, None, dt.date(2027, 9, 4)),
           ("DJ Nova", "Music & entertainment", "nova@example.com", "Booked", 1600, 400, None, None, dt.date(2027, 9, 11)),
           ("Atelier Grace", "Attire & beauty", "fittings@example.com", "Paid in full", 1850, 925, 925, None, None),
           ("Glow Studio", "Attire & beauty", "glow@example.com", "Quoted", 750, None, None, None, None),
           ("Paper Fern", "Stationery", "shop@example.com", "Paid in full", 540, 540, None, None, None),
           ("Sugar Lane Bakery", "Cake & desserts", "cakes@example.com", "Booked", 620, 150, None, None, dt.date(2027, 9, 4)),
           ("Rings - jeweller", "Rings", "", "Paid in full", 980, 980, None, None, None),
           ("Event Day Planning", "Planner / coordinator", "plan@example.com", "Booked", 1400, 400, None, None, dt.date(2027, 9, 1))]
    for i in range(NV):
        r = V0 + i
        for c_ in (1, 2, 3, 4, 5, 6, 7, 8, 11, 13):
            style_input(ws.cell(row=r, column=c_), MONEY if c_ in (5, 6, 7, 8) else (DATE if c_ == 11 else None), "right" if c_ in (5, 6, 7, 8) else "left")
        ws.cell(row=r, column=9, value=f'=IF(A{r}="","",N(F{r})+N(G{r})+N(H{r}))')
        ws.cell(row=r, column=10, value=f'=IF(A{r}="","",N(E{r})-I{r})')
        ws.cell(row=r, column=12, value=f'=IF(OR(K{r}="",N(J{r})<=0),"",K{r}-TODAY())')
        style_calc(ws.cell(row=r, column=9), MONEY); style_calc(ws.cell(row=r, column=10), MONEY, True); style_calc(ws.cell(row=r, column=12), "0", align="center")
        ws.cell(row=r, column=14, value=f'=IF(AND(A{r}<>"",N(J{r})>0,K{r}<>""),K{r}+ROW()/100000,"")'); ws.cell(row=r, column=14).font = font(7, False, "BBBBBB")
        if example and i < len(exv):
            for c_, v in zip((1, 2, 3, 4, 5, 6, 7, 8, 11), exv[i]): ws.cell(row=r, column=c_, value=v)
    dv_list(ws, f"={CR}", f"B{V0}:B{V0+NV-1}"); dv_list(ws, '"Researching,Quoted,Booked,Paid in full,Declined"', f"D{V0}:D{V0+NV-1}")
    dv_date(ws, f"K{V0}:K{V0+NV-1}"); dv_decimal(ws, f"E{V0}:H{V0+NV-1}", 0, 1e9)
    ws.conditional_formatting.add(f"L{V0}:L{V0+NV-1}", CellIsRule(operator="between", formula=["0", "30"], fill=fill("FFF1C9"), font=Font(color="8A6100", bold=True)))
    ws.conditional_formatting.add(f"L{V0}:L{V0+NV-1}", CellIsRule(operator="lessThan", formula=["0"], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    ws.column_dimensions["N"].hidden = True
    ws.freeze_panes = "B7"; print_setup(ws, True, f"A1:M{V0+NV-1}", "6:6"); protect(ws)
    VR = lambda c: f"'Vendors & Payments'!${c}${V0}:${c}${V0+NV-1}"

    # Budget
    ws = wb.create_sheet("Budget")
    sheet_title(ws, "Budget", "Planned vs. committed vs. paid - by category. Committed = contract totals of vendors that are not 'Declined'.", ACC, 8)
    header_row(ws, 6, ["Category", "% of budget", "Planned", "Committed (contracts)", "Paid so far", "Still to pay", "Over / under plan"], ACC, height=36)
    widths(ws, {"A": 26, "B": 11, "C": 13, "D": 15, "E": 13, "F": 13, "G": 15})
    for i in range(NC):
        r = 7 + i; sr = C0 + i
        ws.cell(row=r, column=1, value=f'=IF(Setup!A{sr}="","",Setup!A{sr})')
        ws.cell(row=r, column=2, value=f'=IF(A{r}="","",N(Setup!B{sr}))')
        ws.cell(row=r, column=3, value=f'=IF(A{r}="","",B{r}*N(Setup!$B$7))')
        ws.cell(row=r, column=4, value=f'=IF(A{r}="","",SUMIFS({VR("E")},{VR("B")},A{r},{VR("D")},"<>Declined"))')
        ws.cell(row=r, column=5, value=f'=IF(A{r}="","",SUMIFS({VR("I")},{VR("B")},A{r}))')
        ws.cell(row=r, column=6, value=f'=IF(A{r}="","",D{r}-E{r})')
        ws.cell(row=r, column=7, value=f'=IF(A{r}="","",C{r}-D{r})')
        for c_ in range(1, 8): style_calc(ws.cell(row=r, column=c_), [None, PCT, MONEY0, MONEY0, MONEY0, MONEY0, MONEY0][c_ - 1])
    r = 7 + NC
    ws.cell(row=r, column=1, value="TOTAL")
    for c_ in range(2, 8): ws.cell(row=r, column=c_, value=f"=SUM({L(c_)}7:{L(c_)}{r-1})")
    for c_ in range(1, 8): style_calc(ws.cell(row=r, column=c_), [None, PCT, MONEY0, MONEY0, MONEY0, MONEY0, MONEY0][c_ - 1], True, SAND)
    BT = r
    ws.conditional_formatting.add(f"G7:G{BT}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True), fill=fill("FBE3E1")))
    ws.cell(row=BT + 2, column=1, value="Over / under plan: positive = still room in that category, negative = over plan.").font = font(8, False, GREY, True)
    ch = BarChart(); ch.type = "bar"; ch.title = "Planned vs. committed"
    ch.add_data(Reference(ws, min_col=3, max_col=4, min_row=6, max_row=6 + len(CATS)), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=7, max_row=6 + len(CATS)))
    ch.height = 9; ch.width = 15; ch.roundedCorners = False; ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False; ch.x_axis.scaling.orientation = "maxMin"
    ch.series[0].graphicalProperties.solidFill = "E3C6C6"; ch.series[1].graphicalProperties.solidFill = ROSE
    ws.add_chart(ch, "I6")
    print_setup(ws, True, f"A1:Q{BT+2}", fit_height=1); protect(ws)

    # Guests
    ws = wb.create_sheet("Guest List")
    sheet_title(ws, "Guest List & RSVPs", "One row per invitation (household). Party size = number of people on that invitation.", ACC, 13)
    heads = ["Guest / household", "Side", "Group", "Party size", "Invited?", "RSVP", "Meal choice", "Dietary notes", "Table #", "Address", "Gift", "Thank-you sent?", "People attending"]
    header_row(ws, 6, heads, ACC, height=36)
    widths(ws, {"A": 26, "B": 10, "C": 12, "D": 9, "E": 9, "F": 11, "G": 13, "H": 18, "I": 8, "J": 30, "K": 18, "L": 11, "M": 10})
    for i in range(NG):
        r = G0 + i
        for c_ in range(1, 13):
            style_input(ws.cell(row=r, column=c_), "0" if c_ in (4, 9) else None, "center" if c_ in (2, 4, 5, 6, 9, 12) else "left")
        ws.cell(row=r, column=13, value=f'=IF(F{r}="Attending",N(D{r}),0)'); style_calc(ws.cell(row=r, column=13), "0", align="center")
    dv_list(ws, '"Partner 1,Partner 2,Both"', f"B{G0}:B{G0+NG-1}"); dv_list(ws, '"Family,Friends,Work,Plus-one,Other"', f"C{G0}:C{G0+NG-1}")
    dv_list(ws, '"Yes,No,Maybe"', f"E{G0}:E{G0+NG-1}"); dv_list(ws, '"Awaiting,Attending,Declined"', f"F{G0}:F{G0+NG-1}")
    dv_list(ws, "=Setup!$D$13:$D$20", f"G{G0}:G{G0+NG-1}"); dv_list(ws, '"Yes,No"', f"L{G0}:L{G0+NG-1}")
    dv_decimal(ws, f"D{G0}:D{G0+NG-1}", 0, 20); dv_decimal(ws, f"I{G0}:I{G0+NG-1}", 1, NT)
    ws.conditional_formatting.add(f"F{G0}:F{G0+NG-1}", CellIsRule(operator="equal", formula=['"Attending"'], fill=fill("DFF0E3")))
    ws.conditional_formatting.add(f"F{G0}:F{G0+NG-1}", CellIsRule(operator="equal", formula=['"Declined"'], fill=fill("EEEEEE"), font=Font(color="888888")))
    ws.freeze_panes = "B7"; ws.auto_filter.ref = f"A6:M{G0+NG-1}"; print_setup(ws, True, f"A1:L{G0+NG-1}", "6:6"); protect(ws)
    if example:
        rnd = random.Random(21)
        for i in range(62):
            r = G0 + i
            size = rnd.choice([1, 2, 2, 2, 3, 4])
            nm = f"{rnd.choice(FIRST)} {rnd.choice(LAST)}" + (" + guest" if size == 2 and rnd.random() < 0.4 else (" family" if size > 2 else ""))
            rsvp = rnd.choices(["Attending", "Declined", "Awaiting"], [70, 12, 18])[0]
            vals = {1: nm, 2: rnd.choice(["Partner 1", "Partner 2", "Both"]), 3: rnd.choice(["Family", "Friends", "Work", "Friends"]),
                    4: size, 5: "Yes", 6: rsvp, 7: rnd.choice(MEALS[:3]) if rsvp == "Attending" else None,
                    9: (i % 13) + 1 if rsvp == "Attending" else None, 12: "No"}
            if rsvp == "Attending" and rnd.random() < 0.15: vals[8] = rnd.choice(["Nut allergy", "Gluten-free", "No pork"])
            for c_, v in vals.items(): ws.cell(row=r, column=c_, value=v)
    GR = lambda c: f"'Guest List'!${c}${G0}:${c}${G0+NG-1}"

    # Seating & RSVP summary
    ws = wb.create_sheet("RSVP & Seating")
    sheet_title(ws, "RSVP & Seating", "Live headcount, meal counts and table capacity.", ACC, 9)
    widths(ws, {"A": 31, "B": 12, "C": 4, "D": 10, "E": 11, "F": 11, "G": 13, "H": 3, "I": 32})
    header_row(ws, 6, ["Headcount", "People"], ACC)
    hc = [("Invited (people)", f'=SUMIFS({GR("D")},{GR("E")},"Yes")'), ("Attending", f'=SUMIFS({GR("D")},{GR("F")},"Attending")'),
          ("Declined", f'=SUMIFS({GR("D")},{GR("F")},"Declined")'), ("Awaiting reply", f'=SUMIFS({GR("D")},{GR("F")},"Awaiting",{GR("E")},"Yes")'),
          ("Invitations sent (households)", f'=COUNTIFS({GR("E")},"Yes",{GR("A")},"<>")'), ("Response rate", '=IF(B7=0,"",(B8+B9)/B7)')]
    for k, (lab, fm) in enumerate(hc):
        r = 7 + k; ws.cell(row=r, column=1, value=lab); ws.cell(row=r, column=2, value=fm)
        style_calc(ws.cell(row=r, column=1)); style_calc(ws.cell(row=r, column=2), PCT if "rate" in lab else "0", True, align="center")
    header_row(ws, 15, ["Meal counts (attending)", "Count"], ACC, height=20)
    for i in range(8):
        r = 16 + i
        ws.cell(row=r, column=1, value=f'=IF(Setup!D{13+i}="","",Setup!D{13+i})')
        ws.cell(row=r, column=2, value=f'=IF(A{r}="","",SUMIFS({GR("D")},{GR("F")},"Attending",{GR("G")},A{r}))')
        style_calc(ws.cell(row=r, column=1)); style_calc(ws.cell(row=r, column=2), "0", align="center")
    ws.cell(row=24, column=1, value="Attending with no meal chosen"); ws.cell(row=24, column=2, value=f'=B8-SUM(B16:B23)')
    style_calc(ws.cell(row=24, column=1), bold=True); style_calc(ws.cell(row=24, column=2), "0", True, align="center")
    header_row(ws, 26, ["By side (attending)", "People"], ACC, height=20)
    for k, s_ in enumerate(["Partner 1", "Partner 2", "Both"]):
        r = 27 + k; ws.cell(row=r, column=1, value=s_)
        ws.cell(row=r, column=2, value=f'=SUMIFS({GR("D")},{GR("F")},"Attending",{GR("B")},A{r})')
        style_calc(ws.cell(row=r, column=1)); style_calc(ws.cell(row=r, column=2), "0", align="center")
    header_row(ws, 6, ["Table", "Seats", "Seated", "Free seats"], ACC, 4)
    for t in range(NT):
        r = 7 + t
        ws.cell(row=r, column=4, value=t + 1)
        style_input(ws.cell(row=r, column=5, value=10 if (example and t < 13) else None), "0", "center")
        ws.cell(row=r, column=6, value=f'=SUMIFS({GR("D")},{GR("I")},D{r},{GR("F")},"Attending")')
        ws.cell(row=r, column=7, value=f'=IF(E{r}="","",E{r}-F{r})')
        style_calc(ws.cell(row=r, column=4), "0", True, align="center"); style_calc(ws.cell(row=r, column=6), "0", align="center"); style_calc(ws.cell(row=r, column=7), "0", align="center")
    ws.conditional_formatting.add(f"G7:G{6+NT}", CellIsRule(operator="lessThan", formula=["0"], fill=fill("FBE3E1"), font=Font(color="C0392B", bold=True)))
    ws.cell(row=7, column=9, value="Assign tables in the Guest List").font = font(9, True, ACC)
    ws.cell(row=8, column=9, value="(column 'Table #'). Red = too many").font = font(9, False, GREY, True)
    ws.cell(row=9, column=9, value="people seated at that table.").font = font(9, False, GREY, True)
    ws.cell(row=11, column=9, value="Unseated attending guests:").font = font(9, True)
    c = ws.cell(row=12, column=9, value=f'=B8-SUM(F7:F{6+NT})'); style_calc(c, "0", True, SAND, "center")
    print_setup(ws, False, f"A1:I{6+NT}", fit_height=1); protect(ws)

    # Checklist
    ws = wb.create_sheet("Checklist")
    sheet_title(ws, "Planning Checklist", "Due dates are calculated from your wedding date. Mark tasks done with the drop-down.", ACC, 6)
    header_row(ws, 6, ["Task", "Months before", "Due date", "Done?", "Status", "Notes"], ACC)
    widths(ws, {"A": 48, "B": 10, "C": 13, "D": 8, "E": 12, "F": 30})
    NTK = len(TASKS) + 30
    for i in range(NTK):
        r = 7 + i
        t = TASKS[i] if i < len(TASKS) else (None, None)
        style_input(ws.cell(row=r, column=1, value=t[1])); style_input(ws.cell(row=r, column=2, value=t[0]), "0.0#", "center")
        ws.cell(row=r, column=3, value=f'=IF(OR(A{r}="",B{r}="",Setup!$B$6=""),"",Setup!$B$6-ROUND(B{r}*30.4,0))')
        style_input(ws.cell(row=r, column=4), None, "center"); style_input(ws.cell(row=r, column=6))
        ws.cell(row=r, column=5, value=f'=IF(A{r}="","",IF(D{r}="Yes","Done",IF(C{r}="","",IF(C{r}<TODAY(),"Overdue",IF(C{r}-TODAY()<=30,"Due soon","Upcoming")))))')
        style_calc(ws.cell(row=r, column=3), DATE, align="center"); style_calc(ws.cell(row=r, column=5), None, True, align="center")
        if example and i < len(TASKS) and TASKS[i][0] >= 8: ws.cell(row=r, column=4, value="Yes")
    dv_list(ws, '"Yes,No"', f"D7:D{6+NTK}")
    for txt, col, fc in [("Done", "DFF0E3", "2E7D4F"), ("Overdue", "FBE3E1", "C0392B"), ("Due soon", "FFF1C9", "8A6100")]:
        ws.conditional_formatting.add(f"E7:E{6+NTK}", CellIsRule(operator="equal", formula=[f'"{txt}"'], fill=fill(col), font=Font(color=fc, bold=True)))
    ws.cell(row=8 + NTK, column=1, value="Negative 'months before' = after the wedding. Add your own tasks in the empty yellow rows.").font = font(8, False, GREY, True)
    ws.freeze_panes = "A7"; print_setup(ws, False, f"A1:F{8+NTK}", "6:6"); protect(ws)
    CK = f"Checklist!$E$7:$E${6+NTK}"

    # Dashboard
    ws = wb.create_sheet("Dashboard", 0)
    sheet_title(ws, "Wedding Dashboard", "Countdown, budget, guests and to-dos - all automatic.", ACC, 10)
    widths(ws, {L(c): 14 for c in range(1, 11)})
    ws["A5"] = '=IF(Setup!B5="","",Setup!B5&"  -  "&TEXT(Setup!B6,"dddd d mmmm yyyy"))'; ws["A5"].font = font(12, True, ACC)
    kp = [("Days to go", '=IF(Setup!B6="","",MAX(0,Setup!B6-TODAY()))', "0"), ("Budget", "=N(Setup!B7)", MONEY0),
          ("Committed", f"=Budget!D{BT}", MONEY0), ("Paid so far", f"=Budget!E{BT}", MONEY0), ("Left in budget", f"=N(Setup!B7)-Budget!D{BT}", MONEY0),
          ("Attending", "='RSVP & Seating'!B8", "0"), ("Awaiting reply", "='RSVP & Seating'!B10", "0"),
          ("Cost per guest", f"=IF('RSVP & Seating'!B8=0,\"\",Budget!D{BT}/'RSVP & Seating'!B8)", MONEY0),
          ("Tasks done", f'=IF(COUNTIF({CK},"?*")=0,"",COUNTIF({CK},"Done")/COUNTIF({CK},"?*"))', PCT),
          ("Overdue tasks", f'=COUNTIF({CK},"Overdue")', "0")]
    for k, (lab, fm, fmt) in enumerate(kp):
        rr = 7 if k < 5 else 10; cc = 1 + (k % 5) * 2
        ws.merge_cells(start_row=rr, start_column=cc, end_row=rr, end_column=cc + 1)
        ws.merge_cells(start_row=rr + 1, start_column=cc, end_row=rr + 1, end_column=cc + 1)
        a = ws.cell(row=rr, column=cc, value=lab); a.font = font(9, True, "FFFFFF"); a.fill = fill(ACC if k % 2 == 0 else INK); a.alignment = Alignment(horizontal="center")
        b = ws.cell(row=rr + 1, column=cc, value=fm); b.font = Font(name=F, size=15, bold=True, color=INK); b.fill = fill(SAND)
        b.alignment = Alignment(horizontal="center", vertical="center"); ws.row_dimensions[rr + 1].height = 30; b.number_format = fmt
    ws.conditional_formatting.add("I8", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C0392B", bold=True)))
    header_row(ws, 13, ["Next payments due", "", "Amount", "Due"], INK)
    ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 4
    for k in range(6):
        r = 14 + k
        ws.cell(row=r, column=2, value=f"=IFERROR(SMALL({VR('N')},{k+1}),\"\")"); ws.cell(row=r, column=2).font = font(7, False, "FFFFFF")
        ws.cell(row=r, column=4, value=f'=IF(B{r}="","",INT(B{r}))')
        ws.cell(row=r, column=1, value=f'=IF(B{r}="","",INDEX({VR("A")},MATCH(B{r},{VR("N")},0)))')
        ws.cell(row=r, column=3, value=f'=IF(B{r}="","",INDEX({VR("J")},MATCH(B{r},{VR("N")},0)))')
        style_calc(ws.cell(row=r, column=1)); style_calc(ws.cell(row=r, column=3), MONEY0); style_calc(ws.cell(row=r, column=4), DATE, align="center")
    ws.cell(row=21, column=1, value="Shows vendors with a balance due and a final due date, soonest first.").font = font(8, False, GREY, True)
    ch = BarChart(); ch.type = "col"; ch.title = "Budget: planned vs. committed vs. paid"
    ch.add_data(Reference(wb["Budget"], min_col=3, max_col=5, min_row=6, max_row=6 + 6), titles_from_data=True)
    ch.set_categories(Reference(wb["Budget"], min_col=1, min_row=7, max_row=12))
    ch.height = 7; ch.width = 15; ch.roundedCorners = False; ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    for s_, col in zip(ch.series, ["E3C6C6", ROSE, INK]): s_.graphicalProperties.solidFill = col
    ws.add_chart(ch, "F13")
    print_setup(ws, True, "A1:J28", fit_height=1); protect(ws)

    guide_sheet(wb, "Wedding Planner Spreadsheet", "Budget, vendors, payments, guests, RSVPs, meals, seating and a dated checklist. Yellow cells = type here.", ACC, [
        ("Quick start", [
            "1. Setup: names, wedding date, total budget, estimated guests. Adjust the budget % per category (they should add up to 100%) and your meal options.",
            "2. Vendors & Payments: add each vendor with category, status, contract total, payments made and final due date.",
            "3. Guest List: one row per invitation/household with party size, RSVP, meal choice and table number.",
            "4. Checklist: due dates come from your wedding date. Mark tasks 'Yes' when done.",
            "5. Dashboard, Budget and RSVP & Seating update automatically."]),
        ("Tips", ["Share it with your partner: upload to Google Drive, Save as Google Sheets, then Share - you can both edit live.",
                  "Committed = contract totals of vendors that are not 'Declined'. Use 'Quoted' while comparing - change to 'Declined' for the ones you don't book.",
                  "Sheets are protected without a password so formulas stay safe (Review > Unprotect Sheet to customise)."]),
    ])
    wb.active = 0
    return wb


if __name__ == "__main__":
    out = D / "work"
    for ex, fn in [(True, f"{NAME}-EXAMPLE.xlsx"), (False, f"{NAME}.xlsx")]:
        wb = build(ex); p = out / fn; wb.save(p); print(fn, recalc(p))
    ex = out / f"{NAME}-EXAMPLE.xlsx"
    o, _ = sheet_shots(ex, ["Wedding Dashboard", "Budget", "Vendors & Payments", "Guest List & RSVPs", "RSVP & Seating", "Planning Checklist"], out / "tmp")
    prev = finish_images(D, "Wedding Planner Spreadsheet", "Budget, vendors & payments, guest list with RSVPs and meals, seating and a dated checklist.",
                         ["Excel", "Google Sheets", "Share with your partner"], ACC,
                         [(o["Wedding Dashboard"], "Everything at a glance", "Countdown, budget, payments due, guests and tasks", "laptop"),
                          (o["Budget"], "A budget that adds up", "Planned vs. committed vs. paid, by category", "laptop"),
                          (o["Guest List & RSVPs"], "Guest list + RSVPs + meals", "Party sizes, meal choices, tables, gifts and thank-yous", "laptop"),
                          (o["RSVP & Seating"], "Headcount & seating", "Live headcount, meal counts and table capacity alerts", "paper"),
                          (o["Planning Checklist"], "Never miss a deadline", "54 tasks with due dates calculated from your wedding date", "paper")],
                         [o["Wedding Dashboard"], o["Guest List & RSVPs"]])
    rd = out / "README.pdf"
    guide_pdf(rd, "Wedding Planner Spreadsheet", "Quick-start guide", [
        ("What's in your download", [("table", [["File", "What it is"],
            [f"{NAME}.xlsx", "Your blank planner (budget categories, meal options and 54-task checklist pre-filled)."],
            [f"{NAME}-EXAMPLE.xlsx", "A filled example (fictional couple) to see how everything works."],
            ["README.pdf", "This guide."]], [0.45, 0.55])]),
        ("Open and share", [("bullets", [
            "<b>Excel</b> 2010+ / Microsoft 365: double-click and 'Enable Editing'.",
            "<b>Google Sheets</b> (best for planning together): drive.google.com > New > File upload > open > File > Save as Google Sheets > Share with your partner.",
            "<b>LibreOffice / Numbers</b>: open the .xlsx directly."])]),
        ("Set up in 10 minutes", [("numbers", [
            "<b>Setup</b>: names, wedding date, total budget, estimated guests, venue. Adjust the % of budget per category (total should be 100%) and your meal options.",
            "<b>Vendors & Payments</b>: add vendors as you research them. Status 'Quoted' while comparing, 'Booked' when signed, 'Declined' for the ones you skip.",
            "<b>Guest List</b>: one row per invitation/household with the number of people. Update RSVP, meal and table number as replies arrive.",
            "<b>Checklist</b>: due dates are set from your wedding date. Choose 'Yes' when a task is done.",
            "<b>RSVP & Seating</b>: type the number of seats per table; seated counts and alerts are automatic."])]),
        ("Good to know", [("bullets", [
            "Committed = contract totals of vendors not marked 'Declined'. Paid so far = deposit + payment 2 + final payment.",
            "The Dashboard lists the next 6 payments due (vendors with a balance and a final due date).",
            "Yellow = type here. Other cells are protected without a password (Review > Unprotect Sheet to customise).",
            "Budget percentages are common starting points, not rules - set them to match what matters to you."])]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    names = package(D, SLUG, [out / f"{NAME}.xlsx", ex], rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="Wedding Planner Spreadsheet",
        title="Wedding Planner Spreadsheet | Wedding Budget, Guest List & RSVP Tracker, Vendor Payments, Seating & Checklist | Google Sheets + Excel",
        tagline="Plan the whole wedding in one shared spreadsheet - budget, vendors, guests, seating and a checklist that dates itself.",
        price="$19 USD", launch="$14 launch week - suggestion",
        upsell="Upsell idea: 'Wedding + First Home Budget' bundle with the Budget & Debt-Free Planner (#01) for $29.",
        hook="Between quotes, deposits, RSVPs and meal choices, wedding planning turns into 20 open tabs. This planner keeps it in one place - "
             "and because it works in Google Sheets, you and your partner (or planner) can edit it together.",
        benefits=["Live countdown, budget left, next payments due and RSVP status on one dashboard.",
                  "Budget by category: planned vs. committed vs. paid, with over-budget alerts.",
                  "Vendor tracker with deposits, balances and due-date alerts.",
                  "Guest list with party sizes, RSVPs, meal counts, dietary notes, tables, gifts and thank-you tracking.",
                  "Seating capacity per table with over-capacity alerts.",
                  "54-task checklist with due dates calculated from your wedding date."],
        inside=["Blank planner (.xlsx) with categories, meal options and checklist ready",
                "Filled example planner", "Tabs: Start Here, Dashboard, Setup, Vendors & Payments, Budget, Guest List (300 invitations), RSVP & Seating (30 tables), Checklist",
                "README.pdf quick-start guide"],
        formats=["Google Sheets (share and edit together)", "Excel 2010+ / Microsoft 365", "LibreOffice Calc", "Any currency"],
        notes=["Instant digital download.", "Budget percentages are starting points - edit them freely."],
        tags=["wedding planner spreadsheet", "wedding budget spreadsheet", "wedding guest list template", "rsvp tracker", "wedding checklist",
              "wedding planning template", "google sheets wedding", "wedding seating chart", "wedding vendor tracker", "engagement gift",
              "bride to be gift", "wedding organizer", "wedding budget planner", "digital wedding planner", "2027 wedding"],
        faq=[("Can my partner and I edit it at the same time?", "Yes - open it in Google Sheets and use Share. Both of you can edit live."),
             ("Is it dated?", "No. Type your wedding date and all checklist due dates and the countdown update."),
             ("How many guests does it handle?", "Up to 300 invitations (households) with any party size, and 30 tables.")],
        pins=["'Wedding budget breakdown: where the money goes' - Budget tab", "'12-month wedding checklist (dates itself!)'",
              "'Guest list + RSVP + meal tracker in one sheet'", "'Engaged? Start here' - dashboard mockup", "'How to plan a wedding on $30k' (example numbers)"],
        hooks=["'Just got engaged? Here's the first thing I'd do.' (open Setup, type the date, watch the checklist fill)",
               "'Our RSVPs went from chaos to this.' (Guest List filter + headcount)",
               "'Wedding planners hate missing deposits - this sheet flags them 30 days early.'",
               "'How much does each guest actually cost? Ours: $222.' (cost per guest tile, example)"],
        communities=["Reddit r/weddingplanning (read rules; share the budget method, link only if allowed)", "Reddit r/Weddingsunder10k", "Facebook groups for brides/grooms by year (e.g. '2027 Brides')",
                     "Pinterest (wedding is a top Pinterest category - 5+ pins/day)", "TikTok #weddingtok #weddingplanning"],
        leadmagnet="Free printable '12-month wedding checklist' PDF (Payhip free product with email capture) leading to the full spreadsheet with a launch code.",
        estimate="Wedding spreadsheets sell from about $2 to $25 on Etsy; Pinterest wedding traffic is large and seasonal (peaks Dec-Feb engagement season). "
                 "**Estimate**: 10-40 sales/month in engagement season with daily pins, fewer off-season (~$190-$760/month at $19). Not guaranteed.",
        files=[f"upload/{SLUG}.zip (blank + example .xlsx + README.pdf)", "upload/README.pdf"], previews=prev))
