// chrome.js — 统一解析 puppeteer 和 Chrome 路径，别在任何脚本里写死绝对路径。
// puppeteer 装在工程目录（new_project.sh 会链接 node_modules）或全局 node_modules 里都行。
const path = require('path');

function loadPuppeteer() {
  const tries = ['puppeteer', path.join(__dirname, 'node_modules', 'puppeteer'), path.join(__dirname, '..', 'node_modules', 'puppeteer')];
  const np = process.env.NODE_PATH || '';
  for (const d of np.split(path.delimiter)) if (d) tries.push(path.join(d, 'puppeteer'));
  for (const t of tries) { try { return require(t); } catch (e) {} }
  console.error('✗ 找不到 puppeteer。在 skill 目录跑一次 `bash scripts/setup.sh`（等价于 npm i puppeteer）。');
  process.exit(1);
}

function launchOpts(extra = {}) {
  const base = ['--no-sandbox', '--disable-dev-shm-usage', '--allow-file-access-from-files',
                '--force-color-profile=srgb', '--font-render-hinting=none'];
  const opts = { headless: 'new', ...extra, args: base.concat(extra.args || []) };
  const cp = process.env.CHROME_PATH || process.env.PUPPETEER_EXECUTABLE_PATH;
  if (cp) opts.executablePath = cp;   // 不设就让 puppeteer 用自己下载的 Chrome
  return opts;
}

const puppeteer = loadPuppeteer();
module.exports = { puppeteer, launch: (extra) => puppeteer.launch(launchOpts(extra)) };