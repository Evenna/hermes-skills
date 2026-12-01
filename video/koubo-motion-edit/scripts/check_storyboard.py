#!/usr/bin/env python3
"""检查分镜 md：11 项缺漏 / 时间码连续 / 语速 / 字卡行长 / 链接是否标了验证。
用法: python3 check_storyboard.py storyboard.md [--curl]   (--curl 会实测每条 http 链接)"""
import re, sys, subprocess
src = open(sys.argv[1], encoding='utf-8').read()
CURL = '--curl' in sys.argv
heads = list(re.finditer(r'^### #(\d+)｜(\d+):(\d+(?:\.\d+)?)[–-](\d+):(\d+(?:\.\d+)?)｜([\d.]+)s｜(\w+)', src, re.M))
errs, warn = [], []
if not heads: sys.exit('没找到镜头卡（标题格式：### #07｜00:21.4–00:25.0｜3.6s｜DEPTH｜…）')
prev_end, modes, tot = None, [], 0
for k, h in enumerate(heads):
    n = h.group(1); a = int(h.group(2)) * 60 + float(h.group(3)); b = int(h.group(4)) * 60 + float(h.group(5)); d = float(h.group(6))
    body = src[h.end(): heads[k + 1].start() if k + 1 < len(heads) else len(src)]
    modes.append(h.group(7)); tot = b
    if abs((b - a) - d) > .15: errs.append(f'#{n} 时间码差 {b-a:.1f}s ≠ 标称 {d}s')
    if prev_end is not None and abs(a - prev_end) > .05: errs.append(f'#{n} 和上一镜不连续（{prev_end:.1f} → {a:.1f}）')
    prev_end = b
    for i in range(1, 12):
        if not re.search(rf'^\s*{i}\.\s*\*\*', body, re.M): errs.append(f'#{n} 缺第 {i} 项')
    m = re.search(r'^\s*1\.\s*\*\*[^*]+\*\*[:：]\s*(.+)$', body, re.M)
    if m:
        vo = re.sub(r'（.*?）', '', m.group(1)); cnt = len(re.findall(r'[\u4e00-\u9fffA-Za-z0-9]', vo))
        if cnt and cnt / d > 5: errs.append(f'#{n} 语速 {cnt/d:.1f} 字/s >5，时长不够')
    kf = re.search(r'^\s*4\.\s*\*\*[^*]+\*\*[:：](.+)$', body, re.M)
    if kf and len(re.findall(r'\d+(?:\.\d+)?s', kf.group(1))) < 3: warn.append(f'#{n} 关键帧少于 3 条')
    for q in re.findall(r'「([^」]+)」', (re.search(r'^\s*6\..+$', body, re.M) or [''])[0]):
        if len(q) > 12: warn.append(f'#{n} 字卡「{q[:14]}…」超 12 字')
for x, y in zip(modes, modes[1:]):
    pass
same = [heads[i + 1].group(1) for i in range(len(modes) - 1) if modes[i] == modes[i + 1]]
if same: warn.append('同版式连用：#' + ' #'.join(same))
full = sum(float(h.group(6)) for h in heads if h.group(7) == 'FULL')
if tot and full / tot > .2: warn.append(f'FULL 占比 {full/tot:.0%} >20%')
links = set(re.findall(r'https?://[^\s)|）]+', src))
if CURL:
    for u in sorted(links):
        c = subprocess.run(['curl', '-s', '-o', '/dev/null', '-L', '-m', '15', '-w', '%{http_code}', u], capture_output=True, text=True).stdout
        if c != '200': errs.append(f'链接 {c}: {u}')
print(f'{len(heads)} 镜 · 总长 {int(tot//60)}:{tot%60:04.1f} · FULL {full/tot:.0%} · 链接 {len(links)} 条' + ('（已实测）' if CURL else '（加 --curl 实测）'))
for e in errs: print('❌', e)
for w in warn: print('⚠️', w)
print('OK' if not errs else f'{len(errs)} 处必须改')
