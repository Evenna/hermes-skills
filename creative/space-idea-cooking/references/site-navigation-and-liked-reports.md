# space-cook 结果站导航 v2 + 便签墙工具 + 「我喜欢的idea」报告页

## 用户的决定（nav1 被否之后，用户确认 + 补充修正）
- nav1 的做法被用户否掉了：顶栏三个 tab（选材 / 本轮灵感 / 便签墙）+ 面包屑 + 想法切换条。用户不要这种「tab 导航」。
- **左上角返回 = 回到上一个界面**（从哪来回哪去）：
  - 从便签墙进详情 → 回便签墙；
  - 从结果页进详情 → 回结果页；
  - 从结果页返回 → 回烹饪页；
  - 从「我喜欢的idea」进详情 → 回报告页。
- **顶栏右上角只放「便签墙」和「我喜欢的idea」**。不要「本轮灵感」tab，「选材」也不做成 tab；点品牌名或小锅回首页。
- **出锅后进本轮结果页**，结果页**左下角放小锅**，点了回首页（选材）。
- **便签墙右下角工具条**：
  - 小锅：回选材；
  - 马克笔：圈便签。**只是标记，不算喜欢**；
  - 垃圾桶：便签抖动，把便签拖进桶里就删除。
  - 便签原来的拖动功能要保留。
- **详情页**：重新排版，「深入研究」放在**最底部**；点了调 DeepSeek，接着这个想法往下想。研究过的便签在墙上要高亮。
- **「我喜欢的idea」**：
  - **只收深入研究过的**，马克笔圈过的不收；
  - **不用便签墙排版**；
  - 展示研究完的**完整方案报告**（左侧列表 + 右侧报告正文）。

## v3 修正（用户第二轮反馈，已上线，以此为准）
- **小锅全站统一 = 结果页那口锅**：左下角 + 锅里放 2 张卡片小图 +「继续选材」。所有页面（结果页 / 便签墙 / 我喜欢的idea / 报告页）共用一个组件 `panButton(round = rounds.at(-1), extra='')`，不要各页各写一份 mini-pan。便签墙用 `panButton(null,'wall-pan')`，position:absolute 放左下；liked 页 position:fixed。左下原有的缩放条 `.history-tools` 要往右挪（`left:136px`，手机 112px），不然会被锅挡住。
- **工具角标 = 立体实物图，质感和锅一致**：不要 SVG 图标，也不要圆形白底。马克笔、mac 风格的金属网眼废纸篓（空桶和满桶两张）都用 gpt-image-2 生成：参照 pan.png 的风格，放洋红底，抠图后转 webp（`assets/kit-marker|kit-bin|kit-binfull.webp`）。满桶用 `/images/edits` 在空桶图上加纸团，保证两张是同一只桶。生图和抠图流程见 third-party-ai-tools。
- **垃圾桶不用点**：删掉 `mode-bin` 模式。在便签墙上拖任意便签时都检测垃圾桶：拖动中加 `bin-ready`（桶放大到 1.1）；拖到桶上 `overBin` → `bin-hot`（桶放大到 1.32 并晃动）；松手调用 `tossNote`。丢过东西后加 `is-full`，换成满桶图（`anyRemoved()` 扫描 `spacecook.removed.v1:*`，渲染时恢复状态）。pointerup 和 pointercancel 都要清掉 `bin-ready` 和 `bin-hot`。
- 马克笔仍然是点一下进入圈选模式。按下后笔翘起来（-28° 并上浮），**同时会拦截拖动**。所以测试拖删前要先再点一次马克笔退出圈选模式，否则测试结果是 `gone:false`。
- 自测：`v2.mjs` 的 toss 改成直接拖（不再先点桶），断言 `gone:true`、`ls:'true'`、className 里有 `is-full`。拖到桶上时在 pointermove 期间读 className 和 transform，确认有放大反馈。截图里的「hot」状态是瞬间的，vision 不一定能看出来，以 DOM 数据为准。

## 实现要点（journal.js，hash 路由）
- 路由靠 `hashchange`，不用 pushState。返回逻辑全靠 hash 参数，不建自己的栈：
  - `#idea=ID&from=history|liked|round&rf=…`，其中 `rf` 记录结果页自己的来源；
  - `#round=ID&from=history`；
  - `#liked=ID`。
  - `back()` 按 `from` 判断该回哪里。
  - 在报告页列表里切换条目时用 `history.replaceState`，避免返回键要按好几次。
- 本地存储 key：
  - `spacecook.report.v1:<id>` = `{text, at, used}`：有这个 key 就算「喜欢」，同时用来做墙上高亮（`.is-studied` + 一条胶带）；
  - `spacecook.circled.v1:<id>`：马克笔圈；
  - `spacecook.removed.v1:<id>`：删除。删除后便签不渲染，组轮廓要重算，整组空了就移除这一组。
- 墙的模式状态 `wallMode` 取 `''`、`'marker'` 或 `'bin'`：
  - 马克笔模式：pointerdown 直接切换圈，不触发拖动；
  - 垃圾桶模式：拖到桶附近（命中区外扩 26px）松手 → 便签缩小飞进桶里；
  - 按 Esc 退出模式；
  - 切到墙以外的页面时清空模式。
- 手绘圈：用 SVG path 加 `pathLength=1`，按 id 做 hash 抖动；新画的圈用 dash 动画画出来。
- 深入研究时，详情页按钮变成「正在深入研究」，副文案每 2.6s 轮播一句有趣的思考小句（不写步骤名）。研究完：如果用户还停在这一页，就跳到报告；不在的话弹 notice。

## Worker `/api/research` 的 report 模式
- 请求体为 `{mode:'report', user}`。使用固定的 `REPORT_SYS` prompt，要求：
  - 先质疑：为谁？为什么非得在太空？软肋在哪？
  - 写出便签里没有的新东西；
  - 现实事实没把握就标「待查证」；
  - 大白话。
- 输出固定的二级标题：一句话方案 / 为谁、在什么时刻 / 为什么非得在太空 / 它具体长什么样 / 关键设计决定 / 最可能被怼的地方 / 风险与伦理 / 怎么最快验证 / 下一步。总长 1200–2000 字。
- 和 `/api/cook` 一样走流式保活：每 10s 发一个空格，最后再写 JSON。深度思考 deadline 100s，失败或内容过短时退回不思考模式（60s）。前端 timeout 150s。
- 前端用轻量 `mdLite()` 渲染 h3/h4/ul/ol/blockquote/**粗体**，不引第三方库。

## 坑
- 删除顶栏 tab 时，要同步删掉 `init()` 里对 `#tabCanvas` / `#tabRound` 的 `onclick` 绑定，否则会 null 报错，整个页面白屏。
- `app.js` 里 `#openDeck` 的文案还写着「本轮灵感」，要一起检查。
- 改完先跑 `node --check journal.js` 和 `node --check worker/src/index.js`，再用 puppeteer 走一遍：墙 → 详情 → 返回、结果页 → 返回、马克笔 / 垃圾桶。

## 已验证的自测清单（nav2，puppeteer 脚本 `/tmp/shot/v2.mjs` 的写法）
- 预置 localStorage：放一条历史轮次，再给它写一条 `spacecook.report.v1:<id>`，模拟「已研究」。
- 每一步都记录 `location.hash`，断言下面这条链路：
  - `''` → `#history=`
  - → 马克笔圈：`circles` 应为 1
  - → 垃圾桶拖删：`removed` key 为 `'true'`，节点消失
  - → `#idea=X&from=history`
  - → 返回 `#history=`
  - → `#liked=X`
  - → `#idea=X&from=history`
  - → `#round=…&from=history`
  - → 结果页左下小锅回到 `''`
- 顶栏 tab 文本应恰好是 `['便签墙','我喜欢的idea']`；有报告时计数徽标会显示为 `我喜欢的idea1`。
- `pageerror` 必须为空。
- 没有 vision 时，用 `getBoundingClientRect` 量这几处：wall-kit 在右下、结果页小锅在左下、报告页左栏和右栏不重叠。
- 报告质量：本机连不上 DeepSeek，用 cron + KV 在云端实测（做法见 static-page-github-pages 的 `references/cloudflare-worker-backend.md`）。实测一次约 43s，写了 2600 字，9 个小标题齐全。

## 和其他会话同时改仓库
另一个会话可能在同时推美术或动画版本（v29–v32：配图库、颠勺、装盘），一轮里撞车两次。处理方法：
- push 前再 fetch 一次。
- CSS 冲突两边都留。
- 自己重写过的函数取自己的版本，再确认对方的 `assignArt` / `assets/ideas` 调用还在。
- 版本号取比两边都新的号。
- `index.html` 只有版本号冲突时（对方可能还新加了 css/js，比如 editorial.css、glass-refraction.js），**取对方的文件**（`git checkout --ours`，rebase 里 ours = 上游），再用 sed 把版本号统一加 1，**不要取自己的版本**，否则会丢掉对方新加的引用。之后重跑 `node --check` 和 v2/v3 自测，再 push。
- 汇报时说明对方的新内容已保留。
