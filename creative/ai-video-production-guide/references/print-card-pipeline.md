# 印刷场景卡片生成流程（HTML → CMYK TIFF）

适用场景：为视频分镜/场景脚本生成**印刷规格排版卡片**，每张包含图像区+文字区，发给印刷厂出片。

---

## 规格定义

- 尺寸：**320mm × 150mm**（宽景横版，适合陈列/展览）
- 分辨率：**300 DPI**（印刷标准）
- 像素换算：`320mm × 300dpi / 25.4 = 3779px`，`150mm × 300dpi / 25.4 = 1772px`
- 实际截图尺寸：`2424 × 1134 px`（96dpi × 2x = 等效 192dpi，再设置 dpi metadata 为 300）
- 颜色模式：CMYK（印刷）或 RGB PNG 300dpi（现代印刷厂均可转）

## 卡片布局规范

```
┌──────────────────────────────────────┬──────────────────────────┐
│  左：16:9 图像区（~53% 宽）           │  右：场景文字区（~47% 宽）  │
│  - 场景核心意象 SVG / 氛围图          │  - 场景编号 badge          │
│  - 左下角：编号 + 时长               │  - 章节归属                 │
│  - 右上角：关键数据浮标               │  - 主标题（中文大字）        │
│                                      │  - 英文副标题               │
│                                      │  - 能力标签组               │
│                                      │  - 场景描述（2–3行）         │
│                                      │  - 金句引用块               │
└──────────────────────────────────────┴──────────────────────────┘
```

## 完整生成流程

### 步骤 1：写 HTML（320mm × 150mm 对应像素）

```html
<!-- body 设 2424×1134px，截图时 clip 到这个尺寸 -->
<style>
  body { width: 2424px; height: 1134px; overflow: hidden; }
  .card { width: 2424px; height: 1134px; display: flex; }
  .image-area { width: 1288px; height: 1134px; } /* 53% */
  .text-area { flex: 1; height: 1134px; }
</style>
```

### 步骤 2：Puppeteer 截图

```js
const puppeteer = require('puppeteer');

const browser = await puppeteer.launch({
  headless: true,  // ← 布尔值，不是字符串 'new'
  args: ['--no-sandbox','--disable-setuid-sandbox','--disable-gpu']
});
const page = await browser.newPage();
await page.setViewport({ width: 2424, height: 1134, deviceScaleFactor: 1 });
await page.goto('file:///path/to/card.html', { waitUntil: 'networkidle0' });
await new Promise(r => setTimeout(r, 800));  // ← 不用 page.waitForTimeout（已删除）

await page.screenshot({
  path: '/path/to/output_rgb.png',
  clip: { x: 0, y: 0, width: 2424, height: 1134 }
});
await browser.close();
```

### 步骤 3：PIL 转色彩模式

```python
from PIL import Image

img = Image.open('output_rgb.png').convert('RGB')

# ① RGB PNG（推荐给印刷厂，通用）
img.save('card_300dpi_rgb.png', 'PNG', dpi=(300, 300))

# ② CMYK TIFF（印刷厂专用，LZW 无损压缩）
cmyk = img.convert('CMYK')
cmyk.save('card_cmyk.tiff', 'TIFF', dpi=(300, 300), compression='lzw')
# 注意：CMYK TIFF 比 RGB PNG 大约 15× 体积（约 10MB/张）
```

## ⚠️ 关键 Pitfall：PNG 不支持 CMYK

**PNG 格式规范本身不支持 CMYK 颜色空间**，这是 ISO 标准限制，与 Pillow 无关。

```python
img.save('out.png', 'CMYK')  # → OSError: cannot write mode CMYK as PNG
```

解决方案：
- 需要 CMYK → 存 **TIFF**（印刷厂标准）或 **JPEG**（有损，体积小）
- 如果用户说「CMYK PNG」→ 解释规范限制，提供两个版本：RGB PNG + CMYK TIFF
- 实际上现代印刷厂接受 RGB PNG 300dpi，自行转 CMYK，无需用户提供 CMYK 源文件

## 批量生成 15 张（场景卡片系列）

**推荐方式：Python 批量生成 HTML + 单一 Puppeteer 批量截图（已验证可用）**

### 步骤 A：Python 脚本批量写 HTML

将所有场景数据写成一个 Python dict，循环生成 `sXX_white.html`：

```python
# gen_cards.py — 核心结构
import json, os

scenes = {
    'S07': {
        'img': 'img6.png',
        'act': '第三幕 · 提效',
        'title': '深夜加班中断',
        'title_en': 'LATE NIGHT INTERRUPT',
        'duration': '2:30–3:10',
        'tags': ['李明', '28岁', '产品经理', '深夜01:47'],
        'timeline': [
            {'day': 'T+0h', 'text': '李明深夜加班，思路进入 <strong>心流状态</strong>'},
            {'day': 'T+1h', 'text': 'Evans 感知到状态下滑，主动中断'},
        ],
        'stats': [
            {'num': '01:47', 'label': '中断时刻'},
            {'num': '3h', 'label': '连续专注'},
            {'num': '100%', 'label': '主动沉默率'},
        ],
        'quote': '「不是所有沉默都是放弃，有些沉默是在等你先开口。」',
        'scene_num': 'S 07',
        'watermark': '07',
    },
    # ... 其他场景
}

for key, data in scenes.items():
    html = build_card_html(data)  # 用 CSS 模板填充
    with open(f'/root/evans-cards/{key.lower()}_white.html', 'w') as f:
        f.write(html)
```

### 步骤 B：单 Puppeteer 脚本批量截图

```js
// capture_batch.js
const puppeteer = require('puppeteer');
const path = require('path');

const cards = [
  { html: 's07_white.html', output: 's07_preview.png' },
  { html: 's08_white.html', output: 's08_preview.png' },
  // ...
];

(async () => {
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-gpu']
  });

  for (const card of cards) {
    const page = await browser.newPage();
    await page.setViewport({ width: 2418, height: 1134, deviceScaleFactor: 1 });
    const filePath = path.resolve('/root/evans-cards', card.html);
    await page.goto(`file://${filePath}`, { waitUntil: 'networkidle0' });
    await new Promise(r => setTimeout(r, 1200));  // 给 @font-face 加载时间
    await page.screenshot({
      path: `/root/evans-cards/${card.output}`,
      clip: { x: 0, y: 0, width: 2418, height: 1134 }
    });
    await page.close();
    console.log(`✓ ${card.output}`);
  }

  await browser.close();
  console.log('所有截图完成');
})();
```

**关键**：每张卡片 `new page()` + `page.close()`，不要复用同一 page，否则 HTML/font 缓存串扰。

### 步骤 C：图片匹配到场景（用户提供图片时）

当用户一次发来多张图片（无标注），需用 `delegate_task` 并行识别：

```python
# 用 vision 工具分析每张图片的主体特征（人物年龄/场景/情绪/道具），
# 与 Evans___v2.md 中各场景的角色 + 场景描述对比匹配。
# 匹配完后告诉用户结果，确认无误再生成卡片。
```

匹配确认后将图片 `cp` 到 `/root/evans-cards/imgN.png`，在 Python 批量脚本中引用相对路径。

### 步骤 D：超高清 PNG + CMYK TIFF 批量导出（已验证流程）

用户要求「超清晰 CMYK 印刷格式」时，使用 **4× deviceScaleFactor** 渲染，再 PIL 转 CMYK TIFF。

#### D1：Puppeteer 4× 超高清截图

```js
// capture_hires.js — 4× 渲染：逻辑尺寸 2418×1134，物理像素 9672×4536
const puppeteer = require('puppeteer');
const path = require('path');

const cards = [
  's01_white.html', 's02_white.html', /* ... 所有卡片 */
];

(async () => {
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox','--disable-setuid-sandbox','--disable-gpu','--disable-dev-shm-usage']
  });

  for (const card of cards) {
    const sid = card.replace('_white.html', '');
    const page = await browser.newPage();
    await page.setViewport({ width: 2418, height: 1134, deviceScaleFactor: 4 });
    await page.goto('file:///root/evans-cards/' + card, { waitUntil: 'networkidle0' });
    await new Promise(r => setTimeout(r, 2000));  // 4× 渲染需要更多等待时间
    await page.screenshot({
      path: `/root/evans-cards/${sid}_hires.png`,
      clip: { x: 0, y: 0, width: 2418, height: 1134 },  // 逻辑尺寸 clip
    });
    await page.close();
    console.log(`✓ ${sid}_hires.png`);
  }
  await browser.close();
})();
```

**关键**：`clip` 仍用逻辑尺寸（2418×1134），Puppeteer 会自动按 `deviceScaleFactor` 缩放输出为 9672×4536。

#### D2：Python PIL 批量转 CMYK TIFF

```python
# to_cmyk.py
from PIL import Image
import os

DPI = 300
OUT_DIR = '/root/evans-cards/cmyk_output'
os.makedirs(OUT_DIR, exist_ok=True)

for fname in sorted(f for f in os.listdir('/root/evans-cards') if f.endswith('_hires.png')):
    sid = fname.replace('_hires.png', '')
    img = Image.open(f'/root/evans-cards/{fname}')  # RGB，9672×4536
    cmyk = img.convert('CMYK')
    cmyk.save(
        f'{OUT_DIR}/{sid}_cmyk.tiff',
        format='TIFF',
        dpi=(DPI, DPI),
        compression='lzw',   # 无损
    )
    print(f'✓ {sid}_cmyk.tiff  {cmyk.size}  {os.path.getsize(f"{OUT_DIR}/{sid}_cmyk.tiff")/1024/1024:.1f} MB')
```

**体积参考**（11张卡片）：
- 每张 `_hires.png`：约 9672×4536，实际文件大小视内容而定
- 每张 `_cmyk.tiff`（LZW）：约 **167 MB**（白底大色块压缩率高，实际可能更小）
- 11张 zip 打包后：约 **487 MB**（LZW 后 zip 再压缩效果有限）

#### D3：大文件交付（GitHub 分卷）

CMYK TIFF zip 通常 >100MB，无法直接推 GitHub（限制 100MB/文件）或通过 Discord 发送。分卷策略：

```bash
# 打包成 zip
cd /root/evans-cards && zip -j evans_cards_cmyk.zip cmyk_output/*.tiff

# 分卷（每卷 90MB，低于 GitHub 100MB 限制）
split -b 90m evans_cards_cmyk.zip evans_cards_cmyk_part_

# 推到 GitHub（会有 50MB 推荐限制的 warning，但 <100MB 可以 push 成功）
cd /root/evans-home
cp /root/evans-cards/evans_cards_cmyk_part_* .
git add evans_cards_cmyk_part_* && git commit -m "CMYK print files (split archive)" && git push

# 用户下载并合并（给用户的指令）：
# cat evans_cards_cmyk_part_aa evans_cards_cmyk_part_ab ... > evans_cards_cmyk.zip
# unzip evans_cards_cmyk.zip
```

**注意**：GitHub 会对 >50MB 文件发出警告（`GH001: Large files detected`），但 <100MB 的文件仍然可以正常 push 和 download。不用担心 warning，不是 error。

## 设计规范（Evans 系列卡片）

### 暗色版（初版，已废弃）
- 背景 `#0a0c10`，文字 `rgba(235,240,255,0.95)`，图像区用 SVG 线稿意象占位
- **用户否决**：用户希望用真实图片而非 SVG 意象，且要白色背景

### ✅ 白底实图版（当前标准）

> 用户明确要求：**白色背景 + 用提供的真实图片 + 右侧文字**。
> 不要自己画 SVG 意象作为图像区内容；图片区永远用用户提供（或 AI 生成）的真实图。

#### ⚠️ 最重要原则：用内容填满空间，不要靠 padding 调整

**视觉「空旷」的根本原因是右侧内容量不足**，不是 padding 太大。减小 padding 不能解决问题。

右侧必须包含足够多的内容层级（至少 4–5 个区块）：
1. 场景标签行（Scene XX · Act N）
2. 大标题（中文 60–70px + 英文副标题）
3. 数据时间线 / 统计区块（真实脚本数据）
4. 场景描述段落（2–3行正文）
5. 底部金句引用块

单靠「主标题 + 3个 tag + 1段描述 + 金句」内容太少，必然留白 —— 要加入**真实的脚本数据**（时间线、统计数字、参数等）才能填满。

---

#### CSS 模板（填满版）

```css
/* 整体 */
body { background: #ffffff; width: 2418px; height: 1134px; overflow: hidden; }
.card { display: flex; flex-direction: row; width: 2418px; height: 1134px; }

/* 左侧图片区（用户偏好图片占多，从大往小试）*/
/* ⚠️ 用户反馈历程：48%（1160px）→ 56%（1360px）→ 63%（1520px，最终确认）*/
/* 直接从 63% 开始，不要从 48% 开始 */
.image-col { width: 1520px; height: 1134px; flex-shrink: 0; position: relative; overflow: hidden; }
.image-col img { width: 100%; height: 100%; object-fit: cover; object-position: center; display: block; }

/* 图片右侧渐变过渡到白色 */
.image-col::after {
  content: ''; position: absolute; top: 0; right: 0;
  width: 140px; height: 100%;
  background: linear-gradient(to right, transparent, #ffffff);
}

/* 图片上叠加场景信息（白字 + text-shadow 保证在任意图上可读） */
.scene-badge { position: absolute; top: 48px; left: 52px; display: flex; align-items: center; gap: 14px; z-index: 2; }
.scene-num   { font-size: 20px; font-weight: 800; color: #fff; letter-spacing: 0.14em; text-shadow: 0 2px 10px rgba(0,0,0,0.55); }
.scene-line  { width: 36px; height: 2px; background: rgba(255,255,255,0.65); }
.scene-chapter { font-size: 17px; font-weight: 500; color: rgba(255,255,255,0.88); text-shadow: 0 1px 8px rgba(0,0,0,0.5); }
.duration-tag  { position: absolute; bottom: 44px; left: 52px; font-size: 15px; color: rgba(255,255,255,0.65); text-shadow: 0 1px 6px rgba(0,0,0,0.5); z-index: 2; }

/* 右侧文字区 — justify-content: space-between 撑满上下 */
.text-col {
  flex: 1; height: 1134px;
  display: flex; flex-direction: column; justify-content: space-between;
  padding: 64px 64px 60px 52px;
  position: relative;
}

/* 标签行 */
.label-row { display: flex; align-items: center; gap: 16px; margin-bottom: 22px; }
.label-s   { font-size: 13px; font-weight: 700; letter-spacing: 0.18em; color: #999; text-transform: uppercase; }
.label-dot { width: 4px; height: 4px; border-radius: 50%; background: #ccc; }
.label-act { font-size: 13px; color: #bbb; letter-spacing: 0.08em; }

/* 大标题 */
.title    { font-size: 68px; font-weight: 900; color: #0a0a0a; line-height: 1.1; letter-spacing: -0.03em; margin-bottom: 16px; }
.title-en { font-size: 14px; font-weight: 500; color: #bbb; letter-spacing: 0.22em; text-transform: uppercase; }

/* 数据时间线（必须放！填满空间的关键） */
.timeline { border-left: 2px solid #e8e8e8; padding-left: 24px; display: flex; flex-direction: column; gap: 0; }
.tl-item  { display: flex; align-items: baseline; gap: 18px; padding: 10px 0; position: relative; }
.tl-item::before { content: ''; position: absolute; left: -30px; top: 16px; width: 8px; height: 8px; border-radius: 50%; background: #1a1a1a; border: 2px solid #fff; }
.tl-day   { font-size: 13px; font-weight: 700; color: #999; letter-spacing: 0.1em; min-width: 64px; flex-shrink: 0; }
.tl-text  { font-size: 17px; font-weight: 400; color: #333; line-height: 1.5; }
.tl-text strong { color: #0a0a0a; font-weight: 600; }

/* 统计数字区（3列） */
.stats-row { display: flex; gap: 0; }
.stat-item { flex: 1; display: flex; flex-direction: column; gap: 6px; padding-right: 24px; border-right: 1px solid #ebebeb; margin-right: 24px; }
.stat-item:last-child { border-right: none; margin-right: 0; }
.stat-num   { font-size: 34px; font-weight: 800; color: #0a0a0a; letter-spacing: -0.03em; line-height: 1; }
.stat-label { font-size: 13px; color: #999; letter-spacing: 0.06em; }

/* 金句 */
.quote { border-left: 3px solid #0a0a0a; padding-left: 22px; }
.quote-text { font-size: 19px; font-weight: 400; color: #222; font-style: italic; line-height: 1.75; }

/* 右下角序号水印 */
.watermark { position: absolute; bottom: 48px; right: 60px; font-size: 96px; font-weight: 900; color: rgba(0,0,0,0.04); }
```

**图片引用**：HTML 和图片同目录，用相对路径 `src="ref.png"`；Puppeteer `goto` 用 `file:///` 路径，Chromium 可读取本地同目录图片。

**图片过渡**：`image-col::after` 右侧渐变到白色（透明→#fff），使图文无硬边衔接更自然。

## 英文 Times New Roman / Liberation Serif 字体方案（服务器端）

服务器上没有 Times New Roman，用 **Liberation Serif**（开源等价替代，字形/度量完全一致）。

### 下载安装

```bash
cd /root/evans-cards/fonts/
wget -q https://github.com/liberationfonts/liberation-fonts/files/7261482/liberation-fonts-ttf-2.1.5.tar.gz
tar xzf liberation-fonts-ttf-2.1.5.tar.gz
# 解压后文件：
# liberation-fonts-ttf-2.1.5/LiberationSerif-Regular.ttf
# liberation-fonts-ttf-2.1.5/LiberationSerif-Bold.ttf
# liberation-fonts-ttf-2.1.5/LiberationSerif-Italic.ttf
# liberation-fonts-ttf-2.1.5/LiberationSerif-BoldItalic.ttf
```

### HTML @font-face 引用（绝对路径，Puppeteer 本地文件访问需要）

```html
<style>
  @font-face {
    font-family: 'TimesNR';
    src: url('/root/evans-cards/fonts/liberation-fonts-ttf-2.1.5/LiberationSerif-Regular.ttf') format('truetype');
    font-weight: 400; font-style: normal;
  }
  @font-face {
    font-family: 'TimesNR';
    src: url('/root/evans-cards/fonts/liberation-fonts-ttf-2.1.5/LiberationSerif-Bold.ttf') format('truetype');
    font-weight: 700; font-style: normal;
  }
  @font-face {
    font-family: 'TimesNR';
    src: url('/root/evans-cards/fonts/liberation-fonts-ttf-2.1.5/LiberationSerif-Italic.ttf') format('truetype');
    font-weight: 400; font-style: italic;
  }
  @font-face {
    font-family: 'TimesNR';
    src: url('/root/evans-cards/fonts/liberation-fonts-ttf-2.1.5/LiberationSerif-BoldItalic.ttf') format('truetype');
    font-weight: 700; font-style: italic;
  }
</style>
```

用法：英文标签、英文数字、英文副标题统一 `font-family: 'TimesNR', 'Times New Roman', serif`。

中文主标题用 NotoBlack（黑体），英文数字/标签/日期用 TimesNR（衬线），两者混排形成黑体汉字 + 衬线英文的高级排版效果。

---

## 黑体字体方案（服务器端）

用户要求「文字用黑体」时，服务器上没有 STHeiti/SimHei，需用 `@font-face` 绝对路径引用 Noto Sans CJK SC：

```html
<style>
  @font-face {
    font-family: 'NotoBlack';
    src: url('/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Black.otf') format('opentype');
    font-weight: 900;
  }
  @font-face {
    font-family: 'NotoBold';
    src: url('/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Bold.otf') format('opentype');
    font-weight: 700;
  }
  @font-face {
    font-family: 'NotoRegular';
    src: url('/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Regular.otf') format('opentype');
    font-weight: 400;
  }
  body { font-family: 'NotoRegular', 'Noto Sans CJK SC', sans-serif; }
</style>
```

用法：
- **大标题**：`font-family: 'NotoBlack'; font-weight: 900;`（最粗最黑）
- **正文/时间线**：`font-family: 'NotoBold'; font-weight: 700;`
- **金句/说明**：`font-family: 'NotoBold'; font-weight: 700;`
- 截图时 `waitUntil: 'networkidle0'` + `setTimeout 1000ms`，给字体加载足够时间

可用字体文件（已确认服务器存在）：
- `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Black.otf`
- `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Bold.otf`
- `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Medium.otf`
- `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Regular.otf`
- `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Light.otf`

## 预览发送（Discord）

Discord 的 `MEDIA:` 路径发图**不稳定**——有时用户看不到图（多次说「给我看」仍不显示）。**每次截图后务必同步推到 GitHub 并提供 raw 链接作为备份**：

```bash
cp /root/evans-cards/s01_white.png /root/evans-home/s01_preview.png
cd /root/evans-home && git add s01_preview.png && git commit -m "card preview" && git push
# 然后同时发：
# MEDIA:/root/evans-cards/s01_white.png
# 👉 https://raw.githubusercontent.com/Evenna/evans-home/main/s01_preview.png
```

两种方式同时给，用户可以点链接在浏览器打开确认效果。

#### 右侧内容来源

从 Evans___v2.md 每个场景脚本中提取：
- **时间线数据**：`认知层 · 用户画像成型` 的 Day N 标注
- **统计数字**：`记忆层 · 三层记忆的生长曲线` 中的具体数据（条数、维度数等）
- **金句**：`设计意图` 或场景结尾的核心台词
- **描述文字**：`设计意图` 字段改写为自然叙述
