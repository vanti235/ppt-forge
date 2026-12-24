#!/usr/bin/env node
/**
 * chart_png.mjs — 用代码渲染图表 SVG，Playwright 截图成 PNG。
 *
 * 用法:
 *   node scripts/chart_png.mjs --data chart.json --out chart.png [--dpi 2]
 *
 * data JSON 格式:
 * {
 *   "type": "pie" | "line" | "bar",
 *   "title": "可选标题",
 *   "labels": ["A", "B", "C"],
 *   "series": [{ "name": "系列1", "values": [10, 20, 30] }],
 *   "palette": ["#1F3864", "#2E75B6", "#9DC3E6"],
 *   "width": 800, "height": 480
 * }
 *
 * 柱状图/饼图/折线图全部用纯 SVG 代码绘制 —— 不调用任何图片生成 API。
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
  if (!args.data || !args.out) {
    console.error('用法: node chart_png.mjs --data chart.json --out chart.png [--dpi 2]');
    process.exit(1);
  }
  return args;
}

const args = parseArgs();
const data = JSON.parse(await fs.readFile(args.data, 'utf8'));
const dpi = parseInt(args.dpi || '2', 10);

const DEFAULT_PALETTE = ['#1F3864', '#2E75B6', '#9DC3E6', '#4472C4', '#C00000',
  '#ED7D31', '#A5A5A5', '#FFC000', '#5B9BD5', '#70AD47'];
const palette = data.palette && data.palette.length ? data.palette : DEFAULT_PALETTE;
const W = data.width || 800;
const H = data.height || 480;
const fontFamily = '"Microsoft YaHei", "PingFang SC", system-ui, sans-serif';

let svg = '';
if (data.type === 'pie') {
  const labels = data.labels || [];
  const series = (data.series && data.series[0]) ? data.series[0].values : [];
  const total = series.reduce((s, v) => s + v, 0) || 1;
  const cx = W / 2, cy = H / 2 + 8;
  const r = Math.min(W, H) / 2 - 40;
  let angle = -Math.PI / 2;
  const slices = series.map((v, i) => {
    const frac = v / total;
    const a0 = angle, a1 = angle + frac * Math.PI * 2;
    angle = a1;
    const x0 = cx + r * Math.cos(a0), y0 = cy + r * Math.sin(a0);
    const x1 = cx + r * Math.cos(a1), y1 = cy + r * Math.sin(a1);
    const large = (frac * 2) > 1 ? 1 : 0;
    return `<path d="M ${cx} ${cy} L ${x0.toFixed(2)} ${y0.toFixed(2)} A ${r} ${r} 0 ${large} 1 ${x1.toFixed(2)} ${y1.toFixed(2)} Z" fill="${palette[i % palette.length]}" stroke="#FFFFFF" stroke-width="2"/>`;
  }).join('\n');
  const labelsSvg = series.map((v, i) => {
    const pct = ((v / total) * 100).toFixed(1);
    const a = -Math.PI / 2 + (i + 0.5) * (v / total) * Math.PI * 2;
    const lx = cx + (r + 26) * Math.cos(a), ly = cy + (r + 26) * Math.sin(a);
    const anchor = Math.cos(a) >= 0 ? 'start' : 'end';
    return `<text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="${anchor}" font-family="${fontFamily}" font-size="13" fill="#333333">${labels[i] || '项' + (i + 1)} ${pct}%</text>`;
  }).join('\n');
  svg = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
${slices}
${labelsSvg}
</svg>`;
} else if (data.type === 'line') {
  const labels = data.labels || [];
  const series = data.series || [];
  const padL = 60, padR = 20, padT = 40, padB = 40;
  const cw = W - padL - padR, ch = H - padT - padB;
  const allVals = series.flatMap(s => s.values);
  const maxV = Math.max(1, ...allVals);
  const minV = Math.min(0, ...allVals);
  const xAt = i => padL + (cw * i / Math.max(1, labels.length - 1));
  const yAt = v => padT + ch - (ch * (v - minV) / (maxV - minV || 1));
  const grid = [0, 0.25, 0.5, 0.75, 1].map(f => {
    const v = minV + (maxV - minV) * f;
    const y = yAt(v);
    return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#E0E0E0" stroke-width="1"/>
<text x="${padL - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" font-family="${fontFamily}" font-size="12" fill="#888888">${Math.round(v)}</text>`;
  }).join('\n');
  const xLabels = labels.map((lb, i) =>
    `<text x="${xAt(i).toFixed(1)}" y="${H - padB + 22}" text-anchor="middle" font-family="${fontFamily}" font-size="12" fill="#666666">${lb}</text>`).join('\n');
  const lines = series.map((s, si) => {
    const pts = s.values.map((v, i) => `${xAt(i).toFixed(1)},${yAt(v).toFixed(1)}`).join(' ');
    const dots = s.values.map((v, i) =>
      `<circle cx="${xAt(i).toFixed(1)}" cy="${yAt(v).toFixed(1)}" r="4" fill="${palette[si % palette.length]}"/>`).join('');
    const legend = s.name ? `<text x="${W - padR}" y="${(padT - 14 + si * 18).toFixed(1)}" text-anchor="end" font-family="${fontFamily}" font-size="13" fill="${palette[si % palette.length]}">${s.name}</text>` : '';
    return `<polyline points="${pts}" fill="none" stroke="${palette[si % palette.length]}" stroke-width="3"/>\n${dots}\n${legend}`;
  }).join('\n');
  svg = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
${grid}
${lines}
${xLabels}
</svg>`;
} else {
  // bar
  const labels = data.labels || [];
  const series = data.series || [];
  const padL = 60, padR = 20, padT = 40, padB = 40;
  const cw = W - padL - padR, ch = H - padT - padB;
  const allVals = series.flatMap(s => s.values);
  const maxV = Math.max(1, ...allVals);
  const n = labels.length || 1;
  const groupW = cw / n;
  const barW = Math.min(36, (groupW * 0.6) / Math.max(1, series.length));
  const grid = [0, 0.25, 0.5, 0.75, 1].map(f => {
    const v = maxV * f;
    const y = padT + ch - (ch * v / maxV);
    return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#E0E0E0" stroke-width="1"/>
<text x="${padL - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" font-family="${fontFamily}" font-size="12" fill="#888888">${Math.round(v)}</text>`;
  }).join('\n');
  const bars = series.map((s, si) => s.values.map((v, i) => {
    const x = padL + i * groupW + groupW / 2 - (barW * series.length) / 2 + si * barW;
    const h = (ch * v / maxV);
    const y = padT + ch - h;
    return `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${(barW - 3).toFixed(1)}" height="${h.toFixed(1)}" fill="${palette[(si) % palette.length]}" rx="2"/>`;
  }).join('\n')).join('\n');
  const xLabels = labels.map((lb, i) =>
    `<text x="${(padL + i * groupW + groupW / 2).toFixed(1)}" y="${H - padB + 22}" text-anchor="middle" font-family="${fontFamily}" font-size="12" fill="#666666">${lb}</text>`).join('\n');
  const legend = series.map((s, si) =>
    `<rect x="${W - padR - 120 - si * 110}" y="${padT - 18}" width="12" height="12" fill="${palette[si % palette.length]}"/>
<text x="${W - padR - 102 - si * 110}" y="${padT - 8}" font-family="${fontFamily}" font-size="12" fill="#333333">${s.name || '系列' + (si + 1)}</text>`).join('\n');
  svg = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
${grid}
${bars}
${xLabels}
${legend}
</svg>`;
}

const html = `<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
  html,body { margin:0; padding:0; background:#FFFFFF; }
  body { display:flex; align-items:center; justify-content:center; }
</style></head><body>${svg}</body></html>`;

const browser = await chromium.launch();
const context = await browser.newContext({ deviceScaleFactor: dpi });
const page = await context.newPage();
await page.setViewportSize({ width: W * dpi, height: H * dpi });
await page.setContent(html);
const outFile = path.resolve(args.out);
await page.locator('svg').screenshot({ path: outFile });
await browser.close();
console.log(`✓ ${data.type} 图表已渲染 -> ${outFile} (${W}x${H})`);
