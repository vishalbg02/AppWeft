"""Build a separate local app so Accessibility can be granted only to the selector."""

import plistlib
import subprocess
import sys
from pathlib import Path


def build(parent: Path):
    app = parent / "App Weft Sidebar.app"
    contents = app / "Contents"
    binary = contents / "MacOS" / "AppWeftSidebar"
    binary.parent.mkdir(parents=True, exist_ok=True)
    info = {
        "CFBundleExecutable": binary.name,
        "CFBundleIdentifier": "io.github.vishalbg02.appweft.sidebar",
        "CFBundleName": app.stem,
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": "0.2",
        "CFBundleVersion": "2",
        "NSScreenCaptureUsageDescription": "Verify the ChatGPT sidebar product label and menu locally when visual checks are enabled.",
        "LSUIElement": True,
        "NSAccessibilityUsageDescription": "Check and switch views in ChatGPT and Claude.",
    }
    (contents / "Info.plist").write_bytes(plistlib.dumps(info))
    source = Path(__file__).with_name("ModeSelector.swift")
    subprocess.run(
        [
            "/usr/bin/swiftc",
            "-parse-as-library",
            "-O",
            source,
            source.with_name("ProductPicker.swift"),
            "-o",
            binary,
        ],
        check=True,
    )
    subprocess.run(["/usr/bin/codesign", "-fs", "-", app], check=True)
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", app], check=True)
    return app


if __name__ == "__main__":
    print(build(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build")))
