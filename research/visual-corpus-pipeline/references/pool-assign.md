# Pool → assign → verify (design-grade images for 100s of rows)

## Sources that worked (re-probe each session)
- **花瓣 huaban**: discovered because 360 image search (`image.so.com`) returned hbimg CDN links.
  The v3 search API returns JSON directly. Images are at `https://hbimg.huabanimg.com/<key>`, and the
  request **needs `Referer: https://huaban.com/`**. Originals are large (≈2400px). Many hits are
  Chinese e-commerce or LiblibAI AI output, so blacklist titles containing 主图/详情页/电商/促销/海报/素材/广告
  and still QC everything.
- **360 image search**: keep only results from a design-site whitelist (huaban, zcool, artstation,
  behance, dezeen, designboom, core77). Blacklist news, government, and B2B hosts.
- **ArtStation**: `api/v2/search/projects.json?query=&page=1..4&per_page=40`. Only `/covers/` URLs
  work: change `smaller_square` to `large`.
- **NASA**: change `~thumb`/`~small` to `~orig`/`~large`. Some return small or fail; treat that as a
  download failure and move on.
- Always fetch through `curl` with a desktop Safari UA.

## Pool buckets
Map row types to buckets: IE/SC → SPACE, HT → PRODUCT, CH → CONCEPT. **SPACE runs dry first**
(185 good images for 200 rows). Then the fallback must be SPACE→CONCEPT only, **never "any
bucket"**. Otherwise space-scene rows get perfume ads and appliances (19 SC rows had to be redone).

## Assign-loop pitfalls (each one forced a rerun)
1. **429 handling.** Retry vision calls about 6× with 15s·n backoff, and return a distinct `-1` for
   "API failed" so the loop retries instead of marking the row FAILED. With only 2 retries,
   ~40 % of rows were dropped.
2. **"0 = nothing fits" must not end the row.** Add the shown candidates to `skip` and fetch the next
   8. Up to 8 rounds is fine. Breaking out on 0 caused the long tail of instant FAILEDs.
3. **Download to `_tmp_<ID>.jpg`, verify, then `os.replace` into `img/`.** Writing straight into `img/`
   leaves rejected images in place for every row that eventually fails.
4. **Cap repeats per group.** Use a title prefix as the group key (`re.sub(non-letters)[:14]`), max
   2 uses. Otherwise one 花瓣 board ("desert dubai sand…") filled half of the CH category.
5. **Parallel shards overwrite each other.** Sharding the *pool* by md5 % N still lets every shard
   process every row, and `img/<ID>.jpg` ends up as whichever shard wrote last. That image no longer
   matches the recorded pick. Afterwards, merge with one pick per ID plus the group cap, and
   **re-download** the chosen URL so the file matches the metadata (`merge_pick.py` pattern). Better:
   shard the *rows*, not the pool, or run a single process. 429s make parallelism a wash anyway.
6. Seed `USED`/`GROUP` from already-accepted picks (`--seed merged.json`) on redo runs.
7. Store pick records with key `key`; pool rows use `k`. Helper functions must accept both
   (`c.get("k") or c.get("key")`), or the redo run crashes at startup.
8. `cmd | grep > log` buffers. The log looks empty while the run is progressing, so check the JSON
   output count or `ls -t img | head -1` instead.

## Final audit rubric (montage judge)
Tell the judge what each prefix means: HT = earth products (product shots are on-topic), CH = abstract
challenges (fog, light, and abstract images are on-topic). Ask for an **aesthetic** verdict only.
A generic "适不适合太空旅馆" prompt rejected ~60 good HT/CH images as "与主题无关". Only reject: white-bg
e-commerce or catalog shots, e-commerce poster style, Chinese text or watermarks, collages, blur or
too dark, news/archive photos, cheap cartoon. Redo the rejects (23/245 here) and re-judge the redo set.
Note that `sheet_pick.py` tiles only 20, so pass ≤20 IDs per call or the judge answers "无法判断".

## Credits
Write `img_src` (花瓣/ArtStation/NASA), `img_credit` = title ≤40 chars (blank if it's a hash or
未命名), and `img_url` = original. Then run backfill (size) + gen_js. Add the pool, picks, logs, and
`_*` scratch files to `.gitignore` before pushing.

## Yield (this session)
245 rows → 134 kept from the parallel run after the merge, 111 redo, then 21 + 19 + 4 targeted redos →
245/245. Sources: 花瓣 180, NASA 37, ArtStation 28.
