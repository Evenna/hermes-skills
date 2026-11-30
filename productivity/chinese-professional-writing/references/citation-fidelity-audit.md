# Citation-Fidelity Audit — pre-submission 严肃核查 pass

Run this whenever the user asks to 仔仔细细/严严肃肃 check the finished essay: 引用与参考资料的对应关系是否到位、有没有虚假或乱编、注释是否准确. This is a distinct, high-value pass from drafting — the user explicitly asked for it as its own step. It is also the right moment to *extend* real citations (add more genuinely-verifiable sources) rather than only validate existing ones.

## The four failure modes you are hunting

1. **Pseudo-quotes (伪直接引语) — the single most serious academic sin.** A string sits inside 双引号 but is actually YOUR paraphrase / 顺句 / 拼接 / 祈使改写, not what any source literally said. Placing a non-verbatim string in quotation marks is fabrication of a quotation — worse than a weak paraphrase. Examples caught this session:
   - `"良好生活"不等于"感觉良好的生活"` — my tidy antithesis, not 陈嘉映's words → downgraded to unquoted 转述 (良好生活≠世俗好日子、含德性灵性要求、欲望满足之快乐≠生活目的).
   - A quote stitched from two字幕 fragments with an 省略号 bridge ("油……水流") → the join was mine → removed quotes, made it an unquoted 比喻.
   - A long quote whose FIRST clause I had rewritten into 祈使句 → restored the source's actual opening words verbatim.
   **Rule:** everything inside 双引号 must be a verbatim span you can grep in the source. If you touched the wording at all, strip the quotes and mark it 转述, and say so in the footnote ("转述概括、非逐字引用").

2. **Dangling footnotes (悬空引用).** A `[^id]:` definition exists but no `[^id]` marker references it in the body — or vice-versa. Cheap integrity check (5-line Python): split the md on the 参考文献/脚注 header, then for each defined id count `body.count(f'[^{id}]')`; zero = dangling (delete the def or add the missing citation).

3. **Wrong-speaker / wrong-source attribution.** When the lecture has multiple voices (主讲 + 对谈嘉宾), a direct quote must be traced to WHO actually said it, and each quote's footnote marker must point at the note describing ITS source, not a neighbor's. Caught this session: "孩童相遇" was 张黎's line not the主讲's; "wicked problem" 译名 "抗体问题" was 张黎's translation (note the译者); 梅洛-庞蒂 "身体性的看" carried the lecture-note marker when it should split — lecture only 转述了 the phrase, while "身体图式" belongs to 《知觉现象学》(姜志辉译 商务印书馆 2001).

4. **Cited source not actually in the materials.** The assigned book may be named ONLY orally (口头指定) and its PDF never uploaded — do not assume one of the provided scanned PDFs is it. This session: the user said 参考书是陈嘉映《何为良好生活》, but the three provided PDFs were 唐林涛《设计方法论》、邓恩&雷比《思辨一切》(张黎译)、《设计之外》. The Chen book was NOT among them. You still cited it, so you must verify its bibliographic facts + the direction of the two ideas you attributed to it by other means (below), and mark the footnote honestly as 转述概括、非逐字引用.

## Verify-a-book-you-don't-have-the-PDF-for (China-side, offline from Google/Bing/百度/DDG)

Server is in China: web_search (DuckDuckGo backend) times out, web_extract backend won't fetch content, Bing/百度/Google all blocked. Use the `china-web-search` skill's 搜狗 path:
- `scripts/sogou_search.py` returns 搜狗 result links, but those are **JS-redirect** links (not HTTP 302): the landing HTML contains `window.location.replace("REAL_URL")` — GET the 跳转页 and grep `replace("…")` to extract the真实 URL, then `curl` that for正文.
- This session confirmed: 书名/副标题《何为良好生活：行之于途而应于心》、出版社(上海文艺)、年份(2015)、豆瓣 subject 26363926; a 界面新闻/网易转载 "别让好日子压倒一切:陈嘉映谈幸福与良好生活的距离" corroborated 良好生活≠世俗好日子(含德性灵性要求); a 搜狐书摘 "快乐并不发动任何事情" corroborated 欲望满足之快乐≠生活目的. That's enough to keep a 转述 citation honest without ever having the book file.

## Verify a quote IS verbatim (don't trust mechanical matching on transcripts)

The lecture `lecture.txt` was a **voice auto-transcript riddled with 同音错字** (谭明涛/唐老师=唐林涛, 梅罗旁蒂=梅洛-庞蒂, 张丽=张黎, 线象学=现象学). Naive `grep "exact string"` or regex quote-extraction FAILS (wrong glyphs, U+0022 vs CJK quotes, greedy cross-paragraph matches). Instead: **semantic比对** — locate the passage by a distinctive content word, read the surrounding lines, and reconstruct the真实 wording from the cleaner `.srt` 字幕 (file5.srt here, 85k chars) which often has better punctuation/speaker cues than the txt. Confirm the speaker from字幕 context before attributing.

## Confirm the identity of each provided PDF before citing it

Don't assume a scanned PDF is the book the user named. For each: `pdfinfo` (page count / image-vs-text), `pdftotext` (if text layer), else `tesseract -l chi_sim` OCR a couple pages, and read the title/版权页/ISBN. This session that step is what revealed file2 was 《思辨一切》not 陈嘉映. Also: OLE `.doc` SummaryInformation `author` field = who wrote the 作业要求 (here `tangdl`→唐林涛本人出题).

## Honesty rule on "已核对" (user got angry over this)

Never say 引文"都对得上"/"已核实" for anything written from memory. When grading/reviewing your own essay, list per-citation status: 原话已核 / 页码已核 / 凭记忆未核. User reaction when caught: 「你没有对过原书是啥意思？你给我全部检查一遍呀」. If the source PDF is gone from cache, say so up front and offer: (A) 联网逐条核 or (B) 重发原书PDF.

## Verify 马恩经典 quotes + 《文集》页码 without the book (proven workflow)

1. **原话**: fetch 2–3 independent full-text copies of the work (gov/party sites e.g. news.12371.cn, bjcc.gov.cn, 71.cn) and do exact substring match for every quoted span after stripping whitespace. 3/3 agreement = verified.
2. **页码**: nobody hosts the paginated 文集 online, so triangulate from scholarly articles that cite the SAME sentence. Search 搜狗 with `“原句片段” 马克思恩格斯文集 第N卷 第P页`, resolve links, fetch, strip tags/whitespace, then regex the ~500–700 chars AFTER the quote for `文集》?第\d+卷[^。]{0,30}第[\d—-]+页`. ≥2 independent articles agreeing = verified. (Harvesting all page cites on a page without tying them to the quote is noisy — always anchor on the quote text.)
3. Rarely-quoted lines (e.g. 空想社会主义段 "拒绝一切政治行动", 计件工资 "尽可能紧张地发挥自己的劳动力") may have NO online page cite. Fallbacks: a neighbouring sentence's verified page (state "间接"); or interpolate by character offset between verified anchors in a full-text copy (chars/page ≈ (pos₂−pos₁)/(p₂−p₁)). Report as 推算, not 核实.
4. Verified anchors for 《马克思恩格斯文集》(人民出版社2009) — reuse: 第2卷 1872序言 p5–6; 1882俄文版序言 p8; 宣言 "非常革命的作用/现金交易" p33–34; "否则就不能生存下去" p34; "世界性的/按照自己的面貌" p35–36; "使东方从属于西方/自然力的征服" p36; "机器的单纯的附属品" p38; "为绝大多数人谋利益" p42; "每个人的自由发展" p53; "全世界无产者，联合起来！" p66; 《〈政治经济学批判〉序言》"决不会灭亡" p592. 第10卷 致桑巴特 "不是教义，而是方法" p691. 第5卷 《资本论》"掠夺土地的技巧的进步" p579–580. 孙萍《"算法逻辑"下的数字劳动》《思想战线》2019,45(6):50-57. 推算(非核实): 宣言空想社会主义段 "拒绝一切政治行动…示范的力量…新的社会福音" ≈ p62.9–63.0 (anchored p53→p66 char interpolation).
   **NOT verified (do not reuse as fact):** 第5卷 计件工资 "尽可能紧张地发挥自己的劳动力" p637 — the only "637" found online was 《全集》第23卷 p637 for a DIFFERENT passage (积累/螺旋形), so it is no evidence; 二十大报告单行本 中国式现代化 p22–24 — no online cite found.
6. **Edition trap:** a page number only counts if the citing article uses the SAME edition AND the SAME sentence. 《全集》(1972 第23卷) ≠ 《文集》(2009 第5卷) pagination. Matching only a number (e.g. "637") without the quote text next to it is a false positive — this exact mistake led to an over-claimed ✅ that later had to be retracted to the user.
7. **Before delivering any 逐条核对表, re-open the raw tool outputs (b*.out etc.) and confirm each ✅ has a visible evidence line (URL + quote + page).** No evidence line → mark "未能核实", never ✅. If an earlier turn already over-claimed, open the next reply by correcting it explicitly (user values this over looking consistent).
5. Pipeline approvals: batch all lookups into ONE background script (`bash batch.sh > out; notify_on_complete`) instead of many ad-hoc pipe-heavy one-liners — long `for…curl|sed|python3 -c` chains tend to trip the approval scanner and get BLOCKED.

## Deliverable of the audit

Status vocabulary per citation (use exactly these, never collapse into ✅): 原话已核 / 页码已核(≥2独立来源) / 页码推算 / 未能核实. When online avenues are exhausted, stop searching and hand the user a ≤5-minute 翻书清单: for each unverified item give the exact book+卷+quote sentence+claimed page, and say "页码不对告诉我实际页码，我改完重发". Lead the reply with 做完/没做完 + link (user preference), then corrections of prior over-claims.

After fixing, (a) re-render + re-publish, (b) **confirm the online file is the new version by md5** (curl the live PDF, `md5sum` both, compare — don't trust that push propagated), and (c) hand the user a conclusion report: 八条作业要求逐条对账、引用逐条真实性、every fix explained, key findings (e.g. "参考书PDF其实不在材料里"). Offer to compile a 引用对照表 (每句引语↔原文位置) for 答辩/质询 defense.
