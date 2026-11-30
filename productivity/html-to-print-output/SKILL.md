---
name: html-to-print-output
description: "Umbrella for rendering hand-authored HTML into static deliverables: multi-page selectable-text PDFs (headless Chromium --print-to-pdf, @page CSS, CJK fonts) and print-ready physical cards/postcards (mm→px math, Puppeteer at 300dpi, Pillow RGB→CMYK TIFF, GitHub Release delivery for big zips). Load for 给我PDF / export as PDF / 项目介绍文档, 印刷/CMYK/TIFF/300dpi/卡片/明信片, 作品集排版/portfolio 项目页/把项目排成作品集."
tags: [pdf, print, cmyk, tiff, puppeteer, chromium, html, cjk, a4]
---

# HTML → Print / PDF Output (umbrella)

Author content as one self-contained HTML file, then export to a fixed artifact. Choose by output type:

| Output | Reference |
|---|---|
| Multi-page A4/Letter PDF document (report, project intro, 开题/补充材料) | `references/html-to-pdf-document.md` |
| 中文课程论文/读书报告「严格排版」PDF (封面无页码+正文"— n —"页码, 宋体小四1.5倍, 上标引注, 悬挂缩进参考文献; Playwright footer_template + PyMuPDF merge) | `references/chinese-course-paper-pdf.md` |
| Physical print cards (mm dimensions, CMYK TIFF, offset printing) | `references/print-card-production.md` (+ `references/evans-cards-scene-map.md`) |
| 作品集项目页（把一个项目的散料排成几页，对照用户给的参考版式；含盘素材、截交互网页静帧、塌空检查、不编数据） | `references/portfolio-project-spread.md` (+ `references/evans-project-asset-map.md` Evans 毕设素材位置) |

For single-image diagrams/infographics (PNG at 16:9 etc.) → `diagrams` umbrella. For animated pages → `puppeteer-animation-recording`.

## Shared workflow
1. Single HTML file, all fonts local/embedded. CJK: Noto Sans/Serif CJK from `/usr/share/fonts/google-noto-cjk/`; Latin serif: Liberation Serif (Times-compatible).
2. Render headless: PDF → `chrome --headless --print-to-pdf --no-pdf-header-footer` (find the Playwright Chromium binary under `~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome` if the Python module is missing); raster → Puppeteer with `deviceScaleFactor`.
3. Dimension math: `px = mm × (deviceScaleFactor × 96 / 25.4)`.
4. Verify: PDF page count (`pdfinfo`) / image pixel size / CMYK mode (`PIL.Image.open(f).mode == 'CMYK'`). For fixed-height pages also screenshot every `.page` and look at it: an overflow check passes on pages whose bottom third is empty.
   - Playwright can't find its browser when `HOME` is the profile home: prefix the command with `PLAYWRIGHT_BROWSERS_PATH=/root/.cache/ms-playwright`.
   - Match the page ratio to the user's reference before writing `@page` (her portfolio pages are 16:9, not A4).
5. Deliver: files via `MEDIA:/abs/path`; >25MB → GitHub Release asset (upload with curl, not urllib) or Pages link. The user can't open server paths.
