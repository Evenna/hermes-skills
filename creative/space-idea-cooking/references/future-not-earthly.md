# 面向未来、反老土（2026-11-28 用户纠正）

## 用户原话要点
「点子太老土了，感觉在地球上也可以用。我们是面向未来的设计，要很有创意。除了能真用，也可以做设计、装置艺术，产品、系统、服务都行。你不是有一套创新流程吗？」
→ 先出产品化（PRODUCT）是为了让点子「一听就懂」，但这样做过头了，结果全是地球上也能用的小改良：慢递、券、信箱、灯。两条规则要同时满足：一听就懂，并且只有在太空里才成立。

## Worker 实现（worker/src/index.js）
- 新增 `FUTURE` 常量，放在 `_sch` 前面，注入两个地方：
  - 规划 system：`THINK + PRODUCT + FUTURE`
  - 展开 system：`REVIEW + PRODUCT + FUTURE`
- 改 PRODUCT 首句，放开载体：产品 / 系统 / 服务 / 空间装置 / 装置艺术 / 表演或仪式 / 新职业 / 身体延伸 / 新材料 / 运营规则或经济制度。
- 例名换成太空专属：「轨道日出闹铃」「飘浮食谱球」「舱壁潮汐墙」。旧例「舱友交换柜」本身就很地球化。
- 规划 JSON 的 seed 里加 `"space_only":"它依赖哪条太空条件，为什么搬到地球就不成立"`。逼模型把理由写出来，比单纯说「要有未来感」更有效。
- 槽位改为：穿戴/身体延伸｜空间装置或装置艺术｜服务/新职业｜仪式/规则/玩法。
- 门槛从「typicality 低」改成「typicality ≤30」。自查第 ① 条：每个 seed 都要过地球测试。

## FUTURE 内容骨架
1. 地球测试：原样搬到地球的酒店或家里还成立的，直接淘汰。点子必须依赖至少一条太空条件。条件清单：
   - 失重：液体成球、东西会飘、没有上下
   - 90 分钟绕一圈，一天 16 次日出
   - 窗外就是地球
   - 闭环回收：水、空气、气味
   - 延迟和稀缺
   - 辐射和真空
   - 三维空间，墙也能当地板
   - 身体变化：体液上移、骨质流失、味觉变钝
2. 禁止当主角的载体：卡、券、信箱、明信片、留言墙、台灯、夜灯、App、屏幕、日记、打卡、积分兑换，以及只是给普通家具改个名、在地球上的东西前面加「太空」二字。
3. 可以用未来技术或材料，但只能用 1 个，并标「待验证」。
4. 4 个点子中至少 1 个走非产品方向：装置艺术、表演、新仪式或新职业。
5. 仍要一听就懂、真有人会用。未来感来自太空条件加上新做法，不是堆科幻词。

## 实测对比（RT_CARDS a 组：低带宽直播 / 失眠第三夜 / 孤独放大 / 婴儿摇篮）
- 改前：轨道慢递站、微晃裹带、哈气隔雾窗、静默券交换所 → 太地球化
- 改后：潮汐裹腿、清醒尘池（磁尘装置艺术）、窗口摇篮师（新职业）、独处体积税（三维气泡 + 用水付费）
- b 组改后：味觉重力贴、零重力炒味球、晨昏线站席拍卖、悬浮日出爆珠

## 本机离线跑 Worker cook()（连不上 workers.dev / DeepSeek 时）
`/tmp/sc/q/run.mjs` 的做法：
- 读 index.js，把 prompts.js 的 import 改成绝对路径，在末尾追加 `export {cook, RT_CARDS}`，写成临时 .mjs 再动态 import。
- env 设置：
  - `LLM_BASE_URL` 指向 Venus 网关（config.yaml 里的 model.base_url）
  - `LLM_MODEL=deepseek-v4-pro-official`
  - `THINK=0`
  - key 从 config.yaml 里提取，写进 /tmp/sc/q/.k，**不打印**。
- 网关慢，一锅 3～4 分钟，必须在脚本开头放大超时：`const _t=AbortSignal.timeout.bind(AbortSignal);AbortSignal.timeout=ms=>_t(ms*6);`，否则会报 "operation was aborted"。
- 前台命令里不能用 `&` 并行跑两组。只能串行跑，每次 `timeout 560`。
- 这只验证 prompt 质量。线上耗时（开思考约 35～45s）要用户实测，或者走 cron+KV。

## 部署前后核对线上源码
- Authorization header 不要直接在命令行里内联，也不要用 python -c 拼接（会被 redact，导致引号断开报 EOF）。
- 用 write_file 写一个小 sh 脚本：`read -r T < /root/.cf_token`，再 `printf` 到 /tmp/sc/.h，curl `.../workers/scripts/space-cook-api/content/v2`，grep 统计 `地球测试|X-SC-Client|function limited|产品化硬要求`，最后 rm .h。
- 部署前也要先拉一次线上源码，确认别人没有在线上改过（看是否还是旧槽位文字）。
