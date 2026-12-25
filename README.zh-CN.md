# PPT Forge

[English](README.md) | **中文**

> 用 AI 快速生成专业商务 PPT，无需设计功底。

**PPT Forge** 是一个 AI Agent 技能，把一句需求（主题、页数、风格）变成一份专业、**完全可编辑**的 PowerPoint 成品。核心路径与花叔 Design 项目一致：**先做 HTML 演示版 → 一键导出原生可编辑 .pptx**——浏览器里先看效果，PowerPoint/WPS 里改文字、调颜色、换图片，全都可以直接改。

本技能凝聚了**十余年 PPT 实战经验**——作者长期从事 PPT 页面美化、书籍排版出版与培训授课，将一线打磨出的设计理念与制作方法，沉淀为这套可复用的设计规范与模板，让 AI 生成的 PPT 直接达到专业水准。

适用于 Claude Code、Codex、Hermes Agent 等主流 AI Agent。

## ✨ 核心特性

- **默认就专业**——从 2000+ 页版式库中提炼的排版规律：字号层级、配色体系、元素间距、网格布局，拿来即用。
- **原生可编辑成品**——导出的 .pptx 里是真实文本框、形状和原生柱状图，不是一张图片。改文字、换颜色、拖动元素，在 PowerPoint 里都能直接操作。
- **HTML 先行的工作流**——设计决策发生在成本极低的 HTML 样张上。先出 2-3 页样张确认方向，再批量制作，避免返工。
- **多风格变体**——三套预设色板（商务蓝、深蓝金、活力红蓝）+ 多种布局变体，随时切换。
- **代码渲染图形**——图表、图标、装饰元素全部用代码（HTML/SVG）渲染，默认零成本、可复现，不调用图片生成 API。
- **可选生图**——第三方图片生成 API 仅在用户明确要求时启用，且需先确认。

## 📦 支持的页面类型

| 类别 | 页面 |
|---|---|
| 结构页 | 封面、目录、过渡页、结束页 |
| 文本图片排版 | 1–10 项（左文右图、卡片网格、编号要点列表等） |
| 图表类 | 柱状图（原生可编辑）、饼图、折线图 |

## 🖼️ 示例（均为本 skill 实拍生成）

### 结构页

**封面页**

![封面页](assets/examples/demo/cover.png)

**目录页**

![目录页](assets/examples/demo/toc.png)

**过渡页**

![过渡页](assets/examples/demo/divider.png)

**结束页**

![结束页](assets/examples/demo/ending.png)

### 文本图片排版（1–10 项）

**1 项 · 左文右大图**

![图文1项](assets/examples/demo/text-image-1.png)

**2 项 · 双栏卡片**

![图文2项](assets/examples/demo/text-image-2.png)

**3 项 · 三栏卡片**

![图文3项](assets/examples/demo/text-image-3.png)

**4 项 · 2×2 田字格**

![图文4项](assets/examples/demo/text-image-4.png)

**5 项 · 左文右编号要点**

![图文5项](assets/examples/demo/text-image-5.png)

**10 项 · 五行两列**

![图文10项](assets/examples/demo/text-image-10.png)

（6–9 项的布局同属同一视觉体系，见 `templates/` 目录。）

### 图表

**柱状图（原生可编辑）**

![柱状图](assets/examples/demo/chart-bar.png)

**饼图**

![饼图](assets/examples/demo/chart-pie.png)

**折线图**

![折线图](assets/examples/demo/chart-line.png)

### 风格变体

同一内容、不同色板——每套都是完整可编辑的成品：

**商务蓝（默认）**

![商务蓝](assets/examples/demo/cover.png)

**深蓝金**

![深蓝金](assets/examples/demo/cover-deepblue-gold.png)

**活力红蓝**

![活力红蓝](assets/examples/demo/cover-vibrant-redblue.png)

另附完整 6 页示例成品：[`out/examples.pptx`](out/examples.pptx)。

## 🎨 如何选择风格

不懂设计也能定风格——skill 通过**三层机制**帮你做决定：

**第 1 层：告诉 Agent 你的偏好（工作流第 1 步）**

开始制作时，Agent 会问主题、页数、**风格偏好**和品牌素材。从三套预设色板里挑（或直接说"你来定"用安全默认）：

| 色板 | 气质 | 适用场景 |
|---|---|---|
| **商务蓝**（默认） | 稳重、可靠、商务感 | 汇报、复盘、通用商务——最稳妥的选择 |
| **深蓝金** | 高级、沉稳、有质感 | 路演、高管汇报、年度/颁奖类 |
| **活力红蓝** | 醒目、年轻、有活力 | 市场推广、产品发布、面向年轻受众 |

**第 2 层：先看再定（样张确认）**

这是真正的决策点：Agent 先做 2–3 页样张（封面 + 内容 + 图表）给你看截图，**你在这里确认风格**。感觉不对就要求调整或换色板——样张改动成本极低，你是在 2–3 页上做方向决策，而不是在 20 页成品上改。

**第 3 层：制作中换变体（中途改变主意也来得及）**

批量制作开始后，仍可要求换风格（如"整套换成金色色板"）。Agent 会出 2–3 个变体——内容、页数不变，只换视觉层——你挑一个即可。

**品牌色优先。** 你提供品牌色/logo 时，skill 直接用你的品牌色板，优先级高于预设色板。拿不准就回复"不确定"，Agent 默认用商务蓝出样张，你再从样张里决定。

## 📥 输入处理：公司模板 + Word + Excel（一条命令搞定）

公司模板、Word 文档、Excel 文件可以**一次处理**，不用分开跑多个脚本。统一入口输出一个 `inputs.json`，Agent 读这一个文件就能拿到全部素材：

```bash
python scripts/process_inputs.py \
    --pptx "公司模板.pptx" \
    --docx "报告.docx" \
    --xlsx "数据.xlsx" \
    --out inputs.json \
    --assets-out assets/brand
```

- 任意参数可省略，只处理提供的输入；三个都不给会报错。
- `inputs.json` 包含三部分（给什么才有什么）：`brand`（来自 `--pptx` 的色板/字体/logo）、`word`（来自 `--docx` 的章节/论点）、`excel`（来自 `--xlsx` 的图表数据，自动判 bar/pie/line）。
- Agent 拿到后：品牌元素套用模板、Word 章节做大纲结构、Excel 数据渲染图表，一次成型。

**skill 不能直接把公司 .pptx 当基底导入**（它从 HTML 构建 PPT）。复现公司风格有两条路径：

**路径 A（推荐）：提取品牌元素，全程套用**

`inputs.json` 的 `brand` 部分包含：主题色板 12 项、标题/正文字体、logo（自动选 PNG/JPG 等网页友好格式，EMF/WMF 会提示先转换）。把生成的 `inputs.json`（或直接告诉 Agent 品牌色值）交给 skill，所有模板按品牌元素渲染。导出的 .pptx 即为公司品牌风格，**元素全部原生可编辑**。

**路径 B：导出后在 PowerPoint 里套母版**

导出的 .pptx 是原生对象，可在 PowerPoint/WPS 中「重用模板」或套用公司母版，内容保持可编辑。适合公司对版式有严格规范（固定页脚、页码、logo 位置）的场景。

**Word 提取逻辑**：文档标题、章节结构（标题层级）、**重要论点**（加粗文本、列表项、短段落；长段落取首句）。输出含 `sections`（章节+要点）与 `highlights`（强论点汇总），Agent 据此生成过渡页、内容页、图表页。

**Excel 提取逻辑**：自动识别每个 sheet 的表头与数据区（第一列为标签，其余列为系列）；**自动判断图表类型**——多系列对比→柱状图、单系列且标签含时间→折线图、单系列且为占比→饼图。输出格式与 `chart_png.mjs` 完全兼容，直接渲染 PNG 插入图表模板。

**组合使用**：Word 提供内容框架、Excel 提供数据，可同时给——Word 的章节做大纲结构，Excel 的 sheet 做图表页，Agent 自动分工。

此外，工作流第 1 步会主动询问品牌素材——你有公司模板或品牌色，直接说明即可。

## 🚀 快速开始

### 1. 环境准备

需要 Node.js ≥ 18、Python 3 + `python-pptx`：

```bash
npm install
npx playwright install chromium
python -m pip install python-pptx
node scripts/check_env.mjs   # 环境自检
```

### 2. 使用技能

让加载了本技能的 AI Agent（Claude Code / Codex / Hermes Agent）帮你做 PPT，例如：

> 帮我做一份 10 页的「2026 年度业务复盘」PPT，商务蓝风格，先出 2-3 页样张让我看方向

Agent 会按以下流程执行：

1. **提问**——收集主题、页数、风格偏好、品牌素材。
2. **样张**——先做 2-3 页代表页（封面 + 内容 + 图表），截图展示。
3. **确认**——等你确认布局、配色、字号方向后，才批量制作。
4. **批量**——逐页制作，过程中可提供多风格变体。
5. **交付**——导出可编辑 `.pptx` + HTML 预览版。

## 🛠️ 命令速查

| 命令 | 用途 |
|---|---|
| `node scripts/check_env.mjs` | 环境自检 |
| `node scripts/shot_slides.mjs --slides <目录> --out <目录>` | HTML 页面 → PNG 截图（预览用） |
| `node scripts/chart_png.mjs --data <数据.json> --out <输出.png>` | 饼图/折线图数据 → PNG |
| `node scripts/make_preview_index.mjs --pages <目录> --out <目录>` | 生成浏览器预览索引页 |
| `node scripts/make_placeholder_art.mjs --out assets/examples` | 生成商务占位图 |
| `node scripts/export_deck_pptx.mjs --slides <目录> --out <deck.pptx>` | **HTML 目录 → 原生可编辑 .pptx** |
| `python scripts/analyze_layout_lib.py --lib <目录> --out stats.json --sample 6` | 版式库统计分析 |
| `python scripts/process_inputs.py --pptx <模板.pptx> --docx <文档.docx> --xlsx <数据.xlsx> --out inputs.json [--assets-out assets/brand]` | **统一输入入口**：一次处理公司模板+Word+Excel，输出合并的 inputs.json |
| `python scripts/extract_brand.py --pptx <公司模板.pptx> --out brand.json [--assets-out assets/brand]` | 底层：单独提取公司模板品牌色/字体/logo，套用公司风格 |
| `python scripts/extract_word.py --docx <文档.docx> --out word-points.json` | 底层：单独提取 Word 文档章节结构与重要论点 |
| `python scripts/extract_excel.py --xlsx <数据.xlsx> --out charts.json` | 底层：单独提取 Excel 数据并生成图表 JSON（自动判断 bar/pie/line） |

## 📐 设计规范

从 2000+ 页版式库（26 个文件）抽样统计提炼：

- **画布**：16:9，960×540pt（对应 PowerPoint `LAYOUT_WIDE`）。
- **字体**：中文首选微软雅黑（版式库绝对主力），英文/数字用 Arial。
- **字号层级**：展示 48–72pt → 标题 24–32pt → 小节 18–24pt → 正文 **14–16pt** → 标签 10–12pt。
- **配色**：蓝色系为主、红色强调（60-30-10 原则），三套预设色板。
- **布局**：封面/过渡页全出血背景，内容页 80pt 边距，1–10 项卡片网格。

完整规则见 [`references/style-system.md`](references/style-system.md) 与 [`references/page-types.md`](references/page-types.md)。

## ⚠️ 硬约束（HTML → PPTX）

导出引擎（vendored 自 [花叔 huashu-design](https://github.com/alchaincyf/huashu-design)，MIT 许可）对每页 HTML 强制执行 4 条规则：

1. **div 不直接躺文字**——所有文字必须包在 `<p>`、`<h1>`–`<h6>`、`<span>` 内。
2. **无 CSS 渐变**——背景必须是纯色。
3. **背景只挂 `<body>`**——不用容器做背景。
4. **图片用 `<img>`**——不用 CSS 背景图、不用内联 SVG。

违反任意一条，导出直接报错中止。详见 [`references/editable-pptx.md`](references/editable-pptx.md)。

## 🧪 测试

```bash
node tests/test_convert.mjs        # HTML → PPTX 转换
node tests/test_constraints.mjs    # 硬约束拦截
python tests/test_pptx_content.py out/test.pptx   # 导出内容断言
```

## 📁 目录结构

```
ppt-forge/
├── SKILL.md                  # 技能主文档
├── README.md / README.zh-CN.md
├── package.json
├── scripts/                  # 工具脚本（导出、截图、图表、自检）
├── templates/                # 页面模板（封面/目录/过渡/结束/图文1-10/图表）
├── references/               # 设计规范、页面手册、工作流、约束、图表配方
├── examples/                 # 示例 deck（HTML 源文件）
├── assets/examples/          # 示例截图与占位图
├── tests/                    # 转换与约束测试
└── out/                      # 生成的截图、预览、pptx
```

## 🏢 关于我们

本技能由 **北京盖亚启悦信息科技有限公司** 开发并维护。其设计规范与模板，凝聚了作者十余年 PPT 页面美化、书籍出版与培训讲课的实战经验。

![公司形象](assets/company-logo.png)

## 📜 版权与许可

[English](README.md) | **中文**

- HTML → PPTX 转换引擎 vendored 自 [**花叔 huashu-design**](https://github.com/alchaincyf/huashu-design)（作者 alchaincyf，**MIT 许可**），署名保留在 `scripts/` 中。
- 本技能以 **MIT 许可** 提供，详见 [`LICENSE`](LICENSE)。
