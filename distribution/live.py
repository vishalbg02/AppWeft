"""Opt-in real provider check. Never run this script in unattended CI."""

import argparse
import asyncio
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def cites_alt_tree(text):
    """Recognize a direct WAI decision-tree citation in plain text or Markdown."""
    for token in re.findall(r"""https?://[^\s<>"']+""", text, re.IGNORECASE):
        try:
            url = urlsplit(token.rstrip(".,;:!)]}"))
        except ValueError:
            continue
        if (
            url.scheme == "https"
            and url.netloc.lower() in {"www.w3.org", "w3.org"}
            and url.path.rstrip("/") == "/WAI/tutorials/images/decision-tree"
        ):
            return True
    return False


async def verify(exe, images, extended):
    base = Path(tempfile.mkdtemp(prefix="AppWeft-check-"))
    project = base / "Sample project"
    project.mkdir()
    env = dict(os.environ, APPWEFT_DATA=str(base / "state"))
    for name in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CODEX_API_KEY"):
        env.pop(name, None)
    cmd = [str(exe.resolve())] if exe else [sys.executable, "-I", "-m", "appweft"]

    def cli(*args):
        return json.loads(
            subprocess.check_output([*cmd, *args], cwd=project, env=env, timeout=60)
        )

    print(platform.system(), platform.release(), platform.machine())
    clients = cli("doctor")
    for name in ("codex", "claude"):
        info = clients[name]
        require(
            info.get("authenticated"),
            f"Sign in to {name} first and check appweft doctor.",
        )
        version = re.search(r"\d+\.\d+\.\d+(?:-[\w.]+)?", info["version"])
        print(name, version.group() if version else "version unavailable")
    entry = next(iter(cli("config")["mcpServers"].values()))
    params = StdioServerParameters(**entry, env=env, cwd=project)
    async with stdio_client(params) as streams, ClientSession(*streams) as session:
        await session.initialize()
        require(len((await session.list_tools()).tools) == 13, "Expected 13 MCP tools.")
        print("PASS 13 MCP tools", flush=True)

        async def call(name, **args):
            response = await session.call_tool(name, args)
            require(not response.isError, f"{name} returned an MCP error.")
            return response

        async def run(name, expected="done", **args):
            job = (await call(name, **args)).structuredContent
            deadline = time.monotonic() + 720
            while job["state"] in {"queued", "running", "pausing"}:
                require(
                    time.monotonic() < deadline,
                    "Timed out waiting for a job. Check local status before retrying.",
                )
                job = (await call("status", job=job["id"], wait=25)).structuredContent
            require(
                job["state"] == expected,
                f"{name} ended in {job['state']}. Check the local job for details.",
            )
            return job

        async def turn(name, number, prompt, **args):
            job = await run(name, prompt=prompt, **args)
            require(
                re.search(rf"\bLARCH\s+{number}\b", job["items"][0]["answer"]),
                f"Unexpected answer from {name}.",
            )
            print("PASS", name, "LARCH", number, flush=True)
            return job

        initial = "Return only LARCH followed by a space and the sum of 315 and 412. Do not use tools."
        a = await turn(
            "ask_chatgpt",
            727,
            initial,
            key="terminal-retry",
        )
        b = await turn(
            "ask_claude",
            735,
            "Add eight to the previous reply's total. Return only the same marker word, a space and the new total.",
            thread=a["thread"],
            output="reply.txt",
        )
        require(
            (project / "reply.txt").read_text(encoding="utf-8")
            == b["items"][0]["answer"],
            "Saved answer differs.",
        )
        c = await turn(
            "ask_chatgpt",
            731,
            "Use the latest Claude reply from App Weft. Subtract four from Claude's total and return only the marker, space and new number.",
            thread=a["thread"],
        )
        thread = a["items"][0]["desktop_thread"]
        require(
            thread and thread == c["items"][0]["desktop_thread"],
            "Desktop thread changed.",
        )
        print("PASS persistent thread and saved file", flush=True)
        # A CLI retry of the first MCP request must never start a fourth turn.
        retry = cli("ask", "codex", initial, "--key", "terminal-retry", "--json")
        reopened = cli("wait", b["id"], "--json")
        require(
            retry["id"] == a["id"]
            and reopened["thread"] == a["thread"]
            and reopened["items"][0]["answer"] == b["items"][0]["answer"]
            and len(cli("overview")) == 3,
            "Terminal and MCP history differ.",
        )
        print("PASS terminal retry and shared history", flush=True)
        if images:
            job = await run(
                "submit",
                expected="paused",
                sample=True,
                tasks=[
                    {
                        "target": "chatgpt",
                        "kind": "image",
                        "output": name + ".png",
                        "prompt": f"Square icon of an origami {name} on a mint background. No lettering.",
                    }
                    for name in ("fox", "crab")
                ],
            )
            fox = project / "fox.png"
            first = hashlib.sha256(fox.read_bytes()).hexdigest()
            require(
                not (project / "crab.png").exists(),
                "Second image generated before approval.",
            )
            print("PASS paused after first image. Resuming.", flush=True)
            await call("control", job=job["id"], action="resume")
            result = await run("status", job=job["id"])
            for index, item in enumerate(result["items"]):
                path = project / item["output"]
                require(
                    hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"],
                    "Image hash mismatch.",
                )
                with Image.open(path) as img:
                    img.load()
                    require(
                        img.size == (item["width"], item["height"]),
                        "Dimension mismatch.",
                    )
                    print("PASS", path.name, img.width, img.height, item["sha256"])
                preview = await call("preview", job=result["id"], index=index)
                require(preview.content[0].type == "image", "Missing thumbnail.")
            require(first == result["items"][0]["sha256"], "First image was replaced.")
            print("PASS unchanged sample and both previews")
        if extended:
            from openpyxl import Workbook
            from reportlab.pdfgen.canvas import Canvas

            failures = []

            async def exercise(label, fn):
                try:
                    await fn()
                    print("PASS", label, flush=True)
                except (RuntimeError, OSError, ValueError, KeyError) as error:
                    failures.append(label)
                    print("FAIL", label, type(error).__name__, file=sys.stderr)

            async def documents():
                pdf = Canvas(str(project / "brief.pdf"))
                pdf.drawString(72, 720, "Number of samples in group A: 13")
                pdf.save()
                workbook = Workbook()
                workbook.active.append(["Group B", 7])
                workbook.save(project / "data.xlsx")
                workbook.close()
                result = await run(
                    "ask_claude",
                    prompt="Sum the sample counts for groups A and B in the attachments. Return just the number.",
                    attachments=["brief.pdf", "data.xlsx"],
                    output="total.txt",
                )
                require(
                    result["items"][0]["answer"].strip() == "20",
                    "Wrong document total.",
                )

            async def temporary():
                result = await run(
                    "submit",
                    tasks=[
                        {
                            "target": "codex",
                            "prompt": "Return only the sum of 106 and 207. Do not use tools.",
                        }
                    ],
                )
                require(
                    result["items"][0]["answer"].strip() == "313", "Wrong CLI total."
                )

            async def research():
                await run(
                    "submit",
                    tasks=[
                        {
                            "target": "chatgpt",
                            "kind": "research",
                            "prompt": "Search the web for the W3C image alt text decision tree and link to the official source in one sentence.",
                            "output": "source.md",
                        }
                    ],
                )
                require(
                    cites_alt_tree((project / "source.md").read_text(encoding="utf-8")),
                    "Missing direct W3C image decision tree citation.",
                )

            async def review():
                await call("export", job=result["id"], index=0, output="first.png")
                require(
                    fox.read_bytes() == (project / "first.png").read_bytes(),
                    "Export mismatch.",
                )
                answer = await run(
                    "ask_claude",
                    prompt="Identify both origami animals, using their English names.",
                    attachments=["first.png", "crab.png"],
                )
                text = answer["items"][0]["answer"].lower()
                require("fox" in text and "crab" in text, "Wrong animals.")

            await exercise("PDF and spreadsheet", documents)
            await exercise("temporary Codex CLI", temporary)
            await exercise("web research", research)
            if images:
                await exercise("image review and export", review)
            require(not failures, "Failed checks: " + ", ".join(failures))
    require(
        any(row["id"] == b["id"] for row in cli("jobs")), "Job missing after restart."
    )
    print("PASS separate process reopened history")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        required=True,
        help="Send three synthetic requests using signed-in clients",
    )
    parser.add_argument(
        "--images",
        action="store_true",
        help="Also generate and automatically approve a pair of images, consuming provider quota",
    )
    parser.add_argument(
        "--exe", type=Path, help="Test a specific standalone App Weft executable"
    )
    parser.add_argument(
        "--extended",
        action="store_true",
        help="Also exercise live document, CLI, web and optional image review tasks",
    )
    args = parser.parse_args()
    try:
        asyncio.run(verify(args.exe, args.images, args.extended))
    except RuntimeError as error:
        sys.exit(f"CHECK FAILED: {error}")
