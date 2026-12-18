"""Prepare a documentation-only Python post-release from verified 0.4.1 sources."""

import subprocess
import tempfile
from email.parser import BytesParser
from pathlib import Path
from shutil import copyfile, copytree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.4.1"
POST = VERSION + ".post1"


def read_wheel(path, version):
    with ZipFile(path) as wheel:
        prefix = f"appweft-{version}.dist-info/"
        metadata = BytesParser().parsebytes(wheel.read(prefix + "METADATA"))
        if metadata["Version"] != version or metadata["Name"] != "appweft":
            raise ValueError("Wrong package identity")
        del metadata["Version"]
        files = {
            name.replace(prefix, "dist-info/"): wheel.read(name)
            for name in wheel.namelist()
            if name not in {prefix + "METADATA", prefix + "RECORD"}
        }
    return sorted(metadata.items()), files, metadata.get_payload(decode=True)


def main():
    release = Path(f"appweft-{VERSION}-py3-none-any.whl")
    headers, files, _ = read_wheel(release, VERSION)
    description = (ROOT / "distribution/PYPI.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ["LICENSE", "NOTICE"]:
            copyfile(ROOT / name, folder / name)
        copytree(ROOT / "appweft", folder / "appweft")
        (folder / "README.md").write_text(description, encoding="utf-8")
        project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        (folder / "pyproject.toml").write_text(
            project.replace(f'version = "{VERSION}"', f'version = "{POST}"', 1),
            encoding="utf-8",
        )
        subprocess.run(["uv", "build", "--wheel"], cwd=folder, check=True)
        wheel = folder / f"dist/appweft-{POST}-py3-none-any.whl"
        new_headers, new_files, body = read_wheel(wheel, POST)
        if new_headers != headers or new_files != files:
            raise ValueError(
                "Unexpected runtime, license, entry point or dependency change"
            )
        if (
            body.decode("utf-8").strip() != description.strip()
            or "0.4.0" in description
        ):
            raise ValueError("Wheel description mismatch")
        Path("checked").mkdir(exist_ok=True)
        copyfile(wheel, Path("checked") / wheel.name)
        print(
            f"Verified {len(files)} identical files and unchanged metadata fields except Version"
        )


if __name__ == "__main__":
    main()
