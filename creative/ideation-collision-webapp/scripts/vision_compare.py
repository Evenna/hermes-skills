#!/usr/bin/env python3
"""Score a rendered screenshot against a reference image via the Venus (multimodal) gateway.

Run this EVERY iteration while chasing 1:1 reference fidelity. It returns the top mismatches
ranked by visual impact + a similarity %, so you fix what matters next instead of polishing the
wrong thing. Pairs with vision_spec.py (same Venus config resolution).

Usage:  python3 vision_compare.py <reference.png> <your_screenshot.png>

Take the screenshot with puppeteer AFTER dismissing any modal — a first-visit auto-popup backdrop
will dominate the frame and the score will crater for the wrong reason. (Check:
  [...document.querySelectorAll('.modal.show,.results.show')].map(e=>e.id)
is empty before shooting.)
"""
import base64, json, os, sys, urllib.request, glob, re

def load_venus():
    url, key = os.environ.get("VENUS_URL"), os.environ.get("VENUS_KEY")
    model = os.environ.get("VENUS_MODEL", "claude-opus-4-8")
    if url and key:
        return url, key, model
    for cfg in glob.glob(os.path.expanduser("~/.hermes/profiles/*/config.yaml")):
        txt = open(cfg).read()
        if "venus" not in txt.lower():
            continue
        u = re.search(r"base_url:\s*['\"]?([^\s'\"]+)", txt)
        k = re.search(r"api_key:\s*['\"]?([^\s'\"]+)", txt)
        m = re.search(r"model:\s*['\"]?([^\s'\"]+)", txt)
        if u and k:
            return (u.group(1).rstrip("/") + "/chat/completions",
                    k.group(1), (m.group(1) if m else model))
    raise SystemExit("Set VENUS_URL and VENUS_KEY env vars.")

def b64(p): return base64.b64encode(open(p, "rb").read()).decode()

def main():
    if len(sys.argv) < 3:
        raise SystemExit("usage: vision_compare.py <reference.png> <screenshot.png>")
    ref, live = sys.argv[1], sys.argv[2]
    url, key, model = load_venus()
    prompt = (
        "第一张是目标参考图，第二张是我当前实现的截图。按【对视觉相似度的影响】从大到小，"
        "列出我还差哪些关键点，每条给出【怎么改】的具体建议。最后单独给一行"
        "【相似度：约XX%】。只说最影响观感的，不要客套。"
    )
    body = {
        "model": model, "max_tokens": 1200, "temperature": 0.2,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64(ref)}"}},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64(live)}"}},
        ]}],
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    resp = json.loads(urllib.request.urlopen(req, timeout=120).read())
    print(resp["choices"][0]["message"]["content"])

if __name__ == "__main__":
    main()
