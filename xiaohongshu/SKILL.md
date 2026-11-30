---
name: xiaohongshu
description: "Xiaohongshu (小红书/RedNote) content creation, account operation, and publishing workflows."
version: 1.0.0
tags: [xiaohongshu, 小红书, rednote, social-media, content, china]
---

# Xiaohongshu (小红书) Skill

A skill for creating content, operating accounts, and analyzing trends on Xiaohongshu (Little Red Book / 小红书), China's leading lifestyle social media platform.

## Platform Overview

Xiaohongshu (小红书) is a Chinese social media and e-commerce platform focused on lifestyle UGC content — fashion, beauty, travel, food, fitness, art, design, and more. Key characteristics:

- **Algorithm**: Interest graph + social graph hybrid. New accounts get initial traffic through topic tags.
- **Content formats**: 图文 (image+text, up to 18 images), 视频 (video, 15s–15min)
- **Discovery**: Tags (#话题), search keywords, and 推荐 feed.
- **Engagement signals ranked**: 收藏 (saves) > 点赞 (likes) > 评论 (comments) > 分享 (shares)
- **Saves are the #1 signal** — content that gets saved gets distributed.

## Account Operation Strategy

### Content Pillars
- Pick 1–2 primary topics (垂直领域) and stay consistent. Niche > broad.
- Art/design accounts: focus on process, behind-the-scenes, and "can I do this?" tutorials.
- Good performing content types: 干货教程 (how-to), 避雷 (what-to-avoid), 好物推荐 (product rec), 真实记录 (authentic diary).

### Posting Rhythm
- Optimal: 3–5 posts/week to build algorithm momentum.
- Post time: 12:00–13:00 or 20:00–22:00 CST for max traffic.
- Don't go silent for >7 days — algorithm deprioritizes dormant accounts.

### Title Formula (标题)
- **Hook formula**: [数字] + [核心关键词] + [情绪/痛点词]
- Examples: "清华美院学生都在用的3个AI工具" / "毕设答辩前一周我做了什么"
- Keep under 20 characters. Put core keyword in first 10 characters.
- Avoid: overly promotional language, clickbait without substance.

### Cover Image (封面)
- Most important visual element — determines CTR in feed.
- Use text overlay with 1–3 key words.
- Consistent visual style builds brand recognition.
- Aspect ratios: 3:4 (recommended) or 1:1.

### Tags (标签)
- Use 3–5 tags per post.
- Mix: 1 large tag (>1M posts) + 2 medium tags (100K–1M) + 1–2 niche tags (<100K).
- Niche tags = less competition, more likely to rank.
- Research tags by searching your topic and checking tag volume.

### First Comment Strategy
- Post a "自评" (self-comment) within 5 minutes of publishing.
- Ask a question or add extra tips to spark engagement.
- This boosts early comment count signal.

### Content Hooks
Opening line matters most — first 2 lines show in feed preview.
- Start with a question, bold claim, or relatable scenario.
- Bad: "今天给大家分享一下..."
- Good: "花了3年才搞懂这件事，你可能也踩过这个坑"

## Content Creation Workflow

### For Image+Text Posts (图文)
1. Define one clear value proposition: what will the reader take away?
2. Cover: eye-catching, text overlay with core keyword
3. Body images: 4–9 images, each with clear visual + caption
4. Text body: 200–500 characters, paragraph breaks every 2–3 lines
5. Use emojis sparingly as visual separators
6. End with a call-to-action: "你遇到过这种情况吗？" or "收藏备用🔖"

### For Video Posts
- Hook in first 3 seconds
- Subtitles are mandatory (most users watch muted)
- Optimal length: 1–3 minutes for educational content

## Analyzing Post Performance

### Metrics to Watch
- **收藏率** (save rate) = saves/views — target >3%
- **互动率** (engagement) = (likes+comments+saves)/views — target >5%
- **完播率** (completion rate, video only) — target >60%

### If a post underperforms
- Check: was the cover compelling?
- Check: were tags relevant and mixed in size?
- Check: did the first 2 lines hook the reader?
- Check: was there a clear save-worthy value prop?

## Pitfalls
- **Don't cross-post identical content from Douyin** — algorithm penalizes watermarked or duplicate content.
- **Don't use banned words** (违禁词) — platform reviews for compliance. Avoid: 最/第一/国家级/医疗claims.
- **Don't buy followers or engagement** — platform detects and may shadowban.
- **Watermarks**: original images perform better than watermarked reposts.
- **Links**: external links are blocked. Don't try to include them in posts.

## API / Scraping (Advanced)

> ⚠️ **Installing the skill ≠ enabling scraping.** The skill document is just strategy notes. Data scraping requires a running MCP server AND valid cookies — two separate setup steps users frequently miss.

### What you actually need
1. **A running XHS MCP server** — the skill document alone does nothing for data access.
2. **`XHS_COOKIE`** — valid session cookies from browser login (expire ~30 days).
3. **Hermes MCP config** — point Hermes at the running server.

### Setup steps
```bash
# 1. Install an xhs MCP server (example: xhs-mcp or similar)
pip install xhs-mcp   # or clone from GitHub

# 2. Extract cookies from browser
# Chrome/Edge → DevTools (F12) → Application → Cookies → www.xiaohongshu.com
# Copy the full cookie string

# 3. Set env var
echo 'XHS_COOKIE="your_cookie_string_here"' >> ~/.hermes/profiles/yiwen/.env

# 4. Register with Hermes
hermes mcp add xhs --command xhs-mcp --args "--cookie" "$XHS_COOKIE"

# 5. Verify
hermes mcp list
hermes mcp test xhs
```

### Available tools (once MCP is connected)
- `xhs_search` — search notes by keyword
- `xhs_get_note` — fetch a specific note by URL/ID
- `xhs_trending` — trending topics
- `xhs_user_notes` — list a user's notes

### Pitfalls
- **「装好了打不开」** — user ran `hermes skills install xiaohongshu` and expected scraping to work. It doesn't: the skill is a strategy document, not a plugin. MCP server must be separately installed and registered via `hermes mcp add`.
- **小红书 IP blocks server IPs** — direct links to xiaohongshu.com from the server will 403/redirect. Use the MCP tools (which run with browser cookies) rather than `web_extract` or `browser_navigate`.
- **Cookies expire ~30 days** — refresh from browser DevTools → Application → Cookies when tools start returning 401.
- **ToS** — scraping may violate XHS ToS. Use responsibly.

### When MCP isn't set up (most cases)
If the user just wants content strategy, tag research, or copy suggestions — no MCP needed. Work directly from what the user tells you about their post/account. The strategy sections above don't require any API access.
