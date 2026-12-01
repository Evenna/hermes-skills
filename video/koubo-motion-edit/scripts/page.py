#!/usr/bin/env python3
"""page.py — 生成「详细分镜 + 样片」网页（每镜 4 帧条 / 字数语速 / 转场 / 音效打点可试听）

用法（在工程根目录，先跑过 strips.js 和 mix.py）：
  python3 page.py                    # 输出到 ./site（配置里没写 siteDir 时）
  python3 page.py --out /tmp/x       # 指定输出目录
配置读工程根目录的 koubo.config.json：
  {"title": "...", "slug": "...", "mp4": "out.mp4", "width": 1080, "height": 1920,
   "repo": "user/repo", "branch": "main", "sitePath": "<slug>", "pagesUrl": "https://user.github.io/repo"}
依赖：Pillow。
"""
import argparse, json, html, os
from collections import Counter
from PIL import Image

CFG = json.load(open("koubo.config.json")) if os.path.exists("koubo.config.json") else {}
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=CFG.get("siteDir") or "site")
ap.add_argument("--mp4", default=CFG.get("mp4") or "out.mp4")
ap.add_argument("--title", default=CFG.get("title") or "口播动画")
ap.add_argument("--width", type=int, default=CFG.get("width") or 1080)
ap.add_argument("--height", type=int, default=CFG.get("height") or 1920)
A = ap.parse_args()
out = A.out
os.makedirs(out + "/st", exist_ok=True)
S = json.load(open("shots.json"))
W, H_ = A.width, A.height
tw_, th_ = (360, 640) if H_ > W else (640, 360)
sw_, sh_ = (180, 320) if H_ > W else (320, 180)

for i in range(len(S)):
    Image.open(f"stills/s{i + 1:02d}.jpg").resize((tw_, th_)).save(f"{out}/st/s{i + 1:02d}.jpg", quality=80)
    for k in range(4):
        Image.open(f"strips/s{i + 1:02d}_{k}.jpg").resize((sw_, sh_)).save(f"{out}/st/s{i + 1:02d}_{k}.jpg", quality=74)

CUE = {}
if os.path.exists("audio/cue.tsv"):
    for ln in open("audio/cue.tsv").read().splitlines()[1:]:
        a, b, c, d = ln.split("\t")
        CUE.setdefault(int(a), []).append((float(b.strip().rstrip("s")), c, d))

SFXN = {"s1125": "Typewriter soft click", "s2568": "Cool interface click", "s2182": "Wood hard hit",
        "s2857": "Gear fast lock tap", "s1120": "Modern click box check", "s2354": "Message pop alert",
        "s2595": "Small electric glitch", "s946": "Wrong answer fail", "s2867": "Confirmation tone",
        "s2299": "Short bass hit", "s2946": "Virtual quick glitch", "s2859": "Lock click", "s166": "Fast small sweep",
        "s933": "Bell notification", "s1464": "Quick swoosh accent", "s333": "Doorbell single press",
        "s2870": "Correct answer tone", "s2300": "Knocking sub bass", "s2303": "Futuristic bass hit",
        "s1031": "Glitch short", "s2852": "Lock", "s2585": "Light switch tap"}
POS = ["入场", "1/3", "2/3", "出场前"]
MODES = {"TALK": ("口播全屏", "人居中，头顶空墙放日期、编号、图标；字卡只放头顶两侧，绝不压脸。", "#7FB2FF"),
         "DEPTH": ("字在人身后", "人物抠像放最前，背景压暗虚化，大字 / 玻璃卡片夹在背景与人之间。用于开场点名、金句。", "#E5673F"),
         "LOW": ("人在下半屏", "口播窗口下沉；上半屏放图解。", "#E9B44C"),
         "PIP": ("图解全屏 + 小窗", "口播缩进圆角小窗，图解占满。用于信息量大的界面 / 流程。", "#8FD3B4"),
         "FULL": ("纯动画 / 实拍 B", "人不出现，人声继续。冷开场、转折、金句屏和俯拍桌面镜头用。", "#F2EDE4")}
cnt = Counter(s["mode"] for s in S)
tot = S[-1]["t0"] + S[-1]["dur"]
dur = {k: sum(s["dur"] for s in S if s["mode"] == k) for k in MODES}
bar = "".join(f'<div style="flex:{s["dur"]};background:{MODES[s["mode"]][2]}" title="{s["i"] + 1:02d} {s["mode"]}"></div>' for s in S)
leg = "".join(f'<div class=lg><span class=sw style="background:{v[2]}"></span><div><b style="color:{v[2]}">{k} · {v[0]}</b><br><span class=d2>{v[1]}</span></div></div>' for k, v in MODES.items())
E = html.escape
rows, lastch, ncue = [], "", 0
for s in S:
    i, t, m = s["i"], s["t0"], s["mode"]
    tc = f"{int(t // 60):02d}:{t % 60:05.2f}"
    if s["ch"] != lastch:
        rows.append(f'<tr><td colspan=2 class=chh>{E(s["ch"])}</td></tr>')
        lastch = s["ch"]
    vo = E(s["vo"]) if not s["vo"].startswith("（") else "<span class=d2>" + E(s["vo"]) + "</span>"
    nchar = 0 if s["vo"].startswith("（") else len([c for c in s["vo"] if "\u4e00" <= c <= "\u9fff" or c.isalnum()])
    spd = f'{nchar} 字 · {nchar / s["dur"]:.1f} 字/秒' if nchar else "无人声"
    K = "".join(f"<li>{E(str(x))}</li>" for x in s["K"])
    U = s["U"]
    mats = []
    if U.get("vid"):
        mats.append("实拍素材 " + "、".join(f'<a href="src/seq/{v}/001.jpg" target=_blank>{v}</a>' for v in U["vid"]))
    if U.get("ill"):
        mats.append("线性图标（lucide）" + "、".join(E(k) for k in U["ill"]))
    if s.get("src"):
        mats.append(E(s["src"]))
    cs = sorted(CUE.get(i + 1, []))
    ncue += len(cs)
    sfx = "<br>".join(
        f'<span class=mono>{max(0, x - t):4.1f}s</span> {E(c)} → <a href="src/audio/{d}.mp3" target=_blank>{d}</a> <span class=d2>{SFXN.get(d, "")}</span>'
        for x, c, d in cs)
    fr = [.12, .38, .64, .9]
    strip = "".join(
        f'<figure><img src="st/s{i + 1:02d}_{k}.jpg" loading=lazy onclick="v.currentTime={t + min(s["dur"] * f, s["dur"] - .2):.2f};v.play();scrollTo(0,0)"><figcaption>{POS[k]} {min(s["dur"] * f, s["dur"] - .2):.1f}s</figcaption></figure>'
        for k, f in enumerate(fr))
    nxt = S[i + 1].get("tin", "cut") if i + 1 < len(S) else "黑场淡出"
    rows.append(f'''<tr><td class=n>{i + 1:02d}<br><span class=d2>{tc}<br>{s["dur"]:.1f}s</span></td>
<td><div class=strip>{strip}</div>
<span class=tag style="border-color:{MODES[m][2]};color:{MODES[m][2]}">{m} · {MODES[m][0]}</span> <a class=pl href="src/player.html?t={t:.2f}" target=_blank>▶ 从这镜实时播放</a>
<div class=vo>{vo}</div><div class=d2>口播 {spd} · 入：{s.get("tin") or "cut"} · 出：{nxt}</div>
<dl><dt>景别 / 版式</dt><dd>{E(s.get("L", ""))}</dd>
<dt>关键帧（镜内秒）</dt><dd><ul>{K}</ul></dd>
<dt>字卡</dt><dd>{E(s.get("T", ""))}</dd>
<dt>声音设计</dt><dd>{E(s.get("snd", ""))}</dd>
<dt>音效打点</dt><dd>{sfx or '<span class=d2>无音效，只留配乐 / 人声</span>'}</dd>
<dt>素材</dt><dd>{"<br>".join(mats) or "—"}</dd>
<dt>拍摄 / 注意</dt><dd>{E(s.get("tip", ""))}</dd></dl></td></tr>''')

repo, branch, site_path = CFG.get("repo", ""), CFG.get("branch", "main"), CFG.get("sitePath", "")
src_link = (f' · <a href="https://github.com/{repo}/tree/{branch}/{site_path}/src">GitHub 源码目录</a>' if repo else "")
depth = " ".join(f'#{s["i"] + 1:02d}' for s in S if s["mode"] == "DEPTH")
full = " ".join(f'#{s["i"] + 1:02d}' for s in S if s["mode"] == "FULL")
off = " ".join(f'#{s["i"] + 1:02d}' for s in S if (s.get("bgm") or "") == "off")
tips = CFG.get("shootTips") or ["口播建议竖屏/横屏 4K，人居中，头顶留出放字卡的空墙，背景深色干净。",
                                "要抠像的「字在人身后」镜，头发边缘越清楚越好。"]
notes = "<br>".join("· " + E(x) for x in tips)
if depth:
    notes += f"<br>· 「字在人身后」{depth} 要抠像。"
if full:
    notes += f"<br>· 纯动画 / 实拍 B：{full}。"
if off:
    notes += f"<br>· 配乐在这几处全停留白：{off}，对应的停顿别剪掉。"

H = f'''<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{E(A.title)} · 详细分镜与样片</title><style>
body{{margin:0;background:#0D0E11;color:#F2EDE4;font:15px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}}a{{color:#7FB2FF}}
.w{{max-width:1100px;margin:0 auto;padding:32px 20px 80px}}h1{{font-size:28px;margin:0 0 6px}}h2{{font-size:20px;margin:34px 0 10px}}.d2{{color:rgba(242,237,228,.55);font-size:13px}}
.top{{display:flex;gap:24px;align-items:flex-start;flex-wrap:wrap}}video{{width:{'360px' if H_ > W else '100%'};max-width:100%;aspect-ratio:{W}/{H_};border-radius:10px;background:#000}}.top>div{{flex:1;min-width:280px}}
.lg{{display:flex;gap:14px;align-items:center;margin:10px 0}}.sw{{width:14px;height:24px;border-radius:3px;flex:none}}.tl{{display:flex;height:16px;border-radius:3px;overflow:hidden;gap:1px;margin:8px 0}}
.box{{background:rgba(242,237,228,.05);padding:14px 18px;border-radius:6px;margin-top:14px}}
table{{width:100%;border-collapse:collapse;margin-top:10px}}td{{border-top:1px solid rgba(242,237,228,.12);padding:18px 10px;vertical-align:top}}
td.chh{{font-weight:800;font-size:18px;color:#E9B44C;padding-top:30px}}td.n{{font:700 22px/1.3 monospace;width:70px}}
.strip{{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}}.strip figure{{margin:0}}.strip img{{width:130px;border-radius:6px;cursor:pointer;display:block}}.strip figcaption{{font:11px monospace;color:rgba(242,237,228,.5);text-align:center;margin-top:3px}}
.mono{{font-family:monospace;color:#E9B44C}}.pl{{font-size:12px;margin-left:8px}}.vo{{font-weight:700;font-size:18px;margin:8px 0 2px}}ul{{margin:0;padding-left:18px}}
dl{{margin:10px 0 0;display:grid;grid-template-columns:110px 1fr;gap:6px 12px}}dt{{color:rgba(242,237,228,.5);font-size:13px}}dd{{margin:0;color:rgba(242,237,228,.88)}}
.tag{{display:inline-block;border:1px solid;border-radius:20px;padding:0 10px;font-size:12px;font-weight:700}}
@media(max-width:760px){{.strip img{{width:72px}}dl{{grid-template-columns:1fr}}}}</style><div class=w>
<h1>{E(A.title)}</h1>
<div class=d2>{len(S)} 镜 · {int(tot // 60)}:{int(tot % 60):02d} · {W}×{H_} 25fps · FDE 暗色高级风 · 配乐 + 音效已混入 · 字幕已烧入</div>
<div class=top><video id=v src="{E(A.mp4)}" controls playsinline preload=metadata></video><div>
<div class=box><b>源代码</b>：<a href="src/player.html">在线实时预览（直接跑源码，可拖进度）</a>{src_link}</div>
<div class=box><b>声音</b>：配乐一首贯穿，按段落推拉（冷开场低铺 → 关键句前全停 → 金句抬起 → 结尾淡出）；音效 {ncue} 个打点，每个都能点开试听。<a href="src/audio/cue.tsv">完整音效打点表</a></div>
<div class=box><b>怎么看</b>：每镜 <b>4 张关键帧图</b>（入场 / 1/3 / 2/3 / 出场前，点图跳到成片对应秒）、口播字数与语速、入/出转场，以及景别版式、关键帧动作、字卡、声音设计、音效打点、素材、拍摄注意。</div>
</div></div>
<h2>五种版式</h2>{leg}
<h2>全片版式时间线</h2><div class=tl>{bar}</div><div class=d2>能看到脸 {dur["TALK"] + dur["DEPTH"] + dur["LOW"]:.0f}s · 小窗 {dur["PIP"]:.0f}s · 纯动画/实拍 B {dur["FULL"]:.0f}s</div>
<div class=box><b>拍口播时注意</b><br>{notes}</div>
<h2>逐镜分镜（{len(S)} 镜）</h2><table>{"".join(rows)}</table></div>'''
open(out + "/index.html", "w").write(H)
print("page ok", dict(cnt), ncue, "cues", round(tot, 1), "s →", out + "/index.html")