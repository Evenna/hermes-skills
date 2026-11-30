# Anime.js 动画引擎

Anime.js 是一个轻量级 JavaScript 动画库，支持 CSS 属性、SVG、DOM 属性和普通 JS 对象的动画。

## 安装

```bash
npm install animejs
```

```javascript
// ESM (v4)
import anime from 'animejs';

// CDN — v3 (legacy)
// <script src="https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.2/anime.min.js"></script>

// CDN — v4 IIFE (recommended for standalone HTML, no bundler)
// <script src="https://cdn.jsdelivr.net/npm/animejs@4/dist/anime.iife.min.js"></script>
// After loading, use: anime({ targets: '#el', translateX: 300 })
// Note: v4 ESM import changed — use `import { animate } from 'animejs'` not default import
```

## 核心 API

| API | 说明 |
|-----|------|
| `anime({ targets, ...props })` | 创建并立即播放一个动画，`targets` 可以是 CSS 选择器、DOM 节点、JS 对象 |
| `anime.timeline(defaults)` | 创建时间轴，按顺序/偏移量编排多个动画 |
| `anime.stagger(value, opts)` | 为多个目标生成错落延迟，支持 `grid`、`from`、`axis` 选项 |
| `.play()` / `.pause()` | 播放 / 暂停动画实例 |
| `.reverse()` | 反转播放方向 |
| `.seek(time)` | 跳转到指定时间点（毫秒），常用于滚动联动 |
| `anime.setDashoffset` | SVG 路径描边辅助函数，自动计算 `strokeDasharray` |

### 常用配置参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `duration` | number | 动画时长（ms），默认 1000 |
| `delay` | number / function | 延迟（ms），可传函数 `(el, i, total) => i * 100` |
| `easing` | string | 缓动函数，如 `'easeInOutQuad'`、`'spring()'`、`'steps(5)'` |
| `loop` | boolean / number | 循环次数，`true` 无限循环 |
| `direction` | string | `'normal'`、`'reverse'`、`'alternate'` |
| `autoplay` | boolean | 是否自动播放，默认 `true` |
| `update` | function | 每帧回调 `(anim) => {}` |
| `complete` | function | 动画完成回调 |

## 代码示例

### 示例 1 — 基础动画

```javascript
import anime from 'animejs';

anime({
  targets: '.box',
  translateX: 250,
  rotate: '1turn',
  backgroundColor: '#FFF',
  borderRadius: ['0%', '50%'],
  duration: 800,
  delay: 200,
  easing: 'easeInOutQuad',
  loop: 3,
  direction: 'alternate',
  complete: (anim) => console.log('done'),
});

const obj = { value: 0 };
anime({
  targets: obj,
  value: 100,
  duration: 1000,
  update: () => progressBar.style.width = `${obj.value}%`,
});
```

### 示例 2 — 时间轴编排

```javascript
const tl = anime.timeline({ easing: 'easeOutExpo', duration: 600 });

tl
  .add({ targets: '.title',    translateY: [-40, 0], opacity: [0, 1] })
  .add({ targets: '.subtitle', translateY: [-20, 0], opacity: [0, 1] }, '-=400')
  .add({ targets: '.button',   scale: [0.9, 1],      opacity: [0, 1] }, '-=200')
  .add({ targets: '.bg', backgroundColor: '#1a1a2e', duration: 800 }, 0);
```

### 示例 3 — SVG 路径描边 + 网格错落

```javascript
anime({
  targets: 'path',
  strokeDashoffset: [anime.setDashoffset, 0],
  easing: 'easeInOutSine',
  duration: 1500,
  delay: (el, i) => i * 250,
  direction: 'alternate',
  loop: true,
});

anime({
  targets: '.grid-item',
  scale: [
    { value: 0.1, easing: 'easeOutSine',   duration: 500  },
    { value: 1,   easing: 'easeInOutQuad', duration: 1200 },
  ],
  delay: anime.stagger(200, { grid: [14, 5], from: 'center' }),
});
```

## 典型使用场景

| 场景 | 说明 |
|------|------|
| **UI 微交互** | 按钮点击反馈、卡片悬浮效果、表单校验提示 |
| **SVG 图标动画** | 路径描边、形状变形（morphSVG 需手动实现）、加载指示器 |
| **滚动触发动画** | 配合 `IntersectionObserver` 检测入视区后调用 `.play()` |
| **页面切换效果** | 配合路由钩子用时间轴编排入场/出场动画 |
| **数据可视化** | 驱动 JS 对象值，同步更新 Canvas 或自定义渲染 |

### 滚动触发示例

```javascript
const anim = anime({
  targets: '.card',
  translateY: [40, 0],
  opacity: [0, 1],
  autoplay: false,
  duration: 800,
  easing: 'easeOutCubic',
});

const observer = new IntersectionObserver(([entry]) => {
  if (entry.isIntersecting) {
    anim.play();
    observer.disconnect();
  }
}, { threshold: 0.2 });

observer.observe(document.querySelector('.card'));
```

## 常见坑

1. **v3 → v4 破坏性变更**：v4 API 大幅重构，`anime.timeline` 签名、`stagger` 选项均有变化，升级前务必查阅 migration guide。生产项目锁定版本号。
2. **无内置 ScrollTrigger**：不像 GSAP，Anime.js 没有滚动联动插件，需手动使用 `IntersectionObserver` 或监听 `scroll` 事件调用 `.seek(scrollPos)`。
3. **多元素性能**：同时驱动数百个 DOM 元素时性能不如 GSAP。大量粒子/复杂场景建议改用 GSAP + Canvas。
4. **transform 属性互相覆盖**：不要直接写 `transform: 'translateX(100px)'`，应使用 `translateX`、`translateY`、`rotate` 等独立属性。
5. **TypeScript 类型不完整**：建议安装 `@types/animejs` 并对复杂用法手动断言。
6. **`from` / `to` 语法**：单值默认从当前状态开始；需要明确起点时用数组 `[fromValue, toValue]`。
