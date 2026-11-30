# Evans UI Overlay v3 — 19-Component Index
*iOS glass style · iOS system colors · No emoji · Phosphor Icons · SVG noise texture*
*Full HTML files: /root/evans-ui3/ · GitHub Pages: https://evenna.github.io/evans-home/ui3/*

---

## Design Token Summary (v3)

| Token | Value | Notes |
|---|---|---|
| Background | #000000 | OLED black, not #07080a |
| Card bg | linear-gradient(135deg, rgba(255,255,255,0.085), rgba(255,255,255,0.03)) | Directional light |
| blur | blur(40px) saturate(200%) | Must include saturate |
| Border | 0.5px solid rgba(255,255,255,0.12) | Hairline |
| Inset highlight | inset 0 1px 0 rgba(255,255,255,0.15) | Top specular |
| Noise texture | SVG fractalNoise, opacity 0.035, overlay blend | On every glass card |
| Blue accent | #0A84FF | iOS dark mode system blue |
| Green accent | #30D158 | iOS dark mode system green |
| Orange accent | #FF9F0A | iOS dark mode system orange (warnings) |
| Text primary | rgba(245,245,247,0.95) | Apple near-white |
| Text secondary | rgba(245,245,247,0.5) | |
| Text tertiary | rgba(245,245,247,0.3) | |
| Text label | rgba(245,245,247,0.25) | ALL-CAPS 10px 0.16em tracked |
| Icons | Phosphor Icons v2.1.1 CDN | No emoji |

---

## Overlay Inventory (19 components)

### TIER 1 — 人物出场标注 (Apple TV+ lower-thirds, no backing plate)

| File | Shot | Character | Details |
|---|---|---|---|
| char-liming.html | 08A 地铁晨间 | 李明 · 28岁 · 产品经理 | 第3个月 |
| char-linhan.html | 09A 宿舍夜读 | 林涵 · 24岁 · 研究生在读 | 第1个月 |
| char-suting.html | 10A 办公室窗边 | 苏婷 · 35岁 · 商务总监 | 第7个月 |
| char-chenjianguo.html | 12A 家中接电话 | 陈建国 · 68岁 · 退休工程师 | 第11个月 |
| char-huifang.html | 15A 办公室 | 慧芳 · 45岁 · 中学教师 | 第5个月 |

**Animation pattern:**
1. 白线划入 (scaleX 0→1, 0.4s)
2. 姓名 clip-path 划入 (+150ms, 0.5s, cubic-bezier 0.77,0,0.175,1)
3. 年龄/职业 translateY+opacity (+300ms)
4. 状态行 (+450ms)
5. Hold 4s → 全部 0.3s ease-in 消失

### TIER 2 — 环境时间戳 (ambient, no glass card, bottom-right)

| File | Shot | Content |
|---|---|---|
| timestamp-subway.html | 08A 地铁晨间 | 08:34 · 地铁 2号线 |
| timestamp-latenight.html | 13A 深夜书房 | 01:17 · 书房 (amber-warm tint for night) |

### TIER 3 — Evans 胸针状态 (bottom-right micro-badge)

| File | Shot | State |
|---|---|---|
| brooch-thinking.html | 08B/09B/12B 等处理中镜头 | iOS蓝色呼吸圆点 · Evans · 处理中 |
| brooch-silent.html | 16A Evans 不亮 | 静态灰点（不脉动！） · 胸针 · 主动沉默 |

**Key design note for `brooch-silent`**: The dot must NOT pulse. Static = deliberate silence. If it pulsed, viewers would think the prop is broken, not that Evans chose silence.

### TIER 4 — 事件预警 (top-center pill, slide down)

| File | Shot | Trigger |
|---|---|---|
| call-incoming.html | 12A→12B 过渡前0.5s | 未知号码来电 · 非联系人 · 首次来电 · 橙色光晕 |

### TIER 5 — 产品展示 (Apple keynote style, text on pure black)

| File | Shot | Content |
|---|---|---|
| specs.html | 05 硬件细节 | 23g / 6轴IMU / 4麦克风 / 多模态传感 / 端侧NPU / 36h续航 |

### TIER 6 — 屏幕内容 UI (composite onto blank screens)

| File | Shot | Device | UI Purpose |
|---|---|---|---|
| screen-dispatch.html | 08B 李明手机 | Phone 390px | 跨工具调度：3步骤，Step3进行中，进度条0→68% |
| screen-filter.html | 09B 林涵电脑 | Laptop 480px | 信息过滤：138→5，重要2条全显，其余灰显划线 |
| screen-options.html | 10B 苏婷桌面 | Desk 420px | 第三选项：A暗/B暗/C蓝色高亮推荐，哲学引语 |
| screen-home.html | 11B 李明客厅 | Pill fixed 220px | 家居：灯光/空调/热水壶/窗帘，依次打绿勾 |
| screen-fraud.html | 12B 陈建国手机 | Phone 375px | 防诈骗：橙色左边光条，3条风险信号，双按钮 |
| screen-capsule.html | 14B 陈建国iPad | iPad 500px | 关系记忆：陈兰/陈军/时间胶囊，相识43年，播放按钮 |
| screen-translate.html | 15B 慧芳手机 | Phone 375px | 代际翻译：K8s原文气泡→Evans三层解读，蓝色情感高亮 |

### TIER 7 — 特殊叙事元素

| File | Shot | Purpose |
|---|---|---|
| waveform.html | 14D 音箱播录音 | 32条有机波形(gaussian信封+独立相位)，蓝色光晕，计时器 |

---

## Pitfalls

- **screen-home** is `position: fixed` (pill floating bottom-right) — composite at full 1920×1080, don't crop
- **brooch-silent**: static dot. If you accidentally add pulse animation, it defeats the narrative purpose
- **char-* files**: NO glass backing. Text floats on `rgba(30,30,40,0.8)` preview bg, but real compositing is onto video frame dark area
- All `::after` noise texture pseudo-elements need `pointer-events: none` or they block click interactions
- Phosphor Icons CDN requires internet access; for offline recording use downloaded font-face

## Bug Fixes Applied in v3 (session 2026-06)

### screen-options.html — 双层 backdrop-filter 框重叠
**Root cause**: 外层 `.screen-card` 已有 `backdrop-filter: blur(40px)`，内层 `.option-card` 也设了 `backdrop-filter`，叠加后渲染异常，三个选项框视觉重叠。  
**Fix**: 内层 `.option-card` 改为纯色填充：
```css
.option-card {
  background: rgba(255,255,255,0.04);   /* 纯色，无 backdrop-filter */
  border: 0.5px solid rgba(255,255,255,0.08);
}
.option-card.recommended {
  background: rgba(10,132,255,0.09);   /* 蓝色推荐高亮，同样无 backdrop-filter */
  border-color: rgba(10,132,255,0.25);
}
```
**Rule**: 一个 glass stack 只能有一层 backdrop-filter，加在最外层。

### char-*.html / timestamp-*.html — 浮字在视频上看不清
**Root cause**: 文字透明度过低（subtitle 0.5以下，role/状态行 0.3以下），且无 text-shadow，叠在明亮视频帧时几乎不可见。  
**Fix**:
```css
/* 人物卡 */
.name     { color: rgba(245,245,247,0.95); text-shadow: 0 1px 8px rgba(0,0,0,0.8); }
.subtitle { color: rgba(245,245,247,0.60); text-shadow: 0 1px 8px rgba(0,0,0,0.8); }
.role     { color: rgba(245,245,247,0.40); text-shadow: 0 1px 8px rgba(0,0,0,0.8); }
/* 时间戳 */
.time     { color: rgba(245,245,247,0.75); text-shadow: 0 1px 6px rgba(0,0,0,0.9); }
.location { color: rgba(245,245,247,0.45); text-shadow: 0 1px 6px rgba(0,0,0,0.9); }
```
