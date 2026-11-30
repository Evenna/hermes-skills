# Evans 视觉规范 · UI浮层速查

## 配色（Evans v2 定版）

| 变量 | 值 | 用途 |
|------|-----|------|
| bg | `#07080a` | 纯黑背景 |
| text | `#e8e6e0` | 主文字 |
| gold | `#c8a96e` | 主强调色 |
| dark-gold | `#6a5830` | 次要金色 |
| cyan | `#6ab8a0` | 成功/特殊节点 |
| dark-cyan | `#3a6a5a` | 暗青 |
| amber | `#b8823a` | 警告（替代红色） |
| **禁止** | 红色 | ALERT改用暗琥珀 |

透明背景用 `rgba(7,8,10,0.88~0.93)`，保留一点透光感。

## 字体系统

```css
/* 三字体系统 */
font-family: 'EB Garamond', serif;        /* 诗意正文、斜体引用 */
font-family: 'Space Grotesk', sans-serif; /* UI标签、数值、按钮 */
font-family: 'JetBrains Mono', monospace; /* 代码、时间码 */

/* Google Fonts 引用 */
@import url('https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;1,400&family=Space+Grotesk:wght@300;400;500&display=swap');
```

## 动效节奏模板

```css
/* 元素依次出现基础模板 */
.item { opacity: 0; }
.item:nth-child(1) { animation: fadeUp 0.4s ease forwards 0.3s; }
.item:nth-child(2) { animation: fadeUp 0.4s ease forwards 0.6s; }
.item:nth-child(3) { animation: fadeUp 0.4s ease forwards 0.9s; }

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* 数值滚动（JS） */
function animateNum(el, end, suffix, duration, delay) {
  setTimeout(() => {
    let start = 0, startTime = null;
    function step(ts) {
      if (!startTime) startTime = ts;
      const p = Math.min(1, (ts - startTime) / duration);
      el.textContent = Math.round(start + (end - start) * p) + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }, delay);
}
```

## UI 组件目录（Evans宣传片）

| ID | 镜头 | 内容 | body尺寸 | 时长 |
|----|------|------|---------|------|
| UI-01 | 08-B | 跨工具调度界面（甘特+行动卡） | 390×600 | 14s |
| UI-02 | 09-B | 信息洪流过滤（138→5，数字滚动） | 480×520 | 13s |
| UI-03 | 10-B | 第三选项（SVG路径动画+日程表） | 420×480 | 12s |
| UI-04 | 12-B | 防诈骗三联核验（Canvas波形+声纹） | 560×400 | 11s |
| UI-05 | 14-B | 关系图谱星座图（Canvas节点+连线） | 480×480 | 6s |
| UI-06 | 15-B | 书籍排版（目录+正文reveal） | 420×480 | 6s |
| UI-07 | 16-B | 代际翻译卡片（表面言语→真实含义） | 400×360 | 4s |
| UI-08 | 18-B | 时间胶囊（倒计时+附件列表） | 380×380 | 3s |
| UI-09 | 17 | 共生人格雷达图（SVG双图对比） | 700×560 | 8s |

完整HTML代码存于 `/root/evans_prod_p3b.md`（UI-01至UI-04）和 `/root/evans_prod_p3c.md`（UI-05至UI-09）。
