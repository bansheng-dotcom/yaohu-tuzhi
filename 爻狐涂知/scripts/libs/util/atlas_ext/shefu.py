# -*- coding: utf-8 -*-
"""射覆 专属图鉴扩展（v2）。"""
import re

from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_foot,
                      V4_BASE_CSS, xv4_activate, xv4_mark, xv4_caps, xv4_points)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 15 射覆：v2 专属图鉴（仅射覆注入；统一题头 / 盘图 / 读法图例 / 三传 / 六维 / 盲区 / 影响总表 / 起例条件 / 画像牌 / 原文卷宗 / 总断 / 分带尺 / 层次精讲 / 六维一句话 / 候选剖面 / 分层 / 边界 / 分歧 / 交叉验证 / 应期交互 / 趋吉避凶 / 风险边界） ===== */

/* —— 统一题头（.sf-cap） —— */
body .sf-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:var(--paper-deep)!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .sf-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .sf-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .sf-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框（.sf-panel） —— */
body .sf-panel{margin:3mm 0 5.6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .sf-body{padding:3mm 4mm 3.6mm!important;background:var(--paper)!important}
body .sf-body>*{margin-top:0!important;margin-bottom:2.8mm!important}
body .sf-body>*:last-child{margin-bottom:0!important}

/* —— 1.1 盘图（figure.pan-card.sf-pan） —— */
body .sf-pan{margin:3mm 0 4mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important;border-radius:0!important}
body .sf-pan .sf-cap{margin:0!important;padding:2.2mm 4mm 1.6mm!important}
body .sf-pan .sx-chuans{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;padding:0!important;background:var(--line)!important;border:0!important}
body .sf-pan .sx-chuan{display:flex!important;flex-direction:column!important;gap:.6mm!important;min-width:0!important;
 padding:2.8mm 3.6mm!important;background:var(--paper)!important;border:0!important;border-radius:0!important}
body .sf-pan .sx-chuan.main{background:var(--fox-wash)!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sf-pan .sx-chuan i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important}
body .sf-pan .sx-chuan b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.25!important}
body .sf-pan .sx-chuan.main b{color:var(--fox-deep)!important}
body .sf-pan .sx-bar{display:block!important;height:1.4mm!important;background:var(--line)!important;
 border-radius:0!important;overflow:hidden!important;margin:.4mm 0 .2mm!important}
body .sf-pan .sx-bar u{display:block!important;height:100%!important;background:var(--ink2)!important;text-decoration:none!important}
body .sf-pan .sx-chuan.main .sx-bar u{background:var(--fox-deep)!important}
body .sf-pan .sx-chuan em{font-style:normal!important;font-family:var(--num)!important;font-size:6.8pt!important;
 font-weight:700!important;color:var(--muted)!important}
body .sf-pan .sx-dims{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0 4mm!important;padding:2.6mm 4mm 2mm!important;background:var(--paper)!important;
 border-top:.5pt solid var(--line)!important}
body .sf-pan .sx-dim{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;
 gap:2mm!important;align-items:baseline!important;padding:1mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
body .sf-pan .sx-dim i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .sf-pan .sx-dim b{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 color:var(--ink2)!important;line-height:1.7!important}
body .sf-pan .sx-tag{font-style:normal!important;display:inline-block!important;margin-left:1.2mm!important;
 padding:0 1.2mm!important;border:.5pt solid var(--line2)!important;border-radius:0!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;line-height:1.5!important}
body .sf-pan .sx-tag.t高{background:var(--jade-soft)!important;border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .sf-pan .sx-tag.t中{background:var(--fox-soft)!important;border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .sf-pan .sx-tag.t低{background:var(--paper-deep)!important;border-color:var(--line2)!important;color:var(--muted)!important}
body .sf-pan .sx-blind{padding:2.2mm 4mm!important;background:var(--cin-wash)!important;
 border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--cinnabar)!important}
body .sf-pan .pan-foot{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1.4mm 5mm!important;margin:0!important;padding:2.6mm 4mm!important;background:var(--paper-deep)!important;
 border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}

/* —— 1.1 读法图例三行（sf-legend / sf-lg） —— */
body .sf-legend{display:flex!important;flex-direction:column!important}
body .sf-legend .sf-cap{margin:0!important}
body .sf-lg{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .sf-lg:last-child{border-bottom:0!important;background:var(--paper-deep)!important}
body .sf-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .sf-lg-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .sf-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .sf-lg-v b{color:var(--ink)!important}

/* —— 1.2 三传天将（sf-chuans / sf-ch） —— */
body .sf-chuans,body .sf-profile,body .sf-blind,body .sf-conds,body .sf-cands,
body .sf-cert,body .sf-flow,body .sf-qs,body .sf-six{display:grid!important;gap:1px!important;background:var(--line)!important}
body .sf-chuans{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sf-profile{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .sf-blind{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sf-conds{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sf-cands{grid-template-columns:minmax(0,1fr)!important}
body .sf-cert{grid-template-columns:repeat(4,minmax(0,1fr))!important}
body .sf-flow{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sf-qs{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .sf-six{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .sf-chuans>.sf-cap,body .sf-profile>.sf-cap,body .sf-blind>.sf-cap,
body .sf-conds>.sf-cap,body .sf-cands>.sf-cap,body .sf-cert>.sf-cap,
body .sf-flow>.sf-cap,body .sf-qs>.sf-cap,body .sf-six>.sf-cap{grid-column:1/-1!important}
body .sf-chuans .sf-ch{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm!important;background:var(--paper)!important;border:0!important;
 box-shadow:inset 0 2pt 0 var(--ink)!important}
body .sf-chuans .sf-ch.main{box-shadow:inset 0 2pt 0 var(--fox-deep)!important;background:var(--fox-wash)!important}
body .sf-chuans .sf-ch header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-chuans .sf-ch header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .sf-chuans .sf-ch header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:700!important;letter-spacing:.06em!important;padding:.1mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .sf-chuans .sf-ch.main header em{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .sf-chuans .sf-ch-name{font-family:var(--serif)!important;font-size:23pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.2!important;padding:1.2mm 0 1mm!important}
body .sf-chuans .sf-ch.main .sf-ch-name{color:var(--fox-deep)!important}
body .sf-chuans .sf-ch-track{height:1.4mm!important;background:var(--line)!important;margin-bottom:1.2mm!important}
body .sf-chuans .sf-ch-track i{display:block!important;height:100%!important;background:var(--ink2)!important}
body .sf-chuans .sf-ch.main .sf-ch-track i{background:var(--fox-deep)!important}
body .sf-chuans .sf-ch-pos{margin-top:auto!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 line-height:1.68!important;color:var(--ink2)!important}
body .sf-chuans .sf-ch-pos b{color:var(--ink)!important}

/* —— 1.3 六维画像（sf-profile / sf-pg / sf-pi） —— */
body .sf-profile .sf-pg{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm!important;background:var(--paper)!important;border:0!important}
body .sf-profile .sf-pg>header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-profile .sf-pg>header b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .sf-profile .sf-pg>header span{margin-left:auto!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;color:var(--muted)!important}
body .sf-profile .sf-pi{padding:1.5mm 0 1.4mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .sf-profile .sf-pi:last-child{border-bottom:0!important}
body .sf-profile .sf-pi-top{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:1mm 2mm!important}
body .sf-profile .sf-pi-top b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .sf-profile .sf-pi-conf{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;padding:.05mm 1.1mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .sf-profile .sf-pi-conf.hi{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .sf-profile .sf-pi-conf.mid{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .sf-profile .sf-pi-w{margin-left:auto!important;font-family:var(--num)!important;font-size:6.4pt!important;
 font-weight:600!important;color:var(--faint)!important;white-space:nowrap!important}
body .sf-profile .sf-pi-track{height:1mm!important;background:var(--line)!important;margin:1.1mm 0 .8mm!important}
body .sf-profile .sf-pi-track i{display:block!important;height:100%!important;background:var(--ink2)!important}
body .sf-profile .sf-pi-src{margin:0!important;font-family:var(--serif)!important;font-size:6.8pt!important;
 line-height:1.62!important;color:var(--muted)!important}

/* —— 1.4 盲区（sf-blind / sf-bl） —— */
body .sf-blind .sf-bl{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm!important;background:var(--paper)!important;border:0!important;
 box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .sf-blind .sf-bl header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-blind .sf-bl header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;color:var(--cinnabar)!important}
body .sf-blind .sf-bl header em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;padding:.1mm 1.1mm!important;
 border:.5pt solid var(--cinnabar)!important;color:var(--cinnabar)!important;white-space:nowrap!important}
body .sf-blind .sf-bl-quote{padding:1.4mm 0 1mm!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 line-height:1.65!important;color:var(--muted)!important;overflow-wrap:anywhere!important;word-break:break-word!important}
body .sf-blind .sf-bl-use{margin:auto 0 0!important;padding-top:1.1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .sf-blind .sf-bl-use i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}

/* —— 1.6 起例条件核对（sf-conds / sf-cd） —— */
body .sf-conds .sf-cd{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm!important;background:var(--paper)!important;border:0!important;
 box-shadow:inset 0 2pt 0 var(--ink)!important}
body .sf-conds .sf-cd header{padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-conds .sf-cd header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .sf-conds .sf-cd-req{padding:1.2mm 0 1mm!important;font-family:var(--serif)!important;font-size:8.2pt!important;line-height:1.65!important;color:var(--muted)!important}
body .sf-conds .sf-cd-req i,body .sf-conds .sf-cd-now i,body .sf-conds .sf-cd-res i{display:block!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.08em!important;
 color:var(--faint)!important;margin-bottom:.2mm!important}
body .sf-conds .sf-cd-now{padding:1mm 0!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
 font-size:7.8pt!important;line-height:1.65!important;color:var(--ink)!important}
body .sf-conds .sf-cd-now b{color:var(--cinnabar)!important}
body .sf-conds .sf-cd-res{margin:auto 0 0!important;padding-top:1.1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;line-height:1.68!important;color:var(--ink)!important}
body .sf-conds .sf-cd-res b{color:var(--cinnabar)!important}

/* —— 1.5 盘面影响总表（sf-impact / sf-imp-*） —— */
body .sf-impact{display:flex!important;flex-direction:column!important}
body .sf-imp-spec{display:flex!important;flex-direction:column!important;gap:1.6mm!important;
 padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-deep)!important}
body .sf-imp-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:1mm 3mm!important;flex-wrap:wrap!important}
body .sf-imp-top b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--ink)!important}
body .sf-imp-top span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important}
body .sf-imp-bar{display:flex!important;height:2mm!important;gap:1px!important;background:var(--line)!important}
body .sf-imp-bar i{display:block!important;min-width:2mm!important;background:var(--line2)!important}
body .sf-imp-bar i.foxt{background:var(--fox-deep)!important}
body .sf-imp-bar i.jade{background:var(--jade-deep)!important}
body .sf-imp-bar i.blue{background:var(--blue)!important}
body .sf-imp-bar i.mute{background:var(--line2)!important}
body .sf-imp-legend{display:flex!important;flex-wrap:wrap!important;gap:1mm 4mm!important;
 font-size:6.4pt!important;color:var(--muted)!important}
body .sf-imp-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .sf-imp-legend span>i{display:inline-block!important;width:2mm!important;height:2mm!important;background:var(--line2)!important}
body .sf-imp-legend span.foxt>i{background:var(--fox-deep)!important}
body .sf-imp-legend span.jade>i{background:var(--jade-deep)!important}
body .sf-imp-legend span.blue>i{background:var(--blue)!important}
body .sf-imp-legend b{font-family:var(--num)!important;font-weight:700!important;color:var(--ink)!important}
body .sf-imp-group{display:flex!important;flex-direction:column!important}
body .sf-imp-group+.sf-imp-group{border-top:.5pt solid var(--line)!important}
body .sf-imp-gh{display:flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:2mm 4mm 1.6mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-deep)!important}
body .sf-imp-gh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .sf-imp-gh span{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;color:var(--faint)!important}
body .sf-imp-grid{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .sf-imp-card{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 min-width:0!important;padding:2.8mm 3.2mm!important;border:0!important;background:var(--paper)!important}
body .sf-imp-card.foxt{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sf-imp-card.jade{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .sf-imp-card.blue{box-shadow:inset 0 2pt 0 var(--blue)!important}
body .sf-imp-card.mute{box-shadow:inset 0 2pt 0 var(--line2)!important}
body .sf-imp-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .sf-imp-no{font-family:var(--num)!important;font-size:6.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important}
body .sf-imp-tag{font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important}
body .sf-imp-card.foxt .sf-imp-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .sf-imp-card.jade .sf-imp-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .sf-imp-card.blue .sf-imp-tag{border-color:var(--blue)!important;color:var(--blue)!important}
body .sf-imp-card h5{margin:1mm 0 .2mm!important;font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .sf-imp-val{display:block!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:700!important;line-height:1.62!important;color:var(--ink)!important}
body .sf-imp-desc{margin:1mm 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--muted)!important}
body .sf-more{margin:2mm 0 5mm!important}
body .sf-more summary{cursor:pointer!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;letter-spacing:.04em!important}
body .sf-more[open] summary{margin-bottom:2mm!important}

/* —— 2.x 画像解读（sf-pos） / 3.x 原文卷宗（sf-classic） —— */
body .sf-pos,body .sf-classic,body .sf-diverge,body .sf-summary,body .sf-timing,
body .sf-bound,body .sf-rank,body .sf-why,body .sf-cross{display:flex!important;flex-direction:column!important}
body .sf-pos .verdict-card,body .sf-classic .verdict-card,body .sf-summary .verdict-card,
body .sf-diverge .verdict-card{margin:0!important;border:0!important;background:transparent!important}
body .sf-pos .verdict-card .vc-body,body .sf-classic .verdict-card .vc-body,
body .sf-summary .verdict-card .vc-body,body .sf-diverge .verdict-card .vc-body{background:transparent!important}

/* —— 4.1 总断（sf-summary） —— */
body .sf-summary .vc-head{background:var(--paper-deep)!important;border-bottom:.5pt solid var(--line)!important}
body .sf-summary .verdict-card .vc-conclusion{font-size:10pt!important}

/* —— 4.2 七级分带尺（sf-rank / sf-band） —— */
body .sf-bands{display:flex!important;flex-direction:column!important}
body .sf-band{display:grid!important;grid-template-columns:18mm 20mm minmax(0,1fr) auto!important;
 gap:1mm 4mm!important;align-items:baseline!important;padding:2.1mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .sf-band:last-child{border-bottom:0!important}
body .sf-band b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--ink)!important}
body .sf-band-band{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;color:var(--faint)!important}
body .sf-band-crit{font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;
 line-height:1.62!important;color:var(--ink2)!important}
body .sf-band.current{background:var(--fox-wash)!important;box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .sf-band.current b{color:var(--fox-deep)!important}
body .sf-band.current .sf-band-band{color:var(--fox-deep)!important}
body .sf-band.current .sf-band-crit{color:var(--ink)!important}
body .sf-band-cur{justify-self:end!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--fox-deep)!important;
 padding:.2mm 1.6mm!important;border:.5pt solid var(--fox-deep)!important;white-space:nowrap!important}

/* —— 4.2 层次精讲（sf-why / sf-why-item） —— */
body .sf-why-item{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;
 gap:2mm 3mm!important;align-items:start!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .sf-why-item:last-child{border-bottom:0!important}
body .sf-why-item.xiong{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .sf-why-item.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .sf-why-no{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;
 color:var(--faint)!important;padding-top:.6mm!important}
body .sf-why-h{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;
 gap:1mm 2mm!important;margin-bottom:.8mm!important}
body .sf-why-tag{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;padding:.1mm 1.4mm!important;
 border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important}
body .sf-why-h b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.55!important}
body .sf-why-v{margin:0!important;font-family:var(--serif)!important;font-size:8.3pt!important;
 font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}
body .sf-why-v b{color:var(--ink)!important}

/* —— 4.3 六维一句话（sf-six / sf-sx） —— */
body .sf-six .sf-sx{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 min-width:0!important;padding:2.8mm 3.4mm!important;background:var(--paper)!important;border:0!important}
body .sf-six .sf-sx-no{font-family:var(--num)!important;font-size:6.6pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important}
body .sf-six .sf-sx-dim{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.4!important}
body .sf-six .sf-sx-main{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--ink)!important}
body .sf-six .sf-sx-evi{font-family:var(--serif)!important;font-size:7.2pt!important;line-height:1.6!important;color:var(--muted)!important}

/* —— 5.1–5.6 候选剖面（sf-cands / sf-cand） —— */
body .sf-cands .sf-cand{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3.2mm 4mm 3.4mm!important;border:0!important;background:var(--paper)!important;
 box-shadow:inset 2pt 0 0 var(--line2)!important}
body .sf-cands .sf-cand.top{box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .sf-cands .sf-cand.good{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .sf-cands .sf-cand.blind{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .sf-cand header{display:flex!important;align-items:center!important;gap:2.4mm!important;
 padding-bottom:1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-cand-id{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:8mm!important;height:8mm!important;flex:0 0 8mm!important;border:1pt solid var(--fox-deep)!important;
 font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;background:var(--paper)!important;line-height:1!important}
body .sf-cand header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 line-height:1.45!important;color:var(--ink)!important}
body .sf-cand-prob{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:7pt!important;font-weight:700!important;letter-spacing:.06em!important;
 padding:.3mm 1.8mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .sf-cand.top .sf-cand-prob{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .sf-cand.good .sf-cand-prob{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .sf-cand.blind .sf-cand-prob{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .sf-cand-sub{margin:1.4mm 0 0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 line-height:1.72!important;color:var(--muted)!important}
body .sf-cand-rows{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0 7mm!important;margin-top:1mm!important}
body .sf-cr{display:grid!important;grid-template-columns:14mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.5mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
body .sf-cr>i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important}
body .sf-cr-v b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 line-height:1.6!important;color:var(--ink)!important}
body .sf-cr-v span{display:block!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 line-height:1.65!important;color:var(--muted)!important}

/* —— 5.7 命中概率分层（sf-tiers / sf-tier） —— */
body .sf-tiers{display:flex!important;flex-direction:column!important}
body .sf-tier{display:grid!important;grid-template-columns:28mm minmax(0,1fr)!important;gap:4mm!important;
 align-items:baseline!important;padding:2.4mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .sf-tier:last-child{border-bottom:0!important}
body .sf-tier-l{display:flex!important;align-items:baseline!important;gap:2mm!important}
body .sf-tier-stamp{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 padding:.1mm 1.6mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .sf-tier-stamp.top{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .sf-tier-stamp.good{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .sf-tier-stamp.blind{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .sf-tier-b b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
 line-height:1.55!important;color:var(--ink)!important}
body .sf-tier-b span{display:block!important;margin-top:.4mm!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;line-height:1.62!important;color:var(--muted)!important}

/* —— 5.8 不能确定的边界（sf-bound / sf-bd） —— */
body .sf-bd{display:grid!important;grid-template-columns:34mm minmax(0,1fr)!important;gap:4mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .sf-bd:last-child{border-bottom:0!important}
body .sf-bd.dot{grid-template-columns:6mm minmax(0,1fr)!important;gap:1.8mm!important;
 padding-left:8mm!important;background:var(--paper-deep)!important}
body .sf-bd-k{font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--cinnabar)!important;line-height:1.8!important}
body .sf-bd.dot .sf-bd-k{font-family:var(--serif)!important;font-size:9pt!important;color:var(--fox-deep)!important;letter-spacing:0!important}
body .sf-bd-v{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.82!important;color:var(--ink2)!important}
body .sf-bd-v b{color:var(--ink)!important}

/* —— 6.x 分歧并列（sf-diverge / sf-dv） —— */
body .sf-diverge .sf-body{padding-top:2.4mm!important}
body .sf-diverge .vc-head{background:var(--paper-deep)!important}

/* —— 7 确定性标注（sf-cert / sf-ct & sf-cross / sf-xc-*） —— */
body .sf-cert .sf-ct{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:2.8mm 3.2mm!important;background:var(--paper)!important;border:0!important;
 box-shadow:inset 0 2pt 0 var(--line2)!important}
body .sf-cert .sf-ct.ok{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .sf-cert .sf-ct.mid{box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sf-cert .sf-ct.bad{box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .sf-cert .sf-ct header{padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-cert .sf-ct header b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .sf-cert .sf-ct-row{padding:1mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;line-height:1.62!important;color:var(--ink2)!important}
body .sf-cert .sf-ct-row:last-child{border-bottom:0!important}
body .sf-cert .sf-ct-row i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.4pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-bottom:.1mm!important}
body .sf-cert .sf-ct-row b{color:var(--ink)!important}
body .sf-xc-item{display:flex!important;flex-direction:column!important;gap:1mm!important;
 padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important;
 box-shadow:inset 2pt 0 0 var(--line2)!important}
body .sf-xc-item:last-child{border-bottom:0!important}
body .sf-xc-item.ok{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .sf-xc-item.pending{box-shadow:inset 2pt 0 0 var(--ochre)!important}
body .sf-xc-item.doubt{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .sf-xc-h{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:2mm!important}
body .sf-xc-h i{font-style:normal!important;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .sf-xc-stamp{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;padding:.15mm 1.4mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .sf-xc-item.ok .sf-xc-stamp{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .sf-xc-item.pending .sf-xc-stamp{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .sf-xc-item.doubt .sf-xc-stamp{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .sf-xc-b{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important}
body .sf-xc-b b{color:var(--ink)!important}
body .sf-xc-list{margin:1mm 0 0!important;padding:1.6mm 0 0 4mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;line-height:1.72!important;color:var(--ink2)!important}
body .sf-xc-list li b{color:var(--ink)!important}

/* —— 8.1/8.3 应期即验（sf-timing） —— */
body .sf-timing .source-p{margin:0!important}
body .sf-timing .source-p b{color:var(--ink)!important}

/* —— 8.2 交互三阶段（sf-flow / sf-fl） & 辨识两问（sf-qs / sf-q） —— */
body .sf-flow .sf-fl{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm!important;background:var(--paper)!important;border:0!important;
 box-shadow:inset 0 2pt 0 var(--ink)!important}
body .sf-flow .sf-fl header{padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-flow .sf-fl header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .sf-flow .sf-fl-act{padding:1.2mm 0 1mm!important;font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.65!important;color:var(--muted)!important}
body .sf-flow .sf-fl-act i,body .sf-flow .sf-fl-go i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .sf-flow .sf-fl-go{margin:auto 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;line-height:1.68!important;color:var(--ink)!important}
body .sf-flow .sf-fl-go b{color:var(--fox-deep)!important}
body .sf-qs .sf-q{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm!important;background:var(--paper)!important;border:0!important;
 box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .sf-qs .sf-q header{padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .sf-qs .sf-q header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .sf-qs .sf-q-main{padding:1.4mm 0 1mm!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:600!important;line-height:1.6!important;color:var(--ink)!important}
body .sf-qs .sf-q-why{margin:auto 0 0!important;padding-top:1.1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.68!important;color:var(--ink2)!important}
body .sf-qs .sf-q-why i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}

/* —— 9.1 / 9.2 金标双翼行动盘：sf-actions / sf-avoid 版式由 GOLD_UI_CSS 提供，此处只补避凶原标签 —— */
body .art-board .artb-title .sf-artb-tag{display:inline-block!important;margin-right:1.6mm!important;
 padding:.05mm 1.2mm!important;border:.5pt solid var(--cinnabar)!important;color:var(--cinnabar)!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;vertical-align:middle!important}

/* —— 空白格清零：多列图鉴奇数末项跨整行拉满（无白补丁 ::after） —— */
body .art-toc-list > .art-toc-item:last-child:nth-child(odd){grid-column:1/-1}
body .sf-pan .sx-dims > .sx-dim:last-child:nth-child(odd){grid-column:1/-1}
body .sf-cand-rows > .sf-cr:last-child:nth-child(odd){grid-column:1/-1}
/* 起例条件 5 卡：flex-wrap，末行两卡自动拉满（不再 3 列留 1 空格） */
body .sf-conds{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;
 gap:1px!important;background:var(--line)!important}
body .sf-conds > .sf-cap{flex:1 1 100%!important}
body .sf-conds > .sf-cd{flex:1 1 calc(33.333% - 1px)!important;min-width:0!important}
/* 影响权重图谱：flex-wrap 4 基准，末行自动拉满（含仅 1 卡 / 2 卡的组） */
body .sf-imp-grid{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;
 gap:1px!important;background:var(--line)!important}
body .sf-imp-grid > .sf-imp-card{flex:1 1 calc(25% - 1px)!important;min-width:0!important}

/* —— 窄屏：只重排、不隐藏 —— */
@media (max-width:760px){
 body .sf-chuans,body .sf-profile,body .sf-blind,body .sf-flow,body .sf-qs,
 body .sf-cert{grid-template-columns:1fr!important}
 body .sf-conds > .sf-cd{flex:1 1 100%!important}
 body .sf-imp-grid > .sf-imp-card{flex:1 1 calc(50% - 1px)!important}
 body .sf-six{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .sf-cand-rows{grid-template-columns:1fr!important}
 body .sf-cand-rows > .sf-cr:last-child:nth-child(odd){grid-column:auto!important}
 body .sf-band{grid-template-columns:18mm minmax(0,1fr)!important;row-gap:.4mm!important}
 body .sf-band-crit{grid-column:1/-1!important}
 body .sf-band-cur{grid-column:2!important;justify-self:start!important}
 body .sf-cap{flex-direction:column!important;align-items:flex-start!important;gap:.6mm!important}
 body .sf-cap span{text-align:left!important}
 body .sf-tier{grid-template-columns:1fr!important;gap:1mm!important}
 body .sf-lg{grid-template-columns:1fr!important;gap:1mm!important}
 body .sf-bd{grid-template-columns:1fr!important;gap:1mm!important}
 body .sf-bd.dot{grid-template-columns:6mm minmax(0,1fr)!important;padding-left:4mm!important}
 body .sf-pan .sx-dims{grid-template-columns:1fr!important}
 body .sf-pan .sx-dims > .sx-dim:last-child:nth-child(odd){grid-column:auto!important}
 body .sf-pan .pan-foot{grid-template-columns:1fr!important}
}
"""


# ---------------------------------------------------------------- 基础辅助

def _add_cls(el, *names):
    cls = list(el.get("class") or [])
    for n in names:
        if n and n not in cls:
            cls.append(n)
    el["class"] = cls


def _h_info(h3):
    if h3 is None:
        return "", "", ""
    n_el = h3.select_one(".h3-n")
    t_el = h3.select_one(".h3-t")
    s_el = h3.select_one(".h3-s")
    num = txt(n_el) if n_el is not None else ""
    title = txt(t_el) if t_el is not None else txt(h3)
    sub = txt(s_el) if s_el is not None else ""
    if not num:
        m = re.match(r"^\s*([\d.]+)\s*(.*)$", title)
        if m:
            num = m.group(1)
            title = m.group(2).strip()
    return num, title, sub


def _siblings_between(h):
    out = []
    sib = h.find_next_sibling()
    while sib is not None and sib.name not in ("h2", "h3"):
        out.append(sib)
        sib = sib.find_next_sibling()
    return out


def _def_rows(dl):
    rows = []
    for r in dl.select(".def-row"):
        cls = r.get("class") or []
        k_el = r.select_one(".def-k")
        v_el = r.select_one(".def-v")
        rows.append({
            "k": txt(k_el),
            "dot": k_el is not None and "dot" in (k_el.get("class") or []),
            "head": "def-head" in cls,
            "v": inner(v_el) if v_el is not None else "",
        })
    return rows


def _ledger_items(led):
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
        items.append({
            "tone": tone,
            "no": no,
            "tag": tag,
            "title": title,
            "body": inner(v) if v is not None else "",
        })
    return items


def _unwrap_nested_b(root):
    if root is None:
        return
    for _ in range(4):
        changed = False
        for b in list(root.find_all("b")):
            kids = [c for c in b.contents if getattr(c, "name", None) or str(c).strip()]
            if len(kids) == 1 and getattr(kids[0], "name", None) == "b":
                b.replace_with(kids[0])
                changed = True
        if not changed:
            break


# ---------------------------------------------------------------- 盘面事实

def _pan(soup):
    fig = soup.select_one("figure.pan-card")
    if fig is None:
        return None
    _add_cls(fig, "sf-pan")
    capel = fig.find("figcaption", class_="pan-cap")
    if capel is not None:
        capel.clear()
        capel["class"] = ["pan-cap", "sf-cap"]
        for piece in frag(
                '<b>三传天将盘</b>'
                '<span>初传 ★ 权重 1.0 · 中传 0.6 · 末传 0.6 —— 六维画像 × 盲区</span>'):
            capel.append(piece)
    return fig


def _legend(soup, fig):
    dl = None
    for cand in soup.select("div.def-list"):
        h = cand.find_previous(["h2", "h3"])
        ht = txt(h) if h is not None else ""
        if h is not None and h.name == "h3" and re.match(r"^1\.1(?!\d)", ht):
            dl = cand
            break
    if dl is None:
        return
    rows = _def_rows(dl)
    if not rows:
        return
    cards = []
    for r in rows:
        if r["dot"] or not (r["k"] or r["v"]):
            continue
        cards.append(
            f'<article class="sf-lg"><span class="sf-lg-k">{esc(r["k"])}</span>'
            f'<p class="sf-lg-v">{r["v"]}</p></article>')
    blind = txt(fig.select_one(".sx-blind")) if fig is not None else ""
    tip = ("射覆「月将加时专用初，中末总弃不须拘」——初传为主取象（★），中末传 0.6 仅作补面；"
           "同一天将重复只计一组（去重后 2 组：青龙＋天后）。")
    if blind:
        tip += f"盘面 {blind}——缺≠非，分不出不等于排除。"
    cards.append(
        '<article class="sf-lg"><span class="sf-lg-k">本术要点</span>'
        f'<p class="sf-lg-v">{esc(tip)}</p></article>')
    new = soup_of('<div class="sf-legend sf-panel"></div>')
    cap(new, "盘图读法", "读法 · 符号 · 本术要点 —— 三传盘怎么看", "sf-cap")
    for piece in frag("".join(cards)):
        new.append(piece)
    dl.replace_with(new)


def _panelize(el, title, sub):
    if el is None:
        return
    _add_cls(el, "sf-panel")
    cap(el, title, sub, "sf-cap")


def _impact(z, secondary=False):
    spec = z.select_one(".zwi-spectrum")
    groups = z.select(".zwi-group")
    if spec is None and not groups:
        return None
    parts = []
    if spec is not None:
        top = spec.select_one(".zwi-spec-top")
        bar = spec.select_one(".zwi-bar")
        legend = spec.select_one(".zwi-legend")
        sh = '<div class="sf-imp-spec">'
        if top is not None:
            tb = top.find("b")
            ts = top.find("span")
            sh += (f'<div class="sf-imp-top"><b>{esc(txt(tb))}</b>'
                   f'<span>{esc(txt(ts))}</span></div>')
        if bar is not None:
            sh += f'<div class="sf-imp-bar">{inner(bar)}</div>'
        if legend is not None:
            sh += f'<div class="sf-imp-legend">{inner(legend)}</div>'
        sh += '</div>'
        parts.append(sh)
    for g in groups:
        gh = g.select_one(".zwi-group-h")
        gh_html = ""
        if gh is not None:
            gb = gh.find("b")
            gs = gh.find("span")
            gh_html = (f'<div class="sf-imp-gh"><b>{esc(txt(gb))}</b>'
                       f'<span>{esc(txt(gs))}</span></div>')
        cards = []
        for card in g.select(".zwi-card"):
            cls = card.get("class") or []
            tone = next((t for t in ("foxt", "jade", "blue", "mute") if t in cls), "mute")
            no = txt(card.select_one(".zwi-no"))
            tg = txt(card.select_one(".zwi-tag"))
            h5 = card.find("h5")
            val = card.select_one(".zwi-val")
            desc = card.select_one(".zwi-desc")
            cards.append(
                f'<article class="sf-imp-card {tone}"><header>'
                f'<span class="sf-imp-no">{esc(no)}</span>'
                f'<span class="sf-imp-tag">{esc(tg)}</span></header>'
                f'<h5>{esc(txt(h5))}</h5>'
                f'<span class="sf-imp-val">{inner(val)}</span>'
                f'<p class="sf-imp-desc">{inner(desc)}</p></article>')
        parts.append(
            f'<section class="sf-imp-group">{gh_html}'
            f'<div class="sf-imp-grid">{"".join(cards)}</div></section>')
    new = soup_of('<div class="sf-impact sf-panel"></div>')
    if secondary:
        cap(new, "盘面影响总表 · 补充细节", "应期刻度 · 取象补充 · 自检记录 —— 影响权重分层", "sf-cap")
    else:
        cap(new, "盘面影响总表", "影响权重图谱 —— 决定 / 修正 / 刻度 / 取象 · 逐项列盘面值、通道、程度、落段与说明", "sf-cap")
    for piece in frag("".join(parts)):
        new.append(piece)
    return new


def _impacts(soup):
    for z in list(soup.select("div.zw-impact")):
        det = z.find_parent("details")
        new = _impact(z, secondary=det is not None)
        if new is None:
            continue
        z.replace_with(new)
        if det is not None:
            _add_cls(det, "sf-more")


def _shape_panels(soup):
    cfgs = [
        (".sf-chuans", "三传天将", "初传 · 中传 · 末传 —— 权重 / 天将 / 本报告定位"),
        (".sf-profile", "六维画像", "五行 · 功能 · 形态 · 性质 · 材质 · 颜色 —— 值 / 置信 / 权重 / 依据"),
        (".sf-blind", "盲区（缺≠非）", "缺金 · 缺火 · 缺土 —— 不是「没有」，是「分不出」"),
        (".sf-conds", "起例条件核对", "原文要求 → 本盘实况 → 结论 —— 本盘只成立「有初传」一条"),
        (".sf-tiers", "命中概率分层", "不求和、不数票 —— 只表示盘面给了多少支撑，不表示哪个更像"),
        (".sf-cert", "四层交叉验证", "① 排盘输出 · ② 原文映照 · ③ 原文推演 · ④ 逻辑推演 —— 逐层判状态"),
        (".sf-flow", "交互三阶段", "S1 第一印象 → S2 辨识问答 → S3 揭晓与复盘 —— 按置信度决定下一步"),
    ]
    for sel, title, sub in cfgs:
        el = soup.select_one(sel)
        if el is not None and txt(el):
            _panelize(el, title, sub)

    qs = soup.select_one(".sf-qs")
    if qs is not None and txt(qs):
        extra = ""
        prev = qs.find_previous_sibling()
        if prev is not None and "tbl-cap" in (prev.get("class") or []):
            extra = txt(prev)
            prev.decompose()
        sub = ((extra + " —— ") if extra else "") + "二分法，≤2 轮，每次只问一维，按排除力排序"
        _panelize(qs, "S2 辨识两问", sub)


# ---------------------------------------------------------------- 候选剖面

def _candidates(soup):
    containers = list(soup.select("div.sf-cands"))
    if not containers:
        return
    cards = []
    for c in containers:
        cards.extend(c.select("article.sf-cand"))
    hs = {}
    order = ["5.1", "5.2", "5.3", "5.4", "5.5", "5.6"]
    for h3 in soup.find_all("h3"):
        num, title, sub = _h_info(h3)
        if num in order:
            hs[num] = h3
    if len(containers) == 1 and len(cards) == 6 and len(hs) == 6:
        cards = [c.extract() for c in cards]
        for idx, num in enumerate(order):
            h3 = hs[num]
            card = cards[idx]
            cid_el = card.select_one(".sf-cand-id")
            head_b = card.select_one("header")
            cname = txt(head_b.find("b")) if head_b is not None and head_b.find("b") is not None else ""
            prob = txt(card.select_one(".sf-cand-prob"))
            cid = txt(cid_el) if cid_el is not None else ""
            t = f"候选 {cid} · {cname}" if cid else f"候选 {idx + 1} · {cname}"
            sub = f"{prob} · 六面取象：材质 / 形态 / 功能 / 结构 / 颜色 / 性质 —— 多面并列，不押单一"
            cont = soup_of('<div class="sf-cands sf-panel"></div>')
            cap(cont, t.strip(" ·"), sub, "sf-cap")
            cont.append(card)
            h3.insert_after(cont)
        for c in containers:
            c.decompose()
        return
    # 形状不符（如三术并列变体）：保留原容器与卡片，仅补题头，不丢数据
    for c in containers:
        cs = c.select("article.sf-cand")
        if not cs:
            continue
        cid_el = cs[0].select_one(".sf-cand-id")
        cid = txt(cid_el) if cid_el is not None else ""
        _panelize(c, f"候选 {cid} · 多面取象" if cid else "候选剖面 · 多面取象",
                  "多面并列，不押单一 —— 材质 / 形态 / 功能 / 结构 / 颜色 / 性质")


# ---------------------------------------------------------------- 卷宗 / 总断 / 评级 / 六维

def _wrap_num_sections(soup):
    for h3 in list(soup.find_all("h3")):
        num, title, sub = _h_info(h3)
        if not num:
            continue
        if re.match(r"^2\.\d+$", num):
            sibs = _siblings_between(h3)
            if not sibs:
                continue
            if "——" in title:
                left, right = title.split("——", 1)
                left, right = left.strip(), right.strip()
                ctitle = left
                csub = right + " · 术语解读 / 白话 / 提醒"
            else:
                ctitle, csub = title, "术语解读 / 白话 / 提醒"
            wrap = soup_of('<section class="sf-pos sf-panel"></section>')
            cap(wrap, ctitle, csub, "sf-cap")
            body = soup_of('<div class="sf-body"></div>')
            wrap.append(body)
            h3.insert_after(wrap)
            for s in sibs:
                body.append(s.extract())
        elif re.match(r"^3\.\d+$", num):
            sibs = _siblings_between(h3)
            if not sibs:
                continue
            if "——" in title:
                book, topic = title.split("——", 1)
                book, topic = book.strip(), topic.strip()
                ctitle = topic or title
                csub = book + " · 原文 → 逐句白话 → 套到本盘 → 落到你 → 何时算我错"
            else:
                ctitle, csub = title, "原文 → 逐句白话 → 套到本盘 → 落到你 → 何时算我错"
            wrap = soup_of('<section class="sf-classic sf-panel"></section>')
            cap(wrap, ctitle, csub, "sf-cap")
            body = soup_of('<div class="sf-body"></div>')
            wrap.append(body)
            h3.insert_after(wrap)
            for s in sibs:
                body.append(s.extract())
        elif re.match(r"^6\.\d+$", num):
            sibs = _siblings_between(h3)
            if not sibs or not any("verdict-card" in (s.get("class") or []) for s in sibs):
                continue
            wrap = soup_of('<section class="sf-diverge sf-panel"></section>')
            csub = ((sub + " · ") if sub else "") + "各判什么 → 取谁 → 另一说留作校验"
            cap(wrap, title, csub, "sf-cap")
            body = soup_of('<div class="sf-body"></div>')
            wrap.append(body)
            h3.insert_after(wrap)
            for s in sibs:
                body.append(s.extract())
        elif num == "4.1":
            sibs = _siblings_between(h3)
            if not sibs:
                continue
            wrap = soup_of('<section class="sf-summary sf-panel"></section>')
            cap(wrap, "一句话总断", "总断 + 白话 —— 只交特征清单与候选分层，不交单一物名", "sf-cap")
            body = soup_of('<div class="sf-body"></div>')
            wrap.append(body)
            h3.insert_after(wrap)
            for s in sibs:
                body.append(s.extract())
        elif num in ("8.1", "8.3"):
            sibs = _siblings_between(h3)
            if not sibs:
                continue
            wrap = soup_of('<section class="sf-timing sf-panel"></section>')
            if num == "8.1":
                cap(wrap, title, "即验，无应期 —— 射覆问「现在藏的什么」，不是「什么时候发生」", "sf-cap")
            else:
                cap(wrap, title, "无应期 —— 只能给「你什么时候愿意去对」，这与术数无关", "sf-cap")
            body = soup_of('<div class="sf-body"></div>')
            wrap.append(body)
            h3.insert_after(wrap)
            for s in sibs:
                body.append(s.extract())
        elif num == "9.3":
            sibs = _siblings_between(h3)
            paras = [inner(s) for s in sibs if inner(s)]
            if not paras:
                continue
            lead, rest = paras[0], paras[1:]
            sec = soup_of(summary_html(
                "9.3", lead, rest, title="白话总结",
                sub=sub or "给你自己看的一段"))
            if sec is None:
                continue
            _add_cls(sec, "sf-talk")
            h3.insert_before(sec)
            for s in sibs:
                s.decompose()
            h3.decompose()


def _rank(soup):
    for bands in list(soup.select(".at-bands")):
        rows = []
        cur_name, cur_val = "", ""
        for b in bands.select(".at-band"):
            cls = b.get("class") or []
            name_el = b.find("b")
            band_el = b.select_one(".at-band-band")
            crit_el = b.select_one(".at-band-crit")
            cur_el = b.select_one(".at-band-cur")
            cur = txt(cur_el) if cur_el is not None else ""
            is_cur = "current" in cls
            if is_cur:
                cur_name = txt(name_el)
                cur_val = cur
            cur_html = f'<em class="sf-band-cur">{esc(cur)}</em>' if cur else ""
            rows.append(
                f'<div class="sf-band{" current" if is_cur else ""}">'
                f'<b>{esc(txt(name_el))}</b>'
                f'<span class="sf-band-band">{esc(txt(band_el))}</span>'
                f'<div class="sf-band-crit">{inner(crit_el)}</div>'
                f'{cur_html}</div>')
        if not rows:
            continue
        new = soup_of('<div class="sf-rank sf-panel"><div class="sf-bands"></div></div>')
        sub = ("上上 → 下下 —— 本盘落在「" + cur_name + "」" + (f"：{cur_val}" if cur_val else "")) \
            if cur_name else "上上 → 下下 —— 七档分带，取本盘所处一档"
        cap(new, "七级评级 · 分带尺", sub, "sf-cap")
        holder = new.select_one(".sf-bands")
        for piece in frag("".join(rows)):
            holder.append(piece)
        bands.replace_with(new)


def _why(soup):
    for led in list(soup.select("div.art-ledger--tiers")):
        items = _ledger_items(led)
        if not items:
            continue
        rows = []
        for it in items:
            no = it["no"] or f"{len(rows) + 1:02d}"
            tg = f'<em class="sf-why-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
            head = f'<header class="sf-why-h">{tg}<b>{esc(it["title"])}</b></header>' if (it["tag"] or it["title"]) else ""
            rows.append(
                f'<article class="sf-why-item {it["tone"]}"><span class="sf-why-no">{esc(no)}</span>'
                f'<div class="sf-why-b">{head}<p class="sf-why-v">{it["body"]}</p></div></article>')
        new = soup_of('<div class="sf-why sf-panel"></div>')
        cap(new, "层次精讲", "为什么是中下，不是中平，也不是下平 —— 逐项打分 / 上界 / 下界 / 差在哪口气", "sf-cap")
        for piece in frag("".join(rows)):
            new.append(piece)
        led.replace_with(new)


def _six(soup):
    for six in list(soup.select("div.zw-six")):
        cards = []
        for a in six.select("article.zsx-card"):
            no = txt(a.select_one(".zsx-no"))
            dim = txt(a.select_one(".zsx-dim"))
            main_el = a.select_one(".zsx-main")
            evi_el = a.select_one(".zsx-evi")
            evi = f'<span class="sf-sx-evi">{inner(evi_el)}</span>' if evi_el is not None else ""
            cards.append(
                f'<article class="sf-sx"><span class="sf-sx-no">{esc(no)}</span>'
                f'<b class="sf-sx-dim">{esc(dim)}</b>'
                f'<p class="sf-sx-main">{inner(main_el)}</p>{evi}</article>')
        if not cards:
            continue
        new = soup_of('<div class="sf-six sf-panel"></div>')
        cap(new, "六维一句话", "每句＝结论 + 半句依据 —— 五行 · 功能 · 形态 · 性质 · 材质 · 颜色", "sf-cap")
        for piece in frag("".join(cards)):
            new.append(piece)
        six.replace_with(new)


# ---------------------------------------------------------------- 边界 / 确定性 / 趋避

def _risk_key(label):
    if any(w in label for w in ("边界", "只记录")):
        return "landing"
    if any(w in label for w in ("风险", "缺口", "局限", "免责", "声明", "分歧")):
        return "counter"
    return "default"


def _bound_lists(soup):
    for dl in list(soup.select("div.def-list")):
        h = dl.find_previous(["h2", "h3"])
        ht = txt(h) if h is not None else ""
        rows = _def_rows(dl)
        if not rows:
            continue
        if h is not None and h.name == "h3" and re.match(r"^5\.8(?!\d)", ht):
            items = []
            for r in rows:
                if r["dot"]:
                    items.append(
                        f'<div class="sf-bd dot"><span class="sf-bd-k">{esc(r["k"] or "·")}</span>'
                        f'<div class="sf-bd-v">{r["v"]}</div></div>')
                elif r["k"] or r["v"]:
                    items.append(
                        f'<div class="sf-bd"><span class="sf-bd-k">{esc(r["k"])}</span>'
                        f'<div class="sf-bd-v">{r["v"]}</div></div>')
            if not items:
                continue
            new = soup_of('<div class="sf-bound sf-panel"></div>')
            cap(new, "不能确定的边界", "本报告到此为止的五条 —— 需要什么坐标、哪一类不可判", "sf-cap")
            for piece in frag("".join(items)):
                new.append(piece)
            dl.replace_with(new)
        elif h is not None and h.name == "h2" and "风险边界" in ht:
            entries = []
            for r in rows:
                if r["head"]:
                    entries.append({"label": r["k"], "key": "default", "text": ""})
                elif r["dot"]:
                    entries.append({"text": r["v"]})
                elif r["k"] or r["v"]:
                    entries.append({"label": r["k"], "key": _risk_key(r["k"]),
                                    "text": r["v"]})
            if not entries:
                continue
            bq = None
            nxt = dl.find_next_sibling()
            while nxt is not None and getattr(nxt, "name", None) != "h2":
                if nxt.name == "blockquote" and "art-note-line" in (nxt.get("class") or []):
                    bq = nxt
                    break
                nxt = nxt.find_next_sibling()
            disc = inner(bq) if bq is not None else ""
            nodes = frag(risk_html(entries, root_cls="sf-risk", disclaimer=disc))
            for node in nodes:
                dl.insert_before(node)
            if bq is not None:
                bq.decompose()
            dl.decompose()


def _cross(soup):
    for cert in list(soup.select("div.at-cert")):
        items = []
        for a in cert.select("article.ac-item"):
            cls = a.get("class") or []
            tone = "ok" if "ok" in cls else ("pending" if "pending" in cls else ("doubt" if "doubt" in cls else ""))
            h = a.select_one(".ac-h")
            lab = txt(h.find("i")) if h is not None and h.find("i") is not None else ""
            stamp = txt(h.select_one(".ac-stamp")) if h is not None else ""
            b_el = a.select_one(".ac-b")
            body = inner(b_el) if b_el is not None else ""
            lis = []
            for li in a.select(".ac-list li"):
                lis.append(f'<li>{inner(li)}</li>')
            list_html = f'<ul class="sf-xc-list">{"".join(lis)}</ul>' if lis else ""
            items.append(
                f'<article class="sf-xc-item {tone}"><header class="sf-xc-h">'
                f'<i>{esc(lab)}</i><em class="sf-xc-stamp">{esc(stamp)}</em></header>'
                f'<div class="sf-xc-b">{body}</div>{list_html}</article>')
        if not items:
            continue
        new = soup_of('<div class="sf-cross sf-panel"></div>')
        cap(new, "确定性标注 · 结论分流", "确定（可复算） / 不确定 / 矛盾 —— 一处硬缺口：本盘无地支", "sf-cap")
        for piece in frag("".join(items)):
            new.append(piece)
        cert.replace_with(new)


def _actions(soup):
    """9.1 趋吉 → 金标双翼行动盘（保留 sf-actions 根类；做法 / 为什么全文迁入 title/body/note）。"""
    for act in list(soup.select("div.at-actions")):
        items = []
        for a in act.select(".ata-item"):
            main_el = a.select_one(".ata-main")
            if main_el is None:
                continue
            mhtml = inner(main_el).strip()
            m = re.match(r"^<b>(.*?)</b>(.*)$", mhtml, flags=re.S)
            if m:
                title = m.group(1).strip()
                body = re.sub(r"^[（(：:，,、\s]+|[）)]+$", "", m.group(2).strip()).strip()
            else:
                title = esc(txt(main_el))
                body = ""
            why_el = a.select_one(".ata-why")
            note = inner(why_el).strip() if why_el is not None else ""
            note = re.sub(r"^<i>(.*?)</i>", lambda mm: f"<b>{esc(mm.group(1))}</b> · ", note)
            items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        h3 = act.find_previous("h3")
        _, _, sub = _h_info(h3)
        sub = sub or "四条，都对着盘面来的"
        html = board_html("sf-actions", "ji", "趋吉", sub, items)
        if html:
            act.replace_with(soup_of(html))


def _avoid(soup):
    """9.2 避凶 → 金标双翼行动盘（保留 sf-avoid 根类；原标签词迁入题名牌）。"""
    for led in list(soup.select("div.art-ledger")):
        items = []
        for it in _ledger_items(led):
            tag = f'<em class="sf-artb-tag">{esc(it["tag"])}</em>' if it["tag"] else ""
            title = (tag + esc(it["title"])).strip()
            if not title and not it["body"]:
                continue
            items.append({"title": title, "body": it["body"], "note": ""})
        if not items:
            continue
        h3 = led.find_previous("h3")
        _, _, sub = _h_info(h3)
        sub = (sub + "，都对应具体结构") if sub else "每条都对应具体结构"
        html = board_html("sf-avoid", "bi", "避凶", sub, items)
        if html:
            led.replace_with(soup_of(html))


def _step(soup):
    """9.4 今日可行的一小步：保留 div.step-line 原文，仅挂 sf-step 根类名。"""
    for sl in list(soup.select("div.step-line")):
        _add_cls(sl, "sf-step")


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


# ---------------------------------------------------------------- 入口

def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    if soup is None:
        return soup
    fig = _pan(soup)
    _legend(soup, fig)
    _impacts(soup)
    _shape_panels(soup)
    _candidates(soup)
    _wrap_num_sections(soup)
    _rank(soup)
    _why(soup)
    _six(soup)
    _bound_lists(soup)
    _cross(soup)
    _actions(soup)
    _avoid(soup)
    _step(soup)
    _unwrap_tb(soup)
    for el in soup.select(".sf-pan,.sf-panel"):
        _unwrap_nested_b(el)
    return soup


# ===== v3 典藏重设计（2026-12-20）：三传取象盘 + 六维画像谱 + 墨印题头 =====
_SF_V3_SEAL = {
    "sf-legend": "读", "sf-chuans": "传", "sf-profile": "面", "sf-blind": "盲",
    "sf-conds": "核", "sf-summary": "断", "sf-rank": "阶", "sf-why": "辨",
    "sf-six": "六", "sf-cands": "选", "sf-tiers": "层", "sf-bound": "界",
    "sf-diverge": "歧", "sf-timing": "期", "sf-flow": "流", "sf-qs": "问",
    "sf-actions": "趋", "sf-avoid": "避", "sf-classic": "典", "sf-pos": "盘",
    "sf-impact": "表", "sf-cross": "校", "sf-risk": "险",
}


def _sf_v3_caps(soup):
    for el in list(soup.select(".sf-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _SF_V3_SEAL:
                    seal = _SF_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "覆"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _sf_v3_pan(soup):
    """1.1 三传天将盘 → 取象盘：三传权重牌 + 六维画像格 + 盲区签。"""
    fig = soup.select_one("figure.pan-card.sf-pan")
    if fig is None or fig.get("data-sfv3") == "1":
        return
    chuans = fig.select(".sx-chuan")
    dims = fig.select(".sx-dim")
    if len(chuans) < 3 or not dims:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "三传天将盘"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""

    ch_html = []
    for i, ch in enumerate(chuans[:3]):
        pos = txt(ch.find("i"))
        name = txt(ch.find("b"))
        wt = txt(ch.find("em"))
        u = ch.select_one(".sx-bar u")
        wstyle = (u.get("style") if u is not None else "") or ""
        m = re.search(r"width:\s*(\d+)%", wstyle)
        pct = int(m.group(1)) if m else 60
        main = " main" if "main" in (ch.get("class") or []) else ""
        seal_ch = ["初", "中", "末"][i] if i < 3 else str(i + 1)
        ch_html.append(
            f'<div class="sfv-ch{main}">'
            f'<header><i class="xv-seal{" xv-seal--fox" if main else " xv-seal--line"}">{seal_ch}</i>'
            f'<span>{esc(pos)}</span><em>权重 {esc(wt)}</em></header>'
            f'<b class="sfv-ch-name">{esc(name)}</b>'
            f'<span class="sfv-wbar"><u style="width:{pct}%"></u></span>'
            f'<span class="sfv-wval">{pct}%</span></div>')

    # 六维：i 为空者归入上一维
    grouped = []
    for d in dims:
        label = txt(d.find("i"))
        b = d.find("b")
        tag_el = b.select_one(".sx-tag") if b is not None else None
        tag_t = txt(tag_el) if tag_el is not None else ""
        if b is not None:
            bt = txt(b)
            if tag_t and bt.endswith(tag_t):
                bt = bt[:-len(tag_t)].strip()
        else:
            bt = ""
        extra = " ".join(txt(sp) for sp in d.select("span") if txt(sp))
        lvl = tag_t or ""
        tone = "ji" if lvl == "高" else ("ochre" if lvl == "中" else ("flat" if lvl == "低" else "flat"))
        if label or not grouped:
            grouped.append({"label": label or "取象", "lines": []})
        grouped[-1]["lines"].append((bt, lvl, tone, extra))
    if not dims:
        return
    dim_html = []
    for g in grouped[:8]:
        rows = []
        for bt, lvl, tone, extra in g["lines"]:
            rows.append(
                f'<div class="sfv-line sfv-line--{tone}">'
                + (f'<span class="sfv-lv">{esc(lvl)}</span>' if lvl else "")
                + f'<b>{esc(bt)}</b>'
                + (f'<em>{esc(extra)}</em>' if extra else "") + '</div>')
        dim_html.append(
            f'<div class="sfv-dim"><header><i>{esc(g["label"])}</i>'
            f'<span>{len(g["lines"])} 说</span></header>'
            f'<div class="sfv-lines">{"".join(rows)}</div></div>')
    n = len(dim_html)
    grid_cls = "sfv-dims sfv-dims--%d" % n

    blind_el = fig.select_one(".sx-blind")
    blind_txt = txt(blind_el) if blind_el is not None else ""
    blind_clean = re.sub(r"^盲区\s*[：:]\s*", "", blind_txt)
    blind_html = ""
    if blind_clean:
        chips = [x.strip() for x in re.split(r"[·・、，,]", blind_clean) if x.strip()]
        blind_html = ('<div class="sfv-blind"><i class="xv-seal xv-seal--cin">盲</i>'
                      '<b>盲区</b><span class="sfv-bchips">'
                      + "".join(f'<em>{esc(x)}</em>' for x in chips)
                      + '</span><span class="sfv-bnote">盲区不是「没有」，是「分不出」</span></div>')

    foot = [txt(x) for x in fig.select(".pan-foot span") if txt(x)]
    read = next((re.sub(r"^\s*读法\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*读法\s*[：:]", x)), "")
    sym = next((re.sub(r"^\s*符号\s*[：:]\s*", "", x) for x in foot if re.match(r"^\s*符号\s*[：:]", x)), "")
    foot_items = []
    if read:
        foot_items.append(("读法", read))
    if sym:
        foot_items.append(("符号", sym))
    foot_items.append(("取象原则", "初传为主取象，中末传降权辅看；六维并列，不押单一物名"))

    new = soup_of(
        '<figure class="pan-card pn-sanxiang sf-pan sfv-pan" data-sfv3="1">'
        f'<figcaption class="pan-cap sf-cap xv-cap"><b>{xv_seal("盘", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        f'<div class="sfv-chuans">{"".join(ch_html)}</div>'
        '<div class="sfv-sh"><i class="xv-seal">象</i><b>六维画像</b>'
        '<span>五行 · 功能 · 形态 · 性质 · 材质 · 颜色 —— 每维并列多面，不裁一</span></div>'
        f'<div class="{grid_cls}">{"".join(dim_html)}</div>'
        + blind_html + xv_foot(foot_items) + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _sf_v3(soup):
    _sf_v3_pan(soup)
    _sf_v3_caps(soup)


_sf_v3_prev_polish = polish


def polish(soup):
    _sf_v3_prev_polish(soup)
    _sf_v3(soup)
    return soup


CSS_SF_V3 = r"""
/* ===== 15 射覆 v3 典藏重设计：三传取象盘 + 六维画像谱 + 墨印题头 ===== */
body figure.pan-card.sfv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .sfv-chuans{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important;border-bottom:.5pt solid var(--line2)!important}
body .sfv-ch{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.8mm!important;
  min-width:0!important;padding:3.4mm 4mm 3.2mm!important;background:#fff!important;border-top:2pt solid var(--line2)!important}
body .sfv-ch.main{background:#FFFCF7!important;border-top-color:var(--fox-deep)!important}
body .sfv-ch header{display:flex!important;align-items:center!important;gap:1.8mm!important}
body .sfv-ch header>span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:800!important;
  letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .sfv-ch header>em{font-style:normal!important;margin-left:auto!important;font-family:var(--num)!important;
  font-size:7.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;letter-spacing:.02em!important}
body .sfv-ch-name{font-family:var(--serif)!important;font-size:17pt!important;font-weight:800!important;
  letter-spacing:.08em!important;line-height:1.2!important;color:var(--ink)!important}
body .sfv-ch.main .sfv-ch-name{color:var(--fox-deep)!important}
body .sfv-wbar{display:block!important;height:2.4mm!important;background:var(--paper-deep)!important;
  overflow:hidden!important;border:.5pt solid var(--line)!important}
body .sfv-wbar u{display:block!important;height:100%!important;background:var(--line2)!important;text-decoration:none!important}
body .sfv-ch.main .sfv-wbar u{background:var(--fox-deep)!important}
body .sfv-wval{font-family:var(--num)!important;font-size:9pt!important;font-weight:800!important;
  color:var(--ink2)!important;line-height:1.2!important;text-align:right!important}
body .sfv-sh{display:flex!important;align-items:center!important;flex-wrap:wrap!important;gap:1mm 2.4mm!important;
  padding:2.6mm 4.2mm 2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .sfv-sh b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;
  letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .sfv-sh span{font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body .sfv-dims{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important}
body .sfv-dim{display:flex!important;flex-direction:column!important;gap:1.6mm!important;min-width:0!important;
  padding:3.2mm 3.6mm 3.4mm!important;background:#fff!important}
body .sfv-dim header{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
  gap:2mm!important;padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .sfv-dim header i{font-style:normal!important;font-family:var(--serif)!important;font-size:11.4pt!important;
  font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.35!important}
body .sfv-dim header span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.06em!important;color:var(--muted)!important;line-height:1.5!important}
body .sfv-lines{display:flex!important;flex-direction:column!important;gap:1.4mm!important}
body .sfv-line{display:flex!important;align-items:flex-start!important;gap:1.6mm!important;min-width:0!important}
body .sfv-lv{flex:0 0 auto!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
  min-width:5mm!important;height:5mm!important;padding:0 1mm!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:800!important;line-height:1!important;
  color:#fff!important;background:var(--ink)!important}
body .sfv-line--ji .sfv-lv{background:var(--jade-deep)!important}
body .sfv-line--ochre .sfv-lv{background:var(--ochre)!important}
body .sfv-line--flat .sfv-lv{background:var(--muted)!important}
body .sfv-line b{flex:1 1 auto!important;min-width:0!important;font-family:var(--serif)!important;
  font-size:9.6pt!important;font-weight:700!important;line-height:1.65!important;color:var(--ink)!important;
  overflow-wrap:anywhere!important}
body .sfv-line em{flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.4pt!important;color:var(--muted)!important;line-height:1.8!important}
body .sfv-blind{display:flex!important;align-items:center!important;flex-wrap:wrap!important;gap:1.4mm 2.4mm!important;
  padding:2.8mm 4.2mm!important;background:#FDF9F8!important;border-top:.5pt solid var(--line2)!important}
body .sfv-blind>b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--cinnabar)!important;line-height:1.4!important}
body .sfv-bchips{display:inline-flex!important;flex-wrap:wrap!important;gap:1.4mm!important}
body .sfv-bchips em{font-style:normal!important;font-family:var(--serif)!important;font-size:8.8pt!important;
  font-weight:700!important;line-height:1.4!important;color:var(--cinnabar)!important;
  padding:.3mm 2.2mm!important;border:.5pt solid var(--cinnabar)!important;background:#fff!important}
body .sfv-bnote{margin-left:auto!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body figure.pan-card.sfv-pan .pan-foot{display:none!important}
@media (max-width:860px){
  body .sfv-chuans,body .sfv-dims{grid-template-columns:1fr!important}
  body .sfv-ch-name{font-size:14pt!important}
  body .sfv-bnote{margin-left:0!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_SF_V3


# ===== v4 典藏册页（2026-12-22）：五关核验谱 / 候选牌 / 四鉴谱 + 排版治理 =====

def _sf_v4_strip_label(el):
    """取元素文字并剥掉首个小标签 i 的文字（不改 DOM）。"""
    if el is None:
        return ""
    t = txt(el)
    lab = txt(el.find("i")) if el.find("i") is not None else ""
    if lab and t.startswith(lab):
        t = t[len(lab):].strip()
    return t


def _sf_v4_conds(soup):
    """1.6 起例条件核对：5 张卡 → 五关核验谱（序 / 关目 / 要求 / 本盘 / 核验）。"""
    box = soup.select_one(".sf-conds")
    if box is None or box.get("data-sfv4") == "1":
        return
    cards = box.select(".sf-cd")
    if not cards:
        return
    rows = []
    for i, cd in enumerate(cards, 1):
        head = txt(cd.find("header").find("b")) if cd.find("header") is not None and cd.find("header").find("b") is not None else txt(cd.find("header"))
        req = _sf_v4_strip_label(cd.select_one(".sf-cd-req"))
        now = _sf_v4_strip_label(cd.select_one(".sf-cd-now"))
        res = _sf_v4_strip_label(cd.select_one(".sf-cd-res"))
        if re.search(r"定不了|用不上|不成立|无法|缺|未给|不能|不足", res):
            tone = "cin"
        elif re.search(r"成立|可用|一致|明确|可以", res):
            tone = "jade"
        else:
            tone = "ink"
        rows.append(
            f'<div class="sf4-condrow sf4-condrow--{tone}">'
            f'<span class="sf4-cno">{i:02d}</span>'
            f'<div class="sf4-ck"><b>{esc(head)}</b></div>'
            f'<div class="sf4-creq"><i>原文要求</i><span>{esc(req)}</span></div>'
            f'<div class="sf4-cnow"><i>本盘实况</i><span>{esc(now)}</span></div>'
            f'<div class="sf4-cres"><i>核验</i><b>{esc(res)}</b></div></div>')
    cap_el = None
    for c in list(box.children):
        if getattr(c, "name", None) == "div" and "sf-cap" in (c.get("class") or []):
            cap_el = c
        else:
            c.extract()
    if cap_el is None:
        cap_el = soup_of('<div class="sf-cap xv4-cap"><b>起例条件核对</b><span>逐条核对原文要求与本盘实况</span></div>')
    box.append(cap_el)
    box.append(soup_of('<div class="sf4-condhead"><span>序</span><span>关目</span>'
                       '<span>原文要求</span><span>本盘实况</span><span>核验结论</span></div>'))
    for r in rows:
        box.append(soup_of(r))
    box["data-sfv4"] = "1"
    cls = list(box.get("class") or [])
    if "sf4-conds" not in cls:
        box["class"] = cls + ["sf4-conds"]


def _sf_v4_cands(soup):
    """5.1–5.6 候选剖面：补两位序号，供 CSS 候选牌版式。"""
    for block in soup.select(".sf-cands"):
        if block.get("data-sfv4") == "1":
            continue
        cands = block.select(".sf-cand")
        for i, cand in enumerate(cands, 1):
            cand["class"] = list(cand.get("class") or []) + ["sf4-cand"]
            header = cand.find("header")
            if header is not None and header.select_one(".sf4-cand-no") is None:
                header.insert(0, soup_of(f'<span class="sf4-cand-no">{i:02d}</span>'))
        block["data-sfv4"] = "1"


def _sf_v4(soup):
    if soup is None:
        return soup
    xv4_activate(soup, "shefu")
    _sf_v4_conds(soup)
    _sf_v4_cands(soup)
    xv4_mark(soup, [".sf-panel"], "xv4-panel")
    xv4_caps(soup, ".sf-cap")
    xv4_points(soup)
    return soup


_sf_v4_prev_polish = polish


def polish(soup):
    _sf_v4_prev_polish(soup)
    _sf_v4(soup)
    return soup


CSS_SF_V4 = r"""
/* ===== 15 射覆 v4 典藏册页：五关核验谱 / 候选牌 / 四鉴谱 / 构图与排版治理 ===== */
body[data-xv4="1"] .sf-panel{background:#fff!important}
/* 发丝格面板保留 var(--line) 间隙底色（子卡白底），避免分栏线被白底吃掉 */
body[data-xv4="1"] .sf-chuans,body[data-xv4="1"] .sf-profile,body[data-xv4="1"] .sf-blind,
body[data-xv4="1"] .sf-six,body[data-xv4="1"] .sf-cert,body[data-xv4="1"] .sf-flow,
body[data-xv4="1"] .sf-qs{background:var(--line)!important}
body[data-xv4="1"] .sf-panel > .xv4-cap{padding:2.6mm 4mm 2.2mm!important}
body[data-xv4="1"] .sf-panel > .sf-body{padding:0 4mm!important}
body[data-xv4="1"] .sf-panel > .sf-body > *{margin-top:0!important}

/* —— 1.1 图例：短导语账 —— */
body[data-xv4="1"] .sf-legend .sf-lg{grid-template-columns:26mm minmax(0,1fr)!important;padding:2.8mm 4mm!important}
body[data-xv4="1"] .sf-legend .sf-lg-k{font-size:10pt!important;letter-spacing:.06em!important}
body[data-xv4="1"] .sf-legend .sf-lg-v{font-size:8.4pt!important;line-height:1.84!important;text-wrap:pretty!important}

/* —— 1.2 三传天将：三传案牍（编号 / 权重 / 落点） —— */
body[data-xv4="1"] .sf-chuans .sf-ch{padding:3.4mm 3.6mm!important;background:#fff!important;
  box-shadow:inset 0 1.8pt 0 var(--line2)!important}
body[data-xv4="1"] .sf-chuans .sf-ch.main{background:#FFFCF7!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body[data-xv4="1"] .sf-chuans .sf-ch-name{font-size:21pt!important}
body[data-xv4="1"] .sf-chuans .sf-ch-pos{font-size:8pt!important;line-height:1.74!important}

/* —— 1.3 六维画像：3×2 面谱，等高留白 —— */
body[data-xv4="1"] .sf-profile{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body[data-xv4="1"] .sf-profile .sf-pg{padding:3.2mm 3.6mm 3.4mm!important;background:#fff!important}
body[data-xv4="1"] .sf-profile .sf-pg>header b{font-size:11.2pt!important;letter-spacing:.04em!important}
body[data-xv4="1"] .sf-profile .sf-pi-src{font-size:6.9pt!important;line-height:1.68!important}

/* —— 1.4 盲区：警示牌 —— */
body[data-xv4="1"] .sf-blind .sf-bl{padding:3.2mm 3.6mm!important;background:#fff!important}
body[data-xv4="1"] .sf-blind .sf-bl-quote{font-size:8.2pt!important;line-height:1.76!important}
body[data-xv4="1"] .sf-blind .sf-bl-use{font-size:7.8pt!important;line-height:1.72!important}

/* —— 1.5 盘面影响总表：双列编目卡（任意张数自动铺满） —— */
body[data-xv4="1"] .sf-impact .sf-imp-spec{padding:2.8mm 4mm!important;background:#FCFBF8!important}
body[data-xv4="1"] .sf-impact .sf-imp-gh{padding:2.2mm 4mm 1.8mm!important;background:#FCFBF8!important}
body[data-xv4="1"] .sf-imp-grid{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .sf-imp-grid > .sf-imp-card{flex:1 1 calc(50% - 1px)!important;min-width:0!important;
  padding:3mm 4mm 3.2mm!important;background:#fff!important;gap:1mm!important}
body[data-xv4="1"] .sf-imp-card h5{font-size:11pt!important;margin:.8mm 0 .2mm!important}
body[data-xv4="1"] .sf-imp-val{font-size:8.6pt!important;line-height:1.7!important}
body[data-xv4="1"] .sf-imp-desc{font-size:7.8pt!important;line-height:1.72!important;border-top:.5pt dotted var(--line2)!important;
  margin-top:.8mm!important;padding-top:.8mm!important}

/* —— 1.6 起例条件核对 → 五关核验谱 —— */
body[data-xv4="1"] .sf-conds.sf4-conds{display:flex!important;flex-direction:column!important;
  gap:0!important;background:#fff!important;flex-wrap:nowrap!important}
body[data-xv4="1"] .sf4-condhead,body[data-xv4="1"] .sf4-condrow{display:grid!important;
  grid-template-columns:8mm 24mm minmax(0,1.02fr) minmax(0,1.02fr) 38mm!important;gap:0 3.4mm!important;
  align-items:start!important;min-width:0!important}
body[data-xv4="1"] .sf4-condhead{padding:2mm 4mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line2)!important}
body[data-xv4="1"] .sf4-condhead span{font-family:var(--sans)!important;font-size:5.9pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body[data-xv4="1"] .sf4-condrow{position:relative!important;padding:3mm 4mm 3.2mm!important;
  background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sf4-condrow:last-child{border-bottom:0!important}
body[data-xv4="1"] .sf4-condrow--cin{box-shadow:inset 1.8pt 0 0 var(--cinnabar)!important;background:#FFFCFB!important}
body[data-xv4="1"] .sf4-condrow--jade{box-shadow:inset 1.8pt 0 0 var(--jade-deep)!important}
body[data-xv4="1"] .sf4-cno{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.9!important}
body[data-xv4="1"] .sf4-ck b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.65!important}
body[data-xv4="1"] .sf4-creq i,body[data-xv4="1"] .sf4-cnow i,body[data-xv4="1"] .sf4-cres i{
  display:block!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.7pt!important;font-weight:800!important;letter-spacing:.14em!important;
  color:var(--muted)!important;line-height:1.5!important;margin-bottom:.5mm!important}
body[data-xv4="1"] .sf4-condrow--cin .sf4-cres i{color:var(--cinnabar)!important}
body[data-xv4="1"] .sf4-condrow--jade .sf4-cres i{color:var(--jade-deep)!important}
body[data-xv4="1"] .sf4-creq span,body[data-xv4="1"] .sf4-cnow span{display:block!important;
  font-family:var(--serif)!important;font-size:8.1pt!important;font-weight:600!important;
  line-height:1.78!important;color:var(--ink2)!important;text-wrap:pretty!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .sf4-cres b{display:block!important;font-family:var(--serif)!important;
  font-size:8.4pt!important;font-weight:800!important;line-height:1.72!important;
  color:var(--fox-deep)!important;text-wrap:pretty!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .sf4-condrow--cin .sf4-cres b{color:var(--cinnabar)!important}
body[data-xv4="1"] .sf4-condrow--jade .sf4-cres b{color:var(--jade-deep)!important}

/* —— 2.x / 3.x 卷宗：判词账容器留白 —— */
body[data-xv4="1"] .sf-pos > .xv4-cap,body[data-xv4="1"] .sf-classic > .xv4-cap,
body[data-xv4="1"] .sf-summary > .xv4-cap,body[data-xv4="1"] .sf-diverge > .xv4-cap,
body[data-xv4="1"] .sf-timing > .xv4-cap{padding:2.6mm 4mm 2.2mm!important}
body[data-xv4="1"] .sf-pos .verdict-card,body[data-xv4="1"] .sf-classic .verdict-card,
body[data-xv4="1"] .sf-summary .verdict-card,body[data-xv4="1"] .sf-diverge .verdict-card{
  margin:0!important;border:0!important;background:transparent!important;border-radius:0!important}
body[data-xv4="1"] .sf-pos .vc-head,body[data-xv4="1"] .sf-classic .vc-head,
body[data-xv4="1"] .sf-summary .vc-head,body[data-xv4="1"] .sf-diverge .vc-head{
  padding:2.8mm 4mm 2.2mm!important;background:#FCFBF8!important;border:0!important;
  border-bottom:.5pt solid var(--line2)!important}
body[data-xv4="1"] .sf-pos .vc-head>span,body[data-xv4="1"] .sf-classic .vc-head>span,
body[data-xv4="1"] .sf-summary .vc-head>span,body[data-xv4="1"] .sf-diverge .vc-head>span{
  font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body[data-xv4="1"] .sf-pos .vc-body,body[data-xv4="1"] .sf-classic .vc-body{padding:0!important}
body[data-xv4="1"] .sf-pos .source-p.point.xv4-pt > .p-label,
body[data-xv4="1"] .sf-classic .source-p.point.xv4-pt > .p-label{padding-top:2.2mm!important;padding-bottom:2.2mm!important}
body[data-xv4="1"] .sf-pos .gloss{margin:2mm 0 3mm!important}

/* —— 4.2 七级评级：七阶分带尺（当前档狐橙实底 + 序号） —— */
body[data-xv4="1"] .sf-rank .sf-band{grid-template-columns:10mm 17mm 22mm minmax(0,1fr) auto!important;
  gap:0 3mm!important;padding:2.3mm 4mm!important;counter-increment:sfband!important}
body[data-xv4="1"] .sf-rank .sf-bands{counter-reset:sfband!important}
body[data-xv4="1"] .sf-rank .sf-band::before{content:counter(sfband,decimal-leading-zero)!important;
  font-family:var(--num)!important;font-size:6.8pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--faint)!important;line-height:2!important}
body[data-xv4="1"] .sf-rank .sf-band.current::before{color:var(--fox-deep)!important}
body[data-xv4="1"] .sf-rank .sf-band b{font-size:10.6pt!important;letter-spacing:.04em!important}
body[data-xv4="1"] .sf-rank .sf-band-band{font-size:7.2pt!important}
body[data-xv4="1"] .sf-rank .sf-band-crit{font-size:8pt!important;line-height:1.72!important}
body[data-xv4="1"] .sf-rank .sf-band.current{background:#FFFCF7!important;box-shadow:inset 2pt 0 0 var(--fox-deep)!important}

/* —— 4.2 层次精讲：辨级账 —— */
body[data-xv4="1"] .sf-why-item{padding:3mm 4mm!important;grid-template-columns:10mm minmax(0,1fr)!important}
body[data-xv4="1"] .sf-why-h b{font-size:10.2pt!important;line-height:1.6!important}
body[data-xv4="1"] .sf-why-v{font-size:8.4pt!important;line-height:1.84!important;text-wrap:pretty!important}

/* —— 4.3 六维一句话：3×2 卡片 —— */
body[data-xv4="1"] .sf-six .sf-sx{padding:3mm 3.8mm!important;background:#fff!important;border-top:1.6pt solid var(--line2)!important}
body[data-xv4="1"] .sf-six .sf-sx:nth-child(-n+6){border-top-color:var(--line2)!important}
body[data-xv4="1"] .sf-six .sf-sx-dim{font-size:11pt!important}
body[data-xv4="1"] .sf-six .sf-sx-main{font-size:8.7pt!important;line-height:1.76!important;text-wrap:pretty!important}

/* —— 5.1–5.6 候选剖面 → 候选牌 —— */
body[data-xv4="1"] .sf-cands{display:flex!important;flex-direction:column!important;background:#fff!important;gap:0!important}
body[data-xv4="1"] .sf-cands .sf-cand.sf4-cand{
  position:relative!important;display:flex!important;flex-direction:column!important;gap:0!important;
  padding:3.6mm 4mm 3.8mm!important;background:#fff!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;box-shadow:none!important}
body[data-xv4="1"] .sf-cands .sf-cand.sf4-cand:last-child{border-bottom:0!important}
body[data-xv4="1"] .sf-cands .sf-cand.sf4-cand::before{content:""!important;position:absolute!important;
  left:0!important;top:0!important;bottom:0!important;width:2pt!important;background:var(--line2)!important}
body[data-xv4="1"] .sf-cands .sf-cand.top::before{background:var(--fox-deep)!important}
body[data-xv4="1"] .sf-cands .sf-cand.good::before{background:var(--jade-deep)!important}
body[data-xv4="1"] .sf-cands .sf-cand.blind::before{background:var(--cinnabar)!important}
body[data-xv4="1"] .sf-cand header{gap:2.6mm!important;padding:0 0 2mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .sf4-cand-no{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;
  letter-spacing:.04em!important;color:var(--faint)!important;line-height:1!important}
body[data-xv4="1"] .sf-cand-id{width:9mm!important;height:9mm!important;flex:0 0 9mm!important;border:1pt solid var(--fox-deep)!important;
  font-size:13.4pt!important;background:#FFFCF7!important}
body[data-xv4="1"] .sf-cand header b{font-size:12.6pt!important;line-height:1.44!important;letter-spacing:.03em!important}
body[data-xv4="1"] .sf-cand-prob{font-size:6.6pt!important;letter-spacing:.08em!important;padding:.25mm 1.8mm!important}
body[data-xv4="1"] .sf-cand-sub{margin:2mm 0 0!important;font-size:8.5pt!important;line-height:1.8!important;
  color:var(--muted)!important;text-wrap:pretty!important}
body[data-xv4="1"] .sf-cand-rows{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:0 8mm!important;margin-top:2mm!important}
body[data-xv4="1"] .sf-cr{grid-template-columns:16mm minmax(0,1fr)!important;gap:2.4mm!important;
  padding:1.6mm 0!important;border-bottom:.5pt dotted var(--line2)!important;align-items:baseline!important}
body[data-xv4="1"] .sf-cr>i{font-size:6.4pt!important;letter-spacing:.12em!important;color:var(--fox-deep)!important;line-height:1.7!important}
body[data-xv4="1"] .sf-cr-v b{font-size:9.2pt!important;line-height:1.62!important}
body[data-xv4="1"] .sf-cr-v span{font-size:7.4pt!important;line-height:1.7!important}
body[data-xv4="1"] .sf-cand + .source-p.point,body[data-xv4="1"] .sf-cands + .source-p.point{margin-top:2mm!important}

/* —— 5.7 命中概率分层：层牌表 —— */
body[data-xv4="1"] .sf-tier{grid-template-columns:26mm minmax(0,1fr)!important;padding:2.8mm 4mm!important}
body[data-xv4="1"] .sf-tier-stamp{font-size:10pt!important;min-width:16mm!important;text-align:center!important;padding:.35mm 1.6mm!important}
body[data-xv4="1"] .sf-tier-b b{font-size:10pt!important;line-height:1.58!important}
body[data-xv4="1"] .sf-tier-b span{font-size:7.8pt!important;line-height:1.68!important}

/* —— 5.8 不能确定的边界：界栏账 —— */
body[data-xv4="1"] .sf-bd{padding:2.8mm 4mm!important;grid-template-columns:32mm minmax(0,1fr)!important;gap:4mm!important}
body[data-xv4="1"] .sf-bd-k{font-size:6.7pt!important;letter-spacing:.12em!important}
body[data-xv4="1"] .sf-bd-v{font-size:8.4pt!important;line-height:1.82!important;text-wrap:pretty!important}

/* —— 7 确定性标注：四鉴谱（2×2 牙版） —— */
body[data-xv4="1"] .sf-cert{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body[data-xv4="1"] .sf-cert .sf-ct{padding:3.2mm 3.8mm 3.4mm!important;background:#fff!important;
  box-shadow:inset 0 1.8pt 0 var(--line2)!important}
body[data-xv4="1"] .sf-cert .sf-ct.ok{box-shadow:inset 0 1.8pt 0 var(--jade-deep)!important}
body[data-xv4="1"] .sf-cert .sf-ct.mid{box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
body[data-xv4="1"] .sf-cert .sf-ct.bad{box-shadow:inset 0 1.8pt 0 var(--cinnabar)!important}
body[data-xv4="1"] .sf-cert .sf-ct header b{font-size:10pt!important;letter-spacing:.04em!important}
body[data-xv4="1"] .sf-cert .sf-ct-row{font-size:7.8pt!important;line-height:1.72!important;padding:1.2mm 0!important;text-wrap:pretty!important}
body[data-xv4="1"] .sf-cert .sf-ct-row i{font-size:5.5pt!important;letter-spacing:.1em!important}
body[data-xv4="1"] .sf-cross .sf-xc-item{padding:3mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .sf-cross .sf-xc-h i{font-size:9.6pt!important}
body[data-xv4="1"] .sf-cross .sf-xc-b{font-size:8.3pt!important;line-height:1.8!important;text-wrap:pretty!important}

/* —— 8.2 交互三阶段 / 辨识两问 —— */
body[data-xv4="1"] .sf-flow{counter-reset:sffl!important}
body[data-xv4="1"] .sf-flow .sf-fl{position:relative!important;padding:3.4mm 3.8mm!important;background:#fff!important;
  box-shadow:inset 0 1.8pt 0 var(--ink)!important}
body[data-xv4="1"] .sf-flow .sf-fl::before{counter-increment:sffl!important;
  content:"0" counter(sffl)!important;position:absolute!important;right:3.4mm!important;top:2.4mm!important;
  font-family:var(--num)!important;font-size:16pt!important;font-weight:800!important;line-height:1!important;
  color:rgba(31,42,55,.08)!important;pointer-events:none!important}
body[data-xv4="1"] .sf-flow .sf-fl header b{font-size:10.8pt!important}
body[data-xv4="1"] .sf-flow .sf-fl-act{font-size:8pt!important;line-height:1.7!important;text-wrap:pretty!important}
body[data-xv4="1"] .sf-flow .sf-fl-go{font-size:8.2pt!important;line-height:1.72!important}
body[data-xv4="1"] .sf-qs .sf-q{padding:3.4mm 3.8mm!important;background:#fff!important;
  box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
body[data-xv4="1"] .sf-qs .sf-q header b{font-size:12pt!important}
body[data-xv4="1"] .sf-qs .sf-q-main{font-size:10.6pt!important;line-height:1.68!important;text-wrap:pretty!important}
body[data-xv4="1"] .sf-qs .sf-q-why{font-size:8pt!important;line-height:1.72!important}

/* —— 9.x 行动盘 / 白话总结 / 风险边界：字号回收 —— */
body[data-xv4="1"] .sf-talk .bh-lead{font-size:8.8pt!important;line-height:1.9!important;text-wrap:pretty!important}
body[data-xv4="1"] .sf-risk .vc-body .source-p{font-size:8.5pt!important;line-height:1.86!important;text-wrap:pretty!important}

@media (max-width:860px){
  body[data-xv4="1"] .sf-profile{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-xv4="1"] .sf4-condhead{display:none!important}
  body[data-xv4="1"] .sf4-condrow{grid-template-columns:8mm minmax(0,1fr)!important;gap:1mm 3mm!important}
  body[data-xv4="1"] .sf4-ck{grid-column:2!important}
  body[data-xv4="1"] .sf4-creq{grid-column:2!important}
  body[data-xv4="1"] .sf4-cnow{grid-column:2!important}
  body[data-xv4="1"] .sf4-cres{grid-column:2!important}
  body[data-xv4="1"] .sf-imp-grid>.sf-imp-card{flex:1 1 calc(50% - 1px)!important}
  body[data-xv4="1"] .sf-rank .sf-band{grid-template-columns:8mm 15mm 20mm minmax(0,1fr)!important}
  body[data-xv4="1"] .sf-rank .sf-band-cur{grid-column:2/5!important;justify-self:start!important}
  body[data-xv4="1"] .sf-cert{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sf-flow,body[data-xv4="1"] .sf-qs{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sf-six{grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .sf-profile{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sf-imp-grid>.sf-imp-card{flex:1 1 100%!important}
  body[data-xv4="1"] .sf-cand-rows{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sf-six{grid-template-columns:1fr!important}
  body[data-xv4="1"] .sf-rank .sf-band{grid-template-columns:8mm minmax(0,1fr)!important;row-gap:.5mm!important}
  body[data-xv4="1"] .sf-rank .sf-band-band,body[data-xv4="1"] .sf-rank .sf-band-crit,
  body[data-xv4="1"] .sf-rank .sf-band-cur{grid-column:2!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V4_BASE_CSS + "\n" + CSS_SF_V4

# ===== 灰底 1px 缝隙网格防空洞：末行最后一张卡片按余数列自动补位（v1.16.73） =====
CSS_SF_FILL = r"""
/* 带通栏题头的 3 列网格：子项数 mod 3 = 1 时末项占满整行；mod 3 = 2 时末项跨 2 列 */
body .sf-chuans>.sf-cap~:last-child:nth-child(3n+2),
body .sf-profile>.sf-cap~:last-child:nth-child(3n+2),
body .sf-blind>.sf-cap~:last-child:nth-child(3n+2),
body .sf-conds>.sf-cap~:last-child:nth-child(3n+2),
body .sf-flow>.sf-cap~:last-child:nth-child(3n+2),
body .sf-six>.sf-cap~:last-child:nth-child(3n+2),
body .sfv-chuans>.sf-cap~:last-child:nth-child(3n+2){grid-column:span 3!important}
body .sf-chuans>.sf-cap~:last-child:nth-child(3n),
body .sf-profile>.sf-cap~:last-child:nth-child(3n),
body .sf-blind>.sf-cap~:last-child:nth-child(3n),
body .sf-conds>.sf-cap~:last-child:nth-child(3n),
body .sf-flow>.sf-cap~:last-child:nth-child(3n),
body .sf-six>.sf-cap~:last-child:nth-child(3n),
body .sfv-chuans>.sf-cap~:last-child:nth-child(3n){grid-column:span 2!important}
/* 无题头的 3 列网格（六维画像表）：按子项数补位 */
body .sfv-dims>:last-child:nth-child(3n+1){grid-column:span 3!important}
body .sfv-dims>:last-child:nth-child(3n+2){grid-column:span 2!important}
/* 带通栏题头的 2 列网格（四层核验 / 辨识两问）：奇数项末项占满整行 */
body .sf-cert>.sf-cap~:last-child:nth-child(2n),
body .sf-qs>.sf-cap~:last-child:nth-child(2n){grid-column:span 2!important}
"""
CSS_V2 = CSS_V2 + "\n" + CSS_SF_FILL
