# Verify the real design case BEFORE writing (and keep 配图 consistent)

## Why this file exists
A full Evans-grounded essay was written from a *remembered* narrative (黑场呼吸光点 → 故障 ERROR → 数据流 → 相遇) that turned out to be a completely different design from the user's actual 答辩定稿. The instructor wrote/supervised the real project — a mismatched narrative is caught on sight. The whole essay was scrapped and rewritten from the real 答辩 content. Memory of a long-running project drifts; treat it as a lead, not a fact.

## Rule
Before writing ANY paragraph grounded in the user's real design (Evans 毕设), obtain and read the authoritative final artifact. Ask the user to point you at it, or fetch the file they already uploaded. Only then write.

## Recovering content from the user's real artifact

### A Keynote `.key` file (what the user actually uploaded)
`.key` is a zip bundle. To recover real text + usable figures, cross-check THREE sources — no single one is clean:
1. **unzip** → `Data/` holds the embedded images (dozens of PNG/JPG — the real slide visuals), `Index/Slide-*.iwa` holds compressed text (IWA/snappy — painful to decode, don't bother).
2. **libreoffice `--convert-to pdf`** the `.key` → a PDF. Text extraction from it is usually garbage (embedded-font damage) and OCR of that PDF is noisy — but it confirms slide order/layout.
3. **tesseract OCR** (`chi_sim+eng`) on the slide PNGs (pdftoppm the libreoffice PDF) → recovers the real on-slide Chinese text. Noisy but readable enough to reconstruct the true narrative, concepts, 场景, 命题.

### Cross-check against the project's own HTML deck (cleanest text source)
If the project has a web 答辩 deck in a repo (e.g. `evans-home/deck/` — HTML slides), extract text straight from the HTML source. This is far cleaner than OCR and is the authoritative wording. Use it to correct OCR errors.

## Who wrote the assignment? Read the `.doc`/Office author metadata
The handout `.doc`'s OLE SummaryInformation stream carries the real author id. This session the作业要求.doc author was `tangdl` → 唐林涛 himself, confirming the 作业是导师亲自出的（不是助教转发），which sets the register (写给出题的导师本人看) and raises the bar on citing his own lectures/books accurately. Read it with python-`olefile`:
```python
import olefile
ole = olefile.OleFileIO('作业要求.doc')
md = ole.get_metadata()
print(md.author, md.last_saved_by, md.create_time)  # author bytes -> decode gbk/utf-16
```
Also re-read the handout body for the exact word-floor wording (\"500字以上\" vs \"500字\"), due date, size cap, 配图/引用 rules — never trust remembered numbers. The body text of an old binary `.doc` is recovered via the `WordDocument` OLE stream (utf-16-le, errors=ignore) — see the parent SKILL.md Phase 0.

## Figures must match the body 图文一致
The user's hard rule: 配图 must correspond to the text, or the instructor spots the mismatch instantly.
- Render the REAL slides to clean PNGs. If there's an HTML deck, screenshot it with playwright at high res (1920×1080 scale 2) — pixel-clean, beats OCR-grade images from the `.key`→PDF path.
- **OCR your chosen figures and confirm the on-slide text matches the 图注 and the body claim** before embedding. (A quick tesseract pass on the final figure PNGs catches a wrong-slide pick.)
- This is a 反思性论文, not a 作品集: embed only 1–3 figures that each carry a specific argument (e.g. 核心命题页 / 分寸感引擎页 / S04-vs-S15 对照页). Caption each with a 图注 tied to the paragraph.
- Embedding in the md→HTML→PDF pipeline: use raw `<figure><img src="relative/path.png"><figcaption>…</figcaption></figure>` blocks (blank line before/after so python-markdown passes them through), add `figure/figure img/figcaption` CSS with `page-break-inside: avoid`, and load the HTML via a `file://` URL whose directory is the image base so relative `src` resolves.

## The real Evans (答辩定稿) — anchor facts
Keep these straight so the essay never drifts back to the wrong version. Core命题: **"真正成熟的代理 AI，应以『选择不做什么』作为更高一阶的能力衡量。"** Problem line: 从"让 AI 多做事" → "让 AI 懂得克制 / 选择不说话". Signature concepts: **分寸感引擎 (Tact Engine)** — 唯一职责判断"说/不说"，SCENE+EMOTION+RELATION 加权 → 介入分数，默认"不介入"; **得体卸载 (Graceful Offloading)** — 把"是否应当介入"的判断移出用户注意力. Two showcase 场景: **S04 客厅意外** (老人跌倒，全链路调度 + 叙事化通报) vs **S15 沉默** (介入分数 0.31 < 阈值 0.50，Evans 选择不说话). Theory hinges: 唐林涛 无知对称性 / 相遇; 陈嘉映 良好生活≠感觉良好. Full detail lives in MEMORY — but re-read the artifact anyway, memory drifts.
