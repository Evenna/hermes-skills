# 竖版引擎速查（templates/vert，1080×1920，25fps）

来源：2026-11-28 做 Loop / 困惑度两期时通读引擎和脚本后留下的笔记。**整理这份时没有回到源码逐条复核**，和源码对不上时以源码为准，并回来改这份。
用途：写 `shots.js` 前先读这份，缺哪一条再去源码查那一处，不要把 `engine.js`、`engine.css`、`render.js`、`qa.js`、`page.py` 从头读一遍。那次就是反复通读，工具次数用完时一个镜头都没写出来。

## 入口和舞台
- 引擎是确定性的：`__init()`、`__seek(t)`、`__ready()`、`__total`、`__shots`。
- DOM：`.pf` 透视层、`#fw` 前景世界（默认 parent）、`#bw` 人身后的世界（代码里是 `c.B`）、`.plate` / `.cut` 人像底片和抠像。
- 世界原点 = 画面中心 (540,960)。安全区 x ±475，y −700…+760。顶部 196px 有章节标签。
- `stage.html` 只载入 `frames.js / icons.js / engine.js / shots.js`。要加别的数据文件（比如 `hl.js`），在 `stage.html` 和 `player.html` 各加一行 script，或者直接内联进 `shots.js`。

## shot 字段
```
shot({ id, ch, mode, dur, vo, sync, L, K, T, snd, tip, src, D, S, N, A,
       tin, win, k3, kz, nosub, bgc, subB, ws:{x,y,s}, dir, build(c){…} })
```
- mode：TALK / DEPTH / LOW / CARD / PIP / FULL（FULL ≤20%）。
- `tin:'push'|'slide'|'fade'`，0.22s。
- 字幕默认 `bottom:340px`，`subB` 可改。`vo` 以「（」开头时不出字幕。
- `k3 / kz` 是本镜的 3D 强度，标尺 k3 .25 / kz .6。

## ctx API
- `c.add(html, k, parent, {cls, style, center})`、`c.group(k, parent)`、`c.on(fn(t))`
- `c.vid(key, w, h, k, {off, rate, still, filter, parent, cls, style})`：读 `seq/<key>/NNN.jpg`（3 位编号）；帧数登记在 `frames.js` 的 `window.SEQ`
- `c.text(s, size, k, {font, extrude:N, depth:2.2, color, cls, css, parent})`
- `c.chars(s, size, x, y, t0, {mode:'flip'|'z'|'up'|'slam', stagger:.035, dur:.6, out, z, rx, ry, parent})`
- `c.camera(k)`、`c.ill(key, w, k, {parent, bare})`、`c.talk(k, {img, border, top})`
- `c.shake(t0, dur=.35, amp=14)`、`c.flash(t0, a=.7, dur=.22)`、`c.leak(t0, t1, color)`
- `c.kf(t, 词)` 记卡点，`c.sfx(t, 描述)` 记音效

节点轨道键：`x y z rx ry rz s sx sy o blur w clip`，另有 `bob`（配 `seed`，持续浮动）。`clip` 是从右边裁掉的百分比。
轨道值：数字，或 `[[t, v, ease?], …]`，默认缓动 expo。
缓动：`lin / out / expo / in / io / qio / back / snap`。全局可用 `E`、`ev`、`noise(t, seed)`。
文本标记：`*x*` 珊瑚色、`_x_` 高亮块、`~x~` 冷色、`\n` 换行。

CSS 变量：`--bg #0D0E11`、`--fg #F2EDE4`、`--paper #16181D`、`--coral #E5673F`、`--gold #E9B44C`、`--sky #7FB2FF`、`--sage #8FD3B4`、`--dim rgba(242,237,228,.55)`。
字体类：`cn / sf / en(Anton) / mono(JBM)`。
组件类：`pill(.t/.y/.g/.s/.o) card cardn panel phn app ntf stamp line dash dot box hl hlc abg`。

## v6 的窗口常量和小工具
下面这些抄自竖版模板（`templates/vert/`）和 `templates/horiz/shots.v4-reference.js`。`tw` 的函数体这里没记，从模板里拷。
```js
const RF={x:0,y:0,w:1080,h:1920,r:0,z:1,fx:540,fy:960,px:540,py:960};
const RZ={...RF,z:1.22,fx:505,fy:620,px:540,py:700};
const RB={x:0,y:820,w:1080,h:1100,r:0,z:1,fx:540,fy:860,px:540,py:550};
const RC={x:90,y:930,w:900,h:740,r:40,z:1.25,fx:505,fy:600,px:450,py:370};
const RP={x:720,y:250,w:300,h:380,r:30,z:1.6,fx:505,fy:640,px:150,py:190};
// tw(A,B,t0=0,t1=.6,e="qio",ex={dim,co})
const FI=(a,d=.28)=>({o:[[a,0],[a+d,1,"out"]]});
const UP=(a,y,d=60)=>({y:[[a,y+d],[a+.3,y,"out"]],o:[[a,0],[a+.25,1,"out"]]});
const POP=(a,s0=.6)=>({s:[[a,s0],[a+.32,1,"back"]],o:[[a,0],[a+.1,1,"lin"]]});
const SLAM=a=>({s:[[a,1.5],[a+.28,1,"snap"]],o:[[a,0],[a+.05,1,"lin"]]});
```
版式写法：
- TALK：`c.talk(tw(RF,RF))`
- DEPTH：`c.talk(tw(RF,RZ,0,.5,"qio",{dim:[[0,0],[.45,.9]],co:[[0,0],[.3,1]]}))`；大字加到 `c.B`，y −640，SLAM + `c.shake(.65,.3,6)`
- LOW：`c.talk(tw(RF,RB,0,.6))`；上半屏 y −560…−340 放图解

占位人像 `talk/f0.jpg`（亮背景）：头顶 y≈340，眼 y≈880，下巴 y≈1200，脸 x≈250–850。全屏口播时字不要落在 y 340–1250。
`talk/` 里每套口播素材是 `f0.jpg`（占位截图）+ `cut0.png`（抠像）+ `cutl0.png`，所以 `c.talk` 的 `img` 填 0；换第二套就填 1。

## 配套脚本
- `render.js stills`：每镜取 `t0 + min(dur×.72, dur−.35)` 一帧 → `stills/sNN.jpg`。
- `render.js frames PART NP` → `frames/%05d.jpg`（q84）。已存在的帧会跳过，改了镜头先删帧。
- `qa.js`：每镜在 `t0+dur−.4` 查文字出界（left<60、right>1020、top<150、bottom>1770）和重叠。
- `strips.js PART NP`：每镜 4 帧（.12 / .38 / .64 / .9）→ `strips/sNN_k.jpg`。
- `mix.py`：BGM + 按 `c.sfx` 打点 → `audio/mix.wav` + `audio/cue.tsv`。脚本里的 ffmpeg 路径是写死的；系统的在 `/usr/bin/ffmpeg`。
- `page.py`：默认输出到工程里的 `site/`，用 `--out` 改；依赖 `audio/cue.tsv`、`stills/sNN.jpg`、`strips/sNN_0–3.jpg`。
- `check_storyboard.py 分镜.md [--curl]`（在 koubo-script-storyboard 里）：卡标题格式 `### #07｜00:21.4–00:25.0｜3.6s｜DEPTH｜入:push 出:cut`，各项写 `N. **名**：`。报错项：缺项、时间码不连续、语速 >5 字/s。警告项：关键帧 <3、字卡 >12 字、同版式连用、FULL >20%。

## 音效
`new_project.sh` 会把 `assets/audio/` 里的一小套（BGM `m623` + 常用音效 `s1125 s2568 s2182 s1120 s2354 s2303 s2300 s1464 s2299 s2946 s2867 …`）拷进 `audio/raw/`。要更多自己去 mixkit 下，扔进 `audio/raw/` 即可；别用软链接，软链接推到 Pages 会让整站部署失败。
