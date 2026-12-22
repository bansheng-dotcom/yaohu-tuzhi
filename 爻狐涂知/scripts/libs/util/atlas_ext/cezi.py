# -*- coding: utf-8 -*-
"""测字 专属图鉴扩展（v2）。"""
import re

from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_foot,
                      V4_BASE_CSS, xv4_activate, xv4_mark, xv4_caps, xv4_points)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 17 测字：v2 专属图鉴（仅测字注入；统一题头 / 字卡盘图 / 读法三行 / 测字总览 / 影响总表 / 拆字法卡 / 六维字象 / 七级评级 / 评级上界 / 疏解 / 注疏 / 可证伪条件 / 三处分歧 / 应期 / 白话卡 / 前后事三段 / 趋吉避凶 / 今日一小步 / 判断停在哪 / 已知分歧 / 已知风险） ===== */

/* —— 统一题头（.cz-cap） —— */
body .cz-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:var(--card-wash)!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .cz-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .cz-cap b::before{content:"";flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .cz-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .cz-pan,body .cz-legend,body .cz-sum,body .cz-impact,body .cz-method,body .cz-dim,
body .cz-grade,body .cz-tiers,body .cz-basis,body .cz-notes,body .cz-rebut,body .cz-sects,
body .cz-split,body .cz-ges,body .cz-when,body .cz-stages,
body .cz-thesis{
 margin:3mm 0 5.6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

/* —— 1.1 字卡盘图（figure.pan-card.cz-pan） —— */
body .cz-pan{display:block!important}
body .cz-pan .cz-cap{margin:0!important;padding:2.4mm 4mm 1.8mm!important}
body .cz-pan .zi-wrap{display:grid!important;grid-template-columns:52mm minmax(0,1fr)!important;
 gap:0 5mm!important;align-items:stretch!important;margin:0!important;padding:3.4mm 4mm 3.6mm!important;
 background:var(--paper)!important;border:0!important}
body .cz-pan .zi-ge{display:flex!important;align-items:center!important;justify-content:center!important;
 min-height:46mm!important;margin:0!important;padding:0!important;background-color:var(--paper-deep)!important;
 background-image:linear-gradient(var(--line2),var(--line2)),linear-gradient(var(--line2),var(--line2))!important;
 background-size:100% .5pt,.5pt 100%!important;background-position:center,center!important;
 background-repeat:no-repeat!important;border:1pt solid var(--ink)!important;box-shadow:none!important}
body .cz-pan .zi-ge b{font-family:var(--serif)!important;font-size:62pt!important;font-weight:700!important;
 line-height:1!important;color:var(--ink)!important}
body .cz-pan .zi-lines{display:flex!important;flex-direction:column!important;justify-content:center!important;margin:0!important;padding:0!important}
body .cz-pan .cz-pan-row{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;
 gap:2.4mm!important;align-items:baseline!important;padding:1.7mm 0!important;
 border-bottom:.5pt solid var(--line)!important}
body .cz-pan .cz-pan-row:first-child{border-top:.5pt solid var(--line)!important}
body .cz-pan .cz-pan-row:last-child{border-bottom:0!important}
body .cz-pan .cz-pan-k{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--fox-deep)!important;line-height:1.55!important}
body .cz-pan .cz-pan-v{min-width:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}

/* —— 1.1 盘图读法三行（cz-legend，保留 verdict-card） —— */
body .cz-legend{display:flex!important;flex-direction:column!important}
body .cz-legend .vc-head.cz-cap{margin:0!important;padding:2.2mm 4mm 1.6mm!important;display:flex!important;
 align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;
 background:var(--card-wash)!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body .cz-legend .vc-head.cz-cap > span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 margin:0!important;padding:0!important;background:none!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;text-align:right!important}
body .cz-legend .vc-head.cz-cap > span::before{content:none!important}
body .cz-legend .vc-body{display:flex!important;flex-direction:column!important;margin:0!important;padding:0!important;
 background:var(--paper)!important}
body .cz-legend .cz-lg{display:block!important;margin:0!important;padding:2.6mm 4mm!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important}
body .cz-legend .cz-lg:last-child{border-bottom:0!important}
body .cz-legend .cz-lg .p-label{display:inline-block!important;margin:0 2.2mm 0 0!important;
 padding:.1mm 1.6mm!important;border:.5pt solid var(--fox-deep)!important;background:none!important;
 font-family:var(--sans)!important;font-size:7pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.6!important;white-space:nowrap!important}
body .cz-legend .cz-lg b{color:var(--ink)!important}

/* —— 1.2 测字总览字卡（cz-sum，签名类） —— */
body .cz-sum{display:grid!important;grid-template-columns:46mm minmax(0,1fr)!important;
 gap:0 6mm!important;align-items:stretch!important}
body .cz-sum .cz-cap{grid-column:1/-1!important;margin:0!important}
body .cz-sum .cz-char{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:1.4mm!important;margin:3.2mm 0 3.4mm 4mm!important;padding:4mm 2mm!important;
 align-self:stretch!important;
 border:1pt solid var(--ink)!important;background:var(--paper-deep)!important;text-align:center!important}
body .cz-sum .cz-char i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.18em!important;color:var(--muted)!important}
body .cz-sum .cz-char b{font-family:var(--serif)!important;font-size:56pt!important;font-weight:700!important;
 line-height:1!important;color:var(--ink)!important}
body .cz-sum .cz-char em{font-style:normal!important;font-size:6.6pt!important;line-height:1.56!important;
 color:var(--muted)!important}
body .cz-sum .cz-facts{display:flex!important;flex-wrap:wrap!important;gap:0 6mm!important;
 align-content:space-between!important;margin:2.4mm 4mm 2.8mm 0!important}
body .cz-sum .cz-fact{display:grid!important;grid-template-columns:18mm minmax(0,1fr)!important;
 flex:1 1 calc(50% - 3mm)!important;min-width:calc(50% - 3mm)!important;box-sizing:border-box!important;
 gap:2mm!important;align-items:baseline!important;padding:1.7mm 0!important;
 border-bottom:.5pt solid var(--line)!important;font-size:7.9pt!important;line-height:1.66!important;color:var(--ink2)!important}
body .cz-sum .cz-fact i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .cz-sum .cz-fact span b{color:var(--ink)!important}
body .cz-sum .cz-fact em{display:block!important;margin-top:.2mm!important;font-style:normal!important;
 font-size:6.8pt!important;line-height:1.58!important;color:var(--muted)!important}

/* —— 1.3 盘面影响总表（cz-impact / cz-imp-*） —— */
body .cz-impact{display:flex!important;flex-direction:column!important}
body .cz-impact .cz-cap{margin:0!important}
body .cz-imp-spec{display:flex!important;flex-direction:column!important;gap:1.6mm!important;
 padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--card-wash)!important}
body .cz-imp-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:1mm 3mm!important;flex-wrap:wrap!important}
body .cz-imp-top b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--ink)!important}
body .cz-imp-top span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important}
body .cz-imp-bar{display:flex!important;height:2mm!important;gap:1px!important;background:var(--line)!important}
body .cz-imp-bar i{display:block!important;min-width:2mm!important;background:var(--line2)!important}
body .cz-imp-bar i.foxt{background:var(--fox-deep)!important}
body .cz-imp-bar i.jade{background:var(--jade-deep)!important}
body .cz-imp-bar i.blue{background:var(--blue)!important}
body .cz-imp-legend{display:flex!important;flex-wrap:wrap!important;gap:1mm 4mm!important;
 font-size:6.6pt!important;color:var(--muted)!important}
body .cz-imp-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .cz-imp-legend span>i{display:inline-block!important;width:2mm!important;height:2mm!important;background:var(--line2)!important}
body .cz-imp-legend span.foxt>i{background:var(--fox-deep)!important}
body .cz-imp-legend span.jade>i{background:var(--jade-deep)!important}
body .cz-imp-legend span.blue>i{background:var(--blue)!important}
body .cz-imp-legend b{font-family:var(--num)!important;font-weight:700!important;color:var(--ink)!important}
body .cz-imp-group{display:flex!important;flex-direction:column!important}
body .cz-imp-gh{display:flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:2mm 4mm 1.6mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--card-wash)!important}
body .cz-imp-gh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .cz-imp-gh span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;color:var(--faint)!important}
body .cz-imp-grid{display:flex!important;flex-wrap:wrap!important;
 gap:1px!important;background:var(--line)!important}
body .cz-imp-card{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 flex:1 1 calc(25% - .75px)!important;min-width:calc(25% - .75px)!important;box-sizing:border-box!important;
 padding:2.8mm 3.2mm!important;border:0!important;background:var(--paper)!important}
body .cz-imp-card.foxt{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .cz-imp-card.jade{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .cz-imp-card.blue{box-shadow:inset 0 1.6pt 0 var(--blue)!important}
body .cz-imp-card.mute{box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .cz-imp-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .cz-imp-no{font-family:var(--num)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important}
body .cz-imp-tag{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important}
body .cz-imp-card.foxt .cz-imp-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .cz-imp-card.jade .cz-imp-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .cz-imp-card.blue .cz-imp-tag{border-color:var(--blue)!important;color:var(--blue)!important}
body .cz-imp-card h5{margin:1mm 0 .2mm!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .cz-imp-val{display:block!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:700!important;line-height:1.62!important;color:var(--ink)!important}
body .cz-imp-desc{margin:auto 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--muted)!important}

/* —— 2.1 / 2.2 拆字法卡（cz-method，内嵌 verdict-card 原卡） —— */
body .cz-method{display:flex!important;flex-direction:column!important}
body .cz-method .cz-cap{margin:0!important}
body .cz-method .verdict-card{margin:0!important;border:0!important;background:var(--paper)!important;
 box-shadow:none!important;overflow:visible!important}
body .cz-method .verdict-card .vc-head{padding:1.8mm 4mm 0!important;border:0!important;background:transparent!important}
body .cz-method .verdict-card .vc-head > span{font-size:6pt!important;letter-spacing:.14em!important;color:var(--faint)!important}
body .cz-method .verdict-card .vc-body{padding:0!important;background:transparent!important}
body .cz-method .verdict-card .vc-body > p.source-p.point{padding:2.2mm 4mm!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important}
body .cz-method .verdict-card .vc-body > p.source-p.point:last-child{border-bottom:0!important}
body .cz-method .verdict-card .vc-body > p.source-p.point b{color:var(--ink)!important}

/* —— 6 六维字象卡（cz-dim） —— */
body .cz-dim{display:flex!important;flex-direction:column!important}
body .cz-dim > header.cz-cap{justify-content:flex-start!important;gap:2.4mm!important;
 padding:2.4mm 4mm 1.7mm!important;background:var(--card-wash)!important}
body .cz-dim > header.cz-cap .cz-dim-no{font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;
 line-height:1.4!important;text-align:left!important}
body .cz-dim > header.cz-cap b{font-family:var(--serif)!important;font-size:13pt!important;
 letter-spacing:.04em!important;color:var(--ink)!important}
body .cz-dim > header.cz-cap > span:not(.cz-dim-no){font-family:var(--sans)!important;font-size:7pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;text-align:left!important}
body .cz-dim-concl{padding:2.8mm 4mm 2.6mm!important;font-family:var(--serif)!important;
 font-size:10pt!important;font-weight:600!important;line-height:1.76!important;color:var(--ink)!important}
body .cz-dim-concl b{color:var(--ink)!important}
body .cz-dim-mid{display:grid!important;grid-template-columns:minmax(0,.86fr) minmax(0,1.14fr)!important;
 gap:1px!important;padding:0!important;border:0!important;background:var(--line)!important}
body .cz-dim-mid > div{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.4mm 4mm 2.6mm!important;background:var(--paper)!important}
body .cz-dim-mid > div:first-child{background:var(--card-wash)!important}
body .cz-dim-mid i,body .cz-dim-src i,body .cz-dim-neg i{font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--faint)!important}
body .cz-dim-mid i{display:block!important;margin-bottom:1mm!important}
body .cz-dim-term{margin:0!important;font-family:var(--serif)!important;font-size:7.9pt!important;
 font-weight:600!important;line-height:1.74!important;color:var(--ink2)!important}
body .cz-dim-you{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink)!important}
body .cz-dim-you b{color:var(--fox-deep)!important}
body .cz-dim-src{padding:2.2mm 4mm!important;border-top:0!important;background:var(--paper)!important;
 font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;
 line-height:1.66!important;color:var(--muted)!important}
body .cz-dim-src i{margin-right:1.4mm!important}
body .cz-dim-src b{color:var(--ink2)!important}
body .cz-dim-neg{margin:0!important;padding:2.1mm 4mm 2.3mm!important;border:0!important;
 border-top:.5pt solid var(--line)!important;background:var(--cin-wash)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--ink2)!important}
body .cz-dim-neg i{color:var(--cinnabar)!important;margin-right:1.4mm!important}

/* —— 5.2 七级评级（cz-grade） —— */
body .cz-grade{display:flex!important;flex-direction:column!important}
body .cz-grade .cz-cap{margin:0!important}
body .cz-grade header:not(.cz-cap){display:flex!important;align-items:baseline!important;gap:3mm!important;
 margin:0!important;padding:3.2mm 4mm 1.4mm!important;border:0!important;background:var(--paper)!important}
body .cz-grade header:not(.cz-cap) b{font-family:var(--serif)!important;font-size:18pt!important;
 font-weight:700!important;color:var(--ink)!important}
body .cz-grade header:not(.cz-cap) em{margin-left:auto!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;white-space:nowrap!important}
body .cz-grade-track{height:1.8mm!important;margin:0 4mm 1.4mm!important;background:var(--line)!important}
body .cz-grade-track i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body .cz-grade p{margin:0!important;padding:0 4mm 3mm!important;font-family:var(--serif)!important;
 font-size:8pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body .cz-grade p b{color:var(--ink)!important}

/* —— 5.2 评级上界（cz-tiers）与疏解（cz-basis） —— */
body .cz-tiers,body .cz-basis,body .cz-rebut{display:flex!important;flex-direction:column!important}
body .cz-tiers .cz-cap,body .cz-basis .cz-cap,body .cz-rebut .cz-cap{margin:0!important}
body .cz-tier,body .cz-bs,body .cz-rb{display:grid!important;grid-template-columns:11mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:start!important;padding:2.6mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .cz-tier:last-child,body .cz-bs:last-child,body .cz-rb:last-child{border-bottom:0!important}
body .cz-tier.xiong{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .cz-tier.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .cz-tier.no{box-shadow:inset 2pt 0 0 var(--line2)!important}
body .cz-bs{box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .cz-rb{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .cz-tier-no,body .cz-bs-no,body .cz-rb-no{font-family:var(--num)!important;font-size:8pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important;padding-top:.6mm!important}
body .cz-rb-no{color:var(--cinnabar)!important}
body .cz-tier-b,body .cz-bs-b,body .cz-rb-b{min-width:0!important}
body .cz-tier-b em.cz-tag,body .cz-rb-b em.cz-tag{display:inline-block!important;margin:0 1.6mm 0 0!important;
 padding:.1mm 1.3mm!important;border:.5pt solid var(--cinnabar)!important;background:none!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--cinnabar)!important;line-height:1.6!important;vertical-align:.14em!important}
body .cz-rb-b em.cz-tag{border-color:var(--line2)!important;color:var(--muted)!important}
body .cz-tier-b b,body .cz-rb-b b{font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:700!important;line-height:1.6!important;color:var(--ink)!important}
body .cz-tier-b p,body .cz-rb-v{margin:.9mm 0 0!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}
body .cz-tier-b p b,body .cz-rb-v b{font-family:inherit!important;font-size:inherit!important;color:var(--ink)!important}
body .cz-bs-k{display:block!important;margin-bottom:.6mm!important;font-family:var(--serif)!important;
 font-size:10pt!important;font-weight:700!important;line-height:1.55!important;color:var(--ink)!important}
body .cz-bs-v{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .cz-bs-v b{color:var(--ink)!important}

/* —— 4 套到本字 · 逐项注疏（cz-notes） —— */
body .cz-notes{display:flex!important;flex-direction:column!important}
body .cz-notes .cz-cap{margin:0!important}
body .cz-nt{display:grid!important;grid-template-columns:28mm minmax(0,1fr)!important;
 gap:0 4mm!important;align-items:start!important;padding:2.5mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .cz-nt:last-child{border-bottom:0!important}
body .cz-nt-k{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--fox-deep)!important;line-height:1.62!important}
body .cz-nt-v{min-width:0!important;font-family:var(--serif)!important;font-size:8.5pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .cz-nt-v b{color:var(--ink)!important}
body .cz-nt-lead{margin:0!important;padding:2.6mm 4mm!important;border-bottom:.5pt solid var(--line)!important;
 background:var(--card-wash)!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink)!important}
body .cz-nt-lead b{color:var(--fox-deep)!important}

/* —— 7 分歧并列（cz-sects / cz-split / cz-ges） —— */
body .cz-sects,body .cz-split,body .cz-ges{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .cz-sects .cz-cap,body .cz-split .cz-cap,body .cz-ges .cz-cap{grid-column:1/-1!important;margin:0!important}
body .cz-sec,body .cz-sp,body .cz-ge{display:flex!important;flex-direction:column!important;min-width:0!important;
 margin:0!important;padding:3mm 3.6mm 2.8mm!important;border:0!important;background:var(--paper)!important}
body .cz-sec{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .cz-sec header{padding:0 0 1.2mm!important;border:0!important}
body .cz-sec header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;color:var(--ink)!important}
body .cz-sec-verdict{padding:1.8mm 0 .8mm!important;font-family:var(--serif)!important;font-size:30pt!important;
 font-weight:700!important;line-height:1.12!important;color:var(--fox-deep)!important}
body .cz-sec-verdict b{font-size:inherit!important}
body .cz-sec-why{padding:1.6mm 0 1.2mm!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important;overflow-wrap:anywhere!important;word-break:break-word!important}
body .cz-sec-why i,body .cz-sec-res i{display:block!important;margin-bottom:.3mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .cz-sec-res{margin:auto 0 0!important;padding-top:1.4mm!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;
 line-height:1.66!important;color:var(--jade-deep)!important}
body .cz-sp{box-shadow:inset 0 1.6pt 0 var(--ink)!important}
body .cz-sp header{padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .cz-sp header b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .cz-sp-key{padding:1.9mm 0 1.2mm!important;font-family:var(--serif)!important;font-size:13pt!important;
 font-weight:700!important;line-height:1.45!important;color:var(--fox-deep)!important}
body .cz-sp-dir{padding:1.4mm 0 1.2mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--ink)!important}
body .cz-sp-dir i,body .cz-sp-why i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.9pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-right:1.4mm!important}
body .cz-sp-why{margin:auto 0 0!important;padding-top:1.4mm!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.66!important;color:var(--muted)!important}
body .cz-ge{box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .cz-ge.ji{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .cz-ge.take{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important;background:var(--card-wash)!important}
body .cz-ge.mid{box-shadow:inset 0 1.6pt 0 var(--ochre)!important}
body .cz-ge header{padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .cz-ge header b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .cz-ge-verdict{padding:1.9mm 0 1.2mm!important;font-family:var(--serif)!important;font-size:17pt!important;
 font-weight:700!important;line-height:1.3!important;color:var(--ink)!important}
body .cz-ge-verdict b{font-size:inherit!important}
body .cz-ge.ji .cz-ge-verdict{color:var(--jade-deep)!important}
body .cz-ge.take .cz-ge-verdict{color:var(--fox-deep)!important}
body .cz-ge-why{margin:auto 0 0!important;padding-top:1.4mm!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--ink2)!important}
body .cz-ge-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-right:1.4mm!important}

/* —— 8.1 应期（cz-when） —— */
body .cz-when{display:flex!important;flex-direction:column!important}
body .cz-when .cz-cap{margin:0!important}
body .cz-when p.source-p{margin:0!important;padding:2.7mm 4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important}
body .cz-when p.source-p:last-child{border-bottom:0!important;background:var(--card-wash)!important;color:var(--ink)!important}
body .cz-when p.source-p b{color:var(--ink)!important}
body .cz-when p.source-p.point{padding:2.5mm 4mm!important;border-bottom:0!important}

/* —— 5.1 / 5.3 / 8.3 / 9.3 定性与白话卡（cz-thesis） —— */
body .cz-thesis{display:flex!important;flex-direction:column!important;border-left:1.6pt solid var(--fox-deep)!important}
body .cz-thesis .cz-cap{margin:0!important}
body .cz-thesis p.source-p{margin:0!important;padding:3.2mm 4mm 3.4mm!important;border:0!important;
 background:var(--paper)!important;font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:600!important;line-height:1.88!important;color:var(--ink)!important}
body .cz-thesis p.source-p b{color:var(--fox-deep)!important}
body .cz-thesis p.source-p.point{padding:3mm 4mm 3.2mm!important;border-bottom:0!important}

/* —— 8.2 前后事三段（cz-stages） —— */
body .cz-stages{display:flex!important;flex-direction:column!important}
body .cz-stages .cz-cap{margin:0!important}
body .cz-stg-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .cz-stg{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.4mm 2.8mm!important;background:var(--paper)!important}
body .cz-stg.current{background:var(--card-wash)!important;box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .cz-stg header{display:flex!important;align-items:baseline!important;gap:1.8mm!important;
 padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .cz-stg-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;color:var(--faint)!important}
body .cz-stg header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ink)!important}
body .cz-stg.current header b{color:var(--fox-deep)!important}
body .cz-stg-look{padding:1.9mm 0 1.2mm!important;font-family:var(--serif)!important;
 font-size:8.2pt!important;font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .cz-stg-look em{font-style:normal!important}
body .cz-stg-body{margin:auto 0 0!important;padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink)!important}
body .cz-stg-src{display:block!important;margin-top:1.2mm!important;font-family:var(--sans)!important;
 font-size:6.6pt!important;font-weight:700!important;line-height:1.6!important;color:var(--faint)!important}

/* —— 9.4 今日可行的一小步：改用公用 .step-line（节点保留 cz-step 根类，样式走 .step-line） —— */
body .verdict-card.cz-limits{display:block!important}

/* —— 窄屏只重排、不隐藏 —— */

/* 2026-12-17 空白区收口：卷目奇数项末项跨整行 */
body .art-toc-list > .art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}

@media (max-width:760px){
 body .cz-pan .zi-wrap{grid-template-columns:1fr!important;gap:3.2mm 0!important}
 body .cz-sum{grid-template-columns:1fr!important}
 body .cz-sum .cz-char{margin:3mm 4mm 0!important}
 body .cz-sum .cz-facts{margin:2.6mm 4mm 3.2mm!important}
 body .cz-sum .cz-fact{flex:1 1 100%!important;min-width:100%!important}
 body .cz-dim-mid{grid-template-columns:1fr!important}
 body .cz-imp-card{flex:1 1 calc(50% - .5px)!important;min-width:calc(50% - .5px)!important}
 body .cz-stg-grid,body .cz-sects,body .cz-split,body .cz-ges{grid-template-columns:1fr!important}
 body .cz-nt,body .cz-bs,body .cz-tier,body .cz-rb{grid-template-columns:1fr!important;gap:1mm 0!important}
 body .cz-cap{flex-wrap:wrap!important}
 body .cz-cap span{text-align:left!important}
}
"""


def _cap_node(title, sub):
    return soup_of(f'<div class="cz-cap"><b>{esc(title)}</b><span>{esc(sub)}</span></div>')


def _insert_cap(el, title, sub):
    if el is None:
        return
    for c in el.find_all(recursive=False):
        if "cz-cap" in (c.get("class") or []):
            return
    node = _cap_node(title, sub)
    if node is not None:
        el.insert(0, node)


def _plate(h):
    t = h.select_one(".h3-plate")
    return txt(t) if t is not None else txt(h)


def _elements_after(h):
    out = []
    for s in h.find_next_siblings():
        if s.name in ("h2", "h3"):
            break
        if getattr(s, "name", None):
            out.append(s)
    return out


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
    if "cz-pan" not in cls:
        fig["class"] = cls + ["cz-pan"]
    capel = fig.find("figcaption", class_="pan-cap")
    if capel is not None and "cz-cap" not in (capel.get("class") or []):
        capel.clear()
        capel["class"] = ["pan-cap", "cz-cap"]
        for piece in frag(
                '<b>字卡（测字·无盘）</b>'
                '<span>测字无盘类 —— 字 / 笔 / 拆 / 义 / 格 五栏 · '
                '上段输入事实 · 中段拆形取义 · 下段取格</span>'):
            capel.append(piece)
    wrap = fig.select_one(".zi-wrap")
    if wrap is not None:
        wc = list(wrap.get("class") or [])
        if "cz-pan-body" not in wc:
            wrap["class"] = wc + ["cz-pan-body"]
    lines = fig.select_one(".zi-lines")
    if lines is None:
        return
    for row in list(lines.select(".zi-row")):
        i_el = row.find("i")
        sp = row.find("span")
        k = txt(i_el)
        vh = inner(sp) if sp is not None else ""
        if not k and sp is not None:
            raw = txt(sp)
            for sep in ("：", ":"):
                if sep in raw:
                    kk, vv = raw.split(sep, 1)
                    if len(kk.strip()) <= 6:
                        k, vh = kk.strip(), esc(vv.strip())
                    break
        new = soup_of(
            f'<div class="cz-pan-row"><span class="cz-pan-k">{esc(k)}</span>'
            f'<div class="cz-pan-v">{vh}</div></div>')
        if new is not None:
            row.replace_with(new)


def _legend(soup):
    for vc in soup.select("article.verdict-card"):
        labels = [txt(p.select_one(".p-label"))
                  for p in vc.select(".vc-body p.source-p.point")]
        if not (labels and labels[0].startswith("读法")):
            continue
        cls = list(vc.get("class") or [])
        if "cz-legend" not in cls:
            vc["class"] = cls + ["cz-legend"]
        head = vc.select_one(".vc-head")
        if head is not None and "cz-cap" not in (head.get("class") or []):
            head["class"] = list(head.get("class") or []) + ["cz-cap"]
            b = soup_of('<b>盘图读法 · 三行</b>')
            if b is not None:
                head.insert(0, b)
        for p in vc.select(".vc-body p.source-p.point"):
            c = list(p.get("class") or [])
            if "cz-lg" not in c:
                p["class"] = c + ["cz-lg"]
        break


def _sum(soup):
    for el in soup.select(".cz-sum"):
        _insert_cap(el, "测字总览 · 字卡与事实",
                    "所测之字 / 书写特征 / 笔画数 / 部首偏旁 / 五行属性 / 所属测字法")


def _impact(soup):
    mapping = {
        "zw-impact": "cz-impact",
        "zwi-spectrum": "cz-imp-spec",
        "zwi-spec-top": "cz-imp-top",
        "zwi-bar": "cz-imp-bar",
        "zwi-legend": "cz-imp-legend",
        "zwi-group": "cz-imp-group",
        "zwi-group-h": "cz-imp-gh",
        "zwi-grid": "cz-imp-grid",
        "zwi-card": "cz-imp-card",
        "zwi-no": "cz-imp-no",
        "zwi-tag": "cz-imp-tag",
        "zwi-val": "cz-imp-val",
        "zwi-desc": "cz-imp-desc",
    }
    for imp in list(soup.select(".zw-impact")):
        in_more = imp.find_parent("details", class_="imp-more") is not None
        imp["class"] = [mapping.get(c, c) for c in (imp.get("class") or [])]
        _rename_classes(imp, mapping)
        if in_more:
            _insert_cap(imp, "影响总表 · 余项细节",
                        "取象级 / 刻度级 —— 应期刻度、取象补充与自检记录")
        else:
            _insert_cap(imp, "盘面影响总表 · 决定力分层",
                        "决定 / 修正 / 取象 / 刻度 —— 改一字即全盘重算")


def _method(soup):
    for h3 in list(soup.select("h3.source-sub")):
        plate = _plate(h3)
        if not (plate.startswith("2.1") or plate.startswith("2.2")):
            continue
        for p in _elements_after(h3):
            if p.name != "p" or "source-p" not in (p.get("class") or []):
                continue
            art = p.find_next_sibling()
            if art is None or art.name != "article" or "verdict-card" not in (art.get("class") or []):
                continue
            raw = txt(p).strip()
            title, sub = raw, ""
            if "（" in raw and raw.endswith("）"):
                i = raw.index("（")
                title, sub = raw[:i].strip(), raw[i + 1:].rstrip("）").strip()
            sec = soup_of(
                '<section class="cz-method"><header class="cz-cap cz-method-h">'
                f'<b>{esc(title)}</b>'
                + (f'<span>{esc(sub)}</span>' if sub else "")
                + '</header></section>')
            if sec is None:
                continue
            p.replace_with(sec)
            sec.append(art)


def _dims(soup):
    for art in soup.select("article.cz-dim"):
        head = art.find("header", recursive=False)
        if head is None:
            continue
        hc = list(head.get("class") or [])
        if "cz-cap" not in hc:
            head["class"] = hc + ["cz-cap"]


def _grade(soup):
    for g in soup.select(".cz-grade"):
        grade = txt(g.select_one("header b")) or "本档"
        _insert_cap(g, "七级评级 · 档位标尺",
                    f"七档：上上 / 上吉 / 中上 / 中平 / 中下 / 下平 / 下下 —— 本盘落「{grade}」")


def _ledger_items(led):
    items = []
    for li in led.select(".art-li"):
        li_cls = li.get("class") or []
        tone = "ji" if "ji" in li_cls else ("xiong" if "xiong" in li_cls else "")
        no_el = li.select_one(".art-li-no")
        no = txt(no_el) or f"{len(items) + 1:02d}"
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


def _ledgers(soup):
    for led in list(soup.select(".art-ledger")):
        classes = led.get("class") or []
        items = _ledger_items(led)
        if not items:
            continue
        n = len(items)
        if "art-ledger--tiers" in classes:
            rows = []
            for tone, no, tag, title, body in items:
                rows.append(
                    f'<div class="cz-tier {tone}"><span class="cz-tier-no">{esc(no)}</span>'
                    f'<div class="cz-tier-b">'
                    + (f'<em class="cz-tag">{esc(tag)}</em>' if tag else "")
                    + (f'<b>{esc(title)}</b>' if title else "")
                    + f'<p>{body}</p></div></div>')
            sub = " · ".join(t.replace("差在", "") for _tn, _no, _tg, t, _b in items if t)
            new = soup_of(
                '<div class="cz-tiers"><div class="cz-cap"><b>评级上界 · 为什么是中平不是中上</b>'
                f'<span>上界 {n} 条 —— {esc(sub)}</span></div>'
                + "".join(rows) + '</div>')
            if new is not None:
                led.replace_with(new)
            continue
        prev_h = led.find_previous(["h2", "h3"])
        ht = txt(prev_h) if prev_h is not None else ""
        if "art-ledger--conditions" in classes:
            rows = []
            for tone, no, tag, title, body in items:
                rows.append(
                    f'<div class="cz-rb"><span class="cz-rb-no">{esc(no)}</span>'
                    f'<div class="cz-rb-b">'
                    + (f'<em class="cz-tag">{esc(tag)}</em>' if tag else "")
                    + (f'<b>{esc(title)}</b>' if title else "")
                    + f'<p class="cz-rb-v">{body}</p></div></div>')
            if "10.4" in ht or "已知风险" in ht:
                new = soup_of(
                    '<div class="cz-risk"><div class="cz-cap"><b>已知风险 · 断语的限度</b>'
                    f'<span>两条说明 —— 示例非真实求测 · 无盘纯文本</span></div>'
                    + "".join(rows) + '</div>')
            else:
                new = soup_of(
                    '<div class="cz-rebut"><div class="cz-cap"><b>什么时候算我错 · 可证伪条件</b>'
                    f'<span>反例 {n} 条 —— 出现下列情形，上面这条断语须改判</span></div>'
                    + "".join(rows) + '</div>')
            if new is not None:
                led.replace_with(new)
            continue
        # 普通疏解条目
        rows = []
        for tone, no, tag, title, body in items:
            rows.append(
                f'<div class="cz-bs {tone}"><span class="cz-bs-no">{esc(no)}</span>'
                f'<div class="cz-bs-b">'
                + (f'<b class="cz-bs-k">{esc(title)}</b>' if title else "")
                + f'<p class="cz-bs-v">{body}</p></div></div>')
        grp = led.find_previous(class_="grp-label")
        gt = txt(grp) if grp is not None else ""
        if "为什么" in gt:
            title, sub = f"{gt} · 兜底三项", "金枝玉叶兜住底 —— 不至断成中下或下下"
        else:
            title, sub = "套到本字 · 逐条疏解", f"原文落到「卜」字 —— {n} 条对照"
        new = soup_of(
            f'<div class="cz-basis"><div class="cz-cap"><b>{esc(title)}</b>'
            f'<span>{esc(sub)}</span></div>' + "".join(rows) + '</div>')
        if new is not None:
            led.replace_with(new)


def _notes(soup):
    for dl in list(soup.select("div.def-list")):
        if "bound" in (dl.get("class") or []):
            continue
        rows = []
        keys = []
        for r in dl.select(".def-row"):
            k_el = r.select_one(".def-k")
            v_el = r.select_one(".def-v")
            k = txt(k_el)
            vh = inner(v_el) if v_el is not None else ""
            if not (k or vh):
                continue
            dot = k_el is not None and "dot" in (k_el.get("class") or [])
            if dot or k in ("·", "•"):
                rows.append(f'<p class="cz-nt-lead">{vh}</p>')
            else:
                keys.append(k)
                rows.append(
                    f'<div class="cz-nt"><span class="cz-nt-k">{esc(k)}</span>'
                    f'<div class="cz-nt-v">{vh}</div></div>')
        if not rows:
            continue
        sub = " · ".join(keys) if keys else "逐项注疏"
        new = soup_of(
            '<div class="cz-notes"><div class="cz-cap"><b>套到本字 · 逐项注疏</b>'
            f'<span>{esc(sub)}</span></div>' + "".join(rows) + '</div>')
        if new is not None:
            dl.replace_with(new)


def _bound(soup):
    for dl in list(soup.select("div.def-list.bound")):
        rows = []
        for r in dl.select(".def-row"):
            k = txt(r.select_one(".def-k"))
            v_el = r.select_one(".def-v")
            vh = inner(v_el) if v_el is not None else ""
            if not (k or vh):
                continue
            rows.append(
                f'<div class="cz-bd"><span class="cz-bd-k">{esc(k)}</span>'
                f'<div class="cz-bd-v">{vh}</div></div>')
        if not rows:
            continue
        new = soup_of(
            '<div class="cz-bound"><div class="cz-cap"><b>已知分歧 · 不掩饰</b>'
            f'<span>{len(rows)} 条并列不归一 —— 边界明示，不强行择一</span></div>'
            + "".join(rows) + '</div>')
        if new is not None:
            dl.replace_with(new)


def _sects(soup):
    _insert_cap(soup.select_one(".cz-sects"),
                "分歧一 · 五行归属 水派与金派",
                "两派并列，不强行归一 —— 依据 / 结论 / 吉凶倾向")
    _insert_cap(soup.select_one(".cz-split"),
                "分歧二 · 拆法 添笔优先与象形优先",
                "以添笔为主、象形为辅 —— 拆出之义 / 取义方向 / 依据")
    _insert_cap(soup.select_one(".cz-ges"),
                "分歧三 · 吉凶格 吉格与待定",
                "取待定 —— 五行未定 + 六神未判，前提不足")


def _lab_content(el):
    """提取「<i>标签</i>正文」的标签与正文（保留正文内层 HTML）。"""
    if el is None:
        return "", ""
    i_el = el.find("i")
    lab = txt(i_el)
    if i_el is not None:
        i_el.extract()
    return lab, inner(el).strip()


def _advice(soup):
    """9.1 趋吉 / 9.2 避凶：两块 cz-advice 图版 → 金标双翼行动盘（根类保留 cz-advice）。"""
    for block in list(soup.select("div.cz-advice")):
        prev = block.find_previous(["h2", "h3"])
        kind = "bi" if "避凶" in txt(prev) else "ji"
        items = []
        for art in block.select("article.cz-adv"):
            head = art.find("header")
            title = esc(txt(head))
            main = art.select_one(".cz-adv-main")
            mlab, mhtml = _lab_content(main)
            why = art.select_one(".cz-adv-why")
            wlab, whtml = _lab_content(why)
            body = f'<b>{esc(mlab)}</b>：{mhtml}' if mlab else mhtml
            note = f'<b>{esc(wlab)}</b> · {whtml}' if whtml else ""
            if title or mhtml:
                items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        if kind == "ji":
            html = board_html("cz-advice", "ji", "趋吉", "具体 / 为什么 —— 三条可乘之机", items)
        else:
            html = board_html("cz-advice", "bi", "避凶", "风险 / 规避 / 依据 —— 三条要避", items)
        if html:
            block.replace_with(soup_of(html))


def _when(soup):
    for h3 in list(soup.select("h3.source-sub")):
        if not _plate(h3).startswith("8.1"):
            continue
        ps = [s for s in _elements_after(h3)
              if s.name == "p" and "source-p" in (s.get("class") or [])]
        if not ps:
            continue
        wrap = soup_of(
            '<div class="cz-when"><div class="cz-cap"><b>应期 · 字中取期</b>'
            '<span>数字 / 方位 / 干支 / 时令字 —— 字中无信号，应期不硬定</span></div></div>')
        if wrap is None:
            continue
        ps[0].insert_before(wrap)
        for p in ps:
            wrap.append(p)


_THESIS = {
    "5.1": ("一句话定性", "底色 · 结构 · 意味 —— 一句话说透"),
    "5.3": ("白话版 · 落到你身上", "说人话 —— 不硬判吉凶"),
    "8.3": ("白话版 · 什么时候能成", "应期难定 —— 没信号就说没信号"),
}


def _thesis(soup):
    for h3 in list(soup.select("h3.source-sub")):
        plate = _plate(h3)
        key = None
        for k in _THESIS:
            if plate.startswith(k):
                key = k
                break
        if key is None:
            continue
        p = None
        for s in _elements_after(h3):
            if s.name == "p" and "source-p" in (s.get("class") or []):
                p = s
                break
            if s.get("class"):
                continue
            break
        if p is None:
            continue
        title, sub = _THESIS[key]
        wrap = soup_of(
            f'<div class="cz-thesis">{_cap_node(title, sub)!s}</div>')
        if wrap is None:
            continue
        p.insert_before(wrap)
        wrap.append(p)


def _summary(soup):
    """9.3 白话总结：原 cz-thesis 单段 → 金标 section.bh-summary（全文按句拆分，不改字）。"""
    h2 = None
    for cand in soup.select("h2"):
        if "趋吉避凶" in txt(cand):
            h2 = cand
            break
    if h2 is None:
        return
    h3 = None
    n = h2.find_next_sibling()
    while n is not None and n.name != "h2":
        if n.name == "h3" and _plate(n).startswith("9.3"):
            h3 = n
        n = n.find_next_sibling()
    if h3 is None:
        return
    th = h3.find_next_sibling()
    while th is not None and getattr(th, "name", None) and th.name not in ("h2", "h3"):
        cls = th.get("class") or []
        if "cz-thesis" in cls or (th.name == "p" and "source-p" in cls):
            break
        th = th.find_next_sibling()
    if th is None or th.name in ("h2", "h3"):
        return
    p = th if th.name == "p" else th.select_one("p.source-p")
    if p is None:
        return
    raw = inner(p)
    pieces = [x.strip() for x in re.split(r"(?<=[。！？])", raw) if x.strip()]
    fixed = []
    for x in pieces:
        m = re.match(r"^((?:</[a-zA-Z]\w*>\s*)+)", x)
        if m and fixed:
            fixed[-1] = fixed[-1] + m.group(1).strip()
            x = x[m.end():].strip()
        if x:
            fixed.append(x)
    pieces = fixed
    if not pieces:
        return
    lead = pieces[0]
    rest = pieces[1:]
    items = ["".join(rest[i:i + 2]) for i in range(0, len(rest), 2)]
    sec = soup_of(summary_html(
        "9.3", lead, items[:3],
        sub="给你自己看的一段 · 一句说穿 —— 底子不差，总差最后一步"))
    if sec is not None:
        th.replace_with(sec)


def _stages(soup):
    for st in list(soup.select(".at-stages")):
        cards = []
        for i, a in enumerate(st.select("article.ats"), 1):
            k = txt(a.select_one(".ats-k"))
            look_el = a.select_one(".ats-b")
            look = inner(look_el) if look_el is not None else ""
            p_el = a.select_one("p")
            sub = ""
            if p_el is not None:
                se = p_el.select_one(".ats-sub")
                if se is not None:
                    sub = txt(se)
                    se.decompose()
            body = inner(p_el) if p_el is not None else ""
            cur = "现在" in k
            cards.append(
                f'<article class="cz-stg{" current" if cur else ""}">'
                f'<header><span class="cz-stg-no">{i:02d}</span><b>{esc(k)}</b></header>'
                f'<div class="cz-stg-look">{look}</div>'
                f'<p class="cz-stg-body">{body}'
                + (f'<span class="cz-stg-src">{esc(sub)}</span>' if sub else "")
                + '</p></article>')
        if not cards:
            continue
        new = soup_of(
            '<div class="cz-stages"><div class="cz-cap"><b>前后事 · 三段式</b>'
            '<span>已发生 → 现在 → 将发生 —— 看什么 / 判什么 / 依据</span></div>'
            f'<div class="cz-stg-grid">{"".join(cards)}</div></div>')
        if new is not None:
            st.replace_with(new)


def _step(soup):
    """9.4 今日可行的一小步：保留 div.step-line 原文，叠 cz-step 根类以命蓝图。"""
    for sl in list(soup.select("div.step-line")):
        cls = list(sl.get("class") or [])
        if "cz-step" not in cls:
            sl["class"] = cls + ["cz-step"]


def _limits(soup):
    for el in soup.select(".cz-limits"):
        _insert_cap(el, "判断停在哪 · 能确定与不能确定",
                    "四条对照 —— 边界之内说满，边界之外不碰")


def _risk(soup):
    """风险边界：10.1–10.4 四个 H3 收拢为独立 H2 下的金标 verdict-card（根类 cz-risk / cz-bound / cz-limits）。"""
    h2 = None
    for cand in soup.select("h2"):
        if "风险边界" in txt(cand):
            h2 = cand
            break
    if h2 is None:
        return
    sibs = []
    n = h2.find_next_sibling()
    while n is not None and n.name != "h2":
        sibs.append(n)
        n = n.find_next_sibling()
    entries, disc = [], ""
    cur = ""
    for node in sibs:
        cls = node.get("class") or []
        if node.name == "h3":
            cur = _plate(node)
            continue
        if node.name == "blockquote" and "art-note-line" in cls:
            disc = inner(node)
            continue
        if "cz-limits" in cls:
            entries.append({"label": "判断停在哪", "key": "default", "text": ""})
            for lim in node.select(".cz-lim"):
                a = lim.select_one(".cz-lim-a")
                b = lim.select_one(".cz-lim-b")
                entries.append({"text":
                                f'<b>能确定的</b>：{inner(a)}　｜　'
                                f'<b>不能确定的</b>：{inner(b)}'})
            continue
        if "cz-bound" in cls:
            parts = []
            for bd in node.select(".cz-bd"):
                k = txt(bd.select_one(".cz-bd-k"))
                v = inner(bd.select_one(".cz-bd-v"))
                parts.append(f'<b>{esc(k)}</b>：{v}')
            entries.append({"label": "已知分歧", "key": "counter",
                            "text": "；".join(parts) + "。"})
            continue
        if "cz-risk" in cls:
            parts = []
            for rb in node.select(".cz-rb"):
                tag = txt(rb.select_one(".cz-tag"))
                b_el = rb.select_one(".cz-rb-b b")
                v_el = rb.select_one(".cz-rb-v")
                head = f'<b>{esc(tag)}</b>：' if tag else ""
                if b_el is not None:
                    head += f'<b>{esc(txt(b_el))}</b>——'
                parts.append(head + (inner(v_el) if v_el is not None else ""))
            entries.append({"label": "一处已知风险", "key": "counter",
                            "text": "<br>".join(parts)})
            continue
        if node.name == "p" and "source-p" in cls:
            body = inner(node)
            if not body:
                continue
            if "10.1" in cur or "边界" in cur:
                entries.append({"label": "本盘边界", "key": "landing", "text": body})
            else:
                entries.append({"text": body})
    if not entries:
        return
    nodes = frag(risk_html(entries, root_cls="cz-risk cz-bound cz-limits",
                           disclaimer=disc))
    ref = h2
    for node in nodes:
        ref.insert_after(node)
        ref = node
    for node in sibs:
        node.decompose()


def _unwrap_tb(soup):
    for tb in list(soup.select("div.tb")):
        kids = [k for k in tb.children if getattr(k, "name", None)]
        if not kids:
            tb.decompose()
            continue

        def _ok(k):
            cls = [str(c) for c in (k.get("class") or [])]
            if "tbl-cap" in cls:
                return True
            return any(c.startswith(("cz-", "at-", "art-")) for c in cls)

        if all(_ok(k) for k in kids):
            for k in list(kids):
                if "tbl-cap" in (k.get("class") or []):
                    k.decompose()
                    continue
                tb.insert_before(k)
            tb.decompose()


def polish(soup):
    """测字 v2：专属图鉴统一题头与重排，接管 def-list / art-ledger / at-stages / zw-impact / tb 旧壳。"""
    _pan(soup)
    _legend(soup)
    _sum(soup)
    _impact(soup)
    _method(soup)
    _dims(soup)
    _grade(soup)
    _ledgers(soup)
    _notes(soup)
    _bound(soup)
    _sects(soup)
    _advice(soup)
    _when(soup)
    _thesis(soup)
    _summary(soup)
    _stages(soup)
    _step(soup)
    _unwrap_tb(soup)
    _limits(soup)
    _risk(soup)


# ===== v3 典藏重设计（2026-12-20）：纸本米字格测字帖 + 墨印题头 =====
_CZ_V3_SEAL = {
    "cz-legend": "读", "cz-sum": "总", "cz-impact": "表", "cz-method": "法",
    "cz-dim": "维", "cz-grade": "阶", "cz-tiers": "档", "cz-basis": "据",
    "cz-notes": "注", "cz-rebut": "难", "cz-risk": "险", "cz-sects": "派",
    "cz-split": "歧", "cz-ges": "格", "cz-when": "期", "cz-thesis": "断",
    "cz-stages": "段", "cz-advice": "趋", "cz-limits": "界", "cz-step": "步",
    "cz-bound": "界", "cz-gloss": "词",
}


def _cz_v3_caps(soup):
    for el in list(soup.select(".cz-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _CZ_V3_SEAL:
                    seal = _CZ_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "字"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _cz_v3_pan(soup):
    """1.1 字卡盘图 → 纸本米字格测字帖：左米字格大字 + 右五栏账册。"""
    fig = soup.select_one("figure.pan-card.cz-pan")
    if fig is None or fig.get("data-czv3") == "1":
        return
    ge = fig.select_one(".zi-ge b")
    char = txt(ge)
    if not char:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "字卡"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    rows = []
    for r in fig.select(".cz-pan-row, .zi-row"):
        k_el = r.select_one(".cz-pan-k") or r.find("i")
        k = txt(k_el)
        v_el = r.select_one(".cz-pan-v")
        if v_el is None:
            sp = r.find("span")
            v_el = sp if (sp is not None and sp is not k_el) else None
        v = txt(v_el) if v_el is not None else ""
        if k:
            rows.append((k.rstrip("：:"), v))
    if not rows:
        return
    key_cls = {"问事": "ask", "笔": "bi", "拆": "chai", "义": "yi", "格": "ge"}
    row_html = []
    for k, v in rows:
        kc = key_cls.get(k, "other")
        tone = ""
        if re.search(r"待定|争议|分歧", v):
            tone = " tone-ochre"
        elif re.search(r"吉格|上吉|吉", v):
            tone = " tone-jade"
        elif re.search(r"凶格|凶", v):
            tone = " tone-cin"
        seal_ch = k[:1]
        row_html.append(
            f'<div class="czv-row czv-row--{kc}{tone}">'
            f'<i class="czv-k"><em class="xv-seal{" xv-seal--fox" if kc == "ask" else " xv-seal--line"}">'
            f'{esc(seal_ch)}</em><b>{esc(k)}</b></i>'
            f'<div class="czv-v">{esc(v)}</div></div>')

    new = soup_of(
        '<figure class="pan-card pn-zi cz-pan czv-pan" data-czv3="1">'
        f'<figcaption class="pan-cap cz-cap xv-cap"><b>{xv_seal("盘", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        '<div class="czv-body">'
        '<div class="czv-char"><div class="czv-mige">'
        '<i class="czv-diag czv-diag--a" aria-hidden="true"></i>'
        '<i class="czv-diag czv-diag--b" aria-hidden="true"></i>'
        f'<b>{esc(char)}</b><em class="czv-seal">字</em></div>'
        '<div class="czv-char-cap"><b>所测之字</b><span>测字无盘 · 以字为盘</span></div></div>'
        f'<div class="czv-ledger">{"".join(row_html)}</div>'
        '</div></figure>')
    if new is not None:
        fig.replace_with(new)


def _cz_v3(soup):
    _cz_v3_pan(soup)
    _cz_v3_caps(soup)


_cz_v3_prev_polish = polish


def polish(soup):
    _cz_v3_prev_polish(soup)
    _cz_v3(soup)
    return soup


CSS_CZ_V3 = r"""
/* ===== 17 测字 v3 典藏重设计：纸本米字格测字帖 + 墨印题头 ===== */
body figure.pan-card.czv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .czv-body{display:grid!important;grid-template-columns:64mm minmax(0,1fr)!important;gap:0!important;
  align-items:stretch!important}
body .czv-char{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;
  gap:2.6mm!important;padding:5mm 4mm 4mm!important;background:#FCFBF8!important;
  border-right:.5pt solid var(--line2)!important}
body .czv-mige{position:relative!important;width:48mm!important;height:48mm!important;
  display:flex!important;align-items:center!important;justify-content:center!important;
  background:#fff!important;border:1pt solid var(--ink)!important;
  box-shadow:inset 0 0 0 1.4mm #fff,inset 0 0 0 1.8mm var(--line2)!important;overflow:hidden!important}
body .czv-mige::before{content:""!important;position:absolute!important;left:50%!important;top:0!important;bottom:0!important;
  width:.5pt!important;background:repeating-linear-gradient(180deg,var(--line2) 0 3mm,transparent 3mm 4.2mm)!important}
body .czv-mige::after{content:""!important;position:absolute!important;top:50%!important;left:0!important;right:0!important;
  height:.5pt!important;background:repeating-linear-gradient(90deg,var(--line2) 0 3mm,transparent 3mm 4.2mm)!important}
body .czv-diag{position:absolute!important;left:50%!important;top:50%!important;width:130%!important;height:.5pt!important;
  background:repeating-linear-gradient(90deg,var(--line2) 0 2.4mm,transparent 2.4mm 3.6mm)!important;
  transform-origin:center!important}
body .czv-diag--a{transform:translate(-50%,-50%) rotate(45deg)!important}
body .czv-diag--b{transform:translate(-50%,-50%) rotate(-45deg)!important}
body .czv-mige b{position:relative!important;z-index:1!important;display:block!important;
  font-family:var(--serif)!important;font-size:46pt!important;font-weight:800!important;line-height:1!important;
  color:var(--ink)!important;text-align:center!important}
body .czv-seal{position:absolute!important;right:1.6mm!important;bottom:1.4mm!important;z-index:2!important;
  display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:7mm!important;height:7mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:9pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;
  background:var(--cinnabar)!important;transform:rotate(-3deg)!important}
body .czv-char-cap{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.8mm!important;text-align:center!important}
body .czv-char-cap b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  letter-spacing:.16em!important;color:var(--ink)!important;line-height:1.4!important}
body .czv-char-cap span{font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
  letter-spacing:.06em!important;color:var(--muted)!important;line-height:1.5!important}
body .czv-ledger{display:flex!important;flex-direction:column!important;min-width:0!important;background:#fff!important}
body .czv-row{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;align-items:stretch!important;
  flex:1 1 0!important;min-width:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .czv-row:last-child{border-bottom:0!important}
body .czv-k{display:flex!important;align-items:center!important;gap:1.6mm!important;padding:2.4mm 3mm 2.4mm 4mm!important;
  border-right:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .czv-k b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .czv-row--ask .czv-k b{color:var(--fox-deep)!important}
body .czv-v{display:flex!important;align-items:center!important;min-width:0!important;padding:2.4mm 4mm!important;
  font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:600!important;
  line-height:1.72!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .czv-row.tone-jade .czv-v{color:var(--jade-deep)!important;font-weight:700!important}
body .czv-row.tone-ochre .czv-v{color:var(--ochre)!important;font-weight:700!important}
body .czv-row.tone-cin .czv-v{color:var(--cinnabar)!important;font-weight:700!important}
body figure.pan-card.czv-pan .pan-foot{display:none!important}
@media (max-width:760px){
  body .czv-body{grid-template-columns:1fr!important}
  body .czv-char{border-right:0!important;border-bottom:.5pt solid var(--line2)!important;padding:4mm!important}
  body .czv-mige{width:40mm!important;height:40mm!important}
  body .czv-mige b{font-size:38pt!important}
  body .czv-row{grid-template-columns:20mm minmax(0,1fr)!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_CZ_V3


# ===== v4 典藏册页（2026-12-22）：法帖卡 / 维度卷页 / 对勘牌 / 三阶时序谱 =====
_CZ4_SIDE = ("甲", "乙", "丙", "丁", "戊", "己")


def _cz_v4_methods(soup):
    """2.1/2.2 十法六法：给每张法帖补 01–05 序号。"""
    for i, sec in enumerate(soup.select(".cz-method"), 1):
        if sec.get("data-czv4") == "1":
            continue
        header = sec.find("header")
        if header is not None and header.select_one(".cz4-mno") is None:
            header.insert(0, soup_of(f'<span class="cz4-mno">{i:02d}</span>'))
        sec["data-czv4"] = "1"


def _cz_v4_sides(soup):
    """7.x 分歧并列：对勘两侧补 甲乙 方签。"""
    for box in soup.select(".cz-sects, .cz-split, .cz-ges"):
        if box.get("data-czv4") == "1":
            continue
        cards = box.select(":scope > .cz-sec, :scope > .cz-sp, :scope > .cz-ge")
        for i, card in enumerate(cards):
            header = card.find("header")
            if header is not None and header.select_one(".cz4-side") is None:
                side = _CZ4_SIDE[i] if i < len(_CZ4_SIDE) else str(i + 1)
                header.insert(0, soup_of(f'<i class="cz4-side">{side}</i>'))
        box["data-czv4"] = "1"


def _cz_v4(soup):
    if soup is None:
        return soup
    xv4_activate(soup, "cezi")
    _cz_v4_methods(soup)
    _cz_v4_sides(soup)
    xv4_mark(soup, [
        ".cz-sum", ".cz-impact", ".cz-thesis", ".cz-grade", ".cz-tiers",
        ".cz-basis", ".cz-notes", ".cz-rebut", ".cz-sects", ".cz-split",
        ".cz-ges", ".cz-when", ".cz-stages", ".cz-dim",
    ], "xv4-panel")
    xv4_caps(soup, ".cz-cap")
    xv4_points(soup)
    return soup


_cz_v4_prev_polish = polish


def polish(soup):
    _cz_v4_prev_polish(soup)
    _cz_v4(soup)
    return soup


CSS_CZ_V4 = r"""
/* ===== 17 测字 v4 典藏册页：法帖卡 / 维度卷页 / 对勘牌 / 三阶时序谱 ===== */
body[data-xv4="1"] .cz-sum,body[data-xv4="1"] .cz-impact,body[data-xv4="1"] .cz-thesis,
body[data-xv4="1"] .cz-grade,body[data-xv4="1"] .cz-tiers,body[data-xv4="1"] .cz-basis,
body[data-xv4="1"] .cz-notes,body[data-xv4="1"] .cz-rebut,body[data-xv4="1"] .cz-sects,
body[data-xv4="1"] .cz-split,body[data-xv4="1"] .cz-ges,body[data-xv4="1"] .cz-when,
body[data-xv4="1"] .cz-stages{background:#fff!important}
/* 对勘发丝格保留 var(--line) 间隙底色 */
body[data-xv4="1"] .cz-sects,body[data-xv4="1"] .cz-split,body[data-xv4="1"] .cz-ges{background:var(--line)!important}

/* —— 1.2 测字总览：字牌 + 事实谱 —— */
body[data-xv4="1"] .cz-sum{grid-template-columns:44mm minmax(0,1fr)!important}
body[data-xv4="1"] .cz-sum .cz-char{margin:3.4mm 0 3.6mm 4mm!important;padding:4mm 2mm!important;
  background:#FCFBF8!important;border:1pt solid var(--ink)!important;box-shadow:inset 0 0 0 1.6mm #fff,inset 0 0 0 2.1mm var(--line2)!important}
body[data-xv4="1"] .cz-sum .cz-char b{font-size:52pt!important}
body[data-xv4="1"] .cz-sum .cz-facts{margin:2.6mm 4mm 2.8mm 0!important;gap:0 7mm!important}
body[data-xv4="1"] .cz-sum .cz-fact{grid-template-columns:17mm minmax(0,1fr)!important;padding:1.8mm 0!important;
  font-family:var(--serif)!important;font-size:8pt!important;line-height:1.72!important}
body[data-xv4="1"] .cz-sum .cz-fact i{font-size:5.9pt!important;letter-spacing:.1em!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .cz-sum .cz-fact:last-child:nth-child(odd){flex:1 1 100%!important;min-width:100%!important}

/* —— 1.3 盘面影响总表 → 双列编目卡 —— */
body[data-xv4="1"] .cz-impact .cz-imp-grid{display:flex!important;flex-wrap:wrap!important;
  align-items:stretch!important;gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .cz-impact .cz-imp-card{flex:1 1 calc(50% - 1px)!important;min-width:0!important;
  padding:3mm 4mm 3.2mm!important;background:#fff!important}
body[data-xv4="1"] .cz-impact .cz-imp-card h5{font-size:11pt!important}
body[data-xv4="1"] .cz-impact .cz-imp-val{font-size:8.6pt!important;line-height:1.7!important}
body[data-xv4="1"] .cz-impact .cz-imp-desc{font-size:7.8pt!important;line-height:1.72!important}

/* —— 2.x 十法 / 六法 → 法帖卡（左题签轨 + 右判词账） —— */
body[data-xv4="1"] .cz-method{display:grid!important;grid-template-columns:33mm minmax(0,1fr)!important;
  grid-template-areas:"head body"!important;margin:3.6mm 0!important;padding:0!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
  border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body[data-xv4="1"] .cz-method > header.cz-method-h,body[data-xv4="1"] .cz-method > header.cz-cap{
  grid-area:head!important;display:flex!important;flex-direction:column!important;align-items:flex-start!important;
  justify-content:flex-start!important;gap:1.6mm!important;margin:0!important;padding:3.2mm 2.8mm!important;
  background:#FCFBF8!important;border:0!important;border-right:.5pt solid var(--line)!important;
  border-bottom:0!important;text-align:left!important}
body[data-xv4="1"] .cz4-mno{font-family:var(--num)!important;font-size:6.6pt!important;font-weight:700!important;
  letter-spacing:.06em!important;color:var(--fox-deep)!important;line-height:1.2!important}
body[data-xv4="1"] .cz-method > header.cz-cap > b{display:flex!important;flex-wrap:wrap!important;
  align-items:center!important;gap:1.6mm!important;font-family:var(--serif)!important;font-size:11pt!important;
  font-weight:800!important;letter-spacing:.06em!important;line-height:1.55!important;
  color:var(--ink)!important;text-wrap:balance!important}
body[data-xv4="1"] .cz-method > header.cz-cap > span:not(.cz4-mno){
  font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
  line-height:1.6!important;color:var(--muted)!important;text-align:left!important;margin:0!important}
body[data-xv4="1"] .cz-method > .verdict-card{grid-area:body!important;margin:0!important;padding:0!important;
  background:#fff!important;border:0!important;border-radius:0!important;box-shadow:none!important}
body[data-xv4="1"] .cz-method > .verdict-card .vc-head{padding:2.8mm 4mm 2.2mm!important;
  background:#FFFCF7!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .cz-method > .verdict-card .vc-head>span{font-family:var(--sans)!important;
  font-size:6pt!important;font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .cz-method > .verdict-card .vc-body{padding:0!important;background:#fff!important}
body[data-xv4="1"] .cz-method .source-p.point.xv4-pt{grid-template-columns:26mm minmax(0,1fr)!important}

/* —— 3.x 原文依据：注释 / 据典 / 存疑 账册 —— */
body[data-xv4="1"] .cz-notes .cz-nt,body[data-xv4="1"] .cz-basis .cz-bs{padding:2.6mm 4mm!important}
body[data-xv4="1"] .cz-nt-k{font-size:9.6pt!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .cz-nt-v,body[data-xv4="1"] .cz-bs-v{font-size:8.4pt!important;line-height:1.82!important;text-wrap:pretty!important}
body[data-xv4="1"] .cz-bs-k{font-size:10pt!important}
body[data-xv4="1"] .cz-tier-b b,body[data-xv4="1"] .cz-rb-b b{font-size:10.2pt!important}
body[data-xv4="1"] .cz-tier-b p,body[data-xv4="1"] .cz-rb-v{font-size:8.4pt!important;line-height:1.8!important;text-wrap:pretty!important}

/* —— 5.1 定性 / 5.3 白话：定评笺 —— */
body[data-xv4="1"] .cz-thesis .source-p{margin:0!important;padding:3.2mm 4mm!important;
  font-family:var(--serif)!important;font-size:9pt!important;line-height:1.92!important;color:var(--ink)!important}
body[data-xv4="1"] .cz-thesis .source-p.point.xv4-pt{padding:0!important}

/* —— 5.2 七级评级 → 定评横匾 + 七刻标尺 —— */
body[data-xv4="1"] .cz-grade > header:not(.cz-cap){display:flex!important;align-items:baseline!important;
  gap:3mm!important;padding:3mm 4mm 2mm!important}
body[data-xv4="1"] .cz-grade > header:not(.cz-cap) b{font-family:var(--serif)!important;
  font-size:12.6pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--ink)!important}
body[data-xv4="1"] .cz-grade > header:not(.cz-cap) em{font-size:19pt!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .cz-grade-track{position:relative!important;height:2.4mm!important;margin:0 4mm 1.8mm!important;
  background:var(--paper-deep)!important;border:.5pt solid var(--line)!important}
body[data-xv4="1"] .cz-grade-track::after{content:""!important;position:absolute!important;inset:0!important;
  background:repeating-linear-gradient(90deg,transparent 0 calc(14.2857% - .5pt),
    rgba(31,42,55,.28) calc(14.2857% - .5pt),rgba(31,42,55,.28) 14.2857%)!important;pointer-events:none!important}
body[data-xv4="1"] .cz-grade-track i{position:relative!important;z-index:1!important;
  background:linear-gradient(90deg,var(--fox),var(--fox-deep))!important}
body[data-xv4="1"] .cz-grade p{padding:0 4mm 3.2mm!important;font-size:8.2pt!important;line-height:1.8!important;text-wrap:pretty!important}

/* —— 6.x 六维 → 维度卷页（左轨序号 + 题，右栏结论 / 术语 / 落到你 / 依据 / 反例） —— */
body[data-xv4="1"] .cz-dim{display:grid!important;grid-template-columns:26mm minmax(0,1fr)!important;
  grid-template-areas:"head concl" "head mid" "head src" "head neg"!important;margin:4mm 0 6mm!important;
  padding:0!important;background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:.5pt solid var(--line2)!important;border-radius:0!important;box-shadow:none!important;
  overflow:hidden!important}
body[data-xv4="1"] .cz-dim > header.cz-cap,body[data-xv4="1"] .cz-dim > header{
  grid-area:head!important;display:flex!important;flex-direction:column!important;align-items:flex-start!important;
  justify-content:flex-start!important;gap:1.8mm!important;margin:0!important;padding:3.4mm 2.6mm!important;
  background:#FCFBF8!important;border:0!important;border-right:.5pt solid var(--line)!important;
  border-bottom:0!important;text-align:left!important}
body[data-xv4="1"] .cz-dim > header .cz-dim-no{font-family:var(--serif)!important;font-size:9pt!important;
  font-weight:800!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.3!important}
body[data-xv4="1"] .cz-dim > header b{display:flex!important;flex-wrap:wrap!important;align-items:center!important;
  gap:1.6mm!important;font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:800!important;
  letter-spacing:.06em!important;line-height:1.5!important;color:var(--ink)!important;text-wrap:balance!important}
body[data-xv4="1"] .cz-dim > header > span:not(.cz-dim-no){font-family:var(--sans)!important;
  font-size:5.9pt!important;font-weight:700!important;letter-spacing:.03em!important;line-height:1.6!important;
  color:var(--muted)!important;text-align:left!important;margin:0!important}
body[data-xv4="1"] .cz-dim-concl{grid-area:concl!important;padding:3.2mm 4mm 2.8mm!important;
  background:#FFFCF7!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
  font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;
  line-height:1.78!important;color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .cz-dim-mid{grid-area:mid!important;display:grid!important;
  grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr)!important;gap:1px!important;padding:0!important;
  border:0!important;background:var(--line)!important}
body[data-xv4="1"] .cz-dim-mid > div{padding:2.8mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .cz-dim-mid > div:first-child{background:#FCFBF8!important}
body[data-xv4="1"] .cz-dim-mid i,body[data-xv4="1"] .cz-dim-src i,body[data-xv4="1"] .cz-dim-neg i{
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .cz-dim-term{font-size:8.2pt!important;line-height:1.8!important;text-wrap:pretty!important}
body[data-xv4="1"] .cz-dim-you{font-size:8.5pt!important;line-height:1.84!important;text-wrap:pretty!important}
body[data-xv4="1"] .cz-dim-src{grid-area:src!important;padding:2.2mm 4mm!important;background:#FCFBF8!important;
  border:0!important;border-top:.5pt solid var(--line)!important;font-size:7.4pt!important;
  line-height:1.72!important;color:var(--muted)!important}
body[data-xv4="1"] .cz-dim-neg{grid-area:neg!important;margin:0!important;padding:2.4mm 4mm 2.8mm!important;
  background:#FFFCFB!important;border:0!important;border-top:.5pt solid var(--line)!important;
  font-family:var(--serif)!important;font-size:8pt!important;line-height:1.8!important;color:var(--ink2)!important}
body[data-xv4="1"] .cz-dim-neg i{color:var(--cinnabar)!important}

/* —— 7.x 分歧并列 → 对勘牌（甲乙签 + 语义顶线） —— */
body[data-xv4="1"] .cz-sects,body[data-xv4="1"] .cz-split,body[data-xv4="1"] .cz-ges{
  grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important}
body[data-xv4="1"] .cz-sects .cz-cap,body[data-xv4="1"] .cz-split .cz-cap,body[data-xv4="1"] .cz-ges .cz-cap{
  grid-column:1/-1!important}
body[data-xv4="1"] .cz-sec,body[data-xv4="1"] .cz-sp,body[data-xv4="1"] .cz-ge{
  padding:3.4mm 4mm 3.2mm!important;background:#fff!important;border:0!important}
body[data-xv4="1"] .cz4-side{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:4.8mm!important;height:4.8mm!important;margin-right:2mm!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:800!important;line-height:1!important;
  color:#fff!important;background:var(--ink)!important;vertical-align:middle!important;flex:0 0 4.8mm!important}
body[data-xv4="1"] .cz-sp .cz4-side{background:var(--fox-deep)!important}
body[data-xv4="1"] .cz-ge .cz4-side{background:var(--ochre)!important}
body[data-xv4="1"] .cz-sec header,body[data-xv4="1"] .cz-sp header,body[data-xv4="1"] .cz-ge header{
  display:flex!important;align-items:center!important;gap:0!important;padding:0 0 1.6mm!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .cz-sec header b,body[data-xv4="1"] .cz-sp header b,body[data-xv4="1"] .cz-ge header b{
  font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;
  letter-spacing:.03em!important;line-height:1.5!important;color:var(--ink)!important}
body[data-xv4="1"] .cz-sec-verdict{font-size:21pt!important;font-weight:800!important;line-height:1.25!important;
  padding:2mm 0 1.2mm!important}
body[data-xv4="1"] .cz-sp-key{font-size:11.6pt!important;font-weight:800!important;line-height:1.55!important;
  padding:2mm 0 1.2mm!important;text-wrap:balance!important}
body[data-xv4="1"] .cz-sp-dir{font-size:8.2pt!important;line-height:1.76!important;padding:1.6mm 0 1.2mm!important}
body[data-xv4="1"] .cz-ge-verdict{font-size:15.5pt!important;font-weight:800!important;line-height:1.35!important;
  padding:2mm 0 1.2mm!important}
body[data-xv4="1"] .cz-sec-why,body[data-xv4="1"] .cz-sp-why,body[data-xv4="1"] .cz-ge-why{
  font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;
  line-height:1.8!important;text-wrap:pretty!important}
body[data-xv4="1"] .cz-sec-res{font-size:8.8pt!important;line-height:1.72!important}

/* —— 8.x 应期：三阶时序谱 —— */
body[data-xv4="1"] .cz-when .source-p{padding:2.8mm 4mm!important;font-family:var(--serif)!important;
  font-size:8.6pt!important;line-height:1.88!important;text-wrap:pretty!important}
body[data-xv4="1"] .cz-when .source-p.point.xv4-pt{padding:0!important}
body[data-xv4="1"] .cz-stg-grid{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important}
body[data-xv4="1"] .cz-stg{padding:3.4mm 4mm 3.2mm!important;background:#fff!important;
  border-top:1.8pt solid var(--line2)!important}
body[data-xv4="1"] .cz-stg.current{background:#FFFCF7!important;border-top-color:var(--fox-deep)!important;
  box-shadow:none!important}
body[data-xv4="1"] .cz-stg header{align-items:baseline!important;gap:2.4mm!important;
  padding:0 0 1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .cz-stg-no{font-family:var(--serif)!important;font-size:17pt!important;font-weight:800!important;
  letter-spacing:-.02em!important;color:var(--faint)!important;line-height:1!important}
body[data-xv4="1"] .cz-stg.current .cz-stg-no{color:var(--fox-deep)!important}
body[data-xv4="1"] .cz-stg header b{font-family:var(--serif)!important;font-size:11.2pt!important;
  font-weight:800!important;letter-spacing:.08em!important;color:var(--ink)!important}
body[data-xv4="1"] .cz-stg-look{padding:2.2mm 0 1.6mm!important;font-family:var(--serif)!important;
  font-size:8pt!important;line-height:1.76!important;color:var(--muted)!important}
body[data-xv4="1"] .cz-stg-body{margin:auto 0 0!important;padding-top:1.6mm!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:8.5pt!important;line-height:1.84!important;color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .cz-stg-src{margin-top:1.4mm!important;font-family:var(--sans)!important;
  font-size:6.6pt!important;font-weight:700!important;line-height:1.65!important;color:var(--faint)!important}

/* —— 其他卷宗留白 / 字号 —— */
body[data-xv4="1"] .cz-impact .cz-imp-card{flex:1 1 calc(50% - 1px)!important}
body[data-xv4="1"] .cz-rebut .cz-rb{padding:2.6mm 4mm!important}
body[data-xv4="1"] .cz-rb-b b{font-size:9.8pt!important}
body[data-xv4="1"] .cz-rb-v{font-size:8.2pt!important;line-height:1.8!important}
body[data-xv4="1"] .cz-legend .vc-body,body[data-xv4="1"] .verdict-card.cz-legend{padding:0!important}
body[data-xv4="1"] .cz-rebut{padding-top:0!important}

@media (max-width:860px){
  body[data-xv4="1"] .cz-sum{grid-template-columns:1fr!important}
  body[data-xv4="1"] .cz-sum .cz-char{margin:3.2mm 4mm 0!important}
  body[data-xv4="1"] .cz-sum .cz-facts{margin:2.6mm 4mm 3mm!important}
  body[data-xv4="1"] .cz-method{grid-template-columns:1fr!important;grid-template-areas:"head" "body"!important}
  body[data-xv4="1"] .cz-method > header.cz-cap{border-right:0!important;
    border-bottom:.5pt solid var(--line)!important;flex-direction:row!important;align-items:baseline!important;
    flex-wrap:wrap!important;gap:1.4mm 3mm!important;padding:2.8mm 4mm!important}
  body[data-xv4="1"] .cz-dim{grid-template-columns:1fr!important;
    grid-template-areas:"head" "concl" "mid" "src" "neg"!important}
  body[data-xv4="1"] .cz-dim > header.cz-cap{border-right:0!important;
    border-bottom:.5pt solid var(--line)!important;flex-direction:row!important;align-items:baseline!important;
    flex-wrap:wrap!important;gap:1.4mm 3mm!important;padding:2.8mm 4mm!important}
  body[data-xv4="1"] .cz-sects,body[data-xv4="1"] .cz-split,body[data-xv4="1"] .cz-ges,
  body[data-xv4="1"] .cz-stg-grid{grid-template-columns:1fr!important}
  body[data-xv4="1"] .cz-impact .cz-imp-card{flex:1 1 100%!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .cz-dim-mid{grid-template-columns:1fr!important}
  body[data-xv4="1"] .cz-sum .cz-fact{flex:1 1 100%!important;min-width:100%!important}
  body[data-xv4="1"] .cz-method .source-p.point.xv4-pt{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V4_BASE_CSS + "\n" + CSS_CZ_V4
