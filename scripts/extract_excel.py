#!/usr/bin/env python3
"""
extract_excel.py — 从 Excel 文件提取数据，生成图表数据 JSON。

每个 sheet 识别为一张图表，自动判断类型（bar/pie/line），输出与
scripts/chart_png.mjs 兼容的格式。

识别规则：
- 第一行有文本 → 视为表头（列名）
- 第一列 → 标签（labels）
- 其余列 → 数据系列（series）

图表类型判断：
- 1 个数据列 + 标签含时间（年/月/日/季度）→ line
- 1 个数据列 + 数值和为 100 / 标签含"占比|比例|份额" → pie
- 其他（多系列对比）→ bar

用法：
  python scripts/extract_excel.py --xlsx "数据.xlsx" --out charts.json [--sheet 名称]

输出：
{
  "source": "...",
  "charts": [
    {
      "sheet": "Sheet1",
      "type": "bar",
      "title": "...",
      "labels": ["Q1", "Q2"],
      "series": [{ "name": "营收", "values": [62, 78] }],
      "width": 640, "height": 400
    }
  ]
}
"""
import argparse
import json
import re

from openpyxl import load_workbook

TIME_RE = re.compile(r'(\d{4}[年/-]\d{1,2}|\d{1,2}[月/]|\d{1,2}日|Q[1-4]|季度)', re.IGNORECASE)
PCT_RE = re.compile(r'(占比|比例|份额|百分比|结构)', re.IGNORECASE)


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def clean_label(v):
    if v is None:
        return ''
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def detect_type(labels, series_values, title):
    """判断图表类型。"""
    n_series = len(series_values)
    if n_series == 1:
        total = sum(series_values[0])
        label_text = ' '.join(labels) + ' ' + (title or '')
        if total == 100 or PCT_RE.search(label_text):
            return 'pie'
        if TIME_RE.search(label_text):
            return 'line'
    # 多系列或一般单系列 → 柱状
    return 'bar'


def extract_sheet(ws):
    """从 worksheet 提取一张图表数据。返回 None 如果无有效数据。"""
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return None

    # 找表头行：第一行（或前几行）包含文本
    header_idx = None
    for i, row in enumerate(rows[:5]):
        if any(isinstance(c, str) and c.strip() for c in row):
            header_idx = i
            break
    if header_idx is None:
        return None

    header = [clean_label(c) for c in rows[header_idx]]
    data_rows = rows[header_idx + 1:]

    # 找数据列：至少有一列含数字
    n_cols = len(header)
    series_cols = []
    for c in range(1, n_cols):  # 第 0 列是标签
        col_vals = [r[c] for r in data_rows if c < len(r) and is_number(r[c])]
        if col_vals:
            series_cols.append((header[c] if header[c] else f'系列{c}', [float(v) for v in col_vals]))

    if not series_cols:
        return None

    labels = []
    for r in data_rows:
        if r and r[0] is not None:
            labels.append(clean_label(r[0]))

    # 标签数与数据行数对齐
    n_data = len(data_rows)
    if len(labels) < n_data:
        labels += [f'行{i + 1}' for i in range(len(labels), n_data)]
    labels = labels[:n_data]

    series = [{'name': name, 'values': values[:n_data]} for name, values in series_cols]
    # 补齐数值长度
    for s in series:
        s['values'] = s['values'] + [0] * (n_data - len(s['values']))

    title = ws.title
    title_text = f'{ws.title} - {header[1]}' if len(header) > 1 and header[1] else ws.title
    chart_type = detect_type(labels, [s['values'] for s in series], title_text)

    return {
        'sheet': ws.title,
        'type': chart_type,
        'title': title_text,
        'labels': labels,
        'series': series,
        'width': 640,
        'height': 400,
    }


def main():
    ap = argparse.ArgumentParser(description='从 Excel 提取数据生成图表 JSON')
    ap.add_argument('--xlsx', required=True, help='Excel 文件路径')
    ap.add_argument('--out', default='charts.json', help='输出 JSON 路径')
    ap.add_argument('--sheet', default=None, help='只处理指定 sheet（默认全部）')
    args = ap.parse_args()

    wb = load_workbook(args.xlsx, data_only=True, read_only=True)
    charts = []
    for ws in wb.worksheets:
        if args.sheet and ws.title != args.sheet:
            continue
        chart = extract_sheet(ws)
        if chart:
            charts.append(chart)

    result = {
        'source': str(args.xlsx),
        'charts': charts,
    }
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f'✓ 已输出 {args.out}')
    print(f'  图表数: {len(charts)}')
    for c in charts:
        print(f'    [{c["type"]}] {c["sheet"]}: {len(c["labels"])} 标签, {len(c["series"])} 系列')


if __name__ == '__main__':
    main()
