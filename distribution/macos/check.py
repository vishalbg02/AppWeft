"""Opt-in live Mac check through stdio MCP. No model calls or project access."""

import argparse
import asyncio
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(session, target, pair, switch, probe_menu):
    async def call(mode="inspect", activate=False):
        reply = await session.call_tool(
            "desktop_mode",
            {
                "target": target,
                "mode": mode,
                "activate": activate,
                "probe_menu": probe_menu,
            },
        )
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
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("Requires macOS")
    with TemporaryDirectory(prefix="appweft-views-") as folder:
        project = Path(folder) / "project"
        project.mkdir()
        params = StdioServerParameters(
            command=sys.executable,
            args=[
                "-m",
                "appweft",
                "--project",
                str(project),
                "--data-dir",
                str(Path(folder) / "data"),
                "mcp",
            ],
            env={"APPWEFT_ENABLE_MODES": "1"},
            cwd=Path(__file__).resolve().parents[2],
        )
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
