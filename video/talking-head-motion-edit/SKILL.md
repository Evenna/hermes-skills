---
name: talking-head-motion-edit
description: 把真人口播视频（talking head）和 motion 动画合成一条片子：口播全屏/分屏/画中画/字在人身后/纯动画五种版式交替，动画只放在人物周围；含 DOM+CSS3D 逐帧渲染引擎、版式 QA、带逐镜分镜表的 GitHub Pages 交付页。用户说「口播视频剪辑/给口播配动画/我有口播要剪」时使用。
---

# 口播 + 动画合成（Talking-head Motion Edit）

用户（Evenna）会经常发口播稿/口播视频来剪。第一版成功案例：FDE 第一课 → https://evenna.github.io/evans-home/fde-talk/
（源目录 `/root/anim/v4/`，本 skill 的 `templates/` 是其拷贝）

## 用户已确认的标准（别再犯）
- **口播是主角**：大部分时间看得到人（全屏或分屏），动画安排在人物「周围」，绝不压脸/身体。
- **3D 要轻**：相机旋转统一阻尼到 25%（引擎 `k3=.25`，纵深 `kz=.6`）。别每镜上下左右转——会晕。只在空间感本身是信息的镜（立柱高低、穿门隧道）放开到 `k3:.35` / `kz:1`。
- 节奏强、大字砸入（snap + 轻震 6–8px，不要强震+闪白满天飞）、丝滑、有设计感、素材多。
- 交付 = GitHub Pages 链接（成片 + 逐镜分镜表），不要发附件。
- **分镜必须详细**（用户反馈过两次「分镜设计需要更加详细」，2–3 条概述不够，七项也只是底线）：每镜七项——版式+人物位置 / 画面分层坐标 / 挂在口播字上的 0.1s 级关键帧 / 素材文件名+原链接 / 字卡字号位置颜色 / 转场+SFX+BGM / 拍摄提示；再加 4 帧关键帧条、字数语速、入出转场、可试听的音效打点表。先写分镜 md 再写 shots.js。详见 `references/storyboard-detail-spec.md`；关键帧条用 `scripts/strips.js`，混音+cue 表用 `scripts/mix.py`。
- 成片先发、分镜页后补时，成片和分镜页要当作一次交付的两半：汇报里写清「分镜页还没好」，下一轮优先补完，别让用户再催。
- 竖版 9:16 项目见 `references/vertical-9x16-variant.md`（含上下文压缩后一次查清进度的做法）。
- 汇报第一句「做完了+链接」，大白话。
- **默认风格 = FDE 暗色高级风**（v4：暗底 #0D0E11 / 暖白 #F2EDE4 / coral #E5673F / cool #7FB2FF / gold #E9B44C，Anton/Bebas/JBM+思源黑，grain+vignette+panel 渐变）。用户否决过 risograph/插画贴纸风（小豆 v5「插画风格太丑…保持你做 FDE 的那种风格」）。除非用户点名，别再自选插画/纸感风。
- **成片必须带 BGM + 音效**（用户原话「把音乐配乐和音效也都给加进去」）。无声成片不算交付；交付页列出音乐/音效来源。音频管线与换皮清单见 `references/audio-and-fde-reskin.md`。

## 五种版式（整片只用这五种，交替循环，不连续两次同一种）
| 版式 | talk 窗口 | 用途 |
|---|---|---|
| TALK 口播全屏+侧边信息 | `R0`/`RF`(推脸)/`RL`(人移左三分) | 信息卡放画面空白区（先分析口播构图：人在哪、头顶/书架哪空） |
| DEPTH 字在人身后 | 全屏 + `dim`压暗背景 + `co:1`抠像层 + 大字 `parent:c.B` | 金句/重音。大字放头顶或人物侧面，被头发挡一点点 |
| SPLIT 分屏 | `RS` 右侧圆角竖窗 720×820 | 讲步骤/图解，左半屏放内容 |
| PIP 画中画 | `RP` 右上 340×400 + 镜头 `ws:{s:.8,x:-170}` 让位 | 信息量大的整屏图解 |
| FULL 纯动画 | 无 | 冷开场 + 转折换气，全片 ≤ 20% |
参考配比（151s 片）：TALK+DEPTH+SPLIT ≈ 55%，PIP ≈ 27%，FULL ≈ 17%。
窗口之间用 `tw(A,B,0,.6)` 0.6s qio 过渡（上一镜结束的窗口 = 下一镜起点，衔接才顺）。

## 流程
1. **拿素材**：口播稿（找 `/root/evans-home/scripts-4min/` 或会话里）+ 口播截图/视频。没有视频先用截图占位，页面写明。
2. **建工程**：`cp -r ~/.hermes/profiles/yiwen/skills/video/talking-head-motion-edit/templates /root/anim/<proj>`；`fonts/ fx/` 从 `/root/anim/v3/` 软链或拷；B-roll 视频按 v3 流程抓 mixkit（fetch.py/dl.py/ext.sh → `seq/<key>/` + frames.js 的 `window.SEQ`）。
3. **口播层 `talk/`**：`f0.jpg…`（1920×1080 底片）+ `cut0.png…`（抠像）。抠像：
   ```
   /root/yiwen/.venv/bin/pip install rembg   # 已装
   from rembg import remove,new_session; s=new_session('u2net_human_seg'); remove(Image.open(f),session=s).save(...)
   ```
   截图非 16:9（如 1920×1620 带 UI）先裁出画面区域再缩到 1920×1080。量出人物脸/身体 bbox（alpha 逐行扫描），据此定 `RF/RL/RS/RP` 的 `fx,fy`（焦点）。
4. **写 shots.js**（看 `templates/shots.example.js`）：每镜 `shot({ch, mode, dur, tin, vo, D:[说明…], build(c){ c.talk(...); ... }})`。时长按 4.4 字/秒 + 0.5s 余量。
   - `c.talk(k,{img, border, top})`：k 是轨道 `{x,y,w,h,r,z,fx,fy,px,py,o,po(底片不透明),co(抠像不透明),dim(背景压暗0–1)}`。
   - 字在人身后：`c.text(..., {..., parent: c.B})`（B 层在底片和抠像之间）。
   - 复用旧动画镜：把旧 shots.js 转成 `lib(...)`（`sed 's/^shot(/lib(/'`）然后 `reuse(i,{mode,dur,ws,talkK,D})`。
   - `nosub:true` 不出字幕；`end:.8` 末尾淡出；`k3/kz` 单镜放开 3D。
5. **QA**：`node render.js stills`（每镜 72% 处一张，ERRS 必须 []）→ `node qa2.js`（WIN=压到小窗，PERSON=压到人，SUB=压字幕）→ `node qa.js`（出界/文字互压）。没有 vision 时还要用亮度统计 + 珊瑚色像素数检查大字到底出没出现。
6. **全帧渲染**：`seq 0 9 | xargs -P 10 -I{} node render.js full {} 10`（≤10 并行；16 并行会 captureScreenshot 超时。render.js 已加 protocolTimeout 和「已存在跳过」，挂了重跑即可补帧）。多路并行写成 `runall.sh`（for 循环 `node render.js frames $i 10 &` + `wait`），用 terminal `background=true, notify_on_complete=true` 跑——前台命令里带 `&` 会被拒。跑完数帧数 = 总时长×25，不够就降到 5 路再跑一遍补齐。2.5 分钟 ≈ 3800 帧 ≈ 5–8 分钟。
7. **编码**：`$FF -y -framerate 25 -i frames/%05d.jpg -c:v libx264 -preset slow -crf 22 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -movflags +faststart out.mp4`（FF 路径见下）。目标 <70MB（GitHub 单文件 100MB 硬上限）。
8. **源码一起上 Pages（用户要求）**：交付页目录下建 `src/`，放入 engine.js/css、shots.js（及 v3lib.js 等依赖）、stage.html、frames.js、render.js、qa、page.py、clips.json+dl.py、`cp -rL fonts fx talk`，只拷本片**实际用到**的 seq（puppeteer 遍历各镜 seek 收集 img src 得到列表），用 ffmpeg 压到 800px 宽 q7（v4 约 107MB 合计）；再放 `player.html`（浏览器实时播放：进度条/空格/`?t=`；脚本必须包在 IIFE 里，否则和 engine 全局变量重名报 `Identifier already declared`）+ README，交付页加「源代码」链接框（page.py 同步改）。发布前 puppeteer 跑 player 查 pageerror/requestfailed 为 0。
9. **发布**：改 `page.py` 里的 out 目录/标题 → `python3 page.py` → `cd /root/evans-home && git add … && git commit && HOME=/root git push origin main` → 等 60s → `curl -s -o /dev/null -w "%{http_code}" "https://evenna.github.io/evans-home/<dir>/?x=$RANDOM"` 三个 200 再汇报。
9. 渲染完删 `frames/`（磁盘常只剩 4–6G）。

## 竖版（1080×1920）
- 参考成品：`/root/anim/v5/` → https://evenna.github.io/evans-home/xiaodou/ （49 镜 4:22，crf24 + maxrate 1600k ≈ 18MB）。**注意：v5 的插画风和无声都被用户否决**，结构/引擎可复用，风格以 v4 FDE 为准，重做版在 `/root/anim/v6/`（换皮+音频，见 `references/audio-and-fde-reskin.md`）。v5 的 FULL 占比 46% 偏高，竖版也要守 ≤20%。
- 版式：TALK / DEPTH / LOW（口播窗下沉，图解放上半屏 y 250–800）/ PIP（右上 300×380 小窗）/ FULL。竖版用 LOW 代替 SPLIT。
- 「分镜要详细」= 每镜都写这些字段：L 景别/版式、K[] 关键帧（镜内秒数）、T 字卡（字号/颜色/位置）、snd 声音、`c.sfx(t,…)` 音效打点、tip 拍摄注意、src 素材来源；引擎会自动记录 U.vid/U.ill，页面据此给每个素材挂链接。表格按章节分组，并加「从这镜实时播放」（`player.html?t=`）。
- qa.js 竖版边界：左 60 / 右 1020 / 上 150 / 下 1770。
- 本地预览：8765 端口可能被占用，改用 `python3 -m http.server <port> --directory <repo>`，先确认 curl 返回 200。

## 坑
- 截图占位时人是静止的——必须在汇报里说清。**真视频接入（待做）**：ffmpeg 抽帧到 `talk/seq/%05d.jpg`，engine 里 `TK.pi.src` 改为按 `T*FPS` 取帧；抠像只对 DEPTH 镜的时间段逐帧跑 rembg（32 核约每帧 0.3–0.5s），或改为「动画层输出透明 PNG，ffmpeg overlay 到真视频」路线。音画同步以口播音轨为准，镜头 dur 用口播实际时间码而不是 4.4 字/秒估算。
- 大字放人物身后时，字的中心别在人脸正后方——会被整个挡住（qa2 查不出，用珊瑚色像素数验证 >0）。
- 底部字幕（`#h_sub`，bottom 58px）会和放在 y>300 的元素打架；qa2 的 SUB 告警对全屏背景视频(VID)可忽略。
- 引擎改动要同步：删层/改 id 后 render loop 里的引用会 ReferenceError 黑屏，`node render.js stills` 看 ERRS。
- 推送 HOME 必须是 /root。

## 路径
- FF=`/root/yiwen/.venv/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2`
- Chrome/puppeteer 路径写死在 render.js/qa*.js 里。
