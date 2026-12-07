# Routines (cadence)

What the AIOS does on its own, on a schedule. A routine is just a prompt that
runs at set times, usually "run the X skill". Only schedule a skill after it
has worked well a few times by hand.

## Ways to schedule

| Option | Where it runs | Computer must be on? | Good for |
|---|---|---|---|
| `/loop` or "remind me at..." in a session | That open session | Yes, session open | Reminders and checks for today |
| Scheduled task (local) in the Claude desktop app | Your computer | Yes, app open | Daily and weekly jobs that need local files |
| Routine (cloud) at claude.ai/code or in the desktop app | Anthropic's cloud | No | Jobs that must run while you sleep |

Cloud routines need this folder pushed to a **private** GitHub repository, run
at most once an hour, and count against your plan's usage and daily routine
limit. They can't see local files or `.env`, so put API keys in the cloud
environment's settings and say in the prompt: "Read keys from environment
variables, not from .env."

## Writing a routine prompt

It has to work in one go, with nobody around to answer questions:
- Name the skill to run and the steps in order.
- Say where the output goes (a file, a message to you, a task).
- Say what to do if something fails, for example "message me with the error".

## Active routines

| Name | When | Prompt | Where it runs |
|---|---|---|---|
| _none yet_ | | | |
