# 多术互参 · 链路契约与质量校验（cross-thick-v1）

> Phase 0 冻结契约。本文规定「多术互参」从单术报告到合并报告的**每一环输入/输出/校验**，
> 其余文档（`SKILL.md` 第十节、`docs/多术互参.md`）只解释用法，冲突时以本文件为准。

## 链路总览

```
单术产线（每术独立）
  cast.py <术>  →  单术厚解读底稿 + 单术报告 HTML/EMD（含 <meta name="yaohu-cross-facts">）
        │
        ▼  parse_source(path)
   row（术/评级/一句话/依据/引文/盘眼/节奏/宜忌/应期/风险/原盘面 DOM+CSS）
        │
        ▼  art_bundle.from_report(row) → validate_all(bundles)
   ArtBundle（art-bundle-v1，落盘 workplace/manifest/<前缀>_artbundle.json）
        │
        ▼  validate_consistency（问事/占时）
   fuse + fuse_dimensions（五维裁决）
        │
        ▼  compose_markdown（统一厚解读底稿 workplace/drafts/<前缀>_厚解读.md）
   cross_fcfv.assert_strict（cross_fcfv_test --strict）
        │
        ▼  report_adapter → report.py / atlas_ext/duoshu.py（duoshu 蓝图）
   inject_panels（pan_renderer 作用域渲染） + build_boards_html（对照板/裁决板）
        │
        ▼  gate_cross_html（禁 script/体积上限/样式作用域）
   落盘 workplace/report/<前缀>.md|.html + <前缀>.cross.json
```

**硬规则**：统一厚解读底稿必须是「先合参、再渲染」——合并层只消费 ArtBundle 与结构化字段，
不得在渲染完成后回头改 HTML/CSS 补盘面、补文案。

## 环节契约

### ① 单术报告（输入）

- 必须来自单术标准产线（含七级评级 `上上/上吉/中上/中平/中下/下平/下下` 与一句话结论）。
- HTML 输入优先读 `<meta name="yaohu-cross-facts">`（`schema: cross-facts-v1`）；无 meta 时由
  `scripts/libs/util/cross_facts.py` 文本兜底（`facts_source=html-text`）；md 输入按 `md` 抽取。
- 引文（`quotes`）取自分册「原文依据」，每条须含 `book` + `quote`。

### ② ArtBundle（art-bundle-v1，Phase 1）

实现：`scripts/libs/util/art_bundle.py`。字段：

`schema / file / file_label / sha256 / art / short / aspect / side / question / moment /
grade / score / confidence / sign / band / one_line / basis / quotes[{id,book,quote,anchor}] /
pan_fact[{item,value}] / shape / focus / rhythm / yiji{宜,忌} / timing / risk /
actions{趋吉,避凶} / step / lifetime / facts_source`

`validate_all` 硬拒：
- 少于 2 份；
- 缺必填字段（`file/art/short/grade/confidence/one_line/sign/band`）；
- 评级不在七级表内；
- 来源文件不存在；
- 引文缺 `book` 或 `quote`；
- 同术同占时重复入参。

### ③ 一致性 + 五维融合（Phase 0/3）

- 问事/占时不一致默认拒收；`--allow-mismatch` 放行并在 ① 章写「口径提示」。
- 五维：方向（等级带）/ 节奏（三段）/ 宜忌 / 时机 / 风险；规则见 `docs/多术互参.md`。

### ④ 统一厚解读底稿（cross-thick-v1，Phase 3）

实现：`scripts/libs/util/cross_report.py::compose_markdown`；
校验：`scripts/libs/util/cross_fcfv.py`（`SCHEMA = cross-thick-v1`），由 `build()` 调
`assert_strict` 强制过门，不过即抛 `ValueError("cross_fcfv_test --strict 未通过：…")` 并不落盘。

**必含七章（合参骨架 v2，H2 精确匹配，`N` = 参术数）**

1. `## 一、N术一览`：`### 1.1 各术断语一览`、`### 1.2 多术互参表`、`### 1.3 N术分工与读法`（含「分数不可横比」）
2. `## 二、N术盘图`：每术 `### 2.n <术简称>盘图`，正文为 `【原盘图：<slug>】` 占位（无盘术写「本术无原盘图」+ 取象依据）
3. `## 三、同题合读（按五维）`：`### 3.1 方向`、`### 3.2 节奏`、`### 3.3 宜忌`、`### 3.4 时机`、`### 3.5 风险`；
   每节 = `**结论**`（合成判断）+ 每术一条 `- **<术简称>**：…` + `**怎么做**`
4. `## 四、同题对勘与分歧裁定`：`### 4.1 对勘总表`（五维 × 各术 + 对勘结论）、`### 4.2 维度信号对照`、
   `### 4.3 分歧归因与裁定`、`### 4.4 为什么不是信号冲突`、`### 4.5 融合三态（五维裁决）`
5. `## 五、时机与宜忌（应期 · 趋吉避凶）`：`### 5.1 各术应期`、`### 5.2 趋吉`、`### 5.3 避凶`、`### 5.4 白话总结`、`### 5.5 今日可行的一小步`
6. `## 六、结论总结`：`### 6.1 综合结论`（含 `**结论**`／`**依据**`／`**落到你身上**`／`**反例**`）、`### 6.2 整件事怎么看`、`### 6.3 现在就能做`
7. `## 七、风险边界与免责`

**每术必到位（缺一即拒）**

`| <术简称> |`（1.1 与 4.1 表行）、`- **<术简称>（…）**：`（1.3 分工条目）、
`### 2.n <术简称>盘图` + 原盘图占位/无盘说明、3.1–3.5 各一条 `- **<术简称>**：`、
引文原句（前 10 字）落正文；命理三术（八字/紫微/七政）命中大运或前事时必须含 `命理视角`。

**质量门（全部硬拒）**

| 项 | 标准 |
|---|---|
| 章节/子节 | 上述 H2/H3 全齐 |
| 五维厚度 | 3.1–3.5 每节 ≥ 120 字 |
| 总厚度 | ≥ `max(1800, 700 × 术数)` 字 |
| 内部标签 | 禁 `[代码]` `[映照]` `[原文推演]` `[逻辑]` |
| 甩锅/空占位 | 禁 `依据：；`、`依据**：；`、`见本术分册的盘面事实与原文依据` |
| 模板占位 | 禁 `{{` / `}}` |
| 4.4 说明 | ≥ 120 字（讲清尺子/题目/证据三层，不许一句带过） |

### ⑤ 盘面展卷（pan_renderer，Phase 2）

实现：`scripts/libs/util/pan_renderer.py`（`cross_report` 末尾保留同名别名兼容测试）。

- `render_scope_html(slug, raw_blocks, head=None)`：输出
  `<section class="xh-pan-scope" data-src="{slug}">[<header class="xh-pan-head">盘序/术名/角色/盘型</header>]<div class="xh-pan-raw">…原盘面 DOM…</div>[<footer class="xh-pan-hint">读图一句</footer>]</section>`，
  **不得夹带盘眼摘要/断语**（题头与读法只取 `PAN_META` 的结构性信息）；无盘面时输出 `.xh-pan-fallback` 提示。
- `scoped_pan_css(css, slug, dom_classes)`：只保留命中嵌入 DOM 实际类名的规则、`body{--var}` 变量声明、
  `@media/@supports`（递归）、`@keyframes/@font-face`；每条选择器改写为
  `body[data-shufa="duoshu"] .xh-pan-scope[data-src="{slug}"] <sel>`，并剥掉
  `html / body / .page / body[data-shufa]` 祖先链；不按术名前缀猜测、不保留无关规则。
- 注入位置：`<style id="xh-embed-css">` 追加在合并报告 `<head>` 末尾（在本卷基础样式之后，保持源优先级）；
  随后必须再追加 `<style id="xh-layout-css">`（`atlas_ext/duoshu.py::PAN_LAYOUT_CSS`），以 `.page .xh-pan-scope[data-src]`
  选择器压过源稿 `!important` 边距并清掉灰带（展卷框单框单线、内部各块 margin 归零、透明底、发丝线分隔）。
- 盘面来源：单术产线原盘面 DOM（`figure.pan-card` + 该术独有图鉴块 + 读法图例），合并层不重画盘面。

### ⑥ 渲染（Phase 4）

- 统一底稿走 `report_adapter.emit_from_source("多术互参", …)` → `duoshu` 渲染链。
- 章名归一：单术骨架会自动追加「术语小抄 / 原文依据 / 应期 / 白话解读 / 结论总结 / 免责声明」等重复章，
  并把首章改名为「盘面事实」、把趋避章改名为「趋吉避凶」；合参层在 `cross_report.strip_auto_sections_md`
  （md）与 `_normalize_duoshu_heads`（html）里统一剥掉重复章、还原「一、N术一览 / 五、时机与宜忌」章名并重排目录。
- 趋吉避凶：`atlas_ext/duoshu.py::_mark_action_boards` 把 `5.2/5.3` 的行动清单重排为金标行动盘
  `div.art-board.art-board--ji|bi.xh-aboard > .xh-aboard-grid[data-n] > article.artb-tile`
  （`artb-head > artb-no + artb-title`、`artb-body`），不使用通用 ledger。
- 术语小抄 → `xh-gloss` 定义账；对比/裁决 → `xh-compare-board` / `xh-fusion-board`。
- 表→图（v1.21.0 起步，v1.22.0 重做）：1.3 分工 → `xh-role` 分工牌 + `xh-caliber` 口径提示；4.1 对勘 → `xh-duikan`（≤4 术 `xh-dk-matrix` 矩阵 / ≥5 术一维一账）；4.3 裁定 → `xh-ruling` 裁定账；4.4 论证 → `xh-why` 论证账；5.1 应期 → `xh-yingqi` 观察刻度谱；5.2/5.3 行动盘 `xh-aboard`（`xh-ab-hub` 卷首章 + `xh-ab-art` 术签 + `artb-tile`）；4.5 裁决 `xh-vd` 一维一行（`xh-vd-side` + `xh-vd-item`）；4.2 对 2–4 术用横列 `xh-cmp`、≥5 术自动改一术一卡 `xh-sa-grid/.xh-sa`。
- 宜忌条目清洗：`cross_facts.clean_yiji_item` 把底稿 markdown 表格行转「动作 —— 依据」、丢表头与对齐行、去 `**`；`parse_source` 读旧单术 meta 时同样清洗，正文不得出现 `| 优先 |` 之类表格语法。
- 输出门：`gate_cross_html` 禁 `<script>`、体积 ≤ 8MB（防整份源样式误嵌）、有原盘嵌入必须带 scoped `xh-embed-css`；
  v1.21.0 起追加 `_design_coverage_fails`——展卷之外正文出现 `at-dossiers` / `at-mosaic` / `art-ledger--conditions` / `art-fallback` 或裸 `<table>` 即拒绝落盘。

### ⑦ 落盘产物

| 文件 | 说明 |
|---|---|
| `workplace/drafts/<前缀>_厚解读.md` | 统一多术厚解读底稿（cross-thick-v1，已过 strict） |
| `workplace/manifest/<前缀>_artbundle.json` | 逐术 ArtBundle（art-bundles-v1） |
| `workplace/report/<前缀>.md` | 合并报告 Markdown |
| `workplace/report/<前缀>.html` | 合并报告 HTML |
| `workplace/report/<前缀>.cross.json` | 摘要（cross-report-v1，含逐术 `bundle_schema` / `bundle_sha256`） |

## 回归守护

| 测试 | 守护内容 |
|---|---|
| `tests/cross_fcfv_regression.py` | ArtBundle / pan_renderer / cross_fcfv strict 正反例（本契约） |
| `tests/cross_report_regression.py` | 融合裁决、拒收、端到端构建、原盘嵌入与作用域、JSON 摘要 |
| `tests/cross_20arts_regression.py` | 20 术输入解析与端到端兼容 |
| `tests/cross_gold_regression.py` | 20 术金标 + 多术互参金标（`examples/html/21_多术互参.html`，`duoshu` 冻结、单列校验、不计入 20 术逐项基线） |
