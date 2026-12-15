"""Run the user's native clients without importing account secrets."""

import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from .files import read


def command(name):
    custom = os.environ.get(f"APPWEFT_{name.upper()}")
    home = Path.home()
    candidates = [
        shutil.which(name),
        home / ".local/bin" / (name + (".exe" if os.name == "nt" else "")),
        Path("/opt/homebrew/bin") / name,
        Path("/usr/local/bin") / name,
    ]
    if name == "codex":
        for app in ("ChatGPT", "Codex"):
            resources = Path("/Applications") / f"{app}.app/Contents/Resources"
            candidates.extend(
                [
                    resources / "codex-cli/CodexCLI.app/Contents/MacOS/codex",
                    resources / "codex",
                ]
            )
    if os.name == "nt":
        candidates.append(Path(os.environ.get("APPDATA", home)) / "npm" / f"{name}.cmd")
    for candidate in [custom] if custom else candidates:
        if not candidate or not Path(candidate).is_file():
            continue
        path = Path(candidate).absolute()
        if os.name == "nt" and path.suffix.lower() in {".cmd", ".bat", ".ps1"}:
            module = {
                "codex": "@openai/codex/bin/codex.js",
                "claude": "@anthropic-ai/claude-code/cli.js",
            }[name]
            script = path.parent / "node_modules" / module
            node = shutil.which("node")
            if script.is_file() and node:
                return [node, str(script)]
            continue
        return [str(path)]
    raise RuntimeError(
        f"Install {name} or set APPWEFT_{name.upper()} to its executable"
    )


@contextmanager
def process(args, folder, *, interactive=False):
    options = (
        {"creationflags": subprocess.CREATE_NO_WINDOW}
        if os.name == "nt"
        else {"start_new_session": True}
    )
    env = os.environ.copy()
    for key in ("CLAUDECODE", "CODEX_THREAD_ID", "CODEX_INTERNAL_ORIGINATOR_OVERRIDE"):
        env.pop(key, None)
    if interactive:
        for key in ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL"):
            env.pop(key, None)
    with subprocess.Popen(
        args,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL if interactive else subprocess.PIPE,
        cwd=folder,
        env=env,
        **options,
    ) as child:
        try:
            yield child
        finally:
            if child.poll() is None:
                if os.name == "nt":
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(child.pid)],
                        check=False,
                        capture_output=True,
                    )
                else:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                if child.poll() is None:
                    child.kill()
                child.wait()


def run(args, folder, prompt, cancelled, timeout=600):
    with process(args, folder) as child:
        deadline = time.monotonic() + timeout
        payload = prompt.encode()
        while True:
            if cancelled():
                raise InterruptedError("Cancelled")
            if time.monotonic() >= deadline:
                raise TimeoutError(
                    "Provider timed out. Check usage and retry explicitly."
                )
            try:
                out, err = child.communicate(payload, timeout=0.5)
                break
            except subprocess.TimeoutExpired:
                payload = None
    events = []
    for line in out.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    if child.returncode or not events:
        for event in reversed(events):
            message = event.get("result") or event.get("message") or event.get("error")
            if message:
                raise RuntimeError(str(message)[:600])
        raise RuntimeError(err.decode(errors="replace")[-500:] or "No provider events")
    return events


def codex(folder, prompt, images, kind, cancelled):
    args = command("codex") + [
        "exec",
        "--json",
        "--skip-git-repo-check",
        "--ignore-user-config",
        "--ephemeral",
        "--sandbox",
        "read-only",
        "--disable",
        "shell_tool",
        "--disable",
        "hooks",
        "--disable",
        "plugins",
        "--disable",
        "apps",
        "-c",
        'approval_policy="never"',
        "-c",
        'web_search="live"' if kind == "research" else 'web_search="disabled"',
    ]
    if kind != "image":
        args.extend(["--disable", "image_generation"])
    else:
        prompt = (
            "Call the built-in image_gen tool exactly once to create one image. "
            "Use the supplied reference images if present. Return a short caption. "
            "Do not write files yourself or use any fallback.\n" + prompt
        )
    for path in images:
        args.extend(["--image", str(path)])
    events = run(args + ["-"], folder, prompt, cancelled)
    if events[-1]["type"] != "turn.completed":
        raise RuntimeError("Incomplete Codex turn")
    items = [e["item"] for e in events if e.get("type") == "item.completed"]
    messages = [i["text"] for i in items if i["type"] == "agent_message"]
    answer = messages[-1] if messages else ""
    if kind == "research" and not any(i["type"] == "web_search" for i in items):
        raise RuntimeError(
            "No web search event returned. Research could not be verified."
        )
    if kind != "image":
        return answer, None
    thread = next(e["thread_id"] for e in events if e["type"] == "thread.started")
    if not re.fullmatch(r"[\w-]+", thread):
        raise ValueError("Unexpected Codex thread identifier")
    base = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    artifacts = base / "generated_images" / thread
    files = list(artifacts.glob("*.png"))
    if len(files) != 1 or files[0].is_symlink() or artifacts.is_symlink():
        raise RuntimeError(
            f"Expected one PNG from Codex thread {thread}, got {len(files)}. {answer[:350]}"
        )
    return answer, read(files[0])


def request(target, kind, prompt, images, cancelled):
    with tempfile.TemporaryDirectory(prefix="appweft-") as tmp:
        folder = Path(tmp)
        paths = []
        for n, (suffix, data) in enumerate(images):
            path = folder / f"reference-{n}{suffix}"
            path.write_bytes(data)
            paths.append(path)
        if target == "codex":
            return codex(folder, prompt, paths, kind, cancelled)
        args = command("claude") + [
            "-p",
            "--restricted",
            "--strict-mcp-config",
            "--no-session-persistence",
            "--output-format",
            "json",
            "--permission-mode",
            "dontAsk",
            "--tools",
            "Read" if paths else "",
        ]
        if paths:
            args.extend(["--allowedTools", "Read"])
            prompt += "\nInspect the attached images with Read: " + ", ".join(
                p.name for p in paths
            )
        result = run(args, folder, prompt, cancelled)[-1]
        if result.get("is_error"):
            raise RuntimeError(result.get("result", "Claude failed")[:500])
        return result["result"], None
