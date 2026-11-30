---
name: threejs-react-three-fiber
description: "Three.js + React Three Fiber 3D scenes: geometry, materials, lighting, animation, shaders. Also covers Canvas 2D sci-fi/archive HUD visual-language work (Evenna / Evans-home dark interactive pages)."
tags: [threejs, r3f, react-three-fiber, 3d, webgl, animation, shader, drei, frontend]
---

# Three.js + React Three Fiber (R3F)

React Three Fiber 是 Three.js 的 React 渲染器，用 JSX 写 3D 场景。

## Install

```bash
npm install three @react-three/fiber @react-three/drei
npm install -D @types/three
```

## 基础场景结构

```tsx
import { Canvas } from '@react-three/fiber'
import { OrbitControls, Environment } from '@react-three/drei'

function App() {
  return (
    <Canvas
      camera={{ position: [0, 2, 5], fov: 60 }}
      shadows
      dpr={[1, 2]}
    >
      <ambientLight intensity={0.5} />
      <directionalLight castShadow position={[5, 5, 5]} intensity={1} />
      <mesh castShadow receiveShadow>
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial color="hotpink" roughness={0.3} metalness={0.1} />
      </mesh>
      <OrbitControls />
      <Environment preset="city" />
    </Canvas>
  )
}
```

## useFrame（逐帧动画）

```tsx
import { useFrame, useRef } from '@react-three/fiber'
import type { Mesh } from 'three'

function RotatingBox() {
  const meshRef = useRef<Mesh>(null)

  useFrame((state, delta) => {
    if (!meshRef.current) return
    meshRef.current.rotation.x += delta
    meshRef.current.rotation.y += delta * 0.5
    // state.clock.elapsedTime 获取总时间
  })

  return (
    <mesh ref={meshRef}>
      <boxGeometry />
      <meshStandardMaterial color="orange" />
    </mesh>
  )
}
```

## 加载 GLTF 模型

```tsx
import { useGLTF } from '@react-three/drei'

function Model({ src }: { src: string }) {
  const { scene } = useGLTF(src)
  return <primitive object={scene} />
}

// 预加载（避免跳帧）
useGLTF.preload('/models/my-model.glb')
```

## 常用 Drei 组件速查

```tsx
import {
  OrbitControls,      // 轨道控制器
  OrthographicCamera, // 正交相机
  PerspectiveCamera,  // 透视相机
  Environment,        // HDR 环境光
  ContactShadows,     // 接触阴影
  MeshTransmissionMaterial, // 玻璃/折射材质
  Text,               // 3D 文字
  Html,               // 3D 中嵌入 DOM
  Edges,              // 线框边缘
  Stage,              // 一键好看的舞台布光
  Float,              // 浮动效果
  Sparkles,           // 粒子闪光
  useTexture,         // 加载贴图
} from '@react-three/drei'
```

## 自定义 Shader（GLSL）

```tsx
import * as THREE from 'three'

function ShaderMesh() {
  const materialRef = useRef<THREE.ShaderMaterial>(null)

  useFrame(({ clock }) => {
    if (materialRef.current)
      materialRef.current.uniforms.uTime.value = clock.elapsedTime
  })

  return (
    <mesh>
      <planeGeometry args={[2, 2, 32, 32]} />
      <shaderMaterial
        ref={materialRef}
        uniforms={{ uTime: { value: 0 } }}
        vertexShader={`
          uniform float uTime;
          varying vec2 vUv;
          void main() {
            vUv = uv;
            vec3 pos = position;
            pos.z += sin(pos.x * 3.0 + uTime) * 0.2;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
          }
        `}
        fragmentShader={`
          varying vec2 vUv;
          void main() {
            gl_FragColor = vec4(vUv, 1.0, 1.0);
          }
        `}
      />
    </mesh>
  )
}
```

## 后处理效果（@react-three/postprocessing）

```bash
npm install @react-three/postprocessing
```

```tsx
import { EffectComposer, Bloom, ChromaticAberration, Vignette } from '@react-three/postprocessing'

<EffectComposer>
  <Bloom luminanceThreshold={0.9} intensity={1.5} />
  <ChromaticAberration offset={[0.002, 0.002]} />
  <Vignette eskil={false} offset={0.1} darkness={0.8} />
</EffectComposer>
```

## 性能优化

```tsx
// 实例化渲染（大量相同物体）
import { Instances, Instance } from '@react-three/drei'

<Instances limit={1000}>
  <boxGeometry />
  <meshStandardMaterial />
  {positions.map((pos, i) => (
    <Instance key={i} position={pos} />
  ))}
</Instances>

// 按需渲染（静态场景省电）
<Canvas frameloop="demand">  {/* 只在需要时渲染 */}
```

## CDN 与部署：国内用户必读

**所有外链 CDN 在中国大陆均有被墙风险**，包括 unpkg.com、Google Fonts。任何一个外链失败都可能导致 ES Module 页面完全白屏（无 console 报错，静默失败）。

**黄金规则：面向国内用户的静态站，所有依赖全部本地化。**

### Three.js 本地化

⚠️ **`three.module.js` 有隐藏的同级依赖 `three.core.js`**：现代 three.js 的 `three.module.js` 内部用相对路径 `import './three.core.js'`（或 `import { ... } from './three.core.js'`）。如果只复制 `three.module.js` 而不复制 `three.core.js`，运行时会 404，导致整个模块静默失败（全黑/白屏，console 无明显报错）。**必须同时复制两个文件到同一目录。**

```bash
# 两个文件必须一起复制：
cp /root/screen3/node_modules/three/build/three.module.js /your-project/vendor/
cp /root/screen3/node_modules/three/build/three.core.js   /your-project/vendor/
# three.module.js ~649KB, three.core.js ~1.4MB
```

**推荐：用直接相对路径导入，不用 importmap**（importmap 在某些浏览器或动态 import 场景下有兼容性问题）：
```js
// 推荐 ✅
import * as THREE from './vendor/three.module.js'
// 避免 ⚠️（需要 importmap，对动态 import 不友好）
import * as THREE from 'three'
```

如果用 importmap，也要确保 `three.core.js` 在同目录：
```html
<script type="importmap">
  { "imports": { "three": "./vendor/three.module.js" } }
</script>
```

本地 three.js 可从已有项目复制：`/root/screen3/node_modules/three/build/`（两个文件都在这里）

### 字体本地化（Google Fonts 被墙）
Google Fonts (`fonts.googleapis.com`) 在国内被墙。即使字体 CSS 只是装饰性的，它的 `<link rel="preconnect">` 在某些浏览器里会**延迟/阻塞** ES Module 的执行，导致白屏。

正确做法：用 curl 下载 woff2 字体文件到 `vendor/fonts/`，生成本地 `fonts.css`：
```bash
# 获取 Google Fonts CSS（带 User-Agent 获取 woff2 版本）
curl -sA "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  "https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=swap" \
  | grep "src: url" | grep -oP 'https://[^)]+' | xargs -I{} curl -sO {}
```
然后把 `fonts.googleapis.com` 的 `<link>` 替换为本地 CSS：
```html
<link rel="stylesheet" href="vendor/fonts.css" />
```

### CDN 优先级
1. **最可靠**：本地 vendor/ 打包（three.js + 字体全部本地）
2. **备选**：jsDelivr（`cdn.jsdelivr.net`），国内相对可达，但仍有不稳定风险
3. **避免**：`unpkg.com`、`skypack.dev`、`fonts.googleapis.com`（任何 Google 域名）

## 白屏调试路径（ES Module + GitHub Pages）

当用户说"打不开 / 全黑 / 白屏"时，按此顺序诊断：

```
1. 确认页面结构是否加载
   → browser_console: document.readyState + canvas/stage 元素是否存在

2. 确认 JS 模块是否执行
   → 检查 window.__暴露的全局变量 是否 defined（undefined = 模块未执行）
   → 检查 canvas.width/height 是否还是默认值 300×150（未执行的标志）

3. 动态 import 试探错误信息
   → import('./main.js?v=99').catch(e => console.error(e.message))
   → "Failed to fetch dynamically imported module" = 模块加载失败（可能有外链依赖失败）

4. 逐项检查外链
   → fetch('./vendor/three.module.js').then(r=>console.log(r.status))
   → fetch('./vendor/three.core.js').then(r=>console.log('core:', r.status))  // ⚠️ 必查！three.module.js 内部依赖它
   → 检查 <link> 里有没有 googleapis.com、unpkg.com 等国内被墙域名

5. 验证文件版本（排除浏览器缓存）
   → fetch('/main.js?nocache='+Date.now()).then(r=>r.text()).then(t=>console.log('len:'+t.length, 'spark:'+t.includes('float spark')))
   → console 里的旧报错可能是缓存日志，不代表当前代码
```

**最常见根因（国内用户）**：Google Fonts 外链（`fonts.googleapis.com`）导致 ES Module 静默失败。症状：canvas 存在但 width=300，无任何 JS 错误输出。修复：去掉所有 Google 域名的 `<link>`，字体改为本地 woff2。

参见「CDN 与部署：国内用户必读」章节。

## Pitfalls

- `useFrame` 里不要 setState，直接 mutate ref（否则每帧重渲染）
- 模型加载用 `Suspense` 包裹，否则报错
- `Canvas` 默认充满父容器，父容器需要有明确高度
- 阴影需要光源、投影物体、接受阴影物体三者都开启 `castShadow`/`receiveShadow`
- 正交相机（OrthographicCamera）的 zoom 不是 fov，数值越大越近
- drei 的 `Html` 组件在 Canvas 外不工作
- **`three.core.js` 缺失陷阱**：`three.module.js` 内部 `import './three.core.js'`。只复制 `three.module.js` 会在运行时 404，整个 ES Module 树静默失败——页面全黑、canvas.width=300、无明显 JS 报错。**永远同时复制两个文件。**
- **GLSL 保留字陷阱**: `active` 是 WebGL GLSL 保留字，声明 `float active = ...` 会导致 `Vertex shader is not compiled` + `Illegal use of reserved word`。改用 `spark`、`weight`、`value` 等替代名。其他常见 GLSL 保留字：`input`、`output`、`filter`、`patch`、`sample`、`subroutine`。
- **HTTP 服务器缓存陷阱**：本地 `python3 -m http.server` 不会热更新，修改文件后必须重启服务（或用带版本参数的 URL）才能加载新文件。
- **GitHub Pages + 浏览器双重缓存陷阱**：push 后用户刷新页面不一定加载新版本。必须同时做两件事：① 在 `index.html` 里给 `main.js` 加版本参数（`main.js?v=N`，每次 push 递增 N）；② 告诉用户按 **Ctrl+Shift+R**（Win/Linux）或 **Cmd+Shift+R**（Mac）强制清缓存刷新。否则用户可能一直看到旧版本并误报"没变化"。
- **GLSL warp 用 `position` 采样时，起伏会随粒子旋转固定在粒子上（"一直突出"）**：Three.js 的 GLSL `position` attribute 是粒子在模型空间的坐标，随旋转矩阵一起变换。用 `position` 或 `normalize(position)` 作为波纹相位，等于把波纹绑定在每颗粒子身上，旋转时跟着转，视觉上就是某个位置永远突出。正确做法：在 JS 里为每颗粒子保存初始球面法线 `aNorm`（生成时的 `[nx, ny, nz]`，不含旋转），作为独立的 `BufferAttribute` 传入 shader，warp 用 `aNorm` 采样。这样波纹相位是固定的初始方向，不随旋转漂移，各处粒子随时间各自起伏，实现「不同位置起起伏伏」效果。
- **静态 JS 噪声 = 永久变形，无法实现"动态起伏"**：在 JS 端用 Math.sin/cos 预计算 noise 并烘入 position，球体就被永久固定成那个不规则形状——GLSL warp 无论怎么动，用户看到的只是固定凸起在时间上闪烁，而不是流动。要做到"不同位置各自起起伏伏"，必须三步全做：① JS 端输出完美正球（r = CORE_R，不加任何 noise）；② 所有变形放在 GLSL vertex shader 里用 uTime 驱动；③ 用 aNorm（初始法线 attribute）而非 position 采样（避免旋转绑定问题）。三者缺一不可。
- **粒子球 speak/intensity 直接驱动 uniform 会产生突变感**：每次说话时 `avatarState.intensity` 跳到 1，直接传给 GLSL 粒子 uniform，粒子会瞬间膨胀再快速消退，显得「突然」不自然。正确做法：用低通滤波平滑，让 `spkSmooth` 每帧以固定速率（`dt * 2.5`）逼近目标值，同时降低 intensity 衰减速率（0.78→0.35），产生柔和的「呼吸感」：
  ```js
  avatarState.intensity = Math.max(0, avatarState.intensity - dt * 0.35); // 慢衰减
  avatarState.spkSmooth = avatarState.spkSmooth || 0;
  avatarState.spkSmooth += (avatarState.intensity - avatarState.spkSmooth) * Math.min(1, dt * 2.5);
  const spk = avatarState.spkSmooth; // 用平滑值驱动 uniform，不用原始 intensity
  ```
- **粒子球面变形幅度超过 ~1% 半径就会被用户感知为「形状奇怪」**：添加有机感变形时，动态 warp 幅度 > 0.01 就容易引发用户「形状太奇怪了，返回上一版」的反馈。安全做法：从无变形 baseline 开始，每次调参幅度翻倍测试；多频叠加（5个频率）比单频更自然；静态 JS 噪声和动态 GLSL warp 保持同量级。参数起点：max warp ≈ 0.007，max static noise ≈ 0.03。参见 `references/evenna-particle-sphere-preferences.md` 中「变形量调参经验」章节。
- **GitHub Pages CDN 同样缓存 `index.html` 本身（新增陷阱）**：不只是 JS 文件，`index.html` 也会被 CDN 强缓存（max-age≈600s）。把 index.html 里的 script 改成新文件名、提交推送后，curl 可能仍然返回旧版本——CDN 节点在 serve 旧的 index.html。诊断：先 `curl -s https://raw.githubusercontent.com/Evenna/evans-home/main/index.html | grep script` 确认仓库里是最新的；再从两个不同 IP 节点拉取 `curl --resolve "域名:443:185.199.108.153" ...` 判断哪个节点旧了。解法：等 CDN 超时（约 10 分钟）或再次改动 index.html 强迫 CDN miss。**不要在 CDN 超时前就告诉用户"已更新"。**
- **`?v=N` 只破浏览器缓存，不破 GitHub Pages CDN 缓存**：如果用户多次反馈"没变化"且确认已强制刷新，说明 GitHub Pages 的 CDN 层在缓存旧文件。`?v=N` 查询参数对 Pages CDN 无效。**真正解法：改文件名本身**（如 `main.js` → `main.v8.js`），文件名变化强制 CDN 拉取新内容。步骤：`cp main.js main.v8.js`，`index.html` 改为 `<script src="main.v8.js">`，提交推送。验证：`curl -s -o /dev/null -w "%{http_code}" https://你的站/main.v8.js` 确认 200 后才告诉用户刷新。

## Evans 首页 HUD UI 设计规范

Evans 的 HUD（data overlay）有强烈的用户偏好，历次改版都反映同一个方向：

### 颜色：单色白，不要多色

**用户反馈**（原话）：「做UI不要出现那么多不一样的颜色，我们的主色就用白色就可以了，高级一点，简约一点」

- **唯一颜色：白色**，所有元素只用 `rgba(255,255,255,0.xx)` 调透明度来区分层次
- **禁止**：cyan/teal、gold/amber、blue、green 等多色并存
- 背景保持纯黑 `#07080c`，白色元素在其上极简呈现
- 纹理和层次感通过透明度梯度实现（标签 0.28 → 数值 0.80 → 边框 0.14 → 底线 0.08）

```css
/* ✅ 正确：单色白透明度梯度 */
.hud-label  { color: rgba(255,255,255,0.28); }
.hud-value  { color: rgba(255,255,255,0.80); }
.hud-border { border: 0.5px solid rgba(255,255,255,0.14); }

/* ❌ 错误：多色HUD */
.hud-label  { color: rgba(106,184,160,0.55); }  /* cyan */
.hud-value  { color: rgba(200,169,110,0.7);  }  /* gold */
```

### 布局：参考图优先，浮动卡片 > 固定侧栏

参考图显示的是**浮动数据卡散布在球周围**（不是固定的左右侧栏）：
- 卡片位置：左上 / 左下 / 右上 / 右下，`position: fixed` 配合百分比 top/left/right/bottom
- 卡片样式：白色细边框 `0.5px`，极低透明度背景 `rgba(255,255,255,0.03)`，内角 bracket（`::before / ::after` 伪元素）
- 四角 bracket：全局页面角落（`#hud-corners` 容器内的4个 `.hud-corner` 元素）

### 参考图解读工作流

当用户发来参考图说「帮我模仿这个样式」时：
1. **优先用 `delegate_task` + vision toolset** 分析参考图关键特征（不要靠记忆猜）
2. 分析结果核对：颜色几种？主色是什么？卡片位置？有无固定侧栏？
3. **在开始写代码前，用1-2句话概括理解**（如「我理解参考图是：深色背景+白色粒子球+浮动小数据卡+四角bracket，主色白色」），如果理解有误用户可以即时纠正
4. 第一次没做对（用了多色、放了固定侧栏）时，**全部重做，不要在旧版上微调**

### HUD 卡片精确定位（浮动在球周围）

4张浮动卡片的 `fixed` 定位参考（基于球体居中、视口约 1920×1080）：

```css
#hud-card-1 { top: 18%;  left: 5%;  }   /* 左上 */
#hud-card-2 { top: 55%;  left: 4%;  }   /* 左下 */
#hud-card-3 { top: 15%;  right: 5%; }   /* 右上 */
#hud-card-4 { top: 60%;  right: 4%; }   /* 右下 */
```

卡片内角装饰用 `::before / ::after` 伪元素（白色 L 形 bracket，3×8px）：
```css
.hud-card::before,
.hud-card::after {
  content: '';
  position: absolute;
  width: 8px;
  height: 8px;
  border-color: rgba(255,255,255,0.35);
  border-style: solid;
}
.hud-card::before { top: 4px; left: 4px;  border-width: 1px 0 0 1px; }
.hud-card::after  { top: 4px; right: 4px; border-width: 1px 1px 0 0; }
```

四角全局 bracket（`#hud-corners`）同理，只是定位为 `fixed inset:0`，子元素绝对定位到各角：
```css
.hud-corner.tl { top: 20px; left: 20px; }
.hud-corner.tr { top: 20px; right: 20px; }
.hud-corner.bl { bottom: 20px; left: 20px; }
.hud-corner.br { bottom: 20px; right: 20px; }
```

## Evans 首页 UI 文案风格规范

Evans（evans-home）序曲文字的用户明确偏好：

- **无标点**：所有台词去掉句号、逗号等标点符号。「我是 Evans」不是「我是 Evans。」
- **居中对齐**：所有 `.intro-line` 加 `text-align: center`，`#typewriter` 用 flex center
- **足够亮**：serif 行颜色 `rgba(240,238,232,0.96)`，serif-em `rgba(210,208,200,0.85)`，system `rgba(160,180,170,0.65)`。不用 CSS 变量（变量定义的颜色偏暗偏灰，用户反馈「看不清」）
- **文字居中时 `position: absolute` 的坑**：`.intro-line` 用了 `position: absolute`，`text-align: center` 本身无法居中整行；需要父容器 `display: flex; justify-content: center`，子元素不设 `left/right`，让 flex 自然居中

## 多层粒子能量球设计（蓝白青风格）

高质量能量球/粒子球的4层结构（AdditiveBlending叠加，无需后处理 bloom 插件）：

| 层 | 粒子数 | 作用 | 纹理 |
|---|---|---|---|
| 核心粒子球 | 4000~8000 | 球面（紧贴，少毛刺），两极亮白/赤道深蓝 | 64px 硬高斯 |
| 光晕球 | 600~800 | 大软点叠加仅极点区域，模拟 bloom | 128px 软渐变 |
| 极点火花 | 400~600 | 仅从上下两极±25°射出，周期闪现 | 64px 硬高斯 |
| 地面粒子云 | 55000 | 远场漂浮，冷蓝/蓝灰双色 | 64px 硬高斯 |

- **粒子太多会让稀疏/密集的分布规律视觉上完全消失**。核心层超过 12000 颗，两极密集效果就会被遮盖，看起来像均匀球。推荐 4000~8000 颗让疏密对比可见。
- **极端分布导致「不自然」**：pow=0.22 让赤道几乎完全空洞，用户觉得「不自然」。自然过渡用 pow≈0.45，配合赤道最低透明度 vA≥0.3，中间有粒子但比极点少。
- **粒子球「只横着转」看起来机械**：单 y 轴旋转 + 正弦 x 摆动（`rotation.x = 0.03*sin(t)`）在循环中很快暴露规律感。用 y/x 双轴持续累积 + z 轴双频叠加正弦，三层旋转速度各不同，才有生命感。见「多轴旋转」章节。

关键 shader 参数：
- 核心颜色：`mix(vec3(0.08,0.48,0.92), vec3(0.85,0.95,1.00), pow(inner, 0.55))`（深蓝→亮白）
- 极点额外增亮：`mix(vCol, vec3(0.95,0.98,1.00), pow(aLat, 1.5) * 0.55)`（极点白热）
- 火花闪现：`float spark = smoothstep(0.0,0.12,cycle) * (1.0 - smoothstep(0.55,1.0,cycle))`（注意不能用 `active`）
- 背景色：`#07080c`（深夜蓝，配冷色粒子）
- 各层独立旋转速度，火花层比核心层稍快（增加动感）

参见 `/root/evans-home/main.js` 的 `initAvatar()` 函数获取完整实现。  
用户审美偏好细节（调参历史、用户原话、最终接受参数）：`references/evenna-particle-sphere-preferences.md`  
Canvas 2D 数据流过渡动画（Matrix 风格全屏字符雨 + 代码片段 + 十六进制块）：`references/canvas2d-datastream-animation.md`  
Bruno Simon folio-2019 全架构拆解（Matcap 系统、Z-up 坐标系、命名规则、假阴影、Cannon.js RaycastVehicle、后处理管线、开场序列、Vibe Coding 提示词模板）：`references/folio-2019-architecture.md`

## Puppeteer 截图 Three.js / iframe 页面

**`waitUntil:'networkidle2'` 会在含 iframe 的页面超时（30s）**：如果页面左侧嵌了一个 `<iframe src="https://bruno-simon.com/">`，`networkidle2` 会等待 iframe 完全加载，导致超时。

```js
// ❌ 超时（iframe embed 页面）
await page.goto(url, { waitUntil:'networkidle2', timeout:30000 });

// ✅ 正确做法：domcontentloaded + 固定 setTimeout 等渲染
await page.goto(url, { waitUntil:'domcontentloaded', timeout:60000 });
await new Promise(r => setTimeout(r, 4000));  // 等 JS 渲染 + canvas 绘制
await page.screenshot({ path: 'ss.png' });
```

同样适用于任何有外链 iframe 或慢速 WebGL canvas 的页面。

### 粒子球面分布控制：两极密 vs 赤道密

球面均匀撒点的标准写法（`m = 2*rand-1; cosP = m`）产生均匀分布。通过对 `m` 取幂可以控制密度向两极或赤道偏移：

```js
const m = 2 * Math.random() - 1;   // 均匀 [-1, 1]

// ⚠️ 直觉陷阱：pow 大小与密集方向的关系和直觉相反！
//
// 两极密集、赤道稀疏（经线汇聚感）：
// pow < 1 → abs(m)^0.22 把小值（赤道附近的 m≈0）往 ±1 拉 → 极点堆积
const cosP = Math.sign(m) * Math.pow(Math.abs(m), 0.22);
// pow(0.5, 0.22) ≈ 0.86 → 50%的粒子集中在极点20°范围内

// 赤道密集、两极稀疏（星环/行星带感）：
// pow > 1 → abs(m)^2.2 把值往 0（赤道）压缩 → 赤道堆积
const cosP = Math.sign(m) * Math.pow(Math.abs(m), 2.2);

// 完全均匀（默认）：
const cosP = m;

const sinP = Math.sqrt(Math.max(0, 1 - cosP * cosP));
```

**指数调参经验（已验证）**：
- `pow = 0.22`：强两极密集，赤道非常稀疏，上下极点白亮、中间腰带几乎透明
- `pow = 0.3`：中等两极密集，过渡自然
- `pow = 0.55`：轻微两极密集（接近均匀）
- `pow = 1.0`：完全均匀
- `pow = 2.2`：轻微赤道密集（注意：pow>1 是赤道密，不是极点密！）

**粒子数量**：数量太多（>12000）会遮盖分布规律，疏密对比不明显。要让极点密/赤道稀的分布视觉可见，建议核心球 4000~8000 颗。

配合颜色：两极密集时，把 `aLat`（极点接近度，`Math.abs(cosP)`）作为白色权重，极点更亮；同时用 `vA = 0.05 + pow(aLat, 0.5) * 1.10` 让赤道粒子几乎透明，极点自然亮，形成渐变过渡。

#### Rejection Sampling：更精确的密度控制

`pow` 是全局偏移，有时需要更精确地控制特定纬度带。用 rejection sampling 可以对任意区间做独立概率控制：

```js
// 赤道密集、极点稀疏（参考图风格）— rejection 方案
for (let i = 0; i < N_CORE; i++) {
  const u    = 2 * Math.random() - 1;
  const cosP = u;                          // 均匀基础（不用 pow）
  const latFactor = Math.abs(cosP);        // 0=赤道  1=极点

  // 极点区域分阶段跳过
  if (latFactor > 0.72 && Math.random() < 0.65) { i--; continue; }
  if (latFactor > 0.90 && Math.random() < 0.90) { i--; continue; }
  // 结果：赤道密集，极点渐稀，顶端几乎空
  // ...
}

// 中心（赤道）疏、极点密 — rejection 方案
for (let i = 0; i < N_CORE; i++) {
  const cosP    = Math.sign(u) * Math.pow(Math.abs(u), 0.45); // 先偏极点
  const latFactor = Math.abs(cosP);
  // 额外稀疏赤道附近
  if (latFactor < 0.25 && Math.random() < 0.55) { i--; continue; }
  // ...
}
```

**注意 `i--; continue` 模式**：rejection sampling 通过「退还循环计数器」实现——跳过不符合分布的粒子，重新采样，直到凑够 N 个。这保证最终粒子总数恰好为 N，而非近似。

#### 自然聚簇感（不均匀密度扰动）

均匀分布的球面即使加了赤道/极点密度偏移，仍然看起来「太均匀、太规整」（用户原话）。要制造自然的「有疏有密」感，在 rejection 阶段叠加一个球面密度扰动函数：

```js
// 在纬度 rejection 之后，额外用 sin/cos 扰动球面密度
// clump 值高的区域接受更多粒子，低的区域接受更少
const clump = 0.5 + 0.5 * Math.sin(theta * 3.7 + cosP * 5.1);
if (Math.random() > 0.3 + clump * 0.7) { i--; continue; }
// 效果：球面上自然形成带状疏密簇，像星系臂或大气云团纹理
```

参数说明：
- `theta * 3.7`：经度方向3~4个密集/稀疏交替波段（频率可调）
- `cosP * 5.1`：纬度方向叠加5个波段，两者交叉产生2D扰动
- `0.3 + clump * 0.7`：接受概率区间 [0.3, 1.0]，最稀疏处仍保留30%密度（不会完全空洞）
- 频率可以换成任意互质数对（如 `3.7, 5.1` 或 `4.3, 6.7`）产生不同纹理

这个 rejection 扰动应放在纬度 rejection（极点/赤道稀疏）**之后**，这样先确保全局密度分布正确，再叠加局部聚簇。

**已验证完整示例（赤道密集 + 不均匀聚簇，v24 效果）**：
```js
for (let i = 0; i < N_CORE; i++) {
  const theta = Math.random() * Math.PI * 2;
  const u     = 2 * Math.random() - 1;
  const cosP  = u;                              // 基础均匀分布
  const sinP  = Math.sqrt(Math.max(0, 1 - cosP * cosP));
  const latFactor = Math.abs(cosP);             // 0=赤道 1=极点

  // Step1: 纬度 rejection — 极点稀疏
  if (latFactor > 0.72 && Math.random() < 0.65) { i--; continue; }
  if (latFactor > 0.90 && Math.random() < 0.90) { i--; continue; }

  // Step2: 球面密度扰动 — 制造自然聚簇感，避免「太均匀太规整」
  const clump = 0.5 + 0.5 * Math.sin(theta * 3.7 + cosP * 5.1);
  if (Math.random() > 0.3 + clump * 0.7) { i--; continue; }

  // Step3: 生成坐标
  const nx = sinP * Math.cos(theta);
  const ny = cosP;
  const nz = sinP * Math.sin(theta);
  corePos[i*3]   = nx * CORE_R;
  corePos[i*3+1] = ny * CORE_R;
  corePos[i*3+2] = nz * CORE_R;
  coreNorm[i*3]  = nx; coreNorm[i*3+1] = ny; coreNorm[i*3+2] = nz;  // aNorm attribute
  coreSz[i]  = 0.012 + Math.random() * 0.009;
  corePhase[i] = Math.random() * Math.PI * 2;
  coreLat[i]   = latFactor;
}
```

用户感知到「太均匀」是真实的审美问题，不是参数微调能解决的——**必须加聚簇扰动**。单纯调 pow 或 rejection 阈值只能改变密度梯度，不能制造不规则纹理。

### 地面/沙丘粒子层 可见度调参

地面粒子（远场粒子云）容易因透明度过低而「消失」，也容易因透明度过高而抢走焦点。参考调参区间：

```glsl
// 太暗（容易看不清）：
float twinkle = 0.48 + 0.52 * sin(uTime * 1.1 + aPhase * 9.0);
vA = 0.25 + twinkle * 0.28;  // 约 0.25~0.53，几乎不可见

// 适中偏暗（背景感，推荐）：
float twinkle = 0.55 + 0.45 * sin(uTime * 1.1 + aPhase * 9.0);
vA = 0.28 + twinkle * 0.18;  // 约 0.28~0.46，有存在感但不抢戏

// 足够亮（前景感）：
vA = 0.55 + twinkle * 0.40;  // 约 0.55~0.95，明显可见
```

颜色对应档位（深蓝黑背景下）：
```glsl
// 暗档（背景/沙丘）：
vCol = mix(vec3(0.18, 0.26, 0.42), vec3(0.28, 0.50, 0.80), isCool);
// 中档：
vCol = mix(vec3(0.30, 0.42, 0.65), vec3(0.45, 0.72, 1.00), isCool);
```

### 粒子纹理：硬边圆点 vs 软模糊点

纹理的 stop 分布决定粒子是清晰圆点还是柔和光晕：

```js
// ① 极硬边圆点（no-blur，用户明确要求「硬边清晰圆点」时的首选）：
// 核心 82% 完全不透明，0.82→0.83 一刀切断，几乎零羽化
const ptTex = makeTex(32, [[0,1],[0.82,1],[0.83,0],[1,0]]);
// 效果：每颗粒子是一个干净的实心圆点，边缘无渐变，颗粒感极强

// ② 适度硬边圆点（有细微羽化，视觉上略柔和）：
const ptTex = makeTex(32, [[0,1],[0.55,1],[0.75,0.6],[0.90,0.1],[1,0]]);
// 中心 55% 不透明 → 清晰实心圆点，边缘有窄羽化带

// ③ 软模糊光晕点（叠加出 glow 感）：
const ptTex = makeTex(64, [[0,1],[0.04,0.98],[0.15,0.55],[0.38,0.08],[1,0]]);
// 从中心迅速衰减 → 每颗粒子是一个柔和光斑，粒子感弱
```

选择原则：
- **用户说「模糊」「有光晕」「看不出一颗颗的」「blur」** → 切换到方案 ①（极硬边）
- **用户说「太锐利」「颗粒感太强」** → 用方案 ②（适度羽化）
- **想要「能量球/glow 感」** → 用方案 ③

三者都用 AdditiveBlending。方案 ① 叠加后有最明显的颗粒感，方案 ③ 叠加后最柔和。

⚠️ **重要**：如果修改了 stop 值但用户仍反馈「没变化」，说明 GitHub Pages CDN 缓存了旧 JS 文件。解法：把 JS 文件改名（如 `main.v22.js` → `main.v23.js`），同步修改 `index.html` 的引用，推送后用 curl 确认新文件 200 再告诉用户刷新。参见「GitHub Pages CDN 双重缓存」pitfall。

⚠️ **光晕层是极点模糊的真正元凶**：即使核心粒子层已改为硬边纹理（stop 82% 截断），用户仍看到上下极点「模糊」，原因几乎一定是独立的「光晕层」（N_HAL，大尺寸软渐变点，专门集中在极点区域）。这一层不是对核心粒子的修饰，而是一个独立的 `THREE.Points` 对象，使用 `makeTex(64, [[0,0.7],[0.3,0.3],[0.6,0.05],[1,0]])` 之类的软纹理。**诊断步骤**：搜索代码里 `N_HAL`、`halTex`、`halPts`；如果存在，这就是模糊来源。**修复**：直接删除整个光晕层的初始化和 `scene.add(halPts)` 调用。不要试图把光晕纹理改成硬边——极点区域大量软点叠加，改纹理仍然不干净；删除这个层才是干净解法。

⚠️ **删除 Three.js 粒子层后必须同步清理 render loop 里的所有引用**：删除一个层（如光晕层）时，除了删除初始化代码和 `scene.add(halPts)`，还必须搜索并删除 render loop（`requestAnimationFrame` 回调）中所有对该层 uniforms 和 rotation 的更新。遗漏任何一处都会导致 `ReferenceError: halUni is not defined`（或类似变量），该错误在 rAF 回调里，**每帧触发一次**，产生成百上千条相同错误洗屏、整个动画完全崩溃、页面黑屏。
- 删光晕层后必须一并删除：`halUni.uTime.value = t`、`halUni.uSpeak.value = spk`、`halPts.rotation.y = ...`、`halPts.rotation.x = ...`、`halPts.rotation.z = ...`
- **删除前必须两步走**：① `search_files(pattern="halUni|halPts|halMat|halGeo|halTex|N_HAL")` 确认所有引用归零；② 确认归零后再 push——不能依赖「我好像都删了」的感觉，漏一处 = 黑屏。
- **诊断已部署黑屏时的高效路径**：不要在 browser_console 翻百条 exception 滚屏。改用：
  ```js
  // 步骤1：注入错误拦截器（先在 browser_console 里执行）
  window._errs=[]; window.addEventListener('error', e=>window._errs.push(e.message+'@line'+e.lineno), true); 'ok'
  // 步骤2：等 2~3 秒（让 rAF 错误积累几帧）
  // 步骤3：取第一条错误（最有诊断价值的那条）
  window._errs[0]
  // 结果格式：'halUni is not defined@line353' → 直接定位到文件行号
  ```
  这比直接读 console.log 滚屏快 10 倍，尤其是每帧都抛同一个 ReferenceError 的情况。

⚠️ **`index.html` 本身也被 GitHub Pages CDN 缓存，单独 touch/newline bump 不够**：当 CDN 返回旧版 index.html（通过 `curl -sI` 看 `last-modified` 仍是旧时间戳），即使仓库里已是新版，也说明 CDN 节点缓存未过期。解法：用 `echo "" >> index.html && git add index.html && git commit -m "bump CDN" && git push` 触发一次新内容提交。如果 last-modified 还是不更新，等待约 10 分钟（max-age=600）让 CDN 自然过期，期间不要告诉用户「已更新」。验证命令：`curl -s https://raw.githubusercontent.com/Evenna/evans-home/main/index.html | grep script` 确认仓库里最新版本，再用 `curl -sI https://域名/ | grep last-modified` 确认 CDN 已同步后才通知用户刷新。

### 多轴旋转让球体更有生命感

单纯 y 轴旋转显得机械。三轴组合：y/x 持续累积、z 轴做正弦摆动，且各层（core/halo/spark）旋转速度不同，视觉上球体像在随机漂移：

```js
// 每帧 tick 里：
corePts.rotation.y += dt * (0.032 + spk * 0.08);
corePts.rotation.x += dt * (0.018 + spk * 0.04);
corePts.rotation.z  = 0.12 * Math.sin(t * 0.09) + 0.06 * Math.sin(t * 0.23);

// 光晕层与核心层旋转不同步，产生错位感
halPts.rotation.y   = corePts.rotation.y * 0.78;
halPts.rotation.x   = corePts.rotation.x * 0.65;
halPts.rotation.z   = corePts.rotation.z * 0.70;

// 火花层再快一点，相位也不同
spkPts.rotation.y  += dt * (0.048 + spk * 0.10);
spkPts.rotation.x  += dt * 0.022;
spkPts.rotation.z   = 0.09 * Math.sin(t * 0.13 + 1.2);
```

### 有机感：持续震动呼吸 + 体积分布

纯球壳分布（所有粒子贴在 r=R 表面）轮廓太规整。用户反馈「还是好整齐，持续带一种震动的呼吸感，不要太圆」时，改用体积分布 + 逐粒子独立振动：

**体积分布（volumetric）**：让粒子填充球体内部而非只贴表面，轮廓自然凹凸不规则：
```js
// radial ∈ [0.60, 1.0]：外层密（push pow 0.45），内核稀
const radial = 0.60 + 0.40 * Math.pow(Math.random(), 0.45);
// 再叠加角度噪声 ±22% 让轮廓凸起凹陷
const nx = x * 2.8, ny = y * 3.4, nz = z * 2.6;
const bump = Math.sin(nx*3.7 + ny*2.9)*Math.cos(nz*3.1)*0.22
           + Math.sin(nx*7.3 - nz*5.8 + ny*4.2)*0.10
           + Math.sin(ny*11.1 + nz*8.3)*0.05;
const r = CORE_R * radial * (1.0 + bump);
```

**逐粒子独立振动（per-particle vibration via shader attributes）**：每颗粒子有自己的频率/振幅/方向，整体看起来像有生命在颤抖：
```js
// CPU 端：为每颗粒子随机化振动参数（BufferAttribute）
aFreq[i]  = 0.8 + Math.random() * 2.0;     // 振动频率 0.8~2.8 Hz
aAmp[i]   = 0.03 + Math.random() * 0.15;   // 振幅 3%~18% of radius
aDirX[i]  = (Math.random()-0.5)*2;         // 随机方向（单位向量近似）
aDirY[i]  = (Math.random()-0.5)*2;
aDirZ[i]  = (Math.random()-0.5)*2;
aPhase[i] = Math.random();                 // 相位偏移

// GLSL vertex shader：
// float vibrate = sin(uTime * aFreq + aPhase * 6.28) * aAmp;
// vec3 jiggle = vec3(aDirX, aDirY, aDirZ) * vibrate;
// vec3 wPos = (modelMatrix * vec4(position + jiggle, 1.0)).xyz;
```

**双频有机呼吸**（不是简单的 sin）：
```glsl
float breathe = 1.0 + sin(uTime * 0.18) * 0.04 + sin(uTime * 0.41) * 0.02;
// 两个低频叠加，周期互质 → 看起来不规律
```

**透明度绑定振动能量**（粒子振动剧烈时更亮）：
```glsl
float energy = sin(uTime * aFreq + aPhase * 6.28);  // -1 ~ 1
vA = (0.30 + aLat*0.50 + energy*aAmp*1.5) * twinkle * (1.0 + uSpeak*0.35);
```

### 粒子球自然过渡：赤道不空但稍稀

极端 pow=0.22 让赤道完全空洞，用户通常觉得「不自然」。**自然过渡推荐 pow≈0.45**：

```js
// pow=0.45：两极比赤道多一些，但赤道不会空——自然过渡
const cosP = Math.sign(u) * Math.pow(Math.abs(u), 0.45);

// 配合透明度：赤道不消失，极点更亮
// vA = 0.35 + aLat * 0.55  →  赤道最低0.35，极点最高0.90
float twinkle = 0.88 + 0.12 * sin(uTime * 0.6 + aPhase * 11.0);
vA = (0.35 + aLat * 0.55) * twinkle * (1.0 + uSpeak * 0.35);
```

对比（已验证）：
- `pow=0.22` + `vA=0.05+pow(aLat,0.5)*1.1`：赤道完全空，用户反馈「不自然」
- `pow=0.45` + `vA=0.35+aLat*0.55`：中间有粒子，渐变自然，用户接受

---

## References (support files)

Session-specific detail and absorbed sub-skills live in `references/`:

- **`evenna-particle-sphere-preferences.md`** — Evenna's verified particle-sphere
  tuning (pole/equator distribution, twinkle, speak-reactive amplitude).
- **`folio-2019-architecture.md`** — folio-2019 scene/page architecture notes.
- **`canvas2d-datastream-animation.md`** — Canvas 2D datastream animation pattern.
- **`canvas2d-scifi-ui.md`** — *(absorbed from `canvas2d-scifi-ui`)* Canvas 2D
  sci-fi HUD / archive UI: black bg, wireframe panels, stacked 3D cards, dot
  arrays, fold-tab labels. For Evans-home and similar dark-terminal interactive
  pages. Trigger: user asks for a sci-fi / terminal / archive UI, sends
  reference HTML with wireframe panels, or the Evans-home archive room needs
  updating.
- **`canvas2d-scifi-archive-panel.md`** — *(absorbed from `canvas2d-scifi-ui`)*
  exact reference-HTML spec for the 3D archive panel (grid, panel layout,
  connection lines, dot arrays, Evans adaptation notes).
