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
        lab_card = page.locator("#rule-replay-lab")
        expect(lab_card.get_by_role("heading", name="Rule Replay Lab")).to_be_visible()
        assert lab_card.get_by_role("link").get_attribute("href") == "/projects/rule-replay-lab"
        card = page.locator("#cohort-sentinel")
        expect(card.get_by_role("heading", name="Cohort Sentinel")).to_be_visible()
        card.get_by_text("See what row counts missed").click()
        expect(card.get_by_text("39/100", exact=False)).to_be_visible()
        assert card.get_by_role("link").get_attribute("href") == "https://github.com/nathannunes/cohort-sentinel"
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), width
        card.get_by_text("See what row counts missed").click()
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
    # Verify the sequence itself, not just hero layout or the manual Spin control.
    for width,height in [(390,844),(1440,900)]:
        page=chromium.new_page(viewport={"width":width,"height":height}, reduced_motion="no-preference", has_touch=width<400, is_mobile=width<400)
        errors=[]
        page.on("pageerror",lambda error: errors.append(str(error)))
        page.goto(url)
        scene=page.locator("#flight-scene")
        car=page.locator("#flight-car")
        drone=page.locator("#flight-beacon")
        expect(scene).to_have_attribute("data-entry","approach",timeout=2200)
        start_car=car.get_attribute("style")
        expect(scene).to_have_attribute("data-entry","docked",timeout=3000)
        home_car=car.get_attribute("style")
        home_drone=drone.get_attribute("style")
        assert home_car!=start_car
        assert scene.evaluate("el => getComputedStyle(el).position")=="fixed"
        assert scene.evaluate("el => getComputedStyle(el).pointerEvents")=="none"
        assert page.locator("#flight-model").evaluate("""el => {
           const p=el.getContext('2d').getImageData(0,0,el.width,el.height).data;
           let red=0;
           for(let i=0;i<p.length;i+=4)if(p[i]>110&&p[i]>p[i+1]*1.8&&p[i+3]>220)red++;
           return red>1000;
        }""")
        page.screenshot(path=str(preview/f"sequence-home-{width}.png"))
        def jump(chapter):
            page.evaluate("""id => {
                const section=document.getElementById(id);
                const vh=innerHeight,w=document.documentElement.clientWidth;
                const dock=section.querySelector('.flight-dock');
                const dest=w>=1100?section.offsetTop+Math.min(section.offsetHeight*.37,350)-vh*.46:
                    dock.getBoundingClientRect().top+scrollY+dock.offsetHeight*.5-vh*.38;
                window.scrollTo({top:dest,behavior:'instant'});
            }""",chapter)
        jump("lab")
        expect(scene).to_have_attribute("data-chapter","1",timeout=3500)
        assert car.get_attribute("style")!=home_car
        assert drone.get_attribute("style")!=home_drone
        lab_car=car.get_attribute("style")
        lab_drone=drone.get_attribute("style")
        page.screenshot(path=str(preview/f"sequence-lab-{width}.png"))
        jump("work")
        expect(scene).to_have_attribute("data-chapter","2",timeout=3500)
        assert car.get_attribute("style")!=lab_car
        assert drone.get_attribute("style")!=lab_drone
        page.screenshot(path=str(preview/f"sequence-work-{width}.png"))
        pad=page.locator("#finish-pad")
        expect(pad).to_have_attribute("data-arrival","waiting")
        page.evaluate("window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})")
        expect(scene).to_have_attribute("data-chapter","4",timeout=3500)
        expect(pad).to_have_attribute("data-arrival","parked",timeout=3500)
        al=page.get_by_role("img",name="Alphonse Elric in his steel armor, waiting at the finish line")
        expect(al).to_be_visible()
        expect(al).to_have_css("opacity","1",timeout=1800)
        slot=page.locator("#finish-car-slot").bounding_box()
        body=car.bounding_box()
        armor=al.bounding_box()
        assert abs(slot["x"]+slot["width"]/2-body["x"]-body["width"]/2)<25, (width,slot,body)
        assert abs(slot["y"]+slot["height"]/2-body["y"]-body["height"]/2)<25, (width,slot,body)
        assert armor["x"]>slot["x"]+slot["width"]*.8
        assert page.get_by_role("link",name="Connect on LinkedIn",exact=False).is_visible()
        page.screenshot(path=str(preview/f"sequence-finish-{width}.png"))
        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
        expect(scene).to_have_attribute("data-chapter","0",timeout=3500)
        expect(car).to_have_attribute("style",home_car,timeout=3500)
        motion=page.get_by_role("button",name="Scroll animation")
        motion.click()
        expect(scene).to_be_hidden()
        expect(motion).to_have_attribute("aria-pressed","false")
        motion.click()
        expect(scene).to_be_visible()
        page.emulate_media(reduced_motion="reduce")
        expect(scene).to_be_hidden()
        expect(motion).to_be_hidden()
        page.evaluate("window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})")
        expect(pad).to_have_attribute("data-arrival","parked")
        expect(al).to_be_visible()
        assert page.locator("#finish-static-car").evaluate("""el => {
            const p=el.getContext('2d').getImageData(320,185,1,1).data;
            return el.toDataURL().length>1500;
        }""")
        assert not errors, errors
        page.close()
    chromium.close()
print("PASS: Chromium 320/390/768/1440/2048 px; three garage scenes, canvas rendering, keyboard/drag rotation, replay, case studies, loaded local engraving font, full-bleed background, and no external requests.")
