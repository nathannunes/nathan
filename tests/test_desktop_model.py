"""Exercise separate delivery from a local HTTP origin, including the narrow fallback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
preview = root / "previews"
preview.mkdir(exist_ok=True)


def check_front_and_edward(page):
    scene = page.locator("#flight-scene")
    expect(scene).to_have_attribute("data-pose", "front")
    edward = page.get_by_role("img", name="Edward Elric in his red coat, with blond braid and steel automail, standing beside the car")
    expect(edward).to_be_visible()
    assert edward.evaluate("""el => {
        const stage=el.closest('.bay-view').getBoundingClientRect();
        const b=el.getBoundingClientRect();
        return b.left>=stage.left+stage.width*.63 && b.right<=stage.right+1 && b.height>110;
    }""")
    crew = edward.bounding_box()
    drone = page.locator("#flight-beacon").bounding_box()
    assert drone["x"] + drone["width"] < crew["x"] - 6, (drone, crew)
    assert page.locator("#flight-model").evaluate("""el => {
        const w=el.width, rgb=el.getContext('2d').getImageData(0,0,w,el.height).data;
        let l=0,r=0;
        for(let i=0;i<rgb.length;i+=4) if(rgb[i]>125 && rgb[i]>1.7*rgb[i+1] && rgb[i]>1.35*rgb[i+2] && rgb[i+3]>220) {
            ((i/4)%w)<w*.5?l++:r++;
        }
        return l>350 && r>350 && Math.abs(l-r)/(l+r)<.23;
    }""")


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=root / "public")) as server:
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    url = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            desktop = browser.new_page(viewport={"width": 1440, "height": 900})
            urls = []
            errors = []
            desktop.on("request", lambda request: urls.append(request.url))
            desktop.on("pageerror", lambda error: errors.append(str(error)))
            desktop.goto(url)
            expect(desktop.locator("#garage")).to_have_attribute("data-mesh", "sf26")
            expect(desktop.locator("#flight-scene")).to_have_attribute("data-entry", "docked")
            expect(desktop.locator("#model-credit")).to_be_visible()
            check_front_and_edward(desktop)
            assert len([u for u in urls if "/assets/sf26.js?v=" in u]) == 1, urls
            assert all(u.startswith(url) for u in urls), urls
            desktop.screenshot(path=str(preview / "sf26-desktop.png"))
            canvas = desktop.locator("#flight-model")
            frame = canvas.evaluate("el => el.toDataURL()")
            desktop.get_by_role("button", name="Rotate car right").click()
            expect(desktop.locator("#garage")).to_have_attribute("data-mesh", "sf26")
            desktop.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
            assert canvas.evaluate("el => el.toDataURL()") != frame
            desktop.evaluate("() => window.scrollTo({top:900,behavior:'instant'})")
            expect(desktop.locator("#flight-scene")).not_to_have_attribute("data-chapter", "0")
            assert canvas.evaluate("el => el.toDataURL()") != frame
            assert not errors, errors
            desktop.set_viewport_size({"width": 900, "height": 850})
            expect(desktop.locator("#garage")).to_have_attribute("data-mesh", "generic")
            desktop.set_viewport_size({"width": 1440, "height": 900})
            expect(desktop.locator("#garage")).to_have_attribute("data-mesh", "sf26")
            assert len([u for u in urls if "/assets/sf26.js?v=" in u]) == 1, urls
            desktop.close()
            for width in (390, 1280):
                phone = browser.new_page(viewport={"width":width,"height":844}, is_mobile=True, has_touch=True)
                seen = []
                phone.on("request",lambda request:seen.append(request.url))
                phone.goto(url)
                expect(phone.locator("#flight-scene")).to_have_attribute("data-entry", "docked")
                expect(phone.locator("#garage")).to_have_attribute("data-mesh", "generic")
                expect(phone.locator("#model-credit")).to_be_hidden()
                assert not [u for u in seen if "/assets/sf26.js" in u], seen
                if width == 390:
                    check_front_and_edward(phone)
                    phone.screenshot(path=str(preview / "generic-phone.png"))
                phone.close()
            blocked = browser.new_page(viewport={"width":1440,"height":900})
            blocked.route("**/assets/sf26.js*", lambda route: route.fulfill(
                status=200, content_type="text/javascript",
                body="window.nightshiftBuildSF26 = () => { throw Error('unexpected asset execution'); };"))
            blocked.goto(url)
            expect(blocked.locator("#garage")).to_have_attribute("data-desktop-fallback", "true")
            expect(blocked.locator("#garage")).to_have_attribute("data-mesh", "generic")
            browser.close()
    finally:
        server.shutdown()
print("PASS: front-facing desktop and mobile grid with Edward Elric; desktop SF-26 and scroll/rotation, zero desktop requests on touch devices, resize reuse, and tampered asset rejected.")
