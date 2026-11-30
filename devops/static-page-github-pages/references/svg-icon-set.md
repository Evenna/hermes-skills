# Line-style SVG icon set for decks (replace emoji)

This user rejects decorative emoji as icons — 「不要 emoji，你去找一些图标来做，做的细致好看一点，精致」. On any deck that uses emoji as card/step/feature icons (📦🧩⚡🚀🏆 / 📕🎬🔍🎨 / 🗣️🧠📌 / 📡🃏📰🖼️), replace them with a hand-authored inline line-style SVG set. Do it proactively on new decks; don't ship emoji icons and wait to be told.

## Icon library (paste near top of deck.js, after `const slides=[]`)

Uses single-quoted JS strings so the `patch`/`write_file` escape-drift guard doesn't mangle the inner double-quotes.

```js
function ic(p, o){ o=o||{}; return `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${o.w||1.6}" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`; }
const I = {
  install: ic('<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M7 10l5 5 5-5"/><path d="M12 15V3"/>'),
  puzzle:  ic('<path d="M10 4a2 2 0 1 1 4 0h4v4a2 2 0 1 1 0 4v4h-4a2 2 0 1 0-4 0H6v-4a2 2 0 1 1 0-4V4z"/>'),
  bolt:    ic('<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>'),
  rocket:  ic('<path d="M12 2c3 1 6 4 6 9a10 10 0 0 1-2 6l-4 1-4-1a10 10 0 0 1-2-6c0-5 3-8 6-9z"/><circle cx="12" cy="9" r="1.8"/><path d="M8 17c-1.5.5-2.5 2-2.5 4 2 0 3.5-1 4-2.5M16 17c1.5.5 2.5 2 2.5 4-2 0-3.5-1-4-2.5"/>'),
  trophy:  ic('<path d="M7 4h10v4a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/><path d="M10 13.5v3M14 13.5v3M8 20h8M9 20v-1.5h6V20"/>'),
  book:    ic('<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19a2 2 0 0 1 2-2h13"/><path d="M9 7h6M9 10h4"/>'),
  film:    ic('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M17 9h4M3 15h4M17 15h4"/>'),
  search:  ic('<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>'),
  image:   ic('<rect x="3" y="4" width="14" height="14" rx="2"/><circle cx="8" cy="9" r="1.6"/><path d="M3 15l4-3 4 3 3-2 3 2"/><path d="M19 3v4M17 5h4" stroke-width="1.4"/>'),
  chat:    ic('<path d="M4 5h16v11H9l-4 4z"/><path d="M8 9h8M8 12h5"/>'),
  brain:   ic('<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-1 5 3 3 0 0 0 2 4 3 3 0 0 0 5 1V4.5A2.5 2.5 0 0 0 9 4z"/><path d="M15 4a3 3 0 0 1 3 3 3 3 0 0 1 1 5 3 3 0 0 1-2 4 3 3 0 0 1-5 1"/>'),
  pin:     ic('<path d="M12 3l4 4-2 1 1 6-3-3-5 5v-6l-3-1 4-4z"/><path d="M9 15l-4 4"/>'),
  signal:  ic('<path d="M5 7a9 9 0 0 0 0 10M8 9.5a5 5 0 0 0 0 5M19 7a9 9 0 0 1 0 10M16 9.5a5 5 0 0 1 0 5"/><circle cx="12" cy="12" r="1.6"/><path d="M12 13.5V21"/>'),
  card:    ic('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 9h6M7 12h8M7 15h4"/>'),
  news:    ic('<path d="M4 5h13v14H5a1 1 0 0 1-1-1z"/><path d="M17 8h3v9a2 2 0 0 1-2 2"/><path d="M7 8h6M7 11h6M7 14h4"/>'),
  frame:   ic('<rect x="3" y="4" width="18" height="14" rx="1.5"/><path d="M3 14l5-4 4 3 3-2 6 4"/><circle cx="8.5" cy="8.5" r="1.4"/><path d="M9 21h6"/>'),
  // case-card placeholders (large, centered, white)
  gyro:    ic('<circle cx="12" cy="12" r="8"/><ellipse cx="12" cy="12" rx="8" ry="3"/><ellipse cx="12" cy="12" rx="3" ry="8"/>', {w:1.3}),
  flame:   ic('<path d="M12 3c1 3 4 4 4 8a4 4 0 0 1-8 0c0-2 1-3 1-4 1 1 2 1 2 0 0-1.5-.5-2.5 1-4z"/>'),
  orbit:   ic('<circle cx="12" cy="12" r="2.5"/><ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(30 12 12)"/><circle cx="20" cy="8" r="1.2"/>', {w:1.3}),
};
```

Then use `${I.rocket}` etc. inside slide html where the emoji used to be.

## Sizing + tinting CSS (index.html `<style>`)

Key trick: `.ico{width:1em;height:1em}` so each icon inherits whatever `font-size` the emoji had — no per-context retuning.

```css
.ico{width:1em;height:1em;display:block;stroke-width:1.6;overflow:visible}
/* precise "magnet tile": rounded container + micro-gradient + inner highlight + soft shadow */
.rstep .ri,.skcard .skic,.feat .ic{
  display:inline-flex;align-items:center;justify-content:center;
  border-radius:.7em;background:linear-gradient(160deg,rgba(255,255,255,.09),rgba(255,255,255,.02));
  border:1px solid var(--hair);box-shadow:inset 0 1px 0 rgba(255,255,255,.15),0 6px 16px rgba(0,0,0,.28);
  padding:.42em;box-sizing:content-box}
/* per-position accent tint — icon inherits currentColor, so tint = set color on container */
.roadmap .rstep:nth-child(1) .ri{color:var(--blue)}
.roadmap .rstep:nth-child(2) .ri{color:var(--green)}
.roadmap .rstep:nth-child(3) .ri{color:var(--yellow)}
.roadmap .rstep:nth-child(4) .ri{color:var(--purple)}
.roadmap .rstep:nth-child(5) .ri{color:var(--orange)}
.skgrid.g4 .skcard:nth-child(1) .skic{color:var(--pink)}
.skgrid.g4 .skcard:nth-child(2) .skic{color:var(--purple)}
.skgrid.g4 .skcard:nth-child(3) .skic{color:var(--blue)}
.skgrid.g4 .skcard:nth-child(4) .skic{color:var(--green)}
/* case-card icon: large, centered, white, no tile */
.ccard .cemo .ico{width:1em;height:1em;color:#fff;opacity:.92;filter:drop-shadow(0 4px 12px rgba(0,0,0,.4))}
```

## Do NOT remove `✓` and `→`

Terminal-output checkmarks (`✓ ... 已就绪`) and flow/method-chain arrows (`→`) are legitimate typographic UI, not decorative pictographs. `grep -P '[\x{1F000}-\x{1FAFF}\x{2600}-\x{27BF}\x{2190}-\x{21FF}]'` flags them alongside real emoji — only replace the face/object pictographs, leave the arrows and checks.

## Verify icons render correctly WITHOUT a vision tool

The vision-toolset subagent route may not actually return image content in this environment — a delegated "look at these PNGs" task came back admitting it never saw the files. Don't rely on it. Probe icon geometry in the browser console instead: a malformed SVG path yields a degenerate/empty `getBBox()`; a good one fills a sensible fraction of the 24×24 canvas.

```js
// browser_console expression against the live/local deck:
JSON.stringify([...document.querySelectorAll('.ico')].slice(0,8).map((s,i)=>{
  const b = s.getBBox ? s.getBBox() : null;
  return {i, shapes: s.querySelectorAll('path,circle,ellipse,rect').length,
          bbox: b ? [Math.round(b.width), Math.round(b.height)] : null};
}))
// plus a global count:
// out.iconCount = document.querySelectorAll('.ico').length
// out.emojiLeft = (document.body.innerText.match(/[\u{1F300}-\u{1FAFF}]/gu)||[]).length  // must be 0
```

Assert: every icon bbox width/height is non-zero and a sensible fraction of 24 (≈11–20), shape count matches what you authored, `iconCount` == expected, `emojiLeft` == 0. This caught a weak/off-center puzzle-icon path this session (bbox 11×9, left-biased) — swapped it for the centered 4-tab jigsaw path shown above (bbox fills the canvas evenly).

## grep to find all emoji before replacing

```bash
grep -nP '[\x{1F000}-\x{1FAFF}\x{2600}-\x{27BF}\x{2B00}-\x{2BFF}]' deck.js
# then extract the emoji-bearing icon spans:
grep -oP 'class="(ri|skic|ic|cemo)">[^<]*' deck.js
```
Replace each `class="ri">📦` → `class="ri">${I.install}` etc. via `patch`. Batch by section (roadmap / skill wall / feats / products / cases). Re-run overflow-probe after — icon tiles add a little height; confirm still zero overflow.
