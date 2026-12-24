#!/usr/bin/env python3
"""
extract_brand.py — 从公司 .pptx 模板中提取品牌元素，输出 brand.json。

提取内容：
- 主题色板：theme1.xml 的 clrScheme（主色/辅色/强调色 1-6/背景/文字）
- 字体：majorFont / minorFont（标题字体 / 正文字体）
- 图片：ppt/media/ 下所有图片（通常 logo 是其中之一，可用 --logo 指定）

用法：
  python scripts/extract_brand.py --pptx "公司模板.pptx" --out brand.json [--logo 图片文件名] [--assets-out assets/brand]

输出 brand.json 可直接提供给 ppt-forge skill，作为该 PPT 的品牌色/字体/logo 依据。
"""
import argparse
import json
import re
import shutil
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}

# clrScheme 元素 -> 中文语义
COLOR_MAP = {
    'dk1': '深色1（正文文字）',
    'lt1': '浅色1（背景）',
    'dk2': '深色2',
    'lt2': '浅色2',
    'accent1': '强调色1',
    'accent2': '强调色2',
    'accent3': '强调色3',
    'accent4': '强调色4',
    'accent5': '强调色5',
    'accent6': '强调色6',
    'hlink': '超链接',
    'folHlink': '已访问链接',
}


def color_to_hex(color_elem):
    """从 <a:srgbClr val="RRGGBB"/> 或 <a:sysClr ... lastClr="RRGGBB"/> 提取十六进制色值。"""
    if color_elem is None:
        return None
    child = color_elem.find('a:srgbClr', NS)
    if child is not None:
        return '#' + (child.get('val') or '').upper()
    child = color_elem.find('a:sysClr', NS)
    if child is not None:
        last = child.get('lastClr')
        if last:
            return '#' + last.upper()
    return None


def extract_theme(pptx_path):
    """读取 theme1.xml，返回 色板 + 字体。"""
    with zipfile.ZipFile(pptx_path) as z:
        theme_xml = z.read('ppt/theme/theme1.xml')
    root = ET.fromstring(theme_xml)

    palette = {}
    clr_scheme = root.find('a:themeElements/a:clrScheme', NS)
    if clr_scheme is not None:
        for elem in clr_scheme:
            tag = elem.tag.split('}')[-1]
            label = COLOR_MAP.get(tag, tag)
            palette[label] = color_to_hex(elem)

    fonts = {}
    font_scheme = root.find('a:themeElements/a:fontScheme', NS)
    if font_scheme is not None:
        for elem in font_scheme:
            tag = elem.tag.split('}')[-1]
            if tag in ('majorFont', 'minorFont'):
                latin = elem.find('a:latin', NS)
                ea = elem.find('a:ea', NS)
                fonts[tag] = {
                    'latin': latin.get('typeface') if latin is not None else None,
                    'ea': ea.get('typeface') if ea is not None else None,
                }
    return palette, fonts


def extract_images(pptx_path):
    """列出 ppt/media/ 下所有图片，返回 [{name, path_in_zip, size, ext}]。"""
    images = []
    with zipfile.ZipFile(pptx_path) as z:
        for info in z.infolist():
            if info.filename.startswith('ppt/media/') and not info.is_dir():
                images.append({
                    'name': info.filename.split('/')[-1],
                    'size': info.file_size,
                    'ext': info.filename.rsplit('.', 1)[-1].lower() if '.' in info.filename else '',
                })
    images.sort(key=lambda x: x['size'])
    return images


# HTML <img> 可渲染的网页友好格式
RASTER_EXTS = {'png', 'jpg', 'jpeg', 'webp', 'gif', 'bmp'}
# 非网页格式（需转换才能用在 HTML 里）
META_EXTS = {'emf', 'wmf'}


def pick_logo(images, explicit=None):
    """选择 logo：显式指定 > 网页友好格式中最小的 > 兜底第一张。"""
    if explicit:
        return explicit, None
    raster = [im for im in images if im['ext'] in RASTER_EXTS]
    if raster:
        return raster[0]['name'], None
    if images:
        return images[0]['name'], (
            f"自动选择的 logo 为 {images[0]['ext'].upper()} 格式，HTML 无法直接渲染。"
            f"请用 --logo 指定 PNG/JPG 图片，或将该图转换为 PNG 后使用。"
        )
    return None, '模板中未找到图片，无法自动识别 logo。'


def main():
    ap = argparse.ArgumentParser(description='从 .pptx 模板提取品牌元素（色板/字体/logo）')
    ap.add_argument('--pptx', required=True, help='公司 .pptx 模板路径')
    ap.add_argument('--out', default='brand.json', help='输出 brand.json 路径')
    ap.add_argument('--logo', default=None, help='指定 logo 图片文件名（默认取第一张小图）')
    ap.add_argument('--assets-out', default=None, help='logo 复制目标目录（可选）')
    args = ap.parse_args()

    pptx_path = Path(args.pptx)
    if not pptx_path.exists():
        print(f'[err] 文件不存在: {pptx_path}')
        raise SystemExit(1)

    palette, fonts = extract_theme(pptx_path)
    images = extract_images(pptx_path)

    # logo 选择：显式指定 > 网页友好格式（PNG/JPG）> 兜底第一张 + 警告
    logo_name, logo_warning = pick_logo(images, args.logo)
    logo_path_in_zip = f'ppt/media/{logo_name}' if logo_name else None

    brand = {
        'source': str(pptx_path),
        'palette': palette,
        'fonts': fonts,
        'images': images,
        'logo': {
            'name': logo_name,
            'path_in_zip': logo_path_in_zip,
        },
        'warnings': [w for w in [logo_warning] if w],
    }

    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(brand, f, ensure_ascii=False, indent=2)
    print(f'✓ 已输出 {args.out}')
    print(f'  色板: {len(palette)} 项')
    for k, v in list(palette.items())[:6]:
        print(f'    {k}: {v}')
    print(f'  字体: {fonts}')
    print(f'  图片 {len(images)} 张，logo: {logo_name}')
    if logo_warning:
        print(f'  [注意] {logo_warning}')

    # 可选：把 logo 复制出来，供 HTML <img> 直接使用
    if logo_name and args.assets_out:
        dest_dir = Path(args.assets_out)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / logo_name
        with zipfile.ZipFile(pptx_path) as z:
            with open(dest, 'wb') as out:
                out.write(z.read(f'ppt/media/{logo_name}'))
        print(f'✓ logo 已复制 -> {dest}')


if __name__ == '__main__':
    main()
