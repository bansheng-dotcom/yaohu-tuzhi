# -*- coding: utf-8 -*-
"""失物寻人 专属图鉴扩展（v2）。"""
import re

from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_foot,
                      V4_BASE_CSS, xv4_activate, xv4_mark, xv4_caps, xv4_points)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 16 失物寻人：v2 专属图鉴（仅失物寻人注入；统一题头 / 三术盘图 / 小六壬三宫顺数 / 六爻占失脱六亲 / 金口诀四位五动 / 盘面影响总表 / 三术并列 / 盘内矛盾 / 多维五件套 / 一句话评级 / 逐项打分 / 上下档对照 / 七级定位 / 趋吉盘 / 避凶盘 / 白话总结 / 今日一小步 / 应期刻度 / 风险边界） ===== */

/* —— 统一题头（.sw-cap） —— */
body .sw-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;margin:0!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .sw-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .sw-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .sw-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body figure.pan-card.sw-pan,body .sw-orbit,body .sw-gua,body .sw-jk,body .sw-impact,
body .sw-splits,body .sw-clash,body .sw-rating,body .sw-scores,body .sw-why-not,
body .sw-ladder,body .sw-forecast{
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .sw-orbit,body .sw-gua,body .sw-jk,body .sw-impact,body .sw-rating,body .sw-scores,
body .sw-why-not,body .sw-forecast{display:flex!important;flex-direction:column!important}
body .sw-splits,body .sw-clash,body .sw-ladder{display:grid!important;gap:1px!important;background:var(--line)!important}
body .sw-splits{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sw-clash{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .sw-ladder{grid-template-columns:repeat(7,minmax(0,1fr))!important}
body .sw-splits .sw-cap,body .sw-clash .sw-cap,body .sw-ladder .sw-cap{grid-column:1/-1!important}

/* —— 1.1–1.3 三术盘图（figure.pan-card.sw-pan） —— */
body figure.pan-card.sw-pan .pan-cap.sw-cap{padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;border:0!important;border-bottom:.5pt solid var(--line)!important;border-radius:0!important;justify-content:space-between!important;align-items:baseline!important;gap:3mm!important;text-align:left!important}
body figure.pan-card.sw-pan .pan-cap.sw-cap::before{content:none!important}

/* —— 1.1 小六壬 · 月日时三宫顺数（sw-orbit，保留签名类 sw-rail / sw-tiles） —— */
body .sw-orbit .sw-rail{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr)) minmax(0,1.18fr)!important;gap:1px!important;margin:0!important;background:var(--line)!important}
body .sw-orbit .sw-st{display:flex!important;flex-direction:column!important;min-width:0!important;margin:0!important;padding:3mm 3.4mm 2.8mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:none!important;position:relative!important}
body .sw-orbit .sw-st i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .sw-orbit .sw-st > b{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.3!important;margin:1mm 0 .6mm!important}
body .sw-orbit .sw-st.res{background:#FDF8F4!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sw-orbit .sw-st.res i{letter-spacing:.18em!important}
body .sw-orbit .sw-st.res > b{font-size:21pt!important;color:var(--fox-deep)!important}
body .sw-orbit .sw-st em{font-style:normal!important;font-size:6.8pt!important;line-height:1.6!important;color:var(--muted)!important}
body .sw-orbit .sw-st em b{color:var(--fox-deep)!important}

/* —— 盘面属性瓦片（sw-tile：sw-orbit / sw-gua / sw-jk 共用） —— */
body .sw-orbit .sw-tiles,body .sw-gua .sw-tiles,body .sw-gua .sw-jkf,body .sw-jk .sw-jkf{display:grid!important;gap:1px!important;margin:0!important;background:var(--line)!important}
body .sw-orbit .sw-tiles,body .sw-gua .sw-tiles{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sw-gua .sw-jkf{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .sw-jk .sw-jkf{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sw-orbit .sw-tile,body .sw-gua .sw-tile,body .sw-jk .sw-tile{display:flex!important;flex-direction:column!important;min-width:0!important;padding:2.8mm 3.4mm 2.6mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:none!important}
body .sw-gua .sw-jkf .sw-tile,body .sw-jk .sw-jkf .sw-tile{background:#FCFBF8!important}
body .sw-tile i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.5!important}
body .sw-tile b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45!important;margin:.8mm 0 .5mm!important}
body .sw-tile p{margin:0!important;font-size:7.2pt!important;line-height:1.66!important;color:var(--muted)!important}
body .sw-tile p b{font-family:var(--sans)!important;font-size:7.2pt!important;font-weight:700!important;color:var(--ink)!important}
body .sw-tile.use{background:#FDF8F4!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sw-tile.use b{color:var(--fox-deep)!important}
body .sw-tile.tone-f b{color:var(--fox-deep)!important}
body .sw-tile.tone-j b{color:var(--jade-deep)!important}
body .sw-tile.tone-x b{color:var(--cinnabar)!important}

/* —— 1.2 六爻 · 占失脱六亲盘（sw-gua，保留签名类 sw-tiles） —— */
body .sw-gua-lead{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:1mm 3mm!important;padding:2.6mm 4mm 2.2mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .sw-gua-lead i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important}
body .sw-gua-lead b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.3!important}
body .sw-gua-lead b i{font-style:normal!important;font-family:var(--sans)!important;font-size:11pt!important;letter-spacing:0!important;color:var(--fox-deep)!important;margin:0 1.4mm!important}
body .sw-gua-lead em{font-style:normal!important;font-size:7.2pt!important;color:var(--muted)!important}

/* —— 1.3 金口诀 · 四位五动盘（sw-jk，保留签名类 sw-four） —— */
body .sw-jk .sw-four{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;margin:0!important;background:var(--line)!important}
body .sw-jk .sw-four-c{display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 3.4mm 2.8mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:inset 0 1.6pt 0 var(--ink)!important}
body .sw-jk .sw-four-c.core{background:#FDF8F4!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sw-jk .sw-four-c.xiong{box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important}
body .sw-jk .sw-four-c i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important}
body .sw-jk .sw-four-c b{font-family:var(--serif)!important;font-size:14.5pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.35!important;margin:1mm 0 .6mm!important}
body .sw-jk .sw-four-c.core b{color:var(--fox-deep)!important}
body .sw-jk .sw-four-c.xiong b{color:var(--cinnabar)!important}
body .sw-jk .sw-four-c em{font-style:normal!important;font-size:6.8pt!important;line-height:1.6!important;color:var(--muted)!important}
body .sw-jk .sw-dongs{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;margin:0!important;background:var(--line)!important}
body .sw-jk .sw-dong{display:flex!important;flex-direction:column!important;min-width:0!important;padding:2.8mm 3.4mm 2.6mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:inset 0 1.4pt 0 var(--line2)!important}
body .sw-jk .sw-dong.core{background:#FDF8F4!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sw-jk .sw-dong.xiong{box-shadow:inset 0 1.4pt 0 var(--cinnabar)!important}
body .sw-jk .sw-dong i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important}
body .sw-jk .sw-dong.core i{color:var(--fox-deep)!important}
body .sw-jk .sw-dong b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.5!important;margin:.8mm 0 .5mm!important}
body .sw-jk .sw-dong.core b{color:var(--fox-deep)!important}
body .sw-jk .sw-dong.xiong b{color:var(--cinnabar)!important}
body .sw-jk .sw-dong p{margin:0!important;font-size:7.4pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .sw-jk .sw-dong.core p b,body .sw-jk .sw-dong.xiong p b{color:var(--cinnabar)!important}

/* —— 1.4 盘面影响总表（sw-impact，接管 zw-impact 含 imp-more 内一处） —— */
body .sw-impact .sw-imp-spec{display:flex!important;flex-direction:column!important;gap:1.6mm!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .sw-imp-top{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;justify-content:space-between!important;gap:1mm 3mm!important}
body .sw-imp-top b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--ink)!important}
body .sw-imp-top span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .sw-imp-bar{display:flex!important;height:2mm!important;gap:1px!important;background:var(--line)!important}
body .sw-imp-bar i{display:block!important;min-width:2mm!important;background:var(--line2)!important}
body .sw-imp-bar i.foxt{background:var(--fox-deep)!important}
body .sw-imp-bar i.jade{background:var(--jade-deep)!important}
body .sw-imp-bar i.blue{background:var(--blue)!important}
body .sw-imp-legend{display:flex!important;flex-wrap:wrap!important;gap:1mm 4mm!important;font-size:6.4pt!important;color:var(--muted)!important}
body .sw-imp-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .sw-imp-legend span>i{display:inline-block!important;width:2mm!important;height:2mm!important;background:var(--line2)!important}
body .sw-imp-legend span.foxt>i{background:var(--fox-deep)!important}
body .sw-imp-legend span.jade>i{background:var(--jade-deep)!important}
body .sw-imp-legend span.blue>i{background:var(--blue)!important}
body .sw-imp-legend b{font-family:var(--num)!important;font-weight:700!important;color:var(--ink)!important}
body .sw-imp-group{display:flex!important;flex-direction:column!important}
body .sw-imp-gh{display:flex!important;align-items:baseline!important;gap:1.4mm!important;padding:2mm 4mm 1.6mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .sw-imp-gh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .sw-imp-gh span{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;color:var(--faint)!important}
body .sw-imp-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .sw-imp-card{display:flex!important;flex-direction:column!important;flex:1 1 calc(25% - 1px)!important;min-width:calc(25% - 1px)!important;gap:.8mm!important;padding:2.8mm 3.2mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:none!important}
body .sw-imp-card.foxt{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .sw-imp-card.jade{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .sw-imp-card.blue{box-shadow:inset 0 1.6pt 0 var(--blue)!important}
body .sw-imp-card.mute{box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .sw-imp-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .sw-imp-no{font-family:var(--num)!important;font-size:6.6pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body .sw-imp-tag{font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .sw-imp-card.foxt .sw-imp-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .sw-imp-card.jade .sw-imp-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .sw-imp-card.blue .sw-imp-tag{border-color:var(--blue)!important;color:var(--blue)!important}
body .sw-imp-card h5{margin:1mm 0 .2mm!important;padding:0!important;font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important;background:none!important;border:0!important}
body .sw-imp-val{display:block!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;line-height:1.62!important;color:var(--ink)!important}
body .sw-imp-desc{margin:1mm 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}

/* —— 1.1 方位盘右栏不留底部空白 —— */
body figure.pan-card.sw-pan-fw .fw-side{justify-content:space-between!important}
body figure.pan-card.sw-pan-fw .fw-info{gap:1.4mm!important;line-height:1.75!important}

/* —— 3.1–3.3 三术并列（sw-splits） —— */
body .sw-splits .sw-sp{display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 3.6mm 2.8mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .sw-splits .sw-sp.ji{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .sw-splits .sw-sp.xiong{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .sw-splits .sw-sp.mid{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sw-splits .sw-sp header{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .sw-splits .sw-sp header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.04em!important}
body .sw-splits .sw-sp header b::before{content:""!important;display:inline-block!important;width:1.4mm!important;height:1.4mm!important;margin-right:1.6mm!important;background:var(--line2)!important;vertical-align:.1em!important}
body .sw-splits .sw-sp.ji header b::before{background:var(--jade-deep)!important}
body .sw-splits .sw-sp.xiong header b::before{background:var(--cinnabar)!important}
body .sw-splits .sw-sp.mid header b::before{background:var(--fox-deep)!important}
body .sw-splits .sw-sp-verdict{padding:1.8mm 0 1.2mm!important;font-family:var(--serif)!important;font-size:13.5pt!important;font-weight:700!important;line-height:1.5!important;color:var(--ink)!important}
body .sw-splits .sw-sp.ji .sw-sp-verdict,body .sw-splits .sw-sp.ji .sw-sp-verdict b{color:var(--jade-deep)!important}
body .sw-splits .sw-sp.xiong .sw-sp-verdict,body .sw-splits .sw-sp.xiong .sw-sp-verdict b{color:var(--cinnabar)!important}
body .sw-splits .sw-sp.mid .sw-sp-verdict,body .sw-splits .sw-sp.mid .sw-sp-verdict b{color:var(--fox-deep)!important}
body .sw-splits .sw-sp-why{margin:auto 0 0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;font-size:7.6pt!important;line-height:1.68!important;color:var(--muted)!important}
body .sw-splits .sw-sp-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .sw-splits .sw-sp-why b{color:var(--ink2)!important}

/* —— 3.4 盘面自相矛盾（sw-clash） —— */
body .sw-clash .sw-cl{position:relative!important;display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 3.6mm 2.8mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important;overflow:hidden!important}
body .sw-clash .sw-cl::before{content:attr(data-sw-no)!important;position:absolute!important;right:3mm!important;top:1.2mm!important;font-family:var(--serif)!important;font-size:20pt!important;font-weight:700!important;line-height:1!important;color:var(--cin-wash)!important;pointer-events:none!important}
body .sw-clash .sw-cl header{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .sw-clash .sw-cl header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .sw-clash .sw-cl header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--cinnabar)!important;padding:.1mm 1.4mm!important;border:.5pt solid var(--cinnabar)!important;background:#fff!important;white-space:nowrap!important}
body .sw-clash .sw-cl-two{position:relative!important;z-index:1!important;margin:1.8mm 0 0!important;padding:2mm 2.4mm!important;background:var(--paper-deep)!important;border-left:1.2pt solid var(--ochre)!important;font-size:7.8pt!important;line-height:1.7!important;color:var(--ink2)!important}
body .sw-clash .sw-cl-two i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ochre)!important;margin-bottom:.4mm!important}
body .sw-clash .sw-cl-fix{margin:1.4mm 0 0!important;padding:0 0 0 2.6mm!important;border-left:1.8pt solid var(--fox-deep)!important;font-size:8pt!important;line-height:1.74!important;color:var(--ink2)!important}
body .sw-clash .sw-cl-fix i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--fox-deep)!important;margin-bottom:.3mm!important}
body .sw-clash .sw-cl-fix b{color:var(--ink)!important}

/* —— 4.1–4.6 多维五件套（verdict-card.sw-dim） —— */
body .verdict-card.sw-dim{position:relative!important;display:flex!important;flex-direction:column!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .sw-dim-head{display:flex!important;align-items:baseline!important;gap:2.4mm!important;padding:1.8mm 4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .sw-dim-no{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--fox-deep)!important;letter-spacing:.04em!important}
body .sw-dim-head b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.08em!important;line-height:1.4!important}
body .sw-dim-head em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important}
body .sw-dim .vc-head{padding:2.4mm 4mm 2mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .sw-dim .vc-head > span{font-size:6.2pt!important;letter-spacing:.14em!important;color:var(--fox-deep)!important}
body .sw-dim .vc-head .vc-conclusion{margin-top:1mm!important;font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;line-height:1.76!important;color:var(--ink)!important}
body .sw-dim .vc-body{padding:0 4mm!important;background:#fff!important}
body .sw-dim .vc-body .source-p.point{padding:2.4mm 0!important;font-size:8.6pt!important;line-height:1.8!important}
body .sw-dim .vc-body .source-p.point:last-child{padding-bottom:2.4mm!important}
body .sw-dim .sw-pt-you{color:var(--ink)!important}
body .sw-dim .sw-pt-neg{padding-left:2.4mm!important;border-left:1.4pt solid var(--line2)!important;background:var(--paper-deep)!important}

/* —— 5.1 一句话评级（sw-rating） —— */
body .sw-rating-main{display:grid!important;grid-template-columns:46mm minmax(0,1fr)!important;align-items:stretch!important}
body .sw-rating-seal{display:flex!important;flex-direction:column!important;align-items:flex-start!important;justify-content:center!important;gap:1mm!important;padding:3mm 4mm!important;background:#FDF8F4!important;border-right:.5pt solid var(--line)!important}
body .sw-rating-seal i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.16em!important;color:var(--fox-deep)!important}
body .sw-rating-seal b{font-family:var(--serif)!important;font-size:28pt!important;font-weight:700!important;line-height:1.1!important;color:var(--fox-deep)!important;letter-spacing:.06em!important}
body .sw-rating-seal em{font-style:normal!important;font-family:var(--num)!important;font-size:17pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.2!important}
body .sw-rating-seal em span{font-size:9pt!important;font-weight:700!important;color:var(--muted)!important}
body .sw-rating-text{padding:3mm 4mm!important;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:600!important;line-height:1.88!important;color:var(--ink2)!important}
body .sw-rating-text b{font-weight:700!important;color:var(--ink)!important}

/* —— 5.2 逐项打分（sw-scores，接管 fs-scores） —— */
body .sw-srow{position:relative!important;padding:2.6mm 4mm 2.4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .sw-srow:last-child{border-bottom:0!important}
body .sw-sh{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important}
body .sw-sh b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--ink)!important}
body .sw-snum{font-family:var(--num)!important;font-size:11pt!important;font-weight:700!important;color:var(--fox-deep)!important;white-space:nowrap!important}
body .sw-strack{height:1.2mm!important;margin:1.2mm 0 .9mm!important;background:var(--line)!important}
body .sw-strack i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body .sw-srow.hi .sw-strack i{background:var(--jade-deep)!important}
body .sw-srow.low .sw-strack i{background:var(--cinnabar)!important}
body .sw-srow.total{background:#FDF8F4!important;box-shadow:inset 0 1.4pt 0 var(--fox-deep)!important}
body .sw-srow.total .sw-snum{font-size:13pt!important;color:var(--fox-deep)!important}
body .sw-srow.total .sw-strack i{background:var(--fox-deep)!important}
body .sw-snote{margin:0!important;font-size:7.4pt!important;line-height:1.66!important;color:var(--muted)!important}
body .sw-snote b{color:var(--ink)!important}
body .sw-srow.total .sw-snote b{color:var(--fox-deep)!important}

/* —— 5.3 / 5.4 上下档对照（sw-why-not） —— */
body .sw-why-not.up .sw-cap b::before{background:var(--cinnabar)!important}
body .sw-why-not.down .sw-cap b::before{background:var(--jade-deep)!important}
body .sw-wn-body{padding:2.8mm 4mm!important;background:#fff!important;font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important}
body .sw-wn-body p{margin:0!important}
body .sw-wn-body p.source-p,body .sw-wn-body p.source-p.point{margin:0!important;padding:0!important;border:0!important;background:transparent!important;font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.84!important;color:var(--ink2)!important}
body .sw-wn-body b{color:var(--ink)!important}

/* —— 5.5 七级定位（sw-ladder，接管 at-bands） —— */
body .sw-ladder .sw-band{display:flex!important;flex-direction:column!important;gap:.8mm!important;min-width:0!important;padding:2.8mm 2.4mm!important;border:0!important;border-radius:0!important;background:#fff!important;box-shadow:none!important}
body .sw-ladder .sw-band b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.25!important}
body .sw-ladder .sw-band-band{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body .sw-ladder .sw-band-crit{font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;line-height:1.6!important;color:var(--ink2)!important}
body .sw-ladder .sw-band-crit b{font-size:7pt!important;color:var(--ink)!important}
body .sw-ladder .sw-band-cur{align-self:flex-start!important;margin-top:auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .sw-ladder .sw-band.current{background:var(--fox-deep)!important}
body .sw-ladder .sw-band.current b,body .sw-ladder .sw-band.current .sw-band-band,body .sw-ladder .sw-band.current .sw-band-crit{color:#fff!important}
body .sw-ladder .sw-band.current .sw-band-cur{border-color:rgba(255,255,255,.75)!important;color:#fff!important}

/* —— 7.3 白话总结（section.bh-summary，带 sw-total 旧根类标记，样式取金标） —— */

/* —— 应期刻度声明（sw-forecast，接管 art-no-forecast） —— */
body .sw-forecast .sw-cap b::before{background:var(--ochre)!important}
body .sw-fc-body{padding:3mm 4mm!important;background:var(--paper-deep)!important}
body .sw-fc-p{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important}

/* —— 风险边界：verdict-card.art-vc-plain（sw-bound 挂在卡上，样式取金标同款） —— */

/* —— 窄屏：只重排，不隐藏 —— */

/* 2026-12-17 空白区收口：卷目奇数项末项跨整行 */
body .art-toc-list > .art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}

@media screen and (max-width:760px){
 body .sw-cap{flex-wrap:wrap!important;align-items:flex-start!important}
 body .sw-cap span{text-align:left!important}
 body .sw-orbit .sw-rail{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .sw-orbit .sw-tiles,body .sw-gua .sw-tiles,body .sw-gua .sw-jkf,body .sw-jk .sw-four,body .sw-jk .sw-dongs{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .sw-jk .sw-jkf{grid-template-columns:1fr!important}
 body .sw-splits,body .sw-clash,body .sw-ladder{grid-template-columns:1fr!important}
 body .sw-imp-card{flex-basis:calc(50% - 1px)!important;min-width:calc(50% - 1px)!important}
 body .sw-rating-main{grid-template-columns:1fr!important}
 body .sw-rating-seal{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
}
"""


# ---------------------------------------------------------------- 基础辅助

def _add_cls(el, *names):
    if el is None:
        return
    cls = list(el.get("class") or [])
    for n in names:
        if n and n not in cls:
            cls.append(n)
    el["class"] = cls


def _rename_classes(root, mapping):
    for el in [root] + list(root.find_all(class_=True)):
        cls = el.get("class") or []
        if not cls:
            continue
        new = [mapping.get(c, c) for c in cls]
        if new != cls:
            el["class"] = new


def _add_cap(el, title, sub):
    if el is None:
        return
    for c in el.find_all(recursive=False):
        if "sw-cap" in (c.get("class") or []):
            return
    node = soup_of(
        f'<div class="sw-cap"><b>{esc(title)}</b><span>{esc(sub)}</span></div>')
    if node is not None:
        el.insert(0, node)


def _h3_info(h3):
    if h3 is None:
        return "", "", ""
    plain = txt(h3)
    n_el = h3.select_one(".h3-n")
    num = txt(n_el) if n_el is not None else ""
    rest = ""
    if num and plain.startswith(num):
        rest = plain[len(num):].strip()
    else:
        m = re.match(r"^\s*([\d.]+)\s*(.*)$", plain)
        if m:
            num, rest = m.group(1), m.group(2).strip()
        else:
            rest = plain
    return num, rest, plain


def _h3_map(soup):
    out = {}
    for h in soup.find_all("h3"):
        num, _rest, _plain = _h3_info(h)
        if num:
            out[num] = h
    return out


def _next_tag(el):
    if el is None:
        return None
    n = el.find_next_sibling()
    while n is not None and not getattr(n, "name", None):
        n = n.find_next_sibling()
    return n


# ---------------------------------------------------------------- 盘面事实

def _pan(soup):
    for fig in list(soup.select("figure.pan-card")):
        cls = list(fig.get("class") or [])
        _add_cls(fig, "sw-pan")
        if "pn-fangwei" in cls:
            _add_cls(fig, "sw-pan-fw")
            title = "寻物盘 · 小六壬方位盘"
            sub = "九宫方位 · 月日时三宫顺数落宫 —— 主方位与远近"
        elif "chart-yao" in cls or "pn-yao6" in cls:
            _add_cls(fig, "sw-pan-yao")
            title = "六爻卦象 · 震为雷 · 静卦"
            sub = "六神 / 六亲干支 / 世应 / 空破冲 —— 失物用神与贼爻捕爻"
        elif "pn-four" in cls or "pn-jinkou" in cls:
            _add_cls(fig, "sw-pan-jk")
            title = "续盘 · 金口诀四位盘"
            sub = "人元 / 贵神 / 将神 / 地分 · 五动生克 —— 贼动为核心信号"
        else:
            title = txt(fig.select_one(".pan-cap")) or "盘面图"
            sub = "术法盘面"
        capel = fig.find("figcaption", class_="pan-cap")
        if capel is not None:
            capel.clear()
            capel["class"] = ["pan-cap", "sw-cap"]
            for piece in frag(f'<b>{esc(title)}</b><span>{esc(sub)}</span>'):
                capel.append(piece)
        foot = fig.select_one(".pan-foot")
        if foot is not None:
            _add_cls(foot, "sw-pan-foot")


def _tile_tone(tile, lab):
    if lab == "方位":
        _add_cls(tile, "tone-f")
    elif lab == "吉凶":
        _add_cls(tile, "tone-j")


def _panels(soup):
    for p in list(soup.select("div.sw-panel")):
        pcls = list(p.get("class") or [])
        if p.select_one(".sw-rail") is not None:
            p["class"] = ["sw-orbit" if c == "sw-panel" else c for c in pcls]
            _add_cap(p, "小六壬 · 月日时三宫顺数",
                     "月 → 日 → 时 顺数至落宫 · 落宫为主断 —— 下排为落宫属性")
            for st in p.select(".sw-rail .sw-st"):
                cls = st.get("class") or []
                if "res" in cls:
                    _add_cls(st, "land")
                else:
                    _add_cls(st, "step")
            for tile in p.select(".sw-tiles .sw-tile"):
                _tile_tone(tile, txt(tile.find("i")))
        elif p.select_one(".sw-four") is not None:
            p["class"] = ["sw-jk" if c == "sw-panel" else c for c in pcls]
            four = p.select(".sw-four .sw-four-c")
            if len(four) >= 2:
                _add_cls(four[1], "core")
            if len(four) >= 4:
                _add_cls(four[3], "xiong")
            for dong in p.select(".sw-dongs .sw-dong"):
                lab = txt(dong.find("i"))
                if "贼动" in lab:
                    _add_cls(dong, "core")
                elif "鬼动" in lab or "方克将" in lab:
                    _add_cls(dong, "xiong")
            for tile in p.select(".sw-jkf .sw-tile"):
                if "总断" in txt(tile.find("i")):
                    _add_cls(tile, "tone-x")
            cores = p.select(".sw-dongs .sw-dong.core")
            if cores:
                c_lab = re.sub(r"\s*本盘核心\s*", "", txt(cores[0].find("i"))).strip()
                c_lab = re.sub(r"^(五动|三动)[·・]", "", c_lab).strip()
                c_rel = re.split(r"[（(]", txt(cores[0].find("b")).strip())[0].strip()
                core_txt = c_lab + (f"（{c_rel}）" if c_rel else "")
                sub = f"人元 / 贵神 / 将神 / 地分 · 五动生克 —— {core_txt}为本盘核心信号"
            else:
                core_txt = ""
                sub = "人元 / 贵神 / 将神 / 地分 · 五动生克 —— 核心以狐橙左条标出"
            _add_cap(p, "金口诀 · 四位五动盘", sub)
            jk_pan = soup.select_one(".sw-pan-jk .pan-cap span")
            if jk_pan is not None and core_txt:
                jk_pan.string = f"人元 / 贵神 / 将神 / 地分 · 五动生克 —— {core_txt}为核心信号"
        elif p.select_one(".sw-panel-lead") is not None:
            p["class"] = ["sw-gua" if c == "sw-panel" else c for c in pcls]
            _add_cap(p, "六爻 · 占失脱六亲盘",
                     "本卦 → 变卦 · 六亲六神 · 用神旺衰 —— 妻财持世、官鬼安静")
            lead = p.select_one(".sw-panel-lead")
            if lead is not None:
                lead["class"] = ["sw-gua-lead" if c == "sw-panel-lead" else c
                                 for c in (lead.get("class") or [])]
            for tile in p.select(".sw-tiles .sw-tile"):
                lab = txt(tile.find("i"))
                if lab in ("子孙", "兄弟", "父母"):
                    _add_cls(tile, "tone-x")
            for tile in p.select(".sw-jkf .sw-tile"):
                lab = txt(tile.find("i"))
                if lab == "用神旺衰":
                    _add_cls(tile, "tone-x")
                elif lab in ("吉凶评分", "用神断语编译"):
                    _add_cls(tile, "tone-f")


_IMP_MAP = {
    "zwi-spectrum": "sw-imp-spec",
    "zwi-spec-top": "sw-imp-top",
    "zwi-bar": "sw-imp-bar",
    "zwi-legend": "sw-imp-legend",
    "zwi-group": "sw-imp-group",
    "zwi-group-h": "sw-imp-gh",
    "zwi-grid": "sw-imp-grid",
    "zwi-card": "sw-imp-card",
    "zwi-no": "sw-imp-no",
    "zwi-tag": "sw-imp-tag",
    "zwi-val": "sw-imp-val",
    "zwi-desc": "sw-imp-desc",
}


def _impacts(soup):
    for imp in list(soup.select(".zw-impact")):
        in_more = imp.find_parent("details", class_="imp-more") is not None
        imp["class"] = ["sw-impact" if c == "zw-impact" else c
                        for c in (imp.get("class") or [])]
        _rename_classes(imp, _IMP_MAP)
        if in_more:
            _add_cap(imp, "影响权重图谱 · 余项细节",
                     "修正级 / 取象级 / 刻度级 —— 应期刻度、取象补充与自检记录")
        else:
            _add_cap(imp, "盘面影响总表 · 影响权重图谱",
                     "盘面因素按决定力分层 —— 决定 / 修正 / 取象 / 刻度 · 编号逐项对照")


# ---------------------------------------------------------------- 分歧并列

def _splits(soup):
    for sp in list(soup.select(".sw-splits")):
        h = sp.find_previous(["h2", "h3"])
        ht = txt(h) if h is not None else ""
        if "能否寻回" in ht:
            _add_cap(sp, "三术并列 · 能否寻回",
                     "小六壬 / 六爻 / 金口诀 —— 各判什么、依据是什么，下接本报告取谁")
        elif "被盗" in ht:
            _add_cap(sp, "三术并列 · 被盗与否",
                     "小六壬无涉 / 六爻非偷自失 / 金口诀有贼动信号 —— 下接本报告取谁")
        elif "方位" in ht:
            _add_cap(sp, "三术并列 · 方位",
                     "坤方（西南）/ 东与东南 / 酉西 —— 下接本报告取谁")
        else:
            _add_cap(sp, "三术并列 · 分歧对照",
                     "各术判什么、依据是什么 —— 不强行归一")
        for card in sp.select(".sw-sp"):
            vd = card.select_one(".sw-sp-verdict")
            vcls = (vd.get("class") or []) if vd is not None else []
            vp = txt(vd) if vd is not None else ""
            if "ji" in vcls:
                tone = "ji"
            elif "xiong" in vcls:
                tone = "xiong"
            elif "贼动" in vp or "凶" in vp or "暗昧" in vp:
                tone = "xiong"
            elif "非偷" in vp or "自失" in vp:
                tone = "ji"
            else:
                tone = "mid"
            _add_cls(card, tone)


def _clash(soup):
    for cl in list(soup.select(".sw-clash")):
        _add_cap(cl, "盘面自相矛盾 · 六爻盘内部两处",
                 "评分与分段推理 · 用神断语编译吉凶双命中 —— 两值并列，各写本报告取谁")
        for i, item in enumerate(cl.select(".sw-cl"), 1):
            item["data-sw-no"] = f"{i:02d}"


# ---------------------------------------------------------------- 多维五件套

def _dims(soup):
    for h in soup.find_all("h3"):
        num, rest, _plain = _h3_info(h)
        if not re.match(r"^4\.\d+$", num):
            continue
        nxt = _next_tag(h)
        if nxt is None or "verdict-card" not in (nxt.get("class") or []):
            continue
        card = nxt
        name = re.split(r"[\s（(]", rest.strip())[0] if rest.strip() else ""
        _add_cls(card, "sw-dim")
        card["data-sw-no"] = num
        if card.select_one(".sw-dim-head") is None:
            head = soup_of(
                f'<div class="sw-dim-head"><span class="sw-dim-no">{esc(num)}</span>'
                f'<b>{esc(name)}</b><em>维度 · 五件齐</em></div>')
            if head is not None:
                card.insert(0, head)
        for p in card.select(".vc-body .source-p.point"):
            lab = txt(p.select_one(".p-label"))
            if "依据" in lab:
                _add_cls(p, "sw-pt-ev")
            elif "术语" in lab:
                _add_cls(p, "sw-pt-term")
            elif "落到" in lab:
                _add_cls(p, "sw-pt-you")
            elif "反例" in lab:
                _add_cls(p, "sw-pt-neg")


# ---------------------------------------------------------------- 评级精讲

def _rating(hs):
    h = hs.get("5.1")
    p = _next_tag(h)
    if p is None or "source-p" not in (p.get("class") or []):
        return
    raw = inner(p)
    plain = txt(p)
    m = re.search(r"综合评级[：:]\s*([^（(]+?)\s*[（(]([^）)]+)[）)]", plain)
    grade = m.group(1).strip() if m else ""
    score = m.group(2).strip() if m else ""
    seal = ""
    if grade:
        sm = re.match(r"(\d+(?:\.\d+)?)\s*/\s*(\d+)", score)
        sc_html = (f'{esc(sm.group(1))}<span>/{esc(sm.group(2))}</span>'
                   if sm else esc(score))
        seal = (f'<div class="sw-rating-seal"><i>综合评级</i>'
                f'<b>{esc(grade)}</b><em>{sc_html}</em></div>')
        sub = f"失物寻人专项评分 · 七级制 · 综合评级：{grade}（{score}）"
    else:
        sub = "失物寻人专项评分 · 七级制"
    new = soup_of(
        '<div class="sw-rating"><div class="sw-cap"><b>一句话评级</b>'
        f'<span>{esc(sub)}</span></div>'
        f'<div class="sw-rating-main">{seal}'
        f'<div class="sw-rating-text">{raw}</div></div></div>')
    if new is not None:
        p.replace_with(new)


def _scores(hs):
    h = hs.get("5.2")
    box = _next_tag(h)
    if box is None:
        return
    sc = box.select_one("div.fs-scores") if "tb" in (box.get("class") or []) else None
    if sc is None and "fs-scores" in (box.get("class") or []):
        sc = box
    if sc is None:
        return
    _rename_classes(sc, {
        "fs-scores": "sw-scores",
        "fs-srow": "sw-srow",
        "fs-sh": "sw-sh",
        "fs-snum": "sw-snum",
        "fs-strack": "sw-strack",
        "fs-snote": "sw-snote",
    })
    rows = sc.select(".sw-srow")
    total_txt = ""
    for i, row in enumerate(rows):
        numtxt = txt(row.select_one(".sw-snum"))
        if i == len(rows) - 1:
            _add_cls(row, "total")
            total_txt = numtxt
            continue
        m = re.match(r"(\d+(?:\.\d+)?)\s*/\s*(\d+)", numtxt)
        pct = (float(m.group(1)) / float(m.group(2))) if m and float(m.group(2)) else 0.0
        if pct >= 0.5:
            _add_cls(row, "hi")
        elif pct >= 0.3:
            _add_cls(row, "mid")
        else:
            _add_cls(row, "low")
    sub = (f"失物寻人专项六维评分 · 满分 100 · 合计 {total_txt} —— 逐项刻度与依据"
           if total_txt else "失物寻人专项六维评分 —— 逐项刻度与依据")
    _add_cap(sc, "逐项打分 · 六维合计", sub)


def _why_not(hs):
    cfg = [
        ("5.3", "sw-why-not up", "上探不成立 · 为什么不是中上（65+）",
         "中上档通常要满足的条件 → 本盘一条都不满足"),
        ("5.4", "sw-why-not down", "下探托底 · 为什么不是下平（30–40）",
         "托底的三个信号还在 → 本盘不至于落到下平"),
    ]
    for num, cls, title, sub in cfg:
        p = _next_tag(hs.get(num))
        if p is None or "source-p" not in (p.get("class") or []):
            continue
        new = soup_of(
            f'<div class="{cls}"><div class="sw-cap"><b>{esc(title)}</b>'
            f'<span>{esc(sub)}</span></div><div class="sw-wn-body"></div></div>')
        if new is None:
            continue
        p.insert_before(new)
        body = new.select_one(".sw-wn-body")
        if body is not None:
            body.append(p.extract())


def _ladder(hs):
    h = hs.get("5.5")
    box = _next_tag(h)
    if box is None:
        return
    bands = box.select_one("div.at-bands") if "tb" in (box.get("class") or []) else None
    if bands is None and "at-bands" in (box.get("class") or []):
        bands = box
    if bands is None:
        return
    _rename_classes(bands, {
        "at-bands": "sw-ladder",
        "at-band": "sw-band",
        "at-band-band": "sw-band-band",
        "at-band-crit": "sw-band-crit",
        "at-band-cur": "sw-band-cur",
    })
    cur_names = [txt(b.find("b")) for b in bands.select(".sw-band.current")]
    cur_score = ""
    for b in bands.select(".sw-band.current"):
        mcur = re.search(r"(\d+)", txt(b.select_one(".sw-band-cur")))
        if mcur:
            cur_score = mcur.group(1)
    if cur_names:
        lead = (f"本盘 {cur_score} 落「{cur_names[0]}」" if cur_score
                else f"本盘落「{cur_names[0]}」")
        sub = f"七档标尺 · {lead} —— 上上至下下逐档对照"
    else:
        sub = "七档标尺：上上 / 上吉 / 中上 / 中平 / 中下 / 下平 / 下下"
    _add_cap(bands, "七级定位 · 档位标尺", sub)


# ---------------------------------------------------------------- 趋吉避凶

def _total(hs):
    p = _next_tag(hs.get("7.1"))
    if p is None or "source-p" not in (p.get("class") or []):
        return
    new = soup_of(
        '<div class="sw-total"><div class="sw-cap"><b>一句话总断 · 结论先行</b>'
        '<span>先给能直接拿去用的一句话 —— 方位 · 时限 · 方法</span></div>'
        '<div class="sw-total-body"></div></div>')
    if new is None:
        return
    p.insert_before(new)
    body = new.select_one(".sw-total-body")
    if body is not None:
        body.append(p.extract())


def _actions(hs):
    h = hs.get("7.2")
    box = _next_tag(h)
    if box is None:
        return
    act = box.select_one("div.at-actions") if "tb" in (box.get("class") or []) else None
    if act is None and "at-actions" in (box.get("class") or []):
        act = box
    if act is None:
        return
    _rename_classes(act, {
        "at-actions": "sw-actions",
        "ata-item": "sw-act",
        "ata-k": "sw-act-no",
        "ata-b": "sw-act-b",
        "ata-main": "sw-act-main",
        "ata-why": "sw-act-why",
    })
    items = act.select(".sw-act")
    for i, a in enumerate(items, 1):
        if i > 4:
            _add_cls(a, "later")
    _add_cap(act, f"行动清单 · 按优先级 {len(items)} 步",
             "前四条立刻做，后两条为找不到时的后手 —— 每条附「据」")


def _h3_new(num, title, sub=""):
    s = (f'<h3 class="source-sub"><span class="h3-plate"><span class="h3-n">{esc(num)}</span>'
         f'<span class="h3-t">{esc(title)}</span></span>')
    if sub:
        s += f'<span class="h3-s">{esc(sub)}</span>'
    s += '</h3>'
    return soup_of(s)


def _split_action(html):
    """把行动句拆成 标题 / 正文（只切分，不改写原文）。"""
    html = (html or "").strip()
    if "——" in html:
        a, b = html.split("——", 1)
        return a.strip(), b.strip()
    if "（" in html:
        i = html.index("（")
        return html[:i].strip(), html[i:].strip()
    if "；" in html:
        i = html.index("；")
        return html[:i].strip(), html[i + 1:].strip()
    return html, ""


def _why_text(el):
    if el is None:
        return ""
    return re.sub(r'^\s*<i>\s*据\s*</i>\s*', '', inner(el)).strip()


def _lucky_chapter(soup):
    """金标四件套：7.1 趋吉盘 / 7.2 避凶盘 / 7.3 白话总结 / 7.4 今日可行的一小步。"""
    h2 = None
    for cand in soup.find_all("h2"):
        if "趋吉避凶" in txt(cand):
            h2 = cand
            break
    if h2 is None:
        return
    nodes = []
    s = h2.find_next_sibling()
    while s is not None and s.name != "h2":
        nodes.append(s)
        s = s.find_next_sibling()

    total = next((n for n in nodes if n.name == "div"
                  and "sw-total" in (n.get("class") or [])), None)
    act_box = next((n for n in nodes if n.name == "div"
                    and "sw-actions" in (n.get("class") or [])), None)
    avoid_box = next((n for n in nodes if n.name == "div"
                      and "sw-avoid" in (n.get("class") or [])), None)

    # —— 原 7.1 一句话总断 → 白话总结 lead ——
    lead = ""
    if total is not None:
        p = total.select_one(".sw-total-body p") or total.select_one(".sw-total-body")
        if p is not None:
            lead = inner(p)

    # —— 原 7.2 行动清单 → 7.1 趋吉盘 items + 7.4 一小步原文 ——
    ji_items = []
    first_step = ""
    if act_box is not None:
        for a in act_box.select(".sw-act"):
            main_el = a.select_one(".sw-act-main")
            main_html = inner(main_el) if main_el is not None else ""
            title, body = _split_action(main_html)
            why = _why_text(a.select_one(".sw-act-why"))
            note = f"据：{why}" if why else ""
            if not first_step and main_html:
                t_plain = re.sub(r"</?b>", "", title).strip()
                tail = ("——" + body) if body else ""
                if not tail.rstrip().endswith(("。", "！", "？")):
                    tail += "。"
                if why:
                    tail += "（据：" + re.sub(r"</?b>", "", why) + "）"
                first_step = f'<div class="step-line"><b>{t_plain}</b>{tail}</div>'
            if title or body:
                ji_items.append({"title": title, "body": body, "note": note})

    # —— 原 7.3 绝对别做的事 → 7.2 避凶盘 items ——
    bi_items = []
    if avoid_box is not None:
        for av in avoid_box.select(".sw-av"):
            k = av.select_one(".sw-av-k")
            if k is not None:
                tg = k.select_one(".sw-av-tag")
                if tg is not None:
                    tg.decompose()
            title = inner(k) if k is not None else ""
            v = av.select_one(".sw-av-v")
            body = inner(v) if v is not None else ""
            if title or body:
                bi_items.append({"title": title, "body": body, "note": ""})

    # —— 7.3 白话总结：只聚合已有 一句话总断 + 结论总结 原文句子，不编造 ——
    sum_items = []
    fv = soup.select_one(".final-verdict")
    if fv is not None:
        parts = {}
        for part in fv.select(".fv-part"):
            h_el = part.select_one(".fv-h")
            parts[txt(h_el) if h_el is not None else ""] = part
        p_keys = parts.get("再往下看，关键在这几处")
        if p_keys is not None:
            lis = [inner(li) for li in p_keys.select("li") if txt(li)]
            if lis:
                sum_items.append("<br>".join(lis))
        p_how = parts.get("整件事怎么走到现在")
        if p_how is not None:
            ft = p_how.select_one(".fv-t")
            if ft is not None and txt(ft):
                sum_items.append(inner(ft))
        p_time = parts.get("时间上的观察点")
        if p_time is not None:
            lis = [inner(li) for li in p_time.select("li") if txt(li)]
            if lis:
                sum_items.append("<br>".join(lis))
    if not lead:
        fvm = soup.select_one(".final-verdict .fv-main")
        if fvm is not None:
            lead = inner(fvm)

    anchor = next((n for n in nodes if n.name == "h3"), None) or total or act_box or avoid_box
    if anchor is None:
        return

    new_nodes = [_h3_new("7.1", "趋吉", "按优先级六步 · 前四条立刻做，后两条为找不到时的后手")]
    if ji_items:
        bn = soup_of(board_html("sw-actions", "ji", "趋吉",
                                "按优先级六步 · 前四条立刻做，后两条为后手", ji_items))
        if bn is not None:
            new_nodes.append(bn)
    new_nodes.append(_h3_new("7.2", "避凶", f"共 {len(bi_items)} 条红线 · 做了反而更难找"))
    if bi_items:
        bn = soup_of(board_html("sw-avoid", "bi", "避凶",
                                f"共 {len(bi_items)} 条红线 · 做了反而更难找", bi_items))
        if bn is not None:
            new_nodes.append(bn)
    if lead or sum_items:
        sec = soup_of(summary_html("7.3", lead, sum_items))
        if sec is not None:
            _add_cls(sec, "sw-total")
            new_nodes.append(sec)
    new_nodes.append(_h3_new("7.4", "今日可行的一小步"))
    if first_step:
        st = soup_of(first_step)
        if st is not None:
            new_nodes.append(st)

    for n in new_nodes:
        anchor.insert_before(n)
    for n in nodes:
        if n.name == "h3" or n is total or n is act_box or n is avoid_box:
            n.decompose()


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


def _avoid(soup):
    for led in list(soup.select(".art-ledger")):
        classes = led.get("class") or []
        items = _ledger_items(led)
        if not items:
            continue
        rows = []
        for tone, no, tag, title, body in items:
            tg = f'<em class="sw-av-tag">{esc(tag)}</em>' if tag else ""
            row_cls = "sw-av" + ((" " + tone) if tone else "")
            rows.append(
                f'<article class="{row_cls}"><span class="sw-av-no">{esc(no)}</span>'
                f'<b class="sw-av-k">{tg}{esc(title)}</b>'
                f'<p class="sw-av-v">{body}</p></article>')
        if "art-ledger--conditions" in classes:
            title, sub = ("绝对别做的事 · 避忌清单",
                          f"共 {len(rows)} 条红线 —— 做了反而更难找")
        else:
            title, sub = ("条文卷宗 · 逐条对照",
                          f"共 {len(rows)} 条 —— 逐条保留原文与落点")
        new = soup_of(
            '<div class="sw-avoid"></div>')
        if new is None:
            continue
        _add_cap(new, title, sub)
        for piece in frag("".join(rows)):
            new.append(piece)
        led.replace_with(new)


# ---------------------------------------------------------------- 应期 / 边界

def _forecast(soup):
    for p in list(soup.select("p.art-no-forecast")):
        raw = inner(p)
        main, note = raw, ""
        m = re.match(r"^\s*(.*?)（([^（）]*)）\s*$", raw, re.S)
        if m and m.group(1).strip():
            main = m.group(1).strip()
            note = m.group(2).strip()
        note_html = f'<p class="sw-fc-note">{note}</p>' if note else ""
        new = soup_of(
            '<div class="sw-forecast"><div class="sw-cap">'
            '<b>应期刻度 · 本术未给刻度</b>'
            '<span>应期是观察刻度、不是承诺日期 —— 到点只核对信号</span></div>'
            '<div class="sw-fc-body">'
            '<div class="sw-fc-rail"><b>期</b><span>观察刻度</span></div>'
            f'<div class="sw-fc-main"><p class="sw-fc-p">{main}</p>{note_html}'
            '<div class="sw-fc-meter" aria-hidden="true"></div></div></div></div>')
        if new is not None:
            p.replace_with(new)


def _bound(soup):
    """H2 风险边界 → 金标 verdict-card.art-vc-plain（根类保留 sw-bound）+ art-note-line 免责。"""
    hs = None
    for h in soup.find_all("h2"):
        if "边界" in txt(h):
            hs = h
            break
    if hs is None:
        return
    t_el = hs.select_one(".h2-t")
    if t_el is not None:
        t_el.string = "风险边界"
    else:
        hs.string = "风险边界"
    hid = hs.get("id")
    if hid:
        a = soup.select_one(f'.art-toc a[href="#{hid}"] .art-toc-t')
        if a is not None:
            a.string = "风险边界"

    sibs = []
    s = hs.find_next_sibling()
    while s is not None and s.name != "h2":
        sibs.append(s)
        s = s.find_next_sibling()
    if not sibs:
        return

    disclaimer = ""
    foot = soup.select_one(".end-note footer")
    if foot is not None:
        m = re.search(r"以上内容属传统术数文化研习.*", txt(foot))
        if m:
            disclaimer = esc(m.group(0))

    evs = []
    for n in sibs:
        cls = n.get("class") or []
        if n.name == "p" and "ev" in cls:
            evs.append(inner(n))
        elif n.name == "div" and "sw-bound" in cls:
            for p in n.select(".sw-bd-p"):
                evs.append(inner(p))
        elif n.name == "article" and "verdict-card" in cls:
            box = n.select_one(".vc-body") or n
            for p in box.find_all("p", recursive=False):
                lab = p.select_one(".p-label")
                labt = txt(lab) if lab is not None else ""
                if lab is not None:
                    lab.extract()
                evs.append((labt, inner(p)))
    entries = []
    for i, e in enumerate(evs):
        if isinstance(e, tuple):
            lab, text = e
            if lab:
                entries.append({"label": lab, "text": text,
                                "key": "landing" if i == 0 else "default"})
            else:
                entries.append({"text": text})
        elif i == 0:
            entries.append({"label": "本盘边界", "text": e, "key": "landing"})
        else:
            entries.append({"text": e})
    if not entries:
        return

    old_nodes = []
    for n in sibs:
        cls = n.get("class") or []
        if (n.name == "p" and "ev" in cls) or \
                (n.name == "div" and "sw-bound" in cls) or \
                (n.name == "article" and "verdict-card" in cls) or \
                (n.name == "blockquote" and "art-note-line" in cls):
            old_nodes.append(n)
    anchor = old_nodes[0] if old_nodes else sibs[0]
    for node in frag(risk_html(entries, root_cls="sw-bound",
                               disclaimer=disclaimer, head="逐句落到本盘")):
        if getattr(node, "name", None):
            anchor.insert_before(node)
    for n in old_nodes:
        n.decompose()


# ---------------------------------------------------------------- 收尾

def _gloss(soup):
    for g in list(soup.select("div.at-gloss")):
        _add_cap(g, "术语小抄 · 六亲定位",
                 "六亲取用 · 本盘对应爻位 —— 先认爻，再取用神")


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
            return any(c.startswith(("sw-", "at-", "art-", "fs-"))
                       for c in cls)

        if all(_ok(k) for k in kids):
            for k in list(kids):
                if "tbl-cap" in (k.get("class") or []):
                    k.decompose()
                    continue
                tb.insert_before(k.extract())
            tb.decompose()


def polish(soup):
    """失物寻人 v2：专属图鉴统一题头与重排，接管 fs-scores / at-bands / at-actions /
    zw-impact / art-ledger / art-no-forecast / ev / div.tb 旧壳。"""
    if soup is None:
        return soup
    _pan(soup)
    _panels(soup)
    _impacts(soup)
    _splits(soup)
    _clash(soup)
    _dims(soup)
    hs = _h3_map(soup)
    _rating(hs)
    _scores(hs)
    _why_not(hs)
    _ladder(hs)
    _total(hs)
    _actions(hs)
    _avoid(soup)
    _unwrap_tb(soup)
    _lucky_chapter(soup)
    _forecast(soup)
    _bound(soup)
    _gloss(soup)
    _unwrap_tb(soup)
    return soup


# ===== v3 典藏重设计（2026-12-20）：三术盘图重做（九宫寻物盘 / 六爻卦象盘 / 四位立盘）+ 墨印题头 =====
_SW_V3_SEAL = {
    "sw-orbit": "轨", "sw-gua": "卦", "sw-jk": "位", "sw-impact": "表",
    "sw-splits": "歧", "sw-clash": "撞", "sw-dim": "维", "sw-rating": "评",
    "sw-scores": "分", "sw-why-not": "辨", "sw-ladder": "阶", "sw-total": "断",
    "sw-actions": "趋", "sw-avoid": "避", "sw-forecast": "期", "sw-bound": "界",
    "sw-legend": "读", "sw-gloss": "词",
}
_SW_WX_TONE = (("木", "mu"), ("火", "huo"), ("土", "tu"), ("金", "jin"), ("水", "shui"))
_SW_QIN = (("妻财", "ochre"), ("财", "ochre"), ("官鬼", "cin"), ("鬼", "cin"),
           ("子孙", "jade"), ("父母", "blue"), ("兄弟", "ink"))


def _sw_v3_caps(soup):
    for el in list(soup.select(".sw-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _SW_V3_SEAL:
                    seal = _SW_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "寻"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _sw_foot_items(fig):
    foot = [txt(x) for x in fig.select(".pan-foot span") if txt(x)]
    read = next((re.sub(r"^\s*读法\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*读法\s*[：:]", x)), "")
    sym = next((re.sub(r"^\s*符号\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*符号\s*[：:]", x)), "")
    rest = [x for x in foot if x not in (read, sym)]
    return read, sym, rest


def _sw_v3_fw(soup):
    fig = soup.select_one("figure.pan-card.sw-pan-fw")
    if fig is None or fig.get("data-sww3") == "1":
        return
    cells = fig.select(".fw-grid .fw-cell")
    if len(cells) < 9:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "寻物盘"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    cell_html = []
    for c in cells:
        name = txt(c)
        cls = c.get("class") or []
        if "mid" in cls:
            cell_html.append(f'<div class="swv-cell swv-cell--mid"><b>中</b><span>中宫</span></div>')
        elif "on" in cls:
            cell_html.append(
                f'<div class="swv-cell swv-cell--on"><em class="swv-cpin">落</em>'
                f'<b>{esc(name)}</b><span>主方位</span></div>')
        else:
            cell_html.append(f'<div class="swv-cell"><b>{esc(name)}</b></div>')

    steps = []
    for i, st in enumerate(fig.select(".fw-step")):
        k = txt(st.find("i"))
        p = txt(st.find("b"))
        mk = txt(st.find("em"))
        main = " main" if "main" in (st.get("class") or []) else ""
        steps.append(
            f'<div class="swv-step{main}"><span class="swv-stno">0{i + 1}</span>'
            f'<i>{esc(k)}</i><b>{esc(p)}</b><em>{esc(mk)}</em></div>')
    info_rows = []
    for sp in fig.select(".fw-info span"):
        for p in re.split(r"\s+(?=[\u4e00-\u9fa5]{2,6}[：:])", txt(sp).strip()):
            m = re.match(r"^([\u4e00-\u9fa5]{2,6})[：:]\s*(.*)$", p.strip())
            if m:
                info_rows.append((m.group(1), m.group(2)))
    info_html = "".join(
        f'<div class="swv-irow"><i>{esc(k)}</i><b>{esc(v)}</b></div>' for k, v in info_rows)

    read, sym, _rest = _sw_foot_items(fig)
    foot_items = []
    if read:
        foot_items.append(("读法", read))
    if sym:
        foot_items.append(("符号", sym))
    foot_items.append(("落宫", "月 → 日 → 时 三宫顺数，末位落宫为主方位"))

    new = soup_of(
        '<figure class="pan-card pn-fangwei sw-pan sw-pan-fw swv-pan swv-fw" data-sww3="1">'
        f'<figcaption class="pan-cap sw-cap xv-cap"><b>{xv_seal("盘", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        '<div class="swv-fw-body"><div class="swv-compass">'
        '<span class="swv-dir swv-dir--n">南</span><span class="swv-dir swv-dir--s">北</span>'
        '<span class="swv-dir swv-dir--w">西</span><span class="swv-dir swv-dir--e">东</span>'
        f'<div class="swv-grid">{"".join(cell_html)}</div></div>'
        '<aside class="swv-fw-side">'
        f'<div class="swv-chain">{"".join(steps)}</div>'
        + (f'<div class="swv-info">{info_html}</div>' if info_html else "")
        + '</aside></div>' + xv_foot(foot_items) + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _sw_v3_yao(soup):
    fig = soup.select_one("figure.pan-card.sw-pan-yao")
    if fig is None or fig.get("data-sww3") == "1":
        return
    rows = fig.select(".yao-row")
    if not rows:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "六爻卦象"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    m = re.search(r"·\s*(.+)$", title)
    gname = (m.group(1).strip() if m else title)
    hex_lines, led_rows = [], []
    for r in rows:
        pos = txt(r.select_one(".yao-pos"))
        glyph = r.select_one(".yao-glyph")
        solid = glyph is not None and "solid" in (glyph.get("class") or [])
        lq = txt(r.select_one(".yao-lq"))
        shen = txt(r.select_one(".yao-shen"))
        mks = [txt(x) for x in r.select(".yao-mk") if txt(x)]
        tone = "ink"
        for key, val in _SW_QIN:
            if lq.startswith(key):
                tone = val
                break
        rcls = r.get("class") or []
        is_shi = "shiy" in rcls
        bar_html = ('<span class="swv-bar"><b></b></span>' if solid
                    else '<span class="swv-bar swv-bar--broken"><b></b><b></b></span>')
        pin = next((x for x in mks if x in ("世", "应")), "")
        hex_lines.append(
            f'<div class="swv-hline{" swv-hsolid" if solid else " swv-hbroken"}{" swv-shiy" if is_shi else ""}">'
            f'<span class="swv-hpos">{esc(pos)}</span>'
            + ('<span class="swv-hbar"><b></b></span>' if solid
               else '<span class="swv-hbar swv-hbar--broken"><b></b><b></b></span>')
            + (f'<em class="swv-hpin{" ying" if pin == "应" else ""}">{esc(pin)}</em>' if pin else "")
            + '</div>')
        mk_html = "".join(
            f'<em class="swv-mk{(" cin" if x in ("破", "冲", "空") else (" ying" if x == "应" else (" shi" if x == "世" else "")))}">{esc(x)}</em>'
            for x in mks)
        led_rows.append(
            f'<div class="swv-row{" swv-shiy" if is_shi else ""}">'
            f'<span class="swv-pos">{esc(pos)}</span>{bar_html}'
            f'<span class="swv-lq swv-lq--{tone}">{esc(lq)}</span>'
            f'<span class="swv-shen">{esc(shen)}</span>'
            f'<span class="swv-mks">{mk_html}</span></div>')
    # 图脚要点取前两条（卦体 / 月建日辰）
    _read, _sym, rest = _sw_foot_items(fig)
    foot_items = []
    if rest:
        foot_items.append(("卦体", rest[0]))
    if len(rest) > 1:
        foot_items.append(("月日", rest[1]))
    foot_items.append(("用神", rest[-1] if rest else "世应标于卦画右侧"))
    while len(foot_items) < 3:
        foot_items.append(("读法", "自上而下：上爻 → 初爻 · 左卦画右账册"))

    new = soup_of(
        '<figure class="pan-card pn-yao6 sw-pan sw-pan-yao swv-pan swv-yao" data-sww3="1">'
        f'<figcaption class="pan-cap sw-cap xv-cap"><b>{xv_seal("卦", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        '<div class="swv-y-body"><div class="swv-y-board">'
        f'<div class="swv-y-bname"><span>本卦</span><b>{esc(gname)}</b></div>'
        f'<div class="swv-y-hex">{"".join(hex_lines)}</div></div>'
        '<div class="swv-y-ledger">'
        '<div class="swv-y-head"><span>爻位</span><span>卦画</span><span>六亲 · 干支</span>'
        '<span>六神</span><span>标记</span></div>'
        f'{"".join(led_rows)}</div></div>' + xv_foot(foot_items[:3]) + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _sw_v3_jk(soup):
    fig = soup.select_one("figure.pan-card.sw-pan-jk")
    if fig is None or fig.get("data-sww3") == "1":
        return
    rows = fig.select(".f4-row")
    if not rows:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "四位盘"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    pos_html = []
    for r in rows:
        k = txt(r.select_one(".f4-k"))
        v = txt(r.select_one(".f4-v"))
        meta = txt(r.select_one(".f4-m"))
        wx = next((tone for ch, tone in _SW_WX_TONE if ch in meta), "ink")
        seal_ch = k[:1] or "位"
        pos_html.append(
            f'<div class="swv-jk-cell swv-wx--{wx}">'
            f'<span class="swv-jk-k"><i class="xv-seal xv-seal--line">{esc(seal_ch)}</i><b>{esc(k)}</b></span>'
            f'<b class="swv-jk-v">{esc(v)}</b><em class="swv-jk-m">{esc(meta)}</em></div>')
    note_html = []
    for n in fig.select(".jk-note"):
        t = txt(n)
        if not t:
            continue
        key = "key" in (n.get("class") or [])
        note_html.append(
            f'<div class="swv-jk-note{" key" if key else ""}">'
            + ('<em class="swv-jk-mark">要</em>' if key else '<i class="swv-jk-dot"></i>')
            + f'<p>{esc(t)}</p></div>')
    read, sym, rest = _sw_foot_items(fig)
    foot_items = []
    if rest:
        foot_items.append(("起课", rest[0]))
    if len(rest) > 1:
        foot_items.append(("月将", rest[1]))
    if read:
        foot_items.append(("读法", read))
    elif sym:
        foot_items.append(("符号", sym))
    while len(foot_items) < 3:
        foot_items.append(("四位", "地分 → 将神 → 贵神 → 人元"))

    new = soup_of(
        '<figure class="pan-card pn-four pn-jinkou sw-pan sw-pan-jk swv-pan swv-jk" data-sww3="1">'
        f'<figcaption class="pan-cap sw-cap xv-cap"><b>{xv_seal("位", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        '<div class="swv-jk-body">'
        f'<div class="swv-jk-board">{"".join(pos_html)}</div>'
        '<aside class="swv-jk-side">'
        '<div class="swv-jk-sh"><b>五位判断 · 生克断</b><span>五动命中的为核心信号</span></div>'
        f'<div class="swv-jk-notes">{"".join(note_html)}</div></aside></div>'
        + xv_foot(foot_items[:3]) + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _sw_v3(soup):
    _sw_v3_fw(soup)
    _sw_v3_yao(soup)
    _sw_v3_jk(soup)
    _sw_v3_caps(soup)


_sw_v3_prev_polish = polish


def polish(soup):
    _sw_v3_prev_polish(soup)
    _sw_v3(soup)
    return soup


CSS_SW_V3 = r"""
/* ===== 16 失物寻人 v3 典藏重设计：九宫寻物盘 / 六爻卦象盘 / 四位立盘 ===== */
body figure.pan-card.swv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body figure.pan-card.swv-pan .pan-foot{display:none!important}
/* —— 九宫寻物盘 —— */
body .swv-fw-body{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;gap:0!important;
  align-items:stretch!important;border-bottom:.5pt solid var(--line2)!important}
body .swv-compass{display:grid!important;grid-template-columns:7mm auto 7mm!important;grid-template-rows:6mm auto 6mm!important;
  align-items:center!important;justify-items:center!important;gap:0!important;padding:4mm 4.4mm!important;
  background:#FCFBF8!important}
body .swv-dir{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:800!important;
  color:var(--muted)!important;letter-spacing:.08em!important;line-height:1!important}
body .swv-dir--n{grid-area:1/2!important}
body .swv-dir--s{grid-area:3/2!important}
body .swv-dir--w{grid-area:2/1!important}
body .swv-dir--e{grid-area:2/3!important}
body .swv-grid{grid-area:2/2!important;display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;width:76mm!important;background:var(--line2)!important;border:.6pt solid var(--ink)!important;overflow:hidden!important}
body .swv-cell{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;
  justify-content:center!important;gap:.6mm!important;min-height:20mm!important;padding:1.6mm 1mm!important;
  background:#fff!important;text-align:center!important}
body .swv-cell b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:800!important;
  line-height:1.1!important;color:var(--ink)!important;letter-spacing:.04em!important}
body .swv-cell span{font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.4!important}
body .swv-cell--mid{background:#FCFBF8!important}
body .swv-cell--mid b{font-size:11pt!important;color:var(--muted)!important}
body .swv-cell--on{background:#FFF9F1!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .swv-cell--on b{color:var(--fox-deep)!important;font-size:19pt!important}
body .swv-cpin{position:absolute!important;right:1.2mm!important;top:1.2mm!important;
  display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:5.4mm!important;height:5.4mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:7pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;
  background:var(--fox-deep)!important;transform:rotate(-3deg)!important}
body .swv-fw-side{min-width:0!important;display:flex!important;flex-direction:column!important;
  border-left:.5pt solid var(--line2)!important;background:#fff!important}
body .swv-chain{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:4mm!important;
  padding:3.4mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .swv-step{position:relative!important;display:flex!important;flex-direction:column!important;align-items:flex-start!important;
  gap:.6mm!important;min-width:0!important;padding:2mm 2.2mm!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1.8pt solid var(--line2)!important}
body .swv-step:not(:last-child)::after{content:"→"!important;position:absolute!important;right:-3.6mm!important;top:50%!important;
  transform:translateY(-50%)!important;font-family:var(--serif)!important;font-size:8pt!important;color:var(--faint)!important}
body .swv-step.main{border-top-color:var(--fox-deep)!important;background:#FFFBF5!important}
body .swv-stno{font-family:var(--num)!important;font-size:6pt!important;font-weight:700!important;
  letter-spacing:.08em!important;color:var(--faint)!important;line-height:1.3!important}
body .swv-step i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.4!important}
body .swv-step b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:800!important;
  color:var(--ink)!important;line-height:1.35!important}
body .swv-step.main b{color:var(--fox-deep)!important}
body .swv-step em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:700!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .swv-info{display:flex!important;flex-direction:column!important;flex:1 1 auto!important}
body .swv-irow{display:grid!important;grid-template-columns:18mm minmax(0,1fr)!important;align-items:baseline!important;
  gap:2mm!important;padding:2.2mm 4mm!important;border-bottom:.5pt solid var(--line)!important}
body .swv-irow:last-child{border-bottom:0!important}
body .swv-irow i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.12em!important;color:var(--muted)!important;line-height:1.6!important}
body .swv-irow b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
  color:var(--ink2)!important;line-height:1.65!important;overflow-wrap:anywhere!important}
/* —— 六爻卦象盘 —— */
body .swv-y-body{display:grid!important;grid-template-columns:56mm minmax(0,1fr)!important;gap:0!important;
  align-items:stretch!important;border-bottom:.5pt solid var(--line2)!important}
body .swv-y-board{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;
  gap:3mm!important;min-width:0!important;padding:4.4mm 3.4mm!important;background:#FCFBF8!important;
  border-right:.5pt solid var(--line2)!important}
body .swv-y-bname{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.8mm!important;text-align:center!important}
body .swv-y-bname span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.24em!important;text-indent:.24em!important;color:var(--muted)!important;line-height:1.4!important}
body .swv-y-bname b{font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:800!important;
  letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.35!important}
body .swv-y-hex{display:flex!important;flex-direction:column!important;gap:2.2mm!important;width:100%!important}
body .swv-hline{display:flex!important;align-items:center!important;gap:1.8mm!important;min-height:3.8mm!important}
body .swv-hpos{flex:0 0 10mm!important;font-family:var(--sans)!important;font-size:5.8pt!important;
  font-weight:800!important;letter-spacing:.02em!important;color:var(--muted)!important;text-align:right!important}
body .swv-hbar{flex:1 1 auto!important;display:flex!important;gap:4mm!important;height:2.6mm!important}
body .swv-hbar b{display:block!important;flex:1 1 0!important;height:100%!important;background:var(--ink)!important}
body .swv-hline.swv-shiy .swv-hbar b{background:var(--fox-deep)!important}
body .swv-hpin{flex:0 0 5mm!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:5mm!important;height:5mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:6.8pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;background:var(--fox-deep)!important}
body .swv-hpin.ying{background:var(--jade-deep)!important}
body .swv-y-ledger{display:flex!important;flex-direction:column!important;min-width:0!important;background:#fff!important}
body .swv-y-head,body .swv-row{display:grid!important;grid-template-columns:13mm 19mm minmax(0,1fr) 20mm 25mm!important;
  align-items:center!important;gap:0 2.2mm!important;min-width:0!important;padding:0 3.6mm!important}
body .swv-y-head{padding-top:2.4mm!important;padding-bottom:1.8mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line2)!important}
body .swv-y-head span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--muted)!important;line-height:1.4!important}
body .swv-row{flex:1 1 0!important;border-bottom:.5pt solid var(--line)!important;padding-top:1.8mm!important;padding-bottom:1.8mm!important}
body .swv-row:last-child{border-bottom:0!important}
body .swv-row.swv-shiy{background:#FFFCF7!important;box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .swv-pos{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;color:var(--muted)!important}
body .swv-row.swv-shiy .swv-pos{color:var(--fox-deep)!important}
body .swv-bar{display:flex!important;gap:3.2mm!important;height:2.2mm!important;width:16mm!important}
body .swv-bar b{display:block!important;flex:1 1 0!important;height:100%!important;background:var(--ink)!important}
body .swv-lq{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.5!important}
body .swv-lq--ochre{color:var(--ochre)!important}
body .swv-lq--cin{color:var(--cinnabar)!important}
body .swv-lq--jade{color:var(--jade-deep)!important}
body .swv-lq--blue{color:var(--blue)!important}
body .swv-shen{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;color:var(--ink2)!important}
body .swv-mks{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;justify-content:flex-end!important}
body .swv-mk{font-style:normal!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
  min-width:4.6mm!important;height:4.6mm!important;padding:0 1mm!important;font-family:var(--serif)!important;
  font-size:6.6pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;background:var(--ink)!important}
body .swv-mk.shi{background:var(--fox-deep)!important}
body .swv-mk.ying{background:var(--jade-deep)!important}
body .swv-mk.cin{background:var(--cinnabar)!important}
/* —— 四位立盘 —— */
body .swv-jk-body{display:grid!important;grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr)!important;gap:0!important;
  align-items:stretch!important;border-bottom:.5pt solid var(--line2)!important}
body .swv-jk-board{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important;padding:0!important}
body .swv-jk-cell{display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:1mm!important;
  min-width:0!important;padding:3mm 3.6mm!important;background:#fff!important;border-top:1.8pt solid var(--line2)!important}
body .swv-jk-k{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .swv-jk-k b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .swv-jk-v{font-family:var(--serif)!important;font-size:20pt!important;font-weight:800!important;
  line-height:1.15!important;color:var(--ink)!important;letter-spacing:.04em!important}
body .swv-jk-m{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
  font-weight:800!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.4!important}
body .swv-wx--mu .swv-jk-v{color:var(--wx-mu-c,var(--jade-deep))!important}
body .swv-wx--mu{border-top-color:var(--wx-mu-c,var(--jade-deep))!important}
body .swv-wx--huo .swv-jk-v{color:var(--wx-huo-c,var(--cinnabar))!important}
body .swv-wx--huo{border-top-color:var(--wx-huo-c,var(--cinnabar))!important}
body .swv-wx--tu .swv-jk-v{color:var(--wx-tu-c,var(--ochre))!important}
body .swv-wx--tu{border-top-color:var(--wx-tu-c,var(--ochre))!important}
body .swv-wx--jin .swv-jk-v{color:var(--wx-jin-c,var(--ink))!important}
body .swv-wx--jin{border-top-color:var(--wx-jin-c,var(--ink))!important}
body .swv-wx--shui .swv-jk-v{color:var(--wx-shui-c,var(--blue))!important}
body .swv-wx--shui{border-top-color:var(--wx-shui-c,var(--blue))!important}
body .swv-jk-side{min-width:0!important;display:flex!important;flex-direction:column!important;
  border-left:.5pt solid var(--line2)!important;background:#fff!important}
body .swv-jk-sh{display:flex!important;flex-direction:column!important;gap:.7mm!important;
  padding:2.8mm 3.8mm 2.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .swv-jk-sh b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important;
  letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .swv-jk-sh span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
  color:var(--muted)!important;line-height:1.5!important}
body .swv-jk-notes{display:flex!important;flex-direction:column!important;flex:1 1 auto!important}
body .swv-jk-note{display:grid!important;grid-template-columns:5mm minmax(0,1fr)!important;align-items:start!important;
  gap:1.8mm!important;padding:2mm 3.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .swv-jk-note:last-child{border-bottom:0!important}
body .swv-jk-note.key{background:#FFFCF7!important;box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .swv-jk-dot{display:inline-block!important;width:1.5mm!important;height:1.5mm!important;margin-top:1.5mm!important;background:var(--line2)!important}
body .swv-jk-mark{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:4.8mm!important;height:4.8mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:6.6pt!important;font-weight:800!important;color:#fff!important;background:var(--fox-deep)!important;line-height:1!important}
body .swv-jk-note p{margin:0!important;font-family:var(--serif)!important;font-size:8.2pt!important;
  font-weight:600!important;line-height:1.66!important;color:var(--ink2)!important}
body .swv-jk-note.key p{color:var(--ink)!important;font-weight:700!important}
@media (max-width:860px){
  body .swv-fw-body,body .swv-jk-body,body .swv-y-body{grid-template-columns:1fr!important}
  body .swv-fw-side,body .swv-jk-side,body .swv-y-board{border-left:0!important;border-right:0!important;
    border-bottom:.5pt solid var(--line2)!important}
  body .swv-grid{width:auto!important;max-width:92mm!important}
  body .swv-compass{justify-content:center!important}
  body .swv-chain{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:2mm!important}
  body .swv-step::after{display:none!important}
  body .swv-y-head{display:none!important}
  body .swv-row{grid-template-columns:12mm 18mm minmax(0,1fr) 18mm!important;row-gap:1mm!important;padding:2.2mm 3.6mm!important}
  body .swv-mks{grid-column:4!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
@media (max-width:520px){
  body .swv-chain{grid-template-columns:1fr!important}
  body .swv-jk-board{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_SW_V3


# ===== v4 典藏册页（2026-12-22）：维度卷页 / 三术合议牌 / 定级横匾 / 七阶阶尺 =====

def _sw_v4_dims_css_hook(soup):
    """给 4.x 维度卷页补 data 标记（供 CSS 左右分栏）。"""
    for el in soup.select(".sw-dim"):
        if el.get("data-sww4") != "1":
            el["data-sww4"] = "1"


def _sw_v4_splits(soup):
    """3.x 三术合议牌：每术补 01–03 序号。"""
    for box in soup.select(".sw-splits"):
        if box.get("data-sww4") == "1":
            continue
        for i, sp in enumerate(box.select(".sw-sp"), 1):
            sp["class"] = list(sp.get("class") or []) + ["sw4-sp"]
            header = sp.find("header")
            if header is not None and header.select_one(".sw4-no") is None:
                header.insert(0, soup_of(f'<span class="sw4-no">{i:02d}</span>'))
        box["data-sww4"] = "1"


def _sw_v4_ladder(soup):
    """5.5 七级定位：给七阶补阶梯序（步高递增）。"""
    for box in soup.select(".sw-ladder"):
        if box.get("data-sww4") == "1":
            continue
        for i, band in enumerate(box.select(".sw-band"), 1):
            band["data-step"] = str(i)
        box["data-sww4"] = "1"


def _sw_v4_jinkou(soup):
    """1.3 金口诀：五动/生克与断案账前补小节题签（典藏册页·动象判词/断案账）。"""
    for box in soup.select(".sw-jk"):
        if box.get("data-sww4") == "1":
            continue
        for cls, title, sub in (
                ("sw-dongs", "动象判词", "五动 / 生克 · 核心以狐橙实线标出，凶象朱砂"),
                ("sw-jkf", "断案账", "用爻 · 旺相 · 事类 —— 标签 / 判词 / 说明")):
            sec = box.select_one("." + cls)
            if sec is None or box.select_one(".sw4-sub--" + cls) is not None:
                continue
            head = soup_of(
                f'<div class="sw4-sub sw4-sub--{cls}"><b>{title}</b><span>{sub}</span></div>')
            if head is not None:
                sec.insert_before(head)
        box["data-sww4"] = "1"


def _sw_v4(soup):
    if soup is None:
        return soup
    xv4_activate(soup, "shiwu")
    _sw_v4_dims_css_hook(soup)
    _sw_v4_splits(soup)
    _sw_v4_ladder(soup)
    _sw_v4_jinkou(soup)
    xv4_mark(soup, [
        ".sw-orbit", ".sw-gua", ".sw-jk", ".sw-impact", ".sw-splits",
        ".sw-clash", ".sw-rating", ".sw-scores", ".sw-why-not", ".sw-ladder",
        ".sw-forecast", ".sw-legend", ".sw-gloss",
    ], "xv4-panel")
    xv4_caps(soup, ".sw-cap")
    xv4_points(soup)
    return soup


_sw_v4_prev_polish = polish


def polish(soup):
    _sw_v4_prev_polish(soup)
    _sw_v4(soup)
    return soup


CSS_SW_V4 = r"""
/* ===== 16 失物寻人 v4 典藏册页：维度卷页 / 三术合议牌 / 定级横匾 / 七阶阶尺 ===== */
body[data-xv4="1"] .sw-orbit,body[data-xv4="1"] .sw-gua,body[data-xv4="1"] .sw-jk,
body[data-xv4="1"] .sw-impact,body[data-xv4="1"] .sw-splits,body[data-xv4="1"] .sw-clash,
body[data-xv4="1"] .sw-rating,body[data-xv4="1"] .sw-scores,body[data-xv4="1"] .sw-why-not,
body[data-xv4="1"] .sw-ladder,body[data-xv4="1"] .sw-forecast{background:#fff!important}
/* 发丝格面板保留 var(--line) 间隙底色（子卡白底） */
body[data-xv4="1"] .sw-splits,body[data-xv4="1"] .sw-clash,body[data-xv4="1"] .sw-ladder{background:var(--line)!important}

/* —— 1.x 盘图后的读法/图例/说明：大字号回收 —— */
body[data-xv4="1"] .sw-orbit .sw-cap,body[data-xv4="1"] .sw-gua .sw-cap,
body[data-xv4="1"] .sw-jk .sw-cap{padding:2.6mm 4mm 2.2mm!important}
body[data-xv4="1"] .sw-impact .sw-cap,body[data-xv4="1"] .sw-splits .sw-cap,
body[data-xv4="1"] .sw-clash .sw-cap,body[data-xv4="1"] .sw-rating .sw-cap,
body[data-xv4="1"] .sw-scores .sw-cap,body[data-xv4="1"] .sw-why-not .sw-cap,
body[data-xv4="1"] .sw-ladder .sw-cap,body[data-xv4="1"] .sw-forecast .sw-cap{
  grid-column:1/-1!important;padding:2.6mm 4mm 2.2mm!important}

/* —— 3.x 三术合议牌（sw-splits）：01–03 序 + 语义顶线 + 判语 —— */
body[data-xv4="1"] .sw-splits{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body[data-xv4="1"] .sw-splits .sw-sp{padding:3.4mm 3.8mm 3.2mm!important;background:#fff!important;
  box-shadow:inset 0 2pt 0 var(--line2)!important;border:0!important}
body[data-xv4="1"] .sw-splits .sw-sp.ji{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body[data-xv4="1"] .sw-splits .sw-sp.xiong{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body[data-xv4="1"] .sw-splits .sw-sp.mid{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body[data-xv4="1"] .sw-splits .sw-sp header{display:flex!important;align-items:baseline!important;
  gap:2mm!important;padding:0 0 1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw4-no{font-family:var(--num)!important;font-size:6.8pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.6!important}
body[data-xv4="1"] .sw-splits .sw-sp header b{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-splits .sw-sp header b::before{content:none!important;display:none!important}
body[data-xv4="1"] .sw-splits .sw-sp-verdict{padding:2.2mm 0 1.8mm!important;font-family:var(--serif)!important;
  font-size:12.8pt!important;font-weight:800!important;line-height:1.5!important;text-wrap:balance!important}
body[data-xv4="1"] .sw-splits .sw-sp-why{margin:auto 0 0!important;padding-top:1.6mm!important;
  border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
  font-size:7.8pt!important;line-height:1.74!important;color:var(--muted)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sw-splits + .verdict-card,body[data-xv4="1"] .sw-splits ~ .verdict-card{
  margin:3.6mm 0 6mm!important}

/* —— 3.4 排盘口径矛盾（sw-clash）：双卡对勘 + 本报告裁定 —— */
body[data-xv4="1"] .sw-clash{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body[data-xv4="1"] .sw-clash .sw-cl{padding:3.4mm 3.8mm!important;background:#fff!important;
  box-shadow:inset 0 2pt 0 var(--ochre)!important}
body[data-xv4="1"] .sw-clash .sw-cl header b{font-size:10.4pt!important;letter-spacing:.04em!important}
body[data-xv4="1"] .sw-clash .sw-cl header em{font-size:5.6pt!important;padding:.15mm 1.4mm!important}
body[data-xv4="1"] .sw-clash .sw-cl-two{margin:2mm 0 0!important;padding:2.2mm 2.8mm!important;
  background:#FCFBF8!important;border-left:1.4pt solid var(--ochre)!important;
  font-family:var(--serif)!important;font-size:8pt!important;line-height:1.76!important}
body[data-xv4="1"] .sw-clash .sw-cl-fix{margin:2mm 0 0!important;padding:0 0 0 3mm!important;
  border-left:1.8pt solid var(--fox-deep)!important;font-family:var(--serif)!important;
  font-size:8.3pt!important;line-height:1.8!important;text-wrap:pretty!important}

/* —— 4.x 六维五件套 → 维度卷页（左轨序号 + 竖题，右栏结论 + 判词账） —— */
body[data-xv4="1"] .sw-dim{display:grid!important;grid-template-columns:25mm minmax(0,1fr)!important;
  grid-template-areas:"head vchead" "head vcbody"!important;margin:4mm 0 6mm!important;padding:0!important;
  background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;
  border-bottom:.5pt solid var(--line2)!important;border-radius:0!important;box-shadow:none!important;
  overflow:hidden!important}
body[data-xv4="1"] .sw-dim .sw-dim-head{grid-area:head!important;display:flex!important;flex-direction:column!important;
  align-items:flex-start!important;justify-content:flex-start!important;gap:1.8mm!important;
  padding:3.4mm 2.6mm!important;background:#FCFBF8!important;border:0!important;
  border-right:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-dim .sw-dim-no{font-family:var(--num)!important;font-size:8.4pt!important;
  font-weight:700!important;letter-spacing:.06em!important;color:var(--fox-deep)!important;line-height:1!important}
body[data-xv4="1"] .sw-dim .sw-dim-head b{font-family:var(--serif)!important;font-size:11.6pt!important;
  font-weight:800!important;letter-spacing:.08em!important;line-height:1.5!important;
  color:var(--ink)!important;text-wrap:balance!important}
body[data-xv4="1"] .sw-dim .sw-dim-head em{margin:auto 0 0!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--faint)!important;line-height:1.6!important;text-align:left!important}
body[data-xv4="1"] .sw-dim .vc-head{grid-area:vchead!important;display:flex!important;
  flex-direction:column!important;gap:1mm!important;padding:3.2mm 4mm 2.6mm!important;
  background:#FFFCF7!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-dim .vc-head > span{font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body[data-xv4="1"] .sw-dim .vc-head .vc-conclusion{margin:0!important;font-family:var(--serif)!important;
  font-size:10.6pt!important;font-weight:800!important;line-height:1.78!important;
  color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sw-dim .vc-body{grid-area:vcbody!important;padding:0!important;background:#fff!important}
body[data-xv4="1"] .sw-dim .source-p.point.xv4-pt{grid-template-columns:26mm minmax(0,1fr)!important}
body[data-xv4="1"] .sw-dim .vc-body .source-p.point{padding:0!important;font-size:8.4pt!important}
body[data-xv4="1"] .sw-dim .vc-body .source-p.point.xv4-pt > .p-label{padding:2.2mm 2.4mm 2.2mm 2.6mm!important;
  font-size:8pt!important}
body[data-xv4="1"] .sw-dim .vc-body .source-p.point.xv4-pt > .xv4-pk{padding:2.2mm 0 2.2mm 3.8mm!important;
  font-size:8.4pt!important;line-height:1.82!important}
body[data-xv4="1"] .sw-dim .sw-pt-neg{background:transparent!important;border-left:0!important;padding-left:0!important}

/* —— 5.1 一句话评级 → 定级横匾 —— */
body[data-xv4="1"] .sw-rating-main{grid-template-columns:40mm minmax(0,1fr)!important}
body[data-xv4="1"] .sw-rating-seal{padding:3mm 4mm!important;background:#FCFBF8!important;
  border-right:.5pt solid var(--line)!important;gap:.8mm!important}
body[data-xv4="1"] .sw-rating-seal i{font-size:6pt!important;letter-spacing:.2em!important}
body[data-xv4="1"] .sw-rating-seal b{font-size:24pt!important;letter-spacing:.08em!important;line-height:1.05!important}
body[data-xv4="1"] .sw-rating-seal em{font-size:14pt!important}
body[data-xv4="1"] .sw-rating-text{padding:3.4mm 4.4mm!important;font-size:8.8pt!important;
  line-height:1.92!important;text-wrap:pretty!important;display:flex!important;align-items:center!important}

/* —— 5.2 分项评分 → 分值账册 —— */
body[data-xv4="1"] .sw-scores{counter-reset:swsc!important}
body[data-xv4="1"] .sw-srow{padding:2.8mm 4mm!important;counter-increment:swsc!important}
body[data-xv4="1"] .sw-sword,body[data-xv4="1"] .sw-sh b{font-family:var(--serif)!important;font-size:10pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-sh{display:flex!important;align-items:baseline!important;gap:2mm!important}
body[data-xv4="1"] .sw-sh>span:first-child::before{content:counter(swsc,decimal-leading-zero)!important;
  margin-right:2mm!important;font-family:var(--num)!important;font-size:6.8pt!important;
  color:var(--faint)!important;letter-spacing:.04em!important}
body[data-xv4="1"] .sw-snum{font-size:11.6pt!important}
body[data-xv4="1"] .sw-strack{height:1.8mm!important;margin:1.4mm 0 1mm!important;background:var(--paper-deep)!important}
body[data-xv4="1"] .sw-snote{font-family:var(--serif)!important;font-size:7.8pt!important;
  line-height:1.74!important;color:var(--muted)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sw-srow.total{background:#FFFCF7!important;box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}

/* —— 5.3/5.4 差在哪：判语账 —— */
body[data-xv4="1"] .sw-why-not .sw-wn-body{padding:3mm 4mm 3.2mm!important;font-family:var(--serif)!important;
  font-size:8.6pt!important;line-height:1.88!important}

/* 5.5 七级定位 / 应期刻度：v4.2 重设计统一在文件末尾定义 */

/* —— 风险边界 / 白话总结字号回收 —— */
body[data-xv4="1"] .sw-total .bh-lead{font-size:8.8pt!important;line-height:1.9!important;text-wrap:pretty!important}

@media (max-width:860px){
  body[data-xv4="1"] .sw-splits{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sw-clash{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sw-dim{grid-template-columns:1fr!important;
    grid-template-areas:"head" "vchead" "vcbody"!important}
  body[data-xv4="1"] .sw-dim .sw-dim-head{flex-direction:row!important;align-items:baseline!important;
    flex-wrap:wrap!important;gap:1.6mm 3mm!important;border-right:0!important;
    border-bottom:.5pt solid var(--line)!important;padding:3mm 4mm!important}
  body[data-xv4="1"] .sw-dim .sw-dim-head em{margin:0 0 0 auto!important}
  body[data-xv4="1"] .sw-dim .source-p.point.xv4-pt{grid-template-columns:26mm minmax(0,1fr)!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .sw-dim .source-p.point.xv4-pt{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sw-rating-main{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sw-rating-seal{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
}

/* ===== v4.2 典藏册页修订②（2026-12-22）：金口诀式盘 / 动象账 / 断案账 · 七阶标尺 · 应期刻度牌 ===== */

/* —— 1.3 金口诀面板：四位式盘（主名 + 属性签 + 位注）→ 动象判词账 → 断案账 —— */
body[data-xv4="1"] .sw-jk{margin:5mm 0 6.4mm!important;background:#fff!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body[data-xv4="1"] .sw-jk .sw-cap{padding:2.8mm 4.2mm 2.4mm!important;background:#fff!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-jk .sw-four{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
  gap:0!important;margin:0!important;background:#fff!important}
body[data-xv4="1"] .sw-jk .sw-four-c{position:relative!important;display:flex!important;
  flex-direction:column!important;align-items:flex-start!important;justify-content:flex-start!important;
  min-height:32mm!important;padding:4.4mm 4mm 3.8mm!important;background:#fff!important;
  border:0!important;border-right:.5pt solid var(--line)!important;border-radius:0!important;
  box-shadow:none!important;min-width:0!important}
body[data-xv4="1"] .sw-jk .sw-four-c:last-child{border-right:0!important}
body[data-xv4="1"] .sw-jk .sw-four-c > i{display:inline-flex!important;align-items:center!important;
  gap:1.5mm!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.2pt!important;font-weight:800!important;letter-spacing:.22em!important;
  line-height:1.4!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-jk .sw-four-c > i::before{content:""!important;flex:0 0 auto!important;
  width:1.3mm!important;height:1.3mm!important;background:var(--line2)!important}
body[data-xv4="1"] .sw-jk .sw-four-c.core > i::before{background:var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-four-c.xiong > i::before{background:var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-four-main{margin:2.4mm 0 1.6mm!important;font-family:var(--serif)!important;
  font-size:21pt!important;font-weight:800!important;line-height:1.12!important;
  letter-spacing:.06em!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-jk .sw-four-c.core .sw-four-main{color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-four-c.xiong .sw-four-main{color:var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-four-meta{display:inline-block!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:700!important;
  letter-spacing:.06em!important;line-height:1.7!important;color:var(--ink2)!important;
  padding:.1mm 1.5mm!important;background:var(--paper-deep)!important}
body[data-xv4="1"] .sw-jk .sw-four-meta:empty{display:none!important}
body[data-xv4="1"] .sw-jk .sw-four-meta.sw-meta--ji{background:#EAF5EF!important;color:var(--jade-deep)!important}
body[data-xv4="1"] .sw-jk .sw-four-meta.sw-meta--xiong{background:#FBEFED!important;color:var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-four-note{margin:auto 0 0!important;padding-top:2.2mm!important;
  font-family:var(--sans)!important;font-size:6.9pt!important;font-weight:600!important;
  line-height:1.6!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-jk .sw-four-c.core{background:#FFFCF7!important;
  box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-four-c.xiong{box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}

/* 小节题签：动象判词 / 断案账 */
body[data-xv4="1"] .sw-jk .sw4-sub{display:flex!important;align-items:baseline!important;
  justify-content:space-between!important;gap:1.2mm 5mm!important;flex-wrap:wrap!important;
  padding:2.8mm 4.2mm 2.3mm!important;background:#FCFBF8!important;
  border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-jk .sw4-sub b{font-family:var(--serif)!important;font-size:9.4pt!important;
  font-weight:800!important;letter-spacing:.18em!important;color:var(--ink)!important;line-height:1.5!important}
body[data-xv4="1"] .sw-jk .sw4-sub b::before{content:""!important;display:inline-block!important;
  width:1.5mm!important;height:1.5mm!important;margin-right:1.8mm!important;
  background:var(--fox-deep)!important;vertical-align:.1em!important}
body[data-xv4="1"] .sw-jk .sw4-sub span{font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;line-height:1.5!important}

/* 动象判词：编号 / 类目 / 关系 / 释义 四栏账 */
body[data-xv4="1"] .sw-jk .sw-dongs{counter-reset:swdong!important;display:flex!important;
  flex-direction:column!important;gap:0!important;background:#fff!important}
body[data-xv4="1"] .sw-jk .sw-dong{position:relative!important;display:grid!important;
  grid-template-columns:8mm 26mm minmax(0,1.02fr) minmax(0,1.24fr)!important;
  align-items:baseline!important;gap:0 3.4mm!important;min-width:0!important;
  padding:3.6mm 4.2mm 3.6mm 4.4mm!important;background:#fff!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important;box-shadow:none!important;
  border-radius:0!important;counter-increment:swdong!important}
body[data-xv4="1"] .sw-jk .sw-dong:last-child{border-bottom:0!important}
body[data-xv4="1"] .sw-jk .sw-dong::before{content:counter(swdong,decimal-leading-zero)!important;
  grid-column:1!important;grid-row:1!important;font-family:var(--num)!important;font-size:9.4pt!important;
  font-weight:700!important;letter-spacing:.02em!important;line-height:1.7!important;color:var(--faint)!important}
body[data-xv4="1"] .sw-jk .sw-dong.core::before{color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-dong.xiong::before{color:var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-dong > i{grid-column:2!important;grid-row:1!important;
  display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:1.2mm!important;
  font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:800!important;letter-spacing:.1em!important;line-height:1.8!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-jk .sw-dong.core > i{color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-dong.xiong > i{color:var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw4-core-tag{font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.2pt!important;font-weight:800!important;letter-spacing:.12em!important;
  line-height:1.5!important;color:#fff!important;background:var(--fox-deep)!important;
  padding:.15mm 1.2mm!important;white-space:nowrap!important}
body[data-xv4="1"] .sw-jk .sw-dong > b{grid-column:3!important;grid-row:1!important;
  font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
  line-height:1.66!important;color:var(--ink)!important;min-width:0!important}
body[data-xv4="1"] .sw-jk .sw-dong.xiong > b{color:var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-dong > p{grid-column:4!important;grid-row:1!important;margin:0!important;
  padding-left:3.8mm!important;border-left:.5pt solid var(--line)!important;min-width:0!important;
  font-family:var(--serif)!important;font-size:8.1pt!important;line-height:1.76!important;color:var(--ink2)!important;
  text-wrap:pretty!important}
body[data-xv4="1"] .sw-jk .sw-dong.core{background:#FFFCF7!important;box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-dong.xiong{box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-dong:not(.core):not(.xiong){box-shadow:inset 2.4pt 0 0 var(--line2)!important}

/* 断案账：序号 + 标签 / 判词 / 说明 三栏账（去掉留空格） */
body[data-xv4="1"] .sw-jk .sw-jkf{counter-reset:swdan!important;display:flex!important;
  flex-direction:column!important;gap:0!important;background:#fff!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile{display:grid!important;
  grid-template-columns:30mm minmax(0,1.04fr) minmax(0,1.2fr)!important;
  align-items:baseline!important;gap:0 3.8mm!important;min-width:0!important;
  padding:3.3mm 4.2mm!important;background:#fff!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;box-shadow:none!important;border-radius:0!important;
  counter-increment:swdan!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile:last-child{border-bottom:0!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile i{font-style:normal!important;
  font-family:var(--sans)!important;font-size:6.3pt!important;font-weight:800!important;
  letter-spacing:.13em!important;line-height:1.85!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile i::before{content:counter(swdan,decimal-leading-zero)!important;
  margin-right:2mm!important;font-family:var(--num)!important;font-size:6.4pt!important;
  font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile b{margin:0!important;
  font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
  line-height:1.66!important;color:var(--ink)!important;min-width:0!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile p{margin:0!important;padding-left:3.8mm!important;
  border-left:.5pt solid var(--line)!important;min-width:0!important;
  font-family:var(--serif)!important;font-size:8pt!important;line-height:1.74!important;
  color:var(--muted)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile.tone-x{background:#FFFCFB!important;
  box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile.tone-x b{color:var(--cinnabar)!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile.tone-f{box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile.tone-f b{color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile.use{background:#FFFCF7!important;
  box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}

/* —— 1.4 盘面影响总表：权重封面 + 决定力索引账 —— */
body[data-xv4="1"] .sw-impact{margin:5mm 0 6.6mm!important;background:#fff!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body[data-xv4="1"] .sw-impact .sw-cap{padding:2.8mm 4.2mm 2.4mm!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-impact .sw-imp-spec{display:grid!important;
  grid-template-columns:minmax(0,1fr) 64mm!important;
  grid-template-areas:"top bar" "top legend"!important;
  gap:2.4mm 6mm!important;padding:4.2mm 4.6mm 4mm!important;
  background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-imp-top{grid-area:top!important;display:flex!important;flex-direction:column!important;
  align-items:flex-start!important;justify-content:center!important;gap:1.2mm!important}
body[data-xv4="1"] .sw-imp-top b{font-family:var(--serif)!important;font-size:14pt!important;
  font-weight:800!important;letter-spacing:.1em!important;line-height:1.35!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-imp-top span{font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:700!important;letter-spacing:.08em!important;line-height:1.6!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-imp-bar{grid-area:bar!important;align-self:end!important;
  height:2.4mm!important;gap:1.6mm!important;background:var(--line)!important}
body[data-xv4="1"] .sw-imp-legend{grid-area:legend!important;display:flex!important;
  justify-content:flex-end!important;align-items:baseline!important;gap:5mm!important;
  font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-imp-legend b{font-family:var(--num)!important;font-size:11pt!important;
  font-weight:700!important;line-height:1!important;color:var(--ink)!important;margin-left:1.2mm!important}
body[data-xv4="1"] .sw-imp-group{display:flex!important;flex-direction:column!important;background:#fff!important}
body[data-xv4="1"] .sw-imp-group + .sw-imp-group{border-top:1pt solid var(--ink)!important}
body[data-xv4="1"] .sw-imp-gh{display:flex!important;align-items:baseline!important;gap:1.6mm!important;
  padding:3mm 4.4mm 2.2mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-imp-gh b{font-family:var(--serif)!important;font-size:10.6pt!important;
  font-weight:800!important;letter-spacing:.16em!important;line-height:1.5!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-imp-gh b::before{content:""!important;display:inline-block!important;
  width:1.4mm!important;height:1.4mm!important;margin-right:1.8mm!important;
  background:var(--ink)!important;vertical-align:.12em!important}
body[data-xv4="1"] .sw-imp-gh span{font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body[data-xv4="1"] .sw-imp-grid{display:flex!important;flex-direction:column!important;
  gap:0!important;background:#fff!important}
body[data-xv4="1"] .sw-imp-card{position:relative!important;display:grid!important;
  grid-template-columns:13mm 34mm minmax(0,1.02fr) minmax(0,1.16fr)!important;
  align-items:baseline!important;gap:0 3.6mm!important;flex:none!important;width:100%!important;
  min-width:0!important;padding:2.9mm 4.4mm!important;background:#fff!important;
  border:0!important;border-bottom:.5pt solid var(--line2)!important;border-radius:0!important;
  box-shadow:none!important}
body[data-xv4="1"] .sw-imp-card:last-child{border-bottom:0!important}
body[data-xv4="1"] .sw-imp-card:nth-child(even){background:#FDFCF9!important}
body[data-xv4="1"] .sw-imp-card.foxt{box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body[data-xv4="1"] .sw-imp-card.jade{box-shadow:inset 2.2pt 0 0 var(--jade-deep)!important}
body[data-xv4="1"] .sw-imp-card.blue{box-shadow:inset 2.2pt 0 0 var(--blue)!important}
body[data-xv4="1"] .sw-imp-card.mute{box-shadow:inset 2.2pt 0 0 var(--line2)!important}
body[data-xv4="1"] .sw-imp-card > header{display:flex!important;flex-direction:column!important;
  align-items:flex-start!important;gap:.8mm!important;padding:0!important}
body[data-xv4="1"] .sw-imp-no{font-family:var(--num)!important;font-size:10.2pt!important;
  font-weight:700!important;letter-spacing:.02em!important;line-height:1.35!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-imp-card.jade .sw-imp-no{color:var(--jade-deep)!important}
body[data-xv4="1"] .sw-imp-card.blue .sw-imp-no{color:var(--blue)!important}
body[data-xv4="1"] .sw-imp-card.mute .sw-imp-no{color:var(--faint)!important}
body[data-xv4="1"] .sw-imp-tag{font-family:var(--sans)!important;font-size:5.4pt!important;
  font-weight:800!important;letter-spacing:.1em!important;padding:0!important;border:0!important;
  background:none!important;line-height:1.3!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-imp-card.foxt .sw-imp-tag{color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-imp-card.jade .sw-imp-tag{color:var(--jade-deep)!important}
body[data-xv4="1"] .sw-imp-card.blue .sw-imp-tag{color:var(--blue)!important}
body[data-xv4="1"] .sw-imp-card h5{margin:0!important;padding:0!important;
  font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
  letter-spacing:.02em!important;line-height:1.58!important;color:var(--ink)!important;
  background:none!important;border:0!important;min-width:0!important}
body[data-xv4="1"] .sw-imp-val{font-family:var(--serif)!important;font-size:8.2pt!important;
  font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important;min-width:0!important}
body[data-xv4="1"] .sw-imp-desc{margin:0!important;padding:0 0 0 3.6mm!important;
  border-top:0!important;border-left:.5pt solid var(--line)!important;
  font-family:var(--serif)!important;font-size:7.7pt!important;font-weight:500!important;
  line-height:1.7!important;color:var(--muted)!important;min-width:0!important;text-wrap:pretty!important}

/* —— 5.5 七级定位：开放刻度标尺（序号 / 档名 / 分带 / 底部刻度轨 + 现位狐橙） —— */
body[data-xv4="1"] .sw-ladder{counter-reset:swband!important;display:grid!important;
  grid-template-columns:repeat(7,minmax(0,1fr))!important;gap:0!important;align-items:stretch!important;
  background:#fff!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;margin:5mm 0 6.6mm!important}
body[data-xv4="1"] .sw-ladder .sw-cap{grid-column:1/-1!important;padding:2.8mm 4.2mm 2.4mm!important;
  background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-ladder .sw-band{position:relative!important;display:flex!important;
  flex-direction:column!important;align-items:flex-start!important;justify-content:flex-start!important;
  gap:1.1mm!important;min-width:0!important;min-height:25mm!important;
  padding:5mm 3.8mm 7.4mm!important;background:#fff!important;border:0!important;
  border-right:.5pt solid var(--line)!important;border-radius:0!important;box-shadow:none!important;
  counter-increment:swband!important}
body[data-xv4="1"] .sw-ladder .sw-band:last-child{border-right:0!important;
  border-bottom-right-radius:0!important}
body[data-xv4="1"] .sw-ladder .sw-band::before{content:counter(swband,decimal-leading-zero)!important;
  font-family:var(--num)!important;font-size:6.4pt!important;font-weight:700!important;
  letter-spacing:.08em!important;line-height:1!important;color:var(--faint)!important;
  margin-bottom:1.2mm!important}
body[data-xv4="1"] .sw-ladder .sw-band::after{content:""!important;position:absolute!important;
  left:0!important;right:1px!important;bottom:0!important;height:2.4mm!important;
  background:var(--line)!important;border-radius:0!important}
body[data-xv4="1"] .sw-ladder .sw-band:last-child::after{right:0!important}
body[data-xv4="1"] .sw-ladder .sw-band b{margin:0!important;font-family:var(--serif)!important;
  font-size:16.4pt!important;font-weight:800!important;letter-spacing:.08em!important;
  line-height:1.2!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-ladder .sw-band-band{font-family:var(--num)!important;font-size:7.6pt!important;
  font-weight:700!important;letter-spacing:.04em!important;line-height:1.45!important;color:var(--muted)!important}
body[data-xv4="1"] .sw-ladder .sw-band-crit{margin-top:.8mm!important;font-family:var(--serif)!important;
  font-size:7.2pt!important;font-weight:600!important;line-height:1.64!important;
  color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sw-ladder .sw-band-crit:empty{display:none!important}
body[data-xv4="1"] .sw-ladder .sw-band-crit b{font-size:7.2pt!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-ladder .sw-band-cur{margin-top:auto!important;padding:.25mm 1.6mm!important;
  border:0!important;background:var(--paper-deep)!important;font-family:var(--sans)!important;
  font-size:5.6pt!important;font-weight:800!important;letter-spacing:.12em!important;
  line-height:1.7!important;color:var(--ink2)!important;white-space:nowrap!important;font-style:normal!important}
body[data-xv4="1"] .sw-ladder .sw-band.current{background:#FFFCF7!important;
  box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body[data-xv4="1"] .sw-ladder .sw-band.current::before{color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-ladder .sw-band.current::after{background:var(--fox-deep)!important}
body[data-xv4="1"] .sw-ladder .sw-band.current b{color:var(--fox-deep)!important}
body[data-xv4="1"] .sw-ladder .sw-band.current .sw-band-band{color:var(--ink2)!important}
body[data-xv4="1"] .sw-ladder .sw-band.current .sw-band-crit{color:var(--ink2)!important}
body[data-xv4="1"] .sw-ladder .sw-band.current .sw-band-cur{background:var(--fox-deep)!important;color:#fff!important}

/* —— 应期刻度牌（sw-forecast）：期牌轨 + 观察刻度尺（不编造刻度） —— */
body[data-xv4="1"] .sw-forecast{margin:5mm 0 6.4mm!important;background:#fff!important;
  border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body[data-xv4="1"] .sw-forecast .sw-cap{padding:2.8mm 4.2mm 2.4mm!important;background:#fff!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-forecast .sw-cap .xv-seal{background:var(--ochre)!important}
body[data-xv4="1"] .sw-forecast .sw-fc-body{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;
  padding:0!important;background:#fff!important}
body[data-xv4="1"] .sw-forecast .sw-fc-rail{display:flex!important;flex-direction:column!important;
  align-items:center!important;justify-content:center!important;gap:1.8mm!important;
  padding:4.4mm 2mm!important;background:#FCFBF8!important;border-right:.5pt solid var(--line)!important}
body[data-xv4="1"] .sw-forecast .sw-fc-rail b{font-family:var(--serif)!important;font-size:19pt!important;
  font-weight:800!important;line-height:1!important;color:var(--ink)!important}
body[data-xv4="1"] .sw-forecast .sw-fc-rail span{writing-mode:vertical-rl!important;
  font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.34em!important;color:var(--faint)!important;line-height:1!important}
body[data-xv4="1"] .sw-forecast .sw-fc-main{display:flex!important;flex-direction:column!important;
  gap:2mm!important;padding:4.4mm 5mm 4.6mm!important;min-width:0!important}
body[data-xv4="1"] .sw-forecast .sw-fc-p{margin:0!important;font-family:var(--serif)!important;
  font-size:9.4pt!important;font-weight:700!important;line-height:1.84!important;
  color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sw-forecast .sw-fc-note{margin:0!important;padding-left:3.2mm!important;
  border-left:1.4pt solid var(--ochre)!important;font-family:var(--serif)!important;
  font-size:7.8pt!important;line-height:1.78!important;color:var(--muted)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sw-forecast .sw-fc-meter{height:3.6mm!important;margin-top:.8mm!important;
  background:repeating-linear-gradient(90deg,var(--line2) 0 .5pt,transparent .5pt 4mm) left bottom/100% 2.4mm no-repeat,
  linear-gradient(90deg,var(--line2),var(--line2)) left bottom/100% .5pt no-repeat!important}

@media (max-width:860px){
  body[data-xv4="1"] .sw-jk .sw-four{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-xv4="1"] .sw-jk .sw-four-c{min-height:0!important;padding:3.8mm 4mm 3.6mm!important;
    border-right:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important}
  body[data-xv4="1"] .sw-jk .sw-four-c:nth-child(even){border-right:0!important}
  body[data-xv4="1"] .sw-jk .sw-four-c:nth-child(n+3){border-bottom:0!important}
  body[data-xv4="1"] .sw-jk .sw-four-main{font-size:19pt!important}
  body[data-xv4="1"] .sw-jk .sw-dong{grid-template-columns:8mm minmax(0,1fr)!important;
    gap:1mm 3.2mm!important;padding:3.5mm 4mm!important}
  body[data-xv4="1"] .sw-jk .sw-dong::before{grid-column:1!important;grid-row:1/4!important;
    align-self:start!important}
  body[data-xv4="1"] .sw-jk .sw-dong > i{grid-column:2!important;grid-row:1!important;
    flex-direction:row!important;align-items:center!important;gap:2mm!important}
  body[data-xv4="1"] .sw-jk .sw-dong > b{grid-column:2!important;grid-row:2!important}
  body[data-xv4="1"] .sw-jk .sw-dong > p{grid-column:2!important;grid-row:3!important;
    margin-top:.8mm!important;padding:1.4mm 0 0!important;border-left:0!important;
    border-top:.5pt dotted var(--line2)!important}
  body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile{grid-template-columns:28mm minmax(0,1fr)!important;
    gap:.7mm 3.2mm!important;padding:3mm 4mm!important}
  body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile i{grid-column:1!important;grid-row:1!important}
  body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile b{grid-column:2!important;grid-row:1!important}
  body[data-xv4="1"] .sw-jk .sw-jkf .sw-tile p{grid-column:1/3!important;grid-row:2!important;
    margin-top:.8mm!important;padding:1.4mm 0 0!important;border-left:0!important;
    border-top:.5pt dotted var(--line2)!important}
  body[data-xv4="1"] .sw-impact .sw-imp-spec{grid-template-columns:minmax(0,1fr)!important;
    grid-template-areas:"top" "bar" "legend"!important;gap:2.6mm!important;padding:3.8mm 4mm!important}
  body[data-xv4="1"] .sw-imp-legend{justify-content:flex-start!important}
  body[data-xv4="1"] .sw-impact .sw-imp-card{grid-template-columns:12mm minmax(0,1fr)!important;
    gap:.8mm 3mm!important;padding:3.2mm 4mm!important}
  body[data-xv4="1"] .sw-impact .sw-imp-card > header{grid-column:1!important;grid-row:1/4!important}
  body[data-xv4="1"] .sw-impact .sw-imp-card h5{grid-column:2!important;grid-row:1!important}
  body[data-xv4="1"] .sw-impact .sw-imp-card .sw-imp-val{grid-column:2!important;grid-row:2!important}
  body[data-xv4="1"] .sw-impact .sw-imp-card .sw-imp-desc{grid-column:2!important;grid-row:3!important;
    margin-top:.8mm!important;padding:1.4mm 0 0!important;border-left:0!important;
    border-top:.5pt dotted var(--line2)!important}
  body[data-xv4="1"] .sw-ladder{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sw-ladder .sw-cap{grid-column:1!important}
  body[data-xv4="1"] .sw-ladder .sw-band{display:grid!important;
    grid-template-columns:13mm minmax(0,1fr) auto!important;
    grid-template-areas:"no name tag" "no range tag"!important;
    align-items:center!important;column-gap:3.4mm!important;row-gap:.3mm!important;
    min-height:0!important;padding:3.4mm 4.2mm!important;background:#fff!important;
    border-right:0!important;border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
  body[data-xv4="1"] .sw-ladder .sw-band:last-child{border-bottom:0!important}
  body[data-xv4="1"] .sw-ladder .sw-band::before{grid-area:no!important;margin:0!important;font-size:7.6pt!important}
  body[data-xv4="1"] .sw-ladder .sw-band b{grid-area:name!important;font-size:14pt!important}
  body[data-xv4="1"] .sw-ladder .sw-band-band{grid-area:range!important;font-size:7pt!important}
  body[data-xv4="1"] .sw-ladder .sw-band-crit{grid-column:2/4!important;margin:.5mm 0 0!important}
  body[data-xv4="1"] .sw-ladder .sw-band::after{content:none!important;display:none!important}
  body[data-xv4="1"] .sw-ladder .sw-band-cur{grid-area:tag!important;margin:0!important}
  body[data-xv4="1"] .sw-ladder .sw-band.current{background:#FFFCF7!important;
    box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .sw-jk .sw-four{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-xv4="1"] .sw-imp-legend{gap:3mm!important}
  body[data-xv4="1"] .sw-forecast .sw-fc-body{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sw-forecast .sw-fc-rail{flex-direction:row!important;justify-content:flex-start!important;
    border-right:0!important;border-bottom:.5pt solid var(--line)!important;padding:2.4mm 4.2mm!important}
  body[data-xv4="1"] .sw-forecast .sw-fc-rail span{writing-mode:horizontal-tb!important;letter-spacing:.24em!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V4_BASE_CSS + "\n" + CSS_SW_V4
