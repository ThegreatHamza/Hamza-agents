"""P06 - The Small Business AI Prompt Vault (PDF + XLSX + CSV + TXT)"""
import re, csv, html
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
                                KeepTogether, NextPageTemplate, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from openpyxl import Workbook
from common import *
from p06_prompts import PROFILE, CATS, FOLLOWUPS

SLUG = "06-ai-prompt-vault-small-business"
ACC = "3E7C6B"
D = pdir(SLUG)
W, H = LETTER
CCOL = ["3E7C6B", "C8693F", "4F7CAC", "6D4C6F", "B5894E", "5E7FA8", "C98B8B", "7E9F8A", "8E6C9C", "4A8F8C"]
NPROMPTS = sum(len(v) for v in CATS.values())


def hl(s, col):
    s = html.escape(s)
    return re.sub(r"\[([^\]]+)\]", lambda m: f'<font color="#{col}"><b>[{m.group(1)}]</b></font>', s)


class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == "cat":
            txt = f.getPlainText(); key = "cat_" + re.sub(r"\W", "_", txt)
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(txt, key, 0, 0)
            self.notify("TOCEntry", (0, txt, self.page, key))


def build_pdf(path):
    register_fonts()
    st = dict(
        body=ParagraphStyle("body", fontName="Body", fontSize=10.5, leading=15, textColor=rl(INK), spaceAfter=6),
        h1=ParagraphStyle("h1", fontName="Head-Bold", fontSize=24, leading=29, textColor=rl(INK), spaceAfter=10),
        h2=ParagraphStyle("h2", fontName="Head-Bold", fontSize=15, leading=19, textColor=rl(ACC), spaceBefore=10, spaceAfter=6),
        cat=ParagraphStyle("cat", fontName="Head-Bold", fontSize=24, leading=29, textColor=rl("FFFFFF")),
        title=ParagraphStyle("title", fontName="Body-Bold", fontSize=11, leading=14, textColor=rl(INK)),
        prompt=ParagraphStyle("prompt", fontName="Body", fontSize=10.3, leading=14.2, textColor=rl(INK)),
        small=ParagraphStyle("small", fontName="Body-Italic", fontSize=9, leading=12, textColor=rl(GREY)),
        code=ParagraphStyle("code", fontName="Body", fontSize=10.3, leading=14.5, textColor=rl(INK)),
    )
    def cover(c, d):
        c.saveState()
        c.setFillColor(rl(INK)); c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(rl(ACC)); c.circle(W * 0.95, H * 0.9, 260, stroke=0, fill=1)
        c.setFillColor(rl(TERRA)); c.circle(W * 0.92, -10, 120, stroke=0, fill=1)
        c.setFillColor(rl("FFFFFF")); c.setFont("Body-Bold", 12); c.drawString(72, H - 120, BRAND.upper())
        c.setFont("Head-Bold", 44); c.drawString(70, H - 230, "The Small Business")
        c.drawString(70, H - 282, "AI Prompt Vault")
        c.setFont("Body", 17); c.setFillColor(rl("E8E2D6"))
        c.drawString(72, H - 330, f"{NPROMPTS} copy-paste prompts for marketing, sales,")
        c.drawString(72, H - 352, "customer service, operations and planning")
        c.setFont("Body-Bold", 12); c.setFillColor(rl(MUSTARD))
        c.drawString(72, H - 400, "Works with ChatGPT  |  Claude  |  Gemini  |  Copilot  |  any AI chat assistant")
        y = 330
        for i, k in enumerate(CATS):
            c.setFillColor(rl(CCOL[i])); c.roundRect(72, y - i * 19, 10, 10, 2, stroke=0, fill=1)
            c.setFillColor(rl("FFFFFF")); c.setFont("Body", 11); c.drawString(92, y - i * 19 + 1, k)
        c.restoreState()
    def page(c, d):
        c.saveState()
        c.setFillColor(rl(ACC)); c.rect(0, H - 8, W, 8, stroke=0, fill=1)
        c.setFont("Body", 8.5); c.setFillColor(rl(GREY))
        c.drawString(0.75 * inch, 0.5 * inch, f"{BRAND}  |  The Small Business AI Prompt Vault")
        c.drawRightString(W - 0.75 * inch, 0.5 * inch, f"Page {d.page}")
        c.restoreState()
    doc = Doc(str(path), pagesize=LETTER, leftMargin=0.8 * inch, rightMargin=0.8 * inch, topMargin=0.8 * inch, bottomMargin=0.8 * inch,
              title="The Small Business AI Prompt Vault", author=BRAND)
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="cover", frames=[fr], onPage=cover), PageTemplate(id="p", frames=[fr], onPage=page)])
    s = [NextPageTemplate("p"), PageBreak()]
    s += [Paragraph("Contents", st["h1"])]
    toc = TableOfContents(); toc.levelStyles = [ParagraphStyle("t0", fontName="Body", fontSize=12, leading=20, textColor=rl(INK))]
    s += [toc, PageBreak()]
    # intro
    s += [mark("Start here: how to get great answers"), Paragraph("Start here: how to get great answers", st["h1"]),
          Paragraph("AI assistants are only as good as what you tell them. Each prompt in this vault is written to give the AI a role, "
                    "the context, a clear task and the format you want back. You fill in the parts in <font color='#C8693F'><b>[BRACKETS]</b></font>.", st["body"]),
          Paragraph("Step 1 - Paste your Business Profile once per chat", st["h2"]),
          Paragraph("Start every new chat with this profile. After that, every prompt in the vault can say 'my business' and the AI already knows "
                    "who you are, who you serve and how you sound. Save your filled-in version in your notes app.", st["body"])]
    t = Table([[Paragraph(hl(PROFILE, TERRA).replace("\n", "<br/>"), st["code"])]], colWidths=[doc.width])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), rl(CREAM)), ("BOX", (0, 0), (-1, -1), 0.8, rl(LINE)),
                           ("LINEBEFORE", (0, 0), (0, -1), 4, rl(ACC)), ("LEFTPADDING", (0, 0), (-1, -1), 12),
                           ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    s += [t, Spacer(1, 8),
          Paragraph("Step 2 - Pick a prompt, fill the brackets, send", st["h2"]),
          Paragraph("Replace every [BRACKET] with your own details. More detail = better answers. If you don't know something, write "
                    "'not sure - ask me' and the AI will ask you.", st["body"]),
          Paragraph("Step 3 - Improve the answer with a follow-up", st["h2"]),
          Paragraph("The first answer is a draft. Use the follow-up prompts on the next page to shorten, sharpen or check it.", st["body"]),
          Paragraph("The 5-part formula behind every prompt", st["h2"])]
    rows = [["Part", "What it does", "Example"], ["Role", "Who the AI should act as", "You are my marketing assistant..."],
            ["Context", "Your business, customer, situation", "Using my business profile..."], ["Task", "The one job to do", "Write 5 subject lines..."],
            ["Format", "How you want the answer", "...in a table with 3 columns"], ["Limits", "Length, tone, what to avoid", "Max 45 characters, no hype"]]
    cs = ParagraphStyle("c", parent=st["body"], fontSize=9.5, leading=12, spaceAfter=0)
    cb = ParagraphStyle("cb", parent=cs, fontName="Body-Bold", textColor=rl("FFFFFF"))
    t = Table([[Paragraph(x, cb if i == 0 else cs) for x in r] for i, r in enumerate(rows)], colWidths=[doc.width * .15, doc.width * .38, doc.width * .47])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), rl(INK)), ("GRID", (0, 0), (-1, -1), 0.4, rl(LINE)),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [rl("FFFFFF"), rl(CREAM)])]))
    s += [t, Spacer(1, 10), Paragraph("Use AI responsibly", st["h2"]),
          Paragraph("AI can sound confident and still be wrong. Always check facts, numbers, prices, legal or tax points before you publish or send. "
                    "Don't paste private customer data or passwords into an AI tool. Prompts in the 'numbers' section are for analysis and learning, "
                    "not financial, legal or tax advice. You are responsible for what you publish.", st["body"]), PageBreak(),
          mark("10 follow-up prompts that fix any answer"), Paragraph("10 follow-up prompts that fix any answer", st["h1"])]
    for i, (tt, pp) in enumerate(FOLLOWUPS):
        s.append(card(f"F{i+1}", tt, pp, ACC, st, doc.width))
    s.append(PageBreak())
    n = 0
    for ci, (cat, items) in enumerate(CATS.items()):
        col = CCOL[ci]
        head = Table([[Paragraph(cat, st["cat"])], [Paragraph(f"Prompts {n+1:03d} - {n+len(items):03d}", ParagraphStyle("x", fontName="Body", fontSize=11, textColor=rl("FFFFFF")))]],
                     colWidths=[doc.width])
        head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), rl(col)), ("LEFTPADDING", (0, 0), (-1, -1), 16),
                                  ("TOPPADDING", (0, 0), (0, 0), 18), ("BOTTOMPADDING", (0, -1), (-1, -1), 16)]))
        # afterFlowable needs the Paragraph itself: add an invisible marker paragraph
        s += [mark(cat), head, Spacer(1, 12)]
        for tt, pp in items:
            n += 1
            s.append(card(f"{n:03d}", tt, pp, col, st, doc.width))
        s.append(PageBreak())
    s += [Paragraph("Your prompt notes", st["h1"]), Paragraph("Write down your favourite prompt numbers and the edits that worked for you.", st["body"])]
    lines = Table([[""] for _ in range(26)], colWidths=[doc.width], rowHeights=[22] * 26)
    lines.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, rl(LINE))]))
    s += [lines, PageBreak(), Paragraph("Licence & disclaimer", st["h1"])]
    for b in LICENSE_BLOCK[1]:
        s.append(Paragraph(b if isinstance(b, str) else "<br/>".join("- " + x for x in b[1]), st["body"]))
    s.append(Paragraph("You may use the prompts and the AI outputs they produce in your own business (including client work you deliver). "
                       "You may not resell or share this prompt collection itself.", st["body"]))
    s.append(Paragraph("No results are guaranteed. AI tools change and can make mistakes - always review outputs. Not legal, financial or tax advice.", st["body"]))
    s.append(Paragraph("Questions? Message The Thinking Shelf through the Payhip shop with your order number.", st["body"]))
    doc.multiBuild(s)


def mark(txt):
    return Paragraph(html.escape(txt), ParagraphStyle("cat", fontName="Body", fontSize=1, leading=1, textColor=rl("FFFFFF")))


def card(num, title, prompt, col, st, width):
    body = [Paragraph(f'<font color="#{col}"><b>#{num}</b></font>&nbsp;&nbsp;{html.escape(title)}', st["title"]), Spacer(1, 4),
            Paragraph(hl(prompt, col), st["prompt"])]
    t = Table([[body]], colWidths=[width])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), rl("FFFFFF")), ("BOX", (0, 0), (-1, -1), 0.6, rl(LINE)),
                           ("LINEBEFORE", (0, 0), (0, -1), 3.5, rl(col)), ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    return KeepTogether([t, Spacer(1, 7)])


def build_library(xlsx, csvp, txt):
    wb = Workbook(); ws = wb.active; ws.title = "Prompt Library"
    sheet_title(ws, "AI Prompt Library", "Filter by category, star your favourites, keep your own notes. Copy a prompt from column D.", ACC, 7)
    header_row(ws, 6, ["#", "Category", "Prompt name", "Prompt (copy this)", "Fill-ins", "Favourite?", "My notes"], ACC)
    widths(ws, {"A": 7, "B": 26, "C": 28, "D": 90, "E": 9, "F": 11, "G": 30})
    rows = []; n = 0
    for cat, items in CATS.items():
        for tt, pp in items:
            n += 1; r = 6 + n; rows.append((f"{n:03d}", cat, tt, pp))
            for c_, v in enumerate((f"{n:03d}", cat, tt, pp), 1):
                cell = ws.cell(row=r, column=c_, value=v); style_calc(cell); cell.alignment = Alignment(wrap_text=True, vertical="top")
            ws.cell(row=r, column=5, value=f'=(LEN(D{r})-LEN(SUBSTITUTE(D{r},"[","")))'); style_calc(ws.cell(row=r, column=5), "0", align="center")
            style_input(ws.cell(row=r, column=6), None, "center"); style_input(ws.cell(row=r, column=7))
            ws.cell(row=r, column=7).alignment = Alignment(wrap_text=True, vertical="top")
            ws.row_dimensions[r].height = 15 * (len(pp) // 95 + 1) + 4
    dv_list(ws, '"Yes,Try next"', f"F7:F{6+n}")
    ws.conditional_formatting.add(f"A7:G{6+n}", FormulaRule(formula=['$F7="Yes"'], fill=fill("FFF1C9")))
    ws.freeze_panes = "D7"; ws.auto_filter.ref = f"A6:G{6+n}"
    print_setup(ws, True, None, "6:6"); protect(ws)
    p = wb.create_sheet("Business Profile")
    sheet_title(p, "Your Business Profile", "Fill this once, copy cell B16 at the start of every AI chat.", ACC, 3)
    widths(p, {"A": 34, "B": 90})
    fields = ["Business name", "What you sell (1 sentence)", "Customers (who, where)", "Main problem you solve", "Price range",
              "What makes you different", "Brand voice", "Words / claims to avoid"]
    for i, f_ in enumerate(fields):
        p.cell(row=6 + i, column=1, value=f_).font = font(10, True); style_input(p.cell(row=6 + i, column=2))
    p.cell(row=15, column=1, value="Your ready-to-paste profile:").font = font(10, True, ACC)
    f = ('="You are my business assistant. Remember this profile for the whole chat: Business: "&B6&" - "&B7&". Customers: "&B8&'
         '". Main problem I solve: "&B9&". Price range: "&B10&". What makes us different: "&B11&". Brand voice: "&B12&". Avoid: "&B13&'
         '". Reply Profile saved and wait for my next request."')
    c = p.cell(row=16, column=2, value=f); style_calc(c, bg=SAND); c.alignment = Alignment(wrap_text=True, vertical="top"); p.row_dimensions[16].height = 90
    print_setup(p, True); protect(p)
    wb.save(xlsx)
    with open(csvp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["Number", "Category", "Prompt name", "Prompt"]); w.writerows(rows)
    # rewrite txt properly
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write("THE SMALL BUSINESS AI PROMPT VAULT - The Thinking Shelf\nPersonal licence - do not resell or share.\n\n")
        fh.write("BUSINESS PROFILE (paste first in every chat)\n" + PROFILE + "\n\n")
        n = 0
        for cat, items in CATS.items():
            fh.write("=" * 70 + f"\n{cat.upper()}\n" + "=" * 70 + "\n\n")
            for tt, pp in items:
                n += 1; fh.write(f"#{n:03d}  {tt}\n{pp}\n\n")
        fh.write("FOLLOW-UP PROMPTS\n")
        for i, (tt, pp) in enumerate(FOLLOWUPS): fh.write(f"F{i+1}  {tt}: {pp}\n")
    return n


if __name__ == "__main__":
    out = D / "work"
    pdf = out / "AI-Prompt-Vault-Small-Business.pdf"; build_pdf(pdf)
    xl = out / "AI-Prompt-Library.xlsx"; cs = out / "AI-Prompt-Library.csv"; tx = out / "AI-Prompt-Vault.txt"
    n = build_library(xl, cs, tx); print("prompts", n, NPROMPTS, recalc(xl))
    sh = {k: render_pages(pdf, [pg], str(out / f"shot-{k}"), 110)[0] for k, pg in {"cover": 1, "toc": 2, "intro": 3, "cat": 5, "cat2": 11}.items()}
    o, _ = sheet_shots(xl, ["AI Prompt Library"], out / "tmp")
    prev = finish_images(D, "The Small Business AI Prompt Vault", f"{NPROMPTS} copy-paste prompts for marketing, sales, customer service, operations and planning.",
                         ["PDF + Sheet + CSV", "ChatGPT · Claude · Gemini"], ACC,
                         [(sh["cover"], f"{NPROMPTS} prompts, 10 categories", "Marketing, social, email, sales, service, SEO, products, ops, hiring, planning", "paper"),
                          (sh["intro"], "Start with your Business Profile", "Paste it once - every prompt then speaks in your voice", "paper"),
                          ((sh["cat"], sh["cat2"]), "Fill the [brackets], copy, done", "Every prompt gives the AI a role, context, task and format", "paper"),
                          (o["AI Prompt Library"], "Searchable prompt library", "Filter by category, star favourites, add notes (Excel / Google Sheets)", "laptop"),
                          (sh["toc"], "Clickable contents", "Jump to any category - plus 10 follow-up prompts that fix any answer", "paper")],
                         [sh["cover"], sh["cat"]], ("paper", "paper"))
    rd = out / "README.pdf"
    guide_pdf(rd, "The Small Business AI Prompt Vault", "Read me first", [
        ("What's in your download", [("table", [["File", "What it is"],
            ["AI-Prompt-Vault-Small-Business.pdf", f"The vault: {NPROMPTS} prompts in 10 categories + 10 follow-up prompts, clickable contents."],
            ["AI-Prompt-Library.xlsx", "The same prompts as a filterable library with favourites, notes and a Business Profile builder."],
            ["AI-Prompt-Library.csv", "Plain CSV - import into Notion, Airtable, Google Sheets or any database."],
            ["AI-Prompt-Vault.txt", "Plain text for quick copy-paste on any device."], ["README.pdf", "This guide."]], [0.42, 0.58])]),
        ("How to use it in 3 steps", [("numbers", [
            "Fill in your <b>Business Profile</b> (page 3 of the PDF, or the 'Business Profile' tab in the spreadsheet) and save it.",
            "Open any AI chat (ChatGPT, Claude, Gemini, Copilot...). Paste your profile first.",
            "Pick a prompt, replace the [BRACKETS] with your details, send. Then use a follow-up prompt to improve the answer."])]),
        ("Import the CSV into Notion", [("numbers", ["In Notion, type /table and create a full-page database.", "Click ... > Merge with CSV (or Import > CSV) and choose AI-Prompt-Library.csv."])]),
        ("Use AI responsibly", ["AI can be wrong. Check facts, numbers, prices and anything legal or financial before you publish. "
                                "Don't paste private customer data or passwords into AI tools. The prompts do not guarantee any business result."]),
        ("Licence", ["Personal/business-use licence: use the prompts and the outputs in your own business, including work you deliver to your clients. "
                     "Do not resell, share or re-publish the prompt collection itself, edited or not."]), support_block()], accent=ACC)
    names = package(D, SLUG, [pdf, xl, cs, tx], rd); print(names, prev)
    write_listing(D / "listing.md", dict(
        short="The Small Business AI Prompt Vault",
        title=f"{NPROMPTS} ChatGPT Prompts for Small Business | AI Prompt Pack for Marketing, Social Media, Email, Sales & Customer Service | PDF + Google Sheets + Notion CSV",
        tagline="Stop staring at a blank AI chat. Fill the brackets, paste, and get useful marketing, sales and admin work done in minutes.",
        price="$19 USD", launch="$14 launch week - suggestion",
        upsell="Bundle with the Social Media Content Kit (#07) as 'AI Marketing Bundle' for $35; in the Mega Bundle.",
        hook=f"You know AI can save you hours - but generic prompts give generic answers. This vault gives you {NPROMPTS} tested-structure prompts written for small "
             "business owners, plus a Business Profile you paste once so every answer sounds like your brand.",
        benefits=["Write posts, emails, product descriptions, proposals and replies in minutes instead of hours.",
                  "Every prompt uses the same proven structure: role, context, task, format and limits.",
                  "Business Profile system: paste once per chat and the AI knows your customers, offer and voice.",
                  "10 follow-up prompts that turn a so-so answer into a great one.",
                  "Searchable library in Excel/Google Sheets with favourites and notes, plus a CSV for Notion or Airtable.",
                  "Honest by design: prompts ask the AI to flag claims you should check."],
        inside=[f"PDF vault: {NPROMPTS} prompts in 10 categories, clickable contents, prompt-writing guide, notes pages",
                "Spreadsheet prompt library (filters, favourites, notes) + Business Profile builder",
                "CSV for Notion / Airtable import and a plain TXT version", "README.pdf"],
        formats=["PDF (any device)", "Excel / Google Sheets / LibreOffice", "CSV (Notion, Airtable)", "Works with ChatGPT, Claude, Gemini, Copilot and other AI chat tools"],
        notes=["Instant digital download.", "AI tools can make mistakes - always review outputs. No business results are guaranteed.",
               "Not affiliated with OpenAI, Anthropic, Google or Microsoft."],
        tags=["chatgpt prompts", "ai prompts for business", "small business prompts", "prompt pack", "chatgpt for marketing", "social media prompts",
              "email marketing prompts", "ai marketing", "etsy seller prompts", "business templates", "claude prompts", "gemini prompts",
              "notion prompt library", "content creation", "ai productivity"],
        faq=[("Which AI tools does it work with?", "Any chat-based assistant: ChatGPT, Claude, Gemini, Copilot and others. Free versions work too."),
             ("Do I need to be technical?", "No. Copy a prompt, replace the [BRACKETS] with your details, paste it into the chat."),
             ("Can I use the outputs for my clients?", "Yes - you can use the prompts and outputs in your own business and client work. You can't resell the prompt collection itself.")],
        pins=["'7 ChatGPT prompts every small business should save' (free sample pin)", "'Write a month of social posts in 20 minutes with AI'",
              "'The Business Profile trick that makes AI sound like you'", "'AI prompts for replying to bad reviews'", "'Before/after: generic AI vs. profile-based prompt'"],
        hooks=["'Stop asking ChatGPT to \"write a post\". Do this instead.' (show the Business Profile then prompt #021)",
               "'I replied to a 1-star review in 30 seconds and it actually sounded human.' (#081)",
               "'3 prompts that wrote my whole product launch.' (#044, #064, #121)",
               "'Your AI answers are bland because you skipped step 1.'"],
        communities=["Reddit r/smallbusiness and r/Entrepreneur (weekly promo threads; share 3 free prompts as value)", "Reddit r/ChatGPT (no direct promo - share tips only)",
                     "Facebook groups for small business owners / Etsy sellers (promo days)", "LinkedIn (great fit: post one prompt per day)",
                     "Pinterest boards: AI for business, marketing tips"],
        leadmagnet="Free mini-pack: Business Profile + 15 prompts (PDF) on Payhip with email capture; email sequence shares 1 prompt/day for 5 days, then the full vault with a code.",
        estimate="Prompt packs sell from $3 to $40 (small-business packs often $9-$30). **Estimate**: 10-40 sales/month with daily LinkedIn/TikTok tips after 2-3 months "
                 "(~$190-$760/month at $19). Fast to sell because the pain is clear and the price is an impulse buy - still not guaranteed.",
        files=[f"upload/{SLUG}.zip (PDF + XLSX + CSV + TXT + README.pdf)", "upload/README.pdf"], previews=prev))
