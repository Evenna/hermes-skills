/**
 * Evans UI 浮层录制脚本
 * 将 HTML 动效文件录制为 MP4 视频
 * 
 * 安装：npm install puppeteer puppeteer-screen-recorder
 * 使用：node record_ui.js
 */

const puppeteer = require('puppeteer');
const { PuppeteerScreenRecorder } = require('puppeteer-screen-recorder');
const path = require('path');

async function record(htmlFile, outputFile, duration, width = 600, height = 600) {
  console.log(`录制 ${path.basename(htmlFile)} → ${outputFile} (${duration}s)`);
  const browser = await puppeteer.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewport({ width, height });
  await page.goto(`file://${path.resolve(htmlFile)}`);

  const recorder = new PuppeteerScreenRecorder(page, {
    followNewTab: false,
    fps: 30,
    videoFrame: { width, height },
    videoCrf: 18,
    videoCodec: 'libx264',
    videoPreset: 'ultrafast',
    videoBitrate: 2000,
  });

  await recorder.start(outputFile);
  await new Promise(r => setTimeout(r, duration * 1000));
  await recorder.stop();
  await browser.close();
  console.log(`  ✓ 完成`);
}

async function main() {
  // 修改路径和时长以匹配你的项目
  const tasks = [
    // [html文件路径,       输出MP4,               时长(s), 宽,  高]
    ['/root/ui01_dispatch.html',  'ui01_dispatch.mp4',   14,   480, 600],
    ['/root/ui02_filter.html',    'ui02_filter.mp4',     13,   480, 520],
    ['/root/ui03_option.html',    'ui03_option.mp4',     12,   420, 480],
    ['/root/ui04_fraud.html',     'ui04_fraud.mp4',      11,   560, 400],
    ['/root/ui05_graph.html',     'ui05_graph.mp4',       6,   480, 480],
    ['/root/ui06_book.html',      'ui06_book.mp4',        6,   420, 480],
    ['/root/ui07_translate.html', 'ui07_translate.mp4',   4,   400, 360],
    ['/root/ui08_capsule.html',   'ui08_capsule.mp4',     3,   380, 380],
    ['/root/ui09_radar.html',     'ui09_radar.mp4',       8,   700, 560],
  ];

  for (const [html, out, dur, w, h] of tasks) {
    await record(html, out, dur, w, h);
  }
}

main().catch(console.error);
