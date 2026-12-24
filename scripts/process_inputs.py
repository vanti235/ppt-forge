#!/usr/bin/env python3
"""
process_inputs.py — 统一输入处理入口

一次处理公司 PPT 模板 + Word 文档 + Excel 数据，输出合并的 inputs.json，
让 Agent 只读一个文件就能拿到全部素材，无需分别跑三个提取脚本。

用法（任意参数可省略，只处理提供的输入）：
  python scripts/process_inputs.py \
      --pptx "公司模板.pptx" \
      --docx "报告.docx" \
      --xlsx "数据.xlsx" \
      --out inputs.json [--assets-out assets/brand]

输出 inputs.json：
{
  "brand": { 色板, 字体, logo, ... },     # 来自 --pptx
  "word":  { 标题, 章节, 要点, ... },      # 来自 --docx
  "excel": { charts: [图表数据...] }       # 来自 --xlsx
}
"""
import argparse
import json
import sys
from pathlib import Path

# 复用三个提取脚本的函数（同目录）
sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_brand import extract_theme, extract_images, pick_logo  # noqa: E402
from extract_word import extract_word as extract_word_doc  # noqa: E402
from extract_excel import extract_sheet, load_workbook  # noqa: E402


def process_pptx(pptx_path, assets_out=None):
    """提取公司模板品牌元素。"""
    palette, fonts = extract_theme(pptx_path)
    images = extract_images(pptx_path)
    logo_name, logo_warning = pick_logo(images, None)
    logo_path = f'ppt/media/{logo_name}' if logo_name else None

    # 复制 logo 到 assets_out
    if logo_name and assets_out:
        from zipfile import ZipFile
        dest_dir = Path(assets_out)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / logo_name
        with ZipFile(pptx_path) as z:
            with open(dest, 'wb') as out:
                out.write(z.read(f'ppt/media/{logo_name}'))

    return {
        'palette': palette,
        'fonts': fonts,
        'images': images,
        'logo': {'name': logo_name, 'path_in_zip': logo_path},
        'warnings': [w for w in [logo_warning] if w],
    }


def process_docx(docx_path):
    """提取 Word 论点结构。"""
    return extract_word_doc(docx_path)


def process_xlsx(xlsx_path):
    """提取 Excel 图表数据。"""
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    charts = []
    for ws in wb.worksheets:
        chart = extract_sheet(ws)
        if chart:
            charts.append(chart)
    return {'charts': charts}


def main():
    ap = argparse.ArgumentParser(description='统一输入处理：公司模板 + Word + Excel')
    ap.add_argument('--pptx', default=None, help='公司 .pptx 模板路径')
    ap.add_argument('--docx', default=None, help='Word 文档路径')
    ap.add_argument('--xlsx', default=None, help='Excel 文件路径')
    ap.add_argument('--out', default='inputs.json', help='输出 inputs.json 路径')
    ap.add_argument('--assets-out', default=None, help='logo 复制目标目录（可选）')
    args = ap.parse_args()

    if not any([args.pptx, args.docx, args.xlsx]):
        print('[err] 至少提供 --pptx / --docx / --xlsx 之一')
        raise SystemExit(1)

    result = {}
    if args.pptx:
        result['brand'] = process_pptx(args.pptx, args.assets_out)
        print(f'✓ 品牌元素: {len(result["brand"]["palette"])} 色, '
              f'logo={result["brand"]["logo"]["name"]}')
    if args.docx:
        result['word'] = process_docx(args.docx)
        print(f'✓ Word: 标题「{result["word"]["title"]}」, '
              f'{len(result["word"]["sections"])} 章节, '
              f'{len(result["word"]["highlights"])} 要点')
    if args.xlsx:
        result['excel'] = process_xlsx(args.xlsx)
        print(f'✓ Excel: {len(result["excel"]["charts"])} 张图表')

    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f'\n✓ 已输出 {args.out}（含 {len(result)} 类输入）')


if __name__ == '__main__':
    main()
