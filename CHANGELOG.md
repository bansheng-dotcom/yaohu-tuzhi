# CHANGELOG

## [1.5.2] - 2026-12-16

### 修复 · 八字报告走产线即降级（渲染器容错 + 骨架对齐）
- **盘图五列残表**：产线骨架（`pan_manifest._art_bazi`）此前输出「左侧行标签列 + 四柱」的五列字符画，宽度还超过 docs 的 ≤64，而渲染器 `report_adapter._pillar_block` 只认四列形制，标签列被当成第五根柱，图上出现「干支／十神 十神／藏干 藏干／空亡 地势」这类残表。**只改骨架侧**：`_art_bazi` 改回四列、收窄到 57，并补 `读法：1 干支 2 十神 3 藏干 4 地势 5 纳音 6 空亡` 行。渲染器不为此加容错——五列不是受支持形制，遇到即被形制门打回，不静默降级。
- **层次精讲评分条压字溢出**：判分写成「24 分·中等偏上」时匹配不到 `24/35` 正则，落入 `.sb-row.total` 兜底分支，长说明被挤进 18mm 窄列，压字并把整页撑到 1418px。现无满分的写法改走「名／分／说明」四段块，版面不再溢出，也不再回落成三条 50% 的假进度条。
- **内部附录进读者版**：`_DROP_SECTION_RE` 补 `附录`，产线骨架自带的「附录（A · 增补段）」不再把宫位／岁／十神／评分／喜忌／主路径信号等内部决策字段渲染给读者。
- **命主概要未命中摘要版式**：`_source_role` 补 `命主概要`，标题写「四、命主概要」时也能落到「一眼摘要」专属版式。

### 新增 · 交付门（内容门 + 形制门）与底稿保护
- **默认交付门**：`cast.py <术> --report-from … --out …` 现在先过两道门再落盘——
  内容门 `fcfv_test --strict`（五率 + 盘图 + 被否分支 + 可证伪），形制门三条结构断言
  （评分条不得落 `.sb-row.total` 兜底分支、正文不得出现附录章、八字盘图必须是结构化四柱卡 `sz-grid`）。
  任一条红即 `ReportGateError` → 退出 1 且**不写任何文件**；`--no-gate` 仅调试用。
  库内 `emit()` / `emit_from_source()` 默认 `gate=False`，避免测试与内部装配被外部质检绑死。
- **底稿不再被覆盖**：`--out` 前缀会同时写 `.md` / `.html`，与输入底稿同名时直接拒绝并提示
  「底稿放 `workplace/drafts/`、报告落 `workplace/report/`」，根掉「回写稿顶掉底稿」。
- 三步顺序写进 `SKILL.md` 硬规则：① `--manifest` 出骨架 → ② 填成厚解读底稿 → ③ `--report-from` 渲染，不得合并。

### 验证
- 金标准 `examples/厚解读/06_八字_厚解读版.md` 重跑与 `examples/html/06_八字.html` 仍逐字节一致（仅「生成时间」时间戳不同）；20 份金标准底稿全部 `fcfv --strict` 通过，交付门不会误伤既有产线。
- 以「五列盘图 + `NN 分·档位` 判分 + 附录段 + 四、命主概要」构造的**不合规**输入重跑：五列盘图被形制门打回（exit 1、未落盘）；同一份内容改成四列盘图后正常产出，评分条不压字、附录被剥离、页面宽度 1240、章节序与金标准一致。
- 交付门反向验证：无 F01 总表的回写稿被内容门打回（exit 1，未落盘）；三列残盘被形制门打回（exit 1，未落盘）；同名输出被覆盖保护拦下。
- `doc_path_test` / `render_coverage_test` / `report_regression` / `pan_manifest_test` / `architecture_test` 全绿；`gold_regression` 金标 20/20、对抗 10/10、泄漏 10/10，另有 2 项 `adversarial_10.jsonl` / `leakage_10.jsonl` 的 sha256 基线漂移为本次改动前既有问题（文件未改动，基线表未同步）。

### 已知问题（待单独处理）
- 链路仍不幂等：把已产出的 `.md`（文档模型回写稿）再喂 `--report-from` 会重复生成术语小抄／结论总结／免责声明。
  当前靠内容门拦住（回写稿没有 `F01` 八列总表，直接打回），未做「回写稿 → 底稿」的逆向识别。

## [1.5.1] - 2026-12-16

### 修复 · 用户复核两点（覆盖全部 20 术）
- **经引底色去除**：`blockquote.art-quote` 与 `art-note-line` 取消暖色块垫底，改为透明纸底 + 顶墨线 / 左侧墨橙轴线 + 实心「引」章，引文不再像一张色块贴纸。此规则在全部 20 份报告生效（`art-quote` 共 272 处、`art-note-line` 共 241 处）。
- **后事观察刻度时间轴重排**：`.zwf-grid` 由 `repeat(5,1fr)` 网格改为 `display:flex` + 每列 `flex:1 1 0`，3 / 4 / 5 列都按列数均分满宽，不再「全堆在左边」；列内统一为「年份·干支 / 细线 / 宫位 / 观察点」四层节奏，偶数列加极浅斑马纹；移动端自动改纵向堆叠。此组件在全部 20 份报告出现（共 84 处），此前 v1.5 未覆盖到，现已补齐。

### 加固 · 防漂移
- 设计契约测试新增两条断言：`zwf-grid{display:flex`（时间轴均分列）、`art-quote{background:transparent`（引文无底色块），任一术缺失即红灯。

## [1.5.0] - 2026-12-15

### 新增 · 语义配色系统（同一语义 → 同一颜色）
- 建立纸本四色令牌：狐橙 / 青玉 / 朱砂 / 赭石 + 中性墨纸，统一在 `report_art.ART_CSS` 末尾注入。
- `.p-label` 标签胶囊改为宋体小方章样式：浅色底 + 左侧小色块，按 `data-k` 语义词自动取色
  （白话→青玉、套到本盘→赭石、分歧/反例/边界/算我错→朱砂、原文/证据→墨纸、术语→狐橙），
  不再依赖具体报告措辞，新底稿换说法也落在同一套配色上。
- `.lead-p` 导语段补暖纸底、狐橙左轴、标题着色与行内加粗强调色，与标签胶囊同一套视觉语言。

### 美化 · 六爻卦谱重做为一张图
- `figure.pan-card.chart-yao` 取消「一爻一行色块」的分块感：`.yao-chart` 改为单一网格，
  `.yao-row{display:contents}` 让六爻并作一张连续卦画；左侧爻位与卦画合成无横线的竖排卦柱。
- 卦画爻线统一 2.4mm、断爻等分同宽、缺口收窄并左对齐；世/应只保留爻位旁小方印与实心徽标，
  不再整行铺色；标记徽标按语义分色（世/应实心、空破冲朱砂底）。
- 移动端单独降级规则（隐藏列头与六神列、收窄卦柱），不再沿用旧的分行样式。

### 变更 · 其它细节统一
- `.def-k` 定义清单标签改为右对齐小方章，长标签不再撑破 34mm 标签栏；`bound` 清单保持朱砂色。
- 短标题 `p.lead-p`（≤12 字、无问句/引号）自动收敛为 `.source-p.point` 标签胶囊，同义结构不再出现
  「一个报告是小标签、另一个报告是加粗标题」的形态漂移；长问句仍保留导语标题式排版。
- `blockquote.art-quote` 改暖纸底 + 实心「引」章；`art-note-line` 补左侧墨橙轴线。
- `examples/html/` 20 份样板此前停留在 18:58 的旧产物（无 Art 层），已全部用当前管线重生成，
  样板与实测输出同为 v1.5.0 视觉。
- `tests/render_coverage_test.py` 新增「设计契约」：20 术逐一断言语义色令牌、标签取色规则、
  导语/经引样式、卦谱同一网格、世应小印均已注入，任一新报告缺失即红灯。

## [1.4.0] - 2026-12-15

### 重构 · 统一报告编辑语言（消除跨报告漂移）
- `verdict-card` 全部统一：无头卡片由 DOM 自动补 `.vc-head.art-vc-head-mini`「逐句落到本盘」；
  有头卡改为「小眉标 + 宋体结论」上下结构；所有 `.source-p.point` 统一为「小方框标签 + 正文」行内排版，
  不再出现标签换行/缩进不一致。
- `blockquote` 语义分流：典籍引文 → `blockquote.art-quote`（朱印「引」+ 顶墨线 + 纸底），
  说明/边界句 → `aside.art-note-line`（小方点边注条），修复 4 处说明句误套经引的问题。
- `gloss` 逐句对读重做：`.gl-row` 改双栏（左「原句」/右「白话」带栏签与竖分隔线），
  无原文行单独 `no-quote` 全宽；解决 `gl-q` 无设计问题。
- `mx-list` 判断矩阵：统一注入三列列头「断事维度 / 盘面事实 / 判定」，行斑马纹、结果改语义色徽标。
- `figure.pan-card.chart-yao` 六爻盘重做：题头改为宋体墨线题签，卦谱增加列头，
  行距/列宽统一，世应行整行底色 + 内嵌色轴。
- `pan-card` 盘脚、四位盘、九宫盘、合婚对照表、射覆候选卡、定义清单、评分条延续纸本档案设计语言并统一圆角/边线/间距。

### 新增 · 一致性审计
- `audit()` 新增 `inconsistent_blocks`：核查 verdict-card 卡头、blockquote 分流、yao-chart / mx-list 列头、
  gloss 配对、pan-card 题头；任一缺失即不通过，防止后续产出再出现格式漂移。
- 20 术实测：一致性 20/20 通过，0 漂移块、0 裸块、0 代码/英文残留（品牌字标除外）。

## [1.3.0] - 2026-12-15

### 修复 · 可见正文彻底去英文与代码残留
- 可见文本清洗升级：`原文原文` 重复、`（原文原文、19–20）` 引用残片清零；
  跨标签拼接的残片在序列化后用 `finalize_html()` 再兜一层。
- 可见正文去除英文：`vs→与`、单字母候选 `A–F→甲–己`、`X/Y→某`、`M1/M2→要点一/二`、
  `Q1→问一`、`Q2`、`S1–S3→要点一–三`、`F 号→编号`、`T+0→当日`、`1w→1周`、
  `DECISIVE/ADJUST/IMAGE/SCALE/CONTENTS` 删除、`claims/evidence/confidence→结论/依据/置信度`、
  `Det/Und→事实层/流派存疑`、`rules.xiaoliuren→断法规则`、`liuren_regress→六壬回归校验`、
  星座拉丁名转中文、`A股→内地股票`、`C位→中心位`、`bǔ→补`、`XX→某物`。
- `CHAPTER` 章节眉改回中文「第 X 章」；封面品牌字标 `YAOHU TUZHI` 按品牌资产保留。
- `audit_leaks()` 新增「英文字母残留」「原文重复残留」检查，20 术正文全部 0 命中。

### 重构 · 重点界面再设计
- `.verdict-card` / `.vc-head`：去掉左侧重叠边框，改纸本细线卡；头部「术语解读」改宋体双栏；
  无头卡片统一标「逐句落到本盘」。
- `.yao-chart`：重做六爻卦爻谱——等宽行、加粗爻线、世/应整行陶色底+内嵌轴线、徽标化神煞。
- `.plain-list`：旧版裸段全部改为 `art-compare` 比选卡或 `art-ledger` 卷宗，不再出现裸段落堆叠。
- `blockquote.quote`：改「经引」版式，去框、顶墨线、左上引号、底注右对齐。
- `.sb-list`：评分汇总条补进度轨（自动按得分/满分注入比例条），「满分/得分」重排。
- `.pn-four / .f4-col`：金口诀四位盘改横向四栏式盘（人元→贵神→将神→地分，将神浅底）。
- `.pan-foot`：盘脚改双列方点注释网格，去除旧版圆点分隔符。
- `.palace-grid`：九宫盘改纸底九宫格 + 宫位左侧语义色轴。
- `.pn-compare .cp-tbl`：合婚双盘对照表改男橙/女青双列表头、斑马纹、合计行暖底。
- `.sf-cand`：射覆候选卡改朱印方章编号（甲/乙/丙/丁/戊/己）+ 六维双列条目。
- `.def-list`：定义清单改 34mm 标签栏 + 内容栏的纸本账本行，斑马纹与单细线。

## [1.2.0] - 2026-12-15

### 修复 · 可见正文代码残留清零
- `report._LEAK_PATTERNS` 扩充：`脚本 bug` → `排盘差异`、`源码/引擎/函数` → 排盘域词、`起盘参数` → `起盘条件`、
  `代码输出/排盘代码` → 排盘、`[其他] 原文`/`txt\ 原文` 等引用占位符清除。
- `report.py` 矩阵表头统一过 `_public()`：此前表头绕过降噪，导致 `主路径（脚本）`、`（依 F26）` 直接漏进结果卡。
- `report_art` 新增末道可见文本清洗与 `<code>` 标签清理：内部标识（`rules.xiaoliuren`、`get_bu_ju`、`qizheng` 等）
  改写或移除，`<code>` 全部展开为普通正文，零 Markdown/层标签残留。
- 新增 `report_art.audit_leaks()`：代码残留、F 编号、规则编号、Markdown 残留、`<code>` 标签一键审计。

### 修复 · 通用界面排版遗漏与细节缺陷
- 逐句白话 `gloss` 重做：经句 `gl-q` 与白话 `gl-a` 双轨色条、空原文行补 `no-quote` 样式；
  修复 20 术中缺失原文栏的孤行。
- `verdict-card` 补齐无头变体 `art-vc-plain`、内边距统一、末段多余底边距清零。
- 修复 `.why p b` / `.step-v p b` 等被整段样式块级化导致的句中折行。
- 响应式修复：641–900px 恢复术语小抄三栏、六爻卦象爻线与题头布局、五神三栏、判断矩阵三栏；
  小字可读性下限抬升（标签 6.8→7.2pt、`zwi` 6→6.8pt、卷目编号 6.6→7.4pt 等）。
- 裸顶层段落（如「本术未给应期刻度」）收进 `.art-no-forecast` 提示条；`.extra-sec` 补齐档案样式。
- 卷目新增 20 术专属印记（术前一字朱印 + 术名），同类通用块也带术法身份标识。

### 新增 · 防漂移与未来块覆盖
- 顶层块登记表 `_DESIGN_EXACT/_DESIGN_PREFIXES`：未登记的新块自动套 `.art-fallback` 并标 `data-art="fallback"`，
  审计 `audit()` 新增 `leaks / uncovered_blocks / fallback_blocks`，空块、裸块、代码残留任一项即不通过。
- `tests/render_coverage_test.py` 扩展：20 术全量审计 + 零代码残留 + 卷目印记 + 全块型压力底稿 +
  章节编号整体漂移（专属编号全失配仍通过）+ 通用块库样式齐全检查。
- 保留 `report_atlas.apply` 对任意输入执行 Art 层，继续兜底未来底稿结构变化。

## [1.1.0] - 2026-12-15

### 新增 · 报告通用设计层（Art Layer）
- 新增 `爻狐涂知/scripts/libs/util/report_art.py`：在 20 术专属图鉴之后补一层通用语义设计——
  裸列表按语义改写为 `art-ledger`（条文卷宗）/ `art-ledger--tiers`（层次精讲，上界·下界·评分标签）/
  `art-ledger--conditions`（条件判读）/ `at-cert`（确定性标注，确定·不确定·矛盾分组）/
  `at-actions`（趋吉避凶双栏）/ `art-compare`（多说并列）/ `art-counter`（朱砂逆证批注）/
  `art-callout`（单条提示）；裸表统一包装为 `art-matrix-wrap + table.art-table`。
- 新增「卷目」`art-toc`：封面后自动生成本报告各章目录（纯锚点、无脚本），长报告可点按跳转。
- 新增覆盖审计 `report_art.audit()` 与命令行 `python scripts/libs/util/report_art.py --audit <报告.html>`：
  检查裸列表、裸表、Art 组件数与样式注入状态。

### 变更 · 渲染覆盖与防漂移
- `report_atlas.apply()` 不再因「无表格」提前返回：无表报告也会注入 Art 样式并执行语义增强；
  Art CSS 随 atlas 统一注入，沿用品牌五色、细线档案版式与既有 `at-*` 组件。
- 补齐 `md-quote` / `zwi-group` / `bz-fact-v` / `tw-wrap` 等既有结构缺省样式。
- `blocks_after()` 在章节标题缺失时返回占位节点、`replace()` 对占位节点安全 no-op：
  紫微专属图鉴不再因单个章节编号漂移而整段中断，其余章节继续重排。
- 新增 `tests/render_coverage_test.py`：20 术渲染 + Art 审计 + 专属签名 + 卷目锚点 + 漂移兜底全链路回归。

### 修复
- 20 份厚解读样张实测：原 17 术裸露的 74 个 `<ul>` 列表全部收进语义组件；
  全部报告 0 裸列表、0 裸表、0 降级告警，专属图鉴签名 20/20 保留。

## [1.0.1] - 2026-12-15

### 修复
- 核心依赖补齐 `beautifulsoup4>=4.12,<5`（`requirements.txt` / `pyproject.toml` 的 dependencies 与 all extras）：
  此前未声明 bs4，缺包环境运行 `report_atlas.apply()` 会静默降级为「只注入样式、不做 DOM 重排」，
  表现为报告 CSS 是新的、但大六壬天地盘/四课/三传仍显示为通用兜底表格（无 `lj-plate` / `lj-ke` / `lj-chuan` 专属组件）。
  补齐依赖后，按 docs 写好的底稿经 `cast.py <术法> --report-from … --out …` 即可得到与 `examples/html/` 同款专属图鉴。
- `report_atlas._daliuren` 天地盘谱不再硬编码「日支 · 干寄宫（申）」：改为从 1.3 四课提取本盘日干/日支，
  按十干寄宫表动态标注（如癸亥日 → 干寄宫丑、日支亥），修正非八专日大六壬报告的标注错误。
- 渲染链路静默降级改为显式告警：`report_atlas.apply` 缺 bs4 / 专属重排 / 通用转换异常，以及 `report.pan_diagram` 盘图生成异常，均向 stderr 输出 `[report_atlas]` / `[report]` 告警，便于发现环境缺包或底稿格式漂移。

## [1.0.0] - 2026-12-15

首个正式版本：17 份分术文档、20 份厚解读样板、20 份报告渲染样张定版，技能本体 `爻狐涂知/` 达到可交付标准。

### 新增 · 报告产线（全术唯一出口）
- 一条产线 `util/report.py`（duan-v1 payload → Markdown + 自包含 HTML）+ `report_adapter.py`（厚解读底稿逐段编译）+ `touzi_report.py`（投资专用）；
  `cast.py <术> --report-from <底稿.md> --out <前缀>` 直接出报告，`--out` 全术通用兜底。
- 报告可读块「只加不换」：三句话看懂（highlights）/ 术语小抄（terms）/ 分段推理（segments）；
  盘眼卡、专题结论卡、末章结论总结（综合全文）；各术保留原有盘面、原文、应期、趋避。
- 展示层/校验层分离：渲染前剔除规则编号、`Det/Sto/Und`、脚本命令与文件名行号，证据只留书名；
  底稿的 ①–⑩ 段按 role 归位，原文是数据源不是附录。
- 20 术报告视觉定版：品牌五色与自包含样式、结构化盘图内联、手机端流体缩放（结构不拆、不引 JS）、
  去粗黑线、结论卡/表格分型排版；19 术专属图鉴（六爻卦象题头、梅花居中卦阵、奇门九宫盘、
  金口诀 2×2 四位式盘、测字米字格字卡、天文占黄道星位图）并保留紫微基准；
  末章免责声明与卷末落款合并为单一 `footer`，去掉重复的 `be-note` 说明。

### 新增 · 盘面覆盖与解读层标准
- 盘面覆盖 v4：一张总表（八列）、六通道 × 六程度影响评估、每术盘图标 F 编号、被否分支 2–4 条、五率验收；
  16 术盘面字段组 + 盘面清单骨架产线（`tests/pan_manifest_test.py`）与 16 份 `*_FCFV样例.md`。
- 解读层厚度标准 `docs/解读层标准.md`：原文五步法、白话三段式、分歧并列、多维断事五件套、评级精讲；
  解读层样板集 `examples/厚解读/` 20 份（13,645 行）全部通过 `fcfv --strict`。
- 报告产线接入应期、报告 `--json` 接线与段结构入口。

### 新增 · 命理三术事件级前事反推
- `cast.py qianshi / events`：八字 / 紫微 / 七政三通道独立反推过去流年事件、预测未来事件（不融合为单一结论）；
  原局取象 → 30 条事件规则 → 共振裁决 → 取象细化，规则出处全部可回查典籍段落 ID。

### 新增 · 投资占验
- `cast.py touzi`：指纹起卦 + 六爻/梅花交叉验证 + 风险信号，只出方向/时间窗/风险/适配持有期，不出买卖点与仓位；
  短线五分档（3日/5日/1周/2周/1月/3月）一档一卦、时家五术分工、时间窗矩阵与「投资占卜（白话版）」；
  接入公开行情数据层（akshare 可选，未装自动降级为纯术数推演）；`--register` 后验池自动回填。

### 变更 · 运行产物与语料
- 所有运行产物统一写入工作区 Workplace（`workplace/drafts|report|manifest|cases|bench|data`），不写入技能本体；
  云端以 `YAOHU_WORKPLACE` 指定精确目录。
- 古籍语料以云端仓库 `国学czhengli/txt` 为唯一权威源，稀疏克隆缓存 `~/.cache/yaohu-tuzhi/corpus` 按 `YAOHU_SYNC_TTL` 自动同步；
  不可达时回退本地副本。
- `examples/` 重组为 `厚解读/`（20 份底稿）、`html/`（20 份渲染样张）、`*_FCFV样例.md`（16 份）；样板只读。
- 依赖声明补全（核心 `lunar_python`，其余进 extras）；架构债务 20→7。

### 变更 · 品牌改名（busuan / 卜算 → yaohu-tuzhi / 爻狐涂知）
- 技能名 `busuan` → `yaohu-tuzhi`；技能目录 `卜算/` → `爻狐涂知/`；命令行入口 `busuan` → `yaohu-tuzhi`（模块 `busuan_cli.py` → `yaohu_cli.py`）。
- 环境变量 `BUSUAN_*` → `YAOHU_*`（`CORPUS` / `CACHE` / `REPO` / `REFRESH` / `OFFLINE` / `FTS_DB` / `OUT_DIR` / `MODEL_CMD` / `MEIHUA_SRC`）。
- 缓存目录 `~/.cache/busuan-skill/busuan` → `~/.cache/yaohu-tuzhi/corpus`（去掉双层同名嵌套）。
- schema `$id` 域 `busuan.local` → `yaohu-tuzhi.local`；MCP server 名与安装目标目录同步改名。
- **随本次改名同步**：上游仓库由 `bansheng-dotcom/busuan` 重命名为 `bansheng-dotcom/yaohu-tuzhi`（`YAOHU_REPO` 默认值、SKILL.md 与 CITATION 中的地址同步更新；GitHub 对旧地址保留 301 跳转）。
- **保持不动的外部事实**：工作区路径 `d:/卜算01`、金标冻结 schema 串 `busuan-gold-v1`。

### 修复
- 报告末章 `footer` 免责声明与 `p.be-note` 说明文字重复：合并为单一免责声明 `footer`，卷末只保留 kicker / 标题 / 主标 / 印章落款。
- 厚解读底稿符号（`★⚠◆`）被清理后残留空括号：渲染输出统一去除空 `（）`。
- 梅花卦阵辅卦偏侧：两行辅卦居中；金口诀四位表改 2×2 式盘；测字字卡放大并配米字格。
- 报告字号整体抬升一档（非紫微专属 LUX 层），消除压缩感；紫微基准设计保持不变。

## [0.2.0] - 2026-12-11

### 新增 · 诊断（诊卦）
- `gate/review.py`：`review_structured()` 结构化诊卦（结构必填 → 证据可回查 → 展示层无泄漏），
  新增 `R-RV-08` 拦截对外正文里的规则编号 / Det-Sto-Und / 脚本命令 / 文件名行号。
- `gate/review.py`：`verify_evidence()` 证据链固化，三类证据逐条回查并给回查率。
- `scripts/libs/util/gatewrap.py`：`cast.py` 接入 `--review / --draft / --strict`，输出 `cast-gate-v1` 信封。
- `gate/precheck.py`：`validate()` 盘诊值域校验（11 术 × ≥8 项），字段「在」不等于「对」。

### 新增 · 断卦规则化
- `judge/duanyu_extra.py`：梅花 / 小六壬 / 金口诀 / 太乙 / 择日 / 七政四余 / 风水
  各 10 条规则，共 **70 条**，每条 1 正 1 反；文档 `docs/RULE_SPEC_七术.md`。
- `judge/rules.py`：用神表从 3 术扩到 **11 术**（135 条典籍引用全部可回查）。
- `judge/yingqi.py`：应期规则化（六爻/六壬/奇门/梅花/小六壬/太乙/八字/择日），算不出必须写缘故。
- `judge/xiang.py`：多面取象结构化（每信号 ≥2 面 + 反例条件）。
- `judge/cross.py`：多术互参机器化，吉凶冲突自动降级。
- `judge/adversarial.py`：对抗链扩到六爻 / 奇门 / 大六壬 / 紫微，分歧须给替代解释与反证条件。

### 新增 · 评测与校准
- `cases/outcome.py`：后验闭环——预注册预测 → 回填实际 → 四态裁决 → 转校准。
  两道锁：**预测哈希锁**（篡改预测后回填直接拒绝）、**一次裁决**（不可二次回填）；
  转校准用保守口径（只有「命中」算 hit，部分命中不计，未知排除，多预测需全中）。
- `bench/baseline.py`：MingLi-Bench 无模型基线（fixed-A 20.6% / 众数 30.6% / 随机 25.2%，95% 区间 18.8%–31.9%），
  作为以后跑真实模型的对照锚，明确标注「不代表本技能能力」。
- `tests/outcome_loop_regression.py`：24 项验收（哈希锁 / 一次裁决 / 保守口径 / 样本不足不下结论 / 基线可复现）。
- `cases/outcomes.sim.jsonl`：30 条**模拟**后验记录（每条带 `sim: true`），用于跑通闭环；
  统计输出强制告警「模拟数据不得当作真实成绩」。

### 新增 · 分段推理链（Q2-2）
- `judge/reasoning_chain.py`：把「单条规则命中」升级为分段推演——**12 术全覆盖**，
  每术固定三段（六壬「课体→三传→类神」、紫微「格局→宫位→四化」、梅花「本卦体用→互卦→变卦」、
  六爻「用神→世应→动变」、奇门「值符→值使→三吉门」、小六壬「落宫→快慢→断语」、
  金口诀「贵神→生克→地分」、太乙「主算→客算→落宫」、八字「旺衰→格局→调候」、
  七政四余「命宫→庙旺→格局」、风水「宅命→游年→流年」、择日「建除→黄道→评分」）；
  共 **39 条复合规则**（六壬/紫微/梅花各 4 条，其余各 3 条），跨段条件同时成立，各带正反例。
  缺字段的段标「降级」并写明；未建链的术法如实返回「未建分段推理链」，不冒充。
- `docs/RULE_SPEC_推理链.md`：12 术规则表与验收口径（由代码生成，保持同步）。
- `tests/reasoning_chain_regression.py`：规则数/正反例/分段名/降级/20 例金标真实盘可复现/编号可回查 全过。
- `tests/gold_regression.py` + `cases/_gold/`：20 例金标（12 术）+ 10 对抗 + 10 泄漏，
  题集与 expected **先冻结 sha256 再跑**，跑后不得改题。
- `judge/calibration.py`：置信度校准曲线（样本不足不下结论）+ 案例检索 A/B 可用性基线。
- `bench/mingli_bench.py`：升级为可跑模型的 harness（`--run --provider --cot --astro --shuffle`），
  产出 results / summary / responses 三件套。
- `bench/feedback_stats.py`：按月反馈统计，只告警不改规则。
- `cases/errorlib.py` + `cases/errors.jsonl`：五类错因库，`fixed` 必须挂真实回归。

### 新增 · 分发与工程
- `LICENSE`（MIT）、`install.ps1` / `install.sh`（Windows 绕开 symlink）。
- `.github/workflows/ci.yml`：三系统 × Python 3.11–3.13 跑全部回归。
- `pyproject.toml` + `busuan` 命令行入口；核心依赖仅 `lunar_python`，其余进 extras。
- `scripts/mcp_server.py`：MCP stdio server，8 个工具（起盘 6 + 典籍检索 + 断语质检）。
- `schemas/panfact.schema.json` / `duan.schema.json` + `tests/schema_regression.py` 输出契约。
- `eval/promptfooconfig.yaml`：提示词回归四类用例（路由 / 禁用行为 / 输出契约 / 展示层合规）。
- `scripts/kg_build.py` + `data/kg_seed.jsonl`：知识图谱种子（357 节点 / 477 边，全部带出处）。
- `scripts/libs/util/fts_index.py`：典籍 FTS5 派生索引（424 文件 / 543,288 段落，带 sha256 校验）。
- `scripts/api_server.py`：FastAPI 起盘 API + 极简排盘页。
- `README.en.md`：英文摘要与 quickstart。

### 新增 · 双格式报告（Markdown + 自包含 HTML）
- `util/report.py`：一份 duan-v1 断语 → **同一文档模型**渲染出 `.md` 与 `.html`（含分段推理），
  两版内容不会漂移；HTML 样式内联、无外链无脚本、带打印样式，可离线打开/截图/发人。
- **结构只增不减**：报告固定十段——盘面事实 / **原文依据** / 分段推理 / 断语与依据 / 应期 /
  趋吉避凶 / 白话解读 / 边界 / 今日一小步 / 免责声明；`check_sections()` 硬校验，
  缺任何一段 **拒绝产出**（不写残缺报告）。
- **原文依据段**：evidence 支持 `quote` 字段，报告渲染成「本句 ——《书名》」的 blockquote；
  gate 同时校验该句确实出现在所指行内，**杜撰引文直接判失败**（`review_structured` R-RV-02）。
- 对外降噪内建：渲染前统一剔除规则编号 / Det-Sto-Und / 脚本命令 / `文件:行号`，证据只留书名
  （`火珠林:46` → 《火珠林》）；`report.leakage()` 渲染后复检，非 0 即失败。
- CLI：`python scripts/libs/util/report.py --payload draft.json --method 小六壬 --chain --out report`
  （`--strict` 时先过结构化 gate，不过就拒绝出报告）。
- `--embed-pan`：把盘图内联进 HTML 的「盘面事实」段——已覆盖 **7 术**（梅花/六爻 为 SVG 卦象，
  大六壬/奇门/太乙/紫微/八字 为九宫或表格结构图）；htmlpan 的样式按 `.pan-diagram` 作用域隔离，
  不污染报告自身样式；无盘图的 5 术（小六壬/金口诀/七政四余/风水/择日）如实返回 None 并提示。
- 示例产物：`cases/reports/demo_小六壬.md/.html`、`cases/reports/demo_梅花.md/.html`（含 18 个 SVG 爻线）。
- `tests/report_regression.py`：七段齐全 / HTML 自包含 / 两格式同源 / 0 泄漏 / 书名化 / 12 术可渲染 / strict 拒绝。

### 变更 · gate 默认化与推理链接入输出
- `util/gatewrap.py`：**默认即带 gate**——不带任何参数时，stdout 保持原样（仍可解析盘面 JSON），
  stderr 追加一行 `[gate] id=… status=未终审`；`--no-gate` 才完全透传。模型不加 flag 也看得见「未终审」。
- `scripts/cast.py`：12 术排盘后统一输出**分段推理**块（`judge/reasoning_chain.run`），
  单条规则不再能绕过分段链路（只增不减，不替换任何原有输出）。
- `卜算/README.md`：技能内导航（起盘命令 / 语料定位 / 目录 / 自检 / 边界），不重复许可声明。

### 修复
- `judge/rules.py`：小六壬「留连」吉凶表与 `pan/xiaoliuren.py` 不一致（中 vs 凶），统一为凶。
- 奇门用神出处书名 `《秘笈大全》` → 语料实际书名 `《奇门遁甲秘笈大全》`，证据回查恢复。
- `README.md` / `CLAUDE.md` 死路径 `.claude/skills/卜算` → `卜算`（Windows 下检出为坏链接）。
- `SKILL.md` frontmatter `name: 卜算` → `name: busuan`（官方规范仅允许 a-z0-9-）。

### 变更
- `bench/mingli_bench.py`：`--provider` 前缀 `cmd:` 会被剥掉再执行（原实现把前缀当命令名，返回空）。

## [0.1.0] - 2026-10-07

- 初始版本：12 术起盘引擎、典籍语料接入、案例库、双轨输出、331 项回归。
