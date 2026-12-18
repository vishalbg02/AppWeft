import asyncio
import threading
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image
from playwright.sync_api import sync_playwright

from appweft.bridge import Bridge
from appweft.dashboard import dashboard
from appweft.files import encode, picture
from appweft.results import PageReview
from appweft.review import review_page
from appweft.setup import setup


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


@pytest.mark.parametrize("transport", ["direct", "stdio"])
def test_compare(tmp_path, monkeypatch, transport):
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    (tmp_path / "index.html").write_text(
        '<img width="120" height="120" src="original.png"><img alt="Missing">'
    )
    for name, color in [("original", "red"), ("variant", "blue")]:
        (tmp_path / (name + ".png")).write_bytes(
            encode(Image.new("RGB", (30, 30), color))
        )
    http = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=tmp_path)
    )

    async def through_mcp(arguments):
        monkeypatch.setenv("APPWEFT_DATA", str(tmp_path.parent / "compare-state"))
        config = setup(Bridge(tmp_path), "config", None)
        (entry,) = config["mcpServers"].values()
        async with (
            stdio_client(StdioServerParameters(**entry)) as streams,
            ClientSession(*streams) as session,
        ):
            await session.initialize()
            reply = await session.call_tool("review", arguments)
            assert not reply.isError, reply.content
            return reply.structuredContent

    args = {
        "url": f"http://127.0.0.1:{http.server_port}/",
        "selector": "img",
        "candidates": ["variant.png"],
        "folder": "reviews",
    }
    with running(http):
        if transport == "stdio":
            result = asyncio.run(through_mcp(args))
        else:
            result = review_page(tmp_path, **args)
    assert PageReview.model_validate(result).model_dump() == result
    shots = result["previews"]
    for baseline, variant in zip(shots[::2], shots[1::2]):
        assert baseline["candidate"] == ""
        original, missing = baseline["slots"]
        assert original["src"] == "original.png" and not original["missing"]
        assert missing["src"] is None and missing["missing"]
        assert variant["candidate"] == "variant.png" and not variant["slots"]
    assert [s["width"] for s in shots] == [1440, 1440, 390, 390]
    assert [
        picture((tmp_path / s["output"]).read_bytes()).getpixel((20, 20)) for s in shots
    ] == [(255, 0, 0), (0, 0, 255)] * 2


def test_only_installed_clients_are_suggested(tmp_path, monkeypatch):
    from playwright.sync_api import expect

    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    available = {"available": True, "source": "desktop"}
    missing = {"available": False, "error": "No local client installed"}
    clients = {"claude": available, "codex": missing}
    monkeypatch.setattr("appweft.clients.availability", lambda: clients)
    project = Bridge(tmp_path)
    http, url = dashboard(project, 0)
    with running(http), sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.set_default_timeout(6000)
        page.goto(url)
        page.get_by_text("Start a handoff").wait_for()
        page.locator("#compose").click()
        target = page.locator("[name=target]")
        expect(target).to_have_value("claude")
        expect(page.locator("#send")).to_be_enabled()
        page.locator("[name=kind]").select_option("image")
        expect(page.locator("#send")).to_be_disabled()
        expect(page.locator("#fields small")).to_have_text(missing["error"])
        page.locator("#close").click()
        clients.update(claude=missing, codex=available)
        page.locator("#compose").click()
        expect(target).to_have_value("chatgpt")
        expect(page.locator("#send")).to_be_enabled()
        target.select_option("claude")
        expect(page.locator("#send")).to_be_disabled()
        page.locator("#close").click()
        clients["codex"] = missing
        page.locator("#compose").click()
        expect(page.locator("#send")).to_be_disabled()
        page.locator("[name=kind]").select_option("inbox")
        expect(page.locator("#send")).to_be_enabled()
        assert not project.inspect()
        browser.close()
