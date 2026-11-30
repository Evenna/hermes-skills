# Designing a NEW page for an EXISTING site (mockups via gpt-image-2)

Use this when the user asks to redesign or add a page and wants to see image mockups first. The user (Evenna) rejects anything that doesn't match the site's existing design language. This took 4 rounds on zhinang-tuan's Themes/Agora page; follow these steps to get there in 1–2.

## Steps
1. **Screenshot the existing pages first.** Use puppeteer, 1536x1024, and call the page's `show*Page()` functions.
   - Capture the home page, the listing or card pages, and the page being replaced.
   - Have the vision model write a short design-system spec from them: colours, card shape, character art style, type, buttons.
2. **Generate with `/images/edits` and pass the screenshots as references**, at most 3 images, each downscaled to about 1024 wide. Include a strip of the site's real character cutouts if characters appear.
   - Don't use text-only `/images/generations`, because the model invents a new style.
3. In the prompt, state the following:
   - "SAME design language", and repeat the concrete tokens: background, accent colour, header and nav, pills, and the card or tile anatomy.
   - "FLAT graphic design, NOT 3D, NOT realistic, NOT a game scene", unless the site itself is 3D.
4. **Express mood or metaphor through flat graphic devices** such as line-art architecture, composition, and layout metaphors (two camps, an arch framing the headline). Don't express it through rendered environments.
5. **Characters must use one repeatable module** so the page scales to hundreds of people. Use the existing cutout plus a tile, and at most change the tile shape (for example an arched niche). Never design scenes where each person is hand-placed as a full-body figure, because the site only has busts.
6. Keep the parts of the current page the user said they like. For zhinang-tuan, that is the oversized stacked type menu.
7. Show the user 2–3 concepts. Describe each in plain language: what's on screen and what you can do there. Give one recommendation, and list known mockup flaws that will be fixed in the real build.
   - Vision-check every image before sending: garbled text, duplicated numbers, style drift.

8. **Design the interaction flow before generating screens.** After the user approves a visual direction, they'll ask: "how do I get from screen 1 to 2, how does the dialogue go?" Don't wait for that question.
   - Write the page structure as numbered steps (e.g. index → hall/pick people → debate → verdict → publish to Stories).
   - Give each step one line: what's on screen, what the user can click, where it leads, and which existing backend endpoint it reuses.
   - Then generate **one mockup per step**, with each step's prompt describing exactly that screen. A standalone "concept" screen that has no defined role in the flow confuses the user ("第二个界面我没太懂，这是讨论交流的界面吗").
   - For each step, pick as image refs the approved mockups that are closest to it.
9. **Keep the original proportions of elements the user likes.** If an element was oversized in the original (e.g. theme words about 150px filling the right two-thirds), say so explicitly in the prompt and include the original screenshot as ref 1. Otherwise the model shrinks it, and the user notices ("分类词还是更大一点，像原本的布局").
10. **Deliver mockups as a Pages link, not only as Discord attachments.**
    - Make a simple dark `index.html` gallery (one heading and one line of explanation per step, with JPGs) and push it under the project's own Pages repo, e.g. `docs/<name>-design/`.
    - Verify it with `curl` (expect 200), then send the link.
    - If a different repo's Pages build is stuck in `errored`/`building`, don't wait on it. Put the gallery in a repo whose Pages works and mention the broken one in one line.

11. **When the user says "这个还可以，帮我复刻/做好" (this is OK, recreate it / build it), stop designing and implement.** Don't ask again to confirm the flow; that already happened once and was a wasted round-trip.
    - Build the real page from the per-step mockups. Carry over any screen the user asked to keep in its original design, exactly as it was.
    - Then do a screenshot → `scripts/vision_compare.py` (impl vs mockup) → append-CSS-fix loop for each screen before reporting.
    - Wire a real end-to-end path: backend endpoints plus an offline static snapshot fallback, so the page never blanks when the tunnel dies.

12. **Don't let readability fixes erase the mockup's signature elements.** During vision-driven polish, check that the elements the user liked in the mockup are still clearly there: decorative line art, the hero proportions.
    - The failure here: vision said "lines interfere with text", the colonnade opacity was cut to 0.12, and the user asked "参考图里的细线罗马柱怎么没了" (where did the thin-line Roman columns from the reference go).
    - Fix: keep the art at mockup strength and put a dark veil panel behind the text instead.
    - When running the impl-vs-mockup vision compare, ask explicitly whether the signature elements are present at the same visual weight.
13. **Proportion priorities come from the page's job, not from the mockup.** On a chat or debate screen, the conversation must own most of the height, about two thirds.
    - The mockup's decorative stage (motion, tally, big niches) took half the height, and the user complained the dialogue was squeezed.
    - Keep headers and stages compact on interactive screens. Sidebar portraits should be readable, not icon-sized: about 72px arched niches.
14. **Background decoration must not fight the primary type.** When faint background imagery is highlighted (lit portraits, accents), place the highlights only in true negative space. Never put them behind headline words. The user said "跟文字重叠到一起，不就抢了主次吗".
    - Measure the actual glyph boxes, add generous padding, and position the highlights freely in the empty area. Snapping to a grid tends to collapse them into one column.
    - Spread them top/middle/bottom in a zig-zag so the layout isn't top-heavy ("和谐，不头重脚轻").
    - Fade any background item that sits under the text even further.
    - When asking vision to verify, ask specifically about overlap, spacing to the words, and vertical/horizontal balance. Vision also lists unrelated nitpicks; ignore those unless the user raised them.
    - **Superseded later for this user:** don't light anything in the background at all. Keep only the few hero items in the side panel lit, fill the background evenly, and fade it out before the type. "Faint" still has to mean *recognisable*: opacity around 0.4, not 0.15. Too faint drew "压根儿看不清" (I can't see them at all).
15. **To reproduce a mockup's decorative art "exactly" (完全复刻), lift it from the mockup image itself.** Don't redraw it in SVG/CSS.
    - Run gpt-image-2 `/images/edits` on the approved mockup and ask it to keep only the line art, remove the UI, and continue lines that the UI hid, on a flat dark background.
    - Convert luminance to alpha in a single accent colour with PIL, save it as a transparent webp, and use it as a `background-size: cover` layer.
    - Add the file to the build copy list.
    - Tell the user honestly that the regions the UI covered are AI-continued, so they are not line-for-line identical to the mockup.
16. **Match the mockup's brightness by measurement, not by feel.** Extracted plates are normalised to full brightness, so at a guessed opacity they come out far too bright. The user said "背景太亮了，你好好看看参考图" (the background is too bright; look at the reference properly).
    - Before the first push, take a line-only region with no text in both the reference and the implementation screenshot, resized to the same size. Measure ground luminance (median) and line luminance (p99/p99.5) with PIL, and set opacity so the two line values match within about 10%. For example, the reference lines measured about 50 on a ground of about 16.
    - Do the same for faint figure layers.
    - Correct in one step to the measured value. Don't swing between "too faint" and "too bright" across rounds.

## Rejected patterns (from user feedback)
- Inventing a new avatar style ("人物得参考我原有页面的风格", the characters must follow my original pages' style).
- Realistic 3D marble halls with lit full-body figures ("太立体/太像游戏/和别的页面不搭", too three-dimensional, too much like a game, doesn't match the other pages).
- Concepts that need per-character placement ("这么多人物每一个都放到空间里很不方便", with this many characters, placing each one into the space is impractical).
