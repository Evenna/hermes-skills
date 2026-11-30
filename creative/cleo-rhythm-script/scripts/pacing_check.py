#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pacing_check.py — Cleo 节奏稿打分器

用法:
    python3 pacing_check.py 稿子.txt [--seconds 240] [--chars-per-min 270]

支持 .txt / .md。会自动剔除分镜表行（以 | 开头）、标题行（#）、
画面标注行（含【画面 / ｜画面）、以及 【】 段落头，只统计"要念出来的字"。
"""
import re
import sys
import argparse

CJK = re.compile(r"[\u4e00-\u9fff]")
SENT_SPLIT = re.compile(r"[。！？!?…]+|\.\s")
FILLERS = ["就是", "这个", "其实", "然后就", "那个", "反正", "基本上"]
CONNECTORS = ["但是", "但", "所以", "因为", "结果", "于是", "可是", "而且", "并且"]


def clean_lines(lines):
    out = []
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if s.startswith("|") or s.startswith("#") or s.startswith(">") and "画面" in s:
            continue
        if re.match(r"^[【\[].*[】\]]", s) and ("画面" in s or re.search(r"\d:\d\d", s)):
            continue
        if "画面" in s and s.startswith("｜"):
            continue
        # 去掉行内画面标注 ｜画面 3：xxx｜ 和 【画面...】
        s = re.sub(r"【[^】]*画面[^】]*】", "", s)
        s = re.sub(r"｜[^｜]*｜", "", s)
        s = re.sub(r"^【[^】]*】", "", s)
        if CJK.search(s):
            out.append(s)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--seconds", type=float, default=240.0, help="目标时长（秒），默认 240")
    ap.add_argument("--chars-per-min", type=float, default=270.0)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    raw = open(a.path, encoding="utf-8").read()
    text = "\n".join(clean_lines(raw.splitlines()))
    text = re.sub(r"\s+", "", text)
    n = len(CJK.findall(text))
    if n == 0:
        print("没有找到中文正文，检查文件或清洗规则。")
        sys.exit(2)

    sents = [s for s in SENT_SPLIT.split(text) if CJK.search(s or "")]
    lens = sorted(len(CJK.findall(s)) for s in sents)
    med = lens[len(lens) // 2]
    mean = sum(lens) / len(lens)
    short = sum(1 for x in lens if x <= 10)
    q = text.count("？") + text.count("?")
    you = text.count("你")
    then = len(re.findall(r"然后", text))
    fill = sum(text.count(w) for w in FILLERS)
    conn = {w: text.count(w) for w in CONNECTORS}
    est = n / a.chars_per_min * 60
    short_ratio = 100.0 * short / len(sents)   # 按句数算，不是按字数

    def pct(x):
        return 100.0 * x / n

    rows = []

    def chk(name, val, ok, target, unit=""):
        rows.append((name, f"{val}{unit}", target, "PASS" if ok else "FAIL"))

    chk("字数", n, abs(est - a.seconds) <= a.seconds * 0.12, f"{int(a.chars_per_min*a.seconds/60*0.88)}–{int(a.chars_per_min*a.seconds/60*1.12)}")
    chk("折合时长", f"{est/60:.1f}", abs(est - a.seconds) <= a.seconds * 0.12, f"{a.seconds/60:.1f}±12%", " 分钟")
    chk("句数", len(sents), 70 <= len(sents) <= 85 if a.seconds == 240 else True, "70–85" if a.seconds == 240 else "—")
    chk("中位句长", med, med <= 18, "≤18 字", " 字")
    chk("平均句长", f"{mean:.1f}", mean <= 20, "≤20 字", " 字")
    chk("≤10 字短句占比", f"{short_ratio:.0f}", short_ratio >= 24, "≥24", "%")
    chk("问句数", q, 5 <= q <= 8, "5–7")
    chk("每句一个“你”密度", f"{1000*you/n:.1f}", 3 <= 1000 * you / n <= 25, "4–15", "‰")
    chk("“然后”次数", then, then <= 3, "≤3")
    chk("填充词占比", f"{pct(fill):.2f}", pct(fill) <= 1.5, "≤1.5", "%")
    chk("但是+所以+因为 次数", conn["但是"] + conn["所以"] + conn["因为"],
        conn["但是"] + conn["所以"] + conn["因为"] >= len(sents) * 0.15, "≥句数×0.15")
    chk("最长句", max(lens), max(lens) <= 45, "≤45 字", " 字")

    w = max(len(r[0]) for r in rows)
    print("=" * 62)
    print(f"节奏自查  {a.path}")
    print("=" * 62)
    print(f"{'指标'.ljust(w)}  {'实际':>10}  {'目标':>14}  ")
    print("-" * 62)
    fails = 0
    for name, val, target, st in rows:
        if st == "FAIL":
            fails += 1
        print(f"{name.ljust(w)}  {val:>10}  {target:>14}  {st}")
    print("-" * 62)
    print("连接词分布:", {k: v for k, v in conn.items() if v})
    print(f"结论: {'全部达标 ✓' if fails == 0 else f'{fails} 项不达标，回去改'}")
    if fails and not a.quiet:
        print("\n提示: 字数超了先砍章节，别改句子；问句不够在每章结尾加一个第一人称问句；"
              "短句不够就把长句拆成两句，一句 ≤10 字。")
    sys.exit(0 if fails == 0 else 1)


if __name__ == "__main__":
    main()
