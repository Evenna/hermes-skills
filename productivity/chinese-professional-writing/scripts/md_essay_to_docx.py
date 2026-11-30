#!/usr/bin/env python3
"""Markdown course essay (with [^id] footnotes + '### 参考文献' section) -> submission-grade DOCX.

Usage: python3 md_essay_to_docx.py essay.md out.docx

- A4, L/R 3.17cm, T/B 2.54cm; body 宋体 12pt 1.5x, first-line indent 2 chars
- '# ' title 黑体18 centered; '## ' subtitle 黑体14 centered; '> ' author line 楷体10.5 centered
- '### ' section 黑体14 bold; '#### ' subsection 黑体12 bold
- [^id] renumbered by FIRST APPEARANCE -> superscript [n]; refs printed in that order
- Prints integrity check: missing defs (cited but undefined) and unused defs (dangling)
"""
import re, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

src_path, out = sys.argv[1], sys.argv[2]
src = open(src_path, encoding='utf-8').read()
body, refs = src.split('### 参考文献', 1)
refmap = dict(re.findall(r'\[\^(\w+)\]:\s*(.+)', refs))
order = []

def num(m):
    k = m.group(1)
    if k not in order:
        order.append(k)
    return f'[{order.index(k)+1}]'

doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = Cm(3.17)
s.top_margin = s.bottom_margin = Cm(2.54)

def font(run, name, size, bold=False):
    run.font.name = name; run.font.size = Pt(size); run.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)

def para(text, name='宋体', size=12, bold=False, align=None, indent=True, sup=True):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format; pf.line_spacing = 1.5; pf.space_after = Pt(0)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    for part in re.split(r'(\[\d+\])', text):
        if not part:
            continue
        r = p.add_run(part); font(r, name, size, bold)
        if sup and re.fullmatch(r'\[\d+\]', part):
            r.font.superscript = True
    return p

for line in body.splitlines():
    line = line.strip()
    if not line or line == '---' or re.match(r'\[\^\w+\]:', line):
        continue
    line = re.sub(r'\[\^(\w+)\]', num, line)
    if line.startswith('# '):
        para(line[2:], '黑体', 18, True, WD_ALIGN_PARAGRAPH.CENTER, False)
    elif line.startswith('## '):
        para(line[3:], '黑体', 14, False, WD_ALIGN_PARAGRAPH.CENTER, False)
    elif line.startswith('> '):
        para(line[2:], '楷体', 10.5, False, WD_ALIGN_PARAGRAPH.CENTER, False)
    elif line.startswith('#### '):
        para(line[5:], '黑体', 12, True, indent=False)
    elif line.startswith('### '):
        para(line[4:], '黑体', 14, True, indent=False)
    else:
        para(line)

para('参考文献', '黑体', 14, True, indent=False)
for i, k in enumerate(order):
    if k in refmap:
        para(f'[{i+1}] ' + refmap[k], '宋体', 10.5, indent=False, sup=False)
doc.save(out)
print('refs', len(order), 'missing', [k for k in order if k not in refmap],
      'unused', sorted(set(refmap) - set(order)))
