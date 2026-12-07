"""Offline tests: tools, and the kernel loop against a fake Claude client."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from aios.config import Config
from aios.kernel import Kernel
from aios.tools import ToolError, build_registry
from aios.tools.files import _resolve


@pytest.fixture
def cfg(tmp_path: Path) -> Config:
    ws = tmp_path / "ws"
    ws.mkdir()
    c = Config(workspace=ws, data_dir=tmp_path / "data")
    c.validate()
    return c


def text(t):
    return NS(type="text", text=t)


def tool_use(id_, name, inp):
    return NS(type="tool_use", id=id_, name=name, input=inp)


def msg(content, stop_reason):
    return NS(content=content, stop_reason=stop_reason, stop_details=None)


class FakeStream:
    def __init__(self, message):
        self.message = message
        self.text_stream = [b.text for b in message.content if b.type == "text"]

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get_final_message(self):
        return self.message


class FakeClient:
    """Returns scripted responses in order and records each request."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []
        self.beta = NS(messages=NS(stream=self._stream))

    def _stream(self, **kwargs):
        self.requests.append({**kwargs, "messages": list(kwargs["messages"])})
        return FakeStream(self.responses.pop(0))


# -- tools -------------------------------------------------------------------


def test_file_tools_stay_inside_workspace(cfg):
    reg = build_registry(cfg)
    reg.get("write_file").func(path="notes/a.txt", content="hi")
    assert reg.get("read_file").func(path="notes/a.txt") == "hi"
    assert "notes/" in reg.get("list_dir").func()
    with pytest.raises(ToolError):
        _resolve(cfg.workspace, "../escape.txt")


def test_memory_and_tasks_persist(cfg):
    reg = build_registry(cfg)
    reg.get("remember").func(key="lang", value="Python")
    assert "Python" in build_registry(cfg).get("recall").func(query="lang")
    reg.get("add_task").func(title="Ship AIOS")
    reg.get("complete_task").func(task_id=1)
    assert "No tasks." == reg.get("list_tasks").func()
    assert "[x] #1 Ship AIOS" in reg.get("list_tasks").func(include_done=True)


def test_validation(cfg):
    tool = build_registry(cfg).get("complete_task")
    assert tool.validate_input({"task_id": 1}) is None
    assert "missing" in tool.validate_input({})
    assert "integer" in tool.validate_input({"task_id": "1"})
    assert "integer" in tool.validate_input({"task_id": True})
    assert "unknown" in tool.validate_input({"task_id": 1, "x": 2})


# -- kernel ------------------------------------------------------------------


def test_plain_reply(cfg):
    client = FakeClient([msg([text("Hello!")], "end_turn")])
    result = Kernel(cfg, build_registry(cfg), client=client).run_turn("hi")
    assert result.text == "Hello!"
    req = client.requests[0]
    assert req["model"] == "claude-opus-5-5"
    assert req["fallbacks"] == "default"
    assert all(t["eager_input_streaming"] for t in req["tools"])


def test_tool_loop_runs_tools_and_returns_results(cfg):
    client = FakeClient([
        msg([tool_use("t1", "add_task", {"title": "Buy milk"}), tool_use("t2", "system_info", {})], "tool_use"),
        msg([text("Added it.")], "end_turn"),
    ])
    k = Kernel(cfg, build_registry(cfg), client=client)
    result = k.run_turn("remind me to buy milk")
    assert result.text == "Added it." and result.tool_calls == 2
    results = client.requests[1]["messages"][-1]["content"]
    assert [r["tool_use_id"] for r in results] == ["t1", "t2"]  # both in one user message
    assert "Buy milk" in results[0]["content"]


def test_shell_needs_approval(cfg):
    client = FakeClient([
        msg([tool_use("t1", "run_command", {"command": "echo hi"})], "tool_use"),
        msg([text("ok")], "end_turn"),
    ])
    asked = []
    k = Kernel(cfg, build_registry(cfg), client=client, approve=lambda n, d: asked.append(d) or False)
    k.run_turn("say hi")
    res = client.requests[1]["messages"][-1]["content"][0]
    assert asked and res["is_error"] and "declined" in res["content"]


def test_shell_runs_when_approved(cfg):
    client = FakeClient([
        msg([tool_use("t1", "run_command", {"command": "echo hi"})], "tool_use"),
        msg([text("ok")], "end_turn"),
    ])
    Kernel(cfg, build_registry(cfg), client=client, approve=lambda n, d: True).run_turn("say hi")
    assert "hi" in client.requests[1]["messages"][-1]["content"][0]["content"]


def test_invalid_input_is_not_run(cfg):
    client = FakeClient([
        msg([tool_use("t1", "write_file", {"path": "a.txt"})], "tool_use"),
        msg([text("sorry")], "end_turn"),
    ])
    Kernel(cfg, build_registry(cfg), client=client).run_turn("write")
    res = client.requests[1]["messages"][-1]["content"][0]
    assert res["is_error"] and "INVALID_INPUT" in res["content"]
    assert not (cfg.workspace / "a.txt").exists()


def test_truncated_tool_call_is_not_run(cfg):
    client = FakeClient([
        msg([tool_use("t1", "write_file", {"path": "a.txt", "content": "par"})], "max_tokens"),
        msg([text("retrying")], "end_turn"),
    ])
    Kernel(cfg, build_registry(cfg), client=client).run_turn("write")
    assert not (cfg.workspace / "a.txt").exists()
    assert client.requests[1]["messages"][-1]["content"][0]["is_error"]


def test_refusal_drops_the_turn(cfg):
    client = FakeClient([msg([text("Hi")], "end_turn"), msg([], "refusal")])
    k = Kernel(cfg, build_registry(cfg), client=client)
    k.run_turn("hello")
    result = k.run_turn("something declined")
    assert result.stop_reason == "refusal"
    assert len(k.messages) == 2  # first turn kept, refused turn removed
