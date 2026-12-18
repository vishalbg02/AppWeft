"""Run the final signed-in checks against a specific pair of packaged artifacts."""

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from fieldcheck import MARKERS, sha

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "windows-run"
RESULT = ROOT / "AppWeft-Windows-Final-Results.zip"
UI = RUN / "Visible test ü"
MODES = ("desktop", "terminal")
AGENTS = ("claude", "codex")
MANUAL = (
    "clean-launch",
    "claude-chat-extension",
    "claude-local-code",
    "chatgpt-local-reverse",
    "visible-thread-link",
    "cleanup",
)
STEPS = (
    "integrity",
    "packaged-smoke",
    "plugin-only",
    *MODES,
    "auto",
    "desktop-live",
    "terminal-live",
    "visible-files",
)
EXE = RUN / "native/appweft" / ("appweft.exe" if os.name == "nt" else "appweft")


def clean_env():
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("APPWEFT_")}
    for key in (
        "OPENAI_API_KEY",
        "CODEX_API_KEY",
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
        "OPENAI_BASE_URL",
        "ANTHROPIC_BASE_URL",
        "CLAUDECODE",
        "CODEX_THREAD_ID",
        "PYTHONOPTIMIZE",
    ):
        env.pop(key, None)
    return dict(env, PYTHONUTF8="1")


def run(cmd, env, timeout=90):
    p = subprocess.run(
        cmd, check=False, cwd=ROOT, env=env, timeout=timeout, capture_output=True
    )
    if p.returncode:
        raise RuntimeError("command-failed")
    return json.loads(p.stdout)


def store_check(data):
    return data.get("profile") == "store"


def observations(data):
    if store_check(data):
        return ("claude-chat-extension", "store-process", "cleanup")
    return MANUAL


def manual_results(notes, labels=MANUAL):
    result = {}
    for name in labels:
        matches = re.findall(
            rf"^{name} (PASS|FAIL|BLOCKED|PENDING) +(.+)$", notes, re.MULTILINE
        )
        result[name] = (
            matches[0][0]
            if len(matches) == 1
            and matches[0][1].strip() not in ("", "add observation")
            else "PENDING"
        )
    return result


def pack(data, reviewed=False):
    notes = (RUN / "WINDOWS.md").read_text(encoding="utf-8-sig") if reviewed else ""
    extra = {}
    if reviewed:
        extra["WINDOWS.md"] = notes.encode()
        patch = RUN / "changes.patch"
        if patch.is_file():
            extra["changes.patch"] = patch.read_text(encoding="utf-8-sig").encode()
        for payload in extra.values():
            if (
                len(payload) > 512000
                or b"\x00" in payload
                or re.search(
                    rb"(?i)(?:[a-z]:[\\/]|/Users/|/home/|codex://|localhost:|127\.0\.0\.1:|bearer\s+|sk-[a-z0-9_-]{14,}|[a-z0-9.+_-]+@[a-z0-9.-]+\.[a-z]{2,}|[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12})",
                    payload,
                )
            ):
                raise ValueError(
                    "Check reviewed files for private data or large/binary content"
                )
    data["manual"] = manual_results(notes, observations(data))
    latest = {a["step"]: a["result"] for a in data["attempts"]}
    steps = (
        ("integrity", "store-paths", "desktop-live", "store-file")
        if store_check(data)
        else STEPS
    )
    statuses = {k: latest.get(k, "PENDING") for k in steps}
    statuses.update(data["manual"])
    data["outstanding"] = [k for k, v in statuses.items() if v != "PASS"]
    data["reviewed_notes"] = reviewed
    summary = [
        "App Weft Windows acceptance",
        data["commit"],
        data["platform"],
        *[f"{k} {v}" for k, v in statuses.items()],
    ]
    if "changes.patch" in extra:
        summary.append(
            "Patch supplied for review. Original build results are separate."
        )
    files = {
        "checks.json": json.dumps(data, indent=2).encode(),
        "summary.txt": ("\n".join(summary) + "\n").encode(),
        **extra,
    }
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in files.items()
    ).encode()
    tmp = RESULT.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for key, buf in files.items():
            z.writestr(key, buf)
    with zipfile.ZipFile(tmp) as z:
        if (
            z.testzip()
            or z.namelist() != list(files)
            or any(z.read(k) != v for k, v in files.items())
        ):
            raise ValueError("Archive verification failed")
    tmp.replace(RESULT)
    if reviewed:
        print(*summary, sep="\n")
        print("Verified", RESULT)


def check_packages(spec):
    archive = ROOT / "dist" / spec["native"]
    bundle = archive.with_suffix(".mcpb")
    for f in (archive, bundle):
        if f.parent != ROOT / "dist" or sha(f) != spec["hashes"][f.name]:
            raise ValueError("package-mismatch")
    with zipfile.ZipFile(archive) as a, zipfile.ZipFile(bundle) as b:
        entry = json.loads(b.read("manifest.json"))["server"]["entry_point"]
        if (
            entry != "appweft/" + EXE.name
            or a.read(entry) != b.read(entry)
            or a.testzip()
            or b.testzip()
        ):
            raise ValueError("bundle-mismatch")
        dest = RUN / "native"
        if not dest.exists():
            if sys.platform == "darwin":
                subprocess.run(["ditto", "-x", "-k", archive, dest], check=True)
            else:
                a.extractall(dest)
        for member in a.infolist():
            if member.is_dir() or member.filename.startswith("__MACOSX/"):
                continue
            if (
                sys.platform == "darwin"
                and (member.external_attr >> 16) & 0o170000 == 0o120000
            ):
                continue
            path = dest / member.filename
            if not path.resolve().is_relative_to(
                dest.resolve()
            ) or path.read_bytes() != a.read(member):
                raise ValueError("extraction-mismatch")
    return "PASS", ["native and extension verified", sha(EXE)]


def probe(mode, *, store=False):
    env = clean_env()
    env["APPWEFT_DATA"] = str(RUN / "state")
    info = run([EXE, "--project", UI, "--runtime", mode, "doctor"], env)
    evidence = []
    ready = True
    for name in AGENTS:
        item = info[name]
        source = item.get("source")
        if source not in MODES:
            source = "missing"
        version = re.search(
            r"\b\d+\.\d+\.\d+(?:-alpha\.\d+)?\b", item.get("version", "")
        )
        auth = item.get("authenticated") is True
        ready &= auth and (mode == "auto" or source == mode)
        if store:
            # Only the two reported Store layouts count. Never return private paths.
            command = item.get("executable") or [""]
            path = str(command[0]).replace(chr(92), "/").lower()
            pattern = (
                r"/openai\.codex_[^/]+__2p2nqsd0c76g0/app/resources/codex\.exe$"
                if name == "codex"
                else r"/claude-data/anthropicpbc\.claude_fnn82j28hfe8t/claude-code/[^/]+/[0-9a-f]{8,64}/claude\.exe$"
            )
            matches = bool(re.search(pattern, path))
            evidence.append({"provider": name, "store_layout": matches})
            ready &= matches
        evidence.append(
            {
                "provider": name,
                "source": source,
                "signed_in": auth,
                "version": version[0] if version else "unknown",
            }
        )
    return ("PASS" if ready else "BLOCKED"), evidence


def exercise(mode):
    env = clean_env()
    if mode == "packaged-smoke":
        cmd = [sys.executable, "distribution/smoke.py"]
        required = [
            "Native extension manifest launched MCP with a selected project.",
            "Packaged dashboard, shared MCP history and download verified.",
            "PASS packaged terminal controls and export",
        ]
    else:
        env["APPWEFT_RUNTIME"] = mode
        cmd = [sys.executable, "distribution/live.py", "--live", "--exe", EXE]
        required = [
            "PASS 13 MCP tools",
            "PASS ask_chatgpt LARCH 727",
            "PASS ask_claude LARCH 735",
            "PASS ask_chatgpt LARCH 731",
            "PASS persistent thread and saved file",
            "PASS terminal retry and shared history",
            "PASS separate process reopened history",
        ]
    p = subprocess.run(
        cmd, check=False, cwd=ROOT, env=env, capture_output=True, timeout=960
    )
    output = (p.stdout + b"\n" + p.stderr).decode("utf8", "replace")
    evidence = [s for s in output.splitlines() if MARKERS.fullmatch(s)]
    if p.returncode or not all(s in evidence for s in required):
        # Show the failure locally. Never add raw output to the return ZIP.
        print("Local diagnostic only:", output[-900:])
        return "FAIL", evidence
    return "PASS", evidence


def plugin():
    """Count tools with an isolated Codex home, no sign-in or direct registration."""
    from appweft import clients, providers
    from appweft.desktop import AppServer

    base = Path(tempfile.mkdtemp(dir=RUN))
    with patch.dict(os.environ, clean_env(), clear=True):
        os.environ["CODEX_HOME"] = str(base / "home")
        os.environ["APPWEFT_DATA"] = str(base / "state")
        (base / "home").mkdir()
        project = base / "plugin project"
        project.mkdir()
        try:
            cli = clients.discover("codex").command
        except RuntimeError:
            return "BLOCKED", ["no Codex runtime"]
        info = run([EXE, "--project", project, "plugin"], os.environ)
        name = info["name"]
        for args in [
            ["marketplace", "add", info["marketplace"]],
            ["add", name + "@" + name + "-local"],
        ]:
            subprocess.run(
                [*cli, "plugin", *args],
                cwd=project,
                check=True,
                timeout=60,
                capture_output=True,
            )
        with providers.process(
            [*cli, "app-server"], project, interactive=True
        ) as child:
            server = AppServer(child, lambda: False, timeout=60)
            server.call(
                "initialize",
                clientInfo={"name": "weft", "version": "0.4.3"},
                capabilities={"experimentalApi": True},
            )
            server.send({"method": "initialized"})
            thread = server.call(
                "thread/start", cwd=str(project), sandbox="read-only", ephemeral=True
            )["thread"]["id"]
            rows = server.call("mcpServerStatus/list", threadId=thread, limit=100)[
                "data"
            ]
            tools = next((row["tools"] for row in rows if row["name"] == name), {})
            if len(tools) != 13 or not {"ask_claude", "ask_chatgpt", "status"}.issubset(
                tools
            ):
                return "FAIL", [len(tools)]
            return "PASS", ["isolated plugin, 13 tools"]


def store_file():
    file = UI / "store.txt"
    if file.is_symlink() or not file.is_file() or file.read_bytes() != b"ASPEN 64":
        return "BLOCKED", ["missing or incorrect store.txt"]
    for job in run([EXE, "--project", UI, "jobs"], clean_env()):
        if job["state"] != "done" or len(job["items"]) != 1:
            continue
        item = job["items"][0]
        if (
            item.get("target") == "chatgpt"
            and item.get("kind") != "inbox"
            and item.get("transport") == "codex-app-server"
            and item.get("desktop_thread")
            and item.get("output") == "store.txt"
            and item.get("answer") == "ASPEN 64"
        ):
            return "PASS", ["automatic desktop job and store.txt matched"]
    return "BLOCKED", ["missing automatic job"]


def visible():
    jobs = run([EXE, "--project", UI, "jobs"], clean_env())
    evidence = []
    first = None
    for target, filename, answer in [
        ("chatgpt", "chat.txt", "ELM 84"),
        ("chatgpt", "code.txt", "PINE 341"),
        ("claude", "reverse.txt", "PINE 332"),
    ]:
        for job in jobs:
            if job["state"] != "done" or len(job["items"]) != 1:
                continue
            item = job["items"][0]
            if (
                item["target"] != target
                or item.get("kind") == "inbox"
                or item.get("output") != filename
            ):
                continue
            path = UI / filename
            if (
                not path.is_file()
                or path.is_symlink()
                or path.read_bytes() != answer.encode()
                or item["answer"] != answer
            ):
                continue
            if filename == "code.txt":
                thread = item.get("desktop_thread")
                if not thread or item.get("desktop_url") != "codex://threads/" + thread:
                    continue
                first = job["thread"]
                print("Local only. Desktop link", item["desktop_url"])
                print(
                    "In a new local Codex session use App Weft ask_claude once with thread",
                    first,
                    "and output reverse.txt. Send only this request: Subtract 9 from the last result and return only the marker, space and new number.",
                )
            if filename == "reverse.txt" and (not first or job["thread"] != first):
                continue
            evidence.append(filename + " " + answer)
            break
    return ("PASS" if len(evidence) == 3 else "BLOCKED"), evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["preflight", "live", "visible", "finish"])
    parser.add_argument("--mode", choices=MODES)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without Python optimization.")
    spec = json.loads((ROOT / "candidate.json").read_bytes())
    if spec["runner_sha256"] != sha(Path(__file__)):
        parser.error("Runner changed. Use a clean copy of this kit.")
    RUN.mkdir(exist_ok=True)
    UI.mkdir(exist_ok=True)
    notes = RUN / "WINDOWS.md"
    if not notes.exists():
        notes.write_text(
            "\n".join(f"{name} PENDING add observation" for name in observations(spec))
            + "\n",
            encoding="utf8",
        )
    if RESULT.exists():
        with zipfile.ZipFile(RESULT) as z:
            data = json.loads(z.read("checks.json"))
        if any(data.get(key) != value for key, value in spec.items()):
            parser.error("Use a new kit folder for each build.")
    else:
        data = {
            **spec,
            "platform": f"{platform.system()} {platform.version()} {platform.machine()}",
            "attempts": [],
        }
    if args.action == "finish":
        pack(data, True)
        return int(bool(data["outstanding"]))

    def record(step, fn, *params):
        start = time.monotonic()
        print("Checking", step, flush=True)
        try:
            result, evidence = fn(*params)
        except Exception as exc:  # noqa: BLE001 - record the failed stage and keep going
            result, evidence = "FAIL", [type(exc).__name__]
            print("Local diagnostic only:", str(exc)[:300])
        data["attempts"].append(
            {
                "step": step,
                "result": result,
                "evidence": evidence,
                "seconds": round(time.monotonic() - start, 1),
                "utc": datetime.now(UTC).isoformat(),
            }
        )
        pack(data)
        print(step, result, evidence, flush=True)
        return result == "PASS"

    if not record("integrity", check_packages, spec):
        return 1
    if store_check(spec):
        if args.action == "visible":
            return int(not record("store-file", store_file))
        ready = record("store-paths", lambda: probe("desktop", store=True))
        if args.action == "preflight" or not ready:
            return int(not ready)
        if any(
            a["step"] == "desktop-live" and a["result"] == "PASS"
            for a in data["attempts"]
        ):
            print("Already completed desktop")
            return 0
        return int(not record("desktop-live", exercise, "desktop"))
    if args.action == "visible":
        return int(not record("visible-files", visible))
    ok = True
    if args.action == "preflight":
        ok = record("packaged-smoke", exercise, "packaged-smoke")
        ok &= record("auto", probe, "auto")
        ok &= record("plugin-only", plugin)
    for mode in [args.mode] if args.mode else MODES:
        ready = record(mode, probe, mode)
        ok &= ready
        if args.action == "live":
            passed = any(
                a["step"] == mode + "-live" and a["result"] == "PASS"
                for a in data["attempts"]
            )
            if passed:
                print("Already completed", mode)
            elif ready:
                ok &= record(mode + "-live", exercise, mode)
            else:
                record(mode + "-live", lambda: ("BLOCKED", ["client not ready"]))
    print("Return archive", RESULT)
    return int(not ok)


if __name__ == "__main__":
    sys.exit(main())
