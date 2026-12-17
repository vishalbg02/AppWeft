"""Local desktop tab control. Never submits prompts or collects answers."""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from filelock import FileLock, Timeout
from platformdirs import user_cache_path

WORK = {"chatgpt": "work", "claude": "cowork"}
VIEWS = {"chatgpt": ("chatgpt", "codex"), "claude": ("claude", "code")}
STATUSES = {
    "visual_unsupported",
    "sidebar_unavailable",
    "screen_permission_required",
    "sidebar_capture_failed",
    "recognition_failed",
    "product_unreadable",
    "conflicting_views",
    "header_unavailable",
    "row_unavailable",
    "mode_unavailable",
    "menu_verified",
    "trusted",
    "permission_required",
    "app_not_running",
    "multiple_instances",
    "identity_unverified",
    "need_one_visible_window",
    "window_changed",
    "scan_incomplete",
    "no_verified_switch",
    "detected",
    "already_selected",
    "selected",
    "press_unconfirmed",
    "selection_unconfirmed",
}


def helper():
    root = (
        Path(sys.executable).parent
        if getattr(sys, "frozen", False)
        else Path(__file__).resolve().parents[1] / "build"
    )
    return root / "App Weft Sidebar.app"


def _launch(app, args):
    # LaunchServices gives the helper its own Accessibility identity. The child
    # receives only fixed enums. Never trust an executable from the project cwd.
    with tempfile.TemporaryDirectory(prefix="appweft-modes-") as temp:
        report = Path(temp) / "result.json"
        report.touch(mode=0o600)
        subprocess.run(
            [
                "/usr/bin/open",
                "-n",
                "-W",
                "-g",
                "--stdout",
                report,
                app,
                "--args",
                *args,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=65 if args[-1] == "visual" and args[1] == "inspect" else 18,
            check=True,
        )
        if report.stat().st_size > 1024:
            raise ValueError("Invalid mode report")
        return json.loads(report.read_bytes())


def _validated(result, target, mode):
    if not isinstance(result, dict) or result.get("status") not in STATUSES:
        raise ValueError("Invalid mode report")
    status = result["status"]
    pressed = result.get("pressed")
    observed = result.get("observed", [])
    active = result.get("active")
    names = {"chat", WORK[target], *VIEWS[target]} if target in WORK else set()
    action = status in {
        "menu_verified",
        "selected",
        "press_unconfirmed",
        "selection_unconfirmed",
    }
    has_active = status in {"menu_verified", "detected", "selected", "already_selected"}
    if (
        not isinstance(observed, list)
        or any(name not in names for name in observed)
        or (active is not None and active not in names)
        or pressed is not action
        or (active is not None) != has_active
        or (pressed and mode in {"inspect", "authorize", "authorize-screen"})
        or (status in {"selected", "already_selected"} and active != mode)
        or (status == "detected" and (mode != "inspect" or active is None))
        or (status == "trusted" and mode not in {"authorize", "authorize-screen"})
        or (
            status == "menu_verified"
            and (
                target != "chatgpt"
                or active not in VIEWS["chatgpt"]
                or mode not in ("probe", active)
            )
        )
    ):
        raise ValueError("Inconsistent mode report")
    return {
        "status": status,
        "active": active,
        "observed": observed,
        "pressed": pressed,
    }


def _activate(target):
    name, bundle, team = {
        "chatgpt": ("ChatGPT", "com.openai.codex", "2DC432GLL2"),
        "claude": ("Claude", "com.anthropic.claudefordesktop", "Q6L2SF6YDW"),
    }[target]
    path = Path("/Applications", name + ".app")
    if not path.is_dir():
        return False
    requirement = f'anchor apple generic and identifier "{bundle}" and certificate leaf[subject.OU] = "{team}"'
    for command in (
        ["/usr/bin/codesign", "--verify", "--strict", "-R=" + requirement, path],
        ["/usr/bin/open", "-a", path],
    ):
        check = subprocess.run(command, check=False, timeout=10, capture_output=True)
        if check.returncode:
            return False
    return True


def _read(app, target, probe_menu=False, *, visual=False):
    if visual:
        return _validated(
            _launch(app, [target, "inspect", "visual"]), target, "inspect"
        )
    result = _validated(_launch(app, [target, "inspect"]), target, "inspect")
    if probe_menu and target == "chatgpt" and result["status"] == "no_verified_switch":
        return _validated(_launch(app, [target, "probe"]), target, "probe")
    return result


def control(target, mode="inspect", *, activate=False, probe_menu=False):
    authorize = target == "macos" and mode in ("authorize", "authorize-screen")
    if not authorize and (
        target not in WORK
        or mode not in ("inspect", "chat", WORK[target], *VIEWS[target])
    ):
        raise ValueError(
            "Choose chatgpt with chatgpt/codex or claude with claude/code. Separate chat/work or chat/cowork tabs require those exact controls."
        )
    if sys.platform != "darwin":
        return {"status": "unsupported_platform"}
    if os.environ.get("APPWEFT_RUNTIME") == "terminal":
        return {"status": "terminal_only"}
    app = helper()
    if not app.is_dir():
        return {"status": "helper_missing"}
    visual = (
        target == "chatgpt"
        and mode in ("inspect", *VIEWS["chatgpt"])
        and visual_enabled()
    )
    args = [mode] if authorize else [target, mode]
    if visual:
        args.append(visual_method())
    elif target == "chatgpt" and mode in VIEWS[target] and probe_menu:
        args.append("allow-menu")
    try:
        # All projects share one desktop. Do not queue a stale tab change.
        folder = user_cache_path("AppWeft", ensure_exists=True)
        with FileLock(str(folder / "modes.lock"), timeout=0):
            if activate and not authorize:
                if not _activate(target):
                    return {"status": "activation_failed"}
                # Give the newly foregrounded app time to expose its main window.
                # Only retry a read. A request that might press a tab runs once.
                for delay in (0.35, 0.65, 1, 2):
                    time.sleep(delay)
                    probe = _read(app, target, probe_menu, visual=visual)
                    if probe["status"] not in {
                        "need_one_visible_window",
                        "app_not_running",
                    }:
                        break
                if mode == "inspect" or probe["status"] not in {
                    "detected",
                    "menu_verified",
                }:
                    return probe
            if mode == "inspect":
                return _read(app, target, probe_menu, visual=visual)
            if (
                target == "chatgpt"
                and mode in VIEWS[target]
                and not probe_menu
                and not activate
            ):
                probe = _read(app, target, visual=visual)
                if probe["status"] != "detected":
                    return probe
            result = _validated(_launch(app, args), target, mode)
            if result["status"] == "selection_unconfirmed":
                # A renderer can temporarily disappear during a view change.
                # Confirm from fresh reads, never issue a second press.
                for delay in (0.4, 0.25):
                    time.sleep(delay)
                    read = _read(app, target, probe_menu, visual=visual)
                    if (
                        read["status"] not in {"detected", "menu_verified"}
                        or read["active"] != mode
                    ):
                        return result
                result.update(status="selected", active=mode)
            return result
    except Timeout:
        return {"status": "busy"}
    except (OSError, TypeError, ValueError, subprocess.SubprocessError):
        return {"status": "unconfirmed", "pressed": None}


def enabled():
    return (
        sys.platform == "darwin"
        and os.environ.get("APPWEFT_RUNTIME") != "terminal"
        and os.environ.get("APPWEFT_ENABLE_MODES") == "1"
        and helper().is_dir()
    )


def visual_enabled():
    return os.environ.get("APPWEFT_VISUAL_MODES") in ("1", "visual", "visual-click")


def visual_method():
    if os.environ.get("APPWEFT_VISUAL_MODES") == "visual-click":
        return "visual-click"
    return "visual"
