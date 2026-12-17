"""Request routing contracts. No network, signed-in clients or provider calls."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from playwright.sync_api import expect, sync_playwright
from test_ui import running

from appweft import bridge, desktop, files, providers, routing
from appweft.api import invoke
from appweft.bridge import Bridge, Task
from appweft.dashboard import dashboard


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    return Bridge(tmp_path)


def test_retry_compatibility(project):
    task = Task(prompt="check", target="chatgpt")
    old = {
        "prompt": "check",
        "target": "chatgpt",
        "kind": "text",
        "attachments": [],
        "output": "",
        "region": None,
    }
    job = project.submit([task], key="receipt")
    assert job["signature"] == files.digest(
        json.dumps([[old], "", "", False], sort_keys=True).encode()
    )
    assert project.submit([task], key="receipt")["id"] == job["id"]
    for change in (
        {"model": "test-model"},
        {"effort": "high"},
        {"mode": "temporary"},
        {"min_remaining": 10},
    ):
        with pytest.raises(ValueError, match="key"):
            project.submit([Task(**old, **change)], key="receipt")


@pytest.mark.parametrize(
    ("op", "settings"),
    [
        ("ask_chatgpt", {"mode": "chat"}),
        ("ask_chatgpt", {"mode": "work"}),
        ("ask_claude", {"mode": "cowork"}),
        ("ask_claude", {"mode": "saved"}),
        ("ask_chatgpt", {"model": "--profile"}),
        ("ask_claude", {"model": "foo bar"}),
        ("ask_chatgpt", {"effort": "high\nkey=true"}),
        ("ask_claude", {"effort": "ultra"}),
        ("ask_claude", {"model": "haiku", "effort": "high"}),
        ("ask_chatgpt", {"mode": "temporary", "min_remaining": 5}),
        ("ask_chatgpt", {"min_remaining": True}),
        ("ask_chatgpt", {"min_remaining": 101}),
        ("ask_chatgpt", {"min_remaining": -1}),
        ("ask_claude", {"min_remaining": 10}),
    ],
)
def test_reject_before_queue(project, op, settings):
    with pytest.raises(ValueError):
        invoke(project, op, dict(prompt="must never send", wait=0, **settings))
    assert not project.inspect()


def test_batch_validation_is_atomic(project):
    for task in (
        Task(prompt="two", target="codex", mode="saved"),
        Task(prompt="two", kind="inbox", effort="high"),
    ):
        with pytest.raises(ValueError):
            project.submit([Task(prompt="one"), task])
        assert not project.inspect()


def test_temporary_clients_use_distinct_arguments(project, monkeypatch):
    calls = []
    monkeypatch.setattr(providers, "command", lambda name: [name])

    def run(args, folder, prompt, cancelled):
        calls.append(args)
        if args[0] == "claude":
            return [{"result": "Claude reply"}]
        return [
            {
                "type": "item.completed",
                "item": {"type": "agent_message", "text": "Codex reply"},
            },
            {"type": "turn.completed"},
        ]

    monkeypatch.setattr(providers, "run", run)
    job = invoke(
        project,
        "ask_chatgpt",
        {
            "mode": "temporary",
            "model": "gpt-test",
            "effort": "medium",
            "prompt": "one",
            "wait": 0,
        },
    )
    project.worker()
    follow = invoke(
        project,
        "ask_claude",
        {
            "model": "sonnet",
            "effort": "low",
            "prompt": "two",
            "thread": job["thread"],
            "wait": 0,
        },
    )
    project.worker()
    a, b = calls
    assert "--ephemeral" in a and a[a.index("--model") + 1] == "gpt-test"
    assert 'model_reasoning_effort="medium"' in a
    assert b[b.index("--model") + 1] == "sonnet" and b[b.index("--effort") + 1] == "low"
    assert "--no-session-persistence" in b and "--restricted" in b
    assert project.inspect(job["id"])["items"][0]["target"] == "codex"
    assert project.inspect(follow["id"])["state"] == "done"


def fake_server(monkeypatch, usage, *, wrong_model=False):
    calls = []
    s = desktop.AppServer.__new__(desktop.AppServer)
    s.pending = []
    monkeypatch.setattr(s, "initialize", lambda: None)

    def call(method, **params):
        calls.append((method, params))
        if method == "account/rateLimits/read":
            return usage
        if method == "model/list":
            if not params.get("cursor"):
                return {
                    "data": [{"id": "private", "hidden": True}],
                    "nextCursor": "second",
                }
            return {
                "data": [
                    {
                        "model": "gpt-test",
                        "isDefault": True,
                        "supportedReasoningEfforts": [{"reasoningEffort": "high"}],
                    }
                ]
            }
        if method == "config/read":
            return {"config": {}}
        if method in {"thread/start", "thread/resume"}:
            return {
                "thread": {"id": "local-thread-01"},
                "model": "different" if wrong_model else params.get("model"),
                "modelProvider": "openai",
                "sandbox": {"type": "readOnly"},
            }
        if method == "mcpServerStatus/list":
            return {"data": []}
        if method == "turn/start":
            s.pending.append(
                {
                    "method": "turn/completed",
                    "params": {
                        "threadId": "local-thread-01",
                        "turn": {"id": "turn", "status": "completed"},
                    },
                }
            )
            return {"turn": {"id": "turn"}}
        raise AssertionError(method)

    monkeypatch.setattr(s, "call", call)
    return s, calls


@pytest.mark.parametrize(
    "raw",
    [
        {},
        {"ordinaryUsageAllowed": True, "rateLimits": {}},
        {"ordinaryUsageAllowed": False, "rateLimits": {"primary": {"usedPercent": 0}}},
        {"rateLimits": {"primary": {"usedPercent": 0}}},
        {
            "ordinaryUsageAllowed": True,
            "rateLimits": {"primary": {"usedPercent": False}},
        },
        {"ordinaryUsageAllowed": True, "rateLimits": {"primary": {"usedPercent": 100}}},
        {
            "ordinaryUsageAllowed": True,
            "rateLimits": {
                "primary": {"usedPercent": 0},
                "secondary": {"usedPercent": 90},
            },
        },
        {
            "ordinaryUsageAllowed": True,
            "rateLimits": {"limitId": "other", "primary": {"usedPercent": 0}},
        },
    ],
)
def test_reserve_blocks_before_thread(tmp_path, monkeypatch, raw):
    s, calls = fake_server(monkeypatch, raw)
    with pytest.raises(RuntimeError, match="No prompt sent"):
        s.open(tmp_path, None, "text", min_remaining=10)
    assert calls == [("account/rateLimits/read", {})]


@pytest.mark.parametrize("previous", [None, "local-thread-01"])
def test_saved_model_and_private_usage(tmp_path, monkeypatch, previous):
    raw = {
        "accountId": "not-for-export",
        "ordinaryUsageAllowed": True,
        "rateLimitsByLimitId": {
            "codex": {
                "primary": {"usedPercent": 15, "resetsAt": 123},
                "credits": {"balance": "private"},
            }
        },
    }
    s, calls = fake_server(monkeypatch, raw)
    assert routing.usage(s) == {
        "allowed": True,
        "windows": [
            {"window": "primary", "remaining": 85, "minutes": None, "resets_at": 123}
        ],
    }
    assert [m["id"] for m in routing.models(s)] == ["gpt-test"]
    thread = s.open(
        tmp_path, previous, "text", model="gpt-test", effort="high", min_remaining=10
    )
    s.turn(thread, [])
    start = dict(calls)["thread/resume" if previous else "thread/start"]
    assert start["model"] == "gpt-test" and start["sandbox"] == "read-only"
    assert dict(calls)["turn/start"] == {
        "threadId": thread,
        "model": "gpt-test",
        "effort": "high",
        "input": [],
    }
    assert routing.selection(s, "", "high") == {"model": "gpt-test", "effort": "high"}


def test_model_mismatch_never_sends(tmp_path, monkeypatch):
    s, calls = fake_server(monkeypatch, {}, wrong_model=True)
    for settings in (
        {"model": "private"},
        {"model": "gpt-test", "effort": "low"},
        {"model": "gpt-test"},
    ):
        with pytest.raises((ValueError, RuntimeError)):
            s.open(tmp_path, None, "text", **settings)
    assert all(name != "turn/start" for name, _ in calls)


def test_dashboard_options(project, monkeypatch):
    available = {"available": True, "source": "desktop"}
    monkeypatch.setattr(
        "appweft.clients.availability",
        lambda: {"codex": available, "claude": available},
    )
    monkeypatch.setattr(
        "appweft.clients.discover", lambda _: SimpleNamespace(source="desktop")
    )
    monkeypatch.setattr(
        desktop,
        "capabilities",
        lambda _: {
            "models": [{"id": "gpt-test", "efforts": ["low", "high"], "default": True}],
            "usage": {"allowed": True, "windows": [{"minutes": 300, "remaining": 23}]},
        },
    )
    http, url = dashboard(project, 0)
    with running(http), sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.set_default_timeout(5000)
        page.goto(url)
        page.locator("#compose").click()
        page.locator(".routing summary").click()
        page.get_by_text("Load models & usage").click()
        expect(page.locator(".usage-windows")).to_contain_text("23% left")
        page.locator("[name=model]").fill("gpt-test")
        page.locator("[name=effort]").select_option("high")
        page.locator("[name=min_remaining]").fill("15")
        page.locator("[name=target]").select_option("claude")
        expect(page.locator("[name=model]")).to_have_value("")
        expect(page.locator("[name=effort]")).to_have_value("")
        expect(page.locator("[name=min_remaining]")).to_be_hidden()
        expect(page.locator(".usage-windows")).to_be_empty()
        page.locator("[name=model]").fill("sonnet")
        page.locator("[name=effort]").select_option("low")
        page.locator("[name=prompt]").fill("Hello")
        assert page.locator("dialog").evaluate("e => e.scrollWidth <= e.clientWidth")
        page.locator("#send").click()
        expect(page.locator("dialog")).not_to_be_visible()
        item = project.inspect()[0]["items"][0]
        assert (item["model"], item["effort"], item["min_remaining"]) == (
            "sonnet",
            "low",
            0,
        )
        browser.close()


def test_guarded_batch_pauses_and_resumes_only_pending_items(project, monkeypatch):
    attempts = []
    permitted = False

    def respond(folder, previous, kind, prompt, images, cancelled, **options):
        attempts.append((previous, options))
        if options.get("min_remaining") and not permitted:
            raise routing.ReserveStop("No prompt sent.")
        return "OK", None, "thread-for-test"

    monkeypatch.setattr(desktop, "request", respond)
    job = project.submit(
        [
            Task(target="chatgpt", prompt="One", output="first.md"),
            Task(
                target="chatgpt",
                prompt="Two",
                output="second.md",
                min_remaining=20,
                model="gpt-test",
                effort="high",
            ),
        ]
    )
    project.worker()
    paused = project.inspect(job["id"])
    assert paused["state"] == "paused"
    assert [i["state"] for i in paused["items"]] == ["done", "pending"]
    assert not (project.root / "second.md").exists()
    permitted = True
    project.control(job["id"], "resume")
    project.worker()
    assert len(attempts) == 3
    assert (
        attempts[1]
        == attempts[2]
        == (
            "thread-for-test",
            {"min_remaining": 20, "model": "gpt-test", "effort": "high"},
        )
    )
    assert project.inspect(job["id"])["state"] == "done"
    assert (project.root / "second.md").read_text() == "OK"
