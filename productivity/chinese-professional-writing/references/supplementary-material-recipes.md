# Supplementary-material technical recipes

Two recurring technical tasks when producing 补充材料 for a proposal/开题报告.

## 1. Reading a Feishu / 飞书 wiki doc (virtual-scroll + login-gate)

`browser_navigate` to a `*.feishu.cn/wiki/...` URL renders only the **table of contents**; the body is lazy/virtual-scrolled and often shows "Log In or Sign Up" + "Loading...". A `browser_snapshot(full=true)` still only gets the TOC. Fixes:

- The scrollable body container is `.bear-web-x-container`. Virtual scroll swaps content out of the DOM as you move, so a single `innerText` grab misses most of it and later grabs can even shrink (`textLen` drops).
- **Working approach — scroll in steps and accumulate text chunks into a Set** via `browser_console` `expression`:
  ```js
  (async () => {
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const sc = document.querySelector('.bear-web-x-container');
    const chunks = new Set();
    const grab = () => document.querySelectorAll(
      '.bear-web-x-container p, .bear-web-x-container li, .bear-web-x-container td, '
      + '.bear-web-x-container h1,.bear-web-x-container h2,.bear-web-x-container h3, '
      + '.bear-web-x-container [class*="text"]'
    ).forEach(el => { const s=(el.innerText||'').trim(); if (s.length>4) chunks.add(s); });
    sc.scrollTop = 0; await sleep(500); grab();
    const step = Math.max(300, Math.floor(sc.clientHeight*0.7));
    for (let y=0; y < sc.scrollHeight+4000; y += step) { sc.scrollTop=y; await sleep(350); grab(); }
    return [...chunks].join('\n');
  })()
  ```
- Dedup-by-Set survives the content swapping; one pass usually reconstructs the whole doc even without login for publicly-shared docs.

## 2. Screenshotting a running local web app to illustrate the proposal

Goal: real UI screenshots of the user's product (not mockups) to embed in supplementary material.

- **Playwright is the tool**, but the pip package may not be in the base/venv env even when the chromium binary cache exists. Install into the project venv and REUSE the existing browser cache — don't re-download:
  ```bash
  cd <project>/backend && source .venv/bin/activate && pip install playwright -q
  # in the python script:
  os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/root/.cache/ms-playwright")
  browser = p.chromium.launch(
    executable_path="/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome",
    args=["--no-sandbox","--disable-gpu"])
  page = browser.new_page(viewport={"width":1440,"height":900}, device_scale_factor=2)  # 2x = retina
  ```
- Start BOTH tiers first: backend (e.g. `uvicorn app.main:app --port 8000`) and a static server for the frontend (`python3 -m http.server 8127 --bind 127.0.0.1`). Check the frontend's `API_BASE` in its HTML/JS — it usually points at `http://127.0.0.1:8000/api`, so the backend must be up or dynamic views (recommend/chat) render empty/error.
  - If port 8000 is already bound (a prior session left a backend running), your duplicate uvicorn will exit with `address already in use` — that's fine, the existing one serves. Don't kill it.
- **Single-page view-switcher pitfall (bit me):** many of these apps are ONE `index.html` that toggles `display` on hidden view divs rather than routing by URL. Consequences:
  - You CANNOT jump to a view by URL/hash in a standalone chrome `--screenshot` call. You must click.
  - Clicking nav by visible `text=名人智囊` may NOT toggle the view (or toggles the wrong thing). Click by the actual element **`#id`** (e.g. `page.click("#peopleNavLink")`), then **verify the target view is visible before shooting**:
    ```py
    visible = page.evaluate("() => [...document.querySelectorAll('[id]')].filter(e=>e.offsetHeight>50 && e.offsetParent).map(e=>e.id)")
    ```
    Expect the target section id (e.g. `peoplePage`, `peopleGrid`) in that list.
  - **Diagnostic: identical screenshot file sizes across supposedly-different views = they all captured the same hidden/empty state.** If 03/04/05 are all ~444KB byte-for-byte, the view didn't switch — you shot the same default. Real distinct views differ in size.
- Dynamic views (LLM-backed recommend / chat) need a `time.sleep(12-15)` after submit before shooting; the call is slow.
- **Delivery:** user is on a different machine — no localhost/file paths. Deliver screenshots either as Discord `MEDIA:/abs/path.png` (when platform supports it) AND/OR push to the repo under `docs/shots/` and give GitHub `raw.githubusercontent.com/.../docs/shots/NN.png` links. Let the user pick which shots look good before finalizing.
