import argparse
import json
import os
import sys
from pathlib import Path

from . import terminal
from .bridge import Bridge
from .clients import MODES


def main():
    parser = argparse.ArgumentParser(
        add_help=False, argument_default=argparse.SUPPRESS, allow_abbrev=False
    )
    parser.add_argument("--project", help="Shared project folder")
    parser.add_argument("--data-dir", help="Override APPWEFT_DATA for this process")
    parser.add_argument(
        "--runtime",
        choices=MODES,
        help="Choose desktop bundles, terminal installations, or automatic discovery",
    )
    parser.add_argument("--node-exe", type=Path)
    parser.add_argument("--codex-exe", type=Path)
    parser.add_argument("--claude-exe", type=Path)
    parser.add_argument(
        "--activate",
        action="store_true",
        help="Bring a verified desktop app forward for modes",
    )
    parser.add_argument(
        "--probe-menu",
        action="store_true",
        help="Allow opening the ChatGPT product menu to verify the marked view",
    )
    parser.add_argument(
        "--desktop-views",
        choices=["accessibility", "visual", "visual-click"],
        help="Enable Mac view switching. Visual also checks ChatGPT sidebar labels locally.",
    )
    parser.add_argument("--port", type=int)
    parser.add_argument("--no-open", action="store_true")
    shared = parser
    parser = argparse.ArgumentParser(
        prog="appweft",
        parents=[shared],
        allow_abbrev=False,
        description="Use signed-in local clients from a project folder.",
        epilog='Example: appweft ask codex "Review this brief" --attach brief.md',
    )
    defaults = argparse.Namespace(
        project=".",
        data_dir=None,
        runtime=None,
        node_exe=None,
        codex_exe=None,
        claude_exe=None,
        desktop_views=None,
        port=0,
        no_open=False,
        activate=False,
        probe_menu=False,
        name=None,
    )
    actions = parser.add_subparsers(dest="action", required=True, metavar="COMMAND")

    def add(name, description):
        return actions.add_parser(
            name,
            help=description,
            description=description,
            parents=[shared],
            allow_abbrev=False,
        )

    terminal.commands(add)
    for name, help_text in {
        "doctor": "Check installations, sign-in and connections",
        "dashboard": "Open the local web dashboard",
        "tools": "List MCP operations",
        "call": "Call any MCP operation with JSON, @file or - for stdin",
        "jobs": "Show recent jobs or one full job",
        "connect": "Connect this project to a client",
        "disconnect": "Disconnect this project",
        "config": "Print an MCP client configuration",
        "plugin": "Create the local Codex plugin",
        "modes": "Inspect experimental Mac view controls",
        "mcp": "Start the stdio MCP server",
        "worker": "Process queued jobs",
    }.items():
        cmd = add(name, help_text)
        if name in {
            "connect",
            "disconnect",
            "config",
            "plugin",
            "doctor",
            "jobs",
            "modes",
            "call",
        }:
            cmd.add_argument(
                "name", nargs="?" if name not in {"call", "modes"} else None
            )
        if name in {"call", "modes"}:
            cmd.add_argument("params", nargs="?", default="{}")
    args = parser.parse_args(namespace=defaults)
    try:
        if args.desktop_views:
            os.environ["APPWEFT_ENABLE_MODES"] = "1"
            os.environ["APPWEFT_VISUAL_MODES"] = args.desktop_views
        if args.data_dir:
            os.environ["APPWEFT_DATA"] = args.data_dir
        if os.environ.get("APPWEFT_DATA"):
            os.environ["APPWEFT_DATA"] = str(
                Path(os.environ["APPWEFT_DATA"]).expanduser().resolve()
            )
        if args.runtime:
            os.environ["APPWEFT_RUNTIME"] = args.runtime
        for provider in ("codex", "claude", "node"):
            path = getattr(args, provider + "_exe")
            if path and path.is_absolute() and path.is_file():
                os.environ.setdefault("APPWEFT_" + provider.upper(), str(path))
        if args.action == "modes":
            from .modes import control

            mode = "inspect" if args.params == "{}" else args.params
            result = control(
                args.name, mode, activate=args.activate, probe_menu=args.probe_menu
            )
            print(json.dumps(result, indent=2))
            if result["status"] not in {
                "trusted",
                "detected",
                "menu_verified",
                "selected",
                "already_selected",
            }:
                parser.exit(1)
            return
        bridge = Bridge(args.project)
        if args.action == "worker":
            return bridge.worker()
        bridge.reconcile()
        if args.action in {"ask", "batch", "wait"}:
            code = terminal.run_job(bridge, args)
            if code:
                parser.exit(code)
            return
        if args.action == "dashboard":
            from .dashboard import serve

            return serve(bridge, args.port, args.no_open)
        if args.action == "mcp":
            from .api import server

            return server(bridge).run()
        if args.action in {"connect", "disconnect", "config", "plugin", "doctor"}:
            from .setup import setup

            result = setup(bridge, args.action, args.name)
        elif args.action == "jobs":
            result = bridge.inspect(args.name or "")
        elif args.action in {"tools", "call"}:
            from .api import invoke, operations

            if args.action == "tools":
                result = {name: op.__doc__ for name, op in operations(bridge).items()}
            else:
                value = args.params
                if value == "-":
                    value = sys.stdin.read()
                elif value.startswith("@"):
                    value = Path(value[1:]).read_text(encoding="utf-8-sig")
                result = invoke(bridge, args.name, json.loads(value))
        else:
            result = terminal.query(bridge, args)
        print(json.dumps(result, ensure_ascii=not sys.stdout.isatty(), indent=2))
    except KeyboardInterrupt:
        parser.exit(130, "Interrupted. Check appweft overview before retrying.\n")
    except Exception as exc:  # noqa: BLE001 - CLI error boundary
        parser.exit(1, f"App Weft: {terminal.clean(str(exc))}\n")


if __name__ == "__main__":
    main()
