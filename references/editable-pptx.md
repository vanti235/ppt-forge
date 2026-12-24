# 可编辑 PPTX 导出：HTML 硬约束 + 尺寸约定 + 常见错误

本文档讲的是**用 `scripts/html2pptx.js` + `pptxgenjs` 把 HTML 逐元素翻译成真·可编辑 PowerPoint 文本框**的路径，也是 `scripts/export_deck_pptx.mjs` 唯一支持的路径。

> 改编自 [huashu-design](https://github.com/alchaincyf/huashu-design)（MIT License）的 `references/editable-pptx.md`，核心约束与格式限制保持一致，特此致谢。

## 画布尺寸：960×540pt（LAYOUT_WIDE）

PPTX 单位是 **inch**（物理尺寸），不是 px。body 的 computedStyle 尺寸必须**匹配 presentation layout 的 inch 尺寸**（由 `html2pptx.js` 强制校验，±0.1″ 容差）。

**默认：960pt × 540pt → pptxgenjs `LAYOUT_WIDE`（13.333″ × 7.5″）**，即现代 PowerPoint 16:9 标配。

body 写法三选一（等价）：

```css
body { width: 960pt;  height: 540pt; }    /* 推荐 */
body { width: 1280px; height: 720px; }    /* 等价 */
body { width: 13.333in; height: 7.5in; }  /* 等价 */
```

## 4 条硬约束（违反会直接报错）

`html2pptx.js` 对 DOM 做一次遍历，按标签和 computed style 把每个元素分类成「文本框 / 形状 / 图片 / 忽略」。分类规则背后是 PowerPoint 文件格式（OOXML）本身的限制，投射到 HTML 上就是下面 4 条——**从写 HTML 的第一行就要按约束写，不是写完再转**。

### 规则 1：DIV 里不能直接躺文字 — 用 `<p>` 或 `<h1>`-`<h6>` 包一层

```html
<!-- ❌ 错误：文字是 div 的直接子文本节点 -->
<div class="metric">日活 12.4 万，环比 +8%</div>

<!-- ✅ 正确：文字包进 <p>/<h1>-<h6>，div 只负责定位/背景 -->
<div class="metric"><p>日活 12.4 万，环比 +8%</p></div>
```

**span 同理**：span 是行内元素，只会被当成 `<p>`/`<h1>`-`<h6>` 内部的局部样式覆盖，不会单独提成文本框。想要一段独立可编辑的文字，外面必须有 `<p>`/`<h1>`-`<h6>`。

### 规则 2：不支持 CSS 渐变（本质是「不支持 background-image」的一种）

```css
/* ❌ 错误：linear-gradient/radial-gradient 都算 background-image */
.banner { background: linear-gradient(135deg, #FF6B6B, #4ECDC4); }

/* ✅ 正确：纯色 */
.banner { background: #FF6B6B; }

/* ✅ 需要多色过渡观感：用几个纯色 flex 子块错位排列，靠色阶模拟渐变感 */
```

PowerPoint 的原生 shape fill 只有纯色是 pptxgenjs 稳定支持的；渐变需要单独一套 OOXML 结构，工具链不做。

### 规则 3：背景/边框/阴影只能挂在 DIV 上，文字标签（含 `<ul>`/`<ol>`）一概不行

```html
<!-- ❌ 错误：<h2> 自己带了背景和圆角 -->
<h2 style="background: #FFD700; border-radius: 6pt; padding: 6pt 10pt;">核心结论</h2>

<!-- ✅ 正确：外层 div 扛背景/边框，<h2> 只管文字 -->
<div style="background: #FFD700; border-radius: 6pt; padding: 6pt 10pt;">
  <h2>核心结论</h2>
</div>
```

PowerPoint 里「能画背景/边框/阴影的 shape」和「能装文字的 text frame」是两种不同对象，`<p>`/`<h*>` 只会被翻成后者，没有地方安放前者的属性。

### 规则 4：DIV 不能用 `background-image` — 图片一律用 `<img>` 标签

```html
<!-- ❌ 错误 -->
<div style="background-image: url('trend.png'); width: 300pt; height: 200pt;"></div>

<!-- ✅ 正确 -->
<img src="trend.png" style="position: absolute; left: 60pt; top: 80pt; width: 300pt; height: 200pt;" />
```

脚本只从 `<img>` 元素读取（浏览器解析后的）绝对 `src` 来生成图片对象；它完全不解析 div 的 `background-image`。

## 合并文本框（`data-pptx-merge`）

默认行为：HTML 里每个 `<p>`/`<h1>`-`<h6>` 在 PPTX 里都是**独立文本框**。给外层 div 加 `data-pptx-merge="true"`，容器内的所有文字会合并为**一个可编辑文本框**，PPT 里一段一段连续编辑。

```html
<div class="card" data-pptx-merge="true"
     style="position: absolute; top: 60pt; left: 60pt; width: 420pt;
            background: #1A4A8A; border-radius: 8pt; padding: 20pt 24pt;">
  <h2 style="font-size: 24pt; color: #FFFFFF;">标题</h2>
  <p  style="font-size: 14pt; color: #DDEEFF;">第一段正文。</p>
  <p  style="font-size: 14pt; color: #FFD166;">第二段：换颜色作为强调。</p>
</div>
```

**保留的样式**（per-paragraph 作为 run options 写入）：`font-size`、`color`、`font-family`、`font-weight`（bold）、`font-style`（italic）、`text-decoration: underline`、`<b>/<i>/<u>/<strong>/<em>/<span>` 内联样式。

**取自第一段、整框统一**：`text-align`、`line-height`。PowerPoint 的对齐和行距是 textbox 级别，一框里只能有一种对齐。

**限制**：不能嵌套 `data-pptx-merge`；容器不能用 `background-image`；容器内不要再放有 `background`/`border` 的子 div（文字已被合并走，可能视觉错位）。

## HTML 模板骨架

每张 slide 一个独立 HTML 文件（作用域隔离，避免 CSS 污染）：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    width: 960pt; height: 540pt;           /* ⚠️ 匹配 LAYOUT_WIDE */
    font-family: "Microsoft YaHei", "PingFang SC", system-ui, sans-serif;
    background: #FEFEF9;                    /* 纯色，不能渐变 */
    overflow: hidden;
  }
  .card {
    position: absolute;
    background: #1A4A8A;                    /* 背景在 DIV 上 */
    border-radius: 4pt;
    padding: 12pt 16pt;
  }
  .card h2 { font-size: 24pt; color: #FFFFFF; font-weight: 700; }
  .card p  { font-size: 14pt; color: rgba(255,255,255,0.85); }
</style>
</head>
<body>

  <!-- 标题区：外层 div 定位，内层文字标签 -->
  <div style="position: absolute; top: 40pt; left: 60pt; right: 60pt;">
    <h1 style="font-size: 36pt; color: #1A1A1A; font-weight: 700;">标题用断言句，不是主题词</h1>
    <p style="font-size: 16pt; color: #555555; margin-top: 10pt;">副标题补充说明</p>
  </div>

  <!-- 内容卡片：div 负责背景，h2/p 负责文字 -->
  <div class="card" style="top: 130pt; left: 60pt; width: 240pt; height: 160pt;">
    <h2>要点一</h2>
    <p>简短说明文字</p>
  </div>

  <!-- 列表：使用 ul/li，不用手动 • 符号 -->
  <div style="position: absolute; top: 320pt; left: 60pt; width: 540pt;">
    <ul style="font-size: 16pt; color: #1A1A1A; padding-left: 24pt; list-style: disc;">
      <li>第一条要点</li>
      <li>第二条要点</li>
    </ul>
  </div>

  <!-- 插图：用 <img> 标签，不用 background-image -->
  <img src="illustration.png" style="position: absolute; right: 60pt; top: 110pt; width: 320pt; height: 240pt;" />

</body>
</html>
```

## 常见错误速查

| 错误信息 | 原因 | 修复方法 |
|---------|------|---------|
| `<div> 里直接写了文字「XXX」` | div 里有裸文字 | 把文字包进 `<p>`、`<h1>`-`<h6>` 或 `<ul>`/`<ol>` |
| `<div> 背景不能用 CSS 渐变` | 用了 linear/radial-gradient | 换成纯色 background-color，或把渐变导出成 PNG 再用 `<img>` |
| `文字标签 <p> 上设置了 background…` | `<p>` 标签加了背景/边框/阴影 | 外套 `<div>` 承载背景，`<p>` 只写文字 |
| `<div> 不能用 background-image` | div 用了 background-image | 改为 `<img>` 标签 |
| `内容纵向超出页面 Xpt` | 内容超出 540pt | 减少内容或缩小字号，或 `overflow: hidden` 截断 |
| `页面尺寸不一致` | body 尺寸和 pres layout 对不上 | body 用 `960pt × 540pt` 配 `LAYOUT_WIDE` |
| `文本框「XXX」离页面底边只有…` | 大字号 `<p>` 距离 body 底边 < 0.5 inch | 往上挪，留足下边距 |

## 3 步出 PPTX

1. **按约束写每页独立 HTML**：`slides/01-cover.html`、`02-agenda.html`…
2. **导出**：
   ```bash
   node scripts/export_deck_pptx.mjs --slides slides --out deck.pptx
   ```
3. **打开检查**：PowerPoint 打开导出 PPTX，双击任意文字应能直接编辑。

## 两条路的选择

| 需求 | 选什么 |
|------|------|
| 同事会改 PPTX 里的文字 / 发给非技术人员继续编辑 | 本文路径（editable，需从头按 4 条约束写 HTML） |
| 只是演讲用 / 发存档，不再改 | 用 Playwright 截图 + 图片型 PPTX，或导出 PDF |
| 视觉自由度优先（动画、渐变、复杂 SVG） | 接受不可编辑，走截图/PDF，不要硬跑 html2pptx |

**绝不要在视觉自由写好的 HTML 上硬跑 html2pptx**——实测视觉驱动的 HTML pass 率 < 30%，逐页改造比重写还慢。

## 为什么 4 条约束不是 Bug 而是物理约束

这 4 条不是工具偷懒——它们是 **PowerPoint 文件格式（OOXML）本身的约束**投射到 HTML 上的结果：

- PPTX 里文字必须在 text frame（`<a:txBody>`），对应段落级 HTML 元素
- PPTX 的 shape 和 text frame 是两个对象，无法在同一元素上同时画背景和写文字
- PPTX 的 shape fill 对 gradient 支持有限，不支持 CSS 任意角度渐变
- PPTX 的 picture 对象必须引用真实图片文件，不是 CSS 属性

**不要期待工具变聪明**——是 HTML 写法要适配 PPTX 格式，不是反过来。
