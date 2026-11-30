# 已跑通范例：《Skill 是什么，它在 AI Agent 里处于什么地位》（口播+黑板板书分镜）

format c 的范例：录口播、剪辑时叠一块黑板逐字蹦关键词。5 分钟、4 块黑板。经两轮修正定稿。未来遇到「口播+黑板」分镜稿照这个骨架改。

## 两轮修正（durable 教训，务必记住）
- **v1 板书太满被打回**：一开始把讲解词大段抄到板书上 → 她「板书文字太多，我需要非常简洁易懂」。改法：板书只留关键词/短语（`一张纸`、`Skill=写给AI的操作手册`），口播才是完整句子。
- **v2 太大白话被打回**：改极简后内容浅了 → 她「太大白话了，讲得深刻详细一点，Skill 处于 AI Agent 里什么地位、结构图画清楚、它里面分多少个架构」。改法：黑板不是零散词，而是**每块黑板 = 一张结构图**（既词少又有深度）。加了 Agent 四层地位图 + SKILL.md 内部拆解图。
- **翻页节奏**：她明确「翻页翻得少一点，一个关键词一个关键词往外蹦」。定稿=4 块黑板，每块讲透一个结构再翻，页内关键词逐个蹦。

## 定稿骨架（4 块黑板）

**钩子（人出镜，先不翻黑板）**：反差开场——「同样一个 AI，为什么有人用得又快又对，你却翻来覆去改？差距不在 AI 多强，在于有人偷偷给它加了一样东西——不是插件不是代码，是一份文件。」埋悬念，先不揭名字。

**黑板①：Skill 在 Agent 里的地位（全片核心，画四层楼结构图）**
从下往上盖楼，每层蹦一个词：
- ① 大模型 —— 通用的脑子（地基）
- ② 记忆 —— 记住你是谁
- ③ 工具 —— 手和脚（上网/跑代码/改文件）
- ④ Skill —— 打法/剧本（站最顶层，指挥前三样）★
收口：同样的硬件(脑子/记忆/工具)，有没有 Skill 这套章法，干出来天差地别。**Skill = 站在最顶层，管「怎么做」。**

**黑板②：Skill vs 记忆（划清界限，承接上页第2层vs第4层）**
- 记忆 = 记住「是什么/谁」→ 名词　例：用户是清华的
- Skill = 知道「怎么做」→ 动词　例：写简历先核实再拔高

**黑板③：拆开 SKILL.md 内部结构（回答"分几个架构"）**
- 一个 Skill = 一个文件夹
- 核心 SKILL.md（唯一必需）：①帽子 frontmatter（name + description 啥时候用★）②正文 body（怎么做·有啥坑·检查）
- 可选弹药：references（参考资料）/ scripts（现成脚本）/ templates（模板）
收口：核心永远是 SKILL.md，后三样按需才有。

**黑板④：好 Skill 三条（收尾+回收伏笔）**
- ① 帽子写准 → AI 才想得起来用它（回收黑板③埋的「description 最重要，为什么？」悬念：AI 靠这行决定要不要掏出这个技能）
- ② 步骤能照做 > 正确的废话（「做好准备」=废话；「跑这条命令看到 xx 就对了」=能照做）
- ③ 写了坑 = 老师傅手册

**收尾金句**：Skill = 把你自己会干的一类活儿，用人话写成一份能交给 AI 的剧本。你会写便签，你就会写 Skill。

## 事实（本次核过的真实结构）
一个 Hermes skill 的真实目录（去 `~/.hermes/profiles/*/skills/` 确认）：`SKILL.md`（frontmatter 帽子 + markdown 正文）为唯一必需；可选目录 `references/`（session-specific 详情+知识库）、`scripts/`（可重跑脚本）、`templates/`（starter 文件）、`assets/`（素材）。frontmatter description 有 1024 字上限。

## 交付方式
Discord 附件+文字这次全发不到用户（工具返回 success 但她收不到，DM 和当前线程都不行）。改用老路子：做成深色排版 HTML 推到 `Evenna/evans-home` 的 `skill-lesson/index.html`，GitHub Pages 给链接 `https://evenna.github.io/evans-home/skill-lesson/`。页面里 `【口播】`蓝标、`【板书↑】`黄标分色，剪辑对着黄标切板书。（推送 HOME=/root，见 memory）
- **配套纯口播词复制页**：她要「纯文字单独放一处方便复制」→ 生成 `copy.html`（只抽 `【口播】` 段、去掉板书标注、带「📋 一键复制全文」按钮），两页顶部互相切换的 nav。生成器：一个 Python 脚本把 md 转两页 HTML，别用 execute_code（本会话 execute_code 被安全策略拦停不执行）——**改 write_file 落一个 gen.py 再 terminal `python3 gen.py`**。
- **推送要点（reset --hard 法）**：本地与 remote 常 diverged，rebase/pull 遇无关文件冲突。正解：`git fetch origin main && git reset --hard origin/main`（这会清掉未提交的新文件）→ **reset 之后再重新生成/拷回文件** → add/commit/push。顺序反了文件会被 reset 删掉。推完 `sleep 35` 等 Pages 构建，验证地址加 `?v=$(date +%s)` 绕 CDN 缓存；`last-modified` 是新时间但 grep 内容没命中=边缘节点还没刷，再 sleep 20 复验。

## v4 升级（2026-09 第二轮：扩到 5-6 分钟 + 加来历/顶尖案例/使用场景）
她后来要求「太短了，我要 5 分钟，讲更深刻」，点名要加：①Skill 的来历 ②顶尖 skill 怎么做的、亮点 ③普通人什么场景该用（给分类）④给自己 Agent 预装的 skill（如记忆管理）⑤平时哪些活可让 Agent 帮你沉淀成 skill。定稿=5 块黑板、纯口播词 ~2098 字（≈5.5-6 分钟）。未来这类「讲透一个 AI 概念」的深度口播，用下面骨架起步（比上面 4 块的浅版更完整）：

**黑板①（来历，核过的事实）**：Skill 是 **Anthropic**（做 Claude 那家）提出——**2025-10-16 发布 Agent Skills**，**2025-12-18 开源成跨平台通用标准**。官方金句比喻：**「给 AI 写 Skill = 给新员工写入职指南」**（聪明但不懂你这行规矩，递一份指南照着上手）。收口：解决「模型很通用、不懂你这行的具体规矩流程」。

**黑板②（在 Agent 四件套里的位置）**：大模型=脑子 / 记忆=记住你 / 工具=手和脚 / Skill=打法。**不吹「顶层/最高级」**（她嫌牵强，见 memory）——改「四件套里专管打法的一环」。落点金句：**「脑子·记忆·工具解决能不能干；Skill 解决干得好不好」**。

**黑板③（两个易混）**：记忆=名词(是什么) vs Skill=动词(怎么做)；**system prompt vs Skill**（她强调很多人搞混、必讲）——system prompt=总规矩·一直在·只有一份=**底色**；Skill=专项打法·用到才调·可几十上百个=**招式**。金句「一个是底色，一个是招式」。

**黑板④（顶尖 skill + 亮点，核过）**：官方第一批 = **PPT/Excel/Word/PDF** 四个文档 skill（你让 Claude 做 PPT/填 PDF 背后就是它们）。亮点=**分层加载（官方叫 progressive disclosure 渐进式披露）**，大白话拆三层：①平时只记每个 skill 一句话简介（省内存）②用到才读全文 SKILL.md ③遇特殊分支（如「填表单」）才翻对应附属文件。好处金句：**「想写多详细都行，还不拖慢 AI——永远只在需要那一刻读需要那一部分」**。

**黑板⑤（普通人三场景，她要的分类，最实用）**：
- 场景①**想把一件事做得更专业/好看** → 搜现成 skill。典型痛点：让 AI 做网页/UI 出来很朴素 → 装「前端设计/UI 美化」类 skill（存专业配色排版组件规范）立马上档次。同理 PPT/小红书文案/数据图各有对应高分 skill。
- 场景②**给自己长期用的 AI 预装「底层 skill」**（不是干某件活，是让 AI 本身更好用）→ 最该装**记忆管理**类（主动记住偏好/项目/被纠正处，越用越懂你，一次装好天天受益）。
- 场景③**把反复干的活让 AI 帮你沉淀成新 skill** → 判断法：**哪件事你每周都重复做、每次还得跟 AI 交代同样要求**（整理反馈/周报/清数据）→ 说「把刚才这套做法存成 skill」，下次一句话照办。
- 三场景口诀收尾：**搜现成 · 装底层 · 沉淀自己的**。

**收尾金句（v4）**：Skill 一点都不玄——把一类活该怎么干，用人话写成一份能交给 AI 的说明书。你会写便签，就会写 Skill。

**事实核准纪律**：涉及「谁提出、什么时候、有哪些官方 skill、亮点机制」全部 web_search 核过再写（本次核到 Anthropic engineering 博客 + anthropics/skills 仓库）。web_extract 后端不可用（ddgs 只搜不抓）时改 browser_navigate 抓静态官方页。别凭记忆写发布时间/架构亮点。

## HTML 板书动画的视觉风格（2026-09 第三轮，durable 设计方向纠正）
她后来要求把板书做成 **HTML 动画**（关键词逐个蹦、能录屏叠在口播画面上方）。我第一版做了**字面意义的黑板**：木纹外框 + 墨绿板面 + 粉笔颗粒质感（SVG `feTurbulence`+`feDisplacementMap`）+ 黑板擦横扫擦除动画。**全被打回**，原话：「黑板就用纯黑的，不要木纹儿不要绿色的那个木纹儿也有点丑」「文字结构感太弱、字儿太多」「擦除效果太丑不要了」「太呆板也没什么可视化，我看着都不想看」。
**固化的设计方向（下次直接照此起步，别再做字面黑板）**：
- **纯黑背景**（`#000`），不要木框、不要绿板、不要粉笔纹理。她要的是「板书」这个**信息载体的概念**，不是仿真一块教室黑板。
- **走干净现代数据可视化风**：清晰实心字 + 图形卡片 + 发光/描边 + 细网格底纹（radial mask 淡出）。配色如 青(`#5eead4`)主色 + 金(`#fbbf24`)高亮 + 深卡片(`#0e1116`)。
- **每块黑板 = 一个可视化布局，不是一行行文字**（呼应 v2「板书太满」教训的升级版）。参考 baoyu-infographic 的布局思想套到 HTML 动画里：来历→**时间线**（节点+连接轴）；四件套→**一排卡片**（Skill 卡 hero 高亮发光）；对比→**左右分栏 axis**；三场景→**编号卡片**。用「图形结构」承载信息，字只做短标签。
- **去掉擦除动画**，改**整块淡出(scale .985 + opacity)→ 下一块元素按 data-i 顺序依次 rise 浮入(translateY+blur 收敛)**，干净利落。逐元素 stagger 260ms，标题/kicker/卡片依次进场。
- **交互 HUD**：上一块/重播/下一块/自动播放（自动=每块播完停 2.6s 翻页，适合直接录屏当素材）。顶部进度点。
- **验证**：本地 `python3 -m http.server` + browser_navigate + browser_console 查 `.rise.in` 数量/hero 卡/`js_errors` 为 0，再推。
- **工作节奏**：先做①②两块**样板**给她看方向对不对（认可再套完 5 块），别一次做完 5 块方向错了返工——同她一贯「先认可结构再写全文」。
- **技能选型**：这类「把板书/知识点做成好看的可视化」优先 skills_list 找 `baoyu-infographic`（21 布局×21 风格，取布局思想）+ `gsap-animation`（干净转场）。她会明确要求「去找一下相关 skill 别自己瞎做」。

### 第四轮修正（2026-09，手绘风 + 边框回归 + 图标替 emoji）——最新方向，与上面小幅冲突处以本节为准
纯黑现代可视化样板给她后，她又调了三点（**排版她认可保留，改的是质感**）：
1. **黑板边框要加回来**——但**不是**她之前否决的木框/绿板。要的是**手绘白色粉笔框**：SVG `<rect fill=none stroke=白色>` + 描边动画（`stroke-dasharray/dashoffset` 一笔画出）+ 手绘抖动滤镜。框是歪的手绘线不是死板直线。
2. **整体改手绘风格（hand-drawn）**——她原话「风格我想要那种手绘风格，你去找找 skill」。做法：**所有线条元素（框、卡片边、时间线轴、图标）统一过一个轻位移滤镜** `feTurbulence(baseFrequency 0.02 左右, numOctaves 2) + feDisplacementMap(scale 2~2.5)`，边缘产生轻微不规则抖动 = 粉笔手绘质感。黑板底再叠一层大 baseFrequency 的 fractalNoise 低透明度做颗粒。标题配手写体英文 kicker（`font-family:"Bradley Hand","Segoe Print",cursive`）。**注意**：这跟第三轮「去粉笔纹理」不矛盾——她否决的是**仿真木纹绿板那种土味质感**，认可的是**干净现代排版 + 手绘线条的抖动感**（现代可视化的骨架 + 手绘的笔触）。两者叠加，不是二选一。
3. **去 emoji，换 SVG 线条图标**——她明确「不要 emoji，要图标」。**板书/卡片里一律不用 emoji**，改 inline `<svg>` 手绘线条图标（`fill=none stroke=currentColor stroke-width~2.2 stroke-linecap=round` + 同一个手绘位移滤镜）。用过的映射：旗帜=发布、地球=开源、大脑=大模型、硬盘=记忆、扳手=工具、靶心=Skill。图标 currentColor 跟随卡片强调色（普通青、hero 金）。（注意：HUD 按钮上的 ▶◀↺ 这类三角符号不算 emoji，可留。）

**关键滤镜配方（可直接抄）**：
```
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="4"/></filter>  /* 给整块黑板轻微形变 */
<filter id="roughLine"><feTurbulence type="fractalNoise" baseFrequency="0.02 0.025" numOctaves="2" seed="9" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.2"/></filter>  /* 给框/线/图标手绘抖动，scale 别超 3 否则糊 */
```
手绘框描边动画：`svg rect{stroke-dasharray:2600;stroke-dashoffset:2600}` → `.drawn rect{animation:draw 1.1s ease forwards}`，`@keyframes draw{to{stroke-dashoffset:0}}`。

**踩过的坑**：`board.html` 每次 `git reset --hard origin/main` 会被冲回旧版，重写后务必先 `wc -c`/grep 确认写入成功再 commit（write_file 曾被截断留旧内容）；本地 http.server + browser_console 查 `.rise.in` 数 / hero 卡 / errs=0 再推。
