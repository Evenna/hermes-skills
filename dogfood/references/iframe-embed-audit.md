# Auditing embedded-iframe previews ("some previews are broken")

When a showcase / portfolio / gallery page embeds many **third-party sites as live
`<iframe>` previews**, "预览有问题 / previews are broken" is a common complaint. The trap:
**HTTP 200 and clean response headers do NOT mean the embed renders.** You must verify the
actual rendered pixels. Three independent signals, cheapest first.

## Signal 1 — response headers (necessary, NOT sufficient)
`curl -sIL --max-time 6 --connect-timeout 4 <url>` and grep `x-frame-options` /
`content-security-policy ... frame-ancestors`. If present, the browser blocks framing → blank box.
**BUT** most modern sites that break in an iframe send *clean* headers and bust framing at
runtime (JS), or fail for other reasons (SSL, redirect, heavy WebGL). So a clean header is
NOT proof the preview works. Header check alone will give false "all OK" — this bit us.
Pitfall: a plain `for u in ...; curl` loop **hangs the whole turn** if one host is slow.
Run it as a `write_file` script + `terminal(background=True, notify_on_complete=True)`, never
inline; and always set both `--max-time` and `--connect-timeout`. Also: heredoc `cat > x.sh`
sometimes gets swallowed by tool-guard blocks — write the script with `write_file`, then run it.

## Signal 2 — in-iframe DOM probe (fast, runs against the live showcase page)
Navigate the browser to the showcase itself, then read each iframe's state via `browser_console`
`expression`. Cross-origin frames are **opaque** to JS — that opacity is itself the signal:

```js
[...document.querySelectorAll('iframe')].map(f => {
  let so=false, kids=-1, canvas=-1, txt=-1;
  try { const d=f.contentDocument; if(d){ so=true;
        kids=d.body?d.body.children.length:-2;
        canvas=d.querySelectorAll('canvas').length;
        txt=d.body?d.body.innerText.trim().length:-2; } } catch(e){ so=false; }
  const status = (!so) ? 'WORKING (real cross-origin site)'
    : (kids>0||canvas>0||txt>0) ? 'WORKING (same-origin content)' : 'BLANK/BLOCKED';
  return {src:f.src, status};
});
```

- `sameOrigin:false` (throws on `contentDocument`) = the frame **navigated cross-origin and is
  rendering the real site** → WORKING.
- `sameOrigin:true` + `readyState:complete` + `children:0, canvas:0, text:0` = the browser
  **refused the navigation**, frame stuck on empty doc → BLANK/BLOCKED.
- **Timing pitfall:** lazy-loaded iframes aren't done on first paint. `browser_navigate` on a
  page full of third-party embeds often *reports timeout* (blocked frames never finish loading)
  even though the page is up — don't retry the navigate; just probe with `browser_console` and
  re-probe after a few seconds. First pass may show "all blank", second pass "all loaded".
- Same-origin embeds (e.g. your own github.io app) read as `sameOrigin:true` even when fine —
  judge those by `canvas>0`/`children>0`, not by the blank heuristic.

## Signal 3 — standalone headless screenshot + pixel-blankness (ground truth for "looks right")
Cross-origin frames are opaque, so the DOM probe can't tell "rendered a real page" from "rendered
a login wall / 404 / dark loading canvas". To judge *visual* quality, load each URL standalone in
Playwright chromium and screenshot. Browsers live at `/root/.cache/ms-playwright`; a playwright
module is usually under `/root/.npm/_npx/*/node_modules/playwright` (resolve with
`node -e "console.log(require.resolve('playwright'))"`). Launch `headless:true, args:['--no-sandbox']`,
set a real desktop UA, `goto(waitUntil:'domcontentloaded', timeout:25000)`, `waitForTimeout(4000)`,
capture `page.url()` (catches redirects), `title()`, and `screenshot()`. Run backgrounded with
`notify_on_complete` — the whole batch takes minutes and slow WebGL sites time out individually.

Then quantify blankness **without a vision tool** (this session had none) using Pillow:
resize to ~160×100, bucket colors (`r//24,g//24,b//24`), report dominant-color fraction, average
brightness, and unique-bucket count.
- `domFrac≈100%, uniqueBuckets=1` = totally blank (white or black).
- Tiny PNG file size (<12 KB) corroborates blank/loading.
- Lots of unique buckets + mid brightness = real content rendered.

## Root-cause taxonomy (what actually breaks embeds, in order of frequency here)
1. **SSL / dead domain** — Playwright reports `net::ERR_SSL_PROTOCOL_ERROR`; iframe is blank even
   though `curl` from the server gets 200 (server TLS ≠ browser TLS). Fix: find the live domain
   (e.g. `websim.ai` → `websim.com`).
2. **301/302 redirect** — `avatarai.me` → `photoai.com/ai-avatars`. In an iframe this shows the
   wrong product or gets blocked, and often duplicates another embed. Fix: update URL or drop it.
3. **Heavy WebGL loading screen** — bruno-simon, project-aperture, activetheory multiplayer apps
   sit on a white/black loading screen for many seconds; in a small iframe box it reads as "blank/
   黑屏". Not truly broken, but bad preview UX. Fix: swap to a click-to-enter cover image or a
   static preview thumbnail + external link.
4. **Actual X-Frame-Options / CSP frame-ancestors** — rare among clean 200 sites; header check
   catches these.

## Reporting shape the user (Evenna) expects
Give a tight table: 🔴 confirmed-broken (with the specific cause: SSL / redirect / blank), 🟡
loads-but-poor (heavy WebGL black-screen, extra redirect), 🟢 fine. Then one line of root cause,
then a concrete fix menu ("换域名 / 删重复 / 加封面图占位"), and offer to edit the repo — but ask
before mass-editing vs. just fixing the two definitely-dead ones.
