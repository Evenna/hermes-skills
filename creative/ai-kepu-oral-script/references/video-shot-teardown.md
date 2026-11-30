# 拆一条参考视频的「画面层」：镜头、文字、真人占比

用途：用户说「这个视频节奏/剪辑特别好，帮我照它调我的稿子」时，先**量出来**再给建议。
只量音频（语速、停顿、句长）是不够的——真正的节奏差往往在画面层。
2026-11-26 用这套流程拆了 Cleo Abram 一条 11 分钟片（245 个镜头），结论见
`benchmark-video-teardown.md` 第 7 节。

配套脚本：`scripts/shot_teardown.py`（切点检测 + 抽帧 + OCR 覆盖率 + 人脸占比，一次跑完）。

## 1. 拿到本地 1080p 文件

```bash
# 先试原站；YouTube 挡机器人时找 B 站搬运的 BV 号
yt-dlp -f "bv*[height<=1080]" -o /tmp/yt/<name>.mp4 "https://www.bilibili.com/video/BVxxxx"
ffprobe -v error -show_entries format=duration,size \
        -show_entries stream=width,height,r_frame_rate -of default=nw=1 /tmp/yt/<name>.mp4
```

- **只用画面，不用音轨**：搬运版音轨常是中文配音或另一个剪辑版本。语速/句长/停顿统计另取原声
  （播客 feed、官方字幕），否则两套数据打架。
- 时长对不上就说明练的不是同一条片，先停下来核对。

## 2. 镜头切点

```bash
python3 scripts/shot_teardown.py /tmp/yt/<name>.mp4 -o /tmp/yt/out --fps-sample 1
```

原理：`ffmpeg -filter:v "select='gt(scene,THR)',showinfo"` 打时间码，阈值 0.3 起；
口播+字幕的片子 0.25–0.35 稳，访谈类长镜头多的用 0.2（漏检比误检更贵）。
输出：

- `shots.csv`：序号 / 起 / 止 / 时长
- 汇总：镜头数、平均与**中位**镜长、镜头/分钟、<1 秒占比、最长 5 个镜头
- 分章节统计：把章节点（YouTube 章节或自己听出来的）喂进去，能看出哪一章最密

判读标准：**中位镜长 <1.5 秒、每分钟 >20 刀、<1 秒镜头占 30% 以上** = 强节奏型；达不到就是访谈型，
别拿它的密度当目标去要求一个口播号。

## 3. 真人占比（这条最关键）

```bash
python3 scripts/shot_teardown.py ... --face
```

用 OpenCV Haar 正脸级联按 1 fps 抽帧打点，"有真人正脸"的帧数 ÷ 总帧数 ≈ 真人出镜时长占比。
不是精确值（侧脸、远景会漏），但足够回答"她是不是大部分时间不在画面里"这个问题。

实测参考：Cleo **35%**；常见知识区口播号 **85–95%**。
**这个数字比任何剪辑技巧都更能解释"为什么她的节奏好"**——真人少，画面才有地方切。

## 4. 屏幕文字

```bash
python3 scripts/shot_teardown.py ... --ocr
```

tesseract TSV 逐帧取词框，算：有文字的画面占比、文字框高度中位数（换算成 1080p 字号）、
位置分布（上/中/下）。她现在这版片子：字卡几乎全是**居中或左下、无边框、单一字重**，
字号换算到 1080p 后正文 ≥64px、强调 ≥110px——写分镜表时按这个给字号。

## 5. 坑

- **opencv 5.x 没有 `cv2.CascadeClassifier`**（已移除）。人脸检测要 `pip install "opencv-python-headless==4.10.*"`。
  如果环境里已是 5.x 且不方便降级，跳过 `--face`，人工抽 20 帧肉眼判断占比，也能用。
- **离线环境 faster-whisper 不能按 `refs/…` 拉模型**，要指向本地 snapshot 目录直接给路径。
- 别用 `select='gt(scene,...)'` 的输出直接当帧号，`showinfo` 里是 pts 时间，不是帧序。
- 拆帧别一次性抽出全部帧（245 镜 × 每镜多帧会爆盘），每镜 1 帧 + 关键 5 处多帧即可。
- 结论要区分「实测」和「推断」。第一次交付时把推断当实测讲，用户后面发现画面其实能拿到，是很掉分的。

## 6. 交付

拆完不要直接把一大堆数字丢给用户。按这个顺序讲：
1. 一句话结论（她的节奏来自**真人占比**，不是剪得快）
2. 三条能直接改的参数（字数/画面数/真人占比）
3. 完整数据放网页报告（GitHub Pages），聊天里只给链接 + 要点
