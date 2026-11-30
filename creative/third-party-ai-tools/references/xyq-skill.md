# 小云雀 (XYQ / Pippit) — API Reference Notes

**Installed:** 2026-06-07  
**Skill source:** `https://gitee.com/Pippit-dev/pippit-skills.git`  
**Install path:** `~/.hermes/profiles/yiwen/home/.agents/skills/xyq-skill/`  
**Scripts path:** `~/.hermes/profiles/yiwen/home/.agents/skills/xyq-skill/scripts/`  
**API key env var:** `XYQ_ACCESS_KEY`  
**Key location:** `/root/.hermes/profiles/yiwen/.env`

## API Key (this user)
Key format: `ak-ryMpM-DrGDDXfRYGL_DUQOsp9hEj46g6OE5f4twiVVE`  
Already configured in `.env` as of 2026-06-07.

## Skill Agents (71 total)
The skill registers 71 agents covering the full creative pipeline.

## Core API Operations (from SKILL.md)
1. **创建会话/发消息** — create thread or send message (natural language)
2. **查询进展** — poll by `thread_id`, `run_id`, `after_seq` (incremental)
3. **上传文件** — single image or video → returns `asset_id`
4. **下载结果** — batch download generated images/videos to local path

## Platform base URL
Default: `https://xyq.jianying.com`  
Override: `XYQ_OPENAPI_BASE` or `XYQ_BASE_URL`

## Installation notes
- PromptScript format warning (`does not support global installation`) is **expected and harmless**
- Hermes symlink is created successfully regardless of this warning
- No pip dependencies — pure Python stdlib
- **`hermes skills tap add` only supports GitHub `owner/repo` format** — does NOT accept Gitee URLs
- To install/update from Pippit's official Gitee source, use npx directly:
  ```bash
  npx skills add https://gitee.com/Pippit-dev/pippit-skills.git -y -g
  ```
  This overwrites the existing local install with the latest version.

---

## ⚠️ 视频质量：避免 fast 版模型（confirmed 2026-06-09）

小云雀默认使用 `seedance2.0_fast_vision`，生成 **720p**，画质明显偏糊，用户看到会不满意。

**API 层没有直接的 `video_model` 参数**（`general_agent_settings` 字段在消息 metadata 里，`submit_run.py` 不暴露）。  
唯一可控手段是在自然语言 prompt 里明确要求：

```
请用最高质量模型，1080p高清，非fast版，重新生成这5个分镜视频
```

实测效果：小云雀会理解并切换模型（不保证每次生效，但明显优于不提）。  
**默认不要用 fast**，除非用户明确要求快速预览。

---

## ⚠️ Script Pitfalls (confirmed 2026-06-09)

### get_thread.py — MUST pass `--run-id`
```bash
# ❌ WRONG: omitting --run-id → error "run id不能为空"
python3 get_thread.py --thread-id "$THREAD_ID" --after-seq 0

# ✅ CORRECT: both required
python3 get_thread.py --thread-id "$THREAD_ID" --run-id "$RUN_ID" --after-seq 0
```
Each `submit_run.py` call returns a new `run_id` — save it immediately and pass it to every subsequent poll.

### download_results.py — requires `--urls`, does NOT accept thread/run id
```bash
# ❌ WRONG (no such params)
python3 download_results.py --thread-id "$THREAD_ID" --run-id "$RUN_ID" --output-dir /tmp

# ✅ CORRECT: extract download_url from get_thread JSON first, then pass it
python3 download_results.py --urls "$DOWNLOAD_URL" --output-dir /tmp/out --prefix my_video
```
**Simpler**: just use `curl -L "$download_url" -o output.mp4` — the download_url field is a direct link valid for ~2 weeks.

### Where to find the video URL in get_thread output

`get_thread.py` prints a **status line first** (`成功：本次创作已完成` or `本次创作进行中`) then the JSON. Always use `head -1` to extract status and parse the rest separately.

The raw response structure has **two possible shapes** depending on how `xyq_common.get_thread()` processes it:

**Shape A — via `get_thread.py` CLI (JSON output):** `messages` array at top level.  
**Shape B — via `xyq_common.get_thread()` in Python:** `entry_list` array, each with `message.content[]`.

**Safest approach: call `xyq_common.get_thread()` directly in Python and save to file, then read the file.**

Look for content parts with `sub_type = "biz/x_data_video"`. The `data` field is a **JSON-encoded string** (double-nested) — must `json.loads(part["data"])`:
```python
import json, os, sys
os.environ['XYQ_ACCESS_KEY'] = '...'
sys.path.insert(0, '/root/.hermes/profiles/yiwen/home/.agents/skills/xyq-skill/scripts')
from xyq_common import get_thread

r = get_thread(thread_id, run_id, after_seq=0)

# r is a dict with 'entry_list' or 'messages' depending on version
items = r.get('messages', r.get('entry_list', []))
for item in items:
    msg = item.get('message', item)   # entry_list wraps in {message: ...}
    for part in msg.get('content', []):
        if 'x_data_video' in part.get('sub_type', ''):
            vdata = json.loads(part['data'])   # ← must json.loads here
            video = vdata['video']
            print(video['download_url'])
            print(video.get('metadata', {}).get('width'), 'x', video.get('metadata', {}).get('height'))
```

**Pitfall — URL escaped in shell output:** When printing via terminal, `\u0026` appears in place of `&`. The raw Python dict has the correct URL. Use this regex on raw shell output as a fallback:
```python
import re
m = re.search(
    r'(https://everphoto-media\.jianying\.com/origin/\d+\?X-Everphoto-Expires=\d+)'
    r'\\\\u0026(X-Everphoto-Sum=[a-f0-9]+)\\\\u0026(X-Everphoto-Token=[A-Za-z0-9_\-]+)',
    raw_shell_output
)
if m:
    url = f"{m.group(1)}&{m.group(2)}&{m.group(3)}"
    # Note: Token may be truncated in shell output — use Python dict approach to get full URL
```

**Recommended download flow:**
```python
import urllib.request
urllib.request.urlretrieve(download_url, '/tmp/xyq_videos/output.mp4')
# OR
# curl -L "$URL" -o output.mp4   (only if URL has no truncation)
```

The `data` JSON also contains:
- `download_url` — full-quality direct download (valid ~2 weeks)
- `preview_url` — lower-bitrate streaming preview
- `cover_url` — thumbnail image
- `metadata.width` / `metadata.height` — resolution (720 for fast, 1080 for standard)
- `metadata.duration_ms` — duration in milliseconds

### Polling script template (correct run_id threading)

**Critical:** Every `submit_run.py` call — including replies/confirmations to the same thread — returns a **new `run_id`**. Always capture it from that call's JSON output and pass it to all subsequent `get_thread.py` polls. Using an old `run_id` from a previous interaction on the same thread returns `错误码: 2, 错误信息: run id不能为空` or stale results.

```bash
export XYQ_ACCESS_KEY="..."
BASE="/root/.hermes/profiles/yiwen/home/.agents/skills/xyq-skill/scripts"
THREAD_ID="skill_..."

# submit and capture NEW run_id
SUBMIT_OUT=$(python3 "$BASE/submit_run.py" --message "..." --thread-id "$THREAD_ID")
RUN_ID=$(echo "$SUBMIT_OUT" | python3 -c "import sys,json; print(json.load(sys.stdin)['run_id'])")
echo "run_id: $RUN_ID"

for i in $(seq 1 80); do
  sleep 30
  RESULT=$(python3 "$BASE/get_thread.py" --thread-id "$THREAD_ID" --run-id "$RUN_ID" --after-seq 0)
  STATUS=$(echo "$RESULT" | head -1)   # ← first line is always the status string
  echo "[$i] $STATUS"
  if echo "$STATUS" | grep -qiE "成功|已完成"; then
    # use Python to extract download_url cleanly (avoid shell unicode escaping issues)
    python3 -c "
import os, sys, json
os.environ['XYQ_ACCESS_KEY'] = '$XYQ_ACCESS_KEY'
sys.path.insert(0, '$BASE')
from xyq_common import get_thread
r = get_thread('$THREAD_ID', '$RUN_ID', 0)
items = r.get('messages', r.get('entry_list', []))
for item in items:
    msg = item.get('message', item)
    for part in msg.get('content', []):
        if 'x_data_video' in part.get('sub_type', ''):
            v = json.loads(part['data'])['video']
            print(v['download_url'])
" | xargs -I{} curl -L {} -o /tmp/xyq_out.mp4
    break
  fi
  if echo "$STATUS" | grep -qiE "失败|error" && ! echo "$STATUS" | grep -q "进行中"; then
    echo "❌ error"; break
  fi
done
```

---

## ⚠️ 积分不足 (error code 11001)

`seedance_2.0_fast` consumes **10 credits per video**. When the account is drained:

```json
{"code": 11001, "message": "积分不足", "extra": {"commercial_info_list": [{"benefit_type": "cc_biz_video_agent_seedance2_fast_vision", "used_quota_count": 10}]}}
```

This appears inside a `biz/error` content part in the `get_thread` response — the run will show `成功：本次创作已完成` on the status line but no video artifact will be present.

**Recovery:** User must recharge at https://xyq.jianying.com — no programmatic workaround.

**Tip — check before submitting:** If multiple videos failed with 11001, confirm account balance before retrying to avoid wasting API calls.

---

## ⚠️ 长视频/宣传片：故事板确认中断（两阶段流程）

**发现于 2026-06-09**，复杂长视频任务（宣传片、短剧）中必须处理此中断。

### 流程说明

小云雀后端对复杂视频任务采用**两阶段执行**，第一阶段完成后必须等待用户确认才继续：

**阶段1（自动执行，约2-3分钟）：**
1. 素材理解（`stage: material_understanding`）
2. 加载技能（`load_skill: long-video-production`）
3. 生成创意故事板（`generate_idea`）
4. 生成参考素材（角色图、道具、场景、BGM）
5. **→ 暂停，等待用户确认**

**阶段2（用户确认后触发）：**
1. 生成各分镜视频片段
2. 渲染合成最终视频
3. 返回成片 URL

### 识别中断的标志

`get_thread` 的第一行输出变为`成功：本次创作已完成`，但 content 中包含：
```
"故事板以及参考素材已生成成功，请确认故事脚本……如果符合预期我将继续帮您生成视频"
```

### 处理方式

1. 把故事板格式化展示给用户（分镜表格：编号/时长/场景/内容）
2. 提示用户确认或修改
3. 用户确认后，用**同一 `thread_id`** 重新 `submit_run.py`，消息内容就是用户的回复（如"确认，继续生成"）
4. 继续正常轮询直到最终视频产出

### 实际故事板示例（老年生活场景，8参考图）

| 分镜 | 时长 | 场景 | 内容 |
|------|------|------|------|
| S1 | 15秒 | 白日居家客厅 | 老人不慎摔倒→呼救设备闪烁→服务机器人驶来→老人宽慰 |
| S2 | 15秒 | 白日居家客厅 | 老人接听手机来电→茶几上茶杯热气、家庭合影→安逸通话 |
| S3 | 15秒 | 暖光夜间客厅 | 翻阅旧相册→轻抚婚纱照→窗外满月→岁月温情 |
| S4 | 15秒 | 林间公园 | 下象棋→落子声→对手爽朗回应→微笑 |
| S5 | 5秒 | 林间公园 | 远景拉升，夕阳余晖，市井烟火 |

总时长65秒，16:9，BGM温暖舒缓钢琴弦乐，字幕关闭。

### 多图上传工作流（本次验证）

8张图片逐一上传（sequential，非并行），约27秒，全部成功：

```python
for img in imgs:
    result = subprocess.run(
        ["python3", f"{BASE_DIR}/upload_file.py", img],
        capture_output=True, text=True, env=env, timeout=60
    )
    asset_id = json.loads(result.stdout)["asset_id"]
```

上传后将所有 asset_id 传给 `submit_run.py --asset-ids id1 id2 ...`。
