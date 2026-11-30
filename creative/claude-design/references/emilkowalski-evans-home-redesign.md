# evans-home 重设计决策记录

## 背景
用户说首页"太丑了，需要时尚精致特别艺术感设计感"。

## 设计方向选择

放弃纯等宽终端风 → 四个备选方向：
- A. 大字冲击流 — 超大衬线字占满屏幕
- B. 电影字幕流 — 黑屏+细小白字居中，极度克制
- C. 噪声粒子场 — 实时噪声粒子背景
- D. 印刷版式感 — 报纸/档案袋排版

**实际采用：C + B 的交叉**——噪声粒子画布作为底层，衬线大字+斜体作为文字层。

## 参考来源
- Cartier Watches & Wonders 2026 (Awwwards SOTD, Immersive Garden 制作)
- Refik Anadol Studio (refikanadol.com) — 数据可视化作为主视觉
- Emil Kowalski 设计哲学 (emilkowal.ski)

## 字体系统
- **衬线**：EB Garamond — 自我介绍、金句、斜体强调
- **无衬线**：Space Grotesk — 状态栏、标签、功能文字（300/400/500 weight）
- **等宽**：JetBrains Mono — 数据流行、系统日志

## 配色方案
```
--bg:         #07080a  (更深，非 #060a0f)
--bg2:        #0c0d10
--bg3:        #111318
--text:       #e8e6e0  (暖白，非冷白)
--gold:       #c8a96e  (暗金主色，替换原 cyan)
--cyan:       #6ab8a0  (暗青辅色，降饱和度)
--amber:      #b8823a
```

## 核心交互改进
1. **3D 粒子系统** — Three.js WebGL，600个粒子球形分布，AdditiveBlending，暗青+暗金+白三色，双轴慢旋转+呼吸缩放
2. **上下渐隐遮罩** — 80px 渐变，数据流边缘自然消失
3. **Evans 发言区** — 从底部渐起，带金色圆形徽章「E」，背景半透明渐变
4. **预览面板** — 衬线大标题 + 等宽细节，分隔线代替边框

## 序曲光点 → 头像呼吸光晕
用户发参考图（类似聊天头像+光晕的 meme 图）要求改：SVG 简约头像（两同心圆 + E 字母 + 肩线弧线），
外圈圆环 3.5s 呼吸脉动（opacity 0.15→0.55），头像微缩放（0.95→1.05）。

## 3D 粒子系统技术细节
```js
// Three.js import map (CDN)
<script type="importmap">
{ "imports": { "three": "https://unpkg.com/three@0.160.0/build/three.module.js" } }
</script>

// 粒子配置
PARTICLE_COUNT = 600
球形分布半径 14-22
PerspectiveCamera(60, w/h, 0.1, 1000), z=30
双轴旋转: y += delta*0.04, x += delta*0.02
呼吸缩放: 1 + sin(t*0.6)*0.04

// 粒子纹理：程序化 Canvas 径向渐变
const gradient = ctx.createRadialGradient(16,16,0, 16,16,16);
gradient.addColorStop(0, 'rgba(255,255,255,1)');
gradient.addColorStop(0.15, 'rgba(255,255,255,0.8)');
gradient.addColorStop(0.4, 'rgba(255,255,255,0.2)');
gradient.addColorStop(1, 'rgba(255,255,255,0)');

// 材质
PointsMaterial({ size:0.25, map:spriteTexture, vertexColors:true,
  blending:AdditiveBlending, depthWrite:false, transparent:true, opacity:0.7 })
```

## 重要原则
- 禁用红色（全程）
- 不用花哨特效，每帧有目的
- 等宽字体仅用于数据/系统内容，不用作主展示字体
- 金句用衬线斜体，营造"档案记录"感而非"命令行输出"感
- 序曲光点升级为头像呼吸光晕（有温度的人格感，不是冷冰冰的系统指示灯）
- 背景粒子从 2D canvas 升级为 Three.js 3D 球形粒子场（有景深、有空间感）

## 工作流程教训
- **用户说"太丑了"时，不要 tweak CSS** — 直接去找 Awwwards SOTD、奢侈品品牌官网等顶级参考，然后重做整个视觉语言
- **给用户参考时，先列方案对比**，不要只给一个方案。用 A/B/C/D 选项让用户选方向
- **粒子/动效不是装饰**：从 Refik Anadol、Cartier 等参考中学到的——粒子是"数据在呼吸"的隐喻，不是背景 wallpaper
- **字体混排 = 高级感**：衬线(标题) + 无衬线(功能) + 等宽(数据) 三套系统，比单一等宽字体有层次