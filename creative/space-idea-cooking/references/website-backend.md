# 接入 space-cook 网站：后端 + 前端改动

线上地址：https://evenna.github.io/space-cook/ ，仓库为 Evenna/space-cook（main 分支走 Pages）。

## 架构

```
GitHub Pages 前端 ──fetch──> cloudflared 隧道 ──> /root/space-cook/backend/server.py :8010 ──> Venus 网关上的 DeepSeek
```

### server.py
- 纯 stdlib，ThreadingHTTPServer。
- 跑的是 output-format.md 里的两段 prompt（发散 → 收敛），和 cook.py 是同一套逻辑。

### 接口
- `POST /api/cook`
  - 请求：`{cards:[{id,text}], remix_ops, seed}`
  - 立即返回：`{job}`
- `GET /api/cook/<job>`
  - 返回：`{status: running|done|error, result}`
- `POST /api/research`
  - 请求：`{system, user}`
  - 返回：`{text}`。这是「深入研究」功能的代理，学员不用填 key。
- `GET /api/health`

### 密钥与模型
- 密钥放在 `/root/.space-cook.env`（`LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL`），chmod 600，不进仓库。
- 值取自 profile config.yaml 里的 `model.*`。
- 默认模型：`deepseek-v4-flash-official`。7 张卡大约 85–100 秒，比 pro 快约一倍。

### 前端
- `api-config.js` 里写 `window.SPACE_COOK_API = '<隧道URL>'`。
- index.html 里要放在 data.js **之前**加载。

### 重启
- 运行 `backend/restart.sh`：杀掉旧进程 → 起 server + 隧道 → 抓新的 trycloudflare URL → 写入 api-config.js → commit + push。
- 隧道 URL 每次重启都会变，所以每次都要跑这个脚本。

## 为什么必须用异步任务 + 轮询
- 两段生成要 1–10 分钟，cloudflared 会把长请求切断（约 100 秒）。
- 前端做法：每 3 秒轮询一次，最多等 15 分钟；`#cookHint` 显示「先发散、再收敛… Ns（料越多越久）」。
- 后端失败时：先退回到用户本地填写的 ds_key，再退回到 localGenerate。页面不会白屏。

## 前端改动要点（app.js / journal.js）
- **允许不满四类也下锅**：
  - `canCook()` 改成 `pot.length>0`。
  - 缺的类别在提示里写「厨房会帮你补」。
- **`doneness()` 阈值**：
  - ≥10 张，或某一类 ≥4 张 → burnt（文案「料太满 · 尽力全用上了」）。
  - ≤2 张，或 ≤2 类 → raw（文案「料偏少 · 厨房补料」）。
  - 盖章文字从「糊了 / 夹生」改成「料满 / 补料」。理由：不能暗示点子是故意做坏的。
- **`backendCook()`**：
  - 把返回的点子映射成 `{title, value, moment, assumption, question, tags, ext:{operator, carrier, cone, how, resolve, artifact, provocation, grounding, wild, surprise, fit, strained, kitchen_added}}`。
  - 整锅信息另外返回为 `pot = {fusion, ...res.pot}`。
  - `Journal.commitRound(ideas, recipe, used, {doneness, pot})`。
- **journal.js**：
  - `normalizedIdeas` 要保留 `ext`（深拷贝）；round 要存 `pot`。
  - `extBlock(idea)` 显示在点子详情页：徽章、物证引用块、怎么运作、矛盾怎么解、值得吵的、每张卡的贡献、厨房自配、用得勉强。
  - `potBlock(round)` 显示在结果页顶部：撞点、冲突。料满或溢出时再加上「可以只留」。
  - 便签标题前缀：野点子加 🌶，惊喜加 ✨。
- 传给后端的卡文本要带上 ID（`text.replace('】', '】'+id+' ')`），这样 `grounding` 才能用 ID 对上每张卡。
- 每次修改都要递增所有 `?v=` 版本号。

## 踩过的坑
1. **CORS 预检失败，浏览器报 `TypeError: Failed to fetch`，但 curl 正常。**
   - 原因：`do_OPTIONS` 复用了 `_send(204, {})`，给 204 响应写了 body 和 Content-Length。
   - 修复：204 只发头（Allow-Origin / Headers / Methods / Max-Age），不写 body。
   - 诊断方法：在浏览器 console 里分别 fetch GET `/api/health` 和 POST 一次。GET 能通、POST 不通，就是预检的问题。
2. **localStorage 里的 round 显示 `used:'local'`，说明后端没接上。** 测试时先看 `used` 字段，不要只看页面上有没有出点子。
3. **远端有别人并行推送（视觉调整）时 push 会被拒。**
   - 处理：`git fetch` + `rebase`。index.html 的冲突通常只是 `<link>` 和 `<script>` 两段，两边都保留就行。
   - 解决后把版本号统一递增，再跑 `node -e "new Function(src)"` 做语法检查。
4. **验收顺序**：
   1. 本地 http.server 跑通完整一锅。
   2. 检查 localStorage 里 `used:'ai'`，并且有 `pot` 和 `ext`。
   3. push。
   4. 触发 Pages build，用 curl 轮询线上 index.html，确认已带新版本号。
   5. 在线上页面再真点一次「下锅」。
