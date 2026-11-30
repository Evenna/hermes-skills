# 竖版 1080×1920 变体（小豆 Personal Agent，`/root/anim/v5/`）

和横版 v4 的差异：
- `engine.css`：`#stage` 1080×1920，`.world` 原点 left 540 / top 960；字幕 `.sub` bottom 340px（避开平台 UI），`subB` 单镜可覆盖。
- `render.js` / `qa.js` viewport 1080×1920；qa.js 的 EDGE 阈值仍是横版数值（1860/1020），竖版要改成 right>1020、bottom>1800 之类再用。
- talk 窗口默认 `w:1080,h:1920,fx:540,fy:960`。
- 视觉风格：risograph 插画（`ill/prompts.json` 有统一 style 串 + 30 物件 + 5 竖构图背景），调色 navy #1B2340 / tomato #E2553A / butter #F2C14E / sage #8DB89A / sky #9CC3E6 / cream #F1EADB；奶油底 + 纸纹 ptex 叠加 + 照片框胶带 `.panel`。
- 插画生成：`gen.py`（Venus 网关 gpt-image-2，见 third-party-ai-tools references/venus-gateway-image-gen.md），物件 png 透明、背景 jpg 1080×1620。
- 竖版口播抠像人物 bbox（cut0）：头顶 y≈342，头宽 x≈145–853（y 822），肩以下 y>1300 满宽 → 信息只能放 y<330 头顶区和 y 1300–1580 胸前带，或用 SPLIT 上下分屏（上动画下人）。
- 稿件：`/root/script-xiaodou-4min.md`（49 镜 4:18）。

## 断点恢复（上下文被压缩后）
状态只看三处，一次命令查完，别反复 session_search（会把工具额度耗光却没产出）：
`ls /root/anim/<proj>`（有无 shots.js / stills / frames / mp4）、`tail gen.log`、`git -C /root/evans-home log -5`。
