# -*- coding: utf-8 -*-
"""小六壬 专属图鉴扩展（v2）。

统一题头 .xl-cap 与墨线框，重设计六宫盘图（xl-pan）、读法图例三行（xl-legend）、
三步掐指（xl-steps）、六宫全表（xl-palaces：xl-orbit + xl-cards）、盘面影响总表
（xl-impact）、缺项与口径（xl-gaps）、七级评级 / 分项评分 / 提降档（xl-grade /
xl-scores / xl-why）、分歧并列与取舍理由（xl-diverge / xl-reasons）、应期刻度
（xl-timing）、四定二不定（xl-compass）、三段（xl-stages）、趋吉 / 避凶 / 风险边界
（xl-actions / xl-avoid / xl-bound）；并清理 def-list / art-ledger / sb-list /
zw-impact / at-options / at-stages / at-actions / div.tb 旧壳。
"""
import re
from bs4 import BeautifulSoup
from ._common import (txt, inner, esc, cap, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 03 小六壬：v2 专属图鉴（仅小六壬注入；统一题头 / 六宫盘图 / 读法图例 / 三步掐指 / 六宫全表 / 影响总表 / 缺项口径 / 评级评分 / 提降档 / 分歧取舍 / 应期 / 四定二不定 / 三段 / 趋避 / 边界） ===== */

/* —— 统一题头（.xl-cap） —— */
body .xl-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .xl-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .xl-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .xl-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .xl-legend,body .xl-steps,body .xl-palaces,body .xl-impact,body .xl-grade,
body .xl-scores,body .xl-why,body .xl-diverge,body .xl-reasons,body .xl-gaps,
body .xl-timing,body .xl-compass,body .xl-stages,
body figure.pan-card.xl-pan{
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

/* —— 1.1 六宫盘图（figure.pan-card.xl-pan） —— */
body figure.pan-card.xl-pan .pan-cap.xl-cap{display:flex!important;align-items:baseline!important;
 justify-content:space-between!important;gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;
 background:#FCFBF8!important;color:var(--ink)!important;border-bottom:.5pt solid var(--line)!important;
 text-align:left!important}
body figure.pan-card.xl-pan .pan-cap.xl-cap b{display:inline-flex!important;align-items:center!important;
 gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body figure.pan-card.xl-pan .pan-cap.xl-cap b::before{content:""!important;flex:0 0 auto!important;
 width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body figure.pan-card.xl-pan .pan-cap.xl-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}
body figure.xl-pan .w6-row{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;
 gap:1px!important;padding:0!important;background:var(--line)!important;border-bottom:.5pt solid var(--line)!important}
body figure.xl-pan .w6-cell{position:relative!important;display:flex!important;flex-direction:column!important;
 align-items:center!important;gap:.9mm!important;min-width:0!important;padding:4mm 1.2mm 3.2mm!important;
 border:0!important;border-radius:0!important;background:#fff!important}
body figure.xl-pan .w6-cell::before{content:""!important;position:absolute!important;left:0!important;top:0!important;
 width:100%!important;height:1.6mm!important;background:var(--wx-c,#C9CEC8)!important}
body figure.xl-pan .w6-cell.xl-wx-mu{--wx-c:var(--wx-mu-c);background:var(--wx-mu-s)!important}
body figure.xl-pan .w6-cell.xl-wx-huo{--wx-c:var(--wx-huo-c);background:var(--wx-huo-s)!important}
body figure.xl-pan .w6-cell.xl-wx-tu{--wx-c:var(--wx-tu-c);background:var(--wx-tu-s)!important}
body figure.xl-pan .w6-cell.xl-wx-jin{--wx-c:var(--wx-jin-c);background:var(--wx-jin-s)!important}
body figure.xl-pan .w6-cell.xl-wx-shui{--wx-c:var(--wx-shui-c);background:var(--wx-shui-s)!important}
body figure.xl-pan .w6-cell.hit{box-shadow:inset 0 -1.2pt 0 var(--fox-deep)!important}
body figure.xl-pan .w6-cell.main{box-shadow:inset 0 -2.4pt 0 var(--fox-deep)!important}
body figure.xl-pan .w6-cell b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.06em!important;line-height:1.2!important}
body figure.xl-pan .w6-cell span{font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.4!important}
body figure.xl-pan .w6-cell em{display:inline-block!important;margin:0!important;padding:.15mm 1.4mm!important;
 border:.5pt solid var(--fox-deep)!important;border-radius:0!important;background:#fff!important;
 color:var(--fox-deep)!important;font-style:normal!important;font-size:6.4pt!important;font-weight:700!important;
 line-height:1.5!important;white-space:nowrap!important}
body figure.xl-pan .w6-route{display:flex!important;align-items:center!important;gap:2.4mm!important;
 flex-wrap:wrap!important;padding:2.6mm 4mm!important;border-top:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body figure.xl-pan .w6-step{display:inline-flex!important;align-items:baseline!important;gap:1.4mm!important}
body figure.xl-pan .w6-step i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.14em!important;color:var(--faint)!important}
body figure.xl-pan .w6-step b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.3!important}
body figure.xl-pan .w6-arrow{color:var(--fox)!important;font-size:9pt!important}
body figure.xl-pan .pan-foot{display:flex!important;flex-wrap:wrap!important;gap:0 6mm!important;
 margin:0!important;padding:1.6mm 4mm 2mm!important;background:#fff!important;border-top:0!important}
body figure.xl-pan .pan-foot span{display:block!important;flex:1 1 calc(50% - 3mm)!important;
 min-width:calc(50% - 3mm)!important;padding:1.4mm 0!important;border:0!important;
 border-bottom:.5pt dotted var(--line2)!important;background:transparent!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}

/* —— 1.1 读法图例三行（xl-legend） —— */
body .xl-legend{display:flex!important;flex-direction:column!important}
body .xl-legend .xl-cap{margin:0!important}
body .xl-lg{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xl-lg:last-child{border-bottom:0!important}
body .xl-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .xl-lg-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .xl-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .xl-lg-v b{color:var(--ink)!important}

/* —— 1.2 三步掐指（xl-steps） —— */
body .xl-steps{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:0!important}
body .xl-steps .xl-cap{grid-column:1/-1!important;margin:0!important}
body .xl-step{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 4mm 2.8mm!important;border:0!important;border-right:.5pt solid var(--line)!important;background:#fff!important}
body .xl-step:last-child{border-right:0!important}
body .xl-step-k{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--fox-deep)!important}
body .xl-step-k::before{content:""!important;flex:0 0 auto!important;width:4mm!important;height:1pt!important;background:var(--fox-deep)!important}
body .xl-step-res{display:flex!important;align-items:baseline!important;gap:2mm!important;
 margin:1.4mm 0 1.6mm!important;padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .xl-step-res b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.1!important}
body .xl-step-res em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important}
body .xl-step-f{display:grid!important;grid-template-columns:15mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.4mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--ink2)!important}
body .xl-step-f i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .xl-step-f span{overflow-wrap:anywhere!important}
body .xl-step-f b{color:var(--ink)!important}
body .xl-step-f.formula span{font-family:var(--num)!important;font-size:6.8pt!important;line-height:1.75!important;color:var(--muted)!important}
body .xl-step-f.formula span b{color:var(--fox-deep)!important}

/* —— 1.3 六宫全表（xl-palaces：xl-orbit + xl-cards） —— */
body .xl-palaces{display:flex!important;flex-direction:column!important}
body .xl-palaces .xl-cap{margin:0!important}
body .xl-orbit{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;
 gap:1px!important;margin:0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--line)!important}
body .xl-on{position:relative!important;display:flex!important;flex-direction:column!important;
 align-items:center!important;gap:.8mm!important;min-width:0!important;padding:3.4mm 1mm 2.4mm!important;
 border:0!important;background:#fff!important}
body .xl-on::before{content:""!important;position:absolute!important;left:0!important;top:0!important;
 width:100%!important;height:1.4mm!important;background:var(--wx-c,#C9CEC8)!important}
body .xl-on.xl-wx-mu,body .xl-card.xl-wx-mu{--wx-c:var(--wx-mu-c)}
body .xl-on.xl-wx-huo,body .xl-card.xl-wx-huo{--wx-c:var(--wx-huo-c)}
body .xl-on.xl-wx-tu,body .xl-card.xl-wx-tu{--wx-c:var(--wx-tu-c)}
body .xl-on.xl-wx-jin,body .xl-card.xl-wx-jin{--wx-c:var(--wx-jin-c)}
body .xl-on.xl-wx-shui,body .xl-card.xl-wx-shui{--wx-c:var(--wx-shui-c)}
body .xl-on.hit{background:#FDF8F4!important;box-shadow:inset 0 -1.2pt 0 var(--fox-deep)!important}
body .xl-on-name{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
 color:var(--muted)!important;line-height:1.35!important}
body .xl-on.hit .xl-on-name{color:var(--ink)!important}
body .xl-on-mk{display:flex!important;gap:.8mm!important;min-height:3.4mm!important;flex-wrap:wrap!important;justify-content:center!important}
body .xl-on-mk em{font-style:normal!important;font-size:6pt!important;font-weight:700!important;line-height:1.4!important;
 padding:.05mm .9mm!important;border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;
 white-space:nowrap!important;background:#fff!important}
body .xl-cards{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;margin:0!important;background:var(--line)!important}
body .xl-card{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;border-top:2pt solid var(--wx-c,var(--line2))!important;background:#fff!important}
body .xl-card.hit{border-top:2pt solid var(--fox-deep)!important;background:#FDF8F4!important}
body .xl-card header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.3mm!important;border-bottom:.5pt solid var(--line)!important}
body .xl-card header b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.3!important}
body .xl-judge{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.15mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .xl-judge.ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .xl-judge.xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .xl-cf{display:grid!important;grid-template-columns:14mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.5mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--ink2)!important}
body .xl-cf:last-child{border-bottom:0!important}
body .xl-cf i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .xl-cf span{overflow-wrap:anywhere!important}
body .xl-cf b{color:var(--ink)!important}
body .xl-hit{margin-top:1mm!important;padding-top:1.2mm!important;border-top:.5pt solid var(--fox-deep)!important;
 font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--fox-deep)!important}

/* —— 1.3 缺项与口径（xl-gaps） —— */
body .xl-gaps{display:flex!important;flex-direction:column!important}
body .xl-gaps .xl-cap{margin:0!important}
body .xl-gap-row{padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xl-gap-row:last-child{border-bottom:0!important}
body .xl-gap-row.conflict{background:#FDF8F4!important;border-left:2pt solid var(--cinnabar)!important}
body .xl-gap-row.scope{border-left:2pt solid var(--ochre)!important}
body .xl-gaps .lead-p{margin:0!important;padding:0!important;border:0!important;background:transparent!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important}
body .xl-gaps .lead-p b{display:block!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.5!important;margin-bottom:.8mm!important}
body .xl-gaps .source-p.point{display:block!important;margin:0!important;padding:0!important;border:0!important;
 background:transparent!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .xl-gaps .source-p.point .p-label{display:block!important;width:auto!important;margin:0 0 .8mm!important;
 padding:0!important;border:0!important;background:transparent!important;font-family:var(--serif)!important;
 font-size:10pt!important;font-weight:700!important;line-height:1.5!important;color:var(--ink)!important}

/* —— 1.4 盘面影响总表（xl-impact） —— */
body .xl-impact{display:flex!important;flex-direction:column!important}
body .xl-impact .xl-cap{margin:0!important}
body .xl-iw-spectrum{padding:3.4mm 4mm 3.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .xl-iw-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;margin-bottom:2mm!important}
body .xl-iw-top b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.06em!important}
body .xl-iw-top span{font-family:var(--sans)!important;font-size:6.6pt!important;color:var(--muted)!important;letter-spacing:.04em!important}
body .xl-iw-bar{display:flex!important;height:2.6mm!important;gap:.5pt!important;background:var(--line2)!important}
body .xl-iw-bar i{display:block!important;height:100%!important}
body .xl-iw-bar i.foxt,body .xl-iw-legend i.foxt{background:var(--fox-deep)!important}
body .xl-iw-bar i.jade,body .xl-iw-legend i.jade{background:var(--jade-deep)!important}
body .xl-iw-bar i.blue,body .xl-iw-legend i.blue{background:var(--blue)!important}
body .xl-iw-bar i.mute,body .xl-iw-legend i.mute{background:var(--faint)!important}
body .xl-iw-legend{display:flex!important;flex-wrap:wrap!important;gap:1.4mm 4mm!important;margin-top:2mm!important;
 font-family:var(--sans)!important;font-size:6.6pt!important;color:var(--muted)!important;letter-spacing:.04em!important}
body .xl-iw-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .xl-iw-legend i{display:inline-block!important;width:1.4mm!important;height:1.4mm!important}
body .xl-iw-legend b{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;color:var(--ink)!important}
body .xl-iw-ghead{display:flex!important;align-items:center!important;gap:2mm!important;padding:2.2mm 4mm 1.8mm!important;
 border-top:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .xl-iw-ghead b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.08em!important}
body .xl-iw-ghead span{font-family:var(--sans)!important;font-size:6pt!important;color:var(--muted)!important;letter-spacing:.12em!important}
body .xl-iw-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .xl-iw-card{display:flex!important;flex-direction:column!important;gap:.7mm!important;
 flex:1 1 calc(50% - 1px)!important;min-width:calc(50% - 1px)!important;
 padding:2.8mm 3.6mm!important;border:0!important;background:#fff!important}
body .xl-iw-card.foxt{box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .xl-iw-card.jade{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .xl-iw-card.blue{box-shadow:inset 2pt 0 0 var(--blue)!important}
body .xl-iw-card.mute{box-shadow:inset 2pt 0 0 var(--faint)!important}
body .xl-iw-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .xl-iw-no{font-family:var(--num)!important;font-size:6.4pt!important;font-weight:600!important;
 color:var(--faint)!important;letter-spacing:.04em!important}
body .xl-iw-tag{display:inline-block!important;margin-left:auto!important;padding:.2mm 1.3mm!important;
 border:.5pt solid var(--line2)!important;background:#FCFBF8!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important}
body .xl-iw-card h5{margin:0!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .xl-iw-val{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--muted)!important}
body .xl-iw-val b{color:var(--ink2)!important}
body .xl-iw-desc{margin:.6mm 0 0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}

/* —— 5.2 七级评级（xl-grade） —— */
body .xl-grade{display:flex!important;flex-direction:column!important}
body .xl-grade .xl-cap{margin:0!important}
body .xl-grade-h{display:flex!important;align-items:baseline!important;gap:3mm!important;flex-wrap:wrap!important;
 padding:3.4mm 4mm 2.2mm!important}
body .xl-grade-h span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--faint)!important}
body .xl-grade-h b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important;letter-spacing:.04em!important}
body .xl-grade-h em{font-style:normal!important;font-family:var(--serif)!important;font-size:19pt!important;
 font-weight:700!important;color:var(--ink)!important;margin-left:auto!important;line-height:1!important}
body .xl-grade-h em i{font-style:normal!important;font-family:var(--num)!important;font-size:8pt!important;
 font-weight:600!important;color:var(--muted)!important;margin-left:.8mm!important}
body .xl-grade-bar{display:grid!important;grid-template-columns:repeat(7,minmax(0,1fr))!important;gap:1px!important;
 margin:0 4mm 3.2mm!important;background:var(--line)!important;border:.5pt solid var(--line2)!important}
body .xl-grade-bar span{padding:1.8mm 0 1.6mm!important;text-align:center!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;color:var(--muted)!important;line-height:1.4!important}
body .xl-grade-bar span.on{background:var(--fox-deep)!important;color:#fff!important;font-weight:700!important}

/* —— 5.2 分项评分（xl-scores） —— */
body .xl-scores{display:flex!important;flex-direction:column!important}
body .xl-scores .xl-cap{margin:0!important}
body .xl-sc-row{display:flex!important;flex-direction:column!important;gap:1.4mm!important;
 padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xl-sc-row:last-child{border-bottom:0!important}
body .xl-sc-h{display:flex!important;align-items:baseline!important;gap:2.4mm!important}
body .xl-sc-h b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important}
body .xl-sc-h span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--faint)!important}
body .xl-sc-h em{font-style:normal!important;margin-left:auto!important;font-family:var(--serif)!important;
 font-size:14pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1!important}
body .xl-sc-track{display:block!important;height:1.6mm!important;background:var(--line)!important;border:0!important}
body .xl-sc-track i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body .xl-sc-row:nth-child(3) .xl-sc-track i{background:var(--jade-deep)!important}
body .xl-sc-row:nth-child(4) .xl-sc-track i{background:var(--ochre)!important}
body .xl-sc-row:nth-child(5) .xl-sc-track i{background:var(--blue)!important}

/* —— 5.2 提档 / 降档说明（xl-why） —— */
body .xl-why{display:flex!important;flex-direction:column!important}
body .xl-why .xl-cap{margin:0!important}
body .xl-why-item{display:grid!important;grid-template-columns:11mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xl-why-item:last-child{border-bottom:0!important}
body .xl-why-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:8.6mm!important;height:8.6mm!important;margin-top:.2mm!important;background:var(--cinnabar)!important;
 color:#fff!important;font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 line-height:1!important;transform:rotate(-2deg)!important}
body .xl-why-item.ji .xl-why-no{background:var(--jade-deep)!important}
body .xl-why-b{display:flex!important;flex-direction:column!important;gap:.8mm!important;min-width:0!important}
body .xl-why-tag{align-self:flex-start!important;padding:.1mm 1.4mm!important;border:.5pt solid var(--cinnabar)!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--cinnabar)!important}
body .xl-why-item.ji .xl-why-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .xl-why-b b{display:block!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .xl-why-b p{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}

/* —— 6.1 / 6.3 / 6.7 分歧并列（xl-diverge） —— */
body .xl-diverge{display:flex!important;flex-direction:column!important}
body .xl-diverge .xl-cap{margin:0!important}
body .xl-dv-grid{display:flex!important;flex-wrap:wrap!important;
 gap:1px!important;background:var(--line)!important}
body .xl-dv{display:flex!important;flex-direction:column!important;
 flex:1 1 calc(33.333% - 1px)!important;min-width:calc(33.333% - 1px)!important;
 padding:3mm 3.6mm 2.8mm!important;border-top:2pt solid var(--ochre)!important;background:#fff!important}
body .xl-diverge.xl-dv-2 .xl-dv-grid>.xl-dv{flex-basis:calc(50% - 1px)!important;min-width:calc(50% - 1px)!important}
body .xl-dv.take{border-top-color:var(--fox-deep)!important;background:#FDF8F4!important}
body .xl-dv.off{border-top-color:var(--faint)!important;background:#FCFBF8!important}
body .xl-dv-h{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .xl-dv-h b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.45!important}
body .xl-dv-h b b{font-size:11pt!important}
body .xl-dv-stamp{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.15mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .xl-dv.take .xl-dv-stamp{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .xl-dv.off .xl-dv-stamp{border-color:var(--faint)!important;color:var(--muted)!important}
body .xl-dv-f{display:grid!important;grid-template-columns:18mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.4mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .xl-dv-f i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .xl-dv-f span{overflow-wrap:anywhere!important}
body .xl-dv-f b{color:var(--ink)!important}
body .xl-dv-v{display:block!important;margin-top:1mm!important;padding:1.6mm 2mm!important;
 background:var(--fox-wash)!important;border-left:2pt solid var(--fox-deep)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important}
body .xl-dv-v i{display:inline-block!important;margin-right:1.8mm!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .xl-dv.off .xl-dv-v{background:var(--paper-deep)!important;border-left-color:var(--line2)!important}
body .xl-dv.off .xl-dv-v i{color:var(--muted)!important}

/* —— 6.1 / 6.3 / 6.7 取舍理由（xl-reasons） —— */
body .xl-reasons{display:flex!important;flex-direction:column!important}
body .xl-reasons .xl-cap{margin:0!important}
body .xl-rs-row{display:grid!important;grid-template-columns:30mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.6mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .xl-rs-row:nth-child(even){background:#FCFBF8!important}
body .xl-rs-row:last-child{border-bottom:0!important}
body .xl-rs-k{display:flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.5!important}
body .xl-rs-k::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .xl-rs-v{font-family:var(--serif)!important;font-size:8.3pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important}
body .xl-rs-v b{color:var(--ink)!important}

/* —— 8.1 应期刻度（xl-timing） —— */
body .xl-timing{display:flex!important;flex-direction:column!important}
body .xl-timing .xl-cap{margin:0!important}
body .xl-tm-head{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;
 gap:1.4mm 4mm!important;padding:3mm 4mm 2.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .xl-tm-head i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--muted)!important}
body .xl-tm-head b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.15!important}
body .xl-tm-head span{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important}
body .xl-beads{display:flex!important;align-items:center!important;gap:4mm!important;
 padding:3mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .xl-bead{display:flex!important;flex-direction:column!important;align-items:center!important;gap:1.2mm!important}
body .xl-bead b{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:9mm!important;height:9mm!important;border:1pt solid var(--ink)!important;border-radius:0!important;
 background:#fff!important;font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;color:var(--ink)!important}
body .xl-bead em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;color:var(--muted)!important;letter-spacing:.04em!important}
body .xl-beads>i{flex:1!important;height:.5pt!important;background:var(--line2)!important}
body .xl-tm-grid{display:grid!important;grid-template-columns:1fr 1fr!important;gap:0 8mm!important;padding:1.4mm 4mm 2mm!important}
body .xl-tm-f{display:grid!important;grid-template-columns:18mm minmax(0,1fr)!important;gap:2.4mm!important;
 align-items:baseline!important;padding:1.8mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important}
body .xl-tm-f:last-child{border-bottom:0!important}
body .xl-tm-f i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .xl-tm-f span{overflow-wrap:anywhere!important}
body .xl-tm-f b{color:var(--ink)!important}
body .xl-tm-f em{font-style:normal!important;font-size:7.4pt!important;line-height:1.68!important;color:var(--muted)!important}

/* —— 8.2 四定二不定（xl-compass） —— */
body .xl-compass{display:flex!important;flex-direction:column!important}
body .xl-compass .xl-cap{margin:0!important}
body .xl-compass-grid{display:grid!important;grid-template-columns:1fr 1fr!important;gap:1px!important;background:var(--line)!important}
body .xl-cp-col{padding:3mm 4mm 2.8mm!important;background:#fff!important}
body .xl-cp-col header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .xl-cp-col header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .xl-cp-col.can header b{color:var(--jade-deep)!important}
body .xl-cp-col.cannot header b{color:var(--ochre)!important}
body .xl-cp-col header span{margin-left:auto!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;color:var(--muted)!important}
body .xl-cp-list{display:flex!important;flex-wrap:wrap!important;gap:1.6mm 2mm!important;padding:2.4mm 0 0!important}
body .xl-cp-chip{display:inline-flex!important;align-items:baseline!important;gap:1mm!important;
 padding:1.2mm 2.2mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:600!important;color:var(--ink)!important}
body .xl-cp-chip em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .xl-cp-col.can .xl-cp-chip{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .xl-cp-col.can .xl-cp-chip em{color:var(--jade-deep)!important}
body .xl-cp-col.cannot .xl-cp-chip{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .xl-cp-col.cannot .xl-cp-chip em{color:var(--ochre)!important}
body .xl-cp-hit{display:flex!important;gap:3mm!important;align-items:baseline!important;margin:0!important;
 padding:2.4mm 4mm 2.8mm!important;border-top:.5pt solid var(--line)!important;background:#FDF8F4!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .xl-cp-hit i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;white-space:nowrap!important}
body .xl-cp-hit b{color:var(--cinnabar)!important}

/* —— 8.3 三段（xl-stages） —— */
body .xl-stages{display:flex!important;flex-direction:column!important}
body .xl-stages .xl-cap{margin:0!important}
body .xl-st-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .xl-stage{display:flex!important;flex-direction:column!important;gap:1.2mm!important;min-width:0!important;
 padding:3.4mm 4mm 3mm!important;border-top:2pt solid var(--line2)!important;background:#fff!important}
body .xl-stage.ji{border-top-color:var(--jade-deep)!important}
body .xl-stage.xiong{border-top-color:var(--cinnabar)!important;background:#FDF8F4!important}
body .xl-stage-k{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--muted)!important}
body .xl-stage-h{display:flex!important;align-items:baseline!important;gap:2mm!important}
body .xl-stage-h b{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.2!important}
body .xl-stage.ji .xl-stage-h b{color:var(--jade-deep)!important}
body .xl-stage.xiong .xl-stage-h b{color:var(--cinnabar)!important}
body .xl-stage-h em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body .xl-stage-p{margin:0!important;padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.74!important;color:var(--ink2)!important}

/* —— 9.1 / 9.2 趋吉避凶：金标行动盘（GOLD_UI_CSS 提供 .art-board 结构），注脚标签样式 —— */
body .art-board .artb-note i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.12em!important;
 color:var(--fox-deep)!important;flex:0 0 auto}
body .art-board--bi .artb-note i{color:var(--cinnabar)!important}

/* —— 全报告空白格清零：确定性标注 at-cert 改弹性换行（末行自动拉满） —— */
body .at-cert{display:flex!important;flex-wrap:wrap!important;gap:3.6mm 6mm!important}
body .at-cert>.ac-item{flex:1 1 calc(50% - 3mm)!important;min-width:calc(50% - 3mm)!important}
/* 单段白话总结（无 bh-list 时）收掉导语底部留白 */
body .bh-summary .bh-lead:last-child{margin-bottom:0!important}

@media (max-width:760px){
 body figure.xl-pan .w6-row{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body figure.xl-pan .pan-foot span{flex-basis:100%!important;min-width:100%!important}
 body .xl-steps{grid-template-columns:1fr!important}
 body .xl-step{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .xl-orbit{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body .xl-cards{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .xl-iw-card{flex-basis:100%!important;min-width:100%!important}
 body .xl-dv{flex-basis:100%!important;min-width:100%!important}
 body .xl-diverge.xl-dv-2 .xl-dv-grid>.xl-dv{flex-basis:100%!important;min-width:100%!important}
 body .xl-st-grid{grid-template-columns:1fr!important}
 body .xl-tm-grid{grid-template-columns:1fr!important}
 body .xl-compass-grid{grid-template-columns:1fr!important}
 body .xl-lg,body .xl-rs-row,body .xl-why-item{grid-template-columns:1fr!important;gap:1.4mm!important}
 body .at-cert>.ac-item{flex-basis:100%!important;min-width:100%!important}
}
"""

_WX = {"木": "mu", "火": "huo", "土": "tu", "金": "jin", "水": "shui"}
_JUDGE = {"大安": "ji", "留连": "xiong", "速喜": "ji", "赤口": "xiong", "小吉": "ji", "空亡": "xiong"}
_IMP_RENAME = {
    "zwi-spectrum": "xl-iw-spectrum", "zwi-spec-top": "xl-iw-top",
    "zwi-bar": "xl-iw-bar", "zwi-legend": "xl-iw-legend",
    "zwi-group": "xl-iw-group", "zwi-group-h": "xl-iw-ghead",
    "zwi-grid": "xl-iw-grid", "zwi-card": "xl-iw-card",
    "zwi-no": "xl-iw-no", "zwi-tag": "xl-iw-tag",
    "zwi-val": "xl-iw-val", "zwi-desc": "xl-iw-desc",
}


def _find_h3(soup, prefix):
    for h in soup.find_all("h3"):
        if txt(h).startswith(prefix):
            return h
    return None


def _siblings_until_break(el):
    out = []
    s = el.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        out.append(s)
        s = s.find_next_sibling()
    return out


def _wx_from_text(t):
    t = (t or "").strip()
    for k in ("木", "火", "土", "金", "水"):
        if t.startswith(k):
            return _WX[k]
    return ""


def _polish_pan(soup):
    fig = soup.select_one("figure.pan-card")
    if fig is None:
        return
    cls = list(fig.get("class") or [])
    if "xl-pan" not in cls:
        fig["class"] = cls + ["xl-pan"]
    cap = fig.find("figcaption", class_="pan-cap")
    if cap is not None and "xl-cap" not in (cap.get("class") or []):
        cap.clear()
        cap["class"] = ["pan-cap", "xl-cap"]
        holder = soup_of(
            '<div><b>六宫盘图</b><span>大安 → 留连 → 速喜 → 赤口 → 小吉 → 空亡 —— 月 → 日 → 时连续顺数 · 最终以时宫为断</span></div>')
        for ch in list(holder.contents):
            cap.append(ch)
    for cell in fig.select(".w6-cell"):
        sp = cell.find("span")
        wx = _wx_from_text(txt(sp))
        if wx and ("xl-wx-" + wx) not in (cell.get("class") or []):
            cell["class"] = list(cell.get("class") or []) + ["xl-wx-" + wx]
        for em in cell.find_all("em"):
            s = txt(em)
            mark = ""
            if "月" in s:
                mark = "● "
            elif "日" in s:
                mark = "▲ "
            elif "时" in s:
                mark = "★ "
            if mark and not s.startswith(mark.strip()):
                em.string = mark + s


def _polish_legend(soup):
    dl = soup.select_one("div.def-list")
    if dl is None:
        return
    cards = []
    for r in dl.select(".def-row"):
        k = txt(r.select_one(".def-k"))
        v_el = r.select_one(".def-v")
        vh = inner(v_el) if v_el is not None else ""
        if k or vh:
            cards.append(f'<article class="xl-lg"><span class="xl-lg-k">{esc(k)}</span>'
                         f'<p class="xl-lg-v">{vh}</p></article>')
    # 第三行：从盘面注入「本术要点」
    fig = soup.select_one("figure.pan-card")
    steps = []
    if fig is not None:
        for st in fig.select(".w6-route .w6-step"):
            lab = txt(st.find("i"))
            val = txt(st.find("b"))
            if lab or val:
                steps.append(f"{lab} {val}".strip())
    if steps:
        lead = " → ".join(steps)
        tail = steps[-1].split(" ")[-1] if steps else ""
        ftxt = ("六宫环序：大安 → 留连 → 速喜 → 赤口 → 小吉 → 空亡。<b>本盘</b>："
                + esc(lead) + "（最终以时宫为断＝" + esc(tail) + "）。<b>要点</b>：月看起因、日看过程、时看结果；三步连续顺数，不跳数、不重起。")
        cards.append(f'<article class="xl-lg"><span class="xl-lg-k">本术要点</span>'
                     f'<p class="xl-lg-v">{ftxt}</p></article>')
    if not cards:
        return
    new = soup_of('<div class="xl-legend"><div class="xl-cap"><b>盘图读法</b>'
                  '<span>读法 · 符号 · 本术要点 —— 六宫环与三宫落点怎么看</span></div>'
                  + "".join(cards) + "</div>")
    dl.replace_with(new)


def _polish_palaces(soup):
    pal = soup.select_one(".xl-palaces")
    if pal is not None:
        cap(pal, "六宫全表 · 本盘落宫",
            "六宫成环：大安 → 留连 → 速喜 → 赤口 → 小吉 → 空亡 —— 本盘落宫标出，其余五宫只作对照", "xl-cap")
        wxmap = {"大安": "mu", "留连": "shui", "速喜": "huo", "赤口": "jin", "小吉": "mu", "空亡": "tu"}
        for on in pal.select(".xl-on"):
            nm = txt(on.select_one(".xl-on-name"))
            if nm in wxmap and ("xl-wx-" + wxmap[nm]) not in (on.get("class") or []):
                on["class"] = list(on.get("class") or []) + ["xl-wx-" + wxmap[nm]]
        for card in pal.select(".xl-card"):
            wx = ""
            for cf in card.select(".xl-cf"):
                if "五行" in txt(cf.find("i")):
                    wx = _wx_from_text(txt(cf.find("span")))
                    break
            if wx and ("xl-wx-" + wx) not in (card.get("class") or []):
                card["class"] = list(card.get("class") or []) + ["xl-wx-" + wx]


def _polish_gaps(soup):
    h3 = _find_h3(soup, "1.3")
    if h3 is None:
        return
    lead = point = None
    for s in _siblings_until_break(h3):
        cls = s.get("class") or []
        if "lead-p" in cls and lead is None:
            lead = s
        elif "source-p" in cls and "point" in cls and point is None:
            point = s
    if lead is None and point is None:
        return
    wrap = soup_of('<div class="xl-gaps"><div class="xl-cap"><b>缺项与口径声明</b>'
                   '<span>盘面与文档冲突 · 未落宫的口径 —— 不把「未中」当「没有」</span></div></div>')
    (lead if lead is not None else point).insert_before(wrap)
    for node, tone in ((lead, "conflict"), (point, "scope")):
        if node is None:
            continue
        row = soup_of(f'<div class="xl-gap-row {tone}"></div>')
        wrap.append(row)
        row.append(node.extract())


def _polish_impact(soup):
    for imp in list(soup.select(".zw-impact")):
        in_details = imp.find_parent("details") is not None
        imp["class"] = ["xl-impact"]
        for el in imp.find_all(True):
            cls = el.get("class") or []
            newc = [_IMP_RENAME.get(c, c) for c in cls]
            if newc != cls:
                el["class"] = newc
        if in_details:
            cap(imp, "盘面影响 · 细节八项",
                "应期刻度 · 取象补充 · 自检记录 —— 按决定力分层", "xl-cap")
        else:
            cap(imp, "盘面影响总表",
                "八列盘面因素 · 按决定力分层 —— 决定 / 修正 / 刻度 / 取象 / 无影响", "xl-cap")


def _polish_grade_scores(soup):
    h3 = _find_h3(soup, "5.2")
    if h3 is not None and soup.select_one(".xl-grade") is None:
        sibs = _siblings_until_break(h3)
        score = grade = ""
        for s in sibs:
            m = re.search(r"合计\s*(\d+)\s*→\s*([\u4e00-\u9fff]{2})", txt(s))
            if m:
                score, grade = m.group(1), m.group(2)
                break
        if not grade:
            m = re.search(r"七级评级[：:]\s*([\u4e00-\u9fff]{2})", txt(h3))
            if m:
                grade = m.group(1)
        if not score:
            m = re.search(r"(\d+)\s*/\s*100", txt(h3) + " " + " ".join(txt(x) for x in sibs))
            if m:
                score = m.group(1)
        if grade:
            ranks = ["上上", "上吉", "中上", "中平", "中下", "下平", "下下"]
            spans = "".join(
                f'<span class="{"on" if n == grade else ""}">{n}</span>' for n in ranks)
            g = soup_of(
                '<div class="xl-grade"><div class="xl-cap"><b>七级评级</b>'
                '<span>上上 90–100｜上吉 80–89｜中上 70–79｜中平 60–69｜中下 50–59｜下平 40–49｜下下 0–39</span></div>'
                f'<div class="xl-grade-h"><span>本盘落档</span><b>{esc(grade)}</b>'
                f'<em>{esc(score or "—")}<i>/100</i></em></div>'
                f'<div class="xl-grade-bar">{spans}</div></div>')
            target = soup.select_one(".sb-list")
            if target is not None:
                target.insert_before(g)
            else:
                h3.insert_after(g)
    for sb in list(soup.select(".sb-list")):
        rows = []
        for r in sb.select(".sb-row"):
            name = txt(r.select_one(".sb-name"))
            mx = txt(r.select_one(".sb-num"))
            got = txt(r.find("p"))
            pct = ""
            try:
                pct = str(max(0, min(100, int(round(float(got) / float(mx) * 100)))))
            except Exception:
                pct = ""
            track = f'<div class="xl-sc-track"><i style="width:{pct}%"></i></div>' if pct else '<div class="xl-sc-track"><i style="width:0%"></i></div>'
            rows.append(f'<article class="xl-sc-row"><div class="xl-sc-h"><b>{esc(name)}</b>'
                        f'<span>满分 {esc(mx)}</span><em>{esc(got)}</em></div>{track}</article>')
        if not rows:
            continue
        new = soup_of('<div class="xl-scores"><div class="xl-cap"><b>层次精讲 · 分项评分</b>'
                      '<span>落宫档 · 三宫时序 · 组合判定 · 应期可判 —— 四项得分与满分对照</span></div>'
                      + "".join(rows) + "</div>")
        sb.replace_with(new)


def _polish_why(soup):
    for led in list(soup.select(".art-ledger--tiers")):
        rows = []
        for li in led.select(".art-li"):
            cls = li.get("class") or []
            tone = "ji" if "ji" in cls else ("xiong" if "xiong" in cls else "")
            no = txt(li.select_one(".art-li-no")) or f"{len(rows) + 1:02d}"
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
            if not (title or body):
                continue
            rows.append(
                f'<div class="xl-why-item {tone}"><span class="xl-why-no">{esc(no)}</span>'
                f'<div class="xl-why-b">{f"<span class=xl-why-tag>{esc(tag)}</span>" if tag else ""}'
                f'<b>{esc(title)}</b><p>{body}</p></div></div>')
        if not rows:
            continue
        new = soup_of('<div class="xl-why"><div class="xl-cap"><b>层次精讲 · 提档 / 降档说明</b>'
                      '<span>为什么不是上一档 · 为什么不是下一档 · 差一口气在哪</span></div>'
                      + "".join(rows) + "</div>")
        led.replace_with(new)


def _section_sub(h3, opt):
    sib = h3.find_next_sibling()
    while sib is not None and sib is not opt and sib.name not in ("h2", "h3"):
        t = txt(sib)
        m = re.search(r"（([^（）]*核心分歧[^（）]*)）", t)
        if m:
            return m.group(1).strip()
        sib = sib.find_next_sibling()
    ht = txt(h3)
    sub = re.sub(r"^\d+(\.\d+)?\s*", "", ht)
    sub = re.sub(r"^分歧并列[：:]\s*", "", sub)
    return sub.strip()


def _polish_diverge(soup):
    for opt in list(soup.select(".at-options")):
        h3 = opt.find_previous("h3")
        if h3 is None:
            continue
        cards = []
        for a in opt.select("article.ato"):
            tone = "off" if "off" in (a.get("class") or []) else "take"
            h = a.find("header")
            b = h.find("b") if h is not None else None
            title = txt(b) if b is not None else ""
            stamp_el = h.select_one(".ato-stamp") if h is not None else None
            stamp = txt(stamp_el) if stamp_el is not None else ("取" if tone == "take" else "不取")
            fs = []
            for f in a.select(".ato-f"):
                i_el = f.find("i")
                s_el = f.find("span")
                fs.append(f'<div class="xl-dv-f"><i>{esc(txt(i_el))}</i>'
                          f'<span>{inner(s_el) if s_el is not None else ""}</span></div>')
            v = a.select_one(".ato-v")
            vh = inner(v) if v is not None else ""
            cards.append(
                f'<article class="xl-dv {tone}"><header class="xl-dv-h"><b>{esc(title)}</b>'
                f'<em class="xl-dv-stamp">{esc(stamp)}</em></header>{"".join(fs)}'
                f'<div class="xl-dv-v">{vh}</div></article>')
        if not cards:
            continue
        sub = _section_sub(h3, opt)
        extra = " xl-dv-2" if "cols2" in (opt.get("class") or []) else ""
        new = soup_of(
            f'<div class="xl-diverge{extra}"><div class="xl-cap"><b>分歧并列 · 并列不择一</b>'
            f'<span>{esc(sub)}</span></div><div class="xl-dv-grid">{"".join(cards)}</div></div>')
        opt.replace_with(new)


def _polish_reasons(soup):
    for dl in list(soup.select("div.def-list")):
        h3 = dl.find_previous("h3")
        if h3 is None or not re.match(r"^6\.[137]", txt(h3)):
            continue
        rows = []
        for r in dl.select(".def-row"):
            k = txt(r.select_one(".def-k"))
            v_el = r.select_one(".def-v")
            vh = inner(v_el) if v_el is not None else ""
            if k or vh:
                rows.append(f'<div class="xl-rs-row"><span class="xl-rs-k">{esc(k)}</span>'
                            f'<div class="xl-rs-v">{vh}</div></div>')
        if not rows:
            continue
        new = soup_of('<div class="xl-reasons"><div class="xl-cap"><b>取舍理由 · 校验价值</b>'
                      '<span>各判什么 · 取谁为什么 · 另一说留作什么校验</span></div>'
                      + "".join(rows) + "</div>")
        dl.replace_with(new)


def _polish_stages(soup):
    for st in list(soup.select(".at-stages")):
        cards = []
        ats = st.select(".ats")
        for a in ats:
            k = txt(a.select_one(".ats-k"))
            b_el = a.select_one(".ats-b")
            b = txt(b_el.find("b")) if b_el is not None and b_el.find("b") is not None else ""
            em = txt(b_el.find("em")) if b_el is not None and b_el.find("em") is not None else ""
            p_el = a.find("p")
            p = inner(p_el) if p_el is not None else ""
            tone = _JUDGE.get(b, "")
            cards.append(f'<article class="xl-stage {tone}"><span class="xl-stage-k">{esc(k)}</span>'
                         f'<header class="xl-stage-h"><b>{esc(b)}</b><em>{esc(em)}</em></header>'
                         f'<p class="xl-stage-p">{p}</p></article>')
        if not cards:
            continue
        new = soup_of('<div class="xl-stages"><div class="xl-cap"><b>事态进度三段</b>'
                      '<span>已发生（月宫 · 因）→ 现在（日宫 · 过程）→ 将发生（时宫 · 果，最终断）</span></div>'
                      '<div class="xl-st-grid">' + "".join(cards) + "</div></div>")
        st.replace_with(new)


def _polish_actions(soup):
    for act in list(soup.select(".at-actions")):
        items = []
        for a in act.select(".ata-item"):
            k = txt(a.select_one(".ata-k"))
            main_el = a.select_one(".ata-main")
            main = inner(main_el) if main_el is not None else ""
            why_el = a.select_one(".ata-why")
            why = inner(why_el) if why_el is not None else ""
            if not (k or main or why):
                continue
            items.append({"title": esc(k), "body": main, "note": why})
        if not items:
            continue
        html = board_html(
            "xl-actions", "ji", "趋吉",
            "趋吉行动图版 · 对应时宫小吉「凡事皆和合」—— 每条附「据」，按盘面信号排优先级",
            items)
        act.replace_with(soup_of(html))


def _polish_avoid(soup):
    for led in list(soup.select(".art-ledger--conditions")):
        items = []
        for li in led.select(".art-li"):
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
            if not (title or body):
                continue
            note = f'<i>{esc(tag)}</i>' if tag else ""
            items.append({"title": esc(title), "body": body, "note": note})
        if not items:
            continue
        html = board_html(
            "xl-avoid", "bi", "避凶",
            "避凶红线 · 对应日宫留连「拖、不明、防口舌」—— 触碰即败，不碰才有回旋",
            items)
        led.replace_with(soup_of(html))


def _polish_summary(soup):
    h3 = _find_h3(soup, "9.3")
    if h3 is None:
        return
    p = None
    for s in _siblings_until_break(h3):
        if s.name == "p" and "source-p" in (s.get("class") or []):
            p = s
            break
    if p is None:
        return
    m = re.match(r"^\s*(\d+\.\d+)", txt(h3))
    num = m.group(1) if m else "9.3"
    sec = soup_of(summary_html(num, inner(p), [], title="白话总结",
                               sub="给你自己看的一段", kicker="白话 · 说人话"))
    p.replace_with(sec)
    h3.decompose()


def _polish_bound(soup):
    h2 = None
    for h in soup.find_all("h2"):
        if "风险边界" in txt(h):
            h2 = h
            break
    if h2 is None:
        return
    article = wrapper = blockquote = None
    s = h2.find_next_sibling()
    while s is not None and s.name != "h2":
        cls = s.get("class") or []
        if s.name == "article" and "verdict-card" in cls:
            article = s
        elif s.name == "blockquote" and "art-note-line" in cls:
            blockquote = s
        elif s.name == "div" and ("xl-bound" in cls or s.select_one("article.verdict-card")):
            wrapper = s
            article = s.select_one("article.verdict-card")
            bq = s.select_one("blockquote.art-note-line")
            if blockquote is None and bq is not None:
                blockquote = bq
        s = s.find_next_sibling()
    if article is None:
        return
    head = "逐句落到本盘"
    hc = article.select_one(".vc-head")
    if hc is not None and txt(hc):
        head = txt(hc)
    entries = []
    for p in article.select(".vc-body > p.source-p"):
        cls = p.get("class") or []
        pl = p.select_one(".p-label")
        if "point" in cls and pl is not None:
            label = txt(pl)
            key = p.get("data-key") or "default"
            pl.extract()
            entries.append({"label": label, "text": inner(p), "key": key})
        else:
            entries.append({"text": inner(p)})
    if not entries:
        return
    disclaimer = inner(blockquote) if blockquote is not None else ""
    new_html = risk_html(entries, root_cls="xl-bound", disclaimer=disclaimer, head=head)
    target = wrapper if wrapper is not None else article
    for n in frag(new_html):
        target.insert_before(n)
    if blockquote is not None:
        blockquote.decompose()
    target.decompose()


def _polish_tb(soup):
    for tb in list(soup.select("div.tb")):
        kids = [k for k in tb.children if getattr(k, "name", None)]
        if not kids:
            tb.decompose()
            continue

        def _ok(k):
            cls = [str(c) for c in (k.get("class") or [])]
            if "tbl-cap" in cls:
                return True
            return any(c.startswith(("xl-", "at-", "art-")) for c in cls)

        if all(_ok(k) for k in kids):
            for k in list(kids):
                if "tbl-cap" in (k.get("class") or []):
                    k.decompose()
                    continue
                tb.insert_before(k)
            tb.decompose()


def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    if soup is None:
        return
    _polish_pan(soup)
    _polish_legend(soup)
    _polish_palaces(soup)
    _polish_gaps(soup)
    _polish_impact(soup)
    _polish_grade_scores(soup)
    _polish_why(soup)
    _polish_diverge(soup)
    _polish_reasons(soup)
    _polish_stages(soup)
    _polish_actions(soup)
    _polish_avoid(soup)
    _polish_summary(soup)
    _polish_bound(soup)

    # 既有专属组件统一题头
    for sel, title, sub in [
        (".xl-steps", "三步掐指",
         "第一步·月（因）→ 第二步·日（过程）→ 第三步·时（果 · 最终断）—— 连续顺数，不跳不重起"),
        (".xl-timing", "应期刻度",
         "快慢档 · 谋事数刻度 · 前段坎 · 不给的东西 —— 只给窗口，不给日期"),
        (".xl-compass", "四定二不定",
         "能定方三宫（大安 · 速喜 · 赤口）· 不能定方三宫（留连 · 空亡 · 小吉）—— 本盘踩线核查"),
    ]:
        el = soup.select_one(sel)
        cap(el, title, sub, "xl-cap")

    _polish_tb(soup)
