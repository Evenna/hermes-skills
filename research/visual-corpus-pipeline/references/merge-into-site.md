# Merging a finished corpus INTO the target site (space-cook case)

Trigger: user approves the corpus and says "把这些全部换到我现在这个网站里…重复的换成你的，还可以往里面添加".
That request reverses the earlier "don't touch the site code" rule, but keep the change surface small.

## Recipe that shipped with zero console errors

1. **Inventory first** (one grep pass): data globals (`SPACE_SIGNALS / EARTH_PRODUCTS / SCENES / CHALLENGES`),
   lookup tables keyed by ID (`CARD_MEDIA`, `TENSIONS`, `MECHANISMS`, `FIRST_CLUES`, `DESIGN_LINKS`),
   and every hard-coded ID in app/journal/design-map JS. Any ID referenced in code = **keep**, even if it
   looks duplicate (or swap the reference, e.g. `HT-01` → `HT-116` in DESIGN_LINKS).
2. **Dedupe by meaning, by hand**: list old names next to new names; drop the OLD row when the new one
   is the same concept (22 dropped). If the new row duplicates an old one that the homepage/demo uses,
   drop the NEW row instead (2 dropped).
3. **Overlay file, not rewrite**: generate `corpus-extra.js` loaded right after the old data scripts:
   ```js
   (()=>{const DROP=new Set([...]);
   for(const l of [SPACE_SIGNALS,EARTH_PRODUCTS,SCENES,CHALLENGES])
     for(let i=l.length-1;i>=0;i--) if(DROP.has(l[i].id)) l.splice(i,1);
   SPACE_SIGNALS.push(...[...]); /* etc */ })();
   ```
   Emit only the target schema keys + `img` + `credit`. Bump every `?v=` cache-buster in index.html.
4. **Images**: thumbnail to 520 px q80 into `assets/corpus/<ID>.jpg` (400 imgs ≈ 11 MB vs 117 MB source).
5. **Render hook**: if the site draws tiles from a sprite atlas, add a branch
   `hasPhoto = item => /^assets\//.test(item.img||'') && !CARD_MEDIA[item.id]` → render
   `<span class="material-image photo"><img loading=lazy></span>` + CSS `object-fit:cover;border-radius:inherit`.
   The regex matters: old rows carry `img:'mars,dune'` keyword strings that are NOT paths.
6. **Make new items actually appear**: infinite-canvas scatter pools were built only from `FIRST_CLUES`
   → new rows invisible. Pool = shuffled(all rows of that kind with photo) + first clues, and index
   `pool[index % pool.length]` so each row shows up once before repeating.
7. **Schema gaps**: the challenge tile rendered `TENSIONS[id] || [name, block]`. New rows need the same
   "想A ↔ 又/却B" pair → add a `pair` field (≤9 chars per half) and `TENSIONS[id]||item.pair||...`.
   Write the 100 pairs yourself in a text file if the model call is blocked.
8. Detail dialog caption: replace "AI 示意图" with `参考图 · <credit> · 版权归原作者` for photo rows.
9. Verify locally (http.server in **background=true**), zoom out, check
   `imgs.filter(i=>i.complete&&i.naturalWidth).length === imgs.length`, open one dialog, check console.
   Then push, wait ~60 s, curl page + `corpus-extra.js` + one image = 200, and give a `?v=` new URL.

Report: done + link first, then counts per category, what was dropped/kept, the auto-written pairs
the user may want to review, and the licensing note.
