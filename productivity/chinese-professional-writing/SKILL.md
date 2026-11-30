---
name: chinese-professional-writing
description: "Umbrella for serious long-form Chinese writing deliverables for Evenna/张一文: 竞赛开题报告/企业命题方案, 展览/装置文案, 课程论文/读书报告 (anti-AI-voice, citation-faithful), HCI research-agenda/publication planning, and any large structured document (访谈稿→书稿, long reports) that must be built incrementally to avoid stream timeouts. Load for 写开题报告/命题前置分析/竞品分析, 展览介绍/艺术家自述/装置文案, 课程论文/期末论文/读书报告/不能有AI味, 想发CHI/HCI论文/投什么会, 把访谈整理成文件/写长文档."
tags: [writing, chinese, proposal, 开题报告, exhibition, academic-essay, hci, publication, long-document, evenna]
---

# Chinese Professional Writing (umbrella)

One class: **high-stakes written deliverables in Chinese** where the reader is an expert (judge, instructor, curator, reviewer) who will catch fabrication or machine voice. Each sub-genre has a detailed playbook in `references/`; read the matching one before writing.

## Shared non-negotiables (all genres)
1. **Read everything the user sent first** ("仔仔细细地看我发给你的材料"). Build a one-paragraph brief digest (who reads it, word limit, format, deadline).
2. **Never invent** — no fake data, citations, awards, features, deadlines. Verify built-vs-planned project features with one clarify question if unsure. Hedge unverifiable numbers as 量级 or leave 〔待填真实值〕.
3. **Don't trust memory of the user's project** — read the authoritative 定稿 / repo before writing project-grounded paragraphs.
4. **Honor the brief literally** (word range, PDF, citations, due date).
5. **No AI voice / 论文腔**: concrete example per abstract claim; give 2–3 graded variants when tone is uncertain.
6. **Long output → skeleton-then-append** (first `write_file` small, then `patch` appends ≤~4KB each). A single tool call >~8K tokens stream-times-out silently.
7. Delivery: short text inline in chat; files via `MEDIA:`; anything needing a link → GitHub Pages (`static-page-github-pages`). PDF render → `html-to-print-output`.

8. **Review = review + fix in the same turn.** When the user asks 「检查一下/打多少分/写得怎么样」, do NOT stop at a critique list + 「要不要我改？」. User exploded (「为啥每次都不给我改完…非要我问你你才继续改」). Fix every issue you can fix alone, rebuild, republish, verify md5, THEN report: score (honest, no inflated promises) + what changed + only the items that truly need user input (翻书页码, 课程名). Items needing facts you don't have → apply a safe neutral default (e.g. 「本科第一次读」unverifiable → 「以前读」; personal-experience gap → write a professional-perspective reflection without inventing events) and say so; never block the whole revision on them. Self-review checklist: `references/academic-essay-from-source-materials.md` §「自审→一次改完清单」. Final submission packaging (PDF 格式审计 + metadata + `题目_姓名.pdf` via encoded Pages link + 邮件正文 template): same file, §「提交打包」.

## Sub-genres (pick one, open its reference)
| Ask | Reference |
|---|---|
| 企业命题比赛 / 开题报告 / 命题前置分析 / 产品方案 / 成本预估 | `references/competition-proposal-writing.md` (+ `references/supplementary-material-recipes.md`, `references/xinhangdao-ted-zhinang-example.md`) |
| 展览/装置文案, 艺术家自述, 第一人称 AI 产品口吻, 场景标签 | `references/exhibition-copy-writing.md` (+ `references/evans-core-concepts.md`, `references/evans-homepage-intro-final.md`) |
| 课程论文 / 期末论文 / 读书报告, 基于导师自己的书/讲座字幕, 严肃核查 | `references/academic-essay-from-source-materials.md` (+ `references/citation-fidelity-audit.md`, `references/verify-real-case-before-writing.md`, `scripts/md_to_reading_page.py`) |
| 主题自拟的「研究生学术发展」小论文（学术基本要素讲座等，无讲座材料、讲座内容未知） | `references/open-topic-grad-development-essay.md` — 不编讲座内容；**以当前项目谈未来**（FDL/SPACE·COOK/Morrow，Evans 只作起源一段）；方法论评述+生涯规划+写作心得；交付用 `scripts/build_course_paper.py`（见 academic-essay ref 的"可以直接交"条） |
| 把自己的作品/平台变成可发表 HCI 研究 (CHI/CSCW/DIS, SCI 期刊 vs 会议, 截稿日) | `references/hci-publication-planning.md` (+ `references/socrates-hci-propositions.md`, `references/morrow-student-studio-hci-propositions.md`, `references/journal-venues-design-education.md`) |
| 超长结构化文档, 访谈/口述 → 书稿素材, 长报告 | `references/large-structured-document.md` |

## Genre quick-rules
- **Proposal**: insight beats data — one sharp reframing for 命题前置分析, then 1–2 data points; bind the user's project feature→prompt clause; AI-agent capability honesty (语言层 vs 预制硬件层); cost estimates from token math with domestic model pricing.
- **Exhibition copy**: find the tension/contradiction for the hook; 2–3 registers (technical-poetic / cold-restrained / warm); translate thesis language into floor language.
- **Academic essay**: argument built from the instructor's own vocabulary (harvest .srt lecture subtitles); citation-fidelity pass (pseudo-quotes, wrong speaker, dangling footnotes); `.doc` files → read OLE stream with `olefile`. **Ship a submission-ready paper from v1** (user: 「真正的论文排版……名字学号全部填好……直接拿去交」): filled 封面, 摘要+关键词, 一、/1.1 编号标题, 页码, GB/T 7714 参考文献 — `scripts/build_course_paper.py`. No `#`/`**` may leak into any preview. When the user follows up with 「我要pdf…严格排版」, produce the PDF directly (no format questions): cover without page number + body numbered "— n —", 宋体小四 1.5倍, 上标[n], 悬挂缩进参考文献 — recipe `html-to-print-output` → `references/chinese-course-paper-pdf.md`; flag any inferred cover field (课程名, teacher name on cover) in the reply. "更深刻" = the student's own named propositions + method self-critique, not more summary.
- **HCI planning**: contribution type first (Wobbrock & Kientz), "product description → knowledge claim" rewrite; cut into independent propositions; fetch deadlines from official sites; deliver as a Pages link in Chinese.
- **Large docs**: 人物档案 table → 时代坐标轴 → chronological chapters for oral-history; verify with `wc` at end.

Related: `humanizer` (generic AI-ism stripping), `ai-kepu-oral-script` (spoken scripts), `ai-education-content-funnel` (course/marketing content).
