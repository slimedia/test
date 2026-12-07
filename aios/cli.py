"""The AIOS shell: a chat prompt in your terminal."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

import anthropic

from .config import VALID_EFFORTS, Config
from .kernel import Kernel
from .tools import build_registry, memory_store, task_store
from .tools.tasks import format_tasks

HELP = """\
Talk to AIOS in plain language. Commands:
  /help     show this help
  /tools    list the tools AIOS can use
  /memory   show what AIOS remembers
  /tasks    show your to-do list
  /reset    start a new conversation (memory and tasks are kept)
  /exit     quit (Ctrl-D works too)"""

DIM, BOLD, RESET = "\033[2m", "\033[1m", "\033[0m"


def _short(data: Any, limit: int = 120) -> str:
    text = json.dumps(data, ensure_ascii=False)
    return text if len(text) <= limit else text[: limit - 3] + "..."


def ask_approval(name: str, data: dict) -> bool:
    print(f"\n{BOLD}AIOS wants to run:{RESET} {data.get('command', _short(data))}")
    try:
        return input("Allow? [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


def print_event(kind: str, payload: Any) -> None:
    if kind == "text":
        print(payload, end="", flush=True)
    elif kind == "tool":
        name, data = payload
        print(f"\n{DIM}-> {name} {_short(data)}{RESET}", flush=True)
    elif kind == "tool_result":
        name, result = payload
        if result.get("is_error"):
            print(f"{DIM}   ! {_short(result['content'])}{RESET}", flush=True)
    elif kind == "notice":
        print(f"\n{DIM}[{payload}]{RESET}", flush=True)


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="aios", description="A basic agentic OS powered by Claude.")
    p.add_argument("prompt", nargs="*", help="Run one request and exit, instead of opening the shell.")
    p.add_argument("--workspace", help="Folder AIOS may read, write and run commands in (default: current folder).")
    p.add_argument("--model", help="Claude model ID (default: claude-opus-5-5).")
    p.add_argument("--effort", choices=VALID_EFFORTS, help="How hard Claude thinks (default: medium).")
    p.add_argument("--yes", action="store_true", help="Run shell commands without asking. Use with care.")
    return p.parse_args(argv)


def build_config(args: argparse.Namespace) -> Config:
    cfg = Config.from_env()
    if args.workspace:
        from pathlib import Path

        cfg.workspace = Path(args.workspace)
    if args.model:
        cfg.model = args.model
    if args.effort:
        cfg.effort = args.effort
    if args.yes:
        cfg.auto_approve = True
    cfg.validate()
    return cfg


def run_once(kernel: Kernel, text: str) -> bool:
    """Run one turn and print the result. Returns False if the API call failed."""
    try:
        result = kernel.run_turn(text)
    except anthropic.AuthenticationError:
        print("\nNo valid credentials. Run `ant auth login` or set ANTHROPIC_API_KEY.", file=sys.stderr)
        return False
    except anthropic.RateLimitError:
        print("\nRate limited, even after retries. Try again in a moment.", file=sys.stderr)
        return False
    except anthropic.APIStatusError as e:
        print(f"\nAPI error {e.status_code}: {e.message}", file=sys.stderr)
        return False
    except anthropic.APIConnectionError:
        print("\nCouldn't reach the Claude API. Check your network.", file=sys.stderr)
        return False
    if result.stop_reason in ("refusal", "max_tool_rounds"):
        print(f"\n{result.text}")
    print()
    return True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        cfg = build_config(args)
    except ValueError as e:
        print(f"aios: {e}", file=sys.stderr)
        return 2

    registry = build_registry(cfg)
    kernel = Kernel(cfg, registry, approve=ask_approval if not cfg.auto_approve else None, on_event=print_event)

    if args.prompt:
        return 0 if run_once(kernel, " ".join(args.prompt)) else 1

    print(f"{BOLD}AIOS{RESET} - model {cfg.model}, workspace {cfg.workspace}")
    print("Type /help for commands.\n")
    while True:
        try:
            line = input(f"{BOLD}you>{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        if line in ("/exit", "/quit"):
            return 0
        if line == "/help":
            print(HELP)
        elif line == "/tools":
            print("\n".join(registry.names()))
        elif line == "/memory":
            data = memory_store(cfg).load()
            print("\n".join(f"- {k}: {v['value']}" for k, v in sorted(data.items())) or "Nothing remembered yet.")
        elif line == "/tasks":
            print(format_tasks(task_store(cfg).load()["tasks"]))
        elif line == "/reset":
            kernel.reset()
            print("Started a new conversation.")
        elif line.startswith("/"):
            print("Unknown command. Type /help.")
        else:
            print(f"{BOLD}aios>{RESET} ", end="", flush=True)
            try:
                run_once(kernel, line)
            except KeyboardInterrupt:
                print("\n[interrupted]")
                kernel.reset()
                print("Started a new conversation, since the last one was cut off mid-turn.")
