// chrome.js — 统一解析 puppeteer 和 Chrome 路径，别在任何脚本里写死绝对路径。
// puppeteer 装在工程目录（new_project.sh 会链接 node_modules）或全局 node_modules 里都行。
// Chrome 查找顺序：CHROME_PATH 环境变量 → skill 目录的 .chrome-path（setup.sh 写入）→ puppeteer 自己的缓存 → 系统 chrome
const path = require('path'), fs = require('fs');

function loadPuppeteer() {
  const tries = ['puppeteer', path.join(__dirname, 'node_modules', 'puppeteer'), path.join(__dirname, '..', 'node_modules', 'puppeteer')];
  const np = process.env.NODE_PATH || '';
  for (const d of np.split(path.delimiter)) if (d) tries.push(path.join(d, 'puppeteer'));
  for (const t of tries) { try { return require(t); } catch (e) {} }
  console.error('✗ 找不到 puppeteer。在 skill 目录跑一次 `bash scripts/setup.sh`（等价于 npm i puppeteer）。');
  process.exit(1);
}

function chromePath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  if (process.env.PUPPETEER_EXECUTABLE_PATH) return process.env.PUPPETEER_EXECUTABLE_PATH;
  for (const f of [path.join(__dirname, '.chrome-path'), path.join(__dirname, '..', '.chrome-path')]) {
    try { const p = fs.readFileSync(f, 'utf8').trim(); if (p && fs.existsSync(p)) return p; } catch (e) {}
  }
  try { const p = puppeteer.executablePath(); if (typeof p === 'string' && fs.existsSync(p)) return p; } catch (e) {}
  for (const c of ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
                   '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']) if (fs.existsSync(c)) return c;
  return null;
}

function launchOpts(extra = {}) {
  const base = ['--no-sandbox', '--disable-dev-shm-usage', '--allow-file-access-from-files',
                '--force-color-profile=srgb', '--font-render-hinting=none'];
  const opts = { headless: 'new', ...extra, args: base.concat(extra.args || []) };
  const cp = chromePath();
  if (cp) opts.executablePath = cp;
  return opts;
}

const puppeteer = loadPuppeteer();
module.exports = { puppeteer, chromePath, launch: (extra) => puppeteer.launch(launchOpts(extra)) };