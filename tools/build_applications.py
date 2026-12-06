#!/usr/bin/env python3
"""Build Hamza's one-click approval page for a batch of job applications.

Usage:
    python3 tools/build_applications.py revenue/outbox/2026-12-04/candidatures/batch.json

batch.json is written by the job-applicant-engineer or job-applicant-tech agent. Format:
{
  "date": "2026-12-04",
  "track": "engineer" | "tech",             # which portfolio and CV to link (default "engineer")
  "scope": "Djibouti",
  "items": [
    {
      "id": 1,
      "organisation": "Company or organisation",
      "position": "Job title",
      "location": "Djibouti-ville",
      "deadline": "2026-12-20",            # or "" if none published
      "source_url": "https://...",          # where the offer was found
      "channel": "whatsapp" | "email" | "portal",
      "phone": "+253 77 00 00 00",          # whatsapp only (number published in the offer)
      "email": "rh@example.dj",             # email only
      "subject": "Candidature : ...",        # email only
      "apply_url": "https://...",           # portal only (online form)
      "language": "fr" | "en" | "ar",
      "cv": "FR" | "EN",                    # language of the CV for this track
      "message": "Full message text (WhatsApp text or email body)",
      "gmail_draft_url": "https://mail.google.com/...",  # email only, if a Gmail draft was created
      "fit": "One line: why Hamza fits"
    }
  ]
}

Outputs, next to batch.json:
  APPROVE.md   - readable on GitHub from a phone, every link clickable
  approve.html - same thing as a page with big one-tap buttons
"""
import html
import json
import re
import sys
import urllib.parse
from pathlib import Path

TRACKS = {
    # Civil engineering: repo ThegreatHamza/MyCivilPortfolio
    "engineer": {
        "portfolio": "https://ingenieurhamza.vercel.app",
        "cv": {"FR": "https://ingenieurhamza.vercel.app/cv/Hamza-Mohamed-Mahamoud-CV-FR.pdf",
               "EN": "https://ingenieurhamza.vercel.app/cv/Hamza-Mohamed-Mahamoud-CV-EN.pdf"},
    },
    # Web development, AI agents, automation: repo ThegreatHamza/portfo
    "tech": {
        "portfolio": "https://hamza-mahamoud.vercel.app",
        "cv": {"FR": "https://hamza-mahamoud.vercel.app/cv/Hamza-Mohamed-Mahamoud-CV-Dev-FR.pdf",
               "EN": "https://hamza-mahamoud.vercel.app/cv/Hamza-Mohamed-Mahamoud-CV-Dev-EN.pdf"},
    },
}


def wa_digits(phone: str) -> str:
    d = re.sub(r"\D", "", phone or "")
    if d.startswith("00"):
        d = d[2:]
    if len(d) == 8 and d.startswith("77"):  # local Djibouti mobile without country code
        d = "253" + d
    return d


def wa_link(phone: str, text: str) -> str:
    return f"https://wa.me/{wa_digits(phone)}?text={urllib.parse.quote(text, safe='')}"


def mailto_link(to: str, subject: str, body: str) -> str:
    q = urllib.parse.urlencode({"subject": subject, "body": body}, quote_via=urllib.parse.quote)
    return f"mailto:{to}?{q}"


def action(it):
    ch = it["channel"]
    if ch == "whatsapp":
        if not wa_digits(it.get("phone", "")):
            raise ValueError(f"item {it['id']}: whatsapp without phone")
        return "Send on WhatsApp", wa_link(it["phone"], it["message"])
    if ch == "email":
        if it.get("gmail_draft_url"):
            return "Open Gmail draft (CV attached)", it["gmail_draft_url"]
        return "Open email (attach CV)", mailto_link(it["email"], it.get("subject", ""), it["message"])
    if ch == "portal":
        return "Open application form", it["apply_url"]
    raise ValueError(f"item {it['id']}: unknown channel {ch}")


def main(path):
    p = Path(path)
    batch = json.loads(p.read_text(encoding="utf-8"))
    items = batch["items"]
    track = batch.get("track", "engineer")
    if track not in TRACKS:
        sys.exit(f"unknown track {track!r}: use 'engineer' or 'tech'")
    PORTFOLIO, CV_URL = TRACKS[track]["portfolio"], TRACKS[track]["cv"]
    for it in items:
        it["_label"], it["_href"] = action(it)
        it["_cv"] = CV_URL[it.get("cv", "FR")]
        for bad in ("[", "<", "TODO", "XXX"):
            if bad in it["message"]:
                print(f"warning: item {it['id']} message contains {bad!r}: check for a placeholder")
        if it["channel"] == "whatsapp" and len(it["message"]) > 1200:
            print(f"warning: item {it['id']} WhatsApp message is long ({len(it['message'])} chars)")

    # ---- Markdown
    md = [f"# Job applications to approve — {batch['date']}", "",
          f"Track: **{track}** · Scope: **{batch.get('scope', 'Djibouti')}** · {len(items)} applications · "
          f"Portfolio: {PORTFOLIO}", "",
          "Tap a link: WhatsApp opens with the message ready, you press **Send**. "
          "Email opens the Gmail draft with the CV attached, you press **Send**. "
          "Nothing has been sent yet.", "",
          "| # | Position | Organisation | Deadline | Channel | Approve |",
          "|---|---|---|---|---|---|"]
    for it in items:
        md.append(f"| {it['id']} | {it['position']} | {it['organisation']} | {it.get('deadline') or '—'} | "
                  f"{it['channel']} | [{it['_label']}]({it['_href']}) |")
    md.append("")
    for it in items:
        md += [f"## {it['id']}. {it['position']} — {it['organisation']}", "",
               f"- Where: {it.get('location', '')} · Deadline: {it.get('deadline') or 'not stated'}",
               f"- Offer: {it.get('source_url', '')}",
               f"- Why you fit: {it.get('fit', '')}",
               f"- CV: {it.get('cv', 'FR')} ({it['_cv']})",
               f"- **[{it['_label']}]({it['_href']})**", "",
               "```", (f"Subject: {it.get('subject', '')}\n\n" if it["channel"] == "email" else "") + it["message"], "```", ""]
    (p.parent / "APPROVE.md").write_text("\n".join(md), encoding="utf-8")

    # ---- HTML (mobile, one tap per application)
    cards = []
    for it in items:
        cards.append(f"""<article>
  <p class="k">#{it['id']} · {html.escape(it['channel'])} · {html.escape(it.get('location', ''))} · deadline {html.escape(it.get('deadline') or '—')}</p>
  <h2>{html.escape(it['position'])}</h2>
  <p class="org">{html.escape(it['organisation'])}</p>
  <p class="fit">{html.escape(it.get('fit', ''))}</p>
  <details><summary>Read the message</summary><pre>{html.escape(((('Subject: ' + it.get('subject', '') + chr(10) * 2) if it['channel'] == 'email' else '') + it['message']))}</pre></details>
  <a class="go {html.escape(it['channel'])}" href="{html.escape(it['_href'])}" target="_blank" rel="noopener">{html.escape(it['_label'])}</a>
  <p class="links"><a href="{html.escape(it.get('source_url', ''))}" target="_blank" rel="noopener">See the offer</a> · <a href="{html.escape(it['_cv'])}" target="_blank" rel="noopener">CV {html.escape(it.get('cv', 'FR'))}</a></p>
</article>""")
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Approve applications — {html.escape(batch['date'])}</title>
<style>
body{{margin:0;font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;background:#f3f0e8;color:#13202f}}
header{{background:#13202f;color:#f3f0e8;padding:20px 18px}} header h1{{margin:0;font-size:20px}} header p{{margin:6px 0 0;opacity:.8;font-size:14px}}
main{{max-width:720px;margin:0 auto;padding:16px;display:grid;gap:14px}}
article{{background:#fff;border:1.5px solid #13202f;border-radius:12px;padding:16px}}
.k{{margin:0;font-size:12px;color:#6b7480;text-transform:uppercase;letter-spacing:.03em}}
h2{{margin:4px 0 0;font-size:19px}} .org{{margin:2px 0 8px;color:#1f4f8f;font-weight:600}} .fit{{margin:0 0 10px;font-size:14px}}
details{{margin:0 0 12px}} pre{{white-space:pre-wrap;background:#f3f0e8;padding:10px;border-radius:8px;font:13px/1.45 ui-monospace,monospace}}
.go{{display:block;text-align:center;padding:14px;border-radius:999px;font-weight:700;text-decoration:none;color:#fff;background:#d9480f}}
.go.whatsapp{{background:#1f9d55}} .go.email{{background:#1f4f8f}}
.links{{margin:10px 0 0;font-size:13px;text-align:center}} .links a{{color:#13202f}}
</style></head><body>
<header><h1>{len(items)} applications to approve</h1><p>{html.escape(batch.get('scope', 'Djibouti'))} · {html.escape(batch['date'])} · nothing has been sent yet</p></header>
<main>{''.join(cards)}</main></body></html>"""
    (p.parent / "approve.html").write_text(page, encoding="utf-8")
    print(f"wrote {p.parent / 'APPROVE.md'} and {p.parent / 'approve.html'}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
