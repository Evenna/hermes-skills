# 口播工作台 koubo-studio：归档规则与期数索引

用户原话（2026-11-28）：要一个专门放剪视频东西的中转库。改完的稿子给网页链接看；确认的稿子拿去做动画，动画链接和源码也要有固定地方放。定稿要保留，没确认的就不要了。整理得整齐清楚，以后每次改稿、做动画都按顺序放到对应位置，再给预览链接。

## 收录范围（被纠正过）
**只放她交给助手做的视频项目。** 服务器上的旧项目（以前的动画实验、旧稿）不算期数。

第一次建库时把 `/root` 下能找到的旧项目全算进去，建了 10 期，她问「咋就做过10期了」。后来删到只剩 3 期，新的从 04 往下排。

所以新增一期的唯一条件是：她在聊天里把这篇稿子或这个主题交给了助手。拿不准算不算，就不建，问一句。

## 位置
- 本地 `/root/koubo-studio`，仓库 `Evenna/koubo-studio`（main 分支），总览页 https://evenna.github.io/koubo-studio/
- `build.py`：
  - `EPISODES` 列表一期一项：`(slug, 标题, 状态, 一句备注, [(链接名, url)...])`，新的写在最上面。
  - 状态四种：draft 改稿中 / wait 等你录音 / anim 做动画中 / done 已定稿。
  - 跑一次会把每个 md 渲染成同名 html，并重建总览页 `index.html`，结尾打印一行 `ok 5` 这样的结果（当时是 5 期）。
  - `final.md` 在页面上显示为「定稿」（绿色边）。
  - 依赖 python 的 `markdown` 包，`/root/yiwen/.venv/bin/python` 或系统 python3 都有。

## 目录约定
```
episodes/NN-slug/{script,storyboard,anim,publish}/
  draft-v1.md, draft-v2.md …   每次改稿新增一版，给 draft-vN.html 链接
  final.md                     用户确认后存；同时删掉该格全部 draft
```
- NN 递增，slug 用纯英文。
- 还没内容的格子放一个 `.gitkeep`，否则 git 不记空目录。页面上空格子显示「—」，不用硬塞东西。
- 动画格：
  - 小体积源码（html/js/css）直接放 `anim/`，总览页会自动出「动画源码」链接。
  - zip 也会自动出下载链接。
  - 大的 seq/mp4/音频放 evans-home 的 `<slug>/`，或 GitHub Release，再把 url 写进 EPISODES 的链接列表。

## 稿子页面：一句一行
从第 04 期起，`script/` 下的 md 渲染时带 `nl2br` 扩展，源文件里一句一行，页面上也是一句一行，方便她照着念。

`build.py` 里的条件是 `src.parent.name == "script" and src.parent.parent.name[:2] > "03"`，前三期不受影响。

所以新稿的 `draft-vN.md` 直接用一句一行的 vo.txt 内容，不要自己合并成段落。

## 备注栏写法
草稿期的备注写成「初稿 v1 待你审 · 1124 字 ≈ 4.2 分钟」。

字数和分钟数**抄最后一次 pacing_check 的输出**。稿子后面又改过措辞的话，重跑一次再填。实际发生过两次：04 的备注字数写错，单独补了一次提交；05 的备注比实测多 2 字。

## 发布步骤
1. 文件放进对应格 → 改 `EPISODES`（新增一期或改状态）→ 跑 `python3 build.py`。
2. 提交和推送：
   ```
   cd /root/koubo-studio && git add -A
   git -c user.name=Evenna -c user.email=evenna@users.noreply.github.com commit -qm "..."
   HOME=/root git -c credential.helper=store push -q origin main
   ```
3. 推完等 40–45 秒，Pages 才更新。验证时在 URL 后面加 `?t=$RANDOM` 避开缓存，确认返回 200，并且页面里能搜到新内容（只看 200 不够，可能还是旧页）。
4. 汇报第一句是「做完了 + 具体文件链接」，后面附总览链接。

## 用户审完之后
- 她提修改：改完另存 `draft-v2.md`，重跑 pacing_check、build、推送，给新链接。
  - 被她打回的那一版在出新版的同一次提交里删掉（`git rm draft-v1.md draft-v1.html`），每格只留最新一版草稿，免得她看错版本。2026-11-28 改 04、05 开场时这么做的。交付时要告诉她旧版已删。
  - 只改一章时，其余章节原文不动（04、05 的 v2 只换了第一章，后四章照搬 v1）。建议按章标题切开后只替换那一章，不整篇重打，免得把核过的引语改走样。
  - 同步三处：`/root/scripts-out/<slug>/vo.txt` 覆盖成新版；`EPISODES` 备注改成「v2 待你审 · 这版改了什么 · 字数 ≈ 分钟」；`references/<topic>-facts.md` 里指向 draft 的路径改成新版号。
- 她确认：把确认的那版另存 `final.md`，删掉该格全部 draft，状态改 `wait`（等她录音）。
- 她录完发回定稿：按录的走 B 段分镜。这一步还没实际走过，`final.md` 要不要用录音稿覆盖、状态什么时候改 `anim`，到时候按她的说法定，定了再补进这里。

## 坑
- **根目录必须有 `.nojekyll`**。仓库里有大量 md 时，legacy Jekyll 构建会报 `status: errored`，整站 404。加上 `.nojekyll` 再推，约 1 分钟后恢复 200。
- **改 `build.py` 的渲染方式会连带改掉已定稿的页面**。给所有期加 `nl2br` 时，01、02 的 `final.html` 跟着变了。改完 build 先看 `git status`，只该有新一期的文件变化；旧期的 html 出现在改动里，就把改动限定到新期号。
- 新开 Pages 用 API：`POST /repos/Evenna/<repo>/pages {"source":{"branch":"main","path":"/"}}`。token 用 `/root/.fdl_token`，在 python 脚本里读，不要放进命令行。
- 「已定稿」状态是助手根据聊天记录推断的。她指出标错就改。

## 期数索引（2026-11-28；以 `build.py` 的 `EPISODES` 为准）
| NN-slug | 状态 | 原始文件 / 备注 |
|---|---|---|
| 01-fde | done | v2_fde.txt + script-fde-4min.md + scripts-out/fde/publish.md；成片 evans-home/fde-talk；动画工程 /root/anim/v4（横版） |
| 02-xiaodou | done | v2_dou.txt + script-xiaodou-4min.md；成片 evans-home/xiaodou-fde；动画工程 /root/anim/v6（竖版 49 镜）；没有发布包 |
| 03-ai-infra | draft | scripts-out/ai-infra/vo.txt → draft-v1，等她审 |
| 04-loop-transformer | draft | Manta 稿 27745c2e；scripts-out/loop/vo.txt → draft-v2（开场改成人直接出镜；v1 已删），等她审 |
| 05-perplexity-ruler | draft | Manta 稿 f61ba5cb；scripts-out/ruler/vo.txt → draft-v2（开场改成人直接出镜；v1 已删），等她审 |

## 不在工作台里的旧项目（只作参考，别再算成期数）
扩散模型 `/root/diffusion-anim`、DeepSeek `/root/ds-anim`、蒸馏 `/root/distill-anim`、黎曼 `riemann-vo-final.txt` + `riemann-editing-v5.md`、Agent 壁垒 `/root/koubo-agent-moat-final.md`、模型训练 `/root/koubo-model-training-full-v3.md`、旧 Loop 稿 `/root/v2_loop.txt` + `script-loop-4min.md`。

她问起其中某篇的稿子时，去这些位置找，或者查 `references/script-archive.md`。
