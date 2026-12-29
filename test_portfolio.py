"""Browser regression: python3 test_portfolio.py (Playwright and Chromium required)."""
from pathlib import Path
import os
from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parent
preview = Path(os.environ.get("PREVIEW_DIR", str(root / "previews")))
preview.mkdir(exist_ok=True)
url = (root / "public" / "index.html").as_uri()
with sync_playwright() as p:
    chromium = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"), args=["--no-sandbox"])
    for width, height in [(320,740),(390,844),(768,1024),(1440,900),(2048,936)]:
        page = chromium.new_page(viewport={"width":width,"height":height}, reduced_motion="reduce", device_scale_factor=1, has_touch=width <= 390, is_mobile=width <= 390)
        errors = []
        requests = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        page.on("request", lambda request: requests.append(request.url))
        page.goto(url)
        assert page.get_by_role("heading",level=1).count() == 1
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), width
        assert page.locator("#naive").inner_text() == "0"
        assert page.locator("#garage").get_attribute("data-world") == "tokyo"
        assert page.get_by_role("button", name="Tokyo", exact=True).get_attribute("aria-pressed") == "true"
        assert page.evaluate("""async () => {
            await document.fonts.ready;
            const hero = document.querySelector('.hero');
            const stage = document.querySelector('#bay-view');
            const h = hero.getBoundingClientRect();
            const bg = hero.querySelector('.scene-backdrop').getBoundingClientRect();
            const font = [...document.fonts].find(f => f.family.includes('Nightshift Display'));
            return font?.status === 'loaded'
                && getComputedStyle(stage).backgroundColor === 'rgba(0, 0, 0, 0)'
                && Math.abs(bg.width - h.width) < 2
                && Math.abs(bg.height - h.height) < 2
                && getComputedStyle(document.querySelector('#race-car')).animationName === 'none';
        }"""), width
        assert page.get_by_role("button", name="Spin", exact=True).get_attribute("aria-pressed") == "false"
        canvas = page.locator("#race-car")
        canvas.scroll_into_view_if_needed()
        get_render = lambda: canvas.evaluate("""el => {
            const c = el.getContext('2d');
            const pixels = c.getImageData(0,0,el.width,el.height).data;
            let reds = 0;
            for(let i=0;i<pixels.length;i+=4)
                if(pixels[i] > 110 && pixels[i] > pixels[i+1] * 1.8 && pixels[i+3] > 230) reds++;
            return { reds, frame: el.toDataURL() };
        }""")
        start = get_render()
        assert start["reds"] > 100, (width, start["reds"])
        right = page.get_by_role("button", name="Rotate car right")
        right.focus()
        right.press("Enter")
        assert get_render()["frame"] != start["frame"], width
        for button, world, term in [
            ("Fullmetal", "fma", "Edward"),
            ("Tokyo", "tokyo", "Takemichi"),
            ("Pit wall", "pit", "Formula 1"),
        ]:
            mode = page.get_by_role("button",name=button,exact=True)
            mode.tap() if width <= 390 else mode.click()
            assert page.locator("#garage").get_attribute("data-world") == world
            assert mode.get_attribute("aria-pressed") == "true"
            assert term in page.locator("#garage-readout").inner_text()
            if width == 390 and world != "pit":
                page.locator("#garage").screenshot(path=str(preview / f"garage-{world}-390.png"))
        page.get_by_role("button",name="Tokyo",exact=True).click()
        assert page.evaluate("""() => {
            const title = document.querySelector('#hero-title');
            const range = document.createRange();
            range.selectNodeContents(title);
            const bounds = title.getBoundingClientRect();
            return Array.from(range.getClientRects()).every(r => r.left >= bounds.left - 2 && r.right <= bounds.right + 2);
        }"""), width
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
    expect(page.locator("#naive")).to_have_text("2")
    expect(page.locator("#safe")).to_have_text("1")
    car = page.locator("#race-car")
    car.scroll_into_view_if_needed()
    before = car.evaluate("el => el.toDataURL()")
    page.get_by_role("button",name="Spin",exact=True).click()
    page.get_by_role("button",name="Pause",exact=True).click()
    assert page.get_by_role("button",name="Spin",exact=True).get_attribute("aria-pressed") == "false"
    # Check real pointer drag independent of the opt-in animation.
    bounds = car.bounding_box()
    page.mouse.move(bounds["x"] + bounds["width"]*.4, bounds["y"] + bounds["height"]*.5)
    page.mouse.down()
    page.mouse.move(bounds["x"] + bounds["width"]*.61, bounds["y"] + bounds["height"]*.5, steps=5)
    page.mouse.up()
    assert car.evaluate("el => el.toDataURL()") != before
    page.get_by_role("button",name="Play sequence").wait_for()
    page.close()
    chromium.close()
print("PASS: Chromium 320/390/768/1440/2048 px; three garage scenes, canvas rendering, keyboard/drag rotation, replay, case studies, loaded local engraving font, full-bleed background, and no external requests.")
