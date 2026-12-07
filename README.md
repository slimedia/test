# My AIOS

A personal AI operating system that runs inside **Claude Code** on your Claude
subscription. No API keys or extra billing are needed to start.

It's just a folder of plain text files. Claude reads them to learn who you are,
what tools you use and how you like things done. Then it helps you plan, write,
find things and automate the work you repeat. It grows in four layers:

1. **Context:** what it knows about you and your business (`context/`)
2. **Connections:** the tools it can reach, like email, calendar and tasks (`connections.md`)
3. **Capabilities:** skills, written procedures it follows (`.claude/skills/`)
4. **Cadence:** things it does on a schedule (`routines.md`)

## Get started (about 15 minutes)

1. Install **one** of these on your computer and sign in with your Claude account:
   - the **Claude desktop app** (open the Code tab), or
   - **VS Code** with the **Claude Code** extension.
2. Download this folder: on GitHub click **Code → Download ZIP** and unzip it,
   or clone it with git.
3. Open the folder in Claude Code.
4. Type: **"Help me get onboarded."** Answer the seven questions.
5. Then try **"Plan my day."**

## What to say

| You say | It does |
|---|---|
| "Help me get onboarded" | Interviews you and sets everything up |
| "Plan my day" | Proposes today's plan from your priorities, calendar and tasks |
| "/audit" | Scores your AIOS and names the biggest gaps |
| "/level-up" | Finds the next thing worth automating |
| "Turn this into a skill" | Saves a process you repeat as a reusable skill |
| "Ingest it" (after adding a file to `wiki/raw/`) | Adds it to your knowledge base |

## Your first week

- **Day 1:** onboard, then "plan my day".
- **Day 2:** connect one tool. Calendar or email through **Settings →
  Connectors** in the Claude app is easiest.
- **Days 3-6:** each time you repeat a task, do it with Claude, then say
  "turn this into a skill".
- **Day 7:** run `/audit`, then `/level-up`.

Expect to be a little slower for the first few days while you get used to it.
That's normal.

## Folder map

```
CLAUDE.md           main instructions Claude reads every session
context/            about you, your business, priorities, writing voice
connections.md      your tools and how they're connected
routines.md         what runs on a schedule
.claude/skills/     onboard, plan-my-day, audit, level-up, skill-builder, wiki-ingest
wiki/               your knowledge base (raw sources in, linked pages out)
references/         saved API docs and how-tos
decisions/log.md    important decisions and why
archive/            old files and saved audits
.env.example        copy to .env for API keys (never committed)
```

## Keeping it private

This folder will hold personal and business information. If you put it on
GitHub, keep the repository **private**. Never commit `.env`; it's already in
`.gitignore`.
