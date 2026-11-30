# Evans 毕设素材地图（排作品集 / 海报 / 介绍页时先看这里）

项目：EVANS「你的随身助理」，张一文 2026 届毕业设计（清华美院信息艺术设计系，导师付志勇）。素材分散在本机目录和多个 Evenna 仓库里，下面是 2026-11 盘点时实际看到的位置。路径可能变，用前先 `search_files` 确认。

## 仓库（Evenna/…）

| 仓库 | 内容 |
|---|---|
| `evans-home` | 本机 `/root/evans-home`。首页、答辩 PPT（`deck/`、`defense/`）、场景卡、动画素材 |
| `cot` | 思维链可视化静态站：`index.html`、`evans-scenes.html`、`scene-s*.html`、`script.js`、`assets/node-images/`、`assets/model-renders/` |
| `research-assets` | `paper/`（论文 docx、宣传片分镜与 Prompt、展演动画脚本）、`research-notes/`、`projects/evans-scenes-screen3`（React + three.js 场景屏）、`projects/evans-backend`（Python 后端） |
| `screen3`、`evans-companion`、`six-layer-projection-interface-v1` | 场景屏 / 伴侣端 / 投影界面的独立仓库 |
| `me` | 作品集仓库，页面图 3840×2160（16:9），可当版式参考 |

## 可直接用的图

硬件渲染（`/root/evans-home/defense/assets/`）：
- `p1.png` 黑色机身正面（封面可用）
- `p2.png` 黑色镜头特写
- `p3.png` 侧面 + 磁吸夹
- `p4.png` 银色机身正面
- `p6.png` 银色机身摄像头微距
- 另有 `/root/evans-home/deck/assets/hw1–6.png`、`hw_grid.png`

实物原型（来自论文 PDF 插图，本次抽到 `/root/evans-folio/src/thesis/`）：
- `p23_0.png` 3D 打印外壳 + 屏幕实拍
- `p23_1.png` 开盖后的 PCB 实拍
- `p22_0.png` 硬件外观图

场景图（`/root/evans-home/deck/assets/sc1–9.png`，AI 生成的生活场景）：
- `sc1` 阳台园艺的老人、`sc6` 翻旧相册、`sc8` 公园下象棋；其余用联系表再看

场景卡（`/root/evans-home/scene-cards/scene-01…12.png`）：黑底文字卡，12 个命题。缩小后字看不清，排版时要放大用。

思维链节点图标（`cot/assets/node-images/`）：`perception / memory / cognition / decision / dispatch / execution`.png，共 6 个；七层架构里的「融合层」没有对应图标。

界面截图要自己截：`cot` 起静态服务后打开场景页，等几十秒让节点展开再截。S15「该不该说话」一帧里有介入分数 0.31 < 阈值 0.50 的判断，最能说明「沉默」这个卖点。`evans-scenes-screen3` 的 `src/scenes/` 下有 15 个场景目录（`_shared`、`scene-editor` 不算场景）。

## 文案来源

论文是唯一的事实来源：七层架构（感知 / 融合 / 记忆 / 认知 / 决策 / 调度 / 执行）、三层记忆（情景 15 天滚动 / 语义永久 / 人格永久加密）、分寸感引擎（场景 · 情绪 · 关系三维加权）、「得体卸载」、DOA 设备抽象协议、8 位受访者访谈、认知 / 叙事 / 关系三维框架。具体数字每次从论文原文核对后再写。

## 盘点时没找到的

展览或答辩现场实拍、真人佩戴照、草图和外观迭代过程、宣传片成片关键帧、用户测试反馈。排作品集时要向她要，或在汇报里列为待补。

## 本次草稿

`/root/evans-folio/site/index.html`（A4 横版 7 页，未发布，有版面问题）。详见 `portfolio-project-spread.md` 里的坑；重排时按 16:9 重做比在这版上修更省事。
