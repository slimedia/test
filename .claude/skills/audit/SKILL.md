---
name: audit
description: Scores the AIOS on context, connections, capabilities and cadence, and names the biggest gaps. Use for "/audit", "how's my AIOS doing", or a weekly review.
---

# Audit

Score the system honestly. A new setup should score low; that's fine.

## Steps

1. Inspect the project:
   - **Context (25):** `context/*.md` filled in (no `{{`)? Specific, or vague?
     Priorities current?
   - **Connections (25):** rows in `connections.md` marked `connected` or
     `read only`. Score by the share of the seven areas covered, weighted
     towards calendar, comms and tasks.
   - **Capabilities (25):** skills in `.claude/skills/` beyond the six built-in
     ones, and whether they're used (check `decisions/log.md` and recent work).
   - **Cadence (25):** entries in the "Active routines" table of `routines.md`.
2. Report:
   - Total out of 100, and each part out of 25, one line of reasoning each.
   - **Strengths:** up to three.
   - **Top 3 gaps**, ranked by how much they'd help, each with the concrete
     next action ("Connect Google Calendar through Settings → Connectors").
3. Offer to save the report as `archive/audit-YYYY-MM-DD.md`, so progress can be
   compared over time. If an earlier audit exists, show the change.
4. Suggest running `level-up` to find new things to automate.
