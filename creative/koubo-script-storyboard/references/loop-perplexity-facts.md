# 已核实素材：Loop Transformer 篇 + OpenAI 困惑度篇（2026-11 核于原文）

## Manta 稿 id
- Loop：`27745c2e`（3061 字），改稿草稿 `/root/scripts-out/loop/vo.txt`，工作台 `episodes/04-loop-transformer/script/draft-v2.md`
- 困惑度：`f61ba5cb`（2617 字），改稿草稿 `/root/scripts-out/ruler/vo.txt`，工作台 `episodes/05-perplexity-ruler/script/draft-v2.md`
- 旧版 Loop 改稿 `/root/v2_loop.txt`（旧稿，仅供参考）

## Inkling 2 Mini（thinkingmachines.ai/news/inkling-2-mini，2026-11-20）
- MoE，总参数 26.4B，激活 3.4B；算上循环，每 token 用 5.4B 权重。Apache 2.0 开放权重，约 20GB（NVFP4，最后 4 层 MXFP8）
- 24 层分成 4 块，每块 6 层；中间两块（第 7–18 层）跑 3 遍，头尾各跑 1 遍
- 循环中间 vs 循环最后 12 层：28 项评测里中间赢 27 项。官方解释：头尾层负责 embedding 与内部表示之间的转换，抽象推理在中间层
- **循环不增加知识**：知识主要取决于总参数；AA-Omniscience、SimpleQA 等知识类测试不随循环次数提升，长上下文测试会提升
- 等效算力增益：循环中间 1.51–1.91×，循环最后 1.24–1.36×
- 循环越多，CoT 越短，但仍可读；可变循环变体推到 10 遍还在涨（训练时最多 5 遍）。这条是 Thinking Machines 测出来的，稿里的主语写「Thinking Machines 也测到了」，不要写「Inkling 也一样」
- Demo：研究员在飞机上断网，用 MacBook Pro（M5 Pro，48GB）跑出一个飞行模拟器
- DeepSWE v1.1 48.2%，SWE-bench Verified 79.2%（厂商自报）
- ⚠ Manta 原稿写的「32G Mac」「社区量化到 5.4G」没有出处。5.4B 是激活权重数，被误写成了内存大小

## GLM-5.4（智谱，2026-11-23；z.ai/blog/glm-5.4，docs.bigmodel.cn）
- 750B 参数，基座 28 层跑两轮。不是从零训练，而是在训好的 GLM-5 基座上继续训练改造。智谱承认：从零训循环模型，同等算力下打不过普通模型
- 三项改动：
  1. 逐 token 门控按比例写回。第一轮门值小，负责建全局上下文；第二轮放开。难预测的 token 第一轮写入更多
  2. KV 缓存：远处全局复用第一轮的稀疏 KV，第二轮只额外存一个滑窗
  3. 稀疏注意力的索引直接复用第一轮的
- 30B 同参对照：训练算力只多约 10%，5 项基准全部提升，GPQA/MMLU-Pro 的输出长度下降 10–14%
- 文档开头原话：「first flagship model built on the Loop Transformer architecture, reaching intelligence levels comparable to 2T-3T parameter models」。稿里写成「文档开头写着：首款基于 Loop Transformer 的旗舰」
- 在 1B、4B、30B、750B 四个规模上逐级验证
- 吞吐：离峰最高 200 token/s，高峰 70–80
- 「Looking Ahead」里写明还有开放问题，例如自适应计算（让难的 token 多循环几遍）
- 「优于 Kimi K3.1 Pro」也是官方口径
- 自列局限：容易陷入「马拉松式长考」
- 「比肩 2–3T」是官方口径；旗舰跑分表、API、开源权重截至 11-27 均未放出

## Perplexity and Intelligence（openai.com/index/perplexity-and-intelligence，2026-11-22，Jakub Pachocki，中文常译帕霍茨基）
- 指标是 log-perplexity，即交叉熵损失；测试集为**内部代码库**留出集（固定快照）
- GPT-3.5 约 0.99（能流畅对话，原版 ChatGPT）；GPT-4 约 0.91（能有效使用思维链，推理模型由此而来）；低于 0.8 后，网络安全和数学出现变革性能力；约 0.76 的模型在开放数学问题上产出突破性结果（原话：一个 Slack 线程里接连冒出来，感觉很 surreal）
- 预计进入 0.68–0.7 区间会出现新能力，原话「I don't know what those capabilities will be, and we may not be testing for them today」
- 最早 2027 年，AI 可能让**预训练算法研究**出现雪崩式进展。对齐和监控大概跟不上
- 提议：设定共同上限，在监控达到具体里程碑（例如 CoT 监控的继任方案）之前不越过
- 他自己列的四条局限：各家数据集不同难以比较；困惑度不直接对应任务；**CoT 推理带来的能力提升不会降低困惑度**；底线（数据熵）未知，越接近底线，数字降得越慢，但每降一点对应的能力跃迁越大
- 脚注：compressor 能预测未见过的数据，但不一定记得原文
- 奥尔特曼转发时的说法：这是 OpenAI 一段时间以来发过最重要的东西。稿里按这句写（二次核查时对过他的转发，这一条此前记的是「近期最重要的内容之一」，以现在这句为准）
- 2026 年曲线明显加速，他主要归因于长期研究和算力投入，自动化只占较小一部分
- ⚠ Manta 原稿的偏差：写成「同一份封闭测试集」，没说明是代码；把「加速预训练研究」写成「加速深度学习研究」；漏了「CoT 不降困惑度」这条局限
