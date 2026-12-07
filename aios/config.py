"""Settings for AIOS, read from environment variables with sensible defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_MODEL = "claude-opus-5-5"
VALID_EFFORTS = ("low", "medium", "high", "xhigh", "max")


@dataclass
class Config:
    # Which Claude model runs the agent.
    model: str = DEFAULT_MODEL
    # How hard the model thinks: low | medium | high | xhigh | max.
    effort: str = "medium"
    # The folder the file and shell tools are allowed to work in.
    workspace: Path = field(default_factory=Path.cwd)
    # Where AIOS keeps its own state (memory, tasks).
    data_dir: Path = field(default_factory=lambda: Path.home() / ".aios")
    # Run shell commands without asking first. Off by default.
    auto_approve: bool = False
    # Upper bound on tool rounds in one turn, so a runaway loop stops.
    max_tool_rounds: int = 40
    max_tokens: int = 64000

    @classmethod
    def from_env(cls) -> "Config":
        cfg = cls()
        cfg.model = os.environ.get("AIOS_MODEL", cfg.model)
        cfg.effort = os.environ.get("AIOS_EFFORT", cfg.effort)
        if "AIOS_WORKSPACE" in os.environ:
            cfg.workspace = Path(os.environ["AIOS_WORKSPACE"])
        if "AIOS_HOME" in os.environ:
            cfg.data_dir = Path(os.environ["AIOS_HOME"])
        cfg.auto_approve = os.environ.get("AIOS_AUTO_APPROVE", "") == "1"
        cfg.validate()
        return cfg

    def validate(self) -> None:
        if self.effort not in VALID_EFFORTS:
            raise ValueError(f"effort must be one of {VALID_EFFORTS}, got {self.effort!r}")
        self.workspace = self.workspace.expanduser().resolve()
        self.data_dir = self.data_dir.expanduser().resolve()
        if not self.workspace.is_dir():
            raise ValueError(f"workspace {self.workspace} is not a directory")
