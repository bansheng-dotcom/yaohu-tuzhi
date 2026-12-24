# -*- coding: utf-8 -*-
"""多术互参（duoshu）专属图鉴：把合并底稿的通用块整理成互参专属组件。

组件（前缀 xh-，互参）：
  - xh-arts       各术断语总览卡阵（由 1.1 表格/档案条目重排）
  - xh-cross      多术互参表（带 art-cross 通用根类，同侧/互补 + 吉凶方向）
  - xh-fuse       融合小结台账
  - art-board--ji / art-board--bi  趋吉/避凶行动盘（复用 Art 通用版式，并补上金标最低结构门所需类）
  - bh-summary    白话总结判词图版
  - xh-risk-card  风险边界判断卡（article.verdict-card）
样式只用设计系统令牌（--ink/--fox/--jade-deep/--cinnabar/--line/--sand），不引入新色系。
"""
import re

from bs4 import BeautifulSoup

from ._common import esc, txt


CSS_V2 = r"""
/* ===== 多术互参（duoshu）：互参总览 / 互参表 / 融合台账 / 趋避补门 ===== */
body[data-shufa="duoshu"] .xh-cap{display:flex;align-items:baseline;gap:2.6mm;margin:3.4mm 0 2mm;padding-bottom:1.6mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-cap b{font-family:var(--serif);font-size:11pt;font-weight:700;letter-spacing:.06em;color:var(--ink)}
body[data-shufa="duoshu"] .xh-cap span{font-size:7.4pt;color:var(--muted)}
body[data-shufa="duoshu"] .xh-arts{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:3.6mm;margin:3mm 0 5.6mm}
body[data-shufa="duoshu"] .xh-art{position:relative;display:flex;flex-direction:column;min-width:0;padding:3mm 3.6mm 3.2mm;background:#fff;border:.5pt solid var(--line);border-top:1.6pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-art.xh-tone-ji{border-top-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-art.xh-tone-xiong{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-art.xh-tone-zhong{border-top-color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-art>header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-art>header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-art>header em{font-style:normal;font-size:7.2pt;color:var(--muted);letter-spacing:.04em}
body[data-shufa="duoshu"] .xh-art-concl{margin:2mm 0 2.2mm;font-size:9pt;line-height:1.8;color:var(--ink2)}
body[data-shufa="duoshu"] .xh-art-meta{display:flex;flex-wrap:wrap;gap:1.4mm 2mm;margin-top:auto}
body[data-shufa="duoshu"] .xh-chip{display:inline-flex;align-items:baseline;gap:.8mm;padding:.2mm 1.8mm;border:.5pt solid var(--line2);border-radius:.6mm;font-size:7.2pt;line-height:1.7;color:var(--muted)}
body[data-shufa="duoshu"] .xh-chip b{font-family:var(--serif);font-size:8.4pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-chip.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-chip.ji b{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-chip.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-chip.xiong b{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-chip.zhong{border-color:var(--fox-deep);color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-chip.zhong b{color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-cross{margin:3mm 0 5.6mm;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-row{display:grid;grid-template-columns:20mm 24mm 18mm 16mm minmax(0,1fr);gap:0 2.6mm;align-items:baseline;padding:2.4mm 3mm;border-bottom:.5pt dotted var(--line2);font-size:8.4pt;line-height:1.7}
body[data-shufa="duoshu"] .xh-row:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-row.xh-head{background:#F6F3EC;font-family:var(--sans);font-size:6.6pt;font-weight:700;letter-spacing:.08em;color:var(--muted)}
body[data-shufa="duoshu"] .xh-row b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-row .xh-sign{font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-row .xh-sign.ji{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-row .xh-sign.xiong{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-fuse .art-li-v b{color:var(--ink)}
body[data-shufa="duoshu"] .xh-summary{margin:3mm 0 5.4mm;padding:3mm 4.4mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#FCFBF8}
body[data-shufa="duoshu"] .xh-summary .bh-kicker{display:inline-flex;align-items:center;gap:1.6mm;font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.18em;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-summary .bh-title{display:block;margin:1.2mm 0 1.8mm;font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-summary .bh-lead{margin:0;font-size:9pt;line-height:1.9;color:var(--ink2)}
body[data-shufa="duoshu"] .xh-risk-card{margin:2.6mm 0 4mm;padding:3mm 4mm;border-left:2pt solid var(--cinnabar);background:#FDF8F5}
body[data-shufa="duoshu"] .xh-risk-card .art-vc-k{display:block;font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--cinnabar);margin-bottom:1.2mm}
body[data-shufa="duoshu"] .xh-risk-card .vc-conclusion{margin:0;font-size:8.8pt;line-height:1.85;color:var(--ink2)}
body[data-shufa="duoshu"] .art-board.xh-aboard{display:grid!important;grid-template-columns:29mm minmax(0,1fr);gap:0 5mm;align-items:stretch!important;margin:3mm 0 5.6mm!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important}
body[data-shufa="duoshu"] .xh-ab-hub{display:flex;flex-direction:column;justify-content:center;gap:1.4mm;padding:3.4mm 2.8mm 3.6mm;border-top:1.6pt solid var(--jade-deep);border-bottom:.5pt solid var(--line);background:#FCFBF8;min-width:0}
body[data-shufa="duoshu"] .art-board--bi.xh-aboard .xh-ab-hub{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-ab-seal{display:inline-flex;align-items:center;justify-content:center;width:8mm;height:8mm;font-family:var(--serif);font-size:13pt;font-weight:700;color:#fff;background:var(--jade-deep)}
body[data-shufa="duoshu"] .art-board--bi.xh-aboard .xh-ab-seal{background:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-ab-hub b{font-family:var(--serif);font-size:10pt;font-weight:700;line-height:1.5;color:var(--ink)}
body[data-shufa="duoshu"] .xh-ab-hub em{font-style:normal;font-size:6.8pt;line-height:1.65;letter-spacing:.02em;color:var(--muted)}
body[data-shufa="duoshu"] .art-board.xh-aboard .xh-aboard-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(45mm,1fr));gap:3.2mm;align-items:stretch}
body[data-shufa="duoshu"] .art-board.xh-aboard .artb-tile{display:flex;flex-direction:column;width:auto;min-width:0;padding:3mm 3.2mm 3.2mm;background:#fff;border:.5pt solid var(--line);border-top:1.4pt solid var(--line2);border-radius:0;box-shadow:none}
body[data-shufa="duoshu"] .art-board--ji.xh-aboard .artb-tile{border-top-color:var(--jade-deep)}
body[data-shufa="duoshu"] .art-board--bi.xh-aboard .artb-tile{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-aboard .artb-head{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-aboard .artb-no{font-family:var(--num);font-size:8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-ab-art{margin-left:auto;padding:.1mm 1.8mm;border:.5pt solid var(--line2);font-family:var(--serif);font-size:7.6pt;font-weight:700;letter-spacing:.06em;color:var(--fox-deep);white-space:nowrap}
body[data-shufa="duoshu"] .xh-aboard .artb-title{margin:2mm 0 1.4mm;font-family:var(--serif);font-size:10.4pt;font-weight:700;line-height:1.55;letter-spacing:.01em;color:var(--ink)}
body[data-shufa="duoshu"] .xh-aboard .artb-body{font-size:8.1pt;line-height:1.78;color:var(--ink2);overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-aboard .artb-body b{font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw>figure.pan-card{margin-top:0!important}
/* ===== 术语小抄（xh-gloss）：金标同族定义账，替掉 at-mosaic 拼贴 ===== */
body[data-shufa="duoshu"] .xh-gloss{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-gloss-row{display:grid;grid-template-columns:24mm minmax(0,1fr) 46mm;gap:0 4mm;align-items:baseline;padding:2.4mm 3mm;border-bottom:.5pt dotted var(--line2);font-size:8.6pt;line-height:1.72}
body[data-shufa="duoshu"] .xh-gloss-row:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-gloss-row i{font-style:normal;font-family:var(--serif);font-size:10.2pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-gloss-row b{font-weight:500;color:var(--ink2);min-width:0;overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-gloss-row span{font-size:7.4pt;line-height:1.65;color:var(--muted);border-left:.5pt solid var(--line);padding-left:2.8mm;min-width:0;overflow-wrap:anywhere}
/* ===== 各术盘面展卷：一术一盘，原图原样嵌回 ===== */
body[data-shufa="duoshu"] .xh-pan-scope{margin:3.6mm 0 6.4mm;padding:3.2mm 0 1.2mm;border-top:1.6pt solid var(--ink);border-bottom:.5pt solid var(--line2);overflow:hidden}
body[data-shufa="duoshu"] .xh-pan-raw{width:100%;min-width:0}
body[data-shufa="duoshu"] .xh-pan-fallback{margin:0;font-size:8.4pt;color:var(--muted)}
body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw .mh-cap,body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw .xl-cap,body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw .zr-cap{margin-top:1.6mm}
/* ===== 异同对照板（xh-compare-board）+ 五维裁决板（xh-fusion-board） ===== */
body[data-shufa="duoshu"] .xh-compare-board,body[data-shufa="duoshu"] .xh-fusion-board{margin:3mm 0 5.6mm;overflow-x:auto}
body[data-shufa="duoshu"] .xh-cmp{display:grid;grid-template-columns:26mm repeat(var(--xh-n,3),minmax(0,1fr));border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-cmp>*{min-width:0;padding:2.2mm 2.8mm;border-bottom:.5pt dotted var(--line2);font-size:8.2pt;line-height:1.74;color:var(--ink2);overflow-wrap:anywhere;box-sizing:border-box}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-k{font-family:var(--serif);font-weight:700;color:var(--ink);background:#FCFBF8;border-right:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-corner{display:flex;flex-direction:column;justify-content:center;gap:.6mm}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-corner b{font-size:9.2pt;letter-spacing:.04em}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-corner span{font-family:var(--sans);font-size:6.2pt;font-weight:400;color:var(--muted)}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-art{display:flex;flex-direction:column;gap:.4mm;background:#FCFBF8;border-top:1.6pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-cmp-art b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink);line-height:1.4}
body[data-shufa="duoshu"] .xh-cmp-art span{font-size:6.8pt;color:var(--muted)}
body[data-shufa="duoshu"] .xh-cmp-art em{font-style:normal;font-family:var(--serif);font-weight:700;font-size:8.2pt;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-ji{border-top-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-ji em{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-xiong{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-xiong em{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-cons-strip{display:flex;flex-direction:column;border-top:.5pt solid var(--line);margin-top:1mm}
body[data-shufa="duoshu"] .xh-cons-item{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.8mm 2mm;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.75}
body[data-shufa="duoshu"] .xh-cons-item:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-cons-item i{font-style:normal;font-family:var(--serif);font-weight:700;font-size:8pt;color:var(--fox-deep);white-space:nowrap}
body[data-shufa="duoshu"] .xh-cons-item span{min-width:0;color:var(--ink2);overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-vd-list{display:flex;flex-direction:column;margin:3mm 0 0;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-vd{display:grid;grid-template-columns:42mm minmax(0,1fr);gap:0 6mm;align-items:start;padding:3.6mm 0;border-bottom:.5pt dotted var(--line2)}
body[data-shufa="duoshu"] .xh-vd:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-vd-side{display:flex;flex-direction:column;gap:1mm;padding-left:3.2mm;border-left:2.2pt solid var(--line2);min-width:0}
body[data-shufa="duoshu"] .xh-vd.xh-st-ji .xh-vd-side{border-left-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-vd.xh-st-xiong .xh-vd-side{border-left-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-vd.xh-st-zhong .xh-vd-side{border-left-color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-vd-no{font-family:var(--num);font-size:8pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-vd-side b{font-family:var(--serif);font-size:11.4pt;font-weight:700;line-height:1.5;color:var(--ink)}
body[data-shufa="duoshu"] .xh-vd-side em{font-style:normal;font-size:8pt;font-weight:700;letter-spacing:.04em;line-height:1.6;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-vd.xh-st-ji .xh-vd-side em{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-vd.xh-st-xiong .xh-vd-side em{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-vd-body{display:flex;flex-direction:column;min-width:0}
body[data-shufa="duoshu"] .xh-vd-item{position:relative;margin:0;padding:1.5mm 0 1.5mm 4.2mm;font-size:8.4pt;line-height:1.8;color:var(--ink2);overflow-wrap:anywhere;border-bottom:.5pt dotted var(--line2)}
body[data-shufa="duoshu"] .xh-vd-item:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-vd-item::before{content:"";position:absolute;left:0;top:2.9mm;width:1.4mm;height:1.4mm;background:var(--line2)}
body[data-shufa="duoshu"] .xh-vd.xh-st-ji .xh-vd-item::before{background:var(--jade-deep);opacity:.6}
body[data-shufa="duoshu"] .xh-vd.xh-st-xiong .xh-vd-item::before{background:var(--cinnabar);opacity:.6}
body[data-shufa="duoshu"] .xh-vd.xh-st-zhong .xh-vd-item::before{background:var(--fox-deep);opacity:.6}
/* ===== 4.1 对勘谱（xh-duikan）：一维一行，左维度右各术，末列给对勘结论 ===== */
body[data-shufa="duoshu"] .xh-duikan{margin:3mm 0 6mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-dk-row{display:grid;grid-template-columns:34mm minmax(0,1fr);gap:0 5mm;align-items:start;padding:3.4mm 0;border-bottom:.5pt dotted var(--line2)}
body[data-shufa="duoshu"] .xh-dk-row:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-dk-dim{display:flex;flex-direction:column;gap:.8mm;padding-left:3mm;border-left:2pt solid var(--line2);min-width:0}
body[data-shufa="duoshu"] .xh-dk-row.xh-tone-ji .xh-dk-dim{border-left-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-dk-row.xh-tone-xiong .xh-dk-dim{border-left-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-dk-row.xh-tone-zhong .xh-dk-dim{border-left-color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-dk-no{font-family:var(--num);font-size:7pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-dk-dim b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);line-height:1.6}
body[data-shufa="duoshu"] .xh-dk-dim em{font-style:normal;font-size:7.4pt;line-height:1.7;letter-spacing:.02em;color:var(--muted)}
body[data-shufa="duoshu"] .xh-dk-row.xh-tone-ji .xh-dk-dim em{color:var(--jade-deep);font-weight:700}
body[data-shufa="duoshu"] .xh-dk-row.xh-tone-xiong .xh-dk-dim em{color:var(--cinnabar);font-weight:700}
body[data-shufa="duoshu"] .xh-dk-row.xh-tone-zhong .xh-dk-dim em{color:var(--fox-deep);font-weight:700}
body[data-shufa="duoshu"] .xh-dk-cells{display:grid;grid-template-columns:repeat(auto-fit,minmax(38mm,1fr));gap:3mm 4mm;min-width:0}
body[data-shufa="duoshu"] .xh-dk-cell{min-width:0;padding-top:.4mm}
body[data-shufa="duoshu"] .xh-dk-cell i{display:block;font-style:normal;font-family:var(--sans);font-size:6.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-bottom:.8mm}
body[data-shufa="duoshu"] .xh-dk-cell span{display:block;font-size:8.2pt;line-height:1.78;color:var(--ink2);overflow-wrap:anywhere}
/* 对勘矩阵（≤4 术）：首行各术列头，首列五维 + 对勘结论 */
body[data-shufa="duoshu"] .xh-dk-matrix .xh-dk-row{grid-template-columns:29mm repeat(var(--xh-n,3),minmax(0,1fr));gap:0 4mm}
body[data-shufa="duoshu"] .xh-dk-matrix .xh-dk-top{align-items:end;padding:2.8mm 0 2.4mm;border-bottom:1pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-dk-corner{display:flex;flex-direction:column;gap:.6mm;min-width:0}
body[data-shufa="duoshu"] .xh-dk-corner b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-dk-corner span{font-size:6.8pt;line-height:1.6;letter-spacing:.04em;color:var(--muted)}
body[data-shufa="duoshu"] .xh-dk-col{padding-left:3mm;border-left:1.6pt solid var(--line2);min-width:0}
body[data-shufa="duoshu"] .xh-dk-col b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-dk-val{padding-top:.2mm;font-size:8.1pt;line-height:1.78;color:var(--ink2);overflow-wrap:anywhere;min-width:0}
body[data-shufa="duoshu"] .xh-dk-val b{font-weight:700;color:var(--ink)}
/* ===== 4.3 裁定账（xh-ruling）：一议一案，表象 / 归因 / 裁定三行 ===== */
body[data-shufa="duoshu"] .xh-ruling{margin:3mm 0 6mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-rl{padding:3.4mm 0 3.6mm;border-bottom:.5pt dotted var(--line2)}
body[data-shufa="duoshu"] .xh-rl:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-rl>header{display:flex;align-items:baseline;gap:3mm;padding-left:3mm;border-left:2.4pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-rl.xh-tone-ji>header{border-left-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-rl.xh-tone-xiong>header{border-left-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-rl.xh-tone-zhong>header{border-left-color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-rl-no{flex:0 0 auto;font-family:var(--num);font-size:8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-rl>header b{flex:1 1 auto;min-width:0;font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-rl-tag{flex:0 0 auto;font-size:7.2pt;font-weight:700;letter-spacing:.06em;color:var(--cinnabar);border:.5pt solid var(--cinnabar);border-radius:.6mm;padding:.2mm 1.8mm;white-space:nowrap}
body[data-shufa="duoshu"] .xh-rl-body{margin-top:2.4mm;padding-left:3mm}
body[data-shufa="duoshu"] .xh-rl-f{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:0 4mm;align-items:baseline;padding:2mm 0;border-bottom:.5pt dotted var(--line2)}
body[data-shufa="duoshu"] .xh-rl-f:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-rl-f i{font-style:normal;font-size:7.2pt;font-weight:700;letter-spacing:.14em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-rl-f p{margin:0;font-size:8.4pt;line-height:1.8;color:var(--ink2);overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-rl-f.is-verdict i{color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-rl-f.is-verdict p{color:var(--ink);font-weight:500}
/* ===== 5.1 应期刻度谱（xh-yingqi）：一术一刻度，只作观察点 ===== */
body[data-shufa="duoshu"] .xh-yingqi{margin:3mm 0 6mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-yq-row{display:grid;grid-template-columns:12mm 24mm minmax(0,1fr);gap:0 4mm;align-items:baseline;padding:3mm 0;border-bottom:.5pt dotted var(--line2)}
body[data-shufa="duoshu"] .xh-yq-row:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-yq-no{font-family:var(--num);font-size:8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-yq-name{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);padding-left:2.8mm;border-left:2pt solid var(--line2);line-height:1.6}
body[data-shufa="duoshu"] .xh-yq-row.xh-tone-ji .xh-yq-name{border-left-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-yq-row.xh-tone-xiong .xh-yq-name{border-left-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-yq-row.xh-tone-zhong .xh-yq-name{border-left-color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-yq-v{margin:0;font-size:8.3pt;line-height:1.82;color:var(--ink2);overflow-wrap:anywhere}
/* ===== 1.3 分工牌（xh-role）+ 口径提示（xh-caliber） ===== */
body[data-shufa="duoshu"] .xh-role-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:3.4mm;margin:3mm 0 5.6mm}
body[data-shufa="duoshu"] .xh-role-card{display:flex;flex-direction:column;min-width:0;padding:3mm 3.4mm 3.2mm;background:#fff;border:.5pt solid var(--line);border-top:1.6pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-role-card>header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.6mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-role-no{font-family:var(--num);font-size:7.4pt;font-weight:700;color:var(--faint)}
body[data-shufa="duoshu"] .xh-role-card>header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-role-card>header em{font-style:normal;font-size:7pt;letter-spacing:.04em;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-role-main{margin:2.2mm 0 0;font-size:8.6pt;line-height:1.85;color:var(--ink2)}
body[data-shufa="duoshu"] .xh-role-anchor{margin-top:2mm;font-size:7.4pt;line-height:1.75;color:var(--muted)}
body[data-shufa="duoshu"] .xh-role-anchor i,body[data-shufa="duoshu"] .xh-role-src i{font-style:normal;font-family:var(--serif);font-weight:700;margin-right:1.6mm}
body[data-shufa="duoshu"] .xh-role-anchor i{color:var(--ink2)}
body[data-shufa="duoshu"] .xh-role-src{margin:2mm 0 0;padding-top:2mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.75;color:var(--faint)}
body[data-shufa="duoshu"] .xh-role-src i{color:var(--muted)}
body[data-shufa="duoshu"] .xh-caliber{margin:2.6mm 0 3.4mm;padding:2.8mm 3.6mm;background:var(--paper-deep);border-left:2pt solid var(--fox-deep)}
body[data-shufa="duoshu"] .xh-cal-k{display:inline-block;font-size:6.8pt;font-weight:700;letter-spacing:.16em;color:var(--fox-deep);margin-bottom:1mm}
body[data-shufa="duoshu"] .xh-caliber b{display:block;font-family:var(--serif);font-size:10.2pt;font-weight:700;color:var(--ink);margin-bottom:1mm}
body[data-shufa="duoshu"] .xh-caliber p{margin:0;font-size:8.2pt;line-height:1.8;color:var(--ink2)}
/* ===== 4.4 论证账（xh-why）：逐条过闸门，末条为结论 ===== */
body[data-shufa="duoshu"] .xh-why{margin:2.6mm 0 5mm;border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-why-list{list-style:none;margin:0;padding:0}
body[data-shufa="duoshu"] .xh-why-item{display:grid;grid-template-columns:10mm minmax(0,1fr);gap:0 3mm;align-items:baseline;padding:2.6mm 0;border-bottom:.5pt dotted var(--line2)}
body[data-shufa="duoshu"] .xh-why-item:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-why-no{font-family:var(--num);font-size:7.4pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-why-v{font-size:8.5pt;line-height:1.85;color:var(--ink2);overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-why-v b{color:var(--ink);font-weight:700}
body[data-shufa="duoshu"] .xh-why-item.is-premise .xh-why-v{color:var(--muted)}
body[data-shufa="duoshu"] .xh-why-item.is-concl{background:#FCFBF8;padding-left:2.6mm;padding-right:2.6mm}
body[data-shufa="duoshu"] .xh-why-item.is-concl .xh-why-no{color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-why-item.is-concl .xh-why-v{color:var(--ink);font-weight:500}
/* ===== 4.2 多术（≥5 术）改术卡版：一术一卡，卡内纵列六维 ===== */
body[data-shufa="duoshu"] .xh-sa-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(56mm,1fr));gap:3.4mm;margin-top:2mm}
body[data-shufa="duoshu"] .xh-sa{display:flex;flex-direction:column;min-width:0;padding:3mm 3.4mm 3.2mm;background:#fff;border:.5pt solid var(--line);border-top:1.6pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-sa.xh-tone-ji{border-top-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-sa.xh-tone-xiong{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-sa.xh-tone-zhong{border-top-color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-sa>header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.6mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-sa>header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-sa>header span{font-size:7pt;color:var(--muted)}
body[data-shufa="duoshu"] .xh-sa>header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:8.4pt;font-weight:700;color:var(--fox-deep);white-space:nowrap}
body[data-shufa="duoshu"] .xh-sa.xh-tone-ji>header em{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-sa.xh-tone-xiong>header em{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-sa-f{display:grid;grid-template-columns:16mm minmax(0,1fr);gap:0 2.6mm;align-items:baseline;padding:1.8mm 0;border-bottom:.5pt dotted var(--line2);min-width:0}
body[data-shufa="duoshu"] .xh-sa-f:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-sa-f i{font-style:normal;font-size:6.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
body[data-shufa="duoshu"] .xh-sa-f span{font-size:8pt;line-height:1.75;color:var(--ink2);overflow-wrap:anywhere}
/* ===== 5.5 今日一小步（xh-next）：狐橙顶线的行动条 ===== */
body[data-shufa="duoshu"] .step-line{position:relative;margin:3.4mm 0 5mm!important;padding:4.2mm 4.6mm 4.4mm!important;background:#fff!important;border:.5pt solid var(--line)!important;border-top:1.6pt solid var(--fox-deep)!important;border-radius:0!important;font-size:8.8pt!important;line-height:1.92!important;color:var(--ink2)!important}
body[data-shufa="duoshu"] .step-line::before{content:"下一小步";position:absolute;top:-2.7mm;left:4.6mm;padding:0 2mm;background:var(--paper);font-family:var(--sans);font-size:6.6pt;font-weight:700;letter-spacing:.18em;color:var(--fox-deep)}
@media (max-width:760px){
 body[data-shufa="duoshu"] .xh-row{grid-template-columns:1fr 1fr;gap:1mm 3mm}
 body[data-shufa="duoshu"] .xh-row.xh-head{display:none}
 body[data-shufa="duoshu"] .xh-cmp{grid-template-columns:20mm repeat(var(--xh-n,3),minmax(40mm,1fr))}
 body[data-shufa="duoshu"] .xh-dk-row{grid-template-columns:minmax(0,1fr);gap:2.4mm}
 body[data-shufa="duoshu"] .xh-dk-matrix .xh-dk-row{grid-template-columns:minmax(0,1fr);gap:2mm}
 body[data-shufa="duoshu"] .xh-dk-matrix .xh-dk-top{display:none}
 body[data-shufa="duoshu"] .xh-vd{grid-template-columns:minmax(0,1fr);gap:1.6mm}
 body[data-shufa="duoshu"] .art-board.xh-aboard{grid-template-columns:minmax(0,1fr);gap:3mm}
 body[data-shufa="duoshu"] .xh-ab-hub{flex-direction:row;align-items:center;gap:3mm;padding:2.6mm 3mm}
 body[data-shufa="duoshu"] .xh-yq-row{grid-template-columns:8mm minmax(0,1fr);gap:1.4mm 3mm}
 body[data-shufa="duoshu"] .xh-yq-v{grid-column:1 / span 2}
}
"""

def _tone_of(grade):
    g = str(grade or "")
    if g in ("上上", "上吉", "中上"):
        return "ji"
    if g in ("下平", "下下"):
        return "xiong"
    return "zhong"


def _tone_word(s):
    """对勘结论 / 裁定文字 → 语义色：冲突差异转朱砂、一致转青玉、其余狐橙。"""
    t = str(s or "")
    if any(k in t for k in ("冲突", "差异", "相反", "不一致")):
        return "xiong"
    if any(k in t for k in ("一致", "同向", "互补")):
        return "ji"
    return "zhong"


def _cap(title, hint):
    return (f'<div class="xh-cap"><b>{esc(title)}</b>'
            f'<span>{esc(hint)}</span></div>')


def _new(html):
    return BeautifulSoup(html, "html.parser").find()


def _convert_glossary(soup):
    """自动生成的「术语小抄」at-mosaic 拼贴 → 金标同族的定义账（xh-gloss），禁通用兜底外观。"""
    for h2 in soup.find_all("h2"):
        if "术语小抄" not in txt(h2):
            continue
        mosaic = h2.find_next_sibling()
        if mosaic is None or mosaic.name in ("h2", "h3"):
            continue
        if "at-mosaic" not in (mosaic.get("class") or []):
            mosaic = mosaic.select_one(".at-mosaic")
        if mosaic is None:
            continue
        rows = []
        for tile in mosaic.select(".at-tile"):
            i_el = tile.find("i")
            b_el = tile.find("b")
            s_el = tile.find("span")
            rows.append(
                f'<div class="xh-gloss-row"><i>{esc(txt(i_el))}</i>'
                f'<b>{esc(txt(b_el))}</b><span>{esc(txt(s_el))}</span></div>')
        if not rows:
            continue
        box = _new('<div class="xh-gloss"><div class="xh-cap"><b>术语小抄</b>'
                   '<span>本卷出现的词 · 一句白话</span></div>' + "".join(rows) + '</div>')
        parent = mosaic.parent
        if mosaic.get("class") and "at-mosaic" in (mosaic.get("class") or []):
            mosaic.replace_with(box)
        elif parent is not None and "tb" in (parent.get("class") or []):
            parent.replace_with(box)
        else:
            mosaic.replace_with(box)


def _convert_overview(soup):
    """1.1 各术断语一览：at-dossiers → xh-arts 卡阵。"""
    for wrap in list(soup.select(".at-dossiers")):
        h3 = wrap.find_previous("h3")
        if h3 is not None and "互参表" in txt(h3):
            continue
        h2 = wrap.find_previous("h2")
        if h2 is None or not any(k in txt(h2) for k in ("一览", "总览", "盘面事实")):
            continue
        cards = []
        for art in wrap.select(".at-dossier"):
            name = txt(art.select_one("header b")) or "术"
            fields = {}
            for f in art.select(".at-f"):
                k = txt(f.find("i"))
                v = txt(f.find("span"))
                if k:
                    fields[k] = v
            concl = next((v for k, v in fields.items() if "断语" in k or "结论" in k), "")
            grade = next((v for k, v in fields.items() if "评级" in k), "")
            score = next((v for k, v in fields.items() if k == "分" or "分" == k.strip()), "")
            conf = next((v for k, v in fields.items() if "置信" in k), "")
            aspect = next((v for k, v in fields.items() if "分工" in k or "侧面" in k), "")
            tone = _tone_of(grade)
            meta = []
            if grade:
                meta.append(f'<span class="xh-chip {tone}"><em>评级</em><b>{esc(grade)}</b></span>')
            if score:
                meta.append(f'<span class="xh-chip"><em>分</em><b>{esc(score)}</b></span>')
            if conf:
                meta.append(f'<span class="xh-chip"><em>置信</em><b>{esc(conf)}</b></span>')
            cards.append(
                f'<article class="xh-art xh-tone-{tone}"><header><b>{esc(name)}</b>'
                f'<em>{esc(aspect)}</em></header>'
                f'<p class="xh-art-concl">{esc(concl or "见本术分册")}</p>'
                f'<div class="xh-art-meta">{"".join(meta)}</div></article>')
        if cards:
            cap = _new('<div class="xh-cap"><b>各术断语一览</b>'
                       '<span>同侧比吉凶 · 异侧只互补 —— 一眼看全本轮参术</span></div>')
            arts = _new(f'<div class="xh-arts">{"".join(cards)}</div>')
            wrap.replace_with(arts)
            arts.insert_before(cap)


def _convert_cross_table(soup):
    """多术互参表 → div.art-cross.xh-cross 台账（兼容 table 与已转 at-dossiers 两种形态）。"""
    for h3 in soup.find_all("h3"):
        title = txt(h3)
        if "多术互参表" not in title and "互参表" not in title:
            continue
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("table", "div", "h3", "h2"):
            nxt = nxt.find_next_sibling()
        if nxt is None or nxt.name in ("h2", "h3"):
            continue
        rows_data = []
        if nxt.name == "table":
            for tr in nxt.find_all("tr")[1:]:
                tds = tr.find_all(["td", "th"])
                if len(tds) >= 5:
                    rows_data.append([txt(td) for td in tds[:5]])
        elif nxt.name == "div":
            for art in nxt.select(".at-dossier"):
                name = txt(art.select_one("header b"))
                fmap = {}
                for f in art.select(".at-f"):
                    k = txt(f.find("i"))
                    v = txt(f.find("span"))
                    if k:
                        fmap[k] = v

                def _get(*keys):
                    return next((v for k, v in fmap.items() if any(x in k for x in keys)), "")

                rows_data.append([name, _get("同侧", "分组"), _get("吉凶", "方向"),
                                  _get("评级"), _get("依据")])
        if not rows_data:
            continue
        out = ['<div class="xh-row xh-head"><span>术</span><span>同侧分组</span>'
               '<span>吉凶方向</span><span>评级</span><span>关键依据</span></div>']
        for vals in rows_data:
            sign_cls = "ji" if "吉" in vals[2] else ("xiong" if "凶" in vals[2] else "")
            out.append(
                f'<div class="xh-row"><b>{esc(vals[0])}</b><span>{esc(vals[1])}</span>'
                f'<span class="xh-sign {sign_cls}">{esc(vals[2])}</span>'
                f'<span>{esc(vals[3])}</span><span>{esc(vals[4])}</span></div>')
        box = _new(f'<div class="art-cross xh-cross">{"".join(out)}</div>')
        nxt.replace_with(box)


def _tag_fuse_ledger(soup):
    for h3 in soup.find_all("h3"):
        if "融合小结" not in txt(h3):
            continue
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name != "h3" and nxt.name != "h2":
            if nxt.name == "div" and "art-ledger" in " ".join(nxt.get("class") or []):
                cls = list(nxt.get("class") or [])
                if "xh-fuse" not in cls:
                    nxt["class"] = cls + ["xh-fuse"]
                for li in nxt.select(".art-li"):
                    # 综合行以狐橙标记，其余按吉凶
                    k = txt(li.select_one(".art-li-k"))
                    cls2 = list(li.get("class") or [])
                    if "综合" in k:
                        cls2 = [c for c in cls2 if c not in ("ji", "xiong")] + ["fox"]
                    li["class"] = cls2
                break
            if nxt.name == "p":
                break
            nxt = nxt.find_next_sibling()


def _wrap_summary(soup):
    """6.3 白话总结：h3 + 紧随段落 → section.xh-summary.bh-summary。"""
    for h3 in list(soup.find_all("h3")):
        if "白话总结" not in txt(h3) or h3.find_parent(class_="bh-summary") is not None:
            continue
        ps = []
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("h2", "h3"):
            if nxt.name == "p":
                ps.append(nxt)
            nxt = nxt.find_next_sibling()
        if not ps:
            continue
        lead = " ".join(txt(p) for p in ps).strip()
        sec = _new('<section class="bh-summary xh-summary">'
                   '<header class="bh-head"><span class="bh-kicker">白话 · 说人话</span>'
                   '<b class="bh-title">白话总结</b></header>'
                   f'<p class="bh-lead">{esc(lead)}</p></section>')
        h3.replace_with(sec)
        for p in ps:
            p.decompose()


_ITEM_KEY_SPLIT = re.compile(r"\s*[·・]\s*")


def _split_art_title(key):
    """「六爻 · 亲自走完」→ (术名, 动作标题)；无分隔符时术名留空。"""
    raw = re.sub(r"\*\*", "", str(key or "")).strip(" ··　")
    raw = re.sub(r"^(?:说明|依据|据|提示)[\s：:]*", "", raw).strip(" ··　")
    parts = _ITEM_KEY_SPLIT.split(raw, 1)
    if len(parts) == 2 and 1 <= len(parts[0]) <= 6:
        return parts[0].strip(), parts[1].strip()
    return "", raw


def _mark_action_boards(soup):
    """5.2/5.3 趋吉避凶：ledger → 行动图版（卷首「趋/避」章 + 编号行动卡：术签 / 动作 / 依据）。"""
    for h3 in list(soup.find_all("h3")):
        t = txt(h3)
        want = "art-board--ji" if "趋吉" in t else ("art-board--bi" if "避凶" in t else "")
        if not want:
            continue
        ledger = None
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("h2", "h3"):
            if "art-ledger" in (nxt.get("class") or []):
                ledger = nxt
                break
            nxt = nxt.find_next_sibling()
        if ledger is None:
            continue
        tiles = []
        idx = 0
        for li in ledger.select(".art-li"):
            k_el = li.select_one(".art-li-k")
            v_el = li.select_one(".art-li-v")
            if v_el is None:
                continue
            art, title = _split_art_title(txt(k_el) if k_el is not None else "")
            if not title:
                continue
            b0 = v_el.find("b")
            if b0 is not None and txt(b0).strip(" ：:") == title.strip(" ：:"):
                b0.extract()
            plain = txt(v_el)
            if not plain.strip():
                continue
            body = v_el.decode_contents().strip()
            idx += 1
            chip = f'<span class="xh-ab-art">{esc(art)}</span>' if art else ""
            tiles.append(
                f'<article class="artb-tile">'
                f'<div class="artb-head"><span class="artb-no">{idx:02d}</span>{chip}</div>'
                f'<h5 class="artb-title">{esc(title)}</h5>'
                f'<div class="artb-body">{body}</div></article>')
        if not tiles:
            continue
        n = len(tiles)
        is_ji = want.endswith("--ji")
        seal, kind, sub = (("趋", "趋吉行动图版", "每条标注出自哪一术 · 按盘面信号排") if is_ji
                           else ("避", "避凶红线图版", "每条标注出自哪一术 · 触碰即败"))
        box = _new(
            f'<div class="art-board {want} xh-aboard">'
            f'<div class="xh-ab-hub"><span class="xh-ab-seal">{seal}</span>'
            f'<b>{kind}</b><em>{n} 条 · {sub}</em></div>'
            f'<div class="xh-aboard-grid" data-n="{n}">{"".join(tiles)}</div></div>')
        if box is not None:
            ledger.replace_with(box)


def _convert_risk_card(soup):
    """风险边界：首条定义段 → article.verdict-card.art-vc-plain.xh-risk-card。"""
    for h2 in soup.find_all("h2"):
        if "风险边界" not in txt(h2):
            continue
        p = h2.find_next_sibling()
        while p is not None and p.name != "h2":
            if p.name == "p" and "source-p" in " ".join(p.get("class") or []):
                label_el = p.select_one(".p-label")
                label = txt(label_el) if label_el is not None else "边界"
                body = p.get_text(" ", strip=True)
                if label_el is not None:
                    body = body[len(label):].strip(" ：:") if body.startswith(label) else body
                card = _new(
                    '<article class="verdict-card art-vc-plain xh-risk-card">'
                    f'<span class="art-vc-k">{esc(label)}</span>'
                    f'<p class="vc-conclusion">{esc(body)}</p></article>')
                p.replace_with(card)
            p = p.find_next_sibling()


def _sib_block(h3, classes=("at-dossiers", "art-ledger")):
    """取 h3 之后、本小节内第一个命中 classes 的块（遇到下一个标题即停）。

    通用图鉴有时把块包在 div.tb 壳里：命中的是内层块，但替换要连壳一起换掉，
    否则会留下空壳。返回 (内层块, 待替换的外层节点)。
    """
    nxt = h3.find_next_sibling()
    while nxt is not None and nxt.name not in ("h2", "h3"):
        cls = set(nxt.get("class") or [])
        if cls & set(classes):
            return nxt, nxt
        if nxt.name == "div":
            for c in classes:
                inner = nxt.select_one("." + c)
                if inner is not None:
                    outer = inner
                    while outer.parent is not None and outer.parent is not h3.parent \
                            and outer.parent.name == "div" and "tb" in (outer.parent.get("class") or []):
                        outer = outer.parent
                    return inner, outer
        nxt = nxt.find_next_sibling()
    return None, None


def _dossier_rows(wrap):
    """at-dossiers → [(序号, 标题, [(字段, 值, 是否加粗)], 结论字段)]。"""
    out = []
    for art in wrap.select(".at-dossier"):
        no = txt(art.select_one(".at-d-no"))
        name = txt(art.select_one("header b"))
        if not name:
            continue
        fields, concl = [], ""
        for f in art.select(".at-f"):
            k = txt(f.find("i"))
            span = f.find("span")
            v = txt(span)
            if not k:
                continue
            if "对勘结论" in k or k.strip() == "结论":
                concl = v
                continue
            fields.append((k, v, span is not None and span.find("b") is not None))
        out.append((no, name, fields, concl))
    return out


def _convert_duikan(soup):
    """4.1 对勘总表 → xh-duikan 对勘谱：
    ≤4 术走对勘矩阵（首行各术列头、首列五维 + 对勘结论）；≥5 术改一维一账（维行 + 各术格阵）。"""
    for h3 in soup.find_all("h3"):
        if "对勘总表" not in txt(h3):
            continue
        wrap, outer = _sib_block(h3, ("at-dossiers",))
        if wrap is None:
            continue
        rows = _dossier_rows(wrap)
        if not rows:
            continue
        arts = [k for k, _v, _s in rows[0][2]]
        if not arts:
            continue
        cap = _cap("对勘谱", "横比各术 · 纵看同一维度 · 首格给对勘结论")
        if len(arts) <= 4:
            head = ['<div class="xh-dk-row xh-dk-top">'
                    '<div class="xh-dk-corner"><b>对勘谱</b>'
                    '<span>横比各术 · 纵看五维</span></div>']
            for a in arts:
                head.append(f'<div class="xh-dk-col"><b>{esc(a)}</b></div>')
            head.append('</div>')
            body = []
            for no, name, fields, concl in rows:
                tone = _tone_word(concl)
                cells = []
                for k, v, strong in fields:
                    val = f'<b>{esc(v)}</b>' if strong else esc(v)
                    cells.append(f'<div class="xh-dk-val">{val}</div>')
                body.append(
                    f'<div class="xh-dk-row xh-tone-{tone}">'
                    f'<div class="xh-dk-dim"><span class="xh-dk-no">{esc(no)}</span>'
                    f'<b>{esc(name)}</b><em>{esc(concl or "—")}</em></div>'
                    f'{"".join(cells)}</div>')
            box = _new(f'<div class="xh-duikan xh-dk-matrix" style="--xh-n:{len(arts)}">'
                       f'{cap}{"".join(head)}{"".join(body)}</div>')
        else:
            out = [cap]
            for no, name, fields, concl in rows:
                tone = _tone_word(concl)
                cells = []
                for k, v, strong in fields:
                    val = f'<b>{esc(v)}</b>' if strong else esc(v)
                    cells.append(f'<div class="xh-dk-cell"><i>{esc(k)}</i><span>{val}</span></div>')
                out.append(
                    f'<div class="xh-dk-row xh-tone-{tone}">'
                    f'<div class="xh-dk-dim"><span class="xh-dk-no">{esc(no)}</span>'
                    f'<b>{esc(name)}</b><em>{esc(concl or "—")}</em></div>'
                    f'<div class="xh-dk-cells">{"".join(cells)}</div></div>')
            box = _new(f'<div class="xh-duikan">{"".join(out)}</div>')
        if box is not None:
            outer.replace_with(box)


def _convert_ruling(soup):
    """4.3 分歧归因与裁定 → xh-ruling 裁定账（表象 / 归因 / 裁定三行，归因打标签）。"""
    for h3 in soup.find_all("h3"):
        t = txt(h3)
        if "分歧" not in t and "裁定" not in t:
            continue
        wrap, outer = _sib_block(h3, ("at-dossiers",))
        if wrap is None:
            continue
        rows = []
        for art in wrap.select(".at-dossier"):
            no = txt(art.select_one(".at-d-no"))
            name = txt(art.select_one("header b"))
            if not name:
                continue
            fields, tag, verdict = [], "", ""
            for f in art.select(".at-f"):
                k = txt(f.find("i"))
                span = f.find("span")
                v = txt(span)
                if not k:
                    continue
                if "归因" in k and span is not None:
                    b_el = span.find("b")
                    if b_el is not None:
                        tag = txt(b_el)
                if "裁定" in k:
                    verdict = v
                fields.append((k, v))
            rows.append((no, name, fields, tag, verdict))
        if not rows:
            continue
        out = [_cap("分歧归因与裁定",
                    "先把差异归到尺子 / 层面 / 分工，再决定降不降级")]
        for no, name, fields, tag, verdict in rows:
            tone = _tone_word(verdict)
            body = []
            for k, v in fields:
                mark = ""
                if "裁定" in k:
                    mark = " is-verdict"
                elif any(x in k for x in ("表象", "归因")):
                    mark = ""
                body.append(
                    f'<div class="xh-rl-f{mark}"><i>{esc(k)}</i><p>{esc(v)}</p></div>')
            tag_html = f'<span class="xh-rl-tag">{esc(tag)}</span>' if tag else ""
            out.append(
                f'<article class="xh-rl xh-tone-{tone}">'
                f'<header><span class="xh-rl-no">{esc(no)}</span><b>{esc(name)}</b>'
                f'{tag_html}</header>'
                f'<div class="xh-rl-body">{"".join(body)}</div></article>')
        box = _new(f'<div class="xh-ruling">{"".join(out)}</div>')
        if box is not None:
            outer.replace_with(box)


def _convert_yingqi(soup):
    """5.1 各术应期 → xh-yingqi 观察刻度谱（一术一刻度，不合成统一日期）。"""
    for h3 in soup.find_all("h3"):
        if "应期" not in txt(h3):
            continue
        ledger, outer = _sib_block(h3, ("art-ledger",))
        if ledger is None:
            continue
        rows = []
        for li in ledger.select(".art-li"):
            no = txt(li.select_one(".art-li-no"))
            k_el = li.select_one(".art-li-k")
            v_el = li.select_one(".art-li-v")
            if k_el is None or v_el is None:
                continue
            for tg in k_el.select(".art-tag"):
                tg.extract()
            name = txt(k_el).strip(" 　·")
            if not name:
                continue
            cls = set(li.get("class") or [])
            tone = "xiong" if "xiong" in cls else ("ji" if "ji" in cls else "zhong")
            rows.append((no, name, txt(v_el), tone))
        if not rows:
            continue
        out = [_cap("观察刻度", "各术取法不同 · 只并列对照，到点核对信号，不合成统一日期")]
        for no, name, v, tone in rows:
            out.append(
                f'<div class="xh-yq-row xh-tone-{tone}">'
                f'<span class="xh-yq-no">{esc(no)}</span>'
                f'<b class="xh-yq-name">{esc(name)}</b>'
                f'<p class="xh-yq-v">{esc(v)}</p></div>')
        box = _new(f'<div class="xh-yingqi">{"".join(out)}</div>')
        if box is not None:
            outer.replace_with(box)


_ROLE_SPLIT = re.compile(r"；\s*(分册锚点|原文依据)\s*[：:]")


def _split_role(text):
    """「答…；分册锚点：…；原文依据：…」→ (主句, 锚点, 原文依据)。"""
    parts = list(_ROLE_SPLIT.split(str(text or "")))
    main = parts[0]
    anchor = src = ""
    i = 1
    while i + 1 < len(parts) + 1 and i < len(parts):
        key, val = parts[i], parts[i + 1] if i + 1 < len(parts) else ""
        if key == "分册锚点":
            anchor = val
        elif key == "原文依据":
            src = val
        i += 2
    return main.strip(" ；"), anchor.strip(" ；"), src.strip(" ；")


def _convert_roles(soup):
    """1.3 分工 → xh-role 分工牌（多术）／xh-caliber 口径提示（单条）。"""
    for h3 in soup.find_all("h3"):
        if "分工" not in txt(h3):
            continue
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("h2", "h3"):
            cur, nxt = nxt, nxt.find_next_sibling()
            outer = cur
            inner = cur if "art-ledger" in (cur.get("class") or []) else None
            if inner is None and cur.name == "div":
                inner = cur.select_one(".art-ledger")
            if inner is None:
                continue
            cur = inner
            items = cur.select(".art-li")
            if not items:
                continue
            if len(items) == 1:
                li = items[0]
                k_el, v_el = li.select_one(".art-li-k"), li.select_one(".art-li-v")
                if v_el is None:
                    continue
                title = txt(k_el) if k_el is not None else ""
                # 单条附注按内容给签：分数/口径 → 口径；命理视角 → 命理；其余 → 提示
                if "分数" in title or "口径" in title:
                    tag = "口径"
                elif "命理" in title:
                    tag = "命理"
                else:
                    tag = "提示"
                box = _new(
                    f'<div class="xh-caliber"><span class="xh-cal-k">{tag}</span>'
                    f'<b>{esc(title)}</b><p>{esc(txt(v_el))}</p></div>')
                if box is not None:
                    outer.replace_with(box)
                continue
            cards = []
            for li in items:
                no = txt(li.select_one(".art-li-no"))
                k_el, v_el = li.select_one(".art-li-k"), li.select_one(".art-li-v")
                if k_el is None or v_el is None:
                    continue
                raw = txt(k_el)
                m = re.match(r"^(.+?)（(.+?)）\s*$", raw)
                name, role = (m.group(1), m.group(2)) if m else (raw, "")
                main, anchor, src = _split_role(txt(v_el))
                anchor_html = (f'<div class="xh-role-anchor"><i>锚点</i>{esc(anchor)}</div>'
                               if anchor else "")
                src_html = (f'<blockquote class="xh-role-src"><i>原文</i>{esc(src)}</blockquote>'
                            if src else "")
                cards.append(
                    f'<article class="xh-role-card"><header>'
                    f'<span class="xh-role-no">{esc(no)}</span><b>{esc(name)}</b>'
                    f'<em>{esc(role)}</em></header>'
                    f'<p class="xh-role-main">{esc(main)}</p>{anchor_html}{src_html}</article>')
            if not cards:
                continue
            box = _new(
                f'<div class="xh-role">{_cap("各术分工", "谁答哪一面 · 不越界、不互相代言")}'
                f'<div class="xh-role-grid">{"".join(cards)}</div></div>')
            if box is not None:
                outer.replace_with(box)


def _convert_why(soup):
    """4.4 为什么不是信号冲突 → xh-why 论证账（逐条过闸门，末条为结论）。"""
    for h3 in soup.find_all("h3"):
        if "为什么不是" not in txt(h3):
            continue
        ps = []
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("h2", "h3"):
            if nxt.name == "p":
                ps.append(nxt)
            nxt = nxt.find_next_sibling()
        if len(ps) < 3:
            continue
        items = []
        for i, p in enumerate(ps, 1):
            for lab in p.select(".p-label"):
                lab.extract()
            body = p.decode_contents().strip()
            cls = "xh-why-item"
            if i == 1:
                cls += " is-premise"
            if i == len(ps):
                cls += " is-concl"
            items.append(f'<li class="{cls}"><span class="xh-why-no">{i:02d}</span>'
                         f'<div class="xh-why-v">{body}</div></li>')
        box = _new(f'<div class="xh-why"><ol class="xh-why-list">{"".join(items)}</ol></div>')
        if box is None:
            continue
        ps[0].insert_before(box)
        for p in ps:
            p.decompose()


def polish(soup):
    if soup is None:
        return soup
    try:
        _convert_glossary(soup)
    except Exception:
        pass
    try:
        _convert_overview(soup)
    except Exception:
        pass
    try:
        _convert_cross_table(soup)
    except Exception:
        pass
    # 1.3 分工 / 4.1 对勘 / 4.3 裁定 / 4.4 论证 / 5.1 应期：一律从「表」重绘成「图」
    for fn in (_convert_roles, _convert_duikan, _convert_ruling, _convert_why, _convert_yingqi):
        try:
            fn(soup)
        except Exception:
            pass
    try:
        _tag_fuse_ledger(soup)
    except Exception:
        pass
    try:
        _wrap_summary(soup)
    except Exception:
        pass
    try:
        _mark_action_boards(soup)
    except Exception:
        pass
    try:
        _convert_risk_card(soup)
    except Exception:
        pass
    return soup


# 展卷框 / 章节题牌：必须排在嵌入的源样式（xh-embed-css）之后注入，
# 否则各术源稿自带的 figure.pan-card / 图鉴块 margin（带 !important）会把展卷框撑出灰带。
PAN_LAYOUT_CSS = r"""
/* ===== 章题：沿用 20 术同族牌式（朱印 + 大号章序 + 衬线题 + 副标），
   只统一「章间留白 / 首章上留白 / 章题到首个小节」三处间距 ===== */
body[data-shufa="duoshu"] .page>h2{margin:15mm 0 5.6mm!important}
body[data-shufa="duoshu"] .page>h2:first-of-type{margin-top:9mm!important}
body[data-shufa="duoshu"] .page>h2+h3.source-sub{margin-top:4.4mm!important}
/* ===== 盘卷：一术一卷，单框单线，内部块只留一道发丝分隔 ===== */
body[data-shufa="duoshu"] .xh-pan-scope{
  margin:5mm 0 9mm!important;padding:0!important;border:0!important;
  border-top:1.2pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
  background:none!important;overflow:visible!important;box-shadow:none!important}
body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-head{
  display:grid;grid-template-columns:16mm auto minmax(0,1fr);
  grid-template-rows:auto auto;align-items:baseline;gap:1.6mm 3mm;
  padding:3.6mm 0 2.8mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-pan-no{
  grid-column:1;grid-row:1;font-family:var(--num);font-size:8pt;font-weight:700;
  letter-spacing:.1em;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-pan-name{
  grid-column:2;grid-row:1;font-family:var(--serif);font-size:13.5pt;font-weight:700;
  letter-spacing:.04em;line-height:1.3;color:var(--ink)}
body[data-shufa="duoshu"] .xh-pan-role{
  grid-column:3;grid-row:1;justify-self:end;font-style:normal;font-size:7.4pt;
  letter-spacing:.06em;color:var(--muted);padding-left:3mm;border-left:.5pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-pan-shape{
  grid-column:1 / span 3;grid-row:2;font-size:8pt;line-height:1.75;color:var(--ink2)}
/* 选择器统一带 .page + [data-src]：类级权重 5–7，压过各术源稿
   （body[data-shufa=…] .xh-pan-scope[data-src=…] … 最高 6 级）里的 margin/padding/background!important */
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw{width:100%;min-width:0;padding-top:3.4mm}
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw>*{
  margin:0!important;padding:0!important;border:0!important;
  background-color:transparent!important;box-shadow:none!important;border-radius:0!important}
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw>*+*{
  margin-top:3.4mm!important;padding-top:3.4mm!important;border-top:.5pt solid var(--line)!important}
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw>figure.pan-card{
  margin:0!important;padding:0!important;border:0!important;border-radius:0!important;
  background:transparent!important;box-shadow:none!important;overflow:visible!important;
  max-width:100%!important}
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw>figure.pan-card .pan-cap{
  padding:0 0 2.4mm!important;margin:0!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;background:none!important}
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw>figure.pan-card .pan-foot{
  margin:0!important;padding:2.6mm 0 0!important;border-top:.5pt dotted var(--line2)!important}
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw .mh-cap,
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw .xl-cap,
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw .zr-cap,
body[data-shufa="duoshu"] .page .xh-pan-scope[data-src] .xh-pan-raw .ly-cap{
  margin:0 0 2.2mm!important;padding:0 0 1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body[data-shufa="duoshu"] .xh-pan-hint{
  display:grid;grid-template-columns:14mm minmax(0,1fr);gap:3mm;align-items:baseline;
  margin:0;padding-top:2.8mm;border-top:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-pan-hint i{
  font-style:normal;font-family:var(--serif);font-size:8.6pt;font-weight:700;
  letter-spacing:.1em;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-pan-hint span{font-size:7.8pt;line-height:1.8;color:var(--muted)}
body[data-shufa="duoshu"] .xh-pan-fallback{margin:0;font-size:8.4pt;color:var(--muted)}
/* ===== 章前导语：h2 之后的首段单独成「章引」 ===== */
body[data-shufa="duoshu"] .page>h2 + p.source-p{
  margin:0 0 4mm!important;padding:0 0 0 4mm!important;border-left:2pt solid var(--fox-deep)!important;
  font-family:var(--serif)!important;font-size:9.4pt!important;line-height:1.9!important;color:var(--ink2)!important}
@media (max-width:760px){
 body[data-shufa="duoshu"] .page>h2{
   grid-template-columns:14mm minmax(0,1fr)!important;margin:11mm 0 4mm!important;padding-top:5mm!important}
 body[data-shufa="duoshu"] .page>h2::before{font-size:20pt!important;padding-right:3mm!important}
 body[data-shufa="duoshu"] .page>h2 .h2-t{font-size:15.5pt!important}
 body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-head{
   grid-template-columns:auto minmax(0,1fr);gap:1mm 3mm}
 body[data-shufa="duoshu"] .xh-pan-no{grid-column:1;grid-row:1}
 body[data-shufa="duoshu"] .xh-pan-name{grid-column:2;grid-row:1}
 body[data-shufa="duoshu"] .xh-pan-role{
   grid-column:1 / span 2;grid-row:2;justify-self:start;padding-left:0;border-left:0}
 body[data-shufa="duoshu"] .xh-pan-shape{grid-column:1 / span 2;grid-row:3}
}
"""
