# CLAUDE.md — 项目工作纪律

本项目是「爻狐涂知」术数技能工程。以下是**踩坑后固化的硬纪律**，每一条都对应一次真实翻车。改任何东西前先读这几条。

## 1. 先核实，再断言（对应「还没做」误判）

- 声称某文件「存在 / 不存在 / 还没做 / 已废弃 / 已改好」之前，**必须先用 `ls` / `Glob` / `Read` / `Grep` 核实**，再下结论。
- 看到文档里引用了某文件（如 `references/六爻断卦内核.md`），先确认它**真实存在、内容是否齐全**，再判断「要不要做」。不要凭文档里的一行引用就推断「缺这个、得补」。
- **禁止「测试全绿 ⇒ 没问题」的推理**。测试只覆盖它测的东西；没测到的地方（文档路径、引用一致性、语义正确性）不会因为它绿了就自动没问题。

## 2. 多面并列，不锁死（对应射覆两次翻车）

- 一个卦象 / 信号 / 术语往往有**多张脸**（例：兑 = 金属 + 发声 + 缺器 + 口；「缺」= 凹口 + 破损 + 废缺/老旧 + 衰减）。**全部并列列出，禁止抓最显眼的一面就定论。**
- 下结论前，先自问一句：「这个信号还有没有别的面被我漏了？」漏了就先补上再往下推。
- 射覆 / 断卦尤其如此：不押单一候选、不把「最像的那一个」当成唯一答案。

## 3. 改代码必同步文档，改完跑守护（对应死路径翻车）

- 移动 / 重命名 / 删除 `scripts/libs/` 下的文件后，**必须同步更新** `SKILL.md` + `docs/` + `references/` 里的路径引用。
- 改完跑 `python 爻狐涂知/tests/doc_path_test.py`，确认文档路径没漂移。文档路径守护测试是硬 gate，红了就退回修。
- 全绿才算完，但**全绿 ≠ 干净**（回到第 1 条：全绿只说明没测到的地方没暴露，不等于没问题）。

## 4. 复盘红线：答案不是改规则/改库的依据（对应射覆复盘）

- 用户揭晓的结果是**后验事实**，不是改规则、改类象库、改代码的依据。禁止「拿答案回头在盘面/类象库里挑能对上的信号，再反向改 confidence、改断法规则」。
- 改规则的唯一检验标准：**这条规则在「不知道答案时、断卦现场」也能预先判定**。凡是「只有知道答案后才晓得该怎么取」的，不是规则，是反推，禁写。
- 允许回填的，只有「与答案无关的客观类象扩展」（某神某支确有某物类象、此前缺录），不许「按答案把某象 confidence 拉高/拉低」。

## 5. 不确定就说，不装知道

- 拿不准的结论、存在流派分歧的口径、自己没核实的事实，**明说「不确定 / 未核实」**，不假装确定。
- 需要用户拍板的方向分歧（如文档跟代码走 vs 代码退回），列出来让用户选，不闷头自作主张。

## 5.5 紫微报告最低标准（2026-12-16 用户定稿）

- **`examples/html/07_紫微.html` 与 `examples/html/07_紫薇02样例.html` 是以后紫微术法产出的最低标准，产出标准不得低于这两份金标。**
- 最低标准硬指标（由 `tests/render_coverage_test.py` 的「紫微 金标最低标准」断言守护，红灯即不得交付）：
  - 必需专属图鉴/版式：`pn-ziwei` 十二宫环盘、`zw-gloss`、`zw-palaces`、`zw-huaflow`、`zw-flying`、`zw-geju`、`zw-daxian`、`zw-impact`、`zw-scores`、`zw-six`、`zw-skeleton`、`zw-gates`、`zw-actions`、`zw-years`、`zw-retro`、`zw-future`、`zw-board`/`zw-luopan`、`art-diverge`、`bh-summary`、`art-quote` / `art-note-line`。
  - 严禁通用兜底外观：`at-mosaic`、`at-dossiers`、`art-ledger--conditions`、`chart-cols`/`ch-grid`、`art-fallback` 不得出现在正文。
- 新增紫微模块需要重设计为「图」而非「表」时，先跑标准产线 `cast.py ziwei --report-from <底稿> --out <前缀>`，确认 `fcfv --strict` 与 `render_coverage_test` 全绿后再更新金标样例。
- **兜底零容忍（交付门硬拒）**：`report_adapter._gate_structure` 已加入 Art 覆盖审计硬门——出现 `art-fallback` 兜底框、未覆盖顶层块、裸列表、裸表、代码残留即抛 `ReportGateError` 拒绝出报告（不落盘）；紫微报告额外禁止 `at-mosaic` / `at-dossiers` / `art-ledger` / `chart-cols` / `ch-grid` / `art-fallback` 且强制校验核心专属图鉴（`pn-ziwei`、`zw-gloss`、`zw-palaces`、`zw-huaflow`、`zw-flying`、`zw-geju`、`zw-daxian`、`zw-impact`）齐全。

## 5.6 多术互参现状（2026-12-24 v1.23.0 金标冻结，用户授权归档）

- **多术互参金标已冻结（v1.23.0）**：成品 `examples/html/21_多术互参.html`（三术 六爻 × 梅花 × 小六壬《今日运势如何》，1.29MB），厚解读底稿 `examples/厚解读/21_多术互参_厚解读.md`；`design-system/blueprints/duoshu.json` `status=frozen`、`sample/golds` 指向这两份。
- **金标签名门**：`dedicatedSignatures` 只收「任何 2–20 术合并报告都必然出现」的图版（`xh-arts` / `art-cross` / `xh-duikan` / `xh-compare-board` / `xh-fusion-board` / `xh-ruling` / `xh-why` / `xh-yingqi` / `bh-summary`），缺任一即被 `_gate_structure` 拒产；`forbiddenComponents` 含 `art-fallback` / `at-dossiers` / `at-mosaic` / `art-ledger--conditions`。
- **多术互参不进 `gold_minimums` 逐项基线**：合并报告体量随参术数量 2–20 术变化，不能拿 3 术金标计数当 2 术下限；`gold_minimum._frozen_blueprints` 显式跳过 `duoshu`，其下限由签名门 + `_design_coverage_fails` + `render_coverage` 守。
- **20 术金标制不变**：`design-system/blueprints/*.json` 中 20 术全数 `status=frozen` 并指向各自 `examples/html/` 金标；金标不是上限而是最低线。
- `tests/cross_gold_regression.py` 守 20 术金标 + 多术互参 21 金标（冻结/金标在位/底稿在位/签名齐全）；`tests/cross_20arts_regression.py` 守多术互参 20 术兼容。
- 整链已按 P0–P6 落地：契约 `docs/多术互参_cross-thick-v1.md`；单术包 `util/art_bundle.py`（`art-bundle-v1`）；盘面展卷 `util/pan_renderer.py`；统一厚解读严格校验 `util/cross_fcfv.py`（`cross-thick-v1`，`build()` 强制 `assert_strict`，不过不落盘）。**改多术链路必跑 `tests/cross_fcfv_regression.py` + `cross_report_regression.py` + `cross_20arts_regression.py` + `cross_gold_regression.py`。**
- 换多术金标三步：重出成品 → 覆盖 `examples/html/21_多术互参.html` 与 `examples/厚解读/21_多术互参_厚解读.md` → 复核 `duoshu.json` `dedicatedSignatures` 并重跑上述回归。

## 5.7 金标即最低产出标准（2026-12-24 用户定稿，v1.18.0 起为强制硬门）

- **总则**：**每一个术法的产出，对应金标（`examples/html/0X_*.html` + `examples/厚解读/0X_*.md`）就是最低产出标准，不是上限、不是参考**；任何一项低于金标即视为未完成，不得交付。
- **机器基线**：`design-system/gold_minimums.json`（`schema: gold-minimums-v1`，由 `python scripts/build_gold_minimums.py` 从 20 术金标 HTML 自动提取；多金标术取逐项最小值）。每术记录：正文可见字数、`h2-t`/`h3-plate`/`verdict-card`/`art-quote`/`gl-row`/`point`/`source-p`/`step-row`/`pan-card` 计数，以及该术专属前缀类的每一个类及数量（如 `ly-*` / `mh-*` / `xl-*` / `w6-*`）。
- **出报告硬门**：`report_adapter._gate_structure` 末尾调用 `util/gold_minimum.check(html, shufa)`，**上述任一指标低于金标基线即抛 `ReportGateError` 并拒绝落盘**（提示「金标最低产出标准未达」）。因此不许再拿「骨架最小字符画 / 最少段落 / 刚好过五率」交差——那样必然被金标基线门拦下。
- **底稿先拦**：`draft_preflight.py`（10 术）与 `zeri_preflight.py`（择日）在底稿阶段校「行数 / 字数 / 原文五步条数 ≥ 对应金标厚解读底稿」，不够报 `E_GOLD_MIN`。
- **守护测试**：`tests/gold_minimum_gate_test.py`（基线最新性、20 术金标自检、偏薄拒产、底稿拦截）＋ `tests/cross_gold_regression.py`（签名门）。**改动任何金标 HTML 或金标厚解读底稿后，必须重算基线并跑这两个测试，否则红。**
- **写作要求**：动笔前先量金标（底稿行数/字数/原文五步条数、HTML 组件清单与正文体量），按「不低于金标」的厚度与结构写；盘图 1.1 字符画按金标同粒度（五行方位、落点标记、路径行、脚注）；专属模块的触发写法参照金标底稿（如六爻 4.1 矩阵四段、1.4 旺衰七查行名、梅花 `### 风险边界` 结构、小六壬 6.x 对照表与避凶台账形态）。
- **多术互参**：已有金标（`21_多术互参.html`），但**不纳入 `gold_minimums` 逐项基线**（参术数量 2–20 可变，3 术计数不能当 2 术下限），由专属图鉴签名门守住下限；纳入合并的每一份单术报告必须先各自过本门。

## 6. 版本号与更新日志（每次更新必做）

- 当前版本为 **v1.23.2**（2026-12-24，见 `爻狐涂知/VERSION`；v1.0.0 为首个正式基线）。以后每次更新技能，**必须同步升版本号并写更新日志**，不得只改代码不改版本。
- 版本号语义（SemVer）：`MAJOR` 不兼容变更 / `MINOR` 新增功能 / `PATCH` 修复与样式微调。
- 版本号同步点（缺一不可）：`pyproject.toml` `version`、`CITATION.cff` `version` + `date-released`、`爻狐涂知/VERSION`、`爻狐涂知/scripts/mcp_server.py` `SERVER_INFO`、`爻狐涂知/scripts/api_server.py` `FastAPI(version=...)`。
- 更新日志写在仓库根 `CHANGELOG.md` 顶部：新版本一节置于最上，含日期与「新增 / 变更 / 修复」分类；已发布版本不删改。
- 更新技能后同步已安装技能目录（`~/.trae-cn/skills/爻狐涂知`）并重新注册。


