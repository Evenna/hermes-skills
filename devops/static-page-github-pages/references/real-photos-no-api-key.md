# Real topical photos on a static Pages site with NO API key

When a page needs **real, topical photographs** keyed to content (reference-collage look:
月球基地 / 宇航员 / 台灯 / 收音机 / 马克杯…) and there's no backend and no image-API key.

## The trap: every keyless topical-image host is dead
From the server this session (verified with `curl -sL -o /dev/null -w '%{http_code}'`):
- `source.unsplash.com/300x300/?astronaut` → **503** (deprecated/retired)
- `loremflickr.com/320/320/astronaut` → **500** (down)
- `picsum.photos` → 200 but **RANDOM, not topical** (useless when you need "a台灯")
- `images.weserv.nl` proxy → 200 but only proxies, doesn't solve topicality

Do NOT build the page around `source.unsplash.com` / `loremflickr` dynamic keyword URLs —
they'll 500/503 at load and every card shows a broken image.

## The fix: curated STABLE Unsplash CDN photo IDs
`images.unsplash.com/photo-<ID>?w=<W>&q=72&auto=format&fit=crop` are **permanent CDN links,
no API key required**, verified 200 from the server. Hand-pick one photo ID per content item
into a `photos.js` map:
```js
const PHOTOS = {
  'IE-01':'1614728263952-84ea256f9679', // mars planet
  'HT-01':'1631049307264-da0ec9d70304', // mattress bed
  // ... one per item
};
function photo(item,w=600){
  const id=PHOTOS[item.id];
  return id ? `https://images.unsplash.com/photo-${id}?w=${w}&q=72&auto=format&fit=crop`
            : `https://picsum.photos/seed/${encodeURIComponent(item.id)}/${w}/${w}`; // last-ditch
}
```
Also give every `<img>` an `onerror` that falls back to a picsum seed so a single dead ID
never leaves a blank card:
```html
<img loading="lazy" src="${photo(item,520)}"
     onerror="this.onerror=null;this.src='https://picsum.photos/seed/${item.id}/400'">
```

## ALWAYS batch-validate the IDs before shipping (some hand-picked IDs 404)
Hand-picked Unsplash IDs are guesses — expect ~5–10% to 404. Validate all of them with a HEAD
loop and replace the 404s (this session: 4/60 were bad, swapped + re-verified → all 200):
```js
// node — HEAD-check every ID in photos.js, print the bad ones
const fs=require("fs");
const ids=[...fs.readFileSync("photos.js","utf8")
  .matchAll(/'(IE-\d+|HT-\d+)':'([0-9a-z-]+)'/g)].map(m=>[m[1],m[2]]);
(async()=>{const bad=[];
 for(const [k,id] of ids){
   const r=await fetch(`https://images.unsplash.com/photo-${id}?w=80&q=40`,{method:"HEAD"});
   if(r.status!==200) bad.push(`${k} ${id} -> ${r.status}`);
 }
 console.log("total",ids.length,"bad",bad.length,"\n"+bad.join("\n"));
})();
```
To find replacements, just HEAD-probe a handful of candidate IDs in a shell loop and keep the 200s.
In the headless render/interaction test, also assert `imgsLoaded === totalImgs`
(`[...document.images].filter(i=>i.complete&&i.naturalWidth>0).length`) so a regression in any
ID is caught before deploy.

## Why not AI-generate the photos instead
No `image_gen` toolset in the yiwen profile this session, and generating + hosting 60 assets is
slower than curating stable CDN IDs. Curated Unsplash IDs = zero extra repo weight, real photos,
no key, no flaky host. Prefer this route unless the user explicitly wants bespoke AI imagery.

## Redesign-to-match-a-reference-image (the trigger that started this)
Evenna's "太丑了，你参考这个图" + an attached mockup = a **full aesthetic rebuild**, not a tweak
(same instinct as her "你去网上找参考" rule in the main SKILL). Workflow that landed:
1. Read the reference's design language explicitly and enumerate it back to her as a table
   (bg color, type weight, card shape, accent color, connector style, result-card style) so she
   sees you understood — before writing code.
2. Rebuild the whole visual layer (new HTML structure + CSS) to match; KEEP the working logic
   (drag/cook/AI-fetch/fallback) — only the presentation changes.
3. Reference elements that recurred here: warm off-white gallery paper bg (#f3f1ea), ultra-bold
   black CJK headings (Noto Sans SC 900), real-photo collage cards (some forced `border-radius:50%`
   for the round-photo look), ONE electric-blue accent (#2E4BFF) for picked-outline + connectors +
   the Cooking pill, curved SVG bezier connectors from picked card → center ×, and错落 rotated
   sticky-note result cards (淡蓝/白/淡黄 + left blue bar).
