"""System information tool."""

from __future__ import annotations

import platform
from datetime import datetime
from pathlib import Path

from .base import Tool


def make_system_tool(root: Path) -> Tool:
    def system_info() -> str:
        now = datetime.now().astimezone()
        return (
            f"local time: {now.isoformat(timespec='seconds')} ({now.tzname()})\n"
            f"os: {platform.system()} {platform.release()}\n"
            f"python: {platform.python_version()}\n"
            f"workspace: {root}"
        )

    return Tool(
        "system_info",
        "Get the current local date and time, the operating system and the workspace path.",
        {},
        [],
        system_info,
    )
