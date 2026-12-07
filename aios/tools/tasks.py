"""A persistent to-do list."""

from __future__ import annotations

from datetime import datetime, timezone

from ..storage import JsonStore
from .base import Tool, ToolError


def format_tasks(tasks: list[dict], include_done: bool = False) -> str:
    shown = [t for t in tasks if include_done or not t["done"]]
    if not shown:
        return "No tasks."
    return "\n".join(
        f"[{'x' if t['done'] else ' '}] #{t['id']} {t['title']}" + (f" (due {t['due']})" if t.get("due") else "")
        for t in shown
    )


def make_task_tools(store: JsonStore) -> list[Tool]:
    def add_task(title: str, due: str = "") -> str:
        data = store.load()
        data["next_id"] += 1
        task = {
            "id": data["next_id"],
            "title": title,
            "due": due,
            "done": False,
            "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        data["tasks"].append(task)
        store.save(data)
        return f"Added task #{task['id']}: {title}"

    def list_tasks(include_done: bool = False) -> str:
        return format_tasks(store.load()["tasks"], include_done)

    def complete_task(task_id: int) -> str:
        data = store.load()
        for task in data["tasks"]:
            if task["id"] == task_id:
                task["done"] = True
                store.save(data)
                return f"Completed task #{task_id}: {task['title']}"
        raise ToolError(f"No task #{task_id}")

    return [
        Tool(
            "add_task",
            "Add a task to the user's to-do list.",
            {
                "title": {"type": "string", "description": "What needs doing."},
                "due": {"type": "string", "description": "Optional due date, e.g. 2026-12-31."},
            },
            ["title"],
            add_task,
        ),
        Tool(
            "list_tasks",
            "Show the user's to-do list.",
            {"include_done": {"type": "boolean", "description": "Also show completed tasks."}},
            [],
            list_tasks,
        ),
        Tool(
            "complete_task",
            "Mark a task as done by its number.",
            {"task_id": {"type": "integer", "description": "The task number, e.g. 3."}},
            ["task_id"],
            complete_task,
        ),
    ]
