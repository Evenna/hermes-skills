# Image sources for bulk corpora — probe first, then ladder

> If the audience is a designer and the images must look *designed*, jump to
> `references/design-grade-sources.md` (ArtStation API, Unsplash-25k via HuggingFace, Wallhaven,
> vision-QC rubric). Use this ladder for literal-accuracy entries.

This ladder produces *correct* images, not *beautiful* ones. If the audience is a designer, start at
`references/design-grade-sources.md` instead (ArtStation API, Unsplash-25k via HuggingFace, Wallhaven,
vision-QC rubric, cover-size tricks). Come back here only for literal-accuracy entries.

Everything below was observed from a China-region Tencent Cloud host in late 2026. **All of it is
host- and time-specific.** Status changes weekly; the durable content is the *probe script* and the
*parsers*, not the verdicts. Never hardcode "source X is dead" — run the probe.

## Probe script (run this first, ~20 s)

```python
import urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/121 Safari/537.36'}
tests = [
    'https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?w=200',
    'https://images.pexels.com/photos/2156/sky-earth-space-working.jpg?w=200',
    'https://cdn.pixabay.com/photo/2016/11/29/05/45/astronomy-1867616_640.jpg',
    'https://upload.wikimedia.org/wikipedia/commons/thumb/9/97/The_Earth_seen_from_Apollo_17.jpg/300px-The_Earth_seen_from_Apollo_17.jpg',
    'https://images-assets.nasa.gov/image/as17-148-22727/as17-148-22727~medium.jpg',
    'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrsearch=shampoo&gsrnamespace=6&gsrlimit=2&prop=imageinfo&iiprop=url',
    'https://image.baidu.com/search/acjson?tn=resultjson_com&ipn=rj&ct=201326592&word=shampoo&pn=0&rn=5',
    'https://unsplash.com/napi/search/photos?query=space&per_page=3',
]
for u in tests:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20)
        print(r.status, len(r.read(400)), u[:70])
    except Exception as e:
        print('FAIL', str(e)[:50], u[:70])
```

Read it as: CDN 200 = you can *download*, API 200 = you can *search*. A CDN can be open while its
search API is closed — that combination is useless without a key, which is why search endpoints
must be probed separately.

## Ladder

| Need | Primary | Notes |
|---|---|---|
| Space, science, hardware, orbital scenes, astronauts, Moon/Mars | NASA images-api | Public domain. `media_type=image`. Thumbs `~medium.jpg` (~1024px); `~orig.jpg`/`~large.jpg` when you need more. `title`+`description` give relevance text. |
| Everyday objects, products, hotels, interiors, food, people | Baidu acjson | Chinese queries >> English for object/lifestyle. Malformed JSON (see parser). `fromPageTitle` is a clean relevance signal. |
| Western CC/stock look, places, culture | Wikimedia Commons API | Best quality/licensing when open; commonly IP-throttled (`429 … noc@wikimedia.org`) — treat as opportunistic, never as the backbone. `api.wikimedia.org` shares the same throttle. |
| Quick tag-based CC photos | `api.flickr.com/services/feeds/photos_public.gne?tags=X&format=json&nojsoncallback=1` | No key needed, but relevance is poor (tag soup) and resolution 240/500px. Last resort only. |

## Parsers that matter

### Baidu acjson
```python
t = urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'ignore')
try:
    d = json.loads(t, strict=False)
except Exception:                      # Invalid \escape
    d = json.loads(re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', t), strict=False)
rows = [x for x in d['data'] if x.get('thumbURL')]
```
Useful fields per row: `width`, `height`, `thumbURL`, `middleURL`, `hoverURL`,
`replaceUrl[0].ObjURL` (often the largest), `fromPageTitle` (has `<strong>` tags — strip before
scoring/display), `fromURLHost`.

Scoring: query string + its 2-char grams; `score = sum(g in title)`. Sort by
`(-score, -is_landscape_1k, -width*height)` and take the first candidate whose own id isn't used.

### NASA
```python
u = 'https://images-api.nasa.gov/search?q=%s&media_type=image&page_size=15' % quote(q)
items = json.loads(get(u))['collection']['items']   # it['data'][0]: nasa_id,title,description
thumb = 'https://images-assets.nasa.gov/image/{i}/{i}~medium.jpg'.format(i=nasa_id)
```
Query is effectively AND — long phrases return `[]`. Variants to try per item:
full query → first 3 tokens → first 2 tokens.

## Quality gates (apply regardless of source)

- dedupe by remote id across the entire run;
- after download: `PIL.Image`, reject `w < 600` or `w/h < 0.6`;
- resize to ≤1000–1100 px wide, JPEG `quality=82, optimize=True`;
- store `img`, `img_size`, `img_credit`, `img_src` on the row so the gallery can show provenance;
- final backfill pass over every file — skipped items never get metadata otherwise.

## Licensing honesty

NASA/ESA/Commons = clean to publish. Search-engine scraped images (Baidu) are reference material
only: label them in the gallery footer and tell the user to swap before any public launch. Say this
once, plainly, in the delivery message — don't bury it.
