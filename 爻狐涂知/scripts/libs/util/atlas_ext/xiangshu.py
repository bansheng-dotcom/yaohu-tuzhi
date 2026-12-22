# -*- coding: utf-8 -*-
"""相术 专属图鉴扩展（v2）。

统一题头 .xs-cap 与墨线框；重设计面相分区盘图（xs-pan）、读法图例三行
（xs-legend）、术语小抄（xs-terms）、结构化事实表（xs-facts）、观相次第
（xs-order）、三停纵览（xs-santing）、五行形相（xs-wuxing）、五官成器谱
（xs-organs）、十二宫（xs-palaces）、原文五步（xs-canon / xs-gloss）、
分歧两说与取谁（xs-sects / xs-pick）、多维五件套（xs-five）、七级评级
（xs-grade）、逐项打分（xs-scores）、提降档（xs-why）、六维白话（xs-six）、
四维交叉与确定性（xs-cross / xs-certs）、能断与断不了的时间（xs-times /
xs-cannot）、行动建议（xs-actions）、风险边界（xs-bound）、典籍未收录
（xs-miss）、趋吉避凶（xs-advice）；并清理 def-list / art-ledger / art-compare
/ st-list / zw-impact / zw-six / zw-cross / fs-scores / at-actions / div.tb 旧壳。
"""
import re
from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_foot,
                      V4_BASE_CSS, xv4_activate, xv4_mark, xv4_caps, xv4_points)


CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 18 相术：v2 专属图鉴（仅相术注入；统一题头 / 面相盘图 / 读法图例 / 术语小抄 / 事实表 / 观相次第 / 三停 / 五行 / 五官 / 十二宫 / 原文五步 / 分歧 / 五件套 / 评级评分 / 提降档 / 六维 / 交叉 / 确定性 / 应期 / 行动 / 边界 / 未收录 / 趋避） ===== */

/* —— 统一题头（.xs-cap） —— */
body .xs-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important;margin:0!important;grid-column:1/-1!important}
body .xs-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .xs-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .xs-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .xs-legend,body .xs-terms,body .xs-facts,body .xs-order,body .xs-santing,
body .xs-wuxing,body .xs-organs,body .xs-palaces,body .xs-canon,body .xs-sects,
body .xs-grade,body .xs-scores,body .xs-why,body .xs-six,body .xs-cross,
body .xs-certs,body .xs-times,body .xs-cannot,body .xs-actions,body .xs-miss,
body figure.pan-card.xs-pan{
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

body .xs-legend,body .xs-terms,body .xs-order,body .xs-santing,body .xs-wuxing,
body .xs-canon,body .xs-grade,body .xs-scores,body .xs-why,body .xs-cross,
body .xs-certs,body .xs-cannot,body .xs-actions,body .xs-miss{
 display:flex!important;flex-direction:column!important}

/* —— 1.1 面相分区盘图（figure.pan-card.xs-pan） —— */
body figure.pan-card.xs-pan .pan-cap.xs-cap{display:flex!important;align-items:baseline!important;
 justify-content:space-between!important;gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;
 margin:0!important;background:#FCFBF8!important;color:var(--ink)!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body figure.pan-card.xs-pan .pan-cap.xs-cap b{display:inline-flex!important;align-items:center!important;
 gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body figure.pan-card.xs-pan .pan-cap.xs-cap b::before{content:""!important;flex:0 0 auto!important;
 width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body figure.pan-card.xs-pan .pan-cap.xs-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}
body figure.xs-pan .st-col{display:flex!important;flex-direction:column!important;padding:0!important;gap:0!important}
body figure.xs-pan .st-band{display:grid!important;grid-template-columns:18mm minmax(0,1fr)!important;
 gap:0!important;padding:0!important;margin:0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body figure.xs-pan .st-band:nth-child(2){background:#FCFBF8!important}
body figure.xs-pan .st-tag{display:flex!important;align-items:center!important;justify-content:center!important;
 padding:2.6mm 0!important;border:0!important;border-right:.5pt solid var(--line)!important;
 background:var(--paper-deep)!important;font-family:var(--serif)!important;font-size:12pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important}
body figure.xs-pan .st-body{min-width:0!important;padding:2.2mm 4mm!important}
body figure.xs-pan .st-body b{display:block!important;margin-bottom:.8mm!important;
 font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ink)!important}
body figure.xs-pan .st-body ul{margin:0!important;padding:0!important;list-style:none!important}
body figure.xs-pan .st-body li{display:block!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body figure.xs-pan .pan-foot{display:grid!important;grid-template-columns:1fr 1fr!important;
 gap:0 6mm!important;margin:0!important;padding:1.4mm 4mm 2mm!important;
 background:#fff!important;border-top:1pt solid var(--ink)!important}
body figure.xs-pan .pan-foot span{display:block!important;padding:1.4mm 0!important;
 border:0!important;border-bottom:.5pt dotted var(--line2)!important;background:transparent!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--muted)!important}
body figure.xs-pan .pan-foot span:last-child{border-bottom:0!important}

/* —— 1.2 盘面影响总表（xs-impact） —— */
body .xs-impact{display:flex!important;flex-direction:column!important;margin:3mm 0 5.6mm!important;
 padding:0!important;background:#fff!important;border:.5pt solid var(--line2)!important;
 border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .xs-impact .xs-imp-spec{padding:2.4mm 4mm 2.2mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .xs-impact .xs-imp-top{display:flex!important;align-items:baseline!important;
 justify-content:space-between!important;gap:3mm!important;padding-bottom:1.4mm!important}
body .xs-impact .xs-imp-top b{font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:700!important;color:var(--ink)!important}
body .xs-impact .xs-imp-top span{font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--muted)!important}
body .xs-impact .xs-imp-bar{display:flex!important;height:2mm!important;background:var(--line)!important;border:0!important}
body .xs-impact .xs-imp-bar i{display:block!important;height:100%!important}
body .xs-impact .xs-imp-bar i.foxt{background:var(--fox-deep)!important}
body .xs-impact .xs-imp-bar i.jade{background:var(--jade-deep)!important}
body .xs-impact .xs-imp-bar i.blue{background:var(--blue)!important}
body .xs-impact .xs-imp-legend{display:flex!important;flex-wrap:wrap!important;gap:1mm 4mm!important;padding-top:1.2mm!important}
body .xs-impact .xs-imp-legend span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-size:6.4pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important}
body .xs-impact .xs-imp-legend span i{display:inline-block!important;width:2mm!important;height:2mm!important;background:var(--line2)!important}
body .xs-impact .xs-imp-legend span.foxt i{background:var(--fox-deep)!important}
body .xs-impact .xs-imp-legend span.jade i{background:var(--jade-deep)!important}
body .xs-impact .xs-imp-legend span.blue i{background:var(--blue)!important}
body .xs-impact .xs-imp-legend span b{font-family:var(--num)!important;color:var(--ink)!important}
body .xs-impact .xs-imp-group{margin:0!important;padding:0!important;border:0!important}
body .xs-impact .xs-imp-gh{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:1.6mm 4mm 1.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-impact .xs-imp-gh b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .xs-impact .xs-imp-gh span{font-size:6.4pt!important;color:var(--muted)!important}
body .xs-impact .xs-imp-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;border-bottom:.5pt solid var(--line)!important}
body .xs-impact .xs-imp-card{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.4mm 4mm 2.2mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .xs-impact .xs-imp-card.jade{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .xs-impact .xs-imp-card.blue{box-shadow:inset 2pt 0 0 var(--blue)!important}
body .xs-impact .xs-imp-card header{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:.9mm!important}
body .xs-impact .xs-imp-no{font-family:var(--num)!important;font-size:7.6pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .xs-impact .xs-imp-card.jade .xs-imp-no{color:var(--jade-deep)!important}
body .xs-impact .xs-imp-card.blue .xs-imp-no{color:var(--blue)!important}
body .xs-impact .xs-imp-tag{font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;
 padding:.05mm 1.4mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .xs-impact .xs-imp-card h5{margin:0!important;font-family:var(--serif)!important;
 font-size:10.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .xs-impact .xs-imp-val{display:block!important;padding-top:.8mm!important;font-family:var(--serif)!important;
 font-size:8.6pt!important;font-weight:600!important;line-height:1.62!important;color:var(--ink2)!important}
body .xs-impact .xs-imp-desc{margin:0!important;padding-top:1mm!important;
 border-top:.5pt dotted var(--line2)!important;font-size:7pt!important;line-height:1.64!important;color:var(--muted)!important}

/* —— 1.1 读法图例三行（xs-legend） —— */
body .xs-lg{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-lg:last-child{border-bottom:0!important}
body .xs-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .xs-lg-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .xs-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .xs-lg-v b{color:var(--ink)!important}

/* —— 术语小抄（xs-terms） —— */
body .xs-terms .at-gloss{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;padding:0!important;margin:0!important;border:0!important;background:var(--line)!important}
body .xs-terms .atg-item{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;
 gap:.8mm 3mm!important;padding:2.6mm 4mm!important;border:0!important;background:#fff!important;min-width:0!important}
body .xs-terms .atg-item b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-terms .atg-item p{margin:0!important;font-size:7.4pt!important;line-height:1.66!important;color:var(--muted)!important}
body .xs-terms .atg-item em{grid-column:1/-1!important;padding-top:.9mm!important;border-top:.5pt dotted var(--line2)!important;
 font-style:normal!important;font-size:6.6pt!important;line-height:1.56!important;color:var(--fox-deep)!important}

/* —— 〇、结构化事实表（xs-facts） —— */
body .xs-facts{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important}
body .xs-facts .xs-f{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.6mm 3mm 2.4mm!important;border:0!important;background:#fff!important}
body .xs-facts .xs-f header{display:flex!important;flex-direction:column!important;gap:.3mm!important;
 padding:0 0 1mm!important;border-bottom:.5pt solid var(--line)!important}
body .xs-facts .xs-f header b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-facts .xs-f header em{font-style:normal!important;font-size:6.2pt!important;line-height:1.5!important;color:var(--muted)!important}
body .xs-facts .xs-f-val{padding-top:1.2mm!important;font-family:var(--serif)!important;font-size:9pt!important;
 font-weight:600!important;line-height:1.62!important;color:var(--ink)!important}
body .xs-facts .xs-f.off{background:var(--paper-deep)!important}
body .xs-facts .xs-f.off .xs-f-val{color:var(--faint)!important;font-weight:400!important;
 font-family:var(--sans)!important;font-size:7.6pt!important}

/* —— 2.1 观相次第（xs-order） —— */
body .xs-order .art-quote{margin:0!important;padding:3mm 4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;border-left:2.4pt solid var(--fox-deep)!important;
 background:var(--paper-deep)!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 line-height:1.82!important;color:var(--ink)!important}
body .xs-order .source-p{margin:0!important;padding:2.6mm 4mm!important;border:0!important;
 background:#fff!important;font-size:8.2pt!important;line-height:1.75!important;color:var(--ink2)!important}

/* —— 2.2 三停纵览（xs-santing） —— */
body .xs-santing .xs-st{display:grid!important;grid-template-columns:18mm 44mm minmax(0,1fr)!important;
 gap:0 4.4mm!important;align-items:start!important;padding:2.8mm 4mm!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-santing .xs-st:last-child{border-bottom:0!important}
body .xs-santing .xs-st>b{font-family:var(--serif)!important;font-size:15pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.3!important}
body .xs-santing .xs-st.ji>b{color:var(--jade-deep)!important}
body .xs-santing .xs-st.off>b{color:var(--muted)!important}
body .xs-santing .xs-st-mid{display:flex!important;flex-direction:column!important;gap:.8mm!important}
body .xs-santing .xs-st-mid span{display:block!important;font-size:7.4pt!important;line-height:1.62!important;color:var(--ink2)!important}
body .xs-santing .xs-st-mid i{font-style:normal!important;font-size:5.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .xs-santing .xs-st-right{min-width:0!important}
body .xs-santing .xs-st-judge{margin:0!important;font-family:var(--serif)!important;font-size:9pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--ink)!important}
body .xs-santing .xs-st-judge b{color:var(--cinnabar)!important}
body .xs-santing .xs-ststamp{display:inline-block!important;margin-top:1mm!important;padding:.05mm 1.6mm!important;
 border:.5pt solid var(--fox-deep)!important;border-radius:0!important;font-style:normal!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.08em!important;
 color:var(--fox-deep)!important;background:#fff!important}
body .xs-santing .xs-st.off .xs-ststamp{border-color:var(--line2)!important;color:var(--faint)!important}
body .xs-santing .xs-st.ji .xs-ststamp{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}

/* —— 2.3 五行形相（xs-wuxing） —— */
body .xs-wuxing .source-p{margin:0!important;padding:3mm 4mm!important;border:0!important;
 background:#fff!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:500!important;line-height:1.85!important;color:var(--ink2)!important}
body .xs-wuxing .source-p b{color:var(--fox-deep)!important}

/* —— 2.4 五官成器谱（xs-organs） —— */
body .xs-organs{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important}
body .xs-organs .xs-org{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.4mm 2.8mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 2pt 0 var(--line2)!important}
body .xs-organs .xs-org.ji{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .xs-organs .xs-org.mid{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .xs-organs .xs-org.xiong{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .xs-organs .xs-org header{padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .xs-organs .xs-org header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-organs .xs-org-tags{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;padding:1.4mm 0!important}
body .xs-organs .xs-org-tags span{font-size:6.2pt!important;line-height:1.5!important;
 padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .xs-organs .xs-org-state{margin:.6mm 0 0!important;font-family:var(--serif)!important;
 font-size:9pt!important;font-weight:700!important;line-height:1.5!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .xs-organs .xs-org.ji .xs-org-state{color:var(--jade-deep)!important}
body .xs-organs .xs-org.mid .xs-org-state{color:var(--fox-deep)!important}
body .xs-organs .xs-org.xiong .xs-org-state{color:var(--cinnabar)!important}
body .xs-organs .xs-org p{margin:1.4mm 0 0!important;padding-top:1.2mm!important;
 border-top:.5pt dotted var(--line2)!important;font-size:6.9pt!important;line-height:1.62!important;color:var(--muted)!important}

/* —— 2.5 十二宫（xs-palaces） —— */
body .xs-palaces{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important}
body .xs-palaces .xs-pal{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 3.4mm 2.6mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .xs-palaces .xs-pal.off{background:var(--paper-deep)!important;box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .xs-palaces .xs-pal header{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
 padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .xs-palaces .xs-pal header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-palaces .xs-pal header em{margin-left:auto!important;font-style:normal!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .xs-palaces .xs-pal-judge{margin:1.4mm 0 1.2mm!important;font-family:var(--serif)!important;
 font-size:8.8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink)!important}
body .xs-palaces .xs-pal.off .xs-pal-judge{color:var(--faint)!important;font-weight:400!important;
 font-family:var(--sans)!important;font-size:7.4pt!important;line-height:1.6!important}
body .xs-palaces .xs-pal-why{margin:auto 0 0!important;padding-top:1.2mm!important;
 border-top:.5pt dotted var(--line2)!important;font-size:6.8pt!important;line-height:1.6!important;color:var(--muted)!important}

/* —— 3.x 原文五步（xs-canon + xs-gloss） —— */
body .xs-canon{position:relative!important}
body .xs-canon-no{position:absolute!important;right:4mm!important;top:2mm!important;
 font-family:var(--serif)!important;font-size:26pt!important;font-weight:700!important;
 line-height:1!important;color:var(--fox-wash)!important;pointer-events:none!important}
body .xs-canon .art-quote{margin:0!important;padding:3.2mm 4mm 3mm!important;border:0!important;
 border-left:2.4pt solid var(--fox-deep)!important;background:var(--paper-deep)!important;
 font-family:var(--serif)!important;font-size:9.2pt!important;line-height:1.82!important;color:var(--ink)!important}
body .xs-canon .grp-label{display:flex!important;align-items:center!important;gap:1.8mm!important;
 margin:0!important;padding:2mm 4mm 1.4mm!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--fox-deep)!important}
body .xs-canon .grp-label::before{content:""!important;flex:0 0 auto!important;width:4mm!important;height:1pt!important;background:var(--fox-deep)!important}
body .xs-gloss{display:flex!important;flex-direction:column!important;margin:0!important;
 border:0!important;border-top:.5pt solid var(--line)!important;background:#fff!important}
body .xs-gloss .gl-row{display:grid!important;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr)!important;
 gap:0 5mm!important;align-items:stretch!important;padding:2.4mm 4mm!important;
 border-bottom:.5pt dotted var(--line2)!important;background:#fff!important}
body .xs-gloss .gl-row:last-child{border-bottom:0!important}
body .xs-gloss .gl-q{margin:0!important;padding-right:3mm!important;border-right:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
 line-height:1.72!important;color:var(--ink)!important}
body .xs-gloss .gl-a{margin:0!important;font-size:8pt!important;line-height:1.78!important;color:var(--ink2)!important}
body .xs-gloss .gl-a b{color:var(--fox-deep)!important}
body .xs-canon .verdict-card{margin:0!important;border:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:0!important;box-shadow:none!important;background:var(--paper-deep)!important}

/* —— 4.x 分歧两说（xs-sects）与取谁（xs-pick） —— */
body .xs-sects{display:grid!important;grid-template-columns:1fr 1fr!important;gap:1px!important;background:var(--line)!important}
body .xs-sects .xs-pair{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 4mm 2.6mm!important;border:0!important;background:#fff!important}
body .xs-sects .xs-pair header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .xs-sects .xs-pair header b{font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .xs-sects .xs-pair-main{padding:1.6mm 0 1.2mm!important;font-family:var(--serif)!important;
 font-size:9.4pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink)!important}
body .xs-sects .xs-pair-why{margin:auto 0 0!important;padding-top:1.2mm!important;
 border-top:.5pt dotted var(--line2)!important;font-size:7.4pt!important;line-height:1.66!important;color:var(--muted)!important}
body .xs-sects .xs-pair-why i{font-style:normal!important;font-size:5.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body article.verdict-card.xs-pick{margin:0 0 5.6mm!important;border-left:2.4pt solid var(--fox-deep)!important}

/* —— 6.x 多维五件套（xs-five） —— */
body article.verdict-card.xs-five{margin:0 0 5.6mm!important;border-left:2.4pt solid var(--fox-deep)!important}
body article.verdict-card.xs-five .vc-body{padding-top:2mm!important}

/* —— 7. 七级评级（xs-grade / xs-scores / xs-why） —— */
body .xs-tiers{display:grid!important;grid-template-columns:repeat(7,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .xs-tier{display:flex!important;align-items:center!important;justify-content:center!important;
 padding:2.4mm 0!important;background:#fff!important;font-family:var(--serif)!important;
 font-size:9.6pt!important;font-weight:600!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .xs-tier.cur{background:var(--fox-deep)!important;color:#fff!important;font-weight:700!important}

body .xs-scores .xs-sc-row{padding:2.4mm 4mm 2.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-scores .xs-sc-row:last-child{border-bottom:0!important}
body .xs-scores .xs-sc-row.total{background:var(--paper-deep)!important;border-top:1pt solid var(--fox-deep)!important}
body .xs-scores .xs-sc-h{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1.2mm!important}
body .xs-scores .xs-sc-h b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-scores .xs-sc-num{margin-left:auto!important;font-family:var(--num)!important;font-size:11pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;white-space:nowrap!important}
body .xs-scores .xs-sc-row.total .xs-sc-num{color:var(--ink)!important}
body .xs-scores .xs-sc-num em{font-family:var(--sans)!important;color:var(--muted)!important}
body .xs-scores .xs-sc-track{height:1.4mm!important;margin-bottom:1.2mm!important;background:var(--line)!important}
body .xs-scores .xs-sc-track i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body .xs-scores .xs-sc-row.total .xs-sc-track i{background:var(--ink)!important}
body .xs-scores .xs-sc-note{margin:0!important;font-size:7.2pt!important;line-height:1.64!important;color:var(--muted)!important}
body .xs-scores .xs-sc-row.total .xs-sc-note{color:var(--ink2)!important;font-weight:600!important}

body .xs-why.up .xs-cap b::before{background:var(--cinnabar)!important}
body .xs-why.down .xs-cap b::before{background:var(--jade-deep)!important}
body .xs-why-row{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:baseline!important;padding:2.6mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-why-row:last-child{border-bottom:0!important}
body .xs-why-no{font-family:var(--num)!important;font-size:8.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.7!important}
body .xs-why-row.xiong .xs-why-no{color:var(--cinnabar)!important}
body .xs-why-main{min-width:0!important}
body .xs-why-k{display:block!important;font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .xs-why-v{padding-top:.8mm!important;font-size:7.8pt!important;line-height:1.7!important;color:var(--ink2)!important}

/* —— 7.4 六维白话（xs-six） —— */
body .xs-six{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .xs-six .xs-six-card{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;
 grid-template-areas:"no dim" "main main" "evi evi";gap:0 3mm!important;align-items:baseline!important;
 padding:2.8mm 4mm!important;border:0!important;background:#fff!important;min-width:0!important}
body .xs-six .xs-six-no{grid-area:no!important;font-family:var(--num)!important;font-size:8.4pt!important;
 font-weight:700!important;color:var(--fox-deep)!important}
body .xs-six .xs-six-dim{grid-area:dim!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;color:var(--ink)!important}
body .xs-six .xs-six-main{grid-area:main!important;margin:.6mm 0 0!important;font-family:var(--serif)!important;
 font-size:8.8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .xs-six .xs-six-evi{grid-area:evi!important;margin-top:.8mm!important;padding-top:.8mm!important;
 border-top:.5pt dotted var(--line2)!important;font-size:6.8pt!important;line-height:1.6!important;color:var(--muted)!important}

/* —— 确定性标注（xs-cross / xs-certs） —— */
body .xs-cross .xs-cr{padding:2.6mm 4mm!important;border-bottom:.5pt solid var(--line)!important;
 border-left:2mm solid var(--line2)!important;background:#fff!important}
body .xs-cross .xs-cr:last-child{border-bottom:0!important}
body .xs-cross .xs-cr.consensus{border-left-color:var(--jade-deep)!important}
body .xs-cross .xs-cr.warn{border-left-color:var(--fox-deep)!important;background:var(--fox-wash)!important}
body .xs-cross .xs-cr-h{display:flex!important;align-items:baseline!important;gap:2mm!important;
 flex-wrap:wrap!important;padding-bottom:1.2mm!important}
body .xs-cross .xs-cr-no{font-family:var(--num)!important;font-size:7.6pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .xs-cross .xs-cr-h b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-cross .xs-cr-v{margin-left:auto!important;padding:.1mm 1.6mm!important;
 border:.5pt solid var(--jade-deep)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--jade-deep)!important;background:#fff!important}
body .xs-cross .xs-cr.warn .xs-cr-v{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .xs-cross .xs-cr-note{font-size:6.8pt!important;color:var(--muted)!important}
body .xs-cross .xs-cr-lanes{display:grid!important;grid-template-columns:1fr 1fr!important;gap:2mm 5mm!important}
body .xs-cross .xs-cr-lanes>div{min-width:0!important;padding-left:2.4mm!important;border-left:.5pt solid var(--line2)!important}
body .xs-cross .xs-cr-lanes i{display:block!important;margin-bottom:.4mm!important;font-style:normal!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .xs-cross .xs-cr-lanes span{display:block!important;font-size:7.8pt!important;line-height:1.66!important;color:var(--ink2)!important}

body .xs-certs .xs-cert-row{display:grid!important;grid-template-columns:4.6mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:start!important;padding:2.4mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-certs .xs-cert-row:last-child{border-bottom:0!important}
body .xs-certs .xs-cert-row.ok{border-left:2mm solid var(--jade-deep)!important;background:var(--jade-wash)!important}
body .xs-certs .xs-cert-row.warn{border-left:2mm solid var(--ochre)!important;background:var(--ochre-soft)!important}
body .xs-certs .xs-cert-row.bad{border-left:2mm solid var(--cinnabar)!important;background:var(--cin-wash)!important}
body .xs-certs .xs-cert-mark{width:3mm!important;height:3mm!important;margin-top:1.1mm!important;
 border:.5pt solid var(--line2)!important;background:var(--line)!important}
body .xs-certs .xs-cert-row.ok .xs-cert-mark{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important}
body .xs-certs .xs-cert-row.warn .xs-cert-mark{background:var(--ochre)!important;border-color:var(--ochre)!important}
body .xs-certs .xs-cert-row.bad .xs-cert-mark{background:var(--cinnabar)!important;border-color:var(--cinnabar)!important}
body .xs-certs .xs-cert-row p{margin:0!important;font-size:8pt!important;line-height:1.74!important;color:var(--ink2)!important}
body .xs-certs .xs-cert-row p b{color:var(--ink)!important}

/* —— 8. 时间节奏（xs-times / xs-cannot） —— */
body .xs-times{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .xs-times .xs-tm{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm 2.6mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .xs-times .xs-tm.off{background:var(--paper-deep)!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .xs-times .xs-tm header{padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .xs-times .xs-tm header b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-times .xs-tm-val{padding:1.4mm 0 1mm!important;font-family:var(--serif)!important;
 font-size:9.2pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink)!important}
body .xs-times .xs-tm.off .xs-tm-val{color:var(--faint)!important;font-family:var(--sans)!important;
 font-size:8pt!important;font-weight:400!important}
body .xs-times .xs-tm-why{margin:auto 0 0!important;padding-top:1.1mm!important;
 border-top:.5pt dotted var(--line2)!important;font-size:6.9pt!important;line-height:1.62!important;color:var(--muted)!important}

body .xs-cannot .xs-can-row{display:grid!important;grid-template-columns:38mm minmax(0,1fr)!important;
 gap:3mm!important;align-items:baseline!important;padding:2.4mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-cannot .xs-can-row:last-child{border-bottom:0!important}
body .xs-cannot .xs-can-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
 color:var(--cinnabar)!important;line-height:1.5!important}
body .xs-cannot .xs-can-k::before{content:""!important;flex:0 0 auto!important;width:1.8mm!important;height:1.8mm!important;background:var(--cinnabar)!important}
body .xs-cannot .xs-can-k.dot{color:var(--muted)!important}
body .xs-cannot .xs-can-k.dot::before{background:var(--line2)!important}
body .xs-cannot .xs-can-v{margin:0!important;font-size:8pt!important;line-height:1.72!important;color:var(--ink2)!important}
body .xs-cannot .xs-can-v b{color:var(--ink)!important}

/* —— 9.3 行动建议（xs-actions） —— */
body .xs-actions .xs-act-row{display:grid!important;grid-template-columns:20mm minmax(0,1fr)!important;
 gap:3mm!important;align-items:start!important;padding:3mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;
 box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .xs-actions .xs-act-row.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .xs-actions .xs-act-row.fix{box-shadow:inset 2pt 0 0 var(--ochre)!important}
body .xs-actions .xs-act-row.watch{box-shadow:inset 2pt 0 0 var(--blue)!important}
body .xs-actions .xs-act-row:last-child{border-bottom:0!important}
body .xs-actions .xs-act-k{font-family:var(--serif)!important;font-size:11pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;line-height:1.45!important}
body .xs-actions .xs-act-row.ji .xs-act-k{color:var(--jade-deep)!important}
body .xs-actions .xs-act-row.fix .xs-act-k{color:var(--ochre)!important}
body .xs-actions .xs-act-row.watch .xs-act-k{color:var(--blue)!important}
body .xs-actions .xs-act-v{font-size:8.2pt!important;line-height:1.78!important;color:var(--ink2)!important}
body .xs-actions .xs-act-v b{color:var(--fox-deep)!important}

/* —— 10.4 典籍未收录清单（xs-miss） —— */
body .xs-miss .xs-miss-row{display:grid!important;grid-template-columns:9mm minmax(0,1fr)!important;
 gap:3mm!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xs-miss .xs-miss-row:last-child{border-bottom:0!important}
body .xs-miss .xs-miss-no{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.3!important}
body .xs-miss .xs-miss-t{padding-bottom:.9mm!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--ink)!important}
body .xs-miss .xs-mf{padding:.9mm 0!important;font-size:7.4pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .xs-miss .xs-mf i{font-style:normal!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.4mm!important}
body .xs-miss .xs-mf-deal{color:var(--ink)!important}

/* —— 金标重排后的根类：风险边界落在 verdict-card 上 —— */
body .verdict-card.art-vc-plain.xs-bound{margin:3mm 0 5.6mm!important}

/* —— 空白格清零：末行不满时由末项自动拉满（不补白格 / 不用 ::after 白补丁） —— */
@media screen and (min-width:761px){
 body .xs-impact .xs-imp-grid > .xs-imp-card:last-child:nth-child(odd){grid-column:1/-1!important}
 body .xs-facts > .xs-f:last-child:nth-child(4n){grid-column:span 2!important}
 body .xs-facts > .xs-f:last-child:nth-child(4n+2){grid-column:1/-1!important}
 body .xs-facts > .xs-f:last-child:nth-child(4n+3){grid-column:span 3!important}
 body .xs-palaces > .xs-pal:last-child:nth-child(4n){grid-column:span 2!important}
 body .xs-palaces > .xs-pal:last-child:nth-child(4n+2){grid-column:1/-1!important}
 body .xs-palaces > .xs-pal:last-child:nth-child(4n+3){grid-column:span 3!important}
}
body figure.xs-pan .pan-foot > span:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 窄屏：只重排，不隐藏 —— */
@media screen and (max-width:760px){
 body .xs-legend .xs-lg,body .xs-cannot .xs-can-row{grid-template-columns:1fr!important;gap:1mm!important}
 body .xs-facts,body .xs-organs,body .xs-palaces{grid-template-columns:1fr 1fr!important}
 body .xs-facts > .xs-f:last-child:nth-child(even),
 body .xs-palaces > .xs-pal:last-child:nth-child(even){grid-column:1/-1!important}
 body .xs-sects,body .xs-times,body .xs-six{grid-template-columns:1fr!important}
 body .xs-terms .at-gloss{grid-template-columns:1fr!important}
 body .xs-gloss .gl-row{grid-template-columns:1fr!important;gap:1.2mm!important}
 body .xs-gloss .gl-q{border-right:0!important;padding-right:0!important;border-left:2pt solid var(--fox)!important;padding-left:2.4mm!important}
 body .xs-cross .xs-cr-lanes{grid-template-columns:1fr!important}
 body .xs-impact .xs-imp-grid{grid-template-columns:1fr!important}
 body .xs-tiers{grid-template-columns:repeat(4,minmax(0,1fr))!important}
 body .xs-santing .xs-st{grid-template-columns:14mm minmax(0,1fr)!important}
 body .xs-santing .xs-st-right{grid-column:1/-1!important;margin-top:1mm!important}
 body .xs-actions .xs-act-row,body .xs-why-row{grid-template-columns:8mm minmax(0,1fr)!important}
 body figure.xs-pan .pan-foot{grid-template-columns:1fr!important}
}
"""


def _has(el, c):
    return c in (el.get("class") or [])


def _add(el, *names):
    if el is None:
        return
    cls = list(el.get("class") or [])
    for n in names:
        if n not in cls:
            cls.append(n)
    el["class"] = cls


def _plain(html):
    s = str(html or "")
    if "<" not in s:
        return s.strip()
    return BeautifulSoup(s, "html.parser").get_text("", strip=True)


def _prev_head(el):
    h = el.find_previous(["h2", "h3"])
    return txt(h) if h is not None else ""


def _mk(html):
    return soup_of(html)


def _mapcls(root, mapping):
    for el in [root] + list(root.find_all(True)):
        out = []
        for c in el.get("class") or []:
            nc = mapping.get(c, c)
            if nc not in out:
                out.append(nc)
        el["class"] = out


def _def_rows(dl):
    rows = []
    for r in dl.select(".def-row"):
        k_el = r.select_one(".def-k")
        v_el = r.select_one(".def-v")
        if k_el is None and v_el is None:
            continue
        k = txt(k_el)
        dot = "dot" in ((k_el.get("class") or []) if k_el is not None else [])
        vh = inner(v_el) if v_el is not None else ""
        rows.append((k, dot, vh))
    return rows


def _siblings_until_break(h):
    out = []
    s = h.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        out.append(s)
        s = s.find_next_sibling()
    return out


def _wrap_block(h3, cls, title, sub):
    sibs = _siblings_until_break(h3)
    if not sibs:
        return None
    wrap = _mk(f'<div class="{cls}"><div class="xs-cap"><b>{esc(title)}</b>'
               f'<span>{esc(sub)}</span></div></div>')
    sibs[0].insert_before(wrap)
    for x in sibs:
        wrap.append(x.extract())
    return wrap


def _conv_ledger(led, root_cls, pref, title, sub, extra=""):
    new = _mk(f'<div class="{root_cls}{(" " + extra) if extra else ""}">'
              f'<div class="xs-cap"><b>{esc(title)}</b><span>{esc(sub)}</span></div></div>')
    for li in led.select(".art-li"):
        tones = [c for c in (li.get("class") or []) if c in ("xiong", "ji", "mid")]
        no = txt(li.select_one(".art-li-no"))
        k_el = li.select_one(".art-li-k")
        v_el = li.select_one(".art-li-v")
        k_html = inner(k_el) if k_el is not None else ""
        v_html = inner(v_el) if v_el is not None else ""
        row = _mk(f'<div class="{pref}-row"><span class="{pref}-no">{esc(no)}</span>'
                  f'<div class="{pref}-main"><b class="{pref}-k">{k_html}</b>'
                  f'<div class="{pref}-v">{v_html}</div></div></div>')
        for tn in tones:
            _add(row, tn)
        new.append(row)
    led.replace_with(new)
    return new


def _h2_by_title(root, title):
    for h in root.find_all("h2"):
        t = h.select_one(".h2-t")
        if (txt(t) if t is not None else txt(h)) == title:
            return h
    return None


def _until_h2(h2):
    out = []
    s = h2.find_next_sibling()
    while s is not None and s.name != "h2":
        out.append(s)
        s = s.find_next_sibling()
    return out


def _h3_node(num, title, sub=""):
    s = f'<span class="h3-s">{esc(sub)}</span>' if sub else ""
    return soup_of(
        f'<h3 class="source-sub"><span class="h3-plate">'
        f'<span class="h3-n">{esc(num)}</span>'
        f'<span class="h3-t">{esc(title)}</span></span>{s}</h3>')


def _gold_summary(body):
    """9.3 白话总结：由已有「白话（行动版）」+ 结论总结 final-verdict 原句聚合，不编造。"""
    lead = ""
    for p in body.select("p.source-p.point"):
        lab = p.select_one(".p-label")
        if lab is None or "白话" not in txt(lab):
            continue
        vh = "".join(str(c) for c in p.contents if c is not lab).strip()
        if vh:
            lead = vh
            break
    fv = body.select_one(".final-verdict")
    items = []
    if fv is not None:
        main = fv.select_one(".fv-main")
        if main is not None and inner(main):
            items.append(inner(main))
        for part in fv.select(".fv-part"):
            h_el = part.select_one(".fv-h")
            if h_el is None:
                continue
            h = txt(h_el)
            if "关键" in h:
                lis = [inner(li) for li in part.select("li") if inner(li)]
                if lis:
                    items.append(f"<b>{esc(h)}</b>：" + "<br>".join(lis))
            elif "接下来" in h:
                t = part.select_one(".fv-t")
                if t is not None and inner(t):
                    items.append(f"<b>{esc(h)}</b>：{inner(t)}")
    if not lead and not items:
        return None
    if not lead:
        lead = items.pop(0)
    return soup_of(summary_html("9.3", lead, items[:3]))


def _disclaimer_text(body):
    foot = body.select_one(".end-note footer")
    if foot is not None:
        m = re.search(r"以上内容属传统术数文化研习.*", txt(foot))
        if m:
            return esc(m.group(0))
    return ""


def _gold_advice(body):
    """趋吉避凶：原 xs-advice（含 9.3 行动条目）→ 9.1 趋吉盘 / 9.2 避凶盘 / 9.3 白话总结 / 9.4 一小步。"""
    h2 = _h2_by_title(body, "趋吉避凶")
    if h2 is None:
        return
    sibs = _until_h2(h2)
    if any("art-board" in (x.get("class") or []) for x in sibs):
        return
    old = None
    for x in sibs:
        if x.name == "div" and any(c in ("xs-advice", "at-actions") for c in (x.get("class") or [])):
            old = x
            break
    if old is None:
        return
    ji_generic = bi_generic = ""
    for a in old.select(".xs-adv-item, .ata-item"):
        k = txt(a.select_one(".xs-adv-k, .ata-k"))
        m = a.select_one(".xs-adv-main, .ata-main")
        mh = inner(m) if m is not None else ""
        if not mh:
            continue
        if "避" in k or _has(a, "bi"):
            bi_generic = bi_generic or mh
        else:
            ji_generic = ji_generic or mh
    rows = {}
    acts = body.select_one("div.xs-actions")
    if acts is not None:
        for r in acts.select(".xs-act-row"):
            k = txt(r.select_one(".xs-act-k"))
            v_el = r.select_one(".xs-act-v")
            v = inner(v_el) if v_el is not None else ""
            if k and v:
                rows[k] = v
    ji_items = []
    if ji_generic:
        ji_items.append({"title": "顺侧安排节奏", "body": ji_generic,
                         "note": "原 9.1 趋吉避凶 · 趋吉向"})
    if rows.get("趋吉"):
        ji_items.append({"title": "把中年这段当成最该用力的二十年",
                         "body": rows["趋吉"], "note": "原 9.3 行动建议 · 趋吉"})
    bi_items = []
    if bi_generic:
        bi_items.append({"title": "滞侧留出退路", "body": bi_generic,
                         "note": "原 9.1 趋吉避凶 · 避凶向"})
    xiupo = rows.get("修破", "")
    if xiupo:
        m = re.search(r"说话方面", xiupo)
        if m and m.start() > 0:
            bi_items.append({"title": "修破 · 眉尾垂要提气",
                             "body": xiupo[:m.start()].strip(),
                             "note": "原 9.3 行动建议 · 修破"})
            bi_items.append({"title": "说话方面 · 答应了就做到",
                             "body": xiupo[m.start():].strip(),
                             "note": "原 9.3 行动建议 · 修破"})
        else:
            bi_items.append({"title": "修破 · 眉尾垂要提气", "body": xiupo,
                             "note": "原 9.3 行动建议 · 修破"})
    if rows.get("观察"):
        bi_items.append({"title": "观察 · 留意脸色明润还是发暗", "body": rows["观察"],
                         "note": "原 9.3 行动建议 · 观察"})
    nodes = [_h3_node("9.1", "趋吉", "按上文断语里「顺」的那一侧安排节奏")]
    if ji_items:
        ji_html = board_html("xs-advice", "ji", "趋吉",
                             "按「顺」侧安排节奏 · 借「鼻直圆＋眼神藏」的底子", ji_items)
        nd = soup_of(ji_html) if ji_html else None
        if nd is not None:
            nodes.append(nd)
    nodes.append(_h3_node("9.2", "避凶", "按上文断语里「滞/克」的那一侧留出退路"))
    if bi_items:
        bi_html = board_html("xs-advice", "bi", "避凶",
                             "按「滞 / 克」侧留出退路 · 眉尾垂要提气", bi_items)
        nd = soup_of(bi_html) if bi_html else None
        if nd is not None:
            nodes.append(nd)
    sec = _gold_summary(body)
    if sec is not None:
        nodes.append(sec)
    step = rows.get("修破") or rows.get("观察") or rows.get("趋吉") or ""
    nodes.append(_h3_node("9.4", "今日可行的一小步"))
    if step:
        nd = soup_of(f'<div class="step-line">{step}</div>')
        if nd is not None:
            nodes.append(nd)
    for nd in nodes:
        old.insert_before(nd)
    old.decompose()


def _gold_risk(body):
    """风险边界：10.1 并入金标 verdict-card（根类保留 xs-bound）+ 免责 art-note-line；10.4 附录留原位。"""
    h2 = _h2_by_title(body, "风险边界")
    if h2 is None:
        return
    sibs = _until_h2(h2)
    if any(x.name == "article" and "verdict-card" in (x.get("class") or []) for x in sibs):
        return
    entries = []
    keep = []
    for x in sibs:
        cls = x.get("class") or []
        if x.name == "h3":
            if "10.4" in txt(x) or "未收录" in txt(x):
                keep.append(x)
            continue
        if x.name == "div" and "xs-miss" in cls:
            keep.append(x)
            continue
        if x.name == "div" and "xs-bound" in cls:
            for row in x.select(".xs-bd-row"):
                k_el = row.select_one(".xs-bd-k")
                v_el = row.select_one(".xs-bd-v")
                k = ""
                if k_el is not None:
                    ks = BeautifulSoup(inner(k_el), "html.parser")
                    for tg in ks.select(".art-tag"):
                        tg.decompose()
                    k = ks.get_text("", strip=True)
                vh = inner(v_el) if v_el is not None else ""
                if k and vh:
                    entries.append({"text": f"<b>{esc(k)}</b>——{vh}"})
                elif k or vh:
                    entries.append({"text": f"<b>{esc(k)}</b>" if k else vh})
            continue
        if x.name == "p" and "source-p" in cls:
            lab_el = x.select_one(".p-label")
            if lab_el is not None and txt(lab_el) == "判断停在哪":
                vh = "".join(str(c) for c in x.contents if c is not lab_el).strip()
                if vh:
                    entries.append({"label": "判断停在哪", "text": vh, "key": "default"})
            else:
                vh = inner(x)
                if vh:
                    entries.append({"label": "本盘边界", "text": vh, "key": "landing"})
            continue
    if not entries:
        return
    nodes = frag(risk_html(entries, root_cls="xs-bound",
                           disclaimer=_disclaimer_text(body), head="逐句落到本盘"))
    anchor = h2
    for nd in nodes:
        if getattr(nd, "name", None) is None:
            continue
        anchor.insert_after(nd)
        anchor = nd
    for x in sibs:
        if x in keep:
            continue
        x.decompose()


def _sync_toc(soup):
    toc = soup.select_one(".art-toc")
    lst = toc.select_one(".art-toc-list") if toc is not None else None
    page = soup.select_one("div.page")
    if lst is None or page is None:
        return
    h2s = [h for h in page.find_all("h2") if txt(h)]
    items = []
    for i, h in enumerate(h2s, 1):
        t_el = h.select_one(".h2-t")
        title = txt(t_el) if t_el is not None else txt(h)
        hid = h.get("id") or ("art-sec-%02d" % i)
        items.append(
            f'<li class="art-toc-item"><a href="#{esc(hid)}">'
            f'<span class="art-toc-no">{i:02d}</span>'
            f'<span class="art-toc-t">{esc(title)}</span></a></li>')
    new_ol = soup_of(f'<ol class="art-toc-list">{"".join(items)}</ol>')
    if new_ol is not None:
        lst.replace_with(new_ol)
    em = toc.select_one(".art-toc-h em")
    if em is not None:
        em.string = f"共 {len(h2s)} 节 · 点按跳转"


def _gold_reorder(body):
    """章序：趋吉避凶 → 风险边界 → 结论总结 → 免责声明（其余章节不动）。"""
    page = body.select_one("div.page") or body
    h_t = _h2_by_title(page, "趋吉避凶")
    h_r = _h2_by_title(page, "风险边界")
    h_c = _h2_by_title(page, "结论总结")
    h_d = _h2_by_title(page, "免责声明")
    if not (h_t and h_r and h_c and h_d):
        return
    d_nodes = [h_d] + _until_h2(h_d)
    for x in d_nodes:
        x.extract()
    t_nodes = [h_t] + _until_h2(h_t)
    for x in t_nodes:
        x.extract()
    for x in t_nodes:
        h_r.insert_before(x)
    fv = page.select_one(".final-verdict")
    anchor = fv if fv is not None else h_c
    for x in d_nodes:
        anchor.insert_after(x)
        anchor = x


def polish(soup):
    """相术 v2 补齐：题头 / 盘图 / 图例 / 原文五步 / 评级评分 / 分歧 / 应期 / 行动 / 边界，接管全部旧壳。"""
    body = soup.body or soup

    # —— 1.1 盘图：加专属类 + 专属题头（保留 pan-cap） ——
    fig = body.select_one("figure.pan-card")
    if fig is not None:
        _add(fig, "xs-pan")
        pc = fig.select_one(".pan-cap")
        if pc is not None:
            title = txt(pc) or "形相盘"
            pc.clear()
            pc["class"] = ["pan-cap", "xs-cap"]
            for piece in list(BeautifulSoup(
                    f'<b>{esc(title)}</b>'
                    f'<span>面相分区盘图 · 上停 / 中停 / 下停 —— 已给 · 未给 · 断点 一图三读</span>',
                    "html.parser").contents):
                pc.append(piece)

    # —— 1.1 读法图例：读法 / 符号表 / 本术要点 三行 ——
    for dl in list(body.select("div.def-list")):
        h = _prev_head(dl)
        if "1.1" in h or "盘图" in h:
            rows = _def_rows(dl)
            cards = []
            for k, _dot, vh in rows:
                cards.append(f'<article class="xs-lg"><span class="xs-lg-k">{esc(k)}</span>'
                             f'<div class="xs-lg-v">{vh}</div></article>')
            cards.append(
                '<article class="xs-lg"><span class="xs-lg-k">本术要点</span>'
                '<div class="xs-lg-v">三停分早 / 中 / 晚运，五官一官成掌十年，'
                '神优先于形、色只主一时（近 1–2 月），未给部位一律不作断。</div></article>')
            new = _mk('<div class="xs-legend"><div class="xs-cap"><b>盘图读法</b>'
                      '<span>读法 · 符号表 · 本术要点 —— 图下三行缺一不可</span></div>'
                      + "".join(cards) + '</div>')
            dl.replace_with(new)
            break

    # —— 〇 结构化事实表：加题头（原先包在 div.tb 内） ——
    facts = body.select_one(".xs-facts")
    if facts is not None:
        total = len(facts.select(".xs-f"))
        miss = len(facts.select(".xs-f.off"))
        cap(facts, "结构化事实表",
            f"示例输入 · 非真实求测者 —— 已给 {total - miss} 项 · 未给 {miss} 项 · 未给一律不作断",
            "xs-cap")

    # —— 1.2 盘面影响总表：zw-impact → xs-impact（含 details 内的取象级） ——
    for imp in list(body.select(".zw-impact")):
        in_more = imp.find_parent("details") is not None
        _mapcls(imp, {
            "zw-impact": "xs-impact", "zwi-spectrum": "xs-imp-spec",
            "zwi-spec-top": "xs-imp-top", "zwi-bar": "xs-imp-bar",
            "zwi-legend": "xs-imp-legend", "zwi-group": "xs-imp-group",
            "zwi-group-h": "xs-imp-gh", "zwi-grid": "xs-imp-grid",
            "zwi-card": "xs-imp-card", "zwi-no": "xs-imp-no",
            "zwi-tag": "xs-imp-tag", "zwi-val": "xs-imp-val",
            "zwi-desc": "xs-imp-desc",
        })
        if in_more:
            cap(imp, "取象补充", "再看 1 项细节 · 取象级 —— 仅作取象，不据此下断", "xs-cap")
        else:
            cap(imp, "盘面影响总表",
                "按决定力分层 —— 决定 / 修正 / 刻度 / 取象 / 无影响 / 不适用", "xs-cap")

    # —— 2.1 观相次第 → xs-order ——
    for h3 in body.find_all("h3"):
        if re.match(r"^2\.1", txt(h3)):
            _wrap_block(h3, "xs-order", "观相次第",
                        "先观骨格 → 次看五行 → 量三停 → 察面部 → 观眉目 → 看神气 → 取五官 → 观气色")
            break

    # —— 2.2 三停纵览：加题头 ——
    st = body.select_one(".xs-santing")
    if st is not None:
        cap(st, "三停纵览", "上停少年运 · 中停中年运 · 下停老年运 —— 已给者判，未给者不作断", "xs-cap")

    # —— 2.3 五行形相 → xs-wuxing ——
    for h3 in body.find_all("h3"):
        if re.match(r"^2\.3", txt(h3)):
            _wrap_block(h3, "xs-wuxing", "五行形相",
                        "鹅蛋偏瘦 → 木形 · 鼻梁直 → 金形 —— 兼形取多为主，推定金形偏瘦局")
            break

    # —— 2.4 五官成器谱：加题头 ——
    org = body.select_one(".xs-organs")
    if org is not None:
        cap(org, "已给五官概览",
            "逐官看成器 / 半成 / 破相 —— 成器者青玉 · 半成者狐橙 · 有破者朱砂", "xs-cap")

    # —— 2.5 十二宫：加题头 ——
    pal = body.select_one(".xs-palaces")
    if pal is not None:
        total = len(pal.select(".xs-pal"))
        miss = len(pal.select(".xs-pal.off"))
        cap(pal, "十二宫 · 已给对应部位",
            f"已给 {total - miss} 宫 · 未给 {miss} 宫 —— 逐宫「部位 · 主事 · 判定」三件", "xs-cap")

    # —— 3.x 原文 + 解读：整块收纳为 xs-canon，逐句白话升为 xs-gloss ——
    for h3 in list(body.find_all("h3")):
        m = re.match(r"^3\.(\d+)", txt(h3))
        if not m:
            continue
        wrap = _wrap_block(h3, "xs-canon", "原文五步",
                           "原文 → 逐句白话 → 套到本相 → 落到你 → 反例")
        if wrap is None:
            continue
        no = _mk(f'<span class="xs-canon-no">{m.group(1).zfill(2)}</span>')
        wrap.append(no)
        for g in wrap.select("div.gloss"):
            _add(g, "xs-gloss")

    # —— 4.x 分歧两说：加题头；正文判断卡标 xs-pick ——
    for el in list(body.select(".xs-pairs")):
        h = _prev_head(el)
        if "4.1" in h:
            sub = "《冰鉴》「最下」与《太清神鉴》「性懦」—— 同一眉形，两书判档不同"
        elif "4.2" in h:
            sub = "《神相全编》「丰隆耸直有肉」与本相「略圆」—— 严格标准 对 宽标准"
        elif "4.3" in h:
            sub = "《神相全编》先骨格与《冰鉴》先神气 —— 次第先后两派"
        else:
            sub = "两说并列 —— 各判什么 · 依据原文 · 取谁见下"
        _add(el, "xs-sects")
        cap(el, "两说并列", sub, "xs-cap")
    for h3 in body.find_all("h3"):
        if not re.match(r"^4\.\d", txt(h3)):
            continue
        for s in _siblings_until_break(h3):
            if s.name == "article" and _has(s, "verdict-card"):
                _add(s, "xs-pick")

    # —— 6.x 多维五件套：判断卡标 xs-five ——
    for h3 in body.find_all("h3"):
        if not re.match(r"^6\.\d", txt(h3)):
            continue
        for s in _siblings_until_break(h3):
            if s.name == "article" and _has(s, "verdict-card"):
                _add(s, "xs-five")

    # —— 7. 七级评级：一句话定性后插入 xs-grade 七档刻度 ——
    for h2 in body.find_all("h2"):
        if "七级评级" not in txt(h2):
            continue
        p = None
        s = h2.find_next_sibling()
        while s is not None and s.name not in ("h2", "h3"):
            if s.name == "p" and _has(s, "source-p"):
                p = s
                break
            s = s.find_next_sibling()
        if p is None:
            continue
        t = txt(p)
        ms = re.search(r"(\d+)\s*/\s*100", t)
        score = ms.group(1) if ms else ""
        mt = re.search(r"(上上|上吉|中上|中平|中下|下平|下下)", t)
        cur = mt.group(1) if mt else "中上"
        tiers = ("上上", "上吉", "中上", "中平", "中下", "下平", "下下")
        cells = "".join(
            f'<span class="xs-tier{" cur" if x == cur else ""}">{x}</span>' for x in tiers)
        sub = (f"{score}/100" if score else "") + f" · 当前档「{cur}」—— 上上 → 下下 七档，狐橙实底为落点"
        new = _mk('<div class="xs-grade"><div class="xs-cap"><b>七级评级 · 本盘落点</b>'
                  f'<span>{esc(sub)}</span></div><div class="xs-tiers">{cells}</div></div>')
        p.insert_after(new)
        break

    # —— 7.1 逐项打分：fs-scores → xs-scores ——
    for sc in list(body.select("div.fs-scores")):
        sc.name = "div"
        _mapcls(sc, {
            "fs-scores": "xs-scores", "fs-srow": "xs-sc-row",
            "fs-sh": "xs-sc-h", "fs-snum": "xs-sc-num",
            "fs-strack": "xs-sc-track", "fs-snote": "xs-sc-note",
        })
        for row in sc.select(".xs-sc-row"):
            b = row.select_one(".xs-sc-h b")
            if b is not None and txt(b) in ("合计", "总分"):
                _add(row, "total")
        cap(sc, "逐项打分",
            "骨格形局 · 神气 · 五官 · 三停 · 五行 · 合计 —— 100 分制，逐项对账", "xs-cap")

    # —— 7.2 / 7.3 / 10.1 art-ledger → xs-why / xs-bound ——
    for led in list(body.select(".art-ledger")):
        h = _prev_head(led)
        if "10.1" in h or "风险边界" in h:
            _conv_ledger(led, "xs-bound", "xs-bd", "三条硬边界",
                         "不作医学诊断 · 不单相断吉凶 · 不给金额日期人物 —— 本报告严格遵守")
        elif "7.2" in h or "上一档" in h:
            _conv_ledger(led, "xs-why", "xs-why", "为什么不是上一档",
                         "差在三处 —— 眉尾垂 · 鼻头略圆 · 下停/气色未给，补足可望上吉（82–85）",
                         "up")
        elif "7.3" in h or "下一档" in h:
            _conv_ledger(led, "xs-why", "xs-why", "为什么不是下一档",
                         "两个硬性兜底 —— 神气满分 · 审辨官半成以上", "down")

    # —— 7.4 六维白话：zw-six → xs-six ——
    for six in list(body.select("div.zw-six")):
        _mapcls(six, {
            "zw-six": "xs-six",
            "zsx-card": "xs-six-card", "zsx-no": "xs-six-no",
            "zsx-dim": "xs-six-dim", "zsx-main": "xs-six-main",
            "zsx-evi": "xs-six-evi",
        })
        cap(six, "六维白话概括",
            "心性 / 事业 / 兄弟 / 少年 / 晚年 / 身心 —— 每句＝结论＋依据半句", "xs-cap")

    # —— 确定性标注：zw-cross → xs-cross；st-list → xs-certs ——
    for cross in list(body.select("div.zw-cross")):
        _mapcls(cross, {
            "zw-cross": "xs-cross",
            "zwc": "xs-cr", "zwc-head": "xs-cr-h", "zwc-no": "xs-cr-no",
            "zwc-verdict": "xs-cr-v", "zwc-note": "xs-cr-note",
            "zwc-lanes": "xs-cr-lanes",
        })
        cap(cross, "四维交叉验证",
            "主路径 × 典籍校验 —— 一致者青玉 · 分歧者狐橙，逐项摊开", "xs-cap")
    for stl in list(body.select("div.st-list")):
        new = _mk('<div class="xs-certs"><div class="xs-cap"><b>确定性标注</b>'
                  '<span>确定（可复现） · 不确定（流派分歧） · 矛盾 —— 三类都点到</span></div></div>')
        for r in stl.select(".st-row"):
            tones = [c for c in (r.get("class") or []) if c in ("ok", "warn", "bad")]
            p = r.select_one("p")
            ph = inner(p) if p is not None else inner(r)
            row = _mk(f'<div class="xs-cert-row"><span class="xs-cert-mark"></span>'
                      f'<p>{ph}</p></div>')
            for tn in tones:
                _add(row, tn)
            new.append(row)
        stl.replace_with(new)

    # —— 9.1 相术能断到的时间：加题头 ——
    times = body.select_one(".xs-times")
    if times is not None:
        cap(times, "相术能断到的时间",
            "少年运 / 中年运 / 气色 / 具体日期 —— 能断的断，断不了的明说", "xs-cap")

    # —— 9.2 def-list → xs-cannot ——
    for dl in list(body.select("div.def-list")):
        h = _prev_head(dl)
        if "9.2" in h or "断不了的" in h:
            rows = _def_rows(dl)
            cards = []
            for k, dot, vh in rows:
                kc = "xs-can-k dot" if dot else "xs-can-k"
                cards.append(f'<article class="xs-can-row"><span class="{kc}">{esc(k)}</span>'
                             f'<div class="xs-can-v">{vh}</div></article>')
            new = _mk('<div class="xs-cannot"><div class="xs-cap"><b>相术断不了的时间</b>'
                      '<span>具体年份日期 · 未给部位的流年细节 · 某个年份的具体事件 —— 一概不判</span></div>'
                      + "".join(cards) + '</div>')
            dl.replace_with(new)

    # —— 9.3 def-list → xs-actions ——
    for dl in list(body.select("div.def-list")):
        h = _prev_head(dl)
        if "9.3" in h or "行动建议" in h:
            rows = _def_rows(dl)
            cards = []
            for k, _dot, vh in rows:
                tone = ""
                if "趋吉" in k:
                    tone = "ji"
                elif "修破" in k or "修" in k:
                    tone = "fix"
                elif "观察" in k:
                    tone = "watch"
                cards.append(f'<article class="xs-act-row {tone}"><span class="xs-act-k">{esc(k)}</span>'
                             f'<div class="xs-act-v">{vh}</div></article>')
            new = _mk('<div class="xs-actions"><div class="xs-cap"><b>行动建议</b>'
                      '<span>趋吉 · 修破 · 观察 —— 落到今天就能做</span></div>'
                      + "".join(cards) + '</div>')
            dl.replace_with(new)

    # —— 10.4 典籍未收录清单：加题头 ——
    miss = body.select_one(".xs-miss")
    if miss is not None:
        for mf in miss.select(".xs-mf.why"):
            cls = [c for c in (mf.get("class") or []) if c != "why"]
            cls.append("xs-mf-deal")
            mf["class"] = cls
        cap(miss, "典籍未收录清单",
            "逐条列已查书目与取法 —— 未收录的明写未收录，不冒充经文", "xs-cap")

    # —— 趋吉避凶：at-actions → xs-advice ——
    for acts in list(body.select(".at-actions")):
        cards = []
        for a in acts.select(".ata-item"):
            k = txt(a.select_one(".ata-k"))
            main_el = a.select_one(".ata-main")
            main = inner(main_el) if main_el is not None else inner(a)
            tone = " bi" if _has(a, "bi") else ""
            cards.append(f'<article class="xs-adv-item{tone}"><span class="xs-adv-k">{esc(k)}</span>'
                         f'<div class="xs-adv-b"><p class="xs-adv-main">{main}</p></div></article>')
        new = _mk('<div class="xs-advice"><div class="xs-cap"><b>趋吉避凶</b>'
                  '<span>趋吉 · 按「顺」侧安排节奏 —— 避凶 · 按「滞 / 克」侧留出退路</span></div>'
                  + "".join(cards) + '</div>')
        acts.replace_with(new)

    # —— 清理旧 div.tb 外壳（保留全部子组件） ——
    for tb in list(body.select("div.tb")):
        for k in list(tb.find_all(recursive=False)):
            if "tb-cap" in (k.get("class") or []) or "tbl-cap" in (k.get("class") or []):
                k.decompose()
                continue
            tb.insert_before(k.extract())
        tb.decompose()

    # —— 术语小抄：at-gloss 收纳为 xs-terms 并加题头 ——
    gl = body.select_one(".at-gloss")
    if gl is not None and gl.find_parent(class_="xs-terms") is None:
        wrap = _mk('<div class="xs-terms"><div class="xs-cap"><b>术语小抄</b>'
                   '<span>本盘真出现的术语 —— 词 · 义 · 本盘取值</span></div></div>')
        gl.insert_before(wrap)
        wrap.append(gl.extract())

    # —— 风险边界章副标补齐「附录」（底稿章题去附录后仍与基线标题一致） ——
    for h2 in body.find_all("h2"):
        t = h2.select_one(".h2-t")
        sub = h2.select_one(".h2-sub")
        if t is not None and txt(t) == "风险边界" and sub is not None and "附录" not in txt(sub):
            sub.string = txt(sub) + " · 附录"

    # —— 金标重组：趋吉/避凶双盘 + 白话总结 + 一小步；风险边界 verdict-card；章序重排与卷目同步 ——
    _gold_advice(body)
    _gold_risk(body)
    _gold_reorder(body)
    _sync_toc(soup)


# ===== v3 典藏重设计（2026-12-20）：面相三停分区盘 + 已给/未给/断点三栏 + 墨印题头 =====
_XS_V3_SEAL = {
    "xs-legend": "读", "xs-impact": "表", "xs-order": "次", "xs-santing": "停",
    "xs-wuxing": "形", "xs-organs": "官", "xs-palaces": "宫", "xs-canon": "典",
    "xs-pairs": "歧", "xs-sects": "派", "xs-pick": "取", "xs-five": "件",
    "xs-scores": "分", "xs-why": "辨", "xs-six": "六", "xs-cross": "校",
    "xs-certs": "鉴", "xs-times": "期", "xs-cannot": "止", "xs-miss": "缺",
    "xs-actions": "行", "xs-advice": "趋", "xs-bound": "界", "xs-terms": "词",
    "xs-facts": "实", "xs-gloss": "词",
}


def _xs_v3_caps(soup):
    for el in list(soup.select(".xs-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _XS_V3_SEAL:
                    seal = _XS_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "相"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _xs_v3_pan(soup):
    """1.1 形相盘 → 面相三停分区盘：左三停纵带（部位/观察），右已给/未给/断点三栏。"""
    fig = soup.select_one("figure.pan-card.xs-pan")
    if fig is None or fig.get("data-xsv3") == "1":
        return
    bands = fig.select(".st-band")
    if not bands:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "形相盘"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    foot = [txt(x) for x in fig.select(".pan-foot span") if txt(x)]

    def _grab(prefix):
        for x in foot:
            if re.match(r"^\s*" + prefix + r"\s*[：:]", x):
                return re.sub(r"^\s*" + prefix + r"\s*[：:]\s*", "", x)
        return ""

    given, miss, dots = _grab("已给"), _grab("未给"), _grab("断点")
    read, symbol = _grab("读法"), _grab("符号")

    band_html = []
    for i, b in enumerate(bands[:3]):
        tag = txt(b.select_one(".st-tag"))
        seal_ch = tag[:1] or ["上", "中", "下"][i]
        body_el = b.select_one(".st-body") or b
        organs = txt(body_el.find("b", recursive=False)) if body_el.find("b", recursive=False) is not None else ""
        anatomy, obs = [], []
        for li in body_el.select("li"):
            t = txt(li)
            if not t:
                continue
            if re.match(r"^" + re.escape(tag) + r"\s*[·・]", t):
                rest = re.sub(r"^" + re.escape(tag) + r"\s*[·・]\s*", "", t)
                if rest:
                    anatomy.append(rest)
                continue
            mark, tone = "·", "plain"
            if "未提供" in t:
                mark, tone = "未", "none"
            elif "✓" in t:
                mark, tone = "✓", "ji"
            elif "○" in t:
                mark, tone = "○", "ochre"
            elif "✕" in t or "×" in t:
                mark, tone = "✕", "cin"
            clean = re.sub(r"[（(][✓○✕×][）)]", "", t).strip()
            obs.append((mark, tone, clean))
        obs_html = "".join(
            f'<div class="xsv-obs xsv-obs--{tone}"><i>{esc(mark)}</i><b>{esc(clean)}</b></div>'
            for mark, tone, clean in obs)
        band_html.append(
            f'<section class="xsv-band xsv-band--{i}">'
            f'<div class="xsv-band-tag"><i class="xv-seal{" xv-seal--fox" if i == 1 else " xv-seal--line"}">{esc(seal_ch)}</i>'
            f'<b>{esc(tag)}</b>'
            + (f'<em>{esc(" · ".join(anatomy))}</em>' if anatomy else "")
            + '</div><div class="xsv-band-main">'
            + (f'<div class="xsv-organs">{esc(organs)}</div>' if organs else "")
            + (f'<div class="xsv-obs-list">{obs_html}</div>' if obs_html else "")
            + '</div></section>')

    def _block(label, seal, tone, text):
        if not text:
            return ""
        parts = [p.strip() for p in re.split(r"\s*[·・]\s*", text) if p.strip()]
        chips = "".join(f'<em>{esc(p)}</em>' for p in parts)
        return (f'<div class="xsv-sb xsv-sb--{tone}"><header>'
                f'{xv_seal(seal, tone)}<b>{esc(label)}</b></header>'
                f'<div class="xsv-sb-items">{chips}</div></div>')

    side = ('<aside class="xsv-side">'
            + _block("已给", "已", "jade", given)
            + _block("未给", "缺", "line", miss)
            + _block("断点", "断", "fox", dots)
            + '</aside>')

    foot_items = []
    if read:
        foot_items.append(("读法", read))
    if symbol:
        foot_items.append(("符号", symbol))
    foot_items.append(("一图三读", "上停 → 中停 → 下停；已给 → 未给 → 断点，未给部位一律不猜"))

    new = soup_of(
        '<figure class="pan-card pn-santing xs-pan xsv-pan" data-xsv3="1">'
        f'<figcaption class="pan-cap xs-cap xv-cap"><b>{xv_seal("盘", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        '<div class="xsv-body"><div class="xsv-face">'
        '<div class="xsv-face-h"><b>三停分区盘</b><span>自上而下 · 上停 / 中停 / 下停</span></div>'
        f'<div class="xsv-bands">{"".join(band_html)}</div></div>'
        + side + '</div>' + xv_foot(foot_items) + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _xs_v3(soup):
    _xs_v3_pan(soup)
    _xs_v3_caps(soup)


_xs_v3_prev_polish = polish


def polish(soup):
    _xs_v3_prev_polish(soup)
    _xs_v3(soup)
    return soup


CSS_XS_V3 = r"""
/* ===== 18 相术 v3 典藏重设计：面相三停分区盘 + 已给/未给/断点三栏 + 墨印题头 ===== */
body figure.pan-card.xsv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .xsv-body{display:grid!important;grid-template-columns:minmax(0,1.34fr) minmax(0,.66fr)!important;
  gap:0!important;align-items:stretch!important;border-bottom:.5pt solid var(--line2)!important}
body .xsv-face{min-width:0!important;padding:4mm 4.2mm 4.2mm!important;background:#FCFBF8!important}
body .xsv-face-h{display:flex!important;align-items:baseline!important;gap:2.4mm!important;
  margin-bottom:2.6mm!important;padding-bottom:1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .xsv-face-h b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .xsv-face-h span{font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
  letter-spacing:.05em!important;color:var(--muted)!important;line-height:1.5!important}
body .xsv-bands{display:flex!important;flex-direction:column!important;gap:1px!important;
  background:var(--line2)!important;border:.5pt solid var(--line2)!important}
body .xsv-band{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;
  min-width:0!important;background:#fff!important}
body .xsv-band-tag{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;
  gap:1.2mm!important;padding:2.6mm 1mm!important;background:#FCFBF8!important;
  border-right:.5pt solid var(--line)!important;text-align:center!important}
body .xsv-band-tag b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .xsv-band-tag em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.7pt!important;
  font-weight:700!important;line-height:1.5!important;color:var(--muted)!important;
  writing-mode:vertical-rl!important;letter-spacing:.04em!important}
body .xsv-band-main{display:flex!important;flex-direction:column!important;gap:1.4mm!important;
  min-width:0!important;padding:3mm 3.8mm 3.2mm!important}
body .xsv-organs{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:800!important;
  letter-spacing:.04em!important;color:var(--fox-deep)!important;line-height:1.55!important}
body .xsv-obs-list{display:flex!important;flex-direction:column!important;gap:1.2mm!important}
body .xsv-obs{display:grid!important;grid-template-columns:5.2mm minmax(0,1fr)!important;gap:1.8mm!important;
  align-items:start!important;min-width:0!important}
body .xsv-obs i{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:5mm!important;height:5mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:7.4pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;
  background:var(--ink)!important}
body .xsv-obs b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;
  line-height:1.7!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .xsv-obs--ji i{background:var(--jade-deep)!important}
body .xsv-obs--ochre i{background:var(--ochre)!important}
body .xsv-obs--cin i{background:var(--cinnabar)!important}
body .xsv-obs--none i{background:#fff!important;color:var(--muted)!important;border:.6pt dashed var(--line2)!important}
body .xsv-obs--none b{color:var(--muted)!important;font-style:italic!important}
body .xsv-side{min-width:0!important;display:flex!important;flex-direction:column!important;
  border-left:.5pt solid var(--line2)!important;background:#fff!important}
body .xsv-sb{padding:3mm 3.6mm 3.2mm!important;border-bottom:.5pt solid var(--line)!important;flex:1 1 auto!important}
body .xsv-sb:last-child{border-bottom:0!important}
body .xsv-sb header{display:flex!important;align-items:center!important;gap:1.8mm!important;
  margin-bottom:1.8mm!important;padding-bottom:1.4mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .xsv-sb header b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .xsv-sb-items{display:flex!important;flex-wrap:wrap!important;gap:1.2mm 1.4mm!important}
body .xsv-sb-items em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.8pt!important;
  font-weight:700!important;line-height:1.5!important;color:var(--ink2)!important;
  padding:.6mm 1.8mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
  overflow-wrap:anywhere!important}
body .xsv-sb--jade .xsv-sb-items em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:#F6FBF9!important}
body .xsv-sb--fox .xsv-sb-items em{border-color:var(--fox)!important;color:var(--fox-deep)!important;background:var(--fox-wash)!important}
body .xsv-sb--line .xsv-sb-items em{border-style:dashed!important;color:var(--muted)!important}
body figure.pan-card.xsv-pan .pan-foot{display:none!important}
@media (max-width:860px){
  body .xsv-body{grid-template-columns:1fr!important}
  body .xsv-side{border-left:0!important;border-top:.5pt solid var(--line2)!important}
  body .xsv-sb{border-bottom:.5pt solid var(--line)!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_XS_V3


# ===== v4 典藏册页（2026-12-22）：事实清册 / 三停谱 / 五官十二宫谱 / 五件套判词账 =====

def _xs_v4_five(soup):
    """6.x 五件套：把「② 依据 / ③ 术语解读 / ④ 落到你身上 / ⑤ 反例」转成判词账。"""
    for card in soup.select(".xs-five"):
        if card.get("data-xsv4") == "1":
            continue
        head = card.select_one(".vc-head > span")
        if head is not None:
            _ht = txt(head)
            if re.match(r"^[①②③④⑤⑥⑦⑧⑨⑩]\s*", _ht):
                head.string = re.sub(r"^[①②③④⑤⑥⑦⑧⑨⑩]\s*", "", _ht)
        for p in card.select(".vc-body > p.source-p"):
            if p.select_one(":scope > .p-label") is not None:
                continue
            b = p.find("b", recursive=False)
            if b is None:
                continue
            raw = txt(b)
            m = re.match(r"^[①②③④⑤⑥⑦⑧⑨⑩]\s*(.+)$", raw)
            label = (m.group(1) if m else raw).strip()
            if not label:
                continue
            lab = soup.new_tag("span")
            lab["class"] = ["p-label"]
            lab.string = label
            b.replace_with(lab)
            # 去掉标签后紧跟的冒号
            nxt = lab.next_sibling
            if nxt is not None and getattr(nxt, "name", None) is None:
                s = str(nxt)
                if s[:1] in ("：", ":"):
                    s = s[1:].lstrip()
                    nxt.replace_with(s)
            cls = list(p.get("class") or [])
            if "point" not in cls:
                p["class"] = cls + ["point"]
            p["data-k"] = label
        card["data-xsv4"] = "1"


def _xs_v4_sides(soup):
    """4.x 流派分歧：两说对勘补 甲 / 乙 方签。"""
    for box in soup.select(".xs-pairs"):
        if box.get("data-xsv4") == "1":
            continue
        for i, pair in enumerate(box.select(".xs-pair")):
            header = pair.find("header")
            if header is not None and header.select_one(".xs4-side") is None:
                side = "甲乙丙丁"[i] if i < 4 else str(i + 1)
                header.insert(0, soup_of(f'<i class="xs4-side">{side}</i>'))
            pair["class"] = list(pair.get("class") or []) + ["xs4-pair"]
        box["data-xsv4"] = "1"


def _xs_v4(soup):
    if soup is None:
        return soup
    xv4_activate(soup, "xiangshu")
    _xs_v4_five(soup)
    _xs_v4_sides(soup)
    xv4_mark(soup, [
        ".xs-legend", ".xs-terms", ".xs-facts", ".xs-order", ".xs-santing",
        ".xs-wuxing", ".xs-organs", ".xs-palaces", ".xs-canon", ".xs-sects",
        ".xs-pairs", ".xs-grade", ".xs-scores", ".xs-why", ".xs-six",
        ".xs-cross", ".xs-certs", ".xs-times", ".xs-cannot", ".xs-actions",
        ".xs-miss", ".xs-impact",
    ], "xv4-panel")
    xv4_caps(soup, ".xs-cap")
    xv4_points(soup)
    return soup


_xs_v4_prev_polish = polish


def polish(soup):
    _xs_v4_prev_polish(soup)
    _xs_v4(soup)
    return soup


CSS_XS_V4 = r"""
/* ===== 18 相术 v4 典藏册页：事实清册 / 三停谱 / 五官十二宫谱 / 五件套判词账 ===== */
body[data-xv4="1"] .xs-legend,body[data-xv4="1"] .xs-facts,body[data-xv4="1"] .xs-order,
body[data-xv4="1"] .xs-santing,body[data-xv4="1"] .xs-wuxing,body[data-xv4="1"] .xs-organs,
body[data-xv4="1"] .xs-palaces,body[data-xv4="1"] .xs-canon,body[data-xv4="1"] .xs-pairs,
body[data-xv4="1"] .xs-scores,body[data-xv4="1"] .xs-why,body[data-xv4="1"] .xs-six,
body[data-xv4="1"] .xs-times,body[data-xv4="1"] .xs-cannot,body[data-xv4="1"] .xs-actions,
body[data-xv4="1"] .xs-miss,body[data-xv4="1"] .xs-impact{background:#fff!important}

/* —— 〇 结构化事实表 → 双列事实清册 —— */
body[data-xv4="1"] .xs-facts{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:.5pt solid var(--line2)!important}
body[data-xv4="1"] .xs-facts > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .xs-facts .xs-f{display:grid!important;grid-template-columns:25mm minmax(0,1fr)!important;
  gap:1mm 3.2mm!important;align-items:start!important;min-width:0!important;
  padding:2.8mm 3.8mm!important;background:#fff!important;border:0!important}
body[data-xv4="1"] .xs-facts .xs-f header{display:flex!important;flex-direction:column!important;
  gap:.4mm!important;padding:0!important;border:0!important}
body[data-xv4="1"] .xs-facts .xs-f header b{font-family:var(--serif)!important;font-size:10.2pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.5!important}
body[data-xv4="1"] .xs-facts .xs-f header em{font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.8pt!important;font-weight:700!important;letter-spacing:.04em!important;
  color:var(--muted)!important;line-height:1.55!important}
body[data-xv4="1"] .xs-facts .xs-f-val{padding:0!important;font-family:var(--serif)!important;
  font-size:8.4pt!important;font-weight:600!important;line-height:1.76!important;
  color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .xs-facts .xs-f.off{background:#FCFBF8!important}
body[data-xv4="1"] .xs-facts .xs-f.off .xs-f-val{font-family:var(--sans)!important;
  font-size:7.6pt!important;color:var(--faint)!important}
body[data-xv4="1"] .xs-facts .xs-f:last-of-type:nth-of-type(odd){grid-column:1/-1!important}

/* —— 1.1 图例 —— */
body[data-xv4="1"] .xs-legend .xs-lg{padding:2.8mm 4mm!important}
body[data-xv4="1"] .xs-lg-k{font-size:10pt!important}
body[data-xv4="1"] .xs-lg-v{font-size:8.4pt!important;line-height:1.82!important}

/* —— 2.1 观相次第：经引 + 次第判词账 —— */
body[data-xv4="1"] .xs-order .source-p.point.xv4-pt{margin:0!important}
body[data-xv4="1"] .xs-order .quote{margin:2.4mm 4mm!important}

/* —— 2.2 三停 → 三停谱（三栏牙版，顶线分吉/未给） —— */
body[data-xv4="1"] .xs-santing{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .xs-santing > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .xs-santing .xs-st{display:flex!important;flex-direction:column!important;
  gap:1.6mm!important;align-items:stretch!important;min-width:0!important;padding:3.4mm 3.8mm!important;
  background:#fff!important;border:0!important;border-top:2pt solid var(--line2)!important}
body[data-xv4="1"] .xs-santing .xs-st.ji{border-top-color:var(--jade-deep)!important}
body[data-xv4="1"] .xs-santing .xs-st.off{border-top-color:var(--line2)!important;background:#FCFBF8!important}
body[data-xv4="1"] .xs-santing .xs-st>b{font-family:var(--serif)!important;font-size:15pt!important;
  font-weight:800!important;letter-spacing:.1em!important;line-height:1.3!important;color:var(--ink)!important}
body[data-xv4="1"] .xs-santing .xs-st.ji>b{color:var(--jade-deep)!important}
body[data-xv4="1"] .xs-santing .xs-st.off>b{color:var(--muted)!important}
body[data-xv4="1"] .xs-santing .xs-st-mid{gap:1mm!important;padding-bottom:1.4mm!important;
  border-bottom:.5pt dotted var(--line2)!important}
body[data-xv4="1"] .xs-santing .xs-st-mid span{font-family:var(--serif)!important;font-size:7.8pt!important;
  line-height:1.68!important;color:var(--ink2)!important}
body[data-xv4="1"] .xs-santing .xs-st-mid i{font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--muted)!important}
body[data-xv4="1"] .xs-santing .xs-st-right{display:flex!important;flex-direction:column!important;gap:1.4mm!important}
body[data-xv4="1"] .xs-santing .xs-st-judge{font-family:var(--serif)!important;font-size:8.8pt!important;
  font-weight:600!important;line-height:1.78!important;color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .xs-santing .xs-ststamp{align-self:flex-start!important;margin:0!important;
  padding:.2mm 1.8mm!important;font-size:6.2pt!important;letter-spacing:.1em!important}

/* —— 2.3 五行形相：判词笺 —— */
body[data-xv4="1"] .xs-wuxing .source-p{margin:0!important;padding:3.2mm 4mm!important;
  font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.88!important;
  color:var(--ink2)!important;text-wrap:pretty!important}

/* —— 2.4 五官概览 → 2×2 五官谱 —— */
body[data-xv4="1"] .xs-organs{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .xs-organs > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .xs-organs .xs-org{padding:3.4mm 3.8mm!important;background:#fff!important}
body[data-xv4="1"] .xs-organs .xs-org header b{font-size:11.8pt!important;font-weight:800!important;letter-spacing:.03em!important}
body[data-xv4="1"] .xs-organs .xs-org-tags span{font-family:var(--sans)!important;font-size:6.2pt!important;
  padding:.15mm 1.5mm!important;border-color:var(--line)!important;color:var(--ink2)!important}
body[data-xv4="1"] .xs-organs .xs-org-state{font-size:9.8pt!important;font-weight:800!important;margin-top:1mm!important}
body[data-xv4="1"] .xs-organs .xs-org p{font-family:var(--serif)!important;font-size:7.6pt!important;
  line-height:1.72!important;color:var(--muted)!important;text-wrap:pretty!important}

/* —— 2.5 十二宫 → 双列宫谱（末条通栏） —— */
body[data-xv4="1"] .xs-palaces{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .xs-palaces > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .xs-palaces .xs-pal{padding:3mm 3.8mm!important;background:#fff!important;
  box-shadow:inset 0 1.8pt 0 var(--jade-deep)!important}
body[data-xv4="1"] .xs-palaces .xs-pal.off{background:#FCFBF8!important;box-shadow:inset 0 1.8pt 0 var(--line2)!important}
body[data-xv4="1"] .xs-palaces .xs-pal header b{font-size:10.8pt!important;font-weight:800!important}
body[data-xv4="1"] .xs-palaces .xs-pal header em{font-size:6pt!important;letter-spacing:.06em!important}
body[data-xv4="1"] .xs-palaces .xs-pal-judge{font-family:var(--serif)!important;font-size:9pt!important;
  line-height:1.76!important;color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .xs-palaces .xs-pal-why{font-size:7.4pt!important;line-height:1.7!important}
body[data-xv4="1"] .xs-palaces .xs-pal:last-of-type:nth-of-type(odd){grid-column:1/-1!important}

/* —— 3.x 原文依据：经义对读留白 —— */
body[data-xv4="1"] .xs-canon .gloss{margin:2mm 4mm 3.2mm!important}

/* —— 4.x 流派分歧 → 两说对勘（甲乙签 + 青玉/朱砂顶线） —— */
body[data-xv4="1"] .xs-pairs{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .xs-pairs > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .xs-pairs .xs-pair{display:flex!important;flex-direction:column!important;
  min-width:0!important;padding:3.4mm 4mm!important;background:#fff!important;border:0!important;
  box-shadow:none!important}
body[data-xv4="1"] .xs-pairs .xs-pair:nth-of-type(1){border-top:2pt solid var(--jade-deep)!important}
body[data-xv4="1"] .xs-pairs .xs-pair:nth-of-type(2){border-top:2pt solid var(--cinnabar)!important}
body[data-xv4="1"] .xs-pairs .xs-pair header{display:flex!important;align-items:center!important;
  gap:2mm!important;padding:0 0 1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .xs4-side{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  flex:0 0 4.8mm!important;width:4.8mm!important;height:4.8mm!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:800!important;line-height:1!important;
  color:#fff!important;background:var(--ink)!important}
body[data-xv4="1"] .xs-pairs .xs-pair header b{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;letter-spacing:.03em!important;color:var(--ink)!important;line-height:1.5!important}
body[data-xv4="1"] .xs-pairs .xs-pair-main{padding:2.2mm 0 1.6mm!important;font-family:var(--serif)!important;
  font-size:11.6pt!important;font-weight:800!important;line-height:1.55!important;
  color:var(--fox-deep)!important;text-wrap:balance!important}
body[data-xv4="1"] .xs-pairs .xs-pair-why{margin:auto 0 0!important;padding-top:1.6mm!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:8pt!important;line-height:1.76!important;color:var(--muted)!important}
body[data-xv4="1"] .xs-pairs + .verdict-card,body[data-xv4="1"] .xs-pairs ~ .verdict-card{
  margin:3.6mm 0 6mm!important}

/* —— 6.x 五件套 → 判词账卡（① 结论在题头，②–⑤ 走判词账） —— */
body[data-xv4="1"] .xs-five{margin:4mm 0 6mm!important;padding:0!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
  border-left:0!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body[data-xv4="1"] .xs-five .vc-head{display:flex!important;flex-direction:column!important;gap:1mm!important;
  padding:3mm 4mm 2.6mm!important;background:#FFFCF7!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .xs-five .vc-head > span{font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body[data-xv4="1"] .xs-five .vc-head > span::before{content:""!important;display:inline-block!important;
  width:1.6mm!important;height:1.6mm!important;margin-right:1.8mm!important;background:var(--fox-deep)!important;
  vertical-align:.08em!important}
body[data-xv4="1"] .xs-five .vc-head .vc-conclusion{margin:0!important;font-family:var(--serif)!important;
  font-size:10.8pt!important;font-weight:800!important;line-height:1.78!important;
  color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .xs-five .vc-body{padding:0!important;background:#fff!important}
body[data-xv4="1"] .xs-five .source-p.point.xv4-pt > .p-label{padding:2.2mm 2.4mm 2.2mm 2.8mm!important}

/* —— 7.1 逐项打分 → 分值账册 —— */
body[data-xv4="1"] .xs-scores{counter-reset:xssc!important}
body[data-xv4="1"] .xs-sc-row{padding:2.8mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line)!important;
  counter-increment:xssc!important;background:#fff!important}
body[data-xv4="1"] .xs-sc-row:last-child{border-bottom:0!important}
body[data-xv4="1"] .xs-sc-h{display:flex!important;align-items:baseline!important;gap:2mm!important}
body[data-xv4="1"] .xs-sc-h b{font-family:var(--serif)!important;font-size:10pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important}
body[data-xv4="1"] .xs-sc-h b::before{content:counter(xssc,decimal-leading-zero)!important;
  margin-right:2mm!important;font-family:var(--num)!important;font-size:6.8pt!important;
  font-weight:700!important;color:var(--faint)!important}
body[data-xv4="1"] .xs-sc-num{margin-left:auto!important;font-family:var(--num)!important;
  font-size:11.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.2!important}
body[data-xv4="1"] .xs-sc-track{height:1.8mm!important;margin:1.4mm 0 1mm!important;
  background:var(--paper-deep)!important}
body[data-xv4="1"] .xs-sc-track i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body[data-xv4="1"] .xs-sc-note{margin:0!important;font-family:var(--serif)!important;font-size:7.8pt!important;
  line-height:1.74!important;color:var(--muted)!important;text-wrap:pretty!important}
body[data-xv4="1"] .xs-sc-row.total{background:#FFFCF7!important;box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
body[data-xv4="1"] .xs-sc-row.total .xs-sc-track i{background:var(--fox-deep)!important}

/* —— 7.2 差在哪 —— */
body[data-xv4="1"] .xs-why-row{padding:2.8mm 4mm!important}
body[data-xv4="1"] .xs-why-k{font-size:9.8pt!important}
body[data-xv4="1"] .xs-why-v{font-size:8.2pt!important;line-height:1.78!important;text-wrap:pretty!important}

/* —— 7.4 六维白话 → 3×2 卡片 —— */
body[data-xv4="1"] .xs-six{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .xs-six > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .xs-six-card{display:flex!important;flex-direction:column!important;gap:1mm!important;
  min-width:0!important;padding:3.2mm 3.8mm!important;background:#fff!important;border:0!important;
  border-top:1.8pt solid var(--line2)!important}
body[data-xv4="1"] .xs-six-no{font-family:var(--num)!important;font-size:6.4pt!important;font-weight:700!important;
  letter-spacing:.06em!important;color:var(--faint)!important}
body[data-xv4="1"] .xs-six-dim{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;letter-spacing:.05em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body[data-xv4="1"] .xs-six-main{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
  font-weight:600!important;line-height:1.76!important;color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .xs-six-evi{margin-top:auto!important;padding-top:1mm!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:7pt!important;font-weight:600!important;line-height:1.62!important;color:var(--muted)!important}

/* —— 9.1 能断到的时间 → 时间窗谱（2×2，未给降灰） —— */
body[data-xv4="1"] .xs-times{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .xs-times > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .xs-tm{display:flex!important;flex-direction:column!important;gap:1.2mm!important;
  padding:3.2mm 3.8mm!important;background:#fff!important;border:0!important;
  border-top:1.8pt solid var(--jade-deep)!important}
body[data-xv4="1"] .xs-tm.off{border-top-color:var(--line2)!important;background:#FCFBF8!important}
body[data-xv4="1"] .xs-tm header{padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .xs-tm header b{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important}
body[data-xv4="1"] .xs-tm-val{padding:1.2mm 0 .6mm!important;font-family:var(--serif)!important;
  font-size:9.4pt!important;font-weight:700!important;line-height:1.68!important;color:var(--ink)!important}
body[data-xv4="1"] .xs-tm.off .xs-tm-val{font-family:var(--sans)!important;font-size:8.2pt!important;
  font-weight:600!important;color:var(--muted)!important}
body[data-xv4="1"] .xs-tm-why{margin:auto 0 0!important;padding-top:1.2mm!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:7.4pt!important;line-height:1.66!important;color:var(--muted)!important}

/* —— 9.2 断不了的时间 → 止界账 —— */
body[data-xv4="1"] .xs-can-row{display:grid!important;grid-template-columns:32mm minmax(0,1fr)!important;
  gap:4mm!important;align-items:baseline!important;padding:2.8mm 4mm!important;
  border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body[data-xv4="1"] .xs-can-row:last-child{border-bottom:0!important}
body[data-xv4="1"] .xs-can-k{font-family:var(--serif)!important;font-size:9.6pt!important;
  font-weight:800!important;letter-spacing:.03em!important;color:var(--cinnabar)!important;line-height:1.6!important}
body[data-xv4="1"] .xs-can-k.dot{color:var(--fox-deep)!important;font-size:11pt!important}
body[data-xv4="1"] .xs-can-v{font-family:var(--serif)!important;font-size:8.4pt!important;
  font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important;
  text-wrap:pretty!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .xs-can-v b{color:var(--ink)!important}

/* —— 9.3 行动建议 → 三行行动帖（趋 / 修 / 观） —— */
body[data-xv4="1"] .xs-act-row{display:grid!important;grid-template-columns:20mm minmax(0,1fr)!important;
  gap:4mm!important;align-items:baseline!important;padding:3mm 4mm!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body[data-xv4="1"] .xs-act-row:last-child{border-bottom:0!important}
body[data-xv4="1"] .xs-act-k{display:inline-flex!important;align-items:center!important;
  justify-content:center!important;padding:.9mm 1mm!important;font-family:var(--serif)!important;
  font-size:9pt!important;font-weight:800!important;letter-spacing:.12em!important;line-height:1!important;
  color:#fff!important;background:var(--ink)!important;text-align:center!important}
body[data-xv4="1"] .xs-act-row.ji .xs-act-k{background:var(--jade-deep)!important}
body[data-xv4="1"] .xs-act-row.fix .xs-act-k{background:var(--fox-deep)!important}
body[data-xv4="1"] .xs-act-row.watch .xs-act-k{background:var(--ochre)!important}
body[data-xv4="1"] .xs-act-v{font-family:var(--serif)!important;font-size:8.5pt!important;
  font-weight:600!important;line-height:1.86!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .xs-act-v b{color:var(--ink)!important;font-weight:700!important}

/* —— 10.4 典籍未收录清单 —— */
body[data-xv4="1"] .xs-miss-row{padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .xs-miss-t{font-size:10.4pt!important;font-weight:800!important}
body[data-xv4="1"] .xs-miss-row .xs-mf{font-size:8pt!important;line-height:1.76!important}
body[data-xv4="1"] .xs-miss-row .xs-mf i{font-size:6pt!important;letter-spacing:.1em!important}

/* —— 风险边界 / 白话总结字数回收 —— */
body[data-xv4="1"] .xs-bound .source-p,body[data-xv4="1"] .xs-advice ~ .bh-summary .bh-lead{
  font-size:8.5pt!important;line-height:1.88!important;text-wrap:pretty!important}

@media (max-width:860px){
  body[data-xv4="1"] .xs-facts,body[data-xv4="1"] .xs-organs,body[data-xv4="1"] .xs-palaces,
  body[data-xv4="1"] .xs-pairs,body[data-xv4="1"] .xs-times{grid-template-columns:1fr!important}
  body[data-xv4="1"] .xs-santing{grid-template-columns:1fr!important}
  body[data-xv4="1"] .xs-six{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-xv4="1"] .xs-can-row{grid-template-columns:1fr!important;gap:1mm!important}
  body[data-xv4="1"] .xs-act-row{grid-template-columns:1fr!important;gap:1.6mm!important}
  body[data-xv4="1"] .xs-act-k{justify-self:flex-start!important;padding:.8mm 2mm!important}
  body[data-xv4="1"] .xs-facts .xs-f{grid-template-columns:22mm minmax(0,1fr)!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .xs-six{grid-template-columns:1fr!important}
  body[data-xv4="1"] .xs-facts .xs-f{grid-template-columns:1fr!important;gap:.6mm!important}
  body[data-xv4="1"] .xs-five .source-p.point.xv4-pt{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V4_BASE_CSS + "\n" + CSS_XS_V4
