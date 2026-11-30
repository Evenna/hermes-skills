---
name: diagrams
description: "Umbrella for faithful, deterministic diagrams: dark-themed SVG architecture/cloud/infra diagrams as HTML, hand-drawn Excalidraw JSON (arch/flow/sequence, shareable upload link), and rebuilding a messy/hand-drawn diagram, flowchart, tree or user-journey map into a presentation-grade 16:9/9:16/1:1 PNG via HTML+CSS+Puppeteer with a fit-to-frame loop. Load for 架构图, 流程图, 用户旅程图, 把这个图做得好看/高级一点, 16:9摆放, 和参考图一模一样, excalidraw."
tags: [diagram, architecture, excalidraw, infographic, journey-map, svg, puppeteer, html]
---

# Diagrams (umbrella)

Use when layout must be exact (nodes, connectors, labels) — not an AI-illustrated image (for that use `baoyu-infographic`). Pick the style:

| Style | Reference | Support files |
|---|---|---|
| Dark SVG architecture / infra diagram in an HTML page | `references/architecture-diagram.md` | `templates/architecture-template.html` |
| Hand-drawn Excalidraw `.excalidraw` JSON + shareable link | `references/excalidraw.md` | `references/examples.md`, `references/colors.md`, `references/dark-mode.md`, `scripts/upload.py` |
| Rebuild a user-supplied diagram into polished single PNG (HTML+CSS → Puppeteer 2×) | `references/html-diagram-infographic.md` | `scripts/shot.js`, `scripts/fit_probe.js`, `references/reference-image-analysis.md` |

## Shared rules
1. **Transcribe every node/label/branch from the source first** — a missing branch is the #1 failure.
2. Fixed canvas (e.g. 1920×1080), CSS grid/flex, unified connector style; screenshot at `deviceScaleFactor:2`.
3. **Fit-to-frame loop**: iterate until `scrollHeight === targetHeight` and every panel has `scrollHeight <= clientHeight` (`overflow:hidden` clips silently).
4. For "和参考图一模一样": read the reference image (vision via gateway, else PIL pixel-sampling) before writing CSS.
5. Deliver PNG via `MEDIA:`; HTML pages via GitHub Pages link.
