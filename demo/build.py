"""Publish the sample dashboard and selected public demo assets."""

import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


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
        "docs/dashboard.png",
        "demo/llms.txt",
        "server.json",
        "docs/fox.png",
        "docs/crab.png",
        "demo/pear.png",
        "demo/boat.png",
        "demo/demo.js",
        "LICENSE",
        "NOTICE",
    ):
        shutil.copyfile(root / file, dest / Path(file).name)
    models = dest / "models"
    models.mkdir(exist_ok=True)
    for name in (
        "index.html",
        "captions.vtt",
        "model-effort.jpg",
        "model-effort-vertical.jpg",
        "model-effort.mp4",
        "model-effort-vertical.mp4",
    ):
        shutil.copyfile(root / "demo/models" / name, models / name)
    watch = dest / "watch"
    watch.mkdir(exist_ok=True)
    for name in (
        "index.html",
        "watch.css",
        "captions.vtt",
        "app-weft.jpg",
        "app-weft.mp4",
        "app-weft-vertical.jpg",
        "app-weft-vertical.mp4",
    ):
        shutil.copyfile(root / "demo/watch" / name, watch / name)
    with ZipFile(watch / "checkout.zip", "w") as bundle:
        for name in ("shipping.py", "check.py", "README.md", "handoff.json"):
            source = root / "demo/checkout" / name
            bundle.writestr(
                ZipInfo(f"checkout/{name}"),
                source.read_text(encoding="utf-8"),
                compress_type=ZIP_DEFLATED,
            )
    html = (static / "index.html").read_text(encoding="utf-8")
    html = html.replace('<html lang="en">', '<html lang="en" data-sample>')
    html = html.replace(
        "<head>",
        """<head>
    <meta http-equiv="Content-Security-Policy" content="default-src 'self'; connect-src 'self'; img-src 'self' data: blob:; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://vishalbg02.github.io/AppWeft/sample.html">
    <meta property="og:title" content="App Weft · Connect Claude Code and Codex with MCP">
    <meta property="og:description" content="Try a two-way handoff or approve an image batch in a sample project. No installation, sign-in or model calls.">
    <meta property="og:image" content="https://vishalbg02.github.io/AppWeft/dashboard.png">
    <meta property="og:image:alt" content="App Weft project dashboard with image previews, job history and assistant handoffs">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="alternate" type="text/plain" href="llms.txt" title="App Weft documentation">
    <link rel="canonical" href="https://vishalbg02.github.io/AppWeft/">""",
    )
    html = html.replace(
        "<body>",
        """<body>
    <noscript>
      <h1>App Weft connects Claude Code and Codex through MCP</h1>
      <p>Pass selected files between assistants, review code and save image batches locally on macOS and Windows.</p>
      <p>Enable JavaScript for the simulated demo or
      <a href="https://github.com/vishalbg02/AppWeft#quick-start">install App Weft</a>.</p>
    </noscript>""",
    )
    html = html.replace(
        '<script src="ui.js">', '<script src="demo.js"></script><script src="ui.js">'
    )
    (dest / "sample.html").write_text(
        html.replace(
            'rel="canonical" href="https://vishalbg02.github.io/AppWeft/"',
            'rel="canonical" href="https://vishalbg02.github.io/AppWeft/sample.html"',
        ),
        encoding="utf-8",
    )
    for name in ("index.html", "home.css", "home.js"):
        shutil.copyfile(root / "demo" / name, dest / name)
    for folder in ("launch", "gallery"):
        target = dest / folder
        target.mkdir(exist_ok=True)
        names = ("film.mp4", "portrait.mp4", "captions.vtt")
        if folder == "gallery":
            names += (
                "cover.jpg",
                "portrait.jpg",
                "launch.json",
                "copy.json",
                "images.txt",
                "offer.pdf",
                "prices.xlsx",
            )
        else:
            names += ("film.jpg", "portrait.jpg")
        for name in names:
            shutil.copyfile(root / "demo" / folder / name, target / name)
    with ZipFile(dest / "paper-club.zip", "w") as bundle:
        example = root / "demo/gallery"
        checkout = root / "demo/checkout"
        sources = {
            n: example / n
            for n in (
                "index.html",
                "README.md",
                "images.txt",
                "launch.json",
                "copy.json",
                "offer.pdf",
                "prices.xlsx",
            )
        }
        sources.update({n: checkout / n for n in ("check.py", "shipping.py")})
        sources.update({"art/" + n: root / "docs" / n for n in ("fox.png", "crab.png")})
        sources.update(
            {"recorded/" + n: example / n for n in ("titles.txt", "alt.txt")}
        )
        for name, path in sources.items():
            bundle.writestr(
                ZipInfo(f"paper-club/{name}"),
                path.read_bytes(),
                compress_type=ZIP_DEFLATED,
            )


if __name__ == "__main__":
    build(Path("dist/site"))
