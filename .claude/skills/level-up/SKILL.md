---
name: level-up
description: Finds the next thing worth automating, connecting or turning into a skill, by asking about the user's recent week. Use for "level up", "what should I automate next", or after an audit.
---

# Level up

## Steps

1. Read `context/`, `connections.md` and the skill list in `CLAUDE.md`.
2. Ask these together, and say a sentence each is enough:
   1. **Repeats:** What did you do three or more times this past week?
   2. **Drudgery:** What felt manual, boring or copy-paste?
   3. **Smart intern:** What could a smart intern have done, if explaining it
      weren't slower than doing it?
   4. **Bottleneck:** If your workload doubled next week, what would break first?
   5. **Growth:** What would grow the business fastest if it ran on autopilot?
3. From the answers, propose up to five opportunities. For each:
   - What it is, and which answer it came from.
   - Type: new **connection**, new **skill**, or new **routine**.
   - How much AI could do (for example "about 70%; you still approve the send").
   - Effort: small, medium or large.
4. Recommend the one with the best payoff for the effort, and offer to start it
   now (for a skill, run `skill-builder`).
5. Log what they choose in `decisions/log.md`.
