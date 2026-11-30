---
name: pixijs
description: "Pixi.js 2D WebGL renderer: sprites, particles, graphics, filters, game loops."
tags: [animation, pixijs, webgl, 2d, game, particles, canvas, frontend]
---

# Pixi.js 2D WebGL 渲染器

Pixi.js 是最快的 2D WebGL 渲染库，支持 WebGPU（v8+）。适用于 H5 游戏、粒子效果、数据可视化、交互广告等场景。

## 安装

```bash
npm install pixi.js  # v8 最新版，WebGPU支持
```

## 核心概念

| 概念 | 说明 |
|------|------|
| `Application` | 主入口，管理渲染器、舞台、ticker |
| `Assets` | 异步资源加载器（纹理、字体、JSON 等） |
| `Sprite` | 基于纹理的 2D 显示对象 |
| `Graphics` | 矢量绘图 API（矩形、圆形、路径） |
| `Container` | 显示对象分组，支持嵌套变换 |
| `ParticleContainer` | 高性能批量精灵容器（万级以上） |
| `Ticker` | 游戏主循环，提供 deltaTime |
| `Filter` | GPU 着色器特效（模糊、发光、色调等） |

## 示例 1 — 基础应用 + 精灵旋转

```javascript
import { Application, Assets, Sprite } from 'pixi.js';

(async () => {
  const app = new Application();
  await app.init({
    width: 800,
    height: 600,
    backgroundColor: 0x1a1a2e,
    antialias: true,
    resolution: window.devicePixelRatio || 1,
  });
  document.body.appendChild(app.canvas);

  const texture = await Assets.load('/sprites/bunny.png');
  const bunny = new Sprite(texture);
  bunny.anchor.set(0.5);
  bunny.x = app.screen.width / 2;
  bunny.y = app.screen.height / 2;
  app.stage.addChild(bunny);

  app.ticker.add((ticker) => {
    bunny.rotation += 0.05 * ticker.deltaTime;
  });
})();
```

> `app.init()` 在 v8 中是异步的，必须 `await`。`ticker.deltaTime` 是帧时间系数，保证不同帧率下动画速度一致。

## 示例 2 — Graphics 矢量绘图 + 交互

```javascript
import { Graphics } from 'pixi.js';

const g = new Graphics();
g.rect(0, 0, 200, 100)
  .fill({ color: 0x4488ff, alpha: 0.8 })
  .stroke({ color: 0xffffff, width: 2 });
g.circle(300, 150, 60).fill(0xff4444);
g.moveTo(0, 0).lineTo(400, 0).lineTo(200, 300)
  .closePath().fill({ color: 0x44ff88, alpha: 0.5 });
app.stage.addChild(g);

// Interaction
g.eventMode = 'static';
g.cursor = 'pointer';
g.on('click', () => g.tint = Math.random() * 0xffffff);
```

> v8 的 Graphics API 完全重写，采用链式调用。`eventMode = 'static'` 开启交互（替代旧版 `interactive = true`）。

## 示例 3 — ParticleContainer 万级粒子

```javascript
import { ParticleContainer, Sprite, Assets } from 'pixi.js';

const container = new ParticleContainer(100000, {
  scale: true, position: true, rotation: true, alpha: true,
});
app.stage.addChild(container);

const texture = await Assets.load('/particle.png');
const particles = [];
for (let i = 0; i < 10000; i++) {
  const p = new Sprite(texture);
  p.anchor.set(0.5);
  p.x = Math.random() * app.screen.width;
  p.y = Math.random() * app.screen.height;
  p.scale.set(0.1 + Math.random() * 0.3);
  p.vx = (Math.random() - 0.5) * 2;
  p.vy = (Math.random() - 0.5) * 2;
  container.addChild(p);
  particles.push(p);
}
app.ticker.add(() => {
  particles.forEach(p => {
    p.x += p.vx; p.y += p.vy;
    if (p.x < 0 || p.x > app.screen.width) p.vx *= -1;
    if (p.y < 0 || p.y > app.screen.height) p.vy *= -1;
  });
});
```

> `ParticleContainer` 使用专用批渲染器，性能远超普通 `Container`。构造时必须声明哪些属性可动态变化。

## 适用场景

- **H5 游戏** — 横版 / 卡牌 / 棋盘类游戏
- **数据可视化** — 大规模节点图、力导向图
- **交互广告** — 带动效的 Banner 和落地页
- **画布编辑器** — 在线设计工具、白板应用
- **粒子特效** — 火焰、烟雾、魔法特效

## 常用 API 速查

```javascript
// 纹理与资源
await Assets.load(url);                    // 加载单个资源
await Assets.load([url1, url2]);           // 批量加载
Assets.unload(url);                        // 释放资源

// 显示对象变换
obj.position.set(x, y);
obj.scale.set(sx, sy);
obj.pivot.set(cx, cy);                     // 旋转/缩放中心点
obj.alpha = 0.5;
obj.visible = false;
obj.zIndex = 10;                           // 需要 container.sortableChildren = true

// 销毁
sprite.destroy({ texture: true });        // 连同纹理一起销毁
app.destroy(true, { children: true });    // 销毁整个应用

// 滤镜
import { BlurFilter } from 'pixi.js';
sprite.filters = [new BlurFilter(4)];

// 文字（静态）
import { Text, TextStyle } from 'pixi.js';
const style = new TextStyle({ fontSize: 24, fill: 0xffffff });
const label = new Text({ text: 'Hello', style });

// 文字（动态高频更新用 BitmapText）
import { BitmapText } from 'pixi.js';
const score = new BitmapText({ text: '0', style: { fontFamily: 'Arial', fontSize: 32 } });
```

## ⚠️ 常见陷阱

1. **v7 → v8 破坏性 API 变更** — `Application.init()` 变为异步；`Graphics` API 全面重写；网上旧教程大量失效，务必以 [官方 v8 文档](https://pixijs.com/8.x/guides) 为准。

2. **仅支持 2D** — Pixi.js 没有 3D 能力。需要 3D 场景请改用 Three.js 或 Babylon.js。

3. **`Text` 每次改内容都重新生成纹理** — 频繁更新文字（如分数、计时器）必须用 `BitmapText`，否则会有严重性能开销。

4. **纹理 GPU 内存泄漏** — 不用的纹理必须手动调用 `texture.destroy()` 或 `Assets.unload(url)`，否则 GPU 显存会持续增长。

5. **Canvas 无 SEO / 无障碍价值** — Pixi.js 输出纯 Canvas/WebGL，搜索引擎无法抓取内容，屏幕阅读器也无法访问，需要额外处理无障碍场景。

6. **`ParticleContainer` 属性限制** — 只有在构造函数中声明的属性（`scale`、`rotation` 等）才能逐粒子动态变化，未声明的属性在运行时修改无效。

## 参考资源

- 官方文档：https://pixijs.com/8.x/guides
- API 参考：https://pixijs.download/release/docs/index.html
- 示例集合：https://pixijs.com/8.x/examples
- GitHub：https://github.com/pixijs/pixijs
