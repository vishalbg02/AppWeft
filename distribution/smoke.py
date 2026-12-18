"""Exercise the shipped executable in a moved path without client credentials."""

import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image
from playwright.async_api import async_playwright, expect


async def check_dashboard(exe, project, env):
    """Verify the unpacked executable serves the real UI and previous MCP output."""
    server = await asyncio.create_subprocess_exec(
        str(exe),
        "dashboard",
        "--no-open",
        cwd=project,
        env=env,
        stdout=asyncio.subprocess.PIPE,
    )
    try:
        url = (await asyncio.wait_for(server.stdout.readline(), 30)).decode().strip()
        assert url.startswith("http://127.0.0.1:") and "/#" in url
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                **(
                    {}
                    if Path(p.chromium.executable_path).exists()
                    else {"channel": "chrome"}
                )
            )
            page = await browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on(
                "response",
                lambda r: errors.append(r.status) if r.status >= 400 else None,
            )
            await page.goto(url)
            await expect(page.locator("#project")).to_have_text(project.name)
            await page.locator(".file").first.click()
            await expect(page.locator(".inspect pre")).to_have_text("Orange")
            async with page.expect_download() as download:
                await page.locator("#send").click()
            assert (await (await download.value).path()).read_bytes() == b"Orange"
            assert not errors, errors
            await browser.close()
            print("Packaged dashboard, shared MCP history and download verified.")
    finally:
        if server.returncode is None:
            server.terminate()
        await server.wait()


async def check(base, extension=None):
    project = base / "Demo project ü"
    project.mkdir()
    exe = base / "appweft" / ("appweft.exe" if os.name == "nt" else "appweft")
    env = {**os.environ, "APPWEFT_DATA": str(base / "private")}
    env.pop("APPWEFT_ENABLE_MODES", None)
    if sys.platform == "darwin" and os.environ.get("APPWEFT_BUILD_MODES") == "1":
        helper = exe.parent / "App Weft Sidebar.app"
        await asyncio.to_thread(
            subprocess.run,
            ["/usr/bin/codesign", "--verify", "--strict", helper],
            check=True,
        )
        listed = await asyncio.to_thread(
            subprocess.run,
            [exe, "tools"],
            cwd=project,
            capture_output=True,
            check=True,
            env={**env, "APPWEFT_ENABLE_MODES": "1", "APPWEFT_RUNTIME": "auto"},
        )
        assert "desktop_mode" in json.loads(listed.stdout)
        print("Verified optional Mac helper signature and tool registration.")
    result = await asyncio.to_thread(
        subprocess.run,
        [str(exe), "config"],
        capture_output=True,
        cwd=project,
        check=True,
        env=env,
    )
    entry = next(iter(json.loads(result.stdout)["mcpServers"].values()))
    assert Path(entry["command"]).samefile(exe)
    if extension:
        config = extension["server"]["mcp_config"]
        entry = {
            "command": config["command"].replace("${__dirname}", str(base)),
            "args": [
                arg.replace("${user_config.project}", str(project))
                for arg in config["args"]
            ],
        }
        assert Path(entry["command"]).samefile(exe)
    image = project / "sample.png"
    Image.new("RGB", (12, 18), "orange").save(image)
    params = StdioServerParameters(**entry, env=env, cwd=project)
    async with (
        stdio_client(params) as (reader, writer),
        ClientSession(reader, writer) as session,
    ):
        await session.initialize()
        tools = {tool.name for tool in (await session.list_tools()).tools}
        assert len(tools) == 13
        assert {
            "ask_claude",
            "ask_chatgpt",
            "submit",
            "control",
            "status",
            "routing",
        } <= tools

        async def call(tool, **kw):
            result = await session.call_tool(tool, kw)
            assert not result.isError, result.content
            return result

        # Exercise the packaged browser driver through the actual MCP event loop.
        site = base / "fixture"
        site.mkdir()
        (site / "index.html").write_text('<img alt="Cover">', encoding="utf-8")
        with ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=site)
        ) as http:
            thread = threading.Thread(target=http.serve_forever, daemon=True)
            thread.start()
            try:
                review = await call(
                    "review",
                    url=f"http://127.0.0.1:{http.server_port}/",
                    candidates=["sample.png"],
                )
            finally:
                http.shutdown()
                thread.join()
        shots = review.structuredContent["previews"]
        assert [shot["width"] for shot in shots] == [1440, 1440, 390, 390]
        for shot in shots:
            with Image.open(project / shot["output"]) as bitmap:
                assert bitmap.width == shot["width"]
                if shot["candidate"]:
                    assert bitmap.getpixel((10, 10))[:3] == (255, 165, 0)
        print("Packaged MCP page capture and both candidate previews verified.")

        response = await call(
            "submit",
            tasks=[
                {
                    "kind": "inbox",
                    "target": "chatgpt",
                    "prompt": "Color?",
                    "attachments": ["sample.png"],
                    "output": "answer.md",
                }
            ],
        )
        job = response.structuredContent["id"]
        assert (await call("status", job=job, wait=20)).structuredContent[
            "state"
        ] == "waiting"
        assert (await call("attachment", job=job, name="sample.png")).content[
            0
        ].type == "image"
        await call("control", job=job, action="reply", answer="Orange")
        assert (await call("status", job=job, wait=20)).structuredContent[
            "state"
        ] == "done"
        assert (project / "answer.md").read_bytes() == b"Orange"
        print(
            "Portable MCP, queue worker, image attachment and project output verified."
        )

    def terminal(*args, code=0):
        process = subprocess.run(
            [exe, *args],
            cwd=project,
            env=env,
            capture_output=True,
            timeout=35,
            check=False,
        )
        assert process.returncode == code, process.stderr
        return process.stdout

    assert terminal("wait", job).strip() == b"Orange"
    assert json.loads(terminal("overview"))[0]["id"] == job
    terminal("export", job, "second.md")
    assert (project / "second.md").read_bytes() == b"Orange"
    terminal("ask", "codex", "unsupported", "--mode", "work", code=2)
    assert len(json.loads(terminal("overview"))) == 1
    print("PASS packaged terminal controls and export")
    if extension:
        print("Native extension manifest launched MCP with a selected project.")
    else:
        await check_dashboard(exe, project, env)


if __name__ == "__main__":
    (archive,) = Path("dist").glob(
        f"App-Weft-0.4.4-{'macOS' if sys.platform == 'darwin' else 'Windows'}-*.zip"
    )
    with tempfile.TemporaryDirectory(prefix="App Weft ") as folder:
        base = Path(folder)
        if sys.platform == "darwin":
            subprocess.run(["ditto", "-x", "-k", str(archive), folder], check=True)
        else:
            shutil.unpack_archive(archive, folder)
        asyncio.run(check(base))

    with tempfile.TemporaryDirectory(prefix="App Weft extension ") as folder:
        base = Path(folder)
        bundle = archive.with_suffix(".mcpb")
        with zipfile.ZipFile(bundle) as z:
            spec = json.loads(z.read("manifest.json"))
            assert spec["user_config"]["project"]["required"]
            assert spec["compatibility"]["platforms"] == [sys.platform]
            if sys.platform == "darwin":
                subprocess.run(["ditto", "-x", "-k", str(bundle), folder], check=True)
            else:
                z.extractall(base)
        asyncio.run(check(base, spec))
