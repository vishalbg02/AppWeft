"""Opt-in live Mac check through stdio MCP. No model calls or project access."""

import argparse
import asyncio
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(session, target, pair, switch, probe_menu):
    async def call(mode="inspect", activate=False):
        request = {"target": target, "mode": mode}
        if activate:
            request["activate"] = True
        if probe_menu:
            request["probe_menu"] = True
        reply = await session.call_tool("desktop_mode", request)
        if reply.isError or not reply.structuredContent:
            raise RuntimeError("MCP tool failed")
        result = reply.structuredContent
        print(target, mode, result, flush=True)
        return result

    baseline = await call(activate=True)
    if (
        baseline["status"] not in {"detected", "menu_verified"}
        or baseline["active"] not in pair
    ):
        return False
    if not switch:
        return True
    original = baseline["active"]
    other = next(name for name in pair if name != original)
    change = await call(other)
    if change["status"] != "selected" or change["active"] != other:
        return False
    readback = await call()
    if (
        readback["status"] not in {"detected", "menu_verified"}
        or readback["active"] != other
    ):
        return False
    unchanged = await call(other)
    if (
        unchanged["status"] != "already_selected"
        or unchanged["active"] != other
        or unchanged["pressed"]
    ):
        return False
    restore = await call(original)
    final = await call()
    return (
        restore["status"] == "selected"
        and restore["active"] == original
        and final["status"] in {"detected", "menu_verified"}
        and final["active"] == original
    )


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--switch", action="store_true", help="Change views and switch back"
    )
    parser.add_argument("--target", choices=["chatgpt", "claude"])
    parser.add_argument(
        "--tabs", action="store_true", help="Test separate Chat and Work or Cowork tabs"
    )
    parser.add_argument(
        "--probe-menu",
        action="store_true",
        help="Permit opening the product popup for verification",
    )
    parser.add_argument(
        "--visual",
        action="store_true",
        help="Check the ChatGPT product name using local sidebar recognition",
    )
    parser.add_argument(
        "--visual-click",
        action="store_true",
        help="Use a verified app-local click for recognized ChatGPT product controls",
    )
    parser.add_argument(
        "--exe",
        type=Path,
        help="Test a local standalone Mac App Weft executable and its bundled helper",
    )
    args = parser.parse_args()
    if args.visual_click:
        args.visual = True
    if args.visual and (args.tabs or args.probe_menu):
        parser.error("Visual checks are for the product switcher only")
    if sys.platform != "darwin":
        parser.error("Requires macOS")
    with TemporaryDirectory(prefix="appweft-views-") as folder:
        project = Path(folder) / "project"
        project.mkdir()
        root = Path(__file__).resolve().parents[2]
        # Exercise the actual MCP registration. Do not edit any user configuration.
        views = "visual" if args.visual else "accessibility"
        if args.visual_click:
            views = "visual-click"
        cmd = (
            [str(args.exe.resolve())] if args.exe else [sys.executable, "-m", "appweft"]
        )
        setup = await asyncio.create_subprocess_exec(
            *cmd,
            "--project",
            str(project),
            "--data-dir",
            str(Path(folder) / "data"),
            "--desktop-views",
            views,
            "config",
            cwd=root,
            stdout=asyncio.subprocess.PIPE,
        )
        config, _ = await setup.communicate()
        if setup.returncode:
            raise RuntimeError("MCP registration failed")
        (entry,) = json.loads(config)["mcpServers"].values()
        if "--desktop-views" not in entry["args"] or views not in entry["args"]:
            raise RuntimeError("Missing desktop view configuration")
        params = StdioServerParameters(**entry, cwd=project)
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as session,
        ):
            await session.initialize()
            tools = {tool.name for tool in (await session.list_tools()).tools}
            if "desktop_mode" not in tools:
                raise RuntimeError("Missing desktop_mode tool")
            pairs = (
                {"claude": ("chat", "cowork"), "chatgpt": ("chat", "work")}
                if args.tabs
                else {"claude": ("claude", "code"), "chatgpt": ("chatgpt", "codex")}
            )
            checks = []
            for target, pair in pairs.items():
                if args.target in (None, target):
                    checks.append(
                        await check(session, target, pair, args.switch, args.probe_menu)
                    )
            if list(project.iterdir()):
                raise RuntimeError("Unexpected project files")
            return all(checks)


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
