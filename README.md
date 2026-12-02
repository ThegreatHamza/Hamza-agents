# hamza-agents

Hamza's Claude Code "agent HQ": one orchestrator plus five specialist subagents.

## How to use
1. Open **Claude Code on the web** and start a session on this repo.
2. Type `/daily-revenue` for the daily money-making run, or just ask for something
   (for example "make a DQE from this sketch" or "build 3 websites for Djibouti cafés").
3. The orchestrator (`CLAUDE.md`) picks the right agent, prepares the work, and asks for your approval
   before anything is sent, published or invoiced.

## What's inside
| Path | What it is |
|---|---|
| `CLAUDE.md` | The orchestrator: goals, team, routing, safety rules, PayPal rules |
| `.claude/agents/ingenieur-genie-civil.md` | Sketch → DXF plans, DQE, planning (French) |
| `.claude/agents/website-builder.md` | Demo websites for Djibouti businesses (GitHub + Vercel) |
| `.claude/agents/automation-builder.md` | Make.com automations with free OpenRouter AI |
| `.claude/agents/teacher-assistant.md` | Bac Pro CR lessons, exercises and course packs (French .docx) |
| `.claude/agents/android-app-factory.md` | Offline Android apps, signed APK/AAB |
| `.claude/commands/daily-revenue.md` | The `/daily-revenue` routine |
| `revenue/pipeline.csv` | Every lead, proposal, invoice and payment |
| `revenue/outbox/` | Drafts waiting for your approval |
| `exemples-cours/` | Your own Word lessons, used as the style model |

## Safety
- PayPal is receive-only. The agents draft invoices; you send them.
- No secrets in this repo. Keys live in Make.com, Vercel or GitHub secrets.
