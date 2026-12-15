"""Install the wheel in a private environment and launch an explicit project."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check", action="store_true", help="Verify package without connecting clients"
    )
    parser.add_argument("--project", type=Path)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    (wheel,) = base.glob("appweft-*.whl")
    venv = base / ".runtime"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        subprocess.run(
            ["uv", "venv", "--python", sys.executable, str(venv)], check=True
        )
    subprocess.run(
        [
            "uv",
            "pip",
            "install",
            "--python",
            str(python),
            "--require-hashes",
            "--only-binary",
            ":all:",
            "-r",
            "requirements.txt",
        ],
        cwd=base,
        check=True,
    )
    subprocess.run(
        ["uv", "pip", "install", "--no-deps", "--python", str(python), str(wheel)],
        check=True,
    )
    project = args.project
    if project is None:
        if args.check:
            project = base
        else:
            value = (
                input("Enter your project folder path: ").strip().strip('"').strip("'")
            )
            if not value:
                sys.exit("Choose a project before starting.")
            project = Path(value)
    project = project.expanduser().resolve(strict=True)
    cmd = [str(python), "-I", "-m", "appweft", "--project", str(project)]
    if args.check:
        result = subprocess.run(
            cmd + ["tools"], capture_output=True, text=True, check=True
        )
        if (
            not {"jobs", "submit", "review", "status"}
            <= json.loads(result.stdout).keys()
        ):
            sys.exit("Missing tools")
        print("App Weft package verified.")
        return
    print("Project", project)
    print(
        "Terminal command",
        python.parent / ("appweft.exe" if os.name == "nt" else "appweft"),
    )
    print(
        "Use one or more integrations. Codex and Claude Desktop registrations are visible to other projects."
    )
    for name in ("claude", "codex", "claude-desktop"):
        label = "ChatGPT Desktop / Codex" if name == "codex" else name
        if input(f"Connect this folder to {label}? [y/N] ").lower() in {"yes", "y"}:
            subprocess.run(cmd + ["connect", name], check=False)
    print("Opening dashboard. Keep this window open while using the dashboard.")
    subprocess.run(cmd + ["dashboard"], check=True)


if __name__ == "__main__":
    main()
