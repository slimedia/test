---
name: onboard
description: First-time setup of the AIOS. Interviews the user and fills in context/ and connections.md. Use when the user is new, says "onboard me", "set up my AIOS", or when context files still contain {{placeholders}}.
---

# Onboard

Interview the user and turn their answers into the AIOS's starting context.

## Rules
- One question at a time. Wait for the answer before the next one.
- Short answers are fine. Suggest that longer answers (or voice dictation) give
  better results, once, at the start.
- If they skip a question, leave that placeholder and move on.
- Never ask for passwords or API keys.

## Steps

1. Greet them. Explain in two sentences: you'll ask seven questions, it takes
   about ten minutes, and everything can be changed later.
2. Ask, in order:
   1. "What's your name, and what do you do? What do you sell, and to whom?"
   2. "Paste one or two things you've written recently, exactly as written
      (an email, a post, a message). I'll learn how you sound."
   3. "What are your two or three biggest priorities for the next 90 days?"
   4. "What eats most of your time each week? What do you wish someone else did?"
   5. "Who do you work with? (team, contractors, key partners, or just you)"
   6. "Which tools do you use for: money, customers, calendar, email/chat,
      tasks, meetings, and notes/docs?"
   7. "Anything else I should always know about you or how you like to work?"
3. Write the files, replacing every `{{...}}` you have an answer for:
   - `context/about-me.md` (1, 4, 7, and the time zone if mentioned)
   - `context/about-business.md` (1, 5)
   - `context/priorities.md` (3)
   - `context/voice.md` (2: describe their style in 5-8 bullets, keep the samples)
   - `connections.md` (6: one tool per row; mark status `not connected`)
   - Replace `{{NAME}}` in `CLAUDE.md`, `connections.md` and `routines.md`.
4. Add a `decisions/log.md` entry: "Set up AIOS".
5. Finish with:
   - A three-line summary of what you now know.
   - **Next step:** the single most useful connection from `connections.md`
     to set up (usually calendar or email, through a Claude connector).
   - Tip: "Ask me 'plan my day' each morning. Run `/audit` in a week."
