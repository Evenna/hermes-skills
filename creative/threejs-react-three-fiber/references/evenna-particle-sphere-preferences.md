# Evenna 粒子球审美偏好记录

项目：evans-home (`https://github.com/Evenna/evans-home`)  
场景：首页 Stage 1 粒子能量球

## 用户明确指出的问题 → 正确方向

### 粒子分布
- ❌ 赤道密集、两极稀疏 → 用户说「不对」
- ❌ pow=0.22，极点过于密集赤道完全空 → 用户说「不自然」、「中间不是完全空的」
- ✅ **pow=0.45，两极稍多赤道稍少，中间有粒子，自然过渡**
- 关键描述：「上下比较密集中间比较稀疏，自然的过渡」

### 粒子数量
- ❌ 48000 颗 → 用户说「粒子太多太密」
- ❌ 4000 颗（测试极端值）
- ✅ **8000 颗**（核心层），让疏密对比视觉可见但不显空洞

### 粒子外观
- ❌ 高斯模糊软边纹理（`[[0,1],[0.04,0.98],[0.15,0.55],[0.38,0.08],[1,0]]`）→ 用户说「不要加模糊」
- ✅ **硬边清晰圆点**（`[[0,1],[0.55,1],[0.75,0.6],[0.90,0.1],[1,0]]`，32px）
- 用户原话：「清晰的圆点不要加模糊」

### 旋转动态感
- ❌ 单纯 y 轴旋转（机械感）→ 用户说「不仅仅横着转，可以不同角度转」
- ✅ **y/x 双轴持续累积旋转 + z 轴双频叠加正弦漂移，三层（core/halo/spark）速度各异**

### 有机感 / 震动呼吸感（v10 新增）
- ❌ 纯球壳均匀分布（粒子全在 r=R 表面）→ 用户说「还是好整齐，持续带一种震动的呼吸感，不要太圆」
- ✅ **体积分布 + 逐粒子独立振动 + 双频呼吸**（main.v10.js）
- 核心思路：
  - 粒子填充球体体积（radial 0.60~1.0），不贴表面
  - 每颗粒子独立振频（0.8~2.8）/振幅（3~18%）/方向（随机单位向量）
  - 透明度随振动能量浮动，剧烈抖动时更亮
  - 轮廓噪声 ±22% 让外形凹凸

### 沙丘/地面粒子层
- 用户调整历史：
  - 太暗（vA=0.25~0.53）→ 用户说「看不清」
  - 太亮（vA=0.72~1.0）→ 用户说「暗一点点」
  - 再暗（vA=0.55~0.95）→ 用户说「还是暗一点」
  - ✅ 最终接受区间：**vA = 0.28 + twinkle*0.18（约 0.28~0.46），颜色用暗档**
  
  ```glsl
  vCol = mix(vec3(0.18, 0.26, 0.42), vec3(0.28, 0.50, 0.80), isCool);
  ```

## 最终生效参数（v9 基础版，用户接受）

```js
// 核心粒子球
const N_CORE = 8000;
const CORE_R = 1.6;
// 分布
const cosP = Math.sign(u) * Math.pow(Math.abs(u), 0.45);
// 粒子大小
coreSz[i] = 0.014 + Math.random() * 0.008;
// 纹理（硬边圆点）
const ptTex = makeTex(32, [[0,1],[0.55,1],[0.75,0.6],[0.90,0.1],[1,0]]);
// GLSL 透明度
vA = (0.35 + aLat * 0.55) * twinkle * (1.0 + uSpeak * 0.35);
// 旋转（每帧 tick）
corePts.rotation.y += dt * (0.032 + spk * 0.08);
corePts.rotation.x += dt * (0.018 + spk * 0.04);
corePts.rotation.z  = 0.12 * Math.sin(t * 0.09) + 0.06 * Math.sin(t * 0.23);
```

## v10 有机震动版参数（待用户确认）

```js
// 体积分布
const radial = 0.60 + 0.40 * Math.pow(Math.random(), 0.45);
const bump = Math.sin(nx*3.7+ny*2.9)*Math.cos(nz*3.1)*0.22
           + Math.sin(nx*7.3-nz*5.8+ny*4.2)*0.10
           + Math.sin(ny*11.1+nz*8.3)*0.05;

// 逐粒子振动属性
aFreq[i]  = 0.8 + Math.random() * 2.0;   // 频率
aAmp[i]   = 0.03 + Math.random() * 0.15; // 振幅
// aDirX/Y/Z: 随机振动方向

// 双频呼吸
// float breathe = 1.0 + sin(uTime*0.18)*0.04 + sin(uTime*0.41)*0.02;

// 透明度绑定振动能量
// float energy = sin(uTime * aFreq + aPhase * 6.28);
// vA = (0.30 + aLat*0.50 + energy*aAmp*1.5) * twinkle * (1.0 + uSpeak*0.35);
```

## Canvas 2D 数据流过渡层（Matrix 风格，科幻感）

用于 evans-home Stage 1 → Stage 2 的过渡：粒子球/序曲结束后，满屏数据流滚动约 5.5 秒，再淡出进入档案室。

**结构**：独立 `<div id="datastream-layer">` + `<canvas>`，z-index 介于 stage1（z=100）和 stage2（z=50）之间（用 z=40，数据流覆盖在两者上面）。

**v17 密集科幻版关键参数**：

```js
// 列宽 10px（更密），字符 10px monospace
const COL_W = 10;
const COLS = Math.floor(W / COL_W);  // 约 192 列@1920px

// 字符池：二进制密集感 + 片假名 + 符号
const CHARS = '01010110100111001101001011001011アイウエカキクケコサシスセタチツテナニ{}[]<>=!&|^~#$%@*+-_';
const HEX   = '0123456789ABCDEF';
// 15% 列显示十六进制双字节（亮青色），增加终端/内存 dump 感
// 85% 列是普通字符雨（亮白头部 → 渐暗绿拖尾）

// 拖尾：更长（18~40 字符），背景透明度更低（0.14），拖尾更持久
ctx.fillStyle = 'rgba(7, 8, 12, 0.14)';

// 偶发扫描线（概率 0.004/帧）增加科幻感
if (Math.random() < 0.004) {
  const grad = ctx.createLinearGradient(0, scanY - 3, 0, scanY + 3);
  grad.addColorStop(0.5, 'rgba(80,255,160,0.06)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, scanY - 3, W, 6);
}
```

**代码片段池（真实感，间歇出现）**：
```js
const CODE_FRAGS = [
  'SELECT * FROM users WHERE',  'INNER JOIN sessions ON',
  'AES_256_GCM.decrypt(',       'SHA3_512.hash(payload',
  'JWT.verify(token,secret)',    '0xDEADBEEF 0x7FFF4A2B',
  'void* __ptr = malloc(',      'for(;;){recv(fd,buf,',
  '__asm volatile("nop")',       'scene_id=S07 user=e8f2',
  '[CLASSIFIED] ACCESS:0x1',    'KERNEL PANIC: segfault',
  'evans.archive.unlock()',      'scene.render(delta)',
  // ...实际感越强越好，混合系统调用、加密、Evans专属
];
```

**时序控制（v17）**：
```js
const STREAM_DURATION = 5500; // ms，约 5.5 秒（更震撼）
// 数据流结束 → 淡出 layer (0.8s) → enterStage2()
// Evans 对话 await sleep(6600) 后才开始（5500 + 800 + 300 余量）
```

**不需要 Three.js**：纯 Canvas 2D，轻量，不依赖 WebGL。



用户多次反馈「没变化」，原因：GitHub Pages CDN 缓存未失效。

排查步骤：
1. `curl -s "https://evenna.github.io/evans-home/main.js" | grep "N_CORE"` → 看到旧值说明 CDN 缓存
2. 解法：重命名文件（`main.js` → `main.v8.js`），index.html 跟着改
3. 推送后等待 Pages 部署，`curl -s -o /dev/null -w "%{http_code}" .../main.v8.js` 确认 200
4. 告诉用户直接刷新（不需要 Ctrl+Shift+R，因为文件名变了）

## 版本演进摘要

| 版本 | 关键变化 | 用户反馈 |
|------|---------|---------|\
| v1~v7 | 多次 CDN 修复、颜色调整 | 白屏/没变化 |
| v8 | 文件改名破 CDN 缓存、多轴旋转、暗沙丘 | （首次可见，被认可为 baseline） |
| v9 | 硬边圆点、pow=0.45 自然分布、体积分布+静态噪声 amp 0.18/0.09/0.04 + 动态 warp 0.12/0.07/0.04 | 「返回上一版，现在形状太奇怪了」→ 已 revert |
| v10 | 体积分布、逐粒子独立振动、双频呼吸、透明度绑定能量 | 「还是好整齐，持续带一种震动的呼吸感，不要太圆」→ 已 revert 到 v8 |
| v11 | 基于 v8，添加微弱静态噪声 0.07/0.04/0.02 + 动态 warp 0.035/0.020/0.010 | 「还是太大」|
| v12 | warp 进一步缩减至 0.007/0.005/0.004/0.003/0.003（5 频叠加），静态噪声同步减弱 | 「你突出的位置还是没有变化，就一直突出」|
| v13 | warp 采样从 `dir` 改为 `position`（旋转后坐标）| 用户指出「不是固定不动的，是不同位置起起伏伏」→ 仍然固定，因为 position 也随旋转变化 |
| v14 | 加 `aNorm` attribute 保存初始法线，warp 用 `aNorm` 采样 → 波纹在时间上流动不随粒子转 | 「你突出的位置还是没有变化就一直突出」→ 根因是静态 noise，不是 aNorm |
| v15 | **去掉 JS 静态 noise（r = CORE_R 纯球），warp 幅度 ×8（0.055/0.040/0.025/0.012/0.010）** | ✅ 「栗子球觉得还可以，没问题了」→ 首次粒子球被接受 |
| v16 | 新增 Canvas 2D 数据流过渡层（Matrix 风格），改 Evans 对话叙事为「主动带你进后台」，改序曲无标点居中文字 | 收到「更科幻更密集更强」指令 → v17 |
| v17 | 数据流列宽 14→10px（密1.4×），加十六进制列、偶发扫描线、拖尾加长，持续 5.5s；首页文字去标点+居中+加亮；speak 震动加低通平滑滤波 | ✅ 接受（当时） |
| v18~v20 | HUD 覆盖层（白色数据卡）、浮动卡布局实验、固定左右侧栏尝试 | 用户要求「做UI不要出现那么多不一样的颜色，我们的主色就用白色就可以了，高级一点，简约一点」→ v21 |
| v21 | 粒子球分布改为赤道密集（pow=2.2 + rejection sampling 跳过极点），HUD 改为白色，但仍有 cyan 多色 | 用户发参考图，要求模仿白色浮动卡片风格 |
| v22 | **赤道密集 rejection sampling（精确版）；HUD 全白 `rgba(255,255,255,0.xx)`；数据流升级为纯 Matrix 绿（`rgba(0,4,0,0.15)` 纯黑背景 + 3列类型 + LOG_LINES 浮行）；持续 6000ms** | 用户反馈「没变化」（CDN 缓存了 v22 的纹理修改），GitHub Pages CDN 也缓存了 `index.html` 本身 → 改名到 v23 |
| v23 | **极硬边粒子纹理**：stops 改为 `[[0,1],[0.82,1],[0.83,0],[1,0]]`（82% 硬切，零羽化）；文件从 `main.v22.js` 改名为 `main.v23.js` 以破 CDN 缓存 | ⏳ 等待用户 Ctrl+Shift+R 后确认 |

## v22 赤道密集球面分布（rejection sampling 精确版）

v21 用 pow=2.2 整体偏赤道，但赤道/极点的密度比不够极端。v22 改为在均匀基础上用 rejection sampling 精确稀疏极点区域：

```js
for (let i = 0; i < N_CORE; i++) {
  const u    = 2 * Math.random() - 1;
  const cosP = u;                           // 均匀基础（不用 pow）
  const latFactor = Math.abs(cosP);         // 0=赤道  1=极点

  // 极点区域分两阶段跳过：latFactor>0.72 有65%概率跳过，>0.90 有90%概率跳过
  if (latFactor > 0.72 && Math.random() < 0.65) { i--; continue; }
  if (latFactor > 0.90 && Math.random() < 0.90) { i--; continue; }

  const sinP = Math.sqrt(Math.max(0, 1 - cosP * cosP));
  const theta = 2 * Math.PI * Math.random();
  const nx = sinP * Math.cos(theta);
  const ny = cosP;
  const nz = sinP * Math.sin(theta);
  // r = CORE_R（纯球，无静态 noise）
  // ...
}
```

**对比 pow 方案**：
- `pow = 2.2`：全局光滑偏移，赤道略密但极点不算特别稀疏
- rejection sampling：极点 latFactor>0.72 强制跳过65%，>0.90 跳过90%，赤道粒子比极点多约5倍——视觉上更明显的「环状密集带」

**注意 `i--; continue` 模式**：退还循环计数器保证最终恰好 N 颗粒子（不多不少）。

**结合颜色**：赤道密集时透明度梯度方向要跟着变——赤道（latFactor=0）最亮，向极点渐暗：
```glsl
// 赤道密集配色：赤道亮 → 极点暗
float eqFactor = 1.0 - abs(aNorm.y);   // 赤道 1.0，极点 0.0
vA = (0.20 + eqFactor * 0.75) * twinkle * (1.0 + uSpeak * 0.35);
```

## 动态起伏的正确实现（v15 最终结论）

v12~v14 的根本问题：JS 端 `Math.sin/cos` 静态噪声烘入 `position`，球体永久变形为固定形状。GLSL warp 只是让固定凸起在时间上有微弱颤抖，用户看到的是"某个位置一直突出"而不是"流动的波纹"。

**正确实现三要素**：

1. **JS 端纯球**：`const r = CORE_R;`（不加任何 noise）
2. **GLSL 全动态**：所有变形在 vertex shader 里，幅度可适当加大（0.04~0.06），因为它是流动的而非固定的
3. **aNorm 采样**：warp 的相位用 `aNorm`（初始球面法线 attribute），不用 `position`（随旋转变化）

```js
// JS 端：每粒子保存初始法线
coreNorm[i*3+0] = nx;
coreNorm[i*3+1] = ny;
coreNorm[i*3+2] = nz;
coreGeo.setAttribute('aNorm', new THREE.BufferAttribute(coreNorm, 3));

// GLSL：用 aNorm 采样，幅度可加大
attribute vec3 aNorm;
float warp =
    sin(aNorm.x * 2.8 + uTime * 0.31) * cos(aNorm.z * 2.3 + uTime * 0.19) * 0.055
  + sin(aNorm.y * 3.5 - uTime * 0.24) * cos(aNorm.x * 2.1 + uTime * 0.28) * 0.040
  + sin(aNorm.z * 5.2 + aNorm.y * 3.8 + uTime * 0.17) * 0.025
  + sin(aNorm.x * 8.1 + aNorm.y * 6.3 + uTime * 0.53) * 0.012
  + sin(aNorm.y * 7.4 - aNorm.z * 6.2 + uTime * 0.41) * 0.010;
vec3 p = position * breathe + dir * (warp + pulse + jitter);
```

**结果**：球面各处粒子此起彼伏，像水面波纹，用户接受（「还可以，没问题了」）。

## 变形量调参经验（v9~v12 踩坑总结）

用户不接受明显可见的球面变形，「形状太奇怪了」是他们对变形量过大最常见的反馈。

**黄金原则：变形让你刚好感觉「好像不那么圆」但说不清在哪变形，不能让轮廓肉眼可见凹凸。**

| 参数 | 效果描述 | 用户反应 |
|------|---------|---------|
| 静态噪声 amp 0.18+随机0.12，warp 0.12 | 球面明显凹凸、形状奇怪 | ❌「形状太奇怪了，返回上一版」 |
| 静态噪声 amp 0.07，warp 0.035 | 轻微变形，仍可见 | ❌「还是太大」 |
| 静态噪声 amp 0.03，warp 0.007~0.003 | 微纹理级别，几乎不可见 | ⏳ 待确认（v12） |
| 无变形（v8） | 光滑正球，两极密赤道稀 | ✅ 用户接受的 baseline |

**实施建议**：
- 从无变形 baseline 开始，幅度每次最多翻倍，小步迭代
- 动态 warp 幅度 > 0.01 就很可能被用户感知为「奇怪」
- 多频叠加（5 个频率）比单频更像有机纹理，不容易在单个方向堆叠变形
- 静态噪声（JS 端预计算）和动态 warp（GLSL）应保持同一量级，别一大一小

```js
// v12 最终 warp（GLSL vertex shader）- 接近用户可接受下限
float warp =
  sin(dir.x*2.8 + t*0.31) * cos(dir.z*2.3 + t*0.19) * 0.007 +
  sin(dir.y*3.5 - t*0.24) * cos(dir.x*2.1 + t*0.28) * 0.005 +
  sin(dir.z*5.2 + dir.y*3.8 + t*0.17)               * 0.004 +
  sin(dir.x*8.1 + t*0.53)                            * 0.003 +
  sin(dir.y*7.4 - dir.z*6.2 + t*0.41)               * 0.003;
// 总最大振幅 ≈ 0.022（不超过球半径的 1.4%）
```
