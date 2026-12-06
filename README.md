# hamza-agents

Hamza's Claude Code "agent HQ": one orchestrator plus its specialist subagents.

## How to use
1. Open **Claude Code on the web** and start a session on this repo.
2. Type `/daily-revenue` for the daily money-making run, or just ask for something
   (for example "make a DQE from this sketch" or "build 3 websites for Djibouti cafés").
   For jobs: `/apply-jobs 5 engineer` prepares 5 civil-engineering applications in Djibouti; `/apply-jobs 5 tech` prepares 5 developer / automation applications (Djibouti + remote).
   Open `revenue/outbox/<date>/candidatures/APPROVE.md` on your phone and tap each link to send.
   For videos: `/daily-short` makes one comic-style TikTok/Short on a brand-new business, automation or AI topic.
   For 3D/BIM: `/bim3d maison_r1_2apparts` builds the Djibouti-style 3D model of a project already drawn by the
   civil engineer — `.ifc` for ArchiCAD / SketchUp Pro, `.dae` for SketchUp, a 3D viewer you open on your phone, and renders.
3. The orchestrator (`CLAUDE.md`) picks the right agent, prepares the work, and asks for your approval
   before anything is sent, published or invoiced.

## What's inside
| Path | What it is |
|---|---|
| `CLAUDE.md` | The orchestrator: goals, team, routing, safety rules, PayPal rules |
| `.claude/agents/ingenieur-genie-civil.md` | Sketch → DXF plans, DQE, planning (French) |
| `.claude/agents/bim-3d-architecte.md` | 3D model + BIM from the engineer's plans, Djibouti style (IFC, DAE, OBJ, GLB, viewer, renders) |
| `.claude/commands/bim3d.md` | `/bim3d <projet> [moderne\|traditionnel\|contemporain] [IFC4]` |
| `tools/bim3d/` | BIM engine: converter (`from_ingenieur.py`), builder (`build.py`), Djibouti style kit, model format |
| `.claude/agents/website-builder.md` | Demo websites for Djibouti businesses (GitHub + Vercel) |
| `.claude/agents/automation-builder.md` | Make.com automations with free OpenRouter AI |
| `.claude/agents/teacher-assistant.md` | Bac Pro CR lessons, exercises and course packs (French .docx) |
| `.claude/agents/android-app-factory.md` | Offline Android apps, signed APK/AAB |
| `.claude/agents/job-applicant-engineer.md` | Engineering job applications with your engineer CV (ingenieurhamza.vercel.app): one-click WhatsApp links and Gmail drafts |
| `.claude/agents/job-applicant-tech.md` | Developer, AI and automation job applications with your tech CV (hamza-mahamoud.vercel.app): one-click WhatsApp links and Gmail drafts |
| `.claude/agents/comic-shorts-maker.md` | Daily comic-book animated short for TikTok / YouTube Shorts (business, automation, AI), ElevenLabs voice, animated in code |
| `.claude/commands/daily-revenue.md` | The `/daily-revenue` routine |
| `.claude/commands/daily-short.md` | `/daily-short` (1 short, new topic) or `/daily-short 3 AI` |
| `tools/comic-shorts/` | Comic animation engine (`comic.py`), renderer (`render.py`), ElevenLabs voice + timings (`tts.py`), fonts |
| `shorts/` | One folder per short + `topics-log.csv` (every topic ever used, so none repeats) |
| `.claude/commands/apply-jobs.md` | `/apply-jobs 5 engineer` (Djibouti), `/apply-jobs 5 tech` (Djibouti + remote) or `/apply-jobs 3 engineer Ethiopia` |
| `tools/build_applications.py` | Builds the one-tap approval page for a batch of applications |
| `revenue/applications.csv` | Every job application and its status |
| `revenue/pipeline.csv` | Every lead, proposal, invoice and payment |
| `revenue/outbox/` | Drafts waiting for your approval |
| `exemples-cours/` | Your own Word lessons, used as the style model |

## Safety
- PayPal is receive-only. The agents draft invoices; you send them.
- No secrets in this repo. Keys live in Make.com, Vercel or GitHub secrets.
