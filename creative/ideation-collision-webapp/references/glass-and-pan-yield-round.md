# v7 round: drag-out flies home, pan yields to opened card, iOS glass

## What the user complained about (verbatim gist)
1. 从锅里往外拖"非常不流畅…一直黏在我的鼠标拖不出去" → want: drag past the rim and it goes back to its own spot by itself.
2. 展开材料时锅把大材料挤走 → want: opened card pushes the pan aside; collapse → pan returns to centre.
3. Square card: text sat on a transparent area and was unreadable. Circle: text colour too close to the photo. Capsule: big white gap on the right.
4. 多用 iOS 毛玻璃 for text over images, and put glass behind the four zone titles.

## Drag-out (attachPinDrag + sendHome)
```js
pin.addEventListener('pointerdown',e=>{
  if(e.button!==0||state.cooking)return; e.stopPropagation(); e.preventDefault();
  const d={x:e.clientX,y:e.clientY,started:false,w:r.width,h:r.height};
  const move=ev=>{ /* 5px threshold → setGhost + ghost.on/from-pot; ghost translate3d */
    const f=forgeRect(),R=f.width/2,dist=Math.hypot(ev.clientX-(f.left+R),ev.clientY-(f.top+f.height/2));
    $('#catcher').classList.toggle('releasing',dist>R*.72);
    if(dist>R*.98){stop();sendHome(p,ev.clientX,ev.clientY);}   // auto-release, no mouseup needed
  };
  addEventListener('pointermove',move); addEventListener('pointerup',up); addEventListener('pointercancel',up);
});
```
`sendHome`:
- Call `removeFromPot`, then wait two rAFs so the tile is mounted.
- Find `mounted.get(node.id)` and its rect.
- Animate the ghost along an arc to the tile centre, scaling X and Y separately to match the tile size.
- Hide the tile during the flight, then give it a small bounce when the ghost lands.
- If the tile is off-screen, fly toward that zone's corner and fade.

CSS: `#ghost.from-pot{transition:none}` (any transition makes it lag behind the cursor).

## Pan yields (potShift spring)
- `const potShift={x,y,vx,vy,t}`.
- `drawCanvas` calls `advancePotShift(w,h,s,cx,cy)` every frame, then sets `--pan-x/--pan-y` to `cx+potShift.x` and `cy+potShift.y`. Only write when the value changed, and reset the cache on resize.
- `layoutVisible(nodes,pcx,pcy,s,ox,oy)`: node base position = `ox+node.x*s`, so tiles do NOT move with the pan. All push fields use `pcx/pcy`.
- The `big` card skips pushFromBowl, pushFromHandle and pushFromDock, and is excluded from separation re-pushes.
- `potTarget`: card rect with padding, padded by about 28·s, then:
  - `clear()` checks that the distance from the card rect to the bowl centre is greater than 205·s, and that the dock box (below the bowl) doesn't overlap.
  - Search directions: card→pan, pure horizontal, and card→pan with y×0.4. Step 12px up to 1600, and keep the smallest t.
- Spring: critically damped, ω=9. While moving, `layout.unsettled=true` so rAF keeps running.
- Verified clearance (bowl edge to card rect) for all four shapes: 41–60px. After collapse, `--pan-x` returns to its original value.

## Glass recipe
```css
:root{--glass:rgba(255,252,248,.58);--glass-strong:rgba(255,252,248,.72);
 --glass-blur:blur(22px) saturate(1.7);
 --glass-edge:inset 0 0 0 1px rgba(255,255,255,.65),inset 0 1px 0 rgba(255,255,255,.9)}
.tile.expanded .material-image{inset:0!important;width:100%!important;height:100%!important}  /* photo fills shape */
.tile.expanded[data-kind=earth] .tile-detail,
.tile.expanded[data-kind=scene] .tile-detail{background:var(--glass-strong);backdrop-filter:var(--glass-blur);box-shadow:var(--glass-edge),0 8px 24px rgba(40,30,20,.16);border-radius:18px}
.td-glass{position:absolute;border-radius:50%;background:var(--glass);backdrop-filter:var(--glass-blur)}  /* circle: frosted disc under text */
```
- Use dark ink for all detail text.
- Tags, chips and buttons use `rgba(255,255,255,.55–.7)` with a white hairline.

Sizing in `fitExpanded`:
- Earth: image band 46% of the width, then the glass text block below. Height = top + text + 12.
- Scene: `H=max(150,text+22)`, `W=iw(≈.95H)+420+pr(.3H)`, so the remaining space shows the photo, not white.
- Space: diameter D found where the text at width 0.6D fits within 0.62D. The glass disc is inset 8%.

## Puppeteer check (t13 pattern)
For each kind, use a fresh page:
1. Pick the tile of that kind nearest the pot.
2. Double-click it and wait 1.5s.
3. Assert it is expanded, the detail gaps are small, and `potClear>0`, where potClear = distance from the card rect to the bowl centre minus R.
4. Double-click to collapse and assert `--pan-x` is back to its start value.
5. Assert errs is empty.
