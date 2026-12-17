"""Resolve runtimes in isolated installation layouts, without host credentials."""

import itertools
import json
import sys
from pathlib import Path

import pytest

from appweft import clients
from appweft.bridge import Bridge
from appweft.setup import configure_desktop, setup


def executable(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch()
    path.chmod(0o755)
    return path


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    for key in ("CODEX", "CLAUDE", "NODE", "RUNTIME"):
        monkeypatch.delenv("APPWEFT_" + key, raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.setenv("PATH", "")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    return tmp_path


@pytest.mark.parametrize(
    ("claude", "codex"),
    list(itertools.product(["missing", "terminal", "desktop", "both"], repeat=2)),
)
def test_installation_matrix(isolated, monkeypatch, claude, codex):
    folder = isolated / "desktop/Claude/claude-code/1.0.0"
    suffix = ".exe" if sys.platform == "win32" else ""
    monkeypatch.setattr(
        clients, "terminal_paths", lambda n, *_: iter([isolated / (n + suffix)])
    )
    monkeypatch.setattr(
        clients, "desktop_paths", lambda n, *_: iter([folder / (n + suffix)])
    )
    for name, source in (("codex", codex), ("claude", claude)):
        if source in {"both", "terminal"}:
            executable(isolated / (name + suffix))
        if source in {"both", "desktop"}:
            executable(folder / (name + suffix))
    for mode in clients.MODES:
        monkeypatch.setenv("APPWEFT_RUNTIME", mode)
        info = clients.availability()
        for name, source in (("codex", codex), ("claude", claude)):
            expected = (
                ("terminal" if source == "both" else source)
                if mode == "auto"
                else (mode if source in {mode, "both"} else "missing")
            )
            assert info[name]["available"] == (expected != "missing")
            if expected != "missing":
                assert info[name]["source"] == expected
            else:
                assert "unavailable" in info[name]["error"]


def test_apple_layout(isolated):
    root = isolated / "Library/Application Support/Claude"
    binary = "claude.app/Contents/MacOS/claude"
    older = executable(root / "claude-code/2.1.9" / binary)
    newer = executable(root / "claude-code/2.1.100/a1b2c3d4" / binary)
    slot = executable(root / "claude-code-fixed/b" / binary)
    executable(root / "claude-code-vm/2.1.110/claude")
    assert [
        p for p in clients.desktop_paths("claude", isolated, "darwin") if p.is_file()
    ] == [newer, older, slot]
    codex = executable(
        isolated
        / "Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
    )
    assert codex in clients.desktop_paths("codex", isolated, "darwin")


def test_windows_layout(isolated):
    codex = executable(isolated / "local/OpenAI/Codex/bin/codex.exe")
    claude = executable(isolated / "roaming/Claude/claude-code/2.1.337/claude.exe")
    store = executable(
        isolated
        / "local/Packages/Claude_example/LocalCache/Roaming/Claude/claude-code/2.1.344/claude.exe"
    )
    for name, path in (("codex", codex), ("claude", claude), ("claude", store)):
        assert path in clients.desktop_paths(name, isolated, "win32")
        assert clients.resolve_path(name, path, "desktop", "win32").command == [
            str(path)
        ]
    shim = executable(isolated / "roaming/npm/codex.cmd")
    assert clients.resolve_path("codex", shim, "terminal", "win32") is None
    script = executable(shim.parent / "node_modules/@openai/codex/bin/codex.js")
    node = executable(shim.parent / "node.exe")
    assert clients.resolve_path("codex", shim, "terminal", "win32").command == [
        str(node),
        str(script),
    ]


def test_invalid_override_never_switches(isolated, monkeypatch):
    monkeypatch.setenv("APPWEFT_CLAUDE", str(isolated / "missing"))
    monkeypatch.setenv("APPWEFT_CODEX", "relative")
    assert all(not v["available"] for v in clients.availability().values())


def test_legacy_registration_removal(isolated, monkeypatch):
    monkeypatch.setenv("APPWEFT_CLAUDE", sys.executable)
    name, entry = next(
        iter(setup(Bridge(isolated), "config", None)["mcpServers"].items())
    )
    legacy = {**entry, "args": entry["args"][-3:]}
    if not getattr(sys, "frozen", False):
        legacy["args"] = ["-I", "-m", "appweft", *legacy["args"]]
    path = isolated / "desktop.json"
    configure_desktop(path, name, legacy, False)
    with pytest.raises(ValueError):
        configure_desktop(path, name, {**entry, "command": "elsewhere"}, True)
    configure_desktop(path, name, entry, True)
    assert json.loads(path.read_text()) == {"mcpServers": {}}


def test_store_runtimes(isolated, monkeypatch):
    package = isolated / "WindowsApps/OpenAI.Codex_1.0.0.0_x64__2p2nqsd0c76g0"
    codex = executable(package / "app/resources/codex.exe")
    root = isolated / "local/Claude-Data/anthropicpbc.claude_fnn82j28hfe8t/claude-code"
    claude = executable(root / "2.1.345/abcdef123456/claude.exe")
    executable(root / "2.1.345/not-a-hash/claude.exe")
    monkeypatch.setattr(
        clients, "_codex_packages", lambda: iter([package]), raising=False
    )
    assert codex in clients.desktop_paths("codex", isolated, "win32")
    paths = list(clients.desktop_paths("claude", isolated, "win32"))
    assert claude in paths
    assert not any("not-a-hash" in str(p) for p in paths)
    for binary in (codex, claude):
        assert clients._desktop(binary)
        monkeypatch.setenv("APPWEFT_RUNTIME", "terminal")
        monkeypatch.setenv("PATH", str(binary.parent))
        monkeypatch.setattr(
            clients, "terminal_paths", lambda *args, binary=binary: iter([binary])
        )
        with pytest.raises(RuntimeError):
            clients.discover(binary.stem)


def test_windows_cached_cli_and_store_alias(isolated, monkeypatch):
    cache = (
        isolated
        / "local/Packages/anthropicpbc.claude_fnn82j28hfe8t/LocalCache/Roaming/npm"
    )
    standalone = executable(
        cache / "node_modules/@anthropic-ai/claude-code/bin/claude.exe"
    )
    bundled = executable(
        isolated
        / "local/Claude-Data/anthropicpbc.claude_fnn82j28hfe8t/claude-code/2.1.345/abcdef123456/claude.exe"
    )
    alias = executable(isolated / "local/Microsoft/WindowsApps/codex.exe")
    assert clients._desktop(alias)
    assert not clients._desktop(standalone)
    assert standalone in clients.terminal_paths("claude", isolated, "win32")
    assert bundled not in clients.terminal_paths("claude", isolated, "win32")
    if sys.platform == "win32":
        monkeypatch.setenv("PATH", str(alias.parent))
        monkeypatch.setenv("APPWEFT_RUNTIME", "terminal")
        assert clients.discover("claude").path == standalone
        with pytest.raises(RuntimeError):
            clients.discover("codex")
        monkeypatch.setenv("APPWEFT_RUNTIME", "desktop")
        assert clients.discover("claude").path == bundled


def test_package_lookup(isolated, monkeypatch):
    import ctypes as c
    from types import SimpleNamespace
    from unittest.mock import Mock

    def write(ptr, value):
        c.cast(ptr, c.POINTER(c.c_uint32))[0] = value

    def query(family, count, names, size, buffer):
        assert family == "OpenAI.Codex_2p2nqsd0c76g0"
        if names is None:
            write(count, 2)
            write(size, 100)
            return 122
        names[0] = "unavailable"
        names[1] = "installed"
        return 0

    def locate(name, length, folder):
        if name == "unavailable":
            return 2
        folder.value = str(isolated / "package")
        return 0

    kernel = SimpleNamespace(
        GetPackagesByPackageFamily=Mock(side_effect=query),
        GetPackagePathByFullName=Mock(side_effect=locate),
    )
    monkeypatch.setattr(clients, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(c, "WinDLL", lambda _: kernel, raising=False)
    assert list(clients._codex_packages()) == [isolated / "package"]
    kernel.GetPackagesByPackageFamily.side_effect = None
    kernel.GetPackagesByPackageFamily.return_value = 0
    assert not list(clients._codex_packages())
    del kernel.GetPackagePathByFullName
    assert isolated / "local/OpenAI/Codex/bin/codex.exe" in clients.desktop_paths(
        "codex", isolated, "win32"
    )
