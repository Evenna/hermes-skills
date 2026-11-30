#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert a Chinese academic essay markdown into a clean reading HTML page.

Purpose: the delivery fallback when a DOCX/PDF attachment won't reach the user
over Discord. Result is a single self-contained index.html suitable for
GitHub Pages (drop into a subfolder of Evenna/evans-home, push to main).

Usage:
    python3 md_to_reading_page.py manuscript.md [out.html]

Expected markdown shape (this skill's canonical essay layout):
    # 主标题
    ## ——副标题
    ### 一、节标题
    正文段落 ……[1]
    ### 参考文献
    [1] 作者：《书》，出版社，年，第N页。

Design notes:
  - Serif (Songti/Noto Serif CJK SC) 18px, 2.0 line-height, justified, 2em indent.
  - [n] inline citations become red superscripts; 参考文献 renders as an <ol>.
  - Footer prints the CJK body word count so the user can see which revision it is.
  - NO bold in body (this user forbids **…** in prose) — strips any it finds.
"""
import html
import re
import sys


def esc(x: str) -> str:
    return html.escape(x)


def supnote(txt: str) -> str:
    """Escape text, then turn [n] into <sup class='fn'>[n]</sup>."""
    return re.sub(r"\[(\d+)\]", r'<sup class="fn">[\1]</sup>', esc(txt))


def convert(md_path: str) -> tuple[str, int]:
    md = open(md_path, encoding="utf-8").read()
    # strip any stray markdown bold — this user requires a bold-free body
    md = md.replace("**", "")

    lines = md.split("\n")
    blocks = []          # (kind, text)
    refs = []
    in_refs = False
    title = sub = ""

    for ln in lines:
        s = ln.strip()
        if not s or s == "---":
            continue
        if s.startswith("# "):
            title = s[2:].strip()
            continue
        if s.startswith("## "):
            sub = s[3:].strip()
            continue
        if s.startswith("### "):
            t = s[4:].strip()
            if "参考文献" in t:
                in_refs = True
                blocks.append(("refhead", t))
                continue
            blocks.append(("h3", t))
            continue
        if in_refs:
            refs.append(s)
            continue
        blocks.append(("p", s))

    body = []
    for kind, txt in blocks:
        if kind == "h3":
            body.append(f"<h2>{esc(txt)}</h2>")
        elif kind == "refhead":
            body.append(f'<h2 class="refhead">{esc(txt)}</h2>')
        else:
            body.append(f"<p>{supnote(txt)}</p>")

    ref_html = "\n".join(f"<li>{esc(r)}</li>" for r in refs)
    wc = len(re.findall(r"[\u4e00-\u9fff]",
                        "".join(t for k, t in blocks if k in ("p", "h3"))))

    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
  :root{{--ink:#1a1a1a;--sub:#666;--line:#e5e2dc;--accent:#8a1f1f;--paper:#fbfaf7;}}
  *{{box-sizing:border-box;}}
  html{{-webkit-text-size-adjust:100%;}}
  body{{margin:0;background:var(--paper);color:var(--ink);
    font-family:"Songti SC","SimSun","Noto Serif CJK SC",serif;
    line-height:2.0;font-size:18px;}}
  .wrap{{max-width:760px;margin:0 auto;padding:56px 24px 100px;}}
  .meta{{text-align:center;color:var(--sub);font-size:14px;letter-spacing:.04em;margin-bottom:8px;
    font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;}}
  h1{{text-align:center;font-size:30px;line-height:1.4;margin:.2em 0 .1em;font-weight:700;}}
  .sub{{text-align:center;font-size:19px;color:#444;font-weight:400;margin:0 0 6px;}}
  .fill{{text-align:center;color:#999;font-size:13px;margin-bottom:40px;
    font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;}}
  .rule{{height:1px;background:var(--line);margin:34px 0;}}
  h2{{font-size:20px;margin:40px 0 14px;font-weight:700;color:#111;
    border-left:4px solid var(--accent);padding-left:12px;line-height:1.5;}}
  h2.refhead{{border:none;text-align:center;padding:0;margin-top:56px;}}
  p{{margin:0 0 20px;text-align:justify;text-indent:2em;}}
  sup.fn{{color:var(--accent);font-size:.72em;font-weight:600;padding:0 1px;}}
  ol{{padding-left:1.4em;}}
  ol li{{font-size:14.5px;line-height:1.9;color:#333;margin-bottom:8px;text-align:justify;
    font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;}}
  .foot{{margin-top:60px;text-align:center;color:#aaa;font-size:12px;
    font-family:-apple-system,"PingFang SC",sans-serif;}}
  @media(max-width:560px){{body{{font-size:16.5px;line-height:1.9;}}
    .wrap{{padding:36px 18px 70px;}}h1{{font-size:24px;}}}}
</style>
</head>
<body>
<div class="wrap">
  <div class="meta">读 书 报 告</div>
  <h1>{esc(title)}</h1>
  <p class="sub">{esc(sub.lstrip("—").strip())}</p>
  <div class="fill">姓名：＿＿＿＿＿　　学号：＿＿＿＿＿　　专业：＿＿＿＿＿</div>
  <div class="rule"></div>
  {chr(10).join(body)}
  <ol>
  {ref_html}
  </ol>
  <div class="foot">正文约 {wc} 字</div>
</div>
</body>
</html>"""
    return page, wc


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: md_to_reading_page.py manuscript.md [out.html]")
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "index.html"
    html_out, wc = convert(src)
    open(out, "w", encoding="utf-8").write(html_out)
    print(f"wrote {out} ({len(html_out)} bytes), CJK body chars = {wc}")
