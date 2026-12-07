"""Shell tool. Every command needs the user's approval unless auto-approve is on."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .base import Tool

MAX_OUTPUT_CHARS = 20_000


def make_shell_tool(root: Path) -> Tool:
    def run_command(command: str, timeout_seconds: int = 60) -> str:
        timeout = max(1, min(timeout_seconds, 600))
        try:
            proc = subprocess.run(
                command, shell=True, cwd=root, capture_output=True, text=True, timeout=timeout
            )
        except subprocess.TimeoutExpired:
            return f"Command timed out after {timeout}s"
        out = (proc.stdout + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")).strip()
        if len(out) > MAX_OUTPUT_CHARS:
            out = out[:MAX_OUTPUT_CHARS] + "\n... [output truncated]"
        return f"exit code {proc.returncode}\n{out}" if out else f"exit code {proc.returncode}"

    return Tool(
        "run_command",
        "Run a shell command in the workspace folder and return its exit code and output. "
        "The user approves each command before it runs.",
        {
            "command": {"type": "string", "description": "The shell command to run."},
            "timeout_seconds": {"type": "integer", "description": "Time limit, 1-600 seconds (default 60)."},
        },
        ["command"],
        run_command,
        needs_approval=True,
    )
