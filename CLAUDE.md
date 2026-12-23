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

## 5.6 多术互参现状（2026-12-24 用户定稿，金标样例已删除）

- **多术互参目前没有冻结金标**：原 `examples/html/21_多术互参.html` 已删除，`design-system/blueprints/duoshu.json` 状态退回 `draft`，不得自称达到金标；后续需先完成整链（排盘→多术厚解读→渲染）的代码级设计后再重新定金标。
- **20 术金标制不变**：`design-system/blueprints/*.json` 中 20 术全数 `status=frozen` 并指向对应 `examples/html/` 金标；`report_adapter._gate_structure` 对 20 术缺失 `dedicatedSignatures` 即拒产；金标不是上限而是最低线。
- `tests/cross_gold_regression.py` 只守 20 术金标（蓝图冻结/金标在位/签名齐全/缺签名拒产）；`tests/cross_20arts_regression.py` 守多术互参 20 术兼容。
- 整链已按 P0–P6 落地：契约 `docs/多术互参_cross-thick-v1.md`；单术包 `util/art_bundle.py`（`art-bundle-v1`）；盘面展卷 `util/pan_renderer.py`；统一厚解读严格校验 `util/cross_fcfv.py`（`cross-thick-v1`，`build()` 强制 `assert_strict`，不过不落盘）。**改多术链路必跑 `tests/cross_fcfv_regression.py` + `cross_report_regression.py` + `cross_20arts_regression.py`。**
- 多术金标重立前置条件：先经用户浏览器（仅 TRAE 内置浏览器且须获同意）视觉/打印验收，未获同意前不得自行冻结 `examples/html/21_多术互参.html`。

## 6. 版本号与更新日志（每次更新必做）

- 当前版本为 **v1.17.0**（2026-12-24，见 `爻狐涂知/VERSION`；v1.0.0 为首个正式基线）。以后每次更新技能，**必须同步升版本号并写更新日志**，不得只改代码不改版本。
- 版本号语义（SemVer）：`MAJOR` 不兼容变更 / `MINOR` 新增功能 / `PATCH` 修复与样式微调。
- 版本号同步点（缺一不可）：`pyproject.toml` `version`、`CITATION.cff` `version` + `date-released`、`爻狐涂知/VERSION`、`爻狐涂知/scripts/mcp_server.py` `SERVER_INFO`、`爻狐涂知/scripts/api_server.py` `FastAPI(version=...)`。
- 更新日志写在仓库根 `CHANGELOG.md` 顶部：新版本一节置于最上，含日期与「新增 / 变更 / 修复」分类；已发布版本不删改。
- 更新技能后同步已安装技能目录（`~/.trae-cn/skills/爻狐涂知`）并重新注册。


