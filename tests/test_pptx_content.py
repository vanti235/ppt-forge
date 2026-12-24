#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tests/test_pptx_content.py — 用 python-pptx 验证生成的 PPTX 结构。

用法: python tests/test_pptx_content.py [pptx路径]
默认检查 out/test.pptx
"""
import sys
from pptx import Presentation

path = sys.argv[1] if len(sys.argv) > 1 else 'out/test.pptx'
pres = Presentation(path)
assert len(pres.slides) == 1, f'期望 1 页，实际 {len(pres.slides)}'

texts = []
for shape in pres.slides[0].shapes:
    if shape.has_text_frame:
        texts.append(shape.text_frame.text)

joined = ' | '.join(texts)
assert '测试标题' in joined, f'标题文本缺失: {texts}'
assert '测试副标题' in joined, f'副标题文本缺失: {texts}'

n_shapes = len(pres.slides[0].shapes)
assert n_shapes >= 2, f'形状数量异常: {n_shapes}'

print(f'PASS: pptx 含 1 页、{n_shapes} 个形状，文本可编辑（{len(texts)} 个文本框）')
