"""Client discovery and reversible per-project registration."""

import json
import os
import subprocess
import sys
from pathlib import Path

from . import files, providers
from .bridge import executable


def desktop_config():
    if sys.platform == "win32":
        return Path(os.environ["APPDATA"]) / "Claude/claude_desktop_config.json"
    if sys.platform == "darwin":
        return (
            Path.home()
            / "Library/Application Support/Claude/claude_desktop_config.json"
        )
    return (
        Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        / "Claude/claude_desktop_config.json"
    )


def doctor(bridge):
    info = {
        "project": str(bridge.root),
        "state": str(bridge.state),
        "python": sys.version.split()[0],
    }
    for name in ("codex", "claude"):
        try:
            cmd = providers.command(name)
            version = subprocess.run(
                cmd + ["--version"],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            )
            auth = (
                ["auth", "status", "--json"]
                if name == "claude"
                else ["login", "status"]
            )
            check = subprocess.run(
                cmd + auth, capture_output=True, timeout=15, check=False
            )
            info[name] = {
                "executable": cmd,
                "version": version.stdout.strip(),
                "authenticated": check.returncode == 0,
            }
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            info[name] = {"error": str(exc)}
    return info


def configure_desktop(path, name, entry, remove):
    original = path.read_bytes() if path.exists() else b"{}"
    cfg = json.loads(original.decode("utf-8-sig"))
    servers = cfg.setdefault("mcpServers", {})
    if name in servers and servers[name] != entry:
        raise ValueError(
            "An existing entry differs. Review it in Claude Desktop settings."
        )
    if remove:
        if name not in servers:
            return
        del servers[name]
    else:
        if name in servers:
            return
        servers[name] = entry
    if path.exists() and path.read_bytes() != original:
        raise ValueError("Claude settings changed. Retry.")
    files.write_atomic(
        path, json.dumps(cfg, indent=2, ensure_ascii=False).encode(), replace=True
    )


def setup(bridge, action, client):
    # ChatGPT Desktop's local Codex host and the Codex CLI share MCP settings.
    if client == "chatgpt":
        client = "codex"
    if action == "doctor":
        return doctor(bridge)
    name = "appweft-" + bridge.state.name[:8]
    command, *args = executable()
    entry = {
        "command": command,
        "args": [*args, "--project", str(bridge.root), "mcp"],
    }
    if action == "config":
        return {"mcpServers": {name: entry}}
    if action == "plugin":
        dest = bridge.state / "marketplace"
        plugin = dest / "plugins" / name
        description = (
            "Local Claude and ChatGPT desktop handoffs for " + bridge.root.name
        )
        manifest = {"name": name, "version": "0.2.0", "description": description}
        files.write_atomic(
            plugin / "assets/logo.png",
            (Path(__file__).parent / "static/logo.png").read_bytes(),
            replace=True,
        )
        instructions = """---
name: appweft
description: Send an explicit project handoff to Claude Code or Codex and retrieve the result through App Weft.
---
Use the App Weft MCP tools for the connected folder. Call jobs to find prior work.
Use ask_claude to request Claude Code or ask_chatgpt to request a ChatGPT-authenticated
local Codex desktop thread. Neither requires a manual inbox reply. Use submit for
image, research or multi-step tasks. Only use inbox for an explicit human handoff.
Send only requested text and selected relative attachments. Use the existing
thread ID for follow-ups. Poll status with wait up to 25 seconds until work pauses,
needs input or finishes. Report the actual answer and output paths. Use preview
for completed images. Use control with reply for an explicitly requested inbox response.
Do not relay a reply to another agent without a user request.
"""
        files.write_atomic(
            plugin / "skills/appweft/SKILL.md", instructions.encode(), replace=True
        )
        config = {
            plugin / "plugin.json": {
                "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                **manifest,
            },
            plugin / ".codex-plugin/plugin.json": {
                **manifest,
                "skills": "./skills/",
                "mcpServers": "./.mcp.json",
                "interface": {
                    "displayName": "App Weft",
                    "shortDescription": description,
                    "logo": "./assets/logo.png",
                },
            },
            plugin / ".mcp.json": {"mcpServers": {name: entry}},
            plugin / "mcp.json": {
                "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
                "mcpServers": {name: dict(type="stdio", **entry)},
            },
            dest / ".agents/plugins/marketplace.json": {
                "name": name + "-local",
                "interface": {"displayName": "App Weft · " + bridge.root.name},
                "plugins": [
                    {
                        "name": name,
                        "source": {"source": "local", "path": "./plugins/" + name},
                        "policy": {
                            "installation": "AVAILABLE",
                            "authentication": "ON_INSTALL",
                        },
                        "category": "Productivity",
                    }
                ],
            },
        }
        for path, payload in config.items():
            files.write_atomic(
                path, json.dumps(payload, indent=2).encode(), replace=True
            )
        return {"marketplace": str(dest), "name": name}
    remove = action == "disconnect"
    if client == "claude-desktop":
        configure_desktop(desktop_config(), name, entry, remove)
    elif client in {"codex", "claude"}:
        cmd = providers.command(client) + ["mcp"]
        verb = "remove" if remove else "add"
        scope = ["--scope", "local"] if client == "claude" else []
        args = cmd + [verb, *scope, name]
        if not remove:
            lookup = subprocess.run(
                cmd + ["get", name],
                cwd=bridge.root,
                capture_output=True,
                timeout=25,
                check=False,
            )
            if not lookup.returncode:
                raise ValueError(
                    f"{name} already exists. Inspect it or disconnect first."
                )
            args += ["--", entry["command"], *entry["args"]]
        subprocess.run(
            args, cwd=bridge.root, check=True, timeout=30, stdout=subprocess.DEVNULL
        )
    else:
        raise ValueError("Choose claude, codex or claude-desktop")
    return {
        "client": client,
        "name": name,
        "project": str(bridge.root),
        "connected": not remove,
    }
