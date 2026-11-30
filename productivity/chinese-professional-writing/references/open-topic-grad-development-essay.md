# Open-topic "研究生学术发展" course essay (no lecture materials)

Trigger: a lecture-series / 通识 course (e.g. 清华「学术基本要素系列讲座」课号80800001) asks for「结合所在专业，撰写一篇有益于自身研究生学术发展的小论文，≥2000字，主题自拟（讲座议题拓展/前沿动态调研/研究方法论评述/学术生涯规划/写作心得与改进计划）」. User says "讲座讲了啥我也不知道，你根据对我的了解写". Filename/subject format usually 【系别-学号-姓名-论文题目】, emailed by a deadline.

## Approach that worked (user accepted first draft)
- **Don't pretend to know lecture content.** Never invent what a speaker said. Pick themes from the brief's allowed list that need no lecture: here = 方法论评述 + 生涯规划 + 写作/研究短板反思 (hits 3 listed options at once).
- **Spine = the user's real 毕设 Evans used as a test case, not a showcase.** Question: "作品做完了，写成论文它贡献了什么知识？" Honest answer: 还没有 — demo-scenario numbers (S15 介入分数0.31) are designed, not measured; 8-person interview can't carry an empirical claim; "得体卸载" not yet differentiated from prior work. Admitting weakness = credibility + anti-AI voice.
- **Method review canon for 艺术与科技/HCI design research** (all real; cite as paraphrase, no quote marks):
  Frayling 1993 (research into/through/for, RCA Research Papers 1(1):1–5); Zimmerman, Forlizzi & Evenson CHI'07 pp.493–502 (RtD + evaluation criteria: process documented, invention, relevance, extensibility); Gaver CHI'12 pp.937–946 (theory provisional/contingent/aspirational; annotated portfolios); Höök & Löwgren TOCHI 2012 19(3) Art.23 (strong concepts, intermediate-level knowledge); Schön 1983 Reflective Practitioner; Cross 1982 Design Studies 3(4):221–227; Wobbrock & Kientz Interactions 2016 23(3):38–44 (7 contribution types).
  Prior-art for Evans's "AI 该不该开口": Horvitz CHI'99 pp.159–166 mixed-initiative; Weiser & Brown 1997 calm technology (Beyond Calculation, Springer pp.75–85); Amershi et al. CHI'19 Guidelines for Human-AI Interaction.
- Structure (~3800 CJK chars body, 5 pp PDF): 一 答辩后剩下的问题 / 二 设计研究几种站位(评述) / 三 拿Evans拆成知识 / 四 三个短板(文献意识晚、过程没记录、评估方法陌生) / 五 研一补文献方法·研二小而完整研究(默认介入vs默认克制数周部署)·研三写作发表 / 六 结语.
- Body: no `**`, no 首先/综上, Chinese curly quotes, first person with real friction. Byline leaves 学号 blank `________`.

## Iteration history (what the user actually wanted — start at v3 next time)
- v1 (Evans spine, 学号 blank, md reading page) → accepted then superseded.
- v2 → user: 毕设是过去式，要谈未来，结合现在的项目（工作坊平台等）. Spine moved to FDL 工作坊平台 / SPACE·COOK / Morrow.
- v3 → user: 「写得更深刻……真正的论文排版……预览还有####……名字学号都告诉你了全部填好……直接可以交」. Final shape (~5600字, 10 pp, 15 refs, `scripts/build_course_paper.py`):
  封面 → 题目/副标题/作者行 → 摘要+关键词 → 一 引言：从一件作品到一组工具 / 二 方法论评述（2.1 RtD 知识藏在哪 Frayling·Zimmerman·Gaver·Cross·Schön·Höök&Löwgren；2.2 设计未来学 Dunne&Raby·Voros 未来锥；2.3 生成式AI实证 Doshi&Hauser·Meincke·Draxler·Han；2.4 两处空隙）/ 三 案例反思（3.1「未来的平均化」SPACE·COOK；3.2 AI 同时站在创作者与评图者两个位置 + Schön 1987 Educating the Reflective Practitioner；3.3 做工具的人评自己的工具 Greenberg&Buxton CHI'08 pp.111–120 + Wobbrock）/ 四 规划（问题收敛、三年、能力短板与风险预案、长远定位）/ 五 写作心得与改进 / 六 结语.
- Verified this session: Draxler TOCHI 31(2) Art.25 2024; Voros Foresight 5(3):10–21 2003; Han, Qiu, Cheng, LC CHI'24 doi 10.1145/3613904.3642133 (pairs of design/performance students co-prompting stage designs; two patterns: story-first vs image-first — NOT "peers reduce AI reliance", v2 had that wrong).
- Cover 院系 written as 「美术学院信息艺术设计系」— flag to user as a guess.

## Delivery
- md → `render.py`/`topdf.py` (copied from /root/thesis-refs with paths sed-swapped) → PDF; DOCX via python-docx (footnote `[^id]` → superscript `[n]` numbered by first appearance in body, refs hanging indent; assert no dangling ids). No pandoc needed.
- Reading page: `scripts/md_to_reading_page.py essay.md index.html` into new subfolder `evans-home/<slug>/` + docx/pdf download links; push, curl -sI 200 on page+docx+pdf.
- Reply checklist: 学号 blank, 系别 confirm, exact filename/邮件标题 format from brief, deadline + email address; state honestly that refs were from knowledge, not re-verified online this session (offer to verify).
