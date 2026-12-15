"""Create a standalone runtime and archive it with native file permissions."""

import hashlib
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    root = Path("dist/appweft")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--onedir",
            "--name",
            "appweft",
            "--specpath",
            "build",
            "--paths",
            str(Path.cwd()),
            "--log-level",
            "WARN",
            "--collect-data",
            "appweft",
            "--recursive-copy-metadata",
            "mcp",
            "--icon",
            str(Path("appweft/static/logo.png").resolve()),
            "distribution/portable.py",
        ],
        check=True,
    )
    for file in ("README.md", "VERIFICATION.md", "PLAN.md", "docs/dashboard.png"):
        (root / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(file, root / file)
    system = {"Darwin": "macOS"}.get(platform.system(), platform.system())
    label = f"App-Weft-0.1.0-{system}-{platform.machine().lower()}"
    if sys.platform == "darwin":
        archive = Path("dist", label + ".zip")
        subprocess.run(
            ["ditto", "-c", "-k", "--keepParent", str(root), str(archive)], check=True
        )
    else:
        archive = Path(
            shutil.make_archive(str(Path("dist", label)), "zip", "dist", "appweft")
        )
    with archive.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    archive.with_suffix(".sha256").write_text(
        f"{checksum}  {archive.name}\n", encoding="ascii"
    )
    print(archive)


if __name__ == "__main__":
    main()
