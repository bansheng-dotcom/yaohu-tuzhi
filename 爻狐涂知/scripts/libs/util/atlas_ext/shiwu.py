# -*- coding: utf-8 -*-
"""失物寻人 专属图鉴扩展（v2）。"""
import re

from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag)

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
            _add_cap(p, "金口诀 · 四位五动盘",
                     "人元 / 贵神 / 将神 / 地分 · 五动生克 —— 贼动（神克将）为本盘核心信号")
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
    if cur_names:
        sub = ("七档标尺 · 本盘 42 落「" + " / ".join(cur_names)
               + "」两档之间 —— 上上至下下逐档对照")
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
        new = soup_of(
            '<div class="sw-forecast"><div class="sw-cap">'
            '<b>应期刻度 · 本术未给刻度</b>'
            '<span>应期是观察刻度、不是承诺日期 —— 到点只核对信号</span></div>'
            f'<div class="sw-fc-body"><p class="sw-fc-p">{raw}</p></div></div>')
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
