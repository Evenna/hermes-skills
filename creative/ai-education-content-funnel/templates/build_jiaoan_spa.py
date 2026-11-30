#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert a long jiaoan.md (teaching plans) into a single-file SPA:
   card-grid overview  ->  click a card  ->  full 8-段 lesson detail view.

Copy + retarget SRC/OUT + the MOD_META map + the GitHub Pages URL in esc/deep-link.
Convention it expects in the .md:
  ^# <module title>         module divider (grouping)
  ^## 教案 · 第 N 课 · <t>    a normal lesson  (kind=lesson)
  ^## 实战教学 N · <t>        a hands-on scene (kind=shizhan)
  ### <8 板块...>            lesson body

Verify BEFORE push: serve the mirror dir on a FRESH port (http.server 8811),
browser_navigate there (NOT a port/URL you already hit — stale cache),
browser_console assert openL(N) opens detailView with 8 板块.
"""
import re, json
import markdown

SRC = "/root/evans-home/workbuddy-course/jiaoan.md"     # retarget
OUT = "/root/evans-home/workbuddy-course/jiaoan.html"   # retarget

raw = open(SRC, encoding="utf-8").read()
lines = raw.split("\n")

modules = []; cur_mod = None; cur_lesson = None; buf = []
def flush_lesson():
    global cur_lesson, buf
    if cur_lesson is not None:
        cur_lesson["md"] = "\n".join(buf).strip()
        cur_mod["lessons"].append(cur_lesson)
    cur_lesson = None; buf = []
for i, line in enumerate(lines):
    m1 = re.match(r'^# (.+)$', line); m2 = re.match(r'^## (.+)$', line)
    if m1:
        if i == 0: continue          # skip the top document title
        flush_lesson()
        cur_mod = {"title": m1.group(1).strip(), "lessons": []}
        modules.append(cur_mod); continue
    if m2 and cur_mod is not None:
        flush_lesson(); cur_lesson = {"title": m2.group(1).strip()}; buf = []; continue
    if cur_lesson is not None: buf.append(line)
flush_lesson()

# merge 模块七上/下 (author chunked one logical module to dodge write_file limits)
merged = []
for mod in modules:
    if "高频痛点实战全解" in mod["title"]:
        if merged and merged[-1].get("_sz"):
            merged[-1]["lessons"].extend(mod["lessons"]); continue
        mod = {"title": "模块七 · 高频痛点实战全解 — 讲师教案", "lessons": list(mod["lessons"]), "_sz": True}
    merged.append(mod)
modules = merged

def parse_meta(les):
    t = les["title"]
    m = re.search(r'第\s*(\d+)\s*课\s*·\s*(.+)$', t)
    if m:
        les.update(kind="lesson", no=int(m.group(1)), short=m.group(2).strip(), label=f"第 {m.group(1)} 课")
    else:
        m2 = re.search(r'实战教学\s*(\d+)\s*·\s*(.+)$', t)
        if m2:
            les.update(kind="shizhan", no=int(m2.group(1)), short=m2.group(2).strip(), label=f"实战 {m2.group(1)}")
        else:
            les.update(kind="other", no=0, short=t.replace("教案 · ", ""), label="")
    md = les.get("md", "")
    dur = ""
    mins = re.findall(r'（\s*约?\s*(\d+)\s*分钟', md)
    if mins: dur = f"约 {sum(int(x) for x in mins)} 分钟"
    les["dur"] = dur
    summ = ""
    mm = re.search(r'###\s*二、导入[^\n]*\n+([^\n#>].+)', md)
    if mm: summ = re.sub(r'[*`>#]', '', mm.group(1)).strip()
    summ = re.split(r'[。！？!?]', summ)[0]
    if summ and not summ.endswith("。"): summ += "。"
    les["summary"] = summ[:60]
    return les

all_lessons = []
for mod in modules:
    for les in mod["lessons"]:
        parse_meta(les)
        les["html"] = markdown.markdown(les.get("md", ""), extensions=['tables','fenced_code'])
        all_lessons.append(les)

MOD_META = {   # RETARGET per product: substring -> (emoji, short name, one-line desc)
    "入门筑基": ("🚀", "入门筑基", "认识智能体、装好用起来、跑通第一个任务"),
    "办公实战": ("📊", "办公实战", "Word/Excel/PPT、数据分析、文件处理、会议、调研"),
    "连接器与技能生态": ("🔌", "连接器 · 技能生态", "打通工具、装 Skill、造 Skill、知识系统"),
    "自动化与可靠性": ("⚙️", "自动化 · 可靠性", "定时任务、资讯流水线、稳定性保障"),
    "多 Agent 专家团": ("👥", "多 Agent 专家团", "专家团、多智能体系统、AI 视频团队"),
    "提示词": ("🎓", "提示词 · 落地 · 毕业", "提示词工程、岗位落地、毕业项目"),
    "高频痛点实战全解": ("🔥", "高频痛点实战全解", "12 个真实场景的一步到位打法"),
}
def mod_key(title):
    for k in MOD_META:
        if k in title: return k
    return None

data_mods = []; gid = 0
for mod in modules:
    k = mod_key(mod["title"])
    emoji, name, desc = MOD_META.get(k, ("📘", mod["title"], ""))
    lessons_out = []
    for les in mod["lessons"]:
        lessons_out.append({"gid": gid, "no": les["no"], "label": les["label"],
            "short": les["short"], "summary": les["summary"], "dur": les["dur"],
            "kind": les["kind"], "html": les["html"], "full_title": les["title"]})
        gid += 1
    data_mods.append({"emoji": emoji, "name": name, "desc": desc, "lessons": lessons_out})

n_lesson = sum(1 for l in all_lessons if l["kind"] == "lesson")
n_sz = sum(1 for l in all_lessons if l["kind"] == "shizhan")
payload = json.dumps(data_mods, ensure_ascii=False)

# TPL: full dark-theme two-view SPA. See the shipped jiaoan.html for the complete
# CSS/JS. Key JS contract: MODS json -> FLAT list; openL(gid) fills #article with
# .dtag breadcrumb + <h1> + lesson.html, toggles #listView.off / #detailView.on,
# scrollTo(0,0), location.hash='k'+gid; showList() reverses; go(±1) prev/next;
# load handler parses #k<N> deep-link; keydown ←/→/Esc. Cards: onclick="openL(gid)".
# DETAIL VIEW = two columns: sticky left .dside TOC (build from MODS: one
#   <a id="nav-{gid}" href="#k{gid}" onclick="event.preventDefault();openL({gid})">
#   per lesson, grouped by module) + right .dmain #article. openL ALSO: clear
#   .active on all .dside a, add .active to #nav-{gid}, na.scrollIntoView({block:'nearest'}).
#   .dside: top:53px;height:calc(100vh - 53px);overflow-y:auto; hide under ~900px.
#   (Sidebar is the user's explicit follow-up ask "左侧可以点击跳转" — build it in.)
TPL = open("/root/evans-home/workbuddy-course/_jiaoan_spa_tpl.html", encoding="utf-8").read() \
      if False else "<!-- inline the full template here; see skill notes -->__PAYLOAD__ __NLESSON__ __NSZ__"

out = (TPL.replace("__PAYLOAD__", payload)
          .replace("__NLESSON__", str(n_lesson)).replace("__NSZ__", str(n_sz)))
open(OUT, "w", encoding="utf-8").write(out)
print("OK bytes:", len(out), "| modules:", len(data_mods), "| lessons:", n_lesson, "| shizhan:", n_sz)
