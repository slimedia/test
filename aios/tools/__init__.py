"""Built-in AIOS tools ("apps"). Add a new one by writing a make_*_tool function and registering it here."""

from __future__ import annotations

from ..config import Config
from ..storage import JsonStore
from .base import Registry, Tool, ToolError
from .files import make_file_tools
from .memory import make_memory_tools
from .shell import make_shell_tool
from .system import make_system_tool
from .tasks import make_task_tools

__all__ = ["Registry", "Tool", "ToolError", "build_registry", "memory_store", "task_store"]


def memory_store(cfg: Config) -> JsonStore:
    return JsonStore(cfg.data_dir / "memory.json", {})


def task_store(cfg: Config) -> JsonStore:
    return JsonStore(cfg.data_dir / "tasks.json", {"next_id": 0, "tasks": []})


def build_registry(cfg: Config) -> Registry:
    registry = Registry()
    registry.add(*make_file_tools(cfg.workspace))
    registry.add(make_shell_tool(cfg.workspace))
    registry.add(*make_memory_tools(memory_store(cfg)))
    registry.add(*make_task_tools(task_store(cfg)))
    registry.add(make_system_tool(cfg.workspace))
    return registry
