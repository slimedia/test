"""File tools, confined to the workspace folder."""

from __future__ import annotations

from pathlib import Path

from .base import Tool, ToolError

MAX_READ_CHARS = 100_000


def _resolve(root: Path, rel: str) -> Path:
    path = (root / rel).resolve()
    if path != root and not path.is_relative_to(root):
        raise ToolError(f"{rel} is outside the workspace {root}")
    return path


def make_file_tools(root: Path) -> list[Tool]:
    def list_dir(path: str = ".") -> str:
        target = _resolve(root, path)
        if not target.is_dir():
            raise ToolError(f"{path} is not a directory")
        entries = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        lines = [f"{p.name}/" if p.is_dir() else f"{p.name}  ({p.stat().st_size} bytes)" for p in entries]
        return "\n".join(lines) or "(empty directory)"

    def read_file(path: str) -> str:
        target = _resolve(root, path)
        if not target.is_file():
            raise ToolError(f"{path} is not a file")
        text = target.read_text(encoding="utf-8", errors="replace")
        if len(text) > MAX_READ_CHARS:
            return text[:MAX_READ_CHARS] + f"\n... [truncated: file is {len(text)} characters]"
        return text

    def write_file(path: str, content: str) -> str:
        target = _resolve(root, path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Wrote {len(content)} characters to {path}"

    return [
        Tool(
            "list_dir",
            "List files and folders in a workspace directory. Paths are relative to the workspace.",
            {"path": {"type": "string", "description": "Directory to list; defaults to the workspace root."}},
            [],
            list_dir,
        ),
        Tool(
            "read_file",
            "Read a text file from the workspace.",
            {"path": {"type": "string", "description": "File path relative to the workspace."}},
            ["path"],
            read_file,
        ),
        Tool(
            "write_file",
            "Create or overwrite a text file in the workspace with the full content given.",
            {
                "path": {"type": "string", "description": "File path relative to the workspace."},
                "content": {"type": "string", "description": "The complete file content."},
            },
            ["path", "content"],
            write_file,
        ),
    ]
