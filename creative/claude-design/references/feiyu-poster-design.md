# 飞鱼 AI 课 — 课程海报设计规范 (2025-06)

## 项目背景
飞鱼 AI 课（lessons.dolphinai.fun）青少年 AI Agent 课程，两张海报：
- 家长版（成人受众）：理性、说服力、强调投资价值
- 小孩版（学生受众）：同视觉语言，主色和语气切换

## 视觉系统（两张共用）
- **背景**: `#0a0a0c`，网格纹理 `background-size: 40px 40px`，`opacity 0.018`
- **卡片面**: `#16161c`，`border: 0.5px solid rgba(255,255,255,0.07)`，`border-radius: 12px`
- **文字层级**: `rgba(245,245,247, 0.95/0.55/0.28)`
- **Glow orbs**: `position:absolute`，`radial-gradient`，`pointer-events:none`
- **字体**: Noto Serif SC（标题/品牌） + Inter（正文）

## 差异化切换
| 维度 | 家长版 | 小孩版 |
|------|--------|--------|
| 主色 | iOS Blue `#0A84FF` | iOS Green `#30D158` |
| 标题字体 | Noto Serif SC 衬线，`font-weight:600` | Inter 黑体，`font-weight:900` |
| 标题字号 | 46px | 54px |
| 标题语气 | "让孩子学会和AI协作，把想法变成现实" | "你能做出游戏、网站和AI助手" |
| 核心卖点 | 升学加分 / 师资 / 真实基础设施 | 做什么 / 马上能做 / 永远拥有 |
| Badge颜色 | 蓝色 | 绿色 |
| CTA | "立即报名体验 →"（蓝色按钮） | "免费体验 3 节 →"（绿色按钮，黑色文字） |

## 内容块结构（两张通用骨架）
1. Header（logo + badge）
2. Hero（eyebrow + 大标题 + 副标题）
3. 核心模块（3列卡片或6宫格）
4. 课程路径（4步横向 timeline）
5. 差异化亮点 / hook quote
6. 拥有物清单（tag chips）
7. Footer（品牌 + URL + CTA按钮）

## 尺寸
- 宽度固定 `800px`，高度自适应（Puppeteer 截图时动态读取 `.poster` scrollHeight）
- `deviceScaleFactor: 2` → 实际输出 1600px 宽，高清

## Puppeteer 截图关键代码
```js
const height = await page.evaluate(() => document.querySelector('.poster').scrollHeight);
await page.setViewport({ width: 800, height, deviceScaleFactor: 2 });
await page.screenshot({ path: out, fullPage: false });
```

## 内容来源
- 课程详情：https://lessons.dolphinai.fun/
- 四阶段：体验3节 / 基础10节 / 进阶20节 / 主题100+节
- 师资：清北教授 + 一线大厂AI工程师
- 赛道：蓝桥杯、NOC、全国青少年科创大赛
- 永久拥有：独立云服务器、专属域名、24h AI Agent、100+课程、大模型API
