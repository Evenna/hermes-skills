# 结果站页面打磨（v33–v37，用户反馈 → 做法）

## 用户反馈原话要点
- 「cooking 完成后上面那一大段总结排版有点丑」→ 要好好设计，不是加个底色框。
- 「便签点进去的详情页，往下滑时左边图片先往上滑一点又卡在那里，动效不好」→ 不要 sticky 卡半截的效果。
- 「便签墙不需要再分 所有便签/已收藏，我圈出来就已经圈出来了」→ 不做筛选 tab，马克笔圈就是唯一的标记方式。
- 「烹饪很久结果只有 3 个，是随机的吗」→ 要能大白话解释出点子个数的规则（见下）。

## 结果页总结 = 「主厨札记」（journal.js `potBlock` + journal.css v36 块）
- 结构：`aside.pot-note` 两栏 grid。
  - 左 `.pn-main`：小号字距 kicker「主厨札记」→ 衬线 h3（`pot.label`）→ 红色左竖线 blockquote（`fusion`，无底色）→ 正文 `.pn-note`（14.5px / 1.85，颜色够深）。
  - 右 `dl.pn-side`：左细竖线分隔的边栏；每行**标签在上、内容在下**（窄标签列会把「想更落地，只留」挤断行）；冲突用 `ol` + `decimal-leading-zero` 红色编号；suggest_keep 做成胶囊 span。
  - 顶部 1px 深色细线，杂志感；手机端单栏，边栏改顶线。
- 坑：h3 加 `word-break:keep-all` 防「窗/景」拆词；blockquote 用 `text-wrap:balance` 防孤字；`[data-focus-title]:focus{outline:none}` 去掉标题黑框（程序化 focus 导致）。
- 测试：示例轮 `pot:null`，需在 puppeteer 里往 `spacecook.round.v1:example-1` 写一个假 pot 再 reload 才看得到。

### v38 修正（用户：「左边太多右边太少，不平衡；还要往下滑才看到左下小锅」）
- **平衡 = 等宽两栏 + 按内容量分配**：`grid-template-columns:1fr 1fr`。左栏只放 kicker + h3 + blockquote（引用 `-webkit-line-clamp:3`），右栏放 note（clamp 2）+ 冲突（≤3 条）+ 只留胶囊（≤5 个），用 `padding-top:~20px` 让右栏首行对齐左栏标题。右栏空时加 `.pn-solo` 退成单栏。**不要**左边塞长文、右边只放几个标签。
- **结果页 16:9 一屏放下**：压缩 heading/札记/spread 的上下间距；桌面端用 `.round-reading{display:flex;flex-direction:column;justify-content:center;min-height:100%}` 让大屏也垂直居中，不在下方留大片空白。小锅用 `position:fixed;left:-6px;bottom:4px`，和便签墙、我喜欢的 idea 页的位置保持一致。footer 加 `padding-left` 给小锅让位。手机端小锅改成 `position:relative` 放到底部居中，不然会盖住便签。
- **冲突列表 li 不要 `nowrap`**：手机上会被截掉，而且不显示省略号。
- 验收：puppeteer 在 1440×810 和 1920×1080 下量 `#journal.scrollHeight == clientHeight`（等于就说明不用滚），390×844 另测；然后用 vision 只问硬伤。

## 配方条有的点得开有的点不开（v38 bug）
- 原因：`journal.js` 的 `inspect` 动作走的是 `inspectClue()`。如果这张卡在主页画布上有节点，函数会去**展开画布节点**，而画布被 journal 浮层挡住，看起来就是「没反应」。只有画布上没有的卡才会走弹窗。
- 修复：在 journal 里直接调 `inspectClueDialog(clue)`。
- 验收：puppeteer 逐个 click `.recipe-strip button`，检查 `#clueDialog.open`，要求 6/6 都打开。
- 通用经验：用户反馈「有的行有的不行」时，先找函数里按条件分流的分支（这次是 `if(n)` 提前 return）。

## 详情页滚动（editorial.css v36 + `bindHeroParallax()`）
- 原来 `.ed-figure{position:sticky}` + `max-height:calc(100vh-140px)`：右栏比图短时，图先上滑再卡住 → 用户嫌。
- 改为：figure 正常随页面滚动（`position:relative`），图片在 `overflow:hidden` 框内 `scale(1.16)` + 按视口位置 `translate3d(0, ±7%, 0)` 的轻视差，rAF 节流，监听的是 `#journal`（滚动容器是 `.journal`，不是 window）。去掉 hover 放大的 transition 避免和视差冲突。reduced-motion 时不绑。
- 验收：puppeteer 设 `#journal.scrollTop` 为 0/150/300/450/700，figure.top 应线性减少（不再停住），img transform 连续变化。

## 点子个数规则（worker `cook()`）
- 正常 4 个（3 稳 + 1 野）；锅况 overflow（≥10 张卡或单类 ≥4 张）只出 3 个；4 个并行展开中有失败的会被过滤，可能少 1 个。不是随机。
- 是否在 overflow 也固定出 4 个：已问用户，待拍板。

## 首页挑战卡文字被省略（v44，用户：「全是省略号，每个都要点开，不知道选哪个」）
- 原因：`forge.css` 的 `.challenge-face` 设置了 `white-space:nowrap`，`>span` 又设置了 `overflow:hidden;text-overflow:ellipsis`，长六边形里的「想 A ↔ 又 B」被截断。
- 修复：只作用于 `.tile[data-kind=challenge]:not(.expanded)`（不能碰展开态）。
  - `.challenge-face` 设 `white-space:normal`，并减小 gap 和 padding。
  - span 取消 overflow 和 ellipsis，字号约 13.5px × `--map-scale`，`line-height:1.28`，`text-wrap:balance`，最多折成两行。
  - 两端 svg 缩到约 20px，`↔` 约 17px。
- 验收：用 puppeteer 遍历**全部**挑战卡（不只看视口内的），检查 `span.scrollWidth>clientWidth` 的数量应为 0。整屏截图太小，vision 看不清字，要用 `deviceScaleFactor:2` 对卡片区域 clip 放大截图后再问。
- 卡片互相叠压、被分组标题牌或屏幕边缘挡住，这是地图原有的排布（拖动地图就能看到），不属于这次的问题。汇报时要说明，并问用户要不要处理。
- 通用原则：用户要做选择的列表或卡片，不能只露半句话、点开才看全。宁可折行或缩小字，也要让文字完整。

## 视觉 QA 方法
- 通过网关 `/chat/completions` 带截图做设计评审（`/tmp/vq.py "<prompt>" img1 [img2]`，**prompt 在前，图片路径在后**）。先问「最需要改的 1-2 点」迭代，最后问「只指出硬伤，没有就说没有」作为收口。

## 多会话并行改仓库
- push 前 fetch+rebase；常见冲突只在 `index.html` 的 `?v=` 版本号：取对方（`git checkout --ours` 在 rebase 中 = 上游）结构，再把版本号 bump 成更大的号（如 `20261128-35` → `-36`），`GIT_EDITOR=true git rebase --continue`，**rebase 后重跑功能测试**再 push。
- 坑：rebase 时如果远端已经 bump 到更高的号（例如你写 -38，远端已经是 -39），你的提交虽然进去了，但版本号不变，浏览器还会用缓存里的旧 CSS/JS。push 前后都要 `grep -o "20261128-[0-9]*" index.html`；如果号没变，再 bump 一个更大的号（-40）push。然后 curl 线上的 css/js，grep 新代码的标记，确认已经生效。
