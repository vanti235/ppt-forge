#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_layout_lib.py — 抽样统计版式库 PPTX，提炼排版规律，输出 stats.json。

用法:
  python scripts/analyze_layout_lib.py --lib "F:/PPT Resources/版式库" --out stats.json --sample 6

设计要点:
  - 不逐页分析：每个文件先用 zipfile 数清总页数，再等间隔抽样 N 页解析
  - 直接读 PPTX 内部 XML（zipfile + ElementTree），不依赖 python-pptx，快且省内存
  - 跳过「旁门左道出品PPT版式库.pptx」
"""
import argparse
import json
import os
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
C = 'http://schemas.openxmlformats.org/drawingml/2006/chart'

EMU_PER_PT = 12700.0
SKIP_PATTERN = '旁门左道'


def qn(ns, tag):
    return '{%s}%s' % (ns, tag)


def slide_files(zf):
    names = [n for n in zf.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)]

    def key(n):
        return int(re.search(r'slide(\d+)\.xml$', n).group(1))

    return sorted(names, key=key)


def sample_indices(total, n):
    if total <= n:
        return list(range(total))
    step = total / n
    return sorted({min(total - 1, int(i * step)) for i in range(n)})


def get_sld_size(zf):
    try:
        root = ET.fromstring(zf.read('ppt/presentation.xml'))
        sldsz = root.find(qn(P, 'sldSz'))
        if sldsz is not None:
            cx = int(sldsz.get('cx', '0'))
            cy = int(sldsz.get('cy', '0'))
            return cx / EMU_PER_PT, cy / EMU_PER_PT
    except Exception:
        pass
    return None, None


def fill_color(el):
    """Extract solid-fill color string from a shape/run element."""
    sf = el.find(qn(A, 'solidFill'))
    if sf is None:
        return None
    clr = sf.find(qn(A, 'srgbClr'))
    if clr is not None:
        return clr.get('val', '').upper()
    sch = sf.find(qn(A, 'schemeClr'))
    if sch is not None:
        return 'scheme:' + sch.get('val', '')
    return None


def rect_of(spPr):
    if spPr is None:
        return None
    xfrm = spPr.find(qn(A, 'xfrm'))
    if xfrm is None:
        return None
    off = xfrm.find(qn(A, 'off'))
    ext = xfrm.find(qn(A, 'ext'))
    if off is None or ext is None:
        return None
    try:
        return (int(off.get('x')) / EMU_PER_PT,
                int(off.get('y')) / EMU_PER_PT,
                int(ext.get('cx')) / EMU_PER_PT,
                int(ext.get('cy')) / EMU_PER_PT)
    except (TypeError, ValueError):
        return None


def parse_slide(data):
    root = ET.fromstring(data)
    st = {
        'shape_types': Counter(),
        'font_sizes': Counter(),
        'fonts': Counter(),
        'bold': 0,
        'italic': 0,
        'run_colors': Counter(),
        'fill_colors': Counter(),
        'prst': Counter(),
        'pictures': 0,
        'pic_rects': [],
        'charts': 0,
        'tables': 0,
        'text_boxes': [],
        'shape_rects': [],
        'n_shapes': 0,
    }
    c_sld = root.find(qn(P, 'cSld'))
    if c_sld is None:
        return st
    sp_tree = c_sld.find(qn(P, 'spTree'))
    if sp_tree is None:
        return st
    for child in sp_tree:
        tag = child.tag.split('}')[-1]
        if tag == 'sp':
            st['shape_types']['autoshape'] += 1
            st['n_shapes'] += 1
            spPr = child.find(qn(P, 'spPr'))
            rect = rect_of(spPr)
            if rect:
                st['shape_rects'].append(rect)
            if spPr is not None:
                geom = spPr.find(qn(A, 'prstGeom'))
                if geom is not None:
                    st['prst'][geom.get('prst', '?')] += 1
                st['fill_colors'][fill_color(spPr) or 'none'] += 1
            tx_body = child.find(qn(P, 'txBody'))
            if tx_body is not None:
                has_text = False
                for para in tx_body.findall(qn(A, 'p')):
                    if any((t.text and t.text.strip()) for t in para.iter(qn(A, 't'))):
                        has_text = True
                    for r in para.findall(qn(A, 'r')):
                        rPr = r.find(qn(A, 'rPr'))
                        if rPr is None:
                            continue
                        sz = rPr.get('sz')
                        if sz:
                            st['font_sizes'][int(sz) / 100.0] += 1
                        if rPr.get('b') == '1':
                            st['bold'] += 1
                        if rPr.get('i') == '1':
                            st['italic'] += 1
                        col = fill_color(rPr)
                        if col:
                            st['run_colors'][col] += 1
                        for latin in rPr.findall(qn(A, 'latin')):
                            tf = latin.get('typeface')
                            if tf:
                                st['fonts'][tf] += 1
                        for ea in rPr.findall(qn(A, 'ea')):
                            tf = ea.get('typeface')
                            if tf:
                                st['fonts'][tf] += 1
                if has_text and rect:
                    st['text_boxes'].append(rect)
        elif tag == 'pic':
            st['shape_types']['picture'] += 1
            st['pictures'] += 1
            st['n_shapes'] += 1
            rect = rect_of(child.find(qn(P, 'spPr')))
            if rect:
                st['pic_rects'].append(rect)
        elif tag == 'graphicFrame':
            st['shape_types']['graphicFrame'] += 1
            st['n_shapes'] += 1
            if child.find('.//' + qn(C, 'chart')) is not None:
                st['charts'] += 1
            if child.find('.//' + qn(A, 'tbl')) is not None:
                st['tables'] += 1
        elif tag == 'grpSp':
            st['shape_types']['group'] += 1
            st['n_shapes'] += 1
        elif tag == 'cxnSp':
            st['shape_types']['connector'] += 1
            st['n_shapes'] += 1
    return st


def merge_stats(acc, st):
    for key in ('shape_types', 'font_sizes', 'fonts', 'run_colors',
                'fill_colors', 'prst'):
        acc[key].update(st[key])
    acc['bold'] += st['bold']
    acc['italic'] += st['italic']
    acc['pictures'] += st['pictures']
    acc['charts'] += st['charts']
    acc['tables'] += st['tables']
    acc['text_boxes'] += st['text_boxes']
    acc['shape_rects'] += st['shape_rects']
    acc['pic_rects'] += st['pic_rects']
    acc['n_shapes'] += st['n_shapes']


def analyze_file(path, n_sample):
    name = os.path.basename(path)
    if SKIP_PATTERN in name:
        return None
    with zipfile.ZipFile(path) as zf:
        files = slide_files(zf)
        total = len(files)
        idx = sample_indices(total, n_sample)
        sld_w, sld_h = get_sld_size(zf)
        acc = {
            'shape_types': Counter(), 'font_sizes': Counter(), 'fonts': Counter(),
            'bold': 0, 'italic': 0, 'run_colors': Counter(), 'fill_colors': Counter(),
            'prst': Counter(), 'pictures': 0, 'charts': 0, 'tables': 0,
            'text_boxes': [], 'shape_rects': [], 'pic_rects': [], 'n_shapes': 0,
        }
        for i in idx:
            st = parse_slide(zf.read(files[i]))
            merge_stats(acc, st)
    # margins from sampled rects
    xs = [r[0] for r in acc['shape_rects']]
    ys = [r[1] for r in acc['shape_rects']]
    left_margins = sorted(xs)[: max(1, len(xs) // 10)]
    top_margins = sorted(ys)[: max(1, len(ys) // 10)]
    return {
        'file': name,
        'slides_total': total,
        'slides_sampled': len(idx),
        'slide_size_pt': [sld_w, sld_h],
        'shape_types': dict(acc['shape_types']),
        'font_sizes': dict(acc['font_sizes'].most_common(12)),
        'fonts': dict(acc['fonts'].most_common(8)),
        'bold_ratio': round(acc['bold'] / max(1, acc['bold'] + acc['italic'] + 1), 3),
        'pictures': acc['pictures'],
        'charts': acc['charts'],
        'tables': acc['tables'],
        'prst': dict(acc['prst'].most_common(12)),
        'fill_colors': dict(acc['fill_colors'].most_common(12)),
        'run_colors': dict(acc['run_colors'].most_common(12)),
        'left_margin_min_pt': round(min(xs), 1) if xs else None,
        'left_margin_p10_pt': round(left_margins[0], 1) if left_margins else None,
        'top_margin_min_pt': round(min(ys), 1) if ys else None,
        'top_margin_p10_pt': round(top_margins[0], 1) if top_margins else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lib', required=True)
    ap.add_argument('--out', default='stats.json')
    ap.add_argument('--sample', type=int, default=6)
    args = ap.parse_args()

    files = sorted(f for f in os.listdir(args.lib) if f.endswith('.pptx'))
    out = {'generated_by': 'analyze_layout_lib.py', 'lib': args.lib,
           'sample_per_file': args.sample, 'files': {}, 'global': {}}
    for f in files:
        path = os.path.join(args.lib, f)
        try:
            rec = analyze_file(path, args.sample)
            if rec:
                out['files'][f] = rec
                print(f'[ok] {f}: {rec["slides_total"]} slides, sampled {rec["slides_sampled"]}')
            else:
                print(f'[skip] {f} (旁门左道)')
        except Exception as e:
            print(f'[err] {f}: {e}')
            out['files'][f] = {'error': str(e)}

    # global aggregation
    g_font = Counter()
    g_run = Counter()
    g_fill = Counter()
    g_prst = Counter()
    g_types = Counter()
    g_fonts = Counter()
    for rec in out['files'].values():
        if 'error' in rec:
            continue
        g_font.update({int(k): v for k, v in rec['font_sizes'].items()})
        g_run.update(rec['run_colors'])
        g_fill.update(rec['fill_colors'])
        g_prst.update(rec['prst'])
        g_types.update(rec['shape_types'])
        g_fonts.update(rec['fonts'])
    out['global'] = {
        'font_sizes': {str(k): v for k, v in g_font.most_common(20)},
        'run_colors': dict(g_run.most_common(20)),
        'fill_colors': dict(g_fill.most_common(20)),
        'prst': dict(g_prst.most_common(15)),
        'shape_types': dict(g_types),
        'fonts': dict(g_fonts.most_common(10)),
    }
    with open(args.out, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print(f'\nWrote {args.out}')
    print('Top font sizes (pt):', list(out['global']['font_sizes'].items())[:12])
    print('Top fill colors:', list(out['global']['fill_colors'].items())[:12])


if __name__ == '__main__':
    main()
