"""Try local image candidates without modifying the site's source files."""

import base64
import uuid
from pathlib import Path
from urllib.parse import urlsplit

from . import files


def local(url):
    parsed = urlsplit(url)
    return (
        parsed.scheme in {"http", "https"}
        and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
        and not parsed.username
    )


def review_page(root, url, selector, candidates, folder):
    from playwright.sync_api import sync_playwright

    if not local(url) or len(candidates) > 6:
        raise ValueError("Use a loopback HTTP(S) page and at most six candidates")
    run = uuid.uuid4().hex[:12]
    shots = []
    files.project_file(root, folder)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            **(
                {}
                if Path(p.chromium.executable_path).exists()
                else {"channel": "chrome"}
            )
        )
        try:
            page = browser.new_page(service_workers="block")
            page.set_default_timeout(10000)
            page.route(
                "**/*",
                lambda route: (
                    route.continue_() if local(route.request.url) else route.abort()
                ),
            )
            for width, height in [(1440, 900), (390, 844)]:
                page.set_viewport_size({"width": width, "height": height})
                page.goto(url, wait_until="load")
                if not local(page.url):
                    raise ValueError("Page left localhost")
                slots = page.locator("img").evaluate_all("""images => images.slice(0,80).map(img => ({
                    alt:img.alt, src:img.getAttribute('src'), width:img.clientWidth, height:img.clientHeight,
                    missing:!img.naturalWidth, fit:getComputedStyle(img).objectFit
                }))""")
                for number, name in enumerate([""] + candidates):
                    if name:
                        data = files.read(files.project_file(root, name))
                        png = files.encode(files.picture(data))
                        node = page.locator(selector).first
                        node.evaluate(
                            """async (img,src)=>{
                            if(img.tagName!=='IMG') throw Error('Select an img element')
                            img.closest('picture')?.querySelectorAll('source').forEach(s=>s.remove())
                            img.removeAttribute('srcset')
                            img.src=src
                            await img.decode()
                        }""",
                            "data:image/png;base64," + base64.b64encode(png).decode(),
                        )
                        node.scroll_into_view_if_needed()
                    output = f"{folder}/{run}/{width}-{number}.png"
                    shot = page.screenshot(animations="disabled")
                    files.write_atomic(files.project_file(root, output), shot)
                    shots.append(
                        {
                            "candidate": name,
                            "width": width,
                            "output": output,
                            "slots": slots if not name else [],
                        }
                    )
        finally:
            browser.close()
    return {"previews": shots}
