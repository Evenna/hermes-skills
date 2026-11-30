# 作品集项目排版（把一个项目的散料排成几页作品集）

触发：用户说「把 XX 项目排成作品集 / 像我另一个作品那样排 / 整理成作品集页」，通常附一张已排好的参考图 + 论文 PDF，素材散在多个 GitHub 仓库里。

用户要的是三样东西，汇报时都要给：**排版成品**、**还缺什么素材**、**这几页怎么讲**（每页一句话的叙事线）。

## 0. 先量参考图，再定页面尺寸（本次踩的坑）

- 先算参考图里一页的宽高比，再写 `@page`。张一文的宇宙回声参考图每一行约 3.56:1，也就是**两个 16:9 并排的跨页**，封面是其中半页；`Evenna/me` 仓库里的作品集页是 3840×2160。
- 本次没量就按 A4 横版（297×210mm）排了 7 页，比例和她的版式对不上。下次默认 16:9 单页或 32:9 跨页，除非她指定 A4。
- 参考图的固定结构：左上白色竖条 + 章节标题；黑底；每页一张大图压底或占半页；小字说明分 2–4 栏。
- 宇宙回声的章节顺序可直接当骨架：封面（编号 + 标题 + 简介 + 关键词）→ 项目概述（背景 / 体验场景 / 核心模块）→ 系统架构 → 网页设计 → 硬件设计 → 服务蓝图 → 未来计划 → 工程原型 + 大标题署名收尾。
- 用户说「像另一个作品那样」时，章节要能一一对上；对不上的（本次缺服务蓝图、未来计划）要主动说明。

## 1. 盘素材：拼图一次看完

几十上百张图不要逐张 `vision_analyze`。用 PIL 拼成带文件名标注的联系表，一次看一张：

```python
from PIL import Image, ImageDraw
def sheet(files, out, cols=4, w=480, h=300):
    rows = (len(files) + cols - 1) // cols
    S = Image.new('RGB', (cols*w, rows*h), (40, 40, 40)); d = ImageDraw.Draw(S)
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB'); im.thumbnail((w-8, h-24))
        x, y = (i % cols)*w + 4, (i // cols)*h + 20
        S.paste(im, (x, y)); d.text((x, y-16), f.split('/')[-1], fill=(255, 255, 0))
    S.save(out)
```

- 生成联系表的命令失败时文件不存在，接着调 `vision_analyze` 会报 `Invalid image source`。先确认上一步 exit 0、文件名拼对，再看图。
- 论文 PDF：`fitz` 抽正文到 txt（文案、数字全从这里摘），`page.get_images()` 抽插图；docx 版用 `unzip 'word/media/*'` 拿原图。
- 仓库文件清单用 `GET /repos/OWNER/REPO/git/trees/HEAD?recursive=1` 存成 json 再筛，比全量 clone 快。

## 2. 交互网页 / 动画素材 → 静帧

作品是会动的网页时，作品集要的是「信息最满」的那一帧：

1. 静态站 `python3 -m http.server PORT`（用 `terminal(background=true)`），Vite/React 项目先起 dev server。
2. Playwright 打开后在多个时间点各截一张（如 5s / 15s / 30s / 45s / 65s），拼联系表挑节点、面板都展开的那帧。
3. 单页应用切场景：先试路由路径；截出来几张都一样时，改成点界面上的场景名（`page.get_by_text('客厅场景').click()`）。
4. 用完把自己起的 server 杀掉；机器上常驻着别的 http.server，按 PID 杀，别 `pkill`。

## 3. 排版验证：溢出和「留白过多」都要查

固定高度的页面（`.page{height:…;overflow:hidden}`）有两种坏法，本次只查了第一种：

- **溢出**：元素 bottom/right 超出页面。
- **塌空**：内容只占上面三分之二，下面三分之一是黑的。本次 7 页里 4 页有这个问题，溢出检查全过。

逐页截图 `el.screenshot()` 后必须看图，并加一条底部占用检查：

```js
[...document.querySelectorAll('.page')].map((p, i) => {
  const pr = p.getBoundingClientRect(); let low = 0;
  p.querySelectorAll('.pad *').forEach(e => { const r = e.getBoundingClientRect(); if (r.height > 2) low = Math.max(low, r.bottom); });
  return [i + 1, Math.round((low - pr.top) / pr.height * 100) + '%'];   // 低于 ~85% 就是塌空
})
```

修法：主内容区用 `display:grid; grid-template-rows` 撑满页高，或把主图放大，不要靠往下堆小字。

其他本次确认的版面问题：
- 16:9 文字卡片一行排 12 张，在 A4 宽度上完全看不清字；一行最多 6 张，或只挑 3–4 张放大。
- 封面左栏文字宽度超过了图片起始位置，正文压到产品图上。文字栏宽度必须小于「100% − 图片宽度」，或加足够宽的渐变遮罩。
- 原图直接嵌入时 7 页 PDF 有 35MB（assets 44MB），超过 25MB 发送上限。嵌入前把大 PNG 缩到页面实际显示尺寸的 2 倍并转 JPEG。

## 4. 内容真实性（用户底线：不编造）

- **图表不许填占位数据**。本次「8 维人格向量」条形图和分寸感三根条的长度是随手写的 CSS 宽度，不是用户数据。没有真实数值就画成不带刻度的示意，或者不画；已经画了就在汇报里点名。
- **同一个数字全篇只能有一个值**。本次一页写 15 个场景、另一页写 16 个。写之前定一个来源：论文正文优先，代码目录只作佐证（目录里常混着 `_shared`、`scene-editor` 这类非场景文件夹）。
- 从论文摘的量化数字（克重、访谈人数、文献数）在汇报里列出来请她过目。
- 找不到的素材不要用 AI 图顶替后不说。列进「建议补」：现场 / 答辩实拍、真人佩戴照、草图与迭代过程、宣传片关键帧、用户反馈。

## 5. 汇报与流程

- 第一句：「做完 / 没做完 + 链接」。没发布就说没有链接，不给本地路径当成果。
- 发现版面问题就改完再汇报，不列清单问「要不要改」。
- 改 HTML 用 `patch` / `write_file`。本次改用 `execute_code` 读写文件，触发了审批等待并超时，活停在半路；被 BLOCKED 后不换工具绕过，请她发 `/yolo`。
- 交付走 GitHub Pages 链接（她要可点开的预览，不要截图），PDF 作为附带下载。
