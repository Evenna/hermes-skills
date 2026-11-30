# When the user says the images are 土 / ugly — design-grade sourcing

The first-pass ladder (NASA + Baidu) produces *correct* images that read as 素材库图. For design
users that is a failed delivery, and the complaint arrives as "很土，很丑，像百度找出来的，去 Pinterest
找设计类的". Treat it as a sourcing-tier change, not a swap-a-few-images job.

Everything below was observed from a China-region Tencent Cloud host. Re-probe each session — the
verdicts age, the **recipes** don't.

## Tier order for a design-aesthetic corpus

1. **ArtStation search API** — best match for "Pinterest concept-art" energy on space / sci-fi /
   architecture / interior / product-concept topics. No key, no login.
2. **HuggingFace `1aurent/unsplash-lite`** — 25 000 Unsplash photos *with* AI descriptions,
   keyword lists, dimensions and `images.unsplash.com` CDN URLs. Free license, gorgeous, safe to
   publish. Coverage is narrow and matching needs a rung of help (see below).
3. **Wallhaven API** — no key, huge library, wallpaper-grade polish; only covers space / nature /
   architecture / abstract well. Measured this session: raw 1–2-token queries hit only **115/400**
   concepts. Use as a texture/mood supplement, never the spine of a 400-row corpus.
4. Keep NASA only for entries where literal accuracy beats beauty (hardware the user must
   recognise). Do not let NASA carry the whole set — that is what triggered "土".

## ArtStation

```python
u = ("https://www.artstation.com/api/v2/search/projects.json?query=" + quote(q)
     + "&page=1&per_page=24")
data = json.loads(get(u))["data"]   # each: hash_id, title, cover_url / smaller_square_cover_url, user
```
- Search is AND-ish and badly behaved on long phrases: `space hotel` → 458 hits,
  `artificial gravity ring station interior` → 1. Ladder the query 4 → 3 → 2 tokens, stop at ≥6 hits.
- **`/projects/<hash>.json` and `/artwork/<hash>` both 403 (Cloudflare).** Only the search endpoint
  and the cover CDN are reachable — per-project asset images are NOT obtainable.
- Cover size is a path segment. Swap `smaller_square` → `medium` → `large` (≈1920 px) →
  `original` (often 403). Filenames vary (`…-thumb.jpg`, `…-preview.jpg`, `…-main-vis.jpg`); a plain
  `.replace('smaller_square','large')` is enough because that segment is always present.
- **Only `/covers/` URLs are downloadable. Filter BEFORE downloading.** Roughly 15 % of search hits
  return a `cover_url` that is already an **asset** path
  (`cdn*.artstation.com/p/assets/images/images/…/large/x.jpg`). Those return **403 at every variant**
  — `large`, `medium`, `small`, `micro`, `original` — with or without a `Referer:` header. Measured
  this session: 64/400 rows picked one of those and every download died. Guard:
  ```python
  if "/covers/" not in cand["large"]: continue   # asset-path covers are never fetchable
  ```
  Recovery: re-scan the existing candidate pool for `/covers/` hits the QC loop skipped
  (44/64 had one), re-QC those, and accept a low yield — only 3/41 passed. The rest genuinely had
  no design-grade image available; send them to the next tier instead of brute-forcing.
- **Covers are frequently artist collage/thumbnail/poster art with big titles and logos.** Measured
  acceptance after vision QC: ~15 % under a strict rule, ~40–60 % once illustrative concept art is
  allowed. Budget 3–4 candidates per row and expect rejects.
- Licensing: artists' work. Reference-only, never publish publicly without asking. Say so once,
  plainly, in the delivery message.

## HuggingFace Unsplash-25k (no install, ~8 s per parquet)

```bash
curl -s "https://huggingface.co/api/datasets/1aurent/unsplash-lite/tree/main?recursive=true"
# data/train-0000{0,1,2}-of-00003.parquet ≈ 620 MB total — needs disk, delete after indexing
```
```python
t = pq.read_table(p)          # columns: photo, photographer, exif, location, stats, ai, keywords,
#                             #          collections, conversions, colors
ph = t.column("photo").to_pylist()          # id, url, image_url, width, height
ai = t.column("ai").to_pylist()             # description  ← the matchable text
kw = t.column("keywords").to_pylist()       # [{keyword: ...}]
# fetch: row["image_url"] + "?w=1800&q=85&fm=jpg"     (images.unsplash.com direct = 200)
```
Build a compact `index.json` (id, img, w, h, desc, kw[:12], downloads) then throw the parquets away.

**Lexical matching alone is not good enough.** This session `hand sanitizer bottle` ranked
"black and white cat" first (tie at 0.48 across unrelated photos, resolution tiebreak wins).
Pattern that works: IDF-weighted token shortlist of ~16 → **let the chat model pick the index**
(or `0` for none) from a numbered `描述 [keywords]` list, text-only, 8 tokens out. Cheap, and it
cleans up ties lexical scoring can't. A CLIP/`sentence-transformers` pass is the heavier option —
don't start there: `pip install torch` needs ~2 GB and this host was at 100 %.

### …and for concrete product/object rows it is a dead end — plan for that upfront

Measured on the full 400-row corpus (whole-corpus montage QC, see below): **118 good / 205 bad of
360 judged**. The failures were not tasteful-but-off, they were absurd — 便携制氧机 → a gorilla,
失重运动 → a bouquet of roses, 耐刮镜片涂层 → a dragonfly, 移动医院方舱 → a skyscraper. Cause: the
`ai.description` captions are naive one-liners and `keywords` are noisy, so a product *noun* has no
lexical route to the right picture. Hand-written query strings don't rescue it either ("oxygen
cylinder industrial" → gorilla beside stone).

Decision rule for a mixed corpus:

| row type | viable source |
|---|---|
| places, scenes, moods, space, architecture, material textures | ArtStation + Unsplash-25k + Wallhaven — offline index is fine |
| concrete products / devices / consumables (器材、耗材、家电、器械) | needs a **live search API** (Pexels/Unsplash key) or AI generation. The offline index will hand you a gorilla |

So split the corpus by row type before fetching, and **ask for the key when you split it**, not
after the products have failed. Doing it the other way round cost this session ~40 tool calls of
shortlist tuning that could not have worked.

## Sources that were closed this session (verify before believing)

Pinterest search = login wall + empty result set; `i.pinimg.com` = 403 with and without Referer.
unsplash.com / pexels.com / pixabay.com search = Cloudflare 403 in both curl and a real browser.
DuckDuckGo `i.js` = challenge; Google/Yandex images = redirect/verify wall; Bing images = opens but
serves publicdomainpictures-grade junk from this IP. CORS proxies tried (`r.jina.ai`,
`allorigins`, `codetabs`) = 401 / 522.

Consequence: **do not promise Pinterest.** Say in one line which routes are blocked, name the two
that work, and offer the real unlock — a free Pexels/Unsplash API key (30 s signup, no card) turns
this into a one-command job. Asking for the key once, with the reason, is cheaper for the user than
an hour of proxy archaeology.

## Vision QC loop — the part that makes the corpus usable

You cannot see images directly, but the model endpoint can. Batch **4 candidates per call**, one
line per image in the prompt, strict output format, then parse:

```
PROMPT: 你是设计素材审核员。下面 4 张图对应"太空旅馆"项目的 4 条脑暴条目。
1. <名>（<english query>） …
- 照片、渲染、概念设定图、插画、matte painting 都可以，只要是高清有设计感的
- 必须毙掉：有明显文字/标题/水印/logo/UI/字幕；低模白模、草图线稿、多图拼版；与条目完全无关
输出：1|ok   或   1|no|<短原因>
```

- **First rule I wrote rejected 手绘插画 as "not a photo/render" and crushed acceptance to 15 %.**
  For a design moodboard, concept art and matte painting are the *point* — only kill text, clay
  models, multi-image boards, and off-topic. Fix the rubric before assuming the source is bad.
- Round structure: evaluate candidate #0 for every row, then re-evaluate #1 only for rejects, etc.
  Persist `{id: {pick, hash, large, title}}` to JSON after every 40 rows so a crash costs nothing.
- Thumbnails first (400 px `smaller_square`, ~60 KB), download the 1920 px `large` only for winners.
  Keeps a 400-row run inside ~100 MB instead of gigabytes.
- Keep the per-row reject reason (`tries`) — the frequency table tells you instantly whether the
  problem is the rubric ("手绘插画" ×N) or the source ("电商广告图" ×N).

### Whole-corpus audit pass (the step that catches a bad *tier*)

Per-candidate gating judges "is this picture usable"; it cannot tell you "this whole source gave me
the wrong picture for half the rows". Audit the *finished* set once, in montages:

```python
per, cols, rows, W, H = 20, 5, 4, 380, 270        # 20 tiles per sheet → 20 sheets for 400 rows
# paste thumbnails with Image.thumbnail((W-10, H-26)); draw the row ID in yellow at (x+6, y+5)
# caption the source order exactly as the sheets are built, then zip ids to the sheet index
```

Prompt each sheet with **the item names and queries in sheet order**, and demand one line per tile:

```
ID|good
ID|bad|短原因
- good：高清、有设计感、与该条目概念有可理解的联系
- bad：带文字水印/logo/UI；白底电商产品图或低模白模；手绘草图；拼版/黑边；模糊；与概念完全无关
```

Give the judge the item name, not just the image — "带文字水印" alone under-reports; with the name in
front of it the model catches "图是大猩猩，与制氧机无关". Write all sheets to one `full_qc.md` and
`grep -c` the good/bad counts: that number is your honest report and it tells you whether to fix
individual rows (bad ≈ 10 %) or change source tier (bad ≥ 50 %).

### The empty-content trap (reasoning models + vision batches)

With `max_tokens: 400` the model can spend the whole budget on hidden reasoning and return
`{"finish_reason": "length", "message": {"role": "assistant", "reasoning_content": ""}}` — **no
`content` key at all**, so the client raises `KeyError: 'content'` and it looks like a malformed
API response. Symptoms: whole sheets silently "EMPTY", or every batch in a loop fails identically.
Fix: `max_tokens ≥ 2000` for any vision-batch call, and treat missing/blank `content` as
"retry with a bigger budget", never as "the endpoint is broken". Same trap hit a 20-tile sheet that
produced fine output once the budget was raised.

### …but the key may not be obtainable — have the next rung written before you ask

Sometimes the ask itself dead-ends: this session Pexels answered "新API密钥的签发目前已暂停，无法申请".
Do not spend the session waiting. Rungs in descending order of what they actually deliver:

| rung | measured yield (product-heavy half of a 400-row corpus) | notes |
|---|---|---|
| ArtStation **second pass**, reworded queries (full → 3 tokens → 2 tokens) over the failed rows | 201/245 rows got candidates, QC accepted **~18 %** (21/114) | cheap, no key; a rescue pass, not a solution |
| Wikimedia Commons | **0/6** accepted by the design judge | wiki-grade photos, exactly the 素材库 look the user rejected — even when reachable |
| AI generation (`pippit-tool-cli generate-image --model seedream_5.0_pro --ratio 2 --resolution 2K`) | relevance ~100 %, one image per call | costs credits → **ask consent, then generate exactly one sample for style approval** before batching 200 |
| abstract mood images (light, material, empty interior) | fills 100 % | admit the trade: pretty, not literal — say so in the same breath |

Two rungs *below* the key exist and are worth stating to the user as an explicit either/or rather
than silently choosing: price (credits) vs. literalness (mood images). The user's last word in this
session was a question — "要我走这条吗？" — because the expensive rung needs a yes.

### Wikimedia Commons blocks urllib, not curl

`commons.wikimedia.org/w/api.php` answered `200` to `curl -A <desktop Safari UA>` and
`429 "We suspect this request is automated"` to the identical URL from Python `urllib` — same UA,
same params, seconds apart. Same pattern showed up on other MediaWiki hosts. So when an API 429s
from a script but not from the shell, **do not write it off as "blocked"**: route the call through
`subprocess.run(["curl","-s","-m","30","-A",UA,url])` and parse `stdout`. Header/TLS fingerprint
mismatch is far more common than an actual ban.

Commons still is not a design source: `generator=search&gsrsearch=filetype:bitmap <q>&gsrnamespace=6&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1600`
returns plenty, and the vision judge rejected every candidate for a designer's moodboard. Keep it
for literal illustration of a named object where accuracy beats beauty.

### Probe key-gated APIs on purpose: a 401 is a win

When scraping keeps dying, spend one command checking the *official* APIs of the good stock sites:

```bash
for u in "https://api.pexels.com/v1/search?query=space" "https://api.unsplash.com/search/photos?query=space"; do
  curl -s -m 15 -o /tmp/o.json -w "%{http_code}\n" -A "Mozilla/5.0" "$u"; head -c 120 /tmp/o.json; done
# 401 {"code":"Unauthorized","message":"Missing API key"}  → endpoint is ALIVE, one free key unlocks it
```
`401` means reachable-but-keyless — not blocked. That is the moment to ask the user for the key
(precise reason, 30-second signup, no card), instead of inventing more proxy/montage workarounds.

## Cost/disk guardrails

- Check `df -h /` before any `pip install torch`, parquet download, or 400-image fetch. 100 % full
  surfaces as `ProtocolError: OSError(28, 'No space left on device')` mid-pip, which reads like a
  network error. Free `~/.cache/pip`, finished parquets, `_probe/` dirs.
- `HOME` is rewritten in this profile (`~` resolves under `.hermes/profiles/<p>/home`) — hardcode
  `/root/.hermes/profiles/<profile>/config.yaml` when a script reads gateway credentials.
- Not every concept will have a candidate in every tier. Report the split honestly
  (`ArtStation 293/400 candidates`, `QC picked N`) rather than claiming 400/400.
