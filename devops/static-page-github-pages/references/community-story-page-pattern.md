# Lightweight community "user story" page: what this user wants (zhinang-tuan / Dear Socrates, 2026-11-28)

## The mistake that happened
Over two "make it simpler" rounds I stripped the story detail down too far:
- Chat bubbles and avatars were removed, and the transcript was dumped as plain text.
- The page stayed confined to a right-hand drawer.

The user's reply: "不是那样的". To them, "simpler" meant less clutter. It did not mean removing the chat format.

## Required structure, top to bottom
1. **Summary hero.** This is a designed block, not a plain text paragraph. It covers:
   - what question was discussed;
   - what conclusion they reached;
   - the participants shown with the site's own character art.
2. **Likes and comments.** The community is lightweight: a heart with its count, the comments, and an "Ask your own" CTA. No other social features.
3. **The original conversation.** Show it as a real chat log:
   - each message has an avatar and a chat bubble;
   - advisors sit on the left with their name;
   - the user sits on the right with their photo avatar;
   - a consecutive speaker's name is shown only once.
- Use a **full page on a 16:9 screen**. Do not use a half-width drawer. The page should feel like a community.

## Minimal ≠ removing structure
- Remove repeated names, the stance, sticking-point and follow-up boxes, card frames, glows, and purposeless icons.
- Keep chat bubbles, avatars, and a visually designed summary.

## "做得更真一点": what makes seeded community content read as real (2026-11-28, round 3)
After the layout was accepted, her next complaint was that the page still looked fake. Four things she named, all now required for any seeded community page:

1. **Every person shown has a photo.** Commenters got letter-circle avatars while story owners had photos; she noticed immediately. Give each comment an `avatar` field pointing at a real portrait (`assets/story-users/{men|women}-NN.jpg`, 128×128 from `randomuser.me/api/portraits/{men|women}/N.jpg`; record origins in `sources.json`). Keep one face per commenter name across all stories, and never reuse the story owner's face in their own comment thread.
2. **The signed-in account has an avatar too**, in the nav and on the account page. Default = a portrait picked deterministically from the email, with a "Change" upload (`<input type=file>` → canvas resize to 160×160 → data URL in localStorage). A comment the visitor posts carries their own name and avatar plus a small "you" tag.
3. **Conversations must be long.** 6–8 turn sessions read as stubs ("很多聊的都有点短"). What shipped: one-on-one ≈ 20–24 messages / ~2200 words; roundtable ≈ 33–35 messages / ~3400 words.
4. **Mix one-on-one and roundtable stories** (shipped 56 / 56 of 112), 3–4 figures per table who disagree with each other. Stories are filed by advisor, so **a roundtable belongs to the advisor who speaks most**. Enforce it in the generator's speaker order and check it afterwards: owner's line count ≥ runner-up + 2 (the shipped sample was owner 11, three others 5 each, user 7).

### Generator notes (`scripts/deepen_story_community.py`)
- Runs in the backend venv, reuses the backend LLM service, writes `backend/data/story_community.json` and mirrors to `assets/story-community.js`.
- Cache every finished session (`backend/data/story_sessions_v4.json`) so the run resumes. The first run died at 78/112 when the gateway shut down mid-turn; the rerun only did the missing ones. Run it as a background process and log to a file.
- Build the speaker order in code, not in the prompt, so the owner's lead is guaranteed instead of hoped for.
- Known tic to prompt against: every advisor line opened with the user's first name ("Rafael, …"). Tell the model that at most one line in four may address the user by name.
- Keep the honest footer line ("Illustrative story …") and `demo` flags. More realism in the content does not remove the disclosure.

### Check the data, then check the page
Data (parse the bundled js, do not eyeball):
- story count, `mode` distribution, comments with `avatar` / total comments (shipped: 977 / 977);
- per roundtable: speaker line counts, owner strictly on top;
- message and word count per story against the targets above.

Page (puppeteer, 1600×900), one one-on-one story and one roundtable:
- `.sd-comment-av img` all `naturalWidth > 0`; distinct advisor voices (1 vs 3–4); message count; meta line reads "One-on-one · date" or "Roundtable · date"; nav hidden in detail; `pageerror` list empty.

### Testing signed-in UI without creating or touching an account
Stub the session in the browser. Nothing is written to the backend, so no test users pile up.
```js
await p.setRequestInterception(true);
p.on('request', req => {
  if (/\/auth\/me$/.test(req.url())) {
    if (req.method() === 'OPTIONS') return req.respond({status: 204, headers: {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'}});
    return req.respond({status: 200, contentType: 'application/json', headers: {'Access-Control-Allow-Origin': '*'}, body: JSON.stringify({user: {name: 'Test Reader', email: 'reader@example.com'}})});
  }
  req.continue();
});
await p.evaluateOnNewDocument(() => localStorage.setItem('zhinang-local-session', JSON.stringify({name: 'Test Reader', email: 'reader@example.com', token: 'stub'})));
```
- Answer the CORS preflight as well, or the stubbed GET never fires.
- Then assert `#loginNavLink .nav-avatar img` and `.acct-avatar img` are loaded, upload a file through `#acctPhoto` (`input.uploadFile(path)`), reload, and confirm the avatar persisted.
- Say in the report that this was a stubbed session and that the real sign-up/sign-in path was not exercised.

### What to tell her when it ships
Lead with done + link, then give one roundtable link and one one-on-one link she can open to compare. State plainly what is still thin: uploaded avatars live only in that browser, the default portrait is random and may not match the person, and how many of the generated transcripts were actually read through versus only measured.

## Workflow the user expects
For big layout changes, design first with gpt-image mockups: 2 detail layouts plus 1 feed/index layout. Use the recipe in skill `third-party-ai-tools` → `references/venus-gateway-image-gen.md`. Wait for the user to pick one, then build.
