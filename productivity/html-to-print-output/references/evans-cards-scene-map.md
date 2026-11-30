# Evans Cards — Scene → Image Mapping (Final)

All 15 scenes completed. Last updated: June 2026 (cmyk-v2 release).

## Scene → Image File

| Scene | Title | Image File | Description |
|-------|-------|------------|-------------|
| S01 | 从陌生到懂你 | (original) | Evans first-time setup |
| S02 | 老伴的录音 | img4.png → img_s02 | 老照片/老伴录音场景 |
| S03 | 公园新棋友 | img1.png → img_s03 | 下棋公园场景 |
| S04 | 客厅意外 | img_s04.png | 室内暖光聚会/老人场景 |
| S05 | 诈骗电话拦截 | img4.png (original batch) | 诈骗电话场景 |
| S06 | 会议风暴接管 | img_s06_new.png | 办公室场景（第二次换图） |
| S07 | 深夜加班中断 | img2.png → corrected | 加班男场景（原误用女生宿舍图） |
| S08 | 信息洪流过滤 | img_s08_new.png | 第三次换图 |
| S09 | 决策副驾 | img_s09_new.png | 第三次换图 |
| S10 | 跨工具任务交接 | img_s10.png | 通勤/工作场景 |
| S11 | 纪念日提醒 | img_s11_new.png | 第二次换图 |
| S12 | 代际翻译 | img_s12_new.png | 第二次换图（平板沟通场景） |
| S13 | 决策的第三选项 | img_s13_new.png | 第二次换图 |
| S14 | 跨城叙事化关怀 | img_s14.png | 出差酒店场景 |
| S15 | 该不该说话 | img_s15.png | 深夜倒水/独处场景 |

## HTML Files
All in `/root/evans-cards/`, pattern: `sXX_white.html`

## GitHub Release
- `cmyk-v1`: 11张 (S01/S02/S03/S05/S06/S07/S08/S09/S11/S12/S13) — stale images
- `cmyk-v2`: 全15张最新版 — https://github.com/Evenna/evans-home/releases/download/cmyk-v2/evans_cards_cmyk_v2.zip

## Image Swap Pitfall Log
- S07 was initially assigned the wrong image (girl's dorm, which belonged to S08). Corrected when user provided proper "加班男" photo.
- Always confirm image content with user in words — vision analysis is unreliable for these user-uploaded photos.
- `img5.png` was reused across multiple scenes in the first batch — always check `grep src sXX_white.html` before doing `sed -i`.

## Font Paths (this server)
- CJK Black: `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Black.otf`
- CJK Bold: `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Bold.otf`
- CJK Regular: `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Regular.otf`
- Latin Serif: `/root/evans-cards/fonts/liberation-fonts-ttf-2.1.5/LiberationSerif-*.ttf`

## CMYK Output Specs (cmyk-v2)
- Source: 4× Puppeteer screenshot (deviceScaleFactor:4, logical viewport 2418×1134)
- Actual PNG: 9672×4536px
- TIFF: CMYK, LZW, 300dpi tag, ~167MB each
- Total zip: ~627MB
