"""Browser regression: python3 test_portfolio.py (Playwright and Chromium required)."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
preview = Path(os.environ.get("PREVIEW_DIR", str(root / "previews")))
preview.mkdir(exist_ok=True)
url = (root / "public" / "index.html").as_uri()
with sync_playwright() as p:
    chromium = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"), args=["--no-sandbox"])
    for width, height in [(320,740),(390,844),(768,1024),(1440,900)]:
        page = chromium.new_page(viewport={"width":width,"height":height}, reduced_motion="reduce", device_scale_factor=1)
        errors = []
        requests = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        page.on("request", lambda request: requests.append(request.url))
        page.goto(url)
        assert page.get_by_role("heading",level=1).count() == 1
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), width
        assert page.locator("#naive").inner_text() == "0"
        page.get_by_role("button",name="04 Replay").click()
        assert page.locator("#naive").inner_text() == "2" and page.locator("#safe").inner_text() == "1"
        assert page.get_by_role("status").inner_text().endswith("With guard: 1.")
        page.get_by_role("button",name="Reset").click()
        assert page.locator("#naive").inner_text() == "0"
        page.get_by_role("button",name="Play sequence").click()
        assert page.locator("#safe").inner_text() == "1"
        page.get_by_text("Read the design decision",exact=True).first.click()
        assert page.locator("details").first.get_attribute("open") is not None
        page.locator("details summary").first.click()
        assert not errors, errors
        assert not [u for u in requests if u.startswith(("https:", "http:"))], requests
        if width in (390,1440):
            page.evaluate("window.scrollTo(0, 0)")
            page.screenshot(path=str(preview / f"portfolio-{width}.png"))
        page.close()
    page=chromium.new_page(reduced_motion="no-preference")
    page.goto(url)
    page.get_by_role("button",name="Play sequence").click()
    page.wait_for_function("document.querySelector('#naive').textContent === '2' && document.querySelector('#safe').textContent === '1'")
    page.get_by_role("button",name="Play sequence").wait_for()
    page.close()
    chromium.close()
print("PASS: Chromium 320/390/768/1440 px; controls, reduced motion, animated replay, case studies, no external requests or console errors.")
