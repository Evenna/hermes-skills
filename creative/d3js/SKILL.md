---
name: d3js
description: "D3.js data-driven SVG/Canvas visualizations: scales, axes, shapes, transitions, force layout."
tags: [visualization, d3, svg, data, charts, animation, force-layout, frontend]
---

# D3.js 数据可视化

D3（Data-Driven Documents）是一个基于数据操作 DOM 的底层工具集，通过将数据绑定到 SVG/Canvas 元素来构建自定义图表。它不是开箱即用的图表库，而是构建图表的工具包。

## 安装

```bash
npm install d3
# 或按需引入子模块（减小打包体积）
npm install d3-selection d3-scale d3-axis d3-shape d3-transition d3-force
```

## 核心概念

| 概念 | 说明 |
|------|------|
| **Selection** | `d3.select` / `d3.selectAll` — 选取 DOM 元素 |
| **Data Join** | `.data(arr).join(enter, update, exit)` — 数据绑定与增删元素 |
| **Scale** | `scaleLinear / scaleTime / scaleBand` — 数据域映射到像素域 |
| **Axis** | `axisBottom / axisLeft` — 基于 scale 自动生成坐标轴 |
| **Shape** | `line / area / arc / pie` — 将数据点转为 SVG path |
| **Transition** | `.transition().duration(ms)` — 平滑动画插值 |
| **Force** | `forceSimulation` — 物理仿真布局（网络图） |

---

## 示例 1 — 柱状图（enter/update/exit + transition）

数据绑定的标准模式：`.join()` 自动处理新增、更新、删除元素，然后用 `transition()` 实现交错入场动画。

```javascript
import * as d3 from 'd3';
const data = [30, 80, 45, 60, 20, 90, 55];
const svg = d3.select('#chart').append('svg')
  .attr('width', 400).attr('height', 200);

const bars = svg.selectAll('rect')
  .data(data)
  .join(
    enter => enter.append('rect').attr('fill', '#4af').attr('opacity', 0),
    update => update,
    exit => exit.remove()
  )
  .attr('x', (d, i) => i * 55)
  .attr('y', d => 200 - d * 2)
  .attr('width', 45)
  .attr('height', d => d * 2);

bars.transition().duration(800)
  .delay((d, i) => i * 100)
  .attr('opacity', 1);
```

---

## 示例 2 — 折线图（scales + axes + 路径绘制动画）

标准 margin convention（留白惯例）+ `scaleTime` + `scaleLinear` + `stroke-dashoffset` 技巧实现路径动画。

```javascript
import { select, scaleTime, scaleLinear, axisBottom, axisLeft, line, extent, curveMonotoneX } from 'd3';

const data = [
  { date: new Date('2024-01'), value: 42 },
  { date: new Date('2024-03'), value: 53 },
  { date: new Date('2024-05'), value: 74 },
];
const margin = { top: 20, right: 30, bottom: 40, left: 50 };
const width = 600 - margin.left - margin.right;
const height = 300 - margin.top - margin.bottom;

const svg = select('#chart').append('svg')
  .attr('width', width + margin.left + margin.right)
  .attr('height', height + margin.top + margin.bottom)
  .append('g').attr('transform', `translate(${margin.left},${margin.top})`);

const xScale = scaleTime().domain(extent(data, d => d.date)).range([0, width]);
const yScale = scaleLinear().domain([0, 100]).range([height, 0]);

svg.append('g').attr('transform', `translate(0,${height})`).call(axisBottom(xScale));
svg.append('g').call(axisLeft(yScale));

const lineGen = line().x(d => xScale(d.date)).y(d => yScale(d.value)).curve(curveMonotoneX);
const path = svg.append('path').datum(data)
  .attr('fill', 'none').attr('stroke', '#4af').attr('stroke-width', 2)
  .attr('d', lineGen);

// stroke-dashoffset 技巧：从路径长度逐渐过渡到 0，实现绘制动画
const totalLength = path.node().getTotalLength();
path.attr('stroke-dasharray', `${totalLength} ${totalLength}`)
  .attr('stroke-dashoffset', totalLength)
  .transition().duration(2000)
  .attr('stroke-dashoffset', 0);
```

---

## 示例 3 — 力导向网络图（force layout + drag）

`forceSimulation` 每 tick 更新节点坐标，配合 `drag` 实现交互拖拽。

```javascript
import { forceSimulation, forceLink, forceManyBody, forceCenter, drag } from 'd3';

const nodes = [{ id: 'A' }, { id: 'B' }, { id: 'C' }];
const links = [{ source: 'A', target: 'B' }, { source: 'B', target: 'C' }];

const sim = forceSimulation(nodes)
  .force('link', forceLink(links).id(d => d.id).distance(80))
  .force('charge', forceManyBody().strength(-300))
  .force('center', forceCenter(300, 200));

const link = svg.selectAll('line').data(links).join('line').attr('stroke', '#999');
const node = svg.selectAll('circle').data(nodes).join('circle')
  .attr('r', 10).attr('fill', '#4af')
  .call(drag()
    .on('start', (e, d) => { if (!e.active) sim.alphaTarget(0.3).restart(); })
    .on('drag', (e, d) => { d.x = e.x; d.y = e.y; })
    .on('end', (e, d) => { if (!e.active) sim.alphaTarget(0); })
  );

sim.on('tick', () => {
  link.attr('x1', d => d.source.x).attr('y1', d => d.source.y)
      .attr('x2', d => d.target.x).attr('y2', d => d.target.y);
  node.attr('cx', d => d.x).attr('cy', d => d.y);
});
```

---

## 适用场景

- **数据新闻可视化** — 自定义叙事图表（滚动动画、注释）
- **BI 仪表板** — 高度定制化的业务图表（标准库满足不了设计需求时）
- **科学数据可视化** — 散点矩阵、热力图、树状图
- **地理可视化** — `d3-geo` + TopoJSON/GeoJSON 渲染地图投影
- **网络图** — 知识图谱、组织架构、依赖关系图

> ⚠️ **D3 不是图表库** — 它是构建图表的工具包。需要开箱即用的图表，请用：
> - **Recharts / Visx** — React 生态，基于 D3 数学层封装
> - **ECharts** — 功能完备、适合国内场景的图表库

---

## 常见陷阱

1. **学习曲线最陡的是 enter/update/exit 模式** — 与普通 DOM 操作思维不同，需要理解数据绑定的三种状态；用 `.join()` 简化三阶段写法

2. **与 React 虚拟 DOM 冲突** — D3 直接操作真实 DOM，React 会覆盖它的修改
   - ✅ 解决方案：D3 只做数学计算（scales、path、layout），React 负责渲染 JSX

3. **不是开箱即用的图表库** — 一条基础折线图需要 50+ 行代码；评估是否值得在项目中引入

4. **SVG 性能上限约 5000 个元素** — 超过后卡顿明显，改用 Canvas（`d3-canvas` 或直接操作 `<canvas>` context）

5. **v5 → v6 破坏性改动** — 网上大量教程基于旧 API（如 `d3.event` 已被移除，改为事件参数直接传入回调），注意辨别版本

6. **d3-transition 与 React state 更新冲突** — 在 React 中避免 D3 transition；改用 CSS transitions 或 `react-spring` / `framer-motion`
