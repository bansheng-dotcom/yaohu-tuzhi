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
        if k or vh:
            cards.append(f'<article class="hh-lg"><span class="hh-lg-k">{esc(k)}</span>'
                         f'<p class="hh-lg-v">{vh}</p></article>')
    bits = []
    if fig is not None:
        for sp in fig.select(".pan-foot span"):
            if txt(sp):
                bits.append(txt(sp))
    ftxt = ("两盘并排逐柱对看：年柱主两家出身，月柱主父母与外部环境，日柱即夫妻宫、主二人本体；"
            "六维＝生肖 / 日主五行 / 夫妻宫 / 纳音 / 四柱全盘 / 用神互补。"
            "双方生时未给时按午时假定、时柱降级不参与比对。")
    if bits:
        ftxt += "<b>图下脚注</b>：" + esc("；".join(bits)) + "。"
    cards.append(f'<article class="hh-lg"><span class="hh-lg-k">本术要点</span>'
                 f'<p class="hh-lg-v">{ftxt}</p></article>')
    new = soup_of('<div class="hh-legend hh-panel"><div class="hh-cap"><b>盘图读法</b>'
                  '<span>读法 · 符号 · 本术要点 —— 两造对照盘怎么看</span></div>'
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
        verdict = re.sub(r"^\s*合计\s*[+＋−-]?\d+\s*分?\s*→?\s*", "", total_txt).strip()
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
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_HH_V3
