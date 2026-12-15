import threading
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

import pytest
from PIL import Image
from playwright.sync_api import sync_playwright

from appweft.bridge import Bridge
from appweft.dashboard import dashboard
from appweft.files import encode, picture
from appweft.review import review_page


@contextmanager
def running(http):
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        yield
    finally:
        http.shutdown()
        thread.join()
        http.server_close()


def test_ui(tmp_path, monkeypatch):
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "store"))
    bridge = Bridge(tmp_path)
    http, url = dashboard(bridge, 0)
    with running(http), sync_playwright() as playwright:
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(url.split("#")[0] + "api", data=b"{}")
        assert error.value.code == 403
        browser = playwright.chromium.launch(
            **(
                {}
                if Path(playwright.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page()
        page.set_default_timeout(12000)
        page.goto(url)
        page.get_by_text("Start a handoff").wait_for()
        page.locator("#compose").click()
        page.locator('[name="kind"]').select_option("inbox")
        page.locator('[name="target"]').select_option("chatgpt")
        page.locator('[name="prompt"]').fill("Is this working?")
        page.locator("#send").click()
        page.get_by_role("button", name="Reply", exact=True).click()
        page.locator("[name=answer]").fill("Confirmed in browser")
        page.locator("#send").click()
        page.get_by_text("Confirmed in browser", exact=True).wait_for()
        for width in [1440, 390]:
            page.set_viewport_size({"width": width, "height": 880})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()


def test_compare(tmp_path):
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    (tmp_path / "index.html").write_text(
        '<img width="120" height="120" src="original.png">'
    )
    for name, color in [("original", "red"), ("variant", "blue")]:
        (tmp_path / (name + ".png")).write_bytes(
            encode(Image.new("RGB", (30, 30), color))
        )
    http = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=tmp_path)
    )
    with running(http):
        shots = review_page(
            tmp_path,
            f"http://127.0.0.1:{http.server_port}/",
            "img",
            ["variant.png"],
            "reviews",
        )["previews"]
    assert [s["width"] for s in shots] == [1440, 1440, 390, 390]
    assert [
        picture((tmp_path / s["output"]).read_bytes()).getpixel((20, 20)) for s in shots
    ] == [(255, 0, 0), (0, 0, 255)] * 2
