"""Tool definitions, input validation and the registry the kernel uses."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

_TYPES = {"string": str, "integer": int, "boolean": bool, "number": (int, float)}


class ToolError(Exception):
    """Raised by a tool to report a failure back to the model."""


@dataclass
class Tool:
    name: str
    description: str
    # Flat JSON schema: {"param": {"type": ..., "description": ...}}
    params: dict[str, dict[str, Any]]
    required: list[str]
    func: Callable[..., str]
    # True when the user must approve each call (e.g. shell commands).
    needs_approval: bool = False

    def definition(self) -> dict[str, Any]:
        """The tool as the Messages API expects it."""
        return {
            "name": self.name,
            "description": self.description,
            # Stream large inputs (file bodies) as they're generated. The API then
            # skips its own validation, so validate_input() runs before every call.
            "eager_input_streaming": True,
            "input_schema": {
                "type": "object",
                "properties": self.params,
                "required": self.required,
                "additionalProperties": False,
            },
        }

    def validate_input(self, data: Any) -> str | None:
        """Return an error message if data doesn't match the schema, else None."""
        if not isinstance(data, dict):
            return "input must be a JSON object"
        missing = [k for k in self.required if k not in data]
        if missing:
            return f"missing required parameter(s): {', '.join(missing)}"
        for key, value in data.items():
            spec = self.params.get(key)
            if spec is None:
                return f"unknown parameter: {key}"
            expected = _TYPES.get(spec.get("type", ""))
            if expected is None:
                continue
            # bool is a subclass of int; don't accept true/false for integers.
            if isinstance(value, bool) and spec["type"] in ("integer", "number"):
                return f"parameter {key} must be {spec['type']}"
            if not isinstance(value, expected):
                return f"parameter {key} must be {spec['type']}"
            if "enum" in spec and value not in spec["enum"]:
                return f"parameter {key} must be one of {spec['enum']}"
        return None


class Registry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def add(self, *tools: Tool) -> None:
        for tool in tools:
            if tool.name in self._tools:
                raise ValueError(f"duplicate tool {tool.name}")
            self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def definitions(self) -> list[dict[str, Any]]:
        # Sorted, so the tool list is byte-identical every request (keeps the cache warm).
        return [self._tools[n].definition() for n in sorted(self._tools)]

    def names(self) -> list[str]:
        return sorted(self._tools)
