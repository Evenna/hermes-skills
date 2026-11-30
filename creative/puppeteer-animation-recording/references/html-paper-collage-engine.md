# HTML 纸拼贴 motion 引擎（实拍纸片 + 确定性逐帧渲染）

适用场景：AI 科普 / 口播配画面，用户要求「高级、灵动、时尚、有设计感，不能像 PPT」，要有大量真实素材、拼贴艺术感、节奏感，并且要「像动画片一样把概念可视化讲清楚」。
它是 gbro-collage-broll（AI 生图 + Seedance）的可控替代方案：每一层、每一帧都能精确控制，文字准确，可以重渲染。

## Evenna 的审美与纠正（硬规则）
- **v1「PPT 感」会被直接否掉**：居中大字配淡入、板板正正的卡片排版都不行。要有撕纸、叠层、错位、旋转纸片、网点、手绘标注、票根、印章。
- **颜色要分开**：一个镜头里用红色写了字，就不能再用红色划线，否则会「黏在一起」。
  红色每镜只能用一处（要么强调字，要么标注线）。标注线默认用蓝色，芥末黄只给核心段和徽章。
  每镜在数据里声明 `accentText` 和 `accentLine` 两个字段，engine 在挂载时校验，同为红色就直接 throw，不要只靠肉眼检查。
- **真实素材要多**：每镜至少 1–3 张实拍纸片，不能一镜只有字。
- **分镜要详细**：参见 SKILL.md 的「Shot list」一节。

## 配色（v2 定稿）
纸色 #EDE6D6 / #E3DAC6，墨色 #14100C，红 #D93A2B，蓝 #1E3C8C，芥末黄 #E0A32E，奶油 #F6F1E4。
背景分 paper（纸底）和 ink（墨底）两种，交替使用来制造节奏。

## 管线
1. **素材**：mixkit 按 ID 直接下载 `https://assets.mixkit.co/videos/{id}/{id}-720.mp4`（分类页 HTML 是 JS 渲染的，解析不到链接）。
   下载后检查文件大小，只有 111 字节的是坏 ID，直接丢弃。部分 10 万以上的新 ID 用这个直链拿不到。
2. **make_art.py**：从实拍片里抽静帧，用 PIL/numpy 做成拼贴纸片：
   - 双色调（duotone）：墨色和纸色之间做映射；
   - 网点（halftone）；
   - 白纸边（keyline）：对 alpha 做膨胀；
   - 撕纸边：对边缘 mask 加噪声扰动。
   输出 `assets/p_*.png`，46 张约 21M，耗时约 36s。
   numpy 坑：`np.minimum.reduce([a,b,c])` 在形状不同时会报错，改成嵌套的 `np.minimum(np.minimum(a,b),c)`。
3. **shots.js**：REEL 数组，每镜包含 `{kind, bg, dur, accentText, accentLine, ...}`。
   kind 是镜头语法，共 16 种：open / montage / figs / split / kinetic / stamp / reveal / strip / loop / annot / tickets / bars / quote / slam / map / end。
4. **engine.js**：每种 kind 对应一个 DOM 构建函数，入场写成 CSS keyframes，配合 animation-delay。
   `__seek(t)` 的做法是对 `document.getAnimations()` 逐个调用 `pause()`，再设置 `currentTime = t*1000`，从而实现确定性渲染。
   入场时长 0.25–0.30s，ease-out，禁止弹跳和回弹。
5. **stage.html**：暴露 `__mount(i)` 和 `__count()`，支持 `?shot=&t=`，方便单镜预览。
6. **render.js**：用 puppeteer 按 25fps 逐镜逐帧 seek 并截图为 jpg。传入 `stills` 参数时每镜只出一张，用来快速出样张。
   一次实测：18 镜、1225 帧，用时约 49s。
7. **qa.js（关键）**：用 DOM 几何代替肉眼做 QA。思路是对每镜 seek 到结束时刻，然后用 getBoundingClientRect 检查三件事：
   - EDGE：越出安全区（上下 8%、左右 6%）；
   - OVERLAP：文字框和文字框相交；
   - 字压图：文字框落在纸片图上，且不在专门设计的压字区内。
   每镜都要 OK 才能渲染全片。子代理没有看图能力时，这是唯一可靠的版面 QA 手段。
8. **编码**：用 venv 自带的 ffmpeg（带 libx264）编码，参数 `-c:v libx264 -b:v 20M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart`。
9. **发布**：放到 `evans-home/<slug>/`，包含 index.html、mp4、stills/、stills_sheet.jpg，然后 push，并用 curl 确认返回 200。

## 常见版面 bug 与修法（qa.js 抓出来的）
- 大字压到纸片：把字号从 118 降到 96，或者把纸片挪到另一侧。一行中文不超过 12 字。
- 票根或数字卡里大数字和小字重叠：line-height 至少 1.05，给小字留足 margin-top。
- strip（横向胶片带）标签越界：卡片间距要按卡片宽度加 gutter 来算（例如 380），不能写死 250。
- annot 标注压到图：把 micro 文字和 rule 线放进深色留白区，不要叠在图上。
- 旋转的纸片会贴边甚至出画（例如 x=1520、宽 380、旋转 -4.5°）：按旋转后的包围盒检查越界。
- SVG 标注层要加 `pointer-events:none`；模板字符串里漏写反引号会导致整片黑屏，用 stills 模式看 JS 错误数（目标是 0）。

## ⚠️ 标题「下沿被切掉 + 下划线看不见」（用户实际看片时发现，qa.js 没抓到）
症状：用户反馈「标题下面好像划了线但看不到线，像是字被切掉了一截」。问题出在渲染，不在线的颜色。
- **根因 1：逐行 rise 遮罩把字形切掉了**。`.big .ln{overflow:hidden}` 配合 `line-height:.94`，行框比思源黑体 Heavy 的实际字形矮，每行底部被固定裁掉 22–31px。这个裁切不随动画结束消失，整个镜头里一直存在。
  修法：保持视觉行距不变，只把遮罩框扩大，用 padding 撑开、再用负 margin 抵回去：
  `.big{display:flex;flex-direction:column;align-items:flex-start}`
  `.big .ln{overflow:hidden;padding:.2em .12em .3em;margin:-.2em -.12em -.3em}`
  起始位移从 `translateY(115%)` 改为 `140%`，保证遮罩扩大后入场前字仍被完全藏住。
  遮罩只扩到约 .16em 时仍有 2–5px 被切，所以要用 `.2em/.3em`。
- **根因 2：下划线 y 坐标是按估算行高写死的**。字号一改，线就落进字里，再被遮罩切掉，看上去像缺了一块。
  修法：在 stage.html 的 `__mount` 之后调用 `__underlines()`，逻辑如下：
  - 先把所有动画定格到结尾；
  - 对 `top ≥ 200` 的 `.rule`，找到水平方向有重叠、且位于它上方的最低一个大字块；
  - 用 Range 的 `getClientRects()` 量出该字块的**字形底边**；
  - 把线的 top 设为字形底边加 `max(22px, 0.16×字号)`，粗细至少 6px；
  - 最后把动画还原到 0。
  顶部的章节小短线（y≈130）不参与调整。
- **QA 要补一项 CLIP 检查**，qa.js 的盒子检测只看元素框，看不出字被裁：对每个 `.big .ln`，用 Range 量 `firstElementChild` 的字形 bottom，若大于行框 bottom，判定为 CLIP。同时检查每条 rule 是否与字形矩形相交。
  这两项归零才能出片。修完后全片 18 镜实测 0 裁切、0 压字。
- 通用教训：DOM 检查必须量**字形**（Range rects），不能只量元素框。`overflow:hidden` 加紧行距产生的裁切，在元素框层面是看不出来的。

## 流程礼节
先出 stills_sheet，给用户确认方向，再渲染全片。修复脚本如果因等待批准超时被拦截（BLOCKED），不要绕道重试，要等用户明确同意（例如回复「修」）。
