# Theme switcher (CSS-var driven)

When the user says "不够好看" and answers "你都试一下" to a direction question, ship a live theme switcher instead of guessing one look. Proven on space-cook (Evenna). Three directions: **gallery** (default, 极简画廊), **cosmos** (深空科幻), **press** (编辑杂志).

## 1. Base `:root` — every themeable token as a var

```css
:root{
  --bg:#eeece6; --bg2:#e7e4dc; --ink:#1a1a1a; --ink2:#44443f; --mute:#9a978d;
  --line:#d8d5ca; --blue:#2E4BFF; --blue-soft:#e7eaff; --scene:#16a37f; --chal:#e8663a;
  --card:#fff; --note-blue:#dce7fb; --note-yellow:#fbf1cf; --note-white:#fff;
  --shadow:0 6px 22px rgba(30,30,40,.12); --shadow-lg:0 22px 60px rgba(20,30,70,.22);
  /* the easy-to-miss ones — base rules must consume these, not hardcoded values */
  --imgfilter:saturate(.92) contrast(1.02);   /* .tile img { filter:var(--imgfilter) } */
  --tilebg:#ded9d0;                            /* .tile { background:var(--tilebg) }   */
  --glass:rgba(255,255,255,.72); --glassborder:var(--line);
  --title-font:"Noto Sans SC"; --halo:transparent; --dotcolor:var(--line); /* ring dots */
}
```

## 2. Theme override blocks — flip the whole var set under a body attr

```css
/* 深空科幻 */
body[data-theme="cosmos"]{
  --bg:#070a16; --bg2:#0b1024; --ink:#f3f5ff; --ink2:#b9c2e6; --mute:#6b74a0;
  --line:#242c4d; --blue:#5b7cff; --blue-soft:#17203f; --scene:#24d3a5; --chal:#ff7d54;
  --card:#111736; --note-blue:#14204a; --note-yellow:#2a2340; --note-white:#121832;
  --shadow:0 6px 26px rgba(0,0,0,.5); --shadow-lg:0 26px 70px rgba(10,20,80,.6);
  --imgfilter:saturate(.8) brightness(.9) contrast(1.08);
  --tilebg:#0f1530; --glass:rgba(20,28,60,.55); --glassborder:#2a3360;
  --halo:0 0 60px rgba(91,124,255,.25); --dotcolor:#2a3566;
}
/* starfield + glass extras keyed off the attr */
body[data-theme="cosmos"] #app::after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
  background-image:radial-gradient(1.4px 1.4px at 20% 30%,#fff,transparent),radial-gradient(1.2px 1.2px at 70% 20%,#cdd6ff,transparent),radial-gradient(1.6px 1.6px at 85% 65%,#fff,transparent),radial-gradient(1px 1px at 35% 75%,#aeb8ff,transparent);
  background-repeat:no-repeat;opacity:.55;animation:twinkle 5s ease-in-out infinite}
@keyframes twinkle{0%,100%{opacity:.4}50%{opacity:.75}}
body[data-theme="cosmos"] .tile{backdrop-filter:blur(2px)}

/* 编辑杂志 — brutalist hard-shadow + black outline */
body[data-theme="press"]{
  --bg:#f4f1ea; --bg2:#ece7db; --ink:#121212; --ink2:#2e2b26; --mute:#8a857a;
  --line:#1a1a1a; --blue:#ff3b1f; --blue-soft:#ffe3dc; --scene:#0a7d4f; --chal:#1a1a1a;
  --card:#fff; --shadow:0 3px 0 rgba(0,0,0,.9); --shadow-lg:6px 6px 0 rgba(0,0,0,.92);
  --imgfilter:grayscale(.3) contrast(1.12); --tilebg:#ddd7ca;
  --glass:#fff; --glassborder:#1a1a1a; --dotcolor:#1a1a1a; --title-font:"Space Grotesk";
}
body[data-theme="press"] .tile{border:2px solid #1a1a1a;box-shadow:4px 4px 0 rgba(0,0,0,.9)}
```

> **Gotcha:** a stray space inside a hex (`--bg2:# ece7db`) makes the value invalid → the var silently drops and that theme falls back. Eyeball the block after a bulk paste.

## 3. Switcher UI (top-right pill group)

```html
<div class="themebar" id="themebar">
  <span class="tlabel">THEME</span>
  <button class="tdot" data-theme="gallery"><i></i>画廊</button>
  <button class="tdot" data-theme="cosmos"><i></i>深空</button>
  <button class="tdot" data-theme="press"><i></i>杂志</button>
</div>
```
```css
.themebar{position:fixed;top:50px;right:26px;z-index:32;display:flex;align-items:center;gap:6px;
  background:var(--glass);backdrop-filter:blur(8px);border:1.5px solid var(--glassborder);border-radius:999px;padding:5px 9px}
.tdot{display:inline-flex;align-items:center;gap:5px;font-size:11px;font-weight:700;color:var(--ink2);
  cursor:pointer;border:none;background:transparent;padding:4px 9px;border-radius:999px;transition:.2s}
.tdot i{width:11px;height:11px;border-radius:50%}              /* a swatch per theme */
.tdot[data-theme="cosmos"] i{background:linear-gradient(135deg,#070a16,#5b7cff)}
.tdot.on{background:var(--blue);color:#fff}
```

## 4. JS — tiny, persistent

```js
function wireThemes(){
  const bar=$('#themebar'); if(!bar) return;
  applyTheme(localStorage.getItem('sc_theme')||'gallery');
  $$('.tdot',bar).forEach(b=>b.onclick=()=>applyTheme(b.dataset.theme));
}
function applyTheme(name){
  document.body.dataset.theme=name;
  localStorage.setItem('sc_theme',name);
  $$('#themebar .tdot').forEach(b=>b.classList.toggle('on',b.dataset.theme===name));
}
// call wireThemes() FIRST in boot() so the saved theme is applied before first paint
```

## 5. Verify (puppeteer, headless)

```js
for(const t of ['gallery','cosmos','press']){
  await p.evaluate(th=>document.querySelector(`#themebar .tdot[data-theme="${th}"]`).click(), t);
  await new Promise(r=>setTimeout(r,250));
  const applied=await p.evaluate(()=>document.body.dataset.theme);
  const bg=await p.evaluate(()=>getComputedStyle(document.body).backgroundColor);
  await p.screenshot({path:`/tmp/th_${t}.png`});   // judge by eye, send all to user
}
// assert: applied===t, bg flips (gallery light / cosmos rgb(7,10,22) / press cream),
// tiles still render (28), pageerror listener stays empty.
```

Deliver all theme screenshots to the user (ASCII-safe filenames for Discord), then ask which is the main direction — deepen only that one.
