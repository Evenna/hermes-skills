<!-- Absorbed from former standalone skill `hci-publication-planning` (curator consolidation). Support-file paths below are relative to the `chinese-professional-writing` skill root. -->

# Product → publishable HCI research agenda

For the recurring ask: **"我做了一个平台/作品，想基于它做 HCI 研究、发顶刊，帮我调研方向、文献、会议，论文该怎么搞"**. The user is usually a design student (Evenna / 张一文, 清华美院艺术与科技, 导师 付志勇) who already shipped a real system and has real users — so the bottleneck is never ideas, it's the **conversion from artifact to knowledge contribution**.

## Non-negotiables

1. **Deliver in Chinese**, proper nouns in English. Explain every venue/term in plain Chinese; she is a designer, not a CS PhD candidate, and refuses padding — 宁简勿繁, 一句带过.
2. **Deliver a live link, not a screenshot.** Build one self-contained `index.html` and deploy to GitHub Pages (`static-page-github-pages` skill: watch the repo's Pages **source path**, `Evenna/zhinang-tuan` serves from `/docs`). Paste `https://evenna.github.io/...` in chat, plus the substance (tables) in the chat body itself so she can read without clicking.
3. **Never state a deadline from memory.** Fetch each conference's own site (see "Deadlines" below) and mark the doc with the date you fetched.
4. **Never fabricate citations.** Author + year + venue must be something you can defend; if unsure of the exact title, name it loosely ("Hollanek & Nowaczyk-Basińska 的 griefbots 伦理分析，2024") and tell her to verify on Google Scholar.
5. **Refuse the "one paper covers my whole platform" framing explicitly.** State it in the lead paragraph: 选一条，做深，其余写进 future work. This is the single most useful thing you can tell her.

## Step 1 — calibrate what a contribution is (do this first, it changes every word after)

Wobbrock & Kientz's seven contribution types (Empirical / Artifact / Methodological / Theoretical / Dataset / Review / Opinion) — put it in a table with a "难度 for you" column. Then give the canonical rewrite, because it is the whole lesson:

> ❌ "我做了一个让人和先贤对话的平台" → product description, desk-rejected as a demo.
> ✅ "我发现，当 AI 以历史人物口吻回答时，用户对错误的容忍度显著上升；加入『先贤反问』这一设计能把它压回去" → knowledge.

Also say the honest thing about 顶刊 vs 顶会: HCI's journal is TOCHI (unrealistic solo/first paper), and CHI/CSCW/DIS/UIST are the real currency — treat a full paper as top-venue-equivalent output, and put the extended version in TOCHI later (30% new content is the standard, legitimate route).

## Step 2 — map the platform onto existing conversations

Enumerate 4–6 literature threads and, for each, write two lines: **who is already there** (2–4 real anchor citations) and **你的位置** (the precise empty slot her system occupies). The empty slot is always of the form "everyone studied X with generic/tool-type systems; nobody studied X when <the property her system uniquely has>". Examples that landed:

- overreliance / authority illusion → Buçinca 2021 cognitive forcing, Passi & Vorvoreanu 2022, Risko & Gilbert 2016, Nass & Moon 2000 — nobody manipulated **persona authority** as an IV.
- persona LLM design tension → Shanahan 2023 (role play), Luger & Sellen 2016, Yang 2020, Weisz 2024 — persona fidelity vs fact fidelity is an unstudied **design trade-off**.
- multi-agent debate → an NLP accuracy trick; nobody studied it as an **interface for showing disagreement**.
- deadbots / griefbots → Hollanek & Nowaczyk-Basińska 2024 — but "逝去的文明偶像" ≠ "逝去的亲人"; 文化代言权 is an empty slot in the Chinese context.
- transnational HCI / decolonial computing → Irani 2010; Socratic elenchus vs 不愤不启 has never been operationalized as an interaction policy.

Reading rule to give her: **每条线只读 3–5 篇 —— 一篇奠基（老）、一篇近三年代表（新）、一篇综述（省时间）**。

## Step 3 — cut into independent propositions

Use the fixed card template so proposals are comparable, and number them:

- `<h3>` 命题标题（一句话，是 claim 不是主题）
- `p.q` 一个可被回答的研究问题
- `dl.kv` 五问：**为什么新 / 怎么做 / 证据链 / 投哪里 / 风险**

Rules that make this section credible:
- Each card must be **independently publishable**. If two cards need the same data collection, merge or re-cut.
- **"怎么做" must carry real numbers**: design (within/between), conditions, N, session length, measures, coding scheme + kappa target, sampling frame. Design-background users over-scope; give the *minimum to clear the bar*, and say so ("这些是下限，不是理想值").
- **"风险" must name the reviewer attack** and the escape hatch, and say whether a null result is still publishable (it often is — "人格不放大依赖" is a clean neutral finding).
- Rank explicitly and recommend ONE to do first, with the reason (cost, reusable apparatus, null-result-safe).
- Put the quick wins in a short 备选 list: dataset paper + datasheet, exhibition/installation field study (DIS Pictorials / TEI), methodology note. CHI Posters is the cheap zero-breaker.

A worked instance for the 苏格拉底请回答 platform (six propositions with full designs) is in `references/socrates-hci-propositions.md` — reuse the shapes, re-derive the content for a different system. A second instance for a different system class (an AI student workspace, six propositions + how to mine a design-mockup Notion page for the feature inventory) is in `references/morrow-student-studio-hci-propositions.md`.

## Step 3b — when the user's own framing is "I invented a new format / workshop / interaction mode"

This is the second-most-common ask after "what's publishable". The user has a true intuition but states it as a product claim ("我发明了一种新的 workshop / 教学交互模式"). It reads as hollow because it answers none of: **new relative to what / which variable changed / when does it fail**. Don't argue the intuition down — translate it with a fixed four-step move:

1. **命名** — give the format a citable name + one sentence defining its **公共对象 (shared object)**.
2. **参数化** — turn implemented UI differences into a 3–5 axis design space; the platform already chose a point on each axis, it just wasn't written as a parameter. This is the cheapest high-value step and converts "I built it" into "I characterized a space".
3. **机制** — a falsifiable prediction: change axis X → behavior Y changes, and why.
4. **边界** — state when it doesn't hold (team size, skill stage, task type).

The reframe that lands hardest: **a workshop is defined by what gets put in front of the room to be interrogated, not by tables or group size.** Traditional studio's public object = the half-finished artifact, scarce resource = the teacher's time, authority = the teacher. AI changes three things: (a) the process becomes legible, so the *process itself* can become the public object; (b) critique stops being scarce, so the organizing problem shifts from *scheduling* to *visibility design*; (c) the room gains a participant with no stake and no accountability — a genuinely new pedagogical problem. Killer line for a defense or an intro: 「我不是把 AI 加进了工作坊，我是把工作坊的公共对象从作品换成了过程。」 English: *we propose / we present / we characterize* — never *we invent* (it invites a priority fight she cannot win; the value is explanatory power, not primacy).

For **team** creative work specifically, the strongest empty slot is not efficiency but **attribution**: private agent invocation makes individual contribution illegible, so a team where one person drives the agent looks identical to a fully-participating team. Frame it against social loafing (Latané et al. 1979) and say explicitly that the direction is inverted — people may not be slacking, but the record forbids seeing it. That's a measurement study (team self-report vs blind teacher judgment vs logs, ICC) with a real design implication and it survives a null result.

Format-as-contribution papers face different gates than empirical ones: reproducible spec (five axes + choices + rejected alternatives, not screenshots), non-obviousness ("why not just WeChat + ChatGPT"), one hard piece of evidence, and transferability beyond her own course. Rehearse the five standard reviewer attacks in a table with answers (Miro+ChatGPT; AI tutors exist; N too small; visibility frightens risk-taking; wrong venue, should be CSCL).

Worked instance: `/root/morrow-hci/workshop.html` (repo Evenna/morrow-hci) for the Morrow 学生工作区 platform.

## Step 3c — the "这跟 SCI 有没有关系 / 能发不错的论文吗" question

She will ask this after the format reframe, and she will ask it while mixing two systems. **Split them first, in one table**: SCI/SSCI journals are indexed in WoS and carry 国内分区 (what her 毕业/评奖/申博 paperwork needs, 6–18 months review, prefer complete stories + real settings + design implications); CHI/CSCW/DIS/UIST are **conferences that never enter SCI** (what the field's reputation needs, one-shot decisions, prefer rigor + novel mechanism). Say plainly: 中科院四区的设计教育期刊并不比一篇 CHI full paper 容易, it's just an administrative gate. Same data can serve both, but the claims must differ.

Then defuse the "我这就是纯软件" self-doubt with the honest valuation: in 2026 anyone with Cursor can rebuild a multimodal workspace in two weeks, so **software novelty has no premium**. What is scarce is what reviewers cannot buy — a real course, real teams, real deadline pressure, process logs, and the ability to manipulate parameters in situ. The line that reframes her whole project: **「系统是仪器，不是贡献」** — the paper's protagonist is the behavior seen through the instrument.

And correct where she looks for innovation: she hunts for a **feature** nobody built. HCI innovation = **naming a problem nobody named and showing it matters**. Her unnamed problem (for the team/creative-education case): *once AI is a de facto team member, the unit of evaluation for team creative work loses its evidentiary value* — the portfolio can no longer prove who did what, so grading degrades to "who submitted most", which one person can now forge. That's fairness and validity, not efficiency, and it is bigger than her platform.

Deliver a **three-layer route** and tell her not to want all three at once:
- 层一 部署型实证 (safe, journals): one real course, 过程可见性 as the manipulated variable, team self-report vs blind teacher judgment vs logs, plus interviews. Publishable even if the effect is null.
- 层二 概念/方法论 (name-making, DIS/CHI): the format written as a reproducible spec + one hard piece of evidence.
- 层三 批判性立场 (gamble, CSCW/TOCHI special issue): "the end of the portfolio as evidence". Warn that opinion pieces eat seniority; downgrade to a workshop paper first.

Also give the **three moves that turn software into research without writing features**: (1) parameterize the same codebase into 2–3 configurations and log them; (2) add a **non-software comparison condition** (same workshop, old tools, no process visibility) — without a baseline it's a course report, with one it's a study; (3) operationalize one theory term (attribution / accountability / psychological safety / reflective practice) with an existing scale, measured twice. Move (2) is the one everyone skips and it's fatal.

If her target is a Chinese-language 核心 rather than an English venue, say the writing differs and must be rewritten, not translated: 中文版 opens on policy context (人工智能+教育、教育数字化、新文科) and says "构建了…框架 / 提出了…模式"; 英文版 opens on a specific observation and says *we characterize / we identify*. Candidate journal shortlists and what to verify before submitting: `references/journal-venues-design-education.md`.

Close with the one item that cannot be retrofitted: **确认之前的项目日志还在不在、能不能导出**. Everything else can be caught up later; logs cannot.

Sibling worked instances (three-page family, cross-linked from the first page's subtitle line, repo `Evenna/morrow-hci`): `index.html` = propositions, `workshop.html` = the format reframe, `route.html` = the SCI/venue/direction piece. Building them as separate pages rather than one giant page kept each under the write limit and let her re-read one argument without scrolling past the others — do this whenever the conversation has already produced 2+ distinct arguments about the same project.

## Step 3d — "我想要一个有野心的论文"

After the safe routes, she will ask for ambition. Don't answer with "bigger system / more data / more directions". First redefine ambition in three tests: (1) it unsettles a premise everyone assumes without noticing; (2) if true, it changes *other people's* practice, not just your UI; (3) it has a one-phrase name that didn't exist before. Then build ONE paper:

- **Find the premise the institution rests on.** For studio education: the studio is an *authority structure*, held up by **authorial authority** (an identifiable author) and **critical authority** (an accountable owner of the standard). AI sits in both seats at once — produces and judges — so both are hollowed out and nobody takes over.
- **Make the claim an interaction, not a main effect.** "The two losses are superadditive" (authorship depends on owning the standard). An interaction claim is what separates ambitious from incremental, and it is testable with a clean **2×2 within-subjects, Latin-square** design (here: agent-invocation visibility × source of critique authority; N=12–16 four-person teams, two projects, conditions swapped). A null interaction is still publishable ("authorities are redundant") — say so; ambition that doesn't bet on one direction is safer.
- **One coined term only** (here *dual attribution*), and a sentence that indicts a whole class of existing fixes (disclosure labels / AI-use statements are 治标; the issue is redistribution of authority). The uncomfortable sentence IS the ambition — if she can't write it, it's just the safe plan with more equipment.
- **Best-in-class measure**: operationalize internalization as *whose words her judgment uses* — blind-rate a teacher-standard piece vs an "AI-aesthetic" piece, code the justification vocabulary (teacher / AI / own).
- **Ambition lives in exactly three places**: title+abstract, Discussion (why → why existing fixes are partial → design principles for *authorizing mechanisms*), and Limitations written as the next question. System and Study sections must be boring-template.
- Write the **abstract first** (zh + en drafts with `<u>X</u>` placeholders for numbers), give 3–4 title candidates, the three reviewer attacks (one course → general claim: shrink to a *mechanism* claim, not a population effect), a cut-down ladder (2×2 → single manipulation + interviews → existing logs + interviews → 4-page position paper), a 6-month gated timeline, and a "safe twin" tactic (publish poster/dataset from the same deployment first, cite it later).

Worked instance: `/root/morrow-hci/ambitious.html` (5th page of the family).

## Step 3e — literature digest ("帮我找相关文献，放链接，每篇总结观点和结构")

Format per paper that she accepted: 英文原题 · 作者 · venue+year · **DOI link** · 核心观点 (2–3 sentences) · 结构 (method, N, key finding) · **对你的用处** (one line tying it to her specific claim, e.g. "你的 2×2 照它的拉丁方抄"). Group by the paper's theoretical pillars (here: authorial attribution / critical-standard attribution / teams+AI+social loafing+homogenization), then close with a **reading priority**: 4 to read closely, 2 to copy method from, 3 theory bases skim-only, rest one-line cites — plus the named gap still missing (e.g. 2023–26 GenAI-in-design-studio papers).

Procedure that works: fan out 3 parallel `delegate_task` subagents (one per pillar) with a seed list + "add 2–4 strong recent ones" + strict output template + "mark 【已核实】/【未能核实】, never invent N". Search backends often time out mid-batch, so expect uneven verification; then **verify DOIs in bulk via Crossref** (`https://api.crossref.org/works/<doi>` → title/container/year/authors) rather than more web searches. In the reply, put the verification status up front, mark every unverified item ⚠️待核, and never fill a missing N from memory. Seed list with verified DOIs: `references/hci-literature-ai-authorship-critique-teams.md`.

## Step 3f — "好好研究文献，看发展方向，面向哪个会议准备，实验怎么做，文章结构，做详细点"

The capstone ask after 3a–3e. Deliver ONE page (`plan.html`) with seven sections in this order, and lead the chat reply with 做完/没做完 + link:
1. **文献格局**: a 3-column table per thread (已证明 / 没碰的), then a green box "你的位置" = the intersection nobody occupies. Then top-8 close-read table (论文 · 核心观点据摘要 · 对你的用处 incl. "它做了X，你比它多Y"), then a compact theory/method table. State verification status up front (Crossref/OpenAlex verified; abstracts only, not full text).
2. **方向判定**: RQ1–3 (two main effects + the interaction), a "how we differ from the 3 closest papers" list (goes verbatim into Related Work's last paragraph), claim boundaries, null-result plan.
3. **会议**: table with 往年规律 + ⚠️待核, primary (CHI next cycle — if this year's full-paper deadline passed, target next year), backup (CSCW rolling), zero-breaker (LBW / C&C), SCI journal with *different claims* (no duplicate publication).
4. **实验**: Study 1 formative (existing logs + interviews, produces vocab/corpus for Study 2) → Study 2 2×2 within, Latin square over 4 matched sprints embedded in a real course; manipulation check; ethics (conditions don't affect grades, compensatory teacher feedback); measures table mapped to pillars; preregistered H1–H4; LMM `DV ~ A×B + order + task + (1|team/student)`, simr power from pilot; downgrade ladder.
5. **结构**: per-section word budget + 写什么 + 常见坑; figure/table list (the interaction plot "is the paper"); English abstract with `<u>X</u>` placeholders.
6. **倒推时间表** with a gate per month.
7. **这周 5 件事**, item 1 always = confirm logs are exportable.

Literature method that worked when web_search/delegation timed out: Crossref + OpenAlex APIs directly (recipe at bottom of `references/hci-literature-ai-authorship-critique-teams.md`). Don't write a venue acronym the metadata doesn't prove (Crossref truncates some ACM proceedings titles) — mark 会议名待核 in the page *before* pushing, not after; a post-write fix step can get blocked and leave the error in the draft.

## Step 4 — deadlines (fetch, don't recall)

Working URL patterns, verified reachable from this server (2026-11):

| Venue | Fetch | Notes |
|---|---|---|
| CHI | `https://chi2027.acm.org/` then `/for-authors/papers/` and `/for-authors/posters/` | full dates, word limits, format, review policy |
| DIS | `https://dis.acm.org/2027/call-for-papers/` | `/papers/` and `/contributing/papers/` are 404 — go via `/contributing/` hrefs or straight to `call-for-papers` |
| CSCW | `https://cscw.acm.org/2027/submit/` | **no independent deadline**: must first be accepted to PACM HCI/CSCW or ToCHI |
| UIST | `https://uist.acm.org/2027/` | |
| TEI / IUI / C&C | `https://tei.acm.org/2027/`, `uist`-style conference sites | |

Pitfalls: `dl.acm.org` returns **403 to scripted requests** (don't try to harvest papers that way — cite from memory + tell her to verify); `sigchi.org/conferences/upcoming-conferences/` 404s; plain-`http://` URLs trip the security scanner (use https). Use a desktop Chrome UA when a site bounces you. **CHI's cycle now includes revise-and-resubmit with a ~4-week window in Nov–Dec**, so a "deadline" that already passed often has a live resubmission date — check `/for-authors/papers/` before telling her a cycle is closed.

Deliver a table of dates with an explicit "距今天还有几周" column and a recommended sequence (poster to break zero → first full paper at the nearest venue that fits the study length → CHI the year after).

## Step 5 — the writing half (what she actually can't get elsewhere)

- **Paper skeleton with per-section word budgets** (Intro / Related work / System / Study / Findings / Discussion / Limitations) and the one-line failure mode for each section (e.g. "System: 贴截图代替设计理由" — the most common design-background mistake).
- **Discussion is where the points are**: 为什么是这样 → 对设计的意义 → 对理论的回响. Don't let it become a summary.
- **Ethics**: deception studies need debrief + IRB; deadbot/persona work needs a stance on consent, attribution, and revocation; state the anonymization plan for real user logs.
- **Logging spec**: propositions that rely on real logs need fields (session id, persona id, turn index, RAG hits + weights, guardrail trigger type, user reaction latency/follow-up), stratified sampling across the persona library, and anonymization. Say "现在就该补埋点" — this is the item with the longest lead time.
- **12-week plan** broken into weeks with a gate at each (materials → pilot → data → analysis → draft → internal review → submit), sized to the real deadline she has, never a generic multi-quarter roadmap.

## Pitfalls

- **Don't dump a literature review.** She will not read 40 citations. 3–5 per thread with a one-line "为什么它对你重要".
- **Don't propose a study she can't run.** Assume no lab, no RA team, no participant pool beyond her own users + campus; online, ≤45 min, N=40–80, within-subjects where possible.
- **Don't let the artwork's poetry substitute for an argument.** The 72%-only-look / 15%-internalize framing is a good *motivation*, but the paper needs a measurable construct behind it.
- **Cultural-comparison propositions attract "cultural essentialism" reviews** — instruct her to say "we compare two dialogue policies, not two peoples", and schedule that paper third.
- **Notion sources: retry in the browser before declaring it unreadable.** A page she hasn't shared returns only the SPA shell (~23KB, generic og:title). But once she says "我开放权限了", `browser_navigate("https://app.notion.com/p/<id>")` DOES render it: then `browser_console` with `document.body.innerText` gives the H1, headings, and every **image caption** (image bodies may not load — "Go online to view this image" — but the captions are the feature inventory), and a second `browser_console` over `[...document.querySelectorAll('a')]` returns each linked demo/page href, including ones still locked ("No access"). Route Notion through the browser rather than a text-extraction call — an extract backend may be search-only and return nothing. If it's still shell-only after she opened permissions, say so in one line, proceed on what her repo/code proves, and ask her to paste the key paragraphs rather than stalling.
