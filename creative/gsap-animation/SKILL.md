---
name: gsap-animation
description: "Web animation libraries: GSAP, Anime.js, CSS keyframes, Framer Motion, and AI-style effects. Covers timelines, ScrollTrigger, stagger, React integration."
tags: [animation, gsap, animejs, css-animation, framer-motion, web, react, scrolltrigger, svg, frontend]
---

# GSAP Animation

GSAP (GreenSock Animation Platform) is the industry-standard JS animation library.

## Install

```bash
npm install gsap
# React 专用 hook
npm install @gsap/react
```

## 基础用法

```js
import { gsap } from 'gsap'

// 单元素动画
gsap.to('.box', { x: 100, duration: 1, ease: 'power2.out' })
gsap.from('.box', { opacity: 0, y: -50, duration: 0.6 })
gsap.fromTo('.box', { scale: 0 }, { scale: 1, duration: 0.8, ease: 'back.out(1.7)' })
```

## Timeline（序列动画）

```js
const tl = gsap.timeline({ repeat: -1, yoyo: true })
tl.to('.box', { x: 200, duration: 1 })
  .to('.box', { rotation: 360, duration: 0.8 }, '-=0.3')  // 提前0.3s开始
  .to('.box', { scale: 1.5, duration: 0.5 }, '<')          // 与上一步同时
```

## ScrollTrigger

```js
import { ScrollTrigger } from 'gsap/ScrollTrigger'
gsap.registerPlugin(ScrollTrigger)

gsap.to('.panel', {
  xPercent: -100 * (panels.length - 1),
  ease: 'none',
  scrollTrigger: {
    trigger: '.container',
    pin: true,
    scrub: 1,
    snap: 1 / (panels.length - 1),
    end: () => '+=' + document.querySelector('.container').offsetWidth,
  },
})
```

## React 集成（useGSAP hook）

```tsx
import { useGSAP } from '@gsap/react'
import { useRef } from 'react'
import gsap from 'gsap'

gsap.registerPlugin(useGSAP)

function MyComponent() {
  const container = useRef(null)

  useGSAP(() => {
    // 在 container 作用域内自动清理
    gsap.from('.card', {
      opacity: 0,
      y: 40,
      stagger: 0.1,
      duration: 0.6,
      ease: 'power2.out',
    })
  }, { scope: container })

  return <div ref={container}><div className="card">...</div></div>
}
```

## 常用 ease 速查

| ease | 效果 |
|------|------|
| `power1/2/3/4.out` | 减速，自然感 |
| `back.out(1.7)` | 超调弹回 |
| `elastic.out(1, 0.3)` | 弹簧弹跳 |
| `bounce.out` | 落地弹跳 |
| `expo.inOut` | 极速加减速 |
| `none/linear` | 匀速 |

## MorphSVG（SVG 路径变形）

```js
import { MorphSVGPlugin } from 'gsap/MorphSVGPlugin'
gsap.registerPlugin(MorphSVGPlugin)

gsap.to('#circle', { morphSVG: '#star', duration: 1 })
```

## Stagger（批量错开动画）

```js
gsap.from('.item', {
  opacity: 0,
  y: 20,
  stagger: { each: 0.1, from: 'center' },
  duration: 0.5,
})
```

## Pitfalls

- React 中必须用 `useGSAP` 而不是 `useEffect`，否则动画在 StrictMode 下会有问题
- ScrollTrigger 用完要 `ScrollTrigger.kill()` 清理，否则内存泄漏
- GSAP 免费版不含 MorphSVG、DrawSVG 等高级插件（需 Club GreenSock）
- Three.js + GSAP 配合时，在 `useFrame` 外用 GSAP，在 `useFrame` 内直接改属性

---

## Other Animation Libraries

For library-specific deep dives, see the linked references:

- **`references/animejs.md`** — Anime.js: lightweight, timeline API, SVG path animation, stagger grids. Good for UI microinteractions and scroll-triggered entry animations without a GSAP subscription.
- **`references/css-animation.md`** — Pure CSS: `@keyframes`, `transition`, CSS custom properties, scroll-driven animations (`animation-timeline: scroll()`), View Transitions API. Zero JS, best performance.
- **`references/framer-motion.md`** — Framer Motion: React-first declarative animations, variants state machine, layout animations, `AnimatePresence`, page transitions, gestures (`whileHover`, `whileTap`).
- **`references/gsap-ai-animation.md`** — GSAP AI-style effects: typewriter, data-stream scrollers, pulse glows, glitch, neural-network node animations. Use for AI exhibition / sci-fi UI.
- **`references/lottie-and-rive.md`** — Lottie (After Effects JSON replay) and Rive (interactive state-machine animations): install, API, React integration, use cases, pitfalls, and when to choose each vs GSAP. (Absorbed from `lottie` skill.)

- **`references/storyboard-to-code-waiting-animation.md`** — Polished looping "waiting/processing" interlude (e.g. LLM call): storyboard-first workflow (gpt-image-2 frames each with a code-implementation note, style ladder photoreal→flat→**soft semi-real with original asset** = what this user accepts), beat structure enter/loop/stop/exit, WAAPI smoothness tricks (orbit + commit position, cross-fade captions, asymptotic progress bar, steam on light bg), headless verification recipe.

Load via `skill_view(name="gsap-animation", file_path="references/<name>.md")`.

## User preference (animation work)
- If a code animation gets "丑", stop iterating in code — make a storyboard first, align style, then implement. Every frame must be achievable with 2D transform/opacity/gradient/particles; keep the page's existing hero asset unchanged (no 3D flip/tilt, no photoreal props).
- "丝滑" = transform/opacity only, eased keyframes, no snap-backs between loop iterations, cross-faded text.
- No explanatory text chips/verdict labels inside animations ("AI味太重") — let motion tell it. Floating words need a backing (e.g. inside a smoke puff) + typography distinct from existing UI text. Loops need variety (randomly rotate several motion variants, include "jump/toss" moments). Details in the storyboard reference.
