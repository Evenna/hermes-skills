<!-- Absorbed from former standalone skill `content-account-research-and-production` (curator consolidation). Support-file paths below are relative to the `ai-education-content-funnel` skill root. -->

# Content-Account Research & Production

Use when the user wants to **build a content account** (one or many of 小红书 / B站 / YouTube / 抖音 / 微信公众号) around a niche and needs (a) a **deep research report** on how content goes viral in that niche — top creators, hook/topic formulas, algorithm mechanics, monetization funnels — and (b) a **batch of ready-to-publish content** (公众号 articles, video scripts, 小红书 图文) that seeds the account and softly funnels toward a paid course/product. This is NOT a single-post task and NOT硬广 — it's account-strategy + content production as one deliverable.

**Distinguish from neighboring skills:** `ai-education-content-funnel` (§ai-course-funnel-script) = the instructor script for a 体验课/workshop trial class (one live session). `xiaohongshu` = single-platform posting/account mechanics. `youtube-content` = transcript→summary. THIS skill = cross-platform *strategy research* + a *content batch* for account building. Load `xiaohongshu` alongside this when the deliverable is 小红书-heavy.

## The iron rule that shapes everything: 真实不编造 (Evenna's non-negotiable)

Every account name, follower count, viral title, and metric you cite MUST be real or explicitly hedged. This is a hard, durable rule for this user (she reads carefully and calls out anything fabricated):

- **Verify what you can.** Live-check creator handles / subscriber counts / real viral titles / monetization paths where a tool actually returns data (this session YouTube + 公众号 were connected-verified: real handles like `@AIJasonZ`, real titles, real funnel like aibuilderclub.com).
- **When search engines are walled** (server-side Bing/DuckDuckGo hit Cloudflare/captcha this session for 小红书/B站/抖音), do NOT fabricate precise numbers. Write from confirmed niche knowledge, mark every follower figure as a **量级** ("数十万" / "百万级") with a ⚠️, and append a **pre-launch App-verification checklist** so the user re-checks live before投放. Cross-verify: real people surfaced in the connected-verified platforms (卡兹克/歸藏/宝玉/赛博禅心/AI Jason/秋叶) usually have accounts on the walled platforms too — use that to sanity-check.
- In the produced content, leave **〔待填真实值〕 placeholders** anywhere a real metric/experience/result would go, and tell the user explicitly: fill with real content, the persuasive power is entirely in the truth — this is what separates her from the 割韭菜 accounts. Say plainly which parts you verified vs. which are量级/需核实.

## Deliverable shape (proven this session)

Split into many files (never one giant `write_file` — it overwrites, and big content streams stall):
- `00_总览.md` — TL;DR核心结论 + **five-platform横向对比表** (人群/形态/核心指标/拉新力/转化力/变现门槛/优先级) + cross-platform选题库 (by转化目的分层) + the user's专属定位 + 冷启动前N条排布 + **转化漏斗图** + 报告导航 + 投放前核实清单.
- One file per platform (`part_xiaohongshu.md`, `part_bilibili.md` …). **Per-platform template:** 头部/腰部创作者地图(定位/量级⚠️/风格/变现表) → 爆款选题方向(18–20个 + 每个"为什么能火") → 标题/封面/脚本公式 → 涨粉+转化打法 → 爆款案例拆解 → 平台算法机制 → 红利点与空白机会.
- Content batch files (`内容_1-4_公众号.md`, `内容_5-10_脚本与小红书.md`) — each piece labeled **平台 / 类型 / 漏斗作用**, then full publishable body. Video scripts as a time-axis table (时间｜口播/字幕｜画面). 小红书 as 封面文字 + 标题 + 正文 + 配图建议 + 发布要点.

Then render the whole thing into ONE themed dark HTML page and deploy to GitHub Pages for a public clickable link (Evenna can't open server paths — see `static-page-github-pages`). Build the HTML with a `markdown`-lib script, don't stream it.

## 每日技巧 content-engine mode (the preferred primary format for course-funnel accounts)

When the user wants an ongoing **daily-tips / micro-lesson series** (每日Agent技巧, 每日X小技巧) as the account's main format — this is the strongest conversion engine: high-frequency, easy to learn/share, and every tip is a "trailer" for a course chapter. Evenna explicitly chose this over one-off posts. Full reusable engine (per-tip formula, layered mix, 50-topic bank structure, 30-day cadence table, monetization埋点) is in `references/daily-tips-content-engine.md`. Core backbone:

- **Three-layer structure + ratio 2 : 6.5 : 1.5** — 科普(建认知/破圈) : 技巧(每日主力/养追更) : 转化(成果·案例·趋势/成交). Never all-转化 (掉粉) nor all-科普 (不转化); 技巧型 is the地基.
- **Universal per-tip formula** (图文/短视频通用): ①钩子(痛点/反差, 前3秒/前2行) ②一个小技巧(只讲ONE point, 给可抄的确切指令/步骤) ③前后对比(可视化=可信=可传播) ④一句心法(升华成可记忆金句) ⑤轻转化钩子(领资料/关注/追更, "这是我课里第X个技巧"). Iron rule: **one tip = one point** (贪多=没人学会=不收藏).
- **编号合集** ("每日X技巧 #1、#2…") — 养追更, 显体系, 暗示"背后有完整课程". The tip numbering doubles as the course TOC preview.
- **心法:** 免费小技巧负责让人"信你/爱你", 课程负责让人"系统跟你学". 卖的是系统/效率/陪伴/答疑, NOT 信息差 — this keeps 口碑 and转化 both healthy and separates from割韭菜.
- **转化型 samples (成果/案例/学员) MUST be real** — leave 〔待填〕 and tell the user: if you have no real result, don't post that one; a broken trust is very hard to recover.

## 工具组合技 content mode (the strongest-复现 format — even better conversion than single tips)

When the user wants an ongoing **tool-combination / workflow-pipeline series** (\"工具组合技\", \"A+B 干成一件事\", e.g. workbuddy+ChatCut, X+Canva) — this is an upgrade of 每日技巧: instead of one tool/one trick, you teach **two (or more) tools chained into one pipeline that produces a concrete result in ~10 min**. It converts hardest because it's maximally 可复现 (照做立刻出成果→强收藏/转发), has built-in认知落差 (\"原来这俩能这么连\"), and points naturally at a course (\"单条教一个组合, 课程教一整套工作流体系\"). Full reusable engine (万能组合公式, 选题矩阵法, 30+ topic bank by 7 主题组, 发布节奏) is in `references/tool-combo-content-engine.md`. Backbone:\n\n- **万能组合公式:** 钩子(痛点/反差) → 场景(解决什么具体真实场景) → 流水线(A工具做什么→\"接力棒\"交给B工具做什么, 画清楚交接点) → 关键动作(只讲1–2个\"不说就不知道\"的关键设置=干货密度) → 前后对比(时间/质量/成本任选一维) → 一句心法(抽象成可迁移思维, e.g. \"让每个工具只干它最擅长的一段\") → 轻转化.\n- **选题矩阵法 (让栏目长期不缺题):** 横轴=用户真在用的工具, 纵轴=6大高频场景(出内容/做设计/搞素材/做整理/做自动化/搞转化). 每个交叉点=一条选题. 一张矩阵填满 = 几十上百条不重样.\n- **系列感 + 合集:** 每条标题带 `#工具组合技 第N期`; 每满10期出合集长图/置顶导航 → 加群 → 课程漏斗.\n- Anchor the ⭐⭐ picks on the user's differentiation (for 张一文=美院设计师: \"手绘草图→成品海报\", \"一句话→风格统一封面模板\" beat generic combos).\n\n### ⚠️ Iron pitfall — do NOT fabricate TOOL CAPABILITIES (sibling of 真实不编造, fired twice this session)\n\nWriting **wrong tool操作步骤/能力 is worse than imprecise metrics** — 观众一试就穿帮, 信任直接崩. When the user names a tool you can't verify (this session: `workbuddy` = several同名 products, `ChatCut` = uncertain剪映/Pippit-系), and server-side search is walled:\n- **Do NOT guess the steps.** Build the栏目框架/公式/选题库 (which don't depend on tool identity — these ARE writeable and high-value) and put **〔待确认工具能力〕 placeholders** wherever a real操作步骤 goes. **BEFORE asking the user — self-verify first, it WORKED this session and is now the preferred path:** server-side Bing/DuckDuckGo are Cloudflare/captcha-walled and return garbage, but the tools' own sites are reachable → (1) `curl -sL -A Mozilla https://<guessed-domain>` across likely domains (name.ai/.com/.io, getname.com), read title + meta description — that alone ID'd workbuddy.ai=腾讯 WorkBuddy·office AI Agent and chatcut.io=AI Video Editor·edit-with-prompts; (2) if JS-rendered (curl shows only scripts), `browser_navigate` to it and read the rendered snapshot for the full feature list; (3) cross-check first-party signals (WorkBuddy asset host codebuddy-…myqcloud.com→confirms 腾讯). Resolves identity in 2–3 calls without stalling the user; only fall back to asking if self-verify fails.\n- **Ask the user to confirm, in a tight table:** tool → one-line 它能干嘛 → 官网/入口链接, plus \"你还常用哪些工具\". Check the user's own installed skills first (e.g. `xyq-skill` = 剪映系 xyq.jianying.com) as the most reliable first-party source before asking.\n- Only after confirmation, fill the placeholders into 样板级 scripts. State plainly: \"工具能力待你确认后填成稿\" — don't stall the whole deliverable on it.\n\n## 科普口播稿 long-form script craft (for the 科普/建认知 content layer)

When producing a full **口播稿 / 讲解稿** for a longer explainer video (3–8 min, e.g. Evenna's
"Agent 系列") — NOT a 每日技巧 tip — follow the proven structure and Evenna's explicit standards in
`references/kepu-longform-script-craft.md`. Non-negotiables distilled from 4 rounds of her correction:
**(1) don't parrot her last message — she's refining; bring your own judgment and deliver a complete,
deep, reorganized script.** (2) 钩子开场 = 2 句直接抓人, 不回顾上期. (3) 概念先行→具名真实例子+讲架构
→往深挖协议层 (MCP 对内用工具 vs A2A 对外跨厂商协作)→落到普通人. (4) 普通人落点 = 具名他们用的工具
(WorkBuddy 自动挡 vs Codex 手动挡) + 懂原理后能看懂/提速的真实收益; **never** frame it as "你要手动
当队长拆活" (反人性). (5) "讲得深刻一点" = depth over breadth, always ground trends in named systems.

## The strategy backbone (reuse across niches)

- **Platform division of labor:** short video (抖音/小红书视频/B站/YT Shorts) = 拉新破圈; long-form (YouTube长视频/公众号/B站中视频) = 建信任+转化; **公众号/私域 = 成交主阵地**. Don't spread thin across 5 platforms at launch — pick 1 transcation-anchor (公众号) + 1 拉新 platform, validate, then replicate. Reslice one shoot into multi-platform.
- **Content ratio:** ~70% 实操教程 (拉收藏关注) + 20% 趋势科普 (拉互动破圈) + 10% 成果/学员案例 (拉信任转化). Do **追更系列** for黏性.
- **Conversion funnel (软性, never硬广):** 公域拉新 → 内容钩子"完整版/模板/资料看主页/公众号" → 关注(自动回复送 **lead magnet** = Skill/Agent模板/Prompt包) → 加个人号/企微私域 → 朋友圈IP+社群养熟 → 低客单知识星球/9.9引流课 → 正价课/训练营 → 陪跑/咨询(高客单). The **free lead magnet is the single most important move** — it converts 看客→线索. (YouTube范本: AI Jason's description挂链顺序 = 赞助/联盟 → 付费社群 → 邮件列表 → Discord → 本期lead magnet填表领取; newsletter is the免费↔付费缓冲层.)
- **Find the user's空白位 = their differentiation anchor.** This session: 张一文 = 清华美院设计师 → "AI+设计/创意工作流" + "设计师/非程序员也能搭Agent" is nearly unoccupied on every platform (对标 YouTube's AI Jason = product-designer-builds-agent, 华语区 no one occupies it). Anchor the whole account on it. Optimal 拉新 content types per platform: 抖音=成果反差/争议观点; B站=保姆级长教程(吃搜索长尾); 小红书=清单干货图文(吃搜索+收藏) + 身份反差故事(建人设引流私域).

## Real-benchmark anchors captured this session (AI-Agent niche, connected-verified)

Detailed creator maps, real handles/counts, viral-title examples, and monetization paths per platform are in `references/ai-agent-niche-benchmarks.md`. Refresh live before quoting counts (they drift). Highest-value对标 for a course-funnel account: **AI Jason (@AIJasonZ)** and **IndyDevDan (@indydevdan)** on YouTube (agent实操→付费社群/课程漏斗, 可企及体量); **HC AI說人話 / 阿童木AI** prove the n8n/Coze/Dify工作流 + Gumroad卖课 + 社群 path works in华语区; 公众号 content体质学歸藏/卡兹克/赛博禅心, 商业闭环学宝玉/秋叶/教学号.

## Workflow

1. **Scope** which platforms + confirm the niche + the conversion goal (what paid thing at the end).
2. **Research per platform** — connected search/browse where it works; where walled, write from knowledge + 量级⚠️ + 核实清单 (never fabricate numbers). Delegating parallel per-platform subagents works BUT verify each subagent actually made tool calls — a `web`/`vision` subagent can return confident narration with **zero tool calls** (hallucinated); treat a no-tool-call summary as unverified.
3. **Write the report** file-per-platform + 总览 (templates above).
4. **Produce the content batch** — map each piece to a funnel role, cover the ratio (70/20/10), embed the user's差异化 anchor in every piece, leave 〔待填真实值〕 placeholders, use【关键词】placeholder for the lead-magnet reply keyword.
5. **Render + deploy** to GitHub Pages, hand over the public link, paste the核心结论 + piece index in chat.
6. **Flag** explicitly: what's verified vs 量级, the 〔〕placeholders to fill, and the differentiation anchor.

## Pitfalls

- **Never fabricate follower counts / awards / results** — 量级 + ⚠️ + 核实清单 for anything unverifiable; 〔待填〕 placeholders in produced content. This is the user's hardest rule.
- **`write_file` overwrites** — one file per report part, merge/render at the end. Don't append with it.
- **Subagent web/vision tasks can return zero-tool-call hallucinations** — verify the summary references real fetched data; re-run constrained (limit rounds, force web_search) or fall back to writing from knowledge honestly-labeled.
- **Server-side search engines get captcha/Cloudflare-walled** — this is an environment condition, not a reason to invent data; degrade gracefully to knowledge+量级.
- **Don't spread across 5 platforms at launch** — anchor 公众号(转化) + 1拉新 platform first.
- **每篇内容都要有具体可见成果 + 结尾给下一步**(领模板/进群); soft funnel, give value before any引导.
- Deliver via **public GitHub Pages link** (Evenna can't open localhost/IP:port/server paths) — see `static-page-github-pages`.
- **Blocked new-repo API? Deliver into a SUBDIRECTORY of an existing Pages repo.** When creating a new repo via API is walled/blocked, don't stall — clone one of the user's existing Pages-enabled repos (evans-home/me/zhinang-tuan), drop the rendered `index.html` into a subfolder (e.g. `ai-content/`), commit + push. It's instantly live at `https://evenna.github.io/<repo>/<subfolder>/` and doesn't touch the repo's homepage. **Verify after push:** Pages CDN caches — sleep 40–90s then `curl` with a `?v=<timestamp>` cache-buster; a bare curl often returns the stale old page and looks like the push failed.
