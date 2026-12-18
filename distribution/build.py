"""Build a source-independent bundle with a locked runtime for either desktop OS."""

import subprocess
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    dist = Path("dist")
    dist.mkdir(exist_ok=True)
    subprocess.run(["uv", "build", "--wheel"], check=True)
    subprocess.run(
        [
            "uv",
            "export",
            "--locked",
            "--no-dev",
            "--no-emit-project",
            "--no-header",
            "--output-file",
            "dist/requirements.txt",
        ],
        stdout=subprocess.DEVNULL,
        check=True,
    )
    wheel = dist / "appweft-0.4.2-py3-none-any.whl"
    bundle = dist / "App-Weft-0.4.2.zip"
    with ZipFile(bundle, "w", compression=ZIP_DEFLATED) as archive:
        for name in (
            "PLAN.md",
            "VERIFICATION.md",
            "docs/dashboard.png",
            "docs/reference-edit.png",
            "docs/MAC-VIEWS.md",
            "LICENSE",
            "NOTICE",
            "SECURITY.md",
            "CONTRIBUTING.md",
        ):
            archive.write(name, "App Weft/" + name)
        archive.write("distribution/START.md", "App Weft/README.md")
        for path in (
            wheel,
            dist / "requirements.txt",
            Path("distribution/start.py"),
            Path("distribution/App Weft.command"),
            Path("distribution/App Weft.cmd"),
        ):
            archive.write(path, "App Weft/" + path.name)
    (dist / "SHA256SUMS").write_text(
        "".join(
            f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
            for path in (wheel, bundle)
        ),
        encoding="ascii",
        newline="\n",
    )
    print(bundle)


if __name__ == "__main__":
    main()
