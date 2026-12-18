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
/* 补齐公用令牌缺项：--blue / --blue-soft（刻度级专用，基础令牌未定义，避免无色可用） */
body[data-shufa="xiaoliuren"]{--blue:#3A6C97;--blue-soft:#EAF1F7}

/* —— 统一题头（.xl-cap）：无方块，左竖线题签 + 大留白题眉 —— */
body .xl-cap{display:flex!important;align-items:flex-end!important;justify-content:space-between!important;
 gap:4mm!important;padding:3mm 4.2mm 2.2mm!important;background:#fff!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .xl-cap b{display:inline-flex!important;align-items:center!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--ink)!important;line-height:1.28!important;
 padding-left:2.8mm!important;border-left:2.2pt solid var(--fox-deep)!important}
body .xl-cap b::before{display:none!important;content:none!important}
body .xl-cap span{font-family:var(--sans)!important;font-size:5.7pt!important;font-weight:600!important;
 letter-spacing:.08em!important;color:var(--faint)!important;line-height:1.55!important;text-align:right!important}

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
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--ink)!important;line-height:1.28!important;
 padding-left:2.8mm!important;border-left:2.2pt solid var(--fox-deep)!important}
body figure.pan-card.xl-pan .pan-cap.xl-cap b::before{display:none!important;content:none!important}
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
/* 三宫路径条：本盘路径 → 三枚落点签（末签=时宫最终，狐橙顶线） */
body figure.xl-pan .w6-route{display:flex!important;align-items:center!important;gap:1.6mm 1.8mm!important;
 flex-wrap:wrap!important;padding:2.8mm 4.6mm!important;border-top:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body figure.xl-pan .w6-route::before{content:"本盘路径"!important;flex:0 0 auto!important;
 margin-right:1.6mm!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:800!important;letter-spacing:.18em!important;color:var(--faint)!important;line-height:1.6!important}
body figure.xl-pan .w6-step{display:inline-flex!important;align-items:baseline!important;gap:1.6mm!important;
 padding:1mm 2.8mm 1.2mm!important;border:.5pt solid var(--line2)!important;background:#fff!important}
body figure.xl-pan .w6-step i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.1pt!important;
 font-weight:800!important;letter-spacing:.12em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body figure.xl-pan .w6-step b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.25!important;letter-spacing:.04em!important}
body figure.xl-pan .w6-step:last-child{border-color:var(--fox-deep)!important;background:#FDF8F4!important;
 box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body figure.xl-pan .w6-step:last-child b{color:var(--fox-deep)!important}
body figure.xl-pan .w6-arrow{font-style:normal!important;font-family:var(--num)!important;
 color:var(--fox)!important;font-size:8.6pt!important;font-weight:700!important;line-height:1!important}
/* —— 1.1 盘脚注（pan-foot）：图注账册（纸白底、发丝线、无小方块） —— */
body figure.pan-card.xl-pan .pan-foot{display:flex!important;flex-direction:column!important;gap:0!important;
 margin:0!important;padding:0!important;background:#fff!important;border-top:.5pt solid var(--line2)!important;
 border-bottom:0!important}
body figure.pan-card.xl-pan .pan-foot span::before{display:none!important;content:none!important}
body figure.pan-card.xl-pan .xl-ft-notes{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0!important;padding:0!important;background:#fff!important}
body figure.pan-card.xl-pan .xl-ft-row{display:grid!important;grid-template-columns:16mm minmax(0,1fr)!important;
 gap:2.4mm!important;align-items:baseline!important;padding:2.2mm 4.6mm 2mm!important;
 border-bottom:.5pt dotted var(--line2)!important;background:#fff!important}
body figure.pan-card.xl-pan .xl-ft-row.wide{grid-column:1/-1!important;padding:2.6mm 4.6mm 2.4mm!important}
body figure.pan-card.xl-pan .xl-ft-row.formula{background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line2)!important}
body figure.pan-card.xl-pan .xl-ft-row i{justify-self:start!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
 letter-spacing:.1em!important;color:var(--fox-deep)!important;line-height:1.5!important;
 padding:.2mm 1.4mm!important;border:.5pt solid var(--fox-deep)!important;white-space:nowrap!important}
body figure.pan-card.xl-pan .xl-ft-v{font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.74!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body figure.pan-card.xl-pan .xl-ft-ar{font-style:normal!important;font-family:var(--num)!important;
 font-weight:700!important;color:var(--fox-deep)!important;margin:0 .6mm!important;line-height:1!important}
body figure.pan-card.xl-pan .xl-ft-sym{display:inline-flex!important;align-items:center!important;gap:1.1mm!important;
 margin:0 2.4mm 1mm 0!important;font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:700!important;color:var(--ink2)!important;line-height:1.5!important}
body figure.pan-card.xl-pan .xl-ft-sym b{display:inline-grid!important;place-items:center!important;
 min-width:4.8mm!important;height:4.8mm!important;box-sizing:border-box!important;
 border:.5pt solid var(--line2)!important;background:#fff!important;color:var(--fox-deep)!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;line-height:1!important}
body figure.pan-card.xl-pan .xl-ft-tail{display:block!important;margin-top:.8mm!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--muted)!important}

/* —— 1.1 读法图例（xl-legend）：六宫环谱 + 读图符号 + 三注 —— */
body .xl-legend{display:flex!important;flex-direction:column!important}
body .xl-legend .xl-cap{margin:0!important}
body .xl-lg-board{display:flex!important;flex-direction:column!important;gap:0!important;
 background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .xl-lg-ring{display:flex!important;align-items:center!important;flex-wrap:wrap!important;
 gap:1.8mm 1.2mm!important;padding:3.6mm 4.6mm 2.4mm!important}
body .xl-lg-legend{display:flex!important;align-items:center!important;flex-wrap:wrap!important;
 gap:1.8mm 4mm!important;padding:0 4.6mm 3.4mm!important}
body .xl-lg-rtag{flex:0 0 auto!important;margin-right:1.4mm!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:800!important;
 letter-spacing:.18em!important;color:var(--faint)!important;line-height:1.6!important}
body .xl-lg-node{display:inline-flex!important;align-items:baseline!important;gap:1mm!important;
 padding:.9mm 2.4mm 1mm!important;border:.5pt solid var(--line2)!important;background:#fff!important}
body .xl-lg-node b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
 color:var(--muted)!important;letter-spacing:.04em!important;line-height:1.35!important}
body .xl-lg-node em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;line-height:1!important;color:var(--fox-deep)!important}
body .xl-lg-node.xl-wx-mu{--wx-c:var(--wx-mu-c);--wx-s:var(--wx-mu-s)}
body .xl-lg-node.xl-wx-huo{--wx-c:var(--wx-huo-c);--wx-s:var(--wx-huo-s)}
body .xl-lg-node.xl-wx-tu{--wx-c:var(--wx-tu-c);--wx-s:var(--wx-tu-s)}
body .xl-lg-node.xl-wx-jin{--wx-c:var(--wx-jin-c);--wx-s:var(--wx-jin-s)}
body .xl-lg-node.xl-wx-shui{--wx-c:var(--wx-shui-c);--wx-s:var(--wx-shui-s)}
body .xl-lg-node.hit{border-color:var(--wx-c,var(--fox-deep))!important;
 background:var(--wx-s,#fff)!important;box-shadow:inset 0 1.6pt 0 var(--wx-c,var(--fox-deep))!important}
body .xl-lg-node.hit b{color:var(--ink)!important}
body .xl-lg-arr{font-style:normal!important;font-family:var(--num)!important;font-size:8.4pt!important;
 font-weight:700!important;color:var(--line2)!important;line-height:1!important;margin:0 .2mm!important}
body .xl-lg-loop{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--fox-deep)!important;
 margin-left:1.6mm!important;line-height:1.6!important}
body .xl-lg-sym{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.05em!important;color:var(--muted)!important;line-height:1.5!important}
body .xl-lg-sym b{display:inline-grid!important;place-items:center!important;min-width:5mm!important;
 height:5mm!important;padding:0 1mm!important;box-sizing:border-box!important;
 border:.5pt solid var(--line2)!important;background:#fff!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1!important}
body .xl-lg-notes{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .xl-lg{display:flex!important;gap:2.8mm!important;align-items:flex-start!important;
 padding:3.4mm 3.8mm 3.2mm!important;border:0!important;background:#fff!important}
body .xl-lg-mark{flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
 width:8.2mm!important;height:8.2mm!important;box-sizing:border-box!important;
 border:1pt solid var(--fox-deep)!important;outline:.5pt solid var(--fox-deep)!important;
 outline-offset:1mm!important;color:var(--fox-deep)!important;background:#fff!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:800!important;line-height:1!important;transform:rotate(-2deg)!important}
body .xl-lg:nth-child(2) .xl-lg-mark{border-color:var(--ochre)!important;outline-color:var(--ochre)!important;color:var(--ochre)!important}
body .xl-lg:nth-child(3) .xl-lg-mark{border-color:var(--jade-deep)!important;outline-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .xl-lg-b{display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important}
body .xl-lg-k{display:block!important;font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--ink)!important;
 line-height:1.45!important;padding:0!important;border:0!important}
body .xl-lg-k::before{display:none!important;content:none!important}
body .xl-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .xl-lg-v b{color:var(--ink)!important}
@media (max-width:760px){
 body .xl-lg-notes{grid-template-columns:1fr!important}
 body .xl-lg-ring{padding:3mm 4.2mm 2mm!important}
 body .xl-lg-legend{padding:0 4.2mm 3mm!important}
}

/* —— 1.2 三步掐指（xl-steps）：三步路径谱（节点头 + 落宫牌 + 数位格 + 数步链） —— */
body .xl-steps{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .xl-steps .xl-cap{grid-column:1/-1!important;margin:0!important;border-bottom:.5pt solid var(--line2)!important}
body .xl-step{position:relative!important;display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:4.4mm 4.4mm 4.2mm!important;border:0!important;border-right:.5pt solid var(--line2)!important;
 background:#fff!important;overflow:hidden!important}
body .xl-step:last-child{border-right:0!important}
body .xl-step.xl-wx-mu{--st-c:var(--wx-mu-c);--st-w:var(--wx-mu-s);--st-b:var(--wx-mu-b)}
body .xl-step.xl-wx-huo{--st-c:var(--wx-huo-c);--st-w:var(--wx-huo-s);--st-b:var(--wx-huo-b)}
body .xl-step.xl-wx-tu{--st-c:var(--wx-tu-c);--st-w:var(--wx-tu-s);--st-b:var(--line2)}
body .xl-step.xl-wx-jin{--st-c:var(--wx-jin-c);--st-w:var(--wx-jin-s);--st-b:var(--line2)}
body .xl-step.xl-wx-shui{--st-c:var(--wx-shui-c);--st-w:var(--wx-shui-s);--st-b:var(--line2)}
body .xl-step-top{display:flex!important;align-items:center!important;gap:2.2mm!important;margin:0 0 3.2mm!important}
body .xl-step-node{flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
 width:7.4mm!important;height:7.4mm!important;border-radius:50%!important;box-sizing:border-box!important;
 border:1pt solid var(--st-c,var(--fox-deep))!important;background:var(--st-w,var(--paper-deep))!important;
 color:var(--st-c,var(--fox-deep))!important;font-family:var(--num)!important;font-size:9.4pt!important;
 font-weight:700!important;line-height:1!important}
body .xl-step-k{display:inline-block!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:800!important;letter-spacing:.14em!important;color:var(--ink2)!important;line-height:1.4!important}
body .xl-step-role{margin-left:auto!important;display:inline-block!important;padding:.2mm 1.5mm!important;
 border:.5pt solid var(--st-c,var(--fox-deep))!important;color:var(--st-c,var(--fox-deep))!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:6.1pt!important;
 font-weight:700!important;letter-spacing:.1em!important;line-height:1.5!important;white-space:nowrap!important}
body .xl-step-medal{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:2mm!important;margin:0 0 3mm!important;padding:2.8mm 3.2mm 2.6mm!important;
 background:var(--st-w,var(--paper-deep))!important;border:.5pt solid var(--st-b,var(--line2))!important;
 border-left:2.8pt solid var(--st-c,var(--fox-deep))!important}
body .xl-step-medal b{font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;
 color:var(--st-c,var(--ink))!important;line-height:1.05!important;letter-spacing:.06em!important}
body .xl-step-medal em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:800!important;letter-spacing:.2em!important;color:var(--faint)!important;align-self:flex-end!important}
body .xl-step-meta{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;border:.5pt solid var(--line)!important;margin:0 0 3mm!important}
body .xl-step-mf{display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important;
 padding:2mm 2.2mm 1.9mm!important;background:#FCFBF8!important}
body .xl-step-mf i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important;line-height:1.4!important}
body .xl-step-mf b{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.45!important;overflow-wrap:anywhere!important}
body .xl-step-chain{display:flex!important;flex-direction:column!important;gap:1.4mm!important;margin-top:0!important}
body .xl-step-chain>i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.12em!important;color:var(--faint)!important;line-height:1.5!important}
body .xl-step-toks{display:flex!important;align-items:center!important;flex-wrap:wrap!important;
 gap:1mm .4mm!important;padding:2mm 2.2mm!important;background:#FCFBF8!important;
 border:.5pt solid var(--line)!important}
body .xl-tok{display:inline-flex!important;align-items:baseline!important;gap:.5mm!important;
 padding:.45mm 1.3mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;color:var(--muted)!important;
 line-height:1.5!important;white-space:nowrap!important}
body .xl-tok b{font-weight:700!important;color:var(--ink2)!important}
body .xl-tok em{font-style:normal!important;font-family:var(--num)!important;font-size:6pt!important;color:var(--faint)!important}
body .xl-tok.hit{background:var(--st-c,var(--fox-deep))!important;border-color:var(--st-c,var(--fox-deep))!important}
body .xl-tok.hit b,body .xl-tok.hit em{color:#fff!important}
body .xl-tok-ar{font-style:normal!important;font-family:var(--num)!important;font-size:6.4pt!important;
 font-weight:700!important;color:var(--line2)!important;line-height:1!important;margin:0 .15mm!important}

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

/* —— 1.3 缺项与口径（xl-gaps）：纸白底 + 左缘细条 + 双线方章签，不用整块铺色 —— */
body .xl-gaps{display:flex!important;flex-direction:column!important}
body .xl-gaps .xl-cap{margin:0!important}
/* 未落三宫图：虚线宫签 + 「≠ 没有」 */
body .xl-gap-strip{display:flex!important;align-items:center!important;flex-wrap:wrap!important;
 gap:1.6mm 2mm!important;padding:2.8mm 5mm 2.6mm 4.8mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important}
body .xl-gap-sk{flex:0 0 auto!important;margin-right:1mm!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:800!important;
 letter-spacing:.18em!important;color:var(--faint)!important;line-height:1.6!important}
body .xl-gap-chip{display:inline-flex!important;align-items:baseline!important;padding:.8mm 2.5mm 1mm!important;
 border:.5pt dashed var(--wx-c,var(--line2))!important;background:#fff!important}
body .xl-gap-chip b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--muted)!important;letter-spacing:.04em!important;line-height:1.4!important}
body .xl-gap-chip.xl-wx-mu{--wx-c:var(--wx-mu-c)}
body .xl-gap-chip.xl-wx-huo{--wx-c:var(--wx-huo-c)}
body .xl-gap-chip.xl-wx-tu{--wx-c:var(--wx-tu-c)}
body .xl-gap-chip.xl-wx-jin{--wx-c:var(--wx-jin-c)}
body .xl-gap-chip.xl-wx-shui{--wx-c:var(--wx-shui-c)}
body .xl-gap-neq{display:inline-flex!important;align-items:baseline!important;gap:1.4mm!important;
 margin-left:2.6mm!important;padding-left:3mm!important;border-left:.5pt solid var(--line2)!important}
body .xl-gap-neq em{font-style:normal!important;font-family:var(--serif)!important;font-size:14pt!important;
 font-weight:700!important;color:var(--cinnabar)!important;line-height:1!important}
body .xl-gap-neq b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
 color:var(--muted)!important;text-decoration:line-through!important;
 text-decoration-thickness:.8pt!important;line-height:1!important}
body .xl-gap-row{position:relative!important;display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;
 gap:3.6mm!important;align-items:start!important;padding:4.2mm 5mm 4mm 4.2mm!important;
 border-bottom:.5pt solid var(--line)!important;border-left:0!important;background:#fff!important}
body .xl-gap-row:last-child{border-bottom:0!important}
body .xl-gap-row > p{position:relative!important;z-index:1!important}
body .xl-gap-row::after{position:absolute!important;right:6mm!important;top:50%!important;
 transform:translateY(-50%)!important;font-family:var(--serif)!important;font-size:42pt!important;
 font-weight:800!important;line-height:1!important;opacity:.045!important;
 pointer-events:none!important;user-select:none!important}
body .xl-gap-row.conflict::after{content:"辨"!important;color:var(--cinnabar)!important}
body .xl-gap-row.scope::after{content:"界"!important;color:var(--ochre)!important}
body .xl-gap-row.conflict{box-shadow:inset 2.2pt 0 0 var(--cinnabar)!important}
body .xl-gap-row.scope{box-shadow:inset 2.2pt 0 0 var(--ochre)!important}
body .xl-gap-row::before{display:inline-grid!important;place-items:center!important;
 width:8.8mm!important;height:8.8mm!important;margin:.4mm 0 0 1.4mm!important;box-sizing:border-box!important;
 font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;line-height:1!important;
 color:var(--cinnabar)!important;background:#fff!important;
 border:1pt solid var(--cinnabar)!important;outline:.5pt solid var(--cinnabar)!important;outline-offset:1mm!important;
 transform:rotate(-2deg)!important}
body .xl-gap-row.conflict::before{content:"辨"!important}
body .xl-gap-row.scope::before{content:"界"!important;color:var(--ochre)!important;
 border-color:var(--ochre)!important;outline-color:var(--ochre)!important}
body .xl-gaps .lead-p{margin:0!important;padding:0!important;border:0!important;background:transparent!important;
 font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.84!important;color:var(--ink2)!important}
body .xl-gaps .lead-p b{display:inline!important;font:inherit!important;font-weight:800!important;
 color:var(--ink)!important;margin:0!important;letter-spacing:inherit!important}
body .xl-gaps .lead-p > b:first-child{display:block!important;font-family:var(--serif)!important;
 font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.5!important;
 margin:0 0 1.2mm!important;letter-spacing:.02em!important}
body .xl-gaps .lead-p > b:first-child::before{display:none!important;content:none!important}
body .xl-gaps .source-p.point{display:block!important;position:static!important;margin:0!important;padding:0!important;border:0!important;
 background:transparent!important;font-family:var(--serif)!important;font-size:8.5pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important}
body .xl-gaps .source-p.point::before{display:none!important}
body .xl-gaps .source-p.point .p-label::before{display:none!important;content:none!important}
body .xl-gaps .source-p.point .p-label{display:block!important;position:static!important;width:auto!important;margin:0 0 1mm!important;
 padding:0!important;border:0!important;background:transparent!important;font-family:var(--serif)!important;
 font-size:10.2pt!important;font-weight:700!important;line-height:1.5!important;color:var(--ink)!important;letter-spacing:.02em!important}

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
body .xl-iw-tag{display:inline-flex!important;align-items:center!important;margin-left:auto!important;
 padding:.32mm 1.8mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 font-family:var(--sans)!important;font-size:6.1pt!important;font-weight:800!important;
 letter-spacing:.12em!important;line-height:1.5!important;color:var(--muted)!important;white-space:nowrap!important}
body .xl-iw-tag.xl-tg-decide{background:var(--fox-deep)!important;border-color:var(--fox-deep)!important;color:#fff!important}
body .xl-iw-tag.xl-tg-revise{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important;color:#fff!important}
body .xl-iw-tag.xl-tg-scale{background:var(--blue)!important;border-color:var(--blue)!important;color:#fff!important}
body .xl-iw-tag.xl-tg-image{background:var(--ochre)!important;border-color:var(--ochre)!important;color:#fff!important}
body .xl-iw-tag.xl-tg-none{background:var(--paper-deep)!important;border-color:var(--line2)!important;color:var(--muted)!important}
body .xl-iw-tag.xl-tg-na{background:#fff!important;border-color:var(--line)!important;color:var(--faint)!important}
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

/* —— 6.1 / 6.3 / 6.7 分歧并列（xl-diverge）：合议 · 裁断谱 ——
   三段横版：左「分歧 01」题签（浅纸底 + 衬线大題 + 取／不取方印）
   → 中「合议」分叉括线说栏（小色方节点签 + 衬线正文，单／多说不限）
   → 右「裁断」暖纸判词（朱砂左缘 + 实心「判」印 + 本报告取谁 + 裁决正文）；
   汇流线在中轴菱形收束，一条线读懂「几说 → 怎么并置 → 本报告取谁」。 */
body .xl-diverge{display:flex!important;flex-direction:column!important}
body .xl-diverge .xl-cap{margin:0!important}
body .xl-dv-grid{display:flex!important;flex-direction:column!important;gap:0!important;
 padding:0!important;background:#fff!important}
body .xl-dv{--wire:#B9BFB8;display:grid!important;grid-template-columns:44mm minmax(0,1fr) 54mm!important;
 align-items:stretch!important;min-width:0!important;padding:0!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;box-shadow:none!important}
body .xl-dv:last-child{border-bottom:0!important}
body .xl-dv.solo{grid-template-columns:44mm minmax(0,1fr)!important}
/* 左题签：浅纸底 + 分歧序号 + 衬线大題 + 取／不取方印 */
body .xl-dv-meta{position:relative!important;display:flex!important;flex-direction:column!important;
 align-items:flex-start!important;min-width:0!important;padding:4.6mm 4.2mm 4.6mm 5mm!important;
 background:#FCFBF8!important;border-right:.5pt solid var(--line)!important}
body .xl-dv-no{display:inline-flex!important;align-items:baseline!important;gap:1.8mm!important;
 flex:0 0 auto!important;font-style:normal!important;line-height:1!important;margin:0!important}
body .xl-dv-no i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:800!important;letter-spacing:.3em!important;color:var(--fox-deep)!important}
body .xl-dv-no b{font-family:var(--num)!important;font-size:15.5pt!important;font-weight:600!important;
 letter-spacing:.03em!important;color:var(--ink)!important;line-height:1!important}
body .xl-dv-title{display:block!important;margin:2.8mm 0 0!important;font-family:var(--serif)!important;
 font-size:11.6pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.5!important;
 letter-spacing:.04em!important;overflow-wrap:anywhere!important}
body .xl-dv-title b{font:inherit!important;color:inherit!important}
body .xl-dv-stamp{margin-top:auto!important;flex:0 0 auto!important;display:inline-grid!important;
 place-items:center!important;min-width:8.6mm!important;height:8.6mm!important;padding:0 1.8mm!important;
 box-sizing:border-box!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8pt!important;font-weight:800!important;letter-spacing:.08em!important;line-height:1!important;
 white-space:nowrap!important;background:var(--cinnabar)!important;border:1pt solid var(--cinnabar)!important;
 color:#fff!important;transform:rotate(-2.4deg)!important;outline:.5pt solid var(--cinnabar)!important;
 outline-offset:1mm!important}
/* 中合议：分叉括线 + 说栏（左小色方节点签 + 右衬线正文） */
body .xl-dv-mid{position:relative!important;display:flex!important;align-items:center!important;
 min-width:0!important;padding:3.4mm 0!important;background:#fff!important}
body .xl-dv-voices{display:flex!important;flex-direction:column!important;width:100%!important;min-width:0!important}
body .xl-dv-voice{position:relative!important;display:block!important;min-width:0!important;
 padding:2.9mm 8mm!important}
body .xl-dv-wire{position:absolute!important;top:0!important;bottom:0!important;width:8mm!important;
 display:block!important;pointer-events:none!important}
body .xl-dv-wire.l{left:0!important}
body .xl-dv-wire.r{right:0!important}
body .xl-dv-wire::before{content:""!important;position:absolute!important;top:50%!important;
 height:.5pt!important;background:var(--wire)!important}
body .xl-dv-wire.l::before{left:1.6mm!important;right:0!important}
body .xl-dv-wire.r::before{left:0!important;right:1.6mm!important}
body .xl-dv-wire::after{content:""!important;position:absolute!important;width:.5pt!important;
 background:var(--wire)!important}
body .xl-dv-wire.l::after{left:1.6mm!important}
body .xl-dv-wire.r::after{right:1.6mm!important}
body .xl-dv-voice:first-child .xl-dv-wire::after{top:50%!important;bottom:0!important}
body .xl-dv-voice:last-child .xl-dv-wire::after{top:0!important;bottom:50%!important}
body .xl-dv-voice:not(:first-child):not(:last-child) .xl-dv-wire::after{top:0!important;bottom:0!important}
body .xl-dv-voice:only-child .xl-dv-wire::after{display:none!important;content:none!important}
body .xl-dv-lane{display:grid!important;grid-template-columns:15.5mm minmax(0,1fr)!important;
 gap:0 2.4mm!important;align-items:baseline!important;min-width:0!important}
body .xl-dv-k{--vc:var(--jade-deep);display:inline-flex!important;align-items:center!important;
 gap:1.4mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:800!important;letter-spacing:.08em!important;color:var(--ink2)!important;line-height:1.7!important;
 white-space:nowrap!important}
body .xl-dv-k::before{content:""!important;flex:0 0 auto!important;width:1.5mm!important;height:1.5mm!important;
 background:var(--vc)!important}
body .xl-dv-voice:nth-child(2) .xl-dv-k{--vc:var(--cinnabar)}
body .xl-dv-voice:nth-child(3) .xl-dv-k{--vc:#8A6A1F}
body .xl-dv-voice:nth-child(4) .xl-dv-k{--vc:#2F5F9E}
body .xl-dv-txt{min-width:0!important;font-family:var(--serif)!important;font-size:8.9pt!important;
 font-weight:600!important;line-height:1.88!important;color:var(--ink2)!important;
 text-align:justify!important;text-justify:inter-ideograph!important;overflow-wrap:anywhere!important}
body .xl-dv-txt b{color:var(--ink)!important;font-weight:800!important}
/* 右裁断：暖纸 + 朱砂左缘 + 实心判印 + 裁断正文 */
body .xl-dv-verdict{position:relative!important;display:flex!important;flex-direction:column!important;
 justify-content:center!important;gap:2.6mm!important;min-width:0!important;
 padding:4.4mm 4.4mm 4.6mm 5.4mm!important;background:#FDF8F4!important;
 border-left:2.4pt solid var(--cinnabar)!important}
body .xl-dv-vhead{display:flex!important;align-items:center!important;gap:2.4mm!important;min-width:0!important}
body .xl-dv-seal{flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
 width:8.4mm!important;height:8.4mm!important;box-sizing:border-box!important;
 background:var(--cinnabar)!important;color:#fff!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
 line-height:1!important;white-space:nowrap!important;transform:rotate(-2.4deg)!important}
body .xl-dv-vlabel{min-width:0!important;font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important;
 overflow-wrap:anywhere!important}
body .xl-dv-vtag{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;
 letter-spacing:.26em!important;color:var(--fox-deep)!important;line-height:1!important}
body .xl-dv-vtext{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;
 line-height:1.92!important;color:var(--ink2)!important;text-align:justify!important;
 text-justify:inter-ideograph!important;overflow-wrap:anywhere!important}
body .xl-dv-vtext b{color:var(--ink)!important;font-weight:800!important}
/* 汇流线进出：中线短接 + 轴心菱形 */
body .xl-dv-meta::after{content:""!important;position:absolute!important;right:-1.6mm!important;
 top:50%!important;z-index:2!important;width:1.6mm!important;height:.5pt!important;background:var(--wire)!important}
body .xl-dv-verdict::before{content:""!important;position:absolute!important;left:-1.6mm!important;
 top:50%!important;z-index:2!important;width:1.6mm!important;height:.5pt!important;background:var(--wire)!important}
body .xl-dv-verdict::after{content:""!important;position:absolute!important;left:-2.5mm!important;
 top:calc(50% - 1mm)!important;z-index:3!important;width:2mm!important;height:2mm!important;background:var(--cinnabar)!important;
 transform:rotate(45deg)!important}
/* 不取态：纸底灰框、印章改灰线「不取」/ 灰印「存」、汇流线转灰 */
body .xl-dv.off{--wire:var(--line2)!important}
body .xl-dv.off .xl-dv-meta{background:#FAF9F6!important}
body .xl-dv.off .xl-dv-no i,body .xl-dv.off .xl-dv-no b{color:var(--faint)!important}
body .xl-dv.off .xl-dv-title{color:var(--muted)!important}
body .xl-dv.off .xl-dv-stamp{background:#fff!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important;font-weight:700!important;transform:none!important;outline:0!important}
body .xl-dv.off .xl-dv-k{color:var(--muted)!important}
body .xl-dv.off .xl-dv-k::before{background:var(--line2)!important}
body .xl-dv.off .xl-dv-txt{color:var(--muted)!important}
body .xl-dv.off .xl-dv-txt b{color:var(--ink2)!important}
body .xl-dv.off .xl-dv-verdict{background:#FCFBF8!important;border-left-color:var(--line2)!important}
body .xl-dv.off .xl-dv-seal{background:var(--muted)!important}
body .xl-dv.off .xl-dv-vlabel{color:var(--muted)!important}
body .xl-dv.off .xl-dv-vtag{color:var(--muted)!important}
body .xl-dv.off .xl-dv-vtext{color:var(--muted)!important}
body .xl-dv.off .xl-dv-vtext b{color:var(--ink2)!important}
body .xl-dv.off .xl-dv-verdict::before{background:var(--wire)!important}
body .xl-dv.off .xl-dv-verdict::after{background:var(--line2)!important}
@media (max-width:760px){
 body .xl-dv{grid-template-columns:1fr!important}
 body .xl-dv-meta{border-right:0!important;border-bottom:.5pt solid var(--line)!important;
  padding:4mm 4.4mm 3.6mm!important;gap:2.4mm!important}
 body .xl-dv-no b{font-size:13.5pt!important}
 body .xl-dv-title{margin-top:1.6mm!important}
 body .xl-dv-stamp{margin-top:2mm!important}
 body .xl-dv-mid{padding:1.6mm 0!important}
 body .xl-dv-voice{padding:2.6mm 4.4mm!important}
 body .xl-dv-wire{display:none!important}
 body .xl-dv-lane{grid-template-columns:1fr!important;gap:1mm!important}
 body .xl-dv-verdict{border-left:0!important;border-top:2.4pt solid var(--cinnabar)!important;
  padding:3.6mm 4.4mm 4mm!important}
 body .xl-dv-meta::after,body .xl-dv-verdict::before,body .xl-dv-verdict::after{display:none!important;content:none!important}
 body .xl-dv.off .xl-dv-verdict{border-top-color:var(--line2)!important}
}

/* —— 6.1 / 6.3 / 6.7 取舍理由（xl-reasons）：判·取·校 三判权衡谱（一宽二半 + 双线方章） —— */
body .xl-reasons{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .xl-reasons .xl-cap{flex:0 0 100%!important;margin:0!important;background:#fff!important}
body .xl-rs-row{position:relative!important;display:flex!important;flex-direction:column!important;
 gap:2.4mm!important;min-width:0!important;padding:4.4mm 5mm 4.4mm!important;
 border:0!important;background:#fff!important}
body .xl-rs-row::before{display:none!important;content:none!important}
body .xl-rs-row.xl-rs-main{flex:0 0 100%!important;display:grid!important;
 grid-template-columns:58mm minmax(0,1fr)!important;gap:0!important;padding:0!important;align-items:stretch!important}
body .xl-rs-row.xl-rs-half{flex:1 1 calc(50% - 1px)!important;min-width:calc(50% - 1px)!important}
body .xl-rs-row.xl-rs-half.xl-rs-wide{flex-basis:100%!important;min-width:100%!important}
body .xl-rs-row.xl-rs-half::before{display:block!important;content:""!important;position:absolute!important;
 left:0!important;top:0!important;width:100%!important;height:1.8pt!important;
 background:var(--tone,var(--line2))!important}
body .xl-rs-head{display:flex!important;align-items:center!important;gap:3mm!important;min-width:0!important}
body .xl-rs-main .xl-rs-head{padding:4.6mm 4.2mm 4.4mm 5.4mm!important;background:#FCFBF8!important;
 border-right:.5pt solid var(--line)!important}
body .xl-rs-mark{flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
 width:10.4mm!important;height:10.4mm!important;box-sizing:border-box!important;
 border:1pt solid var(--tone,var(--fox-deep))!important;outline:.5pt solid var(--tone,var(--fox-deep))!important;
 outline-offset:1.2mm!important;color:var(--tone,var(--fox-deep))!important;background:#fff!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:13pt!important;
 font-weight:800!important;line-height:1!important;transform:rotate(-2deg)!important}
body .xl-rs-half .xl-rs-mark{width:8.6mm!important;height:8.6mm!important;font-size:11pt!important;
 outline-offset:1mm!important}
body .xl-rs-k{display:block!important;margin:0!important;padding:0!important;border:0!important;
 background:none!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.5!important;letter-spacing:.02em!important}
body .xl-rs-k::before{display:none!important;content:none!important}
body .xl-rs-v{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;
 line-height:1.86!important;color:var(--ink2)!important;padding:0!important}
body .xl-rs-main .xl-rs-v{padding:4.6mm 5.2mm 4.4mm 4.8mm!important}
body .xl-rs-v b{color:var(--ink)!important}
body .xl-rs-row[data-tone="judge"]{--tone:var(--ochre)}
body .xl-rs-row[data-tone="take"]{--tone:var(--fox-deep)}
body .xl-rs-row[data-tone="check"]{--tone:var(--jade-deep)}
@media (max-width:760px){
 body .xl-rs-row.xl-rs-main{flex:0 0 100%!important;display:flex!important;flex-direction:column!important}
 body .xl-rs-main .xl-rs-head{padding:3.6mm 4.4mm 3mm!important;border-right:0!important;
 border-bottom:.5pt solid var(--line)!important}
 body .xl-rs-main .xl-rs-v{padding:3.2mm 4.4mm 3.6mm!important}
 body .xl-rs-row.xl-rs-half{flex-basis:100%!important;min-width:100%!important}
}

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

/* —— 确定性标注（at-cert.xl-cert）：三鉴谱 · 典藏证书版 ——
   纸白为底、墨线结构、衬线大字、朱印「鉴」点题：题头 + 三行色计 + 三鉴横展，
   每鉴左立竖排双线方章（定 / 疑 / 辨）与计数，右列逐条证词；状态色只作方章、边条、
   序号与极淡水印，不铺整块色底；窄屏改单列（章横排置顶）。 */
body[data-shufa="xiaoliuren"] .at-cert.xl-cert{display:flex!important;flex-direction:column!important;
 gap:0!important;margin:3.6mm 0 6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body[data-shufa="xiaoliuren"] .at-cert.xl-cert > .xl-cert-cap{display:flex!important;align-items:center!important;
 justify-content:space-between!important;gap:4mm!important;flex-wrap:wrap!important;
 padding:3.6mm 5.4mm 3.2mm 4.6mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body[data-shufa="xiaoliuren"] .xl-cert-scale{display:flex!important;gap:2px!important;
 padding:0 5.4mm 3mm 4.6mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important}
body[data-shufa="xiaoliuren"] .xl-cert-scale i{display:block!important;height:1.6mm!important}
body[data-shufa="xiaoliuren"] .xl-cert-scale i.ok{background:var(--jade-deep)!important}
body[data-shufa="xiaoliuren"] .xl-cert-scale i.pending{background:var(--ochre)!important}
body[data-shufa="xiaoliuren"] .xl-cert-scale i.doubt{background:var(--cinnabar)!important}
body[data-shufa="xiaoliuren"] .xl-cert-hd{display:flex!important;align-items:center!important;gap:3.2mm!important;min-width:0!important}
body[data-shufa="xiaoliuren"] .xl-cert-seal{flex:0 0 auto!important;display:inline-grid!important;place-items:center!important;
 width:8.4mm!important;height:8.4mm!important;background:var(--cinnabar)!important;color:#fff!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:11.4pt!important;
 font-weight:800!important;line-height:1!important;transform:rotate(-2.4deg)!important}
body[data-shufa="xiaoliuren"] .xl-cert-hd > div{display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important}
body[data-shufa="xiaoliuren"] .xl-cert-hd b{font-family:var(--serif)!important;font-size:11.8pt!important;
 font-weight:800!important;letter-spacing:.2em!important;color:var(--ink)!important;line-height:1.3!important}
body[data-shufa="xiaoliuren"] .xl-cert-hd span{font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important}
body[data-shufa="xiaoliuren"] .xl-cert-tally{display:flex!important;align-items:center!important;gap:4.4mm!important;
 flex:0 0 auto!important}
body[data-shufa="xiaoliuren"] .xl-cert-tally span{display:inline-flex!important;align-items:center!important;
 gap:1.4mm!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--muted)!important;white-space:nowrap!important}
body[data-shufa="xiaoliuren"] .xl-cert-tally span i{display:inline-block!important;width:1.6mm!important;
 height:1.6mm!important;background:var(--cc)!important}
body[data-shufa="xiaoliuren"] .xl-cert-tally span b{font-family:var(--num)!important;font-size:9pt!important;
 font-weight:700!important;letter-spacing:0!important;color:var(--cc)!important}
body[data-shufa="xiaoliuren"] .xl-cert-tally .ok,
body[data-shufa="xiaoliuren"] .xl-cert-sec.ok{--cc:var(--jade-deep)}
body[data-shufa="xiaoliuren"] .xl-cert-tally .pending,
body[data-shufa="xiaoliuren"] .xl-cert-sec.pending{--cc:var(--ochre)}
body[data-shufa="xiaoliuren"] .xl-cert-tally .doubt,
body[data-shufa="xiaoliuren"] .xl-cert-sec.doubt{--cc:var(--cinnabar)}
body[data-shufa="xiaoliuren"] .xl-cert-sec{position:relative!important;display:grid!important;
 grid-template-columns:25mm minmax(0,1fr)!important;padding:0!important;
 border-bottom:.5pt solid var(--line2)!important;background:var(--paper)!important;overflow:hidden!important}
body[data-shufa="xiaoliuren"] .xl-cert-sec:last-child{border-bottom:0!important}
body[data-shufa="xiaoliuren"] .xl-cert-sec::after{content:attr(data-wm)!important;position:absolute!important;
 right:5mm!important;top:50%!important;transform:translateY(-50%)!important;
 font-family:var(--serif)!important;font-size:44pt!important;font-weight:800!important;line-height:1!important;
 color:var(--cc)!important;opacity:.055!important;pointer-events:none!important;user-select:none!important;z-index:0!important}
body[data-shufa="xiaoliuren"] .xl-cert-rail{position:relative!important;z-index:1!important;
 display:flex!important;flex-direction:column!important;align-items:center!important;gap:2mm!important;
 padding:5mm 2.4mm 4.4mm!important;background:#FCFBF8!important;border-right:.5pt solid var(--line)!important}
body[data-shufa="xiaoliuren"] .xl-cert-vseal{display:inline-grid!important;place-items:center!important;
 writing-mode:vertical-rl!important;text-orientation:upright!important;box-sizing:border-box!important;
 width:9.4mm!important;height:23mm!important;padding:0!important;margin:1.2mm 0 0!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:800!important;letter-spacing:.26em!important;line-height:1!important;
 color:var(--cc)!important;background:var(--paper)!important;
 border:1pt solid var(--cc)!important;outline:.5pt solid var(--cc)!important;outline-offset:1.2mm!important;
 transform:rotate(-2.2deg)!important}
body[data-shufa="xiaoliuren"] .xl-cert-ren{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.9pt!important;font-weight:800!important;letter-spacing:.14em!important;
 color:var(--cc)!important;opacity:.8!important;line-height:1.5!important;white-space:nowrap!important}
body[data-shufa="xiaoliuren"] .xl-cert-tone-note{padding:0 .6mm!important;font-family:var(--sans)!important;
 font-size:5.4pt!important;font-weight:700!important;letter-spacing:.02em!important;line-height:1.6!important;
 color:var(--faint)!important;text-align:center!important}
body[data-shufa="xiaoliuren"] .xl-cert-cnt{margin-top:auto!important;font-family:var(--num)!important;
 font-size:16pt!important;font-weight:700!important;line-height:1!important;color:var(--ink)!important}
body[data-shufa="xiaoliuren"] .xl-cert-unit{font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.2em!important;color:var(--faint)!important;line-height:1.4!important}
body[data-shufa="xiaoliuren"] .xl-cert-list{position:relative!important;z-index:1!important;
 display:flex!important;flex-direction:column!important;min-width:0!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-item{display:block!important;min-width:0!important;
 padding:3.6mm 9mm 3.4mm 5.2mm!important;border:0!important;border-bottom:.5pt dotted var(--line2)!important;
 background:transparent!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-item:last-child{border-bottom:0!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-h{display:flex!important;align-items:baseline!important;
 gap:2.4mm!important;padding:0 0 1.4mm!important;border:0!important;margin:0!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-no{font-family:var(--num)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;line-height:1.6!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-h i{font-style:normal!important;font-family:var(--serif)!important;
 font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;
 letter-spacing:.03em!important;line-height:1.45!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-stamp{margin-left:auto!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:800!important;
 letter-spacing:.12em!important;padding:.25mm 1.6mm!important;border:.5pt solid var(--cc)!important;
 color:var(--cc)!important;background:transparent!important;white-space:nowrap!important;line-height:1.5!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-b{padding:0!important;font-family:var(--serif)!important;
 font-size:8.8pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink)!important;
 text-align:justify!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-b b{font-weight:800!important;color:var(--ink)!important}
body[data-shufa="xiaoliuren"] .xl-cert-list .ac-note{margin:1.4mm 0 0!important;padding:0 0 0 2.6mm!important;
 border:0!important;border-left:1.6pt solid var(--cc)!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important;
 background:transparent!important}
body[data-shufa="xiaoliuren"] .xl-cert-empty{margin:0!important;padding:5mm 5.2mm!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;color:var(--faint)!important}
@media (max-width:760px){
 body[data-shufa="xiaoliuren"] .xl-cert-sec{grid-template-columns:1fr!important}
 body[data-shufa="xiaoliuren"] .xl-cert-sec::after{font-size:28pt!important;right:3mm!important;top:3mm!important;transform:none!important}
 body[data-shufa="xiaoliuren"] .xl-cert-rail{flex-direction:row!important;flex-wrap:wrap!important;gap:2.4mm 3mm!important;
 align-items:center!important;padding:3.4mm 4.4mm 3mm!important;border-right:0!important;
 border-bottom:.5pt solid var(--line)!important}
 body[data-shufa="xiaoliuren"] .xl-cert-vseal{writing-mode:horizontal-tb!important;width:auto!important;height:auto!important;
 padding:1mm 2.2mm!important;margin:0!important;font-size:8.6pt!important;letter-spacing:.14em!important;
 outline-offset:.8mm!important;transform:none!important}
 body[data-shufa="xiaoliuren"] .xl-cert-ren{writing-mode:horizontal-tb!important;letter-spacing:.1em!important}
 body[data-shufa="xiaoliuren"] .xl-cert-cnt{margin:0 0 0 auto!important;font-size:13pt!important}
 body[data-shufa="xiaoliuren"] .xl-cert-list .ac-item{padding:3.2mm 4.4mm 3mm!important}
}

/* —— 档案条目（at-dossiers / at-dossier）：双栏条目账册 · 左签右文（3.10 点检 / 6.7 异文） —— */
/* 档案条目（at-dossiers / at-dossier）：表 → 图 三种形态
   1) xl-ds-clash 异文对撞谱：一说｜对｜另一说 双翼对置 + 底部取谁印条
   2) xl-ds-chain 九节链点检：实心序号方印 + 2×2 字段牙版 + 一句话收束条
   3) xl-ds-adjud 裁决牌：各判什么 / 依据 竖排 + 取谁印条（三列并置） */
body[data-shufa="xiaoliuren"] .at-dossiers.xl-ds{display:grid!important;gap:1px!important;
 margin:3.4mm 0 5.8mm!important;padding:0!important;background:var(--line)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important}
body[data-shufa="xiaoliuren"] .at-dossiers.xl-ds-clash{grid-template-columns:1fr!important}
body[data-shufa="xiaoliuren"] .at-dossiers.xl-ds-chain{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body[data-shufa="xiaoliuren"] .at-dossiers.xl-ds-adjud{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body[data-shufa="xiaoliuren"] .at-dossier.xl-ds-item{position:relative!important;display:flex!important;
 flex-direction:column!important;min-width:0!important;gap:0!important;
 padding:4.2mm 4.8mm 4.2mm!important;border:0!important;background:var(--paper)!important;box-shadow:none!important}
body[data-shufa="xiaoliuren"] .xl-ds-h{display:flex!important;align-items:center!important;gap:2.8mm!important;
 padding:0 0 2.4mm!important;margin:0 0 2.6mm!important;border-bottom:.5pt solid var(--line2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-h .at-d-no{flex:0 0 auto!important;display:inline-grid!important;
 place-items:center!important;width:7mm!important;height:7mm!important;padding:0!important;
 background:var(--fox-deep)!important;color:#fff!important;border:0!important;border-radius:0!important;
 font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;
 letter-spacing:0!important;line-height:1!important}
body[data-shufa="xiaoliuren"] .xl-ds-h b{font-family:var(--serif)!important;font-size:11.4pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.45!important;
 letter-spacing:.03em!important;overflow-wrap:anywhere!important}
body[data-shufa="xiaoliuren"] .xl-ds-h b::before{display:none!important;content:none!important}
/* —— 对撞谱 —— */
body[data-shufa="xiaoliuren"] .xl-ds-arena{display:grid!important;
 grid-template-columns:minmax(0,1fr) 13mm minmax(0,1fr)!important;align-items:stretch!important}
body[data-shufa="xiaoliuren"] .xl-ds-side{display:flex!important;flex-direction:column!important;
 gap:1.2mm!important;min-width:0!important;padding:2.8mm 3.2mm 2.6mm!important;
 background:#FCFBF8!important;border:.5pt solid var(--line2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-sa{border-top:2pt solid var(--ochre)!important}
body[data-shufa="xiaoliuren"] .xl-ds-sb{border-top:2pt solid var(--blue)!important}
body[data-shufa="xiaoliuren"] .xl-ds-side i,
body[data-shufa="xiaoliuren"] .xl-ds-f i,
body[data-shufa="xiaoliuren"] .xl-ds-vb i,
body[data-shufa="xiaoliuren"] .xl-ds-sum i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.9pt!important;font-weight:800!important;letter-spacing:.12em!important;line-height:1.6!important}
body[data-shufa="xiaoliuren"] .xl-ds-sa > i{color:var(--ochre)!important}
body[data-shufa="xiaoliuren"] .xl-ds-sb > i{color:var(--blue)!important}
body[data-shufa="xiaoliuren"] .xl-ds-txt{font-family:var(--serif)!important;font-size:8.3pt!important;
 font-weight:600!important;line-height:1.74!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body[data-shufa="xiaoliuren"] .xl-ds-txt b{color:var(--ink)!important;font-weight:800!important}
body[data-shufa="xiaoliuren"] .xl-ds-vs{position:relative!important;display:flex!important;
 align-items:center!important;justify-content:center!important;font-style:normal!important}
body[data-shufa="xiaoliuren"] .xl-ds-vs::before{content:""!important;position:absolute!important;
 left:50%!important;top:0!important;bottom:0!important;width:0!important;
 border-left:.5pt dashed var(--line2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-vs::after{content:"对"!important;position:relative!important;
 display:inline-grid!important;place-items:center!important;width:7.4mm!important;height:7.4mm!important;
 background:#fff!important;border:1pt solid var(--cinnabar)!important;color:var(--cinnabar)!important;
 font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;line-height:1!important;
 transform:rotate(-2deg)!important}
body[data-shufa="xiaoliuren"] .xl-ds-extra{display:flex!important;flex-direction:column!important;
 gap:1.6mm!important;margin-top:2.2mm!important;padding:0 0 0 2.6mm!important;
 border-left:1.6pt solid var(--line2)!important}
/* —— 取谁印条（clash / adjud 共用） —— */
body[data-shufa="xiaoliuren"] .xl-ds-verdict{display:flex!important;align-items:flex-start!important;
 gap:2.8mm!important;margin-top:2.6mm!important;padding:2.6mm 3.2mm!important;
 background:#FDF8F4!important;box-shadow:inset 2.6pt 0 0 var(--fox-deep)!important}
body[data-shufa="xiaoliuren"] .xl-ds-verdict > em{flex:0 0 auto!important;display:inline-grid!important;
 place-items:center!important;min-width:8mm!important;height:8mm!important;padding:0 1.4mm!important;
 box-sizing:border-box!important;background:var(--fox-deep)!important;color:#fff!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:800!important;line-height:1!important;letter-spacing:.06em!important;white-space:nowrap!important}
body[data-shufa="xiaoliuren"] .xl-ds-vb{display:flex!important;flex-direction:column!important;
 gap:.8mm!important;min-width:0!important}
body[data-shufa="xiaoliuren"] .xl-ds-vb > i{color:var(--fox-deep)!important}
body[data-shufa="xiaoliuren"] .xl-ds-vb > p{margin:0!important;padding:0!important;
 font-family:var(--serif)!important;font-size:8.3pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body[data-shufa="xiaoliuren"] .xl-ds-vb > p b{color:var(--ink)!important;font-weight:800!important}
body[data-shufa="xiaoliuren"] .xl-ds-verdict.off{background:#FAF9F6!important;
 box-shadow:inset 2.6pt 0 0 var(--line2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-verdict.off > em{background:var(--muted)!important}
body[data-shufa="xiaoliuren"] .xl-ds-verdict.off .xl-ds-vb > i{color:var(--muted)!important}
/* —— 链点检 / 裁决牌字段牙版 —— */
body[data-shufa="xiaoliuren"] .xl-ds-mesh{display:grid!important;
 grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;
 background:var(--line)!important;border:.5pt solid var(--line)!important}
body[data-shufa="xiaoliuren"] .xl-ds-f{display:flex!important;flex-direction:column!important;
 gap:1mm!important;min-width:0!important;padding:2.6mm 2.8mm 2.4mm!important;background:#fff!important}
body[data-shufa="xiaoliuren"] .xl-ds-f i{color:var(--faint)!important}
body[data-shufa="xiaoliuren"] .xl-ds-f span{display:block!important;overflow-wrap:anywhere!important;
 font-family:var(--serif)!important;font-size:8.1pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-f span b{color:var(--ink)!important;font-weight:800!important}
body[data-shufa="xiaoliuren"] .xl-ds-sum{display:flex!important;gap:2.6mm!important;align-items:baseline!important;
 margin-top:2.2mm!important;padding:2.2mm 2.8mm 2.2mm 2.6mm!important;background:#FDF8F4!important;
 box-shadow:inset 2.6pt 0 0 var(--fox-deep)!important}
body[data-shufa="xiaoliuren"] .xl-ds-sum i{flex:0 0 auto!important;color:var(--fox-deep)!important;
 white-space:nowrap!important}
body[data-shufa="xiaoliuren"] .xl-ds-sum span{font-family:var(--serif)!important;font-size:8.3pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body[data-shufa="xiaoliuren"] .xl-ds-chain > .xl-ds-item:last-child:nth-child(odd){grid-column:1/-1!important}
body[data-shufa="xiaoliuren"] .xl-ds-chain > .xl-ds-item:last-child:nth-child(odd) .xl-ds-mesh{
 grid-template-columns:repeat(4,minmax(0,1fr))!important}
body[data-shufa="xiaoliuren"] .xl-ds-adjud .xl-ds-item{padding:4mm 3.8mm 4mm!important}
body[data-shufa="xiaoliuren"] .xl-ds-adjud .xl-ds-h b{font-size:10.6pt!important}
body[data-shufa="xiaoliuren"] .xl-ds-adjud .xl-ds-mesh{grid-template-columns:1fr!important}
body[data-shufa="xiaoliuren"] .xl-ds-adjud .xl-ds-verdict{
 flex-direction:column!important;gap:1.6mm!important;padding:2.4mm 2.6mm!important}
body[data-shufa="xiaoliuren"] .xl-ds-adjud .xl-ds-verdict > em{min-width:7mm!important;
 height:7mm!important;font-size:7.6pt!important}
@media (max-width:760px){
 body[data-shufa="xiaoliuren"] .at-dossiers.xl-ds-chain,
 body[data-shufa="xiaoliuren"] .at-dossiers.xl-ds-adjud{grid-template-columns:1fr!important}
 body[data-shufa="xiaoliuren"] .xl-ds-chain > .xl-ds-item:last-child:nth-child(odd){grid-column:auto!important}
 body[data-shufa="xiaoliuren"] .xl-ds-chain > .xl-ds-item:last-child:nth-child(odd) .xl-ds-mesh{
  grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body[data-shufa="xiaoliuren"] .xl-ds-arena{grid-template-columns:1fr!important}
 body[data-shufa="xiaoliuren"] .xl-ds-vs{min-height:9mm!important}
 body[data-shufa="xiaoliuren"] .xl-ds-vs::before{left:0!important;right:0!important;top:50%!important;
  bottom:auto!important;width:auto!important;height:0!important;
  border-left:0!important;border-top:.5pt dashed var(--line2)!important}
}

/* —— 6.7 异文对撞谱（xl-ds-clash）：异文校勘谱 · 对校条陈 ——
   十条一册的连续校勘谱：左侧 15mm 连续序号竖栏（15pt 等宽序号 + 竖排「异文」小签），
   右题（11.8pt 衬线分歧点）→ 开放双栏对校（赭节点「一说」｜朱砂「对」章虚线中缝｜蓝节点「另一说」）
   → 暖纸裁断条（狐橙左缘 + 实心「取」印 + 标签 / 证词两列）；不叠方框卡片墙。 */
body[data-shufa="xiaoliuren"] .at-dossiers.xl-ds-clash{display:flex!important;flex-direction:column!important;
 gap:0!important;background:#fff!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-item.xl-dcl{display:grid!important;
 grid-template-columns:15mm minmax(0,1fr)!important;gap:0 4.4mm!important;align-items:stretch!important;
 min-width:0!important;padding:0!important;background:#fff!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-item.xl-dcl:last-child{border-bottom:0!important}
/* 左序号栏：连续竖栏 + 等宽序号 + 竖排「异文」小签 */
body[data-shufa="xiaoliuren"] .xl-dcl-rail{display:flex!important;flex-direction:column!important;
 align-items:center!important;gap:2.4mm!important;min-width:0!important;padding:4.2mm 0 0!important;
 border-right:.5pt solid var(--line)!important}
body[data-shufa="xiaoliuren"] .xl-dcl-no{font-family:var(--num)!important;font-size:15pt!important;
 font-weight:600!important;letter-spacing:.02em!important;color:var(--fox-deep)!important;
 line-height:1!important}
body[data-shufa="xiaoliuren"] .xl-dcl-no::after{content:""!important;display:block!important;
 width:5mm!important;height:1pt!important;margin:1.8mm auto 0!important;background:var(--fox-deep)!important}
body[data-shufa="xiaoliuren"] .xl-dcl-tag{writing-mode:vertical-rl!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;
 letter-spacing:.28em!important;color:var(--faint)!important;line-height:1!important}
body[data-shufa="xiaoliuren"] .xl-dcl-main{display:flex!important;flex-direction:column!important;
 min-width:0!important;gap:0!important;padding:4.2mm 5mm 4.2mm 0!important}
/* 题条：衬线分歧点 + 底线 */
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-h{display:flex!important;align-items:baseline!important;
 gap:2.4mm!important;padding:0 0 2.6mm!important;margin:0 0 3mm!important;
 border-bottom:.5pt solid var(--line2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-h b{font-family:var(--serif)!important;
 font-size:11.8pt!important;font-weight:800!important;color:var(--ink)!important;
 line-height:1.45!important;letter-spacing:.04em!important;overflow-wrap:anywhere!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-h b::before{display:none!important;content:none!important}
/* 双栏对校：开放版式，不叠方框；一说赭节点、另一说蓝节点 */
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-arena{display:grid!important;
 grid-template-columns:minmax(0,1fr) 11mm minmax(0,1fr)!important;align-items:stretch!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-side{display:flex!important;flex-direction:column!important;
 gap:1.4mm!important;min-width:0!important;padding:0!important;background:transparent!important;
 border:0!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-side > i{display:inline-flex!important;
 align-items:center!important;gap:1.5mm!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:800!important;letter-spacing:.14em!important;line-height:1.6!important;
 color:var(--ink2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-side > i::before{content:""!important;
 flex:0 0 auto!important;width:1.5mm!important;height:1.5mm!important;background:var(--sc)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-sa{--sc:var(--ochre)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-sb{--sc:var(--blue)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-txt{font-family:var(--serif)!important;
 font-size:8.7pt!important;font-weight:600!important;line-height:1.86!important;color:var(--ink2)!important;
 text-align:justify!important;text-justify:inter-ideograph!important;overflow-wrap:anywhere!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-txt b{color:var(--ink)!important;font-weight:800!important}
/* 对校轴：虚线中缝 + 朱砂「对」章 */
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vs{position:relative!important;display:flex!important;
 align-items:center!important;justify-content:center!important;font-style:normal!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vs::before{content:""!important;position:absolute!important;
 left:50%!important;top:0!important;bottom:0!important;width:0!important;
 border-left:.5pt dashed var(--line2)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vs::after{content:"对"!important;position:relative!important;
 display:inline-grid!important;place-items:center!important;width:6.8mm!important;height:6.8mm!important;
 background:#fff!important;border:.8pt solid var(--cinnabar)!important;color:var(--cinnabar)!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:800!important;line-height:1!important;
 transform:rotate(-2deg)!important}
/* 补记行（异文补充字段） */
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-extra{display:flex!important;flex-direction:column!important;
 gap:1.6mm!important;margin-top:2.6mm!important;padding:0 0 0 2.8mm!important;
 border-left:1.6pt solid var(--line2)!important}
/* 裁断条：暖纸 + 狐橙左缘 + 实心「取」印 + 标签 / 证词两列 */
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-verdict{display:grid!important;
 grid-template-columns:auto minmax(0,1fr)!important;align-items:center!important;gap:0 3.2mm!important;
 margin-top:3mm!important;padding:2.8mm 3.6mm 2.8mm 3mm!important;background:#FDF8F4!important;
 border-left:2.4pt solid var(--fox-deep)!important;box-shadow:none!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-verdict > em{display:inline-grid!important;
 place-items:center!important;width:7.6mm!important;height:7.6mm!important;min-width:0!important;
 padding:0!important;box-sizing:border-box!important;background:var(--fox-deep)!important;
 color:#fff!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8.6pt!important;font-weight:800!important;line-height:1!important;
 letter-spacing:.02em!important;white-space:nowrap!important;transform:rotate(-2.4deg)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-verdict.off{background:#FAF9F6!important;
 border-left-color:var(--line2)!important;box-shadow:none!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-verdict.off > em{background:var(--muted)!important;
 transform:none!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vb{display:grid!important;
 grid-template-columns:17mm minmax(0,1fr)!important;gap:0 2.6mm!important;align-items:baseline!important;
 min-width:0!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vb > i{font-style:normal!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
 letter-spacing:.14em!important;line-height:1.7!important;color:var(--fox-deep)!important;
 white-space:nowrap!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-verdict.off .xl-ds-vb > i{color:var(--muted)!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vb > p{margin:0!important;padding:0!important;
 font-family:var(--serif)!important;font-size:8.9pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important;text-align:justify!important;
 text-justify:inter-ideograph!important;overflow-wrap:anywhere!important}
body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vb > p b{color:var(--ink)!important;font-weight:800!important}
@media (max-width:760px){
 body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-item.xl-dcl{grid-template-columns:1fr!important;
  gap:2.2mm!important;padding:3.6mm 4mm 4mm!important}
 body[data-shufa="xiaoliuren"] .xl-dcl-rail{flex-direction:row!important;align-items:baseline!important;
  justify-content:flex-start!important;gap:2.4mm!important;padding:0!important;border-right:0!important}
 body[data-shufa="xiaoliuren"] .xl-dcl-main{padding:0!important}
 body[data-shufa="xiaoliuren"] .xl-dcl-no::after{display:none!important;content:none!important}
 body[data-shufa="xiaoliuren"] .xl-dcl-tag{writing-mode:horizontal-tb!important;letter-spacing:.2em!important}
 body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-arena{grid-template-columns:1fr!important}
 body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vs{min-height:8mm!important}
 body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vs::before{left:0!important;right:0!important;
  top:50%!important;bottom:auto!important;width:auto!important;height:0!important;
  border-left:0!important;border-top:.5pt dashed var(--line2)!important}
 body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-verdict{grid-template-columns:auto minmax(0,1fr)!important;
  gap:0 2.6mm!important;padding:2.6mm 3mm!important}
 body[data-shufa="xiaoliuren"] .xl-ds-clash .xl-ds-vb{grid-template-columns:1fr!important;gap:1mm!important}
}

/* —— 小节题眉：术色编号 + 衬线题面 —— */
body[data-shufa="xiaoliuren"] .source-sub .h3-plate,
body[data-shufa="xiaoliuren"] .source-sub .h3-plate.long{gap:2.6mm!important;padding:0 0 1.8mm!important;
 border-bottom:1pt solid var(--ink)!important}
body[data-shufa="xiaoliuren"] .source-sub .h3-n,
body[data-shufa="xiaoliuren"] .source-sub .h3-plate.long .h3-n{font-family:var(--serif)!important;
 font-size:10.4pt!important;font-weight:700!important;color:var(--fox-deep)!important;letter-spacing:.02em!important;opacity:1!important}
body[data-shufa="xiaoliuren"] .source-sub .h3-t,
body[data-shufa="xiaoliuren"] .source-sub .h3-plate.long .h3-t{font-family:var(--serif)!important;
 font-size:13.4pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--ink)!important}
body[data-shufa="xiaoliuren"] .pe-title::before{display:none!important;content:none!important}

/* 单段白话总结（无 bh-list 时）收掉导语底部留白 */
body .bh-summary .bh-lead:last-child{margin-bottom:0!important}

@media (max-width:760px){
 body figure.xl-pan .w6-row{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body figure.pan-card.xl-pan .xl-ft-notes{grid-template-columns:1fr!important}
 body figure.pan-card.xl-pan .xl-ft-row{grid-template-columns:15mm minmax(0,1fr)!important;gap:2mm!important;
 padding:2.2mm 4.2mm!important}
 body .xl-steps{grid-template-columns:1fr!important}
 body .xl-step{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .xl-step:not(:last-child) .xl-step-res::after{display:none!important}
 body .xl-orbit{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body .xl-cards{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .xl-iw-card{flex-basis:100%!important;min-width:100%!important}
 body .xl-st-grid{grid-template-columns:1fr!important}
 body .xl-tm-grid{grid-template-columns:1fr!important}
 body .xl-compass-grid{grid-template-columns:1fr!important}
 body .xl-lg,body .xl-why-item{grid-template-columns:1fr!important;gap:1.4mm!important}
 body .xl-gap-row{grid-template-columns:12mm minmax(0,1fr)!important;gap:2.6mm!important;padding:3.6mm 4mm!important}
}
"""

_WX = {"木": "mu", "火": "huo", "土": "tu", "金": "jin", "水": "shui"}
_JUDGE = {"大安": "ji", "留连": "xiong", "速喜": "ji", "赤口": "xiong", "小吉": "ji", "空亡": "xiong"}
_PALACE_WX = {"大安": "mu", "留连": "shui", "速喜": "huo", "赤口": "jin", "小吉": "mu", "空亡": "tu"}
_PALACE_MOTTO = {"大安": "大安事事昌", "留连": "留连事难成", "速喜": "速喜喜来临",
                 "赤口": "官非切要防", "小吉": "凡事皆和合", "空亡": "空亡事不祥"}
_PALACE_RISK = {"大安": "安稳易僵、忌按兵不动", "留连": "拖、不明、防口舌",
                "速喜": "快而易急、防催过头", "赤口": "口舌、争执、防争斗",
                "小吉": "和合小得、防拖沓", "空亡": "落空、白忙、防强求"}
_TAG_TONE = (("决定", "decide"), ("修正", "revise"), ("刻度", "scale"),
             ("取象", "image"), ("无影响", "none"), ("不适用", "na"))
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


def _ft_html(text, label):
    """脚注单元格内容：符号行改图例签（○ 起点 / ● 月宫…），其余行把 → 染成路径箭头。"""
    t = (text or "").strip()
    if label == "符号" and any(g in t for g in "○●▲★"):
        syms, pos = [], 0
        while True:
            m = re.match(r"\s*([○●▲★])\s*([^\s○●▲★；;、，,。]+)", t[pos:])
            if not m:
                break
            syms.append((m.group(1), m.group(2)))
            pos += m.end()
        if len(syms) >= 2:
            tail = re.sub(r"^[\s；;，,。]+", "", t[pos:]).strip()
            out = [f'<span class="xl-ft-sym"><b>{esc(g)}</b>{esc(lab)}</span>'
                   for g, lab in syms]
            if tail:
                out.append(f'<span class="xl-ft-tail">{esc(tail)}</span>')
            return "".join(out)
    return esc(t).replace("→", '<em class="xl-ft-ar">→</em>')


def _rebuild_pan_foot(fig, soup):
    """盘脚注重排：原始 span 列表 → 图注账册（符号行成图例签、算式行箭头染狐橙）。

    只重排不改字；不再使用 span，避免继承通用盘脚注的「左上小方块」伪元素。
    """
    foot = fig.select_one(".pan-foot")
    if foot is None or "xl-foot" in (foot.get("class") or []):
        return
    raw = [txt(sp) for sp in foot.find_all("span")]
    raw = [t for t in raw if t]
    if not raw:
        return
    groups = []
    for t in raw:
        # 「月①→… 日②→… 时③→…」与上方 .w6-route 路径条重复，不再在脚注里重出
        if re.match(r"^月\s*①?\s*→", t):
            continue
        km = re.match(r"^([^：:]{1,8})[：:]\s*(.*)$", t)
        if km:
            label, body = km.group(1).strip(), km.group(2).strip()
        else:
            label, body = "", t
        if not label:
            if groups and groups[-1][0] == "三步":
                groups[-1][1].append(body)
            else:
                lbl = "对照" if ("本盘未落" in t or "只作对照" in t) else "注"
                groups.append([lbl, [body]])
        elif groups and groups[-1][0] == label:
            groups[-1][1].append(body)
        else:
            groups.append([label, [body]])
    if not groups:
        return
    regular = [g for g in groups if g[0] != "三步"]
    odd_last = bool(regular) and len(regular) % 2 == 1
    nhtml = ['<div class="xl-ft-notes">']
    for gi, (label, lines) in enumerate(groups):
        cls = ""
        if label == "三步":
            cls = " wide formula"
        elif odd_last and gi == len(groups) - 1:
            cls = " wide"
        text = "；".join(lines) if label == "三步" else " ".join(lines)
        nhtml.append(f'<div class="xl-ft-row{cls}"><i>{esc(label)}</i>'
                     f'<div class="xl-ft-v">{_ft_html(text, label)}</div></div>')
    nhtml.append("</div>")
    foot.replace_with(soup_of(f'<div class="pan-foot xl-foot">{"".join(nhtml)}</div>'))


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
    _rebuild_pan_foot(fig, soup)


def _token_html(tok):
    """数步链上的单枚落宫签：宫名 + 步数（末位步数用等宽小字）。"""
    tok = (tok or "").strip()
    if not tok:
        return ""
    m = re.match(r"^(.*?)(\d+|初[一二三四五六七八九十]+)$", tok)
    if m and m.group(1):
        return (f'<i class="xl-tok"><b>{esc(m.group(1))}</b>'
                f'<em>{esc(m.group(2))}</em></i>')
    return f'<i class="xl-tok">{esc(tok)}</i>'


def _polish_steps(soup):
    """三步掐指：重排为三步路径谱（节点头 + 落宫牌 + 数位格 + 数步链）。"""
    roles = ("因", "过程", "果 · 最终断")
    for steps in soup.select(".xl-steps"):
        for idx, a in enumerate(list(steps.select("article.xl-step")), 1):
            cls = [c for c in (a.get("class") or [])
                   if c not in ("xl-wx-mu", "xl-wx-huo", "xl-wx-tu", "xl-wx-jin", "xl-wx-shui")]
            if "xl-step" not in cls:
                continue
            palace = txt(a.select_one(".xl-step-res b"))
            wx = _PALACE_WX.get(palace, "")
            if wx and ("xl-wx-" + wx) not in cls:
                cls.append("xl-wx-" + wx)
            k_text = txt(a.select_one(".xl-step-k"))
            meta, formula = [], ""
            for f in a.select(".xl-step-f"):
                lab = txt(f.find("i"))
                sp = f.find("span")
                if "formula" in (f.get("class") or []):
                    formula = txt(sp)
                else:
                    meta.append((lab, txt(sp)))
            toks = [t for t in formula.split("→") if t.strip()]
            parts = []
            for ti, t in enumerate(toks):
                h = _token_html(t)
                if ti == len(toks) - 1:
                    h = h.replace('class="xl-tok"', 'class="xl-tok hit"', 1)
                if ti:
                    parts.append('<em class="xl-tok-ar">→</em>')
                parts.append(h)
            tok_html = "".join(parts)
            role = roles[idx - 1] if idx <= 3 else ""
            meta_html = "".join(
                f'<div class="xl-step-mf"><i>{esc(lab)}</i><b>{esc(val)}</b></div>'
                for lab, val in meta)
            html = (
                f'<article class="{" ".join(cls)}" data-step="{idx}">'
                f'<div class="xl-step-top"><span class="xl-step-node">{idx}</span>'
                f'<span class="xl-step-k">{esc(k_text)}</span>'
                + (f'<em class="xl-step-role">{esc(role)}</em>' if role else "")
                + '</div>'
                f'<div class="xl-step-medal"><b>{esc(palace)}</b><em>落宫</em></div>'
                + (f'<div class="xl-step-meta">{meta_html}</div>' if meta_html else "")
                + (f'<div class="xl-step-chain"><i>落宫算式</i>'
                   f'<div class="xl-step-toks">{tok_html}</div></div>' if tok_html else "")
                + '</article>')
            a.replace_with(soup_of(html))


def _polish_cert(soup):
    """确定性标注：修三态判定并按「三鉴谱 · 典藏证书」重排。

    版式：题头（朱印「鉴」+ 三类计数）→ 确定 / 不确定 / 矛盾 三鉴横展；
    每鉴左立竖排双线方章与计数、右列逐条证词，纸白底不铺色块。
    """
    cert = soup.select_one(".at-cert")
    if cert is None or "xl-cert" in (cert.get("class") or []):
        return
    buckets = {"ok": [], "pending": [], "doubt": []}
    for item in cert.select(".ac-item"):
        t_el = item.select_one(".ac-h i")
        title = txt(t_el) if t_el is not None else ""
        stamp = txt(item.select_one(".ac-stamp"))
        b_el = item.select_one(".ac-b")
        body = inner(b_el) if b_el is not None else ""
        note_el = item.select_one(".ac-note")
        note = txt(note_el).strip() if note_el is not None else ""
        verdict, rest = "", note
        m = re.match(r"^[^\u4e00-\u9fffA-Za-z0-9]*\s*(确定|不确定|部分不确定|矛盾但可解释|矛盾|存疑)"
                     r"\s*[：:]\s*(.*)$", note)
        if m:
            verdict, rest = m.group(1), m.group(2)
        probe = verdict or note[:16] + " " + stamp
        if "矛盾" in probe:
            tone = "doubt"
            stamp_txt = "矛盾·可解释" if "可解释" in probe else "矛盾"
        elif "不确定" in probe:
            tone = "pending"
            stamp_txt = "部分不确定" if "部分不确定" in probe else "不确定"
        elif "确定" in probe:
            tone = "ok"
            stamp_txt = "确定"
        else:
            tone = "pending"
            stamp_txt = stamp or "标注"
        buckets[tone].append({"title": title, "stamp": stamp_txt,
                              "body": body, "note": rest.strip()})
    total = sum(len(v) for v in buckets.values())
    if not total:
        return
    meta = (("ok", "确定", "可复现", "定", "换人重数结果一致 · 可按占时重放"),
            ("pending", "不确定", "流派分歧", "疑", "释义推断 · 两种取法并列"),
            ("doubt", "矛盾", "信号冲突", "辨", "文献不一致 · 冲突但可解释"))
    tally = []
    for tone, label, _en, _wm, _sub in meta:
        n = len(buckets[tone])
        tally.append(f'<span class="{tone}"><i></i>{esc(label)}<b>{n:02d}</b></span>')
    secs = []
    for tone, label, en, wm, subline in meta:
        entries = buckets[tone]
        cards = []
        for i, it in enumerate(entries, 1):
            note_html = (f'<p class="ac-note">{esc(it["note"])}</p>'
                         if it["note"] else "")
            cards.append(
                f'<article class="ac-item {tone}">'
                f'<header class="ac-h"><span class="ac-no">{i:02d}</span>'
                f'<i>{esc(it["title"])}</i>'
                f'<em class="ac-stamp">{esc(it["stamp"])}</em></header>'
                f'<div class="ac-b">{it["body"]}</div>{note_html}</article>')
        body_html = "".join(cards) if cards else '<p class="xl-cert-empty">本栏无此项</p>'
        secs.append(
            f'<section class="xl-cert-sec {tone}" data-wm="{wm}">'
            f'<aside class="xl-cert-rail"><em class="xl-cert-vseal">{esc(label)}</em>'
            f'<i class="xl-cert-ren">{esc(en)}</i>'
            f'<span class="xl-cert-tone-note">{esc(subline)}</span>'
            f'<b class="xl-cert-cnt">{len(entries):02d}</b>'
            f'<span class="xl-cert-unit">项</span></aside>'
            f'<div class="xl-cert-list">{body_html}</div></section>')
    cap_html = ('<div class="xl-cert-cap"><div class="xl-cert-hd">'
                '<em class="xl-cert-seal">鉴</em><div>'
                '<b>确定性标注</b>'
                '<span>确定 / 不确定 / 矛盾 —— 三类判据逐条列明，不强行调和，不把不确定说成确定</span>'
                '</div></div>'
                f'<div class="xl-cert-tally">{"".join(tally)}</div></div>')
    segs = "".join(
        f'<i class="{tone}" style="width:{len(buckets[tone]) / total * 100:.1f}%"></i>'
        for tone, *_ in meta if buckets[tone])
    scale_html = f'<div class="xl-cert-scale">{segs}</div>'
    new = soup_of(f'<div class="at-cert xl-cert">{cap_html}{scale_html}{"".join(secs)}</div>')
    cert.replace_with(new)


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
            cards.append((k, vh))
    # 第三行：从盘面注入「本术要点」
    fig = soup.select_one("figure.pan-card")
    route_steps = []
    if fig is not None:
        for st in fig.select(".w6-route .w6-step"):
            lab = txt(st.find("i"))
            val = txt(st.find("b"))
            if lab or val:
                route_steps.append((lab, val))
    if route_steps:
        lead = " → ".join(f"{l} {p}".strip() for l, p in route_steps)
        tail = route_steps[-1][1]
        ftxt = ("六宫环序：大安 → 留连 → 速喜 → 赤口 → 小吉 → 空亡。<b>本盘</b>："
                + esc(lead) + "（最终以时宫为断＝" + esc(tail) + "）。<b>要点</b>："
                "月看起因、日看过程、时看结果；三步连续顺数，不跳数、不重起。")
        cards.append(("本术要点", ftxt))
    if not cards:
        return
    # —— 六宫环谱：落点宫加五行顶线与符号（●月 / ▲日 / ★时） ——
    glyphs = ("●", "▲", "★")
    hits = {}
    for i, (_lab, pal) in enumerate(route_steps[:3]):
        hits.setdefault(pal, []).append(glyphs[i])
    ring = []
    for pal in ("大安", "留连", "速喜", "赤口", "小吉", "空亡"):
        wx = _PALACE_WX.get(pal, "")
        gl = "".join(hits.get(pal, []))
        cls = " hit" if gl else ""
        glh = f'<em>{esc(gl)}</em>' if gl else ""
        ring.append(f'<span class="xl-lg-node xl-wx-{wx}{cls}"><b>{esc(pal)}</b>{glh}</span>')
    ring_html = ('<em class="xl-lg-arr">→</em>'.join(ring)
                 + '<em class="xl-lg-loop">↺ 回大安</em>')
    notes = []
    for k, vh in cards:
        mark = "要" if "要点" in k else (k[:1] or "注")
        notes.append(f'<article class="xl-lg"><em class="xl-lg-mark">{esc(mark)}</em>'
                     f'<div class="xl-lg-b"><span class="xl-lg-k">{esc(k)}</span>'
                     f'<p class="xl-lg-v">{vh}</p></div></article>')
    new = soup_of(
        '<div class="xl-legend"><div class="xl-cap"><b>盘图读法</b>'
        '<span>读法 · 符号 · 本术要点 —— 六宫环与三宫落点怎么看</span></div>'
        '<div class="xl-lg-board">'
        f'<div class="xl-lg-ring"><i class="xl-lg-rtag">六宫环序</i>{ring_html}</div>'
        '<div class="xl-lg-legend"><i class="xl-lg-rtag">读图符号</i>'
        '<span class="xl-lg-sym"><b>○</b>起点</span>'
        '<span class="xl-lg-sym"><b>●</b>月宫</span>'
        '<span class="xl-lg-sym"><b>▲</b>日宫</span>'
        '<span class="xl-lg-sym"><b>★</b>时宫 · 最终</span>'
        '<span class="xl-lg-sym"><b>①②③</b>步序</span></div>'
        f'</div><div class="xl-lg-notes">{"".join(notes)}</div></div>')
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
    # 未落三宫图：从盘面取未中的宫，虚线宫签并置 + 「≠ 没有」
    fig = soup.select_one("figure.pan-card")
    unhit = []
    if fig is not None:
        for c in fig.select(".w6-cell"):
            ccls = c.get("class") or []
            if "hit" not in ccls and "main" not in ccls:
                nm = txt(c.find("b"))
                if nm and nm not in unhit:
                    unhit.append(nm)
    if unhit:
        chips = "".join(
            f'<span class="xl-gap-chip xl-wx-{_PALACE_WX.get(nm, "")}"><b>{esc(nm)}</b></span>'
            for nm in unhit)
        wrap.append(soup_of(
            '<div class="xl-gap-strip"><i class="xl-gap-sk">本盘未落</i>' + chips
            + '<span class="xl-gap-neq"><em>≠</em><b>没有</b></span></div>'))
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
        for tg in imp.select(".xl-iw-tag"):
            t = txt(tg)
            tone = next((v for k, v in _TAG_TONE if k in t), "")
            if tone and ("xl-tg-" + tone) not in (tg.get("class") or []):
                tg["class"] = list(tg.get("class") or []) + ["xl-tg-" + tone]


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


def _dv_card(idx, tone, title_html, fields, verdict_html="", verdict_label="本报告取谁",
             stamp=None):
    """分歧并列单条：合议 · 裁断谱——
    左题签（分歧 01 + 衬线大題 + 取／不取方印）→ 中合议（分叉括线 + 左小色方节点签
    + 右衬线正文，单／多说不限）→ 右裁断（暖纸 + 朱砂左缘 + 实心「判」印 + 取谁 + 裁断正文）。"""
    stamp = stamp or ("不取" if tone == "off" else "取")
    fields = [(lbl, val) for lbl, val in fields if (lbl or val)]
    voices = []
    for lbl, val in fields:
        voices.append(
            f'<div class="xl-dv-voice"><span class="xl-dv-wire l"></span>'
            f'<div class="xl-dv-lane"><i class="xl-dv-k">{esc(lbl)}</i>'
            f'<div class="xl-dv-txt">{val}</div></div>'
            f'<span class="xl-dv-wire r"></span></div>')
    if not voices:
        voices.append('<div class="xl-dv-voice"><span class="xl-dv-wire l"></span>'
                      '<div class="xl-dv-lane"><i class="xl-dv-k">—</i>'
                      '<div class="xl-dv-txt"></div></div>'
                      '<span class="xl-dv-wire r"></span></div>')
    mid = f'<div class="xl-dv-mid"><div class="xl-dv-voices">{"".join(voices)}</div></div>'
    verdict = ""
    extra = " solo"
    if verdict_html:
        seal = "存" if tone == "off" else "判"
        verdict = (
            '<div class="xl-dv-verdict"><div class="xl-dv-vhead">'
            f'<em class="xl-dv-seal">{seal}</em>'
            f'<b class="xl-dv-vlabel">{esc(verdict_label)}</b>'
            '<em class="xl-dv-vtag">裁断</em></div>'
            f'<div class="xl-dv-vtext">{verdict_html}</div></div>')
        extra = ""
    return (f'<article class="xl-dv {tone}{extra}">'
            f'<div class="xl-dv-meta"><em class="xl-dv-no"><i>分歧</i>'
            f'<b>{idx:02d}</b></em>'
            f'<b class="xl-dv-title">{title_html}</b>'
            f'<em class="xl-dv-stamp">{esc(stamp)}</em></div>'
            f'{mid}{verdict}</article>')


def _polish_diverge_mosaic(soup):
    """分歧段的通用 at-mosaic（长单元格表）→ xl-diverge 分行账册。"""
    for mos in list(soup.select(".at-mosaic")):
        h3 = mos.find_previous("h3")
        prev = mos.find_previous_sibling()
        mark = txt(prev) if prev is not None else ""
        ht = txt(h3) if h3 is not None else ""
        if not (re.match(r"^6\.[1367]", ht) or "分歧" in mark):
            continue
        cards = []
        for tile in mos.select(".at-tile"):
            t_el = tile.find("i")
            title = inner(t_el).strip() if t_el is not None else ""
            title = re.sub(r"^<b>(.*)</b>$", r"\1", title, flags=re.S)
            b_el = tile.find("b")
            say = inner(b_el) if b_el is not None else ""
            n_el = tile.select_one(".at-note")
            take = inner(n_el) if n_el is not None else ""
            plain = txt(n_el) if n_el is not None else ""
            off = any(k in plain for k in ("不取", "未落", "仅存档", "存档"))
            tone = "off" if off else "take"
            cards.append(_dv_card(len(cards) + 1, tone, title,
                                  [("说法与出处", say)], take))
        if not cards:
            continue
        sub = _section_sub(h3, mos) if h3 is not None else ""
        new = soup_of(
            f'<div class="xl-diverge"><div class="xl-cap"><b>分歧并列 · 并列不择一</b>'
            f'<span>{esc(sub)}</span></div><div class="xl-dv-grid">{"".join(cards)}</div></div>')
        mos.replace_with(new)


def _polish_diverge(soup):
    _polish_diverge_mosaic(soup)
    for opt in list(soup.select(".at-options")):
        h3 = opt.find_previous("h3")
        if h3 is None:
            continue
        cards = []
        for a in opt.select("article.ato"):
            tone = "off" if "off" in (a.get("class") or []) else "take"
            h = a.find("header")
            b = h.find("b") if h is not None else None
            title = esc(txt(b)) if b is not None else ""
            stamp_el = h.select_one(".ato-stamp") if h is not None else None
            stamp = txt(stamp_el) if stamp_el is not None else None
            fields = []
            for f in a.select(".ato-f"):
                i_el = f.find("i")
                s_el = f.find("span")
                fields.append((txt(i_el), inner(s_el) if s_el is not None else ""))
            v = a.select_one(".ato-v")
            vlabel, vhtml = "本报告取谁", ""
            if v is not None:
                vi = v.find("i")
                if vi is not None:
                    vlabel = txt(vi) or vlabel
                    vi.extract()
                vhtml = inner(v)
            cards.append(_dv_card(len(cards) + 1, tone, title, fields, vhtml, vlabel, stamp))
        if not cards:
            continue
        sub = _section_sub(h3, opt)
        new = soup_of(
            f'<div class="xl-diverge"><div class="xl-cap"><b>分歧并列 · 并列不择一</b>'
            f'<span>{esc(sub)}</span></div><div class="xl-dv-grid">{"".join(cards)}</div></div>')
        opt.replace_with(new)


def _polish_reasons(soup):
    for dl in list(soup.select("div.def-list")):
        h3 = dl.find_previous("h3")
        if h3 is None or not re.match(r"^6\.[137]", txt(h3)):
            continue
        pairs = []
        for r in dl.select(".def-row"):
            k = txt(r.select_one(".def-k"))
            v_el = r.select_one(".def-v")
            vh = inner(v_el) if v_el is not None else ""
            if k or vh:
                pairs.append((k, vh))
        if not pairs:
            continue
        n = len(pairs)
        rows = []
        for i, (k, vh) in enumerate(pairs):
            if "校验" in k or "另一说" in k:
                mark, tone = "校", "check"
            elif "取" in k:
                mark, tone = "取", "take"
            else:
                mark, tone = "判", "judge"
            if i == 0:
                cls = "xl-rs-row xl-rs-main"
            else:
                cls = "xl-rs-row xl-rs-half"
                if i == n - 1 and (n - 1) % 2 == 1:
                    cls += " xl-rs-wide"
            rows.append(
                f'<div class="{cls}" data-tone="{tone}">'
                f'<div class="xl-rs-head"><em class="xl-rs-mark">{mark}</em>'
                f'<span class="xl-rs-k">{esc(k)}</span></div>'
                f'<div class="xl-rs-v">{vh}</div></div>')
        new = soup_of('<div class="xl-reasons"><div class="xl-cap"><b>取舍理由 · 校验价值</b>'
                      '<span>各判什么 · 取谁为什么 · 另一说留作什么校验</span></div>'
                      + "".join(rows) + "</div>")
        dl.replace_with(new)


def _ds_verdict(vhtml, label):
    """取谁印条：狐狸实心方印「取 / 不取」+ 标签 + 证词。"""
    plain = re.sub(r"<[^>]+>", "", vhtml or "")
    off = "不取" in plain
    seal = "不取" if off else "取"
    cls = " off" if off else ""
    return (f'<div class="xl-ds-verdict{cls}"><em>{seal}</em>'
            f'<div class="xl-ds-vb"><i>{esc(label or "本报告取谁")}</i>'
            f'<p>{vhtml}</p></div></div>')


def _ds_card(kind, no, title, fields):
    head = (f'<header class="xl-ds-h"><span class="at-d-no">{esc(no)}</span>'
            f'<b>{title}</b></header>')
    if kind == "clash":
        a = b = v = None
        vlabel, extra = "本报告取谁", []
        for k, val in fields:
            if "另一说" in k:
                b = (k, val)
            elif "一说" in k:
                a = (k, val)
            elif "取谁" in k:
                vlabel, v = k, val
            else:
                extra.append((k, val))
        arena = ""
        if a or b:
            side_a = (f'<div class="xl-ds-side xl-ds-sa"><i>{esc(a[0] if a else "一说")}</i>'
                      f'<div class="xl-ds-txt">{a[1] if a else ""}</div></div>')
            side_b = (f'<div class="xl-ds-side xl-ds-sb"><i>{esc(b[0] if b else "另一说")}</i>'
                      f'<div class="xl-ds-txt">{b[1] if b else ""}</div></div>')
            arena = f'<div class="xl-ds-arena">{side_a}<em class="xl-ds-vs"></em>{side_b}</div>'
        extra_html = ""
        if extra:
            rows = "".join(f'<div class="xl-ds-f"><i>{esc(k)}</i><span>{val}</span></div>'
                           for k, val in extra)
            extra_html = f'<div class="xl-ds-extra">{rows}</div>'
        rail = (f'<aside class="xl-dcl-rail"><b class="xl-dcl-no">{esc(no)}</b>'
                f'<i class="xl-dcl-tag">异文</i></aside>')
        chead = f'<header class="xl-ds-h"><b>{title}</b></header>'
        return (f'<article class="at-dossier xl-ds-item xl-dcl">{rail}'
                f'<div class="xl-dcl-main">{chead}{arena}{extra_html}'
                f'{_ds_verdict(v or "", vlabel)}</div></article>')
    if kind == "adjud":
        v = vlabel = None
        rest = []
        for k, val in fields:
            if "取谁" in k:
                vlabel, v = k, val
            else:
                rest.append((k, val))
        mesh = ('<div class="xl-ds-mesh">' + "".join(
            f'<div class="xl-ds-f"><i>{esc(k)}</i><span>{val}</span></div>'
            for k, val in rest) + '</div>') if rest else ""
        return (f'<article class="at-dossier xl-ds-item">{head}{mesh}'
                f'{_ds_verdict(v or "", vlabel or "本报告取谁")}</article>')
    rest, tail = [], None
    for k, val in fields:
        if "收束" in k or "一句话" in k:
            tail = (k, val)
        else:
            rest.append((k, val))
    mesh = ('<div class="xl-ds-mesh">' + "".join(
        f'<div class="xl-ds-f"><i>{esc(k)}</i><span>{val}</span></div>'
        for k, val in rest) + '</div>') if rest else ""
    sum_html = (f'<div class="xl-ds-sum"><i>{esc(tail[0])}</i><span>{tail[1]}</span></div>'
                if tail else "")
    return f'<article class="at-dossier xl-ds-item">{head}{mesh}{sum_html}</article>'


def _polish_dossiers(soup):
    """档案条目（表）→ 图：一说/另一说 → 异文对撞谱；各判什么/依据 → 裁决牌；
    其余（九节五步链点检）→ 链点检。"""
    for grp in list(soup.select(".at-dossiers")):
        items = []
        for it in grp.select(".at-dossier"):
            hdr = it.find("header")
            no = txt(hdr.select_one(".at-d-no")) if hdr is not None else ""
            b = hdr.find("b") if hdr is not None else None
            title = inner(b).strip() if b is not None else ""
            fields = []
            for f in it.select(".at-f"):
                i_el = f.find("i")
                s_el = f.find("span")
                fields.append((txt(i_el), inner(s_el) if s_el is not None else ""))
            if not title and not fields:
                continue
            items.append((no or f"{len(items) + 1:02d}", title, fields))
        if not items:
            continue
        all_labels = [k for _n, _t, fs in items for k, _ in fs]
        if any("另一说" in k for k in all_labels):
            kind = "clash"
        elif any("各判什么" in k for k in all_labels):
            kind = "adjud"
        else:
            kind = "chain"
        cards = [_ds_card(kind, no, title, fields) for no, title, fields in items]
        new = soup_of(f'<div class="at-dossiers xl-ds xl-ds-{kind}">{"".join(cards)}</div>')
        grp.replace_with(new)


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
    names = [txt(b) for b in soup.select(".xl-steps article.xl-step .xl-step-res b")]
    shi = names[2] if len(names) >= 3 else ""
    sub = ("趋吉行动图版 · 对应时宫%s「%s」—— 每条附「据」，按盘面信号排优先级"
           % (shi, _PALACE_MOTTO.get(shi, "本类口诀"))) if shi else \
        "趋吉行动图版 —— 每条附「据」，按盘面信号排优先级"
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
        html = board_html("xl-actions", "ji", "趋吉", sub, items)
        act.replace_with(soup_of(html))


def _polish_avoid(soup):
    names = [txt(b) for b in soup.select(".xl-steps article.xl-step .xl-step-res b")]
    ri = names[1] if len(names) >= 3 else ""
    sub = ("避凶红线 · 对应日宫%s「%s」—— 触碰即败，不碰才有回旋"
           % (ri, _PALACE_RISK.get(ri, "盘面风险信号"))) if ri else \
        "避凶红线 —— 触碰即败，不碰才有回旋"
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
        html = board_html("xl-avoid", "bi", "避凶", sub, items)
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
    _polish_steps(soup)
    _polish_cert(soup)
    _polish_legend(soup)
    _polish_palaces(soup)
    _polish_gaps(soup)
    _polish_impact(soup)
    _polish_grade_scores(soup)
    _polish_why(soup)
    _polish_diverge(soup)
    _polish_reasons(soup)
    _polish_dossiers(soup)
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
    _xlr_zhangjue(soup)


# ================= 色彩升级（v3）：六宫环/卡片全五行三色（浅底+字色+边框）+ 暖纸层次 =================
CSS_V3 = r"""
body .xl-on.xl-wx-mu,body .xl-card.xl-wx-mu,body .xl-lg-node.xl-wx-mu,body .xl-gap-chip.xl-wx-mu{--wx-c:var(--wx-mu-c);--wx-w:var(--wx-mu-s);--wx-b:var(--wx-mu-b);--wx-s:var(--wx-mu-s)}
body .xl-on.xl-wx-huo,body .xl-card.xl-wx-huo,body .xl-lg-node.xl-wx-huo,body .xl-gap-chip.xl-wx-huo{--wx-c:var(--wx-huo-c);--wx-w:var(--wx-huo-s);--wx-b:var(--wx-huo-b);--wx-s:var(--wx-huo-s)}
body .xl-on.xl-wx-tu,body .xl-card.xl-wx-tu,body .xl-lg-node.xl-wx-tu,body .xl-gap-chip.xl-wx-tu{--wx-c:var(--wx-tu-c);--wx-w:var(--wx-tu-s);--wx-b:var(--wx-tu-b);--wx-s:var(--wx-tu-s)}
body .xl-on.xl-wx-jin,body .xl-card.xl-wx-jin,body .xl-lg-node.xl-wx-jin,body .xl-gap-chip.xl-wx-jin{--wx-c:var(--wx-jin-c);--wx-w:var(--wx-jin-s);--wx-b:var(--wx-jin-b);--wx-s:var(--wx-jin-s)}
body .xl-on.xl-wx-shui,body .xl-card.xl-wx-shui,body .xl-lg-node.xl-wx-shui,body .xl-gap-chip.xl-wx-shui{--wx-c:var(--wx-shui-c);--wx-w:var(--wx-shui-s);--wx-b:var(--wx-shui-b);--wx-s:var(--wx-shui-s)}

/* 题首：暖纸渐变 */
body figure.pan-card .pan-cap.xl-cap.xl-cap,body .xl-cap.xl-cap.xl-cap{background:linear-gradient(90deg,#FCFAF6 0,#fff 72%)!important;border-bottom:.5pt solid var(--line2)!important}
body .xl-cap b{color:var(--ink)!important}

/* 六宫环：五行浅底渐变 + 五行顶线 + 细线格；落宫暖纸赭框 */
body .xl-orbit{gap:.5pt!important;background:var(--line2)!important;padding:0!important;border:.5pt solid var(--line2)!important;border-radius:0!important}
body .xl-orbit .xl-on{background:linear-gradient(180deg,#fff 0,var(--wx-w,#FCFBF8) 100%)!important;border:0!important;border-top:1.6pt solid var(--wx-c,var(--line2))!important;border-radius:0!important}
body .xl-orbit .xl-on-name{color:var(--wx-c,var(--ink))!important}
body .xl-orbit .xl-on-mk em{background:#fff!important;border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important}
body .xl-orbit .xl-on.hit{background:linear-gradient(180deg,#FFFDF9 0,#FDF7F0 100%)!important;border-top-color:var(--fox-deep)!important;box-shadow:inset 0 -1.6pt 0 var(--fox-deep)!important}
body .xl-orbit .xl-on.hit .xl-on-name{color:var(--ink)!important}

/* 六宫卡片：五行浅底渐变 + 五行顶线 + 细线格；命中暖纸 */
body .xl-cards{gap:.5pt!important;background:var(--line2)!important}
body .xl-card{background:linear-gradient(180deg,#fff 0,var(--wx-w,#FCFBF8) 14%)!important;border:0!important;border-top:2pt solid var(--wx-c,var(--line2))!important}
body .xl-card.hit{background:linear-gradient(180deg,#FFFDF9 0,#FDF7F0 100%)!important;border-top-color:var(--fox-deep)!important;box-shadow:inset 0 0 0 .5pt var(--fox-soft)!important}
body .xl-card header b{color:var(--ink)!important}
body .xl-card header{border-bottom:.5pt solid var(--line)!important}
body .xl-card .xl-cf{border-bottom:.5pt dotted var(--line2)!important}
body .xl-card .xl-cf i{color:var(--muted)!important}
body .xl-card .xl-cf span{color:var(--ink2)!important}
body .xl-card .xl-cf:first-of-type span{color:var(--wx-c,var(--ink))!important;font-weight:700!important}

/* 图例：白底胶囊节点 + 五行浅底 + 落点赭边 */
body .xl-legend .xl-lg-node{background:var(--wx-w,#fff)!important;border-color:var(--wx-b,var(--line2))!important}
body .xl-legend .xl-lg-node b{color:var(--wx-c,var(--ink))!important}
body .xl-legend .xl-lg-node.hit{background:#FDF7F0!important;border-color:var(--fox-deep)!important;box-shadow:inset 0 -1.4pt 0 var(--fox-deep)!important}
body .xl-legend .xl-lg-node.hit b{color:var(--ink)!important}
"""

CSS_V2 = CSS_V2 + CSS_V3


# ==== v1.16 新字段视觉层：落宫掌诀（xl-zhangjue / id xlr-zhangjue）—— 1.3 六宫全表之后 ====
from ._common import cards_of, esc, pick_card, soup_of, txt

CSS_XL_ZHANGJUE = r"""
/* ===== v1.16 小六壬专属：落宫掌诀（xl-zhangjue）—— 放在 1.3 六宫全表 xl-palaces 之后 ===== */
body .xl-zhangjue{margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .xl-zhangjue .xl-zj-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .xl-zhangjue .xl-zj-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .xl-zhangjue .xl-zj-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .xl-zhangjue .xl-zj-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}
body .xl-zhangjue .xl-zj-body{display:grid!important;grid-template-columns:46mm minmax(0,1fr)!important;align-items:stretch!important}
body .xl-zhangjue .xl-zj-side{display:flex!important;flex-direction:column!important;gap:2.2mm!important;padding:3.2mm 3.6mm!important;background:#FBF9F4!important;border-right:.5pt solid var(--line)!important}
body .xl-zhangjue .xl-zj-badge{display:flex!important;align-items:center!important;gap:1.8mm!important;flex-wrap:wrap!important}
body .xl-zhangjue .xl-zj-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:7.6mm!important;height:7.6mm!important;background:var(--fox-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;line-height:1!important}
body .xl-zhangjue .xl-zj-gong{flex:1 1 100%!important;font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;line-height:1.1!important;letter-spacing:.06em!important;color:var(--ink)!important}
body .xl-zhangjue .xl-zj-row{display:flex!important;flex-direction:column!important;gap:.8mm!important;padding-top:2mm!important;border-top:.5pt solid var(--line)!important}
body .xl-zhangjue .xl-zj-k{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body .xl-zhangjue .xl-zj-pos{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;line-height:1.5!important;color:var(--ink)!important}
body .xl-zhangjue .xl-zj-jue{display:flex!important;flex-direction:column!important;gap:2mm!important;margin:0!important;padding:3.2mm 4.2mm!important;background:#fff!important;border:0!important;border-radius:0!important}
body .xl-zhangjue .xl-zj-jk{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .xl-zhangjue .xl-zj-jk::before{content:""!important;width:1.4mm!important;height:1.4mm!important;background:var(--fox)!important}
body .xl-zhangjue .xl-zj-verse{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1.4mm 5mm!important}
body .xl-zhangjue .xl-zj-verse p{display:flex!important;align-items:baseline!important;gap:1.8mm!important;margin:0!important;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:600!important;line-height:1.85!important;color:var(--ink)!important}
body .xl-zhangjue .xl-zj-no{font-style:normal!important;font-family:var(--num)!important;font-size:6.4pt!important;font-weight:700!important;color:var(--faint)!important;letter-spacing:.04em!important;flex:0 0 auto!important}
@media (max-width:760px){
 body .xl-zhangjue .xl-zj-body{grid-template-columns:1fr!important}
 body .xl-zhangjue .xl-zj-side{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .xl-zhangjue .xl-zj-verse{grid-template-columns:1fr!important}
}
"""


def _xlr_zhangjue(soup):
    """解析 F 表「掌位/口诀」卡（落宫可缺省，回退采自 1.3 落宫卡）→ 挂在 1.3 xl-palaces 之后。
body .xl-palaces .xl-zhangjue,body .xl-steps .xl-zhangjue{margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important}
"""
    if soup.select_one(".xl-zhangjue"):
        return
    cards = cards_of(soup)
    if not cards:
        return
    zw = pick_card(cards, "掌位")
    kj = pick_card(cards, "口诀")
    if zw is None and kj is None:
        return
    # 落宫取「最终落宫 / 时宫 / 落宫名」卡；1.3 多宫同亮时不能盲取第一张 hit 卡
    lg_val = ""
    for want in ("最终落宫", "时宫", "落宫名", "落宫"):
        hit = next((c for c in cards if c["val"] and (
            c["title"] == want or (want == "最终落宫" and want in c["title"]))), None)
        if hit is not None:
            lg_val = hit["val"]
            break
    if not lg_val:
        hits = soup.select(".xl-palaces .xl-card.hit")
        for h in hits:
            ht = txt(h)
            if "★" in ht or "最终" in ht or "时宫" in ht:
                lg_val = txt(h.select_one("header b"))
                break
        if not lg_val:
            hit = (soup.select_one(".xl-palaces .xl-card.hit header b")
                   or soup.select_one(".xl-orbit .xl-on.hit .xl-on-name"))
            lg_val = txt(hit)
    side = []
    if lg_val:
        side.append('<div class="xl-zj-badge"><span class="xl-zj-seal">诀</span>'
                    '<span class="xl-zj-k">落宫</span>'
                    f'<b class="xl-zj-gong">{esc(lg_val)}</b></div>')
    else:
        side.append('<div class="xl-zj-badge"><span class="xl-zj-seal">诀</span>'
                    '<span class="xl-zj-k">掌诀</span></div>')
    if zw is not None:
        side.append('<div class="xl-zj-row"><span class="xl-zj-k">掌位</span>'
                    f'<b class="xl-zj-pos">{esc(zw["val"])}</b></div>')
    jue_html = ""
    if kj is not None:
        lines = [x.strip() for x in re.findall(r"[^。]+。?", kj["val"] or "") if x.strip()]
        if len(lines) <= 1:
            lines = [kj["val"]]
        ps = "".join(f'<p><em class="xl-zj-no">{i:02d}</em>{esc(x)}</p>'
                     for i, x in enumerate(lines, 1))
        jue_html = ('<blockquote class="xl-zj-jue"><span class="xl-zj-jk">口诀 · 六宫原文</span>'
                    f'<div class="xl-zj-verse">{ps}</div></blockquote>')
    sub = "掌位 · 落宫口诀原文（断语须回扣口诀字面）"
    node = soup_of(
        '<div class="xl-zhangjue"><div class="xl-zj-cap"><b>落宫掌诀 · 六宫口诀</b>'
        f'<span>{esc(sub)}</span></div>'
        f'<div class="xl-zj-body"><div class="xl-zj-side">{"".join(side)}</div>'
        f'{jue_html}</div></div>')
    if node is None:
        return
    anchor = soup.select_one(".xl-palaces") or soup.select_one(".xl-steps")
    if anchor is not None:
        anchor.append(node)
    else:
        from ._common import insert_after_impact
        insert_after_impact(soup, node)



CSS_V2 = CSS_V2 + "\n" + CSS_XL_ZHANGJUE
