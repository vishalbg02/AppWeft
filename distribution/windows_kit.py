"""Package a specific release and its source with the one-visit Windows checks."""

import argparse
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from fieldcheck import ROOT, sha


def build(rev, assets, output, label="Windows-amd64", *, store=False):
    if not re.fullmatch(r"[a-f0-9]{40}", rev):
        raise ValueError("Use a full commit ID")
    native = assets / f"App-Weft-0.4.1-{label}.zip"
    files = (native, native.with_suffix(".mcpb"))
    spec = {
        "commit": rev,
        "native": native.name,
        "hashes": {p.name: sha(p) for p in files},
    }
    if store:
        spec["profile"] = "store"
    runner = ROOT / "distribution/final_windows.py"
    spec["runner_sha256"] = sha(runner)
    source = subprocess.check_output(["git", "archive", "--format=zip", rev], cwd=ROOT)
    with ZipFile(io.BytesIO(source)) as tree, ZipFile(output, "w", ZIP_DEFLATED) as z:
        for path in tree.namelist():
            if (
                not path.startswith((".github/", "dist/"))
                and path
                not in (
                    "distribution/final_windows.py",
                    "docs/FINAL-WINDOWS.md",
                    "docs/STORE-RECHECK.md",
                    "distribution/windows_kit.py",
                )
                and not path.endswith("/")
            ):
                z.writestr(path, tree.read(path))
        z.write(runner, "distribution/final_windows.py")
        procedure = "STORE-RECHECK.md" if store else "FINAL-WINDOWS.md"
        z.write(ROOT / "docs" / procedure, "START-HERE.md")
        for file in files:
            z.write(file, "dist/" + file.name)
        z.writestr("candidate.json", json.dumps(spec, indent=2))
    with ZipFile(output) as z:
        if z.testzip() or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("Kit archive failed verification")
    print(output, sha(output))


def rehearse(kit):
    with tempfile.TemporaryDirectory(prefix="weft-") as name:
        base = Path(name)
        with ZipFile(kit) as z:
            z.extractall(base)
        for action in ("preflight", "visible", "finish"):
            result = subprocess.run(
                [sys.executable, "distribution/final_windows.py", action],
                cwd=base,
                check=False,
                timeout=300,
            )
            if result.returncode not in (0, 1):
                raise RuntimeError("Unexpected runner exit")
        with ZipFile(base / "AppWeft-Windows-Final-Results.zip") as z:
            data = json.loads(z.read("checks.json"))
            steps = {a["step"]: a["result"] for a in data["attempts"]}
            if data.get("profile") == "store":
                if (
                    not data["reviewed_notes"]
                    or steps.get("integrity") != "PASS"
                    or steps.get("store-paths") not in ("PASS", "BLOCKED")
                    or steps.get("store-file") != "BLOCKED"
                    or not {"desktop-live", "store-process", "claude-chat-extension"}
                    <= set(data["outstanding"])
                ):
                    raise RuntimeError("Store check misreported coverage")
                print("Offline Store rehearsal passed. No live checks claimed.")
                return
            if (
                not data["reviewed_notes"]
                or steps.get("packaged-smoke") != "PASS"
                or steps.get("integrity") != "PASS"
                or steps.get("visible-files") != "BLOCKED"
                or not {"terminal-live", "desktop-live"} <= set(data["outstanding"])
            ):
                raise RuntimeError("Offline rehearsal misreported coverage")
        print("Offline kit rehearsal passed. Live and visible tests remain open.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit")
    parser.add_argument("assets", type=Path)
    parser.add_argument("--rehearse", action="store_true")
    parser.add_argument("--store", action="store_true")
    args = parser.parse_args()
    out = (
        ROOT
        / "dist"
        / ("AppWeft-Store-Check.zip" if args.store else "AppWeft-Windows-Final-Kit.zip")
    )
    out.parent.mkdir(exist_ok=True)
    build(args.commit, args.assets, out, store=args.store)
    if args.rehearse:
        rehearse(out)
