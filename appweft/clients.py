"""Resolve local provider runtimes without launching a GUI or reading credentials."""

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

MODES = ("auto", "desktop", "terminal")
CLAUDE_FAMILY = "anthropicpbc.claude_fnn82j28hfe8t"
CODEX_FAMILY = "OpenAI.Codex_2p2nqsd0c76g0"


@dataclass(frozen=True)
class Runtime:
    source: str
    path: Path
    command: list[str]


def _versions(root):
    if not root.is_dir():
        return []
    try:
        entries = [p for p in root.iterdir() if re.fullmatch(r"\d+\.\d+\.\d+", p.name)]
    except OSError:
        return []
    return sorted(
        entries, key=lambda p: tuple(map(int, p.name.split("."))), reverse=True
    )


def windows_roots(home):
    roaming = Path(os.environ.get("APPDATA") or home / "AppData/Roaming")
    local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData/Local")
    return roaming, local


def _codex_packages():
    """Query the current user's registered package without listing WindowsApps."""
    if sys.platform != "win32":
        return
    import ctypes as c

    try:
        kernel = c.WinDLL("kernel32")
        query = kernel.GetPackagesByPackageFamily
        locate = kernel.GetPackagePathByFullName
    except (AttributeError, OSError):
        return  # The regular desktop installation may still be usable.
    uint_ptr = c.POINTER(c.c_uint32)
    chars = c.POINTER(c.c_wchar)
    query.argtypes = [c.c_wchar_p, uint_ptr, c.POINTER(c.c_wchar_p), uint_ptr, chars]
    locate.argtypes = [c.c_wchar_p, uint_ptr, chars]
    query.restype = locate.restype = c.c_long
    count, size = c.c_uint32(), c.c_uint32()
    if query(CODEX_FAMILY, c.byref(count), None, c.byref(size), None) != 122:
        return  # ERROR_INSUFFICIENT_BUFFER means package names are available.
    names = (c.c_wchar_p * count.value)()
    buffer = c.create_unicode_buffer(size.value)
    if query(CODEX_FAMILY, c.byref(count), names, c.byref(size), buffer):
        return
    for name in names[: count.value]:
        length = c.c_uint32(32768)
        folder = c.create_unicode_buffer(length.value)
        if name and not locate(name, c.byref(length), folder):
            yield Path(folder.value)


def desktop_paths(name, home, platform):
    if platform == "darwin":
        if name == "codex":
            for apps in (Path("/Applications"), home / "Applications"):
                for app in ("ChatGPT", "Codex"):
                    resources = apps / f"{app}.app/Contents/Resources"
                    yield resources / "codex-cli/CodexCLI.app/Contents/MacOS/codex"
                    yield resources / "codex"
        else:
            support = home / "Library/Application Support/Claude"
            binary = "claude.app/Contents/MacOS/claude"
            for version in _versions(support / "claude-code"):
                yield version / binary
                for folder in version.glob("*"):
                    if re.fullmatch("[a-f0-9]{8,64}", folder.name):
                        yield folder / binary
            slots = [
                support / "claude-code-fixed" / slot / binary for slot in ("a", "b")
            ]
            yield from sorted(
                (p for p in slots if p.is_file()),
                key=lambda p: p.stat().st_mtime_ns,
                reverse=True,
            )
    elif platform == "win32":
        roaming, local = windows_roots(home)
        if name == "codex":
            for package in _codex_packages():
                yield package / "app/resources/codex.exe"
            for base in [
                local / "OpenAI/Codex",
                local / "Programs/OpenAI/Codex",
                local / "Programs/Codex",
            ]:
                yield base / "bin/codex.exe"
                yield base / "resources/codex.exe"
        else:
            support = local / "Claude-Data" / CLAUDE_FAMILY / "claude-code"
            for version in _versions(support):
                for slot in version.glob("*"):
                    if re.fullmatch("[a-f0-9]{8,64}", slot.name):
                        yield slot / "claude.exe"
            for base in (roaming, local):
                for version in _versions(base / "Claude/claude-code"):
                    yield version / "claude.exe"
            for package in (local / "Packages").glob("Claude_*"):
                for version in _versions(
                    package / "LocalCache/Roaming/Claude/claude-code"
                ):
                    yield version / "claude.exe"


def _desktop(path):
    normalized = "/" + path.as_posix().lower().strip("/") + "/"
    if re.search(
        r"/openai\.codex_[^/]+__2p2nqsd0c76g0/app/resources/codex\.exe/$", normalized
    ):
        return True
    return any(
        part in normalized
        for part in (
            "/chatgpt.app/contents/",
            "/codex.app/contents/",
            "/claude/claude-code/",
            f"/claude-data/{CLAUDE_FAMILY}/claude-code/",
            "/claude/claude-code-fixed/",
            "/openai/codex/bin/",
            "/openai/codex/resources/",
            "/microsoft/windowsapps/codex.exe/",
            f"/microsoft/windowsapps/{CODEX_FAMILY.lower()}/codex.exe/",
            "/programs/codex/resources/",
        )
    )


def terminal_paths(name, home, platform):
    # Never resolve commands relative to the project or the worker's CWD.
    paths = [p for p in os.get_exec_path() if Path(p).is_absolute()]
    suffixes = [".exe", ".cmd", ".ps1", ".bat"] if platform == "win32" else [""]
    paths.append(home / ".local/bin")
    if platform == "win32":
        roaming, local = windows_roots(home)
        paths.extend([roaming / "npm", local / "Programs" / name])
        if name == "claude":
            # npm can install a standalone CLI in the Store app's virtualized
            # roaming directory. This is separate from its bundled Code runtime.
            cache = local / "Packages" / CLAUDE_FAMILY / "LocalCache/Roaming/npm"
            paths.append(cache)
            paths.extend(
                base / "node_modules/@anthropic-ai/claude-code/bin"
                for base in (roaming / "npm", cache)
            )
    else:
        paths.extend(
            [
                Path("/opt/homebrew/bin"),
                Path("/usr/local/bin"),
                home / ".npm-global/bin",
                home / ".volta/bin",
            ]
        )
    for base in paths:
        for suffix in suffixes:
            yield Path(base) / (name + suffix)


def resolve_path(name, path, source, platform):
    if not path.is_absolute() or not path.is_file():
        return None
    if platform == "win32":
        if path.suffix.lower() in {".cmd", ".bat", ".ps1"}:
            module = {
                "codex": "@openai/codex/bin/codex.js",
                "claude": "@anthropic-ai/claude-code/cli.js",
            }[name]
            script = path.parent / "node_modules" / module
            nodes = [
                os.environ.get("APPWEFT_NODE"),
                path.with_name("node.exe"),
                *(
                    Path(d) / "node.exe"
                    for d in os.get_exec_path()
                    if Path(d).is_absolute()
                ),
                Path(os.environ.get("ProgramFiles", "C:/Program Files"))
                / "nodejs/node.exe",
            ]
            for node in nodes:
                if (
                    node
                    and Path(node).is_absolute()
                    and Path(node).is_file()
                    and script.is_file()
                ):
                    return Runtime(source, path, [str(node), str(script)])
            return None
        if path.suffix.lower() != ".exe":
            return None
    elif not os.access(path, os.X_OK):
        return None
    elif (
        path.resolve()
        .as_posix()
        .endswith(("/@openai/codex/bin/codex.js", "/@anthropic-ai/claude-code/cli.js"))
    ):
        nodes = [
            os.environ.get("APPWEFT_NODE"),
            path.with_name("node"),
            *(Path(d) / "node" for d in os.get_exec_path() if Path(d).is_absolute()),
            Path("/opt/homebrew/bin/node"),
            Path("/usr/local/bin/node"),
        ]
        for node in nodes:
            if (
                node
                and Path(node).is_absolute()
                and Path(node).is_file()
                and os.access(node, os.X_OK)
            ):
                return Runtime(source, path, [str(node), str(path.resolve())])
        return None
    return Runtime(source, path, [str(path)])


def discover(name, *, mode=None):
    if name not in ("codex", "claude"):
        raise ValueError("Unknown provider")
    if mode is None:
        mode = os.environ.get("APPWEFT_RUNTIME", "auto")
    if mode not in MODES:
        raise RuntimeError("Choose auto, desktop or terminal for APPWEFT_RUNTIME.")
    override = os.environ.get(f"APPWEFT_{name.upper()}")
    if override:
        result = resolve_path(
            name, Path(override).expanduser(), "override", sys.platform
        )
        if result:
            return result
        raise RuntimeError(
            f"Check APPWEFT_{name.upper()}. Choose an absolute path to a runnable {name} executable."
        )
    home = Path.home()
    if mode != "desktop":
        for path in terminal_paths(name, home, sys.platform):
            if not path.is_file():
                continue
            desktop = _desktop(path) or _desktop(path.resolve())
            if mode == "terminal" and desktop:
                continue
            result = resolve_path(
                name, path, "desktop" if desktop else "terminal", sys.platform
            )
            if result:
                return result
    if mode != "terminal":
        for path in desktop_paths(name, home, sys.platform):
            result = resolve_path(name, path, "desktop", sys.platform)
            if result:
                return result
    label = "Claude Code" if name == "claude" else "Codex"
    app = (
        "Claude Desktop’s Code tab"
        if name == "claude"
        else "ChatGPT Desktop’s local Codex mode"
    )
    help_text = {
        "desktop": f"Open {app} once to finish setup, or switch to auto.",
        "terminal": f"Install {label} in your terminal, or switch to auto.",
        "auto": f"Open {app} once or install {label}.",
    }
    raise RuntimeError(
        f"{label} runtime unavailable. {help_text[mode]} You can also set APPWEFT_{name.upper()}."
    )


def availability():
    result = {}
    for name in ("claude", "codex"):
        try:
            runtime = discover(name)
            result[name] = {"available": True, "source": runtime.source}
        except (OSError, RuntimeError) as exc:
            result[name] = {"available": False, "error": str(exc)}
    return result
