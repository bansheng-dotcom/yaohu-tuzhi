# 爻狐涂知 · yaohu-tuzhi

> 当前版本：**v1.28.0**（2026-12-25）｜更新日志见 [CHANGELOG.md](CHANGELOG.md)

中国传统术数占卜的一体化工程：**确定性起盘引擎** + **古籍术数语料库** + **案例库** + **结构化断卦流程**（四层证据来源 / 三级结论标注 / 双轨白话输出）。

> ⚠️ **免责声明**：本项目仅供传统文化研究与学习参考，所有占卜结论不构成任何现实决策依据，切勿用于医疗、投资、法律等重要事项。

## 仓库结构

| 目录 | 说明 |
| --- | --- |
| `爻狐涂知/` | 技能本体：起盘引擎、典籍检索、断卦规则、案例库、样板集、测试与评测（`SKILL.md` 总纲 + `docs/` 分术文档 + `references/` 速查层 + `examples/` 样板） |
| `国学czhengli/` | 古籍术数语料库（429 份干净 txt + 1490 则案例库，另有 `_去重备份/` 38 份），断卦「回溯原文佐证」的数据底座 |
| `workplace/` | 运行产物（底稿 / 报告 / 盘面骨架 / 案例 / 评测），不写入技能本体；云端由 `YAOHU_WORKPLACE` 指定 |
| `爻狐涂知技能升级方案.md` | 确定性架构升级方案（DET/STO/UND 三档 + 文件分层 + 依赖只向内） |

## 支持的术数

**有独立起盘引擎**（位于 `爻狐涂知/scripts/libs/pan/`，统一入口 `scripts/cast.py`）：

| 类别 | 引擎 |
| --- | --- |
| 命理 | 八字/四柱（`bazi.py` / `bazi_json.py`）、紫微斗数（`zhiwei.py` + 运限 `ziwei_horoscope.py` / 流年 `ziwei_liunian.py`）、合婚（`hehun.py`）、八字流年流月（`liunian.py` / `bazi_liunian.py`） |
| 三式 | 大六壬（`liuren.py`）、奇门遁甲（`qimen.py`）、太乙神数（`taiyi.py`） |
| 占卜 | 梅花易数（`meihua.py`）、六爻/纳甲（`liuyao.py` / `najia.py`）、小六壬（`xiaoliuren.py`）、金口诀（`jinkoujue.py`）、投资占验（`touzi.py`） |
| 星命 | 七政四余（`qizheng.py`） |
| 风水 | 风水/堪舆（`fengshui.py`） |
| 择日 | 择日/黄历（`zeri.py` + `lifa/almanac.py`：彭祖百忌、值神、宜忌等） |

共 13 个能独立起盘的术，另有 4 个纯文本断法（相术 / 天文占 / 测字 / 其他）、3 个派生盘（合婚 / 射覆 / 失物寻人，复用起盘术的字段组）。
代码按三段流水线分层：`lifa/`（历法·Det）→ `pan/`（排盘·Det）→ `judge/`（判断·Und/Int）→ `gate/`（质检），另有 `data/`（行情缓存/指标/回测）、`regress/`（独立交叉校验）、`util/`（案例检索/决策追踪/反馈/报告产线）、`engines/`（奇门/太乙内置引擎）。

**断卦质量双 gate**：排盘前 `gate/precheck.py` + 断卦后 `gate/review.py`（七项强制检查），配套 `judge/adversarial.py`（对抗性第二意见）、`util/trace.py`（决策追踪）、`util/feedback.py`（反馈契约）、`util/htmlpan.py`（可视化排盘）。

## 盘图渲染器

12 术盘图 + 1 张流年趋势曲线的渲染函数集中在 `爻狐涂知/scripts/libs/util/htmlpan.py`。报告端由
`util/report.py` 的 `_PAN_FUNCS` 按术名分派（现登记 11 术：梅花 / 六爻 / 奇门 / 大六壬 / 小六壬 /
金口诀 / 七政四余 / 择日 / 风水 / 太乙 / 紫微）：`pan_diagram(术, 盘面JSON)` 负责调渲染函数、
取出 `<body>` 片段、并把盘图 CSS 全部加 `.pan-diagram ` 前缀后返回 `{html, css}`；
八字盘图不在登记表内，用 `cast.py bazi --html` 单独导出整页样张。
术名没有对应渲染器时如实返回 `None`，不臆造图形。

| 术 | 渲染函数 | 盘面数据 | 版式要点 |
| --- | --- | --- | --- |
| 梅花易数 | `meihua_html` | 本卦 / 互卦 / 变卦 | 三卦并列，每爻粗墨线＋爻位序号，动爻转狐橙并标 ○/×，上下卦点线分隔，体用标签落在对应卦区 |
| 六爻纳甲 | `liuyao_html` | 装卦 / 本卦 / 变卦 / 动爻 | 爻位表：六神·六亲·干支·爻画，动爻加粗转色 |
| 八字 | `bazi_html` | 四柱 / 十神 / 神煞 / 刑冲 | 四柱干支大字号，配神煞·刑冲合害卡片 |
| 紫微斗数 | `zhiwei_html` | 十二宫 / 星曜 / 大限 | 十二宫贴纸卡网格，命宫·身宫狐橙描边高亮 |
| 奇门遁甲 | `qimen_html` | 时家奇门九宫 | 九宫格：宫名·八门·九星·八神·天地盘干 |
| 大六壬 | `liuren_html` | 三传 / 四课 / 天地盘 | 三传卡＋四课 2×2＋天地盘 12 列条（地盘作列位基准） |
| 小六壬 | `xiaoliuren_html` | 落宫 / 吉凶 / 断 | 六宫掌诀格（大安…空亡），落宫整格高亮 |
| 金口诀 | `jinkoujue_html` | 四位 / 用爻 / 五动三动 / 生克断 | 四位竖课（人元·贵神·将神·地分）＋用爻·旺相休囚·动象 |
| 七政四余 | `qizheng_html` | 七政 / 四余 / 十二宫 / 相位 | 十二宫星盘，星曜落宫带庙旺与吉凶色，相位与断语双栏 |
| 太乙神数 | `taiyi_html` | 主客算 / 太乙宫 / 二十八宿 | 主客算对比表＋太乙九宫格（太乙宫序，非洛书）＋主星三才 |
| 风水 | `fengshui_html` | 游年九星 / 煞气 | 洛书九宫（巽离坤／震中兑／艮坎乾），中宫放命卦与宅型，理煞·化解双栏 |
| 择日 | `zeri_html` | 建除 / 黄道 / 二十八宿 / 时辰 | 十二时辰格＋等级·综合评分·吉神·凶煞 |

**统一视觉**：全部复用同一套 token（`--ink / --fox / --jade / --line / --drop`），白底圆角卡＋硬投影＋点线分隔；动爻与用卦用狐橙 `#C9641E`，体卦与吉用青玉 `#2F7F6B`，凶用朱砂 `#C0392B`；表格与盘面数字启用 `tnum`，A4 打印时自动去掉投影。

**自包含与隔离**：盘图样式经 `_scoped_css()` 统一加 `.pan-diagram ` 前缀（当前 93 条规则）并剔除 `*` / `body` / `.wrap` 规则，嵌入报告不会污染正文；盘图 SVG 与图片来源均为内联或自绘，不依赖外部字体与图片。

## 快速开始

```bash
# 起盘（八字 / 紫微 / 七政）
python 爻狐涂知/scripts/cast.py bazi 2004 2 23 3 40 0 0
python 爻狐涂知/scripts/cast.py zhiwei 2004 2 23 3 0
python 爻狐涂知/scripts/cast.py qizheng --time "2004-02-23 03:40"

# 命理三术前事反推 / 事件级（八字·紫微·七政三通道独立，不融合）
python 爻狐涂知/scripts/cast.py events 2004 2 23 3 0 --lon 116 --future 2

# 投资占验（只出方向 / 时间窗 / 风险信号，不出买卖点）
python 爻狐涂知/scripts/cast.py touzi 600519 --market a --multi --with-data

# 六爻可视化卦图（写入当前工作区 workplace/report/）
python 爻狐涂知/scripts/cast.py liuyao --html

# 典籍检索（段落 ID 全文检索 + 原样复核，纯离线）
python 爻狐涂知/scripts/classical_search.py --build-index
python 爻狐涂知/scripts/classical_search.py --search 伤官佩印 --book 子平真诠 --limit 5
python 爻狐涂知/scripts/classical_search.py --passage-id 三命通会:1009

# 案例语义检索（TF-IDF + 字符 n-gram，纯离线）
python 爻狐涂知/scripts/libs/util/case_search.py "求财" 六爻 3

# 回归测试
python 爻狐涂知/tests/regression_test.py

# 守护类校验（路径 / 盘面清单 / 报告五率）
python 爻狐涂知/tests/doc_path_test.py
python 爻狐涂知/tests/pan_manifest_test.py
python 爻狐涂知/tests/fcfv_test.py "爻狐涂知/examples/厚解读/01_六爻_厚解读.md" --strict
```

## 运行产物（本地 / Trae 云端）

所有由技能自行决定位置的新产出统一写入当前工作区的 Workplace，不写入 `爻狐涂知/` 技能本体：底稿在 `workplace/drafts/`，报告与单独盘图在 `workplace/report/`，盘面骨架在 `workplace/manifest/`，新案例与反馈、追踪、后验记录在 `workplace/cases/`，评测产物在 `workplace/bench/`，知识图谱重建产物在 `workplace/data/`。

Trae 云端将环境变量 `YAOHU_WORKPLACE` 指向当前工作区可写的 Workplace 精确目录即可；无需保留任何本机盘符。相对输出路径按上述类别归档，显式绝对输出路径仍按调用方指定位置写出。技能自带样例、金标案例和静态语料仍留在原资源目录，只读使用。

## 语料库（国学czhengli/）

古籍术数原文语料，是断卦「回溯原文佐证」的数据底座：

- `txt/`（429 份干净 txt，命名 `[术数]/[易藏]/[道藏]/[其他] 书名.txt`；另有 38 份繁简重复备份在 `_去重备份/`）
- `txt/案例库/`（1490 则占验案例 `.md`，按术分类：六爻 381 / 大六壬 757 / 天文占 120 / 奇门 117 / 梅花 79 / 八字·紫微 33 / 太乙 1 / 小六壬 1，另 1 份取象速记）

## 案例库与评测

- **案例库**：1490 则，见 `国学czhengli/txt/案例库/`，语义检索走 `scripts/libs/util/case_search.py`
- **测试**：`tests/` 共 41 个脚本（另 `tests/event_backtest/` 5 个回测脚本）。当前实测：回归 **342 项全过**；文档路径守护 1 项全过；架构测试 4 项中 3 项通过，`pan→judge` 内联断卦债务现 20 处、超登记基线 1 处（待拆分，见「工程化差距与问题清单」）
- **紫微对照**：108 命例与独立实现对照校验，见 `bench/ziwei_crosscheck.py`
- **能力边界**：MingLi-Bench 160 题评测，有信号组（健康/事业/财运/家庭/婚姻）与无信号组（学业/性格/外貌）已在 `SKILL.md` 标注

## 详细文档

| 文档 | 说明 |
| --- | --- |
| `爻狐涂知/SKILL.md` | 技能总纲（路由 → 选术 → 起盘 → 分层断卦 → 质检完整流程） |
| `爻狐涂知/docs/` | 17 份分术文档（起盘命令 / 断卦流程 / 排盘自检 / 输出格式）+ 规则表与解读层标准 |
| `爻狐涂知/references/` | 结构化速查层（紫微庙旺四化 / 奇门格局 / 六爻用神 / 射覆画像 / 术语百科等） |
| `爻狐涂知/examples/` | 样板集：`厚解读/` 20 份厚解读成稿、`*_FCFV样例.md` 16 份盘面填满样例、`html/` 20 份渲染样张（均只读） |

## 免责声明

本项目为传统文化研究工具，占卜结果仅供参考，不构成医疗、投资、法律等任何现实决策建议。


