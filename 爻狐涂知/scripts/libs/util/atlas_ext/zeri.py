# -*- coding: utf-8 -*-
"""择日 专属图鉴扩展（v2）。"""
import re

from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 10 择日：v2 专属图鉴（仅择日注入；统一题头 / 盘图 / 图例 / 日课 / 吉神凶煞 / 时空四件 / 口径校准 / 宜忌 / 十二时辰 / 评分 / 评级 / 四柱 / 来源 / 分歧 / 宽严 / 官修民俗 / 时辰取舍 / 候选日 / 陷阱 / 应期 / 趋吉 / 避凶 / 边角卷宗） ===== */

/* —— 统一题头（.zr-cap） —— */
body .zr-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important;margin:0!important;grid-column:1/-1!important}
body .zr-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .zr-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .zr-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .zr-pan,body .zr-legend,body .zr-dayu,body .zr-spirits,body .zr-four,body .zr-cal,
body .zr-rules,body .zr-yiji,body .zr-hours,body .zr-score,body .zr-thesis,body .zr-verdict,
body .zr-grade,body .zr-rubric,body .zr-pillars4,body .zr-sources,body .zr-clash,body .zr-reasons,
body .zr-diverge,body .zr-wide,body .zr-schools,body .zr-says,body .zr-window,body .zr-cands,
body .zr-traps,body .zr-timing,body .zr-brief{
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

/* —— 1.1 盘图（figure.pan-card.zr-pan） —— */
body .zr-pan .zr-cap{padding:2.2mm 4mm 1.6mm!important;margin:0!important}
body .zr-head{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;margin:0!important}
body .zr-head .hr-h{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:.5mm!important;min-width:0!important;padding:2.4mm 2mm 2.2mm!important;
 background:#fff!important;text-align:center!important}
body .zr-head .hr-h i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.14em!important;color:var(--muted)!important}
body .zr-head .hr-h b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.3!important;overflow-wrap:anywhere!important}
body .zr-head .hr-h:first-child b{color:var(--fox-deep)!important}
body .zr-pan .hr-axis{display:grid!important;grid-template-columns:repeat(12,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;margin:0!important}
body .zr-pan .hr-c{display:flex!important;flex-direction:column!important;align-items:center!important;
 gap:.6mm!important;min-width:0!important;padding:2mm 0 1.8mm!important;background:#fff!important;border:0!important}
body .zr-pan .hr-c b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-pan .hr-c span{font-size:7pt!important;color:var(--muted)!important}
body .zr-pan .hr-c.bad{background:var(--cin-wash)!important}
body .zr-pan .hr-c.bad b{color:var(--cinnabar)!important}
body .zr-pan .hr-c.ji{background:var(--jade-wash)!important}
body .zr-pan .hr-c.ji b{color:var(--jade-deep)!important}
body .zr-pan .pan-foot{display:flex!important;flex-direction:column!important;gap:0!important;
 padding:0!important;margin:0!important;border:0!important}
body .zr-pan .pan-foot span{display:block!important;padding:1.7mm 4mm!important;
 border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
 font-size:7.8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .zr-pan .pan-foot span:last-child{border-bottom:0!important}

/* —— 1.1 读法图例三行（zr-legend） —— */
body .zr-legend{display:flex!important;flex-direction:column!important}
body .zr-lg{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-lg:last-child{border-bottom:0!important}
body .zr-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .zr-lg-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .zr-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-lg-v b{color:var(--ink)!important}

/* —— 1.2 日课全量（zr-dayu） —— */
body .zr-dayu .zr-pillars{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 border-bottom:.5pt solid var(--line)!important;border-top:0!important}
body .zr-dayu .zr-pill{padding:3mm 1mm 2.6mm!important;border-right:.5pt solid var(--line)!important}
body .zr-dayu .zr-pill:last-child{border-right:0!important}
body .zr-dayu .zr-pill b{font-size:20pt!important}
body .zr-dayu .zr-dayu-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0 7mm!important;padding:1.6mm 4mm 2mm!important}
body .zr-dayu .zr-fact{padding:1.7mm 0!important;border-bottom:.5pt dotted var(--line2)!important}

/* —— 1.3 吉神凶煞（zr-spirits） —— */
body .zr-spirits{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-sp-col{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:0 4mm 2.6mm!important;border:0!important;background:#fff!important}
body .zr-sp-col>header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:2.6mm 0 1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-sp-col>header b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-sp-col.ji>header b{color:var(--jade-deep)!important}
body .zr-sp-col.xiong>header b{color:var(--cinnabar)!important}
body .zr-sp-col>header span{margin-left:auto!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .zr-sp{padding:2mm 0 1.9mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .zr-sp:last-child{border-bottom:0!important}
body .zr-sp-top em{padding:.05mm 1.2mm!important;letter-spacing:.02em!important}
body .zr-sp-rel{margin:.9mm 0 0!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .zr-sp-rel b{color:var(--cinnabar)!important}
body .zr-sp-src{display:block!important;margin-top:.5mm!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;color:var(--faint)!important}

/* —— 1.4 时空四件（zr-four） —— */
body .zr-four{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(46mm,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-four .zr-fc{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm 2.6mm!important;background:#fff!important;border:0!important;box-shadow:inset 0 2pt 0 var(--ink)!important}
body .zr-four .zr-fc.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .zr-four .zr-fc header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-four .zr-fc header b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-four .zr-fc.bad header b{color:var(--cinnabar)!important}
body .zr-four .zr-fc-lead{padding:1.6mm 0 1.4mm!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:700!important;line-height:1.66!important;color:var(--ink)!important}
body .zr-four .zr-fc-row{padding:1.2mm 0!important;border-top:.5pt dotted var(--line2)!important}
body .zr-four .zr-fc-row span{font-family:var(--serif)!important;font-size:7.4pt!important;line-height:1.66!important;color:var(--ink2)!important}
body .zr-four .zr-fc-row span b{color:var(--ink)!important}

/* —— 1.5 口径校准（zr-cal） —— */
body .zr-cal{display:flex!important;flex-direction:column!important}
body .zr-cal-card{display:flex!important;flex-direction:column!important;
 padding:2.8mm 4mm 2.6mm!important;border-top:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-cal-card:last-child{border-bottom:0!important}
body .zr-cal-head{padding-bottom:1.3mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-cal-head b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-cal-head em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--fox-deep)!important;
 border:.5pt solid var(--fox-deep)!important;padding:.1mm 1.4mm!important;background:var(--fox-soft)!important}
body .zr-cal-pair{grid-template-columns:1fr 1fr!important;gap:0 6mm!important;padding:1.6mm 0 1.2mm!important}
body .zr-cal-a,body .zr-cal-b{padding:1.5mm 2.4mm!important;font-family:var(--serif)!important;
 font-size:8pt!important;font-weight:600!important;line-height:1.7!important;
 border-left:1pt solid var(--line2)!important;background:#FCFBF8!important}
body .zr-cal-b{border-left-color:var(--fox-deep)!important;background:#FDF8F4!important}
body .zr-cal-d{padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .zr-cal-d b{color:var(--ink)!important}

/* —— 1.5 处置卷宗（zr-rules） —— */
body .zr-rule{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-rule:nth-of-type(even){background:#FCFBF8!important}
body .zr-rules .zr-rule:last-child{border-bottom:0!important}
body .zr-rule-no{font-family:var(--num)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.5!important;letter-spacing:.02em!important}
body .zr-rule-b{min-width:0!important}
body .zr-rule-b b{display:inline!important;font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.55!important}
body .zr-rule-v{display:block!important;margin-top:.5mm!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}
body .zr-rule-v b{font-size:inherit!important;font-weight:700!important;color:var(--ink)!important}
body .zr-rule-tag{display:inline-block!important;margin-right:1.6mm!important;padding:.1mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;background:var(--fox-soft)!important;color:var(--fox-deep)!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important}

/* —— 1.6 宜忌（zr-yiji） —— */
body .zr-yiji{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-yiji .zr-yj{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm 3mm!important;background:#fff!important;border:0!important}
body .zr-yiji .zr-yj.good{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .zr-yiji .zr-yj.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .zr-yiji .zr-yj header{padding-bottom:1.3mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-yiji .zr-yj header b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important}
body .zr-yiji .zr-yj header span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .zr-chips{display:flex!important;flex-wrap:wrap!important;gap:1.4mm 1.6mm!important;padding-top:1.8mm!important}
body .zr-chip{display:inline-flex!important;align-items:center!important;padding:.8mm 1.9mm!important;
 border:.5pt solid var(--line2)!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;color:var(--ink)!important;line-height:1.5!important;background:#fff!important}
body .zr-yj.good .zr-chip{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .zr-yj.bad .zr-chip{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}

/* —— 1.7 十二时辰（zr-hours） —— */
body .zr-hours{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-hours .zr-hc{display:flex!important;flex-direction:column!important;align-items:center!important;
 gap:.7mm!important;min-width:0!important;padding:2.6mm 1mm 2.4mm!important;background:#fff!important;
 border:0!important;box-shadow:none!important}
body .zr-hours .zr-hc.xiong{background:var(--cin-wash)!important}
body .zr-hours .zr-hc.ji{background:var(--jade-wash)!important}
body .zr-hours .zr-hc-h{display:flex!important;align-items:baseline!important;gap:1.4mm!important}
body .zr-hours .zr-hc-h b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-hours .zr-hc-h em{font-style:normal!important;font-family:var(--num)!important;font-size:6.4pt!important;color:var(--muted)!important}
body .zr-hours .zr-hc-time{font-family:var(--num)!important;font-size:6.4pt!important;color:var(--muted)!important;letter-spacing:.01em!important}
body .zr-hours .zr-hc-j{margin-top:1mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.2pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.15mm 1.6mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important;background:#fff!important}
body .zr-hours .zr-hc.xiong .zr-hc-j{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .zr-hours .zr-hc.ji .zr-hc-j{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}

/* —— 1.8 综合评分构成（zr-score） —— */
body .zr-score{display:flex!important;flex-direction:column!important}
body .zr-score .zr-srow{display:grid!important;grid-template-columns:minmax(0,1fr) 18mm!important;
 column-gap:4mm!important;padding:2.4mm 4mm!important;border-bottom:.5pt dotted var(--line2)!important;background:#fff!important}
body .zr-score .zr-srow:last-child{border-bottom:0!important;background:#FDF8F4!important}
body .zr-score .zr-sh{grid-column:1!important;display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important}
body .zr-score .zr-sh b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-score .zr-delta{font-style:normal!important;font-family:var(--num)!important;font-size:8.8pt!important;font-weight:700!important}
body .zr-score .zr-track{grid-column:1!important;height:1.7mm!important;margin:1.3mm 0 .9mm!important;background:var(--line)!important}
body .zr-score .zr-track i{display:block!important;height:100%!important}
body .zr-score .zr-sn{grid-column:2!important;grid-row:1/4!important;align-self:center!important;text-align:right!important}
body .zr-score .zr-sn b{font-size:15pt!important}
body .zr-score .zr-sw{grid-column:1!important;margin:0!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;font-weight:600!important;line-height:1.64!important;color:var(--muted)!important}

/* —— 4.1 一句话结论（zr-thesis） —— */
body .zr-thesis .source-p{margin:0!important;padding:2.8mm 4mm!important;border-bottom:.5pt dotted var(--line2)!important;font-size:9pt!important}
body .zr-thesis .source-p:last-child{border-bottom:0!important}
body .zr-thesis .source-p b{color:var(--ink)!important}

/* —— 4.2 宜忌总断（zr-verdict） —— */
body .zr-verdict{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-verdict .zr-vd{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm!important;background:#fff!important;border:0!important}
body .zr-verdict .zr-vd.good{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .zr-verdict .zr-vd.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .zr-verdict .zr-vd.mid{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .zr-verdict .zr-vd header{padding-bottom:1.3mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-verdict .zr-vd header b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important}
body .zr-verdict .zr-vd header em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:6.6pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.15mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .zr-verdict .zr-vd.good header em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .zr-verdict .zr-vd.bad header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .zr-verdict .zr-vd.mid header em{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .zr-verdict .zr-vd-body{padding-top:1.6mm!important;font-family:var(--serif)!important;
 font-size:8.6pt!important;font-weight:600!important;line-height:1.74!important;color:var(--ink2)!important}
body .zr-verdict .zr-vd-body .zr-chips{padding-top:0!important}

/* —— 4.3 七级评级（zr-grade） —— */
body .zr-grade{display:flex!important;flex-direction:column!important}
body .zr-tiers{display:flex!important;flex-direction:column!important}
body .zr-tier{display:grid!important;grid-template-columns:30mm minmax(0,1fr) 48mm!important;
 gap:0 4.4mm!important;align-items:baseline!important;padding:2.4mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;border-left:2pt solid transparent!important;background:#fff!important}
body .zr-tier:last-child{border-bottom:0!important}
body .zr-tier-h{display:flex!important;flex-direction:column!important;gap:.2mm!important}
body .zr-tier-h b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .zr-tier-now{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--fox-deep)!important}
body .zr-tier-crit{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .zr-tier-crit b{color:var(--ink)!important}
body .zr-tier-note{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.66!important;color:var(--muted)!important}
body .zr-tier-note b{color:var(--fox-deep)!important}
body .zr-tier.cur{border-left-color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .zr-tier.now{border-left-color:var(--fox-deep)!important;background:var(--fox-wash)!important}
body .zr-tier.now .zr-tier-h b{color:var(--fox-deep)!important}
body .zr-tier.now .zr-tier-crit{color:var(--ink)!important;font-weight:700!important}

/* —— 4.3 层次精讲 · 逐项打分（zr-rubric） —— */
body .zr-rub{display:grid!important;grid-template-columns:30mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:baseline!important;padding:2.3mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-rub-list .zr-rub:last-child{border-bottom:0!important}
body .zr-rub-h{padding:2.2mm 4mm 1.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .zr-rub-k{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.6!important}
body .zr-rub-v{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.74!important;color:var(--ink2)!important}
body .zr-rub-v b{color:var(--ink)!important}
body .zr-rub.total{background:var(--fox-wash)!important}
body .zr-rub.total .zr-rub-k,body .zr-rub.total .zr-rub-v b{color:var(--fox-deep)!important}
body .zr-rub.aside{background:#FCFBF8!important}
body .zr-rub.aside .zr-rub-k{color:var(--cinnabar)!important}
body .zr-rub.aside .zr-rub-v b{color:var(--cinnabar)!important}

/* —— 5.1 日课四柱（zr-pillars4） —— */
body .zr-pillars4{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-pillars4 .zr-p4{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 3mm 2.6mm!important;background:#fff!important;border:0!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .zr-pillars4 .zr-p4.day{box-shadow:inset 0 2pt 0 var(--fox-deep)!important;background:#FDF8F4!important}
body .zr-pillars4 .zr-p4 header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-pillars4 .zr-p4 header b{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important}
body .zr-pillars4 .zr-p4-gz{margin:1.4mm 0 1mm!important;font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;line-height:1.2!important}
body .zr-pillars4 .zr-p4-rd{padding-bottom:1.2mm!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body .zr-pillars4 .zr-p4-ji{margin:1mm 0 0!important;font-family:var(--serif)!important;font-size:7.6pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .zr-pillars4 .zr-p4-ji b{color:var(--cinnabar)!important}
body .zr-pillars4 .zr-p4-rd i,body .zr-pillars4 .zr-p4-ji i{display:block!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-bottom:.3mm!important}

/* —— 5.2 神煞逐条来源（zr-sources） —— */
body .zr-src-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-src{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm 2.6mm!important;background:#fff!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .zr-src.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important;background:#FDF8F7!important}
body .zr-src.xiong{box-shadow:inset 0 2pt 0 var(--ochre)!important}
body .zr-src.warn{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .zr-src.good{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .zr-src-h{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:2mm!important;
 padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-src-h b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .zr-src.bad .zr-src-h b{color:var(--cinnabar)!important}
body .zr-src-tag{flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:6.8pt!important;font-weight:700!important;letter-spacing:.04em!important;padding:.15mm 1.5mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .zr-src.good .zr-src-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .zr-src.bad .zr-src-tag{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .zr-src.xiong .zr-src-tag{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .zr-src.warn .zr-src-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .zr-src-meta{padding-top:1.2mm!important}
body .zr-src-f{display:grid!important;grid-template-columns:19mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.9pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .zr-src-f:last-child{border-bottom:0!important}
body .zr-src-f i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .zr-src-f b{color:var(--ink)!important}
body .zr-src.bad .zr-src-f b{color:var(--cinnabar)!important}

/* —— 6.1 口径对撞（zr-clash） —— */
body .zr-clash-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-clash .zr-cl{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm!important;background:#fff!important;border:0!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .zr-clash .zr-cl.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .zr-clash .zr-cl.mid{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .zr-clash .zr-cl header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-clash .zr-cl header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-clash .zr-cl header em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:6.8pt!important;font-weight:700!important;letter-spacing:.06em!important;padding:.15mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .zr-clash .zr-cl.bad header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .zr-clash .zr-cl.mid header em{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .zr-clash .zr-cl p{margin:1.4mm 0 0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body .zr-clash .zr-cl span{display:block!important;margin-top:.9mm!important;padding-top:.8mm!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;font-size:6.6pt!important;line-height:1.6!important;color:var(--faint)!important}

/* —— 取谁与为什么 / 取谁（zr-reasons） —— */
body .zr-reason{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-reasons .zr-reason:last-child{border-bottom:0!important}
body .zr-reason:nth-of-type(even){background:#FCFBF8!important}
body .zr-reason-no{font-family:var(--num)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .zr-reason-b{min-width:0!important}
body .zr-reason-b>b{display:block!important;margin-bottom:.6mm!important;font-family:var(--serif)!important;
 font-size:10pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .zr-reason-v{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-reason-v b{color:var(--ink)!important}
body .zr-reason-h{padding:2.2mm 4mm 1.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important}

/* —— 分歧 / 另一说（zr-diverge） —— */
body .zr-dv-grid{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(48mm,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-dv{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 4mm 2.8mm!important;background:#fff!important}
body .zr-dv-h{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:2mm!important;
 padding-bottom:1.3mm!important;margin-bottom:1.5mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-dv-h b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .zr-dv-tag{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7pt!important;font-weight:700!important;padding:.2mm 1.5mm!important;
 border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important;line-height:1.4!important}
body .zr-dv-v{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-dv-v b{color:var(--ink)!important}

/* —— 6.2 宽严两说（zr-wide） —— */
body .zr-wide{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-wide-col{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:0 4mm 2.6mm!important;background:#fff!important;border:0!important}
body .zr-wide-col>h4{margin:0!important;padding:2.4mm 0 1.4mm!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .zr-wide .zr-wp{padding:1.9mm 0 1.8mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .zr-wide .zr-wp:last-child{border-bottom:0!important}
body .zr-wide .zr-wp-top b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important}
body .zr-wide .zr-wp-top em{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .zr-wide .zr-wp p{margin:1mm 0 0!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body .zr-wide .zr-wp p b{color:var(--ink)!important}
body .zr-wide .zr-wp span{display:block!important;margin-top:.6mm!important;font-family:var(--sans)!important;font-size:6.6pt!important;line-height:1.62!important;color:var(--muted)!important}

/* —— 6.3 危日四家（zr-schools） —— */
body .zr-schools-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-schools .zr-sc{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm!important;background:#fff!important;border:0!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .zr-schools .zr-sc.xiong{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .zr-schools .zr-sc.ji{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .zr-schools .zr-sc header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-schools .zr-sc header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-schools .zr-sc header em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:700!important;padding:.1mm 1.8mm!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important;white-space:nowrap!important}
body .zr-schools .zr-sc.xiong header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .zr-schools .zr-sc.ji header em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .zr-schools .zr-sc p{margin:1.4mm 0 0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important;overflow-wrap:anywhere!important;word-break:break-word!important}
body .zr-schools .zr-sc p b{color:var(--ink)!important}
body .zr-schools .zr-sc span{display:block!important;margin-top:.9mm!important;font-family:var(--sans)!important;font-size:6.6pt!important;color:var(--faint)!important}

/* —— 6.4 官修 vs 民俗（zr-says） —— */
body .zr-says-grid{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(48mm,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-say{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 4mm!important;background:#fff!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .zr-say:first-child{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .zr-say-h{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-say-h b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .zr-say-f{display:grid!important;grid-template-columns:19mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.5mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.3pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body .zr-say-f:last-child{border-bottom:0!important}
body .zr-say-f i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .zr-say-f b{color:var(--ink)!important}

/* —— 8.1 当日时辰取舍（zr-window） —— */
body .zr-win{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-window .zr-win:last-child{border-bottom:0!important}
body .zr-win-no{font-family:var(--num)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .zr-win-b{min-width:0!important}
body .zr-win-b>b{display:block!important;margin-bottom:.6mm!important;font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-win-v{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-win-v b{color:var(--ink)!important}

/* —— 8.2 三档候选日（zr-cands） —— */
body .zr-cands-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:4mm!important;padding:3.2mm 4mm 3.6mm!important;background:#FCFBF8!important}
body .zr-cands .zr-cand{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 3mm 2.6mm!important;background:#fff!important;border:.5pt solid var(--line2)!important;
 border-top:1pt solid var(--line2)!important}
body .zr-cands .zr-cand.top{border-top-color:var(--fox-deep)!important}
body .zr-cands .zr-cand.good{border-top-color:var(--jade-deep)!important}
body .zr-cands .zr-cand.bad{border-top-color:var(--cinnabar)!important}
body .zr-cands .zr-cand header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-cands .zr-cand header b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .zr-cands .zr-cand.top header b{color:var(--fox-deep)!important}
body .zr-cands .zr-cand.bad header b{color:var(--cinnabar)!important}
body .zr-cands .zr-cand header em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:700!important;color:var(--muted)!important}
body .zr-cands .zr-cand-date{padding:1.4mm 0 1.2mm!important}
body .zr-cands .zr-cand-date b{font-family:var(--serif)!important;font-size:14.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.15!important}
body .zr-cands .zr-cand-date em{font-family:var(--serif)!important;font-style:normal!important;font-size:9pt!important;color:var(--muted)!important}
body .zr-cands .zr-cand-row{padding:1.1mm 0!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.64!important;color:var(--ink2)!important}
body .zr-cands .zr-cand-row i{font-family:var(--sans)!important;font-style:normal!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body .zr-cands .zr-cand-split{padding:1.3mm 0!important;border-top:.5pt dotted var(--line2)!important}
body .zr-cands .zr-cand-split p{font-family:var(--serif)!important;font-size:7.5pt!important;font-weight:600!important;line-height:1.66!important;color:var(--ink2)!important}
body .zr-cands .zr-cand-split b{color:var(--ink)!important}
body .zr-cands .zr-cand-split p.bad b{color:var(--cinnabar)!important}
body .zr-cands .zr-cand-verdict{margin:auto 0 0!important;padding-top:1.4mm!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink)!important}
body .zr-cands .zr-cand-verdict b{color:var(--cinnabar)!important}
body .zr-cands .zr-cand-verdict b.ok{color:var(--jade-deep)!important}
body .zr-cands .zr-cand-verdict b b{font-weight:700!important}

/* —— 8.2 高分陷阱对照（zr-traps） —— */
body .zr-trap{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-traps .zr-trap:last-child{border-bottom:0!important}
body .zr-trap-no{font-family:var(--num)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--cinnabar)!important;line-height:1.5!important}
body .zr-trap-b{min-width:0!important}
body .zr-trap-k{display:block!important;margin-bottom:.6mm!important;font-family:var(--serif)!important;
 font-size:9.8pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.55!important}
body .zr-trap-v{margin:0!important;font-family:var(--serif)!important;font-size:8.5pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-trap-v b{color:var(--cinnabar)!important}

/* —— 8.3 应期三则（zr-timing） —— */
body .zr-tm{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-timing .zr-tm:last-child{border-bottom:0!important}
body .zr-tm:nth-of-type(even){background:#FCFBF8!important}
body .zr-tm-no{font-family:var(--num)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .zr-tm-b{min-width:0!important}
body .zr-tm-tag{display:inline-block!important;margin:0 1.8mm .6mm 0!important;padding:.1mm 1.5mm!important;
 border:.5pt solid var(--line2)!important;background:var(--fox-soft)!important;color:var(--fox-deep)!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;line-height:1.5!important}
body .zr-tm-v{margin:0!important;font-family:var(--serif)!important;font-size:8.5pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-tm-v b{color:var(--ink)!important}

/* —— 9.1 趋吉 / 9.2 避凶：金标双翼行动盘（.art-board，见 GOLD_UI_CSS；zr-actions / zr-avoid 仅作附加根类） —— */

/* —— 9.4 今日一小步 · 三个日期各附一句（zr-brief） —— */
body .zr-br{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-brief .zr-br:last-child{border-bottom:0!important}
body .zr-br-no{font-family:var(--num)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.6!important}
body .zr-br-b{min-width:0!important}
body .zr-br-tag{display:inline-block!important;margin:0 1.8mm .6mm 0!important;padding:.1mm 1.5mm!important;
 border:.5pt solid var(--line2)!important;background:var(--ochre-soft)!important;color:var(--ochre)!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;line-height:1.5!important;vertical-align:.1mm}
body .zr-br-b>b{display:inline!important;font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.55!important}
body .zr-br-b p{display:block!important;margin:.7mm 0 0!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}

/* —— 空白格清零：真修布局（删除原 ::after 白补丁） —— */
/* 1.3 吉神 9 / 凶煞 6 两栏：条目等高伸展，短栏下方不再留白 */
body .zr-sp{display:flex!important;flex-direction:column!important;justify-content:center!important;flex:1 1 auto!important}
/* 1.4 时空四件 5 卡：flex-wrap 让末行自动拉满 */
body .zr-four{display:flex!important;flex-wrap:wrap!important}
body .zr-four>.zr-cap{flex:1 1 100%!important}
body .zr-four .zr-fc{flex:1 1 30mm!important;min-width:0!important}
/* 5.2 神煞来源 15 卡两列：末项横跨整行 */
body .zr-src-grid>.zr-src:last-child:nth-child(odd){grid-column:1/-1!important}
/* 6.1 / 6.3 对撞与四家：依据行沉底对齐，消掉卡内空白 */
body .zr-clash .zr-cl p,body .zr-schools .zr-sc p{flex:1 1 auto!important}
/* 8.2 三档候选日 5 卡：flex-wrap 让末行 2 卡自动拉满 */
body .zr-cands-grid{display:flex!important;flex-wrap:wrap!important}
body .zr-cands-grid .zr-cand{flex:1 1 52mm!important;min-width:0!important}
/* 1.9 影响权重图谱 / 目录：末行奇数项拉满 */
body .zw-impact .zwi-grid{display:flex!important;flex-wrap:wrap!important}
body .zw-impact .zwi-card{flex:1 1 50%!important;min-width:0!important}
body .art-toc-list>.art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 响应式：只改排布，不删内容 —— */

/* 2026-12-17 空白区收口：大黄道七条奇数末条拉满；等级表去掉空的 48mm 备注列 */
body .zr-dayu .zr-dayu-grid > .zr-fact:last-child:nth-child(odd){grid-column:1/-1!important}
body .zr-tier{grid-template-columns:30mm minmax(0,1fr)!important}

@media screen and (max-width:760px){
 body .zr-cap{flex-wrap:wrap!important;gap:.6mm 3mm!important}
 body .zr-head{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body .zr-pan .hr-axis{grid-template-columns:repeat(6,minmax(0,1fr))!important}
 body .zr-dayu .zr-dayu-grid{grid-template-columns:1fr!important}
 body .zr-spirits,body .zr-four,body .zr-yiji,body .zr-verdict,body .zr-pillars4,
 body .zr-src-grid,body .zr-clash-grid,body .zr-schools-grid,body .zr-says-grid,
 body .zr-wide,body .zr-dv-grid{grid-template-columns:1fr!important}
 body .zr-four .zr-fc,body .zr-cands-grid .zr-cand,body .zw-impact .zwi-card{flex:1 1 100%!important}
 body .zr-hours{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body .zr-cal-pair{grid-template-columns:1fr!important;gap:1.4mm!important}
 body .zr-tier{grid-template-columns:24mm minmax(0,1fr)!important;row-gap:.6mm!important}
 body .zr-tier-note{grid-column:1/-1!important}
 body .zr-rub,body .zr-src-f,body .zr-cands .zr-cand-row{grid-template-columns:24mm minmax(0,1fr)!important}
 body .zr-cands-grid{grid-template-columns:1fr!important}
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


def _ledger_items(el):
    out = []
    for li in el.select(".art-li"):
        no_el = li.select_one(".art-li-no")
        no = txt(no_el) or f"{len(out) + 1:02d}"
        tag = ""
        k_el = li.select_one(".art-li-k")
        if k_el is not None:
            tg = k_el.select_one(".art-tag")
            if tg is not None:
                tag = txt(tg)
                tg.extract()
        title = inner(k_el) if k_el is not None else ""
        v = li.select_one(".art-li-v")
        body = inner(v) if v is not None else ""
        tone = "xiong" if _has(li, "xiong") else ("ji" if _has(li, "ji") else "")
        out.append({"no": no, "k": title, "tag": tag, "v": body, "tone": tone})
    return out


def _first_bold(html):
    s = str(html or "")
    if "<" not in s:
        return ""
    el = BeautifulSoup(s, "html.parser").find("b")
    return txt(el) if el is not None else ""


def polish(soup):
    """择日 v2 补齐：专属题头 / 盘图图例 / 评级评分 / 分歧 / 候选日 / 趋避 / 边界，接管全部旧壳。"""
    body = soup.body or soup

    # —— 术语小抄：解包 div.tb，保留 at-gloss ——
    for tb in list(body.select("div.tb")):
        if tb.select_one(".at-gloss") is not None:
            for ch in list(tb.find_all(recursive=False)):
                tb.insert_before(ch.extract())
            tb.decompose()

    # —— 1.1 盘图：加专属类 + 题头 + 栏头签名 zr-head ——
    fig = body.select_one("figure.pan-card")
    if fig is not None:
        _add(fig, "zr-pan")
        head = fig.select_one(".hr-head")
        if head is not None:
            _add(head, "zr-head")
        pc = fig.select_one(".pan-cap")
        if pc is not None:
            title = txt(pc) or "十二时辰吉凶"
            pc.clear()
            pc["class"] = ["pan-cap", "zr-cap"]
            for piece in list(BeautifulSoup(
                    f'<b>{esc(title)}</b>'
                    f'<span>择日盘图 · 日课 / 建除黄道值神 / 神煞 / 十二时辰 —— 一图三段读</span>',
                    "html.parser").contents):
                pc.append(piece)

    # —— 1.1 读法图例：读法 / 符号 / 谁避·哪方避 三行 ——
    leg = None
    for dl in body.select("div.def-list"):
        h = _prev_head(dl)
        if "1.1" in h or "盘图" in h:
            leg = dl
            break
    if leg is not None:
        cards = []
        for r in leg.select(".def-row"):
            k = txt(r.select_one(".def-k"))
            v_el = r.select_one(".def-v")
            vh = inner(v_el) if v_el is not None else ""
            if k or _plain(vh):
                cards.append(f'<article class="zr-lg"><span class="zr-lg-k">{esc(k)}</span>'
                             f'<div class="zr-lg-v">{vh}</div></article>')
        avoid = ""
        if fig is not None:
            spans = fig.select(".pan-foot span")
            if len(spans) >= 3:
                avoid = re.sub(r"^冲煞定谁避[：:]\s*", "", txt(spans[2]))
        if avoid:
            cards.append('<article class="zr-lg"><span class="zr-lg-k">谁避 · 哪方避</span>'
                         f'<div class="zr-lg-v">{esc(avoid)}</div></article>')
        if cards:
            new = _mk('<div class="zr-legend"><div class="zr-cap"><b>盘图读法</b>'
                      '<span>读法 · 符号 · 谁避 / 哪方避 —— 一段三层读图法</span></div>'
                      + "".join(cards) + '</div>')
            leg.replace_with(new)

    # —— 既有专属根组件统一题头 ——
    for sel, title, sub in [
        (".zr-dayu", "日课全量", "四柱 · 历法档案 · 月建 —— 排盘直出，可复算"),
        (".zr-spirits", "吉神 · 凶煞逐条", "各附出处 / 主事 / 与本问关系 —— 吉凶同台，两面对照"),
        (".zr-four", "时空四件", "彭祖百忌 · 吉神方位 · 胎神 · 冲煞 —— 定「谁避」与「哪方避」"),
        (".zr-cal", "口径校准", "盘面口径 与 原文口径 并列 —— 不替任何一边圆场"),
        (".zr-yiji", "宜忌 · 协纪宜忌表", "逐条照抄，不改写 —— 宜栏 / 忌栏"),
        (".zr-hours", "十二时辰吉凶", "逐时列 · 十二时辰无一吉 · 推荐时辰为空"),
        (".zr-score", "综合评分构成", "基础分 / 建除 / 黄道 / 神煞 / 宿 / 事项 —— 分项累计与总分对账"),
        (".zr-verdict", "宜忌总断", "本日宜 / 本日忌 / 可退 / 不可退 —— 逐条落依据"),
        (".zr-pillars4", "日课四柱 · 逐柱一句", "年 · 月 · 日 · 时四柱 —— 干支 / 一句读法 / 与事项合忌"),
    ]:
        cap(body.select_one(sel), title, sub, "zr-cap")

    # —— 4.1 一句话结论：source-p 收纳为 zr-thesis ——
    for h3 in body.find_all("h3"):
        if not txt(h3).startswith("4.1"):
            continue
        ps = []
        s = h3.find_next_sibling()
        while (s is not None and s.name == "p" and "source-p" in (s.get("class") or [])):
            ps.append(s)
            s = s.find_next_sibling()
        if ps:
            wrap = _mk('<div class="zr-thesis"><div class="zr-cap"><b>一句话结论</b>'
                       '<span>本日定性 · 本月首选与次选 · 本日一票止</span></div></div>')
            ps[0].insert_before(wrap)
            for p in ps:
                wrap.append(p.extract())
        break

    # —— 1.5 / 6.2 / 6.4 等 art-ledger → 专属卷宗 ——
    for led in list(body.select(".art-ledger")):
        h = _prev_head(led)
        items = _ledger_items(led)
        if not items:
            continue
        if "1.5" in h or "口径校准" in h:
            rows = []
            for it in items:
                tag = f'<em class="zr-rule-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
                k = f'<b>{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-rule"><span class="zr-rule-no">{esc(it["no"])}</span>'
                            f'<div class="zr-rule-b">{tag}{k}<div class="zr-rule-v">{it["v"]}</div></div></div>')
            new = _mk('<div class="zr-rules"><div class="zr-cap"><b>本报告的处置 · 三则</b>'
                      '<span>建除黄道月德以原文为主判 · 神煞宜忌等直接采信 · 评分只当算术</span></div>'
                      + "".join(rows) + '</div>')
            led.replace_with(new)
        elif "6.2" in h:
            cards = []
            for it in items:
                title = _plain(it["k"]) or _first_bold(it["v"]) or "另一说"
                tag = it["tag"] or it["no"]
                cards.append(f'<article class="zr-dv"><header class="zr-dv-h"><b>{esc(title)}</b>'
                             f'<em class="zr-dv-tag">{esc(tag)}</em></header>'
                             f'<div class="zr-dv-v">{it["v"]}</div></article>')
            new = _mk('<div class="zr-diverge"><div class="zr-cap"><b>另一说留作什么</b>'
                      '<span>严说留作兜底 · 宽说留作验证点 —— 两说都可证伪</span></div>'
                      f'<div class="zr-dv-grid">{"".join(cards)}</div></div>')
            led.replace_with(new)
        elif "6.4" in h:
            cards = []
            for it in items:
                title = _plain(it["k"]) or _first_bold(it["v"]) or "另一说"
                tag = it["tag"] or it["no"]
                cards.append(f'<article class="zr-dv"><header class="zr-dv-h"><b>{esc(title)}</b>'
                             f'<em class="zr-dv-tag">{esc(tag)}</em></header>'
                             f'<div class="zr-dv-v">{it["v"]}</div></article>')
            new = _mk('<div class="zr-diverge"><div class="zr-cap"><b>民俗口径留作什么</b>'
                      '<span>家庭协商的变量 —— 先后对调 · 可证伪</span></div>'
                      f'<div class="zr-dv-grid">{"".join(cards)}</div></div>')
            led.replace_with(new)
        elif "8.1" in h:
            rows = []
            for it in items:
                k = f'<b>{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-win"><span class="zr-win-no">{esc(it["no"])}</span>'
                            f'<div class="zr-win-b">{k}<div class="zr-win-v">{it["v"]}</div></div></div>')
            new = _mk('<div class="zr-window"><div class="zr-cap"><b>当日时辰取舍 · 只取两句</b>'
                      '<span>无一吉时 → 退路不成立；若必须办，只取「平」时里的辰时与午时</span></div>'
                      + "".join(rows) + '</div>')
            led.replace_with(new)
        elif "8.2" in h:
            rows = []
            for it in items:
                k = f'<b class="zr-trap-k">{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-trap"><span class="zr-trap-no">{esc(it["no"])}</span>'
                            f'<div class="zr-trap-b">{k}<p class="zr-trap-v">{it["v"]}</p></div></div>')
            new = _mk('<div class="zr-traps"><div class="zr-cap"><b>三个数的对照 · 高分陷阱</b>'
                      '<span>满分不等于可用 · 分数高不等于不犯忌 · 分数低不等于真凶</span></div>'
                      + "".join(rows) + '</div>')
            led.replace_with(new)
        elif "8.3" in h:
            rows = []
            for it in items:
                tag = f'<em class="zr-tm-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
                k = f'<b class="zr-tm-k">{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-tm"><span class="zr-tm-no">{esc(it["no"])}</span>'
                            f'<div class="zr-tm-b">{tag}{k}<p class="zr-tm-v">{it["v"]}</p></div></div>')
            new = _mk('<div class="zr-timing"><div class="zr-cap"><b>应期 · 所选之日不往后推</b>'
                      '<span>选 12-21 / 12-17 / 12-12 各自的应期与验证边界</span></div>'
                      + "".join(rows) + '</div>')
            led.replace_with(new)
        elif "9.2" in h:
            lot = []
            for it in items:
                k = (it["k"] or "").strip()
                v = (it["v"] or "").strip()
                kp, vp = _plain(k), _plain(v)
                if not kp and not vp:
                    continue
                title = k if kp else esc(_first_bold(v) or "避凶")
                if kp and vp.rstrip("。；; ") == kp.rstrip("。；; "):
                    body_html = ""
                else:
                    body_html = v
                lot.append({"title": title, "body": body_html, "note": ""})
            if lot:
                new = _mk(board_html("zr-avoid", "bi", "避凶",
                                     "四条禁事，条条落到具体事项", lot))
                led.replace_with(new)
        elif "9.4" in h:
            rows = []
            for it in items:
                tag = f'<em class="zr-br-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
                title = f'<b>{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-br"><span class="zr-br-no">{esc(it["no"])}</span>'
                            f'<div class="zr-br-b">{tag}{title}<p>{it["v"]}</p></div></div>')
            new = _mk('<div class="zr-brief"><div class="zr-cap"><b>今日可行的一小步 · 三个日期各附一句</b>'
                      '<span>12-21 首选 · 12-17 备选 · 12-12 拟取消</span></div>'
                      + "".join(rows) + '</div>')
            led.replace_with(new)
        else:
            rows = []
            for it in items:
                k = f'<b>{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-rule"><span class="zr-rule-no">{esc(it["no"])}</span>'
                            f'<div class="zr-rule-b">{k}<div class="zr-rule-v">{it["v"]}</div></div></div>')
            new = _mk('<div class="zr-rules"><div class="zr-cap"><b>逐条卷宗</b>'
                      '<span>编号 · 条目 · 依据 —— 逐条保留</span></div>' + "".join(rows) + '</div>')
            led.replace_with(new)

    # —— 4.3 七级评级（at-grades → zr-grade） ——
    for ag in list(body.select(".at-grades")):
        tiers = []
        cur = ""
        for gr in ag.select(".at-gr"):
            nm = gr.select_one(".at-gr-name b")
            name = txt(nm)
            now = gr.select_one(".at-gr-now")
            nowt = txt(now)
            crit = gr.select_one(".at-gr-crit")
            crith = inner(crit) if crit is not None else ""
            note = gr.select_one(".at-gr-note")
            noteh = inner(note) if note is not None else ""
            cls = "zr-tier"
            if nowt:
                cls += " now" if "本日" in nowt else " cur"
                if "本日" in nowt or not cur:
                    cur = name
            now_html = f'<em class="zr-tier-now">{esc(nowt)}</em>' if nowt else ""
            note_html = f'<span class="zr-tier-note">{noteh}</span>' if _plain(noteh) else ""
            tiers.append(f'<article class="{cls}"><div class="zr-tier-h"><b>{esc(name)}</b>{now_html}</div>'
                         f'<p class="zr-tier-crit">{crith}</p>{note_html}</article>')
        new = _mk(f'<div class="zr-grade"><div class="zr-cap"><b>七级评级 · 本盘落点</b>'
                  f'<span>七档阶梯 · 本日落在「{esc(cur or "下平")}」—— 不是中下，也不是下下</span></div>'
                  f'<div class="zr-tiers">{"".join(tiers)}</div></div>')
        ag.replace_with(new)

    # —— 剩余 def-list：4.3 逐项打分 → zr-rubric；6.1 / 6.2 取谁与理由 → zr-reasons ——
    for dl in list(body.select("div.def-list")):
        h = _prev_head(dl)
        if "4.3" in h or "七级评级" in h:
            rows = []
            for r in dl.select(".def-row"):
                k_el = r.select_one(".def-k")
                k = txt(k_el)
                v_el = r.select_one(".def-v")
                vh = inner(v_el) if v_el is not None else ""
                if "def-head" in (r.get("class") or []) or not _plain(vh):
                    if k:
                        rows.append(f'<div class="zr-rub-h">{esc(k)}</div>')
                    continue
                cls = "zr-rub"
                if "合计" in k:
                    cls += " total"
                elif k.startswith("为什么"):
                    cls += " aside"
                rows.append(f'<div class="{cls}"><span class="zr-rub-k">{esc(k)}</span>'
                            f'<div class="zr-rub-v">{vh}</div></div>')
            new = _mk('<div class="zr-rubric"><div class="zr-cap"><b>层次精讲 · 逐项打分</b>'
                      '<span>五层净分合计 −3 落「下平」· 为什么不是中下 / 下下</span></div>'
                      f'<div class="zr-rub-list">{"".join(rows)}</div></div>')
            dl.replace_with(new)
        elif "6.1" in h:
            rows = []
            for r in dl.select(".def-row"):
                k_el = r.select_one(".def-k")
                k = txt(k_el)
                v_el = r.select_one(".def-v")
                vh = inner(v_el) if v_el is not None else ""
                is_dot = _has(k_el, "dot") if k_el is not None else False
                if is_dot:
                    rows.append(f'<div class="zr-reason"><span class="zr-reason-no">{len(rows) + 1:02d}</span>'
                                f'<div class="zr-reason-b"><div class="zr-reason-v">{vh}</div></div></div>')
                elif not _plain(vh):
                    if k:
                        rows.append(f'<div class="zr-reason-h">{esc(k)}</div>')
                elif k or _plain(vh):
                    rows.append(f'<div class="zr-reason"><span class="zr-reason-no">{len(rows) + 1:02d}</span>'
                                f'<div class="zr-reason-b"><b>{esc(k)}</b>'
                                f'<div class="zr-reason-v">{vh}</div></div></div>')
            new = _mk('<div class="zr-reasons"><div class="zr-cap"><b>为什么 · 三条可检验的理由</b>'
                      '<span>事项专属 → 典籍排序 → 不可逆从严 —— 不是主观取舍</span></div>'
                      + "".join(rows) + '</div>')
            dl.replace_with(new)
        elif "6.2" in h:
            rows = []
            for r in dl.select(".def-row"):
                k = txt(r.select_one(".def-k"))
                v_el = r.select_one(".def-v")
                vh = inner(v_el) if v_el is not None else ""
                if k or _plain(vh):
                    rows.append(f'<div class="zr-reason"><span class="zr-reason-no">{len(rows) + 1:02d}</span>'
                                f'<div class="zr-reason-b"><b>{esc(k)}</b>'
                                f'<div class="zr-reason-v">{vh}</div></div></div>')
            new = _mk('<div class="zr-reasons"><div class="zr-cap"><b>本报告取谁 · 按事项性质分流</b>'
                      '<span>月破：婚嫁取严说、杂事取宽说 · 三煞：取「可向不可坐」细分说</span></div>'
                      + "".join(rows) + '</div>')
            dl.replace_with(new)
        else:
            rows = []
            for r in dl.select(".def-row"):
                k = txt(r.select_one(".def-k"))
                v_el = r.select_one(".def-v")
                vh = inner(v_el) if v_el is not None else ""
                if k or _plain(vh):
                    rows.append(f'<div class="zr-reason"><span class="zr-reason-no">{len(rows) + 1:02d}</span>'
                                f'<div class="zr-reason-b"><b>{esc(k)}</b>'
                                f'<div class="zr-reason-v">{vh}</div></div></div>')
            new = _mk('<div class="zr-reasons"><div class="zr-cap"><b>逐条对照</b>'
                      '<span>标签 · 释义 —— 逐行保留</span></div>' + "".join(rows) + '</div>')
            dl.replace_with(new)

    # —— 6.1 art-compare → zr-diverge ——
    for cmp_ in list(body.select(".art-compare")):
        cards = []
        for a in cmp_.select(".art-cmp"):
            hd = a.find("header")
            b = hd.find("b") if hd is not None else None
            em = hd.find("em") if hd is not None else None
            title = txt(b) or "一说"
            tag = txt(em) or "说"
            v = a.select_one(".art-cmp-v")
            vh = inner(v) if v is not None else ""
            cards.append(f'<article class="zr-dv"><header class="zr-dv-h"><b>{esc(title)}</b>'
                         f'<em class="zr-dv-tag">{esc(tag)}</em></header>'
                         f'<div class="zr-dv-v">{vh}</div></article>')
        if cards:
            new = _mk('<div class="zr-diverge"><div class="zr-cap"><b>另一说留作什么</b>'
                      '<span>两说并列 · 留作「若必须办」的缓冲依据与排序校验</span></div>'
                      f'<div class="zr-dv-grid">{"".join(cards)}</div></div>')
            cmp_.replace_with(new)

    # —— 6.1 口径对撞 / 6.2 宽严两说 / 6.3 危日四家：从 div.tb 解包并加题头 ——
    for cl in list(body.select(".zr-clash")):
        tb = cl.find_parent("div", class_="tb")
        cap_text = ""
        if tb is not None:
            tc = tb.select_one(".tb-cap")
            if tc is not None:
                cap_text = txt(tc)
        cards = list(cl.find_all(recursive=False))
        new = _mk(f'<div class="zr-clash"><div class="zr-cap"><b>{esc(cap_text or "各判什么")}</b>'
                  '<span>建除 · 黄道值神 · 神煞 · 宜忌 —— 四套口径各判什么</span></div>'
                  '<div class="zr-clash-grid"></div></div>')
        grid = new.select_one(".zr-clash-grid")
        for c in cards:
            grid.append(c.extract())
        if tb is not None:
            tb.replace_with(new)
        else:
            cl.replace_with(new)

    for w in list(body.select(".zr-wide")):
        tb = w.find_parent("div", class_="tb")
        cap_text = ""
        if tb is not None:
            tc = tb.select_one(".tb-cap")
            if tc is not None:
                cap_text = txt(tc)
        cols = list(w.find_all(recursive=False))
        new = _mk(f'<div class="zr-wide"><div class="zr-cap"><b>{esc(cap_text or "各判什么")}</b>'
                  '<span>月破 · 三煞 —— 严说与宽说并列，按事项性质分流</span></div></div>')
        for c in cols:
            new.append(c.extract())
        if tb is not None:
            tb.replace_with(new)
        else:
            w.replace_with(new)

    for scs in list(body.select(".zr-schools")):
        tb = scs.find_parent("div", class_="tb")
        cap_text = ""
        if tb is not None:
            tc = tb.select_one(".tb-cap")
            if tc is not None:
                cap_text = txt(tc)
        cards = list(scs.find_all(recursive=False))
        new = _mk(f'<div class="zr-schools"><div class="zr-cap"><b>{esc(cap_text or "各判什么")}</b>'
                  '<span>排盘判凶 · 星历考原系 / 选择宗镜系 / 黄历口诀判吉 —— 四家口径并列</span></div>'
                  '<div class="zr-schools-grid"></div></div>')
        grid = new.select_one(".zr-schools-grid")
        for c in cards:
            grid.append(c.extract())
        if tb is not None:
            tb.replace_with(new)
        else:
            scs.replace_with(new)

    # —— 6.4 官修 vs 民俗（at-options → zr-says） ——
    tblcaps = list(body.select("p.tbl-cap"))
    cap_text = txt(tblcaps[0]) if tblcaps else ""
    for tc in tblcaps:
        tc.decompose()
    for opt in list(body.select(".at-options")):
        cards = []
        for a in opt.select(".ato"):
            hd = a.find("header")
            hb = hd.find("b") if hd is not None else None
            title = txt(hb) or "一说"
            fields = []
            for f in a.select(".ato-f"):
                i_el = f.find("i")
                lab = txt(i_el) if i_el is not None else ""
                v_el = f.find("span")
                vh = inner(v_el) if v_el is not None else ""
                fields.append(f'<div class="zr-say-f"><i>{esc(lab)}</i><span>{vh}</span></div>')
            cards.append(f'<article class="zr-say"><header class="zr-say-h"><b>{esc(title)}</b></header>'
                         f'<div class="zr-say-body">{"".join(fields)}</div></article>')
        new = _mk(f'<div class="zr-says"><div class="zr-cap"><b>{esc(cap_text or "各判什么")} · 官修与民俗</b>'
                  '<span>协纪系 与 通书系 —— 来源分开，冲突并列</span></div>'
                  f'<div class="zr-says-grid">{"".join(cards)}</div></div>')
        opt.replace_with(new)

    # —— 5.2 神煞逐条来源（at-ss → zr-sources） ——
    for ass in list(body.select(".at-ss")):
        tb = ass.find_parent("div", class_="tb")
        cards = []
        hard = ("五离", "八专")
        shaxiong = ("九坎", "九焦", "土符", "大煞")
        for c in ass.select(".at-ss-card"):
            h5 = c.find("h5")
            name = txt(h5)
            meta_wrap = c.select_one(".at-ss-meta2")
            fields = []
            tag, tone = "成立", "good"
            if name in hard:
                tag, tone = "硬忌", "bad"
            elif name in shaxiong:
                tag, tone = ("泛煞" if "泛煞" in txt(c) else "成立"), "xiong"
            spans = meta_wrap.find_all("span", recursive=False) if meta_wrap is not None else []
            for sp in spans:
                i_el = sp.find("i")
                lab = txt(i_el) if i_el is not None else ""
                if i_el is not None:
                    i_el.extract()
                vh = inner(sp)
                vp = _plain(vh)
                if "成立否" in lab:
                    if "硬忌" in vp:
                        tag, tone = "硬忌", "bad"
                    elif "不成立" in vp and tone != "xiong":
                        tag, tone = "不成立", "warn"
                fields.append(f'<div class="zr-src-f"><i>{esc(lab)}</i><span>{vh}</span></div>')
            cards.append(f'<article class="zr-src {tone}"><header class="zr-src-h"><b>{esc(name)}</b>'
                         f'<em class="zr-src-tag">{esc(tag)}</em></header>'
                         f'<div class="zr-src-meta">{"".join(fields)}</div></article>')
        new = _mk('<div class="zr-sources"><div class="zr-cap"><b>神煞逐条来源</b>'
                  '<span>十五位神煞 · 出自哪本书 / 主什么事 / 本日成立否 —— 不只罗列名字</span></div>'
                  f'<div class="zr-src-grid">{"".join(cards)}</div></div>')
        if tb is not None:
            tb.replace_with(new)
        else:
            ass.replace_with(new)

    # —— 8.2 三档候选日（zr-cands 重排 + 题头 + 清理空行） ——
    for cands in list(body.select(".zr-cands")):
        tb = cands.find_parent("div", class_="tb")
        cards = []
        for card in cands.select(".zr-cand"):
            for row in list(card.select(".zr-cand-row")):
                sp = row.find("span")
                if sp is not None and not _plain(inner(sp)):
                    row.decompose()
            cards.append(card.extract())
        marks = []
        for card in cards:
            hd = card.find("header")
            st = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
            d = card.select_one(".zr-cand-date b")
            gz = card.select_one(".zr-cand-date em")
            if st or d is not None:
                marks.append(f"{st} {txt(d)}{txt(gz)}".strip())
        sub = " · ".join(marks) + " —— 四级排序：事项专属忌 → 宜忌表 → 建除黄道 → 吉神"
        new = _mk(f'<div class="zr-cands"><div class="zr-cap"><b>三档候选日</b>'
                  f'<span>{esc(sub)}</span></div><div class="zr-cands-grid"></div></div>')
        grid = new.select_one(".zr-cands-grid")
        for c in cards:
            grid.append(c)
        if tb is not None:
            tb.replace_with(new)
        else:
            cands.replace_with(new)

    # —— 9.1 趋吉（at-actions → 金标双翼行动盘 zr-actions） ——
    for act in list(body.select(".at-actions")):
        tb = act.find_parent("div", class_="tb")
        lot = []
        for a in act.select(".ata-item"):
            k = txt(a.select_one(".ata-k"))
            main_el = a.select_one(".ata-main")
            main = inner(main_el) if main_el is not None else ""
            why_el = a.select_one(".ata-why")
            why = inner(why_el) if why_el is not None else ""
            note = ""
            if _plain(why):
                note = re.sub(r"<i>\s*据\s*</i>", "据 ", why).strip()
                if note == why and not note.startswith("据"):
                    note = "据 " + note
            lot.append({"title": esc(k), "body": main, "note": note})
        if not lot:
            continue
        new = _mk(board_html("zr-actions", "ji", "趋吉",
                             "按三档落地，每条附据", lot))
        if tb is not None:
            tb.replace_with(new)
        else:
            act.replace_with(new)

    # —— 风险边界：金标 verdict-card.art-vc-plain（root_cls 保留 zr-risk）+ 免责边注 ——
    for h2 in body.find_all("h2"):
        if "风险边界" not in txt(h2):
            continue
        sibs = []
        s = h2.find_next_sibling()
        while s is not None and s.name != "h2":
            if s.name in ("article", "blockquote", "p") or (
                    s.name == "div" and "zr-" not in " ".join(s.get("class") or [])):
                sibs.append(s)
            s = s.find_next_sibling()
        if not sibs:
            break
        vc = next((x for x in sibs if "verdict-card" in (x.get("class") or [])), None)
        bq = next((x for x in sibs if x.name == "blockquote"
                   and "art-note-line" in (x.get("class") or [])), None)
        entries = []
        head = "逐句落到本盘"
        if vc is not None:
            hd = vc.select_one(".vc-head")
            if hd is not None and txt(hd):
                head = txt(hd)
            box = vc.select_one(".vc-body") or vc
            for p in box.find_all(recursive=False):
                if p.name != "p":
                    continue
                lab_el = p.select_one(".p-label")
                label = txt(lab_el) if lab_el is not None else ""
                if lab_el is not None:
                    lab_el.extract()
                text_html = inner(p).strip()
                key = p.get("data-key") or ""
                if not key or key == "default":
                    key = {"本盘边界": "landing", "一处已知风险": "counter"}.get(label, "default")
                if label:
                    entries.append({"label": label, "text": text_html, "key": key})
                else:
                    entries.append({"text": text_html})
        else:
            for x in sibs:
                if x is bq:
                    continue
                entries.append({"text": inner(x)})
        disclaimer = inner(bq) if bq is not None else ""
        new_html = risk_html(entries, root_cls="zr-risk",
                             disclaimer=disclaimer, head=head)
        first = sibs[0]
        for node in frag(new_html):
            first.insert_before(node)
        for x in sibs:
            x.decompose()
        break

    # —— 清理旧 div.tb 外壳（保留全部子组件） ——
    for tb in list(body.select("div.tb")):
        kids = list(tb.find_all(recursive=False))
        if not kids:
            tb.decompose()
            continue
        for k in kids:
            cls = k.get("class") or []
            if "tb-cap" in cls or "tbl-cap" in cls:
                t = txt(k)
                if t:
                    tb.insert_before(_mk(f'<p class="zr-sub-note">{esc(t)}</p>'))
                k.decompose()
                continue
            tb.insert_before(k.extract())
        tb.decompose()

    # —— 兜底：确保专属签名类 zr-head 出现（盘图缺栏头时落到首个根组件题头） ——
    if body.select_one(".zr-head") is None:
        first = body.select_one(".zr-cap b")
        if first is not None:
            _add(first, "zr-head")


# ===== R3_DESIGN_PATCH_20261217：第三轮设计整改（候选日 / 口径对撞 / 四家 / 神煞来源 / 5.3 判词卡 / at-cert） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第三轮：择日重点图鉴重排 =====
   1) 修根容器栅格病：.zr-cands / .zr-clash / .zr-schools 早年写了 2~3 列根栅格，
      题头占满一行后内层网格被挤进单列 → 右侧留下大片空白；这里根容器回 block；
   2) 8.2 候选日：首推整行 + 其余 2×2 细线铺满（5 卡不空格）；
   3) 6.1 口径对撞 / 6.3 四家口径：2×2 细线满幅；
   4) 5.2 神煞逐条来源：15 位 → 3 列 × 5 行正好铺满；
   5) 5.3 结论 / 依据 / 置信度：金标判词卡（狐橙判条 + 左侧标签栏 + 行分线）；
   6) 确定性标注 at-cert：三栏细线牙版 + 状态分色顶线。 */
body .zr-cands,body .zr-clash,body .zr-schools{display:block!important}
body .zr-cands-grid{display:grid!important;flex-wrap:nowrap!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;padding:0!important;margin:0!important;background:var(--line)!important}
body .zr-cands-grid>.zr-cand{min-width:0!important;padding:3.4mm 4mm 3.2mm!important;background:#fff!important;
  border:0!important;border-top:0!important;box-shadow:inset 0 2pt 0 var(--line2)!important}
body .zr-cands-grid>.zr-cand.top{grid-column:1/-1!important;background:#FCFBF8!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .zr-cands-grid>.zr-cand.good{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .zr-cands-grid>.zr-cand.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .zr-cands-grid>.zr-cand.top .zr-cand-date b{font-size:17pt!important}
body .zr-clash-grid,body .zr-schools-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body .zr-clash-grid>.zr-cl,body .zr-schools-grid>.zr-sc{background:#fff!important;border:0!important;min-width:0!important}
body .zr-src-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
/* 5.3 判词卡 */
body .zr-vcard{position:relative!important;background:#fff!important;border:.5pt solid var(--line2)!important;
  border-left:2.4mm solid var(--fox)!important;border-top:1pt solid var(--ink)!important;border-bottom:0!important;overflow:hidden!important}
body .zr-vcard .vc-head{padding:3mm 4mm 2.4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .zr-vcard .vc-head>.vc-conclusion{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:800!important;line-height:1.82!important}
body .zr-vcard .vc-body{display:flex!important;flex-direction:column!important;padding:0!important;gap:0!important}
body .zr-vcard .vc-body>.source-p{position:relative!important;display:block!important;margin:0!important;
  padding:2.6mm 4mm 2.6mm 29mm!important;border-bottom:.5pt solid var(--line)!important;
  font-family:var(--serif)!important;font-size:9pt!important;line-height:1.82!important;color:var(--ink2)!important}
body .zr-vcard .vc-body>.source-p:last-child{border-bottom:0!important}
body .zr-vcard .vc-body>.source-p>.p-label{position:absolute!important;left:4mm!important;top:3mm!important;
  display:inline-flex!important;align-items:center!important;gap:1.4mm!important;width:21mm!important;padding:0!important;
  font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:800!important;letter-spacing:.12em!important;
  color:var(--fox-deep)!important;line-height:1.6!important}
body .zr-vcard .vc-body>.source-p>.p-label::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--fox)}
body .zr-vcard .vc-body>.source-p:not(.point){padding:3mm 4mm!important;background:#fff!important;
  font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;line-height:1.66!important;color:var(--ink)!important}
body .zr-vcard .vc-body>.source-p.zr-conf{padding:2.4mm 4mm!important;background:#FAFAF8!important;
  font-family:var(--sans)!important;font-size:8.4pt!important;line-height:1.72!important;color:var(--ink2)!important}
/* 确定性标注 at-cert */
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
  body .zr-cands-grid,body .zr-clash-grid,body .zr-schools-grid{grid-template-columns:1fr!important}
  body .zr-cands-grid>.zr-cand.top{grid-column:auto!important}
  body .zr-src-grid,body .at-cert{grid-template-columns:1fr!important}
  body .zr-vcard .vc-body>.source-p{padding:2.4mm 4mm!important}
  body .zr-vcard .vc-body>.source-p>.p-label{position:static!important;display:inline-flex!important;width:auto!important;margin-right:2mm!important}
}
"""

_r3_prev_polish = polish


def _r3_polish(soup):
    body = soup.body or soup
    # 5.3 结论 / 依据 / 置信度：判词卡加挂 zr-vcard，题头签改为「结论」；置信度段加 zr-conf
    for h3 in body.find_all("h3"):
        if "结论" not in txt(h3) or "置信度" not in txt(h3):
            continue
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("h2", "h3"):
            if nxt.name == "article" and "verdict-card" in (nxt.get("class") or []):
                cls = list(nxt.get("class") or [])
                if "zr-vcard" not in cls:
                    cls.append("zr-vcard")
                    nxt["class"] = cls
                head = nxt.select_one(".vc-head")
                if head is not None:
                    head["data-k"] = "结论"
                    sp = head.find("span", recursive=False)
                    if sp is not None:
                        sp.string = "结论"
                for p in nxt.select(".vc-body>p.source-p"):
                    if "置信度" in txt(p) and "point" not in (p.get("class") or []):
                        cl = list(p.get("class") or [])
                        if "zr-conf" not in cl:
                            cl.append("zr-conf")
                            p["class"] = cl
            nxt = nxt.find_next_sibling()


def polish(soup):
    _r3_prev_polish(soup)
    _r3_polish(soup)
    _r4_polish(soup)


# ===== R4_DESIGN_PATCH_20261217：第四轮设计整改（择日重点图鉴精修 + 5.3 判词卡 + at-cert） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第四轮：择日重点图鉴精修 =====
   1) 题头标题不折行（候选日「三档候选日」不再断成两行）；
   2) 候选日：日期等宽大字 + 干支方章 + 判词条；首推整行纸底；
   3) 神煞来源：15 条 3×5 满铺（删掉第 15 条跨行留下的空格），字段左标右值 12mm 栏；
   4) 四家 / 对撞：2×2 满幅，题名/方章/正文/出处四级层次；
   5) 编号三件（陷阱/应期/时辰取舍）：统一 12mm 编号栏 + 衬线正文；
   6) 5.3 判词卡对齐金标：4px 狐橙判条 + 米白卡头 + 置信度分色行；
   7) at-cert 三栏证书版：状态签置顶、标题不折行、条目方点分色。 */
body .zr-cap{flex-wrap:nowrap!important}
body .zr-cap b{flex:0 0 auto!important;white-space:nowrap!important}
body .zr-cap span{flex:1 1 auto!important;min-width:0!important}

/* —— 8.2 三档候选日 —— */
body .zr-cands-grid{gap:1px!important;background:var(--line)!important;padding:0!important;margin:0!important}
body .zr-cands-grid>.zr-cand{padding:3.6mm 4.2mm 3.4mm!important;box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .zr-cands-grid>.zr-cand.top{grid-column:1/-1!important;background:#FCFBF8!important;box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .zr-cands-grid>.zr-cand.good{box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .zr-cands-grid>.zr-cand.bad{box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important}
body .zr-cand header{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
  gap:2mm!important;margin:0 0 1.4mm!important;padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-cand header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  letter-spacing:.08em!important;line-height:1.5!important;color:var(--ink)!important}
body .zr-cand header em{flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.2pt!important;font-weight:800!important;letter-spacing:.12em!important;padding:.15mm 1.5mm!important;
  border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important}
body .zr-cand.top header em{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .zr-cand.good header em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .zr-cand.bad header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .zr-cand-date{display:flex!important;align-items:baseline!important;gap:2.4mm!important;margin:0 0 1.4mm!important}
body .zr-cand-date b{font-family:var(--num)!important;font-size:16pt!important;font-weight:700!important;
  letter-spacing:.01em!important;line-height:1.25!important;color:var(--ink)!important}
body .zr-cand.top .zr-cand-date b{font-size:20pt!important}
body .zr-cand-date em{font-style:normal!important;font-family:var(--serif)!important;font-size:10.4pt!important;
  font-weight:800!important;line-height:1.4!important;padding:.15mm 1.8mm!important;
  border:1pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;background:#fff!important}
body .zr-cand.good .zr-cand-date em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .zr-cand.bad .zr-cand-date em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .zr-cand-row{display:grid!important;grid-template-columns:32mm minmax(0,1fr)!important;gap:2.4mm!important;
  align-items:baseline!important;padding:1.2mm 0!important;border-top:.5pt dotted var(--line2)!important;
  font-family:var(--serif)!important;font-size:8.4pt!important;line-height:1.7!important;color:var(--ink)!important}
body .zr-cand-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .zr-cand-split{display:flex!important;flex-direction:column!important;gap:1mm!important;
  padding:1.4mm 0!important;border-top:.5pt dotted var(--line2)!important}
body .zr-cand-split p{position:relative!important;display:block!important;margin:0!important;
  padding-left:16mm!important;font-family:var(--serif)!important;font-size:8.4pt!important;
  line-height:1.7!important;color:var(--ink2)!important}
body .zr-cand-split p i{position:absolute!important;left:0!important;top:.35mm!important;width:15mm!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.08em!important;line-height:1.9!important}
body .zr-cand-split p.good i{color:var(--jade-deep)!important}
body .zr-cand-split p.good b{color:var(--jade-deep)!important}
body .zr-cand-split p.bad i{color:var(--cinnabar)!important}
body .zr-cand-split p.bad b{color:var(--cinnabar)!important}
body .zr-cand-verdict{display:flex!important;align-items:flex-start!important;gap:2.4mm!important;
  margin:1.6mm 0 0!important;padding:2mm 2.6mm!important;background:var(--paper-deep)!important;
  border-left:1.6mm solid var(--fox)!important;font-family:var(--serif)!important;font-size:9pt!important;
  font-weight:700!important;line-height:1.72!important;color:var(--ink)!important}
body .zr-cand-verdict i{flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
  width:5.6mm!important;height:5.6mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:7.6pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;background:var(--fox-deep)!important}
body .zr-cand-verdict b{font-weight:800!important;color:var(--ink)!important}
body .zr-cand.good .zr-cand-verdict{background:#F7FBF9!important;border-left-color:var(--jade-deep)!important}
body .zr-cand.good .zr-cand-verdict i{background:var(--jade-deep)!important}
body .zr-cand.bad .zr-cand-verdict{background:#FDF8F7!important;border-left-color:var(--cinnabar)!important}
body .zr-cand.bad .zr-cand-verdict i{background:var(--cinnabar)!important}

/* —— 5.2 神煞逐条来源：3 列 × 5 行满铺，不留空格 —— */
body .zr-src-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body .zr-src-grid>.zr-src{position:relative!important;display:flex!important;flex-direction:column!important;
  min-width:0!important;padding:3mm 3.4mm 2.8mm!important;background:#fff!important;border:0!important;
  box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .zr-src-grid>.zr-src:last-child:nth-child(odd){grid-column:auto!important}
body .zr-src-grid>.zr-src.warn{box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important;background:#FCFBF8!important}
body .zr-src-grid>.zr-src.good{box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .zr-src-grid>.zr-src.xiong{box-shadow:inset 0 2.4pt 0 var(--ochre)!important}
body .zr-src-grid>.zr-src.bad{box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important;background:#FDF8F7!important}
body .zr-src .zr-src-h{align-items:baseline!important;gap:1.6mm!important;padding-bottom:1.2mm!important;
  margin-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-src .zr-src-h b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
  line-height:1.45!important;color:var(--ink)!important}
body .zr-src .zr-src-tag{flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.8pt!important;font-weight:800!important;letter-spacing:.1em!important;padding:.15mm 1.3mm!important;
  border:.5pt solid var(--line2)!important;white-space:nowrap!important}
body .zr-src .zr-src-meta{display:flex!important;flex-direction:column!important;gap:0!important;padding-top:0!important}
body .zr-src .zr-src-f{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:1.4mm!important;
  align-items:baseline!important;padding:1mm 0!important;border:0!important;
  border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .zr-src .zr-src-f:last-child{border-bottom:0!important}
body .zr-src .zr-src-f i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.6pt!important;font-weight:800!important;letter-spacing:.04em!important;line-height:1.9!important;color:var(--faint)!important}
body .zr-src .zr-src-f b{color:var(--ink)!important}

/* —— 6.3 四家口径 / 6.1 口径对撞：2×2 满幅，四级层次 —— */
body .zr-clash-grid,body .zr-schools-grid{gap:1px!important;background:var(--line)!important}
body .zr-clash .zr-cl,body .zr-schools .zr-sc{display:flex!important;flex-direction:column!important;
  min-width:0!important;padding:3.4mm 4mm 3.2mm!important;background:#fff!important;border:0!important;
  box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .zr-clash .zr-cl.mid{box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .zr-clash .zr-cl.bad{box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important}
body .zr-schools .zr-sc.xiong{box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important}
body .zr-schools .zr-sc.ji{box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .zr-clash .zr-cl header,body .zr-schools .zr-sc header{display:flex!important;align-items:baseline!important;
  justify-content:space-between!important;gap:2mm!important;padding:0 0 1.4mm!important;margin:0 0 1.8mm!important;
  border-bottom:.5pt solid var(--line)!important}
body .zr-clash .zr-cl header b,body .zr-schools .zr-sc header b{font-family:var(--serif)!important;
  font-size:11pt!important;font-weight:800!important;line-height:1.5!important;color:var(--ink)!important}
body .zr-clash .zr-cl header em,body .zr-schools .zr-sc header em{flex:0 0 auto!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:800!important;letter-spacing:.08em!important;
  padding:.15mm 1.6mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important}
body .zr-clash .zr-cl.mid header em{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .zr-clash .zr-cl.bad header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .zr-schools .zr-sc.ji header em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .zr-schools .zr-sc.xiong header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .zr-clash .zr-cl p,body .zr-schools .zr-sc p{flex:1 1 auto!important;margin:0 0 1.6mm!important;
  font-family:var(--serif)!important;font-size:9pt!important;line-height:1.8!important;color:var(--ink)!important}
body .zr-clash .zr-cl>span,body .zr-schools .zr-sc>span{display:block!important;margin-top:auto!important;
  padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;
  font-family:var(--sans)!important;font-size:6.6pt!important;line-height:1.65!important;color:var(--faint)!important}

/* —— 1.8 高分陷阱 / 8.3 应期 / 1.9 时辰取舍：统一编号行 —— */
body .zr-trap,body .zr-tm,body .zr-win{grid-template-columns:12mm minmax(0,1fr)!important;
  gap:4mm!important;align-items:start!important;padding:3.2mm 4mm!important}
body .zr-trap-no,body .zr-tm-no,body .zr-win-no{font-family:var(--num)!important;font-size:10pt!important;
  font-weight:700!important;letter-spacing:.02em!important;line-height:1.65!important}
body .zr-trap-no{color:var(--cinnabar)!important}
body .zr-tm-no,body .zr-win-no{color:var(--fox-deep)!important}
body .zr-trap-k{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
  line-height:1.62!important;color:var(--ink)!important;margin-bottom:.8mm!important}
body .zr-trap-v,body .zr-tm-v,body .zr-win-v{font-family:var(--serif)!important;font-size:8.8pt!important;
  line-height:1.82!important;color:var(--ink2)!important}
body .zr-trap-v b{color:var(--cinnabar)!important;font-weight:800!important}
body .zr-tm-tag{display:inline-block!important;margin:0 2mm .8mm 0!important;padding:.15mm 1.6mm!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;
  letter-spacing:.12em!important;border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;
  background:var(--fox-soft)!important;vertical-align:.12em!important}
body .zr-win-b>b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
  line-height:1.62!important;color:var(--ink)!important;margin-bottom:.8mm!important}
body .zr-timing .zr-tm:nth-of-type(even){background:#FCFBF8!important}

/* —— 5.3 结论 / 依据 / 置信度：对齐金标判词卡 —— */
body .zr-vcard{border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
  border-left:4px solid var(--fox)!important;background:#fff!important;box-shadow:none!important;overflow:hidden!important}
body .zr-vcard .vc-head{padding:3mm 4mm 2.6mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .zr-vcard .vc-head>span{margin-bottom:1.4mm!important;font-family:var(--sans)!important;font-size:7pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important}
body .zr-vcard .vc-head .vc-conclusion{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;line-height:1.84!important;color:var(--ink)!important}
body .zr-vcard .vc-body{display:flex!important;flex-direction:column!important;padding:0!important;gap:0!important;background:#fff!important}
body .zr-vcard .vc-body>.source-p{position:relative!important;display:block!important;margin:0!important;
  padding:2.6mm 4mm 2.6mm 31mm!important;border-bottom:.5pt solid var(--line)!important;
  font-family:var(--serif)!important;font-size:9pt!important;line-height:1.84!important;color:var(--ink2)!important}
body .zr-vcard .vc-body>.source-p:last-child{border-bottom:0!important}
body .zr-vcard .vc-body>.source-p>.p-label{position:absolute!important;left:4mm!important;top:2.9mm!important;
  display:inline-flex!important;align-items:center!important;gap:1.4mm!important;width:23mm!important;padding:0!important;
  font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:800!important;
  letter-spacing:.1em!important;line-height:1.6!important;color:var(--fox-deep)!important}
body .zr-vcard .vc-body>.source-p>.p-label::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--fox)}
body .zr-vcard .vc-body>.source-p:not(.point){padding:3mm 4mm!important;background:#fff!important;
  font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  line-height:1.7!important;color:var(--ink)!important}
body .zr-vcard .vc-body>.source-p.zr-conf{padding:2.6mm 4mm 2.6mm 31mm!important;background:#FAFAF8!important;
  font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.78!important;color:var(--ink2)!important;
  box-shadow:inset 1.2mm 0 0 var(--line2)!important}
body .zr-vcard .zr-conf-high{box-shadow:inset 1.2mm 0 0 var(--jade-deep)!important;background:#F7FBF9!important}
body .zr-vcard .zr-conf-mid{box-shadow:inset 1.2mm 0 0 var(--ochre)!important;background:#FCFAF5!important}
body .zr-vcard .zr-conf-low{box-shadow:inset 1.2mm 0 0 var(--cinnabar)!important;background:#FDF8F7!important}
body .zr-vcard .zr-conf-k{position:absolute!important;left:4mm!important;top:2.8mm!important;display:inline-flex!important;
  align-items:center!important;gap:1.4mm!important;font-family:var(--sans)!important;font-size:6.8pt!important;
  font-weight:800!important;letter-spacing:.04em!important;line-height:1.7!important;color:var(--ochre)!important;white-space:nowrap!important}
body .zr-vcard .zr-conf-k::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--ochre)}
body .zr-vcard .zr-conf-high .zr-conf-k{color:var(--jade-deep)!important}
body .zr-vcard .zr-conf-high .zr-conf-k::before{background:var(--jade-deep)}
body .zr-vcard .zr-conf-low .zr-conf-k{color:var(--cinnabar)!important}
body .zr-vcard .zr-conf-low .zr-conf-k::before{background:var(--cinnabar)}

/* —— 确定性标注 at-cert：三栏证书版（状态签置顶，标题整行） —— */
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
  body .zr-cand-row{grid-template-columns:1fr!important;gap:.6mm!important}
  body .zr-cands-grid,body .zr-clash-grid,body .zr-schools-grid{grid-template-columns:1fr!important}
  body .zr-src-grid,body .at-cert{grid-template-columns:1fr!important}
  body .zr-vcard .vc-body>.source-p{padding:2.4mm 4mm!important}
  body .zr-vcard .vc-body>.source-p>.p-label{position:static!important;display:inline-flex!important;
    width:auto!important;margin-right:2mm!important}
  body .zr-vcard .zr-conf-k{position:static!important;display:inline-flex!important;margin-right:2mm!important}
}
"""


def _r4_polish(soup):
    """5.3 判词卡：置信度行按高/中/低分色，并把首段「置信度：高——」收成左栏签。"""
    for p in soup.select(".zr-vcard .zr-conf"):
        t = txt(p)
        cls = [c for c in (p.get("class") or []) if c and not c.startswith("zr-conf-")]
        if "置信度：高" in t:
            cls.append("zr-conf-high")
        elif "置信度：中" in t:
            cls.append("zr-conf-mid")
        elif "置信度：低" in t:
            cls.append("zr-conf-low")
        p["class"] = cls
        if p.find("b") is None and len(p.contents) == 1 and not getattr(p.contents[0], "name", None):
            raw = str(p.contents[0])
            if "——" in raw:
                head, rest = raw.split("——", 1)
                p.clear()
                b = soup.new_tag("b")
                b["class"] = ["zr-conf-k"]
                b.string = head + "——"
                p.append(b)
                p.append(rest)
