# Chinese course paper / 读书报告 → strict-format PDF

> **PREFER XeLaTeX over HTML/Chromium.** User rejected the Chromium PDF: 「像是HTML随便给我拍的，不像严谨论文排版」. Use `/root/report/build_tex.py` (md → ctexart, fontset=fandol, Liberation Serif Latin): 清华校徽+字标 from `raw.githubusercontent.com/tuna/thuthesis/master/thu-fig-logo.pdf` & `thu-text-logo.pdf` on cover; 页眉「清华大学研究生课程读书报告」+横线; 页脚「— n —」, cover unnumbered; 摘要+关键词 (五号) under title; `\linespread{1.625}` (=Word 小四1.5倍 23.4pt); section 黑体四号; refs in **GB/T 7714** (`[M]//文集: 第2卷. 北京: 人民出版社, 2009: 33-34.`, `[J] 2019(6): 50-57`, `[N]`) via enumerate hanging indent; `\xeCJKsetup{CJKecglue={}}` to kill space between 汉字/数字. Adding 摘要 eats ~200字 → trim body to keep Word count ≤5000. Final file name `题目_姓名.pdf` via URL-encoded Pages link.

Trigger: 「我要pdf，清华这个课程的论文，严格排版」 after the essay exists as markdown. Produce it directly, no format questions.

## Layout spec (Chinese university default)
- A4, margins 上下 25.4mm / 左右 31.7mm (= Word default).
- Cover page (no page number): 学校名 (楷) → 「研究生课程读书报告」(黑) → 题目+副题 → table 课程名称/任课教师/姓名/学号/专业 with underlined values (`text-align-last:justify` on the label cell for 两字/四字 alignment) → date in 汉字 at bottom (二〇二六年十一月).
- Body: 宋体小四 12pt, line-height 1.5, `text-indent:2em`, justify (`text-justify:inter-ideograph`); 总标题 黑体三号 16pt centred, 副题 14pt, 章节 黑体四号 14pt `page-break-after:avoid`; under the title a 楷体 line 姓名/专业/学号.
- Citations `[n]` → `<sup>[n]</sup>`; 参考文献 10.5pt hanging indent (`text-indent:-2em; padding-left:2em`).
- Page number footer "— n —" on body pages only.

## Recipe (Playwright python + pymupdf merge)
1. Parse md: line0 `# 标题`, line2 `## ——副题`, `### ` sections, split on `### 参考文献`.
2. Write TWO html files: `cover.html` and `report_print.html` (same `<style>`).
3. Render cover with `page.pdf(format='A4', prefer_css_page_size=True)` (no footer); body with `display_header_footer=True, header_template='<span></span>', footer_template='<div style="width:100%;text-align:center;font-size:9pt">— <span class="pageNumber"></span> —</div>'` → numbering starts at 1 on first body page.
4. Merge: `d=pymupdf.open(cover); d.insert_pdf(pymupdf.open(body)); d.set_metadata({...}); d.save(out)`.
5. Launch with `executable_path=` the local chromium (find under ~/.cache/ms-playwright).
Script kept at `/root/report/build_pdf.py` (reads `manifesto_report.md`) — copy and change paths/cover fields.

## Fonts
Fandol (FandolSong/Hei/Kai) and Noto CJK both installed; Chromium embeds them as Type3 either way — fine for viewing/printing. Latin = Times New Roman → Liberation Serif.

## Verify
- `pymupdf` page count, per-page first/last block text (no orphan headings at page bottom), CJK count of body.
- Push to Pages, wait ~70s, compare md5 of online vs local for both pdf and docx.

## Reply
Flag inferred cover fields (课程名 guessed from course intro; teacher name appearing on cover when user asked to keep it out of body text). Offer to remove.
