# Screenshotting a backend-connected SPA locally (deliver via GitHub raw)

Reference: `Evenna/zhinang-tuan` (2026-07). When the user says "你自己截图啊" / "启动网页做点介绍" and wants real UI screenshots of a frontend that needs a live API backend.

## Why local Playwright, not remote browser or server-IP link

The user CANNOT open `localhost` / `9.135.56.14:port` links (see SKILL.md HARD RULE). The remote Browserbase browser (`browser_navigate`) also cannot reach the server's `localhost` backend — its `fetch('/api/...')` throws "Failed to fetch". **Both remote-access paths are dead ends.** The working path:

1. Run frontend + backend locally on the server.
2. Drive **local** Playwright (headless chromium) against `http://127.0.0.1:<port>` — the local browser CAN reach the local backend.
3. Capture full-page PNGs.
4. `git push` them to the repo, hand the user `raw.githubusercontent.com/.../docs/shots/NN.png` links (raw serves instantly, no CDN lag) and/or send as Discord `MEDIA:`.

## THE port trap (this cost the most time)

The frontend's `API_BASE` is hardcoded (e.g. `http://127.0.0.1:8000/api` at index.html:~3821) AND the backend CORS allowlist only contains ONE specific frontend origin (e.g. `127.0.0.1:8125` / `localhost:8125`). If you serve the static frontend on ANY OTHER port (8127, 8090, …):

- `curl http://localhost:8127/` → 200 (curl doesn't do CORS preflight, so it looks fine)
- but the **browser** fetch to `:8000/api/*` is blocked by CORS → page shows the empty state **"无法连接本地后端，请确认 8000 端口服务已启动"** even though the backend is up.

**Diagnose before assuming the backend is down:**
```bash
# check what origin the backend actually allows
grep -rn "cors_origins\|allow_origins\|CORS_ORIGINS" backend/
# confirm the port mismatch is the problem — preflight with the WRONG origin fails:
curl -s -i -X OPTIONS -H "Origin: http://127.0.0.1:8127" -H "Access-Control-Request-Method: GET" http://localhost:8000/api/people | head
#   → "Disallowed CORS origin"
# preflight with the RIGHT origin passes:
curl -s -i -X OPTIONS -H "Origin: http://127.0.0.1:8125" -H "Access-Control-Request-Method: GET" http://localhost:8000/api/people | head
#   → HTTP 200 + access-control-allow-origin: http://127.0.0.1:8125
```
**Fix: serve the frontend on the EXACT port the backend CORS allows.**
```bash
python3 -m http.server 8125 --bind 127.0.0.1   # background
```

## Calling script-scope globals from Playwright

Functions/state declared at the top level of a `<script>` (e.g. `const state = {...}`, `function openPersonChat(slug){}`, `function openRoundtableDiscussion(){}`, `function showPeoplePage(){}`) are **script-scope globals, NOT `window.` properties**. In `page.evaluate` call them by bare name:

```python
# WRONG — window.openPersonChat is undefined
page.evaluate("window.openPersonChat('steve-jobs')")
# RIGHT
page.evaluate("openPersonChat('steve-jobs')")
page.evaluate("showPeoplePage()")            # navigate to the 255-person grid
page.evaluate("state.currentCards.length")   # read state directly
```
Clicking DOM tiles (`.person-tile`) can time out if the grid hasn't hydrated; calling the global handler directly is more reliable.

## Polling for LLM completion before screenshot

Chat/roundtable replies come from DeepSeek and take ~20-40s. Don't screenshot on a fixed sleep and don't gate on innerText thresholds / "正在思考" text (too brittle). Poll the app's own state for a settled assistant message:

```python
# single chat: wait for a non-placeholder assistant message in state
page.wait_for_function(
    "state.personChat && state.personChat.messages && "
    "state.personChat.messages.some(m => m.role==='assistant' && !m.content.includes('正在思考'))",
    timeout=120000)
# roundtable: wait until N advisor messages have arrived
page.wait_for_function("state.currentCards && document.querySelectorAll('.rt-message').length >= 4", timeout=120000)
```

## What's screenshottable vs placeholder

Only capture pages that actually do something. Check nav handlers first:
```bash
grep -n "NavLink\|addEventListener\|href=" index.html | grep -i "nav"
```
zhinang-tuan: only `homeNavLink` / `peopleNavLink` had handlers; "智慧主题 / 用户故事 / 关于我们" were `href="#"` placeholders that never switch view — screenshotting them just re-captures the home page. Tell the user those are unbuilt and skip them.

## Verify raw links before reporting (curl, not execute_code)

```bash
for f in 01-home 02-people 07-recommend 08-single-chat 09-roundtable; do
  curl -s -o /dev/null -w "%{http_code} %{size_download} $f\n" \
    "https://raw.githubusercontent.com/Evenna/zhinang-tuan/main/docs/shots/$f.png"
done
```
A large `size_download` (MB) on a 200 confirms it's the real backend-connected screenshot, not a tiny empty-state page. (`execute_code` is BLOCKED for this user — use terminal curl.)

## Chromium binary for local Playwright

Reuse the backend venv's browser: `PLAYWRIGHT_BROWSERS_PATH=/root/.cache/ms-playwright`, chrome at `/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome`. `p.chromium.launch(args=['--no-sandbox','--disable-setuid-sandbox'])`.
