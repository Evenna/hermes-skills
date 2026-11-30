# WebGL Fluid Simulation — Compact Right-Panel Tutorial Pattern

Built June 2026. Deployed at: https://evenna.github.io/evans-home/fluid-tutorial/
Source: /root/evans-home/fluid-tutorial/

---

## Version History & Content Angle Rejections

Three versions were built. Only v3 was accepted.

| Version | Angle | Outcome |
|---------|-------|---------|
| v1 | Tech explainer (原理/技术/参数/Vibe Coding步骤) | ❌ Rejected: "讲解不太好，面向小白" |
| v2 | Fork-from-source (找现成源码 → Fork → 改参数) | ❌ Rejected: "不找源代码，直接从0实现" |
| v3 | 从零AI对话 (空文件 → 说给AI → 一步步做出来) | ✓ Accepted |

**Lesson**: For Evans/Evenna audience, always lead with "怎么用AI对话从零做出这个"，not "这个技术是什么" or "找现成代码改"。

---

## v3 Accepted: 8-Slide "从零AI对话" Structure

| # | Slide | Content |
|---|-------|---------|
| 0 | 封面 | 「从一个空白文件，说出这个效果」— 定调 |
| 1 | 先理解目标 | 你在做什么：一个 index.html，液体是实时算的，用显卡 |
| 2 | 涉及哪些技术 | 听说过这几个词就够：HTML/WebGL/Shader/Navier-Stokes，不需要学 |
| 3 | Step 1: 第一句话 | 完整可复制起始 Prompt，拿到代码存成 index.html |
| 4 | Step 2: 迭代 | 效果出来但不好看 → 颜色/发光/流动/开场动画，每条给具体说法 |
| 5 | Step 3: 加自己内容 | 叠文字/改交互/加彩蛋，变成你的作品 |
| 6 | 发布上线 | GitHub Pages 三步 |
| 7 | 遇到问题 | F12报错/缓存延迟/让AI给完整文件 |
| 8 | 思路总结 | 你是导演AI写代码；描述越具体越准；迭代是正常的 |

### 起始 Prompt（第3页展示，完整可复制）
```
我想做一个网页，打开后全屏显示一个实时流体模拟效果，像彩色液体在流动。
用 WebGL 实现，鼠标拖动时在那个位置倒入彩色颜料，颜料会顺着物理规律扩散。
背景是黑色，颜色鲜艳。
帮我生成一个完整的 index.html 文件，所有代码都在这一个文件里，
不要分成多个文件，不要依赖外部库。
```

### 万能修复句（第7页展示）
```
我现在的 index.html 是这个（粘贴全部代码）。
我想实现___，帮我修改，给我完整的新版本。
```

---

## Why this pattern (not 9-chapter)

The WebGL Fluid Simulation site (evenna.github.io/WebGL-Fluid-Simulation/) is
iframe-embeddable — no X-Frame-Options block. So the left pane shows the REAL site.
No need for per-chapter canvas demos. The viewer can experience and learn simultaneously.

---

## 4-file structure (write in this order to avoid stream timeouts)

1. `index.html` — layout shell only, loads CSS + 3 JS files
2. `style.css`  — all styles (~300 lines), separated to stay under 8K token limit
3. `slides.js`  — window.SLIDES array, entries, each with {id, html}
4. `app.js`     — goTo(), dot nav, keyboard, swipe, resize handle drag (~100 lines)

## index.html skeleton

```html
<div id="sim-panel">
  <iframe id="sim-iframe" src="[target-url]" allowfullscreen></iframe>
  <div id="sim-hint">← 在这里拖动鼠标 体验</div>
</div>

<div id="tutorial-panel">
  <div id="tut-header">
    <div id="tut-logo">项目名</div>
    <div id="tut-progress-wrap"><div id="tut-progress-bar"></div></div>
    <div id="tut-step-label">1 / 7</div>
  </div>
  <div id="tut-slides-wrap"><div id="tut-slides"></div></div>
  <div id="tut-nav">
    <button id="btn-prev" onclick="tutPrev()">←</button>
    <div id="tut-dots"></div>
    <button id="btn-next" onclick="tutNext()">→</button>
  </div>
</div>

<div id="resize-handle"></div>

<script src="slides.js"></script>
<script src="app.js"></script>
```

## Key CSS rules

```css
/* Fixed split layout */
#sim-panel {
  position: fixed; top:0; left:0; bottom:0;
  width: calc(100vw - 380px);
}
#tutorial-panel {
  position: fixed; top:0; right:0; bottom:0;
  width: 380px;
  display: flex; flex-direction: column;
}
#resize-handle {
  position: fixed; top:0; bottom:0;
  left: calc(100vw - 380px);
  width: 4px; cursor: ew-resize; z-index:100;
}

/* Slides strip */
#tut-slides {
  display: flex;
  transition: transform .45s cubic-bezier(.4,0,.2,1);
}
.tut-slide {
  min-width: 100%; height: 100%;
  overflow-y: auto; padding: 28px 24px 20px;
}

/* Hint fades after 4s */
#sim-hint {
  animation: hintFade 4s ease-in-out 2s forwards;
}
@keyframes hintFade {
  0%,80%{opacity:1} 100%{opacity:0}
}
```

## slides.js pattern

```js
window.SLIDES = [
  { id: 'cover', html: `<div class="cover-slide">...</div>` },
  { id: 'what',  html: `
    <div class="s-eyebrow">第 1 页 · 先理解目标</div>
    <div class="s-title">...</div>
    <div class="s-card">...</div>
    <div class="s-tip">...</div>
  ` },
  // ...
];
```

## app.js core

```js
(function() {
  const TOTAL = window.SLIDES.length;
  let cur = 0;

  window.SLIDES.forEach((s,i) => {
    const div = document.createElement('div');
    div.className = 'tut-slide';
    div.innerHTML = s.html;
    slidesEl.appendChild(div);
  });

  function goTo(n) {
    cur = Math.max(0, Math.min(TOTAL-1, n));
    slidesEl.style.transform = `translateX(-${cur * 100}%)`;
    barEl.style.width = `${((cur+1)/TOTAL)*100}%`;
    labelEl.textContent = `${cur+1} / ${TOTAL}`;
    slidesEl.children[cur].scrollTop = 0;
    // update dots + disable buttons at extremes
  }

  window.tutPrev = () => goTo(cur - 1);
  window.tutNext = () => goTo(cur + 1);
  goTo(0);
})();
```

## Reusable slide component HTML patterns

### s-card (glassmorphism card)
```html
<div class="s-card">
  <div class="s-card-title"><span style="color:var(--blue)">●</span> Title</div>
  <div class="s-card-body">Body text with <strong>emphasis</strong> and <code>code</code></div>
</div>
```

### s-steps (numbered step list)
```html
<ol class="s-steps">
  <li><span class="step-num">1</span><div><strong>Step title</strong><br>Description</div></li>
</ol>
```

### s-params (2-col parameter grid)
```html
<div class="s-params">
  <div class="s-param">
    <div class="s-param-name">param name</div>
    <div class="s-param-val">plain label</div>
    <div class="s-param-desc">one-line desc</div>
  </div>
</div>
```

### s-code (prompt / code display block — use for copy-paste prompts)
```html
<div class="s-code">
  <pre><span class="cm">/* 直接复制发给 AI */</span>

帮我...</pre>
</div>
```

### s-tip (amber callout)
```html
<div class="s-tip">
  <span class="s-tip-icon">💡</span>
  Tip text — direct action for the viewer.
</div>
```

## Pitfall: stream timeout
Total word count of all 4 files was ~800 lines. The slides.js alone was ~340 lines.
Had previously tried single-file — hit the 8K token write_file stream timeout.
Solution: always split into index.html + style.css + slides.js + app.js.
