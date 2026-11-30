---
name: china-web-search
description: Web search and content retrieval from this China-based server where Bing/DuckDuckGo/Google/Baidu are blocked or captcha-walled. Use Sogou direct-curl for search, official-domain direct curl for content. Load whenever you need to research a topic, product, tutorial, or company online (especially Chinese-language / 联网调研 / 搜索).
---

# 中国服务器联网检索（Bing/DDG/百度全废，用搜狗+直连）

## 触发场景
用户说"联网搜索/调研/查一下/上网找"，需要检索外部资料时。本服务器在中国境内(9.135.56.14)，多数搜索引擎被墙。

## 已验证通道（2026-08实测）
| 通道 | 状态 | 用途 |
|------|------|------|
| **搜狗 curl 直连** | ✅ 稳定 458KB真结果 | 中文搜索首选入口 |
| 官网域名 curl 直连 | ✅ | 抓具体站点内容(workbuddy.qq.com/codebuddy.ai等) |
| 微信公众号链接 | ✅ 搜狗结果里直接给 mp.weixin.qq.com 直链 | 优质教程来源 |
| CSDN/博客园/掘金 | ✅ 直连可通 | 中文技术教程 |
| Bing | ❌ 返回0字节 | 别用 |
| 百度 | ❌ 安全验证挡(1.5KB) | 别用 |
| DuckDuckGo | ⚠️ 返回但结果空壳 | 别用 |
| Google | ⚠️ 91KB但结果被限 | 别用 |
| browser_navigate | ⚠️ 纯JS站(如workbuddy.qq.com重定向codebuddy)渲染不出 | 仅静态页有用 |

## 步骤

### 1. 搜索（拿标题+链接）
```bash
cd ~/.hermes/profiles/yiwen/skills/research/china-web-search/scripts
python3 sogou_search.py "查询词" 10            # 只列标题+搜狗跳转链
python3 sogou_search.py "查询词" 10 --resolve  # 逐条解跳转链→真实落地URL(慢)
```
输出每条结果的标题 + URL。微信公众号链接是 mp.weixin.qq.com 直链可直接 curl；其余是搜狗跳转链 `/link?url=...`。

**解搜狗跳转链拿真实URL**（重要，实测坑）：搜狗跳转**不是 302**，是 JS `replace("URL")` + meta-refresh。所以 `curl -sI` 拿不到 Location，必须 GET 跳转页再 grep：
```bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
real=$(curl -sL --max-time 10 -A "$UA" "搜狗/link?url=..." | grep -oiE 'replace\("https?://[^"]+"' | head -1 | sed -E 's/replace\("//;s/"//')
echo "$real"   # 例如 https://www.cnblogs.com/dqtx33/p/22140313
```

### 2. 抓正文
拿到真实URL后直接 curl：
```bash
curl -sL --max-time 20 -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" "URL" -o /tmp/page.html
```
微信公众号文章正文在 `<div class="rich_media_content">` 内；CSDN在 `<article>`；博客园在 `#cnblogs_post_body`。用 search_files 或 python 剥标签提取。

**选源优先级（实测）**：抓正文优先博客园/掘金/CSDN博客文章的**直连**页——裸 curl 就给干净 HTML，正文完整。避开两类：
- **搜狗缓存的微信页**（HTML 里含 `window.isSg=true`）：正文被 JS 包裹，剥标签后拿到的全是页面框架，提不出正文——改抓搜狗结果里的其他来源。
- **社区/论坛帖**（如 CSDN bbs.csdn.net/topics/…）：往往全是页面框架无正文正文（本次抓到 25714 字全是壳），弃用，换长文教程页。

### 3. 官网直连（已知产品）
不经搜索直接抓官网，比搜索更准：
```bash
curl -sL --max-time 15 "https://官网域名" -o /tmp/o.html
```

## Pitfalls
- **搜狗返回<5KB** = 被限流，换UA或等30秒重试；脚本已有警告。
- **搜狗跳转链**不是302，是 JS `replace("URL")`——`curl -sI` 拿不到 Location，须 GET 跳转页 grep `replace(` 取真实URL（见步骤1的解链命令）。
- **微信文章**可能需带 Referer 或触发验证；失败就换搜狗结果里的其他来源（CSDN/博客园通常裸curl就通）。
- **纯JS官网**（workbuddy.qq.com→codebuddy.cn前端）browser_navigate渲染不出，别死磕浏览器，改抓关联文档站或搜狗聚合。
- 多来源交叉验证，别单一来源就下结论——尤其产品功能/参数。
