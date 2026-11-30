# Subtype: live-data-driven concept site (map hub + detail pages, real public API)

A recurring SPECIALIZATION of the static-page skill: a **speculative/concept design site whose visuals are driven by a REAL public data API fetched client-side, in the browser, at page load.** Shipped this session as `tidal-recipe` (《潮汐配方》 — a concept drink-shop where each drink = a polluted ocean, and the drink's color/opacity/topping-count are COMPUTED from that water's live pollution reading). Deployed to `evenna.github.io/tidal-recipe/`. Same deploy/token/verify rules as the parent skill; the extra ingredients unique to this subtype are below.

## The site shape that landed: hub + parameterized detail pages sharing one data model

Three files, zero build step, all static — works perfectly on Pages:

1. **`data.js`** — the single source of truth. An array of records (one per entity), each carrying static narrative fields (name, story, copy) PLUS the wiring for live data: `lat`/`lon`, which API metric drives it (`metric`), a base `hue`, and map coordinates (`x`/`y` as %). Also export a `normalizeMetric(metric, value)` helper that maps a raw reading to 0..1 intensity via per-metric `[min,max]` ranges. Guard the export with `if (typeof module !== "undefined") module.exports = {...}` so it loads both as a `<script>` and (optionally) in Node.
2. **`index.html`** — the HUB. A dark map (`aspect-ratio:2/1` div + CSS grid-line overlay), one absolutely-positioned `<a>` per record at its `x%`/`y%`, each linking `detail.html?w=<key>`. On load, `fetch` each record's live reading and inject it into the hover label so the hub itself shows live numbers.
3. **`drink.html` / `detail.html`** — the DETAIL page, parameterized by `?w=<key>`. `new URLSearchParams(location.search).get('w')` → find the record in `WATERS` → fill static fields → `fetch` the live reading → compute the visual from `normalizeMetric(...)`.

**Why this shape:** one `data.js` means adding an entity is a single array push (no new page). `?w=key` detail pages mean ONE html file serves all entities. Everything is static → Pages-native, no backend, no CORS-proxy needed (the chosen API must itself be CORS-open — see below).

## The real-data pipe: Open-Meteo (free, no key, CORS-open, browser-fetchable)

The make-or-break for any "配方随实时数据变化 / visuals driven by live sensors" concept is finding a public API the BROWSER can fetch directly. **Open-Meteo is the proven one** — free, **no API key**, permissive CORS (works from a `file://` or Pages origin with plain `fetch`), returns clean JSON, global coverage. Two endpoints cover ocean + pollution:

- **Marine** (waves, sea-surface temp):
  `https://marine-api.open-meteo.com/v1/marine?latitude=<lat>&longitude=<lon>&current=wave_height,sea_surface_temperature`
  → `{"current":{"wave_height":1.6,"sea_surface_temperature":21.1}}`
- **Air quality** (PM10, PM2.5, CO, SO₂, NO₂, and more — usable as proxies for "pollution intensity"):
  `https://air-quality-api.open-meteo.com/v1/air-quality?latitude=<lat>&longitude=<lon>&current=pm10,pm2_5,carbon_monoxide,sulphur_dioxide,nitrogen_dioxide`
  → `{"current":{"pm10":19.7,"pm2_5":11.4,"carbon_monoxide":108.0,"sulphur_dioxide":0.9,"nitrogen_dioxide":0.1}}`

Different coordinates return genuinely different values (this session: 濑户内海 SO₂=6.5 vs 波罗的海 SO₂=0.1; 渤海湾 PM2.5=30.4 vs 波罗的海 1.9) — so the data-driven visuals really do differ per entity and per day. That variance IS the artistic payload of a real-data speculative piece ("open it today vs tomorrow and it's different because the ocean changed"). Verify the API returns live values for EVERY coordinate before building (a quick `execute_code`/`terminal` curl loop over all lat/lon) — don't discover mid-build that a coordinate is on land / returns null.

Sensible `normalizeMetric` ranges that worked (raw → 0..1): `pm10 [0,60]`, `pm2_5 [0,50]`, `carbon_monoxide [50,250]`, `sulphur_dioxide [0,10]`, `nitrogen_dioxide [0,30]`, `sst [15,32]`. Clamp to `[0,1]`.

Other candidate sources found (heavier, use only if Open-Meteo lacks the metric): NASA Earthdata (satellite water quality, needs auth), EPA Envirofacts REST, UK Defra bathing-water API (JSON/XML), USGS Water Data API. All are more setup than Open-Meteo; reach for them only when the concept needs a metric Open-Meteo doesn't expose.

## Mapping a live number → a visual (通感转译 / data→sensory)

The design move is translating one live scalar into a computed visual so "you're seeing the data, not a label":
- **Color from intensity:** keep a per-entity base `hue`; make saturation and lightness functions of intensity — `sat = 30 + intensity*55`, `light = 45 - intensity*22` → dirtier = more saturated + darker. `hsl(hue, sat%, light%)`.
- **Special-case an entity whose metric means the opposite:** e.g. coral bleaching = higher sea temp → LESS color (wash toward white): `hsl(190, 60-intensity*55 %, 40+intensity*50 %)`.
- **Count-based toppings:** number of decorative beads/particles = `round(4 + intensity*16)`; bead color keyed to the pollutant type (sulphur→amber, heavy-metal→silver, oil→near-black, plastic→translucent white).
- **Fill level / concentration bar:** width/height = `intensity*100%`.
- **Always surface the raw number + timestamp + source** in a "档案卡" so the artifice is legible ("此刻该海域 SO₂ 读数为 X μg/m³，这杯的颜色正是由它算出的 · 数据更新于 <local time> · 来源 Open-Meteo").

Compute everything from the model + live reading, never from the DOM. Wrap the `fetch` in try/catch and fall back to a base intensity (~0.5) + a "实时数据暂不可用（显示基准配方）" note so the page never renders blank if the API hiccups.

## The UI that landed: full-bleed real-photo background + glassmorphism data cards (DSCVR-style)

The initial build painted the drinks with CSS (drawn cups + pipe visuals). Evenna then handed a **reference image** and asked for a specific look: **"背景是那片海洋的真实美丽的照片，卡片是玻璃效果，上面写上污染数据和对应配料和饮品名称和介绍"** — i.e. a full-screen real aerial-ocean photo as the background with a **glassmorphism (frosted-glass) card** floating on top carrying the pollution data + ingredients + drink name + intro. This landed and is the current design. Recipe:

- **Full-bleed photo background per entity** — each detail page's `<body>`/hero uses that water's real aerial photo as a cover image (`background:url(img/<key>.jpg) center/cover fixed`). The home hub uses one hero photo + a giant translucent watermark title.
- **Glassmorphism card** (the frosted panel the data sits on) — the proven CSS:
  ```css
  .glass{
    background: rgba(255,255,255,0.10);
    backdrop-filter: blur(22px) saturate(1.2);
    -webkit-backdrop-filter: blur(22px) saturate(1.2);
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 24px;
    box-shadow: 0 8px 40px rgba(0,0,0,0.35);
  }
  ```
  `backdrop-filter: blur()` is what makes it read as real glass over the photo (needs the `-webkit-` twin for Chromium). A hairline white border + big soft shadow give it the lifted-pane look.
- **Ghost watermark** — a giant, very-low-opacity entity name behind the card (this session ~192px on the hub, `color:rgba(255,255,255,~0.12)`) so the海域名 reads as a texture, not a heading.
- **The design tension is the whole point:** the more beautiful the real ocean photo, the more the pollution data on the glass card *stings*. Say this out loud when proposing the look — for a speculative/environmental piece, beauty-vs-data is the payload, so pick genuinely gorgeous aerial imagery on purpose.

### Sourcing the background photos — download into the repo, never hotlink

For a static Pages site the images must be **committed into the repo**, not hot-linked from a CDN (hotlinks break, rate-limit, or need a key). Proven this session: pull free aerial-ocean shots straight from **Unsplash's direct image CDN** with `curl` into an `img/<key>.jpg`, one per entity, then commit them. Verify each downloaded file is a real JPEG (`file img/*.jpg` → all "JPEG image data", not a 0-byte or an HTML error page) before committing — a bad CDN URL silently saves an HTML 404 body as a `.jpg`. This session: 8 aerials, ~4.1M total, all valid.

**Honesty caveat to state to the user:** generic free aerial photos are *representative ocean imagery*, NOT the exact geographic water they name. If the piece needs geographic rigor (a real satellite/aerial capture of that specific gulf/sea), say so and offer to swap in precise imagery — don't quietly pass off a stock aerial as the actual location.

### Verifying the glass redesign (objective, no vision)

After serving locally, read back the computed glass + photo state via `browser_console`:
```js
JSON.stringify({
  metricVal: document.getElementById('metric-val').textContent,   // real reading still wired, e.g. "6.5 μg/m³"
  cardW: document.querySelector('.glass').getBoundingClientRect().width,   // card actually laid out (e.g. 506)
  cardH: document.querySelector('.glass').getBoundingClientRect().height,  // e.g. 602
  blur: getComputedStyle(document.querySelector('.glass')).backdropFilter, // "blur(22px) saturate(1.2)"
  barPct: getComputedStyle(document.querySelector('.bar-fill')).width      // concentration bar still data-driven
})
```
Then confirm the background images all 200 on the deployed site (`for k in gpgp gulf ...; do curl -sI evenna.github.io/<repo>/img/$k.jpg | head -1; done`) — image files can lag the HTML by a poll cycle on first Pages build.

## Verify (browser, objective — no vision tool)

After serving locally (`python3 -m http.server <port> --directory <dir>` — see parent skill's cwd pitfall), open the detail page and read state back via `browser_console` expression:
```js
JSON.stringify({
  metricVal: document.getElementById('metric-val').textContent,   // e.g. "6.5 μg/m³"
  liquid: getComputedStyle(document.documentElement).getPropertyValue('--liquid'),  // e.g. "hsl(50,65%,30%)"
  beads: document.querySelectorAll('.bead').length,               // count grew with intensity
  updated: document.getElementById('updated').textContent
})
```
Then `browser_console` (no expression) to confirm `js_errors:[]` and `console_messages:[]`. A clean run = real value fetched + color computed from it + no errors. Then kill the local server and deploy via the parent skill's dedicated-repo path (create repo → push `HOME=/root credential.helper=store` → enable Pages main/root → trigger build → poll for HTTP 200). This session: repo `tidal-recipe`, live in ~30s, all three files (`index.html`, `drink.html`, `data.js`) served 200.

## Pitfalls specific to this subtype
- **The API MUST be CORS-open** or the browser `fetch` is blocked (curl would still work — don't be fooled). Open-Meteo is CORS-open; many gov APIs are not. If the only source you can find isn't CORS-open, you'd need a proxy (defeats the static-Pages simplicity) — prefer finding a CORS-open source.
- **Verify every coordinate returns a live value before building** (land points / sparse-coverage cells can return null or error).
- **Don't leave the `assets/`/`data/` empty dirs** you scaffolded — `git` won't track empty dirs, but `rmdir` them so the repo is clean before the first commit.
- Local port already bound → stale `http.server` from another session; `fuser -k <port>/tcp` or just pick a fresh port (parent skill covers this).
- **Glassmorphism needs `backdrop-filter` + the `-webkit-` twin** — without `-webkit-backdrop-filter` the card renders as a flat translucent rectangle in Chromium (no frost). And the card MUST sit over a busy photo background for the blur to be visible; over a flat color it looks like plain opacity.
- **Downloaded background photos can be silent HTML-404 bodies saved as `.jpg`** — always `file img/*.jpg` to confirm real "JPEG image data" before committing, and check each returns 200 on the deployed site (they lag the HTML by a build cycle).
- **Stock aerials ≠ the named geographic water** — state this honesty caveat; offer precise imagery if the piece needs geographic rigor (see "Sourcing the background photos").
