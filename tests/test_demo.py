"""Exercise the static site from a subdirectory, as deployed on Pages."""

import json
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from test_ui import running


def test_sample_is_static_and_resettable(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    site = tmp_path / "dist/site"
    root = build.parents[1]
    assert (site / "dashboard.png").read_bytes() == (
        root / "docs/dashboard.png"
    ).read_bytes()
    assert (site / "server.json").read_bytes() == (root / "server.json").read_bytes()
    registry_name = json.loads((site / "server.json").read_text())["name"]
    assert registry_name.replace("/", "%2F") in (site / "llms.txt").read_text()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=site.parent)
    )
    url = f"http://127.0.0.1:{server.server_port}/site/"
    allowed = {url, *(url + f.name for f in site.iterdir())}
    with running(server), sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page()
        page.set_default_timeout(6000)
        errors, requests = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda req: requests.append((req.method, req.url)))
        page.goto(url)
        expect(page.locator('meta[property="og:image"]')).to_have_attribute(
            "content", "https://vishalbg02.github.io/AppWeft/dashboard.png"
        )
        expect(page.get_by_role("link", name="Get App Weft")).to_have_attribute(
            "href", "https://github.com/vishalbg02/AppWeft#quick-start"
        )
        expect(page.locator(".art img[src]")).to_have_count(4)
        page.evaluate("Promise.all(Array.from(document.images, image=>image.decode()))")
        page.locator("#search").fill("crab.png")
        expect(page.locator(".job")).to_have_count(1)
        page.locator("#nav-files").click()
        page.locator(".file").first.click()
        page.get_by_role("button", name="Ask Claude").click()
        expect(page.locator("[name=files]")).to_have_value("art/fox.png")
        expect(page.locator("[name=target]")).to_have_value("claude")
        page.locator("[name=prompt]").fill("What animal is this?")
        page.locator("[name=output]").fill("synthetic.html")
        page.locator("#send").click()
        expect(page.locator(".answer")).to_contain_text("Sample reply")
        with page.expect_download() as downloaded:
            page.locator("article").get_by_text("Download").click()
        assert downloaded.value.suggested_filename == "sample.txt"
        page.locator("#nav-home").click()
        page.get_by_role("button", name="Image batch").click()
        page.locator("[name=prompt]").fill("one.png | pear\ntwo.png | boat")
        page.locator("[name=sample]").check()
        page.locator("#send").click()
        page.get_by_text("Approve & resume").click()
        expect(page.locator("article img[src]")).to_have_count(2)
        page.reload()
        expect(page.locator(".file")).to_have_count(4)
        expect(page.locator(".file").first).to_contain_text("fox.png")
        for width in (1440, 768, 390, 320):
            page.set_viewport_size({"width": width, "height": 840})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert page.locator("#location").evaluate(
                "el => el.getBoundingClientRect().right <= document.querySelector('#theme').getBoundingClientRect().left"
            )
        page.locator("#theme").click()
        expect(page.locator("html")).to_have_attribute("data-theme", "dark")
        page.locator("#menu").click()
        page.locator("#nav-presets").click()
        expect(page.locator("#detail")).to_contain_text("Paper studio")
        assert not errors
        assert requests and all(
            method == "GET" and path in allowed for method, path in requests
        )
        browser.close()


def test_public_video_assets(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    watch = tmp_path / "dist/site/watch"
    assert {file.name for file in watch.iterdir()} == {
        "index.html",
        "watch.css",
        "captions.vtt",
        "app-weft.jpg",
        "app-weft-vertical.jpg",
        "app-weft.mp4",
        "app-weft-vertical.mp4",
    }
    html = (watch / "index.html").read_text(encoding="utf-8")
    metadata = json.loads(
        html.split('type="application/ld+json">')[1].split("</script>")[0]
    )
    assert metadata["@type"] == "VideoObject"
    assert metadata["contentUrl"] == metadata["url"] + "app-weft.mp4?v=2"
    assert 'src="captions.vtt"' in html
    assert "00:00:40.500" in (watch / "captions.vtt").read_text(encoding="utf-8")
    for stem in ("app-weft", "app-weft-vertical"):
        assert f'src="{stem}.mp4?v=2"' in html
        assert f'href="{stem}.mp4?v=2" download' in html
        data = (watch / f"{stem}.mp4").read_bytes()
        assert data[4:8] == b"ftyp"
        assert data.index(b"moov") < data.index(b"mdat")
        header = data[: data.index(b"mdat")]
        assert b"avc1" in header and b"mp4a" in header
