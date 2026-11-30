---
name: ai-education-content-funnel
description: "Umbrella for AI-education business content that funnels learners toward a paid course: 体验课/workshop instructor scripts, systematic product-usage self-study courses (系统实战课, 讲师教案) rendered to a GitHub Pages site, and content-account research + batch production (小红书/B站/YouTube/抖音/公众号 viral-ecosystem report, 每日技巧/工具组合技 series). Load for 体验课脚本, 讲师脚本, 帮我做一套X教学课程, 太浅像体验课, 做账号/调研爆款/批量内容, 每日Agent技巧."
tags: [course, funnel, 体验课, curriculum, content-strategy, xiaohongshu, bilibili, gongzhonghao, evenna, mantai]
---

# AI Education Content Funnel (umbrella)

The user (Evenna) runs AI-education work (曼塔 AI / Agent / Vibe Coding courses). Three deliverable types share one funnel: **content account → 体验课 → 正课 (systematic course)**. Pick the stage, then open its playbook.

| Stage / ask | Reference |
|---|---|
| Account research + publishable content batch (爆款生态调研, 每日技巧 series, 工具组合技) | `references/content-account-research-and-production.md` (+ `references/daily-tips-content-engine.md`, `references/tool-combo-content-engine.md`, `references/ai-agent-niche-benchmarks.md`, `references/kepu-longform-script-craft.md`) |
| 体验课 / workshop instructor script (live, converts to 正课) | `references/ai-course-funnel-script.md` (+ `references/mantai-vibecoding-example.md`) |
| Systematic "how to use PRODUCT X" course + 讲师完整教案 | `references/product-usage-course-builder.md` (+ `templates/build_jiaoan_spa.py`) |

## Shared rules
1. **真实不编造** — every creator handle, follower count, case, feature, price must be real or hedged (量级 / 以官网为准 / 〔待填真实值〕). Award-winning showcase sites are mostly hand-built by studios — never label them "vibe-coded"; frame them as 天花板.
2. **Ground in official sources** — mine the product's official site/docs directly with `curl`/browser (server search engines are walled; see `china-web-search`).
3. **Depth over taster** — a systematic course is ~6 modules × ~24 lessons + appendices, each lesson with methodology + pitfalls + exercise. "太浅" → add depth per lesson, not more lessons.
4. **Funnel arc** for live classes: hands-on project with 3-minute screenshottable payoff → iteration "改哪说哪" wow loop → 案例(惊叹)→背书(信任)→变现(心动)→CTA(行动).
5. **Content ratio** 科普 : 技巧 : 转化 ≈ 2 : 6.5 : 1.5; numbered series (#1, #2…) preview the course TOC.
6. **Build in many files, merge later** (never one huge `write_file`); render to one dark HTML page and deploy to GitHub Pages for a clickable link (`static-page-github-pages`). Verify 200.

Related: `ai-kepu-oral-script` (single 口播稿 craft), `xiaohongshu` (platform mechanics), `interactive-explainer` (single teaching web page), `daily-ai-wechat-article`.
