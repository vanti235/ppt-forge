# 图表配方（Chart Recipes）

> 图表数据的 JSON 格式与渲染方法。柱状图走原生 HTML（可编辑）；饼图/折线图走 `scripts/chart_png.mjs` 渲染 PNG。

## 1. 柱状图（chart-bar.html，原生可编辑）

**模板**：`templates/chart-bar.html`——不读 JSON，直接改模板里的 `<div class="bar">` 高度与标签。

**结构**（模板内注释标了替换点）：
- 标题 24–28pt + 副标题（结论，14pt）
- 柱体：`div.bar`，高度 = 数值/最大值 × 柱区高度（HTML 里写死百分比即可）
- 数值标签：柱顶，12pt 加粗
- 横轴标签：10–12pt
- 网格线：1pt 浅线，每 25% 一条
- 多系列：并列柱，系列色按主色板梯度（主色 → 辅色）

**示例数据**（3 系列季度对比）：

```
Q1   Q2   Q3   Q4
营收  80   95   120  150
利润  20   30   45   60
```

**注意**：柱高必须用 HTML 高度百分比，导出后是 PPT 原生矩形，用户可直接在 PPT 里改颜色/删柱。

## 2. 饼图（chart-pie.html + chart_png.mjs，PNG 不可编辑）

**数据 JSON 格式**（`assets/examples/chart-pie.json` 为示例）：

```json
{
  "type": "pie",
  "title": "收入结构",
  "labels": ["主营业务", "增值服务", "创新业务", "其他"],
  "series": [{ "name": "收入占比", "values": [58, 24, 12, 6] }],
  "width": 640,
  "height": 400
}
```

**渲染**：

```bash
node scripts/chart_png.mjs --data assets/examples/chart-pie.json --out assets/examples/chart-pie.png
```

**模板**：`templates/chart-pie.html` 用 `<img src="../assets/examples/chart-pie.png">` 插入，右侧配图例或要点文字。

**注意**：
- 饼图最多 5–6 个切片，多于 6 项合并为「其他」。
- 数值必须 ≥ 0，总和 ≠ 100 也没关系（脚本按比例归一化）。
- PNG 不可编辑，**交付前须告知用户**。

## 3. 折线图（chart-line.html + chart_png.mjs，PNG 不可编辑）

**数据 JSON 格式**（`assets/examples/chart-line.json` 为示例）：

```json
{
  "type": "line",
  "title": "用户增长",
  "labels": ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"],
  "series": [{ "name": "活跃用户（万）", "values": [310, 325, 342, 360, 378, 400, 422, 448, 470, 490, 512, 536] }],
  "width": 640,
  "height": 400
}
```

**渲染**：

```bash
node scripts/chart_png.mjs --data assets/examples/chart-line.json --out assets/examples/chart-line.png
```

**模板**：`templates/chart-line.html` 用 `<img>` 插入 PNG + 结论副标题。

**注意**：
- 折线图适合 ≥ 6 个时间点；少于 6 点用柱状图更合适。
- 最多 3 条线（系列过多会糊），超出合并或拆页。
- PNG 不可编辑，**交付前须告知用户**。

## 4. 其他图表（暂不内置）

- **表格页**：用 text-image 布局的卡片列表模拟，或后续扩展。
- **时间轴/流程图**：用 text-image-5/7（编号要点）表达，或后续扩展。
- **地图页**：暂不内置，用图文页替代。

如需扩展，在 `scripts/chart_png.mjs` 中新增 `type`（如 `bar`/`table`）与对应 SVG 渲染函数，数据格式与本文件保持一致。
