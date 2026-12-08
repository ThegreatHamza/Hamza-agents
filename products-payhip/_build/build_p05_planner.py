"""P05 - Focus Digital Planner (undated, hyperlinked PDF for GoodNotes / Notability / Xodo)"""
import fitz
from reportlab.pdfgen import canvas
from common import *

SLUG = "05-focus-digital-planner"
ACC = PLUM
D = pdir(SLUG)
W, H = 1024, 768
SB = 84  # sidebar width
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MCOL = ["C98B8B", "D9A441", "7E9F8A", "4F7CAC", "9C7BA0", "C8693F", "6FA3A0", "B5894E", "8E9C5A", "B86B77", "5E7FA8", "7A6C9C"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
THEMES = {
    "Light": dict(bg="F7F3EC", card="FFFFFF", ink="1F3A3D", muted="8A8F8C", line="DED6C8", soft="F1EBE1", acc=PLUM),
    "Dark": dict(bg="1C2022", card="262B2D", ink="EDE6DA", muted="9AA3A0", line="40484A", soft="30373A", acc="C9A7CC"),
}
NBD, NPROJ, NNOTE = 5, 6, 10


class P:
    def __init__(self, path, th):
        register_fonts()
        self.c = canvas.Canvas(str(path), pagesize=(W, H)); self.t = th
        self.c.setTitle("Focus Planner - The Thinking Shelf"); self.c.setAuthor(BRAND)
        self.ctx_month = 0

    # --- primitives ---
    def col(self, k): return rl(self.t[k]) if k in self.t else rl(k)
    def rect(self, x, y, w, h, fillk=None, strokek=None, r=0, lw=0.8):
        c = self.c
        if fillk: c.setFillColor(self.col(fillk))
        if strokek: c.setStrokeColor(self.col(strokek)); c.setLineWidth(lw)
        if r: c.roundRect(x, y, w, h, r, stroke=1 if strokek else 0, fill=1 if fillk else 0)
        else: c.rect(x, y, w, h, stroke=1 if strokek else 0, fill=1 if fillk else 0)
    def text(self, x, y, s, size=11, k="ink", fnt="Body", align="l"):
        c = self.c; c.setFillColor(self.col(k)); c.setFont(fnt, size)
        {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[align](x, y, s)
    def link(self, x, y, w, h, dest):
        self.c.linkAbsolute("", dest, Rect=(x, y, x + w, y + h), Border="[0 0 0]")
    def lines(self, x, y, w, h, step=24, k="line"):
        c = self.c; c.setStrokeColor(self.col(k)); c.setLineWidth(0.6)
        yy = y + h - step
        while yy > y + 2:
            c.line(x, yy, x + w, yy); yy -= step
    def dots(self, x, y, w, h, step=18, k="line"):
        c = self.c; c.setFillColor(self.col(k))
        xx = x + step / 2
        while xx < x + w:
            yy = y + step / 2
            while yy < y + h:
                c.circle(xx, yy, 0.9, stroke=0, fill=1); yy += step
            xx += step
    def box(self, x, y, w, h, title=None, fillk="card", sub=None):
        self.rect(x, y, w, h, fillk, "line", 10)
        if title:
            self.text(x + 14, y + h - 22, title.upper(), 9.5, "acc", "Body-Bold")
            if sub: self.text(x + w - 14, y + h - 22, sub, 8.5, "muted", "Body-Italic", "r")
    def check(self, x, y, s=11):
        self.rect(x, y, s, s, None, "muted", 2.5, 0.8)
    def checklist(self, x, y, w, h, step=26):
        yy = y + h - 44
        while yy > y + 6:
            self.check(x + 14, yy + 3); self.c.setStrokeColor(self.col("line")); self.c.setLineWidth(0.6)
            self.c.line(x + 34, yy, x + w - 14, yy); yy -= step

    # --- page frame ---
    def page(self, dest, title, kicker=None, month=None):
        c = self.c
        self.rect(0, 0, W, H, "bg")
        c.bookmarkPage(dest, fit="Fit")
        self.sidebar(month)
        if title:
            self.text(40, H - 58, title, 30, "ink", "Head-Bold")
            if kicker: self.text(42, H - 80, kicker, 11, "muted", "Body-Italic")
    def end(self): self.c.showPage()

    def sidebar(self, month):
        x0 = W - SB
        self.rect(x0, 0, SB, H, "soft")
        items = [("HOME", "home"), ("YEAR", "year"), ("DUMP", "bd1"), ("HABITS", f"hab{month or 1}"), ("PROJ.", "proj1"), ("NOTES", "note1")]
        y = H - 14; hh = 34
        for lab, dest in items:
            y -= hh
            self.rect(x0 + 6, y + 2, SB - 12, hh - 4, "card", "line", 6, 0.5)
            self.text(x0 + SB / 2, y + 13, lab, 9, "ink", "Body-Bold", "c")
            self.link(x0 + 6, y + 2, SB - 12, hh - 4, dest)
        y -= 8; mh = (y - 12) / 12
        for m in range(12):
            yy = y - (m + 1) * mh
            active = month == m + 1
            self.c.setFillColor(rl(MCOL[m]))
            self.c.roundRect(x0 + (4 if active else 12), yy + 2, SB - (8 if active else 16), mh - 4, 6, stroke=0, fill=1)
            self.text(x0 + SB / 2 + (0 if active else 2), yy + mh / 2 - 4, MONTHS[m][:3].upper(), 10 if active else 9, "FFFFFF", "Body-Bold", "c")
            self.link(x0 + 4, yy + 2, SB - 8, mh - 4, f"m{m+1}")

    def button(self, x, y, w, h, label, dest, fillk="card", tk="ink", size=11):
        self.rect(x, y, w, h, fillk, "line", 8, 0.6)
        self.text(x + w / 2, y + h / 2 - size / 3, label, size, tk, "Body-Bold", "c")
        self.link(x, y, w, h, dest)

    def crumbs(self, items):
        x = 42; y = H - 104
        for i, (lab, dest) in enumerate(items):
            w = self.c.stringWidth(lab, "Body-Bold", 10) + 22
            self.rect(x, y, w, 22, "card", "line", 11, 0.5)
            self.text(x + w / 2, y + 7, lab, 10, "acc", "Body-Bold", "c"); self.link(x, y, w, 22, dest)
            x += w + 8


def build(theme):
    th = dict(THEMES[theme]); pdf = D / "work" / f"Focus-Planner-{theme}.pdf"
    p = P(pdf, th); c = p.c
    CW = W - SB - 80  # content width
    # ---- cover ----
    p.rect(0, 0, W, H, "bg"); c.bookmarkPage("cover", fit="Fit"); p.sidebar(None)
    p.rect(60, 120, CW - 20, H - 240, "card", "line", 18)
    p.text(100, H - 220, BRAND.upper(), 13, "acc", "Body-Bold")
    p.text(98, H - 300, "Focus Planner", 64, "ink", "Head-Bold")
    p.text(100, H - 345, "An undated, brain-friendly digital planner", 20, "muted", "Body-Italic")
    p.text(100, H - 372, "for busy, scattered, full-of-ideas minds.", 20, "muted", "Body-Italic")
    for i, col_ in enumerate(MCOL):
        c.setFillColor(rl(col_)); c.circle(110 + i * 34, 220, 11, stroke=0, fill=1)
    p.button(100, 150, 200, 44, "Open planner  >", "home", "acc", "FFFFFF", 14)
    p.text(CW + 20, 140, "Name ____________________", 12, "muted", "Body", "r")
    p.end()
    # ---- home / index ----
    p.page("home", "Home", "Tap any button or tab. Every page links back here.")
    p.text(42, H - 130, "MONTHS", 10, "acc", "Body-Bold")
    bw = (CW - 5 * 14) / 6
    for m in range(12):
        x = 42 + (m % 6) * (bw + 14); y = H - 210 - (m // 6) * 76
        c.setFillColor(rl(MCOL[m])); c.roundRect(x, y, bw, 62, 10, stroke=0, fill=1)
        p.text(x + bw / 2, y + 26, MONTHS[m], 15, "FFFFFF", "Head-Bold", "c"); p.link(x, y, bw, 62, f"m{m+1}")
    p.text(42, H - 330, "TOOLS", 10, "acc", "Body-Bold")
    tools = [("How to use", "guide"), ("Year goals", "year"), ("Brain dump", "bd1"), ("Habit trackers", "hab1"),
             ("Projects", "proj1"), ("Routines", "routine"), ("Reward menu", "reward"), ("Notes", "note1")]
    bw2 = (CW - 3 * 14) / 4
    for i, (lab, dest) in enumerate(tools):
        x = 42 + (i % 4) * (bw2 + 14); y = H - 400 - (i // 4) * 66
        p.button(x, y, bw2, 52, lab, dest, "card", "ink", 14)
    p.box(42, 60, CW, 160, "Right now, I'm focusing on")
    p.lines(56, 70, CW - 28, 110, 28)
    p.end()
    # ---- guide ----
    p.page("guide", "How to use this planner", "Two minutes now saves you twenty later.")
    tips = [("Import", "GoodNotes: tap + > Import > choose the PDF. Notability: Import > Files. Xodo / Samsung Notes / Noteshelf also work. "
                       "Keep it as ONE document so the links keep working."),
            ("Navigate", "Tabs on the right go to Home, Year goals, Brain dump, Habits, Projects, Notes and each month. "
                         "Tap the coloured buttons and labels inside pages. In GoodNotes, use Read-only mode (or the hand tool) when tapping links."),
            ("Undated", "Start any month, any year. Write the dates in the small date boxes. Each month has 5 weeks and 7 daily pages per week."),
            ("Daily flow", "1. Brain dump everything.  2. Pick only 3 must-dos.  3. Block time.  4. Note one win.  Small, done > big, perfect."),
            ("Weekly reset", "Once a week: look back, clear the brain dump, choose 3 priorities, plan the days you have energy for."),
            ("Duplicate pages", "Need more brain-dump or notes pages? In GoodNotes: page thumbnail > Duplicate. Links on duplicated pages still work."),
            ("Note", "This planner is a productivity and organisation tool. It is not a medical, therapeutic or diagnostic product.")]
    y = H - 130
    for t_, body in tips:
        p.text(42, y, t_.upper(), 10, "acc", "Body-Bold")
        words = body.split(); line = ""; yy = y
        for w_ in words:
            if c.stringWidth(line + " " + w_, "Body", 12) > CW - 150:
                p.text(180, yy + 18 - 18, line.strip(), 12, "ink"); yy -= 17; line = w_
            else: line += " " + w_
        p.text(180, yy, line.strip(), 12, "ink")
        y = yy - 30
    p.end()
    # ---- year goals ----
    p.page("year", "Year goals", "Big picture first. Keep it to what really matters.")
    bw = (CW - 2 * 14) / 3; bh = (H - 160 - 3 * 12) / 4
    for m in range(12):
        x = 42 + (m % 3) * (bw + 14); y = H - 130 - (m // 3 + 1) * (bh + 12) + 12
        p.box(x, y, bw, bh, MONTHS[m]); p.link(x, y + bh - 30, bw, 30, f"m{m+1}")
        c.setFillColor(rl(MCOL[m])); c.circle(x + bw - 20, y + bh - 18, 5, stroke=0, fill=1)
        p.lines(x + 14, y + 8, bw - 28, bh - 40, 22)
    p.end()
    # ---- brain dump ----
    for i in range(NBD):
        p.page(f"bd{i+1}", "Brain dump", f"Page {i+1} of {NBD}  -  get it out of your head, sort it later.")
        nav = [(f"{k+1}", f"bd{k+1}") for k in range(NBD)]
        for k, (lab, dest) in enumerate(nav):
            p.button(CW - 5 * 40 + k * 40 + 40, H - 76, 32, 26, lab, dest, "acc" if k == i else "card", "FFFFFF" if k == i else "ink", 11)
        p.box(42, 60, CW * 0.64, H - 160, "Everything on my mind"); p.dots(52, 70, CW * 0.64 - 20, H - 200, 20)
        x2 = 42 + CW * 0.64 + 16; w2 = CW * 0.36 - 16
        for j, (t_, h_) in enumerate([("Do today", 0.34), ("Schedule", 0.33), ("Let go / someday", 0.33)]):
            hh = (H - 160 - 24) * h_
            yy = H - 100 - sum((H - 160 - 24) * q for q in [0.34, 0.33, 0.33][:j + 1]) - 12 * j
            p.box(x2, yy, w2, hh, t_); p.checklist(x2, yy, w2, hh, 24)
        p.end()
    # ---- habit trackers ----
    for m in range(12):
        p.page(f"hab{m+1}", f"Habits  -  {MONTHS[m]}", "Track up to 10 habits. Colour a square, no streak pressure.", m + 1)
        p.crumbs([(f"< {MONTHS[m]}", f"m{m+1}")])
        gx, gy = 42, 80; lw_ = 190; cw_ = (CW - lw_) / 31; rh = 44
        for d in range(31):
            p.text(gx + lw_ + d * cw_ + cw_ / 2, gy + 10 * rh + 12, str(d + 1), 9, "muted", "Body-Bold", "c")
        for h_ in range(10):
            y = gy + (9 - h_) * rh
            p.rect(gx, y + 4, lw_ - 10, rh - 8, "card", "line", 6, 0.5)
            for d in range(31):
                p.rect(gx + lw_ + d * cw_ + 1.5, y + 10, cw_ - 3, rh - 20, None, "line", 3, 0.6)
        p.end()
    # ---- projects ----
    for i in range(NPROJ):
        p.page(f"proj{i+1}", f"Project {i+1}", "Break it into tiny next steps. The next step is always small.")
        for k in range(NPROJ):
            p.button(CW - 6 * 40 + k * 40 + 40, H - 76, 32, 26, str(k + 1), f"proj{k+1}", "acc" if k == i else "card", "FFFFFF" if k == i else "ink", 11)
        p.box(42, H - 190, CW * 0.6, 80, "Project / goal"); p.box(42 + CW * 0.6 + 14, H - 190, CW * 0.4 - 14, 80, "Deadline / why it matters")
        p.box(42, 60, CW * 0.6, H - 264, "Next steps"); p.checklist(42, 60, CW * 0.6, H - 264, 28)
        p.box(42 + CW * 0.6 + 14, 60 + (H - 264) / 2 + 7, CW * 0.4 - 14, (H - 264) / 2 - 7, "Resources / people"); p.lines(56 + CW * 0.6 + 14, 70 + (H - 264) / 2, CW * 0.4 - 42, (H - 264) / 2 - 50, 24)
        p.box(42 + CW * 0.6 + 14, 60, CW * 0.4 - 14, (H - 264) / 2 - 7, "Done!"); p.lines(56 + CW * 0.6 + 14, 66, CW * 0.4 - 42, (H - 264) / 2 - 50, 24)
        p.end()
    # ---- routines ----
    p.page("routine", "Routines", "Small, repeatable steps. Tick what you did - not what you didn't.")
    for j, t_ in enumerate(["Morning", "Evening", "Weekly reset"]):
        x = 42 + j * (CW / 3 + 2); w_ = CW / 3 - 10
        p.box(x, 60, w_, H - 160, t_); p.checklist(x, 60, w_, H - 160, 30)
    p.end()
    # ---- reward menu ----
    p.page("reward", "Reward menu", "Plan your rewards before you need them.")
    for j, (t_, s_) in enumerate([("Quick (5 min)", "a song, a stretch, a snack"), ("Medium (30 min)", "a walk, an episode, a call"),
                                  ("Big (half day+)", "a trip, a treat, a day off"), ("Free & easy", "costs nothing, always available")]):
        x = 42 + (j % 2) * (CW / 2 + 7); y = 60 + (1 - j // 2) * ((H - 160) / 2 + 7)
        p.box(x, y, CW / 2 - 7, (H - 160) / 2 - 7, t_, sub=s_); p.checklist(x, y, CW / 2 - 7, (H - 160) / 2 - 7, 28)
    p.end()
    # ---- notes ----
    for i in range(NNOTE):
        p.page(f"note{i+1}", "Notes", f"Page {i+1} of {NNOTE}")
        for k in range(NNOTE):
            p.button(CW - 10 * 36 + k * 36 + 40, H - 76, 30, 26, str(k + 1), f"note{k+1}", "acc" if k == i else "card", "FFFFFF" if k == i else "ink", 10)
        p.box(42, 60, CW, H - 160)
        if i % 2 == 0: p.dots(52, 70, CW - 20, H - 180, 20)
        else: p.lines(56, 70, CW - 28, H - 190, 28)
        p.end()
    # ---- months ----
    for m in range(12):
        mc = MCOL[m]
        th["acc"] = mc if theme == "Light" else mc
        p.page(f"m{m+1}", MONTHS[m], "Undated - write the dates in the small boxes.", m + 1)
        p.rect(40, H - 92, 120, 4, mc)
        # week buttons + tools
        for w_ in range(5):
            p.button(42 + w_ * 96, H - 132, 88, 30, f"Week {w_+1}", f"w{m+1}_{w_+1}", "card", "ink", 11)
        p.button(42 + 5 * 96, H - 132, 88, 30, "Habits", f"hab{m+1}", "card", "ink", 11)
        p.button(42 + 6 * 96, H - 132, 110, 30, "Month review", f"rev{m+1}", mc, "FFFFFF", 11)
        # calendar grid (undated)
        gx, gy, gw, gh = 42, 60, CW * 0.68, H - 210
        cw_ = gw / 7; ch_ = (gh - 24) / 6
        for d in range(7):
            p.text(gx + d * cw_ + cw_ / 2, gy + gh - 16, DAYS[d][:3].upper(), 9, "muted", "Body-Bold", "c")
        for row in range(6):
            for d in range(7):
                x = gx + d * cw_; y = gy + (5 - row) * ch_
                p.rect(x + 2, y + 2, cw_ - 4, ch_ - 4, "card", "line", 6, 0.5)
                p.rect(x + 7, y + ch_ - 22, 18, 14, None, "line", 3, 0.5)
        x2 = gx + gw + 14; w2 = CW - gw - 14
        p.box(x2, gy + gh / 2 + 6, w2, gh / 2 - 6, "Monthly focus"); p.checklist(x2, gy + gh / 2 + 6, w2, gh / 2 - 6, 26)
        p.box(x2, gy, w2, gh / 2 - 6, "Don't forget"); p.lines(x2 + 14, gy + 6, w2 - 28, gh / 2 - 44, 24)
        p.end()
        for w_ in range(5):
            p.page(f"w{m+1}_{w_+1}", f"{MONTHS[m]}  -  Week {w_+1}", None, m + 1)
            p.text(42 + c.stringWidth(f"{MONTHS[m]}  -  Week {w_+1}", "Head-Bold", 30) + 16, H - 58, "week of  ____ / ____", 13, "muted", "Body")
            p.crumbs([(f"< {MONTHS[m]}", f"m{m+1}")] + [(f"W{k+1}", f"w{m+1}_{k+1}") for k in range(5)])
            p.rect(40, H - 92 + 4, 0, 0, None)
            top = H - 118
            p.box(42, top - 110, CW * 0.5 - 7, 110, "Top 3 this week"); p.checklist(42, top - 110, CW * 0.5 - 7, 110, 24)
            p.box(42 + CW * 0.5 + 7, top - 110, CW * 0.25 - 14, 110, "Not doing"); p.lines(56 + CW * 0.5 + 7, top - 104, CW * 0.25 - 42, 68, 20)
            p.box(42 + CW * 0.75, top - 110, CW * 0.25, 110, "Energy plan"); p.lines(56 + CW * 0.75, top - 104, CW * 0.25 - 28, 68, 20)
            dw = (CW - 6 * 8) / 7; dh = top - 122 - 60
            for d in range(7):
                x = 42 + d * (dw + 8)
                p.rect(x, 60, dw, dh, "card", "line", 8, 0.6)
                c.setFillColor(rl(mc)); c.roundRect(x, 60 + dh - 30, dw, 30, 8, stroke=0, fill=1)
                c.rect(x, 60 + dh - 30, dw, 10, stroke=0, fill=1)
                p.text(x + dw / 2, 60 + dh - 20, DAYS[d][:3].upper() + "  >", 10, "FFFFFF", "Body-Bold", "c")
                p.link(x, 60 + dh - 30, dw, 30, f"d{m+1}_{w_+1}_{d+1}")
                p.checklist(x - 6, 60, dw + 6, dh - 4, 26)
            p.end()
            for d in range(7):
                p.page(f"d{m+1}_{w_+1}_{d+1}", DAYS[d], None, m + 1)
                p.text(42 + c.stringWidth(DAYS[d], "Head-Bold", 30) + 16, H - 58, "____ / ____", 14, "muted", "Body")
                p.crumbs([(f"< Week {w_+1}", f"w{m+1}_{w_+1}")] + [(DAYS[k][:2], f"d{m+1}_{w_+1}_{k+1}") for k in range(7)])
                top = H - 118
                # left column
                lw2 = CW * 0.42
                p.box(42, top - 128, lw2, 128, "Only 3 must-dos"); p.checklist(42, top - 128, lw2, 128, 30)
                p.box(42, top - 128 - 14 - 200, lw2, 200, "Brain dump"); p.dots(52, top - 128 - 14 - 200 + 8, lw2 - 20, 160, 18)
                yb = 60; hb = top - 128 - 14 - 200 - 14 - 60
                p.box(42, yb, lw2 / 2 - 6, hb, "Energy & mood")
                sw = (lw2 / 2 - 40) / 5
                for e in range(5):
                    p.rect(56 + e * (sw + 2), yb + hb - 74, sw - 2, 22, None, "line", 4, 0.7)
                    c.setStrokeColor(p.col("line")); c.setLineWidth(0.7); c.circle(56 + e * (sw + 2) + sw / 2 - 1, yb + 48, 9, stroke=1, fill=0)
                p.text(56, yb + hb - 88, "energy: low", 8, "muted"); p.text(42 + lw2 / 2 - 20, yb + hb - 88, "high", 8, "muted", "Body", "r")
                p.text(56, yb + 22, "mood: low", 8, "muted"); p.text(42 + lw2 / 2 - 20, yb + 22, "great", 8, "muted", "Body", "r")
                p.box(42 + lw2 / 2 + 6, yb, lw2 / 2 - 6, hb, "One small win"); p.lines(56 + lw2 / 2 + 6, yb + 6, lw2 / 2 - 34, hb - 40, 20)
                # schedule
                x2 = 42 + lw2 + 14; w2 = CW - lw2 - 14
                p.box(x2, 60, w2, top - 60, "Time blocks")
                hours = list(range(6, 23)); rh = (top - 60 - 40) / len(hours)
                for k, hr in enumerate(hours):
                    y = top - 36 - (k + 1) * rh
                    lab = f"{(hr - 1) % 12 + 1} {'am' if hr < 12 else 'pm'}"
                    p.text(x2 + 14, y + rh / 2 - 3, lab, 9, "muted", "Body-Bold")
                    c.setStrokeColor(p.col("line")); c.setLineWidth(0.5); c.line(x2 + 60, y, x2 + w2 - 14, y)
                p.end()
        p.page(f"rev{m+1}", f"{MONTHS[m]} review", "Look back kindly. Keep what worked.", m + 1)
        p.crumbs([(f"< {MONTHS[m]}", f"m{m+1}")])
        bw = (CW - 14) / 2; bh = (H - 180 - 14) / 2
        for j, t_ in enumerate(["Wins (big and small)", "What drained me", "What helped", "Carry into next month"]):
            x = 42 + (j % 2) * (bw + 14); y = 60 + (1 - j // 2) * (bh + 14)
            p.box(x, y, bw, bh, t_); p.lines(x + 14, y + 8, bw - 28, bh - 44, 26)
        p.end()
        th["acc"] = THEMES[theme]["acc"]
    c.save()
    # ---- convert named destinations to explicit page links (best compatibility) ----
    doc = fitz.open(pdf); bad = 0; total = 0
    for pg in doc:
        links = pg.get_links()
        for ln in links:
            pg.delete_link(ln)
        for ln in links:
            total += 1
            tgt = ln.get("page", -1)
            if (tgt is None or tgt < 0) and ln.get("nameddest"):
                tgt = doc.resolve_names().get(ln["nameddest"], {}).get("page", -1) if hasattr(doc, "resolve_names") else -1
            if tgt is None or tgt < 0:
                bad += 1; continue
            pg.insert_link({"kind": fitz.LINK_GOTO, "page": tgt, "from": ln["from"], "to": fitz.Point(0, 0)})
    out = D / "work" / f"Focus-Planner-{theme}-linked.pdf"
    doc.save(out, garbage=3, deflate=True); n = doc.page_count; doc.close()
    return out, n, total, bad


if __name__ == "__main__":
    out = D / "work"; finals = []
    for t in THEMES:
        res = build(t); print(t, res)
        assert res[3] == 0, "broken links"
        f = out / f"Focus-Planner-{t}-Undated.pdf"; shutil.move(res[0], f); finals.append(f)
        (out / f"Focus-Planner-{t}.pdf").unlink()
    L_, Dk = finals
    shots = {}
    for nm, (f, pg) in {"home": (L_, 2), "month": (L_, 40), "week": (L_, 41), "day": (L_, 46), "darkday": (Dk, 46), "darkhome": (Dk, 2),
                        "habit": (L_, 10), "dump": (L_, 4)}.items():
        shots[nm] = render_pages(f, [pg], str(out / f"shot-{nm}"), 110)[0]
    prev = finish_images(D, "Focus Digital Planner", "Undated, hyperlinked planner for GoodNotes & Notability: brain dump, 3 must-dos, time blocks and gentle habit tracking.",
                         ["543 linked pages", "Light + Dark", "Undated"], ACC,
                         [(shots["home"], "Tap to navigate", "Every month, week and day is one tap away", "tablet"),
                          (shots["month"], "Undated monthly pages", "Start any month - write your own dates", "tablet"),
                          (shots["week"], "Weekly reset", "Top 3, not-doing list, energy plan, 7 linked days", "tablet"),
                          (shots["day"], "Daily focus page", "Only 3 must-dos, brain dump, time blocks, energy & mood, one small win", "tablet"),
                          (shots["darkday"], "Dark mode included", "Easy on the eyes at night - same links, same pages", "tablet")],
                         [shots["day"], shots["home"]], ("tablet", "tablet"))
    rd = out / "README.pdf"
    guide_pdf(rd, "Focus Digital Planner", "How to install and use your planner", [
        ("What's in your download", [("table", [["File", "What it is"],
            ["Focus-Planner-Light-Undated.pdf", "Light theme, 543 hyperlinked pages."],
            ["Focus-Planner-Dark-Undated.pdf", "Dark theme, same pages and links."],
            ["README.pdf", "This guide."]], [0.45, 0.55])]),
        ("Install on your tablet (2 minutes)", [
            ("h3", "GoodNotes 5 / 6 (iPad)"), ("numbers", ["Download the zip on your iPad and tap it to unzip (Files app).",
                "Open GoodNotes > + New > Import > choose Focus-Planner-Light-Undated.pdf (or Dark).", "Import as a new document."]),
            ("h3", "Notability (iPad)"), ("numbers", ["Open Notability > Import > Files > choose the PDF."]),
            ("h3", "Android / Windows tablets"), ("bullets", ["Use Xodo, Noteshelf, Samsung Notes or Penly - any PDF annotation app that supports hyperlinks."]),
            ("note", "Links work when you tap with your finger in read mode. In GoodNotes switch to Read-only mode (top-right) or use the hand/lasso tool, then tap a tab.")]),
        ("How it's organised", [("bullets", [
            "<b>Side tabs on every page</b>: Home, Year goals, Brain dump, Habits, Projects, Notes and the 12 months.",
            "<b>Month page</b>: undated calendar grid, monthly focus, buttons to its 5 weeks, habit tracker and month review.",
            "<b>Week page</b>: top 3, not-doing list, energy plan and 7 day columns - tap a day header to open that day.",
            "<b>Day page</b>: only 3 must-dos, brain dump, time blocks 6 am - 10 pm, energy & mood, one small win.",
            "<b>Tools</b>: 5 brain-dump pages, 12 habit trackers (10 habits x 31 days), 6 project planners, routines, reward menu, 10 notes pages."])]),
        ("A simple way to use it", [("numbers", [
            "Morning (3 min): empty your head on the day's Brain dump. Choose only 3 must-dos.",
            "Block time for the must-dos. Leave gaps - things take longer than we think.",
            "Evening (1 min): write one small win. Tick what you did, not what you didn't.",
            "Once a week: do the Weekly reset and move unfinished tasks forward."])]),
        ("Good to know", [("bullets", ["Undated: start in any month of any year.", "Need more pages? Duplicate any page in your app.",
                                       "This planner is a productivity and organisation tool. It is not a medical, therapeutic or diagnostic product."])]),
        LICENSE_BLOCK, support_block()], accent=ACC)
    names = package(D, SLUG, finals, rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="Focus Digital Planner",
        title="ADHD-Friendly Digital Planner, Undated | GoodNotes & Notability Hyperlinked Planner | Brain Dump, Time Blocking, Habit Tracker | Light + Dark",
        tagline="A calm, undated digital planner for busy minds: dump it, pick 3, block time, celebrate one win.",
        price="$17 USD", launch="$12 launch week - suggestion",
        upsell="Upsell: Student Study Planner (#10) for $9 more; part of the Mega Bundle.",
        hook="Most planners give you a hundred boxes to fill - and then you stop using them. Focus Planner keeps each day to what matters: "
             "a brain dump, only 3 must-dos, simple time blocks and one small win. Undated, fully hyperlinked, in light and dark themes.",
        benefits=["Designed to reduce overwhelm: fewer boxes, clear next steps, no streak pressure.",
                  "Undated - start any day, any month, any year. Nothing wasted if you skip a week.",
                  "543 pages, all hyperlinked: side tabs, month > week > day navigation and back.",
                  "Weekly reset, monthly review, 12 habit trackers, 6 project planners, routines and a reward menu.",
                  "Light and dark themes included.",
                  "Works in GoodNotes, Notability, Noteshelf, Xodo, Samsung Notes and other PDF apps."],
        inside=["Focus-Planner-Light-Undated.pdf (543 linked pages)", "Focus-Planner-Dark-Undated.pdf (543 linked pages)",
                "12 months x (monthly page + 5 weekly pages + 35 daily pages + review)", "5 brain-dump pages, 12 habit trackers, 6 project pages, routines, reward menu, 10 notes pages",
                "README.pdf install guide"],
        formats=["PDF (landscape 1024 x 768, optimised for iPad and Android tablets)", "GoodNotes 5/6, Notability, Noteshelf, Xodo, Samsung Notes, PDF Expert",
                 "Can also be printed, but it is designed for tablets"],
        notes=["Digital download - no physical item.", "Productivity tool only - not a medical, therapeutic or diagnostic product.",
               "Hyperlinks work in apps that support PDF links (most popular note apps do)."],
        tags=["adhd planner", "digital planner", "goodnotes planner", "undated digital planner", "notability planner", "ipad planner",
              "hyperlinked planner", "brain dump", "time blocking planner", "habit tracker", "dark mode planner", "productivity planner",
              "focus planner", "android planner", "daily planner digital"],
        faq=[("Is it dated?", "No. It is undated: write the dates in the small boxes and start any time."),
             ("Will the links work in my app?", "Yes in GoodNotes, Notability, Noteshelf, Xodo, Samsung Notes and most PDF apps. In GoodNotes use Read-only mode to tap links."),
             ("Is this a medical product?", "No. It is a planner designed to be simple and low-pressure. It does not diagnose or treat anything.")],
        pins=["'The only 3 boxes I fill every day' - daily page on iPad", "'Brain dump > pick 3 > time block: my planning routine'",
              "'Dark mode digital planner for night owls'", "'Undated = no guilt when you skip a week'", "'How to set up a digital planner in GoodNotes (2 min)'"],
        hooks=["'If big planners overwhelm you, try this: only 3 must-dos a day.' (screen-record writing on the daily page)",
               "'I skipped two weeks and nothing was wasted - because it's undated.'",
               "'Tap January > Week 2 > Thursday. Three taps. That's the whole planner.' (show links)",
               "'Dark mode planner at 11 pm hits different.'"],
        communities=["Reddit r/digitalplanner and r/GoodNotes (follow rules; show your setup)", "Reddit r/ADHD does NOT allow promotion - do not post there",
                     "Facebook digital-planner groups (promo threads)", "Pinterest boards: digital planning, iPad productivity, study with me",
                     "TikTok #digitalplanner #goodnotes #ipadplanner"],
        leadmagnet="Free 1-week sample (Home + 1 week + 7 days, links working) as a Payhip free download with email capture; follow-up email with launch code.",
        estimate="Digital planners are a very large, competitive niche (many listings at $3-$15, some higher). **Estimate**: 10-40 sales/month after 2-3 months of "
                 "daily TikTok/Pinterest content (~$170-$680/month at $17). Not guaranteed - depends on content volume.",
        files=[f"upload/{SLUG}.zip (Light + Dark PDFs + README.pdf)", "upload/README.pdf"], previews=prev))
