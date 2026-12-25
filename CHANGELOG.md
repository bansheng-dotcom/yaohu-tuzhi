# CHANGELOG

## [1.28.0] - 2026-12-25

### 新增：报告校准状态与置信降级、时家五术缓存提速、风险信号 vs 前向波动实验（预注册 H2）

- **报告「校准状态（必读）」**：
  - 新增快照 `design-system/touzi_calibration_status.json`（离线 181 条：三态 27.6% vs 随机 33.3%、明确涨跌 48.1% vs 随机 50.0%；置信校准证据不足；数据过滤无显著增益；风险波动实验不成立）；
  - `touzi_report.calibration_banner()` 读取快照并写入报告「0.0 校准状态（必读）」与卷首；明确「尚无证据优于随机基线，仅供文化参考；未达 30 条真实向前样本前不对准确率做任何保证」。
- **置信降级展示**：2.1 矩阵与 7.1 断语表头改为「置信（规则·未校准）」；2.1 新增「置信说明」段；2.2 主判窗置信改「规则置信·未校准」；0.0 明示置信标签不代表实际命中率；`touzi_regression` 增断言守护。
- **时家五术缓存提速**：`pan.touzi.cast_shijia` 按「占时（分钟）+ 地分」缓存（`shijia_cache_info / clear_shijia_cache`），批量离线校准跨资产/多窗口复用；181 条 5 资产 × 1w 非重叠回放耗时 **1056.3s → 663.8s（约 1.6×）**，缓存 hits=84 / misses=97 / size=97。
- **实验 C · 风险信号 vs 前向波动（`--experiment risk-volatility`）**：
  - `historical_backtest` 样本新增 `风险信号`（六冲之卦/官鬼发动/兄弟发动/用神月破/用神旬空/应克世）与 `前向波动`（窗口期逐日 |涨跌幅| 平均值，仅用收盘、防未来）；
  - 置换检验 2000 次双侧、种子 42、7 项 Bonferroni 校正；输出每组均值/中位/差值/置换 p/校正 p 与结论；
  - **实跑 181 条结论：不成立**——7 项信号组前向波动均未高于无信号组（六冲 0.0105 vs 0.0123、官鬼 0.0120 vs 0.0121、兄弟 0.0116 vs 0.0124、月破 0.0112 vs 0.0122、旬空 0.0108 vs 0.0124、应克世 0.0125 vs 0.0120、任一风险 0.0117 vs 0.0131），置换 p 0.279～0.915、校正 p 均 1.0；
  - 修复 `permutation_mean_diff_p` 两组样本不等时的归一化错误（第二组均值错除 `na+nb`）；增不等样本组/零差异回归断言并重算；报告落盘 `workplace/report/touzi_calibration_riskvol_5assets_1w_20261225.json/.txt`。
- **真实向前样本**：为 5 个观察标的（600519、000001、518880、BTC、AAPL，1w）同一占时登记 5 条真实向前预测（`O-20261225-01..05`，pending）；`touzi-progress` 已裁决 0 / 待到期 5 / 距 30 条还差 30。
- **文档、版本**：`docs/投资占验.md` 新增 P3 实施记录；`docs/投资占验_校准协议.md` 新增实验 C 预注册；`SKILL.md` 补 `risk-volatility`；版本 1.27.0 → 1.28.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.27.0] - 2026-12-25

### 新增：投资占验校准实验 P2（置信度校准 + 数据过滤 A/B）与预注册协议

- **预注册协议文档**：新增 `docs/投资占验_校准协议.md`（模板 + P2 两条实验假设/判定/处理规则/纪律清单）。
- **`touzi-calibrate --experiment confidence,data-filter`**（`calibration.py` 新增，只测不改方向规则）：
  - **实验 A · 置信度校准**：Cochran-Armitage 趋势检验 + 高低组 Fisher 精确检验（纯标准库）；样本外只在测试集判定（无切分标「探索性」）；每组明确样本 <5 → 证据不足；不严格单调 → 不成立；单调且趋势 p<0.05 + Fisher p<0.05 → 成立（显著）；输出各组命中率/CI、Brier/ECE、建议（不足/不成立时展示层标「规则置信（未校准）」或合并等级，禁止宣传高置信=更准）。`CONF_PROB` 映射固定不回调。
  - **实验 B · 数据过滤 A/B**：预注册规则 B1——术数三态方向与「短周期趋势」冲突时，三态转震荡、明确方向跟随短周期趋势；配对 McNemar 精确检验；样本 <30 / 冲突 0 / 缺趋势字段 → 证据不足；B 显著改善时结论注明「归因行情过滤层，非术数准确率提升」，否则「无显著增益（不启用）」。
  - `historical_backtest` 样本新增 `短周期趋势` 字段（`backtest._short_trend`：只用 T-1 及更早收盘，T-1 收盘>MA5>MA10 → 偏涨、反向 → 偏跌、否则震荡；防未来函数）；`touzi-backtest` 原有字段/行为不变。
  - 修复 `parse_asset_specs` 传逗号字符串被按字符遍历的问题（`--assets "600519:a,518880:etf"`）。
  - 文本报告新增「实验 · 置信度校准」「实验 · 数据过滤 A/B」两节。
- **测试**：新增 `tests/touzi_p2_experiments_regression.py`（42/42，全 mock）覆盖 Fisher / Cochran-Armitage / McNemar、置信度成立/不成立/证据不足/样本外判定、数据过滤有增量（归因行情过滤层）/无冲突/缺趋势/小样本、`_short_trend` 无未来函数、`--experiment` 接入与未知实验告警、parse_asset_specs 字符串；纳入 `tests/run_all.py` CI 组与 `.github/workflows/ci.yml`。
- **实测 smoke（600519 1w 14 条，非重叠）**：三态 64.3%（CI 38.8%~83.7%，p=0.0209）、明确 50.0%、Brier 0.268/ECE 0.154；置信度实验测试集 4 条 → 证据不足；数据过滤冲突 3 条、样本 <30 → 证据不足；均按预期提示「样本不足 30 条：准确率未知，仅供文化参考」。
- **文档与版本**：`docs/投资占验.md` 新增「P2 实施记录」；升级方案「实施状态」更新 P2 已完成；`SKILL.md` 校准评估命令补 `--experiment` 与协议文件；版本 1.26.0 → 1.27.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.26.0] - 2026-12-25

### 新增：投资占验向前样本日常流程 P1（`touzi-progress` / `touzi-check` 进度 / forward 校准接入）

- **新增命令 `cast.py touzi-progress [--json]`**（`scripts/libs/data/calibration.py::forward_progress / format_progress`，schema `touzi-progress-v1`）：
  - 真实池汇总：已裁决 / 可判 / 待到期 / 排除模拟（`sim=true` 不计入真实证据），按窗口 / 按资产分布；
  - 目标差距：最低 30 条、建议 100 条，各还差多少；状态分档（无样本 / <30 准确率未知 / 30–99 统计仍不稳定 / ≥100 可做样本外校准）；
  - 待到期明细：登记日、窗口天数、已过约交易日、剩余约交易日（A股/ETF/黄金按工作日、加密按自然日；明确标注为估算，以 `touzi-check` 实际回填为准）；
  - 数据体检：A/ETF 盘后登记（≥15:00，基期取当日收盘，仅标注不改口径）、缺 `timing.明确方向` 的旧记录条数（不反推）、已排除模拟条数；附「下一步」提示。
- **`touzi-check`**：回填后自动打印一行向前样本进度（已裁决 / 待到期 / 距 30 条差多少 / 状态与警告），只读附加，不影响回填结果。
- **`touzi-calibrate --source forward`**：报告新增 `进度` 字段，文本版顶部打印「向前样本进度」。
- **`load_forward_samples`**：新增 `注册时点 / 盘后登记 / 窗口天数` 字段与 `missing_clear / after_close` 统计；旧记录兼容。
- **未改**：方向规则、报告渲染与 `touzi-backtest` 行为不变。
- **测试**：新增 `tests/touzi_forward_flow_regression.py`（34/34，全 mock）覆盖登记写入明确方向/降级、`auto_check` 回填→向前解析、`forward_progress` 空池/混合池/30·100 门槛/待到期估算/数据体检、进度接入 forward 报告；纳入 `tests/run_all.py` CI 组与 `.github/workflows/ci.yml`。
- **文档**：`docs/投资占验.md` 新增「P1 实施记录」；升级方案「实施状态」更新 P1 已完成；`SKILL.md` 子命令 36 → 37 条并补 `touzi-progress` 与日常流程。
- **版本**：1.25.0 → 1.26.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.25.0] - 2026-12-25

### 新增：投资占验校准评估 P0 —— `cast.py touzi-calibrate`

- **新增模块**：`scripts/libs/data/calibration.py`（纯标准库，复用 `backtest.historical_backtest` 与 `outcome`）：
  - 统计工具：`wilson_ci(k,n)`（Wilson 95% CI）、`binom_p_two_sided(k,n,p0)`（精确二项检验双侧 p 值）、`_brier_ece`（预注册置信映射 高 0.65 / 中 0.55 / 低 0.45 / 已降级 0.40 / 未知 0.50，不按结果反调）。
  - 样本采集：`collect_offline_samples`（多标的×多窗口，默认 `non_overlap=True`：同标的同窗口步长 ≥ 该窗口交易日数）；`load_forward_samples`（读 `outcomes.jsonl`，排除 `sim=true`，区分 pending/已裁决，旧记录缺「明确方向」时 `明确命中=None`）。
  - 分桶：`confidence / degraded / window / asset / market / regime`；切分：`split_samples('holdout:0.3' | 'walk-forward:3')`；汇总 `summarize_calibration` 输出 `schema=touzi-calibration-v1`（总体 + 分桶 + 校准 + 切分 + 警告 + 样本），`format_calibration` 输出可读表；`--source all` 输出 `touzi-calibration-bundle-v1`（offline / forward 分栏，不合并）。
  - 告警：样本 =0、<30 条（「准确率未知，仅供文化参考」）、30–99 条（统计仍不稳定）；forward 空池提示尚未登记。
- **新增命令**：`cast.py touzi-calibrate`（`--source offline|forward|all`、`--assets code:market,...`、`--market`、`--windows`、`--start/--end/--step/--hour`、默认非重叠 / `--allow-overlap`、`--bucket`、`--split holdout:0.3|walk-forward:3`、`--protocol-id`、`--json`）。
- **向前登记增强**：`backtest.register_prediction` 写入 `timing.明确方向` 与 `timing.降级`（`--multi` 逐档传降级标记），供 forward 校准解析；旧记录兼容。
- **未改**：`judge/touzi.py` 方向/权重/降级规则零改动；`touzi-backtest` 输出与行为不变。
- **测试**：新增 `tests/touzi_calibration_v2_regression.py`（46/46，全 mock）覆盖 Wilson CI、二项检验、Brier/ECE、分桶、holdout / walk-forward、非重叠步长、向前样本解析（排除 sim / pending）、空池告警与 JSON 序列化；已纳入 `tests/run_all.py` CI 组与 `.github/workflows/ci.yml`。
- **文档**：`docs/投资占验.md` 新增「P0 实施记录」；`docs/投资占验_准确率与置信度升级方案.md` 增「实施状态」（P0 已完成、P1/P2 待做）；`SKILL.md` 子命令总览 35 → 36 条并补 `touzi-calibrate`。
- **版本**：1.24.2 → 1.25.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.24.2] - 2026-12-25

### 新增：投资占验「准确率与置信度升级方案」文档（规划）

- **新增文档**：`爻狐涂知/docs/投资占验_准确率与置信度升级方案.md`（v1.0）——把「如何提高置信度与准确率」落成可执行计划：
  - 现状基线与结论：离线回放 5 标的 × 27 = 135 条，三态 33.3%（随机 33.3%）、有效 44.4%、明确涨跌 52.6%（随机 50%）、多数类基线 44.4%～66.7%；实盘向前后验 0 条；置信度标签未经校准；
  - 设计红线：预注册、训练/验证/测试分离、offline 与 forward 分栏、不按回测反向调方向规则、不显著不宣称提升、<30 条强制告警、边界与免责不变；
  - 分阶段：P0 评估骨架（新增 `touzi-calibrate`：非重叠采样 / 分桶 / Wilson CI 与二项检验 / Brier·ECE / holdout·walk-forward / JSON schema）；P1 向前后验闭环（`--register` + `touzi-check` 规范化，`--source forward` 统计）；P2 置信度校准与数据过滤对照实验（只测不改方向规则）；
  - 附预注册协议模板（YAML）与现有可复现基线命令。
- **同步**：`docs/投资占验.md` 末尾追加方案链接与摘要；未改动任何方向规则、行情层或报告渲染代码。
- **验证**：`tests/doc_path_test.py` 通过（0 死引用）。
- **版本**：1.24.1 → 1.24.2（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.24.1] - 2026-12-25

### 修复：投资占验「五档时间窗矩阵」只显示五档方向、不显示明确涨跌

- **问题**：`examples/html/12_投资占验.html` 金标里的 `.tz-windows` 时间窗矩阵卡片（用户浏览器框选处）逐档只显示「震荡 / 震荡偏强」这类五档方向，没有显示本次新增的「看涨 / 看跌」明确方向；且主判行六爻/梅花格出现 `<b><b>` 嵌套加粗。
- **根因**：`util/touzi_report.draft_markdown` 的 2.1 矩阵表仍只写入旧 `方向` 字段，明确方向只出现在卷首与 2.2/3.x/7.1；`report_atlas._touzi` 的 2.1 转换器读取 `方向` 后原样输出，并对主判行整格加粗未做去重。
- **修复**：
  - 2.1 矩阵表头改为「方向（明确·五档）」，每档值改为 `明确涨跌·五档方向`（如 `看跌·震荡`、`看涨·震荡偏强`）；矩阵卡 `.tz-win-dir` 直接显示并按其显式方向着青玉/朱砂色。
  - 主判行只加粗档位名（保留主判标识），不再整行加粗；`report_atlas._touzi` 对六爻/梅花格先去除 `<b>` 标签再做外层加粗，杜绝 `<b><b>` 嵌套。
  - `util/touzi_report.build_payload._matrix` 同步输出 `明确涨跌·方向`，保持两套装配口径一致。
- **测试**：`tests/touzi_regression.py` 新增 2 条断言（五档矩阵每档都带 `看涨/看跌·`、矩阵卡无嵌套加粗），重新实跑生成 `workplace/report/touzi_518880_20261225.{md,html}` 并过金标门。
- **版本**：1.24.0 → 1.24.1（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.24.0] - 2026-12-24

### 投资占验：明确涨跌 + 自动报告达金标 + 离线历史校准 + 加密/美股数据源

- **新增：卦象明确「看涨 / 看跌」**
  - `judge/touzi.py` 新增 `clear_verdict(score, liu_score=None, mei_dir=None)`：综合分正→看涨、负→看跌，平局先看梅花方向、再看六爻评分破平；单窗 `judge()` 加 `明确方向`，多窗 `judge_multi()` 逐档加 `明确方向` 并在顶层给 `明确方向` / `明确结论`。
  - `summary` / `summary_multi` / `pan_fact` / `pan_fact_multi` 同步输出明确涨跌；报告卷首、2.2 定案、逐窗解读、7.1 方向断语、11.2 问事解读、11.3 一句话总结均写明「明确看涨/看跌」，并在末尾保留「仅供参考，不构成投资建议」声明。
  - 边界不变：仍不出买卖点、目标价、涨跌幅预测、仓位、收益金额、杠杆建议。
- **修复：`--multi --out` 自动报告路径达金标（`touzi_regression` 69/69 全绿）**
  - 重写 `util/touzi_report.draft_markdown`：14 段骨架 + 盘图 + 五档矩阵 + 逐窗六件套 + 8 篇原文正文（每篇五步，共 9 处引文 / 49 条逐句白话）+ 1.5/1.6/1.7 自检与引用落实 + 3.6/3.7 失败条件与五档读法 + 5.13 引文说明 + 11.1 术语表 14 条 + 11.4 读者自查 + 附一至附六五件套；F 总表扩到 29 项（决定 12 / 修正 9 / 刻度 6 / 取象 2，主/次两个影响谱各 ≥13/15 项）。
  - 正文体量稳定 ≥2.15 万字，九大指标（art_quote / gl_row / h2 / h3 / point / source_p / verdict_card / pan_card / body_chars）与 260+ 专属类对齐 `examples/html/12_投资占验.html` 金标；A 股 / 黄金 / ETF / 海外 / 加密 7 组场景实测过门。
  - `util/gold_minimum.py` 新增 `DYNAMIC_CLASS_PATTERNS`：投资占验的 `tz-cf-high/mid/low`、`tzv-bar--broken`、`tzv-hrow--*` 属卦象/置信状态色（数量随盘面数据变化），不作固定下限；其余结构与内容指标仍逐项 ≥ 金标，并重算 `design-system/gold_minimums.json`。
  - `util/report_art.audit_leaks/audit` 支持 `allow_latin`（投资占验自动放行英文字母残留，使 BTC / AAPL 等合法标的名可通过；其余术法照旧拦截）。
- **新增：投资离线历史校准 `cast.py touzi-backtest`**
  - `data/backtest.py` 新增 `historical_backtest` / `summarize_samples` / `format_historical`：在历史交易日用确定性指纹回放起卦（不注入行情），对照窗口期真实涨跌给出三态命中率、有效命中率（部分命中折半）、明确涨跌二元命中率、分窗与总体统计，并给三态随机基线 1/3、多数类基线与明确涨跌随机基线 50%；样本不足 30 条明确提示「准确率未知，仅供文化参考」。
  - 命令：`python scripts/cast.py touzi-backtest <标的> [--market ...] [--windows 3d,1w,1m] [--start/--end/--step/--hour] [--json]`；仅作离线校准，不替代 `--register` + `touzi-check` 向前登记后验。
- **新增：加密资产与海外市场数据源**
  - `data/sources.py` 新增 `fetch_crypto`（Binance 公共 K 线，`data-api.binance.vision` / `api.binance.com` 双域名，`normalize_crypto_symbol` 支持 BTC / 比特币 / BTC-USDT / BTCUSDT）与 `fetch_overseas`（新浪美股日线主源、东财美股备源）；`ROUTER` 接入 `crypto` / `overseas`，失败仍统一降级为纯术数推演。
  - 实测：`BTC`（crypto，binance，90 根）与 `AAPL`（overseas，sina-us，62 根）拉取成功，`--with-data` 交叉验证链路可用。
- **测试**
  - `tests/touzi_regression.py` 增补 6 条明确涨跌断言（多窗/单窗/摘要/破平）→ 69/69。
  - 新增 `tests/touzi_calibration_regression.py`（29/29，全程 mock 行情）覆盖三态归一、明确命中、汇总、历史回放、JSON 与无行情降级。
  - `tests/data_market_regression.py` 更新市场路由断言（crypto/overseas 已接入、未知市场仍返回不可用）→ 26/26。
  - `tests/gold_minimum_gate_test.py` 全绿（基线重算后无漂移）。
- **文档与版本**
  - `docs/投资占验.md` 新增「明确涨跌」「离线历史校准」「加密/海外数据源」「自动报告对齐金标与动态色签」章节；`SKILL.md` 同步市场范围、`touzi-backtest` 命令与明确涨跌说明；`README.md` 版本行同步。
  - 版本：1.23.2 → 1.24.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.23.2] - 2026-12-24

### 梅花五卦盘卦名展示全名 + 字体排版重做
- **问题**：梅花报告 1.1 五卦盘（`.mh-pan .g5-hero`）的卦名取自底稿 1.1 字符画里的简称（比 / 剥 / 坎 / 大有 / 师），与同报告 1.2 五卦全字段表、1.5 总表里的全名（水地比 / 山地剥 / 坎为水 / 火天大有 / 地水师）不一致，读者看图只见到单字，卦名信息被截断。
- **修复**：`report_pans.pan_gua5` 新增 `_hex_full_name()`——由「上卦·下卦」经 `libs/gua.py::GUA64` 反查六十四卦全名再写入 `.g5-hero`（坎上坤下 → 水地比），缺上下卦时退回原简称；4 字卦名（如 火天大有）追加 `len4` 类走小一号字号。
- **排版**：新增 `atlas_ext/meihua.py::CSS_V8`（梅花最后注入，压过 `MEIHUA_REDESIGN_CSS_V2` 的 22pt）——3 字 16pt / 4 字 13.5pt，衬线加粗、字距 .08em / .02em、行高 1.2、`white-space:nowrap` 居中、五行色不变；格内间距与上下卦行距收紧；窄屏 13pt / 11pt。`report.py` 基础 `.pn-gua5 .g5-hero` 同步加粗与 nowrap，避免多术互参展卷等非 `mh-pan` 场景折行。
- **金标重出**：`examples/html/02_梅花.html` 按标准产线 `cast.py meihua --report-from examples/厚解读/02_梅花_厚解读.md` 重出（`fcfv --strict` + 形制门 + `design_system`/`report_art` 审计全过），重算 `design-system/gold_minimums.json`（梅花正文 22,742 字、专属类 74）。
- **文档同步**：`docs/报告视觉设计规范.md` 升 v1.93（v1.93 修订 + §7.5.5 五卦盘图行）、`docs/报告视觉设计规范.html` §6.13 同步；`docs/templates/梅花_厚解读_模板.md` 1.1 盘图由通用占位框换成真实五卦并列字符画（含全名）+ 1.2 `卦` 列一律写全名的说明；`docs/梅花易数.md` 底稿契约 1.1 条同步。
- **回归**：`gold_minimum_gate_test` 11/0、`cross_gold_regression` 66/0、`render_coverage_test` 全过、`pan_manifest_test` 通过。
- **版本**：1.23.1 → 1.23.2（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.23.1] - 2026-12-24

### 修复：py-iztro 版本约束指向不存在的版本，导致一键安装必失败
- **根因**：`爻狐涂知/requirements.txt` 与 `pyproject.toml`（`ziwei` / `all` 两处 extra）写的是 `py-iztro>=0.9,<1`，而 PyPI 上 py-iztro 最高只有 `0.1.5`（本机已装副本 `importlib.metadata` 证实为 `0.1.5`，依赖写死 `pydantic==2.10.6` / `pythonmonkey==1.1.0`）。该约束由 `9b1c6fe0` 从无约束 `py-iztro` 收紧时引入，结果 `pip install -r requirements.txt` 与 `pip install -e ".[all]"` 在依赖解析阶段直接报 `No matching distribution found`，CI 的 3.11/3.12/3.13 × 三系统共 9 个矩阵任务、以及云端全新环境安装全部卡在这一步；技能内紫微运限则一直降级为「py-iztro 未安装」。
- **修复**：三处统一改为 `py-iztro>=0.1.5,<1`（真实存在的版本区间）。
- **连带修复（pyproject.toml 带 UTF-8 BOM）**：`pyproject.toml` 首字节是 `EF BB BF`，`tomllib` 在解析第 1 行即抛 `TOMLDecodeError: Invalid statement (at line 1, column 1)`，导致 `requirements.txt` 头部写明的另一条安装路径 `pip install -e ".[all]"` 必失败（实测 `pip wheel . --no-deps` 同样报错）。已去除 BOM，去除后 `pip wheel .` 成功产出 `yaohu_tuzhi-1.23.1-py3-none-any.whl`。
- **补充说明**：py-iztro 0.1.5 把依赖 pin 在 `pydantic==2.10.6` / `pythonmonkey==1.1.0`，这两个版本无 Python 3.14 wheel，故 Python 3.14 下无法直接 `pip install -r`；`requirements.txt` 内补注释给出 3.14 的绕过安装命令（先装 `pythonmonkey>=1.3` / `pydantic>=2.13`，再 `pip install --no-deps py-iztro==0.1.5`）。Python 3.11–3.13 直接安装即可（仓库 `.python-version` 为 3.13）。
- **版本**：1.23.0 → 1.23.1（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.23.0] - 2026-12-24

### 多术互参金标归档（21_多术互参）+ 蓝图冻结
- **新增金标两件**：`examples/html/21_多术互参.html`（1.29MB，三术 六爻 × 梅花 × 小六壬《今日运势如何》，7 个带副标 H2 / 3 卷展卷 / 0 裸表）与 `examples/厚解读/21_多术互参_厚解读.md`（23.5KB）；由 `多术互参_骨架v2_今日运势.html` 与同名厚解读底稿归档而来。
- **蓝图冻结**：`design-system/blueprints/duoshu.json` `status: draft → frozen`，`sample` 指向 21 底稿、`golds=[examples/html/21_多术互参.html]`；`dedicatedSignatures` 收窄为「任何 2–20 术合并报告都必然出现」的 9 项图版（`xh-arts` / `art-cross` / `xh-duikan` / `xh-compare-board` / `xh-fusion-board` / `xh-ruling` / `xh-why` / `xh-yingqi` / `bh-summary`，移除 `xh-pan-scope`，因 `.md` 输入无原盘可嵌）；`requiredClasses` 补 `xh-duikan` / `xh-ruling` / `xh-why` / `xh-yingqi` / `xh-role` / `xh-ab-hub`；`forbiddenComponents` 补 `at-dossiers` / `at-mosaic` / `art-ledger--conditions`。
- **不进逐项金标基线**：`util/gold_minimum._frozen_blueprints` 显式跳过 `duoshu`——合并报告体量随参术数量 2–20 术变化，不能拿 3 术金标计数当 2 术下限；`gold_minimums.json` 保持 20 术基线不变，多术下限由签名门 + `_design_coverage_fails` + `render_coverage` 守。
- **回归更新**：`tests/cross_gold_regression.py` 的 duoshu 分支改为校验「蓝图冻结 / 金标在位 / 金标底稿在位 / 金标签名齐全」（不再断言 draft/无金标）；其余 20 术断言与 `gold_minimum_gate_test`（基线覆盖 20 术、无漂移）不变。
- **文档同步**：`CLAUDE.md` §5.6 / §5.7、`SKILL.md` 零·第 9 条、`docs/多术互参.md`「金标（v1.23.0 冻结）」节与测试清单、`docs/多术互参_cross-thick-v1.md` 回归表、`docs/报告视觉设计规范.md` 升至 v1.92（金标清单 + v1.92 修订）、`docs/templates/多术互参_厚解读_模板.md` 同步到合参骨架 v2 · v1.23.0（各节补 HTML 图版说明：1.3 分工牌/口径签、盘卷三件套 + 两段样式、4.1 对勘谱、4.2 横列/术卡自适应、4.3 裁定账、4.4 论证账、4.5 一维一行裁决账、5.1 应期刻度谱、5.2/5.3 行动图版、宜忌去 markdown 表格；附节改写为金标已冻结与 9 项签名门）；`cross_report._first_clause` 按标点回退不硬切词；`duoshu._convert_roles` 单条附注按内容给签（口径 / 命理 / 提示）。
- **版本**：1.22.0 → 1.23.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.22.0] - 2026-12-24

### 多术互参：行动盘 / 五维裁决账 / 对勘谱重做 + 宜忌条目去 markdown 表格泄漏
- **根因修复（宜忌条目被 markdown 表格污染）**：单术底稿的趋吉避凶常写成 markdown 表，`util/cross_facts.py::_extract_yiji` 曾把表头 / 对齐行 / 竖线行当条目（如 `| 优先 | 动作 | 为什么这么排 |`、`|---|---|---|`），合并后泄漏到 5.2/5.3 行动卡、4.1 对勘格与 `point` 段。新增 `_md_table_item` / `clean_yiji_item`：表格行按单元格转成「动作 —— 依据」，表头 / 对齐行丢弃、`**` 粗体去掉；`_extract_yiji` 处理表格行并把上限放宽到 6 条（梅花 宜 2→5 条）；`cross_report.parse_source` 对旧单术报告 meta 里的同款污染条目一并清洗。
- **宜忌标题 / 正文去重与不截断**：`cross_report` 新增 `_item_head` / `_split_action_item`（分隔符需 ≥4 字才切，保留「借力：请同事…」这类完整动作名）；5.2/5.3 不再「**六爻 · **动作****：**动作**：…」嵌套粗体；4.1 对勘格改用动作标题头 + `_first_clause` 标点回退不硬切词（方向 66 字、时机 44 字）。
- **5.2 趋吉 / 5.3 避凶（`xh-aboard`）重做**：`art-board` 改为「卷首章 + 行动卡网格」——左栏 `xh-ab-hub`（实心「趋 / 避」方章 + 图版名 + 条数说明，趋青玉 / 避朱砂），右栏 `artb-tile`（编号 + `xh-ab-art` 术签 + 衬线动作题 + 依据正文），按案色顶线、墨线发丝分隔；旧「六爻 ·」空题与重复正文消失。
- **4.5 五维裁决（`xh-vd`）重做**：由五张薄卡改为「一维一行」裁决账——左栏 `xh-vd-side`（两位编号 + 维度名 + 状态印，左色条按一致青玉 / 差异朱砂 / 其余狐橙），右栏 `xh-vd-body` 逐条 `xh-vd-item`（方形标 + 发丝线）；`fuse_dimensions` 的宜忌 / 风险明细补首条动作与先防项，不再只有「宜4条 / 忌4条」计数。
- **4.1 对勘谱（`xh-duikan`）重做**：≤4 术改「对勘矩阵」`xh-dk-matrix`（首行各术列头 + 首列五维与对勘结论）；≥5 术仍走一维一账的格阵；修掉转换器把整块错替换成只剩 `xh-cap` 的丢内容缺陷（`_new` 首元素陷阱）。
- **交付门补强**：`_design_coverage_fails` 追加「关键小节必须落到专属图版」——对勘总表 / 维度信号对照 / 分歧裁定 / 融合三态 / 各术应期任一缺失对应 `xh-duikan` / `xh-compare-board` / `xh-ruling` / `xh-fusion-board` / `xh-yingqi` 即拒绝落盘。
- **回归更新**：`cross_report_regression` 93→98 项（新增 `xh-ab-hub` / `xh-ab-art` / `xh-vd-side` / `xh-vd-item`、正文不泄漏 markdown 表格语法断言）全绿；`cross_fcfv_regression` 27/0、`cross_20arts_regression` 119/0、`doc_path_test` 1/0、`cross_gold_regression` 64/0、`gold_minimum_gate_test` 11/0 全过。
- **实机验证**：三术（六爻 / 梅花 / 小六壬）单术报告经 `cast.py <术> --report-from` 重出（meta 宜 5 条），合并报告重新生成：4.1 走对勘矩阵、4.5 五维裁决账 5 行 14 条明细、5.2/5.3 各 6 张行动卡（术签 / 动作 / 依据齐全），正文 0 markdown 残留；六术组合（含大六壬 / 奇门 / 八字）复跑仍走 `xh-sa-grid` 术卡，门禁全绿。
- **文档同步**：`docs/多术互参.md`、`docs/多术互参_cross-thick-v1.md`。
- **版本**：1.21.0 → 1.22.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.21.0] - 2026-12-24

### 多术互参：盘面展卷去灰带 + 把「表」全部重绘成「图」（2–20 术通用）
- **盘卷去灰带**：`pan_renderer.render_scope_html` 新增 `head=` 参数，展卷容器内只补「`xh-pan-head` 盘卷题头（盘序 / 术名 / 角色 / 盘型，取自 `PAN_META`）＋ `xh-pan-hint` 读图一句话（`PAN_META` 的读法侧）」，仍不夹带盘眼摘要与断语；`inject_panels` 追加 `<style id="xh-layout-css">`（`atlas_ext/duoshu.py::PAN_LAYOUT_CSS`），**必须晚于 `xh-embed-css` 注入**，选择器带 `.page` + `[data-src]`（类级权重 5–7）压过各术源稿里 `figure.pan-card` / 图鉴块带 `!important` 的边距与底色：盘卷单框单线，内部各块 margin 归零、透明底、以一道发丝线分隔。
- **表→图重绘（互参专属图版）**：`atlas_ext/duoshu.py` 新增五个转换器——1.3 分工台账 → `xh-role` 分工牌（分工卡：序/术名/角色/主句/锚点/原文引）＋ 单条口径改 `xh-caliber` 口径提示；4.1 对勘总表 → `xh-duikan` 对勘谱（一维一行，左维度色条 + 右各术格 + 末格对勘结论）；4.3 分歧裁定 → `xh-ruling` 裁定账（表象/归因/裁定三行，归因打标签）；4.4 论证 → `xh-why` 论证账（逐条过闸门，末条为结论）；5.1 应期 → `xh-yingqi` 观察刻度谱（一术一刻度）。均按语义着色（吉青玉 / 凶朱砂 / 其余狐橙）。
- **4.2 异同对照按术数自适应**：`cross_report.build_boards_html` 对 2–4 术仍用横列对照格 `xh-cmp`；**≥5 术自动改「一术一卡」`xh-sa-grid/.xh-sa`**（卡内纵列同一批维度），不写死 3 列、不为任何术做专属 hack。
- **章题 / 小节题**：沿用 20 术同族牌式（朱印 + 大号章序 + 衬线题 + 副标），只统一章间留白、首章上留白、章题到首个小节的间距；缺副标的章由 `cross_report._decorate_heads` 按章名补固定导读（与参术数量、术种无关），不新增口径；3.4 小节原有副标保留。
- **交付门硬化**：`gate_cross_html` 追加 `_design_coverage_fails`——展卷之外正文出现 `at-dossiers` / `at-mosaic` / `art-ledger--conditions` / `art-fallback` 或未转图的 `<table>` 即拒绝落盘。
- **回归更新**：`cross_report_regression` 83→93 项（新增 `.xh-role/.xh-caliber/.xh-duikan/.xh-ruling/.xh-why/.xh-yingqi`、无裸表、副标齐全、`xh-embed-css` 早于 `xh-layout-css`、展卷题头/读图注脚断言）全绿；`cross_fcfv_regression` 27/0、`cross_20arts_regression` 119/0、`doc_path_test` 1/0、`cross_gold_regression` 64/0、`gold_minimum_gate_test` 11/0、`render_coverage_test` 全过。
- **实机验证**：三术样例（六爻/梅花/小六壬）重出 `workplace/report/多术互参_骨架v2_今日运势.html`（7 个 H2、3 卷展卷、0 裸表 / 0 at-dossiers）；六术组合（六爻/梅花/小六壬/大六壬/奇门/八字）走 `xh-sa-grid` 一术一卡，门禁全绿。
- **文档同步**：`docs/多术互参.md`（七章结构表组件列、表→图重设计小节、展卷说明与设计约束清单）。
- **版本**：1.20.0 → 1.21.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md`）。

## [1.20.0] - 2026-12-24

### 多术互参：合参骨架 v2（七章 / 五维同题合读）固化进 `cast.py cross`
- **变更底线**：`cross_report.compose_markdown` 由旧八章改为**七章精简合参**：一、N术一览（1.1 断语一览 / 1.2 互参表 / 1.3 分工与读法，含「分数不可横比」）→ 二、N术盘图（每术 `### 2.n <术简称>盘图` + `【原盘图：<slug>】` 占位）→ 三、同题合读（方向/节奏/宜忌/时机/风险五维，每维 = 合成结论 + 逐术一行 + 怎么做）→ 四、同题对勘与分歧裁定（4.1 对勘总表 / 4.2 维度信号对照 / 4.3 分歧归因与裁定 / 4.4 为什么不是信号冲突 / 4.5 融合三态）→ 五、时机与宜忌（5.1 应期 / 5.2 趋吉 / 5.3 避凶 / 5.4 白话总结 / 5.5 一小步）→ 六、结论总结（6.1 综合结论 / 6.2 整件事怎么看 / 6.3 现在就能做）→ 七、风险边界与免责。不再伪造「底色/自身/对方」等十议题字段（facts 无此数据）。
- **新增**：`_cn_num` / `_art_roles`（主参·辅参·节奏参·旁参·专项参按侧面与口径分工）/ `_ASPECT_Q`（术法侧面 → 人话问句）/ `_dim_conclusion` / `_dim_action` / `_pick_items`（趋避六条轮转取）/ `strip_auto_sections_md` / `_normalize_duoshu_heads`（剥离单术骨架自动追加的「术语小抄/原文依据/应期/白话解读/结论总结/免责声明」重复章，还原「一、N术一览 / 五、时机与宜忌」章名并重排目录）。
- **校验契约同步**：`cross_fcfv` 由「八章 + 每术分卷 11 字段」改为「七章正则 + 每术五处到位（1.1/4.1 表行、1.3 分工条目、2.n 盘图分卷与原盘图占位、3.1–3.5 逐术行、引文前 10 字落正文）+ 五维每节 ≥120 字 + 总厚度 ≥ max(1800, 700×术数) + 4.4 ≥120 字」。
- **渲染接线**：`inject_panels` 改为按 `【原盘图：<slug>】` 匹配（兼容旧「盘面图位 · 术名」行）；4.2 / 4.5 占位表替换为 `xh-compare-board` / `xh-fusion-board`；`atlas_ext/duoshu.py::_convert_overview` 触发词补「一览」；`report_adapter._gate_gold_layout` 对多术互参把「时机与宜忌」视作趋避章（该章承载 `art-board--ji|bi` + `bh-summary` + `step-line`）。
- **回归更新**：`cross_report_regression` 83/0、`cross_fcfv_regression` 27/0、`cross_20arts_regression` 119/0、`doc_path_test` 1/0、`cross_gold_regression` 64/0 全绿。
- **文档同步**：`docs/多术互参.md`（七章结构表 + 五维裁决指向 4.5 + 专项模板落位 1.3）、`docs/多术互参_cross-thick-v1.md`（④ 契约与质量门、⑥ 章名归一）、`SKILL.md`（多术互参合并步与链路描述改七章）、`design-system/blueprints/duoshu.json`（renderOutline 七章、签名去 `xh-fuse`）。
- **版本**：1.19.0 → 1.20.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.19.0] - 2026-12-24

### 多术互参：任意 N 术组合 + 同侧不同口径「分层并列」
- **新增评分口径表 `judge/cross.py::SCALE` 与 `scale_of()` / `comparable()`**：细盘（六爻/梅花/大六壬/奇门/太乙/金口诀/投资占验）、粗档（小六壬）、宜忌（择日）、命理（八字/紫微/七政）、方位（风水）、合配（合婚）、取象（射覆/失物/测字/相术/天文占/其他）。只有「同侧面 + 同口径」的两术才直接比吉凶。
- **融合裁决改分层**：`cross_report.fuse()` 对同侧不同口径（典型：六爻细盘 76 vs 小六壬落宫粗档 44）判 **「分层并列」**——并列保留、不互比、不降级；只有同侧同口径吉凶相反才判「信号冲突」并降级。新增 `fusion["layered"]` 与 pair `relation="分层"`。
- **五维方向维同步**：`fuse_dimensions()` 方向维只让细盘术参与评级，粗档术在 detail 注明「只入节奏层，不参与方向评级」；无同口径对时状态为「无同侧方向」，不再硬比。
- **盘图块补全 20 术**：`PAN_BLOCKS` 由 11 术扩到 20 术，并修正六爻漏掉卦画的问题（`ly-hero` + `ly-lines`）；新增八字 `bz-wuxing`、紫微 `zw-palaces`、奇门 `qm-l1`/`qm-palaces`、大六壬 `lj-plate-wrap`、七政 `qz-planets`/`qz-remainders`、金口诀 `jk-four`/`jk-tally`、择日 `zr-dayu`/`zr-spirits`、风水 `fs-you`/`fs-fly`/`fs-xk`、合婚 `hh-pillars`/`hh-notes`/`hh-dims`、射覆 `sf-chuans`/`sf-profile`、失物 `sw-orbit`/`sw-gua`、测字 `cz-sum`、其他 `qt-sum`、小六壬 `xl-steps`/`xl-palaces`。合并报告的盘图不再只剩 figure 外壳。
- **回归更新**：`tests/cross_report_regression.py` 改为覆盖「同侧同口径一致 / 同口径冲突降级 / 同侧不同口径分层并列 / 异侧互补」，并新增细盘×细盘冲突用例（80/0）；`cross_20arts_regression`（119/0）、`cross_fcfv_regression`（25/0）全过。
- **实机验证**：三术样例（六爻/梅花/小六壬）融合判「一致」、六爻×梅花一致、小六壬分层并列、不降级；另跑八字+紫微、奇门+大六壬+太乙、射覆+测字、六爻+小六壬四组组合，盘图块与融合判定均正常。
- **文档同步**：`docs/多术互参.md` 改写融合规则（口径表、四态、任意 N 术、PAN_BLOCKS 20 术）；`SKILL.md` 多术互参条新增「不锁死固定组合」与「盘图原样展卷」两条。
- **版本**：1.18.0 → 1.19.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.18.0] - 2026-12-24

### 金标即最低产出标准（用户定稿：每一个术法的产出，金标是底线而非上限）
- **新增基线 `design-system/gold_minimums.json`（`schema: gold-minimums-v1`）**：由 `python scripts/build_gold_minimums.py` 从 20 术冻结蓝图指向的金标 HTML 自动提取；逐术记录正文可见字数、`h2-t`/`h3-plate`/`verdict-card`/`art-quote`/`gl-row`/`point`/`source-p`/`step-row`/`pan-card` 计数，以及该术专属前缀组件类（如 `ly-*` / `mh-*` / `xl-*` / `w6-*`）的每一个类及数量（多金标术取逐类最小值）。
- **新增模块 `scripts/libs/util/gold_minimum.py`**：`build_baseline()` / `check(html, 术法)` / `message()` / `draft_baseline()`；`check` 逐项按「≥ 金标」判定，输出缺项明细与重算指引。
- **出报告硬门接线**：`report_adapter._gate_structure` 末尾调用 `gold_minimum.check(html_text, 术法)`——本次成稿的正文体量、章节/卡片/逐句白话/引文/原文出处/一步行/盘图卡、专属组件类数量任一低于该术金标，即抛 `ReportGateError` 拒绝落盘（文案「金标最低产出标准未达」）；门禁全绿不再等于达到金标，门禁本身按金标判。
- **底稿侧提前拦截**：`draft_preflight.py`（10 术）与 `zeri_preflight.py`（择日）按对应金标厚解读底稿校「行数 / 字数 / 原文五步条数 ≥ 金标」，不足报 `E_GOLD_MIN`；金标底稿本身仍全绿通过。
- **新增回归 `tests/gold_minimum_gate_test.py`**：基线最新性（与 20 术金标实时重算一致）、20 术金标自检全过、偏薄 HTML 被拒且 `_gate_structure` 接线生效、偏薄底稿被 `E_GOLD_MIN` 拦下。`draft_preflight_test` 117/0、`zeri_preflight_test` 27/0 全过。
- **文档同步**：`SKILL.md` 零·第 9 条改写为「金标即最低产出标准（强制硬门）」并更新交付门说明；`CLAUDE.md` 新增 §5.7；`docs/解读层标准.md` 新增第十一节；`docs/报告视觉设计规范.md` 新增第十八节。
- **版本**：1.17.0 → 1.18.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.17.0] - 2026-12-24

### 多术互参整链升级（P0–P6 全部落地）
- **P0 契约冻结**：新增 `docs/多术互参_cross-thick-v1.md`，逐环写明输入/输出/质量校验（单术报告 → ArtBundle → 一致性+五维融合 → 统一厚解读 → 渲染 → 落盘产物），并列为多术链路唯一权威契约；`docs/多术互参.md` 同步为八章结构（含 ④原文依据）、test 清单与 pan_renderer 说明。
- **P1 单术标准包**：新增 `scripts/libs/util/art_bundle.py`（`art-bundle-v1`）：从 `parse_source` 组装逐术标准包（结构化 facts、带锚点引文、pan_fact、sha256），`validate_all` 硬拒 <2 份 / 缺字段 / 非法评级 / 来源文件不存在 / 引文不完整 / 同术重复；`cross_report.build()` 接入校验并落盘 `workplace/manifest/<前缀>_artbundle.json`，`cross.json` 逐术带 `bundle_schema` / `bundle_sha256`。
- **P2 盘面展卷渲染库化**：新增 `scripts/libs/util/pan_renderer.py`（`split_css_rules / dom_classes / scope_selector / scoped_pan_css / render_scope_html`）；`cross_report.py` 删除重复旧实现（含未使用的 `_subset_css` / `SLUG_TOKENS`），末尾保留同名别名兼容；`inject_panels` 统一调 `render_scope_html`，展卷只含原盘面 DOM、不夹带自造文本。
- **P3 合参编译层严格校验**：新增 `scripts/libs/util/cross_fcfv.py`（`cross-thick-v1`）：八章 H2/H3 齐全、每术分卷 11 字段（本术分工/盘面形态/本术盘眼/盘面图位/本术结论/依据/原文依据/分册锚点/术语解读/落到你身上/反例）、命理三术命理视角、每卷 ≥260 字、总厚度 ≥ max(1500, 600×术数)、禁内部标签/甩锅占位/模板占位、4.1 取典表逐术有行、4.2 取典同异三要素；`build()` 以 `assert_strict` 硬门拦截，不过不落盘。
- **`compose_markdown` 补齐**：无 `pan_essence` 的 md 输入也输出真实 `**本术盘眼**`（盘面直读），消除字段缺口。
- **P4 渲染**：趋避沿用金标行动盘 `art-board.art-board--ji|bi.xh-aboard > .xh-aboard-grid > article.artb-tile`，术语小抄转 `xh-gloss`；展卷样式 `<style id="xh-embed-css">` 追加在 `<head>` 末尾并严格作用域化。
- **P5 回归**：新增 `tests/cross_fcfv_regression.py`（ArtBundle / pan_renderer / cross_fcfv 正反例 25 项）；全套回归通过：cross_report 78/0、cross_20arts 119/0、cross_gold 64/0、cross_fcfv 25/0、doc_path_test、design_system_test、report_regression、gatewrap_regression 全绿。多术互参金标仍待用户验收后再定（`duoshu` 仍 draft）。
- **P6 收尾**：清理 `cross_report.py` 被覆盖的重复实现与未用 `_subset_css`；更新 `SKILL.md` 第十节、`CLAUDE.md` 5.6、`docs/多术互参.md`、`docs/多术互参_cross-thick-v1.md`；同步已安装技能目录。
- **版本**：1.16.90 → 1.17.0（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.90] - 2026-12-24

### 删除多术互参金标样例（用户要求）
- 删除 `examples/html/21_多术互参.html`（仓库与已安装技能目录同步删除）；`design-system/blueprints/duoshu.json` 状态退回 `draft`，`sample=""`、`golds=[]`，不再宣称多术互参达到金标。
- `report_adapter._gate_structure`：移除多术互参专属金标硬门块；通用蓝图签名门只对 `status=frozen` 的蓝图生效（20 术继续硬守，duoshu 不纳入）。
- 清理 `SKILL.md` 零·第 9 条、`CLAUDE.md` 5.6、`docs/多术互参.md`、`docs/templates/多术互参_厚解读_模板.md` 中对 21_多术互参金标的引用，改为「多术互参暂未冻结金标，待整链重做后再立」。
- `tests/cross_gold_regression.py` 收敛为 **20 术金标最低标准回归**（蓝图冻结/金标在位/签名齐全/缺签名拒产；duoshu draft 无金标断言），不再依赖已删除的多术互参金标。
- **版本**：1.16.89 → 1.16.90 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.89] - 2026-12-24

### 多术互参：去掉组合夹带文本 + 趋吉避凶改金标行动盘 + 原文依据章（各术取典求同存异）
- **盘面展卷只留原盘面**：`inject_panels` 不再插入我自造的 `xh-pan-scope-cap` / `xh-pan-essence` 标题与盘眼说明（这些文字原单术产线没有，属组合夹带）；`section.xh-pan-scope` 内只保留源报告原盘图/图例/原图鉴 DOM 与作用域化原样式；删除对应 `xh-pan-scope-cap / xh-pan-essence / xh-pe` CSS；金标门去掉 `xh-pan-essence` 必需要求。
- **趋吉避凶改金标同款行动盘**：`atlas_ext/duoshu.py` `_mark_action_boards` 不再只给 `art-ledger` 贴 `art-board--ji/bi`，而是按金标 `art-board / artb-tile` 结构重排为 `.art-board.art-board--ji|bi.xh-aboard > .xh-aboard-grid > article.artb-tile`（复用金标 `.artb-head/.artb-no/.artb-title/.artb-body` 样式与双翼色线），属于标准 `report_atlas.polish` 渲染链而非事后改 HTML；删除通用 ledger 版式规则。
- **新增 ④ 原文依据（各术取典对照）章**：厚解读底稿新增 4.1 各术取典一览（术/典籍/原文摘录/用在哪）与 4.2 取典同异（共同取典 / 各术专取 / 取典原则），每术只展示其实际选用的原句，做到求同存异；原自动占位「本次断语依断法规则推演」不再出现。后续章号顺延：⑤综合结论 / ⑥应期 / ⑦趋吉避凶（7.1–7.4）/ ⑧风险边界；模板同步。
- **金标重建**：`examples/html/21_多术互参.html` 以《明日运势》真实一案按新产线重出并覆盖冻结（约 1.50MB）。
- **测试**：`cross_report_regression` 78/0、`cross_gold_regression` 103/0、`cross_20arts_regression` 119/0 全过。
- **版本**：1.16.88 → 1.16.89 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.88] - 2026-12-24

### 多术互参金标重建（改用《明日运势》真实一案）+ 修复 `.page` 祖先选择器丢样式
- **金标重建**：`examples/html/21_多术互参.html` 不再用 repo 示例 02/03/10 拼的旧样，改由真实《明日运势》三份成稿（梅花 21:20 / 小六壬 21:20 / 择日 21:45，`--allow-mismatch` 带口径提示）经 `cast.py cross` 正常产线重出并冻结（1.46MB）；`design-system/blueprints/duoshu.json` 仍指向它。
- **修复盘图样式漏规则**：`_scope_selector` 原先把 `body .page figure.pan-card` 改成 `.xh-pan-scope… .page figure.pan-card`，但展卷内部没有 `.page`，导致源报告「图鉴外框去左右侧框」等以 `.page` 为祖先的规则失效；现剥掉前端 `html / body / .page` 祖先链再前缀作用域，三术 `figure.pan-card` 规则均命中、无 `.xh-pan-scope… .page` 残留。
- **测试**：`cross_gold_regression` 增「`.page` 祖先规则已改写进作用域」断言（100 → 103 项全过）；`cross_report_regression` / `cross_20arts_regression` / `doc_path_test` 通过。
- **版本**：1.16.87 → 1.16.88 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.87] - 2026-12-24

### 全 20 术金标最低标准统一硬门 + 补冻 6 术蓝图 + 重写多术互参厚解读模板
- **全术金标统一执行门**：`report_adapter._gate_structure` 新增通用断言——读取该术 `design-system/blueprints/<slug>.json` 的 `dedicatedSignatures`，任一签名缺失即 `ReportGateError` 拒产（对照蓝图 `golds`）；多术互参专属金标门继续保留。
- **蓝图全量冻结**：补冻 `cezi / qita / shefu / shiwu / tianwen / xiangshu`（指向 `examples/html/17_测字.html` 等对应金标）并把 `hehun / taiyi / touzi` 状态统一为 `frozen`；至此 20 术 + 多术互参共 21 份蓝图全部 `status=frozen`、golds 指向实存金标、金标内专属签名全数在位。
- **校验器同步**：`design-system/tools/validate_design_system.py` 蓝图集合补 `duoshu`；`duoshu.json` 增 `renderOutline`（多术总览→各术盘面展卷→异同对照→综合结论→应期→趋吉避凶→风险边界）。
- **重写多术互参厚解读模板**：`docs/templates/多术互参_厚解读_模板.md` 全面对齐 v1.16.86 金标结构（①总览+口径提示 → ②一术一盘展卷含盘眼/盘面图位/原文依据/分册锚点/命理视角/五档摘要/无盘说明 → ③异同对照 3.1–3.6 五维裁决 → ④综合结论 → ⑤应期 → ⑥趋避 → ⑦风险边界 + 金标最低标准附录）。
- **文档**：`SKILL.md` 零·第 9 条写明「全 20 术 + 多术互参金标即最低产出标准」及签名硬拒；`CLAUDE.md` 5.6 补全 20 术范围。
- **测试**：`tests/cross_gold_regression.py` 扩至 **100 通过 / 0 失败**（21 蓝图冻结/金标存在/签名齐全 + 缺签名被金标门拒绝）；`design_system_test` / `validate_design_system`（21 蓝图）/ `report_regression` / `gatewrap_regression` / `cross_report_regression` / `cross_20arts_regression` 全过。
- **版本**：1.16.86 → 1.16.87 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.86] - 2026-12-24

### 多术互参金标冻结 + 真实执行最低标准硬门（回应「必须严格按金标案例作为最低产出标准」）
- **金标冻结**：新增 `examples/html/21_多术互参.html`（由 02_梅花 / 03_小六壬 / 10_择日 金标成稿合并冻结）；`duoshu.json` `status=frozen`、`sample/golds` 指向它，`requiredClasses` 增 `xh-compare-board`/`xh-fusion-board`。
- **盘面样式不再猜前缀过滤**：`_subset_css`（按 `mh-/xl-/zr-` 前缀猜）改为 `_scoped_pan_css`——按嵌入 DOM 实际类名保留源样式全部命中规则（含通用类、`:root/body` CSS 变量、`@media`），逐个选择器改写到 `.xh-pan-scope[data-src="…"]` 作用域，保留原顺序；`<style id="xh-embed-css">` 从 `<head>` 最前改为**追加在本卷基础样式之后**；删除 `.xh-pan-raw *{max-width:100%!important;box-sizing:border-box}` 等篡改原盘图内部尺寸的全局强制规则。实测三术嵌入源规则命中零丢失、小六壬/梅花/择日变量作用域化、HTML 约 1.47MB。
- **通用兜底清除**：自动生成的「术语小抄」原 `at-mosaic` 拼贴由 `atlas_ext/duoshu.py` `_convert_glossary` 改为金标同族定义账 `xh-gloss`；多术互参金标门禁禁 `art-fallback / at-mosaic / ch-grid / chart-cols`。
- **执行级硬门**：`report_adapter._gate_structure` 新增「多术互参」金标最低标准断言（缺 `xh-arts/art-cross/xh-compare-board/xh-fusion-board/xh-gloss?…/xh-pan-scope/xh-embed-css/art-board--ji|bi/bh-summary/verdict-card/art-note-line` 或出现兜底外观即 `ReportGateError` 不落盘）；`SKILL.md` 零·第 9 条写明「金标即最低产出标准（全术+多术互参），不得以门禁全绿代替达到金标」；`CLAUDE.md` 新增 5.6 多术互参最低标准；`docs/多术互参.md` 补金标最低标准节。
- **测试**：新增 `tests/cross_gold_regression.py` **35 通过 / 0 失败**（金标签名/无兜底/设计系统审计/蓝图冻结/重出结构对齐/源规则零丢失/变量作用域化/嵌入样式置后）；`cross_report_regression`、`cross_20arts_regression` 同步通过；`doc_path_test` 通过。
- **版本**：1.16.85 → 1.16.86 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.85] - 2026-12-24

### 多术互参 P2：MCP/API 接入 + 20 术真实样例回归 + 后验回填闭环 + HTML 交付门
- **MCP**（`scripts/mcp_server.py`）：新增 `cross_report`（reports[]/question/moment/out_prefix/allow_mismatch/gate → 返回 md/html/draft/json 路径 + cross-report-v1 摘要）与 `cross_outcome` 工具。
- **API**（`scripts/api_server.py`）：新增 `POST /api/cross`、`POST /api/cross/outcome`（参数与校验错误转 400）。
- **后验回填**：`cast.py cross-outcome <cross.json|前缀> --actual "…" --verdict 命中|部分命中|未命中|未知|待验 [--note "…"]` + `cross_report.record_outcome`，追加 `workplace/cases/cross_outcomes.jsonl`（cross-outcome-v1；非法 verdict 拒绝）。
- **HTML 交付门** `gate_cross_html`：禁 `<script>`、体积上限 8MB、有原盘嵌入必须有 scoped `xh-embed-css`；不过拒绝出报告。
- **20 术兼容修复**：`_pick_art` 剥离文件名数字前缀并优先标题/前 40 行，修 06_八字/10_择日/11_风水/17_测字/18_相术 被误判为六爻/梅花；`cross_facts` 评级支持变体（太乙主方、合婚六阶品第、投资占验「评级 中平·中」、天文占/其他「中平偏下/中平偏吉」归一七级）；投资占验五档摘要改取盘眼，不再误抓校验句。
- **测试**：新增 `tests/cross_20arts_regression.py` **119 通过 / 0 失败**（20 术解析、一人事/命理/投资无盘三组端到端、MCP、后验登记）；`cross_report_regression` 77/0 仍全过；`report_regression`、`doc_path_test` 通过。
- **版本**：1.16.84 → 1.16.85 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.84] - 2026-12-24

### 多术互参 P1：证据摘录与分册锚点 / JSON 摘要 / 专项模板 / 异同对照板 / CSS 子集瘦身
- **证据与锚点**：`cross_facts` 新增 `quotes`（从分册原文依据摘最多 2 条 `《书名》「引文」`）；合并报告 ② 每术补「原文依据」与「分册锚点」（分册文件名 + 字段来源：结构化元数据/分册正文）；无引文时明写「依断法规则推演」。
- **JSON 摘要**：`cast.py cross` 每次落盘 `<前缀>.cross.json`（`schema: cross-report-v1`：问事/占时、融合结论、五维裁决、一致性提示、逐术 grade/band/quotes/rhythm/yiji/pan_essence/file_label/facts_source），已剥离内嵌盘图/CSS，实跑 13.7KB。
- **专项模板**：命理三术摘「大运/大限 + 前事」并注明不作一事吉凶加权；投资占验摘五档时间窗并注明分维度看；无盘术（测字/相术/天文占/其他）写「无盘术说明」+ 起法依据摘录。
- **专属异同对照板**：`inject_panels` 将 3.2 通用表替换为 `xh-compare-board`（各术 × 盘面/关注维度/方向等级/节奏/宜忌/时机 + 同侧/共识/共提/区间脚注）、3.3 换成 `xh-fusion-board` 五维裁决卡（`duoshu.py` 新增 scoped CSS）；3.4 边界长文去重改为指向第七节。
- **CSS 子集瘦身**：`_subset_css` 只保留该术前缀规则（`mh-/xl-/zr-…`、`pan-` 专用类、`data-shufa` 直配规则）并递归过滤 `@media`；同一三术成稿合并 HTML 由 3.53MB → 1.52MB；源样式规则经真机数据验证保留（mh-pan/xl-orbit/zr-dayu 等均在）。
- **测试**：`tests/cross_report_regression.py` 扩至 **77 通过 / 0 失败**（新增引文摘录、命理/投资/无盘专项、CSS 子集过滤、JSON 摘要、对照板/裁决板在位）；`doc_path_test` 通过。
- **版本**：1.16.83 → 1.16.84 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.83] - 2026-12-24

### 多术互参 P0：结构化互参事实 + 五维融合 + 合并前一致性校验
- **cross-facts-v1 结构化事实**（新增 `util/cross_facts.py`）：各术分级带（强/偏强/中平/偏弱/弱）、方向（吉/中/凶）、节奏三段（小六壬月/日/时宫、梅花本/互/变卦 + 吉凶）、宜忌、时机、风险、盘眼统一抽取；单术产线 `report_adapter.payload_from_text` 写入 payload，`report.to_html` 输出 `<meta name="yaohu-cross-facts">`；合并报告优先读 meta（`facts_source=meta`），旧成稿回退文本抽取。
- **五维融合裁决**（`util/cross_report.py` `fuse_dimensions`）：方向（等级带）/ 节奏（三段）/ 宜忌 / 时机 / 风险分别裁决；修正「中下 vs 中平也判一致」——同侧同向不同档改判「同向档位差（并列）」不硬合；冲突仍降级「仅供参考」。报告新增 `3.2 维度信号对照`、`3.3 融合三态（五维裁决）`；节奏共识（如梅花「天水讼·凶」×小六壬「空亡·凶」→ 收尾同趋「凶」）进入 3.5 共识汇总。
- **问事/占时一致性校验**（`validate_consistency` / `consistency_notes`）：各术问事或占时不一致直接拒绝并指名差异；`--allow-mismatch` 显式放行时合并报告在 ① 章明写「口径提示」。实跑三份《明日运势》成稿即发现择日占期 21:45 与梅花/小六壬 21:20 不一致，已按此规则带提示重出。
- **测试**：`tests/cross_report_regression.py` 扩至 66 项全过（新增 cross-facts 抽取/元数据优先/五维裁决/档位差/节奏共识/问事与占时不一致拒收/allow-mismatch/单术 HTML 带 meta）；`report_regression` 全过（cross-facts 文本已剥离内部层标签，不泄漏）；`design_snapshot_test` 20 术一致；`doc_path_test` 通过。
- **版本**：1.16.82 → 1.16.83 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.82] - 2026-12-24

### 重设计：多术互参报告改为「一术一盘 + 异同对照 + 共识汇总」（对齐投资占验多术范式）
- **反馈**：用户认为 v1.16.81 合并报告表现很差——最基础的是必须先展示每个术法各自不同的东西（尤其是各自的盘面），再找出不同点、汇总相同点，而不是只给一张摘要表。
- **一术一盘原盘展卷**（`util/cross_report.py` `_extract_embed` + `inject_panels`）：输入单术 `.html` 成稿时，自动抽取该术 `figure.pan-card` 主盘图 + 盘图读法图例 + 本术独有盘面图鉴（梅花 `mh-hexes/mh-tiyong/mh-camp`、小六壬 `xl-steps/xl-palaces`、择日 `zr-dayu/zr-spirits/zr-yiji/zr-hours` 等，未登记术按专属前缀兜底）+ 本术 `section.pan-essence` 盘眼原值，合成「## ② 各术盘面展卷（一术一盘）」；源成稿样式表插入 `<head>` 最前（本卷样式优先生效），其中 `body[data-shufa="<该术>"]` 选择器重定向为 `body[data-shufa="duoshu"] .xh-pan-scope[data-src="<该术>"]`，盘图原样显示且不污染其他章节。
- **异同对照（找不同 + 汇总相同）**：「## ③ 异同对照」新增 3.1 盘面形态对照表（术 / 盘面形态 / 本术盯什么 / 评级 / 结论）、3.2 差异清单（盘面形态不同 / 关注维度不同 / 评级口径不同 / 能断边界不同）、3.3 共识汇总（同侧一致 / 共同等级区间（`_grade_span_note`）/ 多术共同提醒与单术特有提醒（`shared_themes` 主题归并）/ 共通边界）、3.4 融合三态、3.5 融合小结；`PAN_META` 补齐 20 术盘面形态与关注维度。
- **可读性补强**：新增 `fusion_narrative()` 把融合裁决写成人话（同侧一致口径 / 异侧互补 / 冲突降级），用于 ④ 综合结论与 6.3 白话总结。
- **样式**（`util/atlas_ext/duoshu.py`）：新增 `xh-pan-scope / xh-pan-scope-cap / xh-pan-essence / xh-pe / xh-pan-raw` 样式，沿用设计系统令牌；新增 HTML 展卷回归 `test_embed_panels`（原盘图/图鉴/盘眼/源样式重定向）。
- **实跑验证**：用三份《明日运势》成稿 HTML 重出合并报告——3 个术各带原盘图（`pn-gua5`/`pn-wheel6`/`pn-hours`）+ 图鉴原样嵌入，报告 3.44MB；`tests/cross_report_regression.py` 46 通过 / 0 失败；`doc_path_test` 通过。
- **版本**：1.16.81 → 1.16.82 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.81] - 2026-12-23

### 新增：多术互参合并报告（`cast.py cross`）——同一问事不再只交 N 份独立报告
- **命令**：`python scripts/cast.py cross --from <单术报告1.md|html> <单术报告2.md|html> [...] --out 多术互参_<问事简称>`；读多份单术报告（成稿 .md/.html 或厚解读底稿），合成一份《多术互参报告》（`.md` + `.html`），合并底稿留档 `workplace/drafts/<前缀>_厚解读.md`。
- **融合裁决**（`util/cross_report.py` + `judge/cross.py`）：补齐 17 术 `ASPECT` 与 `SIDE`/`same_side` 同侧分组（一事成败 / 时机方位 / 终身命理等）；同侧直接比吉凶，异侧只互补不强行比吉凶；复用 `rules.fusion_mark` 三态（一致 / 冲突 / 互补），同侧吉凶相反即降级为「信号冲突，仅供参考」并把综合置信降一级；至少 2 术、同术重复拒收。
- **合并报告结构（七章）**：多术总览（`xh-arts` 卡阵）→ 多术互参表（`art-cross` 台账）→ 逐术断语摘要 → 交叉验证与融合三态 / 融合小结（`xh-fuse`）→ 综合结论 → 应期与观察刻度 → 趋吉避凶（`art-board--ji`/`art-board--bi`/`bh-summary`/`step-line`）→ 风险边界（`verdict-card` + `art-note-line`）+ 免责。
- **渲染与门禁**：新增 `duoshu` 设计系统 slug（`report.py`/`design_system.py`/`report_art.py` 映射、`design-system/blueprints/duoshu.json`、`util/atlas_ext/duoshu.py` 专属图鉴与 CSS）；`report_art._DESIGN_PREFIXES` 增 `xh-`；形制门 + 设计系统契约（requiredClasses `xh-arts`/`art-cross`/`art-board--ji`/`art-board--bi`/`bh-summary`）全过才落盘，拒收即不写文件。
- **文档**：新增 `docs/多术互参.md`、`docs/templates/多术互参_厚解读_模板.md`；`SKILL.md` 零·5 交付路径、三·选术交互、四·跨术能力文档表、十·多术互参四处改为硬性「必须逐术出单术报告 + `cast.py cross` 合成一份合并报告，不得只交独立报告」。
- **测试**：新增 `tests/cross_report_regression.py`（40 项）；实跑三份《明日运势》单术报告 → 合并报告（融合判定「一致」，置信 中）通过。

### 修复：执行不严格导致的两类产出缺陷（底层修，后续报告自动生效）
- **梅花 8.2 误套「缺项与降级声明」**：`report_atlas.py` 梅花 v2 收尾把剩余所有 `def-list` 一律转成 `mh-gaps`（标「缺项与降级声明」），把 8.2「三法冲突时取谁」也误标成缺项。现仅对标题含「缺项/降级/口径/未给/缺参数」的小节生效，其余 `def-list` 保留原义渲染。
- **结论总结术语被替换损坏**：`report.py` `_METHOD_WORDS["梅花"]` 把「互卦/变卦/体卦/用卦」全局替换成「过程/结果/你这一方」，导致结论总结出现「依据：过程乾为天」「结果天水讼」「你这一方金在子月为休」等病句与专业术语丢失。现仅保留生克关系口语化（体克用/用生体等），不再替换四卦术语；并清理「依据：；」这类空引用残标点。
- **测试基线**：`tests/design_snapshot_test.py --update` 仅梅花、风水两术结构哈希随上述修复人工确认更新；实跑 `cross_report_regression`（40/40）、`doc_path_test`（0 死引用 / 59 文档）、`draft_preflight_test`（117）、`judge_modules_regression`、`report_regression` 全过。
- **版本**：1.16.80 → 1.16.81 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.80] - 2026-12-23

### 优化：代码架构与性能审查（review-729577e7）14 项修复
- **启动惰性化（F1–F4）**：`cast.py` 顶层 39 条 import 改为 `_CMD_DEPS` 按子命令惰性加载（`data.backtest` 仅 touzi/touzi-check、`liuren_regress` 仅 `--ref`、`htmlpan` 仅 `--html`）；`pan/ziwei_horoscope.py` 顶层 py_iztro 改 `_astro()` 惰性导入；`data/__init__.py` 改 PEP 562 惰性导出、`data/indicators.py` 移除未使用的顶层 pandas/numpy 导入；`engines/taiyi/__init__.py` 改惰性导出 kintaiyi/config。实测 xiaoliuren/meihua/liuyao/bazi 等由约 9.3–9.9s 降至约 0.55–0.60s（jinkoujue/fengshui/zeri/hehun 约 0.23–0.33s）。
- **语料与检索（F5–F6）**：`corpus.txt_dir()` 热路径改后台线程异步同步（新增 `sync_now()` / `--sync` 显式同步），`classical_search`/`case_search` 导入期改用不联网的 `corpus.resolve()`；新增 `util/corpus_search.py` 统一检索（有 fts.db 优先 FTS5，否则统一线性回退），MCP `_search` 与 `classical_search.search` 复用。
- **报告与交付门（F7–F8）**：`design_system.audit_html` 一次遍历收集 class 集合、消除循环内 `str(body)` 与逐组件整树 select；`report_art.audit` / `design_system.audit_html` 支持复用共享 soup，`_gate_structure` 复用一次解析；内容门 fcfv 下沉至生产包 `scripts/libs/gate/fcfv.py`，`report_adapter._gate_content` 进程内调用，`tests/fcfv_test.py` 改为薄 CLI 包装并移除 `_TESTS_DIR` 与 subprocess。
- **入口/预检/盘图（F12–F14）**：`draft_preflight` 与 `zeri_preflight` 共用新增 `util/md_blocks.py`；两个 CLI 共用 `util/preflight_cli.py` 并改为薄包装；新增 `util/dispatch.py`（`parse_time` + `cast_pan`）供 `cast.py`/`mcp_server.py`/`api_server.py` 共用；删除 `htmlpan.py` 被覆盖的旧版 `liuren_html`，`cast.py` 仅 `--html` 分支加载 htmlpan。
- **测试（F9–F11）**：新增 `tests/_common.py` 与统一入口 `tests/run_all.py`（ci/fast-extra/manual/all 分组）、`regression_test.py` 接入公共断言器；`test_cli_seed` 改同进程调用 `cast.main()`（去掉两次 9s 级子进程）；`ziwei_iztro_regression.py` 顶层 import 改 `main()` 内惰性导入；`render_coverage_test.py` 增加按代码指纹+底稿哈希的渲染 HTML 缓存；`gray_gap_test.py` 移除 `D:\卜算01...` 硬编码（改参数/`YAOHU_GRAY_REPORT_DIR`），缺 Playwright 时退出码 2；CI 追加 `run_all --group fast-extra` 非阻塞步骤。
- **测试与验证**：新增 `tests/performance_architecture_regression.py`（50 项）；实跑 `architecture_test` / `doc_path_test` / `draft_preflight_test`(117 项) / `zeri_preflight_test`(27 项) / `gatewrap_regression` / `review_structured_regression` / `design_system_test` / `regression_test`(346/0) / `pan_manifest_test` / `report_regression` / `reasoning_chain_regression` / `judge_modules_regression` 均通过；`gold_regression` 仅剩两处既有样本 sha256 漂移（与本次无关，未修改冻结数据）。
- **版本**：1.16.79 → 1.16.80 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.79] - 2026-12-23

### 修复：代码审查报告（review-42c49d5f）34 项缺陷
- **排盘/干支**：大六壬伏吟三传按刑/冲/自刑推导（不再退化为三同支覆盖生产盘）；天干相克改双向（新增 `gan_ke_directed` 供天克地冲有向判断）；同支不再误报二刑；梅花数字起卦动爻改 `(a+b)%6`、时间起卦年支取农历年；金口诀五行聚管键序归一；八字甲己/乙庚合不再因合干自身计为透干；`bazi_json` 真正实现并透传 `--zishi next`；风水流年飞星表外年份按表内规律推导。
- **断法规则**：六爻伏神七查不再 KeyError；紫微 sihua 嵌套条件与短宫名「田宅」可正常判定；奇门评估器/对抗复核统一繁简门宫名（门迫、辛击刑、门伏吟）；事件规则「身旺」匹配「强」；对抗判别器两套旺衰标签先映射后比较；苗公射覆孟仲季依据修正。
- **报告渲染**：六爻仇神方向修正；风水飞星盘眼按「流年飞星」字段动态提取；投资 7.1 方向断语输出全部五档并修复 Python 3.11 语法；报告当前年份/当前大限/风水行动盘年份不再写死 2026；合婚合计判词通用剥离不再被覆盖。
- **数据回测**：无行情时保留 pending 不再永久写「未知」；非交易日登记回退上一交易日收盘作期初；缓存键纳入 `lookback_days`；A 股主源空表继续尝试东财（并修复异常变量遮蔽）；奇门对拍异常不再跳天。
- **入口与兼容**：`--no-gate` 从 sys.argv 剥离；API 保留 `h=0/gender=0` 合法零值、风水接口改用独立 `direction` 字段与真实性别；`mingli_eval` 语料目录惰性初始化、`cast.py` 按需导入；`liuyao_mcp_client` 改后台线程读取兼容 Windows；非法 `--time/--seed/--lon` 输出明确警告。
- **测试**：新增 `爻狐涂知/tests/review_fixes_regression.py`（40 项断言）；同步更新梅花数字起卦 golden 与行情缓存测试键。
- **版本**：1.16.78 → 1.16.79 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.78] - 2026-12-23

### 重设计：卷首第一页改「紧凑题头」（报告为连续长卷，不做分页式大封面）
- **问题**：报告本体是连续长卷、不按页分；旧版 `.brand-cover` 定死 `min-height:247mm` 并强制分页，造成整页大量留白，且封面信息与后续正文割裂、元素重复（大标题、大狐狸图、大印章、重复的落款栏）。
- **底层方案（`report.py` 新增 `_COVER_CSS`，经 `_desktop_fit_lock()` 以 `<style id="yaohu-cover-v1">` 注入，每次输出先移除旧版再注入当前版）**：
  - `.brand-cover` 取消 `min-height` 与分页：`min-height:0; page-break-after:auto; break-after:auto`，只保留紧凑内边距，正文紧随其后；
  - 版头 `.bc-masthead` 压缩：logo 10.5mm、品牌字 14pt、印 7mm，下划发丝线；
  - 主区 `.bc-layout` 改 `minmax(0,1fr) 52mm` 紧凑两栏：左侧 kicker 6.2pt → 标题 26pt → 30mm 橙色短线 → 问事条（黑标签 + 左橙边浅底）→ 一句话结论（左橙边浅底卡片，11pt 正文）；
  - 右侧吉祥兽限高 48mm / 宽 50mm，保留小图注，隐藏叠在图上多余 `一爻知几` 方印；
  - 隐藏重复元素：`.sub`（与 KPI 行重复的方法/日期）、`.bc-colophon`（与版头重复的品牌栏）、`.bc-seal`（重复印章）；
  - `.kpi-row` 改为紧凑三列信息条（术法 / 占期 / 置信），仅 2.2mm 上下内边距。
- **效果**：封面高度由约 237mm 压到约 95–105mm，原整页空白被清除，所有报告内容自然衔接。
- **同步**：30 份 HTML（21 金标 + 9 workplace 报告）全部移除旧 cover 样式并注入 `yaohu-cover-v1`；两案经标准产线重出。
- **版本**：1.16.77 → 1.16.78 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。


## [1.16.77] - 2026-12-23

### 底层改造：卷末页脚 v4（去掉左框线/渐变底 + 落款句重写为古雅短句）
- **反馈**：v3 页脚左侧框线与渐变底色多余；「势在盘上，路在脚下。」偏 AI、不好听；要求改底层产出代码，保证以后每份报告产出都生效，而不是只改单个报告。
- **底层代码改动（`scripts/libs/util/report.py`）**：
  - `_FOOTER_CSS` 升级为 `yaohu-footer-v4`：`.be-grid` 去除左侧 2.2pt 竖线与狐橙渐变底，改纯纸面透明底 + 上下 .5pt 发丝线；去掉落款标题竖线与缩进，改单行题签排版（12pt、字距 .12em、后半句狐橙深）；吉祥兽保持 24mm 干净主标（无圆框/方框/底托/水印）；
  - 报告生成器落款文案由「势在盘上，路在脚下。」改为 **「观其象，玩其辞，知其几。」**（化用《周易·系辞》「观其象而玩其辞」「知几其神乎」，贴合爻狐涂知「一爻知几」与涂青玉书卷气）；
  - `_desktop_fit_lock()` 注入逻辑改为：**每次输出前先移除任意旧版 `yaohu-footer-v*` 再注入当前 v4**，保证以后新增产出自动使用最新页脚；`design-system/tools/build_preview.py` 预览文案同步。
- **产物同步**：30 份 HTML（21 金标 + 9 workplace 报告）全部替换落款文案并注入 v4；两案经标准产线重出；结构快照基线已按预期更新。
- **版本**：1.16.76 → 1.16.77 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。


## [1.16.76] - 2026-12-23

### 重设计：卷末页脚 v3 · 去青玉绿、去吉祥兽圆框与底托、重排落款诗句
- **反馈**：用户认为 v2 的青玉绿不符合当前主题色；吉祥兽被放进圆圈、后面还有小方框底托不好看；「势在盘上，路在脚下。」需要重新设计。
- **改动（`report.py` `_FOOTER_CSS` 升级为 `yaohu-footer-v3`）**：
  - **彻底去绿**：删除全部 jade 变量引用；恢复品牌主题——狐橙 `--fox` / 狐橙深 `--fox-deep` + 墨色 `--ink` + 朱砂 `--cinnabar` + 暖米纸底（淡淡狐橙暖晕渐层）；
  - **吉祥兽去框**：`.be-art` 去掉圆形底、青玉环、背景色、边框、圆角与裁剪；仅保留干净的 24mm 灵狐主标（`mix-blend-mode:multiply` 融入纸面），取消「玉」字水印；
  - **落款诗句重排**：改为双行错落两行诗式排版——左侧 1.6pt 狐橙竖线，第一行「势在盘上，」墨色，第二行「路在脚下。」狐橙深色并右缩进 4.8mm，字号 11.8pt、字距 .16em、行高 1.62；
  - 免责声明左侧标记改狐橙深色；落款条保持 .5pt 上下发丝线 + 左 2.2pt 狐橙竖标，高约 24mm；
  - 题眉、朱砂小印（4.8mm「爻」）保留，去掉多余装饰。
- **同步**：30 份 HTML 由 `_desktop_fit_lock()` 自动移除旧 `yaohu-footer-v2` 并注入 `yaohu-footer-v3`；版本 1.16.75 → 1.16.76。
- **版本**：同步 `VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`。


## [1.16.75] - 2026-12-23

### 重设计：卷末页脚改为「青玉题签」窄幅细收束（涂青玉品牌）
- **问题**：旧版 `.end-note` 页脚体量过大——免责声明 9.4pt + 大段留白、落款标题 27pt 双行、48mm 狐狸大图、84pt 爻字水印，视觉头重脚轻且占据大量卷末版面。
- **新设计（`report.py` 新增 `_FOOTER_CSS`，经 `_desktop_fit_lock()` 以 `<style id="yaohu-footer-v2">` 注入所有报告，覆盖旧规则）**：
  - 免责声明压缩为 7.8pt / 1.78 行高细字说明带（上下 .5pt 发丝线 + 左侧青玉圆点），上下留白收紧；
  - `.be-grid` 改为「青玉题签」窄条：通栏细线 + 左侧 2.2pt 青玉竖标 + 淡青玉→米白渐层底；高度由约 60mm 收至约 26mm；
  - 落款标题 27pt 双行改 12.6pt 单行（前半墨色，后半青玉深色），去掉大爻字水印改用 38pt 淡青玉「玉」字底纹；
  - `爻狐涂知 · 一爻知几` 题眉改青玉深色 + 狐橙小方点；`涂青玉 · 敬呈` 配 4.8mm 朱砂小印（去掉重投影与旋转幅度）；
  - 狐狸主标缩至 21mm 圆形青玉底徽章（`--jade-soft` 底 + `--jade` 细环，mix-blend-multiply 融入纸面）。
- **同步**：30 份 HTML（21 金标 + 9 workplace 报告）全部注入新页脚样式；两案走标准产线重出，`<script>` 数仍为 0。
- **版本**：1.16.74 → 1.16.75 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。


## [1.16.74] - 2026-12-23

### 全 20 术统一防灰块总闸：任意条数灰底缝隙网格末行自动补位（_GRID_FILL_CSS）
- **需求**：所有报告产出时都不得出现灰块；保留已有排版适配结果，只解决末行空缺露灰的问题。
- **实现**：从 20 术金标 + 实际产出中提取全部灰底 `display:grid` 缝隙组件（按计算样式：灰底 #E3E5E1/#C9CEC8、gap 1px、单一列宽子项），自动生成 246 条「子项数 mod 列数 → 末项 grid-column:span」补位规则，写入 `report.py` 的 `_GRID_FILL_CSS`，由 `_desktop_fit_lock()` 以 `<style id="yaohu-grid-fill">` 注入全部报告 `<head>`，覆盖所有条数而非固定条数。
- **覆盖**：2 列 / 3 列 / 4 列 / 5 列 / 6 列 / 7 列 / 12 列灰底网格共 86 个组件类（at-gloss、bz-*、cz-*、fs-*、jk-*、lj-*、ly-*、mh-*、qz-*、sf-*、sw-*、tw-*、ty-*、tz-*、xl-*、xs-*、zr-*、artb-ring 等）；跳过已自带跨列逻辑的 multi 网格。
- **同步**：30 份 HTML（21 份金标 + 9 份 workplace 报告）全部由 `_desktop_fit_lock` 注入新总闸；两案经标准产线重出，`<script>` 数仍为 0。
- **验收**：`tests/gray_gap_test.py` 30 份全过；`design_system_test`、`doc_path_test` 通过。
- **版本**：1.16.73 → 1.16.74 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。


## [1.16.73] - 2026-12-23

### 修复：灰底缝隙网格末行空缺露出灰块（射覆六维画像 / 六维画像表 / 盲区）+ 全量灰块回归门
- **现象**：射覆报告的「六维画像」`.sf-profile`（7 维落 3 列）、「六维画像表」`.sfv-dims`（7 项落 3 列）、「盲区」`.sf-blind`（2 张卡落 3 列）在末行留出空单元格，容器 `background:var(--line)` 的灰底直接露出，形成成片灰块；旧报告 `射覆_震离坎_20261222` 同样命中。
- **根因**：发丝网格用「容器灰底 + gap:1px」画分隔线；子项数不能被列数整除时，空单元格没有子项覆盖。射覆六维维度数随盘面可 6/7 变化，属可变条数网格，此前没有为末项补位。
- **修复（`scripts/libs/util/atlas_ext/shefu.py` 新增 `CSS_SF_FILL` 并追加到 CSS_V2）**：
  - 带通栏题头的 3 列网格（`.sf-profile / .sf-blind / .sf-conds / .sf-flow / .sf-six / .sf-chuans / .sfv-chuans`）：子项 mod 3 = 1 末项 `grid-column:span 3`，mod 3 = 2 末项 `grid-column:span 2`；
  - 无题头 3 列网格 `.sfv-dims`：按项数 mod 3 = 1 / 2 分别 span 3 / span 2；
  - 带题头 2 列网格 `.sf-cert / .sf-qs`：奇数项末项 span 2。
- **全量排查**：逐页展开 details 对 20 术金标 + 全部 workplace 报告做灰底网格几何审计；除射覆外其余 19 术当前样例无成片灰块，根因属共享「灰底缝隙网格」写法，后续条数变化仍需同类补位规则。
- **新增测试**：`tests/gray_gap_test.py`（展开全部 details，检查所有灰底 grid 容器末行右侧空白 >30px × 行高 >20px 即失败）；当前 30 份报告全通过（20 术金标 21 份 + workplace 9 份）。
- **重出与同步**：`射覆_左手物品_20261222`、`射覆_震离坎_20261222` 走标准门重出；`examples/html/15_射覆.html` 注入同一补位 CSS；`射覆_太常玄武六合` 经审计无空洞。
- **版本**：1.16.72 → 1.16.73 同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。


## [1.16.72] - 2026-12-22

### 修复：整页等比缩放改为纯 CSS（不注入任何脚本，过报告回归「无 script 标签」门）
- **根因**：`report_regression.py` 硬门要求报告 HTML 不含 `<script>`；1.16.71 的 `yaohu-desktop-fit-js` 触发 3 项失败（无 script 标签 / 嵌图后仍无 script / 通用报告无 script），且 `_strip_emoji_output()` 的空括号清理会误删 JS 中的 `()`。
- **改为纯 CSS**：`_DESKTOP_FIT_CSS` 使用 `body .page{zoom:min(1, calc(100vw / 793.7px))}`（793.7px＝210mm@96dpi），按屏宽精确等比缩放、桌面端自动封顶 1；另加 `@supports not (zoom: min(1, calc(100vw / 793.7px)))` 回退（按 392/360/340/320/280 断点给保守 zoom），老旧浏览器也能整页看全不横向滚动；移除全部 JS 注入。
- **保留**：停用 max-width 响应式重排（追加 `and (min-width:99999px)`）、`overflow-x:hidden`、viewport 允许双指放大；`_desktop_fit_lock` 对已注入样式幂等（跳过 `id="yaohu-desktop-fit"`）。
- **验证**：21 份金标 + 两案在 390/360/320px 下 `zoom=0.49137/0.453572/0.403175`、页宽严格等于视口、scrollWidth＝视口宽、无横向滚动、梅花五卦盘仍 5 列；1440px 下页宽 793.7、zoom=1；HTML 中 `<script>` 数为 0。
- **版本**：1.16.71 → 1.16.72 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。


## [1.16.71] - 2026-12-22

### 变更：手机端改为与电脑端同一 A4 版面（整页等比缩放），不再响应式重排
- **需求确认**：用户明确要求「手机端看到的报告和电脑端看到的一样」，并在三项选择中确认：**整页等比缩放**、**不允许横向滑动必须整页看全**、**全部 20 术 + 金标统一改**；可双指放大看细节。
- **实现（`scripts/libs/util/report.py` 新增 `_desktop_fit_lock()`，在 `to_html()` 末道执行）**：
  - 停用全部含 `max-width` 的响应式媒体查询（追加 `and (min-width:99999px)`，桌面/平板/手机统一走桌面样式；`@media print` 保留）；
  - 注入 `yaohu-desktop-fit` 样式：`html,body{max-width:100%;overflow-x:hidden}` + `body .page{zoom:var(--yaohu-fit-zoom,1)}`；
  - 注入 `yaohu-desktop-fit-js` 脚本：按 `vw / (210mm@96dpi=793.7px)` 计算缩放比（上限 1），在 `DOMContentLoaded / load / resize / orientationchange` 时更新 `--yaohu-fit-zoom`；手机端整页按屏宽等比缩放、不重排、不横向滚动；桌面端（≥794px）zoom=1，A4 版面保持原样；
  - viewport 更新为 `width=device-width,initial-scale=1,minimum-scale=0.25,maximum-scale=5,user-scalable=yes`，保留双指放大。
- **清理**：移除 `report_atlas.py` 中已停用的 `MOBILE_CSS` 响应式重排注入（上一版 1.16.70 方案被本版取代）；21 份 `examples/html/*.html` 全部经 `_desktop_fit_lock` 重写为同一规则。
- **产线重出**：梅花·家猫此刻状态、射覆·左手物品两份报告走 `cast.py --report-from --skeleton` 标准门重出；390 / 360 / 320px 下整页缩放落屏、无横向滚动、五卦盘保持电脑端五列；1440px 下 `.page` 仍为 794px 居中、zoom=1。
- **测试**：重写 `tests/mobile_layout_test.py`——静态契约（zoom 变量 / 停 max-width 重排 / viewport 可放大 / 末道调用）+ Playwright 实机审计（21 份金标 × 390/320 整页落屏与 1440 桌面版面不变，梅花五列盘列数=5）。
- **版本**：1.16.70 → 1.16.71 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。


## [1.16.70] - 2026-12-22

### 修复：全 20 术移动端排版适配总闸 + 梅花/射覆两案按金标以上标准重出
- **触发**：用户复核两案（梅花·家猫此刻状态 / 射覆·左手物品）指出：实际产出未逐项对照金标、内容厚度不足、手机端排版差（梅花五卦盘被裁切、七政流年矩阵挤压、合婚四柱对勘截断、金口诀四位盘右栏压成窄条）。
- **根因**：多术专属扩展的 `!important` 规则在移动端媒体查询之后再次覆盖列宽（梅花 `g5-grid` 被锁 5 列、七政 `qz-fy-row` 被锁 4 列、金口诀 `jk-vp` 被锁 2 列、大限谱被锁 4 列）；`pn-yao` 固定 22mm 无 `max-width`；合婚四柱对勘谱在 640 以下仍锁多列且 `hh5-cm-fn` 强制 nowrap。
- **移动端适配总闸（`scripts/libs/util/report_atlas.py` 新增 `MOBILE_CSS`，注入顺序在所有术法 CSS 之后）**：
  - 通用：`pan-card` 内 `.pn-yao` 改为 `width:100%` 且 `max-width:22mm`、爻线高度自适应、`svg` 等比缩放；
  - 梅花：五卦盘改为 3 列（3+2）分行、末格自动跨 2 列补满，360 以下 2 列，爻线随格宽缩放不再裁切；
  - 七政四余：流年矩阵 2/3/4/5 列均改单列行账、隐藏表头行；大限谱改 `8mm 1fr auto` 并让注文通栏；洞微限、观星稿 360 以下单列；修复 320 下 `.qz-dx-*` 溢出；
  - 金口诀：四位立盘纵向堆叠（四位在上、生克图在下），四位行改两行制（位名/大字 + 标签/说明），盘面提要与生克账单列；`jk-cap` 标题允许换行；
  - 合婚：640 以下四柱对勘谱改为单柱卡片账（左语义色条 + 行标直显 + 括注换行），消除截断；
  - 太乙：分档论证 / 事态进度三段题头与内容在 360 以下可换行不溢出。
- **金标同步**：21 份 `examples/html/*.html` 注入同一 `MOBILE_CSS` 并同步 `.pn-yao{max-width:100%}`，金标本身在 390/360/320 三档无横向溢出、无裁切。
- **实际产出重出（标准产线 `cast.py --report-from --skeleton`，门禁全开）**：
  - 梅花·家猫此刻状态：底稿按金标结构补齐原文五步（八条原文的逐句白话全部改为 `「原句」——白话` 对读，触发 `gloss/gl-row` 45 行）、扩写体用/卦象/分步/三处分歧/结论与行动，底稿汉字 12,533 → 18,706，HTML 正文 17,123 → 25,121 字（汉字 19,329；金标 02_梅花 24,664 字 / 17,627 汉字）；
  - 射覆·左手物品：12 条原文逐句白话全部重构为 `「原句」——白话` 对读（`gloss/gl-row` 47 行），底稿汉字 18,317 → 19,764，HTML 正文汉字 20,757（金标 15_射覆 16,898 汉字）；
  - 两案均通过 `fcfv_test --strict`、底稿预检、设计系统契约门、形制门，Playwright 390/360/320 三档无溢出无裁切。
- **测试**：新增 `tests/mobile_layout_test.py`（静态契约 + Playwright 可选布局审计：390/320 两档检查梅花/七政/金口诀/合婚样例与两案无横向溢出、无裁切）。
- **版本**：1.16.69 → 1.16.70 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md`）。

## [1.16.69] - 2026-12-22

### 变更：失物寻人 v4.2 金口诀式盘 / 七阶标尺 / 应期刻度牌重设计（含题头核心信号动态化）
- **触发**：用户框选 `div.sw-jk`（金口诀 · 四位五动盘整块）、`div.sw-ladder`（七级定位 · 档位标尺）、`div.sw-forecast`（应期刻度），反馈排版和设计不好，要求重新设计并具高级感、设计感，同时改底层生成代码让同术全部报告自动同规格。
- **金口诀 · 四位式盘（`scripts/libs/util/report_atlas.py` 的 `_shiwu` 1.3 + `atlas_ext/shiwu.py` `CSS_SW_V4` v4.2）**：把 `戊土（阳）` / `青龙（木，阳，吉）` 等值拆为**主名 `.sw-four-main`**（21pt 衬线，不再让 22pt 长串「青龙（木，阳，吉）」折成三行）+ **属性签 `.sw-four-meta`**（纸底小签，含「吉」转青玉、「凶」转朱砂）+ **位注 `.sw-four-note`**（底部点线分隔）；位名加前导方点，核心位/凶位方点与顶线着色（狐橙/朱砂），修复旧版四位卡宽窄不一、主字折行逼边问题。
- **动象判词账 + 断案账**：动象账 `sw-dong` 改 `8mm 26mm 1.02fr 1.24fr` 四栏（序号默认浅墨、核心狐橙/凶象朱砂；核心行暖纸底 + 2.4pt 狐橙左条 + 行内实心「本盘核心」章，源文 `← 本盘核心信号` 箭头文案收进章内不再留在句尾）；去掉嵌套 `<b><b>`；断案账 `sw-tile` 改 `30mm 1.04fr 1.2fr` 三栏并加 `01–05` 序号与 `tone-x/tone-f` 左条；小节题签 `sw4-sub` 改暖纸底（上 1pt 墨线 + 下发丝线）。
- **题头核心信号动态化（修 bug）**：`_panels` 不再硬编码「贼动（神克将）为本盘核心信号」，改为读取 `.sw-dong.core` 实际类目 + 关系生成（如「官动（神克干）」「财动（将克神）」），同步更新 `.sw-pan-jk .pan-cap span`（续盘 · 金口诀四位盘）的「为核心信号」题头，消除与正文核心行不一致。
- **七级定位 · 七阶标尺**：删除旧递增底条与 v4.1 暗墨整块两套冲突规则（此前 `[data-step]` 底块高度因选择器优先级残留，形成灰块）；改为开放刻度标尺——七列、每列左上 `01–07` 序、16.4pt 宋体档名、7.6pt 等宽分带、底部通栏 `var(--line)` 刻度轨（当前档整段狐橙、暖纸底 + 2.4pt 狐橙顶线 + 狐橙「本盘 · 41」章），`.sw-band-crit:empty` 隐藏；860 / 640 改为七行账册式列表（左序 / 中档名 + 分带 / 右现位章，当前行狐橙左条）。
- **应期刻度牌（`_forecast` 改结构 + CSS）**：空态由单条米色横条改为「期牌轨 + 观察刻度」——左 24mm 暖纸轨（19pt「期」+ 竖排「观察刻度」），右主句 9.4pt 衬线 + 括注（源文括号内提醒拆为 `.sw-fc-note`，赭金左条、7.8pt 墨灰）+ 底部无刻度空尺（发丝刻度线，不编造刻度）；题头墨印改赭金；640 轨转横排。
- **测试与验收**：`tests/render_coverage_test.py` 更新为 3 条 v4.2 断言（式盘主名/属性签/位注/核心章与列宽 CSS；影响索引账 + 阶尺现位狐橙与动态分值；应期牌四件套），全量 20 术通过；`design_system_test.py` 全绿；`examples/html/16_失物寻人.html` 重出（1,288,897 字节）；两份产线报告 `workplace/report/失物寻人_赤口_20261212.html`（1,257,633）与 `失物寻人_速喜_20261212.html`（1,259,551）走 `cast.py shiwu --report-from --skeleton` 标准门重出通过；Playwright 1280 / 768 / 390 三档核验四区无横向溢出、截图复核新排版；`design_snapshot_test --update` 仅失物寻人 hash 变化。
- **文档与蓝图**：`docs/报告视觉设计规范.md` 升 v1.91（v1.91 修订 + §7.5.45）；`docs/报告视觉设计规范.html` KPI 升 v1.91 新增 6.63；`docs/报告设计升级总方案.md` 升 v1.48（§六十一 追记 v4.2）；`design-system/blueprints/shiwu.json` `goldNotes` 追记 v4.2。
- **版本**：1.16.68 → 1.16.69 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md` / `CHANGELOG.md`）。

## [1.16.68] - 2026-12-22

### 变更：失物寻人 v4.1 四区重设计（金口诀动象判词账 / 断案账 / 影响索引账 / 七阶阶尺现位墨章）
- **触发**：用户框选失物寻人报告里的 `div.sw-dongs`（五动三条）、`div.sw-jkf`（用爻 / 旺衰 / 总断 / 事类 / 寻人五条）、`div.sw-impact`（影响权重图谱）、`div.sw-ladder`（七级定位），反馈「这些部分的排版和设计不好，需要重新设计，修改我们的代码」，要求高级感与设计感，并必须改底层生成代码让同术报告自动同规格。
- **金口诀动象判词账（`scripts/libs/util/atlas_ext/shiwu.py` 新增 `_sw_v4_jinkou` + `CSS_SW_V4` v4.1）**：`.sw-dongs` 前加小节题签 `.sw4-sub`（上墨线 + 狐橙方点 + 11pt 衬线题 + 右附标）；每条改竖排编号判词账 `counter-reset:swdong!important`，四列 `9mm 25mm minmax(0,1.06fr) minmax(0,1.22fr)`——`::before` 输出 `01/02…`、`i` 类目、`b` 关系、`p` 释义（左发丝线），`.core` 狐橙左条 2.2pt + 暖纸底、`.xiong` 朱砂左条、奇偶 `#FDFCF9` 微纸底；任意条数自动铺满，消除旧 2 列 3 项留下的空半格。
- **金口诀断案账（`.sw-jkf`）**：题签 `.sw4-sub--sw-jkf`；每条改三栏制 `28mm minmax(0,1.04fr) minmax(0,1.2fr)`——标签 / 判词 / 说明，说明左发丝线且末栏去尾空格（`padding-right:0`）；`tone-x` 朱砂、`tone-f` 狐橙；消除旧 3 列 5 项留下的空格。
- **影响总表 → 影响索引账（`.sw-impact`）**：`.sw-imp-spec` 改封面式 2 列（左 14pt 标题，右 64mm 比例条 + 大数字图例，`grid-template-areas:"top bar" "top legend"`）；分组间上 1pt 墨线；`.sw-imp-card` 改四列索引账行 `13mm 34mm minmax(0,1.02fr) minmax(0,1.16fr)`（01–14 序号 / 卡名 / 取值 / 说明），左 2.2pt 语义色条 + 隔行暖纸，`desc` 7.7pt 左发丝线。
- **七级定位 → 七阶阶尺现位墨章（`.sw-ladder`）**：旧 `data-step` 递增底条改七列等高卡（`min-height:32mm`，`counter-reset:swband` 右上输出 `01–07`，底部发丝线），档名 15pt 宋体、分带 7.8pt 等宽、说明 7.4pt；当前档 `background:var(--ink)!important` 暗墨实底白字 + `inset 0 2.4pt 0 var(--fox-deep)` 狐橙顶线，`.sw-band-cur` 狐橙底白字签；`_ladder` 与 `report_atlas._shiwu` 从 `.current` 行正则解析实际分值，题头动态输出「本盘 62 落『中平』」/「本盘 41 落『中下』」，删除硬编码 42 与「两档之间」。
- **响应式**：860 断开——四位 2 列（偶数去右线、第 3 条起去底线）、动象改编号左列 + 三段堆叠、断案账 2 列 + 说明通栏、影响规格头单列纵向 + 卡片序 / 内容堆叠、阶尺 2 列（末条通栏）；640 断开阶尺单列。
- **测试与验收**：`tests/render_coverage_test.py` 新增 2 条 v4.1 断言（动象判词账 + 断案账无留空格 / 影响索引账 + 阶尺现位墨章动态分值），全量 20 术通过；`design_system_test.py` 全绿；`examples/html/16_失物寻人.html` 经 `report_adapter.emit_from_source` 重出（1,283,509 字节）；两份产线报告 `workplace/report/失物寻人_速喜_20261212.html` / `失物寻人_赤口_20261212.html` 走 `cast.py --report-from` 标准门重出通过；`design_snapshot_test --update` 仅失物寻人 hash 变化（`5aaabbd6c19be7cb2e98`）；桌面 912 视口四组件宽 665px 无横向溢出，阶尺 7 列各 95px 等高 121px，当前档背景 `rgb(28,25,22)` 白字。
- **文档与蓝图**：`docs/报告视觉设计规范.md` 升 v1.90（v1.90 修订 + 新增 §7.5.44）；`docs/报告视觉设计规范.html` KPI 升 v1.90 并新增 6.62；`docs/报告设计升级总方案.md` 升 v1.47 并在 §六十一追记 v4.1；`design-system/blueprints/shiwu.json` 的 `goldNotes` 追记 v4.1（仍为非金标样例）。
- **版本**：1.16.67 → 1.16.68 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md` / `CHANGELOG.md`）。

## [1.16.67] - 2026-12-22

### 新增：docs/templates 补齐 15–20 六术厚解读底稿模板
- **触发**：用户要求 `docs/templates` 里的模板同步更新；该目录此前只有 01–14 的 14 份模板，缺少 `15_射覆`–`20_其他` 六术，无法按既有 14 份同规格起草底稿。
- **新增模板（6 份）**：`docs/templates/射覆_厚解读_模板.md`、`docs/templates/失物寻人_厚解读_模板.md`、`docs/templates/测字_厚解读_模板.md`、`docs/templates/相术_厚解读_模板.md`、`docs/templates/天文占_厚解读_模板.md`、`docs/templates/其他_厚解读_模板.md`——体例与既有 14 份模板同构（HTML 注释用法链 / 契约速记 / 十段骨架 / 1.x 字符画与 F 表 / 原文五步法 / 五件套 / 分歧并列 / 评级精讲 / 趋吉避凶 / 风险边界 / 附一–附六），并按各术样例保留专属必写块（射覆 1.6 起例五关、候选 A–F 六面取象；失物寻人 三术盘面 + 6 维五件套 + 七级定位；测字 十法/六法/取格 + 字体米字格 + 前后事三段；相术 〇事实表 + 三停/五官/十二宫 + 五件套①–⑤粗标签；天文占 七政落位/四余/相位 + 条文分档 + 异说谱；其他 四步检索 + 逐句白话林辞 + 两派并议 + 四层校分）。
- **v4 版式告知**：每份模板头部注明 v4 自动图鉴（五关核验谱 / 候选牌 / 维度卷页 / 法帖卡 / 事实清册 / 三停谱 / 黄道星位谱 / 林辞签等）与「底稿只写内容、不写样式，渲染器自动生成」，避免后续手填 HTML/CSS。
- **索引与文档**：`examples/骨架索引.md` 在射覆 / 失物寻人行登记模板路径，并在无盘类注明测字 / 相术 / 天文占 / 其他的模板；`docs/报告视觉设计规范.md` §7.5.43 与 `docs/报告设计升级总方案.md` §六十一补记模板同步记录；`doc_path_test` 死引用保持 0。
- **版本**：1.16.66 → 1.16.67 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md` / `CHANGELOG.md`）。

## [1.16.66] - 2026-12-22

### 修复：15–20 六术 v4 题头灰色底块（发丝格容器透出 var(--line)）
- **触发**：用户框选失物寻人报告里的 `div.sw-cap.xv-cap.xv4-cap`（三术并列 · 方位）反馈「这个灰色展示我不喜欢，重新设计下，不如没有颜色」。
- **根因**：v4 为保留发丝分栏，把 `.sw-splits / .sf-profile / .tw-tiers / .xs-organs / .qt-rates` 等栅格容器背景设为 `var(--line)`；而 `xv4-cap` 题头在 v4 基座里是 `background:transparent!important`，题头作为栅格通栏子项就透出了整行 `var(--line)` 暖灰底色。
- **修复**：`scripts/libs/util/atlas_ext/_common.py` 的 `V4_BASE_CSS` 把 `.xv4-cap` 与 `.xv4-panel > .xv4-cap` 的背景统一改为 `#fff!important`（保持下发丝线、墨方印与字号不变，不引入新色）；仅影响 v4 作用域 `body[data-xv4="1"]`，01–14 不受影响。实测六份报告全部 `.xv4-cap` 计算背景不再出现 `var(--line)` 灰底（射覆 46/46 白、失物寻人 16 个白 + 3 个维度轨暖纸、测字 25 白 + 11 个题签轨暖纸、相术 31 白 + 1 轨、天文占 21 白 + 1 轨、其他 29 白 + 9 个判词卡暖纸）。
- **验收**：六份样例重出（15: 1,225,017 / 16: 1,203,988 / 17: 1,187,086 / 18: 1,210,989 / 19: 1,199,551 / 20: 1,206,392 字节）；`report_art.audit = True`、`design_system.audit_html` 全绿、`css_clean` 死声明 0；`render_coverage_test` 全量通过；结构快照 hash 不变（DOM 未变）；版本 1.16.65 → 1.16.66 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `README.md` / `CHANGELOG.md`）。

## [1.16.65] - 2026-12-22

### 新增：15–20 六术 v4 典藏册页（共用判词账/名物笺基座 + 逐术编辑重排）
- **触发**：用户要求对 `examples/html/15_射覆.html`、`16_失物寻人.html`、`17_测字.html`、`18_相术.html`、`19_天文占.html`、`20_其他.html` 的展示做下一轮升级，学习 `案例库/html` 的纸本典藏编辑风格，做到比现版更高级、更有设计感并重点治理排版问题；同时必须改底层生成代码，确保后续同术报告自动同规格。
- **共用基座（`scripts/libs/util/atlas_ext/_common.py`）**：新增 `V4_BASE_CSS` 与 `xv4_activate / xv4_mark / xv4_caps / xv4_points / xv4_tone_of`，以 `body[data-xv4="1"]` 为作用域，仅由 15–20 六术 `CSS_V2` 追加、不进入全局 `ART_CSS`（01–14 不变）：
  - 册页框 `xv4-panel` 上 1pt 墨线 + 下 `.5pt var(--line2)`，去侧框/圆角/阴影；统一题头 `xv4-cap` 透明底 + 下墨线 + 4.8mm 墨方印 + 11pt 衬线题 + 6.2pt sans 右附标（窄屏折叠整行左对齐）。
  - **判词账**：全部 `p.source-p.point` 收敛为 `.xv4-pt`（左 30mm 轨道 = 1.8pt 语义左条 + 两位序 + 语义色标签；右 `.xv4-pk` 8.5pt 衬线 1.86 行高正文，justify + text-wrap:pretty + line-break:strict）；只有标签没有正文的点改挂 `.xv4-pt-head` 判词小标，不再产生空栏。
  - **名物笺**：`at-gloss` 改双栏发丝格三段名物笺（名 / 释 / 出处），奇数末条通栏；`gloss` 经义对读改 8.9/8.7pt、1.88 行高；全页 `text-wrap:pretty`、标题 `text-wrap:balance`、`.artb-tile` 去裁剪。
- **逐术重排（只增包裹层/语义类，不改原文数据）**：
  - 15 射覆（`shefu.py`）：1.6 起例条件核对 → 五关核验谱；候选牌 01–06 序 + 9mm 方印 + 双列六面取象账；1.5 影响总表双列编目卡；7 四鉴 2×2。
  - 16 失物寻人（`shiwu.py`）：4.x 六维 → 维度卷页（25mm 左轨 + 结论带 + 判词账）；3.x 三术合议牌 01–03；5.1 定级横匾；5.5 七阶阶尺（`data-step` 1–7 递增底条）。
  - 17 测字（`cezi.py`）：2.x 十法/六法 → 法帖卡（33mm 左题签轨 + 01–05 序）；6.x 六维 → 维度卷页；5.2 定评横匾 + 七刻标尺；7.x 对勘甲乙签；8.2 三阶时序谱。
  - 18 相术（`xiangshu.py`）：6.x 五件套四段落转判词账、题头去圈号归「结论」；事实清册双列；三停谱三栏；五官 2×2 / 十二宫双列末条通栏；两说对勘甲乙签；9.x 时间窗谱/止界账/行动帖。
  - 19 天文占（`tianwen.py`）：黄道星位谱（十二宫隔列暖纸 + 七政落位账）；四余 2×2；三阶品第谱（递增刻度条）；占辞案语义左条；异说谱；四维分值账 + 合计横匾；影响总表双列编目卡。
  - 20 其他（`qita.py`）：卦体档案 2 列牌位；四步检索谱；易林辞 → 林辞签（大序 + 吉绿凶朱左条 + 隔行暖纸）；三阶取象链谱；两派并议 2 列；四维判词账卡；四层校分 2×2。
- **样例重出与验收**：六份样例经 `report_adapter.emit_from_source` 重出（15: 1,225,017 / 16: 1,203,988 / 17: 1,187,086 / 18: 1,210,989 / 19: 1,199,551 / 20: 1,206,392 字节），`report_art.audit = True`、`design_system.audit_html` 全绿、`css_clean` 死声明 0；DOM 审计 1280/768/390 三档无横向溢出、无裁切；`render_coverage_test` 新增「15–20 六术 v4 典藏册页」19 条断言；`design_snapshot_test --update` 仅 15–20 六术 hash 变化；六术仍为样例产出（非金标），蓝图状态不变。
- **文档与版本**：`docs/报告视觉设计规范.md` 升 v1.89（v1.89 修订 + §7.5.43）；`docs/报告视觉设计规范.html` KPI 升 v1.89 并新增 6.61；`docs/报告设计升级总方案.md` 升 v1.46 并新增 §六十一；六术蓝图 `goldNotes` 追记 v4；版本 1.16.64 → 1.16.65 全同步（`VERSION` / `pyproject.toml` / `CITATION.cff` / `mcp_server.py` / `api_server.py` / `CLAUDE.md` / `CHANGELOG.md`）。

### 变更：15–20 六术报告版式与字号统一（v4 底层自动生效）
- 所有后续同术报告由 `atlas_ext/<slug>.py` 自动执行 v4（`data-xv4="1"` + `CSS_<XX>_V4`），无需手工套用；旧版 `xxx-cap / xxx-panel` 样式继续保留以兼容历史底稿与 v3 断言。

## [1.16.64] - 2026-12-22

### 变更：examples 精简为每术法 1 对金标（20 底稿 + 21 HTML），技能体积净减少约 47 MB
- **触发**：用户要求压缩技能体积，按每个术法挑出内容最优的 1 份厚解读底稿与 1 份 HTML 作为金标案例，其余文件在已备份后删除。
- **选样口径与结果**：按「fcfv --strict 通过 + 当前预检通过 + 配套 HTML 可对应」为门槛，用盘面总表 F 行数、结论数、检索留痕、章节数、表格行数、字节数六维综合评分定案：
  - **03 小六壬 → 爻狐交付**（大安 / 食指根部（寅位））、**04 大六壬 → 生意成交**（甲子旬 / 旬空戌亥）、**05 奇门 → 求职面试**（阳遁七局中元）：综合评分显著高于原 12-12 通用样例，主金标底稿与 HTML 按当前渲染重出（`03_小六壬.html` / `04_大六壬.html` / `05_奇门.html`）。
  - 其余 17 术保留原主金标：01 六爻（0.930 > 变体最高 0.892）、02 梅花（变体最高仅 +0.9%，且内部自指问事；平手保留主金标）、06 八字（变体「坤造样例」现役预检 1.8 大运表契约未过，不合格）、09 金口诀（0.964 > 失物 0.953）、14 合婚（1.000 为本组最优）；07/08/10–13/15–20 无同题厚解读变体。
- **examples 精简**：删除 36 份非金标 HTML（HTML 目录 70.9 MB → 25.8 MB，减 45.1 MB）与 `examples/厚解读_variants/` 全部 41 份底稿（3.4 MB，其中 1.1 MB 作为测试夹具迁入 `tests/fixtures/`，净减 2.3 MB；目录已移除）；保留 `examples/厚解读/` 20 份主金标底稿（1.5 MB）与 `examples/html/` 20 术主金标 + `07_紫薇02样例.html`（与 `07_紫微.html` 字节一致，按 CLAUDE 规则保留双金标）共 21 份。
- **测试夹具**：被 `render_coverage_test` 专项断言引用的 12 份变体底稿迁入 `tests/fixtures/`（约 1.1 MB），测试路径改指 fixtures；随 03/04/05 金标换案更新 2 条主样张数值断言（小六壬落宫大安 / 大六壬旬首甲子·旬空戌亥·空亡 1 传）。
- **文档与蓝图**：9 份文档中指向已删文件的路径统一改为 `〈已归档〉` 标注（`doc_path_test` 死引用 0）；`docs/报告视觉设计规范.md` 升 v1.88（金标清单重写为 20 术 1 对 + v1.88 修订行）；`design-system/blueprints/*.json` 的 golds / goldSources / samples 收敛为现存金标，`validate_design_system.py` 冻结口径由「至少两份金标」改为「至少一份金标」；`design_system/baselines/render_snapshots.json` 同步小六壬 / 大六壬 / 奇门三术新基线。
- **验收**：`render_coverage_test` 全绿、`design_snapshot_test` 20 术一致、`design_system_test` 全绿、`doc_path_test` 死引用 0、`pan_manifest_test` / `draft_preflight_test` / `zeri_preflight_test` 全绿；版本 1.16.63 → 1.16.64 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.63] - 2026-12-22

### 修复：合婚 1.1 盘图骨架生成器与解析器格式不一致
- **触发**：用户对比 `合婚_2001男2004女_报告.html` 与样例 `14_合婚02/03.*.html`，指出四柱盘差距过大——本次报告 1.1 只识出月柱、日柱两对，缺时柱、日主/生肖/纳音三行、六维六格与合计横匾。
- **根因**：`pan_manifest._art_hehun`（骨架生成器）输出「年柱｜月柱｜日柱｜时柱」四列横排 + 男/女两行；而 `report_adapter._compare_block`（1.1 解析器）只认「行=柱位/项，列=男/女」的两列纵排模板。四列被当成三列处理后，四柱被误读成「月柱/日柱」两对，且骨架缺三行对看、六维行、合计与脚注。
- **修复**：
  - **骨架生成器（`scripts/libs/util/pan_manifest.py` `_art_hehun`）**：改为输出模板同构的两列纵排——男女各四柱（年/月/日/时）＋三行对看（日主/生肖/纳音）＋两行六维（生肖/日主/夫妻宫、纳音/全盘/互补）＋合计行＋读法/符号/F 对照脚注；每行显示宽度 ≤64，带 F 编号对照；生时未给时按午时并给时柱标「假」与假定符号（`hehun.py` 返回私有 `_时柱已知`，不进 F 表/覆盖率口径）。
  - **解析器兜底（`scripts/libs/util/report_adapter.py` `_compare_block`）**：识别旧四列横排骨架（首行年柱/月柱/日柱/时柱 + 男行/女行），自动转置为年/月/日/时四柱两列对照，避免旧稿再被静默误读成两对。
- **测试（`tests/pan_manifest_test.py`）**：新增合婚骨架用例（20 行）与 `check_hehun_art_and_legacy()`——断言生成器输出被解析为 `kind=compare`、4 柱 + 3 行对看 + 2 行六维 + 合计共 10 行；断言旧四列横排兜底转置为 4 柱；实跑全绿。另以生成器产出的 1.1 盘图替换本报告底稿做端到端重渲染验证：`.hhv-pan` 产出 8 张立牌、3 行对看、6 维六格、合计与 4 格逐柱关系带，形制门通过。
- **文档与版本**：`docs/templates/合婚_厚解读_模板.md` 顶部用法注明 1.1 新骨架口径与旧格式兜底；版本 1.16.62 → 1.16.63 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.62] - 2026-12-22

### 合婚两份实测案例归档 + 底稿模板固化（`docs/templates` / `docs` / `examples` 同步）
- **触发**：用户要求把 `workplace/report/合婚_案例01_1987男1989女_报告.{html,md}`、`合婚_案例02_1993男1995女_报告.{html,md}` 四份产出归档到 `examples/`，并同步更新 `docs/templates` 与 `docs/` 相关文件。
- **实测案例归档（非金标、字节冻结，SHA-256 入档）**：
  - `examples/html/14_合婚02_1987男1989女.html`（1,368,733 字节，SHA-256 `92d69897c1fc637646c63fde2fd9df376725ede5f2df71f8bd0ac16d780d2ef2`）＋ `examples/厚解读_variants/14_合婚_1987男1989女_报告.md`（52,531 字节，SHA-256 `0b4f876146c4ecde8cc9480d59a5b08d731da084e140ce4128dbac5d28c4c478`）＋ 底稿 `examples/厚解读_variants/14_合婚_1987男1989女_厚解读.md`（60,450 字节，SHA-256 `cc6439f474c3cc70232b3f91847c91ed8f839cb5df1dee61fe65be70696bce89`）——男 1987-11-03 辰时 / 女 1989-06-18 申时（时柱已给，四柱全比，对勘谱 4 列）；六维合计 12 分，脚本判「上婚（大吉）」，七级评级上上；
  - `examples/html/14_合婚03_1993男1995女.html`（1,365,046 字节，SHA-256 `0286a654f1619d11da5812ca886e6fcc358be96fc9dc52127fb1fee9ecfdf543`）＋ `examples/厚解读_variants/14_合婚_1993男1995女_报告.md`（49,869 字节，SHA-256 `07feb8bdce8442861a60fa563ce499d70eed4e53fd0da2876fded325ff7fc10f`）＋ 底稿 `examples/厚解读_variants/14_合婚_1993男1995女_厚解读.md`（56,956 字节，SHA-256 `39d012d3d169de68cefcc1645be86bbe55bf30ff11802c2e360e80da3556b68a`）——男 1993-02-09 / 女 1995-10-26（时柱按午时假定、降级不比，对勘谱 3 列）；六维合计 6 分，脚本判「中婚（吉）」，七级评级中上。
  - 两案均走标准产线（`cast.py hehun --manifest` → 厚解读底稿 → `cast.py hehun --report-from --skeleton`）并过 `fcfv --strict`（含骨架对拍）、合婚 v5.3 形制门、`report_art.audit` / `design_system.audit_html` 全绿、`css_clean` 死声明 0；§2 盘面解读六节三段式满配（`verdict-card ×6 / hh5-pt ×12`）。
- **底稿模板**：新增 `docs/templates/合婚_厚解读_模板.md`——完整用法链（`--manifest` → 填模板 → `fcfv --strict --manifest` → `--report-from --skeleton`）、契约速记（16 段骨架、1.1–1.6 表、**§2 盘面解读 2.1–2.6 每节三段式硬契约**、③ 原文五步 ≥6 条、④ 评级层次精讲、⑤ 四则分歧、⑥ 六维五件套、⑦ 确定性三类、⑧ 时间节奏、⑨ 行动、⑩ 边界、附一–附六）、全部可变盘面值 `{{…}}` 占位；注明 v5 数字口径（年份/日期/序号阿拉伯数字，评分数字自动退场）与「§2 缺粗标签会被形制门拒出报告」。
- **文档与蓝图**：`docs/八字命理.md` 末尾新增「合婚实测案例归档与底稿模板（v1.16.62，2026-12-22）」；`examples/骨架索引.md` 合婚行追注模板；`design-system/blueprints/hehun.json` samples 登记 3 份（基座 `14_合婚.html` + 两份实测归档），status 仍 `draft-pending-migration`（非金标）；`docs/报告视觉设计规范.md` 升 v1.87（v1.87 修订 + §7.5.42 + 非金标样例清单追注）、`docs/报告视觉设计规范.html` KPI 升 v1.87 并新增 6.60；《报告设计升级总方案》升 v1.45 并新增 §六十。
- **验收**：归档文件 SHA-256 与源逐字节一致；`doc_path_test.py` 死引用 0；`design_snapshot_test` 全绿（未动渲染）；`design_system_test` / `render_coverage_test` 全绿；版本 1.16.61 → 1.16.62 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.61] - 2026-12-21

### 合婚 v5.3：四柱逐柱对勘谱重设计 + 盘面解读合规硬门（底层代码级）
- **触发**：用户框选 `.hh-compare`（四柱逐柱比对）与 `section.hh-pos`（两张盘各自的底子），指出比对图「重新设计，做得很不喜欢，排版也很不喜欢」，并严厉指出 §2 盘面解读与厚解读底稿「根本没有合规、正常地产出」，要求改底层代码让后续产出自动同规格。
- **1.4 四柱逐柱比对 → 对勘谱（`atlas_ext/hehun.py` 新增 `_hh_v5_compare / _hh_v5_cm_relrow / _hh_v5_cm_zhinote` + `CSS_HH_V5` 重写 1.4 段）**：由三/四张独立竖卡改为「左轨行标 × 柱位列」六行对齐网格——左轨 19mm（柱位 / 男柱 / 女柱 / 干关系 / 支关系 / 判词，青玉·狐橙·朱砂方点）；列宽 `19mm repeat(N,minmax(0,1fr))`，行高 `--cm-rows:10.5mm 16mm 16mm 12mm 11mm 14mm`，1px 发丝格；列头 = 两位序 `01` + 12pt 衬线柱名 + 右对齐副注（两家出身 / 父母环境 / 夫妻宫 / 晚景默契；假定柱改赭金「假」签）；原 `.hh-cm-pair` 拆为 `.hh5-cm-gz--m / --f` 男/女两行（青玉/狐橙浅底 + 4.8mm 实心「男/女」方标 + 20pt 五行着色 `hhv4-wx--*` 干支）；干/支关系改「主判语 + 括注小字」（`.hh5-cm-tx` 内 `.hh5-cm-fn` 6.5pt 墨灰，支关系括注自动拆出、`text-wrap:balance` 均衡换行，消除「无恩之刑（二刑）」半截折行）；判词方章 9.4pt 描边；`data-cm-cols` 支持 1–4 柱，860 / 640 两档响应式。
- **② 盘面解读合规（底稿 + 渲染）**：两份实测底稿 `workplace/drafts/合婚_案例01/02_..._厚解读.md` 的 2.1–2.6 按 `examples/厚解读/14_合婚_厚解读.md` 重写为三段式（`**术语解读**：` / `**白话**：说人话——…` / `**这条要提醒的地方**｜**这条给的做法**：`，全带 `依 F##`）；渲染出 `article.verdict-card`（`.vc-head` 术语解读结论 10.6pt 衬线 + `.vc-body` 内 `p.source-p.point.hh5-pt`，走 32mm 标签列判词账）。两例各 6 节满配（`verdict-card ×6 / vc-conclusion ×6 / hh5-pt ×12`）。
- **形制门新增合婚 v5.3 硬门（`report_adapter._gate_structure`）**：① 正文须含 `data-hh-v5="1"` 与 `hh5-compare / hh5-cm-rail / hh5-cm-gz--m / hh5-cm-gz--f / hh5-cm-tx / hh5-total / hh5-pt` 全部 v5.3 图鉴类；② 逐节校验 `section.hh-pos`，任一节缺 `verdict-card` / `vc-conclusion` / `hh5-pt` 即抛 `ReportGateError` 点名节号拒绝出报告（反例裸段底稿实测被拦「第 1–6 节未按三段式渲染」，样例与两例报告通过）。
- **测试与验收**：`tests/render_coverage_test.py` 新增 2 条 v5.3 断言（对勘谱六行行标 / 男女分行 / 序 / 副注 / 五行干支各 6 字 / 支关系行 / 判词方章 / 无旧 pair；六节 hh-pos 均含 `verdict-card .vc-head` 与 `.p-label + .hh5-pk`）；重出 `examples/html/14_合婚.html`（1,387,702 字节，CSS 844,474 字符 `c3d78100ba6d`）；`report_art.audit` / `design_system.audit_html` / `css_clean.scan` 死声明 0 全绿；`design_snapshot_test --update` 仅合婚 hash 变化；两份 workplace 报告走 `cast.py hehun --report-from --skeleton` 标准门重出。
- **文档与版本**：规范 md 升 v1.86（v1.86 修订 + §7.5.41）、规范 HTML KPI 升 v1.86 新增 6.59、《报告设计升级总方案》升 v1.44 新增 §五十九；`components.json`（`hehun-compare` 新增 v5.3 部件与说明、`hehun-pos` 说明追记）与 `blueprints/hehun.json` goldNotes 同步；版本 1.16.60 → 1.16.61 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.60] - 2026-12-21

### 修复：合婚标准产线（`cast.py hehun --report-from`）两处别名误判
- **复现**：按技能标准产线生成两份合婚报告时，`cast.py hehun` 将 CLI 名称映射为 `八字合婚`，触发两处按子串匹配的旧逻辑：①`draft_preflight.profile_of` 先命中 `八字` 模板预检，要求合婚底稿具备「命主概要 / 用神体系 / 大运」等八字结构而拒绝出报告；②`report_adapter._chart_from_code` 先命中 `"八字" in sf` 走 `pillar` 盘式，导致 1.1 两造对照被错画成旧 `chart-cols` 而非 `pn-compare`+`hhv4-pan` 双盘。
- **修复**：`scripts/libs/util/draft_preflight.py` `profile_of` 对含「合婚」或 `hehun / bazihehun` 的术法直接返回 `None`（合婚不使用八字底稿模板预检，由 `fcfv --strict` + 骨架对拍 + 形制门守护）；`scripts/libs/util/report_adapter.py` `_chart_from_code` 先判 `"合婚" in sf` 走 `compare`，再判 `"八字"`。
- **实测两例**（均走 `cast.py hehun --manifest` → 厚解读底稿 → `cast.py hehun --report-from --skeleton` 标准门）：
  - `workplace/report/合婚_案例01_1987男1989女_报告.html`（男 1987-11-03 辰时 / 女 1989-06-18 申时，时柱已给；上婚大吉）；
  - `workplace/report/合婚_案例02_1993男1995女_报告.html`（男 1993-02-09 / 女 1995-10-26，时柱假定降级；中婚吉）。
  - 两例均通过 fcfv `--strict`（含骨架对拍）、`report_art.audit`、`design_system.audit_html`、`css_clean`（死声明 0）与形制门；盘图/五件套/判词账/六鉴/2026 历书等 30+ 组件齐全，`hhv4-pan` 正确生成。
- **版本**：1.16.59 → 1.16.60 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.59] - 2026-12-21

### 合婚 v5.2 字号回收 + 全报告判词点统一（底层代码级）
- **触发**：用户继续框选两处合计栏、口径冲突首则与两段 `p.source-p.point`，指出「这些字体太大了」「文字排版不好看……不能变成这样的吗」——要求缩小字号并用统一版式呈现全部判词段。
- **字号整体回收（`CSS_HH_V5` 就地调值，保留 !important 级联）**：合计横匾判词 26→18pt、评印 10.4→8.8mm、六维计数 16→12.6pt；六维合计判定 19→15pt；口径冲突标题 15→12pt、冲突序 12.4→10.2pt、陈述 9.8→8.8pt、判定词 11.6→10pt、裁印 5→4.4mm；判词账正文 9→8.5pt、标签 9.4→8.8pt、标签列 36→32mm；题头 12→11pt、印 5.2→4.8mm；四柱谱干支 22→20pt、柱名 14→12pt；两造底色日主 20→16.5pt；六维关系 10.2→9.2pt；六维一句话 10.4→9.2pt；四维/三鉴/五年历书/摩擦点/品第谱/读图三则同步一档下调；移动端判词 22→17pt。
- **全报告判词点统一（`_hh_v5_points` 改全局调用 + 强选择器）**：83 处 `p.source-p.point`（含 `.hh-classic` 原文依据、`.hh-suite` 层次精讲、`.hh-pos`、`.hh-verdict`、`.hh-argue`）全部包成 `span.hh5-pk` 并用统一网格（32mm 标签列 + 两位序 + 右栏正文）；用 `body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt` 压过旧 `.hh-classic` 规则，去掉「套到本盘」等米色行内标签盒；补 `.verdict-card / .hh-panel { counter-reset:hhpt }` 让每组重新从 01 计数；正文 8.5pt、两端对齐、`text-wrap:pretty` / `line-break:strict`，加粗降为 700；语义标签色扩展至全文（白话青玉 / 反例朱砂 / 落到你·提醒·套到本盘赭金 / 依据·原文·怎么读墨灰）。
- **读图三则符号行**：说明按句号拆为 `.hh5-lg-sent` 独立短行（3 句 3 行），消除「不参/与」跨行断词。
- **测试与验收**：`render_coverage_test.py` v5.1 断言补 `hh5-lg-sent ≥3`、`p.source-p.point` 100% 带 `hh5-pt` 与 `hh5-pk`、`.hh-classic p.hh5-pt .hh5-pk` 存在；重出 `examples/html/14_合婚.html`（1,377,631 字节，CSS 836,113 字符 `81075f888a63`）；`report_art.audit` / `design_system.audit_html` / `css_clean.scan`（死声明 0）全绿；`design_snapshot_test --update` 仅合婚 hash 变化。
- **文档与版本**：规范 md 升 v1.85（v1.85 修订 + §7.5.40）、规范 HTML KPI 升 v1.85 并新增 6.58、《报告设计升级总方案》升 v1.43 并新增 §五十八；版本 1.16.58 → 1.16.59 全同步。

## [1.16.58] - 2026-12-21

### 合婚 v5.1 定向精修：口径冲突四则对勘簿 / 合计横匾 / 读图三则（底层代码级）
- **触发**：用户在合婚报告上继续框选 `.hh-clash`、`.hhv-total` 与读法段落 `p.hh-lg-v`，指出「这两个图需要重新设计」「图里的文字 p 换行了这种很丑」「不够高级、排版很差」，要求继续改底层生成代码让后续同规格。
- **1.6 口径冲突改「四则对勘簿」（`_hh_v5_clash` + CSS）**：由 2×2 窄卡改单列四则对勘，每则左轨 27mm「冲突 01」朱砂序号 + 「口径冲突」细框章；右栏大标题 15pt 衬线 + 并排双栏对质（青玉/朱砂 1.4pt 左竖线 + 小方点 `一边说 / 另一边说`，判定词 11.6pt 着色，`持平` 归赭金）+ 暖纸朱批带（狐橙 2pt 左缘 + 5mm 实底「裁」印 + 本报告处理）；顺手修掉跨节点漏网数据：`夫妻宫维判 0（同肖）→ 持平（同肖）`（`<b>0</b>` 加 `hh5-mid`），`盘面数据 里有 → 盘面数据里有`；副标改「四处口径冲突 —— 一边说 / 另一边说 / 本报告怎么处理」。
- **1.1 合计栏改「评定横匾」（`_hh_v5_total` + CSS）**：原 `hhv4-total` 未命中 `.hhv4-total-in` 导致仅 31px 裸行、内容压扁——重建为暖纸横匾：10.4mm 狐橙实底「评」斜印 + 上下墨线 + 26pt 衬线判词 + 右侧六维三计数（大号数字 + 语义色方点 + 竖发丝线）；`em.hhv4-tc` 保留并重排为计数容器，移动端自动换行。
- **1.1 盘图读法改「读图三则」（`_legend` 重写 + CSS）**：去掉长段落与媒介自述（「网页图版 · 两造合婚双盘…上列盘图为盘面骨架」及重复图下脚注）；读法 = 短导语正文（2 行、两端对齐 + `text-wrap:pretty` / `line-break:strict`）+ 2×2 图版导览（两造 / 中轴 / 对看 / 底栏）；符号 = 7mm 赭金细框「假」印 + 说明；本术要点 = 2×2 键值账（年柱 / 月柱 / 日柱 / 六维），彻底消除长 `p` 换行与孤行。
- **测试与验收**：`tests/render_coverage_test.py` 新增 1 条 v5.1 断言（横匾 / 对勘簿 / 读图三则 / 无 `0` 残值与媒介自述）；重出 `examples/html/14_合婚.html`（1,374,671 字节，CSS 835,292 字符 `1fba8f72188b`）；`report_art.audit` / `design_system.audit_html` / `css_clean.scan`（死声明 0）全绿；390px / 768px 无页面横向溢出；`design_snapshot_test --update` 仅合婚 hash 变化。
- **文档与版本**：规范 md 升 v1.84（v1.84 修订 + §7.5.39）、规范 HTML KPI 升 v1.84 并新增 6.57、《报告设计升级总方案》升 v1.42 并新增 §五十七；`components.json` / `blueprints/hehun.json` 追记 v5.1；版本 1.16.57 → 1.16.58 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.57] - 2026-12-21

### 合婚 v5 纸本典藏重排：阿拉伯年份/序号 + 高端编辑版式（底层代码级）
- **触发**：用户框选合婚报告 `hh-total / hh-pillars / hh-notes / hh-dims / hh-six / hh-argue / hh-cross / hh-cert / hh-years / hh-triggers / hh-ranks` 等处，指出设计感不足、排版差，且反对年份写成「二〇二六」式汉字数字，明确「不如 2026 这种」；要求改底层代码，保证后续合婚报告自动同规格。
- **数字口径回调（`_hh_v4_text` 改进）**：用 `_hh_v5_numfmt` 替换原全量 `_hh_cn_text`——年份 / 区间 / 序号 / 分节号 / 日期保留阿拉伯数字（`2026`、`2026–2030`、`01`、`1.1`、`1990年5月15日`），只清评分数字：`26 分判弱 → 偏弱`、`48 分判中和 → 中和`、`总分 N 分 → 综合评定`、`N 分 →`、`判 0（同肖）→ 判同肖（持平）`；`总分与等级 → 综合评定`、`六维原始分 → 六维评鉴`、`旺衰分 → 旺衰`、`净分 → 净算`；修正「本盘 的 / 报告 的 / 依原文 5630」等粘连空格与残引。
- **v5 重排（`hehun.py` 追加 `_hh_v5*` 与 `CSS_HH_V5`，在 `polish` 末尾 `_hh_v4` 之后调用，仅合婚注入、幂等 `body[data-hh-v5="1"]`）**：
  - 题头统一：墨方印（`xv-seal` 5.2mm 实心）+ 12pt 衬线题 + 0.5pt 墨线，副标右对齐；面板统一去左右侧框、上下墨线；修复 `hhv4-stamp` 被旧高特异性规则染成「字与底色同色」而不可见的级联 bug。
  - 1.1 双盘：隐藏盘内重复图注 `.xv-foot`；男/女四柱青玉/狐橙 1.4pt 顶线 + 20pt 五行着色干支 + 时柱「假」角签；信息行两侧对齐、中心窄标；六维影响条 2pt 语义顶线 + 14pt 判词；合计栏改 19pt 判词 + 狐橙方点 + 右侧 `2 吉 · 3 平 · 1 凶`。
  - 1.2 两造底色：解析为左右双谱（男/女 5.4mm 方印 + 20pt 日主大字 + 旺衰签 + 喜/忌/纳音/生肖 2×2 账），关键结构改全宽批注行；解析失败回退原行样式。
  - 1.2 四柱全量谱：01–04 两位序 + 14pt 柱名 + 发丝分栏 + 性别方印 + 主星/藏干小签。
  - 1.3 六维评鉴：01–06 序 + 描边方章 + 1.8pt 语义顶线；合览条改 `2 吉 / 3 平 / 1 凶` 大号计数 + 三色方点；合计栏统一狐橙方点 + 19pt 判词（修正原 `.hhv4-dim-total-in` 选择器未命中导致旧样式残留）。
  - 4.2 品第谱：改六阶阶梯图（等宽栏 + 底部 7→22mm 递增阶梯条），本档狐橙实底条 + 实底「本盘落此档」章；题头改「品第谱 · 六阶评级」，清「七级评级」。
  - 4.3 六维一句话：01–06 序 + 描边方章，改 CSS Grid 三列头 + 全宽正文/依据，去掉绝对定位重叠。
  - 5.1 三法并列：隐藏嵌套重复题头，三栏发丝格；「逐句落到本盘」改 36mm 标签列判词账（两位序 + 狐橙标题）；同步 reflow `hh-pos / hh-verdict` 判词点（内容包进 `span.hh5-pk` 避免 p 内 div 被浏览器拆行），去掉旧 `::before` 色块并保留各语义标签色。
  - 四维交叉验证：01–04 序 + 描边判定签 + 18mm 三轨台账 + 语义顶线；确定性三档改竖排细框方章（确定/存疑/冲突）+ 同色衬线证词标题。
  - 8.1 婚事窗口：`2026–2030` 五年历书（五行眉批 + 17pt 阿拉伯年份 + 干支 + 男/女喜忌分行 + 观察点置底），按观察点自动标 `hh5-yr--good/bad/mid`（较宜年份狐橙顶线与年份）；旧底稿汉字年份自动回落阿拉伯。
  - 8.2 摩擦观察点：01–03 两位朱砂方框序 + 10.8pt 衬线题 + 朱砂关键词；1.1 盘图读法三行与题头左缘对齐。
  - 响应式：860 / 640 / 480 三档（双盘单列、六维 2→1 列、六卡单列、历书 3→2→1 列、阶梯 3→2 列、判词账单列）；390px 无横向溢出。
- **契约与测试**：`components.json` 同步 hehun-pan / legend / pillars / notes / dims / compare / six / three / argue / cross / cert / years / triggers / ranks 的 v5 可选部件与说明（hehun-notes 必需部件收口为 `hh-cap`）；`blueprints/hehun.json` goldNotes 追记 v5；`tests/render_coverage_test.py` 将原「零阿拉伯数字」断言改为 v5 数字口径断言（保留 2026/2030/1990年5月15日、去汉字年份与评分数字）并新增 v5 结构断言；`tests/design_snapshot_test.py` 结构 hash 归一化兼容阿拉伯日期时间，重写基线快照（合婚结构变化 + 太乙日期时间归一化口径同步，其余 18 术 hash 不变）。
- **样例与文档**：重出 `examples/html/14_合婚.html`（1,359,553 字节，CSS 820,873 字符 `64c47fb88452`）；规范 md 升 v1.83（v1.83 修订 + §7.5.38）；规范 HTML KPI 升 v1.83 并新增 6.56；《报告设计升级总方案》升 v1.41 并新增 §五十六。
- **验收**：`report_art.audit` / `design_system.audit_html` / `css_clean.scan`（死声明 0）/ `_gate_structure` 全绿；`render_coverage_test` / `design_snapshot_test` / `report_regression` / `doc_path_test` / `design_system_test` / `architecture_test` 通过。
- **版本**：1.16.56 → 1.16.57 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.56] - 2026-12-21

### 合婚 v4 去数值化与典藏图鉴重设计（底层代码级）
- **触发**：用户指出 `examples/html/14_合婚.html` 出现大量脚本输出数字（`+2/−2/26 分/2 分`），要求用户版看到文字产出，并继续升级图鉴设计感；标准为改底层代码、未来合婚报告自动同规格。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/hehun.py` 追加 `_hh_v4` 与 `CSS_HH_V4`，仅合婚注入、幂等 `data-hhv4`）**：
  - 去数值化文字层：`_hh_sem_text` 把评分正负号/分值按语境转「吉 / 小吉 / 平 / 小凶 / 凶」与「净得小吉 / 两相抵消 / 综合评定 / 偏弱 / 中和」等白话，并清理「计分 / 函数」口径；`_hh_cn_text` 把可见文字剩余阿拉伯数字按语境转汉字（日期时间 / 年份 / 区间 / 序号 / 分节号），跳过 style/script/code/pre；本样例可见文字 `[0-9+＋−]` 命中 0。
  - 图鉴重设计：1.1 双盘（五行着色四柱 + 十神签 + 逐柱关系带 + 定性六维 + 综合评定）、1.2 四柱全量谱（主星/藏干签）、1.3 六维评鉴（定性方章 + 六维合览 + 综合评定）、1.4 逐柱校勘（本柱判词方章）、4.2 六阶阶梯品第谱、4.3 六维一句话吉平凶着色、1.6 对勘双栏、1.5 影响签条。
- **契约与测试**：`design-system/registry/components.json` 更新 hehun-pan/pillars/dims/compare/ranks/why/six/clash/impact parts 与 notes；`blueprints/hehun.json` goldNotes 追记 v4；`tests/render_coverage_test.py` 更新 v3 分尺断言并新增 8 条 v4 断言。
- **样例与文档**：重出 `examples/html/14_合婚.html`（1,290,944 字节，CSS 754,390 字符 `9e717f183d0c`）；规范 md 升 v1.82（v1.82 修订 + §7.5.37 + 样例统计）、规范 HTML KPI 升 v1.82 并新增 6.55；《报告设计升级总方案》升 v1.40 并新增 §五十五。
- **验收**：`report_art.audit` / `design_system.audit_html` / `css_clean.scan`（死声明 0）/ `_gate_structure` 全绿；`render_coverage_test` / `design_snapshot_test` / `report_regression` / `doc_path_test` / `design_system_test` 通过。
- **版本**：1.16.55 → 1.16.56 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.55] - 2026-12-21

### 太乙神数两份实测案例归档 + 底稿模板固化 + Docs 同步
- **触发**：用户要求把 `workplace/report/太乙_20250320.{html,md}`、`太乙_20270815.{html,md}` 四份产出归档到 `examples/`，并更新 `docs/templates` 与 `docs/` 相关文件。
- **实测案例归档（非金标，字节冻结）**：
  - `examples/html/13_太乙神数02_20250320.html`（1,309,357 字节，SHA-256 `01c47cfa226eba57077ad049039c480018103e05b7a4047a3a72e6c68d88a4ff`）＋ `examples/厚解读_variants/13_太乙神数_20250320_报告.md`（95,915 字节，SHA-256 `bb022f548f48948b436524321ea9e5aee2ad65560c103e647a1d515e2e966448`）——2025-03-20 10:00，阳遁五十四局，太乙落午（死），主算三十八 / 客算二十四 / 定算九，七格命中 迫关囚格，主方四十六（中下）/ 客方八（大凶）；
  - `examples/html/13_太乙神数03_20270815.html`（1,306,442 字节，SHA-256 `bba2898cb5493e3c57517960ea8124c7c39c543a502a66a23da50e55f2dd38c2`）＋ `examples/厚解读_variants/13_太乙神数_20270815_报告.md`（93,285 字节，SHA-256 `beb100d42dd325ba18ce591f14147b812741c8b6a51c8d3e1b48de1fdb6de040`）——2027-08-15 15:30，阳遁五十六局，太乙落艮（囚），主算十五 / 客算三十四 / 定算十，七格命中 迫，主方十八（大凶）/ 客方六十四（中平）。
  - 两案均由 `cast.py taiyi --manifest` → 厚解读底稿 → `cast.py taiyi --report-from` 标准产线产出，过 `fcfv --strict`、形制门、`report_art.audit` / `design_system.audit_html` 全绿、可见文字零阿拉伯数字、`css_clean` 死声明 0；固定图鉴组件数量一致，变长内容（影响卡 155/153、七格命中 4/1）均由专用组件承载，无 `at-dossiers` / `at-mosaic` 兜底外观。
- **底稿模板**：新增 `docs/templates/太乙_厚解读_模板.md`（563 行）——写作流程（manifest → 填模板 → `tests/fcfv_test.py … --strict --manifest …` → `--report-from`）、契约速记（十段骨架、1.1 十六宫字符画 + 图后三行、1.2 八列 F 表按骨架 152–155 行逐行复制、2.1–2.3 盘面表、5.1/5.2/5.3 评级三层精讲与客方扣分构成、模块 A–E、原文五步 ≥4、7–10 段、附一–附六）、全部可变盘面值改 `{{…}}` 占位；注明底稿可用阿拉伯数字，进入太乙 v5 后 HTML 可见文字统一转汉字。
- **文档与蓝图**：`docs/太乙神数.md` 新增「实测案例归档与底稿模板（v1.16.55）」；`examples/骨架索引.md` 太乙行追注模板；`design-system/blueprints/taiyi.json` samples 登记 3 份（基座 + 两实测归档）；`docs/报告视觉设计规范.md` 升 v1.81（v1.81 修订 + §7.5.36 + 非金标样例清单追注 + 修订链）、`docs/报告视觉设计规范.html` KPI 升 v1.81 并新增 6.54、`docs/报告设计升级总方案.md` 升 v1.39 并新增 §五十四。
- **验收**：四份归档文件 SHA-256 与源逐字节一致；`doc_path_test.py` 死引用 0；两案 `report_art.audit` / `design_system.audit_html` 全绿。
- **版本**：1.16.54 → 1.16.55 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.54] - 2026-12-21

### 太乙神数 v5 汉字典藏：全报告可见文字零阿拉伯数字（底层代码级）
- **触发**：用户先追问图中数字含义，随后明确「我不想要数字」，再次框选太乙报告 16 类图鉴 + 段落/标题/确定性标注，要求整体重设计、新内容不乱、以后再次出太乙报告自动同规格。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/taiyi.py` 追加 v5 汉字典藏层：`_cn_int/_cn_text/_palace_norm/_ty_v5_chrome/_ty_v5_text` + `CSS_TY_V5`，`polish` 末尾 `_ty_v4` 之后调用、仅太乙报告注入）**：
  - **全报告可见文字零阿拉伯数字**：扫描 `body` 下全部文本节点（跳过 style/script/code/pre），按语境转汉字数字——日期时间（`2026-12-12 17:24` → 二〇二六年十二月十二日十七时二十四分）、分节号（`7.3` → 七·三）、区间（`1-72` → 一至七十二）、阈值（`>80` → 八十以上）、大小比较（`16 > 3` → 十六大于三）、乘式（`3×3` → 三乘三）、圈号（①②→一、二、）、大数（`10155943` → 一千零一十五万五千九百四十三）与常规整数/小数；`①–⑳` 同转汉字。
  - **宫位数字去码**：`艮3`→`艮宫`、`3（艮，东北）`→`艮宫（东北）`、`落宫 3（艮）`→`落艮宫`；九宫盘格头统一为巽宫/离宫/坤宫/震宫/中宫/兑宫/艮宫/坎宫/乾宫（缺位格同步「震宫 · 本盘未列」）。
  - **图表重设计配合**：主客定算大数字改汉字「十六 / 三 / 二十二」；主客评级大分「六十六 / 十七」+ 小「分」（去 `/ 一〇〇`），分数量尺与刻度改汉字；盘面影响总表卡片序 01–14 → 一至十四（左轨 15→18mm，11.6pt）；分档账册序数、断法自检 1–12 问、事态三段 01–03、边界 01–05、五维「01 维度1」→「维度 一」全部汉字；影响/五福/自检/药方题头计数同步汉字化。
  - **CSS 伪元素计数器全改汉字**：`h2::after`、`.pe-item::after`、`.final-verdict .fv-points li::before`、`.at-tile::after`、`.fc header::after`、`.imp-row::before`、`.tb-kv-item::after`、`.tb-rc-k`、`ty-cat`、`ty-cures` 统一 `counter(...,cjk-ideographic)`（仅太乙报告覆盖，不改全局 CSS）；去掉 `ty-cures`「方 01」的 decimal-leading-zero 与 `ty-cat`「01」写法。
  - **排版自适应**：封面/ KPI / 卷目 / 观景卡长汉字日期与数词 `overflow-wrap:anywhere`，`.meta-strip` 可换行；分档栏 14→16mm、评级/定算大字 29–33pt 适配多字汉字数词；760px 以下保持全单栏流式。
  - **清理遗留**：`.ty-uncertain` 首行键「·」改「存疑」并清掉值首残留冒号；`.bh-lead` 首残留句号清理；图例「本术要点」去掉 `1.2 / F 编号` 旧引用；日期与后续词条保留分隔空格。
- **测试与样例**：`tests/render_coverage_test.py` 新增太乙 v5 4 条断言（全报告可见文字零 `\d` / 核心数词汉字清单 / CSS 计数器全汉字 / 汉字数词版式自适应），并更新 v4 药方笺计数器断言；重出 `examples/html/13_太乙神数.html`（1,239,425 字节，CSS 736,376 字符 `176e9f95ab4a`）；`design_snapshot_test --update` 仅太乙 hash 变化；`report_art.audit` / `design_system.audit_html` 全绿、`css_clean` 死声明 0。
- **文档**：`docs/报告视觉设计规范.md` 升 v1.80（v1.80 修订 + §7.5.35 + 样例统计更新）、`docs/报告视觉设计规范.html` KPI 升 v1.80 并新增 6.53、`docs/太乙神数.md` 追加「视觉升级（v5 · 零阿拉伯数字）」、`docs/报告设计升级总方案.md` 升 v1.38 并新增 §五十三。
- **版本**：1.16.53 → 1.16.54 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.53] - 2026-12-21

### 太乙神数 v4 图鉴重设计（框选组件重做，底层代码级 + 全量自适应）
- **触发**：用户框选 `examples/html/13_太乙神数.html` 内 16 类图鉴（`ty-impact / ty-suan / ty-wufu / ty-gongs / ty-duel / ty-score / ty-reason / ty-deduct / ty-gates / ty-dims / ty-cats / ty-stages / ty-checks / ty-uncertain / ty-cures / ty-limit`），反馈图不好看、新内容容易乱，要求改底层代码、以后再次出太乙报告自动沿用同规格。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/taiyi.py` 追加 `CSS_TY_V4` + `_ty_v4(soup)`，`polish` 末尾调用、幂等 `data-tyv4`；仅太乙注入）**：
  - **八宫旺衰 → 洛书九宫盘**：`ty-gongs` 改为 3×3 九宫格（`ty-gc--p1…p9` 显式定位），按八宫名归位；缺宫补「本盘未列」虚线语义格（本盘缺震宫），旺/相/胎/没/死/囚/休/废 八态分色，太乙落宫加狐橙框与 wash 底；未知多出宫位另落 `ty-gc-extras`，不挤坏九宫。
  - **盘面影响总表 → 双列编目卡**：`ty-imp-card` 改「左序号签轨 + 右题/值/释」grid 编目卡，`flex:1 1 calc(50% - 1px)` 任意张数自动铺满，奇数末卡整行补齐，不再锁 22% 宽度造成末行拉伸。
  - **主客评级 → 分数量尺对局卡**：`_ty_v4_duel` 按实际得分/满分注入 `.ty-dc-meter` 进度条与 0 / 中平 45–55 / 上吉 80+ / 100 刻度；`ty-dc` 大分 + 语义顶线 + 评分条。
  - **断法自检 → 双栏均衡清单**：`_ty_v4_checks` 把 `.ty-ck` 收进 `.ty-ck-grid`（`columns:2`），任意条数自动均衡分栏；勾选方章实心青玉 + ✓，去掉 `nth-last-child` 末行假设。
  - **病 → 药 → 流式药方笺**：取消绝对定位编号/小签（长文不再相撞），改 CSS counter 方序 `方 01` 流式首行 + 病/药浅底方章行 + 中缝点线轴 + 底部小签；任一组数 2 列自动铺满。
  - **其余组件统一纸本语言**：`ty-cap` 墨方印题头；`ty-legend` 左签右释账册；`ty-suan` 三算柱卡（大数字 + 语义色顶线）；`ty-wufu` 左题右释账册行（三才/五福/灾异分色）；`ty-reason/ty-score/ty-deduct` 分档账册（序数衬线 + 左色条 + 语义色，清理导语残留冒号，下档论证转青玉色）；`ty-gates` 方章判词卡（命中实心朱砂章）；`ty-dims` 维度卷页（01–05 序号 + 题名 + 结论带 + 依据标签点）；`ty-cats` 双列题榜（CSS counter 序号）；`ty-stages` 编号方印时序谱；`ty-uncertain/ty-limit` 赭金台账行。
  - **动态文案去硬编码**：`_caps_existing / _impact / _def_lists / _ledgers_rest / _dims` 题头副标改为按实际内容/条数生成（取消「客方 17 分」「四组」「12 问」「五条」等写死）；`_ty_v4_punct` 清理 `p.source-p` 段首游离标点。
  - **响应式**：760px 以下多列全部改单栏流式；640px 以下九宫盘缩排不溢出。
- **测试与样例**：`tests/render_coverage_test.py` 新增太乙 v4 8 条断言（九宫盘 / 编目卡 / 分数量尺 / 双栏自检 / 流式药方笺 / 导语清理 / 维度卷页 / 样式注入）；重出 `examples/html/13_太乙神数.html`（1,236,571 字节，CSS 735,208 字符 `7299d0fb2510`）；`design_snapshot_test --update` 仅太乙 hash 变化；`report_art.audit` / `design_system.audit_html` 全绿、`css_clean` 死声明 0。
- **文档**：`docs/报告视觉设计规范.md` 升 v1.79（v1.79 修订 + §7.5.34 + 样例统计更新）、`docs/报告视觉设计规范.html` KPI 升 v1.79 并新增 6.52、`docs/太乙神数.md` 追加「视觉升级（v4）」、`docs/报告设计升级总方案.md` 新增 §五十二。
- **版本**：1.16.52 → 1.16.53 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.52] - 2026-12-21

### 投资占验两份实测案例归档 + 底稿模板固化 + 相关文档同步
- **触发**：用户要求把 `workplace/report/touzi_518880_20261221.{html,md}` 与 `touzi_600519_20261221.{html,md}` 归档到 `examples/`，并更新 `docs/templates` 模板与 `docs/` 相关文档。
- **归档（非金标、字节冻结）**：
  - `examples/html/12_投资占验02_518880.html`（1,350,184 字节，SHA-256 `a98ae740ad408a4ed0f6fd800316ce4aec491b3c42fbf4bcb0ff69d53910e2ed`）＋ `examples/厚解读_variants/12_投资占验_518880_报告.md`（104,938 字节，SHA-256 `f5b4a3739e057f74ca8dfdb4b7002b9ed496443063af57acd750671cfdccae4f`）；
  - `examples/html/12_投资占验03_600519.html`（1,345,294 字节，SHA-256 `88aaa3c993913b6e9cbb8e691c4a3018860fa1973c8a937c1b01eb4352a4aa63`）＋ `examples/厚解读_variants/12_投资占验_600519_报告.md`（98,015 字节，SHA-256 `f33e10de9d63125f4c6139ea6dbf713f8e526383cd309071e7f2f1a114dc5b34`）。
- **模板**：新增 `docs/templates/投资占验_厚解读_模板.md`（四步流程 + 契约速记；14 段骨架；8 列 F 总表并明确列出骨架 14 字段：标的/市场名/市场/时间窗名/时间窗/交易日数/占时/模式/指纹/起卦方式/seed/梅花/六爻/数据；五档矩阵/七术落点/逐窗六件套；原文五步 ≥4；数据三态；硬边界；附一–附六）。
- **文档**：`docs/投资占验.md` 追加「实测案例归档与底稿模板（v1.16.52）」；`docs/报告视觉设计规范.md` 升 v1.78（v1.78 修订 + §7.5.33 + 头部样例清单追注投资占验两份实测归档）；`docs/报告视觉设计规范.html` KPI 升 v1.78 并新增 6.51；`docs/报告设计升级总方案.md` 升 v1.36 并新增 §五十一（合并记录 1.16.50–1.16.52 快捷路径/封口/归档）；`blueprints/touzi.json` samples 登记两份归档。
- **验收**：归档文件 SHA-256 与源逐字节一致；三份 HTML 均 `data-tzv7="1"`、`report_art.audit` / `design_system.audit_html` 全绿、`css_clean` 死声明 0；`doc_path_test.py` 死引用 0。
- **版本**：1.16.51 → 1.16.52 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.51] - 2026-12-21

### 封口 `report.py --payload` 直出入口 + 守护测试
- **触发**：用户要求把 `scripts/libs/util/report.py --payload <json> --out ...` 这条绕开厚解读底稿产线的旧入口也封掉，并补守护测试，确保全部术法只能走标准报告产线。
- **改动（`爻狐涂知/scripts/libs/util/report.py`）**：
  - `main()` 入口检测 `--payload` / `--payload=...`，命中即打印「报告只从厚解读底稿生成，不再接受 --payload 直出。请改用：cast.py <术法> --report-from <底稿.md> --out <报告前缀>」并返回退出码 2，不读文件、不落盘；
  - 模块 docstring 用法同步改为标准产线说明（`report.py` 仅内部渲染库，被 cast.py / report_adapter 调用）。
- **守护测试（`tests/report_regression.py`）**：原 `[strict]` 段升级为「report.py --payload 直出入口已封口」断言——`--payload <json>` 返回 2 且提示指向 `--report-from`、不生成 md/html；`--payload=<json>` 等号写法同样被拒且不落盘；全量回归通过。
- **文档**：`README.md`、`SKILL.md` 的报告产线说明同步（对外只认 `cast.py <术法> --report-from`，`util/report.py` 为内部渲染库）。
- **版本**：1.16.50 → 1.16.51 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.50] - 2026-12-21

### 投资占验快捷路径对齐 v7 标准产线（`--multi --out` 与 `--report-from` 同规格）
- **触发**：用户要求把 `cast.py touzi ... --multi --out` 快捷直出路径也修掉，确保两条入口产出同规格报告。
- **根因**：快捷路径原走 `touzi_report.build_payload → util.report` 旧结构化文档渲染，不经过厚解读底稿解析与 `atlas_ext.polish`；且 payload 方法名含「六爻」导致 `_shufa_slug` 误判为六爻，输出旧版式并残留 `art-fallback`。
- **底层修复（`爻狐涂知/scripts/libs/util/touzi_report.py`）**：
  - 新增 `draft_markdown(multi, res, sector)`：从多窗盘面 + 判定自动生成标准厚解读底稿（含 ⓿–⑬ 全段、盘图字符画、六爻/梅花全量表、F 影响总表、五档矩阵、逐窗解读、六术并列、原文依据、分段推理、断语/风险、数据交叉验证、应期、该不该动、趋吉避凶、白话、边界、今日一小步），覆盖全部 46 项蓝图必需组件；
  - `emit()` 改走 `report_adapter.emit("投资占验", md_text, out_prefix, gate=True)`：与 `--report-from` 共用同一条 report_ir → source_sections → report_atlas → atlas_ext.polish 管线（自动注入 v3/v5/v6/v7 版式、`data-tzv7`、全部 tz-* 组件），并启用形制门；
  - 主判窗自动选择：优先适配持有期最优窗（未降级），否则未降级中综合分最高，再否则综合分最高。
- **测试**：`tests/touzi_regression.py` 快捷路径断言升级为 v7 同规格（`tzv-pan / tzv-kpi--nodes / tz-facts / tz-impact / tz-windows / tz-views / tz-phases / tz-verify / tz-sector` 齐全、无 `art-fallback` / `at-mosaic`、过形制门），69/69 通过；`touzi_data_cross_regression.py` 15/15 通过。
- **实测**：`cast.py touzi 518880 --market gold --multi --with-data --out ...`（有行情）与 `cast.py touzi 600519 --market a --multi --out ...`（无行情）均输出 v7 版式（约 1.23MB），`report_art.audit` / `design_system.audit_html` 全绿、`css_clean` 死声明 0、形制门通过。
- **版本**：1.16.49 → 1.16.50 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.49] - 2026-12-21

### 投资占验 v7 八件典藏重排（框选模块重设计，底层代码级）
- **触发**：用户框选投资占验报告 8 处（`tz-cap` 题头 / `tz-facts` 条目说明 / `tz-impact` 盘面影响总表 / `tzv-kpi` 主判盘节点 / `tz-views` 六术各看哪一维 / `tz-phases` 一周的三段节奏 / `tz-verify` 数据交叉验证 / `tz-sector` 板块五行），反馈排版问题与灰色空块，要求更高级更有设计感且优化底层代码、后续产出自动沿用。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/touzi.py` 追加 `CSS_TZ_V7` + `_tz_v7(soup)`，`polish` 末尾调用、幂等 `data-tzv7`；仅投资占验注入）**：
  - **根除灰底空块**：原 `tz-facts / tzi-grid / tz-views / tz-verify` 用 `gap:1px; background:var(--line)` 拼接，奇数项末行露出灰底空格；v7 全改白底 + 发丝线分栏，`_tz_v7_fill` 流式标注左右栏（`.tz-col-l / .tz-col-r`）与尾行补满（`.tz-full`），任意项数无空块。
  - **墨印题头 `.tz-cap`**：墨方印 5.2mm + 衬线 10.2pt 疏排标题 + 副标前置 8mm 发丝短线 + 暖纸渐变；盘图题头同规。
  - **要目谱 `tz-facts`**：双列札记，CSS counter 两位序号 + 发丝线分栏 + 首条 `wide` 暖纸引题。
  - **影响谱册 `tz-impact`**：3.4mm 五色权重条 + 计数统计条 → 分组扉页（`.tzi-group--dec/fix/img/tick`）→ 双列札卡（左缘 1.4mm 程度色条、13pt 衬线索号、wash 底标签、盘面值下划线、无衬线说明）。
  - **主判盘 KPI**：`.tzv-kpis` 白底发丝线 flex 分栏；「节点」长值拆为时间轴筹码 `.tzv-kpi--nodes` + `.tzv-node-chip`（首节点狐橙、末节点墨）。
  - **观景谱 `tz-views`**：左序号轨 15pt + 右题/文两行（`tz-vw-h display:contents`），双列发丝线、尾项补满。
  - **节奏谱 `tz-phases`**：顶部通栏时间轨 + 节点方标（末拍实心），各拍白底 flex 等分铺满。
  - **校核帖 `tz-verify`**：术数侧（狐橙 2.4pt 顶线）/ 数据侧（青玉顶线）/ 三态判定（整行暖纸判词带 + 狐橙左条 + 行内高亮）/ 处理与其余项分色，尾项落单补满。
  - **归行考据帖 `tz-sector`**：行业引题暖纸左条 + 归行分歧小签 + 单列对读账册（27mm 标签 + 发丝线行），补齐左右内距。
- **契约与测试**：`design-system/registry/components.json` 7 项组件 notes/optionalParts 追记 v7；`blueprints/touzi.json` goldNotes 追记；`tests/render_coverage_test.py` 新增 v7 三条断言（节点筹码 / 去灰底补满行 / 八件专属样式注入）。
- **样例与文档**：重出 `examples/html/12_投资占验.html`（1,241,929 字节，CSS 771,048 字符 `9e95d6bce66f`）；`report_art` / `design_system` 审计全绿、`css_clean` 死声明 0；`design_snapshot_test --update` 仅投资占验 hash 变化（`9fb6a1bcf41ff7c88ebf`）；`docs/报告视觉设计规范.md` 升 v1.77（v1.77 修订 + §7.5.32）、`docs/报告视觉设计规范.html` KPI 升 v1.77 并新增 6.50、`docs/投资占验.md` 追加视觉升级 v7、`docs/报告设计升级总方案.md` 升 v1.35 并新增 §五十；同批以 v7 重出 `workplace/report/touzi_600519_20261221.html` 与 `touzi_518880_20261221.html` 两份实盘报告并过交付门。
- **版本**：1.16.48 → 1.16.49 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.48] - 2026-12-21

### 全局线框治理：20 术图鉴外框去左右侧框
- **触发**：用户要求核对 `examples/html/` 其他报告是否有同样左右侧框问题，并优化底层代码确保以后全部术法报告同标准。
- **全量审计**：对 20 术顶层组件做 CSS 线框审计——除紫微金标（0 处）与金口诀（v10 已治理，仅 1 处残留）外，其余 18 术顶层图鉴普遍带 `.5pt` 左右侧框（每术 15–31 个组件）。
- **底层修复（`爻狐涂知/scripts/libs/util/report_art.py` 的 `ART_CSS +=` 追加全局规则，无条件注入全部 20 术）**：`body .page >`（含 `details` 子级）带 `ly-/mh-/xl-/lj-/qm-/bz-/zw-/qz-/jk-/zr-/fs-/tz-/ty-/hh-/sf-/sw-/cz-/xs-/tw-/qt-/pn-` 类前缀的顶层图鉴组件（排除 `.verdict-card` / `.art-board`）与 `body .page figure.pan-card` 统一 `border-left:0!important;border-right:0!important`；保留上下墨线、内部发丝线、语义顶线、左强调条、判词卡与双翼盘。
- **样例全量应用**：`examples/html/` 全部 51 份归档报告均已注入同一份全局线框治理 CSS（仅在 `atlas-css-end` 前追加规则，不改正文 / 时间戳 / 冻结内容），51/51 命中；抽查 09_金口诀 / 11_风水 / 16_失物寻人 / 07_紫微：`report_art.audit` 通过、`css_clean` 死声明 0。
- **测试与文档**：`tests/render_coverage_test.py` 新增「全局线框治理 CSS 已注入」断言；`docs/报告视觉设计规范.md` 升 v1.76（v1.76 修订 + §7.5.31）、`docs/报告视觉设计规范.html` KPI 升 v1.76 并新增 6.49、`docs/报告设计升级总方案.md` 升 v1.34 并新增 §四十九；已冻结金标不重渲染覆盖；版本 1.16.47 → 1.16.48 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。
## [1.16.47] - 2026-12-21

### 投资占验 v6 线框治理补漏（六块去左右侧框）
- **触发**：用户反馈 `tz-qa` 术数能回答的三件事 / `tz-nodes` 应期观察节点 / `tz-verify` 数据交叉验证 / `tz-risks` 风险信号断语 / `tz-six` 六术各自落点 / `tz-windows` 五档时间窗矩阵「依旧同样的问题」——v1.16.46 的 `CSS_TZ_V6` 漏了这六个非 `.tz-panel` 根容器，左右侧框仍在。
- **修复（`爻狐涂知/scripts/libs/util/atlas_ext/touzi.py` 的 `CSS_TZ_V6`）**：六块补入 `border-left:0!important;border-right:0!important` 与上下 `1pt solid var(--ink)!important`；内部发丝线、行列分隔、语义顶线不变。
- **测试与样例**：`tests/render_coverage_test.py` v6 断言追加六块选择器检查；重出 `examples/html/12_投资占验.html`（1,268,435 字节，CSS 740,108 字符 `f6ab4f0c5824`）；`report_art` / `design_system` 审计全绿、CSS 死声明 0；结构快照 hash 不变。
- **文档与版本**：`docs/报告视觉设计规范.md` 升 v1.75（v1.75 修订 + §7.5.30 + §7.5.7 CSS 统计）、`docs/报告视觉设计规范.html` KPI 升 v1.75 并新增 6.48、`docs/投资占验.md` 追加补漏说明、`docs/报告设计升级总方案.md` 升 v1.33 并新增 §四十八；版本 1.16.46 → 1.16.47 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.46] - 2026-12-21

### 投资占验 v6 线框治理（图鉴去左右侧框，只留上下墨线）
- **触发**：用户指出「我的其他报告图的线框左右都是没有的，考虑升级下」，要求投资占验外框对齐其他报告纸本版式。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/touzi.py` 追加 `CSS_TZ_V6`，仅投资占验注入）**：
  - `tz-panel / tz-pan / figure.pan-card.tzv-pan / figure.pan-card.tz-pan / tz-trials / tz-rulings / tz-says / tz-steps / tz-recap / tz-gloss / at-gloss / tz-lines / tz-meihua / tz-sector`（另含 `tz-bound / tz-impact / tz-meta`）统一 `border-left:0!important;border-right:0!important`；
  - 上述外框统一 `border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important`（取 1pt 避免被 `soften_ink` 降为 `.5pt`）；内部发丝线、分色线、暖纸底、朱砂左条、写线与契约不变。
- **契约与测试**：`tests/render_coverage_test.py` 新增 v6 线框治理断言；`components.json` 相关组件 notes、`blueprints/touzi.json` goldNotes 追记 v6。
- **样例与文档**：重出 `examples/html/12_投资占验.html`（1,268,318 字节，CSS 739,991 字符 `94ad9fc34af9`）；`report_art.audit` / `design_system.audit_html` 全绿、`css_clean` 死声明 0；`design_snapshot_test --update` 仅投资占验 hash 更新；`docs/报告视觉设计规范.md` 升 v1.74（v1.74 修订 + §7.5.29）、`docs/报告视觉设计规范.html` 新增 6.47、`docs/投资占验.md` 追加视觉升级 v6、`docs/报告设计升级总方案.md` 升 v1.32 并新增 §四十七。
- **版本**：1.16.45 → 1.16.46 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.45] - 2026-12-21

### 投资占验 v5 典藏重排（五处框选重做，底层代码级）
- **触发**：用户框选 `12_投资占验.html` 五处（`tz-trials` 两次试排 / `tz-rulings` 主判定案 / `tz-says` 方向断语 / `tz-steps` 三行纸 / 11.2 问事解读裸段落），指出设计不好，要求重新设计重排并优化底层代码，未来投资占验报告同标准、更高级更有设计感。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/touzi.py`，仅投资占验注入、幂等 `data-tzv5`）**：追加 `CSS_TZ_V5` + `_tz_v5(soup)`（`polish` 末尾调用）——
  - 2.3 `tz-trials` → **双窗校勘谱**：`_tz_v5_trials` 插入列头（对照维度 / 单窗盘（主判）/ 多窗盘（对照）/ 差在哪）；四行校勘（行签暖纸左栏 + 单窗/多窗两栏 + 差在哪朱砂左条），取消 3+1 卡片墙。
  - 2.2 `tz-rulings` → **定案判词谱**：首条主审 9mm 狐橙实心序印 + 暖纸左条；判词 9.6pt/1.95 衬线，`b` 关键词狐橙底线高亮。
  - 7.1 `tz-says` → **四断语谱**：`_tz_v5_says` 序号统一 01–04；单栏账册（序 / 断语 + 依据行 / 右栏置信三段尺：高=青玉三格、中=赭石两格、低=朱砂一格）；首条主断 11.6pt 放大。
  - 13.1 `tz-steps` → **朱丝栏三行笺**：`_tz_v5_steps` 序号改 一 / 二 / 三（+「行」小签），右栏小签行题 + 10.2pt 正文 + 5.2mm 留白写线；尾注重排「注」墨印 + 标题 + 正文。
  - 11.2 问事解读 → **问事回执 `tz-recap`**：`_tz_v5_recap` 把裸段落解析为 问（狐橙印）/ 盘（墨印）/ 记（青玉印 + 11.8pt 放大）三段；解析失败保留原段落。
- **契约与测试**：`design-system/registry/components.json` 更新 `touzi-trials / touzi-rulings / touzi-says / touzi-steps` 契约并新增 `touzi-recap`（注册表 510 → 511）；`blueprints/touzi.json` 收录并追记 v5；`tests/render_coverage_test.py` 新增 6 条 v5 断言。
- **样例与文档**：重出 `examples/html/12_投资占验.html`（1,268,643 字节，CSS 740,464 字符 `cf7b88f57de7`）；`report_art.audit` / `design_system.audit_html` 全绿、`css_clean` 死声明 0；`docs/报告视觉设计规范.md` 升 v1.73（v1.73 修订 + §7.5.28）、`docs/报告视觉设计规范.html` KPI 升 v1.73 并新增 6.46、`docs/投资占验.md` 追加视觉升级 v5、`docs/报告设计升级总方案.md` 升 v1.31 并新增 §四十六；`design_snapshot_test --update` 仅投资占验 hash 变化。
- **版本**：1.16.44 → 1.16.45 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.44] - 2026-12-21

### 风水底稿模板补录与通用预检登记
- **触发**：用户点名 `docs/templates/` 未更新风水模板（其余十术均有，仅风水缺位），且通用预检未登记风水。
- **模板**：新增 `docs/templates/风水_厚解读_模板.md`——按风水 F01–F53 金标骨架抽取：1.1 核心参数 / 1.2 双层九宫字符画 / 1.3 游年九星（8 行）/ 1.4 流年飞星（9 行）/ 1.5 煞气全量 / 1.6 八列盘面影响总表（F01–F53）、原文五步 ≥4 条、六维五件套、七级评级 + 层次精讲、分歧并列、确定性三类、8.1–8.2、9.1–9.3、附录 A–E。
- **通用预检（`爻狐涂知/scripts/libs/util/draft_preflight.py`）**：`PROFILES` 新增 `"风水"`（10 术）；新增 profile 选项 `code_sec`（风水盘图在 1.2）、`appendix_mode="letter"`（附录 A–E）、`grade_why_alt=["差在哪"]`；`check_text` 支持 letter 附录质检；`scripts/draft_preflight.py` 与 `cast.py` 文案同步为 10 术（含风水）。
- **文档与测试**：`docs/风水堪舆.md` 新增「底稿契约 · 模板与预检（v1.16.44）」；`docs/报告设计升级总方案.md` 升 v1.30 并新增 §四十五；`tests/draft_preflight_test.py` 增风水金标 / 模板 / 1.3 游年行数反例，106 → 117 项全过。
- **验证**：两份风水金标底稿与 `examples/厚解读/11_风水_厚解读.md` 均 `--strict` 14 项全绿 0 警告；`doc_path_test.py` 0 死引用；`validate_design_system.py` PASS。
- **版本**：1.16.43 → 1.16.44 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.43] - 2026-12-21

### 11 术金标冻结与 Docs 同步
- **触发**：用户点名六爻、梅花、小六壬、大六壬、奇门、八字、紫微、七政四余、金口诀、择日、风水 11 术全部冻结为金标。
- **蓝图冻结（`爻狐涂知/design-system/blueprints/`）**：
  - `fengshui.json` / `jinkoujue.json` / `qizheng.json` / `zeri.json` 由 `draft-pending-migration` 升为 `status=frozen`，`golds` 各写入 2 份归档实测案例（风水 02/03、金口诀 02/03、七政 02/03、择日 02/03），基座样例保留 `samples`；
  - `ziwei.json` / `bazi.json` / `liuyao.json` 把已归档实测案例纳入 `golds`（紫微 4 份、八字 4 份、六爻 5 份；`goldSources` 同步）。
- **金标总账**：11 术 34 份（六爻 5 / 梅花 3 / 小六壬 4 / 大六壬 3 / 奇门 3 / 八字 4 / 紫微 4 / 七政四余 2 / 金口诀 2 / 择日 2 / 风水 2）；12–20 九术仍为样例产出（非金标）。
- **Docs 同步**：`docs/报告视觉设计规范.md` 升 v1.72（头部金标清单重写 + v1.72 修订 + §1.5 / §7.5.x / §10.1.2 / §12 同步）；`docs/报告视觉设计规范.html` KPI 升 v1.72 并新增 6.45「11 术金标冻结」；`docs/报告设计升级总方案.md` 升 v1.29（状态表 11 术行更新 + 新增 §四十四）。
- **验证**：`validate_design_system.py` PASS（组件 510 / 蓝图 20 / block-types 14，冻结蓝图 golds ≥2 且文件存在）；`doc_path_test.py` 0 死引用；`design_snapshot_test.py` 20 术一致（未改动任何 HTML/渲染代码）。
- **版本**：1.16.42 → 1.16.43 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.42] - 2026-12-21

### 风水两份实测案例归档与 Docs 同步
- **归档（沿用 examples 规范，字节冻结）**：`workplace/report/` 两份实测风水报告迁入 `examples/`——
  - HTML：`examples/html/11_风水02_巽宅1985男.html`、`examples/html/11_风水03_兑宅1992女.html`；
  - 报告 Markdown：`examples/厚解读_variants/11_风水_巽宅1985男_报告.md`、`examples/厚解读_variants/11_风水_兑宅1992女_报告.md`；
  - 底稿与骨架保留 `workplace/drafts/`、`workplace/manifest/`；四份归档文件 SHA-256 指纹入档（见《报告设计升级总方案》§四十三），归档后不得修改或重渲染覆盖。
- **两案要点**：巽宅 1985 男（巽山乾向·宅命不配·九运上山下水·2026 评级下下，并列八宅流年中平）；兑宅 1992 女（坐西朝东·宅命相配·九运酉山卯向旺山旺向·2026 评级中上）；均含 F01–F53 全量总表，底稿过 `fcfv --strict --manifest` 五率全过，报告过 `cast.py` 交付门、Art/DS 审计全绿、CSS 死声明 0；实测覆盖风水 v3–v6 全量图鉴（九宫双层罗盘 / 游年盘 / 星曜星谱 / 玄空星名盘两态 / 叠断盘 / 七阶品第谱 / 三鉴谱 / 宅运时序谱 / 行动帖）。
- **Docs 同步**：`docs/报告视觉设计规范.md` 升 v1.71（头部新增「风水实测案例样例（非金标，已归档冻结）」+ v1.71 修订；§7.5.7 风水行 CSS 统计更新为 `769,709（2c5aade624c6，v6 行动帖后）`）；`docs/报告视觉设计规范.html` KPI 升 v1.71 并新增 6.44；`docs/风水堪舆.md` 末尾增「实测案例归档（v1.16.42）」；`docs/报告设计升级总方案.md` 新增 §四十三（含四份 SHA-256 指纹表）；`design-system/blueprints/fengshui.json` `samples` 登记 3 份、`goldNotes` 追记归档冻结；版本 1.16.41 → 1.16.42 全同步。
- **验证**：归档文件 SHA-256 重算一致；`doc_path_test.py` 死引用 0；`validate_design_system.py` PASS；`design_snapshot_test.py` 20 术一致。

## [1.16.41] - 2026-12-21

### 风水盘图盘眼坐向兜底（底层小修）
- **背景**：按标准产线实做两份风水断卦（兑宅 1992 女 / 巽宅 1985 男，F01–F53 新骨架）时，发现新 F 表无独立「坐向」卡（坐向收在 F49 玄空坐向），`_pan_v3` 盘眼缺坐向签，且命卦签会误落到「四命」标签。
- **修复（`爻狐涂知/scripts/libs/util/atlas_ext/fengshui.py` 的 `_pan_v3`）**：`pick_card(cards,"坐向")` 为空时回退取「玄空坐向」（F49）作坐向签；盘眼命卦优先取盘脚拆出的「X命（东/西四命）」，仅在其缺失时回落 F 表「命卦」卡；样例 `11_风水.html` 盘眼不变（原已有坐向卡）。
- **关联产出**：`workplace/manifest/风水_兑宅1992女.md`、`风水_巽宅1985男.md`；`workplace/drafts/风水_兑宅1992女_厚解读.md`（636 行）、`风水_巽宅1985男_厚解读.md`（634 行）；`workplace/report/风水_兑宅1992女_报告.{md,html}`、`风水_巽宅1985男_报告.{md,html}`；两份底稿 `fcfv --strict --manifest` 五率全过、报告交付门通过、`report_art.audit` / `design_system.audit_html` 全绿、CSS 死声明 0。
- **版本**：1.16.40 → 1.16.41 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.40] - 2026-12-21

### 风水 v6 行动帖签条重设计（底层代码级）
- **触发**：用户框选 9.4 行动笺顶部 `.fs-td-top`，指出「一个黄块块、一个照做、一个小块块」观感差，要求重新设计；延续底层升级、未来风水报告同标准。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/fengshui.py`，仅风水注入、幂等 `data-fs6`）**：追加 `CSS_FS_V6`（14 规则，死声明 0）；更新 `_todo_v5` + 新增 `_fs_todo_action_tag`：去橙块改「第一事」衬线序数（一二三 25pt 墨色 + 第/事 6pt 灰 sans）；按行动文自动归一两字行动签（先查 / 悬挂 / 安放），狐橙小字 + 5mm 发丝线、无边框无底色；勾选框移入笺脚「完成后打勾」条（3.6mm 细线方框 + 5.8pt 灰字）；卷首墨印改「步」并删重复 kicker；壹/贰/叁淡墨水印与全部契约类保留。
- **契约与测试**：`design-system/registry/components.json` 的 `fengshui-todo` 补 `fs-td-foot / fs-td-fin` 与 v6 说明；`blueprints/fengshui.json` 追记 v6；`tests/render_coverage_test.py` 更新 v5 行动帖断言并新增 v6 断言；`design_snapshot_test` 仅风水 hash 更新。
- **样例与文档**：重出 `examples/html/11_风水.html`（1,300,546 字节，CSS 769,709 字符 `2c5aade624c6`）；`docs/报告视觉设计规范.md` 升 v1.70（v1.70 修订 + §7.5.27）、`docs/报告视觉设计规范.html` KPI 升 v1.70 并新增 6.43、`docs/报告设计升级总方案.md` 新增 §四十二、`docs/风水堪舆.md` 追加 v6 说明；仍为样例产出（非金标），待补第二真实案例后定标。
- **版本**：1.16.39 → 1.16.40 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.39] - 2026-12-21

### 风水 v5 典藏重做：四图一线重排（底层代码级）
- **触发**：用户框选 4.3 七级评级、确定性标注、8.1 宅运三段、9.4 行动清单及其卷首 `step-line`，指出「这几个图设计得很不好」，要求参照流年两盘的方式重新设计、重新排版；仍要求升级底层、未来风水报告同标准。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/fengshui.py`，仅风水注入、幂等 `data-fs5`）**：新增 `CSS_FS_V5`（136 规则，`css_clean` 死声明 0）与 `_grade_v5 / _certs_v5 / _stages_v5 / _todo_v5`（由 `_fs_v3` 末尾 `_fs_v5` 调用）。
- **图鉴升级**：
  - 4.3 `fs-grade` 改「七阶品第谱」：吉凶轴 + 台阶式七档（最小高度 50→20mm、底对齐）+ 淡序号 01–07 + 15.6pt 档名 + 判据细点线；当前档（中上）狐橙实底白字 + 墨顶条 + 白底「本档」章；去重 `fs-gr-note`；≤760px 横排账行。
  - 确定性 `fs-certs` 改「三鉴谱」：三格总览（定 18 / 疑 4 / 辨 1）+ 定 / 疑 / 辨三组台账；每项通栏账行（序号轨 + 2.2pt 语义左条 + 44mm 墨印题名栏 + 主路径 / 排盘差异两行证词，「—」淡色）；弃 2 列卡片墙。
  - 8.1 `fs-stages` 改「宅运时序谱」：贯通时间轨 + 菱形节点（过去空心 / 现在狐橙实心带光晕 / 将发生青玉虚线）+ 19pt 大年份 + 阶段名 + 三态色纸（素纸 / 暖橙 `#FDF8F4` / 青绿 `#FAFDFC`）+ 昔/今/来水印；组合条左语义竖线，判词底对齐。
  - 9.4 `fs-todo` + `step-line` 改「行动帖」：`step-line` 收编进帖内作暖纸卷首（墨印「行」+ kicker + 12.6pt 提要 + 16pt「30 分钟」+ 行字淡印）；三步行动笺 3 列（20pt 序号 + 「照做」签 + 空白方框 + 8.8pt 行动文 + 壹/贰/叁水印）；≤760px 单列。
- **契约与测试**：`design-system/registry/components.json` 更新 `fengshui-grade`（移除 `fs-gr-note`、新增 `fs-grade-axis / fs-ga-side / fs-ga-mid / fs-gr-idx`）、`fengshui-certs`、`fengshui-stages`、`fengshui-todo` parts 与说明；`blueprints/fengshui.json` 追记 v5；`tests/render_coverage_test.py` 增 5 条 v5 断言；`design_snapshot_test` 仅风水 hash 更新。
- **样例与文档**：重出 `examples/html/11_风水.html`（1,298,551 字节，CSS 768,072 字符 `64c4354f5fae`）；`docs/报告视觉设计规范.md` 升 v1.69（v1.69 修订 + §7.5.26）、`docs/报告视觉设计规范.html` KPI 升 v1.69 并新增 6.42、`docs/报告设计升级总方案.md` 新增 §四十一、`docs/风水堪舆.md` 追加 v5 说明；仍为样例产出（非金标），待补第二真实案例后定标。
- **版本**：1.16.38 → 1.16.39 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.38] - 2026-12-20

### 风水 v4 星名化重设计（两张飞星图去星号数字，底层代码级）
- **触发**：用户询问 1.4 流年飞星 / 玄空飞星两图数字含义后明确「不想要这个数字」，要求重新设计；仍要求升级底层、未来风水报告同标准、更高级更有设计感。
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/fengshui.py`，仅风水注入、幂等 `data-fs3`）**：`_FS_FLY_INFO` 扩为五元组（汉字号、星名、五行、吉凶、星官雅称），新增 `_FS_STAR_NAME` / `_FS_STAR_RENAME`（先全称后简称替换防叠词）与 `_XK_NAME`；重写 `_fs_fly_redesign`、`_fs_xk._pair`，并改 `_pan_v3` 流年层/中宫流年、`_overlay_v3` 流年行/取用。
- **图鉴升级**：
  - 1.4 `fs-fly` 改「流年星曜 · 九宫星谱」：星名大字（贪狼/巨门/禄存/文曲/廉贞/武曲/破军/左辅/右弼）+ 星官雅称（天枢/天璇/天玑/天权/玉衡/开阳/摇光/洞明/隐元，细线分隔）+ 星名末字 34pt 星印水印 + 五行彩签 + 旺/煞方签 + 三栏图注（盘/读·九星名录/符）；星号数字全部移除，副标改「以星名为纲」。
  - 1.4 `fs-xk`：运/山/向三栏由数字改书星名（按五行着色），当令星加狐橙「令」方章，中宫「运星入中 · 右弼（令）」，坐山暖纸狐橙顶线 / 向首冷纸青玉顶线，图注改「当令星 右弼」。
  - 1.2 `fs-pan` 流年层与中宫流年、4.2 `fs-overlay` 流年行/取用同步改书星名；元运「九运」作为元运名保留，正文与 F 表原文不动。
- **契约与测试**：`design-system/registry/components.json`（`fengshui-fly` / `fs-xk`）补 `fs-fcell-epi`、`fs-fcell-flymark`、`fs-fcell-wxlabel`、`fs-xk-dang` 与 v4 说明；`blueprints/fengshui.json` 追记 v4；`tests/render_coverage_test.py` 增 3 条 v4 断言并更新 1.2 正南流年层断言为「廉贞」；`design_snapshot_test` 仅风水 hash 更新。
- **样例与文档**：重出 `examples/html/11_风水.html`（1,274,700 字节，CSS 749,174 字符 `a1b76e440119`）；`docs/报告视觉设计规范.md` 升 v1.68（v1.68 修订 + §7.5.25）、`docs/报告视觉设计规范.html` KPI 升 v1.68 并新增 6.41、`docs/报告设计升级总方案.md` 新增 §四十、`docs/风水堪舆.md` 追加 v4 说明；仍为样例产出（非金标），待补第二真实案例后定标。
- **版本**：1.16.37 → 1.16.38 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.37] - 2026-12-20

### 12–20 九术 v3 典藏重设计（纸本盘图重建 + 墨印题头，底层代码级）

- **底层改动（共用基座 + 9 个术法模块；仅这 9 术注入、幂等）**：
  - `爻狐涂知/scripts/libs/util/atlas_ext/_common.py` 新增 `V3_BASE_CSS`（`.xv-cap` 内联墨印题头标记（不改既有题头线框） / `.xv-seal` 五色方印 / `.xv-kpi(s)` / `.xv-foot` 三列图注 / `.xv-tag` / `.xv-grid` / `.xv-meter`）与 `xv_seal / xv_cap_html / xv_foot` 助手；不被 `ART_CSS` 引用、不进入 01–11 其余 11 术 CSS。
  - 9 术模块各自追加 `CSS_<XX>_V3` 并 `CSS_V2 = CSS_V2 + V3_BASE_CSS + CSS_<XX>_V3`：`touzi.py`（`CSS_TZ_V3` + `_tz_v3`）、`taiyi.py`（`CSS_TY_V3` + `_ty_v3`）、`hehun.py`（`CSS_HH_V3` + `_hh_v3`）、`shefu.py`（`CSS_SF_V3` + `_sf_v3`）、`shiwu.py`（`CSS_SW_V3` + `_sw_v3`）、`cezi.py`（`CSS_CZ_V3` + `_cz_v3`）、`xiangshu.py`（`CSS_XS_V3` + `_xs_v3`）、`tianwen.py`（`CSS_TW_V3` + `_tw_v3`）、`qita.py`（`CSS_QT_V3` + `_qt_v3`）；均包在 `polish` 末尾，先跑既有 polish 全链再重建盘图、给全部 `xx-cap` 补 `.xv-cap` + 方印；幂等 `data-*v3="1"`。
- **盘图升级（九术一图一形）**：
  1. **投资占验 `tzv-pan`**：六爻 × 梅花主判盘——顶栏 4 格 KPI（方向/评级/强度/节点，语义顶线）+ 左六爻纳甲谱 6 行（爻位 + 六神取自 1.2 全量表 + 六亲五行色 + 干支下划线 + 爻画 + 世应/动空签）+ 右梅花三卦（本/互/变）+ 体用注。
  2. **太乙神数 `tyv-pan`**：十六宫纸本罗盘——5×5 发丝格 16 宫（四角四维纸底）+ 中宫 3×3 盘眼（墨印「乙」+ 盘名 + 局式 + 主算/客算/定算三算 KPI）+ 右神煞落宫谱（太乙/文昌/始击/计神/天乙/掩/囚方印）+ 三列图注。
  3. **合婚 `hhv-pan`**：两造合婚双盘——左男右女四柱立牌（青玉/狐橙顶线、19pt 干/支分列、时柱「假」签）+ 中轴「合 · 逐柱对看」+ 日主/生肖/纳音三行对看 + 六维得分 6 格 + 合计底栏；彻底替换旧三列表格 `.cp-tbl`（tables 1→0）；1.3 六维得分卡加 `hhv-dmeter` 数值分尺。
  4. **射覆 `sfv-pan`**：三传取象盘——三传权重牌（初/中/末方印 + 天将 17pt + 权重条 + 百分比）+ 六维画像 3×2 谱（高/中/低实心方章）+ 朱砂「盲」区签。
  5. **失物寻人 `swv-pan` ×3**：九宫寻物盘 `swv-fw`（方位标 + 落宫章 + 四步顺数链 + 信息行）/ 六爻卦象盘 `swv-yao`（大卦画 6 爻 + 右六爻账册）/ 四位立盘 `swv-jk`（2×2 四位五行色 20pt 大字 + 五位判断侧栏）。
  6. **测字 `czv-pan`**：纸本米字格测字帖（48mm 米字格 + 46pt 大字 + 朱砂「字」印 + 五栏账册）。
  7. **相术 `xsv-pan`**：面相三停分区盘（左三停纵带 + 观察行 ✓/○/✕/未 方标 + 右已给/未给/断点三栏彩签）。
  8. **天文占 `twv-pan`**：天象象目谱（总览计数 + 2×3 象目格，吉/凶/半/平顶线分色）；既有 `tw-sky` 黄道星位图保留。
  9. **其他 `qtv-pan`**：易林卦象盘（左 62mm 大卦画立牌 + 世应方印 + 右六爻账册）。
  - 全部组件题头统一 `.xv-cap` 墨方印：投资 34 / 太乙 18 / 合婚 49 / 射覆 46 / 失物 19 / 测字 37 / 相术 32 / 天文 22 / 其他 38 处。
- **防漂移与契约**：`report_adapter._gate_structure` 新增 9 术 v3 硬门（必需 `tzv/tyv/hhv/sfv/swv/czv/xsv/twv/qtv-*` 类 + 禁 `at-mosaic/at-dossiers/art-ledger/chart-cols/ch-grid/art-fallback`）；`design-system/registry/components.json` 更新 9 项盘图组件 requiredParts/optionalParts/notes；9 份蓝图 goldNotes 追记 v3；`tests/render_coverage_test.py` 新增「12–20 九术 v3 典藏重设计」断言段（墨印全覆盖、CSS 注入含响应式、盘图重建、逐术结构计数）。
- **样例重出**：`examples/html/12_投资占验.html`（1,248,405 字节；CSS 721,331 字符）、`13_太乙神数.html`（1,206,270；707,278）、`14_合婚.html`（1,245,539；716,234）、`15_射覆.html`（1,237,873；713,273）、`16_失物寻人.html`（1,212,616；717,714）、`17_测字.html`（1,194,134；702,649）、`18_相术.html`（1,219,020；713,606）、`19_天文占.html`（1,209,208；712,680）、`20_其他.html`（1,208,091；711,956）；均仍为样例产出（非金标）。9 份底稿同步更新（1.1/1.4 网页图版读法 + 13 太乙附录章改名 `附一`–`附六`），9 术 `_gate_structure` 全部通过。
- **测试**：`render_coverage_test.py` 全量通过（含新增断言）；`design_system_test.py` / `report_regression.py` / `validate_design_system.py` 通过；`design_snapshot_test.py --update` 后仅这 9 术 hash 变化（合婚 metrics `tables 1→0`），复跑通过；9 份样例 `art.audit` / `design_system.audit_html` / `css_clean` 死声明 0 全绿。
- **文档**：`docs/报告视觉设计规范.md` 升 v1.67（新增 v1.67 修订、§7.5.24、§10.2 第 19 条）；`docs/报告视觉设计规范.html` KPI 升 v1.67、新增 6.40；`docs/报告设计升级总方案.md` 升 v1.28 并新增 §三十九；投资占验/太乙神数/测字/相术/天文占/其他 六份分术文档末尾追加「视觉升级（v3）」（合婚/射覆/失物寻人暂无分册文档，于总方案登记）。
- **修复（复核）**：① `.xv-cap` 改为纯语义标记——墨印作为题名 `b` 的首个内联子元素（4.8mm），不再覆盖各术既有题头 `display/padding/margin/background/border`，消除线框漂移；盘图图注在与上方分隔线相接处不再重复画顶线；16_失物/20_其他重建盘图移除旧 `chart-yao` 类，避免旧 `border:0` 规则串味；② 19/20 新增读法改为单段并入既有语义样式（不再生成裸 `def-list` 或误入 `tw-tiers`）；③ 9 份 `examples/厚解读/*_厚解读.md` 同步更新 1.1/1.4 网页图版读法，13 太乙 `## 附录` 标准化为 `## 附一`–`## 附六`，9 术 `_gate_structure` 全部通过。
- **版本**：1.16.36 → 1.16.37 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.36] - 2026-12-20

### 风水 v3 典藏重设计（九宫纸本罗盘 × 双层合盘，底层代码级）
- **底层改动（`爻狐涂知/scripts/libs/util/atlas_ext/fengshui.py`，仅风水注入、幂等 `data-fs3`）**：新增 `CSS_FS_V3`（296 规则，`css_clean.scan` 死声明 0）与 `_fs_v3(soup)` 后置链（`_caps_v3 → _pan_v3 → _you_v3 → _sha_v3 → _overlay_v3 → _legend_v3 → _certs_v3`），`polish` 末尾在 `_fs_xk` 后调用；`CSS_V2 = CSS_V2 + CSS_FS_XK + CSS_FS_V3`。配套 `report_atlas._fengshui` 1.5 补 `data-kind` 类章、5.1/5.2 标题去重复嵌套 `<b>`；`report_adapter._gate_structure` 新增风水必需专属图鉴硬门与通用兜底外观硬拒。
- **组件升级**：① 1.2 `fs-pan` 重做九宫双层罗盘（墨印「罗」题头 + 盘眼五格 + 3×3 逐宫「游年/流年」双层：星名 + 五行彩签 + 大吉/吉/凶/大凶方章 + 坐/向章 + 水印卦字 + 中宫墨印「宅」+ 三列图注；吉凶按星名定，修正延年误染红）；② 1.3 `fs-you` 八宅纸本盘（水印卦字 + 吉凶方章 + 五行彩签 + 中宫墨印）；③ 1.4 `fs-fly` 加旺星/大煞/病符/文昌/权星方签 + 三栏图注，`fs-xk` 题头对齐；④ 1.5 `fs-sha` 类章 + 序号水印；⑤ 4.2 `fs-overlay` 改九宫叠断盘（洛书排布 + 中宫盘眼统计，平位归中）；⑥ 全术统一墨印题头 `fs-bd-cap`、评级「本档」去重、评分编号行账、确定性定/疑/辨方印、图例三行墨签、纸本墨线框。
- **契约与测试**：`design-system/registry/components.json` 同步 15 项风水组件 requiredParts/optionalParts/tokens/notes；`design-system/blueprints/fengshui.json` goldNotes 追记 v3；`tests/render_coverage_test.py` 新增 6 条风水 v3 断言。
- **样例与文档**：重出 `examples/html/11_风水.html`（1,271,344 字节，CSS 747,524 字符 `1a47dc82262f`）；`docs/报告视觉设计规范.md` 升 v1.66（新增 v1.66 修订 + §7.5.23）、`docs/报告视觉设计规范.html` KPI 升 v1.66 并新增 6.39、`docs/报告设计升级总方案.md` 新增 §三十八、`docs/风水堪舆.md` 末尾增「视觉升级（v3）」；仍为样例产出（非金标），待补第二真实案例后定标。
- **版本**：1.16.35 → 1.16.36 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG / CLAUDE.md）。

## [1.16.35] - 2026-12-20

### 择日两份实测案例归档与 Docs 同步（婚嫁 / 开业）
- **归档**：`workplace/report/择日_婚嫁_20261221.{html,md}`、`workplace/report/择日_开业_20261227.{html,md}` 复制并重命名入 `examples/`（字节不变、SHA-256 冻结）：
  - HTML → `examples/html/10_择日02_婚嫁.html`（`5131f954…`）、`examples/html/10_择日03_开业.html`（`0391a772…`）；
  - 报告 Markdown → `examples/厚解读_variants/10_择日_婚嫁_报告.md`（`96906a2a…`）、`examples/厚解读_variants/10_择日_开业_报告.md`（`d7a511fa…`）。
  两案覆盖择日 v5 多日兼容（婚嫁 2026-12-21 己巳 · 判中平 · 六吉六平；开业 2026-12-27 乙亥 · 判下平 · 六凶六平、无吉时），含十二时辰刻漏谱、九宫方位谱、双轨对校谱、评分瀑布账、神煞签谱、日课征信 · 三鉴、判词帖等 v5 / v5.1 / v5.2 全部图鉴。
- **文档**：`docs/报告视觉设计规范.md` 升 v1.65（头部择日实测案例样例条 + v1.65 修订 + §7.5.22 归档句）；`docs/报告视觉设计规范.html` KPI 升 v1.65（金标 KPI 归档说明 + 版本说明）并更新 6.38 标题与归档段；`docs/报告设计升级总方案.md` 新增 §三十七（归档来源 / 位置 / 冻结指纹 / 内容要素 / 验证）；`docs/择日.md` 末尾新增「实测案例归档」段；`design-system/blueprints/zeri.json` samples 登记 3 份。
- **版本**：1.16.34 → 1.16.35 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG）。

## [1.16.34] - 2026-12-20

### 九术底稿契约固化（六爻 / 梅花 / 小六壬 / 大六壬 / 奇门 / 八字 / 紫微 / 七政 / 金口诀：模板 + 通用预检 + cast.py 前置门）
- **九份底稿模板**（`docs/templates/`）：`六爻_厚解读_模板.md`、`梅花_厚解读_模板.md`、`小六壬_厚解读_模板.md`、`大六壬_厚解读_模板.md`、`奇门_厚解读_模板.md`、`八字_厚解读_模板.md`、`紫微_厚解读_模板.md`、`七政_厚解读_模板.md`、`金口诀_厚解读_模板.md`。由金标样例骨架自动抽取：逐段 H2/H3 结构、1.x 强制表表头（占位行）、1.1 字符画代码框、2.x 三段式、原文五步、五件套、评级/层次精讲、确定性三鉴、8.x/9.x 与附一–附六标准骨架；文首附本术契约速记与五步用法。
- **通用预检核心**（`scripts/libs/util/draft_preflight.py`，9 术配置化 `PROFILES`）：① 占位符残留 `{{…}}` 即拦；② 头部 H1/问事/占时口径；③ 本术 H2 段骨架槽位（逐术配置）；④ 1.1–1.n 齐全 + 1.1 框线字符画代码块；⑤ 1.x 强制表（表头关键词/行数/列数/文本项逐术配置；紫微十二宫 12 行、小六壬三步 3 行与六宫 6 行、大六壬天地盘 ≥13 列与三传 3 行、奇门九宫 9 行、八字四柱 4 行与大运 8 行、七政七政 7 行/四余 4 行/十二宫 12 行、金口诀四位 4 行与用爻 4 行、六爻六神 6 行等）；⑥ 八列盘面影响总表位于 1.f_sec，F01 起连续、程度合法、可选 `--manifest` 骨架字段覆盖、引用提示；⑦ 2.x 三段式标签；⑧ 原文五步 ≥4（一事一占）/≥6（终身命理·八字/紫微/七政），逐条校验原文引用/逐句白话/套到本盘(本卦/本课)/落到你(八字按金标免)/算我错或反例；⑨ 分步解读/专项断事五件套（结论/依据/术语解读/落到你/反例）；⑩ 七级评级 +（按术）层次精讲；⑪ 分歧并列（分歧 + 本报告取… + 另一说留作…）；⑫ ✅/⚠️/❌ 确定性三类；⑬ 8.1–8.n / 9.1–9.n 小节齐（逐术配置）；⑭ 附一–附六（附二「若采用」≥2、附四 ≥3 条含 ≥1 未检得、附六矩阵每行 ≥2 F 字段）；⑮ 行数/字数厚度提示（终身 500 行、一事一占 300 行量级）。
- **预检 CLI**：`scripts/draft_preflight.py <术法> <底稿.md> [--manifest <骨架.md>] [--strict] [--json]`（别名：紫微/紫微斗数、七政/七政四余）；成功 0 / 有 ✗ 为 1 / 用法错 2；`--strict` 警告亦判失败。
- **cast.py 前置门**：`cast.py <六爻|梅花|小六壬|大六壬|奇门|八字|紫微|七政|金口诀> --report-from` 在 fcfv/形制门前自动跑对应预检，有 ✗ 即拒绝出报告（`--no-gate` 调试放行）；通过打印「【预检】<术> 底稿契约通过（N 项全绿）」或警告数。择日仍走 `zeri_preflight.py` 25 项专项检查。
- **文档**：九份分术文档（`docs/六爻纳甲.md`、`梅花易数.md`、`小六壬.md`、`大六壬.md`、`奇门遁甲.md`、`八字命理.md`、`紫微斗数.md`、`七政四余.md`、`金口诀.md`）末尾各增「底稿契约 · 模板与预检（v1.16.34）」；`docs/报告设计升级总方案.md` 追加 v6 节；`cast.py` 用法头补 `draft_preflight.py` 与模板位置。
- **回归**：新增 `tests/draft_preflight_test.py`（106 项：9 份金标全过 + 别名 + 9 份模板锚点 + 12 类反例拦截（占位符/H2 缺/1.1 无盘图/1.x 表头缺失/紫微 12 宫行数/小六壬三步行数/八字大运行数/大六壬三传行数/F 程度非法/原文五步不足/缺层次精讲/缺矛盾类/附四无未检得/8.x 缺节）+ CLI 退出码）；`tests/zeri_preflight_test.py` 27 项保持通过；`doc_path_test.py` 死引用 0。
- **版本**：1.16.33 → 1.16.34 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG）。

## [1.16.33] - 2026-12-20

### 择日底稿契约固化（模板 + 预检脚本 + cast.py 出报告前置门）
- **底稿模板**：新增 `docs/templates/择日_厚解读_模板.md`——按择日 v5 同规格固化的可复制模板（十段骨架 ①–⑩、1.1 刻漏字符画、1.2 四柱+历法 2+5 格、1.3/1.4、1.5 口径校准、1.6/1.7/1.8、1.9 八列 F 表、2.x 读盘、3.x 原文五步、4.1–4.4、5.1/5.2/5.3、6.1–6.4、7 确定性、8.1–8.3、9.1–9.4、10 风险边界、附一–附六），文首附「契约速记」与四步流程。
- **预检核心**（`scripts/libs/util/zeri_preflight.py`，25 项）：十段骨架；1.1 时辰 12 地支顺序 / 吉凶 12 符号（禁尾注 F 号/括注）/ 三行图注；1.2 四柱 + 历法 2+5 格（禁塞日冲生肖/日禄）；1.3/1.4/1.6 表头行数；1.5 双轨表头 + 最长单元格 >34 字（防退化成 fc-grid、`zr-cal` 不触发）+ 处置 ≥2；1.7 十二时辰 12 行；1.8 评分瀑布 9 行含合计；1.9 F01 连续/程度合法/**决定+修正 ≤14**（首屏影响图谱上限）/`--manifest` 骨架字段覆盖/未引用提示；2.x 三件套；3.x 原文五步 ≥4 条且五要素齐全（<7 条提示补厚）；4.2 宜忌四件、4.3 本日+层次精讲+合计；5.1 四柱 4 行；5.2 表头固定「神煞 | 吉凶 | 出自 | 主什么事 | 本日成立否」、吉凶值 吉/凶、覆盖 1.3 全部神煞；5.3 标题含「置信度/confidence」、claim ≥3 且**各条之间必须空行**（防并成 1 卡、`zr-vcard` 不触发）；6.1–6.4 取谁/另一说；7 三类标记；8.1 至少 1 个 `X时（HH:MM–HH:MM）` 芯片、8.2 表头/推荐+备选/日期格式、8.3 应期三笺；9.1–9.4 与 9.4「日期（首选/备选/拟取消）」映射；⑩ 免责声明；附一–附六（附二「若采用」≥2、附四 ≥3 含 ≥1 未检得、附六矩阵每行 ≥2 F 字段）。
- **预检 CLI**：新增 `scripts/zeri_preflight.py`——`python scripts/zeri_preflight.py <底稿.md> [--manifest <骨架.md>] [--strict] [--json]`，成功 0 / 有错 1 / `--strict` 警告亦判失败。
- **出报告前置门**：`cast.py 择日 --report-from` 在 fcfv/形制门之前自动跑契约预检，有 ✗ 即拒绝出报告（`--no-gate` 显式放行调试）；通过时打印「【预检】择日底稿契约通过（N 项全绿）」。
- **金标样例对齐**：`examples/厚解读/10_择日_厚解读.md` 5.2 表补 `吉凶` 列（渲染逐字不变、结构快照 hash 不变），重出 `examples/html/10_择日.html`。
- **文档**：`docs/择日.md` 增「底稿契约 · 模板与预检（v1.16.33）」；`docs/报告设计升级总方案.md` §三十五追记 v5.3；`cast.py` 用法头补预检命令与模板位置。
- **回归**：新增 `tests/zeri_preflight_test.py`（27 项：金标 25/25 + 模板锚点 + 9 类反例拦截 + CLI 退出码）；`render_coverage_test.py`、`design_snapshot_test.py`、`doc_path_test.py`、`architecture_test.py`、`report_regression.py` 通过；两份实测底稿均预检 25/25 零警告。
- **版本**：1.16.32 → 1.16.33 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG）。

## [1.16.32] - 2026-12-20

### 择日报告多日兼容修复（v5 盘图/判词帖完整触发、题头副标动态化、神煞签谱自适应、四柱/影响图谱纠偏）
- **盘图解析容错**（`report_adapter.py` `_hours_block`）：「吉凶」行尾括注先剥离再按空格切 mark，避免尾注吞末位导致 `chart_hours` 解析失败降级为 `chart_panel`；盘图恢复 `pn-hours`（盘头五格 + 12 刻漏格 + 三列图注）。
- **5.3 判词帖恢复**（`report.py` `_head_text`）：并列题名以 `/ ／ · |` 收尾时不再被写作指令截断正则误切（修复 `5.3 结论 / 依据 / 置信度` 被截成 `5.3 结论 /`）；实测底稿 claim 间补空行，5 条结论恢复 5 张 `zr-vcard`（含置信三档刻度）。
- **题头副标动态化**（`atlas_ext/zeri.py`）：`zr-hours / zr-sources / zr-grade / zr-rubric / zr-window / zr-timing / zr-brief / zr-traps / zr-schools / zr-rules` 全部按盘面动态生成，金标样例文案逐字不变。
- **神煞签谱分谱 + 自适应**：5.2 新增「吉凶」列透传类别（`tb-ss-item cat` → `at-ss-card cat`），凶煞「不成立/泛煞/硬忌」按类别归凶煞谱；`zr-src-grid` 增 `data-n` + flex-wrap 自适应（3/4/5/7…末行自动铺满无空格，4 张 2×2）。
- **其余纠偏**：5.1 四柱牌合忌标签按问事动态生成（开业报告显示「与开业的合忌」）；1.8 无扣分显示「0」；1.2 移除日冲生肖/日禄回 2+5 格；1.9 将时辰归刻度级使决定+修正 ≤14（details 仅收取象/刻度）。
- **验收**：两实测报告 `fcfv --strict` 通过、`design_system`/`report_art` 审计全绿；`render_coverage_test.py` 全量通过（新增弹性网格断言）；`design_snapshot_test.py` 20 术一致；`doc_path_test.py` 死引用 0；`report_regression.py` 通过；规范升 v1.64（HTML KPI 同步），版本 1.16.31 → 1.16.32。

## [1.16.31] - 2026-12-20

### 择日 5.2 神煞来源二次重设计 · 神煞签谱（同一 `zeri.py` 内升级，未来全部择日报告自动生效）
- **底层改动（不另建模块）**：在 `爻狐涂知/scripts/libs/util/atlas_ext/zeri.py` 的 v5 层内重写 5.2 样式块与 `_polish_sources`（同一 `polish_v5` 链，幂等 `data-zr5`），新增 `_zr_cn` 汉字位数助手。
- **新视觉 = 神煞签谱**：
  - **勘验总览**：四态计数（`09 成立 / 01 不成立 / 03 泛煞 / 02 硬忌`，大号等宽数字按青玉 / 狐橙 / 赭金 / 朱砂着色）+ 状态比例条（按 15 张签牌的实际 `tag` 实时统计，`zrs-t-*` 类名与全局色调类隔离）；
  - **吉神 / 凶煞两谱**：8mm 实心方印「吉」/「凶」+ 12.8pt 衬线谱名 + 汉字位数（九位 / 六位）+ 该谱 `tag` 汇总；
  - **三列发丝签牌**（9 张吉神 3×3、6 张凶煞 3×2，满铺无孤格）：左 15mm 暖纸竖排神煞名（`writing-mode:vertical-rl`）+ 状态签（成立青玉线 / 不成立狐橙线 / 泛煞赭金线 / 硬忌朱砂实心），右栏 主什么事（9.2pt 粗字）/ 本日成立否（状态语义色 + 点线上边）/ 出自（6.7pt 墨淡）；不成立狐橙、泛煞赭金、硬忌朱砂（1.8mm + 浅红底）左缘细轨，成立无轨留白；编号置右上淡等宽。
  - 响应式：≤860px 两列、≤600px 单列；移动端总览改为竖排。
- **契约与测试**：`design-system/registry/components.json` 更新 `zeri-sources` requiredParts/optionalParts/notes；`design-system/blueprints/zeri.json` 追记 v5.1；`tests/render_coverage_test.py` 择日断言更新为「神煞签谱（勘验总览 4 态 + 比例条 4 段 + 2 谱 + 15 张竖名签牌 + vertical-rl + 组级汇总）」。
- **文档与样例**：`docs/报告视觉设计规范.md` 升 v1.63（新增 v1.63 修订、§7.5.22 表 5.2 行与数据契约/验收同步）；`docs/报告视觉设计规范.html` KPI 升 v1.63 并同步 6.38；`docs/报告设计升级总方案.md` §三十五追记 v5.1；`docs/择日.md` 更新 5.2 条目；重出 `examples/html/10_择日.html`（`cast.py zeri --report-from examples/厚解读/10_择日_厚解读.md`）。
- **验收**：`render_coverage_test.py` 全量通过；`doc_path_test.py` 死引用 0；择日样张 `design_system.audit_html` / `report_art.audit` / `css_clean.scan` 全绿；版本 1.16.30 → 1.16.31 全同步。

## [1.16.30] - 2026-12-20

### 择日报告 v5 典藏重设计（底层代码级，全部择日报告自动生效）
- **底层代码（同一 `zeri.py` 内追加 v5 层，不另建模块）**：在 `爻狐涂知/scripts/libs/util/atlas_ext/zeri.py` 内追加 `CSS_ZR_V5` + `polish_v5` + 逐组件 `_polish_*` 重建（复用既有 `_plain/_mk` 等助手），末尾 `CSS_V2 = CSS_V2 + CSS_ZR_V5` 并包装 `polish`（`_zr_v4_polish → polish_v5`，幂等 `body[data-zr5-done]`）；仅择日注入，未来所有择日报告自动产出同款版式。
- **视觉重设计（用户框选 16 类组件）**：
  - 全套统一 `.zr-cap` 谱头：墨方印 `data-seal`（盘/读/课/煞/方/校/裁/宜/时/评/阶/分/柱/源/留/期/候…）+ 10.6pt 衬线题 + 发丝引线 + 右副标；
  - 1.1 盘图 `zr-pan` → 十二时辰刻漏谱：盘头（48mm 日课大字 + 建除/黄道/值神/宿/评分五格，吉青玉 / 凶朱砂 / 评分 15/100）+ 十二列刻漏条（时辰 + 时柱 + 时段 + 平/凶/吉方章，凶时朱砂顶线浅底、吉时青玉顶线浅底）+ 三列读法/符号/冲煞图注；时辰细目从 `.zr-hours .zr-hc` 自动并入；
  - 1.1 读法 `zr-legend` → 读/符/避三注图例（方章 + 三色顶线）；1.2 日课全量 `zr-dayu` → 四柱牌（干/支分列 20pt，日柱狐橙）+ 历法 2+5 格（公历/农历大字，月建/建除/黄道/值神/宿五等分吉凶语义色）；
  - 1.4 时空四件 `zr-four` → 九宫方位谱（南上北下，吉神/胎神/煞方同盘，中宫日柱，南位阳贵与煞同格朱砂框）+ 五件台账（行高 flex 自动铺满，硬忌朱砂左条）；
  - 1.5 口径校准 `zr-cal` → 双轨对校谱（序号 + 事项 + 盘面/原文双轨 + 差在哪；自动判别同/异：一致青玉、分歧狐橙）；1.5 本报告的处置 `zr-rules` → 处置轴（方章序号竖轨串联）；
  - 1.8 综合评分构成 `zr-score` → 评分瀑布账（盘头 24pt 总分 + 0–100 刻度尺 + 加分/扣分统计；逐行瀑布轨 `--a/--b` 标累计区间 + 累计值；合计行狐橙描轨）；
  - 4.3 七级评级 `zr-grade` → 品第阶梯（竖轨方章序号 + 档名/判据/备注；当前赭金、本日狐橙实章）；4.3 层次精讲 `zr-rubric` → 五层净分账（净分徽章 + ±5 档刻度尺；合计「合」章；两条边界辨证朱砂「辨」章双栏）；
  - 5.1 日课四柱 `zr-pillars4` → 四柱牌（干/支分列 21pt + 本日实章）；5.2 神煞逐条来源 `zr-sources` → 神煞籍谱（吉神/凶煞分组头 + 15 行六列台账，硬忌朱砂左条 / 泛煞赭金左条 / 不成狐橙左条）；
  - 6.x 分歧并列 `zr-diverge` → 留说笺（双笺顶条 + 方形说章 + 「留」字淡印）；8.1 当日时辰取舍 `zr-window` → 进退两议（否/取实印 + 可取/须避时段芯片自动抽取）；8.3 应期 `zr-timing` → 应期三笺（左列编号 + 日期大字自动抽取）；
  - 确定性标注 `at-cert` → 「日课征信 · 三鉴」（朱砂「鉴」印 + 三类统计 + 竖排双框状态章 + 状态短横/水印 + 菱形或朱砂「×」方点条款）；5.3 判词卡 `zr-vcard` → 判词帖（朱砂「判」印 + 狐橙左脊 + 23mm 标签账行 + 置信三档刻度）。
- **契约与测试**：`design-system/registry/components.json` 更新 14 项 `zeri-*` 的 requiredParts / optionalParts / notes；`tests/render_coverage_test.py` 更新并新增择日 v5 断言 13 条（CSS 注入、三鉴录、刻漏条、日课 2+5、九宫方位谱、双轨对校、瀑布账、净分徽章、籍谱分组、应期/芯片/置信三档等）。
- **样例与文档**：`examples/html/10_择日.html` 按标准链路 `cast.py zeri --report-from examples/厚解读/10_择日_厚解读.md` 重出（`design_system.audit_html` / `report_art.audit` / `css_clean.scan` 全绿）；`docs/报告视觉设计规范.md` 升 v1.62 并新增 §7.5.22（含底层设计逻辑与数据契约）；`docs/报告视觉设计规范.html` KPI 升 v1.62 并补 6.38 节；`docs/报告设计升级总方案.md` 新增 §三十五；`docs/择日.md` 补「报告版式 · 择日 v5 典藏重设计」。
- **说明**：`10_择日_厚解读.md` 早于现行骨架字段（缺 日冲生肖/日禄/逐时行），`fcfv --strict` 骨架对拍为既有历史差异，本次视觉重设计未改底稿内容；`validate_design_system.py` 现有 2 项失败为紫微双金标未注册类名 `one/sev-2/sev-3`（既有问题，未触碰紫微文件）。
- **验收**：`render_coverage_test.py` 20 术通过；`doc_path_test.py` 全绿；版本 1.16.29 → 1.16.30 全同步（VERSION / pyproject / CITATION / mcp_server / api_server / CHANGELOG）。

## [1.16.29] - 2026-12-20

### 文档 · 金口诀报告底层设计逻辑同步入库
- **报告视觉设计规范.md**：§7.5.21 增补「一、底层设计逻辑（现行代码链路与自动生效机制）」——完整记录渲染调用链（`report_adapter → report.render → report_atlas.apply → _jinkoujue → TRANSFORMS → report_art.enrich → atlas_ext.polish("jinkoujue") → finalize_html → _inject_css → soften_ink/css_clean`）、数据入口（`_pan_essence` / `_find_terms_jkj` / `_jkj_pan`）、结构转换层（`M1–M4` 双表型、`_leftover_generic`、`_ledgers/_def_lists` 约束）、后置视觉链各层（`_r3.._r7 → _v8_polish/_v8_pan/SVG → _v11_polish → _v12_xc → _v13_xc`）、DOM 数据契约与验收/版本纪律。
- **报告视觉设计规范.html**：6.37 章节新增「底层层级职责表」（数据入口 / 结构转换 / 后置视觉链 / 样式与调用序 / 契约与验收）。
- **金口诀.md**：新增「报告渲染底层设计逻辑（v1.16.29）」章节（模块分工、调用顺序、关键实现、契约与验收）。
- **报告设计升级总方案.md**：第三十四节追加「底层设计逻辑（与代码同构）」小节。
- **验收**：`doc_path_test.py` 全绿（392 处引用 / 58 个文档，死引用 0）；版本 1.16.28 → 1.16.29。

## [1.16.28] - 2026-12-20

### 归档与文档 · 金口诀金标重出 + 求财/失物实测案例入 examples + Docs 同步
- **重出金标**：`examples/厚解读/09_金口诀_厚解读.md` 对齐最新格式（删除顶部独立 ⓪ 并入 4.1、②改「盘面解读」、④改「一眼摘要」），`fcfv --strict` 通过；以最新 v8 代码重出 `examples/html/09_金口诀.html`。
- **实测案例归档**：
  - HTML：`examples/html/09_金口诀02_求财.html`、`examples/html/09_金口诀03_失物.html`；
  - 报告 Markdown：`examples/厚解读_variants/09_金口诀_求财_报告.md`、`examples/厚解读_variants/09_金口诀_失物_报告.md`；
  - 厚解读底稿：`examples/厚解读_variants/09_金口诀_求财_厚解读.md`、`examples/厚解读_variants/09_金口诀_失物_厚解读.md`；
  - 两案均过 `fcfv --strict` 与形制门，含 v3–v8 全部金口诀图鉴。
- **Docs 同步**：
  - `docs/报告视觉设计规范.md` 升 **v1.61**：头部新增「金口诀实测案例样例（非金标）」、v1.61 修订记录、新增 §7.5.21 金口诀 v3–v8 典藏重设计（组件版式表 + 边框治理 + 验收归档）；
  - `docs/报告视觉设计规范.html`：KPI 升 v1.61 并新增 6.37 金口诀 v3–v8 章节、样例归档说明；
  - `docs/报告设计升级总方案.md`：状态表金口诀行更新，新增「三十四、金口诀 v3–v8 典藏重设计与两份实测案例归档」；
  - `docs/金口诀.md`：新增「报告版式与实测样例归档（v1.16.28）」；
  - `design-system/blueprints/jinkoujue.json`：`samples` 登记 3 份 HTML，`goldNotes` 追记 v3–v8 与归档。
- **验收**：`tests/doc_path_test.py`（死引用 0）、`tests/render_coverage_test.py`（含 v3/v6/v8 金口诀断言）、`tests/jinkoujue_shefu_regression.py` 全绿；版本 1.16.27 → 1.16.28（date-released 2026-12-20）。

## [1.16.27] - 2026-12-20

### 重设计 · 金口诀 v8 四维交叉验证「核验谱表」（谱头分布条 + 通栏六列谱表）
- **反馈**：用户再次点选 `.jk-xc-hero` 指出四维交叉验证需继续重设计，要保留高级感与设计感，且必须在底层逻辑修改、以后产出自动沿用。
- **底层重排（`atlas_ext/jinkoujue.py` 追加 `CSS_JK_V13` + `_v13_xc`）**：
  1. **谱头重做**：朱砂 12mm 实心「核」印 + 18pt 衬线大题「三径核验谱」+ 副标（逐条合验，不择一冒充）；右上四组统计改双行（大号等宽数字 18pt + 小标签，确定青玉/冲突朱砂/不确定赭金）；新增**判定分布条**（按确定/冲突/不确定实际数量自动计算宽度，青玉/朱砂/赭金三色段）；底行通栏取径图例（实线方/虚线方/点线圆）；
  2. **新增谱表列头行**：`序 / 核验项·批注 / █ 主路径 / ▢ 交叉验证 / ◌ 原文校验 / 判定`，与数据行严格同列宽对齐；
  3. **每条核验改为通栏六列谱表行**：`01` 状态色大号等宽编号 ｜ 12pt 衬线核验项 + 批注小字 ｜ 三条径各占独立列（竖发丝线分隔，行内不再重复标签）｜ 右侧实心状态方章（确定/一致=青玉、分歧/冲突=朱砂、不确定=赭金，白字）；左缘 2.6pt 状态色竖条；用爻行暖纸 + 狐橙条；
  4. **DOM 在底层重建并幂等**：`_v13_xc` 自动统计总/确定/冲突/不确定数、生成分布条与列头、将原 article 重排为六列单元，保留 `jk-xc`/`jk-xc-ok/warn/unknown`/`jk-xc-hero`/`jk-xc-seal`/`jk-xc-key`/`t-total` 等语义类，兼容旧断言；
  5. 移动端：谱头单列堆叠、隐藏列头、每行降为「号+题 / 三径纵排 / 判定章」。
- **验收**：两份实测报告重渲染（`workplace/report/金口诀_求财_20261219.*`、`金口诀_失物_20261219.*`）；分布条宽度实测 60%/20%/20%；`render_coverage_test.py` 更新为 v8 结构断言（谱头分布条 3 段、列头行、每行编号/题/三径/判定章）并全绿；`jinkoujue_shefu_regression.py`、`doc_path_test.py` 全绿；版本 1.16.26 → 1.16.27。

## [1.16.26] - 2026-12-20

### 重设计 · 金口诀 v7 「三径核验谱」（四维交叉验证通栏核验条）
- **反馈**：用户点选 `.jk-xc-grid`，认为四维交叉验证仍需重新设计，要保留高级感与设计感，并在底层逻辑修改保证后续产出自动生效。
- **底层重排（`atlas_ext/jinkoujue.py` 追加 `CSS_JK_V12` + `_v12_xc`，金口诀渲染末段执行）**：
  1. **题首改通栏两行谱头**：朱砂实心「核」印 + 15pt 衬线大题「三径核验谱」+ 副标；右上四组统计（总数/确定·一致/冲突·分歧/不确定）改大号等宽数字 19pt + 语义色（玉/朱/赭）+ 竖发丝分隔；底行通栏承「取径图例」实线/虚线/点线三径符号（与每条核验条三栏前缀符号一致）；
  2. **10 条核验条改通栏竖排**：废两列卡片，每条占整行：左侧 20mm 数字轨（16pt 等宽状态色编号）+ 左缘 2.6pt 状态色竖条（确定青玉/分歧朱砂/不确定赭金/用爻条狐橙暖纸）；右侧题名 12.6pt 衬线 + 状态方点字 + 右上批注，下方三径 1:1:1 栏（栏间竖发丝线，分别带实线方/虚线方/点线圆符号），正文 8.2pt 行高 1.7，长文不再被窄两栏挤压；
  3. **DOM 结构在底层重建**：`_v12_xc` 将原 `header` + `lanes` 重排为 `.jk-xcr-rail`（编号）+ `.jk-xcr-main`（题头 + `.jk-xc-lanes` 三栏），保留原 `jk-xc/jk-xc-ok/warn/unknown` 与 `jk-xc-hero/seal/key` 语义类；用爻条自动加 `.is-yong`；
  4. 移动端：题头单列、统计换行、核验条单列、三径纵排。
- **验收**：两份实测报告重渲染；`render_coverage_test.py` 将旧两列断言替换为 v7 三径核验谱结构断言（通栏行数、每行 rail+lanes、每条 3 径、题首印+3 图例）并全绿；`jinkoujue_shefu_regression.py`、`doc_path_test.py` 全绿；版本 1.16.25 → 1.16.26。

## [1.16.25] - 2026-12-20

### 重设计 · 金口诀 v6 核心图鉴重排（生克图/盘面提要 · 五动谱 · 生克账 · 四查账 · 核验谱 · 应期候选）
- **反馈**：用户点名四类组件重排：① 四位盘右栏五行生克图 + 盘面提要排版；② 五动三动表太简单；③ 干神将方生克断设计差且出现大灰块/空白区；④ 空亡三合六合聚管、四维交叉验证（排版漂移/灰块）、应期四候选（内文难读）需重新设计与排版；要求在底层逻辑修改，后续产出自动生效。
- **底层重排（`atlas_ext/jinkoujue.py` 追加 `CSS_JK_V11` + `_v11_polish`，仅金口诀注入、每次渲染末段执行）**：
  1. **1.1 四位盘右栏 + 盘面提要**：SVG 绘图区由 456×282 放大至 456×340、节点 138×68（更适合右栏，和左侧四位立盘等高）；右栏图头/图/图例自适应撑满；盘面提要由 2 列网格改成 `flex` 三栏通铺（首项/用爻/图例各占一栏、发丝竖线分隔，无空格、首格暖纸强调），移动端单列；
  2. **1.3 五动三动表升级为「动门谱」**：加列头（动门/主事口诀/财向·本课·反例）+ 01–06 等宽序号 + 语义色动名（财/官狐橙、贼/鬼朱砂、三动青玉、妻动赭石）+ 命中暖纸左条；新增底部汇总条「N 动入谱 · X 动命中 · Y 动未中不臆补」；
  3. **1.4 生克断改单列生克账**：取消两列网格（奇数格灰色空白消失）；每行三栏：关系名+命中章 ｜ `乙木 [克] 天空土` 关系图（源/算符实心方章/目标）｜ 断语正文；克应朱砂左缘、生应青玉左缘；`_v11_polish` 自动把底稿「乙木克天空土」拆成结构化关系；
  4. **1.7 空亡三合六合聚管**：改 2×2 + 末项通栏账册（奇数项不再留灰格），左缘语义色条（旬空朱砂/驿马石青/三合青玉/六合狐橙/聚管赭金），题名 12pt 衬线 + 方点；
  5. **四维交叉验证**：题签改为通栏横带（朱印「核」+ 三径核验谱 + 统计四数 + 三径图例右置），核验牌改两列发丝网格（10 项铺满；奇数时末项自动跨整行），每牌左缘状态色条 + 120°三栏「主路径/交叉验证/原文校验」；灰块、错位、漂移清零；
  6. **8.1 应期四候选**：改 2×2 牙版；首项加「第一应期」实心狐章 + 暖纸底、主月 27pt 狐橙大字，其余 21pt 墨字；公历日期独立行；取法区点线上移、8pt 正文可读；置信行固定底部带状态方点；
  7. 新增全局清理：剥除被降噪清空的空 `<b>`（修复「、」等空粗体残留）；移动端各组件降级规则齐备。
- **验收**：两份实测报告重渲染（`workplace/report/金口诀_求财_20261219.*`、`金口诀_失物_20261219.*`）；`fcfv --strict`、形制门全过；`render_coverage_test.py` 新增 5 条 v6 结构/CSS 断言并全绿，`jinkoujue_shefu_regression.py`、`doc_path_test.py` 全绿；版本 1.16.24 → 1.16.25。

## [1.16.24] - 2026-12-19

### 修复 · 金口诀边框治理（v5：去小标签描边 / 面板去侧框 / 原作卷宗拆盒 / 实心方章）
- **反馈**：用户指出报告仍残留很多不喜欢的「细线边框」，要求作为核心问题治理。
- **代码级修复（`atlas_ext/jinkoujue.py` 追加 `CSS_JK_V9` + `CSS_JK_V10`，仅金口诀注入）**：
  1. **小标签全部去描边**：1.1 四位立盘标签（木/阴/首/凶）、1.2 四位表属性签、1.3 五动触发签/命中章、1.4 生克章、用爻章、旺相状态签、六维/时轴等改为「字符色 + 间隔圆点」或实心方章（用爻/旺相为实色印，命中/生克为实心小方点 + 字），去掉全部 0.5pt 小方框；SVG 生克图节点去褐色描边，改暖纸底 + 五行左条；时间轴空心菱形节点改实心小方；
  2. **面板去侧框**：全部 `jk-panel` / `jk-pan-v3` 去掉左右 0.5pt 细线边，仅留上下墨线（editorial 横线定界）；移动端与表格内发丝线保留共享网格线；
  3. **3.x 原文卷宗拆掉每条独立方盒**：改连续书页式（题签 + 下沿发丝线、无四边框），2.x 盘面解读同样去四边框改章节墨线 + 行发丝线；
  4. **旺相/状态章实心化**：`jk-wxc-st` 由空心描边改实心状态色方章白字。
- **验收**：重出 `workplace/report/金口诀_求财_20261219.*`、`金口诀_失物_20261219.*`；`fcfv --strict`、形制门、`render_coverage_test.py`、`jinkoujue_shefu_regression.py`、`doc_path_test.py` 全绿；版本 1.16.23 → 1.16.24。

## [1.16.23] - 2026-12-19

### 重设计 · 金口诀 v3 典藏视觉重排（四位式盘 SVG 生克图 / 白纸墨线 / 五动谱 / 生克账）
- **反馈**：用户指出上一轮只修了结构去向，没有真正学到参考报告里的边框、底色、画图与排版手法——金口诀仍是旧的文本行盘图与米黄卡片堆。
- **代码级重排（`scripts/libs/util/atlas_ext/jinkoujue.py` 追加 `CSS_JK_V8` + `_v8_polish`，仅金口诀注入、未来报告自动生效）**：
  1. **1.1 四位盘重建为「四位式盘 + SVG 五行生克图」**：左侧四位立盘（始/主/相/成序 + 位名衬线 + 25pt 五行着色大字 + 五行/阴阳/吉凶/角色细签 + 主事注 + 用爻实心狐章），右侧内联 SVG 关系图（四节点方框 + 五行左缘色条 + 朱砂实线箭头「克」/青玉虚线箭头「生」+ 圆签字标 + 图例），边由 1.4 生克断命中项自动生成；盘底提要改两列 `jk-pm` 账条（过滤与读法图例重复的读法/符号行）；
  2. **全套图鉴改白纸墨线**：`jk-panel` 白底 + 上下墨线 + 发丝细边；`jk-cap` 改纯白题头（取消米黄底色），仅留狐橙方点 + 衬线题 + 淡墨副标；`jk-classic/jk-pos/jk-six/jk-diverge/jk-branch/jk-verify/jk-ground/jk-cross/jk-tl` 统一白底，去米黄块；`jk-classic` 引文透明底不变；
  3. **1.2 四位全量表**重排为 4 列五行顶线式盘：每位白底、五行语义顶线（木绿/火红/土赭/金鎏/水蓝）、24pt 大字、用爻行暖纸 + 狐橙顶线；
  4. **1.3 五动三动表**改账册式横行：左动名 13pt + 触发签 + 命中/未中章，右 2×2 栏（主事/求财/本课/反例），命中行暖纸 + 左狐橙条；未中行留白不臆补；
  5. **1.4 干神将方生克断**改 2 列发丝账册：克应朱砂顶线、生应青玉顶线、命中空心章、底部点线依据；`jk-yongnote` 同步白底账册化；
  6. **移动端**：四位式盘/五动谱/生克账/四位表自动降为单列或 2 列。
- **盘图顺序修正**：`pan_manifest._jkj_pan` 字符画顺序由误排的「贵神→将神→人元→地分」改回文档规定的「人元→贵神→将神→地分」，图例改「四位自上而下为人元→贵神→将神→地分（起课自下而上：地分→将神→贵神→人元）」；两份底稿图例同步。
- **验收**：重出 `workplace/report/金口诀_求财_20261219.*` 与 `金口诀_失物_20261219.*`；`fcfv --strict` 与形制门全过；`render_coverage_test.py` 新增 2 条 v3 断言（四位式盘+SVG 生克图、白底/五动横行/生克两列），全量测试 + `jinkoujue_shefu_regression` + `doc_path_test`（死引用 0）全绿；版本 1.16.22 → 1.16.23。

## [1.16.22] - 2026-12-19

### 修复 · 金口诀报告格式对齐第一波（消除通用兜底与重复面板、盘眼/术语小抄/原文白话格式归位）
- **反馈**：用户对照 `examples/html/` 多术法参考报告指出金口诀实测报告「格式偏移非常多」（盘眼显示原始字段串、术语小抄讲成六爻六亲、原文依据内重复插入「用爻取法 · 三注」、分歧块缺失、`at-mosaic/at-dossiers` 残留、章节次序漂移）。
- **渲染链路修复**：
  1. `report_adapter._pan_essence`：跳过投影后的「项目/盘面事实/影响/说明」索引表；金口诀 1.2 四位表合成读者版盘眼值（如 `乙（木·阴）`、`天空（土·阳·凶）`），并用底稿 `用爻＝…` 补全用爻摘要；`find_terms` 新增金口诀专属术语表（人元/贵神/将神/地分/用爻/五动/三动/旺相休囚/旬空/驿马）与本盘取值提取，不再出现六爻六亲词条；
  2. `atlas_ext/jinkoujue._ledgers`：移除「其余 art-ledger 一律转用爻取法 · 三注」的兜底，消除原文依据内 5 处错标面板；`_def_lists` 仅把「为什么」依据清单升级为 `jk-ground`，不再把口诀/主事五件套误标为「为什么取甲说 · 依据」；新增 `_diverge_sections` 按「要点N / Mn」标题收编分歧表（fc-grid / rec-list / at-dossiers / at-mosaic）为 `at-options` 再塑 `jk-diverge`，四处歧义全部落位；新增 `_leftover_generic` 把残留 `at-mosaic/at-dossiers` 收编为 `jk-void` 卡片或 `jk-tl` 前后事时间轴；
  3. `report_atlas._jinkoujue`：M1–M4 分歧表同时兼容 `fc-grid` 与 `rec-list` 两种落型。
- **两份金口诀底稿第一波调整**：章节次序对齐参考报告（术语小抄→盘面事实→盘面解读→原文依据→一眼摘要→分歧并列→专项断事→确定性标注→应期→趋吉避凶→风险边界→结论总结→免责声明），删除顶部独立「⓪ 一句话定性」并入 4.1；逐句白话列表统一为 `「原句」——白话`（恢复 `gloss` 组件）；6.1/6.2 改五件套 `verdict-card`；1.3 三动三行合并为一行；1.8 总表 F10–F13 原始值清洗为读者版（`乙（木·阴）` 等）；重出 `workplace/report/金口诀_求财_20261219.*` 与 `金口诀_失物_20261219.*`。
- **验收**：两份底稿 `fcfv --strict` 全过；`cast.py --report-from` 形制门全过；组件计数与 `09_金口诀.html` 对齐（jk-yongnote 1 / jk-ground 1 / jk-diverge 4 / jk-branch 1 / jk-verify 1 / jk-classic 12 / gloss 12 / bh-summary 1），`at-mosaic`、`at-dossiers`、`art-ledger`、`def-list`、`art-compare` 残留均为 0；`tests/render_coverage_test.py`、`tests/jinkoujue_shefu_regression.py`、`tests/doc_path_test.py`（死引用 0）全绿；版本 1.16.21 → 1.16.22 全同步。

## [1.16.21] - 2026-12-19

### 归档 · 七政四余两份实测案例归档冻结 + Docs 同步
- **归档冻结**：`workplace/report/qizheng_坤造_19900914_报告.{html,md}`、`qizheng_乾造_19780327_报告.{html,md}` → `examples/html/08_七政四余02_坤造19900914.html`、`examples/html/08_七政四余03_乾造19780327.html`、`examples/厚解读_variants/08_七政四余_坤造19900914_报告.md`、`examples/厚解读_variants/08_七政四余_乾造19780327_报告.md`；四份均为 v1.16.20 标准产线最终产物（`fcfv --strict` + 形制门 + Art/DS/IR 审计全绿），归档后**字节冻结**、不得改动，SHA-256 指纹记入 `docs/报告设计升级总方案.md` §三十三；`workplace/report/` 四份产物移除清空，drafts/manifest 留作溯源。
- **Docs 同步**：`docs/报告视觉设计规范.md` 升 v1.60（头部新增七政实测案例归档冻结条目 + v1.60 修订；§7.5.6 图鉴表按 v3/v4/v5 实际形态重写：星盘 4×4 环 + 盘眼、逐星等高台账、十二宫五行星曜签、格局三方印、qz-yread 流年读法谱、流年对照表、九限岁序谱、洞微十二行寿限梯阶图、逐强七行台账、前事时间轴、后事刻度谱；`qz-dongwei` 参考行更新为 v5）；`docs/报告视觉设计规范.html` KPI 升 v1.60、§6.14 标题改「v2 → v5 典藏重设计」并同步三栏面板与正文；`docs/报告设计升级总方案.md` 升 v1.27、状态表七政行更新、新增 §三十三（含四份 SHA-256 冻结指纹表）。
- **蓝图/版本/验证**：`design-system/blueprints/qizheng.json` samples 登记 3 份并追记归档冻结（`status` 仍 `draft-pending-migration`，非金标）；`doc_path_test`（死引用 0，366 处引用 / 58 个文档）、`regression_test`（346 通过 / 0 失败）全绿；`validate_design_system` 现有 2 项失败为紫微金标未注册类名 `one/sev-2/sev-3`（既有问题，与本次改动无关）；版本 1.16.20 → 1.16.21 全同步；提交并推送 origin/main。

## [1.16.20] - 2026-12-19

### 重设计 · 七政四余第三轮（去卡片墙：逐星台账 / 逐强台账 / 流年对照表 / 寿限梯阶图）
- **反馈**：用户框选 `.qz-future--years`（近三年走向）、`.qz-dongwei`（洞微百六限）、`.qz-planets`（七政落宫逐星档案）、`.qz-strength`（七政逐个断强弱）——近三年走向「上面是平的、下面模块大小不齐、排版乱」；洞微百六限「太丑，重新做」；逐星档案「两个小块下面放一个大块」；逐星强弱「跨列一大一小、体验差」。要求改底层生成逻辑。
- **代码级重做（`atlas_ext/qizheng.py`：`CSS_V5` + `_qz_future_table_v3` + `_qz_dongwei_v3` 梯阶化 + `_qz_strength_v3` 台账包装；`polish` 末执行，全部七政报告自动生效）**：
  1. **1.2/1.3 七政四余逐星档案 → 等高台账行**：移除 4 列卡 + 末卡跨两列的错落排法；改 7 行（四余 4 行）统一台账，每行四栏：五行方章 + 14.6pt 星名 + 庙旺印（命主/身宫章）｜18.4pt 落宫 + 地支章｜4 格黄经·恒星·宿度·五行（纵向标签+值）｜吉凶属性带；行高一致、斑马暖纸、命主/身宫左侧狐橙/青玉竖线；
  2. **5.1 逐星强弱 → 七行等高台账**：不再 2 列卡片与跨列末卡；每行三栏：左星印 + 15pt 星名 + 5 格力阶 + 实心强弱印｜中四件行账（单列 4 行，30mm 标签 + 值，点线分隔）｜右判词栏（强/弱/中按语义浅底）；7 或 8 个星一律满铺无空格；
  3. **8.2 近三年走向 → 横向对齐流年对照表**：移除三列高低不齐的卡片；改「行 = 大限 / 小限 / 流年星 / 判读，列 = 三年」的对照矩阵：首行墨顶线 + 墨方「流」印 + 23pt 狐橙年份 + 干支章；大限行、小限行（玉色）、流年星行（逐签单列）、判读行（暖纸 + 狐橙首句）上下逐行对齐、列宽均等；`qz-fy-col-3` 支持 3 列，CSS 预留 2–5 列；
  4. **1.7 洞微百六限 → 十二行寿限梯阶图**：废除 4×3 卡片墙与分段色条；改共同 0–100.5 岁横轴（`始/二十/四十/六十/八十/百岁` 刻度行）+ 十二行梯阶：每行左「汉字序 + 宫名 + 五行地支章」/ 岁段 / 按起止岁定位的横条（`left/width` 由占期自动换算，当前限狐橙加粗）/ 星曜签；当前行暖纸 + 狐橙左条 + 当前章；题头保留当前限卡与「洞微百六限」题签（`qz-dw-rail` 必需部件保留，无阿拉伯数字）；马前神煞置于谱尾 6×2 格。
- **验收**：`render_coverage_test.py` 更新/新增 v5 断言（逐星台账等高四栏与 4/3 格元数据、逐星强弱七行台账 + 5 格力阶、流年对照表 5 行 × 4 格且小限无转义、洞微 12 行梯阶 + 6 刻度 + 当前高亮 + 无旧网格），全量 20 术通过；重出 `examples/html/08_七政四余.html` 与两份 workplace 报告（`fcfv --strict` + 形制门 + Art/DS/IR 审计全绿）；`design_snapshot_test --update` 后复跑通过；`docs/报告视觉设计规范.md` 升 v1.59、`.html` KPI 同步、`docs/报告设计升级总方案.md` 升 v1.26 并新增第三十二节；版本 1.16.19 → 1.16.20 全同步。

## [1.16.19] - 2026-12-19

### 重设计 · 七政四余第二轮（流年读法谱 / 近三年走向 / 九限岁序谱 / 逐星强弱自适应 / 洞微寿限谱）
- **反馈**：用户框选 8.2「近三年走向」、`2026 年具体怎么读` 裸段落、8.1「一生的限段与重心转移」、5.1「七政逐个断强弱」、1.7「洞微百六限」，指出：① 紫微金标有「流年读法谱 `zw-yread`」，七政仍是裸文字段落（未学习金标）；② 近三年走向版面未对齐金标；③ 限段图「非常丑」；④ 逐星强弱 7 张卡留空一段、8 张才填满，且不够好看；⑤ 洞微百六限「非常丑」；要求全部在生成底层逻辑重做，未来产出自动同标准。
- **代码级重做（`scripts/libs/util/atlas_ext/qizheng.py`：`CSS_V4` + `_qz_yread_v3` / `_qz_limits_v3` / `_qz_dongwei_v3` / `_qz_future_v3` / `_qz_strength_v3`，仅七政注入、`polish` 末执行）**：
  1. **8.2 流年读法谱 `qz-yread`**（对齐紫微 `zw-yread`）：把 `p.source-p.point`「XXXX 年具体怎么读」及紧邻「今年的正确姿势」段自动转图版——墨方「读」印 + 流年读法题头 + 21pt 狐橙年份 + 干支章 + 太岁/小限/洞微胶囊 + 「断」一年定调（狐橙左牌）+ 象/行/忌/注 四色分类读法卡（2 栏弹性、奇数末卡整行铺满）；并在 `report_adapter._gate_structure` 加硬门：七政底稿含「XXXX 年具体怎么读」而 HTML 无 `.qz-yread` 即拒出报告；
  2. **8.2 近三年走向**：流年干支提至年份头（`zwf-year span`）、大限行加「大限」小签、小限独立玉色签（`zwf-m--xx`）、流年星要点按「；」拆成 2 列飞星签（`qz-fs`，奇数末签跨行）、判读成暖纸狐橙左条判词带（首句狐橙 9.8pt）；
  3. **8.1 限段·九限岁序谱**：由直白五列账册改纸本时间轴——左缘连续竖轨 + 菱形节点（当前节点狐橙实心放大）、限名/19pt 岁段/宫位/五行宫星签/主题五栏，当前行暖纸 + 「当前」章；宫内星在 polish 拆五行签；
  4. **5.1 逐星强弱**：修复奇数卡留空——`:last-child:nth-child(even)` 跨两列（7 个满铺、8 个正好四行），并复位旧 `nth-last-child` 规则；重做视觉：五行方章 + 15pt 星名 + 5 格力阶（强青玉/弱朱砂/中赭金）+ 实心强弱印 + 四件行账 + 暖纸判词带 + 五行字水印；
  5. **1.7 洞微百六限**：废除左竖题签卡片堆，改**寿限谱**——题头（洞印 + 题名 + 起例注 + 当前限卡）→ **比例寿限尺**（十二限按年数比例通栏分段，当前段狐橙）→ 4×3 十二限谱（汉字序/宫名 + 五行地支章/岁段/年限条/星曜签，当前卡暖纸狐橙顶线 + 当前章）→ 马前神煞 6×2 格；当前限由占期与生成时间自动判定；全部汉字数字、保留 `qz-dw-rail` 等必需部件。
- **契约/测试/文档**：`tests/render_coverage_test.py` 新增 5 条 v4 断言（qz-yread 图版与裸段落清除、近三年走向四段结构、九限时间轴、7 卡 + 5 格力阶 + 7/8 自适应 CSS、寿限尺 12 段 + 四列谱 + 当前高亮）；重出 `examples/html/08_七政四余.html` 及两份 workplace 七政报告（`fcfv --strict` + 形制门 + Art/DS/IR 审计全绿）；`design_snapshot_test --update` 仅七政 hash 更新后复跑通过；`docs/报告视觉设计规范.md` 升 v1.58、`.html` KPI 同步、`docs/报告设计升级总方案.md` 升 v1.25 并新增第三十一节；版本 1.16.18 → 1.16.19 全同步。

## [1.16.18] - 2026-12-19

### 重设计 · 七政四余 v3 典藏重设计（对齐 06_八字 / 07_紫微金标语言）
- **反馈**：用户框选七政四余样张 `08_七政四余.html` 与两份实测报告的 11 类图鉴（`figure.pan-card` / `qz-planets` / `qz-remainders` / `qz-palaces` / `qz-geju` / `qz-dongwei` / `qz-fourqa` / `qz-strength` / `qz-four` / `qz-limits` / `qz-future`），指出「不符合最低标准、没有高级感与设计感、与其他命理报告存在严重风格漂移」，要求重新设计格式与排版。
- **根因**：七政 v2 图鉴停在「统一白卡 + 细描边」层级；1.1 盘图沿用通用字符画解析（还会丢亥宫/错位）；8.4 后事观察刻度 >5 节点时落回通用 `at-years` 卡片墙；多数组件缺显式展示字号/方章/五行语义色与纸本层级。
- **代码级重做（`scripts/libs/util/atlas_ext/qizheng.py`：`CSS_V3` + `_qz_v3_enhance`，仅七政注入、`polish` 末执行，未来全部七政报告自动生效）**：
  1. **1.1 星盘盘图**：以 1.5 十二宫表为事实源重建 4×4 环盘（地支定位）+ 中央 2×2 盘眼（墨方盘印 + 22pt 命宫地支 + 星座标 + 命主/身宫/命度/昼夜/四柱/相位胶囊）；宫格带地支水印、强/弱宫细签、五行着色星曜签（`qz-wx-*`）与命/身方章/暖纸高亮，顺带修复骨架盘图丢亥宫与错位；
  2. **1.2/1.3 逐星档案**：五行实心方章 + 14pt 星名 + 庙旺/陷印章 + 17pt 落宫大字 + 2×2 黄经宿度五行账 + 吉凶页脚带，命主/身宫自动加章与暖纸狐橙顶线；
  3. **1.5 十二宫图鉴**：逐星拆签成五行浅底胶囊（庙旺青玉 / 陷朱砂）、空宫虚签、命宫/身宫高亮与方章、强/弱宫顶线；
  4. **1.6 格局**：成立/临界/不成立改实心方章 + 语义色题头 + 标签行账；**1.4 相位**：18pt 角度大字 + 吉/凶/中实心印；
  5. **8.1 限段**：3×3 卡片墙改纸本九行账册（限名 / 18pt 岁段 / 宫位 / 宫内星 / 判读，当前行暖纸 + 狐橙左条 + 当前章）；
  6. **8.2/8.4**：`qz-future--years` 大号狐橙年份列卡；`qz-future--obs` 弹性刻度谱，通用 `at-years` 后事卡片自动转专属刻度谱；**8.3 前事反推**改纸本时间轴；
  7. **2.5/4.x/5.1/5.2**：`qz-fourqa` 方印 + 三色左条、`qz-grade/scores/why/six` 字号与细线精修、`qz-strength` 2 列档案卡（末张奇数跨列）、`qz-four` 五行顶线 + 方章 + 暖纸「落到你」带、`qz-dongwei/qz-daxian` 限谱精修。
- **契约/测试/文档**：`tests/render_coverage_test.py` 新增 7 条七政 v3 结构断言（星盘 12 格 + 盘眼、逐星/四余五行方章、十二宫星曜签/空签、格局/强弱/四余、限段九行账册、8.2/8.4 专属谱、洞微 12 限 + 马前 12 神）；`design_snapshot_test.py --update` 仅七政结构 hash 变化后复跑通过；重出 `examples/html/08_七政四余.html` 与 `workplace/report/qizheng_坤造_19900914_报告.{md,html}`、`qizheng_乾造_19780327_报告.{md,html}`（`fcfv --strict` 与形制门全绿）；`docs/报告视觉设计规范.md` 升 v1.57、`.html` KPI 同步、`docs/报告设计升级总方案.md` 升 v1.24 并新增第三十节；版本 1.16.17 → 1.16.18 全同步。

## [1.16.17] - 2026-12-19

### 归档 · 紫微两份实测案例迁入 examples 并同步 Docs
- **归档**：`workplace/report` 的坤造 1990-09-14（女命）与乾造 1978-03-27（男命）两份完整报告迁入 `examples/`：
  - HTML → `examples/html/07_紫微03_坤造19900914.html`、`examples/html/07_紫微04_乾造19780327.html`；
  - 报告 Markdown → `examples/厚解读_variants/07_紫微_坤造19900914_报告.md`、`examples/厚解读_variants/07_紫微_乾造19780327_报告.md`；
  - 原 `workplace/report` 仅保留 `v116_samples/`。
- **两案内容要素**：`zw-yread` 流年读法谱、`zw-zashi` 十二宫杂曜谱、`zw-shier` 四组十二神谱、8.1 大限岁序谱 v2（含判读列）、格局鉴定短定级印文、`art-diverge` 多派自适应；底稿补齐命主/身主/杂曜/四神（F01–F49），`fcfv --strict` 通过、`report_art` / `design_system` 审计全绿。
- **Docs 同步**：`docs/报告视觉设计规范.md` 升 v1.56（新增「紫微实测案例样例（非金标）」清单与 v1.56 修订条）；`docs/报告视觉设计规范.html` KPI 升 v1.56、更新日期 2026-12-19；`docs/报告设计升级总方案.md` 升 v1.23 并新增「二十九、紫微两份实测案例归档」；版本 1.16.16 → 1.16.17 全同步。

## [1.16.16] - 2026-12-19

### 新增 · 紫微流年读法谱 `zw-yread`：8.3「XXXX 年具体怎么读」段落 → 读法图版（全量自动）
- **反馈**：用户框选 8.3 下方 `.source-p.point`「2026 年具体怎么读」，指出整段文字缺乏视觉体验与设计感；要求按紫微现有视觉体系重做成图，并改在底层产出逻辑，保证以后所有报告自动达标。
- **实现（`scripts/libs/util/atlas_ext/ziwei.py`：`_zw_yearread` + `_zw_yearread_parse` + `CSS_V2` 追加段，仅紫微注入，polish 末尾执行；无该段落零副作用）**：
  1. **年份题首**：墨方「读」印 + 「流年读法」kicker + 源标签标题 + 21pt 狐橙年份 + 干支（从流年编年当前年卡/Rst 取）+ 括注/流年命宫梗概胶囊；
  2. **三层叠读卡** `.zrd-layers`：解析「把三层叠起来看——…；…；…」或「生年忌 / 大限忌 / 流年忌」三句，横排 3 卡（限/年/运/生 方章 + 衬线主句 + 白话随注）；
  3. **压力热力谱** `.zrd-heat / .zrd-bars`：解析十二宫分数（兼容「兄弟/父母/交友各 1.5」「4.0（高压）」「4.0 高压（重点）」），按分数降序双栏横条（≥4 朱砂 / ≥3 狐橙 / ≥2 赭金 / <2 墨灰），最高行朱砂高亮 + 重点/最高签；≤3 条自动单栏；
  4. **分类读法卡** `.zrd-notes / .zrd-note`：剩余句子按语义归为 断·一年定调 / 吉·好消息 / 行·正确姿势 / 后·前瞻 / 姿·前瞻 / 注·读法底账，2 栏网格 + 末张奇数整行铺满 + 方章与顶部语义色线，保留原 `<b>` 句眼、全文零丢失；
  5. **门禁与自适应**：`report_adapter._gate_structure` 新增——紫微底稿含「XXXX 年具体怎么读」而 HTML 缺 `.zw-yread` 即拒出报告；≤760px 单列；命名避开既有 `zwy-*`（流年编年）冲突，统一 `zrd-*`。
- **契约/测试/文档**：`components.json` 注册 `zw-yread`（family ziwei，requiredParts/optionalParts/notes）；`tests/render_coverage_test.py` 新增金标 `.zw-yread` 断言（3 条热力条 + 官禄宫 hot + 3 张读法卡）、双金标断言、男性报告式段落解析回归（三层 3 条 / 4 宫降序 / 定调·吉象·前瞻分组）；重出紫微双金标与两份 workplace 报告（均含 `zw-yread`）；`design_snapshot_test --update` 仅 `ziwei` 更新基线；规范 md/html 升 v1.55、方案 v1.22；版本 1.16.15 → 1.16.16 全同步。

## [1.16.15] - 2026-12-19

### 变更 · 紫微斗数两份金标示例按最新盘式文档重出（底稿 1.2 补命主/身主与杂曜·四神说明）
- **紫微示例底稿同步**（`examples/厚解读/07_紫微_厚解读.md`）：1.2 十二宫全量表后补两段盘式说明——`命主 / 身主`（依 F31、F32：命主禄存·命宫戌支起，身主火星·生年午支起）与 `杂曜与四组十二神`（依 F33–F44，逐宫值见 1.6 总表，渲染时在 1.2 后自动生成「十二宫杂曜谱」「四组十二神谱」）；不改 1.2 表列结构（保持 7 列以正常生成 `.zw-palaces`，避免表宽变化导致 1.2 转换失配）。底稿 `fcfv --strict` 通过（44 行）。
- **两份金标重渲染**：`examples/html/07_紫微.html`、`examples/html/07_紫薇02样例.html` 按标准产线 `report_adapter.emit_from_source` 从更新后底稿重出并逐字节一致——含最新版 8.1 纸本谱牒岁序谱（4 行含判读）、`zw-zashi` 十二宫杂曜谱（12 宫 / 35 杂曜）、`zw-shier` 四组十二神谱（13 行）、`zw-palaces` 十二宫图鉴 12 格；`report_art` / `design_system` 审计全绿、0 泄漏 0 兜底。
- **测试/基线**：`render_coverage_test`、`design_snapshot_test`（`ziwei` 结构快照更新）、`pan_manifest_test`、`doc_path_test` 全绿；版本 1.16.14 → 1.16.15 全同步。

## [1.16.14] - 2026-12-19

### 变更 · docs 升为单一事实源：各术法「盘式与字段全表」回写下午升级字段 + docs↔骨架自动对拍
- **反馈**：用户指出上一版只在 `pan_manifest` / 测试里补字段是在重复造轮子，骨架与底稿本应由 `docs/<术法>.md` 驱动；下午升级只写了各术法文末「v1.7–v1.15 增补」，正表「盘式与字段全表」未回写，导致 doc/骨架各写各的口径、升级即漂移。
- **docs 正表回写（11 术法分册）**：`紫微斗数.md`（命主/身主/杂曜/长生·博士·岁前·将前四组十二神 + 输出格式字段组同步）、`六爻纳甲.md`（卦位/卦身/卦体/反吟伏吟/日冲旺衰/暗动）、`小六壬.md`（掌位/口诀）、`大六壬.md`（旬首/旬空/三传遁干）、`八字命理.md`（神煞 7 类 61 条/未命中）、`七政四余.md`（命主/身宫/命度/昼夜/宿度/状态/马前神煞/洞微大限）、`金口诀.md`（旬空/驿马/四位空马）、`风水堪舆.md`（玄空元运/坐向/格局/山星/向星/运星）、`梅花易数.md`（外应取象）、`择日.md`（日冲生肖/日禄）、`奇门遁甲.md`（九星还原；暗干补实值来源）；同步 `RULE_SPEC_盘面覆盖.md` §4.1 字段组。
- **docs → 骨架自动对拍**：11 份分册在「盘式与字段全表」下新增标准化的 `### 骨架字段契约（docs ↔ pan_manifest 自动对拍）` 表；`tests/pan_manifest_test.py` 删除手写 `must_fields` 关键词 Tuple，改为 `doc_contract()` 直接解析 docs 契约表，逐项校验（a）契约字段已回写进 docs 正表、（b）契约字段已出现在 `pan_manifest` 生成骨架（六爻反吟伏吟/日冲旺衰为条件行，按本盘触发出行）；docs 一加字段而骨架/底稿没跟上测试即红。风水校验用例改用带坐向的真实起盘参数（`fengshui 1990 坐北朝南 男`）。
- **测试**：`pan_manifest_test` 全绿（13 术骨架行数/编号/八列/档位/盘图/附录/对拍 + docs 契约对拍）；`doc_path_test`、`regression_test` 全绿；版本 1.16.13 → 1.16.14 全同步。

## [1.16.13] - 2026-12-19

### 修复 · 紫微报告三处排版漂移 + 骨架/底稿同步下午升级字段（命主身主/杂曜/四组十二神）+ 奇门骨架暗干/九星还原
- **反馈一（格局鉴定印文漂移）**：用户指出 `.zw-geju` 最后一行 `.zg-seal b` 显示整句「规则判凶·破格，原文与规则冲突（见⑤）；不入命格，只作兄弟宫取象」，与上排短定级（半格 / 弱成）格式漂移。
  - 新增 `report_atlas._zw_split_verdict()`：括号前按逗号取短定级（结果「规则判凶·破格」）、括注余句作随注（「原文与规则冲突（见⑤）」）、括号后余句并入「本盘实况」；`.zg-seal span` 加 `text-wrap:balance`。
- **反馈二（8.1 大限岁序谱展示过少 / 重新设计）**：用户指出 8.1 岁序谱只展示四列（限名/年龄/阶段/宫位），丢掉底稿 8.1 表第五列「判读」。
  - 8.1 `.zw-acts` 重做为**纸本谱牒行账**：题签 + 左岁序竖轨（连续竖线 + 菱形节点，当前狐橙实心）+ 四栏行（限名 / 18pt 年龄+当前角章 / 阶段章 / 宫位 + `.zwa-note` 判读原文）；当前行暖纸底 + 狐橙左条；纵向流式，任意段数（4/5/12…）无孤格，≤760px 收单列；通用 `.tb-jr` 分支同步结构。
- **反馈三（2026 年具体怎么读退化成裸文字 / 与金标漂移）**：底稿写作 `**2026 年具体怎么读**（虚岁 49…）：正文`，因粗体标题后带括注，`_lead_html` 未识别 → 整段落 `p.source-p` 裸文字；金标因带 `（依 F…）` 引用括注被剥离后正常收敛为 `.source-p.point` 标签块。
  - `report._lead_html` 正则支持 `<b>标题</b>（括注）：正文`，括注随正文保留；`_normalize_structures` 按原规则收敛为 `.source-p.point` 标签点（与金标同版式）。
  - `report._public` 新增写作约束括注剔除（第二人称 / 连续成段 ≥80 字 / 不少于 N 字），防写作说明泄漏进读者版。
- **反馈四（暴露底层问题：下午 docs/盘面升级未同步进骨架与底稿）**：用户发现两份测试报告没有 `zw-zashi` 十二宫杂曜谱与 `zw-shier` 四组十二神谱，而金标 07 有。核查：`pan_manifest._ziwei_rows` 与 `atlas_ext/ziwei.py` 已支持新字段，但 `workplace/manifest` 两份骨架生成于 13:54（早于下午 15:31 的升级），底稿随之没有 命主/身主/杂曜/四组十二神 → 组件零副作用不生成；另查出 `pan_manifest._qimen_rows` 的「暗干」仍标缺参数、且未用「九星还原」。
  - **骨架修复**：`pan_manifest._qimen_rows` 暗干改用 `時家奇門.暗干` 九宫实值、`星（九宫）` 优先用 `九星还原`（乾宫「芮·禽」= 天芮+天禽同宫）；`_pt_ziwei` 新增「表 D · 命主／身主与十二宫杂曜·四组十二神」。
  - **回归守护**：`tests/pan_manifest_test.py` 为 13 术骨架加 v1.7–v1.15 升级字段必含断言（紫微 命主/身主/杂曜/长生/将前/表 D、奇门 暗干非缺参数且含「芮·禽」等）；只读旧样张 `六爻_FCFV样例.md` 不接受新增「日冲旺衰／反吟伏吟」，对拍时单列豁免。
  - **两份 workplace 骨架重生成 + 底稿回填**：按当前 `cast.py zhiwei … --manifest` 重出 `workplace/manifest/ziwei_男命_19780327.md` / `ziwei_女命_19900914.md`（F01–F49）；两份底稿 F 号整体顺延（旧 F12–F47 → F14–F49）、插入 F12 命主 / F13 身主（男命 廉贞 / 火星；女命 文曲 / 火星）、十二宫 F 行补杂曜与长生·博士·岁前·将前实算值、同步编号对照/统计/附五（49 行，`fcfv --strict` 通过、骨架对拍 0 漏行）。
- **契约/测试/文档**：`components.json` `zw-acts` 更新为纸本谱牒行账（补 `zwa-detail` / `zwa-note` / `zwa-agebox`）；`render_coverage_test.py` 更新岁序谱断言（12 宫杂曜/四神 + 判读 4 条）并新增印文归一、带括注导语收敛断言；重出紫微双金标与两份 workplace 报告（现均含 `zw-zashi` 十二宫杂曜谱 + `zw-shier` 四组十二神谱）；结构快照 `ziwei` / `hunhe` / `cezi` / `qita`（其他）更新基线；规范 md/html 升 v1.54、方案 v1.21；版本 1.16.12 → 1.16.13 全同步。

## [1.16.12] - 2026-12-18

### 变更 · 紫微报告两处多派/多段版式重做（分歧天平 4 派 2×2 / 5 派起自适应 + 8.1 大限岁序谱）
- **反馈与根因**：用户框选紫微报告 5.5「分歧三」与 8.1「一生四段与关键大限」：① `.art-diverge .dv-sides` 3 派并立很好看，但甲乙丙丁 4 派时 `cols = min(len(sides), 3)` 仍套三栏网格 → 第 4 位掉到第二行左侧、右半屏大片留白；② 8.1 `.zw-acts` 固定 4 栏网格，5 段时第 5 段掉行孤格、排版拥挤；整体设计感不足，且后续段数更多时无适配。
- **代码级重做（未来全部报告自动生效）**：
  1. **分歧天平多派自适应**（`scripts/libs/util/report_art.py`：`_enhance_diverge` + `ART_CSS`）：2/3 派维持原并立；4 派改 `cols-4` 2×2 铺满（`gap:4mm 5mm`）；5 派起改 `cols-many` 弹性换行（`flex:1 1 30%;min-width:54mm`，末行自动等分铺满）；字签扩为「甲乙丙丁戊己庚辛壬癸」（10 派以上用序号）；5/6 派补顶线语义色（松绿 `#5B6E5A` / 梅紫 `#7A4E6B`）；≤640px 全部改单列。
  2. **8.1 大限岁序谱**（`scripts/libs/util/report_atlas.py`：`_ziwei` 8.1、通用 `.tb-jr` 分支、`ATLAS_CSS`）：取消旧 4 栏固定网格，改为纸本牙版——题签 `.zwa-cap`（狐橙方点 + 「大限岁序谱」+ 共 N 段 · 当前第几限岁段）+ `.zwa-track`（`flex-wrap` + `gap:1px` 发丝线）+ `.zwa`（连续岁序轴 `::before` + 菱形节点 `::after`、20pt 衬线年龄附小字「岁」、阶段细线章、宫位点线注脚；当前段暖纸底 + 狐橙顶条 / 实心菱形节点 / 实心阶段章；阶段文字已是「当前」时不再重复角章）。段数自适应：≤5 段等分一行、6 段 `n-6` 3×2、7 段起 `n-many` 4 列换行且末行等分铺满、≤760px 2 列、≤480px 单列。
- **契约与测试**：`components.json` `zw-acts` 更新为「大限岁序谱」（optionalParts 补 `zwa-cap` / `zwa-track` / `n-6` / `n-many`，notes 更新）；`tests/render_coverage_test.py` 新增紫微 8.1 岁序谱结构断言、双金标岁序谱断言、分歧天平 4 派 2×2 / 5 派 `cols-many`（甲乙丙丁戊）断言。
- **重出与验收**：紫微双金标 `examples/html/07_紫微.html`、`examples/html/07_紫薇02样例.html` 按标准产线重出并保持逐字节一致；`workplace/report/ziwei_女命_19900914`、`ziwei_男命_19780327` 两份按标准产线重出，底稿 `fcfv --strict` 通过，`report_art` / `design_system` 审计全绿、`css_clean` 死声明 0；七政四余样例 `examples/html/08_七政四余.html` 同步重出（5.5 四派分歧由旧 `cols-3 cols-4` 归一为 `cols-4`）；结构快照 `ziwei` 与 `qizheng` 更新基线。规范 md/html 升 v1.53、方案 v1.20；版本 1.16.11 → 1.16.12 全同步。

## [1.16.11] - 2026-12-18

### 重设计 · 金口诀基础盘面四谱纸本重排（四位式盘 / 空马 / 计数 / 旺相五栏 / 四查账册）
- **反馈与根因**：用户框选 1.2 `.jk-four`（含 `.jk-kongma`）/计数 `.jk-tally`、1.6 `.jk-wx`、1.7 `.jk-void`，指出旧版无高级感且存在大面积空白。根因：旧 `@media (min-width:761px)` 把 `.jk-four` 改 2×2 大间隙卡阵，后并入的 `.jk-kongma` 仅占一格 → 右半屏整块空白；`.jk-wx` 旧 `_fill_grids` 按 3 列补 `jk-fill(span 2)` 与 5 栏互废产生空格；`.jk-void` 仅为平铺 2×2 无版式层次。
- **代码级重排（`scripts/libs/util/atlas_ext/jinkoujue.py`：`CSS_JK_R7` + `_r7_polish`，仅金口诀注入、`polish` 末尾执行；未来全部金口诀报告自动生效）**：
  1. **四位并列式盘**：`.jk-four.jk-panel` 改 `grid-template-columns:repeat(4,1fr)` + `gap:1px` 发丝线；题头 `.jk-cap` 与空马 `.jk-kongma` 均 `grid-column:1/-1` 通栏（零空白）；每位 `.jk-row` 纸本立卡：序号+位名行 / 五行语义色字牌（`data-wx` → `--jk-el-c`，≥4 字自动 `.jk-longchar` 15.8pt 缩排）/ 四枚属性签 / 底部虚线主事账；用爻行暖纸渐变 + 2.2pt 狐橙顶线 + 实心「用爻」章。
  2. **空马通栏谱**：题签改统一 `.jk-cap` 风（朱砂「空」印 + 标题 + 副题），左 64mm 双印并列（旬空朱砂 / 驿马青玉）+ 右四位空马章四列等分；命中位暖纸底 + 狐橙顶线 + 实心方章。
  3. **计数账册**：`.jk-tally` 双栏左题右值 + 纸底注。
  4. **旺相五栏弹性谱**：`.jk-wx.jk-panel` 改 `display:flex;flex-wrap:wrap;gap:1px`，五张 `.jk-wxc` `flex:1 1 0` 等分铺满；`_fill_grids` 移除 `.jk-wx` 补跨列逻辑并清旧 `jk-fill`；卡顶 1.8pt 状态色线（旺青玉/相狐橙/死朱砂/囚赭/休墨灰）+ 五行大字五行色 + 9mm 旺相休囚方章 + 在位/无位签 + 底部虚线判语。
  5. **四查账册**：`.jk-void-grid` 2×2 牙版；每格左侧 21mm 题签轨（色点 + 11.2pt 大題 + 竖分线 + CSS counter `01` 序号）+ 右侧判语；四格顶线分色（旬空朱砂/三合青玉/六合狐橙/聚管赭金）。
- **Docs 同步**：`docs/报告视觉设计规范.md` 升 v1.52 并新增 §7.5.20；`docs/报告视觉设计规范.html` KPI 同步 v1.52；`docs/报告设计升级总方案.md` 升 v1.19 并新增「二十一、金口诀基础盘面四谱纸本重排（R7）」。
- **测试/验收**：`tests/render_coverage_test.py` 金口诀新增 4 条断言（四位式盘 4 列通栏 + 空马跨全行；五行语义色/用爻章/长字缩排；旺相五栏无 `jk-fill` + `data-wx/data-st`；四查账册四语义色 + `jkvoid` 计数）。`09_金口诀.html` 按标准产线重出，`fcfv --strict` 通过（29 行总表），`report_art` / `design_system` 审计全绿、`css_clean` 死声明 0；版本 1.16.10 → 1.16.11 全同步。

## [1.16.10] - 2026-12-18

### 同步 · 紫微十二宫杂曜谱 (`zw-zashi`) / 四组十二神谱 (`zw-shier`) 双金标与底稿 + 契约守护
- **底稿同步（`examples/厚解读/07_紫微_厚解读.md`）**：1.6 盘面影响总表标题由 `F01–F30` 更正为 `F01–F44`（实有 44 行），附五「链路完整率」回指同步为 `F01–F44`；底稿 `fcfv_test --strict` 通过（总表 44 行，五率 100%）。
- **双金标重渲染（`examples/html/07_紫微.html`、`examples/html/07_紫薇02样例.html`）**：均按标准产线 `report_adapter.emit_from_source` 从同一份底稿重出并保持一致——`.zw-zashi` 十二宫杂曜谱 12 宫格 / 35 颗杂曜 / 命宫·福德（身）2 格高亮、`.zw-shier` 四组十二神谱 12 行 × 4 组 / 5 列表头 / 2 行高亮 / 48 格值，均位于 1.2 十二宫全量表之后（同序：命→兄→夫→子→财→疾→迁→友→官→田→福→父）。
- **代码级守护**：`report_adapter._gate_structure` 新增——紫微底稿同时含「杂曜」「将前」字段时，必须产出 `.zw-zashi` 与 `.zw-shier`，缺一拒出报告（未来所有紫微报告自动同标准；`atlas_ext/ziwei.py` 数据源为 F 表十二宫卡，旧稿无字段零副作用）。
- **测试**：`tests/render_coverage_test.py` 增强紫微断言——主样张须 35 杂曜 / 2 格命身高亮 / 四组 48 格值 / 标题「十二宫杂曜谱」「四组十二神谱」，并校验两份金标 `07_紫微.html`、`07_紫薇02样例.html` 均含 12 宫杂曜谱与 13 行四组十二神谱。版本号 1.16.9 → 1.16.10 全同步。

## [1.16.9] - 2026-12-18

### 修复 · 八字神煞群谱 (`bz-shensha`) 数据补齐 + 旧稿兜底解析 + 4 份底稿/样例同步
- **问题**：3 份 `06_八字_*_报告.md` 与 `06_八字_坤造样例_厚解读.md` 的 1.3 神煞表只有部分命中项（6/6/4/7 项），且无机器可读的未命中清单，渲染出的 `.bz-shensha` 只有 6/6/4/7 张卡、缺「未命中」分组；主样例 `06_八字.html` 组件已出 34 项未命中清单，但其后仍残留旧稿 `未命中（余 21 项未中）…` 段落，与新清单重复且数字矛盾。
- **修复（代码级，今后所有八字报告自动同标准）**：`atlas_ext/bazi.py`——① `_legacy_cats` 优先读旧 `at-ss-pos2` 的 `title` 完整落点（再由 `_short_loc` 压成金标短章），老表兜底不再只拿到缩写；② 新增 `_legacy_miss(soup)` 从旧稿「未命中（…）：A、B、C等」段落解析完整未命中清单；③ 新增 `_drop_miss_para`：组件已渲染 `未命中 N` 分组后移除其后旧稿同义段落，消除重复与数字打架。
- **底稿同步（4 份 `examples/厚解读_variants/06_八字_*`）**：1.3 神煞表全部替换为引擎实算 `shensha.analyze` 全量命中项（含类别/神煞/落点/吉凶/传统含义）与完整未命中清单——
  - `06_八字_坤造19920318_报告.md`：命中 19 项（贵人 4／文星 3／婚姻 2／特殊 1／凶煞 9），未命中 42；
  - `06_八字_坤造20000720_报告.md`：命中 17 项（贵人 4／婚姻 1／特殊 4／凶煞 8），未命中 44；
  - `06_八字_乾造19881103_报告.md`：命中 11 项（贵人 5／文星 1／婚姻 1／动迁 1／特殊 1／凶煞 2），未命中 50；
  - `06_八字_坤造样例_厚解读.md`：命中 17 项（贵人 6／文星 3／禄财 1／婚姻 1／动迁 1／凶煞 5），未命中 44；F31 神煞行同步改为 17 项命中／44 项未中。
- **生产链路重渲染**：`06_八字.html`（主样例）与 `06_八字02_坤造19920318` / `06_八字03_坤造20000720` / `06_八字04_乾造19881103` 按标准产线重出，分别产出 27 卡+34 未命中、19+42、17+44、11+50，旧残缺未命中段落全部移除；`06_八字_坤造样例_厚解读.md` 渲染验证同样产出 17 卡+44 未命中。
- **契约与守护**：`report_adapter._gate_structure` 新增「八字底稿含神煞即必须产出 `.at-ss.bz-shensha`」硬门；`tests/render_coverage_test.py` 强化主样张断言（27 卡 + 34 未命中 + 无旧段落）并新增 4 份变体神煞卡数/未命中数/无旧段落断言。主样例与坤造样例 `fcfv_test --strict` 均通过；版本号 1.16.8 → 1.16.9 全同步。

## [1.16.8] - 2026-12-18

### 修复 · 大六壬旬遁组件 (`lj-xundun`) 解析健壮性 + 3 份变体底稿与样例同步
- **问题**：3 份大六壬变体底稿未按规范给齐「旬首 / 旬空 / 三传遁干」：`生意成交` 旬空值带括注、三传遁干为旧稿格式「初丑遁乙（比肩）；中戌旬空无遁干；末未遁辛（乙木之官鬼）」，`_lr_xundun` 正则只认「初传遁乙(木)」导致遁干解析失败、只渲染出旬空残块；`感情心意` 旬空值为「—」不适用且无旬首/三传遁干；`出行顺利` 缺旬首/三传遁干，两份报告完全无 `.lj-xundun`。
- **修复（代码级，今后所有大六壬报告自动同标准）**：`atlas_ext/daliuren.py` 新增 `_lr_parse_dungans`（兼容规范格式、旧稿写法与繁简「初传/初傳」，括号内非五行时按天干补五行：乙→木、辛→金等）；`_lr_xundun` 取卡跳过占位值（`—` / `不适用` / `待判`），旬首/旬空/三传遁干齐全时按纸本「旬遁」版式挂在 1.5 `lj-signs` 内。
- **变体底稿同步（`examples/厚解读_variants/04_大六壬_*_厚解读.md`）**：
  - `生意成交`：F23 旬空归一为 `戌、亥`；F30 三传遁干规范为 `初传遁乙(木)；中传空亡无遁干；末传遁辛(金)`（比肩/官鬼说明保留在说明列）；新增 F31 旬首 `甲子`；1.6 标题/统计改为 F01–F31（31 项）。
  - `感情心意`：F24 旬空由 `—` 改为 `戌、亥`（不适用→修正，说明并入甲子旬补算）；新增 F31 旬首 `甲子`、F32 三传遁干 `初传空亡无遁干；中传遁戊(土)；末传空亡无遁干`；1.6 标题/统计改为 F01–F32（32 项）。
  - `出行顺利`：F23 旬空归一为 `戌、亥`；新增 F28 旬首 `甲子`、F29 三传遁干 `初传遁壬(水)；中传空亡无遁干；末传遁丙(火)`；1.6 标题/统计改为 F01–F29（29 项）。
  - 3 份均过 `tests/fcfv_test.py --strict`（总表行数 31 / 32 / 29，五率 100%）。
- **生产链路重渲染**：3 份样例（`examples/html/04_大六壬01_生意成交` / `02_感情心意` / `03_出行顺利`）按标准产线 `report_adapter.emit_from_source` 重出，`.lj-xundun` 各命中一次且内容与盘面一致：旬首均 `甲子`、旬空均 `戌、亥`；`生意成交` 初乙(木)/中空亡/末辛(金)；`感情心意` 初空亡/中戊(土)/末空亡；`出行顺利` 初壬(水)/中空亡/末丙(火)。主样例 `04_大六壬.html` 已含完整旬遁块，复核无需改动。
- **契约与守护**：`report_adapter._gate_structure` 新增「大六壬底稿含三传遁干即必须产出 `.lj-xundun`」硬门；`tests/render_coverage_test.py` 新增大六壬主样张旬遁内容断言（甲寅/子丑/初乙/两空）与 3 份变体旬首/旬空/三传遁干同宫断言。版本号 1.16.7 → 1.16.8 全同步。

## [1.16.7] - 2026-12-18

### 修复 · 小六壬落宫掌诀组件 (`xl-zhangjue`) 落宫错显 + 4 份变体底稿与样例同步
- **问题**：`atlas_ext/xiaoliuren.py` 的 `_xlr_zhangjue` 用 `pick_card(cards, "落宫")` 精确取卡，而底稿 F 表实际标题是「最终落宫 / 时宫（最终落宫）/ 落宫名」，取不到时回退到 `.xl-palaces .xl-card.hit` 的第一张——多宫同亮时落宫会错显（主样例 `03_小六壬` 显示留连而非小吉；变体验收显示大安而非速喜、推广显示大安而非赤口），与同块掌位/口诀不同宫。
- **修复（代码级，今后所有小六壬报告自动同标准）**：`_xlr_zhangjue` 落宫取值改为按「最终落宫（含标题内含）→ 时宫 → 落宫名 → 落宫」顺序读 F 表卡；再回退 1.3 中带 `★` / 最终 / 时宫字样的 hit 卡；仍无才兜底第一张 hit 卡。
- **变体底稿同步（`examples/厚解读_variants/03_小六壬_*_厚解读.md`）**：4 份变体在 1.4 盘面影响总表补入 `F23 掌位`、`F24 口诀` 两行（落宫分别为速喜 / 赤口 / 大安 / 赤口，掌位与口诀逐字取自 `pan/xiaoliuren.py` 六宫原文），同步 1.4 标题为 `F01–F24`、统计行改为 `24 项`（取象 2 含 F23、F24）；主样例 `examples/厚解读/03_小六壬_厚解读.md` 的 1.4 标题同步改为 `F01–F24`；4 份变体均过 `tests/fcfv_test.py --strict`（24 行，五率 100%）。
- **生产链路重渲染**：5 份样例（`examples/html/03_小六壬.html` 与 `03_小六壬01_爻狐验收` / `02_爻狐推广` / `03_爻狐交付` / `04_爻狐打磨`）按标准产线 `report_adapter.emit_from_source` 重出，`.xl-zhangjue` 各命中一次，落宫 / 掌位 / 口诀与各自底稿一致（主样例落宫修正为小吉）。
- **契约与守护**：`report_adapter._gate_structure` 新增「小六壬底稿含掌位即必须产出 `.xl-zhangjue`」硬门；`tests/render_coverage_test.py` 强化主样张落宫=小吉 / 掌位=无名指根部（子位）/ 口诀分句断言，并新增 4 份变体落宫与掌位同宫的渲染断言。版本号 1.16.6 → 1.16.7 全同步（VERSION / pyproject / CITATION / mcp_server / api_server）。

## [1.16.6] - 2026-12-18

### 变更 · 六爻卦身谱（`ly-guati`）纸本重做
- **问题**：六爻 1.2 节「卦身卦体 · 卦位与反吟」为平铺小格卡片（卦位 / 卦身 / 卦体 + 日冲横条），缺图鉴感与设计层次；用户要求代码级重设计并重渲染，保证今后所有六爻报告自动同标准。
- **版式（`atlas_ext/liuyao.py` 的 `CSS_LY_GUATI` + `_ly_guati`）**：改「纸本卦身谱」——墨方「身」印题头 + 双行题签；左 42mm 卦身五行方印（按地支五行取 `--wx-*` 三色：双线印框 + 22pt 大衬线地支 + 4.4mm 五行角章 + 现/伏注）；右卦位八阶谱（本宫→归魂八格连线，当前阶狐橙实心点 + 光晕，已过阶墨点）与卦体章（六冲朱砂 / 六合青玉 / 其余素签）；下日冲旺衰 · 反吟伏吟账条（旺相青玉 / 休赭 / 囚死朱砂，日破朱砂签；反吟伏吟真出现才朱砂）。
- **健壮性**：字段缺省不占位（无卦身则卦位 / 卦体两栏并排；无 footer 字段不出账条；不识别卦位时不画阶谱只显大字；长卦身自动缩字）；窄屏逐栏降级。
- **旧底稿兜底反算（`_ly_guati_derive`）**：v1.7–v1.15 之前写的底稿（4 份 `01_六爻_*_厚解读.md` 变体）盘面影响总表没有卦位 / 卦身 / 卦体 / 反吟伏吟 / 日冲旺衰 F 行——渲染时从 1.1 卦象眼（本卦 / 变卦 / 动爻 `.ly-hex-yao.moving`）与 1.2 卦体档案占时（日干支 · 月建地支）调 `pan.najia.zhuang` 同一纳甲内核实算补齐，任一项取不齐宁缺不误；无新字段的旧报告因此同样自动产出卦身谱（水山蹇→四世卦 / 卦身卯 / 非冲非合 / 反吟无；求财→二世卦 / 丑；事业→五世卦 / 辰；考学→游魂卦 / 卯）。
- **4 份变体底稿补齐新字段行（`examples/厚解读_variants/01_六爻_*_厚解读.md`）**：按纳甲内核实算值在盘面影响总表补入 `卦位 / 卦身 / 卦体` 三行（水山蹇 F38–F40、求财 F39–F41、事业 F37–F39、考学 F39–F41），同步 `**统计**` 与附五五率数字，并在 ② 末补「新补字段对照」引用段（`依 F##`）；4 份源底稿 `fcfv --strict` 五率 100% 通过；对应 4 份 `examples/html` 样例按新底稿重出。
- **契约/测试/文档**：`components.json` `ly-guati` requiredParts / optionalParts / tokens / notes 同步；`render_coverage_test.py`「[新字段视觉层]」新增两条六爻卦身谱专属断言 + 一条旧底稿反算断言；`01_六爻` 样张重出（`workplace/report/v116_samples/01_六爻`），4 份变体样例（`examples/html/01_六爻02样例` / `03_求财应收货款` / `04_事业晋升` / `05_考学资格考试`）重出且 `fcfv --strict` 通过；规范 md/html 升 v1.51、方案升 v1.18；版本 1.16.5 → 1.16.6 全同步。

## [1.16.5] - 2026-12-18

### 变更 · 七政限运谱 / 洞微限谱 / 风水流年飞星 / 玄空飞星盘 纸本重做
- **七政四余（纸本谱牒）**：`qz-daxian` 改「限运谱」——左题签墨方「限」+ 九条谱行（序/岁段/宫位+大限/判读，当前步暖纸橙条）；`qz-dongwei` 改「洞微百六限谱」——左题签朱方「洞」+ 两列十二谱条（序/宫+支/岁段/细比例条/宫内星）+ 马前神煞六列格；取消卡片墙，汉字序/汉字岁段。
- **风水（九宫纸本罗盘）**：`fs-fly` 重排为题签印「飞」+ 3×3 宫格（方位/星号、大汉字星名+后缀、吉凶章+五行、判读、浅墨汉字水印）；`fs-xk` 重排为题签印「玄」+ 信息签 + 3×3 大格（宫名/方位/坐向方章、三盘竖线分列、汉字星号九星五行着色、中宫单运星、底部图例）。
- **泛化**：重排逻辑均写在 `atlas_ext/qizheng.py` / `fengshui.py` 既有 polish 内，基于报告 DOM 驱动；任何未来七政/风水报告自动产出同款版式（无需新字段行也能重排既有大限/流年飞星）。
- **契约/测试/文档**：`components.json` 更新；`render_coverage_test` 新增纸本谱牒/九宫纸本断言；规范 md/html 升 v1.50、方案升 v1.17；版本 1.16.4 → 1.16.5 全同步。

## [1.16.4] - 2026-12-18

### 变更 · 按金标回炉：八字神煞群谱 / 七政洞微限谱 / 风水玄空盘（去拥挤、去阿拉伯数字）
- **八字神煞（学金标 `06_八字02_坤造19920318.html`）**：`bz-shensha` 改用金标同源 `.at-ss` 神煞群谱（左 28mm 类别栏 + 右双列卡：名 / 落点 / 吉凶 / 传统含义）；传统含义来自旧表 + `shensha.SHEN_SHA_DB`；取代旧 `.tb>.at-ss` 成为 1.3 唯一神煞块，旧稿无 F 行时由旧表兜底升级。
- **七政四余**：`qz-dongwei` 取消嵌套，1.7 节内独立纸本「洞微百六限谱」——两列限卡疏排 + 细比例条 + 宫内星 + 马前神煞六列格；限序/岁段全用汉字数字；既有 `qz-daxian` 限牌序/岁段/大限数同步汉字，整个限运段无阿拉伯数字。
- **风水**：`fs-xk` 取消嵌套，1.4 节内独立纸本「玄空飞星盘」——3×3 大格疏排、中宫只显运星、星号用汉字一至九并按九星五行着色、坐山/向首顶缘、底部图例；既有 `fs-fly` 的「飞星 9」同步改汉字。
- **契约/测试**：`components.json` `bz-shensha` requiredParts 改为 `.at-ss` 群谱部件、notes 更新；`render_coverage_test` 更新金标群谱/独立不嵌套/无阿拉伯数字断言；8 份样张重出 Art/设计系统审计全绿、死声明 0。
- **文档与版本**：规范 md/html 升 v1.49、方案升 v1.16；版本号 1.16.3 → 1.16.4 全同步。

## [1.16.3] - 2026-12-18

### 变更 · 新字段组件归位与重设计（含八字两套神煞合并）
- **归位**：八类新字段组件不再统一堆在盘面影响总表之后，各自回到对应既有章节——六爻 `ly-guati`（1.2 `ly-sum` 后）、小六壬 `xl-zhangjue`（1.3 `xl-palaces` 后，落宫回退取落宫卡）、大六壬 `lj-xundun`（1.5 `lj-signs` 后）、八字 `bz-shensha`（取代 1.3 旧 `.tb>.at-ss`）、紫微 `zw-zashi`/`zw-shier`（1.2 `zw-palaces` 后、同十二宫序）、七政 `qz-dongwei`（1.7 `qz-daxian` 后）、金口诀 `jk-kongma`（1.2 四位全量表后）、风水 `fs-xk`（1.4 `fs-fly` 后）。
- **八字神煞合并**：`bz-shensha` 取代 1.3 旧神煞表成为唯一一块——吸收旧表 10 条「传统含义」为条注、保留 F 表 61 神煞全量分组与四柱方签；报告不再出现 `.at-ss` 与重复神煞组件。
- **并入既有组件（不依赖样张特化）**：六爻/小六壬/大六壬/金口诀/风水/七政的附加子块直接并入既有组件根（ly-sum / xl-palaces / lj-signs / jk-four / fs-fly / qz-daxian），调用写进各自既有 `polish`、CSS 常量改为术法专属名（`CSS_LY_GUATI` 等，不再是 `CSS_V16` 新字段层）；八字无 F 表「神煞·类」行时由旧 1.3 神煞表兜底升级为统一图谱——未来报告自动高规格产出。
- **版式重设计**：①八字双列神煞谱（图例 + 色点 + 条注 + 未命中流式）；②紫微杂曜 4×3 宫格（序号/计数/命身旗标）+ 四组十二神改 12 行 × 4 组对照表；③六爻按字段 2/3/4 格自适应不留空；④大六壬旬遁改格局志同款纸本（墨方「遁」印）；⑤小六壬掌诀左朱印「诀」+ 落宫 + 掌位、右口诀 2 列；⑥七政洞微改三列限卡 + 马前神煞条；⑦金口诀空马复用 `jk-panel`/`jk-cap`；⑧风水玄空中宫单运星 + 九星五行色 + 坐山/向首顶缘 + 图例。
- **契约与测试**：`components.json` optionalParts/notes、8 份蓝图 goldNotes 同步；`tests/render_coverage_test.py`「[新字段视觉层]」新增归位/合并/版式断言；8 份样张重出审计全绿、CSS 死声明 0。
- **文档与版本**：规范 md/html 升 v1.48、方案升 v1.15；版本号 1.16.2 → 1.16.3 全同步。

## [1.16.2] - 2026-12-18

### 变更 · 新字段视觉层测试并入既有回归（删除独立测试文件）
- 删除 `tests/newfields_visual_test.py`，全部断言并入 `tests/render_coverage_test.py` 的「[新字段视觉层]」段：9 组件注册表与 8 份蓝图 `dedicatedComponents`、8 术真实样张（已补新字段底稿）组件命中 ×1 + `requiredParts` 齐全 + 专属 CSS 隔离与死声明 0 + 内容回填、风水玄空九宫 9 格、无新字段时零副作用。
- 断言直接复用 `render_coverage_test.py` 已渲染的 20 术产物（`rendered`），不新增独立测试脚本；文档与旧日志对测试文件的引用同步改为 `tests/render_coverage_test.py`。
- 版本号 1.16.1 → 1.16.2 全同步；规范 md/html 升 v1.47、升级总方案升 v1.14。

## [1.16.1] - 2026-12-18

### 变更 · 8 份样张底稿补齐 v1.7–v1.15 新字段并重出报告验证视觉层
- **底稿补齐（`examples/厚解读/`，真实盘面实跑取值，未编造）**：8 份含对应新字段的样张在 8 列盘面影响总表补入新字段行，并重算统计行、为修正/决定级新行追加「依 F##」引用段（8 份均过 `tests/fcfv_test.py --strict`）：
  - `01_六爻_厚解读.md`：F31–F34 卦位 / 卦身 / 卦体 / 日冲旺衰；
  - `03_小六壬_厚解读.md`：F23–F24 掌位 / 口诀；
  - `04_大六壬_厚解读.md`：F27–F29 旬首 / 旬空 / 三传遁干；
  - `06_八字_厚解读版.md`：F26–F30 神煞·贵人吉神 / 文星学业 / 特殊格局 / 凶煞 / 神煞未命中；
  - `07_紫微_厚解读.md`：F31–F44 命主 / 身主 + 十二宫杂曜与长生·博士·岁前·将前四组十二神；
  - `08_七政四余_厚解读.md`：F31–F35 命主 / 命度（补）/ 昼夜 / 马前神煞 / 洞微大限；
  - `09_金口诀_厚解读.md`：F27–F29 旬空 / 驿马 / 四位空马；
  - `11_风水_厚解读.md`：F21–F26 玄空元运 / 坐向 / 格局 / 山星 / 向星 / 运星。
- **渲染验证（重出报告在 `D:\卜算01\workplace/report/v116_samples/`）**：8 份经标准产线 `report_adapter.emit_from_source` 重出，对应专属组件各命中 1 次（`ly-guati` / `xl-zhangjue` / `lj-xundun` / `bz-shensha` / `zw-zashi`+`zw-shier` / `qz-dongwei` / `jk-kongma` / `fs-xk`）；Art 审计与设计系统审计全绿、CSS 死声明 0、趋吉避凶/风险边界结构门通过；原 F 表卡全保留。
- **解析修正**：`atlas_ext/fengshui.py` 的 `_fs_xk` 元运解析兼容阿拉伯数字（`9运（2026）`）与真实坐向串；`atlas_ext/liuyao.py` 的 `_ly_guati` 卦身注记兼容嵌套括号（`卯（不上卦（伏））`）。
- **测试与基线**：`tests/render_coverage_test.py` 的「[新字段视觉层]」段 端到端改为直接渲染已补字段的风水样张（.fs-xk 九宫 9 格 + Art 审计通过）；`design_snapshot_test.py --update` 仅 8 术（六爻 / 小六壬 / 大六壬 / 八字 / 紫微 / 七政四余 / 金口诀 / 风水）hash 变化，其余 12 术快照不变；`render_coverage_test` 20 术全绿。
- **文档**：`docs/报告视觉设计规范.md` / `.html` 升 v1.46、`docs/报告设计升级总方案.md` 升 v1.13 追记本轮；版本号 1.16.0 → 1.16.1 全同步。

## [1.16.0] - 2026-12-18

### 新增 · v1.7–v1.15 新盘面字段的视觉层：八类字段 9 项术法专属组件
- **问题**：v1.7–v1.15 补齐的八类盘面字段（八字 61 神煞、紫微杂曜与四组十二神、七政洞微百六限与马前神煞、六爻卦身卦体、大六壬旬遁、小六壬掌位口诀、金口诀空马、风水玄空飞星）只进了 pan JSON / manifest（F 表）/ 推理链，报告里仅呈现为普通 F 表卡，没有术法专属图鉴组件。
- **实现（一术一文件，落在各自 `scripts/libs/util/atlas_ext/<slug>.py`）**：解析盘面影响总表的 F 表卡（标题 / 盘面值），构建 9 项专属组件并插在主「盘面影响总表」之后，不删 F 表原卡；新字段未出现时组件不生成（零副作用）。公用 F 表卡读取（`cards_of` / `pick_card`）与挂载（`insert_after_impact`）放在 `util/atlas_ext/_common.py`。
  - `bz-shensha` 八字神煞图谱（七类分组 + 吉凶语义色 + 年/月/日/时四柱方签 + 未命中清单）；
  - `zw-zashi` 紫微十二宫杂曜图谱；`zw-shier` 四组十二神矩阵（长生/博士/岁前/将前）；
  - `qz-dongwei` 七政洞微百六限阶梯（年限比例条 + 宫内星）+ 马前神煞条；
  - `ly-guati` 六爻卦位/卦身/卦体/反吟伏吟 + 日冲旺衰横条；
  - `lr-xundun`（根类 `lj-xundun`）大六壬旬首/旬空 + 三传遁干（五行语义色，空亡支无遁干）；仅「旬空」一张旧卡时不触发；
  - `xlr-zhangjue`（根类 `xl-zhangjue`）小六壬落宫掌位 + 六宫口诀分行；
  - `jkj-kongma`（根类 `jk-kongma`）金口诀旬空/驿马双印 + 四位空马方章；
  - `fs-xk` 风水玄空飞星九宫盘（运/山/向三星同宫 + 元运/坐向/格局三签 + 当令星/坐山/向首高亮）。
- **接入与样式隔离**：新增 `atlas_ext/bazi.py`（`bz-shensha`）、`atlas_ext/ziwei.py`（`zw-zashi` / `zw-shier`）；fengshui / qizheng / liuyao / daliuren / xiaoliuren / jinkoujue 六个既有扩展模块各自追加 `CSS_V16` + 本术组件构建函数并在 `polish` 末尾调用（`fs-xk` / `qz-dongwei` / `ly-guati` / `lj-xundun` / `xl-zhangjue` / `jk-kongma`）；仅在渲染对应术法时注入，选择器 `body .<root>` 作用域，死声明 0。
- **契约与蓝图**：`design-system/registry/components.json` 新增 9 项组件（500 → 509，`status=draft-pending-migration`），8 份蓝图 `dedicatedComponents` / `observedComponents` 收录对应 id（`requiredComponents` 暂不加入，待含新字段的第二份真实案例后再收紧）。
- **测试**：新增 `tests/render_coverage_test.py`（新字段视觉层段；注册表 / 蓝图 / CSS 作用域与死声明 0 / manifest 实际行值渲染 / 必需部件 / 原 F 表卡不丢 / 重复 apply 不叠加 / 无新字段零副作用 + 端到端：真实风水底稿 F 表注入玄空六行经标准产线报告输出 `.fs-xk` 九宫 9 格、原 18 卡 → 24 卡全保留、Art 审计通过）；`design_system_test`、`render_coverage_test`、`design_snapshot_test`（20 术结构快照一致，样例底稿不含新字段）、`validate_design_system`、`regression_test`、`pan_manifest_test`、`doc_path_test`、`architecture_test`、`report_regression` 全绿。
- **文档**：`docs/报告视觉设计规范.md` / `.html` 升 v1.45（新增 §7.5.19 / 6.35），`docs/报告设计升级总方案.md` 升 v1.12（新增第二十节），八字/紫微/七政/六爻/大六壬/小六壬/金口诀/风水 8 份分册补「渲染组件」说明，明确落在各术自己的 `atlas_ext/<slug>.py`。
- 版本号 1.15.1 → 1.16.0 全同步。

## [1.15.1] - 2026-12-18

### 文档 · 恢复 docs 被误删的 31 份规范并同步分册至 v1.15
- **恢复**：`d4da86f0`（v1.6.44 提交）曾删除 `爻狐涂知/docs/` 下 31 份规范（RULE_SPEC 三份、_基础、各术法分册等），从删除前提交 `92a9ec69` 全部签回（`docs/` 由 3 → 34 份）；原 1.6.42 日志“因用户删除私有 docs 源文档”属误记。
- **同步分册规范到 v1.15.0**（17 份分册各追加「v1.7–v1.15 增补」节）：
  - 八字命理（61 神煞 / 修正项 / NOT_COLLECTED / manifest+推理链接线）；
  - 紫微斗数（命主身主 / 四组十二神 / 35 杂曜 / iztro 对拍 / 12 项原文缺口标注）；
  - 七政四余（命主/身宫/命度度主/昼夜/宿度/顺逆/马前神煞/洞微百六限）；
  - 六爻纳甲（卦位/卦身/卦体/反吟伏吟/日冲暗动日破/旺衰）；
  - 梅花易数（外应取象入 pan_json + 推理段）；
  - 小六壬（掌位/口诀）、大六壬（旬首/旬空/三传遁干）、奇门遁甲（暗干/九星还原）、太乙神数（108 键核验）、择日（日冲生肖/日禄）、风水堪舆（坐向解析修复 + 玄空飞星）、金口诀（旬空/驿马/四位空马）；
  - 测字、投资占验（规则层清点确认无改动）；
  - 相术、天文占（新增 pan/xiangshu.py、pan/tianwen.py；未接 CLI/manifest 已标注）；
  - 其他（说明仍无 pan 引擎；合婚/射覆/失物寻人无分册文档待补建）。
- **交叉规范**：`RULE_SPEC_推理链.md` 补 v1.15 新盘面字段段说明（不新增复合规则编号，原 39 条不变）；`RULE_SPEC_盘面覆盖.md` 补盘面字段扩展清单。
- 校验：`doc_path_test` 死引用 0（扫描 58 个文档）。
- 版本号 1.15.0 → 1.15.1 全同步。

## [1.15.0] - 2026-12-18

### 修复 · 推理链（analysis）真正消费新盘面字段——让新字段进分析而不是只摆着
- **问题**：1.7~1.14 补齐的字段此前只进 pan JSON / F 表，`judge/reasoning_chain.py`（`cast.py` 每次排盘自动运行的推理链）没有读取，等于“盘面有、分析不用”。
- **接线（`judge/reasoning_chain.py` 各 `_xxx_segments` 末尾新增推理段，不改原判定谓词）**：
  - 八字：新增「神煞」段（61 神煞吉神/凶煞计数 + 天乙/天德/月德/禄神/文昌/学堂/将星/羊刃/桃花/驿马/劫煞/空亡 重点点名，按吉凶计数给判断）；
  - 紫微：新增「命主杂曜」段（命主/身主 + 命宫杂曜 + 命宫四组十二神）；
  - 七政四余：新增「命主限度」段（命主落宫庙旺顺逆、命度入宿/度主、身宫、昼夜、马前神煞重点、洞微首限）；
  - 六爻：新增「卦身卦体」段（卦位/卦身/六合六冲/反吟伏吟/暗动日破，并给判断）；
  - 梅花：新增「外应」段（体卦取象方位/颜色/人物）；
  - 小六壬：新增「掌诀」段（掌位 + 口诀）；
  - 大六壬：新增「旬遁」段（旬首/旬空/三传遁干，空亡传数定判断）；
  - 奇门：新增「暗干」段（九宫暗干）；
  - 金口诀：新增「空马」段（旬空/驿马/四位空马标记）；
  - 风水：新增「玄空」段（元运/坐向/格局/山星到坐/向星到向，旺山旺向→吉、上山下水→凶）；
  - 择日：新增「日冲日禄」段。
- **验证**：推理链逐术输出实测含新段；`reasoning_chain_regression` 全通过、`regression_test` 346/0、`pan_manifest_test` 通过。
- **边界**：新段进入推理链输出供模型按段引用；`event_rules` 等事件候选谓词仍未改写；天文学/相术仍无 CLI/manifest/推理链接线。
- 版本号 1.14.0 → 1.15.0 全同步。

## [1.14.0] - 2026-12-18

### 修复 · 新盘面字段接线到推理盘面清单（manifest / F 表）——解决「盘面有但用不到」
- **问题**：此前多轮补的盘面字段只进 pan JSON / 终端打印，没有进 `pan_manifest` 的 F 编号骨架，导致报告产线（cast --manifest → 厚解读 → fcfv）在写断语时看不到这些字段。
- **接线改动**：
  - 八字（`pan/bazi_json.py`）：`cast_json` 新增 `神煞`（61 神煞全量分组 + 未命中）；`_bazi_rows` 输出 `神煞·{类}` 逐类行与 `神煞未命中` 行；
  - 六爻（`_liuyao_rows`）：新增 卦位、卦身、卦体、反吟伏吟、日冲旺衰 行；
  - 小六壬（`_xiaoliuren_rows`）：新增 掌位、口诀 行；
  - 大六壬（`_liuren_rows`）：原「旬空·盘面未输出」改为真实 旬首/旬空 行 + 三传遁干 行；
  - 择日（`_zeri_rows`）：新增 日冲生肖、日禄 行；
  - 金口诀（`_jinkoujue_rows`）：新增 旬空、驿马、四位空马 行；
  - 风水（`_fengshui_rows`）：新增 玄空元运/玄空坐向/玄空格局/玄空山星/玄空向星/玄空运星 行；
  - 紫微（命主/身主/杂曜/四组十二神）与七政（命主/身宫/命度/昼夜/马前神煞/洞微大限）已在 1.7.0 接线；奇门暗干原已在清单。
- **验证**：逐术对拍 manifest 行命中新字段（八字38行/六爻39行/小六壬16行/大六壬27行/择日25行/金口诀28行/风水53行），新字段全部出现。
- **边界**：新字段进 F 表后可供模型在厚解读底稿中按 F 编号引用；`judge` 断法规则引擎（event_rules/bazi_chain 等）仍按原规则判定，不会自动把新字段变成结论；天文学/相术仍只有 pan 接口，未接 cast CLI 与 manifest。
- 版本号 1.13.0 → 1.14.0 全同步。

## [1.13.0] - 2026-12-18

### 新增 · 天文学星占盘面层 + 相术结构化基础盘
- **天文学（新增 `pan/tianwen.py`）**：补齐此前“无 pan 模块”的结构缺口——星位宿度直接复用 `pan/qizheng.py` 天文精算（PyEphem），输出 七政四余 11 星宿度/落宫/状态、日月躔宿、二十八宿→十二次/十二州分野（通行分野表：角亢氐—寿星·兖州 … 翼轸—鹑尾·荆州），提供 `cast/format_output/pan_json`。
- **相术（新增 `pan/xiangshu.py`）**：结构化基础盘——面相十二宫（宫/部位/主事）、三停（部位/年龄段）、五官（官/名/主事）、五行形人（形态/主性/宜忌）、可断/不可断边界；`cast(observations)` 可填入人工观察值并给形人判定。诚实边界：相术必须由人提供观察值，不做自动图像识别、不作精确应期。
- **测试**：新增 `tests/tianwen_xiangshu_regression.py` 守护两模块字段完整性。
- 说明：其余 测字/失物寻人/射覆/投资占验 规则模块已在 1.12.0 清点确认，本轮未改；天文学/相术新模块尚未接 cast.py CLI 与 pan_manifest，仅提供 pan 层接口。
- 版本号 1.12.0 → 1.13.0 全同步。

## [1.12.0] - 2026-12-18

### 补齐 · 合婚夫妻星维度 + 投资占验/射覆/测字/失物寻人/天文学/相术清点
- **合婚（`pan/hehun.py`）**：新增 **夫妻星** 维度（男以我克者为财/妻星、女以克我者为官/夫星；看对方日主五行是否落在自己的财星/官星位，各 +2），并入总分；`维度` 新增 `夫妻星`（分/说明/男财星五行/女官星五行），终端打印同步。
- **投资占验**：核对 `pan/touzi.py`（指纹起卦、行情交叉验证、五窗并行、pan_fact/pan_fact_multi）＋ `judge/touzi.py`，盘面层完整，本轮无改动。
- **射覆**：核对 `judge/miaogong_shefu.py`（形状/颜色/数目/天将临支/五行五类/心机元金智/双物/四火等十条取象）＋ `judge/shefu_portrait.py`，规则层完整，本轮无改动。
- **测字**：核对 `judge/cezi.py`（拆字十法/心易六法/六神/五行体/笔法/起卦），规则层完整，本轮无改动。
- **失物寻人**：核对 `judge/shiwu_xunren.py`（六爻纳甲藏处与方位/小六壬/金口诀三术规则），规则层完整，本轮无改动。
- **天文学 / 相术**：实为**蓝图/图鉴类**（`util/atlas_ext/tianwen.py`、`xiangshu.py` 仅做报告皮肤），**没有独立确定性排盘引擎**（无 pan 模块）——属结构性缺口而非字段缺口；本轮如实登记，不硬造。
- 版本号 1.11.0 → 1.12.0 全同步。

## [1.11.0] - 2026-12-18

### 补齐 · 大六壬／奇门／金口诀盘面缺项 + 太乙盘面层核验
- **大六壬（`pan/liuren.py`）**：新增 `旬首`、`旬空` 与 `三传遁干`（《六壬大全》旬遁法：以日旬甲首起顺布十干，空亡二支无遁干；逐传输出 支/遁干/干五行/空亡）。
- **奇门（`pan/qimen.py`）**：`暗干`（值使加时干九宫飞干）原来只打印不进盘面，现写入 `時家奇門.暗干`（九宫）；`九星还原` 写入 `時家奇門.九星还原`（引擎把天芮天禽并作「禽」，还原为「芮·禽」）。
- **金口诀（`pan/jinkoujue.py`）**：新增 `旬空`（日旬空亡）、`驿马`（日支三合马星），四位（人元/贵神/将神/地分）逐位标注 `空亡`、`驿马`。
- **太乙**：盘面层核验 108 顶层键（局式／太乙落宮／主客算／五将／释格局等）已全量接线，《太乙金镜式经》核心盘面项未见缺失，本轮不改动。
- **测试**：新增 `tests/sishu_audit_regression.py` 守护以上字段。
- 版本号 1.10.0 → 1.11.0 全同步。

## [1.10.0] - 2026-12-18

### 补齐 · 风水玄空飞星盘（三元九运·下卦）+ 剩余诸术清点
- **风水（`pan/fengshui.py`）**：新增玄空飞星层（参《沈氏玄空学》）：
  - `get_sanyuan_yun`：公历年 → 三元九运（1864 起一运，每运 20 年，2024–2043 为九运）；
  - `parse_zuoxiang`：坐向串 → 坐山/向首（兼容「子山午向」「坐子向午」「坐北朝南」）；
  - `get_xuan_kong_fei_xing`：运盘（运星入中顺飞）、山盘（坐山宫运星入中，按二十四山阴阳阳顺阴逆）、向盘（向首同法），输出当令星、山星到坐、向星到向、格局（旺山旺向／上山下水／双星到向到坐／非旺山旺向）；`fengshui_pan` 新增 `玄空飞星` 键。
  - 校验：2026（九运）子山午向 → 旺山旺向（山星到坐 9／向星到向 9）。
- **测试**：`wushu_audit_regression.py` 增加玄空飞星断言。
- **剩余诸术清点**：大六壬（kinliuren 天地盘/四课/三传 + 天将/神煞/课体/毕法赋）、奇门（kinqimen + 九宫门星神 + 格局用神）、太乙（kintaiyi 100+ 基键）、金口诀（四位 + 神煞 + 断语库）、合婚、投资占验、射覆、测字、失物寻人 现有盘面层/判定层已核；天文/相术/其他为蓝图类，无独立 pan 模块。本轮仍未对其做逐条古籍起例回查，留待下一批。
- 版本号 1.9.0 → 1.10.0 全同步。

## [1.9.0] - 2026-12-18

### 补齐 · 五术盘面层回查古籍补齐（六爻／梅花／小六壬／择日／风水）
- **六爻（`pan/najia.py`）**：装卦新增 **卦位**（八宫本宫/一世…/游魂/归魂）、**卦身**（《易隐·起月卦身法》：阳世从子月起、阴世从午月起，初爻数至世爻，标注现于第几爻或伏）、**卦体**（六合卦／六冲卦，六爻纳甲两两比对）、**反吟伏吟**（《易隐·反吟卦》谦↔剥、归妹↔随、小畜↔姤、既济↔未济 + 八纯互变 + 六爻地支全冲/全同兜底）、每爻 **日冲** 分「暗动／日破」（按月建旺衰：旺相为暗动、休囚为日破）、每爻 **旺衰**（旺相休囚死）；`print_zhuang` 同步展示。
- **梅花（`pan/meihua.py`）**：`pan_json` 的「分析」新增 **外应取象**（体卦八卦取象：方位/颜色/物品/人物），原来只打印不进盘面 JSON。
- **小六壬（`pan/xiaoliuren.py`）**：`pan_json` 新增 **掌位**（食指根/尖等六宫定位）与 **口诀**（《小六壬掌诀》原文六宫口诀全文，本地 txt 有源）。
- **择日（`pan/zeri.py`）**：日课新增 **日冲生肖**（日支六冲+生肖）与 **日禄**（日干临官位），输出与清单同步。
- **风水（`pan/fengshui.py`）**：修复 `get_zhai_type` 只认「坐北朝南」八句导致「子山午向」等二十四山写法宅型为空、东西宅未知、游年九星全空的缺陷——现兼容 二十四山「X山Y向」、坐X向Y、八方位、坎宅等写法；坐向未识别时宅命相配返回提示而非误判「不配」。
- **测试**：新增 `tests/wushu_audit_regression.py` 守护五术新字段与风水坐向解析。
- 版本号 1.8.0 → 1.9.0 全同步。

## [1.8.0] - 2026-12-18

### 补齐 · 八字神煞回查原文再扩 9 条（52→61）+ 七政四余洞微百六限／马前神煞 + 紫微杂曜出处核对
- **触发**：用户追问「参考哪里、是否真的补全」，要求全部按本地古籍库回查原文补齐，并审计其余术法。
- **八字神煞（`scripts/libs/shensha.py` v2.1，52 → 61 条）**：新增 9 条均已核原文出处：
  - 天官贵人、天福贵人（《三命通会》「天官贵人／天福贵人」篇，含甲见辛未、甲以辛为官辛禄在酉之例）；
  - 截路空亡（《三命通会》禄命条，甲己申酉等五组表）；
  - 血刃（《三命通会》「浮沉煞【血刃同】从戌上起子逆行至本生年」）；
  - 六厄（《三命通会》「论六厄」：申子辰见卯、寅午戌见酉、亥卯未见午、巳酉丑见子）；
  - 孤虚（《神峰通考》「空亡对宫为孤虚」）；
  - 三丘五墓、破军（《神峰通考》歌诀起例行）；
  - 挂剑煞（《三命通会》巳酉丑申四支全）。
  - 新增 `NOT_COLLECTED` 未收录清单（德秀贵人／天厨贵人／平头煞／悬针煞／吞焰煞），逐条写明未收原因（古籍残句、口径分歧、字形类），不硬编。
  - 典型盘（辛巳 丁酉 戊子 甲寅）命中 23 → 27 条（新增 截路空亡、血刃、孤虚、六厄）。
- **紫微斗数（`pan/zhiwei.py`）**：回查本地《紫微斗数全书》节本，确认 25 项杂曜可检到名目；将前／天贵／天官／天福／天厨／天月／天巫／阴煞／天才／破碎／华盖／咸池 12 项在节本中无安星诀原文，代码内如实标注「按 py-iztro 口径实现并逐盘对拍，缺原文佐证」。
- **七政四余（`pan/qizheng.py`）**：回查《星学大成·洞微百六限起例》《张果星宗》十六「洞微百六限说」：
  - 新增 `洞微大限`：命15 貌10 福11 妻11 官15 迁8 疾7 财5 兄5 田/男女/奴各4.5，共 100.5 年（百六年半），逐限输出宫位、宫主、起止岁、宫内星；
  - 新增 `马前神煞`：按《神峰通考》「驿马、六害、华盖、劫杀、灾杀、天杀、地杀、年杀、月杀、亡神、将星、攀鞍」年支三合起顺行十二神；
  - `format_output`、`util/pan_manifest.py` 七政清单同步输出以上两节。
- **测试**：`shensha_full_regression` 更新为 61 神煞口径（含 9 条新项 + NOT_COLLECTED）；`qizheng_astro_regression` 增加洞微百六限（总年 100.5／首限 1–15／末限 100.5）与马前神煞 12 神断言；`regression_test` 神煞总数断言更新（22／库 61）。
- 版本号 1.7.0 → 1.8.0 全同步。

## [1.7.0] - 2026-12-18

### 新增 · 八字神煞扩展到全量 52 神煞（逐柱定位）+ 紫微斗数／七政四余关键盘面信息补齐
- **触发**：用户核对八字报告时发现神煞未排全（对照常见排盘 App 缺 福星贵人／流霞／劫煞／九丑／童子煞／隔角／披麻／勾绞／八专／太极贵人等），并要求把神煞库扩到全量、同时检查紫微斗数与七政四余有无关键信息未做全面。
- **八字神煞（`scripts/libs/shensha.py` v2.0）**：31 → **52 神煞 / 7 类**（贵人吉神 10 · 文星学业 3 · 禄财 2 · 婚姻感情 6 · 动迁出行 1 · 特殊格局 10 · 凶煞 20）。
  - 新增：福星贵人、天德合、月德合、天医、孤鸾煞、阴阳差错、九丑、八专（逐柱）、劫煞、灾煞、亡神、勾绞煞、隔角、元辰、流霞、童子煞、四废、五鬼煞、披麻、天罗地网。
  - 修正：天赦改《神峰通考》四日（春戊寅/夏甲午/秋戊申/冬甲子，旧表 8 日有误）；学堂/词馆改年柱、日柱纳音五行取长生/临官位（旧表与禄神同表实为错表）；红艳壬日改「子」（旧误「未」）；八专改八专日表并逐柱判；九丑按《神峰通考》十日；月德兼查地支藏干（酉月庚见巳中庚）；太极／福星兼查年干；将星／华盖／桃花／驿马／劫煞／灾煞／亡神 年支日支两起皆查。
  - 位置输出统一为「柱位＋干支／藏干」（如 年支巳、月支酉、年支巳藏庚），修正旧输出「酉（日支）」把起查支误作落宫的歧义；新增 `未命中`、`库总数` 字段，结果可自审计。
  - 同步 `util/htmlpan.py` 位置列表以「、」连接、`scripts/libs/README.md` 计数说明。
- **紫微斗数（`scripts/libs/pan/zhiwei.py`）** 补齐常见排盘 App 的关键盘面层：
  - 顶层新增 `命主`、`身主`；
  - 每宫新增 `杂曜`（天姚、天哭、天虚、龙池、凤阁、三台、八座、恩光、天贵、台辅、封诰、天官、天福、天厨、天月、天巫、解神、年解、蜚廉、阴煞、天伤、天使、天寿、天才、破碎、截路、空亡、旬空、天德、月德、孤辰、寡宿、华盖、咸池、天空）与 `长生`／`博士`／`岁前`／`将前` 四组十二神；
  - `print_pan` 增印命主身主与「十二神 + 杂曜」逐宫表；`util/pan_manifest.py` 紫微清单同步输出命主/身主及每宫杂曜/十二神。
- **七政四余（`scripts/libs/pan/qizheng.py`）** 补齐关键字段：`命宫主星`、`命主`（落宫/庙旺/顺逆）、`身宫`（月为身宫，含宫主/身主）、`命度`（天文上升点黄经、入宿宿度、度主）、`昼夜`；十二宫加 `宫主`；七政/四余加 `宿度`（入宿古度）与 `状态`（顺行/逆行/留）；`format_output`/`summary`/`pan_manifest` 清单同步展示。
- **测试**：新增 `tests/shensha_full_regression.py`（库完整性 + 典型盘逐条落柱 + 错表修正 + 统计自洽）；`tests/ziwei_iztro_regression.py` 扩为硬对拍 命主/身主 + 四组十二神 + 全部杂曜（8 盘 × 12 宫 0 差异）；`tests/regression_test.py` 神煞总数断言更新为 52 神煞全量库口径。
- 版本号 1.6.44 → 1.7.0 全同步。

## [1.6.44] - 2026-12-18

### 变更 · 统一 Workplace 到项目主目录（`D:/卜算01/workplace`）
- **触发**：存在 `D:/卜算01/workplace` 与 `D:/卜算01/yaohu-tuzhi/workplace` 两个工作区；用户要求统一以 `D:/卜算01/workplace` 为主，技能仓库内不再保留/使用 Workplace，所有产出写到主 Workplace。
- **代码改动**：`scripts/libs/util/workplace.py` 新增 `_git_root()` 并在 `_existing_workplace()` 跳过仓库内 workplace；从技能目录/仓库目录启动时统一解析到仓库上一级的 `workplace`（即 `D:/卜算01/workplace`），不再落到 `yaohu-tuzhi/workplace`；`YAOHU_WORKPLACE` 环境变量优先级保持不变。`tests/drift_scan.py` 改用 `util.workplace.output_dir()`，移除硬编码旧路径。
- **目录清理**：`D:/卜算01/yaohu-tuzhi/workplace` 已整体移出技能目录（备份至 `D:/卜算01/_archive_backup/yaohu_tuzhi_workplace_20261218`，仅含旧 `_tmpcheck` 临时脚本与空目录）；主 `D:/卜算01/workplace` 清理了 `_tmpcheck` 临时脚本，当前仅保留 `manifest/` 与 `report/`。
- **验证**：从 `D:/卜算01` 与 `D:/卜算01/yaohu-tuzhi/爻狐涂知/scripts/libs` 两种 cwd 解析 `workplace_dir()` 均为 `D:/卜算01/workplace`。
- 版本号 1.6.43 → 1.6.44 全同步。

## [1.6.43] - 2026-12-18

### 修复 · 八字式样序号重排（02–04）
- 用户删除原 `06_八字02样例.html` 后，剩余三份归档报告序号顺延重排：`06_八字02_坤造19920318.html` ← `06_八字03_坤造19920318.html`；`06_八字03_坤造20000720.html` ← `06_八字04_坤造20000720.html`；`06_八字04_乾造19881103.html` ← `06_八字05_乾造19881103.html`。
- 同步更新 `blueprints/bazi.json`（golds/goldNotes）、`docs/报告设计升级总方案.md`、`docs/报告视觉设计规范.md/.html`、本 CHANGELOG 中的全部相关引用；对应报告 md 名不变（`examples/厚解读_variants/06_八字_*_报告.md`）。
- 版本号 1.6.42 → 1.6.43 全同步。

## [1.6.42] - 2026-12-18

### 冻结 · 六术设计冻结验收（八字 / 六爻 / 梅花 / 小六壬 / 大六壬 / 奇门）
- **触发**：用户确认八字、六爻、梅花、小六壬、大六壬、奇门六术设计完成、可正式冻结；要求更新 `docs/报告设计升级总方案.md` 并回答后续产出的质量下限保障。
- **蓝图冻结**：`xiaoliuren.json` / `daliuren.json` / `qimen.json` 由 `draft-pending-migration` 改为 `frozen`，金标补齐——小六壬四金标 `03_小六壬01~04`、大六壬三金标 `04_大六壬01~03`、奇门三金标 `05_奇门01~03`；`bazi` / `liuyao` / `meihua` 保持 frozen。已冻结七术共 19 份金标，19 份 HTML 全部经 `design_system.audit_html` 通过（`ok=True`）。
- **清理失效文档引用**：因用户删除私有 docs 源文档，20 份蓝图 `docFiles` 清理为现存 `docs/报告视觉设计规范.md`，避免 verify 阶段死引用。
- **文档同步**：`docs/报告设计升级总方案.md` 升 v1.13——进度表六术标记已冻结，新增「二十一、六术冻结验收（v1.6.42）」；`docs/报告视觉设计规范.md` / `.html` 升 v1.46——金标清单更新为七术 19 份，新增 6.36 冻结验收节（路由顺延 6.37），并修订奇门/大六壬/梅花/小六壬/六爻冻结口径。
- **版本号**：1.6.41 → 1.6.42 全同步（pyproject / CITATION / VERSION / mcp_server / api_server）。

## [1.6.41] - 2026-12-18

### 修复 · 八字报告组件精修（力度条 / 零空值 / 喜忌对照格 / 五神账行 / 去空白 / 换行）
- **用神五法（bz-fasi）**：5.1 表底稿可标注「（力度 n/10）」，`_bz_v6_fasi` 解析后渲染力度数字 + 分段进度条（90%/80%/70%/90%），并移除显示层的原始标注；未标注时按法名给中性参考值，不成立项显示 0/10 未立 + 斜纹空槽，解决全为 0% 空条的问题。
- **一眼摘要（bz-yj）**：
  - **根因修复**：`.bz-yj` 旧版为元局表保留了 `column-count:2`（只在窄屏媒体查询里改 1），屏幕端会把整个一眼摘要按两栏拆散——hero、时地档案、喜忌两说、调候起运被跨栏切开，造成「设计漂移 / 大空白 / 文字竖排」。现统一覆盖 `column-count:1!important;column-gap:0!important`，屏幕与打印一致按 grid 分区排版。
  - 修复空块——`喜／忌` 行归入喜忌组；调候/起运缺表 B 行时自动回退取 1.7 事实卡与 1.8 起运说明；综合评分兼容「76/100（中上）」与「76 分（中上）」，hero 补回评分栏；旺衰去掉重复分数注脚；公历/农历拆成主日期 + 副农历两行。
  - 版式：`时地+旺衰` 上排、`喜忌两说` 与 `调候·起运` 通栏；**喜忌两说改为对照格**——左题头（主路径/推演链 + 口径副标、狐橙/青玉竖线，`data-sub` 渲染），右侧按角色数等分格（内联 `repeat(n,1fr)`），一格一签（角色方章 + 五行色方章）；修复 `_bz_v2_chip_elements` 优先读取 `.bz-xj-el` 既有元素（此前「土火」「木水金」被拼成单个方章）。
- **综合评分事实卡（bz-facts）**：改 flex 自适应（`.score` 整行、事实卡按数量 2/3/4 张自动均分铺满），内部改「左标签列 + 右值/出处」，消除三列空栏与卡内大空白；卡顶按狐橙/青玉/金分色。
- **刑冲合害（bz-rel）**：改 2×2 共享边框网格（奇数末卡跨整行），大号干支 + 水印字 + 细线分区，消除不规则空位。
- **读法图例（bz-lg）**：改通栏双行（22mm 标签章 + 正文 9.2pt/1.86 行高），消除半栏挤压造成的严重换行；底稿「见 1.4 说明」改为「另见本节说明」，避免正文数字引用被清洗后断句。
- **五神（bz-fives）**：重做为「五神谱」五行账行——共享边框五列（序/神位/五行方印/具体干支/取象断语），用神行狐橙高亮、方印反白，干支与断语带小字栏题与虚线分隔；窄屏两行折行，彻底替代五张窄卡。
- **逐句白话一致性**：`_is_gloss` 要求 ≥2 条「「引文」——白话」；用户底稿 3.6 病药说逐句白话补齐为 4 条规范格式，全文 32 条逐句白话统一渲染为 `.gl-row`（原句/白话双栏），不再落 `.art-ledger`。
- 重出用户报告 `workplace/report/bazi_男命_20010922_报告.{md,html}` 并同步更新底稿 `workplace/drafts/bazi_男命_20010922_厚解读.md`（表 B 增补 喜忌/调候/起运 行、5.1 增补力度标注、3.6 逐句白话统一格式）。
- **同步重出其余 4 份八字报告**：`workplace/report/` 下 `bazi_男命_20011118_报告`、`bazi_坤造_19920318_报告`、`bazi_乾造_19881103_报告`、`bazi_坤造_20000720_报告` 全部按新管线重渲染并通过 gate；同时修正这 4 份底稿的 3.6/3.7 逐句白话格式与「见 1.4/5.1」数字引用（改中文节名，避免清洗断句），并修复回退起运标签重复「起运 起运」。`examples/` 与 `存档/` 中的金标样例保持只读不改。
- 以上均为报告管线通用层（`report_atlas.py` 的 `_bz_v2_yuanju` / `_bz_v6_fasi` / `BAZI_REDESIGN_CSS_V6`）改动，后续所有八字报告自动生效，非单份报告特调。
- 版本号 1.6.40 → 1.6.41 全同步；刷新结构快照基线。

### 修复 · 八字组件 v6.4（底层渲染系统性重做）
- **喜忌多态适配**：`_bz_xiji` 不再用后一行覆盖前一行——支持 1.7 出现 2 张（主路径＋推演链）或 3 张（主路径／独立评估／推演链）喜忌卡；2 张保留「相反」中点，3 张自动三栏均分；tag 按口径真实派生（扶抑口径/独立口径/推演链），不再硬编码「身旺抑扶」。
- **一眼摘要喜忌两说**：按 1.7 卡数量支持 2–3 行（主路径/独立评估/推演链），并与表 B 喜忌行去重合并；左题头＋右角色等分格、五行色方章、角色章分离，元素独立方章（修复「土火/木水金」合并）。
- **刑冲合害（bz-rel）**：按卡数自适应——2 卡两列、3 卡三列、4 卡 2×2，取消奇数末卡跨行造成的不平衡；保留色顶线、水印字、大号干支对。
- **评分事实（bz-facts）**：重做为「综合评分横幅 + 全宽事实账行」——评分改左右两栏（左大分数/档位，右构成条+刻度）；每条事实一行（左标签 34mm + 右值/出处），任意 2–5 条不空列、长短文本不挤压，左色轨与顶墨线区分层次。
- **小节题牌（h3-plate）**：八字报告范围重做——狐橙编号方章 + 衬线题 + 通栏细线 + 右侧副标，长题自动换行不撑破。
- **五神谱**：五行账行在既有版式上稳定输出；同步刷新 `examples/html/06_八字.html`，并按用户要求归档三份实测报告到 examples（用户删除的个人隐私旧例不再重建）。
- **归档与文档同步（2026-12-18）**：三份八字实测报告归档 examples——`examples/html/06_八字02_坤造19920318.html`、`06_八字03_坤造20000720.html`、`06_八字04_乾造19881103.html`，对应报告 md 入 `examples/厚解读_variants/06_八字_*_报告.md`；`06_八字.html` 与 `06_八字02_坤造19920318.html` 组成新八字双金标（`blueprints/bazi.json` golds/goldNotes 同步）。`docs/报告视觉设计规范.md` / `.html` 升 v1.45（新增 7.5.19 / 6.35，路由顺延 6.36），`docs/报告设计升级总方案.md` 升 v1.12（新增「二十」）。

### 验证
- `fcfv_test --strict` + 形制门/设计系统/Art 审计通过（重出报告）。
- `render_coverage_test`、`report_regression`、`design_system_test`、`design_snapshot_test`（--update 后）全绿。

## [1.6.40] - 2026-12-18

### 变更 · 奇门三案例归档与文档同步
- **样例归档**：将三份最新奇门实测报告（v1.6.39 设计定稿）归档到 examples：
  - `examples/html/05_奇门01_求财洽谈.html` ← `workplace/report/qm_求财洽谈_20261217.html`；底稿 `examples/厚解读_variants/05_奇门_求财洽谈_厚解读.md`
  - `examples/html/05_奇门02_出行方位.html` ← `workplace/report/qm_出行方位_20261218.html`；底稿 `examples/厚解读_variants/05_奇门_出行方位_厚解读.md`
  - `examples/html/05_奇门03_求职面试.html` ← `workplace/report/qm_求职面试_20261221.html`；底稿 `examples/厚解读_variants/05_奇门_求职面试_厚解读.md`
  - 三份均过 `cast.py qimen --report-from` 标准产线（含 fcfv_test --strict 与形制门），内容与 workplace 原件一致。
- **文档同步**：
  - `docs/报告视觉设计规范.md` 升 v1.44：新增 v1.44 修订行，奇门章节 §7.5.3 重写为 v11.3 最终图鉴（18 项组件 + 三份实测样张），更新版本头与样例清单。
  - `docs/报告视觉设计规范.html` 升 v1.44：KPI 版本/更新日期、6.11 奇门图鉴重写、新增 6.34「奇门实测案例样张归档 · v11.3 定稿」，原 6.34 改为 6.35，页脚版本同步。
  - `docs/报告设计升级总方案.md` 升 v1.11：进度表第 4 行奇门更新为 v1.6.39 定稿 + 三案例归档，追加「二十、奇门视觉重构与三案例归档（v1.6.34–v1.6.39）」。
  - `design-system/blueprints/qimen.json` goldNotes 记录 v11.3 定稿与三案例归档。
- 版本号 1.6.39 → 1.6.40 全同步。

### 验证
- `render_coverage_test`、`report_regression`、`design_system_test`、`doc_path_test`、`architecture_test`、`design_snapshot_test` 全绿。

## [1.6.39] - 2026-12-18

### 变更 · 奇门 v11 结构与排版重做（去圆形化 · 消除空栏 · 图随文走）
- 回应「只是换颜色」「不喜欢圆形元素」「排版留很多空」：在 `atlas_ext/qimen_style.py` 追加 v11 结构层并在 `qimen_v4.py` 重组关键三宫 DOM：
  - **全局去圆形**：应期刻度/应期印、三段序号、事态节点、五行章、生克元素、方位中心、判词进度全部改「方印 / 方块刻度 / 短竖条」；删除方位卡圆形五行标，五行并入宫位行（如「巽四 · 木」按五行色）。
  - **九宫盘改左右双区**：左为式盘 3×3（宫字+五行方点 / 15.4pt 大字门名按三吉门狐橙、死惊伤朱红、余墨灰）；右为 46mm「盘眼 · 关键提要」栏，把值符值使、三吉门、日空时空做成满栏三块提要，图例简称缩为脚注（flex 分布铺满整栏）；窄屏堆叠。
  - **关键三宫重排**：左 3×3 落宫图（三宫淡彩高亮、余宫纸灰）+ 右三张宫卡（24pt 宫字 + 宫职 + 说明）+ 底部「三宫生克关系条」（由五行自动推演：日干/时干/用神两两 生·克·受生·受克·比和，按关系着色）；彻底消除此前三张大卡的空荡。
  - **四路用神回横栏**：28mm 暖纸路栏（2.4pt 角色竖线）+ 右侧卡带按列数自适应铺满，无空列；落宫方章 21×14mm / 18pt；占位符「见 ⑩」「—」整块移除。
  - **横看生克**：三节点去圆、元素改方签；用神节点墨底反白为焦点；五条关系改横向对照行（左方向 / 中 19pt 关系词 / 右宫位+断语），隔行暖纸。
  - **原文映照**：改上下对读式编辑行（特征一行 + 朱砂细线引文 + 署尾），去三栏框与中缝圆章。
  - **应期 / 三段**：印与序号改方印（-1.5° 印章微倾）；**时段倾向**改横向时刻表（方等级章 / 时间标签 / 宫位与判语两栏）；**方位倾向**改方寸十字刻度罗盘（去圆环与深色块）。
  - **颜色**：全量回主体 4.0 四色（狐橙/青玉/朱砂/石青）+ 宣纸白，零大面积色块，颜色仅作 1.5~2.4pt 细线/方印/小签/五行点。
- v11.1 横看生克独立重做：改内联 SVG「三宫三角生克图」（用神墨底在上、日干/时干下方两角，三条带箭头墨线 + 白纸关系题签，生绿克红）+ 下方三栏判读（关系词 16pt + 断语）+ 底部三吉门总结条，彻底替换原节点卡+表格行。
- v11.2 定稿：四路用神改「墨线双框宫印 + 单狐橙主色」横栏（42mm 路头：大序 + 路名 + 2.4pt 狐橙竖线；宫印 24×20mm 墨框内嵌 .5pt 狐橙细框；取法/断语无框排版；另一说/缺参数右上角小签）；横看生克改墨/纸/朱砂三色（SVG 节点去黑底、用神改朱砂双线框、箭头墨线、生墨/克朱砂；四角刻度），去除蓝绿彩字。
- v11.3 再重做：四路用神改 2×2 牌局（每路一张带顶橙细线的白卡，路头「大号序字 + 右对齐路名」；路内大号 21pt 墨字宫名 + 五行小方签 + 取法/断语，另一说浅纸底虚线签），无空列；横看生克弃三角 SVG，改三组对读式横带（左宫名 17pt / 中 20pt 关系词 + 菱形刻度线 + 释义 / 右宫名，5mm 留白隔行暖纸），并把「0/3 可用」改为「三门无一可用」文字表述（去数字运算式）。
- 重出三份 workplace 实测报告与 `examples/html/05_奇门.html`；刷新结构快照；`docs/报告视觉设计规范.md` 升 v1.43；`qimen.json` goldNotes 记 v1.6.39。

### 验证
- 实测报告逐组件截图验收；1000px/420px 无横向溢出。
- `render_coverage_test`、`report_regression`、`design_system_test`、`doc_path_test`、`architecture_test`、`design_snapshot_test` 全绿。

## [1.6.38] - 2026-12-18

### 变更 · 奇门 v10 推倒重来（主品牌色 · 无大色块 · 奇门专属版式）
- 用户反馈「用色块填不高级、不要偏离主体风格」；重置 `atlas_ext/qimen_style.py`：色板回到主体 4.0 四色（狐橙 #F06A22/#C84E12、青玉 #2B9B7C/#1E7A60、朱砂 #D64030/#B33022、石青 #2F5F9E/#254C83）+ 宣纸白 #FCFBF8，**全部白纸底、零大面积色块/渐变/粗彩条**；颜色只作 1.5~2pt 细线、空心章、小实色标签与 1.8mm 五行色点；版式按 01~04 金标尺度（.5pt 纸线 + 上下 1pt 墨线框、3mm/5.6mm 外边距、.xl-cap 题头 10.2pt 宋体宽字距 + 5.7pt 灰副标、正文 7.4~8.6pt / 标题 9.6~10.8pt / 核心字 13~28pt）。
  - **九宫盘**：纸底 3×3 式盘 + 外双线墨框内缩、宫名 13.2pt 墨字 + 1.8mm 五行色点、门 11pt、干 11.6pt、标注朱砂细框签、盘脚暖纸栏。
  - **关键三宫**：按用神狐橙 / 日干石青 / 时干青玉重排三席白底大席（1.6pt 细顶线 + 空心描边宫职签 + 28pt 墨字），删除实色块、水印与旧底脚，修正 1.1b 标题去重。
  - **四路用神**：改四栏并列对照板（壹~肆 16pt + 路名右对齐），落宫改白底墨框大章（14.6pt），取法行 2pt 角色细左线，另一说虚线章独立成栏底部；按 ≤980 两栏 / ≤760 单栏响应。
  - **局体牌**：排局 20pt + 狐橙节气方签、四柱 2pt 彩顶线小柱（石青/木/狐橙/朱砂）、事实 8.4pt、值符值使暖纸底 + 狐橙细左线。
  - **影响总表**：2.6mm 狐橙/青玉/石青/灰细分段条、图例 6.4pt；白底卡 2pt 左线（决定=狐橙/修正=青玉/取象=石青/刻度=灰）、隐序号、6pt 小实色签、标题 10.8pt。
  - **四类判定**：无框发丝行（隔行暖纸），9.4mm 方印（成立=朱砂实印、未立/两说=墨线空心印 -2°）、标题 10pt + 附注 + 依据/落宫 8.4pt；顶部朱砂圆点 + 14pt 中文计数。
  - **三说并列**：采用行暖纸底 + 2pt 狐橙左线、狐橙采用签，三案纵向整行；标题 10.4pt / 字段 8.4pt。
  - **七层**：吉青玉 / 凶朱砂 / 中石青 2pt 侧线 + 16pt 层序、隔行暖纸；**横看生克**：三节点暖纸描边席（石青/狐橙/青玉 2pt 顶线）+ 空心狐橙「用神」章，关系词 15pt（吉青玉/凶朱砂）。
  - **应期 / 三段**：应期四色细线统一为狐橙/石青/青玉/墨灰 + 狐橙日期签；三段白底细栏 + 石青/狐橙/青玉节点。
  - **八方五件套**：32mm 彩线栏目（首选狐橙/次选青玉/避忌朱砂）+ 隔行暖纸 + 放大留白，结论 9.6pt、条目 8.4pt、落点暖橙块、反例浅朱块。
  - **方位倾向**：白纸九宫 + 档位细顶线 + 18pt 方位名 + 五行色点 + 空心/实心档位签 + 纸底朱砂罗盘（去深蓝重块）。
  - **时段倾向**：两列账册，推荐狐橙/可用青玉/禁避朱砂，白底描边等级方章（推荐实心），时间 10.6pt。
  - **条文四型 / 映照 / 吉凶**：条文纯色 13pt 序字 + 10.4pt 标题 + 8.6pt 正文；映照改无框编辑式对照行 + 狐橙空心对读章；对撞改极浅青玉/朱红底 + 细线。
- v10.2 精修：九宫盘宫名拆为「宫字+五行点 / 大字门名」，门名按吉（三吉门狐橙）/凶（死惊伤朱红）/平（墨灰）着色；关键三宫改淡彩三席（橙/蓝/青玉）32pt 墨字；横看生克用神节点改墨底反白焦点；时段倾向改横向时刻表（大等级章 / 时间标签 / 宫位判语两栏）；四路用神移除「见 ⑩」「—」占位方章；事态三段/应期/节点/映照/对撞字号放大。
- 重出三份 workplace 实测报告与 `examples/html/05_奇门.html`；刷新结构快照；`docs/报告视觉设计规范.md` 升 v1.42；`qimen.json` goldNotes 记 v1.6.38。

### 验证
- 实测报告逐组件截图验收；1000px/420px 无横向溢出。
- `render_coverage_test`、`report_regression`、`design_system_test`、`doc_path_test`、`architecture_test`、`design_snapshot_test` 全绿。

## [1.6.37] - 2026-12-18

### 变更 · 奇门 v8 版式升级（大字号 · 大色板 · 去控件感）
- 用户反馈 v7「与整体主体风格漂移、排版设计低质不高级、没有设计感」；重新对照 01~04 金标逐项研究其版式共性（大字、留白、大色块、极少小标签、少嵌套框），对 `atlas_ext/qimen_style.py` 整章做 v8 版式升级（DOM 结构不变）：
  - **全局**：正文与说明整体上调（正文 9.6~10.4pt、标题 12~16pt、核心字 21~36pt、标签不低于 6.6~7.2pt）；组件外边距扩到 5mm/7.5mm，题头加高；去掉大部分灰色小胶囊底与嵌套边框，改用留白 + 细线 + 浅色块。
  - **关键三宫**：由 3×3 宫格改 02 梅花「体用卦气」同款三块大幅彩色面板（隐藏其余六宫）：宫名 36pt、五行圆章 7.4mm、实色宫职签，用神橙/日干蓝/时干青玉三色顶线+浅底；修复此前「其余宫位（略）」图例与旧 `1.1b 关键三宫` 标题叠加的重复感，组件题头与 h3 去重。
  - **九宫盘 / 读法 / 九宫全量表**：宫格加高到 36mm、宫名 16.6pt、奇门 12.6pt、干 14.6pt；盘脚说明改橙方标 + 9pt 文字；读法卡放大；全量表宫名 17pt、子格 10.6pt、克应 9.4pt。
  - **局体牌**：排局名 27pt、节气签 11pt；四柱加宽加高、干支 17pt；九项事实值 10.4pt、标签 6.8pt、格子加高。
  - **四路用神**：路栏 31mm / 路序 25pt / 路名 10.2pt；落宫方章 21×15mm / 20pt；主卡去掉「本路取法」小标（仅另一说/缺参数保留 6.6pt 虚线标）；取法行改左彩线无底框、值 10.4pt。
  - **盘面影响总表**：隐藏小眉标，主标题 15pt、总项 24pt、权重条 10mm 高；分组标题 13.6pt、卡片标题 12.8pt、描述 9.4pt、标签 7.4pt、印章序号 6.8mm。
  - **四类逐项判定**：顶部计数加大（20pt 印章字 + 6.6mm 圆点）；卡片改白纸方印卡（36mm 判定栏，成立白底实红 22×17mm 方印、未成立墨线空心印）；标题 15pt、行文 9.8pt、去掉灰底标签改纯文字小标。
  - **三说并列 / 七层 / 应期 / 事态三段 / 横看生克 / 原文映照 / 吉凶因素 / 条文四型**：整体字号上调 10~20%，层序 28pt、七层正文 9.8pt、应期圆章 10.6mm、三阶段标题 13.6pt、生克节点字 16pt/关系词 21pt、映照引文 9.8pt、对撞正文 9.6pt、条文正文 9.8pt。
  - **八方方位盘**：方位名 19pt、用途 9.4pt、理由 8.8pt；中宫罗盘加大。
  - **八方五件套**：取消大面积深色侧栏，改浅色渐变侧栏 + 左侧 3.4pt 彩线 + 彩字序号 25pt、方向 15.4pt；正文行白底、结论 11pt、行文 9.4pt。
  - **时段倾向**：由五列窄牌改两列大卡（末卡整行），方章 13mm/19pt、时间 12pt、判语 9.4pt。
- 重出三份 workplace 实测报告与 `examples/html/05_奇门.html`；更新结构快照；`docs/报告视觉设计规范.md` 升 v1.41；`qimen.json` goldNotes 记 v1.6.37。

### 验证
- 实测报告逐组件截图与 1.1/1.2/1.3/1.4/2.1/2.5 上下文整页截图验收；1000px/420px 零横向溢出。
- `render_coverage_test`、`report_regression`、`design_system_test`、`doc_path_test`、`architecture_test`、`design_snapshot_test` 全绿。

## [1.6.36] - 2026-12-18

### 变更 · 奇门 v7 视觉重构（白纸五行彩签 · 对齐 01~04 金标）
- 用户反馈 v6 配色（米黄/棕褐旧纸感）与排版太丑，对照 01~04 金标（品牌 5.0 纯白纸本 + 狐橙/青玉/朱砂/五行五色）整章重写 `atlas_ext/qimen_style.py`（`CSS_V6` 内容替换为 v7），并给 `qimen_v4.py` 补充五行着色 class：
  - 统一骨架改为金标同款：纯白底、取消双墨线与阴影、仅保留顶部 1pt 墨线 + 底部细灰线；题头改「橙色小方标 + 黑宋标题 + 灰细副标」（去掉米黄渐变/粗竖色条）；全篇色系改品牌 4.0 令牌（ink #151515 / fox #F06A22 / jade #2B9B7C / red #D64030 / line #E5E7E3）。
  - 五行五色分区着色：`_pan_wx` / `_palaces_wx` / 方位盘 / 四路用神落宫章 / 方位卡 / 关键三宫 自动挂 `wx-mu/wx-huo/wx-tu/wx-jin/wx-shui`，取用 `--wx-*-c/s/b` 三色：九宫盘与九宫全量表按宫位五行铺浅色渐变+彩色顶线+彩色宫名；方位倾向 3×3 卡按五行上色；四路用神落宫方章与五行圆签同色。
  - 局体牌：四个干支柱改蓝/绿/橙/红四色顶线浅色柱（年/月/日/时）；关键事实格白底 + 值符值使橙色顶线。
  - 四路用神：四道横栏分别用 水蓝/青玉/金/狐橙 浅色底与路序色；取法条左线同落宫五行色。
  - 关键三宫：用神橙、日干蓝、时干青玉三色面板（浅色渐变+3pt 顶线+实色宫职签），宫名按五行色；其余宫位虚线压灰。
  - 横看生克：三节点改金标「体用」式三色面板（日干蓝/用神橙/时干青玉），关系卡白底 + 五行/吉凶顶线；吉凶因素汇总改青玉/朱红两块浅色对撞面板 + 实色标签。
  - 影响总表：权重条改实色橙/青玉分段；卡片改白底细线双列（无米色底），中文印章序号 + 实色「决定级/修正级/选取级」标签；图例胶囊化。
  - 四类逐项判定：保持纵向判定卡，判定栏改纯白/浅红双底色，成立方印实红、未成立墨线空心；依据/落宫改浅灰胶囊标签；隐藏旧版 `qm-tm::before` 的 `01..04` 定时编号。
  - 七层：三色改为青玉/朱红/金（取消棕褐）；应期四则：橙/蓝/青玉/金四色时间轴与顶线；事态三段：蓝/橙/青玉；时段倾向：状态色顶线 + 白卡；原文映照：白底橙「对读」竖章 + 淡红引文笺；条文/要点/条件：四型主题色印章与标签；八方五件套：橙/青玉深色栏 + 浅红避忌栏 + 白底行卡。
- 重出三份 workplace 实测报告与 `examples/html/05_奇门.html`；`render_snapshots.json` 刷新奇门/梅花哈希；`docs/报告视觉设计规范.md` 升 v1.40；`qimen.json` goldNotes 记 v1.6.36。

### 验证
- 实测报告逐组件截图：九宫盘、局体牌、四路用神、关键三宫、影响总表、四类判定、三说并列、七层、横看生克、原文映照、吉凶因素、事态三段、应期四则、八方五件套、方位盘、时段倾向、条文/要点/条件全数验收；1000px/420px 零横向溢出。
- `render_coverage_test`、`report_regression`、`design_system_test`、`doc_path_test`、`architecture_test`、`design_snapshot_test` 全绿。

## [1.6.35] - 2026-12-18

### 变更 · 奇门 v6 细修（去阿拉伯编号 + 2.1 判定卡重构 + 实测报告重出）
- 按用户第二轮人工反馈：所选框选组件均不要阿拉伯数字编号/计数，改用中文印章字或图形点阵替代；2.1 四类逐项判定不再做成「表」，改为左右分区判定卡。
  - **2.1 四类逐项判定**：`.qm-jcard` 由 2×2 表格卡改为纵向判定卡（左 31mm 判定栏：小字「判定」+ 方印「成立/未成立」；右栏：大号类别名 + 依据/落宫行）；顶部计数条改「硬伤成立 叁 项」中文印章字 + 4 枚朱砂实心/空心圆点；卡片戳记中的数字自动改用中文（如「成立 二 处」「门克宫 二 处」）；移除旧版 `qm-jcard::after` 的 `01/02` 元素。
  - **四路用神**：路序大号「一/二/三/四」改「壹/贰/叁/肆」，与印章体系统一；落宫方章、五行圆签、本路取法/另一说/缺参数标签保持。
  - **盘面影响总表**：卡片序号 `01..` 改「壹贰…」中文序号；总项数、分层项数、权重条与图例计数全部改中文数字（十四、十二、十三、二…），去阿拉伯数字；权重条保留 决定级/修正级两个分段。
  - **竖看七层**：左侧大号层序改「壹～柒」印章字。
  - **八方逐宫五件套**：卡左栏序号 `01..09` 改「壹～玖」印章字，主色调不变（首选/次选深色金玉栏、避忌浅朱砂栏）。
  - **方位倾向**：中宫罗盘三档计数改中文（零/二/六）。
  - **时段倾向**：顶部推荐/可用/禁避计数改为对应色的小方块点阵（推荐狐橙、可用青玉、禁避朱砂），不再显示数字。
  - **三说并列**：三案并置时自动改纵向整行（`.qm-says--many`），避免两行两列错落；采用卡标题自动去掉「（本报告采用）」重复字样。
  - **关键三宫**：去掉旧 `pan-foot` 说明条与关键宫中的多余圆点，只保留三色宫卡 + 顶部图例。
- 重出三份实测报告（`workplace/report/qm_求财洽谈_20261217.html`、`qm_出行方位_20261218.html`、`qm_求职面试_20261221.html`）与示例 `examples/html/05_奇门.html`，用户浏览器中旧版 v5 报告已覆盖为新版 v6。
- 文档与快照：`docs/报告视觉设计规范.md` 升 v1.39；`qimen.json` goldNotes 补 v1.6.35 细修记录；`render_snapshots.json` 更新奇门/梅花当日哈希。

### 验证
- 实测报告逐组件截图：关键三宫、局体牌、四路用神、盘面影响总表、四类逐项判定、三说并列、七层、横看生克、原文映照、吉凶因素、事态三段、应期四则、八方五件套、方位盘、时段牌、条文/要点/条件均重绘验收；桌面 1000px / 420px 零横向溢出。
- `render_coverage_test`、`report_regression`、`design_system_test`、`doc_path_test`、`architecture_test`、`design_snapshot_test` 全绿。

## [1.6.34] - 2026-12-18

### 变更 · 奇门 v6 墨谱图鉴（全部图鉴组件视觉重做）
- 用户反馈奇门 v5 各图鉴组件「没有设计感、像表格、丑」，对照 01~04 金标（六爻/梅花/小六壬/大六壬）做整章视觉升级：新增 `scripts/libs/util/atlas_ext/qimen_style.py`（`CSS_V6`，仅奇门注入，作用域 `body[data-shufa="qimen"]`），重写 `atlas_ext/qimen_v4.py` 的 DOM 修正并修复 `qimen.py` 拼接 CSS 时 `"\n"` 被误写成字面 `\n` 导致令牌规则失效的问题。
  - 统一题头 `.qm-cap`：暖纸渐变 + 狐橙竖标 + 底部狐橙引线；统一图鉴外框（双墨线 + 轻投影 + 大留白）；正文全面放大到 8.2~11.4pt、标题 11~24pt。
  - **1.1 关键三宫**：原「L1 主判 · 用神与三宫」改名「关键三宫」（去掉内部编号 L1，副标改为白话：用神看事成不成、日干看你、时干看事势）；保留原始 `ch-hero/ch-line` 内容；三宫按 用神(狐橙)/日干(青玉)/时干(赭石) 变色 + 角标改完整「用神宫 / 日干宫 · 你 / 时干宫 · 事」，其余宫位虚线压灰；清掉原 `ch-name` 中「见实/实」等不可读杂标。
  - **1.1 九宫盘图 / 读法 / 1.2 全量表**：盘格放大加色、图注改胶囊；读法图例改双栏卡片；九宫全量表改 3×3 卡片网格 + 宫名五行签 + 三列宫格 + 克应/四害色签。
  - **1.3 局体牌**：暖纸 hero 区（24pt 排局名 + 节气狐橙签 + 四柱竖排干支柱，时柱高亮）+ 3×3 关键事实卡（值符/值使狐橙左线，空亡卡压灰）。
  - **1.3 四路用神**：四道横栏（左栏大号路序 + 路名；右栏取法卡），落宫方章 + 五行圆签 + 取法条 + 另一说虚线章。
  - **1.4 盘面影响总表**：`zw-impact` → `qm-impact` 信息图：分段权重横条（决定级/修正级/取象级/刻度级，段内带标签与计数）+ 图例胶囊 + 分层卡阵（双列卡片、左侧分层色条、标签改「决定级/修正级/取象级/刻度级/不参与」、每层一句作用说明）；`details.imp-more` 改设计化折叠条。
  - **2.1 四类逐项判定**：数字计数 `2 / 4 项成立` + 朱砂/空心圆点进度 + 2×2 判定卡（成立卡朱砂顶线/实心印，未成立墨线空心印）。
  - **2.5 三说并列**：顶部「本盘采用」横幅（自动取采用法名）；三栏并置法案卡，采用卡狐橙顶线 + 实心「采用」竖签，其余「备参/不采用」，去掉原「取/存」单字角标。
  - **竖看用神落宫 · 七层**：七行阶梯账册，左侧大号「一~七」+ 层名，按吉/凶/中分别青玉/朱砂/赭石左线 + 同色判签；内容/判语/依据三级字号。
  - **横看生克**：三宫节点卡 + 中线连接（用神宫狐橙强调、封签改完整「用神」）+ 2 列关系卡（吉青玉/凶朱砂左线、大字生克词、第五张整行）。
  - **应期四则**：顶部时间轴 4 节点（壹贰叁肆方印圆章）+ 四张应期卡（四色顶线、与时间轴对齐），日期统一胶囊。
  - **事态进度 · 三段**：三阶段卡（壹贰叁序号 + 阶段色彩带：已发生赭石/现在狐橙/将发生青玉）+ 卡间箭头，去掉竖排小字。
  - **八方逐宫五件套**：九张方向档案卡，左栏大号序号 + 方向宫位 + 档位（首选/次选深色金玉牌，避忌浅朱砂牌）；右栏结论引言 + 依据/术语解读双列 + 落到你身上（狐橙）+ 反例（朱砂虚线）。
  - **八方逐宫 · 方位倾向**：3×3 洛书方盘，方位卡 16pt 大字 + 档位签 + 宫位/用途/理由；中宫改深墨指南方位罗盘（南上北下、左东右西，纠正原「北↑」方向错误）+ 三档计数。
  - **时段倾向**：顶部推荐/可用/禁避计数条（数字）+ 五列时段牌（推荐狐橙实心方章、可用青玉、禁避朱砂）。
  - **条文与要义 / 要点与取舍 / 说明与条件 / 补记与校验**：分型题头色（朱砂/狐橙/青玉/赭石）+ 壹贰叁…方章；要点三选一后自动标出「本报告取谁」（狐橙高亮）与「另一说留作什么」（青玉高亮）；补记与条件统一卡片化。
  - **原文映照 · 局象对读**：中间「映」单字章改为竖排「对读」章；左侧本局特征卡 + 右侧原文引文（朱砂细线 + 引号水印 + 书署右对齐）。
  - **吉凶因素汇总**：改逐维对撞卡：维度牌 + 有利面（青玉左线）/不利面（朱砂左线）双卡。
- `examples/html/05_奇门.html` 重出（1,342,957 字节）；`design-system/baselines/render_snapshots.json` 更新奇门结构快照（同日梅花 hash 因日期滚动同步更新）。
- 文档与地籍：`docs/报告视觉设计规范.md` 升 v1.38 并记 v1.38 修订；`design-system/blueprints/qimen.json` goldNotes 追记 v6。

### 验证
- 浏览器截图验收：局体牌、四路用神、影响总表、四类判定、三说并列、七层、生克、应期、三段、八方五件套、方位盘、时段、条文/要点/条件/补记、关键三宫、原文映照共 20 个组件全部重绘；桌面 1000px 与移动 420px 均零横向溢出。
- `render_coverage_test`、`report_regression`、`design_system_test`、`doc_path_test`、`architecture_test` 全绿。

## [1.6.33] - 2026-12-17

### 修复 · 奇门 v5 视觉回调（宣纸墨线 · 去重黑/去彩底/去阿拉伯编号）
- 用户反馈 v4 组件「黑底太重、网线斜纹、阿拉伯数字过多、颜色杂乱、斜杠堆叠」；`atlas_ext/qimen_v4.py` 整体重写为 v5 清雅版式：
  - 移除 h3 题牌覆盖（恢复原样式）；`qm-ju` 去墨黑底改宣纸双栏 + 四柱细线格；`qm-cross` 去箭头网络改三宫并置 + 关系账册；`qm-says` 去进度条改三栏素笺；`qm-notes` 编号改汉字且去色块/水印；`qm-stages` 去渐变与编号改手卷三栏；`qm-dirs` 去填色/斜纹改洛书素笺九宫且中宫图例无斜杠；`qm-hours` 去彩条/斜纹改素笺五列；`qm-l1` 去彩底改素纸只点三宫；`qm-map` 去编号箭头改对读笺「映」章；`qm-ju/qm-route` 去除 `01/02` 编号并以汉字「一二三」表序；全正文宫位数字统一转汉字（乾六/离九…），装饰编号全部汉字化。
  - 1.4 盘面影响总表由通用 `zw-impact` 重排为奇门专属 `qm-impact` 分层素笺（决定/修正/刻度/取象分组、双列账册、无彩条）。
- `examples/html/05_奇门.html` 与三份 2026-12 实测报告重出；`render_coverage_test`、`design_system_test`、`doc_path_test`、`report_regression` 全绿；版本同步 1.6.33，`docs/报告视觉设计规范.md` 升 v1.37。


## [1.6.32] - 2026-12-17

### 新增 · 奇门 v4 视觉升级（信息图版式）
- 新增 `scripts/libs/util/atlas_ext/qimen_v4.py`（仅奇门注入，`CSS_V4` 追加到 `qimen.py` 的 `CSS_V2`，并在 `polish()` 末段执行 DOM 重排）：
  - **局体牌 `qm-ju`**：左侧水墨「局体牌」大底 + 22pt 排局/节气 + 四柱干支格，右侧 3×3 仪盘格（02 序号、值符/值使「· 枢」强调）。
  - **四路用神 `qm-routes`**：按「一二三四路」分组为四道纵栏（19pt 大号路序、双说并列/单路取用签、两说/缺参态区分）。
  - **三说并列 `qm-says`**：三栏法案（法 01 竖签 + 取/存方印）＋顶部取舍进度条（n 取 / n 不取）。
  - **横看生克 `qm-cross`**：三宫关系网络图（日干 · 用神 · 时干 + 墨底用神中枢 + 生克连线）＋ 5 张判词卡（关系词 19pt）。
  - **应期四则 `qm-timing`**：顶部枢轴刻度带（编号 + 填/冲/实/马方印）＋四张应期牌，日期自动高亮为 `qm-date` 胶囊。
  - **四害判定 `qm-judge`**：硬伤计数条（n/4 + 四格成立/未检出）＋ 朱砂实印/墨线空印判定卡。
  - **条文卷宗 `qm-notes`**：按题头分型（`--law` 法条竖栏、`--cond` 条件清单方框、`--points`/`--memo`），法条加条号竖条与引号水印。
  - **事态三段**：通用 `at-stages` → 奇门专属 `qm-stages`（三阶段轨 + 竖排阶段章 + 连接箭头）。
  - **八方逐宫 `qm-dirs`**：按洛书九宫重排为 3×3 方位矩阵（每宫五行方章 + 档位/用途/理由），中宫为墨底方位盘图例（首选/次选/避忌计数 + 指北）。
  - **时段牌位 `qm-hours`**：五行择时牌 + 顶部 推荐/可用/禁避 计数条。
  - **L1 主判盘**：`ch-grid` → `qm-l1`（用神宫狐橙框、日干青玉、时干赭石、余宫压灰）。
  - **原文映照谱**：`at-dossiers` → `qm-map`（序号/局象特征 → 映照箭头 → 原文引文 + 书名），十行成册。
  - **小节题牌**：墨底编号牌 + 朱线题签（覆盖 `.h3-plate`）。
- `examples/html/05_奇门.html` 重出；三份 2026-12 实测奇门报告同步重出，均通过 `cast.py --report-from` 正式交付门与 `design_system` / `report_art` 审计。

### 验证
- `render_coverage_test`、`design_system_test`、`doc_path_test` 全绿；`05_奇门.html` 与三份实测报告 `qm-*` 必需组件齐全、无兜底外观。


## [1.6.31] - 2026-12-17

### 变更 · 大六壬实测案例重命名归档至 examples + 文档同步
- 将 `workplace/report` 的三份大六壬测试报告重命名归档到 `examples/html/`，对应厚解读底稿归档到 `examples/厚解读_variants/`：
  - `04_大六壬01_生意成交.html` ← `lr_生意成交_报告.html`（底稿 `04_大六壬_生意成交_厚解读.md`）；乙丑日辛巳时·大雪，贼克·重审，三传 丑→戌(空)→未，中平 66/100。
  - `04_大六壬02_感情心意.html` ← `lr_感情心意_报告.html`（底稿 `04_大六壬_感情心意_厚解读.md`）；乙丑日甲申时·大雪，返吟·无依兼重审（九宗门修正后），三传 戌→辰→戌，中平 61/100。
  - `04_大六壬03_出行顺利.html` ← `lr_出行顺利_报告.html`（底稿 `04_大六壬_出行顺利_厚解读.md`）；丙寅日己亥时·大雪，涉害（附元胎/亨通/和美/冲破），三传 申→亥(空)→寅，中上 72/100。
- 文档/契约同步：`docs/报告视觉设计规范.md` / `.html` 升 v1.35（新增「大六壬实测案例样张归档」节）、`docs/报告设计升级总方案.md` 第十九节、`design-system/blueprints/daliuren.json` goldNotes 追记归档清单。
- 说明：三份与 `04_大六壬.html` 同为实测样例（非紫微/八字金标），均通过 `fcfv --strict` 12 项与标准产线形制门；晋升金标仍需用户验收指定。

### 验证
- 归档文件存在且大小正常（1.35/1.35/1.35MB HTML；143/133/138KB 底稿）；`validate_design_system`、`design_system_test`、`doc_path_test`、`architecture_test` 全绿。

## [1.6.30] - 2026-12-17

### 修复 · 梅花 v7 离卦五行映射勘误 + 土金强区分
- 用户指出「离为火」卡却呈黄色、土与金仍看不清：定位 `_TRI_WX` 把「離/离」误写为 `jin`（金）；v6 土 `#A05A26` 与金 `#C99612` 色相/明度过于接近。
- `atlas_ext/meihua.py` 修正 `_TRI_WX`（離/离→huo；乾/兑金、震/巽木、坎水、坤/艮土），并追加 `CSS_V7`：
  - 土改深赭褐 `#8A4A20`（浅底 `#F6EADF` / 边 `#D9BE9F`），金改明鎏金 `#D6A21A`（浅底 `#FBF3D4` / 边 `#EAD388`）；金行实爻叠加鎏金渐变 `linear-gradient(180deg,#EFC94C 0,#C8920F 100%)`，断爻用 `#D6A21A` 双段，与深赭土、朱砂火双重拉开。
  - 金行小字可读：卦名 `#B88A10`、五行签字/图例字 `#9C750E`；土行图例/成员字 `#8A4A20/#7A3F1A`。
- 产物：4 份梅花样张重出；实测 `02_梅花01_爻狐验收.html` 的 `离为火` 卡类为 `mh-hex wx-huo wx2-huo`，卦名/顶缘/爻线均为朱砂红 `#D8392A`。
- 契约/文档：`components.json` 梅花组件追记 v7；`blueprints/meihua.json` goldNotes；`docs/报告视觉设计规范.md` / `.html` 升 v1.34；`docs/报告设计升级总方案.md` 补记。

### 验证
- 浏览器实测：离为火 `wx-huo`、天火同人/泽风大过 `wx-jin` 金行实爻渐变 `rgb(239,201,76)` 起、图例土 `#8A4A20` vs 金 `#D6A21A`（文字 `#9C750E`）清晰可分；体用 `mh-side ti wx-huo` 保持朱砂红；零溢出。
- `render_coverage_test`（新增八卦五行映射断言 离→火 + 土金 CSS 特征）、`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system` 全绿；基础样张 DOM 无变（快照基线不变）。

## [1.6.29] - 2026-12-17

### 变更 · 梅花 v6 明丽五色（辨识度优先 + 五行图例条）
- 针对用户反馈 v5 五色「一点都不明细、完全不能看好」：`atlas_ext/meihua.py` 追加 `CSS_V6` 并扩展 `_mh_color` 追加图例：
  - 五色重构为高辨识度明丽五色：木松翠 `#18945F`（浅底 `#E4F5EC` / 边 `#A6DCC0`）、火朱砂 `#D83A2A`（`#FDECE8` / `#F3BDB4`）、土赭褐 `#A05A26`（`#F8EDE2` / `#E3C6A9`）、金明金 `#C99612`（`#FCF4D6` / `#EBD58F`）、水石青 `#2C6EB3`（`#E7F0FA` / `#B5CFEA`）；色相拉开（绿/红/赭橙/明金/蓝），赭褐与明金再以明度差区分。
  - 卦画加粗：五卦盘爻线 2.1→2.4mm、五卦全字段 2.4→2.6mm，圆角 .5mm。
  - 五卦盘底部新增「五行色」图例条 `.mh-wx-legend`：五枚 2.3mm 色块 + 标签（木·松翠 / 火·朱砂 / 土·赭褐 / 金·明金 / 水·石青），色块与文字取同一 `--wxc`。
- 产物：4 份梅花样张（`02_梅花.html` 及 01~03 爻狐版）重出。
- 契约/文档：`components.json` 梅花组件追记 v6；`blueprints/meihua.json` goldNotes；`docs/报告视觉设计规范.md` / `.html` 升 v1.33；`docs/报告设计升级总方案.md` 补记。

### 验证
- 浏览器实测 `02_梅花.html`：图例五色 `#18945F/#D83A2A/#A05A26/#C99612/#2C6EB3` 清晰可辨；本卦 hero/爻线 `#2C6EB3`、互卦 `#A05A26`、错卦 `#C99612`；图例条 35px 单行、零溢出。
- `render_coverage_test`（梅花断言追加明丽五色与 5 项图例）、`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system` 全绿；`design_snapshot_test` 仅更新梅花一项基线。

## [1.6.28] - 2026-12-17

### 变更 · 梅花 v5 专属典藏五色（替代高饱和五行基础色）
- 针对用户反馈「梅花卦象的颜色依旧是这几个破颜色，没有设计」：`atlas_ext/meihua.py` 追加 `CSS_V5`，仅梅花组件内改用矿石/国画颜料低饱和五色：
  - 木松青 `#3E6E57`（浅底 `#EAF3EE` / 边 `#B9D4C6`）、火朱砂 `#B0473A`（`#FBECE8` / `#E8C2BA`）、土赭石 `#96724A`（`#F7EFE4` / `#DFC9AE`）、金古金 `#9C7D3C`（`#F8F1DF` / `#E0D0A4`）、水黛青 `#44617F`（`#EAF0F6` / `#C1D0E0`）；同时覆盖 `--wxc/--wxs/--wxb`（上卦）与 `--wx2c/--wx2s/--wx2b`（下卦）。
  - 五卦盘每格与五卦全字段每卡加 2pt 上卦色顶缘；上三爻上卦色、下三爻下卦色（断爻双段同色）；卦名与 1.6mm 方点取上卦色；本卦卡改暖纸渐变底 + 上卦色顶缘/描边，`本卦` 小签保留狐橙；修正 `:first-of-type` 高优先级覆盖，本卦卦名不再被狐橙吞掉（`.mh-hex.mh-hex:first-of-type .mh-hex-name`）。
  - `.mh-hex-wx` 五行签改矿石浅底 + 同色字 + 细描边胶囊；体用牌 `.mh-side` 与体党用党 `.mh-ci` 同步低饱和浅底与字色；吉向体用保持青玉洗。
- 产物：4 份梅花样张（`02_梅花.html` 及 01~03 爻狐版）重出。
- 契约/文档：`components.json` 梅花相关组件追记 v5；`blueprints/meihua.json` goldNotes；`docs/报告视觉设计规范.md` / `.html` 升 v1.32；`docs/报告设计升级总方案.md` 补记。

### 验证
- 浏览器实测 `02_梅花.html`：五卦盘本卦 hero/爻线呈黛青 `#44617F`、土 `#96724A`、金 `#9C7D3C` 等矿石色；五卦全字段首卡卦名黛青、第二卡土色 `#96724A`、断爻渐变同色；体用浅底 `#EAF0F6`、成员条左缘 `#44617F`；`本卦` 签仍为狐橙 `#C2531B`；零溢出。
- `render_coverage_test`（梅花断言追加典藏五色与 first-of-type 检查）、`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system` 全绿；快照基线无新增类、保持不变。

## [1.6.27] - 2026-12-17

### 变更 · 六爻 / 梅花 v4 卦象五行着色（爻画按纳甲地支五行 / 卦象眼六爻五色 / 卦名卦五行）
- 针对用户追问「梅花和六爻的卦象里面的颜色是根据卦象设计的吗」并指出 9 份样张（`01_六爻*.html` 5 份、`02_梅花*.html` 4 份）没做到位：复核确认六爻盘面 `.yao-glyph`、详盘 `.ly-line-glyph`、卦象眼 `.ly-hex-yao`（本卦→变卦六爻）仍为墨黑（v3 仅染了六亲干支与六神），梅花本卦卡卦名被狐橙覆盖：
  - 六爻（`atlas_ext/liuyao.py` 新增 `_ly_color2` + `CSS_V4`）：由 `.yao-pos` 与 `.yao-lq` 末字地支建立「爻位 → 纳甲五行」映射，给盘面爻画 `.yao-glyph`、详盘爻画 `.ly-line-glyph`、卦象眼 12 根爻 `.ly-hex-yao` 加 `wx-*` 五行色；断爻渐变按 `var(--wxc)` 生成；卦象眼面板 `.ly-hex-panel` 按卦名首字映射卦五行（震为雷→木、水山蹇→水、地天泰→土等）着色，`.ly-hex-idx` 爻位字与 `.ly-hex-meta b` 卦名同步取五行色；世/应仍由行底与方印标示，不再覆盖爻画五行色。
  - 梅花（`atlas_ext/meihua.py` `CSS_V4`）：本卦 `.g5-hero` 与 `.mh-hex:first-child .mh-hex-name` 提升优先级取五行色（本卦狐橙仅保留暖纸底与顶线）；`.mh-hex-wx` 五行签改五行色＋五行浅底；卦名前加 1.6mm 五行色方点；吉向 `.mh-rel:not(.xiong)` 改青玉洗。
- 产物：9 份样张按 v4 重出。
- 契约/文档：`components.json` 相关组件说明追记 v4；`blueprints/liuyao.json`、`meihua.json` goldNotes 追记；`docs/报告视觉设计规范.md` / `.html` 升 v1.31（新增 v4 小节）；`docs/报告设计升级总方案.md` 补记。

### 验证
- 浏览器实测：六爻盘面 6 爻爻画分别呈土/金/火/土/木/水五行色（`#A66428 / #9A7416 / #C0392B / #A66428 / #2F7A45 / #2F5F9E`），卦象眼左右面板 12 根爻按爻位五行着色（断爻为渐变），面板卦五行 `wx-mu`（震为雷）；梅花本卦 hero 与五行签/卦名均取五行色、关键爻画呈五行色，零溢出。
- `render_coverage_test`（强化梅花断言 + 新增六爻 v4 断言）、`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system` 全绿；`design_snapshot_test` 仅更新六爻 / 梅花两项基线（`ds=True artOk=True`）。

## [1.6.26] - 2026-12-17

### 变更 · 六爻 / 梅花 / 小六壬 v3 色彩升级（推广金标五行三色令牌）
- 针对用户要求将大六壬 v9 的色彩升级推广到六爻、梅花、小六壬全部样张，三术 `atlas_ext/*.py` 追加 `CSS_V3`，梅花/六爻新增 `_mh_color` / `_ly_color` 类注入：
  - 通用：`body .wx-{mu,huo,tu,jin,shui}{--wxc/--wxs/--wxb}` 五行三色令牌（学紫微/八字金标）；题首 `.mh-cap/.ly-cap/.xl-cap` 暖纸渐变底 + 发丝线。
  - 六爻（`atlas_ext/liuyao.py`）：`.yao-lq`（六亲干支末字）与 `.ly-main em` 加地支五行类；`.yao-shen` / `.ly-ls` 六神按五行着色（青木/朱火/勾土/螣土/白金银/玄水）并加 1.4mm 色点；世/应行改暖纸+狐橙左条 / 青玉+青玉左条（世应双条）；用神五行标签五行三色。
  - 梅花（`atlas_ext/meihua.py`）：从 `.g5-sub` / `.mh-hex-sub` 提取上下卦映射八卦五行（乾兑金/震巽木/坎水/离火/坤艮土），`.g5-cell` 与 `.mh-hex` 加 `wx-`（上卦）/`wx2-`（下卦）双类；五卦盘上三爻上卦色、下三爻下卦色、卦名上卦色；五卦全字段卦名与六爻双色、本卦卡暖纸+狐橙顶线；体用牌五行浅底+五行字色（保留体青玉/用朱砂顶线）；体党/用党成员五行左缘渐变条。
  - 小六壬（`atlas_ext/xiaoliuren.py`，CSS 覆盖）：六宫环与六宫卡片改 0.5pt 细线格 + 五行浅底渐变 + 五行顶线 + 五行名字色；落宫/命中改暖纸渐变 + 狐橙顶/底条；卡片五行字段着色；图例节点五行浅底胶囊；题首暖纸渐变。
- 产物：14 份样张（`01_六爻*.html` 5 份、`02_梅花*.html` 4 份、`03_小六壬*.html` 5 份）全部按 v3 重出（尺寸各 +2~4KB，内容不变）。
- 契约/文档：`components.json` 相关组件说明追记 v3；三术 `blueprints/*.json` goldNotes 追记；`docs/报告视觉设计规范.md` / `.html` 升 v1.30（新增 v3 色彩升级节）；`docs/报告设计升级总方案.md` 补记。

### 验证
- 14 份样张重出成功；`render_coverage_test.py` 新增 3 条断言（六爻五行染色/世应暖纸、梅花五行染卦、小六壬六宫五行三色）全绿；`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system` 全绿；`design_snapshot_test` 仅更新六爻 / 梅花 / 小六壬三项基线（`ds=True artOk=True`）。

## [1.6.25] - 2026-12-17

### 变更 · 大六壬 v9 色彩升级（学紫微/八字金标五行三色令牌）
- 针对用户反馈 1.1 课盘 `lj-pan`、1.3 四课 `lj-four`、1.2 天地盘环盘 `lj-ring`、图例条与 `lj-cap` 题头「颜色设计要学金标升级」，在 `atlas_ext/daliuren.py` 追加 `CSS_V9`，并在 `report_atlas._daliuren`（四课）与 `_pan / _ring` 中补五行与天将吉凶类：
  - 五行三色令牌：`body .wx-mu/huo/tu/jin/shui { --wxc / --wxs / --wxb }` 映射 tokens.css 的 `--wx-*-c/-s/-b`（与金标同源）。
  - 1.1 课盘：四课上/下神牌按五行染浅底与边框、大字取五行色，五行小签改实心色章；三传节点左缘与支字按地支五行着色（初传保留狐橙发用左条）；天将/六亲签按吉凶语义着色（吉青玉 / 凶朱砂 / 中赭石 / 空亡朱砂）。
  - 1.3 四课详表：上/下神同用五行浅底与五行字色；天将行按吉凶着色（ji 青玉 / xiong 朱砂 / mid 赭石）；带克课卡朱砂顶线 + 淡红渐变底 + 生克行朱砂加粗。
  - 1.2 环盘：天盘支大字取五行色、天将取吉凶色、地盘支灰墨；日支/干寄宫赭框 + 暖纸底 `#FDF8F3`（天盘仍保留五行色）；中宫暖纸渐变 `#FCFAF6→#F8F4EC`；环格改 .5pt 细线；图例改暖纸底 + 白底胶囊签 + 五行五色点。
  - 题头：天地盘图 / 四课 / 课盘 `.lj-cap` 改暖纸渐变底（`linear-gradient(90deg,#FCFAF6 0,#fff 72%)`）+ 发丝线。
- 契约/文档：`components.json` 更新 `daliuren-pan/four/plate` 说明；`blueprints/daliuren.json` goldNotes 追记 v9；`docs/报告视觉设计规范.md` / `.html` 升 v1.29；`docs/报告设计升级总方案.md` 补记；`examples/html/04_大六壬.html` 重出。

### 验证
- 三份真实案例（`lr_生意成交 / lr_感情心意 / lr_出行顺利`）正式交付门重出通过；浏览器实测：上神牌五行浅底 `#F9EFE2` + 字色 `#A66428`、下神字色 `#2F7A45`、天将吉凶 `#24765F / #D5432F`、环盘天盘支 `#9A7416`、图例五色点齐全、题头/中宫暖纸渐变生效，无溢出无裁切。
- `render_coverage_test.py` 新增「排盘五行染色」断言全绿；`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system` 全绿；`design_snapshot_test` 仅更新大六壬基线。

## [1.6.24] - 2026-12-17

### 变更 · 大六壬 v8 版式重做（确定性标注→三鉴长卷 / 余门录→门目疏录）
- 针对用户复核 v7 后反馈「确定性标注与余门录的布局排版不喜欢」，在 `atlas_ext/daliuren.py` 追加 `CSS_V8` 并改写 `_cert6` / `_gates6`：
  - ⑦ 确定性标注由三栏窄列（各 221px、长文折行拥挤）重做为 **三鉴长卷** `lj-cert8`：白纸题首（细线鉴印 + 10.8pt 墨题 + 右侧三组小图例计数）；三条横带（空组不占位），左 33mm 浅色鉴栏（`#F5FAF8/#FDFAF3/#FDF6F4` + 2.6pt 语义左缘 + 10.4mm 白底细线方印 确/疑/悖 + 11.6pt 组名 + 项数），右双栏条文（gap 8mm）：汉字序号 + 9.2pt 条名 + 8.6pt 衬线正文 + 「案 ·」灰墨注脚；奇数条末条通栏，窄屏鉴栏转横条、条文单栏。
  - ② 余门录由四列行表重做为 **门目疏录** `ljgt8-list`：两栏字典式索引（`columns:2`，column-gap 9mm）；每条＝等宽 01 序号 + 9.6pt 衬线门名与「条 · 成课条件」同行 + 「据 · 依据」次行（7.6pt 灰墨），点线分隔、`break-inside:avoid` 防断条；窄屏单栏。
- 契约/文档：`components.json` 更新 `daliuren-cert` / `daliuren-gates` 部件表与说明；`blueprints/daliuren.json` goldNotes 追记 v8；`docs/报告视觉设计规范.md` / `.html` 升 v1.28（新增 v8 小节）；`docs/报告设计升级总方案.md` 补记；`examples/html/04_大六壬.html` 重出。

### 验证
- 三份真实案例（`lr_生意成交 / lr_感情心意 / lr_出行顺利`）经 `cast.py liuren --report-from` 正式交付门重出通过；DOM 实测三鉴长卷 3 条横带、双栏条文无空格（奇数末条通栏），门目疏录两栏索引 25/43 条对齐、无溢出无裁切。
- `render_coverage_test.py`（v8 断言：`lj-cert8` 三鉴长卷 / `ljgt8` 门目疏录、无 `ljgt7-tbl` 残留）全绿；`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system` 全绿；`design_snapshot_test` 仅更新大六壬基线。

## [1.6.23] - 2026-12-17

### 修复 · 大六壬 v7 规范校准（白纸墨线 · 字号克制 · 纸本档案 · 瓷白书脊）
- 针对用户复核反馈（`b` 字体太大 / 1.5 格局志排版与观感差需重做 / 余门录排版差 / 三个书脊颜色难看 / 刻漏谱题首颜色难看 / 章题字体太大），对照 `docs/报告视觉设计规范.md` §3 用色比例与 §6.2 字号阶做全套校准（`CSS_V7` + `_signs7` + `_gates6` 行表改写）：
  - 章题：`body[data-shufa="daliuren"] h2 .h2-t` 24pt → 16.6pt / 700 / 1.42（长章题如「分歧 乙 …」不再压版）。
  - 题首统一：v6 各类题首改白底 + 0.5pt 发丝线 + 6.6mm 细线方章（白底语义色线、不旋转、不填实）+ 10.8pt 墨色衬线题 + 6.2pt 副标；取消墨底反白题首、实心大色章与旋转。
  - 1.5 格局志重做为纸本档案条 `ljsg7`：课体引题（方点小签 + 13.4pt 衬线课体名 + 9.4pt 副名 + 虚线引注）+ 双栏档案条（27mm 标签列：方点 + 6.3pt 疏排条名 + 4.6mm 吉/凶/中细印；正文 8.8pt + 注 7.4pt）+ 类神整行青玉带；奇数条自动拉满整行。
  - 2.2 宗门谱余门录重做为四列规整行表 `ljgt7`：表头（序/门目/成课条件/依据，6.2pt 疏排 + 墨顶线）+ 行表（`9mm 31mm .9fr 1.25fr`，6.6pt 等宽序号 + 8.6pt 衬线门名 + 7.6pt 条件 + 7.6pt 依据，行间发丝线，偶数行淡纸）；成课牌课名 16pt → 12.4pt、印 6.8mm。
  - 3.x 传案牍书脊改瓷白：`#FCFAF5` 底 + 2.2pt 语义色左缘（初 `--fox-deep` / 中 `--ochre` / 末 `--jade-deep`）+ 白底细线方印 + 竖排天将；传支题头 24pt → 13.6pt，水印 86pt → 72pt；取消三色饱和渐变。
  - ⑧ 刻漏谱题首改白底墨字（取消墨底反白）；汉字序/菱形节点/荧光重点/朱止带保持。
  - 确定性三鉴镜台、批注笺、订正牍、并议牌：字号与印章同步克减（三数计 14.6pt、镜印 7.4mm 细线、批注题 9.8pt / 正文 8.6pt、订章 5.8mm、并议甲乙章白底细线、并议题 11pt）。
- 契约/文档：`components.json` 更新 daliuren 组件部件表与说明（含 ljsg7 / ljgt7 部件）；`blueprints/daliuren.json` goldNotes 追记 v7；`docs/报告视觉设计规范.md` / `.html` 升 v1.27（新增 v7 校准小节）；`docs/报告设计升级总方案.md` 补记；`examples/html/04_大六壬.html` 重出。

### 验证
- 三份真实案例（`lr_生意成交 / lr_感情心意 / lr_出行顺利`）经 `cast.py liuren --report-from` 正式交付门重出通过；浏览器实测：章题 22.13px（16.6pt）、格局志课体名 17.87px（13.4pt）、传案牍传支 18.13px（13.6pt）；书脊三段瓷白底 + 2.93px 细缘（狐橙/赭/青玉）；刻漏谱题首白底墨字；全部组件零溢出零裁切，格局志奇数条自动拉满整行。
- `render_coverage_test.py`（v7 断言：`ljgt7` 四列行表、`ljsg7` 纸本档案条）全绿；`report_regression`、`design_system_test`、`architecture_test`、`doc_path_test`、`validate_design_system`（组件 500）全绿；`design_snapshot_test` 仅更新大六壬基线。

## [1.6.22] - 2026-12-17

### 变更 · 大六壬 v6 典藏重设计（经折典藏 · 朱印批注）
- 针对用户复核反馈「v5 设计不喜欢、要更高级更有设计感」，对 8 类组件在 `atlas_ext/daliuren.py` 追加 `CSS_V6` + `_cert6/_timing6/_chuan6/_gates6/_signs6/_notes6/_correct6/_debate6`（以 `data-ljv="6"` 覆盖 v5 输出，保留根类）：
  - ⑦ 确定性标注 → **三鉴镜台**（鉴印题首 + 三数计 + 三色比脉带 + 确定/不确定/矛盾分栏：确/疑/悖 方印、汉字序号、朱线案注）。
  - ⑧ 应期观察 → **刻漏谱**（墨底题首 + 竖轴菱形节点 + 汉字序号 + 46mm 量级列 + 重点荧光下划 + 末行「不给」朱止带）。
  - 3.x 三传详案 → **传案牍**（21mm 渐变书脊 + 86pt 支字水印 + 题头标签 + 27mm 标签列汉字条序 + 结论朱批行）。
  - 2.2 课体逐门判定 → **宗门谱**（成立者立「成课牌」，不成立者入「余门录」两栏密排账册，废除数十连卡）。
  - 1.5 课体神煞 → **匾额格局志**（课印题首 + 22pt 课体大字匾 + 23mm 竖签条列 + 吉/凶/中 方印 + 类神青玉带）。
  - `lj-notes` → **批注笺**（汉字序号竖栏 + 竖排朱线「批」签 + 斑马笺纸 + 批字水印）。
  - 分歧 B `lj-correct` → **订正牍**（订印题首 + 原/校/定 三记章 + 原值朱红左条 / 判定青玉实印）。
  - 分歧 甲/丙 `at-options`、`at-dossiers` → **并议牌** `lj-debate`（甲/乙/丙 立牌 + 并列/取/不取 朱印按裁决语自动判定 + 字段行 + 本报告取谁底带；双说中缝虚线叠朱砂「对」印）。
- 契约/文档：`components.json` 注册 `daliuren-debate`（499 → 500）并更新 7 项组件部件表/notes；`blueprints/daliuren.json` dedicatedComponents 22 项；`docs/报告视觉设计规范.md` / `.html` 升 v1.26（新增 v6 图鉴）；`docs/报告设计升级总方案.md` 文末补记；`examples/html/04_大六壬.html` 重出。

### 验证
- 三份真实案例（`lr_生意成交 / lr_感情心意 / lr_出行顺利`）经 `cast.py liuren --report-from` 正式交付门重出通过（`fcfv --strict` 12 项全 ✓ + 骨架对拍 0 漏行 + 形制门 + 设计系统/Art 审计）；DOM 几何实测零溢出、零裁切、无空格残留。
- `render_coverage_test.py`（大六壬 v6 断言 7 条）全绿；`report_regression.py`、`design_system_test.py`、`architecture_test.py`、`doc_path_test.py`、`validate_design_system.py` 全绿；`design_snapshot_test.py` 仅更新大六壬基线。

## [1.6.21] - 2026-12-17

### 变更 · 大六壬 v5 视觉重做（7 处模板化组件改为专属图鉴）
- 1.1 课盘 `lj-pan`：框内重建 `lj-board`（左 2×2 四课棋盘〔上神/下神·五行签·天将签·生克行〕× 右三传链〔初/中/末节点 + 天将/六亲/长生/空亡签〕+ 脚注条收课体/日马/三传复核/图例），替代原 `ch-panel` 字符行。
- 1.2 天地盘 `lj-plate-wrap`：重建 `lj-ring` 4×4 十二宫环盘（巳午未申/辰·酉/卯·戌/寅丑子亥）+ 中宫题要（月将加占时 · 日支/干寄宫 · 图例条）。
- 1.2 附表 `at-dossiers` → `lj-lookup` 地盘查对带（12 格：地盘支 / 天盘支 / 天将）。
- 3.x 三传逐传详案 `lj-chuan-detail`：左竖签栏（初/中/末 方印 + 竖排天将）+ 右全宽分行账册（01–05 序号 + 条名 + 条文），消除 2 列 5 行末格空白。
- ⑦ 确定性标注 `at-cert` → `lj-cert` 三鉴谱：按 ✅/⚠️/❌ 自动分入 确定（青玉）/ 不确定（赭）/ 矛盾（朱砂），顶配比尺 + 分列卷签卡（确/疑/悖 方印 + 组名 + 项数），替代全员灰签「标注」。
- 1.5 课体神煞 `lj-signs` → 格局志：课体导语 + 弹性卡格（flex，奇数项自动拉满整行），卡头带吉/凶/中印，类神卡整行青玉左条。
- 8.2 应期观察 `lj-timing` → 应期轨：竖轴节点账册（9mm 轴线 + 46mm 量级列 + 说明列），末行「不给的东西」暖纸底 + 朱砂左条 + 「不给」朱止签。
- 修复：`report_atlas._daliuren` 1.2 天地盘改按行名解析（兼容 4 行「层/天盘/地盘/天将」与 3 行「地盘/天盘/天将」两套写法），不再因行序不同把地盘/天将串位。
- 注册/文档：`design-system/registry/components.json` 新增 4 项（`daliuren-board` / `daliuren-ring` / `daliuren-lookup` / `daliuren-cert`，注册表 495 → 499）并更新 5 项既有条目部件表；`blueprints/daliuren.json` dedicatedComponents 增至 21 项；`docs/报告视觉设计规范.md` 升 v1.25（新增 §7.5.4「大六壬 v5 视觉重做组件」+ v1.25 修订行）。

### 验证
- 3 份真实案例（`workplace/drafts/lr_生意成交 / lr_感情心意 / lr_出行顺利`）与样例底稿 `examples/厚解读/04_大六壬_厚解读.md` 均经正式链路重渲染通过正式交付门（`fcfv --strict` + 形制门 + 设计系统/Art 审计）。
- `design_system_test.py`、`render_coverage_test.py`、`report_regression.py`、`doc_path_test.py`、`design_system/tools/validate_design_system.py` 全绿；`design_snapshot_test.py` 经人工确认仅更新大六壬基线。

## [1.6.20] - 2026-12-17

### 变更 · 小六壬四份真实案例归档 + 设计文档同步
- 报告归档（文件内容未改，workspace 原件保留）：`workplace/report/xlr_爻狐_验收_报告.html` → `examples/html/03_小六壬01_爻狐验收.html`；`xlr_爻狐_推广_报告.html` → `03_小六壬02_爻狐推广.html`；`xlr_爻狐_交付_报告.html` → `03_小六壬03_爻狐交付.html`；`xlr_爻狐_打磨_报告.html` → `03_小六壬04_爻狐打磨.html`。
- 底稿归档：`examples/厚解读_variants/` 新增 `03_小六壬_爻狐验收_厚解读.md`、`03_小六壬_爻狐推广_厚解读.md`、`03_小六壬_爻狐交付_厚解读.md`、`03_小六壬_爻狐打磨_厚解读.md`（对应 `workplace/drafts/xlr_*`）。
- 文档同步：`docs/报告设计升级总方案.md` 解冻补记为 v1.10（进度表第 9 行更新为小六壬专项迭代至 v1.6.20 + 四份样例归档，文末新增「七、小六壬专项迭代与样例归档（v1.6.13–v1.6.20）」）；`docs/报告视觉设计规范.md` 升 v1.24（样例清单与 v1.24 修订）；`docs/报告视觉设计规范.html` 升 v1.24（KPI / 6.21 合议·裁断谱 / 6.22 异文校勘谱 / 原 6.21 顺延 6.23 / 样例产出段 / 时间线 / 落款）；`design-system/blueprints/xiaoliuren.json` `samples` 增至 5 份、goldNotes 追记归档记录。

### 验证
- 归档文件与原文件 SHA256 逐份一致；四份案例均为 `cast.py xiaoliuren --report-from` 正式交付门产出。
- `design_system_test.py`、`render_coverage_test.py`、`report_regression.py`、`doc_path_test.py`、`architecture_test.py`、`design_snapshot_test.py` 全绿。

## [1.6.19] - 2026-12-17

### 变更 · 小六壬档案条目「异文对撞谱」重设计为「异文校勘谱 · 对校条陈」
- 版式重做（`_ds_card` clash 分支 + `.xl-ds-clash` CSS）：取消每则独立方框卡片墙，改为一册连续校勘谱——左 15mm 连续序号竖栏（15pt 等宽狐橙序号 + 短横 + 竖排「异文」小签）；右主栏依次为题条（11.8pt 衬线分歧点 + 底线）→ 开放双栏对校（赭石节点「一说」｜朱砂「对」章 + 虚线中缝｜黛蓝节点「另一说」，透明无框无底色，8.7pt 两端对齐衬线）→ 暖纸裁断条（狐橙左缘 2.4pt + 实心「取」印 + 17mm `本报告取谁` 标签列 + 8.9pt 证词）。
- 不取态裁断条转灰纸、灰缘、灰印「不取」；`xl-ds-chain` 链点检与 `xl-ds-adjud` 裁决牌保持原字段牙版样式不变。
- 窄屏（≤760px）序号栏改横排、双栏改上下堆叠（中缝转横虚线）、裁断标签列折上下两行；内容不删不裁。
- 同步更新 `tests/render_coverage_test.py` 断言（异文校勘谱 / 链点检 / 裁决牌）、`design-system/blueprints/xiaoliuren.json` goldNotes、`docs/报告视觉设计规范.md`（v1.23，新增 §7.5.18）。

### 验证
- 4 份小六壬案例（`xlr_爻狐_验收/推广/交付/打磨`）经 `cast.py xiaoliuren --report-from` 正式交付门重渲染通过；`examples/html/03_小六壬.html` 同步重出。
- `render_coverage_test.py`、`design_snapshot_test.py`（仅更新小六壬基线）、`report_regression.py`、`doc_path_test.py`、`design_system_test.py`、`architecture_test.py` 全绿。

## [1.6.18] - 2026-12-17

### 变更 · 小六壬分歧并列重设计为「合议 · 裁断谱」（三段横版图鉴）
- 版式重做（`xl-diverge` / `_dv_card`）：放弃纵向堆叠方框，改为三段横版权威谱——**左 44mm 浅纸题签**（`分歧 01` 狐橙小签 + 15.5pt 等宽编号 + 11.6pt 衬线大題 + 取／不取方印）→ **中分叉括线说栏**（每条说一行：左右 `.xl-dv-wire` 分叉括线汇成括弧 + 15.5mm 小色方节点签 + 8.9pt 两端对齐衬线正文，1/2/3+ 说自适应）→ **右 54mm 暖纸裁断牌**（朱砂左缘 2.4pt + 实心「判」印／灰印「存」+ `本报告取谁` + `裁断` 小签 + 9pt 裁决正文），中轴菱形汇流收束。
- 不取态整条转灰：题签灰纸、序号与题转灰、方印转灰线「不取」、括线与节点转灰、裁断牌转纸白灰缘、印章改灰底「存」、菱形转灰。
- 窄屏（≤760px）三段改上下堆叠：题签横排置顶、说栏隐去括线并改单列、裁断牌左缘改顶缘；内容不删不裁。
- 同步更新 `tests/render_coverage_test.py` 断言（合议·裁断谱）、`design-system/registry/components.json`（`xiaoliuren-diverge` 部件表）、`design-system/blueprints/xiaoliuren.json` goldNotes、`docs/报告视觉设计规范.md`（v1.22，新增 §7.5.17）。

### 验证
- 4 份小六壬案例（`xlr_爻狐_验收/推广/交付/打磨`）经 `cast.py xiaoliuren --report-from` 正式交付门重渲染通过；`examples/html/03_小六壬.html` 同步重出。
- `render_coverage_test.py`、`design_snapshot_test.py`（仅更新小六壬基线）、`report_regression.py`、`doc_path_test.py`、`design_system_test.py`、`architecture_test.py` 全绿。

## [1.6.17] - 2026-12-17

### 变更 · 小六壬分歧并列改用金标同款「分歧天平图」（对齐 07_紫微 / 06_八字 art-diverge）
- 版式重做（`xl-diverge` / `_dv_card`）：删掉上一版竖排题签 + 方框说栏，改为四段式开放版式——**题条**（`分歧 01` 狐橙小签 + 12.8pt 衬线大題 + 朱砂双线「取」印／灰线「不取」印）→ **甲/乙/丙立牌**（纸白细框 + 2px 语义顶线〔青玉／朱砂／赭金／黛蓝〕+ 7.4mm 方角字签 + 10.8pt 衬线题头 + 8.7pt 两端对齐正文，按说数自动 1/2/3 列）→ **汇流轴**（细竖线 + 朱砂菱形）→ **裁决牌**（`#FAF8F2` 暖纸 + 左 27mm 实心朱印「取」+ 取谁 / 裁断 + 右 9.2pt 裁决正文）。
- 不取态整条弱化：立牌转纸底灰线、字签与题头转灰、汇流菱形转灰线、裁决牌改灰印「存」+ 灰题头。
- 单说档（6.7 单条）用 `cols-1` 通栏立牌，两说/三说自动 `cols-2`/`cols-3`；窄屏立牌 1 列、裁决牌上下堆叠。
- 更新 `tests/render_coverage_test.py` 断言为「金标天平图（甲乙立牌 + 汇流轴 + 朱印裁决牌）」；同步 `docs/报告视觉设计规范.md` §7.5.16 与蓝图 goldNotes。

### 验证
- 4 份小六壬案例（`xlr_爻狐_验收/推广/交付/打磨`）经 `cast.py xiaoliuren --report-from` 正式交付门重渲染通过；`examples/html/03_小六壬.html` 同步重出。
- `render_coverage_test.py`、`design_snapshot_test.py`（仅更新小六壬基线）、`report_regression.py`、`doc_path_test.py`、`design_system_test.py`、`architecture_test.py` 全绿。

## [1.6.16] - 2026-12-17

### 变更 · 小六壬「分歧并列」再升级为裁决台（竖排题签 + 并置说栏 + 判词条）
- 版式重构（`xl-diverge` / `_dv_card`）：每条分歧改为左竖排题签 + 右裁决台两段式——题签列（21mm 浅纸底：`分歧` 小签 + 17pt 等宽编号 + 双线狐橙「取」印／灰线「不取」印）；右栏依次为题（12.6pt 衬线 + 底线）、并置说栏、判词条（狐橙左条 + 实心「判」印 + `本报告取谁`）。
- 并置说栏按条数自动分形：两字段 → `xl-dv-lanes.two`「一说（赭石顶线）｜虚线轴 + 朱砂「对」章｜另一说（蓝顶线）」；三字段 → `three` 三栏并排（赭石／蓝／青玉顶线）；单字段 → `solo` 通栏；不取态整条转灰纸灰线（不取印转灰线描边、「对」章转灰）。
- 配色只落顶线、标签与印章；说栏纸底 `#FCFBF8`、判词条暖纸 `#FDF8F4`，不铺整块重色；窄屏改上下堆叠（题签横排、对章转横虚线）。
- 更新 `tests/render_coverage_test.py` 小六壬断言（分歧并列改裁决台 + 取舍理由判取校权衡谱）；同步 `docs/报告视觉设计规范.md` §7.5.15、`design-system/blueprints/xiaoliuren.json`。

### 验证
- 4 份小六壬案例（`xlr_爻狐_验收/推广/交付/打磨`）经 `cast.py xiaoliuren --report-from` 正式交付门重渲染通过；`examples/html/03_小六壬.html` 同步重出。
- `render_coverage_test.py`、`design_snapshot_test.py`（仅更新小六壬基线）、`report_regression.py`、`doc_path_test.py`、`design_system_test.py`、`architecture_test.py` 全绿。

## [1.6.15] - 2026-12-17

### 修复 · 紫微命盘中央「五行局」重复牌位与宫格字符解析
- `report_pans.pan_ziwei`：将字符画中被横划线拆成多带的中宫（五行局带 / 四化带）合并为一个中宫牌位，不再渲染第二个空「五行局 —」div。
- `report_pans._zw_center`：四化格支持从中宫行与盘脚注两种写法解析（`禄太阳 权武曲` 与 `四化：禄[巨门] 权[太阳]…`），中宫牌位恢复显示四化小格；五行局统一为金标写法（`木3局（局数3）`→`木三局`）。
- `report_pans._zw_cell`：兼容骨架字符画的「巳迁移宫」「亥命宫◎●」写法——剥掉宫名尾字「宫」与命身标记，不再把「宫」「◎●」误当成星曜；命宫加金底、身宫标「身」与金标一致。
- 紫微命例 `ziwei_男命_20011118` 的 1.1 盘图按金标样式升级为含主星亮度／辅星／大限／身宫标记的 4×4 字符画（宽 61 ≤64）。

### 验证
- 紫微命例 `ziwei_男命_20011118` 经 `cast.py zhiwei --report-from` 正式交付门重渲染通过（`fcfv --strict` + 骨架对拍 + 形制门 + 设计系统契约）。
- `render_coverage_test.py`、`report_regression.py`、`doc_path_test.py` 回归通过。

## [1.6.14] - 2026-12-17

### 变更 · 小六壬「表 → 图」信息图化再升级（纸本图谱，底层 DOM 与样式同步）
- 盘图路径条（`w6-route`）：由单行文字改为三枚落点节点签（月宫/日宫/时宫 + 宫名，末签=时宫狐橙顶线高亮），前挂「本盘路径」小签；盘脚注标签改描边小签、`→` 染狐橙；「符号」行拆为「○ 起点 / ● 月宫 / ▲ 日宫 / ★ 时宫 · 最终」图例签，其余说明降为浅色尾注。
- 盘图读法（`xl-legend`）：由三行文字表改为「图谱 + 三注」——上方六宫环谱（六枚五行色宫签串成环，落点宫带 ●▲★ 标记，尾部「↺ 回大安」）与读图符号签条；下方 3 枚双线方章注（读 / 符 / 要）三栏并排。
- 三步掐指（`xl-steps`）：重排为「三步路径谱」——圆形节点头 + 角色签（因 / 过程 / 果·最终断）、超大衬线落宫牌（五行底色 + 左侧色条）、起宫/数位两格牙版、以及把落宫算式拆成「数步链」落宫小签（末签实心高亮）。
- 缺项与口径（`xl-gaps`）：新增「本盘未落」图谱条（自动从盘面取未中三宫，五行虚线宫签并置 + 朱砂 `≠` 划掉「没有」）；正文行加极淡「辨／界」水印，并隐藏 `.p-label` 左上小方块。
- 取舍理由（`xl-reasons`）：由三行账册改为「判 · 取 · 校 三判权衡谱」——首行判据通栏（左 58mm 方章题签 + 右正文），其余两行并排为半幅卡（顶部语义色线 + 双线方章 + 题 + 正文），奇数末项自动通栏。
- 档案条目（`at-dossiers`）：表全部转图，按字段自动分形——一说/另一说 → 「异文对撞谱」（一说｜朱砂「对」章｜另一说 双翼对置 + 底部取谁印条）；各判什么/依据 → 「裁决牌」三列；九节五步链 → 「链点检」（实心序号方印 + 2×2 字段牙版 + 一句话收束条，奇数末条 4 列铺满）。
- 确定性标注（`at-cert`）：题头下新增三色判定配比尺（`.xl-cert-scale`），比例随三鉴计数自动计算。
- 同步更新 `docs/报告视觉设计规范.md` §7.5.14、`design-system/blueprints/xiaoliuren.json`、`tests/render_coverage_test.py` 小六壬断言；`examples/html/03_小六壬.html` 同步以新产线重出。

### 验证
- 4 份小六壬案例（`xlr_爻狐_验收/推广/交付/打磨`）经 `cast.py xiaoliuren --report-from` 正式交付门重渲染通过（`fcfv --strict` + 骨架对拍 + 形制门 + 设计系统契约）。
- `render_coverage_test.py`、`design_snapshot_test.py`（仅更新小六壬基线）、`report_regression.py`、`doc_path_test.py`、`design_system_test.py`、`architecture_test.py` 全绿。

## [1.6.13] - 2026-12-17

### 变更 · 小六壬专属图鉴回炉重设计（纸本编辑版式，底层样式与 DOM 同步改）
- 盘脚注（`pan-foot`）：重排为「图注账册」——去掉与上方路径条重复的落点行，以及通用盘脚注遗留的左上小方块伪元素（`span::before`）；首行「三步」公式整行浅纸底，其余注脚两列左签右文发丝线账册，奇数末项跨整行不空格。
- 分歧并列（`xl-diverge`，6.1 / 6.3 / 6.7）：由窄卡渐变阵列改为「分行账册」——每条分歧左题签列（`分歧 01` 序号 + 12pt 衬线题 + 取／不取方章，纸底分隔线）、右对照列（各说 16mm 左签右文 + 虚线行）；「本报告取谁」改为暖纸底左条结论行；不取态用灰签与灰线，不再整卡铺色。
- 取舍理由（`xl-reasons`）：去掉左上编号/方块与三栏栅格，改为 44mm 左题签（浅纸底、竖分隔线）+ 右正文账册行。
- 缺项与口径（`xl-gaps`）：去掉整块渐变底与实心竖块，改为左缘 2.2pt 语义色条 + 朱砂／赭石双线方章「辨／界」（纸白底、微斜手盖感）；修复导语内联加粗被误设为块级标题导致行行折断的问题，标题仅作用于首枚加粗。
- 确定性标注（`at-cert.xl-cert`）：重做为「三鉴谱 · 典藏证书版」——朱印「鉴」题头 + 三类计数；确定／不确定／矛盾三鉴横展，每鉴左立竖排双线方章与计数、右列逐条证词（序号 + 题 + 状态签 + 证词 + 左条判据）；极淡 44pt 水印「定／疑／辨」；不铺整块色底。
- 档案条目（`at-dossiers` / `at-dossier`，3.10 点检与 6.7 异文）：改为「双栏条目账册」——细线牙版外框、条目内左签右文（18mm 标签列 + 正文），去掉隔行底色与顶部分色粗条，奇数末条跨整行。
- 盘面影响标签（`xl-iw-tag`）：补齐 `--blue` / `--blue-soft` 令牌（此前未定义导致刻度级无色可用）；六档标签改为实心语义方签（决定=狐橙、修正=青玉、刻度=蓝、取象=赭、无影响=灰纸、不适用=白底细线）。
- 同步更新 `docs/报告视觉设计规范.md` §7.5.13 与 `design-system/blueprints/xiaoliuren.json` 的 goldNotes；`render_coverage_test.py` 新增小六壬版式守护断言。

### 验证
- 4 份小六壬案例（`xlr_爻狐_验收/推广/交付/打磨`）全部改为经 `cast.py xiaoliuren --report-from` 正式交付门重渲染（`fcfv --strict` + 骨架对拍 + 形制门 + 设计系统契约），旧渲染口径统一替换。
- `render_coverage_test.py`、`design_snapshot_test.py`（更新小六壬基线）、`report_regression.py`、`doc_path_test.py`、`design_system_test.py` 全绿。

## [1.6.12] - 2026-12-17

### 变更 · 小六壬专属图鉴视觉升级（确定性标注 / 三步掐指 / 分歧与档案卡 / 标签配色）
- 确定性标注（`at-cert`）：修复三态判定解析（此前所有条目均落 `pending` + 「标注」签），改为「确定／不确定／矛盾」三栏判据板（顶部占比条 + 三栏题头 + 计数 + 分色卡片 + 备注批注线）。
- 三步掐指（`xl-steps`）：改为三拍掐指路径图——按落宫五行着色顶条与水印序号、大号术色落宫名、步骤角色签（因／过程／果·最终断）、列间箭头与浅色算式块。
- 分歧并列（`xl-diverge`）：升级为裁决卡阵列（编号眉题、底色渐变、朱橙「取」印、分栏字段与底部批注条）；并新增兜底：6.1/6.3/6.7 中长单元格表落成的 `at-mosaic` 自动转回 `xl-diverge` 裁决卡。
- 档案条目（`at-dossiers` / `at-dossier`，用于 3.10 点检与 6.7 异文并列）：改为双栏索引卡阵（编号题头、五行/吉凶侧标、字段发丝线分栏、末行跨列）。
- 取舍理由（`xl-reasons`）：改为编号权衡条目（`01/02…` 序号列 + 术色题签 + 正文三栏栅格）。
- 缺项与口径（`xl-gaps`）：改为批注签条式（朱砂「辨」/赭石「界」竖排签 + 分色渐变底）。
- 盘面影响标签（`xl-iw-tag`）：按六档程度补语义配色（决定／修正／刻度／取象／无影响／不适用）。
- 统一题头 `.xl-cap` 与 `.xl-lg-k`、`.at-dossier header b` 等移除左上小方块，改为左竖线题签；小节题眉（`h3-plate`）改用衬线术色编号；`盘眼` 小方块移除。

### 修复 · 小六壬渲染口径
- 盘眼「落宫」误取三步掐指表首行（月宫）的问题：`report_adapter._ESSENCE_SPECS["小六壬"]` 落宫匹配改为「最终落宫」优先。
- 趋吉/避凶行动盘副标题由写死的样板文字（小吉/留连）改为按本盘时宫/日宫动态生成（对应口诀句 / 风险点）。

### 验证
- 4 份小六壬案例（`xlr_爻狐_验收/推广/交付/打磨`）全部经 `cast.py xiaoliuren --report-from` 正式交付门重渲染通过（`fcfv --strict` + 骨架对拍 + 形制门 + 设计系统契约）。
- `render_coverage_test.py`、`report_regression.py`、`doc_path_test.py`、`design_system_test.py` 全绿。

## [1.6.11] - 2026-12-17

### 变更 · 厚解读_variants 归档底稿统一加术法编号前缀
- 按用户口径，将 `examples/厚解读_variants/` 新增底稿统一为「术法编号_术法名_主题_厚解读.md」，与既有 `01_六爻_水山蹇样例_厚解读.md` / `06_八字_坤造样例_厚解读.md` 同规范：`ly_求财_应收货款_厚解读.md` → `01_六爻_求财应收货款_厚解读.md`；`ly_事业_晋升_厚解读.md` → `01_六爻_事业晋升_厚解读.md`；`ly_考学_资格考试_厚解读.md` → `01_六爻_考学资格考试_厚解读.md`；`mh_爻狐_验收_厚解读.md` → `02_梅花_爻狐验收_厚解读.md`；`mh_爻狐_推广_厚解读.md` → `02_梅花_爻狐推广_厚解读.md`；`mh_爻狐_交付_厚解读.md` → `02_梅花_爻狐交付_厚解读.md`（文件内容未改）。
- 同步更新 `design-system/blueprints/meihua.json`（`goldNotes`）与 `docs/报告设计升级总方案.md`（进度表第 6 行、梅花验收完成记录）中的底稿路径；版本升至 1.6.11（五处版本点 + `CLAUDE.md` 同步）。

## [1.6.10] - 2026-12-17

### 变更 · 梅花三份金标 HTML 统一加 `02_梅花` 前缀
- 按用户口径，三份梅花金标重命名以便后续作为金标案例按术法前缀检索与复用：`examples/html/mh_爻狐_验收_报告.html` → `02_梅花01_爻狐验收.html`；`mh_爻狐_推广_报告.html` → `02_梅花02_爻狐推广.html`；`mh_爻狐_交付_报告.html` → `02_梅花03_爻狐交付.html`（文件内容未改）。
- 同步更新 `design-system/blueprints/meihua.json`（`golds` / `samples` / `goldNotes`）与 `docs/报告设计升级总方案.md`（进度表第 6 行、梅花验收完成记录）中的金标路径；版本升至 1.6.10（五处版本点 + `CLAUDE.md` 同步）。

## [1.6.9] - 2026-12-17

### 新增 · 梅花验收完成，三份真实卦例金标入库并冻结蓝图
- 用户验收通过三份梅花报告，入库 `examples/html/` 作为梅花以后产出的金标：`mh_爻狐_验收_报告.html`（2026-12-17 13:05 未时 · 离为火→泽风大过→天火同人 · 动 5 · 体用比和 · 68/100 中平 · 求谋占）、`mh_爻狐_推广_报告.html`（17:00 酉时 · 火风鼎→泽天夬→火天大有 · 动 1 · 用生体 · 68/100 中平 · 求名占）、`mh_爻狐_交付_报告.html`（11:00 午时 · 火泽睽→水火既济→山泽损 · 动 4 · 用克体 · 38/100 下平 · 人事占）；覆盖比和／用生体／用克体三类体用格局。
- 底稿归档：`examples/厚解读_variants/` 新增 `mh_爻狐_验收_厚解读.md`、`mh_爻狐_推广_厚解读.md`、`mh_爻狐_交付_厚解读.md`，同时归档三份六爻真实案例底稿 `ly_求财_应收货款_厚解读.md`、`ly_事业_晋升_厚解读.md`、`ly_考学_资格考试_厚解读.md`。
- 蓝图冻结：`design-system/blueprints/meihua.json` → `status=frozen`、`golds` 写入三份金标、`samples` 覆盖 4 份（含 `02_梅花.html` 初版样例，保留为非金标）、`goldNotes` 记录本次验收冻结。
- 文档与版本：`docs/报告设计升级总方案.md` 升 v1.9（进度表第 6 行改为「已冻结」、追加「梅花验收完成与冻结」记录）；`CLAUDE.md` 版本号同步；版本升至 1.6.9（`pyproject.toml` / `CITATION.cff` / `爻狐涂知/VERSION` / `mcp_server.py` / `api_server.py` 同步）。
- 验收：三份金标均经 `cast.py --report-from` 正式 gate（`fcfv --strict` + 骨架对拍 0 漏行 + 形制门 + 设计系统契约）产出，18 项 `mh-*` 专属组件与 28 项必需组件齐全、`art-fallback=0`；`validate_design_system.py`（冻结蓝图金标校验）、`design_system_test.py`、`render_coverage_test.py`、`report_regression.py`、`pan_manifest_test.py`、`design_snapshot_test.py`、`doc_path_test.py` 全绿。

## [1.6.8] - 2026-12-17

### 修复 · 梅花骨架盘图改为可结构化解析的五卦方框图
- `scripts/libs/util/pan_manifest.py::_art_meihua`：旧版输出三列无框字符画，无法被 `report_adapter._art_block` 解析为 `kind=gua` 五卦卡，照抄骨架的底稿会被形制门判「缺失蓝图必需组件 pan-card / meihua-pan」；改为带边框的五列方框图（本卦／互卦／变卦／错卦／综卦，卦名 + 上卦 + 下卦），尾注复卦上下、体用位置、体用关系、卦气、动爻、读法与符号；总宽 56 列（≤64）。
- 新盘图可直出 `report_pans.pan_gua5`（figure.pan-card.meihua-pan），骨架与厚解读样板的五卦图同构。

### 变更 · 骨架对拍并入正式交付 gate（强制）
- `scripts/libs/util/report_adapter.py`：`_gate_content` 调 `fcfv_test --strict` 时自动定位并传入 `--manifest <骨架>`，漏行即拒绝出报告；新增 `_resolve_skeleton`（优先显式指定，其次在 `workplace/manifest/` 按底稿同名／去 `_厚解读` 等同前缀定位，同前缀多份取最新）；找不到骨架或骨架术法与底稿不一致时同样拒绝，不再静默跳过对拍。
- `scripts/cast.py`：`--report-from` 新增可选 `--skeleton <骨架.md>` 显式指定对拍骨架；`emit_from_source` 透传 `skeleton`。
- `tests/fcfv_test.py`：`_same_field` 增加 `FIELD_SYNONYMS` 同义组（体用关系↔体用生克、三要十应↔外应、引擎吉凶↔吉凶评分、旺相休囚死↔卦气旺衰），避免骨架字段组与成稿样板叫法不同被误报漏行。
- `tests/pan_manifest_test.py`：新增梅花骨架盘图结构化解析（5 卦卡）断言、`02_梅花_厚解读.md` ↔ 骨架对拍 0 漏行断言、无骨架时门禁明确拒绝断言。
- 文档与版本：`SKILL.md` / `SKILL.en.md` 同步「骨架对拍并入正式 gate + `--skeleton`」；版本升至 1.6.8（`pyproject.toml` / `CITATION.cff` / `爻狐涂知/VERSION` / `mcp_server.py` / `api_server.py` 同步）。
- 回归：三份自测梅花报告（验收／推广／交付）重新生成骨架并经 `cast.py --report-from` 重出，骨架对拍 0 漏行、`fcfv --strict` 与形制门全过。

## [1.6.7] - 2026-12-17

### 修复 · 六爻「旺衰七查图谱」自适应任意卡片数量（不再锁定 6 张）
- 用户反馈：`ly-strength` 原先只按 6 张卡（2 列 × 3 行）设计，实际盘面会出现 4/5/7/8 张（如 5 张的用神/原神/忌神/仇神/世爻盘）——旧规则把末卡无条件 `grid-column:1/-1` 拉满整行，导致卡内文本挤在左半、右侧大片留白，且分隔/收边线错乱。
- `scripts/libs/util/atlas_ext/liuyao.py`：重写 `CSS_V2` 中 1.4 节并改 `_blank_fixes` 为按实数打 parity 类——偶数（2/4/6/8…）加 `ly-str-even` 两列成对收尾、末行两卡去底线；奇数（3/5/7…）加 `ly-str-odd`，末卡整行升级为「压轴横卡」：内部 3 列七查格横排（6 行正好 3×2）、暖纸渐变底 `#FFFEFC→#FBF8F2` + 左缘 2.2pt 狐橙条，补齐整行宽度不再留半行空白；单卡加 `ly-str-single`（与横卡同构）；卡内七查行 `flex:1 1 auto` 等分伸展、综合色带 `margin-top:auto` 贴底，成对卡片底线/分隔线自然对齐；窄屏（≤760px）全部回落单列，横卡内七查格还原为「26mm 标签 + 值」双栏。
- `scripts/libs/util/report_atlas.py`：清理两处旧的冲突规则（v1/v6 区块中无条件末卡跨行、nth-child(2)/(4) 右线写法）改为 `nth-of-type(odd/even)` 一致发线，避免与 atlas_ext 新规则打架。
- 文档与版本：`docs/报告视觉设计规范.md` 升 v1.21（§7 六爻组件表 `ly-strength` 行补充「自适应任意张数」契约、金标/样例清单更新）；`docs/报告设计升级总方案.md` 升 v1.8 并**冻结**；版本升至 1.6.7（`pyproject.toml` / `CITATION.cff` / `爻狐涂知/VERSION` / `mcp_server.py` / `api_server.py` 同步）。
- 样例同步与案例入库：`examples/html/01_六爻.html`、`01_六爻02样例.html` 经 `cast.py --report-from` 按最新渲染重出；新增三份真实案例样例 `examples/html/01_六爻03_求财应收货款.html`、`01_六爻04_事业晋升.html`、`01_六爻05_考学资格考试.html`（求财 5 卡 / 事业 6 卡 / 考学 5 卡，覆盖伏神月破、世应俱空、忌神化原神等盘面；均 `fcfv --strict` 五率 100% 与形制门通过）；`design-system/blueprints/liuyao.json` 置 `status=frozen`，`golds` 写入双金标、`samples` 列 5 份。
- 回归：三份自测六爻报告经 `cast.py --report-from` 重出并过 `fcfv --strict` 与形制门；`design_system_test`、`render_coverage_test`（新增 2 条自适应断言）、`design_snapshot_test`、`validate_design_system` 全绿。

## [1.6.6] - 2026-12-17

### 新增 · 第六轮金口诀「四维交叉验证」再改版为九宫核验板
- 用户反馈 1.6.5 的编辑长表仍是「表」，要求有高级感与设计感的「图」。`scripts/libs/util/atlas_ext/jinkoujue.py` 重写第六轮 `CSS_V2` 与 `_r6_polish`（不改共享渲染器）：`jk-cross` 改为一块整框「九宫核验板」。
- 题签牌位 `.jk-xc-hero`：跨三行（`grid-column:1;grid-row:1/span 3`）、暖纸 `#FCFBF8`；朱砂实心方印「核」10mm（-2.4° + `.5pt` 印圈）+ 两行 13.8pt 衬线题「三径 / 核验谱」+ 5.8pt 副标；细线夹 4 行计数（9 项核验 / 5 确定·一致 / 2 冲突·分歧 / 2 不确定，13.4pt 等宽数字 + 状态方点）；「取径图例」三径狐橙线样（实线/虚线/点线 + 实圆/菱/空圆）。
- 右侧 3×3 九宫牌（`44mm repeat(3,minmax(0,1fr))`，共享 `.5pt` 发丝网格）：每牌 = 状态色实心方印序号（6.8mm 白字、-1.4°）+ 11.6pt 衬线题 + 7.8pt 衬线判词（1.5mm 方点 + 状态色字）+ 6.6pt 墨淡小注 + 三条狐橙径线托 8pt 衬线值（基线实线/虚线/点线，行首实圆/菱/空圆）；05 用爻居中格作暖纸底 + `inset 1pt` 狐橙亮框焦点；确定·一致=青玉、冲突·分歧=朱砂、不确定=赭石，径线统一狐橙避免与状态色混用；窄屏改单列、题签居首。
- `tests/render_coverage_test.py` 断言更新为「金口诀 四维交叉验证九宫核验板（题签 + 朱印 + 九牌）」：`> .jk-xc-hero`、`.jk-xc-seal`、3 枚 `.jk-xc-key`、9 张 `article.jk-xc`、`t-total b`=9、CSS `grid-template-columns:44mm repeat(3,minmax(0,1fr))`。
- `09_金口诀.html` 经 `cast.py --report-from`（`fcfv --strict` 交付门）重出；`design_system.audit_html` / `report_art.audit` 全绿、`css_clean` 死声明 0；结构快照仅金口诀 hash 变化并更新基线。
- 文档与版本：规范 md 升 v1.20（§7.5.12 重写为九宫核验板、规则 18 更新；html 6.20 / 规则 18 同步）、总方案升 v1.7、SOP 同步；版本升至 1.6.6。

## [1.6.5] - 2026-12-17

### 新增 · 第六轮金口诀「四维交叉验证」升级为编辑审计长表
- `scripts/libs/util/atlas_ext/jinkoujue.py` 追加第六轮 `CSS_V2` 与 `_r6_polish`（不改共享渲染器）：`jk-cross` 去掉 2×2 卡片墙、彩色描边签与彩色顶线，改为连续九行核验长表；`_r6_polish` 注入一次列头 `.jk-xc-colhead`（核验项 / 主路径 / 交叉验证 / 原文校验），避免九行重复小标。
- 长表版式：每行 `42mm 1fr`，左栏 = 状态色 `01–09` 等宽序 + 11.4pt 衬线题 + 8.6pt 衬线判词（1.8mm 状态方点，无描边签）+ 7pt 墨淡小注，右接 `.5pt` 竖栏线；右栏三列数据（1.08fr / 1.08fr / 0.72fr）8.9pt 衬线 600、行高 1.74，每栏左 `.5pt` 竖线对齐列头；行间 `.5pt` 发丝线、左缘 1.2mm 状态色细条（确定·一致=青玉 / 冲突·分歧=朱砂 / 不确定=赭石）；纸白底、不铺色块；≤860px 隐藏列头改单列并复现行内「主路径 / 交叉验证 / 原文校验」标签（18mm 标签 + 值双栏）。
- `tests/render_coverage_test.py` 新增「金口诀 四维交叉验证编辑长表（列头 + 九行长表）」断言：`.jk-cross .jk-xc-grid > .jk-xc-colhead`、9 行 `.jk-xc`、CSS `grid-template-columns:42mm minmax(0,1fr)`。
- `09_金口诀.html` 经 `cast.py --report-from`（`fcfv --strict` 交付门）重出；`design_system.audit_html` / `report_art.audit` 全绿、`css_clean` 死声明 0；结构快照仅金口诀 hash 变化并更新基线。
- 文档与版本：规范 md/html 升 v1.19（新增 §7.5.12 / 6.20，原 6.20 顺延 6.21、规则 18）、总方案升 v1.6、SOP 同步；版本升至 1.6.5。

## [1.6.4] - 2026-12-17

### 新增 · 第五轮金口诀「确定性标注」升级为典藏证书 · 三鉴录
- `scripts/libs/util/atlas_ext/jinkoujue.py` 追加第五轮 `CSS_V2` 与 `_r5_polish`（不改共享渲染器）：`at-cert` 加挂 `.jk-cert`，注入 `.jk-cap` 题头「确定性清单」（副标：可复算 · 流派释义 · 信号冲突 —— 三类逐条列明，不强行调和）与右侧朱砂「鉴」印；括号副题拆为 `jk-cert-sub` 小题（原文不改）。
- 推翻初版「浅色块三栏台账」的表单感，按四份金标纸本编辑气质重做为「典藏证书 · 三鉴录」：纸白为底、墨线框 + `.5pt` 线2 外框；三段纵向横展，每段 = 左缘 1.2mm 状态色细条 + 20mm 留白状态栏（竖排双线方章 `writing-mode:vertical-rl`、8.6×21mm、白纸底、1pt 状态色实框 + 外扩 1.2mm 的 .5pt 细框、-2.2° 手盖感）+ `29mm` 竖向分隔线 + 右栏 `01–03` 等宽序 + 12.6pt 衬线母题 + 8.8pt 括号小题 + `.5pt` 齐行长线与 16mm×1.4pt 状态短横 + 9.4pt 衬线证词（行高 1.95）/ 9pt 条款（4.2mm 朱砂实心「×」方章 + 点线分隔）+ 右缘 32pt 极淡状态水印（定 / 疑 / 辨，8%–10%）；确定=青玉、不确定=赭石、矛盾=朱砂；≤860px 改单列（横排方章 → 题 → 证词/条款）。
- `tests/render_coverage_test.py` 新增「金口诀 确定性清单（三段鉴别证书 + 题头 + 竖排方章）」断言：`.at-cert.jk-cert > .jk-cap`、三段 `.ac-item`、CSS `counter-increment:jkcert` 与 `writing-mode:vertical-rl`。
- `09_金口诀.html` 经标准产线 `cast.py --report-from`（`fcfv --strict` 交付门）重出；`design_system.audit_html` / `report_art.audit` 全绿、`css_clean` 死声明 0；结构快照仅金口诀 hash 变化并更新基线。
- 文档与版本：规范 md/html 升 v1.18（新增 §7.5.11 / 6.19，原 6.19 顺延 6.20、规则 17）、总方案升 v1.5、SOP 同步；版本升至 1.6.4。

## [1.6.3] - 2026-12-17

### 新增 · 第四轮重点图鉴编辑版式整改（太乙 / 投资占验 / 择日 / 金口诀）
- 太乙神数 `ty-cures` 改「病/药方章药方笺」：2×2 药方笺，病行朱砂浅底 + 实心朱章「病」、药行青玉浅底 + 实心青章「药」，中缝点线轴「↓ 药」，右上 01–04 等宽编号（CSS counter），`ty-cure-note` 右下小签；四笺等高。
- 投资占验七块图鉴一图一形：`tz-qa` 三问三答账册（32mm 左题 + 右答）；`tz-nodes` 竖向时间轴（15mm 轴 + 2.6mm 方节点 + 28mm 时间牌）；`tz-verify` 2×2 左标右值（23mm 标签栏，`none` 行内高亮）；`tz-risks` 五行风控台账（1.4mm 语义色条 + 46mm 名称/等级签）；`tz-says` 判语票（断语垂直居中 + 置信高/中/低分色 `tz-cf-high/mid/low`）；`tz-six` 七行账册（术/方向/负责档位/本盘实值）；`tz-windows` 五行时间窗（档期/方向标签/两术，当前行左 2.4mm 狐橙条）；`tz-reason` 保留推理轴并加粗节点与 1pt 轴。
- 择日：修复 `zr-cand-split` 用 grid 分列折断行内混排 `<b>` 的问题（改绝对定位左签右文）；`zr-cands` 改日期等宽大字 + 干支方章 + 左侧语义色条判词条；取消 `zr-src-grid` 末条跨行，15 位神煞 3×5 满铺且字段改 12mm 左签右值；`zr-schools/zr-clash` 四级层次（题名/状态方章/正文/出处虚线行）；`zr-traps/zr-timing/zr-window` 统一 12mm 编号栏与衬线正文；5.3 `zr-vcard` 对齐金标（4px 狐橙左条 + 米白卡头 + 23mm 左标签行版），置信度行按高/中/低分色并收左签 `zr-conf-k`；`at-cert` 改三栏证书版（状态签置顶 `column-reverse`，标题整行，条目方点分色）。
- 金口诀：`jk-cands` 2×2 应期候选改 18pt 主月大字 + 10mm 左签右值并移除历史内联样式；`jk-cross` 头部改网格插槽，状态签按 确定/冲突·分歧/不确定 三态分色（`jk-xc-ok/warn/unknown`），末条三维横排；`jk-yong` 用爻四位四列（标题不折、实心「用爻」狐章、23pt 阴阳大字、页脚仅 `>em`）；`at-cert` 同款证书版。
- 第四轮样式与 DOM 收口落在 `scripts/libs/util/atlas_ext/{taiyi,touzi,zeri,jinkoujue}.py`（`CSS_V2` 追加 + `_r4_polish`）；`tz-nodes::after` 方节点底改为 `var(--paper)` 令牌，避免误触白补丁门。

### 变更
- 四份样例经标准产线 `cast.py --report-from`（`fcfv --strict` 交付门）重出：`examples/html/13_太乙神数.html`、`12_投资占验.html`、`10_择日.html`、`09_金口诀.html`；`design_system.audit_html` / `report_art.audit` 全绿、`css_clean` 死声明 0。
- `tests/render_coverage_test.py` 更新并新增第四轮断言：七图鉴账册式规则在位、神煞末格不跨行 + 置信行分色签 + `at-cert` 状态签置顶、金口诀无内联样式 + 三态签 + 用爻狐章、太乙四枚实心方章 + counter 编号。
- `design-system/baselines/render_snapshots.json` 更新 4 术结构基线（其余 16 术不变）；`docs/报告视觉设计规范.md` / `.html` 升 v1.17（新增 §7.5.10 / 6.18，原 6.18 顺延 6.19、规则 16）；`docs/报告设计升级总方案.md` 升 v1.4、`docs/术法专属图鉴补齐SOP.md` 同步；版本升至 1.6.3。

### 修复
- 修复上次整改后仍存在的窄列折字、卡内大空白、状态层次弱、神煞末格空洞、5.3 置信度行不醒目、`at-cert` 标题回折、`jk-yong` 标题被用爻签挤折、`jk-cands` 内联样式残留等问题。

## [1.6.2] - 2026-12-17

### 新增 · 第三轮重点图鉴排版/设计整改（太乙 / 投资占验 / 择日 / 金口诀）
- 太乙神数 `ty-cures`（病→药 四组对治）：根容器改细线牙版（题头独占整行、4 组 2×2 铺满，修掉题头占格造成的错位空格）；病/药方章（朱砂/青玉）+ 中缝点线轴「↓ 药」；散落文本「/ 断法规则」收成小签 `ty-cure-note`。
- 投资占验：`tz-qa / tz-nodes / tz-verify / tz-risks / tz-says / tz-six / tz-windows` 统一细线牙版（题头整行 + 1px 线格 + 顶部 2pt 分色线）；修 3 处空格：`tz-six` 7 术改 12 栅格（4×3 + 3×4 两行铺满）、`tz-nodes` 5 节点 5 列等分（去掉末项跨行造成的空列）、`tz-windows` 5 档 5 列等分；新增「分段推理」推理轴（`.tz-reason`：左侧竖轴 + 方点 + 5 段判词卡，原文不动）。
- 择日：修根容器栅格病——`.zr-cands / .zr-clash / .zr-schools` 早年 2~3 列根栅格把内层网格挤进单列、右侧留大片空白，现根容器回 `block`；`zr-cands-grid` 改首推整行 + 其余 2×2；`zr-src-grid` 15 位改 3 列 × 5 行满铺；`at-cert` 三栏细线牙版 + 状态分色；5.3「结论 / 依据 / 置信度」判词卡 `zr-vcard`（狐橙判条 + 左侧标签栏 + 行分线，题头签「术语解读」→「结论」，置信度段 `zr-conf`）。
- 金口诀：`jk-cands` 应期四候选改 2×2 细线牙版并清理 `<b><b>` 嵌套；`jk-yong` 用爻取法题头独占整行 + 四位四列铺满；`jk-cross` 四维交叉验证题头整行 + 2 列细线、9 条末条跨整行；`at-cert` 同步牙版化。
- 第三轮样式与 DOM 收口全部落在 `scripts/libs/util/atlas_ext/{taiyi,touzi,zeri,jinkoujue}.py`（`CSS_V2` 追加 + `polish` 包装调用 `_r3_polish`，不改共享渲染器）。
- `tests/render_coverage_test.py` 新增 8 项第三轮守护断言：分段推理链 5 段判词卡、六术/五档卡片齐、牙版规则在位、5.3 判词卡成组、候选日/口径对撞/四家根容器回 block、神煞来源 15 条、应期四候选无嵌套 b、用爻取法/太乙病药题头不占格。
- 四份样例产出重出：`13_太乙神数.html`、`12_投资占验.html`、`10_择日.html`、`09_金口诀.html`；`design_system.audit_html` / `report_art.audit` 全绿、`css_clean` 死声明 0、正文句覆盖 ~100%（仅 择日 判词卡题头签 5 处「术语解读」→「结论」、太乙「/ 断法规则」去斜杠）。
- 版本升至 1.6.2；`docs/报告视觉设计规范.md` / `.html` 升 v1.16（新增 §7.5.9 / 6.17 第三轮重点图鉴版式与根栅格禁令），`docs/报告设计升级总方案.md`、`docs/术法专属图鉴补齐SOP.md` 同步；结构快照仅 4 术 hash 变化并更新基线。

## [1.6.1] - 2026-12-17

### 新增 · 趋吉避凶 / 风险边界对齐四份金标 + 空白格清零 + 防漂移硬门
- `scripts/libs/util/atlas_ext/_common.py` 新增金标同款公用助手与样式 `GOLD_UI_CSS`（`.art-board` 双翼行动盘 / 七件套 3×3 环阵、`artb-hub` 中宫趋避印章、`artb-extra` 整行追加、窄屏重排；不留空白格），以及 `board_html()`（任意条数自动分翼且末行拉满）、`summary_html()`（`section.bh-summary.art-derived` 白话总结）、`risk_html()`（`article.verdict-card.art-vc-plain` + `blockquote.art-note-line`）。
- 20 术「趋吉避凶」章统一按 `06_八字.html` / `07_紫微.html` 四份金标重排：9.1 趋吉行动盘 → 9.2 避凶行动盘（朱砂顶线 + 「忌」水印）→ 9.3 白话总结（`bh-summary`）→ 9.4 今日可行的一小步（`div.step-line`）；缺白话总结/一小步的术法从本报告已有原文聚合补齐（不编造盘面事实、不改写结论）。
- 「风险边界」统一为独立 H2：下接 `article.verdict-card.art-vc-plain`（保留各术旧边界根类如 `xl-bound` / `jk-bound` / `zr-risk` / `fs-bound` / `tz-bound` / `ty-bound` / `hh-bound` / `sf-risk` / `sw-bound` / `cz-risk` / `xs-bound` / `tw-bound` / `qt-bound` / `lj-bound` / `qm-bound` / `mh-bound` / `qz-bound`）+ 免责 `blockquote.quote.art-note-line`，清理自定义包裹壳，原文全保留。
- 老 5 术新增扩展模块 `scripts/libs/util/atlas_ext/liuyao.py`、`meihua.py`、`daliuren.py`、`qimen.py`、`qizheng.py`（此前仅有 13 个新术法模块）；13 个已有模块升级。
- 空白格清零：删除全部「白色补丁格」`::after{content:"";background:#fff}` 并改为真实布局修复（flex 末行拉满 / `grid-column:1/-1` 末项跨行 / 末卡 `grid-column:1/-1`）；重点修复 `xl-impact`、`xl-diverge`、`jk-cands`、`zr-spirits`（吉神 9 / 凶煞 6 两栏等高拉伸）、`zr-four`、`zr-sources`、`zr-clash`、`zr-schools`、`zr-cands`、`zr-tier`（去掉空的 48mm 备注列）、`zr-dayu-grid`、`figure.fs-pan` 九宫盘、`zwi-grid`、`art-toc-list`，并全报告自查。
- 防漂移硬门：`report_adapter._gate_gold_layout()` —— 任何报告过不了形制门即拒出：必须有「趋吉避凶」章且含趋吉盘（`art-board--ji` / `zw-board--ji` / `bz-lucky` / `zw-path`）+ 避凶盘（`art-board--bi` / `zw-board--bi` / `bz-avoid`）+ `bh-summary` + `step-line`，必须有独立 H2「风险边界」且含判断卡（`verdict-card` 或旧金标 `def-list bound`）+ `art-note-line`。
- `tests/render_coverage_test.py` 新增 18 术「金标同款趋吉避凶/风险边界」与「无白色补丁格」断言，作为长期最低下限守护。

### 变更
- 18 份非金标样例产出 `examples/html/01_六爻.html` … `20_其他.html`（含 `01_六爻02样例.html`）全部经 `cast.py --report-from` 重出（`fcfv --strict` 交付门通过）：`design_system.audit_html` / `report_art.audit` 全绿、`css_clean` 死声明 0、原正文句子覆盖 ~100%、蓝图 requiredComponents 全命中、签名类保留。
- `design-system/baselines/render_snapshots.json` 更新 18 术结构基线（八字/紫微金标不变）。
- `docs/报告视觉设计规范.md` 升 v1.15（新增 §7.5.8 金标同款趋吉避凶/风险边界标准与防漂移门）、`docs/报告视觉设计规范.html` 同步 v1.15（新增 6.16 小节 + 规则 14）、`docs/报告设计升级总方案.md` 记录本轮；`docs/术法专属图鉴补齐SOP.md` 同步硬门说明。
- 版本升至 1.6.1（`pyproject.toml` / `CITATION.cff` / `爻狐涂知/VERSION` / `mcp_server.py` / `api_server.py` / `README.md` / `爻狐涂知/README.md` / `CLAUDE.md`）。

### 修复
- 修复所有报告「图鉴/网格/盘图存在空白区」问题（用户点名 13 处组件 + 全报告自查）。
- 修复各术「趋吉避凶 / 风险边界」自造样式不统一、与四份金标不一致的问题；相术、金口诀、投资占验、失物寻人、天文占、其他、爻/梅花等章序或缺失子节已按金标补齐对齐。

## [1.6.0] - 2026-12-16

### 新增 · 13 术专属图鉴并行补齐（310 项新专属组件，注册表 185 → 495）
- 新增术法专属图鉴扩展包 `scripts/libs/util/atlas_ext/`：每术独立模块 `<slug>.py` 导出 `CSS_V2`（专属 CSS 常量）与 `polish(soup)`（后置补齐变换）；`report_atlas._inject_css` 仅在 `shufa == <slug>` 时把 `CSS_V2` 追加到 `ART_CSS` 之后，`report_atlas.apply()` 在通用 `TRANSFORMS` 与 `report_art.enrich` 之后调用 `polish`，失败仅记 stderr 不阻断渲染。
- 13 术全部完成专属组件、契约与蓝图并重出样例产出（均为**样例产出（非金标）**，待验收并补第二真实案例后再定双金标）：
  - 小六壬 17 项 `xl-*`（`xiaoliuren-*`）：`xl-pan/legend/steps/palaces/gaps/impact/grade/scores/why/diverge/reasons/timing/compass/stages/actions/avoid/bound`；CSS 667,299 字符（sha12 `6d392f8b8ee7`）。
  - 金口诀 29 项 `jk-*`（`jinkoujue-*`）：`jk-pan/legend/four/tally/dongs/ke/yong/yongnote/wx/void/proof/impact/pos/classic/hede/rank/scores/tier/six/diverge/branch/verify/ground/cross/cands/tl/actions/avoid/bound`；CSS 655,524 字符（`2f6e1f240cea`）。
  - 择日 30 项 `zr-*`（`zeri-*`）：`zr-pan/legend/dayu/spirits/four/cal/rules/yiji/hours/score/thesis/verdict/grade/rubric/pillars4/sources/clash/reasons/diverge/wide/schools/says/window/cands/traps/timing/actions/avoid/brief/risk`；CSS 677,279 字符（`a9034c2ee516`）。
  - 风水 17 项 `fs-*`（`fengshui-*`）：`fs-pan/legend/you/fly/sha/impact/sects/diffs/overlay/grade/scores/certs/stages/basis/advice/todo/bound`；CSS 650,727 字符（`88ed9afbd3c3`）。
  - 投资占验 35 项 `tz-*`（`touzi-*`）：`tz-pan/legend/meta/lines/meihua/impact/facts/windows/rulings/trials/reasons/streams/six/views/formula/rationale/checkpoints/two/triad/caveats/phases/says/risks/verify/nodes/rules/limits/qa/cant/good/bad/sector/gloss/bound/steps`；CSS 659,289 字符（`42c57229f9a6`）。
  - 太乙神数 22 项 `ty-*`（`taiyi-*`）：`ty-pan/legend/impact/suan/wufu/gongs/duel/score/reason/deduct/gates/dims/cats/stages/checks/cures/actions/donts/step/uncertain/limit/bound`；CSS 661,037 字符（`8840915c15a7`）。
  - 合婚 27 项 `hh-*`（`hehun-*`）：`hh-pan/legend/pillars/notes/dims/compare/reads/impact/clash/pos/classic/clauses/checks/verdict/ranks/why/six/three/argue/caveat/cross/cert/years/triggers/actions/avoid/bound`；CSS 670,642 字符（`93e73e2309fd`）。
  - 射覆 27 项 `sf-*`（`shefu-*`）：`sf-pan/legend/chuans/profile/blind/impact/conds/pos/classic/summary/rank/why/six/cands/tiers/bound/diverge/cert/cross/timing/flow/qs/actions/avoid/talk/step/risk`；CSS 673,001 字符（`9a49f455b5de`）。
  - 失物寻人 17 项 `sw-*`（`shiwu-*`）：`sw-pan/orbit/gua/jk/impact/splits/clash/dim/rating/scores/why-not/ladder/total/actions/avoid/forecast/bound`；CSS 668,546 字符（`848cd9a02a8b`）。
  - 测字 22 项 `cz-*`（`cezi-*`）：`cz-pan/legend/sum/impact/method/dim/grade/tiers/basis/notes/rebut/risk/sects/split/ges/when/thesis/stages/advice/step/limits/bound`；CSS 663,001 字符（`aee95baac785`）。
  - 相术 27 项 `xs-*`（`xiangshu-*`）：`xs-pan/legend/impact/terms/facts/order/santing/wuxing/organs/palaces/canon/gloss/sects/pick/five/grade/scores/why/six/cross/certs/times/cannot/actions/bound/miss/advice`；CSS 671,431 字符（`438542e8e6b2`）。
  - 天文占 18 项 `tw-*`（`tianwen-*`）：`tw-pan/legend/sky/plate/rems/aspects/tiers/clauses/divs/says/dims/rates/conds/actions/impact/gaps/timing/bound`；CSS 673,434 字符（`95b13e33af00`）。
  - 其他 22 项 `qt-*`（`qita-*`）：`qt-pan/legend/board/lookup/impact/chant/images/chain/landing/gloss/scope/diverge/ruling/dim/rates/whys/gap/ops/certs/notime/actions/bound`；CSS 670,564 字符（`08f60b73dc9d`）。
- 13 术样例经 `cast.py --report-from`（`fcfv --strict` 交付门）重出并覆盖 `examples/html/`；`design_system.audit_html` / `report_art.audit` 全绿、`css_clean.scan` 死声明 0、`def-list` / `art-ledger`（含 conditions/tiers）/ `art-compare` / `grade` / `why` / `sb-list` / `div.tb` 等旧壳全部清零、既有签名类保留、h2/h3 标题序列与基线一致。

### 变更 · 契约、蓝图、测试与文档
- `design-system/registry/components.json` 由 185 项增至 495 项（新增 310 项，family 为 13 术 slug）；`design-system/tools/validate_design_system.py` family 白名单加入 13 个新 family。
- 13 份蓝图 `design-system/blueprints/<slug>.json`：写入 `dedicatedComponents`、`requiredComponents`（移除已清零通用壳）、`samples` 指向样例产出、`golds` 清空、`goldNotes` 标注「样例产出（非金标）」；`status` 保持 `draft-pending-migration`。
- `tests/render_coverage_test.py`：语义组件断言扩展为「Art 语义组件或本术专属前缀（`xl-` / `jk-` / `zr-` / `fs-` / `tz-` / `ty-` / `hh-` / `sf-` / `sw-` / `cz-` / `xs-` / `tw-` / `qt-`）」，不删除断言、不降低覆盖标准。
- `tests/report_regression.py`：小六壬表格断言允许专属组件承接（`class="xl-` 且保留「落宫」内容）。
- `design-system/baselines/render_snapshots.json`：更新 13 术结构基线（其余 7 术 hash 不变）。
- `docs/报告视觉设计规范.md` 升 v1.14、`docs/报告视觉设计规范.html` 同步 v1.14（新增 §7.5.7 / 6.15 13 术批量专属图谱、更新 §10.2 专属层规则与 §12.2 相关文件、7.3 CSS 字符数）；`docs/报告设计升级总方案.md` 更新进度表与交付记录；`docs/术法专属图鉴补齐SOP.md` §六同步。
- 版本升至 1.6.0（`pyproject.toml` / `CITATION.cff` / `爻狐涂知/VERSION` / `mcp_server.py` / `api_server.py` / `README.md` / `爻狐涂知/README.md` / `CLAUDE.md`）。

### 修复
- 并行补齐期间新增 `atlas_ext` 扩展加载与独立模块隔离，避免多术共享同一大文件造成的写冲突；通用渲染能力与既有 7 术 CSS 指纹不变。

## [1.5.22] - 2026-12-16

### 新增 · 七政四余 v2 专属图鉴（22 项 qz-* 组件 / 专属 CSS / 清理通用与紫微旧壳）
- 新增 `QIZHENG_REDESIGN_CSS_V2` 与 `_qz_v2_polish()`（运行于 `TRANSFORMS` 与 `report_art.enrich` 之后）；仅 `shufa == "qizheng"` 注入。
- 新增 22 项 qizheng 组件（注册表 163 → 185，`qizheng` 蓝图专属组件 22 项、必需组件 32 项，移除旧 `def-list`）：
  - 盘面：`qizheng-pan`（figure.pan-card.qz-pan 十二宫星盘图框）、`qizheng-legend`（读法/符号/命宫·身宫三行）、`qizheng-planets`（七政落宫档案）、`qizheng-remainders`（四余落宫）、`qizheng-aspects`（相位全表）、`qizheng-palaces`（十二宫 × 星曜 × 强弱）、`qizheng-geju`（星盘格局判定）、`qizheng-daxian`（大限起行表，原 `zw-daxian`）、`qizheng-fourqa`（四余四问，原 `art-ledger`）。
  - 判断与限运：`qizheng-grade`（七级评级，从结论句提取 62/100 中平）、`qizheng-scores`（分项评分，原 `zw-scores`）、`qizheng-why`（提降档说明，原 `art-ledger`）、`qizheng-six`（六维一句话概括，原 `zw-six`）、`qizheng-strength`（七政逐个断强弱四件 + 综合判词条）、`qizheng-four`（四余分述）、`qizheng-diverge`（三处口径分歧，原 `def-list` / `art-diverge`）、`qizheng-limits`（一生限段）。
  - 应期与趋避：`qizheng-future`（近三年走向 / 后事观察刻度，原 `zw-future`）、`qizheng-retro`（前事反推，原 `zw-retro`）、`qizheng-actions`（趋吉行动图版，原 `at-actions`）、`qizheng-avoid`（避凶红线，原 `art-ledger--conditions`）、`qizheng-bound`（风险边界卷宗）。
- 清理 `08_七政四余.html` 中 `def-list` / `art-ledger` / `art-diverge` / `zw-daxian` / `zw-scores` / `zw-six` / `zw-future` / `zw-retro` / `div.tb` 残留至 0；保留跨术共享的 `zw-cross` / `st-list` / `zw-impact` / `at-gloss` / `bh-summary` 等组件。

### 变更 · 样例产出与文档
- `examples/html/08_七政四余.html` 经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 664,135 字符（sha 12 位 `644667c1c656`），死声明 0，`design_system.audit_html` / `report_art.audit` 全绿；22 项专属组件齐全；标题 h2=13、h3=52（现产线将 9.3 白话并入 `bh-summary`，内容保留）。按金标口径仍为**样例产出（非金标）**。
- `design-system/blueprints/qizheng.json` 更新 `dedicatedComponents`（22 项）、`requiredComponents`（32 项，移除旧 `def-list`）、`golds` 清空、`samples` 记入 `08_七政四余.html`、`goldNotes`；`design-system/registry/components.json` 163 → 185；`validate_design_system.py` family 白名单加入 `qizheng`。
- `docs/报告视觉设计规范.md` 升 v1.13、`docs/报告视觉设计规范.html` 同步 v1.13：新增 §7.5.6 七政四余专属图鉴（22 项组件表）、HTML 新增 6.14 七政四余专属图谱（原内容路由顺延 6.15）、7.3 更新 CSS 字符数、§10.2 第 11 条补 `QIZHENG_REDESIGN_CSS_V2`、§12.2 增加 `qizheng.json` 说明。
- `docs/报告设计升级总方案.md`：进度表七政改为设计升级完成（v2）、组件数 185、版本 v1.5.22，下一优先金口诀，新增「七政四余 v2 专属图鉴」交付记录；`docs/术法专属图鉴补齐SOP.md` §六同步（注册表 185、样品加入七政）。
- `design-system/baselines/render_snapshots.json` 更新七政四余结构基线（其余 19 术 hash 不变）。
- 版本升至 1.5.22。

## [1.5.21] - 2026-12-16
 - 2026-12-16

### 新增 · 梅花易数 v2 专属图鉴（18 项 mh-* 组件 / 专属 CSS / 清理通用残留）
- 新增 `MEIHUA_REDESIGN_CSS_V2` 与 `_mh_v2_polish()`（运行于 `TRANSFORMS` 与 `report_art.enrich` 之后）；仅 `shufa == "meihua"` 注入。
- 新增 18 项 meihua 组件（注册表 145 → 163，`meihua` 蓝图专属组件 18 项、必需组件 28 项）：
  - `meihua-pan`（figure.pan-card.mh-pan 五卦盘图框）、`meihua-legend`（读法/符号/体用·卦气图例）、`meihua-hexes`（五卦全字段）、`meihua-tiyong`（体用与卦气）、`meihua-camp`（体党用党逐位统计）、`meihua-watch`（错综复三观会合）、`meihua-sum`（总断一表看尽）、`meihua-gaps`（缺项与降级声明）。
  - `meihua-grade`（七级评级档位与七格刻度）、`meihua-scores`（分项评分）、`meihua-why`（mh-why-grid 提降档说明）、`meihua-diverge`（流派分歧对撞）、`meihua-stages`（事态进度三段）、`meihua-nums`（应期三法并列）、`meihua-ticks`（观察刻度表）、`meihua-actions`（趋吉行动图版）、`meihua-avoid`（避凶红线）、`meihua-notes`（风险边界/失败条件）。
- 7 个既有 `mh-*` 根组件补齐统一 `.mh-cap` 题头；原 `def-list` → `mh-legend` / `mh-gaps`，`.zw-scores` → `mh-scores`，`div.why` → `mh-why-grid`，`.art-ledger--conditions` 按上下文 → `mh-avoid` / `mh-notes`，`h3 分歧*` 后的 `.art-compare`/`.art-ledger` → `mh-diverge`，`.at-stages` → `mh-stages`，`.at-actions` → `mh-actions`，`.tb` 内解包为 `mh-sum` / `mh-nums` / `mh-ticks` 等专属组件。
- 清理 `02_梅花.html` 中 `def-list` / `art-ledger` / `art-compare` / `why` / `at-stages` / `at-actions` / `div.tb` 残留至 0。

### 变更 · 样例产出与文档
- `examples/html/02_梅花.html` 经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 658,230 字符（sha 12 位 `94da5021b1e1`），死声明 0，`design_system.audit_html` / `report_art.audit` 全绿；标题（h2=12、h3=45）与引文（8）数量一致，判断卡 24 → 25。按金标口径仍为**样例产出（非金标）**。
- `design-system/blueprints/meihua.json` 更新 `dedicatedComponents`（18 项）、`requiredComponents`（28 项，移除旧 `def-list`）、`goldNotes`；`design-system/registry/components.json` 145 → 163；`validate_design_system.py` family 白名单加入 `meihua`。
- `tests/render_coverage_test.py` 放宽梅花专属语义组件判断（允许 `class="mh-` 作为专属语义组件）。
- `docs/报告视觉设计规范.md` 升 v1.12、`docs/报告视觉设计规范.html` 同步 v1.12：新增 §7.5.5 梅花易数专属图鉴（18 项组件表）、HTML 新增 6.13 梅花专属图谱、7.3 更新 CSS 字符数、§10.2 第 11 条补 `MEIHUA_REDESIGN_CSS_V2`、§12.2 增加 `meihua.json` 说明。
- `docs/报告设计升级总方案.md`：进度表梅花改为 v2 设计升级完成、组件数 163、版本 v1.5.21，下一优先七政四余，新增「梅花易数 v2 专属图鉴」交付记录；`docs/术法专属图鉴补齐SOP.md` §六同步梅花样例。
- `design-system/baselines/render_snapshots.json` 更新梅花结构基线（其余 19 术不变）。
- 版本升至 1.5.21。

## [1.5.20] - 2026-12-16
 - 2026-12-16

### 新增 · 六爻 v7 补齐（盘图图框 / 图后三行总表对照 / 流派分歧对撞 / 清理残留）
- 新增 `LIUYAO_REDESIGN_CSS_V7` 与 `_ly_v7_polish()`（运行于 `TRANSFORMS` 与 `report_art.enrich` 之后）；仅 `shufa == "liuyao"` 注入。
- 新增 2 项 liuyao 组件（注册表 143 → 145，`liuyao` 专属组件 18 项、必需组件 27 项）：
  - `ly-pan` 六爻盘图（figure.pan-card.ly-pan）：ly-cap 题头 + 六爻全字段卦谱（世爻狐橙 / 应爻青玉 / 凶标朱砂浅底）。
  - `ly-diverge` 流派分歧对撞：分歧一/二/三原 `art-compare` → 题头（分歧问题）+ 2–3 列共享边框（甲/乙/丙说）+ 狐橙标题 + 说章 + 8.4pt 依据。
- 图后三行补齐：`ly-legend` 扩为读法 / 符号 / 总表对照三行；逐爻列出 1.5 盘面影响总表序号（如三爻 11、四爻 12、上爻 14、二爻 10、五爻 13）；按严格交付门规则用户版不外露内部 F 号，避免代码残留拦截。
- 清理 `01_六爻.html` / `01_六爻02样例.html` 中 `art-compare` / `why`（去掉 `ly-why` 历史类）/ `def-list` / `art-ledger` / `div.tb` 残留至 0。

### 变更 · 样例产出与文档
- 两份六爻样例经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 659,465 字符、两份逐字节一致（sha 12 位 `2a33cb80380c`），死声明 0，`design_system.audit_html` / `report_art.audit` 全绿；标题/判断卡/引文数量一致。仍为样例产出（非金标）。
- `liuyao.json` 更新 `dedicatedComponents`（18 项）、`requiredComponents`（27 项，`liuyao-diverge` 因第二样例无分歧章节列为专属非必需）、goldNotes。
- `docs/报告视觉设计规范.md` 升 v1.11、`docs/报告视觉设计规范.html` 同步 v1.11：§7.5.2 / 6.10 重写并补 ly-pan、ly-diverge 与图后三行说明，7.3 更新 CSS 字符数，9.3 必需项 27，§10.2 第 11 条补 `V7`。
- `docs/报告设计升级总方案.md`：进度表六爻更新为 v6/v7 精修、组件数 145、版本 v1.5.20，新增「六爻 v7 补齐」交付记录；SOP §六同步。
- `design-system/baselines/render_snapshots.json` 更新六爻结构基线（其余 19 术不变）。
- 版本升至 1.5.20。

## [1.5.19] - 2026-12-16

### 新增 · 大六壬 v3 补齐（按文档规范补全 10 项专属组件 + 清理通用残留）
- 新增 `DALIUREN_REDESIGN_CSS_V3` 与 `_dl_v3_polish()`（运行于 `TRANSFORMS` 与 `report_art.enrich` 之后）；仅 `shufa == "daliuren"` 注入。
- 新增 10 项 daliuren 组件（注册表 133 → 143，`daliuren` 必需组件 27 项、专属组件 17 项）：
  - `lj-pan` 课盘图框（figure.pan-card）：lj-cap 题头 + 天盘/地盘/天将三行 12 列共享边框 + 四课条 + 三传条。
  - `lj-legend` 盘图读法图例：读法 / 符号 / 课体三行（替代 1.1 def-list）。
  - `lj-notes` 条文补记卷宗：接管 1.3 关键事实（art-ledger）、1.5 两处盘面矛盾（art-compare）、9.4 情景对照（def-list）。
  - `lj-chuan-detail` 三传逐传详案（3.1–3.3 原 def-list → 题头 + 2 列共享边框四格）。
  - `lj-grade` 七级评级（21pt 档位 + 18pt 分数 + 七格刻度 + 原句注脚）、`lj-scores` 分项评分（行号 01–04 + 满分/得分 + 刻度条）、`lj-why-grid` 提降档说明（朱砂「档」印 + 上界/下界标签）。
  - `lj-stages` 三传时间轴（原 at-stages → 3 列共享边框 + 24pt 传支）；`lj-actions` 趋吉行动图版（原 at-actions → 2 列共享边框 + 17mm 类签 + 据…）；`lj-avoid` 避凶红线（原 art-ledger--conditions → 朱砂序号/标签章）。
- 清理 `04_大六壬.html` 中 `def-list` / `art-ledger`（含 `--tiers`、`--conditions`）/ `art-compare` / `sb-list` / `at-stages` / `at-actions` / `div.tb` 旧壳至 0。

### 变更 · 样例产出与文档
- `04_大六壬.html` 经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 664,177 字符，死声明 0，`design_system.audit_html` / `report_art.audit` 全绿；标题/判断卡/引文数量一致。按金标口径仍为样例产出（非金标）。
- `daliuren.json` 去掉旧 `def-list` 必需要求，写入 17 项专属组件与 27 项必需组件并更新 goldNotes。
- `docs/报告视觉设计规范.md` 升 v1.10、`docs/报告视觉设计规范.html` 同步 v1.10：§7.5.4 追加 v3 补全 10 项组件表、6.12 重写、7.3 更新 CSS 字符数、§10.2 第 11 条补 `V3`。
- `docs/报告设计升级总方案.md`：进度表大六壬改为 v2 基础 + v3 补齐、组件数 143、版本 v1.5.19，新增「大六壬 v3 补齐」交付记录；`docs/术法专属图鉴补齐SOP.md` §六进度同步（下一优先梅花易数）。
- `design-system/baselines/render_snapshots.json` 更新大六壬结构基线（其余 19 术不变）。
- 版本升至 1.5.19。

## [1.5.18] - 2026-12-16

### 变更 · 统一金标口径（现有金标仅四份）
- 明确并同步：**现有金标只有四份** —— 紫微双金标（`examples/html/07_紫微.html`、`07_紫薇02样例.html`）与八字双金标（`examples/html/06_八字.html`、`06_八字02样例.html`）；`01_六爻.html`、`01_六爻02样例.html`、`05_奇门.html`、`04_大六壬.html` 统一改称**样例产出（非金标）**。
- `design-system/blueprints/liuyao.json`：`status` 由 `frozen` 回归 `draft-pending-migration`，`golds` 清空、两份产出移入 `samples`，goldNotes 记明口径；仅保留紫微、八字两份冻结蓝图。
- `docs/报告视觉设计规范.md` / `docs/报告视觉设计规范.html` 升 **v1.9**：替换「扩展金标 / 六爻双金标 / 三套双金标 / 单金标」等表述；§1.5、§7.5.2、§7.5.3、§7.5.4、§10.1.2、§12.2 与封面 KPI 同步；六爻两份仍作为最低视觉标准守护但不称金标。
- `docs/报告设计升级总方案.md` 进度表：六爻改为「样例产出（非金标）」，奇门/大六壬去掉「待补第二金标后冻结」口径；SOP 增加术语口径与 §六进度改写。
- 版本升至 1.5.18。

## [1.5.17] - 2026-12-16

### 新增 · 术法专属图鉴补齐 SOP
- 新增 `docs/术法专属图鉴补齐SOP.md`（v1.0）：固化「读术法文档 → 逐 h3 缺口盘点 → 组件契约/蓝图 → 后置补齐变换 → 专属 CSS → 标准产线重出金标 → 全量回归/快照 → 文档与版本同步 → 双金标冻结」8 步流程。
- 记录关键硬约束与常见坑：通用转换晚于专属函数（补齐变换必须挂到 `TRANSFORMS` + `report_art.enrich` 之后）、金标删旧类前先同步蓝图必需组件、BeautifulSoup 遍历内容先 `list()`、旧层覆盖用 `body` 前缀并置于 `ART_CSS` 之后、`soften_ink` 下强墨线用 `1pt`、窄屏只重排不藏内容、单金标不得写成双金标冻结。
- `docs/报告设计升级总方案.md` 顶部增加 SOP 入口链接；当前进度与下一步同步写入 SOP 第六节。
- 版本升至 1.5.17。

## [1.5.16] - 2026-12-16

### 新增 · 奇门 v3 补齐（按文档规范补全 8 项专属组件 + 清理通用残留）
- 新增 `QIMEN_REDESIGN_CSS_V3` 与 `_qm_v3_polish()`（运行于 `TRANSFORMS` 与 `report_art.enrich` 之后，确保接管通用转换产物）；仍仅 `shufa == "qimen"` 注入。
- 新增 8 项 qimen 组件（注册表 125 → 133，`qimen` 必需组件 28 项、专属组件 18 项）：
  - `qm-pan` 九宫盘图（figure.pan-card）：qm-cap 题头 + 3×3 共享边框宫格（宫名/八门/九星八神/天地盘干/标记章，中宫双框）。
  - `qm-legend` 盘图读法图例：题头 + 读法/符号双栏左签右文（替代 1.1 def-list）。
  - `qm-says` 三说并列：2 列共享边框，取=青玉实印/浅底左条，不取=灰印，依据字段行（替代 2.5 at-options）。
  - `qm-notes` 条文卷宗：统一接管 2.1 两说、2.5 art-compare、7.x art-ledger、7.10 def-list、10.3 conditions 条件清单。
  - `qm-grade` 七级评级、`qm-scores` 分项评分（行号计数 + 10% 刻度遮罩 + 逐行语义色）、`qm-why-grid` 提降档说明（朱砂「档」印 + 原因序号 01–03 + 依据）。
  - `qm-dirs8` 八方逐宫五件套：9 宫牌（含中宫寄坤），左 36mm 宫位牌（序号 + 16pt 方位 + 档位语：首选狐橙/次选备选青玉/陷阱忌朱砂），右结论 + 依据/术语解读/落到你身上/反例逐行。
- 清理 `05_奇门.html` 中 `def-list` / `art-ledger`（含 `--conditions` 兜底）/ `art-compare` / `div.why` / `div.grade` / `sb-list` / `div.tb` 旧壳至 0。

### 变更 · 文档与金标
- `05_奇门.html` 经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 669,597 字符（sha 12 位 `3d7211f1768b`），死声明 0，`design_system.audit_html` / `report_art.audit` 全绿。
- `qimen.json` 去掉旧 `def-list` 必需要求，写入 18 项专属组件与 28 项必需组件并更新 goldNotes。
- `docs/报告视觉设计规范.md` 升 v1.8、`docs/报告视觉设计规范.html` 同步 v1.8：新增奇门 v3 补全组件表 / 6.11 重写，§10.2 / 9.5 新增第 12 条文档完整性门槛。
- `docs/报告设计升级总方案.md`：更新奇门进度行、组件数 133 与版本 v1.5.16，新增「奇门 v3 补齐」交付记录。
- `design-system/baselines/render_snapshots.json` 更新奇门结构基线（其余 19 术不变）。
- 版本升至 1.5.16。

## [1.5.15] - 2026-12-16

### 新增 · 大六壬 v2 视觉精修（7 项专属组件重设计）
- 新增大六壬专属精修层 `DALIUREN_REDESIGN_CSS_V2` 与 `_dl_v2_polish()`；在 `_inject_css` 中仅 `shufa == "daliuren"` 时置于 `ART_CSS` 之后注入，`ART_CSS` 仍无条件注入全部 20 术。
- 7 项 `lj-*` 专属组件统一 `.lj-cap` 题头与上/下 1pt 墨线框 + 1px 共享边框分栏：
  - `lj-plate-wrap` 天地盘谱（12 列三层牌，日支/干寄宫列狐橙高亮，≤760px 六列两行）；`lj-four` 四课（4 列，上下神 21pt 衬线双牌 + 生克 + 天将 + 说明）；`lj-three` 三传（3 列，序号 01–03，初传狐橙浅底，28pt 传支 + 标签章 + 传间关系）；
  - `lj-signs` 课体神煞（20pt 狐橙课体导语 + 2 列字段格）；`lj-gates` 课体逐门判定（25 卡 2 列：成立=青玉实底左条+实印、部分成立/存疑=狐橙、不成立=弱化）；`lj-timing` 应期观察；`lj-correct` 三传修正案卷（20pt 修正值 + 两行复核账目）。
- `components.json` 新增 7 项 daliuren 组件（118 → 125，family=daliuren），校验器 family 白名单加入 `daliuren`；`daliuren.json` 写入 `dedicatedComponents`、`requiredComponents` 18 项并追记 v2 goldNotes。

### 变更 · 金标重出与文档同步
- `04_大六壬.html` 经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 643,828 字符，`design_system.audit_html` / `report_art.audit` / `css_clean.scan`（死声明 0）全绿；标题、组件数量与正文内容保持（新增题头与视觉容器）。第二份真实案例金标待补，`daliuren.json` 暂保留 draft 状态。
- `docs/报告视觉设计规范.md` 升 v1.7、`docs/报告视觉设计规范.html` 同步 v1.7：新增 §7.5.4 / 6.12 大六壬 7 项组件图鉴，§10.2 第 11 条纳入大六壬专属层，7.3 补大六壬说明。
- `docs/报告设计升级总方案.md`：进度表大六壬更新为 v2 设计升级完成、梅花易数为下一优先；新增「大六壬 v2 视觉精修」交付记录。
- `design-system/baselines/render_snapshots.json` 更新大六壬结构基线（其余 19 术不变）。
- 版本升至 1.5.15。

## [1.5.14] - 2026-12-16

### 新增 · 奇门 v2 视觉精修（10 项专属组件重设计）
- 新增奇门专属精修层 `QIMEN_REDESIGN_CSS_V2` 与 `_qm_v2_polish()`；在 `_inject_css` 中仅 `shufa == "qimen"` 时置于 `ART_CSS` 之后注入，`ART_CSS` 仍无条件注入全部 20 术。
- 10 项 `qm-*` 专属组件统一 `.qm-cap` 题头与上/下 1pt 墨线框 + 细线分栏：
  - `qm-palaces` 九宫盘图（3×3 牌面 / 宫名五行 / 序号水印 / 六格矩阵 / 克应吉凶着色 / 四害章 / 中宫双框）；`qm-ju` 局体牌（17pt 大衬线 + 2 列共享边框 + 值符值使狐橙强调）；`qm-routes` 四路用神（三列共享边框 + 19pt 落宫）。
  - `qm-layers` 七层图谱（编号竖栏 + 判印 + 依据）；`qm-cross` 横看生克（2 列 + 顶色条 + 关系词着色）；`qm-judge` 四类判定（2×2 + 成立朱砂实印）；`qm-vs` 吉凶对撞（有利青玉浅底 / 不利朱砂浅底 + 窄屏标签）。
  - `qm-timing` 应期四则（2×2 + 序号水印）；`qm-dirs` 择方谱（八方 2 列 + 方位档位章）；`qm-hours` 择时牌位（左列 11mm 天干实心方牌 + 右列时间/宫位/判语）。
- `components.json` 新增 10 项 qimen 组件（108 → 118，family=qimen），校验器 family 白名单加入 `qimen`；`qimen.json` 写入 `dedicatedComponents`、`requiredComponents` 21 项并追记 v2 goldNotes。

### 变更 · 金标重出与文档同步
- `05_奇门.html` 经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 650,051 字符，`design_system.audit_html` / `report_art.audit` / `css_clean.scan`（死声明 0）全绿；标题、组件数量与正文内容保持（新增题头与视觉容器）。第二份真实案例金标待补，`qimen.json` 暂保留 draft 状态。
- `docs/报告视觉设计规范.md` 升 v1.6、`docs/报告视觉设计规范.html` 同步 v1.6：新增 §7.5.3 / 6.11 奇门 10 项组件图鉴，§10.2 第 11 条纳入奇门专属层，7.3 补奇门说明。
- `docs/报告设计升级总方案.md`：进度表奇门更新为 v2 设计升级完成、大六壬为下一优先；新增「奇门 v2 视觉精修」交付记录。
- `design-system/baselines/render_snapshots.json` 更新奇门结构基线（其余 19 术不变）。
- 版本升至 1.5.14。

## [1.5.13] - 2026-12-16

### 新增 · 六爻 v6 视觉精修（16 项专属组件全部重设计）
- 新增六爻专属精修样式层 `LIUYAO_REDESIGN_CSS_V6`（约 22.9k 字符）与 `_ly_v6_polish()`；在 `_inject_css` 中仅 `shufa == "liuyao"` 时置于 `ART_CSS` 之后注入，`ART_CSS` 仍无条件注入全部 20 术，不改变其余术法金标 CSS 指纹。
- 统一设计语法：全部专属组件补齐 `.ly-cap` 题头（狐橙方点 + 9.6pt 衬线标题 + 5.8pt 疏排小字）与上/下 1pt 墨线框 + `.5pt` 细线分栏；沿用品牌五色（狐橙 / 青玉 / 朱砂 / 赭金 / 墨）与方印、水印、序号等纸本语法。
- `ly-hero` 卦象眼：本/变双牌位、六爻爻位索引（上/五/四/三/二/初）、世应小印、动爻「动」标、中轴「变」印 + 箭头、题头 `.ly-hero-kicker`。
- `ly-lines` 六爻卦谱：七列固定对齐；世爻行狐橙浅底 + 左条、应爻行青玉左条；≤760px 四列重排并保留变卦/标记/类象（取消隐藏列）。
- `ly-sum` / `ly-legend` / `ly-fives` / `ly-strength` / `ly-gaps`：卦体档案题头、双栏图例、五神牌位（五列方印 + 语义色条）、旺衰七查序号水印与 good/bad/flat 色点 + 综合色带、实心朱砂「缺」印缺项清单。
- `ly-matrix` / `ly-tldr` / `ly-grade` / `ly-scores` / `ly-why-grid`：三查卡阵→初判带→修正实心＋−印→综合落档带（双墨线 + 实心「综合」印）；实心狐橙「断」印；21pt 档位 + 18pt 分数 + 七格刻度；评分行号计数 + 10% 刻度遮罩 + 逐行色 + 合计判词带；双栏「档」印说明。
- `ly-bingyao` / `ly-shijue` / `ly-days` / `ly-lucky` / `ly-avoid`：病药双翼题头 + 巨字水印；十字诀成/否双栏对照面板 + 方印题头；应期题头 + 方点时间轴 + 重点日菱形与「重点日」签；趋吉 3×2 蛇形中宫双线框与「趋」水印；避凶 42mm 中轴双线框与「避」水印。
- `components.json` 同步 16 项 liuyao 组件 notes 与 optionalParts；`liuyao.json` goldNotes 追加 v6 说明。

### 变更 · 文档与金标重出
- 六爻双金标 `01_六爻.html`、`01_六爻02样例.html` 经 `cast.py --report-from`（`fcfv --strict`）重出：CSS 655,983 字符逐字节一致；`design_system.audit_html` / `report_art.audit` / `css_clean.scan`（死声明 0）全绿；标题、组件数量、正文内容不变（仅新增题头/牌面标识/重点日签等设计元素）。
- `docs/报告视觉设计规范.md` 升 v1.5、`docs/报告视觉设计规范.html` 同步 v1.5：§7.5.2 六爻 16 项组件图鉴按 v6 全面重写；§10.2 增第 11 条专属精修层规则；6.10 面板重写并补 v6 设计语法。
- `docs/报告设计升级总方案.md`：进度表六爻行改为 v6 视觉精修，新增「六爻 v6 视觉精修」交付记录，版本 v1.5.13。
- `design-system/baselines/render_snapshots.json` 更新六爻结构基线（其余 19 术不变）。
- 版本升至 1.5.13。

## [1.5.12] - 2026-12-16

### 修复 · 紫微双金标补齐设计系统契约注入
- 对 `07_紫微.html`、`07_紫薇02样例.html` 注入 design-system 契约：`<style>` 末尾写入 `/* design-system v1.0.0 */` + tokens/语义键 CSS，真实 `<body>` 写入 `data-ds-version="1.0.0"` / `data-ds-art="ziwei"`，`<head>` 增补 `ds-version` / `ds-blueprint` meta；随后经 `css_clean` 收敛（注入前 523,486 → 523,008 字符，死声明 0），两份 CSS 仍逐字节一致（sha `ca8a6d0dd655`）。
- 注入前后令牌零冲突（19 个共享令牌值全部一致），body 内部 DOM/正文逐字不变，Art 审计通过；`07_紫微.html` 现已通过 `design_system.audit_html` 全量校验。
- 遗留：`07_紫薇02样例.html` 的 `design_system.audit_html` 仍报缺失必需类 `art-diverge`（其底稿/正文含「三处已知分歧」等表述，但无独立流派分歧节，渲染器不产出 `art-diverge` 组件），待下一步处理。
- `docs/报告视觉设计规范.md` 升 v1.4、`docs/报告视觉设计规范.html` 同步 v1.4：更新紫微双金标 CSS 字符数（523,008）与契约注入说明。
- 版本升至 1.5.12。

## [1.5.11] - 2026-12-16

### 新增 · 渲染期 CSS 级联清理（css_clean）
- 新增 `scripts/libs/util/css_clean.py`：`report.to_html` 输出前对 `<style>` 做静态级联收敛，只删除可证明等价的死声明——A 同上下文同选择器同属性被后置声明覆盖；B 后置 `body <选择器>` 带 `!important` 覆盖前置同属性；C 后置通配 `*` / `*::before` / `*::after` 的 `!important` 覆盖前置非 `!important`；删空的规则与 `@media` 块一并收敛，保留注释与所有保留声明的值与顺序。`scan()` 提供死声明回归探针。
- `tests/design_system_test.py` 新增 `[6] CSS 级联清理` 断言与渲染产物死声明为 0 断言。

### 变更 · 金标 CSS 去层叠冗余（行为等价）
- 紫微双金标 `07_紫微.html`、`07_紫薇02样例.html` 原地级联清理：CSS 624,728 → 518,996 字符（-16.9%，删 4,231 条死声明 / 684 条死规则），DOM 与正文逐字不变，两份 CSS 仍逐字节一致。
- 八字/六爻四份金标经标准产线 `cast.py --report-from` 重出（`fcfv --strict` 交付门）：CSS 775,367 → 633,121 字符（-18.3%，删 5,753 条死声明 / 930 条死规则），四份 CSS 逐字节一致，正文与组件数量不变。
- `docs/报告视觉设计规范.md` 升 v1.3、`docs/报告视觉设计规范.html` 同步 v1.3：更新双金标 CSS 字符数与逐字节一致性说明，补 §10.2 第 10 条 CSS 级联清理门槛与治理规则第 7 条。
- 版本升至 1.5.11。

## [1.5.10] - 2026-12-16

### 修复 · 设计系统契约属性注入落点
- `design_system.inject_contract` 改为先在真实 `<body>` 上写入 `data-ds-version` / `data-ds-art`，再注入契约样式；修复此前正则先命中契约样式注释里的 `<body data-shufa="...">` 示例文本、导致真实 body 缺属性且注释被改写的缺陷。
- `design_system.audit_html` 改为以解析后的真实 `<body>` 属性校验 `data-ds-version` / `data-shufa`，不再以整串 HTML 含字样放行。
- `design-system/tokens/tokens.css` 注释示例改为 `body[data-shufa="..."]`，避免与 body 标签混淆。
- `tests/design_system_test.py` 新增真实 body 属性与契约样式注释洁净断言。

### 变更 · 重出八字/六爻金标与规范 v1.2
- 用标准产线 `cast.py --report-from`（含 `fcfv_test --strict` 交付门）重出四份金标：`06_八字.html`、`06_八字02样例.html`、`01_六爻.html`、`01_六爻02样例.html`；真实 body 均带 `data-shufa` / `data-ds-version` / `data-ds-art`，正文文本与组件数量不变。
- `docs/报告视觉设计规范.md` 升 v1.2：补 §7.5.1 八字专属图鉴（28 个 `bz-*` 组件）、§7.5.2 六爻专属图鉴（16 个 `ly-*` 组件）、§10.1.1–10.1.3 三术双金标门禁与契约属性落点。
- `docs/报告视觉设计规范.html` 阅读版同步升 v1.2：补 1.4 双金标硬口径、6.9 八字专属图谱、6.10 六爻专属图谱、9.2/9.3 三术必需组件门禁。
- `docs/报告设计升级总方案.md` 更新计数与进度：组件 92 → 108，八字 33 项必需组件、六爻 26 项必需组件，版本 v1.5.10。
- 版本升至 1.5.10。

## [1.5.9] - 2026-12-16

### 新增 · 六爻 1.6 缺项清单与第二份金标
- **1.6 缺项与降级声明 `ly-gaps`**：残留 `def-list` 改为朱砂「缺」印缺项清单（题头 + 编号条目 + 衬线说明），注册 `liuyao-gaps` 组件（组件总数 107 → 108）。
- **六爻第二份真实案例**：新增 `examples/厚解读_variants/01_六爻_水山蹇样例_厚解读.md`（水山蹇→坤为地，37 项盘面全量，含 1.1–9.0 全部组件）；`fcfv_test --strict` 通过（覆盖率跳过/影响评估率 100%/引用率 100%/判读覆盖率 100%/链路完整率 100%/检索留痕 4 条含未命中/被否分支 4 条/可证伪有）。
- **六爻双金标冻结**：生成 `examples/html/01_六爻02样例.html`，重出 `01_六爻.html`；`liuyao.json` 状态 `frozen`，双金标均通过 `fcfv --strict`、`design_system.audit_html`、`report_art.audit`；删除不再适用的 `def-list` 必需项，必需组件 26 项；组件状态统一为 `frozen`。
- 版本升至 1.5.9。

## [1.5.8] - 2026-12-16

### 重设计 · 六爻 7.1–7.3 / 8.1–8.2（v4）
- **7.1 病药定位 `ly-bingyao`**：`def-list` 改为左「病」右「药」双翼图，朱砂/青玉印章 + 编号条目，自动按 ①②③ 拆步。
- **7.2 十字诀 `ly-shijue`**：十句按「成立 / 不成立」分组，双列诀卡 + 顶栏计数；成立青玉印、不成立灰印。
- **7.3 应期窗口 `ly-days`**：改为对齐紫微 `zw-retro` 的竖向时间刻度：日期/干支时间轴 + 节点线 + 关系/观察点字段；重点日（key）狐橙左线与浅底高亮。
- **8.1 趋吉 `ly-lucky`**：`at-actions` 改为 3×2 行动图版：五条行动卡环绕中宫「趋」印，含行动标题/正文/依据要点。
- **8.2 避凶 `ly-avoid`**：`plain-list` / `art-ledger` 改为对齐紫微 `zw-board--bi` 的双翼印盘：42mm 朱砂「避」印中轴 + 左右红线卡 + 忌字水印。
- 新增 3 个组件契约 `liuyao-bingyao / liuyao-lucky / liuyao-avoid`（组件总数 104 → 107），更新 `liuyao-shijue / liuyao-days` 契约；六爻蓝图必需组件增至 26 项；`01_六爻.html` 已重出并通过审计。

## [1.5.7] - 2026-12-16

### 重设计 · 六爻 4.1 吉凶矩阵 / 4.2 评级说明（v3）
- **4.1 吉凶判断矩阵 `ly-matrix`**：`mx-list` 改为「三查卡阵 → 初判带 → 修正双卡（＋/－）→ 综合落档带」的裁决流程图；三查卡按语义顶线（朱砂/青玉/发丝线），初判/综合带用印框与高亮；修正双卡用 ＋/－ 方章区分加减分；不丢原始事实与判定。
- **4.2 评级说明**：
  - 一句话定性 `source-p.point` → `ly-tldr` 判词条（狐橙「断」印 + 9.6pt 衬线导语）；
  - 七级评级 `grade` → `ly-grade`（18pt 档位、17pt 分数、七格分档条当前档狐橙填充）；
  - 分项评分 `tb-kv` → `ly-scores`（紫微 `zw-scores` 同构：11.2pt 项名、17pt 分值、1.8mm 刻度条、8.6pt 依据说明），不依赖后续通用转换；
  - 两段 `why` → `ly-why-grid` 双栏档位说明（朱砂「档」印 + 衬线标题与正文）。
- 新增 4 个组件契约 `liuyao-matrix / liuyao-grade / liuyao-scores / liuyao-why`（组件总数 100 → 104），六爻蓝图必需组件增至 23 项；`01_六爻.html` 已重出并通过审计。

## [1.5.6] - 2026-12-16

### 重设计 · 六爻 1.1 / 1.2 / 1.4 专属图鉴（v2）
- **1.1 盘图图例**：读法/符号 `def-list` 改为 `ly-legend` 狐橙左线双列图例卡。
- **1.2 卦象与卦谱**：
  - `ly-hero` 双卦牌：本卦/变卦双卦画牌、发丝线框、中间变卦狐橙箭；
  - `ly-lines` 六爻卦谱：删表头改为题签条，逐行注入阴阳爻画 `ly-line-glyph`，六神/爻位/六亲干支/变卦/标记/类象固定列对齐；
  - `ly-sum` 卦体档案：题头本卦→变卦，下方 3×2 共享边框字段格；
  - 去除包裹 `.tb` 旧表壳。
- **1.4 旺衰七查图谱**：`ly-strength` 改为单框 2 列共享边框 + 题头 `ly-str-cap`，五张爻卡（用神两现/原神/忌神/仇神/世爻）按 29mm 标签列 + 衬线断语排列，综合结果做狐橙左线印章条；世爻卡通栏。
- 新增 `liuyao-legend` 组件契约（组件总数 99 → 100），六爻蓝图必需组件增至 19 项；基线 `01_六爻.html` 已用新管线重出并通过审计。

## [1.5.5] - 2026-12-16

### 新增 · 报告设计升级总方案与六爻第一阶段启动
- 新增 `docs/报告设计升级总方案.md`：沉淀设计目标、审美标准、生产链路、逐术冻结 7 步流程、验收门禁与推进顺序。
- 设计系统注册表新增 7 个六爻专属组件契约（`liuyao-hero / ly-lines / ly-fives / ly-strength / ly-shijue / ly-days / ly-sum`，组件总数 92 → 99）；`liuyao.json` 蓝图补充 `dedicatedComponents`、必需组件门禁、设计缺口与双金标缺口记录。
- 校验器 family 白名单新增 `liuyao`；六爻基线渲染通过新增必需组件审计。

## [1.5.4] - 2026-12-16

### 新增 · 报告设计系统与八字双金标
- 新增 `design-system/`：91+ 组件注册表、20 术蓝图、14 类内容块契约、tokens、Gallery、校验器与结构快照基线；紫微、八字状态冻结，各双金标。
- 八字补第二份金标：`examples/html/06_八字02样例.html`（坤造 甲申 丙寅 壬申 辛丑），首金标 `06_八字.html` 与二金标均通过 `fcfv_test --strict` / 设计系统审计 / Art 审计。

### 重做 · 八字专属信息图（按紫微金标版式与字号密度）
- 1.1 图例 `bz-legend`；1.2 元局档案 `bz-yj` + 大运九步 `bz-dy9`；1.4 刑冲合害 `bz-rel`；1.5 旺衰双法 `bz-ws` + 四维柱 `bz-ws-basis` + 两票 `bz-votes`；1.6 格局三说 `bz-geju` + `bz-why`；1.7 喜忌 `bz-xiji` + 评分构成 `bz-facts`；5.2 五神 `bz-fives`；5.3 病药 `bz-bingyao`；5.4 十神组合 `bz-combos`；5.5 三关 `bz-gates`；六维 `bz-six`；8.1 人生阶段时间轴 `bz-dayun.bz-life`；8.2 流年编年 `bz-years`；8.3 前事反推采用紫微 `zw-retro` 同构版式；8.4 后事刻度采用紫微 `zw-future` 同构版式；9.1 趋吉九宫蛇形图 `bz-lucky`；9.2 避凶双翼 `bz-avoid`。
- 1.8 大运八步统一复用表丙 `bz-dy9` 卡片网格；修复格局印章错位、前事年份/年龄为空、`report_tables.t_journey` 丢失判读/观察点列的问题。
- 新增组件契约 `bazi-six / bazi-clash / bazi-votes / bazi-grade`，更新 `bazi-*` 必需组件清单与结构快照。

### 测试
- 通过 `validate_design_system.py`、`design_system_test.py`、`design_snapshot_test.py`、`render_coverage_test.py`、`report_regression.py`。

## [1.5.3] - 2026-12-16

### 新增 · 紫微编辑设计层组件（三处模块专属重设计）
- **盘体锚点铭牌**（`zw-anchors`）：表 B「盘体锚点与运限层」由通用 `.at-mosaic` 改为三栏档案铭牌（命造 NATAL / 盘体 CHART / 运限 LUCK）；四柱以四枚衬线柱签呈现、日柱狐橙点示；生年四化拆为禄 / 权 / 科 / 忌四色方章；当前大限、当前小限加暖纸左脊高亮。
- **四化飞入谱**（`zw-huain`）：5.3「四化飞入」由通用 `.at-dossiers` 改为禄权科忌四联谱；每列含语义色顶线、方章、衬线星名大字、落宫 / 飞入方向细线字段与「变好 / 变坏」判词（带条件以狐橙区分）。
- **忌象流图**（`zw-jixiang`）：5.4「四化派读法」撤掉表头与三栏行，改为 2×3 流向卡版——每卡为「编号 + 现象 + 朱砂忌印」→ 宫位流向图（忌星线、循环双线、自化忌狐橙回宫、冲命/循环/入命标记与附注）→ 朱砂方点断语 + 白话。
- **格局成色谱**（`zw-gejupu`）：1.4「四处格局怎么读」列表改为定级图谱——每格左侧为「编号 + 成色章（硬成 / 成格 / 弱成 / 两说并列）+ 十等分成色刻度条」（青玉=成、狐橙=弱成/并列），右侧为衬线格局标题 + 评断正文。
- **引文 / 边注**（`.art-note-line`）：撤掉左粗边框 + 狐橙小方块，改为「书页引文」版——上下发丝线、透明纸底、左侧 34pt 衬线狐橙引号、原文小签（狐橙衬线小字）、正文衬线 10.2pt/2.0 两端对齐；`art-quote` 经引保持透明纸底 + 实心引章不变。

### 变更 · 通用版式与品牌统一
- 通用图鉴组件升级（覆盖 20 术）：`.art-ledger` 改为方章编号 + 衬线条文账册行（避凶「说明」标签收成小方章）；`.at-dossiers` 去框为连续档案账册 + 横向字段阵；`.at-mosaic` 改为细线铭牌阵（编号水印 + 方形锚点 + 标签在上值在下）。
- **品牌色统一**：移除旧「逐术主题：一术一色」的 19 条 `body[data-shufa=…]` 变量覆盖，20 术统一使用最新品牌视觉（狐橙 `#EE7B3A` / 青玉 / 朱砂 / 纸白）。

### 重做 · 飞星忌象流图 / 忌象流图（表 → 图）
- **飞星忌象流图 `zw-fxmap`**：1.3「飞星四化全景」四条不再用条文卷宗，改为流向图——左侧题签（编号 + 衬线标题 + 朱砂竖标），右侧「宫位节点（宫干）—忌·星→ 落宫节点」流向线（实线箭头）+ 冲命 / 循环 / 自化忌标记 + 图文注释；自动解析底稿的「X（干）化忌星飞入/飞回Y」「X干壬化忌星入Y」句式（支持循环忌双路线与自化忌回本宫样式），解析失败自动回退条文卷宗。
- **忌象流图 `zw-jixiang`**：5.4「四化派读法」撤掉表头与三栏行，改为 2×3 流向卡版——每卡为「编号 + 现象 + 朱砂忌印」→ 宫位流向图（忌星线、循环双线、自化忌狐橙回宫、冲命/循环/入命标记与附注）→ 朱砂方点断语 + 白话；与 5.3 四化飞入谱、1.3 四化流转图构成同一套飞星信息图语言。

### 重做 · 白话总结与定义清单排版
- **白话总结 `.bh-summary`**（新增通用增强 `_enhance_baihua`）：自动识别 `### 白话总结 / 白话解读 / 说人话` 小节及其连续 `p.source-p`，转为与「判词图版」同族的独立版块——双线版框 + 右上角旋转狐橙「话」印 + 「白话 · 说人话」小签题头 + 衬线导语（狐橙竖标）+ 左标右文的「其一 / 其二…」衬线条目（首句加粗自动升为衬线小标题）；覆盖 20 术。
- **定义清单 `.def-list`**（读法 / 符号 / 禄权科忌落宫 / 风险边界等）：撤掉 34mm 空洞左栏与右对齐小标签，改为「行内小签 + 连续注记」——标签为带狐橙左标的衬线小签（`bound` 卷宗换朱砂），正文紧接同一行并自然回流，整行占满无空栏；`def-head` 分组标题改为整行题签条；`·` 续行改为细菱点 + 浅色小字，不再出现半行空白。

### 修复 · 命盘恢复旧版专属盘
- **紫微命盘退化成通用卡阵**：方法名写作「紫微斗数」时 `report_pans.render` 的精确键 `("紫微","chart_cols")` 未命中，盘图回落到 `.ch-grid.chart-cols`（格子错位、观感差）。`report_pans._render_fn` 增加包含式术法名容错，恢复旧版 `pn-ziwei` 十二宫环 + 中宫局牌（4×4 宫格、命宫高亮、四化方章）。

### 重做 · 引文 / 趋吉路线 / 小限 / 卷末落款
- **引文分流**（`_normalize_blockquotes`）：以「原文 / 典籍原文 / 经文」开头的 blockquote 归入经引版（透明纸底 + 顶部墨线 + 实心「引」章）；其余说明类边注改为书页天头批注——左侧竖排「批注」衬线签 + 发丝竖线 + 衬线注文，撤掉左粗边框与色块，也不再使用狐狸引号装饰。
- **趋吉七件套 · 行动罗盘**（`.zw-luopan`）：9.1 七件套由纵向路线行改为九宫环阵图——中心「行」朱印 + 趋吉七件套印盘（暖纸双线框），七格顺时针环列（01 方向 → 07 关系，狐橙衬线序号 + 衬线题签 + 行动句 + 点线依据），空位放「取象总诀」格（引入 9.1 节副题公式）；不足七项时回退原路线版。
- **卷末落款标题**（`.be-title`）：改为双行衬线大字版式——「势在盘上，」（27pt 墨色）／「路在脚下。」（27pt 狐橙）上下成联，与狐印、淡墨爻字水印组成落款海报。
- **小限十二岁环**（`zw-xiaoxian`）：1.5 的小限长段自动解析为 6×2 刻度格（岁数 + 宫位），按「虚岁 23 落福德宫·身宫」高亮当前位置并挂「当前」朱砂签；说明文字保留在下方注文。
- **卷末落款**（`.end-note`）：免责声明收成上下发丝线的声明带；落款改为衬线 22pt 大字 + 狐橙小签 + 朱砂「爻」印 + 淡墨「爻」字水印 + 灵狐主标，版式与判词图版同族。

### 新增 · 双翼行动盘（趋吉 / 避凶通用图，表 → 图）
- **双翼行动盘**（`.zw-board`）：左翼 2 格 + 中心印盘 + 右翼 2 格 + 余项宽格（1–2 项），中心为朱印「行 / 避」+ 双线暖纸印盘 + 节副题；先装饰由 `report_atlas._ziwei_board_html` 生成。
- **9.2 避凶**：编号避忌列表（或 `plain-list warn`）自动解析为「避凶警戒盘」——朱砂顶线牌 + 衬线序号 + 避忌标题 + 浅色正文 + 淡朱「忌」字水印，中心「避」印；4–5 项分别塑成 2+2 或 2+2+1 版式；无对应列表时回退原样式。
- **9.1 趋吉（非七项）**：6 项等非七项落为「趋吉行盘」（中心「行」印 + 羽翼布局），七项保持九宫罗盘 `zw-luopan`。
- 已重出两份金标：`examples/html/07_紫薇02样例.html`、`examples/html/07_紫微.html`（9.1 趋吉 + 9.2 避凶均为盘式图，`art-ledger--conditions` 清零）。

### 新增 · 分歧天平图（表 → 图，覆盖 20 术）
- **分歧天平图**（`art-diverge`，通用增强 `_enhance_diverge`）：以「各判什么」开头的分歧定义清单自动转为裁决图——甲 / 乙（/ 丙）观点立牌（语义色顶线 + 方签学校名 + 副注 + 观点正文）→ 朱砂菱形汇流轴 → 「取」朱印裁决牌（暖纸底 + 取谁 + 理由）→ 狐橙短横旁批（为什么… / 本盘是否触发…）→ 狐橙空心「验」章校验条（另一说留作什么校验）；无「取谁」或不足两方时回退定义清单。
- 以旧金标 `examples/厚解读/07_紫微_厚解读.md` 重出 `examples/html/07_紫微.html`：5.3 / 5.4 / 5.5 三处「分歧一 / 二 / 三」均已渲染为分歧天平图（3 处图、多块观点立牌）。

### 标准固化 · 紫微报告最低标准
- `examples/html/07_紫微.html` 与 `examples/html/07_紫薇02样例.html` 定为**今后紫微术法产出的最低标准**，产出不得低于两份金标；规则写入 `CLAUDE.md` §5.5。
- `tests/render_coverage_test.py` 新增「紫微 金标最低标准」硬门：正文必须含 21 类必需图鉴/版式（`pn-ziwei`、`zw-gloss`、`zw-palaces`、`zw-huaflow`、`zw-flying`、`zw-geju`、`zw-daxian`、`zw-impact`、`zw-scores`、`zw-six`、`zw-skeleton`、`zw-gates`、`zw-actions`、`zw-years`、`zw-retro`、`zw-future`、`zw-board`/`zw-luopan`、`art-diverge`、`bh-summary`、`art-quote`、`art-note-line`），且严禁 `at-mosaic`、`at-dossiers`、`art-ledger--conditions`、`chart-cols`/`ch-grid`、`art-fallback` 通用兜底外观。
- **兜底零容忍**：`report_adapter._gate_structure` 加入 Art 审计硬门——出现 `art-fallback`、未覆盖顶层块、裸列表、裸表、代码残留即拒绝出报告（不落盘）；紫微额外禁止 `at-mosaic` / `at-dossiers` / `art-ledger` / `chart-cols` / `ch-grid` / `art-fallback`，并强制核心图鉴（`pn-ziwei`、`zw-gloss`、`zw-palaces`、`zw-huaflow`、`zw-flying`、`zw-geju`、`zw-daxian`、`zw-impact`）齐全。
- 新硬门当场抓出并修掉两处英文残留：`zw-anchors` 的 `NATAL/CHART/LUCK` 改为「先天 / 命盘 / 时运」；底稿「公司的 title」改为「公司的头衔」，并重出 `07_紫薇02样例.html`。两份金标在新硬门下均一次通过。

### 验证
- 重新生成 `workplace/report/紫微_坤造_甲申丙寅壬申辛丑.html`（走 `cast.py ziwei --report-from` 标准产线与 `fcfv --strict` 交付门，一次通过）；正文中三处模块已渲染为 `zw-anchors` / `zw-huain` / `zw-jixiang`，`at-mosaic` / `at-dossiers` 类已从正文消失；1.1 盘图已恢复 `figure.pn-ziwei`（12 宫 + 中宫火六局四化牌），读法／符号恢复旧版两栏定义清单。
- `doc_path_test` / `report_regression` / `render_coverage_test`（20 术）全部通过。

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
