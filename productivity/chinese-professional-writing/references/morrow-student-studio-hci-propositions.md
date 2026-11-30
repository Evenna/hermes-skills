# Worked instance: "Morrow 学生工作区" → HCI research agenda

Second reference instance (the first is `socrates-hci-propositions.md`). Same card template, different
system class: an **AI-augmented student workspace** for design education — courses/workshops, projects
(empty → mature), AI discussion **and execution**, version stacking, notes + comments, poster detail +
local regeneration, web/code, video/storyboard, 3D, research materials, team & permissions.

Shipped page: `https://evenna.github.io/morrow-hci/` (repo `Evenna/morrow-hci`, plain root Pages).

## How to read a design-mockup Notion page when there are no images loaded

The source was a Notion page of 14 concept screens with the images blocked ("Go online to view this image").
That is still enough. `document.body.innerText` gives the H1, the section headings, and — crucially — every
**image caption**, which named each of the 14 screens. Those captions ARE the feature inventory.
Also pull every `a[href]` from the DOM: the page's real interactive demos live behind those links
(here: a workshop canvas + a nested site, plus a second Notion page that was still permission-locked).

## The six propositions (reusable shapes)

| # | Claim shape | Method skeleton | Venue |
|---|---|---|---|
| P1 ★ | 修改粒度（整件/区块/元素）↑作者感，但↓自主探索 | within-subjects 3×2 modality, N=48, ownership scale + edit-distance logs + 12 interviews | CHI full |
| P2 | agent 先做 vs 先问：表现无差，延迟后测有差 | 2×2 between, N=64, blind-rated pre/post + 2-week delayed test | CHI/DIS, CSCL |
| P3 | 中间稿可见性参数化会改变评图文化 | real-course deployment, 20–30 students, 6 weeks, latin-square conditions | CSCW (via PACM) |
| P4 | 教师需要 agent 活动摘要，不是作品列表 | formative + N=20 teacher experiment, accuracy/time/NASA-TLX | CHI, LAK |
| P5 | 跨模态翻译丢失意图、补上惯例 | artifact study, 8–10 students × 3 modalities, version tree + trace interviews | DIS / Pictorials |
| P6 | 学生—agent 多模态过程日志 = 数据集贡献 | one semester, datasheet + 2 baseline tasks | CHI/DIS datasets |

**Why P1 was the pick**: reuses a feature the product already has (局部修改), apparatus is one controlled
task, and the "ownership↑ / exploration↓" trade-off makes a null result still publishable.

## Transferable moves that made this answer land

- **Name the four objects and force a choice.** Workspace / AI execution / multimodal output / classroom
  permissions are four different research objects; saying "one paper cannot cover this, pick one" first is
  the highest-value sentence in the whole deliverable.
- **Rewrite her product sentence into a claim, verbatim, side by side.** Strikethrough product description
  above, causal claim below. Design-background users need to SEE the transformation once.
- **Empty slot formula** that worked for this platform: "everyone studied X with generic tools / one-shot
  tasks; nobody studied X when <the property her system uniquely has>" — here: long-cycle, portfolio-assessed,
  multi-modal, agent-executes-not-just-answers.
- **Instrumentation gets its own section**, with actual field names (`ai_granularity`, `parent_version_id`,
  `action`, `visibility_setting`, …). "现在就该补埋点" is the item with the longest lead time and the only
  concrete thing she can act on today.
- **Do not fetch deadlines into the doc if fetching stalls** — put one sentence: dates shift per cycle, CHI
  has revise-and-resubmit windows, check the venue's own for-authors page before submitting. Never state a
  date from memory.
