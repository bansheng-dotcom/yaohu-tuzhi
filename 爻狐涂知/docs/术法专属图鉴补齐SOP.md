# 术法专属图鉴补齐 SOP

> 版本：v1.0（2026-12-16）
> 适用范围：爻狐涂知 20 术用户版 HTML 报告，按“一个术法一个术法”推进专属图鉴补齐与升级。
> 定位：本文是**作业流程（SOP）**；设计哲学、视觉令牌、组件契约与验收标准以 [报告视觉设计规范.md](报告视觉设计规范.md) 与 [报告视觉设计规范.html](报告视觉设计规范.html) 为准，推进顺序以 [报告设计升级总方案.md](报告设计升级总方案.md) 为准。

## 一、SOP 的核心原则

1. **文档先行**：动代码前必须通读该术文档 `docs/奇门遁甲.md`、`docs/大六壬.md` 等同名文档，重点读「盘面展示规范」「全量总表」「输出格式」三块；不得只看金标 HTML 里已有什么。
2. **缺口清单驱动**：逐 h3 扫描现有产出 DOM，列出「章节 → 现状组件 → 缺口 → 目标专属组件」，用户确认清单后才动手。
3. **专属组件必须落代码**：所有组件登记进 `design-system/registry/components.json`，写进 `design-system/blueprints/<slug>.json`，由渲染器按标准产线生成，禁止手改金标 HTML。
4. **金标是标准产线产物**：一律通过 `scripts/cast.py` 的 `--report-from` 生成并过 `fcfv_test --strict` 交付门；禁止用非标准脚本或手写 HTML 冒充金标。
5. **文档完整才算补齐**：金标中不得残留 `def-list`、`art-ledger`（含 `--conditions` / `--tiers` 兜底）、`art-compare`、`grade`、`why`、`sb-list`、`div.tb` 旧壳；通用 `at-gloss`、`at-cert` 等跨术共享组件可保留。
6. **不虚报完成度**：只有单份样例产出时，必须写清“样例产出（非金标），待补第二真实案例后再定金标”，不得把“专属根组件审计通过”表述成“全部元素覆盖完成”。
7. **专属样式隔离**：每个术法一个专属 CSS 常量（如 `QIMEN_REDESIGN_CSS_V2` / `V3`、`DALIUREN_REDESIGN_CSS_V2`），仅在 `_inject_css` 里按 `shufa` 条件追加并置于 `ART_CSS` 之后；通用 `ART_CSS` 仍无条件注入全部 20 术。
8. **金标同款账版硬门（v1.6.1 起）**：20 术「趋吉避凶」一律 9.1 趋吉行动盘（`.art-board--ji`，公用 `board_html`）→ 9.2 避凶行动盘（`.art-board--bi`）→ 9.3 白话总结（`section.bh-summary.art-derived`，公用 `summary_html`）→ 9.4 今日可行的一小步（`div.step-line`）；「风险边界」一律独立 H2 + `article.verdict-card.art-vc-plain`（保留各术旧边界根类）+ `blockquote.art-note-line`（公用 `risk_html`）；公用样式只在 `scripts/libs/util/atlas_ext/_common.py` 的 `GOLD_UI_CSS` 维护、单术 `atlas_ext/<slug>.py` 只调用不另行改版。禁止 `::after` 白色补丁格，所有多列网格每行填满、两栏等高。验收必须通过 `report_adapter._gate_gold_layout()`（cast.py 交付门，缺项即拒出）与 `tests/render_coverage_test.py` 的「金标同款趋吉避凶/风险边界」「无白色补丁格」断言；细节见 `docs/报告视觉设计规范.md` §7.5.8。

## 二、输入与产出清单

**输入**

| 项 | 路径示例 |
| --- | --- |
| 术法文档 | `docs/奇门遁甲.md`、`docs/大六壬.md` |
| 厚解读底稿 | `examples/厚解读/05_奇门_厚解读.md`、`examples/厚解读/04_大六壬_厚解读.md` |
| 第二案例底稿（若有） | `examples/厚解读_variants/01_六爻_水山蹇样例_厚解读.md` |
| 现有金标（仅四份） | `examples/html/07_紫微.html`、`examples/html/07_紫薇02样例.html`、`examples/html/06_八字.html`、`examples/html/06_八字02样例.html` |
| 样例产出（非金标） | `examples/html/05_奇门.html`、`examples/html/04_大六壬.html`、`examples/html/01_六爻.html`、`examples/html/01_六爻02样例.html`、`examples/html/02_梅花.html`、`examples/html/08_七政四余.html` |
| 渲染器 | `scripts/libs/util/report_atlas.py`、`scripts/libs/util/report_art.py`、`scripts/libs/util/report.py`、`scripts/libs/util/design_system.py` |
| 注册表与蓝图 | `design-system/registry/components.json`、`design-system/blueprints/qimen.json`、`design-system/blueprints/daliuren.json` |
| 校验与测试 | `design-system/tools/validate_design_system.py`、`tests/render_coverage_test.py`、`tests/design_snapshot_test.py`、`tests/design_system_test.py`、`tests/report_regression.py`、`tests/doc_path_test.py`、`tests/architecture_test.py` |

**产出**

1. 新增/升级的专属组件（DOM 变换 + CSS 常量 + 注册表条目 + 蓝图更新）；
2. 金标 HTML（经 `cast.py --report-from` 重出，保留原始正文与标题，仅做设计层升级）；
3. 文档更新：[报告视觉设计规范.md](报告视觉设计规范.md)、[报告视觉设计规范.html](报告视觉设计规范.html)、[报告设计升级总方案.md](报告设计升级总方案.md)；
4. 结构快照基线、版本号与 `CHANGELOG.md`。

## 三、标准作业流程（8 步）

### Phase 1 读文档 + 盘点缺口

1. 通读 `docs/` 下该术文档，摘出：
   - 盘面展示规范（L0/L1/L2 三层、图下必须写的几行、交互/标注要求）；
   - 全量总表/输出格式（必须出现的模块：盘图、图例、评级、分项评分、逐传/逐宫、条件/条文、趋吉避凶等）。
2. 对现有金标逐 h3 扫描，记录每个 h3 的直接子块 class。检查以下关键字是否残留：
   `def-list`、`tb-kv`、`tb-rcs`、`source-table`、`art-ledger`、`art-ledger--conditions`、`art-ledger--tiers`、`art-compare`、`why`、`grade`、`sb-list`、`div.tb`、`figure.pan-card`、`table`。
3. 产出缺口表（表格列：位置 → 现状 → 目标专属组件 → 处理方式），与用户确认后再进入代码阶段。
4. 同时检查文档要求的盘图是否已被专属样式覆盖（如 `figure.pan-card.pn-tiandi`、九宫盘 `pan-card`），不能只改文字组件而漏掉盘图本体。

### Phase 2 设计组件契约

1. 在 `design-system/registry/components.json` 为每个新组件追加条目，字段齐全：
   `id`、`name`、`family`（新术法需在 `design-system/tools/validate_design_system.py` 的 family 白名单登记）、`status`、`role`、`selector`、`rootClass`、`requiredParts`、`optionalParts`、`contentContract`、`tokens`、`notes`、`usedBy`。
2. 更新 `design-system/blueprints/<slug>.json`：
   - `dedicatedComponents` 加入新组件 id；
   - `requiredComponents` 加入新组件 id；确认旧通用组件（如 `def-list`）在金标中已全部替换后，才从 `requiredComponents` 移除，否则交付门会以“缺失蓝图必需组件”拒绝出报告；
   - 更新 `goldNotes`，写清版本、组件数、覆盖范围与“样例产出（非金标）/ 已定标双金标”状态；
   - 未补齐第二金标前保留原 `draft-pending-migration` 状态，不擅自 `frozen`。

### Phase 3 写渲染器变换（DOM 变换）

1. 基础专属组件变换在 `_FOUR_ATLAS` / `_MORE_ATLAS` 等专属函数（如 `_qimen(soup)`、`_daliuren(soup)`）中实现；此处负责组件本体生成与基础题头。
2. **接管通用残留的补齐变换必须放到通用转换之后**：在 `report_atlas.apply()` 里、`TRANSFORMS` 与 `report_art.enrich(soup, shufa=...)` 执行完之后调用（奇门 `_qm_v3_polish` 即是范例）。原因：`zw-scores`、部分 `art-ledger`、`tb` 包裹是通用增强阶段之后才生成的，在专属函数里太早匹配不到。
3. 变换要点：
   - 用 BeautifulSoup 解析结构，保留原文与内层 HTML（用 `inner()`/`txt()`/`esc()` 辅助），只增删包裹层/设计元素；
   - 遍历 `.contents` 并移动节点时，先 `list(...)` 再循环，避免边遍历边移动导致丢节点；
   - 老 `div.tb` 外壳仅在子节点全是专属/共享组件（类前缀 `qm-`、`at-`、`art-` 等或 `tbl-cap`）时解包，并丢弃旧 `p.tbl-cap`；
   - 转换 `art-ledger`、`art-compare`、`def-list` 时保留序号、标签、标题、正文，不丢字段；
   - 对 `h4 + verdict-card` 这类重复块，先成对收集再整体替换，避免替换后 DOM 引用失效；
   - 盘图 `figure.pan-card` 加专属类（如 `qm-pan`），图题 `pan-cap` 复用 `.qm-cap`/专属题头类；图例 `def-list` 转专属图例组件（如 `qm-legend`）。

### Phase 4 写专属样式

1. 新建 `XXX_REDESIGN_CSS_V2` / `V3` 常量，命名与现有 `QIMEN_REDESIGN_CSS_V2`、`QIMEN_REDESIGN_CSS_V3`、`DALIUREN_REDESIGN_CSS_V2`、`LIUYAO_REDESIGN_CSS_V6` 一致。
2. 在 `_inject_css` 中按术法追加到 `art_css` 之后（`shufa == "qimen"` 等），确保覆盖旧层；**不要**把它加进全局 `method`，避免改变其他术法金标 CSS 指纹。
3. 样式约定：
   - 选择器统一 `body .xxx-...` 前缀 + 需要时 `!important`，压过 `LUX_CSS` / `ART_CSS` 中的历史规则；
   - 强墨线用 `1pt`、发丝线 `.5pt`；避免 `1.2pt+ solid var(--ink)`（会被 `soften_ink` 降为发丝线）；
   - 统一 `.cap` 题头（方点 + 衬线标题 + 疏排小字）、上/下墨线框、`1px` 共享边框分栏、方印/水印/序号、五色语义（狐橙主结论、青玉吉、朱砂凶/忌、赭金辅、墨）；
   - 窄屏只重排不隐藏内容，禁止用 `display:none` 隐藏正文/副标；
   - 禁止引入圆角、浮起阴影、新色系；
   - 写完自查 `css_clean.scan` 死声明为 0。

### Phase 5 重出金标

1. 用标准产线重出（先输出到临时目录验证，通过后再覆盖 `examples/html/`）：

```powershell
python scripts/cast.py 奇门 --report-from examples/厚解读/05_奇门_厚解读.md --out C:\Temp\out_05_奇门
```

2. 验证项（全部满足才算通过）：
   - `cast.py` 输出无“形制门未过”，`fcfv_test --strict` 交付门通过；
   - `design_system.audit_html(html, "<术法>")` 通过；
   - `report_art.audit(html)` 的 `ok` 为 True，裸列表/裸表/兜底块为 0；
   - `css_clean.scan(css)["dead_decls_total"] == 0`；
   - h2/h3 标题序列与原金标一致；原有正文、字段、引用不丢（只允许新增题头、牌面标记、标签章等设计文案）；
   - 目标缺口扫描项全部归零（如奇门 v3 要求 `def-list` / `art-ledger` / `art-compare` / `why` / `grade` / `sb-list` / `div.tb` 全为 0）。
3. 如有第二份真实案例底稿，两份都要重出并保证 CSS 逐字节一致；没有第二份就如实记录“待补第二金标”。

### Phase 6 测试与基线

1. 顺序跑：

```powershell
python tests/design_system_test.py
python tests/render_coverage_test.py
python tests/report_regression.py
python tests/design_snapshot_test.py
python design-system/tools/validate_design_system.py
python tests/doc_path_test.py
python tests/architecture_test.py
```

2. 结构变更先确认“仅目标术法 hash 变化”，再更新基线：

```powershell
python tests/design_snapshot_test.py --update
python tests/design_snapshot_test.py
```

3. 如专属化导致测试旧断言失效（例如要求存在 `source-table`/`tb` 或要求存在 `[data-art]` 的通用语义块），**只做语义识别扩展**：允许专属组件（如 `class="qm-"`、`class="lj-"`）也算语义渲染，不删除测试、不降低覆盖标准。改完必须重跑全量。

### Phase 7 文档与版本

1. `docs/报告视觉设计规范.md`：升版本号（v1.x）；加修订说明；在对应 §7.5.x 更新/新增组件图鉴表（组件、类名、视觉与版式）；§10.2 规则同步；记录该术 CSS 字符数与单/双金标状态。
2. `docs/报告视觉设计规范.html`：同步封面 KPI 版本与卷末版本号；新增/重写对应 6.x 专属图谱小节（注意后续小节编号顺延）；7.3 更新金标 CSS 字符数说明；9.5 规则区同步；检查 `h3` 数、`div` 配对、旧版本号残留为 0。
3. `docs/报告设计升级总方案.md`：更新进度表该术状态与细节、总组件数、版本号；新增本轮交付记录（设计参照、专属层、每个组件改动、契约与文档、验收、下一步）。
4. 版本号全量同步：`爻狐涂知/VERSION`、`pyproject.toml`、`CITATION.cff`、`CLAUDE.md`、`README.md`、`爻狐涂知/README.md`、`scripts/mcp_server.py`、`scripts/api_server.py`。
5. `CHANGELOG.md` 顶部新增当前版本条目：`新增` / `变更` / `修复` 三段，写清组件、金标、CSS 字符数、测试与文档。

### Phase 8 双金标与冻结（后续补）

1. 第二份真实案例厚解读写入 `examples/厚解读_variants/`，通过 `fcfv_test --strict` 后渲染为第二金标。
2. 两份金标均通过审计、CSS 逐字节一致后，才把蓝图 `status` 改为 `frozen`，写入 `golds` 与 `goldSources`，并补“专属签名/必需组件”硬门禁。
3. 未冻结前，文档与总方案必须保留“样例产出（非金标）、待补第二案例”字样。

## 四、常见坑与硬约束

1. **变换时机**：通用转换在专属函数之后执行；凡是要接管 `.zw-scores`、`art-ledger`、`tb` 包裹的补齐逻辑，必须挂到 `apply()` 末尾（`TRANSFORMS` + `art.enrich` 之后），否则匹配不到或又被包回去。
2. **蓝图必需要求先于渲染**：金标里删掉某通用类（如 `def-list`）前，若蓝图 `requiredComponents` 还挂着旧 id，`cast.py` 会在交付门直接拒绝出报告；同步增删蓝图。
3. **BeautifulSoup 内容移动**：`for x in bs.contents: target.append(x)` 会边遍历边移动，必须 `for x in list(bs.contents)`。
4. **旧层覆盖**：历史 CSS（`LUX_CSS` / `ART_CSS` / 早期 `METHOD*_CSS`）可能带同名类与 `!important`，专属层必须放在 `ART_CSS` 之后且选择器用 `body` 前缀；`@media` 同理补写覆盖。
5. **边框被“柔化”**：`soften_ink` 会把 `1.2pt` 以上 solid ink 边框降成 `.5pt` 发丝线，要墨线强度就写 `1pt`。
6. **窄屏不能藏内容**：只允许改列数/换行，禁止把变卦、类象、牌面说明等用 `display:none` 隐藏。
7. **文档路径引用**：写文档时避免在反引号里放不存在的占位路径，`doc_path_test` 会把文档里的路径引用当作死引用检查。
8. **`.html` 忽略规则**：仓库 `.gitignore` 忽略 `*.html`，`docs/报告视觉设计规范.html` 与金标 HTML 改动可能不出现在 git 跟踪列表里，但磁盘文件必须更新并验收。
9. **样例不是金标**：不要把“样例视觉精修完成”写成“双金标冻结”。

## 五、单术法执行检查清单（可复制）

```text
[ ] 已通读 docs/<术法文档>.md 的盘面展示规范 / 总表 / 输出格式
[ ] 已逐 h3 扫描金标并产出缺口表（位置 / 现状 / 目标组件 / 处理方式）
[ ] components.json 新组件契约齐全（含 requiredParts / optionalParts / notes）
[ ] validate_design_system.py family 白名单已登记新 family
[ ] blueprint dedicatedComponents / requiredComponents / goldNotes 已更新
[ ] 基础专属变换 + 后置补齐变换已接入（补齐在 TRANSFORMS / art.enrich 之后）
[ ] 专属 CSS 常量已按 shufa 条件追加到 ART_CSS 之后（不改全局 method）
[ ] 缺口类金标残留为 0：def-list / art-ledger / art-compare / grade / why / sb-list / div.tb
[ ] cast.py --report-from 严格交付门通过
[ ] design_system.audit_html / report_art.audit / css_clean.scan 全绿（死声明 0）
[ ] 标题序列一致、正文无丢失、只新增设计元素
[ ] 样例产出复制到 examples/html/（定标前不称金标）
[ ] 全量回归通过（design_system / render_coverage / report_regression / snapshot / validator / doc_path / architecture）
[ ] design_snapshot_test.py --update 仅目标术法 hash 变化，复跑通过
[ ] 规范 md/html、升级总方案、版本号、CHANGELOG 全部更新
[ ] 单/双金标状态如实标注，第二金标待补项写清
```

## 六、当前进度与下一步（2026-12-16）

- **现有金标（仅四份）**：紫微双金标（`examples/html/07_紫微.html`、`examples/html/07_紫薇02样例.html`，21 必需类）；八字双金标（`examples/html/06_八字.html`、`examples/html/06_八字02样例.html`，33 项必需组件）。
- **样例产出（非金标）**：六爻两份样例（`examples/html/01_六爻.html`、`examples/html/01_六爻02样例.html`，27 项必需组件 + v6/v7 补齐）；奇门 `examples/html/05_奇门.html`（18 项 `qm-*`，v2 基础 + v3 补齐，必需组件 28 项）；大六壬 `examples/html/04_大六壬.html`（17 项 `lj-*`，v2 基础 + v3 补齐，必需组件 27 项）；梅花易数 `examples/html/02_梅花.html`（18 项 `mh-*`，v2，必需组件 28 项）；七政四余 `examples/html/08_七政四余.html`（22 项 `qz-*`，v2，必需组件 32 项）。**本轮（v1.6.0）补齐 13 术（均为样例产出，非金标）**：小六壬 17 项 `xl-*`（`03_小六壬.html`，667,299 字符）、金口诀 29 项 `jk-*`（`09_金口诀.html`，655,524）、择日 30 项 `zr-*`（`10_择日.html`，677,279）、风水 17 项 `fs-*`（`11_风水.html`，650,727）、投资占验 35 项 `tz-*`（`12_投资占验.html`，659,289）、太乙神数 22 项 `ty-*`（`13_太乙神数.html`，661,037）、合婚 27 项 `hh-*`（`14_合婚.html`，670,642）、射覆 27 项 `sf-*`（`15_射覆.html`，673,001）、失物寻人 17 项 `sw-*`（`16_失物寻人.html`，668,546）、测字 22 项 `cz-*`（`17_测字.html`，663,001）、相术 27 项 `xs-*`（`18_相术.html`，671,431）、天文占 18 项 `tw-*`（`19_天文占.html`，673,434）、其他 22 项 `qt-*`（`20_其他.html`，670,564）。以上均待用户验收并补第二真实案例后再定金标、冻结蓝图。
- **术语口径**：本 SOP 中「金标」仅指现有四份（紫微双金标 + 八字双金标）；其余术法产出统称「样例产出（非金标）」，直至用户验收并补齐第二真实案例后才升级为金标。下文「重出金标 / 金标验收」步骤对未定标术法按「重出样例产出」执行。
- **2026-12-17 第二轮整改（v1.6.1）**：20 术「趋吉避凶」已按四份金标统一（趋吉盘 `art-board--ji` → 避凶盘 `art-board--bi` → `bh-summary` 白话总结 → `div.step-line` 一小步）；「风险边界」统一为独立 H2 + `verdict-card.art-vc-plain`（保留各术旧边界根类）+ `art-note-line`；全报告空白格清零（无白色补丁 `::after`）；新增交付硬门 `report_adapter._gate_gold_layout()` 与 `render_coverage_test` 18 术断言；老 5 术也已补 `atlas_ext/<slug>.py` 模块。18 份非金标样例重出，四份金标未改动。
- **2026-12-17 第三轮重点图鉴整改（v1.6.2）**：太乙 `ty-cures`、投资占验七个 `tz-*` 图鉴 + 分段推理链 `tz-reason`、择日 `zr-cands/zr-clash/zr-schools/zr-src-grid` + 5.3 判词卡 `zr-vcard` + `at-cert`、金口诀 `jk-cands/jk-yong/jk-cross` + `at-cert` 统一「细线牙版」；根容器栅格病（题头占格 / 多列根栅格只放一个内层网格）与奇数留空全部修正；新增 `render_coverage_test` 8 项断言守卫；版式细则见 `docs/报告视觉设计规范.md` §7.5.9。
- **2026-12-17 第四轮重点图鉴编辑版式整改（v1.6.3）**：太乙 `ty-cures` 改病/药方章药方笺（实心朱/青章 + 浅底 + 编号 + 右下小签）；投资占验 `tz-qa/tz-nodes/tz-verify/tz-risks/tz-says/tz-six/tz-windows` 一图一形改行式账册 / 竖向时间轴 / 判语票；择日修复 `zr-cand-split` 行内混排折断、`zr-src-grid` 15 条 3×5 满铺（取消末条跨行空洞）、`zr-vcard` 置信行高/中/低分色（`zr-conf-k`）、`at-cert` 状态签置顶；金口诀 `jk-cands` 去内联样式、`jk-cross` 三态签（`jk-xc-ok/warn/unknown`）与末条三维横排、`jk-yong` 用爻狐章。版式细则见规范 §7.5.10；新增第四轮断言守卫并重出四份样例。
- **2026-12-17 第五轮金口诀确定性标注升级（v1.6.4）**：金口诀 `at-cert` 改「典藏证书 · 三鉴录」`at-cert.jk-cert`：题头 `.jk-cap`「确定性清单」+ 朱砂「鉴」印；三段左缘状态细条 + 竖排双线方章 + 竖向分隔线 + 右栏 01–03 序 / 12.6pt 衬线母题 / 8.8pt 小题 / 1.4pt 状态短横 / 9.4pt 衬线证词 / 9pt 朱砂「×」方章条款 + 右缘 32pt 极淡水印（定/疑/辨）；窄屏单列。版式细则见规范 §7.5.11；`09_金口诀.html` 重出。
- **2026-12-17 第六轮金口诀四维交叉验证升级（v1.6.5 / v1.6.6）**：金口诀 `jk-cross` 先由 2×2 卡片墙改编辑长表（被否为「表」），再改版为「九宫核验板」：左题签 `.jk-xc-hero`（朱砂「核」印 + 两行衬线题「三径 / 核验谱」+ 九项计数 + 三径狐橙线样图例）；右 3×3 九牌共享 `.5pt` 发丝网格（状态方印序号 + 11.6pt 衬线题 + 衬线判词方点 + 小注 + 三条狐橙径线托字：实线/虚线/点线 + 实圆/菱/空圆）；05 用爻居中格暖纸狐框焦点；窄屏单列题签居首。版式细则见规范 §7.5.12；`09_金口诀.html` 重出。
- **待办**：20 术专属图鉴已全部补齐，下一步为各术补第二份真实案例厚解读（`examples/厚解读_variants/`，`fcfv_test --strict` 通过）后定双金标并冻结对应蓝图；冻结前产物一律称「样例产出（非金标）」。
- **13 术专属实现位置**：`scripts/libs/util/atlas_ext/<slug>.py`（导出 `CSS_V2` 专属 CSS 常量 + `polish(soup)` 后置补齐变换），由 `report_atlas._inject_css` 按 `shufa` 条件追加到 `ART_CSS` 之后、`apply()` 在 `TRANSFORMS` 与 `report_art.enrich` 之后调用；新增组件同步登记 `components.json` 与蓝图 `dedicatedComponents` / `requiredComponents`（仅在最终样例确认出现后列入 required）。
- 注册表规模：495 组件 / 20 术蓝图；当前技能版本见 `爻狐涂知/VERSION`（v1.6.7）。
