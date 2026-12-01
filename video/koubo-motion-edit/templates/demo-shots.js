/* demo-shots.js — 3 镜演示，只用来验证「装好了、能渲」。
   做真片子时整份替换成自己的 shots.js；API 见 references/vert-engine-cheatsheet.md 与
   templates/horiz/shots.v4-reference.js（29 镜完整范例）。 */
shot({ ch: "00 · DEMO", mode: "FULL", dur: 3, tin: "fade", vo: "",
  D: ["纯动画演示镜：标题砸入。"],
  build(c) {
    c.text("口播动画引擎", 92, { x: 0, y: -30, o: [[0, 0], [.35, 1, "out"]], s: [[0, .9], [.5, 1, "snap"]] });
    c.text("DEMO · 竖屏 1080×1920", 26, { x: 0, y: 80, o: [[.4, 0], [.8, 1]] }, { color: "#7FB2FF" });
  } });

shot({ ch: "00 · DEMO", mode: "FULL", dur: 4, tin: "cut", vo: "",
  D: ["卡片逐条入场，验证 c.add / c.on / 缓动。"],
  build(c) {
    const items = ["写 shots.js", "node qa.js", "node render.js frames"];
    items.forEach((t, i) => {
      const st = .15 + i * .28, y = -170 + i * 170;
      c.add(`<div class="glass" style="width:640px;height:120px;display:flex;align-items:center;justify-content:center;font:700 40px var(--cn)">${t}</div>`,
        { x: 0, y, rx: -8, o: [[st, 0], [st + .25, 1, "out"]], s: [[st, .94], [st + .45, 1, "out"]] });
    });
  } });

shot({ ch: "00 · DEMO", mode: "FULL", dur: 3, tin: "fade", vo: "",
  D: ["收尾：把这份 shots.js 换成你的分镜。"],
  build(c) {
    c.add(`<div class="mono" style="font-size:34px;color:#E9B44C;letter-spacing:.08em">koubo-motion-edit</div>`,
      { x: 0, y: -20, o: [[0, 0], [.5, 1]] });
    c.add(`<div class="cn" style="font-size:26px;color:rgba(242,237,228,.65)">把这份 shots.js 换成你的分镜</div>`,
      { x: 0, y: 60, o: [[.35, 0], [.85, 1]] });
  } });