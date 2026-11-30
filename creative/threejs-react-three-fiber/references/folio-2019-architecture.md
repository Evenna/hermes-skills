# Bruno Simon folio-2019 — Architecture Deep Dive

> Source: https://github.com/Evenna/folio-2019  
> A 3D portfolio where the visitor drives a car through five districts. Classic creative WebGL benchmark.

---

## Tech Stack

| Package | Role |
|---------|------|
| Three.js ^0.164.x | WebGL rendering |
| Cannon.js 0.6 / cannon-es | 3D physics (vehicle dynamics, collisions) |
| GSAP ^3.12 | Timeline animation (reveal, camera) |
| Howler.js ^2.2 | Spatial audio (engine, collision sounds) |
| Vite ^5.2 | Dev server + bundler |
| vite-plugin-glsl ^1.3 | Import `.glsl` shader files natively |
| dat.GUI | Debug panel (enabled via `#debug` URL hash) |

Architecture: **ES Modules + Class-based OOP + custom EventEmitter (namespace support)**

---

## Coordinate System ⚠️

**Z-axis is UP, not Y.** This is the single biggest gotcha.

```js
world.gravity.set(0, 0, -3.25 * 4)  // NOT (0, -9.8, 0)
// RaycastVehicle indexUpAxis: 2     // 2 = Z axis
```

AI assistants (Claude, GPT-4) default to Y-up. When prompting: always say  
**「这个项目用 Z 轴朝上，不是 Y 轴」** explicitly.

---

## Matcap Shading System (Visual Core)

**Zero traditional lights.** The entire scene uses custom `ShaderMaterial` with Matcap (Material Capture) textures.

### GLSL Core

```glsl
// vertex.glsl: pass view-space position and world position
varying vec3 vViewPosition;
varying vec3 vWorldPosition;
void main() {
  vec4 worldPos = modelMatrix * vec4(position, 1.0);
  vWorldPosition = worldPos.xyz;
  vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
  vViewPosition = -mvPos.xyz;
  gl_Position = projectionMatrix * mvPos;
}

// fragment.glsl: sample matcap sphere texture using view-normal UV
vec3 viewDir = normalize(vViewPosition);
vec3 x = normalize(vec3(viewDir.z, 0.0, -viewDir.x));
vec3 y = cross(viewDir, x);
vec2 uv = vec2(dot(x, normal), dot(y, normal)) * 0.495 + 0.5;
vec4 matcapColor = texture2D(matcap, uv);
```

### Reveal Animation (objects rise from ground)

```glsl
// fragment.glsl — discard fragments below reveal plane
if (vWorldPosition.z < uRevealProgress * maxHeight) discard;
```

```js
// JS — GSAP drives uRevealProgress 0→1 over 3 seconds
gsap.fromTo(reveal, { matcapsProgress: 0 }, { matcapsProgress: 1, duration: 3 });
// uRevealProgress is synced to all ShaderMaterial uniforms in onUpdate callback
```

### Indirect Lighting (warm ambient fill)

```glsl
// Blend towards warm orange #d04500 based on world Z height
float indirect = clamp(1.0 - vWorldPosition.z / uIndirectDistanceAmplitude, 0.0, 1.0);
gl_FragColor = vec4(mix(outgoingLight, uIndirectColor, indirect * uIndirectStrength), 1.0);
```

---

## GLB Naming Convention → Auto Material Assignment

Objects.js parses Three.js mesh names from `.glb` files using regex.  
**The name determines the material — no manual assignment needed.**

| Name Pattern | Result |
|---|---|
| `shadeWhite_001` | White Matcap ShaderMaterial |
| `shadeBlue_002` | Blue Matcap ShaderMaterial |
| `pureRed_001` | Pure `MeshBasicMaterial` (no lighting at all) |
| `floor_001` | Creates a fake shadow plane beneath the object |

Regex: `/^shade([a-z]+)_?[0-9]{0,3}?/i` — the captured color name maps to a matcap texture.

**Vibe Coding prompt:** *「遍历 GLB 里所有 mesh，名字以 shade 开头就提取颜色名，用对应的 matcap ShaderMaterial 替换默认材质」*

---

## Fake Shadow System (no Shadow Map)

Performance-friendly shadows without `renderer.shadowMap.enabled`:

```js
// Shadows.js — for each shadowed object:
const z = Math.max(shadow.reference.position.z + shadow.offsetZ, 0);
const sunOffset = this.sun.vector.clone().multiplyScalar(z);
shadow.mesh.position.x = reference.position.x + sunOffset.x;
shadow.mesh.position.y = reference.position.y + sunOffset.y;
// Shadow color: #d04500 (same warm orange as indirect light)
```

Each object has a thin flat plane below it with a `ShadowMaterial`-like shader. Shadow alpha fades in during the reveal animation.

---

## Post-Processing Pipeline

```
RenderPass → HorizontalBlurPass → VerticalBlurPass → GlowsPass
```

### Blur Pass (9-tap separated Gaussian)

```glsl
// blur/fragment.glsl
// Blur is stronger at top/bottom screen edges (cinematic vignette feel)
float blurStrength = 1.0 - sin(vUv.y * M_PI);
gl_FragColor = mix(diffuseColor, blurColor, blurStrength);
```
- Disabled on touch devices (performance).
- Strength: 1.0 (applied separately horizontal then vertical).

### Glows Pass (warm ambient halo)

```glsl
// glows/fragment.glsl
float dist = distance(vUv, uPosition);
float glowStrength = (1.0 - dist / uRadius) * uAlpha;
gl_FragColor = vec4(mix(diffuseColor.rgb, uColor, glowStrength), 1.0);
```
- Color: `#ffcfe0` (pink-orange)
- Position: `(0, 0.25)` — offset above center
- Radius: `0.7`

---

## Physics: RaycastVehicle

```js
// Key parameters (verified working)
world.gravity.set(0, 0, -3.25 * 4); // Z-up!

const vehicle = new CANNON.RaycastVehicle({
  chassisBody,
  indexForwardAxis: 1,
  indexRightAxis: 0,
  indexUpAxis: 2,        // Z-up
});

// Wheel config (per wheel)
vehicle.addWheel({
  radius: 0.38,
  directionLocal: new CANNON.Vec3(0, 0, -1),  // Z-down
  axleLocal:      new CANNON.Vec3(-1, 0, 0),
  suspensionStiffness: 50,
  suspensionRestLength: 0.3,
  frictionSlip: 10,
  dampingRelaxation: 1.8,
  dampingCompression: 4.4,
  maxSuspensionForce: 100000,
  rollInfluence: 0.01,
  maxSuspensionTravel: 0.3,
  customSlidingRotationalSpeed: -30,
  useCustomSlidingRotationalSpeed: true,
});

// Per-frame sync
world.step(1/60);
carMesh.position.copy(chassis.body.position);
carMesh.quaternion.copy(chassis.body.quaternion);
```

**Chassis mass: 40.** Heavier = more stable, less snappy.

---

## Isometric Camera

```js
// Camera.js — OrthographicCamera, not PerspectiveCamera
// Default angle (tilted bird's eye)
camera.angle.set(1.135, -1.45, 1.15);
// Projects section (more top-down)
camera.angle.set(0.38,  -1.4, 1.63);

// Eased follow (0.15 = lag factor — camera slightly "lazy")
targetEased.x += (target.x - targetEased.x) * 0.15;
targetEased.y += (target.y - targetEased.y) * 0.15;
```

---

## Scene Zones

```
Intro (0, 0)
  ↓
Crossroads (0, -30)
  ├── Projects (30, -30)      ← portfolio pieces
  ├── Information (1, -55)    ← resume / contact
  └── Playground (-38, -34)  ← interactive fun zone
```

Each zone is a separate `Section` class loaded via `objects.add(glbPath)`.

---

## Opening Reveal Sequence

```js
// On "Enter" click:

// 1. Matcap materials rise from ground
gsap.fromTo(reveal, { matcapsProgress: 0 }, { matcapsProgress: 1, duration: 3 });

// 2. Fake shadows fade in (delayed 0.5s)
gsap.fromTo(shadows, { alpha: 0 }, { alpha: 0.5, duration: 3, delay: 0.5 });

// 3. Car drops from height (physics takes over at 300ms)
physics.car.chassis.body.position.set(0, 0, 12);  // High up in the air
setTimeout(() => { physics.car.chassis.body.wakeUp(); }, 300);

// 4. Engine sound fades in
gsap.to(sounds.engine, { volume: 0.7, duration: 3 });
```

---

## Application Init Order (strict)

```
1. EventEmitter (custom, namespace support)
2. Time (RAF loop → emits 'tick' each frame)
3. Sizes (viewport → emits 'resize')
4. THREE.Scene + WebGLRenderer
5. Camera (OrthographicCamera) → added to scene
6. EffectComposer (post-processing pipeline)
7. Resources (async loader for GLBs, textures, sounds)
8. World (all game content — waits for Resources 'ready' event)
```

---

## Vibe Coding Prompt Templates

**Project setup:**
```
用 Vite 创建 vanilla JS 项目，安装 three、cannon-es、gsap、howler，
配置 vite-plugin-glsl 支持 .glsl 文件导入。
```

**Matcap material:**
```
写一个 Three.js ShaderMaterial，实现 Matcap 采样：
顶点 shader 传 vViewPosition（视空间位置）和 vWorldPosition，
片元 shader 根据法线和视角推算 UV，采样 matcap 球形纹理。
加一个 uRevealProgress uniform（0→1），当片元的 worldPosition.z 低于
uRevealProgress * maxHeight 时 discard（物体从地面升起效果）。
```

**Physics car:**
```
用 cannon-es 建立物理世界，注意 Z 轴朝上（gravity.set(0,0,-13)），
用 RaycastVehicle 创建小车，indexUpAxis=2，
四个轮子 suspensionStiffness=50, frictionSlip=10,
每帧 world.step(1/60) 后把 chassis.body.position/quaternion 同步给 Three.js mesh。
```

---

## Easter Eggs

- `#debug` → enables dat.GUI panel with live parameter sliders
- `#cybertruck` → replaces car with Cybertruck model
