# CSS-3D motion engine（3D、强节奏、大字的口播配套视频）

适用场景：用户要求「3D 效果、节奏感强、大字、丝滑、炫酷、有设计感，素材多」。第一次用在 FDE 第一课样片上（`/root/anim/v3/`，29 镜，107 秒，发布在 evans-home/fde-3d/）。和纸拼贴引擎（`html-paper-collage-engine.md`）是两种风格：拼贴走纸张/米色路线，这一套走深色、电影感、真实透视。

## 架构（纯 DOM + CSS 3D，不需要 WebGL 和 GPU）
- `#stage 1920×1080` 结构：`.persp{perspective:1500px}` 下面是 `.world{left:960;top:540;transform-style:preserve-3d}`，每个节点 `.n` 都是 absolute 定位，并且设 `preserve-3d`。
- 节点的关键帧写成 `{x,y,z,rx,ry,rz,s,sx,sy,o,blur,clip}`，每个属性可以是常量，也可以是 `[[t,v,ease],…]`（ease 可选 expo/out/io/qio/back/snap/in/lin）。`apply()` 拼出 `translate3d … rotateX/Y/Z … scale3d … translate(-50%,-50%)`。
- **相机** = 给 `.world` 加反向 transform：`translateZ(cz) rotateX(-rx) rotateY(-ry) rotateZ(-rz) translate3d(-x,-y,0)`。三层运动叠加：
  - 手持呼吸：用确定性的 sin 噪声，不用 random。
  - 震屏：`c.shake(t,dur,amp)`。
  - 转场：whip 横甩 1100px 加 blur 24；push 沿 z 推；drop 从上落；每段 0.26s，blur 加在 `.persp` 的 filter 上。
- 后期层：漏光（screen 混合的径向渐变）、颗粒（6 张噪声 png，按帧号轮换，overlay 16%）、暗角、闪白，外加 HUD（章节、镜号、时间码，用 mono 字体）。
- 对外接口：`window.__seek(T)`（按需 mount 镜头并作用于 t）、`__ready()`（等图片和字体加载完）、`__shots`（每镜的 t0/dur/vo）。

## 积木（shots.js 里用 `shot({ch,dur,tin,tout,dir,breathe,vo,build(c){…}})` 定义镜头）
- `c.text(s,size,k,{extrude:N,depth})` 做**挤出立体字**：同一段文字叠 N 层，层与层沿 -z 间隔 depth，颜色由暗渐亮，最上面一层是正面。镜头绕着字转（ry 约 ±30°）时能看出厚度，这是 3D 感最强的一招。
- `c.chars(s,size,x,y,t0,{mode})` 逐字入场，mode 有五种：
  - `flip`：rx -95→0，35ms 交错。
  - `z`：从纵深 900px 飞来，同时 blur 从 18 降到 0。
  - `up`：上浮。
  - `slam`：s 从 2.6 到 1，snap 缓动。
  - 默认：ry 翻转。

  字里用 `*x*` 标珊瑚色重音，`_x_` 标反白高亮块，`~x~` 标冷蓝。
- `c.vid(key,w,h,k,{off,rate,still,filter})` 是**用图像序列做的视频面板**（详见下一节）。`bg()` 是放在 z=-400、尺寸 2750×1550 的满屏底，镜头怎么运动都不会露边。
- 可复用的视觉母题：
  - 视频卡排成 2400px 半径的弧形墙，镜头横移。
  - z 向隧道：沿 z 排 5 个门框，镜头推进 2800px。
  - 俯视柱状图：顶面用 z 弹起，侧面用 sy 生长。
  - CSS 立方体（6 个面）。
  - 日历格逐格做 rx 180° 翻面，在 `c.on()` 里按时间切换颜色。
  - 印章从 z700 砸下，每枚配一次震屏。
  - 数字滚动：`c.on(t=>textContent=…)`，挤出字的每一层都要一起改。
- 节奏语法：大多数镜头 3–4.5 秒，用 whip/push 衔接；每隔几镜插一个「刹车镜」（硬切，`breathe:0`，一个巨型字）；重音字用 slam，配震屏加 0.2–0.35 闪白；冷开场 15 秒左右不放口播，用数字砸字。

## 素材：图像序列，不用 `<video>`
`<video>` 在逐帧 seek 时不确定、加载慢。改成用 ffmpeg 预先抽帧，确定性好，还能多进程渲染：
```bash
$FF -ss $s -t 7 -i raw/$k.mp4 -vf "fps=25,scale=1440:-2,eq=contrast=1.04:saturation=0.92" -q:v 5 seq/$k/%03d.jpg
```
用 `xargs -P 16` 并行抽帧。在 frames.js 里写 `window.SEQ={key:帧数}`，镜头内用 `(off+t*rate)*25 % n` 循环取帧。51 条素材抽成 7 秒序列大约占 737M。

素材批量抓取：
- 先 curl `https://mixkit.co/free-stock-video/discover/<tag>/`，用正则 `free-stock-video/([a-z0-9-]+)-(\d+)/` 拿到 slug 和 id（一次查 37 个 tag，每个 tag 约 24 条）。
- 下载地址是 `assets.mixkit.co/videos/<id>/<id>-1080.mp4`，拿不到再退到 `-720`；文件小于 50KB 的算坏文件，丢弃。
- 详情页写成 `https://mixkit.co/free-stock-video/<slug>-<id>/`，分镜表里直接给可点击链接。

## 渲染、QA、编码
- 并行渲染：`render.js full PART NP` 只渲染 `f%NP==PART` 的帧，用 `seq 0 11 | xargs -P 12 -I{} node render.js full {} 12` 起 12 个进程。2685 帧在 32 核上大约几分钟。（终端前台不接受 `&`，所以用 xargs 并行，或者改用 background。）
- 每帧做 seek → `__ready()` → 再 seek → 截图，第二次 seek 是为了让刚加载出来的图片生效。
- `qa.js` 检查文字的**累计 opacity**（沿父链连乘）是否大于等于 0.5，再查 EDGE（安全区 60/110/1860/1020）和 OVERLAP（交叠超过 20px）。有些是故意的：隧道纵深出画、印章内部文字叠在一起，这类直接忽略。
- 用 PIL 算 stills 的平均亮度来抽查有没有死黑镜（这一版范围在 20–72）。
- 编码：`-c:v libx264 -preset slow -crf 21 -maxrate 7M -bufsize 14M`，107 秒成片约 64MB。用 10M 固定码率会到 132MB，超过 GitHub 单文件 100MB 的上限，推不上去。**超过 50MB 会有警告但能推；推 Pages 前先确认文件小于 100MB。**

## 交付页（同时解决「分镜要更详细」）
用 page.py 拼页面：先在 node 里 eval shots.js，取出每镜的 ch/dur/vo/tin、`build.toString()`，再从源码正则提取素材 key，生成表格。每一行包含：
- 镜号、时间码、时长、转场方式。
- 缩略图，点击后 `v.currentTime=t0` 跳到这一镜。
- 口播句。
- 一段手写的画面和动效说明（数组 D，长度要和镜数一致，用 assert 检查）。
- mixkit 素材链接。

页头放成片的 `<video>`，再加「手法 / 配色 / 素材」三段说明。

## 汇报时必须写明
- 还没配音和配乐，时长是按 4.4 字/秒估算的。
- 样片只覆盖稿件主干时，要写出完整稿件对应的时长。
- 没有视觉检查能力时，要说明只做了几何 QA，请用户自己看动效。
- 最后请用户挑出最好和最差的几镜，按最好的标准重做其余镜头。
