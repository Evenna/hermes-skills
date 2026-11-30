# 科普口播稿写作套路 (long-form 口播 script craft)

For the **科普 layer** of the content ratio — the 建认知/破圈 pieces (as opposed to 每日技巧 tips
or 工具组合技). Applies when the user wants a full **口播稿 / 讲解稿** for a longer video (3–8 min)
that explains a tech concept/trend to non-technical viewers, as part of a 追更系列 (e.g. Evenna's
"Agent 系列"). Distilled from 4 rounds of correction with Evenna — these are her explicit standards.

## The single most-repeated correction: don't parrot, THINK

Evenna's sharpest complaint: **「你不要我说什么你就说什么，你自己有一点思考好不好？」** When she
gives feedback, she is refining the piece — NOT dictating the next literal move. Do not just execute
her last sentence. Take her intent, apply editorial judgment, and reorganize the WHOLE script into a
coherent, deep, complete piece. She asked for "一篇完整的口播稿", not an answer to her last question.
Bring structure and depth she didn't spell out.

## Structure (proven, the shape she finally accepted)

1. **钩子开场 = 2 句话, 直接抓人.** A reversal / counter-intuitive fact in the first two sentences.
   NO long warm-up. NO repeated callbacks to previous episodes ("上期讲过…上期讲过…" — she called
   this out explicitly and twice). Assume the viewer is new; drop straight into the topic and hook.
   Good open pattern: "你有没有想过 [反直觉事实]？… 今天我带你看明白 [payoff]。"
2. **概念先行 — 先讲清"X 是什么".** Before any example, make the viewer understand the concept with
   a plain-language analogy (e.g. 上下文窗口 = 办公桌；单 Agent 桌子会被塞爆). She rejected the
   version that jumped to Claude Code first — the example must come AFTER the concept is set up.
3. **为什么大厂都在做 — 讲根本动因,** not "赶时髦". Frame it as forced by a real limit
   (单 Agent 有天花板 → 多 Agent 是唯一捅破它的办法).
4. **举真实、具名的例子 + 讲背后架构.** Name real systems (Anthropic Research 的 orchestrator-worker
   主管-下属架构；Claude Code 的 subagent 上下文隔离). Explain WHY it's designed that way, not just
   that it exists. The精妙 design point is worth calling out (e.g. "隔离" = 脏活留在分身自己的桌上,
   主脑桌面永远干净).
5. **往深挖一层 — 别停在架构.** She explicitly wanted the protocol layer explained deeply: MCP
   (对内, Agent↔工具, "标准插座") vs Google A2A (对外, Agent↔别家 Agent, 跨厂商协作).焊死一句
   对比让观众记住. Then optionally收束到 Agent OS. "讲得深刻一点" is a direct instruction — depth
   over breadth.
6. **落到普通人 — 最重要的落点.** "这一堆对普通人到底有什么用？" Must be concrete:
   - Name the **exact tools the audience actually uses** — for this account: **WorkBuddy** (日常 AI 助手)
     and **Codex** (编程工具). Don't abstract to "some tools".
   - Contrast how each handles the feature. Real, verifiable difference: **WorkBuddy = 自动挡** (模型
     自主判断是否分身, 用户不用管, 正常说需求即可); **Codex = 手动挡** (默认不分身, 必须用户主动喊
     "开两个 agent 并行" 才拉队伍; 还给 subagent 分角色 explorer 只读 / worker 可改).
   - The **payoff of understanding it** (she asked for this specifically): 懂原理后你能**看懂**
     Claude Code 屏幕上那些子 Agent 在干嘛 (哦它在并行查不同模块, 没卡死, 别打断) 和主动**提速**
     (看到它串行干能拆的活, 主动说"并行处理一下"). 从"只会等结果的用户"→"能看懂+能帮它提速的高手".
     Same tool, more efficiency = 认知差的直接变现.
7. **结尾钩子 + 系列引导.** 一句实话降预期 (e.g. 还早期/烧钱 15x) + 下期预告 + 关注引导.

## What she rejected (anti-patterns)

- **太长的开场 + 反复回顾上期** → 砍到 2 句, 一个字不提以前.
- **只讲概念不讲具体怎么做** → "有一点不够具体, 你应该讲讲现在的多 Agent 系统具体是怎么做的".
  Always ground abstract trends in named systems + their actual mechanism.
- **把普通人写成要手动当队长拆活派活汇总** → "这不应该是人干的事情吧". The truth for普通人 is the
  OPPOSITE: 好工具替你在背后自动组织团队, 你只管把需求说清楚. Never frame the payoff as "你要成为
  AI 项目经理手动调度" — that's反人性. Frame it as "你当说清楚需求的老板, 工具当队长".
- **顺着她最后一句问题写成问答** instead of a complete script → she wants a finished 稿, always.

## Craft notes

- One analogy carried through the whole piece aids memory (办公桌 = 上下文窗口 worked well). Offer to
  trim it if she finds it啰嗦.
- Fact-check before writing: web_search real architecture/protocol details (orchestrator-worker,
  15x token cost, MCP/A2A division, Codex subagent roles). She reads carefully — wrong tech = 穿帮.
  This ties to the account's iron rule 真实不编造.
- After delivering, offer graded variants proactively: a shorter (3–5 min) 精简版, and 3 tighter
  title options if the working title drifts from the actual落点.
- Default length she's comfortable with for深度 科普: ~2000 字 / ~8 min, willing to trade for a
  紧凑 5-min cut.
