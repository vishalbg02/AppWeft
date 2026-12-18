"""Collect shareable, structured evidence from a disposable App Weft checkout."""

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
REPORT = OUT / "AppWeft-results.zip"
PYTHON = sys.executable
MARKERS = re.compile(
    r"FAIL (?:PDF and spreadsheet|web research|temporary Codex CLI|image review and export) (?:RuntimeError|OSError|ValueError|KeyError)|"
    r"PASS (?:13 MCP tools|ask_(?:claude|chatgpt) LARCH (?:727|735|731)|"
    r"terminal retry and shared history|packaged terminal controls and export|"
    r"persistent thread and saved file|paused after first image\. Resuming\.|"
    r"(?:fox|crab)\.png \d{1,5} \d{1,5}(?: [a-f0-9]{64})?|"
    r"unchanged sample and both previews|separate process reopened history|"
    r"PDF and spreadsheet|web research|temporary Codex CLI|image review and export)|"
    r"(?:claude|codex) (?:[0-9.]+(?:-alpha\.\d+)?|version unavailable)|"
    r"\d+ passed(?:, \d+ skipped)? in [0-9.]+s|"
    r"Native extension manifest launched MCP with a selected project\.|"
    r"Portable MCP, queue worker, image attachment and project output verified\.|"
    r"Packaged dashboard, shared MCP history and download verified\."
)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sources():
    digest = hashlib.sha256()
    for directory in ["appweft", "distribution", "tests", "demo"]:
        for path in sorted((ROOT / directory).rglob("*")):
            if path.is_file() and path.suffix in {
                ".py",
                ".js",
                ".css",
                ".html",
                ".svg",
            }:
                digest.update(path.relative_to(ROOT).as_posix().encode())
                digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    for name in ["pyproject.toml", "uv.lock"]:
        digest.update((ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def save(data):
    # No logs, local files, full prompts, account details or untrusted strings in the archive.
    summary = ["App Weft 0.4.4", data["platform"], data["utc"]]
    for step in data["checks"]:
        summary.append(f"{step['result']}  {step['name']}  ({step['seconds']}s)")
        summary.extend("    " + row for row in step["evidence"])
    temp = REPORT.with_suffix(".tmp")
    with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("summary.txt", "\n".join(summary) + "\n")
        z.writestr("checks.json", json.dumps(data, indent=2))
    with zipfile.ZipFile(temp) as z:
        if z.testzip() is not None:
            raise RuntimeError("Invalid report ZIP")
    temp.replace(REPORT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Use signed-in clients for synthetic handoffs, analysis, research, and two generated images. Uses provider quota.",
    )
    parser.add_argument(
        "--only-live",
        action="store_true",
        help="Retry live checks using the existing package. Requires --live.",
    )
    parser.add_argument(
        "--commit", type=str, default="", help="Source revision (40 hexadecimal digits)"
    )
    args = parser.parse_args()
    if args.only_live and not args.live:
        parser.error("--only-live requires --live")
    if args.commit and not re.fullmatch("[a-f0-9]{40}", args.commit):
        parser.error("Use a full lowercase Git commit hash")
    os.chdir(ROOT)
    OUT.mkdir(exist_ok=True)
    platform_name = platform.system()
    suffix = "Windows-amd64" if platform_name == "Windows" else "macOS-arm64"
    native = OUT / f"App-Weft-0.4.4-{suffix}.zip"
    native_exe = (
        OUT / "appweft" / ("appweft.exe" if platform_name == "Windows" else "appweft")
    )
    data = {
        "platform": f"{platform_name} {platform.version() if os.name == 'nt' else platform.release()} {platform.machine()}",
        "python": platform.python_version(),
        "commit": args.commit,
        "utc": datetime.now(UTC).isoformat(),
        "source_sha256": sources(),
        "checks": [],
        "artifacts": {},
    }
    if REPORT.exists():
        with zipfile.ZipFile(REPORT) as previous:
            prior = json.loads(previous.read("checks.json"))
        if args.only_live:
            if (
                prior["source_sha256"] != data["source_sha256"]
                or not native_exe.is_file()
                or prior["artifacts"].get(native_exe.name) != sha(native_exe)
            ):
                parser.error("Source or executable changed. Run the complete checks.")
            data["checks"] = [
                item for item in prior["checks"] if item["name"] != "live"
            ]
        REPORT.rename(OUT / f"previous-{time.time_ns()}.zip")

    def run(name, command, timeout=600):
        print("Checking", name, flush=True)
        start = time.monotonic()
        evidence = []
        result = "FAIL"
        try:
            process = subprocess.run(
                command, capture_output=True, timeout=timeout, check=False
            )
            output = (process.stdout + b"\n" + process.stderr).decode(
                "utf-8", "replace"
            )
            evidence = [line for line in output.splitlines() if MARKERS.fullmatch(line)]
            if process.returncode == 0:
                result = "PASS"
            else:
                print(output[-3500:], file=sys.stderr)
        except subprocess.TimeoutExpired:
            result = "TIMEOUT"
        except OSError as error:
            print(error, file=sys.stderr)
            result = "BLOCKED"
        print(result, name, flush=True)
        data["checks"].append(
            {
                "name": name,
                "result": result,
                "seconds": round(time.monotonic() - start, 1),
                "evidence": evidence,
            }
        )
        save(data)
        return result == "PASS"

    if not args.only_live:
        run(
            "lint",
            [PYTHON, "-m", "ruff", "check", "appweft", "tests", "distribution", "demo"],
        )
        run(
            "format",
            [
                PYTHON,
                "-m",
                "ruff",
                "format",
                "--check",
                "appweft",
                "tests",
                "distribution",
                "demo",
            ],
        )
        run("tests", [PYTHON, "-m", "pytest", "-q"])
        if run("source-bundle", [PYTHON, "distribution/build.py"]):
            with zipfile.ZipFile(OUT / "App-Weft-0.4.4.zip") as z:
                folder = OUT / f"launcher-{time.time_ns()}"
                z.extractall(folder)
            launcher = folder / "App Weft" / "start.py"
            run("launcher", [PYTHON, str(launcher), "--check"])
        built = run("native-build", [PYTHON, "distribution/native.py"], 1200)
        if built:
            run("unpacked-mcp-and-dashboard", [PYTHON, "distribution/smoke.py"])
    else:
        built = True
    for path in [
        OUT / "App-Weft-0.4.4.zip",
        native,
        native.with_suffix(".mcpb"),
        native_exe,
    ]:
        if path.is_file():
            data["artifacts"][path.name] = sha(path)
    save(data)
    if args.live:
        cmd = [PYTHON, "distribution/live.py", "--live", "--images", "--extended"]
        if built and native_exe.is_file():
            cmd += ["--exe", str(native_exe)]
        run("live", cmd, timeout=3000)
    print("Share dist/AppWeft-results.zip after reviewing its two files.")
    if any(step["result"] != "PASS" for step in data["checks"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
