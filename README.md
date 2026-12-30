# nathan | Engineering portfolio

**Nightshift Garage** is a standalone static portfolio with a floating full-bleed hero and three selectable scenes (Tokyo is the default): a Formula 1 pit wall and an original 2026 SF-26 study on desktop (the lightweight generic open-wheel model stays on phones), Fullmetal Alchemist’s Equivalent Exchange, and Tokyo Revengers’ twelve-year leap. The car flies in nose-first and settles into a head-on grid portrait beside an original Edward Elric illustration. Edward stays at the grid as you scroll away. At the actual bottom the same car pulls up beside an original Alphonse Elric armor illustration; a static parked composition remains available with reduced motion. Native scrolling scrubs the car and an independent telemetry beacon across the lab, projects, experience and finish line. The Motion button and OS reduced-motion setting can turn off the scene; drag, arrow controls and opt-in Spin remain available at the hero. The references are fan tributes; the illustrations and car mesh are made for this site, not official assets. The Double-Charge Lab replay runs in the browser and does not call the live demo, Kafka, or a database. An engraved-style Bodoni Moda subset is embedded under the SIL Open Font License (see FONT-LICENSE.txt). No font CDN, analytics, or package manager is needed when loading the site.

## Preview

Open `public/index.html` in any modern browser, or run `python3 -m http.server 9097 --bind 127.0.0.1 --directory public` from this folder and open http://127.0.0.1:9097/.

## Host on your Ubuntu server with Tailscale

Clone the repository on your Ubuntu/CasaOS server:

```sh
git clone https://github.com/nathannunes/nathan.git
cd nathan
sh portfolio.sh start
```

Open the login URL if Tailscale prompts. Use the same tailnet as your other sites. This provisions a separate userspace node, `nathan`, and does not use host networking, publish Docker host ports, or edit the wedding/lab nodes. Only the read-only `public` directory is mounted. Funnel exposes three individual files: the HTML homepage, the separately pinned `assets/sf26.js`, and the Rule Replay Lab HTML. No directory listing or backend is published.

- **Private preview (tailnet members permitted by your policy):** `sh portfolio.sh private`
- **Public recruiter link (no viewer account needed):** `sh portfolio.sh public`
- **Check what is configured:** `sh portfolio.sh status`
- **Remove the public route:** `sh portfolio.sh unpublish`
- **Take the container offline:** `sh portfolio.sh stop`

The public command checks that the node is named `nathan.tail7c3c5a.ts.net` before it publishes. Open [the portfolio](https://nathan.tail7c3c5a.ts.net/) after Funnel reports that URL. If Tailscale assigns a suffix such as `nathan-1`, resolve the duplicate name in the Tailscale admin console instead of publishing under the wrong hostname. If Funnel is not enabled for this node, follow Tailscale's approval prompt or contact your tailnet administrator. For public verification, test over cellular with Tailscale off. The public URL may take several minutes to resolve. Serve and Funnel cannot both own HTTPS port 443 on this node; the most recent choice controls that port. The public setup is independent of the live Double-Charge Lab.

## Updating

From this checkout, use `git pull --ff-only`. On the first update to the desktop SF-26 version, run `sh portfolio.sh public` again to map the new model file. This does not recreate the container or change the URL. Content, CSS, art, and replay are in `public/index.html`. After editing CSS or JavaScript, run `python3 repin.py` to refresh the browser security hashes. The site is bind-mounted, so content changes don't require a container rebuild. Don't move the project directory while the container is bound to it.

Design references: [Alejandro Gomez](https://alejandro-gomez.vercel.app/) for immediate role/contact clarity, [Lewis Hadden](https://portfolio.lewishadden.com/) for a navigable world, [Francesco Michelini](https://www.francescomichelini.com/) for using an interactive 3D object as the focal point, and [Joonas Sandell](https://joonassandell.com/) for letting case studies breathe. Earlier references: the [r/webdev portfolio thread](https://www.reddit.com/r/webdev/comments/1g46qod/favourite_dev_portfolios/), [Brittany Chiang](https://brittanychiang.com/) for scannable work and experience, and [Bruno Simon](https://bruno-simon.com/) for making the portfolio itself interactive. The design and replay here are independently implemented.

Tailscale sources: [Docker parameters](https://tailscale.com/docs/features/containers/docker/docker-params), [Serve](https://tailscale.com/docs/reference/tailscale-cli/serve), and [Funnel](https://tailscale.com/docs/reference/tailscale-cli/funnel).

## Verification

Run `node test_replay.mjs` to validate all four steps, ledger counts, playback and reset, reduced motion behavior, accessibility state, internal anchors, and CSP hashes. Run `sh -n portfolio.sh` for syntax and `sh tests/funnel.sh` for a mocked check of publish, unpublish, and hostname collisions. The optional `python3 test_portfolio.py` checks the site in Chromium at five viewport widths (320, 390, 768, 1440 and 2048 CSS pixels); install Playwright and its Chromium distribution first (`python -m playwright install chromium`). GitHub Actions runs the logic and browser checks; no workflow deploys or publishes the home server.

### Desktop and mobile models

The desktop mesh is an original illustration of the 2026 SF-26 launch configuration, using the [Formula 1 launch gallery](https://www.formula1.com/it-IT/latest/article/gallery-check-out-every-angle-of-ferraris-2026-f1-car.7HdOPtJJwN5VHJ8XAWVtuS) for the shape and color blocking. It is not a team CAD file and includes no imported mesh, official logo, sponsor decal, or remote texture. Desktop viewports at least 1100 CSS pixels wide with a fine pointer and hover support load a separate integrity-checked asset. Phones and touch-only tablets never request that file, even with a wide viewport. A missing or invalid asset falls back to the original generic model. Both models use the same scene and scroll behavior. Run `python3 repin.py` after editing the asset or inline code.


## Rule Replay Lab

The page at `/projects/rule-replay-lab` is a built, self-contained copy of `demo.html` from [its independent source repository](https://github.com/nathannunes/rule-replay-lab). On the existing portfolio host, run `git pull --ff-only && sh portfolio.sh public` from this checkout to register the additional single-file Funnel mapping. No container rebuild or new port is needed. The public route remains unavailable until the host applies the mapping.

### Project pit lane

The portfolio home links to `/projects`: five project teams, each with a garage display, engineer’s tablet, driver’s dash and pit-wall decision. The full-bleed Canvas camera travels continuously through one locally generated 3D garage, including the exterior route to each next team. Inline SVG and readable text remain available with reduced motion or without Canvas; no network, data, or extra package is needed. The original `/projects/rule-replay-lab` route remains independent. In an existing checkout, run `git pull --ff-only && sh portfolio.sh public` to register both file routes on the existing Funnel. Use `sh portfolio.sh private` instead for tailnet-only access.

The cinematic version reuses the home page’s original detailed SF‑26-inspired geometry, shaded for the garage. The two transparent WebP crew portraits are synthetic visual assets. The camera pulls back between the tablet and the cockpit, and narrow-screen and reduced-motion behavior is covered by the browser tests. The deploy script maps the two named image files beside the existing car mesh and pages; it does not expose the whole assets directory.
