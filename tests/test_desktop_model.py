"""Exercise separate delivery from a local HTTP origin, including the narrow fallback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
preview = root / "previews"
preview.mkdir(exist_ok=True)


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
print("PASS: desktop SF-26 and scroll/rotation, zero desktop requests on touch devices, resize reuse, and tampered asset rejected.")
