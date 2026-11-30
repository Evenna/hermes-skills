# Cooking 过场动画 v3：分镜 → 代码（用户定稿方向）+ 云端实测

## 工作流（用户纠正过的顺序）
1. 动画被嫌丑时，**先用 gpt-image-2 生分镜对齐方向，再写代码**（用户原话：「先用 image 把分镜生一生」）。分镜要带「这一帧代码怎么实现」说明，并在参考图里传入原 `pan.png` + 首页截图。
2. 方向经历三轮：v1 写实电影感（否：电磁炉、3D 颠勺代码做不了）→ v2 纯扁平矢量（否：太扁平）→ **v3 原锅 + 柔和半写实（通过）**。以后同类「代码动画」先出折中半写实分镜。
3. 分镜页放 `storyboard/v3/index.html`，发 Discord 2–3 张，问「方向行不行、哪帧要改」。

## 定稿风格 / 禁忌
- 锅 = 页面原 `pan.png`：只做 2D 缩放、轻晃、小椭圆晃圈、下沉上送；**不倾斜成 3D、不翻转**。浅奶油底。
- 只用 transform/opacity（+少量 filter）做 WAAPI 动画；easing 全部缓入缓出；旋转结束把结果写回 `pin.style.transform`（commitRot/commitShift）避免下一轮弹回原位。
- **动画里不写说明文字**（用户：「加了文字就 AI 味太重」）：
  - 不要「01 热锅 / 03 翻炒」步骤名，不要副标题；
  - 撒料不要「撒盐」标签；出锅不要 verdict 提示，星光一闪直接进结果。
- 底部改为**轮播设计思考小句**（参考 Kimi 思考时的小句子），约 2.6s 一句、打乱不重复、上淡出下淡入。要「好玩、有梗」+ 和设计/太空旅馆/炒菜相关，例：「甲方说要五彩斑斓的黑，宇宙说：安排」「在太空里摸鱼，鱼会飘走」「先发散，再收敛，最后加点孜然」「快好了，这次是真的快好了」。现有 60 条在 `cook-show.js` 的 `LINES`。
- 冒烟：模糊白气团，**要多**（每 170–320ms 一团，偶尔双团）；去掉锅上原有 SVG 三道波浪线（`body.cook-mode .pan-steam{display:none}`）。
- 炒出的关键词（卡名）：坐在一团烟雾正中间（`.cs-word::before` 径向白雾底），宋体 + 暖橙 + 下划细线，与锅里卡片黑体区分；左右交替、间隔 2.3s 防重叠。
- 翻炒要丰富：4 种锅动作随机轮换不连续重复（转/抖/颠/晃圈），约 55% 概率追加一次颠锅；颠起的卡放大 + 投影、空中转身、落回小回弹 + 溅光点，位置限制在锅半径 0.26W 内。
- 调料：纯 CSS 小颗粒（盐白方粒、黑胡椒、辣椒碎、香草叶、芝麻），每次随机抓 2–3 种先后从不同方向撒，无文字。
- 进度条按实际耗时节奏：`1-exp(-s/22)` 上限 .94（思考版 ~45s）。

## 验收（无视觉时）
puppeteer 假 `backendCook`（延时 12–16s）→ 在 3/6/8/11/14s 采样：底部文字、`.cs-puff/.cs-word/.cs-sp` 数量、`.pan-steam` display、`.cs-shaker/.cook-verdict` 数量应为 0；结束后 `journal-open` 且残留元素 0、`#stage` translate 清空、无 pageerror。headless 帧率偏低不代表真机，汇报时说明。

## 本机连不上 LLM/workers.dev 时：云端实测 Worker
1. `wrangler kv namespace create SELFTEST` 拿 id。
2. 临时给 index.js 加 `async scheduled(ev, env, ctx){ t=Date.now(); out=await cook(env, cards,[], ''); await env.SELFTEST.put('r'+t, JSON.stringify({secs,out})) }`，wrangler.toml 加 `[[kv_namespaces]]` + `[triggers] crons=["* * * * *"]`，先备份正式版 index.js / wrangler.toml 到 /tmp。
3. deploy → 等 3–5 分钟 → `wrangler kv key list/get --namespace-id ID --remote` 读回耗时和点子标题。（`wrangler tail` 可能 TLS 失败；GraphQL `workersInvocationsAdaptive` 可确认 cron 已执行。）
4. **务必**还原备份 → 重新 deploy → `wrangler kv namespace delete`，避免每分钟烧 DeepSeek 额度。
