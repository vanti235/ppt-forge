#!/usr/bin/env python3
"""
extract_word.py — 从 Word 文档提取重要论点，输出结构化 JSON。

提取内容：
- 文档标题（首个标题或首段）
- 章节结构（Heading 1-4 层级）
- 每章要点：加粗文本、列表项、短段落（自动识别论点）
- 数字/百分比等关键数据标记

用法：
  python scripts/extract_word.py --docx "文档.docx" --out word-points.json

输出 JSON 结构：
{
  "source": "...",
  "title": "...",
  "sections": [
    { "level": 1, "heading": "...", "points": ["..."], "paragraphs": ["..."] }
  ],
  "highlights": ["加粗/列表中的强论点", ...]
}

要点识别规则：加粗文本 > 列表项 > 长度 <= 60 字的短段落。超长段落只取首句作为论点。
"""
import argparse
import json
import re

from docx import Document


def split_points(text):
    """把长文本拆成要点：优先按句号/分号，其次按换行。"""
    text = text.strip()
    if not text:
        return []
    parts = re.split(r'[。；;！!？?\n]', text)
    return [p.strip() for p in parts if p.strip()]


def is_point_text(text):
    """判断文本是否适合作为要点：非空、长度适中。"""
    t = text.strip()
    return bool(t) and len(t) <= 80


def extract_word(docx_path):
    doc = Document(docx_path)

    # 章节容器：当前层级标题下的内容
    sections = []
    current = None

    for para in doc.paragraphs:
        style = (para.style.name or '').lower()
        text = para.text.strip()
        if not text:
            continue

        # 标题层级识别
        if style.startswith('heading') or style in ('title', 'subtitle'):
            m = re.search(r'\d+', style)
            level = int(m.group()) if m else 1
            # 文档主标题（level 0/title 或第一个大标题）
            if current is None and (style in ('title', 'subtitle') or level <= 1):
                current = {'level': level, 'heading': text, 'points': [], 'paragraphs': []}
                sections.append(current)
                continue
            # 新章节开始
            if current is None or level <= current['level']:
                current = {'level': level, 'heading': text, 'points': [], 'paragraphs': []}
                sections.append(current)
                continue
            # 嵌套章节：作为当前章节的子项处理（简化为同层合并）
            current = {'level': level, 'heading': text, 'points': [], 'paragraphs': []}
            sections.append(current)
            continue

        # 正文：判断是否为要点
        bold = any(run.bold for run in para.runs if run.text.strip())
        is_list = style.startswith('list') or 'list' in style

        if bold and is_point_text(text):
            # 加粗文本视为论点
            if current:
                current['points'].append(text)
        elif is_list and is_point_text(text):
            # 列表项视为要点
            if current:
                current['points'].append(text)
        else:
            # 普通段落：拆句提取短论点，长段落存原文
            if current:
                for piece in split_points(text):
                    if is_point_text(piece):
                        if piece not in current['points']:
                            current['points'].append(piece)
                    else:
                        current['paragraphs'].append(text)
                        break

    # 文档标题：第一个章节的标题，或首段
    doc_title = sections[0]['heading'] if sections else ''
    if not doc_title:
        for para in doc.paragraphs:
            if para.text.strip():
                doc_title = para.text.strip()
                break

    # 强论点汇总：所有章节的要点，按出现顺序去重
    highlights = []
    for s in sections:
        for p in s['points']:
            if p not in highlights:
                highlights.append(p)

    return {
        'source': str(docx_path),
        'title': doc_title,
        'sections': sections,
        'highlights': highlights,
    }


def main():
    ap = argparse.ArgumentParser(description='从 Word 文档提取重要论点')
    ap.add_argument('--docx', required=True, help='Word 文档路径')
    ap.add_argument('--out', default='word-points.json', help='输出 JSON 路径')
    args = ap.parse_args()

    result = extract_word(args.docx)
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f'✓ 已输出 {args.out}')
    print(f'  标题: {result["title"]}')
    print(f'  章节数: {len(result["sections"])}')
    print(f'  要点总数: {len(result["highlights"])}')
    for s in result['sections'][:5]:
        print(f'    [{s["level"]}] {s["heading"]}（{len(s["points"])} 要点）')


if __name__ == '__main__':
    main()
