# Incremental corpus expansion (add batch N to a live site)

Used when an already-deployed corpus (e.g. space-cook, about 400 entries) needs another batch of about 200 entries with images. Proven run: 200 written → 184 shipped in about 40 min.

## Steps
1. **Dedupe against existing names first.** Dump the existing names per prefix (from data.js + corpus-extra.js) to `v2/existing_<P>.txt`. Then write the new entries in the same schema per category, 25 per file (`v2/ie_1.json` …). Continue the ID range (IE-201…).
   - Each entry gets an English `imgq` of 2–4 concrete, photographable words. Abstract queries return cartoons.
2. **Find images.** Reuse refind.py's `huaban` / `artstation` / `nasa` / `ask` through importlib. Shard it as `python3 find.py SH 4` × 4 in ONE `terminal(background=true, notify_on_complete=true)` command (`... & done; wait`). A foreground `&` is rejected.
   - Save straight to the site's `assets/corpus/<ID>.jpg` at **520px** (the site's existing size). Don't save 2400px masters there.
   - Per shard, write `pick_<SH><suffix>.json` so that retry runs don't clobber the first run.
3. **The VLM pick prompt must be strict from round 1.** Append to the reject list: 纯色棚拍产品图、卡通/扁平插画/3D图标、软件界面截图、带logo的; and require "必须是真实摄影或高质量概念艺术".
   - With only the original refind.py reject list, 55 of 195 failed QC.
4. **Run QC on contact sheets.** `qc.py` makes 12-image grids labeled #n with each entry name, and runs 4 threads against the model's `/chat/completions`.
   - Ask only for the failures: `#3 原因`, or `ALL_OK`.
   - Fail on: white-background e-commerce shots, text/watermark/logo, collages, blurry or dark images, cheap cartoons, UI screenshots, or no relation to the entry (a mood or metaphor match counts as a pass).
5. **Retry the failures with hand-written alternate queries.** Write `rt_N.json` (the same items with a new `imgq`) and run `find.py 0 1 /rt_N.json`.
   - QC again on only the newly-ok IDs.
   - After 2 rounds, DROP whatever still fails, and delete its jpg. Challenge (CH) cards don't need images, so keep them without one.
6. **Ship as a separate file.** Write `corpus-more.js`: an IIFE that does `ARRAY.push(...[...])` for each category, with `img` and `credit` (`title · site`, with `&quot;` and "This may contain:" stripped). Add a `<script>` after corpus-extra.js.
   - **Dedupe by id before writing.** Merging items from several glob files or retry lists produced duplicate pushes.
   - Check the syntax with `node -e "new Function(src)"`.
7. **Keep the canvas size constant.** The pseudo-infinite canvas repeats `pool × LAPS`, so more items mean a bigger world. Scale LAPS down: `new_LAPS ≈ old_LAPS × old_pool / new_pool`. For example, 9 → 6 kept about 3600–3800 nodes.
   - Re-run bd.mjs (WORLD and errors) and perf2.mjs at zoom 0.6 and 1, and compare the long-frame counts with the previous version.

## Reporting (user preference)
Lead with "做完了 + link + version". Then give a small table of counts per category with 3–4 example names. Then say how many were dropped and why, and note any canvas-size change. Point out issues that already existed (such as overlapping cards) as pre-existing, not new.
