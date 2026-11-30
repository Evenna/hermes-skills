# GSAP AI 风格动画

专门用于 AI 系统界面、数据流展示、思维可视化等场景的 GSAP 动画方案。

## 一、打字机效果

### 基础版（逐字符）

```js
async function typeText(el, text, speed = 30) {
  el.textContent = ''
  for (const ch of text) {
    el.textContent += ch
    await sleep(speed + Math.random() * 15)
  }
}
function sleep(ms) { return new Promise(r => setTimeout(r, ms)) }
```

### GSAP 版（带光标）

```js
import gsap from 'gsap'
import { TextPlugin } from 'gsap/TextPlugin'
gsap.registerPlugin(TextPlugin)

const cursor = document.querySelector('.cursor')
gsap.to(cursor, { opacity: 0, repeat: -1, yoyo: true, duration: 0.5, ease: 'steps(1)' })

gsap.to('.output', {
  duration: 2,
  text: { value: '感知到新用户。', delimiter: '' },
  ease: 'none',
})
```

### 多行序列打字机

```js
const lines = [
  { text: '感知到新用户。',  pauseAfter: 800,  cls: '' },
  { text: '开始建立档案。', pauseAfter: 2000, cls: '' },
  { text: '[ERROR] 异常进程检测到。', pauseAfter: 400, cls: 'error' },
]

async function runTypewriter(container, lines) {
  for (const line of lines) {
    const el = document.createElement('div')
    el.className = 'tw-line ' + line.cls
    container.appendChild(el)
    await typeText(el, line.text, line.speed || 28)
    if (line.pauseAfter) await sleep(line.pauseAfter)
  }
}
```

## 二、数据流滚动

```js
let scrollPos = 0

function startScroll(inner) {
  function tick() {
    scrollPos += 0.5
    inner.style.transform = `translateY(-${scrollPos}px)`
    while (inner.children.length > 0) {
      const first = inner.children[0]
      if (first.getBoundingClientRect().bottom < 0) {
        inner.removeChild(first)
        scrollPos -= first.offsetHeight
        inner.style.transform = `translateY(-${scrollPos}px)`
      } else break
    }
    requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}

setInterval(() => {
  const row = createRow(getNextData())
  inner.appendChild(row)
}, 600)
```

### 行颜色语义（AI系统风格）

```css
.type-PERC  { color: #3a8a6a; }  /* 感知层·暗青 */
.type-MEM   { color: #3a5a7a; }  /* 记忆层·暗蓝 */
.type-COGN  { color: #5a7a5a; }  /* 认知层·暗绿 */
.type-ALERT { color: #c8903a; }  /* 警报·琥珀 */
.type-ERROR { color: #c8903a; }  /* 错误·同琥珀 */
```

## 三、脉冲光效（胸针/状态点）

```css
@keyframes breathe {
  0%, 100% { opacity: 0.3; box-shadow: 0 0 6px #c8a87830; }
  50%       { opacity: 1;   box-shadow: 0 0 18px #c8a87870; }
}
@keyframes pulse {
  0%, 100% { opacity: 0.7; box-shadow: 0 0 12px #c8a87860; }
  50%       { opacity: 1;   box-shadow: 0 0 28px #c8a878a0; }
}
.brooch          { animation: breathe 4s ease-in-out infinite; }
.brooch.thinking { animation: pulse 0.8s ease-in-out infinite; }
.brooch.silent   { opacity: 0 !important; animation: none !important; }
```

## 四、故障效果（Glitch）

```js
function triggerGlitch(intensity = 1) {
  const tl = gsap.timeline()
  tl.to('body', {
    x: (Math.random() - 0.5) * 6 * intensity,
    y: (Math.random() - 0.5) * 3 * intensity,
    duration: 0.05,
    ease: 'steps(1)',
    repeat: 4,
    yoyo: true,
    onComplete: () => gsap.set('body', { x: 0, y: 0 })
  })
  tl.to('.tw-line', {
    color: '#7fffd4',
    duration: 0.03,
    stagger: 0.01,
    repeat: 2,
    yoyo: true,
  }, '<')
}
```

## 五、思维链节点动画（六层架构）

```js
const layers = ['感知层', '融合层', '记忆层', '认知层', '决策层', '执行层']
const tl = gsap.timeline()
layers.forEach((layer, i) => {
  tl.fromTo(`.layer-${i}`,
    { opacity: 0.1, borderColor: '#1a2a3a' },
    { opacity: 1, borderColor: '#7fffd4', boxShadow: '0 0 12px #7fffd430', duration: 0.4, ease: 'power2.out' },
    i * 0.3
  )
  tl.fromTo(`.connector-${i}`,
    { scaleY: 0, transformOrigin: 'top center' },
    { scaleY: 1, duration: 0.2, ease: 'power1.in' },
    i * 0.3 + 0.3
  )
})
```

## 六、全屏终端效果（DOM 逐行打印）

用 DOM + flexbox，新行追加到底部，旧行被自然推上去。**不要用 Canvas**。

```js
function buildFullscreenTerminal(layer) {
  const term = document.createElement('div');
  term.style.cssText = `
    position:fixed; inset:0; z-index:200;
    background:#0a0c10;
    font-family:"JetBrains Mono",monospace; font-size:13px; line-height:20px;
    padding: 24px 52px; box-sizing:border-box; overflow:hidden;
    display:flex; flex-direction:column; justify-content:flex-end;
    opacity:0; transition: opacity 0.4s ease;
  `;
  const inner = document.createElement('div');
  inner.style.cssText = `display:flex; flex-direction:column; gap:0; width:100%;`;
  term.appendChild(inner);
  layer.appendChild(term);
  return { term, inner };
}

function printLines(inner, lines, delays) {
  let idx = 0;
  function next() {
    if (idx >= lines.length) return;
    const div = document.createElement('div');
    div.innerHTML = lines[idx];
    inner.appendChild(div);
    while (inner.children.length > 120) inner.removeChild(inner.firstChild);
    idx++;
    setTimeout(next, delays[idx] || 60);
  }
  setTimeout(next, 80);
}
```

### 配色规范（Catppuccin Mocha）

```js
const C = {
  bg:    '#0a0c10', white: '#cdd6f4', dim: '#585b70',
  blue:  '#89b4fa', green: '#a6e3a1', yellow: '#f9e2af',
  red:   '#f38ba8', cyan:  '#89dceb', mauve: '#cba6f7', orange: '#fab387',
};
```

## 七、异步动画函数与 await 的正确接法

```js
// ❌ 错误：调用方 await 拿到 undefined，立刻继续执行
function enterDatastream() {
  setTimeout(() => { enterStage2(); }, 12000);
  // 没有 return Promise
}

// ✅ 正确：wrap 成 Promise，在最后一个 setTimeout 里 resolve
function enterDatastream() {
  return new Promise(resolve => {
    setTimeout(() => {
      term.remove();
      enterStage2();
      resolve();
    }, DURATION + 800);
  });
}

async function runIntro() {
  await enterDatastream();   // 真正等终端跑完
  await sleep(400);
}
```

## Pitfalls

- 打字机用原生 `async/await + setTimeout` 比 GSAP TextPlugin 更灵活，可随时中断
- 数据流滚动用 `transform: translateY` 而不是 `scrollTop`，性能更好
- 故障效果不要太频繁，2-3次足够
- 颜色全程避免纯红色（用琥珀色代替）
- **全屏终端不要用 Canvas**：用 DOM + `flex-direction:column; justify-content:flex-end`
- **终端 DOM 行数限制**：保留最近 120 行，`while(inner.children.length > 120) inner.removeChild(inner.firstChild)`
- **setTimeout 链驱动的动画函数必须返回 Promise**：否则调用方 `await fn()` 会立刻继续
