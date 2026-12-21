# -*- coding: utf-8 -*-
"""太乙神数 专属图鉴扩展（v2）。"""
import re

from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_cap_html, xv_foot)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 13 太乙神数：v2 专属图鉴（仅太乙注入；统一题头 / 十六宫盘图 / 读法图例 / 影响总表 / 主客定算 / 三才五福 / 八宫旺衰 / 主客评级 / 分档论证 / 扣分构成 / 七格详判 / 五维五件套 / 分类占断 / 事态三段 / 自检 12 问 / 病药 / 趋吉避凶 / 今日一小步 / 存疑 / 边界清点 / 风险边界） ===== */

/* —— 统一题头（.ty-cap） —— */
body .ty-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:var(--paper-deep)!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .ty-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .ty-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .ty-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .ty-pan,body .ty-legend,body .ty-impact,body .ty-suan,body .ty-wufu,body .ty-gongs,
body .ty-duel,body .ty-score,body .ty-reason,body .ty-deduct,body .ty-gates,body .ty-dims,
body .ty-cats,body .ty-stages,body .ty-checks,body .ty-cures,
body .ty-uncertain,body .ty-limit{
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

/* —— 1.1 十六宫盘图（figure.pan-card.ty-pan） —— */
body figure.pan-card.ty-pan .ty-cap{margin:0!important;padding:2.4mm 4mm 1.8mm!important;
 background:var(--paper-deep)!important;border-bottom:.5pt solid var(--line)!important}
body figure.pan-card.ty-pan .ty-cap::before{content:none!important}
body .ty-pan .rn-grid{gap:1px!important;background:var(--line)!important;border:0!important}
body .ty-pan .rn-cell{padding:2mm 1mm!important;background:#fff!important;border:0!important}
body .ty-pan .rn-cell.corner{background:var(--paper-deep)!important}
body .ty-pan .rn-cell.corner b{color:var(--fox-deep)!important;letter-spacing:.1em!important}
body .ty-pan .rn-cell.hot{background:var(--fox-wash)!important;box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .ty-pan .rn-cell.hot b{color:var(--fox-deep)!important}
body .ty-pan .rn-cell em{color:var(--fox-deep)!important;background:#fff!important;
 padding:.05mm 1mm!important;border:.5pt solid var(--fox-deep)!important}
body .ty-pan .rn-cell em::before{background:var(--fox-deep)!important}
body .ty-pan .rn-center{background:var(--paper-deep)!important}
body .ty-pan .rn-plaque{background:#fff!important;border:.5pt solid var(--line2)!important}
body .ty-pan .rn-plaque::before{border-color:var(--line2)!important}
body .ty-pan .rn-c-cap{color:var(--fox-deep)!important}
body .ty-pan .rn-c-name{color:var(--ink)!important}
body .ty-pan .rn-c-sub{color:var(--muted)!important}
body figure.pan-card.ty-pan .pan-foot{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1mm 4mm!important;margin:0!important;padding:2.4mm 4mm!important;border-top:.5pt solid var(--line)!important;
 background:var(--paper-deep)!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}

/* —— 1.1 盘图读法图例（ty-legend） —— */
body .ty-legend{display:flex!important;flex-direction:column!important}
body .ty-legend .ty-cap{margin:0!important}
body .ty-lg{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .ty-lg:last-child{border-bottom:0!important;background:var(--paper-deep)!important}
body .ty-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .ty-lg-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .ty-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .ty-lg-v b{color:var(--ink)!important}

/* —— 1.2 盘面影响总表（ty-impact / ty-imp-*） —— */
body .ty-impact{display:flex!important;flex-direction:column!important}
body .ty-imp-spec{display:flex!important;flex-direction:column!important;gap:1.6mm!important;
 padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-deep)!important}
body .ty-imp-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:1mm 3mm!important;flex-wrap:wrap!important}
body .ty-imp-top b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--ink)!important}
body .ty-imp-top span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important}
body .ty-imp-bar{display:flex!important;height:2mm!important;gap:1px!important;background:var(--line)!important}
body .ty-imp-bar i{display:block!important;min-width:2mm!important;background:var(--line2)!important}
body .ty-imp-bar i.foxt{background:var(--fox-deep)!important}
body .ty-imp-bar i.jade{background:var(--jade-deep)!important}
body .ty-imp-bar i.blue{background:var(--blue)!important}
body .ty-imp-bar i.mute{background:var(--line2)!important}
body .ty-imp-legend{display:flex!important;flex-wrap:wrap!important;gap:1mm 4mm!important;
 font-size:6.4pt!important;color:var(--muted)!important}
body .ty-imp-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .ty-imp-legend span>i{display:inline-block!important;width:2mm!important;height:2mm!important;background:var(--line2)!important}
body .ty-imp-legend span.foxt>i{background:var(--fox-deep)!important}
body .ty-imp-legend span.jade>i{background:var(--jade-deep)!important}
body .ty-imp-legend span.blue>i{background:var(--blue)!important}
body .ty-imp-legend b{font-family:var(--num)!important;font-weight:700!important;color:var(--ink)!important}
body .ty-imp-group{display:flex!important;flex-direction:column!important}
body .ty-imp-gh{display:flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:2mm 4mm 1.6mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-deep)!important}
body .ty-imp-gh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .ty-imp-gh span{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;color:var(--faint)!important}
body .ty-imp-grid{display:flex!important;flex-wrap:wrap!important;
 gap:1px!important;background:var(--line)!important}
body .ty-imp-card{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 flex:1 1 22%!important;min-width:0!important;padding:2.8mm 3.2mm!important;border:0!important;background:#fff!important}
body .ty-imp-card.foxt{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .ty-imp-card.jade{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .ty-imp-card.blue{box-shadow:inset 0 1.6pt 0 var(--blue)!important}
body .ty-imp-card.mute{box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .ty-imp-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .ty-imp-no{font-family:var(--num)!important;font-size:6.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important}
body .ty-imp-tag{font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important}
body .ty-imp-card.foxt .ty-imp-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .ty-imp-card.jade .ty-imp-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .ty-imp-card.blue .ty-imp-tag{border-color:var(--blue)!important;color:var(--blue)!important}
body .ty-imp-card h5{margin:1mm 0 .2mm!important;font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .ty-imp-val{display:block!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:700!important;line-height:1.62!important;color:var(--ink)!important}
body .ty-imp-desc{margin:auto 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--muted)!important}

/* —— 2.1 主客定算（ty-suan / ty-sc） —— */
body .ty-suan{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-suan .ty-cap,body .ty-wufu .ty-cap,body .ty-gongs .ty-cap,body .ty-duel .ty-cap,
body .ty-gates .ty-cap,body .ty-cats .ty-cap{grid-column:1/-1!important}
body .ty-sc{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;background:#fff!important}
body .ty-sc.zhu{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .ty-sc.ke{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .ty-sc.ding{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .ty-sc header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-sc header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;color:var(--ink)!important}
body .ty-sc.zhu header b{color:var(--jade-deep)!important}
body .ty-sc.ke header b{color:var(--cinnabar)!important}
body .ty-sc.ding header b{color:var(--fox-deep)!important}
body .ty-sc-num{display:flex!important;align-items:baseline!important;gap:1.6mm!important;padding:1.2mm 0 1mm!important}
body .ty-sc-num b{font-family:var(--serif)!important;font-size:30pt!important;font-weight:700!important;
 line-height:1!important;color:var(--ink)!important}
body .ty-sc.zhu .ty-sc-num b{color:var(--jade-deep)!important}
body .ty-sc.ke .ty-sc-num b{color:var(--cinnabar)!important}
body .ty-sc.ding .ty-sc-num b{color:var(--fox-deep)!important}
body .ty-sc-num em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .ty-sc-row{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:1.8mm!important;
 align-items:baseline!important;padding:1.1mm 0!important;border-top:.5pt dotted var(--line2)!important;
 font-size:7.4pt!important;line-height:1.64!important;color:var(--ink2)!important}
body .ty-sc-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body .ty-sc-row b{color:var(--ink)!important}
body .ty-sc-why{margin:auto 0 0!important;padding-top:1.3mm!important;border-top:.5pt solid var(--line)!important;
 font-size:7.6pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .ty-sc-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;margin-right:1.4mm!important}

/* —— 2.2 三才五福（ty-wufu / ty-wf） —— */
body .ty-wufu{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-wufu.odd .ty-wf:last-child{grid-column:1/-1!important}
body .ty-wf{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .ty-wf:last-child{box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important}
body .ty-wf header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-wf header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;color:var(--ink)!important}
body .ty-wf header span{margin-left:auto!important;font-family:var(--sans)!important;font-size:7pt!important;color:var(--muted)!important}
body .ty-wf-state{padding:1.4mm 0 1mm!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--ink)!important}
body .ty-wf-state b{color:var(--ink)!important}
body .ty-wf-why{margin:auto 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-size:7.4pt!important;line-height:1.68!important;color:var(--muted)!important}
body .ty-wf-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.4mm!important}

/* —— 2.3 八宫旺衰（ty-gongs / ty-gong） —— */
body .ty-gongs{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-gc{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 3.2mm!important;border:0!important;background:#fff!important}
body .ty-gc.wang{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .ty-gc.si{box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important}
body .ty-gc.cur{box-shadow:inset 0 2pt 0 var(--fox-deep)!important;background:var(--fox-wash)!important}
body .ty-gc header{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
 padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-gc header b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .ty-gc.cur header b{color:var(--fox-deep)!important}
body .ty-gc header span{margin-left:auto!important;font-family:var(--sans)!important;font-size:6.4pt!important;color:var(--muted)!important}
body .ty-gc-h{display:flex!important;align-items:baseline!important;gap:2mm!important;padding:1.4mm 0 .8mm!important}
body .ty-gc-h b{font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;
 line-height:1.1!important;color:var(--ink)!important}
body .ty-gc.wang .ty-gc-h b{color:var(--jade-deep)!important}
body .ty-gc.si .ty-gc-h b{color:var(--cinnabar)!important}
body .ty-gc.cur .ty-gc-h b{color:var(--fox-deep)!important}
body .ty-gc-h em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.04em!important;padding:.1mm 1.1mm!important;
 border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;white-space:nowrap!important}
body .ty-gc p{margin:0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-size:7.2pt!important;line-height:1.64!important;color:var(--ink2)!important}

/* —— 5.1 主客评级（ty-duel / ty-dc） —— */
body .ty-duel{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-dc{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3.2mm 4mm!important;border:0!important;background:#fff!important}
body .ty-dc.zhu{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .ty-dc.ke{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .ty-dc header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-dc header b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .ty-dc header em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:10pt!important;font-weight:700!important;padding:.1mm 1.8mm!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important;white-space:nowrap!important}
body .ty-dc.zhu header em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .ty-dc.ke header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .ty-dc-score{display:flex!important;align-items:baseline!important;gap:2mm!important;padding:1.6mm 0 1.2mm!important}
body .ty-dc-score b{font-family:var(--serif)!important;font-size:30pt!important;font-weight:700!important;
 line-height:1!important;color:var(--ink)!important}
body .ty-dc.zhu .ty-dc-score b{color:var(--jade-deep)!important}
body .ty-dc.ke .ty-dc-score b{color:var(--cinnabar)!important}
body .ty-dc-score em{font-style:normal!important;font-family:var(--sans)!important;font-size:8pt!important;color:var(--muted)!important}
body .ty-dc-row{padding:1.3mm 0!important;border-top:.5pt dotted var(--line2)!important;
 font-size:7.6pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .ty-dc-row i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;
 margin-bottom:.2mm!important}
body .ty-dc-row b{color:var(--ink)!important}
body .ty-dc-row:last-child{margin-top:auto!important}

/* —— 5.2 / 5.3 分档论证 / 扣分构成（ty-score / ty-reason / ty-deduct / ty-limit） —— */
body .ty-score,body .ty-reason,body .ty-deduct,body .ty-limit,body .ty-uncertain,
body .ty-stages,body .ty-dims{display:flex!important;flex-direction:column!important}
body .ty-rs-row,body .ty-dd-row,body .ty-lm-row{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:start!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .ty-rs-row:last-child,body .ty-dd-row:last-child,body .ty-lm-row:last-child{border-bottom:0!important}
body .ty-rs-row.ji,body .ty-dd-row.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .ty-rs-row.xiong,body .ty-dd-row.xiong,body .ty-lm-row{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .ty-rs-no,body .ty-dd-no,body .ty-lm-no{font-family:var(--num)!important;font-size:8pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important;padding-top:.6mm!important}
body .ty-rs-b,body .ty-dd-b,body .ty-lm-b{min-width:0!important}
body .ty-rs-k,body .ty-dd-k,body .ty-lm-k{display:block!important;font-family:var(--serif)!important;
 font-size:10pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.55!important;
 margin-bottom:.6mm!important}
body .ty-rs-tag,body .ty-dd-tag,body .ty-lm-tag{display:inline-block!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;
 padding:.05mm 1.2mm!important;margin-right:1.6mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .ty-rs-row.ji .ty-rs-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .ty-lm-tag{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .ty-rs-v,body .ty-dd-v,body .ty-lm-v{margin:0!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}
body .ty-rs-v b,body .ty-dd-v b,body .ty-lm-v b{color:var(--ink)!important}
body .ty-reason-h{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:2.6mm 4mm 1.4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-deep)!important}
body .ty-reason-h b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--ink)!important;line-height:1.5!important}
body .ty-reason-h b::before{content:""!important;flex:0 0 auto!important;width:1.8mm!important;height:1.8mm!important;background:var(--cinnabar)!important}
body .ty-reason-h span{margin-left:auto!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .ty-reason-lead{margin:0!important;padding:1.8mm 4mm!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important}
body .ty-reason-lead b{color:var(--ink)!important}
body .ty-reason-list{display:flex!important;flex-direction:column!important}

/* —— 6.1 七格详判（ty-gates / ty-gate） —— */
body .ty-gates{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-gates.odd .ty-gate:last-child{grid-column:1/-1!important}
body .ty-gate{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .ty-gate.hit{box-shadow:inset 0 2pt 0 var(--cinnabar)!important;background:var(--cin-wash)!important}
body .ty-gate header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-gate header b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;color:var(--ink)!important}
body .ty-gate.hit header b{color:var(--cinnabar)!important}
body .ty-gate header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.1mm 1.2mm!important;
 border:.5pt solid var(--line2)!important;color:var(--faint)!important;white-space:nowrap!important}
body .ty-gate.hit header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .ty-gate-cond{padding:1mm 0!important;font-size:7.2pt!important;line-height:1.62!important;color:var(--muted)!important}
body .ty-gate-cond i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .ty-gate-main{margin:0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink)!important}
body .ty-gate-main b{color:var(--cinnabar)!important}
body .ty-gate-src{margin:auto 0 0!important;padding-top:.8mm!important;font-size:6.8pt!important;line-height:1.6!important;color:var(--faint)!important}
body .ty-gate-src i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;margin-right:1.2mm!important}

/* —— 6.2 主客胜负五维（ty-dims / ty-dim） —— */
body .ty-dim{padding:2.8mm 4mm 3.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .ty-dim:last-child{border-bottom:0!important}
body .ty-dim-h{display:flex!important;align-items:center!important;gap:2mm!important;margin:0 0 1.6mm!important;
 padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;
 font-size:11pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--ink)!important;
 line-height:1.5!important}
body .ty-dim-h::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox-deep)!important}
body .ty-dim .verdict-card{margin:0!important;border:0!important;box-shadow:none!important;background:transparent!important}

/* —— 6.3 分类占断（ty-cats / ty-cat） —— */
body .ty-cats{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-cat{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .ty-cat header{padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-cat header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;color:var(--ink)!important}
body .ty-cat-method{padding:1mm 0!important;font-size:7pt!important;line-height:1.6!important;color:var(--muted)!important}
body .ty-cat-method i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;margin-right:1.2mm!important}
body .ty-cat-concl{margin:0!important;padding-top:1.1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink)!important}
body .ty-cat-why{margin:auto 0 0!important;padding-top:.9mm!important;border-top:.5pt dotted var(--line2)!important;
 font-size:7.4pt!important;line-height:1.68!important;color:var(--muted)!important}
body .ty-cat-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}

/* —— 6.4 事态进度三段（ty-stages / ty-stg） —— */
body .ty-stg-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-stg{display:flex!important;flex-direction:column!important;gap:1.2mm!important;
 min-width:0!important;padding:3.2mm 3.6mm!important;background:#fff!important}
body .ty-stg.current{background:var(--fox-wash)!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .ty-stg header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-stg-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .ty-stg header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important}
body .ty-stg-look{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;
 line-height:1.62!important;color:var(--jade-deep)!important}
body .ty-stg-look em{font-style:normal!important}
body .ty-stg-body{margin:0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important}
body .ty-stg-body b{color:var(--ink)!important}
body .ty-stg-sub{display:block!important;margin-top:1mm!important;padding-top:1mm!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;font-size:7.2pt!important;
 font-weight:400!important;line-height:1.68!important;color:var(--muted)!important}

/* —— 6.5 断法自检 12 问（ty-checks / ty-ck） —— */
body .ty-checks{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0 7mm!important;padding:0 4mm 1.4mm!important;background:#fff!important}
body .ty-checks .ty-cap{grid-column:1/-1!important;margin:0 -4mm 0!important}
body .ty-ck{display:grid!important;grid-template-columns:5mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.8mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
body .ty-ck:nth-last-child(-n+2){border-bottom:0!important}
body .ty-ck-mark{width:2.2mm!important;height:2.2mm!important;border:.6pt solid var(--line2)!important;margin-top:1mm!important}
body .ty-ck.ok .ty-ck-mark{border-color:var(--jade-deep)!important;background:var(--jade-deep)!important}
body .ty-ck-q{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.6!important;color:var(--ink)!important}
body .ty-ck-q i{font-style:normal!important;font-family:var(--num)!important;font-size:6.4pt!important;
 font-weight:600!important;color:var(--fox-deep)!important;margin-right:1.6mm!important}
body .ty-ck-a{margin:.5mm 0 0!important;font-size:7.2pt!important;line-height:1.65!important;color:var(--muted)!important}
body .ty-ck-a i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}

/* —— 8.1 病 → 药（ty-cures / ty-cure） —— */
body .ty-cures{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .ty-cure{display:flex!important;flex-direction:column!important;justify-content:space-between!important;min-width:0!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;background:#fff!important}
body .ty-cure .ty-bing{padding:0 0 1.2mm 2.6mm!important;border-left:2pt solid var(--cinnabar)!important;
 font-size:8pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .ty-cure .ty-bing i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--cinnabar)!important;
 margin-bottom:.2mm!important}
body .ty-cure .ty-arrow{padding:1mm 0 1mm 2.6mm!important;font-family:var(--serif)!important;
 font-size:9pt!important;color:var(--faint)!important}
body .ty-cure .ty-yao{padding:0 0 0 2.6mm!important;border-left:2pt solid var(--jade-deep)!important;
 font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:600!important;
 line-height:1.65!important;color:var(--ink)!important}
body .ty-cure .ty-yao i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--jade-deep)!important;
 margin-bottom:.2mm!important}
body .ty-cure>span{display:block!important;margin-top:1.2mm!important;padding-top:.8mm!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;font-size:6.8pt!important;color:var(--faint)!important}

/* —— 9.1 趋吉 / 9.2 避凶：金标双翼行动盘（.art-board，见 GOLD_UI_CSS；ty-actions / ty-donts 仅作附加根类） —— */
/* —— 9.4 今日可行的一小步：金标 div.step-line（保留 ty-step 根类） —— */
body .step-line.ty-step{display:block!important;margin:3mm 0 5.6mm!important;
 padding:3.4mm 4mm 3.2mm 4.6mm!important;background:var(--fox-wash)!important;
 border:.5pt solid var(--line2)!important;border-left:2.6mm solid var(--fox)!important;
 font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:600!important;
 line-height:1.95!important;letter-spacing:.01em!important;color:var(--ink)!important;
 text-align:justify!important;overflow:visible!important}
body .step-line.ty-step b{font-weight:700!important;color:var(--fox-deep)!important}

/* —— 7.2 不确定存疑清单（ty-uncertain / ty-unc-row） —— */
body .ty-unc-row{display:grid!important;grid-template-columns:30mm minmax(0,1fr)!important;gap:0 4mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .ty-unc-row:last-child{border-bottom:0!important}
body .ty-unc-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--ochre)!important;line-height:1.6!important}
body .ty-unc-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--ochre)!important}
body .ty-unc-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .ty-unc-v b{color:var(--ink)!important}

/* —— 10 风险边界：金标 verdict-card（ty-bound 挂卡上），内嵌「本盘不给」清点面板 —— */
body .verdict-card.ty-bound .vc-body .ty-limit{margin:2.4mm 0 1.4mm!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;background:#fff!important}
body .verdict-card.ty-bound .vc-body .ty-limit .ty-cap{padding:2mm 3mm 1.4mm!important}
body .verdict-card.ty-bound .vc-body .ty-limit .ty-lm-row{padding:2.4mm 3mm!important}

/* —— 卷目：奇数末项拉满，不留半格空槽 —— */
body .art-toc-list > .art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 窄屏：只重排，不隐藏 —— */
@media screen and (max-width:760px){
 body .ty-cap{flex-wrap:wrap!important}
 body .ty-cap span{text-align:left!important}
 body .ty-suan{grid-template-columns:1fr!important}
 body .ty-gongs{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .ty-imp-card{flex:1 1 calc(50% - 1px)!important}
 body .ty-duel,body .ty-gates,body .ty-cats,body .ty-wufu,body .ty-cures,
 body .ty-stg-grid{grid-template-columns:1fr!important}
 body .ty-checks{grid-template-columns:1fr!important;gap:0!important}
 body .ty-lg,body .ty-unc-row{grid-template-columns:1fr!important;gap:1mm!important}
 body .ty-imp-top{flex-direction:column!important;align-items:flex-start!important}
 body figure.pan-card.ty-pan .pan-foot{grid-template-columns:1fr!important}
}
"""


def _cap_node(title, sub):
    return soup_of(
        f'<div class="ty-cap"><b>{esc(title)}</b><span>{esc(sub)}</span></div>')


def _add_cap(el, title, sub):
    if el is None:
        return
    for c in el.find_all(recursive=False):
        if "ty-cap" in (c.get("class") or []):
            return
    node = _cap_node(title, sub)
    if node is not None:
        el.insert(0, node)


def _rename_classes(root, mapping):
    for el in [root] + list(root.find_all(class_=True)):
        cls = el.get("class") or []
        if not cls:
            continue
        new = [mapping.get(c, c) for c in cls]
        if new != cls:
            el["class"] = new


def _pan(soup):
    fig = soup.select_one("figure.pan-card")
    if fig is None:
        return
    cls = list(fig.get("class") or [])
    if "ty-pan" not in cls:
        fig["class"] = cls + ["ty-pan"]
    capel = fig.find("figcaption", class_="pan-cap")
    if capel is not None and "ty-cap" not in (capel.get("class") or []):
        title = txt(capel) or "太乙十六宫"
        capel.clear()
        capel["class"] = ["pan-cap", "ty-cap"]
        b = soup_of(f'<b>{esc(title)}</b>')
        sub = soup_of('<span>十六宫环盘 · 十二支 + 四维 —— 太乙 / 文昌 / 始击 / 计神落宫与七格着色</span>')
        if b is not None:
            capel.append(b)
        if sub is not None:
            capel.append(sub)


def _def_lists(soup):
    """1.1 图例 → ty-legend；7.2 不确定 → ty-uncertain；10.2 bound → ty-bound。"""
    for dl in list(soup.select("div.def-list")):
        dcls = dl.get("class") or []
        if "bound" in dcls:
            sections = []
            for r in dl.select(".def-row"):
                k = txt(r.select_one(".def-k"))
                v_el = r.select_one(".def-v")
                vh = inner(v_el) if v_el is not None else ""
                if not (k or vh):
                    continue
                if k in ("能确定的",):
                    tone, lab = "ok", k
                elif k in ("不能确定的",):
                    tone, lab = "no", k
                else:
                    tone, lab = "dot", (k if k not in ("·", "") else "边界声明")
                sections.append(
                    f'<section class="ty-bd {tone}"><header><b>{esc(lab)}</b></header>'
                    f'<div class="ty-bd-body"><p class="ty-bd-p">{vh}</p></div></section>')
            if not sections:
                continue
            new = soup_of(
                '<div class="ty-bound"><div class="ty-cap"><b>风险边界 · 判断停在哪</b>'
                '<span>能确定的 · 不能确定的 · 边界声明 —— 判断停在哪一层</span></div>'
                + "".join(sections) + '</div>')
            if new is not None:
                dl.replace_with(new)
            continue
        prev = dl.find_previous("h3")
        ptxt = txt(prev) if prev is not None else ""
        rows = []
        for r in dl.select(".def-row"):
            k = txt(r.select_one(".def-k"))
            k_el = r.select_one(".def-k")
            dot = "dot" in ((k_el.get("class") or []) if k_el is not None else [])
            v_el = r.select_one(".def-v")
            vh = inner(v_el) if v_el is not None else ""
            if not (k or vh):
                continue
            rows.append((k, vh, dot or k == "·"))
        if not rows:
            continue
        if "不确定" in ptxt or "7.2" in ptxt:
            ukeys = [k for k, _v, _d in rows if k and k not in ("·", "")]
            usub = ("逐条存疑 —— " + " / ".join(ukeys[:4])) if ukeys else "逐条存疑 —— 流派分歧与释义推断"
            cards = "".join(
                f'<article class="ty-unc-row{" dot" if dot else ""}">'
                f'<span class="ty-unc-k">{esc(k)}</span>'
                f'<p class="ty-unc-v">{vh}</p></article>'
                for k, vh, dot in rows)
            new = soup_of(
                '<div class="ty-uncertain"><div class="ty-cap"><b>不确定 · 流派分歧与释义推断</b>'
                f'<span>{esc(usub)}</span></div>'
                + cards + '</div>')
            if new is not None:
                dl.replace_with(new)
            continue
        # 1.1 读法图例
        cards = []
        for k, vh, _dot in rows:
            cards.append(
                f'<article class="ty-lg"><span class="ty-lg-k">{esc(k)}</span>'
                f'<p class="ty-lg-v">{vh}</p></article>')
        cards.append(
            '<article class="ty-lg"><span class="ty-lg-k">本术要点</span>'
            '<p class="ty-lg-v">先看太乙落宫定君位旺衰，再比主算 / 客算定主客胜负，'
            '最后以七凶格（掩 / 迫 / 关 / 囚 / 击 / 格 / 对）与五将发不发定「眼下能不能动」；'
            '图上每个落宫均可回看盘面影响总表。</p></article>')
        new = soup_of(
            '<div class="ty-legend"><div class="ty-cap"><b>盘图读法</b>'
            '<span>读法 · 符号 · 本术要点 —— 十六宫环盘怎么看</span></div>'
            + "".join(cards) + '</div>')
        if new is not None:
            dl.replace_with(new)


def _impact(soup):
    mapping = {
        "zwi-spectrum": "ty-imp-spec",
        "zwi-spec-top": "ty-imp-top",
        "zwi-bar": "ty-imp-bar",
        "zwi-legend": "ty-imp-legend",
        "zwi-group": "ty-imp-group",
        "zwi-group-h": "ty-imp-gh",
        "zwi-grid": "ty-imp-grid",
        "zwi-card": "ty-imp-card",
        "zwi-no": "ty-imp-no",
        "zwi-tag": "ty-imp-tag",
        "zwi-val": "ty-imp-val",
        "zwi-desc": "ty-imp-desc",
    }
    for imp in list(soup.select(".zw-impact")):
        in_more = imp.find_parent("details", class_="imp-more") is not None
        cls = list(imp.get("class") or [])
        cls = ["ty-impact" if c == "zw-impact" else c for c in cls]
        imp["class"] = cls
        _rename_classes(imp, mapping)
        levels = []
        for sp in imp.select(".ty-imp-legend span"):
            b_el = sp.find("b")
            raw = txt(sp)
            if b_el is not None:
                raw = raw.replace(txt(b_el), "").strip()
            if raw:
                levels.append(raw)
        sub = ("盘面字段逐项分层 —— " + " / ".join(levels)) if levels else "盘面字段逐项分层 —— 逐项列明"
        if in_more:
            _add_cap(imp, "影响权重图谱 · 余项细节", sub)
        else:
            _add_cap(imp, "盘面影响总表 · 影响权重图谱", sub)


def _caps_existing(soup):
    def _uniq(seq):
        out = []
        for x in seq:
            if x and x not in out:
                out.append(x)
        return out

    suan = soup.select_one(".ty-suan")
    if suan is not None:
        names = [txt(x) for x in suan.select(".ty-sc header b") if txt(x)]
        sub = (" · ".join(names) + " —— 数 / 三才 / 阴阳 / 和否 / 意义") if names \
            else "主 · 客 · 定 —— 数 / 三才 / 阴阳 / 和否 / 意义"
        _add_cap(suan, "主客定算 · 三算并观", sub)
    wufu = soup.select_one(".ty-wufu")
    if wufu is not None:
        titles = _uniq([txt(w.select_one("header b")) for w in wufu.select(".ty-wf")])
        sub = (" · ".join(titles[:6]) + " —— 逐项列") if titles else "三才 · 五福 · 阳九百六 —— 逐项列"
        _add_cap(wufu, "三才五福 · 缺哪一才 · 五福在哪", sub)
    duel = soup.select_one(".ty-duel")
    if duel is not None:
        names = [txt(x) for x in duel.select(".ty-dc header b") if txt(x)]
        sub = (" 对 ".join(names[:2]) + " —— 逐项加扣分对照") if names else "主客对照 —— 逐项加扣分对照"
        _add_cap(duel, "主客评级 · 七级对照", sub)
    cats_el = soup.select_one(".ty-cats")
    if cats_el is not None:
        names = [txt(x) for x in cats_el.select(".ty-cat header b") if txt(x)]
        sub = ("、".join(names) + " —— 断法 · 结论 · 白话") if names else "各类各取一问 —— 断法 · 结论 · 白话"
        n = len(names)
        n_cn = "零一二三四五六七八九十"[n] if 0 < n <= 10 else str(n or "")
        _add_cap(cats_el, f"分类占断 · {n_cn}类各取一问" if n else "分类占断 · 各取一问", sub)
    checks_el = soup.select_one(".ty-checks")
    if checks_el is not None:
        n = len(checks_el.select(".ty-ck"))
        ok = len(checks_el.select(".ty-ck.ok"))
        _add_cap(checks_el, f"断法自检 {n} 问 · 逐问过一遍" if n else "断法自检 · 逐问过一遍",
                 f"{n} 问 · 本盘记实 {ok} 项 —— 答「是 / 有」记实心，缺项与分歧照实留白")
    cures = soup.select_one(".ty-cures")
    if cures is not None:
        n = len(cures.select(".ty-cure"))
        _add_cap(cures, "病 → 药 · 对治谱", f"一病一药，先诊后治 —— 共 {n} 组 · 逐组对照")
    # 2.3 八宫旺衰：补签名类 ty-gong，题头副标取旧 tb-cap 原文
    gongs = soup.select_one(".ty-gongs")
    if gongs is not None:
        for gc in gongs.select("article.ty-gc"):
            gcls = list(gc.get("class") or [])
            if "ty-gong" not in gcls:
                gc["class"] = gcls + ["ty-gong"]
        n = len(gongs.select("article.ty-gc"))
        sub = f"旺 · 相 · 胎 · 没 · 死 · 囚 · 休 · 废 —— {n} 宫五行与太乙相关"
        tb = gongs.find_parent("div", class_="tb")
        if tb is not None:
            oldcap = tb.find(class_="tb-cap")
            if oldcap is not None and txt(oldcap):
                sub = txt(oldcap)
        _add_cap(gongs, "八宫旺衰 · 逐宫定气", sub)
    # 6.1 七格详判：动态命中数
    gates = soup.select_one(".ty-gates")
    if gates is not None:
        hits = [txt(g.select_one("header b")) for g in gates.select(".ty-gate.hit")]
        if hits:
            sub = f"逐格判成立 / 不成立 —— 本盘命中 {len(hits)} 格（{' / '.join(hits)}）"
        else:
            sub = "逐格判成立 / 不成立 —— 七格逐一点到"
        _add_cap(gates, "七格详判 · 掩迫关囚击格对", sub)


def _ledger_items(led):
    items = []
    for li in led.select(".art-li"):
        li_cls = li.get("class") or []
        tone = "ji" if "ji" in li_cls else ("xiong" if "xiong" in li_cls else "")
        no = txt(li.select_one(".art-li-no")) or f"{len(items) + 1:02d}"
        k_el = li.select_one(".art-li-k")
        tag = ""
        if k_el is not None:
            tg = k_el.select_one(".art-tag")
            if tg is not None:
                tag = txt(tg)
                tg.decompose()
        title = txt(k_el) if k_el is not None else ""
        v = li.select_one(".art-li-v")
        body = inner(v) if v is not None else ""
        if title or body:
            items.append((tone, no, tag, title, body))
    return items


def _rows(items, prefix, default_tone=""):
    out = []
    for tone, no, tag, title, body in items:
        t = tone or default_tone
        tag_html = f'<em class="{prefix}-tag">{esc(tag)}</em>' if tag else ""
        k_html = f'<b class="{prefix}-k">{esc(title)}</b>' if title else ""
        out.append(
            f'<div class="{prefix}-row {t}"><span class="{prefix}-no">{esc(no)}</span>'
            f'<div class="{prefix}-b">{tag_html}{k_html}'
            f'<p class="{prefix}-v">{body}</p></div></div>')
    return "".join(out)


def _h3_range(soup, kw):
    """返回 (h3, [h3 与下一个 h2/h3 之间的标签兄弟])。"""
    for h3 in soup.select("h3.source-sub"):
        if kw in h3.get_text("", strip=True):
            sibs = []
            for s in h3.next_siblings:
                if getattr(s, "name", None) in ("h2", "h3"):
                    break
                if getattr(s, "name", None):
                    sibs.append(s)
            return h3, sibs
    return None, []


def _score_reasons(soup):
    """5.2 三档论证：grp-label + ledger → ty-score；source-p + ledger → ty-reason；why + ledger → ty-reason。"""
    h3, sibs = _h3_range(soup, "5.2")
    if h3 is None:
        return
    grp = None
    p_up = None
    why_el = None
    leds = []
    for s in sibs:
        cls = s.get("class") or []
        if "grp-label" in cls:
            grp = s
        elif s.name == "p" and "source-p" in cls:
            p_up = s
        elif "why" in cls:
            why_el = s
        elif "art-ledger" in cls:
            leds.append(s)
    if len(leds) < 3:
        return
    led0, led1, led2 = leds[0], leds[1], leds[2]
    # ① 为什么是 66（中上）→ ty-score
    items0 = _ledger_items(led0)
    if items0:
        title = txt(grp) if grp is not None else "为什么是 66（中上）"
        ji = sum(1 for it in items0 if it[0] == "ji")
        xiong = sum(1 for it in items0 if it[0] == "xiong")
        sub = f"得分构成 —— {ji} 项加分 · {xiong} 项扣分 · 逐条对照"
        new0 = soup_of(
            f'<div class="ty-score"><div class="ty-cap"><b>{esc(title)} · 得分构成</b>'
            f'<span>{esc(sub)}</span></div>{_rows(items0, "ty-rs")}</div>')
        if new0 is not None:
            led0.replace_with(new0)
            if grp is not None:
                grp.decompose()
    # ② 为什么不是 上吉（>80）→ ty-reason
    items1 = _ledger_items(led1)
    if items1:
        title = "为什么不是 上吉（>80）"
        lead_html = ""
        if p_up is not None:
            b = p_up.find("b")
            if b is not None:
                bt = txt(b)
                if bt:
                    title = bt
                b.decompose()
            lead_html = inner(p_up).strip()
            lead_html = re.sub(r"^\s*[：:，,。；;\-—]+\s*", "", lead_html)
        new1 = soup_of(
            f'<div class="ty-reason xiong"><div class="ty-reason-h"><b>{esc(title)}</b>'
            f'<span>上档对照 · 差在哪</span></div>'
            f'{f"<p class=ty-reason-lead>{lead_html}</p>" if lead_html else ""}'
            f'<div class="ty-reason-list">{_rows(items1, "ty-rs")}</div></div>')
        if new1 is not None:
            led1.replace_with(new1)
            if p_up is not None:
                p_up.decompose()
    # ③ 为什么不是 中平（45–55）→ ty-reason
    items2 = _ledger_items(led2)
    if items2:
        title = "为什么不是 中平（45–55）"
        lead_html = ""
        if why_el is not None:
            b = why_el.find("b")
            if b is not None and txt(b):
                title = txt(b)
            p = why_el.find("p")
            if p is not None:
                lead_html = inner(p)
                lead_html = re.sub(r"^\s*[：:，,。；;\-—]+\s*", "", lead_html)
        new2 = soup_of(
            f'<div class="ty-reason ji"><div class="ty-reason-h"><b>{esc(title)}</b>'
            f'<span>下档对照 · 凭什么兜住底</span></div>'
            f'{f"<p class=ty-reason-lead>{lead_html}</p>" if lead_html else ""}'
            f'<div class="ty-reason-list">{_rows(items2, "ty-rs")}</div></div>')
        if new2 is not None:
            led2.replace_with(new2)
            if why_el is not None:
                why_el.decompose()


def _ledgers_rest(soup):
    for led in list(soup.select(".art-ledger")):
        classes = led.get("class") or []
        items = _ledger_items(led)
        if not items:
            continue
        if "art-ledger--conditions" in classes:
            n = len(items)
            new = soup_of(
                '<div class="ty-limit"><div class="ty-cap"><b>本盘不给 · 边界清点</b>'
                f'<span>盘面只到哪 —— {n} 条「不给」，逐条列明</span></div>'
                + _rows(items, "ty-lm") + '</div>')
            if new is not None:
                led.replace_with(new)
        else:
            prev = led.find_previous("h3")
            title = "扣分构成 · 失分逐条"
            if prev is not None:
                ht = prev.select_one(".h3-t")
                hs = prev.select_one(".h3-s")
                pt = txt(ht) if ht is not None else re.sub(r"^\s*\d+(?:\.\d+)?\s*", "", txt(prev)).strip()
                grade = txt(hs) if hs is not None else ""
                m = re.search(r"(主方|客方)\s*为什么是\s*(.+)$", pt)
                if m:
                    tail = m.group(2).strip()
                    if grade and grade not in tail:
                        tail = f"{tail}（{grade}）"
                    title = f"{m.group(1)} {tail} · 扣分构成"
                elif pt:
                    title = pt + ((f"（{grade}）" if grade else "") + " · 扣分构成")
            n = len(items)
            new = soup_of(
                f'<div class="ty-deduct"><div class="ty-cap"><b>{esc(title)}</b>'
                f'<span>逐条扣分 —— 共 {n} 项 · 失分构成</span></div>'
                + _rows(items, "ty-dd", default_tone="xiong") + '</div>')
            if new is not None:
                led.replace_with(new)


def _dims(soup):
    """6.2 模块乙：五组 h4 + verdict-card 收进 ty-dims，保留 verdict-card 原卡。"""
    h3, sibs = _h3_range(soup, "模块 乙")
    if h3 is None:
        return
    pairs = []
    cur_h4 = None
    first = None
    for s in sibs:
        cls = s.get("class") or []
        if s.name == "h4":
            cur_h4 = s
            if first is None:
                first = s
        elif s.name == "article" and "verdict-card" in cls and cur_h4 is not None:
            pairs.append((cur_h4, s))
            cur_h4 = None
    if not pairs:
        return
    titles = []
    for h4, _vc in pairs:
        raw = txt(h4)
        m = re.match(r"^\s*维度\s*(\d+)\s*[·:：\-—]?\s*(.*)$", raw)
        t = (m.group(2) or raw).strip() if m else raw.strip()
        short = re.sub(r"（.*?）|\(.*?\)", "", t).strip() or t
        titles.append(short)
    sub = ("主张 · 依据 · 确信度 —— " + " / ".join(titles[:6])) if titles else "主张 · 依据 · 确信度"
    cont = soup_of('<div class="ty-dims"></div>')
    if cont is None:
        return
    cont.append(_cap_node("主客胜负 · 五维五件套", sub))
    first.insert_before(cont)
    for i, (h4, vc) in enumerate(pairs, 1):
        dim = soup_of('<article class="ty-dim"></article>')
        if dim is None:
            continue
        raw = txt(h4)
        m = re.match(r"^\s*维度\s*(\d+)\s*[·:：\-—]?\s*(.*)$", raw)
        kick = f"维度 {m.group(1)}" if m else ""
        title = (m.group(2) or "").strip() if m else raw
        h4.clear()
        h4["class"] = ["source-sub2", "ty-dim-h"]
        h4.append(soup_of(f'<span class="ty-dim-no">{i:02d}</span>'))
        if kick:
            h4.append(soup_of(f'<span class="ty-dim-kick">{esc(kick)}</span>'))
        if title:
            h4.append(soup_of(f'<b class="ty-dim-title">{esc(title)}</b>'))
        dim.append(h4.extract())
        dim.append(vc.extract())
        cont.append(dim)


def _stages(soup):
    for st in list(soup.select(".at-stages")):
        cards = []
        for i, a in enumerate(st.select(".ats"), 1):
            k = txt(a.select_one(".ats-k"))
            b_el = a.select_one(".ats-b")
            combo = inner(b_el) if b_el is not None else ""
            p_el = a.select_one("p")
            body = inner(p_el).replace("ats-sub", "ty-stg-sub") if p_el is not None else ""
            cur = " current" if "现在" in k else ""
            cards.append(
                f'<article class="ty-stg{cur}"><header><span class="ty-stg-no">{i:02d}</span>'
                f'<b>{esc(k)}</b></header>'
                f'{f"<div class=ty-stg-look>{combo}</div>" if combo.strip() else ""}'
                f'<p class="ty-stg-body">{body}</p></article>')
        if not cards:
            continue
        new = soup_of(
            '<div class="ty-stages"><div class="ty-cap"><b>事态进度三段 · 已发生 / 现在 / 将发生</b>'
            '<span>看什么 · 结论 · 白话 —— 按时间轴拆开</span></div>'
            f'<div class="ty-stg-grid">{"".join(cards)}</div></div>')
        if new is not None:
            st.replace_with(new)


def _note(html):
    """依据注：保留原文，前缀「据 ·」标签。"""
    s = re.sub(r"<i>\s*据\s*</i>", "", html or "").strip()
    s = re.sub(r"^[+/／\s·•]+", "", s).strip()
    if not s:
        return ""
    return f"<b>据</b> · {s}"


def _actions(soup):
    """9.1 趋吉：金标双翼行动盘（保留 ty-actions 根类）。"""
    for act in list(soup.select(".at-actions")):
        items = []
        for it in act.select(".ata-item"):
            k_el = it.select_one(".ata-k")
            k = inner(k_el) if k_el is not None else ""
            b_el = it.select_one(".ata-b")
            main_html = ""
            why_html = ""
            if b_el is not None:
                m = b_el.select_one(".ata-main")
                if m is not None:
                    main_html = inner(m)
                w = b_el.select_one(".ata-why")
                if w is not None:
                    why_html = inner(w)
            if not (k or main_html):
                continue
            items.append({"title": k, "body": main_html, "note": _note(why_html)})
        if not items:
            continue
        html = board_html("ty-actions", "ji", "趋吉",
                          "宜做与宜守 · 取主胜之势 / 取三门具之机 / 方位 / 修内",
                          items)
        new = soup_of(html) if html else None
        if new is not None:
            act.replace_with(new)


def _avoid(soup):
    """9.2 避凶：金标双翼避凶盘（保留 ty-donts 根类）。"""
    for donts in list(soup.select("div.ty-donts")):
        if "art-board" in (donts.get("class") or []):
            continue
        items = []
        for a in donts.select("article.ty-dr"):
            k_el = a.select_one(".ty-dr-k")
            p_el = a.select_one(".ty-dr-p")
            e_el = a.select_one(".ty-dr-em")
            title = inner(k_el) if k_el is not None else ""
            body_html = inner(p_el) if p_el is not None else ""
            note = _note(inner(e_el)) if e_el is not None else ""
            if title or body_html:
                items.append({"title": title, "body": body_html, "note": note})
        if not items:
            continue
        html = board_html("ty-donts", "bi", "避凶",
                          "五忌 · 勿抢跑 · 勿硬拼 · 勿外冲 · 忌硬扛 · 注意灾异",
                          items)
        new = soup_of(html) if html else None
        if new is not None:
            donts.replace_with(new)


def _summary(soup):
    """9.3 白话总结：从报告已有「白话 / 一句话盘面解读 / 结论总结」原文聚合，不编造。"""
    h2 = None
    for h in soup.select("h2"):
        t_el = h.select_one(".h2-t")
        if (txt(t_el) if t_el is not None else txt(h)) == "趋吉避凶":
            h2 = h
            break
    if h2 is None:
        return
    step_h3 = None
    has_summary = False
    n = h2.find_next_sibling()
    while n is not None and n.name != "h2":
        cls = n.get("class") or []
        if n.name == "section" and "bh-summary" in cls:
            has_summary = True
        if n.name == "h3" and "今日可行的一小步" in txt(n):
            step_h3 = n
        n = n.find_next_sibling()
    if step_h3 is not None:
        num_el = step_h3.select_one(".h3-n")
        if num_el is not None:
            num_el.string = "9.4"
    if has_summary:
        return
    # 5.3 / 8.3 两段「白话」原文
    bai = []
    for p in soup.select("p.source-p.point"):
        lab = p.select_one(".p-label")
        if lab is None or txt(lab) != "白话":
            continue
        vh = "".join(str(c) for c in p.contents if c is not lab).strip()
        if vh:
            bai.append(vh)
    lead = bai[0] if bai else ""
    items = list(bai[1:])
    # 2.4 一句话盘面解读
    for h3 in soup.select("h3.source-sub"):
        if "一句话盘面解读" not in txt(h3):
            continue
        sib = h3.find_next_sibling()
        while sib is not None and sib.name not in ("h2", "h3"):
            if sib.name == "p" and inner(sib).strip():
                items.append(inner(sib))
                break
            sib = sib.find_next_sibling()
        break
    # 结论总结 · 一句话主断
    fv = soup.select_one(".final-verdict .fv-main")
    if fv is not None and inner(fv).strip():
        items.append(inner(fv))
    if not lead and items:
        lead = items.pop(0)
    if not (lead or items):
        return
    sec = soup_of(summary_html("9.3", lead, items[:3]))
    if sec is None:
        return
    if step_h3 is not None:
        step_h3.insert_before(sec)
    else:
        boards = h2.find_next_siblings(class_="art-board--bi")
        if boards:
            boards[-1].insert_after(sec)
        else:
            h2.insert_after(sec)


def _step(soup):
    """9.4 今日可行的一小步：统一为 div.step-line（保留 ty-step 根类与原文）。"""
    for sl in list(soup.select("div.step-line, div.ty-step")):
        p = sl.select_one(".ty-step-body")
        body = inner(p) if p is not None else inner(sl)
        if not body:
            continue
        new = soup_of(f'<div class="step-line ty-step">{body}</div>')
        if new is not None:
            sl.replace_with(new)


def _bound(soup):
    """H2 风险边界：合并 10.1 / 10.2 / 10.4 → 金标 verdict-card（root 保留 ty-bound）+ art-note-line。"""
    h2 = None
    for h in soup.select("h2"):
        t_el = h.select_one(".h2-t")
        if (txt(t_el) if t_el is not None else txt(h)) == "风险边界":
            h2 = h
            break
    if h2 is None:
        return
    if h2.find_next_sibling("article", class_="verdict-card") is not None:
        return
    for sub in h2.select(".h2-sub"):
        sub.decompose()
    sibs = []
    s = h2.find_next_sibling()
    while s is not None and s.name != "h2":
        sibs.append(s)
        s = s.find_next_sibling()
    if not sibs:
        return
    entries = []
    disclaimer = ""
    limit_node = None
    for x in sibs:
        cls = x.get("class") or []
        if x.name == "blockquote":
            disclaimer = inner(x)
            continue
        if x.name == "h3":
            continue
        if x.name == "div" and "ty-limit" in cls:
            limit_node = x.extract()
            continue
        if x.name == "div" and "ty-bound" in cls:
            cb = x.select_one(".ty-cap b")
            cs = x.select_one(".ty-cap span")
            clab = txt(cb).split("·")[-1].strip() if cb is not None else "判断停在哪"
            ctext = txt(cs)
            if ctext:
                entries.append({"label": clab or "判断停在哪",
                                "text": esc(ctext), "key": "default"})
            for sec in x.select("section.ty-bd"):
                hb = sec.find("header")
                lab = txt(hb).strip() if hb is not None else ""
                p = sec.select_one(".ty-bd-p")
                vh = inner(p).strip() if p is not None else ""
                if not (lab or vh):
                    continue
                if lab:
                    key = "landing" if lab == "能确定的" else "counter"
                    entries.append({"label": lab, "text": vh, "key": key})
                else:
                    entries.append({"text": vh})
            continue
        if x.name == "p" and "source-p" in cls:
            lab_el = x.select_one(".p-label")
            label = txt(lab_el) if lab_el is not None else ""
            vh = "".join(str(c) for c in x.contents if c is not lab_el).strip()
            if not vh:
                continue
            if label in ("以上只到", "本盘边界"):
                entries.insert(0, {"label": "本盘边界",
                                   "text": f"以上只到：{vh}", "key": "landing"})
            elif label:
                entries.append({"label": label, "text": vh, "key": "counter"})
            else:
                entries.append({"text": vh})
            continue
        vh = inner(x).strip()
        if vh:
            entries.append({"text": vh})
    if not (entries or disclaimer):
        return
    nodes = frag(risk_html(entries, root_cls="ty-bound",
                           disclaimer=disclaimer, head="逐句落到本盘"))
    art = next((n for n in nodes if getattr(n, "name", None) == "article"), None)
    if art is not None and limit_node is not None:
        body = art.select_one(".vc-body")
        if body is not None:
            first = body.find(recursive=False)
            if first is not None:
                first.insert_after(limit_node)
            else:
                body.append(limit_node)
    first = sibs[0]
    for node in nodes:
        first.insert_before(node)
    for x in sibs:
        if x is limit_node:
            continue
        x.decompose()


def _unwrap_tb(soup):
    for tb in list(soup.select("div.tb")):
        kids = [k for k in tb.children if getattr(k, "name", None)]
        if not kids:
            tb.decompose()
            continue

        def _ok(k):
            cls = [str(c) for c in (k.get("class") or [])]
            if any(c in ("tbl-cap", "tb-cap") for c in cls):
                return True
            return any(c.startswith(("ty-", "at-", "art-", "fs-", "qz-", "qm-", "mh-", "lj-", "ly-", "bz-"))
                       for c in cls)

        if all(_ok(k) for k in kids):
            for k in list(kids):
                if any(c in ("tbl-cap", "tb-cap") for c in (k.get("class") or [])):
                    k.decompose()
                    continue
                tb.insert_before(k.extract())
            tb.decompose()


def polish(soup):
    """太乙神数 v2：专属图鉴统一题头与重排，接管 def-list / art-ledger / at-stages / at-actions / zw-impact / tb 旧壳。"""
    _pan(soup)
    _def_lists(soup)
    _impact(soup)
    _caps_existing(soup)
    _score_reasons(soup)
    _ledgers_rest(soup)
    _dims(soup)
    _stages(soup)
    _actions(soup)
    _avoid(soup)
    _summary(soup)
    _step(soup)
    _bound(soup)
    _unwrap_tb(soup)


# ===== R3_DESIGN_PATCH_20261217：第三轮设计整改（8.1 病→药 四组对治） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第三轮：8.1 病 → 药 · 四组对治 =====
   题头独占整行；4 组对治 2×2 细线牙版铺满（不再有题头占格导致的错位空格）；
   病 = 朱砂方章，药 = 青玉方章，中缝为「↓ 药」点线轴。 */
body .ty-cures{
  display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;padding:0!important;margin:3mm 0 5.6mm!important;
  background:var(--line)!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .ty-cures>.ty-cap{grid-column:1/-1!important;margin:0!important;background:#FCFBF8!important}
body .ty-cure{display:flex!important;flex-direction:column!important;gap:1.6mm!important;min-width:0;padding:3.6mm 4mm 3.2mm!important;background:#fff!important}
body .ty-cure .ty-bing,body .ty-cure .ty-yao{
  display:flex!important;align-items:flex-start!important;gap:2.6mm!important;
  font-family:var(--serif)!important;font-size:9.4pt!important;line-height:1.74!important;color:var(--ink)!important}
body .ty-cure .ty-yao{color:var(--ink2)!important}
body .ty-cure .ty-bing i,body .ty-cure .ty-yao i{
  flex:0 0 auto;display:inline-grid!important;place-items:center!important;
  width:6.6mm!important;height:6.6mm!important;margin-top:.5mm;font-style:normal!important;
  font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;line-height:1!important}
body .ty-cure .ty-bing i{border:1pt solid var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .ty-cure .ty-yao i{border:1pt solid var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .ty-cure .ty-arrow{display:flex!important;align-items:center!important;gap:2.2mm!important;
  font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;letter-spacing:.14em!important;color:var(--fox-deep)!important}
body .ty-cure .ty-arrow::before{content:"";flex:0 0 auto;width:8.6mm;height:0;border-top:.5pt dotted var(--line2)}
body .ty-cure .ty-arrow::after{content:"";flex:1 1 auto;height:0;border-top:.5pt dotted var(--line2)}
body .ty-cure .ty-cure-note{display:inline-block!important;align-self:flex-start;margin-top:.2mm;
  font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;
  letter-spacing:.1em!important;color:var(--faint)!important;padding:.15mm 1.4mm!important;border:.5pt solid var(--line2)!important}
@media (max-width:760px){ body .ty-cures{grid-template-columns:1fr!important} }
"""

_r3_prev_polish = polish


def _r3_polish(soup):
    """把第 3 组里散落的「/ 断法规则」收成小签（保留文字，不丢内容）。"""
    for cure in soup.select(".ty-cures .ty-cure"):
        for sp in cure.find_all("span", recursive=False):
            if "断法规则" in txt(sp):
                sp.name = "em"
                sp["class"] = ["ty-cure-note"]
                sp.string = "断法规则"


def polish(soup):
    _r3_prev_polish(soup)
    _r3_polish(soup)


# ===== R4_DESIGN_PATCH_20261217：第四轮设计整改（8.1 病→药：朱/青方章药方笺） =====
CSS_V2 = CSS_V2 + r"""
/* ===== 第四轮：8.1 病 → 药 · 四组对治（药方笺） =====
   题头整行；四组 2×2；病行朱砂浅底 + 实心朱方章，药行青玉浅底 + 实心青方章；
   中缝点线轴悬「↓ 药」；每笺右上 01–04 编号，断法规则收成右下小签，四笺等高。 */
body .ty-cap{flex-wrap:nowrap!important}
body .ty-cap b{flex:0 0 auto!important;white-space:nowrap!important}
body .ty-cap span{flex:1 1 auto!important;min-width:0!important}
body .ty-cures{counter-reset:tycure!important}
body .ty-cures>.ty-cure{
  counter-increment:tycure!important;position:relative!important;display:flex!important;flex-direction:column!important;
  gap:2.2mm!important;padding:4mm 4.4mm 4.2mm!important;background:#fff!important;min-width:0!important}
body .ty-cures>.ty-cure::before{
  content:"0" counter(tycure);position:absolute;right:4.2mm;top:2.8mm;
  font-family:var(--num);font-size:7pt;font-weight:700;letter-spacing:.08em;color:var(--faint);line-height:1.4}
body .ty-cure .ty-bing,body .ty-cure .ty-yao{
  display:flex!important;align-items:flex-start!important;gap:2.8mm!important;min-width:0!important;
  padding:2.4mm 3mm 2.4mm 2.6mm!important;border:0!important;border-left:0!important;
  font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:600!important;
  line-height:1.76!important;color:var(--ink)!important;background:var(--cin-wash)!important}
body .ty-cure .ty-yao{background:var(--jade-wash)!important;color:var(--ink2)!important}
body .ty-cure .ty-bing i,body .ty-cure .ty-yao i{
  flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
  width:6.4mm!important;height:6.4mm!important;margin-top:.45mm!important;padding:0!important;
  font-style:normal!important;font-family:var(--serif)!important;font-size:8.6pt!important;
  font-weight:800!important;line-height:1!important;color:#fff!important;border:0!important}
body .ty-cure .ty-bing i{background:var(--cinnabar)!important}
body .ty-cure .ty-yao i{background:var(--jade-deep)!important}
body .ty-cure .ty-arrow{
  display:flex!important;align-items:center!important;justify-content:center!important;gap:2.4mm!important;
  padding:0 3mm!important;font-family:var(--sans)!important;font-size:6.4pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1!important}
body .ty-cure .ty-arrow::before,body .ty-cure .ty-arrow::after{content:"";flex:1 1 auto;height:0;border-top:.5pt dotted var(--line2)}
body .ty-cure .ty-arrow::before{flex:0 0 10mm}
body .ty-cure .ty-cure-note{
  position:absolute!important;right:4.2mm!important;bottom:3.8mm!important;margin:0!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.12em!important;color:var(--fox-deep)!important;
  padding:.2mm 1.6mm!important;border:.5pt solid var(--fox-deep)!important;background:#fff!important}
"""


# ===== v3 典藏重设计（2026-12-20）：十六宫纸本罗盘 + 墨印题头 =====
_TY_V3_SEAL = {
    "ty-legend": "读", "ty-impact": "表", "ty-suan": "算", "ty-wufu": "福",
    "ty-gongs": "宫", "ty-duel": "评", "ty-score": "分", "ty-reason": "辨",
    "ty-deduct": "扣", "ty-gates": "格", "ty-dims": "维", "ty-cats": "类",
    "ty-stages": "段", "ty-checks": "检", "ty-cures": "药", "ty-uncertain": "疑",
    "ty-limit": "界", "ty-gloss": "词", "ty-bound": "界",
}
_TY_V3_MK = {"太乙": ("乙", "fox"), "文昌": ("昌", "jade"), "始击": ("击", "cin"),
             "计神": ("计", "ochre"), "天乙": ("贵", "ink"),
             "掩": ("掩", "cin"), "囚": ("囚", "cin"), "关": ("关", "cin"),
             "迫": ("迫", "cin"), "击": ("击", "cin"), "格": ("格", "cin"),
             "对": ("对", "cin")}


def _ty_v3_caps(soup):
    """统一墨方印题头（跳过盘图自身题头，盘图在 _ty_v3_pan 内重建）。"""
    for el in list(soup.select(".ty-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _TY_V3_SEAL:
                    seal = _TY_V3_SEAL[c]
                    break
        if not seal:
            bt = el.find("b")
            t = txt(bt) if bt is not None else ""
            seal = t[:1] or "乙"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _ty_split_marks(line):
    parts = [x.strip() for x in re.split(r"(?=[○●▲★△⊗])", line or "") if x.strip()]
    out = []
    for p in parts:
        sym = p[0]
        body = p[1:].strip()
        if not body:
            continue
        out.append((sym, body))
    return out


def _ty_v3_pan(soup):
    """1.1 十六宫盘图 → 纸本罗盘：外圈十六宫 + 中宫盘眼（三算）+ 右侧神煞落宫谱。"""
    fig = soup.select_one("figure.pan-card.ty-pan")
    if fig is None or fig.get("data-tyv3") == "1":
        return
    cells = fig.select(".rn-cell")
    if len(cells) < 16:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "太乙十六宫"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    foot = [txt(x) for x in fig.select(".pan-foot span") if txt(x)]
    all_foot = " ｜ ".join(foot)

    # 三算
    tri = []
    for m in re.finditer(r"(主算|客算|定算)\s*(\d+)\s*[（(]([^）)]*)[）)]", all_foot):
        tri.append((m.group(1), m.group(2), m.group(3).strip()))
    # 局式 / 计式 / 积年法
    meta = []
    for k, pat in (("局式", r"局式[：:]\s*(\S+)"), ("计式", r"计式[：:]\s*(\S+)"),
                   ("积年法", r"积年法[：:]\s*([^\s｜]+)")):
        m = re.search(pat, all_foot)
        if m:
            meta.append((k, m.group(1)))
    # 读法 / 符号
    read = next((re.sub(r"^\s*读法\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*读法\s*[：:]", x)), "")
    symbol = next((re.sub(r"^\s*符号\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*符号\s*[：:]", x)), "")
    # 神煞落宫（前两行）
    marks = []
    for x in foot:
        if re.match(r"^\s*[○●▲★△⊗]", x):
            marks.extend(_ty_split_marks(x))

    grid_html = []
    for cell in cells:
        name = txt(cell.find("b"))
        st = cell.get("style") or ""
        mr = re.search(r"--r:(\d+)", st)
        mc = re.search(r"--c:(\d+)", st)
        rr = mr.group(1) if mr else "1"
        cc = mc.group(1) if mc else "1"
        cls = cell.get("class") or []
        corner = " corner" if "corner" in cls else ""
        mks = [txt(e) for e in cell.select("em") if txt(e)]
        hot = " hot" if mks else ""
        mk_html = []
        for m in mks:
            ch, tone = "◇", "ochre"
            for key, val in _TY_V3_MK.items():
                if key in m:
                    ch, tone = val
                    break
            mk_html.append(f'<span class="tyv-mk tyv-mk--{tone}"><i>{esc(ch)}</i>{esc(m)}</span>')
        grid_html.append(
            f'<div class="tyv-cell{corner}{hot}" style="--r:{rr};--c:{cc}">'
            f'<b class="tyv-br">{esc(name)}</b>'
            + (f'<div class="tyv-mks">{"".join(mk_html)}</div>' if mk_html else "")
            + '</div>')

    kpi_html = "".join(
        f'<div class="tyv-ck{" zhu" if k == "主算" else (" ke" if k == "客算" else " ding")}">'
        f'<i>{esc(k)}</i><b>{esc(v)}</b><em>{esc(d)}</em></div>'
        for k, v, d in tri[:3])
    meta_line = " · ".join(v for _, v in meta) if meta else ""
    core = (
        '<div class="tyv-core">'
        f'<i class="xv-seal xv-seal--fox tyv-core-seal">乙</i>'
        '<span class="tyv-core-cap">太 乙 十 六 宫</span>'
        f'<b class="tyv-core-name">{esc(title)}</b>'
        '<i class="tyv-core-rule"></i>'
        + (f'<span class="tyv-core-sub">{esc(meta_line)}</span>' if meta_line else "")
        + (f'<div class="tyv-ckpis">{kpi_html}</div>' if kpi_html else "")
        + '</div>')

    # 右侧落宫谱
    lg_html = []
    for sym, body in marks[:9]:
        ch, tone = "·", "ink"
        head = body.split(" ")[0]
        for key, val in _TY_V3_MK.items():
            if body.startswith(key):
                ch, tone, head = val[0], val[1], key
                break
        rest = body[len(head):].strip() or "—"
        lg_html.append(
            f'<div class="tyv-lg tyv-lg--{tone}"><i>{esc(ch)}</i>'
            f'<b>{esc(head)}</b><span>{esc(rest)}</span></div>')
    side = ('<aside class="tyv-side">'
            '<div class="tyv-sh"><b>神煞落宫</b><span>太乙监将 · 主客五将</span></div>'
            + (f'<div class="tyv-lgs">{"".join(lg_html)}</div>' if lg_html else "")
            + '</aside>')

    foot_items = []
    if read:
        foot_items.append(("读法", read))
    if symbol:
        foot_items.append(("符号", symbol))
    if meta:
        foot_items.append(("局式", " · ".join(f"{k} {v}" for k, v in meta)))
    foot_html = xv_foot(foot_items)

    new = soup_of(
        '<figure class="pan-card pn-ring ty-pan tyv-pan" data-tyv3="1">'
        f'<figcaption class="pan-cap ty-cap xv-cap"><b>{xv_seal("盘", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        f'<div class="tyv-body"><div class="tyv-plate"><div class="tyv-grid">'
        + "".join(grid_html) + core + '</div></div>' + side + '</div>'
        + foot_html + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _ty_v3(soup):
    _ty_v3_pan(soup)
    _ty_v3_caps(soup)


_ty_v3_prev_polish = polish


def polish(soup):
    _ty_v3_prev_polish(soup)
    _ty_v3(soup)
    _ty_v4(soup)
    _ty_v5(soup)


CSS_TY_V3 = r"""
/* ===== 13 太乙神数 v3 典藏重设计：十六宫纸本罗盘 + 墨印题头 ===== */
body figure.pan-card.tyv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .tyv-body{display:grid!important;grid-template-columns:minmax(0,1.42fr) minmax(0,.58fr)!important;
  gap:0!important;align-items:stretch!important;border-bottom:.5pt solid var(--line2)!important}
body .tyv-plate{min-width:0!important;padding:4mm 4.4mm 4mm!important;background:#FCFBF8!important}
body .tyv-grid{position:relative!important;display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;
  grid-template-rows:repeat(5,minmax(15mm,auto))!important;gap:1px!important;background:var(--line2)!important;
  border:.6pt solid var(--ink)!important;border-radius:0!important;overflow:hidden!important}
body .tyv-cell{grid-row:var(--r)!important;grid-column:var(--c)!important;position:relative!important;
  display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;
  gap:.8mm!important;min-width:0!important;min-height:15mm!important;padding:1.6mm 1mm!important;
  background:#fff!important;border:0!important;overflow:hidden!important}
body .tyv-cell::before{content:"";position:absolute!important;left:0!important;right:0!important;top:0!important;
  height:1.6pt!important;background:transparent!important}
body .tyv-cell.corner{background:#F8F5EE!important}
body .tyv-cell.hot{background:#FFFCF7!important}
body .tyv-cell.hot::before{background:var(--fox-deep)!important}
body .tyv-cell.corner.hot::before{background:var(--cinnabar)!important}
body .tyv-br{position:relative!important;z-index:1!important;font-family:var(--serif)!important;
  font-size:14pt!important;font-weight:800!important;line-height:1.1!important;color:var(--ink)!important;
  letter-spacing:.02em!important}
body .tyv-cell.corner .tyv-br{font-size:11.6pt!important;color:var(--fox-deep)!important;letter-spacing:.08em!important}
body .tyv-cell.hot .tyv-br{color:var(--fox-deep)!important}
body .tyv-mks{position:relative!important;z-index:1!important;display:flex!important;flex-direction:column!important;
  align-items:center!important;gap:.5mm!important;width:100%!important}
body .tyv-mk{display:inline-flex!important;align-items:center!important;gap:1mm!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.04em!important;line-height:1.4!important;color:var(--ink2)!important;
  white-space:nowrap!important}
body .tyv-mk i{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:4mm!important;height:4mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:6.2pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;
  background:var(--ink)!important}
body .tyv-mk--fox i{background:var(--fox-deep)!important}
body .tyv-mk--jade i{background:var(--jade-deep)!important}
body .tyv-mk--cin i{background:var(--cinnabar)!important}
body .tyv-mk--ochre i{background:var(--ochre)!important}
body .tyv-core{grid-row:2 / span 3!important;grid-column:2 / span 3!important;position:relative!important;
  display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;
  gap:1.4mm!important;min-width:0!important;padding:4mm 4.4mm!important;background:#FCF9F2!important;text-align:center!important}
body .tyv-core::before{content:""!important;position:absolute!important;inset:1.6mm!important;
  border:.5pt solid var(--line2)!important;pointer-events:none!important}
body .tyv-core-seal{width:8mm!important;height:8mm!important;font-size:11pt!important;transform:rotate(-3deg)!important}
body .tyv-core-cap{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.38em!important;text-indent:.38em!important;color:var(--muted)!important;line-height:1.4!important}
body .tyv-core-name{font-family:var(--serif)!important;font-size:16pt!important;font-weight:800!important;
  letter-spacing:.06em!important;line-height:1.2!important;color:var(--ink)!important}
body .tyv-core-rule{display:block!important;width:18mm!important;height:0!important;
  border-top:.5pt solid var(--line2)!important}
body .tyv-core-sub{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
  color:var(--muted)!important;line-height:1.5!important}
body .tyv-ckpis{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;
  width:100%!important;margin-top:1mm!important;background:var(--line2)!important;border:.5pt solid var(--line2)!important}
body .tyv-ck{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.4mm!important;
  min-width:0!important;padding:1.8mm 1mm!important;background:#fff!important}
body .tyv-ck i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body .tyv-ck b{font-family:var(--num)!important;font-size:15pt!important;font-weight:800!important;
  line-height:1.15!important;color:var(--ink)!important}
body .tyv-ck em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;
  font-weight:700!important;line-height:1.35!important;color:var(--muted)!important;overflow-wrap:anywhere!important}
body .tyv-ck.zhu b{color:var(--fox-deep)!important}
body .tyv-ck.ke b{color:var(--cinnabar)!important}
body .tyv-ck.ding b{color:var(--jade-deep)!important}
body .tyv-side{min-width:0!important;display:flex!important;flex-direction:column!important;
  border-left:.5pt solid var(--line2)!important;background:#fff!important}
body .tyv-sh{display:flex!important;flex-direction:column!important;gap:.8mm!important;
  padding:3mm 3.6mm 2.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .tyv-sh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .tyv-sh span{font-family:var(--sans)!important;font-size:5.7pt!important;font-weight:700!important;
  letter-spacing:.05em!important;color:var(--muted)!important;line-height:1.5!important}
body .tyv-lgs{display:flex!important;flex-direction:column!important;flex:1 1 auto!important}
body .tyv-lg{display:grid!important;grid-template-columns:6mm 17mm minmax(0,1fr)!important;
  align-items:center!important;gap:1.6mm!important;padding:2.2mm 3.4mm!important;
  border-bottom:.5pt solid var(--line)!important;min-width:0!important}
body .tyv-lg:last-child{border-bottom:0!important}
body .tyv-lg i{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:5.2mm!important;height:5.2mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:7.4pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;background:var(--ink)!important}
body .tyv-lg--fox i{background:var(--fox-deep)!important}
body .tyv-lg--jade i{background:var(--jade-deep)!important}
body .tyv-lg--cin i{background:var(--cinnabar)!important}
body .tyv-lg--ochre i{background:var(--ochre)!important}
body .tyv-lg b{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:800!important;
  color:var(--ink)!important;line-height:1.4!important;white-space:nowrap!important}
body .tyv-lg span{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
  color:var(--ink2)!important;line-height:1.55!important;overflow-wrap:anywhere!important}
body figure.pan-card.tyv-pan .pan-foot{display:none!important}
@media (max-width:860px){
  body .tyv-body{grid-template-columns:1fr!important}
  body .tyv-side{border-left:0!important;border-top:.5pt solid var(--line2)!important}
  body .tyv-grid{grid-template-rows:repeat(5,minmax(13mm,auto))!important}
  body .tyv-br{font-size:12pt!important}
  body .tyv-core-name{font-size:13pt!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
"""
# ===== v4 图鉴重设计（2026-12-21）：编目谱册 + 九宫旺衰盘 + 流式药方笺 + 全量自适应 =====
_TY_GC_POS = {
    "巽": 1, "离": 2, "坤": 3,
    "震": 4, "中": 5, "兑": 6,
    "艮": 7, "坎": 8, "乾": 9,
}
_TY_GC_NAMES = {
    1: ("巽", "木"), 2: ("离", "火"), 3: ("坤", "土"),
    4: ("震", "木"), 5: ("中", "土"), 6: ("兑", "金"),
    7: ("艮", "土"), 8: ("坎", "水"), 9: ("乾", "金"),
}
_TY_STATE_TONE = {
    "旺": "wang", "相": "xiang", "胎": "tai", "没": "mo",
    "死": "si", "囚": "qiu", "休": "xiu", "废": "fei",
}


def _ty_v4_duel(soup):
    """主客评级：补 0–100 量尺与分数条（按实际得分计算，缺分不补）。"""
    for duel in soup.select(".ty-duel"):
        if duel.get("data-tyv4") == "1":
            continue
        for dc in duel.select(".ty-dc"):
            if dc.select_one(".ty-dc-meter") is not None:
                continue
            num_el = dc.select_one(".ty-dc-score b")
            if num_el is None:
                continue
            m = re.search(r"\d+(?:\.\d+)?", txt(num_el))
            if not m:
                continue
            score = float(m.group(0))
            den = 100.0
            den_el = dc.select_one(".ty-dc-score em")
            if den_el is not None:
                dm = re.search(r"/\s*(\d+(?:\.\d+)?)", txt(den_el))
                if dm:
                    den = float(dm.group(1)) or 100.0
            pct = max(0.0, min(100.0, score / den * 100.0))
            meter = soup_of(f'<div class="ty-dc-meter"><i style="width:{pct:.1f}%"></i></div>')
            scale = soup_of('<div class="ty-dc-scale"><span>0</span>'
                            '<span>中平 45–55</span><span>上吉 80+</span><span>100</span></div>')
            score_el = dc.select_one(".ty-dc-score")
            if meter is not None and score_el is not None:
                score_el.insert_after(meter)
                if scale is not None:
                    meter.insert_after(scale)
        duel["data-tyv4"] = "1"


def _ty_v4_reason(soup):
    """分档论证：清理导语残留冒号，按「上档/下档」切换语义色。"""
    for r in soup.select(".ty-reason"):
        for lead in r.select(".ty-reason-lead"):
            html = inner(lead)
            clean = re.sub(r"^\s*[：:，,。；;\-—]+\s*", "", html)
            if clean != html:
                lead.clear()
                for node in frag(clean):
                    lead.append(node)
        title = txt(r.select_one(".ty-reason-h b"))
        cls = list(r.get("class") or [])
        if title and "中平" in title and "xiong" in cls:
            r["class"] = ["ji" if c == "xiong" else c for c in cls]
        elif title and "上吉" in title:
            r["class"] = [c if c != "ji" else "xiong" for c in cls]


def _ty_v4_gongs(soup):
    """八宫旺衰：按洛书九宫位重排为 3×3 旺衰盘，缺位补「未列」格，未知项另列。"""
    for box in soup.select(".ty-gongs"):
        if box.get("data-tyv4") == "1":
            continue
        cards = box.select("article.ty-gc")
        if not cards:
            continue
        placed = {}
        extras = []
        for c in cards:
            name = txt(c.select_one("header b"))
            pos = _TY_GC_POS.get(name[:1]) if name else None
            st = txt(c.select_one(".ty-gc-h b"))
            tone = _TY_STATE_TONE.get(st, "none")
            cls = list(c.get("class") or [])
            cls.append("ty-gc--st-" + tone)
            if pos and pos not in placed:
                cls.append("ty-gc--p%d" % pos)
                c["class"] = cls
                placed[pos] = c.extract()
            else:
                c["class"] = cls
                extras.append(c.extract())
        nodes = []
        for pos in range(1, 10):
            if pos in placed:
                nodes.append(placed[pos])
                continue
            nm, _wx = _TY_GC_NAMES[pos]
            ph = soup_of(
                f'<article class="ty-gc ty-gong ty-gc--p{pos} ty-gc--st-none ty-gc--empty">'
                f'<header><b>{esc(nm)}宫</b><span>本盘未列</span></header>'
                f'<div class="ty-gc-h"><b>—</b></div>'
                f'<p>此宫未列于本盘旺衰表</p></article>')
            if ph is not None:
                nodes.append(ph.extract())
        grid = soup_of('<div class="ty-gc-grid"></div>')
        if grid is not None:
            for n in nodes:
                grid.append(n)
            cap = next((c for c in box.find_all(recursive=False)
                        if "ty-cap" in (c.get("class") or [])), None)
            if cap is not None:
                cap.insert_after(grid)
            else:
                box.insert(0, grid)
        if extras:
            ex = soup_of('<div class="ty-gc-extras"></div>')
            if ex is not None:
                for c in extras:
                    ex.append(c)
                if grid is not None and grid.parent is not None:
                    grid.insert_after(ex)
                else:
                    box.append(ex)
        box["data-tyv4"] = "1"


def _ty_v4_checks(soup):
    """断法自检：条列收进双栏均衡容器，任意条数自动分栏、不靠末行选择器。"""
    for box in soup.select(".ty-checks"):
        if box.select_one(".ty-ck-grid") is not None:
            continue
        rows = [c for c in box.find_all(recursive=False)
                if "ty-ck" in (c.get("class") or [])]
        if not rows:
            continue
        grid = soup_of('<div class="ty-ck-grid"></div>')
        if grid is None:
            continue
        ok = 0
        for r in rows:
            if "ok" in (r.get("class") or []):
                ok += 1
            grid.append(r.extract())
        box.append(grid)
        box["data-tyv4"] = "1"
        box["data-ok"] = str(ok)
        box["data-total"] = str(len(rows))


def _ty_v4_wufu(soup):
    """三才五福：按内容定语义色（三才青玉 / 灾异朱砂 / 其余狐橙）。"""
    for wf in soup.select(".ty-wufu .ty-wf"):
        if wf.get("data-tyv4") == "1":
            continue
        title = txt(wf.select_one("header b"))
        cls = list(wf.get("class") or [])
        if "灾异" in title:
            cls.append("ty-wf--cin")
        elif "三才" in title:
            cls.append("ty-wf--jade")
        else:
            cls.append("ty-wf--fox")
        wf["class"] = cls
        wf["data-tyv4"] = "1"


def _ty_v4_punct(soup):
    """清理正文段首的游离标点（模板拼接残留，只动首个文本节点，不丢内容）。"""
    for p in soup.select("p.source-p"):
        if p.select_one(".p-label") is not None:
            continue
        if not p.contents or not isinstance(p.contents[0], str):
            continue
        s = p.contents[0]
        ns = re.sub(r"^\s*[，,。；;：:]+\s*", "", s)
        if ns == s:
            continue
        if ns:
            p.contents[0].replace_with(ns)
        else:
            p.contents[0].extract()


def _ty_v4(soup):
    _ty_v4_duel(soup)
    _ty_v4_reason(soup)
    _ty_v4_gongs(soup)
    _ty_v4_checks(soup)
    _ty_v4_wufu(soup)
    _ty_v4_punct(soup)


# ===== v5 汉字典藏：全报告可见文字零阿拉伯数字（2026-12-21） =====
_CN_D = "零一二三四五六七八九"
_CN_Y = "〇一二三四五六七八九"
_CN_UNIT = ("", "十", "百", "千")
_CN_NUMCH = "零〇一二三四五六七八九十百千万亿"
_FW_DIGITS = str.maketrans("０１２３４５６７８９", "0123456789")
_PAL_CLS = "艮震巽离坤兑乾坎中"
_PAL_TAIL = r"(?=[宫旺相休囚死没胎废\s→，。、）)；;]|$)"


def _cn_section4(n):
    out = []
    zero = False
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


def _cn_int(n):
    n = int(n)
    if n < 0:
        return "负" + _cn_int(-n)
    if n == 0:
        return "零"
    if n >= 100000000:
        return "".join(_CN_Y[int(c)] for c in str(n))
    high, low = divmod(n, 10000)
    parts = []
    if high:
        parts.append(_cn_section4(high) + "万")
    if low:
        if high and low < 1000:
            parts.append("零")
        parts.append(_cn_section4(low))
    s = "".join(parts)
    if s.startswith("一十"):
        s = s[1:]
    return s


def _cn_year(s):
    return "".join(_CN_Y[int(c)] for c in str(s) if c.isdigit())


def _cn_val(tok):
    if "." in tok:
        a, b = tok.split(".", 1)
        return _cn_int(int(a)) + "点" + "".join(_CN_D[int(c)] for c in b if c.isdigit())
    return _cn_int(int(tok))


def _cn_date_repl(m):
    out = _cn_year(m.group(1)) + "年" + _cn_int(int(m.group(2))) + "月" + _cn_int(int(m.group(3))) + "日"
    if m.group(4) is not None:
        out += _cn_int(int(m.group(4))) + "时" + _cn_int(int(m.group(5))) + "分"
        if m.group(6) is not None:
            out += _cn_int(int(m.group(6))) + "秒"
    return out


def _cn_date_word_repl(m):
    out = _cn_year(m.group(1)) + "年"
    if m.group(2):
        out += _cn_int(int(m.group(2))) + "月"
    if m.group(3):
        out += _cn_int(int(m.group(3))) + "日"
    return out


def _cn_time_repl(m):
    out = _cn_int(int(m.group(1))) + "时" + _cn_int(int(m.group(2))) + "分"
    if m.group(3):
        out += _cn_int(int(m.group(3))) + "秒"
    return out


def _palace_norm(s):
    """宫位数字去码：3（艮，东北）→ 艮宫（东北）；乾6→乾宫；艮3宫→艮宫。"""
    def _luo(m):
        pal = m.group(3)
        out = "落" + pal + "宫"
        if m.group(4):
            out += "（" + m.group(4) + "）"
        return out
    s = re.sub(r"(落宫|落)\s*([1-9])\s*[（(]\s*([" + _PAL_CLS + r"])(?:[，,]\s*([^）)]+))?[）)]",
               _luo, s)
    s = re.sub(r"(?<!\d)([1-9])\s*[（(]\s*([" + _PAL_CLS + r"])\s*[，,]\s*([^）)]+)[）)]",
               lambda m: m.group(2) + "宫（" + m.group(3) + "）", s)
    s = re.sub(r"([" + _PAL_CLS + r"])([1-9])宫?" + _PAL_TAIL,
               lambda m: m.group(1) + "宫", s)
    return s


def _cn_text(s):
    """把一段可见文本中的阿拉伯数字换成汉字数字（日期/区间/阈值/分节号/序数）。"""
    s2 = s.translate(_FW_DIGITS)
    if not re.search(r"[0-9\u2460-\u2473]", s2):
        return s
    s = _palace_norm(s2)
    s = re.sub(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T]+(\d{1,2}):(\d{2})(?::(\d{2}))?)?(?!\d)",
               _cn_date_repl, s)
    s = re.sub(r"(\d{4})\s*年(?:\s*(\d{1,2})\s*月)?(?:\s*(\d{1,2})\s*日)?", _cn_date_word_repl, s)
    s = re.sub(r"(?<!\d)(\d{1,2}):(\d{2})(?::(\d{2}))?(?!\d)", _cn_time_repl, s)
    s = re.sub(r"(\d+)\s*[×xX]\s*(\d+)",
               lambda m: _cn_int(int(m.group(1))) + "乘" + _cn_int(int(m.group(2))), s)
    s = re.sub(r"(\d+(?:\.\d+)?)\s*(?:>|＞)\s*(\d+(?:\.\d+)?)",
               lambda m: _cn_val(m.group(1)) + "大于" + _cn_val(m.group(2)), s)
    s = re.sub(r"(\d+(?:\.\d+)?)\s*(?:<|＜)\s*(\d+(?:\.\d+)?)",
               lambda m: _cn_val(m.group(1)) + "小于" + _cn_val(m.group(2)), s)
    s = re.sub(r"(?:>|＞)\s*(\d+(?:\.\d+)?)", lambda m: _cn_val(m.group(1)) + "以上", s)
    s = re.sub(r"(?:<|＜)\s*(\d+(?:\.\d+)?)", lambda m: _cn_val(m.group(1)) + "以下", s)
    s = re.sub(r"(\d+(?:\.\d+)?)\s*\+", lambda m: _cn_val(m.group(1)) + "以上", s)
    s = re.sub(r"(?<![\d])(\d+(?:\.\d+)?)\s*(?:–|—|-|~|～|至)\s*(\d+(?:\.\d+)?)(?![\d])",
               lambda m: _cn_val(m.group(1)) + "至" + _cn_val(m.group(2)), s)
    s = re.sub(r"(?<!\d)(\d{1,2})\.(\d{1,2})(?!\d)",
               lambda m: _cn_int(int(m.group(1))) + "·" + _cn_int(int(m.group(2))), s)
    s = re.sub(r"(\d+)\.(\d+)", lambda m: _cn_val(m.group(0)), s)
    s = re.sub(r"\d+", lambda m: _cn_int(int(m.group(0))), s)
    s = re.sub(r"\s*[>＞]\s*", "大于", s)
    s = re.sub(r"\s*[<＜]\s*", "小于", s)
    if re.search(r"[\u2460-\u2473]", s):
        s = "".join((_cn_int(ord(ch) - 0x2460 + 1) + "、") if 0x2460 <= ord(ch) <= 0x2473 else ch for ch in s)
    s = re.sub(r"(?<=[\u4e00-\u9fff])([ \t]+)(?=[" + _CN_NUMCH + r"])", "", s)
    s = re.sub(r"(?<=[" + _CN_NUMCH + r"])([ \t]+)(?=[\u4e00-\u9fff])", "", s)
    return s


def _ty_v5_chrome(soup):
    """结构微调：评级分改「分」、五维序改汉字并把「维度」提在序前。"""
    for dc in soup.select(".ty-dc"):
        em = dc.select_one(".ty-dc-score em")
        if em is not None:
            em.string = "分"
    for i, dim in enumerate(soup.select(".ty-dims .ty-dim"), 1):
        h = dim.select_one(".ty-dim-h")
        if h is None:
            continue
        no = h.select_one(".ty-dim-no")
        kick = h.select_one(".ty-dim-kick")
        if no is not None:
            no.string = _cn_int(i)
        if kick is not None:
            kick.string = "维度"
            if no is not None:
                no.insert_before(kick)
    for el in soup.select(".ty-unc-v, .bh-lead, .ty-reason-lead"):
        for node in list(el.contents):
            if isinstance(node, str):
                ns = re.sub(r"^\s*[，,。；;：:]+\s*", "", node)
                if ns != node:
                    if ns:
                        node.replace_with(ns)
                    else:
                        node.extract()
                break
    for k in soup.select(".ty-unc-k"):
        if txt(k) in ("·", "-", "—", ""):
            k.string = "存疑"


def _ty_v5_text(soup):
    """全报告可见文字：阿拉伯数字 → 汉字数字（style/script/code/pre 不动）。"""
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
        new = _cn_text(raw)
        if new != raw:
            node.replace_with(new)


def _ty_v5(soup):
    _ty_v5_chrome(soup)
    _ty_v5_text(soup)


CSS_TY_V4 = r"""
/* ===== 13 太乙神数 v4 图鉴重设计（2026-12-21）：编目谱册 + 九宫旺衰盘 + 流式药方笺 + 全量自适应 ===== */
/* —— 统一题头（墨方印 + 衬线题 + 疏排副标，可换行不挤压） —— */
body .ty-cap{display:flex!important;align-items:center!important;justify-content:space-between!important;
 flex-wrap:wrap!important;gap:1.4mm 4mm!important;padding:3.2mm 5mm 2.8mm!important;
 background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .ty-cap b{display:inline-flex!important;align-items:center!important;gap:2mm!important;flex:0 1 auto!important;
 min-width:0!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;
 letter-spacing:.06em!important;color:var(--ink)!important;line-height:1.45!important}
body .ty-cap>span{flex:1 1 auto!important;min-width:0!important;text-align:right!important;
 font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.62!important}

/* —— 统一图鉴外框：上下墨线 + 纸白底（左右侧框由全局线框治理去除） —— */
body .ty-legend,body .ty-impact,body .ty-suan,body .ty-wufu,body .ty-gongs,
body .ty-duel,body .ty-score,body .ty-reason,body .ty-deduct,body .ty-gates,body .ty-dims,
body .ty-cats,body .ty-stages,body .ty-checks,body .ty-cures,body .ty-uncertain{
 margin:4mm 0 7mm!important;padding:0!important;background:#fff!important;
 border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;
 border-radius:0!important;box-shadow:none!important;overflow:hidden!important}

/* —— 1.1 盘图读法（ty-legend）：左签右释账册 —— */
body .ty-legend{display:flex!important;flex-direction:column!important}
body .ty-legend>.ty-cap{margin:0!important}
body .ty-lg{display:grid!important;grid-template-columns:34mm minmax(0,1fr)!important;gap:1mm 4.5mm!important;
 align-items:baseline!important;padding:3.2mm 5mm!important;background:#fff!important;
 border-bottom:.5pt solid var(--line)!important}
body .ty-lg:last-child{border-bottom:0!important;background:#FCFBF8!important}
body .ty-lg-k{display:flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
 letter-spacing:.06em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .ty-lg-k::before{content:""!important;flex:0 0 auto!important;width:1.8mm!important;height:1.8mm!important;background:var(--fox)!important}
body .ty-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:9pt!important;
 font-weight:600!important;line-height:1.86!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-lg-v b{color:var(--ink)!important}

/* —— 1.2 盘面影响总表（ty-impact）：权重条 + 双列编目卡（任意张数自动铺满） —— */
body .ty-impact{display:flex!important;flex-direction:column!important}
body .ty-impact>.ty-cap{margin:0!important}
body .ty-imp-spec{display:flex!important;flex-direction:column!important;gap:2mm!important;
 padding:4mm 5mm 3.4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .ty-imp-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:1mm 4mm!important;flex-wrap:wrap!important}
body .ty-imp-top b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;
 letter-spacing:.04em!important;color:var(--ink)!important}
body .ty-imp-top span{font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--muted)!important}
body .ty-imp-bar{display:flex!important;height:2.6mm!important;gap:2px!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;padding:1px!important}
body .ty-imp-bar i{display:block!important;min-width:2.4mm!important;background:var(--line2)!important}
body .ty-imp-bar i.foxt{background:var(--fox-deep)!important}
body .ty-imp-bar i.jade{background:var(--jade-deep)!important}
body .ty-imp-bar i.blue{background:var(--blue)!important}
body .ty-imp-bar i.mute{background:var(--line2)!important}
body .ty-imp-legend{display:flex!important;flex-wrap:wrap!important;gap:1.2mm 4.5mm!important;
 font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:700!important;color:var(--muted)!important}
body .ty-imp-legend span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important}
body .ty-imp-legend span>i{display:inline-block!important;width:2.2mm!important;height:2.2mm!important;background:var(--line2)!important}
body .ty-imp-legend span.foxt>i{background:var(--fox-deep)!important}
body .ty-imp-legend span.jade>i{background:var(--jade-deep)!important}
body .ty-imp-legend span.blue>i{background:var(--blue)!important}
body .ty-imp-legend b{font-family:var(--num)!important;font-weight:700!important;color:var(--ink)!important}
body .ty-imp-group{display:flex!important;flex-direction:column!important}
body .ty-imp-group+.ty-imp-group{border-top:.5pt solid var(--line)!important}
body .ty-imp-gh{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
 padding:3.2mm 5mm 2.4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .ty-imp-gh b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .ty-imp-gh span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;color:var(--faint)!important}
body .ty-imp-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .ty-imp-card{display:grid!important;grid-template-columns:15mm minmax(0,1fr)!important;
 grid-template-areas:"hd t" "hd v" "hd d"!important;align-content:start!important;column-gap:3mm!important;row-gap:.4mm!important;
 flex:1 1 calc(50% - 1px)!important;min-width:0!important;padding:3.4mm 4.2mm 3.2mm 3.6mm!important;
 border:0!important;background:#fff!important;box-shadow:inset 2pt 0 0 var(--line2)!important}
body .ty-imp-card.foxt{box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .ty-imp-card.jade{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .ty-imp-card.blue{box-shadow:inset 2pt 0 0 var(--blue)!important}
body .ty-imp-card.mute{box-shadow:inset 2pt 0 0 var(--line2)!important}
body .ty-imp-card>header{grid-area:hd!important;display:flex!important;flex-direction:column!important;
 align-items:flex-start!important;gap:1.2mm!important;padding-top:.4mm!important}
body .ty-imp-no{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;
 letter-spacing:.02em!important;color:var(--line2)!important;line-height:1!important}
body .ty-imp-card.foxt .ty-imp-no{color:var(--fox-deep)!important}
body .ty-imp-card.jade .ty-imp-no{color:var(--jade-deep)!important}
body .ty-imp-card.blue .ty-imp-no{color:var(--blue)!important}
body .ty-imp-tag{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
 letter-spacing:.08em!important;padding:.15mm 1.2mm!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important;background:#fff!important;line-height:1.5!important}
body .ty-imp-card.foxt .ty-imp-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .ty-imp-card.jade .ty-imp-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .ty-imp-card.blue .ty-imp-tag{border-color:var(--blue)!important;color:var(--blue)!important}
body .ty-imp-card h5{grid-area:t!important;margin:0!important;font-family:var(--serif)!important;
 font-size:10.8pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.45!important;overflow-wrap:anywhere!important}
body .ty-imp-val{grid-area:v!important;display:block!important;font-family:var(--serif)!important;
 font-size:8.8pt!important;font-weight:700!important;line-height:1.65!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .ty-imp-desc{grid-area:d!important;margin:1.4mm 0 0!important;padding-top:1.2mm!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--muted)!important;overflow-wrap:anywhere!important}

/* —— 2.1 主客定算（ty-suan）：三算并观柱卡 —— */
body .ty-suan{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .ty-suan>.ty-cap{flex:1 1 100%!important;margin:0!important;background:#FCFBF8!important}
body .ty-sc{--tone:var(--fox-deep);--twash:var(--fox-wash);display:flex!important;flex-direction:column!important;
 flex:1 1 calc(33.333% - 1px)!important;min-width:0!important;padding:4mm 4.4mm!important;border:0!important;
 background:#fff!important;box-shadow:none!important;border-top:2.4pt solid var(--tone)!important}
body .ty-sc.zhu{--tone:var(--jade-deep)!important;--twash:var(--jade-wash)!important;box-shadow:none!important}
body .ty-sc.ke{--tone:var(--cinnabar)!important;--twash:var(--cin-wash)!important;box-shadow:none!important}
body .ty-sc.ding{--tone:var(--fox-deep)!important;--twash:var(--fox-wash)!important;box-shadow:none!important}
body .ty-sc header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:0 0 1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-sc header b{font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:800!important;
 letter-spacing:.04em!important;color:var(--tone)!important}
body .ty-sc-num{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
 padding:2.2mm 0 2mm!important;margin-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-sc-num b{font-family:var(--serif)!important;font-size:34pt!important;font-weight:800!important;
 line-height:.95!important;letter-spacing:-.01em!important;color:var(--tone)!important}
body .ty-sc-num em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:800!important;letter-spacing:.14em!important;color:var(--faint)!important}
body .ty-sc-row{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.5mm 0!important;border-top:0!important;
 border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
 font-size:8.7pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .ty-sc-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .ty-sc-row b{color:var(--ink)!important}
body .ty-sc-why{margin:auto 0 0!important;padding:2mm 0 0!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.82!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-sc-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--tone)!important;margin-right:1.4mm!important}

/* —— 2.2 三才五福（ty-wufu）：左题右释账册行 —— */
body .ty-wufu{--tone:var(--fox-deep);display:flex!important;flex-direction:column!important}
body .ty-wufu>.ty-cap{margin:0!important}
body .ty-wf{--tone:var(--fox-deep);display:grid!important;grid-template-columns:34mm minmax(0,1fr)!important;
 gap:.8mm 4.5mm!important;align-items:start!important;min-width:0!important;
 padding:3.6mm 5mm 3.6mm 4.6mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 2.4pt 0 0 var(--tone)!important;border-bottom:.5pt solid var(--line)!important}
body .ty-wf.ty-wf--cin{--tone:var(--cinnabar)!important}
body .ty-wf.ty-wf--jade{--tone:var(--jade-deep)!important}
body .ty-wf.ty-wf--fox{--tone:var(--fox-deep)!important}
body .ty-wf:last-child{border-bottom:0!important;box-shadow:inset 2.4pt 0 0 var(--tone)!important}
body .ty-wf header{grid-column:1!important;grid-row:1 / span 2!important;display:flex!important;flex-direction:column!important;
 align-items:flex-start!important;gap:.6mm!important;padding:0!important;border:0!important}
body .ty-wf header b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:800!important;
 color:var(--ink)!important;line-height:1.4!important}
body .ty-wf header span{margin-left:0!important;font-family:var(--sans)!important;font-size:7.2pt!important;
 font-weight:700!important;color:var(--muted)!important;line-height:1.55!important;white-space:normal!important}
body .ty-wf-state{grid-column:2!important;padding:0!important;font-family:var(--serif)!important;
 font-size:9.6pt!important;font-weight:700!important;line-height:1.7!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .ty-wf-state b{color:var(--tone)!important}
body .ty-wf-why{grid-column:2!important;margin:0!important;padding:1.2mm 0 0!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--muted)!important;overflow-wrap:anywhere!important}
body .ty-wf-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-right:1.4mm!important}

/* —— 2.3 八宫旺衰（ty-gongs）：洛书九宫旺衰盘 —— */
body .ty-gongs{display:block!important;background:#fff!important}
body .ty-gongs>.ty-cap{margin:0!important}
body .ty-gc-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 grid-template-rows:repeat(3,minmax(32mm,auto))!important;gap:1px!important;background:var(--line)!important}
body .ty-gc--p1{grid-area:1/1!important}
body .ty-gc--p2{grid-area:1/2!important}
body .ty-gc--p3{grid-area:1/3!important}
body .ty-gc--p4{grid-area:2/1!important}
body .ty-gc--p5{grid-area:2/2!important}
body .ty-gc--p6{grid-area:2/3!important}
body .ty-gc--p7{grid-area:3/1!important}
body .ty-gc--p8{grid-area:3/2!important}
body .ty-gc--p9{grid-area:3/3!important}
body .ty-gc{--gstate:var(--ink);display:flex!important;flex-direction:column!important;min-width:0!important;
 min-height:0!important;padding:2.8mm 3.2mm!important;border:0!important;background:#fff!important;box-shadow:none!important}
body .ty-gc--st-wang{--gstate:var(--jade-deep)!important}
body .ty-gc--st-xiang{--gstate:var(--blue)!important}
body .ty-gc--st-tai,body .ty-gc--st-xiu{--gstate:var(--ochre)!important}
body .ty-gc--st-mo,body .ty-gc--st-si,body .ty-gc--st-qiu,body .ty-gc--st-fei{--gstate:var(--cinnabar)!important}
body .ty-gc--st-none,body .ty-gc--empty{--gstate:var(--faint)!important}
body .ty-gc--p5{background:#FAF8F2!important}
body .ty-gc--empty{background:#FCFBF8!important}
body .ty-gc.wang,body .ty-gc.si{box-shadow:none!important}
body .ty-gc.cur{background:var(--fox-wash)!important;box-shadow:inset 0 0 0 1.2pt var(--fox-deep)!important}
body .ty-gc header{display:flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-gc header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;
 color:var(--ink)!important;line-height:1.3!important}
body .ty-gc.cur header b{color:var(--fox-deep)!important}
body .ty-gc header span{margin-left:auto!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;color:var(--muted)!important;line-height:1.5!important;white-space:normal!important;text-align:right!important}
body .ty-gc-h{display:flex!important;align-items:baseline!important;gap:1.8mm!important;flex-wrap:wrap!important;padding:1.6mm 0 .8mm!important}
body .ty-gc.ty-gong[class*="ty-gc--st-"] .ty-gc-h b{font-family:var(--serif)!important;font-size:22pt!important;
 font-weight:800!important;line-height:1.05!important;color:var(--gstate)!important}
body .ty-gc-h em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.04em!important;padding:.15mm 1.2mm!important;
 border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;background:#fff!important;
 white-space:normal!important;line-height:1.5!important}
body .ty-gc p{margin:0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.66!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-gc--empty p,body .ty-gc--empty header b{color:var(--faint)!important}
body .ty-gc-extras{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .ty-gc-extras>.ty-gc{flex:1 1 calc(33.333% - 1px)!important;min-width:0!important}

/* —— 5.1 主客评级（ty-duel）：分数量尺对局卡 —— */
body .ty-duel{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .ty-duel>.ty-cap{flex:1 1 100%!important;margin:0!important;background:#FCFBF8!important}
body .ty-dc{--tone:var(--jade-deep);--twash:var(--jade-wash);display:flex!important;flex-direction:column!important;
 flex:1 1 calc(50% - 1px)!important;min-width:0!important;padding:4mm 5mm 4.2mm!important;border:0!important;
 background:#fff!important;box-shadow:none!important;border-top:2.4pt solid var(--tone)!important}
body .ty-dc.zhu{--tone:var(--jade-deep)!important;--twash:var(--jade-wash)!important;box-shadow:none!important}
body .ty-dc.ke{--tone:var(--cinnabar)!important;--twash:var(--cin-wash)!important;box-shadow:none!important}
body .ty-dc header{display:flex!important;align-items:center!important;gap:2mm!important;
 padding:0 0 1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-dc header b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:800!important;
 color:var(--ink)!important;letter-spacing:.04em!important}
body .ty-dc header em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:10pt!important;font-weight:800!important;padding:.3mm 2.2mm!important;border:.6pt solid var(--tone)!important;
 color:var(--tone)!important;background:var(--twash)!important;white-space:nowrap!important}
body .ty-dc-score{display:flex!important;align-items:flex-end!important;gap:1.8mm!important;padding:2.2mm 0 1.2mm!important}
body .ty-dc-score b{font-family:var(--serif)!important;font-size:38pt!important;font-weight:800!important;
 line-height:.92!important;letter-spacing:-.01em!important;color:var(--tone)!important}
body .ty-dc-score em{font-style:normal!important;font-family:var(--sans)!important;font-size:8pt!important;
 font-weight:700!important;color:var(--muted)!important;padding-bottom:1mm!important}
body .ty-dc-meter{position:relative!important;height:2.6mm!important;margin:1.4mm 0 .8mm!important;
 background:var(--line)!important;overflow:visible!important}
body .ty-dc-meter i{display:block!important;height:100%!important;background:var(--tone)!important;max-width:100%!important}
body .ty-dc-meter::after{content:""!important;position:absolute!important;left:80%!important;top:-1.2mm!important;bottom:-1.2mm!important;
 border-left:.6pt solid var(--ink)!important;opacity:.45!important}
body .ty-dc-scale{display:flex!important;justify-content:space-between!important;gap:2mm!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important}
body .ty-dc-row{padding:2mm 0!important;border-top:0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.7pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-dc-row:last-child{border-bottom:0!important;margin-top:auto!important;padding-bottom:0!important}
body .ty-dc-row i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--tone)!important;margin-bottom:.6mm!important}
body .ty-dc-row b{color:var(--ink)!important}

/* —— 5.2 / 5.3 分档论证 · 扣分构成（ty-score / ty-reason / ty-deduct） —— */
body .ty-score,body .ty-reason,body .ty-deduct,body .ty-uncertain{display:flex!important;flex-direction:column!important}
body .ty-score>.ty-cap,body .ty-reason>.ty-cap,body .ty-deduct>.ty-cap{margin:0!important}
body .ty-reason{--rtone:var(--cinnabar);--rwash:var(--cin-wash)}
body .ty-reason.ji{--rtone:var(--jade-deep);--rwash:var(--jade-wash)}
body .ty-rs-row,body .ty-dd-row{display:grid!important;grid-template-columns:14mm minmax(0,1fr)!important;
 gap:0 3.5mm!important;align-items:start!important;padding:3.4mm 5mm!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important;box-shadow:none!important}
body .ty-rs-row:last-child,body .ty-dd-row:last-child{border-bottom:0!important}
body .ty-rs-row.ji,body .ty-dd-row.ji{box-shadow:inset 2.4pt 0 0 var(--jade-deep)!important}
body .ty-rs-row.xiong,body .ty-dd-row.xiong{box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body .ty-rs-no,body .ty-dd-no{font-family:var(--serif)!important;font-size:13pt!important;font-weight:800!important;
 letter-spacing:.01em!important;color:var(--line2)!important;line-height:1.25!important;padding-top:0!important}
body .ty-rs-row.ji .ty-rs-no{color:var(--jade-deep)!important}
body .ty-rs-row.xiong .ty-rs-no{color:var(--cinnabar)!important}
body .ty-dd-row .ty-dd-no{color:var(--cinnabar)!important}
body .ty-rs-b,body .ty-dd-b{min-width:0!important}
body .ty-rs-k,body .ty-dd-k{display:block!important;font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:800!important;color:var(--ink)!important;line-height:1.55!important;margin-bottom:.8mm!important}
body .ty-rs-tag,body .ty-dd-tag{display:inline-block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:800!important;letter-spacing:.1em!important;padding:.1mm 1.4mm!important;
 margin-right:1.6mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important}
body .ty-rs-row.ji .ty-rs-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .ty-rs-row.xiong .ty-rs-tag{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .ty-dd-tag{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .ty-rs-v,body .ty-dd-v{margin:0!important;font-family:var(--serif)!important;font-size:9pt!important;
 font-weight:600!important;line-height:1.86!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-rs-v b,body .ty-dd-v b{color:var(--ink)!important}
body .ty-reason-h{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:3.4mm 5mm 1.8mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .ty-reason-h b{display:inline-flex!important;align-items:center!important;gap:2mm!important;
 font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;
 letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.5!important}
body .ty-reason-h b::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--rtone)!important}
body .ty-reason-h span{margin-left:auto!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--muted)!important}
body .ty-reason-lead{margin:0!important;padding:2.4mm 5mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:9pt!important;
 font-weight:600!important;line-height:1.85!important;color:var(--ink2)!important;background:#fff!important}
body .ty-reason-lead b{color:var(--ink)!important}
body .ty-reason-list{display:flex!important;flex-direction:column!important}

/* —— 6.1 七格详判（ty-gates）：方章判词卡（任意格数自动铺满） —— */
body .ty-gates{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .ty-gates>.ty-cap{flex:1 1 100%!important;margin:0!important;background:#FCFBF8!important}
body .ty-gate{display:flex!important;flex-direction:column!important;flex:1 1 calc(50% - 1px)!important;
 min-width:0!important;padding:3.6mm 4.4mm 3.4mm!important;border:0!important;background:#fff!important;box-shadow:none!important}
body .ty-gate.hit{background:#FFFCFA!important}
body .ty-gate header{display:flex!important;align-items:center!important;gap:2.6mm!important;
 padding:0 0 2mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-gate header b{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 flex:0 0 auto!important;width:10.6mm!important;height:10.6mm!important;
 font-family:var(--serif)!important;font-size:17pt!important;font-weight:800!important;line-height:1!important;
 color:var(--muted)!important;background:#fff!important;border:.6pt solid var(--line2)!important}
body .ty-gate.hit header b{color:#fff!important;background:var(--cinnabar)!important;border-color:var(--cinnabar)!important}
body .ty-gate header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.6pt!important;font-weight:800!important;letter-spacing:.1em!important;padding:.25mm 2mm!important;
 border:.5pt solid var(--line2)!important;color:var(--faint)!important;background:#fff!important;white-space:nowrap!important}
body .ty-gate.hit header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .ty-gate-cond{padding:1.8mm 0 1mm!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.66!important;color:var(--muted)!important}
body .ty-gate-cond i{display:inline-block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--muted)!important;
 padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;margin-right:1.6mm!important;background:#fff!important}
body .ty-gate-main{margin:0!important;padding:1.4mm 0 0!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 line-height:1.8!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .ty-gate-main b{color:var(--cinnabar)!important}
body .ty-gate-src{margin:auto 0 0!important;padding:1.8mm 0 0!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--muted)!important;overflow-wrap:anywhere!important}
body .ty-gate-src i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}

/* —— 6.2 主客胜负五维（ty-dims）：维度卷页 —— */
body .ty-dims{display:flex!important;flex-direction:column!important}
body .ty-dims>.ty-cap{margin:0!important}
body .ty-dim{padding:4mm 5mm 4.4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .ty-dim:last-child{border-bottom:0!important}
body .ty-dim-h{display:flex!important;align-items:baseline!important;gap:2.4mm!important;margin:0 0 2.4mm!important;
 padding:0 0 1.8mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.5!important}
body .ty-dim-h::before{display:none!important}
body .ty-dim-no{flex:0 0 auto!important;font-family:var(--serif)!important;font-size:16pt!important;
 font-weight:800!important;line-height:1!important;color:var(--fox-deep)!important}
body .ty-dim-kick{flex:0 0 auto!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:800!important;letter-spacing:.14em!important;color:var(--faint)!important}
body .ty-dim-title{flex:1 1 auto!important;min-width:0!important;font-family:var(--serif)!important;
 font-size:11.8pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.5!important;overflow-wrap:anywhere!important}
body .ty-dim .verdict-card{margin:0!important;padding:0!important;border:0!important;background:transparent!important;box-shadow:none!important}
body .ty-dim .verdict-card .vc-head{display:flex!important;align-items:baseline!important;gap:3mm!important;
 margin:0 0 1.8mm!important;padding:2.6mm 3.6mm!important;border:0!important;
 border-left:2.4pt solid var(--fox-deep)!important;background:var(--fox-wash)!important}
body .ty-dim .verdict-card .vc-head>span{flex:0 0 auto!important;display:inline-flex!important;align-items:center!important;
 gap:1.4mm!important;margin:0!important;padding:0!important;background:none!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;letter-spacing:.14em!important;color:var(--fox-deep)!important}
body .ty-dim .verdict-card .vc-head>span::before{content:""!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox-deep)!important;opacity:1!important}
body .ty-dim .verdict-card .vc-head .vc-conclusion{display:block!important;margin:0!important;
 font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 line-height:1.72!important;color:var(--ink)!important}
body .ty-dim .verdict-card .vc-body{padding:0!important;background:transparent!important}
body .ty-dim .verdict-card .vc-body .source-p.point{display:block!important;margin:0!important;padding:2.2mm 0!important;
 border:0!important;border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
 font-size:9pt!important;font-weight:600!important;line-height:1.88!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-dim .verdict-card .vc-body .source-p.point:last-child{border-bottom:0!important;padding-bottom:0!important}
body .ty-dim .verdict-card .vc-body .source-p.point .p-label{font-size:7.2pt!important}

/* —— 6.3 分类占断（ty-cats）：双列题榜（任意类数自动铺满） —— */
body .ty-cats{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important;counter-reset:tycat!important}
body .ty-cats>.ty-cap{flex:1 1 100%!important;margin:0!important;background:#FCFBF8!important}
body .ty-cat{display:flex!important;flex-direction:column!important;flex:1 1 calc(50% - 1px)!important;
 min-width:0!important;padding:4mm 4.6mm 3.8mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .ty-cat header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:0 0 1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-cat header::before{counter-increment:tycat!important;content:"0" counter(tycat)!important;
 font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;color:var(--line2)!important;line-height:1.2!important}
body .ty-cat header b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:800!important;color:var(--ink)!important}
body .ty-cat-method{padding:1.8mm 0 1.2mm!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.66!important;color:var(--muted)!important}
body .ty-cat-method i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;margin-right:1.4mm!important}
body .ty-cat-concl{margin:0!important;padding:1.4mm 0 1.6mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 line-height:1.8!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .ty-cat-why{margin:auto 0 0!important;padding:1.6mm 0 0!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.8!important;color:var(--muted)!important;overflow-wrap:anywhere!important}
body .ty-cat-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--jade-deep)!important;margin-right:1.2mm!important}

/* —— 6.4 事态进度三段（ty-stages）：编号方印时序谱 —— */
body .ty-stages{display:flex!important;flex-direction:column!important}
body .ty-stages>.ty-cap{margin:0!important}
body .ty-stg-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .ty-stg{display:flex!important;flex-direction:column!important;gap:1.6mm!important;
 flex:1 1 calc(33.333% - 1px)!important;min-width:0!important;padding:4mm 4.4mm!important;
 background:#fff!important;box-shadow:none!important}
body .ty-stg.current{background:var(--fox-wash)!important;box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .ty-stg header{display:flex!important;align-items:center!important;gap:2.2mm!important;
 padding:0 0 1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .ty-stg-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 flex:0 0 auto!important;width:7.2mm!important;height:7.2mm!important;background:var(--ink)!important;
 color:#fff!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:800!important;line-height:1!important}
body .ty-stg.current .ty-stg-no{background:var(--fox-deep)!important}
body .ty-stg header b{font-family:var(--serif)!important;font-size:11.8pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.4!important}
body .ty-stg-look{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;
 line-height:1.68!important;color:var(--jade-deep)!important}
body .ty-stg-look em{font-style:normal!important}
body .ty-stg-body{margin:0!important;padding:1.6mm 0 0!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.9pt!important;font-weight:700!important;
 line-height:1.8!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-stg-body b{color:var(--ink)!important}
body .ty-stg-sub{display:block!important;margin-top:1.4mm!important;padding-top:1.4mm!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;font-size:7.4pt!important;
 font-weight:400!important;line-height:1.72!important;color:var(--muted)!important}

/* —— 6.5 断法自检（ty-checks）：双栏均衡清单 —— */
body .ty-checks{display:block!important;padding:0!important;background:#fff!important}
body .ty-checks>.ty-cap{margin:0!important;grid-column:auto!important}
body .ty-ck-grid{columns:2!important;column-gap:11mm!important;padding:1mm 5mm 3mm!important}
body .ty-ck:nth-last-child(-n+2){border-bottom:.5pt dotted var(--line2)!important}
body .ty-ck{display:grid!important;grid-template-columns:5mm minmax(0,1fr)!important;gap:2.6mm!important;
 align-items:start!important;padding:2.6mm 0!important;border-bottom:.5pt dotted var(--line2)!important;break-inside:avoid!important}
body .ty-ck-mark{display:block!important;position:relative!important;width:3.4mm!important;height:3.4mm!important;
 margin-top:.9mm!important;border:.6pt solid var(--line2)!important;background:#fff!important}
body .ty-ck.ok .ty-ck-mark{border-color:var(--jade-deep)!important;background:var(--jade-deep)!important}
body .ty-ck.ok .ty-ck-mark::after{content:"✓"!important;position:absolute!important;inset:0!important;
 display:flex!important;align-items:center!important;justify-content:center!important;
 color:#fff!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;line-height:1!important}
body .ty-ck-q{margin:0!important;font-family:var(--serif)!important;font-size:9.2pt!important;
 font-weight:700!important;line-height:1.6!important;color:var(--ink)!important}
body .ty-ck-q i{font-style:normal!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:800!important;color:var(--fox-deep)!important;margin-right:1.6mm!important}
body .ty-ck-a{margin:.8mm 0 0!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--muted)!important}
body .ty-ck-a i{display:inline-block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important;
 margin-right:1.2mm!important;padding:.05mm 1.2mm!important;border:.5pt solid var(--line2)!important}

/* —— 7.2 不确定存疑清单（ty-uncertain） —— */
body .ty-uncertain{display:flex!important;flex-direction:column!important}
body .ty-uncertain>.ty-cap{margin:0!important}
body .ty-unc-row{display:grid!important;grid-template-columns:36mm minmax(0,1fr)!important;gap:1mm 4.5mm!important;
 align-items:start!important;padding:3.4mm 5mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important;box-shadow:inset 2.4pt 0 0 var(--ochre)!important}
body .ty-unc-row:last-child{border-bottom:0!important}
body .ty-unc-k{display:flex!important;align-items:flex-start!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
 letter-spacing:.04em!important;color:var(--ochre)!important;line-height:1.6!important}
body .ty-unc-k::before{content:""!important;flex:0 0 auto!important;width:1.8mm!important;height:1.8mm!important;margin-top:1.8mm!important;background:var(--ochre)!important}
body .ty-unc-v{margin:0!important;font-family:var(--serif)!important;font-size:8.9pt!important;
 font-weight:600!important;line-height:1.88!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ty-unc-v b{color:var(--ink)!important}

/* —— 8.1 病 → 药（ty-cures）：流式药方笺（无绝对定位，长文不撞签） —— */
body .ty-cures{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important;counter-reset:tycure!important}
body .ty-cures>.ty-cap{grid-column:1/-1!important;flex:1 1 100%!important;margin:0!important;background:#FCFBF8!important}
body .ty-cures>.ty-cure{counter-increment:tycure!important;position:relative!important;display:flex!important;
 flex-direction:column!important;gap:2mm!important;flex:1 1 calc(50% - 1px)!important;min-width:0!important;
 padding:3.8mm 4.4mm 4mm!important;background:#fff!important;border:0!important}
body .ty-cures>.ty-cure::before{content:"方 " counter(tycure,decimal-leading-zero)!important;display:block!important;
 position:static!important;top:auto!important;right:auto!important;bottom:auto!important;left:auto!important;
 align-self:flex-start!important;margin:0!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.14em!important;color:var(--faint)!important;line-height:1.4!important}
body .ty-cure .ty-bing,body .ty-cure .ty-yao{display:flex!important;align-items:flex-start!important;gap:2.8mm!important;
 min-width:0!important;padding:2.6mm 3mm!important;border:0!important;border-left:0!important;
 font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink)!important;background:var(--cin-wash)!important;overflow-wrap:anywhere!important}
body .ty-cure .ty-yao{background:var(--jade-wash)!important;color:var(--ink2)!important}
body .ty-cure .ty-bing i,body .ty-cure .ty-yao i{flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
 width:6.6mm!important;height:6.6mm!important;margin-top:.4mm!important;padding:0!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;border:0!important}
body .ty-cure .ty-bing i{background:var(--cinnabar)!important}
body .ty-cure .ty-yao i{background:var(--jade-deep)!important}
body .ty-cure .ty-arrow{display:flex!important;align-items:center!important;justify-content:center!important;gap:2.4mm!important;
 padding:0 3mm!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;
 letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1!important}
body .ty-cure .ty-arrow::before,body .ty-cure .ty-arrow::after{content:""!important;flex:1 1 auto!important;height:0!important;
 border-top:.5pt dotted var(--line2)!important}
body .ty-cure .ty-arrow::before{flex:0 0 10mm!important}
body .ty-cure .ty-cure-note,body .ty-cure>span{position:static!important;align-self:flex-start!important;
 margin:auto 0 0!important;padding:.15mm 1.6mm!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:800!important;letter-spacing:.12em!important;color:var(--fox-deep)!important;
 border:.5pt solid var(--fox-deep)!important;background:#fff!important;line-height:1.6!important}

/* —— 本盘不给 · 边界清点（ty-limit，嵌在风险边界 verdict-card 内） —— */
body .verdict-card.ty-bound .vc-body .ty-limit{margin:3mm 0 1mm!important;border:.5pt solid var(--line2)!important;
 border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important}
body .ty-limit{display:flex!important;flex-direction:column!important}
body .verdict-card.ty-bound .vc-body .ty-limit .ty-cap{padding:2.6mm 4mm 2mm!important;background:#FCFBF8!important}
body .ty-lm-row{display:grid!important;grid-template-columns:14mm minmax(0,1fr)!important;gap:0 3.5mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important;box-shadow:none!important}
body .ty-lm-row:last-child{border-bottom:0!important}
body .ty-lm-no{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;
 color:var(--ochre)!important;line-height:1.4!important;padding-top:0!important}
body .ty-lm-b{min-width:0!important}
body .ty-lm-k{display:block!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:800!important;color:var(--ink)!important;line-height:1.55!important;margin-bottom:.6mm!important}
body .ty-lm-tag{display:inline-block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:800!important;letter-spacing:.1em!important;padding:.1mm 1.4mm!important;
 margin:0 1.6mm .6mm 0!important;border:.5pt solid var(--ochre)!important;color:var(--ochre)!important;
 background:var(--ochre-soft)!important;vertical-align:.08em!important}
body .ty-lm-v{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}

/* —— 窄屏：全部改单栏流式，不隐藏、不溢出 —— */
@media (max-width:760px){
  body .ty-cap{align-items:flex-start!important}
  body .ty-cap>span{text-align:left!important;flex:1 1 100%!important}
  body .ty-sc,body .ty-imp-card,body .ty-dc,body .ty-gate,body .ty-cat,body .ty-cure,
  body .ty-stg{flex-basis:100%!important}
  body .ty-stg-grid{flex-direction:column!important}
  body .ty-lg,body .ty-unc-row{grid-template-columns:1fr!important;gap:1mm!important}
  body .ty-wf{grid-template-columns:1fr!important;gap:1.2mm!important}
  body .ty-wf header{grid-row:auto!important}
  body .ty-wf-state,body .ty-wf-why{grid-column:1!important}
  body .ty-ck-grid{columns:1!important;column-gap:0!important}
  body .ty-imp-card{grid-template-columns:12mm minmax(0,1fr)!important}
  body .ty-rs-row,body .ty-dd-row{grid-template-columns:12mm minmax(0,1fr)!important;gap:0 2.4mm!important;padding:3mm 4mm!important}
  body .ty-lm-row{grid-template-columns:12mm minmax(0,1fr)!important;gap:0 2.4mm!important}
}
@media (max-width:640px){
  body .ty-gc-grid{grid-template-rows:repeat(3,minmax(26mm,auto))!important}
  body .ty-gc{padding:2mm 1.8mm!important}
  body .ty-gc header{flex-wrap:wrap!important;gap:.6mm!important}
  body .ty-gc header b{font-size:9.8pt!important}
  body .ty-gc header span{font-size:5.6pt!important;margin-left:0!important}
  body .ty-gc[class*="ty-gc--st-"] .ty-gc-h b{font-size:17pt!important}
  body .ty-gc p{font-size:6.6pt!important;line-height:1.55!important}
  body .ty-sc-num b,body .ty-dc-score b{font-size:28pt!important}
  body .ty-imp-gh,body .ty-imp-spec{padding-left:4mm!important;padding-right:4mm!important}
  body .ty-imp-card{padding:3mm 3mm 2.8mm 3mm!important}
}
"""
CSS_TY_V5 = r"""
/* ===== 13 太乙神数 v5 汉字典藏：全报告零阿拉伯数字（2026-12-21） ===== */
/* —— 汉字数词排版自适应：宽轨 / 字号 / 换行 —— */
body .ty-imp-card{grid-template-columns:18mm minmax(0,1fr)!important}
body .ty-imp-no{font-size:11.6pt!important;letter-spacing:0!important;line-height:1.05!important}
body .ty-sc-num b{font-size:29pt!important;letter-spacing:.08em!important;line-height:1.08!important}
body .ty-dc-score b{font-size:33pt!important;letter-spacing:.04em!important}
body .ty-rs-row,body .ty-dd-row{grid-template-columns:16mm minmax(0,1fr)!important}
body .ty-rs-no,body .ty-dd-no{font-size:12pt!important;line-height:1.4!important;letter-spacing:0!important}
body .ty-lm-no{font-size:11.5pt!important}
body .ty-gc header b{font-size:12.4pt!important;letter-spacing:.03em!important}
body .ty-ck-q i{font-size:8.6pt!important;letter-spacing:0!important}
body .tyv-ck b{font-size:12.5pt!important;letter-spacing:.02em!important;line-height:1.2!important}
body .ty-dim-no{font-size:17pt!important}
body .ty-gc-h em{letter-spacing:0!important}
/* —— CSS 计数器统一改汉字数字（只在太乙报告内生效） —— */
body h2::after{content:counter(sec,cjk-ideographic)!important}
body .pe-item::after{content:counter(pei,cjk-ideographic)!important}
body .final-verdict .fv-points li::before{content:counter(fv,cjk-ideographic)!important}
body .at-tile::after{content:counter(amt,cjk-ideographic)!important}
body .fc header::after{content:counter(fci,cjk-ideographic)!important}
body .imp-row::before{content:counter(imp,cjk-ideographic)!important}
body .tb-kv-item::after{content:counter(kvi,cjk-ideographic)!important}
body .tb-rc-k::after{content:counter(rci,cjk-ideographic)!important}
body .tb-rcs.tb-rcs-years .tb-rc-k::after{content:counter(yrc,cjk-ideographic)!important}
body .tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-k::before{content:counter(rci,cjk-ideographic)!important}
body .ty-cat header::before{counter-increment:tycat!important;content:counter(tycat,cjk-ideographic)!important}
body .ty-cures>.ty-cure::before{content:"方" counter(tycure,cjk-ideographic)!important}
/* —— 长汉字日期 / 数词在封面、KPI、卷目、观景卡中自动折行，不挤出容器 —— */
body .kpi .v,body .meta-strip,body .bc-copy .sub,body .bc-copy .stand,
body .pe-item,body .pe-item b,body .art-toc-h{overflow-wrap:anywhere!important}
body .meta-strip{flex-wrap:wrap!important}
body .art-toc-h{line-height:1.6!important}
body .bc-copy .sub{line-height:1.6!important}
@media (max-width:760px){
  body .ty-imp-card{grid-template-columns:16mm minmax(0,1fr)!important}
  body .ty-rs-row,body .ty-dd-row{grid-template-columns:14mm minmax(0,1fr)!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_TY_V3 + "\n" + CSS_TY_V4 + "\n" + CSS_TY_V5
