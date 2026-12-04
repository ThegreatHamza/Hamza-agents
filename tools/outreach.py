#!/usr/bin/env python3
"""Build Hamza's one-tap outreach page from proposal drafts.

Usage:  python3 tools/outreach.py revenue/outbox/2026-12-03 [more folders...]
Writes: <first folder>/SEND.md  (tap-to-send WhatsApp links + email batch list)

Each proposal-*.md may start with a front-matter block (preferred):
    ---
    lead: VOGUE Djibouti
    whatsapp: +253 77 37 33 75        # mobile number(s), comma-separated
    email: contact@example.dj
    email_subject: Proposition de site web pour VOGUE
    demo: https://...
    ---
and must contain a "## Message" section whose blockquote (> lines) is the text to send.
Without front matter, phones/emails are detected from the "Contact" table rows.
"""
import re, sys, urllib.parse, pathlib, datetime

MOBILE = re.compile(r"^(77|78)\d{6}$")          # Djibouti mobile numbers (WhatsApp)

def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.split("#")[0].strip()
    return fm, text[m.end():]

def message(body):
    sec = re.search(r"^## Message[^\n]*\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    if not sec:
        return ""
    lines = [l[1:].lstrip() if l.startswith(">") else None for l in sec.group(1).splitlines()]
    out, started = [], False
    for l in lines:
        if l is None:
            if started:
                break
            continue
        started = True
        out.append(l)
    return "\n".join(out).strip()

def numbers(s):
    found = []
    for raw in re.findall(r"\+?253[\s\d]{8,12}|\b(?:77|78|21)[\s\d]{6,9}", s):
        d = re.sub(r"\D", "", raw)
        d = d[3:] if d.startswith("253") else d
        if len(d) == 8 and d not in found:
            found.append(d)
    return found

def emails(s):
    return sorted(set(e for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", s)
                      if not e.endswith(("example.com", "example.dj"))))

def main(folders):
    rows, mail = [], []
    for folder in folders:
        for p in sorted(pathlib.Path(folder).glob("proposal-*.md")):
            text = p.read_text(encoding="utf-8")
            fm, body = front_matter(text)
            lead = fm.get("lead") or (re.sub(r"^#\s*(Proposition\s*[–-]\s*)?", "", body.splitlines()[0]).strip() if body else p.stem)
            msg = message(body)
            contact_rows = "\n".join(l for l in body.splitlines()
                                     if re.match(r"\|\s*(Contact|Téléphone|T[ée]l)", l, re.I))
            phones = numbers(fm.get("whatsapp", "")) or numbers(contact_rows)
            mails = emails(fm.get("email", "")) or emails(contact_rows)
            mobiles = [n for n in phones if MOBILE.match(n)]
            landlines = [n for n in phones if not MOBILE.match(n)]
            rows.append((lead, p, msg, mobiles, landlines, mails, fm.get("email_subject", "")))
            if mails and msg:
                mail.append((lead, mails[0], fm.get("email_subject") or f"Proposition – {lead}", p))

    out = pathlib.Path(folders[0]) / "SEND.md"
    w = [f"# 📲 À envoyer – {datetime.date.today():%d/%m/%Y}", "",
         "Tap a green link → WhatsApp opens with the message ready → press Send.", ""]
    for i, (lead, p, msg, mob, land, mails, _) in enumerate(rows, 1):
        w.append(f"## {i}. {lead}")
        if not msg:
            w.append("⚠️ No message found in the draft – check the file.")
        for n in mob:
            url = "https://wa.me/253" + n + "?text=" + urllib.parse.quote(msg)
            w.append(f"- 🟢 [**Send on WhatsApp → {n[:2]} {n[2:4]} {n[4:6]} {n[6:]}**]({url})")
        for n in land:
            w.append(f"- ☎️ Landline (no WhatsApp): [call {n[:2]} {n[2:4]} {n[4:6]} {n[6:]}](tel:+253{n})")
        for m in mails:
            w.append(f"- ✉️ Email: {m} – sent by Claude after your approval")
        if not (mob or land or mails):
            w.append("- ❓ No contact found – find their number/page, then use the message in the draft.")
        w.append(f"- Draft: `{p}`")
        w.append("")
    if mail:
        w += ["## ✉️ Email batch (sent together after you reply “approved”)", "",
              "| # | Lead | To | Subject |", "|---|---|---|---|"]
        for i, (lead, to, subj, _) in enumerate(mail, 1):
            w.append(f"| {i} | {lead} | {to} | {subj} |")
        w.append("")
    out.write_text("\n".join(w), encoding="utf-8")
    print(out)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
