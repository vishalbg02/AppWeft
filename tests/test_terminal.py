"""CLI, dashboard and MCP must see the same jobs and artifacts."""

import io
import json
import os
import sys
from types import SimpleNamespace

import pytest
from PIL import Image

from appweft import bridge, desktop, files, providers, terminal
from appweft.__main__ import main
from appweft.api import invoke, operations
from appweft.bridge import Bridge


@pytest.fixture
def project(tmp_path, monkeypatch):
    root = tmp_path / "Shared project ü"
    root.mkdir()
    monkeypatch.chdir(root)
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    for key in ("CLAUDE", "CODEX", "NODE", "RUNTIME", "ENABLE_MODES"):
        monkeypatch.delenv("APPWEFT_" + key, raising=False)
    instance = Bridge(root)
    monkeypatch.setattr(bridge, "launch", lambda root: instance.worker())
    return instance


@pytest.fixture
def cli(project, monkeypatch, capsys):
    def run(*args, stdin="", code=0):
        monkeypatch.setattr(sys, "argv", ["appweft", *args])
        monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
        try:
            main()
        except SystemExit as exc:
            actual = exc.code
        else:
            actual = 0
        result = capsys.readouterr()
        assert actual == code, result
        return result.out.strip(), result.err.strip()

    return run


def test_tools_and_shared_views(project, cli):
    assert set(json.loads(cli("tools")[0])) == set(operations(project))
    assert json.loads(cli("workspace")[0])["path"] == str(project.root)
    assert json.loads(cli("--runtime", "terminal", "runtimes")[0]) == json.loads(
        cli("runtimes", "--runtime", "terminal")[0]
    )
    assert json.loads(cli("overview")[0]) == []
    assert cli("ask", "--help")[0].count("--thread") == 2
    assert json.loads(cli("call", "presets", "-", stdin="{}")[0]) == {}


def test_ask_and_continue(project, cli, monkeypatch):
    def saved(folder, previous, kind, prompt, images, cancelled, **options):
        assert previous is None and "brief body" in prompt
        assert options == {"model": "sample", "effort": "low", "min_remaining": 15}
        return "BLUE", None, "original"

    monkeypatch.setattr(desktop, "request", saved)
    (project.root / "brief.md").write_text("brief body")
    cmd = (
        "ask",
        "codex",
        "-",
        "--attach",
        "brief.md",
        "--model",
        "sample",
        "--effort",
        "low",
        "--min-remaining",
        "15",
        "--key",
        "unique",
    )
    out, err = cli(*cmd, stdin="read this")
    first = project.inspect()[0]
    assert out == "BLUE" and first["thread"] in err and first["id"] in err
    assert cli(*cmd, "--detach", stdin="read this") == (first["id"], "")
    assert len(project.inspect()) == 1

    def answer(target, kind, prompt, *args):
        assert target == "claude" and "BLUE" in prompt
        return "green ü", None

    monkeypatch.setattr(providers, "request", answer)
    out, err = cli(
        "ask",
        "claude",
        "and now?",
        "--thread",
        first["thread"],
        "--output",
        "reply.txt",
        "--json",
    )
    second = json.loads(out)
    assert not err and second["thread"] == first["thread"]
    assert cli("wait", second["id"])[0] == "green ü"
    assert (project.root / "reply.txt").read_text(encoding="utf8") == "green ü"
    assert json.loads(cli("overview")[0])[0]["files"][0]["name"] == "reply.txt"
    cli("export", second["id"], "copy.txt")
    assert (project.root / "copy.txt").read_bytes() == (
        project.root / "reply.txt"
    ).read_bytes()
    cli("export", second["id"], "copy.txt")  # Identical content is idempotent.
    (project.root / "copy.txt").write_text("user edits")
    cli("export", second["id"], "copy.txt", code=1)
    assert (project.root / "copy.txt").read_text() == "user edits"


def test_batch_sample_and_resume(project, cli, monkeypatch):
    prompts = []

    def generate(target, kind, prompt, *args):
        assert target == "codex" and kind == "image"
        prompts.append(prompt)
        return "made", files.encode(Image.new("RGB", (14, 20)))

    monkeypatch.setattr(providers, "request", generate)
    project.presets("site", {"folder": "assets"})
    tasks = project.root / "images.txt"
    tasks.write_text("a.png | blue | green\n\nb.png | orange", encoding="utf-8-sig")
    out, err = cli(
        "batch",
        str(tasks),
        "--sample",
        "--preset",
        "site",
        "--mode",
        "temporary",
        code=2,
    )
    assert not out and "14x20" in err and "resume" in err
    job = project.inspect()[0]["id"]
    assert len(prompts) == 1 and "blue | green" in prompts[0]
    cli("resume", job)
    assert json.loads(cli("wait", job, "--json")[0])["state"] == "done"
    assert len(prompts) == 2 and (project.root / "assets" / "b.png").is_file()
    assert "png" in json.loads(cli("call", "preview", json.dumps({"job": job}))[0])


def test_pending_and_interrupt(project, cli, monkeypatch):
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    out, err = cli("ask", "claude", "test", "--timeout", "0", code=2)
    job = project.inspect()[0]["id"]
    assert not out and f"wait {job}" in err

    def interrupt(_):
        raise KeyboardInterrupt

    monkeypatch.setattr(terminal.time, "sleep", interrupt)
    assert job in cli("wait", job, code=130)[1]
    assert json.loads(cli("pause", job)[0])["state"] == "paused"
    cli("cancel", job)
    assert json.loads(cli("wait", job, "--json", code=1)[0])["state"] == "cancelled"
    assert len(project.inspect()) == 1


def test_inbox(project, cli):
    job = invoke(project, "submit", {"tasks": [{"kind": "inbox", "prompt": "color?"}]})[
        "id"
    ]
    assert "reply" in cli("wait", job, code=2)[1]
    cli("reply", job, "-", stdin="orange")
    assert cli("wait", job)[0] == "orange"


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (["ask", "claude", "hello", "--mode", "saved"], 1),
        (["ask", "codex", "hello", "--mode", "chat"], 2),
        (["ask", "codex", "hello", "--timeout", "-1"], 1),
        (["ask", "codex", "-"], 1),
        (["ask", "claude", "hello", "--kind", "image", "--output", "a.png"], 1),
        (["ask", "codex", "hello", "--output", "../test.txt"], 1),
        (["ask", "claude", "hello", "--min-remaining", "10"], 1),
        (["models", "claude", "--usage"], 1),
        (["batch", "-"], 1),
        (["wait", "missing", "--model", "example"], 2),
    ],
)
def test_reject_before_queue(project, cli, args, code):
    cli(*args, code=code, stdin="ok.png | valid\ninvalid" if args[0] == "batch" else "")
    assert not project.inspect()


def test_no_secret_inheritance_or_terminal_escapes(project, cli, monkeypatch):
    for key in (
        "OPENAI_API_KEY",
        "CODEX_API_KEY",
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
    ):
        monkeypatch.setenv(key, "sentinel")
        assert key not in providers.client_env() and os.environ[key] == "sentinel"
    monkeypatch.setattr(
        providers, "request", lambda *args: ("\x1b]8;;x\x07OK\r\x9b", None)
    )
    assert cli("ask", "claude", "example")[0] == "]8;;xOK"


def test_runtime_kept_per_job(project, cli, monkeypatch):
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    observed = []

    def discover(name, *, mode=None):
        observed.append((name, mode))
        return SimpleNamespace(command=["fixture"])

    monkeypatch.setattr(providers, "discover", discover)

    def request(target, *args):
        providers.command(target)
        return "ok", None

    monkeypatch.setattr(providers, "request", request)
    for mode in ("terminal", "desktop"):
        cli("--runtime", mode, "ask", "claude", "hello", "--detach")
    monkeypatch.setenv("APPWEFT_RUNTIME", "auto")
    project.worker()
    assert observed == [("claude", "terminal"), ("claude", "desktop")]
    job, _ = cli("ask", "claude", "different installation", "--detach")
    monkeypatch.setenv("APPWEFT_CLAUDE", "different")
    project.worker()
    assert "settings changed" in project.inspect(job)["error"]
    assert len(observed) == 2
