"""Exercise the static site from a subdirectory, as deployed on Pages."""

import json
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright
from test_ui import running


def test_sample_is_static_and_resettable(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    site = tmp_path / "dist/site"
    root = build.parents[1]
    with ZipFile(site / "cover.zip") as covers:
        assert covers.testzip() is None
        config = json.loads(covers.read("cover/review.json"))
        assert config["url"] == "http://127.0.0.1:8765/"
        assert config["selector"] == "#cover"
        assert b'id="cover"' in covers.read("cover/site/index.html")
        assert covers.read("cover/site/fox.png") == (root / "docs/fox.png").read_bytes()
        assert (
            covers.read("cover/" + config["candidates"][0])
            == (root / "docs/crab.png").read_bytes()
        )
    for width in (390, 1440):
        assert (site / f"cover/{width}-0.png").read_bytes() != (
            site / f"cover/{width}-1.png"
        ).read_bytes()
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
        page.goto(url + "sample.html")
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
        page = browser.new_page()
        page.goto(url + "watch/#try", wait_until="domcontentloaded")
        expect(page.locator(".boundary")).to_contain_text("Fail", use_inner_text=True)
        expect(page.locator(".results code")).to_have_text(
            "return 0 if cart > 50 else 5", use_inner_text=True
        )
        page.get_by_text("After the fix", exact=True).click()
        expect(page.locator(".boundary td").first).to_have_text(
            "$0", use_inner_text=True
        )
        expect(page.locator(".boundary td").last).to_have_text(
            "Pass", use_inner_text=True
        )
        expect(page.locator(".results code")).to_have_text(
            "return 0 if cart >= 50 else 5", use_inner_text=True
        )
        for width in (1440, 390, 320):
            page.set_viewport_size({"width": width, "height": 840})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        with page.expect_download() as downloaded:
            page.get_by_role("link", name="Download example ZIP").click()
        assert (
            downloaded.value.path().read_bytes()
            == (site / "watch/checkout.zip").read_bytes()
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
        "checkout.zip",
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
    assert metadata["contentUrl"] == metadata["url"] + "app-weft.mp4?v=041"
    assert 'src="captions.vtt"' in html
    assert "00:00:40.500" in (watch / "captions.vtt").read_text(encoding="utf-8")
    for stem in ("app-weft", "app-weft-vertical"):
        assert f'src="{stem}.mp4?v=041"' in html
        assert f'href="{stem}.mp4?v=041" download' in html
        data = (watch / f"{stem}.mp4").read_bytes()
        assert data[4:8] == b"ftyp"
        assert data.index(b"moov") < data.index(b"mdat")
        header = data[: data.index(b"mdat")]
        assert b"avc1" in header and b"mp4a" in header


def test_checkout_exercise(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    with ZipFile(tmp_path / "dist/site/watch/checkout.zip") as bundle:
        assert sorted(bundle.namelist()) == [
            "checkout/README.md",
            "checkout/check.py",
            "checkout/handoff.json",
            "checkout/shipping.py",
        ]
        bundle.extractall(tmp_path)
    project = tmp_path / "checkout"
    handoff = json.loads((project / "handoff.json").read_text(encoding="utf-8"))
    assert handoff["key"]
    assert [
        (task["target"], task["attachments"], task["output"])
        for task in handoff["tasks"]
    ] == [
        ("chatgpt", ["shipping.py"], "review.md"),
        ("claude", ["shipping.py"], "cases.md"),
    ]
    page = (tmp_path / "dist/site/watch/index.html").read_text(encoding="utf-8")
    assert 'appweft call submit "@handoff.json"' in page and 'id="terminal"' in page

    def check():
        return subprocess.run(
            [sys.executable, "-B", "check.py"],
            cwd=project,
            check=False,
            text=True,
            capture_output=True,
        )

    before = check()
    assert before.returncode == 1
    assert before.stdout.splitlines() == [
        "$49 cart   $5 shipping   PASS",
        "$50 cart   $5 shipping   FAIL",
        "$51 cart   $0 shipping   PASS",
    ]
    shipping = project / "shipping.py"
    shipping.write_text(shipping.read_text().replace("cart > 50", "cart >= 50"))
    after = check()
    assert after.returncode == 0
    assert after.stdout == before.stdout.replace(
        "$5 shipping   FAIL", "$0 shipping   PASS"
    )


def test_checkout_terminal_handoff(tmp_path, monkeypatch):
    from appweft import bridge, desktop, providers
    from appweft.api import invoke

    source = Path(__file__).resolve().parents[1] / "demo/checkout"
    original = (source / "shipping.py").read_bytes()
    (tmp_path / "shipping.py").write_bytes(original)
    request = json.loads((source / "handoff.json").read_text(encoding="utf-8"))
    monkeypatch.setenv("APPWEFT_DATA", str(tmp_path / "state"))
    monkeypatch.setattr(bridge, "launch", lambda root: None)
    project = bridge.Bridge(tmp_path)

    def review(folder, previous, kind, prompt, images, cancelled):
        assert "cart > 50" in prompt
        return "Change the condition to cart >= 50", None, "checkout"

    def cases(target, kind, prompt, images, cancelled):
        assert target == "claude" and "cart > 50" in prompt
        assert "Change the condition to cart >= 50" in prompt
        return "$50 shipping should cost $0", None

    monkeypatch.setattr(desktop, "request", review)
    monkeypatch.setattr(providers, "request", cases)
    job = invoke(project, "submit", request)
    project.worker()
    assert project.inspect(job["id"])["state"] == "done"
    assert (tmp_path / "review.md").read_text() == "Change the condition to cart >= 50"
    assert (tmp_path / "cases.md").read_text() == "$50 shipping should cost $0"
    assert (tmp_path / "shipping.py").read_bytes() == original
    assert invoke(project, "submit", request)["id"] == job["id"]
    assert len(project.inspect()) == 1


def test_model_walkthrough(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    site = tmp_path / "dist/site"
    models = site / "models"
    html = (models / "index.html").read_text(encoding="utf-8")
    assert 'href="../models/"' in (site / "watch/index.html").read_text(
        encoding="utf-8"
    )
    metadata = json.loads(
        html.split('type="application/ld+json">')[1].split("</script>")[0]
    )
    assert metadata["duration"] == "PT21S"
    assert metadata["contentUrl"] == metadata["url"] + "model-effort.mp4"
    captions = (models / "captions.vtt").read_text(encoding="utf-8")
    assert "00:00:21.000" in captions and 'src="captions.vtt"' in html
    for marker in ("MAPLE 104", "MAPLE 111", "MAPLE 105"):
        assert marker in captions and marker in html
    for name in ("model-effort", "model-effort-vertical"):
        assert f'src="{name}.mp4"' in html
        assert (models / f"{name}.jpg").read_bytes().startswith(b"\xff\xd8")
        video = (models / f"{name}.mp4").read_bytes()
        assert video[4:8] == b"ftyp"
        header = video[: video.index(b"mdat")]
        assert all(tag in header for tag in (b"moov", b"avc1", b"mp4a"))


def test_shop_launch(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    site = tmp_path / "dist/site"
    html = (site / "index.html").read_text(encoding="utf-8")
    assert "sample.html" in html and "paper-club.zip" in html
    for name in ("film", "portrait"):
        video = (site / f"launch/{name}.mp4").read_bytes()
        # Larger videos stop the marketplace scanner before it can finish.
        assert len(video) <= 16 * 1024 * 1024
        assert video[4:8] == b"ftyp" and video.index(b"moov") < video.index(b"mdat")
    captions = (site / "launch/captions.vtt").read_text(encoding="utf-8")
    assert captions.count("-->") == 20 and "00:01:36.000" in captions
    with ZipFile(site / "paper-club.zip") as archive:
        assert not archive.testzip()
        assert all(
            name.startswith("paper-club/") and ".." not in name
            for name in archive.namelist()
        )
        archive.extractall(tmp_path)
    folder = tmp_path / "paper-club"
    for spec, targets in [
        ("launch", ["claude", "chatgpt", "claude"]),
        ("copy", ["chatgpt", "claude"]),
    ]:
        tasks = json.loads((folder / f"{spec}.json").read_text())["tasks"]
        assert [t["target"] for t in tasks] == targets
        for task in tasks:
            assert not (folder / task["output"]).exists()
            assert all((folder / n).exists() for n in task["attachments"])
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=site.parent)
    )
    with running(server), sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page(reduced_motion="reduce")
        page.goto(f"http://127.0.0.1:{server.server_port}/site/")
        directories = page.get_by_role("group", name="MCP directories")
        expect(
            directories.get_by_role("link", name="MCP Explorer Submitted")
        ).to_have_attribute(
            "href",
            "https://mcpexplorer.com/listings/8cca3af1-87df-4206-b521-77c85350ad51",
        )
        expect(directories.locator("img, script, iframe")).to_have_count(0)
        for width in [1440, 840, 768, 390, 320]:
            page.set_viewport_size({"width": width, "height": 840})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        pkg = json.loads((build.parents[1] / "npm/package.json").read_text())
        spec = f"{pkg['name']}@{pkg['version']}"
        launch = f"npx --yes {spec}"
        setup = page.locator("#setup-code")
        expect(setup).to_have_text(f"{launch} dashboard")
        page.locator("[data-package=pip]").click()
        expect(setup).to_have_text("python -m pip install --upgrade appweft")
        page.locator("[data-setup=tools]").click()
        expect(setup).to_have_text("appweft tools")
        page.locator("[data-package=npm]").click()
        expect(setup).to_have_text(f"{launch} tools")
        page.locator("[data-package=pip]").click()
        page.locator("[data-setup=config]").click()
        expect(setup).to_have_text("appweft config")
        expect(page.locator("#setup-hint")).to_contain_text("absolute paths")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.locator("[data-package=npm]").click()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        config = json.loads(setup.text_content())
        assert config["mcpServers"]["appweft"] == {
            "command": "npx",
            "args": ["--yes", spec, "--project", "/absolute/path/to/project", "mcp"],
        }
        page.locator("[data-setup=start]").click()
        expect(setup).to_have_text(f"{launch} dashboard")
        expect(page.locator("#launch-command")).to_have_text(
            f'{launch} call submit "@launch.json"'
        )
        page.locator("#restore summary").click()
        recovery = page.locator("#restore .command code")
        expect(recovery).to_be_visible()
        expect(recovery).to_have_text(f"{launch} export JOB_ID recovered.md --index 1")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        expect(page.locator("#ask")).to_contain_text(f"{launch} ask codex")
        for before, after, price in [(54, 54, 49), (55, 50, 50), (51, 51, 51)]:
            page.locator(f'[data-price="{price}"]').click()
            expect(page.locator("#total")).to_have_text(f"${before}")
            page.locator("#fix").click()
            expect(page.locator("#total")).to_have_text(f"${after}")
            expect(page.locator("#verdict")).to_contain_text("3/3 pass")
            page.locator("#fix").click()
        page.locator("[data-agent=claude]").click()
        expect(page.locator("#ask")).to_contain_text("--model sonnet --effort medium")
        page.locator("#model").select_option("haiku")
        expect(page.locator("#effort")).to_be_disabled()
        expect(page.locator("#ask")).not_to_contain_text("--effort")
        page.locator("[data-agent=codex]").click()
        expect(page.locator("#ask")).to_contain_text("--model gpt-6.2-sol --effort low")
        page.goto(f"http://127.0.0.1:{server.server_port}/site/tools/#asset_plan")
        expect(page.locator("#asset_plan")).to_be_visible()
        expect(page.locator("#try a").first).to_have_attribute(
            "href", "https://glama.ai/mcp/servers/vishalbg02/AppWeft/schema"
        )
        expect(page.locator("#try")).to_contain_text('{"result":[]}')
        expect(page.locator("section")).to_have_count(13)
        page.locator("#filter").fill("ask_claude")
        expect(page.locator("#matches")).to_have_text("1 tool")
        page.locator("#filter").fill("zz-missing")
        expect(page.locator("#empty")).to_be_visible()
        page.locator(".paths a[href='#submit']").click()
        expect(page.locator("#submit")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        example = json.loads(page.locator("#submit pre").inner_text())
        assert example["sample"] and len(example["tasks"]) == 2
        browser.close()


def test_one_order_example(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    site = tmp_path / "dist/site"
    assert 'href="one-order.zip"' in (site / "index.html").read_text(encoding="utf-8")
    assert 'href="one-order/"' in (site / "index.html").read_text(encoding="utf-8")
    assert "/AppWeft/one-order/" in (site / "sitemap.xml").read_text()
    film = site / "one-order"
    video = (film / "film.mp4").read_bytes()
    assert video[4:8] == b"ftyp" and video.index(b"moov") < video.index(b"mdat")
    assert len(video) <= 16 * 1024 * 1024
    captions = (film / "captions.vtt").read_text(encoding="utf-8")
    assert captions.startswith("WEBVTT") and captions.count("-->") == 9
    assert "00:00:43.200" in captions
    assert (film / "poster.jpg").read_bytes().startswith(b"\xff\xd8")
    assert (site / "one-order.zip").stat().st_size < 100_000
    with ZipFile(site / "one-order.zip") as archive:
        assert archive.testzip() is None
        assert all(
            name.startswith("one-order/") and ".." not in name
            for name in archive.namelist()
        )
        archive.extractall(tmp_path)
    folder = tmp_path / "one-order"
    tasks = json.loads((folder / "review.json").read_text(encoding="utf-8"))["tasks"]
    assert [task["target"] for task in tasks] == ["claude", "chatgpt", "claude"]
    for task in tasks:
        assert all((folder / name).is_file() for name in task["attachments"])
        assert not (folder / task["output"]).exists()
        assert (folder / "evidence" / task["output"]).is_file()
    output = subprocess.check_output(
        [sys.executable, "verify.py"], cwd=folder, text=True, timeout=60
    )
    assert output == (folder / "evidence/results.txt").read_text(encoding="utf-8")

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=site.parent)
    )
    with running(server), sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page(java_script_enabled=False)
        page.goto(f"http://127.0.0.1:{server.server_port}/site/one-order/")
        expect(page.locator("video source")).to_have_attribute("src", "film.mp4")
        expect(page.locator("video track")).to_have_attribute("src", "captions.vtt")
        for key, answer in [
            ("buyer", "One parcel"),
            ("delivery", "Eleven parcels"),
            ("order_id", "Two parcels"),
        ]:
            page.locator("summary").filter(has_text=key).click()
            expect(page.locator("details[open] p")).to_contain_text(answer)
        for width in (1440, 820, 768, 390, 320):
            page.set_viewport_size({"width": width, "height": 880})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        with page.expect_download() as download:
            page.get_by_role("link", name="Download the test").click()
        assert (
            download.value.path().read_bytes() == (site / "one-order.zip").read_bytes()
        )
        browser.close()


def test_first_run_paths(tmp_path):
    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    site = tmp_path / "dist/site"
    version = json.loads((site / "server.json").read_text())["version"]
    assert "/AppWeft/start/" in (site / "sitemap.xml").read_text()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=site.parent)
    )
    with running(server), sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page(permissions=["clipboard-read", "clipboard-write"])
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{server.server_port}/site/start/")
        for platform, suffix in [("mac", "macOS-arm64"), ("win", "Windows-amd64")]:
            page.select_option("#platform", platform)
            for method in ("node", "desktop", "python", "installed"):
                page.select_option("#method", method)
                for route, targets in [
                    ("both", ["claude", "codex"]),
                    ("reverse", ["codex", "claude"]),
                    ("claude", ["claude"]),
                    ("codex", ["codex"]),
                ]:
                    page.select_option("#route", route)
                    commands = page.locator(".command code").all_text_contents()
                    if method == "desktop":
                        assert (
                            page.locator("#steps a")
                            .first.get_attribute("href")
                            .endswith(f"/v{version}/App-Weft-{version}-{suffix}.zip")
                        )
                        assert len(commands) == len(targets) + (platform == "mac")
                    else:
                        if method == "node":
                            assert commands[0] == f"npx --yes appweft@{version} tools"
                        elif method == "installed":
                            assert commands[:2] == ["appweft tools", "appweft doctor"]
                            assert all(cmd.startswith("appweft ") for cmd in commands)
                            assert commands[-1] == "appweft overview"
                        else:
                            assert commands[1].endswith(
                                " -m pip install appweft==" + version
                            )
                            assert commands[2] == (
                                r".\.venv\Scripts\appweft.exe tools"
                                if platform == "win"
                                else "./.venv/bin/appweft tools"
                            )
                        asks = [
                            command.split(" ask ")[1]
                            for command in commands
                            if " ask " in command
                        ]
                        assert [ask.split()[0] for ask in asks] == targets
                        assert "--output tests.md" in asks[-1]
                        assert ("--attach policy.md" in asks[-1]) == (len(targets) == 2)
                    page.set_viewport_size({"width": 320, "height": 840})
                    assert page.evaluate(
                        "document.documentElement.scrollWidth<=innerWidth"
                    )
        page.select_option("#method", "node")
        page.select_option("#platform", "intel")
        for option in ("node", "desktop"):
            expect(page.locator(f"#method option[value={option}]")).to_be_disabled()
        expect(page.locator("#method")).to_have_value("python")
        page.locator(".command button").first.click()
        assert (
            page.evaluate("navigator.clipboard.readText()") == "python3 -m venv .venv"
        )
        page.select_option("#route", "reverse")
        skip = page.get_by_role("button", name="Already installed? Skip setup")
        assert skip.get_attribute("href") is None
        before = page.url
        skip.press("Enter")
        assert page.url == before
        expect(page.locator("#method")).to_be_focused()
        expect(page.locator("#platform")).to_have_value("intel")
        expect(page.locator("#method")).to_have_value("installed")
        expect(page.locator("#heading")).to_have_text("Codex → Claude Code")
        expect(page.locator("#skip")).to_be_hidden()
        base = f"http://127.0.0.1:{server.server_port}/site/start/"
        for query, method, route in [
            ("?method=python", "python", "both"),
            ("?method=invalid&route=__proto__", "node", "both"),
            ("?method=installed&route=codex", "installed", "codex"),
        ]:
            page.goto(base + query)
            expect(page.locator("#method")).to_have_value(method)
            expect(page.locator("#route")).to_have_value(route)
        commands = page.locator(".command code").all_text_contents()
        assert len(commands) == 4 and commands[2].startswith("appweft ask codex ")
        assert page.locator(".expected dd").all_text_contents() == [
            "Charge delivery",
            "Free delivery",
            "Free delivery",
        ]
        expect(
            page.locator(
                '.finish a[href="https://github.com/vishalbg02/AppWeft/discussions/9"]'
            )
        ).to_be_visible()
        for width in (390, 768, 1440):
            page.set_viewport_size({"width": width, "height": 880})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert not errors
        browser.close()


def test_invoice_example_matches_download_and_draft_totals(tmp_path):
    import csv

    build = Path(__file__).resolve().parents[1] / "demo/build.py"
    subprocess.run([sys.executable, str(build)], cwd=tmp_path, check=True)
    site = tmp_path / "dist/site"
    assert 'href="invoice/"' in (site / "index.html").read_text(encoding="utf-8")
    assert "/AppWeft/invoice/" in (site / "sitemap.xml").read_text()
    version = json.loads((site / "server.json").read_bytes())["version"]
    with ZipFile(site / "invoice.zip") as bundle:
        assert sorted(bundle.namelist()) == [
            "invoice/README.md",
            "invoice/contract.md",
            "invoice/events.csv",
            "invoice/review.json",
        ]
        for name in bundle.namelist():
            assert bundle.read(name) == (build.parent / name).read_bytes()
        tasks = json.loads(bundle.read("invoice/review.json"))["tasks"]
        assert [(t["target"], t["output"]) for t in tasks] == [
            ("chatgpt", "audit.md"),
            ("claude", "tests.md"),
        ]
        assert all(t["attachments"] == ["contract.md", "events.csv"] for t in tasks)
        events = list(
            csv.DictReader(bundle.read("invoice/events.csv").decode().splitlines())
        )
    approved = {}
    expected = []
    errors = []
    for row in events:
        if row["status"] == "approved":
            approved[row["change_id"]] = int(row["value_inr"])
        expected.append((100000 + sum(approved.values())) * 30 // 100)
        errors.append(int(row["draft_invoice_inr"]) - expected[-1])
    assert expected == [30000, 36000, 36000, 42000]
    assert errors == [6000, 0, 6000, 0]

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=site.parent)
    )
    with running(server), sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        page = browser.new_page(java_script_enabled=False)
        page.goto(f"http://127.0.0.1:{server.server_port}/site/invoice/")
        expect(page.locator(".command code")).to_have_text(
            [
                f'npx --yes appweft@{version} call submit "@review.json"',
                f"npx --yes appweft@{version} wait JOB_ID",
            ]
        )
        for i, row in enumerate(events):
            detail = page.locator("details").nth(i)
            expect(detail.locator("summary strong")).to_have_text(
                f"₹{int(row['draft_invoice_inr']):,}"
            )
            detail.locator("summary").click()
            expect(detail.locator("p")).to_be_visible()
            expect(detail.locator("b")).to_contain_text(
                f"₹{expected[i]:,}" if errors[i] else "Correct"
            )
        for width in (320, 390, 768, 960, 1440):
            page.set_viewport_size({"width": width, "height": 860})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        with page.expect_download() as download:
            page.locator("a[download]").click()
        assert download.value.path().read_bytes() == (site / "invoice.zip").read_bytes()
        browser.close()
