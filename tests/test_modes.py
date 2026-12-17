"""Mac mode selector tests. No provider sessions or Accessibility grant required."""

import json
import subprocess
import sys
from types import SimpleNamespace

import pytest
from filelock import FileLock

from appweft import modes
from appweft.api import invoke, operations


@pytest.fixture
def mac(monkeypatch, tmp_path):
    monkeypatch.setattr(modes, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(modes, "helper", lambda: tmp_path)
    monkeypatch.setattr(modes, "user_cache_path", lambda *a, **kw: tmp_path)
    monkeypatch.delenv("APPWEFT_ENABLE_MODES", raising=False)
    monkeypatch.delenv("APPWEFT_VISUAL_MODES", raising=False)
    monkeypatch.delenv("APPWEFT_RUNTIME", raising=False)
    return tmp_path


def test_opt_in(mac, monkeypatch):
    assert "desktop_mode" not in operations(None)
    monkeypatch.setenv("APPWEFT_ENABLE_MODES", "1")
    calls = []

    def launch(app, args):
        calls.append(args)
        return {
            "status": "detected",
            "active": "chat",
            "pressed": False,
            "observed": ["chat", "work"],
            "other": "untrusted",
        }

    monkeypatch.setattr(modes, "_launch", launch)
    assert invoke(None, "desktop_mode", {"target": "chatgpt"}) == {
        "status": "detected",
        "active": "chat",
        "pressed": False,
        "observed": ["chat", "work"],
    }
    for params in [
        {"target": "macos", "mode": "authorize"},
        {"target": "chatgpt", "mode": "cowork"},
        {"target": "claude", "mode": "work"},
        {"target": "codex", "mode": "chat"},
        {"target": "claude", "prompt": "do not type"},
    ]:
        with pytest.raises(ValueError):
            invoke(None, "desktop_mode", params)
    assert calls == [["chatgpt", "inspect"]]


def test_global_lock(mac, monkeypatch):
    monkeypatch.setattr(modes, "_launch", lambda *_: pytest.fail("concurrent launch"))
    with FileLock(str(mac / "modes.lock")):
        assert modes.control("claude", "cowork") == {"status": "busy"}


def test_windows_disabled(monkeypatch):
    monkeypatch.setattr(modes, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setenv("APPWEFT_ENABLE_MODES", "1")
    assert "desktop_mode" not in operations(None)
    assert modes.control("claude", "cowork") == {"status": "unsupported_platform"}


@pytest.mark.parametrize(
    "result",
    [
        {"status": "selected", "active": "work", "pressed": True},
        {"status": "selected", "active": "chat", "pressed": False},
        {
            "status": "selected",
            "active": "chat",
            "pressed": True,
            "observed": ["private"],
        },
        {"status": "detected", "active": "chat", "pressed": False},
        {"status": "no_verified_switch", "active": "chat", "pressed": False},
        {"status": "error_private", "pressed": False},
        {"status": "already_selected", "active": "chat", "pressed": True},
        {"status": "trusted", "pressed": False},
        {},
        [],
        None,
    ],
)
def test_reject_inconsistent_result(mac, monkeypatch, result):
    monkeypatch.setattr(modes, "_launch", lambda *_: result)
    assert modes.control("chatgpt", "chat") == {
        "status": "unconfirmed",
        "pressed": None,
    }


def test_no_retries(mac, monkeypatch):
    calls = []

    def run(argv, **kw):
        calls.append(argv)
        assert argv[-3:] == ["--args", "claude", "cowork"]
        assert kw["timeout"] > 0
        raise subprocess.TimeoutExpired(argv, 1)

    monkeypatch.setattr(modes.subprocess, "run", run)
    assert modes.control("claude", "cowork")["status"] == "unconfirmed"
    assert len(calls) == 1


def test_cli_without_project(tmp_path, monkeypatch, capsys):
    from appweft.__main__ import main

    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "unused"))
    monkeypatch.setattr(sys, "argv", ["appweft", "modes", "claude", "chat"])
    monkeypatch.setattr(
        modes, "control", lambda *args, **kwargs: {"status": "no_verified_switch"}
    )
    with pytest.raises(SystemExit) as exit_info:
        main()
    assert exit_info.value.code == 1
    assert json.loads(capsys.readouterr().out)["status"] == "no_verified_switch"
    assert not list(tmp_path.iterdir())


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS Swift SDK")
def test_native_selector(tmp_path):
    binary = tmp_path / "test-modes"
    subprocess.run(
        [
            "/usr/bin/swiftc",
            "-D",
            "TESTING",
            "-parse-as-library",
            "distribution/macos/ModeSelector.swift",
            "distribution/macos/ProductPicker.swift",
            "tests/ModeSelectorTests.swift",
            "-o",
            binary,
        ],
        check=True,
    )
    subprocess.run([binary], check=True, timeout=10)


def test_activation_retries_only_probes(mac, monkeypatch):
    monkeypatch.setattr(modes, "_activate", lambda target: target == "claude")
    monkeypatch.setattr(modes.time, "sleep", lambda _: None)
    calls = []
    results = iter(
        [
            {"status": "need_one_visible_window", "pressed": False},
            {
                "status": "detected",
                "active": "chat",
                "pressed": False,
                "observed": ["chat", "cowork"],
            },
            {"status": "selection_unconfirmed", "pressed": True},
            {"status": "no_verified_switch", "pressed": False},
        ]
    )

    def launch(_, args):
        calls.append(args)
        return next(results)

    monkeypatch.setattr(modes, "_launch", launch)
    assert (
        modes.control("chatgpt", "work", activate=True)["status"] == "activation_failed"
    )
    assert (
        modes.control("claude", "cowork", activate=True)["status"]
        == "selection_unconfirmed"
    )
    assert calls == [
        ["claude", "inspect"],
        ["claude", "inspect"],
        ["claude", "cowork"],
        ["claude", "inspect"],
    ]


def test_no_match_no_press(mac, monkeypatch):
    monkeypatch.setattr(modes, "_activate", lambda target: True)
    monkeypatch.setattr(modes.time, "sleep", lambda _: None)

    def inspect_only(_, args):
        assert args == ["chatgpt", "inspect"]
        return {"status": "no_verified_switch", "pressed": False}

    monkeypatch.setattr(modes, "_launch", inspect_only)
    assert (
        modes.control("chatgpt", "work", activate=True)["status"]
        == "no_verified_switch"
    )


def test_terminal_only_never_launches_gui(mac, monkeypatch):
    monkeypatch.setenv("APPWEFT_ENABLE_MODES", "1")
    monkeypatch.setenv("APPWEFT_RUNTIME", "terminal")
    monkeypatch.setattr(modes, "_activate", lambda *_: pytest.fail("unexpected GUI"))
    assert "desktop_mode" not in operations(None)
    assert modes.control("claude", "code", activate=True) == {"status": "terminal_only"}


def test_delayed_confirmation_uses_reads(mac, monkeypatch):
    monkeypatch.setattr(modes.time, "sleep", lambda _: None)
    calls = []

    def launch(_, args):
        calls.append(args)
        if args[1] == "inspect":
            return {"status": "detected", "active": "code", "pressed": False}
        return {"status": "selection_unconfirmed", "pressed": True}

    monkeypatch.setattr(modes, "_launch", launch)
    assert modes.control("claude", "code")["status"] == "selected"
    assert calls == [["claude", "code"], ["claude", "inspect"], ["claude", "inspect"]]


def test_hidden_popup_is_opt_in(mac, monkeypatch):
    calls = []

    def launch(_, args):
        calls.append(args)
        if args == ["chatgpt", "probe"]:
            return {"status": "menu_verified", "active": "codex", "pressed": True}
        assert args == ["chatgpt", "inspect"]
        return {"status": "no_verified_switch", "pressed": False}

    monkeypatch.setattr(modes, "_launch", launch)
    assert modes.control("chatgpt")["status"] == "no_verified_switch"
    assert modes.control("chatgpt", "chatgpt")["status"] == "no_verified_switch"
    assert calls == [["chatgpt", "inspect"]] * 2
    assert modes.control("chatgpt", probe_menu=True)["active"] == "codex"
    assert calls[-1] == ["chatgpt", "probe"]


def test_popup_confirmation_never_reselects(mac, monkeypatch):
    monkeypatch.setattr(modes.time, "sleep", lambda _: None)
    calls = []

    def launch(_, args):
        calls.append(args)
        if args == ["chatgpt", "chatgpt", "allow-menu"]:
            return {"status": "selection_unconfirmed", "pressed": True}
        if args == ["chatgpt", "probe"]:
            return {"status": "menu_verified", "active": "chatgpt", "pressed": True}
        return {"status": "no_verified_switch", "pressed": False}

    monkeypatch.setattr(modes, "_launch", launch)
    assert modes.control("chatgpt", "chatgpt", probe_menu=True)["status"] == "selected"
    assert (
        calls
        == [["chatgpt", "chatgpt", "allow-menu"]]
        + [["chatgpt", "inspect"], ["chatgpt", "probe"]] * 2
    )


def test_routing_reports_missing_client_independently(mac, monkeypatch):
    from appweft import clients

    both = {
        "codex": {"available": False, "error": "Install Codex"},
        "claude": {"available": True, "source": "desktop"},
    }
    monkeypatch.setattr(clients, "availability", lambda: both)
    target = invoke(None, "routing", {"target": "chatgpt"})
    assert target["source"] is None and target["modes"] == []
    assert target["runtimes"] == both and target["desktop_view_tool"] is None
    monkeypatch.setenv("APPWEFT_ENABLE_MODES", "1")
    other = invoke(None, "routing", {"target": "claude"})
    assert other["source"] == "desktop" and other["desktop_view_tool"] == "desktop_mode"


def test_visual_mode_is_set_by_host_only(mac, monkeypatch):
    monkeypatch.setenv("APPWEFT_ENABLE_MODES", "1")
    monkeypatch.setenv("APPWEFT_VISUAL_MODES", "1")
    monkeypatch.setattr(modes.time, "sleep", lambda _: None)
    calls = []
    focused = []
    monkeypatch.setattr(
        modes, "_activate", lambda target: focused.append(target) or True
    )

    def launch(_, args):
        calls.append(args)
        if args == ["chatgpt", "inspect", "visual"]:
            return {"status": "detected", "active": "codex", "pressed": False}
        if args == ["chatgpt", "chatgpt", "visual"]:
            return {"status": "selected", "active": "chatgpt", "pressed": True}
        return {"status": "no_verified_switch", "pressed": False}

    monkeypatch.setattr(modes, "_launch", launch)
    params = {"target": "chatgpt", "mode": "chatgpt"}
    with pytest.raises(ValueError):
        invoke(None, "desktop_mode", dict(params, visual=True))
    result = invoke(None, "desktop_mode", params)
    assert result["active"] == "chatgpt" and result["pressed"]
    assert calls == [["chatgpt", "inspect", "visual"], ["chatgpt", "chatgpt", "visual"]]
    assert focused == ["chatgpt"]
    modes.control("claude", "inspect")
    modes.control("chatgpt", "work")
    assert calls[-2:] == [["claude", "inspect"], ["chatgpt", "work"]]


@pytest.mark.parametrize(
    "reason",
    [
        "screen_permission_required",
        "sidebar_unavailable",
        "sidebar_capture_failed",
        "header_unavailable",
        "conflicting_views",
        "recognition_failed",
        "product_unreadable",
        "row_unavailable",
    ],
)
def test_no_press_on_visual_failure(mac, monkeypatch, reason):
    monkeypatch.setenv("APPWEFT_VISUAL_MODES", "1")
    monkeypatch.setattr(modes.time, "sleep", lambda _: None)
    monkeypatch.setattr(modes, "_activate", lambda *_: True)

    def launch(_, args):
        assert args == ["chatgpt", "inspect", "visual"]
        return {
            "status": reason,
            "observed": [],
            "pressed": False,
            "metrics": {"untrusted": 5},
        }

    monkeypatch.setattr(modes, "_launch", launch)
    assert modes.control("chatgpt", "codex", activate=True) == {
        "status": reason,
        "active": None,
        "observed": [],
        "pressed": False,
    }


@pytest.mark.parametrize("method", ["visual", "visual-click", "accessibility"])
def test_generated_config_retains_only_host_choice(mac, monkeypatch, method):
    from appweft.setup import setup

    monkeypatch.setenv("APPWEFT_ENABLE_MODES", "1")
    monkeypatch.setenv("APPWEFT_VISUAL_MODES", method)
    state = mac / "state" / "id"
    project = SimpleNamespace(root=mac, state=state)
    (entry,) = setup(project, "config", None)["mcpServers"].values()
    flags = entry["args"]
    assert flags[flags.index("--desktop-views") + 1] == method
    monkeypatch.setenv("APPWEFT_RUNTIME", "terminal")
    (entry,) = setup(project, "config", None)["mcpServers"].values()
    assert "--desktop-views" not in entry["args"]


def test_click_method_never_retries_or_spills_to_other_clients(mac, monkeypatch):
    monkeypatch.setenv("APPWEFT_VISUAL_MODES", "visual-click")
    calls = []

    def launch(_, args):
        calls.append(args)
        if args == ["chatgpt", "inspect", "visual"]:
            return {"status": "detected", "active": "codex", "pressed": False}
        return {"status": "press_unconfirmed", "pressed": True}

    monkeypatch.setattr(modes, "_launch", launch)
    assert modes.control("chatgpt", "chatgpt")["status"] == "press_unconfirmed"
    assert calls == [
        ["chatgpt", "inspect", "visual"],
        ["chatgpt", "chatgpt", "visual-click"],
    ]
    modes.control("claude", "claude")
    assert calls[-1] == ["claude", "claude"]
