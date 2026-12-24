#!/usr/bin/env node
/**
 * check_env.mjs — ppt-forge 环境自检
 *
 * 检查：Node 版本、playwright 及 chromium、pptxgenjs、python-pptx。
 * 全部通过退出 0；任一缺失退出 1 并打印修复命令。
 *
 * 用法：node scripts/check_env.mjs
 */
import { execSync } from 'node:child_process';
import { existsSync } from 'node:fs';

let ok = true;

function pass(msg) {
  console.log(`  ✓ ${msg}`);
}
function fail(msg, fix) {
  ok = false;
  console.log(`  ✗ ${msg}`);
  if (fix) console.log(`    修复：${fix}`);
}

// --- Node ---
const major = Number(process.versions.node.split('.')[0]);
if (major >= 18) pass(`Node ${process.versions.node}`);
else fail(`Node 版本过低（${process.versions.node}），需 >= 18`, '安装 Node 18+：https://nodejs.org');

// --- playwright + chromium ---
try {
  const pw = await import('playwright');
  if (!pw.chromium) throw new Error('no chromium');
  const { readdirSync } = await import('node:fs');
  // Windows: %LOCALAPPDATA%\ms-playwright；Linux/Mac: ~/.cache/ms-playwright
  const browsers = process.env.PLAYWRIGHT_BROWSERS_PATH
    ? process.env.PLAYWRIGHT_BROWSERS_PATH
    : process.platform === 'win32'
      ? `${process.env.LOCALAPPDATA}/ms-playwright`
      : `${process.env.HOME}/.cache/ms-playwright`;
  let hasChromium = false;
  try {
    hasChromium = readdirSync(browsers).some((d) => d.startsWith('chromium'));
  } catch {
    hasChromium = false;
  }
  if (hasChromium) pass('playwright + chromium 已安装');
  else fail('playwright chromium 未安装', 'npx playwright install chromium');
} catch (e) {
  fail('playwright 未安装或不可用', 'npm install && npx playwright install chromium');
}

// --- pptxgenjs ---
try {
  await import('pptxgenjs');
  pass('pptxgenjs 已安装');
} catch {
  fail('pptxgenjs 未安装', 'npm install');
}

// --- python-pptx ---
try {
  const out = execSync('python -c "import pptx; print(pptx.__version__)"', {
    stdio: ['pipe', 'pipe', 'pipe'],
    encoding: 'utf8',
  }).trim();
  pass(`python-pptx ${out}`);
} catch {
  try {
    const out = execSync(
      `"${process.env.LOCALAPPDATA}/Programs/Python/Python314/python.exe" -c "import pptx; print(pptx.__version__)"`,
      { stdio: ['pipe', 'pipe', 'pipe'], encoding: 'utf8' }
    ).trim();
    pass(`python-pptx ${out}（系统 Python 314）`);
  } catch {
    fail('python-pptx 未安装', 'python -m pip install python-pptx');
  }
}

// --- 目录结构 ---
const need = ['SKILL.md', 'scripts/export_deck_pptx.mjs', 'scripts/html2pptx.js', 'templates', 'references'];
for (const p of need) {
  if (existsSync(p)) pass(`存在 ${p}`);
  else fail(`缺少 ${p}`, '在 ppt-forge 项目根目录运行本命令');
}

console.log(ok ? '\n环境检查全部通过 ✓' : '\n环境检查未通过，请按提示修复 ✗');
process.exit(ok ? 0 : 1);
