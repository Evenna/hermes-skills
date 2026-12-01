# Hermes Agent 技能库

个人技能库快照，共 **62 个技能**，分布在 **18 个分类**。

每个技能是一个目录，核心是 `SKILL.md`（YAML frontmatter + 步骤/pitfalls/验证），可附带 `references/`、`scripts/`、`templates/`、`assets/`。

## 目录

- [creative](#creative) — 32 个
- [software-development](#software-development) — 6 个
- [video](#video) — 3 个
- [devops](#devops) — 3 个
- [research](#research) — 3 个
- [github](#github) — 2 个
- [productivity](#productivity) — 2 个
- [apple](#apple) — 1 个
- [autonomous-ai-agents](#autonomous-ai-agents) — 1 个
- [business-story-hook](#business-story-hook) — 1 个
- [dogfood](#dogfood) — 1 个
- [media](#media) — 1 个
- [mlops-inference](#mlops-inference) — 1 个
- [note-taking](#note-taking) — 1 个
- [xiaohongshu](#xiaohongshu) — 1 个
- [xyq-short-drama-skill](#xyq-short-drama-skill) — 1 个
- [xyq-skill](#xyq-skill) — 1 个
- [yuanbao](#yuanbao) — 1 个

## creative

| 技能 | 说明 | 路径 |
|---|---|---|
| **ai-education-content-funnel** | Umbrella for AI-education business content that funnels learners toward a paid course: 体验课/workshop instructor scripts, systematic product-usage self-study courses (系统实战课, 讲师教案) … | `creative/ai-education-content-funnel/` |
| **ai-kepu-oral-script** | Write AI/tech 口播稿 (spoken-word explainer scripts) for beginners (小白) — the recurring "讲透一个 AI 认知差" video-narration piece for Evenna/张一文's Agent series. This is the SCRIPT-WRITING… | `creative/ai-kepu-oral-script/` |
| **ai-video-production-guide** | 为品牌宣传片/短片输出完整AI制作方案文档：生图清单 + 视频生成Prompt + 剪辑后期方案（UI浮层代码 + 字幕 + 转场 + 音频 + ChatCut指令）。 | `creative/ai-video-production-guide/` |
| **ascii-video** | ASCII video: convert video/audio to colored ASCII MP4/GIF. | `creative/ascii-video/` |
| **baoyu-article-illustrator** | Article illustrations: type × style × palette consistency. | `creative/baoyu-article-illustrator/` |
| **baoyu-comic** | Knowledge comics (知识漫画): educational, biography, tutorial. | `creative/baoyu-comic/` |
| **baoyu-infographic** | Infographics: 21 layouts x 21 styles (信息图, 可视化). | `creative/baoyu-infographic/` |
| **claude-design** | Design one-off HTML artifacts (landing, deck, prototype). | `creative/claude-design/` |
| **cleo-rhythm-script** | 把一段口播稿或一个主题，重排成「Cleo Abram（Huge If True）式节奏」的 4 分钟短视频： 先出五章结构的重排稿，再出逐段剪辑脚本表（时间码 / 口播 / 画面 / 真实素材出处与插法 / 屏幕文字+字体+字号+位置 / 动画 / 音效音乐），最后用 pacing_check.py 跑分自查。 触发语：「按 Cleo 的节奏改成 4 分… | `creative/cleo-rhythm-script/` |
| **comfyui** | Generate images, video, and audio with ComfyUI — install, launch, manage nodes/models, run workflows with parameter injection. Uses the official comfy-cli for lifecycle and direc… | `creative/comfyui/` |
| **d3js** | D3.js data-driven SVG/Canvas visualizations: scales, axes, shapes, transitions, force layout. | `creative/d3js/` |
| **daily-ai-wechat-article** | 每日自动生产一篇 AI 相关公众号文章并发布到草稿箱。选题用 web_search 检索最新 AI 热点，文章大白话有逻辑有思考，配小黑风格插图 + 像素风封面（全部用小云雀 xyq pippit-tool-cli generate-image 直出，不再用 Mantai），结尾加课程广告 banner 和微信二维码 banner，通过 wenyan-c… | `creative/daily-ai-wechat-article/` |
| **diagrams** | Umbrella for faithful, deterministic diagrams: dark-themed SVG architecture/cloud/infra diagrams as HTML, hand-drawn Excalidraw JSON (arch/flow/sequence, shareable upload link), … | `creative/diagrams/` |
| **gsap-animation** | Web animation libraries: GSAP, Anime.js, CSS keyframes, Framer Motion, and AI-style effects. Covers timelines, ScrollTrigger, stagger, React integration. | `creative/gsap-animation/` |
| **humanizer** | Humanize text: strip AI-isms and add real voice. | `creative/humanizer/` |
| **ideation-collision-webapp** | Build interactive "collision / brainstorm" web apps where the user drags items from two corpus columns into a center "mixer" and hits a generate button ("cook"/"collide"/"摇一摇") t… | `creative/ideation-collision-webapp/` |
| **image-to-dxf** | Convert raster images (PNG/JPG) to DXF vector files via edge detection and contour extraction. | `creative/image-to-dxf/` |
| **interactive-explainer** | Build beginner-friendly interactive explainer / courseware web pages: split-pane demo + zero-code analogies + animated canvas diagrams + copy-paste AI prompts. For teaching tech … | `creative/interactive-explainer/` |
| **koubo-script-storyboard** | 口播稿 + 详细分镜一条龙（Skill ①）。用户给一篇稿子或只给一个主题 → 改成 Cleo Abram 式 有钩子、中文顺、有人味、有干货的口播稿 → 自动出「逐镜十一件套」执行级分镜（横屏或竖屏）， 格式可直接喂给 Skill ② koubo-motion-edit 做成片。 触发语：「帮我把稿子改成口播」「按那个博主的风格改」「给这个主题写口播稿… | `creative/koubo-script-storyboard/` |
| **manim-video** | Manim CE animations: 3Blue1Brown math/algo videos. | `creative/manim-video/` |
| **mediapipe-gesture-webgl** | Add MediaPipe Hands camera gesture control to existing WebGL/Canvas projects — fingertip tracking drives particle systems, fluid simulations, or any pointer-based effect. | `creative/mediapipe-gesture-webgl/` |
| **p5js** | p5.js sketches: gen art, shaders, interactive, 3D. | `creative/p5js/` |
| **pixijs** | Pixi.js 2D WebGL renderer: sprites, particles, graphics, filters, game loops. | `creative/pixijs/` |
| **popular-web-designs** | 54 real design systems (Stripe, Linear, Vercel) as HTML/CSS. | `creative/popular-web-designs/` |
| **pretext** | Use when building creative browser demos with @chenglou/pretext — DOM-free text layout for ASCII art, typographic flow around obstacles, text-as-geometry games, kinetic typograph… | `creative/pretext/` |
| **puppeteer-animation-recording** | Record animated web pages (CSS/DOM/SVG/Three.js) as high-resolution video using Puppeteer screenshot sequences + ffmpeg. Works on headless Linux servers with no GPU. | `creative/puppeteer-animation-recording/` |
| **shadcn-ui** | shadcn/ui component library: install, customize, Radix primitives, Tailwind styling. | `creative/shadcn-ui/` |
| **social-publish-pack** | 用户发来一篇口播稿/文章 → 产出多平台(小红书/抖音/B站/视频号)发布包：爆款标题(多候选+公式标注)、简约带emoji的发布文案、分层话题标签、置顶自评、封面字。触发词：爆款标题、发布文案、标签、发社交媒体、引流。 | `creative/social-publish-pack/` |
| **songwriting-and-ai-music** | Music umbrella: songwriting craft, Suno prompts, local generation (HeartMuLa), and audio visualization (songsee). | `creative/songwriting-and-ai-music/` |
| **space-idea-cooking** | SPACE·COOK 点子烹饪引擎：把用户选中的四类卡（未来信号 IE / 人群与情境 SC / 需求与挑战 CH / 可借鉴机制 HT）用一套有论文依据的流程「煮」成 4 个前沿、有趣、能落地的太空旅居设计点子。用于 space-cook 网站 Cooking 后端、未来设计/思辨设计课堂、太空旅馆概念发想；触发词：cooking、煮一下、把这几张卡变… | `creative/space-idea-cooking/` |
| **third-party-ai-tools** | Install, configure, and use third-party AI creative tools (image/video generation platforms) via the `npx skills add` ecosystem and Hermes skill integration. Covers 小云雀 (XYQ/Pipp… | `creative/third-party-ai-tools/` |
| **threejs-react-three-fiber** | Three.js + React Three Fiber 3D scenes: geometry, materials, lighting, animation, shaders. Also covers Canvas 2D sci-fi/archive HUD visual-language work (Evenna / Evans-home dark… | `creative/threejs-react-three-fiber/` |

## software-development

| 技能 | 说明 | 路径 |
|---|---|---|
| **frontend-dev-server** | Start and preview frontend dev servers (Vite, CRA, Next.js) on a remote Linux host. | `software-development/frontend-dev-server/` |
| **spike** | Throwaway experiments to validate an idea before build. | `software-development/spike/` |
| **subagent-driven-development** | Execute plans via delegate_task subagents (2-stage review). | `software-development/subagent-driven-development/` |
| **systematic-debugging** | 4-phase root cause debugging: understand bugs before fixing. | `software-development/systematic-debugging/` |
| **test-driven-development** | TDD: enforce RED-GREEN-REFACTOR, tests before code. | `software-development/test-driven-development/` |
| **writing-plans** | Write implementation plans: bite-sized tasks, paths, code. | `software-development/writing-plans/` |

## video

| 技能 | 说明 | 路径 |
|---|---|---|
| **gbro-collage-broll** | 将约 5 秒口播文稿、观点句或抽象概念做成高级 editorial halftone paper-collage / 半调纸拼贴 B-roll。用户说"collage b-roll""纸拼贴 b-roll""半调拼贴""拼贴风格配画面""用这段文稿做拼贴动画""gbro-collage-broll"，或希望把一句文稿转成拼贴视觉隐喻时，必须使用此 ski… | `video/gbro-collage-broll/` |
| **kepu-video-maker** | Convert an article or topic into a short, engaging educational vertical video (科普短视频) under 2 minutes. Full pipeline: hook-driven script writing (<2min, no jargon), TTS (local Qw… | `video/kepu-video-maker/` |
| **koubo-motion-edit** | 按分镜把口播做成横屏(1920×1080)或竖屏(1080×1920)动画成片（Skill ②）：上网找真实素材、 代码动画(确定性 seek 引擎 + puppeteer 逐帧渲染)、卡口播关键词、设计转场、配 BGM + 音效、 混音出 MP4、出分镜网页 + src。默认 FDE 暗色高级风。 触发语：「按分镜做成片」「做成横屏/竖屏动画」「像小豆… | 已迁到独立仓：[Evenna/koubo](https://github.com/Evenna/koubo) · `skills/koubo-motion-edit/` |
| **talking-head-motion-edit** | 把真人口播视频（talking head）和 motion 动画合成一条片子：口播全屏/分屏/画中画/字在人身后/纯动画五种版式交替，动画只放在人物周围；含 DOM+CSS3D 逐帧渲染引擎、版式 QA、带逐镜分镜表的 GitHub Pages 交付页。用户说「口播视频剪辑/给口播配动画/我有口播要剪」时使用。 | `video/talking-head-motion-edit/` |

## devops

| 技能 | 说明 | 路径 |
|---|---|---|
| **kanban-orchestrator** | Kanban multi-agent umbrella: orchestrator decomposition playbook + worker pitfalls/examples. Load for either role. | `devops/kanban-orchestrator/` |
| **messaging-gateway-troubleshooting** | Diagnose "bot doesn't respond" / "message not received" on Hermes messaging gateways (Discord threads/子区, channels, mentions, delivery). Use when the user says @bot gets no react… | `devops/messaging-gateway-troubleshooting/` |
| **static-page-github-pages** | Build a standalone static HTML page (product intro / dossier / one-pager, often embedding screenshots) and deploy it to GitHub Pages, then verify live. Covers the Pages-source-sw… | `devops/static-page-github-pages/` |

## research

| 技能 | 说明 | 路径 |
|---|---|---|
| **china-web-search** | Web search and content retrieval from this China-based server where Bing/DuckDuckGo/Google/Baidu are blocked or captcha-walled. Use Sogou direct-curl for search, official-domain … | `research/china-web-search/` |
| **research-paper-writing** | Write ML papers for NeurIPS/ICML/ICLR: design→submit. | `research/research-paper-writing/` |
| **visual-corpus-pipeline** | Build large reference corpora (N categories × M items, 100–400+ rows) with real images — author the text in chunks, source images programmatically (ArtStation / Unsplash-25k / NA… | `research/visual-corpus-pipeline/` |

## github

| 技能 | 说明 | 路径 |
|---|---|---|
| **github-code-review** | Review PRs: diffs, inline comments via gh or REST. | `github/github-code-review/` |
| **github-repo-management** | Clone/create/fork repos; manage remotes, releases. | `github/github-repo-management/` |

## productivity

| 技能 | 说明 | 路径 |
|---|---|---|
| **chinese-professional-writing** | Umbrella for serious long-form Chinese writing deliverables for Evenna/张一文: 竞赛开题报告/企业命题方案, 展览/装置文案, 课程论文/读书报告 (anti-AI-voice, citation-faithful), HCI research-agenda/publication … | `productivity/chinese-professional-writing/` |
| **html-to-print-output** | Umbrella for rendering hand-authored HTML into static deliverables: multi-page selectable-text PDFs (headless Chromium --print-to-pdf, @page CSS, CJK fonts) and print-ready physi… | `productivity/html-to-print-output/` |

## apple

| 技能 | 说明 | 路径 |
|---|---|---|
| **apple-ecosystem** | macOS Apple tools: Notes (memo), Reminders (remindctl), iMessage (imsg), Find My (AppleScript), desktop automation (computer_use). | `apple/apple-ecosystem/` |

## autonomous-ai-agents

| 技能 | 说明 | 路径 |
|---|---|---|
| **hermes-agent** | Configure, extend, or contribute to Hermes Agent. | `autonomous-ai-agents/hermes-agent/` |

## business-story-hook

| 技能 | 说明 | 路径 |
|---|---|---|
| **business-story-hook** | 帮助产品设计师/创业者用"钩子+电梯演讲"等套路化方法快速讲清一个产品/方案的**商业故事**，并内置**一页式方案共创画布的完整设计推理逻辑**（S 故事卡→T 任务卡→M 时刻卡→A 能力卡卡片链、三路径探索、六步服务闭环、红卡压力测试、事实/假设分离、试点验证）。 内置清华 MBA 具身智能俱乐部"AI 养老共创工作坊"的 18 张清华来源痛点卡片… | `business-story-hook/` |

## dogfood

| 技能 | 说明 | 路径 |
|---|---|---|
| **dogfood** | Exploratory QA of web apps: find bugs, evidence, reports. | `dogfood/` |

## media

| 技能 | 说明 | 路径 |
|---|---|---|
| **gif-search** | Search/download GIFs from Tenor via curl + jq. | `media/gif-search/` |

## mlops-inference

| 技能 | 说明 | 路径 |
|---|---|---|
| **offline-edge-rag** | Build an OFFLINE retrieval-augmented Q&A program for resource-constrained edge/NPU hardware (RK3588, Jetson, phones) with NO heavy deps (no faiss/torch/sentence-transformers/jieb… | `mlops-inference/offline-edge-rag/` |

## note-taking

| 技能 | 说明 | 路径 |
|---|---|---|
| **memory-curation** | Keep the Hermes `memory` store a continuously-curated, priority-sorted runbook instead of an ever-growing log. Load when the memory store is near its char cap (>80%), when saving… | `note-taking/memory-curation/` |

## xiaohongshu

| 技能 | 说明 | 路径 |
|---|---|---|
| **xiaohongshu** | Xiaohongshu (小红书/RedNote) content creation, account operation, and publishing workflows. | `xiaohongshu/` |

## xyq-short-drama-skill

| 技能 | 说明 | 路径 |
|---|---|---|
| **xyq-short-drama-skill** | 使用 pippit-tool-cli 的短剧场景能力提交和查询短剧创作任务。覆盖短剧生成、续写、改写、剧情扩展、人物设定、分集草稿、世界观设定、会话文件获取、文件资源下载等创作场景。当用户要求创作短剧、写短剧剧本、续写故事、修改剧情、补充角色设定、查询短剧任务进展、获取短剧会话文件或下载短剧文件资源，或提到 pippit-tool-cli short-d… | `xyq-short-drama-skill/` |

## xyq-skill

| 技能 | 说明 | 路径 |
|---|---|---|
| **xyq-skill** | 通过小云雀的 AI 能力进行综合创作，支持生成和编辑图片/视频，并在用户明确要求图片或视频模型直出、指定图片或视频模型或直接调用 CLI 时使用 pippit-tool-cli generate-image / generate-video；用户要求视频超分、提升视频清晰度、擦字幕或去字幕时，使用 video-super-resolution / era… | `xyq-skill/` |

## yuanbao

| 技能 | 说明 | 路径 |
|---|---|---|
| **yuanbao** | Yuanbao (元宝) groups: @mention users, query info/members. | `yuanbao/` |
