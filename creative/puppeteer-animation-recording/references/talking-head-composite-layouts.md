# 真人口播 × 动画合成版式系统（talking-head composite）

Evenna's reels are **her own talking-head video + motion graphics**. Animation is NOT the whole frame. The user put it this way: "有时候插到我的全屏，然后把我口播的人物放，其他时候就是我的口播，我的人物在那里是大的画面，然后你的动画怎么样去安排到这个周围".
Built in `/root/anim/v4/` (FDE talk, 29 shots, 2:31). It extends the CSS-3D engine (`css-3d-motion-engine.md`).

## User's framing (measure it, don't guess)
- She sits centre-left with headroom above. A bookshelf sits on the right.
- Use rembg `u2net_human_seg` on 2–3 frames to get `cut*.png`. Then alpha row-scan for the head/shoulder bbox. That bbox is the **no-go zone**: text never sits on the face or body.
- Free real estate:
  - The right bookshelf band, x≈1300–1860.
  - The headroom strip.

## Five layouts (rotate them; never run the same one twice in a row)
| Layout | What it is | Plate window preset |
|---|---|---|
| TALK | Full-frame talking head. Side info cards/type in the bookshelf band. | R0 full; RF push-in (z1.12, focus 808,400); RL person shifted to left third (z1.25) |
| DEPTH | Person cutout in front. Big type sits **between background and person** (z order: plate → type → cut). | R0 |
| SPLIT | Animation on the left. Talking head in a rounded window on the right. | RS x1100 y110 720×820 r22 |
| PIP | Full-frame animation, with the talking head in a small corner window. | RP x1500 y96 340×400 r18 |
| FULL | Pure animation, no person. Use it for the cold open, turns and punchlines. | — |

- Rhythm loop: 口播 → 分屏 → 小窗 → 全屏金句.
- PIP shots shrink the animation world to 80–85% and shift it left to make room. Engine prefix: `sh.ws={x,y,s}`.

## Engine additions (on top of v3 engine.js)
- Plate layer and cut layer, each with window params `x/y/w/h/r/z/fx/fy/px/py`.
- `sh.end` gives a tail fade. Burnt subtitles follow the fade.
- `nosub` flag turns subtitles off per shot.
- Global camera-rotation damping `k3=0.25`.

## 3D restraint (user correction)
The user said: "3D效果有点太多了…不需要每一个人都镜头上下转来转去会有点晕，稍微有一点就可以".
- Damp camera rotation to about 25%.
- Keep real spatial moves for only 1–2 signature shots per reel, e.g. "五根柱子" and "确认门".
- Do not orbit or tilt every shot.

## QA
- Run `qa.js` for overlap and edge checks.
- Add `qa2.js`, which checks text vs person bbox, text vs plate window, and text vs subtitle band.
- Flags on `<video>` elements in PIP/FULL shots are expected and can be ignored.

## Placeholder → real footage
- Until she sends the real talking-head video, the plate is a static screenshot. Say so explicitly when delivering.
- Once the real video arrives, DEPTH shots need **per-frame** rembg cutouts.
- Tips to give her for shooting:
  - Keep the same framing.
  - Keep the bookshelf visible.
  - No one walking behind her.
  - Clean hair edge, ideally 4K.
  - Pause half a beat between sentences so layout switches can land there.
