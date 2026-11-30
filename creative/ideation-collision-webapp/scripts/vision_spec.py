#!/usr/bin/env python3
"""Get a per-element build spec from a reference image via the Venus (multimodal) gateway.

Why this exists: PNGs can't be read with read_file (binary) or seen in a browser snapshot (empty).
The profile's main model runs on Venus and is multimodal (supports_vision: true), so we POST the
image as a base64 data URL and ask for a precise, buildable spec. Use when the user demands a page
look "一模一样" as a reference image.

Usage:  python3 vision_spec.py /path/to/reference.png
Config: reads endpoint + key from the active profile config.yaml (provider: custom:venus).
        Override with env VENUS_URL / VENUS_KEY / VENUS_MODEL if needed.
"""
import base64, json, os, sys, urllib.request, glob

def load_venus():
    url = os.environ.get("VENUS_URL")
    key = os.environ.get("VENUS_KEY")
    model = os.environ.get("VENUS_MODEL", "claude-opus-4-8")
    if url and key:
        return url, key, model
    # fall back to profile config.yaml
    import re
    cfgs = glob.glob(os.path.expanduser("~/.hermes/profiles/*/config.yaml"))
    for cfg in cfgs:
        txt = open(cfg).read()
        if "venus" not in txt.lower():
            continue
        # crude grabs; adjust key names to your config if different
        u = re.search(r"base_url:\s*['\"]?([^\s'\"]+)", txt)
        k = re.search(r"api_key:\s*['\"]?([^\s'\"]+)", txt)
        m = re.search(r"model:\s*['\"]?([^\s'\"]+)", txt)
        if u and k:
            return (u.group(1).rstrip("/") + "/chat/completions",
                    k.group(1), (m.group(1) if m else model))
    raise SystemExit("Set VENUS_URL and VENUS_KEY env vars (couldn't parse config.yaml).")

def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: vision_spec.py <reference.png>")
    img = sys.argv[1]
    url, key, model = load_venus()
    b64 = base64.b64encode(open(img, "rb").read()).decode()
    prompt = (
        "你是UI还原工程师。只依据这张参考图，给我一份可直接照着写代码的视觉规格说明书，"
        "用中文、分条、尽量精确：\n"
        "1) 背景色(hex)与整体色板(主色/点缀色 hex)\n"
        "2) 布局分区(几栏/对称否/各区放什么/留白程度)\n"
        "3) 中心主体物件的具体形态(是什么物体、材质、颜色、手柄/装饰、里面有什么)\n"
        "4) 左右两侧元素的形状语言(圆/方/圆角)与主题分工\n"
        "5) 顶部标题/导航结构、角标文字\n"
        "6) 任何装饰元素(箭头/弧线/序号/分隔线)\n"
        "7) 字体气质(衬线/无衬线/大小关系)\n"
        "不要泛泛而谈，给出能照抄的具体值。"
    )
    body = {
        "model": model, "max_tokens": 1500, "temperature": 0.2,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
        ]}],
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    resp = json.loads(urllib.request.urlopen(req, timeout=120).read())
    print(resp["choices"][0]["message"]["content"])

if __name__ == "__main__":
    main()
