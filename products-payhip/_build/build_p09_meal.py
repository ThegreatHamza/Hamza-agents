"""P09 - Meal Planner & Grocery Kit: fillable PDF (US Letter + A4) with text fields and checkboxes"""
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import LETTER, A4
from reportlab.lib.units import inch
from reportlab.lib.colors import white
from common import *

SLUG = "09-meal-planner-printable"
ACC = SAGE
D = pdir(SLUG)
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
AISLES = ["Fruit & vegetables", "Meat, fish & tofu", "Dairy & eggs", "Bakery", "Pantry & cans", "Frozen", "Drinks & snacks", "Household & other"]
PAGES = ["Weekly Meal Plan", "Grocery List", "Pantry Inventory", "Freezer Inventory", "Recipe Cards", "Favourite Meals", "4-Week Dinner Rotation", "Grocery Budget"]


class P:
    def __init__(s, c, W, H):
        s.c, s.W, s.H = c, W, H; s.m = 0.55 * inch; s.n = 0
    def name(s, base):
        s.n += 1; return f"{base}_{s.n}"
    def page(s, title, sub):
        c, W, H = s.c, s.W, s.H
        c.setFillColor(rl(ACC)); c.rect(0, H - 0.95 * inch, W, 0.95 * inch, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Head-Bold", 24); c.drawString(s.m, H - 0.58 * inch, title)
        c.setFont("Body", 10.5); c.drawString(s.m, H - 0.8 * inch, sub)
        c.setFont("Body-Bold", 8.5); c.drawRightString(W - s.m, H - 0.58 * inch, BRAND.upper())
        c.setFillColor(rl(GREY)); c.setFont("Body", 8); c.drawCentredString(W / 2, 0.32 * inch, f"{BRAND}  |  Meal Planner & Grocery Kit  |  Personal use only")
        return H - 0.95 * inch - 0.25 * inch
    def label(s, x, y, t, size=9.5, bold=True, col=INK):
        s.c.setFillColor(rl(col)); s.c.setFont("Body-Bold" if bold else "Body", size); s.c.drawString(x, y, t)
    def tf(s, base, x, y, w, h, size=10, multi=False, tip=None):
        s.c.acroForm.textfield(name=s.name(base), tooltip=tip or base.replace("_", " "), x=x, y=y, width=w, height=h, fontName="Helvetica", fontSize=size,
                               borderColor=rl(LINE), fillColor=rl("FFFDF7"), textColor=rl(INK), borderWidth=0.6, forceBorder=True,
                               fieldFlags="multiline" if multi else "")
    def cb(s, base, x, y, size=11):
        s.c.acroForm.checkbox(name=s.name(base), tooltip=base.replace("_", " "), x=x, y=y, size=size, buttonStyle="check", borderColor=rl(ACC),
                              fillColor=white, textColor=rl(INK), borderWidth=0.8, forceBorder=True)
    def box(s, x, y, w, h, fillc=CREAM):
        s.c.setFillColor(rl(fillc)); s.c.setStrokeColor(rl(LINE)); s.c.roundRect(x, y, w, h, 6, stroke=1, fill=1)


def build(path, size):
    register_fonts()
    W, H = size
    c = canvas.Canvas(str(path), pagesize=size); c.setTitle("Meal Planner & Grocery Kit"); c.setAuthor(BRAND)
    p = P(c, W, H); m = p.m; cw = W - 2 * m
    # 1 cover / how to
    c.setFillColor(rl(SAND)); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(rl(ACC)); c.circle(W * 0.95, H * 0.88, W * 0.42, stroke=0, fill=1)
    c.setFillColor(rl(TERRA)); c.circle(W * 1.0, H * 0.0, W * 0.2, stroke=0, fill=1)
    c.setFillColor(rl(INK)); c.setFont("Body-Bold", 11); c.drawString(m + 10, H * 0.70, BRAND.upper())
    c.setFont("Head-Bold", 44); c.drawString(m + 8, H * 0.70 - 58, "Meal Planner"); c.drawString(m + 8, H * 0.70 - 108, "& Grocery Kit")
    c.setFont("Body", 15); c.drawString(m + 10, H * 0.70 - 145, "Fillable PDF - type on screen or print and write")
    y = H * 0.70 - 200
    c.setFont("Body-Bold", 12); c.drawString(m + 10, y, "Inside"); y -= 20
    c.setFont("Body", 11.5)
    for i, t in enumerate(PAGES):
        c.drawString(m + 10, y, f"{i+2:>2}   {t}"); c.linkRect("", f"pg{i+2}", (m + 5, y - 4, m + 260, y + 12), relative=0, thickness=0); y -= 18
    y -= 14
    c.setFont("Body-Bold", 12); c.drawString(m + 10, y, "How to use"); y -= 18; c.setFont("Body", 10.5)
    for t in ["Type: open in Adobe Acrobat Reader (free), Preview (Mac), Edge or Chrome and click any box.",
              "Save often (File > Save a copy) - one copy per week keeps a record.", "Print: print the blank pages as many times as you need.",
              "Tablet: open in GoodNotes, Notability or Xodo to type or write with a stylus.",
              "Tip: plan the week, then copy ingredients straight to the Grocery List by aisle."]:
        c.drawString(m + 10, y, "-  " + t); y -= 15
    c.setFont("Body-Italic", 8.5); c.setFillColor(rl(GREY))
    c.drawString(m + 10, 0.55 * inch, "General planning tool only - not nutrition or medical advice. (c) " + BRAND + ". Personal use; do not resell or share.")
    c.bookmarkPage("pg1"); c.addOutlineEntry("Start here", "pg1", 0); c.showPage()

    def start(i, sub):
        c.bookmarkPage(f"pg{i+2}"); c.addOutlineEntry(PAGES[i], f"pg{i+2}", 0)
        return p.page(PAGES[i], sub)

    # 2 weekly
    y = start(0, "Plan the week, then shop once.")
    p.label(m, y - 4, "Week of"); p.tf("week_of", m + 50, y - 10, 150, 18)
    p.label(m + 230, y - 4, "Prep ahead"); p.tf("prep_ahead", m + 295, y - 10, cw - 295, 18)
    y -= 34; cols = ["Breakfast", "Lunch", "Dinner", "Snacks / notes"]
    lw = 78; colw = (cw - lw) / 4
    for j, t in enumerate(cols):
        c.setFillColor(rl(INK)); c.rect(m + lw + j * colw, y - 16, colw - 4, 18, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Body-Bold", 9.5); c.drawCentredString(m + lw + j * colw + colw / 2 - 2, y - 11, t)
    y -= 20; rh = (y - 1.3 * inch) / 7
    for d in DAYS:
        p.box(m, y - rh + 2, lw - 4, rh - 4, SAND); p.label(m + 6, y - 16, d, 10)
        for j in range(4): p.tf(f"{d}_{cols[j].split()[0]}", m + lw + j * colw, y - rh + 2, colw - 4, rh - 4, 9.5, True)
        y -= rh
    p.label(m, y - 14, "Leftovers to use"); p.tf("leftovers", m, y - 14 - 44, cw / 2 - 6, 38, 9.5, True)
    p.label(m + cw / 2 + 6, y - 14, "Notes"); p.tf("week_notes", m + cw / 2 + 6, y - 14 - 44, cw / 2 - 6, 38, 9.5, True)
    c.showPage()

    # 3 grocery
    y = start(1, "Group items by aisle so you shop in one loop. Tick as you go.")
    p.label(m, y - 4, "Store"); p.tf("store", m + 36, y - 10, 170, 18); p.label(m + 230, y - 4, "Date"); p.tf("shop_date", m + 262, y - 10, 110, 18)
    y -= 30; colw = (cw - 12) / 2; rows = 9; secH = (y - 0.55 * inch) / 4
    for k, a in enumerate(AISLES):
        col = k % 2; row = k // 2; x0 = m + col * (colw + 12); y0 = y - row * secH
        c.setFillColor(rl(ACC)); c.roundRect(x0, y0 - 16, colw, 17, 4, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Body-Bold", 9.5); c.drawString(x0 + 6, y0 - 11, a); c.drawRightString(x0 + colw - 6, y0 - 11, "Qty")
        lh = (secH - 26) / rows
        for r in range(rows):
            yy = y0 - 20 - (r + 1) * lh + 2
            p.cb(f"{a[:6]}_got", x0, yy + 1, min(10, lh - 3)); p.tf(f"{a[:6]}_item", x0 + 15, yy, colw - 60, lh - 2, 9)
            p.tf(f"{a[:6]}_qty", x0 + colw - 42, yy, 42, lh - 2, 9)
    c.showPage()

    # 4 pantry, 5 freezer
    for i, heads, ws, sub in [(2, ["Item", "Have", "Best before", "Buy?"], [0.5, 0.15, 0.22, 0.13], "Know what you have before you shop."),
                              (3, ["Item", "Frozen", "Portions", "Use by"], [0.42, 0.19, 0.19, 0.2], "Label, date and use the oldest first.")]:
        y = start(i, sub); colw = (cw - 14) / 2; rows = 26
        for col in range(2):
            x0 = m + col * (colw + 14); xs = [x0]
            for w_ in ws[:-1]: xs.append(xs[-1] + w_ * colw)
            for j, h_ in enumerate(heads):
                c.setFillColor(rl(INK)); c.rect(xs[j], y - 16, ws[j] * colw - 2, 17, stroke=0, fill=1)
                c.setFillColor(white); c.setFont("Body-Bold", 9); c.drawString(xs[j] + 4, y - 11, h_)
            lh = (y - 20 - 0.6 * inch) / rows
            for r in range(rows):
                yy = y - 20 - (r + 1) * lh + 2
                for j in range(4):
                    if i == 2 and j == 3: p.cb("pantry_buy", xs[j] + (ws[j] * colw - 12) / 2, yy + 2, min(11, lh - 4))
                    else: p.tf(f"{'pantry' if i == 2 else 'freezer'}_{heads[j].split()[0].lower()}", xs[j], yy, ws[j] * colw - 2, lh - 3, 9)
        c.showPage()

    # 6 recipe cards (2 per page)
    y = start(4, "Two cards per page - print on card stock and cut, or keep them digital.")
    ch = (y - 0.55 * inch - 14) / 2
    for k in range(2):
        y0 = y - k * (ch + 14); p.box(m, y0 - ch, cw, ch)
        p.label(m + 10, y0 - 18, "Recipe"); p.tf("recipe_title", m + 58, y0 - 24, cw - 70, 20, 12)
        x = m + 10
        for lab, w_ in [("Serves", 40), ("Prep", 60), ("Cook", 60), ("Source", 150)]:
            p.label(x, y0 - 46, lab, 9); tw = c.stringWidth(lab, "Body-Bold", 9) + 5; p.tf(f"recipe_{lab.lower()}", x + tw, y0 - 52, w_, 18, 9); x += tw + w_ + 16
        p.label(m + 10, y0 - 72, "Ingredients"); p.label(m + cw * 0.38 + 10, y0 - 72, "Method")
        fh = ch - 72 - 50
        p.tf("recipe_ingredients", m + 10, y0 - 78 - fh, cw * 0.38 - 10, fh, 9.5, True)
        p.tf("recipe_method", m + cw * 0.38 + 10, y0 - 78 - fh, cw * 0.62 - 20, fh, 9.5, True)
        p.label(m + 10, y0 - ch + 14, "Notes", 9); p.tf("recipe_notes", m + 48, y0 - ch + 8, cw - 60, 18, 9)
    c.showPage()

    # 7 favourites
    y = start(5, "Your go-to list for the days you don't want to think.")
    cats = ["Quick weeknight (under 30 min)", "Batch cook & freezer friendly", "Family favourites", "Meatless meals", "Weekend & special occasions", "Easy lunches & lunchboxes"]
    colw = (cw - 14) / 2; bh = (y - 0.6 * inch) / 3 - 10
    for k, t in enumerate(cats):
        x0 = m + (k % 2) * (colw + 14); y0 = y - (k // 2) * (bh + 10)
        c.setFillColor(rl(ACC if k % 3 != 1 else TERRA)); c.roundRect(x0, y0 - 17, colw, 18, 4, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Body-Bold", 9.5); c.drawString(x0 + 6, y0 - 12, t)
        p.tf("fav_" + t.split()[0].lower(), x0, y0 - bh, colw, bh - 20, 10, True)
    c.showPage()

    # 8 rotation
    y = start(6, "Plan four weeks of dinners once, then repeat the rotation.")
    lw = 58; colw = (cw - lw) / 7
    for j, d in enumerate(DAYS):
        c.setFillColor(rl(INK)); c.rect(m + lw + j * colw, y - 16, colw - 3, 17, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Body-Bold", 9); c.drawCentredString(m + lw + j * colw + colw / 2 - 1, y - 11, d[:3])
    y -= 20; rh = (y - 1.7 * inch) / 4
    for w_ in range(4):
        p.box(m, y - rh + 2, lw - 4, rh - 4, SAND); p.label(m + 6, y - 16, f"Week {w_+1}", 10)
        for j, d in enumerate(DAYS): p.tf(f"rot_w{w_+1}_{d[:3]}", m + lw + j * colw, y - rh + 2, colw - 3, rh - 4, 9, True)
        y -= rh
    p.label(m, y - 16, "Theme nights (optional) - e.g. Soup Monday, Pasta Wednesday, Pizza Friday")
    p.tf("themes", m, y - 16 - 58, cw, 50, 10, True)
    c.showPage()

    # 9 budget
    y = start(7, "Set a monthly grocery budget and track each shop.")
    p.label(m, y - 4, "Month"); p.tf("budget_month", m + 40, y - 10, 140, 18)
    p.label(m + 200, y - 4, "Monthly budget"); p.tf("budget_total", m + 285, y - 10, 100, 18)
    y -= 34; heads = ["Date", "Store", "Planned", "Spent", "Difference", "Notes"]; ws = [0.13, 0.25, 0.13, 0.13, 0.14, 0.22]
    xs = [m]
    for w_ in ws[:-1]: xs.append(xs[-1] + w_ * cw)
    for j, h_ in enumerate(heads):
        c.setFillColor(rl(INK)); c.rect(xs[j], y - 16, ws[j] * cw - 2, 17, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("Body-Bold", 9); c.drawString(xs[j] + 4, y - 11, h_)
    rows = 18; lh = (y - 20 - 2.1 * inch) / rows
    for r in range(rows):
        yy = y - 20 - (r + 1) * lh + 2
        for j in range(6): p.tf(f"budget_{heads[j].lower()}", xs[j], yy, ws[j] * cw - 2, lh - 3, 9)
    y = y - 20 - rows * lh - 12
    for k, lab in enumerate(["Total planned", "Total spent", "Left this month"]):
        p.label(m + k * (cw / 3), y - 4, lab); p.tf("budget_" + lab.split()[-1].lower() + str(k), m + k * (cw / 3) + 90, y - 10, cw / 3 - 100, 18)
    p.label(m, y - 34, "What worked / money-saving ideas for next month"); p.tf("budget_ideas", m, y - 34 - 52, cw, 46, 10, True)
    c.showPage(); c.save()


def verify(path):
    d = fitz.open(str(path)); tf = cb = 0; names = set()
    for pg in d:
        for w in pg.widgets():
            names.add(w.field_name)
            if w.field_type == fitz.PDF_WIDGET_TYPE_CHECKBOX: cb += 1
            elif w.field_type == fitz.PDF_WIDGET_TYPE_TEXT: tf += 1
    total = tf + cb
    assert len(names) == total, "duplicate field names"
    return len(d), tf, cb


def example_fill(src, dst):
    """filled copy for mockup images only (not shipped)"""
    d = fitz.open(str(src))
    vals = {"week_of": "June 8", "prep_ahead": "Cook rice + roast veg Sunday", "Monday_Breakfast": "Overnight oats", "Monday_Lunch": "Leftover pasta salad",
            "Monday_Dinner": "Chicken tacos", "Tuesday_Breakfast": "Yogurt + fruit", "Tuesday_Lunch": "Wraps", "Tuesday_Dinner": "Veggie stir-fry + rice",
            "Wednesday_Breakfast": "Overnight oats", "Wednesday_Lunch": "Soup + bread", "Wednesday_Dinner": "Pasta night", "Thursday_Dinner": "Sheet-pan salmon",
            "Thursday_Lunch": "Stir-fry leftovers", "Friday_Dinner": "Homemade pizza", "Saturday_Dinner": "Burgers with friends", "Sunday_Dinner": "Roast chicken + veg",
            "Sunday_Breakfast": "Pancakes", "Friday_Snacks": "Movie night popcorn", "leftovers": "Half bag of spinach, 2 peppers", "store": "Corner Market",
            "recipe_title": "Sheet-pan salmon with lemon potatoes", "recipe_serves": "4", "recipe_prep": "10 min", "recipe_cook": "30 min",
            "recipe_ingredients": "4 salmon fillets\n600 g baby potatoes\n1 lemon\n2 tbsp olive oil\nSalt, pepper, dill",
            "recipe_method": "1. Heat oven to 200C / 400F.\n2. Halve potatoes, toss with oil, roast 15 min.\n3. Add salmon and lemon slices, roast 12-15 min.\n4. Sprinkle with dill and serve."}
    items = {"Fruit_": ["Bananas", "Lemons", "Spinach", "Peppers", "Potatoes"], "Meat, _": ["Salmon fillets", "Chicken thighs"], "Dairy _": ["Yogurt", "Milk", "Cheddar"],
             "Pantry": ["Rice", "Tortillas", "Tomato passata"]}
    cnt = {}
    for pg in d:
        for w in pg.widgets():
            base = w.field_name.rsplit("_", 1)[0]
            if base in vals and cnt.get(base, 0) == 0:
                w.field_value = vals[base].replace("\n", "\r"); w.update(); cnt[base] = 1
            for k, lst in items.items():
                if base == k[:6] + "_item" and cnt.get(base, 0) < len(lst):
                    w.field_value = lst[cnt.get(base, 0)]; w.update(); cnt[base] = cnt.get(base, 0) + 1
    d.save(str(dst))


if __name__ == "__main__":
    out = D / "work"; files = []
    for nm, sz in [("Letter", LETTER), ("A4", A4)]:
        f = out / f"Meal-Planner-and-Grocery-Kit-Fillable-{nm}.pdf"; build(f, sz); files.append(f); print(f.name, verify(f))
    ex = out / "tmp"; ex.mkdir(exist_ok=True); fx = ex / "filled.pdf"; example_fill(files[0], fx)
    pg = render_pages(fx, range(1, 10), str(ex / "pg"), 110)
    blank = render_pages(files[0], [3, 4], str(ex / "blank"), 110)
    prev = finish_images(D, "Meal Planner & Grocery Kit", "Fillable PDF: weekly plan, grocery list by aisle, pantry, freezer, recipe cards, budget.",
                         ["Fillable PDF", "Print or tablet", "Letter + A4"], ACC,
                         [((pg[1], pg[2]), "Plan the week, shop once", "Weekly meal plan + grocery list by aisle with tick boxes", "paper"),
                          ((blank[0], pg[3]), "Pantry & freezer inventory", "Know what you have before you buy", "paper"),
                          ((pg[5], pg[6]), "Recipe cards + favourite meals", "Save the recipes your family actually eats", "paper"),
                          ((pg[7], pg[8]), "4-week rotation + grocery budget", "Repeat the plan, track every shop", "paper"),
                          (pg[0], "Type on screen or print", "Works in Acrobat Reader, Preview, browsers, GoodNotes and Notability", "paper")],
                         [pg[1], pg[2]], cover_kinds=("paper",))
    rd = out / "README.pdf"
    guide_pdf(rd, "Meal Planner & Grocery Kit", "Read me first", [
        ("What's in your download", [("table", [["File", "What it is"],
            ["Meal-Planner-and-Grocery-Kit-Fillable-Letter.pdf", "9-page fillable planner, US Letter (8.5 x 11 in)."],
            ["Meal-Planner-and-Grocery-Kit-Fillable-A4.pdf", "The same planner in A4 (210 x 297 mm)."], ["README.pdf", "This guide."]], [0.55, 0.45])]),
        ("Type on screen", [("bullets", [
            "<b>Computer</b>: open in Adobe Acrobat Reader (free), Mac Preview, Microsoft Edge or Chrome. Click a box and type. Tick boxes on the grocery and pantry pages.",
            "<b>Save a copy each week</b> (File > Save As) so the blank stays blank.",
            "<b>iPad / tablet</b>: open in GoodNotes, Notability, Xodo or Acrobat to type, or write over the page with a stylus.",
            "Long text boxes (meals, ingredients, method) accept several lines - press Enter for a new line."])]),
        ("Print", [("bullets", ["Print at 'Actual size' or 'Fit'. Print blank pages as often as you need.",
                                "Recipe cards: two per page - print on card stock and cut along the edge."])]),
        ("Good to know", [("bullets", ["This is a planning tool. It is not nutrition, diet or medical advice.",
                                       "Some phone PDF viewers do not support form fields - use one of the apps above."])]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    names = package(D, SLUG, files, rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="Meal Planner & Grocery Kit",
        title="Meal Planner Printable & Fillable PDF | Weekly Meal Plan, Grocery List by Aisle, Pantry & Freezer Inventory, Recipe Cards, Grocery Budget | Letter + A4",
        tagline="Plan the week in 10 minutes, shop once with a list sorted by aisle, and use what you already have.",
        price="$12 USD", launch="$9 launch week - suggestion",
        upsell="Upsell idea: pair with the Budget & Debt-Free Planner (#01) as a 'Home Money & Meals' bundle for $25.",
        hook="'What's for dinner?' is easier when the answer is already written down. This fillable planner keeps your weekly meals, grocery list, pantry, "
             "freezer, favourite recipes and grocery budget in one tidy PDF - type on screen or print and write.",
        benefits=["Weekly plan with breakfast, lunch, dinner and snacks for 7 days, plus prep-ahead and leftovers boxes.",
                  "Grocery list sorted into 8 aisles with tick boxes and quantity fields - shop in one loop.",
                  "Pantry and freezer inventories so you use what you have first.", "Recipe cards (2 per page), favourite meals by category and a 4-week dinner rotation.",
                  "Grocery budget page to plan and record each shop.", "Fillable on screen, printable, and tablet-friendly."],
        inside=["Fillable PDF, US Letter - 9 pages", "Fillable PDF, A4 - 9 pages", "README.pdf"],
        formats=["Adobe Acrobat Reader (free), Mac Preview, Edge, Chrome", "GoodNotes, Notability, Xodo on iPad/Android", "Any printer (Letter or A4)"],
        notes=["Instant digital download.", "Undated - use it every week.", "A planning tool only - not nutrition or diet advice."],
        tags=["meal planner printable", "fillable meal planner", "weekly meal plan", "grocery list printable", "meal planning template", "pantry inventory",
              "freezer inventory", "recipe card template", "family meal planner", "grocery budget", "digital meal planner", "goodnotes meal planner",
              "kitchen organization", "a4 meal planner", "meal prep planner"],
        faq=[("Can I type into it?", "Yes - every box is a fillable field. Use Acrobat Reader, Preview, a browser or a tablet note app."),
             ("Can I print it?", "Yes, as many times as you like for your own household. Letter and A4 are both included."),
             ("Is it dated?", "No, it's undated so you can start any week.")],
        pins=["'Grocery list sorted by aisle (free shopping loop!)' - grocery page", "'How to meal plan in 10 minutes a week'",
              "'4-week dinner rotation = no more what's for dinner'", "'Pantry inventory before you shop saves food' (no money claims)", "'Fillable meal planner on iPad' mockup"],
        hooks=["'I plan dinners for the whole month in 20 minutes - here's the page I use.'", "'Grocery list by aisle so you never walk back for the milk.'",
               "'Freezer inventory: because we found three bags of the same peas.'", "'Sunday reset: plan, list, shop. Done.'"],
        communities=["Pinterest (meal planning is a huge Pinterest topic - 5+ pins a day)", "Reddit r/MealPrepSunday and r/EatCheapAndHealthy (share tips; links only where allowed)",
                     "Facebook groups for busy parents and budget meals", "TikTok #mealplanning #groceryhaul"],
        leadmagnet="Free one-page 'Grocery list by aisle' printable with email capture, then a launch code for the full kit.",
        estimate="Meal planners are high-volume but low-priced ($1-$7 on Etsy). A complete fillable kit at $12 relies on Pinterest traffic and bundles. "
                 "**Estimate**: 15-50 sales/month with steady pinning (~$180-$600/month). Not guaranteed.",
        files=[f"upload/{SLUG}.zip (Letter + A4 fillable PDFs + README.pdf)", "upload/README.pdf"], previews=prev))
