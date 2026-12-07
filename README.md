# AIOS

A basic agentic operating system that runs on your own computer. You chat with
it in the terminal, and it uses Claude to get things done with a small set of
built-in "apps" (tools):

| App | Tools | What it does |
|---|---|---|
| Files | `list_dir`, `read_file`, `write_file` | Works with files inside your workspace folder only |
| Shell | `run_command` | Runs commands in the workspace. **Asks you before every command.** |
| Memory | `remember`, `recall`, `forget` | Keeps facts and preferences between sessions |
| Tasks | `add_task`, `list_tasks`, `complete_task` | A persistent to-do list |
| System | `system_info` | Date, time, OS, workspace path |

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ant auth login   # or: export ANTHROPIC_API_KEY=sk-ant-...
```

## Use

```bash
aios                                   # open the AIOS shell in the current folder
aios --workspace ~/projects/notes      # let it work in another folder
aios "what's on my to-do list?"        # run one request and exit
```

Inside the shell: `/help`, `/tools`, `/memory`, `/tasks`, `/reset`, `/exit`.

Example requests:

- "Remember that I prefer short answers."
- "Add 'renew passport' to my tasks, due 2027-01-15."
- "Read todo.md and turn every line into a task."
- "How much disk space does this folder use?" (asks before running `du`)

## Settings

| Flag | Env var | Default |
|---|---|---|
| `--model` | `AIOS_MODEL` | `claude-opus-5-5` |
| `--effort` | `AIOS_EFFORT` | `medium` (`low`, `medium`, `high`, `xhigh`, `max`) |
| `--workspace` | `AIOS_WORKSPACE` | current folder |
| `--yes` | `AIOS_AUTO_APPROVE=1` | off: shell commands need your OK |
| | `AIOS_HOME` | `~/.aios` (where memory and tasks are stored) |

## How it works

```
aios/
  cli.py        terminal shell: prompts, approval questions, output
  kernel.py     the agent loop: sends the conversation to Claude, runs the
                tools it asks for, sends results back, repeats until done
  config.py     settings
  storage.py    JSON files for memory and tasks
  tools/        one file per app; build_registry() wires them up
```

The kernel streams each reply so text appears as it is written. If Claude's
safety checks decline a request, the API retries it on a fallback model
(`fallbacks: "default"`). Before any tool runs, AIOS checks its input against
the tool's schema, and it never runs a tool call that was cut off.

### Adding an app

Write a function that returns `Tool` objects (see `aios/tools/tasks.py`), then
register it in `build_registry()` in `aios/tools/__init__.py`. Set
`needs_approval=True` for anything that changes the system outside the workspace.

## Tests

```bash
pytest
```

The tests use a fake Claude client, so they run offline and cost nothing.
