---
name: skill-builder
description: Creates a new skill from a process the user repeats, or improves an existing skill after it went wrong. Use for "turn this into a skill", "make a skill for...", "fix the X skill", or right after doing a task together that will come up again.
---

# Skill builder

A skill is a written procedure (an SOP) the AIOS follows the same way every
time. It lives at `.claude/skills/<name>/SKILL.md`.

## Creating a skill

If you just did the task together in this conversation, draft from what
happened and ask only about the gaps. Otherwise ask, one at a time:

1. **Name and trigger:** what's it called, and what would the user say to start it?
2. **Goal:** in one sentence, what exists when it's finished?
3. **Steps:** walk me through doing it by hand. What do you look at, in what
   order, and what decisions do you make?
4. **References:** what does it need to do the job well (voice, brand,
   templates, examples, data)?
5. **Rules:** what must never happen? What needs your approval first?

Then write `SKILL.md`:

```markdown
---
name: kebab-case-name
description: What it does. Use when <the phrases and situations that should trigger it>.
---

# Title

## Steps
1. ...

## Rules
- ...
```

- Keep it under about 300 lines. Put long material (API docs, examples,
  templates) in `references/` or a `references/` folder inside the skill, and
  point to it by path from the steps.
- Hard-code things that never change (IDs, URLs, folder paths) so the skill
  doesn't look them up every time.
- Add the skill to the table in `CLAUDE.md`, and log it in `decisions/log.md`.
- Offer to test it right away.

## Improving a skill

When a skill made a mistake or the user corrected it:
1. Say what went wrong in one sentence.
2. Edit the skill so it can't happen again: fix a step, add a rule, or add a
   reference.
3. Show the change and confirm with the user.
