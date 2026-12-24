---
name: ppt-forge
description: 用 HTML 模板 + 代码渲染快速生成专业商务 PPT（封面/目录/过渡/结束/图文排版/图表），导出原生可编辑 .pptx。当用户要求制作 PPT、演示文稿、幻灯片，或提到 PPT 主题/页数/风格时使用。面向不懂设计的职场人士，无需设计经验。
---

# PPT Forge

让不会设计的职场人士，用一句话需求快速产出专业商务 PPT。

**核心路径**（与花叔 Design 项目一致，MIT 授权）：先做 **HTML 演示版**（960pt×540pt，浏览器可直接预览），再**一键导出原生可编辑 .pptx**（PowerPoint/WPS 中可直接改文字、调颜色、换图片）。

**默认不用图片生成 API**——所有图形、图表、装饰元素都用代码渲染（HTML/SVG），零成本、可复现、可批量。如需第三方生图 API，**必须先向用户确认**（见「图片策略」）。

## 何时使用

用户提出以下需求时使用本 skill：
- 制作 PPT / 演示文稿 / 幻灯片
- 生成某主题的商务汇报、方案、培训课件
- 把文字内容快速变成可编辑的专业幻灯片

## 前置条件（一次性环境检查）

在项目根目录（含 `package.json`）运行，全部通过才能开工：

```bash
node scripts/check_env.mjs   # 检查 node、playwright、pptxgenjs、python-pptx
```

缺什么按 `README.md` 的「环境准备」一节安装：`npm install`、`npx playwright install chromium`、`python -m pip install python-pptx`。

## 工作流程（5 步，不可跳过确认环节）

### 第 1 步：向用户提问，收集关键信息

开口制作前，必须向用户确认以下信息（缺哪个问哪个，一次性问完）：

| 必问项 | 选项示例 |
|---|---|
| PPT 主题/用途 | 商务汇报、产品介绍、培训课件、融资路演… |
| 页数/篇幅 | 5 页、10 页、20 页… |
| 风格偏好 | 商务蓝（默认）、沉稳深蓝金、活力红蓝（见 `references/style-system.md` 色板） |
| 品牌素材 | 有 logo/品牌色？上传文件或提供色值；无则用默认色板 |
| 内容素材 | 用户是否已提供文字/数据？没有则请用户提供或先出大纲 |
| 图片需求 | 需要照片类图片吗？（默认用代码渲染的占位图，见「图片策略」） |

### 第 2 步：先做 2-3 页样张，让用户确认方向

**绝不直接批量制作。** 先选 2–3 页代表页（建议：封面 + 1 个图文排版页 + 1 个图表页），生成 HTML 并截图/预览：

```bash
# 渲染样张 HTML 为 PNG 截图（浏览器内截图，用于快速预览）
node scripts/shot_slides.mjs --slides <样张目录> --out <截图目录>
```

把截图（或 HTML 预览链接）展示给用户，请其确认：**布局、配色、字号、整体风格方向**。

### 第 3 步：方向确认后批量制作

用户确认方向后，按 `references/page-types.md` 的页面类型手册逐页制作：

- 封面 → `templates/cover.html`
- 目录 → `templates/toc.html`
- 过渡 → `templates/divider.html`
- 结束 → `templates/ending.html`
- 文本图片 1–10 项 → `templates/text-image-1.html` ~ `text-image-10.html`
- 柱状图 → `templates/chart-bar.html`（原生可编辑）
- 饼图 / 折线图 → 先跑 `scripts/chart_png.mjs` 生成 PNG，再插入 `templates/chart-pie.html` / `chart-line.html`

每页一个 HTML 文件，放同目录（如 `out/pages/`）。**严格遵守「硬约束」**，违反会导致导出失败。

### 第 4 步：过程中提供风格变体

制作中用户若说「换个风格 / 再出一版」，用 `references/style-system.md` 的三套色板（商务蓝/深蓝金/红蓝）或改变布局（左文右图 ↔ 居中）快速产出变体，保持页数结构不变，只换视觉层。

### 第 5 步：导出 HTML 预览版 + 原生 .pptx

```bash
# 1) 浏览器预览索引页（可选，快速查看全部页面）
node scripts/make_preview_index.mjs --pages <页面目录> --out <预览目录>

# 2) 导出原生可编辑 .pptx（核心交付物）
node scripts/export_deck_pptx.mjs --slides <页面目录> --out <输出目录>/deck.pptx
```

导出后向用户交付：`deck.pptx`（可编辑成品）+ HTML 预览（浏览器快速查看效果）。

## 输入处理：公司模板 + Word + Excel（统一入口）

用户给的素材（公司模板 / Word / Excel）**一次处理**，不用分别跑多个脚本。用 `process_inputs.py` 统一入口，输出一个 `inputs.json`，Agent 读这一个文件就能拿到全部素材：

```bash
python scripts/process_inputs.py \
    --pptx "公司模板.pptx" \
    --docx "报告.docx" \
    --xlsx "数据.xlsx" \
    --out inputs.json \
    --assets-out assets/brand
```

- 任意参数可省略，只处理提供的输入；三个都不给会报错。
- 输出 `inputs.json` 包含三部分（给什么才有什么）：
  - `brand`：主题色板、字体、logo（来自 `--pptx`，logo 自动复制到 `--assets-out` 目录）
  - `word`：文档标题、章节结构、重要论点（来自 `--docx`）
  - `excel`：每个 sheet 的图表数据，自动判 bar/pie/line（来自 `--xlsx`）
- Agent 拿到 `inputs.json` 后：品牌元素套用 HTML 模板、Word 章节做大纲结构、Excel 数据渲染图表，一次成型。

**不支持**把公司 .pptx 直接当基底导入（HTML→PPTX 路线不读取现有母版）。有两条可用路径：

**路径 A（推荐）：提取品牌元素，全程套用**

`inputs.json` 的 `brand` 部分包含：主题色板 12 项（强调色、背景、文字等）、标题/正文字体、logo 图片（自动选网页友好格式，EMF 等会给出警告）。把色值/字体/logo 提供给 skill（或用户直接告知色值），HTML 模板全部使用这些品牌元素渲染。导出的 .pptx 即为公司品牌风格，**元素全部原生可编辑**。

**路径 B：导出后在 PowerPoint 里套母版**

生成的 .pptx 是原生对象，用户可在 PowerPoint/WPS 中「重用模板」或套用公司母版，内容保持可编辑。适合公司对版式有严格规范（固定页脚、页码、logo 位置）的场景。

**Word 提取逻辑**：文档标题、章节结构（标题层级）、**重要论点**（加粗文本、列表项、短段落，长段落取首句），输出 `sections`（章节+要点）和 `highlights`（强论点汇总）。Agent 按 `page-types.md` 生成对应页面：章节标题→过渡页，要点→图文页/编号列表页。

**Excel 提取逻辑**：自动识别每个 sheet 的表头与数据区，第一列为标签、其余列为数据系列；**自动判断图表类型**：多系列对比→柱状图（bar）、单系列+时间标签→折线图（line）、单系列+占比类→饼图（pie）。输出与 `chart_png.mjs` 完全兼容，直接渲染为 PNG 插入图表页。

**组合使用**：Word 提供内容框架、Excel 提供数据，两者可同时给，Agent 自动分工——Word 的章节做结构，Excel 的 sheet 做图表页。

## 硬约束（违反直接报错，不产出 PPTX）

HTML 必须遵守以下 4 条，这是 `scripts/html2pptx.js`（vendored，源自花叔 MIT 项目）的强制校验：

1. **div 不直接躺文字**——所有文字必须包在 `<p>`、`<h1>`–`<h6>`、`<span>` 内。
2. **无 CSS 渐变**——`background` 只允许纯色。
3. **背景只挂 div**——页面背景写在 `<body>` 上，不用 `<section>` 等容器做背景。
4. **图片用 `<img>`**——不用 CSS `background-image`、不用 `<svg>` 内联（图表等装饰用代码渲染后截图成 PNG，以 `<img>` 插入）。

详细规范见 `references/editable-pptx.md`。

## 画布与单位

- 画布：**960pt × 540pt**（16:9），对应 PPTX 的 `LAYOUT_WIDE`（13.333″×7.5″）。
- HTML 中 `body` 的 computed 尺寸必须精确 960×540pt（1pt = 4/3px，即 1280×720px @96dpi），±0.1″ 容差。
- 页边距 80pt，元素对齐网格（详见 `references/style-system.md`）。

## 图表策略

| 图表类型 | 实现方式 | 可编辑性 |
|---|---|---|
| 柱状图 | HTML 原生 div 色块（`templates/chart-bar.html`） | **可编辑**（PPT 内直接改） |
| 饼图 | 代码渲染 SVG → PNG（`scripts/chart_png.mjs`）→ `<img>` 插入 | 不可编辑（数据变更需重生成） |
| 折线图 | 代码渲染 SVG → PNG → `<img>` 插入 | 不可编辑（数据变更需重生成） |

饼图/折线图的可编辑性取舍需在制作前告知用户。柱状图优先（可编辑）。

## 图片策略

- **默认**：不调用任何图片生成 API。用 `scripts/make_placeholder_art.mjs` 生成代码渲染的商务占位图（`assets/examples/`），或直接用纯色形状/色块做装饰。
- **需要真实照片**（产品图、人物、场景）：必须**先向用户确认**使用第三方图片生成 API，并告知可能产生的费用/等待时间；用户确认后才能调用，且生成图统一落盘到 `assets/generated/`。
- **用户提供素材**：用户上传的图片放 `assets/uploads/`，HTML 中用 `<img>` 引用相对路径。

## 命令速查

| 命令 | 用途 |
|---|---|
| `node scripts/check_env.mjs` | 环境自检（node/playwright/pptxgenjs/python-pptx） |
| `node scripts/shot_slides.mjs --slides <目录> --out <目录>` | HTML 页面 → PNG 截图（预览用） |
| `node scripts/chart_png.mjs --data <数据.json> --out <输出.png>` | 图表数据 JSON → PNG（饼图/折线图） |
| `node scripts/make_preview_index.mjs --slides <目录> --shots <截图目录> --out <索引.html>` | 生成浏览器预览索引页（自包含单文件） |
| `node scripts/make_placeholder_art.mjs --out assets/examples` | 生成商务占位图 |
| `node scripts/export_deck_pptx.mjs --slides <目录> --out <文件.pptx>` | **HTML 目录 → 原生可编辑 .pptx** |
| `python scripts/analyze_layout_lib.py --lib <版式库目录> --out stats.json --sample 6` | 版式库统计（可复现设计依据） |
| `python scripts/process_inputs.py --pptx <模板.pptx> --docx <文档.docx> --xlsx <数据.xlsx> --out inputs.json [--assets-out assets/brand]` | **统一输入入口**：一次处理公司模板+Word+Excel，输出合并的 inputs.json |
| `python scripts/extract_brand.py --pptx <公司模板.pptx> --out brand.json [--assets-out assets/brand]` | 底层：单独提取公司模板品牌色/字体/logo |
| `python scripts/extract_word.py --docx <文档.docx> --out word-points.json` | 底层：单独提取 Word 章节结构与重要论点 |
| `python scripts/extract_excel.py --xlsx <数据.xlsx> --out charts.json` | 底层：单独提取 Excel 数据并生成图表 JSON（自动判断 bar/pie/line） |

## 目录结构

```
ppt-forge/
├── SKILL.md                  # 本文件（skill 主文档）
├── README.md                 # 英文说明（GitHub 展示）
├── README.zh-CN.md           # 中文说明
├── package.json              # 依赖：pptxgenjs、playwright
├── scripts/                  # 工具脚本（见命令速查）
│   ├── check_env.mjs         # 环境自检（需补写，见 TODO）
│   ├── html2pptx.js          # vendored（MIT，花叔）核心转换引擎
│   ├── export_deck_pptx.mjs  # vendored（MIT，花叔）导出 CLI
│   └── ...
├── templates/                # 页面模板（封面/目录/过渡/结束/图文1-10/图表）
├── references/
│   ├── style-system.md       # 从 2000+ 页版式库提炼的设计规范
│   ├── page-types.md         # 页面类型手册
│   ├── editable-pptx.md      # HTML→PPTX 硬约束（vendored，MIT 署名）
│   ├── workflow.md           # 详细工作流（含提问清单、变体策略）
│   └── chart-recipes.md      # 图表数据格式与渲染配方
├── assets/
│   ├── examples/             # 示例图、占位图
│   └── generated/            # 用户确认后生成的图片（如有）
├── tests/                    # 测试（转换、约束、内容断言）
└── out/                      # 输出目录（截图、预览、pptx）
```

## 质量自检清单（交付前逐项过）

1. 每页 HTML 都过了硬约束 4 条（`export_deck_pptx.mjs` 未报约束错误）。
2. 页数、页序与用户确认的一致。
3. 每页标题清晰、要点完整、无文字溢出/重叠（导出时引擎会校验纵向溢出）。
4. 配色符合用户确认的风格，强调色 ≤ 3 处/页。
5. 图表有结论性副标题与数据来源。
6. 交付 .pptx 可正常打开、文字可编辑、图片清晰。
7. 同步提供 HTML 预览版（浏览器查看）。

## 参考资料

- 详细工作流与提问话术 → `references/workflow.md`
- 设计规范（字号/配色/间距/布局）→ `references/style-system.md`
- 页面类型与模板选择 → `references/page-types.md`
- HTML→PPTX 硬约束细节 → `references/editable-pptx.md`
- 图表数据格式 → `references/chart-recipes.md`
