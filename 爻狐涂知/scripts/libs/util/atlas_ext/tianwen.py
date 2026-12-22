# -*- coding: utf-8 -*-
"""天文占 专属图鉴扩展（v2）。

统一题头 .tw-cap 与墨线框，重设计：观象图版（tw-pan）、读图三行（tw-legend）、
黄道星位图（tw-sky）+ 七政落位谱（tw-plate）、四余虚星（tw-rems）、相位吉凶谱
（tw-aspects）、断语等级阶梯（tw-tiers）、逐条拆解（tw-clauses）、流派分歧取否
（tw-divs）、断语三说（tw-says）、多维五件套（tw-dims）、分项评分（tw-rates）、
条件加乘（tw-conds）、趋吉避凶四则（tw-actions 趋吉盘 / tw-avoid 避凶盘 + 9.3 bh-summary +
9.4 step-line）、盘面影响总表（tw-impact）、无盘图声明（tw-gaps）、应期未给刻度（tw-timing）、
风险边界（tw-bound：verdict-card.art-vc-plain + art-note-line）；
并清理 def-list / art-ledger / zw-impact / div.tb 旧壳，既有签名类 tw-sky /
tw-rems / tw-plate 原样保留。
"""
import re
from bs4 import BeautifulSoup
from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag,
                      V3_BASE_CSS, xv_seal, xv_foot,
                      V4_BASE_CSS, xv4_activate, xv4_mark, xv4_caps, xv4_points)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 19 天文占：v2 专属图鉴（仅天文占注入；统一题头 / 观象图版 / 读图三行 / 黄道星位图 / 七政落位谱 / 四余虚星 / 相位吉凶谱 / 断语等级阶梯 / 逐条拆解 / 流派分歧 / 断语三说 / 多维五件套 / 分项评分 / 条件加乘 / 趋吉避凶（GOLD_UI_CSS 双翼行动盘）/ 盘面影响总表 / 无盘图声明 / 应期 / 风险边界） ===== */

/* —— 统一题头（.tw-cap） —— */
body .tw-cap,body figure.pan-card .pan-cap.tw-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;margin:0!important;padding:2.2mm 4mm 1.6mm!important;background:var(--paper-warm)!important;border:0!important;border-bottom:.5pt solid var(--line)!important;border-radius:0!important;text-align:left!important;color:var(--ink)!important}
body .tw-cap b,body figure.pan-card .pan-cap.tw-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .tw-cap b::before,body figure.pan-card .pan-cap.tw-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .tw-cap span,body figure.pan-card .pan-cap.tw-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .tw-legend,body .tw-rems,body .tw-aspects,body .tw-tiers,body .tw-clauses,
body .tw-divs,body .tw-says,body .tw-dims,body .tw-rates,body .tw-conds,
body .tw-impact,body .tw-gaps,body .tw-timing,
body .tw-wrap,body figure.pan-card.tw-pan{margin:3mm 0 5.6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body details.imp-more .tw-impact{margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important}

/* —— 1.4 观象图版（figure.pan-card.tw-pan） —— */
body figure.pan-card.tw-pan .tw-list{display:flex!important;flex-direction:column!important;margin:0!important;padding:0!important}
body figure.pan-card.tw-pan .tw-item{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body figure.pan-card.tw-pan .tw-item:first-child{border-top:0!important}
body figure.pan-card.tw-pan .tw-item:last-child{border-bottom:0!important}
body figure.pan-card.tw-pan .tw-item.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body figure.pan-card.tw-pan .tw-item.xiong{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body figure.pan-card.tw-pan .tw-item.mix{box-shadow:inset 2pt 0 0 var(--ochre)!important}
body figure.pan-card.tw-pan .tw-no{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.15!important}
body figure.pan-card.tw-pan .tw-item.ji .tw-no{color:var(--jade-deep)!important}
body figure.pan-card.tw-pan .tw-item.xiong .tw-no{color:var(--cinnabar)!important}
body figure.pan-card.tw-pan .tw-item.mix .tw-no{color:var(--ochre)!important}
body figure.pan-card.tw-pan .tw-body b{display:block!important;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.7!important}
body figure.pan-card.tw-pan .tw-body span{display:block!important;margin-top:.9mm!important;font-size:8pt!important;color:var(--muted)!important;line-height:1.75!important}

/* —— 1.1 黄道星位图（tw-sky） —— */
body .tw-wrap .tw-sky{position:relative!important;margin:0!important;padding:0 0 3.2mm!important;border:0!important;background:var(--paper)!important}
body .tw-sky .tw-sky-band{position:relative!important;margin:0 4mm!important;padding-top:2.6mm!important}
body .tw-sky .tw-zsigns{display:grid!important;grid-template-columns:repeat(12,minmax(0,1fr))!important;border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line2)!important;background:var(--paper-deep)!important}
body .tw-sky .tw-zsign{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.3mm!important;padding:1.6mm 0 1.3mm!important;border-right:.5pt dotted var(--line2)!important}
body .tw-sky .tw-zsign:last-child{border-right:0!important}
body .tw-sky .tw-zsign b{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;color:var(--ink2)!important;white-space:nowrap!important}
body .tw-sky .tw-zsign em{font-style:normal!important;font-family:var(--num)!important;font-size:5.4pt!important;color:var(--faint)!important}
body .tw-sky .tw-sky-track{position:relative!important;height:46mm!important;margin-top:0!important;background:repeating-linear-gradient(90deg,transparent 0 calc(8.3333% - .5pt),var(--line) calc(8.3333% - .5pt) 8.3333%)!important}
body .tw-sky .tw-mk{position:absolute!important;display:flex!important;flex-direction:column!important;align-items:center!important;gap:.4mm!important;transform:translateX(-50%)!important;text-align:center!important}
body .tw-sky .tw-mk.l0{top:2mm!important}
body .tw-sky .tw-mk.l1{top:16.2mm!important}
body .tw-sky .tw-mk.l2{top:30.4mm!important}
body .tw-sky .tw-mk i{position:relative!important;z-index:1!important;display:block!important;width:2.8mm!important;height:2.8mm!important;border:1pt solid var(--fox-deep)!important;background:var(--fox-soft)!important;transform:rotate(45deg)!important}
body .tw-sky .tw-mk.lv-miao i{border-color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .tw-sky .tw-mk.lv-wang i{border-color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .tw-sky .tw-mk.lv-xian i{border-color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .tw-sky .tw-mk b{position:relative!important;z-index:1!important;margin-top:.4mm!important;padding:.2mm 1.4mm!important;border:.5pt solid var(--line2)!important;background:var(--paper)!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:700!important;color:var(--ink)!important;white-space:nowrap!important;line-height:1.4!important}
body .tw-sky .tw-mk.lv-xian b{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .tw-sky .tw-mk em{font-style:normal!important;font-family:var(--num)!important;font-size:5.8pt!important;color:var(--muted)!important;white-space:nowrap!important}

/* —— 1.1 七政落位谱（tw-plate） —— */
body .tw-plate{display:flex!important;flex-direction:column!important;margin:0!important;border:0!important;border-top:1pt solid var(--ink)!important;background:var(--paper)!important}
body .tw-plate .tw-phead,body .tw-plate .tw-prow{display:grid!important;grid-template-columns:22mm 34mm 38mm 16mm minmax(0,1fr)!important;gap:0 4mm!important;align-items:center!important;padding:2.6mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
body .tw-plate .tw-phead{padding:1.6mm 4mm!important;background:var(--paper-deep)!important;border-bottom:.5pt solid var(--line2)!important}
body .tw-plate .tw-phead span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important}
body .tw-plate .tw-prow:last-child{border-bottom:0!important}
body .tw-plate .tw-prow.lv-xian{box-shadow:inset 2pt 0 0 var(--cinnabar)!important;background:var(--cin-wash)!important}
body .tw-plate .tw-prow.lv-miao{box-shadow:inset 2pt 0 0 var(--ochre)!important}
body .tw-plate .tw-prow.lv-wang{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .tw-plate .tw-pname{display:flex!important;flex-direction:column!important;gap:.4mm!important;min-width:0!important}
body .tw-plate .tw-pname b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.3!important}
body .tw-plate .tw-prow.lv-xian .tw-pname b{color:var(--cinnabar)!important}
body .tw-plate .tw-prow.lv-miao .tw-pname b{color:var(--ochre)!important}
body .tw-plate .tw-pname em{font-style:normal!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important}
body .tw-plate .tw-pdeg{display:flex!important;flex-direction:column!important;gap:.2mm!important;min-width:0!important}
body .tw-plate .tw-pdeg b{font-family:var(--num)!important;font-size:10pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.3!important}
body .tw-plate .tw-pdeg em{font-style:normal!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .tw-plate .tw-pdeg span{font-family:var(--num)!important;font-size:6.8pt!important;color:var(--muted)!important}
body .tw-plate .tw-palace{display:flex!important;flex-direction:column!important;gap:.2mm!important;min-width:0!important}
body .tw-plate .tw-palace b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;color:var(--ink)!important;line-height:1.45!important}
body .tw-plate .tw-palace span{font-size:6.8pt!important;color:var(--muted)!important}
body .tw-plate .tw-lv{justify-self:start!important;font-style:normal!important;font-size:7pt!important;font-weight:700!important;letter-spacing:.06em!important;padding:.1mm 1.4mm!important;border:.5pt solid var(--line2)!important;border-radius:0!important;color:var(--muted)!important;white-space:nowrap!important;background:var(--paper)!important}
body .tw-plate .tw-lv.miao{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .tw-plate .tw-lv.wang{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .tw-plate .tw-lv.xian{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .tw-plate .tw-meaning{font-size:7.8pt!important;line-height:1.62!important;color:var(--ink2)!important;min-width:0!important}
body .tw-plate .tw-meaning i{font-style:normal!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-right:1.2mm!important}

/* —— 1.1 读图三行（tw-legend） —— */
body .tw-legend{display:flex!important;flex-direction:column!important}
body .tw-legend .tw-lg{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-legend .tw-lg:last-child{border-bottom:0!important}
body .tw-legend .tw-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .tw-legend .tw-lg-k::before{content:""!important;flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .tw-legend .tw-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:500!important;line-height:1.8!important;color:var(--ink2)!important}
body .tw-legend .tw-lg-v b{color:var(--ink)!important;font-weight:700!important}

/* —— 1.2 四余虚星（tw-rems） —— */
body .tw-rems{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important;align-items:stretch!important}
body .tw-rems .tw-cap{grid-column:1/-1!important}
body .tw-rems .tw-rem{display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 4mm 2.8mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-rems .tw-rem:nth-of-type(odd){border-right:.5pt solid var(--line)!important}
body .tw-rems .tw-rem:nth-last-of-type(-n+2){border-bottom:0!important}
body .tw-rems .tw-rem header{display:flex!important;align-items:baseline!important;gap:1.8mm!important;padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .tw-rems .tw-rem header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.04em!important}
body .tw-rems .tw-rem header em{margin-left:auto!important;font-style:normal!important;font-size:6.2pt!important;font-weight:700!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .tw-rems .tw-rem-pos{display:flex!important;align-items:baseline!important;gap:1.8mm!important;padding:1.2mm 0 .9mm!important}
body .tw-rems .tw-rem-pos b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .tw-rems .tw-rem-pos em{font-style:normal!important;font-size:6.8pt!important;color:var(--muted)!important}
body .tw-rems .tw-rem-row{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:1.6mm!important;padding:.8mm 0!important;border-top:.5pt dotted var(--line2)!important;font-size:6.8pt!important;color:var(--ink2)!important}
body .tw-rems .tw-rem-row i{font-style:normal!important;font-size:5.4pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body .tw-rems .tw-rem p{margin:auto 0 0!important;padding-top:1.2mm!important;border-top:.5pt solid var(--line)!important;font-size:7.4pt!important;line-height:1.64!important;color:var(--muted)!important}
body .tw-rems .tw-rem p i{font-style:normal!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-right:1.2mm!important}

/* —— 1.3 相位吉凶谱（tw-aspects） —— */
body .tw-aspects{display:flex!important;flex-direction:column!important}
body .tw-aspects .tw-asp{display:grid!important;grid-template-columns:32mm 30mm minmax(0,1fr)!important;gap:0 4.4mm!important;align-items:start!important;padding:2.8mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-aspects .tw-asp:last-child{border-bottom:0!important}
body .tw-aspects .tw-asp.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .tw-aspects .tw-asp.xiong{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .tw-aspects .tw-asp-h{display:flex!important;flex-direction:column!important;gap:.5mm!important}
body .tw-aspects .tw-asp-h b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.3!important}
body .tw-aspects .tw-asp-h em{font-style:normal!important;font-size:7pt!important;font-weight:700!important;letter-spacing:.04em!important;padding:.05mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;align-self:flex-start!important;white-space:nowrap!important}
body .tw-aspects .tw-asp-h em.ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .tw-aspects .tw-asp-h em.xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .tw-aspects .tw-asp-h span{font-size:6.8pt!important;line-height:1.55!important;color:var(--muted)!important}
body .tw-aspects .tw-asp-x{display:flex!important;flex-direction:column!important;gap:.2mm!important}
body .tw-aspects .tw-asp-x b{font-family:var(--num)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.3!important}
body .tw-aspects .tw-asp-x span{font-size:6.8pt!important;color:var(--muted)!important}
body .tw-aspects .tw-asp-read{margin:0!important;font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.75!important;color:var(--ink2)!important}

/* —— 3.2 断语等级阶梯（tw-tiers） —— */
body .tw-tiers{display:flex!important;flex-direction:column!important}
body .tw-tiers .tw-tier{display:grid!important;grid-template-columns:9mm 34mm minmax(0,1fr) 26mm!important;gap:0 3.6mm!important;align-items:center!important;padding:2.8mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-tiers .tw-tier:last-child{border-bottom:0!important}
body .tw-tiers .tw-tier.low{box-shadow:inset 2pt 0 0 var(--fox-deep)!important;background:var(--fox-wash)!important}
body .tw-tiers .tw-tier.mid{box-shadow:inset 2pt 0 0 var(--ochre)!important}
body .tw-tiers .tw-tier.high{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .tw-tiers .tw-tier-no{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;color:var(--faint)!important}
body .tw-tiers .tw-tier-k{display:flex!important;align-items:center!important;gap:1.6mm!important;flex-wrap:wrap!important}
body .tw-tiers .tw-tier-k b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important}
body .tw-tiers .tw-tier-stamp{font-style:normal!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.05mm 1.2mm!important;border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;white-space:nowrap!important}
body .tw-tiers .tw-tier-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .tw-tiers .tw-tier-bar{height:1.4mm!important;background:var(--line)!important}
body .tw-tiers .tw-tier-bar i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body .tw-tiers .tw-tier.mid .tw-tier-bar i{background:var(--ochre)!important}
body .tw-tiers .tw-tier.high .tw-tier-bar i{background:var(--cinnabar)!important}

/* —— 3.x 逐条拆解（tw-clauses） —— */
body .tw-clauses{display:flex!important;flex-direction:column!important}
body .tw-clauses .tw-clause{display:grid!important;grid-template-columns:9mm minmax(0,1fr)!important;gap:0 3mm!important;align-items:start!important;padding:2.6mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-clauses .tw-clause:last-child{border-bottom:0!important}
body .tw-clauses .tw-clause-no{font-family:var(--num)!important;font-size:8.4pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.9!important}
body .tw-clauses .tw-clause.ji .tw-clause-no{color:var(--jade-deep)!important}
body .tw-clauses .tw-clause.xiong .tw-clause-no{color:var(--cinnabar)!important}
body .tw-clauses .tw-clause-main{min-width:0!important}
body .tw-clauses .tw-clause-k{display:block!important;margin-bottom:.4mm!important;font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.6!important}
body .tw-clauses .tw-clause-v{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:500!important;line-height:1.8!important;color:var(--ink2)!important}

/* —— 4.1 / 4.2 流派分歧取否（tw-divs） —— */
body .tw-divs{display:flex!important;flex-direction:column!important}
body .tw-divs .tw-div{padding:2.8mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-divs .tw-div:last-child{border-bottom:0!important}
body .tw-divs .tw-div:not(.off){box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .tw-divs .tw-div header{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:1mm 2.4mm!important;padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .tw-divs .tw-div header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;color:var(--ink)!important}
body .tw-divs .tw-div-level{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;color:var(--ink2)!important}
body .tw-divs .tw-div-stamp{margin-left:auto!important;font-style:normal!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.1em!important;padding:.05mm 1.4mm!important;border:.5pt solid var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important;white-space:nowrap!important}
body .tw-divs .tw-div.off .tw-div-stamp{border-color:var(--line2)!important;color:var(--faint)!important;background:transparent!important}
body .tw-divs .tw-div-why{padding:1mm 0!important;font-size:7.6pt!important;line-height:1.7!important;color:var(--muted)!important}
body .tw-divs .tw-div-why i,body .tw-divs .tw-div-take i{font-style:normal!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .tw-divs .tw-div-take{padding:1mm 0 0 2.4mm!important;border-left:1.8pt solid var(--jade-deep)!important;font-size:7.8pt!important;line-height:1.72!important;color:var(--ink2)!important}
body .tw-divs .tw-div.off .tw-div-take{border-left-color:var(--line2)!important}
body .tw-divs .tw-div-take b{color:var(--ink)!important}

/* —— 4.3 断语三说（tw-says） —— */
body .tw-says{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;align-items:stretch!important;background:var(--line)!important}
body .tw-says .tw-cap{grid-column:1/-1!important}
body .tw-says .tw-say{display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 3.8mm 2.8mm!important;border:0!important;background:var(--paper)!important}
body .tw-says .tw-say.take{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .tw-says .tw-say.off{box-shadow:inset 0 2pt 0 var(--line2)!important}
body .tw-says .tw-say header{padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .tw-says .tw-say header b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .tw-says .tw-say-main{padding:1.4mm 0 1.2mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:600!important;line-height:1.62!important;color:var(--ink)!important}
body .tw-says .tw-say-why{padding:1mm 0!important;border-top:.5pt dotted var(--line2)!important;font-size:7.2pt!important;line-height:1.66!important;color:var(--muted)!important}
body .tw-says .tw-say-why i,body .tw-says .tw-say-take i{font-style:normal!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .tw-says .tw-say-take{margin:auto 0 0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;font-size:7.6pt!important;line-height:1.68!important;color:var(--ink2)!important}

/* —— 5.1–5.5 多维五件套（tw-dims） —— */
body .tw-dims{display:flex!important;flex-direction:column!important}
body .tw-dims .tw-dim{display:block!important;padding:0!important;border:0!important;border-bottom:.5pt solid var(--line2)!important;background:var(--paper)!important}
body .tw-dims .tw-dim:last-child{border-bottom:0!important}
body .tw-dims .tw-dim h3.tw-dim-h{display:flex!important;align-items:center!important;flex-wrap:wrap!important;gap:0 3mm!important;margin:0!important;padding:2.4mm 4mm 2.2mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-warm)!important;font-family:var(--serif)!important}
body .tw-dims .tw-dim h3.tw-dim-h .h3-plate,body .tw-dims .tw-dim h3.tw-dim-h .h3-plate.long{display:inline-flex!important;align-items:baseline!important;gap:2.4mm!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important}
body .tw-dims .tw-dim h3.tw-dim-h .h3-n{color:var(--fox-deep)!important;font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;letter-spacing:.04em!important}
body .tw-dims .tw-dim h3.tw-dim-h .h3-t{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--ink)!important}
body .tw-dims .tw-dim .verdict-card{display:block!important;margin:0!important;padding:0!important;border:0!important;background:var(--paper)!important;box-shadow:none!important;overflow:visible!important}
body .tw-dims .tw-dim .verdict-card .vc-head,body .tw-dims .tw-dim .verdict-card .art-vc-head-mini{display:block!important;padding:2.6mm 4mm 2.2mm!important;border:0!important;border-bottom:.5pt dotted var(--line2)!important;background:var(--paper)!important}
body .tw-dims .tw-dim .verdict-card .vc-head > span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;padding:0!important;background:none!important;color:var(--fox-deep)!important;font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:700!important;letter-spacing:.18em!important}
body .tw-dims .tw-dim .verdict-card .vc-head .vc-conclusion{margin-top:1.4mm!important;font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;line-height:1.85!important;color:var(--ink)!important}
body .tw-dims .tw-dim .verdict-card .vc-body{padding:0 4mm!important;background:var(--paper)!important}

/* —— 6.1 分项评分（tw-rates） —— */
body .tw-rates{display:grid!important;grid-template-columns:1fr 1fr!important;gap:1px!important;align-items:stretch!important;background:var(--line)!important}
body .tw-rates .tw-cap{grid-column:1/-1!important}
body .tw-rates .tw-rate{display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 4mm 2.8mm!important;border:0!important;background:var(--paper)!important}
body .tw-rates .tw-rate header{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.4mm 2mm!important;padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .tw-rates .tw-rate header b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;color:var(--ink)!important}
body .tw-rates .tw-rate header span{font-size:6.8pt!important;color:var(--muted)!important}
body .tw-rates .tw-rate-score{display:flex!important;align-items:baseline!important;gap:1.4mm!important;padding:1.4mm 0 1mm!important}
body .tw-rates .tw-rate-score b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1!important}
body .tw-rates .tw-rate-score em{font-style:normal!important;font-family:var(--num)!important;font-size:8pt!important;color:var(--muted)!important}
body .tw-rates .tw-rate-track{height:1.6mm!important;background:var(--line)!important;margin-bottom:1.2mm!important}
body .tw-rates .tw-rate-track i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body .tw-rates .tw-rate-why{margin:0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;font-size:7.6pt!important;line-height:1.7!important;color:var(--ink2)!important}
body .tw-rates .tw-rate-up,body .tw-rates .tw-rate-dn{margin:.9mm 0 0!important;font-size:7pt!important;line-height:1.66!important;color:var(--muted)!important}
body .tw-rates .tw-rate-up i,body .tw-rates .tw-rate-dn i{font-style:normal!important;font-size:5.4pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .tw-rates .tw-total{grid-column:1/-1!important;display:flex!important;align-items:baseline!important;gap:3mm!important;padding:2.4mm 4mm!important;margin:0!important;border:0!important;background:var(--paper-warm)!important}
body .tw-rates .tw-total i{font-style:normal!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .tw-rates .tw-total b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1!important}
body .tw-rates .tw-total em{font-style:normal!important;font-family:var(--num)!important;font-size:8pt!important;color:var(--muted)!important}
body .tw-rates .tw-total span{margin-left:auto!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:600!important;color:var(--ink)!important;padding:.1mm 1.6mm!important;border:.5pt solid var(--fox-deep)!important}

/* —— 6.2 条件加乘（tw-conds） —— */
body .tw-conds{display:flex!important;flex-direction:column!important}
body .tw-conds .tw-cond{display:grid!important;grid-template-columns:9mm minmax(0,1fr)!important;gap:0 3mm!important;align-items:start!important;padding:2.8mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-conds .tw-cond:last-child{border-bottom:0!important}
body .tw-conds .tw-cond.xiong{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .tw-conds .tw-cond.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .tw-conds .tw-cond-no{font-family:var(--num)!important;font-size:8.4pt!important;font-weight:700!important;color:var(--faint)!important;line-height:1.9!important}
body .tw-conds .tw-cond-b{min-width:0!important}
body .tw-conds .tw-cond-h{display:flex!important;align-items:center!important;gap:1.8mm!important;margin-bottom:1mm!important}
body .tw-conds .tw-cond-tag{font-style:normal!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;padding:.05mm 1.3mm!important;border:.5pt solid var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-wash)!important}
body .tw-conds .tw-cond-k{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .tw-conds .tw-cond-v{display:flex!important;align-items:stretch!important;flex-wrap:wrap!important;gap:0 2.4mm!important}
body .tw-conds .tw-cond-src{flex:1 1 40%!important;min-width:0!important;font-family:var(--serif)!important;font-size:8.3pt!important;line-height:1.78!important;color:var(--ink2)!important}
body .tw-conds .tw-cond-arrow{flex:0 0 auto!important;align-self:center!important;font-style:normal!important;font-size:9pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .tw-conds .tw-cond-dst{flex:1 1 46%!important;min-width:0!important;padding:.6mm 0 .6mm 2.4mm!important;border-left:1.6pt solid var(--jade-deep)!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.75!important;color:var(--ink)!important}
body .tw-conds .tw-cond.xiong .tw-cond-dst{border-left-color:var(--cinnabar)!important}

/* —— 趋吉避凶 9.1 趋吉 / 9.2 避凶：金标双翼行动盘（.art-board 见 GOLD_UI_CSS；tw-actions / tw-avoid 仅作附加根类） —— */

/* —— 盘面影响总表（tw-impact） —— */
body .tw-impact{display:flex!important;flex-direction:column!important}
body .tw-impact .tw-iw-spectrum{padding:2.8mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line2)!important;background:var(--paper-warm)!important}
body .tw-impact .tw-iw-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;margin-bottom:1.8mm!important}
body .tw-impact .tw-iw-top b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.08em!important}
body .tw-impact .tw-iw-top span{font-size:6.4pt!important;color:var(--muted)!important}
body .tw-impact .tw-iw-bar{display:flex!important;height:2.4mm!important;gap:1px!important;margin-bottom:1.4mm!important}
body .tw-impact .tw-iw-bar i{display:block!important;height:100%!important;background:var(--line2)!important}
body .tw-impact .tw-iw-bar i.foxt{background:var(--fox-deep)!important}
body .tw-impact .tw-iw-bar i.jade{background:var(--jade-deep)!important}
body .tw-impact .tw-iw-bar i.ochre{background:var(--ochre)!important}
body .tw-impact .tw-iw-bar i.mute{background:var(--faint)!important}
body .tw-impact .tw-iw-legend{display:flex!important;flex-wrap:wrap!important;gap:1mm 4mm!important}
body .tw-impact .tw-iw-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;font-size:6.4pt!important;color:var(--muted)!important}
body .tw-impact .tw-iw-legend span i{display:inline-block!important;width:2.4mm!important;height:1.4mm!important;background:var(--line2)!important}
body .tw-impact .tw-iw-legend span.foxt i{background:var(--fox-deep)!important}
body .tw-impact .tw-iw-legend span.jade i{background:var(--jade-deep)!important}
body .tw-impact .tw-iw-legend span.mute i{background:var(--faint)!important}
body .tw-impact .tw-iw-legend span b{font-family:var(--num)!important;font-size:7pt!important;color:var(--ink)!important}
body .tw-impact .tw-iw-group{display:block!important;margin:0!important;padding:0!important;border:0!important}
body .tw-impact .tw-iw-ghead{display:flex!important;align-items:baseline!important;gap:1.6mm!important;padding:1.8mm 4mm 1.4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-deep)!important}
body .tw-impact .tw-iw-group + .tw-iw-group .tw-iw-ghead{border-top:.5pt solid var(--line)!important}
body .tw-impact .tw-iw-ghead b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.06em!important}
body .tw-impact .tw-iw-ghead span{font-size:6.4pt!important;color:var(--muted)!important}
body .tw-impact .tw-iw-grid{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;gap:1px!important;background:var(--line)!important}
body .tw-impact .tw-iw-card{display:flex!important;flex-direction:column!important;flex:1 1 calc(50% - .5px)!important;min-width:calc(50% - .5px)!important;padding:2.6mm 4mm 2.4mm!important;border:0!important;background:var(--paper)!important;box-shadow:none!important}
body .tw-impact .tw-iw-card.foxt{box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .tw-impact .tw-iw-card.jade{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .tw-impact .tw-iw-card.mute{box-shadow:inset 2pt 0 0 var(--line2)!important}
body .tw-impact .tw-iw-card header{display:flex!important;align-items:center!important;gap:1.8mm!important;margin-bottom:.8mm!important}
body .tw-impact .tw-iw-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;color:var(--faint)!important}
body .tw-impact .tw-iw-tag{font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;padding:.05mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:var(--paper)!important}
body .tw-impact .tw-iw-card.foxt .tw-iw-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .tw-impact .tw-iw-card.jade .tw-iw-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .tw-impact .tw-iw-card h5{margin:0 0 .4mm!important;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.02em!important;line-height:1.5!important}
body .tw-impact .tw-iw-val{display:block!important;font-family:var(--num)!important;font-size:7.4pt!important;color:var(--ink2)!important;line-height:1.6!important}
body .tw-impact .tw-iw-desc{margin:auto 0 0!important;padding-top:.8mm!important;border-top:.5pt dotted var(--line2)!important;font-size:7pt!important;line-height:1.65!important;color:var(--muted)!important}

/* —— 附一 无盘图声明（tw-gaps） —— */
body .tw-gaps{display:flex!important;flex-direction:column!important}
body .tw-gaps .tw-gap-row{padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .tw-gaps .tw-gap-row:last-child{border-bottom:0!important}
body .tw-gaps .tw-gap-row .source-p{margin:0!important;padding:0!important;border:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;line-height:1.85!important;color:var(--ink2)!important}
body .tw-gaps .tw-gap-row .source-p + .source-p{margin-top:1.6mm!important}

/* —— 应期未给刻度（tw-timing） —— */
body .tw-timing{display:block!important}
body .tw-timing .art-no-forecast{margin:0!important;padding:3mm 4mm!important;border:0!important;background:var(--paper)!important;font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.85!important;color:var(--ink2)!important}

/* —— 风险边界 9.x：金标 verdict-card.art-vc-plain（.tw-bound 仅作附加根类，见 GOLD_UI_CSS） —— */

/* —— 窄屏只重排，不隐藏内容 —— */
@media screen and (max-width:760px){
 body .tw-cap,body figure.pan-card .pan-cap.tw-cap{padding:2mm 3mm 1.4mm!important}
 body figure.pan-card.tw-pan .tw-item{padding:2.4mm 3mm!important;grid-template-columns:10mm minmax(0,1fr)!important}
 body .tw-plate .tw-phead,body .tw-plate .tw-prow{display:grid!important;grid-template-columns:1fr 1fr!important;row-gap:1mm!important;padding:2.2mm 3mm!important}
 body .tw-sky .tw-mk b{font-size:7pt!important}
 body .tw-legend .tw-lg{grid-template-columns:18mm minmax(0,1fr)!important;padding:2.4mm 3mm!important}
 body .tw-rems{grid-template-columns:1fr!important}
 body .tw-rems .tw-rem{border-right:0!important;border-bottom:.5pt solid var(--line)!important;padding:2.6mm 3mm!important}
 body .tw-rems .tw-rem:last-of-type{border-bottom:0!important}
 body .tw-aspects .tw-asp{grid-template-columns:1fr!important;gap:1mm!important;padding:2.4mm 3mm!important}
 body .tw-aspects .tw-asp-x{flex-direction:row!important;align-items:baseline!important;gap:2mm!important}
 body .tw-tiers .tw-tier{grid-template-columns:8mm minmax(0,1fr)!important;row-gap:1mm!important;padding:2.4mm 3mm!important}
 body .tw-tiers .tw-tier-v,body .tw-tiers .tw-tier-bar{grid-column:2!important}
 body .tw-clauses .tw-clause{padding:2.4mm 3mm!important}
 body .tw-divs .tw-div{padding:2.4mm 3mm!important}
 body .tw-says{grid-template-columns:1fr!important}
 body .tw-says .tw-say{padding:2.6mm 3mm!important}
 body .tw-dims .tw-dim h3.tw-dim-h{padding:2.2mm 3mm 2mm!important}
 body .tw-dims .tw-dim .verdict-card .vc-head,body .tw-dims .tw-dim .verdict-card .art-vc-head-mini{padding:2.2mm 3mm 2mm!important}
 body .tw-dims .tw-dim .verdict-card .vc-body{padding:0 3mm!important}
 body .tw-rates{grid-template-columns:1fr!important}
 body .tw-rates .tw-rate{padding:2.6mm 3mm!important}
 body .tw-conds .tw-cond{padding:2.4mm 3mm!important}
 body .tw-conds .tw-cond-v{flex-direction:column!important;gap:1mm!important}
 body .tw-conds .tw-cond-dst{border-left:0!important;border-top:.5pt solid var(--line)!important;padding:.8mm 0 0!important}
 body .tw-impact .tw-iw-card{flex:1 1 100%!important;min-width:100%!important}
 body .tw-impact .tw-iw-legend{gap:1mm 3mm!important}
 body .tw-gaps .tw-gap-row,body .tw-timing .art-no-forecast{padding:2.6mm 3mm!important}
}
"""

_LV_CLS = {"庙": "miao", "旺": "wang", "陷": "xian", "平": ""}


# ---------------------------------------------------------------- 通用读取

def _h3_blocks(h3):
    out = []
    s = h3.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        out.append(s)
        s = s.find_next_sibling()
    return out


def _h3_title(h3):
    if h3 is None:
        return ""
    t = h3.select_one(".h3-t")
    if t is not None:
        return txt(t)
    return re.sub(r"^\d+(?:\.\d+)?\s*", "", txt(h3)).strip()


def _plate_info(soup):
    rows = []
    for row in soup.select(".tw-plate .tw-prow"):
        name = txt(row.select_one(".tw-pname b"))
        lv = txt(row.select_one(".tw-lv"))
        deg_el = row.select_one(".tw-pdeg b")
        m = re.search(r"-?\d+(?:\.\d+)?", txt(deg_el))
        d = float(m.group(0)) if m else None
        pal = txt(row.select_one(".tw-palace b"))
        sub = txt(row.select_one(".tw-palace span"))
        xiu = sub.split("·")[-1].strip() if "·" in sub else ""
        rows.append({"name": name, "lv": lv, "deg": d, "pal": pal, "sub": sub,
                     "xiu": xiu, "cls": _LV_CLS.get(lv, ""), "el": row})
    return rows


def _cap(tag, title, sub, cls="tw-cap"):
    return (f'<div class="{cls}"><b>{esc(title)}</b><span>{esc(sub)}</span></div>')


# ---------------------------------------------------------------- 1.1–1.4 盘面

def _pan(soup):
    fig = soup.select_one("figure.pan-card.pn-xiang") or soup.select_one("figure.pan-card")
    if fig is None:
        return
    cls = list(fig.get("class") or [])
    if "tw-pan" not in cls:
        fig["class"] = cls + ["tw-pan"]
    items = fig.select(".tw-item")
    capel = fig.find("figcaption", class_="pan-cap")
    if capel is not None:
        old = txt(capel) or "象目"
        title = old if "关键" in old else (old + " · 关键天象特征")
        sub = "一眼摘要 · 共 %d 目 —— 先看关键天象，再逐条落到原文与断语" % len(items)
        capel.clear()
        capel["class"] = ["pan-cap", "tw-cap"]
        for node in frag(f'<b>{esc(title)}</b><span>{esc(sub)}</span>'):
            capel.append(node)
    for it in items:
        head_el = it.find("b")
        ht = txt(head_el)
        base_ht = ht.replace("不属同宫", "")
        has_ji = "无五星聚" not in ht and any(k in base_ht for k in ("六合", "拱", "同宫", "相合"))
        has_x = any(k in ht for k in ("陷", "相刑", "守张", "刑"))
        tone = "mix" if (has_ji and has_x) else ("ji" if has_ji else ("xiong" if has_x else ""))
        if tone:
            ic = list(it.get("class") or [])
            if tone not in ic:
                it["class"] = ic + [tone]


def _sky_plate(soup, rows):
    sky = soup.select_one(".tw-sky")
    if sky is not None:
        head = sky.select_one(".tw-sky-head")
        if head is not None:
            hs = list(head.get("class") or [])
            if "tw-cap" not in hs:
                head["class"] = hs + ["tw-cap"]
            head.clear()
            for node in frag(
                    '<b>黄道星位图</b><span>回归黄经 0°–360° · 七政落点 —— 十二宫各 30°，三带错落</span>'):
                head.append(node)
        lv_map = {r["name"]: r["cls"] for r in rows}
        for mk in sky.select(".tw-mk"):
            nm = txt(mk.find("b"))
            c = lv_map.get(nm, "")
            if c:
                mc = list(mk.get("class") or [])
                if ("lv-" + c) not in mc:
                    mk["class"] = mc + ["lv-" + c]
    plate = soup.select_one(".tw-plate")
    if plate is not None:
        n = len(rows)
        xian = [r["name"] for r in rows if r["lv"] == "陷"]
        sub = "共 %d 曜 · 回归 / 恒星双黄经 · 宫 · 支 · 宿 · 庙旺 · 古义" % n
        if xian:
            sub += " —— 陷落：" + "、".join(xian)
        cap(plate, "七政落位谱", sub, "tw-cap")
        for r in rows:
            if r["cls"]:
                rc = list(r["el"].get("class") or [])
                if ("lv-" + r["cls"]) not in rc:
                    r["el"]["class"] = rc + ["lv-" + r["cls"]]


def _legend(soup, rows):
    wrap = soup.select_one(".tw-wrap")
    if wrap is None or not rows:
        return
    wrap.insert_after(soup_of('<div class="tw-legend"><div class="tw-cap"><b>读图三行</b>'
                              '<span>读法 · 符号 · 本术要点 —— 黄道星位图与七政落位谱怎么看</span></div></div>'))
    box = wrap.find_next_sibling()
    if box is None:
        return
    n = len(rows)
    by = {"庙": [], "旺": [], "陷": [], "平": []}
    for r in rows:
        by.setdefault(r["lv"], []).append(r["name"])
    lv_bits = []
    if by.get("陷"):
        lv_bits.append("陷 %d（%s）" % (len(by["陷"]), "、".join(by["陷"])))
    else:
        lv_bits.append("无陷落星")
    for k in ("庙", "旺"):
        if by.get(k):
            lv_bits.append("%s %d（%s）" % (k, len(by[k]), "、".join(by[k])))
    if by.get("平"):
        lv_bits.append("平 %d" % len(by["平"]))
    degs = sorted([r for r in rows if r["deg"] is not None], key=lambda r: r["deg"])
    near = ""
    if len(degs) >= 2:
        best = None
        for a, b in zip(degs, degs[1:]):
            d = b["deg"] - a["deg"]
            if best is None or d < best[0]:
                best = (d, a, b)
        if best:
            d, a, b = best
            same = bool(a["xiu"]) and a["xiu"] == b["xiu"]
            near = ("最近一对：%s—%s 相距 %.2f°（%s / %s），%s" %
                    (a["name"], b["name"], d, a["sub"], b["sub"],
                     "同宿" if same else "分属二宿"))
    lv_txt = "；".join(lv_bits)
    lg3 = ("本盘七政 %d 曜：%s；%s。星象为实时快照，不立命盘 —— 断语只落到气运与分野。"
           % (n, lv_txt, near) if near else
           "本盘七政 %d 曜：%s。星象为实时快照，不立命盘 —— 断语只落到气运与分野。"
           % (n, lv_txt))
    lgs = [
        ("读法",
         "上段「黄道星位图」＝七政在回归黄经 0°–360° 上的落点（十二宫各 30°，三带错落）；"
         "下段「七政落位谱」＝逐曜读出黄经（回归 / 恒星）· 黄道宫 · 地支 · 二十八宿 · 庙旺 · 古义。"
         "<b>先看散聚，再看单星。</b>"),
        ("符号",
         "◇ 菱形＝星曜落点：狐橙为常、赭金为庙、青玉为旺、朱砂为陷，与落位谱「庙旺」列同色；"
         "黄经以回归 0°–360° 为准，恒星黄经另列。<b>菱形越近，两星越亲。</b>"),
        ("本术要点", lg3),
    ]
    for k, v in lgs:
        box.append(soup_of(f'<article class="tw-lg"><span class="tw-lg-k">{esc(k)}</span>'
                           f'<p class="tw-lg-v">{v}</p></article>'))


def _rems(soup):
    el = soup.select_one(".tw-rems")
    if el is None:
        return
    names = [txt(c.find("header").find("b")) for c in el.select(".tw-rem") if c.find("header")]
    sub = " / ".join(names) + " —— 虚星四余 · 通用算法取值 · 各派定义有分歧，只作参照"
    cap(el, "四余虚星 · 罗计孛气", sub, "tw-cap")


def _aspects(soup):
    el = soup.select_one(".tw-aspects")
    if el is None:
        return
    ji = xiong = 0
    for asp in el.select(".tw-asp"):
        em = asp.select_one(".tw-asp-h em")
        t = txt(em)
        tone = "xiong" if "凶" in t else ("ji" if "吉" in t else "")
        if tone:
            ac = list(asp.get("class") or [])
            if tone not in ac:
                asp["class"] = ac + [tone]
        if tone == "ji":
            ji += 1
        elif tone == "xiong":
            xiong += 1
    n = len(el.select(".tw-asp"))
    sub = "共 %d 组 · 吉相 %d / 凶相 %d —— 断相位先看角度与容许差，不看星名" % (n, ji, xiong)
    cap(el, "相位吉凶谱 · 角度与容许差", sub, "tw-cap")


# ---------------------------------------------------------------- 3.x 原文条目

def _prev_ctx(el):
    s = el.find_previous_sibling()
    if s is None:
        return ""
    cls = list(s.get("class") or [])
    if "grp-label" in cls:
        return txt(s)
    if "point" in cls:
        lab = s.select_one(".p-label")
        if lab is not None:
            return txt(lab)
    return ""


def _tiers(dl):
    cards = []
    rows = dl.select(".def-row")
    total = len(rows)
    for i, r in enumerate(rows, 1):
        k = txt(r.select_one(".def-k"))
        v_el = r.select_one(".def-v")
        vh = inner(v_el) if v_el is not None else ""
        if not (k or vh):
            continue
        tone = "low" if i == 1 else ("mid" if i < total else "high")
        pct = int(round(i / float(total) * 100)) if total else 0
        stamp = '<em class="tw-tier-stamp">本象取此级</em>' if i == 1 else ""
        cards.append(
            f'<article class="tw-tier {tone}"><span class="tw-tier-no">{i:02d}</span>'
            f'<div class="tw-tier-k"><b>{esc(k)}</b>{stamp}</div>'
            f'<p class="tw-tier-v">{vh}</p>'
            f'<div class="tw-tier-bar"><i style="width:{pct}%"></i></div></article>')
    if not cards:
        return
    new = soup_of(
        '<div class="tw-tiers"><div class="tw-cap"><b>断语等级 · 阶梯</b>'
        '<span>同一星象，诸家断语轻重不同 —— 逐级列出，标明本象所取</span></div>'
        + "".join(cards) + "</div>")
    if new is not None:
        dl.replace_with(new)


def _to_clauses(led):
    items = []
    for li in led.select(".art-li"):
        lc = list(li.get("class") or [])
        tone = "ji" if "ji" in lc else ("xiong" if "xiong" in lc else "")
        no = txt(li.select_one(".art-li-no")) or f"{len(items) + 1:02d}"
        k_el = li.select_one(".art-li-k")
        k_html = inner(k_el) if k_el is not None else ""
        v_el = li.select_one(".art-li-v")
        v_html = inner(v_el) if v_el is not None else ""
        if not (k_html.strip() or v_html.strip()):
            continue
        items.append((tone, no, k_html, v_html))
    if not items:
        return
    ctx = _prev_ctx(led)
    sub = (ctx + " · " if ctx else "") + "共 %d 条 —— 编号 · 标签 · 正文照录，不合并、不删条" % len(items)
    rows = []
    for tone, no, k_html, v_html in items:
        kpart = f'<b class="tw-clause-k">{k_html}</b>' if k_html.strip() else ""
        rows.append(
            f'<article class="tw-clause {tone}"><span class="tw-clause-no">{esc(no)}</span>'
            f'<div class="tw-clause-main">{kpart}<div class="tw-clause-v">{v_html}</div></div></article>')
    new = soup_of(
        '<div class="tw-clauses"><div class="tw-cap"><b>逐条拆解</b>'
        f'<span>{esc(sub)}</span></div>' + "".join(rows) + "</div>")
    if new is not None:
        led.replace_with(new)


def _to_conds(led):
    items = []
    for li in led.select(".art-li"):
        lc = list(li.get("class") or [])
        tone = "ji" if "ji" in lc else ("xiong" if "xiong" in lc else "")
        no = txt(li.select_one(".art-li-no")) or f"{len(items) + 1:02d}"
        k_el = li.select_one(".art-li-k")
        tag = ""
        if k_el is not None:
            tg = k_el.select_one(".art-tag")
            if tg is not None:
                tag = txt(tg)
        title = txt(k_el).replace(tag, "", 1).strip() if k_el is not None else ""
        v_el = li.select_one(".art-li-v")
        v_html = inner(v_el) if v_el is not None else ""
        if not (title or v_html.strip()):
            continue
        items.append((tone, no, tag, title, v_html))
    if not items:
        return
    rows = []
    for tone, no, tag, title, v_html in items:
        head = ('<em class="tw-cond-tag">%s</em>' % esc(tag) if tag else "")
        if title:
            head += '<b class="tw-cond-k">%s</b>' % esc(title)
        if "→" in v_html:
            left, right = v_html.split("→", 1)
            v_inner = ('<div class="tw-cond-src">%s</div><i class="tw-cond-arrow">→</i>'
                       '<div class="tw-cond-dst">%s</div>' % (left.strip(), right.strip()))
        else:
            v_inner = v_html
        rows.append(
            f'<article class="tw-cond {tone}"><span class="tw-cond-no">{esc(no)}</span>'
            f'<div class="tw-cond-b">{("<header class=tw-cond-h>" + head + "</header>") if head else ""}'
            f'<div class="tw-cond-v">{v_inner}</div></div></article>')
    new = soup_of(
        '<div class="tw-conds"><div class="tw-cap"><b>条件加乘 · 天象 × 你的命盘</b>'
        '<span>同一片天象落到不同命盘 → 三种走向 —— 天象给框架，命盘给底色</span></div>'
        + "".join(rows) + "</div>")
    if new is not None:
        led.replace_with(new)


def _h3_new(num, title, sub=""):
    s = (f'<h3 class="source-sub"><span class="h3-plate"><span class="h3-n">{esc(num)}</span>'
         f'<span class="h3-t">{esc(title)}</span></span>')
    if sub:
        s += f'<span class="h3-s">{esc(sub)}</span>'
    s += '</h3>'
    return soup_of(s)


def _split_avoid(v_html):
    """把「不能做的事」一条按分号拆成并列的忌条（只切分原句，不改写）。"""
    out = []
    for clause in re.split(r"[；;]", v_html or ""):
        clause = clause.strip()
        if not clause:
            continue
        m = re.match(r"^(.+?)[（(]([^（）()]+)[）)](。?)$", clause)
        if m:
            out.append({"title": m.group(1).strip(),
                        "body": "（%s）%s" % (m.group(2), m.group(3))})
        else:
            out.append({"title": clause, "body": ""})
    return out


def _summary_html(soup, lead_html, tail_html):
    """9.3 白话总结：只聚合本报告已有的总结/结论原句，不新增盘面事实。"""
    lead = (lead_html or "").strip()
    tail = (tail_html or "").strip()
    if lead and tail:
        lead = lead + tail
    elif tail:
        lead = tail
    items = []
    fv = soup.select_one(".final-verdict")
    if fv is not None:
        fm = fv.select_one(".fv-main")
        if fm is not None and inner(fm):
            items.append(inner(fm))
        for part in fv.select(".fv-part"):
            ph = txt(part.select_one(".fv-h"))
            if "关键" in ph:
                lis = [inner(li) for li in part.select("li") if inner(li)]
                if lis:
                    items.append("<br>".join(lis))
                break
    for p in soup.select("p.source-p"):
        if "天象给的是" in txt(p) and "底色" in txt(p):
            items.append(inner(p))
            break
    if not (lead or items):
        return ""
    return summary_html("9.3", lead, items[:3]).strip()


def _step_html():
    """9.4 今日可行的一小步：复用 5.2「落到你身上」原句里最具体的动作。"""
    return ('<div class="step-line"><b>今天，先把「凡事留个备份、说过的话录个音、'
            '签过的字拍个照」做起来</b>，别嫌麻烦。签合同、发邮件、写报告、口头承诺——'
            '近期这些事<b>出错概率会比平时高</b>，但不用担心，出了错会有人（或有规则）帮你兜住。</div>')


def _board(root_cls, kind, hub_title, hub_sub, items, relay="顺用神之势 · 落到可执行动作"):
    """金标双翼盘；3 条时布成「左 1 + 右 1 + 整行 extra 1」，避免单侧拉高留白。"""
    box = soup_of(board_html(root_cls, kind, hub_title, hub_sub, items, relay=relay))
    if box is None or len(items) != 3:
        return box
    rail = box.select_one(".artb-rail")
    cols = rail.select(".artb-col") if rail is not None else []
    if len(cols) == 2 and len(cols[0].select(".artb-tile")) == 2 \
            and len(cols[1].select(".artb-tile")) == 1:
        t3 = cols[1].select_one(".artb-tile")
        extra = soup_of('<div class="artb-extra count-1"></div>')
        extra.append(t3.extract())
        rail.insert_after(extra)
        t2 = cols[0].select(".artb-tile")[1]
        cols[1].append(t2.extract())
    return box


def _actions(led, soup):
    """趋吉避凶章：原四则 → 9.1 趋吉盘（tw-actions）/ 9.2 避凶盘（tw-avoid）/ 9.3 白话总结 / 9.4 一小步。"""
    h2 = led.find_previous("h2")
    if h2 is None or "趋吉避凶" not in txt(h2):
        return
    raw = []
    for li in led.select(".art-li"):
        k_el = li.select_one(".art-li-k")
        tag = ""
        if k_el is not None:
            tg = k_el.select_one(".art-tag")
            if tg is not None:
                tag = txt(tg)
        title = txt(k_el).replace(tag, "", 1).strip() if k_el is not None else ""
        v_el = li.select_one(".art-li-v")
        v_html = inner(v_el) if v_el is not None else ""
        if not (title or v_html.strip()):
            continue
        raw.append((title, v_html))
    if not raw:
        return

    ji_items, bi_items = [], []
    for title, v_html in raw:
        if any(k in title for k in ("不能", "不做", "忌", "避", "勿")):
            for a in _split_avoid(v_html):
                bi_items.append({"title": esc(a["title"]), "body": a["body"], "note": ""})
        else:
            note = ""
            if "时间" in title or "窗口" in title:
                note = "四则按序 · 先看窗口，再定做与不做"
            elif "核心" in title:
                note = "荧惑守张 · 火水刑 · 金星陷"
            elif "能做" in title:
                note = "火金六合 60°（吉）· 土水拱照 118.7°（大吉）"
            ji_items.append({"title": esc(title), "body": v_html, "note": note})
    if not ji_items and not bi_items:
        return

    sibs = []
    s = h2.find_next_sibling()
    while s is not None and s.name != "h2":
        sibs.append(s)
        s = s.find_next_sibling()
    idx = sibs.index(led) if led in sibs else -1
    lead_html = tail_html = ""
    drop = []
    for i, n in enumerate(sibs):
        if n is led:
            drop.append(n)
            continue
        cls = n.get("class") or []
        if n.name == "p" and "source-p" in cls:
            if idx < 0 or i < idx:
                lead_html = inner(n)
            else:
                tail_html = inner(n)
            drop.append(n)

    nodes = [_h3_new("9.1", "趋吉", "顺象而行 · 先看窗口，再定做与不做")]
    if ji_items:
        nodes.append(_board("tw-actions", "ji", "趋吉",
                            "观察框架 · 先看窗口，再定做与不做", ji_items))
    if bi_items:
        nodes.append(_h3_new("9.2", "避凶", "原文里的「不能做的事」· 两条都对应具体结构"))
        nodes.append(_board("tw-avoid", "bi", "避凶",
                            "共 %d 条 · 原文里的「不能做的事」" % len(bi_items),
                            bi_items))
    sum_html = _summary_html(soup, lead_html, tail_html)
    if sum_html:
        nodes.append(soup_of(sum_html))
    nodes.append(_h3_new("9.4", "今日可行的一小步"))
    nodes.append(soup_of(_step_html()))
    nodes = [n for n in nodes if n is not None]
    if not nodes:
        return
    if drop:
        anchor = drop[0]
        for n in nodes:
            anchor.insert_before(n)
        for n in drop:
            n.decompose()
    else:
        prev = h2
        for n in nodes:
            prev.insert_after(n)
            prev = n


def _ledgers(soup):
    for led in list(soup.select(".art-ledger")):
        classes = list(led.get("class") or [])
        if "art-ledger--conditions" in classes:
            text = txt(led)
            if any(k in text for k in ("时间窗口", "核心三件事", "能做的事", "不能做的事")):
                _actions(led, soup)
            else:
                _to_conds(led)
        else:
            _to_clauses(led)


# ---------------------------------------------------------------- 4.x 分歧

def _divs(soup):
    for box in list(soup.select(".tw-divs")):
        h3 = box.find_previous("h3")
        title = _h3_title(h3)
        cards = box.select(".tw-div")
        taken = sum(1 for c in cards if txt(c.select_one(".tw-div-stamp")) == "取")
        off = len(cards) - taken
        sub = (title + " · " if title else "") + "共 %d 家 —— 取 %d / 不取 %d，并列不择一" % (len(cards), taken, off)
        cap(box, "流派分歧 · 取与不取", sub, "tw-cap")


def _says(soup):
    for box in list(soup.select(".tw-says")):
        h3 = box.find_previous("h3")
        title = _h3_title(h3)
        cards = box.select(".tw-say")
        take = sum(1 for c in cards if "take" in (c.get("class") or []))
        off = sum(1 for c in cards if "off" in (c.get("class") or []))
        sub = (title + " · " if title else "") + "共 %d 说 —— 取 %d / 不取 %d，并列不择一" % (len(cards), take, off)
        cap(box, "断语分歧 · 数说并列", sub, "tw-cap")


# ---------------------------------------------------------------- 5.x 多维五件套

def _dims(soup):
    pairs = []
    for h in soup.find_all("h3"):
        n_el = h.select_one(".h3-n")
        num = txt(n_el) if n_el is not None else ""
        if not num.startswith("5."):
            continue
        s = h.find_next_sibling()
        if s is not None and s.name == "article" and "verdict-card" in (s.get("class") or []):
            pairs.append((h, s))
    if not pairs:
        return
    names = [_h3_title(h) for h, _vc in pairs]
    sub = " · ".join(names) + " —— 每维：结论 · 依据 · 术语解读 · 落到你 · 反例"
    cont = soup_of(
        '<div class="tw-dims"><div class="tw-cap"><b>多维五件套 · 逐维断</b>'
        f'<span>{esc(sub)}</span></div></div>')
    if cont is None:
        return
    first = pairs[0][0]
    first.insert_before(cont)
    for h, vc in pairs:
        dim = soup_of('<section class="tw-dim"></section>')
        if dim is None:
            continue
        hc = list(h.get("class") or [])
        if "tw-dim-h" not in hc:
            h["class"] = hc + ["tw-dim-h"]
        dim.append(h.extract())
        dim.append(vc.extract())
        cont.append(dim)


# ---------------------------------------------------------------- 6.1 评分

def _rates(soup):
    el = soup.select_one(".tw-rates")
    if el is None:
        return
    names = [txt(c.find("header").find("b")) for c in el.select(".tw-rate") if c.find("header")]
    tot = el.select_one(".tw-total")
    tail = ""
    if tot is not None:
        b = txt(tot.find("b"))
        em = txt(tot.find("em"))
        sp = txt(tot.find("span"))
        bits = [x for x in (b, em) if x]
        tail = " —— 合计 " + " ".join(bits)
        if sp:
            tail += "（%s）" % sp
    sub = " / ".join(names) + tail
    cap(el, "分项评分 · 逐项打分与提降档", sub, "tw-cap")


# ---------------------------------------------------------------- 影响总表 / 收尾

_IMP_RENAME = {
    "zwi-spectrum": "tw-iw-spectrum", "zwi-spec-top": "tw-iw-top",
    "zwi-bar": "tw-iw-bar", "zwi-legend": "tw-iw-legend",
    "zwi-group": "tw-iw-group", "zwi-group-h": "tw-iw-ghead",
    "zwi-grid": "tw-iw-grid", "zwi-card": "tw-iw-card",
    "zwi-no": "tw-iw-no", "zwi-tag": "tw-iw-tag",
    "zwi-val": "tw-iw-val", "zwi-desc": "tw-iw-desc",
}


def _impact(soup):
    for imp in list(soup.select(".zw-impact")):
        in_details = imp.find_parent("details") is not None
        imp["class"] = ["tw-impact"]
        for el in imp.find_all(True):
            cls = list(el.get("class") or [])
            newc = [_IMP_RENAME.get(c, c) for c in cls]
            if newc != cls:
                el["class"] = newc
        if in_details:
            cap(imp, "盘面影响 · 细节展开",
                "应期刻度 · 取象补充与自检记录 —— 按决定力分层", "tw-cap")
        else:
            cap(imp, "盘面影响总表",
                "八列盘面因素 · 按决定力分层 —— 决定 / 修正 / 刻度 / 取象 / 无影响", "tw-cap")


def _wrap_after_h2(soup, match, cls, title, sub, pick):
    for h2 in list(soup.find_all("h2")):
        if not match(txt(h2)):
            continue
        nodes = []
        s = h2.find_next_sibling()
        while s is not None and s.name != "h2":
            if pick(s):
                nodes.append(s)
            s = s.find_next_sibling()
        if not nodes:
            continue
        box = soup_of(f'<div class="{cls}">{_cap("tw-cap", title, sub)}</div>')
        if box is None:
            continue
        nodes[0].insert_before(box)
        if cls == "tw-gaps":
            for nd in nodes:
                row = soup_of('<div class="tw-gap-row"></div>')
                row.append(nd.extract())
                box.append(row)
        elif cls == "tw-bound":
            body = soup_of('<div class="tw-bound-body"></div>')
            box.append(body)
            for nd in nodes:
                body.append(nd.extract())
        else:
            for nd in nodes:
                box.append(nd.extract())


def _tails(soup):
    _wrap_after_h2(
        soup, lambda t: t.strip() == "应期", "tw-timing", "应期 · 未给刻度",
        "到点只看断语里的信号是否兑现 —— 应期是观察刻度、不是承诺日期",
        lambda el: "art-no-forecast" in (el.get("class") or []))
    _wrap_after_h2(
        soup, lambda t: "附一" in t or ("盘面补注" in t and "声明" in t), "tw-gaps",
        "盘面补注 · 无盘图声明",
        "无盘类 · 实时天文观测占 —— 不立十二宫命盘，一切以 1.1–1.4 为准",
        lambda el: "source-p" in (el.get("class") or []))


def _disclaimer_inner(soup):
    foot = soup.select_one(".end-note footer")
    if foot is not None:
        m = re.search(r"以上内容属传统术数文化研习.*", txt(foot))
        if m:
            return esc(m.group(0))
    return esc("以上内容属传统术数文化研习，仅供娱乐与文化参考，不构成医疗、法律、投资、"
               "婚姻等任何专业决策依据。重大事项请咨询相应专业人士、理性判断。")


def _bound(soup):
    """H2 边界（不得往哪推断）→ H2 风险边界：金标 verdict-card.art-vc-plain（根类保留 tw-bound）+ art-note-line。"""
    h2 = None
    for cand in soup.find_all("h2"):
        t = txt(cand)
        if t.strip() == "风险边界" or t.startswith("边界") or "不得往哪推断" in t:
            h2 = cand
            break
    if h2 is None:
        return
    t_el = h2.select_one(".h2-t")
    if t_el is not None:
        t_el.string = "风险边界"
    else:
        h2.string = "风险边界"
    hid = h2.get("id")
    if hid:
        a = soup.select_one('.art-toc a[href="#%s"] .art-toc-t' % hid)
        if a is not None:
            a.string = "风险边界"
    sibs = []
    s = h2.find_next_sibling()
    while s is not None and s.name != "h2":
        sibs.append(s)
        s = s.find_next_sibling()
    if not sibs:
        return
    evs, old = [], []
    for n in sibs:
        cls = n.get("class") or []
        if n.name == "p" and "ev" in cls:
            evs.append(inner(n))
            old.append(n)
        elif n.name == "div" and "tw-bound" in cls:
            for p in n.select(".ev"):
                if inner(p):
                    evs.append(inner(p))
            old.append(n)
        elif n.name == "article" and "verdict-card" in cls:
            box = n.select_one(".vc-body") or n
            for p in box.find_all("p", recursive=False):
                if inner(p):
                    evs.append(inner(p))
            old.append(n)
        elif n.name == "blockquote" and "art-note-line" in cls:
            old.append(n)
    entries = []
    for i, e in enumerate(evs):
        e = (e or "").strip()
        if not e:
            continue
        if i == 0:
            entries.append({"label": "本盘边界", "text": e, "key": "landing"})
        else:
            entries.append({"text": e})
    if not entries:
        return
    anchor = old[0] if old else sibs[0]
    for node in frag(risk_html(entries, root_cls="tw-bound",
                               disclaimer=_disclaimer_inner(soup), head="逐句落到本盘")):
        if getattr(node, "name", None):
            anchor.insert_before(node)
    for n in old:
        n.decompose()


def _tb(soup):
    for tb in list(soup.select("div.tb")):
        kids = [k for k in tb.children if getattr(k, "name", None)]
        if not kids:
            tb.decompose()
            continue

        def _ok(k):
            cls = [str(c) for c in (k.get("class") or [])]
            if "tbl-cap" in cls:
                return True
            return any(c.startswith(("tw-", "at-", "art-")) for c in cls)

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
    rows = _plate_info(soup)
    _pan(soup)
    _sky_plate(soup, rows)
    _legend(soup, rows)
    _rems(soup)
    _aspects(soup)
    for dl in list(soup.select("div.def-list")):
        _tiers(dl)
    _ledgers(soup)
    _divs(soup)
    _says(soup)
    _dims(soup)
    _rates(soup)
    _impact(soup)
    _tails(soup)
    _bound(soup)
    _tb(soup)


# ===== v3 典藏重设计（2026-12-20）：天象象目谱 + 墨印题头 =====
_TW_V3_SEAL = {
    "tw-legend": "读", "tw-wrap": "盘", "tw-rems": "余", "tw-aspects": "相",
    "tw-clauses": "条", "tw-tiers": "档", "tw-divs": "歧", "tw-says": "语",
    "tw-dims": "维", "tw-rates": "评", "tw-conds": "界", "tw-actions": "趋",
    "tw-avoid": "避", "tw-impact": "表", "tw-gaps": "缺", "tw-timing": "期",
    "tw-bound": "界", "tw-plate": "曜", "tw-sky": "天",
}
_TW_V3_TONE = {"ji": ("吉", "jade", "v-ji"), "xiong": ("凶", "cin", "v-xiong"),
               "mix": ("半", "ochre", "v-mix")}


def _tw_v3_caps(soup):
    for el in list(soup.select(".tw-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _TW_V3_SEAL:
                    seal = _TW_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "天"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _tw_v3_pan(soup):
    """1.4 关键天象特征 → 天象象目谱：按吉/凶/半/平分色，2×3 满铺谱格。"""
    fig = soup.select_one("figure.pan-card.tw-pan")
    if fig is None or fig.get("data-twv3") == "1":
        return
    items = fig.select(".tw-item")
    if not items:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "象目"
    sub = txt(cap_el.find("span")) if cap_el is not None and cap_el.find("span") is not None else ""
    cards = []
    counts = {"吉": 0, "凶": 0, "半": 0, "平": 0}
    for it in items:
        cls = it.get("class") or []
        tone_key = next((c for c in cls if c in _TW_V3_TONE), "")
        seal_ch, seal_tone, tcls = _TW_V3_TONE.get(tone_key, ("平", "line", "v-plain"))
        counts[seal_ch] += 1
        no = txt(it.select_one(".tw-no"))
        body_el = it.select_one(".tw-body") or it
        head_el = body_el.find("b")
        head = txt(head_el)
        notes = [txt(sp) for sp in body_el.find_all("span") if txt(sp)]
        t_main, _, t_sub = head.partition("——")
        t_main = t_main.strip()
        t_sub = t_sub.strip()
        if not t_main:
            t_main, t_sub = head, ""
        note_html = "".join(f'<p>{esc(n)}</p>' for n in notes if n)
        cards.append(
            f'<article class="twv-item {tcls}">'
            f'<header><i class="xv-seal xv-seal--{seal_tone}">{esc(seal_ch)}</i>'
            f'<span class="twv-no">{esc(no)}</span><em>象目</em></header>'
            f'<b class="twv-head">{esc(t_main)}</b>'
            + (f'<span class="twv-sub">{esc(t_sub)}</span>' if t_sub else "")
            + (f'<div class="twv-notes">{note_html}</div>' if note_html else "")
            + '</article>')
    summary = ('<div class="twv-sum"><b>象目总览</b>'
               + "".join(f'<span class="twv-sc twv-sc--{k}"><i>{k}</i><em>{v}</em></span>'
                         for k, v in counts.items() if v)
               + f'<em class="twv-total">共 {len(cards)} 目</em></div>')
    new = soup_of(
        '<figure class="pan-card pn-xiang tw-pan twv-pan" data-twv3="1">'
        f'<figcaption class="pan-cap tw-cap xv-cap"><b>{xv_seal("象", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        + summary + f'<div class="twv-grid">{"".join(cards)}</div></figure>')
    if new is not None:
        fig.replace_with(new)


def _tw_v3(soup):
    _tw_v3_pan(soup)
    _tw_v3_caps(soup)


_tw_v3_prev_polish = polish


def polish(soup):
    if soup is not None:
        _tw_v3_prev_polish(soup)
        _tw_v3(soup)
    return soup


CSS_TW_V3 = r"""
/* ===== 19 天文占 v3 典藏重设计：天象象目谱 + 墨印题头 ===== */
body figure.pan-card.twv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .twv-sum{display:flex!important;align-items:center!important;flex-wrap:wrap!important;gap:1.4mm 2.6mm!important;
  padding:2.4mm 4.2mm 2.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .twv-sum>b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:800!important;
  letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .twv-sc{display:inline-flex!important;align-items:center!important;gap:1mm!important;
  font-family:var(--serif)!important;line-height:1.4!important}
body .twv-sc i{font-style:normal!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:5mm!important;height:5mm!important;font-size:7.4pt!important;font-weight:800!important;color:#fff!important;background:var(--ink)!important}
body .twv-sc em{font-style:normal!important;font-family:var(--num)!important;font-size:9pt!important;
  font-weight:800!important;color:var(--ink)!important}
body .twv-sc--吉 i{background:var(--jade-deep)!important}
body .twv-sc--凶 i{background:var(--cinnabar)!important}
body .twv-sc--半 i{background:var(--ochre)!important}
body .twv-sc--平 i{background:var(--ink)!important}
body .twv-total{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.9pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--muted)!important}
body .twv-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;
  background:var(--line)!important}
body .twv-item{display:flex!important;flex-direction:column!important;gap:1.4mm!important;min-width:0!important;
  padding:3.2mm 3.8mm 3.4mm!important;background:#fff!important;border-top:2pt solid var(--line2)!important}
body .twv-item.v-ji{border-top-color:var(--jade-deep)!important}
body .twv-item.v-xiong{border-top-color:var(--cinnabar)!important}
body .twv-item.v-mix{border-top-color:var(--ochre)!important}
body .twv-item header{display:flex!important;align-items:center!important;gap:1.8mm!important}
body .twv-no{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;
  color:var(--ink)!important;line-height:1.2!important}
body .twv-item header>em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.8pt!important;font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important}
body .twv-head{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:800!important;
  line-height:1.55!important;color:var(--ink)!important;letter-spacing:.02em!important;overflow-wrap:anywhere!important}
body .twv-sub{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
  line-height:1.7!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .twv-notes{display:flex!important;flex-direction:column!important;gap:1mm!important;
  margin-top:auto!important;padding-top:1.6mm!important;border-top:.5pt dotted var(--line2)!important}
body .twv-notes p{margin:0!important;font-family:var(--serif)!important;font-size:8pt!important;
  font-weight:600!important;line-height:1.72!important;color:var(--muted)!important}
@media (max-width:760px){
  body .twv-grid{grid-template-columns:1fr!important}
  body .twv-total{margin-left:0!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_TW_V3


# ===== v4 典藏册页（2026-12-22）：黄道星位谱 / 三阶品第谱 / 占辞案 / 异说谱 =====

def _tw_v4(soup):
    if soup is None:
        return soup
    xv4_activate(soup, "tianwen")
    xv4_mark(soup, [
        ".tw-wrap", ".tw-legend", ".tw-rems", ".tw-aspects", ".tw-tiers",
        ".tw-clauses", ".tw-divs", ".tw-says", ".tw-dims", ".tw-rates",
        ".tw-conds", ".tw-impact", ".tw-gaps", ".tw-timing",
    ], "xv4-panel")
    xv4_caps(soup, ".tw-cap")
    xv4_points(soup)
    return soup


_tw_v4_prev_polish = polish


def polish(soup):
    if soup is not None:
        _tw_v4_prev_polish(soup)
        _tw_v4(soup)
    return soup


CSS_TW_V4 = r"""
/* ===== 19 天文占 v4 典藏册页：黄道星位谱 / 三阶品第谱 / 占辞案 / 异说谱 ===== */
body[data-xv4="1"] .tw-wrap,body[data-xv4="1"] .tw-legend,body[data-xv4="1"] .tw-rems,
body[data-xv4="1"] .tw-aspects,body[data-xv4="1"] .tw-tiers,body[data-xv4="1"] .tw-clauses,
body[data-xv4="1"] .tw-divs,body[data-xv4="1"] .tw-says,body[data-xv4="1"] .tw-rates,
body[data-xv4="1"] .tw-conds,body[data-xv4="1"] .tw-impact,body[data-xv4="1"] .tw-gaps,
body[data-xv4="1"] .tw-timing{background:#fff!important}
/* 三说 / 评分发丝格保留 var(--line) 间隙底色 */
body[data-xv4="1"] .tw-says,body[data-xv4="1"] .tw-rates{background:var(--line)!important}

/* —— 1.1 七政落位：黄道星位谱（十二宫带 + 星位 + 七政落位账） —— */
body[data-xv4="1"] .tw-wrap .tw-sky{background:#FCFBF8!important}
body[data-xv4="1"] .tw-wrap .tw-sky .xv4-cap{padding:2.6mm 4mm 2.2mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .tw-sky .tw-zsigns{border-top:.5pt solid var(--line2)!important;
  border-bottom:.5pt solid var(--line2)!important;background:#FCFBF8!important}
body[data-xv4="1"] .tw-sky .tw-zsign{padding:1.9mm 0 1.6mm!important}
body[data-xv4="1"] .tw-sky .tw-zsign:nth-child(even){background:#F7F4EC!important}
body[data-xv4="1"] .tw-sky .tw-zsign b{font-family:var(--serif)!important;font-size:7.8pt!important;
  font-weight:800!important;letter-spacing:.02em!important;color:var(--ink)!important}
body[data-xv4="1"] .tw-sky .tw-zsign em{font-family:var(--num)!important;font-size:5.6pt!important;color:var(--faint)!important}
body[data-xv4="1"] .tw-sky .tw-sky-track{height:48mm!important}
body[data-xv4="1"] .tw-sky .tw-mk b{font-family:var(--serif)!important;font-size:8pt!important;
  font-weight:800!important;letter-spacing:.04em!important;padding:.25mm 1.6mm!important}
body[data-xv4="1"] .tw-sky .tw-mk em{font-family:var(--num)!important;font-size:6pt!important;color:var(--muted)!important}
body[data-xv4="1"] .tw-plate{background:#fff!important;border-top:1pt solid var(--ink)!important}
body[data-xv4="1"] .tw-plate .xv4-cap{padding:2.6mm 4mm 2.2mm!important}
body[data-xv4="1"] .tw-plate .tw-phead{background:#FCFBF8!important;border-bottom:.5pt solid var(--line2)!important}
body[data-xv4="1"] .tw-plate .tw-phead span{font-family:var(--sans)!important;font-size:5.9pt!important;
  font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important}
body[data-xv4="1"] .tw-plate .tw-prow{padding:2.9mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .tw-plate .tw-prow.lv-xian{background:#FDF9F8!important}
body[data-xv4="1"] .tw-plate .tw-pname b{font-family:var(--serif)!important;font-size:12.8pt!important;
  font-weight:800!important;letter-spacing:.04em!important}
body[data-xv4="1"] .tw-plate .tw-pdeg b{font-family:var(--num)!important;font-size:10.4pt!important}
body[data-xv4="1"] .tw-plate .tw-palace b{font-family:var(--serif)!important;font-size:9pt!important;
  font-weight:700!important;line-height:1.5!important}
body[data-xv4="1"] .tw-plate .tw-meaning{font-family:var(--serif)!important;font-size:8.2pt!important;
  font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}

/* —— 1.1 图例 / 1.2 四余 / 1.3 相位 —— */
body[data-xv4="1"] .tw-legend .tw-lg{grid-template-columns:26mm minmax(0,1fr)!important;padding:2.8mm 4mm!important}
body[data-xv4="1"] .tw-legend .tw-lg-v{font-size:8.4pt!important;line-height:1.84!important}
body[data-xv4="1"] .tw-rems{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .tw-rems > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .tw-rems .tw-rem{padding:3.2mm 3.8mm 3mm!important;background:#fff!important;
  border:0!important;border-top:1.8pt solid var(--line2)!important}
body[data-xv4="1"] .tw-rems .tw-rem header b{font-size:12pt!important;font-weight:800!important}
body[data-xv4="1"] .tw-rems .tw-rem-pos b{font-size:10.6pt!important}
body[data-xv4="1"] .tw-rems .tw-rem-row{font-family:var(--serif)!important;font-size:7.4pt!important;line-height:1.6!important}
body[data-xv4="1"] .tw-rems .tw-rem p{font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.72!important;color:var(--ink2)!important}
body[data-xv4="1"] .tw-aspects .tw-asp{padding:3mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .tw-aspects .tw-asp.ji{background:#FCFEFD!important}
body[data-xv4="1"] .tw-aspects .tw-asp.xiong{background:#FEFCFB!important}
body[data-xv4="1"] .tw-aspects .tw-asp-h b{font-size:12.6pt!important;font-weight:800!important}
body[data-xv4="1"] .tw-aspects .tw-asp-read{font-family:var(--serif)!important;font-size:8.4pt!important;
  line-height:1.78!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-aspects .tw-asp-x b{font-size:11.6pt!important}

/* —— 2.x 解读段落：判词语气息 —— */
body[data-xv4="1"] .tw-cap + .source-p,body[data-xv4="1"] .tw-cap ~ .source-p{padding:2.8mm 4mm!important}
body[data-xv4="1"] .tw-cap ~ .source-p.point.xv4-pt{padding:0!important}

/* —— 3.x 条文分档 → 三阶品第谱（三等列 + 递增品第条） —— */
body[data-xv4="1"] .tw-tiers{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .tw-tiers > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .tw-tiers .tw-tier{display:flex!important;flex-direction:column!important;
  gap:1.6mm!important;align-items:stretch!important;min-width:0!important;padding:3.4mm 3.8mm 3.6mm!important;
  border:0!important;background:#fff!important;box-shadow:none!important;border-top:2pt solid var(--line2)!important}
body[data-xv4="1"] .tw-tiers .tw-tier.low{border-top-color:var(--fox-deep)!important;background:#FFFCF7!important}
body[data-xv4="1"] .tw-tiers .tw-tier.mid{border-top-color:var(--ochre)!important}
body[data-xv4="1"] .tw-tiers .tw-tier.high{border-top-color:var(--cinnabar)!important}
body[data-xv4="1"] .tw-tiers .tw-tier-no{font-family:var(--serif)!important;font-size:15pt!important;
  font-weight:800!important;letter-spacing:-.02em!important;color:var(--faint)!important;line-height:1.1!important}
body[data-xv4="1"] .tw-tiers .tw-tier.low .tw-tier-no{color:var(--fox-deep)!important}
body[data-xv4="1"] .tw-tiers .tw-tier-k{display:flex!important;flex-direction:column!important;
  align-items:flex-start!important;gap:1mm!important}
body[data-xv4="1"] .tw-tiers .tw-tier-k b{font-family:var(--serif)!important;font-size:11.4pt!important;
  font-weight:800!important;letter-spacing:.06em!important;color:var(--ink)!important;line-height:1.4!important}
body[data-xv4="1"] .tw-tiers .tw-tier-stamp{font-size:5.8pt!important;padding:.15mm 1.4mm!important}
body[data-xv4="1"] .tw-tiers .tw-tier-v{font-family:var(--serif)!important;font-size:8.4pt!important;
  font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-tiers .tw-tier-bar{height:2.8mm!important;margin-top:auto!important;background:var(--paper-deep)!important}
body[data-xv4="1"] .tw-tiers .tw-tier-bar i{background:var(--fox-deep)!important}

/* —— 3.x 占辞案（tw-clauses）：大序 + 语义左条 —— */
body[data-xv4="1"] .tw-clauses .tw-clause{grid-template-columns:11mm minmax(0,1fr)!important;
  gap:0 3.4mm!important;padding:3mm 4mm!important;background:#fff!important;
  box-shadow:inset 0 0 0 0 transparent!important}
body[data-xv4="1"] .tw-clauses .tw-clause.ji{box-shadow:inset 1.8pt 0 0 var(--jade-deep)!important}
body[data-xv4="1"] .tw-clauses .tw-clause.xiong{box-shadow:inset 1.8pt 0 0 var(--cinnabar)!important}
body[data-xv4="1"] .tw-clauses .tw-clause-no{font-family:var(--serif)!important;font-size:12pt!important;
  font-weight:800!important;letter-spacing:.02em!important;line-height:1.5!important}
body[data-xv4="1"] .tw-clauses .tw-clause-k{font-size:10pt!important;font-weight:800!important;line-height:1.6!important}
body[data-xv4="1"] .tw-clauses .tw-clause-v{font-family:var(--serif)!important;font-size:8.4pt!important;
  line-height:1.84!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-clauses .tw-clause-v b{color:var(--ink)!important}

/* —— 4.x 异说谱（tw-divs / tw-says） —— */
body[data-xv4="1"] .tw-div{padding:3mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .tw-div.off{background:#FCFBF8!important}
body[data-xv4="1"] .tw-div header b{font-size:11.2pt!important;font-weight:800!important}
body[data-xv4="1"] .tw-div-level{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;color:var(--ink2)!important}
body[data-xv4="1"] .tw-div-stamp{font-family:var(--sans)!important;font-size:6.2pt!important;padding:.15mm 1.5mm!important}
body[data-xv4="1"] .tw-div-why{font-family:var(--serif)!important;font-size:8.1pt!important;line-height:1.76!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-div-take{font-family:var(--serif)!important;font-size:8.4pt!important;line-height:1.8!important;
  padding:1.2mm 0 0 2.8mm!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-says{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important}
body[data-xv4="1"] .tw-says > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .tw-says .tw-say{padding:3.4mm 3.8mm 3.2mm!important;background:#fff!important}
body[data-xv4="1"] .tw-says .tw-say.take{background:#FFFCF7!important}
body[data-xv4="1"] .tw-says .tw-say header b{font-size:9.8pt!important;font-weight:800!important;line-height:1.5!important}
body[data-xv4="1"] .tw-says .tw-say-main{font-family:var(--serif)!important;font-size:10pt!important;
  font-weight:800!important;line-height:1.62!important;color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-says .tw-say-why{font-family:var(--serif)!important;font-size:7.6pt!important;line-height:1.7!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-says .tw-say-take{font-family:var(--serif)!important;font-size:7.9pt!important;line-height:1.74!important;text-wrap:pretty!important}

/* —— 6.1 评级精讲 → 四维分值账 + 合计横匾 —— */
body[data-xv4="1"] .tw-rates .tw-rate{padding:3.4mm 4mm 3.2mm!important;background:#fff!important}
body[data-xv4="1"] .tw-rates .tw-rate header b{font-size:10.8pt!important;font-weight:800!important}
body[data-xv4="1"] .tw-rates .tw-rate-score b{font-size:19pt!important;font-weight:800!important}
body[data-xv4="1"] .tw-rates .tw-rate-track{height:1.8mm!important;background:var(--paper-deep)!important}
body[data-xv4="1"] .tw-rates .tw-rate-why{font-family:var(--serif)!important;font-size:8pt!important;line-height:1.78!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-rates .tw-rate-up,body[data-xv4="1"] .tw-rates .tw-rate-dn{
  font-family:var(--serif)!important;font-size:7.5pt!important;line-height:1.7!important}
body[data-xv4="1"] .tw-rates .tw-total{background:#FFFCF7!important;border-top:1pt solid var(--ink)!important}
body[data-xv4="1"] .tw-rates .tw-total b{font-size:19pt!important;font-weight:800!important}
body[data-xv4="1"] .tw-rates .tw-total span{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:800!important}

/* —— 6.2 条件推演 → 条件阶 —— */
body[data-xv4="1"] .tw-conds .tw-cond{grid-template-columns:11mm minmax(0,1fr)!important;
  gap:0 3mm!important;padding:3mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .tw-conds .tw-cond-no{font-family:var(--serif)!important;font-size:12pt!important;
  font-weight:800!important;color:var(--faint)!important;line-height:1.5!important}
body[data-xv4="1"] .tw-conds .tw-cond-src{font-family:var(--serif)!important;font-size:8.3pt!important;
  line-height:1.82!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-conds .tw-cond-dst{font-family:var(--serif)!important;font-size:8.5pt!important;
  line-height:1.8!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-conds .tw-cond-arrow{font-size:10pt!important}

/* —— ⑨ 盘面影响总表 → 双列编目卡 —— */
body[data-xv4="1"] .tw-iw-grid{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .tw-iw-grid > .tw-iw-card{flex:1 1 calc(50% - 1px)!important;min-width:0!important;
  padding:3mm 4mm 3.2mm!important;background:#fff!important}
body[data-xv4="1"] .tw-iw-card h5{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:800!important}
body[data-xv4="1"] .tw-iw-val{font-family:var(--serif)!important;font-size:8.5pt!important;line-height:1.7!important}
body[data-xv4="1"] .tw-iw-desc{font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.72!important}

/* —— 无量盘图声明 / 应期 —— */
body[data-xv4="1"] .tw-gaps .tw-gap-row{padding:3mm 4mm!important;font-family:var(--serif)!important;
  font-size:8.4pt!important;line-height:1.86!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .tw-timing .art-no-forecast{padding:3.2mm 4mm!important;font-family:var(--serif)!important;
  font-size:8.5pt!important;line-height:1.86!important;background:#fff!important;text-wrap:pretty!important}

@media (max-width:860px){
  body[data-xv4="1"] .tw-tiers{grid-template-columns:1fr!important}
  body[data-xv4="1"] .tw-rems{grid-template-columns:1fr!important}
  body[data-xv4="1"] .tw-says{grid-template-columns:1fr!important}
  body[data-xv4="1"] .tw-rates{grid-template-columns:1fr!important}
  body[data-xv4="1"] .tw-plate .tw-phead,body[data-xv4="1"] .tw-plate .tw-prow{
    grid-template-columns:20mm 32mm 34mm 15mm minmax(0,1fr)!important;gap:0 3mm!important}
  body[data-xv4="1"] .tw-iw-grid>.tw-iw-card{flex:1 1 100%!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .tw-plate .tw-phead,body[data-xv4="1"] .tw-plate .tw-prow{
    grid-template-columns:1fr 1fr!important;row-gap:1.2mm!important;gap:1.2mm 4mm!important}
  body[data-xv4="1"] .tw-plate .tw-meaning{grid-column:1/-1!important}
  body[data-xv4="1"] .tw-plate .tw-lv{grid-column:1/-1!important;justify-self:start!important}
  body[data-xv4="1"] .tw-conds .tw-cond{grid-template-columns:9mm minmax(0,1fr)!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V4_BASE_CSS + "\n" + CSS_TW_V4
