// 导出卡点交接表 sync.json + sync.md（给 Codex 对口播用）
// 用法：在工程目录 node dumpshots.js && node export_sync.js
const fs = require('fs');
const S = JSON.parse(fs.readFileSync(__dirname + '/shots.json', 'utf8'));
const out = [], md = ['# 卡点表（估算时间，待按真口播对齐）', '', '| 镜 | 起 | 长 | 版式 | 口播 | 卡点(镜内秒·词·类型) | 音效 |', '|---|---|---|---|---|---|---|'];
let missing = 0;
for (const s of S) {
  const id = s.id || 'S' + String(s.i + 1).padStart(2, '0');
  const kf = (s.U && s.U.kf) || [], sfx = (s.U && s.U.sfx) || [];
  const sync = (s.sync && s.sync.length) ? s.sync : kf.map(([t, w]) => ({ w, t, type: 'hard' }));
  const talkTxt = (s.vo || '').trim();
  if (talkTxt && !talkTxt.startsWith('（') && !sync.length) missing++;
  out.push({ id, t0: +s.t0.toFixed(2), dur: +s.dur.toFixed(2), mode: s.mode, vo: talkTxt, sync, sfx: sfx.map(([t, d]) => ({ t, d })) });
  md.push(`| ${id} | ${s.t0.toFixed(1)} | ${s.dur.toFixed(1)} | ${s.mode} | ${talkTxt.slice(0, 30)} | ${sync.map(x => `${x.t}·${x.w}·${x.type}`).join('<br>')} | ${sfx.map(([t, d]) => `${t}·${d}`).join('<br>')} |`);
}
fs.writeFileSync(__dirname + '/sync.json', JSON.stringify({ note: '时间均为按 4.4 字/秒估算；hard=必须对到±2帧', total: S.reduce((a, s) => a + s.dur, 0), shots: out }, null, 1));
fs.writeFileSync(__dirname + '/sync.md', md.join('\n') + '\n');
console.log('sync.json', out.length, '镜；有口播但没卡点的镜：', missing, missing ? '← 补 c.kf 再交付' : 'OK');
