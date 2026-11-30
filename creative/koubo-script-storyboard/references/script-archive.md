# 已写口播稿存放索引（用户会突然要「把 X 那篇最后的稿子发我」）

| 题目 | 最终版位置 | 网页版 | 备注 |
|---|---|---|---|
| FDE（Anthropic 一亿美元培训） | `/root/v2_fde.txt`（Cleo 节奏改写版，约 1300 字） | evenna.github.io/evans-home/scripts-4min/three-scripts-v2.html | v1 是 `/root/v1_fde.txt`；更早的 4min 长版是 `evans-home/scripts-4min/script-fde-4min.md`（非定稿） |
| 循环架构 / 小豆 | 同上 three-scripts-v2.html 内 | 同上 | 旧版 script-loop-4min.md / script-xiaodou-4min.md |
| AI Infra | `/root/scripts-out/ai-infra/vo.txt` | 未部署 | 初稿，「你」密度未过 |

## 找「最终版」的方法
1. 按 mtime 比较候选：`ls -la --time-style=+%m-%d_%H:%M` 各版本，最新且内容含结尾金句的那份是定稿。
2. 用稿子结尾独有句子 grep 全盘（排除 /root/code/gitea）定位所有副本。
3. **别拿成片代码里的 vo 当完整稿**：`anim/v4/shots.js` 等的 `vo:` 字段只是成片用到的句子子集（FDE 横屏 151s 只有 391 字），不是完整口播稿。
4. 发给用户：先说是哪一版、文件在哪、有网页链接就给链接，再把全文贴出来（Discord 不发附件）；如果成片只用了部分，顺带说明一句。

## 约定（以后新稿）
新写的稿一律放 `/root/scripts-out/<slug>/vo.txt`，定稿后在本表加一行，避免散落在 /root 根目录。
