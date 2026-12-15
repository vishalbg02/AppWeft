"""Exercise the shipped executable in a moved path without client credentials."""

import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image


async def check(base):
    project = base / "Demo project ü"
    project.mkdir()
    exe = base / "appweft" / ("appweft.exe" if os.name == "nt" else "appweft")
    env = {**os.environ, "APPWEFT_DATA": str(base / "private")}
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
    image = project / "sample.png"
    Image.new("RGB", (12, 18), "orange").save(image)
    params = StdioServerParameters(**entry, env=env, cwd=project)
    async with (
        stdio_client(params) as (reader, writer),
        ClientSession(reader, writer) as session,
    ):
        await session.initialize()
        tools = {tool.name for tool in (await session.list_tools()).tools}
        assert {"ask_claude", "ask_chatgpt", "submit", "control", "status"} <= tools

        async def call(tool, **kw):
            result = await session.call_tool(tool, kw)
            assert not result.isError, result.content
            return result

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


if __name__ == "__main__":
    (archive,) = Path("dist").glob(
        f"App-Weft-0.2.0-{'macOS' if sys.platform == 'darwin' else 'Windows'}-*.zip"
    )
    with tempfile.TemporaryDirectory(prefix="App Weft ") as folder:
        base = Path(folder)
        if sys.platform == "darwin":
            subprocess.run(["ditto", "-x", "-k", str(archive), folder], check=True)
        else:
            shutil.unpack_archive(archive, folder)
        asyncio.run(check(base))
