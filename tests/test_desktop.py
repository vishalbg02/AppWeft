"""Protocol fixtures for the local desktop transport. No account, keys or network."""

import base64
import sys

import pytest
from PIL import Image

from appweft import bridge, desktop, files, providers
from appweft.api import invoke
from appweft.bridge import Bridge


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    monkeypatch.setenv("OPENAI_API_KEY", "test-sentinel")
    stub = tmp_path / "appserver.py"
    stub.write_text(
        """
import os,sys,json
assert 'OPENAI_API_KEY' not in os.environ
def send(**kwargs): print(json.dumps(kwargs),flush=True)
for line in sys.stdin:
    msg=json.loads(line)
    m=msg.get("method")
    p=msg.get("params",{})
    tid="desktop-session-id"
    if "id" not in msg:continue
    if m=="initialize":r={}
    elif m=="account/read":r={"account":{"type":os.getenv("ACCOUNT_TYPE","chatgpt")}}
    elif m=="config/read":r={"config":{"mcp_servers":{"loop":{}}}}
    elif m in ("thread/start","thread/resume"):
        assert p["config"]["mcp_servers.loop.enabled"] is False
        assert p["sandbox"]=="read-only"
        if m=="thread/resume":assert p["threadId"]==tid
        resumed=m=="thread/resume"
        r={"thread":{"id":tid},"sandbox":{"type":"readOnly"},"modelProvider":"openai"}
    elif m=="mcpServerStatus/list":
        r={"data":[{"runtimeStatus":os.getenv("MCP_STATUS","disabled")}]}
    elif m=="turn/start":
        assert p['threadId']==tid
        r={"turn":{"id":"turn"}}
        for t, turn, text in [(tid,"other","wrong"),("other","turn","wrong"),(tid,"turn","continued" if resumed else "hello")]:
            send(method="item/completed",params={"turnId":turn,"threadId":t,"item":{"type":"agentMessage","text":text}})
        send(method="turn/completed",params={"threadId":tid,"turn":{"id":"turn","status":"completed"}})
    else: raise ValueError(m)
    send(id=msg["id"],result=r)
""",
        encoding="utf8",
    )
    monkeypatch.setattr(providers, "command", lambda _: [sys.executable, str(stub)])
    return Bridge(tmp_path)


def test_automatic_handoff(project, monkeypatch):
    first = invoke(
        project, "ask_chatgpt", {"prompt": "hello", "key": "retry", "wait": 0}
    )
    project.worker()
    answer = invoke(project, "ask_chatgpt", {"prompt": "hello", "key": "retry"})
    assert answer["state"] == "done"
    assert answer["items"][0]["answer"] == "hello"
    assert answer["items"][0]["desktop_url"] == "codex://threads/desktop-session-id"

    def respond(target, kind, prompt, *args):
        assert target == "claude" and "hello" in prompt
        return "received", None

    monkeypatch.setattr(providers, "request", respond)
    second = invoke(
        project,
        "ask_claude",
        {"prompt": "verify", "thread": first["thread"], "wait": 0},
    )
    project.worker()
    assert project.inspect(second["id"])["items"][0]["answer"] == "received"
    follow = invoke(
        project,
        "ask_chatgpt",
        {
            "prompt": "Continue",
            "thread": first["thread"],
            "wait": 0,
            "output": "result.md",
        },
    )
    Bridge(project.root).worker()
    assert project.inspect(follow["id"])["state"] == "done"
    assert (project.root / "result.md").read_text() == "continued"


@pytest.mark.parametrize(
    ("name", "value", "message"),
    [
        ("ACCOUNT_TYPE", "apiKey", "ChatGPT sign-in required"),
        ("MCP_STATUS", "ready", "Other MCP servers remain enabled"),
    ],
)
def test_no_fallback(project, monkeypatch, name, value, message):
    monkeypatch.setenv(name, value)
    job = invoke(project, "ask_chatgpt", {"prompt": "private", "wait": 0})
    project.worker()
    status = project.inspect(job["id"])
    assert status["state"] == "failed" and message in status["error"]


def test_desktop_files(tmp_path):
    png = files.encode(Image.new("RGB", (25, 15), "red"))
    item = {"type": "imageGeneration", "result": base64.b64encode(png).decode()}
    assert desktop.output("test", "image", [item]) == ("", png)
    with pytest.raises(RuntimeError):
        desktop.output("test", "image", [item, item])
    with pytest.raises(ValueError):
        desktop.output(
            "test", "image", [dict(item, savedPath=str(tmp_path / "elsewhere.png"))]
        )
    with pytest.raises(RuntimeError):
        desktop.output(
            "test", "research", [{"type": "agentMessage", "text": "unverified"}]
        )
    assert desktop.output(
        "test",
        "research",
        [{"type": "webSearch"}, {"type": "agentMessage", "text": "ok"}],
    ) == ("ok", None)


def test_interrupt_targets_current_turn(monkeypatch):
    server = desktop.AppServer.__new__(desktop.AppServer)
    server.sequence = 5
    server.pending = []
    sent = []

    def interrupt():
        raise InterruptedError()

    monkeypatch.setattr(server, "call", lambda *a, **kw: {"turn": {"id": "turn-4"}})
    monkeypatch.setattr(server, "receive", interrupt)
    monkeypatch.setattr(server, "send", sent.append)
    with pytest.raises(InterruptedError):
        server.turn("own-thread", [])
    assert sent == [
        {
            "method": "turn/interrupt",
            "params": {"threadId": "own-thread", "turnId": "turn-4"},
            "id": 6,
        }
    ]
