---
name: koubo-motion-edit
description: >
  按分镜把口播做成横屏(1920×1080)或竖屏(1080×1920)动画成片（Skill ②）：上网找真实素材、
  代码动画(确定性 seek 引擎 + puppeteer 逐帧渲染)、卡口播关键词、设计转场、配 BGM + 音效、
  混音出 MP4、出分镜网页 + src。默认 FDE 暗色高级风。
  触发语：「按分镜做成片」「做成横屏/竖屏动画」「像小豆/FDE 那样剪」「配音乐音效」「做口播动画」。
  只给口播稿时按内置分镜流程先出逐镜分镜，再做动画；已有口播稿和分镜则直接做动画。
---

# 口播动画剪辑（Skill ②）

## 环境（一次性，5 分钟）

技能自带全部模板、字体（Anton / Bebas / JBM）、BGM 与常用音效，**不依赖任何本机路径**，整份拷走就能跑。

```bash
bash scripts/setup.sh     # puppeteer（自带 Chrome）+ numpy/Pillow + 检查 ffmpeg（要 libx264，没有就 pip install imageio-ffmpeg）
```

- 依赖：node ≥18、python 3.9+、ffmpeg（带 libx264）。系统 ffmpeg 缺 libx264 时脚本会自动改用 imageio-ffmpeg 自带的那份。
- Chrome 路径由 setup.sh 写进 `.chrome-path`，所有脚本从这里读；要换浏览器就设 `CHROME_PATH`。
- 发布目标写在工程根目录的 `koubo.config.json`（`new_project.sh` 自动生成）：`repo` 填 `用户名/仓库`，`sitePath` 填推上去的子目录名。token 三选一：环境变量 `GITHUB_TOKEN`、`~/.config/koubo/token`、先 `gh auth login`。`repo` 留空就只本地产出、不发布。

## 输入与执行路径

- **只有口播稿** → 读 [内置分镜规范](references/storyboard.md)，按原稿切镜、排时间，使用 [逐镜模板](templates/shot-card.md) 写出完整十一件套，并运行 `scripts/check_storyboard.py` 检查。已有录音时用实际口播卡点。保存分镜后，在同一次制作里进入动画环节。
- **口播稿＋已有分镜** → 直接进入动画环节，沿用现有镜序、画面和卡点。遇到影响制作的缺项时在对应镜头补足。两条路径都必须遵守本文的抖音避让和文字避脸规则。

## ⚠ 当前分工（2026-11 用户定）

> 这一段是作者自己的流水线（谁改稿、谁录、谁合成），**别人用可以直接跳过**：把 `koubo.config.json` 的 `repo` 换成你自己的仓库就够。
流水线：①改稿（Skill ①）→ 她审阅并自己录口播 → 她把**录完的定稿**发回来 → ②我写分镜、做动画（本技能）→ **Codex 拿我的源码和她的口播视频对齐卡点、剪辑、发布** → ③发布包（social-publish-pack，可以由 Codex 跑）。
- 我**看不到口播视频**，时间都是按 4.4 字/秒估出来的。所以本技能的默认交付是「**带卡点标记的动画源码包**」，不是最终成片。混音、真人合成、封面都不归我做。
- 每一镜必须写 `id` 和 `vo`（她定稿的原句），以及 `sync:[{w,t,type,note}]`。type 取 `hard` / `soft` / `pause` / `free`，含义见 `templates/HANDOFF.md`。
- 动画里挂在口播词上的动作，代码行尾都加 `// ⏱ SYNC 词`，同时调用 `c.kf(t,'词')`。
- 交付前跑 `node dumpshots.js && node export_sync.js`，输出要求「有口播但没卡点的镜：0」。产物是 `sync.json`（给机器读）和 `sync.md`（给人看）。工程根目录要带 `HANDOFF.md`（new_project.sh 会自动拷进去）。
- 交付形式：动画源码（不含大素材）放进口播工作台 `/root/koubo-studio/episodes/NN-slug/anim/`（规则见 koubo-script-storyboard 第 5 节第 0 条），只留她定稿的那一版。大素材、mp4 和可播放的 player 页推到 evans-home 的 `<slug>/src/`，再把链接写进 `build.py` 里该期的 extra，重建总览页后推送。附 player 预览页和无口播的预览 mp4（BGM、SFX 可以先带）。跟她说清楚：卡点是估算的，交给 Codex 按 HANDOFF 去对。
- 只有她明确说「你直接出成片」时，才走下面第 5–6 节的完整混音合成。
分镜按上方「输入与执行路径」处理。只有稿子时，先完成并检查分镜，再写动画源码。
已验证成片：横 FDE `/root/anim/v4/`（https://evenna.github.io/evans-home/fde-talk/）；
竖 小豆 `/root/anim/v6/`（https://evenna.github.io/evans-home/xiaodou-fde/xiaodou.mp4，用户评「挺好的」）。
老技能 `talking-head-motion-edit` 是本技能前身，细节 references 仍可查。

## 0. 动手顺序（2026-11-28 的教训）
那次做 Loop / 困惑度两期，整轮都在读引擎、读脚本、辨认素材，工具次数用完时分镜和 `shots.js` 一个字没写，只能跟她说「没做完，没有链接」。按下面的顺序走：
1. 引擎 API 先读 `references/vert-engine-cheatsheet.md`（竖版），不要把 `engine.js`、`engine.css`、`render.js`、`qa.js`、`page.py` 逐个通读。速查表没写到的再去源码查那一处。这份速查表是凭当时的笔记整理的，和源码对不上时以源码为准。
2. 稿子读一次，读完马上落成全片的口播预算表（每句的字数和秒数），不要读完放着。
3. 素材辨认的结论写进 `_src/NOTES.md`（可用 / 不可用 + 理由）。之后只看 NOTES。
4. 预算表做完就开始写分镜，写完一章就写这一章的 `shots.js` 并渲 stills 看一眼。不要等所有素材备齐、所有章节分镜写完才第一次渲染。这一条是那次空转之后定的改法，还没有实际跑过一遍。
5. 一次接两期时，先把第一期做到有预览链接，再开第二期。
6. 汇报进度第一句直说「做完 / 没做完 + 链接」。没做完就说清楚备好了什么、还差什么、下一步先出哪一期。

默认仍然是等她录完再做。她明确说稿子改完就继续做动画时（04、05 两期她这么说过），不等录音直接做：卡点按 4.4 字/秒估，交付时说明由 Codex 按 HANDOFF 对齐。

参考文件：
- `references/vert-engine-cheatsheet.md`：竖版引擎 API、窗口常量、配套脚本的输入输出。
- `references/real-source-material.md`：原文截图加高亮、论文图、官方视频抽段的备料做法，以及拿不到素材时怎么替。

## 1. 建工程
```
bash "<技能目录>/scripts/new_project.sh" "<工程目录>" horiz   # 竖屏用 vert
```
- `templates/horiz/` = v4 引擎（1920×1080，含 shots.js 范例 29 镜）
- `templates/vert/`  = v6 引擎（1080×1920，含 icons.js：lucide 图标 ICN / 氛围背景 ABG、FDE 毛玻璃组件 pill/card/ntf/phone）
- 两套 API 相同：`shot({dur,vo,ch,mode,tin,k3,kz,L,K,T,snd,tip,src, build(c){…}})`；
  `c.vid/c.text/c.chars/c.ill/c.talk/c.camera/c.shake/c.flash/c.leak/c.on/c.kf/c.sfx`；轨道 `[[t,v,ease],…]`。
- 横屏要图标时把 vert/icons.js 拷过来，里面 svg 的 1080×1920 改成 1920×1080。

## 2. 素材（真实素材要多：每章 ≥3 段实拍/真实界面）
1. 视频：`fetch.py`（改 tags）抓 mixkit 分类页 → `dl.py`（改 C 映射）下 720p → `bash ext.sh <key>` 抽 7s@25fps JPG 序列到 `seq/<key>/` → `node -e` 生成 frames.js（`window.SEQ={key:帧数}`）。
2. 图片/截图：Wikimedia Commons API（记许可证）、官网/新闻页用 puppeteer 截图（暗色模式优先）。Pexels/Pixabay 403 别耗。
3. 每条素材记进 `clips.json`：id / 原页链接 / 许可证，分镜页「素材」栏直接引用。
4. 口播：真人视频 → `talk/f0.jpg…`（截图占位）+ `cut0.png` 抠像（DEPTH 用）；真视频到位后按 v4 方式替换。
5. 拿不到的画面 → 自制 UI（暗色后台/日志/卡片），**不画绿色字符雨**。
6. 讲模型、论文、发布这类技术题材：原文页截图加关键句高亮、论文架构图、官网演示视频抽段，做法见 `references/real-source-material.md`。
7. `new_project.sh` 会把 `assets/audio/` 里的一小套 BGM（`m623`）和常用音效拷进 `audio/raw/`；要更多自己去 mixkit 下，扔进 `audio/raw/` 即可。**别用软链接**（软链接会让 Pages 整站部署失败）。

### 技术细节多的片子：三类画面都要有（2026-11-28 用户定）
她的原话：「因为你要讲的一些技术细节会比较多，所以你除了去找很多真实的素材去捡进来以及关键字以外，你还要去专门去多做一点这种3D的动画效果去把这个背后的技术原理给讲清楚，这块也比较重要，你得把这个可能这种微3D的动画去做得好一点，能让人很直观的吧，背后的算法的技术原理搞明白」。
- 三类画面：真实素材、关键字、**微 3D 原理动画**。第三类是重点，不能只靠字卡和截图把原理带过去。
- 写分镜前先列一张「原理动画清单」：稿子里每个机制对应一个动画，写清楚观众看完这一段应该明白什么。例如「同一组层走三遍」「阀门按比例写回」「缓存远处复用、近处滑窗重算」。
- 数字、层数、公式从论文图和官方文档抄，和稿子里核实过的事实一致。
- 「微 3D」她没有给出定义。我的理解是：轻微倾角的层叠、厚度、前后景深、缓推镜头。她以前否过「3D 转太多（晕）」和写实 3D，这两条仍然有效（见禁止项），所以 3D 标尺先不放开。第一次交付时把这个理解说给她听，看她要不要更强。
- 现成做法还没有：这一期的原理动画当时没做出来，也搜过历史会话，没有可复用的。打算用引擎已有的能力搭：`c.group` 当容器，`c.add` 的 `z / rx / ry` 拉开层距和倾角，`c.text` 的 `extrude` 做厚度，`c.camera` 缓推，`c.on` 逐帧驱动。这只是打算，没有跑过。**做成并且她认可之后，把写法补到 `references/` 里，再把这一条改掉。**

## 3. 写镜头（照分镜 11 件套逐项翻译）
- 分镜第 4 项关键帧 → K 轨道；第 5 项卡点 → `c.kf(t,'词')` + 动作；第 9 项 SFX → `c.sfx(t,'描述')`（mix.py 读它打点）。
- 版式（窗口常量直接抄模板）：横 TALK/DEPTH/SPLIT/PIP/FULL；竖 TALK/DEPTH/LOW/PIP/FULL。窗口间用 `tw(A,B,t0,t1,'qio')` 0.6s 过渡 = 最丝滑的转场。
- **开场（2026-11-28 用户定）**：不做片头动画。#01 镜就是人出镜开口（TALK 或 DEPTH），第一帧能看到脸。证据截图在她说到那个词时叠进来（PIP / 人身后），不单独占一镜。真要做纯动画片头，上限 3 秒（25fps 即 75 帧）。她的原话：「冷启动不要太长…最多就3秒或者就直接不做那种动画…直接我人物就出场就开始了」。拿到的分镜如果 #01 是 FULL 纯动画且超过 3 秒，先退回 Skill ① 改，不要照做。
- 转场：cut 为主；`tin:'push'|'slide'|'fade'` 0.22s；同元素跨镜位置不变的 match-cut 最高级。
- 动效标尺：入场 0.25–0.3s out；砸字 SLAM snap + shake 6–8px；闪白 ≤.18；k3 .25 / kz .6（3D 轻）；禁弹跳/旋转入场；每镜至少一个持续运动（缓推、bob、数字滚动），不许静帧 PPT。
- 字：一行 ≤12 字，字号三档；强调色每镜 ≤2 个、红字不配红线；画面元素不压脸（口播窗口外或头顶空墙）。
- 字幕：引擎按标点分块 ≤15 字自动出，不做逐字卡拉OK。

### 抖音实发预览避让（2026-12-01 用户确认，硬性规则）

分镜、动画源码和最终真人合成都要避让用户实发预览里用红框标记的三块区域。以下坐标以 **603 × 1311 的整张预览截图**为基准，原点在左上角，范围包含红框边线。百分比用于在同构预览中缩放。

| 固定 UI | 截图像素范围（x, y） | 预览相对范围（x, y） |
| --- | --- | --- |
| 顶部状态栏与导航 | x 0–603，y 0–163 | x 0–100%，y 0–12.5% |
| 右侧头像与互动栏 | x 498–603，y 476–1115 | x 82.5–100%，y 36.3–85.1% |
| 左下作品与操作区 | x 0–467，y 929–1311 | x 0–77.5%，y 70.8–100% |

- **人脸和重要信息的完整可见范围必须避开三个红框**，包括字幕、标题、关键词、关键数字、图表标签和要读清的原文标注。背景、纹理、装饰等次要元素可以延伸进红框。左侧滚动弹幕可以覆盖画面，无需额外预留。
- **所有视频内文字都要避开人脸**。文字布局跟着人物取景调整，字幕、标题、标签在进退场、放大、镜头推拉和转场时同样不能扫过脸。
- 分镜就标出人脸和关键信息的落点。预览时把三个框叠在模拟的抖音发布视口上，并按素材实际在视口中的裁切、缩放和偏移检查。截图比例与 9:16 成片不同，勿把整张截图的百分比直接套到视频本身。调试框只用于检查。
- 交接动画源码时，在 HANDOFF 里记录这条布局约束。只有占位人物时先按占位检查，换入真人后按实际脸部位置重新检查。

## 4. 自检 → 渲染
```
node qa.js            # 出界 / 文字重叠 / 页面报错，必须 0 条
node render.js stills # 每镜一张 → 肉眼看，用 vision 抽查脸是否被压
for p in 0 1 2 3; do node render.js frames $p 4 & done; wait   # 4 进程并行逐帧
```
QA 必过：0 PAGEERR / 0 REQFAIL；帧数 = 总长×25；黑屏先 `window._errs` 抓首条错误。

抖音版额外验收：在带三块红框的预览里逐镜检查首尾、关键字出现与最大放大、人物移动和转场经过的帧。出现红框挡脸、红框挡重要信息或文字压脸，调整位置、人物取景或运动轨迹，复查通过后再交付。

## 5. 声音（必做，没声音不交）
- `mix.py`：BGM（mixkit 音乐，默认 623）按镜分段自动化（铺 -22 / 压低 -26 / 全停 / 回来，0.35s 平滑、首尾淡）；SFX 按 `c.sfx` 打点映射 MAP（bass hit s2299 / glitch s2946 / ding s2867 / swoosh s1464，非 cut 转场自动加 swoosh）；tanh 软限幅；输出 `audio/mix.wav` + `cue.tsv`。
- 标尺：口播 -16 LUFS，BGM -26~-18 dB，SFX ≈ -20 dB；无口播段整体 -20 LUFS。
- 有真人口播音轨时：口播先 loudnorm 到 -16，再 sidechain 压 BGM。

## 6. 合成 & 交付
```bash
bash render_mp4.sh           # frames/ + audio/mix.wav → koubo.config.json 里的 mp4（自动挑带 libx264 的 ffmpeg）
node strips.js               # 每镜 4 帧条 → strips/
python3 page.py              # 分镜网页 → site/（每镜 4 帧条、字数语速、入/出转场、音效打点可试听）
python3 publish.py           # 打包 site/ → 推到 koubo.config.json 的 <repo>/<sitePath>/
```
- 单文件 ≤50MB（超了把 `videoBitrate` 降到 12M）。
- 交付页含 mp4 + 分镜页 + `src/`（代码、压缩后的实际素材、必须真文件不能是软链接、player.html、README）。`publish.py` 推前会检查软链接，发现就报错退出。
- Pages 首次要在仓库 Settings → Pages 选 `main` / root 开一次，之后每次 push 自动重建（1–3 分钟）。推完 `curl -sI <链接>` 见 200 再交付。
- 用户只要 skill/分析时不部署。汇报第一句「做完了 + 链接」，大白话。完事删 frames/ 省空间。

## 禁止项（用户历史反馈汇总）
- ❌ 绿色数据流、假黑客屏 → 真实后台风：暗色 UI、真字段、毛玻璃、轻 glow
- ❌ PPT 感（居中标题+三卡平铺、静帧）→ 拼贴层叠、跟口播字逐个出、持续运动
- ❌ 3D 转太多（晕）、插画风、写实 3D
- ❌ 同色叠加、强调色 >2、逐字卡拉OK、满屏闪白、强震
- ❌ 元素压脸 / 压身体
- ❌ 无 BGM 无音效交付
- ❌ 没验 200 的素材链接写进页面

## 坑
- 竖屏 engine.js 第 ~202 行 talk 层默认 w/h/fx/fy 是 1080/1920/540/960，横屏模板是 1920/1080/960/540——跨画幅拷代码务必改这里和 engine.css 的 #stage/.world/.grain/.bgfill 尺寸，否则人物错位。
- 删一个元素层要同步删 build/c.on 里的引用，否则每帧 ReferenceError 黑屏。
- render 重跑会跳过已存在帧：改了镜头要先删对应帧。
- **GitHub Pages 构建失败**：真因是 src 里 `fonts`/`fx` 是指向 `../v3/` 的软链接 → Actions 打包 tar 报 `File removed before we read it` → 全站所有新提交都部署不了（别人的页面也 404）。拷 src 一律 `cp -rL`，推前 `find . -type l` 必须为空。查因：`actions/runs` → jobs → logs 搜 `##[error]`。体积也要控：预览 seq 每段抽 30 帧 480×270 q45（49 镜≈14MB），同步改 frames.js。building 常要 5–15 分钟。
- cue.tsv 时间列是 `   1.90s` 格式（右对齐带 s），解析要 `.strip().rstrip('s')`。
- 逐帧渲染很吃磁盘：4 分钟竖版约 6000 帧。开渲前 `df -h / /dev/shm` 看一眼。根盘紧张时把 `frames/` 放到 `/dev/shm`（内存盘，重启会丢，只放能重新生成的东西），一期渲完、编码、删帧，再渲下一期。`/root/anim/` 下的旧工程是她以前片子的源码，不要为了腾空间去删。
- 脚本里已经没有写死的路径了：`page.py` 默认输出 `./site`（`--out` 改），`mix.py` 用 PATH 里的 ffmpeg 或 `FFMPEG` 环境变量，Chrome 从 `.chrome-path` / `CHROME_PATH` 读。发现新的写死项就补进 `references/vert-engine-cheatsheet.md` 并改掉。
- puppeteer 的 Chrome：找不到就重跑 `bash scripts/setup.sh` 重写 `.chrome-path`，或 `CHROME_PATH=/path/to/chrome node render.js stills`。
