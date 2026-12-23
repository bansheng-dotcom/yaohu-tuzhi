# -*- coding: utf-8 -*-
"""合婚 专属图鉴扩展（v2）。

统一题头 .hh-cap 与墨线框 .hh-panel；重设计两造对照盘图（hh-pan）、盘图读法三行
（hh-legend）、双方四柱全量表（hh-pillars）、两造底色（hh-notes）、六维得分表
（hh-dims）、四柱逐柱比对（hh-compare）、读表三件事（hh-reads）、盘面影响总表
（hh-impact）、口径冲突（hh-clash）、盘面解读牌（hh-pos）、经文卷宗（hh-classic /
hh-clauses / hh-checks）、吉凶总断（hh-verdict）、七级评级尺（hh-ranks）、层次精讲
（hh-why）、六维一句话（hh-six）、分歧并列（hh-argue / hh-three / hh-caveat）、
四维交叉验证（hh-cross）、确定性三档（hh-cert）、婚事窗口（hh-years）、摩擦观察点
（hh-triggers）、趋吉（hh-actions）、避凶（hh-avoid）、风险边界（hh-bound）；并清理
def-list / art-ledger / div.why / at-bands / at-actions / zw-impact / zw-six /
zw-cross / st-list / div.tb 旧壳。
"""
import re
from bs4 import BeautifulSoup
from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_foot)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 14 合婚：v2 专属图鉴（仅合婚注入） ===== */

/* —— 统一题头（.hh-cap） —— */
body .hh-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;margin:0!important;padding:2.2mm 4mm 1.6mm!important;background:var(--paper-warm)!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .hh-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .hh-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .hh-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框（.hh-panel） —— */
body .hh-panel{margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

/* —— 1.1 两造对照盘（figure.pan-card.hh-pan） —— */
body figure.pan-card.hh-pan{margin:3mm 0 4.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;box-shadow:none!important;border-radius:0!important;overflow:hidden!important}
body figure.pan-card.hh-pan .pan-cap.hh-cap{display:flex!important;align-items:baseline!important;
 justify-content:space-between!important;gap:3mm!important;margin:0!important;padding:2.4mm 4mm 1.8mm!important;
 background:var(--paper-warm)!important;color:var(--ink)!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body figure.pan-card.hh-pan .pan-cap.hh-cap::before{content:none!important;display:none!important;
 width:0!important;height:0!important;margin:0!important;background:transparent!important}
body figure.pan-card.hh-pan .pan-cap.hh-cap b{display:inline-flex!important;align-items:center!important;
 gap:1.8mm!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body figure.pan-card.hh-pan .pan-cap.hh-cap b::before{content:""!important;flex:0 0 auto!important;
 width:1.8mm!important;height:1.8mm!important;background:var(--fox)!important}
body figure.pan-card.hh-pan .pan-cap.hh-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}
body .hh-pan .cp-tbl thead th{background:var(--fox-wash)!important;border-bottom:1pt solid var(--ink)!important}
body .hh-pan .cp-tbl thead th:nth-child(2){color:var(--jade-deep)!important}
body .hh-pan .cp-tbl thead th:nth-child(3){color:var(--fox-deep)!important}
body .hh-pan .cp-tbl tbody tr.hh-pr th{color:var(--ink)!important;background:var(--paper-deep)!important}
body .hh-pan .cp-tbl tbody tr.hh-pr td{font-size:12pt!important;font-weight:700!important;letter-spacing:.06em!important}
body .hh-pan .cp-tbl tbody td.m{color:var(--jade-deep)!important}
body .hh-pan .cp-tbl tbody td.f{color:var(--fox-deep)!important}
body .hh-pan .cp-tbl tbody tr.hh-assume td{color:var(--muted)!important;font-weight:600!important}
body .hh-pan .cp-tbl tbody tr.hh-tr-info th{color:var(--muted)!important}
body .hh-pan .cp-tbl tbody tr.hh-tr-metric th{color:var(--muted)!important;font-family:var(--serif)!important;font-size:9pt!important}
body .hh-pan .cp-tbl tbody tr.hh-tr-metric td{font-size:10pt!important;font-weight:700!important}
body .hh-pan .cp-tbl tbody tr.cp-total td{background:var(--fox-soft)!important;color:var(--fox-deep)!important;
 font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;letter-spacing:.06em!important}
body figure.pan-card.hh-pan .pan-foot{display:grid!important;grid-template-columns:1fr 1fr!important;
 gap:1.6mm 6mm!important;padding:2.6mm 4mm 3mm!important;border:0!important;
 border-top:.5pt solid var(--line2)!important;background:var(--paper-warm)!important}
body figure.pan-card.hh-pan .pan-foot span{font-size:7.6pt!important;line-height:1.72!important;color:var(--muted)!important}

/* —— 1.1 盘图读法三行（hh-legend） —— */
body .hh-legend{display:flex!important;flex-direction:column!important}
body .hh-lg{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-lg:last-child{border-bottom:0!important}
body .hh-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .hh-lg-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .hh-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .hh-lg-v b{color:var(--ink)!important}

/* —— 网格型面板（hh-pillars / hh-dims / hh-compare / hh-three / hh-years / hh-clash） —— */
body .hh-pillars,body .hh-dims,body .hh-compare,body .hh-three,body .hh-years,body .hh-clash{
 margin:3mm 0 5.6mm!important;padding:3mm 4mm 3.6mm!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .hh-pillars > .hh-cap,body .hh-dims > .hh-cap,body .hh-compare > .hh-cap,
body .hh-three > .hh-cap,body .hh-years > .hh-cap,body .hh-clash > .hh-cap{
 grid-column:1/-1!important;margin:0 0 .8mm!important;padding:0 0 1.6mm!important;
 background:transparent!important;border-bottom:.5pt solid var(--line)!important}
body .hh-pillars{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:4mm 4.6mm!important}
body .hh-dims{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:4.4mm 5mm!important}
body .hh-compare{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:4.4mm 5mm!important}
body .hh-clash{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:4.4mm 6mm!important}
body .hh-three{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:4.4mm 5mm!important}
body .hh-years{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:4.4mm 3.6mm!important}
body .hh-three .hh-th-res b{color:var(--fox-deep)!important}
body .hh-three .hh-th.ji .hh-th-res b{color:var(--jade-deep)!important}
body .hh-three .hh-th.xiong .hh-th-res b{color:var(--cinnabar)!important}
body .hh-argue > .hh-three > .hh-cap{padding:0 0 1.4mm!important;background:transparent!important;border-bottom:.5pt dotted var(--line2)!important}
body .hh-argue > .hh-three > .hh-cap b{font-size:8.8pt!important;letter-spacing:.08em!important;color:var(--muted)!important}
body .hh-argue > .hh-three > .hh-cap b::before{background:var(--fox-deep)!important}

/* —— 1.2 两造底色（hh-notes） —— */
body .hh-notes{display:flex!important;flex-direction:column!important}
body .hh-nt{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:baseline!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-nt:last-child{border-bottom:0!important}
body .hh-nt-k{font-family:var(--sans)!important;font-size:7pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--fox-deep)!important;line-height:1.9!important}
body .hh-nt-v{font-family:var(--serif)!important;font-size:8.9pt!important;font-weight:600!important;
 line-height:1.8!important;color:var(--ink2)!important}
body .hh-nt-v b{color:var(--ink)!important}

/* —— 1.4 读表三件事（hh-reads） —— */
body .hh-reads,body .hh-why,body .hh-triggers,body .hh-clauses,
body .hh-cert{display:flex!important;flex-direction:column!important}
body .hh-rd{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;
 border-left:1.6pt solid var(--line2)!important;background:#fff!important}
body .hh-rd:last-child{border-bottom:0!important}
body .hh-rd.ji{border-left-color:var(--jade-deep)!important}
body .hh-rd.xiong{border-left-color:var(--cinnabar)!important}
body .hh-rd-no{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;letter-spacing:.04em!important;line-height:1.9!important}
body .hh-rd-t{display:block!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.55!important;margin-bottom:.8mm!important}
body .hh-rd.ji .hh-rd-t{color:var(--jade-deep)!important}
body .hh-rd.xiong .hh-rd-t{color:var(--cinnabar)!important}
body .hh-rd-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}
body .hh-rd-v b{color:var(--ink)!important}

/* —— 1.5 盘面影响总表（hh-impact） —— */
body .hh-impact{display:flex!important;flex-direction:column!important;padding:0!important}
body .hh-iw-spectrum{padding:3.4mm 4mm 3.2mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-warm)!important}
body .hh-iw-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;margin-bottom:2mm!important}
body .hh-iw-top b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.06em!important}
body .hh-iw-top span{font-size:6.6pt!important;color:var(--muted)!important;letter-spacing:.04em!important}
body .hh-iw-bar{display:flex!important;height:2.6mm!important;gap:.5pt!important;background:var(--line2)!important}
body .hh-iw-bar i{display:block!important;height:100%!important}
body .hh-iw-bar i.foxt,body .hh-iw-legend i.foxt{background:var(--fox-deep)!important}
body .hh-iw-bar i.jade,body .hh-iw-legend i.jade{background:var(--jade-deep)!important}
body .hh-iw-bar i.blue,body .hh-iw-legend i.blue{background:var(--blue)!important}
body .hh-iw-bar i.mute,body .hh-iw-legend i.mute{background:var(--faint)!important}
body .hh-iw-legend{display:flex!important;flex-wrap:wrap!important;gap:1.4mm 4mm!important;margin-top:2mm!important;font-size:6.6pt!important;color:var(--muted)!important;letter-spacing:.04em!important}
body .hh-iw-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .hh-iw-legend i{width:1.4mm!important;height:1.4mm!important;display:inline-block!important}
body .hh-iw-legend b{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;color:var(--ink)!important}
body .hh-iw-group{display:block!important}
body .hh-iw-ghead{display:flex!important;align-items:center!important;gap:2mm!important;padding:2.2mm 4mm 1.8mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper-deep)!important}
body .hh-iw-ghead b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.08em!important}
body .hh-iw-ghead span{font-size:6pt!important;color:var(--muted)!important;letter-spacing:.12em!important}
body .hh-iw-grid{display:grid!important;grid-template-columns:1fr 1fr!important}
body .hh-iw-card{--zc:var(--fox-deep);--zcs:var(--fox-wash);display:flex!important;flex-direction:column!important;gap:.7mm!important;
 min-width:0!important;padding:2.8mm 4mm 3mm!important;border-right:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-iw-card:nth-child(2n){border-right:0!important}
body .hh-iw-card.foxt{--zc:var(--fox-deep);--zcs:var(--fox-wash)}
body .hh-iw-card.jade{--zc:var(--jade-deep);--zcs:var(--jade-wash)}
body .hh-iw-card.blue{--zc:var(--blue);--zcs:var(--blue-soft)}
body .hh-iw-card.mute{--zc:var(--muted);--zcs:var(--paper-deep)}
body .hh-iw-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .hh-iw-no{font-family:var(--num)!important;font-size:6.4pt!important;font-weight:600!important;color:var(--faint)!important;letter-spacing:.04em!important}
body .hh-iw-tag{display:inline-flex!important;align-items:center!important;gap:1mm!important;margin-left:auto!important;
 padding:.2mm 1.3mm!important;border:.5pt solid var(--zc)!important;background:var(--zcs)!important;color:var(--zc)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.1em!important}
body .hh-iw-tag::before{content:""!important;width:1.1mm!important;height:1.1mm!important;background:var(--zc)!important}
body .hh-iw-card h5{margin:0!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .hh-iw-val{font-size:7.6pt!important;line-height:1.7!important;color:var(--muted)!important;font-weight:500!important}
body .hh-iw-val b{color:var(--ink2)!important}
body .hh-iw-desc{margin:.6mm 0 0!important;font-size:8.4pt!important;line-height:1.76!important;color:var(--ink2)!important}
body details.imp-more{border:0!important;border-top:.5pt dotted var(--line2)!important;background:transparent!important;padding:2mm 0!important}
body details.imp-more summary{font-family:var(--sans)!important;font-size:7.6pt!important;letter-spacing:.06em!important;color:var(--fox-deep)!important}
body details.imp-more > .hh-impact{margin:2.4mm 0 0!important}

/* —— 2.x 盘面解读牌（hh-pos） / 4.1 总断（hh-verdict） / 6.x 五件套（hh-suite） —— */
body .hh-pos > .verdict-card,body .hh-verdict > .verdict-card,body .hh-suite > .verdict-card{
 margin:0!important;border:0!important;background:#fff!important;box-shadow:none!important}
body .hh-pos > .verdict-card .vc-head,body .hh-verdict > .verdict-card .vc-head,body .hh-suite > .verdict-card .vc-head{
 padding:3.2mm 4mm 2.6mm!important}
body .hh-pos > .verdict-card .vc-body,body .hh-verdict > .verdict-card .vc-body,body .hh-suite > .verdict-card .vc-body{
 padding:0 4mm!important}
body .hh-pos > .source-p.point,body .hh-suite > .source-p.point{
 margin:0!important;padding:2.8mm 4mm!important;border-bottom:0!important;border-top:.5pt dotted var(--line2)!important}
body .hh-pos.hh-panel .verdict-card .vc-conclusion,body .hh-suite.hh-panel .verdict-card .vc-conclusion,body .hh-verdict.hh-panel .verdict-card .vc-conclusion{
 font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;line-height:1.86!important;color:var(--ink)!important}

/* —— 3.x 经文卷宗（hh-classic） —— */
body .hh-classic{display:flex!important;flex-direction:column!important}
body .hh-classic.hh-panel > blockquote.quote.art-quote{margin:0!important;padding:4mm 4.4mm 3.8mm 9.4mm!important;
 border:0!important;border-bottom:.5pt solid var(--line2)!important;background:var(--paper-warm)!important;box-shadow:none!important}
body .hh-classic.hh-panel > blockquote.quote.art-quote::before{top:4mm!important}
body .hh-classic.hh-panel > blockquote.quote.art-note-line{margin:0!important;padding:2.8mm 4mm 2.8mm 5.2mm!important;
 border:0!important;border-bottom:.5pt solid var(--line2)!important;background:var(--paper-deep)!important;box-shadow:none!important}
body .hh-classic.hh-panel > p.grp-label{margin:3.8mm 4mm 1.6mm!important;padding:0!important}
body .hh-classic.hh-panel > p.grp-label::before{border-radius:0!important;width:1.6mm!important;height:1.6mm!important}
body .hh-classic.hh-panel .gloss{margin:0 4mm 3.6mm!important;border-top:1pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .hh-classic.hh-panel > .hh-clauses,body .hh-classic.hh-panel > .hh-checks{
 margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line2)!important}
body .hh-classic.hh-panel > .source-p.point{margin:0!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt dotted var(--line2)!important}
body .hh-classic.hh-panel > p.source-p:not(.point){margin:0!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}
body .hh-classic.hh-panel > .verdict-card{margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important;
 background:#fff!important;box-shadow:none!important}
body .hh-classic.hh-panel > .verdict-card .vc-head{padding:3mm 4mm 2.4mm!important;background:var(--paper-warm)!important}
body .hh-classic.hh-panel > .verdict-card .vc-body{padding:0 4mm!important}
body .hh-classic.hh-panel > .verdict-card:last-child{border-bottom:0!important}

/* —— 3.7 逐句白话 · 条文卷（hh-clauses） —— */
body .hh-clr{display:grid!important;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr)!important;gap:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-clr:last-child{border-bottom:0!important}
body .hh-clr-q{margin:0!important;padding:2.8mm 4mm!important;border-right:.5pt solid var(--line)!important;
 background:#fff!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:600!important;
 line-height:1.86!important;color:var(--ink)!important}
body .hh-clr-q::before{content:"原句"!important;display:block!important;margin-bottom:1.2mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--fox-deep)!important}
body .hh-clr-a{margin:0!important;padding:2.8mm 4mm!important;background:var(--paper-warm)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.86!important;color:var(--ink2)!important}
body .hh-clr-a::before{content:"白话"!important;display:block!important;margin-bottom:1.2mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--jade-deep)!important}
body .hh-clr-a b{color:var(--ink)!important}
body .hh-clr.no-quote{grid-template-columns:1fr!important}
body .hh-clr.no-quote .hh-clr-a{border-right:0!important;background:#fff!important}

/* —— 3.9 条件逐条核（hh-checks） —— */
body .hh-checks{display:flex!important;flex-direction:column!important}
body .hh-checks-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important}
body .hh-ck{display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 4mm 3.2mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-ck:nth-child(odd){border-right:.5pt solid var(--line)!important}
body .hh-ck header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.4mm!important;margin-bottom:1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .hh-ck-k{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.08em!important;line-height:1.4!important}
body .hh-ck-stamp{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:700!important;letter-spacing:.1em!important;
 padding:.15mm 1.4mm!important;border:.5pt solid var(--cinnabar)!important;color:var(--cinnabar)!important;white-space:nowrap!important}
body .hh-ck-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.8!important;color:var(--ink2)!important}
body .hh-ck-v b{color:var(--ink)!important}

/* —— 4.2 七级评级 · 分带尺（hh-ranks） —— */
body .hh-ranks{display:flex!important;flex-direction:column!important}
body .hh-rk-top{display:flex!important;align-items:baseline!important;gap:3mm!important;
 padding:3.2mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-rk-top span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--faint)!important}
body .hh-rk-top b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important;letter-spacing:.04em!important}
body .hh-rk-top em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:18pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1!important}
body .hh-rk-top em i{font-style:normal!important;font-family:var(--sans)!important;font-size:7pt!important;
 font-weight:700!important;color:var(--muted)!important;margin-left:.6mm!important}
body .hh-rk-list{display:flex!important;flex-direction:column!important}
body .hh-rk{display:grid!important;grid-template-columns:22mm 20mm minmax(0,1fr) auto!important;gap:0 4mm!important;
 align-items:baseline!important;padding:2.2mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-rk:last-child{border-bottom:0!important}
body .hh-rk-name{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 color:var(--muted)!important;line-height:1.5!important}
body .hh-rk-band{font-family:var(--num)!important;font-size:7.6pt!important;font-weight:600!important;
 color:var(--muted)!important;letter-spacing:.02em!important;white-space:nowrap!important}
body .hh-rk-crit{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.66!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .hh-rk-crit b{color:var(--ink)!important}
body .hh-rk.current{background:var(--fox-wash)!important;border-left:1.6pt solid var(--fox-deep)!important;padding-left:3.2mm!important}
body .hh-rk.current .hh-rk-name{color:var(--fox-deep)!important}
body .hh-rk.current .hh-rk-band{color:var(--ink)!important}
body .hh-rk-cur{font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--fox-deep)!important;
 border:.5pt solid var(--fox-deep)!important;background:#fff!important;padding:.15mm 1.4mm!important;white-space:nowrap!important}

/* —— 4.2 层次精讲（hh-why） —— */
body .hh-wh{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;
 border-left:1.6pt solid var(--line2)!important;background:#fff!important}
body .hh-wh:last-child{border-bottom:0!important}
body .hh-wh.up{border-left-color:var(--ochre)!important}
body .hh-wh.down{border-left-color:var(--jade-deep)!important}
body .hh-wh-no{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;letter-spacing:.04em!important;line-height:1.9!important}
body .hh-wh-t{display:block!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.55!important;margin-bottom:.8mm!important}
body .hh-wh.up .hh-wh-t{color:var(--ochre)!important}
body .hh-wh.down .hh-wh-t{color:var(--jade-deep)!important}
body .hh-wh-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}
body .hh-wh-v b{color:var(--ink)!important}

/* —— 4.3 六维一句话（hh-six） —— */
body .hh-six{display:flex!important;flex-direction:column!important}
body .hh-sx-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important}
body .hh-sx{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;gap:0 2.4mm!important;
 align-items:baseline!important;min-width:0!important;padding:2.8mm 4mm 2.6mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-sx:nth-child(odd){border-right:.5pt solid var(--line)!important}
body .hh-sx-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;letter-spacing:.04em!important;grid-row:1/4!important}
body .hh-sx-dim{grid-column:2!important;font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:700!important;color:var(--ink)!important;letter-spacing:.06em!important;line-height:1.4!important}
body .hh-sx-main{grid-column:2!important;margin:0!important;font-family:var(--serif)!important;
 font-size:9pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink)!important}
body .hh-sx-evi{grid-column:2!important;display:block!important;margin-top:1mm!important;padding-top:1mm!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;font-size:7.4pt!important;
 line-height:1.66!important;color:var(--muted)!important}

/* —— 5.x 分歧并列（hh-argue）与两难之辨（hh-caveat） —— */
body .hh-argue > .verdict-card{margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important;
 background:#fff!important;box-shadow:none!important}
body .hh-argue > .verdict-card:first-child{border-top:0!important}
body .hh-argue > .verdict-card .vc-head{padding:3mm 4mm 2.4mm!important}
body .hh-argue > .verdict-card .vc-body{padding:0 4mm!important}
body .hh-argue > .hh-three{margin:0!important;border:0!important;
 padding:3mm 4mm 3.6mm!important;background:#fff!important}
body .hh-argue > .hh-caveat{margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .hh-argue > .source-p.point{margin:0!important;padding:2.8mm 4mm!important;border-bottom:0!important}
body .hh-caveat{display:flex!important;flex-direction:column!important}
body .hh-cv{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important}
body .hh-cv-item{min-width:0!important;padding:3mm 4mm 3.2mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .hh-cv-item.up{border-right:.5pt solid var(--line)!important}
body .hh-cv-item header{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
 padding-bottom:1.2mm!important;margin-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .hh-cv-item header b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.5!important}
body .hh-cv-item header b::before{content:""!important;display:inline-block!important;width:1.6mm!important;
 height:1.6mm!important;margin-right:1.8mm!important;background:var(--fox)!important}
body .hh-cv-item p{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important}
body .hh-cv-item p b{color:var(--ink)!important}

/* —— 确定性标注：四维交叉验证（hh-cross） / 三档自评（hh-cert） —— */
body .hh-cross{display:flex!important;flex-direction:column!important}
body .hh-xc-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important}
body .hh-xc{min-width:0!important;padding:3mm 4mm 3.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-xc:nth-child(odd){border-right:.5pt solid var(--line)!important}
body .hh-xc-h{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:1mm 2.4mm!important;
 padding-bottom:1.6mm!important;margin-bottom:1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .hh-xc-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;color:var(--faint)!important;letter-spacing:.04em!important}
body .hh-xc-h b{font-family:var(--serif)!important;font-size:11.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .hh-xc-verdict{font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;padding:.15mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .hh-xc.ok .hh-xc-verdict{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .hh-xc.mid .hh-xc-verdict{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .hh-xc.bad .hh-xc-verdict{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .hh-xc-note{margin-left:auto!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;color:var(--ink)!important}
body .hh-xc-lane{display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;gap:0 2.4mm!important;
 align-items:baseline!important;padding:1.3mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
body .hh-xc-lane:last-child{border-bottom:0!important}
body .hh-xc-lane i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .hh-xc-lane span{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .hh-cert{display:flex!important;flex-direction:column!important}
body .hh-ct-row{display:grid!important;grid-template-columns:16mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-ct-row:last-child{border-bottom:0!important}
body .hh-ct-row.warn{background:var(--ochre-soft)!important}
body .hh-ct-row.bad{background:var(--cin-wash)!important}
body .hh-ct-i{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 padding:.3mm 1.2mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.6!important}
body .hh-ct-row.ok .hh-ct-i{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .hh-ct-row.warn .hh-ct-i{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .hh-ct-row.bad .hh-ct-i{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .hh-ct-row p{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important}
body .hh-ct-row p b{color:var(--ink)!important}

/* —— 8.2 摩擦观察点（hh-triggers） —— */
body .hh-tg{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hh-tg:last-child{border-bottom:0!important}
body .hh-tg-no{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;
 color:var(--cinnabar)!important;letter-spacing:.04em!important;line-height:1.9!important}
body .hh-tg-t{display:block!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.55!important;margin-bottom:.8mm!important}
body .hh-tg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}
body .hh-tg-v b{color:var(--ink)!important}

/* —— 9.1 趋吉 / 9.2 避凶：金标双翼行动盘（.art-board 见 GOLD_UI_CSS；hh-actions / hh-avoid 仅作附加根类） —— */

/* —— 空白格清零：真修布局，不留占位格 —— */
/* 盘面影响总表：10 卡 / 7 卡 / 5 卡 / 3 卡 → 两列时末行奇数项拉满整行 */
body .hh-impact .hh-iw-grid{display:flex!important;flex-wrap:wrap!important}
body .hh-impact .hh-iw-card{flex:1 1 50%!important;min-width:0!important}
body .hh-impact .hh-iw-card:last-child:nth-child(odd){border-right:0!important}
/* 六维得分表：合计行整行铺满 */
body .hh-dims .hh-total{grid-column:1/-1!important}
/* 卡片内部：底栏沉底对齐，消掉不等高留白 */
body .hh-dims .hh-dim p{margin-top:auto!important}
body .hh-xc{display:flex!important;flex-direction:column!important}
body .hh-xc-lanes{margin-top:auto!important}
/* 目录：13 项两列 → 末项整行铺满 */
body .art-toc-list > .art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 术语小抄（保留共享 at-gloss，只加题头） —— */
body .at-gloss{border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;
 border-left:.5pt solid var(--line2)!important;border-right:.5pt solid var(--line2)!important;background:#fff!important}
body .at-gloss .atg-item{padding:2.6mm 4mm!important}

@media screen and (max-width:760px){
 body .hh-pillars{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .hh-dims,body .hh-compare,body .hh-three,body .hh-clash{grid-template-columns:1fr!important}
 body .hh-years{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .hh-years > .hh-yr:last-of-type:nth-of-type(odd){grid-column:1/-1!important}
 body .hh-sx-grid,body .hh-xc-grid,body .hh-cv,body .hh-checks-grid{grid-template-columns:1fr!important}
 body .hh-sx:nth-child(odd),body .hh-xc:nth-child(odd),body .hh-ck:nth-child(odd),body .hh-cv-item.up{border-right:0!important}
 body .hh-clr{grid-template-columns:1fr!important}
 body .hh-clr-q{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body figure.pan-card.hh-pan .pan-foot{grid-template-columns:1fr!important}
 body .hh-impact .hh-iw-card{flex:1 1 100%!important;border-right:0!important}
 body .hh-rd,body .hh-nt,body .hh-lg{grid-template-columns:1fr!important;gap:1mm!important}
 body .hh-rk{grid-template-columns:20mm 18mm minmax(0,1fr)!important;gap:0 3mm!important}
 body .hh-rk-cur{grid-column:3/-1!important;justify-self:start!important;margin-top:1mm!important}
 body .hh-rk-top b{font-size:18pt!important}
 body .hh-cap{flex-wrap:wrap!important;gap:1mm 3mm!important}
}
"""

_IMP_RENAME = {
    "zwi-spectrum": "hh-iw-spectrum", "zwi-spec-top": "hh-iw-top",
    "zwi-bar": "hh-iw-bar", "zwi-legend": "hh-iw-legend",
    "zwi-group": "hh-iw-group", "zwi-group-h": "hh-iw-ghead",
    "zwi-grid": "hh-iw-grid", "zwi-card": "hh-iw-card",
    "zwi-no": "hh-iw-no", "zwi-tag": "hh-iw-tag",
    "zwi-val": "hh-iw-val", "zwi-desc": "hh-iw-desc",
}


def _add(el, *names):
    if el is None:
        return
    cls = list(el.get("class") or [])
    for n in names:
        if n not in cls:
            cls.append(n)
    el["class"] = cls


def _h3_head(h3):
    t = h3.select_one(".h3-t")
    if t is not None and txt(t):
        return txt(t)
    return re.sub(r"^\d+(?:\.\d+)?\s*", "", txt(h3)).strip()


def _sibs(h3):
    out = []
    s = h3.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        out.append(s)
        s = s.find_next_sibling()
    return out


def _dl_rows(dl):
    rows = []
    for r in dl.select(".def-row"):
        k_el = r.select_one(".def-k")
        k = txt(k_el)
        dot = k_el is not None and "dot" in (k_el.get("class") or [])
        head = "def-head" in (r.get("class") or [])
        v_el = r.select_one(".def-v")
        vh = inner(v_el) if v_el is not None else ""
        rows.append((k, dot, head, vh))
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
        if not body:
            main_el = li.select_one(".art-li-main")
            body = inner(main_el) if main_el is not None else ""
        items.append({"tone": tone, "no": no, "tag": tag, "title": title, "body": body})
    return items


# ---------------------------------------------------------------- 盘面事实

def _pan(soup):
    fig = soup.select_one("figure.pan-card")
    if fig is None:
        return None
    _add(fig, "hh-pan")
    tbl = fig.select_one("table.cp-tbl")
    male, female = [], []
    if tbl is not None:
        rows = tbl.select("tbody tr")
        for i, tr in enumerate(rows):
            if i < 4:
                _add(tr, "hh-pr")
            elif i < 7:
                _add(tr, "hh-tr-info")
            elif i < 9:
                _add(tr, "hh-tr-metric")
            th = tr.find("th")
            if i < 3:
                tds = tr.find_all("td")
                if len(tds) >= 2:
                    male.append(txt(tds[0]))
                    female.append(txt(tds[1]))
            if th is not None and txt(th).startswith("时"):
                _add(tr, "hh-assume")
    capel = fig.find("figcaption", class_="pan-cap")
    if capel is not None:
        title = txt(capel) or "两造对照"
        if male and female:
            sub = "男 " + " ".join(male) + " × 女 " + " ".join(female) + " —— 左男右女 · 年→月→日→时逐柱对看 · 时柱假定"
        else:
            sub = "左男右女 · 年→月→日→时逐柱对看"
        capel.clear()
        capel["class"] = ["pan-cap", "hh-cap"]
        for ch in list(BeautifulSoup(
                f'<b>{esc(title)}</b><span>{esc(sub)}</span>', "html.parser").contents):
            capel.append(ch)
    return fig


def _legend(soup, fig):
    dl = None
    if fig is not None:
        s = fig.find_next_sibling()
        while s is not None and s.name not in ("h2", "h3"):
            if s.name == "div" and "def-list" in (s.get("class") or []):
                dl = s
                break
            s = s.find_next_sibling()
    if dl is None:
        return
    cards = []
    for k, _dot, _head, vh in _dl_rows(dl):
        if not (k or vh):
            continue
        if k == "读法":
            # 去掉对「网页图版 / 上列盘图为骨架」的媒介自述，只留读图方法；版式导览由代码统一生成
            lead = re.sub(r"\s*<b>\s*网页图版[\s\S]*?(?:。|$)", "", vh or "").strip()
            lead = re.sub(r"\s*网页图版[\s\S]*?(?:。|$)", "", lead).strip()
            if not lead:
                lead = vh or ""
            nav = [
                ("两造", "左男（青玉）· 右女（狐橙），各列年、月、日、时四柱"),
                ("中轴", "「合 · 逐柱对看」；时柱标「假」为假定"),
                ("对看", "日主 / 生肖 / 纳音三行；六维六格（青玉助、朱砂磨、墨灰平）"),
                ("底栏", "综合评定与六维计数"),
            ]
            nav_html = "".join(
                f'<div><i>{esc(a)}</i><span>{esc(b)}</span></div>' for a, b in nav)
            cards.append(
                f'<article class="hh-lg hh5-lg hh5-lg--read">'
                f'<span class="hh-lg-k">{esc(k)}</span>'
                f'<div class="hh-lg-v hh5-lg-v"><p class="hh5-lg-lead">{lead}</p>'
                f'<div class="hh5-lg-nav">{nav_html}</div></div></article>')
        elif k == "符号":
            m = re.match(r"^\s*[（(]?([^（）()：:＝=]{1,4})[）)]?\s*[：:＝=]\s*", vh or "")
            sym = m.group(1).strip() if m else ""
            body = (vh or "")[m.end():] if m else (vh or "")
            body = re.sub(r"<code>([^<]+)</code>", r"\1", body)
            sents = [x.strip() for x in re.split(r"(?<=。)", body) if x.strip()]
            body_html = ("".join(f'<span class="hh5-lg-sent">{x}</span>' for x in sents)
                         if len(sents) > 1 else body)
            cards.append(
                f'<article class="hh-lg hh5-lg hh5-lg--sym">'
                f'<span class="hh-lg-k">{esc(k)}</span>'
                f'<div class="hh-lg-v hh5-lg-v"><span class="hh5-lg-sym">{esc(sym or "假")}</span>'
                f'<p class="hh5-lg-symtext">{body_html}</p></div></article>')
        else:
            cards.append(f'<article class="hh-lg hh5-lg"><span class="hh-lg-k">{esc(k)}</span>'
                         f'<p class="hh-lg-v">{vh}</p></article>')
    keys = [
        ("年柱", "主两家出身"),
        ("月柱", "主父母与外部环境"),
        ("日柱", "即夫妻宫，主二人本体"),
        ("六维", "生肖 · 日主五行 · 夫妻宫 · 纳音 · 四柱全盘 · 用神互补"),
    ]
    keys_html = "".join(f'<div><i>{esc(a)}</i><span>{esc(b)}</span></div>' for a, b in keys)
    cards.append(
        f'<article class="hh-lg hh5-lg hh5-lg--key">'
        f'<span class="hh-lg-k">本术要点</span>'
        f'<div class="hh-lg-v hh5-lg-v"><div class="hh5-lg-keys">{keys_html}</div></div></article>')
    new = soup_of('<div class="hh-legend hh-panel"><div class="hh-cap"><b>盘图读法</b>'
                  '<span>读图三则 —— 怎么读 · 符号 · 要点</span></div>'
                  + "".join(cards) + "</div>")
    dl.replace_with(new)


def _caps(soup):
    for sel, title, sub in [
        (".hh-pillars", "双方四柱全量表",
         "年 · 月 · 日 · 时 —— 左男（青玉）· 右女（狐橙）· 下附十神"),
        (".hh-dims", "六维得分表",
         "生肖 · 日主五行 · 夫妻宫 · 纳音 · 四柱全盘 · 用神互补 —— 盘面原值，一分不改"),
        (".hh-compare", "四柱逐柱比对",
         "年 · 月 · 日 逐格比 —— 干关系 / 支关系 / 该柱分（时柱假定，降级不比）"),
        (".hh-clash", "盘面内部的口径冲突",
         "先摊开四处冲突 —— 一边说 / 另一边说 / 本报告处理（详见 ⑤ 分歧并列）"),
        (".hh-three", "三法并列",
         "生肖法 / 日主法 / 四柱全盘法 —— 三者结论不一致，并列摊开"),
    ]:
        el = soup.select_one(sel)
        if el is None:
            continue
        cap(el, title, sub, "hh-cap")
    yr = soup.select_one(".hh-years")
    if yr is not None:
        ys = [txt(h.find("b")) for h in yr.select(".hh-yr header") if h.find("b") is not None]
        ys = [y for y in ys if re.match(r"^\d{4}$", y)]
        span = f"{ys[0]}–{ys[-1]}" if len(ys) >= 2 else ""
        title = f"婚事窗口 · {span}" if span else "婚事窗口"
        cap(yr, title,
            "按双方喜忌取 —— 逐年合看男（青玉）/ 女（狐橙）喜忌与观察点（只作窗口，不承诺日期）",
            "hh-cap")
    for b in soup.select(".hh-three .hh-th header > b"):
        if b.find("b") is not None:
            b.string = txt(b)
    gl = soup.select_one(".at-gloss")
    if gl is not None:
        cap(gl, "术语小抄", "术语 · 白话释义 · 本盘落点 —— 先懂词，再读盘", "hh-cap")


def _bounds(soup):
    for dl in list(soup.select("div.def-list.bound")):
        rows = _dl_rows(dl)
        if not rows:
            continue
        inner_html = []
        for k, dot, head, vh in rows:
            if head:
                inner_html.append(f'<div class="hh-bd-head"><b>{esc(k)}</b></div>')
                continue
            if dot:
                inner_html.append(f'<div class="hh-bd-dot"><i>·</i><div class="hh-bd-v">{vh}</div></div>')
                continue
            tone = ""
            if "免责" in k:
                tone = " oath"
            elif "缺口" in k or "已知分歧" in k:
                tone = " gap"
            inner_html.append(f'<div class="hh-bd-row{tone}"><span class="hh-bd-k">{esc(k)}</span>'
                              f'<div class="hh-bd-v">{vh}</div></div>')
        new = soup_of('<div class="hh-bound hh-panel"><div class="hh-cap"><b>风险边界 · 本盘边界</b>'
                      '<span>只记录什么 · 判断停在哪 · 已知分歧与缺口 · 免责</span></div>'
                      + "".join(inner_html) + "</div>")
        dl.replace_with(new)


def _def_lists(soup):
    for dl in list(soup.select("div.def-list")):
        if "bound" in (dl.get("class") or []):
            continue
        h3 = dl.find_previous("h3")
        ht = txt(h3) if h3 is not None else ""
        rows = _dl_rows(dl)
        if not rows:
            continue
        if re.match(r"^1\.2(?!\d)", ht):
            items = "".join(
                f'<div class="hh-nt"><span class="hh-nt-k">{esc(k)}</span>'
                f'<p class="hh-nt-v">{vh}</p></div>'
                for k, dot, head, vh in rows if k or vh)
            if items:
                new = soup_of('<div class="hh-notes hh-panel"><div class="hh-cap"><b>两造底色 · 喜忌与结构</b>'
                              '<span>日主旺衰 · 喜忌 · 生肖纳音 · 关键结构 —— 从四柱直接读出的底色</span></div>'
                              + items + "</div>")
                dl.replace_with(new)
        elif re.match(r"^3\.9(?!\d)", ht):
            cards = "".join(
                f'<article class="hh-ck"><header><b class="hh-ck-k">{esc(k)}</b>'
                f'<em class="hh-ck-stamp">核条件</em></header>'
                f'<p class="hh-ck-v">{vh}</p></article>'
                for k, dot, head, vh in rows if k or vh)
            if cards:
                new = soup_of('<div class="hh-checks hh-panel"><div class="hh-cap">'
                              '<b>条件逐条核 · 两句凶名是否成立</b>'
                              '<span>男多阳刃 / 女犯伤官 —— 先核前置条件，再看经句</span></div>'
                              f'<div class="hh-checks-grid">{cards}</div></div>')
                dl.replace_with(new)


def _ledgers(soup):
    for led in list(soup.select("div.art-ledger")):
        cls = led.get("class") or []
        h3 = led.find_previous("h3")
        ht = txt(h3) if h3 is not None else ""
        items = _led_items(led)
        if not items:
            continue
        if "art-ledger--tiers" in cls:
            _to_why(led, items, ht)
        elif "art-ledger--conditions" in cls:
            _to_avoid(led, items, h3)
        elif re.match(r"^1\.4(?!\d)", ht):
            _to_reads(led, items)
        elif re.match(r"^3\.7(?!\d)", ht):
            _to_clauses(led, items)
        elif re.match(r"^8\.2(?!\d)", ht):
            _to_triggers(led, items)
        else:
            _to_reads(led, items)


def _take_grp_label(led):
    prev = led.find_previous_sibling()
    if prev is not None and prev.name == "p" and "grp-label" in (prev.get("class") or []):
        t = txt(prev)
        prev.decompose()
        return t
    return ""


def _to_reads(led, items):
    label = _take_grp_label(led)
    rows = []
    for i, it in enumerate(items, 1):
        tone = ""
        if "吉处" in it["title"]:
            tone = " ji"
        elif "凶处" in it["title"] or "自刑" in it["title"]:
            tone = " xiong"
        no = it["no"] or f"{i:02d}"
        title = it["title"] or ""
        rows.append(f'<article class="hh-rd{tone}"><span class="hh-rd-no">{esc(no)}</span>'
                    f'<div class="hh-rd-b">{f"<b class=hh-rd-t>{esc(title)}</b>" if title else ""}'
                    f'<p class="hh-rd-v">{it["body"]}</p></div></article>')
    if not rows:
        return
    title = label or "读表要点"
    new = soup_of(f'<div class="hh-reads hh-panel"><div class="hh-cap"><b>{esc(title)}</b>'
                  '<span>三柱天干 / 月柱吉处 / 日柱凶处 —— 读表先读这三条</span></div>'
                  + "".join(rows) + "</div>")
    led.replace_with(new)


def _to_clauses(led, items):
    label = _take_grp_label(led)
    rows = []
    for it in items:
        title, body = it["title"], it["body"]
        if not title and ("——" in body or "--" in body):
            idx = body.find("——")
            sep = "——"
            if idx < 0:
                idx = body.find("--")
                sep = "--"
            head = body[:idx]
            if "——" not in head and "<" not in head and head.strip().startswith(("「", "注「")):
                title, body = head.strip(), body[idx + len(sep):].strip()
        if title:
            rows.append(f'<div class="hh-clr"><p class="hh-clr-q">{esc(title)}</p>'
                        f'<p class="hh-clr-a">{body}</p></div>')
        else:
            rows.append(f'<div class="hh-clr no-quote"><p class="hh-clr-a">{body}</p></div>')
    if not rows:
        return
    title = label or "逐句白话"
    new = soup_of(f'<div class="hh-clauses hh-panel"><div class="hh-cap"><b>{esc(title)}</b>'
                  '<span>逐句对照 · 一句原文配一句白话，不跳句、不并句</span></div>'
                  + "".join(rows) + "</div>")
    led.replace_with(new)


def _to_why(led, items, ht):
    grade = ""
    m = re.search(r"七级评级[：:]\s*([^\s（(]+)", ht or "")
    if m:
        grade = m.group(1).strip()
    rows = []
    for i, it in enumerate(items, 1):
        no = it["no"] or f"{i:02d}"
        tone = ""
        if "上界" in it["title"]:
            tone = " up"
        elif "下界" in it["title"]:
            tone = " down"
        title = it["title"] or ""
        rows.append(f'<article class="hh-wh{tone}"><span class="hh-wh-no">{esc(no)}</span>'
                    f'<div class="hh-wh-b">{f"<b class=hh-wh-t>{esc(title)}</b>" if title else ""}'
                    f'<p class="hh-wh-v">{it["body"]}</p></div></article>')
    if not rows:
        return
    sub = ("评分逐项 · 上界 · 下界 · 差在哪一口气 —— 为什么落在「" + grade + "」") if grade else "评分逐项 · 上界 · 下界 · 差在哪一口气"
    new = soup_of('<div class="hh-why hh-panel"><div class="hh-cap"><b>层次精讲 · 为什么是这一档</b>'
                  f'<span>{esc(sub)}</span></div>' + "".join(rows) + "</div>")
    led.replace_with(new)


def _to_avoid(led, items, h3=None):
    """9.2 避凶 → 金标双翼行动盘（根类保留 hh-avoid，中心「避」印）。"""
    sub = ""
    if h3 is not None:
        s_el = h3.select_one(".h3-s")
        sub = txt(s_el) if s_el is not None else ""
    sub = (sub + " · 每条都对应具体结构") if sub else "每条都对应具体结构"
    lot = []
    for it in items:
        title = re.sub(r"^说明\s*", "", it["title"] or "").strip()
        body = (it["body"] or "").strip()
        if not (title or body):
            continue
        lot.append({"title": esc(title), "body": body, "note": ""})
    if not lot:
        return
    new = soup_of(board_html("hh-avoid", "bi", "避凶", sub, lot))
    if new is not None:
        led.replace_with(new)


def _to_triggers(led, items):
    rows = []
    for i, it in enumerate(items, 1):
        no = it["no"] or f"{i:02d}"
        rows.append(f'<article class="hh-tg"><span class="hh-tg-no">{esc(no)}</span>'
                    f'<div class="hh-tg-b"><b class="hh-tg-t">{esc(it["title"])}</b>'
                    f'<p class="hh-tg-v">{it["body"]}</p></div></article>')
    if not rows:
        return
    new = soup_of('<div class="hh-triggers hh-panel"><div class="hh-cap"><b>摩擦的观察点</b>'
                  '<span>按夫妻宫自刑取 —— 流月 · 流年 · 引信在谁那边（只作观察点，不承诺日期）</span></div>'
                  + "".join(rows) + "</div>")
    led.replace_with(new)


def _impact(soup):
    for imp in list(soup.select(".zw-impact")):
        in_details = imp.find_parent("details") is not None
        imp["class"] = ["hh-impact", "hh-panel"]
        for el in imp.find_all(True):
            cls = el.get("class") or []
            newc = [_IMP_RENAME.get(c, c) for c in cls]
            if newc != cls:
                el["class"] = newc
        if in_details:
            cap(imp, "盘面影响 · 细节项",
                "应期刻度 · 取象补充 · 自检记录 —— 按决定力分层", "hh-cap")
        else:
            cap(imp, "盘面影响总表",
                "全量盘面因素 · 按决定力分层 —— 决定 / 修正 / 刻度 / 取象 / 无影响", "hh-cap")


def _ranks(soup):
    for bands in list(soup.select(".at-bands")):
        h3 = bands.find_previous("h3")
        grade = ""
        if h3 is not None:
            m = re.search(r"七级评级[：:]\s*([^\s（(]+)", txt(h3))
            if m:
                grade = m.group(1).strip()
        rows = []
        cur_score = ""
        for b in bands.select(".at-band"):
            cur = "current" in (b.get("class") or [])
            name = txt(b.find("b", recursive=False)) or txt(b.find("b"))
            band = txt(b.select_one(".at-band-band"))
            crit_el = b.select_one(".at-band-crit")
            crit = inner(crit_el) if crit_el is not None else ""
            tag_el = b.select_one(".at-band-cur")
            tag = txt(tag_el) if tag_el is not None else ""
            if cur:
                m = re.search(r"([+-]?\d+(?:\.\d+)?)\s*分", tag)
                if m:
                    cur_score = m.group(1)
            cur_html = f'<em class="hh-rk-cur">{esc(tag)}</em>' if tag else ""
            rows.append(
                f'<div class="hh-rk{" current" if cur else ""}">'
                f'<b class="hh-rk-name">{esc(name)}</b>'
                f'<span class="hh-rk-band">{esc(band)}</span>'
                f'<div class="hh-rk-crit">{crit}</div>{cur_html}</div>')
        if not rows:
            continue
        top = ""
        if grade or cur_score:
            sc = f'<em>{esc(cur_score)}<i>分</i></em>' if cur_score else ""
            top = f'<div class="hh-rk-top"><span>本盘落档</span><b>{esc(grade or "—")}</b>{sc}</div>'
        sub = ("上上 → 下下 六档分带 —— 本盘落档「" + grade + "」") if grade else "上上 → 下下 六档分带 —— 本盘落档已标出"
        new = soup_of(f'<div class="hh-ranks hh-panel"><div class="hh-cap"><b>七级评级 · 分带尺</b>'
                      f'<span>{esc(sub)}</span></div>{top}'
                      f'<div class="hh-rk-list">{"".join(rows)}</div></div>')
        bands.replace_with(new)


def _six(soup):
    for six in list(soup.select("div.zw-six")):
        cards = []
        for a in six.select("article.zsx-card"):
            no = txt(a.select_one(".zsx-no"))
            dim = txt(a.select_one(".zsx-dim"))
            main_el = a.select_one(".zsx-main")
            main = inner(main_el) if main_el is not None else ""
            evi_el = a.select_one(".zsx-evi")
            evi = f'<span class="hh-sx-evi">{inner(evi_el)}</span>' if evi_el is not None else ""
            cards.append(f'<article class="hh-sx"><span class="hh-sx-no">{esc(no)}</span>'
                         f'<b class="hh-sx-dim">{esc(dim)}</b><p class="hh-sx-main">{main}</p>'
                         f'{evi}</article>')
        if not cards:
            continue
        new = soup_of('<div class="hh-six hh-panel"><div class="hh-cap"><b>六维一句话</b>'
                      '<span>每句＝结论 + 半句依据 —— 生肖 / 日主 / 夫妻宫 / 纳音 / 四柱全盘 / 用神互补</span></div>'
                      f'<div class="hh-sx-grid">{"".join(cards)}</div></div>')
        six.replace_with(new)


def _cross(soup):
    for cr in list(soup.select("div.zw-cross")):
        cards = []
        for w in cr.select(".zwc"):
            no = txt(w.select_one(".zwc-no"))
            head = w.select_one(".zwc-head")
            b_el = head.find("b") if head is not None else None
            b = txt(b_el)
            verdict = txt(w.select_one(".zwc-verdict"))
            note_el = w.select_one(".zwc-note")
            note = txt(note_el) if note_el is not None else ""
            if "冲突" in verdict:
                tone = "bad"
            elif "一致" in verdict:
                tone = "ok"
            else:
                tone = "mid"
            lanes = []
            for d in w.select(".zwc-lanes > div"):
                i_el = d.find("i")
                sp = d.find("span")
                lanes.append(f'<div class="hh-xc-lane"><i>{esc(txt(i_el))}</i>'
                             f'<span>{inner(sp) if sp is not None else ""}</span></div>')
            note_html = f'<span class="hh-xc-note">{esc(note)}</span>' if note else ""
            cards.append(
                f'<article class="hh-xc {tone}"><header class="hh-xc-h">'
                f'<span class="hh-xc-no">{esc(no)}</span><b>{esc(b)}</b>'
                f'<span class="hh-xc-verdict">{esc(verdict)}</span>{note_html}</header>'
                f'<div class="hh-xc-lanes">{"".join(lanes)}</div></article>')
        if not cards:
            continue
        new = soup_of('<div class="hh-cross hh-panel"><div class="hh-cap"><b>四维交叉验证</b>'
                      '<span>主路径 · 原文校验 · 独立评估 —— 逐项定 一致 / 分歧 / 冲突</span></div>'
                      f'<div class="hh-xc-grid">{"".join(cards)}</div></div>')
        cr.replace_with(new)


def _cert(soup):
    for st in list(soup.select("div.st-list")):
        rows = []
        for r in st.select(".st-row"):
            cls = r.get("class") or []
            if "ok" in cls:
                tone, mark = "ok", "确定"
            elif "bad" in cls:
                tone, mark = "bad", "冲突"
            else:
                tone, mark = "warn", "存疑"
            p = r.find("p")
            body = inner(p) if p is not None else ""
            rows.append(f'<div class="hh-ct-row {tone}"><span class="hh-ct-i">{mark}</span>'
                        f'<p>{body}</p></div>')
        if not rows:
            continue
        new = soup_of('<div class="hh-cert hh-panel"><div class="hh-cap"><b>确定性三档 · 自评</b>'
                      '<span>确定（可复算）· 不确定（流派分歧）· 矛盾（信号冲突）</span></div>'
                      + "".join(rows) + "</div>")
        st.replace_with(new)


def _actions(soup):
    """9.1 趋吉 → 金标双翼行动盘（根类保留 hh-actions，5 条＝2+2+extra）。"""
    for act in list(soup.select("div.at-actions")):
        h3 = act.find_previous("h3")
        s_el = h3.select_one(".h3-s") if h3 is not None else None
        sub = txt(s_el) if s_el is not None else ""
        lot = []
        for a in act.select(".ata-item"):
            main_el = a.select_one(".ata-main")
            main = inner(main_el) if main_el is not None else ""
            why_el = a.select_one(".ata-why")
            why = inner(why_el) if why_el is not None else ""
            if not (main or why):
                continue
            m = re.search(r"<b>(.*?)</b>", main, re.S)
            if m:
                title = esc(re.sub(r"<[^>]+>", "", m.group(1)).strip())
                body = re.sub(r"^[：:，,]\s*", "", main[m.end():].strip())
            else:
                title = esc(re.sub(r"<[^>]+>", "", main).strip())
                body = ""
            note = re.sub(r"<i>\s*据\s*</i>", "据 · ", why).strip()
            lot.append({"title": title, "body": body, "note": note})
        if not lot:
            continue
        new = soup_of(board_html("hh-actions", "ji", "趋吉",
                                 sub or "五条，都对着盘面来的", lot))
        if new is not None:
            act.replace_with(new)


def _summary(soup):
    """9.3 白话总结 → section.bh-summary.art-derived（保留全文与 <b>）。"""
    h3 = None
    for h in soup.find_all("h3"):
        n = h.select_one(".h3-n")
        no = txt(n) if n is not None else ""
        if not no:
            m = re.match(r"^\s*(\d+\.\d+)", txt(h))
            no = m.group(1) if m else ""
        if no == "9.3":
            h3 = h
            break
    if h3 is None:
        return
    p = None
    s = h3.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        if s.name == "p" and "source-p" in (s.get("class") or []):
            p = s
            break
        s = s.find_next_sibling()
    if p is None:
        return
    body = inner(p)
    lead, rest = body, ""
    marker = "谁都不肯先说。"
    idx = body.find(marker)
    if idx >= 0:
        cut = idx + len(marker)
        lead = body[:cut].strip()
        rest = body[cut:].strip()
    items = [rest] if rest else []
    new = soup_of(summary_html("9.3", lead, items, title="白话总结",
                               sub="给你自己看的一段", kicker="白话 · 说人话"))
    if new is not None:
        p.replace_with(new)
    h3.decompose()


def _step(soup):
    """9.4 今日可行的一小步：div.step-line 原文保留，标题对齐金标。"""
    for h in soup.find_all("h3"):
        t = h.select_one(".h3-t")
        if t is not None and txt(t) == "今天能做的一小步":
            t.string = "今日可行的一小步"


def _risk(soup):
    """风险边界 → 金标 verdict-card.art-vc-plain（根类保留 hh-bound）+ 原免责 art-note-line。"""
    for panel in list(soup.select("div.hh-bound")):
        entries = []
        for node in panel.find_all(recursive=False):
            cls = node.get("class") or []
            if "hh-cap" in cls:
                continue
            if "hh-bd-head" in cls:
                b = node.find("b")
                label = txt(b) if b is not None else txt(node)
                if label:
                    entries.append({"label": label, "text": "", "key": "default"})
                continue
            if "hh-bd-row" in cls:
                k_el = node.select_one(".hh-bd-k")
                v_el = node.select_one(".hh-bd-v")
                label = txt(k_el)
                vh = inner(v_el)
                if not (label or vh):
                    continue
                if label == "本盘边界":
                    entries.append({"label": label, "text": vh, "key": "landing"})
                elif label == "一处已知缺口":
                    entries.append({"label": label, "text": vh, "key": "counter"})
                elif label:
                    entries.append({"label": label, "text": vh, "key": "default"})
                else:
                    entries.append({"text": vh})
                continue
            if "hh-bd-dot" in cls:
                v_el = node.select_one(".hh-bd-v")
                vh = inner(v_el)
                if vh:
                    entries.append({"text": vh})
        if not entries:
            continue
        bq = None
        s = panel.find_next_sibling()
        while s is not None and s.name != "h2":
            if s.name == "blockquote" and "art-note-line" in (s.get("class") or []):
                bq = s
                break
            s = s.find_next_sibling()
        disc = inner(bq) if bq is not None else ""
        html = risk_html(entries, root_cls="hh-bound", disclaimer=disc, head="逐句落到本盘")
        for n in frag(html):
            panel.insert_before(n)
        panel.decompose()
        if bq is not None:
            bq.decompose()


def _why_div(soup):
    for why in list(soup.select("div.why")):
        rows = []
        b_top = why.find("b", recursive=False)
        p = why.find("p")
        if p is not None and p.find("b") is not None:
            title1 = txt(b_top) if b_top is not None else ""
            nodes = list(p.contents)
            idx = next((i for i, n in enumerate(nodes) if getattr(n, "name", None) == "b"), None)
            body1 = "".join(str(x) for x in nodes[:idx]).strip()
            title2 = txt(nodes[idx])
            body2 = re.sub(r"^[：:]\s*", "", "".join(str(x) for x in nodes[idx + 1:]).strip())
            if title1:
                rows.append(f'<article class="hh-cv-item up"><header><b>{esc(title1)}</b></header>'
                            f'<p>{body1}</p></article>')
            if title2:
                rows.append(f'<article class="hh-cv-item down"><header><b>{esc(title2)}</b></header>'
                            f'<p>{body2}</p></article>')
        if not rows:
            body = inner(p) if p is not None else inner(why)
            rows.append(f'<article class="hh-cv-item up"><header><b>为什么不能只取一边</b></header>'
                        f'<p>{body}</p></article>')
        new = soup_of('<div class="hh-caveat hh-panel"><div class="hh-cap"><b>两难之辨 · 为什么不能只取一边</b>'
                      '<span>并列不择一 —— 同一件事的两种读法，合并成一个数会抹掉最关键的一句</span></div>'
                      f'<div class="hh-cv">{"".join(rows)}</div></div>')
        why.replace_with(new)


def _wrap_panel(h3, cls, title, sub):
    sibs = _sibs(h3)
    if not sibs:
        return None
    wrap = soup_of(f'<section class="{cls} hh-panel"><div class="hh-cap"><b>{esc(title)}</b>'
                   f'<span>{esc(sub)}</span></div></section>')
    h3.insert_after(wrap)
    for s in sibs:
        wrap.append(s.extract())
    return wrap


def _wrap_sections(soup):
    for h3 in list(soup.find_all("h3")):
        ht = txt(h3)
        head = _h3_head(h3)
        s_el = h3.select_one(".h3-s")
        s = txt(s_el) if s_el is not None else ""
        if re.match(r"^2\.\d+", ht):
            if "——" in head:
                t, q = head.split("——", 1)
                title, sub = t.strip(), f"{q.strip()} · 术语解读 → 白话 → 落到你身上"
            else:
                title, sub = head, "术语解读 → 白话 → 落到你身上"
            _wrap_panel(h3, "hh-pos", title, sub)
        elif re.match(r"^3\.\d+", ht):
            if "——" in head:
                book, topic = head.split("——", 1)
                title = topic.strip() or head
                sub = f"{book.strip()} · 原文 → 逐句白话 → 套到本盘 → 落到你 → 什么时候算我错"
            else:
                title, sub = head, "原文 → 逐句白话 → 套到本盘"
            _wrap_panel(h3, "hh-classic", title, sub)
        elif re.match(r"^4\.1(?!\d)", ht):
            sub = (s + " —— " if s else "") + "先看结论，再看人话"
            _wrap_panel(h3, "hh-verdict", head, sub)
        elif re.match(r"^5\.\d+", ht):
            _wrap_panel(h3, "hh-argue", head,
                        "各判什么 → 本报告取谁 → 为什么 → 另一说留作什么校验")
        elif re.match(r"^6\.\d+", ht):
            _wrap_panel(h3, "hh-suite", head,
                        "五件套：结论 / 依据 / 术语解读 / 落到你身上 / 反例")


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


def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    if soup is None:
        return soup
    fig = _pan(soup)
    _legend(soup, fig)
    _caps(soup)
    _bounds(soup)
    _def_lists(soup)
    _ledgers(soup)
    _impact(soup)
    _ranks(soup)
    _six(soup)
    _cross(soup)
    _cert(soup)
    _actions(soup)
    _summary(soup)
    _step(soup)
    _risk(soup)
    _why_div(soup)
    _wrap_sections(soup)
    _unwrap_tb(soup)
    return soup


# ===== v3 典藏重设计（2026-12-20）：两造合婚双盘 + 六维分尺 + 墨印题头 =====
_HH_V3_SEAL = {
    "hh-legend": "读", "hh-pillars": "柱", "hh-notes": "底", "hh-dims": "维",
    "hh-compare": "比", "hh-reads": "读", "hh-impact": "表", "hh-clash": "撞",
    "hh-classic": "典", "hh-pos": "盘", "hh-verdict": "断", "hh-ranks": "阶",
    "hh-why": "辨", "hh-six": "六", "hh-argue": "议", "hh-caveat": "辨",
    "hh-suite": "件", "hh-cross": "校", "hh-cert": "鉴", "hh-years": "年",
    "hh-triggers": "引", "hh-actions": "趋", "hh-avoid": "避", "hh-bound": "界",
    "hh-clauses": "条", "hh-checks": "核",
}


def _hh_v3_caps(soup):
    for el in list(soup.select(".hh-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _HH_V3_SEAL:
                    seal = _HH_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "合"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _hh_split_gz(s):
    """把「庚午(假)」拆成 (干, 支, 标记)。"""
    s = re.sub(r"\s+", "", s or "")
    m = re.match(r"([甲乙丙丁戊己庚辛壬癸])([子丑寅卯辰巳午未申酉戌亥])(.*)", s)
    if m:
        return m.group(1), m.group(2), m.group(3)
    return s[:1], s[1:2], s[2:]


def _hh_score(s):
    m = re.search(r"([+＋−-]?\d+)", s or "")
    if not m:
        return None
    v = m.group(1).replace("＋", "+").replace("−", "-")
    try:
        return int(v)
    except Exception:
        return None


def _hh_v3_pan(soup):
    """1.1 两造对照 → 合婚双盘：左男右女四柱立盘 + 中轴对看 + 三行信息 + 六维分尺 + 合计。"""
    fig = soup.select_one("figure.pan-card.hh-pan")
    if fig is None or fig.get("data-hhv3") == "1":
        return
    tbl = fig.select_one("table.cp-tbl")
    if tbl is None:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "两造对照"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    pr_rows, info_rows, metric_items, total_txt = [], [], [], ""
    for tr in tbl.select("tbody tr"):
        cls = tr.get("class") or []
        if "cp-total" in cls:
            total_txt = txt(tr)
            continue
        if "hh-pr" in cls:
            tds = tr.find_all("td")
            if len(tds) >= 2:
                pr_rows.append((txt(tr.find("th")), txt(tds[0]), txt(tds[1]), "hh-assume" in cls))
        elif "hh-tr-info" in cls:
            tds = tr.find_all("td")
            if len(tds) >= 2:
                info_rows.append((txt(tr.find("th")), txt(tds[0]), txt(tds[1])))
        elif "hh-tr-metric" in cls:
            cells = [txt(c) for c in tr.find_all(["th", "td"]) if txt(c)]
            metric_items.extend(cells)
    if len(pr_rows) < 3:
        return

    def _side(kind, label, idx, seal_tone):
        cells = []
        for row in pr_rows:
            pname, mv, fv, assume = row
            gz = mv if idx == 1 else fv
            g, z, mark = _hh_split_gz(gz)
            ass = ' hhv-assume' if assume else ''
            cells.append(
                f'<div class="hhv-pillar{ass}"><span>{esc(pname)}</span>'
                f'<b><i>{esc(g)}</i><i>{esc(z)}</i></b>'
                + (f'<em>{esc(mark.strip("()（）"))}</em>' if mark.strip("()（）") else '')
                + '</div>')
        return (f'<section class="hhv-side hhv-{kind}">'
                f'<header class="hhv-sh"><i class="xv-seal xv-seal--{seal_tone}">{esc(label)}</i>'
                f'<b>{"男方四柱" if idx == 1 else "女方四柱"}</b>'
                f'<span>{"左列 · 年→月→日→时" if idx == 1 else "右列 · 年→月→日→时"}</span></header>'
                f'<div class="hhv-pillars">{"".join(cells)}</div></section>')

    mid = ('<div class="hhv-mid"><i class="xv-seal xv-seal--fox">合</i>'
           '<b>逐柱<br>对看</b><span>年 · 月 · 日 · 时</span></div>')
    info_html = ""
    if info_rows:
        rows = []
        for label, mv, fv in info_rows:
            rows.append(f'<div class="hhv-irow"><b class="m">{esc(mv)}</b>'
                        f'<i>{esc(label)}</i><b class="f">{esc(fv)}</b></div>')
        info_html = f'<div class="hhv-info">{"".join(rows)}</div>'

    chips = []
    for it in metric_items[:6]:
        m = re.match(r"^(.+?)\s*([+＋−-]?\d+)$", it.strip())
        if m:
            nm, sc = m.group(1), int(m.group(2).replace("＋", "+").replace("−", "-"))
            tone = "ji" if sc > 0 else ("xiong" if sc < 0 else "flat")
            sc_txt = ("+" + str(sc)) if sc > 0 else str(sc)
        else:
            nm, sc, tone, sc_txt = it.strip(), None, "flat", "—"
        chips.append(f'<div class="hhv-mc hhv-mc--{tone}"><i>{esc(nm)}</i>'
                     f'<b>{esc(sc_txt)}</b></div>')
    metric_html = f'<div class="hhv-metrics">{"".join(chips[:6])}</div>' if chips else ""

    total_html = ""
    if total_txt:
        tm = re.search(r"([+＋−-]?\d+)", total_txt)
        score = tm.group(1).replace("＋", "+").replace("−", "-") if tm else ""
        verdict = re.sub(r"^.*?→\s*", "", total_txt).strip()
        verdict = re.sub(r"^\s*(?:合计|总分|综合合计|四柱合计)\s*[+＋−-]?\d+(?:\.\d+)?\s*分?\s*→?\s*", "", verdict).strip()
        total_html = ('<div class="hhv-total"><span>合计</span>'
                      f'<b>{esc(score)}</b><span>分</span>'
                      f'<em>{esc(verdict or total_txt)}</em></div>')

    foot = [txt(x) for x in fig.select(".pan-foot span") if txt(x)]
    read = next((re.sub(r"^\s*读法\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*读法\s*[：:]", x)), "")
    sym = next((re.sub(r"^\s*符号\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*符号\s*[：:]", x)), "")
    foot_items = []
    if read:
        foot_items.append(("读法", read))
    if sym:
        foot_items.append(("符号", sym))
    foot_items.append(("对看图眼", "左男右女 · 同一柱位逐柱对看 · 日柱为夫妻宫"))

    new = soup_of(
        '<figure class="pan-card pn-compare hh-pan hhv-pan" data-hhv3="1">'
        f'<figcaption class="pan-cap hh-cap xv-cap"><b>{xv_seal("盘", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        f'<div class="hhv-stage">{_side("m", "男", 1, "jade")}{mid}{_side("f", "女", 2, "fox")}</div>'
        + info_html + metric_html + total_html + xv_foot(foot_items) + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _hh_v3_dims(soup):
    """1.3 六维得分表：数值分尺条 + 合计尺。"""
    root = soup.select_one(".hh-dims")
    if root is None or root.get("data-hhv3") == "1":
        return
    root["data-hhv3"] = "1"
    for art in root.select("article.hh-dim"):
        em = art.select_one("header em")
        em_t = txt(em)
        score = _hh_score(em_t)
        tone = "ji" if (score is not None and score > 0) else ("xiong" if (score is not None and score < 0) else "flat")
        art["class"] = list(dict.fromkeys((art.get("class") or []) + ["xv-cell", "hhv-dim", "hhv-dim--" + tone]))
        if art.select_one(".hhv-dmeter") is None:
            pct = 0 if score is None else min(100, int(abs(score) / 3 * 100))
            anchor = art.select_one(".hh-dim-rel") or art.find("header")
            if anchor is not None:
                bar = soup_of(f'<span class="hhv-dmeter"><u style="width:{pct}%"></u></span>')
                anchor.insert_after(bar)
    # 六维总评合计条
    tot = root.select_one(".hh-total")
    if tot is not None and "hhv-total" not in (tot.get("class") or []):
        tot["class"] = list(tot.get("class") or []) + ["hhv-total"]


def _hh_v3(soup):
    _hh_v3_pan(soup)
    _hh_v3_caps(soup)
    _hh_v3_dims(soup)


_hh_v3_prev_polish = polish


def polish(soup):
    _hh_v3_prev_polish(soup)
    _hh_v3(soup)
    _hh_v4(soup)
    _hh_v5(soup)
    return soup


CSS_HH_V3 = r"""
/* ===== 14 合婚 v3 典藏重设计：两造合婚双盘 + 六维分尺 + 墨印题头 ===== */
body figure.pan-card.hhv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .hhv-stage{display:grid!important;grid-template-columns:minmax(0,1fr) 30mm minmax(0,1fr)!important;
  gap:0!important;align-items:stretch!important;background:#fff!important}
body .hhv-side{min-width:0!important;display:flex!important;flex-direction:column!important}
body .hhv-sh{display:flex!important;align-items:center!important;flex-wrap:wrap!important;gap:1mm 2.2mm!important;
  padding:2.8mm 4mm 2.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .hhv-sh b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .hhv-sh span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
  letter-spacing:.05em!important;color:var(--muted)!important;line-height:1.5!important}
body .hhv-m .hhv-sh{border-right:0!important}
body .hhv-f .hhv-sh{background:#FFFBF7!important}
body .hhv-pillars{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important;flex:1 1 auto!important}
body .hhv-pillar{display:flex!important;flex-direction:column!important;align-items:center!important;
  gap:1.6mm!important;min-width:0!important;padding:3.6mm 1mm 3.4mm!important;background:#fff!important}
body .hhv-m .hhv-pillar{border-top:1.6pt solid var(--jade-deep)!important}
body .hhv-f .hhv-pillar{border-top:1.6pt solid var(--fox-deep)!important}
body .hhv-pillar>span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;
  letter-spacing:.22em!important;text-indent:.22em!important;color:var(--muted)!important;line-height:1.4!important}
body .hhv-pillar>b{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.2mm!important;
  font-weight:800!important;line-height:1.08!important}
body .hhv-pillar>b i{font-style:normal!important;font-family:var(--serif)!important;font-size:19pt!important;
  font-weight:800!important;line-height:1.08!important;color:var(--ink)!important}
body .hhv-m .hhv-pillar>b i:first-child{color:var(--jade-deep)!important}
body .hhv-f .hhv-pillar>b i:first-child{color:var(--fox-deep)!important}
body .hhv-pillar em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.06em!important;color:var(--ochre)!important;
  border:.5pt solid var(--ochre)!important;padding:0 1mm!important;line-height:1.5!important}
body .hhv-pillar.hhv-assume{background:#FBFAF6!important}
body .hhv-pillar.hhv-assume>b i{opacity:.72!important}
body .hhv-mid{min-width:0!important;display:flex!important;flex-direction:column!important;align-items:center!important;
  justify-content:center!important;gap:2mm!important;padding:3mm 1.4mm!important;background:#FCF9F2!important;
  border-left:.5pt solid var(--line2)!important;border-right:.5pt solid var(--line2)!important;text-align:center!important}
body .hhv-mid b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
  letter-spacing:.16em!important;line-height:1.5!important;color:var(--ink)!important}
body .hhv-mid span{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;
  letter-spacing:.1em!important;color:var(--muted)!important;line-height:3.35!important}
body .hhv-info{display:flex!important;flex-direction:column!important;border-top:.5pt solid var(--line2)!important}
body .hhv-irow{display:grid!important;grid-template-columns:minmax(0,1fr) 30mm minmax(0,1fr)!important;
  align-items:center!important;gap:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .hhv-irow:last-child{border-bottom:0!important}
body .hhv-irow b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
  line-height:1.6!important;padding:2.4mm 4mm!important;min-width:0!important;overflow-wrap:anywhere!important}
body .hhv-irow b.m{color:var(--jade-deep)!important;text-align:right!important;border-right:0!important}
body .hhv-irow b.f{color:var(--fox-deep)!important;text-align:left!important}
body .hhv-irow i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important;text-align:center!important;
  padding:2.4mm 1mm!important;background:#FCFBF8!important;align-self:stretch!important;
  display:flex!important;align-items:center!important;justify-content:center!important;
  border-left:.5pt solid var(--line2)!important;border-right:.5pt solid var(--line2)!important}
body .hhv-metrics{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important;border-top:.5pt solid var(--line2)!important}
body .hhv-mc{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.8mm!important;
  min-width:0!important;padding:2.6mm 1mm!important;background:#fff!important;border-top:1.8pt solid var(--line2)!important}
body .hhv-mc i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.4!important;
  overflow-wrap:anywhere!important;text-align:center!important}
body .hhv-mc b{font-family:var(--num)!important;font-size:13pt!important;font-weight:800!important;line-height:1.2!important;color:var(--ink)!important}
body .hhv-mc--ji{border-top-color:var(--jade-deep)!important}
body .hhv-mc--ji b{color:var(--jade-deep)!important}
body .hhv-mc--xiong{border-top-color:var(--cinnabar)!important}
body .hhv-mc--xiong b{color:var(--cinnabar)!important}
body .hhv-mc--flat{border-top-color:var(--line2)!important}
body .hhv-total{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:1.6mm!important;
  padding:3mm 4mm 3.2mm!important;background:var(--fox-wash)!important;border-top:1pt solid var(--fox-deep)!important}
body .hhv-total span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;
  letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .hhv-total b{font-family:var(--num)!important;font-size:20pt!important;font-weight:800!important;
  line-height:1!important;color:var(--fox-deep)!important}
body .hhv-total em{font-style:normal!important;margin-left:auto!important;font-family:var(--serif)!important;
  font-size:11pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--ink)!important;line-height:1.4!important}
body figure.pan-card.hhv-pan .pan-foot{display:none!important}
/* —— 六维得分卡分尺 —— */
body .hh-dims .hhv-dim{display:flex!important;flex-direction:column!important;gap:.8mm!important;
  padding:3.2mm 3.6mm 3mm!important;background:#fff!important;border:0!important;border-top:1.8pt solid var(--line2)!important;
  border-radius:0!important;box-shadow:none!important}
body .hh-dims .hhv-dim--ji{border-top-color:var(--jade-deep)!important}
body .hh-dims .hhv-dim--xiong{border-top-color:var(--cinnabar)!important}
body .hh-dims .hhv-dim header{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
  gap:2mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .hh-dims .hhv-dim header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;
  letter-spacing:.06em!important;color:var(--ink)!important;line-height:1.4!important}
body .hh-dims .hhv-dim header em{font-style:normal!important;font-family:var(--num)!important;font-size:15pt!important;
  font-weight:800!important;line-height:1!important;color:var(--ink)!important}
body .hh-dims .hhv-dim--ji header em{color:var(--jade-deep)!important}
body .hh-dims .hhv-dim--xiong header em{color:var(--cinnabar)!important}
body .hh-dims .hhv-dmeter{display:block!important;height:1.4mm!important;background:var(--paper-deep)!important;
  overflow:hidden!important;margin:1.2mm 0 .6mm!important}
body .hh-dims .hhv-dmeter u{display:block!important;height:100%!important;background:var(--line2)!important;text-decoration:none!important}
body .hh-dims .hhv-dim--ji .hhv-dmeter u{background:var(--jade-deep)!important}
body .hh-dims .hhv-dim--xiong .hhv-dmeter u{background:var(--cinnabar)!important}
body .hh-dims .hh-dim-rel{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
  line-height:1.65!important;color:var(--ink2)!important}
body .hh-dims .hhv-dim p{margin:1.2mm 0 0!important;font-family:var(--serif)!important;font-size:8pt!important;
  font-weight:600!important;line-height:1.72!important;color:var(--muted)!important}
body .hh-dims .hhv-total{grid-column:1/-1!important;display:flex!important;align-items:baseline!important;gap:2mm!important;
  padding:2.8mm 3.6mm!important;background:var(--fox-wash)!important;border-top:1pt solid var(--fox-deep)!important}
body .hh-dims .hhv-total i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important}
body .hh-dims .hhv-total b{font-family:var(--num)!important;font-size:17pt!important;font-weight:800!important;
  color:var(--fox-deep)!important;line-height:1!important}
body .hh-dims .hhv-total span{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
  color:var(--ink2)!important}
@media (max-width:860px){
  body .hhv-stage{grid-template-columns:1fr!important}
  body .hhv-mid{flex-direction:row!important;justify-content:flex-start!important;gap:2.4mm!important;
    border-left:0!important;border-right:0!important;border-top:.5pt solid var(--line2)!important;
    border-bottom:.5pt solid var(--line2)!important;padding:2.2mm 4mm!important;order:1!important}
  body .hhv-side.hhv-m{order:0!important}
  body .hhv-side.hhv-f{order:2!important}
  body .hhv-mid span{line-height:1.6!important;letter-spacing:.16em!important}
  body .hhv-info{order:3!important}
  body .hhv-metrics{order:4!important;grid-template-columns:repeat(3,minmax(0,1fr))!important}
  body .hhv-total{order:5!important}
  body .hhv-irow{grid-template-columns:1fr!important}
  body .hhv-irow b.m,body .hhv-irow b.f{text-align:left!important;padding:2mm 4mm!important}
  body .hhv-irow i{justify-content:flex-start!important;padding:1.4mm 4mm!important;border:0!important;
    border-top:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important}
  body .hh-dims{grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media (max-width:560px){
  body .hhv-pillars{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .hhv-metrics{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .hh-dims{grid-template-columns:1fr!important}
}
"""
# ===== v4 去数值化文字层 + 典藏图鉴重设计（2026-12-21） =====
_HH_GRADE = {3: "大吉", 2: "吉", 1: "小吉", 0: "平", -1: "小凶", -2: "凶", -3: "大凶"}


def _hh_grade_word(v):
    if v is None:
        return "平"
    if v >= 3:
        return "大吉"
    if v <= -3:
        return "大凶"
    return _HH_GRADE.get(v, "平")


def _hh_signed(s):
    t = (s or "").replace("＋", "+").replace("−", "-").replace("－", "-").replace(" ", "")
    m = re.search(r"[+-]?\d+", t)
    if not m:
        return None
    try:
        return int(m.group(0))
    except Exception:
        return None


def _hh_tone(v):
    if v is None:
        return "flat"
    return "ji" if v > 0 else ("xiong" if v < 0 else "flat")


_HH_WX_CHAR = {}
for _c in "甲乙寅卯":
    _HH_WX_CHAR[_c] = "wood"
for _c in "丙丁巳午":
    _HH_WX_CHAR[_c] = "fire"
for _c in "戊己辰戌丑未":
    _HH_WX_CHAR[_c] = "earth"
for _c in "庚辛申酉":
    _HH_WX_CHAR[_c] = "metal"
for _c in "壬癸亥子":
    _HH_WX_CHAR[_c] = "water"


def _hh_wx_cls(ch):
    return "hhv4-wx--" + _HH_WX_CHAR.get(ch, "none")


# —— 汉字数字（可见文字零阿拉伯数字） ——
_CN_D = "零一二三四五六七八九"
_CN_Y = "〇一二三四五六七八九"
_CN_UNIT = ("", "十", "百", "千")


def _hh_int4(n):
    out, zero = [], False
    for idx in (3, 2, 1, 0):
        d = (n // (10 ** idx)) % 10
        if d == 0:
            if out:
                zero = True
            continue
        if zero:
            out.append("零")
            zero = False
        out.append(_CN_D[d] + _CN_UNIT[idx])
    return "".join(out)


def _hh_cn_int(n):
    n = int(n)
    if n < 0:
        return "负" + _hh_cn_int(-n)
    if n == 0:
        return "零"
    if n >= 100000000:
        return "".join(_CN_Y[int(c)] for c in str(n))
    high, low = divmod(n, 10000)
    parts = []
    if high:
        parts.append(_hh_int4(high) + "万")
    if low:
        if high and low < 1000:
            parts.append("零")
        parts.append(_hh_int4(low))
    s = "".join(parts)
    if s.startswith("一十"):
        s = s[1:]
    return s


def _hh_cn_year(s):
    return "".join(_CN_Y[int(c)] for c in str(s) if c.isdigit())


def _hh_cn_val(tok):
    if "." in tok:
        a, b = tok.split(".", 1)
        return _hh_cn_int(int(a)) + "点" + "".join(_CN_D[int(c)] for c in b if c.isdigit())
    return _hh_cn_int(int(tok))


def _hh_cn_date(m):
    out = (_hh_cn_year(m.group(1)) + "年" + _hh_cn_int(int(m.group(2))) + "月"
           + _hh_cn_int(int(m.group(3))) + "日")
    if m.group(4) is not None:
        out += _hh_cn_int(int(m.group(4))) + "时" + _hh_cn_int(int(m.group(5))) + "分"
        if m.group(6) is not None:
            out += _hh_cn_int(int(m.group(6))) + "秒"
    return out


def _hh_cn_text(s):
    s = s.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    if not re.search(r"[0-9]", s):
        return s
    s = re.sub(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T]+(\d{1,2}):(\d{2})(?::(\d{2}))?)?(?!\d)",
               _hh_cn_date, s)
    s = re.sub(r"(\d{4})\s*年(?:\s*(\d{1,2})\s*月)?(?:\s*(\d{1,2})\s*日)?",
               lambda m: (_hh_cn_year(m.group(1)) + "年"
                          + ((_hh_cn_int(int(m.group(2))) + "月") if m.group(2) else "")
                          + ((_hh_cn_int(int(m.group(3))) + "日") if m.group(3) else "")), s)
    s = re.sub(r"(?<!\d)(\d{1,2}):(\d{2})(?::(\d{2}))?(?!\d)",
               lambda m: (_hh_cn_int(int(m.group(1))) + "时" + _hh_cn_int(int(m.group(2))) + "分"
                          + ((_hh_cn_int(int(m.group(3))) + "秒") if m.group(3) else "")), s)
    s = re.sub(r"(\d{4})\s*[–—\-~～至]\s*(\d{4})",
               lambda m: _hh_cn_year(m.group(1)) + "至" + _hh_cn_year(m.group(2)), s)
    s = re.sub(r"(?<![\d])(\d+(?:\.\d+)?)\s*[–—\-~～至]\s*(\d+(?:\.\d+)?)(?![\d])",
               lambda m: _hh_cn_val(m.group(1)) + "至" + _hh_cn_val(m.group(2)), s)
    s = re.sub(r"(?<!\d)(1[89]\d{2}|20\d{2})(?!\d)", lambda m: _hh_cn_year(m.group(1)), s)
    s = re.sub(r"(?<!\d)(\d{1,2})\.(\d{1,2})(?!\d)",
               lambda m: _hh_cn_int(int(m.group(1))) + "·" + _hh_cn_int(int(m.group(2))), s)
    s = re.sub(r"(\d+)\.(\d+)", lambda m: _hh_cn_val(m.group(0)), s)
    s = re.sub(r"(?<=\d)/(?=\d)", "比", s)
    s = re.sub(r"\d+", lambda m: _hh_cn_int(int(m.group(0))), s)
    s = re.sub(r"[≥>]\s*([零〇一二三四五六七八九十百千万亿]+)", r"不低于\1", s)
    s = re.sub(r"[≤<]\s*([零〇一二三四五六七八九十百千万亿]+)", r"不高于\1", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff])([ \t]+)(?=[零〇一二三四五六七八九十百千万亿])", "", s)
    s = re.sub(r"(?<=[零〇一二三四五六七八九十百千万亿])([ \t]+)(?=[\u4e00-\u9fff])", "", s)
    return s


def _hh_v5_numfmt(s):
    """v5 数字口径：年份 / 日期 / 序号保留阿拉伯数字（2026 式），只把评分数字转成语义判词。"""
    if not s:
        return s
    s = s.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    # 评分数字（出现于正文的 «26 分判弱 / 48 分判中和 / 身弱 26 分» 等）→ 定性词
    s = re.sub(r"男方\s*\d+\s*分判弱", "男方偏弱", s)
    s = re.sub(r"女方\s*\d+\s*分判中和", "女方中和", s)
    s = re.sub(r"(\d+)\s*分判弱", "偏弱", s)
    s = re.sub(r"(\d+)\s*分判中和", "中和", s)
    s = re.sub(r"(\d+)\s*分判强", "偏强", s)
    s = re.sub(r"身弱\s*\d+\s*分", "身弱", s)
    s = re.sub(r"身强\s*\d+\s*分", "身强", s)
    s = re.sub(r"中和\s*\d+\s*分", "中和", s)
    s = re.sub(r"旺衰\s*\d+\s*分", "旺衰", s)
    s = re.sub(r"总分(?:是|为|只有|仅有|仅)?\s*\d+\s*分", "综合评定", s)
    # ISO 日期 → 2026年5月15日（保留阿拉伯数字）
    s = re.sub(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)",
               lambda m: f"{m.group(1)}年{int(m.group(2))}月{int(m.group(3))}日", s)
    # 四位数年份区间保留原样（2026–2030）
    s = re.sub(r"\s*年\s*至\s*", "–", s) if re.fullmatch(r"\d{4}年?至\d{4}年?", s) else s
    # 零碎空格收敛（数字前后不粘中文时保留）
    s = re.sub(r"(?<=[\u4e00-\u9fff])\s+的(?=[\u4e00-\u9fff，。；、,「（])", "的", s)
    s = re.sub(r"报告\s+的", "报告的", s)
    return s


def _hh_grade_sub(m):
    sign, num = m.group(1), int(m.group(2))
    v = num if sign in "+＋" else -num
    return "（" + _hh_grade_word(v) + "）"


def _hh_sem_text(s):
    """用户版文字层：评分数字/正负号 → 可读判词；不保留程序口径的 +1/−2。"""
    if not s:
        return s
    m = re.fullmatch(r"(\s*)([+＋−\-])\s*(\d+)(\s*)", s)
    if m:
        v = int(m.group(3)) if m.group(2) in "+＋" else -int(m.group(3))
        return m.group(1) + _hh_grade_word(v) + m.group(4)
    t = s
    # —— 定式短语（先长后短）——
    t = re.sub(r"她补你\s*[+＋]\s*\d+\s*[、，,]\s*你耗她\s*[−-]\s*\d+\s*[，,]?\s*净\s*0",
               "她补你、也耗你，一补一耗扯平", t)
    t = re.sub(r"她补你\s*[+＋]\s*\d+\s*[、，,]\s*你耗她\s*[−-]\s*\d+", "她补你、也耗你", t)
    t = re.sub(r"本盘\s*·\s*[+＋]\s*\d+\s*[−-]\s*\d+", "本盘 · 补耗相抵", t)
    t = re.sub(r"排盘(?:按|把它净算成)?\s*[+＋]3\s*[−-]1\s*[−-]1\s*净得\s*[+＋]1",
               "排盘把六合、相破、二刑三象并记，净得小吉", t)
    t = re.sub(r"[+＋]3\s*[−-]1\s*[−-]1\s*净得\s*[+＋]1", "六合、相破、二刑三象并记，净得小吉", t)
    t = re.sub(r"([+＋])\s*2\s*([−-])\s*2", "一补一耗", t)
    t = re.sub(r"六合\s*[+＋]\s*3\s*（吉）", "六合（吉）", t)
    t = re.sub(r"相破\s*[−-]\s*1\s*[、，,]\s*二刑\s*[−-]\s*1\s*（凶）", "相破、二刑（凶）", t)
    t = re.sub(r"取\s*[−-]\s*2\s*为主", "取凶为主", t)
    t = re.sub(r"取\s*[−-]\s*2(?!\d)", "取凶", t)
    t = re.sub(r"吉（\s*[+＋]\s*2\s*相生）", "吉（相生）", t)
    t = re.sub(r"同时有\s*[−-]\s*2\s*相忌", "同时有相忌", t)
    t = re.sub(r"偏凶\s*[（(]\s*[−-]\s*1\s*[）)]", "偏凶", t)
    t = re.sub(r"平\s*[（(]\s*0\s*[）)]", "持平", t)
    t = re.sub(r"「净\s*0」", "「互补相抵」", t)
    t = re.sub(r"「\s*[−-]\s*2\s*」", "「凶的一面」", t)
    t = re.sub(r"「\s*[+＋]\s*2\s*」", "「吉的一面」", t)
    t = re.sub(r"此时\s*[−-]\s*2\s*应打折为\s*[−-]\s*1", "此时凶项应打折为小凶", t)
    t = re.sub(r"纳音这\s*[+＋]\s*1", "纳音这点助力", t)
    t = re.sub(r"互补维的\s*[−-]\s*2\s*应下调为\s*[−-]\s*1", "互补维的凶项应下调为小凶", t)
    t = re.sub(r"净算成\s*[+＋]\s*1", "净算成小吉", t)
    t = re.sub(r"被判成\s*[+＋]\s*2\s*与\s*[−-]\s*2\s*两笔", "被判成吉与凶两笔", t)
    t = re.sub(r"同一组字给\s*[−-]\s*2", "同一组字判凶", t)
    t = re.sub(r"([+＋])\s*2\s*与\s*([−-])\s*2", "吉与凶", t)
    t = re.sub(r"(?<![\d])0\s*与\s*([−-])\s*2", "持平与凶", t)
    t = re.sub(r"同肖\s*0(?!\d)", "同肖持平", t)
    t = re.sub(r"则\s*0(?!\d)\s*这一面", "则持平这一面", t)
    t = re.sub(r"为什么生肖\s*0、日主\s*[±]?\s*[+＋−-]?\s*2、日柱\s*[−-]\s*2",
               "为什么生肖持平、日主有吉有凶、日柱为凶", t)
    t = re.sub(r"±\s*2", "有吉有凶", t)
    t = re.sub(r"总分只有\s*2\s*分", "综合评定偏低", t)
    t = re.sub(r"排盘只给「五合\s*[+＋]2／相克\s*[−-]2」，相生不计分，所以三柱干关系一律\s*0。"
               r"这不是排盘漏算，是它的计分口径。",
               "排盘取法里只论「五合」与「相克」，相生不入其列，所以三柱干关系一律持平。"
               "这不是排盘漏算，是它的取法口径。", t)
    t = re.sub(r"[，,]\s*排盘不计分", "，不论吉凶", t)
    t = re.sub(r"排盘用「生肖关系函数」判日支", "排盘沿通行生肖关系判日支", t)
    t = t.replace("生肖关系函数", "生肖关系取法").replace("地支关系函数", "地支关系取法")
    t = t.replace("函数复用带来的口径损失", "取法复用带来的口径损失")
    t = t.replace("计分", "评断")
    t = re.sub(r"一律\s*0(?!\d)", "一律持平", t)
    t = re.sub(r"只是分数低", "只是品第偏低", t)
    t = re.sub(r"年\s*0\s*[／/]\s*月\s*[+＋]\s*1\s*[／/]\s*日\s*[−-]\s*2", "年持平／月小吉／日凶", t)
    t = re.sub(r"男弱\s*\d+\s*[／/]\s*女中和\s*\d+", "男偏弱／女中和", t)
    t = re.sub(r"旺衰\s*\d+\s*分（([^）]+)）", r"旺衰判\1", t)
    t = re.sub(r"身弱\s*[（(]\s*\d+\s*分\s*[）)]", "身弱", t)
    t = re.sub(r"弱\s*\d+\s*分", "偏弱", t)
    t = re.sub(r"中和\s*48\s*分?", "中和", t)
    t = re.sub(r"弱\s*26(?![0-9])", "偏弱", t)
    t = re.sub(r"总分(?:是|为|只有|仅有|仅)?\s*2\s*分?[，,]\s*判", "综合判为", t)
    t = re.sub(r"总分将从\s*2\s*掉到\s*0", "综合评定将从下平掉到下下", t)
    t = re.sub(r"总分(?:只有|仅是|仅|是|为)?\s*2\s*分?", "综合评定", t)
    t = re.sub(r"这份盘给\s*2\s*分", "这份盘的评定", t)
    t = re.sub(r"只能拿到\s*2\s*分", "只能落在此档", t)
    t = re.sub(r"从\s*2\s*分往上走", "往上走一档", t)
    t = re.sub(r"这\s*2\s*分里头", "这一档里头", t)
    t = re.sub(r"这\s*2\s*分全押在", "这一档全押在", t)
    t = re.sub(r"分数只差\s*2\s*分就进中平", "品第只差一阶就进中平", t)
    t = re.sub(r"「?改不了的\s*2\s*分」?", "「改不了的一处硬伤」", t)
    t = re.sub(r"这\s*2\s*分", "这一档", t)
    t = re.sub(r"纳音这\s*1\s*分，是全盘最小的正分", "纳音这点助力，是全盘最轻的一处吉", t)
    t = re.sub(r"夫妻宫那\s*[−-]\s*2\s*分", "夫妻宫那处凶", t)
    t = re.sub(r"掉到\s*0(?!\d)", "掉到下下", t)
    t = re.sub(r"升到\s*3\s*分", "升一档", t)
    t = re.sub(r"从\s*0\s*下调为\s*[−-]2", "由持平改判为凶", t)
    t = re.sub(r"从\s*[+＋]2\s*降为\s*0\s*或负", "由吉改判为平或更负", t)
    t = re.sub(r"应打折到\s*[−-]1", "应打折为小凶", t)
    t = re.sub(r"可上调为\s*[+＋]1", "可上调为小吉", t)
    t = re.sub(r"应下调为\s*[−-]1", "应下调为小凶", t)
    t = re.sub(r"下调为\s*[−-]2", "下调为凶", t)
    t = re.sub(r"下调为\s*[−-]1", "下调为小凶", t)
    t = re.sub(r"应再\s*[−-]2", "应再记一凶", t)
    t = re.sub(r"则再\s*[−-]2", "则再记一凶", t)
    t = re.sub(r"可能再\s*[−-]2", "可能再记一凶", t)
    t = re.sub(r"再扣\s*2\s*分", "再记一凶", t)
    t = re.sub(r"互补维\s*[−-]2", "互补维判凶", t)
    t = re.sub(r"自刑的\s*[−-]2", "自刑的凶项", t)
    t = re.sub(r"日柱从\s*[−-]2\s*变成\s*0", "日柱由凶变为持平", t)
    t = re.sub(r"从\s*[−-]2\s*变成\s*0", "由凶变为持平", t)
    t = re.sub(r"只取\s*[+＋]2", "只取吉", t)
    t = re.sub(r"只取\s*[−-]2", "只取凶", t)
    t = re.sub(r"合并成一个数字（0）", "合并成一笔（持平）", t)
    t = re.sub(r"\s*→\s*[+＋]\s*2", "为吉", t)
    t = re.sub(r"\s*→\s*[−-]\s*2", "为凶", t)
    t = re.sub(r"判\s*0(?!\d)", "判持平", t)
    t = re.sub(r"判\s*[−-]2", "判凶", t)
    t = re.sub(r"取\s*[−-]2\s*为主判", "取凶为主判", t)
    t = re.sub(r"[，,]\s*0\s*只作", "，持平只作", t)
    t = re.sub(r"同肖给\s*0", "同肖判持平", t)
    t = re.sub(r"同肖（辰辰）\s*[+＋]0", "同肖同气", t)
    t = re.sub(r"平\s*[+＋]0", "持平", t)
    t = re.sub(r"平\s*0(?!\d)", "持平", t)
    t = re.sub(r"平和\s*0(?!\d)", "平和", t)
    t = re.sub(r"年柱\s*0(?!\d)", "年柱持平", t)
    t = re.sub(r"日柱自刑\s*[−-]2", "日柱自刑为凶", t)
    t = re.sub(r"日柱\s*[−-]2", "日柱为凶", t)
    t = re.sub(r"月柱净\s*[+＋]\s*1", "月柱净得小吉", t)
    t = re.sub(r"月柱净\s*[+＋]\s*2", "月柱净得吉", t)
    t = re.sub(r"互补归零（0）", "互补归零", t)
    t = re.sub(r"（0）", "（持平）", t)
    t = re.sub(r"六维\s*6\s*格（[^）]*）", "六维六格（青玉为助、朱砂为磨、墨灰为平）", t)
    t = re.sub(r"六维\s*6\s*格", "六维六格", t)
    t = re.sub(r"（\s*\d+\s*[–—-]\s*\d+\s*分\s*）", "", t)
    t = re.sub(r"（\s*[≤<]\s*\d+\s*）", "", t)
    t = re.sub(r"（[^）]*记分位[^）]*）", "", t)
    t = re.sub(r"([①-⑳])\s*[-–]\s*(\d+)",
               lambda m: ("第" + _hh_cn_int(ord(m.group(1)) - 0x2460 + 1) + "节之"
                          + _hh_cn_int(int(m.group(2)))), t)
    t = re.sub(r"(?<![\d])0\s*（", "持平（", t)
    # —— 净分 / 带符号分值 ——
    t = re.sub(r"净\s*[+＋]\s*(\d+)", lambda m: "净得" + _hh_grade_word(int(m.group(1))), t)
    t = re.sub(r"净\s*[−-]\s*(\d+)", lambda m: "净得" + _hh_grade_word(-int(m.group(1))), t)
    t = re.sub(r"净\s*0(?!\d)", "两相抵消", t)
    t = re.sub(r"[（(]\s*([+＋−-])\s*(\d+)\s*[）)]", _hh_grade_sub, t)
    t = re.sub(r"(?<![\dA-Za-z])([+＋−\-])\s*(\d+)(?!\d)", _hh_grade_sub, t)
    t = re.sub(r"[）)]\s*[（(]", "，", t)
    t = re.sub(r"净得\s*[（(]([^）)]+)[）)]", r"净得\1", t)
    # 余下的连接符（非评分）：统一成中文顿号/词，不再保留代码式 + ＝
    t = re.sub(r"财旺\s*\+\s*身强\s*=\s*安乐", "财旺、身强则安乐", t)
    t = re.sub(r"每句\s*＝\s*结论\s*\+\s*半句依据", "每句含结论与半句依据", t)
    t = re.sub(r"一句话\s*\+\s*白话", "一句话与白话", t)
    t = re.sub(r"流派分歧\s*\+\s*释义", "流派分歧与释义", t)
    t = re.sub(r"假定\s*\+\s*降级", "假定 · 降级", t)
    t = re.sub(r"夫妻宫六冲或六害\s*\+\s*日主相克", "夫妻宫六冲或六害，兼日主相克", t)
    t = re.sub(r"按双方喜忌\s*\+\s*流年五行", "按双方喜忌与流年五行", t)
    t = re.sub(r"六合\s*\+\s*破\s*\+\s*二刑", "六合、相破、二刑", t)
    t = re.sub(r"([\u4e00-\u9fff）)」])\s*[+＋]\s*(?=[\u4e00-\u9fff（(「])", r"\1、", t)
    t = t.replace("＝", "：")
    t = re.sub(r"[ \t]+（", "（", t)
    t = re.sub(r"）[ \t]+", "）", t)
    t = re.sub(r"(?<=[\u4e00-\u9fff）)」])\s+与\s*(?=[\u4e00-\u9fff（(「])", "与", t)
    t = re.sub(r"(?<=[吉凶平])[ \t]+(?=[\u4e00-\u9fff])", "", t)
    t = re.sub(r"(?<=[\u4e00-\u9fff])[ \t]+(?=[吉凶平])", "", t)
    t = re.sub(r"(?<=[\u4e00-\u9fff])[ \t]+(?=持平)", "", t)
    t = t.replace("「生肖关系取法」）", "「生肖关系取法」")
    return t


def _hh_rel_word(t):
    t = t or ""
    if t.startswith("无") or "不涉" in t or "平和" in t or not t:
        return "平和", "flat"
    has_he = ("六合" in t) or ("三合" in t) or ("半三合" in t)
    has_xing = ("刑" in t) or ("破" in t) or ("害" in t)
    has_chong = "冲" in t
    if has_he and (has_xing or has_chong):
        return ("合中带刑" if has_xing else "合中带冲"), "mix"
    if has_he:
        return "相合", "ji"
    if "自刑" in t:
        return "自刑", "xiong"
    if has_chong:
        return "相冲", "xiong"
    if has_xing:
        return "相刑", "xiong"
    return "平和", "flat"


def _hh_short_rel(name, rel, score):
    base = re.split(r"[（(]", rel or "", maxsplit=1)[0].strip()
    if name == "生肖":
        return "无合无冲" if base in ("", "平", "平和") else base
    if name == "四柱全盘":
        return "三柱合参"
    if name == "用神互补":
        if not score:
            return "一补一耗"
        return "单向补益" if score > 0 else "单向耗损"
    if name == "夫妻宫":
        return "同宫同肖" if base == "同肖" else (base or "同气")
    if name == "日主五行":
        return base or "五行相参"
    if name == "纳音":
        return "纳音相生" if base == "相生" else (base or "纳音相参")
    return base or "持平"


# —— 图鉴重排 DOM ——
def _hh_v4_pan(soup):
    fig = soup.select_one("figure.pan-card.hhv-pan")
    if fig is None or fig.get("data-hhv4") == "1":
        return
    fig["data-hhv4"] = "1"
    fig["class"] = list(dict.fromkeys((fig.get("class") or []) + ["hhv4-pan"]))
    ts_map = {}
    for art in soup.select(".hh-pillars article.hh-p"):
        h = art.find("header")
        pos = txt(h)[:1]
        for person in art.select(".hh-person"):
            side = "m" if "m" in (person.get("class") or []) else "f"
            p = person.find("p")
            if p is not None and pos:
                ts_map[(pos, side)] = txt(p).split("+")[0].strip()
    rel_map = {}
    for art in soup.select(".hh-compare article.hh-cm"):
        pos = txt(art.find("header"))[:1]
        rows = art.select(".hh-cm-row")
        zhi = txt(rows[1]).replace("支关系", "", 1).strip() if len(rows) >= 2 else ""
        rel_map[pos] = _hh_rel_word(zhi)
    for side_cls, kind in ((".hhv-m", "m"), (".hhv-f", "f")):
        side = fig.select_one(".hhv-side" + side_cls)
        if side is None:
            continue
        for pil in side.select(".hhv-pillar"):
            label_el = pil.find("span")
            pos = txt(label_el)[:1] if label_el is not None else ""
            for ch_el in pil.select("b > i"):
                ch = txt(ch_el)
                ch_el["class"] = list(dict.fromkeys((ch_el.get("class") or []) + ["hhv4-gz", _hh_wx_cls(ch)]))
            ts = ts_map.get((pos, kind), "")
            if ts and pil.select_one(".hhv4-ts") is None:
                b_el = pil.find("b")
                if b_el is not None:
                    b_el.insert_after(soup_of(f'<em class="hhv4-ts">{esc(ts)}</em>'))
    stage = fig.select_one(".hhv-stage")
    if stage is not None and stage.find_next_sibling(class_="hhv4-relbar") is None:
        nodes = []
        for pos in ("年", "月", "日", "时"):
            if pos in rel_map:
                word, tone = rel_map[pos]
            else:
                word, tone = ("假定 · 降级", "assume")
            nodes.append(f'<div class="hhv-rel hhv-rel--{tone}"><b>{esc(pos)}</b><i>{esc(word)}</i></div>')
        bar = soup_of('<div class="hhv4-relbar"><span class="hhv-rel-k">逐柱对看</span>'
                      + "".join(nodes) + "</div>")
        stage.insert_after(bar)
    for b in fig.select(".hhv-info .hhv-irow b"):
        t = txt(b)
        t = re.sub(r"[ \t]*弱\s*\d+", " · 偏弱", t)
        t = re.sub(r"[ \t]*中和\s*\d+", " · 中和", t)
        t = re.sub(r"[ \t]*(身强|偏强|强)\s*\d+", r" · \1", t)
        b.string = t
    dim_info = []
    for art in soup.select(".hh-dims article.hh-dim"):
        hb = art.select_one("header b")
        em = art.select_one("header em")
        sc = _hh_signed(txt(em))
        dim_info.append((txt(hb), sc, txt(art.select_one(".hh-dim-rel"))))
    for i, mc in enumerate(fig.select(".hhv-metrics .hhv-mc")):
        nm_el = mc.find("i")
        nm_old = txt(nm_el)
        dname, sc, rel = dim_info[i] if i < len(dim_info) else (nm_old, None, "")
        word = _hh_grade_word(sc)
        tone = _hh_tone(sc)
        short = _hh_short_rel(dname, rel, sc)
        mc["class"] = ["hhv-mc", "hhv-mc--" + tone]
        mc.clear()
        mc.append(soup_of(f'<i>{esc(nm_old)}</i>'))
        mc.append(soup_of(f'<b>{esc(word)}</b>'))
        if short:
            mc.append(soup_of(f'<em>{esc(short)}</em>'))
    tot = fig.select_one(".hhv-total")
    if tot is not None:
        em_old = tot.find("em")
        verdict = txt(em_old).replace("(", "（").replace(")", "）") if em_old is not None else ""
        verdict = verdict or "下婚（平）"
        cnt = {"ji": 0, "flat": 0, "xiong": 0}
        for _nm, sc, _r in dim_info:
            cnt[_hh_tone(sc)] += 1
        summary = f"六维：{cnt['ji']} 吉 · {cnt['flat']} 平 · {cnt['xiong']} 凶"
        tot.clear()
        tot["class"] = list(dict.fromkeys((tot.get("class") or []) + ["hhv4-total"]))
        html = (f'<div class="hhv4-total-in"><span class="hhv4-tk">综合评定</span>'
                f'<b class="hhv4-tv">{esc(verdict)}</b>'
                f'<em class="hhv4-tc">{esc(summary)}</em></div>')
        for ch in list(soup_of(html).contents):
            tot.append(ch)


def _hh_v4_pillars(soup):
    root = soup.select_one(".hh-pillars")
    if root is None or root.get("data-hhv4") == "1":
        return
    root["data-hhv4"] = "1"
    root["class"] = list(dict.fromkeys((root.get("class") or []) + ["hhv4-pillars"]))
    for art in root.select("article.hh-p"):
        h = art.find("header")
        if h is not None:
            raw_head = txt(h)
            h["class"] = list(dict.fromkeys((h.get("class") or []) + ["hhv4-ph"]))
            b = h.find("b")
            if b is not None:
                b.string = raw_head.replace("（假）", "").replace("(假)", "").replace("假", "").strip()
            if "假" in raw_head and h.select_one(".hhv4-assume") is None:
                h.append(soup_of('<em class="hhv4-assume">假</em>'))
        for person in art.select(".hh-person"):
            side = "m" if "m" in (person.get("class") or []) else "f"
            person["class"] = list(dict.fromkeys((person.get("class") or []) + ["hhv4-person",
                                                                               "hhv4-person--" + side]))
            top = person.select_one(".hh-person-top") or person.find("header")
            b = top.find("b") if top is not None else None
            if b is not None:
                gz = re.sub(r"\s+", "", txt(b))
                b.clear()
                for ch in gz[:2]:
                    b.append(soup_of(f'<i class="hhv4-gz {_hh_wx_cls(ch)}">{esc(ch)}</i>'))
            p = person.find("p")
            if p is not None:
                raw = txt(p)
                p.clear()
                p["class"] = ["hhp-shen"]
                main, rest = raw, ""
                if "+" in raw:
                    main, rest = raw.split("+", 1)
                elif "＋" in raw:
                    main, rest = raw.split("＋", 1)
                main, rest = main.strip(), rest.strip()
                if main:
                    p.append(soup_of(f'<span class="hhp-main"><em>主星</em><b>{esc(main)}</b></span>'))
                items = [x.strip() for x in re.split(r"[/／]", rest) if x.strip()]
                if items:
                    hs = []
                    for it in items:
                        mm = re.match(r"^([\u4e00-\u9fa5]{2})([甲乙丙丁戊己庚辛壬癸])$", it)
                        if mm:
                            hs.append(f'<span class="hhp-hg">{esc(mm.group(1))}'
                                      f'<i class="{_hh_wx_cls(mm.group(2))}">{esc(mm.group(2))}</i></span>')
                        else:
                            hs.append(f'<span class="hhp-hg">{esc(it)}</span>')
                    p.append(soup_of(f'<span class="hhp-hid"><em>藏</em>{"".join(hs)}</span>'))


def _hh_v4_dims(soup):
    root = soup.select_one(".hh-dims")
    if root is None or root.get("data-hhv4") == "1":
        return
    root["data-hhv4"] = "1"
    root["class"] = list(dict.fromkeys((root.get("class") or []) + ["hhv4-dims"]))
    for h3 in soup.find_all("h3"):
        t = h3.select_one(".h3-t")
        if t is not None and "六维得分表" in txt(t):
            t.string = txt(t).replace("六维得分表", "六维评鉴表")
    capb = root.select_one(".hh-cap b")
    if capb is not None and "六维得分表" in txt(capb):
        seal = capb.find("i")
        capb.clear()
        if seal is not None:
            capb.append(seal)
        capb.append("六维评鉴表")
    caps = root.select_one(".hh-cap span")
    if caps is not None:
        caps.string = "生肖 · 日主五行 · 夫妻宫 · 纳音 · 四柱全盘 · 用神互补 —— 逐维定性，不再堆叠分数"
    counts = {"ji": 0, "flat": 0, "xiong": 0}
    for art in root.select("article.hh-dim"):
        em = art.select_one("header em")
        sc = _hh_signed(txt(em))
        tone = _hh_tone(sc)
        counts[tone] += 1
        art["class"] = list(dict.fromkeys(
            [c for c in (art.get("class") or []) if c != "xv-cell"]
            + ["xv-cell", "hhv-dim", "hhv4-dim", "hhv4-dim--" + tone]))
        if em is not None:
            em["class"] = ["hhv4-stamp", "hhv4-stamp--" + tone]
            em.string = _hh_grade_word(sc)
        dm = art.select_one(".hhv-dmeter")
        if dm is not None:
            dm.decompose()
    total = root.select_one(".hh-total")
    verdict = ""
    if total is not None:
        mm = re.search(r"「([^」]+)」", txt(total))
        verdict = (mm.group(1) if mm else "").replace("(", "（").replace(")", "）")
    if root.select_one(".hhv4-dimsum") is None:
        head = root.select_one(".hh-cap")
        parts = ['<span class="hhv4-ds-k">六维合览</span>']
        for tone, lab in (("ji", "吉"), ("flat", "平"), ("xiong", "凶")):
            parts.append(f'<span class="hhv4-ds-c hhv4-ds-c--{tone}"><i></i>'
                         f'{counts[tone]} {lab}</span>')
        if verdict:
            parts.append(f'<em class="hhv4-ds-verdict">综合落于「{esc(verdict)}」</em>')
        strip = soup_of('<div class="hhv4-dimsum">' + "".join(parts) + "</div>")
        if head is not None:
            head.insert_after(strip)
    if total is not None:
        total.clear()
        total["class"] = list(dict.fromkeys((total.get("class") or []) + ["hhv4-total"]))
        html = (f'<div class="hhv4-dim-total-in"><i>综合评定</i>'
                f'<b class="ji">{esc(verdict or "下婚（平）")}</b>'
                f'<span>六维合参 · 有助有磨</span></div>')
        for ch in list(soup_of(html).contents):
            total.append(ch)


def _hh_v4_compare(soup):
    root = soup.select_one(".hh-compare")
    if root is None or root.get("data-hhv4") == "1":
        return
    root["data-hhv4"] = "1"
    root["class"] = list(dict.fromkeys((root.get("class") or []) + ["hhv4-compare"]))
    caps = root.select_one(".hh-cap span")
    if caps is not None:
        caps.string = "年 · 月 · 日 逐格比 —— 干关系 / 支关系 / 本柱判词（时柱假定，降级不比）"
    for art in root.select("article.hh-cm"):
        box = art.select_one(".hh-cm-score")
        if box is None:
            continue
        b = box.find("b")
        sc = _hh_signed(txt(b))
        tone = _hh_tone(sc)
        art["class"] = list(dict.fromkeys((art.get("class") or []) + ["hhv4-cm", "hhv4-cm--" + tone]))
        lab = box.find("i")
        if lab is not None:
            lab.string = "本柱判词"
        if b is not None:
            b["class"] = ["hhv4-stamp", "hhv4-stamp--" + tone]
            b.string = _hh_grade_word(sc)


def _hh_v4_ranks(soup):
    root = soup.select_one(".hh-ranks")
    if root is None or root.get("data-hhv4") == "1":
        return
    root["data-hhv4"] = "1"
    root["class"] = list(dict.fromkeys((root.get("class") or []) + ["hhv4-ranks"]))
    capb = root.select_one(".hh-cap b")
    if capb is not None:
        seal = capb.find("i")
        capb.clear()
        if seal is not None:
            capb.append(seal)
        capb.append("七级评级 · 品第谱")
    top = root.select_one(".hh-rk-top")
    grade = txt(top.find("b")) if top is not None and top.find("b") is not None else ""
    caps = root.select_one(".hh-cap span")
    if caps is not None:
        caps.string = f"下下至上上 六阶品第 —— 本盘落档「{grade or '—'}」"
    items = []
    for rk in root.select(".hh-rk-list .hh-rk"):
        nm = txt(rk.select_one(".hh-rk-name"))
        crit = inner(rk.select_one(".hh-rk-crit"))
        cur = "current" in (rk.get("class") or [])
        items.append((nm, crit, cur))
    lst = root.select_one(".hh-rk-list")
    if items and lst is not None:
        items = list(reversed(items))
        lv_names = ["初阶", "二阶", "三阶", "四阶", "五阶", "上阶"]
        rows = []
        for i, (nm, crit, cur) in enumerate(items, 1):
            cur_html = '<em class="hh-rk-cur">本盘落此档</em>' if cur else ""
            lv = lv_names[i - 1] if i <= len(lv_names) else ""
            rows.append(
                f'<article class="hh-rk hhv4-step hhv4-step--{i}{" current" if cur else ""}">'
                f'<span class="hhv4-step-lv">{esc(lv)}</span>'
                f'<b class="hh-rk-name">{esc(nm)}</b>'
                f'<div class="hh-rk-crit">{crit}</div>{cur_html}</article>')
        lst.clear()
        for ch in list(soup_of("<div>" + "".join(rows) + "</div>").children):
            lst.append(ch)
    if top is not None:
        top.clear()
        top["class"] = list(dict.fromkeys((top.get("class") or []) + ["hhv4-rk-top"]))
        html = (f'<div class="hhv4-rk-hero"><span class="hhv4-rk-k">本盘落档</span>'
                f'<b>{esc(grade or "—")}</b>'
                f'<em class="hhv4-rk-note">六维合参 · 有助有磨</em></div>')
        hero = soup_of(html)
        if hero is not None:
            top.append(hero)


def _hh_v4_six(soup):
    root = soup.select_one(".hh-six")
    if root is None or root.get("data-hhv4") == "1":
        return
    root["data-hhv4"] = "1"
    root["class"] = list(dict.fromkeys((root.get("class") or []) + ["hhv4-six"]))
    tones = []
    for art in soup.select(".hh-dims article.hh-dim"):
        cls = art.get("class") or []
        tone = next((c.split("--")[-1] for c in cls if c.startswith("hhv4-dim--")), "flat")
        tones.append(tone)
    for i, card in enumerate(root.select(".hh-sx")):
        tone = tones[i] if i < len(tones) else "flat"
        card["class"] = list(dict.fromkeys((card.get("class") or []) + ["hhv4-sx", "hhv4-sx--" + tone]))
        if card.select_one(".hhv4-sx-mark") is None:
            dim = card.select_one(".hh-sx-dim")
            if dim is not None:
                word = {"ji": "吉", "xiong": "凶", "flat": "平"}.get(tone, "平")
                dim.insert_after(soup_of(f'<em class="hhv4-sx-mark">{word}</em>'))


def _hh_v4_why(soup):
    for wh in soup.select(".hh-why .hh-wh"):
        t = wh.select_one(".hh-wh-t")
        v = wh.select_one(".hh-wh-v")
        if v is None:
            continue
        if t is not None and "逐项" in txt(t):
            v.clear()
            html = ("<div>六维逐项看：日主相生为<b>吉</b>、纳音相生为<b>小吉</b>、月柱合中带刑净得<b>小吉</b>，"
                    "三项并作正项；夫妻宫自刑为<b>凶</b>、用神互补持平、生肖持平，合为一处负项。"
                    "两相抵过，仍<b>余势偏吉</b>。</div>")
            for ch in list(soup_of(html).children):
                v.append(ch)


def _hh_v4_chrome(soup):
    for sp in soup.select(".hh-why .hh-cap span"):
        t = txt(sp)
        if "评分逐项" in t:
            sp.string = t.replace("评分逐项", "逐项权衡")
    for sp in soup.select(".hh-dims .hh-cap span, .hh-compare .hh-cap span"):
        if sp.string and "盘面原值" in str(sp.string):
            sp.string = "生肖 · 日主五行 · 夫妻宫 · 纳音 · 四柱全盘 · 用神互补 —— 逐维定性，不再堆叠分数"


def _hh_v4_text(soup):
    body = soup.body or soup
    skip = {"style", "script", "noscript", "code", "pre", "kbd", "samp", "textarea"}
    for node in list(body.find_all(string=True)):
        if node.__class__.__name__ != "NavigableString":
            continue
        par = node.parent
        if par is None or par.name in skip:
            continue
        raw = str(node)
        if not raw.strip():
            continue
        new = _hh_sem_text(raw)
        new = re.sub(r"\(([^()]*[\u4e00-\u9fff][^()]*)\)", r"（\1）", new)
        new = _hh_v5_numfmt(new)
        if new != raw:
            node.replace_with(new)


def _hh_v4(soup):
    if soup is None:
        return
    _hh_v4_pan(soup)
    _hh_v4_pillars(soup)
    _hh_v4_dims(soup)
    _hh_v4_compare(soup)
    _hh_v4_ranks(soup)
    _hh_v4_six(soup)
    _hh_v4_why(soup)
    _hh_v4_chrome(soup)
    _hh_v4_text(soup)


# ===== v5 合婚典藏重排（2026-12-21）：阿拉伯年份/序号 + 高端编辑版式 =====
def _hh_add_cls(el, *names):
    if el is None:
        return
    cur = list(el.get("class") or [])
    for n in names:
        if n and n not in cur:
            cur.append(n)
    el["class"] = cur


_HH_Y2D = str.maketrans("〇一二三四五六七八九", "0123456789")


def _hh_v5_pan(soup):
    fig = soup.select_one("figure.hhv4-pan")
    if fig is None:
        return
    _hh_add_cls(fig, "hh5-pan")
    for em in fig.select(".hhv-pillar > em:not(.hhv4-ts)"):
        _hh_add_cls(em, "hh5-assume")


def _hh_v5_total(soup):
    root = None
    for cand in soup.select(".hhv4-total"):
        if cand.select_one(".hhv4-tk") is not None and cand.get("data-hh5") != "1":
            root = cand
            break
    if root is None:
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-total")
    if root.select_one(".hh5-tot-seal") is None:
        root.insert(0, soup_of('<i class="hh5-tot-seal" aria-hidden="true">评</i>'))
    tk = root.select_one(".hhv4-tk")
    tv = root.select_one(".hhv4-tv")
    if tk is not None and tv is not None and root.select_one(".hh5-tot-main") is None:
        wrap = soup_of('<div class="hh5-tot-main"></div>')
        tk.insert_before(wrap)
        wrap.append(tk.extract())
        wrap.append(tv.extract())
    tc = root.select_one(".hhv4-tc")
    if tc is not None and tc.select_one(".hh5-tt") is None:
        m = re.search(r"(\d+)\s*吉\D*(\d+)\s*平\D*(\d+)\s*凶", txt(tc))
        if m:
            ji, flat, xiong = m.groups()
            holder = soup_of(
                '<div class="hh5-tc-holder">'
                '<span class="hh5-tt-k">六维</span>'
                f'<span class="hh5-tt hh5-tt--ji"><i></i><b>{ji}</b><em>吉</em></span>'
                f'<span class="hh5-tt hh5-tt--flat"><i></i><b>{flat}</b><em>平</em></span>'
                f'<span class="hh5-tt hh5-tt--xiong"><i></i><b>{xiong}</b><em>凶</em></span></div>')
            tc.clear()
            for chunk in list(holder.contents):
                tc.append(chunk.extract())


def _hh_v5_clash(soup):
    root = soup.select_one(".hh-clash")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-clash")
    caps = root.select_one(".hh-cap span")
    if caps is not None:
        caps.string = "四处口径冲突 —— 一边说 / 另一边说 / 本报告怎么处理"
    for i, art in enumerate(root.select("article.hh-cl"), 1):
        _hh_add_cls(art, "hh5-cl")
        hb = art.select_one("header > b")
        if hb is not None:
            hb.string = f"冲突 {i:02d}"
        he = art.select_one("header > em")
        if he is not None:
            he.string = "口径冲突"
        for side in art.select(".hh-cl-a, .hh-cl-b"):
            for b in side.find_all("b"):
                if txt(b) in ("0", "零", "０"):
                    b.string = "持平"
                    _hh_add_cls(b, "hh5-mid")
            for s in list(side.find_all(string=True)):
                if s.parent is not None and s.parent.name == "b":
                    continue
                raw = str(s)
                new = raw.replace("盘面数据 里", "盘面数据里").replace("数据 里", "数据里")
                if new != raw:
                    s.replace_with(new)


def _hh_v5_cm_relrow(row):
    """干关系行：主判语大幅 + 括注（相生，不评断）收作小字，避免长行折成两截。"""
    if row.select_one(".hh5-cm-tx") is not None:
        return
    i_el = row.find("i")
    lab = str(i_el) if i_el is not None else ""
    body = []
    for child in list(row.contents):
        if child is i_el:
            continue
        body.append(str(child) if getattr(child, "name", None) else esc(str(child)))
    raw = "".join(body).strip()
    if not raw:
        return
    if "（" in raw:
        main, rest = raw.split("（", 1)
        inner = (f'{main}<span class="hh5-cm-fn">（{rest}</span>')
    else:
        inner = raw
    row.clear()
    for node in frag(f'{lab}<span class="hh5-cm-tx">{inner}</span>'):
        row.append(node)


def _hh_v5_cm_zhinote(row):
    """支关系行：合冲刑害主判语加粗，括注（巳申）（二刑）退作小字，避免整行折半。"""
    if row.select_one(".hh5-cm-tx") is not None:
        return
    i_el = row.find("i")
    lab = str(i_el) if i_el is not None else ""
    html = []
    for child in list(row.contents):
        if child is i_el:
            continue
        if getattr(child, "name", None) == "b":
            html.append(inner(child))
        elif getattr(child, "name", None):
            html.append(str(child))
        else:
            html.append(esc(str(child)))
    flat = re.sub(r"</?b>", "", "".join(html)).strip()
    if not flat or "（" not in flat:
        return
    out, buf = [], ""
    for part in re.split(r"(（[^（）]*）)", flat):
        if not part:
            continue
        if part.startswith("（") and part.endswith("）"):
            if buf:
                out.append(f"<b>{buf}</b>")
                buf = ""
            out.append(f'<span class="hh5-cm-fn">{part}</span>')
        else:
            buf += part
    if buf:
        out.append(f"<b>{buf}</b>")
    row.clear()
    for node in frag(f'{lab}<span class="hh5-cm-tx">{"".join(out)}</span>'):
        row.append(node)


def _hh_v5_compare(soup):
    root = soup.select_one(".hhv4-compare")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-compare")
    cap = root.select_one(".hh-cap")
    if root.select_one(".hh5-cm-rail") is None:
        rail = soup_of(
            '<div class="hh5-cm-rail">'
            '<span class="hh5-cmr hh5-cmr--hd">柱位</span>'
            '<span class="hh5-cmr hh5-cmr--m">男柱</span>'
            '<span class="hh5-cmr hh5-cmr--f">女柱</span>'
            '<span class="hh5-cmr">干关系</span>'
            '<span class="hh5-cmr">支关系</span>'
            '<span class="hh5-cmr hh5-cmr--vd">判词</span></div>')
        if cap is not None:
            cap.insert_after(rail)
        else:
            root.insert(0, rail)
    subs = {"年": "两家出身", "月": "父母环境", "日": "夫妻宫", "时": "晚景默契"}
    root["data-cm-cols"] = str(len(root.select("article.hhv4-cm")))
    for i, art in enumerate(root.select("article.hhv4-cm"), 1):
        _hh_add_cls(art, "hh5-cm")
        h = art.find("header")
        if h is not None:
            raw_head = txt(h)
            pos = raw_head[:1]
            assume = "假" in raw_head
            h.clear()
            _hh_add_cls(h, "hh5-cm-hd")
            h.append(soup_of(f'<span class="hh5-cm-no">{i:02d}</span>'))
            h.append(soup_of(f'<b>{esc(pos)}</b>'))
            if assume:
                h.append(soup_of('<em class="hh5-cm-assume">假</em>'))
            elif subs.get(pos):
                h.append(soup_of(f'<em class="hh5-cm-sub">{esc(subs[pos])}</em>'))
        pair = art.select_one(".hh-cm-pair")
        if pair is not None:
            def _gz_row(which):
                b = pair.select_one("." + which + " b")
                gz = re.sub(r"\s+", "", txt(b)) if b is not None else ""
                chars = "".join(f'<i class="{_hh_wx_cls(ch)}">{esc(ch)}</i>' for ch in gz)
                sex = "男" if which == "m" else "女"
                return (f'<div class="hh5-cm-gz hh5-cm-gz--{which}">'
                        f'<span class="hh5-cm-sex">{sex}</span><b>{chars}</b></div>')
            pair.insert_before(soup_of(_gz_row("m")))
            pair.insert_before(soup_of(_gz_row("f")))
            pair.decompose()
        rows = art.select(".hh-cm-row")
        if len(rows) >= 2:
            _hh_add_cls(rows[1], "hh5-cm-zhi")
            _hh_v5_cm_zhinote(rows[1])
        if rows:
            _hh_v5_cm_relrow(rows[0])
        sc = art.select_one(".hh-cm-score")
        if sc is not None:
            _hh_add_cls(sc, "hh5-cm-vd")


def _hh_v5_pillars(soup):
    root = soup.select_one(".hhv4-pillars")
    if root is None:
        return
    _hh_add_cls(root, "hh5-pillars")
    for i, art in enumerate(root.select("article.hh-p"), 1):
        h = art.find("header")
        if h is not None and h.select_one(".hh5-no") is None:
            h.insert(0, soup_of(f'<span class="hh5-no">{i:02d}</span>'))
        _hh_add_cls(art, "hh5-p")


def _hh_v5_notes(soup):
    root = soup.select_one(".hh-notes")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    rows = root.select(".hh-nt")
    if len(rows) < 2:
        _hh_add_cls(root, "hh5-notes")
        return
    pat = re.compile(r"日主\s*([^，,；;]+)[，,]\s*旺衰判?\s*([^，,；;]+)[，,；;]\s*"
                     r"喜\s*([^、，,；;]+)[、，,]\s*忌\s*([^；;，,。]+)[；;，,]\s*"
                     r"纳音\s*([^，,；;。]+)[，,]\s*生肖\s*([^。；;]+)")
    parsed = []
    for nt in rows[:2]:
        k = txt(nt.select_one(".hh-nt-k"))
        v = txt(nt.select_one(".hh-nt-v"))
        m = pat.search(v)
        if not m:
            parsed = []
            break
        parsed.append((k, [x.strip() for x in m.groups()]))
    if len(parsed) != 2:
        _hh_add_cls(root, "hh5-notes", "hh5-notes--plain")
        return
    _hh_add_cls(root, "hh5-notes")
    cards = []
    for idx, (k, g) in enumerate(parsed):
        side = "m" if idx == 0 else "f"
        sex = "男" if side == "m" else "女"
        rz, ws, xi, ji, ny, sx = g
        ws = {"弱": "偏弱", "强": "偏强"}.get(ws, ws)
        title = k if k.endswith("方") else (k + "底色")
        cards.append(
            f'<article class="hh5-nt hh5-nt--{side}">'
            f'<header><i class="hh5-seal">{sex}</i><b>{esc(title)}</b></header>'
            f'<div class="hh5-nt-main"><span class="hh5-nt-k">日主</span>'
            f'<b>{esc(rz)}</b><em>{esc(ws)}</em></div>'
            f'<dl class="hh5-nt-kv">'
            f'<div><dt>喜</dt><dd class="good">{esc(xi)}</dd></div>'
            f'<div><dt>忌</dt><dd class="bad">{esc(ji)}</dd></div>'
            f'<div><dt>纳音</dt><dd>{esc(ny)}</dd></div>'
            f'<div><dt>生肖</dt><dd>{esc(sx)}</dd></div>'
            f'</dl></article>')
    grid = soup_of('<div class="hh5-nt-grid">' + "".join(cards) + "</div>")
    notes_html = []
    for nt in rows[2:]:
        k = txt(nt.select_one(".hh-nt-k"))
        v = nt.select_one(".hh-nt-v")
        notes_html.append(
            f'<div class="hh5-nt-note"><span class="hh5-nt-nk">{esc(k)}</span>'
            f'<div class="hh5-nt-nv">{inner(v)}</div></div>')
    rows[0].insert_before(grid)
    if notes_html:
        grid.insert_after(soup_of('<div class="hh5-nt-notes">' + "".join(notes_html) + "</div>"))
    for nt in rows:
        nt.decompose()


def _hh_v5_dims(soup):
    root = soup.select_one(".hhv4-dims")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-dims")
    for i, art in enumerate(root.select("article.hhv4-dim"), 1):
        h = art.find("header")
        if h is not None and h.select_one(".hh5-no") is None:
            h.insert(0, soup_of(f'<span class="hh5-no">{i:02d}</span>'))
    ds = root.select_one(".hhv4-dimsum")
    if ds is not None:
        counts = {"ji": 0, "flat": 0, "xiong": 0}
        for art in root.select("article.hhv4-dim"):
            for t in counts:
                if ("hhv4-dim--" + t) in (art.get("class") or []):
                    counts[t] += 1
        parts = ['<span class="hhv4-ds-k">六维合览</span><span class="hh5-ds-stats">']
        for tone, lab in (("ji", "吉"), ("flat", "平"), ("xiong", "凶")):
            parts.append(f'<span class="hhv4-ds-c hhv4-ds-c--{tone}"><i></i>'
                         f'<b>{counts[tone]}</b><em>{lab}</em></span>')
        parts.append('</span><em class="hh5-ds-note">按吉 · 平 · 凶 三色分档</em>')
        ds.replace_with(soup_of('<div class="hhv4-dimsum hh5-dimsum">' + "".join(parts) + "</div>"))


def _hh_v5_six(soup):
    root = soup.select_one(".hhv4-six")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-six")
    for i, card in enumerate(root.select(".hh-sx"), 1):
        no = card.select_one(".hh-sx-no")
        if no is not None:
            no.string = f"{i:02d}"
            _hh_add_cls(no, "hh5-sx-no")


def _hh_v5_points(scope):
    for p in scope.select("p.source-p.point"):
        if p.select_one(".hh5-pk") is not None:
            continue
        lab = p.select_one(".p-label")
        pk = soup_of('<span class="hh5-pk"></span>')
        if lab is not None:
            for sib in list(lab.next_siblings):
                pk.append(sib.extract())
            lab.insert_after(pk)
        else:
            for ch in list(p.contents):
                pk.append(ch.extract())
            p.append(pk)
        _hh_add_cls(p, "hh5-pt")


def _hh_v5_argue(soup):
    for sec in soup.select("section.hh-argue, .hh-argue"):
        _hh_add_cls(sec, "hh5-argue")
    for sec in soup.select(".hh-pos, .hh-verdict"):
        _hh_add_cls(sec, "hh5-pos")


def _hh_v5_cross(soup):
    root = soup.select_one(".hh-cross")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-cross")
    for i, art in enumerate(root.select("article.hh-xc"), 1):
        no = art.select_one(".hh-xc-no")
        if no is not None:
            no.string = f"{i:02d}"


def _hh_v5_cert(soup):
    root = soup.select_one(".hh-cert")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-cert")


def _hh_v5_years(soup):
    root = soup.select_one(".hh-years")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-years")
    # 若旧底稿用汉字年份（二〇二六），统一回落为 2026
    for s in list(root.find_all(string=True)):
        par = s.parent
        if par is None or par.name in ("style", "script"):
            continue
        raw = str(s)
        if re.search(r"[〇一二三四五六七八九]{4}", raw):
            new = re.sub(r"[〇一二三四五六七八九]{4}",
                         lambda m: m.group(0).translate(_HH_Y2D), raw)
            s.replace_with(new)
    capb = root.select_one(".hh-cap b")
    if capb is not None:
        t = txt(capb)
        t2 = re.sub(r"[〇一二三四五六七八九]{4}",
                    lambda m: m.group(0).translate(_HH_Y2D), t)
        t2 = t2.replace("至", "–")
        if t2 != t:
            seal = capb.find("i")
            capb.clear()
            if seal is not None:
                capb.append(seal)
            capb.append(t2.replace("年", "") if "·" in t2 else t2)
    for art in root.select("article.hh-yr"):
        _hh_add_cls(art, "hh5-yr")
        word = txt(art.select_one(".hh-yr-obs b"))
        if "不宜" in word:
            tone = "bad"
        elif "较宜" in word:
            tone = "good"
        else:
            tone = "mid"
        art["data-tone"] = tone
        _hh_add_cls(art, "hh5-yr--" + tone)


def _hh_v5_triggers(soup):
    root = soup.select_one(".hh-triggers")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-triggers")
    for i, art in enumerate(root.select("article.hh-tg"), 1):
        no = art.select_one(".hh-tg-no")
        if no is not None:
            no.string = f"{i:02d}"


def _hh_v5_ranks(soup):
    root = soup.select_one(".hhv4-ranks")
    if root is None or root.get("data-hh5") == "1":
        return
    root["data-hh5"] = "1"
    _hh_add_cls(root, "hh5-ranks")
    capb = root.select_one(".hh-cap b")
    grade = txt(root.select_one(".hhv4-rk-hero b"))
    if capb is not None:
        seal = capb.find("i")
        capb.clear()
        if seal is not None:
            capb.append(seal)
        capb.append("品第谱 · 六阶评级")
    caps = root.select_one(".hh-cap span")
    if caps is not None and grade:
        caps.string = f"下下至上上 六阶品第 —— 本盘落档「{grade}」"


def _hh_v5_text(soup):
    body = soup.body or soup
    skip = {"style", "script", "noscript", "code", "pre", "kbd", "samp", "textarea"}
    for node in list(body.find_all(string=True)):
        if node.__class__.__name__ != "NavigableString":
            continue
        par = node.parent
        if par is None or par.name in skip:
            continue
        raw = str(node)
        new = raw
        if "七级评级" in new:
            new = new.replace("七级评级", "六阶品第")
        if re.search(r"依原文\s*5630", new):
            new = re.sub(r"\s*依原文\s*5630", "（依原典）", new)
        # 评分口径的旧词随数值一起退场，只留定性表述
        new = new.replace("总分与等级", "综合评定").replace("六维原始分", "六维评鉴")
        new = new.replace("旺衰分", "旺衰").replace("净分掩盖性质", "净算掩盖性质")
        new = new.replace("性质被净分抹掉了", "性质被加减抵消抹掉了")
        new = re.sub(r"\d+\s*分\s*→\s*", "", new)
        new = re.sub(r"判\s*0\s*（([^）]+)）", r"判\1（持平）", new)
        new = re.sub(r"(?<=[\u4e00-\u9fff])\s+的(?=[\u4e00-\u9fff「（])", "的", new)
        if new != raw:
            node.replace_with(new)


def _hh_v5(soup):
    if soup is None:
        return
    body = soup.body or soup
    body["data-hh-v5"] = "1"
    _hh_v5_pan(soup)
    _hh_v5_total(soup)
    _hh_v5_compare(soup)
    _hh_v5_pillars(soup)
    _hh_v5_notes(soup)
    _hh_v5_dims(soup)
    _hh_v5_six(soup)
    _hh_v5_argue(soup)
    _hh_v5_cross(soup)
    _hh_v5_cert(soup)
    _hh_v5_years(soup)
    _hh_v5_triggers(soup)
    _hh_v5_ranks(soup)
    _hh_v5_clash(soup)
    _hh_v5_points(soup.body or soup)
    _hh_v5_text(soup)


CSS_HH_V4 = r"""
/* ===== 14 合婚 v4 典藏重设计（2026-12-21）：去数值化文字层 + 双联谱 / 四柱谱 / 六维评鉴 / 品第谱 ===== */
body .hhv4-pan,body .hhv4-pillars,body .hhv4-compare,body .hhv4-dims{
  --wx-wood:#2E7D6A;--wx-fire:#B5412F;--wx-earth:#A9822F;--wx-metal:#1F2A37;--wx-water:#3B6EA5}
body .hhv4-wx--wood{--wx:var(--wx-wood)!important;color:var(--wx-wood)!important}
body .hhv4-wx--fire{--wx:var(--wx-fire)!important;color:var(--wx-fire)!important}
body .hhv4-wx--earth{--wx:var(--wx-earth)!important;color:var(--wx-earth)!important}
body .hhv4-wx--metal{--wx:var(--wx-metal)!important;color:var(--wx-metal)!important}
body .hhv4-wx--water{--wx:var(--wx-water)!important;color:var(--wx-water)!important}
body figure.hhv4-pan .hhv-m .hhv-pillar>b i:first-child,
body figure.hhv4-pan .hhv-f .hhv-pillar>b i:first-child,
body figure.hhv4-pan .hhv-m .hhv-pillar>b i,
body figure.hhv4-pan .hhv-f .hhv-pillar>b i{color:var(--wx,var(--ink))!important}

/* —— 1.1 两造合婚双盘 v4：五行着色立牌 + 十神签 + 逐柱关系带 + 定性六维 —— */
body figure.pan-card.hhv4-pan{border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;background:#fff!important;box-shadow:none!important}
body .hhv4-pan .hhv-stage{grid-template-columns:minmax(0,1fr) 26mm minmax(0,1fr)!important}
body .hhv4-pan .hhv-m .hhv-sh{background:#FAFCFB!important}
body .hhv4-pan .hhv-f .hhv-sh{background:#FFFBF7!important}
body .hhv4-pan .hhv-pillar{padding:3.2mm 1mm 3mm!important;gap:1.2mm!important}
body .hhv4-pan .hhv-pillar>b i{font-size:22pt!important;line-height:1.02!important}
body .hhv4-pan .hhv-m .hhv-pillar>b i,body .hhv4-pan .hhv-f .hhv-pillar>b i{color:var(--wx,var(--ink))!important}
body .hhv4-pan .hhv-pillar>span{font-size:6pt!important;letter-spacing:.26em!important}
body .hhv4-pan .hhv4-ts{font-style:normal!important;font-family:var(--serif)!important;font-size:7.2pt!important;
  font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.3!important;
  border:0!important;padding:0!important;background:transparent!important;transform:none!important}
body .hhv4-pan .hhv-pillar.hhv-assume .hhv4-ts{opacity:.55!important}
body .hhv4-pan .hhv-mid{background:#FBF8F0!important;border-left:.5pt solid var(--line2)!important;
  border-right:.5pt solid var(--line2)!important;gap:1.6mm!important}
body .hhv4-pan .hhv-mid b{font-size:9.6pt!important;letter-spacing:.2em!important;color:var(--fox-deep)!important}
body .hhv4-relbar{display:grid!important;grid-template-columns:22mm repeat(4,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important;border-top:.5pt solid var(--line2)!important}
body .hhv-rel-k{display:flex!important;align-items:center!important;justify-content:center!important;
  background:var(--paper-warm)!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important}
body .hhv-rel{display:flex!important;flex-direction:column!important;align-items:center!important;
  gap:.6mm!important;padding:2mm 1mm!important;background:#fff!important;min-width:0!important}
body .hhv-rel b{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:800!important;
  letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.3!important}
body .hhv-rel i{font-style:normal!important;font-family:var(--serif)!important;font-size:9pt!important;
  font-weight:700!important;line-height:1.4!important;color:var(--ink2)!important;white-space:nowrap!important}
body .hhv-rel--ji i{color:var(--jade-deep)!important}
body .hhv-rel--xiong i{color:var(--cinnabar)!important}
body .hhv-rel--mix i{color:var(--ochre)!important}
body .hhv-rel--assume{background:#FBFAF6!important}
body .hhv-rel--assume i{font-size:7.6pt!important;color:var(--muted)!important}
body .hhv4-pan .hhv-info{border-top:.5pt solid var(--line2)!important}
body .hhv4-pan .hhv-irow b{font-size:9.4pt!important}
body .hhv4-pan .hhv-irow i{font-size:5.8pt!important;letter-spacing:.2em!important}
body .hhv4-pan .hhv-metrics{grid-template-columns:repeat(6,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important;border-top:.5pt solid var(--line2)!important}
body .hhv4-pan .hhv-mc{gap:.7mm!important;padding:2.4mm .8mm 2.2mm!important;background:#fff!important;
  border-top:2.2pt solid var(--line2)!important}
body .hhv4-pan .hhv-mc i{font-size:6.2pt!important;letter-spacing:.12em!important;color:var(--muted)!important}
body .hhv4-pan .hhv-mc b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:800!important;
  line-height:1.15!important;color:var(--ink)!important}
body .hhv4-pan .hhv-mc em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.45!important;
  text-align:center!important;overflow-wrap:anywhere!important}
body .hhv4-pan .hhv-mc--ji{border-top-color:var(--jade-deep)!important;background:linear-gradient(180deg,#fff 0%,#F7FBF9 100%)!important}
body .hhv4-pan .hhv-mc--ji b{color:var(--jade-deep)!important}
body .hhv4-pan .hhv-mc--xiong{border-top-color:var(--cinnabar)!important;background:linear-gradient(180deg,#fff 0%,#FDF8F6 100%)!important}
body .hhv4-pan .hhv-mc--xiong b{color:var(--cinnabar)!important}
body .hhv4-pan .hhv-mc--flat{border-top-color:var(--line2)!important}
body .hhv4-pan .hhv-mc--flat b{color:var(--ink2)!important}
body .hhv4-pan .hhv-total{display:flex!important;align-items:center!important;padding:0!important;
  background:var(--fox-wash)!important;border-top:1pt solid var(--fox-deep)!important}
body .hhv4-total-in{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:1.6mm 4mm!important;
  width:100%!important;padding:3.2mm 4mm!important}
body .hhv4-tk{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;
  letter-spacing:.18em!important;color:var(--fox-deep)!important}
body .hhv4-tv{font-family:var(--serif)!important;font-size:15pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.2!important}
body .hhv4-tc{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:7pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--ink2)!important}

/* —— 1.2 四柱全量谱 v4：四栏发丝格 + 五行干支 + 主星/藏干签 —— */
body .hh-pillars.hhv4-pillars{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
  gap:1px!important;padding:0!important;background:var(--line)!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .hhv4-pillars>.hh-cap{grid-column:1/-1!important;margin:0!important;padding:2.8mm 4mm 2.2mm!important;
  background:var(--paper-warm)!important;border-bottom:.5pt solid var(--line)!important}
body .hhv4-pillars>.hh-p{display:flex!important;flex-direction:column!important;min-width:0!important;
  padding:0!important;background:#fff!important;border:0!important;box-shadow:none!important}
body .hhv4-pillars .hhv4-ph{display:flex!important;align-items:center!important;justify-content:center!important;
  gap:1.4mm!important;padding:1.8mm 2mm!important;background:var(--paper-deep)!important;
  border-bottom:.5pt solid var(--line)!important}
body .hhv4-pillars .hhv4-ph b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;
  letter-spacing:.24em!important;text-indent:.24em!important;color:var(--ink)!important;line-height:1.3!important}
body .hhv4-pillars .hhv4-assume{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.08em!important;color:var(--ochre)!important;
  border:.5pt solid var(--ochre)!important;padding:0 1mm!important;line-height:1.5!important}
body .hhv4-pillars .hh-person{display:flex!important;flex-direction:column!important;gap:1.4mm!important;
  min-width:0!important;padding:2.6mm 2.8mm 2.8mm!important;margin:0!important;border:0!important;
  background:#fff!important}
body .hhv4-pillars .hhv4-person--m{background:#FAFCFB!important;border-top:1.6pt solid var(--jade-deep)!important}
body .hhv4-pillars .hhv4-person--f{background:#FFFCF8!important;border-top:1.6pt solid var(--fox-deep)!important}
body .hhv4-pillars .hh-person-top{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .hhv4-pillars .hh-tag{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.08em!important;padding:.2mm 1mm!important;border:.5pt solid currentColor!important;
  background:#fff!important;line-height:1.5!important}
body .hhv4-pillars .hhv4-person--m .hh-tag{color:var(--jade-deep)!important}
body .hhv4-pillars .hhv4-person--f .hh-tag{color:var(--fox-deep)!important}
body .hhv4-pillars .hh-person-top b{display:inline-flex!important;gap:.5mm!important;line-height:1!important}
body .hhv4-pillars .hhv4-gz{font-style:normal!important;font-family:var(--serif)!important;
  font-size:16pt!important;font-weight:800!important;line-height:1.05!important}
body .hhv4-pillars .hhp-shen{display:flex!important;flex-direction:column!important;gap:1mm!important;margin:0!important}
body .hhv4-pillars .hhp-main{display:flex!important;align-items:center!important;gap:1.4mm!important}
body .hhv4-pillars .hhp-main>em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;
  font-weight:800!important;letter-spacing:.12em!important;color:var(--muted)!important;
  border:.5pt solid var(--line2)!important;padding:0 .8mm!important;line-height:1.5!important}
body .hhv4-pillars .hhp-main b{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
  color:var(--ink)!important;line-height:1.4!important}
body .hhv4-pillars .hhv4-person--m .hhp-main b{color:var(--jade-deep)!important}
body .hhv4-pillars .hhv4-person--f .hhp-main b{color:var(--fox-deep)!important}
body .hhv4-pillars .hhp-hid{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.6mm 1.8mm!important}
body .hhv4-pillars .hhp-hid>em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.2pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .hhv4-pillars .hhp-hg{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
  color:var(--ink2)!important;line-height:1.6!important;white-space:nowrap!important}
body .hhv4-pillars .hhp-hg i{font-style:normal!important;margin-left:.5mm!important;font-weight:800!important}

/* —— 1.3 六维评鉴 v4：定性方章 + 合览条 + 结论带 —— */
body .hh-dims.hhv4-dims{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;padding:0!important;background:var(--line)!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .hhv4-dims>.hh-cap{grid-column:1/-1!important;margin:0!important;padding:2.8mm 4mm 2.2mm!important;
  background:var(--paper-warm)!important;border-bottom:.5pt solid var(--line)!important}
body .hhv4-dimsum{grid-column:1/-1!important;display:flex!important;align-items:center!important;flex-wrap:wrap!important;
  gap:1.6mm 3.4mm!important;padding:2.4mm 4mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line)!important}
body .hhv4-ds-k{font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.18em!important;color:var(--muted)!important}
body .hhv4-ds-c{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
  font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:800!important;line-height:1.3!important}
body .hhv4-ds-c i{display:inline-block!important;width:1.5mm!important;height:1.5mm!important;background:currentColor!important}
body .hhv4-ds-c--ji{color:var(--jade-deep)!important}
body .hhv4-ds-c--xiong{color:var(--cinnabar)!important}
body .hhv4-ds-c--flat{color:var(--muted)!important}
body .hhv4-ds-verdict{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:9pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--fox-deep)!important}
body .hhv4-dims .hhv4-dim{display:flex!important;flex-direction:column!important;gap:1.6mm!important;
  min-width:0!important;padding:3.4mm 4mm 3.6mm!important;background:#fff!important;border:0!important;
  border-radius:0!important;box-shadow:none!important;border-top:2.4pt solid var(--line2)!important}
body .hhv4-dims .hhv4-dim--ji{border-top-color:var(--jade-deep)!important;background:linear-gradient(180deg,#fff 0%,#F8FCFA 100%)!important}
body .hhv4-dims .hhv4-dim--xiong{border-top-color:var(--cinnabar)!important;background:linear-gradient(180deg,#fff 0%,#FDF9F7 100%)!important}
body .hhv4-dims .hhv4-dim--flat{border-top-color:var(--line2)!important;background:#fff!important}
body .hhv4-dims .hhv4-dim header{display:flex!important;align-items:center!important;justify-content:space-between!important;
  gap:2mm!important;padding-bottom:1.6mm!important;margin:0!important;border-bottom:.5pt solid var(--line)!important}
body .hhv4-dims .hhv4-dim header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.3!important}
body .hhv4-stamp{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  font-style:normal!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
  line-height:1!important;letter-spacing:.04em!important;border:.8pt solid currentColor!important;
  min-width:8mm!important;padding:.9mm 1.4mm!important;transform:rotate(-2deg)!important;white-space:nowrap!important}
body .hhv4-stamp--ji{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important;color:#fff!important}
body .hhv4-stamp--xiong{background:var(--cinnabar)!important;border-color:var(--cinnabar)!important;color:#fff!important}
body .hhv4-stamp--flat{background:#fff!important;border-color:var(--ink2)!important;color:var(--ink2)!important}
body .hhv4-dims .hhv-dim-rel{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  line-height:1.55!important;color:var(--ink)!important;margin:0!important}
body .hhv4-dims .hhv4-dim p{margin:auto 0 0!important;padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important;
  font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}
body .hhv4-dims .hh-total{grid-column:1/-1!important;display:flex!important;padding:0!important;margin:0!important;
  background:var(--fox-wash)!important;border:0!important;border-top:1pt solid var(--fox-deep)!important}
body .hhv4-dim-total-in{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:1.6mm 4mm!important;
  width:100%!important;padding:3mm 4mm!important}
body .hhv4-dim-total-in i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
  font-weight:800!important;letter-spacing:.18em!important;color:var(--fox-deep)!important}
body .hhv4-dim-total-in b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.2!important}
body .hhv4-dim-total-in span{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
  color:var(--ink2)!important;margin-left:auto!important}

/* —— 1.4 逐柱校勘 v4：三柱发丝格 + 柱头判词方章 —— */
body .hh-compare.hhv4-compare{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;padding:0!important;background:var(--line)!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .hhv4-compare>.hh-cap{grid-column:1/-1!important;margin:0!important;padding:2.8mm 4mm 2.2mm!important;
  background:var(--paper-warm)!important;border-bottom:.5pt solid var(--line)!important}
body .hhv4-compare .hhv4-cm{display:flex!important;flex-direction:column!important;gap:2mm!important;
  min-width:0!important;padding:3.2mm 4mm 3.4mm!important;margin:0!important;background:#fff!important;
  border:0!important;border-top:2.4pt solid var(--line2)!important;box-shadow:none!important}
body .hhv4-compare .hhv4-cm--ji{border-top-color:var(--jade-deep)!important}
body .hhv4-compare .hhv4-cm--xiong{border-top-color:var(--cinnabar)!important}
body .hhv4-compare .hhv4-cm>header{margin:0!important;padding:0!important;border:0!important}
body .hhv4-compare .hhv4-cm>header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.3!important}
body .hhv4-compare .hh-cm-pair{display:grid!important;grid-template-columns:1fr 1fr!important;gap:2mm!important;
  padding-bottom:2mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .hhv4-compare .hh-cm-pair span{display:flex!important;align-items:baseline!important;gap:1.4mm!important;
  font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;letter-spacing:.12em!important;color:var(--muted)!important}
body .hhv4-compare .hh-cm-pair span b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:800!important;
  letter-spacing:.04em!important;line-height:1.1!important}
body .hhv4-compare .hh-cm-pair span.m b{color:var(--jade-deep)!important}
body .hhv4-compare .hh-cm-pair span.f b{color:var(--fox-deep)!important}
body .hhv4-compare .hh-cm-row{display:grid!important;grid-template-columns:14mm minmax(0,1fr)!important;gap:2mm!important;
  align-items:baseline!important;padding:0!important;margin:0!important;border:0!important;
  font-family:var(--serif)!important;font-size:8.3pt!important;font-weight:600!important;line-height:1.72!important;
  color:var(--ink2)!important}
body .hhv4-compare .hh-cm-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .hhv4-compare .hh-cm-row b{color:var(--ink)!important;font-weight:700!important}
body .hhv4-compare .hh-cm-score{display:flex!important;align-items:center!important;justify-content:space-between!important;
  margin-top:auto!important;padding-top:2.2mm!important;border-top:.5pt solid var(--line)!important}
body .hhv4-compare .hh-cm-score i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important}

/* —— 4.2 品第谱 v4：六阶阶梯 + 本盘落档狐橙实填 —— */
body .hh-ranks.hhv4-ranks{border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;padding:0!important;background:#fff!important}
body .hhv4-ranks>.hh-cap{grid-column:1/-1!important;margin:0!important;padding:2.8mm 4mm 2.2mm!important;
  background:var(--paper-warm)!important;border-bottom:.5pt solid var(--line)!important}
body .hhv4-ranks .hhv4-rk-top{display:flex!important;align-items:center!important;padding:0!important;
  background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .hhv4-rk-hero{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:1.6mm 4mm!important;
  width:100%!important;padding:3.2mm 4mm 2.8mm!important}
body .hhv4-rk-k{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;
  letter-spacing:.18em!important;color:var(--muted)!important}
body .hhv4-rk-hero b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:800!important;
  color:var(--fox-deep)!important;line-height:1!important;letter-spacing:.08em!important}
body .hhv4-rk-note{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:9pt!important;font-weight:700!important;color:var(--ink2)!important}
body .hhv4-ranks .hh-rk-list{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;
  align-items:end!important;gap:1px!important;padding:4mm 4mm 0!important;background:#fff!important;
  border-top:0!important}
body .hhv4-ranks .hhv4-step{position:relative!important;display:flex!important;flex-direction:column!important;
  justify-content:flex-start!important;gap:1.2mm!important;min-width:0!important;padding:2.4mm 2.6mm 2.6mm!important;
  background:var(--paper-deep)!important;border:0!important;border-top:2pt solid var(--line2)!important;
  box-shadow:none!important}
body .hhv4-ranks .hhv4-step--1{min-height:20mm!important}
body .hhv4-ranks .hhv4-step--2{min-height:25mm!important}
body .hhv4-ranks .hhv4-step--3{min-height:30mm!important}
body .hhv4-ranks .hhv4-step--4{min-height:36mm!important}
body .hhv4-ranks .hhv4-step--5{min-height:41mm!important}
body .hhv4-ranks .hhv4-step--6{min-height:47mm!important}
body .hhv4-ranks .hhv4-step-lv{font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;
  letter-spacing:.14em!important;color:var(--faint)!important;line-height:1.3!important}
body .hhv4-ranks .hh-rk-name{font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:800!important;
  color:var(--muted)!important;line-height:1.25!important;letter-spacing:.08em!important}
body .hhv4-ranks .hh-rk-crit{font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;
  line-height:1.62!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .hhv4-ranks .hh-rk-crit b{color:var(--ink)!important}
body .hhv4-ranks .hhv4-step.current{background:linear-gradient(180deg,var(--fox-wash) 0%,#fff 100%)!important;
  border-top-color:var(--fox-deep)!important;box-shadow:inset 0 0 0 .5pt var(--fox)!important}
body .hhv4-ranks .hhv4-step.current .hh-rk-name{color:var(--fox-deep)!important;font-size:15pt!important}
body .hhv4-ranks .hhv4-step.current .hhv4-step-lv{color:var(--fox-deep)!important}
body .hhv4-ranks .hh-rk-cur{align-self:flex-start!important;margin-top:auto!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.06em!important;
  color:#fff!important;background:var(--fox-deep)!important;padding:.3mm 1.4mm!important;border:0!important;
  white-space:nowrap!important}

/* —— 4.3 六维一句话 v4：按吉/平/凶着色 —— */
body .hh-six.hhv4-six .hhv4-sx{position:relative!important;border-top:2pt solid var(--line2)!important;background:#fff!important}
body .hh-six.hhv4-six .hhv4-sx--ji{border-top-color:var(--jade-deep)!important;background:#FBFDFC!important}
body .hh-six.hhv4-six .hhv4-sx--xiong{border-top-color:var(--cinnabar)!important;background:#FEFBF9!important}
body .hh-six.hhv4-six .hhv4-sx-mark{position:absolute!important;right:3.4mm!important;top:2.6mm!important;
  display:inline-flex!important;align-items:center!important;justify-content:center!important;width:6mm!important;height:6mm!important;
  font-style:normal!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:800!important;
  border:.6pt solid currentColor!important;line-height:1!important;transform:rotate(-2deg)!important}
body .hh-six.hhv4-six .hhv4-sx--ji .hhv4-sx-mark{color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .hh-six.hhv4-six .hhv4-sx--xiong .hhv4-sx-mark{color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .hh-six.hhv4-six .hhv4-sx--flat .hhv4-sx-mark{color:var(--muted)!important;background:#fff!important}
body .hh-six.hhv4-six .hhv4-sx .hhv4-sx-mark+*{max-width:calc(100% - 8mm)!important}

/* —— 1.6 口径冲突 v4：对勘双栏 + 处理朱批 —— */
body .hh-clash .hh-cl{display:flex!important;flex-direction:column!important;gap:0!important;padding:0!important;
  background:#fff!important;border:0!important;box-shadow:none!important}
body .hh-clash .hh-cl>header{display:flex!important;align-items:center!important;gap:2mm!important;
  padding:2.4mm 3.4mm!important;margin:0!important;background:var(--paper-deep)!important;
  border-bottom:.5pt solid var(--line)!important}
body .hh-clash .hh-cl>header b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--ink)!important}
body .hh-clash .hh-cl>header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.6pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--cinnabar)!important;
  border:.5pt solid var(--cinnabar)!important;padding:.15mm 1.2mm!important}
body .hh-clash .hh-cl-main{padding:2.6mm 3.4mm 2mm!important;font-family:var(--serif)!important;
  font-size:10.6pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.5!important}
body .hh-clash .hh-cl-pair{display:grid!important;grid-template-columns:1fr 1fr!important;gap:1px!important;
  background:var(--line)!important;border-top:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important}
body .hh-clash .hh-cl-a,body .hh-clash .hh-cl-b{padding:2.2mm 3.4mm!important;background:#fff!important;
  font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .hh-clash .hh-cl-a{border-top:1.4pt solid var(--jade-deep)!important}
body .hh-clash .hh-cl-b{border-top:1.4pt solid var(--cinnabar)!important}
body .hh-clash .hh-cl-a i,body .hh-clash .hh-cl-b i{display:block!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.14em!important;
  color:var(--muted)!important;margin-bottom:.8mm!important}
body .hh-clash .hh-cl-fix{padding:2.4mm 3.4mm!important;background:var(--fox-wash)!important;
  border-left:1.6pt solid var(--fox-deep)!important;font-family:var(--serif)!important;font-size:8.6pt!important;
  font-weight:700!important;line-height:1.7!important;color:var(--ink)!important}
body .hh-clash .hh-cl-fix i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--fox-deep)!important;margin-right:1.6mm!important}

/* —— 1.5 影响总表 v4：编目签条更精致 —— */
body .hh-impact .hh-iw-card{padding:3mm 4.2mm 3.2mm!important}
body .hh-impact .hh-iw-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:7mm!important;height:7mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
  font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:800!important;color:var(--ink2)!important;
  letter-spacing:0!important;flex:0 0 7mm!important}
body .hh-impact .hh-iw-card h5{font-size:10.8pt!important}
body .hh-impact .hh-iw-val{font-family:var(--serif)!important;font-size:8.2pt!important}

/* —— 读法与底色 / 层次精讲微调 —— */
body .hh-legend .hh-lg-k{font-size:10.6pt!important}
body .hh-legend .hh-lg-v{font-size:9pt!important}
body .hh-notes .hh-nt-k{font-family:var(--serif)!important;font-size:9.4pt!important;letter-spacing:.1em!important}
body .hh-notes .hh-nt-v{font-size:9.2pt!important}
body .hh-why .hh-wh-no{font-family:var(--serif)!important;font-size:10pt!important}
body .hh-why .hh-wh-t{font-size:10.4pt!important}
body .hh-why .hhv4-wh-flag{display:none!important}

@media (max-width:860px){
  body .hhv4-pan .hhv-stage{grid-template-columns:1fr!important}
  body .hhv4-relbar{grid-template-columns:repeat(4,minmax(0,1fr))!important}
  body .hhv-rel-k{grid-column:1/-1!important;padding:1.2mm 4mm!important;justify-content:flex-start!important}
  body .hhv4-dims{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .hhv4-compare{grid-template-columns:1fr!important}
  body .hhv4-ranks .hh-rk-list{grid-template-columns:repeat(3,minmax(0,1fr))!important;row-gap:2mm!important}
  body .hhv4-ranks .hhv4-step{min-height:0!important}
}
@media (max-width:640px){
  body .hhv4-pillars{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body .hhv4-dims{grid-template-columns:1fr!important}
  body .hhv4-pan .hhv-metrics{grid-template-columns:repeat(3,minmax(0,1fr))!important}
  body .hhv4-ranks .hh-rk-list{grid-template-columns:1fr!important}
  body .hhv4-rk-note{flex:1 0 100%!important;margin-left:0!important}
}
"""

CSS_HH_V5 = r"""
/* ===== 14 合婚 v5 婚书合璧（2026-12-21）：阿拉伯年份/序号 + 纸本编辑重排 ===== */
body[data-hh-v5="1"] .hh-panel,
body[data-hh-v5="1"] .hh-pillars,
body[data-hh-v5="1"] .hh-dims,
body[data-hh-v5="1"] .hh-compare,
body[data-hh-v5="1"] .hh-three,
body[data-hh-v5="1"] .hh-years,
body[data-hh-v5="1"] .hh-clash,
body[data-hh-v5="1"] .hh-ranks{
  border-left:0!important;border-right:0!important;border-radius:0!important;box-shadow:none!important;background:#fff!important}

/* —— 通用题头：墨方印 + 衬线题 + 发丝线 —— */
body[data-hh-v5="1"] .hh-cap{
  display:flex!important;align-items:baseline!important;justify-content:space-between!important;flex-wrap:wrap!important;
  gap:1.8mm 4mm!important;margin:0!important;padding:2.8mm 0 2.4mm!important;background:transparent!important;
  border:0!important;border-bottom:.5pt solid var(--ink)!important;text-align:left!important}
body[data-hh-v5="1"] .hh-cap b{display:inline-flex!important;align-items:center!important;gap:2.2mm!important;
  font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;letter-spacing:.14em!important;
  color:var(--ink)!important;line-height:1.35!important}
body[data-hh-v5="1"] .hh-cap b::before{content:none!important;display:none!important}
body[data-hh-v5="1"] .hh-cap span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
  letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.55!important;text-align:right!important;
  margin-left:auto!important;max-width:72%!important}
body[data-hh-v5="1"] .hh-cap b > i,
body[data-hh-v5="1"] .hh-cap .xv-seal,
body[data-hh-v5="1"] .hhv-sh .xv-seal{
  display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 4.8mm!important;
  width:4.8mm!important;height:4.8mm!important;padding:0!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:7.6pt!important;font-weight:800!important;letter-spacing:0!important;color:#fff!important;background:var(--ink)!important;
  border:0!important;border-radius:0!important;transform:none!important;line-height:1!important;text-indent:0!important}
body[data-hh-v5="1"] .xv-seal--fox{background:var(--fox-deep)!important}
body[data-hh-v5="1"] .xv-seal--jade{background:var(--jade-deep)!important}
body[data-hh-v5="1"] .xv-seal--cin{background:var(--cinnabar)!important}

/* —— 1.1 两造合婚双盘 v5 —— */
body[data-hh-v5="1"] figure.hhv4-pan{margin:4mm 0 6mm!important;padding:0!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;background:#fff!important;
  box-shadow:none!important;border-radius:0!important;overflow:hidden!important}
body[data-hh-v5="1"] figure.hhv4-pan > .pan-cap.hh-cap{padding:2.8mm 0 2.4mm!important;background:transparent!important;
  border:0!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] figure.hhv4-pan > .pan-cap.hh-cap b{font-size:11pt!important;letter-spacing:.14em!important;color:var(--ink)!important}
body[data-hh-v5="1"] figure.hhv4-pan > .pan-cap.hh-cap span{font-family:var(--sans)!important;font-size:6.4pt!important;
  color:var(--muted)!important;letter-spacing:.08em!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-stage{grid-template-columns:minmax(0,1fr) 28mm minmax(0,1fr)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-side{background:#fff!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-sh{padding:3mm 0 2.4mm!important;background:transparent!important;
  border-bottom:.5pt solid var(--line)!important;gap:2mm!important;justify-content:flex-start!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-f .hhv-sh{justify-content:flex-end!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-sh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-sh span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
  letter-spacing:.08em!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-m .hhv-pillars{border-top:1.4pt solid var(--jade-deep)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-f .hhv-pillars{border-top:1.4pt solid var(--fox-deep)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-pillars{background:var(--line)!important;gap:1px!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-pillar{position:relative!important;padding:4mm 1mm 3.4mm!important;gap:1.4mm!important;
  background:#fff!important;border-top:0!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-pillar>span{font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.3em!important;text-indent:.3em!important;color:var(--faint)!important;line-height:1.2!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-pillar>b{gap:.2mm!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-pillar>b i{font-family:var(--serif)!important;font-size:18.5pt!important;font-weight:800!important;
  line-height:1.02!important;color:var(--wx,var(--ink))!important}
body[data-hh-v5="1"] .hhv4-pan .hhv4-ts{font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;
  font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.3!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-pillar.hhv-assume{background:#FCFBF7!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-pillar.hhv-assume>b i{opacity:.5!important}
body[data-hh-v5="1"] .hhv4-pan .hhv5-assume{position:absolute!important;right:1.2mm!important;top:2.4mm!important;
  margin:0!important;padding:0 .6mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.2pt!important;
  font-weight:800!important;letter-spacing:.06em!important;color:var(--ochre)!important;border:.5pt solid var(--ochre)!important;
  line-height:1.5!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mid{background:#FCFBF7!important;border-left:.5pt solid var(--line)!important;
  border-right:.5pt solid var(--line)!important;gap:2.4mm!important;padding:5mm 1.4mm!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mid .xv-seal{flex:0 0 6.2mm!important!important;width:6.2mm!important;height:6.2mm!important;
  font-size:9pt!important;background:var(--fox-deep)!important;color:#fff!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mid b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:800!important;
  letter-spacing:.24em!important;text-indent:.24em!important;color:var(--ink)!important;line-height:1.5!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mid span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
  letter-spacing:.16em!important;color:var(--faint)!important;line-height:1.8!important}
body[data-hh-v5="1"] .hhv4-relbar{display:grid!important;grid-template-columns:22mm repeat(4,minmax(0,1fr))!important;
  gap:0!important;background:#fff!important;border-top:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel-k{display:flex!important;align-items:center!important;justify-content:flex-start!important;
  padding:0 0 0 3mm!important;background:#FAF9F6!important;border-right:.5pt solid var(--line)!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel{gap:.7mm!important;padding:2.4mm 1mm!important;background:#fff!important;
  border-right:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel:last-child{border-right:0!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel b{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.18em!important;color:var(--faint)!important;line-height:1.3!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel i{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
  line-height:1.4!important;color:var(--ink2)!important;white-space:nowrap!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel--ji i{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel--xiong i{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel--mix i{color:var(--ochre)!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel--assume{background:#FCFBF8!important}
body[data-hh-v5="1"] .hhv4-relbar .hhv-rel--assume i{font-size:7.4pt!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-info{border-top:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-irow{grid-template-columns:minmax(0,1fr) 26mm minmax(0,1fr)!important;
  background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-irow b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:800!important;
  letter-spacing:.04em!important;line-height:1.5!important;padding:2.6mm 0!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-irow b.m{color:var(--jade-deep)!important;text-align:left!important;padding-right:4mm!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-irow b.f{color:var(--fox-deep)!important;text-align:right!important;padding-left:4mm!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-irow i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.2em!important;text-indent:.2em!important;color:var(--muted)!important;
  background:#FAF9F6!important;align-self:stretch!important;display:flex!important;align-items:center!important;
  justify-content:center!important;padding:2.4mm 1mm!important;border-left:.5pt solid var(--line)!important;
  border-right:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-metrics{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;
  gap:0!important;background:#fff!important;border-top:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc{padding:3.2mm 1mm 3.4mm!important;background:#fff!important;gap:.8mm!important;
  border-top:2pt solid var(--line2)!important;border-right:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc:last-child{border-right:0!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.16em!important;text-indent:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:800!important;
  line-height:1.15!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc em{font-style:normal!important;font-family:var(--serif)!important;font-size:6.2pt!important;
  font-weight:600!important;letter-spacing:.02em!important;color:var(--muted)!important;line-height:1.45!important;
  text-align:center!important;overflow-wrap:anywhere!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc--ji{border-top-color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc--ji b{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc--xiong{border-top-color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc--xiong b{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv-mc--flat b{color:var(--ink2)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv4-total{display:block!important;padding:0!important;background:#FCFAF7!important;
  border-top:1pt solid var(--ink)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv4-total-in{display:flex!important;align-items:baseline!important;gap:4mm!important;
  width:100%!important;padding:4mm 0 4.2mm!important}
body[data-hh-v5="1"] .hhv4-pan .hhv4-tk{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
  font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;letter-spacing:.2em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-pan .hhv4-tk::before{content:""!important;display:inline-block!important;width:2mm!important;height:2mm!important;background:var(--fox-deep)!important}
body[data-hh-v5="1"] .hhv4-pan .hhv4-tv{font-family:var(--serif)!important;font-size:19pt!important;font-weight:900!important;
  letter-spacing:.06em!important;color:var(--ink)!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-pan .hhv4-tc{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:7.2pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink2)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-pan > .xv-foot{display:none!important}

/* —— 序号通用 —— */
body[data-hh-v5="1"] .hh5-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--faint)!important;line-height:1!important;flex:0 0 auto!important}

/* —— 1.2 四柱全量谱 v5 —— */
body[data-hh-v5="1"] .hhv4-pillars.hh5-pillars{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
  gap:0!important;padding:0!important;margin:4mm 0 6mm!important;background:#fff!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important}
body[data-hh-v5="1"] .hhv4-pillars > .hh-cap{grid-column:1/-1!important;padding:2.8mm 0 2.4mm!important;
  background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hhv4-pillars .hh5-p{display:flex!important;flex-direction:column!important;min-width:0!important;
  padding:0 3.4mm!important;background:#fff!important;border:0!important;box-shadow:none!important}
body[data-hh-v5="1"] .hhv4-pillars .hh5-p:first-of-type{padding-left:0!important}
body[data-hh-v5="1"] .hhv4-pillars .hh5-p:last-of-type{padding-right:0!important}
body[data-hh-v5="1"] .hhv4-pillars .hh5-p + .hh5-p{border-left:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pillars .hhv4-ph{display:flex!important;align-items:baseline!important;justify-content:flex-start!important;
  gap:2mm!important;padding:2.6mm 0 2.1mm!important;background:transparent!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pillars .hhv4-ph b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--ink)!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-pillars .hhv4-assume{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.4pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--ochre)!important;
  border:.5pt solid var(--ochre)!important;padding:0 1mm!important;line-height:1.5!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-pillars .hh-person{display:flex!important;flex-direction:column!important;gap:1.4mm!important;
  min-width:0!important;padding:2.8mm 0 3.2mm!important;margin:0!important;border:0!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-pillars .hh-person + .hh-person{border-top:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-pillars .hh-person-top{display:flex!important;align-items:center!important;gap:2.6mm!important}
body[data-hh-v5="1"] .hhv4-pillars .hh-tag{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  flex:0 0 4.6mm!important!important;width:4.6mm!important;height:4.6mm!important;padding:0!important;border:0!important;
  font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:800!important;
  line-height:1!important;letter-spacing:0!important;color:#fff!important}
body[data-hh-v5="1"] .hhv4-pillars .hhv4-person--m .hh-tag{background:var(--jade-deep)!important;color:#fff!important}
body[data-hh-v5="1"] .hhv4-pillars .hhv4-person--f .hh-tag{background:var(--fox-deep)!important;color:#fff!important}
body[data-hh-v5="1"] .hhv4-pillars .hh-person-top b{display:inline-flex!important;gap:.8mm!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-pillars .hhv4-gz{font-family:var(--serif)!important;font-size:20pt!important;font-weight:800!important;
  line-height:1!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-shen{display:flex!important;flex-direction:column!important;gap:1.4mm!important;margin:0!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-main{display:flex!important;align-items:baseline!important;gap:1.8mm!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-main>em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--faint)!important;border:0!important;padding:0!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-main b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:800!important;
  color:var(--ink)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-hid{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.6mm 2mm!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-hid>em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--faint)!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-hg{display:inline-flex!important;align-items:baseline!important;gap:.6mm!important;
  font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;color:var(--ink2)!important;
  line-height:1.6!important;white-space:nowrap!important}
body[data-hh-v5="1"] .hhv4-pillars .hhp-hg i{font-style:normal!important;font-family:var(--serif)!important;font-size:8.4pt!important;
  font-weight:800!important;margin-left:0!important}

/* —— 1.3 六维评鉴 v5 —— */
body[data-hh-v5="1"] .hhv4-dims.hh5-dims{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:0!important;padding:0!important;margin:4mm 0 6mm!important;background:#fff!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important}
body[data-hh-v5="1"] .hhv4-dims > .hh-cap{grid-column:1/-1!important;padding:2.8mm 0 2.4mm!important;
  background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-dimsum{grid-column:1/-1!important;display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;
  gap:2mm 5mm!important;padding:2.4mm 0!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-k{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;
  letter-spacing:.2em!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hh5-ds-stats{display:inline-flex!important;align-items:baseline!important;gap:6mm!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-c{display:inline-flex!important;align-items:baseline!important;gap:1mm!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-c i{display:inline-block!important;width:1.6mm!important;height:1.6mm!important;
  margin-right:.4mm!important;background:currentColor!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-c b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:800!important;
  line-height:1!important;color:currentColor!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-c em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.8pt!important;
  font-weight:700!important;color:currentColor!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-c--ji{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-c--xiong{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-dimsum .hhv4-ds-c--flat{color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-dimsum .hh5-ds-note{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.2pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim{display:flex!important;flex-direction:column!important;gap:1.6mm!important;min-width:0!important;
  padding:3.4mm 4mm 3.6mm!important;background:#fff!important;border:0!important;border-top:1.8pt solid var(--line2)!important;
  border-radius:0!important;box-shadow:none!important}
body[data-hh-v5="1"] .hhv4-dims article.hhv4-dim:nth-of-type(3n+2),
body[data-hh-v5="1"] .hhv4-dims article.hhv4-dim:nth-of-type(3n+3){border-left:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim--ji{border-top-color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim--xiong{border-top-color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim--flat{border-top-color:var(--line2)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim header{display:flex!important;align-items:center!important;gap:2mm!important;
  padding:0 0 1.8mm!important;margin:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim header b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.3!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-stamp,
body[data-hh-v5="1"] .hhv4-compare .hhv4-stamp{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  margin-left:auto!important;min-width:8mm!important;padding:.9mm 1.5mm!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:800!important;letter-spacing:.06em!important;
  line-height:1.1!important;border:1pt solid currentColor!important;border-radius:0!important;transform:rotate(-2deg)!important;
  white-space:nowrap!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-stamp--ji,
body[data-hh-v5="1"] .hhv4-compare .hhv4-stamp--ji{color:var(--jade-deep)!important;background:#fff!important;border-color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-stamp--xiong,
body[data-hh-v5="1"] .hhv4-compare .hhv4-stamp--xiong{color:var(--cinnabar)!important;background:#fff!important;border-color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-stamp--flat,
body[data-hh-v5="1"] .hhv4-compare .hhv4-stamp--flat{color:var(--ink2)!important;background:#fff!important;border-color:var(--ink2)!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim .hh-dim-rel{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:800!important;
  line-height:1.58!important;color:var(--ink)!important;margin:0!important;text-wrap:balance!important}
body[data-hh-v5="1"] .hhv4-dims .hhv4-dim p{margin:auto 0 0!important;padding-top:1.6mm!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.9pt!important;
  font-weight:600!important;line-height:1.75!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hhv4-dims .hh-total{grid-column:1/-1!important;display:flex!important;align-items:baseline!important;
  flex-wrap:wrap!important;gap:1.8mm 3.4mm!important;width:100%!important;box-sizing:border-box!important;height:auto!important;
  padding:3.2mm 0 3.4mm!important;margin:0!important;background:#FCFAF7!important;border:0!important;
  border-top:1pt solid var(--ink)!important;overflow:visible!important}
body[data-hh-v5="1"] .hhv4-dims .hh-total > i{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;
  letter-spacing:.2em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-dims .hh-total > i::before{content:""!important;display:inline-block!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox-deep)!important}
body[data-hh-v5="1"] .hhv4-dims .hh-total > b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:900!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-dims .hh-total > span{margin-left:auto!important;font-family:var(--serif)!important;font-size:8pt!important;
  font-weight:700!important;color:var(--ink2)!important}

/* —— 1.4 四柱对勘谱 v5.3：左轨行标 + 四柱列 + 六行对齐（替旧四卡） —— */
body[data-hh-v5="1"] .hhv4-compare.hh5-compare{--cm-rows:10.5mm 16mm 16mm 12mm 11mm 14mm;display:grid!important;
  grid-template-columns:19mm repeat(4,minmax(0,1fr))!important;gap:1px!important;padding:0!important;margin:4mm 0 6mm!important;
  background:var(--line)!important;border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:.5pt solid var(--line2)!important}
body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="3"]{grid-template-columns:19mm repeat(3,minmax(0,1fr))!important}
body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="2"]{grid-template-columns:19mm repeat(2,minmax(0,1fr))!important}
body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="1"]{grid-template-columns:19mm minmax(0,1fr)!important}
body[data-hh-v5="1"] .hh5-compare > .hh-cap{grid-column:1/-1!important;padding:2.8mm 0 2.4mm!important;
  background:#fff!important;border:0!important;margin:0!important}
body[data-hh-v5="1"] .hh5-compare > .hh5-cm-rail{display:grid!important;grid-template-rows:var(--cm-rows)!important;
  gap:1px!important;min-width:0!important;background:var(--line)!important;margin:0!important;padding:0!important}
body[data-hh-v5="1"] .hh5-cmr{display:flex!important;align-items:center!important;gap:1.3mm!important;
  padding:0 2.4mm!important;background:#FAF9F6!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.2!important;
  white-space:nowrap!important;min-width:0!important}
body[data-hh-v5="1"] .hh5-cmr::before{content:""!important;display:inline-block!important;flex:0 0 1.4mm!important;
  width:1.4mm!important;height:1.4mm!important;background:currentColor!important;opacity:.28!important}
body[data-hh-v5="1"] .hh5-cmr--hd{color:var(--faint)!important}
body[data-hh-v5="1"] .hh5-cmr--hd::before{display:none!important}
body[data-hh-v5="1"] .hh5-cmr--m{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-cmr--m::before{background:var(--jade-deep)!important;opacity:1!important}
body[data-hh-v5="1"] .hh5-cmr--f{color:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-cmr--f::before{background:var(--fox-deep)!important;opacity:1!important}
body[data-hh-v5="1"] .hh5-cmr--vd{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-cmr--vd::before{background:var(--cinnabar)!important;opacity:1!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm{display:grid!important;grid-template-rows:var(--cm-rows)!important;
  gap:1px!important;min-width:0!important;margin:0!important;padding:0!important;background:var(--line)!important;
  border:0!important;box-shadow:none!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > header{display:flex!important;align-items:center!important;gap:1.8mm!important;
  min-width:0!important;padding:0 3mm!important;margin:0!important;background:#fff!important;border:0!important}
body[data-hh-v5="1"] .hh5-cm-no{font-family:var(--num)!important;font-size:5.8pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--faint)!important;line-height:1!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > header b{font-family:var(--serif)!important;font-size:12pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1!important}
body[data-hh-v5="1"] .hh5-cm-sub{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important;
  line-height:1.2!important;white-space:nowrap!important}
body[data-hh-v5="1"] .hh5-cm-assume{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.2pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--ochre)!important;
  border:.5pt solid var(--ochre)!important;padding:.2mm 1mm!important;line-height:1.4!important;background:#fff!important}
body[data-hh-v5="1"] .hh5-cm-gz{display:flex!important;align-items:center!important;gap:2.2mm!important;
  min-width:0!important;padding:0 3mm!important;margin:0!important;border:0!important}
body[data-hh-v5="1"] .hh5-cm-gz--m{background:#FAFCFB!important}
body[data-hh-v5="1"] .hh5-cm-gz--f{background:#FFFAF4!important}
body[data-hh-v5="1"] .hh5-cm-sex{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  flex:0 0 4.8mm!important;width:4.8mm!important;height:4.8mm!important;font-family:var(--serif)!important;
  font-size:7.2pt!important;font-weight:800!important;color:#fff!important;line-height:1!important;letter-spacing:0!important}
body[data-hh-v5="1"] .hh5-cm-gz--m .hh5-cm-sex{background:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-cm-gz--f .hh5-cm-sex{background:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-cm-gz > b{display:inline-flex!important;align-items:baseline!important;gap:.9mm!important;
  min-width:0!important;line-height:1!important}
body[data-hh-v5="1"] .hh5-cm-gz > b i{font-style:normal!important;font-family:var(--serif)!important;
  font-size:20pt!important;font-weight:800!important;line-height:1!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-row{display:flex!important;align-items:center!important;
  min-width:0!important;padding:0 3mm!important;margin:0!important;background:#fff!important;border:0!important;
  font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.55!important;
  color:var(--ink2)!important;text-wrap:pretty!important;line-break:strict!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-row > i{display:none!important}
body[data-hh-v5="1"] .hh5-compare .hh5-cm-tx{display:block!important;min-width:0!important;
  text-wrap:balance!important;line-break:strict!important}
body[data-hh-v5="1"] .hh5-compare .hh5-cm-fn{font-family:var(--sans)!important;font-size:6.5pt!important;
  font-weight:600!important;letter-spacing:0!important;color:var(--muted)!important;white-space:nowrap!important;
  line-height:1.5!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-row b{color:var(--ink)!important;font-weight:800!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh5-cm-zhi{font-size:8.8pt!important;font-weight:700!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-score{display:flex!important;align-items:center!important;
  justify-content:flex-start!important;padding:0 3mm!important;margin:0!important;border:0!important;
  background:#FCFBF8!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm--ji > .hh-cm-score{background:#F7FBF9!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm--xiong > .hh-cm-score{background:#FDF6F4!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-score > i{display:none!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-stamp{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  min-width:12mm!important;margin:0!important;padding:1mm 2mm!important;font-family:var(--serif)!important;
  font-size:9.4pt!important;font-weight:800!important;letter-spacing:.1em!important;line-height:1!important;
  border:1pt solid currentColor!important;border-radius:0!important;background:#fff!important;transform:none!important;
  white-space:nowrap!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-stamp--flat{color:var(--ink2)!important;border-color:var(--line2)!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-stamp--ji{color:var(--jade-deep)!important;border-color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-compare .hhv4-stamp--xiong{color:var(--cinnabar)!important;border-color:var(--cinnabar)!important}

/* —— 1.2 两造底色 v5：两造立谱 + 结构批注 —— */
body[data-hh-v5="1"] .hh-notes.hh5-notes{margin:4mm 0 6mm!important;padding:0 0 1mm!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important}
body[data-hh-v5="1"] .hh5-notes > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0!important;margin:0!important;padding:0!important;background:#fff!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt{display:flex!important;flex-direction:column!important;min-width:0!important;
  padding:3.2mm 4mm 3.2mm 0!important;background:#fff!important;border:0!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt--f{padding:3.2mm 0 3.2mm 4mm!important;border-left:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt > header{display:flex!important;align-items:center!important;gap:2.2mm!important;
  padding:0 0 2mm!important;margin:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:5mm!important;height:5mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:7.4pt!important;font-weight:800!important;line-height:1!important;color:#fff!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt--m .hh5-seal{background:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt--f .hh5-seal{background:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt > header b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-main{display:flex!important;align-items:baseline!important;gap:2.4mm!important;margin:2.4mm 0 0!important;}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-k{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.16em!important;color:var(--faint)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-main b{font-family:var(--serif)!important;font-size:16.5pt!important;font-weight:900!important;
  line-height:1!important;letter-spacing:.04em!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt--m .hh5-nt-main b{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt--f .hh5-nt-main b{color:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-main em{font-style:normal!important;font-family:var(--serif)!important;font-size:8.6pt!important;
  font-weight:700!important;letter-spacing:.06em!important;color:var(--ink2)!important;padding:.4mm 1.6mm!important;
  border:.5pt solid var(--line2)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-kv{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0 5mm!important;margin:2.4mm 0 0!important;padding:0!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-kv > div{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
  padding:1.5mm 0!important;border-top:.5pt dotted var(--line2)!important;margin:0!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-kv dt{flex:0 0 8mm!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--faint)!important;line-height:1.8!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-kv dd{margin:0!important;font-family:var(--serif)!important;font-size:8.5pt!important;
  font-weight:700!important;line-height:1.6!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-kv dd.good{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-kv dd.bad{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-notes{display:block!important;margin:0!important;padding:0!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-note{display:grid!important;grid-template-columns:26mm minmax(0,1fr)!important;
  gap:0 4mm!important;align-items:baseline!important;padding:2.6mm 0 2.8mm!important;margin:0!important;
  border-top:.5pt solid var(--line)!important;background:#fff!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-nk{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.7!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-nv{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
  line-height:1.8!important;color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-notes .hh5-nt-nv b{color:var(--ink)!important;font-weight:800!important}
body[data-hh-v5="1"] .hh5-notes.hh5-notes--plain .hh-nt{display:grid!important;grid-template-columns:26mm minmax(0,1fr)!important;
  gap:4mm!important;align-items:baseline!important;padding:3.2mm 0!important;border-top:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-notes.hh5-notes--plain .hh-nt-k{font-family:var(--serif)!important;font-size:9.6pt!important;
  font-weight:800!important;color:var(--fox-deep)!important;letter-spacing:.06em!important}
body[data-hh-v5="1"] .hh5-notes.hh5-notes--plain .hh-nt-v{margin:0!important;font-family:var(--serif)!important;
  font-size:9pt!important;font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}

/* —— 4.3 六维一句话 v5 —— */
body[data-hh-v5="1"] .hh-six.hhv4-six{display:block!important;margin:4mm 0 6mm!important;padding:0 0 1mm!important;
  background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important}
body[data-hh-v5="1"] .hhv4-six > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hhv4-six .hh-sx-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx{position:relative!important;display:grid!important;grid-template-columns:auto 1fr auto!important;
  column-gap:2.4mm!important;align-items:center!important;padding:3mm 3.6mm 3.2mm!important;background:#fff!important;
  border:0!important;border-top:1.6pt solid var(--line2)!important;border-radius:0!important;box-shadow:none!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx:nth-child(even){border-left:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx--ji{border-top-color:var(--jade-deep)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx--xiong{border-top-color:var(--cinnabar)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx--flat{border-top-color:var(--line2)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-six .hh-sx-no{grid-column:1!important;font-family:var(--num)!important;font-size:7pt!important;
  font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-six .hh-sx-dim{grid-column:2!important;font-family:var(--serif)!important;font-size:10.2pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx-mark{grid-column:3!important;position:static!important;display:inline-flex!important;
  align-items:center!important;justify-content:center!important;min-width:7.6mm!important;height:5.4mm!important;padding:0 1.4mm!important;
  font-style:normal!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:800!important;
  border:1pt solid currentColor!important;border-radius:0!important;line-height:1!important;transform:rotate(-2deg)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx--ji .hhv4-sx-mark{color:var(--jade-deep)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx--xiong .hhv4-sx-mark{color:var(--cinnabar)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx--flat .hhv4-sx-mark{color:var(--ink2)!important;background:#fff!important}
body[data-hh-v5="1"] .hhv4-six .hh-sx-main{grid-column:1/-1!important;margin:2.4mm 0 0!important;font-family:var(--serif)!important;
  font-size:9.2pt!important;font-weight:700!important;line-height:1.65!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hhv4-six .hh-sx-evi{grid-column:1/-1!important;display:block!important;margin-top:2.2mm!important;
  padding-top:1.8mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:7.9pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hhv4-six .hhv4-sx .hhv4-sx-mark+*{max-width:none!important}

/* —— 五 分歧并列 v5 —— */
body[data-hh-v5="1"] .hh-argue.hh5-argue{margin:4mm 0 6mm!important;padding:0 0 1mm!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important}
body[data-hh-v5="1"] .hh-argue.hh5-argue > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-cap{display:none!important}
body[data-hh-v5="1"] .hh-argue > .hh-three{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:0!important;margin:0!important;padding:0!important;background:#fff!important;border:0!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th{display:flex!important;flex-direction:column!important;min-width:0!important;
  padding:3mm 3.4mm 3.2mm!important;background:#fff!important;border:0!important;border-top:1.8pt solid var(--line2)!important;
  box-shadow:none!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th:first-of-type{padding-left:0!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th + .hh-th{border-left:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th.mid{border-top-color:var(--ochre)!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th.ji{border-top-color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th.xiong{border-top-color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th > header{padding:0 0 2.2mm!important;margin:0 0 2.4mm!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th > header b{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;letter-spacing:.08em!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh-argue .hh-th-do{display:block!important;font-family:var(--serif)!important;font-size:8.2pt!important;
  font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important;padding:0 0 2.2mm!important;
  border:0!important;border-bottom:.5pt dotted var(--line2)!important;background:transparent!important}
body[data-hh-v5="1"] .hh-argue .hh-th-do i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.8pt!important;font-weight:800!important;letter-spacing:.16em!important;color:var(--faint)!important;margin-bottom:.8mm!important}
body[data-hh-v5="1"] .hh-argue .hh-th-do b{color:var(--ink)!important;font-weight:800!important}
body[data-hh-v5="1"] .hh-argue .hh-th-res{margin:2.4mm 0 0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
  font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body[data-hh-v5="1"] .hh-argue .hh-th-res b{font-weight:800!important}
body[data-hh-v5="1"] .hh-argue .hh-th.mid .hh-th-res b{color:var(--ochre)!important}
body[data-hh-v5="1"] .hh-argue .hh-th.ji .hh-th-res b{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh-argue .hh-th.xiong .hh-th-res b{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-argue .verdict-card{margin:0!important;padding:0!important;background:#fff!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important}
body[data-hh-v5="1"] .hh5-argue .verdict-card .vc-head{display:flex!important;align-items:center!important;gap:1.8mm!important;
  margin:0!important;padding:2.2mm 0 1.8mm!important;background:transparent!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-argue .verdict-card .vc-head::before{content:""!important;display:inline-block!important;
  width:1.9mm!important;height:1.9mm!important;background:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-argue .verdict-card .vc-head span{font-family:var(--serif)!important;font-size:9.2pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important}
body[data-hh-v5="1"] .verdict-card .vc-body{padding:0!important}
body[data-hh-v5="1"] .verdict-card,
body[data-hh-v5="1"] .hh-panel{counter-reset:hhpt!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt{display:grid!important;grid-template-columns:32mm minmax(0,1fr)!important;
  gap:0 4.4mm!important;align-items:start!important;margin:0!important;padding:2.8mm 0!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:8.5pt!important;
  font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important;background:transparent!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt:last-child{border-bottom:0!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt .p-label{position:static!important;display:flex!important;
  align-items:baseline!important;gap:1.4mm!important;width:auto!important;height:auto!important;margin:0!important;
  padding:0!important;background:transparent!important;border:0!important;box-shadow:none!important;
  font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:800!important;line-height:1.7!important;
  color:var(--fox-deep)!important;letter-spacing:.02em!important;flex-wrap:wrap!important;text-align:left!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt .p-label::before{counter-increment:hhpt!important;
  content:counter(hhpt,decimal-leading-zero)!important;display:inline-block!important;position:static!important;
  width:auto!important;height:auto!important;min-width:0!important;margin:0!important;padding:0!important;
  background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;
  flex:0 0 auto!important;font-family:var(--num)!important;font-size:6pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.6!important}
body[data-hh-v5="1"] .hh5-pk{min-width:0!important;display:block!important;margin:0!important;padding:0!important;
  font:inherit!important;color:inherit!important;text-align:justify!important;text-justify:inter-ideograph!important;
  text-wrap:pretty!important;line-break:strict!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt b{color:var(--ink)!important;font-weight:700!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="白话"] .p-label{color:var(--jade-deep)!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="反例"] .p-label{color:var(--cinnabar)!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="落到你"] .p-label,
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="提醒"] .p-label,
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="套到"] .p-label{color:var(--ochre)!important}
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="依据"] .p-label,
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="原文"] .p-label,
body[data-hh-v5="1"] p.source-p.point.hh5-pt.hh5-pt[data-k*="怎么读"] .p-label{color:var(--muted)!important}

/* —— 四维交叉验证 v5 —— */
body[data-hh-v5="1"] .hh-cross.hh5-cross{margin:4mm 0 6mm!important;padding:0 0 1mm!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-cross > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0!important;padding:0!important;margin:0!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc{display:flex!important;flex-direction:column!important;padding:3.2mm 4mm 3.2mm!important;
  background:#fff!important;border:0!important;border-top:1.8pt solid var(--line2)!important;border-radius:0!important;box-shadow:none!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc:nth-child(even){border-left:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc.ok{border-top-color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc.mid{border-top-color:var(--ochre)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc.bad{border-top-color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-h{display:flex!important;align-items:center!important;flex-wrap:wrap!important;
  gap:1.4mm 2mm!important;padding:0 0 2mm!important;margin:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;
  color:var(--faint)!important;letter-spacing:.04em!important;margin-right:.4mm!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-h b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.3!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-verdict{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.06em!important;padding:.7mm 1.6mm!important;border:1pt solid currentColor!important;
  line-height:1.3!important;background:#fff!important;white-space:nowrap!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc.ok .hh-xc-verdict{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc.mid .hh-xc-verdict{color:var(--ochre)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc.bad .hh-xc-verdict{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-note{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:7.6pt!important;font-weight:800!important;color:#fff!important;background:var(--cinnabar)!important;
  padding:.4mm 1.8mm!important;line-height:1.5!important;letter-spacing:.08em!important;transform:rotate(-2deg)!important;
  display:inline-block!important;border:0!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-lanes{display:flex!important;flex-direction:column!important;gap:0!important;margin:0!important;padding:0!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-lane{display:grid!important;grid-template-columns:18mm minmax(0,1fr)!important;
  gap:2.4mm!important;align-items:baseline!important;padding:1.8mm 0!important;margin:0!important;background:transparent!important;
  border:0!important;border-bottom:.5pt dotted var(--line2)!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-lane:last-child{border-bottom:0!important;padding-bottom:0!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-lane i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.12em!important;color:var(--muted)!important;line-height:1.8!important}
body[data-hh-v5="1"] .hh5-cross .hh-xc-lane span{font-family:var(--serif)!important;font-size:8.2pt!important;
  font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}

/* —— 确定性三档 v5：三鉴证书 —— */
body[data-hh-v5="1"] .hh-cert.hh5-cert{margin:4mm 0 6mm!important;padding:0 0 1mm!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-cert > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row{display:grid!important;grid-template-columns:16mm minmax(0,1fr)!important;gap:5mm!important;
  align-items:start!important;padding:3mm 0!important;margin:0!important;background:transparent!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row:last-child{border-bottom:0!important}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row.ok{--ct-tone:var(--jade-deep)}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row.warn{--ct-tone:var(--ochre)}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row.bad{--ct-tone:var(--cinnabar)}
body[data-hh-v5="1"] .hh5-cert .hh-ct-i{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  writing-mode:vertical-rl!important;width:9mm!important;min-height:15mm!important;margin:0!important;padding:2mm 0!important;
  font-family:var(--serif)!important;font-size:9pt!important;font-weight:800!important;letter-spacing:.2em!important;
  line-height:1!important;color:var(--ct-tone)!important;border:1pt solid var(--ct-tone)!important;background:#fff!important;
  transform:rotate(-1.5deg)!important;align-self:center!important}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row p{margin:0!important;font-family:var(--serif)!important;font-size:8.5pt!important;
  font-weight:600!important;line-height:1.85!important;color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row p > b:first-child{display:block!important;margin-bottom:1.2mm!important;
  font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;letter-spacing:.04em!important;
  color:var(--ct-tone)!important;line-height:1.5!important}
body[data-hh-v5="1"] .hh5-cert .hh-ct-row p b{color:var(--ink)!important;font-weight:800!important}

/* —— 婚事窗口 v5：五年历书 —— */
body[data-hh-v5="1"] .hh5-years{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:0!important;
  padding:0!important;margin:4mm 0 6mm!important;background:#fff!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-years > .hh-cap{grid-column:1/-1!important;padding:2.8mm 0 2.4mm!important;
  background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr{display:flex!important;flex-direction:column!important;min-width:0!important;
  padding:3.2mm 3mm!important;margin:0!important;background:#fff!important;border:0!important;
  border-top:1.8pt solid var(--line2)!important;box-shadow:none!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr:nth-of-type(1){padding-left:0!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr:last-of-type{padding-right:0!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr + .hh5-yr{border-left:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr--good{border-top-color:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr--bad{border-top-color:var(--ochre)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr--mid{border-top-color:var(--line2)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr > header{display:flex!important;align-items:baseline!important;gap:2mm!important;
  order:2!important;padding:0!important;margin:0!important;background:transparent!important;border:0!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr > header b{font-family:var(--num)!important;font-size:14.5pt!important;font-weight:800!important;
  letter-spacing:-.01em!important;line-height:1!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr--good > header b{color:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr > header em{font-style:normal!important;font-family:var(--serif)!important;
  font-size:8.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr .hh-yr-wx{order:1!important;margin:0 0 1.4mm!important;padding:0!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.16em!important;
  color:var(--faint)!important;border:0!important;background:transparent!important;line-height:1.4!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr .hh-yrp{display:flex!important;flex-direction:column!important;align-items:flex-start!important;
  gap:.8mm!important;margin:0!important;padding:1.8mm 0!important;background:transparent!important;border:0!important;
  border-top:.5pt dotted var(--line2)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr .hh-yrp.m{order:3!important;margin-top:3mm!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr .hh-yrp.f{order:4!important;border-top:0!important;padding-top:0!important;padding-bottom:2.6mm!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp i{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
  flex:0 0 8mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp i::before{content:""!important;display:inline-block!important;width:1.3mm!important;
  height:1.3mm!important;background:var(--line2)!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp.m i::before{background:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp.f i::before{background:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp b{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:800!important;
  line-height:1.5!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp b.vgood{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp b.vbad{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-years .hh-yrp b.vmix{color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-years .hh-yr-obs{order:5!important;margin-top:auto!important;padding:2.6mm 0 0!important;
  background:transparent!important;border:0!important;border-top:.5pt solid var(--line)!important;
  font-family:var(--serif)!important;font-size:7.9pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-years .hh-yr-obs i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.6pt!important;font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important;margin-bottom:.8mm!important}
body[data-hh-v5="1"] .hh5-years .hh-yr-obs b{font-family:var(--serif)!important;font-size:8.1pt!important;font-weight:800!important;color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr--good .hh-yr-obs b{color:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-years .hh5-yr--bad .hh-yr-obs b{color:var(--ochre)!important}

/* —— 摩擦观察点 v5 —— */
body[data-hh-v5="1"] .hh-triggers.hh5-triggers{margin:4mm 0 6mm!important;padding:0 0 1mm!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-triggers > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-triggers .hh-tg{display:grid!important;grid-template-columns:14mm minmax(0,1fr)!important;
  gap:0 4mm!important;align-items:start!important;padding:3mm 0!important;margin:0!important;background:transparent!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-triggers .hh-tg:last-child{border-bottom:0!important}
body[data-hh-v5="1"] .hh5-triggers .hh-tg-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:7.2mm!important;height:7.2mm!important;font-family:var(--num)!important;font-size:7.2pt!important;font-weight:800!important;
  color:var(--cinnabar)!important;border:.8pt solid var(--cinnabar)!important;line-height:1!important;background:#fff!important;
  letter-spacing:.02em!important}
body[data-hh-v5="1"] .hh5-triggers .hh-tg-t{display:block!important;font-family:var(--serif)!important;font-size:10pt!important;
  font-weight:800!important;letter-spacing:.02em!important;color:var(--ink)!important;line-height:1.5!important;margin:0 0 1.4mm!important}
body[data-hh-v5="1"] .hh5-triggers .hh-tg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
  font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-triggers .hh-tg-v b{color:var(--cinnabar)!important;font-weight:800!important}

/* —— 4.2 品第谱 v5：六阶阶梯 —— */
body[data-hh-v5="1"] .hhv4-ranks.hh5-ranks{display:block!important;margin:4mm 0 6mm!important;padding:0 0 3.6mm!important;
  background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-ranks > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-top{display:block!important;padding:0!important;background:#fff!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-hero{display:flex!important;align-items:baseline!important;gap:3.4mm!important;
  width:100%!important;padding:3.2mm 0 3mm!important;}
body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-k{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.18em!important;color:var(--muted)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-k::before{content:""!important;display:inline-block!important;width:1.8mm!important;height:1.8mm!important;background:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-hero b{font-family:var(--serif)!important;font-size:18.5pt!important;font-weight:900!important;
  letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-note{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:8.4pt!important;font-weight:700!important;color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-ranks .hh-rk-list{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;
  align-items:stretch!important;gap:2.4mm!important;padding:3mm 0 0!important;margin:0!important;background:#fff!important;border:0!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step{position:relative!important;display:flex!important;flex-direction:column!important;
  justify-content:flex-start!important;min-width:0!important;min-height:0!important;gap:1mm!important;padding:0!important;
  background:transparent!important;border:0!important;box-shadow:none!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step::after{content:""!important;display:block!important;width:100%!important;
  margin-top:auto!important;background:#F4F3EF!important;border-top:1pt solid var(--line2)!important;border-radius:0!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step--1::after{height:7mm!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step--2::after{height:10mm!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step--3::after{height:13mm!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step--4::after{height:16mm!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step--5::after{height:19mm!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step--6::after{height:22mm!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step.current::after{background:var(--fox-wash)!important;border-top:2pt solid var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step-lv{font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;
  letter-spacing:.16em!important;color:var(--faint)!important;line-height:1.3!important}
body[data-hh-v5="1"] .hh5-ranks .hh-rk-name{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.25!important}
body[data-hh-v5="1"] .hh5-ranks .hh-rk-crit{font-family:var(--serif)!important;font-size:6.9pt!important;font-weight:600!important;
  line-height:1.62!important;color:var(--muted)!important;overflow-wrap:anywhere!important;min-height:10.5mm!important;}
body[data-hh-v5="1"] .hh5-ranks .hh-rk-crit b{color:var(--ink2)!important;font-weight:700!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step.current .hhv4-step-lv{color:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step.current .hh-rk-name{color:var(--fox-deep)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step.current .hh-rk-crit{color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-ranks .hhv4-step.current .hh-rk-crit b{color:var(--ink)!important}
body[data-hh-v5="1"] .hh5-ranks .hh-rk-cur{align-self:flex-start!important;margin:1.2mm 0 0!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.08em!important;
  color:#fff!important;background:var(--fox-deep)!important;padding:.5mm 1.4mm!important;border:0!important;
  white-space:nowrap!important;line-height:1.5!important}

/* —— 1.1 盘图读法 v5：读图三则（短导语 + 四格图版导览 + 符号印 + 要点账） —— */
body[data-hh-v5="1"] .hh-legend.hh-panel{margin:4mm 0 6mm!important;padding:0 0 1mm!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh-legend > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-lg{padding:2.8mm 0!important;grid-template-columns:30mm minmax(0,1fr)!important;
  gap:4mm!important;align-items:start!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body[data-hh-v5="1"] .hh5-lg:last-child{border-bottom:0!important}
body[data-hh-v5="1"] .hh5-lg .hh-lg-k{padding-top:.4mm!important;font-size:9pt!important;align-items:baseline!important;line-height:1.7!important}
body[data-hh-v5="1"] .hh5-lg .hh-lg-v{margin:0!important;min-width:0!important;font-family:var(--serif)!important;
  font-size:8.5pt!important;font-weight:600!important;line-height:1.88!important;color:var(--ink2)!important;
  text-wrap:pretty!important;line-break:strict!important;overflow-wrap:break-word!important}
body[data-hh-v5="1"] .hh5-lg .hh-lg-v b{color:var(--ink)!important;font-weight:800!important}
body[data-hh-v5="1"] .hh5-lg-lead{margin:0!important;padding:0!important;max-width:68ch!important;
  text-align:justify!important;text-justify:inter-ideograph!important;text-wrap:pretty!important;line-break:strict!important}
body[data-hh-v5="1"] .hh5-lg-nav{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0 6mm!important;margin:2.8mm 0 0!important;padding:2mm 0 0!important;border:0!important;
  border-top:.5pt dotted var(--line2)!important}
body[data-hh-v5="1"] .hh5-lg-nav > div{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;
  gap:0 2mm!important;align-items:baseline!important;min-width:0!important;padding:1.5mm 0!important;margin:0!important;
  border:0!important;border-top:.5pt dotted var(--line2)!important}
body[data-hh-v5="1"] .hh5-lg-nav > div:nth-child(1),
body[data-hh-v5="1"] .hh5-lg-nav > div:nth-child(2){border-top:0!important;padding-top:0!important}
body[data-hh-v5="1"] .hh5-lg-nav i{display:inline!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.6pt!important;font-weight:800!important;letter-spacing:.12em!important;color:var(--fox-deep)!important;
  margin:0!important;line-height:1.8!important}
body[data-hh-v5="1"] .hh5-lg-nav span{display:inline!important;font-family:var(--serif)!important;font-size:7.8pt!important;
  font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important;text-wrap:pretty!important;line-break:strict!important}
body[data-hh-v5="1"] .hh5-lg--sym .hh-lg-v{display:flex!important;align-items:flex-start!important;gap:3mm!important}
body[data-hh-v5="1"] .hh5-lg-sym{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  flex:0 0 6mm!important!important;width:6mm!important;height:6mm!important;margin-top:.5mm!important;border:1pt solid var(--ochre)!important;
  border-radius:0!important;color:var(--ochre)!important;background:#fff!important;font-family:var(--serif)!important;
  font-size:9pt!important;font-weight:800!important;line-height:1!important}
body[data-hh-v5="1"] .hh5-lg-symtext{flex:1!important;min-width:0!important;margin:0!important;padding:0!important;
  font:inherit!important;color:inherit!important;text-align:left!important;
  text-wrap:pretty!important;line-break:strict!important}
body[data-hh-v5="1"] .hh5-lg-sent{display:block!important;margin:0 0 .6mm!important}
body[data-hh-v5="1"] .hh5-lg-sent:last-child{margin-bottom:0!important}
body[data-hh-v5="1"] .hh5-lg-keys{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0 6mm!important;margin:0!important;padding:0!important}
body[data-hh-v5="1"] .hh5-lg-keys > div{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;
  gap:0 2mm!important;align-items:baseline!important;padding:1.5mm 0!important;margin:0!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:8.1pt!important;
  font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body[data-hh-v5="1"] .hh5-lg-keys > div:nth-child(1),
body[data-hh-v5="1"] .hh5-lg-keys > div:nth-child(2){border-top:0!important;padding-top:0!important}
body[data-hh-v5="1"] .hh5-lg-keys i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.12em!important;color:var(--fox-deep)!important;line-height:1.8!important}
body[data-hh-v5="1"] .hh5-lg-keys span{font-family:var(--serif)!important;font-size:8.1pt!important;font-weight:600!important;
  line-height:1.7!important;color:var(--ink2)!important;text-wrap:pretty!important;line-break:strict!important}

/* —— 1.1 合计横匾 v5：墨线纸匾 + 「评」方印 + 26pt 判词 + 六维三计数 —— */
body[data-hh-v5="1"] .hhv4-pan .hhv4-total.hh5-total{display:flex!important;align-items:center!important;gap:3.6mm!important;
  padding:3.6mm 4.4mm!important;margin:0!important;background:#FAF7F1!important;border:0!important;
  border-top:1.2pt solid var(--ink)!important;box-sizing:border-box!important;overflow:visible!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tot-seal{display:inline-flex!important;align-items:center!important;
  justify-content:center!important;flex:0 0 8.8mm!important!important;width:8.8mm!important;height:8.8mm!important;
  background:var(--fox-deep)!important;color:#fff!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:11pt!important;font-weight:900!important;line-height:1!important;letter-spacing:0!important;
  transform:rotate(-2deg)!important;box-shadow:0 0 0 .6mm #FAF7F1!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tot-main{display:flex!important;flex-direction:column!important;gap:1.1mm!important;min-width:0!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tk{display:inline-flex!important;align-items:center!important;
  font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.2em!important;
  color:var(--fox-deep)!important;line-height:1.2!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tk::before{display:none!important;content:none!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tv{font-family:var(--serif)!important;font-size:18pt!important;
  font-weight:900!important;letter-spacing:.08em!important;color:var(--ink)!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tc{display:flex!important;align-items:center!important;
  margin-left:auto!important;padding:0!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.8pt!important;font-weight:700!important;color:var(--ink2)!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt-k{font-family:var(--sans)!important;font-size:5.4pt!important;
  font-weight:800!important;letter-spacing:.18em!important;color:var(--muted)!important;margin-right:2.6mm!important;}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt{display:inline-flex!important;align-items:baseline!important;gap:1mm!important;
  padding:0 2.8mm!important;border-left:.5pt solid var(--line2)!important;line-height:1!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt i{display:inline-block!important;width:1.5mm!important;height:1.5mm!important;
  background:currentColor!important;margin-right:.4mm!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt b{font-family:var(--serif)!important;font-size:12.6pt!important;
  font-weight:800!important;line-height:1!important;color:currentColor!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt em{font-style:normal!important;font-family:var(--serif)!important;
  font-size:7pt!important;font-weight:700!important;color:currentColor!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt--ji{color:var(--jade-deep)!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt--flat{color:var(--ink2)!important}
body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt--xiong{color:var(--cinnabar)!important}

/* —— 1.6 口径冲突 v5：四则对勘簿（左轨冲突序 / 大标题 / 双栏对质 / 朱批裁定） —— */
body[data-hh-v5="1"] .hh-clash.hh5-clash{display:block!important;margin:4mm 0 6mm!important;padding:0 0 1mm!important;
  background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-hh-v5="1"] .hh5-clash > .hh-cap{padding:2.8mm 0 2.4mm!important;background:#fff!important;border-bottom:.5pt solid var(--ink)!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;
  grid-template-areas:"idx main" "idx pair" "idx fix"!important;column-gap:5mm!important;row-gap:1.8mm!important;
  padding:3.4mm 0 3.8mm!important;margin:0!important;background:#fff!important;border:0!important;
  border-top:.5pt solid var(--line)!important;box-shadow:none!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl:first-of-type{border-top:0!important;padding-top:3mm!important;}
body[data-hh-v5="1"] .hh5-clash .hh-cl > header{grid-area:idx!important;display:flex!important;flex-direction:column!important;
  align-items:flex-start!important;gap:1.6mm!important;padding:0!important;margin:0!important;background:transparent!important;
  border:0!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl > header b{font-family:var(--serif)!important;font-size:10.2pt!important;
  font-weight:800!important;letter-spacing:.02em!important;color:var(--cinnabar)!important;line-height:1.15!important;
  white-space:nowrap!important;font-variant-numeric:tabular-nums!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl > header em{margin:0!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.4pt!important;font-weight:800!important;letter-spacing:.12em!important;color:var(--cinnabar)!important;
  border:.6pt solid var(--cinnabar)!important;padding:.4mm 1.4mm!important;line-height:1.4!important;
  background:#fff!important;white-space:nowrap!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-main{grid-area:main!important;margin:0!important;padding:0!important;
  font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;letter-spacing:.04em!important;
  color:var(--ink)!important;line-height:1.45!important;text-wrap:balance!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-pair{grid-area:pair!important;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0 6mm!important;margin:.6mm 0 0!important;padding:0!important;background:transparent!important;border:0!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-a,
body[data-hh-v5="1"] .hh5-clash .hh-cl-b{display:block!important;
  min-width:0!important;padding:0 0 0 2.8mm!important;margin:0!important;background:transparent!important;border:0!important;
  border-left:1.4pt solid var(--jade-deep)!important;font-family:var(--serif)!important;font-size:8.8pt!important;
  font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important;text-wrap:pretty!important;line-break:strict!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-b{border-left-color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-a > i,
body[data-hh-v5="1"] .hh5-clash .hh-cl-b > i{display:flex!important;align-items:center!important;gap:1.2mm!important;
  margin-bottom:.8mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-a > i::before,
body[data-hh-v5="1"] .hh5-clash .hh-cl-b > i::before{content:""!important;display:inline-block!important;
  width:1.4mm!important;height:1.4mm!important;background:var(--jade-deep)!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-b > i::before{background:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-a b,
body[data-hh-v5="1"] .hh5-clash .hh-cl-b b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
  color:var(--jade-deep)!important;letter-spacing:.04em!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-b b{color:var(--cinnabar)!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-a b.hh5-mid,
body[data-hh-v5="1"] .hh5-clash .hh-cl-b b.hh5-mid{color:var(--ochre)!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-fix{grid-area:fix!important;display:flex!important;align-items:baseline!important;
  gap:2.4mm!important;margin:1mm 0 0!important;padding:2.2mm 2.8mm!important;background:#FBF7F0!important;
  border:0!important;border-left:2pt solid var(--fox-deep)!important;font-family:var(--serif)!important;
  font-size:8.8pt!important;font-weight:700!important;line-height:1.7!important;color:var(--ink)!important;
  text-wrap:pretty!important;line-break:strict!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-fix > i{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;
  flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body[data-hh-v5="1"] .hh5-clash .hh-cl-fix > i::before{content:"裁"!important;display:inline-flex!important;
  align-items:center!important;justify-content:center!important;width:4.4mm!important;height:4.4mm!important;
  background:var(--fox-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:6.8pt!important;
  font-weight:800!important;letter-spacing:0!important;line-height:1!important}

/* —— 响应式 —— */

/* —— 响应式 —— */
@media (max-width:860px){
  body[data-hh-v5="1"] .hhv4-pan .hhv-stage{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-mid{flex-direction:row!important;justify-content:flex-start!important;gap:2.4mm!important;
    border-left:0!important;border-right:0!important;border-top:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important;
    padding:2.4mm 0!important;order:1!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-side.hhv-m{order:0!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-side.hhv-f{order:2!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-mid span{line-height:1.6!important;letter-spacing:.16em!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-info{order:3!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-metrics{order:4!important;grid-template-columns:repeat(3,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-mc:nth-child(3){border-right:0!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv-mc{border-bottom:.5pt solid var(--line)!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv4-total{order:5!important}
  body[data-hh-v5="1"] .hhv4-relbar{grid-template-columns:repeat(4,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-relbar .hhv-rel-k{grid-column:1/-1!important;justify-content:flex-start!important;
    padding:1.4mm 0!important;border-right:0!important;border-bottom:.5pt solid var(--line)!important}
  body[data-hh-v5="1"] .hhv4-dims.hh5-dims{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-dims article.hhv4-dim:nth-of-type(3n+2),
  body[data-hh-v5="1"] .hhv4-dims article.hhv4-dim:nth-of-type(3n+3){border-left:0!important}
  body[data-hh-v5="1"] .hhv4-dims article.hhv4-dim:nth-of-type(even){border-left:.5pt solid var(--line)!important}
  body[data-hh-v5="1"] .hhv4-compare.hh5-compare{--cm-rows:9.4mm 14mm 14mm 11mm 10mm 12.5mm;
    grid-template-columns:14mm repeat(4,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="3"]{grid-template-columns:14mm repeat(3,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="2"]{grid-template-columns:14mm repeat(2,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-sub{display:none!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cmr{padding:0 1.6mm!important;font-size:5.2pt!important;letter-spacing:.04em!important;gap:.9mm!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-gz{padding:0 2mm!important;gap:1.6mm!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-gz > b i{font-size:17pt!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > header,
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-row,
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-score{padding:0 2mm!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-row{font-size:7.4pt!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh5-cm-zhi{font-size:7.8pt!important}
  body[data-hh-v5="1"] .hh5-ranks .hh-rk-list{grid-template-columns:repeat(3,minmax(0,1fr))!important;row-gap:4mm!important}
  body[data-hh-v5="1"] .hh5-years{grid-template-columns:repeat(3,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hh5-years .hh5-yr:nth-of-type(1),
  body[data-hh-v5="1"] .hh5-years .hh5-yr:last-of-type{padding-left:3.4mm!important;padding-right:3.4mm!important}
  body[data-hh-v5="1"] .hh5-years .hh5-yr{border-top:1.8pt solid var(--line2)!important;border-left:0!important}
  body[data-hh-v5="1"] .hh5-years .hh5-yr--good{border-top-color:var(--fox-deep)!important}
  body[data-hh-v5="1"] .hh5-years .hh5-yr--bad{border-top-color:var(--ochre)!important}
  body[data-hh-v5="1"] .hh-argue > .hh-three{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th{padding-left:0!important;padding-right:0!important;border-left:0!important;
    border-top:1.2pt solid var(--line2)!important}
  body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th.mid{border-top-color:var(--ochre)!important}
  body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th.ji{border-top-color:var(--jade-deep)!important}
  body[data-hh-v5="1"] .hh-argue > .hh-three > .hh-th.xiong{border-top-color:var(--cinnabar)!important}
  body[data-hh-v5="1"] .hh5-cross .hh-xc-grid{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hh5-cross .hh-xc:nth-child(even){border-left:0!important}
  body[data-hh-v5="1"] .hh5-notes .hh5-nt-grid{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hh5-notes .hh5-nt--f{padding-left:0!important;border-left:0!important;
    border-top:.5pt solid var(--line)!important;padding-top:3.8mm!important}
  body[data-hh-v5="1"] .hh5-cert .hh-ct-row{grid-template-columns:14mm minmax(0,1fr)!important;gap:4mm!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv4-total.hh5-total{flex-wrap:wrap!important;gap:2.4mm 3.4mm!important;padding:3.4mm 3.4mm!important}
  body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tc{flex:1 0 100%!important;margin-left:0!important;padding-top:1.2mm!important}
  body[data-hh-v5="1"] .hh5-clash .hh-cl{grid-template-columns:1fr!important;grid-template-areas:"idx" "main" "pair" "fix"!important;
    column-gap:0!important;row-gap:2.2mm!important}
  body[data-hh-v5="1"] .hh5-clash .hh-cl > header{flex-direction:row!important;align-items:center!important;gap:2.4mm!important}
  body[data-hh-v5="1"] .hh5-lg{grid-template-columns:1fr!important;gap:1.8mm!important}
}
@media (max-width:640px){
  body[data-hh-v5="1"] .hhv4-pillars.hh5-pillars{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-pillars .hh5-p{padding:0 3mm!important}
  body[data-hh-v5="1"] .hhv4-pillars .hh5-p:first-of-type{padding-left:0!important}
  body[data-hh-v5="1"] .hhv4-dims.hh5-dims{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hhv4-dims article.hhv4-dim{border-left:0!important}
  body[data-hh-v5="1"] .hhv4-six .hh-sx-grid{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hhv4-six .hhv4-sx:nth-child(even){border-left:0!important}
  body[data-hh-v5="1"] .hh5-years{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hh5-ranks .hh-rk-list{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hh5-pt{grid-template-columns:1fr!important;gap:1.4mm!important}
  body[data-hh-v5="1"] .hh5-notes .hh5-nt-note{grid-template-columns:1fr!important;gap:1.4mm!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv4-total-in,
  body[data-hh-v5="1"] .hhv4-dims .hh-total,
  body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-hero{flex-wrap:wrap!important}
  body[data-hh-v5="1"] .hhv4-pan .hhv4-tc,
  body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tc,
  body[data-hh-v5="1"] .hhv4-dims .hh-total > span,
  body[data-hh-v5="1"] .hh5-ranks .hhv4-rk-note{flex:1 0 100%!important;margin-left:0!important}
  body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tv{font-size:17pt!important}
  body[data-hh-v5="1"] .hhv4-pan .hh5-total .hhv4-tc{flex-wrap:wrap!important;gap:1.8mm 0!important;line-height:1.2!important}
  body[data-hh-v5="1"] .hhv4-pan .hh5-total .hh5-tt-k{flex:1 0 100%!important;margin:0 0 1mm 0!important}
  body[data-hh-v5="1"] .hh5-clash .hh-cl-pair{grid-template-columns:1fr!important;gap:2.6mm!important}
  body[data-hh-v5="1"] .hh5-lg-lead{max-width:none!important}
  body[data-hh-v5="1"] .hh5-lg-nav,
  body[data-hh-v5="1"] .hh5-lg-keys{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hh5-lg-nav > div:nth-child(2),
  body[data-hh-v5="1"] .hh5-lg-keys > div:nth-child(2){border-top:.5pt dotted var(--line2)!important;padding-top:1.8mm!important}
  body[data-hh-v5="1"] .hhv4-compare.hh5-compare{--cm-rows:8.4mm 12.5mm 12.5mm 14.5mm 11.5mm 11.5mm;
    grid-template-columns:10.5mm repeat(4,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="3"]{grid-template-columns:10.5mm repeat(3,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="2"]{grid-template-columns:10.5mm repeat(2,minmax(0,1fr))!important}
  body[data-hh-v5="1"] .hhv4-compare.hh5-compare[data-cm-cols="1"]{grid-template-columns:10.5mm minmax(0,1fr)!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cmr{padding:0 1mm!important;font-size:4.8pt!important;letter-spacing:0!important;gap:0!important;white-space:normal!important;line-height:1.25!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cmr::before{display:none!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-no{display:none!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > header{padding:0 1.2mm!important;gap:1mm!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > header b{font-size:10pt!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-gz{padding:0 1.2mm!important;gap:1.2mm!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-sex{flex:0 0 3.6mm!important;width:3.6mm!important;height:3.6mm!important;font-size:5.6pt!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-gz > b{gap:.4mm!important}
  body[data-hh-v5="1"] .hh5-compare .hh5-cm-gz > b i{font-size:13pt!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-row{padding:0 1.2mm!important;font-size:6.5pt!important;line-height:1.45!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh5-cm-zhi{font-size:7pt!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-cm > .hh-cm-score{padding:0 1.2mm!important}
  body[data-hh-v5="1"] .hh5-compare .hhv4-stamp{min-width:0!important;padding:.7mm 1.2mm!important;font-size:7.2pt!important;letter-spacing:0!important}
}
@media (max-width:480px){
  body[data-hh-v5="1"] .hh5-years{grid-template-columns:1fr!important}
  body[data-hh-v5="1"] .hh5-notes .hh5-nt-kv{grid-template-columns:1fr!important}
}
"""

CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_HH_V3 + "\n" + CSS_HH_V4 + "\n" + CSS_HH_V5
