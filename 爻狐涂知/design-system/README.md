# 爻狐涂知 · 报告设计系统 v1.0

> 从两份紫微金标与 `docs/` 全部规范冻结而成的**报告视觉唯一真相源**。
> 生成日期：2026-12-16 · 状态：**紫微 + 公共内核已冻结；其余 19 术蓝图待迁移**

---

## 1. 为什么需要它

当前报告链路是「`docs/` 规范 → 厚解读 Markdown → 渲染器按关键词/编号猜测并做 DOM 后处理」。金标是人工反复调出来的 HTML 成品，设计真相散落在 62 万字符的追加式 CSS 与近 2 万行渲染代码中。结果是：

- 同一术法换一种写法就掉样式、丢专属图鉴或落入通用兜底；
- 新增术法/元素只能继续加正则和 CSS 补丁，越改越漂移；
- 金标质量靠肉眼与零散断言守护，没有可复用、可机读的设计契约。

本设计系统把**视觉真相前置**：设计令牌、组件契约、每术蓝图、内容块契约集中在这里，作为渲染器、设计、内容生产者的共同上游。

## 2. 目录结构

```text
design-system/
├─ tokens/
│  ├─ tokens.json        # 色彩/字体/字号阶/间距/形状/布局令牌（机器可读）
│  └─ tokens.css         # 同一令牌的 CSS 变量实现（含 body[data-shufa] 最终色板）
├─ registry/
│  ├─ components.json    # 64 个组件契约：rootClass + requiredParts + variants + contentContract …
│  └─ block-types.json   # 14 类内容块契约（来自 docs 规范）+ 共享硬规则
├─ blueprints/
│  ├─ _shared.json       # 20 术共享骨架、硬契约、六附录、块→组件路由
│  └─ <20 个 slug>.json  # 每术：规范文档 / 样例 / 金标 / 输出格式 / 底稿段 / 渲染章 / 组件 / 必需与禁止
├─ preview/
│  ├─ index.html         # 组件 Gallery + Tokens + 20 术蓝图总览（由脚本生成）
│  └─ gallery.css        # Gallery 专用样式（令牌驱动）
├─ baselines/
│  └─ render_snapshots.json  # P4：20 术基线结构快照（组件/语义键/DOM 结构 hash）
└─ tools/
   ├─ validate_design_system.py   # 设计系统校验器（令牌/组件/金标覆盖/蓝图/块契约）
   └─ build_preview.py            # 由注册表与蓝图重新生成 preview/index.html
```

## 3. 权威来源与冻结口径

| 优先级 | 文件 | 管什么 |
| --- | --- | --- |
| 1 | `examples/html/07_紫微.html`、`07_紫薇02样例.html` | 视觉基准：**两份均为最低标准（不是上限）**；完整骨架与紫微编辑层信息图都是必须达到的下限 |
| 2 | `docs/报告视觉设计规范.md` | 设计哲学、令牌、版式、组件图鉴、验收契约 |
| 3 | `docs/解读层标准.md` | L1/L2/L3 三层、原文五步、白话三段式、分歧三原则、五件套、评级精讲 |
| 4 | `docs/厚解读结构统计.md` | 20 术 13,645 行实证：八段骨架、六附录、表三档、五步链/五件套频次 |
| 5 | `docs/RULE_SPEC_盘面覆盖.md` | F 编号八列总表、六档程度、六条通道、信号簇、被否分支、五率 |
| 6 | `docs/_段落增补规范.md` | KEEP / IN / NEW 段落增删纪律 |
| 7 | `docs/<分术>.md` | 各术输出格式骨架（10 段/模块 A–E/14 段等）与字段组 |

令牌取值来自金标最终级联（`body[data-shufa]` 覆盖层）：墨 `#1C1916` · 狐橙 `#EE7B3A / #C2531B` · 青玉 `#9FDCC6 / #24765F` · 朱砂 `#D5432F` · 纸白 `#FFFFFF`；全站零圆角、无浮起、发丝线 `0.5pt` / 墨线 `1pt` / 强调条 `4px`。

## 4. 组件注册表

`registry/components.json` 收录 108 个组件，分五层：

- **core（公共内核）**：封面、盘眼、要素条、卷目、章节/节题、导语、语义段落、定义清单、经引、批注、逐句白话、判断卡、分歧天平、状态清单、步骤块、设问段、表格、折叠明细、标签胶囊、白话总结、判词图版、卷末落款、盘面卡、影响权重图谱、评分刻度、六维画像、交叉验证、观察刻度尺、争议说明卡、七级评级阶梯等；
- **ziwei（紫微专属，frozen）**：`pn-ziwei` 星图、`zw-gloss`、`zw-palaces`、`zw-anchors`、`zw-huaflow`、`zw-huain`、`zw-flying`、`zw-fxmap`、`zjx-card`、`zw-geju`、`zw-gejupu`、`zw-daxian`、`zw-xiaoxian`、`zw-skeleton`、`zw-gates`、`zw-acts`、`zw-actions`、`zw-years`、`zw-retro`、`zw-board`、`zw-luopan` 等；
- **bazi（八字专属，frozen）**：`pn-sizhu` 四柱盘、`bz-qp` 四柱全盘账表、`bz-yj` 元局与判断层、`bz-dy9` 大运九步、`bz-dayun` 大运八步阶梯、`bz-facts`、`bz-rel` 刑冲合害、`bz-ws` 旺衰两法、`bz-ws-basis` 旺衰四维、`bz-geju` 格局三说、`bz-gates` 格局三关、`bz-combos` 十神组合、`bz-xiji` 喜忌调候、`bz-fasi` 用神四法、`bz-fives` 五神、`bz-years` 流年编年、`bz-year-break` 流年细读、`bz-retro` 前事反推、`bz-future` 后事刻度、`bz-legend` 盘图图例、`bz-wuxing` 五行力量图、`bz-bingyao` 病药评级、`bz-lucky` 趋吉七件套、`bz-avoid` 避凶红线、`bz-six` 六维命谱、`bz-clash` 用神对撞、`bz-votes` 两票并置、`bz-sb-grid` 层次精讲三卡；
- **liuyao（六爻专属，in-migration）**：`ly-legend` 读法图例、`ly-hero` 本卦变卦卦象眼、`ly-lines` 六爻线位表、`ly-fives` 五神定位、`ly-strength` 旺衰七查、`ly-shijue` 十字诀、`ly-days` 应期刻度、`ly-sum` 盘眼摘要、`ly-matrix` 吉凶矩阵、`ly-grade` 七级评级、`ly-scores` 分项评分、`ly-why-grid` 档位说明、`ly-bingyao` 病药双翼、`ly-lucky` 趋吉行动图版、`ly-avoid` 避凶双翼盘、`ly-gaps` 缺项与降级声明；已冻结并双金标；
- **art-fallback（通用兜底层）**：`art-ledger`、`at-dossiers`、`at-mosaic`、`art-actions`、`at-cert`、`art-compare`、`art-counter`、`art-callout`、`art-cross`。

每条契约包含：`id`、`name`、`family`、`status`、`role`、`selector`、`rootClass`、`requiredParts`、`optionalParts`、`variants`、`contentContract`、`usedBy`、`tokens`、`notes`。另维护：

- `forbiddenForZiwei`：`at-mosaic / at-dossiers / art-ledger--conditions / chart-cols / ch-grid / art-fallback`；
- `globalModifiers`：语义修饰类（`ji/zhong/xiong/warn/cur/foxt/jade/blue/mute` 等）。

> 关键发现：`zw-impact / zw-scores / zw-six / zw-cross / zw-future` 虽带 `zw-` 前缀，实际已跨术复用（六爻、八字等都在用）；本系统按**公共内核**维护，避免误判为紫微专属。

## 5. 蓝图（20 术）

每份 `blueprints/<slug>.json` 由脚本结合分术文档与样例实渲染生成，包含：

- `docFiles`：分术规范（合婚/射覆/失物寻人无独立文档，指向六爻/金口诀/八字共享文档并在 `goldNotes` 标注）；
- `docOutputFormats`：从分术文档「输出格式」段解析出的声明章节/模块；
- `sourceSections`：样板厚解读的 `##` 段骨架（含 ①–⑩ 与附一–附六）；
- `renderOutline`：当前渲染产出的 h2 章及其组件清单；
- `dedicatedSignatures`：该术专属图鉴签名（来自 `report_art.SHUFA_SIGNATURES`）；
- `observedComponents`：当前样例渲染中实际出现的注册组件；
- `requiredComponents` / `forbiddenComponents`：必需与禁止组件。

状态：**ziwei = frozen**；**bazi = frozen**（`06_八字.html` + `06_八字02样例.html` 双金标）；**liuyao = frozen**（`01_六爻.html` + `01_六爻02样例.html` 双金标，1.1–8.4 专属图鉴已重设计）；其余 **17 术 = `draft-pending-migration`**，等待逐术冻结蓝图与补第二份金标。

> 注意：目前**紫微与八字已完成蓝图冻结**。其余 18 术已接入公共令牌/语义键/运行时审计与结构快照，但它们的 `requiredComponents` 仍只是公共骨架级，尚未逐术冻结专属图鉴契约与独立双金标，因此不能视为「全部 20 术已适配到同一高规格」。

## 6. 内容块契约（L1 前置）

`registry/block-types.json` 将 `docs/` 中的写作硬规则翻译成 14 类 typed block：`header-meta`、`pan-facts`、`interpretation`、`original-five-step`、`plain-three-part`、`divergence`、`dimension-five-piece`、`rating`、`certainty`、`timeline`、`action-plan`、`risk-boundary`、`plain-summary`、`appendix-trust`。每个块声明 `requiredFields`、`semanticKeys`、`mapsTo` 组件与 `renderRule`，并汇总共享硬规则（原文条数下限、五件套、分歧三原则、八列总表、六档程度、六条通道、六附录、禁删纪律等）。

这是下一步「厚解读 → IR → 校验」的契约基础：块类型明确后，渲染器不再靠中文关键词/编号猜测组件。

## 7. 校验与预览

```bash
# 校验设计系统（令牌一致性 / 组件契约 / 金标类名覆盖 / 蓝图 / 块契约）
python design-system/tools/validate_design_system.py

# 重新生成 Gallery
python design-system/tools/build_preview.py
```

当前校验结果：

- tokens：99 个 CSS 变量，核心色/字体栈与 `tokens.json` 一致；
- components：64 个组件，ID 唯一，令牌引用全部合法；
- 金标类名覆盖：`07_紫微.html` 328/328、`07_紫薇02样例.html` 386/386（0 未注册类名）；
- blueprints：20 份全部通过路径存在性、引用合法性、required/forbidden 非冲突、紫微必需类齐全；
- block-types：14 个，`mapsTo` 全部可解析。

## 8. 使用规矩

1. **先注册，后使用**：渲染器输出的任何根组件/类名必须在 `components.json` 中注册；未注册类名直接视为漂移。
2. **Token 优先**：禁止在组件里硬编码色值/字号；新增语义色先加到 `tokens.json` + `tokens.css`。
3. **改设计先改系统**：先改 tokens/注册表/蓝图 → 再改渲染实现 → 重出快照/金标 → 人工批准；禁止直接改单份报告 HTML。
4. **金标是产物**：两份紫微金标与后续各术金标将是设计系统的编译产物/视觉快照，不再作为手工维护的源头。
5. **扩展术法**：新增/迁移一术 = 冻结 blueprint（docFiles + sections + required components + ded script）→ 注册专属组件 → 重出金标 → 走校验器与漂移探针。
6. **版本同步**：设计系统版本 `1.0.0` 与技能版本一起记录到 `CHANGELOG.md`；破坏性调整需升主版本并归档旧金标快照。

## 9. 运行时接入（P2 内容契约 + P3 渲染器）

设计系统已经接入渲染链路，核心模块：

| 模块 | 作用 |
| --- | --- |
| `scripts/libs/util/design_system.py` | 设计系统运行时：加载 tokens / 组件注册表 / block-types / 蓝图；语义标签归一化（`normalize_label`）；显式语义键 `split_label_key`；契约 CSS `inject_contract`；组件级审计 `audit_html` |
| `scripts/libs/util/report_ir.py` | 厚解读 → Content IR v1：章节槽位分类、块类型化、导语标签 semantic key、五步链/五件套/宿命词语义诊断 |
| `scripts/libs/util/report.py` | `_point_html` / `_vc_head` 输出 `data-key`；`to_html` 注入 `<meta name="ir-*">` 与设计系统契约样式（最终令牌 + data-key 语义配色）；`body` 带 `data-ds-version` / `data-ds-art` |
| `scripts/libs/util/report_adapter.py` | `payload_from_text` 写入 `content_ir`；`_gate_structure` 增加设计系统组件级审计 + 内容契约硬错误门 |
| `scripts/libs/util/report_atlas.py` | 章节标题别名表（确定性/风险边界/行动建议/…）；紫微 `_zw_blocks` 编号漂移回退到 h3 标题关键词定位 |
| `scripts/libs/util/report_art.py` | lead-p→point 归一化时同步输出 `data-key` |

### 新增写作语法（可选、向后兼容）

- 既有标签写法照旧：`**白话**：……`，由 `block-types.json.semanticPointKeys`（含同义词：说白了 / 何时算错 / 对你而言 / 凭据 / 放回本盘…）归一化到 `data-key`。
- 全新标签可用显式语义键：`**说白了{plain}**：……`，支持 `plain / landing / counter / evidence / default`；显示标签自动剥离 `{key}`。
- 契约 CSS 根据 `data-key` 上色，最终令牌由 `tokens.css` 在样式末尾注入，语义色不再依赖原始中文措辞。

### 验证

```bash
python tests/design_system_test.py       # 语义键 / IR / 契约注入 / 组件审计 / 校验器
python tests/design_snapshot_test.py     # P4：20 术结构快照对比（变化即失败）
python tests/design_snapshot_test.py --update  # 人工确认设计变更后更新基线
python tests/drift_scan.py               # 漂移探针（20 术 × 4 变异）
python tests/render_coverage_test.py     # 20 术渲染覆盖（含金标最低标准）
```

结构快照基线：`design-system/baselines/render_snapshots.json`。改设计/渲染链路后，必须确认差异属于预期，再 `--update` 更新基线；禁止未经确认直接更新。

## 10. 路线进度

- **P0（已完成）**：冻结设计系统 v1.0、金标类名全覆盖、20 术蓝图、内容块契约。
- **P1（已完成）**：全 20 术漂移扫描探针，产出漂移地图；接入后复测 renumber / relabel / rename_sections 漂移归零。
- **P2（已完成）**：厚解读 → Content IR v1（typed blocks + semantic key + 契约诊断）；保留 legacy Markdown 解析兼容；新增显式键 `**标签{key}**`。
- **P3（已完成首版）**：渲染器注入设计系统 tokens + `data-key` 语义配色；`_gate_structure` 接入 `design_system.audit_html` 与 `report_ir`；章节标题/编号漂移回退到蓝图 `sectionIndex` 与别名表。
- **P4（已完成首版）**：注册表/蓝图硬门禁、变异探针、20 术结构快照基线 `design_snapshot_test.py`。后续可扩展为无头浏览器视觉截图 diff。

## 11. 漂移探针结果（接入前后对比，2026-12-16）

探针：`tests/drift_scan.py`（20 术 × 基线 + 4 变异 = 100 次渲染）。输出：`workplace/report/drift_scan_20261216/DRIFT_MAP.md` 与 `drift_scan.json`。

### 接入前（首轮扫描）

- 基线：20 术渲染成功、Audit 20/20。
- 变异 80 次：漂移线索 **52 次**，其中 **audit 仍为 ok 的静默漂移 32 次**。
- `relabel` **20/20 漂移**（语义标签换同义词后落回默认色）。
- `rename_sections` **9/20 漂移**（仅改 H2 措辞就丢 `ac-item/at-cert/zw-cross/why/zw-six`）。
- `renumber` **3/20 漂移**（紫微丢 8 个专属组件；金口诀丢 `zw-scores`；相术丢 `why/zw-six`）。
- `extra_section` 20/20 出现线索（`audit_leaks` 误报 + 新标签未识别）。

### 接入后（复测）

- 基线：20 术渲染成功、Audit 20/20；设计系统组件审计 20/20 通过。
- 变异 80 次：漂移线索 **20 次**，**组件级静默漂移 0 次**。
- `renumber`：**0/20 漂移**（编号漂移由蓝图 `sectionIndex` 回退到 h3 标题定位）。
- `relabel`：**0/20 漂移**（语义键归一化 + `data-key` 契约配色；`semantic_keys` 分布与基线一致）。
- `rename_sections`：**0/20 漂移**（章节标题别名表 + `_drop_section` 保护 + `report_art` 上下文别名）。
- `extra_section`：新增内容均被 Art 层接住（uncovered=0 / fallback=0）；`audit_leaks` 对单字母表头的误报已修复；仅剩 `**新段落标签**` 这类未收录语义表的新标签落默认色（新造标签应使用显式键 `**新段落标签{plain}**` 或扩充 `semanticPointKeys`）。
- 基线语义标签补全：`semanticPointKeys` 已扩充同义词与常见自定义标签（取谁/另一说/各判什么/限运落点/行动指向/七级评级/一句话/校验说明等）；语义覆盖率：紫微 0.823、六爻 0.910、射覆 0.969、合婚 0.859、失物寻人 0.882…。

### 本次修复对应

- **语义键**：`block-types.json` 扩充同义词 + `semanticKeyStyles`；`design_system.normalize_label` / `split_label_key`；`report._point_html`、`_verdict_card_html`、`report_art` 归一化输出 `data-key`；契约 CSS 按 `data-key` 取色。
- **编号/标题漂移**：`report_atlas._HEAD_ALIASES`（确定性标注/风险边界/行动建议/…）、`_ZW_NUM_ALIAS`（紫微编号）、`blueprint.sectionIndex`（20 术 h3 编号→标题回退）、`report_adapter._drop_section` 保护别名章节。
- **语义组件识别**：`report._is_card_point_label` 在保留 art-diverge/art-compare 结构的前提下接受语义别名；`report_art._list_kind` 接受「可信度」上下文。
- **泄漏检测**：`report_art.audit_leaks` 的英文字母残留规则由单字母 `[A-Za-z]` 收紧为 `[A-Za-z]{2,}`，放行合法单字母表头（A–H）与「A股」等，仍拦截代码/英文词组残留。
- **运行时门禁**：`report_adapter._gate_structure` 已接入 `design_system.audit_html`（必需/禁止组件、令牌注入、语义键覆盖）与 `report_ir` 硬错误；渲染输出带 `data-ds-version`、`ir-schema` 等元信息。
- **P4 结构快照**：`tests/design_snapshot_test.py` + `design-system/baselines/render_snapshots.json`，20 术基线 DOM/组件/语义键指纹对比，改动需人工确认后 `--update`。

> 结论：设计系统接入渲染链路、内容契约诊断、结构漂移修复、泄漏误报修复、语义别名扩充与 P4 结构快照门禁均已完成；组件级静默漂移为 0。
