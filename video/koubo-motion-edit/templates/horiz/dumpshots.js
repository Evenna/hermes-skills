const p=require('./chrome');(async()=>{const b=await p.launch({});
const g=await b.newPage();await g.goto('file://'+__dirname+'/stage.html');const S=await g.evaluate(()=>window.__shots);require('fs').writeFileSync(__dirname+'/shots.json',JSON.stringify(S));await b.close()})();
