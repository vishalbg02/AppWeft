"""Create a standalone runtime and archive it with native file permissions."""

import hashlib
import os
import platform
import shutil
import subprocess
import sys
from importlib.metadata import distributions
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
            # Image handling needs no expression evaluator or native math extension.
            "--exclude-module",
            "PIL.ImageMath",
            "--exclude-module",
            "PIL._imagingmath",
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
    shutil.copy("distribution/START.md", root / "README.md")
    for file in (
        "VERIFICATION.md",
        "PLAN.md",
        "docs/dashboard.png",
        "docs/reference-edit.png",
        "docs/MAC-VIEWS.md",
        "LICENSE",
        "NOTICE",
        "SECURITY.md",
        "CONTRIBUTING.md",
    ):
        (root / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(file, root / file)
    notices = root / "third-party"
    notices.mkdir(exist_ok=True)
    for dist in distributions():
        name = dist.metadata["Name"]
        if name.lower() == "appweft":
            continue
        for entry in dist.files or []:
            if ".." in entry.parts or entry.is_absolute():
                continue
            if entry.name.lower().startswith(
                ("license", "copying", "notice", "third_party_notices")
            ) and entry.suffix in ("", ".md", ".txt", ".rst"):
                dest = notices / name / str(entry)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(dist.locate_file(entry), dest)
    for path in (
        Path(sys.base_prefix) / "LICENSE.txt",
        Path(os.__file__).parent / "LICENSE.txt",
    ):
        if path.is_file():
            shutil.copyfile(path, notices / "Python-LICENSE.txt")
            break
    system = {"Darwin": "macOS"}.get(platform.system(), platform.system())
    label = f"App-Weft-0.4.4-{system}-{platform.machine().lower()}"
    if sys.platform == "darwin":
        if os.environ.get("APPWEFT_BUILD_MODES") == "1":
            from macos.build import build as build_modes

            build_modes(root)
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
        f"{checksum}  {archive.name}\n", encoding="ascii", newline="\n"
    )
    print(archive)
    from extension import build

    build(root, archive.with_suffix(".mcpb"))


if __name__ == "__main__":
    main()
