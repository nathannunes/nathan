"""Exercise the public routes, all 20 scroll cuts, and small-screen navigation."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
previews = root / 'previews'
previews.mkdir(exist_ok=True)


class Routes(SimpleHTTPRequestHandler):
    def do_GET(self):
        self.path = {
            '/projects': '/projects.html',
            '/projects/rule-replay-lab': '/projects/rule-replay-lab.html'
        }.get(self.path, self.path)
        super().do_GET()


with ThreadingHTTPServer(('127.0.0.1', 0), partial(Routes, directory=root / 'public')) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'), args=['--no-sandbox'])
        for width, height, reduced in [(1440, 900, 'no-preference'), (390, 844, 'no-preference'), (320, 700, 'reduce')]:
            page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion=reduced)
            errors, requests = [], []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('request', lambda request: requests.append(request.url))
            page.goto(origin)
            page.get_by_role('link', name='Explore the pit lane').click()
            assert page.url == origin + '/projects'
            expect(page.get_by_role('heading', name='Pit Lane')).to_be_visible()
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
            assert page.locator('.bay').count() == 5
            assert page.locator('.beat').count() == 20
            stage = page.locator('.stage')
            if reduced == 'no-preference':
                expect(page.locator('.pit-world')).to_be_visible()
                expect(page.locator('.start-panel')).not_to_be_visible()
                assert page.evaluate("document.querySelector('.pit-world').width > 200")
                expect(stage).to_have_attribute('data-crew', '2')
                expect(stage).to_have_attribute('data-detailed-cars', '5')
                assert origin + '/assets/pit-engineer.webp' in requests
                assert origin + '/assets/pit-principal.webp' in requests
            else:
                expect(page.locator('.pit-world')).not_to_be_visible()
                assert not any('pit-engineer.webp' in url or 'pit-principal.webp' in url for url in requests)
            if width == 1440:
                page.screenshot(path=previews / 'pit-lane-desktop.png')
            for index in range(20):
                team, shot = divmod(index, 4)
                page.locator('.beat').nth(index).evaluate('''beat => {
                  const box = beat.getBoundingClientRect();
                  const ride = document.documentElement.classList.contains('ride');
                  const mobile = innerWidth <= 760;
                  const threshold = ride ? innerHeight * (mobile ? .78 : .58) : innerHeight * .53;
                  const target = ride ? Math.min(box.height * (mobile ? .55 : .34), mobile ? 335 : 200) :
                    mobile ? Math.min(box.height * .2,62) : Math.min(box.height * .42,157);
                  window.scrollTo({top:scrollY + box.top + target - threshold + 44, behavior:'instant'});
                }''')
                expect(stage).to_have_attribute('data-bay', str(team + 1))
                expect(stage).to_have_attribute('data-shot', str(shot))
                expect(page.locator('.pitnav a').nth(team)).to_have_attribute('aria-current', 'location')
                if reduced == 'reduce':
                    assert page.locator('.camera:visible').count() == 1
                else:
                    travel = float(stage.get_attribute('data-travel'))
                    assert index <= travel < index + 1, (width, index, travel)
                assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
                if index in [0, 1, 2, 3, 4] and width == 1440:
                    page.screenshot(path=previews / f'pit-lane-shot-{index + 1}.png')
                if index == 2 and width == 390:
                    page.screenshot(path=previews / 'pit-lane-mobile.png')
            if width == 1440:
                def travel_at(offset):
                    page.locator('.beat').nth(2).evaluate("""(beat, offset) => {
                      const b = beat.getBoundingClientRect();
                      scrollTo({top: scrollY + b.top + Math.min(b.height * .34, 200) - innerHeight * .58 + offset, behavior: 'instant'});
                    }""", offset)
                    page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
                    return (float(stage.get_attribute('data-travel')), page.locator('.pit-world').evaluate("el => el.toDataURL()"))
                a, before = travel_at(90)
                b, after = travel_at(220)
                c, _ = travel_at(90)
                assert 2 < a < b < 3 and a == c and before != after
                # The tablet-to-cockpit leg backs out into the lane before the tight dash view.
                # This condition also guards against replacing the whole move with a direct cut.
                a, before = travel_at(110)
                b, after = travel_at(270)
                assert b > a and before != after
            page.get_by_role('link', name='02, Rule Replay Lab').click()
            expect(stage).to_have_attribute('data-bay', '2')
            expect(stage).to_have_attribute('data-shot', '0')
            assert page.url.endswith('/projects#rule-replay')
            assert not errors, errors
            assert all(url.startswith(origin + '/') for url in requests), requests
            page.get_by_role('link', name='Open interactive lab').click()
            expect(page.get_by_role('heading', name='Same history. Different answer.')).to_be_visible()
            assert page.url.endswith('/projects/rule-replay-lab')
            page.close()
        page = browser.new_page(java_script_enabled=False, viewport={'width': 390, 'height': 844})
        page.goto(origin + '/projects#bioedge')
        expect(page.get_by_role('heading', name='BioEdge')).to_be_visible()
        assert page.get_by_role('link', name='Explore the prototype').count() == 1
        browser.close()
    server.shutdown()
print('PASS: 20 camera cuts across desktop/mobile/reduced motion, navigation, local-only assets, nested lab and no-JS fallback.')
