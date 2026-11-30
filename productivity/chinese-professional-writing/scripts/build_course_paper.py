#!/usr/bin/env python3
"""Submission-ready Chinese course paper: one source -> cover page + paper.html + paper.pdf + paper.docx.

Usage: python3 build_course_paper.py paper.md OUTDIR
Source format (plain text, NO markdown bold, NO '#'-leaking previews):
  TITLE: 主标题
  SUBTITLE: ——副标题
  ABSTRACT: 摘要一段
  KEYWORDS: 词1；词2；词3
  INFO: 课程名称=学术基本要素系列讲座（80800001）
  INFO: 院　　系=美术学院信息艺术设计系
  INFO: 姓　　名=张一文
  INFO: 学　　号=2026213128
  INFO: 提交日期=2026 年 11 月
  AUTHOR: 张一文（美术学院信息艺术设计系，学号 2026213128）
  # 一、一级标题
  ## 1.1 二级标题
  正文段落，引用写 [@id]（按首次出现自动编号成上标 [n]）
  REFS:
  id: GB/T 7714 格式条目 ……[J]. 刊名, 年, 卷(期): 页.
Output: cover page (清华大学 / 课程论文 / 题目 / 填好的信息表), title+author+摘要+关键词,
numbered headings, 宋体12pt 1.5/1.8 行距 首行缩进, 页码 (cover unnumbered), 参考文献 hanging indent.
Asserts every [@id] has a ref and no ref is unused. Prints body CJK char count.
"""
import re, sys, html, pathlib
from playwright.sync_api import sync_playwright
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION

CHROME = '/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome'
srcp, D = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True)
head, refs_txt = srcp.read_text(encoding='utf-8').split('REFS:')
refmap = dict(re.findall(r'^(\w+):\s*(.+)$', refs_txt, re.M))
meta = dict(re.findall(r'^(TITLE|SUBTITLE|ABSTRACT|KEYWORDS|AUTHOR):\s*(.+)$', head, re.M))
INFO = [tuple(x.split('=', 1)) for x in re.findall(r'^INFO:\s*(.+)$', head, re.M)]
INFO.insert(1, ('论文题目', meta['TITLE']))
body = [l.strip() for l in head.splitlines()
        if l.strip() and not re.match(r'^(TITLE|SUBTITLE|ABSTRACT|KEYWORDS|AUTHOR|INFO):', l)]
order = []
for l in body:
    for k in re.findall(r'\[@(\w+)\]', l):
        if k not in order: order.append(k)
assert all(k in refmap for k in order), [k for k in order if k not in refmap]
assert set(refmap) == set(order), ('unused/missing', set(refmap) ^ set(order))
n = lambda k: order.index(k) + 1

# ---------- HTML -> PDF ----------
hi = lambda t: re.sub(r'\[@(\w+)\]', lambda m: f'<sup>[{n(m.group(1))}]</sup>', html.escape(t))
parts = [f'<h2>{hi(l[2:])}</h2>' if l.startswith('# ') else f'<h3>{hi(l[3:])}</h3>' if l.startswith('## ')
         else f'<p>{hi(l)}</p>' for l in body]
CSS = """@page{size:A4;margin:25mm}body{font-family:"Noto Serif CJK SC",serif;font-size:12pt;line-height:1.8;margin:0}
.cover{height:247mm;display:flex;flex-direction:column;align-items:center;text-align:center;page-break-after:always}
.cover .school{font-size:30pt;letter-spacing:12pt;font-weight:700;margin-top:28mm}
.cover .kind{font-family:"Noto Sans CJK SC";font-size:22pt;letter-spacing:6pt;margin-top:14mm}
.cover .t{font-family:"Noto Sans CJK SC";font-size:18pt;font-weight:700;margin-top:26mm}.cover .st{font-size:13pt;margin-top:4mm}
.cover table{margin-top:26mm;border-collapse:collapse;font-size:14pt}.cover td{padding:6pt 0}
.cover td.k{text-align:right;padding-right:6pt;white-space:nowrap}.cover td.v{text-align:center;border-bottom:1px solid #000;min-width:92mm;padding:6pt 12pt}
h1{font-family:"Noto Sans CJK SC";font-size:18pt;text-align:center;margin:0 0 4pt}.sub{text-align:center;font-size:13pt;margin-bottom:10pt}
.author{text-align:center;font-size:10.5pt;margin-bottom:16pt}.abs{font-size:10.5pt;line-height:1.7;text-indent:0!important}
.abs b{font-family:"Noto Sans CJK SC"}h2{font-family:"Noto Sans CJK SC";font-size:14pt;margin:20pt 0 8pt;page-break-after:avoid}
h3{font-family:"Noto Sans CJK SC";font-size:12pt;margin:12pt 0 6pt;page-break-after:avoid}p{text-indent:2em;margin:0;text-align:justify}
sup{font-size:.7em;line-height:0}.refs ol{list-style:none;padding:0;font-size:10.5pt;line-height:1.6}
.refs li{padding-left:2.6em;text-indent:-2.6em;margin-bottom:3pt}.refs .n{display:inline-block;width:2.6em;text-indent:0}"""
info_html = ''.join(f'<tr><td class="k">{k}：</td><td class="v">{html.escape(v)}</td></tr>' for k, v in INFO)
refs_html = ''.join(f'<li><span class="n">[{i+1}]</span>{html.escape(refmap[k])}</li>' for i, k in enumerate(order))
page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{meta['TITLE']}</title><style>{CSS}</style></head><body>
<div class="cover"><div class="school">清华大学</div><div class="kind">课 程 论 文</div><div class="t">{meta['TITLE']}</div>
<div class="st">{meta.get('SUBTITLE','')}</div><table>{info_html}</table></div>
<h1>{meta['TITLE']}</h1><div class="sub">{meta.get('SUBTITLE','')}</div><div class="author">{meta.get('AUTHOR','')}</div>
<p class="abs"><b>摘　要：</b>{html.escape(meta['ABSTRACT'])}</p><p class="abs"><b>关键词：</b>{meta['KEYWORDS']}</p>
{''.join(parts)}<div class="refs"><h2>参考文献</h2><ol>{refs_html}</ol></div></body></html>"""
(D/'paper.html').write_text(page, encoding='utf-8')
FOOT = '<div style="width:100%;font-size:9pt;text-align:center"><span class="pageNumber"></span></div>'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME); pg = b.new_page()
    pg.goto('file://' + str(D/'paper.html'), wait_until='networkidle')
    pg.pdf(path='/tmp/_cover.pdf', prefer_css_page_size=True, page_ranges='1')
    pg.evaluate("document.querySelector('.cover').remove()")  # body printed separately -> page numbers start at 1
    pg.pdf(path='/tmp/_body.pdf', prefer_css_page_size=True, display_header_footer=True,
           header_template='<div></div>', footer_template=FOOT)
    b.close()
import pymupdf
out = pymupdf.open('/tmp/_cover.pdf'); out.insert_pdf(pymupdf.open('/tmp/_body.pdf'))
out.set_metadata({'title': meta['TITLE']}); out.save(str(D/'paper.pdf'))

# ---------- DOCX ----------
doc = Document(); s = doc.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = Cm(3.17); s.top_margin = s.bottom_margin = Cm(2.54)
def run(p, t, font='宋体', size=12, bold=False, sup=False):
    r = p.add_run(t); r.font.size = Pt(size); r.bold = bold; r.font.superscript = sup
    r.font.name = 'Times New Roman'; r._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), font)
def para(align=None, indent=False, ls=1.5, before=0, after=0):
    p = doc.add_paragraph(); f = p.paragraph_format; f.line_spacing = ls; f.space_before = Pt(before); f.space_after = Pt(after)
    if indent: f.first_line_indent = Pt(24)
    if align is not None: p.alignment = align
    return p
C = WD_ALIGN_PARAGRAPH.CENTER
run(para(C, before=60), '清 华 大 学', '黑体', 32, True); run(para(C, before=24), '课 程 论 文', '黑体', 24)
run(para(C, before=72), meta['TITLE'], '黑体', 18, True); run(para(C, before=6), meta.get('SUBTITLE', ''), '宋体', 14)
for _ in range(3): para()
tbl = doc.add_table(rows=len(INFO), cols=2); tbl.alignment = 1
for i, (k, v) in enumerate(INFO):
    a, c = tbl.rows[i].cells; a.width, c.width = Cm(3.2), Cm(9)
    pa = a.paragraphs[0]; pa.alignment = WD_ALIGN_PARAGRAPH.RIGHT; run(pa, k + '：', size=14)
    pb = c.paragraphs[0]; pb.alignment = C; run(pb, v, size=14 if len(v) < 20 else 12)
    bd = OxmlElement('w:tcBorders'); bt = OxmlElement('w:bottom')
    for kk, vv in (('w:val', 'single'), ('w:sz', '6'), ('w:color', '000000')): bt.set(qn(kk), vv)
    bd.append(bt); c._tc.get_or_add_tcPr().append(bd)
sec = doc.add_section(WD_SECTION.NEW_PAGE); sec.footer.is_linked_to_previous = False
fp = sec.footer.paragraphs[0]; fp.alignment = C; r = fp.add_run()
for tag, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
    e = OxmlElement('w:fldChar' if tag else 'w:instrText')
    if tag: e.set(qn('w:fldCharType'), tag)
    else: e.set(qn('xml:space'), 'preserve'); e.text = txt
    r._r.append(e)
pgn = OxmlElement('w:pgNumType'); pgn.set(qn('w:start'), '1'); sec._sectPr.append(pgn)
# NOTE: cover section still shows no footer because only the body section got a PAGE field.
run(para(C, after=4), meta['TITLE'], '黑体', 18, True); run(para(C, after=6), meta.get('SUBTITLE', ''), size=14)
run(para(C, after=12), meta.get('AUTHOR', ''), '楷体', 10.5)
p = para(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; run(p, '摘　要：', '黑体', 10.5, True); run(p, meta['ABSTRACT'], size=10.5)
p = para(after=12); run(p, '关键词：', '黑体', 10.5, True); run(p, meta['KEYWORDS'], size=10.5)
for l in body:
    if l.startswith('# '):
        p = para(before=12, after=6); run(p, l[2:], '黑体', 14, True); p.paragraph_format.keep_with_next = True
    elif l.startswith('## '):
        p = para(before=6, after=3); run(p, l[3:], '黑体', 12, True); p.paragraph_format.keep_with_next = True
    else:
        p = para(indent=True); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for seg in re.split(r'(\[@\w+\])', l):
            m = re.fullmatch(r'\[@(\w+)\]', seg)
            if m: run(p, f'[{n(m.group(1))}]', sup=True)
            elif seg: run(p, seg)
run(para(before=18, after=6), '参考文献', '黑体', 14, True)
for i, k in enumerate(order):
    p = para(ls=1.25); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)
    run(p, f'[{i+1}] ' + refmap[k], size=10.5)
doc.save(str(D/'paper.docx'))
txt = '\n'.join(l for l in body if not l.startswith('#'))
print('body CJK chars', len(re.findall(r'[\u4e00-\u9fff]', txt)), '| refs', len(order), '| out', D)
