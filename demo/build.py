"""Publish only the dashboard and an allowlist of synthetic example files."""

import shutil
from pathlib import Path


def build(dest):
    root = Path(__file__).resolve().parents[1]
    static = root / "appweft/static"
    dest.mkdir(exist_ok=True, parents=True)
    for name in [
        "ui.css",
        "ui.js",
        "weave.svg",
        "logo.png",
        "Manrope.ttf",
        "Manrope-OFL.txt",
    ]:
        shutil.copyfile(static / name, dest / name)
    for file in (
        "docs/fox.png",
        "docs/crab.png",
        "demo/pear.png",
        "demo/boat.png",
        "demo/demo.js",
        "LICENSE",
        "NOTICE",
    ):
        shutil.copyfile(root / file, dest / Path(file).name)
    html = (static / "index.html").read_text(encoding="utf-8")
    html = html.replace('<html lang="en">', '<html lang="en" data-sample>')
    html = html.replace(
        "<head>",
        """<head>
    <meta http-equiv="Content-Security-Policy" content="default-src 'self'; connect-src 'self'; img-src 'self' data: blob:; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
    <meta property="og:title" content="Try App Weft · A local MCP server for Claude Code and Codex">
    <meta property="og:description" content="Explore the sample workspace. See images, files and two-way handoffs with no installation or model calls.">
    <meta property="og:image" content="https://vishalbg02.github.io/AppWeft/fox.png">
    <link rel="canonical" href="https://vishalbg02.github.io/AppWeft/">""",
    )
    html = html.replace(
        '<script src="ui.js">', '<script src="demo.js"></script><script src="ui.js">'
    )
    (dest / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    build(Path("dist/site"))
