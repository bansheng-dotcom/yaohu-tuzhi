# -*- coding: utf-8 -*-
"""择日 专属图鉴扩展（v2–v5）。"""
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
    hours_sub = "逐时列 · 十二时辰无一吉 · 推荐时辰为空"
    hr_cells = body.select(".zr-hours .zr-hc")
    if hr_cells:
        n_ji = sum(1 for c in hr_cells if "ji" in (c.get("class") or []))
        n_xiong = sum(1 for c in hr_cells if "xiong" in (c.get("class") or []))
        n_ping = len(hr_cells) - n_ji - n_xiong
        if n_ji > 0:
            hours_sub = f"逐时列 · {n_ji} 吉 / {n_ping} 平 / {n_xiong} 凶 · 推荐时辰已列"
    for sel, title, sub in [
        (".zr-dayu", "日课全量", "四柱 · 历法档案 · 月建 —— 排盘直出，可复算"),
        (".zr-spirits", "吉神 · 凶煞逐条", "各附出处 / 主事 / 与本问关系 —— 吉凶同台，两面对照"),
        (".zr-four", "时空四件", "彭祖百忌 · 吉神方位 · 胎神 · 冲煞 —— 定「谁避」与「哪方避」"),
        (".zr-cal", "口径校准", "盘面口径 与 原文口径 并列 —— 不替任何一边圆场"),
        (".zr-yiji", "宜忌 · 协纪宜忌表", "逐条照抄，不改写 —— 宜栏 / 忌栏"),
        (".zr-hours", "十二时辰吉凶", hours_sub),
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
            has_yuede = any("月德" in (it["k"] + it["v"]) for it in items)
            rules_sub = (("建除黄道" + ("月德" if has_yuede else "")) +
                         "以原文为主判 · 神煞宜忌等直接采信 · 评分只当算术")
            new = _mk('<div class="zr-rules"><div class="zr-cap"><b>本报告的处置 · 三则</b>'
                      f'<span>{esc(rules_sub)}</span></div>'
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
            alltxt = " ".join(_plain(it["k"] + " " + it["v"]) for it in items)
            deny = any(w in alltxt for w in ("无一吉时", "没有一个吉时", "退路不成立", "无推荐"))
            ok_hrs, bad_hrs = [], []
            for it in items:
                vp = _plain(it["v"])
                for m in re.finditer(r"([子丑寅卯辰巳午未申酉戌亥])时[（(]\s*(\d{2}:\d{2})\s*[–—\-~至]\s*(\d{2}:\d{2})", vp):
                    s0, e0 = m.start(), m.end()
                    ctx_b, ctx_a = vp[max(0, s0 - 8):s0], vp[e0:e0 + 10]
                    hname = m.group(1) + "时"
                    (bad_hrs if ("避" in ctx_b or "凶" in ctx_a) else ok_hrs).append(hname)
            if deny:
                win_sub = ("无一吉时 → 退路不成立；若必须办，只取「平」时里的" + "与".join(ok_hrs)) \
                    if ok_hrs else "无一吉时 → 退路不成立；建议改期"
            elif ok_hrs:
                win_sub = "有吉时可取（推荐 " + "、".join(ok_hrs) + "）" + \
                          ("；避 " + "、".join(bad_hrs) if bad_hrs else "")
            else:
                win_sub = "当日时辰取舍 —— 逐条比对，不硬推一个"
            new = _mk('<div class="zr-window"><div class="zr-cap"><b>当日时辰取舍 · 只取两句</b>'
                      f'<span>{esc(win_sub)}</span></div>'
                      + "".join(rows) + '</div>')
            led.replace_with(new)
        elif "8.2" in h:
            rows = []
            for it in items:
                k = f'<b class="zr-trap-k">{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-trap"><span class="zr-trap-no">{esc(it["no"])}</span>'
                            f'<div class="zr-trap-b">{k}<p class="zr-trap-v">{it["v"]}</p></div></div>')
            traps = [b for b in (_plain(_first_bold(it["v"])) for it in items) if b]
            trap_sub = " · ".join(traps) if traps else "满分不等于可用 · 分数高不等于不犯忌 · 分数低不等于真凶"
            new = _mk('<div class="zr-traps"><div class="zr-cap"><b>三个数的对照 · 高分陷阱</b>'
                      f'<span>{esc(trap_sub)}</span></div>'
                      + "".join(rows) + '</div>')
            led.replace_with(new)
        elif "8.3" in h:
            rows = []
            tdates = []
            for it in items:
                tag = f'<em class="zr-tm-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
                k = f'<b class="zr-tm-k">{it["k"]}</b>' if _plain(it["k"]) else ""
                rows.append(f'<div class="zr-tm"><span class="zr-tm-no">{esc(it["no"])}</span>'
                            f'<div class="zr-tm-b">{tag}{k}<p class="zr-tm-v">{it["v"]}</p></div></div>')
                dm = re.search(r"(\d{1,2}-\d{1,2})", _plain(it["v"]))
                if dm and dm.group(1) not in tdates:
                    tdates.append(dm.group(1))
            tim_sub = ("选 " + " / ".join(tdates) + " 各自的应期与验证边界") if tdates else "所选之日本身，不往后推"
            new = _mk('<div class="zr-timing"><div class="zr-cap"><b>应期 · 所选之日不往后推</b>'
                      f'<span>{esc(tim_sub)}</span></div>'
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
            brief_src = ""
            prev = led.find_previous_sibling()
            while prev is not None and prev.name not in ("h2", "h3"):
                ptxt = prev.get_text(" ", strip=True)
                if re.search(r"\d{1,2}-\d{1,2}\s*[（(]", ptxt):
                    brief_src = ptxt
                    break
                prev = prev.find_previous_sibling()
            brief_sub = " · ".join(
                f"{d} {lab}" for d, lab in re.findall(
                    r"(\d{1,2}-\d{1,2})\s*[（(]([^）)]+)[）)]", _plain(brief_src)))
            if not brief_sub:
                brief_sub = " · ".join(_plain(it["k"]) for it in items if _plain(it["k"])) \
                    or "三个日期各附一句"
            new = _mk('<div class="zr-brief"><div class="zr-cap"><b>今日可行的一小步 · 三个日期各附一句</b>'
                      f'<span>{esc(brief_sub)}</span></div>'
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
        names = []
        cur = ""
        cur_idx = -1
        for gr in ag.select(".at-gr"):
            nm = gr.select_one(".at-gr-name b")
            name = txt(nm)
            names.append(name)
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
                    cur_idx = len(names) - 1
            now_html = f'<em class="zr-tier-now">{esc(nowt)}</em>' if nowt else ""
            note_html = f'<span class="zr-tier-note">{noteh}</span>' if _plain(noteh) else ""
            tiers.append(f'<article class="{cls}"><div class="zr-tier-h"><b>{esc(name)}</b>{now_html}</div>'
                         f'<p class="zr-tier-crit">{crith}</p>{note_html}</article>')
        grade_tail = ""
        if cur_idx > 0 and cur_idx + 1 < len(names):
            grade_tail = f"—— 不是{names[cur_idx - 1]}，也不是{names[cur_idx + 1]}"
        new = _mk(f'<div class="zr-grade"><div class="zr-cap"><b>七级评级 · 本盘落点</b>'
                  f'<span>七档阶梯 · 本日落在「{esc(cur or "下平")}」{esc(grade_tail)}</span></div>'
                  f'<div class="zr-tiers">{"".join(tiers)}</div></div>')
        ag.replace_with(new)

    # —— 剩余 def-list：4.3 逐项打分 → zr-rubric；6.1 / 6.2 取谁与理由 → zr-reasons ——
    for dl in list(body.select("div.def-list")):
        h = _prev_head(dl)
        if "4.3" in h or "七级评级" in h:
            rows = []
            rub_total = ""
            rub_rating = ""
            rub_asides = []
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
                    m = re.search(r"[+＋−\-–]?\s*\d+", _plain(vh))
                    if m:
                        rub_total = m.group(0).replace(" ", "")
                    mr = re.search(r"落「([^」]+)」", _plain(vh)) or re.search(r"「([^」]+)」", _plain(vh))
                    if mr:
                        rub_rating = mr.group(1)
                elif k.startswith("为什么"):
                    cls += " aside"
                    m2 = re.search(r"「([^」]+)」", k)
                    rub_asides.append(m2.group(1) if m2 else re.sub(r"^为什么(不是)?", "", k))
                rows.append(f'<div class="{cls}"><span class="zr-rub-k">{esc(k)}</span>'
                            f'<div class="zr-rub-v">{vh}</div></div>')
            rub_sub = (f"五层净分合计 {rub_total} 落「{rub_rating}」"
                       if rub_total and rub_rating else "五层净分逐项对账")
            if rub_asides:
                rub_sub += "· 为什么不是" + " / ".join(rub_asides)
            new = _mk('<div class="zr-rubric"><div class="zr-cap"><b>层次精讲 · 逐项打分</b>'
                      f'<span>{esc(rub_sub)}</span></div>'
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
        xiong_names, ji_names = [], []
        for c in cards:
            nm = txt(c.find("b"))
            st = txt(c.find("em"))
            if nm:
                (xiong_names if "凶" in st else ji_names).append(nm)
        if xiong_names and ji_names:
            sch_sub = (f"{' / '.join(xiong_names)}判凶 · {' / '.join(ji_names)}判吉"
                       " —— 四家口径并列")
        elif ji_names:
            sch_sub = f"{' / '.join(ji_names)} —— 各家口径并列"
        elif xiong_names:
            sch_sub = f"{' / '.join(xiong_names)}判凶 —— 各家口径并列"
        else:
            sch_sub = "各家口径并列"
        new = _mk(f'<div class="zr-schools"><div class="zr-cap"><b>{esc(cap_text or "各判什么")}</b>'
                  f'<span>{esc(sch_sub)}</span></div>'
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
            orig_cls = c.get("class") or []
            cat_tone = ""
            if "cat" in orig_cls:
                cat_tone = "xiong" if "xiong" in orig_cls else ("good" if "ji" in orig_cls else "")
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
            if cat_tone:
                # 表里给了明确吉/凶类：分谱按类别走，标签只表达本日成立否
                if tag == "硬忌":
                    tone = "bad"
                elif tag == "不成立":
                    tone = "warn" if cat_tone == "good" else "xiong"
                elif tag == "泛煞":
                    tone = "xiong"
                else:
                    tone = cat_tone
            cards.append(f'<article class="zr-src {tone}"><header class="zr-src-h"><b>{esc(name)}</b>'
                         f'<em class="zr-src-tag">{esc(tag)}</em></header>'
                         f'<div class="zr-src-meta">{"".join(fields)}</div></article>')
        new = _mk('<div class="zr-sources"><div class="zr-cap"><b>神煞逐条来源</b>'
                  f'<span>{_zr_cn(len(cards))}位神煞 · 出自哪本书 / 主什么事 / 本日成立否 —— 不只罗列名字</span></div>'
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


# ==========================================================================
# CSS：择日 v5 典藏重设计（白纸墨线 · 书口谱头 · 方章 · 台账 / 谱表 / 瀑布 / 罗盘）
# ==========================================================================
CSS_ZR_V5 = r"""
/* ===== 择日 v5 典藏重设计（2026-12-20） ===== */
/* —— 统一谱头：墨方印 + 衬线题 + 发丝引线 + 右副标 —— */
body .zr-cap{display:flex!important;align-items:center!important;justify-content:flex-start!important;
 gap:0!important;flex-wrap:nowrap!important;padding:2.5mm 4.2mm 2.2mm!important;
 background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;margin:0!important;
 text-align:left!important;grid-column:1/-1!important}
body .zr-cap b{display:flex!important;align-items:center!important;gap:2.4mm!important;flex:1 1 auto!important;
 min-width:0!important;white-space:nowrap!important;font-family:var(--serif)!important;
 font-size:10.6pt!important;font-weight:800!important;letter-spacing:.12em!important;
 color:var(--ink)!important;line-height:1.4!important}
body .zr-cap b::before{content:attr(data-seal)!important;display:inline-grid!important;place-items:center!important;
 flex:0 0 auto!important;width:5.6mm!important;height:5.6mm!important;background:var(--ink)!important;
 color:#fff!important;font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;
 letter-spacing:0!important;line-height:1!important}
body .zr-cap b::after{content:""!important;flex:1 1 auto!important;height:0!important;
 border-top:.5pt solid var(--line2)!important;margin:0 0 0 2.6mm!important;min-width:4mm!important}
body .zr-cap span{flex:0 1 auto!important;min-width:0!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:700!important;letter-spacing:.06em!important;
 color:var(--muted)!important;line-height:1.5!important;text-align:right!important;white-space:normal!important}

/* —— 1.1 盘图：十二时辰刻漏谱 —— */
body .zr-pan{background:#fff!important;border:.5pt solid var(--line2)!important;
 border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;
 margin:3mm 0 5.6mm!important;padding:0!important;overflow:hidden!important}
body .zr-pan .zr-cap{padding:2.6mm 4.4mm 2.2mm!important}
body .zr-pan .zr-phead{display:flex!important;align-items:stretch!important;gap:0!important;margin:0!important;
 padding:0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zr-pan .zr-ph-date{flex:0 0 48mm!important;display:flex!important;flex-direction:column!important;
 justify-content:center!important;gap:1mm!important;padding:3.4mm 4.4mm!important;background:#FDF8F4!important;
 border-right:.5pt solid var(--line2)!important}
body .zr-pan .zr-ph-date>i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .zr-pan .zr-ph-date b{display:flex!important;flex-direction:column!important;align-items:flex-start!important;
 gap:.6mm!important;font-family:var(--serif)!important;line-height:1.25!important}
body .zr-pan .zr-ph-d{font-family:var(--num)!important;font-size:13.4pt!important;font-weight:700!important;
 letter-spacing:.01em!important;color:var(--ink)!important}
body .zr-pan .zr-ph-date em{font-style:normal!important;font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .zr-pan .zr-ph-facts{flex:1 1 auto!important;display:flex!important;align-items:stretch!important;min-width:0!important}
body .zr-pan .zr-ph-f{flex:1 1 0!important;min-width:0!important;display:flex!important;flex-direction:column!important;
 align-items:center!important;justify-content:center!important;gap:.9mm!important;padding:3mm 1.4mm!important;
 border-right:.5pt solid var(--line)!important}
body .zr-pan .zr-ph-f:last-child{border-right:0!important}
body .zr-pan .zr-ph-f>i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .zr-pan .zr-ph-f b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
 line-height:1.25!important;color:var(--ink)!important;text-align:center!important;overflow-wrap:anywhere!important}
body .zr-pan .zr-ph-f.good b{color:var(--jade-deep)!important}
body .zr-pan .zr-ph-f.bad b{color:var(--cinnabar)!important}
body .zr-pan .zr-ph-f .zr-ph-score{font-family:var(--num)!important;font-size:13pt!important;color:var(--fox-deep)!important}
body .zr-pan .zr-ph-f small{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;
 color:var(--muted)!important;line-height:1.2!important}
body .zr-pan .zr-clock{display:grid!important;grid-template-columns:repeat(12,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;margin:0!important;border-bottom:.5pt solid var(--line)!important}
body .zr-pan .zr-ck{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;
 gap:.5mm!important;min-width:0!important;padding:3.2mm .5mm 2.4mm!important;background:#fff!important;
 border:0!important;box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .zr-pan .zr-ck-no{position:absolute!important;top:1.1mm!important;left:1.2mm!important;font-family:var(--num)!important;
 font-size:5.2pt!important;font-weight:700!important;color:var(--faint)!important;line-height:1!important}
body .zr-pan .zr-ck>b{font-family:var(--serif)!important;font-size:14.6pt!important;font-weight:800!important;
 line-height:1.15!important;color:var(--ink)!important;margin-top:.8mm!important}
body .zr-pan .zr-ck-gz{font-style:normal!important;font-family:var(--serif)!important;font-size:7pt!important;
 font-weight:700!important;color:var(--muted)!important;line-height:1.3!important}
body .zr-pan .zr-ck-t{font-family:var(--num)!important;font-size:5.8pt!important;color:var(--faint)!important;
 line-height:1.35!important;white-space:nowrap!important;letter-spacing:-.02em!important}
body .zr-pan .zr-ck-st{display:inline-grid!important;place-items:center!important;margin-top:.9mm!important;
 width:5mm!important;height:5mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:800!important;line-height:1!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .zr-pan .zr-ck-bad{background:#FDF8F7!important;box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important}
body .zr-pan .zr-ck-bad>b{color:var(--cinnabar)!important}
body .zr-pan .zr-ck-bad .zr-ck-st{background:var(--cinnabar)!important;border-color:var(--cinnabar)!important;color:#fff!important}
body .zr-pan .zr-ck-good{background:#F5FAF7!important;box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .zr-pan .zr-ck-good>b{color:var(--jade-deep)!important}
body .zr-pan .zr-ck-good .zr-ck-st{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important;color:#fff!important}
body .zr-pan .pan-foot.zr-pfoot{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;padding:0!important;margin:0!important;border:0!important;background:#fff!important}
body .zr-pan .zr-pfoot .zr-pf{padding:2.6mm 4.4mm 2.8mm!important;border-right:.5pt solid var(--line)!important;min-width:0!important}
body .zr-pan .zr-pfoot .zr-pf:last-child{border-right:0!important}
body .zr-pan .zr-pfoot .zr-pf>i{display:flex!important;align-items:center!important;gap:1.4mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;
 letter-spacing:.14em!important;color:var(--fox-deep)!important;margin-bottom:1.2mm!important;line-height:1.4!important}
body .zr-pan .zr-pfoot .zr-pf>i::before{content:""!important;width:1.5mm!important;height:1.5mm!important;
 background:var(--fox)!important;flex:0 0 auto!important}
body .zr-pan .zr-pfoot .zr-pf p{margin:0!important;font-family:var(--serif)!important;font-size:7.9pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-pan .zr-ph-scoreline{display:inline-flex!important;align-items:baseline!important;gap:.3mm!important}

/* —— 1.1 盘图读法：三注图例 —— */
body .zr-legend{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;padding:0!important}
body .zr-legend .zr-lg{display:flex!important;flex-direction:column!important;gap:2mm!important;min-width:0!important;
 padding:3.4mm 4mm 3.6mm!important;background:#fff!important;border:0!important;
 box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .zr-legend .zr-lg:nth-of-type(1){box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .zr-legend .zr-lg:nth-of-type(2){box-shadow:inset 0 2.4pt 0 var(--ink)!important}
body .zr-legend .zr-lg:nth-of-type(3){box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important}
body .zr-legend .zr-lg-k{display:flex!important;align-items:center!important;gap:2mm!important;
 font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:800!important;
 letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .zr-legend .zr-lg-k::before{content:attr(data-seal)!important;display:inline-grid!important;place-items:center!important;
 flex:0 0 auto!important;width:5.8mm!important;height:5.8mm!important;border:.8pt solid var(--fox-deep)!important;
 color:var(--fox-deep)!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 letter-spacing:0!important;line-height:1!important;background:#fff!important}
body .zr-legend .zr-lg:nth-of-type(2) .zr-lg-k::before{border-color:var(--ink)!important;color:var(--ink)!important}
body .zr-legend .zr-lg:nth-of-type(3) .zr-lg-k::before{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .zr-legend .zr-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.1pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important}
body .zr-legend .zr-lg-v b{color:var(--ink)!important;font-weight:800!important}

/* —— 1.2 日课全量：四柱牌 + 历法七格 —— */
body .zr-dayu{display:block!important}
body .zr-dayu .zr-pillars{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;border-bottom:.5pt solid var(--line)!important;margin:0!important}
body .zr-dayu .zr-pill{display:flex!important;flex-direction:column!important;align-items:flex-start!important;
 gap:1.4mm!important;padding:3.2mm 4mm 3mm!important;background:#fff!important;border:0!important;
 min-width:0!important;box-shadow:none!important}
body .zr-dayu .zr-pill-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;
 letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .zr-dayu .zr-pill-k::before{content:""!important;width:1.5mm!important;height:1.5mm!important;background:var(--line2)!important}
body .zr-dayu .zr-pill.day{background:#FDF8F4!important;box-shadow:inset 0 2.6pt 0 var(--fox-deep)!important}
body .zr-dayu .zr-pill.day .zr-pill-k{color:var(--fox-deep)!important}
body .zr-dayu .zr-pill.day .zr-pill-k::before{background:var(--fox-deep)!important}
body .zr-dayu .zr-gzpair{display:flex!important;gap:4.4mm!important;align-items:flex-end!important;padding-top:.4mm!important}
body .zr-dayu .zr-gz-c{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.2mm!important}
body .zr-dayu .zr-gz-c em{font-style:normal!important;font-family:var(--num)!important;font-size:5.4pt!important;
 font-weight:700!important;letter-spacing:.16em!important;text-indent:.16em!important;color:var(--faint)!important;line-height:1!important}
body .zr-dayu .zr-gz-c b{font-family:var(--serif)!important;font-size:20pt!important;font-weight:800!important;
 line-height:1.12!important;color:var(--ink)!important}
body .zr-dayu .zr-pill.day .zr-gz-c b{color:var(--fox-deep)!important}
body .zr-dayu .zr-dayu-grid{display:block!important;padding:0!important;margin:0!important}
body .zr-dayu .zr-dy-top{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;border-bottom:.5pt solid var(--line)!important}
body .zr-dayu .zr-fact{display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important;
 padding:2.8mm 4mm!important;background:#fff!important;border:0!important}
body .zr-dayu .zr-fact>i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .zr-dayu .zr-fact b.zr-fv{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;
 line-height:1.55!important;color:var(--ink)!important}
body .zr-dayu .zr-fact em.zr-fn{font-style:normal!important;font-family:var(--sans)!important;font-size:6.8pt!important;
 line-height:1.55!important;color:var(--faint)!important;letter-spacing:.02em!important}
body .zr-dayu .zr-dy-five{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .zr-dayu .zr-dy-five .zr-fact{padding:2.6mm 3mm!important;gap:.7mm!important;
 box-shadow:inset 0 2pt 0 transparent!important}
body .zr-dayu .zr-dy-five .zr-fact b.zr-fv{font-size:8.6pt!important;line-height:1.62!important}
body .zr-dayu .zr-dy-five .zr-fact em.zr-fn{font-size:6.3pt!important;line-height:1.5!important}
body .zr-dayu .zr-dy-five .zr-fact.good{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .zr-dayu .zr-dy-five .zr-fact.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .zr-dayu .zr-dy-five .zr-fact.good b.zr-fv{color:var(--jade-deep)!important}
body .zr-dayu .zr-dy-five .zr-fact.bad b.zr-fv{color:var(--cinnabar)!important}

/* —— 1.4 时空四件：九宫方位谱 + 五件账 —— */
body .zr-four{display:block!important}
body .zr-four .zr-fc-body{display:grid!important;grid-template-columns:74mm minmax(0,1fr)!important;
 align-items:stretch!important;margin:0!important}
body .zr-four .zr-zuo{display:flex!important;flex-direction:column!important;gap:0!important;padding:0!important;
 background:#FCFBF8!important;border-right:.5pt solid var(--line2)!important;min-width:0!important}
body .zr-four .zr-zuo-h{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:2mm!important;padding:2.4mm 3.4mm 1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-four .zr-zuo-h b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
 letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .zr-four .zr-zuo-h span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important}
body .zr-four .zr-compass{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line2)!important;margin:3mm 3.4mm 2.2mm!important;
 border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line2)!important}
body .zr-four .zr-cp-cell{position:relative!important;display:flex!important;flex-direction:column!important;
 align-items:center!important;justify-content:flex-start!important;gap:1mm!important;min-height:17.6mm!important;
 padding:2mm .8mm 1.8mm!important;background:#fff!important}
body .zr-four .zr-cp-cell>i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important;line-height:1.3!important}
body .zr-four .zr-cp-cell.has>i{color:var(--muted)!important}
body .zr-four .zr-cp-toks{display:flex!important;flex-wrap:wrap!important;align-items:center!important;
 justify-content:center!important;gap:.8mm!important;min-height:5.4mm!important}
body .zr-four .zr-dt{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 padding:.15mm 1.2mm!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:800!important;
 line-height:1.5!important;white-space:nowrap!important}
body .zr-four .zr-dt-ji{border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .zr-four .zr-dt-tai{border:.5pt solid var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .zr-four .zr-dt-sha{border:.5pt solid var(--cinnabar)!important;color:#fff!important;background:var(--cinnabar)!important}
body .zr-four .zr-cp-cell.hot{background:#FBF6F4!important;box-shadow:inset 0 0 0 1pt rgba(213,67,47,.35)!important}
body .zr-four .zr-cp-center{background:#FDF8F4!important}
body .zr-four .zr-cp-center>i{font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--fox-deep)!important}
body .zr-four .zr-cp-center b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:800!important;
 letter-spacing:.02em!important;color:var(--fox-deep)!important;line-height:1.3!important}
body .zr-four .zr-cp-center em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important}
body .zr-four .zr-zuo-legend{display:flex!important;flex-wrap:wrap!important;gap:1.4mm 4mm!important;align-items:center!important;
 padding:0 3.4mm 3mm!important;margin-top:auto!important}
body .zr-four .zr-zlg{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .zr-four .zr-zlg i{display:inline-block!important;width:2.4mm!important;height:2.4mm!important;flex:0 0 auto!important}
body .zr-four .zr-zlg i.dt-ji{background:var(--fox-soft)!important;border:.5pt solid var(--fox-deep)!important}
body .zr-four .zr-zlg i.dt-tai{background:var(--ochre-soft)!important;border:.5pt solid var(--ochre)!important}
body .zr-four .zr-zlg i.dt-sha{background:var(--cinnabar)!important}
body .zr-four .zr-fc-list{display:flex!important;flex-direction:column!important;min-width:0!important}
body .zr-four .zr-fc{display:grid!important;grid-template-columns:34mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:center!important;flex:1 1 auto!important;min-width:0!important;padding:2.2mm 3.6mm!important;background:#fff!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;
 box-shadow:inset 0 2pt 0 transparent!important}
body .zr-four .zr-fc:last-child{border-bottom:0!important}
body .zr-four .zr-fc.bad{background:#FDF9F8!important;box-shadow:inset 1.8pt 0 0 var(--cinnabar)!important}
body .zr-four .zr-fc-id{display:flex!important;flex-direction:column!important;gap:.8mm!important;min-width:0!important}
body .zr-four .zr-fc header{padding:0!important;border:0!important;margin:0!important}
body .zr-four .zr-fc header b{display:block!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.5!important}
body .zr-four .zr-fc.bad header b{color:var(--cinnabar)!important}
body .zr-four .zr-fc-lead{font-family:var(--serif)!important;font-size:8.9pt!important;font-weight:800!important;
 line-height:1.55!important;color:var(--ink)!important}
body .zr-four .zr-fc.bad .zr-fc-lead{color:var(--cinnabar)!important}
body .zr-four .zr-fc-meta{display:flex!important;flex-direction:column!important;gap:0!important;min-width:0!important}
body .zr-four .zr-fc-row{display:grid!important;grid-template-columns:10.6mm minmax(0,1fr)!important;gap:1.4mm!important;
 align-items:baseline!important;padding:0 0 .5mm!important;border:0!important;
 font-family:var(--serif)!important;font-size:7.3pt!important;font-weight:600!important;line-height:1.62!important;color:var(--ink2)!important}
body .zr-four .zr-fc-row:last-child{padding-bottom:0!important}
body .zr-four .zr-fc-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .zr-four .zr-fc-row span{overflow-wrap:anywhere!important}
body .zr-four .zr-fc-row span b{color:var(--cinnabar)!important}

/* —— 1.5 口径校准：双轨对校谱 —— */
body .zr-cal{display:flex!important;flex-direction:column!important;gap:0!important}
body .zr-cal .zr-cal-card{display:grid!important;grid-template-columns:9mm 30mm minmax(0,1fr) minmax(0,1fr)!important;
 column-gap:4mm!important;row-gap:1.6mm!important;align-items:start!important;position:relative!important;
 padding:3.4mm 4.2mm 3.2mm!important;background:#fff!important;border:0!important;border-top:0!important;
 border-bottom:.5pt solid var(--line)!important}
body .zr-cal .zr-cal-card:last-child{border-bottom:0!important}
body .zr-cal .zr-cal-card.same{background:#FCFBF8!important}
body .zr-cal .zr-cal-no{font-family:var(--num)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.6!important;letter-spacing:.01em!important}
body .zr-cal .zr-cal-name{display:flex!important;flex-direction:column!important;align-items:flex-start!important;
 gap:1.2mm!important;min-width:0!important;padding:0!important;border:0!important;margin:0!important}
body .zr-cal .zr-cal-name b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:800!important;
 letter-spacing:.04em!important;line-height:1.4!important;color:var(--ink)!important}
body .zr-cal .zr-cal-tag{display:inline-flex!important;align-items:center!important;padding:.15mm 1.5mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:800!important;
 letter-spacing:.08em!important;line-height:1.6!important;white-space:nowrap!important}
body .zr-cal .zr-cal-card.diff .zr-cal-tag{border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .zr-cal .zr-cal-card.same .zr-cal-tag{border:.5pt solid var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .zr-cal .zr-cal-side{padding:0 0 0 2.6mm!important;background:transparent!important;border:0!important;
 border-left:1.6pt solid var(--line2)!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important;min-width:0!important}
body .zr-cal .zr-cal-side.zr-cal-b{border-left-color:var(--fox-deep)!important}
body .zr-cal .zr-cal-side>i{display:flex!important;align-items:center!important;gap:1.2mm!important;margin:0 0 .9mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
 letter-spacing:.1em!important;color:var(--faint)!important;line-height:1.4!important}
body .zr-cal .zr-cal-side>i::before{content:""!important;flex:0 0 auto!important;width:1.3mm!important;height:1.3mm!important;background:var(--line2)!important}
body .zr-cal .zr-cal-side.zr-cal-b>i::before{background:var(--fox-deep)!important}
body .zr-cal .zr-cal-v{display:block!important;font-family:var(--serif)!important;font-size:8.3pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-cal .zr-cal-v b{color:var(--ink)!important;font-weight:800!important}
body .zr-cal .zr-cal-d{grid-column:2/-1!important;display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;
 gap:2mm!important;align-items:baseline!important;margin:0!important;padding:1.8mm 0 0!important;
 border:0!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.7pt!important;font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .zr-cal .zr-cal-d>i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .zr-cal .zr-cal-d b{color:var(--ink)!important}

/* —— 1.5 本报告的处置：处置轴 —— */
body .zr-rules{position:relative!important;display:block!important}
body .zr-rules .zr-rule{position:relative!important;display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;
 gap:3.4mm!important;align-items:start!important;padding:3.2mm 4.4mm!important;background:#fff!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important}
body .zr-rules .zr-rule:last-child{border-bottom:0!important}
body .zr-rules .zr-rule::before{content:""!important;position:absolute!important;left:7.9mm!important;top:0!important;
 bottom:0!important;width:.5pt!important;background:var(--line2)!important;z-index:0!important}
body .zr-rules .zr-rule:first-of-type::before{top:7mm!important}
body .zr-rules .zr-rule:last-of-type::before{bottom:calc(100% - 7mm)!important}
body .zr-rules .zr-rule-no{position:relative!important;z-index:1!important;display:grid!important;place-items:center!important;
 width:7.6mm!important;height:7.6mm!important;background:#fff!important;border:1pt solid var(--fox-deep)!important;
 color:var(--fox-deep)!important;font-family:var(--num)!important;font-size:8.2pt!important;font-weight:700!important;
 letter-spacing:0!important;line-height:1!important;margin-top:.6mm!important}
body .zr-rules .zr-rule-b{min-width:0!important}
body .zr-rules .zr-rule-b b{display:block!important;margin:0 0 .8mm!important;font-family:var(--serif)!important;
 font-size:10.4pt!important;font-weight:800!important;line-height:1.55!important;letter-spacing:.02em!important;color:var(--ink)!important}
body .zr-rules .zr-rule-v{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.84!important;color:var(--ink2)!important}
body .zr-rules .zr-rule-v b{display:inline!important;margin:0!important;font-size:inherit!important;font-weight:800!important;color:var(--ink)!important}

/* —— 1.8 综合评分构成：评分瀑布账 —— */
body .zr-score{display:flex!important;flex-direction:column!important;padding:0!important}
body .zr-score .zr-sc-head{display:grid!important;grid-template-columns:auto minmax(0,1fr) auto!important;gap:5mm!important;
 align-items:center!important;padding:3.6mm 4.4mm 3.2mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important}
body .zr-score .zr-sc-total{display:flex!important;align-items:baseline!important;gap:1.2mm!important}
body .zr-score .zr-sc-total i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.14em!important;color:var(--fox-deep)!important;margin-right:1.6mm!important}
body .zr-score .zr-sc-total b{font-family:var(--num)!important;font-size:24pt!important;font-weight:700!important;
 line-height:1!important;color:var(--fox-deep)!important;letter-spacing:-.02em!important}
body .zr-score .zr-sc-total em{font-style:normal!important;font-family:var(--num)!important;font-size:8.4pt!important;
 font-weight:700!important;color:var(--muted)!important}
body .zr-score .zr-sc-mid{display:flex!important;flex-direction:column!important;gap:1.2mm!important;min-width:0!important}
body .zr-score .zr-sc-gauge{position:relative!important;height:2.6mm!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;margin-top:2mm!important}
body .zr-score .zr-sc-gauge::before{content:""!important;position:absolute!important;inset:0!important;
 background:repeating-linear-gradient(90deg,transparent 0,transparent calc(25% - .5pt),var(--line2) calc(25% - .5pt),var(--line2) 25%)!important;opacity:.6!important}
body .zr-score .zr-sc-gauge i{position:absolute!important;top:-1.4mm!important;bottom:-1.4mm!important;
 left:var(--v,0%)!important;width:1.6mm!important;margin-left:-.8mm!important;background:var(--fox-deep)!important}
body .zr-score .zr-sc-ticks{display:flex!important;justify-content:space-between!important;
 font-family:var(--num)!important;font-size:5.6pt!important;color:var(--faint)!important;line-height:1!important}
body .zr-score .zr-sc-stats{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 padding-left:4mm!important;border-left:.5pt solid var(--line2)!important}
body .zr-score .zr-sc-stats span{display:flex!important;align-items:baseline!important;gap:1.6mm!important;white-space:nowrap!important}
body .zr-score .zr-sc-stats i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .zr-score .zr-sc-stats b{font-family:var(--num)!important;font-size:8.8pt!important;font-weight:700!important;line-height:1!important}
body .zr-score .zr-sc-stats b.up{color:var(--jade-deep)!important}
body .zr-score .zr-sc-stats b.down{color:var(--cinnabar)!important}
body .zr-score .zr-srow{display:grid!important;grid-template-columns:9mm minmax(0,1fr) 15mm 42mm 16mm!important;
 column-gap:3mm!important;align-items:center!important;padding:2.4mm 4.4mm!important;background:#fff!important;
 border:0!important;border-bottom:.5pt dotted var(--line2)!important}
body .zr-score .zr-srow>.zr-sc-no{grid-column:1!important;grid-row:1!important}
body .zr-score .zr-srow>.zr-sc-lab{grid-column:2!important;grid-row:1!important}
body .zr-score .zr-srow>.zr-delta{grid-column:3!important;grid-row:1!important}
body .zr-score .zr-srow>.zr-wf{grid-column:4!important;grid-row:1!important}
body .zr-score .zr-srow>.zr-sn{grid-column:5!important;grid-row:1!important;display:flex!important;
 flex-direction:column!important;align-items:flex-end!important;justify-content:center!important;
 text-align:right!important;gap:.2mm!important}
body .zr-score .zr-srow:last-child{border-bottom:0!important;background:#FCFBF8!important;border-top:1pt solid var(--ink)!important}
body .zr-score .zr-sc-no{font-family:var(--num)!important;font-size:7.6pt!important;font-weight:700!important;
 color:var(--faint)!important;line-height:1.5!important}
body .zr-score .zr-sc-lab{min-width:0!important}
body .zr-score .zr-sc-lab b{display:block!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:800!important;line-height:1.5!important;color:var(--ink)!important}
body .zr-score .zr-sw{display:block!important;margin:.4mm 0 0!important;font-family:var(--serif)!important;
 font-size:7.2pt!important;font-weight:600!important;line-height:1.6!important;color:var(--muted)!important}
body .zr-score .zr-sw i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .zr-score .zr-delta{font-style:normal!important;font-family:var(--num)!important;font-size:9.2pt!important;
 font-weight:700!important;text-align:right!important;line-height:1.5!important}
body .zr-score .zr-srow.up .zr-delta{color:var(--jade-deep)!important}
body .zr-score .zr-srow.down .zr-delta{color:var(--cinnabar)!important}
body .zr-score .zr-srow.flat .zr-delta{color:var(--muted)!important}
body .zr-score .zr-srow.total .zr-delta{color:var(--muted)!important;font-size:7pt!important;
 font-family:var(--sans)!important;letter-spacing:.08em!important}
body .zr-score .zr-wf{position:relative!important;height:6.4mm!important;margin:0!important;background:#fff!important;
 border:.5pt solid var(--line)!important;
 background-image:repeating-linear-gradient(90deg,transparent 0,transparent calc(25% - .5pt),rgba(201,206,200,.6) calc(25% - .5pt),rgba(201,206,200,.6) 25%)!important}
body .zr-score .zr-wf-bar{position:absolute!important;top:1.4mm!important;height:3.6mm!important;
 left:var(--a,0%)!important;width:calc(var(--b,0%) - var(--a,0%))!important;min-width:0!important;display:block!important}
body .zr-score .zr-srow.up .zr-wf-bar{background:var(--jade)!important}
body .zr-score .zr-srow.down .zr-wf-bar{background:var(--cinnabar)!important}
body .zr-score .zr-srow.flat .zr-wf-bar{background:var(--line2)!important}
body .zr-score .zr-srow.total .zr-wf-bar{background:var(--fox)!important}
body .zr-score .zr-wf-dot{position:absolute!important;top:.6mm!important;left:var(--b,0%)!important;
 width:.6mm!important;height:5.2mm!important;margin-left:-.3mm!important;background:var(--ink)!important;
 opacity:.65!important;display:block!important}
body .zr-score .zr-srow.total .zr-wf-dot{background:var(--fox-deep)!important;opacity:1!important}
body .zr-score .zr-sn{display:flex!important;flex-direction:column!important;align-items:flex-end!important;
 gap:.2mm!important;text-align:right!important}
body .zr-score .zr-sn b{font-family:var(--num)!important;font-size:14.6pt!important;font-weight:700!important;
 line-height:1.15!important;color:var(--ink)!important}
body .zr-score .zr-sn em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important}
body .zr-score .zr-srow.total .zr-sn b{color:var(--fox-deep)!important;font-size:16pt!important}

/* —— 4.3 七级评级：品第阶梯 —— */
body .zr-grade{display:flex!important;flex-direction:column!important}
body .zr-grade .zr-tiers{counter-reset:zrtier!important;position:relative!important;display:flex!important;
 flex-direction:column!important}
body .zr-grade .zr-tiers::before{content:""!important;position:absolute!important;left:7.6mm!important;top:5mm!important;
 bottom:5mm!important;width:.5pt!important;background:var(--line2)!important;z-index:0!important}
body .zr-grade .zr-tier{position:relative!important;display:grid!important;
 grid-template-columns:38mm minmax(0,1fr)!important;column-gap:4mm!important;row-gap:.8mm!important;
 align-items:start!important;padding:3.4mm 4mm 3.4mm 17mm!important;background:#fff!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;border-left:0!important;margin:0!important;
 counter-increment:zrtier!important}
body .zr-grade .zr-tier:last-child{border-bottom:0!important}
body .zr-grade .zr-tier::before{content:counter(zrtier,decimal-leading-zero)!important;position:absolute!important;
 left:4mm!important;top:3.4mm!important;width:7.2mm!important;height:7.2mm!important;
 display:grid!important;place-items:center!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 color:var(--faint)!important;font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;
 z-index:2!important;line-height:1!important}
body .zr-grade .zr-tier-h{grid-column:1!important;display:flex!important;flex-direction:column!important;gap:1mm!important}
body .zr-grade .zr-tier-h b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:800!important;
 letter-spacing:.02em!important;line-height:1.4!important;color:var(--ink)!important}
body .zr-grade .zr-tier-crit{grid-column:2!important;margin:0!important;font-family:var(--serif)!important;
 font-size:8.8pt!important;font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}
body .zr-grade .zr-tier-crit b{color:var(--ink)!important;font-weight:800!important}
body .zr-grade .zr-tier-note{grid-column:2!important;display:block!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}
body .zr-grade .zr-tier-now{align-self:flex-start!important;display:inline-grid!important;place-items:center!important;
 padding:.3mm 1.8mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.12em!important;line-height:1.6!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important}
body .zr-grade .zr-tier.cur{border-left:2.4pt solid var(--ochre)!important;background:#FCFAF5!important}
body .zr-grade .zr-tier.cur::before{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .zr-grade .zr-tier.cur .zr-tier-now{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .zr-grade .zr-tier.now{border-left:2.4pt solid var(--fox-deep)!important;background:#FDF8F4!important}
body .zr-grade .zr-tier.now::before{background:var(--fox-deep)!important;border-color:var(--fox-deep)!important;color:#fff!important}
body .zr-grade .zr-tier.now .zr-tier-h b{color:var(--fox-deep)!important}
body .zr-grade .zr-tier.now .zr-tier-crit{color:var(--ink)!important;font-weight:800!important}
body .zr-grade .zr-tier.now .zr-tier-note{color:var(--fox-deep)!important}
body .zr-grade .zr-tier.now .zr-tier-now{border-color:var(--fox-deep)!important;background:var(--fox-deep)!important;color:#fff!important}

/* —— 4.3 层次精讲：五层净分账 + 边界辨证 —— */
body .zr-rubric{display:flex!important;flex-direction:column!important}
body .zr-rubric .zr-rub-list{display:flex!important;flex-direction:column!important;padding:0!important}
body .zr-rubric .zr-rub-h{display:flex!important;align-items:center!important;gap:2.4mm!important;
 padding:2.2mm 4.4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;
 letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .zr-rubric .zr-rub-h::before{content:""!important;width:1.5mm!important;height:1.5mm!important;background:var(--fox)!important}
body .zr-rubric .zr-rub{display:grid!important;grid-template-columns:9mm 23mm minmax(0,1fr) 17mm!important;
 column-gap:3.4mm!important;align-items:start!important;padding:3mm 4.4mm!important;background:#fff!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;min-width:0!important}
body .zr-rubric .zr-rub-no{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;
 color:var(--faint)!important;line-height:1.75!important;letter-spacing:.02em!important}
body .zr-rubric .zr-rub-k{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
 color:var(--ink)!important;line-height:1.66!important}
body .zr-rubric .zr-rub-v{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;
 line-height:1.82!important;color:var(--ink2)!important}
body .zr-rubric .zr-rub-v b{color:var(--ink)!important;font-weight:800!important}
body .zr-rubric .zr-rub-net{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:flex-start!important;gap:.2mm!important;padding-top:.2mm!important}
body .zr-rubric .zr-rub-net b{font-family:var(--num)!important;font-size:14pt!important;font-weight:700!important;line-height:1.15!important}
body .zr-rubric .zr-rub-net em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important;line-height:1.4!important}
body .zr-rubric .zr-rub-net.plus b{color:var(--jade-deep)!important}
body .zr-rubric .zr-rub-net.minus b{color:var(--cinnabar)!important}
body .zr-rubric .zr-rub-net.zero b{color:var(--muted)!important}
body .zr-rubric .zr-rub-scale{display:flex!important;gap:.5mm!important;margin-top:.8mm!important}
body .zr-rubric .zr-rub-scale i{display:block!important;width:1.9mm!important;height:1mm!important;background:var(--line)!important}
body .zr-rubric .zr-rub-scale i.on{background:var(--ink)!important}
body .zr-rubric .zr-rub-net.plus .zr-rub-scale i.on{background:var(--jade-deep)!important}
body .zr-rubric .zr-rub-net.minus .zr-rub-scale i.on{background:var(--cinnabar)!important}
body .zr-rubric .zr-rub-net.zero .zr-rub-scale i.on{background:var(--muted)!important}
body .zr-rubric .zr-rub.total{background:#FDF8F4!important;border-top:.5pt solid var(--line2)!important;
 align-items:center!important}
body .zr-rubric .zr-rub.total .zr-rub-no{color:var(--fox-deep)!important;font-family:var(--serif)!important;font-size:9.4pt!important}
body .zr-rubric .zr-rub.total .zr-rub-k,body .zr-rubric .zr-rub.total .zr-rub-v b{color:var(--fox-deep)!important}
body .zr-rubric .zr-rub.total .zr-rub-net b{color:var(--fox-deep)!important;font-size:16pt!important}
body .zr-rubric .zr-rub-asides{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;border-top:.5pt solid var(--line2)!important}
body .zr-rubric .zr-rub.aside{display:flex!important;flex-direction:column!important;gap:1.4mm!important;
 padding:3mm 4mm 3.2mm!important;background:#FCFBF8!important;border:0!important;min-width:0!important}
body .zr-rubric .zr-rub.aside .zr-rub-k{display:flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:800!important;color:var(--cinnabar)!important}
body .zr-rubric .zr-rub.aside .zr-rub-k::before{content:"辨"!important;display:inline-grid!important;place-items:center!important;
 width:5.2mm!important;height:5.2mm!important;background:var(--cinnabar)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;letter-spacing:0!important;line-height:1!important}
body .zr-rubric .zr-rub.aside .zr-rub-v{font-size:8.4pt!important}
body .zr-rubric .zr-rub.aside .zr-rub-v b{color:var(--cinnabar)!important}

/* —— 5.1 日课四柱：四柱牌 —— */
body .zr-pillars4{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;padding:0!important;margin:3mm 0 5.6mm!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .zr-pillars4>.zr-cap{grid-column:1/-1!important}
body .zr-pillars4 .zr-p4{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3.2mm 3.6mm 3.4mm!important;background:#fff!important;border:0!important;
 box-shadow:inset 0 2.6pt 0 var(--line2)!important;position:relative!important}
body .zr-pillars4 .zr-p4.day{background:#FDF8F4!important;box-shadow:inset 0 2.6pt 0 var(--fox-deep)!important}
body .zr-pillars4 .zr-p4 header{display:flex!important;align-items:center!important;justify-content:space-between!important;
 gap:2mm!important;padding:0 0 1.6mm!important;margin:0 0 .6mm!important;border-bottom:.5pt solid var(--line)!important}
body .zr-pillars4 .zr-p4-role{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:800!important;letter-spacing:.14em!important;
 color:var(--muted)!important;line-height:1.4!important}
body .zr-pillars4 .zr-p4-role i{display:inline-block!important;width:1.6mm!important;height:1.6mm!important;background:var(--line2)!important}
body .zr-pillars4 .zr-p4.day .zr-p4-role{color:var(--fox-deep)!important}
body .zr-pillars4 .zr-p4.day .zr-p4-role i{background:var(--fox-deep)!important}
body .zr-pillars4 .zr-p4-idx{font-style:normal!important;font-family:var(--num)!important;font-size:6.4pt!important;
 font-weight:700!important;color:var(--faint)!important;letter-spacing:.04em!important}
body .zr-pillars4 .zr-p4.day .zr-p4-idx{display:none!important}
body .zr-pillars4 .zr-p4.day header::after{content:"本日"!important;display:inline-grid!important;place-items:center!important;
 padding:.25mm 1.4mm!important;background:var(--fox-deep)!important;color:#fff!important;
 font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.1em!important;line-height:1.55!important}
body .zr-pillars4 .zr-p4-gz{display:flex!important;align-items:flex-end!important;gap:5mm!important;
 padding:2.2mm 0 2mm!important;margin:0!important;font-size:inherit!important;line-height:1!important}
body .zr-pillars4 .zr-gz-c{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.4mm!important}
body .zr-pillars4 .zr-gz-c em{font-style:normal!important;font-family:var(--num)!important;font-size:5.4pt!important;
 font-weight:700!important;letter-spacing:.16em!important;text-indent:.16em!important;color:var(--faint)!important;line-height:1!important}
body .zr-pillars4 .zr-gz-c b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:800!important;
 line-height:1.12!important;color:var(--ink)!important}
body .zr-pillars4 .zr-p4.day .zr-gz-c b{color:var(--fox-deep)!important}
body .zr-pillars4 .zr-p4-rd{padding:2mm 0 0!important;margin:0!important;border:0!important;
 border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .zr-pillars4 .zr-p4-rd>i,body .zr-pillars4 .zr-p4-ji>i{display:flex!important;align-items:center!important;
 gap:1.4mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-bottom:.8mm!important;line-height:1.4!important}
body .zr-pillars4 .zr-p4-rd>i::before,body .zr-pillars4 .zr-p4-ji>i::before{content:""!important;
 width:1.2mm!important;height:1.2mm!important;background:var(--line2)!important}
body .zr-pillars4 .zr-p4-ji{margin:0!important;padding:1.8mm 0 0!important;border:0!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--muted)!important}
body .zr-pillars4 .zr-p4.day .zr-p4-ji{color:var(--ink2)!important}
body .zr-pillars4 .zr-p4-ji b{color:var(--cinnabar)!important;font-weight:800!important}
body .zr-pillars4 .zr-p4-txt{display:block!important;margin:0!important;font:inherit!important;
 color:inherit!important;line-height:inherit!important}

/* —— 5.2 神煞逐条来源：神煞签谱（v5.1 重设计） —— */
body .zr-sources{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
/* 勘验总览 */
body .zr-sources .zrs-ov{display:grid!important;grid-template-columns:31mm minmax(0,1fr) 42mm!important;
 align-items:center!important;gap:4mm!important;padding:2.6mm 4.2mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important}
body .zr-sources .zrs-ov-l{display:flex!important;flex-direction:column!important;gap:.4mm!important;min-width:0!important}
body .zr-sources .zrs-ov-l b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .zr-sources .zrs-ov-l em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important;line-height:1.4!important}
body .zr-sources .zrs-ov-c{display:flex!important;align-items:baseline!important;gap:0!important;min-width:0!important}
body .zr-sources .zrs-ov-c>span{display:inline-flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:0 3.4mm!important;border-left:.5pt solid var(--line2)!important;white-space:nowrap!important}
body .zr-sources .zrs-ov-c>span:first-child{border-left:0!important;padding-left:0!important}
body .zr-sources .zrs-ov-c b{font-family:var(--num)!important;font-size:14pt!important;font-weight:700!important;
 line-height:1!important;letter-spacing:.01em!important}
body .zr-sources .zrs-ov-c i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.12em!important;color:var(--muted)!important}
body .zr-sources .zrs-ov-c .zrs-t-good b{color:var(--jade-deep)!important}
body .zr-sources .zrs-ov-c .zrs-t-warn b{color:var(--fox-deep)!important}
body .zr-sources .zrs-ov-c .zrs-t-xiong b{color:var(--ochre)!important}
body .zr-sources .zrs-ov-c .zrs-t-bad b{color:var(--cinnabar)!important}
body .zr-sources .zrs-ov-c .zrs-t-plain b{color:var(--muted)!important}
body .zr-sources .zrs-ov-bar{display:flex!important;gap:1px!important;height:2.4mm!important;min-width:0!important;
 background:#fff!important;border:.5pt solid var(--line2)!important;padding:0!important}
body .zr-sources .zrs-ov-bar i{display:block!important;height:100%!important;padding:0!important;border:0!important}
body .zr-sources .zrs-ov-bar .zrs-t-good{background:var(--jade)!important}
body .zr-sources .zrs-ov-bar .zrs-t-warn{background:var(--fox)!important}
body .zr-sources .zrs-ov-bar .zrs-t-xiong{background:var(--ochre)!important}
body .zr-sources .zrs-ov-bar .zrs-t-bad{background:var(--cinnabar)!important}
body .zr-sources .zrs-ov-bar .zrs-t-plain{background:var(--line2)!important}
/* 吉神 / 凶煞 两谱 */
body .zr-sources .zrs-plate{display:block!important;margin:0!important;padding:0!important;border:0!important;
 border-bottom:1pt solid var(--ink)!important}
body .zr-sources .zrs-plate:last-child{border-bottom:0!important}
body .zr-sources .zr-src-gh.zrs-ph{display:flex!important;align-items:center!important;gap:2.6mm!important;
 padding:2.8mm 4.2mm 2.4mm!important;background:#FCFBF8!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important}
body .zr-sources .zrs-ph.xiong{background:#FDF9F8!important}
body .zr-sources .zrs-gseal{display:inline-grid!important;place-items:center!important;flex:0 0 auto!important;
 width:8mm!important;height:8mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:11pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;
 background:var(--jade-deep)!important}
body .zr-sources .zrs-ph.xiong .zrs-gseal{background:var(--cinnabar)!important}
body .zr-sources .zr-src-gh.zrs-ph b{display:block!important;font-family:var(--serif)!important;font-size:12.8pt!important;
 font-weight:800!important;letter-spacing:.16em!important;color:var(--ink)!important;line-height:1.35!important}
body .zr-sources .zr-src-gh.zrs-ph em{margin-left:.2mm!important;font-style:normal!important;font-family:var(--num)!important;
 font-size:8.4pt!important;font-weight:700!important;color:var(--jade-deep)!important;letter-spacing:.04em!important}
body .zr-sources .zr-src-gh.xiong.zrs-ph em{color:var(--cinnabar)!important}
body .zr-sources .zr-src-gh.zrs-ph span{margin-left:auto!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important;text-align:right!important}
/* 三列签牌阵 */
body .zr-sources .zr-src-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;background:#fff!important;padding:0!important;margin:0!important;border:0!important}
body .zr-sources .zr-src-grid>.zr-src{position:relative!important;display:grid!important;
 grid-template-columns:15mm minmax(0,1fr)!important;min-width:0!important;min-height:35mm!important;
 padding:0!important;background:#fff!important;border:0!important;border-right:.5pt solid var(--line)!important;
 border-bottom:.5pt solid var(--line)!important;box-shadow:none!important;overflow:hidden!important}
body .zr-sources .zr-src-grid>.zr-src::before{content:""!important;position:absolute!important;left:0!important;
 top:0!important;bottom:0!important;width:1.2mm!important;background:var(--st) !important;
 z-index:3!important;pointer-events:none!important}
body .zr-sources .zr-src-grid>.zr-src:nth-child(3n){border-right:0!important}
body .zr-sources .zr-src-grid>.zr-src.good{--st:var(--jade-deep)!important}
body .zr-sources .zr-src-grid>.zr-src.warn{--st:var(--fox-deep)!important}
body .zr-sources .zr-src-grid>.zr-src.xiong{--st:var(--ochre)!important}
body .zr-sources .zr-src-grid>.zr-src.bad{--st:var(--cinnabar)!important;background:#FDF9F8!important}
body .zr-sources .zr-src-grid>.zr-src.good::before{display:none!important}
body .zr-sources .zr-src-grid>.zr-src.bad::before{width:1.8mm!important}
body .zr-sources .zr-src-no{position:absolute!important;top:2mm!important;right:2.4mm!important;z-index:2!important;
 font-family:var(--num)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.04em!important;
 color:var(--faint)!important;line-height:1!important}
body .zr-sources .zr-src-h{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:2.2mm!important;min-width:0!important;padding:3.4mm 0 3mm!important;
 margin:0!important;border:0!important;border-right:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .zr-sources .zr-src.bad .zr-src-h{background:#FBF4F2!important}
body .zr-sources .zr-src-h b{display:block!important;writing-mode:vertical-rl!important;text-orientation:mixed!important;
 white-space:nowrap!important;font-family:var(--serif)!important;font-size:11.8pt!important;font-weight:800!important;
 line-height:1.2!important;letter-spacing:.08em!important;color:var(--ink)!important}
body .zr-sources .zr-src.bad .zr-src-h b{color:var(--cinnabar)!important}
body .zr-sources .zr-src-h .zr-src-tag{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 padding:.15mm 1.7mm!important;margin:0!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:800!important;letter-spacing:.1em!important;line-height:1.65!important;
 white-space:nowrap!important;border:.5pt solid var(--st,var(--jade-deep))!important;
 color:var(--st,var(--jade-deep))!important;background:#fff!important}
body .zr-sources .zr-src.bad .zr-src-h .zr-src-tag{background:var(--cinnabar)!important;color:#fff!important;
 border-color:var(--cinnabar)!important}
body .zr-sources .zr-src-meta{display:flex!important;flex-direction:column!important;justify-content:flex-start!important;
 gap:1.6mm!important;min-width:0!important;padding:3.6mm 3.4mm 2.8mm 3.6mm!important;background:transparent!important}
body .zr-sources .zr-src-f{display:flex!important;flex-direction:column!important;gap:.3mm!important;min-width:0!important;
 padding:0!important;border:0!important;font-family:var(--serif)!important;font-size:7.6pt!important;
 font-weight:600!important;line-height:1.62!important;color:var(--ink2)!important;background:transparent!important}
body .zr-sources .zr-src-f i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.5pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important;line-height:1.35!important}
body .zr-sources .zr-src-f span{display:block!important;min-width:0!important;overflow-wrap:anywhere!important}
body .zr-sources .zr-src-f b{font-weight:800!important;color:var(--ink)!important}
body .zr-sources .zr-src.bad .zr-src-f b{color:var(--cinnabar)!important}
body .zr-sources .zr-src-f.zrs-f-act{font-size:9.2pt!important;font-weight:800!important;line-height:1.5!important;
 color:var(--ink)!important}
body .zr-sources .zr-src-f.zrs-f-verdict{padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important}
body .zr-sources .zr-src.warn .zr-src-f.zrs-f-verdict span{color:var(--fox-deep)!important}
body .zr-sources .zr-src.xiong .zr-src-f.zrs-f-verdict span{color:var(--ochre)!important}
body .zr-sources .zr-src.bad .zr-src-f.zrs-f-verdict span{color:var(--cinnabar)!important}
body .zr-sources .zr-src-f.zrs-f-src{font-size:6.7pt!important;line-height:1.55!important;color:var(--faint)!important}
body .zr-sources .zr-src-f.zrs-f-src i{display:inline!important;margin-right:1.4mm!important;font-size:5.4pt!important}
body .zr-sources .zr-src-f.zrs-f-src span{display:inline!important;color:var(--muted)!important}

/* —— 6.x 分歧并列：留说笺 —— */
body .zr-diverge{display:block!important}
body .zr-diverge .zr-dv-grid{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(72mm,1fr))!important;
 gap:1px!important;background:var(--line)!important;padding:0!important;margin:0!important}
body .zr-diverge .zr-dv{position:relative!important;display:flex!important;flex-direction:column!important;
 min-width:0!important;padding:4.2mm 4.6mm 3.8mm!important;background:#fff!important;border:0!important;overflow:hidden!important}
body .zr-diverge .zr-dv::before{content:""!important;position:absolute!important;left:0!important;top:0!important;
 width:100%!important;height:2.4pt!important;background:var(--fox-deep)!important}
body .zr-diverge .zr-dv:nth-child(even)::before{background:var(--ink)!important}
body .zr-diverge .zr-dv::after{content:"留"!important;position:absolute!important;right:3.4mm!important;bottom:-1mm!important;
 font-family:var(--serif)!important;font-size:30pt!important;font-weight:900!important;line-height:1!important;
 color:rgba(28,25,22,.05)!important;pointer-events:none!important}
body .zr-diverge .zr-dv>*{position:relative!important;z-index:1!important}
body .zr-diverge .zr-dv-h{display:flex!important;align-items:flex-start!important;justify-content:flex-start!important;
 gap:2.8mm!important;margin:0 0 2mm!important;padding:0 0 1.8mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important}
body .zr-diverge .zr-dv-h b{flex:1 1 auto!important;font-family:var(--serif)!important;font-size:11pt!important;
 font-weight:800!important;line-height:1.5!important;letter-spacing:.02em!important;color:var(--ink)!important}
body .zr-diverge .zr-dv-tag{order:-1!important;flex:0 0 auto!important;margin:0!important;display:inline-grid!important;
 place-items:center!important;min-width:7.4mm!important;height:7.4mm!important;padding:.3mm 1.2mm!important;
 border:1pt solid var(--fox-deep)!important;background:#fff!important;color:var(--fox-deep)!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:800!important;
 letter-spacing:.02em!important;line-height:1.2!important;transform:rotate(-1.6deg)!important}
body .zr-diverge .zr-dv-v{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.9!important;color:var(--ink2)!important}
body .zr-diverge .zr-dv-v b{color:var(--ink)!important;font-weight:800!important}

/* —— 8.3 应期：应期三笺 —— */
body .zr-timing{display:flex!important;flex-direction:column!important}
body .zr-timing .zr-tm{display:grid!important;grid-template-columns:30mm minmax(0,1fr)!important;gap:0!important;
 align-items:stretch!important;padding:0!important;background:#fff!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important}
body .zr-timing .zr-tm:last-child{border-bottom:0!important}
body .zr-timing .zr-tm:nth-of-type(even){background:#fff!important}
body .zr-timing .zr-tm-rail{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:1mm!important;padding:3mm 2mm!important;background:#FCFBF8!important;
 border-right:.5pt solid var(--line)!important}
body .zr-timing .zr-tm-no{font-family:var(--num)!important;font-size:7.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--faint)!important;line-height:1.4!important}
body .zr-timing .zr-tm-date{font-style:normal!important;font-family:var(--num)!important;font-size:13.6pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;line-height:1.2!important;letter-spacing:-.01em!important}
body .zr-timing .zr-tm-b{min-width:0!important;padding:2.8mm 4.2mm 3mm!important}
body .zr-timing .zr-tm-tag{display:inline-flex!important;align-items:center!important;margin:0 2mm .9mm 0!important;
 padding:.15mm 1.5mm!important;border:.5pt solid var(--fox-deep)!important;background:var(--fox-soft)!important;
 color:var(--fox-deep)!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:800!important;letter-spacing:.12em!important;line-height:1.6!important}
body .zr-timing .zr-tm-k{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;color:var(--ink)!important}
body .zr-timing .zr-tm-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.86!important;color:var(--ink2)!important}
body .zr-timing .zr-tm-v b{color:var(--ink)!important;font-weight:800!important}

/* —— 8.1 当日时辰取舍：进退两议 —— */
body .zr-window{display:flex!important;flex-direction:column!important}
body .zr-window .zr-win{display:grid!important;grid-template-columns:19mm minmax(0,1fr)!important;gap:0!important;
 align-items:stretch!important;padding:0!important;background:#fff!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important}
body .zr-window .zr-win:last-child{border-bottom:0!important}
body .zr-window .zr-win.deny{background:#FDF8F7!important;box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body .zr-window .zr-win.alt{background:#FCFBF8!important;box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}
body .zr-window .zr-win-side{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:1.4mm!important;padding:3mm 1.6mm!important;
 border-right:.5pt solid var(--line)!important}
body .zr-window .zr-win-no{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;
 color:var(--faint)!important;letter-spacing:.08em!important;line-height:1.4!important}
body .zr-window .zr-win-seal{display:inline-grid!important;place-items:center!important;width:8mm!important;height:8mm!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
 color:#fff!important;line-height:1!important}
body .zr-window .zr-win.deny .zr-win-seal{background:var(--cinnabar)!important}
body .zr-window .zr-win.alt .zr-win-seal{background:var(--fox-deep)!important}
body .zr-window .zr-win-b{min-width:0!important;padding:3mm 4.2mm!important}
body .zr-window .zr-win-b>b{display:block!important;margin:0 0 1.2mm!important;font-family:var(--serif)!important;
 font-size:10.6pt!important;font-weight:800!important;line-height:1.55!important;color:var(--ink)!important}
body .zr-window .zr-win.deny .zr-win-b>b{color:var(--cinnabar)!important}
body .zr-window .zr-win-v{font-family:var(--serif)!important;font-size:8.7pt!important;font-weight:600!important;
 line-height:1.86!important;color:var(--ink2)!important}
body .zr-window .zr-win-v b{color:var(--ink)!important;font-weight:800!important}
body .zr-window .zr-win-chips{display:flex!important;flex-wrap:wrap!important;gap:1.6mm!important;margin-top:2.2mm!important}
body .zr-window .zr-wch{display:inline-flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:1mm 2.2mm 1mm 1.4mm!important;background:#fff!important;border:.5pt solid var(--line2)!important}
body .zr-window .zr-wch i{font-style:normal!important;align-self:center!important;display:inline-grid!important;
 place-items:center!important;width:4.6mm!important;height:4.6mm!important;font-family:var(--serif)!important;
 font-size:7pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;background:var(--jade-deep)!important}
body .zr-window .zr-wch b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:800!important;
 color:var(--ink)!important;line-height:1.4!important}
body .zr-window .zr-wch em{font-style:normal!important;font-family:var(--num)!important;font-size:7pt!important;
 font-weight:700!important;color:var(--muted)!important;line-height:1.4!important}
body .zr-window .zr-wch.ok{border-color:var(--jade-deep)!important}
body .zr-window .zr-wch.warn{border-color:var(--cinnabar)!important;background:#FDF8F7!important}
body .zr-window .zr-wch.warn i{background:var(--cinnabar)!important}
body .zr-window .zr-wch.warn b{color:var(--cinnabar)!important}

/* —— 确定性标注：日课征信 · 三鉴 —— */
body .at-cert{display:flex!important;flex-direction:column!important;gap:0!important;
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .at-cert .zr-cert-head{display:flex!important;align-items:center!important;gap:3.2mm!important;
 padding:3.2mm 4.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .at-cert .zr-cert-seal{display:inline-grid!important;place-items:center!important;flex:0 0 auto!important;
 width:9mm!important;height:9mm!important;background:var(--cinnabar)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;line-height:1!important;
 transform:rotate(-2.4deg)!important}
body .at-cert .zr-cert-tt{min-width:0!important}
body .at-cert .zr-cert-tt b{display:block!important;font-family:var(--serif)!important;font-size:11.6pt!important;
 font-weight:800!important;letter-spacing:.14em!important;color:var(--ink)!important;line-height:1.35!important}
body .at-cert .zr-cert-tt i{display:block!important;margin-top:.6mm!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:6.3pt!important;font-weight:700!important;letter-spacing:.06em!important;
 color:var(--muted)!important;line-height:1.5!important}
body .at-cert .zr-cert-stats{display:flex!important;align-items:center!important;gap:0!important;margin-left:auto!important}
body .at-cert .zr-cert-stats>span{display:flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:0 3.4mm!important;border-left:.5pt solid var(--line2)!important}
body .at-cert .zr-cert-stats>span:first-child{border-left:0!important}
body .at-cert .zr-cert-stats b{font-family:var(--num)!important;font-size:13pt!important;font-weight:700!important;line-height:1!important}
body .at-cert .zr-cert-stats i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--muted)!important}
body .at-cert .zr-cert-stats .ok b{color:var(--jade-deep)!important}
body .at-cert .zr-cert-stats .pending b{color:var(--ochre)!important}
body .at-cert .zr-cert-stats .doubt b{color:var(--cinnabar)!important}
body .at-cert .ac-item{position:relative!important;display:grid!important;grid-template-columns:26mm minmax(0,1fr)!important;
 gap:0!important;padding:0!important;background:#fff!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;box-shadow:none!important;overflow:hidden!important;min-width:0!important}
body .at-cert .ac-item:last-child{border-bottom:0!important}
body .at-cert .ac-item.ok{--st:var(--jade-deep)!important;--st-wash:var(--jade-wash)!important}
body .at-cert .ac-item.pending{--st:var(--ochre)!important;--st-wash:var(--ochre-soft)!important}
body .at-cert .ac-item.doubt{--st:var(--cinnabar)!important;--st-wash:var(--cin-wash)!important}
body .at-cert .zr-cert-rail{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:flex-start!important;gap:2.4mm!important;padding:5.4mm 0 4mm!important;background:#FCFBF8!important;
 border-left:1.6mm solid var(--st)!important;border-right:.5pt solid var(--line)!important}
body .at-cert .zr-cert-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--faint)!important;line-height:1!important}
body .at-cert .ac-stamp{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 writing-mode:vertical-rl!important;text-orientation:upright!important;width:9.2mm!important;height:auto!important;
 min-height:20mm!important;padding:2.4mm 0!important;margin:0!important;border:1pt solid var(--st)!important;
 background:#fff!important;color:var(--st)!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:9.4pt!important;font-weight:800!important;letter-spacing:.34em!important;line-height:1.2!important;
 transform:rotate(-1.6deg)!important;box-shadow:0 0 0 1mm #fff,0 0 0 1.5mm var(--st)!important}
body .at-cert .zr-cert-main{position:relative!important;min-width:0!important;padding:4.6mm 5mm 4.8mm!important}
body .at-cert .zr-cert-main::after{content:attr(data-wm)!important;position:absolute!important;right:4mm!important;
 bottom:1mm!important;font-family:var(--serif)!important;font-size:34pt!important;font-weight:900!important;
 line-height:1!important;color:var(--st)!important;opacity:.06!important;pointer-events:none!important;z-index:0!important}
body .at-cert .zr-cert-main>*{position:relative!important;z-index:1!important}
body .at-cert .ac-h{display:block!important;flex-direction:row!important;align-items:flex-start!important;gap:0!important;
 margin:0 0 2.4mm!important;padding:0 0 2mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body .at-cert .ac-h i{display:block!important;font-style:normal!important;font-family:var(--serif)!important;line-height:1.5!important}
body .at-cert .ac-h i b{font-family:var(--serif)!important;font-size:11.8pt!important;font-weight:800!important;
 letter-spacing:.08em!important;color:var(--ink)!important}
body .at-cert .ac-h i em{font-family:var(--serif)!important;font-style:normal!important;font-size:8.8pt!important;
 font-weight:600!important;color:var(--muted)!important;letter-spacing:.02em!important;margin-left:.6mm!important}
body .at-cert .ac-h::after{content:""!important;display:block!important;width:14mm!important;height:1.4pt!important;
 background:var(--st)!important;margin-top:1.4mm!important}
body .at-cert .ac-b,body .at-cert .art-long{font-family:var(--serif)!important;font-size:9.3pt!important;
 line-height:1.95!important;color:var(--ink2)!important;text-align:justify!important}
body .at-cert .ac-b b{color:var(--ink)!important;font-weight:800!important}
body .at-cert .ac-list{display:block!important;margin:0!important;padding:0!important;list-style:none!important;border:0!important}
body .at-cert .ac-list li{position:relative!important;margin:0 0 1.8mm!important;padding:0 0 1.8mm 5.8mm!important;
 border:0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.9pt!important;font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important}
body .at-cert .ac-list li:last-child{margin-bottom:0!important;padding-bottom:0!important;border-bottom:0!important}
body .at-cert .ac-list li::before{content:""!important;position:absolute!important;left:0!important;top:1.5mm!important;
 width:1.8mm!important;height:1.8mm!important;background:var(--st)!important;transform:rotate(45deg)!important}
body .at-cert .ac-item.doubt .ac-list li::before{content:"×"!important;display:grid!important;place-items:center!important;
 left:0!important;top:1mm!important;width:4mm!important;height:4mm!important;transform:none!important;
 background:var(--cinnabar)!important;color:#fff!important;font-family:var(--serif)!important;
 font-size:7pt!important;font-weight:800!important;line-height:1!important}
body .at-cert .ac-list li b,body .at-cert .ac-list li strong{color:var(--ink)!important;font-weight:800!important}

/* —— 5.3 结论 / 依据 / 置信度：判词帖 —— */
body .zr-vcard{position:relative!important;display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
 background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;border-left:2.6mm solid var(--fox)!important;
 box-shadow:none!important;overflow:hidden!important}
body .zr-vcard .vc-head{position:relative!important;display:block!important;padding:3.6mm 4.4mm 3.4mm 15mm!important;
 background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .zr-vcard .vc-head::before{content:"判"!important;position:absolute!important;left:4.2mm!important;top:4mm!important;
 display:grid!important;place-items:center!important;width:7.2mm!important;height:7.2mm!important;
 background:var(--cinnabar)!important;color:#fff!important;font-family:var(--serif)!important;
 font-size:9.4pt!important;font-weight:800!important;line-height:1!important;transform:rotate(-2.4deg)!important}
body .zr-vcard .vc-head>span{display:block!important;margin:0 0 1mm!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:800!important;letter-spacing:.18em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .zr-vcard .vc-head .vc-conclusion{font-family:var(--serif)!important;font-size:11.4pt!important;
 font-weight:800!important;line-height:1.8!important;letter-spacing:.01em!important;color:var(--ink)!important}
body .zr-vcard .vc-body{display:flex!important;flex-direction:column!important;gap:0!important;padding:0!important;background:#fff!important}
body .zr-vcard .vc-body>.source-p{display:grid!important;grid-template-columns:23mm minmax(0,1fr)!important;
 column-gap:3mm!important;align-items:baseline!important;margin:0!important;padding:2.6mm 4.4mm!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:9pt!important;line-height:1.84!important;color:var(--ink2)!important}
body .zr-vcard .vc-body>.source-p:last-child{border-bottom:0!important}
body .zr-vcard .vc-body>.source-p>.p-label{position:static!important;display:inline-flex!important;align-items:center!important;
 gap:1.4mm!important;width:auto!important;padding:0!important;font-family:var(--sans)!important;
 font-size:6.6pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--fox-deep)!important;
 line-height:1.7!important;background:transparent!important}
body .zr-vcard .vc-body>.source-p>.p-label::before{content:""!important;flex:0 0 auto!important;
 width:1.4mm!important;height:1.4mm!important;background:var(--fox)!important}
body .zr-vcard .vc-body>.source-p>.zr-vc-v{display:block!important;min-width:0!important;font-family:var(--serif)!important;
 font-size:9pt!important;font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important}
body .zr-vcard .vc-body>.source-p>.zr-vc-v b{color:var(--ink)!important;font-weight:800!important}
body .zr-vcard .vc-body>p.source-p.zr-vc-lead{display:block!important;padding:2.6mm 4.4mm!important;
 border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:800!important;line-height:1.65!important;color:var(--ink)!important;background:#fff!important}
body .zr-vcard .vc-body>p.source-p.zr-vc-lead b{font-weight:800!important;color:var(--ink)!important}
body .zr-vcard .vc-body>.source-p.zr-conf{display:grid!important;grid-template-columns:auto auto minmax(0,1fr)!important;
 column-gap:2.4mm!important;row-gap:1mm!important;align-items:center!important;padding:2.8mm 4.4mm!important;
 background:#FAFAF8!important;border-bottom:.5pt solid var(--line)!important;border-left:0!important;
 font-family:var(--serif)!important;font-size:8.6pt!important;line-height:1.8!important;color:var(--ink2)!important}
body .zr-vcard .zr-conf-k{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
 padding:.3mm 1.6mm!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;
 letter-spacing:.06em!important;line-height:1.7!important;white-space:nowrap!important;position:static!important;
 border:.5pt solid var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important;
 box-shadow:none!important}
body .zr-vcard .zr-conf-high .zr-conf-k{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .zr-vcard .zr-conf-mid .zr-conf-k{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .zr-vcard .zr-conf-low .zr-conf-k{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .zr-vcard .zr-conf-gauge{display:inline-flex!important;gap:1mm!important;align-items:center!important}
body .zr-vcard .zr-conf-gauge i{display:inline-grid!important;place-items:center!important;font-style:normal!important;
 width:5.4mm!important;height:5.4mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:800!important;color:var(--faint)!important;line-height:1!important}
body .zr-vcard .zr-conf-high .zr-conf-gauge i.on{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important;color:#fff!important}
body .zr-vcard .zr-conf-mid .zr-conf-gauge i.on{background:var(--ochre)!important;border-color:var(--ochre)!important;color:#fff!important}
body .zr-vcard .zr-conf-low .zr-conf-gauge i.on{background:var(--cinnabar)!important;border-color:var(--cinnabar)!important;color:#fff!important}
body .zr-vcard .vc-body>.source-p.zr-conf>.zr-vc-v{font-family:var(--serif)!important;font-size:8.5pt!important;
 line-height:1.8!important;font-weight:600!important;color:var(--ink2)!important}

/* —— 响应式：只改排布，不删内容 —— */
@media screen and (max-width:860px){
 body .zr-cap{flex-wrap:wrap!important;row-gap:.8mm!important}
 body .zr-cap b{flex:1 1 100%!important;white-space:normal!important}
 body .zr-cap b::after{display:none!important}
 body .zr-cap span{flex:1 1 100%!important;text-align:left!important;padding-left:8mm!important}
 body .zr-pan .zr-phead{flex-direction:column!important}
 body .zr-pan .zr-ph-date{flex:0 0 auto!important;border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .zr-pan .zr-ph-facts{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:0!important}
 body .zr-pan .zr-ph-f{border-bottom:.5pt solid var(--line)!important}
 body .zr-pan .zr-clock{grid-template-columns:repeat(6,minmax(0,1fr))!important}
 body .zr-pan .pan-foot.zr-pfoot{grid-template-columns:1fr!important}
 body .zr-pan .zr-pfoot .zr-pf{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .zr-pan .zr-pfoot .zr-pf:last-child{border-bottom:0!important}
 body .zr-legend{grid-template-columns:1fr!important}
 body .zr-dayu .zr-pillars{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .zr-dayu .zr-dy-top{grid-template-columns:1fr!important}
 body .zr-dayu .zr-dy-five{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .zr-four .zr-fc-body{grid-template-columns:1fr!important}
 body .zr-four .zr-zuo{border-right:0!important;border-bottom:.5pt solid var(--line2)!important}
 body .zr-four .zr-fc{grid-template-columns:1fr!important;gap:.8mm!important}
 body .zr-cal .zr-cal-card{grid-template-columns:8mm minmax(0,1fr)!important}
 body .zr-cal .zr-cal-side{grid-column:2/-1!important}
 body .zr-cal .zr-cal-d{grid-column:2/-1!important}
 body .zr-score .zr-sc-head{grid-template-columns:1fr!important}
 body .zr-score .zr-sc-stats{flex-direction:row!important;border-left:0!important;padding-left:0!important}
 body .zr-score .zr-srow{grid-template-columns:8mm minmax(0,1fr) 16mm 16mm!important;row-gap:1.4mm!important}
 body .zr-score .zr-srow>.zr-sc-no{grid-column:1!important;grid-row:1/3!important}
 body .zr-score .zr-srow>.zr-sc-lab{grid-column:2!important;grid-row:1!important}
 body .zr-score .zr-srow>.zr-delta{grid-column:3!important;grid-row:1!important}
 body .zr-score .zr-srow>.zr-sn{grid-column:4!important;grid-row:1!important}
 body .zr-score .zr-srow>.zr-wf{grid-column:2/5!important;grid-row:2!important}
 body .zr-grade .zr-tier{grid-template-columns:1fr!important;padding-left:16mm!important}
 body .zr-grade .zr-tier-crit,body .zr-grade .zr-tier-note{grid-column:1!important}
 body .zr-rubric .zr-rub{grid-template-columns:8mm minmax(0,1fr) 15mm!important}
 body .zr-rubric .zr-rub-k{grid-column:2!important;grid-row:1!important}
 body .zr-rubric .zr-rub-v{grid-column:2!important;grid-row:2!important}
 body .zr-rubric .zr-rub-net{grid-column:3!important;grid-row:1/3!important}
 body .zr-rubric .zr-rub-asides{grid-template-columns:1fr!important}
 body .zr-pillars4{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .zr-sources .zrs-ov{grid-template-columns:1fr!important;gap:2.4mm!important}
 body .zr-sources .zrs-ov-c{flex-wrap:wrap!important;row-gap:1.2mm!important}
 body .zr-sources .zr-src-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .zr-sources .zr-src-grid>.zr-src:nth-child(3n){border-right:.5pt solid var(--line)!important}
 body .zr-sources .zr-src-grid>.zr-src:nth-child(2n){border-right:0!important}
 body .zr-sources .zr-src-gh.zrs-ph{flex-wrap:wrap!important;gap:1.6mm 2.4mm!important}
 body .zr-sources .zr-src-gh.zrs-ph span{margin-left:0!important;flex:1 1 100%!important;text-align:left!important}
 body .zr-timing .zr-tm{grid-template-columns:22mm minmax(0,1fr)!important}
 body .zr-timing .zr-tm-date{font-size:11pt!important}
 body .zr-window .zr-win{grid-template-columns:15mm minmax(0,1fr)!important}
 body .at-cert .zr-cert-head{flex-wrap:wrap!important}
 body .at-cert .zr-cert-stats{margin-left:0!important;flex-wrap:wrap!important}
 body .at-cert .zr-cert-stats>span{padding:0 2.4mm 0 0!important;border-left:0!important}
 body .at-cert .ac-item{grid-template-columns:1fr!important}
 body .at-cert .zr-cert-rail{flex-direction:row!important;gap:2.4mm!important;align-items:center!important;
  padding:2.4mm 4mm!important;border-left:1.6mm solid var(--st)!important;border-right:0!important;
  border-bottom:.5pt solid var(--line)!important}
 body .at-cert .ac-stamp{writing-mode:horizontal-tb!important;min-height:0!important;width:auto!important;
  padding:.4mm 2.4mm!important;letter-spacing:.2em!important;transform:none!important;box-shadow:none!important}
 body .at-cert .zr-cert-main{padding:3.4mm 4mm 3.8mm!important}
 body .zr-vcard .vc-body>.source-p{grid-template-columns:1fr!important;row-gap:.8mm!important}
 body .zr-vcard .vc-body>.source-p.zr-conf{grid-template-columns:auto minmax(0,1fr)!important}
 body .zr-vcard .vc-body>.source-p.zr-conf>.zr-vc-v{grid-column:1/-1!important}
 body .zr-diverge .zr-dv-grid{grid-template-columns:1fr!important}
}

@media screen and (max-width:600px){
 body .zr-sources .zr-src-grid{grid-template-columns:1fr!important}
 body .zr-sources .zr-src-grid>.zr-src:nth-child(2n){border-right:0!important}
 body .zr-sources .zr-src-grid>.zr-src{border-right:0!important;min-height:0!important}
}

/* —— 神煞签谱自适应列宽：任意张数（3/4/5/7…）末行自动铺满，不留空格 —— */
body .zr-sources .zr-src-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;
 background:var(--line)!important}
body .zr-sources .zr-src-grid>.zr-src{flex:1 1 calc(33.333% - 1px)!important;min-width:0!important;
 width:auto!important}
body .zr-sources .zr-src-grid[data-n="1"]>.zr-src{flex-basis:100%!important}
body .zr-sources .zr-src-grid[data-n="2"]>.zr-src,
body .zr-sources .zr-src-grid[data-n="4"]>.zr-src{flex-basis:calc(50% - 1px)!important}
@media screen and (max-width:860px){
 body .zr-sources .zr-src-grid>.zr-src{flex-basis:calc(50% - 1px)!important}
}
@media screen and (max-width:600px){
 body .zr-sources .zr-src-grid>.zr-src{flex-basis:100%!important}
}
"""


# ==========================================================================
# DOM 重建：把旧壳升级为 v5 谱表 / 台账 / 图版（纯数据重排，不丢原文）
# ==========================================================================

_SEALS = [
    ("zr-pan", "盘"), ("zr-legend", "读"), ("zr-dayu", "课"), ("zr-spirits", "煞"),
    ("zr-four", "方"), ("zr-cal", "校"), ("zr-rules", "裁"), ("zr-yiji", "宜"),
    ("zr-hours", "时"), ("zr-score", "评"), ("zr-grade", "阶"), ("zr-rubric", "分"),
    ("zr-pillars4", "柱"), ("zr-sources", "源"), ("zr-clash", "歧"), ("zr-reasons", "取"),
    ("zr-diverge", "留"), ("zr-wide", "宽"), ("zr-schools", "家"), ("zr-says", "言"),
    ("zr-window", "候"), ("zr-cands", "日"), ("zr-traps", "阱"), ("zr-timing", "期"),
    ("zr-brief", "步"), ("zr-thesis", "断"), ("zr-verdict", "断"), ("zr-actions", "行"),
    ("zr-avoid", "避"), ("zr-risk", "界"),
]

_V5_DIRS = ["西北", "东北", "东南", "西南", "正北", "正东", "正南", "正西", "北", "东", "南", "西"]
_V5_COMPASS = [
    ("东南", "东南"), ("南", "南"), ("西南", "西南"),
    ("东", "东"), ("中", "中"), ("西", "西"),
    ("东北", "东北"), ("北", "北"), ("西北", "西北"),
]


def _cap_seals(body):
    for cap in body.select(".zr-cap"):
        b = cap.find("b", recursive=False)
        if b is None or b.get("data-seal"):
            continue
        seal = ""
        par = cap.parent
        while par is not None and getattr(par, "get", None):
            cls = par.get("class") or []
            for c, ch in _SEALS:
                if c in cls:
                    seal = ch
                    break
            if seal:
                break
            par = par.parent
        if not seal:
            t = txt(b)
            seal = t[:1] if t and t[:1].strip() else "择"
        b["data-seal"] = seal
    for lg in body.select(".zr-legend .zr-lg"):
        k = lg.select_one(".zr-lg-k")
        if k is not None and not k.get("data-seal"):
            kt = txt(k)
            k["data-seal"] = "读" if "读" in kt else ("符" if "符" in kt else ("避" if "避" in kt else "注"))


def _tone(plain):
    p = str(plain or "").replace(" ", "")
    if re.search(r"(?:吉凶|判|·|=|：)\s*凶", p):
        return "bad"
    if re.search(r"(?:吉凶|判|·|=|：)\s*吉", p):
        return "good"
    if re.search(r"[（(][^）)]*凶[^）)]*[）)]", p) and not re.search(r"[（(]吉[）)]", p):
        return "bad"
    if re.search(r"[（(](?:大)?吉[）)]", p):
        return "good"
    if "黑道" in p and "吉" not in p.replace("吉凶", ""):
        return "bad"
    return ""


def _dayu_tone_map(body):
    out = {}
    for f in body.select(".zr-dayu .zr-dayu-grid .zr-fact"):
        lab = txt(f.find("i"))
        if lab:
            out[lab] = _tone(txt(f))
    return out


def _polish_pan(body):
    fig = body.select_one("figure.zr-pan")
    if fig is None or fig.get("data-zr5"):
        return
    axis = fig.select(".hr-axis .hr-c")
    if not axis:
        return
    tone_map = _dayu_tone_map(body)
    # 六格盘头
    facts = []
    for h in fig.select(".hr-head .hr-h"):
        lab = txt(h.find("i"))
        ve = h.find("b")
        facts.append((lab, inner(ve) if ve is not None else txt(h)))
    # 十二时辰细目（1.7 逐时表）
    hinfo = {}
    for hc in body.select(".zr-hours .zr-hc"):
        nm = txt(hc.select_one(".zr-hc-h b")).replace("时", "").strip()
        gz = txt(hc.select_one(".zr-hc-h em"))
        tm = txt(hc.select_one(".zr-hc-time"))
        jx = txt(hc.select_one(".zr-hc-j"))
        if nm:
            hinfo[nm] = (gz, tm, jx)
    # 脚注三行
    foots = []
    for sp in fig.select(".pan-foot span"):
        t = txt(sp)
        m = re.match(r"^([^：:]{1,8})[：:]\s*(.*)$", t)
        if m:
            foots.append((m.group(1).strip(), m.group(2).strip()))
        elif t:
            foots.append(("注", t))
    # 盘头：日课大字 + 五格
    rest = list(facts)
    date_html = ""
    if rest and ("日课" in rest[0][0] or re.search(r"\d{4}-\d{2}-\d{2}", rest[0][1])):
        lab, val = rest.pop(0)
        vp = _plain(val)
        m = re.match(r"^(\d{4}-\d{2}-\d{2})\s*(.*)$", vp)
        if m:
            date_html = (f'<div class="zr-ph-date"><i>{esc(lab)}</i>'
                         f'<b><span class="zr-ph-d">{esc(m.group(1))}</span>'
                         f'<em>{esc(m.group(2))}</em></b></div>')
        else:
            rest.insert(0, (lab, val))
    fcells = []
    for lab, val in rest:
        vp = _plain(val)
        tone = ""
        for k, tv in tone_map.items():
            if k == lab or lab in k or k.startswith(lab):
                tone = tv
                break
        if not tone:
            tone = _tone(vp)
        if lab == "评分":
            mm = re.match(r"^(\d+)\s*/\s*(\d+)$", vp)
            if mm:
                vh = (f'<span class="zr-ph-scoreline"><b class="zr-ph-score">{esc(mm.group(1))}</b>'
                      f'<small>/{esc(mm.group(2))}</small></span>')
            else:
                vh = f'<b>{esc(val)}</b>'
        else:
            vh = f'<b>{esc(val)}</b>'
        cls = "zr-ph-f" + ((" " + tone) if tone else "")
        fcells.append(f'<div class="{cls}"><i>{esc(lab)}</i>{vh}</div>')
    phead = f'<div class="zr-phead zr-head">{date_html}<div class="zr-ph-facts">{"".join(fcells)}</div></div>'
    # 十二时辰刻漏条
    cks = []
    for i, c in enumerate(axis):
        nm = txt(c.find("b"))
        gz, tm, jx = hinfo.get(nm, ("", "", ""))
        cls = c.get("class") or []
        tone = "good" if "good" in cls else ("bad" if "bad" in cls else "flat")
        st = jx if jx in ("吉", "凶", "平") else ("吉" if tone == "good" else ("凶" if tone == "bad" else "平"))
        if st == "吉":
            tone = "good"
        elif st == "凶":
            tone = "bad"
        else:
            tone = "flat"
        gz_html = f'<em class="zr-ck-gz">{esc(gz)}</em>' if gz else ""
        tm_html = f'<span class="zr-ck-t">{esc(tm)}</span>' if tm else ""
        cks.append(f'<div class="zr-ck zr-ck-{tone}"><span class="zr-ck-no">{i + 1:02d}</span>'
                   f'<b>{esc(nm)}</b>{gz_html}{tm_html}<i class="zr-ck-st">{esc(st)}</i></div>')
    clock = f'<div class="zr-clock">{"".join(cks)}</div>'
    pfs = "".join(
        f'<div class="zr-pf"><i>{esc(lab)}</i><p>{esc(val)}</p></div>'
        for lab, val in foots if val or lab)
    pfoot = f'<div class="pan-foot zr-pfoot">{pfs}</div>' if pfs else ""
    cap = fig.find("figcaption", recursive=False)
    for ch in list(fig.find_all(recursive=False)):
        if ch is not cap:
            ch.decompose()
    for n in frag(phead + clock + pfoot):
        fig.append(n)
    fig["data-zr5"] = "1"


def _polish_dayu(body):
    dayu = body.select_one(".zr-dayu")
    if dayu is None or dayu.get("data-zr5"):
        return
    pillars = dayu.select_one(".zr-pillars")
    grid = dayu.select_one(".zr-dayu-grid")
    if pillars is None or grid is None:
        return
    for pill in list(pillars.select(".zr-pill")):
        lab_el = pill.find("i")
        lab = txt(lab_el)
        b_el = pill.find("b")
        gz = txt(b_el)
        day = "day" in (pill.get("class") or [])
        if len(gz) == 2:
            gzh = (f'<div class="zr-gzpair"><span class="zr-gz-c"><em>干</em><b>{esc(gz[0])}</b></span>'
                   f'<span class="zr-gz-c"><em>支</em><b>{esc(gz[1])}</b></span></div>')
        else:
            gzh = f'<div class="zr-gzpair"><span class="zr-gz-c"><b>{esc(gz)}</b></span></div>'
        newp = _mk(f'<article class="zr-pill{" day" if day else ""}">'
                   f'<i class="zr-pill-k">{esc(lab)}</i>{gzh}</article>')
        pill.replace_with(newp)
    facts = []
    for f in grid.select(".zr-fact"):
        lab = txt(f.find("i"))
        sp = f.find("span")
        note_html = ""
        val_html = ""
        if sp is not None:
            em = sp.find("em")
            if em is not None:
                note_html = inner(em)
                em.extract()
            val_html = inner(sp).strip()
        facts.append((lab, val_html, note_html, txt(f)))
    dates = [x for x in facts if ("公历" in x[0] or "农历" in x[0])]
    others = [x for x in facts if x not in dates]
    if not dates and not others:
        return
    top = "".join(
        f'<div class="zr-fact zr-fact-lg"><i>{esc(l)}</i><b class="zr-fv">{v}</b>'
        f'{f"<em class=zr-fn>{n}</em>" if _plain(n) else ""}</div>'
        for l, v, n, _t in dates)
    five = []
    for l, v, n, t in others:
        tone = _tone(t)
        cls = "zr-fact zr-fact-sm" + ((" " + tone) if tone else "")
        five.append(f'<div class="{cls}"><i>{esc(l)}</i><b class="zr-fv">{v}</b>'
                    f'{f"<em class=zr-fn>{n}</em>" if _plain(n) else ""}</div>')
    grid.clear()
    if top:
        grid.append(_mk(f'<div class="zr-dy-top">{top}</div>'))
    if five:
        grid.append(_mk(f'<div class="zr-dy-five">{"".join(five)}</div>'))
    dayu["data-zr5"] = "1"


def _norm_dir(d):
    d = str(d or "").replace("正", "")
    return d if d in ("北", "南", "东", "西", "东北", "西北", "东南", "西南") else ""


def _polish_four(body):
    four = body.select_one(".zr-four")
    if four is None or four.get("data-zr5"):
        return
    cards = four.select(".zr-fc")
    if not cards:
        return
    data = []
    for c in cards:
        hd = c.find("header")
        lead_el = c.select_one(".zr-fc-lead")
        rows = []
        for r in c.select(".zr-fc-row"):
            i_el = r.find("i")
            lab = txt(i_el) if i_el is not None else ""
            sp = r.find("span")
            rows.append((lab, inner(sp) if sp is not None else ""))
        data.append({
            "title": txt(hd) if hd is not None else "",
            "lead": inner(lead_el) if lead_el is not None else "",
            "rows": rows,
            "bad": "bad" in (c.get("class") or []),
        })
    dirs = {}

    def add_dir(d, kind, label):
        key = _norm_dir(d)
        if key:
            dirs.setdefault(key, []).append((kind, label))

    for cd in data:
        lp = _plain(cd["lead"])
        title = cd["title"]
        if "方位" in title:
            for tok in re.split(r"[｜|、，,]", lp):
                tok = tok.strip()
                if not tok:
                    continue
                for d in _V5_DIRS:
                    if tok.endswith(d) and len(tok) > len(d):
                        add_dir(d, "ji", tok[:-len(d)])
                        break
        elif "胎神" in title:
            for d in _V5_DIRS:
                if d in lp:
                    add_dir(d, "tai", "胎神")
                    break
        elif "冲煞" in title or lp.startswith("冲"):
            m = re.search(r"煞\s*(正?[东南西北]{1,2})", lp)
            if m:
                add_dir(m.group(1), "sha", "煞")
    if not dirs:
        return
    # 日柱干支（中宫）
    day_gz = ""
    pill = body.select_one(".zr-dayu .zr-pill.day")
    if pill is not None:
        gz_bits = [txt(x) for x in pill.select(".zr-gz-c b") if txt(x)]
        cand = "".join(gz_bits).strip()
        if re.fullmatch(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", cand):
            day_gz = cand
        else:
            m = re.search(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", txt(pill))
            if m:
                day_gz = m.group(0)
    cells = []
    for key, _disp in _V5_COMPASS:
        if key == "中":
            cells.append(f'<div class="zr-cp-cell zr-cp-center"><i>中宫</i>'
                         f'<b>{esc(day_gz or "本日")}</b><em>本日</em></div>')
            continue
        toks = dirs.get(key, [])
        th = "".join(f'<span class="zr-dt zr-dt-{k}">{esc(lb)}</span>' for k, lb in toks)
        cls = "zr-cp-cell" + (" has" if toks else "") + (" hot" if any(k == "sha" for k, _ in toks) else "")
        cells.append(f'<div class="{cls}"><i>{esc(key)}</i><div class="zr-cp-toks">{th}</div></div>')
    kinds = {k for toks in dirs.values() for k, _ in toks}
    lgd = ['<div class="zr-zuo-legend">']
    if "ji" in kinds:
        lgd.append('<span class="zr-zlg"><i class="dt-ji"></i>吉神方位</span>')
    if "tai" in kinds:
        lgd.append('<span class="zr-zlg"><i class="dt-tai"></i>胎神占方</span>')
    if "sha" in kinds:
        lgd.append('<span class="zr-zlg"><i class="dt-sha"></i>冲煞</span>')
    lgd.append('</div>')
    zuo = (f'<div class="zr-zuo"><div class="zr-zuo-h"><b>方位谱</b>'
           f'<span>吉神 · 胎神 · 煞方 —— 一格定位</span></div>'
           f'<div class="zr-compass">{"".join(cells)}</div>{"".join(lgd)}</div>')
    rows = []
    for cd in data:
        meta = "".join(f'<div class="zr-fc-row"><i>{esc(l)}</i><span>{v}</span></div>'
                       for l, v in cd["rows"])
        cls = "zr-fc" + (" bad" if cd["bad"] else "")
        rows.append(f'<article class="{cls}"><div class="zr-fc-id">'
                    f'<header><b>{esc(cd["title"])}</b></header>'
                    f'<div class="zr-fc-lead">{cd["lead"]}</div></div>'
                    f'<div class="zr-fc-meta">{meta}</div></article>')
    cap = four.find("div", class_="zr-cap", recursive=False)
    for ch in list(four.find_all(recursive=False)):
        if ch is not cap:
            ch.decompose()
    four.append(_mk(f'<div class="zr-fc-body">{zuo}<div class="zr-fc-list">{"".join(rows)}</div></div>'))
    four["data-zr5"] = "1"


def _polish_cal(body):
    cal = body.select_one(".zr-cal")
    if cal is None or cal.get("data-zr5"):
        return
    cards = cal.select(".zr-cal-card")
    if not cards:
        return

    def strip_label(el, default):
        if el is None:
            return default, ""
        i_el = el.find("i")
        lab = txt(i_el) if i_el is not None else default
        if i_el is not None:
            i_el.extract()
        return lab or default, inner(el).strip()

    out = []
    for i, card in enumerate(cards):
        name_el = card.select_one(".zr-cal-head b")
        name = txt(name_el)
        la, ah = strip_label(card.select_one(".zr-cal-a"), "盘面口径")
        lb, bh = strip_label(card.select_one(".zr-cal-b"), "原文口径")
        ld, dh = strip_label(card.select_one(".zr-cal-d"), "差在哪")
        dp = _plain(dh)
        ap = re.sub(r"\s+", "", _plain(ah))
        bp = re.sub(r"\s+", "", _plain(bh))
        same = ("两边一致" in dp) or bool(ap and ap == bp)
        tag = "口径一致" if same else "口径分歧"
        out.append(
            f'<article class="zr-cal-card {"same" if same else "diff"}">'
            f'<span class="zr-cal-no">{i + 1:02d}</span>'
            f'<div class="zr-cal-name zr-cal-head"><b>{esc(name)}</b>'
            f'<em class="zr-cal-tag">{tag}</em></div>'
            f'<div class="zr-cal-side zr-cal-a"><i>{esc(la)}</i><div class="zr-cal-v">{ah}</div></div>'
            f'<div class="zr-cal-side zr-cal-b"><i>{esc(lb)}</i><div class="zr-cal-v">{bh}</div></div>'
            f'<p class="zr-cal-d"><i>{esc(ld)}</i><span>{dh}</span></p></article>')
    for c in cards:
        c.decompose()
    for n in frag("".join(out)):
        cal.append(n)
    cal["data-zr5"] = "1"


def _polish_score(body):
    sc = body.select_one(".zr-score")
    if sc is None or sc.get("data-zr5"):
        return
    rows = sc.select(".zr-srow")
    if not rows:
        return
    items = []
    for r in rows:
        lab = txt(r.select_one(".zr-sh b"))
        delta = txt(r.select_one(".zr-delta"))
        cum_txt = txt(r.select_one(".zr-sn b"))
        m = re.search(r"-?\d+", cum_txt.replace("−", "-").replace("–", "-"))
        cum = int(m.group(0)) if m else 0
        sw = r.select_one(".zr-sw")
        blab = "依据"
        basis = ""
        if sw is not None:
            i_el = sw.find("i")
            if i_el is not None:
                blab = txt(i_el) or blab
                i_el.extract()
            basis = inner(sw).strip()
        cls = r.get("class") or []
        total = ("total" in cls) or ("合计" in lab)
        tone = "total" if total else ("up" if delta.strip().startswith(("+", "＋")) else
                                     ("down" if delta.strip().startswith(("-", "−", "–")) else "flat"))
        if tone == "flat":
            if "up" in cls:
                tone = "up"
            elif "down" in cls:
                tone = "down"
        dn = 0
        mm = re.search(r"[+＋\-−–]?\s*\d+", delta.replace("−", "-").replace("–", "-").replace("＋", "+"))
        if mm and not total:
            try:
                dn = int(mm.group(0).replace(" ", ""))
            except ValueError:
                dn = 0
        items.append({"lab": lab, "delta": delta, "cum": cum, "blab": blab,
                      "basis": basis, "tone": tone, "dn": dn, "total": total})
    ups = sum(x["dn"] for x in items if not x["total"] and x["dn"] > 0)
    downs = sum(x["dn"] for x in items if not x["total"] and x["dn"] < 0)
    last = items[-1]
    total_num = last["cum"]
    pct = max(0, min(100, total_num))
    head = (f'<div class="zr-sc-head">'
            f'<div class="zr-sc-total"><i>综合评分</i><b>{esc(str(total_num))}</b><em>/100</em></div>'
            f'<div class="zr-sc-mid"><div class="zr-sc-gauge" style="--v:{pct}%"><i></i></div>'
            f'<div class="zr-sc-ticks"><span>0</span><span>25</span><span>50</span><span>75</span><span>100</span></div></div>'
            f'<div class="zr-sc-stats"><span><i>加分</i><b class="up">+{ups}</b></span>'
            f'<span><i>扣分</i><b class="down">{("−" + str(abs(downs))) if downs < 0 else "0"}</b></span></div></div>')
    row_html = []
    prev = 0
    for idx, d in enumerate(items):
        cum = d["cum"]
        if d["total"]:
            a, b = 0, max(0, min(100, cum))
        else:
            a, b = max(0, min(100, prev)), max(0, min(100, cum))
        lo, hi = min(a, b), max(a, b)
        row_html.append(
            f'<article class="zr-srow {d["tone"]}">'
            f'<span class="zr-sc-no">{idx + 1:02d}</span>'
            f'<div class="zr-sc-lab"><b>{esc(d["lab"])}</b>'
            f'<p class="zr-sw"><i>{esc(d["blab"])}</i>{d["basis"]}</p></div>'
            f'<em class="zr-delta">{esc(d["delta"])}</em>'
            f'<div class="zr-wf" style="--a:{lo:.0f}%;--b:{hi:.0f}%">'
            f'<i class="zr-wf-bar"></i><i class="zr-wf-dot"></i></div>'
            f'<div class="zr-sn"><b>{esc(str(cum))}</b><em>累计</em></div></article>')
        prev = cum
    cap = sc.find("div", class_="zr-cap", recursive=False)
    for r in rows:
        r.decompose()
    for n in frag(head + "".join(row_html)):
        sc.append(n)
    sc["data-zr5"] = "1"


def _polish_rubric(body):
    rub = body.select_one(".zr-rubric")
    if rub is None or rub.get("data-zr5"):
        return
    rl = rub.select_one(".zr-rub-list")
    if rl is None:
        return
    rows = rl.select(".zr-rub")
    if not rows:
        return

    def net_badge(val):
        if val is None:
            return ""
        tone = "plus" if val > 0 else ("minus" if val < 0 else "zero")
        tval = ("+" if val > 0 else ("−" if val < 0 else "0")) + (str(abs(val)) if val else "")
        gauge = ""
        if -2 <= val <= 2:
            idx = val + 2
            ticks = "".join(f'<i class="{"on" if j == idx else ""}"></i>' for j in range(5))
            gauge = f'<span class="zr-rub-scale">{ticks}</span>'
        return (f'<div class="zr-rub-net {tone}"><b>{esc(tval)}</b><em>净分</em>{gauge}</div>')

    scored, asides = [], []
    total_row = None
    head_txt = "逐项打分"
    head = rl.select_one(".zr-rub-h")
    if head is not None:
        head_txt = txt(head) or head_txt
    for r in rows:
        k = txt(r.select_one(".zr-rub-k"))
        v_el = r.select_one(".zr-rub-v")
        vh = inner(v_el) if v_el is not None else ""
        cls = r.get("class") or []
        if "aside" in cls:
            asides.append((k, vh))
            continue
        if "total" in cls:
            total_row = (k, vh)
            continue
        m = re.search(r"净\s*([+＋−\-–]?\s*\d+)", _plain(vh).replace("−", "-"))
        val = None
        if m:
            s = m.group(1).replace("−", "-").replace("–", "-").replace("＋", "+").replace(" ", "")
            try:
                val = int(s)
            except ValueError:
                val = None
        scored.append((k, vh, val))
    rl.clear()
    rl.append(_mk(f'<div class="zr-rub-h">{esc(head_txt)}</div>'))
    for i, (k, vh, val) in enumerate(scored):
        rl.append(_mk(f'<div class="zr-rub"><span class="zr-rub-no">{i + 1:02d}</span>'
                      f'<span class="zr-rub-k">{esc(k)}</span>'
                      f'<div class="zr-rub-v">{vh}</div>{net_badge(val)}</div>'))
    if total_row is not None:
        k, vh = total_row
        m = re.search(r"[+＋−\-–]?\d+", _plain(vh).replace("−", "-").replace("–", "-"))
        tval = None
        if m:
            try:
                tval = int(m.group(0).replace(" ", ""))
            except ValueError:
                tval = None
        rl.append(_mk(f'<div class="zr-rub total"><span class="zr-rub-no">合</span>'
                      f'<span class="zr-rub-k">{esc(k)}</span>'
                      f'<div class="zr-rub-v">{vh}</div>{net_badge(tval)}</div>'))
    if asides:
        ac = "".join(f'<div class="zr-rub aside"><span class="zr-rub-k">{esc(k)}</span>'
                     f'<div class="zr-rub-v">{vh}</div></div>' for k, vh in asides)
        old = rub.select_one(".zr-rub-asides")
        if old is not None:
            old.decompose()
        rub.append(_mk(f'<div class="zr-rub-asides">{ac}</div>'))
    rub["data-zr5"] = "1"


def _polish_pillars(body):
    p4 = body.select_one(".zr-pillars4")
    if p4 is None or p4.get("data-zr5"):
        return
    cards = p4.select(".zr-p4")
    if not cards:
        return

    def take(el, default_lab):
        if el is None:
            return default_lab, ""
        i_el = el.find("i")
        lab = txt(i_el) if i_el is not None else default_lab
        if i_el is not None:
            i_el.extract()
        return lab or default_lab, inner(el).strip()

    for idx, card in enumerate(cards):
        role = txt(card.find("header"))
        gz = txt(card.select_one(".zr-p4-gz"))
        rlab, rhtml = take(card.select_one(".zr-p4-rd"), "一句读法")
        jlab, jhtml = take(card.select_one(".zr-p4-ji"), "与事项的合忌")
        day = "day" in (card.get("class") or [])
        if len(gz) == 2:
            gzh = (f'<div class="zr-p4-gz"><span class="zr-gz-c"><em>干</em><b>{esc(gz[0])}</b></span>'
                   f'<span class="zr-gz-c"><em>支</em><b>{esc(gz[1])}</b></span></div>')
        else:
            gzh = f'<div class="zr-p4-gz"><span class="zr-gz-c"><b>{esc(gz)}</b></span></div>'
        newc = _mk(
            f'<article class="zr-p4{" day" if day else ""}">'
            f'<header><span class="zr-p4-role"><i></i>{esc(role)}</span>'
            f'<em class="zr-p4-idx">{idx + 1:02d}</em></header>{gzh}'
            f'<div class="zr-p4-rd"><i>{esc(rlab)}</i><div class="zr-p4-txt">{rhtml}</div></div>'
            f'<p class="zr-p4-ji"><i>{esc(jlab)}</i><span class="zr-p4-txt">{jhtml}</span></p></article>')
        card.replace_with(newc)
    p4["data-zr5"] = "1"


def _zr_cn(n):
    d = "零一二三四五六七八九"
    if 0 <= n <= 10:
        return d[n]
    if 10 < n < 20:
        return "十" + (d[n - 10] if n > 10 else "")
    if n % 10 == 0 and n < 100:
        return d[n // 10] + "十"
    if n < 100:
        return d[n // 10] + "十" + d[n % 10]
    return str(n)


def _polish_sources(body):
    """5.2 神煞逐条来源 → 神煞签谱（v5.1）：勘验总览 + 吉神/凶煞两谱 + 三列竖名签牌。"""
    src = body.select_one(".zr-sources")
    if src is None or src.get("data-zr5"):
        return
    grid = src.select_one(".zr-src-grid")
    if grid is None:
        return
    cards = grid.select(".zr-src")
    if not cards:
        return
    items = []
    for idx, c in enumerate(cards):
        name_el = c.select_one(".zr-src-h b")
        tag_el = c.select_one(".zr-src-tag")
        fields = []
        for f in c.select(".zr-src-f"):
            i_el = f.find("i")
            lab = txt(i_el) if i_el is not None else ""
            if i_el is not None:
                i_el.extract()
            fields.append((lab, inner(f).strip()))
        cls = c.get("class") or []
        tone = next((t for t in ("good", "bad", "xiong", "warn") if t in cls), "")
        tag = txt(tag_el)
        if not tone:
            if "硬忌" in tag:
                tone = "bad"
            elif "泛煞" in tag:
                tone = "xiong"
            elif "不成立" in tag:
                tone = "warn"
            else:
                tone = "good"
        items.append({"no": idx + 1, "name": txt(name_el), "tag": tag,
                      "fields": fields, "tone": tone})
    tone_rank = {"good": 0, "warn": 1, "xiong": 2, "bad": 3}

    def tag_stats(rows):
        seen, order = {}, []
        for x in rows:
            t = x["tag"] or "—"
            if t not in seen:
                seen[t] = {"n": 0, "tone": x["tone"]}
                order.append(t)
            seen[t]["n"] += 1
        idx_map = {t: i for i, t in enumerate(order)}
        order.sort(key=lambda t: (tone_rank.get(seen[t]["tone"], 9), idx_map[t]))
        return [(t, seen[t]["n"], seen[t]["tone"]) for t in order]

    total = len(items)
    ov_tags = tag_stats(items)
    ov_counts = "".join(
        f'<span class="zrs-t-{tn}"><b>{n:02d}</b><i>{esc(t)}</i></span>' for t, n, tn in ov_tags)
    ov_bar = "".join(
        f'<i class="zrs-t-{tn}" style="width:{n * 100.0 / total:.2f}%"></i>' for t, n, tn in ov_tags)
    overview = (f'<div class="zrs-ov"><div class="zrs-ov-l"><b>勘验总览</b>'
                f'<em>{_zr_cn(total)}位 · {_zr_cn(len(ov_tags))}态</em></div>'
                f'<div class="zrs-ov-c">{ov_counts}</div>'
                f'<div class="zrs-ov-bar">{ov_bar}</div></div>')

    def field_kind(lab):
        if "主" in lab or "事" in lab:
            return "act"
        if "成立" in lab or "本日" in lab:
            return "verdict"
        if "出自" in lab or "出处" in lab:
            return "src"
        return "other"

    def ordered_fields(fields):
        buckets = {"act": [], "verdict": [], "src": [], "other": []}
        for lab, val in fields:
            buckets[field_kind(lab)].append((lab, val))
        return [(k, lab, val) for k in ("act", "verdict", "src", "other")
                for lab, val in buckets[k]]

    def build_plate(rows, grp, title, seal):
        if not rows:
            return ""
        stats = tag_stats(rows)
        sub = " · ".join(f"{t} {n}" for t, n, _ in stats) + " · 逐条核来源"
        head = (f'<div class="zr-src-gh zrs-ph {grp}"><i class="zrs-gseal">{seal}</i>'
                f'<b>{title}</b><em>{_zr_cn(len(rows))}位</em>'
                f'<span>{esc(sub)}</span></div>')
        cards_html = []
        for x in rows:
            fcells = "".join(
                f'<div class="zr-src-f zrs-f-{kind}"><i>{esc(lab)}</i><span>{val}</span></div>'
                for kind, lab, val in ordered_fields(x["fields"]))
            cards_html.append(
                f'<article class="zr-src {x["tone"]}">'
                f'<span class="zr-src-no">{x["no"]:02d}</span>'
                f'<div class="zr-src-h"><b>{esc(x["name"])}</b>'
                f'<em class="zr-src-tag">{esc(x["tag"])}</em></div>'
                f'<div class="zr-src-meta">{fcells}</div></article>')
        return (f'<section class="zrs-plate {grp}">{head}'
                f'<div class="zr-src-grid" data-n="{len(rows)}">{"".join(cards_html)}</div></section>')

    ji = [x for x in items if x["tone"] in ("good", "warn")]
    xiong = [x for x in items if x["tone"] in ("xiong", "bad")]
    plates = build_plate(ji, "ji", "吉神", "吉") + build_plate(xiong, "xiong", "凶煞", "凶")
    cap = src.find("div", class_="zr-cap", recursive=False)
    for ch in list(src.find_all(recursive=False)):
        if ch is not cap:
            ch.decompose()
    for n in frag(overview + plates):
        src.append(n)
    src["data-zr5"] = "1"


def _polish_timing(body):
    tm = body.select_one(".zr-timing")
    if tm is None or tm.get("data-zr5"):
        return
    rows = tm.select(".zr-tm")
    if not rows:
        return
    out = []
    for r in rows:
        no = txt(r.select_one(".zr-tm-no")) or f"{len(out) + 1:02d}"
        tag = txt(r.select_one(".zr-tm-tag"))
        k_el = r.select_one(".zr-tm-k")
        k = inner(k_el) if k_el is not None else ""
        v_el = r.select_one(".zr-tm-v")
        vh = inner(v_el) if v_el is not None else ""
        m = re.search(r"(\d{1,2}-\d{1,2})", _plain(vh))
        date = m.group(1) if m else ""
        tag_html = f'<em class="zr-tm-tag">{esc(tag)}</em>' if tag else ""
        k_html = f'<b class="zr-tm-k">{k}</b>' if _plain(k) else ""
        date_html = f'<em class="zr-tm-date">{esc(date)}</em>' if date else ""
        out.append(f'<div class="zr-tm"><div class="zr-tm-rail">'
                   f'<span class="zr-tm-no">{esc(no)}</span>{date_html}</div>'
                   f'<div class="zr-tm-b">{tag_html}{k_html}<p class="zr-tm-v">{vh}</p></div></div>')
    for r in rows:
        r.decompose()
    for n in frag("".join(out)):
        tm.append(n)
    tm["data-zr5"] = "1"


def _polish_window(body):
    win = body.select_one(".zr-window")
    if win is None or win.get("data-zr5"):
        return
    rows = win.select(".zr-win")
    if not rows:
        return
    out = []
    for r in rows:
        no = txt(r.select_one(".zr-win-no")) or f"{len(out) + 1:02d}"
        b_el = r.select_one(".zr-win-b")
        title_html = ""
        if b_el is not None:
            tb = b_el.find("b", recursive=False)
            if tb is not None:
                title_html = inner(tb).strip()
                tb.extract()
        v_el = r.select_one(".zr-win-v")
        vh = inner(v_el) if v_el is not None else ""
        plain = _plain(vh)
        head_plain = _plain(title_html) + plain
        deny = (not plain.startswith("若必须办")) and any(w in head_plain for w in ("没有", "无一", "不成立"))
        seal = "否" if deny else "取"
        chips = []
        for m in re.finditer(r"([子丑寅卯辰巳午未申酉戌亥])时[（(]\s*(\d{2}:\d{2})\s*[–—\-~至]\s*(\d{2}:\d{2})", plain):
            start, end = m.start(), m.end()
            ctx_b = plain[max(0, start - 8):start]
            ctx_a = plain[end:end + 10]
            warn = ("避" in ctx_b) or ("凶" in ctx_a)
            cls = "warn" if warn else "ok"
            tagc = "避" if warn else "取"
            chips.append(f'<span class="zr-wch {cls}"><i>{tagc}</i><b>{esc(m.group(1))}时</b>'
                         f'<em>{esc(m.group(2))}–{esc(m.group(3))}</em></span>')
        chips_html = f'<div class="zr-win-chips">{"".join(chips)}</div>' if chips else ""
        out.append(f'<div class="zr-win {"deny" if deny else "alt"}">'
                   f'<div class="zr-win-side"><span class="zr-win-no">{esc(no)}</span>'
                   f'<em class="zr-win-seal">{seal}</em></div>'
                   f'<div class="zr-win-b">{f"<b>{title_html}</b>" if _plain(title_html) else ""}'
                   f'<div class="zr-win-v">{vh}</div>{chips_html}</div></div>')
    for r in rows:
        r.decompose()
    for n in frag("".join(out)):
        win.append(n)
    win["data-zr5"] = "1"


def _polish_cert(body):
    cert = body.select_one(".at-cert")
    if cert is None or cert.get("data-zr5"):
        return
    items = cert.select(":scope > .ac-item") or cert.select(".ac-item")
    if not items:
        return
    counts = {"ok": 0, "pending": 0, "doubt": 0}
    out_items = []
    wm_map = {"ok": "定", "pending": "疑", "doubt": "辨"}
    for idx, it in enumerate(items):
        cls = it.get("class") or []
        tone = next((t for t in ("ok", "pending", "doubt") if t in cls), "ok")
        stamp = txt(it.select_one(".ac-stamp"))
        title_el = it.select_one(".ac-h i")
        title_plain = _plain(inner(title_el)) if title_el is not None else stamp
        m = re.match(r"^(.+?)[（(](.+?)[）)]$", title_plain)
        if m:
            tt_main, tt_sub = m.group(1).strip(), m.group(2).strip()
        else:
            tt_main, tt_sub = title_plain.strip(), ""
        ab = it.select_one(".ac-b")
        al = it.select_one(".ac-list")
        if al is not None:
            lis = al.find_all("li", recursive=False)
            counts[tone] += len(lis)
            lis_html = "".join(f"<li>{inner(li)}</li>" for li in lis)
            body_html = f'<ul class="ac-list">{lis_html}</ul>'
        elif ab is not None:
            counts[tone] += 1
            body_html = f'<div class="ac-b art-long">{inner(ab)}</div>'
        else:
            body_html = ""
        sub_html = f"<em>（{esc(tt_sub)}）</em>" if tt_sub else ""
        out_items.append(
            f'<article class="ac-item {tone}">'
            f'<div class="zr-cert-rail"><span class="zr-cert-no">{idx + 1:02d}</span>'
            f'<em class="ac-stamp">{esc(stamp)}</em></div>'
            f'<div class="zr-cert-main" data-wm="{wm_map.get(tone, "定")}">'
            f'<header class="ac-h"><i><b>{esc(tt_main)}</b>{sub_html}</i></header>'
            f'{body_html}</div></article>')
    head = (f'<div class="zr-cert-head"><span class="zr-cert-seal">鉴</span>'
            f'<div class="zr-cert-tt"><b>日课征信 · 三鉴</b>'
            f'<i>可复算 · 流派分歧 · 信号冲突 —— 三类逐条列明，不强行调和</i></div>'
            f'<div class="zr-cert-stats">'
            f'<span class="ok"><b>{counts["ok"]:02d}</b><i>确定</i></span>'
            f'<span class="pending"><b>{counts["pending"]:02d}</b><i>不确定</i></span>'
            f'<span class="doubt"><b>{counts["doubt"]:02d}</b><i>矛盾</i></span>'
            f'</div></div>')
    for it in items:
        it.decompose()
    for n in frag(head + "".join(out_items)):
        cert.append(n)
    cert["data-zr5"] = "1"


def _polish_vcard(body):
    for card in body.select(".zr-vcard"):
        if card.get("data-zr5"):
            continue
        body_el = card.select_one(".vc-body")
        if body_el is None:
            continue
        new_rows = []
        for p in list(body_el.find_all("p", recursive=False)):
            cls = p.get("class") or []
            if "zr-conf" in cls:
                k_el = p.select_one(".zr-conf-k")
                k_txt = txt(k_el) if k_el is not None else ""
                if k_el is not None:
                    k_el.extract()
                rest_html = inner(p).strip()
                level = "mid"
                if "高" in k_txt:
                    level = "high"
                elif "低" in k_txt:
                    level = "low"
                lvls = "".join(
                    f'<i class="{"on" if lv == level else ""}">{x}</i>'
                    for x, lv in (("高", "high"), ("中", "mid"), ("低", "low")))
                new_rows.append(
                    f'<p class="source-p zr-conf zr-conf-{level}">'
                    f'<b class="zr-conf-k">{esc(k_txt)}</b>'
                    f'<span class="zr-conf-gauge">{lvls}</span>'
                    f'<span class="zr-vc-v">{rest_html}</span></p>')
            elif "point" in cls:
                lab_el = p.select_one(".p-label")
                lab = txt(lab_el) if lab_el is not None else ""
                if lab_el is not None:
                    lab_el.extract()
                vh = inner(p).strip()
                attrs = ""
                dk = p.get("data-k")
                dkey = p.get("data-key")
                if dk:
                    attrs += f' data-k="{esc(dk)}"'
                if dkey:
                    attrs += f' data-key="{esc(dkey)}"'
                new_rows.append(f'<p class="source-p point"{attrs}><span class="p-label">{esc(lab)}</span>'
                                f'<span class="zr-vc-v">{vh}</span></p>')
            else:
                new_rows.append(f'<p class="source-p zr-vc-lead">{inner(p).strip()}</p>')
        body_el.clear()
        for n in frag("".join(new_rows)):
            body_el.append(n)
        card["data-zr5"] = "1"


def polish_v5(soup):
    body = soup.body or soup
    if body.get("data-zr5-done"):
        return
    _cap_seals(body)
    _polish_pan(body)
    _polish_dayu(body)
    _polish_four(body)
    _polish_cal(body)
    _polish_score(body)
    _polish_rubric(body)
    _polish_pillars(body)
    _polish_sources(body)
    _polish_timing(body)
    _polish_window(body)
    _polish_cert(body)
    _polish_vcard(body)
    body["data-zr5-done"] = "1"


CSS_V2 = CSS_V2 + CSS_ZR_V5

# 兼容旧入口名：只保留一个 polish 包装（R3/R4 → V5）
_zr_v4_polish = polish


def polish(soup):
    _zr_v4_polish(soup)
    polish_v5(soup)
