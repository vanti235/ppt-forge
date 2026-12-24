#!/usr/bin/env node
/**
 * make_preview_index.mjs — 生成 HTML 预览索引页（缩略图画廊，点击打开原 HTML）。
 *
 * 用法:
 *   node scripts/make_preview_index.mjs --slides <dir> --shots <dir> --out index.html
 *
 * 说明:
 *   - 每页一个缩略图（<slide>.png）+ 文件名，点击缩略图在新标签打开原 HTML
 *   - 输出单文件 index.html，浏览器直接打开即可预览整个 deck
 */
import fs from 'fs/promises';
import path from 'path';

function parseArgs() {
  const args = {};
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i += 2) {
    const k = a[i].replace(/^--/, '');
    args[k] = a[i + 1];
  }
  if (!args.slides || !args.shots || !args.out) {
    console.error('用法: node make_preview_index.mjs --slides <dir> --shots <dir> --out index.html');
    process.exit(1);
  }
  return args;
}

const args = parseArgs();
const slidesDir = path.resolve(args.slides);
const shotsDir = path.resolve(args.shots);
const outFile = path.resolve(args.out);

const files = (await fs.readdir(slidesDir))
  .filter(f => f.endsWith('.html'))
  .sort();

let cards = '';
for (const f of files) {
  const base = f.replace(/\.html$/, '');
  const shot = path.join(shotsDir, base + '.png');
  let thumb = '';
  try {
    const shotData = await fs.readFile(shot);
    const b64 = shotData.toString('base64');
    thumb = `<img src="data:image/png;base64,${b64}" alt="${base}">`;
  } catch (e) {
    thumb = `<div class="noshot">${base}（无截图）</div>`;
  }
  cards += `    <a class="card" href="${f}" target="_blank">
      ${thumb}
      <div class="name">${base}</div>
    </a>\n`;
}

const html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>PPT 预览</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: "Microsoft YaHei", system-ui, sans-serif; background: #1a1d24; color: #e8e8e8; padding: 32px; }
  h1 { font-size: 22px; margin-bottom: 4px; }
  p.sub { color: #8a8f99; font-size: 13px; margin-bottom: 24px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; }
  a.card { text-decoration: none; color: inherit; display: block; }
  a.card img, .noshot {
    width: 100%; aspect-ratio: 16 / 9; object-fit: contain;
    background: #ffffff; border-radius: 6px; display: block;
  }
  .noshot { display: flex; align-items: center; justify-content: center; color: #888; font-size: 14px; }
  .name { margin-top: 8px; font-size: 14px; color: #b8bcc4; }
</style>
</head>
<body>
  <h1>PPT 预览</h1>
  <p class="sub">共 ${files.length} 页 · 点击缩略图在新标签打开原 HTML</p>
  <div class="grid">
${cards}  </div>
</body>
</html>`;

await fs.mkdir(path.dirname(outFile), { recursive: true });
await fs.writeFile(outFile, html, 'utf8');
console.log(`✓ 预览索引已生成 -> ${outFile}（${files.length} 页）`);
