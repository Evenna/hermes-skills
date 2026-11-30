# 分镜素材：真实可点的链接怎么找、怎么验

「素材来源每一行都具体到能直接搜到/录到」是硬指标。下面是本机实测可用的路径。

## 优先级（从高到低）

1. **官方原始页直接录屏**（最有说服力，且版权最干净）：论文 PDF、项目 GitHub README、
   机构新闻页、产品界面。可信度类内容（"这事儿是真的"）一律优先这个，不要用氛围素材凑。
2. **Wikimedia Commons**：可查许可证的正版图，适合历史人物、建筑、老照片、天象。
3. **Mixkit**：免费商用视频，页面可抓、直链可取（见下）。
4. 自己拍 / 自己录屏的替代方案（分镜里写清拍什么）。

## 能抓的 / 抓不到的

| 站 | curl 直连 | 结论 |
|---|---|---|
| Mixkit | ✅ 页面 HTML 里同时有页面 URL 和 `.mp4` 直链 | 首选免费视频源 |
| Wikimedia Commons API | ✅ 返回 URL + 许可证元数据 | 首选免费图片源 |
| YouTube（oembed） | ✅ 只用来验标题/存活 | 不当素材源，用来核对引用 |
| Pexels / Pixabay | ❌ 403（curl 与 headless 浏览器都被挡） | 别在这上面耗时间，直接换 Mixkit |

被挡时不要在同一个站反复试，换站比调 UA 快。

## 取 Mixkit 直链

```bash
q="server%20room"
curl -s "https://mixkit.co/free-stock-video/${q}/" -A "Mozilla/5.0" \
 | grep -oE 'https://assets\.mixkit\.co/[^"]+\.mp4' | sort -u | head
```

一次抓一个词，把 `页面链接 + 直链 + 一段画面描述` 抄进分镜的「素材来源」。
交付时给的是**页面链接**（人点得开），直链只写在自己的备注里。

## 验链接（发出去之前必做）

```bash
curl -sI -A "Mozilla/5.0" -o /dev/null -w "%{http_code} %{size_download}\n" "$URL"
# YouTube / 视频页：用 oembed 核标题，防止编出一个不存在的视频
curl -s "https://www.youtube.com/oembed?url=$URL&format=json" | head -c 300
```

- 全部 200 才准写进交付物；
- 标题/时长对不上，说明链接找错了，不要"大概是这个"就发；
- oembed 404 → 视频不存在或不可嵌，直接换。

## 许可证必须记下来

Wikimedia API 一次拿全：

```bash
curl -s "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "Riemann zeta")&gsrlimit=20&prop=imageinfo&iiprop=url|extmetadata&format=json" \
 | python3 -c "import json,sys;d=json.load(sys.stdin)
for p in d.get('query',{}).get('pages',{}).values():
    ii=p['imageinfo'][0];m=ii.get('extmetadata',{})
    print(m.get('LicenseShortName',{}).get('value'),'|',p['title'],'|',ii['url'])"
```

- **CC0 / Public domain**：可直接用，仍建议在片尾标注来源；
- **CC BY / CC BY-SA**：必须署名，SA 还带"相同方式共享"约束 —— 商用宣传片里要提醒她；
- 拿不准的就写「需自行获取：搜索关键词 __」，不要塞一个来路不明的链接。

## 事实型数字先回原始出处

分镜里要打在大字卡上的数字（"41 天""1700 万行""167 年"）在写镜之前先核一遍：
论文/项目 README/机构新闻页的原文截图才是素材，同时把"没核实的说法"单独列成一条风险提示交给她，
不要为了让画面完整就默认它成立。核不了的，从分镜里删掉，别打上屏幕。

## 按主题的可用素材池（积累，随用随加）

- 数学/定理：Commons 里 Riemann / 素数分布图 / 教材内页扫描；arXiv 论文 PDF 录屏；
  Lean/Mathlib 仓库页面与编译报错录屏（红色报错本身就是最好的"可信度素材"）。
- 机房/AI：Mixkit `server-room`、`code-screen`、`night-city`。
- 学术场景：Mixkit `chalkboard`、`magnifying-glass`、`laboratory`。

（以上搜索词都已实测能出结果；换季失效就换同义词重抓，别报错一次就放弃这一类素材。）
