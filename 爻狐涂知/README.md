# 爻狐涂知技能（yaohu-tuzhi）

> 当前版本：**v1.16.79**（2026-12-23）。更新日志见仓库根 `CHANGELOG.md`；版本号以 `VERSION` 为准。
> 这是**技能本体**。仓库根目录还有 README / LICENSE / CHANGELOG / 安装脚本，那些属项目层，不随技能分发。

## 这是什么

传统术数占卜的确定性工程：**起盘用脚本算**（`scripts/cast.py`，17 术里 13 术可确定性起盘；测字 / 相术 / 天文占 / 其他为纯文本断法），**断卦引典籍原文**（`国学czhengli/` 语料 + `references/` 速查），
每条判断都必须落到「典籍原句 / 规则编号 / 盘面字段」三类证据之一，并由 `gate/` 复核。

## 30 秒上手

```bash
python scripts/cast.py xiaoliuren --time "2026-10-07 10:00"   # 小六壬（最快）
python scripts/cast.py liuyao --json                           # 六爻（自动摇卦）
python scripts/cast.py bazi 2001 9 22 4 0 0 1 --lon 119        # 八字
python scripts/cast.py qimen --time "2026-10-07 10:00"        # 奇门
python scripts/cast.py events 2001 9 22 4 1 --future 2       # 命理三术·事件级前事反推+后事预测(八字/紫微/七政三通道独立)
```

输出结构：盘面事实 → 各术专题分析 → 分段推理 → 一眼摘要；stderr 的 `[gate]` 只标审校状态，不进文案与报告。

## 运行产物位置（本地 / Trae 云端）

技能不会把运行产物默认写进技能安装目录。所有新生成的底稿、报告、盘图、盘面骨架、案例与后验记录统一放当前工作区的 Workplace：

| 产物 | 默认位置 |
|---|---|
| 厚解读底稿 | `workplace/drafts/` |
| Markdown / HTML 报告、单独 HTML 盘图 | `workplace/report/` |
| 盘面骨架 | `workplace/manifest/` |
| 新案例、错因、反馈、trace、后验 | `workplace/cases/` |
| 评测结果与日志 | `workplace/bench/` |
| 知识图谱重建产物 | `workplace/data/` |

云端运行时把 `YAOHU_WORKPLACE` 设为当前工作区可写的 Workplace 精确目录；本地未设置时会自动定位已有 `workplace` / `Workplace`。相对 `--out` 和 `--manifest` 分别落入上述 `report/`、`manifest/` 子目录，显式绝对输出路径仍尊重调用方。`YAOHU_OUT_DIR` 仅覆盖报告目录。`--report-from` 是输入路径，不会被重定向。

## 产出双格式报告

```bash
python scripts/cast.py <术法> --report-from "<Workplace>/drafts/<术法>_厚解读.md" --out <报告前缀>
# → workplace/report/<报告前缀>.md + .html（自包含，可离线打开/截图/打印）
```

报告统一从厚解读底稿生成：`report_adapter` → `report_atlas` → 逐术 `atlas_ext.polish`，
默认过 `fcfv --strict` 内容门与形制门，不过拒绝落盘；渲染前自动降噪（去规则编号、脚本名、
`文件:行号`，证据只留书名）。`util/report.py` 只作为内部渲染库被 cast.py / report_adapter 调用，
`report.py --payload <json> --out ...` 直出入口已封口（会返回退出码 2 并提示改用 `cast.py <术法> --report-from`）。
示例：`cases/reports/demo_梅花.html`。

### 报告产线（唯一出口，全术通用）

> **硬规则**：文案与报告一律逐段照 `docs/<术>.md`「输出格式」产出（段名/段序/白话/评级/标注/免责），
> 脚本 stdout 只是事实层、不得当文案；原文能回查写「书名:行号」，查不到明标「典籍未收录」。详见 SKILL.md「零、输出硬规则」。

报告不是某个术法的私产：所有对外交付的 md/html 都走同一条产线 `util/report.py` + `report_adapter` + `report_atlas`（厚解读底稿 → Markdown + 自包含 HTML）。`util/report.py` 的内部 payload 直出入口已封口，对外只认 `cast.py <术法> --report-from`。术法只负责产出自己的文案，产线只做两件事：**识别结构、组装文档模型**。

#### 一条链路：术法先断，底稿后装

```
提问 → 选术法 / 确定性排盘 → 术法完成自己的分析与判断
     → 按 docs 输出契约写出该术厚解读底稿（Markdown）
     → 产线读取底稿 → 识别盘面 / 表格 / 专题分析 / 典籍 / 结论 / 应期 / 趋避
     → 组装报告文档模型 → md + html
```

| 开关 | 作用 |
|---|---|
| `--report-from <文件>` | 读一份按 docs 写好的厚解读底稿（Markdown），直接出报告（需配 `--out`，首参写术法名） |

```bash
python scripts/cast.py liuyao --report-from "<Workplace>/drafts/底稿.md" --out liuyao_report  # → workplace/report/liuyao_report.{md,html}
python scripts/cast.py touzi 018734 --market etf --multi --with-data --out touzi_018734      # → workplace/report/touzi_018734.{md,html}
```

报告只从厚解读底稿生成；术法终端输出仅供人工阅读，不再直出报告。

测字 / 相术 / 天文占 / 其他 / 命理三术：脚本只产事实层（排盘 / 前事 / 分段推理），十段里的原文引用、
逐句白话与断事由断卦方按 `docs/<术>.md`「输出格式」补全，文档写好后直接用 `--report-from` 进产线。docs 是唯一契约。

命理三术的前事反推用 `cast.py bazi|zhiwei ... --qianshi`（七政 `--qianshi --birth "…"`）取事实，
三术各走各的通道、不融合；时间节奏段缺前事即判不合格。




#### 装配三档（差别在读什么）

| 装配档 | 术法 | 装配器 | 输入 |
|---|---|---|---|
| 专用 | 投资占验 | `util/touzi_report.py` | 结构化盘面 + 判定（矩阵/逐窗/盘图） |
| 半通用 | 有 `pan_json()` 的术法（逐个升级） | 该术 judge + `util/report.py` | 结构化盘面 + 断法证据 |
| 通用兜底 | **其余全部术法** | `util/report_adapter.py` | 文案原文，逐段编译 |

通用兜底不伪造盘面字段（取不到就少写）；要考据层（原句 + 可回查出处）就把该术升级成专用装配器。

#### 产线认哪些结构（原文是数据源，不是附录）

`source_sections()` 按文案里的 `【标题】` 与缩进把原文编译成报告章节，角色只有这几类：

| 角色 | 识别依据（标题里出现） | 归到报告哪 |
|---|---|---|
| `facts` | 第一个盘面块 | 盘面事实 |
| `summary` | 一眼摘要 / 结论摘要 | 摘要卡 |
| `quotes` | 断语编译 / 典籍 / 原文 | 原文依据（引文） |
| `timing` | 应期 / 时间节奏 | 应期 |
| `actions` | 趋吉避凶 / 行动建议 | 趋避 |
| `baihua` | 白话 | 白话解读 |
| `custom` | 其余专题 | 对应专题章节 |

块类型：对齐表转 `matrix`、键值转 `rows`、`【吉】句（书:行）` 转 `quote`、箭头链转 `chain`；
八字另有语义组件（`meta_grid` / `bazi_chart` / `meters` / `card_group` / `score_grid` /
`summary_cards` / `luck_cycle` / `reasoning`）。**结构化归位后不再回贴原文附录**——原文是数据源，
不是报告里的一章；新组件只能追加，不能替代原术信息。

#### 报告的可读块（只加不换）

- **三句话看懂**（`highlights`）：一句结论、一条最关键的断语、应期。给不读长文的人一个入口。
- **术语小抄**（`terms`）：只解释本盘真出现的词，并给出「本盘取值」——「旬空」不是词典释义，是「这一爻现在落空」。
- **分段推理**（`segments`）：段名（吉/凶/中）：说明，直接取推理链，不改写。
- **投资占验白话章**：专用装配器另配「投资占卜（白话版）」与时间窗矩阵。

前三个块属于「加」：没有它们报告仍成立，但只剩骨架；有它们也不得挤掉术法的盘面、原文、应期与趋避。

### 手机端排版约定（改报告样式前先读）

HTML 报告要能被手机直接看，排版遵守四条硬约定：

1. **结构不拆**：梅花盘三卦始终横排、紫微/奇门仍多列。**禁止**在窄屏把盘图改成竖排单列——竖排会把页面拉长数倍，读起来又长又空。
2. **图元流体缩放**：爻线 SVG 用 `viewBox` + `width:100%`（上限 126px）跟着列宽自动变窄；盘内表格用 `table-layout:fixed` + 百分比列宽（16/35/35/14），爻线 SVG 随单元格缩放。图随屏宽变，但**不引入 `transform/zoom`、不引 JS**——报告保持自包含静态页（回归测试守护「无 script 标签」）。
3. **文字保可读**：只收敛盘图内部单格尺寸（爻线、体用标签、内边距、盘内字号），不整体缩小，正文也不改字号层级；整块缩到蚂蚁字视为不合格。
4. **不横滑、不撑破**：任何元素都不得超出 `body` 宽度；表格宁可压缩列宽与字号，也不要 `display:block` 横向滚动（手机上横滑和「长」一样难用）。

> 投资占验的「时间窗矩阵」是 5 列表格（档位/方向/评级·强度/置信/节点）：宽屏出表格，≤760px 时表格隐藏、
> 改用**两行式清单**（第一行「档位＋方向标签」，第二行「评级·强度　置信　节点」）——5 列硬塞进 320px 会把表头
> 竖排断字、把节点数字拆行，所以窄屏换形态而不是压字号；「逐窗解读」整宽卡片，卡内术断与白话不折叠。

断点只有两档：`≤760px`（手机/平板竖屏）与 `≤360px`（超窄屏）；「结论」指标卡在 2 列时横跨整行。打印时（`@media print`）保持 A4 原版式。

## 语料放哪

`国学czhengli/` 不随技能分发（体积大）。**云端仓库是唯一权威来源**，按下面顺序找：

1. 环境变量 `YAOHU_CORPUS` 指向语料目录（离线/自定义场景才需要）；
2. 云端稀疏克隆缓存 `~/.cache/yaohu-tuzhi/corpus`（默认走这条）：首次自动克隆，
   之后超过 `YAOHU_SYNC_TTL`（默认 1800 秒）自动 fetch 到云端最新提交，
   断卦引文、gate 回查、回归测试读的是同一份副本；
3. 云端不可达且无缓存时，才回退技能目录上一级的 `国学czhengli/`。

都没有时，断卦会明说「知识库未就位」，不会编造经文。

## 目录

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 总纲：路由 → 选术 → 起盘 → 分层断卦 → 质检 |
| `SKILL.en.md` | 英文路由与输出契约 |
| `docs/` | 17 份分术文档 + 跨术能力文档（如 `前事反推事件级升级方案.md`）+ `RULE_SPEC_*.md` 规则表 |
| `references/` | 结构化速查（用神表 / 格局 / 取象 / 术语） |
| `scripts/` | `cast.py` 起盘入口、`libs/pan` 排盘、`libs/judge` 断语规则、`libs/data` 行情、`libs/gate` 质检 |
| `schemas/` | 盘面事实与断语的 JSON 契约 |
| `cases/` | 案例库、错因库、后验闭环（`outcome.py`） |
| `examples/` | 盘面填满样例 `*_FCFV样例.md`（16 份）；**解读层成稿样板** `厚解读/`（20 份 / 13,645 行，报告厚度以此为标准）；渲染样张 `html/`（20 份） |
| `tests/` | 全部回归（金标 / 对抗 / 规则 / 契约 / 后验 / 推理链 / 路径守护 / 盘面清单） |

## 自检

```bash
python tests/regression_test.py            # 全量回归（342 项）
python tests/reasoning_chain_regression.py # 12 术分段推理链
python tests/gold_regression.py            # 20 例冻结金标
python tests/doc_path_test.py              # 文档路径守护
python tests/pan_manifest_test.py          # 盘面清单产线验收
```

## 边界

- 只断方向与趋势，不作医学诊断、法律意见、投资指令；
- 断语质量尚**未用真实结果检验**；`cases/outcome.py` 是为此准备的回填闭环，
  样本不足 30 条时统计会明确写「不给结论」。

完整说明与许可见仓库根目录 `README.md` / `LICENSE`。


