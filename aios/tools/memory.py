"""Long-term memory: notes that persist between sessions."""

from __future__ import annotations

from datetime import datetime, timezone

from ..storage import JsonStore
from .base import Tool, ToolError


def make_memory_tools(store: JsonStore) -> list[Tool]:
    def remember(key: str, value: str) -> str:
        data = store.load()
        data[key] = {"value": value, "updated": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        store.save(data)
        return f"Remembered {key!r}"

    def recall(query: str = "") -> str:
        data = store.load()
        q = query.lower()
        hits = {k: v for k, v in data.items() if not q or q in k.lower() or q in v["value"].lower()}
        if not hits:
            return "No matching memories."
        return "\n".join(f"- {k}: {v['value']}" for k, v in sorted(hits.items()))

    def forget(key: str) -> str:
        data = store.load()
        if key not in data:
            raise ToolError(f"No memory named {key!r}")
        del data[key]
        store.save(data)
        return f"Forgot {key!r}"

    return [
        Tool(
            "remember",
            "Save a fact or preference to long-term memory under a short key. "
            "Overwrites an existing memory with the same key.",
            {
                "key": {"type": "string", "description": "Short name, e.g. 'preferred_language'."},
                "value": {"type": "string", "description": "What to remember."},
            },
            ["key", "value"],
            remember,
        ),
        Tool(
            "recall",
            "Search long-term memory. Leave query empty to list everything. "
            "Check memory when the user refers to something from an earlier session.",
            {"query": {"type": "string", "description": "Text to search for in keys and values."}},
            [],
            recall,
        ),
        Tool(
            "forget",
            "Delete one memory by key.",
            {"key": {"type": "string", "description": "The memory's key."}},
            ["key"],
            forget,
        ),
    ]
