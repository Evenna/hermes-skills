#!/usr/bin/env python3
"""Manta 选题站（https://superfans.mantai.me）只读接入。纯 stdlib。

用法：
  manta.py list [N]              最近更新的稿子（id / 栏目 / 状态 / 标题）
  manta.py get <id|标题关键词>    打印该稿 script（+ notes/tags），--out 文件 可写盘
  manta.py top [N]               已发布视频按 收藏/点赞 排序（看什么题、什么标题跑得好）
  manta.py style                 已发布稿：口播实际字数 vs AI 原稿字数（她录的时候会怎么改）
  manta.py insights [N]          评论分析：观众想看什么 / 哪里没懂 / 纠错（改稿必看）
  manta.py pools                 选题池：栏目定义 + 待研究选题
"""
import json, sys, urllib.request, re

BASE = "https://superfans.mantai.me/api"


def api(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def ws():
    return api("/workspace")


def n_cn(s):
    return len(re.sub(r"\s", "", s or ""))


def latest_metric(w):
    m = {}
    for x in w.get("metrics", []):
        d = x["documentId"]
        if d not in m or x["recordedAt"] > m[d]["recordedAt"]:
            m[d] = x
    return m


def main():
    a = sys.argv[1:] or ["list"]
    cmd = a[0]
    if cmd == "list":
        n = int(a[1]) if len(a) > 1 else 15
        D = sorted(ws()["documents"], key=lambda d: d.get("updatedAt") or "", reverse=True)[:n]
        for d in D:
            print(f'{d["updatedAt"][:10]}  {d["id"][:8]}  {d.get("contentColumn",""):<10} {d["status"]:<9} {n_cn(d.get("script")):>5}字  {d["title"][:46]}')
    elif cmd == "get":
        key = a[1]
        out = a[a.index("--out") + 1] if "--out" in a else None
        D = ws()["documents"]
        hit = [d for d in D if d["id"].startswith(key)] or [d for d in D if key in d["title"]]
        if not hit:
            sys.exit(f"没找到：{key}")
        d = sorted(hit, key=lambda d: d.get("updatedAt") or "", reverse=True)[0]
        body = d.get("script") or ""
        meta = f'# {d["title"]}\n# id={d["id"]} 栏目={d.get("contentColumn")} 状态={d["status"]} 字数={n_cn(body)} 更新={d["updatedAt"][:16]}\n# tags={d.get("tags","")}\n'
        if out:
            open(out, "w").write(body.strip() + "\n")
            open(out.rsplit(".", 1)[0] + ".meta.md", "w").write(meta + "\n## notes\n" + (d.get("notes") or "") + "\n")
            print(meta + f"→ 已写 {out}")
        else:
            print(meta + "\n" + body + "\n\n## notes\n" + (d.get("notes") or "")[:2000])
    elif cmd == "top":
        n = int(a[1]) if len(a) > 1 else 12
        w = ws(); M = latest_metric(w)
        rows = []
        for d in w["documents"]:
            m = M.get(d["id"])
            if m and d.get("status") == "published":
                rows.append((m.get("saves") or 0, m.get("likes") or 0, m.get("comments") or 0, d))
        for s, l, c, d in sorted(rows, key=lambda r: (r[0], r[1]), reverse=True)[:n]:
            print(f'收藏{s:>6} 赞{l:>7} 评{c:>5}  {d.get("publishedAt","")}  {(d.get("publicTitle") or d["title"])[:44]}  {d.get("tags","")[:40]}')
    elif cmd == "style":
        w = ws()
        for d in w["documents"]:
            p = d.get("publishedScript")
            o = d.get("originalAiScript")
            if p and o:
                print(f'AI稿{n_cn(o):>5}字 → 实际口播{n_cn(p):>5}字 ({n_cn(p)/max(1,n_cn(o)):.0%})  {d["title"][:40]}')
    elif cmd == "insights":
        n = int(a[1]) if len(a) > 1 else 12
        d = api("/comment-analysis?compact=1")
        cats = d["summary"]["categories"]
        print("评论分类：" + " / ".join(f'{c["label"]}{c["count"]}' for c in cats if c.get("actionable")))
        for x in d["insights"][:n]:
            print(f'\n[{x.get("kind")}·{x.get("priority","")}] {x["title"]}\n  观众：{x.get("summary","")[:160]}\n  建议：{x.get("action","")[:200]}')
    elif cmd == "pools":
        d = api("/inspiration/pools")
        for p in d["pools"]:
            print(f'[{p["id"]}] {p["name"]}：{p["prompt"]}')
        items = [i for i in d.get("items", []) if i.get("status") == "research"][:15]
        print(f"\n待研究选题 {len(items)} 条（前 15）：")
        for i in items:
            print(" -", (i.get("title") or i.get("name") or json.dumps(i, ensure_ascii=False))[:70])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
