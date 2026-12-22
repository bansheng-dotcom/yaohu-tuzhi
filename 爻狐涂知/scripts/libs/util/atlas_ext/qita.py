# -*- coding: utf-8 -*-
"""其他（灵棋 / 易林 / 解梦 / 金钱课）专属图鉴扩展（v2）。

以 `docs/其他.md` 的通用结构（法 → 象 → 辞 → 断 四栏查辞、读法三行、查表型不给应期、
一问一法、边界三不）为骨架，重设计本术样例：
  qt-pan     1.1 六爻盘面盘图（figure.pan-card.chart-yao.qt-pan）
  qt-legend  1.1 图后读法三行（读法一 / 二 / 三 + 本盘要点）
  qt-board   1.2 卦体档案（保留签名类 qt-tiles / qt-tile）
  qt-lookup  1.3 焦氏易林检索 · 四栏查辞（法 → 象 → 辞 → 断）
  qt-impact  1.4 盘面影响总表（接管 zw-impact，含细节 details.imp-more）
  qt-chant   2.x 逐句白话 · 经句拆解（接管 art-ledger / gloss）
  qt-images  2.7 说卦取象 · 三栏（接管 def-list）
  qt-chain   2.4 取象链路 · 象的翻译
  qt-landing 2.x 五步法落地（套到本卦 / 落到你 / 什么时候算我错）
  qt-gloss   术语小抄（接管 at-gloss）
  qt-scope   口径声明 / 重申（单法归属）
  qt-diverge 分歧并列 · 注家对峙（接管 qt-sects）
  qt-ruling  分歧裁断 · 本报告的处理
  qt-dim     4.x 多维五件套
  qt-rates   5.1 吉凶评级 · 四层校分
  qt-whys    5.2 评级归因
  qt-gap     5.3 差距对照
  qt-ops     5.4 操作意义 · 四步
  qt-certs   确定性标注 · 置信阶梯
  qt-notime  应期 · 查表型不给应期
  qt-actions 趋吉避凶（接管 at-actions）
  qt-bound   风险边界 · 不得越界
并清理 def-list / art-ledger / zw-impact / at-gloss / at-actions / div.tb / art-no-forecast / p.ev 旧壳。
"""
import re
from bs4 import BeautifulSoup
from ._common import (txt, inner, esc, cap, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html,
                      V3_BASE_CSS, xv_seal, xv_foot,
                      V4_BASE_CSS, xv4_activate, xv4_mark, xv4_caps, xv4_points)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 20 其他：v2 专属图鉴（仅其他注入；查表型卦卡 / 四栏查辞 / 读法三行 / 经句拆解 / 五件套 / 评级置信 / 无应期边界） ===== */

/* —— 统一题头（.qt-cap） —— */
body .qt-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:var(--paper-warm)!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .qt-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .qt-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .qt-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .qt-gloss,body .qt-scope,body .qt-legend,body .qt-board,body .qt-lookup,body .qt-impact,
body .qt-chant,body .qt-images,body .qt-chain,body .qt-diverge,body .qt-rates,body .qt-whys,
body .qt-gap,body .qt-ops,body .qt-certs,body .qt-notime{
 margin:3mm 0 5.6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

/* —— 1.1 盘图（figure.pan-card.qt-pan） —— */
body figure.pan-card.qt-pan{margin:3mm 0 3.6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body figure.pan-card.qt-pan .pan-cap.qt-cap{display:flex!important;align-items:baseline!important;
 justify-content:space-between!important;gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;
 margin:0!important;background:var(--paper-warm)!important;color:var(--ink)!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body figure.pan-card.qt-pan .pan-cap.qt-cap b{display:inline-flex!important;align-items:center!important;
 gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body figure.pan-card.qt-pan .pan-cap.qt-cap b::before{content:""!important;flex:0 0 auto!important;
 width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body figure.pan-card.qt-pan .pan-cap.qt-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;
 line-height:1.5!important;text-align:right!important}

/* —— 1.1 读法三行（qt-legend） —— */
body .qt-legend{display:flex!important;flex-direction:column!important}
body .qt-legend .qt-lg{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;
 gap:3mm!important;align-items:start!important;padding:2.6mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .qt-legend .qt-lg:last-child{border-bottom:0!important}
body .qt-legend .qt-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--fox-deep)!important;line-height:1.55!important}
body .qt-legend .qt-lg-k::before{content:""!important;flex:0 0 auto!important;width:1.8mm!important;height:1.8mm!important;background:var(--fox)!important}
body .qt-legend .qt-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}
body .qt-legend .qt-lg-v b{color:var(--ink)!important}
body .qt-legend .qt-lg-now{background:var(--paper-deep)!important;border-left:2pt solid var(--fox-deep)!important}
body .qt-legend .qt-lg-now .qt-lg-k{color:var(--ink)!important}
body .qt-legend .qt-lg-now .qt-lg-k::before{background:var(--fox-deep)!important}

/* —— 1.2 卦体档案（qt-board；保留 qt-tiles / qt-tile） —— */
body .qt-board{display:flex!important;flex-direction:column!important}
body .qt-board .qt-lead{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;
 gap:1mm 3mm!important;padding:3mm 4mm 2.4mm!important;border-bottom:.5pt solid var(--line)!important;
 background:var(--paper)!important}
body .qt-board .qt-lead i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--muted)!important;flex:1 1 100%!important}
body .qt-board .qt-lead b{font-family:var(--serif)!important;font-size:17pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.3!important}
body .qt-board .qt-lead b em{font-style:normal!important;color:var(--fox-deep)!important;font-size:11pt!important;margin:0 1.6mm!important}
body .qt-board .qt-lead span{font-family:var(--sans)!important;font-size:7.4pt!important;color:var(--muted)!important}
/* 卦体档案 10 格：flex-wrap 末行自动拉满，不留空白格（保留签名 qt-tiles / qt-tile） */
body .qt-board .qt-tiles{display:flex!important;flex-wrap:wrap!important;gap:1px!important;
 padding:0!important;background:var(--line)!important;border:0!important}
body .qt-board .qt-tile{position:relative!important;display:flex!important;flex-direction:column!important;
 flex:1 1 calc(33.333% - 1px)!important;min-width:calc(33.333% - 1px)!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;border-radius:0!important;
 background:var(--paper)!important;box-shadow:none!important}
body .qt-board .qt-tile::before{content:""!important;position:absolute!important;left:0!important;top:0!important;
 width:100%!important;height:1.4mm!important;background:var(--line2)!important}
body .qt-board .qt-tile.is-sky::before{background:var(--blue)!important}
body .qt-board .qt-tile.is-body::before{background:var(--ochre)!important}
body .qt-board .qt-tile.is-judge::before{background:var(--ink2)!important}
body .qt-board .qt-tile.use::before{background:var(--fox-deep)!important}
body .qt-board .qt-tile i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.5!important}
body .qt-board .qt-tile b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important;margin:1mm 0 .6mm!important}
body .qt-board .qt-tile.use b{color:var(--fox-deep)!important}
body .qt-board .qt-tile p{margin:0!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}

/* —— 1.3 焦氏易林检索 · 四栏查辞（qt-lookup） —— */
body .qt-lookup{display:flex!important;flex-direction:column!important}
body .qt-lookup .qt-lk-flow{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;border-bottom:.5pt solid var(--line)!important}
body .qt-lk-col{display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important;
 padding:3mm 3.4mm 2.8mm!important;background:var(--paper)!important;border-top:2pt solid var(--line2)!important}
body .qt-lk-fa{border-top-color:var(--ink)!important}
body .qt-lk-xiang{border-top-color:var(--ochre)!important}
body .qt-lk-ci{border-top-color:var(--fox-deep)!important}
body .qt-lk-duan{border-top-color:var(--jade-deep)!important;background:var(--fox-wash)!important}
body .qt-lk-k{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:6mm!important;height:6mm!important;background:var(--ink)!important;color:var(--paper)!important;
 font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;line-height:1!important}
body .qt-lk-xiang .qt-lk-k{background:var(--ochre)!important}
body .qt-lk-ci .qt-lk-k{background:var(--fox-deep)!important}
body .qt-lk-duan .qt-lk-k{background:var(--jade-deep)!important}
body .qt-lk-col b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.5!important}
body .qt-lk-col b.qt-lk-quote{font-family:var(--serif)!important;font-size:9.4pt!important;line-height:1.7!important;
 letter-spacing:.02em!important;color:var(--ink)!important}
body .qt-lk-duan b{color:var(--jade-deep)!important;font-size:14pt!important}
body .qt-lk-col p{margin:0!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .qt-lookup > .source-p{padding:2.6mm 4mm 0!important;margin:0!important}
body .qt-lookup > .source-p:last-child{padding-bottom:3mm!important}
body .qt-lookup > .verdict-card{margin:2mm 4mm 3mm!important;padding:0!important;border:0!important;
 border-top:.5pt solid var(--line)!important;border-bottom:0!important;background:transparent!important}
body .qt-lookup > .verdict-card .vc-head{display:block!important;padding:2.2mm 0 1.6mm!important;
 border:0!important;border-bottom:.5pt dotted var(--line2)!important;background:transparent!important}
body .qt-lookup > .verdict-card .vc-body{padding:0!important;background:transparent!important}

/* —— 1.4 盘面影响总表（qt-impact） —— */
body .qt-impact{display:flex!important;flex-direction:column!important}
body .qt-iw-spectrum{padding:3.4mm 4mm 3.2mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-warm)!important}
body .qt-iw-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;margin-bottom:2mm!important}
body .qt-iw-top b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.06em!important}
body .qt-iw-top span{font-family:var(--sans)!important;font-size:6.8pt!important;color:var(--muted)!important}
body .qt-iw-bar{display:flex!important;height:2.6mm!important;gap:.5pt!important;background:var(--line2)!important}
body .qt-iw-bar i{display:block!important;height:100%!important}
body .qt-iw-bar i.foxt,body .qt-iw-legend i.foxt{background:var(--fox-deep)!important}
body .qt-iw-bar i.jade,body .qt-iw-legend i.jade{background:var(--jade-deep)!important}
body .qt-iw-bar i.blue,body .qt-iw-legend i.blue{background:var(--blue)!important}
body .qt-iw-bar i.mute,body .qt-iw-legend i.mute{background:var(--faint)!important}
body .qt-iw-legend{display:flex!important;flex-wrap:wrap!important;gap:1.4mm 4mm!important;margin-top:2mm!important;
 font-family:var(--sans)!important;font-size:6.8pt!important;color:var(--muted)!important}
body .qt-iw-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .qt-iw-legend i{display:inline-block!important;width:1.4mm!important;height:1.4mm!important}
body .qt-iw-legend b{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;color:var(--ink)!important}
body .qt-iw-group{display:block!important}
body .qt-iw-ghead{display:flex!important;align-items:center!important;gap:2mm!important;
 padding:2.2mm 4mm 1.8mm!important;border-top:.5pt solid var(--line)!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper-warm)!important}
body .qt-iw-ghead b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.08em!important}
body .qt-iw-ghead span{font-family:var(--sans)!important;font-size:6.4pt!important;color:var(--muted)!important;letter-spacing:.12em!important}
/* 影响总表：各行卡片数可能为奇数 —— flex-wrap + 末项拉满，杜绝空白格 */
body .qt-iw-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .qt-iw-card{display:flex!important;flex-direction:column!important;gap:.7mm!important;
 flex:1 1 calc(50% - 1px)!important;min-width:calc(50% - 1px)!important;
 padding:2.8mm 3.6mm!important;border:0!important;background:var(--paper)!important}
body .qt-iw-card.foxt{box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .qt-iw-card.jade{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .qt-iw-card.blue{box-shadow:inset 2pt 0 0 var(--blue)!important}
body .qt-iw-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .qt-iw-no{font-family:var(--num)!important;font-size:6.4pt!important;font-weight:600!important;color:var(--muted)!important}
body .qt-iw-tag{display:inline-block!important;margin-left:auto!important;padding:.2mm 1.3mm!important;
 border:.5pt solid var(--line2)!important;background:var(--paper-warm)!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important}
body .qt-iw-card h5{margin:0!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.45!important}
body .qt-iw-val{font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .qt-iw-desc{margin:.4mm 0 0!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--muted)!important}
body details.imp-more{border:0!important;border-top:.5pt dotted var(--line2)!important;background:transparent!important;
 padding:2mm 0 0!important;border-radius:0!important}
body details.imp-more summary{font-family:var(--sans)!important;font-size:7.8pt!important;
 letter-spacing:.06em!important;color:var(--fox-deep)!important;padding:1.4mm 0!important}
body details.imp-more > .qt-impact{margin:2.4mm 0 0!important}

/* —— 2.x 逐句白话 · 经句拆解（qt-chant） —— */
body .qt-chant{display:flex!important;flex-direction:column!important}
body .qt-chant-row{display:grid!important;grid-template-columns:11mm minmax(0,1fr)!important;
 gap:0 3.6mm!important;align-items:start!important;padding:3mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .qt-chant-row:nth-of-type(even){background:var(--paper-warm)!important}
body .qt-chant-row:last-child{border-bottom:0!important}
body .qt-chant-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:8.4mm!important;height:8.4mm!important;margin-top:.2mm!important;border:.5pt solid var(--line2)!important;
 background:var(--paper-warm)!important;font-family:var(--num)!important;font-size:8pt!important;
 font-weight:700!important;color:var(--muted)!important;line-height:1!important}
body .qt-chant-row.ji .qt-chant-no{border-color:var(--jade-deep)!important;background:var(--jade-wash)!important;color:var(--jade-deep)!important}
body .qt-chant-row.xiong .qt-chant-no{border-color:var(--cinnabar)!important;background:var(--cin-wash)!important;color:var(--cinnabar)!important}
body .qt-chant-row.fox .qt-chant-no{border-color:var(--fox-deep)!important;background:var(--fox-wash)!important;color:var(--fox-deep)!important}
body .qt-chant-main{min-width:0!important}
body .qt-chant-k{display:block!important;margin:0 0 .8mm!important;font-family:var(--serif)!important;
 font-size:10.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .qt-chant-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .qt-chant-v b{color:var(--ink)!important;font-weight:700!important}

/* —— 2.7 说卦取象 · 三栏（qt-images） —— */
body .qt-images{display:flex!important;flex-direction:column!important}
body .qt-img-row{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .qt-img-row:last-child{border-bottom:0!important}
body .qt-img-k{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.6!important}
body .qt-img-k::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .qt-images .qt-img-k.dot{color:var(--faint)!important}
body .qt-images .qt-img-k.dot::before{display:none!important}
body .qt-img-v{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.82!important;color:var(--ink2)!important}
body .qt-img-v b{color:var(--ink)!important}

/* —— 2.4 取象链路（qt-chain） —— */
body .qt-chain{display:flex!important;flex-direction:column!important}
body .qt-chain-row{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.4mm 4mm!important;border-bottom:.5pt dotted var(--line2)!important;background:var(--paper)!important}
body .qt-chain-row:last-child{border-bottom:0!important}
body .qt-chain-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.9!important}
body .qt-chain-b{min-width:0!important}
body .qt-chain-k{display:block!important;font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .qt-chain-v{margin:.4mm 0 0!important;font-family:var(--serif)!important;font-size:8.5pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}

/* —— 2.x 五步法落地 / 分歧裁断（qt-landing / qt-ruling） —— */
body article.verdict-card.qt-landing,body article.verdict-card.qt-ruling{
 margin:3mm 0 5.6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;border-radius:0!important;overflow:hidden!important;box-shadow:none!important}
body article.verdict-card.qt-landing .vc-head.qt-cap,body article.verdict-card.qt-ruling .vc-head.qt-cap{
 display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;
 padding:2.2mm 4mm 1.6mm!important;background:var(--paper-warm)!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body article.verdict-card.qt-landing .vc-head.qt-cap b,body article.verdict-card.qt-ruling .vc-head.qt-cap b{
 display:inline-flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;
 font-size:9.6pt!important;font-weight:700!important;letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body article.verdict-card.qt-landing .vc-head.qt-cap b::before,body article.verdict-card.qt-ruling .vc-head.qt-cap b::before{
 content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body article.verdict-card.qt-landing .vc-head.qt-cap > span,body article.verdict-card.qt-ruling .vc-head.qt-cap > span{
 display:inline!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;
 text-align:right!important;background:none!important;padding:0!important;margin:0!important}
body article.verdict-card.qt-landing .vc-head.qt-cap > span::before,body article.verdict-card.qt-ruling .vc-head.qt-cap > span::before{
 display:none!important}
body article.verdict-card.qt-landing .vc-body{padding:0 4mm 1.4mm!important;background:var(--paper)!important}
body article.verdict-card.qt-ruling .vc-body{padding:0 4mm 1.4mm!important;background:var(--paper)!important}
body article.verdict-card.qt-landing .vc-body > .qt-lnd-row{position:relative!important;margin:0!important;
 padding:2.6mm 0 2.6mm 4mm!important;border:0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.86!important;color:var(--ink2)!important;background:transparent!important}
body article.verdict-card.qt-landing .vc-body > .qt-lnd-row:last-child{border-bottom:0!important}
body article.verdict-card.qt-landing .vc-body > .qt-lnd-row.landing{background:var(--fox-wash)!important;
 box-shadow:inset 2pt 0 0 var(--fox-deep)!important;padding-left:3mm!important;padding-right:3mm!important}
body article.verdict-card.qt-landing .vc-body > .qt-lnd-row.evidence{box-shadow:inset 2pt 0 0 var(--ink2)!important}
body article.verdict-card.qt-landing .vc-body > .qt-lnd-row.counter{background:var(--cin-wash)!important;
 box-shadow:inset 2pt 0 0 var(--cinnabar)!important;padding-left:3mm!important;padding-right:3mm!important}
body article.verdict-card.qt-landing .vc-body > .qt-lnd-note{margin:0!important;padding:2.2mm 0 2.2mm 4mm!important;
 border:0!important;border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
 font-size:8.6pt!important;font-weight:600!important;line-height:1.8!important;color:var(--muted)!important}
body article.verdict-card.qt-landing .qt-lnd-row .p-label{display:inline-flex!important;align-items:center!important;
 width:auto!important;margin:0 2mm 0 0!important;padding:.2mm 1.6mm!important;border:.5pt solid var(--line2)!important;
 border-radius:0!important;background:var(--paper-warm)!important;color:var(--fox-deep)!important;
 font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;line-height:1.7!important;vertical-align:.1em!important;white-space:nowrap!important}
body article.verdict-card.qt-landing .qt-lnd-row.landing .p-label{border-color:var(--fox-deep)!important;background:var(--paper)!important}
body article.verdict-card.qt-landing .qt-lnd-row.counter .p-label{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body article.verdict-card.qt-ruling .vc-body .source-p.point{font-family:var(--serif)!important;
 font-size:8.8pt!important;font-weight:600!important;line-height:1.86!important}

/* —— 术语小抄（qt-gloss） —— */
body .qt-gloss{display:flex!important;flex-direction:column!important}
body .qt-gl-row{display:grid!important;grid-template-columns:24mm minmax(0,1fr) 26mm!important;
 gap:0 4mm!important;align-items:baseline!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .qt-gl-row:last-child{border-bottom:0!important}
body .qt-gl-k{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.5!important}
body .qt-gl-v{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .qt-gl-m{font-style:normal!important;font-family:var(--sans)!important;font-size:7pt!important;
 font-weight:700!important;color:var(--muted)!important;border-left:.5pt solid var(--line)!important;
 padding-left:3mm!important;line-height:1.6!important;text-align:right!important}

/* —— 口径声明 / 重申（qt-scope） —— */
body .qt-scope{display:flex!important;flex-direction:column!important}
body .qt-scope .source-p{margin:0!important;padding:3.2mm 4mm!important;border:0!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;
 line-height:1.86!important;color:var(--ink2)!important;background:var(--paper)!important}
body .qt-scope .source-p b{color:var(--ink)!important}
body .qt-scope--reclaim{border-top-color:var(--ochre)!important}
body .qt-scope--reclaim .qt-cap b::before{background:var(--ochre)!important}

/* —— 分歧并列 · 注家对峙（qt-diverge） —— */
body .qt-diverge{display:flex!important;flex-direction:column!important}
body .qt-dv-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .qt-sec{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3.2mm 4mm 3mm!important;border:0!important;border-top:2pt solid var(--ochre)!important;background:var(--paper)!important}
body .qt-sec:first-child{border-top-color:var(--cinnabar)!important}
body .qt-sec:last-child{border-top-color:var(--jade-deep)!important}
body .qt-sec header{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;
 gap:.4mm 2mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .qt-sec-tag{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:5.6mm!important;height:5.6mm!important;background:var(--cinnabar)!important;color:var(--paper)!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;line-height:1!important}
body .qt-sec:last-child .qt-sec-tag{background:var(--jade-deep)!important}
body .qt-sec header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;color:var(--ink)!important}
body .qt-sec header span{font-family:var(--serif)!important;font-size:7.8pt!important;color:var(--muted)!important}
body .qt-sec-judge{padding:1.8mm 0 1.4mm!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;line-height:1.7!important;color:var(--ink)!important}
body .qt-sec-why{padding:1.2mm 0 1.4mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important}
body .qt-sec-why i,body .qt-sec-rel i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important;margin-right:1.4mm!important}
body .qt-sec-why b{color:var(--ink)!important}
body .qt-sec-rel{margin:auto 0 0!important;padding:1.8mm 0 0 2.8mm!important;border-left:2pt solid var(--ochre)!important;
 border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}
body .qt-sec-rel b{color:var(--ink)!important}

/* —— 4.x 多维五件套（qt-dim） —— */
body article.verdict-card.qt-dim{margin:3mm 0 5.6mm!important;padding:0!important;background:var(--paper)!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;border-radius:0!important;overflow:hidden!important;box-shadow:none!important}
body article.verdict-card.qt-dim .vc-head{display:block!important;padding:3.2mm 4mm 2.4mm!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper-warm)!important}
body article.verdict-card.qt-dim .vc-head > span{display:inline-flex!important;align-items:center!important;
 gap:1.6mm!important;margin:0!important;padding:0!important;background:none!important;
 font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--fox-deep)!important}
body article.verdict-card.qt-dim .vc-head > span::before{content:""!important;width:1.6mm!important;
 height:1.6mm!important;background:var(--fox-deep)!important;opacity:1!important}
body article.verdict-card.qt-dim .vc-head .vc-conclusion{display:block!important;margin-top:1.6mm!important;
 font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 line-height:1.9!important;color:var(--ink)!important}
body article.verdict-card.qt-dim .vc-body{display:flex!important;flex-direction:column!important;
 padding:0 4mm 1.4mm!important;background:var(--paper)!important}
body article.verdict-card.qt-dim .vc-body > .qt-dim-row{margin:0!important;padding:2.4mm 0!important;
 border:0!important;border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;
 font-size:8.8pt!important;font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important;background:transparent!important}
body article.verdict-card.qt-dim .vc-body > .qt-dim-row:last-child{border-bottom:0!important}
body article.verdict-card.qt-dim .vc-body > .qt-dim-row.landing{background:var(--fox-wash)!important;
 border-left:2pt solid var(--fox-deep)!important;padding-left:3mm!important;padding-right:3mm!important}
body article.verdict-card.qt-dim .vc-body > .qt-dim-row.counter{background:var(--cin-wash)!important;
 border-left:2pt solid var(--cinnabar)!important;padding-left:3mm!important;padding-right:3mm!important}
body article.verdict-card.qt-dim .vc-body > .qt-dim-row.evidence{box-shadow:inset 2pt 0 0 var(--ink2)!important}

/* —— 5.1 吉凶评级（qt-rates） —— */
body .qt-rates{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0!important;background:var(--line)!important}
body .qt-rates .qt-cap{grid-column:1/-1!important;margin:0!important}
body .qt-rate{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3.2mm 4mm 2.8mm!important;border:0!important;border-top:2pt solid var(--line2)!important;background:var(--paper)!important}
body .qt-rate.ji{border-top-color:var(--jade-deep)!important}
body .qt-rate.mid{border-top-color:var(--ochre)!important}
body .qt-rate.total{border-top-color:var(--fox-deep)!important;background:var(--fox-wash)!important}
body .qt-rate header{padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .qt-rate header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .qt-rate-score{display:flex!important;align-items:baseline!important;gap:2.4mm!important;padding:1.4mm 0 1mm!important}
body .qt-rate-score > b{font-family:var(--num)!important;font-size:19pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1!important}
body .qt-rate.ji .qt-rate-score > b{color:var(--jade-deep)!important}
body .qt-rate.mid .qt-rate-score > b{color:var(--ochre)!important}
body .qt-rate.total .qt-rate-score > b{color:var(--fox-deep)!important}
body .qt-rate-score > em{font-style:normal!important;font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:700!important;color:var(--ink)!important;letter-spacing:.06em!important}
body .qt-rate-score > em b{font-family:var(--serif)!important;font-size:inherit!important;font-weight:700!important;color:inherit!important}
body .qt-rate-track{height:1.6mm!important;background:var(--line)!important;margin-bottom:1.2mm!important}
body .qt-rate-track i{display:block!important;height:100%!important;background:var(--ink2)!important}
body .qt-rate.ji .qt-rate-track i{background:var(--jade-deep)!important}
body .qt-rate.mid .qt-rate-track i{background:var(--ochre)!important}
body .qt-rate.total .qt-rate-track i{background:var(--fox-deep)!important}
body .qt-rate p{margin:0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}

/* —— 5.2 评级归因（qt-whys） —— */
body .qt-whys{display:flex!important;flex-direction:column!important}
body .qt-why{display:grid!important;grid-template-columns:9mm 27mm minmax(0,1fr)!important;
 gap:0 3.4mm!important;align-items:baseline!important;padding:2.6mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .qt-why:last-child{border-bottom:0!important}
body .qt-why > b:first-child{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;
 color:var(--cinnabar)!important;line-height:1.9!important}
body .qt-why > b.qt-why-k{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.55!important}
body .qt-why span{font-family:var(--serif)!important;font-size:8.3pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important}

/* —— 5.3 差距对照（qt-gap） —— */
body .qt-gap{display:flex!important;flex-direction:column!important}
body .qt-gap .source-p{margin:0!important;padding:3mm 4mm!important;border:0!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.84!important;color:var(--ink2)!important;background:var(--paper)!important}
body .qt-gap .source-p b{color:var(--ink)!important}

/* —— 5.4 操作意义（qt-ops） —— */
body .qt-ops{display:flex!important;flex-direction:column!important}
body .qt-ops .qt-ops-lead{margin:0!important;padding:3mm 4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper-warm)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.8!important;color:var(--ink2)!important}
body .qt-ops .qt-ops-lead b{color:var(--ink)!important}
body .qt-ops-row{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:start!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .qt-ops-row:last-child{border-bottom:0!important}
body .qt-ops-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:8.6mm!important;height:8.6mm!important;margin-top:.2mm!important;background:var(--fox-deep)!important;
 color:var(--paper)!important;font-family:var(--num)!important;font-size:8.6pt!important;font-weight:700!important;line-height:1!important}
body .qt-ops-b{min-width:0!important}
body .qt-ops-k{display:block!important;font-family:var(--serif)!important;font-size:10.2pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .qt-ops-v{margin:.4mm 0 0!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}

/* —— 确定性标注 · 置信阶梯（qt-certs） —— */
body .qt-certs{display:flex!important;flex-direction:column!important}
body .qt-cert{padding:3mm 4mm 2.8mm!important;border-bottom:.5pt solid var(--line)!important;background:var(--paper)!important}
body .qt-cert:last-child{border-bottom:0!important}
body .qt-cert-h{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1mm!important}
body .qt-cert-h b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;color:var(--ink)!important}
body .qt-cert-h em{margin-left:auto!important;font-style:normal!important;font-family:var(--num)!important;
 font-size:11pt!important;font-weight:700!important;color:var(--ochre)!important;white-space:nowrap!important}
body .qt-cert.ji .qt-cert-h em{color:var(--jade-deep)!important}
body .qt-cert.mid .qt-cert-h em{color:var(--ochre)!important}
body .qt-cert.low .qt-cert-h em{color:var(--cinnabar)!important}
body .qt-cert-track{height:1.6mm!important;background:var(--line)!important;margin-bottom:1.2mm!important}
body .qt-cert-track i{display:block!important;height:100%!important;background:var(--ochre)!important}
body .qt-cert.ji .qt-cert-track i{background:var(--jade-deep)!important}
body .qt-cert.mid .qt-cert-track i{background:var(--ochre)!important}
body .qt-cert.low .qt-cert-track i{background:var(--cinnabar)!important}
body .qt-cert-val{margin:0!important;font-family:var(--serif)!important;font-size:9.2pt!important;
 font-weight:700!important;line-height:1.68!important;color:var(--ink)!important}
body .qt-cert-why{margin:.8mm 0 0!important;font-family:var(--sans)!important;font-size:7pt!important;
 font-weight:600!important;line-height:1.62!important;color:var(--muted)!important}

/* —— 8. 应期 · 查表型不给应期（qt-notime） —— */
body .qt-notime{display:flex!important;flex-direction:column!important}
body .qt-notime-v{margin:0!important;padding:3mm 4mm 2.8mm!important;border-bottom:.5pt solid var(--line)!important;
 background:var(--fox-wash)!important;font-family:var(--serif)!important;font-size:9.2pt!important;
 font-weight:700!important;line-height:1.84!important;color:var(--ink)!important}
body .qt-nt-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .qt-nt-row{display:flex!important;flex-direction:column!important;gap:.8mm!important;padding:2.6mm 3.6mm!important;background:var(--paper)!important}
body .qt-nt-row b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .qt-nt-row span{font-family:var(--sans)!important;font-size:7pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ochre)!important}
body .qt-nt-row em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .qt-nt-row.qt-nt-warn span{color:var(--cinnabar)!important}

/* —— 9. 趋吉避凶（金标行动盘） —— */
body .qt-actions.art-board,body .qt-avoid.art-board{margin:3mm 0 5.6mm!important}
body .qt-actions.art-board--ring .artb-ring{margin:0!important}

/* —— 10. 风险边界（qt-bound 挂在 verdict-card 上，样式走金标 art-vc-plain） —— */
body article.verdict-card.art-vc-plain.qt-bound{margin:3mm 0 4.2mm!important}

/* —— 窄屏只重排，不隐藏内容 —— */
@media (max-width:760px){
 body .qt-board .qt-tiles .qt-tile{flex:1 1 calc(50% - 1px)!important;min-width:calc(50% - 1px)!important}
 body .qt-lookup .qt-lk-flow{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qt-iw-card{flex:1 1 100%!important;min-width:100%!important}
 body .qt-rates,body .qt-dv-grid,body .qt-nt-grid{grid-template-columns:1fr!important}
 body .qt-legend .qt-lg,body .qt-gl-row,body .qt-img-row,body .qt-ops-row{grid-template-columns:1fr!important;gap:.6mm 0!important}
 body .qt-why{grid-template-columns:8mm minmax(0,1fr)!important}
 body .qt-why > b.qt-why-k{grid-column:2!important}
 body .qt-why span{grid-column:1/-1!important;margin-top:.4mm!important}
 body .qt-chant-row{grid-template-columns:10mm minmax(0,1fr)!important;gap:0 2.6mm!important;padding:2.8mm 3mm!important}
 body article.verdict-card.qt-dim .vc-head{padding:3mm 3mm 2.2mm!important}
 body article.verdict-card.qt-dim .vc-body{padding:0 3mm 1mm!important}
 body .qt-gl-m{border-left:0!important;border-top:.5pt solid var(--line)!important;padding-left:0!important;padding-top:1mm!important;text-align:left!important}
}
"""


# ---------------------------------------------------------------- 基础辅助

def _cls(el):
    v = el.get("class") or []
    return list(v) if not isinstance(v, str) else v.split()


def _add(el, *names):
    if el is None:
        return
    cls = _cls(el)
    for n in names:
        if n not in cls:
            cls.append(n)
    el["class"] = cls


def _mk(html):
    return soup_of(html)


def _plain(html):
    s = str(html or "")
    if "<" not in s:
        return s.strip()
    return BeautifulSoup(s, "html.parser").get_text("", strip=True)


def _h3(soup, prefix):
    for h in soup.find_all("h3"):
        if txt(h).startswith(prefix):
            return h
    return None


def _h2(soup, kw):
    for h in soup.find_all("h2"):
        if kw in txt(h):
            return h
    return None


def _sibs_until(el, stops=("h2", "h3")):
    out = []
    s = el.find_next_sibling()
    while s is not None and s.name not in stops:
        out.append(s)
        s = s.find_next_sibling()
    return out


def _sub_h3(h3):
    t = re.sub(r"^\s*\d+(?:\.\d+)?\s*", "", txt(h3))
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _point_val(p):
    if p is None:
        return ""
    frag = BeautifulSoup(str(p), "html.parser").find("p")
    if frag is None:
        return txt(p)
    lab = frag.select_one(".p-label")
    if lab is not None:
        lab.decompose()
    return txt(frag)


def _rating_summary(soup):
    for rate in soup.select(".qt-rates .qt-rate"):
        hb = rate.select_one("header b")
        if hb is not None and "综合" in txt(hb):
            em = rate.select_one(".qt-rate-score em")
            sc = rate.select_one(".qt-rate-score > b")
            if em is not None:
                r = txt(em) or txt(em.find("b"))
                s = txt(sc) if sc is not None else ""
                return r, s
    return "", ""


def _ledger_items(led):
    items = []
    for i, li in enumerate(led.select(".art-li"), 1):
        cls = _cls(li)
        tone = "ji" if "ji" in cls else ("xiong" if "xiong" in cls else ("fox" if "fox" in cls else ""))
        no_el = li.select_one(".art-li-no")
        no = txt(no_el) or f"{i:02d}"
        k_el = li.select_one(".art-li-k")
        tag = ""
        if k_el is not None:
            tg = k_el.select_one(".art-tag")
            if tg is not None:
                tag = txt(tg)
                tg.decompose()
        k_html = inner(k_el) if k_el is not None else ""
        v_el = li.select_one(".art-li-v")
        v_html = inner(v_el) if v_el is not None else ""
        if not (k_html or v_html):
            main_el = li.select_one(".art-li-main")
            v_html = inner(main_el) if main_el is not None else ""
        if not (k_html or v_html):
            continue
        items.append({"no": no, "tone": tone, "tag": tag, "k": k_html, "v": v_html})
    return items


def _cap_vc(card, title, sub):
    head = card.select_one(".vc-head")
    if head is None:
        return
    head.clear()
    head["class"] = ["vc-head", "art-vc-head-mini", "qt-cap"]
    b = _mk(f'<b>{esc(title)}</b>')
    sp = _mk(f'<span>{esc(sub)}</span>')
    if b is not None:
        head.append(b)
    if sp is not None:
        head.append(sp)


# ---------------------------------------------------------------- 各章重设计

def _polish_gloss(soup):
    for gl in list(soup.select(".at-gloss")):
        rows = []
        for it in gl.select(".atg-item"):
            k = txt(it.find("b"))
            p = it.find("p")
            v = inner(p) if p is not None else ""
            m = it.find("em")
            mv = txt(m) if m is not None else ""
            if not (k or _plain(v)):
                continue
            rows.append(f'<article class="qt-gl-row"><span class="qt-gl-k">{esc(k)}</span>'
                        f'<p class="qt-gl-v">{v}</p>'
                        f'<em class="qt-gl-m">{esc(mv)}</em></article>')
        if not rows:
            continue
        new = _mk('<div class="qt-gloss"><div class="qt-cap"><b>术语小抄 · 六亲辞典</b>'
                  '<span>用神 · 妻财 · 官鬼 · 兄弟 —— 读辞前先认名</span></div>'
                  + "".join(rows) + '</div>')
        gl.replace_with(new)


def _polish_scope(soup):
    # 盘面事实：口径声明
    h = _h2(soup, "盘面事实")
    if h is not None:
        for s in _sibs_until(h):
            if s.name == "p" and "source-p" in _cls(s) and not any(
                    c.startswith("qt-") for c in _cls(s)):
                wrap = _mk('<div class="qt-scope"><div class="qt-cap"><b>口径声明 · 只取一法</b>'
                           '<span>一问一法 · 四法不混算 —— 缺「法」即不合格</span></div></div>')
                s.insert_before(wrap)
                wrap.append(s.extract())
                break
    # 重申：范围与归属
    h = _h2(soup, "重申")
    if h is not None:
        for s in _sibs_until(h):
            if s.name == "p" and "source-p" in _cls(s):
                wrap = _mk('<div class="qt-scope qt-scope--reclaim"><div class="qt-cap"><b>重申 · 范围与归属</b>'
                           '<span>本卷只覆盖一法 · 别术另起报告</span></div></div>')
                s.insert_before(wrap)
                wrap.append(s.extract())
                break


def _polish_pan(soup):
    fig = soup.select_one("figure.pan-card")
    if fig is None:
        return None
    _add(fig, "qt-pan")
    pc = fig.select_one(".pan-cap")
    if pc is not None:
        original = txt(pc) or "卦象盘图"
        pc.clear()
        pc["class"] = ["pan-cap", "qt-cap"]
        for piece in frag(
                f'<b>卦象盘图 · {esc(original)}</b>'
                f'<span>法 → 象 → 辞 → 断 —— 先核对起法与盘面，再查辞落断</span>'):
            pc.append(piece)
    return fig


def _polish_legend(soup, fig):
    if fig is None or soup.select_one(".qt-legend") is not None:
        return
    # 本盘要点：从盘面与检索卡注入
    benbian = ""
    lead = soup.select_one(".qt-sum .qt-lead")
    if lead is not None:
        b = lead.find("b")
        sp = lead.find("span")
        if b is not None:
            benbian = re.sub(r"\s+", " ", txt(b).replace("→", " → ")).strip()
        tail = txt(sp) if sp is not None else ""
        if tail:
            benbian = (benbian + "（" + tail + "）") if benbian else tail
    yuan = ""
    for p in soup.select(".verdict-card .source-p.point"):
        lab = txt(p.select_one(".p-label")) or p.get("data-k") or ""
        if "原文" in lab:
            yuan = _point_val(p)
            break
    rlabel, rscore = _rating_summary(soup)
    now = []
    if benbian:
        now.append(f"<b>象</b> {esc(benbian)}")
    if yuan:
        now.append(f"<b>辞</b> {esc(yuan)}")
    if rlabel:
        now.append(f"<b>断</b> {esc(rlabel)}{(' ' + esc(rscore)) if rscore else ''} · 查表型不给应期")
    rows = [
        ('读法一', '上段「法 / 数」＝输入事实，写明用哪一法、怎么起。'),
        ('读法二', '中段「卦 / 辞」＝所得之卦与照录原文，一字不改。'),
        ('读法三', '下段「断」＝吉凶定性 + 宜进宜缓 + 应期明标「查表型不判」。'),
    ]
    cards = "".join(
        f'<article class="qt-lg"><span class="qt-lg-k">{esc(k)}</span>'
        f'<p class="qt-lg-v">{esc(v)}</p></article>' for k, v in rows)
    if now:
        cards += ('<article class="qt-lg qt-lg-now"><span class="qt-lg-k">本盘要点</span>'
                  f'<p class="qt-lg-v">焦氏易林 · 一问一法（六爻铜钱卦起卦）—— '
                  + " ｜ ".join(now) + '</p></article>')
    new = _mk('<div class="qt-legend"><div class="qt-cap"><b>盘图读法 · 三行读图</b>'
              '<span>读法一 / 二 / 三 —— 固定三行 · 缺一行不合格</span></div>'
              + cards + '</div>')
    fig.insert_after(new)


def _polish_board(soup):
    el = soup.select_one(".qt-sum")
    if el is None:
        return
    _add(el, "qt-board")
    cap(el, "卦体档案 · 盘面字段",
        "取自排盘结果 —— 六爻底盘 · 宫 / 世应 / 月建日辰旬空 / 用神旺衰 / 吉凶评分", "qt-cap")
    for tile in el.select(".qt-tile"):
        i_el = tile.find("i")
        key = txt(i_el)
        if key in ("月建", "日辰", "旬空"):
            _add(tile, "is-sky")
        elif key in ("宫", "世爻", "应爻"):
            _add(tile, "is-body")
        elif key:
            _add(tile, "is-judge")
        if key == "用神":
            _add(tile, "use")


def _polish_lookup(soup):
    if soup.select_one(".qt-lookup") is not None:
        return
    h3 = _h3(soup, "1.3")
    if h3 is None:
        return
    sibs = _sibs_until(h3)
    if not sibs:
        return
    vc = None
    for s in sibs:
        if s.name == "article" and "verdict-card" in _cls(s):
            vc = s
            break
    data = {}
    if vc is not None:
        for p in vc.select("p.source-p.point"):
            lab = txt(p.select_one(".p-label")) or p.get("data-k") or ""
            data[lab] = _point_val(p)
    ben = data.get("本卦", "")
    bian = data.get("变卦", "")
    jian = data.get("检索键", "")
    pos = data.get("对应条目位置", "")
    yuan = data.get("原文", "")
    rlabel, rscore = _rating_summary(soup)
    if not (jian or ben):
        return
    def _c(k, kcls, v, sub, extra=""):
        return (f'<article class="qt-lk-col {kcls}"><span class="qt-lk-k">{esc(k)}</span>'
                f'<b class="{extra}">{esc(v)}</b><p>{esc(sub)}</p></article>')
    flow = (
        _c("法", "qt-lk-fa", "焦氏易林", "本卦 → 变卦检索 · 六爻铜钱卦起卦 · 一问一法") +
        _c("象", "qt-lk-xiang", jian or "本卦变卦", " → ".join(x for x in (ben, bian) if x)) +
        _c("辞", "qt-lk-ci", yuan or "照录原文", ("对应条目位置：" + pos if pos else "照录原文") + " · 一字不改", "qt-lk-quote") +
        _c("断", "qt-lk-duan", rlabel or "吉凶定性", (rscore + " · " if rscore else "") + "查表型不给应期")
    )
    wrap = _mk('<div class="qt-lookup"><div class="qt-cap"><b>焦氏易林检索 · 四栏查辞</b>'
               '<span>法 → 象 → 辞 → 断 —— 一问一法 · 查表即断 · 不给应期</span></div>'
               f'<div class="qt-lk-flow">{flow}</div></div>')
    sibs[0].insert_before(wrap)
    for s in sibs:
        wrap.append(s.extract())
    if vc is not None:
        _add(vc, "qt-lk-card")


_IMP_RENAME = {
    "zw-impact": "qt-impact", "zwi-spectrum": "qt-iw-spectrum", "zwi-spec-top": "qt-iw-top",
    "zwi-bar": "qt-iw-bar", "zwi-legend": "qt-iw-legend", "zwi-group": "qt-iw-group",
    "zwi-group-h": "qt-iw-ghead", "zwi-grid": "qt-iw-grid", "zwi-card": "qt-iw-card",
    "zwi-no": "qt-iw-no", "zwi-tag": "qt-iw-tag", "zwi-val": "qt-iw-val", "zwi-desc": "qt-iw-desc",
}


def _polish_impact(soup):
    for imp in list(soup.select(".zw-impact")):
        in_more = imp.find_parent("details", class_="imp-more") is not None
        if in_more:
            det = imp.find_parent("details")
            if det is not None:
                _add(det, "qt-more")
        imp["class"] = ["qt-impact"]
        for el in imp.find_all(True):
            cls = _cls(el)
            newc = [_IMP_RENAME.get(c, c) for c in cls]
            if newc != cls:
                el["class"] = newc
        if in_more:
            cap(imp, "盘面影响 · 细节十项",
                "应期刻度 · 取象补充 · 自检记录 —— 按决定力分层", "qt-cap")
        else:
            cap(imp, "盘面影响总表",
                "八列盘面因素 · 按决定力分层 —— 决定 / 修正 / 刻度 / 取象 / 无影响", "qt-cap")


def _chant_html(items, title, sub):
    rows = []
    for it in items:
        tone = (" " + it["tone"]) if it["tone"] else ""
        tag = f'<em class="qt-chant-tag">{esc(it["tag"])}</em>' if it.get("tag") else ""
        k = it.get("k") or ""
        v = it.get("v") or ""
        k_html = f'<b class="qt-chant-k">{k}</b>' if _plain(k).strip() else ""
        v_html = f'<div class="qt-chant-v">{v}</div>' if v.strip() else ""
        rows.append(f'<article class="qt-chant-row{tone}"><span class="qt-chant-no">{esc(it["no"])}</span>'
                    f'<div class="qt-chant-main">{tag}{k_html}{v_html}</div></article>')
    return (f'<div class="qt-chant"><div class="qt-cap"><b>{esc(title)}</b>'
            f'<span>{esc(sub)}</span></div>' + "".join(rows) + '</div>')


def _chain_html(items):
    rows = []
    for it in items:
        k = it.get("k") or ""
        v = it.get("v") or ""
        k_html = f'<b class="qt-chain-k">{k}</b>' if _plain(k).strip() else ""
        v_html = f'<p class="qt-chain-v">{v}</p>' if v.strip() else ""
        rows.append(f'<div class="qt-chain-row"><span class="qt-chain-no">{esc(it["no"])}</span>'
                    f'<div class="qt-chain-b">{k_html}{v_html}</div></div>')
    return ('<div class="qt-chain"><div class="qt-cap"><b>取象链路 · 象的翻译</b>'
            '<span>震 → 萑苇 / 苍筤竹 → 中空 → 瓠 → 枯而不朽 → 利济舟</span></div>'
            + "".join(rows) + '</div>')


def _images_html(rows, sub):
    out = []
    for k, v_html in rows:
        dot = " dot" if k.strip() in ("·", "•", "-") else ""
        out.append(f'<article class="qt-img-row"><span class="qt-img-k{dot}">{esc(k)}</span>'
                   f'<div class="qt-img-v">{v_html}</div></article>')
    return ('<div class="qt-images"><div class="qt-cap"><b>逐句白话 · 说卦取象</b>'
            f'<span>{esc(sub)}</span></div>' + "".join(out) + '</div>')


def _tone_landing(p):
    cls = _cls(p)
    lab_el = p.select_one(".p-label")
    label = txt(lab_el) if lab_el is not None else ""
    if not label:
        _add(p, "qt-lnd-note")
        return
    _add(p, "qt-lnd-row")
    if "错" in label or "反例" in label:
        _add(p, "counter")
    elif "落到" in label or "套到" in label or "本卦" in label:
        _add(p, "landing")
    elif "依据" in label or "证据" in label:
        _add(p, "evidence")
    else:
        _add(p, "plain")


def _polish_verses(soup):
    for n in range(1, 8):
        h3 = _h3(soup, f"2.{n}")
        if h3 is None:
            continue
        sibs = _sibs_until(h3)
        if not sibs:
            continue
        chant_done = False
        last_qt = None
        for s in list(sibs):
            cls = _cls(s)
            if "grp-label" in cls:
                s.decompose()
                continue
            if s.name == "div" and "art-ledger" in cls:
                items = _ledger_items(s)
                if not items:
                    continue
                if n == 4 and chant_done:
                    new = _mk(_chain_html(items))
                else:
                    new = _mk(_chant_html(items, "逐句白话 · 经句拆解", _sub_h3(h3)))
                    chant_done = True
                if new is not None:
                    s.replace_with(new)
                    last_qt = new
                continue
            if s.name == "div" and "gloss" in cls:
                items = []
                for i, row in enumerate(s.select(".gl-row"), 1):
                    q = row.select_one(".gl-q")
                    a = row.select_one(".gl-a")
                    if q is None and a is None:
                        continue
                    items.append({"no": f"{i:02d}", "tone": "", "tag": "",
                                  "k": inner(q) if q is not None else "",
                                  "v": inner(a) if a is not None else ""})
                if not items:
                    continue
                new = _mk(_chant_html(items, "逐句白话 · 注文拆解", _sub_h3(h3)))
                if new is not None:
                    s.replace_with(new)
                    last_qt = new
                    chant_done = True
                continue
            if s.name == "div" and "def-list" in cls:
                rows = []
                for r in s.select(".def-row"):
                    k = txt(r.select_one(".def-k"))
                    v_el = r.select_one(".def-v")
                    rows.append((k, inner(v_el) if v_el is not None else ""))
                if not rows:
                    continue
                new = _mk(_images_html(rows, _sub_h3(h3)))
                if new is not None:
                    s.replace_with(new)
                    last_qt = new
                    chant_done = True
                continue
        # 五步法落地：收集剩余段落 / 已有判断卡
        remain = []
        for s in _sibs_until(h3):
            cls = _cls(s)
            if s.name == "blockquote":
                continue
            if any(c.startswith("qt-") for c in cls):
                continue
            if s.name == "article" and "verdict-card" in cls:
                remain.append(s)
            elif s.name == "p":
                remain.append(s)
        if not remain:
            continue
        vc = next((x for x in remain if x.name == "article" and "verdict-card" in _cls(x)), None)
        if vc is None:
            vc = _mk('<article class="verdict-card art-vc-plain qt-landing">'
                     '<div class="vc-head art-vc-head-mini"></div><div class="vc-body"></div></article>')
            if vc is None:
                continue
            anchor = last_qt if last_qt is not None else h3
            anchor.insert_after(vc)
            body = vc.select_one(".vc-body")
            for node in remain:
                if body is not None:
                    body.append(node.extract())
        else:
            _add(vc, "qt-landing")
            body = vc.select_one(".vc-body")
            if body is not None:
                seen = False
                before, after = [], []
                for node in remain:
                    if node is vc:
                        seen = True
                        continue
                    (after if seen else before).append(node)
                first_child = body.find(recursive=False)
                for node in before:
                    if first_child is not None:
                        first_child.insert_before(node.extract())
                    else:
                        body.append(node.extract())
                for node in after:
                    body.append(node.extract())
        _cap_vc(vc, "五步法 · 落地本盘",
                "逐句落到本盘 · 套到本卦 / 落到你 / 什么时候算我错")
        body = vc.select_one(".vc-body")
        if body is not None:
            for p in list(body.find_all("p", recursive=False)):
                cls = _cls(p)
                if "lead-p" in cls:
                    b = p.find("b", recursive=False)
                    label = txt(b) if b is not None else "落到你身上"
                    sp = p.find("span", recursive=False)
                    body_html = inner(sp) if sp is not None else inner(p)
                    q = esc(label).replace('"', "&quot;")
                    newp = _mk(f'<p class="source-p point qt-lnd-row landing" data-k="{q}" '
                               f'data-key="landing"><span class="p-label">{esc(label)}</span>{body_html}</p>')
                    if newp is not None:
                        p.replace_with(newp)
                        p = newp
                if "source-p" in _cls(p) or "qt-lnd-row" in _cls(p) or "qt-lnd-note" in _cls(p):
                    if "qt-lnd-row" not in _cls(p) and "qt-lnd-note" not in _cls(p):
                        _tone_landing(p)


def _polish_diverge(soup):
    sect = soup.select_one(".qt-sects")
    if sect is not None:
        cards = list(sect.select("article.qt-sec"))
        grid = _mk('<div class="qt-dv-grid"></div>')
        for i, a in enumerate(cards):
            _add(a, "qt-sec")
            hd = a.find("header")
            if hd is not None and hd.find("i", class_="qt-sec-tag") is None:
                tag = _mk(f'<i class="qt-sec-tag">{"甲乙丙丁"[i] if i < 4 else str(i + 1)}</i>')
                if tag is not None:
                    hd.insert(0, tag)
            if grid is not None:
                grid.append(a.extract())
        new = _mk('<div class="qt-diverge"><div class="qt-cap"><b>注家对峙 · 不强行归一</b>'
                  '<span>翟云升（保守派）对尚秉和（取象派）—— 两说并列，各自成说</span></div></div>')
        if new is not None:
            if grid is not None:
                new.append(grid)
            sect.replace_with(new)
    # 分歧段里的本报告处理卡 → qt-ruling
    h2 = _h2(soup, "分歧并列")
    if h2 is not None:
        for s in _sibs_until(h2):
            if s.name == "article" and "verdict-card" in _cls(s):
                _add(s, "qt-ruling")
                _cap_vc(s, "裁决 · 本报告的处理", "逐句落到本盘 · 两派并列，不强行归一")
                break


def _polish_dims(soup):
    for i in range(1, 7):
        h3 = _h3(soup, f"4.{i}")
        if h3 is None:
            continue
        card = None
        for s in _sibs_until(h3):
            if s.name == "article" and "verdict-card" in _cls(s):
                card = s
                break
        if card is None:
            continue
        _add(card, "qt-dim")
        if card.find(class_="qt-cap") is None:
            c = _mk(f'<div class="qt-cap"><b>{i:02d} · {esc(_sub_h3(h3))}</b>'
                    '<span>五件套 —— 结论 / 依据 / 术语解读 / 落到你 / 反例</span></div>')
            if c is not None:
                card.insert(0, c)
        for p in card.select(".vc-body > p"):
            _add(p, "qt-dim-row")
            label = txt(p.select_one(".p-label"))
            if "反例" in label or "错" in label:
                _add(p, "counter")
            elif "落到" in label or "本卦" in label:
                _add(p, "landing")
            elif "依据" in label:
                _add(p, "evidence")
            elif "术语" in label:
                _add(p, "term")


def _polish_rating(soup):
    # 5.1 四层校分
    rates = soup.select_one(".qt-rates")
    if rates is not None:
        cap(rates, "吉凶评级 · 四层校分",
            "卦象本身 → 主条目 → 经传锚点 → 综合评级 —— 分值只作刻度，不作定论", "qt-cap")
        for rate in rates.select(".qt-rate"):
            hb = rate.select_one("header b")
            if hb is not None and "综合" in txt(hb):
                _add(rate, "total")
    # 5.2 为什么不是大吉
    whys = soup.select_one(".qt-whys")
    if whys is not None:
        cap(whys, "评级归因 · 为什么不是大吉",
            "用神旺衰 / 动爻数 / 世应关系 / 主条目定位 / 经传定位 —— 五条降档因素", "qt-cap")
    # 5.3 差距对照
    h3 = _h3(soup, "5.3")
    if h3 is not None and soup.select_one(".qt-gap") is None:
        for s in _sibs_until(h3):
            if s.name == "p" and "source-p" in _cls(s):
                wrap = _mk('<div class="qt-gap"><div class="qt-cap"><b>差距对照 · 距离大吉</b>'
                           '<span>逐条对照「大吉」门槛 —— 差在哪、缺什么，说清楚</span></div></div>')
                if wrap is not None:
                    s.insert_before(wrap)
                    wrap.append(s.extract())
                break
    # 5.4 操作意义
    h3 = _h3(soup, "5.4")
    if h3 is not None and soup.select_one(".qt-ops") is None:
        sibs = _sibs_until(h3)
        if sibs:
            wrap = _mk('<div class="qt-ops"><div class="qt-cap"><b>操作意义 · 四步落地</b>'
                       '<span>找到枯瓠 → 磨一磨 → 带敬畏心 → 等立春渡江</span></div></div>')
            if wrap is not None:
                sibs[0].insert_before(wrap)
                for s in sibs:
                    cls = _cls(s)
                    if s.name == "div" and "art-ledger" in cls:
                        for it in _ledger_items(s):
                            k = it.get("k") or ""
                            v = it.get("v") or ""
                            k_html = f'<b class="qt-ops-k">{k}</b>' if _plain(k).strip() else ""
                            v_html = f'<p class="qt-ops-v">{v}</p>' if v.strip() else ""
                            row = _mk(f'<div class="qt-ops-row"><span class="qt-ops-no">{esc(it["no"])}</span>'
                                      f'<div class="qt-ops-b">{k_html}{v_html}</div></div>')
                            if row is not None:
                                wrap.append(row)
                        s.decompose()
                    elif s.name == "p":
                        _add(s, "qt-ops-lead")
                        wrap.append(s.extract())


def _polish_certs(soup):
    certs = soup.select_one(".qt-certs")
    if certs is None:
        return
    cap(certs, "确定性标注 · 置信阶梯",
        "事实可复核 · 推演有折扣 —— 置信百分比逐项标出", "qt-cap")
    for em in certs.select(".qt-cert-why"):
        t = txt(em)
        if "（" in t and not t.endswith("）"):
            em.string = t + "）"


def _polish_notime(soup):
    h = _h2(soup, "应期")
    if h is None:
        return
    for s in _sibs_until(h):
        cls = _cls(s)
        if s.name == "p" and ("art-no-forecast" in cls or "qt-notime-v" in cls):
            orig = inner(s)
            rows = [
                ("灵棋经", "查表型，不给应期", "《灵棋经》提要唯载卦辞体例"),
                ("焦氏易林", "查表型，不给应期", "本卷断法 · 查表型不给应期"),
                ("周公解梦", "查表型，不给应期", "本卷断法 · 查表型不给应期"),
                ("文王金钱课", "查表型，不给应期", "本卷断法 · 查表型不给应期"),
                ("被问「何时」", "明写「本术无应期层」", "转六爻 / 梅花 / 小六壬", "qt-nt-warn"),
                ("只可给定性快慢", "吉辞多主速、凶辞多主迟（读法，非应期）", "快慢是语气，不是日期"),
            ]
            cells = []
            for r in rows:
                tone = (" " + r[3]) if len(r) > 3 else ""
                cells.append(f'<div class="qt-nt-row{tone}"><b>{esc(r[0])}</b>'
                             f'<span>{esc(r[1])}</span><em>{esc(r[2])}</em></div>')
            new = _mk('<div class="qt-notime"><div class="qt-cap"><b>应期 · 查表型不给应期</b>'
                      '<span>辞文是字典式吉凶定性，不含时间轴 —— 问「何时」请转六爻 / 梅花 / 小六壬</span></div>'
                      f'<p class="qt-notime-v">{orig}</p>'
                      f'<div class="qt-nt-grid">{"".join(cells)}</div></div>')
            if new is not None:
                s.replace_with(new)
            break


def _h3_node(num, title, sub=""):
    s = f'<span class="h3-s">{esc(sub)}</span>' if sub else ""
    return soup_of(
        f'<h3 class="source-sub"><span class="h3-plate"><span class="h3-n">{esc(num)}</span>'
        f'<span class="h3-t">{esc(title)}</span></span>{s}</h3>')


def _summary_node(soup):
    """9.3 白话总结：聚合结论总结 final-verdict 已有正文（不改写事实）。"""
    lead = ""
    items = []
    extra = []
    fv = soup.select_one(".final-verdict")
    if fv is not None:
        fm = fv.select_one(".fv-main")
        lead = inner(fm) if fm is not None else ""
        for part in fv.select(".fv-part"):
            hn = part.select_one(".fv-h")
            ht = txt(hn) if hn is not None else ""
            if "整件事" in ht:
                t = part.select_one(".fv-t")
                if t is not None and _plain(inner(t)).strip():
                    extra.append(inner(t))
            elif "关键在这几处" in ht:
                for li in part.select(".fv-ul li"):
                    v = inner(li)
                    if _plain(v).strip():
                        items.append(v)
    if not items:
        items = extra
    if not lead and items:
        lead = items.pop(0)
    if not lead:
        return None
    return soup_of(summary_html("9.3", lead, items, title="白话总结",
                                sub="给你自己看的一段", kicker="白话 · 说人话"))


def _step_node():
    """9.4 今日可行的一小步：复用原文最具体的动作（5.4 第一步 + 2.4 识别枯瓠）。"""
    html = ('<div class="step-line"><b>找到你那个「枯瓠」</b>——你手里不新但能用的那个东西。'
            '别扔它，反而要把它磨一磨、擦一擦。你需要去识别你身上的那个「枯瓠」是什么——'
            '它不是新的、不是亮的、不是最显眼的，但它中空、有通道、不会坏。</div>')
    return soup_of(html)


def _polish_actions(soup):
    h2 = _h2(soup, "趋吉避凶")
    if h2 is None:
        return
    act = None
    for s in _sibs_until(h2):
        cls = _cls(s)
        if s.name == "div" and ("at-actions" in cls or "qt-actions" in cls):
            act = s
            break
    if act is None:
        act = soup.select_one(".at-actions, .qt-actions")
    if act is None:
        return
    qu_body = "按上文断语里「顺」的那一侧安排节奏"
    bi_body = "按上文断语里「滞/克」的那一侧留出退路"
    for a in act.select(".ata-item, .qt-act"):
        cls = _cls(a)
        is_bi = "bi" in cls or "避凶" in txt(a.select_one(".ata-k, .qt-act-k"))
        main_el = a.select_one(".ata-main, .qt-act-main")
        main = inner(main_el) if main_el is not None else ""
        if not _plain(main).strip():
            continue
        if is_bi:
            bi_body = main
        else:
            qu_body = main

    ji_items = [
        {"title": "顺侧安排节奏",
         "body": qu_body,
         "note": "趋吉避凶 · 顺逆两侧 —— 吉辞 → 顺势而行 · 一事一占勿反复"},
        {"title": "找到你那个「枯瓠」",
         "body": "找到你那个「枯瓠」——你手里不新但能用的那个东西。别急着把手里的东西扔了，"
                 "用你已有的积累，去搭一座桥或者系一根绳，渡过当前的坎。",
         "note": "枯瓠不朽，利以济舟 —— 用旧不用新"},
        {"title": "用老办法，别搞新花样",
         "body": "别扔它，反而要把它磨一磨、擦一擦。用老办法，别搞新花样；找同频的人，别拉着不同路的人一起。",
         "note": "你需要的不是一艘新船，而是一个旧葫芦"},
        {"title": "接住小云，攒成雨",
         "body": "别等那一笔大的，会是好几笔小的、分散的、陆续到的。你要做的是「接住这些小云，把它们攒成雨」"
                 "——不要因为单笔小就嫌少，让它们流走。",
         "note": "喜来如云，众财君子 —— 稳中有进"},
        {"title": "找和你同频的人",
         "body": "你要找的是「稳重、务实、说到做到」的人，不是「能说会道、人脉广、机会多」的人；"
                 "别为了外面的关系把家里/核心圈子丢了。",
         "note": "世应比和（平）· 举家蒙欢"},
        {"title": "带着敬畏心，恐惧修省",
         "body": "把它当成一个提醒，去反省自己有没有什么地方做得不对。"
                 "你不用正面硬扛，你需要做的是「不把自己摆到正面」。带着敬畏心，别瞎搞、别侥幸。",
         "note": "君子以恐惧修省 · 恐致福也"},
        {"title": "等立春之后正式渡江",
         "body": "冬至过后、立春之前启动动意，立春之后正式行动。过了冬至，阴气开始转阳气，种子的根开始活动；"
                 "立春之后，震卦的木气旺起来，那时候才是你「枯瓠济舟」的真正时机——用你攒了一冬的旧东西，正式渡江。",
         "note": "时机宜「冬至过后、立春之前」启动动意"},
    ]
    bi_items = [
        {"title": "避凶 · 留出退路",
         "body": bi_body,
         "note": "趋吉：吉辞 → 顺势而行 · 避凶：凶辞凶象 → 止、缓、改期 · 一事一占勿反复"},
        {"title": "不碰杠杆，不借钱投资",
         "body": "因为用神衰，<b>绝对不要碰杠杆、不要借钱投资、不要合伙做你看不懂的生意</b>"
                 "——这些都是会让你「有溺忧」的做法。",
         "note": "用神旺衰为衰 —— 当前财务能量弱，不能担大财"},
        {"title": "不扔枯瓠、不造新船",
         "body": "完全从零开始（扔了枯瓠、造新船）的路，在这个卦象下是危险的，"
                 "因为你「无有溺忧」的前提是「有枯瓠可济」。",
         "note": "利守不利攻，用旧不用新"},
        {"title": "不投机取巧，不盲目踩雷",
         "body": "想要这份好，你得像「君子」那样做事——不是投机取巧，是正正当当来。"
                 "如果你盲目乐观、甚至主动去「踩雷」，那亨通就没了。",
         "note": "众财君子 · 恐致福"},
        {"title": "不把自己推向火里、推到寇前",
         "body": "你不用正面硬扛，你需要做的是「不把自己摆到正面」；只要你不主动把自己推向火里、推到寇前，"
                 "你就不会有直接的生命/职业生涯/关系上的危险。",
         "note": "火虽炽，在吾后；寇虽众，在吾右"},
        {"title": "别熬夜、少生气、注意出行",
         "body": "第一，别熬夜（肾水弱）；第二，少生气（肝胆被冲）；第三，走路/开车注意安全"
                 "（震为足、主动，冲则有意外可能）。",
         "note": "情绪宜「戒惧修省」，健康重点在「肾水、肝胆、足」三处"},
        {"title": "别丢家里与核心圈子",
         "body": "别为了外面的关系把家里/核心圈子丢了。",
         "note": "举家蒙欢 —— 身边小圈子会跟着沾光"},
    ]

    nodes = []
    nodes.append(_h3_node("9.1", "趋吉", "枯瓠不朽 · 利以济舟 —— 按上文断语里「顺」的那一侧安排节奏"))
    bji = soup_of(board_html(
        "qt-actions", "ji", "趋吉", "枯瓠不朽 · 利以济舟", ji_items,
        relay="利守不利攻 · 用旧不用新 · 待时而动"))
    if bji is not None:
        nodes.append(bji)
    nodes.append(_h3_node("9.2", "避凶", "止、缓、改期 —— 按上文断语里「滞/克」的那一侧留出退路"))
    bbi = soup_of(board_html(
        "qt-avoid", "bi", "避凶", "滞/克侧留出退路 · 止、缓、改期", bi_items))
    if bbi is not None:
        nodes.append(bbi)
    sm = _summary_node(soup)
    if sm is not None:
        nodes.append(sm)
    nodes.append(_h3_node("9.4", "今日可行的一小步"))
    st = _step_node()
    if st is not None:
        nodes.append(st)

    for n in nodes:
        act.insert_before(n)
    act.decompose()


_BOUND_LIMITATION = ("本报告只呈现该术在本次盘面能断的范围（倾向、关系、应期提示）；"
                     "不得由卦象推断具体价格、金额、点位、买卖指令或替代医疗/法律/投资等专业判断。")
_BOUND_SUB = "不给日期 · 不给金额 · 不给六亲细则 —— 不代医疗 / 法律判断"
_DISCLAIMER = ("以上内容属传统术数文化研习，仅供娱乐与文化参考，不构成医疗、法律、投资、"
               "婚姻等任何专业决策依据。重大事项请咨询相应专业人士、理性判断。")


def _polish_bound(soup):
    h = None
    for cand in soup.find_all("h2"):
        if txt(cand) in ("边界（不得往哪推断）", "边界", "风险边界"):
            h = cand
            break
    if h is None:
        return
    t_el = h.select_one(".h2-t")
    if t_el is not None:
        t_el.string = "风险边界"
    else:
        h.string = "风险边界"

    target = None
    orig_v = ""
    cap_title = ""
    cap_sub = ""
    for s in _sibs_until(h):
        cls = _cls(s)
        if s.name == "p" and "ev" in cls:
            target = s
            orig_v = inner(s)
            break
        if s.name == "div" and "qt-bound" in cls:
            target = s
            pv = s.select_one(".qt-bound-v")
            orig_v = inner(pv) if pv is not None else ""
            cb = s.select_one(".qt-cap b")
            cs = s.select_one(".qt-cap span")
            cap_title = txt(cb) if cb is not None else ""
            cap_sub = txt(cs) if cs is not None else ""
            break
    if target is None:
        target = soup.select_one("p.ev, div.qt-bound")
    if target is None:
        return
    if not orig_v:
        orig_v = _BOUND_LIMITATION
    if not cap_title:
        cap_title = "风险边界 · 不得越界"
    if not cap_sub:
        cap_sub = _BOUND_SUB

    disclaimer = ""
    footer = soup.select_one(".end-note footer")
    if footer is not None:
        ft = txt(footer)
        i = ft.find("以上内容属")
        disclaimer = ft[i:] if i >= 0 else ft
    if not disclaimer:
        disclaimer = _DISCLAIMER

    entries = [
        {"label": "本盘边界", "text": orig_v, "key": "landing"},
        {"label": cap_title, "text": cap_sub, "key": "default"},
    ]
    for n in frag(risk_html(entries, root_cls="qt-bound",
                            disclaimer=disclaimer, head="逐句落到本盘")):
        target.insert_before(n)
    target.decompose()

    toc = soup.select_one("nav.art-toc")
    if toc is not None:
        for t in toc.select(".art-toc-t"):
            if txt(t) in ("边界（不得往哪推断）", "边界"):
                t.string = "风险边界"


def _unwrap_tb(soup):
    for tb in list(soup.select("div.tb")):
        for ch in list(tb.contents):
            if getattr(ch, "name", None) is None and not str(ch).strip():
                ch.extract()
                continue
            tb.insert_before(ch.extract())
        tb.decompose()


def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    if soup is None:
        return
    _polish_gloss(soup)
    _polish_scope(soup)
    fig = _polish_pan(soup)
    _polish_board(soup)
    _polish_lookup(soup)
    _polish_legend(soup, fig)
    _polish_impact(soup)
    _polish_verses(soup)
    _polish_diverge(soup)
    _polish_dims(soup)
    _polish_rating(soup)
    _polish_certs(soup)
    _polish_notime(soup)
    _polish_actions(soup)
    _polish_bound(soup)
    _unwrap_tb(soup)


# ===== v3 典藏重设计（2026-12-20）：易林卦象盘 + 墨印题头 =====
_QT_V3_SEAL = {
    "qt-legend": "读", "qt-board": "档", "qt-lookup": "查", "qt-impact": "表",
    "qt-dims": "维", "qt-rating": "评", "qt-rates": "评", "qt-whys": "辨",
    "qt-gap": "距", "qt-ops": "行", "qt-certs": "鉴", "qt-notime": "期",
    "qt-actions": "趋", "qt-avoid": "避", "qt-bound": "界", "qt-gloss": "词",
    "qt-scope": "界", "qt-diverge": "歧", "qt-ruling": "断", "qt-chant": "辞",
    "qt-chain": "链", "qt-images": "象", "qt-sum": "总",
}
_QT_V3_QIN = (("妻财", "ochre"), ("财", "ochre"), ("官鬼", "cin"), ("鬼", "cin"),
              ("子孙", "jade"), ("父母", "blue"), ("兄弟", "ink"))


def _qt_v3_caps(soup):
    for el in list(soup.select(".qt-cap")):
        if el.find_parent("figure") is not None:
            continue
        cls = el.get("class") or []
        if "xv-cap" in cls:
            continue
        par = el.parent
        seal = ""
        if par is not None:
            for c in (par.get("class") or []):
                if c in _QT_V3_SEAL:
                    seal = _QT_V3_SEAL[c]
                    break
        if not seal:
            b = el.find("b")
            seal = (txt(b)[:1] if b is not None else "") or "易"
        el["class"] = cls + ["xv-cap"]
        b = el.find("b")
        if b is not None and el.select_one(":scope > .xv-seal") is None:
            b.insert(0, soup_of(xv_seal(seal)))


def _qt_v3_pan(soup):
    """1.1 卦象盘 → 易林卦象盘：左大卦画立牌 + 右六爻账册。"""
    fig = soup.select_one("figure.pan-card.qt-pan")
    if fig is None or fig.get("data-qtv3") == "1":
        return
    rows = fig.select(".yao-row")
    if not rows:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title = txt(cap_el.find("b")) if cap_el is not None and cap_el.find("b") is not None else "卦象盘图"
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
        for key, val in _QT_V3_QIN:
            if lq.startswith(key):
                tone = val
                break
        row_cls = []
        if "shiy" in (r.get("class") or []):
            row_cls.append("q-shiy")
        if "ying" in (r.get("class") or []):
            row_cls.append("q-ying")
        bar_html = ('<span class="qtv-bar"><b></b></span>' if solid
                    else '<span class="qtv-bar qtv-bar--broken"><b></b><b></b></span>')
        mark_pin = next((x for x in mks if x in ("世", "应")), "")
        hex_lines.append(
            f'<div class="qtv-hline{" qtv-hsolid" if solid else " qtv-hbroken"}{" q-shiy" if "q-shiy" in row_cls else ""}">'
            f'<span class="qtv-hpos">{esc(pos)}</span>'
            + ('<span class="qtv-hbar"><b></b></span>' if solid
               else '<span class="qtv-hbar qtv-hbar--broken"><b></b><b></b></span>')
            + (f'<em class="qtv-hpin{" ying" if mark_pin == "应" else ""}">{esc(mark_pin)}</em>' if mark_pin else "")
            + '</div>')
        mk_html = "".join(
            f'<em class="qtv-mk{(" cin" if x in ("破", "冲", "空") else (" ying" if x == "应" else (" shi" if x == "世" else "")))}">{esc(x)}</em>'
            for x in mks)
        led_rows.append(
            f'<div class="qtv-row{" q-shiy" if "q-shiy" in row_cls else ""}">'
            f'<span class="qtv-pos">{esc(pos)}</span>'
            + bar_html +
            f'<span class="qtv-lq qtv-lq--{tone}">{esc(lq)}</span>'
            f'<span class="qtv-shen">{esc(shen)}</span>'
            f'<span class="qtv-mks">{mk_html}</span></div>')

    new = soup_of(
        '<figure class="pan-card pn-yao6 qt-pan qtv-pan" data-qtv3="1">'
        f'<figcaption class="pan-cap qt-cap xv-cap"><b>{xv_seal("卦", "fox")}{esc(title)}</b><span>{esc(sub)}</span></figcaption>'
        '<div class="qtv-body"><div class="qtv-board">'
        f'<div class="qtv-bname"><span>本卦</span><b>{esc(gname)}</b></div>'
        f'<div class="qtv-hex">{"".join(hex_lines)}</div>'
        '<div class="qtv-bnote">自上而下：上爻 → 初爻 · 世应标于卦画右侧</div>'
        '</div><div class="qtv-ledger">'
        '<div class="qtv-head"><span>爻位</span><span>卦画</span><span>六亲 · 干支</span>'
        '<span>六神</span><span>标记</span></div>'
        f'{"".join(led_rows)}</div></div></figure>')
    if new is not None:
        fig.replace_with(new)


def _qt_v3(soup):
    _qt_v3_pan(soup)
    _qt_v3_caps(soup)


_qt_v3_prev_polish = polish


def polish(soup):
    if soup is not None:
        _qt_v3_prev_polish(soup)
        _qt_v3(soup)
    return soup


CSS_QT_V3 = r"""
/* ===== 20 其他 v3 典藏重设计：易林卦象盘 + 墨印题头 ===== */
body figure.pan-card.qtv-pan{margin:3mm 0 4.8mm!important;padding:0!important;background:#fff!important;
  border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
  border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body .qtv-body{display:grid!important;grid-template-columns:62mm minmax(0,1fr)!important;gap:0!important;
  align-items:stretch!important}
body .qtv-board{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;
  gap:3mm!important;min-width:0!important;padding:4.4mm 3.6mm!important;background:#FCFBF8!important;
  border-right:.5pt solid var(--line2)!important}
body .qtv-bname{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.8mm!important;text-align:center!important}
body .qtv-bname span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
  letter-spacing:.24em!important;text-indent:.24em!important;color:var(--muted)!important;line-height:1.4!important}
body .qtv-bname b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:800!important;
  letter-spacing:.06em!important;color:var(--ink)!important;line-height:1.35!important}
body .qtv-hex{display:flex!important;flex-direction:column!important;gap:2.4mm!important;width:100%!important}
body .qtv-hline{display:flex!important;align-items:center!important;gap:2mm!important;min-height:4mm!important}
body .qtv-hpos{flex:0 0 8mm!important;font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--muted)!important;text-align:right!important}
body .qtv-hbar{flex:1 1 auto!important;display:flex!important;gap:4.4mm!important;height:2.8mm!important}
body .qtv-hbar b{display:block!important;flex:1 1 0!important;height:100%!important;background:var(--ink)!important}
body .qtv-hline.q-shiy .qtv-hbar b{background:var(--fox-deep)!important}
body .qtv-hpin{flex:0 0 5mm!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:5mm!important;height:5mm!important;font-style:normal!important;font-family:var(--serif)!important;
  font-size:6.8pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;background:var(--fox-deep)!important}
body .qtv-hpin.ying{background:var(--jade-deep)!important}
body .qtv-bnote{font-family:var(--sans)!important;font-size:5.7pt!important;font-weight:700!important;
  letter-spacing:.03em!important;color:var(--muted)!important;line-height:1.55!important;text-align:center!important}
body .qtv-ledger{display:flex!important;flex-direction:column!important;min-width:0!important;background:#fff!important}
body .qtv-head,body .qtv-row{display:grid!important;grid-template-columns:13mm 20mm minmax(0,1fr) 22mm 26mm!important;
  align-items:center!important;gap:0 2.4mm!important;min-width:0!important;padding:0 4mm!important}
body .qtv-head{padding-top:2.4mm!important;padding-bottom:1.8mm!important;background:#FCFBF8!important;
  border-bottom:.5pt solid var(--line2)!important}
body .qtv-head span{font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:800!important;
  letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body .qtv-row{flex:1 1 0!important;border-bottom:.5pt solid var(--line)!important;padding-top:2mm!important;padding-bottom:2mm!important}
body .qtv-row:last-child{border-bottom:0!important}
body .qtv-row.q-shiy{background:#FFFCF7!important;box-shadow:inset 2pt 0 0 var(--fox-deep)!important}
body .qtv-pos{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;color:var(--muted)!important}
body .qtv-row.q-shiy .qtv-pos{color:var(--fox-deep)!important}
body .qtv-bar{display:flex!important;gap:3.4mm!important;height:2.4mm!important;width:16mm!important}
body .qtv-bar b{display:block!important;flex:1 1 0!important;height:100%!important;background:var(--ink)!important}
body .qtv-lq{font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;
  letter-spacing:.04em!important;line-height:1.5!important;color:var(--ink)!important}
body .qtv-lq--ochre{color:var(--ochre)!important}
body .qtv-lq--cin{color:var(--cinnabar)!important}
body .qtv-lq--jade{color:var(--jade-deep)!important}
body .qtv-lq--blue{color:var(--blue)!important}
body .qtv-shen{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;color:var(--ink2)!important}
body .qtv-mks{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;justify-content:flex-end!important}
body .qtv-mk{font-style:normal!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
  min-width:4.8mm!important;height:4.8mm!important;padding:0 1mm!important;font-family:var(--serif)!important;
  font-size:6.8pt!important;font-weight:800!important;line-height:1!important;color:#fff!important;background:var(--ink)!important}
body .qtv-mk.shi{background:var(--fox-deep)!important}
body .qtv-mk.ying{background:var(--jade-deep)!important}
body .qtv-mk.cin{background:var(--cinnabar)!important}
body figure.pan-card.qtv-pan .pan-foot{display:none!important}
@media (max-width:760px){
  body .qtv-body{grid-template-columns:1fr!important}
  body .qtv-board{border-right:0!important;border-bottom:.5pt solid var(--line2)!important}
  body .qtv-hex{max-width:70mm!important}
  body .qtv-head{display:none!important}
  body .qtv-row{grid-template-columns:12mm 18mm minmax(0,1fr) 20mm!important;row-gap:1mm!important;padding:2.4mm 4mm!important}
  body .qtv-mks{grid-column:4!important}
  body .xv-foot{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V3_BASE_CSS + "\n" + CSS_QT_V3


# ===== v4 典藏册页（2026-12-22）：林辞签 / 取象链谱 / 四步检索谱 / 两派并议 =====

def _qt_v4(soup):
    if soup is None:
        return soup
    xv4_activate(soup, "qita")
    xv4_mark(soup, [
        ".qt-gloss", ".qt-scope", ".qt-legend", ".qt-board", ".qt-lookup",
        ".qt-impact", ".qt-chant", ".qt-images", ".qt-chain", ".qt-diverge",
        ".qt-rates", ".qt-whys", ".qt-gap", ".qt-ops", ".qt-certs", ".qt-notime",
    ], "xv4-panel")
    xv4_caps(soup, ".qt-cap")
    xv4_points(soup)
    return soup


_qt_v4_prev_polish = polish


def polish(soup):
    if soup is not None:
        _qt_v4_prev_polish(soup)
        _qt_v4(soup)
    return soup


CSS_QT_V4 = r"""
/* ===== 20 其他 v4 典藏册页：林辞签 / 取象链谱 / 四步检索谱 / 两派并议 ===== */
body[data-xv4="1"] .qt-gloss,body[data-xv4="1"] .qt-scope,body[data-xv4="1"] .qt-legend,
body[data-xv4="1"] .qt-board,body[data-xv4="1"] .qt-lookup,body[data-xv4="1"] .qt-impact,
body[data-xv4="1"] .qt-chant,body[data-xv4="1"] .qt-images,body[data-xv4="1"] .qt-chain,
body[data-xv4="1"] .qt-diverge,body[data-xv4="1"] .qt-rates,body[data-xv4="1"] .qt-whys,
body[data-xv4="1"] .qt-gap,body[data-xv4="1"] .qt-ops,body[data-xv4="1"] .qt-certs,
body[data-xv4="1"] .qt-notime{background:#fff!important}

/* —— 1.1 图例 / 术语小抄 —— */
body[data-xv4="1"] .qt-legend .qt-lg,body[data-xv4="1"] .qt-gloss .qt-gl-row{
  grid-template-columns:26mm minmax(0,1fr) 26mm!important;gap:0 4mm!important;
  padding:2.8mm 4mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .qt-legend .qt-lg:last-child,body[data-xv4="1"] .qt-gloss .qt-gl-row:last-child{
  border-bottom:0!important;background:#FCFBF8!important}
body[data-xv4="1"] .qt-lg-k,body[data-xv4="1"] .qt-gl-k{font-family:var(--serif)!important;
  font-size:10pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .qt-lg-v,body[data-xv4="1"] .qt-gl-v{font-family:var(--serif)!important;
  font-size:8.4pt!important;font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important;
  text-wrap:pretty!important}
body[data-xv4="1"] .qt-gl-m{font-family:var(--sans)!important;font-size:6.6pt!important;
  font-weight:700!important;color:var(--muted)!important;text-align:right!important}

/* —— 1.2 盘面字段 → 卦体档案（题首提要 + 2 列牌位） —— */
body[data-xv4="1"] .qt-board .qt-lead{display:flex!important;align-items:baseline!important;
  flex-wrap:wrap!important;gap:1.4mm 3mm!important;margin:0!important;padding:3mm 4mm!important;
  background:#FFFCF7!important;border-bottom:.5pt solid var(--line2)!important}
body[data-xv4="1"] .qt-board .qt-lead i{font-style:normal!important;font-family:var(--sans)!important;
  font-size:6pt!important;font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .qt-board .qt-lead b{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.5!important}
body[data-xv4="1"] .qt-board .qt-lead b em{font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.2pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;
  margin-left:1.8mm!important}
body[data-xv4="1"] .qt-board .qt-lead span{font-family:var(--serif)!important;font-size:8.2pt!important;
  font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important;flex:1 1 100%!important}
body[data-xv4="1"] .qt-board .qt-tiles{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .qt-board .qt-tile{display:flex!important;flex-direction:column!important;
  gap:1mm!important;min-width:0!important;padding:2.8mm 3.8mm 3mm!important;background:#fff!important;
  border:0!important;box-shadow:none!important;border-top:1.8pt solid var(--line2)!important}
body[data-xv4="1"] .qt-board .qt-tile.is-body{border-top-color:var(--jade-deep)!important}
body[data-xv4="1"] .qt-board .qt-tile.is-sky{border-top-color:var(--fox-deep)!important}
body[data-xv4="1"] .qt-board .qt-tile.is-judge{border-top-color:var(--ochre)!important}
body[data-xv4="1"] .qt-board .qt-tile i{font-style:normal!important;font-family:var(--sans)!important;
  font-size:5.9pt!important;font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important}
body[data-xv4="1"] .qt-board .qt-tile b{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;letter-spacing:.03em!important;color:var(--ink)!important;line-height:1.45!important}
body[data-xv4="1"] .qt-board .qt-tile p{margin:0!important;font-family:var(--serif)!important;
  font-size:7.9pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}

/* —— 1.3 易林检索说明 → 四步检索谱 —— */
body[data-xv4="1"] .qt-lookup .qt-lk-flow{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important;margin:0!important;padding:0!important}
body[data-xv4="1"] .qt-lookup .qt-lk-col{display:flex!important;flex-direction:column!important;
  gap:1.4mm!important;min-width:0!important;padding:3.2mm 3.6mm!important;background:#fff!important;
  border:0!important}
body[data-xv4="1"] .qt-lookup .qt-lk-k{display:inline-flex!important;align-items:center!important;
  justify-content:center!important;align-self:flex-start!important;min-width:6.4mm!important;height:6.4mm!important;
  padding:0 1.4mm!important;border-radius:0!important;font-family:var(--serif)!important;
  font-size:9.6pt!important;font-weight:800!important;line-height:1!important;color:#fff!important}
body[data-xv4="1"] .qt-lookup .qt-lk-col b{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;line-height:1.5!important;color:var(--ink)!important;text-wrap:balance!important}
body[data-xv4="1"] .qt-lookup .qt-lk-col b.qt-lk-quote{font-family:var(--serif)!important;font-size:8.8pt!important;
  font-weight:700!important;line-height:1.78!important;letter-spacing:.02em!important;color:var(--ink)!important}
body[data-xv4="1"] .qt-lookup .qt-lk-duan b{font-size:12pt!important;color:var(--jade-deep)!important}
body[data-xv4="1"] .qt-lookup .qt-lk-col p{margin:0!important;font-family:var(--serif)!important;
  font-size:7.5pt!important;line-height:1.7!important;color:var(--muted)!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-lookup > .source-p{padding:2.8mm 4mm 0!important;font-family:var(--serif)!important;
  font-size:8.4pt!important;line-height:1.84!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-lookup > .source-p:last-child{padding-bottom:3.2mm!important}
body[data-xv4="1"] .qt-lookup > .verdict-card{margin:2.6mm 4mm 3.2mm!important;padding:0!important;
  border:0!important;border-top:1pt solid var(--line)!important;border-bottom:.5pt solid var(--line2)!important;
  background:transparent!important}
body[data-xv4="1"] .qt-lookup > .verdict-card .vc-head{padding:2.4mm 0 1.8mm!important;
  border:0!important;border-bottom:.5pt solid var(--line)!important;background:transparent!important}
body[data-xv4="1"] .qt-lookup > .verdict-card .vc-body{padding:0!important;background:transparent!important}

/* —— 2.x 易林辞 → 林辞签（大序 + 吉凶左条 + 经句白话） —— */
body[data-xv4="1"] .qt-chant-row{grid-template-columns:13mm minmax(0,1fr)!important;
  gap:0 3.8mm!important;align-items:start!important;padding:3.4mm 4mm!important;
  background:#fff!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
  box-shadow:none!important}
body[data-xv4="1"] .qt-chant-row:nth-of-type(even){background:#FCFBF8!important}
body[data-xv4="1"] .qt-chant-row:last-child{border-bottom:0!important}
body[data-xv4="1"] .qt-chant-row.ji{box-shadow:inset 1.8pt 0 0 var(--jade-deep)!important}
body[data-xv4="1"] .qt-chant-row.xiong{box-shadow:inset 1.8pt 0 0 var(--cinnabar)!important}
body[data-xv4="1"] .qt-chant-row.fox{box-shadow:inset 1.8pt 0 0 var(--fox-deep)!important}
body[data-xv4="1"] .qt-chant-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  width:auto!important;height:auto!important;margin:0!important;padding:0!important;border:0!important;
  background:transparent!important;font-family:var(--serif)!important;font-size:13pt!important;
  font-weight:800!important;letter-spacing:-.01em!important;line-height:1.35!important;color:var(--muted)!important}
body[data-xv4="1"] .qt-chant-row.ji .qt-chant-no{color:var(--jade-deep)!important;
  background:transparent!important;border:0!important}
body[data-xv4="1"] .qt-chant-row.xiong .qt-chant-no{color:var(--cinnabar)!important;
  background:transparent!important;border:0!important}
body[data-xv4="1"] .qt-chant-row.fox .qt-chant-no{color:var(--fox-deep)!important;
  background:transparent!important;border:0!important}
body[data-xv4="1"] .qt-chant-k{font-family:var(--serif)!important;font-size:10.6pt!important;
  font-weight:800!important;letter-spacing:.03em!important;line-height:1.55!important;
  color:var(--ink)!important;margin:0 0 1mm!important}
body[data-xv4="1"] .qt-chant-v{font-family:var(--serif)!important;font-size:8.6pt!important;
  font-weight:600!important;line-height:1.88!important;color:var(--ink2)!important;
  text-align:justify!important;text-wrap:pretty!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .qt-chant-v b{font-weight:700!important;color:var(--ink)!important}

/* —— 2.4 取象链 → 三阶取象链谱（横向节点 + 箭头） —— */
body[data-xv4="1"] .qt-chain{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .qt-chain > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .qt-chain-row{position:relative!important;display:flex!important;
  flex-direction:column!important;gap:1.4mm!important;min-width:0!important;padding:3.4mm 3.8mm!important;
  background:#fff!important;border:0!important;box-shadow:none!important}
body[data-xv4="1"] .qt-chain-row:not(:last-child)::after{content:"→"!important;position:absolute!important;
  right:-1.6mm!important;top:50%!important;transform:translateY(-50%)!important;z-index:2!important;
  font-family:var(--serif)!important;font-size:10pt!important;color:var(--fox-deep)!important;
  background:#fff!important;line-height:1!important;padding:1mm 0!important}
body[data-xv4="1"] .qt-chain-no{font-family:var(--serif)!important;font-size:16pt!important;
  font-weight:800!important;letter-spacing:-.02em!important;color:var(--fox-deep)!important;line-height:1.1!important}
body[data-xv4="1"] .qt-chain-b{min-width:0!important}
body[data-xv4="1"] .qt-chain-k{font-family:var(--serif)!important;font-size:9.8pt!important;
  font-weight:800!important;line-height:1.55!important;color:var(--ink)!important}
body[data-xv4="1"] .qt-chain-v{margin:.8mm 0 0!important;font-family:var(--serif)!important;
  font-size:8.4pt!important;font-weight:600!important;line-height:1.82!important;
  color:var(--ink2)!important;text-wrap:pretty!important}

/* —— 2.7 说卦观象 —— */
body[data-xv4="1"] .qt-images .qt-img-row{padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body[data-xv4="1"] .qt-images .qt-img-row:last-child{border-bottom:0!important}
body[data-xv4="1"] .qt-img-k{font-family:var(--serif)!important;font-size:9.6pt!important;
  font-weight:800!important;letter-spacing:.04em!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .qt-img-v{font-family:var(--serif)!important;font-size:8.4pt!important;
  line-height:1.86!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-img-v b{color:var(--ink)!important}

/* —— 3.x 两派并议（qt-diverge）：甲乙议席 —— */
body[data-xv4="1"] .qt-diverge .qt-dv-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .qt-diverge .qt-sec{display:flex!important;flex-direction:column!important;
  gap:1.4mm!important;min-width:0!important;padding:3.4mm 4mm!important;background:#fff!important;
  border:0!important;box-shadow:none!important}
body[data-xv4="1"] .qt-diverge .qt-sec:nth-of-type(1){border-top:2pt solid var(--jade-deep)!important}
body[data-xv4="1"] .qt-diverge .qt-sec:nth-of-type(2){border-top:2pt solid var(--fox-deep)!important}
body[data-xv4="1"] .qt-diverge .qt-sec header{display:flex!important;align-items:baseline!important;
  flex-wrap:wrap!important;gap:1mm 2.4mm!important;padding:0 0 1.6mm!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .qt-diverge .qt-sec-tag{display:inline-flex!important;align-items:center!important;
  justify-content:center!important;width:4.8mm!important;height:4.8mm!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:800!important;
  color:#fff!important;background:var(--ink)!important;line-height:1!important}
body[data-xv4="1"] .qt-diverge .qt-sec header b{font-family:var(--serif)!important;font-size:11pt!important;
  font-weight:800!important;letter-spacing:.03em!important;color:var(--ink)!important}
body[data-xv4="1"] .qt-diverge .qt-sec header span{font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:700!important;color:var(--muted)!important}
body[data-xv4="1"] .qt-diverge .qt-sec-judge{padding:2.2mm 0 1.6mm!important;font-family:var(--serif)!important;
  font-size:11pt!important;font-weight:800!important;line-height:1.62!important;
  color:var(--fox-deep)!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-diverge .qt-sec-why,body[data-xv4="1"] .qt-diverge .qt-sec-rel{
  font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
  line-height:1.82!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-diverge .qt-sec-why{padding:1.4mm 0!important;border-top:.5pt dotted var(--line2)!important}
body[data-xv4="1"] .qt-diverge .qt-sec-rel{margin:auto 0 0!important;padding-top:1.6mm!important;
  border-top:.5pt solid var(--line)!important;color:var(--ink)!important}

/* —— 4.x 六维五件套 → 判词账卡 —— */
body[data-xv4="1"] .verdict-card.qt-dim{margin:4mm 0 6mm!important;padding:0!important;background:#fff!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
  border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body[data-xv4="1"] .qt-dim > .qt-cap,body[data-xv4="1"] .qt-dim > .xv4-cap{padding:2.6mm 4mm 2.2mm!important;
  margin:0!important;border:0!important;border-bottom:.5pt solid var(--ink)!important;background:#fff!important}
body[data-xv4="1"] .qt-dim .vc-head{display:flex!important;flex-direction:column!important;gap:1mm!important;
  padding:3mm 4mm 2.6mm!important;background:#FFFCF7!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .qt-dim .vc-head > span{font-family:var(--sans)!important;font-size:6pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--fox-deep)!important}
body[data-xv4="1"] .qt-dim .vc-conclusion{font-family:var(--serif)!important;font-size:10.8pt!important;
  font-weight:800!important;line-height:1.78!important;color:var(--ink)!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-dim .vc-body{padding:0!important;background:#fff!important}

/* —— 5.1 吉凶评级 → 四层校分格 —— */
body[data-xv4="1"] .qt-rates{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .qt-rates > .xv4-cap{grid-column:1/-1!important;background:#fff!important}
body[data-xv4="1"] .qt-rates .qt-rate{padding:3.4mm 4mm 3.2mm!important;background:#fff!important}
body[data-xv4="1"] .qt-rates .qt-rate.total{background:#FFFCF7!important}
body[data-xv4="1"] .qt-rates .qt-rate header b{font-size:10.8pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-rates .qt-rate-score > b{font-size:18pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-rates .qt-rate-score > em{font-size:9.8pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-rates .qt-rate-track{height:1.8mm!important;background:var(--paper-deep)!important}
body[data-xv4="1"] .qt-rates .qt-rate p{font-size:8.2pt!important;line-height:1.8!important;text-wrap:pretty!important}

/* —— 5.2 为什么 / 5.3 差距 / 5.4 操作意义 —— */
body[data-xv4="1"] .qt-whys .qt-why{padding:2.8mm 4mm!important;background:#fff!important;
  border-bottom:.5pt solid var(--line)!important}
body[data-xv4="1"] .qt-whys .qt-why:hover{background:#fff!important}
body[data-xv4="1"] .qt-why > b:first-child{font-family:var(--serif)!important;font-size:8.4pt!important;
  font-weight:800!important;color:var(--fox-deep)!important;line-height:1.7!important}
body[data-xv4="1"] .qt-why > b.qt-why-k{font-size:10pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-why span{font-family:var(--serif)!important;font-size:8.4pt!important;
  line-height:1.82!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-gap .source-p{padding:3.2mm 4mm!important;font-family:var(--serif)!important;
  font-size:8.6pt!important;line-height:1.88!important;background:#fff!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-ops .qt-ops-lead{padding:3mm 4mm!important;background:#FFFCF7!important;
  font-family:var(--serif)!important;font-size:8.6pt!important;line-height:1.86!important}
body[data-xv4="1"] .qt-ops-row{padding:3mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .qt-ops-no{width:8.8mm!important;height:8.8mm!important;font-family:var(--serif)!important;
  font-size:9.4pt!important;font-weight:800!important;background:var(--fox-deep)!important;color:#fff!important}
body[data-xv4="1"] .qt-ops-k{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-ops-v{font-family:var(--serif)!important;font-size:8.4pt!important;line-height:1.8!important}

/* —— 确定性标注 / 应期 / 口径 —— */
body[data-xv4="1"] .qt-certs .qt-cert{padding:3.2mm 4mm!important;background:#fff!important}
body[data-xv4="1"] .qt-cert-h b{font-size:10.2pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-cert-h em{font-family:var(--num)!important;font-size:11.6pt!important}
body[data-xv4="1"] .qt-cert-track{height:1.8mm!important;background:var(--paper-deep)!important}
body[data-xv4="1"] .qt-cert-val{font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.76!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-cert-why{font-family:var(--serif)!important;font-size:7.4pt!important;line-height:1.66!important}
body[data-xv4="1"] .qt-notime-v{padding:3.2mm 4mm!important;background:#FFFCF7!important;
  border-left:1.8pt solid var(--ochre)!important;font-family:var(--serif)!important;
  font-size:8.6pt!important;line-height:1.86!important;color:var(--ink2)!important;text-wrap:pretty!important}
body[data-xv4="1"] .qt-nt-row{padding:2.8mm 3.8mm!important;background:#fff!important}
body[data-xv4="1"] .qt-nt-row b{font-size:9.8pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-nt-row em{font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.72!important}
body[data-xv4="1"] .qt-scope .source-p{padding:3.2mm 4mm!important;font-family:var(--serif)!important;
  font-size:8.6pt!important;line-height:1.88!important;background:#fff!important;text-wrap:pretty!important}

/* —— 盘面影响总表 → 双列编目卡 —— */
body[data-xv4="1"] .qt-iw-grid{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;
  gap:1px!important;background:var(--line)!important}
body[data-xv4="1"] .qt-iw-grid > .qt-iw-card{flex:1 1 calc(50% - 1px)!important;min-width:0!important;
  padding:3mm 4mm 3.2mm!important;background:#fff!important}
body[data-xv4="1"] .qt-iw-card h5{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:800!important}
body[data-xv4="1"] .qt-iw-val{font-family:var(--serif)!important;font-size:8.5pt!important;line-height:1.7!important}
body[data-xv4="1"] .qt-iw-desc{font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.72!important}

@media (max-width:860px){
  body[data-xv4="1"] .qt-board .qt-tiles{grid-template-columns:1fr!important}
  body[data-xv4="1"] .qt-lookup .qt-lk-flow{grid-template-columns:repeat(2,minmax(0,1fr))!important}
  body[data-xv4="1"] .qt-chain{grid-template-columns:1fr!important}
  body[data-xv4="1"] .qt-chain-row:not(:last-child)::after{content:"↓"!important;right:auto!important;
    left:50%!important;top:auto!important;bottom:-2.2mm!important;transform:translateX(-50%)!important;padding:0 1mm!important}
  body[data-xv4="1"] .qt-diverge .qt-dv-grid{grid-template-columns:1fr!important}
  body[data-xv4="1"] .qt-rates{grid-template-columns:1fr!important}
  body[data-xv4="1"] .qt-legend .qt-lg,body[data-xv4="1"] .qt-gloss .qt-gl-row{grid-template-columns:1fr!important;gap:.8mm!important}
  body[data-xv4="1"] .qt-gl-m{text-align:left!important}
  body[data-xv4="1"] .qt-iw-grid>.qt-iw-card{flex:1 1 100%!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .qt-lookup .qt-lk-flow{grid-template-columns:1fr!important}
  body[data-xv4="1"] .qt-chant-row{grid-template-columns:10mm minmax(0,1fr)!important;gap:0 2.8mm!important}
  body[data-xv4="1"] .qt-dim .source-p.point.xv4-pt{grid-template-columns:1fr!important}
}
"""
CSS_V2 = CSS_V2 + "\n" + V4_BASE_CSS + "\n" + CSS_QT_V4
