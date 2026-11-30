# Evans UI 浮层模板索引（v2 · iOS风格 · 12个浮层）

> 所有 UI 以独立 HTML 文件实现，OBS 或 Puppeteer 录制透明/黑底 MP4，后期叠加到空白屏镜头。
> 源文件位置：`/root/evans-ui/` · GitHub Pages预览：`https://evenna.github.io/evans-home/ui/`
> 总览页（含所有入口）：`https://evenna.github.io/evans-home/ui/index.html`

---

## 统一 iOS 设计语言（v2）

```css
/* 颜色系统 */
--body-bg:    #07080a
--card-bg:    rgba(18, 20, 26, 0.96)       /* 较v1更深更蓝 */
--border:     rgba(200, 169, 110, 0.20~0.40)
--gold:       #c8a96e
--teal:       #3a8a72                       /* v2更鲜亮暗青 */
--amber:      #b8823a                       /* 警告专用，禁用红色 */
--text:       #e8e6e0
--muted:      #6a6a7a
--body-bg:    #07080a

/* 毛玻璃质感（iOS 18核心） */
backdrop-filter: blur(20px) saturate(180%);

/* 圆角：卡片 18~22px，按钮 10~12px，图标区 10~14px */
/* 顶边高光：border-top: 0.5px solid rgba(255,255,255,0.12) — 增强玻璃感 */
/* 阴影：0 0 40px rgba(200,169,110,0.05), 0 8px 32px rgba(0,0,0,0.6) */
/* 字体：-apple-system, 'SF Pro Display', 'PingFang SC', sans-serif */
```

## 动效原则（v2）

- **卡片入场**：`opacity:0; transform:translateY(14~18px)` → `cubic-bezier(0.34,1.56,0.64,1)` 弹性曲线 0.7~0.9s
- **子元素 stagger**：每行错开 0.15~0.25s delay，`translateX(-6~-8px)` 或 `translateY(6px)` 滑入，同用弹性曲线
- **呼吸指示灯**：`0%,100%{opacity:1; box-shadow:0 0 6px rgba(200,169,110,0.8)} 50%{opacity:0.45; box-shadow:none}`
- **进度条**：`width:0 → 62%`，`ease`，3s fill
- **禁止**：glitch / 霓虹 / 红色 / 所有元素同时出现 / zoom transition

---

## 12个浮层完整目录

### 功能浮层（屏幕后期合成）

| ID | 镜头 | 场景 | 卡片宽 | 文件 |
|----|------|------|--------|------|
| UI-A | 08B | 跨工具调度·李明地铁手机 | 380px | `ui-a.html` |
| UI-B | 09B | 信息过滤·林涵宿舍电脑 | 400px | `ui-b.html` |
| UI-C | 10B | 第三选项·苏婷桌面 | 390px | `ui-c.html` |
| UI-D | 11B | 家居协同·李明回家 | 380px | `ui-d.html` |
| UI-E | 12B | 防诈骗拦截·陈建国手机 | 370px | `ui-e.html` |
| UI-F | 13B | 深夜关怀·李明伏案 | 360px | `ui-f.html` |
| UI-G | 14B | 时间胶囊·陈建国iPad | 420px | `ui-g.html` |
| UI-H | 15B | 代际翻译·慧芳手机 | 390px | `ui-h.html` |

### 叙事浮层（画面直接叠加）

| ID | 镜头 | 场景 | 文件 |
|----|------|------|------|
| UI-I | 各幕 | 场景标签·人物+幕名介绍 | `ui-i.html` |
| UI-J | 05 | 硬件参数·技术规格展示 | `ui-j.html` |
| UI-K | 16B | 静默黑场·克制幕纯黑字幕 | `ui-k.html` |
| UI-L | 19 | 落版·品牌结尾三行 | `ui-l.html` |

---

## 各浮层关键设计要点

### UI-A · 跨工具调度
三步进度列表（前两步完成划线 + 绿色✓ → 第三步进行中金色光标 + 进度条动画）
底部「确认发送」按钮，顶部呼吸绿光点+实时时钟。

### UI-B · 信息过滤
「138条→5条重要」统计数字，消息列表交替 `keep`绿标签 / `filter`灰删除线，底部归档说明。

### UI-C · 第三选项
三选项A/B/C卡片逐一弹入，C选项金色高亮边框+「推荐」badge，底部Evans核心理念引语。

### UI-D · 家居协同
4条家居自动操作（灯光/空调/热水壶/窗帘），逐条 stagger 滑入并出现绿色勾选，底部金色点睛句。

### UI-E · 防诈骗拦截
琥珀色边框+脉冲光晕，原因说明+三条风险信号指标，双按钮（主按钮=暂停转账/次按钮=继续）。全程**禁用红色**，用 `#b8823a` 琥珀色。

### UI-F · 深夜关怀
极简克制风格，超大轻字重时长数字（`font-weight:200`），Evans自动操作暗青小点列，底部休息提醒按钮。突出安静陪伴感。

### UI-G · 时间胶囊
三行关系人（头像圆圈+渐变色）+播放按钮+波形动画，底部情感引语「她说，如果有一天你一个人……」

### UI-H · 代际翻译
原始微信消息（技术词灰色淡化）→ Evans翻译版（金色高亮关键词），底部「需要我帮你回复吗」双按钮。

### UI-I · 场景标签（5种样式）
同一页面展示5幕不同叙事标签样式：大背景字/居中大字/三人网格/左边框引语/悼念式落款，风格各异。

### UI-J · 硬件参数
苹果发布会风格，衬线品牌名+2×3参数网格（每格SVG图标+大数字+说明），参数：23g/六轴IMU/四麦克风/生理传感/NPU/36h续航。

### UI-K · 静默黑场
纯黑 `#000000`，衬线体（Georgia）单行居中，3秒 `ease-in` 极慢渐显，**无任何其他元素**。

### UI-L · 落版
纯黑三行依次渐显（0s/1s/2s）：`Evans` 60px衬线 → `Lifelong.` 40px金色斜体 → 「陪你一生的AI共生体」14px小字间距。

---

## 录制为透明背景视频

```bash
# Puppeteer（推荐，无人值守）
node record_ui.js --input ui-a.html --output ui-a.mp4 --duration 8

# OBS：浏览器来源 → file:///root/evans-ui/ui-a.html → 录制 MP4 H.264 30fps
# 透明背景版（body background: transparent）
ffmpeg -i input.mp4 -vf "chromakey=0x07080a:0.1:0.05" -c:v prores_4444 out_alpha.mov
```

## 合成注意事项

- 叠加模式：Normal，不透明度 100%
- 入点：空白屏出现后 0.5s 再出现
- 空白屏 Prompt 必须写：`screen remains completely blank throughout` / `NO UI on screen`
- UI-K、UI-L 直接作为独立镜头，不需要叠加
