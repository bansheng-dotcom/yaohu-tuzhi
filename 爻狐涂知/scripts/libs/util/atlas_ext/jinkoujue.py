# -*- coding: utf-8 -*-
"""金口诀 专属图鉴扩展（v2）。

统一题头 .jk-cap + 墨线框 .jk-panel；重设计四位盘图、读法图例三行、
四位全量/五动三动/生克断/用爻/旺相/空亡三合六合/盘面影响总表/证据标签/逐位解读/
经文卷宗/应期合德/七级评级/分项评分/提降档/六维/流派分歧/两说各判/
反向校验/依据/四维交叉验证/应期四候选/时间轴/趋吉行动/避凶红线/风险边界；
清理 def-list / art-ledger / zw-impact / zw-scores / zw-six / zw-cross /
at-options / at-actions / div.tb 残留。
"""
import re
from bs4 import BeautifulSoup
from ._common import (txt, inner, esc, cap, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html)


CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 09 金口诀：v2 专属图鉴（仅金口诀注入） ===== */

/* —— 统一题头（.jk-cap） —— */
body .jk-cap{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
 padding:2.2mm 4mm 1.6mm;background:#FCFBF8;border-bottom:.5pt solid var(--line);
 text-align:left;margin:0}
body .jk-cap b{display:inline-flex;align-items:center;gap:1.8mm;
 font-family:var(--serif);font-size:9.6pt;font-weight:700;letter-spacing:.12em;
 color:var(--ink);line-height:1.4}
body .jk-cap b::before{content:"";flex:0 0 auto;width:1.6mm;height:1.6mm;background:var(--fox)}
body .jk-cap span{font-family:var(--sans);font-size:5.8pt;font-weight:700;letter-spacing:.06em;
 color:var(--faint);line-height:1.5;text-align:right}

/* —— 统一图鉴框（.jk-panel） —— */
body .jk-panel{margin:3mm 0 5.6mm;padding:0;background:#fff;
 border:.5pt solid var(--line2);border-top:1pt solid var(--ink);
 border-bottom:1pt solid var(--ink);overflow:hidden}
body .jk-panel>.jk-cap{grid-column:1/-1}

/* —— 1.1 四位盘（figure.pan-card.jk-pan） —— */
body .jk-pan{margin:3mm 0 4.4mm;padding:0;background:#fff;
 border:.5pt solid var(--line2);border-top:1pt solid var(--ink);
 border-bottom:1pt solid var(--ink);overflow:hidden}
body .jk-pan .pan-cap.jk-cap{margin:0;border-top:0;border-bottom:.5pt solid var(--line)}
body .jk-pan .f4-row.jk-yongrow{background:var(--fox-wash)!important;
 box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .jk-pan .f4-row.jk-yongrow .f4-v{color:var(--fox-deep)!important}

/* —— 1.1 盘图读法图例（.jk-legend） —— */
body .jk-legend.jk-panel{display:flex;flex-direction:column}
body .jk-leg{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:3mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .jk-leg:last-child{border-bottom:0}
body .jk-leg-k{display:flex;align-items:center;gap:1.6mm;font-family:var(--serif);
 font-size:10.2pt;font-weight:700;letter-spacing:.08em;color:var(--fox-deep);line-height:1.5}
body .jk-leg-k::before{content:"";flex:0 0 auto;width:2mm;height:2mm;background:var(--fox)}
body .jk-leg-v{margin:0;font-family:var(--serif);font-size:8.7pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .jk-leg-v b{color:var(--ink)}

/* —— 1.2 四位全量表（.jk-four） —— */
body .jk-four.jk-panel .jk-row{padding:3mm 4mm;border-bottom:.5pt solid var(--line)}
body .jk-four.jk-panel .jk-row:last-child{border-bottom:0}
body .jk-four.jk-panel .jk-row.yong{background:#FDF8F4;box-shadow:inset 2.4pt 0 0 var(--fox-deep)}
body .jk-four.jk-panel .jk-row.yong .jk-row-name b{color:var(--fox-deep)}

/* —— 1.2 五行阴阳计数（.jk-tally） —— */
body .jk-tally.jk-panel{display:flex;flex-direction:column}
body .jk-tally-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;background:var(--line)}
body .jk-tally-item{display:grid;grid-template-columns:20mm minmax(0,1fr);gap:2.4mm;
 align-items:baseline;padding:2.8mm 4mm;background:#fff;min-width:0}
body .jk-tally-k{font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.08em;color:var(--muted)}
body .jk-tally-v{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.72;color:var(--ink2)}
body .jk-tally-v b{color:var(--ink)}
body .jk-tally-note{margin:0;padding:2.8mm 4mm 3mm;border-top:.5pt solid var(--line);
 background:#FCFBF8;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .jk-tally-note b{color:var(--ink)}

/* —— 1.3 五动三动（.jk-dongs） —— */
body .jk-dongs.jk-panel{padding:0 4mm 4mm}
body .jk-ke.jk-panel{padding:0 4mm 4mm}
body .jk-yong.jk-panel{padding:0 4mm 4mm}
body .jk-wx.jk-panel{padding:0 4mm 4mm}
body .jk-cands.jk-panel{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:4.4mm 5mm;padding:0 4mm 4mm}
body .jk-cands.jk-panel>.jk-cap{grid-column:1/-1}

/* —— 1.5 用爻取法三注（.jk-yongnote） —— */
body .jk-yongnote.jk-panel{display:flex;flex-direction:column}
body .jk-yn-item{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:0 3mm;
 align-items:start;padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .jk-yn-item:last-child{border-bottom:0}
body .jk-yn-no{font-family:var(--num);font-size:7pt;font-weight:700;color:var(--fox-deep);
 letter-spacing:.04em;line-height:1.9}
body .jk-yn-b b{display:block;font-family:var(--serif);font-size:10pt;font-weight:700;
 color:var(--ink);margin-bottom:.8mm;line-height:1.5}
body .jk-yn-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .jk-yn-v b{color:var(--ink)}

/* —— 1.7 空亡 / 三合 / 六合 / 聚管（.jk-void） —— */
body .jk-void.jk-panel{display:flex;flex-direction:column}
body .jk-void-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;background:var(--line)}
body .jk-void-item{min-width:0;padding:3mm 4mm 3.2mm;background:#fff}
body .jk-void-k{display:flex;align-items:center;gap:1.6mm;font-family:var(--serif);
 font-size:10.4pt;font-weight:700;letter-spacing:.08em;color:var(--ink);
 padding-bottom:1.2mm;margin-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
body .jk-void-k::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--fox)}
body .jk-void-v{margin:0;font-family:var(--serif);font-size:8.3pt;font-weight:600;
 line-height:1.76;color:var(--ink2)}
body .jk-void-v b{color:var(--ink)}

/* —— 1.8 证据来源标签（.jk-proof） —— */
body .jk-proof.jk-panel{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));
 gap:1px;background:var(--line)}
body .jk-pf{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:0 2mm;
 align-items:baseline;padding:2.8mm 4mm;background:#fff;min-width:0}
body .jk-pf-no{font-family:var(--num);font-size:7pt;font-weight:700;color:var(--fox-deep)}
body .jk-pf-b b{display:block;font-family:var(--serif);font-size:8.8pt;font-weight:700;
 line-height:1.5;color:var(--ink)}
body .jk-pf-b em{display:block;font-style:normal;font-size:6.8pt;line-height:1.55;
 color:var(--muted);margin-top:.4mm}

/* —— 2.x 逐位解读（.jk-pos） —— */
body .jk-pos.jk-panel{display:flex;flex-direction:column}
body .jk-pos.jk-panel>.source-p,body .jk-pos.jk-panel>.source-p.point{
 padding:2.8mm 4mm;margin:0;border:0;border-bottom:.5pt solid var(--line);border-left:0;
 background:#fff;box-shadow:none}
body .jk-pos.jk-panel>.source-p:last-child{border-bottom:0}
body .jk-pos.jk-panel>.source-p.point .p-label{margin-bottom:1mm}

/* —— 3.x 经文卷宗（.jk-classic） —— */
body .jk-classic.jk-panel{padding:0 4mm 3mm;background:#FCFBF8}
body .jk-classic.jk-panel>.jk-cap{margin:0 -4mm 2.4mm;background:#FCFBF8}
body .jk-classic .jk-hede{margin:2.4mm 0 4mm}
body .jk-hede{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm}
body .jk-hede>.jk-cap{grid-column:1/-1;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line)}
body .jk-hede .jk-hd{border-top:1pt solid var(--line2)}

/* —— 4.2 七级评级（.jk-rank） —— */
body .jk-rank.jk-panel{padding:3.2mm 4mm 3.2mm;background:#fff}
body .jk-rank-h{display:flex;align-items:baseline;gap:3mm;flex-wrap:wrap;
 margin-bottom:2.2mm;padding-bottom:1.8mm;border-bottom:.5pt solid var(--line)}
body .jk-rank-h span{font-family:var(--sans);font-size:6.2pt;font-weight:700;
 letter-spacing:.16em;color:var(--faint)}
body .jk-rank-h b{font-family:var(--serif);font-size:21pt;font-weight:700;
 color:var(--fox-deep);line-height:1;letter-spacing:.04em}
body .jk-rank-h em{font-style:normal;font-family:var(--serif);font-size:18pt;
 font-weight:700;color:var(--ink);margin-left:auto;line-height:1}
body .jk-rank-h em i{font-style:normal;font-family:var(--num);font-size:8pt;
 font-weight:600;color:var(--muted);margin-left:.8mm}
body .jk-rank-bar{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));
 gap:1px;background:var(--line);border:.5pt solid var(--line2)}
body .jk-rank-bar span{padding:1.8mm 0 1.6mm;text-align:center;font-family:var(--serif);
 font-size:7.6pt;font-weight:600;color:var(--muted);background:#fff;line-height:1.4}
body .jk-rank-bar span.on{background:var(--fox-deep);color:#fff;font-weight:700}

/* —— 4.2 层次精讲 · 分项评分（.jk-scores） —— */
body .jk-scores.jk-panel{counter-reset:jksc}
body .jk-sc-row{padding:3.2mm 4mm 3mm;border-bottom:.5pt solid var(--line);background:#fff}
body .jk-sc-row:last-child{border-bottom:0}
body .jk-sc-row.total{background:var(--fox-wash)}
body .jk-sc-top{display:flex;align-items:baseline;justify-content:space-between;
 gap:3mm;margin-bottom:1.8mm;counter-increment:jksc}
body .jk-sc-top b{display:flex;align-items:baseline;gap:2mm;font-family:var(--serif);
 font-size:11.2pt;font-weight:700;color:var(--ink)}
body .jk-sc-top b::before{content:counter(jksc,decimal-leading-zero);font-family:var(--num);
 font-size:6.6pt;font-weight:600;color:var(--fox-deep);letter-spacing:.04em}
body .jk-sc-num{font-family:var(--serif);font-size:18pt;font-weight:700;color:var(--ink);line-height:1}
body .jk-sc-num em{font-style:normal;font-family:var(--num);font-size:8pt;font-weight:600;
 color:var(--muted);margin-left:.8mm}
body .jk-sc-track{position:relative;height:1.9mm;margin-bottom:1.8mm;background:#F0ECE4;overflow:hidden}
body .jk-sc-track i{display:block;height:100%;background:var(--fox-deep)}
body .jk-sc-row.total .jk-sc-track i{background:var(--ink)}
body .jk-sc-note{margin:0;font-family:var(--serif);font-size:8.2pt;font-weight:600;
 line-height:1.74;color:var(--ink2)}

/* —— 4.2 提降档 / 评分三问（.jk-tier） —— */
body .jk-tier.jk-panel{display:flex;flex-direction:column}
body .jk-tier-item{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:0 3mm;
 align-items:start;padding:3mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .jk-tier-item:last-child{border-bottom:0}
body .jk-tier-mark{display:inline-flex;align-items:center;justify-content:center;
 width:8.6mm;height:8.6mm;background:var(--cinnabar);color:#fff;
 font-family:var(--num);font-size:7pt;font-weight:700;line-height:1}
body .jk-tier-h{display:flex;align-items:baseline;gap:2mm;margin-bottom:.8mm}
body .jk-tier-tag{font-style:normal;font-family:var(--sans);font-size:6pt;font-weight:700;
 letter-spacing:.1em;color:var(--fox-deep);padding:.1mm 1.4mm;
 border:.5pt solid var(--fox-deep);white-space:nowrap}
body .jk-tier-h b{font-family:var(--serif);font-size:10.4pt;font-weight:700;
 color:var(--ink);line-height:1.5}
body .jk-tier-v{margin:0;font-family:var(--serif);font-size:8.5pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .jk-tier-v b{color:var(--ink)}

/* —— 4.3 六维一句话（.jk-six） —— */
body .jk-six.jk-panel{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .jk-sx{display:flex;flex-direction:column;min-width:0;padding:3mm 4mm;background:#fff}
body .jk-sx-no{font-family:var(--num);font-size:6.5pt;font-weight:600;
 color:var(--faint);letter-spacing:.04em}
body .jk-sx-dim{font-family:var(--serif);font-size:11pt;font-weight:700;
 color:var(--fox-deep);letter-spacing:.06em;margin:.6mm 0}
body .jk-sx-main{margin:0;font-family:var(--serif);font-size:9pt;font-weight:700;
 line-height:1.65;color:var(--ink)}
body .jk-sx-evi{margin-top:auto;padding-top:1.2mm;border-top:.5pt dotted var(--line2);
 font-size:7.4pt;line-height:1.65;color:var(--muted)}

/* —— 分歧并列（.jk-diverge） —— */
body .jk-diverge.jk-panel{display:flex;flex-direction:column}
body .jk-dv-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(50mm,1fr));
 gap:1px;background:var(--line)}
body .jk-dv{display:flex;flex-direction:column;min-width:0;padding:3mm 4mm;background:#fff}
body .jk-dv-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;
 margin-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
body .jk-dv-h b{font-family:var(--serif);font-size:10.4pt;font-weight:700;
 color:var(--fox-deep);line-height:1.45}
body .jk-dv-f{display:grid;grid-template-columns:18mm minmax(0,1fr);gap:2mm;
 align-items:baseline;padding:1.4mm 0;border-bottom:.5pt dotted var(--line2);
 font-size:8.2pt;line-height:1.72;color:var(--ink2)}
body .jk-dv-f i{font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;
 letter-spacing:.06em;color:var(--faint)}
body .jk-dv-f span{overflow-wrap:anywhere}
body .jk-dv-f b{color:var(--ink)}
body .jk-dv-v{margin-top:auto;padding-top:1.6mm;border-top:.5pt solid var(--line)}
body .jk-dv-v i{display:block;font-style:normal;font-family:var(--sans);font-size:5.8pt;
 font-weight:700;letter-spacing:.12em;color:var(--faint);margin-bottom:.6mm}
body .jk-dv-vb{font-family:var(--serif);font-size:8.2pt;font-weight:600;
 line-height:1.74;color:var(--ink2)}
body .jk-dv-vb b{color:var(--ink)}

/* —— 两说各判（.jk-branch） —— */
body .jk-branch.jk-panel{display:flex;flex-direction:column}
body .jk-branch-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;background:var(--line)}
body .jk-br-item{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:0 3mm;
 align-items:start;padding:3mm 4mm;background:#fff;min-width:0}
body .jk-br-no{font-family:var(--num);font-size:7pt;font-weight:700;color:var(--fox-deep);line-height:1.8}
body .jk-br-k{display:block;font-family:var(--serif);font-size:9.8pt;font-weight:700;
 color:var(--ink);margin-bottom:.8mm;line-height:1.5}
body .jk-br-v{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.76;color:var(--ink2)}
body .jk-br-v b{color:var(--ink)}

/* —— 反向校验（.jk-verify） —— */
body .jk-verify.jk-panel{display:flex;flex-direction:column}
body .jk-vf-item{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:0 3mm;
 align-items:start;padding:2.8mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .jk-vf-item:last-child{border-bottom:0}
body .jk-vf-item.ji{box-shadow:inset 2.4pt 0 0 var(--jade-deep)}
body .jk-vf-item.xiong{box-shadow:inset 2.4pt 0 0 var(--cinnabar)}
body .jk-vf-no{font-family:var(--num);font-size:7pt;font-weight:700;color:var(--fox-deep);line-height:1.8}
body .jk-vf-v{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .jk-vf-v b{color:var(--ink)}

/* —— 取甲说依据（.jk-ground） —— */
body .jk-ground.jk-panel{display:flex;flex-direction:column}
body .jk-ground-item{padding:3mm 4mm;border-bottom:.5pt solid var(--line);background:#fff}
body .jk-ground-k{display:block;font-family:var(--serif);font-size:10.2pt;font-weight:700;
 color:var(--fox-deep);margin-bottom:.8mm}
body .jk-ground-v{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 line-height:1.78;color:var(--ink2)}
body .jk-ground-v b{color:var(--ink)}
body .jk-ground-note{margin:0;padding:2.8mm 4mm;background:#FCFBF8;font-family:var(--serif);
 font-size:8.4pt;font-weight:600;line-height:1.78;color:var(--ink2)}
body .jk-ground-note b{color:var(--ink)}

/* —— 确定性标注 · 四维交叉验证（.jk-cross） —— */
body .jk-cross.jk-panel{display:flex;flex-direction:column}
body .jk-xc-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .jk-xc{display:flex;flex-direction:column;min-width:0;padding:2.8mm 4mm;
 background:#fff;border-top:1pt solid var(--line2)}
body .jk-xc.consensus{border-top-color:var(--jade-deep)}
body .jk-xc.warn{border-top-color:var(--cinnabar)}
body .jk-xc-h{display:flex;align-items:baseline;flex-wrap:wrap;gap:1mm 2mm;
 padding-bottom:1.2mm;margin-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
body .jk-xc-no{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--faint)}
body .jk-xc-h b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
body .jk-xc-verdict{font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.15mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
body .jk-xc.consensus .jk-xc-verdict{border-color:var(--jade-deep);color:var(--jade-deep)}
body .jk-xc.warn .jk-xc-verdict{border-color:var(--cinnabar);color:var(--cinnabar)}
body .jk-xc-note{flex:1 0 100%;font-size:7pt;line-height:1.55;color:var(--muted)}
body .jk-xc-lanes{display:flex;flex-direction:column;gap:.9mm}
body .jk-xc-lane{display:grid;grid-template-columns:17mm minmax(0,1fr);gap:2mm;
 align-items:baseline;font-size:7.8pt;line-height:1.68;color:var(--ink2)}
body .jk-xc-lane i{font-style:normal;font-family:var(--sans);font-size:6pt;
 font-weight:700;letter-spacing:.06em;color:var(--faint)}
body .jk-xc-lane span{overflow-wrap:anywhere}

/* —— 8.1 应期四候选（.jk-cands） / 8.2 时间轴（.jk-tl） —— */
body .jk-tl.jk-panel{padding:0 0 1mm}
body .jk-tl.jk-panel .jk-tl-item{padding:2.4mm 4mm 2.4mm 5mm}

/* —— 9.1 趋吉 / 9.2 避凶：金标行动盘（.jk-actions / .jk-avoid 保留根类） —— */
body .jk-actions.art-board,body .jk-avoid.art-board{margin:3mm 0 5.6mm}
/* —— 9.5 风险边界：verdict-card 直出（保留根类 .jk-bound 于卡上） —— */
body .verdict-card.jk-bound{margin:3mm 0 4.4mm}

/* —— 空白格清零：奇数末项拉满网格（.jk-fill 由 polish 打在末项上） —— */
body .jk-xc-grid>.jk-xc.jk-fill{grid-column:1/-1}
body .jki-grid>.jki-card.jk-fill{grid-column:1/-1;border-right:0}
body .jk-wx.jk-panel>.jk-wxc.jk-fill{grid-column:span 2}
body .jk-proof.jk-panel{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
 gap:1px;background:var(--line)}
body .jk-proof.jk-panel>.jk-cap{grid-column:1/-1}
body .jk-proof.jk-panel>.jk-pf.jk-fill{grid-column:span 2}

/* —— 1.8 盘面影响总表（.jk-impact） —— */
body .jk-impact.jk-panel{display:flex;flex-direction:column}
body .jki-spectrum{padding:3mm 4mm;border-bottom:.5pt solid var(--line);background:#FCFBF8}
body .jki-top{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;margin-bottom:2mm}
body .jki-top b{font-family:var(--serif);font-size:10.2pt;font-weight:700;color:var(--ink);letter-spacing:.06em}
body .jki-top span{font-family:var(--sans);font-size:6.6pt;font-weight:700;letter-spacing:.04em;color:var(--muted)}
body .jki-bar{display:flex;height:2.4mm;gap:.5pt;background:var(--line2)}
body .jki-bar i{display:block;height:100%}
body .jki-bar i.foxt,body .jki-legend i.foxt{background:var(--fox-deep)}
body .jki-bar i.jade,body .jki-legend i.jade{background:var(--jade-deep)}
body .jki-bar i.blue,body .jki-legend i.blue{background:var(--blue)}
body .jki-bar i.mute,body .jki-legend i.mute{background:var(--line2)}
body .jki-legend{display:flex;flex-wrap:wrap;gap:1.4mm 4mm;margin-top:2mm;
 font-family:var(--sans);font-size:6.6pt;font-weight:600;letter-spacing:.04em;color:var(--muted)}
body .jki-legend span{display:inline-flex;align-items:center;gap:1.2mm}
body .jki-legend i{display:inline-block;width:1.4mm;height:1.4mm}
body .jki-legend b{font-family:var(--num);font-size:8pt;font-weight:700;color:var(--ink)}
body .jki-group{display:block;border-top:.5pt solid var(--line)}
body .jki-gh{display:flex;align-items:center;gap:2mm;padding:2.2mm 4mm 1.8mm;
 border-bottom:.5pt solid var(--line);background:var(--ink-wash)}
body .jki-gh b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);letter-spacing:.08em}
body .jki-gh span{font-family:var(--sans);font-size:6pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
body .jki-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
body .jki-card{--zc:var(--fox-deep);--zcs:var(--fox-wash);display:flex;flex-direction:column;gap:.7mm;
 min-width:0;padding:2.8mm 4mm 3mm;background:#fff;
 border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line)}
body .jki-card:nth-child(2n){border-right:0}
body .jki-card.foxt{--zc:var(--fox-deep);--zcs:var(--fox-wash)}
body .jki-card.jade{--zc:var(--jade-deep);--zcs:var(--jade-wash)}
body .jki-card.blue{--zc:var(--blue);--zcs:var(--blue-soft)}
body .jki-card.mute{--zc:var(--muted);--zcs:var(--paper-deep)}
body .jki-card header{display:flex;align-items:center;gap:1.6mm}
body .jki-no{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--faint);letter-spacing:.04em}
body .jki-tag{display:inline-flex;align-items:center;gap:1mm;margin-left:auto;padding:.2mm 1.3mm;
 border:.5pt solid var(--zc);background:var(--zcs);color:var(--zc);
 font-family:var(--sans);font-size:6pt;font-weight:700;letter-spacing:.1em}
body .jki-tag::before{content:"";width:1.1mm;height:1.1mm;background:var(--zc)}
body .jki-card h5{margin:0;font-family:var(--serif);font-size:10.4pt;font-weight:700;
 color:var(--ink);line-height:1.45}
body .jki-val{font-family:var(--serif);font-size:7.8pt;font-weight:600;line-height:1.7;color:var(--muted)}
body .jki-val b{color:var(--ink2)}
body .jki-desc{margin:.6mm 0 0;padding-top:.7mm;border-top:.5pt dotted var(--line2);
 font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.76;color:var(--ink2)}

/* —— 窄屏：只重排，不隐藏 —— */
@media screen and (max-width:760px){
 body .jk-tally-grid,body .jk-void-grid,body .jk-branch-grid,body .jk-xc-grid,
 body .jk-dv-grid,body .jk-proof.jk-panel,body .jki-grid,
 body .jk-cands.jk-panel{grid-template-columns:1fr}
 body .jk-six.jk-panel{grid-template-columns:repeat(2,minmax(0,1fr))}
 body .jk-rank-bar{grid-template-columns:repeat(4,minmax(0,1fr))}
 body .jk-rank-bar span:last-child:nth-child(odd){grid-column:span 2}
 body .jk-leg{grid-template-columns:1fr;gap:1.4mm}
 body .jk-dv-f,body .jk-xc-lane{grid-template-columns:1fr;gap:.4mm}
 body .jk-four.jk-panel .jk-row{padding:2.4mm 4mm}
 body .jki-card{border-right:0}
}
"""


# ---------------------------------------------------------------- 工具

def _add_cls(el, *names):
    cls = list(el.get("class") or [])
    for n in names:
        if n not in cls:
            cls.append(n)
    el["class"] = cls


def _h3_title(h3):
    return txt(h3) if h3 is not None else ""


def _dl_rows(dl):
    rows = []
    for r in dl.select(".def-row"):
        k_el = r.select_one(".def-k")
        k = txt(k_el)
        dot = k_el is not None and "dot" in (k_el.get("class") or [])
        v_el = r.select_one(".def-v")
        vh = inner(v_el) if v_el is not None else ""
        rows.append((k, dot, vh))
    return rows


def _led_items(led):
    items = []
    for li in led.select(".art-li"):
        cls = li.get("class") or []
        tone = "ji" if "ji" in cls else ("xiong" if "xiong" in cls else "")
        no = txt(li.select_one(".art-li-no"))
        k_el = li.select_one(".art-li-k")
        tag, title = "", ""
        if k_el is not None:
            tg = k_el.select_one(".art-tag")
            if tg is not None:
                tag = txt(tg)
                tg.decompose()
            title = txt(k_el)
        v = li.select_one(".art-li-v")
        body = inner(v) if v is not None else ""
        items.append({"tone": tone, "no": no, "tag": tag, "title": title, "body": body})
    return items


# ---------------------------------------------------------------- 盘面事实

def _pan(soup):
    fig = soup.select_one("figure.pan-card")
    if fig is None:
        return None
    _add_cls(fig, "jk-pan")
    for row in fig.select(".f4-row"):
        m = row.select_one(".f4-m")
        if m is not None and "用" in txt(m):
            _add_cls(row, "jk-yongrow")
    capel = fig.find("figcaption", class_="pan-cap")
    if capel is not None:
        title = txt(capel) or "四位盘"
        capel.clear()
        capel["class"] = ["pan-cap", "jk-cap"]
        for piece in list(BeautifulSoup(
                f'<b>{esc(title)}</b>'
                f'<span>人元 · 贵神 · 将神 · 地分 —— 四位竖排 · 五动 · 用爻 · 旺相</span>',
                "html.parser").contents):
            capel.append(piece)
    return fig


def _legend(soup, fig):
    dl = soup.select_one("div.def-list")
    if dl is None:
        return
    cards = []
    for k, _dot, vh in _dl_rows(dl):
        if k or vh:
            cards.append(f'<article class="jk-leg"><span class="jk-leg-k">{esc(k)}</span>'
                         f'<p class="jk-leg-v">{vh}</p></article>')
    if fig is not None:
        bits = []
        for sp in fig.select(".pan-foot span"):
            t = txt(sp)
            if t.startswith(("日干支", "五动：", "用爻：", "旺相：")):
                bits.append(t)
        if bits:
            cards.append(
                '<article class="jk-leg"><span class="jk-leg-k">本术要点</span>'
                f'<p class="jk-leg-v">{esc("；".join(bits))}。贵神为主、将神为相，'
                '七分灾福在此二神；应期只到月级。</p></article>')
    if not cards:
        return
    new = soup_of('<div class="jk-legend jk-panel"><div class="jk-cap"><b>盘图读法</b>'
                  '<span>读法 · 符号 · 本术要点 —— 四位盘怎么看</span></div>'
                  + "".join(cards) + '</div>')
    dl.replace_with(new)


def _caps_existing(soup):
    for sel, title, sub in [
        (".jk-four", "四位全量表", "人元 · 贵神 · 将神 · 地分 —— 内容 / 五行 / 阴阳 / 吉凶 / 角色 / 主事"),
        (".jk-dongs", "五动三动表", "逐条判，未中者不臆补 —— 主事 · 求财方向 · 本课 · 反例"),
        (".jk-ke", "干神将方生克断", "四位两两生克十六断 —— 只列命中者，未中不写、不臆补"),
        (".jk-yong", "用爻取法", "四位阴阳 · 少者为用 —— 三阴一阳以阳为用，取相少阳，事在男子"),
        (".jk-wx", "旺相休囚 · 四季五行", "旺 · 相 · 死 · 囚 · 休 —— 在位 / 无位与力度"),
        (".jk-cands", "应期四候选", "逐法算，不择一冒充 —— 本课所得 / 取法 / 换算公历 / 置信"),
        (".jk-tl", "时间轴 · 2026-12 → 2027-09", "逐月观察点 —— 什么时候看什么信号，应期月狐橙标出"),
    ]:
        el = soup.select_one(sel)
        if el is None:
            continue
        _add_cls(el, "jk-panel")
        cap(el, title, sub, "jk-cap")
    hd = soup.select_one(".jk-hede")
    if hd is not None:
        cap(hd, "应期合德 · 五合取应", "逐法列合 —— 月将六合 · 地分六合 · 三合虚一 · 将干近合", "jk-cap")


def _def_lists(soup):
    for dl in list(soup.select("div.def-list")):
        h3 = dl.find_previous("h3")
        ht = _h3_title(h3)
        rows = _dl_rows(dl)
        if re.match(r"^1\.2(?!\d)", ht):
            cells, notes = [], []
            for k, dot, vh in rows:
                if dot:
                    notes.append(vh)
                else:
                    cells.append(f'<div class="jk-tally-item"><span class="jk-tally-k">{esc(k)}</span>'
                                 f'<p class="jk-tally-v">{vh}</p></div>')
            html = ('<div class="jk-tally jk-panel"><div class="jk-cap"><b>五行 · 阴阳计数与人事对位</b>'
                    '<span>五位计数 · 少者为用 · 四象所属</span></div>')
            if cells:
                html += f'<div class="jk-tally-grid">{"".join(cells)}</div>'
            for n in notes:
                html += f'<p class="jk-tally-note">{n}</p>'
            html += '</div>'
            dl.replace_with(BeautifulSoup(html, "html.parser").find())
        elif re.match(r"^1\.7(?!\d)", ht):
            cards = []
            for k, dot, vh in rows:
                if dot or not k:
                    continue
                cards.append(f'<article class="jk-void-item"><span class="jk-void-k">{esc(k)}</span>'
                             f'<p class="jk-void-v">{vh}</p></article>')
            if cards:
                new = soup_of('<div class="jk-void jk-panel"><div class="jk-cap">'
                              '<b>空亡 · 三合 · 六合 · 聚管</b>'
                              '<span>课体四查 —— 旬空不论假事 · 合局取应期 · 聚管不以近似课名顶替</span>'
                              f'</div><div class="jk-void-grid">{"".join(cards)}</div></div>')
                dl.replace_with(new)
        else:
            items, notes = [], []
            for k, dot, vh in rows:
                if dot:
                    notes.append(vh)
                elif k:
                    items.append(f'<div class="jk-ground-item"><span class="jk-ground-k">{esc(k)}</span>'
                                 f'<p class="jk-ground-v">{vh}</p></div>')
            html = ('<div class="jk-ground jk-panel"><div class="jk-cap"><b>为什么取甲说 · 依据</b>'
                    '<span>盘内自证 · 三条互相独立的原文互证 —— 改说即失去支点</span></div>')
            html += "".join(items)
            for n in notes:
                html += f'<p class="jk-ground-note">{n}</p>'
            html += '</div>'
            dl.replace_with(BeautifulSoup(html, "html.parser").find())


def _proof(old_legend):
    if old_legend is None:
        return
    items = []
    for lg in old_legend.select(".jk-lg"):
        no = txt(lg.find("b"))
        sp = lg.find("span")
        em = lg.find("em")
        items.append(
            f'<div class="jk-pf"><span class="jk-pf-no">{esc(no)}</span>'
            f'<div class="jk-pf-b"><b>{esc(txt(sp))}</b><em>{esc(txt(em))}</em></div></div>')
    if not items:
        return
    new = soup_of('<div class="jk-proof jk-panel"><div class="jk-cap"><b>证据来源标签</b>'
                  '<span>后文段落一律挂标、不混层 —— 排盘输出 / 原文映照 / 原文推演 / 逻辑推演</span></div>'
                  + "".join(items) + '</div>')
    old_legend.replace_with(new)


# ---------------------------------------------------------------- 卷宗类转换

def _to_yongnote(led, items):
    rows = []
    for it in items:
        no = it["no"] or f"{len(rows) + 1:02d}"
        k = f'<b>{esc(it["title"])}</b>' if it["title"] else ""
        rows.append(f'<article class="jk-yn-item {it["tone"]}"><span class="jk-yn-no">{esc(no)}</span>'
                    f'<div class="jk-yn-b">{k}<p class="jk-yn-v">{it["body"]}</p></div></article>')
    new = soup_of('<div class="jk-yongnote jk-panel"><div class="jk-cap"><b>用爻取法 · 三注</b>'
                  '<span>取用结论 · 为什么不是取贵神 · 用爻不空</span></div>'
                  + "".join(rows) + '</div>')
    led.replace_with(new)


def _to_why(led, items):
    rows = []
    for it in items:
        no = it["no"] or f"{len(rows) + 1:02d}"
        head = ""
        if it["tag"] or it["title"]:
            tg = f'<em class="jk-tier-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
            head = f'<header class="jk-tier-h">{tg}<b>{esc(it["title"])}</b></header>'
        rows.append(f'<article class="jk-tier-item"><span class="jk-tier-mark">{esc(no)}</span>'
                    f'<div class="jk-tier-b">{head}<p class="jk-tier-v">{it["body"]}</p></div></article>')
    new = soup_of('<div class="jk-tier jk-panel"><div class="jk-cap"><b>层次精讲 · 三问三答</b>'
                  '<span>评分构成 · 为什么不是中平 · 为什么不是下平</span></div>'
                  + "".join(rows) + '</div>')
    led.replace_with(new)


def _to_branch(led, items):
    rows = []
    for it in items:
        no = it["no"] or f"{len(rows) + 1:02d}"
        k = f'<b class="jk-br-k">{esc(it["title"])}</b>' if it["title"] else ""
        rows.append(f'<article class="jk-br-item {it["tone"]}"><span class="jk-br-no">{esc(no)}</span>'
                    f'<div class="jk-br-b">{k}<p class="jk-br-v">{it["body"]}</p></div></article>')
    new = soup_of('<div class="jk-branch jk-panel"><div class="jk-cap"><b>两说各判 · 完整断法</b>'
                  '<span>按甲说 · 按乙说 —— 各自会断成什么样</span></div>'
                  f'<div class="jk-branch-grid">{"".join(rows)}</div></div>')
    led.replace_with(new)


def _to_verify(led, items):
    rows = []
    for it in items:
        no = it["no"] or f"{len(rows) + 1:02d}"
        head = f'<b class="jk-br-k">{esc(it["title"])}</b>' if it["title"] else ""
        rows.append(f'<div class="jk-vf-item {it["tone"]}"><span class="jk-vf-no">{esc(no)}</span>'
                    f'<div class="jk-vf-b">{head}<p class="jk-vf-v">{it["body"]}</p></div></div>')
    new = soup_of('<div class="jk-verify jk-panel"><div class="jk-cap"><b>另一说留作校验</b>'
                  '<span>事后只回答一个问题 —— 验太阴，还是验朱雀</span></div>'
                  + "".join(rows) + '</div>')
    led.replace_with(new)


def _to_avoid(led, items):
    rows = []
    for it in items:
        no = it["no"] or f"{len(rows) + 1:02d}"
        tg = f'<em class="jk-avoid-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
        head = f'<header class="jk-avoid-h">{tg}<b>{esc(it["title"])}</b></header>'
        rows.append(f'<div class="jk-avoid-item {it["tone"]}"><span class="jk-avoid-no">{esc(no)}</span>'
                    f'<div class="jk-avoid-b">{head}<p class="jk-avoid-v">{it["body"]}</p></div></div>')
    new = soup_of('<div class="jk-avoid jk-panel"><div class="jk-cap"><b>避凶红线</b>'
                  '<span>四条 —— 逐条忌事与盘面依据，触碰即败、不碰才有回旋</span></div>'
                  + "".join(rows) + '</div>')
    led.replace_with(new)


def _to_bound(led, items):
    rows = []
    for it in items:
        no = it["no"] or f"{len(rows) + 1:02d}"
        head = f'<header><b>{esc(it["title"])}</b></header>' if it["title"] else ""
        rows.append(f'<section class="jk-bd-item {it["tone"]}"><span class="jk-bd-no">{esc(no)}</span>'
                    f'<div class="jk-bd-b">{head}<p class="jk-bd-v">{it["body"]}</p></div></section>')
    new = soup_of('<div class="jk-bound jk-panel"><div class="jk-cap"><b>风险边界 · 本盘边界</b>'
                  '<span>只记录什么 · 判断停在哪 · 已知分歧 · 一票否决式风险</span></div>'
                  + "".join(rows) + '</div>')
    led.replace_with(new)


def _ledgers(soup):
    for led in list(soup.select("div.art-ledger")):
        h3 = led.find_previous("h3")
        ht = _h3_title(h3)
        cls = led.get("class") or []
        items = _led_items(led)
        if not items:
            continue
        if "art-ledger--tiers" in cls:
            _to_why(led, items)
        elif "art-ledger--conditions" in cls:
            if "避凶" in ht:
                _to_avoid(led, items)
            else:
                _to_bound(led, items)
        elif re.match(r"^1\.5(?!\d)", ht):
            _to_yongnote(led, items)
        elif any("按甲说" in it["title"] for it in items):
            _to_branch(led, items)
        elif any("若这件事" in it["body"] for it in items):
            _to_verify(led, items)
        else:
            _to_yongnote(led, items)


# ---------------------------------------------------------------- 结论摘要

def _scores(soup):
    grade, gscore, gfull = "", "", ""
    for h3 in soup.find_all("h3"):
        m = re.search(r"七级评级[：:]\s*([^\s（(]+)", txt(h3))
        if m:
            grade = m.group(1).strip()
            break
    for sc in list(soup.select("div.zw-scores")):
        rows = []
        for r in sc.select(".zs-row"):
            title = txt(r.select_one(".zs-top b"))
            num_el = r.select_one(".zs-num")
            num_html = inner(num_el) if num_el is not None else ""
            bar = r.select_one(".zs-track i")
            width = ""
            if bar is not None:
                mw = re.search(r"width:\s*(\d+)%", bar.get("style") or "")
                width = mw.group(1) if mw else ""
            note_el = r.select_one(".zs-note")
            note = inner(note_el) if note_el is not None else ""
            total = " total" if "total" in (r.get("class") or []) else ""
            if total:
                mt = re.match(r"\s*([\d.]+)\s*/\s*([\d.]+)", txt(num_el))
                if mt:
                    gscore, gfull = mt.group(1), mt.group(2)
            bar_html = f'<div class="jk-sc-track"><i style="width:{width}%"></i></div>' if width else ""
            rows.append(
                f'<div class="jk-sc-row{total}"><div class="jk-sc-top"><b>{esc(title)}</b>'
                f'<span class="jk-sc-num">{num_html}</span></div>{bar_html}'
                f'<p class="jk-sc-note">{note}</p></div>')
        if not rows:
            continue
        new = soup_of('<div class="jk-scores jk-panel"><div class="jk-cap">'
                      '<b>层次精讲 · 分项评分</b>'
                      '<span>用爻力度 · 神将主相 · 四位生克 —— 分项得分与依据</span></div>'
                      + "".join(rows) + '</div>')
        sc.replace_with(new)
        if grade and new.parent is not None:
            ranks = ["上上", "上吉", "中上", "中平", "中下", "下平", "下下"]
            spans = "".join(
                f'<span class="{"on" if n == grade else ""}">{n}</span>' for n in ranks)
            score_html = f'<em>{esc(gscore)}<i>/{esc(gfull)}</i></em>' if gscore else ""
            g = soup_of(f'<div class="jk-rank jk-panel"><div class="jk-rank-h">'
                        f'<span>七级评级</span><b>{esc(grade)}</b>{score_html}</div>'
                        f'<div class="jk-rank-bar">{spans}</div></div>')
            new.insert_before(g)


def _six(soup):
    for six in list(soup.select("div.zw-six")):
        cards = []
        for a in six.select("article.zsx-card"):
            no = txt(a.select_one(".zsx-no"))
            dim = txt(a.select_one(".zsx-dim"))
            main_el = a.select_one(".zsx-main")
            main = inner(main_el) if main_el is not None else ""
            evi_el = a.select_one(".zsx-evi")
            evi = f'<span class="jk-sx-evi">{inner(evi_el)}</span>' if evi_el is not None else ""
            cards.append(f'<article class="jk-sx"><span class="jk-sx-no">{esc(no)}</span>'
                         f'<b class="jk-sx-dim">{esc(dim)}</b><p class="jk-sx-main">{main}</p>'
                         f'{evi}</article>')
        if not cards:
            continue
        new = soup_of('<div class="jk-six jk-panel"><div class="jk-cap"><b>六维一句话</b>'
                      '<span>每句＝结论 + 半句依据 —— 求财 · 合作 · 来意 · 事态 · 风险 · 应期</span></div>'
                      + "".join(cards) + '</div>')
        six.replace_with(new)


# ---------------------------------------------------------------- 分歧并列

def _diverge(soup):
    for opt in list(soup.select("div.at-options")):
        h3 = opt.find_previous("h3")
        sub = _h3_title(h3)
        cards = []
        for ato in opt.select("article.ato"):
            h = ato.find("header")
            b = h.find("b") if h is not None else None
            title = txt(b)
            rows = []
            for f in ato.select(".ato-f"):
                i_el = f.find("i")
                sp = f.find("span")
                val = inner(sp) if sp is not None else ""
                rows.append(f'<div class="jk-dv-f"><i>{esc(txt(i_el))}</i><span>{val}</span></div>')
            verdict = ""
            v = ato.select_one(".ato-v")
            if v is not None:
                i_el = v.find("i")
                lab = txt(i_el) if i_el is not None else ""
                if i_el is not None:
                    i_el.decompose()
                verdict = (f'<div class="jk-dv-v"><i>{esc(lab)}</i>'
                           f'<div class="jk-dv-vb">{inner(v)}</div></div>')
            cards.append(f'<article class="jk-dv"><header class="jk-dv-h"><b>{esc(title)}</b></header>'
                         f'{"".join(rows)}{verdict}</article>')
        if not cards:
            continue
        new = soup_of('<div class="jk-diverge jk-panel"><div class="jk-cap">'
                      '<b>流派分歧 · 并列不择一</b>'
                      f'<span>{esc(sub)}</span></div><div class="jk-dv-grid">{"".join(cards)}</div></div>')
        opt.replace_with(new)


# ---------------------------------------------------------------- 确定性标注 / 趋避

def _cross(soup):
    for cr in list(soup.select("div.zw-cross")):
        cards = []
        for w in cr.select(".zwc"):
            cls = "consensus" if "consensus" in (w.get("class") or []) else (
                "warn" if "warn" in (w.get("class") or []) else "")
            no = txt(w.select_one(".zwc-no"))
            head = w.select_one(".zwc-head")
            b_el = head.find("b") if head is not None else None
            b = txt(b_el)
            verdict = txt(w.select_one(".zwc-verdict"))
            note_el = w.select_one(".zwc-note")
            note = txt(note_el) if note_el is not None else ""
            lanes = []
            for d in w.select(".zwc-lanes > div"):
                i_el = d.find("i")
                sp = d.find("span")
                lanes.append(f'<div class="jk-xc-lane"><i>{esc(txt(i_el))}</i>'
                             f'<span>{inner(sp) if sp is not None else ""}</span></div>')
            note_html = f'<span class="jk-xc-note">{esc(note)}</span>' if note else ""
            cards.append(
                f'<article class="jk-xc {cls}"><header class="jk-xc-h">'
                f'<span class="jk-xc-no">{esc(no)}</span><b>{esc(b)}</b>'
                f'<span class="jk-xc-verdict">{esc(verdict)}</span>{note_html}</header>'
                f'<div class="jk-xc-lanes">{"".join(lanes)}</div></article>')
        if not cards:
            continue
        new = soup_of('<div class="jk-cross jk-panel"><div class="jk-cap"><b>四维交叉验证</b>'
                      '<span>主路径 · 交叉验证 · 原文校验 —— 逐项定 确定 / 冲突 / 分歧 / 不确定</span>'
                      f'</div><div class="jk-xc-grid">{"".join(cards)}</div></div>')
        cr.replace_with(new)


def _actions(soup):
    for act in list(soup.select("div.at-actions")):
        cards = []
        for a in act.select(".ata-item"):
            k = txt(a.select_one(".ata-k"))
            main_el = a.select_one(".ata-main")
            main = inner(main_el) if main_el is not None else ""
            why_el = a.select_one(".ata-why")
            why = inner(why_el) if why_el is not None else ""
            cards.append(f'<article class="jk-act"><span class="jk-act-k">{esc(k)}</span>'
                         f'<div class="jk-act-b"><p class="jk-act-main">{main}</p>'
                         f'<p class="jk-act-basis">{why}</p></div></article>')
        if not cards:
            continue
        new = soup_of('<div class="jk-actions jk-panel"><div class="jk-cap"><b>趋吉行动图版</b>'
                      '<span>五条，都对着盘面来的 —— 每条附「据」</span></div>'
                      + "".join(cards) + '</div>')
        act.replace_with(new)


# ---------------------------------------------------------------- 2.x / 3.x 题录化

def _wrap_pos(soup):
    for h3 in list(soup.find_all("h3")):
        ht = txt(h3)
        m = re.match(r"^2\.\d+\s*(.*)$", ht)
        if not m:
            continue
        title = m.group(1).split("——")[0].strip() or m.group(1).strip()
        sibs = []
        sib = h3.find_next_sibling()
        while sib is not None and sib.name not in ("h2", "h3"):
            sibs.append(sib)
            sib = sib.find_next_sibling()
        if not sibs:
            continue
        wrap = soup_of(
            f'<div class="jk-pos jk-panel"><div class="jk-cap"><b>{esc(title)}</b>'
            '<span>术语解读 ↔ 问事解读 · 白话落到你身上 · 附反例</span></div></div>')
        h3.insert_after(wrap)
        for s in sibs:
            wrap.append(s.extract())


def _wrap_classic(soup):
    for h3 in list(soup.find_all("h3")):
        ht = txt(h3)
        m = re.match(r"^3\.\d+\s*(.*)$", ht)
        if not m:
            continue
        rest = m.group(1).strip()
        if "——" in rest:
            book, topic = rest.split("——", 1)
            title = topic.strip() or rest
            sub = f"{book.strip()} · 原文 → 逐句白话 → 套到本盘"
        else:
            title = rest
            sub = "原文 → 逐句白话 → 套到本盘"
        sibs = []
        sib = h3.find_next_sibling()
        while sib is not None and sib.name not in ("h2", "h3"):
            sibs.append(sib)
            sib = sib.find_next_sibling()
        if not sibs:
            continue
        wrap = soup_of(
            f'<section class="jk-classic jk-panel"><div class="jk-cap">'
            f'<b>{esc(title)}</b><span>{esc(sub)}</span></div></section>')
        h3.insert_after(wrap)
        for s in sibs:
            wrap.append(s.extract())


_IMP_MAP = {
    "zw-impact": "jk-impact",
    "zwi-spectrum": "jki-spectrum",
    "zwi-spec-top": "jki-top",
    "zwi-bar": "jki-bar",
    "zwi-legend": "jki-legend",
    "zwi-group": "jki-group",
    "zwi-group-h": "jki-gh",
    "zwi-grid": "jki-grid",
    "zwi-card": "jki-card",
    "zwi-no": "jki-no",
    "zwi-tag": "jki-tag",
    "zwi-val": "jki-val",
    "zwi-desc": "jki-desc",
}


def _impact(soup):
    for imp in list(soup.select("div.zw-impact")):
        in_more = imp.find_parent("details", class_="imp-more") is not None
        for el in [imp] + list(imp.find_all(True)):
            cls = el.get("class") or []
            new = []
            for c in cls:
                nc = _IMP_MAP.get(c, c)
                if nc not in new:
                    new.append(nc)
            if new:
                el["class"] = new
        _add_cls(imp, "jk-panel")
        if in_more:
            cap(imp, "影响权重图谱 · 余项细节",
                "修正级 / 取象级 / 刻度级 —— 应期刻度、取象补充与自检记录", "jk-cap")
        else:
            cap(imp, "盘面影响总表 · 影响权重图谱",
                "盘面因素按决定力分层 —— 决定级 / 修正级 / 取象级 / 刻度级", "jk-cap")


def _unwrap_tb(soup):
    for tb in list(soup.select("div.tb")):
        kids = [k for k in tb.children if getattr(k, "name", None)]
        if not kids:
            tb.decompose()
            continue
        for k in list(kids):
            if "tbl-cap" in (k.get("class") or []):
                k.decompose()
                continue
            tb.insert_before(k.extract())
        tb.decompose()


# ---------------------------------------------------------------- 金标：趋吉避凶 / 白话总结 / 风险边界

def _find_h3(soup, no):
    pat = re.compile(r"^%s(?!\d)" % no.replace(".", r"\."))
    for h3 in soup.find_all("h3"):
        if pat.match(txt(h3)):
            return h3
    return None


def _h3_sub(h3):
    el = h3.select_one(".h3-s") if h3 is not None else None
    return txt(el) if el is not None else ""


def _boards(soup):
    """9.1 趋吉 / 9.2 避凶 → 金标双翼行动盘（保留 jk-actions / jk-avoid 根类）。"""
    for act in list(soup.select("div.jk-actions")):
        h3 = act.find_previous("h3")
        sub = _h3_sub(h3) or "都对着盘面来的"
        items = []
        for a in act.select(".jk-act"):
            k_el = a.select_one(".jk-act-k")
            main_el = a.select_one(".jk-act-main")
            why_el = a.select_one(".jk-act-basis")
            why = inner(why_el).replace("<i>据</i>", "据 · ") if why_el is not None else ""
            items.append({"title": esc(txt(k_el)),
                          "body": inner(main_el) if main_el is not None else "",
                          "note": why})
        if not items:
            continue
        new = soup_of(board_html("jk-actions", "ji", "趋吉", sub, items))
        act.replace_with(new)

    for av in list(soup.select("div.jk-avoid")):
        h3 = av.find_previous("h3")
        sub = _h3_sub(h3)
        sub = (sub + "，都对应具体结构") if sub else "每条都对应具体结构"
        items = []
        for it in av.select(".jk-avoid-item"):
            t_el = it.select_one(".jk-avoid-h b")
            v_el = it.select_one(".jk-avoid-v")
            items.append({"title": esc(txt(t_el)),
                          "body": inner(v_el) if v_el is not None else "",
                          "note": ""})
        if not items:
            continue
        new = soup_of(board_html("jk-avoid", "bi", "避凶", sub, items))
        av.replace_with(new)


def _summary(soup):
    """9.3 白话总结 → section.bh-summary.art-derived（保留全文与 <b>）。"""
    h3 = _find_h3(soup, "9.3")
    if h3 is None:
        return
    card = h3.find_next_sibling()
    while card is not None and getattr(card, "name", None) not in ("article", "div", "section"):
        card = card.find_next_sibling()
    if card is None or "verdict-card" not in (card.get("class") or []):
        return
    paras = []
    for p in card.select(".vc-body p"):
        lab_el = p.select_one(".p-label")
        lab = txt(lab_el)
        if lab_el is not None:
            lab_el.extract()
        paras.append((lab, inner(p)))
    if not paras:
        return
    lab0, rest0 = paras[0]
    lead = (esc(lab0) + "：" if lab0 else "") + rest0
    items = [(esc(lab) + "：" if lab else "") + rest for lab, rest in paras[1:]]
    new = soup_of(summary_html("9.3", lead, items))
    h3.insert_before(new)
    card.decompose()
    h3.decompose()


def _sync_toc(soup):
    """H2 数量变化后重排卷目（编号 / 链接 / 「共 N 节」）。"""
    toc = soup.select_one(".art-toc")
    lst = toc.select_one(".art-toc-list") if toc is not None else None
    page = soup.select_one(".page")
    if lst is None or page is None:
        return
    h2s = [h for h in page.find_all("h2") if h.get_text(" ", strip=True)]
    items = []
    for i, h in enumerate(h2s, 1):
        if not h.get("id"):
            h["id"] = "art-sec-%02d-r" % i
        t_el = h.select_one(".h2-t")
        title = txt(t_el) if t_el is not None else txt(h)
        items.append(
            f'<li class="art-toc-item"><a href="#{esc(h["id"])}">'
            f'<span class="art-toc-no">{i:02d}</span>'
            f'<span class="art-toc-t">{esc(title)}</span></a></li>')
    new_ol = soup_of(f'<ol class="art-toc-list">{"".join(items)}</ol>')
    lst.replace_with(new_ol)
    em = toc.select_one(".art-toc-h em")
    if em is not None:
        em.string = re.sub(r"共\s*\d+\s*节", "共 %d 节" % len(h2s), txt(em)) or f"共 {len(h2s)} 节"


def _risk(soup):
    """9.5 风险边界 → 独立 H2 风险边界 + verdict-card（保留 jk-bound）+ 原免责 art-note-line。"""
    h3 = _find_h3(soup, "9.5")
    if h3 is None:
        return
    panel, bq, to_remove = None, None, []
    anchor = h3.find_next_sibling()
    while anchor is not None and getattr(anchor, "name", None) not in ("h2", "h3"):
        cls = anchor.get("class") or []
        if "jk-bound" in cls:
            panel = anchor
        if anchor.name == "blockquote" and "art-note-line" in cls:
            bq = anchor
        to_remove.append(anchor)
        anchor = anchor.find_next_sibling()
    entries = []
    if panel is not None:
        for row in panel.select(".jk-bd-item"):
            hb = row.select_one(".jk-bd-b > header b")
            v = row.select_one(".jk-bd-v")
            body = inner(v) if v is not None else ""
            label = txt(hb)
            if label.startswith("本课只记录") or label.startswith("本盘只记录"):
                entries.append({"label": "本盘边界", "key": "landing",
                                "text": f"<b>{esc(label)}</b>：{body}"})
            elif label.startswith("判断停在哪"):
                if re.sub(r"[\s：:]", "", body) == re.sub(r"[\s：:]", "", label):
                    body = ""
                entries.append({"label": label, "key": "default", "text": body})
            elif label.startswith("已知分歧"):
                entries.append({"text": f"<b>{esc(label)}</b>：{body}"})
            elif label.startswith("一处已知风险"):
                entries.append({"label": label, "key": "counter", "text": body})
            elif label:
                entries.append({"text": f"<b>{esc(label)}</b>：{body}"})
            else:
                entries.append({"text": body})
    if not entries:
        return
    disc = inner(bq) if bq is not None else ""
    html = ('<h2><span class="h2-t">风险边界</span></h2>'
            + risk_html(entries, root_cls="jk-bound", disclaimer=disc))
    nodes = frag(html)
    parent = h3.parent
    if anchor is not None:
        for n in nodes:
            anchor.insert_before(n)
    else:
        for n in nodes:
            parent.append(n)
    for n in to_remove:
        n.decompose()
    h3.decompose()
    _sync_toc(soup)


def _fill_grids(soup):
    """奇数末项补满网格：按容器列数给末项打 .jk-fill，杜绝空白格。"""
    for sel, item_cls, cols in [
        (".jk-xc-grid", "jk-xc", 2),
        (".jki-grid", "jki-card", 2),
        (".jk-proof.jk-panel", "jk-pf", 3),
    ]:
        for cont in soup.select(sel):
            kids = [k for k in cont.find_all(recursive=False)
                    if item_cls in (k.get("class") or [])]
            if kids and len(kids) % cols:
                _add_cls(kids[-1], "jk-fill")


# ---------------------------------------------------------------- 入口

def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    old_proof_root = soup.select_one("div.jk-legend")
    fig = _pan(soup)
    _legend(soup, fig)
    _caps_existing(soup)
    _def_lists(soup)
    _proof(old_proof_root)
    _ledgers(soup)
    _scores(soup)
    _six(soup)
    _diverge(soup)
    _cross(soup)
    _actions(soup)
    _boards(soup)
    _summary(soup)
    _risk(soup)
    _wrap_pos(soup)
    _wrap_classic(soup)
    _impact(soup)
    _unwrap_tb(soup)
    _fill_grids(soup)
    return soup


# ===== R3_DESIGN_PATCH_20261217：第三轮设计整改（应期四候选 / 四维交叉验证 / 用爻取法 / at-cert） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第三轮：金口诀重点图鉴重排 =====
   1) 8.1 应期四候选：题头整行 + 2×2 细线牙版铺满；
   2) 7.x 四维交叉验证：题头整行 + 2 列细线；9 条末条跨整行（不留空格）；
   3) 用爻取法：题头整行 + 四位四列铺满（原题头占格导致错位空格）；
   4) 确定性标注 at-cert：三栏细线牙版 + 状态分色顶线。 */
body .jk-cands.jk-panel{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;
  margin:3mm 0 5.6mm!important;padding:0!important;background:var(--line)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .jk-cands.jk-panel>.jk-cap{grid-column:1/-1!important;margin:0!important;background:#FCFBF8!important}
body .jk-cands.jk-panel>.jk-cand{padding:3.4mm 4mm 3.2mm!important;background:#fff!important;border:0!important;border-top:0!important;min-width:0!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .jk-cands.jk-panel>.jk-cand:first-of-type{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .jk-cands .jk-cand header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .jk-cands .jk-cand header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;color:var(--ink)!important}
body .jk-cands .jk-cand-main{margin:1.6mm 0 .4mm!important;font-family:var(--serif)!important;font-size:17pt!important;font-weight:800!important;color:var(--fox-deep)!important;line-height:1.2!important}
body .jk-cands .jk-cand-date{font-size:8pt!important;color:var(--muted)!important;padding-bottom:1.2mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .jk-cands .jk-cand-how{margin:1.2mm 0 0!important;font-size:8pt!important;line-height:1.68!important;color:var(--muted)!important}
body .jk-cands .jk-cand-conf{margin-top:auto!important;padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important;font-size:8pt!important;line-height:1.6!important;color:var(--ink2)!important}
body .jk-yong,body .jk-yong.jk-panel{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;
  margin:3mm 0 5.6mm!important;padding:0!important;background:var(--line)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .jk-yong>.jk-cap{grid-column:1/-1!important;margin:0!important;background:#FCFBF8!important}
body .jk-yong>.jk-yc{padding:3.4mm 4mm 3.2mm!important;background:#fff!important;border:0!important;border-top:0!important;min-width:0!important;display:flex!important;flex-direction:column!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .jk-yong>.jk-yc.yong{background:#FCF8F4!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .jk-yong .jk-yc header{padding-bottom:1mm!important;margin-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .jk-yong .jk-yc header b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;color:var(--ink)!important}
body .jk-yong .jk-yc-val{font-family:var(--serif)!important;font-size:20pt!important;font-weight:800!important;line-height:1.15!important;margin:.6mm 0 .8mm!important;color:var(--ink)!important}
body .jk-yong .jk-yc.yong .jk-yc-val{color:var(--fox-deep)!important}
body .jk-yong .jk-yc em{font-style:normal!important;font-size:7.8pt!important;line-height:1.6!important;color:var(--muted)!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important}
body .jk-cross.jk-panel{display:flex!important;flex-direction:column!important;margin:3mm 0 5.6mm!important;padding:0!important;
  background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .jk-cross>.jk-cap{margin:0!important;background:#FCFBF8!important}
body .jk-xc-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .jk-xc-grid>.jk-xc:last-child:nth-child(odd){grid-column:1/-1!important}
body .jk-xc-grid>.jk-fill{grid-column:1/-1!important}
body .jk-xc-grid>.jk-xc{background:#fff!important;min-width:0!important;padding:3mm 4mm!important}
body .at-cert{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;
  margin:3mm 0 5.6mm!important;padding:0!important;background:var(--line)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .at-cert>.ac-item{padding:3.4mm 4mm 3.2mm!important;background:#fff!important;border:0!important;min-width:0!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .at-cert>.ac-item.ok{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .at-cert>.ac-item.pending{box-shadow:inset 0 2pt 0 var(--ochre)!important}
body .at-cert>.ac-item.doubt{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .at-cert .ac-h{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1.4mm!important;margin-bottom:1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .at-cert .ac-h i{font-style:normal!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;color:var(--ink)!important}
body .at-cert .ac-stamp{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:6.8pt!important;font-weight:700!important;padding:.15mm 1.4mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .at-cert .ac-b{font-size:8.8pt!important;line-height:1.82!important;color:var(--ink2)!important}
@media (max-width:860px){
  body .jk-cands.jk-panel,body .jk-xc-grid{grid-template-columns:1fr!important}
  body .jk-yong,body .jk-yong.jk-panel{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .at-cert{grid-template-columns:1fr!important}
}
"""

_r3_prev_polish = polish


def _r3_polish(soup):
    # 应期四候选：清掉嵌套的 <b><b>…</b></b>（保留文字，只去重复标签）
    for hb in soup.select(".jk-cands .jk-cand header b"):
        inner_b = hb.find("b")
        if inner_b is not None and len(hb.find_all(recursive=False)) == 1 and txt(hb) == txt(inner_b):
            hb.unwrap()


def polish(soup):
    _r3_prev_polish(soup)
    _r3_polish(soup)
    _r4_polish(soup)
    _r5_polish(soup)
    _r6_polish(soup)
    _jkj_kongma(soup)
    _r7_polish(soup)


# ===== R4_DESIGN_PATCH_20261217：第四轮设计整改（金口诀应期候选 / 四维交叉 / 用爻 / at-cert） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第四轮：金口诀重点图鉴精修 =====
   1) 应期四候选：题头整行 + 2×2 牙版；主月大字 + 公历小字；取法/置信左签右值；
   2) 四维交叉验证：2 列细线 + 末条跨整行；状态签按 确定/冲突/不确定 三色，最后一维三栏横排；
   3) 用爻取法：四位四列；用爻卡浅狐底 + 实心狐章「用爻」，阴阳大字 23pt；
   4) at-cert：三栏证书版。 */
body .jk-cap{flex-wrap:nowrap!important}
body .jk-cap b{flex:0 0 auto!important;white-space:nowrap!important}
body .jk-cap span{flex:1 1 auto!important;min-width:0!important}

/* —— 8.1 应期四候选 —— */
body .jk-cands.jk-panel>.jk-cand{display:flex!important;flex-direction:column!important;
  padding:3.8mm 4.2mm 3.4mm!important;box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .jk-cands.jk-panel>.jk-cand:first-of-type{box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .jk-cands .jk-cand header{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
  padding:0 0 1.2mm!important;margin:0!important;border-bottom:.5pt solid var(--line)!important}
body .jk-cands .jk-cand header b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
  font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;
  letter-spacing:.06em!important;line-height:1.5!important;color:var(--ink)!important}
body .jk-cands .jk-cand header b::before{content:"";flex:0 0 auto;width:1.6mm;height:1.6mm;background:var(--fox)}
body .jk-cands .jk-cand-main{margin:2mm 0 .4mm!important;font-family:var(--serif)!important;
  font-size:18pt!important;font-weight:800!important;line-height:1.2!important;color:var(--fox-deep)!important}
body .jk-cands .jk-cand-date{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:7.6pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;
  padding:0 0 1.4mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .jk-cands .jk-cand-how{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;
  gap:2mm!important;align-items:baseline!important;margin:1.4mm 0 0!important;
  font-family:var(--serif)!important;font-size:8.4pt!important;line-height:1.7!important;color:var(--ink2)!important}
body .jk-cands .jk-cand-how i,body .jk-cands .jk-cand-conf i{font-style:normal!important;
  font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.1em!important;line-height:1.9!important;color:var(--faint)!important;margin:0!important}
body .jk-cands .jk-cand-conf{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;
  gap:2mm!important;align-items:baseline!important;margin-top:auto!important;padding-top:1.6mm!important;
  border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;
  font-size:8.2pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink)!important}

/* —— 7.x 四维交叉验证 —— */
body .jk-cross.jk-panel{background:#fff!important}
body .jk-xc-grid{gap:1px!important;background:var(--line)!important}
body .jk-xc-grid>.jk-xc{display:flex!important;flex-direction:column!important;position:relative!important;
  min-width:0!important;padding:3.2mm 4mm 3mm!important;background:#fff!important;border:0!important;
  box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .jk-xc-grid>.jk-xc:last-child:nth-child(odd),body .jk-xc-grid>.jk-fill{grid-column:1/-1!important}
body .jk-xc-grid>.jk-xc.jk-xc-ok{box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .jk-xc-grid>.jk-xc.jk-xc-warn{box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important}
body .jk-xc-grid>.jk-xc.jk-xc-unknown{box-shadow:inset 0 2.4pt 0 var(--ochre)!important}
body .jk-xc-h{display:grid!important;grid-template-columns:auto minmax(0,1fr) auto!important;
  grid-template-areas:"no title verdict" "no note note"!important;column-gap:2mm!important;row-gap:.8mm!important;
  align-items:baseline!important;margin:0 0 1.8mm!important;padding:0 0 1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .jk-xc-no{grid-area:no!important;font-family:var(--num)!important;font-size:7pt!important;
  font-weight:700!important;line-height:1.6!important;color:var(--fox-deep)!important}
body .jk-xc-h b{grid-area:title!important;font-family:var(--serif)!important;font-size:10.4pt!important;
  font-weight:800!important;line-height:1.5!important;color:var(--ink)!important}
body .jk-xc-verdict{grid-area:verdict!important;align-self:start!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;letter-spacing:.1em!important;
  padding:.15mm 1.4mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;
  background:#fff!important;white-space:nowrap!important}
body .jk-xc.jk-xc-ok .jk-xc-verdict{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .jk-xc.jk-xc-warn .jk-xc-verdict{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .jk-xc.jk-xc-unknown .jk-xc-verdict{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .jk-xc-note{grid-area:note!important;margin:0!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.6pt!important;line-height:1.6!important;color:var(--muted)!important}
body .jk-xc-lanes{display:flex!important;flex-direction:column!important;gap:0!important}
body .jk-xc-lane{display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;gap:2mm!important;
  align-items:baseline!important;padding:1mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
  font-family:var(--serif)!important;font-size:8.2pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .jk-xc-lane:last-child{border-bottom:0!important}
body .jk-xc-lane i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .jk-xc-lane span{overflow-wrap:anywhere!important;font-weight:600!important;color:var(--ink2)!important}
body .jk-xc.jk-fill .jk-xc-lanes{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:0 4mm!important}
body .jk-xc.jk-fill .jk-xc-lane{border-bottom:0!important;border-right:.5pt dotted var(--line2)!important;padding-right:3mm!important}
body .jk-xc.jk-fill .jk-xc-lane:last-child{border-right:0!important;padding-right:0!important}

/* —— 7.x 用爻取法 —— */
body .jk-yong>.jk-yc{padding:3.6mm 4.2mm 3.2mm!important;box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .jk-yong>.jk-yc.yong{background:#FCF8F4!important;box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .jk-yong .jk-yc header{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
  gap:1.4mm!important;padding:0 0 1.2mm!important;margin:0 0 1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .jk-yong .jk-yc header b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:800!important;
  letter-spacing:0!important;line-height:1.5!important;color:var(--ink)!important;white-space:nowrap!important}
body .jk-yong .jk-yc header em.jk-yc-tag{flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:6.4pt!important;font-weight:800!important;letter-spacing:.06em!important;padding:.1mm 1.2mm!important;
  color:#fff!important;background:var(--fox)!important;border:.5pt solid var(--fox-deep)!important;line-height:1.5!important}
body .jk-yong .jk-yc-val{font-family:var(--serif)!important;font-size:23pt!important;font-weight:800!important;
  line-height:1.12!important;margin:.4mm 0 1mm!important;color:var(--ink)!important}
body .jk-yong .jk-yc.yong .jk-yc-val{color:var(--fox-deep)!important}
body .jk-yong .jk-yc>em{font-style:normal!important;font-family:var(--sans)!important;font-size:7.4pt!important;
  line-height:1.65!important;color:var(--muted)!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important}

/* —— 确定性标注 at-cert：三栏证书版 —— */
body .at-cert{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;
  margin:3mm 0 5.6mm!important;padding:0!important;background:var(--line)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .at-cert>.ac-item{position:relative!important;display:flex!important;flex-direction:column!important;
  padding:3.4mm 4mm 3.6mm!important;background:#fff!important;border:0!important;min-width:0!important;
  box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .at-cert>.ac-item.ok{box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .at-cert>.ac-item.pending{box-shadow:inset 0 2.4pt 0 var(--ochre)!important;background:#FCFBF7!important}
body .at-cert>.ac-item.doubt{box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important;background:#FDF9F8!important}
body .at-cert .ac-h{display:flex!important;flex-direction:column-reverse!important;align-items:flex-start!important;
  gap:1.4mm!important;padding:0 0 1.6mm!important;margin:0 0 2mm!important;border-bottom:.5pt solid var(--line)!important}
body .at-cert .ac-stamp{align-self:flex-start!important;margin:0!important;display:inline-block!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;
  letter-spacing:.14em!important;padding:.2mm 1.6mm!important;border:.5pt solid var(--line2)!important;
  color:var(--muted)!important;background:#fff!important}
body .at-cert>.ac-item.ok .ac-stamp{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .at-cert>.ac-item.pending .ac-stamp{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .at-cert>.ac-item.doubt .ac-stamp{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .at-cert .ac-h i{display:block!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:10.4pt!important;font-weight:800!important;line-height:1.5!important;color:var(--ink)!important}
body .at-cert .ac-b,body .at-cert .art-long{font-family:var(--serif)!important;font-size:8.8pt!important;
  line-height:1.84!important;color:var(--ink2)!important}
body .at-cert .ac-list{margin:0!important;padding:0!important;list-style:none!important}
body .at-cert .ac-list li{position:relative!important;margin:0 0 1.5mm!important;padding:0 0 0 4.2mm!important;
  font-family:var(--serif)!important;font-size:8.4pt!important;line-height:1.74!important;color:var(--ink2)!important}
body .at-cert .ac-list li:last-child{margin-bottom:0!important}
body .at-cert .ac-list li::before{content:"";position:absolute;left:0;top:1.9mm;width:1.5mm;height:1.5mm;background:var(--line2)}
body .at-cert>.ac-item.ok .ac-list li::before{background:var(--jade-deep)}
body .at-cert>.ac-item.pending .ac-list li::before{background:var(--ochre)}
body .at-cert>.ac-item.doubt .ac-list li::before{background:var(--cinnabar)}
@media (max-width:860px){
  body .jk-cands.jk-panel,body .jk-xc-grid{grid-template-columns:1fr!important}
  body .jk-yong,body .jk-yong.jk-panel{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .jk-xc.jk-fill .jk-xc-lanes{grid-template-columns:1fr!important;gap:0!important}
  body .jk-xc.jk-fill .jk-xc-lane{border-right:0!important;padding-right:0!important;border-bottom:.5pt dotted var(--line2)!important}
  body .jk-xc.jk-fill .jk-xc-lane:last-child{border-bottom:0!important}
  body .at-cert{grid-template-columns:1fr!important}
}
"""


def _r4_polish(soup):
    # 1) 应期四候选：去掉「取法」标签的历史内联样式（保留文字，样式由专属 CSS 接管）
    for i in soup.select(".jk-cands .jk-cand-how i"):
        if i.has_attr("style"):
            del i["style"]
    # 2) 四维交叉验证：按判词分三态（确定=青玉 / 冲突·分歧=朱砂 / 不确定=赭石）
    for art in soup.select(".jk-xc-grid .jk-xc"):
        v = art.select_one(".jk-xc-verdict")
        t = txt(v) if v is not None else ""
        cls = [c for c in (art.get("class") or []) if c not in ("jk-xc-ok", "jk-xc-warn", "jk-xc-unknown")]
        if "不确定" in t or "存疑" in t:
            cls.append("jk-xc-unknown")
        elif "冲突" in t or "分歧" in t:
            cls.append("jk-xc-warn")
        elif "确定" in t or "一致" in t:
            cls.append("jk-xc-ok")
        art["class"] = cls


# ===== R5_DESIGN_PATCH_20261217：第五轮设计整改（金口诀确定性标注：典藏证书 · 三鉴录） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第五轮：确定性标注（金口诀 .at-cert.jk-cert）=====
   对齐四份金标的纸本编辑气质：纸白为底、墨线结构、衬线大字、朱印点题、大留白。
   去掉浅色块表格感，改为「典藏证书 · 三鉴录」：
   1) 题头纸底 + 狐橙方点 + 衬线标题 + 右侧朱砂「鉴」印；
   2) 三段横展：左 20mm 状态栏 = 竖排双线方章（微斜手盖感），右栏 12pt 衬线题
      （母题 + 括号小题降级）+ 1.4pt 状态短横 + 9.4pt 衬线证词 / 9pt 朱砂「×」条款；
   3) 段间 .5pt 发丝线 + 左缘 1.2mm 状态色细条 + 右侧 32pt 极淡状态水印（定 / 疑 / 辨）；
   4) 窄屏三段改单列：横排方章 → 题 → 证词/条款。 */
body .at-cert.jk-cert{
  position:relative!important;counter-reset:jkcert!important;
  display:flex!important;flex-direction:column!important;gap:0!important;
  margin:3.6mm 0 6mm!important;padding:0!important;background:var(--paper)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .at-cert.jk-cert>.jk-cap{
  display:flex!important;align-items:center!important;justify-content:space-between!important;gap:4mm!important;
  padding:3.4mm 5.6mm 2.8mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line)!important;flex-wrap:nowrap!important}
body .at-cert.jk-cert>.jk-cap b{
  flex:0 0 auto!important;white-space:nowrap!important;display:inline-flex!important;align-items:center!important;
  gap:2mm!important;font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:800!important;
  letter-spacing:.2em!important;line-height:1.4!important;color:var(--ink)!important}
body .at-cert.jk-cert>.jk-cap b::before{
  content:""!important;flex:0 0 auto!important;width:1.8mm!important;height:1.8mm!important;background:var(--fox)!important}
body .at-cert.jk-cert>.jk-cap span{
  flex:1 1 auto!important;min-width:0!important;text-align:right!important;padding-right:1.6mm!important;
  font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
  letter-spacing:.08em!important;line-height:1.6!important;color:var(--faint)!important}
body .at-cert.jk-cert>.jk-cap::after{
  content:"鉴";flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
  width:7.2mm!important;height:7.2mm!important;background:var(--cinnabar)!important;color:#fff!important;
  font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;line-height:1!important;
  transform:rotate(-2.4deg)!important}
body .at-cert.jk-cert>.ac-item{
  counter-increment:jkcert!important;position:relative!important;display:block!important;
  min-width:0!important;padding:6.4mm 6mm 6.4mm 32.6mm!important;background:var(--paper)!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important;overflow:hidden!important}
body .at-cert.jk-cert>.ac-item:last-child{border-bottom:0!important}
body .at-cert.jk-cert>.ac-item.ok{box-shadow:inset 1.2mm 0 0 var(--jade-deep)!important}
body .at-cert.jk-cert>.ac-item.pending{box-shadow:inset 1.2mm 0 0 var(--ochre)!important}
body .at-cert.jk-cert>.ac-item.doubt{box-shadow:inset 1.2mm 0 0 var(--cinnabar)!important}
body .at-cert.jk-cert>.ac-item::before{
  position:absolute!important;right:7mm!important;top:50%!important;transform:translateY(-50%)!important;
  font-family:var(--serif)!important;font-size:32pt!important;font-weight:800!important;line-height:1!important;
  letter-spacing:0!important;pointer-events:none!important;user-select:none!important}
body .at-cert.jk-cert>.ac-item.ok::before{content:"定";color:var(--jade-deep)!important;opacity:.08!important}
body .at-cert.jk-cert>.ac-item.pending::before{content:"疑";color:var(--ochre)!important;opacity:.10!important}
body .at-cert.jk-cert>.ac-item.doubt::before{content:"辨";color:var(--cinnabar)!important;opacity:.08!important}
body .at-cert.jk-cert>.ac-item::after{
  content:"";position:absolute;left:29mm;top:5mm;bottom:5mm;width:.5pt;background:var(--line2)}
body .at-cert.jk-cert .ac-h{display:contents!important}
body .at-cert.jk-cert .ac-stamp{
  position:absolute!important;left:9.2mm!important;top:6.8mm!important;
  display:inline-grid!important;place-items:center!important;writing-mode:vertical-rl!important;
  text-orientation:upright!important;box-sizing:border-box!important;
  width:8.6mm!important;height:21mm!important;padding:0 0!important;margin:0!important;
  font-style:normal!important;font-family:var(--serif)!important;font-size:9pt!important;font-weight:800!important;
  letter-spacing:.18em!important;line-height:1!important;color:var(--jade-deep)!important;
  background:var(--paper)!important;border:1pt solid var(--jade-deep)!important;
  outline:.5pt solid var(--jade-deep)!important;outline-offset:1.2mm!important;
  transform:rotate(-2.2deg)!important}
body .at-cert.jk-cert>.ac-item.ok .ac-stamp{
  color:var(--jade-deep)!important;background:var(--paper)!important;
  border:1pt solid var(--jade-deep)!important;outline-color:var(--jade-deep)!important}
body .at-cert.jk-cert>.ac-item.pending .ac-stamp{
  color:var(--ochre)!important;background:var(--paper)!important;
  border:1pt solid var(--ochre)!important;outline-color:var(--ochre)!important}
body .at-cert.jk-cert>.ac-item.doubt .ac-stamp{
  color:var(--cinnabar)!important;background:var(--paper)!important;
  border:1pt solid var(--cinnabar)!important;outline-color:var(--cinnabar)!important}
body .at-cert.jk-cert .ac-h i{
  display:block!important;position:relative!important;
  margin:0 16mm 0 0!important;padding:0 0 2.4mm!important;border-bottom:.5pt solid var(--line)!important;
  font-style:normal!important;font-family:var(--serif)!important;font-size:12pt!important;
  font-weight:800!important;letter-spacing:.04em!important;line-height:1.5!important;color:var(--ink)!important}
body .at-cert.jk-cert .ac-h i::before{
  content:"0" counter(jkcert) "  ";font-family:var(--num)!important;font-size:7.6pt!important;
  font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;
  vertical-align:.32em!important;margin-right:2mm!important}
body .at-cert.jk-cert .ac-h i::after{
  content:"";position:absolute!important;left:0;bottom:-.5pt;width:16mm;height:1.4pt;
  background:var(--jade-deep)!important}
body .at-cert.jk-cert>.ac-item.ok .ac-h i::after{background:var(--jade-deep)!important}
body .at-cert.jk-cert>.ac-item.pending .ac-h i::after{background:var(--ochre)!important}
body .at-cert.jk-cert>.ac-item.doubt .ac-h i::after{background:var(--cinnabar)!important}
body .at-cert.jk-cert .jk-cert-tt{
  font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important}
body .at-cert.jk-cert .jk-cert-sub{
  display:inline!important;font-family:var(--serif)!important;font-size:8.8pt!important;
  font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;margin-left:.8mm!important}
body .at-cert.jk-cert .ac-b{
  margin:3.4mm 16mm 0 0!important;padding:0!important;
  font-family:var(--serif)!important;font-size:9.4pt!important;line-height:1.95!important;
  letter-spacing:.01em!important;color:var(--ink2)!important;text-align:justify!important}
body .at-cert.jk-cert .ac-b b{font-weight:800!important;color:var(--ink)!important}
body .at-cert.jk-cert .ac-list{
  display:flex!important;flex-direction:column!important;gap:0!important;
  margin:3.4mm 16mm 0 0!important;padding:0!important;list-style:none!important}
body .at-cert.jk-cert .ac-list li{
  position:relative!important;margin:0!important;padding:2.6mm 0 2.6mm 7.6mm!important;
  border-bottom:.5pt dotted var(--line2)!important;
  font-family:var(--serif)!important;font-size:9pt!important;line-height:1.9!important;color:var(--ink2)!important}
body .at-cert.jk-cert .ac-list li:first-child{padding-top:0!important}
body .at-cert.jk-cert .ac-list li:last-child{padding-bottom:0!important;border-bottom:0!important}
body .at-cert.jk-cert .ac-list li::before{
  content:"×";position:absolute!important;left:0!important;top:3mm!important;
  display:inline-grid!important;place-items:center!important;width:4.2mm!important;height:4.2mm!important;
  background:var(--cinnabar)!important;color:#fff!important;font-family:var(--sans)!important;
  font-size:8.4pt!important;font-weight:800!important;line-height:1!important}
body .at-cert.jk-cert .ac-list li:first-child::before{top:.4mm!important}
body .at-cert.jk-cert .ac-list li b{font-weight:800!important;color:var(--ink)!important}
@media (max-width:860px){
  body .at-cert.jk-cert>.jk-cap{flex-wrap:wrap!important;gap:1.2mm 3mm!important}
  body .at-cert.jk-cert>.jk-cap span{flex-basis:100%!important;order:3!important;text-align:left!important;padding-right:0!important}
  body .at-cert.jk-cert>.jk-cap::after{margin-left:auto!important}
  body .at-cert.jk-cert>.ac-item{
    display:flex!important;flex-direction:column!important;gap:3mm!important;
    padding:4.8mm 4.4mm 5mm 4.6mm!important}
  body .at-cert.jk-cert>.ac-item::after{display:none}
  body .at-cert.jk-cert>.ac-item::before{
    font-size:24pt!important;right:3mm!important;top:3.4mm!important;transform:none!important}
  body .at-cert.jk-cert .ac-stamp{
    position:static!important;order:1!important;justify-self:auto!important;
    display:inline-grid!important;writing-mode:horizontal-tb!important;
    width:auto!important;height:auto!important;min-width:0!important;padding:1mm 2mm!important;
    margin:0!important;font-size:8.4pt!important;letter-spacing:.12em!important;line-height:1.5!important;
    transform:none!important}
  body .at-cert.jk-cert .ac-h i{order:2!important;margin:0 8mm 0 0!important;padding-bottom:1.8mm!important}
  body .at-cert.jk-cert .ac-b,body .at-cert.jk-cert .ac-list{
    order:3!important;margin:0 8mm 0 0!important}
}
"""


def _r5_polish(soup):
    """确定性标注：加挂 jk-cert、注入题头「确定性清单」，并把括号副题降级为小题（保留原文）。"""
    for cert in soup.select("div.at-cert"):
        cls = [c for c in (cert.get("class") or []) if c]
        if "jk-cert" not in cls:
            cls.append("jk-cert")
            cert["class"] = cls
        if cert.select_one(":scope > .jk-cap") is None:
            cap = soup.new_tag("div")
            cap["class"] = ["jk-cap"]
            b = soup.new_tag("b")
            b.string = "确定性清单"
            sub = soup.new_tag("span")
            sub.string = "可复算 · 流派释义 · 信号冲突 —— 三类逐条列明，不强行调和"
            cap.append(b)
            cap.append(sub)
            cert.insert(0, cap)
        for it in cert.select(".ac-h > i"):
            if it.find() is not None:
                continue
            t = txt(it)
            m = re.match(r"^([^（]+)(（[^）]*）)$", t)
            if not m:
                continue
            it.clear()
            tt = soup.new_tag("span")
            tt["class"] = ["jk-cert-tt"]
            tt.string = m.group(1).strip()
            sub = soup.new_tag("small")
            sub["class"] = ["jk-cert-sub"]
            sub.string = m.group(2)
            it.append(tt)
            it.append(sub)


# ===== R6_DESIGN_PATCH_20261217：第六轮设计整改（金口诀四维交叉验证：九宫核验板） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第六轮：四维交叉验证（jk-cross）——「九宫核验板」牌谱式信息图 =====
   对齐金标 zw-luopan 的九宫牌面气质：一块整框牌谱，左立「题签」牌位（朱印「核」+
   竖排两行衬线题 + 九项计数 + 三径图例），右侧 3×3 九宫格各置一核验牌：
   状态色实心方印序号 + 11.6pt 衬线题 + 判词方点 + 6.8pt 小注 + 三条狐橙径线托字
   （实线主路径 / 虚线交叉验证 / 点线原文校验）；05 用爻居中格作暖纸狐框焦点；
   全板共享 .5pt 发丝网格，纸白为底，状态色仅落方印与判词。窄屏改单列（题签居首）。 */
body .jk-cross.jk-panel{
  display:flex!important;flex-direction:column!important;gap:0!important;
  margin:3.6mm 0 6mm!important;padding:0!important;background:var(--paper)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .jk-cross.jk-panel>.jk-cap{
  margin:0!important;padding:3.4mm 5.4mm 2.8mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line)!important}
body .jk-cross .jk-xc-grid{
  display:grid!important;grid-template-columns:44mm repeat(3,minmax(0,1fr))!important;
  gap:.5pt!important;padding:0!important;background:var(--line2)!important}
/* —— 左题签（跨三行） —— */
body .jk-cross .jk-xc-hero{
  grid-column:1!important;grid-row:1 / span 3!important;display:flex!important;flex-direction:column!important;
  align-items:center!important;justify-content:space-between!important;gap:4.6mm!important;
  min-width:0!important;padding:6.4mm 4.4mm 5.6mm!important;background:#FCFBF8!important}
body .jk-cross .jk-xc-hero-top{
  display:flex!important;flex-direction:column!important;align-items:center!important;text-align:center!important}
body .jk-cross .jk-xc-seal{
  display:inline-grid!important;place-items:center!important;width:10mm!important;height:10mm!important;
  background:var(--cinnabar)!important;color:#fff!important;font-family:var(--serif)!important;
  font-size:15pt!important;font-weight:800!important;line-height:1!important;
  transform:rotate(-2.4deg)!important;outline:.5pt solid var(--cinnabar)!important;outline-offset:1.2mm!important}
body .jk-cross .jk-xc-hero-t{
  margin-top:3mm!important;text-align:center!important;font-family:var(--serif)!important;
  font-size:13.8pt!important;font-weight:800!important;letter-spacing:.2em!important;
  line-height:1.58!important;color:var(--ink)!important}
body .jk-cross .jk-xc-hero-t span{display:block!important}
body .jk-cross .jk-xc-hero-sub{
  display:block!important;margin-top:1.8mm!important;text-align:center!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
  letter-spacing:.1em!important;line-height:1.75!important;color:var(--faint)!important}
body .jk-cross .jk-xc-tally{
  display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:2mm!important;
  width:100%!important;padding:3mm 0!important;border-top:.5pt solid var(--line)!important;
  border-bottom:.5pt solid var(--line)!important}
body .jk-cross .jk-xc-tally>span{
  display:flex!important;align-items:baseline!important;gap:1.6mm!important;
  font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
  letter-spacing:.04em!important;line-height:1.3!important;color:var(--ink2)!important;white-space:nowrap!important}
body .jk-cross .jk-xc-tally>span::before{
  content:"";flex:0 0 auto;width:1.7mm;height:1.7mm;background:var(--jade-deep)!important;align-self:center!important}
body .jk-cross .jk-xc-tally>span b{
  font-family:var(--num)!important;font-size:13.4pt!important;font-weight:700!important;
  line-height:1!important;color:var(--ink)!important;min-width:5.6mm!important;text-align:right!important;
  margin-right:1mm!important}
body .jk-cross .jk-xc-tally>span.t-total::before{background:var(--ink)!important}
body .jk-cross .jk-xc-tally>span.t-warn::before{background:var(--cinnabar)!important}
body .jk-cross .jk-xc-tally>span.t-unknown::before{background:var(--ochre)!important}
body .jk-cross .jk-xc-keys{
  width:100%!important;display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:2.4mm!important}
body .jk-cross .jk-xc-hero-k{
  font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;
  letter-spacing:.18em!important;line-height:1.4!important;color:var(--faint)!important;margin-bottom:.2mm!important}
body .jk-cross .jk-xc-key{
  display:flex!important;align-items:center!important;gap:2.6mm!important;
  font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;
  letter-spacing:.12em!important;line-height:1!important;color:var(--ink2)!important;white-space:nowrap!important}
body .jk-cross .jk-xc-keyline{
  position:relative!important;display:inline-block!important;width:15mm!important;height:0!important;
  border-bottom:.8pt solid var(--fox)!important}
body .jk-cross .jk-xc-keyline::before{
  content:"";position:absolute;left:0;top:-1.05mm;width:2mm;height:2mm;
  background:var(--fox);border-radius:50%}
body .jk-cross .jk-xc-key.k2 .jk-xc-keyline{border-bottom-style:dashed!important}
body .jk-cross .jk-xc-key.k2 .jk-xc-keyline::before{
  background:transparent;border:.8pt solid var(--fox);border-radius:0;transform:rotate(45deg)}
body .jk-cross .jk-xc-key.k3 .jk-xc-keyline{border-bottom-style:dotted!important}
body .jk-cross .jk-xc-key.k3 .jk-xc-keyline::before{
  background:transparent;border:.8pt solid var(--fox);border-radius:50%}
/* —— 九宫核验牌 —— */
body .jk-cross .jk-xc-grid>article.jk-xc,
body .jk-cross .jk-xc-grid>article.jk-xc.jk-fill{
  position:relative!important;display:block!important;grid-column:auto!important;grid-row:auto!important;
  min-width:0!important;padding:4.2mm 4.2mm 4.4mm!important;background:var(--paper)!important;
  border:0!important;box-shadow:none!important}
body .jk-cross .jk-xc-grid>article.jk-xc:nth-of-type(5){
  background:#FCFBF8!important;box-shadow:inset 0 0 0 1pt var(--fox)!important}
body .jk-cross .jk-xc-h{
  display:block!important;margin:0 0 2.6mm!important;padding:0 0 2mm!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important;min-width:0!important}
body .jk-cross .jk-xc-no{
  position:static!important;display:inline-grid!important;place-items:center!important;
  width:6.8mm!important;height:6.8mm!important;margin:0 2mm 0 0!important;vertical-align:middle!important;
  background:var(--jade-deep)!important;color:#fff!important;font-family:var(--num)!important;
  font-size:6.6pt!important;font-weight:700!important;letter-spacing:.01em!important;line-height:1!important;
  transform:rotate(-1.4deg)!important;box-shadow:none!important}
body .jk-cross .jk-xc-grid>article.jk-xc.jk-xc-warn .jk-xc-no{background:var(--cinnabar)!important}
body .jk-cross .jk-xc-grid>article.jk-xc.jk-xc-unknown .jk-xc-no{background:var(--ochre)!important}
body .jk-cross .jk-xc-grid>article.jk-xc:nth-of-type(5) .jk-xc-no{
  width:7.4mm!important;height:7.4mm!important;font-size:7pt!important}
body .jk-cross .jk-xc-h b{
  display:inline!important;vertical-align:middle!important;margin:0 1.6mm 0 0!important;
  font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:800!important;
  letter-spacing:.04em!important;line-height:1.4!important;color:var(--ink)!important}
body .jk-cross .jk-xc-grid>article.jk-xc .jk-xc-verdict{
  display:inline-flex!important;align-items:center!important;vertical-align:middle!important;gap:1.2mm!important;
  padding:0!important;border:0!important;background:none!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:800!important;
  letter-spacing:.1em!important;line-height:1.4!important;white-space:nowrap!important}
body .jk-cross .jk-xc-grid>article.jk-xc .jk-xc-verdict::before{
  content:"";flex:0 0 auto;width:1.5mm;height:1.5mm;background:currentColor!important}
body .jk-cross .jk-xc-grid>article.jk-xc.jk-xc-ok .jk-xc-verdict{
  color:var(--jade-deep)!important;background:none!important;border:0!important}
body .jk-cross .jk-xc-grid>article.jk-xc.jk-xc-warn .jk-xc-verdict{
  color:var(--cinnabar)!important;background:none!important;border:0!important}
body .jk-cross .jk-xc-grid>article.jk-xc.jk-xc-unknown .jk-xc-verdict{
  color:var(--ochre)!important;background:none!important;border:0!important}
body .jk-cross .jk-xc-note{
  display:block!important;margin:1.2mm 0 0!important;max-width:none!important;
  font-family:var(--serif)!important;font-size:6.6pt!important;font-weight:500!important;
  line-height:1.55!important;letter-spacing:.01em!important;color:var(--muted)!important;text-align:left!important}
body .jk-cross .jk-xc-lanes{
  display:flex!important;flex-direction:column!important;gap:0!important;min-width:0!important}
body .jk-cross .jk-xc-grid>article.jk-xc.jk-fill .jk-xc-lanes{
  display:flex!important;flex-direction:column!important;grid-template-columns:none!important;gap:0!important}
body .jk-cross .jk-xc-lane{
  position:relative!important;display:block!important;min-width:0!important;
  margin:0 0 1.9mm!important;padding:0 0 1.35mm 5.6mm!important;border:0!important;
  font-family:var(--serif)!important;font-size:8pt!important;line-height:1.55!important;color:var(--ink)!important}
body .jk-cross .jk-xc-lane:last-child{margin-bottom:0!important}
body .jk-cross .jk-xc-lane i{display:none!important}
body .jk-cross .jk-xc-lane span{
  display:block!important;overflow-wrap:anywhere!important;font-family:var(--serif)!important;
  font-size:8pt!important;font-weight:500!important;line-height:1.55!important;color:var(--ink)!important}
body .jk-cross .jk-xc-lane:nth-child(1){border-bottom:.8pt solid var(--fox)!important}
body .jk-cross .jk-xc-lane:nth-child(2){border-bottom:.8pt dashed var(--fox)!important}
body .jk-cross .jk-xc-lane:nth-child(3){border-bottom:.8pt dotted var(--fox)!important}
body .jk-cross .jk-xc-grid>article.jk-xc.jk-fill .jk-xc-lane{
  border-right:0!important;padding-right:0!important}
body .jk-cross .jk-xc-lane::before{
  content:"";position:absolute!important;left:.2mm!important;top:1.15mm!important;
  width:1.8mm!important;height:1.8mm!important;box-sizing:border-box!important}
body .jk-cross .jk-xc-lane:nth-child(1)::before{background:var(--fox)!important;border-radius:50%!important}
body .jk-cross .jk-xc-lane:nth-child(2)::before{
  background:transparent!important;border:.8pt solid var(--fox)!important;transform:rotate(45deg)!important}
body .jk-cross .jk-xc-lane:nth-child(3)::before{
  background:transparent!important;border:.8pt solid var(--fox)!important;border-radius:50%!important}
@media (max-width:860px){
  body .jk-cross .jk-xc-grid{grid-template-columns:1fr!important;gap:.5pt!important}
  body .jk-cross .jk-xc-hero{
    grid-column:1!important;grid-row:auto!important;gap:3.6mm!important;
    justify-content:flex-start!important;padding:5.4mm 4.6mm 5mm!important}
  body .jk-cross .jk-xc-tally{
    flex-direction:row!important;flex-wrap:wrap!important;align-items:center!important;gap:2mm 4mm!important;
    padding:2.4mm 0!important}
  body .jk-cross .jk-xc-tally>span b{min-width:0!important;margin-right:.4mm!important}
  body .jk-cross .jk-xc-keys{flex-direction:row!important;flex-wrap:wrap!important;align-items:center!important;gap:2mm 4mm!important}
  body .jk-cross .jk-xc-hero-k{flex:1 1 100%!important;margin-bottom:0!important}
  body .jk-cross .jk-xc-keyline{width:12mm!important}
  body .jk-cross .jk-xc-grid>article.jk-xc,
  body .jk-cross .jk-xc-grid>article.jk-xc.jk-fill{padding:4mm 4.2mm 4.2mm!important}
  body .jk-cross .jk-xc-h b{font-size:11.6pt!important}
  body .jk-cross .jk-xc-lane,body .jk-cross .jk-xc-lane span{font-size:8.5pt!important}
}
"""


def _r6_polish(soup):
    """四维交叉验证：注入左侧题签牌位（核印 + 三径核验谱 + 九项计数 + 三径图例），九牌自动铺满 3×3。"""
    for grid in soup.select(".jk-cross .jk-xc-grid"):
        for old in grid.select(":scope > .jk-xc-legend, :scope > .jk-xc-colhead"):
            old.decompose()
        if grid.select_one(":scope > .jk-xc-hero") is not None:
            continue
        items = grid.select(":scope > .jk-xc")
        n_ok = sum(1 for a in items if "jk-xc-ok" in (a.get("class") or []))
        n_warn = sum(1 for a in items if "jk-xc-warn" in (a.get("class") or []))
        n_unknown = sum(1 for a in items if "jk-xc-unknown" in (a.get("class") or []))
        hero = soup.new_tag("div")
        hero["class"] = ["jk-xc-hero"]
        top = soup.new_tag("div")
        top["class"] = ["jk-xc-hero-top"]
        seal = soup.new_tag("span")
        seal["class"] = ["jk-xc-seal"]
        seal.string = "核"
        title = soup.new_tag("div")
        title["class"] = ["jk-xc-hero-t"]
        for part in ("三径", "核验谱"):
            sp = soup.new_tag("span")
            sp.string = part
            title.append(sp)
        sub = soup.new_tag("span")
        sub["class"] = ["jk-xc-hero-sub"]
        sub.string = "主路径 · 交叉验证 · 原文校验"
        top.append(seal)
        top.append(title)
        top.append(sub)
        tally = soup.new_tag("div")
        tally["class"] = ["jk-xc-tally"]
        def _stat(cls, num, text):
            sp = soup.new_tag("span")
            sp["class"] = [cls]
            b = soup.new_tag("b")
            b.string = str(num)
            sp.append(b)
            sp.append(text)
            return sp
        tally.append(_stat("t-total", len(items), "项核验"))
        tally.append(_stat("t-ok", n_ok, "确定·一致"))
        tally.append(_stat("t-warn", n_warn, "冲突·分歧"))
        tally.append(_stat("t-unknown", n_unknown, "不确定"))
        keys = soup.new_tag("div")
        keys["class"] = ["jk-xc-keys"]
        hk = soup.new_tag("span")
        hk["class"] = ["jk-xc-hero-k"]
        hk.string = "取径图例"
        keys.append(hk)
        for idx, label in enumerate(("主路径", "交叉验证", "原文校验"), start=1):
            k = soup.new_tag("span")
            k["class"] = ["jk-xc-key", "k%d" % idx]
            line = soup.new_tag("span")
            line["class"] = ["jk-xc-keyline"]
            name = soup.new_tag("span")
            name["class"] = ["jk-xc-keyname"]
            name.string = label
            k.append(line)
            k.append(name)
            keys.append(k)
        hero.append(top)
        hero.append(tally)
        hero.append(keys)
        first = grid.find(True)
        if first is not None:
            first.insert_before(hero)
        else:
            grid.append(hero)


# ==== 金口诀专属：空马（jk-kongma）—— 并入 1.2 四位全量表（四位事实层） ====
from ._common import cards_of, esc, insert_after_impact, pick_card, soup_of

CSS_JK_KONGMA = r"""
/* ===== 金口诀：空马（jk-kongma）—— 纸本双印 + 四位空马章，并入 1.2 四位全量表内 ===== */
body .jk-kongma{margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .jk-kongma .jk-km-cap{display:block!important;padding:3.2mm 4.4mm 2.8mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .jk-kongma .jk-km-cap b{display:flex!important;align-items:center!important;gap:2mm!important;font-family:var(--serif)!important;font-size:11.2pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.3!important}
body .jk-kongma .jk-km-cap b::before{content:"空"!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:6.4mm!important;height:6.4mm!important;background:var(--cinnabar)!important;color:#fff!important;font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;line-height:1!important;letter-spacing:0!important}
body .jk-kongma .jk-km-cap span{display:block!important;margin:1.4mm 0 0 8.4mm!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:600!important;letter-spacing:.08em!important;color:var(--faint)!important;line-height:1.5!important;text-align:left!important}
body .jk-kongma .jk-km-body{display:grid!important;grid-template-columns:58mm minmax(0,1fr)!important;align-items:stretch!important}
body .jk-kongma .jk-km-seals{display:flex!important;flex-direction:column!important;gap:1px!important;background:var(--line)!important;border-right:.5pt solid var(--line)!important}
body .jk-kongma .jk-km-seal{display:grid!important;grid-template-columns:16mm minmax(0,1fr)!important;align-items:center!important;gap:2mm!important;padding:3mm 4mm!important;background:#FCFBF8!important;text-align:left!important}
body .jk-kongma .jk-km-seal span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body .jk-kongma .jk-km-seal b{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;line-height:1.15!important;letter-spacing:.04em!important}
body .jk-kongma .jk-km-seal em{grid-column:2!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.4!important;margin-top:-.6mm!important}
body .jk-kongma .jk-km-seal.kong b{color:var(--cinnabar)!important}
body .jk-kongma .jk-km-seal.ma b{color:var(--jade-deep)!important}
body .jk-kongma .jk-km-four{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .jk-kongma .jk-km-pos{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:2mm!important;min-width:0!important;padding:3.6mm 1.6mm!important;background:#fff!important;text-align:center!important}
body .jk-kongma .jk-km-pos.hit{background:#FDF8F3!important}
body .jk-kongma .jk-km-pos.hit::before{content:""!important;position:absolute!important;left:0!important;right:0!important;top:0!important;height:1.6pt!important;background:var(--fox-deep)!important}
body .jk-kongma .jk-km-pos span{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;line-height:1.3!important;color:var(--ink)!important;letter-spacing:.04em!important}
body .jk-kongma .jk-km-pos em{font-style:normal!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;line-height:1!important;width:5.4mm!important;height:5.4mm!important;border:.5pt solid var(--line2)!important}
body .jk-kongma .jk-km-pos em.kong{color:#fff!important;background:var(--cinnabar)!important;border-color:var(--cinnabar)!important}
body .jk-kongma .jk-km-pos em.ma{color:#fff!important;background:var(--jade-deep)!important;border-color:var(--jade-deep)!important}
body .jk-kongma .jk-km-pos em.off{color:var(--faint)!important;border-color:var(--line)!important;background:transparent!important}
body .jk-four .jk-kongma{margin:0!important;border-left:0!important;border-right:0!important;border-bottom:0!important;border-top:.5pt solid var(--line2)!important}
@media (max-width:760px){
 body .jk-kongma .jk-km-body{grid-template-columns:1fr!important}
 body .jk-kongma .jk-km-seals{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
}
"""

_JK_POS = ("人元", "贵神", "将神", "地分")


def _jkj_kongma(soup):
    """解析 F 表「旬空/驿马/四位空马」卡 → 纸本双印 + 四位空马章，并入 1.2 四位全量表。"""
    if soup.select_one(".jk-kongma"):
        return
    cards = cards_of(soup)
    if not cards:
        return
    xk = pick_card(cards, "旬空")
    ym = pick_card(cards, "驿马")
    sm = pick_card(cards, "四位空马")
    if not any((xk, ym, sm)):
        return
    marks = {}
    if sm is not None:
        for raw in re.split(r"[；;]", sm["val"] or ""):
            raw = raw.strip()
            if not raw:
                continue
            m = re.match(r"^(.+?)[:：](.*)$", raw)
            if not m:
                continue
            pos, mk = m.group(1).strip(), m.group(2).strip()
            marks.setdefault(pos, {"kong": False, "ma": False})
            if "空" in mk:
                marks[pos]["kong"] = True
            if "马" in mk:
                marks[pos]["ma"] = True
    seals = []
    if xk is not None:
        seals.append('<div class="jk-km-seal kong"><span>旬空</span>'
                     f'<b>{esc(xk["val"])}</b><em>日旬空亡</em></div>')
    if ym is not None:
        seals.append('<div class="jk-km-seal ma"><span>驿马</span>'
                     f'<b>{esc(ym["val"])}</b><em>日支三合马</em></div>')
    pos_order = list(_JK_POS) + [k for k in marks if k not in _JK_POS]
    four = []
    for pos in pos_order:
        it = marks.get(pos) or {}
        badges = []
        if it.get("kong"):
            badges.append('<em class="kong">空</em>')
        if it.get("ma"):
            badges.append('<em class="ma">马</em>')
        badge_html = "".join(badges) if badges else '<em class="off">—</em>'
        cls = "jk-km-pos" + (" hit" if badges else "")
        four.append(f'<article class="{cls}"><span>{esc(pos)}</span>{badge_html}</article>')
    body = ""
    if seals:
        body += f'<div class="jk-km-seals">{"".join(seals)}</div>'
    if marks or sm is not None:
        body += f'<div class="jk-km-four">{"".join(four)}</div>'
    sub = "日旬空亡 · 日支驿马 · 四位逐位标空 / 马"
    node = soup_of(
        '<div class="jk-kongma"><div class="jk-km-cap"><b>空马 · 旬空与驿马</b>'
        f'<span>{esc(sub)}</span></div>'
        f'<div class="jk-km-body">{body}</div></div>')
    if node is None:
        return
    anchor = soup.select_one(".jk-four") or soup.select_one(".jk-tally")
    if anchor is not None:
        anchor.append(node)
    else:
        insert_after_impact(soup, node)


CSS_V2 = CSS_V2 + "\n" + CSS_JK_KONGMA


# ===== R7_DESIGN_PATCH_20261218：金口诀 1.2 四位式盘 / 空马 / 计数 / 1.6 旺相 / 1.7 四查 纸本重排 =====
CSS_JK_R7 = r"""
/* —— 1.2 四位全量表：四位并列式盘 + 通栏空马（无空格） —— */
body .jk-four.jk-panel{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;padding:0!important;background:var(--line)!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .jk-four.jk-panel>.jk-cap{grid-column:1/-1!important;margin:0!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .jk-four.jk-panel>.jk-row{position:relative!important;display:flex!important;flex-direction:column!important;align-items:stretch!important;justify-content:flex-start!important;gap:1.5mm!important;min-width:0!important;padding:3.2mm 3.4mm 3.4mm!important;background:#fff!important;border:0!important;box-shadow:none!important}
body .jk-four.jk-panel>.jk-row.yong{background:linear-gradient(180deg,#FEF8F2 0,#fff 72%)!important;box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .jk-four.jk-panel>.jk-row.yong::after{content:"用爻"!important;position:absolute!important;top:2mm!important;right:3mm!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.12em!important;line-height:1.2!important;color:#fff!important;background:var(--fox-deep)!important;padding:.35mm 1.1mm!important}
body .jk-four.jk-panel>.jk-row .jk-row-name{display:flex!important;flex-direction:row!important;align-items:baseline!important;gap:1.6mm!important;padding:0 9mm 1.4mm 0!important;border-bottom:.5pt solid var(--line)!important}
body .jk-four.jk-panel>.jk-row .jk-row-no{font-family:var(--num)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;line-height:1.2!important}
body .jk-four.jk-panel>.jk-row .jk-row-name b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.3!important}
body .jk-four.jk-panel>.jk-row .jk-row-char{display:flex!important;align-items:center!important;justify-content:center!important;min-height:18mm!important;margin:0!important;padding:1.6mm 1.4mm!important;font-family:var(--serif)!important;font-size:19pt!important;font-weight:800!important;line-height:1.05!important;letter-spacing:.02em!important;color:var(--jk-el-c,var(--ink))!important;background:#FAF7F1!important;border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line2)!important;box-shadow:inset 2.2pt 0 0 var(--jk-el-c,var(--line2))!important}
body .jk-four.jk-panel>.jk-row .jk-row-char.jk-longchar{font-size:15.8pt!important;letter-spacing:0!important}
body .jk-four.jk-panel>.jk-row .jk-row-tags{display:flex!important;flex-wrap:wrap!important;gap:.8mm 1mm!important}
body .jk-four.jk-panel>.jk-row .jk-row-tags span{font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;letter-spacing:.02em!important;line-height:1.55!important;color:var(--muted)!important;background:#FCFBF8!important;border:.5pt solid var(--line)!important;padding:.1mm 1.1mm!important;white-space:nowrap!important}
body .jk-four.jk-panel>.jk-row .jk-row-tags span.role{color:var(--fox-deep)!important;border-color:var(--fox-deep)!important;background:var(--fox-wash)!important}
body .jk-four.jk-panel>.jk-row .jk-row-why{margin-top:auto!important;padding-top:1.6mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .jk-four.jk-panel>.jk-row .jk-row-why i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--faint)!important;margin:0 0 .5mm!important}
body .jk-four.jk-panel>.jk-kongma{grid-column:1/-1!important;margin:0!important;border:0!important;border-top:.5pt solid var(--line)!important;border-radius:0!important;background:#FCFBF8!important}
body .jk-four .jk-row[data-wx="木"],body .jk-wx .jk-wxc[data-wx="木"]{--jk-el-c:var(--wx-mu-c)}
body .jk-four .jk-row[data-wx="火"],body .jk-wx .jk-wxc[data-wx="火"]{--jk-el-c:var(--wx-huo-c)}
body .jk-four .jk-row[data-wx="土"],body .jk-wx .jk-wxc[data-wx="土"]{--jk-el-c:var(--wx-tu-c)}
body .jk-four .jk-row[data-wx="金"],body .jk-wx .jk-wxc[data-wx="金"]{--jk-el-c:var(--wx-jin-c)}
body .jk-four .jk-row[data-wx="水"],body .jk-wx .jk-wxc[data-wx="水"]{--jk-el-c:var(--wx-shui-c)}

/* —— 空马：通栏题签 + 双印 + 四位空马章（与四位式盘同一纸面） —— */
body .jk-kongma .jk-km-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .jk-kongma .jk-km-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .jk-kongma .jk-km-cap b::before{content:"空"!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:5.2mm!important;height:5.2mm!important;background:var(--cinnabar)!important;color:#fff!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:700!important;line-height:1!important;letter-spacing:0!important}
body .jk-kongma .jk-km-cap span{display:inline!important;margin:0!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}
body .jk-kongma .jk-km-body{display:grid!important;grid-template-columns:64mm minmax(0,1fr)!important;align-items:stretch!important}
body .jk-kongma .jk-km-seals{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important;border-right:.5pt solid var(--line)!important}
body .jk-kongma .jk-km-seal{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1mm!important;padding:2.8mm 1.4mm!important;background:#FCFBF8!important;text-align:center!important}
body .jk-kongma .jk-km-seal span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.3!important}
body .jk-kongma .jk-km-seal b{font-family:var(--serif)!important;font-size:17pt!important;font-weight:800!important;line-height:1.1!important;letter-spacing:.04em!important}
body .jk-kongma .jk-km-seal em{grid-column:auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.5pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.3!important;margin:0!important}
body .jk-kongma .jk-km-four{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .jk-kongma .jk-km-pos{gap:1.4mm!important;padding:2.8mm 1.4mm!important}
body .jk-kongma .jk-km-pos span{font-size:9.4pt!important}
body .jk-kongma .jk-km-pos em{width:4.8mm!important;height:4.8mm!important;font-size:7.4pt!important}

/* —— 1.2 五行阴阳计数：双栏账册（题签 + 左签右值 + 纸底注） —— */
body .jk-tally.jk-panel{display:flex!important;flex-direction:column!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .jk-tally.jk-panel>.jk-cap{margin:0!important;background:#FCFBF8!important}
body .jk-tally-grid{gap:1px!important;background:var(--line)!important}
body .jk-tally-item{grid-template-columns:22mm minmax(0,1fr)!important;gap:0 3mm!important;align-items:baseline!important;padding:3.2mm 4mm!important;background:#fff!important}
body .jk-tally-k{display:flex!important;align-items:center!important;gap:1.4mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--ink)!important}
body .jk-tally-k::before{content:""!important;width:1.4mm!important;height:1.4mm!important;background:var(--fox)!important}
body .jk-tally-v{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;line-height:1.75!important;color:var(--ink2)!important}
body .jk-tally-note{padding:3mm 4mm 3.2mm!important;background:#FCFBF8!important;font-size:8.4pt!important;line-height:1.78!important}

/* —— 1.6 旺相休囚：五行五栏通栏谱（弹性铺满，无空格；状态色顶线 + 方章 + 在位签） —— */
body .jk-wx.jk-panel{display:flex!important;flex-wrap:wrap!important;gap:1px!important;padding:0!important;background:var(--line)!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .jk-wx.jk-panel>.jk-cap{flex:0 0 100%!important;margin:0!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .jk-wx.jk-panel>.jk-wxc{position:relative!important;flex:1 1 0!important;min-width:0!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:flex-start!important;gap:0!important;padding:3.8mm 2.4mm 3.4mm!important;background:#fff!important;border:0!important;opacity:1!important;text-align:center!important}
body .jk-wx.jk-panel>.jk-wxc::before{content:""!important;position:absolute!important;left:0!important;right:0!important;top:0!important;height:1.8pt!important;background:var(--jk-st-c,var(--line2))!important}
body .jk-wx.jk-panel>.jk-wxc.absent{background:#FBF9F4!important}
body .jk-wx .jk-wxc header{display:flex!important;align-items:center!important;justify-content:center!important;gap:2mm!important;padding-bottom:1.8mm!important;margin-bottom:1.8mm!important;border-bottom:.5pt solid var(--line)!important;width:100%!important}
body .jk-wx .jk-wxc header b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:800!important;line-height:1.05!important;color:var(--jk-el-c,var(--ink))!important}
body .jk-wx .jk-wxc-st{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:9mm!important;height:9mm!important;font-style:normal!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;line-height:1!important;color:var(--jk-st-c,var(--muted))!important;background:#fff!important;border:.6pt solid var(--jk-st-c,var(--line2))!important}
body .jk-wx .jk-wxc-state{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;margin:0 0 1.8mm!important;padding:.3mm 1.5mm!important;font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:800!important;letter-spacing:.14em!important;line-height:1.4!important;color:var(--muted)!important;background:#FCFBF8!important;border:.5pt solid var(--line)!important}
body .jk-wx .jk-wxc:not(.absent) .jk-wxc-state{color:var(--jk-st-c,var(--ink))!important;border-color:var(--jk-st-c,var(--line2))!important;background:#fff!important}
body .jk-wx .jk-wxc-state::before{content:""!important;width:1.2mm!important;height:1.2mm!important;background:var(--jk-st-c,var(--line2))!important}
body .jk-wx .jk-wxc p{width:100%!important;margin:0!important;padding-top:1.8mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important;text-align:left!important}
body .jk-wx .jk-wxc.absent p{color:var(--muted)!important}
body .jk-wx .jk-wxc p b{color:var(--ink)!important}
body .jk-wx .jk-wxc[data-st="wang"]{--jk-st-c:var(--jade-deep)}
body .jk-wx .jk-wxc[data-st="xiang"]{--jk-st-c:var(--fox-deep)}
body .jk-wx .jk-wxc[data-st="si"]{--jk-st-c:var(--cinnabar)}
body .jk-wx .jk-wxc[data-st="qiu"]{--jk-st-c:var(--ochre)}
body .jk-wx .jk-wxc[data-st="xiu"]{--jk-st-c:var(--muted)}

/* —— 1.7 空亡三合六合聚管：四查账册（2×2 细线 + 左题签轨 + 序号 + 语义色顶线） —— */
body .jk-void.jk-panel{display:flex!important;flex-direction:column!important;padding:0!important;background:#fff!important;overflow:hidden!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .jk-void.jk-panel>.jk-cap{margin:0!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .jk-void-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important;flex:1 1 auto!important;counter-reset:jkvoid!important}
body .jk-void-item{position:relative!important;display:grid!important;grid-template-columns:21mm minmax(0,1fr)!important;gap:0 3.4mm!important;align-items:stretch!important;min-width:0!important;padding:3.6mm 4mm 3.8mm 3.8mm!important;background:#fff!important;counter-increment:jkvoid!important}
body .jk-void-item::before{content:""!important;position:absolute!important;left:0!important;right:0!important;top:0!important;height:1.6pt!important;background:var(--jk-void-c,var(--line2))!important}
body .jk-void-item.jk-v-kong{--jk-void-c:var(--cinnabar)}
body .jk-void-item.jk-v-he3{--jk-void-c:var(--jade-deep)}
body .jk-void-item.jk-v-he6{--jk-void-c:var(--fox-deep)}
body .jk-void-item.jk-v-ju{--jk-void-c:var(--ochre)}
body .jk-void-k{display:flex!important;flex-direction:column!important;align-items:flex-start!important;align-self:stretch!important;gap:1.2mm!important;padding:0 2.8mm 0 0!important;margin:0!important;border:0!important;border-right:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:11.2pt!important;font-weight:800!important;letter-spacing:.14em!important;line-height:1.35!important;color:var(--ink)!important}
body .jk-void-k::before{content:""!important;flex:0 0 auto!important;width:1.8mm!important;height:1.8mm!important;background:var(--jk-void-c,var(--fox))!important}
body .jk-void-k::after{content:counter(jkvoid,decimal-leading-zero)!important;margin-top:auto!important;font-family:var(--num)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.08em!important;line-height:1!important;color:var(--faint)!important}
body .jk-void-v{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .jk-void-v b{color:var(--ink)!important;font-weight:800!important}

@media screen and (max-width:760px){
 body .jk-four.jk-panel{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .jk-kongma .jk-km-body{grid-template-columns:1fr!important}
 body .jk-kongma .jk-km-seals{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .jk-wx.jk-panel>.jk-wxc{flex:1 1 30%!important}
 body .jk-void-grid{grid-template-columns:1fr!important}
 body .jk-tally-grid{grid-template-columns:1fr!important}
}
"""

CSS_V2 = CSS_V2 + "\n" + CSS_JK_R7

_JK_EL5 = ("木", "火", "土", "金", "水")
_JK_ST5 = {"旺": "wang", "相": "xiang", "死": "si", "囚": "qiu", "休": "xiu"}


def _r7_polish(soup):
    """R7：给四位式盘 / 旺相五栏 / 四查账册补语义色钩子，并清掉旧跨列类。"""
    for row in soup.select(".jk-four .jk-row"):
        ch = row.select_one(".jk-row-char")
        if ch is not None and len(txt(ch).strip()) >= 4:
            _add_cls(ch, "jk-longchar")
        if row.get("data-wx"):
            continue
        for t in row.select(".jk-row-tags span"):
            s = txt(t)
            if "五行" not in s:
                continue
            for el in _JK_EL5:
                if el in s:
                    row["data-wx"] = el
                    break
            if row.get("data-wx"):
                break
    for card in soup.select(".jk-wx .jk-wxc"):
        if not card.get("data-wx"):
            hb = card.select_one("header b")
            el = txt(hb).strip()[:1]
            if el in _JK_EL5:
                card["data-wx"] = el
        if not card.get("data-st"):
            st = txt(card.select_one(".jk-wxc-st")).strip()[:1]
            if st in _JK_ST5:
                card["data-st"] = _JK_ST5[st]
        cls = [c for c in (card.get("class") or []) if c != "jk-fill"]
        card["class"] = cls
    for item in soup.select(".jk-void .jk-void-item"):
        key = txt(item.select_one(".jk-void-k"))
        tone = None
        if "旬空" in key:
            tone = "jk-v-kong"
        elif "三合" in key:
            tone = "jk-v-he3"
        elif "六合" in key:
            tone = "jk-v-he6"
        elif "聚管" in key:
            tone = "jk-v-ju"
        if tone:
            cls = list(item.get("class") or [])
            if tone not in cls:
                cls.append(tone)
            item["class"] = cls
