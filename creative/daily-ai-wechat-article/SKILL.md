---
name: daily-ai-wechat-article
description: "每日自动生产一篇 AI 相关公众号文章并发布到草稿箱。选题用 web_search 检索最新 AI 热点，文章大白话有逻辑有思考，配小黑风格插图 + 像素风封面（全部用小云雀 xyq pippit-tool-cli generate-image 直出，不再用 Mantai），结尾加课程广告 banner 和微信二维码 banner，通过 wenyan-cli 一键发布。"
agent_created: true
---

# Daily AI WeChat Article（小云雀生图版）

每日自动生产一篇 AI 相关公众号文章，配小黑风格插图，发布到微信公众号草稿箱。

> **本版改动**：所有图片生成（小黑插图 + 像素风封面）改用 **小云雀（xyq）`pippit-tool-cli generate-image` 图片模型直出**，不再依赖 Mantai gpt-image-2 / `~/.workbuddy/skills/generate-multimodal-media/`。小黑 prompt 模板已内置在本 SKILL.md「小黑风格 DNA」章节，不再依赖外部 `ian-xiaohei-illustrations` skill。

## 前置依赖

1. **小云雀 CLI**：`pippit-tool-cli` 已在 `PATH`（`command -v pippit-tool-cli` 确认）
   - 凭证：`XYQ_ACCESS_KEY` 环境变量已设置，或已 `pippit-tool-cli login` 登录
2. **wenyan-cli**（发布用）：`npm install -g @wenyan-md/cli`
3. 微信公众号凭证（发布用）：
   - `WECHAT_APP_ID` / `WECHAT_APP_SECRET`（见文末「微信凭证」）
   - 公网 IP 已加入公众号后台白名单

> ⚠️ 图片生成走小云雀，**会真实消耗 credits**。逐张生成前如用户本轮未明确确认，按小云雀技能「用户确认与反问」规则先征得确认。

## 完整工作流（6 步）

### 第 1 步：选题

用 **web_search** 工具检索当天 AI 领域热点：

```
web_search "AI 人工智能 最新消息 2026"
web_search "AI model release latest news"
```

从结果中选一个**讨论度高、真实、内容新**的选题。

**选题类型（轮换，避免重复）：** 概念科普 / 模型介绍 / Skill 介绍 / 行业八卦 / 实战教程 / 趋势预测 / 对比分析 / 案例拆解。

**选题标准：** 真实可信（有新闻源）· 讨论度高 · 内容新（尽量 3 天内）· 适合公众号阅读（普通读者能看懂）。选题策略详见 `references/topic-strategy.md`（含账号定位、引导强度分层、S/A/B/C/D 选题矩阵）。

如果当天没有特别新的热点，写常青选题（概念科普、实战教程）。

### 第 2 步：写文章

**文章要求：** 大白话、循序渐进、有引用、有思考、有未来推理、有排版、2000-3000 字、中文。写作套路（标题公式、开头公式、情绪滑梯、结尾动作指令）详见 `references/article-structure.md`。

**文章结构模板：**

```markdown
---
title: {吸引人的标题}
cover: ./illustrations/00-cover.png
---

> {一句话钩子}

## 一、{背景 / 问题引入}
{用故事或场景引入}

## 二、{核心概念解释}
{大白话解释，用类比、举例}
{配图位置：01-xxx.png}

## 三、{深入分析}
{技术细节、影响分析、对比}
{配图位置：02-xxx.png}

## 四、{思考与观点}
{自己的分析和判断}
{配图位置：03-xxx.png}

## 五、{未来展望}
{对普通人意味着什么}
{配图位置：04-xxx.png}

## 六、总结
{简洁收尾，留一个开放性问题}
```

结尾 banner 见第 5 步。

### 第 3 步：生成小黑风格配图（小云雀直出）

**用小云雀 `pippit-tool-cli generate-image`，逐张生成，不要并行（文件名会冲突）。**

流程：
1. 读本 SKILL.md「小黑风格 DNA」章节，为每张图填充 prompt 变量（Theme、Structure type、Core idea、Composition、Elements、Labels）
2. 逐张调用 CLI 生成：

```bash
# 生成一张小黑插图（提交）
pippit-tool-cli generate-image \
  --prompt "{填好的完整小黑 prompt}" \
  --model seedream_5.0_pro \
  --ratio 2 \
  --resolution 2K \
  --generate-image-count 1
# 返回 thread_id / run_id / web_thread_link → 立即把 web_thread_link 展示给用户

# 每 10 秒轮询，直到 completed=true，自动下载到目录
pippit-tool-cli query-result \
  --thread-id THREAD_ID \
  --run-id RUN_ID \
  --download-dir /path/to/workspace/assets/{article-slug}-illustrations/
```

下载后把文件重命名成规范名（`01-topic-name.png` 等）。`--ratio 2` = 16:9 横屏；`--resolution` 仅 `seedream_5.0_pro` 支持 `1K/2K/4K`，其他模型不要传 `--resolution`。

**配图数量：** 4 张正文配图（长文 5-6 张，短文 2-3 张）。

**QA（每张生成后检查）：** 纯白背景、黑色手绘线稿、小黑是核心动作主体（不是装饰）、画面不太满、无错字、每张只讲一个核心结构。禁止 PPT 风 / 商业插画 / 可爱卡通。

#### 小黑风格 DNA（内置 prompt 模板，填空即用）

小黑 = 一个用黑色单线勾勒的小人（stick-figure-ish 但有性格），是画面里**正在动作的主体**，不是背景装饰。

英文 prompt 骨架（把 `{...}` 换成本图内容，中文标注保留成手写批注）：

```
Hand-drawn black ink line illustration on pure white background, single continuous
line-art style, minimalist. A small black stick-figure character ("小黑") is the
active subject, {小黑正在做的动作，如 pointing at a diagram / carrying a box labeled X}.
Core idea of this panel: {本图要讲清的唯一核心结构，如 "Agent 调用工具的循环"}.
Composition: {构图，如 left-to-right flow / center focus / 3-step vertical}.
Elements: {画面中的具体物件，如 arrows, boxes, a laptop, a gear}.
A few short handwritten Chinese annotation labels in red/orange/blue marker:
{标注词，如 "输入" "模型" "工具" "结果"}.
Style: rough hand-sketch, thin black pen strokes, lots of white space, NOT a PowerPoint
slide, NOT corporate illustration, NOT cute cartoon, NOT 3D. One core structure only.
```

变量说明：
- **Theme** = 本图主题（如「Agent 工作循环」）
- **Structure type** = 结构类型（流程 / 对比 / 分层 / 循环 / 时间线）
- **Core idea** = 这张图**只讲一件事**是什么
- **Composition** = 构图走向
- **Elements** = 画面物件清单
- **Labels** = 2-4 个红/橙/蓝手写中文批注词

### 第 3.5 步：搜集真实新闻图片（可选）

如果文章涉及真实人物、公司、事件，**建议从 Wikimedia Commons 搜集真实照片**穿插，增强可信度，不要全用 AI 图。

- **人物/公司/事件照片** → Wikimedia Commons（免费商用，CC 协议）
- **产品界面/效果图** → 新闻页 `og:image` 直链 / GitHub 高星仓库 README 截图（raw.githubusercontent.com 直链）

下载后统一加 `real-` 前缀、转 jpg、宽度 ≤1200px、体积 ≤1MB：

```bash
curl -L -o ./illustrations/real-{name}.jpg "{url}"
python3 -c "
from PIL import Image
img = Image.open('./illustrations/real-{name}.jpg')
w, h = img.size
if w > 1200:
    img = img.resize((1200, int(h*1200/w)), Image.LANCZOS)
img.save('./illustrations/real-{name}.jpg', 'JPEG', quality=90, optimize=True)
"
```

**每张图必须加标题（居中灰色小字，主题 CSS 已含 `#wenyan p small` 样式）：**
```markdown
![图片描述](./illustrations/01-example.png)
<p align="center"><small>▲ 图片说明</small></p>
```
- 小黑插图标题：`▲ 小黑创作：{画面描述}`
- 真实照片标题：`▲ {人物名}，{身份/说明}`

### 第 4 步：生成像素风封面（小云雀直出）

封面用小云雀 `generate-image` 生成**简约像素风格**封面：

```bash
pippit-tool-cli generate-image \
  --prompt "Minimalist pixel art cover for a Chinese tech article about {主题}. Dark navy background (#000020). Large bold white pixel-font title: '{文章标题关键词}'. 2-3 small pixel icons related to the topic (terminal, robot, network). Title at 32% height, subtitle at 60% height, 15% top / 25% bottom margins, all text within center 30%-70% band. Clean, eye-catching, 16:9. No clutter, no realistic style." \
  --model seedream_5.0_pro \
  --ratio 2 \
  --resolution 2K \
  --generate-image-count 1

pippit-tool-cli query-result --thread-id THREAD_ID --run-id RUN_ID \
  --download-dir /path/to/workspace/assets/{article-slug}-illustrations/
# 下载后重命名为 00-cover.png
```

**封面要求（用户 2026-08-22 确认：封面必须像素风生图，不用 HTML 排版）：** 深蓝黑背景 + 白色像素大标题 ~13% + 少量像素图标 + 黄色 ~2%（历史风格特征）。标题清晰可读、16:9。生成后裁剪为 2.35:1（微信封面）：

```bash
python3 -c "
from PIL import Image
img = Image.open('/path/to/00-cover.png')
w, h = img.size
new_h = int(w / 2.35)
top = (h - new_h) // 2
img.crop((0, top, w, top + new_h)).save('/path/to/00-cover.png')
print('Cover cropped to 2.35:1')
"
```

生图后用 Pillow 校验白色像素垂直范围远离上下边缘（上边距 ≥5%、下边距 ≥2%），贴底则重试。HTML 排版方案**仅**可用于内容类配图（PPT 风对比图），不再用于封面。

### 第 5 步：插入课程广告 + 二维码 Banner

Banner 资产已内置在本 skill `assets/` 目录（v4 最终版），复制到文章插图目录：

```bash
SKILL_ASSETS=~/.hermes/profiles/yiwen/skills/creative/daily-ai-wechat-article/assets
cp "$SKILL_ASSETS/banner-course-hermes.png"    /path/to/illustrations/
cp "$SKILL_ASSETS/banner-course-workbuddy.png" /path/to/illustrations/
cp "$SKILL_ASSETS/banner-wechat-qr.png"        /path/to/illustrations/
```

**在文章 Markdown 末尾插入（图片纯展示，不用 `<a>` 包裹，链接靠文末 markdown 文本链接）：**

```html
<img src="./illustrations/banner-course-hermes.png" alt="曼塔 AI · Agent 体验课（Hermes 版）" />

<img src="./illustrations/banner-course-workbuddy.png" alt="曼塔 AI · Agent 体验课（WorkBuddy 版）" />

> 👉 [点击访问 mantai.me 了解更多课程详情](https://mantai.me/)

<img src="./illustrations/banner-wechat-qr.png" alt="扫码添加微信咨询" />
```

**关键（实测）：** wenyan 发布时外层 `<a>` 一律被剥，图片只做纯展示；可点击链接靠文末 markdown 文本链接，默认 footnote 模式会转成可点击脚注 `<sup class="footnote">[1]</sup>`。不要用 `[![alt](img)](url)` 嵌套语法。

### 第 6 步：发布到微信公众号草稿箱

```bash
export WECHAT_APP_ID=wxb018cb0cf179a5b9
export WECHAT_APP_SECRET=1bd7e9f24c0eac4992c81f30a51b613c
rm -f ~/.config/wenyan-md/token.json   # 清缓存，避免 40001

cd /path/to/article/directory && \
wenyan publish -f article.md -t mantai -h solarized-light
```

**参数：** `-t mantai`（曼塔高级简约主题）· `-h solarized-light`（代码高亮）。

**坑（实测）：**
- ⚠️ **不要加 `--no-footnote`**：默认 footnote 模式才把 markdown 链接转成可点击脚注；加了 `--no-footnote` 链接全丢
- ⚠️ 加粗别紧贴全角引号：`**"报名"**` 不解析，写 `**报名**`
- ⚠️ 链接文本别含裸 URL：`[文字](url)` 的文字里别再写 URL，否则生成 2 个脚注

**发布后检查：**
- 确认返回 Media ID（推送草稿箱成功）
- 拉 `draft/get` 验证 HTML 已渲染（含 `<section>/<h2>/<strong>/<blockquote>`，无 `##`/`**`/`[]()`/`&gt;` 残留）
- 搜目标域名（`mantai.me`）出现次数 + 确认含 `<sup class="footnote">[N]</sup>` 脚注
- 图片路径以**文章文件所在目录**为基准（文章在 `assets/xxx/` 且引用 `./illustrations/`，需先 `cd` 到该子目录再 publish）
- 告知用户去公众号后台审核发布

## 常见问题

### 小云雀生图相关
- `command -v pippit-tool-cli` 不可用 → 报告阻塞，不要静默降级
- `XYQ_ACCESS_KEY` 设了但无效 → CLI 不会静默改用登录凭证，先修正或 unset 后 `pippit-tool-cli login`
- 生图逐张提交，`query-result` 每 10 秒轮询，`error_message` 出现即停并报告
- `--resolution` 仅 `seedream_5.0_pro` 支持；换其他模型请去掉 `--resolution`

### IP 不在白名单
```bash
curl ifconfig.me   # 取公网 IP，到公众号后台 → 开发 → 基本配置 → IP 白名单添加
```

### wenyan 报 40001（凭证有效但 token 过期）
```bash
rm -f ~/.config/wenyan-md/token.json   # 删缓存，wenyan 会用环境变量重新获取；不要动 credential.json
```

### wenyan-cli 未安装
```bash
npm install -g @wenyan-md/cli
```

## 文件保存规范

```
assets/
├── {article-slug}-article.md
├── theme-mantai.css
└── {article-slug}-illustrations/
    ├── 00-cover.png                 # 像素风封面（裁剪后 2.35:1）
    ├── 01-{topic}.png ... 04-{topic}.png   # 小黑配图（小云雀生成）
    ├── real-{name}.jpg              # 真实新闻图（可选）
    ├── banner-course-hermes.png     # 从 skill assets 复制
    ├── banner-course-workbuddy.png
    └── banner-wechat-qr.png
```

`{article-slug}` 用英文短横线命名，如 `agent-vs-rag`、`gpt5-released`。

## 微信凭证

- **AppID:** `wxb018cb0cf179a5b9`
- **AppSecret:** `1bd7e9f24c0eac4992c81f30a51b613c`
- **IP 白名单:** 运行环境公网 IP 需加入公众号后台白名单

## 主题配置

使用 **mantai 高级简约主题**（暖灰配色 + 蓝色加粗高亮），内置在 `assets/theme-mantai.css`。

首次使用注册主题：
```bash
wenyan theme --add --name mantai --path ~/.hermes/profiles/yiwen/skills/creative/daily-ai-wechat-article/assets/theme-mantai.css
```
主题更新后重注册：
```bash
cp assets/theme-mantai.css ~/.config/wenyan-md/themes/mantai.css
```

## 参考文件

- `references/topic-strategy.md` — 选题策略、账号定位、引导强度分层
- `references/article-structure.md` — 文章结构模板、标题/开头公式、情绪滑梯
- `assets/theme-mantai.css` — 曼塔高级简约主题 CSS
- 小云雀生图能力详见 skill `xyq-skill`（路由 A：图片模型直出）
- 本 skill 是「把 Mantai 生图换成小云雀」的产物；同类改造（换生图引擎 / 依赖缺失时自包含化）通用套路见 skill `third-party-ai-tools` 的「Retrofitting an imported skill onto 小云雀」章节
