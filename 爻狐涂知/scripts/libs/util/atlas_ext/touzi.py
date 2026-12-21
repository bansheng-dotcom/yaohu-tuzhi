# -*- coding: utf-8 -*-
"""投资占验 专属图鉴扩展（v2）。

统一题头 .tz-cap + 墨线框 .tz-panel；重设计盘图题头、盘图读法图例三行、
七术像什么、六爻全量表、梅花全量表、盘面影响总表（F 编号，六档程度五色）、
六爻盘面要点、五档时间窗矩阵、主判定案、两次试排分歧、取谁三理由、
逐术分述、六术落点、分歧各看哪一维、加权合成三步、为什么这样取、
另一说校验点、两说并列、静卦三看、必须并列两点、一周三段节奏、
方向断语、风险断语、数据交叉验证、应期观察节点、三个判断口径、应期边界、
术数能答三件事、不能答四件事、趋吉看什么、避凶别做什么、板块五行、
术语小抄/术语表、边界六条、今日一小步三行纸；
清理 def-list / art-ledger（含 --conditions）/ art-compare / why / at-options /
zw-impact / div.tb 残留。只断方向倾向、时间窗与风险信号，不出操作动作。
"""
import re
from bs4 import BeautifulSoup
from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_foot)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 12 投资占验：v2 专属图鉴（仅投资占验注入） ===== */

/* —— 统一题头（.tz-cap） —— */
body .tz-cap{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
 padding:2.2mm 4mm 1.6mm;background:#FCFBF8;border-bottom:.5pt solid var(--line);
 text-align:left;margin:0}
body .tz-cap b{display:inline-flex;align-items:center;gap:1.8mm;
 font-family:var(--serif);font-size:9.6pt;font-weight:700;letter-spacing:.12em;
 color:var(--ink);line-height:1.4}
body .tz-cap b::before{content:"";flex:0 0 auto;width:1.6mm;height:1.6mm;background:var(--fox)}
body .tz-cap span{font-family:var(--sans);font-size:5.8pt;font-weight:700;letter-spacing:.06em;
 color:var(--faint);line-height:1.5;text-align:right}

/* —— 统一图鉴框（.tz-panel） —— */
body .tz-panel{margin:3mm 0 5.6mm;padding:0;background:#fff;
 border:.5pt solid var(--line2);border-top:1pt solid var(--ink);border-bottom:1pt solid var(--ink);
 overflow:hidden}
body .tz-panel>.tz-cap{grid-column:1/-1}

/* —— 0.1 盘图（figure.pan-card.tz-pan） —— */
body .tz-pan{margin:3mm 0 4.4mm;padding:0;background:#fff;
 border:.5pt solid var(--line2);border-top:1pt solid var(--ink);border-bottom:1pt solid var(--ink);
 overflow:hidden}
body .tz-pan .pan-cap.tz-cap{display:flex!important;align-items:baseline;justify-content:space-between;
 gap:3mm;margin:0!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;
 border-top:0!important;border-bottom:.5pt solid var(--line)!important}
body .tz-pan .pan-cap.tz-cap::before{content:none;width:0;height:0}
body .tz-pan .pan-cap.tz-cap b{display:inline-flex;align-items:center;gap:1.8mm;
 font-family:var(--serif);font-size:9.6pt;font-weight:700;letter-spacing:.12em;color:var(--ink);line-height:1.4}
body .tz-pan .pan-cap.tz-cap b::before{content:"";flex:0 0 auto;width:1.6mm;height:1.6mm;background:var(--fox)}
body .tz-pan .pan-cap.tz-cap span{font-family:var(--sans);font-size:5.8pt;font-weight:700;
 letter-spacing:.06em;color:var(--faint);line-height:1.5;text-align:right}

/* —— 既有专属图鉴统一题头落位（原容器内容齐边，题头同步齐边不成色带） —— */
body .tz-meta>.tz-cap,body .tz-windows>.tz-cap,body .tz-trials>.tz-cap,
body .tz-six>.tz-cap,body .tz-says>.tz-cap,body .tz-risks>.tz-cap,
body .tz-verify>.tz-cap,body .tz-nodes>.tz-cap,body .tz-qa>.tz-cap,
body .tz-lines>.tz-cap,body .tz-meihua>.tz-cap,body .tz-sector>.tz-cap{
 grid-column:1/-1;padding:2.2mm 0 1.6mm;background:transparent}
body .tz-gloss>.tz-cap{grid-column:1/-1}
body .tz-lines,body .tz-meihua,body .tz-sector{border-top:1pt solid var(--ink);
 border-bottom:1pt solid var(--ink);border-left:.5pt solid var(--line2);border-right:.5pt solid var(--line2)}
body .tz-mtc,body .tz-win,body .tz-tr,body .tz-sixc,body .tz-say,
body .tz-risk,body .tz-vf,body .tz-node,body .tz-qac{border-top:1pt solid var(--ink)}
body .tz-windows>.tz-win:last-child{grid-column:1/-1}
body .tz-nodes>.tz-node:last-child{grid-column:1/-1}
body .tz-gloss{padding:0;border-top:1pt solid var(--ink);border-bottom:1pt solid var(--ink);
 border-left:.5pt solid var(--line2);border-right:.5pt solid var(--line2)}
body .tz-gloss .tz-gl{padding:1.5mm 4mm}
body .at-gloss{border-top:1pt solid var(--ink);border-bottom:1pt solid var(--ink);
 border-left:.5pt solid var(--line2);border-right:.5pt solid var(--line2)}
body .at-gloss .atg-item{padding:2.6mm 4mm}

/* —— 1.1 盘图读法图例（.tz-legend） —— */
body .tz-legend.tz-panel{display:flex;flex-direction:column}
body .tz-lg{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:3mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-lg:last-child{border-bottom:0}
body .tz-lg-k{display:flex;align-items:center;gap:1.6mm;font-family:var(--serif);
 font-size:10.2pt;font-weight:700;letter-spacing:.08em;color:var(--fox-deep);line-height:1.5}
body .tz-lg-k::before{content:"";flex:0 0 auto;width:2mm;height:2mm;background:var(--fox)}
body .tz-lg-v{margin:0;font-family:var(--serif);font-size:8.7pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-lg-v b{color:var(--ink)}

/* —— 1.2 六爻盘面要点（.tz-facts） —— */
body .tz-facts.tz-panel{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .tz-fact{display:flex;flex-direction:column;gap:.9mm;min-width:0;
 padding:2.8mm 4mm;background:#fff}
body .tz-fact.wide{grid-column:1/-1}
body .tz-fact-k{font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.12em;
 color:var(--fox-deep)}
body .tz-fact-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.74;color:var(--ink2)}
body .tz-fact-v b{color:var(--ink)}

/* —— 1.4 盘面影响总表（.tz-impact） —— */
body .tz-impact{display:flex;flex-direction:column}
body details.imp-more>.tz-impact{margin:2mm 0 0;border-top:0}
body .tzi-spectrum{padding:3mm 4mm 2.4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tzi-spec-top{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
 flex-wrap:wrap;padding-bottom:1.8mm}
body .tzi-spec-top b{font-family:var(--serif);font-size:10.2pt;font-weight:700;
 letter-spacing:.06em;color:var(--ink);line-height:1.4}
body .tzi-spec-top span{font-family:var(--sans);font-size:6.4pt;font-weight:700;
 letter-spacing:.06em;color:var(--muted)}
body .tzi-bar{display:flex;gap:1.2mm;height:2.6mm}
body .tzi-bar>i{display:block;height:100%;min-width:1mm}
body .tzi-bar>.tzi-dec{background:var(--fox-deep)}
body .tzi-bar>.tzi-fix{background:var(--jade-deep)}
body .tzi-bar>.tzi-img{background:var(--blue)}
body .tzi-bar>.tzi-tick{background:var(--line2)}
body .tzi-legend{display:flex;flex-wrap:wrap;gap:1.4mm 4.4mm;padding-top:1.8mm}
body .tzi-legend>span{display:inline-flex;align-items:center;gap:1.2mm;font-family:var(--sans);
 font-size:6.6pt;font-weight:700;letter-spacing:.04em;color:var(--muted);line-height:1.5}
body .tzi-legend>span>i{display:inline-block;width:1.8mm;height:1.8mm;background:var(--line2)}
body .tzi-legend>span.tzi-dec>i{background:var(--fox-deep)}
body .tzi-legend>span.tzi-fix>i{background:var(--jade-deep)}
body .tzi-legend>span.tzi-img>i{background:var(--blue)}
body .tzi-legend>span.tzi-tick>i{background:var(--line2)}
body .tzi-legend b{font-family:var(--num);font-size:6.8pt;color:var(--ink)}
body .tzi-group{display:flex;flex-direction:column}
body .tzi-group-h{display:flex;align-items:baseline;gap:1mm;padding:2mm 4mm 1.4mm;
 background:#FCFBF8;border-top:.5pt solid var(--line2);border-bottom:.5pt solid var(--line)}
body .tzi-spectrum+.tzi-group>.tzi-group-h{border-top:0}
body .tzi-group-h b{font-family:var(--serif);font-size:8.8pt;font-weight:700;
 letter-spacing:.08em;color:var(--ink);line-height:1.4}
body .tzi-group-h span{font-family:var(--sans);font-size:6.4pt;font-weight:700;
 letter-spacing:.04em;color:var(--muted)}
body .tzi-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .tzi-card{background:#fff;min-width:0;padding:2.4mm 3.4mm 2.6mm;border-top:1pt solid var(--line2)}
body .tzi-card.tzi-dec{border-top-color:var(--fox-deep)}
body .tzi-card.tzi-fix{border-top-color:var(--jade-deep)}
body .tzi-card.tzi-img{border-top-color:var(--blue)}
body .tzi-card.tzi-tick{border-top-color:var(--line2)}
body .tzi-card header{display:flex;align-items:baseline;justify-content:space-between;
 gap:2mm;padding-bottom:1mm}
body .tzi-no{font-family:var(--num);font-size:7pt;font-weight:700;letter-spacing:.04em;
 color:var(--fox-deep);line-height:1.5}
body .tzi-tag{font-family:var(--sans);font-size:5.8pt;font-weight:700;letter-spacing:.08em;
 color:var(--muted);padding:.1mm 1.2mm;border:.5pt solid var(--line2);line-height:1.5;white-space:nowrap}
body .tzi-card h5{margin:0 0 .8mm;font-family:var(--serif);font-size:10pt;font-weight:700;
 line-height:1.42;color:var(--ink)}
body .tzi-val{display:block;padding-bottom:1mm;border-bottom:.5pt dotted var(--line2);
 font-size:7.2pt;font-weight:600;line-height:1.6;color:var(--ink2);overflow-wrap:anywhere}
body .tzi-desc{margin:1mm 0 0;font-size:7.2pt;line-height:1.66;color:var(--muted)}

/* —— 2.2 主判定案（.tz-rulings） —— */
body .tz-rulings.tz-panel{display:flex;flex-direction:column}
body .tz-rl{display:grid;grid-template-columns:11mm minmax(0,1fr);gap:0 2mm;align-items:baseline;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-rl:last-child{border-bottom:0}
body .tz-rl-no{font-family:var(--num);font-size:7.2pt;font-weight:700;letter-spacing:.04em;
 color:var(--fox-deep);line-height:1.9}
body .tz-rl-v{font-family:var(--serif);font-size:8.6pt;font-weight:600;line-height:1.78;color:var(--ink2)}
body .tz-rl-v b{color:var(--ink)}

/* —— 2.4 取谁的三个理由（.tz-reasons） —— */
body .tz-reasons.tz-panel{display:flex;flex-direction:column}
body .tz-rs{display:grid;grid-template-columns:11mm minmax(0,1fr);gap:0 2mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-rs:last-child{border-bottom:0}
body .tz-rs-no{font-family:var(--num);font-size:7.2pt;font-weight:700;letter-spacing:.04em;
 color:var(--fox-deep);line-height:1.9}
body .tz-rs-k{display:block;font-family:var(--serif);font-size:9.8pt;font-weight:700;
 line-height:1.5;color:var(--ink);margin-bottom:.8mm}
body .tz-rs-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-rs-v b{color:var(--ink)}

/* —— 3.1 本档逐术分述（.tz-streams） —— */
body .tz-streams.tz-panel{display:flex;flex-direction:column}
body .tz-st{display:grid;grid-template-columns:28mm minmax(0,1fr);gap:0 3.4mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-st:last-child{border-bottom:0}
body .tz-st header{display:flex;flex-direction:column;gap:.6mm}
body .tz-st header i{font-style:normal;font-family:var(--num);font-size:6.4pt;font-weight:700;
 letter-spacing:.04em;color:var(--fox-deep);line-height:1.5}
body .tz-st header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;
 line-height:1.45;color:var(--ink)}
body .tz-st p{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-st p b{color:var(--ink)}

/* —— 4.2 六术各看哪一维（.tz-views） —— */
body .tz-views.tz-panel{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .tz-vw{min-width:0;padding:2.8mm 4mm 3mm;background:#fff}
body .tz-vw-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;margin-bottom:1.2mm;
 border-bottom:.5pt solid var(--line)}
body .tz-vw-no{font-family:var(--num);font-size:6.8pt;font-weight:700;letter-spacing:.04em;
 color:var(--fox-deep)}
body .tz-vw-h b{font-family:var(--serif);font-size:9.6pt;font-weight:700;line-height:1.5;color:var(--ink)}
body .tz-vw-v{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.76;color:var(--ink2)}
body .tz-vw-v b{color:var(--ink)}

/* —— 4.3 / 4.4 加权合成与为什么（.tz-formula / .tz-rationale） —— */
body .tz-formula.tz-panel,body .tz-rationale.tz-panel{display:flex;flex-direction:column}
body .tz-fm,body .tz-ra{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:0 3mm;
 align-items:start;padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-fm:last-child,body .tz-ra:last-child{border-bottom:0}
body .tz-fm-no,body .tz-ra-no{font-family:var(--num);font-size:7.2pt;font-weight:700;
 color:var(--fox-deep);line-height:1.9}
body .tz-fm-b,body .tz-ra-b{min-width:0}
body .tz-fm-k,body .tz-ra-k{display:block;font-family:var(--serif);font-size:9.8pt;
 font-weight:700;line-height:1.5;color:var(--ink);margin-bottom:.8mm}
body .tz-fm-v,body .tz-ra-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-fm-v b,body .tz-ra-v b{color:var(--ink)}

/* —— 4.5 另一说留作什么校验（.tz-checkpoints） —— */
body .tz-checkpoints.tz-panel{display:flex;flex-direction:column}
body .tz-cp{display:grid;grid-template-columns:9mm minmax(0,1fr);gap:0 3.4mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-cp:last-child{border-bottom:0}
body .tz-cp-seal{display:inline-flex;align-items:center;justify-content:center;width:6.6mm;
 height:6.6mm;margin-top:.4mm;border:1pt solid var(--jade-deep);color:var(--jade-deep);
 font-family:var(--serif);font-size:9.6pt;font-weight:700;line-height:1}
body .tz-cp-b{min-width:0}
body .tz-cp-k{display:block;font-family:var(--serif);font-size:9.8pt;font-weight:700;
 line-height:1.5;color:var(--ink);margin-bottom:.8mm}
body .tz-cp-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-cp-v b{color:var(--ink)}

/* —— 5.2 两说并列（.tz-two） —— */
body .tz-two.tz-panel{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .tz-tw{min-width:0;padding:2.8mm 4mm 3mm;background:#fff}
body .tz-tw-h{padding-bottom:1.1mm;margin-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
body .tz-tw-h b{font-family:var(--serif);font-size:10.4pt;font-weight:700;line-height:1.45;color:var(--fox-deep)}
body .tz-tw+.tz-tw .tz-tw-h b{color:var(--ochre)}
body .tz-tw-f{display:grid;grid-template-columns:20mm minmax(0,1fr);gap:2.4mm;align-items:baseline;
 padding:1.3mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.9pt;line-height:1.68;color:var(--ink2)}
body .tz-tw-f:last-child{border-bottom:0}
body .tz-tw-f i{font-style:normal;font-family:var(--sans);font-size:5.8pt;font-weight:700;
 letter-spacing:.08em;color:var(--faint)}
body .tz-tw-f span b{color:var(--ink)}

/* —— 5.4 静卦三看（.tz-triad） —— */
body .tz-triad.tz-panel{display:flex;flex-direction:column}
body .tz-td{display:grid;grid-template-columns:20mm minmax(0,1fr);gap:3mm;align-items:baseline;
 padding:2.6mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-td:last-child{border-bottom:0}
body .tz-td-k{font-family:var(--serif);font-size:10pt;font-weight:700;letter-spacing:.06em;
 color:var(--fox-deep);line-height:1.5}
body .tz-td-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.76;color:var(--ink2)}
body .tz-td-v b{color:var(--ink)}

/* —— 5.6 必须并列的两点（.tz-caveats） —— */
body .tz-caveats.tz-panel{display:flex;flex-direction:column}
body .tz-cv{display:grid;grid-template-columns:11mm minmax(0,1fr);gap:0 2mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-cv:last-child{border-bottom:0}
body .tz-cv-no{font-family:var(--num);font-size:7.2pt;font-weight:700;color:var(--fox-deep);line-height:1.9}
body .tz-cv-k{display:block;font-family:var(--serif);font-size:9.8pt;font-weight:700;
 line-height:1.5;color:var(--ink);margin-bottom:.8mm}
body .tz-cv-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-cv-v b{color:var(--ink)}

/* —— 5.7 一周的三段节奏（.tz-phases） —— */
body .tz-phases.tz-panel{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .tz-ph{min-width:0;padding:2.8mm 4mm 3mm;background:#fff}
body .tz-ph-no{display:block;font-family:var(--num);font-size:6.8pt;font-weight:700;
 letter-spacing:.06em;color:var(--fox-deep);line-height:1.5}
body .tz-ph-k{display:block;margin:1mm 0 1.2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line);
 font-family:var(--serif);font-size:10.4pt;font-weight:700;line-height:1.42;color:var(--ink)}
body .tz-ph-v{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.76;color:var(--ink2)}
body .tz-ph-v b{color:var(--ink)}

/* —— 8.2 三个判断口径（.tz-rules） —— */
body .tz-rules.tz-panel{display:flex;flex-direction:column}
body .tz-ru{display:grid;grid-template-columns:10mm minmax(0,1fr);gap:0 2.4mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-ru:last-child{border-bottom:0}
body .tz-ru-no{grid-column:1;grid-row:1/span 2;font-family:var(--num);font-size:7.2pt;
 font-weight:700;color:var(--fox-deep);line-height:1.9}
body .tz-ru-k{grid-column:2;font-family:var(--serif);font-size:9.8pt;font-weight:700;
 line-height:1.5;color:var(--ink);margin-bottom:.8mm}
body .tz-ru-v{grid-column:2;margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-ru-v b{color:var(--ink)}

/* —— 8.3 应期的边界（.tz-limits） —— */
body .tz-limits.tz-panel{display:flex;flex-direction:column}
body .tz-lm{display:grid;grid-template-columns:11mm minmax(0,1fr);gap:0 2mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-lm:last-child{border-bottom:0}
body .tz-lm-no{font-family:var(--num);font-size:7.2pt;font-weight:700;color:var(--ochre);line-height:1.9}
body .tz-lm-k{display:block;font-family:var(--serif);font-size:9.8pt;font-weight:700;
 line-height:1.5;color:var(--ink);margin-bottom:.8mm}
body .tz-lm-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-lm-v b{color:var(--ink)}

/* —— 9.2 术数不能回答的四件事（.tz-cant） —— */
body .tz-cant.tz-panel{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .tz-can{min-width:0;padding:2.8mm 4mm 3mm;background:#fff}
body .tz-can-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;margin-bottom:1.1mm;
 border-bottom:.5pt solid var(--line)}
body .tz-can-no{font-family:var(--num);font-size:6.8pt;font-weight:700;letter-spacing:.04em;
 color:var(--cinnabar)}
body .tz-can-h b{font-family:var(--serif);font-size:10.2pt;font-weight:700;line-height:1.45;color:var(--ink)}
body .tz-can p{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.76;color:var(--ink2)}
body .tz-can p b{color:var(--ink)}

/* —— 今日一小步 · 三行纸（.tz-steps） —— */
body .tz-steps.tz-panel{display:flex;flex-direction:column}
body .tz-step{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:0 3mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .tz-step-no{font-family:var(--num);font-size:7.4pt;font-weight:700;letter-spacing:.04em;
 color:var(--fox-deep);line-height:1.9}
body .tz-step-b>b{display:block;font-family:var(--serif);font-size:10pt;font-weight:700;
 line-height:1.5;color:var(--fox-deep);margin-bottom:.7mm}
body .tz-step-b p{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-step-b p b{color:var(--ink)}
body .tz-steps-note{padding:2.8mm 4mm 3mm;background:#FCFBF8;border-top:.5pt solid var(--line2)}
body .tz-steps-note>b{display:inline-flex;align-items:center;gap:1.6mm;font-family:var(--serif);
 font-size:9.4pt;font-weight:700;letter-spacing:.06em;color:var(--ink);line-height:1.5}
body .tz-steps-note>b::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--fox)}
body .tz-steps-note p{margin:1mm 0 0;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .tz-steps-note p b{color:var(--ink)}

/* —— 空白格清零：多列网格改弹性铺满，末行不留空格 —— */
body .tz-meta{display:flex!important;flex-wrap:wrap;align-items:stretch;gap:4.4mm 5mm}
body .tz-meta>.tz-cap{flex:0 0 100%}
body .tz-meta>.tz-mtc{flex:1 1 calc(25% - 3.75mm);min-width:0}
body .tzi-grid{display:flex!important;flex-wrap:wrap;align-items:stretch;gap:1px!important;background:var(--line)}
body .tzi-grid>.tzi-card{flex:1 1 calc(33.333% - 1px);min-width:0}
body .tz-trials{display:flex!important;flex-wrap:wrap;align-items:stretch;gap:4.4mm 5mm}
body .tz-trials>.tz-cap{flex:0 0 100%}
body .tz-trials>.tz-tr{flex:1 1 calc(33.333% - 3.34mm);min-width:0}
body .tz-six{display:flex!important;flex-wrap:wrap;align-items:stretch;gap:5.6mm 7mm}
body .tz-six>.tz-cap{flex:0 0 100%}
body .tz-six>.tz-sixc{flex:1 1 calc(50% - 3.5mm);min-width:0}
body .tz-sec-rows{display:flex!important;flex-wrap:wrap;align-items:stretch;gap:0 7mm}
body .tz-sec-rows>.tz-sec-row{flex:1 1 calc(50% - 3.5mm);min-width:0}

/* —— 窄屏：只重排，不隐藏 —— */
@media screen and (max-width:760px){
 body .tz-cap{flex-wrap:wrap;gap:.8mm 3mm;padding:2mm 3mm 1.4mm}
 body .tz-cap span{text-align:left}
 body .tz-facts.tz-panel,body .tz-views.tz-panel,body .tz-two.tz-panel,
 body .tz-cant.tz-panel,body .tz-phases.tz-panel{grid-template-columns:1fr}
 body .tz-meta>.tz-mtc{flex-basis:calc(50% - 2.5mm)}
 body .tzi-grid>.tzi-card{flex-basis:calc(50% - 1px)}
 body .tz-trials>.tz-tr,body .tz-six>.tz-sixc{flex-basis:100%}
 body .tz-sec-rows>.tz-sec-row{flex-basis:100%}
 body .tz-lg,body .tz-st{grid-template-columns:1fr;gap:1.2mm}
 body .tz-tw-f{grid-template-columns:16mm minmax(0,1fr)}
 body .tz-td{grid-template-columns:16mm minmax(0,1fr);gap:2mm}
 body .tz-pan .pan-cap.tz-cap{flex-wrap:wrap;gap:.8mm 3mm}
 body .tz-pan .pan-cap.tz-cap span{text-align:left}
}
@media screen and (max-width:520px){
 body .tzi-grid>.tzi-card{flex-basis:100%}
 body .tz-meta>.tz-mtc{flex-basis:100%}
}
"""

_ZWI_MAP = {
    "zw-impact": "tz-impact",
    "zwi-spectrum": "tzi-spectrum", "zwi-spec-top": "tzi-spec-top",
    "zwi-bar": "tzi-bar", "zwi-legend": "tzi-legend",
    "zwi-group": "tzi-group", "zwi-group-h": "tzi-group-h",
    "zwi-grid": "tzi-grid", "zwi-card": "tzi-card",
    "zwi-no": "tzi-no", "zwi-tag": "tzi-tag",
    "zwi-val": "tzi-val", "zwi-desc": "tzi-desc",
}
_ZWI_TONE = {"foxt": "tzi-dec", "jade": "tzi-fix", "blue": "tzi-img", "mute": "tzi-tick"}


def _key_of(el):
    h = el.find_previous(["h2", "h3"])
    if h is None:
        return ""
    t = h.get_text(" ", strip=True)
    m = re.match(r"^\s*(\d+\.\d+)", t)
    return m.group(1) if m else t


def _rows(dl):
    out = []
    for r in dl.select(".def-row"):
        k = txt(r.select_one(".def-k"))
        v_el = r.select_one(".def-v")
        v = inner(v_el) if v_el is not None else ""
        if k or v:
            out.append((k, v))
    return out


def _ledger_items(led):
    out = []
    for li in led.select(".art-li"):
        no = txt(li.select_one(".art-li-no"))
        main = li.select_one(".art-li-main")
        title, body = "", ""
        if main is not None:
            k_el = main.select_one(".art-li-k")
            if k_el is not None:
                for tg in list(k_el.select(".art-tag")):
                    tg.decompose()
                title = txt(k_el)
            v_el = main.select_one(".art-li-v")
            body = inner(v_el) if v_el is not None else inner(main)
        out.append((no, title, body))
    return out


def _zz(no, i):
    return esc(no) if no else "%02d" % i


def _panel(html):
    return soup_of(html)


def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    def _cap(el, title, sub):
        cap(el, title, sub, "tz-cap")

    # ---- 0) 盘图：加 tz-pan、图题换专属题头 ----
    fig = soup.select_one("figure.pan-card")
    metrics = {}
    if fig is not None:
        cls = list(fig.get("class") or [])
        if "tz-pan" not in cls:
            fig["class"] = cls + ["tz-pan"]
        for m in fig.select(".tz-metric"):
            lab = txt(m.find("span"))
            val = txt(m.find("b"))
            if lab and val:
                metrics[lab] = val
        pc = fig.select_one(".pan-cap")
        if pc is not None:
            orig = txt(pc) or "盘面"
            pc["class"] = ["pan-cap", "tz-cap"]
            pc.clear()
            piece_html = (f'<b>{esc(orig)}</b>'
                          '<span>主判盘 · 六爻 × 梅花 · 五档时间轴与观察节点</span>')
            for piece in list(BeautifulSoup(piece_html, "html.parser").contents):
                pc.append(piece)

    # ---- 1) 1.1 图例三行：读法 / 符号 / 本术要点 ----
    first_dl = soup.select_one("div.def-list")
    if first_dl is not None:
        rows = _rows(first_dl)
        cards = []
        for k, v in rows:
            cards.append(f'<article class="tz-lg"><span class="tz-lg-k">{esc(k)}</span>'
                         f'<p class="tz-lg-v">{v}</p></article>')
        if not any(k == "本术要点" for k, _ in rows):
            bits = []
            for lab in ("方向", "评级", "强度"):
                if metrics.get(lab):
                    bits.append(f"{lab}＝{metrics[lab]}")
            lead = ("；".join(bits) + "。") if bits else ""
            tip = (lead + "五档一档一卦、互不一致本身就是结论；"
                   "本术只断方向倾向、时间窗与风险信号，不出价位、幅度与操作动作。")
            cards.append('<article class="tz-lg"><span class="tz-lg-k">本术要点</span>'
                         f'<p class="tz-lg-v">{esc(tip)}</p></article>')
        new = _panel('<div class="tz-legend tz-panel"><div class="tz-cap"><b>盘图读法</b>'
                     '<span>读法 · 符号 · 本术要点 —— 六爻与梅花双盘怎么看</span></div>'
                     + "".join(cards) + '</div>')
        if new is not None:
            first_dl.replace_with(new)

    # ---- 2) 既有专属组件统一题头 ----
    for sel, title, sub in [
        (".tz-meta", "七术像什么", "把术语翻成人话 —— 各术像什么、它在回答什么"),
        (".tz-lines", "六爻全量表", "六神 · 爻位爻画 · 六亲干支 · 世应标记 · 盘面读法"),
        (".tz-meihua", "梅花全量表", "本卦 → 变卦 · 互卦 · 动爻 · 体用 · 卦气"),
        (".tz-windows", "五档时间窗矩阵", "3日 · 5日 · 10日 · 1月 · 3月 —— 逐档方向、评级、置信与关键节点"),
        (".tz-trials", "两次试排的盘面分歧", "单窗盘（主判）与多窗盘对照 —— 差在哪、为什么不藏"),
        (".tz-six", "六术各自落点", "负责档位 · 本盘实值 · 方向 —— 分工加权而非少数服从多数"),
        (".tz-says", "方向断语", "每条三件齐：断语 · 依据 · 置信"),
        (".tz-risks", "风险信号断语", "风险信号 · 等级 · 现实形态 —— 只提示留意，不给操作"),
        (".tz-verify", "数据交叉验证", "术数侧与数据侧对照 —— 一致 / 中性 / 冲突"),
        (".tz-nodes", "应期观察节点", "按日观察刻度 —— 到点看信号有没有兑现，不是行动日期"),
        (".tz-qa", "术数能回答的三件事", "方向倾向 · 主要风险 · 适配持有期"),
        (".tz-sector", "板块五行", "只作倾向 —— 归行有分歧时并列不择一"),
        (".tz-gloss", "术语表", "把盘面术语翻成人话"),
        (".at-gloss", "术语小抄", "动爻 · 体用 · 互卦 · 变卦 · 用神 · 妻财 —— 本盘即时释义"),
    ]:
        _cap(soup.select_one(sel), title, sub)

    # 清理旧嵌套 b
    for b in list(soup.select(".tz-mtc > b > b, .tz-tr > header > b > b")):
        b.unwrap()

    # ---- 3) 1.4 盘面影响总表：zw-impact → tz-impact ----
    for imp in list(soup.select(".zw-impact")):
        in_details = imp.find_parent("details") is not None
        spec = imp.select_one(".zwi-spec-top span")
        spec_txt = txt(spec) if spec is not None else ""
        for node in [imp] + list(imp.find_all(True)):
            old = node.get("class") or []
            nc = []
            for c in old:
                if c in _ZWI_MAP:
                    nc.append(_ZWI_MAP[c])
                elif c in _ZWI_TONE:
                    nc.append(_ZWI_TONE[c])
                elif c in ("art-derived", "art-block"):
                    continue
                else:
                    nc.append(c)
            if nc:
                node["class"] = nc
        imp["class"] = [c for c in (imp.get("class") or []) if c != "tz-impact"] + ["tz-impact", "tz-panel"]
        if in_details:
            _cap(imp, "余项与自检", spec_txt or "应期刻度 · 取象补充与自检记录")
        else:
            _cap(imp, "盘面影响总表", spec_txt or "盘面因素 · 按决定力分层")

    # ---- 4) 其余 def-list 分章节转专属组件 ----
    for dl in list(soup.select("div.def-list")):
        cls = list(dl.get("class") or [])
        key = _key_of(dl)
        rows = _rows(dl)
        if not rows:
            continue
        new = None
        if "bound" in cls:
            items = "".join(
                '<article class="tz-bd"><span class="tz-bd-mark">界</span>'
                f'<div class="tz-bd-b"><b>{esc(k)}</b><p>{v}</p></div></article>'
                for k, v in rows)
            new = _panel('<div class="tz-bound tz-panel"><div class="tz-cap"><b>边界</b>'
                         '<span>不能往哪推断 —— 六条不越界</span></div>' + items + '</div>')
        elif key.startswith("1.2"):
            cards = []
            for i, (k, v) in enumerate(rows):
                extra = " wide" if i == 0 else ""
                cards.append(f'<article class="tz-fact{extra}">'
                             f'<span class="tz-fact-k">{esc(k)}</span>'
                             f'<p class="tz-fact-v">{v}</p></article>')
            new = _panel('<div class="tz-facts tz-panel"><div class="tz-cap"><b>六爻盘面要点</b>'
                         '<span>宫位 · 用神 · 世应 · 六爻评分 · 卦体属性</span></div>'
                         + "".join(cards) + '</div>')
        elif key.startswith("2.4"):
            items = []
            for i, (k, v) in enumerate(rows, 1):
                tt = "" if k in ("·", "•", "-", "") else f'<b class="tz-rs-k">{esc(k)}</b>'
                items.append(f'<article class="tz-rs"><span class="tz-rs-no">{i:02d}</span>'
                             f'<div class="tz-rs-b">{tt}<p class="tz-rs-v">{v}</p></div></article>')
            new = _panel('<div class="tz-reasons tz-panel"><div class="tz-cap"><b>取谁的三个理由</b>'
                         '<span>跨尺度纪律 · 顺序自洽性检验 · 降级规则</span></div>'
                         + "".join(items) + '</div>')
        elif key.startswith("3.1"):
            items = []
            for i, (k, v) in enumerate(rows, 1):
                items.append(f'<article class="tz-st"><header><i>{i:02d}</i>'
                             f'<b>{esc(k)}</b></header><p>{v}</p></article>')
            new = _panel('<div class="tz-streams tz-panel"><div class="tz-cap"><b>本档逐术分述</b>'
                         '<span>哪几术、各指什么 —— 六爻断成不成 · 梅花断顺不顺 · 交叉三态</span></div>'
                         + "".join(items) + '</div>')
        elif key.startswith("5.4"):
            items = "".join(
                f'<article class="tz-td"><span class="tz-td-k">{esc(k)}</span>'
                f'<p class="tz-td-v">{v}</p></article>' for k, v in rows)
            new = _panel('<div class="tz-triad tz-panel"><div class="tz-cap"><b>静卦三看</b>'
                         '<span>用神 · 日辰 · 世应 —— 没有动爻时看这三项</span></div>'
                         + items + '</div>')
        elif key.startswith("13.1"):
            items = []
            for i, (k, v) in enumerate(rows, 1):
                items.append(f'<article class="tz-step"><span class="tz-step-no">{i:02d}</span>'
                             f'<div class="tz-step-b"><b>{esc(k)}</b><p>{v}</p></div></article>')
            new = _panel('<div class="tz-steps tz-panel"><div class="tz-cap"><b>今日一小步 · 三行纸</b>'
                         '<span>把动作换成标准 —— 写下三行，不靠盘中找信号</span></div>'
                         + "".join(items) + '</div>')
        else:
            cards = "".join(
                f'<article class="tz-fact"><span class="tz-fact-k">{esc(k)}</span>'
                f'<p class="tz-fact-v">{v}</p></article>' for k, v in rows)
            new = _panel('<div class="tz-facts tz-panel"><div class="tz-cap"><b>条目说明</b>'
                         '<span>逐条并读，不丢字段</span></div>' + cards + '</div>')
        if new is not None:
            dl.replace_with(new)

    # 13.1 why → 并入 tz-steps 尾注
    why = soup.select_one("div.why")
    if why is not None:
        b = why.find("b")
        p_el = why.find("p")
        b_html = inner(b) if b is not None else ""
        p_html = inner(p_el) if p_el is not None else ""
        note = _panel(f'<div class="tz-steps-note"><b>{b_html}</b><p>{p_html}</p></div>')
        steps = soup.select_one(".tz-steps")
        if note is not None:
            if steps is not None:
                steps.append(note)
                why.decompose()
            else:
                why.replace_with(note)

    # ---- 5) art-ledger → 逐章专属组件 ----
    for led in list(soup.select(".art-ledger")):
        key = _key_of(led)
        items = _ledger_items(led)
        new = None
        if key.startswith("2.2"):
            body = "".join(
                f'<article class="tz-rl"><span class="tz-rl-no">{_zz(no, i)}</span>'
                f'<div class="tz-rl-v">{bd}</div></article>'
                for i, (no, _t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-rulings tz-panel"><div class="tz-cap"><b>主判定案</b>'
                         '<span>单窗盘与多窗盘 —— 评级与方向为何差半格</span></div>'
                         + body + '</div>')
        elif key.startswith("4.2"):
            body = "".join(
                f'<article class="tz-vw"><header class="tz-vw-h">'
                f'<span class="tz-vw-no">{_zz(no, i)}</span><b>{esc(t)}</b></header>'
                f'<p class="tz-vw-v">{bd}</p></article>'
                for i, (no, t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-views tz-panel"><div class="tz-cap"><b>六术各看哪一维</b>'
                         '<span>分歧不是谁对谁错，而是各看哪一维</span></div>'
                         + body + '</div>')
        elif key.startswith("5.6"):
            body_parts = []
            for i, (no, t, bd) in enumerate(items, 1):
                tt = f'<b class="tz-cv-k">{esc(t)}</b>' if t else ""
                body_parts.append(
                    f'<article class="tz-cv"><span class="tz-cv-no">{_zz(no, i)}</span>'
                    f'<div class="tz-cv-b">{tt}<p class="tz-cv-v">{bd}</p></div></article>')
            new = _panel('<div class="tz-caveats tz-panel"><div class="tz-cap"><b>必须并列的两点</b>'
                         '<span>同气不等于增量 · 得月令生扶不等于旺</span></div>'
                         + "".join(body_parts) + '</div>')
        elif key.startswith("5.7"):
            body = "".join(
                f'<article class="tz-ph"><span class="tz-ph-no">{_zz(no, i)}</span>'
                f'<b class="tz-ph-k">{esc(t)}</b><p class="tz-ph-v">{bd}</p></article>'
                for i, (no, t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-phases tz-panel"><div class="tz-cap"><b>一周的三段节奏</b>'
                         '<span>前段（本卦）→ 中段（互卦）→ 末段（变卦）</span></div>'
                         + body + '</div>')
        elif key.startswith("8.2"):
            body = "".join(
                f'<article class="tz-ru"><span class="tz-ru-no">{_zz(no, i)}</span>'
                f'<b class="tz-ru-k">{esc(t)}</b><p class="tz-ru-v">{bd}</p></article>'
                for i, (no, t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-rules tz-panel"><div class="tz-cap"><b>三个判断口径</b>'
                         '<span>到点不是做什么，而是看信号有没有兑现</span></div>'
                         + body + '</div>')
        elif key.startswith("8.3"):
            body = "".join(
                f'<article class="tz-lm"><span class="tz-lm-no">{_zz(no, i)}</span>'
                f'<div class="tz-lm-b"><b class="tz-lm-k">{esc(t)}</b>'
                f'<p class="tz-lm-v">{bd}</p></div></article>'
                for i, (no, t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-limits tz-panel"><div class="tz-cap"><b>应期的边界</b>'
                         '<span>只到「日」不到「时」 · 节点是观察刻度，不是行动日期</span></div>'
                         + body + '</div>')
        elif key.startswith("9.2"):
            body = "".join(
                f'<article class="tz-can"><header class="tz-can-h">'
                f'<span class="tz-can-no">{_zz(no, i)}</span><b>{esc(t)}</b></header>'
                f'<p>{bd}</p></article>'
                for i, (no, t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-cant tz-panel"><div class="tz-cap"><b>术数不能回答的四件事</b>'
                         '<span>只列方向倾向、时间窗与风险信号，越界的不答</span></div>'
                         + body + '</div>')
        elif key.startswith("10.1"):
            body = "".join(
                f'<article class="tz-gd"><span class="tz-gd-no">{_zz(no, i)}</span>'
                f'<div class="tz-gd-b"><b class="tz-gd-k">{esc(t)}</b>'
                f'<p class="tz-gd-v">{bd}</p></div></article>'
                for i, (no, t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-good tz-panel"><div class="tz-cap"><b>趋吉 · 看什么</b>'
                         '<span>只写看什么，不写操作动作</span></div>'
                         + body + '</div>')
        elif key.startswith("10.2"):
            body = "".join(
                f'<article class="tz-bad-i"><span class="tz-bad-no">{_zz(no, i)}</span>'
                f'<div class="tz-bad-b"><b class="tz-bad-k">{esc(t)}</b>'
                f'<p class="tz-bad-v">{bd}</p></div></article>'
                for i, (no, t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-bad tz-panel"><div class="tz-cap"><b>避凶 · 别做什么</b>'
                         '<span>逐条纪律 —— 只写别做什么，不写操作动作</span></div>'
                         + body + '</div>')
        else:
            body = "".join(
                f'<article class="tz-rl"><span class="tz-rl-no">{_zz(no, i)}</span>'
                f'<div class="tz-rl-v">{bd}</div></article>'
                for i, (no, _t, bd) in enumerate(items, 1))
            new = _panel('<div class="tz-rulings tz-panel"><div class="tz-cap"><b>条目说明</b>'
                         '<span>逐条并读，不丢字段</span></div>' + body + '</div>')
        if new is not None:
            led.replace_with(new)

    # ---- 6) art-compare → 公式 / 理由 / 校验点 ----
    for cmp in list(soup.select(".art-compare")):
        key = _key_of(cmp)
        items = []
        for a in cmp.select(".art-cmp"):
            hd = a.find("header")
            b = hd.find("b") if hd is not None else None
            t = txt(b) if b is not None else "一说"
            v = a.select_one(".art-cmp-v")
            items.append((t, inner(v) if v is not None else ""))
        new = None
        if key.startswith("4.3"):
            body = "".join(
                f'<article class="tz-fm"><span class="tz-fm-no">{i:02d}</span>'
                f'<div class="tz-fm-b"><b class="tz-fm-k">{esc(t)}</b>'
                f'<p class="tz-fm-v">{v}</p></div></article>'
                for i, (t, v) in enumerate(items, 1))
            new = _panel('<div class="tz-formula tz-panel"><div class="tz-cap"><b>加权合成 · 三步</b>'
                         '<span>权重 → 定向折算 → 综合分落档</span></div>' + body + '</div>')
        elif key.startswith("4.4"):
            body = "".join(
                f'<article class="tz-ra"><span class="tz-ra-no">{i:02d}</span>'
                f'<div class="tz-ra-b"><b class="tz-ra-k">{esc(t)}</b>'
                f'<p class="tz-ra-v">{v}</p></div></article>'
                for i, (t, v) in enumerate(items, 1))
            new = _panel('<div class="tz-rationale tz-panel"><div class="tz-cap"><b>为什么这样取</b>'
                         '<span>不是少数服从多数，是分工加权</span></div>' + body + '</div>')
        elif key.startswith("4.5"):
            body = "".join(
                f'<article class="tz-cp"><span class="tz-cp-seal">验</span>'
                f'<div class="tz-cp-b"><b class="tz-cp-k">{esc(t)}</b>'
                f'<p class="tz-cp-v">{v}</p></div></article>'
                for t, v in items)
            new = _panel('<div class="tz-checkpoints tz-panel"><div class="tz-cap"><b>另一说留作什么校验</b>'
                         '<span>把未采信的一说留成可证伪的校验点</span></div>' + body + '</div>')
        else:
            body = "".join(
                f'<article class="tz-fm"><span class="tz-fm-no">{i:02d}</span>'
                f'<div class="tz-fm-b"><b class="tz-fm-k">{esc(t)}</b>'
                f'<p class="tz-fm-v">{v}</p></div></article>'
                for i, (t, v) in enumerate(items, 1))
            new = _panel('<div class="tz-formula tz-panel"><div class="tz-cap"><b>对照说明</b>'
                         '<span>逐条并列，不丢字段</span></div>' + body + '</div>')
        if new is not None:
            cmp.replace_with(new)

    # ---- 7) 5.2 两说并列：at-options → tz-two ----
    for opt in list(soup.select(".at-options")):
        cards = []
        for a in opt.select(".ato"):
            hd = a.find(class_="ato-h") or a.find("header")
            title = txt(hd) if hd is not None else "一说"
            fields = []
            for f in a.select(".ato-f"):
                lab = txt(f.find("i"))
                sp = f.find("span")
                val = inner(sp) if sp is not None else ""
                fields.append(f'<div class="tz-tw-f"><i>{esc(lab)}</i><span>{val}</span></div>')
            cards.append(f'<article class="tz-tw"><header class="tz-tw-h">'
                         f'<b>{esc(title)}</b></header>{"".join(fields)}</article>')
        new = _panel('<div class="tz-two tz-panel"><div class="tz-cap"><b>两说并列</b>'
                     '<span>甲 盘面口径 · 乙 本条原文口径 —— 并列摆出，取谁另说</span></div>'
                     + "".join(cards) + '</div>')
        if new is not None:
            opt.replace_with(new)

    # ---- 8) 清理旧 div.tb 外壳（仅子节点均为专属/共享组件时解包） ----
    for tb in list(soup.select("div.tb")):
        kids = [k for k in list(tb.children) if getattr(k, "name", None)]
        if not kids:
            tb.decompose()
            continue
        ok = True
        for k in kids:
            kc = k.get("class") or []
            if not any(c.startswith(("tz-", "at-", "art-", "tbl-")) for c in kc):
                ok = False
                break
        if not ok:
            continue
        for k in kids:
            tb.insert_before(k)
        tb.decompose()

    # ---- 9) 趋吉避凶按金标四件套重排：趋吉盘 / 避凶盘 / 白话总结 / 今日一小步 ----
    def _h3(num, title, sub=""):
        s = f'<span class="h3-s">{esc(sub)}</span>' if sub else ""
        return soup_of(
            f'<h3 class="source-sub"><span class="h3-plate"><span class="h3-n">{esc(num)}</span>'
            f'<span class="h3-t">{esc(title)}</span></span>{s}</h3>')

    def _h3_by_no(num):
        for h in soup.select("h3.source-sub"):
            n = h.select_one(".h3-n")
            if n is not None and txt(n) == num:
                return h
        return None

    # 9.1 趋吉盘（保留 tz-good 根类）
    good = soup.select_one("div.tz-good")
    if good is not None:
        items = []
        for a in good.select("article.tz-gd"):
            items.append({"title": inner(a.select_one(".tz-gd-k")),
                          "body": inner(a.select_one(".tz-gd-v")), "note": ""})
        node = soup_of(board_html("tz-good", "ji", "趋吉",
                                  "看什么 · 只写看什么，不写操作动作", items))
        if node is not None:
            good.replace_with(node)

    # 9.2 避凶盘（保留 tz-bad 根类）
    bad = soup.select_one("div.tz-bad")
    if bad is not None:
        items = []
        for a in bad.select("article.tz-bad-i"):
            items.append({"title": inner(a.select_one(".tz-bad-k")),
                          "body": inner(a.select_one(".tz-bad-v")), "note": ""})
        node = soup_of(board_html("tz-bad", "bi", "避凶",
                                  "别做什么 · 逐条纪律 —— 只写别做什么，不写操作动作", items))
        if node is not None:
            bad.replace_with(node)

    # 9.3 白话总结：原 10.4 一句白话 + 11.3 一句话总结 原文聚合
    def _next_p(h):
        if h is None:
            return None
        sib = h.find_next_sibling()
        while sib is not None and sib.name not in ("h2", "h3"):
            if sib.name == "p":
                return sib
            sib = sib.find_next_sibling()
        return None

    h10_4 = _h3_by_no("10.4")
    h11_3 = _h3_by_no("11.3")
    p10 = _next_p(h10_4)
    p11 = _next_p(h11_3)
    summary_node = None
    h10_4_new = None
    if h10_4 is not None and p10 is not None:
        lead = inner(p10)
        list_items = [inner(p11)] if p11 is not None else []
        summary_node = soup_of(summary_html("10.4", lead, list_items))
        h10_4_new = _h3("10.4", "白话总结", "给你自己看的一段")
        h10_4.replace_with(h10_4_new)
        if summary_node is not None:
            p10.replace_with(summary_node)

    # 9.4 今日可行的一小步：旧 H2 内的 step-line / tz-steps 移入趋吉避凶章，顺为 10.5
    h2_step = None
    for h in soup.select("h2"):
        if txt(h) == "今日可行的一小步":
            h2_step = h
            break
    disclaimer_inner = ""
    moved = []
    if h2_step is not None:
        sib = h2_step.find_next_sibling()
        while sib is not None and sib.name != "h2":
            nxt = sib.find_next_sibling()
            if sib.name == "h3":
                n_el = sib.select_one(".h3-n")
                if n_el is not None and txt(n_el) == "13.2":
                    dq = sib.find_next_sibling()
                    if dq is not None and dq.name == "blockquote":
                        disclaimer_inner = inner(dq)
                        dq.extract()
                    sib.decompose()
                    break
                if n_el is not None:
                    n_el.string = "10.5"
                moved.append(sib)
            elif sib.name == "blockquote":
                pass
            else:
                moved.append(sib)
            sib = nxt
    if moved:
        anchor = summary_node if summary_node is not None else h10_4_new
        if anchor is not None:
            for node in moved:
                node.extract()
                anchor.insert_after(node)
                anchor = node
    if h2_step is not None:
        h2_step.decompose()

    # 风险边界：独立 H2 + verdict-card（保留 tz-bound 根类）+ 免责 art-note-line
    bound = soup.select_one("div.tz-bound")
    h2_bound = None
    for h in soup.select("h2"):
        t_el = h.select_one(".h2-t")
        if (txt(t_el) if t_el is not None else txt(h)) == "边界":
            h2_bound = h
            break
    if h2_bound is not None:
        t_el = h2_bound.select_one(".h2-t")
        if t_el is not None:
            t_el.string = "风险边界"
        else:
            h2_bound.string = "风险边界"
        for sub in h2_bound.select(".h2-sub"):
            sub.decompose()
    if bound is not None:
        entries = []
        intro = txt(bound.select_one(".tz-cap span"))
        if intro:
            entries.append({"text": esc(intro)})
        for art in bound.select("article.tz-bd"):
            lab = txt(art.select_one(".tz-bd-b > b"))
            body = inner(art.select_one(".tz-bd-b > p"))
            entries.append({"label": lab, "text": body, "key": "counter"})
        for node in frag(risk_html(entries, root_cls="tz-bound",
                                   disclaimer=disclaimer_inner)):
            bound.insert_before(node)
        bound.decompose()

    # 卷目同步：边界 → 风险边界，移除旧「今日可行的一小步」项并顺号
    toc = soup.select_one("nav.art-toc")
    if toc is not None:
        olist = toc.select_one(".art-toc-list")
        if olist is not None:
            for li in list(olist.select(".art-toc-item")):
                a = li.find("a")
                href = a.get("href") if a is not None else ""
                t_el = a.select_one(".art-toc-t") if a is not None else None
                tt = txt(t_el) if t_el is not None else ""
                if href == "#art-sec-15" or tt == "今日可行的一小步":
                    li.decompose()
                elif tt == "边界" and t_el is not None:
                    t_el.string = "风险边界"
            items = olist.select(".art-toc-item")
            for i, li in enumerate(items, 1):
                no = li.select_one(".art-toc-no")
                if no is not None:
                    no.string = "%02d" % i
            em = toc.select_one(".art-toc-h em")
            if em is not None:
                em.string = "共 %d 节 · 点按跳转" % len(items)


# ===== R3_DESIGN_PATCH_20261217：第三轮设计整改（重点图鉴牙版化 + 分段推理链） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第三轮：投资占验重点图鉴统一「金标牙版」=====
   1) 七个图鉴块统一：外框墨线 + 1px 线格 + 题头独占整行 + 卡片白底顶部 2pt 分色线；
   2) 奇数块不留空：tz-six 7 术 12 栅格（4×3 + 3×4 两行铺满）、tz-nodes 5 节点等分 5 列、
      tz-windows 5 档等分 5 列、tz-risks 5 条末条跨整行；
   3) 分段推理：左侧推理轴 + 编号方点 + 判词卡（不改原文）。 */
body .tz-qa,body .tz-nodes,body .tz-verify,body .tz-risks,body .tz-says,body .tz-six,body .tz-windows{
  margin:3mm 0 5.6mm!important;padding:0!important;gap:1px!important;background:var(--line)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important;display:grid!important}
body .tz-qa{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .tz-nodes{grid-template-columns:repeat(5,minmax(0,1fr))!important}
body .tz-verify{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .tz-risks{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .tz-says{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .tz-six{grid-template-columns:repeat(12,minmax(0,1fr))!important}
body .tz-windows{grid-template-columns:repeat(5,minmax(0,1fr))!important}
body .tz-qa>.tz-cap,body .tz-nodes>.tz-cap,body .tz-verify>.tz-cap,body .tz-risks>.tz-cap,
body .tz-says>.tz-cap,body .tz-six>.tz-cap,body .tz-windows>.tz-cap{
  grid-column:1/-1!important;margin:0!important;padding:2.4mm 4mm 1.8mm!important;
  background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-nodes>.tz-node:last-child,body .tz-windows>.tz-win:last-child{grid-column:auto!important}
body .tz-qa>.tz-qac,body .tz-nodes>.tz-node,body .tz-verify>.tz-vf,body .tz-risks>.tz-risk,
body .tz-says>.tz-say,body .tz-six>.tz-sixc,body .tz-windows>.tz-win{
  position:relative;min-width:0!important;background:#fff!important;border:0!important;border-top:0!important;
  box-shadow:inset 0 2pt 0 var(--line2)!important}
/* —— 9.1 能回答的三件事 —— */
body .tz-qa>.tz-qac{padding:3.4mm 4mm 3.2mm!important;display:flex!important;flex-direction:column!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .tz-qac header{padding:0 0 1.4mm!important;margin:0 0 1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .tz-qac header b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important}
body .tz-qac-ans{margin:0!important;font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;line-height:1.78!important;color:var(--ink)!important}
body .tz-qac-why{margin:auto 0 0!important;padding-top:1.8mm!important;border-top:.5pt dotted var(--line2)!important;font-size:8pt!important;line-height:1.7!important;color:var(--muted)!important}
/* —— 8.1 应期观察节点（5 节点等分 5 列） —— */
body .tz-nodes>.tz-node{padding:3.4mm 3.6mm 3mm!important;display:flex!important;flex-direction:column!important}
body .tz-nodes>.tz-node.ji{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .tz-node-k{font-family:var(--serif)!important;font-size:15pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.15!important}
body .tz-node.ji .tz-node-k{color:var(--jade-deep)!important}
body .tz-node-cond{margin:1.2mm 0 0!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;line-height:1.68!important;color:var(--ink)!important}
body .tz-node-row{padding:.9mm 0!important;border-bottom:.5pt dotted var(--line2)!important;font-size:7.6pt!important;line-height:1.62!important;color:var(--ink2)!important}
body .tz-node-row:last-child{border-bottom:0!important}
/* —— 7.3 数据交叉验证 —— */
body .tz-verify>.tz-vf{padding:3.2mm 4mm!important;display:flex!important;flex-direction:column!important;gap:1.2mm!important}
body .tz-vf header i{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important}
body .tz-vf>div{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink)!important}
body .tz-vf.none{background:#FAFAF8!important}
/* —— 7.2 风险信号断语（5 条：末条跨整行） —— */
body .tz-risks>.tz-risk{padding:3mm 4mm!important;display:flex!important;flex-direction:column!important}
body .tz-risks>.tz-risk.mid{box-shadow:inset 0 2pt 0 var(--ochre)!important}
body .tz-risks>.tz-risk.high{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .tz-risk header{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .tz-risk header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;color:var(--ink)!important}
body .tz-risk header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;letter-spacing:.08em!important;padding:.2mm 1.4mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap}
body .tz-risk.mid header em{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .tz-risk.high header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .tz-risk>p{margin:1.6mm 0 0!important;font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.76!important;color:var(--ink2)!important}
/* —— 7.1 方向断语（2×2） —— */
body .tz-says>.tz-say{padding:3.4mm 4mm 3.2mm!important;display:flex!important;flex-direction:column!important}
body .tz-say header{display:flex!important;align-items:center!important;gap:2mm!important;padding-bottom:1.2mm!important;margin:0 0 1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .tz-say header b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:900!important;color:var(--fox)!important;line-height:1!important}
body .tz-say header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;letter-spacing:.08em!important;padding:.2mm 1.4mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap}
body .tz-say-main{margin:0!important;font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;line-height:1.78!important;color:var(--ink)!important}
body .tz-say-why{margin:auto 0 0!important;padding-top:1.6mm!important;border-top:.5pt dotted var(--line2)!important;font-size:7.8pt!important;line-height:1.65!important;color:var(--muted)!important}
/* —— 4.1 六术各自落点：4×3 + 3×4 两行铺满 12 栅格 —— */
body .tz-six>.tz-sixc{grid-column:span 4!important;padding:3.2mm 3.6mm 3mm!important;display:flex!important;flex-direction:column!important}
body .tz-six>.tz-sixc:nth-child(-n+5){grid-column:span 3!important}
body .tz-sixc header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .tz-sixc header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important}
body .tz-sixc.ji{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .tz-sixc.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .tz-sixc-meta{padding:1.2mm 0!important;border-bottom:.5pt dotted var(--line2)!important;font-size:7.4pt!important;line-height:1.6!important;color:var(--muted)!important}
body .tz-sixc p{margin:auto 0 0!important;padding-top:1.4mm!important;border-top:0!important;font-size:8.2pt!important;line-height:1.68!important;color:var(--ink2)!important}
/* —— 2.1 五档时间窗矩阵：5 档等分 5 列 —— */
body .tz-windows>.tz-win{padding:3.2mm 3mm 2.8mm!important;display:flex!important;flex-direction:column!important}
body .tz-windows>.tz-win.current{background:#FCFBF8!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .tz-win header{padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .tz-win header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;color:var(--ink)!important}
body .tz-win-dir{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;padding:1.2mm 0 .8mm!important}
body .tz-win-tag{padding-bottom:1mm!important;border-bottom:.5pt dotted var(--line2)!important;gap:.6mm!important}
body .tz-win-tag span{font-size:6.2pt!important}
body .tz-win-row{padding:.9mm 0!important;font-size:7.3pt!important;line-height:1.56!important}
/* —— 6 分段推理：左侧推理轴 + 编号方点 + 判词卡 —— */
body .tz-reason{display:flex!important;flex-direction:column!important;position:relative!important;
  margin:2.4mm 0 5.6mm!important;padding:0 0 0 11mm!important}
body .tz-reason::before{content:"";position:absolute;left:3.2mm;top:3mm;bottom:3mm;width:.5pt;background:var(--line2)}
body .tz-reason>h3.source-sub{position:relative!important;margin:3.6mm 0 1.4mm!important;padding:0!important;border:0!important;background:none!important}
body .tz-reason>h3.source-sub:first-child{margin-top:.4mm!important}
body .tz-reason>h3.source-sub::before{content:"";position:absolute;left:-9.2mm;top:2mm;width:2.4mm;height:2.4mm;background:var(--fox);border:1pt solid var(--ink);box-sizing:border-box}
body .tz-reason>article.verdict-card{margin:0 0 2.4mm!important}
@media (max-width:860px){
  body .tz-qa,body .tz-verify,body .tz-risks,body .tz-says{grid-template-columns:1fr!important}
  body .tz-nodes,body .tz-windows{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .tz-six{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .tz-six>.tz-sixc,body .tz-six>.tz-sixc:nth-child(-n+5){grid-column:auto!important}
  body .tz-reason{padding-left:7mm!important}
}
"""

_r3_prev_polish = polish


def _r3_polish(soup):
    body = soup.body or soup
    for h2 in list(body.find_all("h2")):
        if "分段推理" not in txt(h2):
            continue
        sibs = []
        nxt = h2.find_next_sibling()
        while nxt is not None and nxt.name != "h2":
            sibs.append(nxt)
            nxt = nxt.find_next_sibling()
        if not sibs:
            break
        if len(sibs) == 1 and "tz-reason" in (sibs[0].get("class") or []):
            break
        wrap = soup.new_tag("div")
        wrap["class"] = ["tz-reason"]
        for el in sibs:
            wrap.append(el.extract())
        h2.insert_after(wrap)
        break


def polish(soup):
    _r3_prev_polish(soup)
    _r3_polish(soup)
    _r4_polish(soup)


# ===== R4_DESIGN_PATCH_20261217：第四轮设计整改（投资占验一图一形，金标编辑版式） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第四轮：投资占验重点图鉴（去挤、去空、可读性优先） =====
   tz-qa / tz-risks / tz-six / tz-windows / tz-nodes 改「编辑账册」行式；
   tz-verify 改 2×2 左标右值；tz-says 2×2 判语票（断语居中、置信分色）；
   分段推理 tz-reason 保留推理轴并加粗节点；题头标题不换行。 */
body .tz-cap{flex-wrap:nowrap!important}
body .tz-cap b{flex:0 0 auto!important;white-space:nowrap!important}
body .tz-cap span{flex:1 1 auto!important;min-width:0!important}
body .tz-qa,body .tz-nodes,body .tz-risks,body .tz-six,body .tz-windows{
  display:block!important;grid-template-columns:none!important;gap:0!important;background:#fff!important}
body .tz-qa>.tz-cap,body .tz-nodes>.tz-cap,body .tz-risks>.tz-cap,body .tz-six>.tz-cap,body .tz-windows>.tz-cap{
  margin:0!important;background:#FCFBF8!important}

/* —— 9.1 术数能回答的三件事：三问三答账册（左题右答） —— */
body .tz-qa>.tz-qac{
  display:grid!important;grid-template-columns:32mm minmax(0,1fr)!important;
  column-gap:4mm!important;row-gap:1mm!important;align-items:start!important;
  padding:3.2mm 4mm!important;background:#fff!important;border:0!important;min-width:0!important;
  border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
body .tz-qa>.tz-qac:last-child{border-bottom:0!important}
body .tz-qac header{grid-column:1!important;grid-row:1 / span 2!important;margin:0!important;padding:0!important;border:0!important}
body .tz-qac header b{display:inline-flex!important;align-items:flex-start!important;gap:1.8mm!important;
  font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  letter-spacing:.08em!important;line-height:1.58!important;color:var(--ink)!important}
body .tz-qac header b::before{content:"";flex:0 0 auto;width:1.6mm;height:1.6mm;margin-top:1.5mm;background:var(--fox)}
body .tz-qac-ans{grid-column:2!important;margin:0!important;font-family:var(--serif)!important;
  font-size:10.2pt!important;font-weight:700!important;line-height:1.82!important;color:var(--ink)!important}
body .tz-qac-why{grid-column:2!important;margin:0!important;padding:1.2mm 0 0!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;
  font-size:7.6pt!important;line-height:1.7!important;color:var(--muted)!important}

/* —— 8.1 应期观察节点：竖向时间轴 + 左刻右释 —— */
body .tz-nodes>.tz-node{
  position:relative!important;display:grid!important;grid-template-columns:28mm minmax(0,1fr)!important;
  column-gap:4mm!important;row-gap:.5mm!important;align-items:start!important;min-width:0!important;
  padding:3.2mm 4mm 3mm 15mm!important;background:#fff!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
body .tz-nodes>.tz-node:last-child{border-bottom:0!important}
body .tz-nodes>.tz-node::before{content:"";position:absolute;left:6.4mm;top:0;bottom:0;width:.5pt;background:var(--line2)}
body .tz-nodes>.tz-node:first-child::before{top:5.4mm}
body .tz-nodes>.tz-node:last-child::before{bottom:auto;height:5.4mm}
body .tz-nodes>.tz-node::after{content:"";position:absolute;left:5.2mm;top:5.2mm;width:2.6mm;height:2.6mm;
  background:var(--paper)!important;border:.8pt solid var(--ink);box-sizing:border-box}
body .tz-nodes>.tz-node.ji::after{background:var(--jade-deep);border-color:var(--jade-deep)}
body .tz-node-k{grid-column:1!important;grid-row:1 / span 4!important;font-family:var(--serif)!important;
  font-size:14.6pt!important;font-weight:800!important;line-height:1.28!important;color:var(--ink)!important}
body .tz-node.ji .tz-node-k{color:var(--jade-deep)!important}
body .tz-node-cond{grid-column:2!important;margin:0 0 1mm!important;padding:0 0 1.2mm!important;
  border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:9.6pt!important;font-weight:700!important;line-height:1.7!important;color:var(--ink)!important}
body .tz-node-row{grid-column:2!important;display:flex!important;align-items:baseline!important;gap:2.4mm!important;
  padding:.5mm 0!important;border:0!important;font-family:var(--serif)!important;
  font-size:8.2pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .tz-node-row i{flex:0 0 12mm!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.2pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important}

/* —— 7.3 数据交叉验证：2×2 左标右值 —— */
body .tz-verify{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body .tz-verify>.tz-vf{
  display:grid!important;grid-template-columns:23mm minmax(0,1fr)!important;column-gap:2.6mm!important;
  align-items:start!important;gap:0!important;padding:2.6mm 3.4mm!important;background:#fff!important;
  border:0!important;box-shadow:none!important;min-width:0!important}
body .tz-vf header{display:flex!important;align-items:flex-start!important;padding-top:.4mm!important}
body .tz-vf header i{display:inline-flex!important;align-items:flex-start!important;gap:1.4mm!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;
  font-weight:800!important;letter-spacing:.06em!important;line-height:1.65!important;color:var(--muted)!important}
body .tz-vf header i::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;margin-top:1.1mm;background:var(--fox)}
body .tz-vf>div{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
  line-height:1.74!important;color:var(--ink)!important}
body .tz-vf>div b{color:inherit!important}
body .tz-vf.none{background:#FAFAF8!important}
body .tz-vf.none header i{color:var(--faint)!important}
body .tz-vf.none header i::before{background:var(--line2)!important}
body .tz-vf.none>div b{display:inline!important;margin:0!important;padding:0 .6mm!important;
  border:0!important;background:var(--fox-soft)!important;font-weight:800!important;
  color:var(--ink)!important;box-decoration-break:clone!important}

/* —— 7.2 风险信号断语：五行风控台账（左名中签右释） —— */
body .tz-risks>.tz-risk{
  position:relative!important;display:grid!important;grid-template-columns:46mm minmax(0,1fr)!important;
  align-items:start!important;column-gap:4mm!important;min-width:0!important;
  padding:2.8mm 4mm 2.8mm 5mm!important;background:#fff!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
body .tz-risks>.tz-risk:last-child{border-bottom:0!important}
body .tz-risks>.tz-risk::before{content:"";position:absolute;left:0;top:2.6mm;bottom:2.6mm;width:1.4mm;background:var(--line2)}
body .tz-risks>.tz-risk.mid::before{background:var(--ochre)}
body .tz-risks>.tz-risk.high::before{background:var(--cinnabar)}
body .tz-risk header{display:flex!important;align-items:baseline!important;gap:2mm!important;
  padding:0!important;border:0!important;min-width:0!important}
body .tz-risk header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  line-height:1.6!important;color:var(--ink)!important}
body .tz-risk header em{flex:0 0 auto!important;margin-left:0!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;letter-spacing:.08em!important;
  padding:.15mm 1.4mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;
  background:#fff!important;white-space:nowrap!important}
body .tz-risk.mid header em{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .tz-risk.high header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .tz-risks>.tz-risk>p{margin:0!important;padding:0!important;font-family:var(--serif)!important;
  font-size:8.8pt!important;line-height:1.76!important;color:var(--ink2)!important}

/* —— 7.1 方向断语：2×2 判语票（断语垂直居中、置信分色） —— */
body .tz-says{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body .tz-says>.tz-say{display:grid!important;grid-template-rows:auto 1fr auto!important;
  min-width:0!important;padding:3.4mm 4mm 3.2mm!important;background:#fff!important;border:0!important;
  box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .tz-say header{display:flex!important;align-items:center!important;gap:2mm!important;
  padding:0 0 1.6mm!important;margin:0!important;border-bottom:.5pt solid var(--line)!important}
body .tz-say header b{font-family:var(--num)!important;font-size:16pt!important;font-weight:700!important;
  line-height:1!important;color:var(--fox)!important}
body .tz-say header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.4pt!important;font-weight:800!important;letter-spacing:.08em!important;padding:.2mm 1.6mm!important;
  border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important;white-space:nowrap!important}
body .tz-say header em.tz-cf-high{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .tz-say header em.tz-cf-mid{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .tz-say header em.tz-cf-low{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .tz-say-main{grid-row:2!important;align-self:center!important;margin:2mm 0!important;
  font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
  line-height:1.82!important;color:var(--ink)!important}
body .tz-say-main b{font-weight:800!important;color:var(--ink)!important}
body .tz-say-why{grid-row:3!important;margin:0!important;padding-top:1.4mm!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;
  font-size:7.4pt!important;line-height:1.65!important;color:var(--muted)!important}
body .tz-say-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.12em!important;color:var(--faint)!important;margin-right:1.6mm!important}

/* —— 4.1 六术各自落点：七行账册（术 / 方向 / 档位 / 实值） —— */
body .tz-six{background:#fff!important}
body .tz-six>.tz-sixc{
  display:grid!important;grid-template-columns:16mm 50mm 24mm minmax(0,1fr)!important;
  column-gap:3mm!important;align-items:baseline!important;min-width:0!important;
  padding:2.6mm 4mm!important;background:#fff!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
body .tz-six>.tz-sixc:last-child{border-bottom:0!important}
body .tz-six>.tz-sixc>header{display:contents!important}
body .tz-six>.tz-sixc>header b{grid-column:1!important;font-family:var(--serif)!important;
  font-size:11pt!important;font-weight:800!important;line-height:1.6!important;color:var(--ink)!important}
body .tz-six>.tz-sixc>header em{grid-column:2!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:8.2pt!important;font-weight:700!important;line-height:1.7!important;color:var(--ink2)!important}
body .tz-six>.tz-sixc>header em::before{content:"";display:inline-block;width:1.4mm;height:1.4mm;
  margin-right:1.6mm;background:var(--muted);vertical-align:.08em}
body .tz-sixc.ji>header em{color:var(--jade-deep)!important}
body .tz-sixc.ji>header em::before{background:var(--jade-deep)}
body .tz-sixc.bad>header em{color:var(--cinnabar)!important}
body .tz-sixc.bad>header em::before{background:var(--cinnabar)}
body .tz-six>.tz-sixc>.tz-sixc-meta{grid-column:3!important;padding:0!important;border:0!important;
  font-family:var(--sans)!important;font-size:7.2pt!important;line-height:1.65!important;color:var(--muted)!important}
body .tz-sixc-meta i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.8pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-bottom:.2mm!important}
body .tz-six>.tz-sixc>p{grid-column:4!important;margin:0!important;padding:0!important;border:0!important;
  font-family:var(--serif)!important;font-size:8.6pt!important;line-height:1.74!important;color:var(--ink2)!important}
body .tz-sixc p b{color:var(--ink)!important}

/* —— 2.1 五档时间窗矩阵：五行时间窗（档期 / 方向标签 / 两术） —— */
body .tz-windows{background:#fff!important}
body .tz-windows>.tz-win{
  display:grid!important;grid-template-columns:26mm 40mm minmax(0,1fr)!important;
  column-gap:4mm!important;row-gap:1.4mm!important;align-items:start!important;min-width:0!important;
  padding:3mm 4mm!important;background:#fff!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
body .tz-windows>.tz-win:last-child{border-bottom:0!important}
body .tz-windows>.tz-win.current{background:#FCFBF8!important;box-shadow:inset 2.4mm 0 0 var(--fox)!important;padding-left:5.4mm!important}
body .tz-win>header{grid-column:1!important;grid-row:1 / span 4!important;display:flex!important;
  flex-direction:column!important;align-items:flex-start!important;gap:1mm!important;padding:0!important;border:0!important}
body .tz-win>header b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:800!important;
  line-height:1.4!important;color:var(--ink)!important}
body .tz-win>header em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.12em!important;padding:.15mm 1.6mm!important;color:#fff!important;background:var(--fox-deep)!important}
body .tz-win-dir{grid-column:2!important;grid-row:1!important;padding:0!important;
  font-family:var(--serif)!important;font-size:13.6pt!important;font-weight:800!important;
  line-height:1.45!important;color:var(--ink)!important}
body .tz-win-dir.up{color:var(--jade-deep)!important}
body .tz-win-dir.down{color:var(--cinnabar)!important}
body .tz-win-tag{grid-column:2!important;grid-row:2!important;display:flex!important;flex-wrap:wrap!important;
  gap:1mm!important;padding:0!important;border:0!important}
body .tz-win-tag span{display:inline-block!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:700!important;line-height:1.5!important;padding:.15mm 1.4mm!important;
  border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important;white-space:nowrap!important}
body .tz-win-tag span.key{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .tz-win-row{grid-column:3!important;display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;
  gap:2.4mm!important;align-items:baseline!important;padding:0!important;border:0!important;
  font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.7!important;color:var(--ink2)!important}
body .tz-win-row + .tz-win-row{border-top:.5pt dotted var(--line2)!important;padding-top:.6mm!important}
body .tz-win-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .tz-win-row b{font-family:var(--serif)!important;font-size:8.9pt!important;font-weight:700!important;color:var(--ink)!important}

/* —— 6 分段推理：推理轴加粗 + 判词卡节奏 —— */
body .tz-reason{position:relative!important;margin:2.4mm 0 5.6mm!important;padding:0 0 0 12mm!important;
  display:flex!important;flex-direction:column!important}
body .tz-reason::before{left:3.4mm!important;top:3mm!important;bottom:3mm!important;width:1pt!important;background:var(--line2)!important}
body .tz-reason>h3.source-sub{position:relative!important;margin:4mm 0 1.6mm!important;padding:0!important;
  border:0!important;background:none!important}
body .tz-reason>h3.source-sub:first-child{margin-top:.4mm!important}
body .tz-reason>h3.source-sub::before{content:""!important;position:absolute!important;left:-9.7mm!important;top:1.8mm!important;
  width:2.8mm!important;height:2.8mm!important;background:var(--fox)!important;border:1pt solid var(--ink)!important;box-sizing:border-box!important}
body .tz-reason>h3.source-sub .h3-n{color:var(--fox-deep)!important}
body .tz-reason>article.verdict-card{margin:0 0 2.8mm!important}
@media (max-width:860px){
  body .tz-qa>.tz-qac{grid-template-columns:1fr!important;row-gap:1.2mm!important}
  body .tz-qac header{grid-row:auto!important}
  body .tz-qac-ans,body .tz-qac-why{grid-column:1!important}
  body .tz-nodes>.tz-node{grid-template-columns:24mm minmax(0,1fr)!important}
  body .tz-verify{grid-template-columns:1fr!important}
  body .tz-verify>.tz-vf{grid-template-columns:1fr!important;row-gap:1mm!important}
  body .tz-risks>.tz-risk{grid-template-columns:1fr!important;row-gap:1mm!important}
  body .tz-says{grid-template-columns:1fr!important}
  body .tz-six>.tz-sixc{grid-template-columns:1fr!important;row-gap:1mm!important}
  body .tz-six>.tz-sixc>header b,body .tz-six>.tz-sixc>header em,
  body .tz-six>.tz-sixc>.tz-sixc-meta,body .tz-six>.tz-sixc>p{grid-column:1!important}
  body .tz-windows>.tz-win{grid-template-columns:1fr!important;row-gap:1.2mm!important}
  body .tz-win>header{grid-row:auto!important;flex-direction:row!important;align-items:baseline!important;gap:2mm!important}
  body .tz-win-dir,body .tz-win-tag,body .tz-win-row{grid-column:1!important;grid-row:auto!important}
}
"""


def _r4_polish(soup):
    """方向断语置信签分色（高=青玉 / 中=赭石 / 低=朱砂）。"""
    for em in soup.select(".tz-says .tz-say header em"):
        t = txt(em)
        if "置信" not in t:
            continue
        cls = [c for c in (em.get("class") or []) if c]
        if "高" in t:
            cls.append("tz-cf-high")
        elif "中" in t:
            cls.append("tz-cf-mid")
        elif "低" in t:
            cls.append("tz-cf-low")
        em["class"] = sorted(set(cls))


# ===== v3 典藏重设计（2026-12-20）：主判盘（六爻 × 梅花）重做 + 墨印题头 =====
_TZ_V3_SEAL = {
    "tz-legend": "读", "tz-meta": "术", "tz-lines": "表", "tz-meihua": "梅",
    "tz-impact": "表", "tz-facts": "要", "tz-windows": "窗", "tz-rulings": "裁",
    "tz-trials": "校", "tz-reasons": "由", "tz-streams": "述", "tz-six": "六",
    "tz-views": "维", "tz-formula": "式", "tz-rationale": "理", "tz-checkpoints": "校",
    "tz-two": "两", "tz-triad": "三", "tz-caveats": "辨", "tz-phases": "段",
    "tz-says": "语", "tz-risks": "险", "tz-verify": "证", "tz-nodes": "点",
    "tz-rules": "规", "tz-limits": "界", "tz-qa": "问", "tz-cant": "止",
    "tz-good": "趋", "tz-bad": "避", "tz-sector": "行", "tz-gloss": "词",
    "tz-bound": "界", "tz-steps": "步", "tz-reason": "推",
}
_TZ_QIN = (("妻财", "ochre"), ("财", "ochre"), ("官鬼", "cin"), ("鬼", "cin"),
           ("子孙", "jade"), ("父母", "blue"), ("兄弟", "ink"))


def _tz_v3_caps(soup):
    for el in list(soup.select(".tz-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _TZ_V3_SEAL:
                    seal = _TZ_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "投"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _tz_v3_pan(soup):
    """主判盘 → 六爻 × 梅花双术判盘：顶栏 KPI + 左六爻纳甲谱（带六神）+ 右梅花三卦。"""
    fig = soup.select_one("figure.pan-card.tz-pan")
    if fig is None or fig.get("data-tzv3") == "1":
        return
    lines = fig.select(".tz-line")
    guas = fig.select(".tz-gua")
    if not lines or not guas:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "盘面"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""

    # 六神：从 1.2 全量表按爻位取
    shen_by_pos = {}
    for row in soup.select(".tz-lines .tz-lrow"):
        cells = row.find_all("span", recursive=False)
        t = [txt(c) for c in cells]
        if len(t) >= 4:
            pos = t[1].replace("爻", "").strip()
            shen_by_pos[pos] = (t[0], t[3])
    # 伏神注
    hnote = txt(fig.select_one(".tz-hnote"))

    # 顶栏 KPI
    kpis = []
    for m in fig.select(".tz-top .tz-metric"):
        k = txt(m.find("span"))
        v = txt(m.find("b"))
        tone = ""
        if k == "方向":
            tone = " jade" if "涨" in v or "强" in v else (" cin" if "跌" in v or "弱" in v else " fox")
        elif k == "评级":
            tone = " fox"
        kpis.append(f'<div class="tzv-kpi{xv_tone_class(tone)}"><i>{esc(k)}</i><b>{esc(v)}</b></div>')
    title_txt = txt(fig.select_one(".tz-top .tz-title")) or "主判盘 · 六爻 × 梅花"

    # 六爻行
    hex_rows = []
    for ln in lines:
        pos = txt(ln.select_one(".tz-pos"))
        q_el = ln.select_one(".tz-q")
        br_el = q_el.select_one(".tz-br") if q_el is not None else None
        br = txt(br_el)
        q_txt = txt(q_el)
        if br and q_txt.endswith(br):
            q_txt = q_txt[:-len(br)].strip()
        tone = "ink"
        for key, val in _TZ_QIN:
            if q_txt.startswith(key):
                tone = val
                break
        bar_el = ln.select_one(".tz-bar")
        broken = bar_el is not None and "broken" in (bar_el.get("class") or [])
        moving = bar_el is not None and "moving" in (bar_el.get("class") or [])
        bar = ('<span class="tzv-bar tzv-bar--broken"><b></b><b></b></span>' if broken
               else '<span class="tzv-bar"><b></b></span>')
        tags = "".join(
            f'<em class="tzv-tag{" hot" if "hot" in (t.get("class") or []) else ""}">{esc(txt(t))}</em>'
            for t in ln.select(".tz-tags .tz-tag") if txt(t))
        shen = shen_by_pos.get(pos, ("", ""))[0]
        hex_rows.append(
            f'<div class="tzv-hrow tzv-hrow--{tone}{" moving" if moving else ""}">'
            f'<span class="tzv-hpos">{esc(pos)}</span>'
            f'<span class="tzv-hshen">{esc(shen)}</span>'
            f'<span class="tzv-hq"><b>{esc(q_txt)}</b><i>{esc(br)}</i></span>'
            f'{bar}<span class="tzv-htags">{tags}</span></div>')
    hex_head = ""
    ph = fig.select_one(".tz-hex .tz-ph")
    if ph is not None:
        hex_head = (f'<header class="tzv-sec-h"><i class="xv-seal xv-seal--fox">爻</i>'
                    f'<b>{esc(txt(ph.find("b")) or "六爻")}</b>'
                    f'<span>{esc(txt(ph.find("span")))}</span></header>')

    # 梅花三卦
    gua_cols = []
    for g in guas[:3]:
        kind = txt(g.find("span"))
        name = txt(g.find("b"))
        bars = []
        for gb in g.select(".tz-gbar"):
            broken = "broken" in (gb.get("class") or [])
            moving = "moving" in (gb.get("class") or [])
            bars.append(f'<span class="tzv-gb{" broken" if broken else ""}{" moving" if moving else ""}">'
                        + ('<b></b><b></b>' if broken else '<b></b>') + '</span>')
        gua_cols.append(
            f'<div class="tzv-gua"><span>{esc(kind)}</span><b>{esc(name)}</b>'
            f'<div class="tzv-glines">{"".join(bars)}</div></div>')
    mei_head = ""
    mh = fig.select_one(".tz-mei .tz-ph")
    if mh is not None:
        mei_head = (f'<header class="tzv-sec-h"><i class="xv-seal xv-seal--jade">梅</i>'
                    f'<b>{esc(txt(mh.find("b")) or "梅花")}</b>'
                    f'<span>{esc(txt(mh.find("span")))}</span></header>')
    mp = "".join(f'<span>{esc(txt(s))}</span>' for s in fig.select(".tz-mp span") if txt(s))
    data_note = txt(fig.select_one(".tz-data"))

    body = (
        f'<div class="tzv-kpis">{"".join(kpis)}</div>'
        '<div class="tzv-body">'
        f'<section class="tzv-hex">{hex_head}<div class="tzv-hex-rows">{"".join(hex_rows)}</div>'
        + (f'<div class="tzv-hnote">{esc(hnote)}</div>' if hnote else "") + '</section>'
        f'<section class="tzv-mei">{mei_head}<div class="tzv-guas">{"".join(gua_cols)}</div>'
        + (f'<div class="tzv-mp">{mp}</div>' if mp else "") + '</section></div>'
        + (f'<div class="tzv-data">{esc(data_note)}</div>' if data_note else ""))
    new = soup_of(
        '<figure class="pan-card pn-touzi tz-pan tzv-pan" data-tzv3="1">'
        f'<figcaption class="pan-cap tz-cap xv-cap"><b>{xv_seal("判", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        f'<div class="tzv-title">{esc(title_txt)}</div>' + body + '</figure>')
    if new is not None:
        fig.replace_with(new)


def xv_tone_class(tone):
    tone = (tone or "").strip()
    return (" " + tone) if tone else ""


def _tz_v3(soup):
    _tz_v3_pan(soup)
    _tz_v3_caps(soup)


_tz_v3_prev_polish = polish


def _tz_v5_trials(soup):
    """两次试排 → 双窗校勘谱：插入列头（维度 / 单窗盘 / 多窗盘 / 差在哪）。"""
    trials = soup.select_one(".tz-trials")
    if trials is None or trials.select_one(".tz-tr-head") is not None:
        return
    head = soup_of(
        '<div class="tz-tr-head"><span>对照维度</span><span>单窗盘（主判）</span>'
        '<span>多窗盘（对照）</span><span>差在哪</span></div>')
    if head is None:
        return
    cap = trials.select_one(":scope > .tz-cap")
    if cap is not None:
        cap.insert_after(head)
    else:
        trials.insert(0, head)


def _tz_v5_says(soup):
    """方向断语序号统一两位数，首条作主断（CSS 负责置信三段刻度）。"""
    says = soup.select_one(".tz-says")
    if says is None:
        return
    for i, say in enumerate(says.select(":scope > .tz-say"), 1):
        hb = say.select_one(":scope > header > b")
        if hb is not None and re.fullmatch(r"\d{1,2}", txt(hb)):
            hb.string = f"{i:02d}"


def _tz_v5_steps(soup):
    """三行纸：01–03 → 一/二/三；尾注重排为「注」印 + 标题正文。"""
    steps = soup.select_one(".tz-steps")
    if steps is None:
        return
    cn = {"01": "一", "02": "二", "03": "三", "1": "一", "2": "二", "3": "三"}
    for st in steps.select(":scope > .tz-step"):
        no = st.select_one(".tz-step-no")
        if no is not None and txt(no) in cn:
            no.string = cn[txt(no)]
    note = steps.select_one(":scope > .tz-steps-note")
    if note is not None and note.select_one(".tz-note-body") is None:
        b = note.find("b", recursive=False)
        p = note.find("p", recursive=False)
        b_html = inner(b) if b is not None else "注"
        p_html = inner(p) if p is not None else ""
        note.clear()
        note.append(soup_of('<i class="tz-note-seal">注</i>'))
        nb = soup_of(f'<div class="tz-note-body"><b>{b_html}</b><p>{p_html}</p></div>')
        if nb is not None:
            note.append(nb)


def _find_delim(raw, keys):
    for k in keys:
        i = raw.find(k)
        if i >= 0:
            return i, len(k)
    return -1, 0


def _tz_v5_recap(soup):
    """11.2 问事解读裸段落 → 问事回执（问 / 盘 / 记 三行判词帖）。"""
    for p in list(soup.select("p.source-p")):
        t = txt(p)
        if "你问的是" not in t or "盘给的是" not in t:
            continue
        raw = inner(p)
        ia, la = _find_delim(raw, ["盘给的是：", "盘给的是:"])
        im, lm = _find_delim(raw, ["换成一句你能记住的话：", "换成一句你能记住的话:"])
        if ia < 0 or im < 0 or im <= ia:
            continue
        q_raw = re.sub(r"^\s*你问的是\s*[:：]?\s*", "", raw[:ia].strip()).strip()
        a_raw = raw[ia + la:im].strip()
        m_raw = raw[im + lm:].strip()
        cap_html = (f'<div class="tz-cap xv-cap"><b>{xv_seal("收")}问事解读</b>'
                    '<span>你问的 · 盘给的 · 记这一句 —— 一段话收束全盘</span></div>')
        blocks = [
            ('tz-rc--q', '问', '你问的是', q_raw),
            ('tz-rc--a', '盘', '盘给的是', a_raw),
        ]
        if m_raw:
            blocks.append(('tz-rc--m', '记', '换成一句你能记住的话', m_raw))
        arts = "".join(
            f'<article class="tz-rc {cls}"><span class="tz-rc-tag">{tag}</span>'
            f'<div class="tz-rc-b"><i>{lab}</i><p class="tz-rc-v">{val}</p></div></article>'
            for cls, tag, lab, val in blocks if val)
        if not arts:
            continue
        new = soup_of(
            f'<div class="tz-recap tz-panel" data-tzv5="1">{cap_html}'
            f'<div class="tz-rc-list">{arts}</div></div>')
        if new is not None:
            p.replace_with(new)


def _tz_v5(soup):
    if soup.body is not None and soup.body.get("data-tzv5") == "1":
        return
    _tz_v5_trials(soup)
    _tz_v5_says(soup)
    _tz_v5_steps(soup)
    _tz_v5_recap(soup)
    if soup.body is not None:
        soup.body["data-tzv5"] = "1"


def _tz_v7_add(el, *names):
    cls = list(el.get("class") or [])
    for n in names:
        if n and n not in cls:
            cls.append(n)
    el["class"] = cls


def _tz_v7_drop(el, *names):
    el["class"] = [c for c in (el.get("class") or []) if c not in names]


def _tz_v7_fill(items):
    """两列谱格流式标注：左右栏发丝线 + 尾行落单补满行（杜绝灰底空格）。"""
    col = 0
    last_regular = None

    def promote(it):
        _tz_v7_drop(it, "tz-col-l")
        _tz_v7_add(it, "tz-col-r", "tz-full")

    for it in items:
        if "wide" in (it.get("class") or []):
            if col == 1 and last_regular is not None:
                promote(last_regular)
            _tz_v7_drop(it, "tz-col-l")
            _tz_v7_add(it, "tz-col-r")
            col = 0
            last_regular = None
            continue
        if col == 0:
            _tz_v7_drop(it, "tz-col-r")
            _tz_v7_add(it, "tz-col-l")
            col = 1
            last_regular = it
        else:
            _tz_v7_drop(it, "tz-col-l")
            _tz_v7_add(it, "tz-col-r")
            col = 0
            last_regular = None
    if col == 1 and last_regular is not None:
        promote(last_regular)


def _tz_v7(soup):
    """投资占验 v7 典藏重排：八件图鉴重设计（仅投资占验注入，幂等 data-tzv7）。

    1) 主判盘 KPI：把「节点」长值拆为时间轴筹码（.tzv-kpi--nodes）；
    2) 双列谱格去灰底空块：tz-facts / tz-views / tzi-grid / tz-verify 改发丝线分栏，
       尾行落单自动补满行（.tz-full），左右栏标 .tz-col-l / .tz-col-r；
    3) 影响谱分组补语义类（.tzi-group--dec/fix/img/tick）；
    4) 数据交叉验证按「术数侧 / 数据侧 / 三态判定 / 处理」分色，三态判定独占整行。
    """
    body = soup.body or soup
    if body.get("data-tzv7") == "1":
        return

    # 1) 主判盘 KPI：节点长值 → 时间轴筹码
    for kpi in soup.select(".tzv-kpi"):
        lab_el = kpi.find("i")
        b = kpi.find("b")
        if lab_el is not None and txt(lab_el) == "节点" and b is not None:
            _tz_v7_add(kpi, "tzv-kpi--nodes")
            raw = txt(b)
            parts = [p.strip() for p in re.split(r"\s*[·•・]\s*", raw) if p.strip()]
            if len(parts) >= 2:
                b.clear()
                _tz_v7_add(b, "tzv-node-track")
                for i, part in enumerate(parts):
                    chip = soup.new_tag("span")
                    cls = ["tzv-node-chip"]
                    if i == 0:
                        cls.append("is-first")
                    if i == len(parts) - 1:
                        cls.append("is-last")
                    chip["class"] = cls
                    chip.string = part
                    b.append(chip)

    # 2) 双列谱格：补满行 + 左右栏
    for sel, token in ((".tz-facts", "tz-fact"), (".tz-views", "tz-vw"),
                       (".tzi-grid", "tzi-card")):
        for host in soup.select(sel):
            items = [k for k in host.find_all(recursive=False)
                     if token in (k.get("class") or [])]
            _tz_v7_fill(items)

    # 3) 影响谱分组语义色
    for grp in soup.select(".tzi-group"):
        tone = ""
        for card in grp.select(".tzi-card"):
            cl = card.get("class") or []
            for t in ("dec", "fix", "img", "tick"):
                if "tzi-" + t in cl:
                    tone = t
                    break
            if tone:
                break
        if tone:
            _tz_v7_add(grp, "tzi-group--" + tone)

    # 4) 数据交叉验证：三类识别 + 三态判定整行 + 尾行补满
    for host in soup.select(".tz-verify"):
        items = [k for k in host.find_all(recursive=False)
                 if "tz-vf" in (k.get("class") or [])]
        for it in items:
            hdr = txt(it.find("header"))
            if "术数侧" in hdr:
                _tz_v7_add(it, "tz-vf--shu")
            elif "数据侧" in hdr:
                _tz_v7_add(it, "tz-vf--data")
            elif "三态" in hdr or "判定" in hdr:
                _tz_v7_add(it, "tz-vf--verdict")
            elif "处理" in hdr:
                _tz_v7_add(it, "tz-vf--act")
            elif "其余" in hdr:
                _tz_v7_add(it, "tz-vf--rest")
            else:
                _tz_v7_add(it, "tz-vf--misc")
        col = 0
        last_regular = None
        for it in items:
            if "tz-vf--verdict" in (it.get("class") or []):
                _tz_v7_drop(it, "tz-col-l")
                _tz_v7_add(it, "tz-col-r")
                if col == 1 and last_regular is not None:
                    _tz_v7_drop(last_regular, "tz-col-l")
                    _tz_v7_add(last_regular, "tz-col-r", "tz-full")
                col = 0
                last_regular = None
                continue
            if col == 0:
                _tz_v7_drop(it, "tz-col-r")
                _tz_v7_add(it, "tz-col-l")
                col = 1
                last_regular = it
            else:
                _tz_v7_drop(it, "tz-col-l")
                _tz_v7_add(it, "tz-col-r")
                col = 0
                last_regular = None
        if col == 1 and last_regular is not None:
            _tz_v7_drop(last_regular, "tz-col-l")
            _tz_v7_add(last_regular, "tz-col-r", "tz-full")

    body["data-tzv7"] = "1"


def polish(soup):
    _tz_v3_prev_polish(soup)
    _tz_v3(soup)
    _tz_v5(soup)
    _tz_v7(soup)
    return soup


CSS_TZ_V3 = r"""
/* ===== 12 投资占验 v3 典藏重设计：六爻 × 梅花主判盘 + 墨印题头 ===== */
body figure.pan-card.tzv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .tzv-title{padding:2.4mm 4.2mm 2mm!important;background:#FCFBF8!important;
  font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important;
  border-bottom:.5pt solid var(--line)!important}
body .tzv-kpis{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(30mm,1fr))!important;
  gap:1px!important;background:var(--line2)!important;border-bottom:.5pt solid var(--line2)!important}
body .tzv-kpi{display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important;
  padding:2.4mm 3.8mm 2.2mm!important;background:#fff!important;border-top:2pt solid var(--line2)!important}
body .tzv-kpi i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .tzv-kpi b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;
  line-height:1.4!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .tzv-kpi.fox{border-top-color:var(--fox-deep)!important}
body .tzv-kpi.fox b{color:var(--fox-deep)!important}
body .tzv-kpi.jade{border-top-color:var(--jade-deep)!important}
body .tzv-kpi.jade b{color:var(--jade-deep)!important}
body .tzv-kpi.cin{border-top-color:var(--cinnabar)!important}
body .tzv-kpi.cin b{color:var(--cinnabar)!important}
body .tzv-body{display:grid!important;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr)!important;
  gap:0!important;align-items:stretch!important}
body .tzv-hex,body .tzv-mei{min-width:0!important;display:flex!important;flex-direction:column!important}
body .tzv-hex{border-right:.5pt solid var(--line2)!important}
body .tzv-sec-h{display:flex!important;align-items:center!important;gap:1.8mm!important;flex-wrap:wrap!important;
  padding:2.6mm 4mm 2.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tzv-sec-h b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .tzv-sec-h span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body .tzv-hex-rows{display:flex!important;flex-direction:column!important;flex:1 1 auto!important}
body .tzv-hrow{display:grid!important;grid-template-columns:7mm 14mm 18mm minmax(20mm,1fr) auto!important;
  align-items:center!important;gap:2mm!important;min-width:0!important;padding:2.2mm 4mm!important;
  border-bottom:.5pt solid var(--line)!important;background:#fff!important;border-left:2pt solid transparent!important}
body .tzv-hrow:last-child{border-bottom:0!important}
body .tzv-hrow--ochre{border-left-color:var(--ochre)!important}
body .tzv-hrow--cin{border-left-color:var(--cinnabar)!important}
body .tzv-hrow--jade{border-left-color:var(--jade-deep)!important}
body .tzv-hrow--blue{border-left-color:var(--blue)!important}
body .tzv-hrow--ink{border-left-color:var(--ink)!important}
body .tzv-hrow.moving{background:#FFFCF7!important}
body .tzv-hpos{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:6mm!important;height:6mm!important;font-family:var(--serif)!important;font-size:7.6pt!important;
  font-weight:800!important;line-height:1!important;color:var(--ink2)!important;
  background:#FCFBF8!important;border:.5pt solid var(--line2)!important}
body .tzv-hshen{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
  color:var(--muted)!important;line-height:1.5!important;white-space:nowrap!important}
body .tzv-hq{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  color:var(--ink)!important;line-height:1.5!important;white-space:nowrap!important}
body .tzv-hrow--ochre .tzv-hq b{color:var(--ochre)!important}
body .tzv-hrow--cin .tzv-hq b{color:var(--cinnabar)!important}
body .tzv-hrow--jade .tzv-hq b{color:var(--jade-deep)!important}
body .tzv-hrow--blue .tzv-hq b{color:var(--blue)!important}
body .tzv-hq i{font-style:normal!important;margin-left:1.2mm!important;font-family:var(--serif)!important;
  font-size:8.8pt!important;font-weight:800!important;color:var(--ink)!important;
  padding:0 1mm!important;border-bottom:1.4pt solid var(--ink)!important}
body .tzv-bar{display:flex!important;gap:4mm!important;height:3mm!important;align-items:stretch!important;min-width:18mm!important}
body .tzv-bar b{display:block!important;flex:1 1 0!important;height:100%!important;background:var(--ink)!important}
body .tzv-hrow.moving .tzv-bar b{background:var(--fox-deep)!important}
body .tzv-htags{display:flex!important;gap:1mm!important;justify-content:flex-end!important;min-width:10mm!important}
body .tzv-tag{font-style:normal!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
  min-width:4.8mm!important;height:4.8mm!important;padding:0 1mm!important;font-family:var(--serif)!important;
  font-size:6.6pt!important;font-weight:800!important;line-height:1!important;color:var(--ink2)!important;
  border:.5pt solid var(--line2)!important;background:#fff!important}
body .tzv-tag.hot{color:#fff!important;background:var(--fox-deep)!important;border-color:var(--fox-deep)!important}
body .tzv-hnote{padding:2.2mm 4mm 2.4mm!important;border-top:.5pt dotted var(--line2)!important;
  font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
  line-height:1.7!important;color:var(--muted)!important;background:#FCFBF8!important}
body .tzv-guas{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important;flex:1 1 auto!important}
body .tzv-gua{display:flex!important;flex-direction:column!important;align-items:center!important;gap:1.6mm!important;
  min-width:0!important;padding:3mm 1.4mm!important;background:#fff!important}
body .tzv-gua>span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.16em!important;text-indent:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .tzv-gua>b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
  letter-spacing:.02em!important;color:var(--ink)!important;line-height:1.35!important;
  white-space:nowrap!important;overflow-wrap:anywhere!important;text-align:center!important}
body .tzv-glines{display:flex!important;flex-direction:column!important;gap:1.6mm!important;width:100%!important;
  max-width:24mm!important;margin:0 auto!important}
body .tzv-gb{display:flex!important;gap:3mm!important;height:2.2mm!important}
body .tzv-gb b{display:block!important;flex:1 1 0!important;height:100%!important;background:var(--ink)!important}
body .tzv-gb.moving b{background:var(--fox-deep)!important}
body .tzv-mp{display:flex!important;flex-wrap:wrap!important;gap:1.2mm 2.4mm!important;
  padding:2.6mm 3.6mm!important;border-top:.5pt solid var(--line2)!important;background:#FCFBF8!important}
body .tzv-mp span{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
  line-height:1.65!important;color:var(--ink2)!important}
body .tzv-data{padding:2.2mm 4.2mm!important;border-top:.5pt solid var(--line2)!important;
  font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:600!important;
  line-height:1.6!important;color:var(--muted)!important;background:#FCFBF8!important}
body figure.pan-card.tzv-pan .pan-foot{display:none!important}
@media (max-width:860px){
  body .tzv-body{grid-template-columns:1fr!important}
  body .tzv-hex{border-right:0!important;border-bottom:.5pt solid var(--line2)!important}
  body .tzv-hrow{grid-template-columns:7mm 13mm 17mm minmax(14mm,1fr) auto!important;gap:1.4mm!important;padding:2mm 3.4mm!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
@media (max-width:520px){
  body .tzv-hrow{grid-template-columns:7mm 17mm minmax(12mm,1fr) auto!important}
  body .tzv-hshen{display:none!important}
}
"""
CSS_TZ_V5 = r"""
/* ===== 12 投资占验 v5 典藏重排：双窗校勘谱 / 定案判词 / 四断语谱 / 三行笺 / 问事回执 ===== */

/* —— 2.3 两次试排的盘面分歧 → 双窗校勘谱 —— */
body .tz-trials{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;gap:0!important;
  background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-trials>.tz-cap{display:flex!important;margin:0!important;padding:2.4mm 4mm 1.8mm!important;
  background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-tr-head{display:grid!important;grid-template-columns:32mm minmax(0,1fr) minmax(0,1fr) 54mm!important;
  gap:0!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-tr-head>span{padding:1.5mm 4mm 1.3mm!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.12em!important;line-height:1.5!important;color:var(--muted)!important}
body .tz-tr-head>span:first-child{letter-spacing:.18em!important;color:var(--ink2)!important}
body .tz-tr-head>span+span{border-left:.5pt solid var(--line)!important}
body .tz-tr-head>span:nth-child(2){color:var(--fox-deep)!important}
body .tz-tr-head>span:nth-child(3){color:var(--ochre)!important}
body .tz-tr-head>span:nth-child(4){color:var(--cinnabar)!important}
body .tz-trials>.tz-tr{display:grid!important;grid-template-columns:32mm minmax(0,1fr) minmax(0,1fr) 54mm!important;
  align-items:stretch!important;gap:0!important;min-width:0!important;flex:none!important;width:auto!important;
  padding:0!important;background:#fff!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body .tz-trials>.tz-tr:last-of-type{border-bottom:0!important}
body .tz-trials>.tz-tr>header{display:flex!important;align-items:center!important;gap:2mm!important;min-width:0!important;
  padding:3.2mm 4mm!important;background:#FCFBF8!important;border:0!important}
body .tz-trials>.tz-tr>header b{display:inline-flex!important;align-items:flex-start!important;gap:1.8mm!important;
  font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;letter-spacing:.04em!important;
  line-height:1.55!important;color:var(--ink)!important}
body .tz-trials>.tz-tr>header b::before{content:"";flex:0 0 auto;width:1.5mm;height:1.5mm;margin-top:1.55mm;
  background:var(--fox-deep)!important}
body .tz-trials>.tz-tr>.tz-tr-row{display:flex!important;flex-direction:column!important;justify-content:center!important;
  gap:.8mm!important;min-width:0!important;margin:0!important;padding:2.8mm 4mm!important;border:0!important;
  border-left:.5pt solid var(--line)!important;background:#fff!important;font-family:var(--serif)!important;
  font-size:9.4pt!important;font-weight:700!important;line-height:1.68!important;color:var(--ink)!important}
body .tz-trials>.tz-tr>.tz-tr-row.alt{background:#FDFAF6!important}
body .tz-trials>.tz-tr>.tz-tr-row>i{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.14em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .tz-trials>.tz-tr>.tz-tr-row>i::before{content:"";display:inline-block!important;width:1.2mm!important;
  height:1.2mm!important;background:var(--fox-deep)!important}
body .tz-trials>.tz-tr>.tz-tr-row.alt>i{color:var(--ochre)!important}
body .tz-trials>.tz-tr>.tz-tr-row.alt>i::before{background:var(--ochre)!important}
body .tz-trials>.tz-tr>.tz-tr-row>span{display:block!important;min-width:0!important;overflow-wrap:anywhere!important}
body .tz-trials>.tz-tr>.tz-tr-diff{position:relative!important;display:flex!important;flex-direction:column!important;
  justify-content:center!important;gap:.8mm!important;min-width:0!important;margin:0!important;
  padding:2.8mm 4mm 2.8mm 5mm!important;border:0!important;border-left:.5pt solid var(--line)!important;
  background:#FFFCFA!important;font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;
  line-height:1.65!important;color:var(--ink)!important}
body .tz-trials>.tz-tr>.tz-tr-diff::before{content:"";position:absolute!important;left:0;top:3.4mm;bottom:3.4mm;
  width:1.6mm!important;background:var(--cinnabar)!important}
body .tz-trials>.tz-tr>.tz-tr-diff>i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--cinnabar)!important;line-height:1.4!important}

/* —— 2.2 主判定案 → 定案判词谱 —— */
body .tz-rulings.tz-panel{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
  background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-rulings>.tz-cap{display:flex!important;margin:0!important;padding:2.4mm 4mm 1.8mm!important;
  background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-rulings>.tz-rl{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;
  column-gap:4mm!important;align-items:start!important;min-width:0!important;padding:4.2mm 5mm 4mm!important;
  background:#fff!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body .tz-rulings>.tz-rl:last-child{border-bottom:0!important}
body .tz-rulings>.tz-rl:first-of-type{background:#FDFBF7!important;box-shadow:inset 2.4mm 0 0 var(--fox-deep)!important;
  padding-left:6.4mm!important}
body .tz-rulings>.tz-rl>.tz-rl-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:9mm!important;height:9mm!important;margin-top:.2mm!important;font-family:var(--serif)!important;
  font-size:10.4pt!important;font-weight:800!important;letter-spacing:0!important;line-height:1!important;
  color:var(--fox-deep)!important;background:#fff!important;border:1pt solid var(--fox-deep)!important;
  box-sizing:border-box!important}
body .tz-rulings>.tz-rl:first-of-type>.tz-rl-no{background:var(--fox-deep)!important;color:#fff!important}
body .tz-rulings>.tz-rl>.tz-rl-v{min-width:0!important;font-family:var(--serif)!important;font-size:9.6pt!important;
  font-weight:600!important;line-height:1.95!important;color:var(--ink2)!important}
body .tz-rulings>.tz-rl>.tz-rl-v b{font-weight:800!important;color:var(--ink)!important;
  background:linear-gradient(transparent 72%,var(--fox-soft) 72%)!important;padding:0 .2mm!important}

/* —— 7.1 方向断语 → 四断语谱（左序 / 中断语与依据 / 右置信三段尺） —— */
body .tz-says{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;gap:0!important;
  background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-says>.tz-cap{display:flex!important;margin:0!important;padding:2.4mm 4mm 1.8mm!important;
  background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-says>.tz-say{position:relative!important;display:grid!important;
  grid-template-columns:12mm minmax(0,1fr) 31mm!important;grid-template-rows:auto auto!important;
  column-gap:4mm!important;row-gap:0!important;align-items:start!important;min-width:0!important;
  padding:3.8mm 5mm!important;background:#fff!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
  box-shadow:none!important}
body .tz-says>.tz-say:last-child{border-bottom:0!important}
body .tz-says>.tz-say:first-of-type{background:#FCFBF8!important;box-shadow:inset 2.4mm 0 0 var(--fox-deep)!important;
  padding-left:6.4mm!important}
body .tz-says>.tz-say>header{display:contents!important}
body .tz-says>.tz-say>header>b{grid-column:1!important;grid-row:1 / span 2!important;align-self:start!important;
  font-family:var(--serif)!important;font-size:13.5pt!important;font-weight:700!important;line-height:1.15!important;
  color:var(--faint)!important;letter-spacing:.01em!important}
body .tz-says>.tz-say:first-of-type>header>b{font-size:17pt!important;color:var(--fox-deep)!important}
body .tz-says>.tz-say>.tz-say-main{grid-column:2!important;grid-row:1!important;margin:0!important;
  font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;line-height:1.78!important;
  color:var(--ink)!important}
body .tz-says>.tz-say:first-of-type>.tz-say-main{font-size:11.6pt!important;line-height:1.75!important}
body .tz-says>.tz-say>.tz-say-main b{font-weight:800!important;color:var(--ink)!important}
body .tz-says>.tz-say>.tz-say-why{grid-column:2!important;grid-row:2!important;margin:1.8mm 0 0!important;
  padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}
body .tz-says>.tz-say>.tz-say-why i{display:inline-block!important;margin-right:2mm!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.14em!important;
  color:var(--fox-deep)!important}
body .tz-says>.tz-say>header>em{grid-column:3!important;grid-row:1 / span 2!important;justify-self:end!important;
  align-self:start!important;display:inline-flex!important;flex-direction:column!important;align-items:flex-end!important;
  gap:1.2mm!important;margin:0!important;padding:0!important;border:0!important;background:none!important;
  box-shadow:none!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important;
  white-space:nowrap!important}
body .tz-says>.tz-say>header>em::before{content:""!important;display:block!important;width:14.2mm!important;
  height:1.8mm!important;background:linear-gradient(90deg,var(--line2) 0 4.2mm,transparent 4.2mm 5mm,var(--line2) 5mm 9.2mm,transparent 9.2mm 10mm,var(--line2) 10mm 14.2mm)!important}
body .tz-says>.tz-say>header>em.tz-cf-high{color:var(--jade-deep)!important}
body .tz-says>.tz-say>header>em.tz-cf-high::before{background:linear-gradient(90deg,var(--jade-deep) 0 4.2mm,transparent 4.2mm 5mm,var(--jade-deep) 5mm 9.2mm,transparent 9.2mm 10mm,var(--jade-deep) 10mm 14.2mm)!important}
body .tz-says>.tz-say>header>em.tz-cf-mid{color:var(--ochre)!important}
body .tz-says>.tz-say>header>em.tz-cf-mid::before{background:linear-gradient(90deg,var(--ochre) 0 4.2mm,transparent 4.2mm 5mm,var(--ochre) 5mm 9.2mm,transparent 9.2mm 10mm,var(--line2) 10mm 14.2mm)!important}
body .tz-says>.tz-say>header>em.tz-cf-low{color:var(--cinnabar)!important}
body .tz-says>.tz-say>header>em.tz-cf-low::before{background:linear-gradient(90deg,var(--cinnabar) 0 4.2mm,transparent 4.2mm 5mm,var(--line2) 5mm 9.2mm,transparent 9.2mm 10mm,var(--line2) 10mm 14.2mm)!important}

/* —— 10.5 今日一小步 · 三行纸 → 朱丝栏三行笺 —— */
body .tz-steps.tz-panel{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
  background:#FDFBF7!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-steps>.tz-cap{display:flex!important;margin:0!important;padding:2.4mm 4.4mm 1.8mm!important;
  background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-steps>.tz-step{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;
  column-gap:4mm!important;align-items:start!important;min-width:0!important;padding:4.4mm 5mm 3.4mm!important;
  background:transparent!important;border:0!important}
body .tz-steps>.tz-step>.tz-step-no{display:flex!important;flex-direction:column!important;align-items:center!important;
  justify-content:flex-start!important;gap:.6mm!important;font-family:var(--serif)!important;font-size:22pt!important;
  font-weight:700!important;line-height:1.1!important;color:var(--fox-deep)!important;letter-spacing:0!important}
body .tz-steps>.tz-step>.tz-step-no::after{content:"行"!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.2em!important;text-indent:.2em!important;color:var(--muted)!important;
  line-height:1.2!important}
body .tz-steps>.tz-step>.tz-step-b{display:flex!important;flex-direction:column!important;gap:1.4mm!important;
  min-width:0!important;padding-top:.8mm!important}
body .tz-steps>.tz-step>.tz-step-b>b{display:block!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.18em!important;color:var(--muted)!important;line-height:1.4!important}
body .tz-steps>.tz-step>.tz-step-b>b::before{content:"";display:inline-block!important;width:1.4mm!important;
  height:1.4mm!important;margin-right:1.6mm!important;background:var(--fox-deep)!important;vertical-align:.08em!important}
body .tz-steps>.tz-step>.tz-step-b>p{margin:0!important;padding:0 0 5.2mm!important;font-family:var(--serif)!important;
  font-size:10.2pt!important;font-weight:600!important;line-height:1.85!important;color:var(--ink2)!important;
  border-bottom:.5pt solid var(--line)!important}
body .tz-steps>.tz-step>.tz-step-b>p b{font-weight:800!important;color:var(--ink)!important}
body .tz-steps>.tz-steps-note{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;
  column-gap:4mm!important;align-items:start!important;margin:0!important;padding:4.2mm 5mm 4.4mm!important;
  background:#FCFBF8!important;border-top:1pt solid var(--ink)!important}
body .tz-steps>.tz-steps-note>.tz-note-seal{display:inline-flex!important;align-items:center!important;
  justify-content:center!important;width:8mm!important;height:8mm!important;margin:0 auto!important;
  background:var(--ink)!important;color:#fff!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:10.4pt!important;font-weight:800!important;line-height:1!important}
body .tz-steps>.tz-steps-note>.tz-note-body{min-width:0!important}
body .tz-steps>.tz-steps-note>.tz-note-body>b{display:block!important;padding-bottom:1.4mm!important;
  border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:10.4pt!important;
  font-weight:800!important;letter-spacing:.04em!important;line-height:1.5!important;color:var(--ink)!important}
body .tz-steps>.tz-steps-note>.tz-note-body>b::before{content:none!important}
body .tz-steps>.tz-steps-note>.tz-note-body>p{margin:1.8mm 0 0!important;font-family:var(--serif)!important;
  font-size:8.8pt!important;font-weight:600!important;line-height:1.9!important;color:var(--ink2)!important}
body .tz-steps>.tz-steps-note>.tz-note-body>p b{font-weight:800!important;color:var(--ink)!important}

/* —— 11.2 问事解读 → 问事回执（问 / 盘 / 记 三段判词帖） —— */
body .tz-recap.tz-panel{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
  background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-recap>.tz-cap{display:flex!important;margin:0!important;padding:2.4mm 4mm 1.8mm!important;
  background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-recap>.tz-rc-list{display:flex!important;flex-direction:column!important}
body .tz-recap>.tz-rc-list>.tz-rc{display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;
  column-gap:4mm!important;align-items:start!important;min-width:0!important;padding:3.8mm 5mm!important;
  background:#fff!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body .tz-recap>.tz-rc-list>.tz-rc:last-child{border-bottom:0!important}
body .tz-recap>.tz-rc-list>.tz-rc>.tz-rc-tag{display:inline-flex!important;align-items:center!important;
  justify-content:center!important;width:8.6mm!important;height:8.6mm!important;margin-top:.2mm!important;
  background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10.6pt!important;
  font-weight:800!important;line-height:1!important}
body .tz-recap>.tz-rc-list>.tz-rc--q>.tz-rc-tag{background:var(--fox-deep)!important}
body .tz-recap>.tz-rc-list>.tz-rc--m>.tz-rc-tag{background:var(--jade-deep)!important}
body .tz-recap>.tz-rc-list>.tz-rc>.tz-rc-b{min-width:0!important}
body .tz-rc-b>i{display:block!important;margin-bottom:1mm!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;letter-spacing:.16em!important;
  color:var(--muted)!important;line-height:1.5!important}
body .tz-rc-b>p.tz-rc-v{margin:0!important;font-family:var(--serif)!important;font-size:10pt!important;
  font-weight:600!important;line-height:1.85!important;color:var(--ink2)!important}
body .tz-rc-b>p.tz-rc-v b{font-weight:800!important;color:var(--ink)!important}
body .tz-recap>.tz-rc-list>.tz-rc--m{background:#FCFBF8!important;box-shadow:inset 2.4mm 0 0 var(--jade-deep)!important;
  padding-left:6.4mm!important}
body .tz-recap>.tz-rc-list>.tz-rc--m>.tz-rc-b>p.tz-rc-v{font-size:11.8pt!important;font-weight:800!important;
  line-height:1.85!important;color:var(--ink)!important}

@media screen and (max-width:760px){
  body .tz-tr-head{display:none!important}
  body .tz-trials>.tz-tr{grid-template-columns:1fr 1fr!important}
  body .tz-trials>.tz-tr>header{grid-column:1/-1!important;padding:2.6mm 4mm 2mm!important;
    border-bottom:.5pt solid var(--line)!important}
  body .tz-trials>.tz-tr>.tz-tr-row{padding:2.6mm 4mm!important;border-left:0!important}
  body .tz-trials>.tz-tr>.tz-tr-row.alt{border-left:.5pt solid var(--line)!important}
  body .tz-trials>.tz-tr>.tz-tr-diff{grid-column:1/-1!important;border-left:0!important;
    border-top:.5pt dotted var(--line2)!important;padding:2.6mm 4mm 2.6mm 5mm!important;
    flex-direction:row!important;align-items:baseline!important;flex-wrap:wrap!important;gap:1mm 2.4mm!important}
  body .tz-trials>.tz-tr>.tz-tr-diff::before{top:2.4mm!important;bottom:2.4mm!important}
  body .tz-says>.tz-say{grid-template-columns:11mm minmax(0,1fr)!important;grid-template-rows:auto auto auto!important;
    row-gap:1mm!important;padding:3.4mm 4mm!important}
  body .tz-says>.tz-say:first-of-type{padding-left:5.4mm!important;box-shadow:inset 2mm 0 0 var(--fox-deep)!important}
  body .tz-says>.tz-say>header>b{grid-row:1!important;font-size:13pt!important}
  body .tz-says>.tz-say>.tz-say-main{grid-column:2!important;grid-row:1!important}
  body .tz-says>.tz-say>.tz-say-why{grid-column:2!important;grid-row:2!important}
  body .tz-says>.tz-say>header>em{grid-column:2!important;grid-row:3!important;justify-self:start!important;
    align-items:center!important;flex-direction:row!important;gap:2mm!important;margin-top:1.4mm!important}
  body .tz-steps>.tz-step{grid-template-columns:16mm minmax(0,1fr)!important;column-gap:3mm!important;
    padding:3.8mm 4mm 3mm!important}
  body .tz-steps>.tz-step>.tz-step-no{font-size:18pt!important}
  body .tz-steps>.tz-steps-note{grid-template-columns:16mm minmax(0,1fr)!important;column-gap:3mm!important;
    padding:3.6mm 4mm!important}
  body .tz-recap>.tz-rc-list>.tz-rc{grid-template-columns:14mm minmax(0,1fr)!important;column-gap:3mm!important;
    padding:3.2mm 4mm!important}
  body .tz-recap>.tz-rc-list>.tz-rc--m{padding-left:5.2mm!important;box-shadow:inset 2mm 0 0 var(--jade-deep)!important}
}
"""
CSS_TZ_V6 = r"""
/* ===== 12 投资占验 v6 线框治理（2026-12-21）：图鉴去左右侧框，只留上下墨线 =====
   对齐金口诀等报告的纸本版式：外框不再要左右两条细线，靠上下 1pt 墨线定界，
   内部仍保留发丝线分栏与行分隔。 */
body .tz-panel,
body .tz-pan,
body figure.pan-card.tzv-pan,
body figure.pan-card.tz-pan,
body .tz-trials,
body .tz-rulings.tz-panel,
body .tz-says,
body .tz-steps.tz-panel,
body .tz-recap.tz-panel,
body .tz-gloss,
body .at-gloss,
body .tz-lines,
body .tz-meihua,
body .tz-sector,
body .tz-qa,
body .tz-nodes,
body .tz-verify,
body .tz-risks,
body .tz-six,
body .tz-windows,
body .tz-bound,
body .tz-bound.tz-panel,
body .tz-impact,
body .tz-meta{
  border-left:0!important;border-right:0!important;
}
body .tz-panel,
body .tz-pan,
body figure.pan-card.tzv-pan,
body figure.pan-card.tz-pan,
body .tz-trials,
body .tz-rulings.tz-panel,
body .tz-says,
body .tz-steps.tz-panel,
body .tz-recap.tz-panel,
body .tz-gloss,
body .at-gloss,
body .tz-lines,
body .tz-meihua,
body .tz-sector,
body .tz-qa,
body .tz-nodes,
body .tz-verify,
body .tz-risks,
body .tz-six,
body .tz-windows{
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;
}
body figure.pan-card.tzv-pan,body figure.pan-card.tz-pan{border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
"""
CSS_TZ_V7 = r"""
/* ===== 12 投资占验 v7 典藏重排（2026-12-21）：八件图鉴重设计 =====
   要目谱 / 影响谱册 / 主判盘 KPI（节点时间轴）/ 观景谱 / 节奏谱 /
   数据校核帖 / 归行考据帖 / 墨印题头；纸白底 + 发丝线 + 全谱格无灰底空格。 */

/* —— 题头：墨印笺头 —— */
body .tz-cap{display:flex!important;align-items:center!important;justify-content:space-between!important;
  gap:3.2mm!important;flex-wrap:nowrap!important;margin:0!important;
  padding:2.8mm 4.4mm 2.2mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .tz-cap b{display:inline-flex!important;align-items:center!important;justify-content:flex-start!important;
  gap:2mm!important;flex:0 0 auto!important;white-space:nowrap!important;
  font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
  letter-spacing:.15em!important;line-height:1.35!important;color:var(--ink)!important}
body .tz-cap b>.xv-seal{width:5.2mm!important;height:5.2mm!important;margin:0!important;
  font-size:6.8pt!important;transform:none!important}
body .tz-cap span{flex:1 1 auto!important;min-width:0!important;text-align:right!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
  letter-spacing:.09em!important;line-height:1.55!important;color:var(--muted)!important}
body .tz-cap span::before{content:""!important;display:inline-block!important;width:8mm!important;
  height:.5pt!important;margin-right:2.2mm!important;vertical-align:middle!important;
  background:var(--line2)!important}
body .tz-pan .pan-cap.tz-cap,body figure.tzv-pan>.pan-cap.tz-cap{
  display:flex!important;align-items:center!important;justify-content:space-between!important;
  gap:3.2mm!important;padding:2.8mm 4.4mm 2.2mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line)!important}
body .tz-pan .pan-cap.tz-cap b,body figure.tzv-pan>.pan-cap.tz-cap b{
  font-size:10.2pt!important;letter-spacing:.15em!important;gap:2mm!important}
body .tz-pan .pan-cap.tz-cap b>.xv-seal,body figure.tzv-pan>.pan-cap.tz-cap b>.xv-seal{
  width:5.2mm!important;height:5.2mm!important;font-size:6.8pt!important;transform:none!important}
body .tz-pan .pan-cap.tz-cap span,body figure.tzv-pan>.pan-cap.tz-cap span{
  font-size:5.8pt!important;letter-spacing:.09em!important;color:var(--muted)!important;text-align:right!important}

/* —— 要目谱（tz-facts）：双列札记，编号 + 发丝线，无灰底空格 —— */
body .tz-facts.tz-panel{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0!important;background:#fff!important;padding:0!important;counter-reset:tzfact!important;
  border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-facts.tz-panel>.tz-cap{grid-column:1/-1!important}
body .tz-facts>.tz-fact{position:relative!important;display:flex!important;flex-direction:column!important;
  gap:1.2mm!important;min-width:0!important;padding:3.4mm 4.4mm 3.3mm!important;
  background:#fff!important;border:0!important;border-top:.5pt solid var(--line)!important;
  border-right:.5pt solid var(--line)!important;box-shadow:none!important;
  counter-increment:tzfact!important;box-sizing:border-box!important}
body .tz-facts>.tz-fact.tz-col-r{border-right:0!important}
body .tz-facts>.tz-fact.wide,body .tz-facts>.tz-fact.tz-full{grid-column:1/-1!important;border-right:0!important}
body .tz-facts>.tz-fact.wide{background:#FDFBF7!important}
body .tz-facts>.tz-fact>.tz-fact-k{display:flex!important;align-items:center!important;
  font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.14em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .tz-facts>.tz-fact>.tz-fact-k::before{content:counter(tzfact,decimal-leading-zero)!important;
  font-family:var(--num)!important;font-size:7.2pt!important;font-weight:800!important;
  letter-spacing:.02em!important;color:var(--ink)!important;line-height:1!important;
  padding-right:1.8mm!important;margin-right:1.8mm!important;border-right:.5pt solid var(--line2)!important}
body .tz-facts>.tz-fact>.tz-fact-v{margin:0!important;font-family:var(--serif)!important;
  font-size:8.8pt!important;font-weight:600!important;line-height:1.84!important;
  color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .tz-facts>.tz-fact.wide>.tz-fact-v{font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .tz-facts>.tz-fact>.tz-fact-v b{font-weight:800!important;color:var(--ink)!important}

/* —— 影响谱册（tz-impact）：权重图谱 + 分组扉页 + 双列札卡 —— */
body .tz-impact{display:flex!important;flex-direction:column!important;padding:0!important;
  margin:3mm 0 5.6mm!important;background:#fff!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;
  overflow:hidden!important}
body .tzi-spectrum{padding:3.4mm 4.4mm 3mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line2)!important}
body .tzi-spec-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
  gap:3mm!important;flex-wrap:wrap!important;padding:0 0 2mm!important}
body .tzi-spec-top b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .tzi-spec-top span{font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.5!important}
body .tzi-bar{display:flex!important;gap:1.6mm!important;height:3.4mm!important;padding:0!important;
  background:none!important;border:0!important}
body .tzi-bar>i{display:block!important;height:100%!important;min-width:2mm!important;border-radius:0!important}
body .tzi-bar>.tzi-dec{background:var(--fox-deep)!important}
body .tzi-bar>.tzi-fix{background:var(--jade-deep)!important}
body .tzi-bar>.tzi-img{background:var(--blue)!important}
body .tzi-bar>.tzi-tick{background:var(--line2)!important}
body .tzi-legend{display:flex!important;flex-wrap:wrap!important;align-items:center!important;
  gap:0!important;padding:2.2mm 0 0!important;margin-top:2.2mm!important;
  border-top:.5pt dotted var(--line2)!important}
body .tzi-legend>span{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;
  padding:0 3.6mm 0 0!important;margin-right:3.6mm!important;
  border-right:.5pt solid var(--line2)!important;font-family:var(--sans)!important;
  font-size:6.1pt!important;font-weight:800!important;letter-spacing:.1em!important;
  color:var(--muted)!important;line-height:1.4!important}
body .tzi-legend>span:last-child{border-right:0!important;margin-right:0!important;padding-right:0!important}
body .tzi-legend>span>i{display:inline-block!important;width:2mm!important;height:2mm!important;flex:0 0 auto!important}
body .tzi-legend b{font-family:var(--num)!important;font-size:11pt!important;font-weight:700!important;
  letter-spacing:0!important;color:var(--ink)!important;line-height:1!important;margin-left:.4mm!important}
body .tzi-group{display:flex!important;flex-direction:column!important;background:#fff!important}
body .tzi-group-h{display:flex!important;align-items:center!important;gap:2mm!important;
  padding:2.8mm 4.4mm 2mm!important;background:#FCFBF8!important;
  border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line)!important}
body .tzi-spectrum+.tzi-group>.tzi-group-h{border-top:0!important}
body .tzi-group-h::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;
  height:1.6mm!important;background:var(--fox-deep)!important}
body .tzi-group--fix>.tzi-group-h::before{background:var(--jade-deep)!important}
body .tzi-group--img>.tzi-group-h::before{background:var(--blue)!important}
body .tzi-group--tick>.tzi-group-h::before{background:var(--line2)!important}
body .tzi-group-h b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;
  letter-spacing:.14em!important;color:var(--ink)!important;line-height:1.4!important}
body .tzi-group-h span{font-family:var(--sans)!important;font-size:6.1pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.5!important}
body .tzi-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0!important;background:#fff!important;padding:0!important}
body .tzi-grid>.tzi-card{position:relative!important;display:flex!important;flex-direction:column!important;
  min-width:0!important;padding:3.4mm 4.6mm 3.2mm 5.2mm!important;background:#fff!important;
  border:0!important;border-top:.5pt solid var(--line)!important;
  border-right:.5pt solid var(--line)!important;box-shadow:none!important;box-sizing:border-box!important}
body .tzi-grid>.tzi-card.tz-col-r{border-right:0!important}
body .tzi-grid>.tzi-card.tz-full{grid-column:1/-1!important;border-right:0!important}
body .tzi-grid>.tzi-card::before{content:""!important;position:absolute!important;left:0!important;
  top:2.8mm!important;bottom:2.8mm!important;width:1.4mm!important;background:var(--line2)!important}
body .tzi-grid>.tzi-card.tzi-dec::before{background:var(--fox-deep)!important}
body .tzi-grid>.tzi-card.tzi-fix::before{background:var(--jade-deep)!important}
body .tzi-grid>.tzi-card.tzi-img::before{background:var(--blue)!important}
body .tzi-grid>.tzi-card.tzi-tick::before{background:var(--line2)!important}
body .tzi-grid>.tzi-card>header{display:flex!important;align-items:baseline!important;
  justify-content:space-between!important;gap:2mm!important;padding:0!important;
  margin:0 0 1mm!important;border:0!important}
body .tzi-no{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;
  letter-spacing:.02em!important;color:var(--fox-deep)!important;line-height:1!important;opacity:.9!important}
body .tzi-grid>.tzi-card.tzi-fix .tzi-no{color:var(--jade-deep)!important}
body .tzi-grid>.tzi-card.tzi-img .tzi-no{color:var(--blue)!important}
body .tzi-grid>.tzi-card.tzi-tick .tzi-no{color:var(--muted)!important}
body .tzi-tag{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  padding:.25mm 1.8mm!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important;
  background:#FCFBF8!important;border:.5pt solid var(--line2)!important;line-height:1.6!important;
  white-space:nowrap!important}
body .tzi-grid>.tzi-card.tzi-dec .tzi-tag{color:var(--fox-deep)!important;border-color:var(--fox)!important;
  background:var(--fox-soft)!important}
body .tzi-grid>.tzi-card.tzi-fix .tzi-tag{color:var(--jade-deep)!important;border-color:var(--jade-deep)!important;
  background:var(--jade-wash)!important}
body .tzi-grid>.tzi-card.tzi-img .tzi-tag{color:var(--blue)!important;border-color:var(--blue)!important}
body .tzi-card h5{margin:0 0 1mm!important;font-family:var(--serif)!important;font-size:10.6pt!important;
  font-weight:800!important;letter-spacing:.06em!important;line-height:1.42!important;color:var(--ink)!important}
body .tzi-val{display:block!important;padding:0 0 1.6mm!important;margin:0 0 1.4mm!important;
  border:0!important;border-bottom:.5pt dotted var(--line2)!important;
  font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
  line-height:1.74!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .tzi-desc{margin:0!important;font-family:var(--sans)!important;font-size:7.1pt!important;
  font-weight:500!important;line-height:1.75!important;color:var(--muted)!important}

/* —— 主判盘 KPI：节点时间轴（替代挤在 30mm 格里的长串） —— */
body .tzv-kpis{display:flex!important;flex-wrap:nowrap!important;gap:0!important;padding:0!important;
  background:#fff!important;border-bottom:.5pt solid var(--line2)!important}
body .tzv-kpi{flex:1 1 0!important;min-width:0!important;display:flex!important;flex-direction:column!important;
  justify-content:center!important;gap:1mm!important;padding:2.8mm 4mm 2.6mm 4.2mm!important;
  background:#fff!important;border:0!important;border-top:2.2pt solid var(--line2)!important;
  border-left:.5pt solid var(--line)!important;box-sizing:border-box!important}
body .tzv-kpi:first-child{border-left:0!important}
body .tzv-kpi i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.2em!important;color:var(--muted)!important;line-height:1.3!important}
body .tzv-kpi b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:800!important;
  line-height:1.32!important;color:var(--ink)!important;letter-spacing:.02em!important;
  overflow-wrap:anywhere!important}
body .tzv-kpi.fox{border-top-color:var(--fox-deep)!important}
body .tzv-kpi.fox b{color:var(--fox-deep)!important}
body .tzv-kpi.jade{border-top-color:var(--jade-deep)!important}
body .tzv-kpi.jade b{color:var(--jade-deep)!important}
body .tzv-kpi.cin{border-top-color:var(--cinnabar)!important}
body .tzv-kpi.cin b{color:var(--cinnabar)!important}
body .tzv-kpi--nodes{flex:2.05 1 0!important;border-top-color:var(--ink)!important}
body .tzv-kpi--nodes b.tzv-node-track{display:flex!important;flex-wrap:wrap!important;align-items:center!important;
  gap:.8mm 2.2mm!important;font-family:var(--serif)!important;font-size:7.9pt!important;
  font-weight:700!important;line-height:1.5!important;color:var(--ink2)!important;letter-spacing:0!important}
body .tzv-node-chip{display:inline-flex!important;align-items:center!important;gap:1.1mm!important;
  white-space:nowrap!important}
body .tzv-node-chip::before{content:""!important;display:inline-block!important;width:1.2mm!important;
  height:1.2mm!important;background:var(--line2)!important}
body .tzv-node-chip.is-first{color:var(--fox-deep)!important}
body .tzv-node-chip.is-first::before{background:var(--fox-deep)!important}
body .tzv-node-chip.is-last::before{background:var(--ink)!important}

/* —— 观景谱（tz-views）：序号轨 + 左号右文，尾行铺满 —— */
body .tz-views.tz-panel{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0!important;background:#fff!important;padding:0!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;
  overflow:hidden!important}
body .tz-views>.tz-cap{grid-column:1/-1!important}
body .tz-views>.tz-vw{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;
  column-gap:4mm!important;row-gap:1mm!important;align-items:start!important;
  min-width:0!important;padding:3.6mm 4.6mm 3.5mm!important;background:#fff!important;
  border:0!important;border-top:.5pt solid var(--line)!important;
  border-right:.5pt solid var(--line)!important;box-sizing:border-box!important}
body .tz-views>.tz-vw.tz-col-r{border-right:0!important}
body .tz-views>.tz-vw.tz-full{grid-column:1/-1!important;border-right:0!important}
body .tz-views>.tz-vw>.tz-vw-h{display:contents!important}
body .tz-views>.tz-vw>.tz-vw-h>.tz-vw-no{grid-column:1!important;grid-row:1 / span 2!important;
  font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;
  letter-spacing:.01em!important;line-height:1.15!important;color:var(--fox-deep)!important;
  opacity:.9!important}
body .tz-views>.tz-vw>.tz-vw-h>b{grid-column:2!important;grid-row:1!important;
  padding:0 0 1.2mm!important;margin:0!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;
  font-size:10pt!important;font-weight:800!important;letter-spacing:.04em!important;
  line-height:1.5!important;color:var(--ink)!important}
body .tz-views>.tz-vw>.tz-vw-v{grid-column:2!important;grid-row:2!important;margin:0!important;
  font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
  line-height:1.84!important;color:var(--ink2)!important}
body .tz-views>.tz-vw>.tz-vw-v b{font-weight:800!important;color:var(--ink)!important;
  background:linear-gradient(transparent 70%,var(--fox-soft) 70%)!important;padding:0 .2mm!important}

/* —— 节奏谱（tz-phases）：五拍时间轴，无空格 —— */
body .tz-phases.tz-panel{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;
  gap:0!important;background:#fff!important;padding:0!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;
  overflow:hidden!important}
body .tz-phases>.tz-cap{flex:0 0 100%!important;width:100%!important}
body .tz-phases>.tz-ph{position:relative!important;flex:1 1 0!important;min-width:31mm!important;
  display:flex!important;flex-direction:column!important;min-height:0!important;
  padding:7.4mm 4.2mm 3.6mm!important;background:#fff!important;border:0!important;
  border-top:.5pt solid var(--line)!important;box-sizing:border-box!important}
body .tz-phases>.tz-ph+.tz-ph{border-left:.5pt solid var(--line)!important}
body .tz-phases>.tz-ph::before{content:""!important;position:absolute!important;left:0!important;
  right:0!important;top:3.4mm!important;height:.5pt!important;background:var(--line2)!important}
body .tz-phases>.tz-ph::after{content:""!important;position:absolute!important;left:4.2mm!important;
  top:2.4mm!important;width:2.2mm!important;height:2.2mm!important;background:#FCFBF8!important;
  border:.8pt solid var(--fox-deep)!important;box-sizing:border-box!important}
body .tz-phases>.tz-ph:last-child::after{background:var(--fox-deep)!important}
body .tz-phases>.tz-ph>.tz-ph-no{display:block!important;margin:0 0 .8mm!important;
  font-family:var(--num)!important;font-size:7pt!important;font-weight:800!important;
  letter-spacing:.14em!important;line-height:1.4!important;color:var(--fox-deep)!important}
body .tz-phases>.tz-ph>.tz-ph-k{display:block!important;margin:0 0 1.6mm!important;
  padding:0 0 1.2mm!important;border:0!important;border-bottom:.5pt dotted var(--line2)!important;
  font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;
  line-height:1.45!important;color:var(--ink)!important}
body .tz-phases>.tz-ph>.tz-ph-v{margin:0!important;font-family:var(--serif)!important;
  font-size:8pt!important;font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important}
body .tz-phases>.tz-ph>.tz-ph-v b{font-weight:800!important;color:var(--ink)!important}

/* —— 数据校核帖（tz-verify）：两造并读 + 三态判词整行 + 尾项补满 —— */
body .tz-verify{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0!important;background:#fff!important;margin:3mm 0 5.6mm!important;padding:0!important;
  border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-verify>.tz-cap{grid-column:1/-1!important;padding:2.8mm 4.4mm 2.2mm!important;
  margin:0!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .tz-verify>.tz-vf{position:relative!important;display:flex!important;flex-direction:column!important;
  gap:1.4mm!important;min-width:0!important;padding:3.4mm 4.6mm 3.2mm!important;margin:0!important;
  background:#fff!important;border:0!important;border-top:.5pt solid var(--line)!important;
  border-right:.5pt solid var(--line)!important;box-shadow:none!important;box-sizing:border-box!important}
body .tz-verify>.tz-vf.tz-col-r{border-right:0!important}
body .tz-verify>.tz-vf--shu,body .tz-verify>.tz-vf--data{border-top:0!important;padding-top:4mm!important}
body .tz-verify>.tz-vf--shu{box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .tz-verify>.tz-vf--data{box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .tz-verify>.tz-vf>header{display:flex!important;align-items:center!important;
  padding:0!important;margin:0!important;border:0!important}
body .tz-verify>.tz-vf>header i{display:inline-flex!important;align-items:center!important;
  gap:1.6mm!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6pt!important;font-weight:800!important;letter-spacing:.14em!important;
  line-height:1.5!important;color:var(--muted)!important}
body .tz-verify>.tz-vf>header i::before{content:""!important;width:1.4mm!important;height:1.4mm!important;
  flex:0 0 auto!important;background:var(--fox-deep)!important}
body .tz-verify>.tz-vf--data>header i::before{background:var(--jade-deep)!important}
body .tz-verify>.tz-vf--verdict>header i::before{background:var(--ink)!important}
body .tz-verify>.tz-vf>div{font-family:var(--serif)!important;font-size:9.4pt!important;
  font-weight:700!important;line-height:1.78!important;color:var(--ink)!important;
  overflow-wrap:anywhere!important}
body .tz-verify>.tz-vf--verdict{grid-column:1/-1!important;border-right:0!important;
  background:#FCFBF8!important;border-top:.5pt solid var(--line2)!important;
  box-shadow:inset 2.4mm 0 0 var(--fox-deep)!important;
  padding:4mm 4.6mm 4mm 6.8mm!important;display:grid!important;
  grid-template-columns:32mm minmax(0,1fr)!important;column-gap:4mm!important;
  row-gap:0!important;align-items:start!important}
body .tz-verify>.tz-vf--verdict>header i{font-size:6.2pt!important;color:var(--fox-deep)!important;
  padding-top:1.4mm!important}
body .tz-verify>.tz-vf--verdict>div{font-size:10.6pt!important;font-weight:800!important;
  line-height:1.8!important;color:var(--ink)!important}
body .tz-verify>.tz-vf--verdict>div b{display:inline!important;margin:0!important;
  padding:0 1mm!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important;
  font-weight:800!important}
body .tz-verify>.tz-vf.tz-full{grid-column:1/-1!important;border-right:0!important;
  display:grid!important;grid-template-columns:34mm minmax(0,1fr)!important;
  column-gap:4mm!important;align-items:start!important}
body .tz-verify>.tz-vf.tz-full>header{padding-top:.7mm!important}

/* —— 归行考据帖（tz-sector）：行业引题 + 归行分歧 + 四目对读账册 —— */
body .tz-sector{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
  background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .tz-sector>.tz-cap{display:flex!important;margin:0!important;
  padding:2.8mm 4.4mm 2.2mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line)!important}
body .tz-sector>.tz-sec-lead{position:relative!important;margin:0!important;
  padding:3.6mm 4.6mm 3.4mm 6.8mm!important;background:#FDFBF7!important;
  border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;
  font-size:10.6pt!important;font-weight:700!important;line-height:1.7!important;
  color:var(--ink)!important}
body .tz-sector>.tz-sec-lead::before{content:""!important;position:absolute!important;left:0!important;
  top:3.4mm!important;bottom:3.4mm!important;width:1.8mm!important;background:var(--fox-deep)!important}
body .tz-sector>.tz-sec-two{margin:0!important;padding:3.4mm 4.6mm 3.2mm!important;
  background:#fff!important;border-bottom:.5pt solid var(--line)!important;
  font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
  line-height:1.82!important;color:var(--ink2)!important}
body .tz-sector>.tz-sec-two>i{display:flex!important;align-items:center!important;gap:1.6mm!important;
  margin:0 0 1.4mm!important;padding:0!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.14em!important;color:var(--ochre)!important;line-height:1.4!important}
body .tz-sector>.tz-sec-two>i::before{content:""!important;width:1.4mm!important;height:1.4mm!important;
  flex:0 0 auto!important;background:var(--ochre)!important}
body .tz-sector>.tz-sec-two b{font-weight:800!important;color:var(--ink)!important}
body .tz-sector>.tz-sec-rows{display:flex!important;flex-direction:column!important;gap:0!important;
  padding:0!important;margin:0!important;background:#fff!important}
body .tz-sector>.tz-sec-rows>.tz-sec-row{display:grid!important;
  grid-template-columns:27mm minmax(0,1fr)!important;column-gap:4mm!important;
  align-items:start!important;min-width:0!important;padding:2.8mm 4.6mm!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important;
  font-family:var(--serif)!important;font-size:8.7pt!important;font-weight:600!important;
  line-height:1.82!important;color:var(--ink2)!important}
body .tz-sector>.tz-sec-rows>.tz-sec-row:last-child{border-bottom:0!important}
body .tz-sector>.tz-sec-rows>.tz-sec-row>i{display:inline-flex!important;align-items:flex-start!important;
  gap:1.4mm!important;padding-top:.3mm!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.1em!important;line-height:1.7!important;color:var(--muted)!important}
body .tz-sector>.tz-sec-rows>.tz-sec-row>i::before{content:""!important;width:1.2mm!important;
  height:1.2mm!important;margin-top:1.1mm!important;flex:0 0 auto!important;
  background:var(--fox-deep)!important}
body .tz-sector>.tz-sec-rows>.tz-sec-row>span{min-width:0!important}
body .tz-sector>.tz-sec-rows>.tz-sec-row b{font-weight:800!important;color:var(--ink)!important}

/* —— 窄屏：只重排、不隐藏，仍无灰底空格 —— */
@media screen and (max-width:760px){
  body .tz-cap{flex-wrap:wrap!important;gap:.6mm 3mm!important;padding:2.4mm 3.6mm 1.8mm!important}
  body .tz-cap span{text-align:left!important}
  body .tz-cap span::before{width:4mm!important}
  body .tzv-kpis{flex-wrap:wrap!important}
  body .tzv-kpi{flex:1 1 33.333%!important;border-left:.5pt solid var(--line)!important}
  body .tzv-kpi:first-child{border-left:0!important}
  body .tzv-kpi--nodes{flex:1 1 100%!important;border-left:0!important;border-top:1.6pt solid var(--ink)!important}
  body .tz-facts.tz-panel,body .tzi-grid,body .tz-views.tz-panel,body .tz-verify{grid-template-columns:1fr!important}
  body .tz-facts>.tz-fact,body .tz-views>.tz-vw,body .tzi-grid>.tzi-card,body .tz-verify>.tz-vf{border-right:0!important}
  body .tz-facts>.tz-fact.tz-full,body .tz-views>.tz-vw.tz-full,body .tzi-grid>.tzi-card.tz-full{grid-column:auto!important}
  body .tz-phases>.tz-ph{flex:1 1 100%!important;border-left:0!important;padding:6.8mm 4.4mm 3.4mm!important}
  body .tz-phases>.tz-ph::before{left:2.2mm!important;right:auto!important;top:0!important;bottom:0!important;
    width:.5pt!important;height:auto!important}
  body .tz-phases>.tz-ph::after{left:1.2mm!important;top:4.4mm!important}
  body .tz-vf--verdict,body .tz-verify>.tz-vf.tz-full{display:flex!important;flex-direction:column!important;
    gap:1.2mm!important;padding-left:5.8mm!important}
  body .tz-sector>.tz-sec-rows>.tz-sec-row{grid-template-columns:1fr!important;row-gap:1mm!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_TZ_V3 + "\n" + CSS_TZ_V5 + "\n" + CSS_TZ_V6 + "\n" + CSS_TZ_V7
