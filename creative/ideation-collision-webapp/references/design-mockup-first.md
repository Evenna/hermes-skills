# Mockup-first redesign (gpt-image-2 edits + vision self-check)

Use this when the user has rejected a visual direction at least twice ("还是好丑"), or asks to see the design as images before any code.

## 1. Capture the live states (puppeteer)
- 1440x900 viewport, live URL with `?v=`. Wait about 1.5s after networkidle0.
- Take `ref-home.png`.
- For each shape kind: find the tile nearest the pan that is fully on screen and not `.minor`, then double-click it (two clicks about 100ms apart). Wait 1.5s, take `ref-<kind>.png`, then double-click again to collapse it.
- Script shape: /tmp/sc/shot.js from the space-cook session (pick the nearest tile with the same filter as t13).

## 2. Generate mockups (Venus gateway)
- Read `base_url` and `api_key` from `~/.hermes/profiles/yiwen/config.yaml` → `model:`.
- Endpoint: `POST {base}/images/edits`, multipart. Fields: `model=gpt-image-2`, `size=1536x1024`, `n=1`, and the file sent as `image[]`=screenshot. Each call takes about 50s; 3 in parallel works.
- Shared prompt block. Describe:
  - the app (title, warm #faf7f3 canvas, central pan with a Cook button)
  - the 4 shapes and their zones: circle = 未来信号 (blue), octagon = 可借鉴的机制 (green), capsule = 人群与情境 (plum), pointed ribbon = 需求与挑战 (terracotta)
  - the style target, e.g. "iOS 26 Liquid Glass, truly clear, thin specular rim, NOT milky"
  - "crisp Chinese text"
  - "Use the attached screenshot only as reference for content and layout; redesign it to look much more refined"
- Make one mockup per concern:
  - **A**: canvas overview with the redesigned zone titles in the corners.
  - **B**: one card opened in place, neighbours pushed aside, pan slid away. Spell out the full content hierarchy: category chip, title, question, labelled sections, tag pills, 可搭配 chips, 加入锅中 button, 双击收起.
  - **C**: a 2x2 spec sheet showing how each shape opens while keeping its shape.
- To refine a mockup, feed it back into `/images/edits` with only the fixes.

## 3. Vision self-check
- `/chat/completions` with the session model. Send the image as a base64 JPEG `image_url`.
- Ask in Chinese for under 120 characters covering: layout, whether the glass looks clear, whether the Chinese text is clean (no garbled characters), and obvious defects.
- Observed on the first pass:
  - The glass still came out milky or heavy.
  - Small text was too small.
  - A count badge contradicted the pan contents.
  - Edge cards were cropped.
  - The ribbon lost its background image.
  - The capsule had a hard cut between photo and glass.

  Put these fixes into the next prompt up front.

## 3b. "多给我试几种效果，我来选" → a style menu of about 6 directions
When the user says the look need not stay glass and asks for several options, render the SAME content in every option so the comparison is fair. Make one image per style, each showing all 4 shapes opened (the 2x2 sheet), using fixed sample content (e.g. 脑机接口走向日常 / 盘式录音机 / 深夜独居的护士 / 便利 ↔ 隐私). Directions used in the space-cook session:
1. 杂志编辑 (editorial serif + hairlines)
2. 档案标本卡 (museum specimen / archive card)
3. 翻面卡片 (the whole card flips to the zone colour with white text)
4. 抽屉展开 (the shape stays its original size, an info sheet slides out beside it)
5. Bento 信息格
6. 暗色沉浸

Generate them with one loop script (gen2.py style), then convert to JPG under ASCII names (`open-style-N.jpg`). Name each style in one line when you send them. Keep the parts the user already approved (e.g. the corner glass titles) unchanged in every option. Once the user picks or combines styles, implement right away without asking for confirmation again.

## 4. Deliver
- Send each mockup as MEDIA with a one-line description and its known flaws, plus one question: "哪张方向对 / 哪里要改".
- Keep the files under ASCII paths (/tmp/sc/mock/*.png).
- Don't port to code until the user picks a direction. Once they do, rebuild that design 1:1, element by element.
