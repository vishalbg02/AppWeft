import json
from pathlib import Path

import pytest
from PIL import Image
from playwright.sync_api import sync_playwright
from test_ui import running

from appweft import bridge, files, providers
from appweft.api import invoke
from appweft.bridge import Bridge, Task
from appweft.dashboard import dashboard


def test_visual_actions(tmp_path, monkeypatch):
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    monkeypatch.setattr(
        "appweft.clients.availability",
        lambda: {
            name: {"available": True, "source": "desktop"}
            for name in ["codex", "claude"]
        },
    )
    original = files.encode(Image.new("RGB", (200, 130), "blue"))
    monkeypatch.setattr(providers, "request", lambda *_: ("First", original))
    project = Bridge(tmp_path)
    project.submit([Task(kind="image", output="icon.png", prompt="Create an icon")])
    project.worker()
    http, url = dashboard(project, 0)
    with running(http), sync_playwright() as driver:
        browser = driver.chromium.launch(
            **(
                {}
                if Path(driver.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.set_default_timeout(7000)
        page.goto(url)
        page.locator(".job").first.click()
        page.wait_for_selector("article img[src]")
        page.locator("#theme").click()
        assert page.locator("html").get_attribute("data-theme") == "dark"
        assert page.locator("header button").first.bounding_box()["y"] == pytest.approx(
            page.locator("#compose").bounding_box()["y"], abs=3
        )
        with page.expect_download() as download:
            page.get_by_role("button", name="Download").click()
        assert download.value.path().read_bytes() == original
        page.get_by_role("button", name="Edit with reference").click()
        page.locator('[name="prompt"]').fill("variant.png | change the top left")
        area = page.locator("canvas")
        area.scroll_into_view_if_needed()
        rect = area.bounding_box()
        page.mouse.move(rect["x"] + 5, rect["y"] + 5)
        page.mouse.down()
        page.mouse.move(rect["x"] + 70, rect["y"] + 55)
        page.mouse.up()
        page.locator("#send").click()
        page.locator("#dialog").wait_for(state="hidden")
        job = project.inspect()[0]
        assert job["items"][0]["region"] is not None
        assert "Edit only the area" in project.prepare(job, job["items"][0])[0]
        page.locator("#search").fill("nonexistent")
        page.get_by_text("No matching jobs").wait_for()
        browser.close()


def test_screenshot_plan(tmp_path, monkeypatch):
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    project = Bridge(tmp_path)
    (tmp_path / "home.png").write_bytes(
        files.encode(Image.new("RGB", (60, 40), "white"))
    )
    job = invoke(project, "asset_plan", {"screenshot": "home.png"})
    item = project.inspect(job["id"])["items"][0]
    assert item["kind"] == "text" and item["attachments"] == ["home.png"]
    with pytest.raises(ValueError):
        project.submit(
            [
                Task(
                    kind="image",
                    output="a.png",
                    prompt="no input",
                    region=(10, 10, 70, 80),
                )
            ]
        )


@pytest.mark.parametrize("source", ["é", "one two"])
def test_report_delivery(tmp_path, monkeypatch, source):
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    project = Bridge(tmp_path)
    monkeypatch.setattr(
        providers, "request", lambda *_: (json.dumps({"result": source}), None)
    )
    job = project.submit([Task(prompt="Extract", output="report.json")])
    project.worker()
    assert project.inspect(job["id"])["state"] == "done"
    assert json.loads((tmp_path / "report.json").read_text()) == {"result": source}


def test_document_handoff(tmp_path, monkeypatch):
    from openpyxl import Workbook
    from reportlab.pdfgen.canvas import Canvas

    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    pdf = Canvas(str(tmp_path / "summary.pdf"))
    pdf.drawString(72, 720, "JUNIPER sample size 13")
    pdf.save()
    book = Workbook()
    book.active.title = "Second sample"
    book.active.append([7])
    book.save(tmp_path / "data.xlsx")
    book.close()
    project = Bridge(tmp_path)
    job = project.submit(
        [Task(prompt="Combine samples", attachments=["summary.pdf", "data.xlsx"])]
    )
    prompt, images = project.prepare(job, job["items"][0])
    assert not images
    assert "JUNIPER sample size 13" in prompt
    assert "Second sample" in prompt and "[7]" in prompt


def test_generated_plugin(tmp_path, monkeypatch):
    from appweft.setup import setup

    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    project = Bridge(tmp_path)
    name = next(iter(setup(project, "config", None)["mcpServers"]))
    legacy = project.state / "marketplace" / "plugins" / name / "plugin.json"
    legacy.parent.mkdir(parents=True)
    legacy.write_text("{}")
    result = setup(project, "plugin", None)
    name = result["name"]
    root = Path(result["marketplace"]) / "plugins" / name
    entry = setup(project, "config", None)["mcpServers"][name]
    assert legacy.read_text() == "{}"
    assert not (root / "plugin.json").exists()
    assert not (root / "mcp.json").exists()
    manifest = json.loads((root / ".codex-plugin/plugin.json").read_bytes())
    assert manifest["mcpServers"] == "./.mcp.json"
    config = json.loads((root / ".mcp.json").read_bytes())["mcpServers"][name]
    assert config == entry
    assert (root / "assets/logo.png").stat().st_size > 100
    assert (root / "skills/appweft/SKILL.md").is_file()
