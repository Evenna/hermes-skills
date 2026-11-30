# Framer Motion

React 最主流的声明式动画库，与 React 深度集成。

## Install

```bash
npm install framer-motion
```

## 基础 motion 组件

```tsx
import { motion } from 'framer-motion'

<motion.div
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  exit={{ opacity: 0, y: -20 }}
  transition={{ duration: 0.4, ease: 'easeOut' }}
/>
```

## Variants（状态机动画）

```tsx
const cardVariants = {
  hidden: { opacity: 0, scale: 0.8 },
  visible: { opacity: 1, scale: 1, transition: { duration: 0.5 } },
  hover: { scale: 1.05 },
  tap: { scale: 0.95 },
}

<motion.div
  variants={cardVariants}
  initial="hidden"
  animate="visible"
  whileHover="hover"
  whileTap="tap"
/>
```

## 列表错开动画（stagger）

```tsx
const container = {
  hidden: {},
  show: { transition: { staggerChildren: 0.1 } },
}
const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

<motion.ul variants={container} initial="hidden" animate="show">
  {items.map(i => (
    <motion.li key={i} variants={item}>{i}</motion.li>
  ))}
</motion.ul>
```

## 页面切换动画（AnimatePresence）

```tsx
import { AnimatePresence, motion } from 'framer-motion'

<AnimatePresence mode="wait">
  <motion.div
    key={pathname}
    initial={{ opacity: 0, x: 20 }}
    animate={{ opacity: 1, x: 0 }}
    exit={{ opacity: 0, x: -20 }}
    transition={{ duration: 0.3 }}
  />
</AnimatePresence>
```

## Layout 动画（自动位置过渡）

```tsx
<motion.div layout layoutId="shared-element" />

// 共享元素过渡
// 组件A
<motion.img layoutId="hero-image" src={src} />
// 组件B
<motion.img layoutId="hero-image" src={src} style={{ width: 400 }} />
```

## useAnimation（命令式控制）

```tsx
import { useAnimation } from 'framer-motion'

const controls = useAnimation()
await controls.start({ x: 100, transition: { duration: 0.5 } })
controls.stop()

<motion.div animate={controls} />
```

## useScroll + useTransform（滚动动画）

```tsx
import { useScroll, useTransform, motion } from 'framer-motion'

const { scrollYProgress } = useScroll()
const opacity = useTransform(scrollYProgress, [0, 0.5, 1], [0, 1, 0])
const scale = useTransform(scrollYProgress, [0, 1], [0.8, 1.2])

<motion.div style={{ opacity, scale }} />
```

## 手势

```tsx
<motion.div
  drag
  dragConstraints={{ left: 0, right: 200 }}
  whileDrag={{ scale: 1.1 }}
  whileHover={{ scale: 1.05, rotate: 3 }}
  whileTap={{ scale: 0.95 }}
  whileInView={{ opacity: 1 }}
/>
```

## Pitfalls

- `AnimatePresence` 必须包在组件外层，且子组件要有唯一 `key`，`exit` 才能正确触发
- `layout` 动画在 flex/grid 容器中需给父容器也加 `layout`
- `layoutId` 跨组件共享时，两个组件不能同时存在于 DOM
- SSR（Next.js）中用 `LazyMotion` + `domAnimation` 减小包体积
- transition 写在 variants 里优先级高于组件上的 transition prop
