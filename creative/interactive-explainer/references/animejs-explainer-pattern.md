# Anime.js Explainer Courseware Pattern

Built: June 2026 — for explaining animejs.com to non-coders via Vibe Coding lens.
Live URL: https://evenna.github.io/evans-home/animejs-explainer/
Source: `/root/evans-home/animejs-explainer/`

---

## Key Difference from folio-v3

The target site (animejs.com) **blocks iframe embedding** at runtime. The correct fix is NOT
to detect the block and show a fallback card — that leaves the left stage empty and boring.

**Correct approach: replace iframe entirely with per-chapter live demos using real Anime.js.**

File added: `demos.js` — contains `window.DEMOS[0..8]`, each a function that:
1. Calls `clearStage()` to wipe previous demo and cancel running animations
2. Builds DOM elements directly into `#demo-area`
3. Runs real `anime()` / `anime.timeline()` / `anime.stagger()` calls
4. Sets `window._demoAnime` for cleanup on chapter change

`mount.js` calls `window.DEMOS[current]()` on every `goTo(i)`.

CDN loaded once in `index.html`:
```html
<script src="https://cdn.jsdelivr.net/npm/animejs@4/lib/anime.iife.min.js"></script>
```

---

## Chapter Map (Anime.js version)

| # | Title | Left Demo | Core Analogy |
|---|-------|-----------|-------------|
| 1 | 先玩一遍 | 7 彩色球体 elastic弹入+悬浮 | No explanation — just interact |
| 2 | 它是什么 | HTML/CSS/Anime.js 三层架构滑入 | PPT动画面板 × 100 |
| 3 | 工具箱 | 6模块卡片 easeOutBack弹入，点击反弹 | 6个模块各自类比 |
| 4 | 缓动曲线 | 4种缓动小球同时跑，点Play对比 | 赛车油门节奏 |
| 5 | Stagger | 色块骨牌依次落下循环+网格从中心扩散 | 骨牌效应 |
| 6 | Scroll Observer | 模拟滚动触发3个区块逐步出现 | 路灯感应器 |
| 7 | 怎么开始做 | 7步里程碑依次滑入，逐个高亮 | 7里程碑路线图 |
| 8 | 怎么跟AI说 | Prompt模板卡片淡入+光标闪烁 | 即用提示词 |
| 9 | 会踩什么坑 | 5个陷阱卡片右侧滑入 | 5坑 + 5修复提示词 |

---

## Analogy Bank (Anime.js specific)

| Concept | Analogy |
|---------|---------| 
| Anime.js 整体 | 网页版幻灯片动画面板，比PPT强100倍：精确到毫秒、跟鼠标互动、跟滚动触发 |
| Animation | 跑步计划执行者 — 你设定起点/终点/时长，它算每帧位置 |
| Timeline | 乐谱 — 钢琴第0秒进，小提琴第3秒进，鼓第5秒进 |
| Stagger | 骨牌 — 推第一张，后面依次倒下，你只设定间隔规则 |
| Scroll Observer | 路灯感应器 — 人走近就亮，人离开就灭 |
| Draggable | 磁铁 — 拖动后松手弹回固定点，带惯性，可以甩飞 |
| Spring | 橡皮筋 — 拉到终点松手，先超过再振荡停稳 |
| 缓动曲线 | 赛车驾驶 — 快慢节奏本身创造「感觉」，匀速=机器人，有缓动=生物 |
| easeOut | 刹车 — 冲过来然后轻轻停下，最自然 |
| easeElastic | 弹弓 — 超出目标再弹回，有活力 |
| SVG工具 | 画笔在纸上留下痕迹 — 线条被「画出来」而不是直接出现 |
| 「库」概念 | 批量订砖的服务 — 告诉它要多少，不用管运输细节 |

---

## Trap Cards (Anime.js 5 traps)

| # | Trap | Root cause (plain) | Fix approach |
|---|------|--------------------|-------------|
| 1 | 白屏 | CDN未加载 or 选择器拼错 | Check CDN link + querySelector test in console |
| 2 | 动画只播一次消失 | 未设loop / fill mode | Ask AI to add loop/fill params |
| 3 | Stagger全部同时动 | 用id而非class选了单个元素 | Ask AI to verify selector type |
| 4 | 手机上滚动触发失效 | 移动端scroll事件机制不同 | Ask AI for mobile ScrollObserver config |
| 5 | AI越改越乱 | 没把完整代码给AI | 重置：给AI全部代码让它整理 |

---

## Resolution: Mirror iframe Replaced Per-Chapter Demos

After building per-chapter live demos (`demos.js` pattern) as a workaround, the courseware was
further upgraded in the same session: a full **self-hosted GitHub Pages mirror** of animejs.com was
created (`evenna.github.io/animejs-mirror/`). The left pane now embeds the mirror iframe — the user
gets the real 3D GLB model animations, the full site experience, not a canvas re-implementation.

```html
<iframe src="https://evenna.github.io/animejs-mirror/" ...></iframe>
```

**Why mirror wins over per-chapter demos:**
- Real 3D models, real animation demos, real site interaction — not approximations
- GitHub Pages never sets `X-Frame-Options` → always embeddable
- One iframe replaces all 9 individual DEMOS[] functions (simpler code)
- No CDN dependency for the left stage

**Pitfall resolved:** The `demos.js` file was removed entirely once the mirror was in place. Both
patterns work, but when a full mirror exists, use it — it's strictly better.

## Key Lesson: iframe Blocking → Priority Order

animejs.com (and many modern sites) send `X-Frame-Options: SAMEORIGIN` or CSP `frame-ancestors 'self'`.

Priority order for the left stage:
1. **GitHub Pages mirror** (best) — create `website-mirror`, embed `https://owner.github.io/repo/`. Always embeddable.
2. **Per-chapter live demos** (`demos.js` pattern) — use real library via CDN, each chapter has its own demo. Good when no mirror exists.
3. **Styled link-out card** — last resort for showcase format only. Never for courseware.

**DO NOT** replace with just a fallback "open in new tab" card — the left stage will be empty and useless.

---

## Prompt Templates (CDN variant)

For projects that use CDN (not Vite/npm), adjust the standard prompt opener:

**CDN variant:** `帮我在现有的 index.html 基础上……我只需要复制粘贴一个完整的 index.html 文件，不需要任何其他文件。`

Always end with: `我现在的代码是：[把你当前的代码粘贴在这里]`
