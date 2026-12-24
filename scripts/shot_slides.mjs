#!/usr/bin/env node
/**
 * shot_slides.mjs — 用 Playwright 把 HTML 幻灯片截成 PNG（960pt×540pt 画布）。
 *
 * 用法:
 *   node scripts/shot_slides.mjs --slides <dir> --out <dir> [--dpi 1]
 *
 * 说明:
 *   - 1pt = 4/3 px（96dpi），960pt×540pt 对应视口 1280×720px
 *   - --dpi 可放大截图清晰度（2 = 2560×1440）
 *   - 输出文件与输入同名，扩展名 .png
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
  if (!args.slides || !args.out) {
    console.error('用法: node shot_slides.mjs --slides <dir> --out <dir> [--dpi 1]');
    process.exit(1);
  }
  return args;
}

const args = parseArgs();
const slidesDir = path.resolve(args.slides);
const outDir = path.resolve(args.out);
const dpi = parseInt(args.dpi || '1', 10);
await fs.mkdir(outDir, { recursive: true });

const files = (await fs.readdir(slidesDir))
  .filter(f => f.endsWith('.html'))
  .sort();
if (!files.length) {
  console.error(`No .html files in ${slidesDir}`);
  process.exit(1);
}

const browser = await chromium.launch();
const context = await browser.newContext({ deviceScaleFactor: dpi });
const page = await context.newPage();
await page.setViewportSize({
  width: 1280 * dpi,
  height: 720 * dpi,
});

for (const f of files) {
  const fullPath = path.join(slidesDir, f);
  await page.goto('file://' + fullPath);
  await page.waitForLoadState('networkidle');
  const outFile = path.join(outDir, f.replace(/\.html$/, '.png'));
  await page.locator('body').screenshot({ path: outFile });
  console.log(`✓ ${f} -> ${outFile}`);
}
await browser.close();
console.log(`\n✓ 共 ${files.length} 页截图完成`);
