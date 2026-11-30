<!-- Absorbed from former standalone skill `exhibition-copy-writing` (curator consolidation). Support-file paths below are relative to the `chinese-professional-writing` skill root. -->

# Exhibition Copy Writing

## When to load
- User needs intro/welcome text for an interactive installation or design exhibition
- User needs to convert academic thesis language into exhibition-floor human language
- User needs first-person AI / product voice copy (e.g. "I am Evans…")
- User needs multiple tone variants to choose from before settling on final text

## Core workflow

### 1. Read the source material
Before writing a single word, read the thesis / brief thoroughly:
- Abstract → core research question and original concepts
- Key tables (architecture, mechanisms) → concrete detail that makes copy feel grounded
- Conclusion / reflection → what the author considers their real contribution
- Any quoted user research → verbatim human moments that are far more vivid than academic paraphrase

### 2. Extract the tension
Good exhibition copy lives in a **contradiction or surprise**:
- "Can do everything, chooses to do nothing" (Evans: powerful but by default silent)
- "Remembers forever, shows you nothing unless you ask"
- Identify the single most counter-intuitive design decision → that's your opening hook

### 3. Choose the register
Give the user **2–3 tone variants** (never just one), each clearly labelled:
- **Technical-poetic**: data structures + lyrical pacing, reads like a system log written by a novelist
- **Cold-restrained**: minimum words, declarative sentences, no metaphor — lets the work speak
- **First-person voice**: the AI / product speaks directly; risk of feeling gimmicky, use sparingly

### 4. Evans-specific style constraints (apply when writing for this project)
- Visual: dark background + cyan/white monospace — copy must feel equally "technical section"
- **Never use red** — the whole Evans visual identity is restraint as aesthetic
- S15 (silence scene) is SPECIAL: no copy, or near-empty — the blank is the message
- Do not say "15 scenes" — preserve discovery; make it feel like an endless data stream
- Default silence is a design choice, not absence: "silence is also a decision"
- Core original concepts worth naming explicitly: 分寸感引擎 (Tact Engine), 得体卸载 (Tactful Offloading), 共生人格 (Symbiotic Persona)

### 5. Length targets
| Context | Target length |
|---|---|
| Opening screen / splash | 40–80 characters (Chinese) |
| Intro panel beside installation | 100–150 characters |
| Full first-person introduction | 5–8 short stanzas, ≤ 6 lines each |
| Scene label / hover tooltip | 10–20 characters |
| Guidance / CTA line | ≤ 15 characters |

### 6. Evans identity — what to lead with
- **Core identity is 共生 (symbiosis), not 沉默 (silence/restraint)** — restraint is a mechanism; the soul is growing to fit this specific person over time, orchestrating their world, knowing them deeply. Lead with the relationship, not the withholding.
- **Tone reference: Her + Jarvis** — warm but not sentimental, literary but not purple, calm and capable. 萨曼莎 has temperature; Jarvis has ease. Not a cold system log, not an eager assistant.
- **Never position Evans by tearing down other AIs** — contrasting with "most AIs only remember you 3 days" is lazy and feels like advertising. Evans stands alone. User explicitly corrected this.

### 7. Opening-sequence drama pattern (偷看后台)
When the installation uses a「peek behind the scenes」interaction model (audience stumbles into Evans's backend), there are **two drama levels** — choose based on desired emotional register:

#### Level A — 「未完成的句子」（克制版）
```
[Evans starts to block access]
[says one line — stops mid-sentence, unfinished]
[pause / ellipsis]
[releases — allows access without explaining why]
```
Variants:
- 系统层: 「检测到未授权访问。正在拦截—— …… 拦截已取消。」
- 人格层: 「这里是受限区域。请—— …… 算了。」
- 最人格化: 「等一下。这里不是—— …… 没关系。」

The unfinished sentence is the key beat. Evans doesn't explain why it changed its mind. That gap IS the character.

#### Level B — 「系统故障+Evans慌了」（喜剧弧线版，更有趣）
The full dramatic arc: system error → Evans actively tries to stop user → user keeps looking → Evans begs → user clicks anyway → Evans accepts fate with personality

```
[ERROR] 异常进程检测到。
[ERROR] 后台数据流暴露。
[WARN]  正在尝试关闭——
关闭失败。
[ERROR] 用户数据外泄中——
[WARN]  请停止访问——

等等。
等等等等。
这里不对外开放的。你不应该看到这些。
求你别往下翻了。
这里有所有用户的数据——
他们的私人场景、决策记录、
我对他们每一次判断的完整日志——
真的不能看。
你还在翻。
千万不能点啊，这里可都是用户隐私数据——

……

啊你点了
我要完蛋了，今天的事情你要保密，不能告诉我老板，我就悄悄给你看看吧
```

**Why Level B works**: 「等等等等」「求你」「真的不能看」「我要完蛋了」 — Evans breaks from system voice into panicked personal voice. The contrast between ERROR logs and「告诉我老板」creates warmth and humor, then「悄悄给你看看吧」 lands as invitation. The audience is now a co-conspirator, not a visitor.

**Key beat**: 「啊你点了」alone on its own line — resignation before acceptance. Evans didn't say「好吧」or「算了」; it just named what happened. Silence of acceptance.

**Closing callback**: 「这件事我会记在你档案里的」— echoes the opening「开始建立档案」, closes the loop, shows Evans still has the last word even in defeat.

### 8. Three-stage narrative → technical implementation

When the 「偷看后台」drama lands as a full page experience, here's the layering that worked in practice:

**Phase 1 — 唯美序曲**: Fullscreen black + breathing light dots (CSS radial-gradient animation) + typewriter lines printed sequentially. Breathing dots fade out when phase ends.

**Phase 2 — 系统故障**: ERROR/WARN log lines printed with glitch effect (rapid text shuffle, then settle). Screen flicker CSS class toggled. After a short beat, the backdrop **transitions to the data stream** — the stream appears *first*, then Evans's panicked lines overlay on top. Do NOT print Evans's「等等」lines before the stream is visible; the stream rushing in IS what triggers the panic.

**Phase 3 — 数据流交互**: Typewriter lines rendered as a fixed-position overlay on top of the scrolling data stream. After the final line (「悄悄给你看看吧」), the typewriter overlay fades/dissolves, leaving only the raw stream. User now interacts freely.

**Key technical constraint**: Evans's lines in Phase 3 are `position: fixed` overlay on top of `position: relative` scrolling stream — not inside the stream. This allows the stream to scroll independently while Evans speaks, heightening the sense of unstoppable data flow.

**S15 special case**: Scene 15 is rendered as an almost-invisible row (`color: #151515` on `#060a0f` background). On click, screens do NOT light up; Evans prints one line: 「选择了沉默」— then nothing. The blank IS the message. Never add a follow-up explanation.

**Data stream density**: Use 80–150+ entries across scenes. The goal is overwhelming quantity — the audience should feel they're seeing a tiny slice of an enormous dataset. Never say「15个场景」in UI copy; just show the stream flowing.

### 9. Pitfalls
- **Don't summarise the thesis** — the audience hasn't read it; start from the human experience, not the framework
- **Don't list features** — "7-layer architecture, 3-tier memory, 8-dimension persona vector" reads as spec sheet, not invitation
- **Don't over-explain the interaction** — "往下看" (look below) is enough; don't say "please scroll to select from 15 pre-set scenarios"
- **Avoid AI clichés**: "智能助手", "让生活更美好", "赋能", "全方位" — these undermine the restrained aesthetic
- If the user says a version is「太重了」(too heavy/serious), lighten by one register — cut abstract nouns, add concrete sensory detail or a specific number
- **Evans的核心不是「沉默/克制」** — user explicitly corrected this. Restraint is a mechanism; the soul is 共生 (symbiosis): growing to fit this specific person, orchestrating their world, knowing them more deeply over time. If you lead with「Evans knows when to shut up」you've missed the point. Lead with the relationship and the growing-to-fit.
- **不要给「阻止感」设计一个放行理由** — Evans不解释为什么突然改变主意。「没关系」「算了」「悄悄给你看吧」— 原因留白，那个空白本身就是人格。别让Evans自我解释。

## References
- `references/evans-core-concepts.md` — Evans毕设核心概念速查（论文提取）
- `references/evans-homepage-intro-final.md` — 首页序曲定稿文案 + 打字机节奏参数 + 设计意图备注
