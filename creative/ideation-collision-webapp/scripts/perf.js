// Frame-time check for canvas apps: drag-pan + wheel, report rAF frame stats.
// Usage: node perf.js <url>   (A/B: run against old worktree port and new one)
// Healthy: avg ~16.7, over33 ~0. Requires puppeteer at /root/node_modules/puppeteer.
const p=require('/root/node_modules/puppeteer');(async()=>{const b=await p.launch({args:['--no-sandbox']});const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.setViewport({width:1440,height:900});await pg.goto(process.argv[2],{waitUntil:'networkidle2'});await new Promise(r=>setTimeout(r,1500));
await pg.evaluate(()=>{window._ft=[];let l=performance.now();const f=t=>{window._ft.push(t-l);l=t;requestAnimationFrame(f)};requestAnimationFrame(f)});
await pg.mouse.move(720,450);await pg.mouse.down();
for(let i=0;i<60;i++){await pg.mouse.move(720+Math.sin(i/6)*400,450+Math.cos(i/6)*250);await new Promise(r=>setTimeout(r,16));}
await pg.mouse.up();
for(let i=0;i<20;i++){await pg.mouse.wheel({deltaY:i<10?120:-120});await new Promise(r=>setTimeout(r,30));}
await new Promise(r=>setTimeout(r,800));
const r=await pg.evaluate(()=>{const a=window._ft.slice(2).sort((x,y)=>x-y);const avg=a.reduce((s,x)=>s+x,0)/a.length;const svg=document.querySelector('.territory-boundaries');return {n:a.length,avg:+avg.toFixed(1),p90:+a[Math.floor(a.length*.9)].toFixed(1),max:+a[a.length-1].toFixed(1),over33:a.filter(x=>x>33).length,svgNodes:svg?svg.querySelectorAll('*').length:0}});
console.log(JSON.stringify(r),'errs',errs.length);await b.close()})();
// Bisect variant (perf2.js): before installing the logger, remove one layer per run, e.g.
//   s.querySelectorAll('.field-tex').forEach(e=>e.remove())  or  s.querySelector('[data-tex=space]').remove()
// and compare avg frame time; the layer whose removal restores ~17ms is the culprit.
