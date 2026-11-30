# Canvas 2D 数据流动画（Matrix 风格）

用于 evans-home 序幕过渡层：全屏字符雨 + 代码片段 + 十六进制块 + 扫描线。
纯 Canvas 2D，无 Three.js 依赖。

---

## v24 当前版：白色 Matrix（白底黑色背景，无绿色）

用户在 v22 绿色版完成后，提供了参考图（Matrix 竖向字符雨），明确要求「不要那个绿色了」——颜色改为纯白 on 黑。

### 颜色迁移对照表（v22 绿 → v24 白）

| 元素 | v22（绿色）| v24（白色）|
|---|---|---|
| 背景 | `rgba(0,4,0,0.15)` | `rgba(0,0,0,0.15)` |
| 字符头部（char列）| `rgba(200,255,220, bright)` | `rgba(255,255,255, bright)` |
| 拖尾（char列）| `rgba(0, g, 0, a)` g:220→60 | `rgba(v,v,v, a)` v:255→45 （白→深灰）|
| 十六进制头部 | `rgba(80,255,80, bright)` | `rgba(255,255,255, bright)` |
| 十六进制拖尾 | `rgba(0,180,0, a)` | `rgba(180,180,180, a)` |
| LOG列头部 | `rgba(160,255,160, a)` | `rgba(255,255,255, a)` |
| LOG列拖尾 | `rgba(0,160,0, a)` | `rgba(140,140,140, a)` |
| 浮动LOG行 | `rgba(0,220,80, 0.18~0.32)` | `rgba(255,255,255, 0.18~0.32)` |
| ERROR行（浮动）| `rgba(0,220,80, ...)` | `rgba(200,200,200, ...)` （稍暗区分）|
| 扫描线 | `rgba(0,255,80, 0.07)` | `rgba(255,255,255, 0.07)` |

### v24 drawFrame 核心片段

```js
function drawFrame(ts) {
  // 纯黑背景（去掉绿色底调）
  ctx.fillStyle = 'rgba(0, 0, 0, 0.15)';
  ctx.fillRect(0, 0, W, H);

  ctx.font = `11px "JetBrains Mono", monospace`;

  for (let ci = 0; ci < COLS; ci++) {
    const col = colData[ci];
    col.y += col.speed;
    const x = ci * COL_W;
    const y = col.y * COL_W;

    if (COL_TYPE[ci] === 'hex') {
      // 十六进制列：白头 + 灰尾
      ctx.fillStyle = `rgba(255, 255, 255, ${col.brightness})`;
      ctx.fillText(randomHex(), x, y);
      for (let j = 1; j < col.len; j++) {
        const a = col.brightness * (1 - j / col.len) * 0.55;
        ctx.fillStyle = `rgba(180, 180, 180, ${a})`;
        ctx.fillText(randomHex(), x, y - j * COL_W);
      }
    } else if (COL_TYPE[ci] === 'log') {
      // LOG 列：白头 + 灰尾
      const logStr = LOG_LINES[ci % LOG_LINES.length];
      for (let j = 0; j < col.len; j++) {
        const ch = logStr[Math.floor(Math.random() * logStr.length)];
        const a  = j === 0
          ? col.brightness
          : col.brightness * (1 - j / col.len) * 0.60;
        ctx.fillStyle = j === 0
          ? `rgba(255, 255, 255, ${a})`
          : `rgba(140, 140, 140, ${a})`;
        ctx.fillText(ch, x, y - j * COL_W);
      }
    } else {
      // char 列（70%）：纯白头 + 白→深灰拖尾
      ctx.fillStyle = `rgba(255, 255, 255, ${col.brightness})`;
      ctx.fillText(randomChar(), x, y);
      for (let j = 1; j < col.len; j++) {
        const frac = j / col.len;
        const v = Math.floor(255 - frac * 210);  // 255 → 45（白→深灰）
        const a = col.brightness * (1 - frac) * 0.75;
        ctx.fillStyle = `rgba(${v}, ${v}, ${v}, ${a})`;
        ctx.fillText(randomChar(), x, y - j * COL_W);
      }
    }

    if (y > H + col.len * COL_W) {
      col.y = -(Math.random() * (H / COL_W) * 0.4);
      col.speed = 0.4 + Math.random() * 1.0;
      col.brightness = 0.5 + Math.random() * 0.5;
      col.len = 20 + Math.floor(Math.random() * 30);
    }
  }

  // LOG_LINES 浮动行（白色，ERROR 行稍暗）
  drawFloatingLogs(ctx, ts);

  // 扫描线 pulse（白色）
  if (Math.random() < 0.004) {
    const scanY = Math.random() * H;
    ctx.fillStyle = 'rgba(255, 255, 255, 0.07)';
    ctx.fillRect(0, scanY - 3, W, 6);
  }
}

function drawFloatingLogs(ctx, ts) {
  ctx.font = '10px "JetBrains Mono", monospace';
  for (const row of floatLogs) {
    row.y += row.speed;
    if (row.y > H + 20) {
      row.y = -20;
      row.text  = LOG_LINES[Math.floor(Math.random() * LOG_LINES.length)];
      row.alpha = 0.18 + Math.random() * 0.14;
      row.speed = 0.25 + Math.random() * 0.5;
    }
    // ERROR 行稍暗，其余纯白
    const isErr = row.text.includes('ERROR') || row.text.includes('403');
    ctx.fillStyle = isErr
      ? `rgba(200, 200, 200, ${row.alpha})`
      : `rgba(255, 255, 255, ${row.alpha})`;
    ctx.fillText(row.text, 20, row.y);
  }
}
```

**关键点**：拖尾用 `rgba(v,v,v,a)` 而非 `rgba(255,255,255,a)`，因为纯白+低alpha叠加后仍偏亮；用灰度 v 从255降到45，同时拖尾的 alpha 随距离衰减，两者共同控制尾部渐隐效果，视觉上白→灰→消失更自然。

---

## v22 版：纯 Matrix 绿 + LOG_LINES 浮行

v22 对 v1 的核心改动：
- 背景改为**纯黑** `rgba(0,4,0,0.15)`（vs. 旧版 `rgba(7,8,12,0.14)` 的冷蓝调）
- **3种列类型**：70% 字符列（白头+绿尾）/ 20% 十六进制列（亮绿）/ 10% LOG列（真实后台日志垂直裂开）
- **LOG_LINES 浮动行**：完整的 HTTP / system 日志行从顶部滑下，叠加在字符雨之上
- **扫描线**：`rgba(0,255,80,0.07)` 水平光脉冲，6px 高
- 持续 **6000ms**，然后 800ms 淡出 → `enterStage2()`

```js
// ── 真实后台日志行 ──────────────────────────────────────────────────
const LOG_LINES = [
  '200 GET /api/v2/archive/scenes',
  'evans.archive.unlock(0xF)',
  'BOOT sequence: stage_2 ready',
  'LOAD scene_manifest.json [OK]',
  '403 POST /admin/override — denied',
  '[WARN] memory_dump: segment 0x7FFE',
  'SHA3_512.verify(payload) = true',
  'AES_GCM.decrypt(session_key)',
  'syscall(SYS_read, fd=3, 4096)',
  '[ERROR] permission: uid=0 required',
  'evans_core: heartbeat 0x0042',
  'JWT.sign(identity, RS256)',
];

// 3列类型分配
const COL_TYPE = [];
for (let i = 0; i < COLS; i++) {
  const r = Math.random();
  COL_TYPE[i] = r < 0.10 ? 'log' : r < 0.30 ? 'hex' : 'char';
}
```

### 字符雨渲染（v22 绿色方案）

```js
function drawFrame(ts) {
  // 纯黑背景，低 alpha = 长拖尾
  ctx.fillStyle = 'rgba(0, 4, 0, 0.15)';
  ctx.fillRect(0, 0, W, H);

  ctx.font = `11px "JetBrains Mono", monospace`;

  for (let ci = 0; ci < COLS; ci++) {
    const col = colData[ci];
    col.y += col.speed;
    const x = ci * COL_W;
    const y = col.y * COL_W;

    if (COL_TYPE[ci] === 'hex') {
      ctx.fillStyle = `rgba(80, 255, 80, ${col.brightness})`;
      ctx.fillText(randomHex(), x, y);
      for (let j = 1; j < col.len; j++) {
        const a = col.brightness * (1 - j / col.len) * 0.55;
        ctx.fillStyle = `rgba(0, 180, 0, ${a})`;
        ctx.fillText(randomHex(), x, y - j * COL_W);
      }
    } else if (COL_TYPE[ci] === 'log') {
      const logStr = LOG_LINES[ci % LOG_LINES.length];
      for (let j = 0; j < col.len; j++) {
        const ch = logStr[Math.floor(Math.random() * logStr.length)];
        const a  = j === 0
          ? col.brightness
          : col.brightness * (1 - j / col.len) * 0.60;
        ctx.fillStyle = j === 0
          ? `rgba(160, 255, 160, ${a})`
          : `rgba(0, 160, 0, ${a})`;
        ctx.fillText(ch, x, y - j * COL_W);
      }
    } else {
      // char 列：白头 + 绿尾
      ctx.fillStyle = `rgba(200, 255, 220, ${col.brightness})`;
      ctx.fillText(randomChar(), x, y);
      for (let j = 1; j < col.len; j++) {
        const frac = j / col.len;
        const g = Math.floor(220 - frac * 160);   // 220 → 60
        const a = col.brightness * (1 - frac) * 0.75;
        ctx.fillStyle = `rgba(0, ${g}, 0, ${a})`;
        ctx.fillText(randomChar(), x, y - j * COL_W);
      }
    }

    if (y > H + col.len * COL_W) {
      col.y = -(Math.random() * (H / COL_W) * 0.4);
      col.speed = 0.4 + Math.random() * 1.0;
      col.brightness = 0.5 + Math.random() * 0.5;
      col.len = 20 + Math.floor(Math.random() * 30);
    }
  }

  drawFloatingLogs(ctx, ts);

  if (Math.random() < 0.004) {
    const scanY = Math.random() * H;
    ctx.fillStyle = 'rgba(0, 255, 80, 0.07)';
    ctx.fillRect(0, scanY - 3, W, 6);
  }
}
```

### 浮动 LOG 行渲染

```js
const floatLogs = Array.from({ length: 5 }, (_, i) => ({
  text:  LOG_LINES[Math.floor(Math.random() * LOG_LINES.length)],
  y:     Math.random() * H,
  speed: 0.25 + Math.random() * 0.5,
  alpha: 0.18 + Math.random() * 0.14,
}));

function drawFloatingLogs(ctx, ts) {
  ctx.font = '10px "JetBrains Mono", monospace';
  for (const row of floatLogs) {
    row.y += row.speed;
    if (row.y > H + 20) {
      row.y = -20;
      row.text  = LOG_LINES[Math.floor(Math.random() * LOG_LINES.length)];
      row.alpha = 0.18 + Math.random() * 0.14;
      row.speed = 0.25 + Math.random() * 0.5;
    }
    ctx.fillStyle = `rgba(0, 220, 80, ${row.alpha})`;
    ctx.fillText(row.text, 20, row.y);
  }
}
```

---

## v1 原始版（供参考）

```js
const COL_W = 10;
const COLS = Math.floor(W / COL_W);

const colData = Array.from({ length: COLS }, () => ({
  y: -Math.random() * H / COL_W,
  speed: 0.5 + Math.random() * 1.2,
  brightness: 0.4 + Math.random() * 0.6,
  len: 18 + Math.floor(Math.random() * 22),
  hexMode: Math.random() < 0.15,
}));

function drawFrame(ts) {
  ctx.fillStyle = 'rgba(7, 8, 12, 0.14)';   // 冷蓝调背景（v1）
  ctx.fillRect(0, 0, W, H);
  // ... (char/hex 绿色方案同 v22 类似，略)
}
```

---

## 字符池（密集感关键）

```js
const CHARS = 'アイウエオカキクケコサシスセソタチツテトナニヌネノ01234567890!@#$%^&*<>{}[]';
const HEX   = '0123456789ABCDEF';
function randomChar() { return CHARS[Math.floor(Math.random() * CHARS.length)]; }
function randomHex()  { return HEX[Math.floor(Math.random() * 16)] + HEX[Math.floor(Math.random() * 16)]; }
```

## 参数调优经验

| 参数 | 偏小效果 | 偏大效果 | 推荐值 |
|---|---|---|---|
| `COL_W` | 更密，字符难辨 | 更稀疏 | 14px |
| 背景 alpha | 拖尾更长（混沌）| 拖尾更短（清晰）| 0.15 |
| `col.len` | 拖尾短，颗粒感 | 拖尾长，流体感 | 20~50 |
| 持续时间 | 过渡太快 | 用户等太久 | 6000ms |
| hex 比例 | 全色调单一 | 太多，花哨 | 20% |
| log 比例 | 失去「后台感」| 字符太规整 | 10% |
| 浮动 LOG 行数 | 少，孤独感 | 太多，压迫感 | 5行 |

## 与 Three.js stage 的衔接

```js
// 1. stage1（粒子球）fade-out
s1.classList.add('fade-out');         // opacity→0 via CSS transition

// 2. 数据流层 fade-in
layer.classList.add('visible');       // opacity→1

// 3. STREAM_DURATION(6000ms) 后：淡出 + enterStage2()
layer.style.transition = 'opacity 0.8s ease';
layer.style.opacity = '0';
setTimeout(() => { layer.style.display = 'none'; }, 900);
enterStage2();
```

CSS z-index 层级：
- stage1: z-index 100
- datastream-layer: z-index 40
- stage2: z-index 50（盖过 datastream）
- evans-overlay: z-index 20

## 配色版本对比

| | v1（冷蓝调）| v22（Matrix 绿）| v24（Matrix 白，当前）|
|---|---|---|---|
| 背景 | `rgba(7,8,12,0.14)` | `rgba(0,4,0,0.15)` | `rgba(0,0,0,0.15)` |
| 字符头部 | 冷白 | 暖绿白 | 纯白 `rgba(255,255,255,x)` |
| 拖尾 | 暗绿 | 绿 `rgba(0,g,0,x)` | 灰度 `rgba(v,v,v,x)` v:255→45 |
| hex | 青色 | 亮绿 | 白/浅灰 |
| 扫描线 | 无 | 绿 | 白 |

**切换建议**：用户提供参考图或说「不要绿色/改成白色」时，直接套用 v24 方案；所有 `rgba(r,g,b,x)` 中 r=g=b 即可，灰度通过 v 值控制明暗梯度。
