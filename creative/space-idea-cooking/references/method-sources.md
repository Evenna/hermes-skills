# 方法来源：每一步凭什么这么做

只列出可以核实的出处。引用的时候说「受某某启发」，不要编造页码或引文原句。

## A. 为什么不能一句 prompt 了事（AI 发想的已知缺陷）

| 出处 | 结论 | 本 skill 的对策 |
|---|---|---|
| Meincke, Mollick, Terwiesch, *Prompting Diverse Ideas: Increasing AI Idea Variance*, arXiv 2402.01727 (2024) | GPT-4 产出的点子池比人类小组更集中；换用不同 prompt 策略（尤其是 CoT）能拉开点子的分散度 | Step 3：6 个点子种子必须来自 6 个不同的算子 |
| Zhang et al., *Verbalized Sampling*, arXiv 2510.01171 (2025) | mode collapse 的根源是偏好数据中的「典型性偏好」；让模型说出每个候选的概率，多样性可提升 1.6–2.1 倍 | Step 3 给每个种子标「典型度」，Step 4 淘汰典型度高的种子 |
| Jiang et al., *Artificial Hivemind*, arXiv 2510.22954 (2025) | 同一个模型反复回答很像，不同模型之间的回答也很像 | 用黑名单把「人人都会想到的答案」显式写出来 |
| Si, Yang, Hashimoto, *Can LLMs Generate Novel Research Ideas?*, arXiv 2409.04109 (2024) | LLM 点子的新颖度显著高于专家，可行性略弱；批量生成时重复严重 | Step 6 用评分卡补可行性；Step 5 要求给出最小原型 |
| Doshi & Hauser, *Science Advances* (2024) | AI 能提升个人的创意水平，但会降低群体作品之间的差异 | 网站上同一组卡每次 Cooking 都要换算子组合（remix 规则） |

## B. 怎么把四张卡「煮」到一起（创造力认知）

- **Koestler, *The Act of Creation* (1964)**：提出 bisociation，即创意来自两个原本不相干的参照系相撞。四张卡就是四个参照系，撞点要找对。
- **Fauconnier & Turner, *The Way We Think* (2002)**：提出概念整合 / 概念融合（输入空间 → 共享骨架 → 融合空间 → 涌现结构）。对应 Step 2，好点子的标志是涌现结构「单看任何一张卡都推不出来」。
- **Gentner (1983) 结构映射理论**：类比的价值在于搬运关系结构，而不是表面属性。对应 Step 1 中对 HT 卡只取「A 通过 B 让 C 发生」。
- **Fu, Chan, Cagan 等, *The Meaning of "Near" and "Far"*, Journal of Mechanical Design (2013)**：类比太远会让设计结果变差，太近又没有新意，「中等偏远」的类比最好。对应算子「远类比」要求解释映射链，禁止硬贴。
- **Altshuller, TRIZ**：用分离原理（时间、空间、条件、整体/部分）解决物理矛盾，不靠妥协。对应 CH 卡「想 A 又 B」的拆法。

## C. 怎么让点子前沿、思辨、又不飘（未来设计 / 思辨设计）

- **Dunne & Raby, *Speculative Everything* (MIT Press, 2013)**：设计用来提问和引发讨论，而不只是解决问题；A/B 宣言；Preferable futures。这是「野」点子存在的理由。
- **Voros (2003) futures cone**：Probable / Plausible / Possible / Preferable。每个点子都要标出自己处在哪一圈（字段 `cone`）。
- **Jim Dator 的未来学第二定律**："Any useful idea about the future should appear to be ridiculous." 所以第一眼让人觉得荒谬不是缺点，但这种荒谬必须有逻辑链支撑。
- **Auger, *Speculative design: crafting the speculation*, Digital Creativity (2013)**：思辨设计要搭一座「感知桥」(perceptual bridge)，一头连着观众熟悉的日常，否则观众会直接把它当成科幻而不去思考。这是 HT 卡（地球日常）的真正作用。
- **Bleecker, *Design Fiction* (2009)**、**Kirby, *The Future is Now: Diegetic Prototypes*, Social Studies of Science (2010)**：用「活在那个世界里的物件」让未来变得可信。对应 Step 5「物证」。
- **Nick Foster, *The Future Mundane* (2013)**：未来大多是平凡的、有点旧的、有人在里面抱怨的。物证要写成说明书、差评、价目表这类东西，而不是发布会文案。
- **Candy & Watson, *The Thing From The Future* (Situation Lab, 2014)**：用 Arc / Terrain / Object / Mood 四类卡做随机组合来生成未来物件。这和 space-cook 的四类卡是同一套逻辑，算子的设计参考了它的「组合后再给出物件」的玩法。
- **未来设计课的六步**（future-design-lab）：信号 → 本地挑战 → 配对 → 解释 → Provotyping 卡 → 明日头条 → Backcasting。本 skill 把前五步压缩进一次「烹饪」，并保留 `assumption / question` 作为后续课程步骤的入口。

## D. 可以拿来给学生看的真实案例（作为「好点子长什么样」的参照，不要直接复用）

- **Superflux, *Mitigation of Shock* (2017)**：把未来气候危机做成一间普通的伦敦公寓，里面有自种食物的装置和手写笔记。说明「平凡物件 + 极端处境」的感知桥是怎么搭的。
- **Near Future Laboratory, *TBD Catalog* (2014)**：用一本来自未来的邮购商品目录做 design fiction，对应「价目表 / 商品页」类物证。
- **Dunne & Raby, *Designs for an Overpopulated Planet: Foragers* (2009)**：人用合成生物装置去「消化」原本不能吃的东西，属于「改身体而不改环境」的算子。
- **Auger & Loizeau, *Carnivorous Domestic Entertaining Robots* (2009)**：家用机器人靠「吃」家里的苍蝇和老鼠发电。展示了「把一个麻烦变成能源」式的反转。
- 太空真实先例（可核实）：ISS 上宇航员用 Ham Radio 跟地面学生通话（ARISS 项目）；国际空间站的「Cupola」观景窗成了宇航员情绪最重要的来源；NASA 用 HI-SEAS 等地面模拟研究长期隔离下的团队冲突。这些都可以作为 `grounding` 的依据。
