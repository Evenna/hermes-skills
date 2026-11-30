# 首页画布：「伪无限」= 固定总量 + 软边界（v55 → v58 现行）

## 用户需求演变（同一天两次纠正，以最后一条为准）
1. v55：缩小画布后多滑几下，整个网页就很卡。「准备多少资源就放多少，有边界就行。」于是改成每张卡只摆一次，并且限制平移范围。
2. **v58（现行）**：改完后用户嫌「画布有点太小，有边界感觉不好」。用户要的是**伪装成无限画布**：拖着锅到处走时感觉很自由，但又不能卡。
   - 教训：用户说「有边界就行」，真正想要的是「不卡」，不是「小」。
   - 解决性能问题时，不要顺手把**体验尺度**砍掉。如果要改变画布尺寸或手感，先用一句话说明取舍（例如「我会把卡片总数固定在约 1200 张，世界变大一圈」），再动手。

## 卡顿根因（app.js 原无限版）
- `visibleMap(bounds)` 按视野沿螺旋 `scatterNode(kind,index)` 无限生成节点，资源池用取模循环。视野越大，节点和 DOM 越多。
- `renderTerritories` 按视野算 `ex/ey`。世界一变大就调用 `fieldTextures()` 重建 SVG，并重新 bake 位图。平移或缩放时会反复重建，这是最重的一块。
- 每帧可能一次 `createNode` 几十张卡，单帧长任务超过 100ms。

## 现行修法（v58，只改 app.js）
1. **fixedCloud（预生成、总量固定）**：常量 `LAPS=3`。每类按螺旋把 `scatterPools[kind]` 循环摆 `pool.length*LAPS` 张（`node.it=pool[placed++%pool.length]`），沿用原来的避让过滤（中心锅区、十字轴留白）。总数约 1280 张。
   - 同一张卡相隔很远，邻居也不同，肉眼不易看出重复。
   - 想更大就把 LAPS 改成 4，但要重测性能。
2. **visibleMap**：`map + fixedCloud` 按视野过滤，保留 `cachedCloud` 缓存。
3. **WORLD 包围盒**取 12% / 88% 分位，再加 120 余量。不能取极值：象限是椭圆扇形，取极值后，滑到角上会看到 2/3 屏空白。
4. **minZoom = max(0.6, …)**：在 0.45 时一屏约 380 张，偶尔卡顿 0.1–0.17s；0.6 时降到约 250 张，只偶有 0.1s。zoomCanvas 里原来写死的 `.45` 要换成 `minZoom()`。
5. **clampCam**：在 `drawCanvas` 里 `advanceCamera` 之后执行。`wheelPan` 的目标也要钳，否则惯性会一直顶墙。
6. **纹理范围固定**：`renderTerritories` 的 `ex/ey` 由 WORLD 计算，只生成一次。
7. **每帧最多新建 10 张卡**：超出的这一帧先跳过，`keep.delete` 后设 `layout.unsettled=true`，下一帧再建。展开中的卡不受这个限制。
8. **离屏卡复用**：卡片离屏时，DOM 不丢，放进 `parked` Map（上限 700，按 LRU 淘汰）。回到视野时重新 `appendChild`，不再重建，也不用重新解码图片。每帧末尾把 `bornThisFrame` 清零。

## 性能验收（puppeteer，/tmp/shot/perf2.mjs 思路）
- 通过 `?z=` 设置 `camera.zoom`，用 `dispatchEvent(new WheelEvent('wheel',{deltaX:-120,deltaY:-80}))` 连发 200 次，每次间隔 16ms。
- 记录：
  - rAF 帧间隔的 avg / p95 / max；
  - `PerformanceObserver({type:'longtask'})` 统计长任务的次数和总时长；
  - `.tile` 数量。
- 对比旧版：用 `setRequestInterception` 把 `app.js` 替换成 `git show <旧commit>:app.js`。旧的无限版可能直接把页面拖崩（Target closed）。
- 本次数据：
  | 版本 | 长任务次数 | 长任务总时长 |
  |---|---|---|
  | 旧无限版（纹理封顶），0.45 | 27 | 3028ms |
  | 新版，1.0 | 0 | 0 |
  | 新版，0.6 | 5–8 | 约 400–500ms |
- 视觉验收：用 `bd.mjs` 缩到最小，再推到右下角截图，交给 vision 判断有没有大片空白、是否「像无限延伸」。
- 汇报时要说明这是机器模拟，请用户在自己电脑上实际拖一下。

## 遗留问题
- 各象限疏密不均：左上偏挤；右下的 CH 文字胶囊在最小缩放下看不清；左中有一条空带。
- 远处的卡大多是文字胶囊，图片卡偏少。
- 可调参数：`scatterFields` 的 spacing、ax、ay，或者放大 CH 卡在小缩放下的字号。
