#!/usr/bin/env python3
"""搜狗直连检索 — 服务器上唯一稳定可用的中文搜索入口。
Bing/DuckDuckGo/百度 在本服务器均被墙或挡验证码；搜狗 curl 直连返回真实结果页。
用法: python3 sogou_search.py "查询词" [结果数,默认10] [--resolve]
输出: 每条结果的 标题 + URL。加 --resolve 会解开搜狗跳转链拿到真实落地URL(慢,逐条抓)。
"""
import sys, re, urllib.parse, subprocess, html

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

def fetch(q):
    url = "https://www.sogou.com/web?query=" + urllib.parse.quote(q)
    r = subprocess.run(["curl", "-sL", "--max-time", "20", "-A", UA, url],
                       capture_output=True, text=True)
    return r.stdout

def parse(page, limit):
    results = []
    # 搜狗结果块: <h3 class="vr-title"...><a href="/link?url=...">标题</a>
    for m in re.finditer(r'<h3[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        href, title = m.group(1), re.sub(r'<[^>]+>', '', m.group(2))
        title = html.unescape(title).strip()
        if not title:
            continue
        if href.startswith('/'):
            href = "https://www.sogou.com" + href
        results.append((title, href))
        if len(results) >= limit:
            break
    return results

def resolve(sogou_url):
    """解搜狗跳转链拿真实落地URL。
    坑: 搜狗跳转不是302,是 JS replace("URL") + meta-refresh,curl -sI 拿不到Location。
    必须 GET 跳转页,再 grep replace("...") 里的真实URL。
    """
    if "mp.weixin.qq.com" in sogou_url or "/link?" not in sogou_url:
        return sogou_url  # 已是直链
    r = subprocess.run(["curl", "-sL", "--max-time", "10", "-A", UA, sogou_url],
                       capture_output=True, text=True)
    m = re.search(r'replace\(["\'](https?://[^"\']+)["\']', r.stdout)
    if m:
        return m.group(1)
    # 兜底: meta refresh url=
    m = re.search(r'URL=[\'"]?(https?://[^\'">\s]+)', r.stdout, re.I)
    return m.group(1) if m else sogou_url

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    do_resolve = "--resolve" in sys.argv
    q = args[0] if args else ""
    limit = int(args[1]) if len(args) > 1 else 10
    page = fetch(q)
    if len(page) < 5000:
        print(f"[警告] 返回仅{len(page)}字节，可能被限流，换个UA或稍后重试", file=sys.stderr)
    for i, (title, href) in enumerate(parse(page, limit), 1):
        if do_resolve:
            href = resolve(href)
        print(f"{i}. {title}\n   {href}")
