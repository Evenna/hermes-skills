# 小云雀 REST API 直连（无需 CLI，已实测跑通）

> 来源：字节官方飞书文档《小云雀 API 体验指南》。
> 用途：当 `pippit-tool-cli login` 走浏览器 `127.0.0.1` 回调、在**无 GUI 的服务器**上卡住无法完成设备绑定时，改走这条纯 HTTP REST 路径。
> **关键认知**：CLI 报 `ret=2 errmsg=Ak已过期,请更换` 往往是**假象**——CLI 走设备绑定登录，与官网复制的 Access Key 是两套鉴权。官网【CLI/API】→【API】→新建秘钥 得到的 key **可直接用于下面的 REST API**，无需 CLI，无需 login。

## Access Key 获取
1. 登录小云雀 Web 官网
2. 顶部【CLI/API】→【API】
3. 新建秘钥 → 复制
4. 存到文件（本环境：`/root/.pippit_key`，chmod 600，**无换行**，故读取用 `AK="$(cat 文件)"`，别用 `read -r`（会因无换行返回非零导致 set -e 退出））

所有请求头：`Authorization: Bearer <Access Key>`, `Accept: application/json`, JSON 接口另加 `Content-Type: application/json`。
BASE = `https://xyq.jianying.com/api/biz/v1`

## 端点速查

| 功能 | 方法 路径 | 关键入参 | 返回 |
|---|---|---|---|
| 文件上传 | POST `/skill/upload_file` | multipart，字段名固定 `file` | `data.pippit_asset_id` |
| 生成营销视频 | POST `/agent/submit_marketing_run` | `message`(必填) + `general_agent_settings` + 可选 `asset_ids` | `data.run.{run_id,thread_id,state}` |
| 生成沉浸式短片 | POST `/skill/submit_run` | `message` + `agent_name`(固定`pippit_video_part_agent`) + `video_part_tool_param` | 同上 |
| 结果查询 | POST `/agent/query_generate_video_result` | `thread_id` + `run_id` | `data.{run_state,video_urls,image_urls,fail_reason}` |

### general_agent_settings（营销视频）
- `ratio` int：2=16:9, 3=9:16, 4=4:3, 5=3:4, 6=1:1
- `video_model` string：VIP=`seedance2.0_fast_vision`/`seedance2.0_vision`/`Seedance_2.0_mini`；**免费非VIP=`Seedance_2.0_mini_lite`**
- `duration_start` / `duration_end` int 秒（相等=精确时长）
- `show_subtitle` bool
- `video_resolution` string：`480p`/`720p`/`1080p`（1080p 仅 `seedance2.0_vision`）

### video_part_tool_param（沉浸式短片）
- `model`：VIP 同上 + `Seedance_2.5`；免费=`Seedance_2.0_mini_lite`
- `duration_sec` int（必填）、`ratio` string（`16:9`等）、`prompt`(必填,与message一致)、`resolution`、`generate_type`(1=首尾帧模式)
- `images`/`videos`/`audios`：`[{"pippit_asset_id":"..."}]` 参考素材

### run_state
1=已创建 2=处理中 3=成功 4=失败 5=已取消。轮询间隔 15s，state=3 时 `video_urls`/`image_urls` 返回下载链接。

## 已封装脚本（本环境 /root/）
- `/root/pippit.sh`：`upload <file>` / `submit-video <prompt>` / `submit-short <prompt>` / `query <thread> <run>`；环境变量 `RATIO DUR_S DUR_E MODEL RESOLUTION DUR` 控制参数。
- `/root/pippit_poll.sh`：读 `/tmp/pippit_thread.txt`+`/tmp/pippit_run.txt`，每 15s 轮询，成功后下载到 `/root/pippit_video.mp4`。

## 实测记录
- 上传 1x1 png → `ret:0`，拿到 `pippit_asset_id`（证明官网 key 对 REST API 有效）。
- 提交营销视频（`Seedance_2.0_mini_lite`, ratio=6, 5s, 480p，橘猫 prompt）→ `ret:0 state:1`，正常进入 state:2 处理中。
