# Zettelkasten — Project Context

This folder supports Tim's physical **Antinet Zettelkasten** (handwritten 4x6 index cards) and a scheduled agent that proposes new cards from his Readwise highlights.

- `cards/` — Tim's transcriptions of physical cards. **Read-only — never modify.**
- `output/` — dated suggestion files written by the scheduled agent.
- The agent workflow itself lives in the `zettelkasten-run` skill (`.claude/skills/zettelkasten-run/SKILL.md`).

> **How the scheduled agent runs:** Windows Task Scheduler task "Zettelkasten Inspiration Agent"
> (Thu/Sun 9:00am, small random delay) invokes `run_agent.ps1`, which runs
> `claude -p` headless in this directory to execute the `zettelkasten-run` skill,
> then emails the result via `send_email.py` (Gmail SMTP → Outlook inbox; Graph
> sendMail is not available to personal accounts). Manual run: `pwsh -File run_agent.ps1`.
> Requires the PC to be on and Tim logged in (locked screen is fine);
> missed runs are skipped.

---

## Antinet Zettelkasten Methodology

The Antinet is a **physical, handwritten** card system on 4x6 index cards. Everything suggested for it must be writable by hand.

### Addressing System (Numeric-Alpha)

Cards use a numeric-alpha addressing scheme inspired by Luhmann:

- **Main branches** are thousands: `1000`, `2000`, `3000`...
- **Sub-branches** are hundreds/tens: `1100`, `1110`, `1111`
- **Alternating alpha-numeric forks**: `1111/A`, `1111/A1`, `1111/A1a`, `1111/A1a1`...

This creates an emergent tree structure. New cards are placed *between* existing cards by extending an address, allowing ideas to grow organically.

### Card Types

| Type | Purpose | Example |
|------|---------|---------|
| **Main** | A new standalone idea | A fresh concept not yet in the Antinet |
| **Continuation** | Extends an existing card's thought | Deepening card `3200` with `3200/A` |
| **Branch** | A new direction from an existing card | Card `3200` sparks a tangent at `3210` |
| **Reference/Bib** | Source citation | Bibliographic details for a book or article |

### Core Principles

- **One atomic idea per card.** Not a summary of multiple ideas.
- **~150 words max.** It must fit on a 4x6 card in handwriting.
- **Link by address.** Cross-reference other cards: "See also: 3200/B2"
- **Quality over quantity.** 1 well-reasoned card beats 3 shallow ones.

---

## Tim's Antinet Branches

- **1000**: Media / Public Discourse (includes 1500 — Gilmore on law; 1501 — administrative law, rule by experts; 1503 — Common Law, divider only)
- **2000**: Economics / Finance / Decision Theory (includes 2203 — markets and social choice; 2304 — decision theory, satisficing, accountability; 2323 — financial risk, sequence of return risk; 2334 — macroeconomics, complacency, matching, specialization; 2500 — Overton window, perfectability/fallibility, politics & rationality; 2799 — risk, assessing disaster)
- **4000**: Mathematics / Probability / Complexity Frameworks (includes 4125 — wickedness, knowledge cost, wicked vs. kind environments; 4204 — stochastic processes, ergodicity)
- **5000**: Political Philosophy / State / Society (includes 5000 — information & authority, state simplifications, high modernism; 5319 — emergence; 5323 — complexity vs complicated, systemic risk, fragility, survival; 5325 — scientism critique)
- **7000**: Expertise / Learning / Cognition / Experience (includes 7100 — effect of time on experience; 7110 — study methods, interleaving; 7120 — experts defined, forecasting, cognitive bias, foxes vs hedgehogs, kind vs wicked problems, narrative fallacy)
