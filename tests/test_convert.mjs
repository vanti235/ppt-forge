// tests/test_convert.mjs — 转换引擎冒烟测试：合规 HTML → 可编辑 PPTX
import { execFileSync } from 'node:child_process';
import { existsSync, statSync } from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const outFile = path.join(root, 'out/test.pptx');

try {
  execFileSync('node', [
    path.join(root, 'scripts/export_deck_pptx.mjs'),
    '--slides', path.join(root, 'tests/fixtures'),
    '--out', outFile,
  ], { stdio: 'pipe' });
} catch (e) {
  console.error('FAIL: export_deck_pptx.mjs 执行失败\n' + (e.stdout?.toString() || '') + (e.stderr?.toString() || ''));
  process.exit(1);
}

if (!existsSync(outFile)) {
  console.error('FAIL: out/test.pptx 未生成');
  process.exit(1);
}
const size = statSync(outFile).size;
if (size < 5000) {
  console.error(`FAIL: out/test.pptx 过小 (${size} bytes)`);
  process.exit(1);
}
console.log(`PASS: export_deck_pptx.mjs generated out/test.pptx (${(size / 1024).toFixed(1)} KB)`);
