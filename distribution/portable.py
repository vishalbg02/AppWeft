"""Double-click setup for portable builds. Arguments use the standard CLI."""

import multiprocessing
import os
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

from appweft.__main__ import main
from appweft.bridge import Bridge
from appweft.dashboard import serve
from appweft.setup import setup


def onboard():
    print("App Weft  ·  Local project setup")
    path = input("Enter your project folder path: ").strip().strip('"').strip("'")
    if not path:
        return
    bridge = Bridge(Path(path).expanduser())
    print("Project", bridge.root)
    print("Codex and Claude Desktop registrations are visible to other projects.")
    for name in ("claude", "codex", "claude-desktop"):
        label = "ChatGPT Desktop / Codex" if name == "codex" else name
        if input(f"Connect this folder to {label}? [y/N] ").lower() in {"yes", "y"}:
            try:
                print("Connected", setup(bridge, "connect", name)["name"])
            except (
                OSError,
                ValueError,
                RuntimeError,
                subprocess.SubprocessError,
            ) as exc:
                print("Connection failed", exc)
    print("Keep this window open while using the dashboard.")
    serve(bridge, 0, False)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    if sys.stdout is not None:
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1:
        # MCP takes ownership of its wrapped byte stream. Preserve the bootloader's
        # stdout so its final flush still has an open stream after the client exits.
        if sys.argv[-1] == "mcp":
            with (
                open(os.dup(sys.stdout.fileno()), "w", encoding="utf-8") as stream,
                redirect_stdout(stream),
            ):
                main()
        else:
            main()
    else:
        try:
            onboard()
        except Exception as exc:  # noqa: BLE001 - show startup errors before console closes
            print("App Weft", exc)
            input("Press Enter to close.")
            raise SystemExit(1)
