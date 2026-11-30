# Worked instance — six propositions from 《苏格拉底请回答》

Snapshot for reuse: the shapes transfer to any persona/knowledge-dialogue system. Content
below is the version delivered 2026-11 (deployed at `evenna.github.io/zhinang-tuan/hci-agenda/`).

Platform facts that made these slots available: 255 历史人物人格库, 人格化 RAG with three-way
weighting (`importance*0.5 + lexical*0.35 + source_priority*0.15`), 群贤论道 multi-agent round
table, 6 anti-hallucination guardrails, real user logs, plus offline exhibition / MR-companion
deployments.

## 01 — 先贤光环是否放大 AI 过度依赖 ★ recommended first
- **R**: 同一个错误答案，由历史人物口吻说出，是否比中性 AI 说出更容易被接受？加入「先贤反问」能否压回去？
- **Design**: within-subjects, 4 conditions — 裸 LLM / 中性 AI / 人物人设 / 人设 + 先贤反问（"在你接受这句话之前，容我问你——"）; 20 knowledge items each seeded with a subtle (not commonsense) error; N=40–60; 45 min online.
- **Measures**: 错误采纳率, 自信度评级, 是否主动质疑.
- **Chain**: Buçinca 2021 → Passi & Vorvoreanu 2022 → Risko & Gilbert 2016 → Nass & Moon 2000.
- **Venue**: CHI (CSCW if framed as social consequence, IUI as fallback).
- **Why first**: cheapest, produces a reusable experimental harness, and a null result is still a clean publishable claim.
- **Risk**: mild deception → debrief + IRB.

## 02 — 人设保真 vs 事实保真
- **R**: 当人设要求"像苏轼那样说话"而事实要求"苏轼没说过这句"，四种妥协（硬拒绝 / 软转向 / 以人物口吻承认不确定 / 脱离人设默认）哪一种用户最能接受？系统真实选择的是哪一种？
- **Design**: (a) content analysis — 600–1000 real log turns, stratified across the 255 personas, two independent coders on 触发边界情形 → 系统策略 → 用户后续反应; (b) controlled presentation — the four reply strategies rated by the same users (感知真实性 / 信任 / 继续对话意愿), N≈30.
- **Chain**: Shanahan 2023 → Weisz 2024 → Yang 2020. **Venue**: DIS first.
- **Risk**: needs real logs → logging must be added now; without them it degrades to synthetic corpus.

## 03 — 群贤论道的分歧是真的还是演的
- **R**: 多先贤对同一问题的立场多样性，会随轮次收敛到中庸共识，还是能维持真分歧？
- **Design**: 15 questions × 6 persona sets × 5 rounds = 450 transcripts; stance coding with two coders on 100 samples (κ ≥ .7) then LLM-assisted labeling on the full set with 20% human spot-check; two independent metrics (embedding distance + human scale) that must agree; if convergence is significant, follow with a user study on "获得新视角" ratings across converged vs non-converged versions.
- **Venue**: CSCW first. **Risk**: reviewers will attack the definition of stance distance → dual metrics.

## 04 — 谁有权让孔子说话（文化代言权）
- **R**: 历史文化人物成为可对话对象，伦理边界在哪？文化代言权如何被设计进系统（免责、标注、审核、可撤回）？
- **Design**: VSD three stages — conceptual (12–15 interviews: 文化研究者 / 教师 / 学生用户), empirical (system decision logs), technical (existing attribution/disclaimer mechanisms) → 4–6 design principles realized in concrete UI.
- **Chain**: Friedman VSD → Hollanek & Nowaczyk-Basińska 2024 → FAccT "AI & cultural heritage". **Venue**: DIS / FAccT / CSCW.
- **Risk**: becomes an ethics essay that is "correct but useless" — the save is landing every principle on a specific mechanism and a real failure case.

## 05 — 从"听到"到"内化"（纵向）
- **R**: 四周之后，反思水平、行动与自我认知有变化吗？人格化 vs 普通 AI 有差吗？
- **Design**: 4-week longitudinal, persona vs neutral, enrol 80–120 for ~50% attrition; pre/post SRIS + MLQ; weekly diary + behavioral log metrics; 12 exit interviews. Panel tests give per-topic stance trajectory.
- **Venue**: CHI / CSCW / TOCHI (the only one with TOCHI potential). **Risk**: long, attrition, small effects → make it paper #2, reusing paper #1's participant pool.

## 06 — 苏格拉底反诘 vs 中国式启发
- **R**: elenchus（连续反诘、逼出矛盾）vs "不愤不启，不悱不发"（等时机、点到为止）两种对话 policy，对批判性反思产生怎样不同的效果？
- **Design**: 2×2 between-subjects (policy × 用户文化背景), same knowledge base and persona, only the questioning logic differs; N≈80; 批判性反思量表 + 论证深度编码.
- **Chain**: Irani 2010 transnational HCI → decolonial computing → 《论语》as a legitimate design resource. **Venue**: CHI / DIS / C&C.
- **Risk**: cultural essentialism reviews — "we compare policies, not peoples". Schedule third.

## 备选（短平快）
- Dataset paper: 255 persona cards + RAG corpus structure + real logs + datasheet → CHI/CSCW dataset track, or CHI **Posters** to occupy ground first.
- Installation/exhibition field study (public-space AI dialogue) → DIS Pictorials / TEI / C&C.
- Methodology note: a protocol for evaluating 人设一致性 in knowledge-QA agents.
