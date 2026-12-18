"""Build an offline-installable native Claude Desktop extension."""

import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def manifest(platform):
    entry = "appweft/appweft" + (".exe" if platform == "win32" else "")
    return {
        "manifest_version": "0.3",
        "name": "appweft",
        "display_name": "App Weft",
        "version": "0.4.2",
        "description": "Ask Codex or Claude Code to work with files inside one trusted project. Selected inputs are sent to the chosen provider.",
        "author": {"name": "App Weft contributors"},
        "homepage": "https://github.com/vishalbg02/AppWeft",
        "license": "Apache-2.0",
        "icon": "logo.png",
        "compatibility": {"platforms": [platform]},
        "user_config": {
            "project": {
                "type": "directory",
                "title": "Trusted project folder",
                "description": "The connected assistant can read files and job history here, send selected content to providers and save new outputs.",
                "required": True,
            }
        },
        "server": {
            "type": "binary",
            "entry_point": entry,
            "mcp_config": {
                "command": "${__dirname}/" + entry,
                "args": ["--project", "${user_config.project}", "mcp"],
            },
        },
        "tools_generated": True,
    }


def build(root, output):
    spec = manifest(sys.platform)
    if not (root.parent / spec["server"]["entry_point"]).is_file():
        raise RuntimeError("Build the matching native app first.")
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as bundle:
        bundle.writestr("manifest.json", json.dumps(spec, indent=2))
        bundle.write("appweft/static/logo.png", "logo.png")
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            if not path.resolve().is_relative_to(root.resolve()):
                raise RuntimeError("Native file points outside the package")
            # Bundle regular files for hosts that don't preserve symlinks.
            bundle.write(path, path.relative_to(root.parent))
    with output.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    output.with_suffix(".mcpb.sha256").write_text(
        f"{digest}  {output.name}\n", encoding="ascii", newline="\n"
    )
    print(output)


if __name__ == "__main__":
    (native,) = Path("dist").glob(
        f"App-Weft-0.4.2-{'macOS' if sys.platform == 'darwin' else 'Windows'}-*.zip"
    )
    build(Path("dist/appweft"), native.with_suffix(".mcpb"))
