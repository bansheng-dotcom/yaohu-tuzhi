# -*- coding: utf-8 -*-
"""报告通用设计层（Art Layer）：纸本档案语义组件与覆盖兜底。

职责
----
1. 把各术法专属重排之后仍残留的通用结构（裸列表、裸表格）统一转成与
   「卦典藏本」同一套视觉语言的语义组件，保证 20 术都有完整设计覆盖，
   不因底稿章节编号/措辞漂移而降级成默认 `<ul>` / `<table>`；
2. 复用既有 atlas 组件（`at-cert` / `at-actions`）并补齐新组件
   （`art-ledger` / `art-compare` / `art-counter` / `art-callout` / `art-table`），
   全部沿用 --fox / --jade / --cinnabar 与细线档案版式；
3. 提供 `audit()` 覆盖审计：裸列表数、裸表数、Art 组件数、样式是否注入，
   供测试与命令行复核。

主入口：`enrich(soup)`（在 `report_atlas.apply()` 的同一棵 BeautifulSoup 上调用）。
"""
import html
import json
import os
import re
import sys

try:
    from bs4 import BeautifulSoup, NavigableString
except Exception:  # pragma: no cover - 环境缺 bs4 时由 report_atlas 降级
    BeautifulSoup = None
    NavigableString = ()


ART_CSS = r"""
/* ===== Art Layer：通用语义图鉴（纸本档案 · 覆盖兜底） ===== */
/* —— 通用条文卷宗 —— */
.art-block{margin:3mm 0 5.6mm;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);
 background:#fff;break-inside:avoid}
.art-ledger{display:flex;flex-direction:column}
.art-li{display:grid;grid-template-columns:11mm minmax(0,1fr);gap:0 3.4mm;align-items:start;
 padding:3.1mm 0 2.9mm;border-bottom:.5pt solid var(--line)}
.art-li:last-child{border-bottom:0}
.art-li-no{display:flex;align-items:baseline;gap:1.4mm;padding-top:1mm;font-family:var(--num);
 font-size:6.4pt;font-weight:600;letter-spacing:.04em;color:var(--faint);white-space:nowrap}
.art-li-no::before{content:"";width:1.5mm;height:1.5mm;flex:0 0 1.5mm;background:var(--line2);
 transform:translateY(.15mm)}
.art-li.ji .art-li-no::before{background:var(--jade-deep)}
.art-li.xiong .art-li-no::before{background:var(--cinnabar)}
.art-li.fox .art-li-no::before{background:var(--fox-deep)}
.art-li-main{min-width:0}
.art-li-k{display:flex;align-items:baseline;flex-wrap:wrap;gap:.6mm 2mm;margin:0 0 1mm;
 font-family:var(--serif);font-size:10.2pt;font-weight:700;line-height:1.62;color:var(--ink);letter-spacing:.02em}
.art-li-v{margin:0;font-size:8.9pt;line-height:1.86;color:var(--ink2);overflow-wrap:anywhere;
 text-align:justify;text-justify:inter-ideograph}
.art-li-v b,.art-li-v strong{color:var(--ink);font-weight:700}
.art-li-v code{font-family:var(--num);font-size:7.8pt;background:var(--paper-deep);
 padding:.1mm 1mm;color:var(--ink2)}
.art-tag{display:inline-flex;align-items:center;padding:.1mm 1.4mm;border:.5pt solid var(--line2);
 font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.1em;line-height:1.6;
 color:var(--muted);background:#fff;white-space:nowrap;vertical-align:.12em}
.art-tag.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.art-tag.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.art-tag.fox{border-color:var(--fox-deep);color:var(--fox-deep)}

/* —— 确定性标注：复用 at-cert 卡片，补分组清单 —— */
.at-cert .ac-b.art-long{font-family:var(--sans);font-weight:400;font-size:8.7pt;line-height:1.82;
 color:var(--ink2)}
.at-cert.art-cert-3{grid-template-columns:repeat(3,minmax(0,1fr))}
.ato-h{flex-wrap:wrap}
.ato-h b{overflow-wrap:anywhere}
.at-cert .ac-list{margin:1.4mm 0 0;padding:0;list-style:none;border-top:.5pt dotted var(--line2)}
.at-cert .ac-list li{position:relative;margin:0;padding:1.35mm 0 1.35mm 4mm;border-bottom:.5pt dotted var(--line2);
 font-size:8.1pt;line-height:1.76;color:var(--ink2);overflow-wrap:anywhere}
.at-cert .ac-list li:last-child{border-bottom:0}
.at-cert .ac-list li::before{content:"";position:absolute;left:0;top:2.5mm;width:1.3mm;height:1.3mm;
 background:var(--line2)}
.at-cert .ac-item.ok .ac-list li::before{background:var(--jade-deep)}
.at-cert .ac-item.pending .ac-list li::before{background:var(--fox-deep)}
.at-cert .ac-item.doubt .ac-list li::before{background:var(--cinnabar)}
.at-cert .ac-list li b,.at-cert .ac-list li strong{color:var(--ink)}

/* —— 行动清单：复用 at-actions，补趋/避语义边 —— */
.at-actions .ata-item.qu .ata-k{color:var(--jade-deep)}
.at-actions .ata-item.bi .ata-k{color:var(--cinnabar)}
.at-actions .ata-item.qu{border-left:1.6pt solid var(--jade-deep);padding-left:3mm}
.at-actions .ata-item.bi{border-left:1.6pt solid var(--cinnabar);padding-left:3mm}

/* —— 方案比选 / 多说并列 —— */
.art-compare{display:grid;grid-template-columns:repeat(auto-fit,minmax(56mm,1fr));gap:4.4mm 6mm;
 margin:3mm 0 5.6mm}
.art-cmp{display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.8mm;
 border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.art-cmp header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.art-cmp header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;line-height:1.45;
 color:var(--ink);letter-spacing:.02em}
.art-cmp header em{margin-left:auto;flex:0 0 auto;font-style:normal;font-size:6.2pt;font-weight:700;
 letter-spacing:.12em;padding:.2mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.art-cmp.take header em{border-color:var(--fox-deep);color:var(--fox-deep)}
.art-cmp > p,.art-cmp-v{margin:1.8mm 0 0;font-size:8.7pt;line-height:1.82;color:var(--ink2);
 text-align:justify;text-justify:inter-ideograph;overflow-wrap:anywhere}
.art-cmp-v b{color:var(--ink)}

/* —— 反例 / 逆证：朱砂批注式卡 —— */
.art-counter{position:relative;display:grid;grid-template-columns:13mm minmax(0,1fr);gap:0 4.4mm;
 margin:3mm 0 4.6mm;padding:3.4mm 4mm 3.4mm 0;background:#FDF8F5;
 border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);
 border-left:1.6pt solid var(--cinnabar);break-inside:avoid}
.art-counter-seal{display:flex;align-items:center;justify-content:center;align-self:stretch;margin-left:3mm;
 border:1pt solid var(--cinnabar);background:#fff;color:var(--cinnabar);font-family:var(--serif);
 font-size:10pt;font-weight:700;line-height:1.3;text-align:center;letter-spacing:.1em;
 writing-mode:vertical-rl;padding:1.6mm .8mm}
.art-counter-main b{display:block;margin-bottom:1.2mm;font-family:var(--serif);font-size:10.4pt;
 font-weight:700;color:var(--cinnabar);letter-spacing:.04em}
.art-counter-main p,.art-counter-main .art-counter-v{margin:0;font-size:9pt;line-height:1.86;
 color:var(--ink2);text-align:justify;text-justify:inter-ideograph;overflow-wrap:anywhere}
.art-counter-v b{color:var(--ink)}

/* —— 单条提示 / 条件判读 —— */
.art-callout{position:relative;margin:3mm 0 5.6mm;padding:3.4mm 4.4mm 3.4mm 5mm;background:#FCFBF8;
 border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);
 border-left:1.6pt solid var(--fox-deep);break-inside:avoid}
.art-callout.xiong{border-left-color:var(--cinnabar);background:#FDF8F5}
.art-callout.ji{border-left-color:var(--jade-deep);background:#F7FBF9}
.art-callout b.art-callout-k{display:block;margin-bottom:1.2mm;font-family:var(--serif);
 font-size:10.4pt;font-weight:700;color:var(--fox-deep);letter-spacing:.04em}
.art-callout.xiong b.art-callout-k{color:var(--cinnabar)}
.art-callout.ji b.art-callout-k{color:var(--jade-deep)}
.art-callout p{margin:0;font-size:8.9pt;line-height:1.84;color:var(--ink2);
 text-align:justify;text-justify:inter-ideograph}

/* —— 裸表兜底：档案细线表 —— */
.art-matrix-wrap{margin:2.8mm 0 5mm;max-width:100%;overflow-x:auto;
 border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
table.art-table{width:100%;border-collapse:collapse;margin:0;background:transparent;border:0;
 border-radius:0;box-shadow:none;font-size:8.4pt}
table.art-table th,table.art-table td{padding:2.2mm 2.6mm;text-align:left;vertical-align:top;
 border:0;border-bottom:.5pt solid var(--line);line-height:1.75}
table.art-table thead th{background:#F6F3EC;color:var(--ink);font-family:var(--sans);font-size:6.4pt;
 font-weight:700;letter-spacing:.12em;border-bottom:.6pt solid var(--line2)}
table.art-table tbody th{width:24%;background:transparent;color:var(--ink);font-family:var(--serif);
 font-size:9pt;font-weight:700}
table.art-table tr:last-child th,table.art-table tr:last-child td{border-bottom:0}

/* —— 卷目：长报告的统一导读页 —— */
.art-toc{margin:4mm 0 6mm;padding:3.4mm 0 3mm;border-top:1pt solid var(--ink);
 border-bottom:.5pt solid var(--line2);background:#fff;break-inside:avoid}
.art-toc-h{display:flex;align-items:baseline;gap:2.4mm;padding-bottom:2.2mm;border-bottom:.5pt solid var(--line)}
.art-toc-h b{font-family:var(--serif);font-size:11pt;font-weight:700;letter-spacing:.18em;color:var(--ink)}
.art-toc-h span{font-family:var(--num);font-size:6.2pt;letter-spacing:.22em;color:var(--faint)}
.art-toc-h em{margin-left:auto;font-style:normal;font-size:6.4pt;color:var(--muted);letter-spacing:.08em}
.art-toc-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 8mm;
 margin:0;padding:0;list-style:none}
.art-toc-item{border-bottom:.5pt dotted var(--line2)}
.art-toc-item:nth-last-child(-n+2){border-bottom:0}
.art-toc-item a{display:flex;align-items:baseline;gap:2.4mm;padding:1.8mm 0;text-decoration:none;color:inherit}
.art-toc-no{flex:0 0 auto;font-family:var(--num);font-size:6.6pt;font-weight:600;color:var(--fox-deep);letter-spacing:.04em}
.art-toc-t{flex:1 1 auto;min-width:0;font-family:var(--serif);font-size:9.2pt;font-weight:600;line-height:1.55;
 color:var(--ink);letter-spacing:.02em}
.art-toc-item a::after{content:"›";flex:0 0 auto;font-family:var(--serif);font-size:10pt;color:var(--faint);line-height:1}
.art-toc-item a:hover .art-toc-t{color:var(--fox-deep)}

/* —— 卷目标识 —— */
.art-toc-h .art-toc-seal{display:inline-flex;align-items:center;justify-content:center;width:5.6mm;height:5.6mm;
 border:1pt solid var(--fox-deep);color:var(--fox-deep);font-style:normal;font-family:var(--serif);
 font-size:9.2pt;font-weight:700;line-height:1;background:#fff;margin-left:1.4mm}
.art-toc-h .art-toc-name{font-family:var(--serif);font-size:7.6pt;font-weight:600;color:var(--muted);
 letter-spacing:.1em}

/* —— 通用内容块统一收口（覆盖既有补丁层的细节缺陷） —— */
.ly-hero{display:grid;grid-template-columns:minmax(0,1fr) 12mm minmax(0,1fr);align-items:center;gap:0 4mm;
 margin:3mm 0 4.4mm;padding:4mm 0 3.4mm;border-top:1pt solid var(--ink);
 border-bottom:.5pt solid var(--line2);background:#fff}
.ly-hex-panel{display:flex;align-items:center;gap:4mm;min-width:0}
.ly-hex-panel.right{flex-direction:row-reverse;text-align:right}
.ly-hex-glyph{display:flex;flex-direction:column;gap:1.8mm;flex:0 0 auto}
.ly-hex-yao{display:block;width:26mm;max-width:100%;height:2.4mm;background:var(--ink)}
.ly-hex-yao.yin{background:linear-gradient(90deg,var(--ink) 0 43%,transparent 43% 57%,var(--ink) 57% 100%)}
.ly-hex-yao.moving{background:var(--fox-deep)}
.ly-hex-yao.yin.moving{background:linear-gradient(90deg,var(--fox-deep) 0 43%,transparent 43% 57%,var(--fox-deep) 57% 100%)}
.ly-hex-meta{display:flex;flex-direction:column;gap:.8mm;min-width:0}
.ly-hex-meta i{font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.16em;color:var(--muted)}
.ly-hex-meta b{font-family:var(--serif);font-size:16pt;font-weight:700;line-height:1.3;color:var(--ink)}
.ly-hex-meta span{font-size:6.8pt;color:var(--muted);letter-spacing:.04em}
.ly-hex-arrow{display:flex;align-items:center;justify-content:center;font-family:var(--serif);
 font-size:14pt;color:var(--fox-deep)}

body .gloss{display:flex!important;flex-direction:column!important;margin:3mm 0 5.4mm!important;
 padding:0!important;border:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .gl-row{display:grid!important;grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr)!important;
 gap:0!important;padding:0!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .gl-row:last-child{border-bottom:0!important}
body .gl-q{margin:0!important;padding:2.8mm 4mm!important;border:0!important;
 border-right:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:600!important;
 line-height:1.9!important;color:var(--ink)!important}
body .gl-q::before{content:"原句";display:block!important;margin-bottom:1.2mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--fox-deep)!important}
body .gl-a{margin:0!important;padding:2.8mm 4mm!important;border:0!important;
 background:#FCFBF8!important;font-size:9pt!important;line-height:1.9!important;color:var(--ink2)!important}
body .gl-a::before{content:"白话";display:block!important;margin-bottom:1.2mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--jade-deep)!important}
body .gl-row.no-quote{grid-template-columns:1fr!important}
body .gl-row.no-quote .gl-a{border-right:0!important;background:#fff!important}

body .why{margin:2.8mm 0!important;padding-left:4mm!important;border-left:1.4pt solid var(--line2)!important}
body .why > b{display:block!important;margin:0 0 .8mm!important;font-family:var(--serif)!important;
 font-size:10pt!important;line-height:1.6!important;color:var(--ink)!important}
body .why p{margin:0!important;font-size:9pt!important;line-height:1.9!important;color:var(--ink2)!important}
body .why p b,body .why p strong{display:inline!important;margin:0!important;font-family:inherit!important;
 font-size:inherit!important;font-weight:700!important;color:inherit!important}

body .step-row{display:grid!important;grid-template-columns:7mm minmax(0,1fr)!important;gap:2.6mm!important;
 padding:2.2mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
body .step-row:last-child{border-bottom:0!important}
body .step-n{font-family:var(--serif)!important;font-size:10pt!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .step-v > b{display:block!important;margin:0 0 .6mm!important;font-family:var(--serif)!important;
 font-size:9.8pt!important;line-height:1.55!important;color:var(--ink)!important}
body .step-v p{margin:0!important;font-size:9.2pt!important;line-height:1.9!important;color:var(--ink2)!important}
body .step-v p b,body .step-v p strong{display:inline!important;margin:0!important;font-family:inherit!important;
 font-size:inherit!important;font-weight:700!important;color:inherit!important}
body .lead-p span b,body .lead-p p b{display:inline!important;margin:0!important;padding:0!important;
 background:none!important;font-family:inherit!important;font-size:inherit!important;color:inherit!important}

body .verdict-card{margin:3.6mm 0 5.4mm!important;border:0!important;
 border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
 background:#fff!important;box-shadow:none!important;border-radius:0!important;overflow:visible!important}
body .verdict-card .vc-head,body .verdict-card .art-vc-head-mini{display:block!important;
 padding:3mm 3.6mm 2.6mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
 background:#FCFBF8!important}
body .verdict-card .vc-head > span{display:inline-flex!important;align-items:center!important;
 gap:1.4mm!important;margin:0!important;padding:0!important;background:none!important;
 color:var(--fox-deep)!important;font-family:var(--sans)!important;font-size:7pt!important;
 font-weight:700!important;letter-spacing:.16em!important}
body .verdict-card .vc-head > span::before{content:"";width:1.6mm!important;height:1.6mm!important;
 background:var(--fox-deep)!important;opacity:1!important}
body .verdict-card .vc-head .vc-conclusion{display:block!important;margin-top:1.6mm!important;
 font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 line-height:1.9!important;color:var(--ink)!important}
body .verdict-card .vc-body{padding:0 3.6mm!important;background:#fff!important}
body .verdict-card .vc-body > *:last-child{margin-bottom:0!important;padding-bottom:0!important;border-bottom:0!important}
body .verdict-card .vc-body .source-p.point:last-child{margin-bottom:0!important;padding-bottom:0!important;border-bottom:0!important}

/* 五步/五件点：全报告统一为「小标签 + 正文」同款排版 */
body .source-p.point{position:static!important;display:block!important;margin:0!important;
 padding:2.6mm 0!important;border:0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-size:9pt!important;line-height:1.88!important;color:var(--ink2)!important}
body .source-p.point:last-child{border-bottom:0!important}
body .source-p.point .p-label{position:static!important;display:inline-flex!important;
 align-items:baseline!important;width:auto!important;margin:0 1.8mm 0 0!important;
 padding:.1mm 1.6mm!important;border:.5pt solid var(--line2)!important;border-radius:0!important;
 background:#fff!important;font-family:var(--sans)!important;font-size:6.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;
 line-height:1.65!important;vertical-align:.12em!important;white-space:nowrap!important}
body .source-p.point .p-label::before{display:none!important}

body .grade-bar span{font-size:7.2pt!important;padding:1.2mm 0!important;letter-spacing:.02em!important}
/* —— 小字可读性：正文字号下限，避免密集标签小到 9px —— */
body .source-p.point .p-label{font-size:7.2pt!important}
body .vc-head > span,body .vc-head[data-k*="术语"] > span{font-size:7pt!important}
body .def-k{font-size:7.2pt!important}
body .art-toc-no{font-size:7.4pt!important}
body .zwi-tag{font-size:6.8pt!important}
body .zwi-val{font-size:8.2pt!important}
body .atg-item em{font-size:7.6pt!important}
body .yao-mk,body .yao-mk.ji,body .yao-mk.xiong{font-size:7.2pt!important}
body .yao-shen{font-size:8pt!important}
body .yao-pos{font-size:8.6pt!important}
.art-no-forecast{margin:2.4mm 0 4mm!important;padding:3mm 4mm!important;border:0!important;
 border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
 border-left:1.6pt solid var(--fox-deep)!important;background:#FCFBF8!important;
 font-size:9pt!important;line-height:1.86!important;color:var(--ink2)!important}
.art-fallback{margin:2.8mm 0 4.6mm;padding:3.2mm 4mm;border-top:1pt solid var(--ink);
 border-bottom:.5pt solid var(--line2);background:#fff}
.extra-sec{margin:2.8mm 0 5mm;padding:3.2mm 4mm;border-top:1pt solid var(--ink);
 border-bottom:.5pt solid var(--line2);background:#fff;font-size:9.2pt;line-height:1.9;color:var(--ink2)}

@media screen and (min-width:641px) and (max-width:900px){
 body .mx-row{grid-template-columns:32mm minmax(0,1fr) 26mm!important;gap:3mm!important;align-items:baseline!important}
 body .mx-val{justify-self:end!important;text-align:right!important;font-size:8.6pt!important}
 body .mx-row .mx-fact{font-size:8.6pt!important}
 body .atg-item{grid-template-columns:22mm minmax(0,1fr) 44mm!important;gap:4mm!important}
 body .atg-item em{border-left:.5pt solid var(--line)!important;padding-left:3mm!important;
  border-top:0!important;padding-top:0!important}
 body .ly-fives{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body .ly-hero{grid-template-columns:minmax(0,1fr) 10mm minmax(0,1fr)!important;gap:0 2.6mm!important}
}
@media screen and (max-width:640px){
 body .atg-item{grid-template-columns:1fr!important;gap:.8mm!important}
 body .atg-item em{border-left:0!important;padding-left:0!important;border-top:.5pt dotted var(--line2)!important;padding-top:.8mm!important}
 body .ly-fives{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .ly-hero{grid-template-columns:1fr!important;gap:2.6mm!important}
 body .ly-hex-panel.right{flex-direction:row!important;text-align:left!important}
 body .ly-hex-arrow{transform:rotate(90deg);padding:1mm 0}
 body .mx-row{grid-template-columns:1fr!important;gap:.8mm!important}
 body .mx-val{justify-self:start!important;text-align:left!important}
 body .grade-bar span{font-size:6.8pt!important}
}

/* —— 重点界面精修：经引 / 卦爻谱 / 四位盘 / 九宫 / 对照表 / 候选卡 / 定义清单 / 评分条 —— */
/* 经引 / 边注：按语义分流，全报告统一两种版式 */
body blockquote.quote.art-quote{position:relative!important;margin:3.6mm 0 5.2mm!important;
 padding:3.8mm 5.4mm 3.6mm 9.2mm!important;border:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;background:#FCFBF8!important;box-shadow:none!important;
 border-radius:0!important;font-family:var(--serif)!important;font-size:10pt!important;
 line-height:2!important;color:var(--ink)!important}
body blockquote.quote.art-quote::before{content:"引";position:absolute;left:0;top:3.8mm;
 display:flex;align-items:center;justify-content:center;width:6.4mm;height:6.4mm;
 border:1pt solid var(--fox-deep);background:#fff;color:var(--fox-deep);
 font-family:var(--serif);font-size:9.6pt;font-weight:700;line-height:1}
body blockquote.quote.art-quote cite{display:block;margin-top:2mm!important;padding-top:1.6mm;
 border-top:.5pt dotted var(--line2);text-align:right;font-family:var(--sans)!important;
 font-size:7.4pt!important;color:var(--muted)!important}
body blockquote.quote.art-note-line,body aside.art-note-line{display:block!important;
 position:relative!important;margin:2.8mm 0 4.4mm!important;padding:2.8mm 4mm 2.8mm 5.2mm!important;
 border:0!important;border-top:.5pt solid var(--line2)!important;
 border-bottom:.5pt solid var(--line2)!important;background:#FCFBF8!important;box-shadow:none!important;
 border-radius:0!important;font-family:var(--sans)!important;font-size:9pt!important;
 font-weight:400!important;line-height:1.86!important;color:var(--ink2)!important}
body blockquote.quote.art-note-line::before,body aside.art-note-line::before{content:""!important;
 position:absolute!important;left:0!important;top:3.6mm!important;width:1.6mm!important;
 height:1.6mm!important;background:var(--fox-deep)!important}
body blockquote.quote.art-note-line b,body aside.art-note-line b{color:var(--ink)!important;font-weight:700!important}

/* 六爻卦爻谱 */
body figure.pan-card.chart-yao{margin:3.4mm 0 5.4mm!important;border:0!important;
 border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
 background:#fff!important;box-shadow:none!important;border-radius:0!important}
body figure.pan-card.chart-yao .pan-cap{padding:3mm 0 2.4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.05em!important}
body figure.pan-card.chart-yao .pan-cap::before{content:"";display:inline-block;
 width:2mm;height:2mm;margin-right:2.4mm;background:var(--fox-deep);vertical-align:.05em}
body .yao-chart{display:flex!important;flex-direction:column!important;gap:0!important;
 margin:0!important;padding:0!important;border:0!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .yao-head{display:grid!important;grid-template-columns:13mm 32mm minmax(0,1fr) 17mm 26mm!important;
 gap:3mm!important;align-items:center!important;padding:1.8mm 3mm!important;
 border-bottom:.5pt solid var(--line2)!important;background:var(--paper-deep)!important;
 font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--muted)!important}
body .yao-head span:last-child{text-align:right}
body .yao-row{display:grid!important;grid-template-columns:13mm 32mm minmax(0,1fr) 17mm 26mm!important;
 gap:3mm!important;align-items:center!important;padding:2.6mm 3mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important}
body .yao-row:last-child{border-bottom:0!important}
body .yao-row.shiy{background:#FCFAF5!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .yao-row.ying{background:#F8FBF9!important;box-shadow:inset 2.2pt 0 0 var(--jade-deep)!important}
body .yao-row.shiy .yao-pos{color:var(--fox-deep)!important}
body .yao-row.ying .yao-pos{color:var(--jade-deep)!important}
body .yao-pos{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 color:var(--muted)!important;letter-spacing:.08em!important}
body .yao-glyph{display:flex!important;align-items:center!important;justify-content:center!important;
 gap:2.6mm!important;height:6mm!important}
body .yao-glyph i{display:block!important;height:2.8mm!important;border-radius:.4mm!important;
 background:var(--ink)!important}
body .yao-glyph.solid i{flex:1 1 0!important}
body .yao-glyph.broken i{flex:0 0 38%!important}
body .yao-lq{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.02em}
body .yao-shen{font-family:var(--sans)!important;font-size:8pt!important;font-weight:600!important;
 color:var(--muted)!important;letter-spacing:.04em}
body .yao-mks{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;justify-content:flex-end!important}
body .yao-mk{display:inline-flex!important;align-items:center!important;padding:.3mm 1.6mm!important;
 border:.5pt solid var(--line2)!important;background:#fff!important;font-family:var(--sans)!important;
 font-size:7.2pt!important;font-weight:700!important;color:var(--muted)!important;line-height:1.5!important;white-space:nowrap}
body .yao-mk.xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}

/* 评分条 */
body .sb-list{display:flex!important;flex-direction:column!important;gap:0!important;
 margin:3mm 0 5.2mm!important;padding:0!important;border:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .sb-list .sb-row.total{display:grid!important;grid-template-columns:27mm minmax(0,1fr) 20mm 18mm!important;
 align-items:center!important;gap:3.4mm!important;padding:2.6mm 0!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;border-radius:0!important;box-shadow:none!important}
body .sb-list .sb-row.total:last-child{border-bottom:0!important}
body .sb-list .sb-row.total .sb-name{font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:700!important;color:var(--ink)!important}
body .sb-list .sb-row.total .sb-num{font-family:var(--num)!important;font-size:7.4pt!important;
 color:var(--muted)!important;text-align:right!important;white-space:nowrap}
body .sb-list .sb-row.total .sb-num::before{content:"满分 ";font-family:var(--sans);font-size:6.4pt;
 letter-spacing:.08em;color:var(--faint)}
body .sb-list .sb-row.total p{display:block!important;margin:0!important;padding:0!important;
 text-align:right!important;white-space:nowrap}
body .sb-list .sb-row.total p::before{content:"得分 ";font-family:var(--sans);font-size:6.4pt;
 letter-spacing:.08em;color:var(--faint)}
body .sb-list .sb-row.total p b{font-family:var(--serif)!important;font-size:12pt!important;
 font-weight:700!important;color:var(--ink)!important}
body .art-sb-track{display:block!important;height:2mm!important;background:#F0ECE4!important;overflow:hidden!important}
body .art-sb-track i{display:block!important;height:100%!important;
 background:linear-gradient(90deg,var(--fox),var(--fox-deep))!important}

/* 金口诀四位盘 */
body .pn-four .f4-col{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 padding:0!important;margin:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .pn-four .f4-row{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:1.4mm!important;padding:4.2mm 2mm 4mm!important;border:0!important;
 border-right:.5pt solid var(--line)!important;background:#fff!important}
body .pn-four .f4-row:last-child{border-right:0!important}
body .pn-four .f4-row:nth-child(3){background:#FCFAF5!important}
body .pn-four .f4-k{font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 letter-spacing:.18em!important;color:var(--muted)!important}
body .pn-four .f4-v{font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;
 line-height:1.2!important;color:var(--ink)!important}
body .pn-four .f4-m{font-size:7.4pt!important;line-height:1.6!important;color:var(--muted)!important;text-align:center}
body .pn-jinkou .jk-notes{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0 7mm!important;margin:0!important;padding:2.6mm 4mm 3mm!important;border:0!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .pn-jinkou .jk-note{font-family:var(--sans)!important;font-size:8pt!important;line-height:1.75!important;
 color:var(--ink2)!important;padding:1.2mm 0!important;border-bottom:.5pt dotted var(--line2)!important}

/* 盘脚注 / 九宫盘 */
body figure.pan-card .pan-foot{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1.6mm 6mm!important;padding:3mm 4mm!important;border:0!important;
 border-top:.5pt solid var(--line2)!important;background:#FCFBF8!important}
body figure.pan-card .pan-foot span{display:block!important;position:relative!important;
 padding:0 0 0 3.4mm!important;border:0!important;border-radius:0!important;background:transparent!important;
 font-size:7.6pt!important;line-height:1.7!important;color:var(--muted)!important}
body figure.pan-card .pan-foot span::before{content:""!important;position:absolute!important;left:0!important;
 top:1.5mm!important;width:1.3mm!important;height:1.3mm!important;background:var(--fox-deep)!important;
 opacity:.65!important;margin:0!important;border:0!important}
body figure.pan-card .pan-foot span+span::before{content:""!important;border:0!important;margin:0!important}

body .palace-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1.4mm!important;padding:3mm!important;background:var(--paper-deep)!important;border:0!important;border-radius:0!important}
body .palace-grid .palace{position:relative!important;display:flex!important;flex-direction:column!important;
 justify-content:center!important;gap:.8mm!important;min-height:26mm!important;
 padding:3.4mm 3.6mm 3.2mm 4.2mm!important;background:#fff!important;border:0!important;
 border-radius:0!important;box-shadow:none!important}
body .palace-grid .palace::before{content:"";position:absolute;left:0;top:0;bottom:0;width:1.6pt;background:var(--line2)}
body .palace-grid .palace.ji::before{background:var(--jade-deep)}
body .palace-grid .palace.xiong::before{background:var(--cinnabar)}
body .palace-grid .palace .p-name{font-family:var(--sans)!important;font-size:6.8pt!important;
 font-weight:700!important;letter-spacing:.16em!important;color:var(--muted)!important}
body .palace-grid .palace .p-x{font-family:var(--serif)!important;font-size:11pt!important;
 font-weight:700!important;line-height:1.5!important;color:var(--ink)!important;margin:0!important}
body .palace-grid .palace .p-x.tone.ji{color:var(--jade-deep)!important}
body .palace-grid .palace .p-x.tone.xiong{color:var(--cinnabar)!important}
body .palace-grid .palace .p-x.tone.blue{color:#2F5F9E!important}

/* 合婚对照表 */
body .pn-compare .cp-tbl{width:100%!important;border-collapse:collapse!important;margin:0!important;font-size:9pt!important}
body .pn-compare .cp-tbl thead th{padding:2.4mm 3.4mm!important;border:0!important;
 border-bottom:1pt solid var(--ink)!important;background:var(--paper-deep)!important;
 font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;letter-spacing:.08em!important}
body .pn-compare .cp-tbl thead th:nth-child(2){color:var(--fox-deep)!important}
body .pn-compare .cp-tbl thead th:nth-child(3){color:var(--jade-deep)!important}
body .pn-compare .cp-tbl tbody th{width:22mm!important;padding:2.4mm 3.4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:transparent!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;
 color:var(--muted)!important;letter-spacing:.06em!important}
body .pn-compare .cp-tbl tbody td{padding:2.4mm 3.4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;border-left:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;color:var(--ink)!important;line-height:1.6!important}
body .pn-compare .cp-tbl tbody td.same{color:var(--fox-deep)!important;font-weight:600!important}
body .pn-compare .cp-tbl tbody tr:nth-child(even){background:#FCFBF8!important}
body .pn-compare .cp-tbl tr.cp-total td{padding:2.8mm 3.4mm!important;border-bottom:0!important;
 background:var(--fox-soft)!important;font-weight:700!important;text-align:center!important}

/* 射覆候选卡 */
body .sf-cands{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:5mm 6mm!important;margin:3mm 0 5.6mm!important}
body .sf-cand{display:flex!important;flex-direction:column!important;padding:3.4mm 0 3mm!important;
 border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .sf-cand.top{border-top-color:var(--fox-deep)!important}
body .sf-cand.good{border-top-color:var(--jade-deep)!important}
body .sf-cand.blind{border-top-color:var(--cinnabar)!important}
body .sf-cand header{gap:2.4mm!important;align-items:center!important;padding-bottom:1.6mm!important;
 border-bottom:.5pt solid var(--line)!important}
body .sf-cand-id{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:7.6mm!important;height:7.6mm!important;flex:0 0 7.6mm!important;border:1pt solid var(--fox-deep)!important;
 font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;background:#fff!important;line-height:1!important}
body .sf-cand header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 line-height:1.45!important;color:var(--ink)!important}
body .sf-cand-sub{margin:1.4mm 0 0!important;font-size:8.4pt!important;line-height:1.72!important;color:var(--muted)!important}
body .sf-cand-rows{grid-template-columns:1fr 1fr!important;gap:0 7mm!important;margin-top:1mm}
body .sf-cr{padding:1.5mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
body .sf-cr > i{font-family:var(--sans)!important;font-size:6.4pt!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .sf-cr-v b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 line-height:1.6!important;color:var(--ink)!important}
body .sf-cr-v span{font-size:7.4pt!important;line-height:1.65!important;color:var(--muted)!important}

/* 定义清单：双列纸本条目 */
body .def-list{display:flex!important;flex-direction:column!important;gap:0!important;
 margin:2.8mm 0 5mm!important;padding:0!important;border:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;border-radius:0!important;background:#fff!important;overflow:visible!important}
body .def-row,body .def-list.bound .def-row{display:grid!important;grid-template-columns:34mm minmax(0,1fr)!important;
 gap:4mm!important;align-items:start!important;margin:0!important;padding:2.8mm 0!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;border-left:0!important;border-radius:0!important;
 background:#fff!important;box-shadow:none!important}
body .def-row:nth-child(even),body .def-list.bound .def-row:nth-child(even){background:#FCFBF8!important}
body .def-row:last-child,body .def-list.bound .def-row:last-child{border-bottom:0!important}
body .def-row .def-k,body .def-list.bound .def-k{display:block!important;min-width:0!important;
 margin:0!important;padding:0!important;background:none!important;border:0!important;
 color:var(--muted)!important;font-family:var(--sans)!important;font-size:6.8pt!important;
 font-weight:700!important;letter-spacing:.12em!important;line-height:1.8!important;white-space:normal!important}
body .def-row .def-v{padding:0!important;font-size:9pt!important;line-height:1.86!important;
 color:var(--ink2)!important;overflow-wrap:anywhere}
body .def-list.bound .def-k{color:var(--cinnabar)!important}
body .def-row:has(.def-k.dot){grid-template-columns:6mm minmax(0,1fr)!important;gap:1.8mm!important;
 padding-left:4mm!important;background:#fff!important}
body .def-k.dot{min-width:0!important;font-size:9pt!important;color:var(--fox-deep)!important}

@media screen and (max-width:640px){
 body .yao-head{display:none!important}
 body .yao-row{grid-template-columns:10mm 24mm minmax(0,1fr) auto!important;gap:1.6mm 2mm!important;padding:2.2mm 2mm!important}
 body .yao-mks{grid-column:1/-1;justify-content:flex-start;padding-left:12mm}
 body .gl-row{grid-template-columns:1fr!important}
 body .gl-q{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .sb-list .sb-row.total{grid-template-columns:24mm minmax(0,1fr) 16mm 16mm!important;gap:2mm!important}
 body .pn-four .f4-col{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .pn-four .f4-row:nth-child(2){border-right:0!important}
 body .pn-four .f4-row:nth-child(-n+2){border-bottom:.5pt solid var(--line)!important}
 body .pn-jinkou .jk-notes{grid-template-columns:1fr!important}
 body .def-row,body .def-list.bound .def-row{grid-template-columns:1fr!important;gap:1mm!important}
 body .sf-cands{grid-template-columns:1fr!important}
}

/* 判断矩阵：统一三列数据表 */
body .mx-list{display:flex!important;flex-direction:column!important;gap:0!important;
 margin:3mm 0 5.2mm!important;padding:0!important;border:0!important;
 border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .mx-list .art-mx-head{display:grid!important;grid-template-columns:36mm minmax(0,1fr) 34mm!important;
 gap:0 5mm!important;align-items:center!important;padding:2mm 3mm!important;
 border-bottom:.5pt solid var(--line2)!important;background:var(--paper-deep)!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--muted)!important}
body .mx-list .art-mx-head span:last-child{text-align:right}
body .mx-list .mx-row{display:grid!important;grid-template-columns:36mm minmax(0,1fr) 34mm!important;
 gap:0 5mm!important;align-items:baseline!important;padding:2.6mm 3mm!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important;border-radius:0!important}
body .mx-list .mx-row:nth-child(even){background:#FCFBF8!important}
body .mx-list .mx-row:last-child{border-bottom:0!important}
body .mx-list .mx-item{font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:700!important;color:var(--ink)!important}
body .mx-list .mx-fact{font-size:8.8pt!important;line-height:1.78!important;color:var(--ink2)!important}
body .mx-list .mx-val{justify-self:end!important;display:inline-flex!important;align-items:center!important;
 padding:.4mm 2.2mm!important;border:.5pt solid currentColor!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;
 line-height:1.6!important;white-space:nowrap!important}
body .mx-list .mx-val.bad,body .mx-list .mx-val.xiong{color:var(--cinnabar)!important;background:#FDF4F2!important}
body .mx-list .mx-val.good,body .mx-list .mx-val.ji{color:var(--jade-deep)!important;background:#F4FAF7!important}
body .mx-list .mx-val.flat{color:var(--muted)!important;background:#FCFBF8!important}
body .mx-list .mx-row.key{background:#FDF8F3!important}
body .mx-list .mx-row.key .mx-item{color:var(--fox-deep)!important}
@media screen and (max-width:640px){
 body .mx-list .art-mx-head{display:none!important}
 body .mx-list .mx-row{grid-template-columns:1fr!important;gap:.8mm!important}
 body .mx-list .mx-val{justify-self:start!important}
}

/* —— 补齐既有结构缺样式（只补缺省，不覆盖既有精修） —— */
.zwi-group{display:block}
.bz-fact-v{margin:0;font-family:var(--serif);font-size:10.4pt;font-weight:700;line-height:1.5;color:var(--ink)}
.tw-wrap{display:block}
blockquote.quote.md-quote{margin:2.6mm 0 4mm;padding:3mm 5mm;font-size:9.8pt;line-height:1.92}
blockquote.quote.md-quote:empty{display:none}
@media print{.art-block,.art-counter,.art-callout,.art-cmp,.art-matrix-wrap,.art-toc{break-inside:avoid}}
@media screen and (max-width:760px){
 .art-block,.art-callout,.art-compare,.art-counter{border-top:1pt solid var(--ink);margin:2.4mm 0 4mm}
 .art-li{grid-template-columns:8mm minmax(0,1fr);gap:0 2.4mm;padding:2.6mm 0}
 .art-counter{grid-template-columns:10mm minmax(0,1fr);gap:0 3mm;padding:2.8mm 3mm 2.8mm 0}
 .art-counter-seal{font-size:8.6pt;margin-left:2.4mm}
 .art-compare{grid-template-columns:1fr;gap:3.6mm}
 .art-li-v,.art-cmp > p,.art-counter-main p,.art-callout p{font-size:8.6pt}
 .art-actions .ata-item.qu,.art-actions .ata-item.bi{padding-left:2.4mm}
 .at-cert.art-cert-3{grid-template-columns:1fr}
 .art-toc-list{grid-template-columns:1fr}
 .art-toc-item:nth-last-child(-n+2){border-bottom:.5pt dotted var(--line2)}
 .art-toc-item:last-child{border-bottom:0}
}

/* ===== v1.5 视觉统一：语义配色 + 六爻卦谱（Art 层最后生效，20 术共用） ===== */
/* 纸本四色令牌：狐橙 / 青玉 / 朱砂 / 赭石 + 中性墨纸 */
body{--ochre:#8E6220;--ochre-soft:#F8F0DF;--jade-wash:#EAF5EF;
 --fox-wash:#FBEEE1;--cin-wash:#FBEDE9;--ink-wash:#F3EFE6}

/* —— 标签胶囊：同一套语义 → 同一套配色（不随报告/底稿漂移） —— */
body .source-p.point{--lpc:var(--fox-deep);--lps:var(--fox-wash)}
body .source-p.point[data-k*="白话"],body .source-p.point[data-k*="释义"],
body .source-p.point[data-k*="通俗"],body .source-p.point[data-k*="翻译"],
body .source-p.point[data-k*="一句话定性"]{--lpc:var(--jade-deep);--lps:var(--jade-wash)}
body .source-p.point[data-k*="套到"],body .source-p.point[data-k*="落到"],
body .source-p.point[data-k*="本盘"],body .source-p.point[data-k*="本卦"],
body .source-p.point[data-k*="本命"],body .source-p.point[data-k*="你身上"],
body .source-p.point[data-k*="转折"]{--lpc:var(--ochre);--lps:var(--ochre-soft)}
body .source-p.point[data-k*="反例"],body .source-p.point[data-k*="分歧"],
body .source-p.point[data-k*="错"],body .source-p.point[data-k*="边界"],
body .source-p.point[data-k*="注意"],body .source-p.point[data-k*="提醒"],
body .source-p.point[data-k*="风险"],body .source-p.point[data-k*="存疑"],
body .source-p.point[data-k*="禁忌"]{--lpc:var(--cinnabar);--lps:var(--cin-wash)}
body .source-p.point[data-k*="原文"],body .source-p.point[data-k*="证据"],
body .source-p.point[data-k*="依据"],body .source-p.point[data-k*="读法"],
body .source-p.point[data-k*="出处"]{--lpc:var(--ink2);--lps:var(--ink-wash)}

body .source-p.point .p-label{position:static!important;display:inline-flex!important;
 align-items:center!important;gap:1.3mm!important;width:auto!important;margin:0 2.2mm 0 0!important;
 padding:.4mm 2mm!important;border:0!important;border-radius:0!important;
 background:var(--lps)!important;color:var(--lpc)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;line-height:1.7!important;vertical-align:.12em!important;
 white-space:nowrap!important}
body .source-p.point .p-label::before{content:""!important;display:block!important;
 width:1.3mm!important;height:1.3mm!important;background:var(--lpc)!important;
 border-radius:0!important;margin:0!important}

/* —— 导语段：与标签胶囊同一套暖纸底，标题着色 —— */
body .lead-p{margin:3mm 0 5mm!important;padding:3.2mm 3.8mm 3.2mm 4.4mm!important;
 border:0!important;border-left:1.8pt solid var(--fox-deep)!important;
 border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line2)!important;
 background:#FCF8F2!important;box-shadow:none!important;border-radius:0!important}
body .lead-p > b{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;
 margin:0 2mm 1.4mm 0!important;padding:0!important;background:none!important;border:0!important;
 font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 letter-spacing:.02em!important;line-height:1.55!important;color:#8A4A15!important}
body .lead-p > b::before{content:""!important;display:block!important;width:1.7mm!important;
 height:1.7mm!important;background:var(--fox-deep)!important;border-radius:0!important;margin:0!important}
body .lead-p span{display:inline!important;font-size:9.4pt!important;line-height:1.95!important;
 color:var(--ink2)!important}
body .lead-p span b{display:inline!important;margin:0!important;padding:0!important;
 background:none!important;font-family:inherit!important;font-size:inherit!important;
 font-weight:700!important;color:#8A4A15!important}
body .lead-p span b::before{display:none!important}

/* —— 经引：透明纸底 + 顶墨线 + 实心朱橙引章（不再用色块垫底） —— */
body blockquote.quote.art-quote{background:transparent!important;
 padding:3.8mm 4mm 3.4mm 11mm!important;border-radius:0!important;
 border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
 border-left:0!important;border-right:0!important;
 font-size:10.2pt!important;line-height:2.02!important;color:var(--ink)!important}
body blockquote.quote.art-quote::before{content:"引"!important;left:0!important;top:3.8mm!important;
 width:7.2mm!important;height:7.2mm!important;border:0!important;
 background:var(--fox-deep)!important;color:#fff!important;
 font-size:10pt!important;letter-spacing:0!important}
body blockquote.quote.art-note-line,body aside.art-note-line{background:transparent!important;
 border-left:1.4pt solid var(--fox-deep)!important;padding-left:5.4mm!important}

/* —— 定义清单：标签改成小方章，正文保持档案细线 —— */
body .def-row .def-k,body .def-list.bound .def-k{display:inline-block!important;
 justify-self:end!important;padding:.4mm 1.8mm!important;background:var(--ink-wash)!important;
 color:var(--fox-deep)!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;line-height:1.7!important;
 white-space:nowrap!important}
body .def-list.bound .def-row .def-k{background:var(--cin-wash)!important;color:var(--cinnabar)!important}

/* —— 六爻卦谱：六爻并作一张图（左卦柱连续、右数据细线） —— */
body figure.pan-card.chart-yao .yao-chart{display:grid!important;
 grid-template-columns:11mm 26mm minmax(0,1fr) 15mm 27mm!important;
 column-gap:0!important;row-gap:0!important;margin:0!important;padding:0!important;
 border:0!important;background:#fff!important;border-bottom:.5pt solid var(--line2)!important}
body figure.pan-card.chart-yao .yao-head{grid-column:1/-1!important;display:grid!important;
 grid-template-columns:11mm 26mm minmax(0,1fr) 15mm 27mm!important;
 column-gap:0!important;margin:0!important;padding:0!important;border:0!important;background:transparent!important}
body figure.pan-card.chart-yao .yao-head span{padding:1.9mm 2.4mm!important;
 background:var(--paper-deep)!important;border-bottom:.5pt solid var(--line2)!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--muted)!important}
body figure.pan-card.chart-yao .yao-head span:first-child{text-align:left!important;padding-left:3mm!important}
body figure.pan-card.chart-yao .yao-head span:last-child{text-align:right!important}
body figure.pan-card.chart-yao .yao-row{display:contents!important;margin:0!important;padding:0!important;
 border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important}
body figure.pan-card.chart-yao .yao-row > span{display:flex!important;align-items:center!important;
 min-width:0!important;padding:2mm 2.4mm!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important}
body figure.pan-card.chart-yao .yao-row:last-child > span{border-bottom:0!important}
/* 左卦柱：无横线、连续升降，像一枚竖排卦画 */
body figure.pan-card.chart-yao .yao-row .yao-pos,
body figure.pan-card.chart-yao .yao-row .yao-glyph{background:#FBFAF5!important;
 border-bottom:0!important}
body figure.pan-card.chart-yao .yao-row .yao-pos{justify-content:flex-start!important;
 padding:0 2mm 0 3mm!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:700!important;color:var(--muted)!important;letter-spacing:.02em!important;white-space:nowrap!important}
body figure.pan-card.chart-yao .yao-row .yao-glyph{height:auto!important;align-self:stretch!important;
 justify-content:flex-start!important;gap:3mm!important;padding:0 2.4mm 0 0!important;
 border-right:.5pt solid var(--line)!important}
body figure.pan-card.chart-yao .yao-glyph i{height:2.4mm!important;border-radius:0!important;
 background:var(--ink)!important}
body figure.pan-card.chart-yao .yao-glyph.solid i{flex:1 1 0!important}
body figure.pan-card.chart-yao .yao-glyph.broken i{flex:1 1 0!important}
/* 世 / 应：只在爻位旁点一枚小方印，不做整行色块 */
body figure.pan-card.chart-yao .yao-row.shiy .yao-pos{color:var(--fox-deep)!important}
body figure.pan-card.chart-yao .yao-row.ying .yao-pos{color:var(--jade-deep)!important}
body figure.pan-card.chart-yao .yao-row.shiy .yao-pos::after,
body figure.pan-card.chart-yao .yao-row.ying .yao-pos::after{content:""!important;display:inline-block!important;
 width:1.2mm!important;height:1.2mm!important;margin-left:1.5mm!important;
 background:var(--fox-deep)!important}
body figure.pan-card.chart-yao .yao-row.ying .yao-pos::after{background:var(--jade-deep)!important}
body figure.pan-card.chart-yao .yao-lq{font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:700!important;color:var(--ink)!important;letter-spacing:.02em!important}
body figure.pan-card.chart-yao .yao-shen{font-family:var(--serif)!important;font-size:8.4pt!important;
 color:var(--muted)!important;letter-spacing:.04em!important}
body figure.pan-card.chart-yao .yao-mks{justify-content:flex-end!important;gap:1.2mm!important}
body figure.pan-card.chart-yao .yao-mk{display:inline-flex!important;align-items:center!important;
 padding:.3mm 1.8mm!important;border:0!important;border-radius:0!important;
 background:var(--ink-wash)!important;color:var(--ink2)!important;
 font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:700!important;
 line-height:1.6!important;white-space:nowrap!important}
body figure.pan-card.chart-yao .yao-mk.shi{background:var(--fox-deep)!important;color:#fff!important}
body figure.pan-card.chart-yao .yao-mk.ying{background:var(--jade-deep)!important;color:#fff!important}
body figure.pan-card.chart-yao .yao-mk.xiong{background:var(--cin-wash)!important;color:#B0412F!important}
body figure.pan-card.chart-yao .yao-mk.ji{background:var(--jade-wash)!important;color:var(--jade-deep)!important}
@media screen and (max-width:640px){
 body figure.pan-card.chart-yao .yao-chart,
 body figure.pan-card.chart-yao .yao-head{grid-template-columns:9mm 18mm minmax(0,1fr) 24mm!important}
 body figure.pan-card.chart-yao .yao-head{display:none!important}
 body figure.pan-card.chart-yao .yao-row > span{padding:1.5mm 1.4mm!important}
 body figure.pan-card.chart-yao .yao-row .yao-shen{display:none!important}
 body figure.pan-card.chart-yao .yao-row .yao-glyph{gap:2.4mm!important;padding:0 1.4mm!important}
 body figure.pan-card.chart-yao .yao-glyph i{height:2.8mm!important}
}

/* —— 后事观察刻度时间轴：20 术共用，按列数均分、不左堆 —— */
body .zw-future{border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
 background:#fff!important;padding:0!important}
body .zwf-grid{display:flex!important;flex-wrap:nowrap!important;gap:0!important;
 position:relative!important;padding:0!important;background:transparent!important}
body .zwf-grid::before{display:none!important}
body .zwf-col{flex:1 1 0!important;min-width:0!important;display:flex!important;flex-direction:column!important;
 padding:2.8mm 2.6mm 3mm!important;border-right:.5pt solid var(--line)!important;background:transparent!important}
body .zwf-col:last-child{border-right:0!important}
body .zwf-col:nth-child(even){background:#FCFBF8!important}
body .zwf-year{display:flex!important;align-items:baseline!important;gap:1.6mm!important;
 padding:0 0 1.4mm!important;margin:0 0 1.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .zwf-year::before{display:none!important}
body .zwf-year b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.1!important}
body .zwf-year span{margin-left:auto!important;font-family:var(--num)!important;font-size:6.4pt!important;
 font-weight:600!important;letter-spacing:.1em!important;color:var(--muted)!important}
body .zwf-palace{display:block!important;margin:0 0 1.4mm!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;letter-spacing:.02em!important;line-height:1.4!important}
body .zwf-col p{margin:0!important;font-size:7.9pt!important;line-height:1.82!important;color:var(--ink2)!important}
body .zwf-m{display:block!important;margin:0 0 .7mm!important}
body .zwf-m i{font-style:normal!important;display:inline-block!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important;
 margin-right:1mm!important}
body .zwf-m b{color:var(--ink)!important;font-weight:700!important}
@media screen and (max-width:760px){
 body .zwf-grid{flex-direction:column!important}
 body .zwf-col{border-right:0!important;border-bottom:.5pt solid var(--line)!important;padding:2.6mm 0 2.8mm!important}
 body .zwf-col:last-child{border-bottom:0!important}
 body .zwf-col:nth-child(even){background:transparent!important}
}
"""

# 底稿各节由术法专属重排负责；Art 层只处理这些容器之外的裸露结构。
_KEEP_EXACT = {
    "notice", "feature-group", "reasoning-panel", "summary-grid", "score-grid",
    "meta-grid", "natal-chart", "luck-block", "chain-flow", "extra-sec",
    "vc-body", "card", "win", "step", "final-verdict", "hl", "buy-ok",
    "intro", "trace", "source-data", "tbl-cap", "art-block", "art-compare",
    "art-counter", "art-callout", "at-actions", "at-cert", "at-options",
    "at-gloss", "at-stages", "at-bands",
}
_KEEP_PREFIX = (
    "tab", "chart-", "pn-", "pan-", "tb-", "imp-", "ly-", "mh-", "xl-", "lj-",
    "qm-", "bz-", "qz-", "jk-", "zr-", "fs-", "tz-", "ty-", "hh-", "sf-", "sw-",
    "cz-", "xs-", "tw-", "qt-", "zw-", "art-", "at-", "source-data",
)

_CERT_LEAD_RE = re.compile(r"^\s*(确定|不确定|矛盾)")
_TIER_UPPER = re.compile(r"(为什么不是上一档|为什么不是「|不是上一档|差在|短板|只差|不到|不足)")
_TIER_FLOOR = re.compile(r"(为什么不是下一档|不是下一档|兜底|托底|加分|守住|保住|不至于)")
_TIER_SCORE = re.compile(r"(逐项打分|怎么凑出来|分数构成|算分)")


def _esc(s):
    return html.escape(str(s or ""), quote=False)


_LEAD_DECOR_RE = re.compile(r"^[\s\u2705\u26a0\ufe0f\u274c\u2716\u2714\u2605\u2606\u25c6\u25c7\u25a0\u25a1\u25cf\u25cb\u25b6\u2192\u2022\u00b7\-\u2014]+")
_DECOR_ONLY_RE = re.compile(r"^[\W_]+$", re.UNICODE)


def _plain(el):
    if el is None:
        return ""
    t = el.get_text("", strip=True)
    return _LEAD_DECOR_RE.sub("", t, count=1)


def _lead_text(s):
    return _LEAD_DECOR_RE.sub("", str(s or ""), count=1)


def _has_prefix(cls_tokens, prefixes):
    for c in cls_tokens or []:
        for p in prefixes:
            if c == p or c.startswith(p):
                return True
    return False


def _cls(el):
    """统一取 class 列表（个别 DOM 可能给字符串）。"""
    v = el.get("class") or []
    if isinstance(v, str):
        return v.split()
    return list(v)


def _inside_designed(el):
    par = el.parent
    while par is not None and getattr(par, "name", None):
        cls = _cls(par)
        if any(c in _KEEP_EXACT for c in cls) or _has_prefix(cls, _KEEP_PREFIX):
            return True
        par = par.parent
    return False


def _ctx_of(el):
    """取最近标题 + 所在章标题，作为语义判型上下文。"""
    parts = []
    near = el.find_previous(["h3", "h2", "h4"])
    if near is not None:
        parts.append(near.get_text(" ", strip=True))
    h2 = el.find_previous("h2")
    if h2 is not None and h2 is not near:
        parts.append(h2.get_text(" ", strip=True))
    prev = el.find_previous("p")
    if prev is not None and len(prev.get_text(" ", strip=True)) <= 40:
        parts.append(prev.get_text(" ", strip=True))
    return " ".join(parts)


def _strip_leading_punct(node):
    for t in node.find_all(string=True):
        s = str(t)
        ns = re.sub(r"^[\s：:，,；;。—\-]+", "", s)
        if ns != s:
            t.replace_with(ns)
        if ns.strip():
            break


def _split_lead(li):
    """把列表项/段落拆成 (行首标签, 其余正文 HTML)，保留正文里的行内标签。

    只认行首的 `<b>/<strong>` 或行首文本里的首个冒号/破折号，
    绝不从行中后段的花括号、引号后取“标签”，避免把正文误切成标题。
    """
    tag = getattr(li, "name", None) or "li"
    frag = BeautifulSoup(str(li), "html.parser")
    node = frag.find(tag) or frag.find()
    if node is None:
        return "", _esc(_plain(li))
    # 去掉行首纯装饰文本（✅ ⚠ 等 emoji 在最终降噪前还在 DOM 里）
    for child in list(node.children):
        if isinstance(child, NavigableString):
            s = str(child)
            stripped = _lead_text(s)
            if not stripped.strip():
                child.extract()
                continue
            if stripped != s:
                child.replace_with(stripped)
            break
        break
    first = None
    for child in node.children:
        if isinstance(child, NavigableString):
            if not str(child).strip():
                continue
            first = child
            break
        first = child
        break
    if getattr(first, "name", None) in ("b", "strong"):
        label = first.get_text(" ", strip=True)
        first.extract()
        _strip_leading_punct(node)
        return label, node.decode_contents().strip()
    if isinstance(first, NavigableString):
        s = str(first)
        m = re.match(r"^\s*(.{1,22}?)\s*(?:[：:]|——)\s*", s)
        if m:
            label = m.group(1).strip()
            if label and not re.search(r"[，。；！？]", label) and len(label) <= 22:
                first.replace_with(s[m.end():])
                return label, node.decode_contents().strip()
    return "", node.decode_contents().strip()


def _tone(text):
    t = str(text or "")
    if re.search(r"(凶|败|破|忌|失|克|刑|冲|煞|墓|绝|死|扣分|矛盾|冲突|反例|不成立|不利|风险|争议|存疑)", t):
        return "xiong"
    if re.search(r"(吉|成|旺|相|宜|生|得|加分|兜底|托底|确定|可复算|有利|顺利|成立)", t):
        return "ji"
    return ""


def _tier_tag(text):
    if _TIER_SCORE.search(text):
        return ("评分", "fox")
    if _TIER_FLOOR.search(text):
        return ("下界", "ji")
    if _TIER_UPPER.search(text):
        return ("上界", "xiong")
    return ("", "")


def _replace(el, html_text):
    wrapper = BeautifulSoup(html_text, "html.parser").find()
    if wrapper is not None:
        el.replace_with(wrapper)


def _li_rows(lis):
    rows = []
    for li in lis:
        label, body = _split_lead(li)
        raw = _plain(li)
        if not raw:
            continue
        rows.append({"label": label, "body": body, "raw": raw})
    return rows


def _list_kind(ctx, rows):
    texts = [r["raw"] for r in rows]
    joined = " ".join(texts)
    if ("趋吉" in ctx and "避凶" in ctx) or (
            any(t.startswith("趋吉") for t in texts) and any(t.startswith("避凶") for t in texts)):
        return "actions"
    if "确定性" in ctx or sum(1 for t in texts if _CERT_LEAD_RE.match(t)) >= 2:
        return "cert"
    if any(("反例" in t or "什么时候算我错" in t) for t in texts):
        return "counter"
    if "失败条件" in ctx or ("不成立" in ctx and len(rows) <= 4):
        return "conditions"
    if ("为什么不是" in ctx or "层次精讲" in ctx or "评级" in ctx or "为什么是" in ctx) and any(
            k in joined for k in ("为什么不是", "差在", "兜底", "托底", "加分", "逐项打分",
                                  "上一档", "下一档")):
        return "tiers"
    if any(k in ctx for k in ("两说", "三说", "并列", "取谁", "另一说", "分歧", "他说", "矛盾")) and len(rows) >= 2:
        return "compare"
    if all(re.match(r"^(若|如果)", t) for t in texts if t):
        return "conditions"
    return "list"


def _render_actions(rows):
    items = []
    qu_seen = False
    bi_seen = False
    for i, r in enumerate(rows):
        text = (r["label"] or "") + " " + r["raw"]
        if "避凶" in text or (r["label"].startswith("避") ):
            kind, k = "bi", "避凶"
            bi_seen = True
        elif "趋吉" in text or r["label"].startswith("趋"):
            kind, k = "qu", "趋吉"
            qu_seen = True
        else:
            kind = "qu" if not qu_seen else ("bi" if not bi_seen else "qu")
            k = "趋吉" if kind == "qu" else "避凶"
            if kind == "qu":
                qu_seen = True
            else:
                bi_seen = True
        body = r["body"] or _esc(r["raw"])
        items.append(
            f'<article class="ata-item {kind}"><span class="ata-k">{k}</span>'
            f'<div class="ata-b"><p class="ata-main">{body}</p></div></article>')
    return f'<div class="at-actions art-derived" data-art="actions">{"".join(items)}</div>'


def _render_cert(rows):
    groups = []
    cur = None
    for r in rows:
        lead = _CERT_LEAD_RE.match(r["raw"])
        if lead:
            word = lead.group(1)
            if "矛盾" in word:
                tone, stamp = "doubt", "矛盾"
            elif "不确定" in word:
                tone, stamp = "pending", "不确定"
            else:
                tone, stamp = "ok", "确定"
            cur = {"tone": tone, "stamp": stamp, "header": r["label"] or word,
                   "body": r["body"], "subs": []}
            groups.append(cur)
        elif cur is not None:
            if r["label"]:
                cur["subs"].append(f'<b>{_esc(r["label"])}</b>{r["body"]}')
            else:
                cur["subs"].append(r["body"] or _esc(r["raw"]))
        else:
            cur = {"tone": "pending", "stamp": "标注", "header": r["label"] or "确定性标注",
                   "body": r["body"], "subs": []}
            groups.append(cur)
    cards = []
    for g in groups:
        body_html = g["body"] or ""
        cls = " art-long" if len(re.sub(r"<[^>]+>", "", body_html)) > 46 else ""
        body = f'<div class="ac-b{cls}">{body_html}</div>' if body_html else ""
        subs = ""
        if g["subs"]:
            subs = '<ul class="ac-list">' + "".join(f"<li>{s}</li>" for s in g["subs"]) + "</ul>"
        cards.append(
            f'<article class="ac-item {g["tone"]}"><header class="ac-h">'
            f'<i>{_esc(g["header"])}</i><em class="ac-stamp">{g["stamp"]}</em></header>'
            f'{body}{subs}</article>')
    cls = "at-cert art-derived" + (" art-cert-3" if len(cards) == 3 else "")
    return f'<div class="{cls}" data-art="cert">{"".join(cards)}</div>'


def _render_compare(rows):
    cards = []
    cn = "一二三四五六七八九十"
    for i, r in enumerate(rows, 1):
        label = r["label"] or f"其{cn[i - 1] if i <= len(cn) else i}"
        text = r["raw"]
        if "留作" in text or "校验" in text:
            stamp, cls = "校验", ""
        elif "本报告取" in text or "取谁" in text or text.startswith("取"):
            stamp, cls = "取", " take"
        elif "不分歧" in text or "不影响" in text:
            stamp, cls = "同", ""
        else:
            stamp, cls = "说", ""
        body = r["body"] or _esc(text)
        cards.append(
            f'<article class="art-cmp{cls}"><header><b>{_esc(label)}</b>'
            f'<em>{stamp}</em></header><div class="art-cmp-v">{body}</div></article>')
    return f'<div class="art-compare art-derived" data-art="compare">{"".join(cards)}</div>'


def _render_counter(rows):
    out = []
    for r in rows:
        label = r["label"] or "反例"
        if "什么时候算我错" not in label:
            label = label + " · 什么时候算我错" if label != "反例" else "反例 · 什么时候算我错"
        body = r["body"] or _esc(r["raw"])
        out.append(
            f'<aside class="art-counter art-derived" data-art="counter">'
            f'<div class="art-counter-seal">逆证</div>'
            f'<div class="art-counter-main"><b>{_esc(label)}</b>'
            f'<div class="art-counter-v">{body}</div></div></aside>')
    return "".join(out)


def _render_callout(rows, ctx):
    r = rows[0]
    tone = _tone(r["raw"] + " " + ctx)
    if tone not in ("ji", "xiong"):
        tone = "fox" if "条件" in ctx or "失败" in ctx else ""
    cls = f" {tone}" if tone else ""
    label = r["label"] or "提示"
    body = r["body"] or _esc(r["raw"])
    return (f'<aside class="art-callout art-derived{cls}" data-art="callout">'
            f'<b class="art-callout-k">{_esc(label)}</b><p>{body}</p></aside>')


def _render_ledger(rows, variant=""):
    items = []
    for i, r in enumerate(rows, 1):
        tone = _tone(r["raw"])
        tag_html = ""
        if variant == "tiers":
            tg, tc = _tier_tag(r["raw"])
            if tg:
                tag_html = f'<span class="art-tag {tc}">{tg}</span>'
        elif variant == "conditions":
            tg = "条件" if re.match(r"^(若|如果)", r["raw"]) else "说明"
            tag_html = f'<span class="art-tag fox">{tg}</span>'
        label = (f'<b class="art-li-k">{tag_html}{_esc(r["label"])}</b>'
                 if r["label"] else (f'<b class="art-li-k">{tag_html}</b>' if tag_html else ""))
        body = r["body"] or _esc(r["raw"])
        items.append(
            f'<div class="art-li {tone}"><span class="art-li-no">{i:02d}</span>'
            f'<div class="art-li-main">{label}<div class="art-li-v">{body}</div></div></div>')
    extra = f" art-ledger--{variant}" if variant else ""
    return f'<div class="art-block art-ledger{extra} art-derived" data-art="ledger">{"".join(items)}</div>'


def _convert_lists(soup):
    for el in list(soup.find_all(["ul", "ol"])):
        if el.get("class"):
            continue
        if _inside_designed(el):
            continue
        if el.find_parent("li") is not None:
            continue
        lis = el.find_all("li", recursive=False)
        if not lis:
            continue
        rows = _li_rows(lis)
        if not rows:
            continue
        ctx = _ctx_of(el)
        kind = _list_kind(ctx, rows)
        if kind == "actions":
            html_text = _render_actions(rows)
        elif kind == "cert":
            html_text = _render_cert(rows)
        elif kind == "compare":
            html_text = _render_compare(rows)
        elif kind == "counter":
            html_text = _render_counter(rows)
        elif kind == "conditions":
            html_text = _render_ledger(rows, "conditions")
        elif len(rows) == 1 and not rows[0]["label"]:
            html_text = _render_callout(rows, ctx)
        elif kind == "tiers":
            html_text = _render_ledger(rows, "tiers")
        else:
            html_text = _render_ledger(rows)
        _replace(el, html_text)


def _convert_plain_lists(soup):
    """旧版 plain-list（逐段分歧/说明）→ 比选卡或条文化卷宗，避免裸段堆叠。"""
    for el in list(soup.select("div.plain-list")):
        if _inside_designed(el):
            continue
        ps = el.find_all("p", recursive=False)
        rows = []
        for p in ps:
            label, body = _split_lead(p)
            raw = _plain(p)
            if raw:
                rows.append({"label": label, "body": body, "raw": raw})
        if not rows:
            continue
        ctx = _ctx_of(el)
        longest = max(len(re.sub(r"<[^>]+>", "", r["body"] or r["raw"])) for r in rows)
        if (any(r["label"] for r in rows) and len(rows) <= 3 and longest <= 120
                and re.search(r"分歧|各判|取谁|两说|三说|并列|说", ctx)):
            html_text = _render_compare(rows)
        else:
            variant = "conditions" if re.search(r"边界|避凶|不成立", ctx) else ""
            html_text = _render_ledger(rows, variant)
        _replace(el, html_text)


def _enhance_score_lists(soup):
    """评分汇总条（sb-list）补进度轨，让分数有可比性。"""
    for lst in soup.select(".sb-list"):
        for row in lst.select(".sb-row.total"):
            if row.select_one(".art-sb-track") is not None:
                continue
            name = row.select_one(".sb-name")
            num_el = row.select_one(".sb-num")
            p = row.find("p")
            b = p.find("b") if p is not None else None
            pct = 50
            try:
                mx = float(re.sub(r"[^\d.]", "", num_el.get_text()) if num_el is not None else "")
                sc = float(re.sub(r"[^\d.]", "", b.get_text() if b is not None else ""))
                if mx:
                    pct = max(3, min(100, round(sc / mx * 100)))
            except Exception:
                pct = 50
            track = BeautifulSoup(
                f'<span class="art-sb-track"><i style="width:{pct}%"></i></span>',
                "html.parser").find()
            if name is not None:
                name.insert_after(track)
            else:
                row.insert(0, track)
            row["class"] = _cls(row) + ["with-bar"]


def _convert_tables(soup):
    allowed = {"source-table", "cp-tbl", "art-table", "matrix"}
    for t in list(soup.find_all("table")):
        cls = _cls(t)
        if any(c in allowed for c in cls):
            continue
        if _inside_designed(t):
            continue
        t["class"] = cls + ["art-table"]
        wrap = soup.new_tag("div")
        wrap["class"] = "art-matrix-wrap"
        wrap["data-art"] = "matrix"
        t.wrap(wrap)


SHUFA_META = {
    "liuyao": ("六爻", "爻"), "meihua": ("梅花", "梅"), "xiaoliuren": ("小六壬", "小"),
    "daliuren": ("大六壬", "壬"), "qimen": ("奇门", "奇"), "bazi": ("八字", "八"),
    "ziwei": ("紫微", "紫"), "qizheng": ("七政四余", "七"), "jinkoujue": ("金口诀", "诀"),
    "zeri": ("择日", "择"), "fengshui": ("风水", "风"), "touzi": ("投资占验", "资"),
    "taiyi": ("太乙神数", "太"), "hehun": ("合婚", "合"), "shefu": ("射覆", "覆"),
    "shiwu": ("失物寻人", "失"), "cezi": ("测字", "字"), "xiangshu": ("相术", "相"),
    "tianwen": ("天文占", "天"), "qita": ("其他", "易"),
}

_CODE_ID_MAP = {
    "qizheng": "七政", "qizheng-liunian": "七政流年",
    "zhiwei_crosscheck": "紫微交叉校验", "rules.xiaoliuren": "小六壬规则",
    "xingchong.zhi_relation": "干支刑冲关系", "get_liu_nian_fei_xing": "流年飞星",
    "get_bu_ju": "定局", "_三传修正.原三传": "三传修正·原三传",
    "排盘 liuren 起盘参数": "排盘条件", "排盘 hehun": "排盘", "排盘 shefu": "排盘",
    "起盘参数": "起盘条件", "docs": "",
}

_SUSPECT_RE = re.compile(
    r"(`|\*\*|\[[^\]]{1,10}\]|[A-Za-z]|脚本|源码|引擎|bug|起盘参数|排盘代码|代码输出|不改代码|返回空"
    r"|\bF\d{1,3}\b|\bR-[A-Z]|--[a-z]|schema=|seed=|paifa=|原文\s*原文|第\s*\d+\s*行|txt|docs|Det|Und|Sto)")

_CN_NUM = "一二三四五六七八九十"
_LATIN_WORDS = {
    "MACD": "技术指标", "OCR": "影印本", "Aries": "白羊座", "Capricorn": "摩羯座",
    "Leo": "狮子座", "Sagittarius": "人马座", "Scorpio": "天蝎座", "Virgo": "处女座",
    "Pisces": "双鱼座", "Taurus": "金牛座", "Gemini": "双子座", "Cancer": "巨蟹座",
    "Libra": "天秤座", "Aquarius": "水瓶座",
}


def _cn_num(n):
    try:
        k = int(n)
        return _CN_NUM[k - 1] if 1 <= k <= 10 else str(k)
    except Exception:
        return str(n)


def _latin_cleanup(t):
    """去掉可见正文里的英文标签 / 内部缩写，保留中文语义。"""
    def _tok(word):
        return r"(?<![A-Za-z])" + word + r"(?![A-Za-z])"
    t = re.sub(_tok("CONTENTS"), "", t, flags=re.I)
    t = re.sub(_tok("(?:DECISIVE|ADJUST|IMAGE|SCALE)"), "", t)
    for k, v in _LATIN_WORDS.items():
        t = re.sub(_tok(k), v, t)
    t = re.sub(_tok(r"T\s*\+\s*0"), "当日", t)
    t = re.sub(_tok(r"T\s*\+\s*(\d+)"), r"\1日后", t)
    t = re.sub(_tok(r"(\d+)\s*w"), r"\1周", t)
    t = re.sub(_tok(r"M([1-9])"), lambda m: "要点" + _cn_num(m.group(1)), t)
    t = re.sub(_tok(r"Q([1-9])"), lambda m: "问" + _cn_num(m.group(1)), t)
    t = re.sub(_tok(r"S([1-9])"), lambda m: "要点" + _cn_num(m.group(1)), t)
    t = re.sub(_tok(r"F\s*号"), "编号", t)
    t = re.sub(_tok(r"rules\.\w+"), "断法规则", t)
    t = re.sub(_tok(r"liuren_regress"), "六壬回归校验", t)
    t = re.sub(_tok(r"liuren"), "六壬", t)
    t = re.sub(_tok(r"iztro"), "紫微排盘", t)
    t = re.sub(_tok(r"ephem"), "星历", t)
    t = re.sub(_tok(r"fengshui"), "风水", t)
    t = re.sub(_tok(r"qizheng"), "七政", t)
    t = re.sub(_tok(r"(?:claim)"), "结论", t, flags=re.I)
    t = re.sub(_tok(r"(?:evidence)"), "依据", t, flags=re.I)
    t = re.sub(_tok(r"(?:confidence)"), "置信度", t, flags=re.I)
    t = re.sub(_tok(r"(?:routine)"), "日常", t, flags=re.I)
    t = re.sub(r"(?<![A-Za-z])vs\.?(?![A-Za-z])", "与", t, flags=re.I)
    t = re.sub(_tok("Det"), "事实层", t)
    t = re.sub(_tok("Und"), "流派存疑", t)
    t = re.sub(_tok("Sto"), "随机可复现", t)
    t = re.sub(_tok(r"mod"), "取余", t, flags=re.I)
    t = re.sub(_tok(r"ratio"), "比值", t, flags=re.I)
    t = re.sub(_tok(r"second"), "第二", t, flags=re.I)
    t = re.sub(r"国学?czhengli/", "国学", t)
    t = re.sub(_tok(r"docs"), "", t, flags=re.I)
    t = re.sub(_tok(r"txt"), "原文", t, flags=re.I)
    t = re.sub(r"(?<![A-Za-z])bǔ(?![A-Za-z])", "补", t)
    t = re.sub(r"(?<![A-Za-z])A股", "内地股票", t)
    t = re.sub(r"(?<![A-Za-z])C位", "中心位", t)
    t = re.sub(r"(?<![A-Za-z])XX(?![A-Za-z])", "某物", t)
    letter_map = {"A": "甲", "B": "乙", "C": "丙", "D": "丁", "E": "戊", "F": "己", "X": "某", "Y": "某"}
    t = re.sub(r"(?<![A-Za-z])([A-FXY])(?![A-Za-z])",
               lambda m: letter_map.get(m.group(1), m.group(1)), t)
    return t


def _safe_clean_text(s):
    """针对可见文本的安全降噪：只处理代码/内部口径残留，不碰日期、行号与数字。"""
    t = str(s or "")
    rules = (
        (r"[（(]\s*原文(?:\s*原文)?(?:\s*[、，,]\s*[0-9–—~\-、，,\s]+)?\s*[）)]", ""),
        (r"原文\s*原文(?:\s*[、，,]\s*[0-9–—~\-、，,\s]+)?", "原文"),
        (r"[（(]\s*(?:\[[^\]]{1,10}\])?\s*(?:txt[\\/]?\s*)?原文(?:\s*原文)?(?:\s*[、，,]\s*[^）)]*)?\s*[）)]", ""),
        (r"\[[^\]]{1,10}\]\s*原文(?:\s*原文)?", "原文"),
        (r"txt[\\/]?\s*原文(?:\s*原文)?", "原文"),
        (r"起盘(?:信息|条件|参数)\s*[\"“]([^\"”]+)[\"”]\s*复核", "据《\\1》复核"),
        (r"起盘(?:信息|条件|参数)\s*[\"“]([^\"”]+)[\"”]", "《\\1》"),
        (r"原文。可\s*据", "原文，可据"),
        (r"[（(]\s*(?:依|见|按|据)?\s*F\d{1,3}(?:\s*[–—~-]\s*F?\d{1,3})?(?:\s*[/、／,，]\s*F?\d{1,3})*\s*[）)]", ""),
        (r"(?:依|见|按|据)\s*F\d{1,3}(?:\s*[–—~-]\s*F?\d{1,3})?", "盘面要素"),
        (r"\bF\d{2,3}\b", ""),
        (r"\bR-[A-Z]{2,}(?:-[A-Z]{2,})*-\d{2,}\b", "断法规则"),
        (r"(?<![A-Za-z])(?:Det|Sto|Und)(?![A-Za-z])", ""),
        (r"[`]?\[(?:代码|映照|原文推演|逻辑|规则推演)\][`]?\s*", ""),
        (r"脚本\s*bug\s*/\s*另一法", "排盘差异 / 另一法"),
        (r"脚本\s*bug", "排盘差异"),
        (r"源码自注", "排盘口径说明"),
        (r"源码", "排盘口径"),
        (r"引擎", "排盘"),
        (r"生肖关系函数", "生肖关系判定"),
        (r"地支关系函数", "地支关系判定"),
        (r"函数复用", "规则复用"),
        (r"函数", "规则"),
        (r"性别参数传\s*[\"“]?1[\"”]?", "性别取值不同"),
        (r"坐向参数不认干支坐向为空", "坐向未能识别干支坐向"),
        (r"代码输出", "排盘输出"),
        (r"不改代码", "不改排盘"),
        (r"排盘代码", "排盘"),
        (r"脚本", "排盘"),
        (r"起盘参数", "起盘条件"),
        (r"重跑正确参数后", "按正确条件重排后"),
        (r"返回空", "为空"),
        (r"文档中的读取", "读取"),
        (r"\bbug\b\s*\d*", "差异"),
        (r"docs/[^\s，。；）)]*", ""),
        (r"[\w./\\-]+\.(?:py|json|md|txt)", ""),
        (r"--[a-z][a-z-]+", "起盘条件"),
        (r"schema=|seed=|paifa=", ""),
        (r"\*\*", ""),
        (r"`", ""),
    )
    for pat, rep in rules:
        t = re.sub(pat, rep, t, flags=re.I)
    t = _latin_cleanup(t)
    # 清理剥除后留下的空括号与多余空格；不动句间单个空格
    t = re.sub(r"[（(]\s*[、，；,;]*\s*[）)]", "", t)
    t = re.sub(r"([（(])\s*[、，；,;]+", r"\1", t)
    t = re.sub(r"[、，；,;]+\s*([）)])", r"\1", t)
    t = re.sub(r"，\s*。", "。", t)
    t = re.sub(r"(?:·\s*){2,}", "· ", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"[ \t]+([，。；、：！？）)」』】》])", r"\1", t)
    t = re.sub(r"([（(])\s+", r"\1", t)
    t = re.sub(r"\(\s+", "(", t)
    return t


def _clean_code_value(t):
    t0 = re.sub(r"\s+", " ", str(t or "").strip())
    if not t0:
        return ""
    if t0 in _CODE_ID_MAP:
        return _CODE_ID_MAP[t0]
    if re.match(r"^起盘参数\b", t0):
        return "起盘信息" + t0[len("起盘参数"):]
    if re.match(r"^\[[^\]]{1,10}\]\s*原文", t0) or re.match(r"^txt[\\/]?\s*原文", t0):
        return ""
    if re.fullmatch(r"[A-Za-z0-9_./\\\-\[\]\s]+", t0) and re.search(r"[A-Za-z]", t0):
        return "" if not re.fullmatch(r"排盘", t0) else t0
    return t0


def _clean_code_tags(soup):
    if BeautifulSoup is None:
        return
    body = soup.body or soup
    for c in list(body.find_all("code")):
        if c.find_parent("pre") is not None:
            continue
        val = _clean_code_value(c.get_text("", strip=True))
        if val:
            c.replace_with(val)
        else:
            c.decompose()


def _sanitize_visible(soup):
    if BeautifulSoup is None:
        return
    body = soup.body or soup
    for node in list(body.find_all(string=True)):
        if node.__class__.__name__ == "Comment":
            continue
        par = node.parent
        if par is None or par.name in ("style", "script", "code"):
            continue
        if par.find_parent("details", class_="trace") is not None:
            continue
        s = str(node)
        if not s.strip() or not _SUSPECT_RE.search(s):
            continue
        ns = _safe_clean_text(s)
        if ns != s:
            node.replace_with(ns)


def _normalize_blockquotes(soup):
    """引用块按语义分流：典籍原文 → 经引卡；说明/边界句 → 纸本边注条。"""
    note_ctx_words = ("白话", "说明", "边界", "差异", "声明", "本节", "范围", "须知", "读法", "约定")
    for bq in list(soup.select("blockquote.quote")):
        cls = _cls(bq)
        txt = bq.get_text("", strip=True)
        # 取最近标题作为语义上下文
        near = bq.find_previous(["h3", "h2", "h4"])
        ctx = near.get_text(" ", strip=True) if near is not None else ""
        starts_quote = txt.startswith(("「", "『", "《", "“"))
        has_book = "《" in txt
        is_note = any(w in ctx for w in note_ctx_words) or txt.startswith(
            ("本节", "每条", "与", "十句", "以上", "本报告", "此节", "说明"))
        if (starts_quote or (has_book and len(txt) < 220)) and not is_note:
            if "art-quote" not in cls:
                bq["class"] = cls + ["art-quote"]
        else:
            if "art-note-line" not in cls:
                bq["class"] = cls + ["art-note-line"]


def _normalize_structures(soup):
    if BeautifulSoup is None:
        return
    # 导语段归一：短标题的 lead-p 收敛成 source-p.point（同一枚标签胶囊），
    # 长问句（如「但X是什么意思」）保留 lead-p 的标题式排版，避免同义结构两种长相。
    for p in list(soup.select("p.lead-p")):
        b = p.find("b", recursive=False)
        if b is None:
            continue
        head = b.get_text(" ", strip=True)
        if not head or len(head) > 12 or any(ch in head for ch in "？?「」"):
            continue
        b.extract()
        span = p.find("span", recursive=False)
        if span is not None:
            span.unwrap()
        body = p.decode_contents().strip()
        safe = _esc(head).replace('"', "&quot;")
        new = BeautifulSoup(
            f'<p class="source-p point" data-k="{safe}">'
            f'<span class="p-label">{safe}</span>{body}</p>', "html.parser").find()
        if new is not None:
            p.replace_with(new)
    # 只有白话、没有原文的 gloss 行
    for row in soup.select(".gl-row"):
        if row.find(class_="gl-q") is None:
            cls = _cls(row)
            if "no-quote" not in cls:
                row["class"] = cls + ["no-quote"]
    # 没头的 verdict-card（五步链落到本盘）：统一补同款卡头，避免跨报告漂移
    for card in soup.select(".verdict-card"):
        cls = _cls(card)
        if card.find(class_="vc-head") is None:
            if "art-vc-plain" not in cls:
                card["class"] = cls + ["art-vc-plain"]
            body = card.find(class_="vc-body")
            head = BeautifulSoup(
                '<div class="vc-head art-vc-head-mini" data-k="逐句落到本盘">'
                '<span>逐句落到本盘</span></div>', "html.parser").find()
            if body is not None:
                body.insert_before(head)
            else:
                card.insert(0, head)
    # 六爻卦谱：统一列头；世应标记补语义类（配色只认类，不认文本）
    for chart in soup.select(".yao-chart"):
        if chart.select_one(".yao-head") is None:
            head = BeautifulSoup(
                '<div class="yao-head"><span>爻位</span><span>卦画</span>'
                '<span>六亲干支</span><span>六神</span><span>标记</span></div>',
                "html.parser").find()
            chart.insert(0, head)
        for row in chart.select(".yao-row"):
            marks = row.select(".yao-mk")
            text = "".join(m.get_text("", strip=True) for m in marks)
            cls = _cls(row)
            if "世" in text and "shiy" not in cls:
                row["class"] = cls + ["shiy"]
            if "应" in text and "ying" not in cls:
                row["class"] = _cls(row) + ["ying"]
            for mk in marks:
                mt = mk.get_text("", strip=True)
                mcls = _cls(mk)
                if mt.startswith("世") and "shi" not in mcls:
                    mk["class"] = mcls + ["shi"]
                elif mt.startswith("应") and "ying" not in mcls:
                    mk["class"] = mcls + ["ying"]
    # 判断矩阵：统一列头
    for mx in soup.select(".mx-list"):
        if mx.select_one(".art-mx-head") is None:
            head = BeautifulSoup(
                '<div class="art-mx-head"><span>断事维度</span><span>盘面事实</span>'
                '<span>判定</span></div>', "html.parser").find()
            mx.insert(0, head)
    # 顶层裸段落（如「本术未给应期刻度」）也收进统一提示条
    page = soup.select_one(".page")
    if page is not None:
        for ch in page.find_all("p", recursive=False):
            cls = _cls(ch)
            if not cls:
                ch["class"] = ["art-no-forecast"]
        # 未登记的未来块统一套 Art 兜底框，避免裸排版；同时打标记供审计捕捉漂移
        for ch in page.find_all(recursive=False):
            if ch.name in ("style", "script", "h2", "h3", "h4", "nav", "details",
                           "footer", "br"):
                continue
            cls = _cls(ch)
            if any(c in _DESIGN_EXACT for c in cls) or any(
                    c.startswith(p) for c in cls for p in _DESIGN_PREFIXES):
                continue
            ch["class"] = cls + ["art-fallback"]
            ch["data-art"] = "fallback"


def finalize_html(html_text):
    """序列化后的末道清理：兜住跨标签相邻文本拼出的「原文原文」等残片。"""
    if not isinstance(html_text, str):
        return html_text
    t = re.sub(r"原文(?:[ \t]*原文)+(?:[ \t]*[、，,][ \t]*[:：]?\d[\d–—~\-、，,\s]*)?", "原文", html_text)
    return t


def audit_leaks(html_text):
    """检查正文可见文本中的代码残留（不含 appendix trace）。返回命中列表。"""
    if BeautifulSoup is None:
        return ["缺少 beautifulsoup4"]
    soup = BeautifulSoup(html_text, "html.parser")
    body = soup.body or soup
    for d in body.find_all(["style", "script", "pre"]):
        d.decompose()
    for d in body.select("details.trace, details.source-data"):
        d.decompose()
    hits = []
    codes = body.find_all("code")
    if codes:
        hits.append(f"<code> x{len(codes)}: " + " / ".join(
            c.get_text("", strip=True)[:30] for c in codes[:5]))
    text = body.get_text("\n", strip=True)
    latin_text = text.replace("YAOHU TUZHI", "").replace("YAOHU", "").replace("TUZHI", "")
    for pat, label, tgt in (
        (r"\bF\d{1,3}\b", "F编号", text),
        (r"\bR-[A-Z]{2,}", "规则编号", text),
        (r"\b(?:Det|Sto|Und)\b", "Det/Sto/Und", text),
        (r"脚本|源码|bug|引擎|排盘代码|代码输出|不改代码", "开发用语", text),
        (r"起盘参数", "起盘参数", text),
        (r"\[[^\]]{1,10}\]\s*原文|txt[\\/]|docs/", "内部路径", text),
        (r"\*\*|`", "Markdown 残留", text),
        (r"\[(?:代码|映照|原文推演|逻辑|规则推演)\]", "层标签", text),
        (r"原文原文", "原文重复残留", text),
        (r"[A-Za-z]", "英文字母残留", latin_text),
    ):
        ms = list(re.finditer(pat, tgt, flags=re.I))
        if ms:
            hits.append(f"{label} x{len(ms)}: " + " / ".join(
                tgt[max(0, m.start() - 12):m.end() + 18].replace("\n", " ") for m in ms[:3]))
    return hits


def _insert_toc(soup, shufa=""):
    """在封面与正文之间插入「卷目」：长报告的纸本目录，纯锚点无脚本。"""
    page = soup.select_one(".page") or soup.body
    if page is None or page.select_one(".art-toc") is not None:
        return
    h2s = [h for h in page.find_all("h2") if h.get_text(" ", strip=True)]
    if len(h2s) < 3:
        return
    items = []
    for i, h in enumerate(h2s, 1):
        hid = h.get("id") or f"art-sec-{i:02d}"
        h["id"] = hid
        t_el = h.select_one(".h2-t")
        title = (t_el.get_text(" ", strip=True) if t_el is not None
                 else h.get_text(" ", strip=True))
        title = re.sub(r"^\s*\d+\s*", "", title).strip() or title
        items.append(
            f'<li class="art-toc-item"><a href="#{_esc(hid)}">'
            f'<span class="art-toc-no">{i:02d}</span>'
            f'<span class="art-toc-t">{_esc(title)}</span></a></li>')
    name, glyph = SHUFA_META.get(str(shufa or ""), ("", ""))
    mark = (f'<i class="art-toc-seal" aria-hidden="true">{_esc(glyph)}</i>'
            f'<span class="art-toc-name">{_esc(name)}</span>') if glyph else ""
    nav = BeautifulSoup(
        '<nav class="art-toc" aria-label="卷目">'
        '<header class="art-toc-h"><b>卷目</b><span>全书目录</span>'
        f'{mark}<em>共 {len(h2s)} 节 · 点按跳转</em></header>'
        f'<ol class="art-toc-list">{"".join(items)}</ol></nav>',
        "html.parser").find("nav")
    anchor = page.select_one(".meta-strip")
    if anchor is None:
        anchor = page.select_one(".cover") or page.select_one(".brand-cover")
    if anchor is not None:
        anchor.insert_after(nav)
    else:
        page.insert(0, nav)


def enrich(soup, shufa=""):
    """在 apply() 的同一棵 BeautifulSoup 上执行通用语义增强。"""
    if soup is None or BeautifulSoup is None:
        return soup
    _convert_lists(soup)
    _convert_plain_lists(soup)
    _convert_tables(soup)
    _enhance_score_lists(soup)
    _normalize_structures(soup)
    _normalize_blockquotes(soup)
    _clean_code_tags(soup)
    soup.smooth()
    _sanitize_visible(soup)
    _insert_toc(soup, shufa)
    return soup


# ---------------- 覆盖审计 ----------------

def _css_text(soup):
    return "\n".join(s.get_text() for s in soup.find_all("style"))


def audit(html_text):
    """审计渲染覆盖：裸列表、裸表、Art 组件、样式注入。"""
    if BeautifulSoup is None:
        return {"ok": False, "error": "缺少 beautifulsoup4"}
    soup = BeautifulSoup(html_text, "html.parser")
    body = soup.body or soup
    plain_lists = []
    for el in body.find_all(["ul", "ol"]):
        if el.get("class"):
            continue
        if _inside_designed(el):
            continue
        if el.find_parent("li") is not None:
            continue
        h = el.find_previous(["h2", "h3"])
        plain_lists.append((h.get_text(" ", strip=True)[:30] if h else "-") + f" ({len(el.find_all('li', recursive=False))})")
    allowed = {"source-table", "cp-tbl", "art-table", "matrix"}
    bare_tables = []
    for t in body.find_all("table"):
        cls = t.get("class") or []
        if any(c in allowed for c in cls):
            continue
        if _inside_designed(t):
            continue
        bare_tables.append(" ".join(cls) or "(no-class)")
    art_nodes = body.select("[data-art]")
    css = _css_text(soup)
    shufa = body.get("data-shufa") or ""
    leaks = audit_leaks(html_text)
    uncovered = _uncovered_top_blocks(body)
    fallback = body.select(".art-fallback")
    inconsistent = []
    for card in body.select(".verdict-card"):
        if card.select_one(".vc-head") is None:
            inconsistent.append("verdict-card:无卡头")
    for bq in body.select("blockquote.quote"):
        if not any(x in _cls(bq) for x in ("art-quote", "art-note-line")):
            inconsistent.append("blockquote:未分流")
    for chart in body.select(".yao-chart"):
        if chart.select_one(".yao-head") is None:
            inconsistent.append("yao-chart:无列头")
    for mx in body.select(".mx-list"):
        if mx.select_one(".art-mx-head") is None:
            inconsistent.append("mx-list:无列头")
    for row in body.select(".gl-row"):
        if row.select_one(".gl-a") is None or (
                row.select_one(".gl-q") is None and "no-quote" not in _cls(row)):
            inconsistent.append("gloss:缺配对")
    for card in body.select(".pan-card"):
        if card.select_one(".pan-cap") is None:
            inconsistent.append("pan-card:无题头")
    return {
        "shufa": shufa,
        "plain_lists": plain_lists,
        "bare_tables": bare_tables,
        "art_blocks": len(art_nodes),
        "art_kinds": sorted({n.get("data-art", "") for n in art_nodes}),
        "leaks": leaks,
        "uncovered_blocks": uncovered,
        "fallback_blocks": len(fallback),
        "inconsistent_blocks": sorted(set(inconsistent)),
        "css_has_art": ".art-ledger" in css and ".art-counter" in css and ".art-toc" in css,
        "ok": (not plain_lists and not bare_tables and not leaks and not inconsistent
               and not uncovered and not fallback and ".art-ledger" in css),
    }


_DESIGN_PREFIXES = (
    "ly-", "mh-", "xl-", "lj-", "qm-", "bz-", "qz-", "jk-", "zr-", "fs-", "tz-",
    "ty-", "hh-", "sf-", "sw-", "cz-", "xs-", "tw-", "qt-", "zw-", "art-", "at-",
    "pan-", "pn-", "tb", "imp-", "sb-", "st-", "mx-", "fc-",
)
_DESIGN_EXACT = {
    "page", "cover", "brand-cover", "pan-essence", "meta-strip", "source-sub",
    "source-sub2", "source-p", "lead-p", "grp-label", "gloss", "def-list",
    "plain-list", "plain-talk", "verdict-card", "cert", "grade", "why",
    "step-row", "step-line", "quote", "end-note", "final-verdict", "wm",
    "notice", "feature-group", "reasoning-panel", "summary-grid", "score-grid",
    "chain-flow", "luck-block", "meta-grid", "natal-chart", "meter-block",
    "extra-sec", "source-pre", "source-data", "card", "seg", "hl", "warn",
    "step", "table-wrap", "window", "intro-lead", "ev", "tbl-cap", "win",
    "buy-ok", "intro", "matrix-m", "source-table", "be-grid", "be-copy", "be-art",
    "summary-lead", "notice", "feature-group", "reasoning-panel", "chain-flow",
}


def _uncovered_top_blocks(body):
    """顶层正文块若既非专属图鉴也非 Art/基础设计组件，记为未覆盖。"""
    page = body.select_one(".page") if body else None
    if page is None:
        return []
    out = []
    for ch in page.find_all(recursive=False):
        if ch.name in ("style", "script", "h2", "h3", "h4", "nav", "details", "footer", "section"):
            continue
        cls = ch.get("class") or []
        if any(any(c.startswith(p) for p in _DESIGN_PREFIXES) for c in cls):
            continue
        if any(c in _DESIGN_EXACT for c in cls):
            continue
        if ch.name in ("figure", "blockquote", "p") and any(c in ("quote", "pan-card", "source-p", "lead-p", "grp-label", "ev", "tbl-cap") for c in cls):
            continue
        if ch.name == "div" and not cls:
            continue
        out.append(ch.name + ("." + ".".join(cls) if cls else ""))
    return out


# 各术专属图鉴签名（任一命中即视为该术专属重排成功）
SHUFA_SIGNATURES = {
    "liuyao": ("ly-hero", "ly-lines", "ly-fives"),
    "meihua": ("mh-hexes", "mh-tiyong", "mh-camp"),
    "xiaoliuren": ("xl-orbit", "xl-cards", "xl-steps"),
    "daliuren": ("lj-plate", "lj-four", "lj-three"),
    "qimen": ("qm-palaces", "qm-pal"),
    "bazi": ("bz-dayun", "bz-fives", "bz-fasi"),
    "ziwei": ("zw-palaces", "zw-huaflow", "zw-flying"),
    "qizheng": ("qz-planets", "qz-palaces"),
    "jinkoujue": ("jk-four", "jk-yong", "jk-cands"),
    "zeri": ("zr-hours", "zr-hc", "zr-head"),
    "fengshui": ("fs-you", "fs-fly", "fs-ycell"),
    "touzi": ("tz-windows", "tz-win", "tz-six"),
    "taiyi": ("ty-gongs", "ty-gong"),
    "hehun": ("hh-dims", "hh-compare", "hh-years"),
    "shefu": ("sf-cands", "sf-cand"),
    "shiwu": ("sw-rail", "sw-four", "sw-tiles"),
    "cezi": ("cz-sum", "cz-char", "cz-sects"),
    "xiangshu": ("xs-organs", "xs-palaces", "xs-facts"),
    "tianwen": ("tw-sky", "tw-rems", "tw-plate"),
    "qita": ("qt-tiles", "qt-tile"),
}


def _main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("--help", "-h"):
        print("用法: report_art.py --audit <报告.html>")
        return 0
    if len(args) >= 2 and args[0] == "--audit":
        with open(args[1], encoding="utf-8") as f:
            rep = audit(f.read())
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0 if rep.get("ok") else 1
    print("用法: report_art.py --audit <报告.html>")
    return 2


if __name__ == "__main__":
    sys.exit(_main())
