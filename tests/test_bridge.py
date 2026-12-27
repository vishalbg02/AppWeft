import asyncio
import io
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import jsonschema
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image, UnidentifiedImageError

from appweft import bridge, files, providers
from appweft.api import invoke
from appweft.bridge import Bridge, Task
from appweft.setup import configure_desktop, setup


@pytest.fixture
def project(tmp_path, monkeypatch):
    root = tmp_path / "Demo folder with spaces ü"
    root.mkdir()
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "local"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    return Bridge(root)


def test_conversation(project, monkeypatch):
    calls = []

    def answer(target, kind, prompt, *args):
        calls.append((target, prompt))
        return "BLUE", None

    monkeypatch.setattr(providers, "request", answer)
    first = project.submit([Task(prompt="Pick a color")])
    project.worker()
    second = project.submit(
        [Task(target="claude", prompt="What did I choose?", output="result.md")],
        thread=first["thread"],
    )
    project.worker()
    assert "BLUE" in calls[1][1] and calls[1][0] == "claude"
    assert (project.root / "result.md").read_text() == "BLUE"
    assert project.inspect(second["id"])["state"] == "done"
    assert len(invoke(project, "jobs", {"thread": first["thread"]})) == 2
    with pytest.raises(ValueError):
        Bridge(project.root.parent).inspect(second["id"])


def sample_png():
    return files.encode(Image.new("RGB", (28, 16), "blue"))


@pytest.mark.parametrize("suffix", [".png", ".jpeg", ".jpg", ".webp"])
def test_image_round_trip_without_imagemath(monkeypatch, suffix):
    for name in ("PIL.ImageMath", "PIL._imagingmath"):
        monkeypatch.setitem(sys.modules, name, None)
    encoded = files.encode(Image.new("RGB", (28, 16), "blue"), suffix)
    with Image.open(io.BytesIO(encoded)) as image:
        assert image.format == files.PICTURES[suffix]
    assert files.picture(encoded).size == (28, 16)


def test_tiff_rejected_even_with_supported_attachment_name():
    image = Image.new("I", (3, 2), 42)
    data = io.BytesIO()
    image.save(data, format="TIFF")
    with pytest.raises(UnidentifiedImageError):
        files.extract(Path("renamed.png"), data.getvalue())
    with pytest.raises(ValueError, match="PNG, JPEG or WebP"):
        files.encode(image, ".tiff")


def test_ten_images(project, monkeypatch):
    calls = []

    def generate(target, kind, prompt, images, cancel):
        calls.append((prompt, images))
        return "caption", sample_png()

    monkeypatch.setattr(providers, "request", generate)
    project.presets("blue", {"ratio": "7:4", "folder": "site", "style": "cobalt"})
    tasks = [Task(kind="image", prompt=str(i), output=f"{i}.webp") for i in range(10)]
    job = project.submit(tasks, sample=True, preset="blue", key="batch")
    project.worker()
    assert project.inspect(job["id"])["state"] == "paused"
    first = project.root / "site/0.webp"
    stamp = first.stat().st_mtime_ns
    reopened = Bridge(project.root)
    reopened.control(job["id"], "resume")
    reopened.worker()
    assert first.stat().st_mtime_ns == stamp
    assert len(calls) == 10 and "cobalt" in calls[0][0] and len(calls[1][1]) == 1
    assert (
        reopened.submit(tasks, sample=True, preset="blue", key="batch")["state"]
        == "done"
    )
    items = reopened.inspect(job["id"])["items"]
    assert all((item["width"], item["height"]) == (28, 16) for item in items)
    assert len(list((project.root / "site").glob("*.webp"))) == 10
    assert invoke(project, "preview", {"job": job["id"]})["png"].startswith("iVBOR")
    first.unlink()
    invoke(project, "export", {"job": job["id"], "output": "site/0.webp"})
    assert files.digest(first.read_bytes()) == items[0]["sha256"]


@pytest.mark.parametrize(
    "path",
    [
        "../x",
        "/abs",
        "C:/x",
        "a\\..\\b",
        "//server/name",
        "con.txt",
        "reports/AuX.md",
        "LPT1/image.png",
        "photos/com9.jpg",
        "a:stream",
        "x/./b",
        ".env",
        "x/.git/config",
        "folder/",
        "trailing. ",
        "credentials.json",
    ],
)
def test_paths(project, path):
    with pytest.raises(ValueError):
        files.project_file(project.root, path)


def test_portable_device_prefix(project):
    name = "reports/console.md"
    assert files.project_file(project.root, name) == project.root / name


def test_symlink(project):
    try:
        (project.root / "link").symlink_to(project.state, target_is_directory=True)
    except OSError:
        pytest.skip("Creating a symlink requires Windows developer mode or privilege")
    with pytest.raises(ValueError):
        files.project_file(project.root, "link/out.txt")


def test_inbox(project):
    job = project.submit(
        [Task(prompt="Ready?", target="chatgpt", kind="inbox", output="note.txt")]
    )
    project.worker()
    assert project.inspect(job["id"])["state"] == "waiting"
    project.control(job["id"], "reply", "Yes")
    project.worker()
    assert (project.root / "note.txt").read_text() == "Yes"
    with pytest.raises(ValueError):
        project.control(job["id"], "reply", "Again")


def test_concurrent_idempotency(project, monkeypatch):
    calls = []

    def answer(*args):
        calls.append(1)
        time.sleep(0.05)
        return "one", None

    monkeypatch.setattr(providers, "request", answer)
    with ThreadPoolExecutor(4) as pool:
        jobs = list(
            pool.map(
                lambda _: Bridge(project.root).submit([Task(prompt="once")], key="key"),
                range(8),
            )
        )
        list(pool.map(lambda _: Bridge(project.root).worker(), range(4)))
    assert len({j["id"] for j in jobs}) == len(calls) == 1
    with pytest.raises(ValueError):
        project.submit([Task(prompt="two")], key="key")


def test_changed_input(project):
    path = project.root / "brief.txt"
    path.write_text("old")
    job = project.submit([Task(prompt="read", attachments=["brief.txt"])])
    path.write_text("new")
    project.worker()
    assert "changed" in project.inspect(job["id"])["error"]


def test_existing_output_and_recovery(project, monkeypatch):
    calls = []

    def answer(*args):
        calls.append(1)
        return "new", None

    monkeypatch.setattr(providers, "request", answer)
    path = project.root / "answer.txt"
    job = project.submit([Task(prompt="answer", output=path.name)])
    path.write_text("old")
    project.worker()
    assert project.inspect(job["id"])["state"] == "failed"
    assert path.read_text() == "old"
    path.unlink()
    project.control(job["id"], "resume")
    project.start()
    Bridge(project.root).reconcile()
    assert project.inspect(job["id"])["state"] == "interrupted"
    project.control(job["id"], "resume")
    project.worker()
    assert path.read_text() == "new" and len(calls) == 1


def test_cancel_live_process(project, monkeypatch):
    started = threading.Event()

    def run(target, kind, prompt, images, cancel):
        started.set()
        return providers.run(
            [sys.executable, "-c", "import time; time.sleep(12)"],
            project.root,
            "",
            cancel,
        )

    monkeypatch.setattr(providers, "request", run)
    job = project.submit([Task(prompt="stop")])
    thread = threading.Thread(target=project.worker)
    thread.start()
    assert started.wait(4)
    time.sleep(0.15)
    project.control(job["id"], "cancel")
    thread.join(5)
    assert not thread.is_alive()
    assert project.inspect(job["id"])["state"] == "cancelled"


def test_bad_image(project, monkeypatch):
    monkeypatch.setattr(providers, "request", lambda *_: ("ok", b"this is not a PNG"))
    job = project.submit([Task(prompt="icon", kind="image", output="x.png")])
    project.worker()
    assert project.inspect(job["id"])["state"] == "failed"
    assert not (project.root / "x.png").exists()


def test_desktop(project):
    path = project.root / "config.json"
    path.write_text('{"mcpServers":{"other":{}},"mode":"work"}')
    name, entry = next(iter(setup(project, "config", None)["mcpServers"].items()))
    configure_desktop(path, name, entry, False)
    assert json.loads(path.read_text(encoding="utf8"))["mcpServers"][name] == entry
    configure_desktop(path, name, entry, True)
    assert json.loads(path.read_text()) == {"mcpServers": {"other": {}}, "mode": "work"}
    marketplace = setup(project, "plugin", None)
    assert (Path(marketplace["marketplace"]) / "plugins" / name / ".mcp.json").exists()


def test_mcp_round_trip(project):
    async def connect():
        entry = next(iter(setup(project, "config", None)["mcpServers"].values()))
        params = StdioServerParameters(
            **entry, env={"APPWEFT_DATA": str(project.state.parent / "other host")}
        )
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as session,
        ):
            await session.initialize()
            tools = await session.list_tools()
            reference = Path(__file__).resolve().parents[1] / "demo/tools"
            catalog = json.loads(
                (reference / "catalog.json").read_text(encoding="utf-8")
            )
            examples = json.loads(
                (reference / "examples.json").read_text(encoding="utf-8")
            )
            assert set(catalog) == set(examples) == {t.name for t in tools.tools}
            for tool in tools.tools:
                assert catalog[tool.name] == {
                    "title": tool.title,
                    "description": tool.description,
                    "inputSchema": tool.inputSchema,
                }
                jsonschema.validate(examples[tool.name], tool.inputSchema)
            assert {"submit", "status", "control", "jobs", "preview", "review"} <= {
                t.name for t in tools.tools
            }

            for tool in tools.tools:
                assert tool.title and tool.description and tool.annotations
                assert tool.annotations.readOnlyHint == (
                    tool.name in {"preview", "attachment", "routing"}
                )
                assert tool.annotations.idempotentHint == (
                    tool.name in {"preview", "attachment", "routing", "export"}
                )
                if tool.name == "export":
                    assert tool.annotations.destructiveHint is False
                    assert tool.annotations.openWorldHint is False
                for schema in [
                    tool.inputSchema,
                    *tool.inputSchema.get("$defs", {}).values(),
                ]:
                    for name, prop in schema.get("properties", {}).items():
                        assert prop.get("description"), (tool.name, name)
            for tool in tools.tools:
                if tool.name in {"preview", "attachment", "desktop_mode"}:
                    continue
                assert tool.outputSchema, tool.name
                for schema in [
                    tool.outputSchema,
                    *tool.outputSchema.get("$defs", {}).values(),
                ]:
                    for name, field in schema.get("properties", {}).items():
                        assert field.get("description"), (tool.name, name)
            plan = next(t for t in tools.tools if t.name == "asset_plan")
            assert {"id", "thread", "state"} <= set(plan.outputSchema["properties"])
            schemas = {t.name: t.inputSchema for t in tools.tools}
            assert schemas["preview"]["properties"]["index"]["minimum"] == 0
            assert schemas["submit"]["properties"]["tasks"]["maxItems"] == 100
            assert "routing" in schemas
            assert {"model", "effort", "mode", "min_remaining"} <= set(
                schemas["ask_chatgpt"]["properties"]
            )
            for unsupported in ("chat", "work"):
                reply = await session.call_tool(
                    "ask_chatgpt",
                    {"prompt": "Must not send", "mode": unsupported, "wait": 0},
                )
                assert reply.isError
            assert project.inspect() == []

            async def call(name, /, **kw):
                reply = await session.call_tool(name, kw)
                assert not reply.isError, reply.content
                return reply.structuredContent

            assert await call("jobs") == {"result": []}
            assert await call("presets") == {}
            assert (await call("presets", name="paper", value={"ratio": "1:1"}))[
                "paper"
            ]["ratio"] == "1:1"
            submitted = await call(
                "submit",
                tasks=[
                    {
                        "prompt": "Hello",
                        "kind": "inbox",
                        "target": "claude",
                        "output": "reply.md",
                    }
                ],
            )
            job = submitted["id"]
            pending = await call("status", job=job, wait=10)
            assert pending["state"] == "waiting"
            assert pending == project.inspect(job)
            waiting = await call("jobs", state="waiting")
            assert waiting["result"][0]["id"] == job
            await call("control", job=job, action="reply", answer="received")
            assert (await call("status", job=job, wait=10))["state"] == "done"
            assert project.inspect(job)["items"][0]["answer"] == "received"
            saved = await call("export", job=job, output="copy.md")
            copy = project.root / "copy.md"
            before = copy.stat().st_mtime_ns
            assert await call("export", job=job, output="copy.md") == saved
            assert copy.stat().st_mtime_ns == before
            copy.write_text("edited")
            conflict = await session.call_tool(
                "export", {"job": job, "output": "copy.md"}
            )
            assert conflict.isError
            assert copy.read_text() == "edited"

    asyncio.run(connect())


def test_registered_client_paths(project, monkeypatch):
    import subprocess

    # Stand in for both native clients with a known --version command.
    for client in ("CODEX", "CLAUDE"):
        monkeypatch.setenv("APPWEFT_" + client, sys.executable)
    entry = next(iter(setup(project, "config", None)["mcpServers"].values()))
    for client in ("CODEX", "CLAUDE"):
        monkeypatch.delenv("APPWEFT_" + client)
    monkeypatch.setenv("PATH", "")
    monkeypatch.setenv("USERPROFILE", str(project.root))
    monkeypatch.setenv("APPDATA", str(project.root))
    output = subprocess.check_output([entry["command"], *entry["args"][:-1], "doctor"])
    info = json.loads(output)
    for client in ("codex", "claude"):
        assert info[client]["version"].startswith("Python ")
        assert not info[client]["authenticated"]


def test_job_filters_precede_limit(project):
    waiting = project.submit([Task(kind="inbox", prompt="First")])
    project.worker()
    newer = project.submit([Task(prompt="Second")])
    assert (
        invoke(project, "jobs", {"limit": 1, "state": "waiting"})[0]["id"]
        == waiting["id"]
    )
    assert (
        invoke(project, "jobs", {"thread": newer["thread"], "state": "waiting"}) == []
    )
    assert invoke(project, "jobs", {"state": "queued"})[0]["id"] == newer["id"]
    for name, params in [
        ("preview", {"index": -1, "job": waiting["id"]}),
        ("jobs", {"state": "typo"}),
        ("jobs", {"limit": 0}),
        ("status", {"job": waiting["id"], "wait": -1}),
    ]:
        with pytest.raises(ValueError):
            invoke(project, name, params)


def test_export_retry_preserves_identical_and_conflicting_files(project, monkeypatch):
    monkeypatch.setattr(providers, "request", lambda *_: ("blue", None))
    job = project.submit(
        [Task(prompt="Pick"), Task(prompt="Repeat", output="color.md")]
    )
    project.worker()
    args = {"job": job["id"], "index": 1, "output": "copy.md"}
    original = invoke(project, "export", args)
    copy = project.root / "copy.md"
    stamp = copy.stat().st_mtime_ns
    assert invoke(project, "export", args) == original
    assert copy.stat().st_mtime_ns == stamp
    copy.write_bytes(b"keep my edits")
    with pytest.raises(FileExistsError, match="Different file"):
        invoke(project, "export", args)
    assert copy.read_bytes() == b"keep my edits"
    restored = invoke(project, "export", {**args, "output": "restored.md"})
    assert restored["sha256"] == original["sha256"]
    assert (project.root / "restored.md").read_bytes() == b"blue"


def test_preset_replacement_resets_omitted_fields(project):
    invoke(
        project,
        "presets",
        {"name": "Shop", "value": {"ratio": "3:2", "style": "ink", "folder": "art"}},
    )
    update = {"name": "Shop", "value": {"style": "paper"}}
    expected = {"Shop": {"ratio": "", "style": "paper", "folder": ""}}
    assert invoke(project, "presets", update) == expected
    assert invoke(project, "presets", update) == expected
    with pytest.raises(ValueError):
        invoke(project, "presets", {"name": "Shop", "value": {"ratio": "invalid"}})
    assert invoke(project, "presets", {}) == expected
