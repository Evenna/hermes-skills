# folio-v3 Courseware Pattern Reference

Built: June 2026 — for explaining Bruno Simon's folio-2019 to non-coders.  
Live URL: https://evenna.github.io/evans-home/folio-v3/  
Source: `/root/evans-home/folio-v3/`

---

## User Feedback That Shaped This Build

- **folio-v2 rejected**: "需要更小白一些，听课的人可是一点代码都不懂"
- **folio-v3 accepted**: "可以，挺不错的" + requested even more beginner-friendly refinement

Key corrections v2→v3:
1. Removed ALL code blocks (even simple snippets)
2. Replaced every technical description with a life analogy
3. Added animated Canvas 2D diagrams for each abstract concept
4. Changed AI prompts from technical to fully copy-paste-able with context instructions
5. Added "trap cards" with fix prompts, not fix instructions

---

## Chapter Analogy Map

| Concept | Life Analogy Used |
|---------|------------------|
| Three.js (renderer) | 舞台布景师 — 把所有东西摆出来让你看见 |
| Cannon.js (physics) | 物理老师 — 算好车在哪，告诉布景师摆在哪 |
| GSAP (animation) | 导演 — 喊「第3秒，灯光升起来」 |
| Howler.js (audio) | 音效师 — 实时调整每个声音的音量和时机 |
| Vite (dev server) | 舞台监督 — 你改了剧本，立刻通知所有人更新 |
| GLSL (shader) | 灯光师 — 控制每个灯的颜色和亮度 |
| Matcap | 把「一张已经有光影效果的金属球照片」贴到物体上，不需要真实灯 |
| Physics world | 看不见的平行世界，每秒60次把坐标告诉视觉世界 |
| Three systems | 电影拍摄现场：摄影师(Three) + 物理顾问(Cannon) + 导演(GSAP) |

---

## Canvas Diagrams Built

### 1. System Flow (chapter: "它是怎么做的")
- 3 boxes: Cannon.js → Three.js → 浏览器屏幕
- Animated dashed arrows between them
- Labels: 每帧同步位置 / 每帧绘制
- Color per box: orange / blue / green

### 2. Matcap Comparison (chapter: "为什么好看")
- Left: radial-gradient sphere (the Matcap texture)
- Arrow in middle labeled "贴到表面"
- Right: octagonal shape with same radial gradient (the result)
- Caption: "Matcap 贴图 → 3D 物体有光感了"

### 3. Physics Sync Animation (chapter: "车怎么动的")
- Two colored rectangles following the same bouncing sine path
- Orange = 物理车 (leads by ~3 frames)
- Blue = 视觉车 (slightly lags)
- Dashed line connecting them when offset > 2px
- Animated at 60fps with `requestAnimationFrame`

### 4. Isometric Map (chapter: "场景怎么设计")
- 5 colored zone boxes: 起点区(gold) / 作品区(blue) / 技能区(green) / 联系区(purple) / 彩蛋区(pink)
- Road lines between zones (8px stroke, low-opacity)
- Small white dot labeled "🚗 你在这里" at start zone
- Isometric grid background (low-opacity diagonal lines)

---

## AI Prompt Templates (Chapter 8)

Each prompt follows this structure:
```
[Task description]
要求：
- [Specific requirement 1]
- [Specific requirement 2]
- [Testable outcome]
帮我把完整的命令和代码都写出来，我只需要复制粘贴执行。
[OR: 我现在的代码是：[把你当前的代码粘贴在这里]]
```

Prompts cover: Vite setup → keyboard-controlled car → physics engine → Matcap material → proximity trigger popup → engine sound.

The final instruction "我现在的代码是：[粘贴]" is CRITICAL — it teaches the most important Vibe Coding habit: always give AI your current full code, not just a description.

---

## Trap Cards (Chapter 9)

| Trap | Root Cause (plain language) | Fix Prompt Approach |
|------|----------------------------|---------------------|
| 白屏 | 摄像机没对准 or 物体太小 | Ask AI to check camera pos + add AmbientLight |
| 物体分裂 | 物理刚体和Three.js模型初始位置不一致 | Ask AI to verify position.copy + quaternion.copy sync |
| 模型加载不出 | 浏览器不让直接读本地文件 | Ask AI to explain Vite dev server |
| 卡顿低帧率 | geometry在loop里重复创建 or shadow map太慢 | Ask AI to audit animate loop + switch to BasicShadowMap |
| AI越改越乱 | 没给AI看完整的当前代码 | Always paste full current code + say "在这个基础上…" |

**The vs-grid** at the bottom of ch.9 contrasts bad vs. good AI prompts — this pattern is highly effective for beginner learning.

---

## Component CSS Classes (reusable)

| Class | Purpose |
|-------|---------|
| `.analogy` | Analogy card with subtle corner highlight |
| `.step` + `.step-l` + `.step-body` | Numbered step with connecting line |
| `.box.blue/green/orange/gold` | Left-bordered info box, color-coded |
| `.prompt` + `.copy-btn` | Copy-paste AI prompt block |
| `.checklist` + `.ci` | Icon + text checklist items |
| `.hgrid` | 2-column highlight card grid |
| `.vs` | Two-column good/bad comparison grid |
| `.vis` | Canvas visualization wrapper with caption |

---

## Key Deployment Note

No build step — files are pure HTML/JS, pushed directly to `evans-home/folio-v3/` subdirectory. GitHub Pages serves them as-is.

Puppeteer screenshots: use `waitUntil:'domcontentloaded'` + 4s setTimeout, NOT `networkidle2` (the iframe embed causes networkidle2 to timeout at 30s).
