# AI Infra 科普：已核实的事实与钩子素材（2026-11）

稿子：`/root/scripts-out/ai-infra/vo.txt`（986 字，约 3:40）

| 钩子 | 事实 | 出处 | 等级 |
|---|---|---|---|
| 大厂部门 | 字节岗位：「Seed-Infra-稳定性」「端侧 AI Infra 开发工程师」「AI Infra工程师-中国交易与广告」 | zhipin.com job_detail；jobs.bytedance.com/campus/position/7667126080873433397 | 官方招聘 ✅ |
| 大厂部门 | Meta Compute：顶级部门，Zuckerberg 2026-01-12 在 Threads 宣布，负责管理数据中心和算力 | reuters.com 2026-01-12；fortune 2026-01-24 | ✅ |
| 训练会崩 | Llama 3 405B 训练用 16,384 块 H100，跑了 54 天，期间意外中断 419 次（约 3 小时一次），一半以上是 GPU/HBM3 故障 | Meta Llama 3 论文；datacenterdynamics 2024-07-29 | ✅ |
| 推理会崩 | 2025-03 吉卜力风潮，Altman 说 "our GPUs are melting"，随后限流 | fortune 2025-03-28 | ✅ |
| 推理会崩 | 免费用户每天只能生成 3 张 | economictimes 转述 | ⚠ 媒体说法 |
| 省钱 | DeepSeek-V3 全部训练用 2.788M H800 GPU 小时（报告按 $2/h 计算为 $5.576M，只算最后一轮，不含试错） | arxiv 2412.19437 | ✅ |
| 省钱 | V3/R1 推理的理论成本利润率为 545%，是按定价推算的理论收入 | github deepseek-ai/open-infra-index 202502OpenSourceWeek day_6 | ✅ |
| 省钱 | 英伟达一天跌了近 6000 亿美元市值（2025-01-27） | 记忆，需要再核 | ⚠ |
| 钱 | 四大厂 2026 年资本开支约 7300 亿美元（估算区间 7200–7400 亿美元） | valueaddvc.com/ai-spending | 第三方估算 |
| 电 | Vera Rubin NVL72 单柜约 200kW，采用液冷 | nvidia.com/en-us/data-center/vera-rubin-nvl72/ | ✅ |
| token 量 | Google 每月处理的 token：2024 年 9.7 万亿 → 2025 年 480 万亿 → 2026 年 3200 万亿以上 | Pichai I/O 2026 keynote | ✅ |
| 推理占比 | 推理约占 2/3（德勤），另有说法为 80–90% | 只找到转述 | ⚠ 不进字卡 |

比喻（全片只用这一个）：模型是厨师，Infra 是后厨（灶台、冷库、传菜通道、排单系统）。
金句：聪明是模型的，便宜是 Infra 的。
