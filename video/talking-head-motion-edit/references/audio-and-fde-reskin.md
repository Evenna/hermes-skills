# 音频管线 + 把旧风格换皮成 FDE 暗色

## 1. 音频素材（免费可商用：mixkit）
- 音乐：`https://assets.mixkit.co/music/{id}/{id}.mp3`
- 音效：`https://assets.mixkit.co/active_storage/sfx/{id}/{id}-preview.mp3`（`curl -I` 会 403，直接 GET 下载正常）
- 列表页 `https://mixkit.co/free-stock-music/...` / `free-sound-effects/<cat>/` 返回 200，可抓 id+标题。
- 暗色科技片常用：BGM 623 Deep Urban 4:49（一首铺满 4–5 分钟片，主选）、134 Deep Techno Ambience、162 Minimal Techno、175 Digital Clouds、440 Infinity。
- SFX 对照（描述→id）：swoosh 1464/166/1491；bass hit 2299/2303；impact 772/1143；UI click 2568、typewriter 1125、typing 2531；pop 2358/2354；对/错 2867/2870 vs 946；gear lock 2857/2859/2852；shutter 1133；glitch 2946/1031/2595；sub bass 2300；bell 933、doorbell 333；wood hit 2182；switch 2585；checkbox 1120；bass transition 2296/2295。
- 下载到 `<proj>/audio/raw/m{id}.mp3`、`s{id}.mp3`；页面和 README 记录 id+标题+来源。

## 2. 打点 → 混音
- 引擎 `c.sfx(t, desc)` 记到 `__shots[i].U.sfx`；全局时间 = `__shots[i].t0 + t`。每镜 `snd` 字段写 BGM 段落（起/铺/收/停顿）。
- 混音脚本：puppeteer 读 `__shots` → desc 关键词映射到 s{id}.mp3 → ffmpeg 每个 SFX `adelay=ms|ms,volume` → `amix=inputs=N:normalize=0`；BGM `afade` 入出 + 金句处可 duck。
- 电平：口播 -16 LUFS，BGM -26~-18 dB，SFX ≈ -20 dB；砸字配 bass hit，不要每镜都砸。
- mux：`-c:v copy -c:a aac -b:a 320k -shortest`。player.html 也要挂同一条音轨（`audio.currentTime` 跟随 seek）。
- 没必要做 RMS 能量分析选段，淡入淡出 + 一首长曲铺满够用。

### 实战版（v6 小豆跑通）：`scripts/mix.py`
- 用 numpy 直接叠加（ffmpeg 解码成 f32le 读进来）比 66 路 adelay+amix 简单稳定，几秒出结果；同时写 `audio/cue.tsv`（镜/全局秒/分镜描述/文件），分镜页逐镜音效打点直接读它。
- 先 `node dumpshots.js` 把 `window.__shots` 写成 shots.json，mix/page 都读文件，别每次起 puppeteer。
- BGM 包络：基线 -22dB；各镜 `snd` 里写「全停」的段 → 0，「压低」→ -26~-28，结尾金句 -20；0.35s 卷积平滑 + 1.5s 淡入 + 2.5s 淡出。
- 连续同类音效（开关 ×8、提示音 ×3）按序号 `2**(n/12)` 升半音，听感有递进。非 cut 转场自动在 t0-0.12s 垫一声 swoosh（-22dB）。
- **无口播时别把 mix 归一到 -16 LUFS**（会过响、没给人声留位）：`loudnorm=I=-20:TP=-1.5:LRA=11` 出 mix20.wav 再 mux；页面写明「接真口播后人声 -16 LUFS、BGM 再压 4dB」。
- 编码一步到位：`-framerate 25 -i frames/%05d.jpg -i audio/mix20.wav -c:v libx264 -crf 24 -maxrate 1600k -bufsize 3200k -pix_fmt yuv420p -c:a aac -b:a 320k -shortest -movflags +faststart` → 竖版 4:22 ≈ 35MB。

## 3. 换皮清单（插画版 → FDE 暗色，复用分镜结构）
做法：复制工程（素材 `cp -al` 硬链接省盘），CSS **沿用旧变量名只换取值**（--navy→前景暖白，--cream→底 #0D0E11），减少 shots 改动。然后 grep 修：
- 硬编码深色底 `bgc:"#1B2340"`、`rgba(27,35,64,…)` 阴影/文字、`background:#fff`。
- **彩色底 + `color:var(--navy)`**：换皮后变成亮字压亮底，改 `var(--ink)`（bubble、便签、app 图标 fg、pill）。
- 插画贴纸 `st/*.png` → lucide-static 线性图标（ISC，`npm i lucide-static`）包成 `window.ICN(key,size)` 玻璃块 + 强调色；插画背景 `bg_*` → 抽象线框 `window.ABG(key)`；stage.html 记得引入 icons.js。
- 口播窗口 filter 改暗：`saturate(.86) contrast(1.08)`；加冷暖两团 radial 慢漂移的 `.amb` 氛围层 + 极淡网格；闪白压到极轻。
- 分镜文案里的「番茄红/深蓝/奶油/插画/纸」等词同步改成 FDE 用词。
- 顺便把 FULL 占比降到 ≤20%（v5 曾 46%）。

### 换皮实操要点（v6 踩过）
- engine `c.ill`：`bg_*` → `c.add(window.ABG(key))`（cls abg），其余 → `window.ICN(key, w*.82, opt.bare)`；ICN 签名加第 4 参 `oc`（覆盖 RGB），放在彩色 app 块里的图标传 `"13,14,17"` 用深色描边，否则同色看不见。
- shots 里手写的 `<img src="st/xxx.png" style="height:Npx">` 要 sed 成 `${ICN("xxx",N,true,…)}`；ntf 通知卡的 `st/${ill}.png` 同理——换皮后 `grep -n 'st/' shots*.js` 必须为空。
- 批量换色用一个 python 正则表（rgba(27,35,64→rgba(242,237,228、#fff→var(--paper)、"var(--cream)" 作字色→"var(--fg)"、彩色 `background:${bg}` 块内字色→var(--ink)、phone 默认底 #FBF7EE→#16181D、整屏 navy 遮罩→#000）。
- 新增的 `.amb/.grid` 层要在 `__init` 的 scene innerHTML 里插入，并在 hud 里拿引用，`__seek` 每帧 setProperty --ax/--ay/--bx/--by（sin 慢漂）；闪白 `Math.min(fl,.18)`。
- 无 vision 时 QA：stills 逐张算 mean / 亮像素比 / 暗像素比，暗底风格大多数镜 dark>0.8，个别 mean>130 的是亮卡片满屏镜，抽查即可。
