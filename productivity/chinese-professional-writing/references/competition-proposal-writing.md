<!-- Absorbed from former standalone skill `competition-proposal-writing` (curator consolidation). Support-file paths below are relative to the `chinese-professional-writing` skill root. -->

# Competition Proposal / 开题报告 Writing

## When to load
- User is entering a 企业命题比赛 (corporate-brief competition) and needs a 开题报告 or any of its modules: 命题前置分析与洞察, 产品方案/设计构想, 竞品分析, 商业模式, 用户画像, 里程碑.
- The prompt is a company question ("如果你是X的运营官，会设计什么样的产品…") and the user wants to pitch their OWN existing project as the answer.
- User asks for a section with a stated word range (e.g. "命题前置分析（建议50-300字）").

## Core principles

### 1. Insight beats data. The 命题前置分析 is an INSIGHT, not a data dump.
The whole point of a "前置分析" is to show a non-obvious understanding of the prompt. Find the **one sharp reframing** that reorders how the reader sees the problem, then support it with 1–2 data points — never lead with statistics.
- Winning pattern used for the 新航道 TED prompt ("从听见思想到表达思想"): *AI 让「获取思想」被平权、廉价化 → 稀缺性转移到「表达思想」→ 听的产品过剩，说的产品稀缺 → 现有玩家各解一角但无人打通闭环 → 品牌的机会=搭那座桥。* This "scarcity has moved" reframing is reusable structure: identify what AI made cheap, name what therefore became scarce, show the market gap, position the user's project in the gap.

### 2. Pitch the user's project AS the answer — bind it tightly to the prompt.
When the user says "我要投的就是X项目", every section must map the project's real features onto the prompt's language. Don't describe the project generically; show feature→prompt-clause correspondence (e.g. "现有的255位智者对话 = 命题的『听见思想』；新增表达训练闭环 = 『表达思想』").
- Before writing, if the project has code/a repo, READ it and use ONLY real features. Mark planned/unbuilt features explicitly as 「待开发/演进」 — never let the user claim unbuilt milestones as done at 答辩.
- **CONFIRM built-vs-planned status before writing 产品方案/Part 2.** Do NOT guess. If unsure whether a feature is shipped, ask one clarify question ("X 已实现还是在研发中？"). This is not optional politeness — the answer reorders the whole innovation narrative: a shipped feature is positioned as a 核心壁垒 (moat) up front, an unbuilt one is honestly tagged 待开发. Guessing wrong either undersells a real moat or sets up an 答辩 credibility landmine. (Seen live: defaulting 视频理解/辩论 to "待开发" undersold them; user confirmed 已实现 → had to rewrite as core moat.)

### 2b. AI/Agent capability-boundary honesty — don't over-claim what an LLM agent actually does (Evenna corrects this every time).

When the pitched project is an **AI agent / conversational AI in an exhibition, installation, or MR/robot setup**, Evenna will hard-correct any copy that makes the agent sound more capable than it is. Her recurring deflation: the agent is **just a language/dialogue layer** — it does NOT control hardware, does NOT drive robot motion, does NOT generate the visuals/scenes in real time. Draw the boundary explicitly in the copy instead of letting the reader assume a magic all-controlling AI. This is the same instinct behind her memory-logged moves ("他这个Agent没这么高级", 放弃 webcam 液化回退 v1 纯手势流体) — she consistently pulls claims back down to **what actually runs**.

The concrete rewrite discipline that landed (ZETA MR Agent, this session — proposal reframed then redeployed):
- **语言层 vs 硬件控制层** — state the agent works "只用语言/文字" and "不向机器人/灯光/MR 下发任何指令". The robot actions, MR scenes, lighting are **全部提前预制、按时间轴自动播放 (预制)**, running on their own timeline INDEPENDENT of what the agent says. The agent's job is only to talk in the gaps: 推进故事、提问、追问、补科普.
- **预制 (pre-authored, timeline-triggered) vs 实时生成 (real-time generated)** — do NOT claim the agent "实时生成剧情分支 / 看得见你做了什么就实时长出枝叶 / 是导演指挥演出". Downgrade "视觉理解驱动动作" to at most "进度感知" (knows which舱/what's playing, just to接话) — perception that helps it converse, never perception that drives a device.
- **Add an explicit「一句话划清边界」block** — a short three-column boundary card (MR与机器人=预制自动播 / Agent=只说话延展讲解 / 观众得到的=会追问的讲解员) so the scope is unmissable. Core sentence template: "MR 和机器人是一部拍好的片子按时序自动播，[Agent名] 只是陪聊延展讲解的『嘴』，不控制任何硬件。"
- **Reframe the framing FROM a bug INTO a virtue** — "零改造先行"(no hardware integration needed), "会追问的讲解员"(a docent that asks back). The honest-narrow scope becomes the selling point, not a hidden weakness.

### 2c. Cost-estimation discipline for AI-agent / model-API sections — compute from token math, NOT frontier pricing (Evenna corrected this).

When a proposal or 策划方案 includes a **成本预估** section for an AI Agent and the user pushes back on a number you gave (recurring with Evenna), the root cause is almost always that you priced the **model API** at a frontier-model rate. For a domestic Chinese-model deployment the API running cost is usually **negligible** — a rounding error against the software budget. Compute it, don't guess it:

**Per-conversation breakdown (the honest way):**
- **LLM** = the dominant term. A guided/cue'd conversation (system prompt + RAG chunk context + history) is ~2,000–4,000 tokens **in**, ~300–600 tokens **out**. With **DeepSeek-V3-class** pricing (~¥1–2/M input, ~¥2–8/M output) that's **≈¥0.01–0.02** per conversation. (GPT-4o-class would be 10–100× that — that's where the old wrong ¥0.3–0.8 figure came from.)
- **ASR** ≈ ¥0.01–0.05 per minute, **TTS** ≈ ¥0.005–0.02 (or **¥0** if you use free edge-tts). Together a full ASR→LLM→TTS dialogue is **≈¥0.02–0.08**.
- **Scale**: at 300–500 visitors/day × 18 days, that's **a few thousand RMB total for the whole run** — a single-digit-percentage slice of the software budget. Even a 10× margin of safety keeps it under ~¥1万.

**Pricing the section right:**
- Lead with **per-conversation unit cost (¥0.02–0.08)**, then the daily × total. Readers trust a per-unit number they can sanity-check far more than a lump "¥3–8万".
- Show the **token-math basis** (input/output token count × per-M-token price) in one line so it's auditable.
- Name the **model tier explicitly** ("DeepSeek 这类国产模型") and note that GPT-4o would be several × higher and私有化部署 converts it to one-time compute instead of per-use — so the reader sees the assumption, not just the magic number.
- **Don't hide it as "另一笔预算"** — the user reads that as dodging the cost. Add it back as a small, honest line item ("¥2千–1万") and label it cheap, rather than excluding it. Excluding a cost that turns out to be trivial is a credibility miss just like over-claiming a price.

This is the same discipline as principle 3 (data safety): **a wrong number in a proposal is its own credibility sink**, in either direction — too high (looks padded / out of touch) or too low without justification (looks naive).

### 3. Data-safety discipline (competition judges may fact-check — this is non-negotiable).
- Use only **mainstream, directional, hard-to-challenge** data: "知识付费千亿级市场"(艾媒长期口径), "B站/小红书月活各超三亿"(平台财报公开口径). These phrasings are safe because they're widely cited and approximate.
- **NEVER fabricate a precise year+value combination** (e.g. "2017年49亿→2023年1800亿, CAGR>40%"). If a subagent or your training memory offers such numbers, mark them 【需核实】 and keep them OUT of the delivered text.
- Always end with a reminder: before submitting, verify precise figures at the primary source (平台财报 / 艾媒官网 iimedia.cn / QuestMobile / 后浪研究所·DT财经 for 表达焦虑 type surveys).

### 4. Deliver as plain text, in-chat, respecting the word limit.
- These are 文字成果 — paste the full text directly into chat, NOT as a file/zip (user rejects attachments for text deliverables). Only package as a file if the user explicitly asks to download.
- When a word range is given (e.g. 50–300字), stay inside it and state the actual count.
- Offer **2 graded versions**, clearly labelled, and say which you recommend:
  - **版本A（推荐）**: insight-complete, smooth logic chain, ~upper end of range.
  - **版本B**: data-front-loaded / punchier / shorter — for users who want it more 冲.

## Complementing an EXISTING doc (补充材料) — read first, don't duplicate
When the user already has a 开题报告 / 调研文档 (often a Feishu/飞书 wiki) and asks for 补充材料:
1. **READ their doc first, fully.** Map which LAYER it already covers so you write the missing half, not a repeat. A common split: their doc owns the **调研 & 定位 layer** (市场背景 / 竞品分析 / 能力框架 / 研究问题 RQ / 调研方法 / 样本 / 得分卡 / 访谈主题); the gap you fill is the **产品实现 & 技术 layer** (已跑通原型现状 / N层系统架构 / 技术亮点 how-it-works / 反幻觉护栏 / 已实现能力增量 / 命题↔实现闭环对照表).
2. **Bind the supplement back to their RQs.** End with a 「命题—实现」对照表 mapping each of their research questions/主线 to a shipped product capability + status (✅已实现 / 🚧待开发). This makes the supplement read as the answer to their own questions, not a separate document.
3. **Reconcile stale numbers across doc vs. code.** The user's older doc and the current repo often disagree (seen live: doc said 144人物库, code had 255). Don't silently pick one — surface it and reframe as iteration ("调研期144 → 上线255"), which turns a discrepancy into an evidence-of-progress talking point. Flag the口径 so it's consistent at 答辩.
4. Deliver as plain text in-chat (principle 4), split with "下一条继续👇".

Technical recipes for this workflow (reading a Feishu doc, screenshotting the running product to illustrate) live in `references/supplementary-material-recipes.md`.

## Module structure (full 开题报告)
When the user wants the whole report, these modules work well:
1. **命题前置分析与洞察** — the reframing insight (see principle 1).
2. **产品定位** — one-sentence positioning that binds project to prompt.
3. **产品方案** — the concrete mechanism, ideally as an N-layer closed loop that maps to the prompt's before/after (e.g. 听→内化→表达 three layers).
4. **技术实现** — a table of what's ALREADY built vs. what's planned; use real stack from the repo.
5. **核心创新点** — 3–4 points; lead with the unique thing competitors don't have (usually "闭环/整合", not any single feature).
6. **战略契合** — why THIS company (基因/品牌/人群契合).
7. **里程碑** — M1 (done) → M2/M3/M4 (planned), honest about status.
End with a one-sentence 全案总结 that echoes the prompt's exact language.

### Part 2「整体解决方案设计」rubric (common, ~300–600字)
This module's prompt usually lists 5 sub-points that must ALL be covered in the answer. Hit them in order:
1. 方案整体概述 — one paragraph naming the closed loop and the before→after arc.
2. 整体架构与核心功能模块 — the N-layer loop, each layer tagged 已实现/演进 (see principle 2 — confirm status first).
3. 核心创新点 — lead with the moat competitors lack (整合/闭环 or a unique capability like 多模态人格蒸馏), not any single commodity feature.
4. 落地预期价值 — quantifiable where possible (成型讲稿数、开口演练次数、停留/复访), split 对用户 / 对品牌.
5. 落地可行性与可推广性 — which layers already run (proves the path), low marginal cost of remaining layers (reuse same engine), and horizontal extension scenarios (职场沟通/面试/留学面签).
Stay inside the stated 字数 range and state the actual count. Offer to continue to the next Part.

## Pitfalls
- **Don't stuff the 前置分析 with statistics** — it's judged on quality of thought, not data volume. 1–2 safe numbers max.
- **Don't fabricate precise figures** to sound authoritative — a judge catching one wrong number sinks credibility. Directional > precise-but-unverified.
- **Don't claim planned features as built** — always label M2+/演进 modules as 待开发.
- **Don't over-claim an AI agent's scope** (see 2b) — for AI/MR/robot installations Evenna insists the agent is language-only and does NOT control hardware or generate visuals in real time (预制 按时序自动播, agent 只说话). Confirm controls-hardware-vs-language-only before writing; add an explicit「一句话划清边界」block; reframe the narrow scope as "零改造先行 / 会追问的讲解员" rather than hiding it.
- **Don't misprice the AI model/API cost** (see 2c) — Evenna corrects any 成本预估 that prices the LLM at frontier (GPT-4o) rates. For DeepSeek-class domestic models a full ASR→LLM→TTS conversation is ≈¥0.02–0.08, so a full展期 run is only a few thousand RMB — negligible. Compute from token math, show the per-conversation unit price, and list it as a small honest line item rather than hiding it as "另一笔预算".
- **Don't position by tearing down competitors crudely** — "现有玩家各解一角" (respectful gap-framing) reads better than "别人都很烂".
- **Don't send text deliverables as files** — paste in chat; split into multiple messages with "下一条继续👇" if long.
- **web_search may be unavailable / return nothing** (including inside delegate_task subagents). When live search fails, DON'T stall — fall back to safe mainstream directional data you can stand behind, and add the 【投稿前核实】 reminder. Never invent numbers to fill the gap.

## References
- `references/xinhangdao-ted-zhinang-example.md` — full worked example: 新航道 TED 命题 × 智囊团项目 (定稿 Part 1 两版 + 三层闭环产品结构 + 竞品锚点 + 项目真实技术细节 + 数据口径备忘). Reuse the "scarcity has moved" reframing and the N-layer-loop-maps-to-prompt structure.
