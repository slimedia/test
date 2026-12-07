"""The AIOS kernel: the agent loop that talks to Claude and runs tools.

It's a manual loop (rather than the SDK's tool runner) so that each shell
command can wait for the user's approval before it runs.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable

import anthropic

from .config import Config
from .tools import Registry, ToolError

FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_STREAM_RETRIES = 2

SYSTEM_PROMPT = """\
You are AIOS, a personal assistant that runs on the user's own computer.
You help the user get things done using your tools:
- files: list, read and write files inside the user's workspace folder
- shell: run commands in the workspace (the user approves each one)
- memory: remember facts and preferences across sessions, and recall them
- tasks: keep the user's to-do list
- system: the current date and time, and the operating system

Work like a careful operating system:
- Prefer the dedicated file tools to shell commands for reading and writing files.
- When the user shares a lasting preference or fact about themselves, save it with `remember`.
- When the user mentions something from an earlier session, check `recall` first.
- If the user declines a command, don't retry it; ask what they would like instead.
- Keep replies short and plain. Say what you did and what changed."""


@dataclass
class TurnResult:
    text: str
    stop_reason: str | None
    tool_calls: int


# approve(tool_name, tool_input) -> True to run the tool
Approver = Callable[[str, dict], bool]
# on_event(kind, payload): "text" deltas, "tool" calls, "tool_result", "notice"
EventSink = Callable[[str, Any], None]


def _noop(kind: str, payload: Any) -> None:
    pass


class Kernel:
    def __init__(
        self,
        cfg: Config,
        registry: Registry,
        client: Any | None = None,
        approve: Approver | None = None,
        on_event: EventSink = _noop,
    ):
        self.cfg = cfg
        self.registry = registry
        self.client = client if client is not None else anthropic.Anthropic()
        self.approve = approve or (lambda name, data: cfg.auto_approve)
        self.on_event = on_event
        # Conversation history. Only ever appended to (or trimmed back to a
        # turn boundary after a refusal), so thinking blocks stay valid.
        self.messages: list[dict[str, Any]] = []

    def reset(self) -> None:
        self.messages = []

    # -- one request to Claude ------------------------------------------------

    def _request(self) -> Any:
        """Stream one response, printing text as it arrives. Returns the final message."""
        last_error: Exception | None = None
        for _ in range(MAX_STREAM_RETRIES + 1):
            try:
                with self.client.beta.messages.stream(
                    model=self.cfg.model,
                    max_tokens=self.cfg.max_tokens,
                    system=SYSTEM_PROMPT,
                    tools=self.registry.definitions(),
                    messages=self.messages,
                    thinking={"type": "adaptive"},
                    output_config={"effort": self.cfg.effort},
                    cache_control={"type": "ephemeral"},
                    # If a safety classifier declines, retry on Anthropic's recommended model.
                    betas=[FALLBACK_BETA],
                    fallbacks="default",
                ) as stream:
                    for text in stream.text_stream:
                        self.on_event("text", text)
                    return stream.get_final_message()
            except ValueError as e:
                # Raised when a streamed tool input isn't parseable JSON at all.
                # There's no tool_use id to answer, so re-issue the request.
                last_error = e
                self.on_event("notice", "Got malformed tool input; retrying the request.")
        raise RuntimeError(f"Claude kept sending malformed tool input: {last_error}")

    # -- running tools --------------------------------------------------------

    def _run_tool(self, block: Any) -> dict[str, Any]:
        def result(content: str, is_error: bool = False) -> dict[str, Any]:
            r = {"type": "tool_result", "tool_use_id": block.id, "content": content}
            if is_error:
                r["is_error"] = True
            return r

        tool = self.registry.get(block.name)
        if tool is None:
            return result(f"Unknown tool {block.name}", True)

        problem = tool.validate_input(block.input)
        if problem:
            bad = json.dumps({"INVALID_INPUT": problem, "received": block.input}, default=str)
            return result(bad, True)

        self.on_event("tool", (block.name, block.input))
        if tool.needs_approval and not self.approve(block.name, block.input):
            out = result("The user declined to run this.", True)
        else:
            try:
                out = result(tool.func(**block.input))
            except ToolError as e:
                out = result(str(e), True)
            except Exception as e:  # report any tool crash to the model, don't kill the session
                out = result(f"{type(e).__name__}: {e}", True)
        self.on_event("tool_result", (block.name, out))
        return out

    # -- one user turn --------------------------------------------------------

    def run_turn(self, user_text: str) -> TurnResult:
        turn_start = len(self.messages)
        self.messages.append({"role": "user", "content": user_text})
        tool_calls = 0

        for _ in range(self.cfg.max_tool_rounds):
            response = self._request()

            for block in response.content:
                if block.type == "fallback":
                    self.on_event("notice", f"{block.from_.model} declined; {block.to.model} answered.")

            if response.stop_reason == "refusal":
                # Drop this turn entirely so the conversation can carry on.
                del self.messages[turn_start:]
                details = getattr(response, "stop_details", None)
                why = f" ({details.category})" if details is not None and details.category else ""
                return TurnResult(f"[Claude declined this request{why}.]", "refusal", tool_calls)

            self.messages.append({"role": "assistant", "content": response.content})
            tool_uses = [b for b in response.content if b.type == "tool_use"]

            if response.stop_reason == "pause_turn":
                continue

            if not tool_uses:
                text = "".join(b.text for b in response.content if b.type == "text")
                return TurnResult(text, response.stop_reason, tool_calls)

            if response.stop_reason == "max_tokens":
                # A tool input was cut off mid-generation; never run a truncated call.
                results = [
                    {
                        "type": "tool_result",
                        "tool_use_id": b.id,
                        "is_error": True,
                        "content": "Your output hit the length limit before this tool input was complete. "
                        "Retry with smaller pieces (for example, write a large file in parts).",
                    }
                    for b in tool_uses
                ]
            else:
                results = [self._run_tool(b) for b in tool_uses]
                tool_calls += len(tool_uses)

            # All results for one assistant message go back in a single user message.
            self.messages.append({"role": "user", "content": results})

        return TurnResult(
            f"[Stopped after {self.cfg.max_tool_rounds} tool rounds. Say 'continue' to keep going.]",
            "max_tool_rounds",
            tool_calls,
        )
