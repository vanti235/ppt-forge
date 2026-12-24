// tests/test_constraints.mjs — 违例测试：违反硬约束的 HTML 必须报错且不产出 PPTX
import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const outFile = path.join(root, 'out/bad.pptx');

let failed = false;
try {
  execFileSync('node', [
    path.join(root, 'scripts/export_deck_pptx.mjs'),
    '--slides', path.join(root, 'tests/fixtures-bad'),
    '--out', outFile,
  ], { stdio: 'pipe' });
} catch (e) {
  failed = true;
  const out = (e.stdout?.toString() || '') + (e.stderr?.toString() || '');
  if (!/裸文字|div|违反|✗|失败/.test(out)) {
    console.error('FAIL: 报错信息不含约束相关提示');
    console.error(out);
    process.exit(1);
  }
  console.log('PASS: 违例 HTML 被拒绝，报错信息符合预期');
}

if (!failed) {
  console.error('FAIL: 违例 HTML 未被拒绝（应当非零退出）');
  process.exit(1);
}
if (existsSync(outFile)) {
  console.error('FAIL: 违例导出不应生成 PPTX');
  process.exit(1);
}
console.log('PASS: 未生成 PPTX（符合预期）');
