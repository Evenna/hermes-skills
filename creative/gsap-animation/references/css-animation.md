# CSS Animation & Transitions

纯 CSS 动画方案：无需 JavaScript，性能最优，适合简单到中等复杂度的界面动效。

## Transition 基础

```css
/* 基础语法 */
.element {
  transition: property duration timing-function delay;
}

/* 多属性过渡 */
.card {
  transition:
    transform 0.3s ease,
    opacity 0.3s ease,
    box-shadow 0.3s ease;
}

/* 常用缓动函数 */
.ease-examples {
  transition-timing-function: ease;           /* 默认：慢入慢出 */
  transition-timing-function: ease-in;        /* 慢入快出 */
  transition-timing-function: ease-out;       /* 快入慢出 */
  transition-timing-function: ease-in-out;    /* 慢入慢出（更对称） */
  transition-timing-function: linear;         /* 匀速 */
  transition-timing-function: cubic-bezier(0.34, 1.56, 0.64, 1); /* 弹性 */
  transition-timing-function: steps(4, end);  /* 逐帧（精灵图） */
}
```

### 触发方式

```css
/* :hover 触发 */
.btn {
  transform: scale(1);
  transition: transform 0.2s ease-out;
}
.btn:hover { transform: scale(1.05); }

/* :focus-visible 触发（无障碍友好） */
.input {
  outline: 2px solid transparent;
  transition: outline-color 0.15s;
}
.input:focus-visible { outline-color: #6366f1; }

/* class 切换触发（JS 配合） */
.modal { opacity: 0; transition: opacity 0.3s; }
.modal.is-open { opacity: 1; }
```

## @keyframes 动画

```css
/* 基础语法 */
@keyframes slidein {
  from { transform: translateX(-100%); opacity: 0; }
  to   { transform: translateX(0);     opacity: 1; }
}

/* 多帧控制 */
@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50%       { transform: scale(1.08); }
}

/* 使用动画 */
.element {
  animation: name duration timing-function delay iteration-count direction fill-mode;
}

.card-enter {
  animation: slidein 0.4s ease-out both;
}

.heartbeat {
  animation: pulse 1.5s ease-in-out infinite;
}
```

### animation 属性速查

| 属性 | 说明 | 常用值 |
|------|------|--------|
| `animation-duration` | 时长 | `0.3s`, `1s` |
| `animation-timing-function` | 缓动 | `ease`, `linear`, `cubic-bezier(...)` |
| `animation-delay` | 延迟 | `0s`, `0.1s` |
| `animation-iteration-count` | 次数 | `1`, `infinite` |
| `animation-direction` | 方向 | `normal`, `reverse`, `alternate` |
| `animation-fill-mode` | 填充模式 | `none`, `forwards`, `backwards`, `both` |
| `animation-play-state` | 播放状态 | `running`, `paused` |

## 常用 keyframe 模板

```css
/* 淡入上移（入场常用） */
@keyframes fade-up {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* 弹入 */
@keyframes bounce-in {
  0%   { transform: scale(0.3); opacity: 0; }
  50%  { transform: scale(1.1); }
  70%  { transform: scale(0.9); }
  100% { transform: scale(1);   opacity: 1; }
}

/* 摇动（错误提示） */
@keyframes shake {
  0%, 100% { transform: translateX(0); }
  20%       { transform: translateX(-8px); }
  40%       { transform: translateX(8px); }
  60%       { transform: translateX(-4px); }
  80%       { transform: translateX(4px); }
}

/* 旋转加载 */
@keyframes spin {
  to { transform: rotate(360deg); }
}
.spinner {
  animation: spin 0.8s linear infinite;
}

/* 骨架屏扫光 */
@keyframes shimmer {
  from { background-position: -200% 0; }
  to   { background-position:  200% 0; }
}
.skeleton {
  background: linear-gradient(90deg, #e0e0e0 25%, #f0f0f0 50%, #e0e0e0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}
```

## CSS 自定义属性动画

```css
/* 用 CSS 变量控制动画参数 */
.stagger-item {
  --delay: 0s;
  animation: fade-up 0.5s ease-out var(--delay) both;
}

/* JS 动态设置 */
/* items.forEach((el, i) => el.style.setProperty('--delay', `${i * 0.08}s`)) */

/* @property 注册可插值的自定义属性（Chrome 85+）*/
@property --hue {
  syntax: '<number>';
  inherits: false;
  initial-value: 0;
}

.rainbow {
  background: hsl(var(--hue), 80%, 60%);
  transition: --hue 1s;
}
.rainbow:hover { --hue: 270; }
```

## Scroll-Driven Animations

> Chrome 115+ 原生支持，Firefox/Safari 需 polyfill 或 JS 回退。

```css
/* animation-timeline: scroll() — 随页面滚动播放 */
@keyframes progress {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}

.progress-bar {
  transform-origin: left;
  animation: progress linear both;
  animation-timeline: scroll(root block);
}

/* animation-timeline: view() — 元素进入视口时播放 */
@keyframes reveal {
  from { opacity: 0; translate: 0 40px; }
  to   { opacity: 1; translate: 0 0; }
}

.section {
  animation: reveal linear both;
  animation-timeline: view();
  animation-range: entry 0% entry 40%;
}
```

## View Transitions API

```css
/* 基础页面切换淡入淡出（Chrome 111+）*/
/* JS: document.startViewTransition(() => updateDOM()); */

::view-transition-old(root) {
  animation: 200ms ease-out both fade-out;
}
::view-transition-new(root) {
  animation: 300ms ease-in both fade-in;
}

/* 共享元素过渡 */
.hero-image {
  view-transition-name: hero;
}

::view-transition-old(hero),
::view-transition-new(hero) {
  /* 浏览器自动补间位置/尺寸 */
  animation-duration: 400ms;
  animation-timing-function: ease-in-out;
}
```

## 性能最佳实践

```css
/* ✅ 只动画 transform 和 opacity — 不触发 layout/paint */
.good {
  transition: transform 0.3s, opacity 0.3s;
}

/* ❌ 避免动画 width/height/top/left — 触发 layout */
.bad {
  transition: width 0.3s, margin-top 0.3s;
}

/* GPU 合成层提升（慎用，过多会增加内存） */
.promoted {
  will-change: transform, opacity;
  /* 或：transform: translateZ(0); */
}

/* 动画结束后移除 will-change（JS） */
/* el.addEventListener('transitionend', () => el.style.willChange = 'auto') */

/* 尊重用户减弱动画偏好 */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

## Pitfalls

1. **`display: none` 无法过渡**：从 `display:none` 切换到 `display:block` 不会触发 transition。替代方案：用 `visibility` + `opacity` 组合，或 `height: 0 → auto`（需 JS 辅助）。
2. **`height: auto` 不可插值**：直接过渡到 `auto` 无效。用 `max-height` 代替，或改用 JS/Web Animations API。
3. **`fill-mode: both` 是好习惯**：防止动画开始前闪烁（`backwards`）和结束后回弹（`forwards`）。
4. **层叠上下文副作用**：`transform`、`opacity < 1`、`filter` 等会创建新的层叠上下文，可能导致 `z-index` 行为异常。
5. **Scroll-Driven 兼容性**：`animation-timeline` 目前（2024）仅 Chrome/Edge 支持，Safari/Firefox 需 JS polyfill（`@scroll-timeline` polyfill 或手动监听 scroll）。
6. **`will-change` 滥用**：提前声明太多元素 `will-change: transform` 会大量占用 GPU 内存，只在真正需要优化的元素上使用，且动画结束后重置为 `auto`。
7. **transition 与 animation 混用冲突**：同一属性同时有 transition 和 animation 时，animation 优先级更高，transition 会被忽略。
