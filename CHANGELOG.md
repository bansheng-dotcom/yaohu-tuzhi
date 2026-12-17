# CHANGELOG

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
