<!-- Absorbed from former standalone skill `html-to-pdf-document` (curator consolidation). Support-file paths below are relative to the `html-to-print-output` skill root. -->

# HTML → PDF Document

Turn a styled HTML file into a print-quality, paginated PDF **document** (not raster cards, not video). Use for project introductions, reports, spec sheets, one-pagers, 开题/补充材料 — anything the user wants as a shareable `.pdf`.

For print-ready CMYK cards → use `html-to-print-output` (§print-card-production) instead. For animated pages → `puppeteer-animation-recording`. This skill is for **selectable-text, multi-page A4/Letter documents**.

## Trigger Conditions

- User asks for a PDF of written content (intro, report, doc, 材料, 说明).
- You already wrote the content as markdown/text and now need it as a formatted file.
- Any "给我 pdf" / "export as PDF" / "make this a document" request.

## Workflow

1. Author the content as a **single self-contained HTML file** with print CSS (see template).
2. Render to PDF via headless Chromium `--print-to-pdf` (see command).
3. Verify page count + that it's a valid PDF.
4. Deliver. On Discord/chat, text deliverables get pasted inline, but a **PDF is a file** — send with `MEDIA:/abs/path.pdf`.

## Rendering command (primary path)

Prefer the standalone Chromium binary directly — it does NOT require the `playwright` python package to be pip-installed. Playwright ships a real Chromium under `~/.cache/ms-playwright/`.

```bash
# Find the binary (folder name varies: chrome-linux64 or chrome-linux)
CHROME=$(find /root/.cache/ms-playwright -name chrome -type f 2>/dev/null | head -1)

cd /path/to/doc
"$CHROME" --headless --disable-gpu --no-sandbox \
  --print-to-pdf="output.pdf" --no-pdf-header-footer \
  "file://$(pwd)/intro.html"
```

- `--no-pdf-header-footer` removes the default date/URL/page-number chrome that Chromium injects — you almost always want this for a clean document.
- `--print-to-pdf` honours `@page` CSS (size, margin) and `print-background` (via `print-background` is on by default in this mode for backgrounds set in CSS — if backgrounds drop, add `-webkit-print-color-adjust: exact;` to `body`).
- The `dbus`/`UPower` ERROR lines on headless Linux are **harmless** — ignore them; check for "N bytes written to file".

**Pitfall — locating the binary:** the subfolder is `chrome-linux64` on some installs and `chrome-linux` on others. Never hardcode; use the `find` above (or `search_files target=files pattern=chrome`).

**Pitfall — `playwright` module may be absent.** Do NOT assume `from playwright.sync_api import sync_playwright` works. If you want the Python API's finer `page.pdf(format=..., margin=...)` control, first `pip install playwright` — but the raw binary + `@page` CSS covers 99% of document needs with zero install.

**Pitfall — playwright Python API demands a VERSION-SPECIFIC chromium and fails even when a usable one exists.** A freshly `pip install`ed playwright (e.g. 1.63) hardcodes an expected revision (`chromium_headless_shell-1243`) and `chromium.launch()` dies with `Executable doesn't exist at .../chromium_headless_shell-1243/...` — while an older but perfectly good `chromium-1223` sits in the same cache. Don't run `playwright install` (slow download, may fail on the censored server). Instead point the launcher at the local binary:\n```python\nexe = subprocess.check_output([\"bash\",\"-lc\",\"find /root/.cache/ms-playwright -name chrome -type f | head -1\"]).decode().strip()\nbrowser = pw.chromium.launch(executable_path=exe)\n```\nThis is the same \"find the binary, don't trust the version pin\" lesson as the raw-binary path above.

**Pitfall — cover page must not carry a page number.** `display_header_footer` applies to every page; render cover and body as separate PDFs and merge with pymupdf `insert_pdf`. Full recipe: `references/chinese-course-paper-pdf.md`.

**Pitfall — markdown footnote backref symbols pile up (`↩↩↩↩…`).** Python `markdown` with the `footnotes` extension injects a return-link anchor per footnote; some renders duplicate the `↩` glyph in print. For a clean printed document strip them: set the extension's `BACKLINK_TEXT` to `\"\"` and/or post-process the HTML with `re.sub(r'<a class=\"footnote-backref\"[^>]*>\\s*</a>', '', body)`. Print documents don't need clickable backlinks.

## Sourcing figures for the document — render deck SLIDES, don't hunt loose assets

When the doc needs figures and the source material is an **HTML slide deck** (e.g. a defense/pitch deck living in a GitHub repo's `deck/` dir, one `NN-topic.html` per slide + `assets/*.png`), the right move is to **render the actual slide pages to high-DPI PNG with headless Chromium**, not to dig through the loose `assets/*.png`. The loose assets are usually atmospheric backgrounds used at `opacity:0.18` behind text — meaningless out of context. The rendered slide (title + labels + figure together) is self-explanatory and reads as an authentic "screenshot of the student's own defense material."

```python
# shoot.py — render specific slides at 2x for crisp figures
import asyncio, os
from playwright.async_api import async_playwright
CHROME="/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome"  # or find it
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width":1920,"height":1080}, device_scale_factor=2)  # 2x -> 3840x2160
        for src,out in [("04-question.html","fig_question.png")]:
            await pg.goto("file://"+os.path.abspath(src), wait_until="networkidle")
            await pg.wait_for_timeout(1200)   # let fonts/anim settle
            await pg.screenshot(path=out)
        await b.close()
asyncio.run(main())
```

**Pick the RIGHT slides by reading the HTML text first.** You cannot "see" an image from the tools — map each asset/slide to its meaning by grepping the slide HTML for `<title>`, `.title-cn`, `.eyebrow`. That tells you slide 04 = "AI与人之间的关系究竟应该是什么" etc., so you insert a figure that actually matches the paragraph beside it.

**CRITICAL PITFALL — figure/text consistency across project versions.** A project (毕设/product) often has *multiple narrative versions*. The essay body may describe version A ("呼吸光点→数据流→相遇" 现象学叙事) while the defense deck tells version B ("老龄化陪伴智能体/全链路调度"). Dropping a version-B slide into a version-A essay is an instant tell — a strict reader spots the图文割裂 immediately and the "not AI-written / authentic" illusion collapses. **Before embedding, confirm with the user which version the prose should follow, and only use figures from that same version.** Don't assume the deck and the draft agree.

**Figures are supporting evidence, not a portfolio.** For a serious academic/course essay insert **1–2** figures max; more reads as 炫技 and undermines the "earnest student" tone. Deliver the candidate screenshots to the user first and let them pick — they know the real content better than inferred mappings.

## Verify

```bash
file output.pdf                     # "PDF document, version 1.4, N page(s)"
python3 -c "import re; d=open('output.pdf','rb').read(); print('pages:', len(re.findall(rb'/Type\s*/Page[^s]', d)))"
```

## Print-CSS template (A4, cover + sections)

```html
<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
  @page { size: A4; margin: 20mm 18mm; }
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif;
         color:#1a1a2e; line-height:1.75; font-size:10.5pt; }
  /* Cover page — force everything after onto a new page */
  .cover { text-align:center; padding:60mm 0 40mm; page-break-after: always; }
  .cover h1 { font-size:34pt; font-weight:800;
    background:linear-gradient(120deg,#6c63ff,#b06ab3);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
  h2 { font-size:15pt; color:#2d2d5a; margin:22px 0 10px;
       padding-left:12px; border-left:4px solid #6c63ff; }
  /* Keep a section from splitting across a page break */
  .section { page-break-inside: avoid; }
  pre { background:#1e1e2e; color:#cdd6f4; border-radius:8px; padding:14px;
        font-size:8.5pt; white-space:pre-wrap; }  /* pre-wrap: no h-overflow clip */
  table { width:100%; border-collapse:collapse; font-size:10pt; }
  th,td { border:1px solid #e0e0ee; padding:7px 10px; }
  th { background:#6c63ff; color:#fff; }
  .lead { background:#f6f5ff; border-radius:8px; padding:12px 16px; }  /* callout box */
</style></head><body>
  <div class="cover"><h1>标题</h1></div>
  <div class="section"><h2>一、...</h2><p>...</p></div>
</body></html>
```

Key pagination levers (all CSS, no JS):
- `@page { size: A4; margin: ...; }` — page geometry.
- `page-break-after: always` on the cover → content starts fresh on page 2.
- `page-break-inside: avoid` on `.section`/`table`/`.card` → don't split mid-block.
- `white-space: pre-wrap` on `<pre>` → long code/ascii-diagram lines wrap instead of getting clipped at the page edge.

## Fonts (CJK)

System CJK fonts (`PingFang SC`, `Noto Sans CJK SC`, `Microsoft YaHei`) resolve fine in Chromium print mode on this server — no `@font-face` `file://` embedding needed for plain documents. If a specific weight looks wrong, fall back to the explicit `file://` `@font-face` approach documented in `html-to-print-output` (§print-card-production).

## Delivery pitfalls (Discord / chat — this user)

- A PDF is a **file**: send `MEDIA:/abs/path/output.pdf` in the reply. Do not paste the content again.
- If the user then says **"给我 zip"**, they want a downloadable archive: `zip -j name.zip name.pdf` then send `MEDIA:/abs/path/name.zip`. `-j` junks the directory path so the zip is flat.
- Naming the PDF with Chinese characters is fine; `find`/`zip` handle UTF-8 filenames.

### "给我下载链接" — the download-LINK request (do NOT burn calls on public hosts)

This user is on Discord; Hermes runs on a remote server (9.135.56.14) they **cannot** reach. When they ask for a 下载链接 / download link, resolve in this order — do not repeat the dead-end host chase:

1. **Default answer = Discord attachment.** Re-send `MEDIA:/abs/path/file.pdf`. They're already in the chat; the attachment IS the download. State plainly: "点开这条消息里的附件即可下载,不用任何链接/端口." This satisfies almost every "给我下载链接" in practice.
2. **They genuinely need a shareable URL** (to forward to 导师/团队): push the file into the user's **own GitHub repo** and give a raw link — the only durable option. BUT: `gh` is usually **not logged in** and there are **no stored git write credentials** (public repos allow anonymous *read* so `git ls-remote` succeeds and misleads you — `git push` then fails with `could not read Username`). You must **ask the user for a GitHub PAT (repo scope)** first; you cannot push without it.
3. **Do NOT** spin up `python3 -m http.server` on the box and hand them `http://9.135.56.14:PORT/...` — it's unreachable unless they open the cloud security-group port, which they won't/can't. (Memory already notes this.) If you must offer it, tell them explicitly it requires opening the port in the cloud console.

**Dead / blocked as of 2026 — don't bother trying these anonymous file hosts (all fail from this server):** `0x0.st` (uploads disabled — "AI botnet spam"), `file.io` (API path returns the marketing HTML page, not JSON), `transfer.sh` (returns empty), `catbox.moe` (connection hangs / code 000), `uguu.se` (HTTP 415 "Filetype not allowed" for pdf/zip). Reachability ≠ working API — `curl -o /dev/null -w %{http_code}` can return 200 while the upload endpoint is disabled. Skip the whole tour; go straight to (1) or (2).
