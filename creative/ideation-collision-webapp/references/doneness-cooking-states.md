# Doneness (火候) game mechanic: undercooked / just right / burnt

User idea: if they throw in too many ingredients the pan burns (糊锅) and the notes come out charred. Too few and the result is undercooked (夹生). Just right gives a normal dish. Shipped on space-cook (commit "Doneness: raw/perfect/burnt…").

## Rule (pure function, testable)
```js
function doneness(recipe=state.pot){
  const n=recipe.length, per=roleOrder.map(k=>recipe.filter(p=>p.kind===k).length);
  if(n>=11||Math.max(...per)>=5) return 'burnt';  // too many in total, or one category stuffed
  if(n<=4) return 'raw';                           // about one per category
  return 'perfect';
}
```
`DONENESS={raw|perfect|burnt:{emoji,verdict,hint}}` holds all the copy.

## Plumbing
- `refreshCook()` shows a live pre-warning in `#cookHint`: "材料偏少，可能会夹生" / "火候刚好" / "小心糊锅". Set `data-level` on it so the colour changes, and `#stage[data-heat]`.
- `cook()`: compute `level` once from the recipe snapshot, then call `tossPan(level)`. Pass `commitRound(..., {doneness:level})`. The journal stores `doneness` on the round and on each idea, so history notes keep their look after a reload.
- Leave the `perfect` path as the existing 2.1s toss (plus `showVerdict`). Put raw and burnt in a separate `tossVariant(level,pins,stage)` so the polished default isn't risked.

## Animation script per level
| level | duration | pan | ingredients | FX | verdict pill |
|---|---|---|---|---|---|
| raw | 1.3s | 2 small lazy dips (≤12px) | barely lift, ~6° wobble, no flip | 1 white puff, steam dimmed, pins desaturated | at 70%: "🥚 火候不够 · 材料太少" (pale yellow) |
| perfect | 2.1s | 3 rising tosses + settle | full flips, land on whole rotations | sparks, glow, ripple | at 82%: "✨ 火候刚好 · 出锅！" |
| burnt | 2.7s | 2 tosses, a weak third, then ~10 shaking keyframes | flip, then land at messy ±8° angles | `.scorching` darkens the pan bottom (dark radial), pins get `sepia brightness(.62)`, dark-red sparks `data-kind=burnt`, 6 waves of grey `pan-puff[data-kind=smoke]` | at 62%: "💨 糊锅了！" (dark pill) |

`showVerdict(level)` appends `.cook-verdict` to `#stage` and animates it with WAAPI (pop in → hold → float away). Remove it when the animation finishes.

## Note skins (journal.css)
- `.sticky.done-burnt`: toast-brown paper. The `.char-layer` stacks radial gradients that blacken the corners plus `inset box-shadow` with `mix-blend-mode:multiply`. The photo gets `sepia(.75) brightness(.62)`. Add a rotated "糊了" stamp and a `::after` smoke wisp (two loops, only under `prefers-reduced-motion:no-preference`).
- `.sticky.done-raw`: pale paper, washed-out photo (`saturate(.35) brightness(1.12)`), text at 0.72 opacity, dashed "夹生" stamp.
- Round header eyebrow appends the diagnosis plus advice ("材料太多太杂，减几样再试" / "材料太少，再加点料").

## Verification (puppeteer, /tmp/sc/t7.js pattern)
To get each pot size:
- Call `__sc.luckyFill()`.
- For raw, trim to one item per kind: `clearPot()`, then `addToPot(obj)` for each kept item. `addToPot` takes ingredient objects, not ids.
- To reach 14, drag visible `.tile:not(.inpot)` tiles to the `#catcher` centre.

Then assert:
- the hint text and `data-level`
- `.cook-verdict` text mid-cook
- the `.sticky` classnames contain `done-*`
- the eyebrow text
- zero page errors

Run against localhost, then against the live URL.
