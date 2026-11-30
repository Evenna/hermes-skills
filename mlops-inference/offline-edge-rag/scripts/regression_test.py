#!/usr/bin/env python3
"""Regression harness for an offline-edge-rag retriever.

Copy into the project next to retriever.py and edit MUST_REJECT / MUST_HIT for
your domain. Run after EVERY retriever tweak — chasing one query's threshold
silently breaks three others.

Expected: all cases pass. A must-reject case passes when search() returns [].
A must-hit case passes when search() returns >=1 result.
"""
from retriever import KnowledgeBase

# --- edit these two lists for your knowledge base -------------------------
MUST_REJECT = [
    "怎么做红烧肉", "今天股票涨了吗", "iPhone多少钱", "周杰伦是谁", "你喜欢猫吗",
]
MUST_HIT = [
    "宇航员出舱要检查什么", "月球一天多长", "月球上能听到声音吗", "比邻机器人",
    "月球车怎么开", "月球上有水吗", "太空里为什么要一起吃饭", "二氧化碳怎么处理",
    "鹊桥是什么", "月尘危险吗", "为什么月球背面不能直接和地球通信",
    "宇航服为什么不是普通衣服", "月球接待大厅是干嘛的",
]
# -------------------------------------------------------------------------

def main(kb_dir="knowledge_base"):
    kb = KnowledgeBase(kb_dir)
    ok = bad = 0
    for label, queries, want_hit in (
        ("应拒答", MUST_REJECT, False),
        ("应命中", MUST_HIT, True),
    ):
        print("===", label, "===")
        for q in queries:
            h = kb.search(q, top_k=1)
            good = (bool(h) == want_hit)
            ok += good
            bad += (not good)
            tag = "拒答" if not h else f'{h[0][0]:.1f} {h[0][1].get("subtopic","")}'
            print(f'  {"OK " if good else "XX "}{q:22s} → {tag}')
    print(f"\n通过 {ok} / {ok + bad}")
    return bad == 0

if __name__ == "__main__":
    import sys
    sys.exit(0 if main(*sys.argv[1:]) else 1)
