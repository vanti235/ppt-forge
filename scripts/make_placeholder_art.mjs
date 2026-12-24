#!/usr/bin/env node
/**
 * make_placeholder_art.mjs — 用代码渲染占位配图（纯 SVG → PNG），不调用生图 API。
 *
 * 用法: node scripts/make_placeholder_art.mjs --out <dir>
 *
 * 生成 4 张商务风抽象配图（640×400）：
 *   ph-blue-circles.png  蓝色同心圆 + 橙色三角
 *   ph-orange-rings.png  橙色圆环 + 蓝色方块
 *   ph-blue-bars.png     蓝色柱状组合
 *   ph-blue-waves.png    流动曲线
 */
import { chromium } from 'playwright';
import fs from 'fs/promises';
import path from 'path';

function parseArgs() {
  const args = {};
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i += 2) {
    const k = a[i].replace(/^--/, '');
    args[k] = a[i + 1];
  }
  return args;
}

const args = parseArgs();
const outDir = path.resolve(args.out || 'assets/examples');
await fs.mkdir(outDir, { recursive: true });
const FONT = '"Microsoft YaHei", system-ui, sans-serif';
const W = 640, H = 400;

const arts = {
  'ph-blue-circles': `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
    <rect width="${W}" height="${H}" fill="#D9E2F3"/>
    <circle cx="330" cy="200" r="150" fill="#9DC3E6"/>
    <circle cx="330" cy="200" r="110" fill="#2E75B6"/>
    <circle cx="330" cy="200" r="70" fill="#1F3864"/>
    <polygon points="90,320 210,320 150,180" fill="#ED7D31"/>
    <circle cx="520" cy="90" r="26" fill="#ED7D31"/>
  </svg>`,
  'ph-orange-rings': `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
    <rect width="${W}" height="${H}" fill="#F5F7FA"/>
    <circle cx="320" cy="200" r="140" fill="none" stroke="#ED7D31" stroke-width="28"/>
    <circle cx="320" cy="200" r="90" fill="#2E75B6"/>
    <rect x="80" y="80" width="60" height="60" fill="#1F3864"/>
    <rect x="160" y="80" width="60" height="60" fill="#4472C4"/>
    <rect x="80" y="160" width="60" height="60" fill="#4472C4"/>
    <rect x="160" y="160" width="60" height="60" fill="#1F3864"/>
    <circle cx="500" cy="320" r="40" fill="#ED7D31"/>
  </svg>`,
  'ph-blue-bars': `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
    <rect width="${W}" height="${H}" fill="#FFFFFF"/>
    <rect x="70" y="240" width="70" height="110" rx="6" fill="#9DC3E6"/>
    <rect x="170" y="180" width="70" height="170" rx="6" fill="#2E75B6"/>
    <rect x="270" y="120" width="70" height="230" rx="6" fill="#1F3864"/>
    <rect x="370" y="200" width="70" height="150" rx="6" fill="#2E75B6"/>
    <rect x="470" y="260" width="70" height="90" rx="6" fill="#9DC3E6"/>
    <line x1="60" y1="350" x2="570" y2="350" stroke="#8C8C8C" stroke-width="2"/>
    <circle cx="500" cy="80" r="24" fill="#ED7D31"/>
  </svg>`,
  'ph-blue-waves': `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
    <rect width="${W}" height="${H}" fill="#1F3864"/>
    <path d="M 0 300 Q 160 120 320 300 T 640 300" fill="none" stroke="#2E75B6" stroke-width="24" stroke-linecap="round"/>
    <path d="M 0 340 Q 160 160 320 340 T 640 340" fill="none" stroke="#4472C4" stroke-width="14" stroke-linecap="round"/>
    <circle cx="480" cy="110" r="34" fill="#ED7D31"/>
  </svg>`,
};

const browser = await chromium.launch();
const context = await browser.newContext({ deviceScaleFactor: 2 });
const page = await context.newPage();
await page.setViewportSize({ width: W * 2, height: H * 2 });
for (const [name, svg] of Object.entries(arts)) {
  await page.setContent(`<!DOCTYPE html><html><body>${svg}</body></html>`);
  const outFile = path.join(outDir, name + '.png');
  await page.locator('svg').screenshot({ path: outFile });
  console.log(`✓ ${name}.png`);
}
await browser.close();
console.log(`\n✓ 占位配图生成完成 -> ${outDir}`);
