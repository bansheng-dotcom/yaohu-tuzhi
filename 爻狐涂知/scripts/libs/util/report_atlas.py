# -*- coding: utf-8 -*-
"""报告信息图化层：把表类组件在渲染末尾统一重设计为信息图版式。

链路
----
`report.to_html()` 产出完整 HTML 后调用 `apply(html, shufa=...)`：
1. 紫微报告先走 `_ziwei()` 的术法专属信息图（十二宫图鉴、四化流转、飞星矩阵、
   大限刻度、格局鉴定、评分刻度、四方骨架、通关图、交叉验证、四幕时间轴等）；
2. 其余术法走通用转换器，把旧表组件改成对应语义的信息图组件：
   `.imp-list` → 权重光谱 + 分组卡片；`.tb-kv` → 评分条 / 六维画像 / 方格索引；
   `.tb-rcs` → 年份编年卡 / 档案卡；`.tb-vds` → 判定印章；`.tb-jr` → 时间轴 /
   刻度尺 / 大限阶梯；`.tb-ss` → 神煞图谱；`.tb-rks` → 排名阶梯；
   `.palace-detail` → 宫位卡；`.rec-list` / `.fc-grid` → 档案卡 / 四化流转。
3. 在 `</style>` 前注入信息图样式（ATLAS_CSS + GEN_CSS），保证自包含。

依赖 BeautifulSoup；若环境缺少 bs4，则只注入样式、不改 HTML（并在 stderr 告警）。
"""
import re
import sys

try:
    from bs4 import BeautifulSoup
except Exception:  # pragma: no cover - 环境缺 bs4 时降级
    BeautifulSoup = None

ATLAS_CSS = r"""
/* ===== 信息图层 A：紫微专属信息图 ===== */
.zw-gloss,.zw-palaces,.zw-huaflow,.zw-flying,.zw-geju,.zw-daxian,.zw-impact,.zw-scores,
.zw-six,.zw-skeleton,.zw-gates,.zw-cross,.zw-acts,.zw-actions,.zw-years,.zw-retro,.zw-future,.zw-path{
 margin:3mm 0 5.6mm;border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);
 border-bottom:1.2pt solid var(--ink);background:#fff;border-radius:0;box-shadow:none;overflow:hidden}
/* 术语索引 */
.zw-g-item{display:grid;grid-template-columns:22mm minmax(0,1fr) 34mm;gap:4mm;align-items:baseline;
 padding:2.7mm 4mm;border-bottom:.5pt solid var(--line)}
.zw-g-item:last-child{border-bottom:0}
.zw-g-item:nth-child(even){background:#FCFBF8}
.zw-g-item b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.zw-g-item span{font-size:8.7pt;line-height:1.7;color:var(--ink2)}
.zw-g-item em{font-style:normal;font-size:7.2pt;line-height:1.6;color:var(--muted);
 border-left:.5pt solid var(--line);padding-left:3mm}
/* 十二宫图鉴 */
.zw-palaces{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.zw-palace{position:relative;display:flex;flex-direction:column;min-width:0;padding:3mm 3.2mm 2.6mm;
 border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#fff}
.zw-palace:nth-child(4n){border-right:0}
.zw-palace:nth-last-child(-n+4){border-bottom:0}
.zw-palace.noble{background:#FCFAF5}
.zw-palace.current{background:#FDF8F3}
.zw-palace.current::before{content:"";position:absolute;left:0;right:0;top:0;height:1.8pt;background:var(--fox-deep)}
.zwp-head{position:relative;display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.6mm;
 border-bottom:.5pt solid var(--line)}
.zwp-idx{font-family:var(--num);font-size:6.2pt;font-weight:600;color:var(--faint);letter-spacing:.04em}
.zwp-name{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink);line-height:1.4}
.zwp-ganzhi{margin-left:auto;padding-right:6.4mm;font-size:7pt;color:var(--muted);letter-spacing:.04em}
.zwp-branch{position:absolute;right:-.4mm;top:-1.4mm;font-family:var(--serif);font-size:19pt;
 font-weight:700;line-height:1;color:rgba(28,25,22,.085);pointer-events:none}
.zwp-main{display:flex;flex-wrap:wrap;align-content:flex-start;gap:1mm 2mm;min-height:15mm;
 padding:2.4mm 0 1.8mm}
.zwp-star{display:inline-flex;align-items:center;gap:.8mm;font-family:var(--serif);font-size:9.8pt;
 font-weight:700;color:var(--ink);line-height:1.45}
.zwp-br{font-style:normal;font-size:6.2pt;font-weight:700;color:var(--muted);
 border:.5pt solid var(--line2);padding:0 .6mm;line-height:1.45}
.zwp-h{font-style:normal;display:inline-flex;align-items:center;justify-content:center;
 width:3.8mm;height:3.8mm;font-family:var(--sans);font-size:5.4pt;font-weight:800;color:#fff;line-height:1}
.zwp-h.h-lu{background:#3E7A68}.zwp-h.h-quan{background:#B0483A}
.zwp-h.h-ke{background:#8A7436}.zwp-h.h-ji{background:#3A4753}
.zwp-void{font-family:var(--serif);font-size:9.4pt;font-weight:600;color:var(--faint);letter-spacing:.04em}
.zwp-aux{flex:1 1 auto;padding-bottom:2mm;font-size:7.4pt;line-height:1.65;color:var(--muted)}
.zwp-aux i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-right:1.2mm}
.zwp-foot{display:flex;align-items:center;justify-content:space-between;gap:1.4mm;
 padding-top:1.8mm;border-top:.5pt dotted var(--line)}
.zwp-limit{font-family:var(--num);font-size:8pt;font-weight:600;color:var(--ink2);letter-spacing:.03em;white-space:nowrap}
.zwp-limit i{font-family:var(--sans);font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-right:1.2mm}
.zwp-tags{display:inline-flex;flex-wrap:wrap;justify-content:flex-end;gap:1mm}
.zwp-tags em{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;line-height:1.5;
 padding:.1mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.zwp-tags em.warn{border-color:var(--cinnabar);color:var(--cinnabar)}
.zwp-tags em.noble{border-color:var(--fox);color:var(--fox-deep)}
/* 四化流转 */
.zhf-row{display:grid;grid-template-columns:24mm 90mm minmax(0,1fr);gap:0 5mm;align-items:center;
 padding:3.4mm 4mm;border-bottom:.5pt solid var(--line)}
.zhf-row:last-child{border-bottom:0}
.zhf-row:nth-child(even){background:#FCFBF8}
.zhf-stamp{display:flex;align-items:center;gap:2mm}
.zhf-stamp i{display:inline-flex;align-items:center;justify-content:center;width:8mm;height:8mm;
 font-style:normal;font-family:var(--serif);font-size:12pt;font-weight:700;color:#fff;background:#3E7A68}
.zhf-stamp span{font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.zhf-row.h-quan .zhf-stamp i{background:#B0483A}
.zhf-row.h-ke .zhf-stamp i{background:#8A7436}
.zhf-row.h-ji .zhf-stamp i{background:#3A4753}
.zhf-route{display:flex;align-items:center;gap:2.4mm;min-width:0}
.zhf-star{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.3;white-space:nowrap}
.zhf-line{flex:1 1 auto;min-width:8mm;display:flex;align-items:center}
.zhf-line::before{content:"";flex:1 1 auto;height:.5pt;background:var(--line2)}
.zhf-line em{font-style:normal;font-size:8pt;color:var(--muted);padding:0 1mm}
.zhf-palace{display:inline-flex;align-items:baseline;gap:1mm;font-family:var(--serif);font-size:11pt;
 font-weight:600;color:var(--ink2);white-space:nowrap}
.zhf-palace small{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--muted);
 border:.5pt solid var(--line2);padding:0 .8mm;line-height:1.4}
.zhf-note{min-width:0;padding-left:4mm;border-left:.5pt dotted var(--line2)}
.zhf-role{display:block;margin-bottom:.8mm;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.zhf-note p{margin:0;font-size:8.8pt;line-height:1.72;color:var(--ink2)}
/* 飞星矩阵 */
.zwf-head,.zwf-row{display:grid;grid-template-columns:34mm repeat(4,minmax(0,1fr));align-items:stretch}
.zwf-head{background:#F6F3EC;border-bottom:.6pt solid var(--line2)}
.zwf-head span{display:flex;align-items:center;gap:1.4mm;padding:2.2mm 3mm;
 font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.16em;color:var(--muted)}
.zwf-head span i{font-style:normal;display:inline-flex;align-items:center;justify-content:center;
 width:4mm;height:4mm;font-size:5.6pt;font-weight:800;color:#fff;letter-spacing:0}
.zwf-head .h-lu i{background:#3E7A68}.zwf-head .h-quan i{background:#B0483A}
.zwf-head .h-ke i{background:#8A7436}.zwf-head .h-ji i{background:#3A4753}
.zwf-row{border-bottom:.5pt solid var(--line)}
.zwf-row:last-child{border-bottom:0}
.zwf-row:nth-of-type(even){background:#FCFBF8}
.zwf-src{display:flex;align-items:baseline;gap:1.4mm;padding:2.8mm 3mm;border-right:.5pt solid var(--line)}
.zwf-src b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.zwf-src em{font-style:normal;font-family:var(--serif);font-size:6.6pt;font-weight:700;color:var(--muted)}
.zwf-cell{display:flex;align-items:center;flex-wrap:wrap;gap:.8mm 1.4mm;min-width:0;
 padding:2.8mm 2.4mm;border-right:.5pt solid var(--line)}
.zwf-cell:last-child{border-right:0}
.zwf-cell span{font-size:7.8pt;color:var(--muted);white-space:nowrap}
.zwf-cell i{font-style:normal;font-size:7pt;color:var(--faint)}
.zwf-cell b{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink);white-space:nowrap}
.zwf-cell.h-lu b{border-bottom:.5pt solid #3E7A68}
.zwf-cell.h-quan b{border-bottom:.5pt solid #B0483A}
.zwf-cell.h-ke b{border-bottom:.5pt solid #8A7436}
.zwf-cell.h-ji b{border-bottom:.5pt solid #3A4753}
/* 格局鉴定 */
.zg-item{display:grid;grid-template-columns:25mm minmax(0,1fr);align-items:stretch;border-bottom:.5pt solid var(--line)}
.zg-item:last-child{border-bottom:0}
.zg-seal{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1mm;
 padding:3mm 2mm;text-align:center;border-right:.5pt solid var(--line);background:#FCFBF8}
.zg-seal b{font-family:var(--serif);font-size:11.5pt;font-weight:700;line-height:1.3}
.zg-seal span{font-size:6.1pt;line-height:1.55;color:var(--muted)}
.zg-item.ji .zg-seal{background:#F4FAF7}.zg-item.ji .zg-seal b{color:var(--jade-deep)}
.zg-item.zhong .zg-seal{background:#FBF7EF}.zg-item.zhong .zg-seal b{color:#7A631F}
.zg-item.xiong .zg-seal{background:#FDF4F1}.zg-item.xiong .zg-seal b{color:var(--cinnabar)}
.zg-body{min-width:0;padding:3mm 4mm 3.2mm}
.zg-top{display:flex;align-items:baseline;gap:2.4mm;margin-bottom:1.6mm}
.zg-top h4{margin:0;font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink);letter-spacing:.04em}
.zg-loc{font-size:6.4pt;font-weight:700;letter-spacing:.06em;color:var(--muted);border:.5pt solid var(--line2);padding:.1mm 1.4mm}
.zg-tone{margin-left:auto;font-size:6.4pt;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.zg-cond,.zg-real{display:grid;grid-template-columns:18mm minmax(0,1fr);gap:3mm;align-items:baseline;margin:0;
 font-size:8.6pt;line-height:1.78;color:var(--ink2)}
.zg-cond{margin-bottom:1.4mm}
.zg-cond i,.zg-real i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);line-height:1.9}
.zg-cond span{font-family:var(--serif);color:var(--ink)}
.zg-real span b{color:var(--ink)}
/* 大限刻度 */
.zw-daxian{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.zd-step{position:relative;display:flex;flex-direction:column;gap:1.4mm;min-width:0;
 padding:3mm 3.2mm 3.2mm;border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#fff}
.zd-step:nth-child(4n){border-right:0}
.zd-step:nth-last-child(-n+4){border-bottom:0}
.zd-step.current{background:#FDF8F3}
.zd-step.current::before{content:"";position:absolute;left:0;right:0;top:0;height:1.8pt;background:var(--fox-deep)}
.zd-top{display:flex;align-items:baseline;justify-content:space-between;gap:2mm}
.zd-no{font-family:var(--num);font-size:6.2pt;font-weight:600;color:var(--faint);letter-spacing:.06em}
.zd-age{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.1;letter-spacing:.02em}
.zd-palace{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink2);line-height:1.45}
.zd-palace span{margin-left:1.4mm;font-family:var(--sans);font-size:6.8pt;font-weight:400;color:var(--muted)}
.zd-star{padding-bottom:1.4mm;border-bottom:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.65;color:var(--muted)}
.zd-note{flex:1 1 auto;margin:0;font-size:8.1pt;line-height:1.76;color:var(--ink2)}
.zd-now{align-self:flex-start;font-style:normal;font-size:5.8pt;font-weight:800;letter-spacing:.12em;
 color:#fff;background:var(--fox-deep);padding:.5mm 1.4mm}
/* 影响权重图谱 */
.zwi-spectrum{padding:3.4mm 4mm 3.2mm;border-bottom:.5pt solid var(--line);background:#FCFBF8}
.zwi-spec-top{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;margin-bottom:2mm}
.zwi-spec-top b{font-family:var(--serif);font-size:10.2pt;font-weight:700;color:var(--ink);letter-spacing:.06em}
.zwi-spec-top span{font-size:6.6pt;color:var(--muted);letter-spacing:.04em}
.zwi-bar{display:flex;height:2.6mm;gap:.5pt;background:var(--line2)}
.zwi-bar i{display:block;height:100%}
.zwi-bar i.foxt,.zwi-legend i.foxt{background:var(--fox-deep)}
.zwi-bar i.jade,.zwi-legend i.jade{background:var(--jade-deep)}
.zwi-bar i.blue,.zwi-legend i.blue{background:#2F5F9E}
.zwi-bar i.mute,.zwi-legend i.mute{background:#B8B2A6}
.zwi-legend{display:flex;flex-wrap:wrap;gap:1.4mm 4mm;margin-top:2mm;font-size:6.6pt;color:var(--muted);letter-spacing:.04em}
.zwi-legend span{display:inline-flex;align-items:center;gap:1.2mm}
.zwi-legend i{width:1.4mm;height:1.4mm;display:inline-block}
.zwi-legend b{font-family:var(--num);font-size:8pt;font-weight:700;color:var(--ink)}
.zwi-group-h{display:flex;align-items:center;gap:2mm;padding:2.2mm 4mm 1.8mm;
 border-bottom:.5pt solid var(--line);background:#F6F3EC}
.zwi-group-h b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);letter-spacing:.08em}
.zwi-group-h span{font-size:6pt;color:var(--muted);letter-spacing:.12em}
.zwi-grid{display:grid;grid-template-columns:1fr 1fr}
.zwi-card{--zc:var(--fox-deep);--zcs:#FDF4EE;display:flex;flex-direction:column;gap:.7mm;min-width:0;
 padding:2.8mm 4mm 3mm;border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line)}
.zwi-card:nth-child(2n){border-right:0}
.zwi-card.foxt{--zc:var(--fox-deep);--zcs:#FDF4EE}
.zwi-card.jade{--zc:var(--jade-deep);--zcs:#F1F8F5}
.zwi-card.blue{--zc:#2F5F9E;--zcs:#EFF4FB}
.zwi-card.mute{--zc:#8A8478;--zcs:#F7F5F0}
.zwi-card header{display:flex;align-items:center;gap:1.6mm}
.zwi-no{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--faint);letter-spacing:.04em}
.zwi-tag{display:inline-flex;align-items:center;gap:1mm;margin-left:auto;padding:.2mm 1.3mm;
 border:.5pt solid var(--zc);background:var(--zcs);color:var(--zc);font-size:6pt;font-weight:800;letter-spacing:.1em}
.zwi-tag::before{content:"";width:1.1mm;height:1.1mm;background:var(--zc)}
.zwi-card h5{margin:0;font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);line-height:1.45}
.zwi-val{font-size:7.6pt;line-height:1.7;color:var(--muted);font-weight:500}
.zwi-val b{color:var(--ink2)}
.zwi-desc{margin:.6mm 0 0;font-size:8.4pt;line-height:1.76;color:var(--ink2)}
/* 评分刻度 */
.zs-row{padding:3.4mm 4mm 3.2mm;border-bottom:.5pt solid var(--line)}
.zs-row:last-child{border-bottom:0}
.zs-top{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;margin-bottom:1.8mm}
.zs-top b{font-family:var(--serif);font-size:11.2pt;font-weight:700;color:var(--ink)}
.zs-top b small{margin-left:2mm;font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.zs-num{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1}
.zs-num em{font-style:normal;font-family:var(--num);font-size:8pt;color:var(--muted);margin-left:.6mm}
.zs-track{height:1.8mm;background:#F0ECE4;overflow:hidden}
.zs-track i{display:block;height:100%;background:var(--fox-deep)}
.zs-row:nth-child(2) .zs-track i{background:var(--jade-deep)}
.zs-row:nth-child(3) .zs-track i{background:#8A7436}
.zs-note{margin:1.8mm 0 0;padding-left:4mm;border-left:.5pt solid var(--line);
 font-size:8.2pt;line-height:1.78;color:var(--muted)}
/* 六维画像 */
.zw-six{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}
.zsx-card{display:flex;flex-direction:column;gap:1.4mm;min-width:0;padding:3.2mm 3.4mm;
 border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#fff}
.zsx-card:nth-child(3n){border-right:0}
.zsx-card:nth-last-child(-n+3){border-bottom:0}
.zsx-no{font-family:var(--num);font-size:6.2pt;font-weight:600;color:var(--faint);letter-spacing:.06em}
.zsx-dim{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink);line-height:1.4}
.zsx-main{margin:0;font-family:var(--serif);font-size:9.2pt;font-weight:600;line-height:1.78;color:var(--ink)}
.zsx-evi{margin-top:auto;padding-top:1.4mm;border-top:.5pt dotted var(--line2);
 font-size:7.3pt;line-height:1.7;color:var(--muted)}
/* 三方四正十字 */
.zw-skeleton{padding:4mm}
.zsk-grid{display:grid;grid-template-columns:minmax(0,1fr) 34mm minmax(0,1fr);
 grid-template-rows:auto 34mm auto;gap:0;align-items:stretch}
.zsk-card{display:flex;flex-direction:column;gap:1.2mm;min-width:0;padding:3mm 3.2mm;
 border:.5pt solid var(--line);background:#fff}
.zsk-card.pos-top{grid-column:2;grid-row:1}
.zsk-card.pos-left{grid-column:1;grid-row:2}
.zsk-card.pos-right{grid-column:3;grid-row:2}
.zsk-card.pos-bottom{grid-column:2;grid-row:3}
.zsk-core{grid-column:2;grid-row:2;display:flex;flex-direction:column;align-items:center;
 justify-content:center;gap:.8mm;text-align:center;border:.5pt solid var(--line2);background:#FCFBF8}
.zsk-core span{font-size:6pt;font-weight:700;letter-spacing:.2em;color:var(--muted)}
.zsk-core b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--fox-deep);letter-spacing:.04em}
.zsk-name{display:flex;align-items:baseline;gap:1.6mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.zsk-name b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink)}
.zsk-name em{margin-left:auto;font-style:normal;font-size:6.6pt;color:var(--muted)}
.zsk-stars{font-family:var(--serif);font-size:8.8pt;font-weight:600;line-height:1.62;color:var(--ink2)}
.zsk-role{margin-top:auto;font-size:7.6pt;line-height:1.7;color:var(--muted)}
/* 三关通关 */
.zgg{display:grid;grid-template-columns:29mm minmax(0,1fr) 36mm;gap:0 4mm;align-items:start;
 padding:3mm 4mm;border-bottom:.5pt solid var(--line)}
.zgg:last-child{border-bottom:0}
.zgg:nth-child(even){background:#FCFBF8}
.zgg-head{display:flex;flex-direction:column;gap:1mm}
.zgg-no{font-size:6pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.zgg-head b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink);line-height:1.4}
.zgg-body p{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2.4mm;margin:0 0 .8mm;
 font-size:8.2pt;line-height:1.75;color:var(--ink2)}
.zgg-body p:last-child{margin-bottom:0}
.zgg-body i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);line-height:2}
.zgg-result{display:flex;flex-direction:column;align-items:flex-end;gap:1.6mm;text-align:right}
.zgg-badge{min-width:24mm;padding:.6mm 2mm;border:.5pt solid var(--line2);background:#fff;
 font-style:normal;font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);text-align:center}
.zgg.ji .zgg-badge{border-color:var(--jade-deep);color:var(--jade-deep)}
.zgg.zhong .zgg-badge{border-color:#8A7436;color:#7A631F}
.zgg.xiong .zgg-badge{border-color:var(--cinnabar);color:var(--cinnabar)}
.zgg-meter{width:100%;height:1.6mm;background:#F0ECE4}
.zgg-meter i{display:block;height:100%;background:var(--line2)}
.zgg.ji .zgg-meter i{background:var(--jade-deep)}
.zgg.zhong .zgg-meter i{background:#8A7436}
.zgg.xiong .zgg-meter i{background:var(--cinnabar)}
/* 交叉验证 */
.zwc{display:flex;flex-direction:column;gap:2mm;padding:3mm 4mm;border-bottom:.5pt solid var(--line)}
.zwc.warn,.zwc.consensus{background:#fff!important}
.zwc:last-child{border-bottom:0}
.zwc-head{display:flex;align-items:baseline;flex-wrap:wrap;gap:1.4mm 2mm}
.zwc-no{font-family:var(--num);font-size:6.2pt;color:var(--faint)}
.zwc-head b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink)}
.zwc-verdict{padding:.4mm 1.8mm;border:.5pt solid #8A7436;background:#FBF7EF;color:#7A631F;
 font-size:6.2pt;font-weight:800;letter-spacing:.08em}
.zwc.warn .zwc-verdict{border-color:var(--cinnabar);background:#FDF4F1;color:var(--cinnabar)}
.zwc.consensus .zwc-verdict{border-color:var(--jade-deep);background:#F4FAF7;color:var(--jade-deep)}
.zwc-note{flex:1 1 100%;font-size:7.2pt;line-height:1.6;color:var(--muted)}
.zwc-lanes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0}
.zwc-lanes>div{min-width:0;padding:0 3.6mm;border-left:.5pt solid var(--line);font-size:8pt;line-height:1.75;color:var(--ink2)}
.zwc-lanes>div:first-child{padding-left:0;border-left:0}
.zwc-lanes>div:last-child{padding-right:0}
.zwc-lanes i{display:block;margin-bottom:.8mm;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
/* 四幕人生 */
.zw-acts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.zwa{position:relative;display:flex;flex-direction:column;gap:1.2mm;min-width:0;padding:7.4mm 3.4mm 3.2mm;
 border-right:.5pt solid var(--line)}
.zwa:last-child{border-right:0}
.zwa::before{content:"";position:absolute;left:3.4mm;right:0;top:3mm;height:.5pt;background:var(--line2)}
.zwa::after{content:"";position:absolute;left:3.4mm;top:2.1mm;width:1.8mm;height:1.8mm;background:var(--ink)}
.zwa.current{background:#FDF8F3}
.zwa.current::after{background:var(--fox-deep)}
.zwa-no{min-height:0;padding-left:0;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.zwa-age{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.15;letter-spacing:.01em}
.zwa-stage{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--fox-deep);line-height:1.4}
.zwa-palace{font-size:7.4pt;line-height:1.65;color:var(--muted)}
.zwa-now{align-self:flex-start;margin-top:auto;font-style:normal;font-size:5.8pt;font-weight:800;
 letter-spacing:.12em;color:#fff;background:var(--fox-deep);padding:.5mm 1.4mm}
/* 三着力点 */
.zw-actions{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}
.za-card{display:flex;flex-direction:column;gap:1.6mm;min-width:0;padding:3.2mm 3.6mm 3.4mm;border-right:.5pt solid var(--line)}
.za-card:last-child{border-right:0}
.za-top{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.za-no{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--fox-deep);line-height:1}
.za-top h4{margin:0;font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);line-height:1.4}
.za-f{display:grid;grid-template-columns:18mm minmax(0,1fr);gap:2mm;font-size:8.1pt;line-height:1.75;color:var(--ink2)}
.za-f i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);line-height:2}
.za-f.dodont span{color:var(--cinnabar)}
.za-f.dodont i{color:var(--cinnabar)}
/* 流年编年 */
.zw-years{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.zwy{position:relative;display:flex;flex-direction:column;gap:1.6mm;min-width:0;
 padding:3.4mm 3.2mm 3.2mm;border-right:.5pt solid var(--line)}
.zwy:last-child{border-right:0}
.zwy.current{background:#FDF8F3}
.zwy.current::before{content:"";position:absolute;left:0;right:0;top:0;height:1.8pt;background:var(--fox-deep)}
.zwy-top{display:flex;align-items:baseline;gap:1.6mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.zwy-y{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.1}
.zwy-gz{margin-left:auto;font-size:7pt;font-weight:700;letter-spacing:.08em;color:var(--muted)}
.zwy-meta{font-size:7.6pt;line-height:1.65;color:var(--ink2)}
.zwy-meta i{display:block;font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.08em;color:var(--faint);line-height:1.8}
.zwy-hua{display:flex;flex-wrap:wrap;gap:.8mm 1.4mm;margin-top:.4mm}
.zwy-hua span{display:inline-flex;align-items:center;gap:.8mm;font-size:7pt;color:var(--ink2);white-space:nowrap}
.zwy-hua i{font-style:normal;display:inline-flex;align-items:center;justify-content:center;
 width:3.4mm;height:3.4mm;font-size:5pt;font-weight:800;color:#fff;line-height:1}
.zwy-hua .h-lu i{background:#3E7A68}.zwy-hua .h-quan i{background:#B0483A}
.zwy-hua .h-ke i{background:#8A7436}.zwy-hua .h-ji i{background:#3A4753}
.zwy-tier{align-self:flex-start;padding:.4mm 1.6mm;border:.5pt solid var(--fox);
 background:#fff;color:var(--fox-deep);font-size:6.2pt;font-weight:800;letter-spacing:.1em}
.zwy.current .zwy-tier{border-color:var(--fox-deep);background:var(--fox-deep);color:#fff}
.zwy-note{margin:0;padding-top:1.2mm;border-top:.5pt dotted var(--line2);
 font-size:7.7pt;line-height:1.76;color:var(--muted)}
.zwy-note b{color:var(--ink)}
/* 前事反推 */
.zwr{display:grid;grid-template-columns:22mm 4mm minmax(0,1fr);gap:0 3mm;align-items:stretch;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line)}
.zwr:last-child{border-bottom:0}
.zwr-when{display:flex;flex-direction:column;gap:.4mm}
.zwr-when b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink);line-height:1.2}
.zwr-when span{font-size:6.4pt;letter-spacing:.06em;color:var(--muted)}
.zwr-dot{position:relative;display:flex;justify-content:center}
.zwr-dot::before{content:"";position:absolute;top:2mm;bottom:-2.8mm;width:.5pt;background:var(--line)}
.zwr:last-child .zwr-dot::before{bottom:auto;height:2.6mm}
.zwr-dot i{position:relative;z-index:1;width:1.8mm;height:1.8mm;margin-top:2mm;background:var(--cinnabar)}
.zwr-what h5{display:flex;align-items:center;gap:2mm;margin:0 0 .8mm;
 font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.zwr-what h5 em{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;
 color:var(--muted);border:.5pt solid var(--line2);padding:.1mm 1.2mm}
.zwr-signal{font-size:8.4pt;font-weight:600;line-height:1.7;color:var(--ink2)}
.zwr-note{margin:.6mm 0 0;font-size:8pt;line-height:1.75;color:var(--muted)}
/* 观察刻度尺 */
.zw-future{padding:4mm 4mm 3.4mm}
.zwf-grid{position:relative;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0;padding-top:2mm}
.zwf-grid::before{content:"";position:absolute;left:0;right:0;top:2.6mm;height:.8pt;background:var(--ink)}
.zwf-col{position:relative;min-width:0;padding:0 3mm}
.zwf-col:first-child{padding-left:0}
.zwf-col:last-child{padding-right:0}
.zwf-year{position:relative;display:flex;align-items:baseline;gap:1.4mm;padding-top:5.4mm;margin-bottom:1.4mm}
.zwf-year::before{content:"";position:absolute;left:0;top:1.4mm;width:1.8mm;height:1.8mm;background:#fff;border:1pt solid var(--ink)}
.zwf-year b{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--ink);line-height:1.1}
.zwf-year span{margin-left:auto;font-size:6.6pt;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.zwf-palace{display:block;margin-bottom:1mm;font-style:normal;font-family:var(--serif);
 font-size:9.6pt;font-weight:700;color:var(--fox-deep)}
.zwf-col p{margin:0;font-size:7.8pt;line-height:1.76;color:var(--ink2)}
.zwf-col p b{font:inherit;font-weight:700;color:var(--ink)}
/* 趋吉路线 */
.zwp-row{position:relative;display:grid;grid-template-columns:9mm 18mm minmax(0,1fr);gap:0 3mm;
 align-items:start;padding:3mm 4mm;border-bottom:.5pt solid var(--line)}
.zwp-row:last-child{border-bottom:0}
.zwp-row::before{content:"";position:absolute;left:8.4mm;top:0;bottom:0;width:.5pt;background:var(--line)}
.zwp-node{position:relative;z-index:1;display:flex;justify-content:flex-start}
.zwp-node span{display:inline-flex;align-items:center;justify-content:center;width:5mm;height:5mm;
 background:#fff;border:.5pt solid var(--ink);font-family:var(--num);font-size:5.9pt;font-weight:700;color:var(--ink)}
.zwp-k{padding-top:.4mm;font-size:6.6pt;font-weight:700;letter-spacing:.12em;color:var(--muted);line-height:1.8}
.zwp-body b{display:block;font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.68}
.zwp-body b b{display:inline!important;font:inherit!important;color:inherit!important}
.zwp-body span{display:block;margin-top:.6mm;font-size:7.2pt;line-height:1.65;color:var(--muted)}
@media screen and (max-width:760px){
 .zw-g-item{grid-template-columns:1fr;gap:.6mm}
 .zw-g-item em{border-left:0;padding-left:0}
 .zw-palaces{grid-template-columns:repeat(2,minmax(0,1fr))}
 .zw-palace:nth-child(4n){border-right:.5pt solid var(--line)}
 .zw-palace:nth-child(2n){border-right:0}
 .zw-palace:nth-last-child(-n+4){border-bottom:.5pt solid var(--line)}
 .zw-palace:nth-last-child(-n+2){border-bottom:0}
 .zhf-row{grid-template-columns:1fr;gap:2mm}
 .zhf-line{min-width:20mm}
 .zhf-note{border-left:0;padding-left:0;border-top:.5pt dotted var(--line2);padding-top:1.6mm}
 .zwf-head{display:none}
 .zwf-row{grid-template-columns:1fr;padding:2.8mm 3.4mm}
 .zwf-src{border-right:0;padding:0 0 1.4mm;border-bottom:.5pt solid var(--line)}
 .zwf-cell{border-right:0;padding:1.3mm 0}
 .zg-item{grid-template-columns:19mm minmax(0,1fr)}
 .zg-seal{padding:2.6mm 1mm}
 .zg-cond,.zg-real{grid-template-columns:1fr;gap:.4mm}
 .zw-daxian{grid-template-columns:repeat(2,minmax(0,1fr))}
 .zd-step:nth-child(4n){border-right:.5pt solid var(--line)}
 .zd-step:nth-child(2n){border-right:0}
 .zd-step:nth-last-child(-n+4){border-bottom:.5pt solid var(--line)}
 .zd-step:nth-last-child(-n+2){border-bottom:0}
 .zwi-grid{grid-template-columns:1fr}
 .zwi-card{border-right:0}
 .zw-six{grid-template-columns:1fr}
 .zsx-card{border-right:0}
 .zsx-card:nth-last-child(-n+3){border-bottom:.5pt solid var(--line)}
 .zsx-card:last-child{border-bottom:0}
 .zw-skeleton{padding:3mm}
 .zsk-grid{grid-template-columns:1fr;grid-template-rows:auto}
 .zsk-card.pos-top,.zsk-card.pos-left,.zsk-card.pos-right,.zsk-card.pos-bottom,
 .zsk-core{grid-column:auto;grid-row:auto}
 .zsk-core{order:0;padding:4mm}
 .zsk-card.pos-bottom{order:1}
 .zsk-card.pos-right{order:2}
 .zsk-card.pos-left{order:3}
 .zsk-card.pos-top{order:4}
 .zgg{grid-template-columns:1fr;gap:2mm}
 .zgg-body p{grid-template-columns:12mm minmax(0,1fr)}
 .zgg-result{align-items:flex-start;text-align:left}
 .zgg-meter{width:100%}
 .zwc-lanes{grid-template-columns:1fr;gap:2mm}
 .zwc-lanes>div{padding:0;border-left:0;border-top:.5pt dotted var(--line2);padding-top:1.4mm}
 .zwc-lanes>div:first-child{border-top:0;padding-top:0}
 .zw-acts{grid-template-columns:repeat(2,minmax(0,1fr))}
 .zwa:nth-child(2n){border-right:0}
 .zw-actions{grid-template-columns:1fr}
 .za-card{border-right:0;border-bottom:.5pt solid var(--line)}
 .za-card:last-child{border-bottom:0}
 .zw-years{grid-template-columns:1fr}
 .zwy{border-right:0;border-bottom:.5pt solid var(--line)}
 .zwy:last-child{border-bottom:0}
 .zwr{grid-template-columns:18mm 3mm minmax(0,1fr);gap:0 2mm;padding:2.6mm 3.4mm}
 .zwf-grid{grid-template-columns:1fr;padding-top:0}
 .zwf-grid::before{display:none}
 .zwf-col{padding:2.6mm 0;border-top:.5pt solid var(--line)}
 .zwf-col:first-child{border-top:0}
 .zwf-year{padding-top:0;margin-bottom:1mm}
 .zwf-year::before{display:none}
 .zwp-row{grid-template-columns:8mm 15mm minmax(0,1fr);gap:0 2.4mm;padding:2.8mm 3.4mm}
 .zwp-row::before{left:7.6mm}
}
/* ===== 紫微编辑设计层：盘体铭牌 / 四化飞入谱 / 忌象案卷 ===== */
/* —— 盘体锚点铭牌（表 B：命造 / 盘体 / 运限）—— */
.zw-anchors{margin:3mm 0 5.6mm;border:.5pt solid var(--line2);background:#fff;overflow:hidden}
.zan-band{display:grid;grid-template-columns:22mm minmax(0,1fr);border-bottom:.5pt solid var(--line)}
.zan-band:last-child{border-bottom:0}
.zan-cat{display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:.8mm;
 padding:3mm 3mm;border-right:.5pt solid var(--line);background:#FAFAF8}
.zan-cat b{font-family:var(--serif);font-size:11pt;font-weight:800;color:var(--ink);letter-spacing:.14em;line-height:1.3}
.zan-cat em{font-style:normal;font-family:var(--sans);font-size:5.6pt;font-weight:700;letter-spacing:.2em;color:var(--fox-deep)}
.zan-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 6mm;padding:0 4.4mm}
.zan-cell{min-width:0;padding:3mm 0 2.9mm;border-bottom:.5pt dotted var(--line2)}
.zan-cell:nth-last-child(-n+3){border-bottom:0}
.zan-cell>span{display:flex;align-items:center;gap:1.6mm;margin-bottom:1.1mm;
 font-family:var(--sans);font-size:6.2pt;font-weight:800;letter-spacing:.16em;color:var(--muted);line-height:1.6}
.zan-cell>span::before{content:"";width:1.2mm;height:1.2mm;background:var(--fox-deep);flex:0 0 auto}
.zan-cell>b{display:block;font-family:var(--serif);font-size:9.4pt;font-weight:700;line-height:1.72;color:var(--ink);overflow-wrap:anywhere}
.zan-cell.cur{background:#FDF8F3;box-shadow:inset 2px 0 0 var(--fox-deep);padding-left:2.6mm;padding-right:2mm}
.zan-cell.cur>span{color:var(--fox-deep)}
.zan-cell.cur>span::before{background:var(--fox)}
.zan-pillars{display:flex;flex-wrap:wrap;gap:1.4mm}
.zan-pillars i{display:inline-flex;align-items:center;justify-content:center;min-width:11.4mm;
 padding:1.1mm 1.8mm;border:.5pt solid var(--line2);background:#FAFAF8;
 font-style:normal;font-family:var(--serif);font-size:12.4pt;font-weight:800;letter-spacing:.06em;line-height:1.25;color:var(--ink)}
.zan-pillars i.day{border-color:var(--fox-deep);background:#FDF8F3;color:var(--fox-deep)}
.zan-hualist{display:flex;flex-wrap:wrap;gap:1mm 2.6mm;padding-top:.4mm}
.zan-hua{display:inline-flex;align-items:center;gap:1.2mm;font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink);white-space:nowrap}
.zan-hua em{font-style:normal;display:inline-flex;align-items:center;justify-content:center;
 width:4.4mm;height:4.4mm;font-family:var(--sans);font-size:6.2pt;font-weight:800;color:#fff;line-height:1}
.zan-hua.h-lu em{background:#3E7A68}.zan-hua.h-quan em{background:#B0483A}
.zan-hua.h-ke em{background:#8A7436}.zan-hua.h-ji em{background:#3A4753}
/* —— 四化飞入谱（禄权科忌四联）—— */
.zw-huain{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:3mm 0 5.6mm;
 border:.5pt solid var(--line2);background:#fff;overflow:hidden}
.zhi-col{--hc:#3E7A68;position:relative;display:flex;flex-direction:column;min-width:0;
 padding:0 4mm 4mm;border-right:.5pt solid var(--line);border-top:2px solid var(--hc)}
.zhi-col:last-child{border-right:0}
.zhi-col.h-lu{--hc:#3E7A68}.zhi-col.h-quan{--hc:#B0483A}
.zhi-col.h-ke{--hc:#8A7436}.zhi-col.h-ji{--hc:#3A4753}
.zhi-top{display:flex;align-items:center;justify-content:space-between;gap:2mm;padding:3.2mm 0 2.6mm;border-bottom:.5pt solid var(--line)}
.zhi-stamp{display:inline-flex;align-items:center;gap:1.8mm}
.zhi-stamp i{display:inline-flex;align-items:center;justify-content:center;width:8mm;height:8mm;
 font-style:normal;font-family:var(--serif);font-size:12.5pt;font-weight:800;color:#fff;background:var(--hc);line-height:1}
.zhi-stamp em{font-style:normal;font-family:var(--sans);font-size:6.4pt;font-weight:800;letter-spacing:.14em;color:var(--muted)}
.zhi-no{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--faint);letter-spacing:.04em}
.zhi-star{padding:3.4mm 0 2.4mm;font-family:var(--serif);font-size:20pt;font-weight:800;line-height:1.1;letter-spacing:.08em;color:var(--ink)}
.zhi-meta{margin:0;padding:0}
.zhi-meta div{display:grid;grid-template-columns:15mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.5mm 0;border-bottom:.5pt dotted var(--line2)}
.zhi-meta dt{font-family:var(--sans);font-size:6pt;font-weight:700;letter-spacing:.12em;color:var(--muted);line-height:1.8}
.zhi-meta dd{margin:0;font-family:var(--serif);font-size:9.4pt;font-weight:600;line-height:1.6;color:var(--ink2)}
.zhi-effect{flex:1 1 auto;margin-top:3mm;padding:2.4mm 0 0 3mm;border-top:.5pt solid var(--line);border-left:2px solid var(--hc)}
.zhi-effect .zhi-verdict{display:block;font-family:var(--serif);font-size:11.4pt;font-weight:800;line-height:1.4;letter-spacing:.02em;color:var(--ink)}
.zhi-effect .zhi-verdict.ji{color:var(--jade-deep)}
.zhi-effect .zhi-verdict.xiong{color:var(--cinnabar)}
.zhi-effect .zhi-verdict.cond{color:var(--fox-deep)}
.zhi-effect p{margin:1mm 0 0;font-size:8.5pt;line-height:1.8;color:var(--ink2)}
/* —— 飞星流向图元（.fx-node / .fx-link）：宫位节点 + 忌星箭头 —— */
.fx-route{display:flex;align-items:center;flex-wrap:wrap;gap:1.4mm;min-width:0}
.fx-node{display:inline-flex;align-items:baseline;gap:1mm;padding:.9mm 2.4mm;border:.5pt solid var(--line2);
 background:#FAFAF8;font-family:var(--serif);font-size:9.6pt;font-weight:700;line-height:1.45;color:var(--ink);white-space:nowrap}
.fx-node i{font-style:normal;font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--muted);letter-spacing:.02em}
.fx-node.to{border-color:#E3B7AE;background:#FDF4F1}
.fx-link{display:inline-flex;flex-direction:column;align-items:center;gap:.5mm;min-width:20mm;color:var(--cinnabar)}
.fx-link em{font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:800;letter-spacing:.08em;line-height:1.4;white-space:nowrap}
.fx-arrow{position:relative;display:block;width:19mm;height:.7pt;background:var(--cinnabar)}
.fx-arrow::after{content:"";position:absolute;right:-.2mm;top:-1.1mm;
 border-left:1.9mm solid var(--cinnabar);border-top:1.2mm solid transparent;border-bottom:1.2mm solid transparent}
.fx-route.self .fx-link{color:var(--fox-deep)}
.fx-route.self .fx-arrow{background:var(--fox-deep)}
.fx-route.self .fx-arrow::after{border-left-color:var(--fox-deep)}
.fx-route.self .fx-node.to{border-color:#F0CFA8;background:#FFF6EE}
.fx-mark{display:inline-flex;align-items:center;padding:.2mm 1.4mm;border:.5pt solid var(--cinnabar);
 background:#fff;font-family:var(--sans);font-size:6.2pt;font-weight:800;letter-spacing:.08em;line-height:1.7;color:var(--cinnabar);white-space:nowrap}
.fx-sub{font-family:var(--sans);font-size:6.6pt;color:var(--muted);letter-spacing:.04em}
/* —— 飞星忌象流图（1.3 飞星四化全景）：左题签 + 右流向图 + 注 —— */
.zw-fxmap{margin:3mm 0 5.6mm;border:.5pt solid var(--line2);background:#fff;overflow:hidden}
.fx-item{display:grid;grid-template-columns:36mm minmax(0,1fr);gap:0 5mm;align-items:start;
 padding:3.6mm 4mm 3.4mm;border-bottom:.5pt solid var(--line)}
.fx-item:last-child{border-bottom:0}
.fx-item:nth-of-type(even){background:#FCFBF8}
.fx-side{min-width:0;padding-left:3.2mm;border-left:2px solid var(--cinnabar)}
.fx-item.ji .fx-side{border-left-color:var(--jade-deep)}
.fx-item.fox .fx-side{border-left-color:var(--fox-deep)}
.fx-no{display:block;font-family:var(--num);font-size:6.4pt;font-weight:700;letter-spacing:.06em;color:var(--cinnabar);line-height:1.6}
.fx-title{display:block;margin-top:.6mm;font-family:var(--serif);font-size:11pt;font-weight:800;
 line-height:1.5;letter-spacing:.02em;color:var(--ink)}
.fx-body{min-width:0}
.fx-routes{display:flex;flex-direction:column;gap:1.6mm}
.fx-note{margin:2.4mm 0 0;padding-top:2mm;border-top:.5pt dotted var(--line2);
 font-size:8.4pt;line-height:1.86;color:var(--muted)}
.fx-note b{color:var(--ink2);font-weight:700}
/* —— 忌象流图（5.4 四化派读法）：2×3 流向卡版 —— */
.zw-jixiang{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));margin:3mm 0 5.6mm;
 border-top:.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.zjx-card{display:flex;flex-direction:column;min-width:0;padding:3.6mm 5mm 3.4mm 4mm;border-bottom:.5pt solid var(--line)}
.zjx-card:nth-child(2n){padding-left:5mm;padding-right:4mm;border-left:.5pt solid var(--line)}
.zjx-card:nth-last-child(-n+2){border-bottom:0}
.zjx-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.6mm;margin-bottom:2.2mm;border-bottom:.5pt dashed var(--line2)}
.zjx-no{font-family:var(--num);font-size:6.4pt;font-weight:700;letter-spacing:.06em;color:var(--cinnabar)}
.zjx-name{margin:0;font-family:var(--serif);font-size:11pt;font-weight:800;line-height:1.4;letter-spacing:.02em;color:var(--ink)}
.zjx-seal{margin-left:auto;display:inline-flex;align-items:center;justify-content:center;width:6mm;height:6mm;
 background:var(--cinnabar);color:#fff;font-family:var(--serif);font-size:7.4pt;font-weight:700;font-style:normal;line-height:1}
.zjx-flow{display:flex;flex-direction:column;gap:1.5mm;margin-bottom:2.4mm}
.zjx-read{padding-top:2mm;border-top:.5pt dotted var(--line2)}
.zjx-read b{display:flex;align-items:center;gap:1.8mm;font-family:var(--serif);font-size:10.4pt;
 font-weight:700;line-height:1.5;letter-spacing:.02em;color:var(--ink)}
.zjx-read b::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--cinnabar)}
.zjx-read p{margin:1.2mm 0 0;font-size:8.4pt;line-height:1.82;color:var(--muted)}
/* —— 小限十二岁环（1.5）：6×2 刻度格 + 当前高亮 + 注文 —— */
.zw-xiaoxian{margin:3mm 0 5.6mm;border:.5pt solid var(--line2);background:#fff;overflow:hidden}
.xx-head{display:flex;align-items:baseline;flex-wrap:wrap;gap:1.4mm 3mm;padding:3.2mm 4mm 2.6mm;
 border-bottom:.5pt solid var(--line);background:#FAFAF8}
.xx-head b{font-family:var(--serif);font-size:11pt;font-weight:800;color:var(--ink);letter-spacing:.1em}
.xx-head span{font-family:var(--sans);font-size:7pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.xx-now{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:8.8pt;font-weight:700;
 color:var(--fox-deep);padding-left:2.6mm;border-left:2px solid var(--fox)}
.xx-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr))}
.xx-cell{position:relative;display:flex;flex-direction:column;gap:.8mm;min-width:0;
 padding:2.6mm 3mm 2.8mm;border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line)}
.xx-cell:nth-child(6n){border-right:0}
.xx-cell:nth-last-child(-n+6){border-bottom:0}
.xx-age{font-family:var(--num);font-size:6.4pt;font-weight:700;letter-spacing:.04em;color:var(--muted)}
.xx-pal{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);line-height:1.4}
.xx-cell.cur{background:#FDF8F3;box-shadow:inset 0 2px 0 var(--fox-deep)}
.xx-cell.cur .xx-age,.xx-cell.cur .xx-pal{color:var(--fox-deep)}
.xx-tag{position:absolute;right:2.4mm;top:2.4mm;font-style:normal;font-family:var(--sans);
 font-size:5.8pt;font-weight:800;letter-spacing:.06em;color:var(--cinnabar)}
.xx-note{margin:0;padding:3mm 4mm 3.2mm;border-top:.5pt solid var(--line);
 font-size:8.8pt;line-height:1.9;color:var(--ink2)}
.xx-note b{color:var(--ink);font-weight:700}
/* —— 格局成色谱（四处格局怎么读）：朱/青/赭定级牌 + 成色刻度 + 格局评断 —— */
.zw-gejupu{margin:3mm 0 5.6mm;border-top:.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.gj-item{--gc:var(--fox-deep);display:grid;grid-template-columns:38mm minmax(0,1fr);gap:0 5mm;
 align-items:start;padding:3.8mm 4mm 3.6mm;border-bottom:.5pt solid var(--line)}
.gj-item:last-child{border-bottom:0}
.gj-item:nth-of-type(even){background:#FCFBF8}
.gj-item.ji{--gc:var(--jade-deep)}
.gj-item.xiong{--gc:var(--cinnabar)}
.gj-item.zhong{--gc:var(--fox-deep)}
.gj-plate{display:flex;flex-direction:column;gap:1.8mm;padding-left:3.2mm;border-left:2px solid var(--gc)}
.gj-no{font-family:var(--num);font-size:6.4pt;font-weight:700;letter-spacing:.06em;color:var(--gc);line-height:1.5}
.gj-seal{align-self:flex-start;padding:.4mm 2.2mm;background:var(--gc);color:#fff;font-family:var(--serif);
 font-size:8.6pt;font-weight:800;letter-spacing:.14em;line-height:1.65}
.gj-meter{position:relative;height:2.2mm;background:#F1EEE8;overflow:hidden}
.gj-meter i{display:block;height:100%;background:var(--gc)}
.gj-meter::after{content:"";position:absolute;inset:0;
 background:repeating-linear-gradient(90deg,transparent 0 calc(10% - .5pt),#fff calc(10% - .5pt) 10%)}
.gj-meter-cap{font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;
 letter-spacing:.16em;color:var(--muted)}
.gj-main{min-width:0}
.gj-title{margin:0 0 1.4mm;font-family:var(--serif);font-size:11.4pt;font-weight:800;
 line-height:1.55;letter-spacing:.02em;color:var(--ink)}
.gj-body{font-size:9pt;line-height:1.92;color:var(--ink2);text-align:justify;text-justify:inter-ideograph}
.gj-body b{color:var(--ink);font-weight:700}
@media screen and (max-width:760px){
 .gj-item{grid-template-columns:1fr;gap:2.4mm}
 .gj-plate{flex-direction:row;align-items:center;flex-wrap:wrap;gap:2mm;padding-left:0;border-left:0;
  border-top:2px solid var(--gc);padding-top:2mm}
 .gj-meter{flex:1 1 100%;order:5}
 .gj-meter-cap{order:6}
 .xx-grid{grid-template-columns:repeat(3,minmax(0,1fr))}
 .xx-cell:nth-child(6n){border-right:.5pt solid var(--line)}
 .xx-cell:nth-child(3n){border-right:0}
 .xx-cell:nth-last-child(-n+6){border-bottom:.5pt solid var(--line)}
 .xx-cell:nth-last-child(-n+3){border-bottom:0}
 .zan-band{grid-template-columns:1fr}
 .zan-cat{flex-direction:row;align-items:center;gap:2mm;border-right:0;border-bottom:.5pt solid var(--line);padding:2.2mm 3.4mm}
 .zan-grid{grid-template-columns:repeat(2,minmax(0,1fr));padding:0 3.4mm;gap:0 4mm}
 .zan-cell:nth-last-child(-n+3){border-bottom:.5pt dotted var(--line2)}
 .zan-cell:nth-last-child(-n+2){border-bottom:0}
 .zw-huain{grid-template-columns:repeat(2,minmax(0,1fr))}
 .zhi-col:nth-child(2n){border-right:0}
 .zhi-col:nth-child(-n+2){border-bottom:.5pt solid var(--line)}
 .fx-item{grid-template-columns:1fr;gap:2.4mm}
 .fx-side{padding-left:0;border-left:0;border-top:2px solid var(--cinnabar);padding-top:2mm}
 .zw-jixiang{grid-template-columns:1fr}
 .zjx-card,.zjx-card:nth-child(2n){padding:3.2mm 3.6mm;border-left:0;border-bottom:.5pt solid var(--line)}
 .zjx-card:nth-last-child(-n+2){border-bottom:.5pt solid var(--line)}
 .zjx-card:last-child{border-bottom:0}
}
"""

GEN_CSS = r"""
/* ===== 信息图层 B：通用术法信息图 ===== */
.at-dossiers{display:grid;grid-template-columns:repeat(auto-fit,minmax(56mm,1fr));gap:4.6mm 6mm;
 margin:3mm 0 5.6mm;padding:0;border:0;background:#fff}
.at-dossier{display:flex;flex-direction:column;min-width:0;padding:3.2mm 0 3mm;
 border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.at-dossier.ji{border-top-color:var(--jade-deep)}
.at-dossier.xiong{border-top-color:var(--cinnabar)}
.at-dossier header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.5mm;margin-bottom:1.2mm;
 border-bottom:.5pt solid var(--line)}
.at-d-no{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--fox-deep);letter-spacing:.05em}
.at-dossier header b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink);line-height:1.45}
.at-fields{display:grid;grid-template-columns:minmax(0,1fr);gap:0;min-width:0}
.at-fields.cols2{grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:4mm}
.at-f{display:grid;grid-template-columns:16mm minmax(0,1fr);gap:2mm;align-items:baseline;min-width:0;
 padding:1.5mm 0;border-bottom:.5pt dotted var(--line2);font-size:8.4pt;line-height:1.72;color:var(--ink2)}
.at-fields.cols2 .at-f{grid-template-columns:minmax(0,1fr);gap:.2mm}
.at-f:last-child{border-bottom:0}
.at-f i{font-style:normal;font-size:6.1pt;font-weight:700;letter-spacing:.08em;color:var(--faint);line-height:1.8}
.at-f span{overflow-wrap:anywhere}
.at-f.warn,.at-f.good{background:transparent;border:0;border-bottom:.5pt dotted var(--line2);
 border-radius:0;padding:1.5mm 0;margin:0;font-size:8.4pt;line-height:1.72}
.at-f.warn span,.at-f.warn i{color:var(--cinnabar)}
.at-f.good span{color:var(--jade-deep)}
.at-f b{color:var(--ink)}
.at-metric .at-algo{padding:1.8mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.7;color:var(--muted)}
.at-metric .at-algo i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.8mm}
.at-metric .at-score{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;padding-top:2mm}
.at-metric .at-score>span{font-family:var(--serif);font-size:24pt;font-weight:700;color:var(--ink);line-height:1}
.at-metric .at-score em{font-style:normal;font-family:var(--serif);font-size:9.4pt;font-weight:600;
 color:var(--fox-deep);text-align:right;line-height:1.5}
.at-mosaic{display:grid;grid-template-columns:repeat(auto-fit,minmax(46mm,1fr));gap:0 6mm;
 margin:3mm 0 5.6mm;padding:0;border:0;background:#fff}
.at-tile{display:flex;flex-direction:column;gap:.8mm;min-width:0;padding:3mm 0 3.2mm;
 border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.at-tile>i{font-style:normal;font-family:var(--sans);font-size:6.4pt;font-weight:700;
 letter-spacing:.14em;color:var(--muted);line-height:1.7}
.at-tile>b{font-family:var(--serif);font-size:10.4pt;font-weight:600;color:var(--ink);line-height:1.65}
.at-note{margin-top:.8mm;padding-top:.8mm;border-top:.5pt dotted var(--line2);
 font-size:7.4pt;line-height:1.7;color:var(--muted)}
.at-seals{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);
 background:#fff;overflow:hidden}
.at-seal{display:grid;grid-template-columns:26mm minmax(0,1fr);border-bottom:.5pt solid var(--line)}
.at-seal:last-child{border-bottom:0}
.at-seal-mark{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1mm;
 padding:3mm 2mm;text-align:center;border-right:.5pt solid var(--line);background:#fff}
.at-seal-mark b{font-family:var(--serif);font-size:11pt;font-weight:700;line-height:1.35;color:var(--ink)}
.at-seal-mark b::before{content:"";display:block;width:3.2mm;height:.7mm;margin:0 auto 1.6mm;
 background:currentColor;opacity:.5}
.at-seal-mark span{font-size:6pt;line-height:1.5;color:var(--muted)}
.at-seal.ji .at-seal-mark b{color:var(--jade-deep)}
.at-seal.zhong .at-seal-mark b{color:var(--fox-deep)}
.at-seal.xiong .at-seal-mark b{color:var(--cinnabar)}
.at-seal-body{padding:2.8mm 4mm 3mm;min-width:0}
.at-seal-body h4{margin:0 0 1.4mm;font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink)}
.at-seal-body .at-fields{grid-template-columns:repeat(auto-fit,minmax(40mm,1fr));gap:0 5mm}
.at-seal-body .at-f{display:block;padding:1.4mm 0}
.at-seal-body .at-f i{display:block;margin-bottom:.2mm}
.at-seal.long .at-seal-mark b{font-size:10pt;line-height:1.55}
.at-seal-verdict{margin:0 0 1.6mm;padding-bottom:1.6mm;border-bottom:.5pt dotted var(--line2);
 font-family:var(--serif);font-size:10.6pt;font-weight:600;line-height:1.78;color:var(--ink)}
.at-seal-verdict em{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.14em;
 color:var(--faint);font-family:var(--sans);margin-right:2mm;vertical-align:.12em}
.at-seal-verdict small{display:inline;font-size:7.6pt;font-weight:400;color:var(--muted)}
.at-seal-verdict b{font-weight:700}
.at-seal.long .at-seal-body .at-fields{margin-top:0}
.at-ss{display:flex;flex-direction:column;gap:0;margin:3mm 0 5.6mm;
 border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;overflow:hidden}
.at-ss-group{display:grid;grid-template-columns:28mm minmax(0,1fr);border-bottom:.5pt solid var(--line)}
.at-ss-group.no-cat{grid-template-columns:minmax(0,1fr)}
.at-ss-group:last-child{border-bottom:0}
.at-ss-cat2{display:flex;flex-direction:column;justify-content:center;gap:1mm;padding:3mm 4mm;
 border-right:.5pt solid var(--line);background:#fff;font-family:var(--serif);font-size:10pt;
 font-weight:700;color:var(--ink)}
.at-ss-cat2::before{content:"";width:1.4mm;height:1.4mm;background:var(--fox-deep);display:block}
.at-ss-grid{display:grid;grid-template-columns:1fr 1fr;gap:0}
.at-ss-card{display:flex;flex-wrap:wrap;align-items:baseline;gap:.8mm 2mm;min-width:0;
 padding:2.6mm 3.6mm;border-bottom:.5pt dotted var(--line2);border-right:.5pt solid var(--line)}
.at-ss-card:nth-child(2n){border-right:0}
.at-ss-card::before{content:"";width:1.6mm;height:1.6mm;background:var(--fox-deep);flex:0 0 auto;align-self:center}
.at-ss-card.ji::before{background:var(--jade-deep)}
.at-ss-card.xiong::before{background:var(--cinnabar)}
.at-ss-card h5{margin:0;font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink);line-height:1.45}
.at-ss-pos2{font-style:normal;font-size:6.6pt;font-weight:700;color:var(--muted);
 border:.5pt solid var(--line2);padding:.1mm 1.2mm}
.at-ss-meta2{flex:1 1 100%;display:flex;flex-wrap:wrap;gap:.4mm 4mm;font-size:7.6pt;line-height:1.7;color:var(--muted)}
.at-ss-meta2 i{font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1mm}
.at-ranks{display:flex;flex-direction:column;margin:3mm 0 5.6mm;
 border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.at-rank{display:grid;grid-template-columns:24mm 28mm minmax(0,1fr);gap:0 4mm;align-items:baseline;
 padding:3mm 0;border-bottom:.5pt solid var(--line)}
.at-rank:last-child{border-bottom:0}
.at-rank-no{display:inline-flex;align-items:center;justify-content:center;justify-self:start;
 min-width:14mm;padding:.5mm 1.8mm;border:.5pt solid var(--fox);color:var(--fox-deep);
 font-family:var(--serif);font-size:9.4pt;font-weight:700;background:#fff;text-align:center;white-space:nowrap}
.at-rank:first-child .at-rank-no{background:var(--fox-deep);border-color:var(--fox-deep);color:#fff}
.at-rank-where{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--ink)}
.at-rank-meta{display:flex;flex-wrap:wrap;gap:.4mm 4mm;font-size:8pt;line-height:1.75;color:var(--ink2)}
.at-rank-meta i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1mm}
.at-pcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(56mm,1fr));gap:4.4mm 6mm;
 margin:3mm 0 5.6mm}
.at-pcard{display:flex;flex-direction:column;min-width:0;padding:3.2mm 0 3mm;
 border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.at-pcard.ji{border-top-color:var(--jade-deep)}
.at-pcard.xiong{border-top-color:var(--cinnabar)}
.at-pcard header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.at-pcard header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
.at-pcard header span{margin-left:auto;font-size:6.8pt;color:var(--muted)}
.at-pcard .at-plines{display:flex;flex-direction:column;gap:.8mm;padding-top:1.6mm;
 font-size:8.2pt;line-height:1.75;color:var(--ink2)}
.at-pcard .at-plines .pd-line{display:flex;flex-wrap:wrap;align-items:baseline;gap:.3mm 1.6mm}
.at-pcard .at-plines .pd-k{font-size:6pt;color:var(--faint);font-weight:700;letter-spacing:.08em}
.at-pcard .at-plines .pd-v{color:var(--ink);font-weight:600;margin-right:1.8mm}
.at-pcard .at-plines .pd-bad b{color:var(--cinnabar);border-bottom:.5pt solid var(--cinnabar)}
.at-years{display:grid;grid-template-columns:repeat(auto-fit,minmax(44mm,1fr));gap:4mm 6mm;margin:3mm 0 5.6mm}
.at-year{display:flex;flex-direction:column;min-width:0;padding:3.2mm 0 3mm;position:relative;
 border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.at-year.current{border-top-color:var(--fox-deep);background:#fff}
.at-year.current header b{color:var(--fox-deep)}
.at-year header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;margin-bottom:1mm;
 border-bottom:.5pt solid var(--line)}
.at-year header b{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.1}
.at-year header span{margin-left:auto;font-size:6.8pt;font-weight:700;color:var(--muted)}
.at-year .at-f{grid-template-columns:1fr;gap:.1mm;padding:1.3mm 0;font-size:7.9pt}
.at-year .at-f i{margin-bottom:.1mm}
.zwr-signal i,.zd-star i,.zd-note i,.zwf-m i{font-style:normal;font-size:5.9pt;font-weight:700;
 letter-spacing:.04em;color:var(--faint);margin-right:1mm}
.zwf-m{display:block;margin-top:.6mm}
.zwf-m b{display:inline!important;margin:0!important}
@media screen and (max-width:760px){
 .at-dossiers,.at-mosaic,.at-pcards,.at-years{grid-template-columns:1fr}
 .at-fields.cols2{grid-template-columns:1fr 1fr}
 .at-seal{grid-template-columns:20mm minmax(0,1fr)}
 .at-seal-mark{padding:2.6mm 1mm}
 .at-seal-body{padding:2.6mm 3mm}
 .at-ss-group{grid-template-columns:1fr}
 .at-ss-cat2{border-right:0;border-bottom:.5pt solid var(--line);flex-direction:row;align-items:center;
 justify-content:flex-start;gap:2mm;padding:2.4mm 3.4mm}
 .at-ss-grid{grid-template-columns:1fr}
 .at-ss-card{border-right:0;padding:2.4mm 3.4mm}
 .at-rank{grid-template-columns:18mm minmax(0,1fr);gap:.8mm 2.4mm;padding:2.6mm 0}
 .at-rank-meta{grid-column:1 / -1}
 .zd-step,.zwa,.zwy{border-right:0}
}
"""


def txt(el):
    return el.get_text("", strip=True) if el else ""


def inner(el):
    return "".join(str(c) for c in el.contents).strip() if el else ""


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", str(s or ""))


def esc(s):
    return (str(s or "").replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def plain(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)) if el else ""


def field_val(sp):
    v = inner(sp)
    return re.sub(r"^\s*<i\b[^>]*>.*?</i>\s*", "", v, flags=re.S | re.I)


def tone_of(word):
    w = strip_tags(word)
    if re.search(r"大凶|凶|破|败|失|绝|死|忌|煞|滞|阻", w) and not re.search(r"吉|成|旺|得", w):
        return "xiong"
    if re.search(r"大吉|吉|成|旺|得|通|生", w):
        return "ji"
    return "zhong"


def verdict_tone(verdict):
    """按判定句语义定色：不成立/未定 → 中性；成立/确定/一致 → 青玉；凶忌破败 → 朱砂。"""
    v = strip_tags(verdict)
    if re.search(r"不成立|未成立|不成|无成|未定|不作断|未给", v):
        return "zhong"
    if re.search(r"成立|确定|一致|可复算", v):
        return "ji"
    if re.search(r"凶|忌|破|败|不利", v):
        return "xiong"
    return "zhong"


def replace(el, fragment):
    new = BeautifulSoup(fragment, "html.parser").find()
    assert new is not None, fragment[:120]
    if el is None or el.parent is None:
        return
    el.replace_with(new)


# ---------------- 通用构建器 ----------------
GNAME = {"foxt": ("决定级", "DECISIVE"), "jade": ("修正级", "ADJUST"),
         "blue": ("取象级", "IMAGE"), "mute": ("刻度级", "SCALE")}


def impact_html(el, title="影响权重图谱", sub="按决定力分层"):
    groups = {"foxt": [], "jade": [], "blue": [], "mute": []}
    for i, row in enumerate(el.select(".imp-row"), 1):
        h = row.select_one(".imp-h")
        if not h:
            continue
        name = txt(h.find("b"))
        val = field_val(h.find("span")) if h.find("span") else ""
        tag_el = row.select_one(".imp-tag")
        tag = txt(tag_el) if tag_el else ""
        tcls = "mute"
        for c in ("foxt", "jade", "blue", "mute"):
            if tag_el and c in (tag_el.get("class") or []):
                tcls = c
        desc_el = row.select_one(".imp-b > span:not(.imp-tag)")
        desc = inner(desc_el) if desc_el else ""
        groups[tcls].append((i, tag, name, val, desc))
    counts = {k: len(v) for k, v in groups.items()}
    total = sum(counts.values())
    if not total:
        return None
    bar = "".join(f'<i class="{k}" style="flex:{counts[k]}"></i>'
                  for k in ("foxt", "jade", "blue", "mute") if counts[k])
    legend = "".join(
        f'<span class="{k}"><i></i>{GNAME[k][0]} <b>{counts[k]}</b></span>'
        for k in ("foxt", "jade", "blue", "mute") if counts[k])
    out = [f'<div class="zwi-spectrum"><div class="zwi-spec-top"><b>{esc(title)}</b>'
           f'<span>共 {total} 项盘面因素 · {esc(sub)}</span></div>'
           f'<div class="zwi-bar">{bar}</div><div class="zwi-legend">{legend}</div></div>']
    for k in ("foxt", "jade", "blue", "mute"):
        if not groups[k]:
            continue
        cards = "".join(
            f'<article class="zwi-card {k}"><header><span class="zwi-no">{i:02d}</span>'
            f'<span class="zwi-tag">{esc(tag)}</span></header><h5>{esc(name)}</h5>'
            f'<span class="zwi-val">{val}</span><p class="zwi-desc">{desc}</p></article>'
            for i, tag, name, val, desc in groups[k])
        out.append(f'<section class="zwi-group"><div class="zwi-group-h"><b>{GNAME[k][0]}</b>'
                   f'<span>{GNAME[k][1]} · {len(groups[k])} 项</span></div>'
                   f'<div class="zwi-grid">{cards}</div></section>')
    return f'<div class="zw-impact">{"".join(out)}</div>'


def dossier_html(cards, metric=False):
    """cards: list of dict(title, fields=[(label, value_html)], tone=None)"""
    if metric and all(any(k == "得分" for k, _ in c["fields"]) for c in cards):
        out = []
        for i, c in enumerate(cards, 1):
            fmap = {k: v for k, v in c["fields"]}
            algo = fmap.get("算法", "")
            score = strip_tags(fmap.get("得分", "")) or "—"
            concl = fmap.get("结论", fmap.get("结果", ""))
            out.append(
                f'<article class="at-dossier at-metric"><header><span class="at-d-no">{i:02d}</span>'
                f'<b>{esc(c["title"])}</b></header>'
                f'{f"<div class=at-algo><i>算法</i>{algo}</div>" if algo else ""}'
                f'<div class="at-score"><span>{esc(score)}</span>'
                f'<em>{esc(strip_tags(concl))}</em></div></article>')
        return f'<div class="at-dossiers">{"".join(out)}</div>'
    out = []
    for i, c in enumerate(cards, 1):
        fields = c["fields"]
        cols = " cols2" if len(fields) >= 5 else ""
        rows = []
        for k, v in fields:
            kp = strip_tags(k)
            cls = "at-f"
            if re.search(r"不要|忌|风险|不宜|避", kp) and not re.search(r"喜|宜", kp):
                cls += " warn"
            elif re.search(r"结论|宜|建议", kp) and len(kp) <= 4:
                cls += " good"
            rows.append(f'<div class="{cls}"><i>{esc(kp)}</i><span>{v}</span></div>')
        tone = c.get("tone")
        cls = "at-dossier" + (f" {tone}" if tone in ("ji", "xiong") else "")
        out.append(f'<article class="{cls}"><header><span class="at-d-no">{i:02d}</span>'
                   f'<b>{esc(c["title"])}</b></header>'
                   f'<div class="at-fields{cols}">{"".join(rows)}</div></article>')
    return f'<div class="at-dossiers">{"".join(out)}</div>'


# ---------------- 各类组件转换 ----------------

def do_imp(soup):
    for el in list(soup.select(".imp-list")):
        h = impact_html(el)
        if h:
            replace(el, h)


def do_fc(soup):
    for fg in list(soup.select(".fc-grid")):
        cards = []
        for c in fg.select("article.fc"):
            title = txt(c.header)
            fields = []
            for f in c.select(".fc-f"):
                i = f.find("i")
                sp = f.find("span")
                fields.append((txt(i), inner(sp) if sp else ""))
            cards.append({"title": title, "fields": fields})
        if not cards:
            continue
        is_metric = "fc-metric" in (fg.get("class") or [])
        # 四化流转特例
        if all(title in ("化禄", "化权", "化科", "化忌") for _, title, *_ in [(0, c["title"]) for c in cards]):
            hmap = {"化禄": ("禄", "lu"), "化权": ("权", "quan"), "化科": ("科", "ke"), "化忌": ("忌", "ji")}
            rows = []
            ok = True
            for c in cards:
                fm = {k: v for k, v in c["fields"]}
                if "星曜" not in fm or "落宫" not in fm:
                    ok = False; break
                ch, cl = hmap[c["title"]]
                star = strip_tags(fm.get("星曜", ""))
                pal_raw = strip_tags(fm.get("落宫", ""))
                m = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", pal_raw)
                pal, br = (m.group(1), m.group(2)) if m else (pal_raw, "")
                role = strip_tags(fm.get("落宫宫职", ""))
                rows.append(
                    f'<div class="zhf-row h-{cl}"><div class="zhf-stamp"><i>{ch}</i><span>{esc(c["title"])}</span></div>'
                    f'<div class="zhf-route"><b class="zhf-star">{esc(star)}</b><span class="zhf-line"><em>→</em></span>'
                    f'<span class="zhf-palace">{esc(pal)}{f"<small>{esc(br)}</small>" if br else ""}</span></div>'
                    f'<div class="zhf-note"><span class="zhf-role">{esc(role)}</span>'
                    f'<p>{fm.get("主什么", "")}</p></div></div>')
            if ok and rows:
                replace(fg, f'<div class="zw-huaflow">{"".join(rows)}</div>')
                continue
        replace(fg, dossier_html(cards, metric=is_metric))


def do_kv(soup):
    for tb in list(soup.select(".tb-kv")):
        items = []
        for it in tb.select(".tb-kv-item"):
            lab_el = it.find("i")
            val_el = it.find("b")
            note_el = it.find(class_="tb-kv-note")
            if not lab_el or not val_el:
                continue
            items.append((txt(lab_el), inner(val_el), inner(note_el) if note_el else ""))
        if len(items) < 2:
            continue
        # 1) rating bars
        score_items = [x for x in items if re.fullmatch(r"\d+(?:\.\d+)?\s*/\s*\d+(?:\.\d+)?",
                                                      strip_tags(x[1]).strip())]
        if len(score_items) >= 2 and len(score_items) >= len(items) - 1:
            rows = []
            for lab, val, note in items:
                vtxt = strip_tags(val).strip()
                m = re.match(r"^(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)$", vtxt)
                if not m:
                    continue
                num, den = float(m.group(1)), float(m.group(2)) or 1.0
                pct = max(0, min(100, round(num / den * 100)))
                lab_plain = strip_tags(lab)
                m2 = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", lab_plain)
                lname, lsub = (m2.group(1), m2.group(2)) if m2 else (lab_plain, "")
                rows.append(
                    f'<div class="zs-row"><div class="zs-top"><b>{esc(lname)}<small>{esc(lsub)}</small></b>'
                    f'<span class="zs-num">{esc(m.group(1))}<em>/{esc(m.group(2))}</em></span></div>'
                    f'<div class="zs-track"><i style="width:{pct}%"></i></div>'
                    f'<p class="zs-note">{note}</p></div>')
            if rows:
                replace(tb, f'<div class="zw-scores">{"".join(rows)}</div>')
                continue
        # 2) six-dimension profile
        vals_plain = [strip_tags(x[1]) for x in items]
        if (4 <= len(items) <= 6 and
                sum(1 for x in vals_plain if len(x) >= 12) >= len(items) - 1 and
                all(len(strip_tags(x[0])) <= 4 for x in items) and
                sum(1 for x in vals_plain if "——" in x) >= 2):
            cards = []
            for i, (lab, val, note) in enumerate(items, 1):
                pl = strip_tags(val)
                if "——" in pl:
                    main, evi = pl.split("——", 1)
                else:
                    main, evi = pl, ""
                cards.append(
                    f'<article class="zsx-card"><span class="zsx-no">{i:02d}</span>'
                    f'<b class="zsx-dim">{esc(strip_tags(lab))}</b>'
                    f'<p class="zsx-main">{esc(main.strip())}</p>'
                    f'{f"<span class=zsx-evi>{esc(evi.strip())}</span>" if evi.strip() else ""}</article>')
            replace(tb, f'<div class="zw-six">{"".join(cards)}</div>')
            continue
        # 3) mosaic tiles
        tiles = []
        for lab, val, note in items:
            tiles.append(f'<article class="at-tile"><i>{esc(strip_tags(lab))}</i>'
                         f'<b>{val}</b>'
                         f'{f"<span class=at-note>{note}</span>" if note else ""}</article>')
        replace(tb, f'<div class="at-mosaic">{"".join(tiles)}</div>')


def do_rcs(soup):
    for rcs in list(soup.select(".tb-rcs")):
        cls = rcs.get("class") or []
        if "tb-pillars" in cls:
            continue  # 八字四柱保留专用竖排盘
        records = []
        keys = []
        for rc in rcs.select(".tb-rc"):
            key_el = rc.find(class_="tb-rc-k")
            key = txt(key_el) if key_el else "—"
            keys.append(key)
            fields = []
            for sp in rc.select(".tb-rc-body span"):
                fields.append((txt(sp.find("i")), field_val(sp)))
            records.append({"title": key, "fields": fields})
        if not records:
            continue
        if "tb-rcs-years" in cls or (len(records) >= 2 and all(re.fullmatch(r"\d{4}", k.strip()) for k in keys)):
            cards = []
            for rec in records:
                key = rec["title"]
                gz = ""
                rows = []
                for k, v in rec["fields"]:
                    if k.strip() == "干支" and not gz:
                        gz = strip_tags(v)
                    else:
                        rows.append(f'<div class="at-f"><i>{esc(strip_tags(k))}</i><span>{v}</span></div>')
                cur = key.strip() == "2026"
                cards.append(
                    f'<article class="at-year{" current" if cur else ""}">'
                    f'<header><b>{esc(key)}</b><span>{esc(gz)}</span></header>'
                    f'<div class="at-fields">{"".join(rows)}</div></article>')
            replace(rcs, f'<div class="at-years">{"".join(cards)}</div>')
            continue
        cards = []
        for rec in records:
            tone = None
            for k, v in rec["fields"]:
                if "吉凶" in strip_tags(k):
                    t = tone_of(strip_tags(v))
                    if t in ("ji", "xiong"):
                        tone = t
            cards.append({"title": rec["title"], "fields": rec["fields"], "tone": tone})
        replace(rcs, dossier_html(cards))


def do_vds(soup):
    for vds in list(soup.select(".tb-vds")):
        rows = []
        for vd in vds.select(".tb-vd"):
            tone = "zhong"
            for t in ("ji", "xiong", "zhong"):
                if t in (vd.get("class") or []):
                    tone = t
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            btxt = txt(badge) if badge else ""
            m = re.match(r"^([^（(]+?)(?:[（(](.*)[）)])?$", btxt)
            verdict, bnote = (m.group(1).strip(), (m.group(2) or "").strip()) if m else (btxt, "")
            if verdict:
                tone = verdict_tone(verdict)
            fields = []
            for sp in vd.select(".tb-rc-body span"):
                fields.append((txt(sp.find("i")), field_val(sp)))
            if not title and not fields:
                continue
            frows = "".join(f'<div class="at-f"><i>{esc(strip_tags(k))}</i><span>{v}</span></div>'
                            for k, v in fields)
            if len(verdict) > 8 or len(bnote) > 8:
                # 判定句较长：印章栏改承标题，判定句升为正文导语
                mark_txt = title or verdict or "—"
                lead = f'<em>判</em>{esc(verdict)}'
                if bnote:
                    lead += f'<small>（{esc(bnote)}）</small>'
                rows.append(
                    f'<div class="at-seal long {tone}"><div class="at-seal-mark"><b>{esc(mark_txt)}</b></div>'
                    f'<div class="at-seal-body"><p class="at-seal-verdict">{lead}</p>'
                    f'<div class="at-fields">{frows}</div></div></div>')
                continue
            rows.append(
                f'<div class="at-seal {tone}"><div class="at-seal-mark"><b>{esc(verdict) or "—"}</b>'
                f'<span>{esc(bnote)}</span></div>'
                f'<div class="at-seal-body"><h4>{esc(title)}</h4>'
                f'<div class="at-fields">{frows}</div></div></div>')
        if rows:
            replace(vds, f'<div class="at-seals">{"".join(rows)}</div>')


def do_jr(soup):
    for jr in list(soup.select(".tb-jr")):
        nodes = []
        for node in jr.select(".tb-jr-node"):
            card = node.select_one(".tb-jr-card")
            if not card:
                continue
            bt = card.find("b", recursive=False) or card.find("b")
            title = txt(bt)
            age_el = card.find(class_="tb-jr-age")
            year_el = card.find(class_="tb-jr-year")
            age = txt(age_el) if age_el else ""
            year = txt(year_el) if year_el else ""
            metas = []
            for sp in card.select(".tb-jr-meta span"):
                metas.append((txt(sp.find("i")), field_val(sp)))
            tone = next((t for t in ("ji", "xiong", "zhong") if t in (node.get("class") or [])), "zhong")
            nodes.append({"title": title, "age": age, "year": year, "metas": metas, "tone": tone})
        if not nodes:
            continue
        has_year = sum(1 for n in nodes if n["year"]) >= max(1, len(nodes) // 2)
        has_age = sum(1 for n in nodes if n["age"]) >= max(1, len(nodes) // 2)
        ranges = sum(1 for n in nodes if re.search(r"\d+\s*[-–—~]\s*\d+", n["age"])) >= max(1, len(nodes) // 2)
        if has_year and has_age:
            # 前事/流年验证轴
            rows = []
            for n in nodes:
                metas = n["metas"]
                sig = "；".join(f'<i>{esc(k)}</i>{v}' for k, v in metas[:1])
                rest = "；".join(f'<i>{esc(k)}</i>{v}' for k, v in metas[1:])
                age_txt = f"{n['age']} 岁" if n["age"] else ""
                rows.append(
                    f'<div class="zwr"><div class="zwr-when"><b>{esc(n["year"])}</b>'
                    f'<span>{esc(age_txt)}</span></div><div class="zwr-dot"><i></i></div>'
                    f'<div class="zwr-what"><h5>{esc(n["title"])}</h5>'
                    f'<div class="zwr-signal">{sig}</div>'
                    f'{f"<p class=zwr-note>{rest}</p>" if rest else ""}</div></div>')
            replace(jr, f'<div class="zw-retro">{"".join(rows)}</div>')
        elif has_year:
            if len(nodes) <= 5:
                cols = []
                for n in nodes:
                    gz = ""
                    rest = []
                    for k, v in n["metas"]:
                        if k.strip() == "干支" and not gz:
                            gz = strip_tags(v)
                        else:
                            rest.append(f'<span class="zwf-m"><i>{esc(strip_tags(k))}</i>{v}</span>')
                    cols.append(
                        f'<article class="zwf-col"><div class="zwf-year"><b>{esc(n["year"])}</b>'
                        f'<span>{esc(gz)}</span></div>'
                        f'<em class="zwf-palace">{esc(n["title"])}</em>'
                        f'<p>{"".join(rest)}</p></article>')
                replace(jr, f'<div class="zw-future"><div class="zwf-grid">{"".join(cols)}</div></div>')
            else:
                cards = []
                for n in nodes:
                    rows = "".join(f'<div class="at-f"><i>{esc(strip_tags(k))}</i><span>{v}</span></div>'
                                   for k, v in n["metas"])
                    title_row = (f'<div class="at-f"><i>宫位</i>'
                                 f'<span>{esc(n["title"])}</span></div>') if n["title"] else ""
                    cards.append(f'<article class="at-year"><header><b>{esc(n["year"])}</b></header>'
                                 f'<div class="at-fields">{title_row}{rows}</div></article>')
                replace(jr, f'<div class="at-years">{"".join(cards)}</div>')
        elif has_age and ranges:
            if len(nodes) <= 4:
                acts = []
                for n in nodes:
                    vals = [strip_tags(v) for _, v in n["metas"]]
                    stage = vals[0] if vals else ""
                    palace = " · ".join(vals[1:]) if len(vals) > 1 else ""
                    cur = "当前" in (n["title"] + " ".join(vals))
                    acts.append(
                        f'<article class="zwa{" current" if cur else ""}">'
                        f'<span class="zwa-no">{esc(n["title"])}</span>'
                        f'<b class="zwa-age">{esc(n["age"].replace("-", "–"))}</b>'
                        f'<span class="zwa-stage">{esc(stage)}</span>'
                        f'<span class="zwa-palace">{esc(palace)}</span></article>')
                replace(jr, f'<div class="zw-acts">{"".join(acts)}</div>')
            else:
                steps = []
                for i, n in enumerate(nodes, 1):
                    metas = n["metas"]
                    st = "；".join(f'<i>{esc(strip_tags(k))}</i>{v}' for k, v in metas[:1])
                    rest = "；".join(f'<i>{esc(strip_tags(k))}</i>{v}' for k, v in metas[1:])
                    cur = "当前" in (n["title"] + " ".join(strip_tags(v) for _, v in metas))
                    steps.append(
                        f'<article class="zd-step{" current" if cur else ""}">'
                        f'<div class="zd-top"><span class="zd-no">{i:02d}</span>'
                        f'<b class="zd-age">{esc(n["age"].replace("-", "–"))}</b></div>'
                        f'<div class="zd-palace">{esc(n["title"])}</div>'
                        f'<div class="zd-star">{st}</div>'
                        f'{f"<p class=zd-note>{rest}</p>" if rest else ""}'
                        f'{"<em class=zd-now>当前</em>" if cur else ""}</article>')
                replace(jr, f'<div class="zw-daxian">{"".join(steps)}</div>')
        else:
            cards = []
            for n in nodes:
                fields = []
                if n["age"]:
                    fields.append(("年龄", esc(n["age"])))
                if n["year"]:
                    fields.append(("年份", esc(n["year"])))
                fields += [(k, v) for k, v in n["metas"]]
                cards.append({"title": n["title"] or "—", "fields": fields})
            replace(jr, dossier_html(cards))


def do_ss(soup):
    for ss in list(soup.select(".tb-ss")):
        groups = []
        for grp in ss.select(".tb-ss-grp"):
            cat_el = grp.select_one(".tb-ss-cat")
            cat = txt(cat_el) if cat_el else ""
            cards = []
            for it in grp.select(".tb-ss-item"):
                tone = "zhong"
                for t in ("ji", "xiong", "zhong"):
                    if t in (it.get("class") or []):
                        tone = t
                nm = it.select_one(".tb-ss-name")
                pos_el = it.select_one(".tb-ss-pos")
                pos = txt(pos_el) if pos_el else ""
                metas = []
                for sp in it.select(".tb-ss-meta span"):
                    if sp is pos_el:
                        continue
                    i = sp.find("i")
                    v = inner(sp)
                    v = re.sub(r"^\s*<i\b[^>]*>.*?</i>\s*", "", v, flags=re.S)
                    metas.append(f'<span><i>{esc(txt(i))}</i>{v}</span>')
                if not nm:
                    continue
                cards.append(
                    f'<article class="at-ss-card {tone}"><h5>{esc(txt(nm))}</h5>'
                    f'{f"<em class=at-ss-pos2>{esc(pos)}</em>" if pos else ""}'
                    f'<div class="at-ss-meta2">{"".join(metas)}</div></article>')
            if not cards:
                continue
            groups.append(
                f'<section class="at-ss-group{" no-cat" if not cat else ""}">'
                f'{f"<div class=at-ss-cat2>{esc(cat)}</div>" if cat else ""}'
                f'<div class="at-ss-grid">{"".join(cards)}</div></section>')
        if groups:
            replace(ss, f'<div class="at-ss">{"".join(groups)}</div>')


def do_ranks(soup):
    for rks in list(soup.select(".tb-rks")):
        rows = []
        for rk in rks.select(".tb-rk"):
            no = txt(rk.select_one(".tb-rk-no"))
            where = inner(rk.select_one(".tb-rk-where"))
            metas = []
            for sp in rk.select(".tb-rk-meta span"):
                i = sp.find("i")
                v = inner(sp)
                v = re.sub(r"^\s*<i\b[^>]*>.*?</i>\s*", "", v, flags=re.S)
                metas.append(f'<span><i>{esc(txt(i))}</i>{v}</span>')
            rows.append(
                f'<div class="at-rank"><span class="at-rank-no">{esc(no)}</span>'
                f'<b class="at-rank-where">{where}</b>'
                f'<div class="at-rank-meta">{"".join(metas)}</div></div>')
        if rows:
            replace(rks, f'<div class="at-ranks">{"".join(rows)}</div>')


def do_palace_detail(soup):
    for pd in list(soup.select(".palace-detail")):
        cards = []
        for row in pd.select(".pd-row"):
            tone = "zhong"
            for t in ("ji", "xiong", "zhong"):
                if t in (row.get("class") or []):
                    tone = t
            head = row.select_one(".pd-head")
            hb = head.find("b") if head else None
            hs = head.find("span") if head else None
            name = inner(hb) if hb else ""
            elem = txt(hs) if hs else ""
            body = row.select_one(".pd-body")
            plines = inner(body) if body else ""
            cards.append(
                f'<article class="at-pcard {tone}"><header><b>{name}</b><span>{esc(elem)}</span></header>'
                f'<div class="at-plines">{plines}</div></article>')
        if cards:
            replace(pd, f'<div class="at-pcards">{"".join(cards)}</div>')


def do_rec(soup):
    for rl in list(soup.select(".rec-list")):
        cards = []
        for rec in rl.select(".rec"):
            hd = rec.header.find("b") if rec.header else None
            title = inner(hd) if hd else ""
            fields = []
            for f in rec.select(".rec-f"):
                i = f.find("i")
                sp = f.find("span")
                fields.append((txt(i), inner(sp) if sp else ""))
            if not title and not fields:
                continue
            cards.append({"title": strip_tags(title), "fields": fields})
        if cards:
            replace(rl, dossier_html(cards))


TRANSFORMS = [do_imp, do_fc, do_kv, do_rcs, do_vds, do_jr, do_ss, do_ranks,
              do_palace_detail, do_rec]


# ---------------- 紫微专属信息图 ----------------

def split_outside(raw, seps="·•"):
    res, buf, depth = [], "", 0
    for ch in raw:
        if ch in "（(":
            depth += 1; buf += ch
        elif ch in "）)":
            depth = max(0, depth - 1); buf += ch
        elif ch in seps and depth == 0:
            res.append(buf); buf = ""
        else:
            buf += ch
    if buf.strip():
        res.append(buf)
    return [x.strip() for x in res if x.strip()]


_HEAD_ALIASES = {
    "确定性标注": ["确定性标注", "可信度说明", "可信度标注", "可信度"],
    "风险边界": ["风险边界", "边界说明"],
    "行动建议": ["行动建议", "接下来怎么做", "行动清单"],
    "结论总结": ["结论总结", "总评"],
    "结论摘要": ["结论摘要", "总评"],
    "原文依据": ["原文依据", "典籍出处"],
    "应期": ["应期", "时间观察"],
    "时间节奏": ["时间节奏", "时间观察"],
    "趋吉避凶": ["趋吉避凶", "应对建议"],
    "白话总结": ["白话总结", "白话解读"],
}


def _head_text(h):
    return h.get_text(" ", strip=True)


def _title_core(t):
    t = re.sub(r"^[\d.〇一二三四五六七八九十、\s]+", "", str(t or "")).strip()
    t = re.split(r"[（(——:：]", t)[0].strip()
    return t


_CUR_ART_SLUG = ""


def find_head(soup, kw):
    heads = soup.select("h2, h3.source-sub")
    for h in heads:
        if kw in _head_text(h):
            return h
    # 编号漂移回退：从设计系统蓝图 sectionIndex 取该编号对应的规范节标题
    if _CUR_ART_SLUG and re.match(r"^\d+\.\d+$", str(kw)):
        try:
            ds = _design_system()
            title = ds.numeric_heading_title(_CUR_ART_SLUG, kw) if ds is not None else ""
        except Exception:
            title = ""
        core = _title_core(title)
        if core:
            h3s = [x for x in heads if x.name == "h3" and "source-sub" in (x.get("class") or [])]
            for h in h3s:
                if core[:10] and core[:10] in _head_text(h):
                    return h
    for alias in _HEAD_ALIASES.get(kw, []):
        if alias == kw:
            continue
        for h in heads:
            if alias in _head_text(h):
                return h
    return None


def _design_system():
    for path in (("util", "design_system"), ("libs.util", "design_system")):
        try:
            return __import__(".".join(path), fromlist=["design_system"])
        except Exception:
            continue
    return None


def _blank_tag():
    return BeautifulSoup("<div></div>", "html.parser").div


def _blocks_from_head(h, class_names):
    res = []
    for el in h.find_all_next():
        if el.name == "h2" or (el.name == "h3" and "source-sub" in (el.get("class") or [])):
            break
        cls = el.get("class") or []
        if any(c in cls for c in class_names):
            par = el.parent
            nested = False
            while par and getattr(par, "name", None):
                if any(c in (par.get("class") or []) for c in class_names):
                    nested = True; break
                par = par.parent
            if not nested:
                res.append(el)
    return res


def blocks_after(soup, kw, class_names):
    h = find_head(soup, kw)
    if not h:
        # 底稿章节编号/标题漂移时返回一个不在树中的占位节点：
        # 后续 replace() 自动 no-op，其余专属图鉴继续尝试，不整段中断。
        return [_blank_tag()]
    res = _blocks_from_head(h, class_names)
    if not res:
        # 该节已在本轮被重画过（或结构不同）时给占位节点，后面的专属图鉴继续走，
        # 不因一节对不上就整段中断（重绘需可重复执行）。
        return [_blank_tag()]
    return res



def _pick(d, *keys):
    """字段取值：先精确、再按「包含」匹配。

    底稿表头常带括注或修饰词（「主星（亮度·四化）」写成「主星（亮度）」、
    「观察点」写成「观察点（只看有没有）」），按包含匹配才取得到值，
    否则组件会画出空卡片。"""
    for k in keys:
        v = d.get(k, "")
        if str(v or "").strip():
            return v
    for k in keys:
        for kk, vv in d.items():
            if k in kk and str(vv or "").strip():
                return vv
    return ""


def _is_marked_current(*texts):
    """当前项标记：底稿用 ▲／▶／「当前」标出时，渲染层按标记高亮——
    不再写死某一副盘的岁段（旧版写死 35-44 / 2026，换一副盘就不亮）。"""
    return any(("▲" in (t or "")) or ("▶" in (t or "")) or ("当前" in (t or ""))
               for t in texts)


def _strip_current(text):
    return re.sub(r"\s*[▲▶]\s*", "", str(text or "")).replace("当前", "").strip()


# ===== 紫微：盘体铭牌 / 四化飞入谱 / 忌象案卷（编辑设计层） =====
_ZWH_CLS = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}


def _ziwei_anchors_html(items):
    """表 B 盘体锚点 → 三栏档案铭牌（命造 / 盘体 / 运限）。"""
    groups = [["命造", "先天", []], ["盘体", "命盘", []], ["运限", "时运", []]]
    for lab, val in items:
        l = re.sub(r"\s+", "", strip_tags(lab))
        if "公历" in l or "农历" in l or l.startswith("四柱") or "性别" in l:
            gi = 0
        elif "大限" in l or "小限" in l or "运限" in l:
            gi = 2
        else:
            gi = 1
        groups[gi][2].append((lab, val, l))
    out = []
    for cn, en, cells in groups:
        if not cells:
            continue
        cell_html = []
        for lab, val, l in cells:
            vplain = re.sub(r"<[^>]+>", "", val)
            body = f"<b>{val}</b>"
            extra = ""
            if l.startswith("四柱"):
                toks = [t for t in re.split(r"\s+", vplain.strip()) if t]
                if len(toks) == 4:
                    pil = "".join(
                        ('<i class="day">%s</i>' if i == 2 else "<i>%s</i>") % esc(t)
                        for i, t in enumerate(toks))
                    body = f'<div class="zan-pillars">{pil}</div>'
                    extra = " zan-has-pillars"
            elif "四化" in l:
                toks = re.findall(
                    r"([禄权科忌])\s*[\[［【(（]?\s*([^\]］】)）\s]+)\s*[\]］】)）]?", vplain)
                if len(toks) >= 2:
                    chips = "".join(
                        f'<span class="zan-hua h-{_ZWH_CLS[c]}"><em>{c}</em>{esc(s.strip())}</span>'
                        for c, s in toks)
                    body = f'<div class="zan-hualist">{chips}</div>'
            cur = " cur" if "当前" in l else ""
            cell_html.append(
                f'<div class="zan-cell{extra}{cur}"><span>{esc(lab)}</span>{body}</div>')
        out.append(
            f'<div class="zan-band"><div class="zan-cat"><b>{cn}</b><em>{en}</em></div>'
            f'<div class="zan-grid">{"".join(cell_html)}</div></div>')
    return f'<div class="zw-anchors" data-art="anchors">{"".join(out)}</div>'


def _ziwei_huain_html(cards):
    """5.3 四化飞入 → 禄权科忌四联飞星谱。"""
    cols = []
    for i, (title, f) in enumerate(cards, 1):
        t = re.sub(r"\s+", "", strip_tags(title))
        ch = t[-1:] if t else ""
        cl = _ZWH_CLS.get(ch)
        if not cl:
            return ""
        star = strip_tags(_pick(f, "星", "星曜"))
        palace = _pick(f, "落宫")
        way = _pick(f, "飞入方向", "方向")
        eff = _pick(f, "该宫的「事」因此变好／变坏", "该宫的事", "变好", "影响", "结论")
        if not star or not palace or not eff:
            return ""
        eff_plain = re.sub(r"<[^>]+>", "", eff).strip()
        m = re.match(r"^(变好（带条件）|变好|变坏|中性|平)\s*[：:]\s*(.*)$", eff_plain)
        if m:
            verdict, note = m.group(1), m.group(2)
            vcls = "ji" if verdict.startswith("变好") else (
                "xiong" if verdict.startswith("变坏") else "zhong")
            if "条件" in verdict:
                vcls += " cond"
            eff_html = (f'<span class="zhi-verdict {vcls}">{esc(verdict)}</span>'
                        f'<p>{esc(note)}</p>')
        else:
            eff_html = f"<p>{eff}</p>"
        meta = []
        for k, v in (("落宫", palace), ("飞入方向", way)):
            if re.sub(r"<[^>]+>", "", v).strip():
                meta.append(f"<div><dt>{k}</dt><dd>{v}</dd></div>")
        cols.append(
            f'<article class="zhi-col h-{cl}">'
            f'<div class="zhi-top"><span class="zhi-stamp"><i>{esc(ch)}</i>'
            f'<em>化{esc(ch)}</em></span><span class="zhi-no">{i:02d}</span></div>'
            f'<div class="zhi-star">{esc(star)}</div>'
            f'<dl class="zhi-meta">{"".join(meta)}</dl>'
            f'<div class="zhi-effect">{eff_html}</div></article>')
    return f'<div class="zw-huain" data-art="huain">{"".join(cols)}</div>'


def _fx_route_html(src, stem, star, dst, self_flow=False, mark="", sub=""):
    """流向图元：宫位节点（干）—[忌·星]→ 落宫节点 + 标记/附注。"""
    lb = ("自化忌" if self_flow else "忌") + " · " + star
    mark_html = f'<span class="fx-mark">{esc(mark)}</span>' if mark else ""
    sub_html = f'<span class="fx-sub">{esc(sub)}</span>' if sub else ""
    cls = "fx-route self" if self_flow else "fx-route"
    return (f'<div class="{cls}">'
            f'<span class="fx-node">{esc(src)}<i>{esc(stem)}</i></span>'
            f'<span class="fx-link"><em>{esc(lb)}</em><i class="fx-arrow"></i></span>'
            f'<span class="fx-node to">{esc(dst)}</span>{mark_html}{sub_html}</div>')


_FX_PALACES = {"命", "兄弟", "夫妻", "子女", "财帛", "疾厄", "迁移", "交友", "官禄", "田宅", "福德", "父母"}


def _fx_palace(s):
    """落宫简称补「宫」字（夫妻 → 夫妻宫），带括注的保持原样。"""
    s = (s or "").strip()
    if s and not s.endswith("宫") and s in _FX_PALACES:
        return s + "宫"
    return s


def _fx_parse_routes(way_plain):
    """「飞法」文本 → [(src, stem, star, dst, self_flow, extra)]；解析失败返回 []。"""
    parts = [p.strip() for p in re.split(r"[；;]", way_plain or "") if p.strip()]
    out = []
    for part in parts:
        m = re.match(
            r"^([\u4e00-\u9fa5]{1,4}?)（([甲乙丙丁戊己庚辛壬癸])）\s*(?:化)?忌\s*"
            r"([\u4e00-\u9fa5]{1,3}?)\s*→\s*([^，,。；;]+?)(?:[，,]\s*(.*))?$", part)
        if not m:
            return []
        src, stem, star, dst, extra = m.groups()
        src = _fx_palace(src.strip())
        dst = _fx_palace(dst.strip())
        out.append((src, stem, star, dst, "本宫" in dst, (extra or "").strip()))
    return out


def _ziwei_feixing_html(ul):
    """1.3 飞星四化全景（⚠ 四条）→ 飞星忌象流图：宫位节点 → 忌星 → 落宫 + 注。"""
    items = []
    for i, li in enumerate(ul.find_all("li", recursive=False), 1):
        raw = inner(li)
        raw = re.sub(r"[⚠️\ufe0f]\s*", "", raw).strip()
        plain = strip_tags(li).strip()
        bs = li.find_all("b")
        if bs and bs[0].get_text(strip=True) and plain.startswith(bs[0].get_text(strip=True)):
            label = bs[0].get_text(strip=True)
            idx = raw.find("</b>")
            body_html = raw[idx + 4:] if idx >= 0 else raw
            body_html = re.sub(r"^\s*[：:]\s*", "", body_html)
        else:
            m = re.match(r"^([^：:]{1,14})[：:]\s*(.*)$", plain, re.S)
            if not m:
                return ""
            label = m.group(1).strip()
            cm = re.search(r"[：:]", raw)
            body_html = raw[cm.end():] if cm else raw
        body_plain = re.sub(r"<[^>]+>", "", body_html).strip()
        flows = []
        for mm in re.finditer(
                r"([\u4e00-\u9fa5]{1,5}?)（([甲乙丙丁戊己庚辛壬癸])）化忌([\u4e00-\u9fa5]{1,3}?)(?:同样)?(飞入|飞回)"
                r"([\u4e00-\u9fa5]{1,8}?)(?=[，。；、—\-→\s）)]|$)", body_plain):
            src, stem, star, verb, dst = mm.groups()
            flows.append((src, stem, star, dst, verb))
        if not flows:
            for mm in re.finditer(
                    r"([\u4e00-\u9fa5]{1,6}?)干([甲乙丙丁戊己庚辛壬癸])化忌([\u4e00-\u9fa5]{1,3}?)(?:飞)?入"
                    r"([\u4e00-\u9fa5]{1,8}?)(?=[；;，。、\s）)]|$)", body_plain):
                src, stem, star, dst = mm.groups()
                flows.append((src, stem, star, dst, "飞入"))
        if not flows:
            return ""
        marks = []
        if "冲命" in body_plain:
            marks.append("冲命")
        if "循环" in label or "↔" in label:
            marks.append("循环")
        if any(v == "飞回" or d == "本宫" for _, _, _, d, v in flows):
            marks.append("自化忌")
        mark_html = "".join(f'<span class="fx-mark">{esc(mk)}</span>' for mk in marks)
        routes = []
        for src, stem, star, dst, verb in flows:
            self_flow = (verb == "飞回") or dst == "本宫"
            src = _fx_palace(src)
            dst_disp = f"{src}本宫" if dst == "本宫" else _fx_palace(dst)
            lb = ("自化忌" if self_flow else "忌") + " · " + star
            cls = "fx-route self" if self_flow else "fx-route"
            routes.append(
                f'<div class="{cls}">'
                f'<span class="fx-node">{esc(src)}<i>{esc(stem)}</i></span>'
                f'<span class="fx-link"><em>{esc(lb)}</em><i class="fx-arrow"></i></span>'
                f'<span class="fx-node to">{esc(dst_disp)}</span>{mark_html}</div>')
        items.append(
            f'<article class="fx-item xiong"><div class="fx-side">'
            f'<span class="fx-no">{i:02d}</span>'
            f'<b class="fx-title">{esc(label)}</b></div>'
            f'<div class="fx-body"><div class="fx-routes">{"".join(routes)}</div>'
            f'<p class="fx-note">{body_html}</p></div></article>')
    if len(items) < 2:
        return ""
    return f'<div class="zw-fxmap" data-art="fxmap">{"".join(items)}</div>'


def _ziwei_jixiang_html(cards):
    """5.4 四化派读法 → 忌象流图（2×3 流向卡：宫位 → 忌星 → 落宫 + 断语白话）。"""
    marks_map = (("忌冲", "冲命"), ("循环", "循环"), ("自化", "自化忌"), ("入命", "入命"))
    cards_html = []
    for i, (title, f) in enumerate(cards, 1):
        way = strip_tags(_pick(f, "飞法"))
        verdict = re.sub(r"</?b>", "", str(_pick(f, "主什么", "主", "断语") or "")).strip()
        plain = _pick(f, "白话", "人话")
        if not way or not verdict:
            return ""
        routes = _fx_parse_routes(way)
        if not routes:
            return ""
        tname = strip_tags(title)
        mark = next((v for k, v in marks_map if k in tname), "")
        flow_html = []
        for j, (src, stem, star, dst, self_flow, extra) in enumerate(routes):
            flow_html.append(_fx_route_html(
                src, stem, star, dst, self_flow=self_flow,
                mark=mark if j == 0 else "", sub=extra))
        cards_html.append(
            f'<article class="zjx-card"><header class="zjx-h">'
            f'<span class="zjx-no">{i:02d}</span>'
            f'<h5 class="zjx-name">{esc(tname)}</h5>'
            f'<em class="zjx-seal">忌</em></header>'
            f'<div class="zjx-flow">{"".join(flow_html)}</div>'
            f'<div class="zjx-read"><b>{verdict}</b><p>{plain}</p></div></article>')
    return f'<div class="zw-jixiang" data-art="jixiang">{"".join(cards_html)}</div>'


_XIAOXIAN_STEP_RE = re.compile(r"(\d+)\s*岁\s*([\u4e00-\u9fa5]{2})")


def _ziwei_xiaoxian_html(p):
    """1.5 小限段 → 十二岁小限环图（6×2 刻度格 + 虚岁当前高亮）+ 注文。"""
    raw = inner(p)
    plain = strip_tags(p)
    steps = _XIAOXIAN_STEP_RE.findall(plain)
    if len(steps) < 12:
        return ""
    steps = steps[:12]
    cur_age, cur_year, cur_pal = None, "", ""
    m_age = re.search(r"虚岁\s*(\d+)(?:\s*[（(]?\s*(\d{4})\s*年?[）)]?)?", plain)
    if m_age:
        cur_age = int(m_age.group(1))
        cur_year = m_age.group(2) or ""
    m_pal = re.search(r"小限落([\u4e00-\u9fa5]{1,3}宫)", plain)
    if m_pal:
        cur_pal = m_pal.group(1)
    cur_idx = None
    if cur_pal:
        want = cur_pal[:-1] if cur_pal.endswith("宫") else cur_pal
        for idx, (_a, pal) in enumerate(steps):
            if pal.endswith(want) or want.endswith(pal):
                cur_idx = idx
                break
    cells = []
    for idx, (age, pal) in enumerate(steps):
        cur = " cur" if idx == cur_idx else ""
        tag = '<em class="xx-tag">当前</em>' if cur else ""
        cells.append(
            f'<div class="xx-cell{cur}"><span class="xx-age">{esc(age)} 岁</span>'
            f'<b class="xx-pal">{esc(pal)}</b>{tag}</div>')
    i = raw.find("虚岁")
    note = re.sub(r"^\s*[，,。；;]\s*", "", raw[i:]) if i >= 0 else raw
    m_intro = re.search(r"小限（([^）]+)）", plain)
    intro = m_intro.group(1).strip().replace("、", " · ") if m_intro else ""
    now_bits = []
    if cur_age:
        now_bits.append(f"虚岁 {cur_age}")
    if cur_year:
        now_bits.append(cur_year)
    if cur_pal:
        now_bits.append(cur_pal)
    tail_plain = plain[i:] if i >= 0 else ""
    if cur_pal and "身宫" in tail_plain:
        now_bits.append("身宫")
    now = " · ".join(now_bits)
    head = ('<div class="xx-head"><b>小限</b>'
            f'<span>{esc(intro)}</span>'
            + (f'<em class="xx-now">{esc(now)}</em>' if now else "")
            + '</div>')
    return (f'<div class="zw-xiaoxian" data-art="xiaoxian">{head}'
            f'<div class="xx-grid">{"".join(cells)}</div>'
            + (f'<p class="xx-note">{note}</p>' if note else "")
            + '</div>')


def _ziwei_board_html(items, kind="ji", hub="趋吉", seal="行", sub=""):
    """双翼行动盘：左翼 2 格 + 中心印盘 + 右翼 2 格 + 余项宽格（4–6 项通用）。"""
    tiles = []
    for i, it in enumerate(items, 1):
        if kind == "bi":
            title, body = it[0], it[1]
            inner = (f'<div class="zwb-head"><span class="zwb-no">{i:02d}</span>'
                     f'<h5 class="zwb-title">{esc(title)}</h5></div>'
                     f'<div class="zwb-body">{body}</div>')
        else:
            lab, val, note = it
            note_html = (f'<div class="zwb-note">{esc(note)}</div>'
                         if note and note != "—" else "")
            inner = (f'<div class="zwb-head"><span class="zwb-no">{i:02d}</span>'
                     f'<h5 class="zwb-title">{esc(lab)}</h5></div>'
                     f'<div class="zwb-body">{val}</div>{note_html}')
        tiles.append(f'<article class="zwb-tile">{inner}</article>')
    left = "".join(tiles[:2])
    right = "".join(tiles[2:4])
    rest = tiles[4:]
    sub_html = f"<em>{esc(sub)}</em>" if sub else ""
    hub_html = (f'<div class="zwb-hub"><span class="zwb-seal">{esc(seal)}</span>'
                f'<b>{esc(hub)}</b>{sub_html}</div>')
    rail = (f'<div class="zwb-rail"><div class="zwb-col">{left}</div>'
            f'{hub_html}<div class="zwb-col">{right}</div></div>')
    extra = ""
    if rest:
        ecls = "zwb-extra count-1" if len(rest) == 1 else "zwb-extra count-2"
        extra = f'<div class="{ecls}">{"".join(rest)}</div>'
    bcls = "zw-board zw-board--ji" if kind == "ji" else "zw-board zw-board--bi"
    return f'<div class="{bcls}" data-art="board">{rail}{extra}</div>'


def _ziwei_gejupu_html(ul):
    """1.4「四处格局怎么读」列表 → 格局成色谱：定级牌（硬成/成格/弱成/两说并列）+ 成色刻度 + 评断。"""
    items = []
    for i, li in enumerate(ul.find_all("li", recursive=False), 1):
        raw = inner(li).strip()
        b0 = li.find("b")
        if b0 is not None:
            title = b0.get_text(" ", strip=True)
            idx = raw.find("</b>")
            body = raw[idx + 4:] if idx >= 0 else raw
            body = re.sub(r"^\s*[。：:，,\s]+", "", body)
        else:
            plain = strip_tags(li).strip()
            title, body = plain, ""
        if not title:
            return ""
        if "硬成" in title:
            seal, tone, pct = "硬成", "ji", 92
        elif "弱成" in title:
            seal, tone, pct = "弱成", "zhong", 42
        elif "两派" in title or "相反" in title or "不强行归一" in title:
            seal, tone, pct = "两说并列", "zhong", 50
        elif "成格" in title:
            seal, tone, pct = "成格", "ji", 76
        else:
            seal, tone, pct = "格局", "zhong", 50
        items.append(
            f'<article class="gj-item {tone}">'
            f'<div class="gj-plate"><span class="gj-no">{i:02d}</span>'
            f'<span class="gj-seal">{esc(seal)}</span>'
            f'<div class="gj-meter"><i style="width:{pct}%"></i></div>'
            f'<em class="gj-meter-cap">成色刻度</em></div>'
            f'<div class="gj-main"><h5 class="gj-title">{esc(title)}</h5>'
            f'<div class="gj-body">{body}</div></div></article>')
    if len(items) < 2:
        return ""
    return f'<div class="zw-gejupu" data-art="gejupu">{"".join(items)}</div>'


_ZW_NUM_ALIAS = {
    "1.2": ["十二宫全量表", "十二宫"],
    "1.3": ["四化与飞星", "四化"],
    "1.4": ["格局命中", "格局"],
    "1.5": ["大限十二步", "大限"],
    "1.6": ["盘面影响总表", "影响权重"],
    "4.1": ["逐项打分", "评分"],
    "4.4": ["六维一句话概括", "六维"],
    "5.1": ["三方四正骨架"],
    "5.2": ["格局三关"],
    "5.3": ["分歧一", "四化飞入"],
    "5.4": ["分歧二", "忌象"],
    "8.1": ["一生四段", "关键大限"],
    "8.2": ["三个着力点", "着力点"],
    "8.3": ["流年三档", "流年"],
    "8.4": ["前事反推", "前事"],
    "8.5": ["后事观察刻度", "观察刻度"],
    "9.1": ["趋吉"],
    "9.2": ["避凶"],
}


def _in_soup(soup, node):
    if node is None:
        return False
    try:
        if node is soup:
            return True
        return any(p is soup for p in node.parents)
    except Exception:
        return False


def _zw_blocks(soup, key, classes):
    """紫微专属：先按编号定位；编号漂移时改用 h3 节标题关键词定位。"""
    res = blocks_after(soup, key, classes)
    if res and _in_soup(soup, res[0]):
        return res
    heads = soup.select("h3.source-sub")
    for kw in _ZW_NUM_ALIAS.get(key, []):
        h = next((x for x in heads if kw in _head_text(x)), None)
        if h is None:
            continue
        res2 = _blocks_from_head(h, classes)
        if res2:
            return res2
    return res


def _ziwei(soup):
    # ---------------- 0. 术语小抄 ----------------
    el = blocks_after(soup, "术语小抄", ["tb"])[0]
    rows = []
    for it in el.select(".tb-kv-item"):
        term = txt(it.find("i"))
        definition = inner(it.find("b"))
        note = txt(it.find(class_="tb-kv-note"))
        note = re.sub(r"^本盘[：:]\s*", "", note)
        rows.append(f'<div class="zw-g-item"><b>{esc(term)}</b>'
                    f'<span>{definition}</span>'
                    f'<em>{("本盘 · " + esc(note)) if note and note != "—" else "本盘 · —"}</em></div>')
    replace(el, f'<div class="zw-gloss">{"".join(rows)}</div>')

    # ---------------- 1.2 十二宫全量表 → 十二宫图鉴 ----------------
    el = _zw_blocks(soup, "1.2", ["tb"])[0]
    cards = []
    for idx, rc in enumerate(el.select(".tb-rc"), 1):
        name = txt(rc.find(class_="tb-rc-k"))
        fields = {}
        for sp in rc.select(".tb-rc-body span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            # strip leading <i>...</i>
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            fields[k] = v
        ganzhi = _pick(fields, "干支")
        branch = ganzhi[-1] if ganzhi else ""
        raw_stars = _pick(fields, "主星（亮度·四化）", "主星")
        star_html = []
        if raw_stars and raw_stars not in ("无主星", "—"):
            for tok in split_outside(raw_stars):
                m = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", tok)
                if m:
                    sname, meta = m.group(1).strip(), m.group(2).strip()
                    parts = re.split(r"[·•/／]", meta)
                    br = parts[0].strip()
                    hua = ""
                    for p in parts[1:]:
                        for ch in "禄权科忌":
                            if ch in p:
                                hua = ch
                    hcl = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}.get(hua, "")
                    hs = f'<i class="zwp-h h-{hcl}">{hua}</i>' if hua else ""
                    bs = f'<i class="zwp-br">{esc(br)}</i>' if br else ""
                    star_html.append(f'<span class="zwp-star"><b>{esc(sname)}</b>{bs}{hs}</span>')
                else:
                    star_html.append(f'<span class="zwp-star"><b>{esc(tok)}</b></span>')
        if not star_html:
            star_html = ['<span class="zwp-void">无主星</span>']
        aux = _pick(fields, "辅星") or "—"
        aux_txt = "" if aux in ("—", "") else " · ".join(esc(x) for x in split_outside(aux))
        note = _pick(fields, "备注", "注")
        limit_raw = _pick(fields, "大限")
        limit = _strip_current(limit_raw).replace("-", "–")
        tags = []
        if "是" in _pick(fields, "空宫"):
            tags.append('<em>空宫</em>')
        kwh = re.sub(r"<[^>]+>", "", _pick(fields, "空亡")).strip()
        if kwh and kwh not in ("—", "-"):
            tags.append(f'<em class="warn">{esc(kwh)}</em>')
        shen = ("身" in note and "身宫" in note) or ("身宫" in _pick(fields, "空亡"))
        if shen or name == "福德":
            tags.append('<em class="noble">身宫</em>')
        current = _is_marked_current(limit_raw, note)
        if current:
            tags.append('<em class="noble">当前大限</em>')
        cls = "zw-palace"
        if name == "命宫": cls += " noble"
        if current: cls += " current"
        cards.append(
            f'<article class="{cls}">'
            f'<div class="zwp-head"><span class="zwp-idx">{idx:02d}</span>'
            f'<b class="zwp-name">{esc(name)}</b>'
            f'<span class="zwp-ganzhi">{esc(ganzhi)}</span>'
            f'<span class="zwp-branch">{esc(branch)}</span></div>'
            f'<div class="zwp-main">{"".join(star_html)}</div>'
            f'<div class="zwp-aux"><i>辅</i>{aux_txt or "—"}</div>'
            f'<div class="zwp-foot"><span class="zwp-limit"><i>大限</i>{esc(limit)}</span>'
            f'<span class="zwp-tags">{"".join(tags)}</span></div>'
            f'</article>')
    replace(el, f'<div class="zw-palaces">{"".join(cards)}</div>')

    # ---------------- 1.2 表 B 盘体锚点与运限层 → 三栏档案铭牌 ----------------
    for tb in _zw_blocks(soup, "1.2", ["tb"]):
        kv_items = tb.select(".tb-kv-item")
        if len(kv_items) < 6 or tb.select_one(".tb-rc"):
            continue
        items = []
        for it in kv_items:
            lab_el, val_el = it.find("i"), it.find("b")
            if lab_el is not None and val_el is not None:
                items.append((txt(lab_el), inner(val_el)))
        if len(items) >= 6:
            h = _ziwei_anchors_html(items)
            if h:
                replace(tb, h)
            break

    # ---------------- 1.3 生年四化 + 宫干四化 ----------------
    fgs = _zw_blocks(soup, "1.3", ["fc-grid"])
    while len(fgs) < 2:
        fgs.append(_blank_tag())


    def fc_cards(fg):
        out = []
        for c in fg.select("article.fc"):
            title = txt(c.header)
            fields = {}
            for f in c.select(".fc-f"):
                fields[txt(f.find("i"))] = inner(f.find("span"))
            out.append((title, fields))
        return out


    # 3a 生年四化 → 四化流转图
    cards = fc_cards(fgs[0])
    rows = []
    hmap = {"化禄": ("禄", "lu"), "化权": ("权", "quan"), "化科": ("科", "ke"), "化忌": ("忌", "ji")}
    for title, f in cards:
        ch, cl = hmap.get(title, (title[-1:] or "·", "lu"))
        star = esc(re.sub(r"<[^>]+>", "", _pick(f, "星曜")))
        palace_raw = re.sub(r"<[^>]+>", "", _pick(f, "落宫"))
        m = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", palace_raw)
        pal, br = (m.group(1), m.group(2)) if m else (palace_raw, "")
        role = esc(re.sub(r"<[^>]+>", "", _pick(f, "落宫宫职", "宫职")))
        desc = _pick(f, "主什么", "一句话", "释义")
        rows.append(
            f'<div class="zhf-row h-{cl}"><div class="zhf-stamp"><i>{ch}</i><span>{esc(title)}</span></div>'
            f'<div class="zhf-route"><b class="zhf-star">{star}</b>'
            f'<span class="zhf-line"><em>→</em></span>'
            f'<span class="zhf-palace">{esc(pal)}'
            f'{f"<small>{esc(br)}</small>" if br else ""}</span></div>'
            f'<div class="zhf-note"><span class="zhf-role">{role}</span><p>{desc}</p></div></div>')
    if rows:
        replace(fgs[0], f'<div class="zw-huaflow">{"".join(rows)}</div>')

    # 3b 宫干四化 → 飞星矩阵
    cards = fc_cards(fgs[1])
    head = ('<div class="zwf-head"><span>宫（干）</span>'
            '<span class="h-lu"><i>禄</i></span><span class="h-quan"><i>权</i></span>'
            '<span class="h-ke"><i>科</i></span><span class="h-ji"><i>忌</i></span></div>')
    rows = []
    hcl_by_name = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}
    for title, f in cards:
        m = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", title)
        pname, stem = (m.group(1), m.group(2)) if m else (title, "")
        cells = []
        for k in ("禄", "权", "科", "忌"):
            raw = re.sub(r"<[^>]+>", "", _pick(f, k))
            parts = raw.split("→")
            src = parts[0].strip()
            dst = parts[1].strip() if len(parts) > 1 else ""
            cells.append(
                f'<div class="zwf-cell h-{hcl_by_name[k]}">'
                f'<span>{esc(src)}</span><i>→</i><b>{esc(dst)}</b></div>')
        rows.append(
            f'<div class="zwf-row"><div class="zwf-src"><b>{esc(pname)}</b><em>{esc(stem)}</em></div>'
            f'{"".join(cells)}</div>')
    if rows:
        replace(fgs[1], f'<div class="zw-flying">{head}{"".join(rows)}</div>')

    # ---------------- 1.4 格局命中 → 格局鉴定图谱 ----------------
    el = _zw_blocks(soup, "1.4", ["tb"])[0]
    rows = []
    for i, vd in enumerate(el.select(".tb-vd"), 1):
        tone = "zhong"
        for t in ("ji", "xiong", "zhong"):
            if t in (vd.get("class") or []):
                tone = t
        title = txt(vd.select_one(".tb-vd-h b"))
        badge_el = vd.select_one(".tb-vd-badge")
        badge_html = inner(badge_el)
        btxt = txt(badge_el)
        m = re.match(r"^([^（(]+?)(?:[（(](.*)[）)])?$", btxt)
        verdict, bnote = (m.group(1).strip(), (m.group(2) or "").strip()) if m else (btxt, "")
        fields = {}
        for sp in vd.select(".tb-rc-body span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            fields[k] = v
        cond = _pick(fields, "成格条件", "条件")
        real = _pick(fields, "本盘实况", "实况")
        if "两说" in verdict or "并列" in verdict or "弱成" in verdict or "半格" in verdict:
            tone = "zhong"
        elif re.search(r"凶|破", verdict):
            tone = "xiong"
        elif "成格" in verdict or "成立" in verdict:
            tone = "ji"
        rows.append(
            f'<article class="zg-item {tone}"><div class="zg-seal"><b>{esc(verdict)}</b>'
            f'<span>{esc(bnote)}</span></div>'
            f'<div class="zg-body"><div class="zg-top"><h4>{esc(title)}</h4>'
            f'<span class="zg-loc">落宫 · {esc(re.sub(r"<[^>]+>", "", _pick(fields, "落宫")))}</span>'
            f'<span class="zg-tone">吉凶 · {esc(re.sub(r"<[^>]+>", "", _pick(fields, "吉凶")))}</span></div>'
            f'<p class="zg-cond"><i>成格条件</i><span>{cond}</span></p>'
            f'<p class="zg-real"><i>本盘实况</i><span>{real}</span></p></div></article>')
    if rows:
        replace(el, f'<div class="zw-geju">{"".join(rows)}</div>')

    # ---------------- 1.5 大限十二步 → 命程刻度图 ----------------
    el = _zw_blocks(soup, "1.5", ["tb"])[0]
    items = []
    for i, node in enumerate(el.select(".tb-jr-node"), 1):
        no = txt(node.find(class_="tb-jr-no"))
        card = node.select_one(".tb-jr-card")
        title = txt(card.find("b", recursive=False)) if card.find("b", recursive=False) else txt(card.find("b"))
        age_el = card.find(class_="tb-jr-age")
        age_raw = txt(age_el) if age_el else ""
        age = _strip_current(age_raw).replace("-", "–")
        meta = {}
        for sp in card.select(".tb-jr-meta span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            meta[k] = v
        stars = re.sub(r"<[^>]+>", "", _pick(meta, "主星"))
        note = _pick(meta, "一句话", "判读", "注")
        cur = _is_marked_current(age_raw, txt(card)) or "35-44" in (age_raw) or "35–44" in (age_raw)
        m = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", title)
        pal, br = (m.group(1), m.group(2)) if m else (title, "")
        items.append(
            f'<article class="zd-step{" current" if cur else ""}">'
            f'<div class="zd-top"><span class="zd-no">{esc(no)}</span>'
            f'<b class="zd-age">{esc(age)}</b></div>'
            f'<div class="zd-palace">{esc(pal)}<span>{esc(br)}</span></div>'
            f'<div class="zd-star">{esc(stars)}</div>'
            f'<p class="zd-note">{note}</p>'
            f'{"<em class=\"zd-now\">当前大限</em>" if cur else ""}</article>')
    if items:
        replace(el, f'<div class="zw-daxian">{"".join(items)}</div>')

    # ---------------- 1.6 盘面影响总表 → 影响权重图谱 ----------------
    el = _zw_blocks(soup, "1.6", ["imp-list"])[0]
    groups = {"foxt": [], "jade": [], "blue": [], "mute": []}
    order = []
    gname = {"foxt": ("决定级", "DECISIVE"), "jade": ("修正级", "ADJUST"),
             "blue": ("取象级", "IMAGE"), "mute": ("刻度级", "SCALE")}
    for i, row in enumerate(el.select(".imp-row"), 1):
        h = row.select_one(".imp-h")
        name = txt(h.find("b"))
        val = inner(h.find("span")) if h.find("span") else ""
        tag_el = row.select_one(".imp-tag")
        tag = txt(tag_el) if tag_el else ""
        tcls = "mute"
        for c in ("foxt", "jade", "blue", "mute"):
            if c in (tag_el.get("class") or [] if tag_el else []):
                tcls = c
        desc_el = row.select_one(".imp-b > span:not(.imp-tag)")
        desc = inner(desc_el) if desc_el else ""
        groups[tcls].append((i, tag, name, val, desc))
    counts = {k: len(v) for k, v in groups.items()}
    total = sum(counts.values()) or 1
    bar = "".join(f'<i class="{k}" style="flex:{counts[k]}"></i>' for k in ("foxt", "jade", "blue", "mute") if counts[k])
    legend = "".join(
        f'<span class="{k}"><i></i>{gname[k][0]} <b>{counts[k]}</b></span>'
        for k in ("foxt", "jade", "blue", "mute") if counts[k])
    spectrum = (
        f'<div class="zwi-spectrum"><div class="zwi-spec-top">'
        f'<b>影响权重图谱</b><span>共 {total} 项盘面因素 · 按决定力分层</span></div>'
        f'<div class="zwi-bar">{bar}</div><div class="zwi-legend">{legend}</div></div>')
    body = []
    for k in ("foxt", "jade", "blue", "mute"):
        if not groups[k]:
            continue
        cards = []
        for i, tag, name, val, desc in groups[k]:
            cards.append(
                f'<article class="zwi-card {k}"><header><span class="zwi-no">{i:02d}</span>'
                f'<span class="zwi-tag">{esc(tag)}</span></header>'
                f'<h5>{esc(name)}</h5><span class="zwi-val">{val}</span>'
                f'<p class="zwi-desc">{desc}</p></article>')
        body.append(
            f'<section class="zwi-group"><div class="zwi-group-h"><b>{gname[k][0]}</b>'
            f'<span>{gname[k][1]} · {len(groups[k])} 项</span></div>'
            f'<div class="zwi-grid">{"".join(cards)}</div></section>')
    replace(el, f'<div class="zw-impact">{spectrum}{"".join(body)}</div>')

    # ---------------- 1.6 折叠区细节 → 同样做成细节图谱 ----------------
    for details in soup.select("details.imp-more"):
        inner_list = details.select_one(".imp-list")
        if not inner_list:
            continue
        groups2 = {"foxt": [], "jade": [], "blue": [], "mute": []}
        for i, row in enumerate(inner_list.select(".imp-row"), 1):
            h = row.select_one(".imp-h")
            name = txt(h.find("b"))
            val = inner(h.find("span")) if h.find("span") else ""
            tag_el = row.select_one(".imp-tag")
            tag = txt(tag_el) if tag_el else ""
            tcls = "mute"
            for c in ("foxt", "jade", "blue", "mute"):
                if tag_el and c in (tag_el.get("class") or []):
                    tcls = c
            desc_el = row.select_one(".imp-b > span:not(.imp-tag)")
            desc = inner(desc_el) if desc_el else ""
            groups2[tcls].append((i, tag, name, val, desc))
        counts2 = {k: len(v) for k, v in groups2.items()}
        total2 = sum(counts2.values()) or 1
        bar2 = "".join(f'<i class="{k}" style="flex:{counts2[k]}"></i>' for k in ("foxt", "jade", "blue", "mute") if counts2[k])
        legend2 = "".join(
            f'<span class="{k}"><i></i>{gname[k][0]} <b>{counts2[k]}</b></span>'
            for k in ("foxt", "jade", "blue", "mute") if counts2[k])
        spec2 = (
            f'<div class="zwi-spectrum"><div class="zwi-spec-top">'
            f'<b>细节影响图谱</b><span>共 {total2} 项 · 折叠区补充</span></div>'
            f'<div class="zwi-bar">{bar2}</div><div class="zwi-legend">{legend2}</div></div>')
        body2 = []
        for k in ("foxt", "jade", "blue", "mute"):
            if not groups2[k]:
                continue
            cards2 = []
            for i, tag, name, val, desc in groups2[k]:
                cards2.append(
                    f'<article class="zwi-card {k}"><header><span class="zwi-no">{i:02d}</span>'
                    f'<span class="zwi-tag">{esc(tag)}</span></header>'
                    f'<h5>{esc(name)}</h5><span class="zwi-val">{val}</span>'
                    f'<p class="zwi-desc">{desc}</p></article>')
            body2.append(
                f'<section class="zwi-group"><div class="zwi-group-h"><b>{gname[k][0]}</b>'
                f'<span>{gname[k][1]} · {len(groups2[k])} 项</span></div>'
                f'<div class="zwi-grid">{"".join(cards2)}</div></section>')
        replace(inner_list, f'<div class="zw-impact">{"".join([spec2] + body2)}</div>')

    # ---------------- 4.1 维度评分 → 评分刻度图 ----------------
    el = _zw_blocks(soup, "4.1", ["tb"])[0]
    rows = []
    for it in el.select(".tb-kv-item"):
        lab = txt(it.find("i"))
        val = txt(it.find("b"))
        note_el = it.find(class_="tb-kv-note")
        note = inner(note_el) if note_el else ""
        if "/" not in val:
            continue
        m = re.match(r"^(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)$", val)
        if not m:
            continue
        num, den = float(m.group(1)), float(m.group(2)) or 1.0
        pct = max(0, min(100, round(num / den * 100)))
        m2 = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", lab)
        lname, lsub = (m2.group(1), m2.group(2)) if m2 else (lab, "")
        rows.append(
            f'<div class="zs-row"><div class="zs-top"><b>{esc(lname)}'
            f'<small>{esc(lsub)}</small></b>'
            f'<span class="zs-num">{esc(m.group(1))}<em>/{esc(m.group(2))}</em></span></div>'
            f'<div class="zs-track"><i style="width:{pct}%"></i></div>'
            f'<p class="zs-note">{note}</p></div>')
    if rows:
        replace(el, f'<div class="zw-scores">{"".join(rows)}</div>')

    # ---------------- 4.4 六维 → 六维画像 ----------------
    el = _zw_blocks(soup, "4.4", ["tb"])[0]
    cards = []
    for i, it in enumerate(el.select(".tb-kv-item"), 1):
        dim = txt(it.find("i"))
        raw = inner(it.find("b"))
        plain = re.sub(r"<[^>]+>", "", raw)
        if "——" in plain:
            main, evi = plain.split("——", 1)
        else:
            main, evi = plain, ""
        cards.append(
            f'<article class="zsx-card"><span class="zsx-no">{i:02d}</span>'
            f'<b class="zsx-dim">{esc(dim)}</b>'
            f'<p class="zsx-main">{esc(main.strip())}</p>'
            f'{f"<span class=zsx-evi>{esc(evi.strip())}</span>" if evi.strip() else ""}</article>')
    if cards:
        replace(el, f'<div class="zw-six">{"".join(cards)}</div>')

    # ---------------- 5.1 三方四正 → 四方骨架图 ----------------
    el = _zw_blocks(soup, "5.1", ["fc-grid"])[0]
    cards = fc_cards_dummy = None
    cards = []
    for c in el.select("article.fc"):
        title = txt(c.header)
        fields = {}
        for f in c.select(".fc-f"):
            fields[txt(f.find("i"))] = inner(f.find("span"))
        cards.append((title, fields))
    posmap = {"命": "pos-bottom", "命宫": "pos-bottom", "迁移": "pos-top",
              "官禄": "pos-right", "财帛": "pos-left"}
    cards_html = []
    has_data = False
    for title, f in cards:
        key = re.sub(r"[【\[].*?[】\]]|[（(].*?[）)]", "", title).strip()
        p = posmap.get(key) or posmap.get(key.replace("宫", "")) or "pos-bottom"
        stars = _pick(f, "主星（亮度·四化）", "主星")
        role = _pick(f, "骨架里的角色", "角色")
        if re.sub(r"<[^>]+>|\s", "", stars) or re.sub(r"<[^>]+>|\s", "", role):
            has_data = True
        cards_html.append(
            f'<article class="zsk-card {p}"><div class="zsk-name"><b>{esc(title)}</b>'
            f'<em>{esc(re.sub(r"<[^>]+>", "", _pick(f, "干支")))}</em></div>'
            f'<div class="zsk-stars">{esc(re.sub(r"<[^>]+>", "", stars))}</div>'
            f'<div class="zsk-role">{role}</div></article>')
    if cards_html and has_data:
        replace(el, (
            '<div class="zw-skeleton"><div class="zsk-grid">'
            + "".join(cards_html)
            + '<div class="zsk-core"><span>三方四正</span><b>命盘骨架</b></div>'
            + '</div></div>'))

    # ---------------- 5.2 格局三关 → 通关图 ----------------
    el = _zw_blocks(soup, "5.2", ["fc-grid"])[0]
    cn_num = {"一": 10, "二": 20, "三": 30, "四": 40, "五": 50, "六": 60, "七": 70, "八": 80, "九": 90}
    gates = []
    for i, c in enumerate(el.select("article.fc"), 1):
        title = txt(c.header)
        fields = {}
        for f in c.select(".fc-f"):
            fields[txt(f.find("i"))] = inner(f.find("span"))
        concl_html = _pick(fields, "结论", "判定", "最终判定")
        concl = re.sub(r"<[^>]+>", "", concl_html).strip()
        if "成格" in concl and "成" in concl:
            m = re.search(r"([一二三四五六七八九])成", concl)
            pct = cn_num.get(m.group(1), 90) if m else 85
            tone = "ji" if pct >= 70 else "zhong"
        elif "半格" in concl:
            pct, tone = 50, "zhong"
        elif "弱成" in concl:
            pct, tone = 40, "zhong"
        elif "破格" in concl or "不入" in concl:
            pct, tone = 0, "xiong"
        else:
            pct, tone = 50, "zhong"

        def ln(label, val):
            if not val:
                return ""
            return f'<p><i>{esc(label)}</i><span>{val}</span></p>'
        gates.append(
            f'<div class="zgg {tone}"><div class="zgg-head"><span class="zgg-no">第 {i} 关</span>'
            f'<b>{esc(title)}</b></div>'
            f'<div class="zgg-body">{ln("成格条件", _pick(fields, "成格条件"))}'
            f'{ln("破格检查", _pick(fields, "破格条件（本盘检查）", "破格条件", "破格"))}'
            f'{ln("救应", _pick(fields, "救应"))}</div>'
            f'<div class="zgg-result"><em class="zgg-badge">{esc(concl)}</em>'
            f'<div class="zgg-meter"><i style="width:{pct}%"></i></div></div></div>')
    if gates:
        replace(el, f'<div class="zw-gates">{"".join(gates)}</div>')

    # ---------------- 1.5 小限 → 十二岁小限环图 ----------------
    for p in list(soup.find_all("p")):
        cls = p.get("class") or []
        if "source-p" not in cls:
            continue
        tx = txt(p)
        if tx.startswith("小限") and "→" in tx and "岁" in tx:
            h = _ziwei_xiaoxian_html(p)
            if h:
                replace(p, h)
            break

    # ---------------- 1.4 四处格局怎么读 → 格局成色谱 ----------------
    for p in list(soup.find_all("p")):
        if "四处格局怎么读" not in txt(p):
            continue
        ul = p.find_next_sibling()
        while ul is not None and ul.name not in ("ul", "ol"):
            if ul.name in ("h2", "h3"):
                ul = None
                break
            ul = ul.find_next_sibling()
        if ul is None:
            continue
        h = _ziwei_gejupu_html(ul)
        if h:
            replace(ul, h)
        break

    # ---------------- 1.3 飞星四化全景 → 飞星忌象流图 ----------------
    for p in list(soup.find_all("p")):
        if "飞星四化全景" not in txt(p):
            continue
        ul = p.find_next_sibling("ul")
        if ul is None:
            continue
        h = _ziwei_feixing_html(ul)
        if h:
            replace(ul, h)
        break

    # ---------------- 5.3 四化飞入 → 禄权科忌四联飞星谱 ----------------
    el = _zw_blocks(soup, "5.3", ["fc-grid"])[0]
    cards = []
    for c in el.select("article.fc"):
        fields = {txt(f.find("i")): inner(f.find("span")) for f in c.select(".fc-f")}
        cards.append((txt(c.header), fields))
    if len(cards) == 4 and all(
            re.sub(r"\s+", "", strip_tags(t)) in ("禄", "权", "科", "忌")
            for t, _ in cards):
        h = _ziwei_huain_html(cards)
        if h:
            replace(el, h)

    # ---------------- 5.4 四化派读法 → 忌象案卷 ----------------
    el = _zw_blocks(soup, "5.4", ["fc-grid"])[0]
    cards = []
    for c in el.select("article.fc"):
        fields = {txt(f.find("i")): inner(f.find("span")) for f in c.select(".fc-f")}
        cards.append((txt(c.header), fields))
    if len(cards) >= 3 and all(_pick(f, "飞法") and _pick(f, "主什么") for _, f in cards):
        h = _ziwei_jixiang_html(cards)
        if h:
            replace(el, h)

    # ---------------- 确定性标注 → 交叉验证图谱 ----------------
    el = blocks_after(soup, "确定性标注", ["tb"])[0]
    rows = []
    for i, vd in enumerate(el.select(".tb-vd"), 1):
        title = txt(vd.select_one(".tb-vd-h b"))
        badge_txt = txt(vd.select_one(".tb-vd-badge"))
        m = re.match(r"^([^：:]+)[：:]\s*(.*)$", badge_txt)
        verdict, bnote = (m.group(1).strip(), m.group(2).strip()) if m else (badge_txt, "")
        tone = "consensus" if any(k in verdict for k in ("一致", "成立")) else "warn"
        fields = []
        for sp in vd.select(".tb-rc-body span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            fields.append(f'<div><i>{esc(k)}</i><span>{v}</span></div>')
        rows.append(
            f'<div class="zwc {tone}"><div class="zwc-head"><span class="zwc-no">{i:02d}</span>'
            f'<b>{esc(title)}</b><span class="zwc-verdict">{esc(verdict)}</span>'
            f'{f"<span class=zwc-note>{esc(bnote)}</span>" if bnote else ""}</div>'
            f'<div class="zwc-lanes">{"".join(fields)}</div></div>')
    replace(el, f'<div class="zw-cross">{"".join(rows)}</div>')

    # ---------------- 8.1 一生四段 → 四幕时间轴 ----------------
    el = _zw_blocks(soup, "8.1", ["tb"])[0]
    acts = []
    for node in el.select(".tb-jr-node"):
        card = node.select_one(".tb-jr-card")
        title = txt(card.find("b"))
        age_el = card.find(class_="tb-jr-age")
        age_raw = txt(age_el) if age_el else ""
        age = _strip_current(age_raw).replace("-", "–")
        meta = {}
        for sp in card.select(".tb-jr-meta span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            meta[k] = re.sub(r"<[^>]+>", "", v)
        cur = _is_marked_current(age_raw, txt(card)) or ("35" in age_raw and "44" in age_raw)
        acts.append(
            f'<article class="zwa{" current" if cur else ""}">'
            f'<span class="zwa-no">{esc(title)}</span>'
            f'<b class="zwa-age">{esc(age)}</b>'
            f'<span class="zwa-stage">{esc(_pick(meta, "阶段"))}</span>'
            f'<span class="zwa-palace">{esc(_pick(meta, "宫位"))}</span>'
            f'{"<em class=zwa-now>当前</em>" if cur else ""}</article>')
    if acts:
        replace(el, f'<div class="zw-acts">{"".join(acts)}</div>')

    # ---------------- 8.2 三个着力点 → 行动卡 ----------------
    el = _zw_blocks(soup, "8.2", ["fc-grid"])[0]
    cards = []
    for i, c in enumerate(el.select("article.fc"), 1):
        title = txt(c.header)
        title_clean = re.sub(r"^[①②③④⑤]\s*", "", title)
        fields = {}
        for f in c.select(".fc-f"):
            fields[txt(f.find("i"))] = inner(f.find("span"))
        cards.append(
            f'<article class="za-card"><div class="za-top"><span class="za-no">{i:02d}</span>'
            f'<h4>{esc(title_clean)}</h4></div>'
            f'<div class="za-f"><i>盘面依据</i><span>{fields.get("盘面依据", "")}</span></div>'
            f'<div class="za-f"><i>具体做什么</i><span>{fields.get("具体做什么", "")}</span></div>'
            f'<div class="za-f dodont"><i>不要做什么</i><span>{fields.get("不要做什么", "")}</span></div></article>')
    if cards:
        replace(el, f'<div class="zw-actions">{"".join(cards)}</div>')

    # ---------------- 8.3 流年 → 流年编年图 ----------------
    el = _zw_blocks(soup, "8.3", ["tb"])[0]
    years = []
    for rc in el.select(".tb-rc"):
        year = txt(rc.find(class_="tb-rc-k"))
        fields = {}
        for sp in rc.select(".tb-rc-body span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            fields[k] = v
        gz = re.sub(r"<[^>]+>", "", _pick(fields, "干支"))
        palace = _pick(fields, "流年命宫", "命宫")
        hua_raw = re.sub(r"<[^>]+>", "", _pick(fields, "流年四化", "四化"))
        hua_html = []
        for tok in split_outside(hua_raw):
            m = re.search(r"([禄权科忌])$", tok)
            if m:
                ch = m.group(1)
                cl = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}[ch]
                star = tok[:-1].strip()
                hua_html.append(f'<span class="h-{cl}"><i>{ch}</i>{esc(star)}</span>')
            elif tok:
                hua_html.append(f'<span>{esc(tok)}</span>')
        tier = re.sub(r"<[^>]+>", "", _pick(fields, "档位"))
        note = _pick(fields, "读法", "解读")
        cur = year.strip() == "2026" or _is_marked_current(year, tier, note)
        years.append(
            f'<article class="zwy{" current" if cur else ""}">'
            f'<div class="zwy-top"><b class="zwy-y">{esc(year)}</b>'
            f'<span class="zwy-gz">{esc(gz)}</span></div>'
            f'<div class="zwy-meta"><i>流年命宫</i>{palace}'
            f'<div class="zwy-hua">{"".join(hua_html)}</div></div>'
            f'<span class="zwy-tier">{esc(tier)}</span>'
            f'<p class="zwy-note">{note}</p></article>')
    if years:
        replace(el, f'<div class="zw-years">{"".join(years)}</div>')

    # ---------------- 8.4 前事反推 → 验盘时间轴 ----------------
    el = _zw_blocks(soup, "8.4", ["tb"])[0]
    rows = []
    for node in el.select(".tb-jr-node"):
        card = node.select_one(".tb-jr-card")
        title = txt(card.find("b"))
        age = txt(card.find(class_="tb-jr-age")) if card.find(class_="tb-jr-age") else ""
        year = txt(card.find(class_="tb-jr-year")) if card.find(class_="tb-jr-year") else ""
        meta = {}
        for sp in card.select(".tb-jr-meta span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            meta[k] = v
        signal = _pick(meta, "紫微信号", "信号")
        domain = _pick(meta, "领域", "主要领域")
        rows.append(
            f'<div class="zwr"><div class="zwr-when"><b>{esc(year)}</b><span>{esc(age)} 岁</span></div>'
            f'<div class="zwr-dot"><i></i></div>'
            f'<div class="zwr-what"><h5>{esc(title)}<em>反推验证</em></h5>'
            f'<div class="zwr-signal">{signal}</div>'
            f'<p class="zwr-note">{domain}</p></div></div>')
    if rows:
        replace(el, f'<div class="zw-retro">{"".join(rows)}</div>')

    # ---------------- 8.5 后事 → 观察刻度尺 ----------------
    el = _zw_blocks(soup, "8.5", ["tb"])[0]
    cols = []
    for node in el.select(".tb-jr-node"):
        card = node.select_one(".tb-jr-card")
        title = txt(card.find("b"))
        year = txt(card.find(class_="tb-jr-year")) if card.find(class_="tb-jr-year") else ""
        meta = {}
        for sp in card.select(".tb-jr-meta span"):
            k = txt(sp.find("i"))
            v = inner(sp)
            v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
            meta[k] = v
        gz = re.sub(r"<[^>]+>", "", _pick(meta, "干支"))
        obs = _pick(meta, "观察点", "观察")
        cols.append(
            f'<article class="zwf-col"><div class="zwf-year"><b>{esc(year)}</b>'
            f'<span>{esc(gz)}</span></div>'
            f'<em class="zwf-palace">{esc(title)}</em>'
            f'<p>{obs}</p></article>')
    if cols:
        replace(el, f'<div class="zw-future"><div class="zwf-grid">{"".join(cols)}</div></div>')

    # ---------------- 9.1 趋吉 → 行动罗盘（七件套九宫图） ----------------
    el = _zw_blocks(soup, "9.1", ["tb"])[0]
    entries = []
    for it in el.select(".tb-kv-item"):
        lab = txt(it.find("i"))
        val = inner(it.find("b"))
        note = txt(it.find(class_="tb-kv-note"))
        entries.append((lab, val, note))
    if len(entries) == 7:
        hd = find_head(soup, "9.1")
        formula = ""
        if hd is not None:
            hs = hd.select_one(".h3-s")
            if hs is not None:
                formula = txt(hs)
        pos = ["1/1", "1/2", "1/3", "2/3", "3/3", "3/2", "3/1"]
        tiles = []
        for i, (lab, val, note) in enumerate(entries, 1):
            note_html = (f'<div class="zt-note">{esc(note)}</div>'
                         if note and note != "—" else "")
            tiles.append(
                f'<article class="zwp-tile" style="grid-area:{pos[i - 1]}">'
                f'<div class="zt-head"><span class="zt-no">{i:02d}</span>'
                f'<b class="zt-k">{esc(lab)}</b></div>'
                f'<div class="zt-body">{val}</div>{note_html}</article>')
        hub = ('<div class="zwp-hub"><span class="hub-seal">行</span>'
               '<b>趋吉七件套</b><em>行动罗盘</em></div>')
        relay = ('<div class="zwp-relay"><span>取象总诀</span>'
                 f'<p>{esc(formula) if formula else "按禄·权·马取象"}</p></div>')
        replace(el, f'<div class="zw-path zw-luopan" data-art="luopan">'
                    f'{"".join(tiles)}{hub}{relay}</div>')
    elif entries:
        hd = find_head(soup, "9.1")
        sub = ""
        if hd is not None:
            hs = hd.select_one(".h3-s")
            if hs is not None:
                sub = txt(hs)
        h = _ziwei_board_html(entries, kind="ji", hub="趋吉", seal="行", sub=sub)
        if h:
            replace(el, h)

    # ---------------- 9.2 避凶 → 避凶警戒盘 ----------------
    hd = find_head(soup, "9.2")
    if hd is not None:
        sub_el = hd.select_one(".h3-s")
        sub = txt(sub_el) if sub_el is not None else ""
        nxt = hd.find_next_sibling()
        while nxt is not None and not (
                nxt.name in ("ol", "ul") or "plain-list" in (nxt.get("class") or [])):
            if nxt.name in ("h2", "h3"):
                nxt = None
                break
            nxt = nxt.find_next_sibling()
        if nxt is not None:
            nodes = (nxt.find_all("li", recursive=False) if nxt.name in ("ol", "ul")
                     else nxt.find_all("p", recursive=False))
            items = []
            for node in nodes:
                raw = inner(node).strip()
                b0 = node.find("b")
                if b0 is None:
                    continue
                title = b0.get_text(" ", strip=True)
                idx = raw.find("</b>")
                body = raw[idx + 4:] if idx >= 0 else ""
                body = re.sub(r"^\s*(?:——|—|：|:|-)\s*", "", body)
                if title:
                    items.append((title, body))
            if len(items) >= 2:
                h = _ziwei_board_html(items, kind="bi", hub="避凶", seal="避", sub=sub)
                if h:
                    replace(nxt, h)


# ---------------- 对外入口 ----------------

_ZIWEI_SLUG = "ziwei"
_TABLE_HINT = re.compile(r'class="(?:tb(?:["\s-])|imp-list|fc-grid|rec-list|palace-detail)')

# ===== 粗黑线治理 =====
# 报头、KPI、盘眼、章节标题、尾声以及各信息图面板上/下的粗黑线（>1px 的深墨色
# 上/下边线，如 1.2pt / 1.5pt / 2px 等）统一降为 0.5pt 浅发丝线或无；
# 真正的 1px 细线与语义色线（朱砂/青玉/狐橙）保持不动。
_INK_HEAVY_RE = re.compile(
    r"(border-(?:top|bottom)\s*:\s*)([0-9]*\.?[0-9]+)(pt|px)\s+solid\s+var\(--ink\)")

BASE_DELINE_CSS = r"""
/* ===== 去粗黑线：封面报头、KPI、盘眼、章节标题、页脚与面板边线统一收敛 ===== */
.page{border-top:0!important}
.bc-masthead{border-bottom:0!important}
.brand-cover .kpi-row{border-top:0!important}
.pan-essence{border-top:0!important}
h2{border-top:0!important;padding-top:0!important}
footer{border-top:.5pt solid var(--line2)!important}
p.stand{border-top:.5pt solid var(--line2)!important}
.ly-str-sum,.mh-srow.key{border-top:.5pt solid var(--line2)!important}
"""

# ===== 信息图层 L：非紫微 19 术的专属图鉴与舒展版式 =====
# 只作用于非紫微（07_紫微 保持既有基准），由 _inject_css(..., lux=True) 注入。
# 设计取向：减少并列小卡片，把核心盘面做成各术自己的图鉴；正文与标签整体放大一档，
# 让每个术法既保留自身辨识度，又与紫微的纸本档案气质一致。
LUX_CSS = r"""
/* ===== 信息图层 L：19 术专属图鉴与舒展版式 ===== */
@media (min-width:761px){
/* —— 01 六爻：卦象题头 —— */
.ly-hero{display:grid;grid-template-columns:minmax(0,1fr) 12mm minmax(0,1fr);align-items:center;gap:0 4mm;
 margin:3mm 0 4.4mm;padding:4mm 4mm 3.6mm;border:0;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#FCFBF8}
.ly-hex-panel{display:flex;align-items:center;gap:4mm;min-width:0}
.ly-hex-panel.right{flex-direction:row-reverse;text-align:right}
.ly-hex-glyph{display:flex;flex-direction:column;gap:1.8mm;flex:0 0 auto}
.ly-hex-yao{display:block;width:26mm;height:2.4mm;background:var(--ink)}
.ly-hex-yao.yin{background:linear-gradient(90deg,var(--ink) 0 43%,transparent 43% 57%,var(--ink) 57% 100%)}
.ly-hex-yao.moving{background:var(--fox-deep)}
.ly-hex-yao.yin.moving{background:linear-gradient(90deg,var(--fox-deep) 0 43%,transparent 43% 57%,var(--fox-deep) 57% 100%)}
.ly-hex-meta{display:flex;flex-direction:column;gap:.8mm;min-width:0}
.ly-hex-meta i{font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.16em;color:var(--muted)}
.ly-hex-meta b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.3}
.ly-hex-meta span{font-size:6.8pt;color:var(--muted);letter-spacing:.04em}
.ly-hex-arrow{display:flex;align-items:center;justify-content:center;font-family:var(--serif);font-size:14pt;color:var(--fox-deep)}
.ly-fives{grid-template-columns:repeat(3,minmax(0,1fr));gap:5.6mm 6mm}
.ly-five{padding:3.4mm 3mm 3mm}
.ly-days{grid-template-columns:repeat(4,minmax(0,1fr));gap:5.6mm 5mm}
.ly-lrow{padding:3mm 0}

/* —— 02 梅花：主卦三席 + 辅卦两席 —— */
.mh-hexes{grid-template-columns:repeat(6,minmax(0,1fr));gap:6mm 6mm}
.mh-hex{grid-column:span 2;padding:4.4mm 3mm 3.8mm}
.mh-hex:nth-child(4),.mh-hex:nth-child(6){grid-column:2 / span 2}
.mh-hex:nth-child(5),.mh-hex:nth-child(7){grid-column:4 / span 2}
.mh-hex-k{font-size:7pt;letter-spacing:.18em}
.mh-fig{gap:2mm;margin:3mm 0 2.4mm}
.mh-yao{width:21mm;height:2.2mm}
.mh-hex-name{font-size:16pt}
.mh-hex-sub{font-size:7.6pt}
.mh-hex-wx{font-size:6.8pt;margin-top:1.6mm;padding:.15mm 1.4mm}
.mh-hex-note{font-size:8.4pt;line-height:1.72;margin-top:1.8mm;padding-top:1.6mm}

/* —— 03 小六壬：掌诀六宫（3×2） —— */
.xl-orbit{grid-template-columns:repeat(3,minmax(0,1fr))}
.xl-on{padding:3.8mm 2mm 3.4mm;gap:1.2mm;border-bottom:.5pt solid var(--line)}
.xl-on:nth-child(3n){border-right:0}
.xl-on:nth-child(-n+3){border-bottom:.5pt solid var(--line)}
.xl-on:nth-child(n+4){border-bottom:0}
.xl-on-name{font-size:11.8pt}
.xl-on-mk em{font-size:6.6pt;padding:.15mm 1.2mm}
.xl-cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 6mm}

/* —— 04 大六壬：十二支天地盘 + 四课 2×2 大卡 —— */
.lj-col{padding:3.6mm 0 3.2mm;gap:1.2mm}
.lj-jiang{font-size:7.4pt}
.lj-tian{font-size:17pt}
.lj-di{font-size:8.8pt}
.lj-four{grid-template-columns:repeat(2,minmax(0,1fr));gap:6mm 8mm}
.lj-ke{padding:4mm 3.4mm 3.6mm}
.lj-shen{padding:2.2mm 2.6mm}
.lj-shen b{font-size:20pt}
.lj-three{gap:5.6mm 7mm}

/* —— 05 奇门：九宫盘（放大宫位，中宫提亮） —— */
.qm-pal{padding:3.6mm 3.4mm 3.2mm;min-height:38mm}
.qm-pal:nth-child(5){background:#FCFAF5}
.qm-pal-h{padding-bottom:1.6mm}
.qm-pal-h b{font-size:14pt}
.qm-pal-grid{gap:2mm 2.4mm;padding:2.2mm 0 1.8mm}
.qm-pal-grid b{font-size:9.8pt}
.qm-pal-ke{font-size:8.6pt;line-height:1.7;padding-top:1.4mm}
.qm-pal-hai{margin-top:1.6mm}
.qm-pal-hai i{font-size:6pt}
.qm-hai-chip{font-size:6.6pt;padding:.15mm 1.3mm}

/* —— 06 八字：四柱如旧，大运/五行/四法舒展 —— */
.bz-dayun{grid-template-columns:repeat(4,minmax(0,1fr));gap:5.6mm 6mm}
.bz-dy{padding:3.6mm 2.4mm 3.2mm}
.bz-dy-name{font-size:18pt;margin:1.4mm 0 .6mm}
.bz-dy-meta span{font-size:7.8pt;padding:.25mm 1.5mm}
.bz-fives{grid-template-columns:repeat(3,minmax(0,1fr));gap:5.6mm 6mm}
.bz-five{padding:3.4mm 3mm 3mm}
.bz-five-wx{font-size:24pt}
.bz-fasi{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.bz-geju{gap:5.6mm 6mm}

/* —— 08 七政四余：七政两栏档案 + 十二宫三栏星盘 —— */
.qz-planets{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.qz-planet{padding:3.6mm 3mm 3.2mm}
.qz-planet header b{font-size:14pt}
.qz-palaces{grid-template-columns:repeat(3,minmax(0,1fr))}
.qz-pal:nth-child(4n){border-right:.5pt solid var(--line)}
.qz-pal:nth-last-child(-n+4){border-bottom:.5pt solid var(--line)}
.qz-pal:nth-child(3n){border-right:0}
.qz-pal:nth-last-child(-n+3){border-bottom:0}
.qz-pal{padding:3.6mm 3.4mm 3.2mm}
.qz-pal-h b{font-size:12.6pt}
.qz-pal-branch{font-size:28pt;top:5.4mm}

/* —— 09 金口诀：四位 2×2 式盘 —— */
.jk-four{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6mm 7mm;border:0;background:#fff;margin:3mm 0 5.6mm}
.jk-row{display:grid;grid-template-columns:1fr;gap:1.4mm;align-items:start;padding:4.4mm 4mm 4mm;
 border:0;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.jk-row.yong{border-top-color:var(--fox-deep)}
.jk-row-name{flex-direction:row;align-items:baseline;gap:2mm}
.jk-row-name b{font-size:11.4pt}
.jk-row-char{font-size:30pt;line-height:1.15;margin:.8mm 0}
.jk-row-tags{gap:1.4mm 1.6mm}
.jk-row-tags span{font-size:6.8pt;padding:.15mm 1.5mm}
.jk-row-why{grid-column:auto;border-top:.5pt dotted var(--line2);padding-top:1.6mm;font-size:8.4pt;line-height:1.7}
.jk-yong{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.jk-wx{grid-template-columns:repeat(3,minmax(0,1fr));gap:5.6mm 6mm}
.jk-cands{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 6mm}

/* —— 10 择日：十二时辰（3×4 图鉴） —— */
.zr-hours{grid-template-columns:repeat(3,minmax(0,1fr))}
.zr-hc{padding:4mm 2mm 3.6mm;gap:1mm}
.zr-hc:nth-child(6n){border-right:.5pt solid var(--line)}
.zr-hc:nth-child(3n){border-right:0}
.zr-hc:nth-last-child(-n+6){border-bottom:.5pt solid var(--line)}
.zr-hc:nth-last-child(-n+3){border-bottom:0}
.zr-hc-h b{font-size:13pt}
.zr-hc-time{font-size:7.6pt;margin-top:.6mm}
.zr-hc-j{font-size:7pt;margin-top:1.4mm;padding:.3mm 1.8mm}

/* —— 11 风水：洛书九宫（放大九宫格） —— */
.fs-ycell,.fs-fcell{padding:3.6mm 3.4mm 3.2mm;min-height:36mm}
.fs-ycell-h b{font-size:12.4pt}
.fs-ycell-star{font-size:15pt}
.fs-ycell p{font-size:8.4pt;line-height:1.7}
.fs-fcell-star{font-size:12.6pt}
.fs-center{background:#FCFAF5}
.fs-center b{font-size:19pt}

/* —— 12 投资占验：五档窗口两栏 + 时间节点两栏 —— */
.tz-windows{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.tz-win{padding:3.6mm 3.4mm 3.2mm}
.tz-win:last-child:nth-child(odd){grid-column:1 / -1}
.tz-win-dir{font-size:14pt}
.tz-win-tag span{font-size:7pt;padding:.15mm 1.4mm}
.tz-win-row{font-size:8pt;line-height:1.68;padding:1.4mm 0}
.tz-nodes{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.tz-node:last-child:nth-child(odd){grid-column:1 / -1}
.tz-node-k{font-size:16pt}
.tz-node-cond{font-size:8.4pt}
.tz-node-row{font-size:8pt}
.tz-six{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}

/* —— 13 太乙神数：八宫旺衰两栏 —— */
.ty-gongs{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}

/* —— 14 合婚：六维两栏 + 逐柱比对两栏 —— */
.hh-dims{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.hh-compare{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.hh-years{grid-template-columns:repeat(4,minmax(0,1fr));gap:5mm 5mm}

/* —— 15 射覆：候选物象单栏大卡 + 六维两栏 —— */
.sf-cands{grid-template-columns:1fr;gap:6mm}
.sf-cand{padding:4.4mm 4mm 4mm;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-cand header b{font-size:12.6pt}
.sf-cand-prob{font-size:7.4pt;padding:.3mm 1.8mm}
.sf-cand-sub{font-size:8.6pt;line-height:1.72}
.sf-cand-rows{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm}
.sf-cr{padding:1.5mm 0}
.sf-cert{grid-template-columns:repeat(2,minmax(0,1fr));gap:5mm 6mm}

/* —— 16 失物寻人：三术并参 2×2 —— */
.sw-rail{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.sw-four{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.sw-tiles{gap:5.6mm 6mm}
.sw-tile{padding:3mm 0 2.6mm}

/* —— 17 测字：字卡米字格 —— */
.cz-sum{grid-template-columns:56mm minmax(0,1fr);gap:0 8mm;padding:4mm 0}
.cz-char{position:relative;min-height:56mm;gap:1.6mm;padding:4mm 3mm;background:#FCFBF8;border:.5pt solid var(--line2)}
.cz-char::before{content:"";position:absolute;inset:3mm;pointer-events:none;
 background:linear-gradient(to right,transparent calc(50% - .25pt),rgba(186,160,130,.30) 50%,transparent calc(50% + .25pt)),
 linear-gradient(to bottom,transparent calc(50% - .25pt),rgba(186,160,130,.30) 50%,transparent calc(50% + .25pt))}
.cz-char>*{position:relative;z-index:1}
.cz-char b{font-size:58pt}
.cz-dim-mid{padding:2mm 0}

/* —— 18 相术：五官/十二宫两栏图鉴 —— */
.xs-facts{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.xs-organs{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.xs-palaces{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.xs-st{padding:3.6mm 0;grid-template-columns:20mm 46mm minmax(0,1fr);gap:0 5mm}
.xs-st>b{font-size:18pt}

/* —— 19 天文占：黄道星位图 + 四余两栏 + 星曜行加宽 —— */
.tw-sky{margin:3mm 0 5.6mm;padding:4mm 0 3.4mm;border:0;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#FCFBF8}
.tw-sky-head{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;padding:0 2mm 2.4mm}
.tw-sky-head b{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink);letter-spacing:.08em}
.tw-sky-head span{font-size:6.4pt;color:var(--muted);letter-spacing:.06em}
.tw-sky-band{position:relative;margin:0 2mm}
.tw-zsigns{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line)}
.tw-zsign{display:flex;flex-direction:column;align-items:center;gap:.3mm;padding:1.8mm 0 1.4mm;border-right:.5pt dotted var(--line2)}
.tw-zsign:last-child{border-right:0}
.tw-zsign b{font-family:var(--serif);font-size:7.8pt;font-weight:700;color:var(--ink2);white-space:nowrap}
.tw-zsign em{font-style:normal;font-family:var(--num);font-size:5.6pt;color:var(--faint)}
.tw-sky-track{position:relative;height:48mm;margin-top:0;
 background:repeating-linear-gradient(90deg,transparent 0 calc(8.3333% - .5pt),var(--line) calc(8.3333% - .5pt) 8.3333%)}
.tw-mk{position:absolute;display:flex;flex-direction:column;align-items:center;gap:.4mm;transform:translateX(-50%);text-align:center}
.tw-mk::after{content:"";position:absolute;top:2.6mm;width:.5pt;height:10mm;background:var(--line2)}
.tw-mk.l0{top:2mm}
.tw-mk.l1{top:17mm}
.tw-mk.l2{top:32mm}
.tw-mk i{position:relative;z-index:1;display:block;width:3mm;height:3mm;border:1pt solid var(--fox-deep);background:#fff;transform:rotate(45deg)}
.tw-mk b{position:relative;z-index:1;margin-top:.4mm;padding:.2mm 1.4mm;border:.5pt solid var(--line2);background:#fff;font-family:var(--serif);font-size:7.8pt;font-weight:700;color:var(--ink);white-space:nowrap;line-height:1.4}
.tw-mk em{font-style:normal;font-family:var(--num);font-size:5.8pt;color:var(--muted);white-space:nowrap}
.tw-rems{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.tw-says{grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 7mm}
.tw-prow,.tw-phead{grid-template-columns:22mm 38mm 40mm 18mm minmax(0,1fr);gap:0 4mm;padding:3mm 0}

/* —— 20 其他：六爻盘面卡两栏 —— */
.qt-tiles{grid-template-columns:repeat(2,minmax(0,1fr));gap:5mm 7mm}
.qt-tile{padding:3.2mm 0 2.8mm}
.qt-tile i{font-size:6.6pt}
.qt-tile b{font-size:11.4pt;margin:1mm 0 .6mm}
.qt-tile p{font-size:8.2pt;line-height:1.7}
}
"""


def _lux_font_delta(v):
    """非紫微术法的信息图字号整体抬一档，避免小字密排的压缩感。"""
    if v <= 6.4:
        return 0.6
    if v <= 7.9:
        return 0.9
    if v <= 9.5:
        return 0.8
    if v <= 11.5:
        return 0.6
    if v <= 15.0:
        return 0.4
    return 0.0


_LUX_FS_RE = re.compile(r"font-size:(\d+(?:\.\d+)?)pt")


def _lux_scale_css(text):
    def _sub(m):
        v = float(m.group(1))
        nv = round(v + _lux_font_delta(v), 1)
        return f"font-size:{('%g' % nv)}pt"
    return _LUX_FS_RE.sub(_sub, text)


def soften_ink(text):
    """把 >1px 的深墨色上/下边线降为 0.5pt 浅发丝线。

    覆盖 1.2pt（约 1.6px，各信息图面板的下边框）、1.4pt、1.5pt、2px 及以上；
    精确 1px / 1pt 的细线与语义色线不动。另把结论判词图版的外框淡化。
    """
    if not isinstance(text, str) or "var(--ink)" not in text:
        return text
    text = text.replace("border:1.4pt solid var(--ink)", "border:.5pt solid var(--line2)")

    def _sub(m):
        val = float(m.group(2))
        px = val * 96.0 / 72.0 if m.group(3) == "pt" else val
        if px < 1.5:
            return m.group(0)
        return m.group(1) + ".5pt solid var(--line2)"

    return _INK_HEAVY_RE.sub(_sub, text)


def _art():
    """通用语义设计层（util.report_art / libs.util.report_art）。"""
    for path in (("util", "report_art"), ("libs.util", "report_art")):
        try:
            return __import__(".".join(path), fromlist=["report_art"])
        except Exception:
            continue
    return None


def _inject_css(html, lux=True):
    if "<!-- atlas-css-start -->" in html:
        return html
    method = "\n".join((METHOD_CSS, METHOD2_CSS, METHOD3_CSS, METHOD4_CSS, METHOD5_CSS, BAZI_REDESIGN_CSS, BAZI_REDESIGN_CSS_V2, BAZI_REDESIGN_CSS_V4, BAZI_REDESIGN_CSS_V5, BAZI_REDESIGN_CSS_V6, LIUYAO_REDESIGN_CSS, LIUYAO_REDESIGN_CSS_V2, LIUYAO_REDESIGN_CSS_V3, LIUYAO_REDESIGN_CSS_V4))
    tail = ""
    if lux:
        method = _lux_scale_css(method)
        tail = "\n" + LUX_CSS
    art_mod = _art()
    art_css = getattr(art_mod, "ART_CSS", "") if art_mod is not None else ""
    css = ("<!-- atlas-css-start -->\n" + ATLAS_CSS + "\n" + GEN_CSS
           + "\n" + method + "\n" + BASE_DELINE_CSS + tail + "\n" + art_css
           + "\n<!-- atlas-css-end -->")
    css = soften_ink(css)
    return html.replace("</style>", "\n" + css + "\n</style>", 1)


def apply(html, shufa=""):
    """把报告中旧表组件重设计为信息图，并注入样式。

    Art 层会对剩余裸列表 / 裸表格统一补成语义组件，保证 20 术都有完整设计覆盖；
    即使某个术法专属重排因底稿结构漂移未命中，也不会退化成默认列表或裸表。
    """
    global _CUR_ART_SLUG
    _CUR_ART_SLUG = str(shufa or "")
    if not isinstance(html, str) or not html:
        return html
    if BeautifulSoup is None:
        sys.stderr.write("[report_atlas] 缺少 beautifulsoup4：已降级为只注入样式、不做专属图鉴重排\n")
        return _inject_css(html)
    soup = BeautifulSoup(html, "html.parser")
    if shufa == _ZIWEI_SLUG:
        try:
            _ziwei(soup)
        except Exception as exc:
            sys.stderr.write(f"[report_atlas] 紫微专属图鉴重排失败：{exc}\n")
    else:
        bespoke = (_FOUR_ATLAS.get(shufa) or _MORE_ATLAS.get(shufa)
                   or _MORE2_ATLAS.get(shufa) or _MORE3_ATLAS.get(shufa)
                   or _MORE4_ATLAS.get(shufa))
        if bespoke is not None:
            try:
                bespoke(soup)
            except Exception as exc:
                sys.stderr.write(f"[report_atlas] 术法专属图鉴重排失败（{shufa}）：{exc}\n")
    for fn in TRANSFORMS:
        try:
            fn(soup)
        except Exception as exc:
            sys.stderr.write(f"[report_atlas] 通用转换失败（{getattr(fn, '__name__', fn)}）：{exc}\n")
    art_mod = _art()
    if art_mod is not None:
        try:
            art_mod.enrich(soup, shufa=shufa)
        except Exception as exc:
            sys.stderr.write(f"[report_atlas] 通用语义增强失败：{exc}\n")
    html_out = str(soup)
    if art_mod is not None and hasattr(art_mod, "finalize_html"):
        try:
            html_out = art_mod.finalize_html(html_out)
        except Exception:
            pass
    return _inject_css(html_out, lux=(shufa != _ZIWEI_SLUG))


METHOD_CSS = r"""
/* ===== 信息图层 C：六爻 / 梅花 / 小六壬 / 大六壬 专属信息图 ===== */
/* —— 共用：术语索引 —— */
.at-gloss{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.atg-item{display:grid;grid-template-columns:22mm minmax(0,1fr) 44mm;gap:4mm;align-items:baseline;padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.atg-item:last-child{border-bottom:0}
.atg-item b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.atg-item p{margin:0;font-size:8.6pt;line-height:1.7;color:var(--ink2)}
.atg-item em{font-style:normal;font-size:7.2pt;line-height:1.6;color:var(--muted);border-left:.5pt solid var(--line);padding-left:3mm}
/* —— 共用：行动清单（趋吉） —— */
.at-actions{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.ata-item{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:0 4mm;align-items:start;padding:3mm 0;border-bottom:.5pt solid var(--line)}
.ata-item:last-child{border-bottom:0}
.ata-k{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--fox-deep);line-height:1.5;letter-spacing:.02em}
.ata-b p{margin:0}
.ata-main{font-size:9.2pt;line-height:1.78;color:var(--ink);font-weight:500}
.ata-main b{font-family:var(--serif);font-weight:700}
.ata-why{margin-top:.9mm!important;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.7;color:var(--muted)}
.ata-why i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.12em;color:var(--faint);margin-right:1.6mm}
/* —— 共用：方案比选 / 分歧并列 —— */
.at-options{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.at-options.cols2{grid-template-columns:repeat(2,minmax(0,1fr))}
.ato{display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ato.take{border-top-color:var(--fox-deep)}
.ato.off{border-top-color:var(--line2)}
.ato-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.ato-h b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.ato-stamp{margin-left:auto;flex:0 0 auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.12em;
 padding:.2mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.ato.take .ato-stamp{border-color:var(--fox-deep);color:var(--fox-deep)}
.ato-f{display:grid;grid-template-columns:19mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.6mm 0;border-bottom:.5pt dotted var(--line2);font-size:8.2pt;line-height:1.72;color:var(--ink2)}
.ato-f:last-child{border-bottom:0}
.ato-f i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);line-height:1.8}
.ato-f span{overflow-wrap:anywhere}
.ato-f b{color:var(--ink)}
.ato-v{margin-top:auto;padding-top:1.8mm;border-top:.5pt solid var(--line);font-size:8pt;line-height:1.7;color:var(--ink2)}
.ato-v i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.14em;color:var(--faint);margin-bottom:.6mm}
.ato.take .ato-v{color:var(--ink)}
.ato.take .ato-v b{color:var(--fox-deep)}
/* —— 共用：确定性标注 —— */
.at-cert{display:grid;grid-template-columns:repeat(auto-fit,minmax(74mm,1fr));gap:3.6mm 6mm;margin:3mm 0 5.6mm}
.ac-item{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ac-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.ac-h i{font-style:normal;font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.ac-stamp{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.1em;padding:.15mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.ac-item.ok{border-top-color:var(--jade-deep)}
.ac-item.ok .ac-stamp{border-color:var(--jade-deep);color:var(--jade-deep)}
.ac-item.pending{border-top-color:var(--fox-deep)}
.ac-item.pending .ac-stamp{border-color:var(--fox-deep);color:var(--fox-deep)}
.ac-item.doubt{border-top-color:var(--cinnabar)}
.ac-item.doubt .ac-stamp{border-color:var(--cinnabar);color:var(--cinnabar)}
.ac-b{padding-top:1.4mm;font-family:var(--serif);font-size:9.4pt;font-weight:600;line-height:1.62;color:var(--ink)}
.ac-note{margin:1mm 0 0;font-size:7.4pt;line-height:1.7;color:var(--muted)}
/* —— 共用：三段时序 —— */
.at-stages{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.ats{position:relative;display:flex;flex-direction:column;min-width:0;padding:3.2mm 0 2.8mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ats::before{content:"";position:absolute;left:0;top:-1.5pt;width:14mm;height:1.5pt;background:var(--fox-deep)}
.ats-k{font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.ats-b{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 2mm;margin:1.4mm 0 1.2mm}
.ats-b:empty{display:none}
.ats-b b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.2}
.ats-b em{font-style:normal;font-size:7pt;line-height:1.6;color:var(--muted);letter-spacing:.04em}
.ats p{margin:0;font-size:8.2pt;line-height:1.75;color:var(--ink2)}
.ats p b{color:var(--ink)}
/* —— 01 六爻 —— */
.ly-lines{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.ly-lrow{display:grid;grid-template-columns:15mm 11mm minmax(0,1fr) 24mm 22mm minmax(0,1fr);gap:0 3.4mm;align-items:center;padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.ly-lrow.head{padding:1.6mm 0;border-bottom:.5pt solid var(--line2)}
.ly-lrow.head span{font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.ly-lrow:last-child{border-bottom:0}
.ly-ls{font-family:var(--serif);font-size:9.4pt;font-weight:600;color:var(--ink2)}
.ly-pos{font-size:7pt;color:var(--muted);letter-spacing:.06em}
.ly-main{display:flex;align-items:baseline;gap:1.8mm;min-width:0}
.ly-main b{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink)}
.ly-main em{font-style:normal;font-family:var(--num);font-size:7.8pt;color:var(--muted);letter-spacing:.04em}
.ly-chg{font-size:7.4pt;color:var(--muted);line-height:1.6}
.ly-tags{display:flex;flex-wrap:wrap;gap:1mm}
.ly-tag{font-style:normal;font-size:6.4pt;font-weight:700;line-height:1.5;padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap;border-radius:0;background:transparent;margin:0}
.ly-tag.shi{background:var(--fox-deep);border-color:var(--fox-deep);color:#fff}
.ly-tag.ying{border-color:var(--jade-deep);color:var(--jade-deep);background:transparent}
.ly-tag.warn{background:transparent;border-radius:0;border:.5pt solid var(--cinnabar);color:var(--cinnabar);white-space:nowrap;padding:.15mm 1.3mm;margin:0;font-size:6.4pt;font-weight:700;line-height:1.5}
.ly-img{font-size:7.4pt;line-height:1.65;color:var(--muted)}
.ly-sum{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.ly-sum-lead{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 4mm;padding:3.4mm 0 3mm;border-bottom:.5pt solid var(--line)}
.ly-sum-lead>span{flex:1 1 100%;font-size:6.2pt;font-weight:700;letter-spacing:.14em;color:var(--faint)}
.ly-sum-lead b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.3}
.ly-sum-lead b i{font-style:normal;color:var(--fox-deep);margin:0 1.6mm;font-size:12pt}
.ly-sum-lead em{font-style:normal;font-size:7.8pt;color:var(--muted)}
.ly-sum-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 7mm;padding:1.4mm 0 2mm}
.ly-sf{display:grid;grid-template-columns:17mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.9mm 0;border-bottom:.5pt dotted var(--line2)}
.ly-sf:nth-last-child(-n+2){border-bottom:0}
.ly-sf i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;color:var(--faint)}
.ly-sf span{font-size:8.4pt;line-height:1.72;color:var(--ink2);overflow-wrap:anywhere}
.ly-sf b{color:var(--ink)}
.ly-fives{display:grid;grid-template-columns:repeat(auto-fit,minmax(31mm,1fr));gap:4.4mm 4mm;margin:3mm 0 5.6mm}
.ly-five{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ly-five.use{border-top-color:var(--fox-deep)}
.ly-five.yuan{border-top-color:var(--jade-deep)}
.ly-five.ji{border-top-color:var(--cinnabar)}
.ly-five.chou{border-top-color:var(--line2)}
.ly-five header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.ly-five header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.ly-five.use header b{color:var(--fox-deep)}
.ly-five.yuan header b{color:var(--jade-deep)}
.ly-five.ji header b{color:var(--cinnabar)}
.ly-five-main{margin:1.6mm 0 1.2mm;font-family:var(--serif);font-size:9.6pt;font-weight:600;color:var(--ink);line-height:1.55}
.ly-five-tags{display:flex;flex-wrap:wrap;gap:1mm;margin-bottom:1.4mm}
.ly-five-tags i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;color:var(--muted);border:.5pt solid var(--line2);padding:.1mm 1.2mm;white-space:nowrap}
.ly-five p{margin:0;font-size:7.8pt;line-height:1.7;color:var(--muted)}
.ly-five p b{color:var(--ink)}
.ly-strength{display:grid;grid-template-columns:repeat(auto-fit,minmax(74mm,1fr));gap:4.4mm 7mm;margin:3mm 0 5.6mm}
.ly-str{display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.ly-str header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.6mm;border-bottom:.5pt solid var(--line)}
.ly-str header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.ly-str header span{margin-left:auto;font-size:6.8pt;color:var(--muted)}
.ly-str-row{display:grid;grid-template-columns:32mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.7mm 0;border-bottom:.5pt dotted var(--line2);font-size:8.2pt;line-height:1.7;color:var(--ink2)}
.ly-str-row i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.04em;color:var(--faint);line-height:1.8}
.ly-str-row span{overflow-wrap:anywhere}
.ly-str-sum{display:grid;grid-template-columns:32mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:2.2mm 0 0;margin-top:.4mm;border-top:1pt solid var(--ink)}
.ly-str-sum i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--fox-deep)}
.ly-str-sum b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.ly-shijue{display:grid;grid-template-columns:repeat(auto-fit,minmax(72mm,1fr));gap:3.4mm 6mm;margin:3mm 0 5.6mm}
.ly-sj{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.ly-sj.on{border-top-color:var(--jade-deep)}
.ly-sj-h{display:flex;align-items:baseline;gap:1.8mm}
.ly-sj-h b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.ly-sj-extra{font-style:normal;font-size:6.2pt;color:var(--muted);letter-spacing:.04em}
.ly-sj-stamp{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--faint);white-space:nowrap}
.ly-sj.on .ly-sj-stamp{border-color:var(--jade-deep);color:var(--jade-deep)}
.ly-sj p{margin:1mm 0 0;font-size:7.6pt;line-height:1.7;color:var(--muted)}
.ly-days{display:grid;grid-template-columns:repeat(auto-fit,minmax(30mm,1fr));gap:4.4mm 4.6mm;margin:3mm 0 5.6mm}
.ly-day{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ly-day.key{border-top-color:var(--fox-deep)}
.ly-day-h{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.ly-day-h b{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--ink);line-height:1.1}
.ly-day.key .ly-day-h b{color:var(--fox-deep)}
.ly-day-h em{font-style:normal;font-family:var(--num);font-size:7.4pt;font-weight:600;color:var(--muted);letter-spacing:.04em;margin-left:auto}
.ly-df{padding:1.4mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.ly-df:last-child{border-bottom:0}
.ly-df i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.2mm}
.ly-df b{color:var(--ink)}
/* —— 02 梅花 —— */
.mh-hexes{display:grid;grid-template-columns:repeat(auto-fit,minmax(34mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.mh-hex{display:flex;flex-direction:column;align-items:center;min-width:0;padding:2.8mm 2mm 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff;text-align:center}
.mh-hex-k{font-size:6.4pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.mh-fig{display:flex;flex-direction:column;gap:1.5mm;margin:2.4mm 0 2mm}
.mh-tri{display:flex;flex-direction:column;gap:1.5mm}
.mh-tri + .mh-tri{margin-top:.6mm}
.mh-yao{display:block;width:15mm;height:1.5mm;background:var(--ink)}
.mh-yao.yin{background:linear-gradient(90deg,var(--ink) 0 41%,transparent 41% 59%,var(--ink) 59% 100%)}
.mh-hex-name{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--ink);line-height:1.3}
.mh-hex-sub{font-size:6.8pt;color:var(--muted);letter-spacing:.04em;margin-top:.6mm}
.mh-hex-wx{font-style:normal;font-size:6.2pt;font-weight:700;color:var(--muted);border:.5pt solid var(--line2);padding:.1mm 1.2mm;margin-top:1.2mm;white-space:nowrap}
.mh-hex-note{margin:1.4mm 0 0;padding-top:1.2mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.66;color:var(--ink2);width:100%}
.mh-tiyong{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:3.4mm 0 3mm}
.mh-ty{display:grid;grid-template-columns:minmax(0,1fr) 34mm minmax(0,1fr);gap:0 4mm;align-items:center;padding:0 1mm 3mm;border-bottom:.5pt solid var(--line)}
.mh-side{display:flex;flex-direction:column;min-width:0;padding:2.2mm 3mm;border-top:1pt solid var(--line2)}
.mh-side.ti{border-top-color:var(--jade-deep)}
.mh-side.yong{border-top-color:var(--cinnabar)}
.mh-side i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.mh-side b{font-family:var(--serif);font-size:24pt;font-weight:700;color:var(--ink);line-height:1.15;margin:1mm 0 .6mm}
.mh-side b small{font-family:var(--serif);font-size:10pt;font-weight:600;color:var(--muted);margin-left:1.6mm}
.mh-side span{font-size:7.4pt;line-height:1.65;color:var(--muted)}
.mh-rel{text-align:center}
.mh-rel b{display:block;font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.3}
.mh-rel em{font-style:normal;display:block;margin-top:.8mm;font-size:7.4pt;color:var(--muted)}
.mh-rel::after{content:"";display:block;height:.7mm;width:22mm;margin:1.4mm auto 0;background:var(--line2)}
.mh-rel.xiong b{color:var(--cinnabar)}
.mh-rel.xiong::after{background:var(--cinnabar);opacity:.75}
.mh-rel.ji b{color:var(--jade-deep)}
.mh-rel.ji::after{background:var(--jade-deep);opacity:.75}
.mh-ty-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(50mm,1fr));gap:0 6mm;padding:1.6mm 0 0}
.mh-tf{display:grid;grid-template-columns:22mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.5mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.68;color:var(--ink2)}
.mh-tf i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;color:var(--faint)}
.mh-tf span{overflow-wrap:anywhere}
.mh-tf b{color:var(--ink)}
.mh-camp{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:3mm 0}
.mh-bal{display:flex;height:1.4mm;margin:0 0 2.4mm;gap:1mm}
.mh-bal i{display:block}
.mh-bal i.ti{background:var(--jade-deep)}
.mh-bal i.yong{background:var(--cinnabar);opacity:.78}
.mh-camp-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 8mm}
.mh-camp-col header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.mh-camp-col header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.mh-camp-col.ti header b{color:var(--jade-deep)}
.mh-camp-col.yong header b{color:var(--cinnabar)}
.mh-camp-col header span{margin-left:auto;font-size:6.6pt;color:var(--muted)}
.mh-ci{display:grid;grid-template-columns:22mm 1fr 16mm;gap:2mm;align-items:baseline;padding:1.8mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;color:var(--ink2)}
.mh-ci:last-child{border-bottom:0}
.mh-ci span:first-child{font-size:6.6pt;color:var(--muted);letter-spacing:.04em}
.mh-ci b{font-family:var(--serif);font-size:10.6pt;color:var(--ink)}
.mh-ci i{font-style:normal;font-size:7pt;color:var(--muted);text-align:right}
.mh-watch{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.mh-watch.cols2{grid-template-columns:repeat(2,minmax(0,1fr))}
.mh-w{display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.mh-w header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.3mm;border-bottom:.5pt solid var(--line)}
.mh-w header b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink)}
.mh-w-gua{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);padding:1.6mm 0 1mm;line-height:1.3}
.mh-w-quote{font-family:var(--serif);font-size:8.6pt;line-height:1.75;color:var(--ink2);padding-bottom:1.4mm;border-bottom:.5pt dotted var(--line2)}
.mh-w-read{margin-top:1.4mm;font-size:7.8pt;line-height:1.72;color:var(--muted)}
.mh-w-read i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-bottom:.4mm}
.mh-sum{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.mh-srow{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2.6mm;align-items:baseline;padding:2.2mm 0;border-bottom:.5pt dotted var(--line2)}
.mh-srow:last-child{border-bottom:0}
.mh-srow i{font-style:normal;font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.1em;color:var(--muted);line-height:1.9}
.mh-srow span{font-size:8.8pt;line-height:1.72;color:var(--ink2)}
.mh-srow span b{color:var(--ink)}
.mh-srow.key{border-top:1pt solid var(--ink);border-bottom:0}
.mh-srow.key span{font-family:var(--serif);font-size:10.4pt;font-weight:600;color:var(--ink)}
.mh-nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(30mm,1fr));gap:4.4mm 4mm;margin:3mm 0 5.6mm}
.mh-num{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.mh-num header{display:flex;align-items:baseline;gap:2mm}
.mh-num header b{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink);line-height:1.45}
.mh-num-x{font-style:normal;font-family:var(--serif);font-size:30pt;font-weight:700;color:var(--fox-deep);line-height:1.05;margin:1.4mm 0 1mm}
.mh-num-f{font-size:7pt;line-height:1.65;color:var(--muted);padding-bottom:1.2mm;border-bottom:.5pt dotted var(--line2)}
.mh-num-u{margin-top:1.2mm;font-size:7.4pt;line-height:1.68;color:var(--ink2)}
.mh-num-u i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-bottom:.3mm}
.mh-ticks{display:grid;grid-template-columns:repeat(auto-fit,minmax(36mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.mh-tick{position:relative;display:flex;flex-direction:column;min-width:0;padding:4.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.mh-tick::before{content:"";position:absolute;left:0;top:-1.5pt;width:1.6mm;height:5.2mm;background:var(--fox-deep)}
.mh-tick-k{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.5}
.mh-tick p{margin:1mm 0 0;font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.mh-tick p b{color:var(--ink)}
.mh-tick em{font-style:normal;display:block;margin-top:.9mm;padding-top:.8mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.68;color:var(--muted)}
/* —— 03 小六壬 —— */
.xl-steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.xl-step{display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.8mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.xl-step-k{font-size:6.4pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.xl-step-res{display:flex;align-items:baseline;gap:2mm;margin:1.2mm 0 1.6mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.xl-step-res b{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--ink);line-height:1.15}
.xl-step-res em{font-style:normal;font-family:var(--sans);font-size:6pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.xl-step-f{display:grid;grid-template-columns:15mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.4mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.xl-step-f i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.xl-step-f span{overflow-wrap:anywhere}
.xl-step-f.formula span{font-size:7pt;line-height:1.7;color:var(--muted)}
.xl-step-f b{color:var(--ink)}
.xl-palaces{margin:3mm 0 5.6mm}
.xl-orbit{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));margin:0 0 3.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.xl-on{display:flex;flex-direction:column;align-items:center;gap:.8mm;padding:2.4mm 1mm 2.2mm;border-right:.5pt solid var(--line);min-width:0}
.xl-on:last-child{border-right:0}
.xl-on-name{font-family:var(--serif);font-size:9.2pt;font-weight:700;color:var(--muted)}
.xl-on.hit{box-shadow:inset 0 1.4pt 0 var(--fox-deep)}
.xl-on.hit .xl-on-name{color:var(--ink)}
.xl-on-mk{display:flex;gap:.8mm;min-height:3.4mm;flex-wrap:wrap;justify-content:center}
.xl-on-mk em{font-style:normal;font-size:5.6pt;font-weight:700;line-height:1.4;padding:.05mm .9mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.xl-on.hit .xl-on-mk em{border-color:var(--fox-deep);color:var(--fox-deep)}
.xl-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;margin:0}
.xl-card{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.xl-card.hit{border-top-color:var(--fox-deep);border-top-width:1.5pt}
.xl-card header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.3mm;border-bottom:.5pt solid var(--line)}
.xl-card header b{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink)}
.xl-judge{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.08em;padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.xl-judge.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.xl-judge.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.xl-cf{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.5mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.xl-cf:last-child{border-bottom:0}
.xl-cf i{font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.xl-cf span{overflow-wrap:anywhere}
.xl-cf b{color:var(--ink)}
.xl-hit{margin-top:.6mm;padding-top:1.1mm;border-top:.5pt solid var(--line);font-size:6.8pt;font-weight:700;letter-spacing:.04em;color:var(--fox-deep)}
.xl-timing{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:3.2mm 0 3mm}
.xl-tm-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:1.4mm 4mm;padding:0 1mm 2.4mm;border-bottom:.5pt solid var(--line)}
.xl-tm-head i{font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.xl-tm-head b{font-family:var(--serif);font-size:20pt;font-weight:700;color:var(--ink);line-height:1.2}
.xl-tm-head span{font-size:8pt;line-height:1.7;color:var(--ink2)}
.xl-tm-head span b{font-size:8pt;display:inline;font-weight:700;color:var(--ink)}
.xl-beads{display:flex;align-items:center;gap:4mm;padding:3mm 1mm 2.6mm;border-bottom:.5pt solid var(--line)}
.xl-bead{display:flex;flex-direction:column;align-items:center;gap:1.2mm}
.xl-bead b{display:inline-flex;align-items:center;justify-content:center;width:9mm;height:9mm;border:1pt solid var(--ink);border-radius:0;font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--ink);background:#fff}
.xl-bead em{font-style:normal;font-size:6.4pt;color:var(--muted);letter-spacing:.04em}
.xl-beads>i{flex:1;height:.5pt;background:var(--line2)}
.xl-tm-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 8mm;padding-top:1.4mm}
.xl-tm-f{display:grid;grid-template-columns:18mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.8mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.7;color:var(--ink2)}
.xl-tm-f:last-child{border-bottom:0}
.xl-tm-f i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.xl-tm-f b{color:var(--ink)}
.xl-tm-f span{overflow-wrap:anywhere}
.xl-compass{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:3mm 0}
.xl-compass-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 8mm}
.xl-cp-col header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.xl-cp-col header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.xl-cp-col.can header b{color:var(--jade-deep)}
.xl-cp-col.cannot header b{color:var(--cinnabar)}
.xl-cp-col header span{margin-left:auto;font-size:6.4pt;color:var(--muted)}
.xl-cp-list{display:flex;flex-wrap:wrap;gap:1.6mm 2mm;padding:2mm 0}
.xl-cp-chip{display:inline-flex;align-items:baseline;gap:1mm;padding:1mm 2mm;border:.5pt solid var(--line2);font-family:var(--serif);font-size:9pt;font-weight:600;color:var(--ink)}
.xl-cp-chip em{font-style:normal;font-family:var(--sans);font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.xl-cp-col.can .xl-cp-chip{border-color:var(--jade-deep);color:var(--jade-deep)}
.xl-cp-col.can .xl-cp-chip em{color:var(--jade-deep);opacity:.8}
.xl-cp-hit{display:flex;gap:3mm;align-items:baseline;padding:2mm 1mm 0;border-top:.5pt solid var(--line);margin-top:.4mm;font-size:8pt;line-height:1.7;color:var(--ink2)}
.xl-cp-hit i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--faint);white-space:nowrap}
.xl-cp-hit b{color:var(--cinnabar)}
/* —— 04 大六壬 —— */
.lj-plate-wrap{margin:3mm 0 5.6mm}
.lj-plate-legend{display:flex;flex-wrap:wrap;gap:1mm 4mm;align-items:center;margin-bottom:1.4mm;font-size:6.2pt;color:var(--muted);letter-spacing:.04em}
.lj-plate-legend em{font-style:normal;margin-left:auto;color:var(--fox-deep)}
.lj-plate{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.lj-col{display:flex;flex-direction:column;align-items:center;gap:.8mm;padding:2.4mm 0 2.2mm;border-right:.5pt solid var(--line);min-width:0}
.lj-col:last-child{border-right:0}
.lj-col.mark{box-shadow:inset 0 1.4pt 0 var(--fox-deep)}
.lj-jiang{font-style:normal;font-size:6.6pt;font-weight:700;letter-spacing:.04em;color:var(--muted)}
.lj-tian{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.15}
.lj-di{font-family:var(--num);font-size:7pt;color:var(--faint);letter-spacing:.04em}
.lj-col.mark .lj-di,.lj-col.mark .lj-jiang{color:var(--fox-deep)}
.lj-four{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.lj-ke{display:flex;flex-direction:column;min-width:0;padding:2.8mm 2.6mm 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.lj-ke-k{font-size:6.4pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.lj-ke-stack{margin:1.8mm 0 1.4mm}
.lj-shen{display:flex;align-items:baseline;gap:1.6mm;padding:1.6mm 2mm;border:.5pt solid var(--line2);background:#fff}
.lj-shen.top{border-bottom:0}
.lj-shen b{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1.1}
.lj-shen em{font-style:normal;font-size:7pt;color:var(--muted)}
.lj-sheng{display:flex;align-items:center;justify-content:center;gap:1.4mm;padding:1.2mm 0;font-size:6.4pt;color:var(--muted);letter-spacing:.04em}
.lj-sheng::before,.lj-sheng::after{content:"";flex:1;height:.5pt;background:var(--line2)}
.lj-ke-jiang{display:flex;align-items:baseline;gap:2mm;padding:1.2mm 0;border-top:.5pt dotted var(--line2);font-size:8pt;color:var(--ink2)}
.lj-ke-jiang i{font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.08em;color:var(--faint)}
.lj-ke-jiang b{font-family:var(--serif);font-size:9.4pt;color:var(--ink)}
.lj-ke-note{margin:0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.68;color:var(--muted)}
.lj-ke-note i{font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.lj-ke-note b{color:var(--cinnabar)}
.lj-three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.lj-chuan{position:relative;display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.lj-chuan-k{font-size:6.4pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.lj-chuan-h{display:flex;align-items:baseline;gap:2mm;margin:1mm 0 1.4mm}
.lj-chuan-h b{font-family:var(--serif);font-size:26pt;font-weight:700;color:var(--ink);line-height:1.1}
.lj-chuan-tags{display:flex;flex-wrap:wrap;gap:1mm;margin-bottom:1.6mm}
.lj-chuan-tags em{font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.04em;padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);background:transparent;border-radius:0;margin:0;white-space:nowrap}
.lj-chuan-tags em i{font-style:normal;font-size:5.4pt;font-weight:700;color:var(--faint);margin-right:1mm;letter-spacing:.08em}
.lj-chuan-tags em.warn{background:transparent;border-radius:0;border:.5pt solid var(--cinnabar);color:var(--cinnabar);padding:.15mm 1.3mm;margin:0;font-size:6.4pt;font-weight:700;line-height:1.5}
.lj-cf{display:grid;grid-template-columns:17mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.4mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.lj-cf:last-child{border-bottom:0}
.lj-cf i{font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.lj-cf span{overflow-wrap:anywhere}
.lj-cf b{color:var(--ink)}
.lj-signs{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.lj-signs-lead{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 4mm;padding:3mm 0 2.8mm;border-bottom:.5pt solid var(--line)}
.lj-signs-lead>i{font-style:normal;flex:1 1 100%;font-size:6.2pt;font-weight:700;letter-spacing:.14em;color:var(--faint)}
.lj-signs-lead b{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1.25}
.lj-signs-lead em{font-style:normal;font-family:var(--serif);font-size:10pt;color:var(--muted)}
.lj-signs-lead p{flex:1 1 100%;margin:.6mm 0 0;font-size:7.4pt;line-height:1.65;color:var(--muted)}
.lj-signs-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(44mm,1fr));gap:0 7mm;padding:1.2mm 0 1.8mm}
.lj-sg{display:grid;grid-template-columns:18mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.8mm 0;border-bottom:.5pt dotted var(--line2);font-size:8.2pt;line-height:1.68;color:var(--ink2)}
.lj-sg i{font-style:normal;font-size:6.1pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.lj-sg>span{overflow-wrap:anywhere}
.lj-sg b{font-family:var(--serif);color:var(--ink)}
.lj-sg em{display:block;font-style:normal;font-size:7pt;line-height:1.65;color:var(--muted)}
.lj-sg.key{grid-column:1/-1;border-bottom:0;border-top:.5pt solid var(--line);margin-top:.4mm;padding-top:2mm}
.lj-sg.key>span{font-family:var(--serif);font-size:10pt;color:var(--ink)}
.lj-gates{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3mm 6mm;margin:3mm 0 5.6mm}
.lj-gate{display:flex;flex-direction:column;min-width:0;padding:2.2mm 0 2mm;border-top:.5pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.lj-gate header{display:flex;align-items:baseline;gap:2mm}
.lj-gate header b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.lj-gate-stamp{margin-left:auto;flex:0 0 auto;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;padding:.1mm 1.1mm;border:.5pt solid var(--line2);color:var(--faint);white-space:nowrap}
.lj-gate p{margin:1mm 0 0;font-size:7.2pt;line-height:1.65;color:var(--muted)}
.lj-gate p i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1.4mm}
.lj-gate p b{color:var(--ink2)}
.lj-timing{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:3.6mm 6mm;margin:3mm 0 5.6mm}
.lj-tm{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.lj-tm.mute{border-top-color:var(--line)}
.lj-tm>i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.lj-tm>b{font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink);line-height:1.55;margin:1mm 0 .6mm}
.lj-tm>span{font-size:7.4pt;line-height:1.68;color:var(--muted)}
.lj-tm>span b{display:inline;font-family:inherit;font-size:inherit;margin:0;color:var(--ink)}
.lj-correct{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.lj-corr-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 4mm;padding:3mm 0 2.6mm;border-bottom:.5pt solid var(--line)}
.lj-corr-head i{font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.lj-corr-head b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink)}
.lj-corr-head b b{font-size:15pt}
.lj-corr-head span{font-size:7pt;color:var(--muted)}
.lj-corr-body{padding:1mm 0 2mm}
.lj-corr-row{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:3mm;align-items:baseline;padding:1.9mm 0;border-bottom:.5pt dotted var(--line2);font-size:8.2pt;line-height:1.72;color:var(--ink2)}
.lj-corr-row:last-child{border-bottom:0}
.lj-corr-row i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;color:var(--faint)}
.lj-corr-row.bad i,.lj-corr-row.bad b{color:var(--cinnabar)}
.lj-corr-row b{color:var(--ink)}
@media screen and (max-width:760px){
 .atg-item{grid-template-columns:1fr;gap:.6mm}
 .atg-item em{border-left:0;padding-left:0;border-top:.5pt dotted var(--line2);padding-top:.8mm}
 .at-options,.at-options.cols2{grid-template-columns:1fr}
 .at-cert{grid-template-columns:1fr}
 .at-stages{grid-template-columns:1fr}
 .ata-item{grid-template-columns:1fr;gap:.8mm}
 .ato-f{grid-template-columns:16mm minmax(0,1fr)}
 .ly-lrow{grid-template-columns:15mm 1fr auto;row-gap:1.2mm;padding:2.8mm 0}
 .ly-lrow.head{display:none}
 .ly-ls{grid-column:1;grid-row:1}
 .ly-pos{grid-column:2;grid-row:1}
 .ly-tags{grid-column:3;grid-row:1;justify-content:flex-end}
 .ly-main{grid-column:1/3;grid-row:2}
 .ly-chg{grid-column:3;grid-row:2;text-align:right;align-self:end}
 .ly-img{grid-column:1/-1;grid-row:3;border-top:.5pt dotted var(--line2);padding-top:1mm}
 .ly-sum-grid{grid-template-columns:1fr}
 .ly-sf:nth-last-child(-n+2){border-bottom:.5pt dotted var(--line2)}
 .ly-sf:last-child{border-bottom:0}
 .ly-str-row,.ly-str-sum{grid-template-columns:26mm minmax(0,1fr)}
 .mh-ty{grid-template-columns:1fr;gap:2.6mm}
 .mh-rel{padding:1mm 0}
 .mh-camp-grid{grid-template-columns:1fr;gap:2mm 0}
 .mh-hexes{grid-template-columns:repeat(2,minmax(0,1fr))}
 .xl-steps{grid-template-columns:1fr}
 .xl-orbit{grid-template-columns:repeat(3,minmax(0,1fr))}
 .xl-on:nth-child(3n){border-right:0}
 .xl-on:nth-child(-n+3){border-bottom:.5pt solid var(--line)}
 .xl-cards{grid-template-columns:1fr}
 .xl-tm-grid{grid-template-columns:1fr}
 .xl-beads{gap:2mm}
 .xl-compass-grid{grid-template-columns:1fr;gap:2mm 0}
 .lj-plate{grid-template-columns:repeat(6,minmax(0,1fr))}
 .lj-col:nth-child(6n){border-right:0}
 .lj-col:nth-child(-n+6){border-bottom:.5pt solid var(--line)}
 .lj-four{grid-template-columns:1fr 1fr}
 .lj-three{grid-template-columns:1fr}
 .lj-gates{grid-template-columns:1fr}
 .lj-corr-row{grid-template-columns:20mm minmax(0,1fr)}
}
"""


# ---------------- 共用取数与构建 ----------------

def _sec(soup, kw, cls):
    """按标题关键字取本节内指定旧组件的首个元素；找不到返回 None。"""
    try:
        res = blocks_after(soup, kw, [cls])
    except Exception:
        return None
    return res[0] if res else None


def _kv_items(el):
    out = []
    if el is None:
        return out
    for it in el.select(".tb-kv-item"):
        i_el = it.find("i", recursive=False) or it.find("i")
        b_el = it.find("b", recursive=False) or it.find("b")
        lab = inner(i_el) if i_el else ""
        val = inner(b_el) if b_el else ""
        note_el = it.find(class_="tb-kv-note")
        note = inner(note_el) if note_el else ""
        out.append((lab, val, note))
    return out


def _rc_items(el):
    out = []
    if el is None:
        return out
    for rc in el.select(".tb-rc"):
        k_el = rc.find(class_="tb-rc-k")
        key = inner(k_el) if k_el else ""
        fields = []
        body = rc.find(class_="tb-rc-body")
        if body:
            for sp in body.find_all("span", recursive=False):
                i = sp.find("i")
                fields.append((txt(i), field_val(sp)))
        out.append((key, fields))
    return out


def _fc_items(el):
    out = []
    if el is None:
        return out
    for c in el.select("article.fc"):
        hd = c.find("header")
        title = inner(hd) if hd else ""
        fields = []
        for f in c.select(".fc-f"):
            i = f.find("i")
            s = f.find("span")
            fields.append((txt(i), inner(s) if s else ""))
        out.append((title, fields))
    return out


def _rec_items(el):
    out = []
    if el is None:
        return out
    for rec in el.select("article.rec"):
        hd = rec.find("header")
        title = inner(hd) if hd else ""
        fields = []
        for f in rec.select(".rec-f"):
            i = f.find("i")
            s = f.find("span")
            fields.append((txt(i), inner(s) if s else ""))
        out.append((title, fields))
    return out


def _fget(fields, *keys, default=""):
    for k, v in fields:
        kp = strip_tags(k).strip()
        if kp in keys:
            return v
    for k, v in fields:
        kp = strip_tags(k)
        if any(x in kp for x in keys):
            return v
    return default


def _ne(s):
    """「丑（土）」→（丑, 土）。"""
    t = strip_tags(s).strip()
    m = re.match(r"^(.+?)[（(]([^）)]+)[）)]$", t)
    return (m.group(1).strip(), m.group(2).strip()) if m else (t, "")


def _run_terms(soup):
    el = _sec(soup, "术语小抄", "tb-kv")
    items = _kv_items(el)
    if not items:
        return
    rows = []
    for lab, val, note in items:
        nt = re.sub(r"^本盘[：:]\s*", "", strip_tags(note).strip())
        tail = ("本盘 · " + esc(nt)) if nt and nt != "—" else "本盘 · —"
        rows.append(f'<div class="atg-item"><b>{esc(strip_tags(lab))}</b>'
                    f'<p>{val}</p><em>{tail}</em></div>')
    replace(el, f'<div class="at-gloss">{"".join(rows)}</div>')


def _run_kv_actions(soup, kw):
    el = _sec(soup, kw, "tb-kv")
    items = _kv_items(el)
    if not items:
        return
    rows = []
    for i, (lab, val, note) in enumerate(items, 1):
        lp = strip_tags(lab).strip()
        k = f"{i:02d}" if re.fullmatch(r"\d+", lp) else lp
        nt = strip_tags(note).strip()
        why = f'<p class="ata-why"><i>据</i>{note}</p>' if nt and nt not in ("、", "、,", "—") else ""
        rows.append(f'<article class="ata-item"><span class="ata-k">{esc(k)}</span>'
                    f'<div class="ata-b"><p class="ata-main">{val}</p>{why}</div></article>')
    replace(el, f'<div class="at-actions">{"".join(rows)}</div>')


def _render_options(el, items):
    if el is None or not items:
        return
    cards = []
    for title, fields in items:
        take = None
        rows = []
        for k, v in fields:
            kp = strip_tags(k)
            if re.search(r"取谁|本报告取|取用", kp):
                take = v
            else:
                rows.append((k, v))
        adopted = False
        if take:
            tp = strip_tags(take).strip()
            if tp.startswith("取") or re.search(r"[（(]主判[）)]", tp) or "作主判" in tp:
                adopted = True
            if tp.startswith("不取") or "不取" in tp and "取（" not in tp:
                adopted = False
        cls = "ato" + (" take" if adopted else (" off" if take else ""))
        stamp = ""
        if take:
            stamp = "取" if adopted else "不取"
        rh = "".join(f'<div class="ato-f"><i>{esc(strip_tags(k))}</i><span>{v}</span></div>'
                     for k, v in rows)
        foot = f'<div class="ato-v"><i>本报告取谁</i>{take}</div>' if take else ""
        st = f'<em class="ato-stamp">{esc(stamp)}</em>' if stamp else ""
        cards.append(f'<article class="{cls}"><header class="ato-h"><b>{title}</b>{st}</header>'
                     f'{rh}{foot}</article>')
    wrap = "at-options cols2" if len(cards) >= 4 else "at-options"
    replace(el, f'<div class="{wrap}">{"".join(cards)}</div>')


def _run_rel_options(soup, kw, cls="fc-grid"):
    el = _sec(soup, kw, cls)
    items = _fc_items(el) if cls == "fc-grid" else _rec_items(el)
    _render_options(el, items)


def _run_cert(soup, kw="确定性标注"):
    el = _sec(soup, kw, "tb-kv")
    items = _kv_items(el)
    if not items:
        return
    cards = []
    for lab, val, note in items:
        m = re.match(r"^\s*<b>(.*?)</b>\s*[：:]\s*(.*)$", note, re.S)
        if m:
            verdict = strip_tags(m.group(1)).strip()
            rest = m.group(2).strip()
        else:
            tp = strip_tags(note).strip()
            m2 = re.match(r"^([^\s：:]{1,6})\s*[：:]\s*(.*)$", tp)
            verdict = m2.group(1) if m2 else ""
            rest = esc(m2.group(2)) if m2 else esc(tp)
        if "矛盾" in verdict:
            tone = "doubt"
        elif "不确定" in verdict:
            tone = "pending"
        elif "确定" in verdict:
            tone = "ok"
        else:
            tone = "pending"
        cards.append(f'<article class="ac-item {tone}"><header class="ac-h">'
                     f'<i>{esc(strip_tags(lab))}</i>'
                     f'<em class="ac-stamp">{esc(verdict or "标注")}</em></header>'
                     f'<div class="ac-b">{val}</div>'
                     f'{f"<p class=ac-note>{rest}</p>" if rest else ""}</article>')
    replace(el, f'<div class="at-cert">{"".join(cards)}</div>')


def _render_stages(el, stages):
    if el is None or not stages:
        return
    cards = []
    for s in stages:
        b = f'<b>{s["val"]}</b>' if s.get("val") else ""
        em = f'<em>{s["meta"]}</em>' if s.get("meta") else ""
        bb = f'<div class="ats-b">{b}{em}</div>' if (b or em) else ""
        cards.append(f'<article class="ats"><span class="ats-k">{s["k"]}</span>{bb}'
                     f'<p>{s["body"]}</p></article>')
    replace(el, f'<div class="at-stages">{"".join(cards)}</div>')


# ---------------- 01 六爻 ----------------

_LY_TRI = {"乾": [1, 1, 1], "兑": [0, 1, 1], "离": [1, 0, 1], "震": [0, 0, 1],
           "巽": [1, 1, 0], "坎": [0, 1, 0], "艮": [1, 0, 0], "坤": [0, 0, 0]}
_LY_SYM = {"天": "乾", "泽": "兑", "澤": "兑", "火": "离", "離": "离", "雷": "震",
           "风": "巽", "風": "巽", "水": "坎", "山": "艮", "地": "坤"}


def _ly_hex_bits(name):
    """由卦名（如「水雷屯」「震为雷」）取六爻阴阳，顺序自上而下。"""
    nm = re.sub(r"[（(].*?[）)]", "", strip_tags(name or "")).strip()
    nm = re.split(r"[\s·/，,]", nm)[0] if nm else ""
    if "为" in nm:
        t = nm.split("为")[0]
        t = _LY_SYM.get(t, t)
        bits = _LY_TRI.get(t, [1, 1, 1])
        return bits + bits
    if len(nm) >= 2 and nm[0] in _LY_SYM and nm[1] in _LY_SYM:
        return _LY_TRI[_LY_SYM[nm[0]]] + _LY_TRI[_LY_SYM[nm[1]]]
    return [1, 1, 1, 1, 1, 1]


def _ly_moving(text):
    """从「动爻「二、四」」取动爻集合，返回自下而上的爻位序号（初=0）。"""
    m = re.search(r"动爻[「「\"']?([^」」\"'，,。]*)", text or "")
    if not m:
        return set()
    seg = m.group(1)
    if not seg or "无" in seg or "静" in seg:
        return set()
    idx = {"初": 0, "一": 0, "二": 1, "三": 2, "四": 3, "五": 4, "上": 5}
    out = set()
    for ch in seg:
        if ch in idx:
            out.add(idx[ch])
        elif ch.isdigit() and 1 <= int(ch) <= 6:
            out.add(int(ch) - 1)
    return out


def _ly_hero_html(left, right, moving_text):
    bits1 = _ly_hex_bits(left)
    bits2 = _ly_hex_bits(right or left)
    mov = _ly_moving(moving_text)
    sub_left = "动爻：" + (re.sub(r"^.*?[「「]", "", moving_text).strip("」」\"' ") or "无") if moving_text else "六爻皆静"

    def panel(name, bits, side, label, sub):
        yao = []
        for i, b in enumerate(bits):
            cls = "ly-hex-yao" + ("" if b else " yin")
            if side == "left" and (5 - i) in mov:
                cls += " moving"
            yao.append(f'<i class="{cls}"></i>')
        return (f'<div class="ly-hex-panel {side}"><div class="ly-hex-glyph">{"".join(yao)}</div>'
                f'<div class="ly-hex-meta"><i>{esc(label)}</i><b>{esc(name)}</b>'
                f'<span>{esc(sub)}</span></div></div>')

    return (f'<div class="ly-hero">{panel(left, bits1, "left", "本卦", sub_left)}'
            f'<div class="ly-hex-arrow">→</div>'
            f'{panel(right or left, bits2, "right", "变卦", "变卦所归")}</div>')




# ---------------- 01 六爻：视觉重设计 v2（1.1 图例 / 1.2 卦象与卦谱 / 1.4 旺衰七查） ----------------

def _ly_v2_redesign(soup):
    # 1.1 盘图读法/符号 → 图例卡
    for el in _bz_sec_blocks(soup, "1.1"):
        if el.name == "div" and "def-list" in (el.get("class") or []):
            rows = _bz_def_pairs(el)
            if rows:
                cards = "".join(
                    f'<article class="ly-lg"><span class="ly-lg-k">{esc(kt)}</span>'
                    f'<p class="ly-lg-v">{vh}</p></article>'
                    for _kh, vh, kt, _vt in rows)
                replace(el, f'<div class="ly-legend">{cards}</div>')

    # 1.2 本卦/变卦卦象：读取左侧卦画阴阳，注入行表
    bits = []
    for yao in soup.select(".ly-hero .ly-hex-panel.left .ly-hex-yao"):
        bits.append(0 if "yin" in (yao.get("class") or []) else 1)
    lines = soup.select_one(".ly-lines")
    if lines is not None:
        head = lines.select_one(".ly-lrow.head")
        if head is not None:
            head.decompose()
        if lines.select_one(".ly-lines-cap") is None:
            cap = BeautifulSoup(
                '<div class="ly-lines-cap"><b>六爻卦谱</b>'
                '<span>六神 · 爻位 · 本卦六亲干支 · 变卦 · 标记 · 六神类象</span></div>',
                "html.parser").find()
            lines.insert(0, cap)
        rows = [r for r in lines.select(".ly-lrow")
                if "head" not in (r.get("class") or [])]
        for idx, row in enumerate(rows):
            pos = row.select_one(".ly-pos")
            if pos is not None and row.select_one(".ly-line-glyph") is None:
                cls = "yin" if idx < len(bits) and bits[idx] == 0 else "solid"
                gl = BeautifulSoup(f'<span class="ly-line-glyph {cls}"></span>',
                                   "html.parser").find()
                pos.insert_after(gl)

    # 1.4 旺衰七查：补图谱题头
    for strength in soup.select(".ly-strength"):
        if strength.select_one(".ly-str-cap") is None:
            cap = BeautifulSoup(
                '<div class="ly-str-cap"><b>旺衰七查图谱</b>'
                '<span>逐爻查：月令旺衰 · 月建作用 · 日辰作用 · 空亡真假 · 月破真假 · 入墓 · 综合</span></div>',
                "html.parser").find()
            strength.insert(0, cap)

    # 去掉包在六爻图鉴外的旧表壳
    for tb in list(soup.select("div.tb")):
        kids = [c for c in tb.children if getattr(c, "name", None)]
        lykids = [k for k in kids if any(str(c).startswith("ly-") for c in (k.get("class") or []))]
        other = [k for k in kids if k not in lykids and "tb-cap" not in (k.get("class") or [])]
        if lykids and not other:
            for k in list(kids):
                if "tb-cap" in (k.get("class") or []):
                    k.decompose()
                    continue
                tb.insert_before(k)
            tb.decompose()




# ---------------- 01 六爻：4.1 吉凶矩阵 / 4.2 评级说明 v3 ----------------

def _ly_v3_matrix(soup):
    for mx in list(soup.select(".mx-list")):
        base, initial, final, mods = [], None, None, []
        for row in mx.select(".mx-row"):
            item_el = row.select_one(".mx-item")
            fact_el = row.select_one(".mx-fact")
            val_el = row.select_one(".mx-val")
            item = txt(item_el)
            fact = inner(fact_el)
            val = inner(val_el)
            tone = "flat"
            vcls = (val_el.get("class") or []) if val_el is not None else []
            if any(c in vcls for c in ("bad", "xiong")):
                tone = "bad"
            elif any(c in vcls for c in ("good", "ji")):
                tone = "good"
            if "初判" in item:
                initial = (item, fact, val, tone)
            elif "综合落档" in item or "综合" in item:
                final = (item, fact, val, tone)
            elif "修正" in item:
                kind = "plus" if ("加" in item or tone == "good") else "minus"
                mods.append((item, fact, val, tone, kind))
            else:
                base.append((item, fact, val, tone))
        if not (base or initial or final or mods):
            continue
        base_html = []
        for i, (item, fact, val, tone) in enumerate(base, 1):
            base_html.append(
                f'<article class="ly-mx-card {tone}"><header>'
                f'<span class="ly-mx-no">{i:02d}</span><b>{esc(item)}</b></header>'
                f'<p>{fact}</p><em class="ly-mx-val {tone}">{val}</em></article>')
        ini_html = ""
        if initial:
            item, fact, val, tone = initial
            ini_html = (f'<div class="ly-mx-band initial {tone}">'
                        f'<span class="ly-mx-band-k">初判</span>'
                        f'<p>{fact}</p><b>{val}</b></div>')
        mods_html = ""
        if mods:
            mh = []
            for item, fact, val, tone, kind in mods:
                seal = "＋" if kind == "plus" else "－"
                mh.append(
                    f'<div class="ly-mx-mod {kind}">'
                    f'<span class="ly-mx-mod-seal">{seal}</span>'
                    f'<div><em>{esc(item)}</em><p>{fact}</p></div>'
                    f'<b>{val}</b></div>')
            mods_html = f'<div class="ly-mx-mods">{"".join(mh)}</div>'
        fin_html = ""
        if final:
            item, fact, val, tone = final
            fin_html = (f'<div class="ly-mx-band final {tone}">'
                        f'<span class="ly-mx-band-k">综合</span>'
                        f'<p>{fact}</p><b>{val}</b></div>')
        new = (f'<div class="ly-matrix"><div class="ly-mx-cap"><b>吉凶判断矩阵</b>'
               f'<span>三查 → 初判 → 修正 → 综合落档</span></div>'
               f'<div class="ly-mx-base">{"".join(base_html)}</div>'
               f'{ini_html}{mods_html}{fin_html}</div>')
        replace(mx, new)


def _ly_v3_grade(soup):
    blocks = _bz_sec_blocks(soup, "4.2")
    if not blocks:
        return
    # 一句话定性 → 判词条
    for el in list(blocks):
        cls = el.get("class") or []
        if el.name == "p" and "source-p" in cls and "point" in cls:
            label_el = el.select_one(".p-label")
            label = txt(label_el) if label_el is not None else "一句话定性"
            body = inner(el)
            body = re.sub(r'^\s*<span[^>]*class="p-label"[^>]*>.*?</span>\s*', '', body, flags=re.S)
            replace(el, f'<aside class="ly-tldr"><span class="ly-tldr-seal">断</span>'
                       f'<div><em>{esc(label)}</em><p>{body}</p></div></aside>')
    # 七级评级
    for grade in list(soup.select(".grade")):
        h = grade.select_one(".grade-h")
        title = txt(h.find("span")) if h is not None and h.find("span") is not None else "七级评级"
        gval = txt(h.find("b")) if h is not None and h.find("b") is not None else ""
        score_el = h.find("em") if h is not None else None
        score_html = inner(score_el) if score_el is not None else ""
        spans = []
        for sp in grade.select(".grade-bar span"):
            sp_cls = "on" if "on" in (sp.get("class") or []) else ""
            spans.append(f'<span class="{sp_cls}">{esc(txt(sp))}</span>')
        replace(grade,
                f'<div class="ly-grade"><div class="ly-grade-h"><span>{esc(title)}</span>'
                f'<b>{esc(gval)}</b><em>{score_html}</em></div>'
                f'<div class="ly-grade-bar">{"".join(spans)}</div></div>')
    # 分项评分：4.2 的 tb-kv → ly-scores（不依赖后续通用转换）
    for el in blocks:
        if el.name == "div" and el.select_one(".tb-kv") is not None:
            kv = el.select_one(".tb-kv")
            items = []
            for it in kv.select(".tb-kv-item"):
                lab = txt(it.find("i"))
                bel = it.find("b")
                raw = strip_tags(inner(bel)).strip() if bel is not None else ""
                note = inner(it.select_one(".tb-kv-note")) if it.select_one(".tb-kv-note") is not None else ""
                m = re.match(r"\s*([\d.]+)\s*/\s*([\d.]+)\s*", raw)
                if m:
                    num, den = m.group(1), m.group(2)
                    try:
                        pct = max(0, min(100, float(num) / float(den) * 100))
                    except Exception:
                        pct = 0
                    num_html = f'{esc(num)}<em>/{esc(den)}</em>'
                else:
                    pct = 0
                    num_html = esc(raw)
                items.append((lab, num_html, pct, note))
            if items:
                rows_html = "".join(
                    f'<article class="zs-row"><div class="zs-top"><b>{esc(lab)}</b>'
                    f'<span class="zs-num">{num_html}</span></div>'
                    f'<div class="zs-track"><i style="width:{pct:.0f}%"></i></div>'
                    f'<p class="zs-note">{note}</p></article>'
                    for lab, num_html, pct, note in items)
                cap = ('<div class="ly-scores-cap"><b>分项评分</b>'
                       '<span>逐项分数 · 刻度条 · 依据说明</span></div>')
                replace(el, f'<div class="ly-scores">{cap}{rows_html}</div>')
    # 分项评分：zw-scores → ly-scores + 题头
    for sc in list(soup.select(".zw-scores")):
        sc["class"] = ["ly-scores"]
        if sc.select_one(".ly-scores-cap") is None:
            cap = BeautifulSoup(
                '<div class="ly-scores-cap"><b>分项评分</b>'
                '<span>逐项分数 · 刻度条 · 依据说明</span></div>',
                "html.parser").find()
            sc.insert(0, cap)
    # why → 档位说明双栏
    whys = [el for el in blocks if el.name == "div" and "why" in (el.get("class") or [])]
    cards = []
    for w in whys:
        b = w.find("b")
        p = w.find("p")
        title = inner(b) if b is not None else ""
        body = inner(p) if p is not None else ""
        cards.append(
            f'<aside class="why ly-why"><span class="ly-why-mark">档</span>'
            f'<div class="ly-why-body"><b>{title}</b><p>{body}</p></div></aside>')
    if cards:
        replace(whys[0], f'<div class="ly-why-grid">{"".join(cards)}</div>')
        for w in whys[1:]:
            w.decompose()
    # 去旧表壳
    for tb in list(soup.select("div.tb")):
        kids = [c for c in tb.children if getattr(c, "name", None)]
        lykids = [k for k in kids if any(str(c).startswith("ly-") for c in (k.get("class") or []))]
        other = [k for k in kids if k not in lykids]
        if lykids and not other:
            for k in list(kids):
                tb.insert_before(k)
            tb.decompose()


def _ly_v3_redesign(soup):
    _ly_v3_matrix(soup)
    _ly_v3_grade(soup)




# ---------------- 01 六爻：7.1-7.3 / 8.1-8.2 v4 重设计 ----------------

def _ly_v4_bingyao(soup):
    for el in _bz_sec_blocks(soup, "7.1"):
        if el.name == "div" and "def-list" in (el.get("class") or []):
            rows = _bz_def_pairs(el)
            if not rows:
                continue
            wings = []
            for kh, vh, kt, vt in rows:
                kind = "yao" if "药" in kt else "bing"
                seal = "药" if kind == "yao" else "病"
                title = "药 · 对治之方" if kind == "yao" else "病 · 盘面病灶"
                segs = [s for s in re.split(r"(?=[①②③④⑤⑥⑦⑧⑨⑩])", vh) if strip_tags(s).strip()]
                items = []
                if len(segs) > 1 or (segs and re.match(r"\s*[①②③④⑤⑥⑦⑧⑨⑩]", segs[0])):
                    for seg in segs:
                        m = re.match(r"\s*([①②③④⑤⑥⑦⑧⑨⑩])\s*(.*)", seg, flags=re.S)
                        if m:
                            items.append(
                                f'<li><em class="ly-by-mark">{esc(m.group(1))}</em>'
                                f'<p>{m.group(2)}</p></li>')
                        else:
                            items.append(f'<li><em class="ly-by-mark">·</em><p>{seg}</p></li>')
                else:
                    items.append(f'<li><em class="ly-by-mark">·</em><p>{vh}</p></li>')
                wings.append(
                    f'<section class="ly-by-wing {kind}">'
                    f'<header><span class="ly-by-seal">{seal}</span>'
                    f'<div><b>{title}</b><i>{len(items)} 项</i></div></header>'
                    f'<ol class="ly-by-list">{"".join(items)}</ol></section>')
            replace(el, f'<div class="ly-bingyao">{"".join(wings)}</div>')


def _ly_v4_shijue(soup):
    for wrap in list(soup.select(".ly-shijue")):
        if wrap.select_one(".ly-sj-group"):
            continue
        cards = wrap.select(".ly-sj")
        on = [c for c in cards if "off" not in (c.get("class") or [])]
        off = [c for c in cards if "off" in (c.get("class") or [])]

        def grp(title, cls, arr):
            if not arr:
                return ""
            body = "".join(str(c) for c in arr)
            return (f'<section class="ly-sj-group {cls}"><header><b>{title}</b>'
                    f'<em>{len(arr)} 条</em></header>'
                    f'<div class="ly-sj-grid">{body}</div></section>')
        replace(wrap,
                f'<div class="ly-shijue">{grp("成立", "on", on)}{grp("不成立", "off", off)}</div>')


def _ly_v4_days(soup):
    for wrap in list(soup.select(".ly-days")):
        rows = []
        for card in wrap.select(".ly-day"):
            h = card.select_one(".ly-day-h")
            date = txt(h.find("b")) if h is not None and h.find("b") is not None else ""
            gz = txt(h.find("em")) if h is not None and h.find("em") is not None else ""
            dfs = []
            for df in card.select(".ly-df"):
                i_el = df.find("i")
                lab = txt(i_el) if i_el is not None else ""
                val = inner(df)
                val = re.sub(r"^\s*<i>.*?</i>\s*", "", val, flags=re.S)
                dfs.append(f'<div class="ly-df"><i>{esc(lab)}</i><span>{val}</span></div>')
            key = " key" if "key" in (card.get("class") or []) else ""
            rows.append(
                f'<article class="ly-day{key}">'
                f'<div class="ly-day-h"><b>{esc(date)}</b><em>{esc(gz)}</em></div>'
                f'<div class="ly-day-axis"><i></i></div>'
                f'<div class="ly-day-body">{"".join(dfs)}</div></article>')
        if rows:
            replace(wrap, f'<div class="ly-days">{"".join(rows)}</div>')


def _ly_v4_lucky(soup):
    areas5 = ["1/1", "1/2", "1/3", "2/3", "2/1"]
    for el in _bz_sec_blocks(soup, "8.1"):
        ac = el if "at-actions" in (el.get("class") or []) else el.select_one(".at-actions")
        if ac is None:
            continue
        items = ac.select(".ata-item")
        if not items:
            continue
        tiles = []
        for i, it in enumerate(items, 1):
            no = txt(it.select_one(".ata-k")) or f"{i:02d}"
            main_el = it.select_one(".ata-main")
            main_full = inner(main_el) if main_el is not None else ""
            title = ""
            body = main_full
            if main_el is not None:
                b = main_el.find("b")
                if b is not None:
                    title = inner(b)
                    parts, skipped = [], False
                    for ch in main_el.contents:
                        if not skipped and ch is b:
                            skipped = True
                            continue
                        parts.append(str(ch))
                    body = "".join(parts).lstrip("：:，。；; ")
            if not title:
                title = f"行动 {no}"
            why_el = it.select_one(".ata-why")
            why = inner(why_el) if why_el is not None else ""
            why = re.sub(r"^\s*<i>[^<]*</i>\s*", "", why, flags=re.S).strip()
            area = areas5[i - 1] if len(items) == 5 and i <= 5 else "auto"
            tiles.append(
                f'<article class="ly-lk" style="grid-area:{area}">'
                f'<div class="ly-lk-head"><span class="ly-lk-no">{esc(no)}</span>'
                f'<b class="ly-lk-k">{title}</b></div>'
                f'<div class="ly-lk-main">{body}</div>'
                f'{f"<p class=ly-lk-why>{why}</p>" if why else ""}</article>')
        hub = ('<div class="ly-lk-hub"><span class="ly-lk-seal">趋</span>'
               '<b>趋吉图版</b><em>按盘面信号排优先级</em></div>')
        cls = "ly-lucky five" if len(items) == 5 else "ly-lucky"
        replace(ac, f'<div class="{cls}">{"".join(tiles)}{hub}</div>')
        # remove parent tb if now single child
        for tb in list(soup.select("div.tb")):
            kids = [c for c in tb.children if getattr(c, "name", None)]
            if len(kids) == 1 and "ly-lucky" in (kids[0].get("class") or []):
                tb.replace_with(kids[0])


def _ly_v4_avoid(soup):
    for el in _bz_sec_blocks(soup, "8.2"):
        tiles = []
        target = None
        cls = el.get("class") or []
        if el.name == "div" and "plain-list" in cls:
            target = el
            for i, p in enumerate(el.find_all("p"), 1):
                b = p.find("b")
                title = inner(b) if b is not None else ""
                body = inner(p)
                if b is not None:
                    parts, skipped = [], False
                    for ch in p.contents:
                        if not skipped and ch is b:
                            skipped = True
                            continue
                        parts.append(str(ch))
                    body = "".join(parts).lstrip("：:，。；; ")
                if not title:
                    bt = strip_tags(inner(p))
                    title = re.split(r"[：:。；;]", bt)[0].strip()
                    body = inner(p)
                tiles.append(
                    f'<article class="ly-av"><div class="ly-av-head">'
                    f'<span class="ly-av-no">{i:02d}</span>'
                    f'<h5 class="ly-av-title">{esc(strip_tags(title))}</h5></div>'
                    f'<div class="ly-av-b">{body}</div></article>')
        else:
            target = el if "art-ledger" in cls else el.select_one(".art-ledger")
            if target is None:
                continue
            for i, li in enumerate(target.select(".art-li"), 1):
                no = txt(li.select_one(".art-li-no")) or f"{i:02d}"
                k = li.select_one(".art-li-k")
                v = li.select_one(".art-li-v")
                title = inner(k) if k is not None else ""
                title = re.sub(r'<span[^>]*class="art-tag[^"]*"[^>]*>.*?</span>', "", title,
                               flags=re.S).strip()
                body = inner(v) if v is not None else ""
                tiles.append(
                    f'<article class="ly-av"><div class="ly-av-head">'
                    f'<span class="ly-av-no">{esc(no)}</span>'
                    f'<h5 class="ly-av-title">{esc(strip_tags(title))}</h5></div>'
                    f'<div class="ly-av-b">{body}</div></article>')
        if not tiles:
            continue
        mid = len(tiles) // 2
        left = "".join(tiles[:mid])
        right = "".join(tiles[mid:])
        hub = ('<div class="ly-av-hub"><span class="ly-av-seal">避</span>'
               '<b>避凶</b><em>四条，都对应具体结构</em></div>')
        replace(target,
                f'<div class="ly-avoid"><div class="ly-av-rail">'
                f'<div class="ly-av-col">{left}</div>{hub}'
                f'<div class="ly-av-col">{right}</div></div></div>')
        # remove parent tb if single child
        for tb in list(soup.select("div.tb")):
            kids = [c for c in tb.children if getattr(c, "name", None)]
            if len(kids) == 1 and "ly-avoid" in (kids[0].get("class") or []):
                tb.replace_with(kids[0])




def _ly_v5_gaps(soup):
    for el in _bz_sec_blocks(soup, "1.6"):
        if el.name != "div" or "def-list" not in (el.get("class") or []):
            continue
        rows = _bz_def_pairs(el)
        if not rows:
            continue
        cards = []
        for _kh, vh, kt, _vt in rows:
            title, body = kt, vh
            if not title or title in ("·", "•", "-"):
                m = re.match(r"^\s*<b>(.*?)</b>\s*[：:]?\s*", vh, flags=re.S)
                if m:
                    title = strip_tags(m.group(1)).strip()
                    body = vh[m.end():]
                else:
                    title = "补充说明"
                    body = vh
            cards.append(
                f'<article class="ly-gap"><span class="ly-gap-mark">缺</span>'
                f'<div><b>{esc(title)}</b><p>{body}</p></div></article>')
        replace(el,
                f'<div class="ly-gaps"><div class="ly-gaps-cap">'
                f'<b>本盘缺项与降级声明</b><span>缺项不默认齐全 · 降级项只作旁证</span></div>'
                f'{"".join(cards)}</div>')


def _ly_v4_redesign(soup):
    _ly_v4_bingyao(soup)
    _ly_v4_shijue(soup)
    _ly_v4_days(soup)
    _ly_v4_lucky(soup)
    _ly_v4_avoid(soup)
    _ly_v5_gaps(soup)




def _liuyao(soup):
    _run_terms(soup)
    # 1.2 本卦 → 变卦对照表 → 六爻卦谱
    el = _sec(soup, "1.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = ['<div class="ly-lrow head"><span>六神</span><span>爻位</span>'
                '<span>本卦（六亲 · 干支）</span><span>变卦</span><span>标</span>'
                '<span>六神类象</span></div>']
        for key, fields in recs:
            ls = strip_tags(key).strip()
            pos = strip_tags(_fget(fields, "爻位")).strip()
            main_raw = strip_tags(_fget(fields, "本卦")).strip()
            parts = main_raw.split(None, 1)
            liuqin = parts[0] if parts else main_raw
            ganzhi = parts[1] if len(parts) > 1 else ""
            chg = strip_tags(_fget(fields, "变卦")).strip()
            biao = _fget(fields, "标")
            img = strip_tags(_fget(fields, "六神类象")).strip()
            tags = []
            for tk in [x for x in re.split(r"[\s、,，/／]+", strip_tags(biao).strip()) if x]:
                if tk == "世":
                    tags.append('<i class="ly-tag shi">世</i>')
                elif tk == "应":
                    tags.append('<i class="ly-tag ying">应</i>')
                elif re.search(r"破|冲|空|墓|伏", tk):
                    tags.append(f'<i class="ly-tag warn">{esc(tk)}</i>')
                else:
                    tags.append(f'<i class="ly-tag">{esc(tk)}</i>')
            rows.append(
                f'<div class="ly-lrow"><span class="ly-ls">{esc(ls)}</span>'
                f'<span class="ly-pos">{esc(pos)}</span>'
                f'<span class="ly-main"><b>{esc(liuqin)}</b><em>{esc(ganzhi)}</em></span>'
                f'<span class="ly-chg">{esc(chg)}</span>'
                f'<span class="ly-tags">{"".join(tags)}</span>'
                f'<span class="ly-img">{esc(img)}</span></div>')
        replace(el, f'<div class="ly-lines">{"".join(rows)}</div>')
    # 1.2 起卦信息汇总 → 卦体档案
    el = _sec(soup, "1.2", "tb-kv")
    items = _kv_items(el)
    if items:
        lead_lab, lead_val, _ = items[0]
        pv = strip_tags(lead_val).strip()
        if "→" in pv:
            left, right = pv.split("→", 1)
            right_main, _, right_sub = right.strip().partition("，")
        else:
            left, right_main, right_sub = pv, "", ""
        if not right_main:
            right_main = lead_val
            left = ""
        if left:
            lead = (f'<div class="ly-sum-lead"><span>{esc(strip_tags(lead_lab))}</span>'
                    f'<b>{esc(left.strip())}<i>→</i>{esc(right_main.strip())}</b>'
                    f'<em>{esc(right_sub.strip())}</em></div>')
        else:
            lead = (f'<div class="ly-sum-lead"><span>{esc(strip_tags(lead_lab))}</span>'
                    f'<b>{lead_val}</b></div>')
        fh = []
        for lab, val, _n in items[1:]:
            fh.append(f'<div class="ly-sf"><i>{esc(strip_tags(lab))}</i><span>{val}</span></div>')
        replace(el, f'<div class="ly-sum">{lead}<div class="ly-sum-grid">{"".join(fh)}</div></div>')
        lines_el = soup.select_one(".ly-lines")
        if lines_el is not None and left.strip():
            hero = BeautifulSoup(_ly_hero_html(left.strip(), right_main.strip() or left.strip(),
                                               right_sub.strip()), "html.parser").find()
            if hero is not None:
                lines_el.insert_before(hero)
    # 1.3 五神定位
    el = _sec(soup, "1.3", "fc-grid")
    items = _fc_items(el)
    if items:
        tone_map = {"用神": "use", "原神": "yuan", "忌神": "ji", "仇神": "chou"}
        cards = []
        for title, fields in items:
            name = strip_tags(title).strip()
            tone = tone_map.get(name, "")
            main = _fget(fields, "六亲")
            pos = strip_tags(_fget(fields, "爻位")).strip()
            wx = strip_tags(_fget(fields, "五行")).strip()
            status = _fget(fields, "状态")
            tags = []
            if pos:
                tags.append(f'<i>爻位 · {esc(pos)}</i>')
            if wx:
                tags.append(f'<i>五行 · {esc(wx)}</i>')
            cards.append(
                f'<article class="ly-five {tone}"><header><b>{esc(name)}</b></header>'
                f'<div class="ly-five-main">{main}</div>'
                f'<div class="ly-five-tags">{"".join(tags)}</div>'
                f'<p>{status}</p></article>')
        replace(el, f'<div class="ly-fives">{"".join(cards)}</div>')
    # 1.4 旺衰七查表
    el = _sec(soup, "1.4", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            kp = strip_tags(key).strip()
            m = re.match(r"^(.+?)[（(]([^）)]+)[）)]\s*$", kp)
            name, sub = (m.group(1), m.group(2)) if m else (kp, "")
            rows = []
            total = ""
            for k, v in fields:
                kk = strip_tags(k).strip()
                if "综合" in kk:
                    total = v
                else:
                    rows.append(f'<div class="ly-str-row"><i>{esc(kk)}</i><span>{v}</span></div>')
            sumrow = (f'<div class="ly-str-sum"><i>综合</i><b>{esc(strip_tags(total))}</b></div>'
                      if total else "")
            cards.append(f'<article class="ly-str"><header><b>{esc(name)}</b>'
                         f'<span>{esc(sub)}</span></header>{"".join(rows)}{sumrow}</article>')
        replace(el, f'<div class="ly-strength">{"".join(cards)}</div>')
    # 7.2 十字诀
    el = _sec(soup, "7.2", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            vp = strip_tags(val).strip()
            off = "不成立" in vp
            m = re.search(r"[（(]([^）)]+)[）)]", vp)
            extra = m.group(1) if m else ""
            stamp = "不成立" if off else "成立"
            cls = "off" if off else "on"
            ex = f'<span class="ly-sj-extra">{esc(extra)}</span>' if extra else ""
            cards.append(f'<article class="ly-sj {cls}"><div class="ly-sj-h">'
                         f'<b>{esc(strip_tags(lab))}</b>{ex}'
                         f'<em class="ly-sj-stamp">{esc(stamp)}</em></div>'
                         f'<p>{note}</p></article>')
        replace(el, f'<div class="ly-shijue">{"".join(cards)}</div>')
    # 7.3 应期窗口 → 日期刻度
    el = _sec(soup, "7.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            date = strip_tags(key).strip()
            gz = strip_tags(_fget(fields, "干支")).strip()
            allhtml = "".join(v for _, v in fields)
            keycls = " key" if ("最正" in allhtml or "财值日" in allhtml) else ""
            rows = []
            for k, v in fields:
                kk = strip_tags(k).strip()
                if kk == "干支":
                    continue
                rows.append(f'<div class="ly-df"><i>{esc(kk)}</i>{v}</div>')
            cards.append(f'<article class="ly-day{keycls}"><div class="ly-day-h">'
                         f'<b>{esc(date)}</b><em>{esc(gz)}</em></div>{"".join(rows)}</article>')
        replace(el, f'<div class="ly-days">{"".join(cards)}</div>')
    # 8.1 趋吉
    _run_kv_actions(soup, "8.1")
    # 六爻视觉重设计：1.1 图例 / 1.2 卦象卦谱 / 1.4 旺衰七查
    _ly_v2_redesign(soup)
    # 六爻视觉重设计 v3：4.1 吉凶矩阵 / 4.2 评级说明
    _ly_v3_redesign(soup)
    # 六爻视觉重设计 v4：7.1-7.3 / 8.1-8.2
    _ly_v4_redesign(soup)


# ---------------- 02 梅花 ----------------

_MH_TRI = {"乾": [1, 1, 1], "兑": [0, 1, 1], "离": [1, 0, 1], "震": [0, 0, 1],
           "巽": [1, 1, 0], "坎": [0, 1, 0], "艮": [1, 0, 0], "坤": [0, 0, 0]}


def _mh_bars(up, low):
    parts = []
    for tri in (up, low):
        bits = _MH_TRI.get(strip_tags(tri).strip(), [1, 1, 1])
        bars = "".join(f'<i class="mh-yao{" yin" if not b else ""}"></i>' for b in bits)
        parts.append(f'<div class="mh-tri">{bars}</div>')
    return "".join(parts)


def _meihua(soup):
    _run_terms(soup)
    # 1.2 五卦全字段表 → 卦象图谱
    el = _sec(soup, "1.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            k = strip_tags(key).strip()
            gua = strip_tags(_fget(fields, "卦")).strip()
            up = strip_tags(_fget(fields, "上卦")).strip()
            low = strip_tags(_fget(fields, "下卦")).strip()
            wx = strip_tags(_fget(fields, "五行")).strip()
            note = _fget(fields, "说明")
            cards.append(
                f'<article class="mh-hex"><span class="mh-hex-k">{esc(k)}</span>'
                f'<div class="mh-fig">{_mh_bars(up, low)}</div>'
                f'<b class="mh-hex-name">{esc(gua)}</b>'
                f'<span class="mh-hex-sub">上 {esc(up)} · 下 {esc(low)}</span>'
                f'<i class="mh-hex-wx">五行 {esc(wx)}</i>'
                f'<p class="mh-hex-note">{note}</p></article>')
        replace(el, f'<div class="mh-hexes">{"".join(cards)}</div>')
    # 1.3 体用与卦气 → 体用关系图
    el = _sec(soup, "1.3", "tb-kv")
    items = _kv_items(el)
    if items:
        d = {strip_tags(l).strip(): (v, n) for l, v, n in items}

        def side(key, label, cls):
            v, _n = d.get(key, ("", ""))
            t = strip_tags(v).strip()
            m = re.match(r"^(.+?)[（(]([^）)]+)[）)]\s*(?:——|—|--)?\s*(.*)$", t)
            if m:
                name, elem, sub = m.group(1), m.group(2), m.group(3)
            else:
                name, elem, sub = t, "", ""
            sm = f"<small>{esc(elem)}</small>" if elem else ""
            return (f'<div class="mh-side {cls}"><i>{label}</i>'
                    f'<b>{esc(name)}{sm}</b><span>{esc(sub)}</span></div>')

        rel_v, _ = d.get("体用生克", ("", ""))
        rp = strip_tags(rel_v).strip()
        mm = re.match(r"^(.+?)[（(]([^）)]+)[）)]\s*(?:→|->)?\s*(.*)$", rp)
        if mm:
            rel_head = mm.group(1)
            rel_sub = mm.group(2) + ((" → " + mm.group(3)) if mm.group(3) else "")
        else:
            rel_head, rel_sub = rp, ""
        if re.search(r"用克体|体生用|用泄体", rel_head):
            rtone = "xiong"
        elif re.search(r"体克用|用生体|比和", rel_head):
            rtone = "ji"
        else:
            rtone = ""
        facts = []
        order = ["动爻", "卦气旺衰", "克体之卦", "成事概率档", "吉凶评分", "应期粗推", "体党／用党", "体党/用党"]
        seen = set()
        for k in order:
            if k in d and k not in seen:
                seen.add(k)
                v, _n = d[k]
                if strip_tags(v).strip():
                    facts.append(f'<div class="mh-tf"><i>{esc(k)}</i><span>{v}</span></div>')
        for k, (v, _n) in d.items():
            if k not in seen and k not in ("体卦", "用卦", "体用生克") and strip_tags(v).strip():
                facts.append(f'<div class="mh-tf"><i>{esc(k)}</i><span>{v}</span></div>')
        html = (f'<div class="mh-tiyong"><div class="mh-ty">{side("体卦", "体卦 · 我", "ti")}'
                f'<div class="mh-rel {rtone}"><b>{esc(rel_head)}</b><em>{esc(rel_sub)}</em></div>'
                f'{side("用卦", "用卦 · 事", "yong")}</div>'
                f'<div class="mh-ty-facts">{"".join(facts)}</div></div>')
        replace(el, html)
    # 1.4 体党用党逐位统计
    el = _sec(soup, "1.4", "fc-grid")
    items = _fc_items(el)
    if items:
        groups = {"ti": [], "yong": []}
        for title, fields in items:
            gua = strip_tags(_fget(fields, "卦")).strip()
            wx = strip_tags(_fget(fields, "五行")).strip()
            attr = strip_tags(_fget(fields, "归属")).strip()
            g = "yong" if "用" in attr else "ti"
            groups[g].append((strip_tags(title).strip(), gua, wx))
        nt, ny = len(groups["ti"]), len(groups["yong"])

        def col(g, name, cls):
            arr = groups[g]
            wxs = []
            for _t, _g, w in arr:
                if w and w not in wxs:
                    wxs.append(w)
            rows = "".join(f'<div class="mh-ci"><span>{esc(t)}</span>'
                           f'<b>{esc(gua)}</b><i>{esc(wx)}</i></div>'
                           for t, gua, wx in arr)
            return (f'<section class="mh-camp-col {cls}"><header><b>{name}</b>'
                    f'<span>{len(arr)} 位 · {esc("／".join(wxs))}</span></header>{rows}</section>')
        bal = (f'<div class="mh-bal"><i class="ti" style="flex:{nt or 1}"></i>'
               f'<i class="yong" style="flex:{ny or 1}"></i></div>') if (nt or ny) else ""
        replace(el, f'<div class="mh-camp">{bal}<div class="mh-camp-grid">'
                    f'{col("ti", "体党", "ti")}{col("yong", "用党", "yong")}</div></div>')
    # 3.5 错综复三观会合
    el = _sec(soup, "3.5", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            gua = strip_tags(_fget(fields, "卦")).strip()
            quote = _fget(fields, "卦辞")
            read = _fget(fields, "会合读法")
            cards.append(f'<article class="mh-w"><header><b>{title}</b></header>'
                         f'<div class="mh-w-gua">{esc(gua)}</div>'
                         f'<div class="mh-w-quote">{quote}</div>'
                         f'<div class="mh-w-read"><i>会合读法</i>{read}</div></article>')
        wcls = "mh-watch cols2" if len(cards) == 4 else "mh-watch"
        replace(el, f'<div class="{wcls}">{"".join(cards)}</div>')
    # 事态进度三段
    el = _sec(soup, "事态进度三段", "rec-list")
    items = _rec_items(el)
    if items:
        stages = []
        for title, fields in items:
            look = strip_tags(_fget(fields, "看什么")).strip()
            judge = _fget(fields, "本盘判")
            stages.append({"k": esc(strip_tags(title).strip()),
                           "val": "",
                           "meta": f"看什么 · {esc(look)}" if look else "",
                           "body": judge})
        _render_stages(el, stages)
    # 5.1 一句话定性与总断
    el = _sec(soup, "5.1", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, _n in items:
            lp = strip_tags(lab).strip()
            cls = " key" if "落档" in lp else ""
            rows.append(f'<div class="mh-srow{cls}"><i>{esc(lp)}</i><span>{val}</span></div>')
        replace(el, f'<div class="mh-sum">{"".join(rows)}</div>')
    # 8.1 三法并列 → 应期数尺
    el = _sec(soup, "8.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            algo = strip_tags(_fget(fields, "算法")).strip()
            num = strip_tags(_fget(fields, "得数")).strip()
            use = _fget(fields, "本报告用法")
            cards.append(f'<article class="mh-num"><header><b>{title}</b></header>'
                         f'<em class="mh-num-x">{esc(num)}</em>'
                         f'<div class="mh-num-f">{esc(algo)}</div>'
                         f'<div class="mh-num-u"><i>本报告用法</i>{use}</div></article>')
        replace(el, f'<div class="mh-nums">{"".join(cards)}</div>')
    # 8.3 观察刻度表
    el = _sec(soup, "8.3", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            cards.append(f'<article class="mh-tick"><span class="mh-tick-k">{esc(strip_tags(lab))}</span>'
                         f'<p>{val}</p><em>{note}</em></article>')
        replace(el, f'<div class="mh-ticks">{"".join(cards)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")


# ---------------- 03 小六壬 ----------------

def _xl_chips(s, sep="、,，"):
    parts = [x.strip() for x in split_outside(strip_tags(s), sep) if x.strip()]
    out = []
    for p in parts:
        m = re.match(r"^(.+?)（(.+?)）$", p)
        if m:
            out.append(f'<span class="xl-cp-chip">{esc(m.group(1))}<em>{esc(m.group(2))}</em></span>')
        else:
            out.append(f'<span class="xl-cp-chip">{esc(p)}</span>')
    return "".join(out), len(parts)


def _xiaoliuren(soup):
    _run_terms(soup)
    # 1.2 三步掐指
    el = _sec(soup, "1.2", "rec-list")
    recs = _rec_items(el)
    if recs:
        cards = []
        for title, fields in recs:
            res = strip_tags(_fget(fields, "落宫")).strip()
            rows = []
            for k, v in fields:
                kk = strip_tags(k).strip()
                if kk == "落宫":
                    continue
                cls = " formula" if "算式" in kk else ""
                rows.append(f'<div class="xl-step-f{cls}"><i>{esc(kk)}</i><span>{v}</span></div>')
            cards.append(f'<article class="xl-step"><span class="xl-step-k">{esc(strip_tags(title))}</span>'
                         f'<div class="xl-step-res"><b>{esc(res)}</b><em>落宫</em></div>'
                         f'{"".join(rows)}</article>')
        replace(el, f'<div class="xl-steps">{"".join(cards)}</div>')
    # 1.3 六宫全表 → 六宫掌谱
    el = _sec(soup, "1.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        orbit = []
        cards = []
        for key, fields in recs:
            name = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            judge = strip_tags(_fget(fm, "吉凶")).strip()
            benpan = strip_tags(_fget(fm, "本盘")).strip()
            markers = []
            if benpan and "未落" not in benpan:
                markers = [x.strip() for x in re.split(r"[／/、]", benpan) if x.strip()]
            hit = bool(markers)
            mks = "".join(f'<em>{esc(x)}</em>' for x in markers)
            orbit.append(f'<div class="xl-on{" hit" if hit else ""}">'
                         f'<span class="xl-on-name">{esc(name)}</span>'
                         f'<span class="xl-on-mk">{mks}</span></div>')
            jcls = " ji" if judge == "吉" else (" xiong" if judge == "凶" else "")
            rows = []
            for k, v in fm:
                if k in ("吉凶", "本盘"):
                    continue
                rows.append(f'<div class="xl-cf"><i>{esc(k)}</i><span>{v}</span></div>')
            hit_html = f'<div class="xl-hit">本盘 · {esc("／".join(markers))}</div>' if hit else ""
            cards.append(f'<article class="xl-card{" hit" if hit else ""}"><header>'
                         f'<b>{esc(name)}</b><em class="xl-judge{jcls}">{esc(judge)}</em></header>'
                         f'{"".join(rows)}{hit_html}</article>')
        replace(el, f'<div class="xl-palaces"><div class="xl-orbit">{"".join(orbit)}</div>'
                    f'<div class="xl-cards">{"".join(cards)}</div></div>')
    # 6.1 / 6.3 / 6.7 分歧与取谁
    _run_rel_options(soup, "6.1", "fc-grid")
    _run_rel_options(soup, "6.3", "fc-grid")
    _run_rel_options(soup, "6.7", "rec-list")
    # 确定性标注
    _run_cert(soup, "确定性标注")
    # 8.1 应期刻度
    el = _sec(soup, "8.1", "tb-kv")
    items = _kv_items(el)
    if items:
        d = {strip_tags(l).strip(): (v, n) for l, v, n in items}
        head = ""
        beads = ""
        rows = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            if "快慢" in lp:
                m = re.search(r"<b>(.*?)</b>", note)
                big = strip_tags(m.group(1)) if m else strip_tags(note)[:2]
                rest = re.sub(r"^\s*<b>.*?</b>\s*", "", note)
                rest = re.sub(r"^[（(]\s*|[）)]\s*$", "", strip_tags(rest).strip())
                labtxt = lp + ((" · " + strip_tags(val).strip()) if strip_tags(val).strip() else "")
                head = f'<div class="xl-tm-head"><i>{esc(labtxt)}</i><b>{esc(big)}</b><span>{esc(rest)}</span></div>'
            elif "刻度" in lp:
                vp = strip_tags(val)
                nums = re.findall(r"[「『]([^」』]+)[」』]", vp)
                chars = [x for x in re.split(r"[、,，]", nums[0]) if x] if nums else []
                cap_raw = re.sub(r"[（(].*?[）)]", "", strip_tags(note)).strip()
                caps = [x for x in re.split(r"[／/]", cap_raw) if x.strip()]
                bd = []
                for i, ch in enumerate(chars):
                    cap = caps[i].strip() if i < len(caps) else ""
                    bd.append(f'<div class="xl-bead"><b>{esc(ch.strip())}</b><em>{esc(cap)}</em></div>')
                beads = f'<div class="xl-beads">{"<i></i>".join(bd)}</div>' if bd else ""
            else:
                note_html = f'<br><em style="font-style:normal">{note}</em>' if note else ""
                rows.append(f'<div class="xl-tm-f"><i>{esc(lp)}</i><span>{val}{note_html}</span></div>')
        if head or beads or rows:
            replace(el, f'<div class="xl-timing">{head}{beads}'
                        f'<div class="xl-tm-grid">{"".join(rows)}</div></div>')
    # 8.2 四定二不定
    el = _sec(soup, "8.2", "rec-list")
    recs = _rec_items(el)
    if recs:
        title, fields = recs[0]
        can_html, n1 = _xl_chips(title)
        cannot_v = _fget(fields, "不能定方")
        cannot_html, n2 = _xl_chips(cannot_v)
        hit_lab = ""
        hit_val = ""
        for k, v in fields:
            if "踩线" in strip_tags(k):
                hit_lab = strip_tags(k).strip()
                hit_val = v
        hit = (f'<div class="xl-cp-hit"><i>{esc(hit_lab)}</i><div>{hit_val}</div></div>'
               if hit_val else "")
        replace(el, f'<div class="xl-compass"><div class="xl-compass-grid">'
                    f'<section class="xl-cp-col can"><header><b>能定方</b><span>{n1} 宫</span></header>'
                    f'<div class="xl-cp-list">{can_html}</div></section>'
                    f'<section class="xl-cp-col cannot"><header><b>不能定方</b><span>{n2} 宫</span></header>'
                    f'<div class="xl-cp-list">{cannot_html}</div></section></div>{hit}</div>')
    # 8.3 三段
    el = _sec(soup, "8.3", "fc-grid")
    items = _fc_items(el)
    if items:
        stages = []
        for title, fields in items:
            gong = strip_tags(_fget(fields, "宫")).strip()
            ben = _fget(fields, "本盘")
            read = _fget(fields, "读法")
            stages.append({"k": esc(strip_tags(title).strip()), "val": ben,
                           "meta": f"宫 · {esc(gong)}" if gong else "", "body": read})
        _render_stages(el, stages)
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")


# ---------------- 04 大六壬 ----------------

_GAN_JIGONG = {"甲": "寅", "乙": "辰", "丙": "巳", "丁": "未", "戊": "巳",
               "己": "未", "庚": "申", "辛": "戌", "壬": "亥", "癸": "丑"}
_BRANCHES = set("子丑寅卯辰巳午未申酉戌亥")


def _daliuren(soup):
    _run_terms(soup)
    # 1.3 四课先提取日干（定干寄宫）与日支，供 1.2 天地盘谱按本盘标注
    jigong = rizhi = ""
    el13 = _sec(soup, "1.3", "tb-rcs")
    for key, fields in (_rc_items(el13) or []):
        k = strip_tags(key).strip()
        ch = strip_tags(_fget(fields, "下神")).strip()[:1]
        if not jigong and "干" in k and ch in _GAN_JIGONG:
            jigong = _GAN_JIGONG[ch]
        if not rizhi and "支" in k and ch in _BRANCHES:
            rizhi = ch
    # 1.2 天地盘 → 十二支天地盘谱
    el = _sec(soup, "1.2", "tb-rcs")
    recs = _rc_items(el)
    if len(recs) >= 2:
        tian = recs[0][1]
        jiang = {strip_tags(k).strip(): strip_tags(v).strip() for k, v in recs[1][1]}
        marks = {x for x in (rizhi, jigong) if x}
        cols = []
        for di, tv in tian:
            d = strip_tags(di).strip()
            t = strip_tags(tv).strip()
            j = jiang.get(d, "")
            mark = " mark" if d in marks else ""
            cols.append(f'<div class="lj-col{mark}"><em class="lj-jiang">{esc(j)}</em>'
                        f'<b class="lj-tian">{esc(t)}</b><span class="lj-di">{esc(d)}</span></div>')
        labs = []
        if rizhi:
            labs.append(f"日支（{rizhi}）")
        if jigong:
            labs.append(f"干寄宫（{jigong}）")
        note = f"<em>赭线标{' · '.join(labs)}</em>" if labs else ""
        legend = ('<div class="lj-plate-legend"><span>天将</span><span>天盘</span>'
                  f'<span>地盘</span>{note}</div>')
        replace(el, f'<div class="lj-plate-wrap">{legend}<div class="lj-plate">{"".join(cols)}</div></div>')
    # 1.3 四课
    el = _sec(soup, "1.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            k = strip_tags(key).strip()
            up_n, up_e = _ne(_fget(fields, "上神"))
            dn_n, dn_e = _ne(_fget(fields, "下神"))
            jiang = strip_tags(_fget(fields, "天将")).strip()
            sheng = strip_tags(_fget(fields, "上下生克")).strip()
            note = _fget(fields, "说明")
            cards.append(
                f'<article class="lj-ke"><span class="lj-ke-k">{esc(k)}</span>'
                f'<div class="lj-ke-stack">'
                f'<div class="lj-shen top"><b>{esc(up_n)}</b><em>{esc(up_e)}</em></div>'
                f'<div class="lj-sheng">{esc(sheng)}</div>'
                f'<div class="lj-shen"><b>{esc(dn_n)}</b><em>{esc(dn_e)}</em></div></div>'
                f'<div class="lj-ke-jiang"><i>天将</i><b>{esc(jiang)}</b></div>'
                f'<p class="lj-ke-note"><i>说明</i>{note}</p></article>')
        replace(el, f'<div class="lj-four">{"".join(cards)}</div>')
    # 1.4 三传
    el = _sec(soup, "1.4", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            k = strip_tags(key).strip()
            zhi = strip_tags(_fget(fields, "支")).strip()
            jiang = strip_tags(_fget(fields, "天将")).strip()
            liuqin = strip_tags(_fget(fields, "六亲")).strip()
            kong = strip_tags(_fget(fields, "旬空")).strip()
            chang = strip_tags(_fget(fields, "长生")).strip()
            rel = _fget(fields, "关系")
            tags = []
            if jiang:
                tags.append(f'<em><i>将</i>{esc(jiang)}</em>')
            if liuqin:
                tags.append(f'<em><i>亲</i>{esc(liuqin)}</em>')
            if chang:
                tags.append(f'<em><i>长生</i>{esc(chang)}</em>')
            if kong:
                kc = " warn" if kong == "是" else ""
                tags.append(f'<em class="{kc.strip()}"><i>空</i>{esc(kong)}</em>')
            rows = []
            for kk, vv in fields:
                kp = strip_tags(kk).strip()
                if kp in ("支", "天将", "六亲", "旬空") or "长生" in kp:
                    continue
                rows.append(f'<div class="lj-cf"><i>{esc(kp)}</i><span>{vv}</span></div>')
            cards.append(f'<article class="lj-chuan"><span class="lj-chuan-k">{esc(k)}</span>'
                         f'<div class="lj-chuan-h"><b>{esc(zhi)}</b></div>'
                         f'<div class="lj-chuan-tags">{"".join(tags)}</div>'
                         f'{"".join(rows)}</article>')
        replace(el, f'<div class="lj-three">{"".join(cards)}</div>')
    # 1.5 课体、旬空、神煞
    el = _sec(soup, "1.5", "tb-kv")
    items = _kv_items(el)
    if items:
        lead_html = ""
        tiles = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            vp = strip_tags(val).strip()
            nt = note.strip()
            if "课体" in lp:
                parts = [x for x in re.split(r"[、，,]", vp) if x.strip()]
                main = parts[0] if parts else vp
                rest = " / ".join(parts[1:]) if len(parts) > 1 else ""
                m = re.search(r"<code>(.*?)</code>", nt)
                notep = f'<p>{note}</p>' if nt and nt not in ("、",) else ""
                lead_html = (f'<div class="lj-signs-lead"><i>{esc(lp)}</i>'
                             f'<b>{esc(main)}</b>{f"<em>{esc(rest)}</em>" if rest else ""}{notep}</div>')
            else:
                keycls = " key" if "类神" in lp else ""
                em = f'<em>{note}</em>' if nt and nt not in ("、",) else ""
                spans = f'<span>{val}{em}</span>' if keycls else f'<span>{val}{em}</span>'
                tiles.append(f'<div class="lj-sg{keycls}"><i>{esc(lp)}</i>{spans}</div>')
        nonkey = [t for t, k in zip(tiles, [x for x in items if "课体" not in strip_tags(x[0])]) if "类神" not in strip_tags(k[0])]
        keys = [t for t, k in zip(tiles, [x for x in items if "课体" not in strip_tags(x[0])]) if "类神" in strip_tags(k[0])]
        replace(el, f'<div class="lj-signs">{lead_html}<div class="lj-signs-grid">'
                    f'{"".join(nonkey)}{"".join(keys)}</div></div>')
    # 2.2 未成立课体 → 宗门判定谱
    el = _sec(soup, "2.2", "tb-vds")
    if el is not None:
        gates = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            btxt = txt(badge) if badge else ""
            ps = []
            for sp in vd.select(".tb-rc-body span"):
                i = sp.find("i")
                k = strip_tags(txt(i))
                k = re.sub(r"[（(].*?[）)]", "", k).strip()
                v = field_val(sp)
                ps.append(f'<p><i>{esc(k)}</i>{v}</p>')
            if not title and not ps:
                continue
            gates.append(f'<article class="lj-gate"><header><b>{esc(title)}</b>'
                         f'<em class="lj-gate-stamp">{esc(btxt)}</em></header>{"".join(ps)}</article>')
        if gates:
            replace(el, f'<div class="lj-gates">{"".join(gates)}</div>')
    # 确定性标注
    _run_cert(soup, "确定性标注")
    # 8.1 三传定位 → 三段
    el = _sec(soup, "8.1", "fc-grid")
    items = _fc_items(el)
    if items:
        stages = []
        for title, fields in items:
            chuan = _fget(fields, "传")
            zj = _fget(fields, "支／将") or _fget(fields, "支/将")
            read = _fget(fields, "判读")
            stages.append({"k": esc(strip_tags(title).strip()), "val": chuan,
                           "meta": zj, "body": read})
        _render_stages(el, stages)
    # 8.2 应期与观察点
    el = _sec(soup, "8.2", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            cls = " mute" if "不给" in lp else ""
            cards.append(f'<article class="lj-tm{cls}"><i>{esc(lp)}</i>'
                         f'<b>{val}</b><span>{note}</span></article>')
        replace(el, f'<div class="lj-timing">{"".join(cards)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")
    # 分歧 A / C 方案比选
    _run_rel_options(soup, "分歧 A", "rec-list")
    _run_rel_options(soup, "分歧 C", "rec-list")
    # 分歧 B 三传修正
    el = _sec(soup, "分歧 B", "tb-kv")
    items = _kv_items(el)
    if items:
        head = ""
        rows = []
        for lab, val, _n in items:
            lp = strip_tags(lab).strip()
            if "修正值" in lp:
                vp = strip_tags(val).strip()
                main, _, rest = vp.partition("（")
                rest = rest.rstrip("）").strip()
                if "同字段" in rest or "修正为" in rest:
                    rest = ""
                head = (f'<div class="lj-corr-head"><i>{esc(lp)}</i>'
                        f'<b>{esc(main.strip())}</b>'
                        f'{f"<span>（{esc(rest)}）</span>" if rest else ""}</div>')
            else:
                cls = " bad" if re.search(r"错|原值", lp) else ""
                rows.append(f'<div class="lj-corr-row{cls}"><i>{esc(lp)}</i>'
                            f'<div>{val}</div></div>')
        if head or rows:
            replace(el, f'<div class="lj-correct">{head}'
                        f'<div class="lj-corr-body">{"".join(rows)}</div></div>')


_FOUR_ATLAS = {"liuyao": _liuyao, "meihua": _meihua,
               "xiaoliuren": _xiaoliuren, "daliuren": _daliuren}


METHOD2_CSS_A = r"""
/* ===== 信息图层 D：奇门 / 八字 专属信息图 ===== */
/* —— 05 奇门 —— */
.qm-palaces{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:3mm 0 5.6mm;
 border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qm-pal{display:flex;flex-direction:column;min-width:0;padding:2.4mm 2.8mm 2.2mm;
 border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#fff}
.qm-pal:nth-child(3n){border-right:0}
.qm-pal:nth-last-child(-n+3){border-bottom:0}
.qm-pal-h{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line2)}
.qm-pal-h b{font-family:var(--serif);font-size:12.6pt;font-weight:700;color:var(--ink);line-height:1.25}
.qm-pal-h span{font-size:6.8pt;color:var(--muted);letter-spacing:.04em}
.qm-pal-h em{margin-left:auto;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;
 color:var(--faint);border:.5pt solid var(--line2);padding:.05mm 1mm}
.qm-pal-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.2mm 2mm;padding:1.6mm 0 1.2mm}
.qm-pal-grid div{display:flex;flex-direction:column;gap:.1mm;min-width:0}
.qm-pal-grid i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint)}
.qm-pal-grid b{font-family:var(--serif);font-size:8.4pt;font-weight:600;color:var(--ink);line-height:1.45;overflow-wrap:anywhere}
.qm-pal-ke{margin:0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.62;color:var(--ink2)}
.qm-pal-ke i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.qm-pal-hai{display:flex;flex-wrap:wrap;gap:.8mm;align-items:center;margin-top:1.2mm}
.qm-pal-hai i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:.4mm}
.qm-hai-chip{font-style:normal;font-size:6pt;font-weight:700;line-height:1.45;padding:.1mm 1.1mm;
 border:.5pt solid var(--cinnabar);color:var(--cinnabar);white-space:nowrap}
.qm-pal.empty .qm-pal-ke{color:var(--faint)}
.qm-ju{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qm-ju-lead{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 4mm;padding:3mm 0 2.6mm;border-bottom:.5pt solid var(--line)}
.qm-ju-lead>i{font-style:normal;flex:1 1 100%;font-size:6.2pt;font-weight:700;letter-spacing:.14em;color:var(--faint)}
.qm-ju-lead b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.3}
.qm-ju-lead b em{font-style:normal;color:var(--muted);font-size:10pt;font-weight:600;margin-left:1.6mm}
.qm-ju-lead span{margin-left:auto;font-family:var(--num);font-size:7.8pt;color:var(--ink2);letter-spacing:.02em}
.qm-ju-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:0 7mm;padding:1.2mm 0 1.8mm}
.qm-jf{display:grid;grid-template-columns:20mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.7mm 0;
 border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.68;color:var(--ink2)}
.qm-jf i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.qm-jf span{overflow-wrap:anywhere}
.qm-jf b{color:var(--ink)}
.qm-jf.key span{font-family:var(--serif);font-size:9pt;font-weight:600;color:var(--ink)}
.qm-jf.key i{color:var(--fox-deep)}
.qm-routes{display:grid;grid-template-columns:repeat(auto-fit,minmax(48mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.qm-route{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qm-route header{padding-bottom:1.3mm;border-bottom:.5pt solid var(--line)}
.qm-route header b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45}
.qm-route-core{display:flex;align-items:baseline;gap:2mm;margin:1.6mm 0 1mm}
.qm-route-core b{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--fox-deep);line-height:1.15}
.qm-route-core em{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.qm-route-f{display:flex;align-items:baseline;gap:2mm;padding:1.1mm 0;border-top:.5pt dotted var(--line2);font-size:7.6pt;color:var(--ink2)}
.qm-route-f i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint)}
.qm-route-st{margin:1mm 0 0;font-size:7.6pt;line-height:1.68;color:var(--muted)}
.qm-route-st b{color:var(--ink)}
.qm-judge{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qm-jcard{display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qm-jcard.flag{border-top-color:var(--cinnabar)}
.qm-jcard header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.qm-jcard header b{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink)}
.qm-jcard-stamp{margin-left:auto;flex:0 0 auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qm-jcard.flag .qm-jcard-stamp{border-color:var(--cinnabar);color:var(--cinnabar)}
.qm-jcard-row{padding:1.6mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.72;color:var(--ink2)}
.qm-jcard-row:last-child{border-bottom:0}
.qm-jcard-row i{display:block;font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.2mm}
.qm-jcard-row b{color:var(--ink)}
.qm-layers{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qm-layer{display:grid;grid-template-columns:30mm minmax(0,1fr);gap:0 4.4mm;padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.qm-layer:last-child{border-bottom:0}
.qm-layer-k{display:flex;flex-direction:column;gap:.4mm}
.qm-layer-k .qm-lno{font-family:var(--num);font-size:6.4pt;font-weight:600;letter-spacing:.08em;color:var(--fox-deep)}
.qm-layer-k b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45}
.qm-layer-b p{margin:0}
.qm-lc{font-size:8.2pt;line-height:1.7;color:var(--ink)}
.qm-lj{display:flex;flex-wrap:wrap;align-items:baseline;gap:.8mm 2mm;margin-top:.9mm!important;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.qm-lj i,.qm-lr i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-right:1.4mm}
.qm-lr{margin-top:.7mm!important;font-size:7.2pt;line-height:1.66;color:var(--muted)}
.qm-lv{flex:0 0 auto;font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.1mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qm-lv.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.qm-lv.mid{border-color:var(--fox-deep);color:var(--fox-deep)}
.qm-lv.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.qm-cross{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qm-xcard{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qm-xcard header{padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.qm-xcard header b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.qm-xrel{display:flex;flex-direction:column;gap:.8mm;padding:1.6mm 0 1.2mm}
.qm-xrel b{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink);line-height:1.4}
.qm-xrel.ji b{color:var(--jade-deep)}
.qm-xrel.xiong b{color:var(--cinnabar)}
.qm-xrel em{font-style:normal;font-size:7pt;color:var(--muted)}
.qm-xpos{padding:1mm 0 1.2mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.65;color:var(--muted)}
.qm-xpos i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.qm-xtxt{margin:0;font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.qm-vs{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qm-vs-h,.qm-vs-row{display:grid;grid-template-columns:20mm minmax(0,1fr) minmax(0,1fr);gap:0 5mm;padding:2mm 0;border-bottom:.5pt solid var(--line)}
.qm-vs-h{padding:1.6mm 0;border-bottom:.5pt solid var(--line2)}
.qm-vs-h span{font-size:5.8pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.qm-vs-row:last-child{border-bottom:0}
.qm-vs-row>i{font-style:normal;font-family:var(--serif);font-size:8.8pt;font-weight:700;color:var(--ink);line-height:1.6}
.qm-vs-a{font-size:8pt;line-height:1.7;color:var(--ink2)}
.qm-vs-b{font-size:8pt;line-height:1.7;color:var(--ink2);padding-left:3.4mm;border-left:.5pt solid var(--line2)}
.qm-vs-a b,.qm-vs-b b{color:var(--ink)}
.qm-timing{display:grid;grid-template-columns:repeat(auto-fit,minmax(38mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.qm-tm{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.qm-tm>i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;color:var(--muted);line-height:1.5}
.qm-tm>em{font-style:normal;font-size:6.8pt;color:var(--faint);margin:.8mm 0 1mm;line-height:1.5}
.qm-tm>p{margin:0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.qm-tm>p b{color:var(--ink)}
.qm-dirs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qm-dir{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.qm-dir.top{border-top-color:var(--fox-deep)}
.qm-dir.good{border-top-color:var(--jade-deep)}
.qm-dir.bad{border-top-color:var(--cinnabar)}
.qm-dir-top{display:flex;align-items:baseline;gap:2.4mm;padding-bottom:1.3mm;border-bottom:.5pt solid var(--line)}
.qm-dir-name{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.2}
.qm-dir.top .qm-dir-name{color:var(--fox-deep)}
.qm-dir.bad .qm-dir-name{color:var(--cinnabar)}
.qm-dir-grade{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.1em;
 padding:.15mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qm-dir.top .qm-dir-grade{background:var(--fox-deep);border-color:var(--fox-deep);color:#fff}
.qm-dir.good .qm-dir-grade{border-color:var(--jade-deep);color:var(--jade-deep)}
.qm-dir.bad .qm-dir-grade{border-color:var(--cinnabar);color:var(--cinnabar)}
.qm-dir-gong{padding:1.3mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.6pt;color:var(--ink2)}
.qm-dir-gong i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.qm-dir-use{margin:1.4mm 0 0;font-size:8pt;line-height:1.7;color:var(--ink)}
.qm-dir-use i,.qm-dir-why i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.qm-dir-why{margin:.7mm 0 0;font-size:7.4pt;line-height:1.68;color:var(--muted)}
.qm-hours{display:grid;grid-template-columns:repeat(auto-fit,minmax(48mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.qm-hour{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.qm-hour.top{border-top-color:var(--fox-deep)}
.qm-hour.good{border-top-color:var(--jade-deep)}
.qm-hour.bad{border-top-color:var(--cinnabar)}
.qm-hour-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.qm-hour-h b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink);line-height:1.3}
.qm-hour.bad .qm-hour-h b{color:var(--cinnabar)}
.qm-hour-h em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qm-hour.top .qm-hour-h em{background:var(--fox-deep);border-color:var(--fox-deep);color:#fff}
.qm-hour.bad .qm-hour-h em{border-color:var(--cinnabar);color:var(--cinnabar)}
.qm-hour-time{font-family:var(--serif);font-size:10.4pt;font-weight:600;color:var(--ink);padding:1.4mm 0 1mm;line-height:1.5}
.qm-hour-tags{display:flex;flex-wrap:wrap;gap:1mm;padding-bottom:1.2mm;border-bottom:.5pt dotted var(--line2)}
.qm-hour-tags span{font-size:6.4pt;font-weight:700;color:var(--muted);border:.5pt solid var(--line2);padding:.1mm 1.2mm;white-space:nowrap}
.qm-hour-map{font-size:7.2pt;line-height:1.65;color:var(--muted);padding-top:1.1mm}
.qm-hour-map i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.qm-hour-judge{margin:1mm 0 0;font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.qm-hour-judge b{color:var(--ink)}
/* —— 06 八字 —— */
.bz-rel{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.bz-rcard{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-rcard.rest{border-top-color:var(--line2)}
.bz-rcard header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.bz-rcard header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.bz-rcard-pos{font-family:var(--serif);font-size:9.6pt;font-weight:600;color:var(--ink);padding:1.4mm 0 1mm}
.bz-rcard p{margin:0;font-size:7.8pt;line-height:1.7;color:var(--muted)}
.bz-rcard p b{color:var(--ink)}
.bz-ws{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.bz-wm{display:flex;flex-direction:column;min-width:0;padding:3mm 0 2.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-wm header{padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.bz-wm header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink);line-height:1.45}
.bz-wm-algo{padding:1.4mm 0;font-size:7.6pt;line-height:1.68;color:var(--muted);border-bottom:.5pt dotted var(--line2)}
.bz-wm-algo i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.bz-wm-score{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 3mm;padding-top:1.8mm}
.bz-wm-score b{font-family:var(--serif);font-size:24pt;font-weight:700;color:var(--fox-deep);line-height:1}
.bz-wm-score em{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.bz-wm-score span{font-family:var(--serif);font-size:10.4pt;font-weight:600;color:var(--ink)}
.bz-wm-score span b{font-size:10.4pt;color:var(--cinnabar)}
.bz-geju{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.bz-gj{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-gj.take{border-top-color:var(--fox-deep)}
.bz-gj header{padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.bz-gj header b{font-family:var(--serif);font-size:10.2pt;font-weight:700;color:var(--ink);line-height:1.45}
.bz-gj-lead{margin:1.4mm 0 0;font-family:var(--serif);font-size:9.4pt;font-weight:600;line-height:1.72;color:var(--ink)}
.bz-gj-lead b{color:var(--cinnabar)}
.bz-gj-why{margin:1.2mm 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.68;color:var(--muted)}
.bz-gj-why i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.bz-xiji{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:3mm 0 2.6mm}
.bz-xiji-pair{display:grid;grid-template-columns:minmax(0,1fr) 12mm minmax(0,1fr);gap:0 4mm;align-items:center;padding:0 1mm 2.6mm;border-bottom:.5pt solid var(--line)}
.bz-xj{display:flex;flex-direction:column;min-width:0;padding:2mm 2.6mm;border-top:1pt solid var(--jade-deep)}
.bz-xj.alt{border-top-color:var(--cinnabar)}
.bz-xj header{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 2mm}
.bz-xj header i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.bz-xj header b{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink)}
.bz-xj-chips{display:flex;flex-wrap:wrap;gap:1.2mm 1.8mm;margin:1.8mm 0 1.2mm}
.bz-xj-chip{display:inline-flex;align-items:baseline;gap:1.2mm;padding:.8mm 1.8mm;border:.5pt solid var(--line2);font-size:7.8pt;line-height:1.5;color:var(--ink2)}
.bz-xj-chip i{font-style:normal;font-family:var(--serif);font-size:8pt;font-weight:700;color:var(--muted)}
.bz-xj-chip.fav{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-xj-chip.fav i{color:var(--jade-deep)}
.bz-xj-chip.bad{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-xj-chip.bad i{color:var(--cinnabar)}
.bz-xj p{margin:0;font-size:7.2pt;line-height:1.65;color:var(--muted)}
.bz-xj p b{color:var(--ink)}
.bz-xiji-mid{display:flex;align-items:center;justify-content:center;font-family:var(--serif);font-size:9pt;color:var(--muted);letter-spacing:.1em;writing-mode:vertical-rl}
.bz-facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 7mm;padding-top:1.2mm;min-width:0}
.bz-fact{display:grid;grid-template-columns:21mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.8mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.68;color:var(--ink2)}
.bz-fact>span{min-width:0;overflow-wrap:anywhere;word-break:break-all}
.bz-fact-b{min-width:0;overflow-wrap:anywhere;word-break:break-all}
.bz-fact-b>p{margin:0;font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink);line-height:1.5;word-break:break-all;overflow-wrap:anywhere;line-break:anywhere}
.bz-fact:last-child{border-bottom:0}
.bz-fact i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.bz-fact b{font-family:var(--serif);font-size:9.4pt;color:var(--ink);line-height:1.5;word-break:break-all;overflow-wrap:anywhere}
.bz-fact em{display:block;font-style:normal;font-size:7pt;line-height:1.65;color:var(--muted);margin-top:.4mm}
.bz-fact.score{grid-column:1/-1;border-bottom:.5pt solid var(--line);margin-bottom:.2mm}
.bz-fact.score b{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--fox-deep);line-height:1.1}
.bz-fact.score em{display:block;margin-left:0;margin-top:.6mm;font-size:7.8pt;color:var(--ink);line-height:1.6}
.bz-dayun{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4mm 5mm;margin:3mm 0 5.6mm}
.bz-dy{position:relative;display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-dy.current{border-top-color:var(--fox-deep)}
.bz-dy-top{display:flex;align-items:baseline;gap:2mm}
.bz-dy-no{font-family:var(--num);font-size:6.2pt;font-weight:600;color:var(--faint)}
.bz-dy-age{font-family:var(--num);font-size:7.6pt;font-weight:600;color:var(--fox-deep);letter-spacing:.02em}
.bz-dy-name{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.25;margin:1mm 0 .4mm}
.bz-dy-year{font-style:normal;font-size:6.6pt;color:var(--muted);letter-spacing:.04em}
.bz-dy-meta{display:flex;flex-wrap:wrap;gap:.8mm 1.4mm;margin-top:1.4mm;padding-top:1.2mm;border-top:.5pt dotted var(--line2)}
.bz-dy-meta span{font-size:6.8pt;line-height:1.55;color:var(--ink2);border:.5pt solid var(--line2);padding:.1mm 1.2mm}
.bz-dy-meta span i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:.8mm}
.bz-dy-meta span b{color:var(--ink)}
.bz-dy-now{position:absolute;right:0;top:2.4mm;font-style:normal;font-family:var(--sans);font-size:5.8pt;font-weight:700;
 letter-spacing:.1em;color:var(--fox-deep)}
.bz-dy.phase .bz-dy-name{font-size:11pt}
.bz-dy.phase .bz-dy-stage{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45;margin:1.2mm 0 .8mm}
.bz-fasi{display:grid;grid-template-columns:repeat(auto-fit,minmax(38mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.bz-fs{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-fs header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.bz-fs header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--fox-deep)}
.bz-fs-main{font-size:8pt;line-height:1.68;color:var(--ink2);padding:1.5mm 0 1.1mm;min-height:15mm}
.bz-fs-res{margin:0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.68;color:var(--ink)}
.bz-fs-res b{color:var(--jade-deep)}
.bz-fives{display:grid;grid-template-columns:repeat(auto-fit,minmax(31mm,1fr));gap:4.4mm 4mm;margin:3mm 0 5.6mm}
.bz-five{display:flex;flex-direction:column;align-items:flex-start;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-five.use{border-top-color:var(--fox-deep)}
.bz-five.fav{border-top-color:var(--jade-deep)}
.bz-five.bad{border-top-color:var(--cinnabar)}
.bz-five.chou{border-top-color:var(--line2)}
.bz-five header{display:flex;align-items:baseline;gap:2mm;width:100%}
.bz-five header b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
.bz-five.use header b{color:var(--fox-deep)}
.bz-five.fav header b{color:var(--jade-deep)}
.bz-five.bad header b{color:var(--cinnabar)}
.bz-five-wx{font-family:var(--serif);font-size:22pt;font-weight:700;color:var(--ink);line-height:1.15;margin:1.2mm 0 .8mm}
.bz-five-gz{font-size:7pt;line-height:1.55;color:var(--muted);padding-bottom:1.1mm;border-bottom:.5pt dotted var(--line2);width:100%}
.bz-five p{margin:.9mm 0 0;font-size:7.4pt;line-height:1.68;color:var(--muted)}
.bz-five p b{color:var(--ink)}
.bz-combos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4mm 6mm;margin:3mm 0 5.6mm}
.bz-cb{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.bz-cb.ji{border-top-color:var(--jade-deep)}
.bz-cb.mid{border-top-color:var(--fox-deep)}
.bz-cb.off{border-top-color:var(--line2)}
.bz-cb header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.bz-cb header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.bz-cb-stamp{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--faint);white-space:nowrap}
.bz-cb.ji .bz-cb-stamp{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-cb.mid .bz-cb-stamp{border-color:var(--fox-deep);color:var(--fox-deep)}
.bz-cb p{margin:1.1mm 0 0;font-size:7.6pt;line-height:1.7;color:var(--ink2)}
.bz-cb p b{color:var(--ink)}
.bz-gates{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.bz-gate{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-gate header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.bz-gate header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.bz-gate-stamp{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.08em;
 padding:.15mm 1.3mm;border:.5pt solid var(--fox-deep);color:var(--fox-deep);white-space:nowrap}
.bz-gate p{margin:1.4mm 0 0;font-size:8pt;line-height:1.72;color:var(--ink2)}
.bz-gate p b{color:var(--ink)}
.bz-years{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.bz-year{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-year.current{border-top-color:var(--fox-deep)}
.bz-year header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.bz-year header b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.1}
.bz-year.current header b{color:var(--fox-deep)}
.bz-year header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:9pt;color:var(--muted)}
.bz-year-tags{display:flex;flex-wrap:wrap;gap:1mm;padding:1.3mm 0 1mm}
.bz-year-tags span{font-size:6.4pt;font-weight:700;line-height:1.5;padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.bz-year-tags span.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-year-tags span.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-year-rel{font-family:var(--serif);font-size:9.2pt;font-weight:600;color:var(--ink);line-height:1.6;padding-bottom:1.1mm;border-bottom:.5pt dotted var(--line2)}
.bz-year p{margin:1.1mm 0 0;font-size:7.6pt;line-height:1.7;color:var(--muted)}
.bz-year p b{color:var(--ink)}
.bz-retro{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.bz-rt{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-rt header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.bz-rt header b{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.15}
.bz-rt header em{margin-left:auto;font-style:normal;font-size:6.4pt;color:var(--muted)}
.bz-rt-score{display:flex;align-items:baseline;gap:2mm;padding:1.2mm 0}
.bz-rt-score b{font-family:var(--serif);font-size:20pt;font-weight:700;color:var(--ink);line-height:1}
.bz-rt-score em{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.bz-rt-dir{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.bz-rt-dir.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-rt-dir.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-rt p{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.66;color:var(--muted)}
.at-cert.single{grid-template-columns:1fr}
/* —— 1.2 盘面全量表：四柱全盘 / 元局与判断层 / 大运九步 —— */
.bz-qp{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 5mm;margin:3mm 0 5.6mm;
 padding:3mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-qp-col{display:flex;flex-direction:column;min-width:0;padding:0 0 1mm;border-right:.5pt solid var(--line)}
.bz-qp-col:last-child{border-right:0}
.bz-qp-col header{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 1.6mm;padding-bottom:1.4mm;
 border-bottom:.5pt solid var(--line)}
.bz-qp-no{font-family:var(--num);font-size:6.2pt;font-weight:600;color:var(--fox-deep)}
.bz-qp-col header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);line-height:1.3}
.bz-qp-ss{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.1em;
 color:var(--muted);white-space:nowrap}
.bz-qp-hero{display:flex;align-items:baseline;justify-content:center;gap:1.8mm;padding:2.6mm 0 1.6mm}
.bz-gz-c{font-family:var(--serif);font-size:22pt;font-weight:700;line-height:1;color:var(--wxc,var(--ink))}
.bz-qp-hero em{font-style:normal;align-self:flex-end;padding-bottom:.8mm;font-size:6.2pt;
 letter-spacing:.16em;color:var(--faint)}
.bz-qp-rows{display:flex;flex-direction:column;margin-top:1.6mm;border-top:.5pt dotted var(--line2)}
.bz-qp-r{display:flex;flex-direction:column;padding:1.3mm 0;border-bottom:.5pt dotted var(--line2);
 font-size:7.6pt;line-height:1.66;color:var(--ink2);min-width:0;overflow-wrap:anywhere}
.bz-qp-r:last-child{border-bottom:0}
.bz-qp-r i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);line-height:1.7}
.bz-cang-c{font-family:var(--serif);font-size:8.8pt;font-weight:700;color:var(--wxc,var(--ink))}
.bz-yj{column-count:2;column-gap:8mm;margin:3mm 0 5.6mm;
 padding:3mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-yj-g{display:flex;flex-direction:column;min-width:0;break-inside:avoid;page-break-inside:avoid;
 padding-bottom:1.4mm;margin-bottom:1.6mm;border-bottom:.5pt solid var(--line)}
.bz-yj-g:last-child{margin-bottom:0;border-bottom:0}
.bz-yj-g h4{display:flex;align-items:center;gap:1.6mm;margin:0 0 1mm;font-family:var(--serif);
 font-size:8.4pt;font-weight:700;letter-spacing:.16em;color:var(--fox-deep)}
.bz-yj-g h4::before{content:"";width:2.6mm;height:.7mm;background:var(--fox);flex:0 0 auto}
.bz-yj-r{display:grid;grid-template-columns:22mm minmax(0,1fr);gap:2.4mm;align-items:baseline;
 padding:1.2mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.7;color:var(--ink2)}
.bz-yj-r:last-child{border-bottom:0}
.bz-yj-r>i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;color:var(--faint);line-height:1.9}
.bz-yj-r>span{min-width:0;overflow-wrap:anywhere}
.bz-yj-r b{font-weight:700;color:var(--ink)}
.bz-yj-chip{display:inline-flex;align-items:baseline;gap:1mm;margin-right:1.4mm;padding:.2mm 1.6mm;
 border:.5pt solid var(--line2);font-size:7.4pt;line-height:1.55;color:var(--ink2)}
.bz-yj-chip i{font-style:normal;font-family:var(--serif);font-size:7.6pt;font-weight:700;color:var(--muted)}
.bz-yj-chip.fav{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-yj-chip.fav i{color:var(--jade-deep)}
.bz-yj-chip.bad{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-yj-chip.bad i{color:var(--cinnabar)}
.bz-yj-note{display:block;font-style:normal;font-size:7pt;line-height:1.62;color:var(--muted)}
.bz-dy9{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-dy9-h,.bz-dy9-r{display:grid;grid-template-columns:8mm 15mm minmax(0,1fr) 11mm;gap:0 3mm;
 align-items:baseline;padding-left:1mm;padding-right:1mm}
.bz-dy9-h{padding-top:2.2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.bz-dy9-h>span{font-size:5.9pt;font-weight:700;letter-spacing:.14em;color:var(--faint)}
.bz-dy9-meta{display:grid;grid-template-columns:11mm 14mm minmax(0,1fr) 13mm;gap:0 3mm}
.bz-dy9-meta i{font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.14em;color:var(--faint)}
.bz-dy9-r{padding-top:2.4mm;padding-bottom:2.4mm;border-bottom:.5pt solid var(--line);
 font-size:8.2pt;line-height:1.7;color:var(--ink2)}
.bz-dy9-r:last-child{border-bottom:0}
.bz-dy9-r.current{background:var(--fox-soft);box-shadow:inset 2.4pt 0 0 var(--fox-deep)}
.bz-dy9-no{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--faint)}
.bz-dy9-r.current .bz-dy9-no{color:var(--fox-deep)}
.bz-dy9-now{font-family:var(--sans);font-size:6pt;color:var(--fox-deep);margin-left:.4mm}
.bz-dy9-gz{display:inline-flex;gap:.8mm}
.bz-dy9-gz b{font-family:var(--serif);font-size:11.6pt;font-weight:700;line-height:1.35;color:var(--wxc,var(--ink))}
.bz-dy9-meta span{min-width:0;overflow-wrap:anywhere}
.bz-dy9-j{justify-self:start;font-style:normal;font-size:7pt;font-weight:700;letter-spacing:.06em;
 padding:.2mm 1.6mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.bz-dy9-j.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-dy9-j.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-dy9-j.zhong{border-color:var(--fox);color:var(--fox-deep)}
@media screen and (max-width:760px){
 .qm-palaces{grid-template-columns:1fr}
 .qm-pal{border-right:0}
 .qm-pal:nth-last-child(-n+3){border-bottom:.5pt solid var(--line)}
 .qm-pal:last-child{border-bottom:0}
 .qm-ju-grid{grid-template-columns:1fr}
 .qm-routes,.qm-judge,.qm-dirs,.qm-hours,.bz-geju,.bz-fasi,.bz-retro{grid-template-columns:1fr}
 .qm-cross{grid-template-columns:1fr}
 .qm-vs-h{display:none}
 .qm-vs-row{grid-template-columns:1fr;gap:1.2mm}
 .qm-vs-b{padding-left:0;border-left:0;border-top:.5pt dotted var(--line2);padding-top:1mm}
 .bz-rel,.bz-ws{grid-template-columns:1fr}
 .bz-xiji-pair{grid-template-columns:1fr;gap:1.6mm}
 .bz-xiji-mid{writing-mode:horizontal-tb;padding:.6mm 0}
 .bz-facts{grid-template-columns:1fr}
 .bz-dayun{grid-template-columns:repeat(2,minmax(0,1fr))}
 .bz-qp{grid-template-columns:repeat(2,minmax(0,1fr))}
 .bz-qp-col:nth-child(2n){border-right:0}
 .bz-yj{column-count:1}
 .bz-dy9-h{display:none}
 .bz-dy9-r{grid-template-columns:7mm 13mm minmax(0,1fr) 10mm;gap:0 2mm}
 .bz-dy9-meta{display:flex;flex-wrap:wrap;gap:.4mm 3mm}
 .bz-combos{grid-template-columns:1fr}
 .bz-gates,.bz-years{grid-template-columns:1fr}
}
"""


METHOD2_CSS_B = r"""
/* ===== 信息图层 E：七政四余 / 金口诀 专属信息图 ===== */
/* —— 08 七政四余 —— */
.qz-planets{display:grid;grid-template-columns:repeat(auto-fit,minmax(34mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.qz-planet{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qz-planet header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.qz-planet header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink);line-height:1.3}
.qz-lv{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qz-lv.miao{border-color:var(--fox-deep);color:var(--fox-deep)}
.qz-lv.wang{border-color:var(--jade-deep);color:var(--jade-deep)}
.qz-lv.xian{border-color:var(--cinnabar);color:var(--cinnabar)}
.qz-pos{display:flex;align-items:baseline;gap:2mm;padding:1.5mm 0 1.2mm}
.qz-pos b{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink);line-height:1.35}
.qz-pos em{font-style:normal;font-family:var(--serif);font-size:8.4pt;color:var(--muted)}
.qz-meta{display:grid;grid-template-columns:1fr;gap:0;padding-bottom:1mm}
.qz-meta span{display:flex;align-items:baseline;justify-content:space-between;gap:2mm;padding:1mm 0;
 border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.55;color:var(--ink2)}
.qz-meta i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.qz-meta b{font-family:var(--num);font-size:7.2pt;font-weight:600;color:var(--ink)}
.qz-note{margin:auto 0 0;padding-top:1.2mm;border-top:.5pt solid var(--line);font-size:7.4pt;line-height:1.65;color:var(--ink2)}
.qz-note i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.qz-note em{font-style:normal;font-family:var(--serif);font-size:8.4pt;font-weight:600;color:var(--muted);margin-right:1.6mm}
.qz-remainders{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.qz-rem{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.qz-rem header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.qz-rem header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.qz-rem header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted)}
.qz-rem header em.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.qz-rem header em.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.qz-rem-pos{display:flex;align-items:baseline;gap:1.8mm;padding:1.4mm 0 1mm}
.qz-rem-pos b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.qz-rem-pos em{font-style:normal;font-size:7.6pt;color:var(--muted)}
.qz-rem p{margin:0;font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.qz-rem .qz-rem-sub{margin-top:1mm;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.62;color:var(--muted)}
.qz-aspects{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qz-asp{display:grid;grid-template-columns:36mm 32mm minmax(0,1fr);gap:0 4.4mm;align-items:start;padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.qz-asp:last-child{border-bottom:0}
.qz-asp-h{display:flex;flex-direction:column;gap:.6mm}
.qz-asp-h b{font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink);line-height:1.45}
.qz-asp-h em{font-style:normal;font-family:var(--serif);font-size:9pt;font-weight:600;color:var(--muted);letter-spacing:.04em}
.qz-asp-x{display:flex;flex-direction:column;gap:.4mm}
.qz-asp-x b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.15}
.qz-asp-x span{font-size:6.8pt;line-height:1.55;color:var(--muted)}
.qz-asp-b{display:flex;flex-wrap:wrap;align-items:baseline;gap:.8mm 2.4mm}
.qz-asp-j{flex:0 0 auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qz-asp-j.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.qz-asp-j.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.qz-asp-pal{font-size:7.2pt;line-height:1.6;color:var(--muted)}
.qz-asp-pal i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.qz-asp-read{flex:1 1 100%;margin:.4mm 0 0;font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.qz-asp-read b{color:var(--ink)}
.qz-palaces{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:3mm 0 5.6mm;
 border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qz-pal{position:relative;display:flex;flex-direction:column;min-width:0;padding:2.8mm 3mm 2.4mm;
 border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#fff}
.qz-pal:nth-child(4n){border-right:0}
.qz-pal:nth-last-child(-n+4){border-bottom:0}
.qz-pal-h{position:relative;z-index:1;display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.3mm;border-bottom:.5pt solid var(--line)}
.qz-pal-i{font-family:var(--num);font-size:6pt;font-weight:600;color:var(--faint);letter-spacing:.04em}
.qz-pal-h b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.qz-pal-zone{margin-left:auto;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;
 padding:.05mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qz-pal.strong .qz-pal-zone{border-color:var(--jade-deep);color:var(--jade-deep)}
.qz-pal.weak .qz-pal-zone{border-color:var(--cinnabar);color:var(--cinnabar)}
.qz-pal-branch{position:absolute;right:.6mm;top:4.6mm;font-family:var(--serif);font-size:24pt;font-weight:700;
 line-height:1;color:rgba(28,25,22,.07);pointer-events:none}
.qz-pal-stars{position:relative;z-index:1;padding:1.6mm 0 1.4mm;font-family:var(--serif);font-size:9.4pt;font-weight:600;line-height:1.5;color:var(--ink);min-height:11mm}
.qz-pal-stars i{display:block;font-style:normal;font-family:var(--sans);font-size:5.6pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-bottom:.4mm}
.qz-pal-stars b{color:var(--jade-deep)}
.qz-pal-stars.void{color:var(--faint);font-weight:600}
.qz-pal-note{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.62;color:var(--muted)}
.qz-geju{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qz-gj{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qz-gj.mid{border-top-color:var(--fox-deep)}
.qz-gj header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.qz-gj header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.qz-gj-stamp{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.08em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qz-gj.ji .qz-gj-stamp{border-color:var(--jade-deep);color:var(--jade-deep)}
.qz-gj.mid .qz-gj-stamp{border-color:var(--fox-deep);color:var(--fox-deep)}
.qz-gj-row{padding:1.5mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.qz-gj-row:last-child{border-bottom:0}
.qz-gj-row i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.2mm}
.qz-gj-row b{color:var(--ink)}
.qz-strength{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qz-st{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qz-st.weak{border-top-color:var(--cinnabar)}
.qz-st.strong{border-top-color:var(--jade-deep)}
.qz-st header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.qz-st header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.qz-st-stamp{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.08em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.qz-st.weak .qz-st-stamp{border-color:var(--cinnabar);color:var(--cinnabar)}
.qz-st.strong .qz-st-stamp{border-color:var(--jade-deep);color:var(--jade-deep)}
.qz-st-row{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.25mm 0;
 border-bottom:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.66;color:var(--ink2)}
.qz-st-row i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.04em;color:var(--faint)}
.qz-st-row span{overflow-wrap:anywhere}
.qz-st-sum{display:flex;align-items:baseline;gap:2mm;padding-top:1.5mm;font-size:7.8pt;line-height:1.68;color:var(--ink)}
.qz-st-sum i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--fox-deep);white-space:nowrap}
.qz-st-sum b{color:var(--ink)}
.qz-four{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qz-fc{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qz-fc header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.qz-fc header b{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink)}
.qz-fc header span{margin-left:auto;font-size:6.6pt;color:var(--muted);letter-spacing:.04em}
.qz-fc-judge{margin:1.4mm 0 0;font-family:var(--serif);font-size:9.2pt;font-weight:600;line-height:1.72;color:var(--ink)}
.qz-fc-judge i,.qz-fc-you i{display:block;font-style:normal;font-family:var(--sans);font-size:5.8pt;font-weight:700;
 letter-spacing:.1em;color:var(--faint);margin-bottom:.5mm}
.qz-fc-judge b{color:var(--ink)}
.qz-fc-you{margin:1.4mm 0 0;padding-top:1.2mm;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.7;color:var(--muted)}
.qz-limits{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.qz-lm{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.qz-lm.current{border-top-color:var(--fox-deep)}
.qz-lm-top{display:flex;align-items:baseline;gap:2mm}
.qz-lm-top span{font-family:var(--serif);font-size:8.8pt;font-weight:700;color:var(--muted);letter-spacing:.06em}
.qz-lm.current .qz-lm-top span{color:var(--fox-deep)}
.qz-lm-top b{margin-left:auto;font-family:var(--num);font-size:11pt;font-weight:700;color:var(--ink);letter-spacing:.02em}
.qz-lm-pal{font-family:var(--serif);font-size:11pt;font-weight:600;color:var(--ink);line-height:1.5;margin:1mm 0 .6mm}
.qz-lm-stars{font-size:7.2pt;line-height:1.6;color:var(--muted);padding-bottom:1mm;border-bottom:.5pt dotted var(--line2)}
.qz-lm-stars i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.qz-lm p{margin:1mm 0 0;font-size:7.6pt;line-height:1.7;color:var(--ink2)}
.qz-lm p b{color:var(--ink)}
/* —— 09 金口诀 —— */
.jk-four{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.jk-row{display:grid;grid-template-columns:22mm 26mm 38mm minmax(0,1fr);gap:0 4mm;align-items:center;padding:2.8mm 0;border-bottom:.5pt solid var(--line)}
.jk-row:last-child{border-bottom:0}
.jk-row-name{display:flex;flex-direction:column;gap:.2mm}
.jk-row-no{font-family:var(--num);font-size:6pt;font-weight:600;color:var(--faint)}
.jk-row-name b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);line-height:1.4}
.jk-row.yong .jk-row-name b{color:var(--fox-deep)}
.jk-row-char{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--ink);line-height:1.2;letter-spacing:.02em}
.jk-row-char b{font-size:19pt;font-weight:700}
.jk-row-tags{display:flex;flex-wrap:wrap;gap:1mm}
.jk-row-tags span{font-style:normal;font-size:6.2pt;font-weight:700;line-height:1.5;padding:.1mm 1.3mm;
 border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.jk-row-tags span.role{border-color:var(--fox-deep);color:var(--fox-deep)}
.jk-row-why{font-size:7.6pt;line-height:1.68;color:var(--muted)}
.jk-row-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.jk-dongs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.jk-dong{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.jk-dong.hit{border-top-color:var(--fox-deep)}
.jk-dong header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.jk-dong header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
.jk-dong-trigger{font-style:normal;font-size:6.8pt;font-weight:700;letter-spacing:.06em;color:var(--muted);
 padding:.1mm 1.3mm;border:.5pt solid var(--line2);white-space:nowrap}
.jk-dong-stamp{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--faint);white-space:nowrap}
.jk-dong.hit .jk-dong-stamp{border-color:var(--fox-deep);color:var(--fox-deep)}
.jk-dong p{margin:0}
.jk-dong-main{font-size:8.2pt;line-height:1.72;color:var(--ink);padding:1.4mm 0 1mm}
.jk-dong-main i,.jk-dong-dir i,.jk-dong-evi i,.jk-dong-neg i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.jk-dong-dir{padding:1mm 0;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.jk-dong-evi{font-size:7.4pt;line-height:1.66;color:var(--muted)}
.jk-dong-evi b{color:var(--ink)}
.jk-dong-neg{margin-top:1mm!important;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.64;color:var(--faint)}
.jk-ke{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.jk-kec{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.jk-kec.ke{border-top-color:var(--cinnabar)}
.jk-kec.he{border-top-color:var(--jade-deep)}
.jk-kec.off{border-top-color:var(--line2)}
.jk-kec header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.jk-kec header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.jk-kec.ke header b{color:var(--cinnabar)}
.jk-kec.he header b{color:var(--jade-deep)}
.jk-kec-stamp{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;
 padding:.1mm 1.3mm;border:.5pt solid var(--line2);color:var(--faint);white-space:nowrap}
.jk-kec.hit .jk-kec-stamp{border-color:var(--fox-deep);color:var(--fox-deep)}
.jk-kec p{margin:1.1mm 0 0;font-size:8pt;line-height:1.7;color:var(--ink2)}
.jk-kec p b{color:var(--ink)}
.jk-kec em{display:block;margin-top:.9mm;padding-top:.8mm;border-top:.5pt dotted var(--line2);font-style:normal;font-size:7.2pt;line-height:1.62;color:var(--muted)}
.jk-yong{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.jk-yc{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.jk-yc.yong{border-top-color:var(--fox-deep)}
.jk-yc header{display:flex;align-items:baseline;gap:2mm}
.jk-yc header b{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink);line-height:1.4}
.jk-yc-tag{margin-left:auto;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;
 padding:.05mm 1mm;border:.5pt solid var(--fox-deep);color:var(--fox-deep);white-space:nowrap}
.jk-yc-val{font-family:var(--serif);font-size:18pt;font-weight:700;color:var(--ink);line-height:1.2;margin:1.2mm 0 .8mm}
.jk-yc.yong .jk-yc-val{color:var(--fox-deep)}
.jk-yc em{font-style:normal;font-size:7pt;line-height:1.6;color:var(--muted);padding-top:1mm;border-top:.5pt dotted var(--line2)}
.jk-wx{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4.4mm 4mm;margin:3mm 0 5.6mm}
.jk-wxc{display:flex;flex-direction:column;align-items:center;min-width:0;padding:2.6mm 1mm 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff;text-align:center}
.jk-wxc.absent{border-top-color:var(--line);opacity:.62}
.jk-wxc header{display:flex;align-items:baseline;justify-content:center;gap:1.8mm}
.jk-wxc header b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.2}
.jk-wxc-st{font-style:normal;font-size:9pt;font-weight:700;color:var(--muted);font-family:var(--serif)}
.jk-wxc-state{font-family:var(--serif);font-size:8pt;font-weight:600;color:var(--muted);margin:.8mm 0}
.jk-wxc.wang .jk-wxc-state{color:var(--jade-deep)}
.jk-wxc.xiang .jk-wxc-state{color:var(--fox-deep)}
.jk-wxc.si .jk-wxc-state{color:var(--cinnabar)}
.jk-wxc p{margin:0;font-size:7pt;line-height:1.65;color:var(--muted)}
.jk-wxc p b{color:var(--ink)}
.jk-legend{display:grid;grid-template-columns:repeat(auto-fit,minmax(56mm,1fr));gap:1.4mm 6mm;margin:2mm 0 4.4mm;padding:1.8mm 0;border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line)}
.jk-lg{display:flex;align-items:baseline;gap:1.8mm;font-size:7.6pt;line-height:1.65;color:var(--ink2)}
.jk-lg b{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--fox-deep)}
.jk-lg em{font-style:normal;font-size:6.8pt;color:var(--faint)}
.jk-hede{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.jk-hd{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.jk-hd>i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.jk-hd b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.55;margin:1mm 0 .6mm}
.jk-hd span{font-size:7.4pt;line-height:1.68;color:var(--muted)}
.jk-cands{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.jk-cand{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.jk-cand header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.jk-cand header b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.jk-cand-main{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--fox-deep);line-height:1.25;margin:1.4mm 0 .4mm}
.jk-cand-date{font-style:normal;font-size:7pt;color:var(--muted);letter-spacing:.02em;padding-bottom:1mm;border-bottom:.5pt dotted var(--line2)}
.jk-cand-how{margin:1mm 0 0;font-size:7pt;line-height:1.62;color:var(--muted)}
.jk-cand-conf{margin-top:auto;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.6;color:var(--ink2)}
.jk-cand-conf i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.jk-tl{position:relative;display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:1mm 0}
.jk-tl-item{position:relative;display:grid;grid-template-columns:36mm minmax(0,1fr);gap:0 5mm;padding:2.4mm 0 2.4mm 5mm;border-bottom:.5pt solid var(--line)}
.jk-tl-item:last-child{border-bottom:0}
.jk-tl-item::before{content:"";position:absolute;left:0;top:3.6mm;width:2mm;height:2mm;border:.6pt solid var(--line2);background:#fff}
.jk-tl-item.key::before{border-color:var(--fox-deep);background:var(--fox-deep)}
.jk-tl-when{display:flex;flex-direction:column;gap:.3mm}
.jk-tl-when b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.jk-tl-when em{font-style:normal;font-size:6.4pt;color:var(--muted)}
.jk-tl-what b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.jk-tl-item.key .jk-tl-what b{color:var(--fox-deep)}
.jk-tl-what p{margin:.6mm 0 0;font-size:7.6pt;line-height:1.7;color:var(--ink2)}
.jk-tl-what p b{color:var(--ink)}
@media screen and (max-width:760px){
 .qz-planets{grid-template-columns:repeat(2,minmax(0,1fr))}
 .qz-remainders{grid-template-columns:repeat(2,minmax(0,1fr))}
 .qz-asp{grid-template-columns:1fr;gap:1mm}
 .qz-asp-x{flex-direction:row;align-items:baseline;gap:2mm}
 .qz-palaces{grid-template-columns:repeat(2,minmax(0,1fr))}
 .qz-pal:nth-child(4n){border-right:.5pt solid var(--line)}
 .qz-pal:nth-child(2n){border-right:0}
 .qz-pal:nth-last-child(-n+4){border-bottom:.5pt solid var(--line)}
 .qz-pal:nth-last-child(-n+2){border-bottom:0}
 .qz-geju,.qz-strength,.qz-four{grid-template-columns:1fr}
 .qz-limits{grid-template-columns:1fr}
 .jk-row{grid-template-columns:18mm minmax(0,1fr);row-gap:1mm}
 .jk-row-char{grid-column:2}
 .jk-row-tags{grid-column:1/-1}
 .jk-row-why{grid-column:1/-1;border-top:.5pt dotted var(--line2);padding-top:1mm}
 .jk-dongs,.jk-ke,.jk-hede{grid-template-columns:1fr}
 .jk-yong{grid-template-columns:repeat(2,minmax(0,1fr))}
 .jk-wx{grid-template-columns:repeat(3,minmax(0,1fr))}
 .jk-cands{grid-template-columns:repeat(2,minmax(0,1fr))}
 .jk-tl-item{grid-template-columns:1fr;gap:1mm}
}
"""


# ===== PART FIVE: 奇门 / 八字 / 七政四余 / 金口诀 =====

METHOD2_CSS = METHOD2_CSS_A + "\n" + METHOD2_CSS_B


def _render_says(el, items, take_from_title=False):
    """分歧 / 多法并列 → 方案比选卡（at-options 骨架）。"""
    if el is None or not items:
        return
    cards = []
    for title, fields in items:
        rows = []
        foot = None
        foot_lab = ""
        for k, v in fields:
            kp = strip_tags(k)
            if re.search(r"本课两说|本课各说|本课各判|两说各判", kp):
                foot = v
                foot_lab = kp
            else:
                rows.append((k, v))
        adopted = None
        if take_from_title:
            tp = strip_tags(title)
            adopted = ("采用" in tp or "本报告" in tp) and "不取" not in tp
        cls = "ato" + (" take" if adopted else (" off" if adopted is False else ""))
        stamp = ""
        if take_from_title:
            stamp = "取" if adopted else "不取"
        rh = "".join(f'<div class="ato-f"><i>{esc(strip_tags(k))}</i><span>{v}</span></div>'
                     for k, v in rows)
        ft = f'<div class="ato-v"><i>{esc(foot_lab)}</i>{foot}</div>' if foot else ""
        st = f'<em class="ato-stamp">{esc(stamp)}</em>' if stamp else ""
        cards.append(f'<article class="{cls}"><header class="ato-h"><b>{title}</b>{st}</header>'
                     f'{rh}{ft}</article>')
    wrap = "at-options cols2" if len(cards) >= 4 else "at-options"
    replace(el, f'<div class="{wrap}">{"".join(cards)}</div>')


def _render_zw_cross(el, rows):
    """四维交叉验证 → 直接复用 07 样板的 zw-cross 组件骨架。"""
    if el is None or not rows:
        return
    cards = []
    for i, (title, badge_html, badge_txt, fields) in enumerate(rows, 1):
        bt = strip_tags(badge_txt).strip()
        m = re.match(r"^([^，,]+?)[，,]\s*(.*)$", bt)
        if m:
            verdict, note = m.group(1).strip(), m.group(2).strip()
        else:
            verdict, note = bt, ""
        tone = "consensus" if re.search(r"一致|确定|成立", verdict) and "不" not in verdict[:2] else "warn"
        lanes = []
        for k, v in fields:
            kp = re.sub(r"[（(].*?[）)]", "", strip_tags(k)).strip()
            lanes.append(f'<div><i>{esc(kp)}</i><span>{v}</span></div>')
        cards.append(
            f'<div class="zwc {tone}"><div class="zwc-head"><span class="zwc-no">{i:02d}</span>'
            f'<b>{esc(title)}</b><span class="zwc-verdict">{esc(verdict)}</span>'
            f'{f"<span class=zwc-note>{esc(note)}</span>" if note else ""}</div>'
            f'<div class="zwc-lanes">{"".join(lanes)}</div></div>')
    replace(el, f'<div class="zw-cross">{"".join(cards)}</div>')


def _jr_nodes(el):
    """解析旧 tb-jr 节点，保留原始 HTML 以便判断当前项加粗。"""
    out = []
    if el is None:
        return out
    for node in el.select(".tb-jr-node"):
        card = node.select_one(".tb-jr-card")
        if not card:
            continue
        bt = card.find("b")
        title_html = inner(bt) if bt else ""
        age_el = card.find(class_="tb-jr-age")
        year_el = card.find(class_="tb-jr-year")
        age_html = inner(age_el) if age_el else ""
        year_html = inner(year_el) if year_el else ""
        metas = []
        for sp in card.select(".tb-jr-meta span"):
            i = sp.find("i")
            metas.append((txt(i), field_val(sp)))
        tone = next((t for t in ("ji", "xiong", "zhong") if t in (node.get("class") or [])), "zhong")
        out.append({"title_html": title_html, "title": strip_tags(title_html).strip(),
                    "age_html": age_html, "age": strip_tags(age_html).strip(),
                    "year_html": year_html, "year": strip_tags(year_html).strip(),
                    "metas": metas, "tone": tone,
                    "current": ("<b" in title_html) or ("<b" in age_html)})
    return out


# ---------------- 05 奇门 ----------------

_QM_PAL_ORDER = ["巽", "离", "坤", "震", "中", "兑", "艮", "坎", "乾"]


def _qm_palace_cells(el):
    cells = []
    for row in el.select(".pd-row"):
        head = row.select_one(".pd-head")
        if not head:
            continue
        gong = txt(head.find("b"))
        wx = txt(head.find("span"))
        fields = {}
        for line in row.select(".pd-line"):
            cur = None
            buf = []
            for ch in line.children:
                if getattr(ch, "name", None) and "pd-k" in (ch.get("class") or []):
                    if cur:
                        fields[cur] = strip_tags("".join(buf)).strip()
                    cur = ch.get_text(strip=True)
                    buf = []
                else:
                    buf.append(str(ch))
            if cur:
                fields[cur] = strip_tags("".join(buf)).strip()
        cells.append((gong, wx, fields))
    def key(item):
        g = item[0]
        for i, k in enumerate(_QM_PAL_ORDER):
            if g.startswith(k):
                return i
        return 99
    cells.sort(key=key)
    return cells


def _qimen(soup):
    _run_terms(soup)
    # 1.2 九宫全量表 → 九宫详图（3×3 宫格）
    el = _sec(soup, "1.2", "palace-detail")
    if el is not None:
        cells = _qm_palace_cells(el)
        if cells:
            out = []
            for gong, wx, f in cells:
                def gv(k, default="—"):
                    v = f.get(k, default)
                    v = re.sub(r"^\s*", "", v) or default
                    return v
                men, xing, shen = gv("门"), gv("星"), gv("神")
                tian, di, an = gv("天盘"), gv("地盘"), gv("暗干")
                ke = strip_tags(gv("克应", "")).strip()
                hai_raw = strip_tags(gv("四害", "")).strip()
                hai = []
                if hai_raw and hai_raw not in ("—", "-", "无"):
                    hai = [x.strip() for x in re.split(r"[＋+、,，]", hai_raw) if x.strip()]
                hai_html = ""
                if hai:
                    chips = "".join(f'<i class="qm-hai-chip">{esc(x)}</i>' for x in hai)
                    hai_html = f'<div class="qm-pal-hai"><i>四害</i>{chips}</div>'
                ke_html = f'<p class="qm-pal-ke"><i>克应</i>{esc(ke)}</p>' if ke else ""
                out.append(
                    f'<article class="qm-pal"><div class="qm-pal-h"><b>{esc(gong)}</b>'
                    f'<span>{esc(wx)}</span></div>'
                    f'<div class="qm-pal-grid">'
                    f'<div><i>门</i><b>{esc(men)}</b></div>'
                    f'<div><i>星</i><b>{esc(xing)}</b></div>'
                    f'<div><i>神</i><b>{esc(shen)}</b></div>'
                    f'<div><i>天盘</i><b>{esc(tian)}</b></div>'
                    f'<div><i>地盘</i><b>{esc(di)}</b></div>'
                    f'<div><i>暗干</i><b>{esc(an)}</b></div></div>'
                    f'{ke_html}{hai_html}</article>')
            replace(el, f'<div class="qm-palaces">{"".join(out)}</div>')
    # 1.3 局体 → 局体牌
    el = _sec(soup, "1.3", "tb-kv")
    items = _kv_items(el)
    if items:
        lead_lab = lead_main = lead_sub = ""
        ganzhi_html = ""
        tiles = []
        for lab, val, _n in items:
            lp = strip_tags(lab).strip()
            if "排局" in lp:
                lead_lab = lp
                vp = strip_tags(val).strip()
                parts = [x.strip() for x in re.split(r"[·•]", vp, maxsplit=1)]
                lead_main = parts[0] if parts else vp
                lead_sub = parts[1] if len(parts) > 1 else ""
            elif lp == "干支" or lp.startswith("干支"):
                ganzhi_html = val
            else:
                key = " key" if re.search(r"值符|值使", lp) else ""
                tiles.append(f'<div class="qm-jf{key}"><i>{esc(lp)}</i><span>{val}</span></div>')
        lead_html = ""
        if lead_main:
            lead_html = (f'<div class="qm-ju-lead"><i>{esc(lead_lab)}</i>'
                         f'<b>{esc(lead_main)}'
                         f'{f"<em>· {esc(lead_sub)}</em>" if lead_sub else ""}</b>'
                         f'{f"<span>{ganzhi_html}</span>" if ganzhi_html else ""}</div>')
        html = (f'<div class="qm-ju">{lead_html}'
                f'<div class="qm-ju-grid">{"".join(tiles)}</div></div>')
        replace(el, html)
    # 1.3 四路用神
    el = _sec(soup, "1.3", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            qu = _fget(fields, "取法")
            luo = strip_tags(_fget(fields, "落宫")).strip()
            st = _fget(fields, "状态")
            cards.append(
                f'<article class="qm-route"><header><b>{title}</b></header>'
                f'<div class="qm-route-core"><b>{esc(luo)}</b><em>落宫</em></div>'
                f'<div class="qm-route-f"><i>取法</i><span>{qu}</span></div>'
                f'<p class="qm-route-st">{st}</p></article>')
        replace(el, f'<div class="qm-routes">{"".join(cards)}</div>')
    # 2.1 四类逐项判定 → 格局判定卡
    el = _sec(soup, "2.1", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            btxt = txt(badge) if badge else ""
            flag = ("成立" in btxt and "不成立" not in btxt)
            rows = []
            for sp in vd.select(".tb-rc-body span"):
                i = sp.find("i")
                k = strip_tags(txt(i))
                k = re.sub(r"[（(].*?[）)]", "", k).strip()
                if "依据" in k:
                    k = "依据"
                elif "落" in k:
                    k = "落宫"
                rows.append(f'<div class="qm-jcard-row"><i>{esc(k)}</i>{field_val(sp)}</div>')
            if not title and not rows:
                continue
            cards.append(
                f'<article class="qm-jcard{" flag" if flag else ""}"><header>'
                f'<b>{esc(title)}</b><em class="qm-jcard-stamp">{esc(btxt)}</em></header>'
                f'{"".join(rows)}</article>')
        if cards:
            replace(el, f'<div class="qm-judge">{"".join(cards)}</div>')
    # 2.5 定局法三说并列
    el = _sec(soup, "2.5", "rec-list")
    _render_says(el, _rec_items(el), take_from_title=True)
    # 竖看用神落宫 七层
    el = _sec(soup, "竖看用神落宫", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        out = []
        for idx, (key, fields) in enumerate(recs, 1):
            kp = strip_tags(key).strip()
            m = re.match(r"^\s*(\d+)\s+(.+)$", kp)
            no, name = (f"{int(m.group(1)):02d}", m.group(2)) if m else (f"{idx:02d}", kp)
            content = _fget(fields, "内容")
            judge = _fget(fields, "判")
            basis = _fget(fields, "依据")
            jp = strip_tags(judge).strip()
            vm = re.match(r"^([^：:（(]+)", jp)
            vword = vm.group(1).strip() if vm else jp[:3]
            if "凶" in vword:
                tone = "xiong"
            elif re.search(r"半吉|中|过关", vword):
                tone = "mid"
            elif "吉" in vword:
                tone = "ji"
            else:
                tone = "mid"
            bp = strip_tags(basis).strip().strip("、；;，, ")
            jtxt = strip_tags(judge).strip()
            jbody = "" if jtxt == vword else judge
            jhtml = (f'<p class="qm-lj"><i>判</i><em class="qm-lv {tone}">{esc(vword)}</em>{jbody}</p>'
                     if jp else "")
            whtml = f'<p class="qm-lr"><i>依据</i>{bp}</p>' if bp and len(bp) > 1 else ""
            out.append(
                f'<article class="qm-layer"><div class="qm-layer-k"><span class="qm-lno">{esc(no)}</span>'
                f'<b>{esc(name)}</b></div><div class="qm-layer-b">'
                f'<p class="qm-lc">{content}</p>{jhtml}{whtml}</div></article>')
        replace(el, f'<div class="qm-layers">{"".join(out)}</div>')
    # 横看生克
    el = _sec(soup, "横看生克", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            pos = _fget(fields, "宫位与五行")
            rel = _fget(fields, "生克")
            judge = _fget(fields, "判")
            rp = strip_tags(rel).strip()
            if "＝" in rp or "=" in rp:
                head = re.split(r"[=＝]", rp, maxsplit=1)[0].strip()
                tail = re.split(r"[=＝]", rp, maxsplit=1)[1].strip()
            else:
                head, tail = rp, ""
            tone = "xiong" if "克" in head else ("ji" if "生" in head else "")
            cards.append(
                f'<article class="qm-xcard"><header><b>{title}</b></header>'
                f'<div class="qm-xrel {tone}"><b>{esc(head)}</b>'
                f'{f"<em>{esc(tail)}</em>" if tail else ""}</div>'
                f'<div class="qm-xpos"><i>宫位</i>{pos}</div>'
                f'<p class="qm-xtxt">{judge}</p></article>')
        replace(el, f'<div class="qm-cross">{"".join(cards)}</div>')
    # 8.1 吉凶因素汇总 两栏对撞
    el = _sec(soup, "8.1", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = ['<div class="qm-vs-h"><span>维度</span><span>有利面</span><span>不利面</span></div>']
        for lab, val, note in items:
            rows.append(f'<div class="qm-vs-row"><i>{esc(strip_tags(lab))}</i>'
                        f'<div class="qm-vs-a">{val}</div>'
                        f'<div class="qm-vs-b">{note}</div></div>')
        replace(el, f'<div class="qm-vs">{"".join(rows)}</div>')
    # 8.3 确定性标注（标签即判定）
    el = _sec(soup, "8.3", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, _n in items:
            lp = strip_tags(lab).strip()
            m = re.match(r"^([^（(]+?)[（(](.+?)[）)]$", lp)
            verdict, sub = (m.group(1).strip(), m.group(2).strip()) if m else (lp, "")
            if "冲突" in verdict or "矛盾" in verdict:
                tone = "doubt"
            elif "不确定" in verdict:
                tone = "pending"
            elif "确定" in verdict:
                tone = "ok"
            else:
                tone = "pending"
            cards.append(
                f'<article class="ac-item {tone}"><header class="ac-h"><i>确定性</i>'
                f'<em class="ac-stamp">{esc(verdict)}</em></header>'
                f'<div class="ac-b">{val}</div>'
                f'{f"<p class=ac-note>{esc(sub)}</p>" if sub else ""}</article>')
        replace(el, f'<div class="at-cert single">{"".join(cards)}</div>')
    # 9.1 三段
    el = _sec(soup, "9.1", "rec-list")
    items = _rec_items(el)
    if items:
        stages = []
        for title, fields in items:
            look = strip_tags(_fget(fields, "看什么")).strip()
            judge = _fget(fields, "本盘判")
            stages.append({"k": esc(strip_tags(title).strip()), "val": "",
                           "meta": f"看什么 · {esc(look)}" if look else "", "body": judge})
        _render_stages(el, stages)
    # 9.2 应期 → 应期四则
    el = _sec(soup, "9.2", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            cards.append(f'<article class="qm-tm"><i>{esc(strip_tags(lab))}</i>'
                         f'<em>{val}</em><p>{note}</p></article>')
        replace(el, f'<div class="qm-timing">{"".join(cards)}</div>')
    # 10.2 方位倾向 → 择方谱
    el = _sec(soup, "10.2", "tb-rks")
    if el is not None:
        cards = []
        for rk in el.select(".tb-rk"):
            no = txt(rk.select_one(".tb-rk-no"))
            where = inner(rk.select_one(".tb-rk-where"))
            metas = {}
            for sp in rk.select(".tb-rk-meta span"):
                i = sp.find("i")
                metas[strip_tags(txt(i))] = field_val(sp)
            gong = metas.get("宫", "")
            use = metas.get("用途", "")
            why = metas.get("一句话理由", metas.get("理由", ""))
            if "首选" in no:
                tone = "top"
            elif "大忌" in no:
                tone = "bad"
            elif "避" in no:
                tone = "bad"
            elif no in ("次选", "备选"):
                tone = "good"
            else:
                tone = ""
            cards.append(
                f'<article class="qm-dir {tone}"><div class="qm-dir-top">'
                f'<b class="qm-dir-name">{where}</b><em class="qm-dir-grade">{esc(no)}</em></div>'
                f'<div class="qm-dir-gong"><i>宫</i>{gong}</div>'
                f'<p class="qm-dir-use"><i>用途</i>{use}</p>'
                f'<p class="qm-dir-why"><i>理由</i>{why}</p></article>')
        if cards:
            replace(el, f'<div class="qm-dirs">{"".join(cards)}</div>')
    # 10.3 时段倾向 → 择时卡
    el = _sec(soup, "10.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            kp = strip_tags(key).strip()
            m = re.match(r"^([^（(]+?)(?:[（(](.+?)[）)])?$", kp)
            grade, sub = (m.group(1).strip(), (m.group(2) or "").strip()) if m else (kp, "")
            t = strip_tags(_fget(fields, "时间")).strip()
            gz = strip_tags(_fget(fields, "时辰干支")).strip()
            gong = _fget(fields, "宫位对应")
            yy = strip_tags(_fget(fields, "阳／阴时")).strip()
            judge = _fget(fields, "判")
            if "禁" in grade or "避" in grade:
                tone = "bad"
            elif "推荐" in sub or grade == "A":
                tone = "top"
            else:
                tone = "good"
            cards.append(
                f'<article class="qm-hour {tone}"><div class="qm-hour-h">'
                f'<b>{esc(grade)}</b>{f"<em>{esc(sub)}</em>" if sub else ""}</div>'
                f'<div class="qm-hour-time">{esc(t)}</div>'
                f'<div class="qm-hour-tags"><span>{esc(gz)}</span>'
                f'{f"<span>{esc(yy)}</span>" if yy and yy != "—" else ""}</div>'
                f'<div class="qm-hour-map"><i>宫位</i>{gong}</div>'
                f'<p class="qm-hour-judge">{judge}</p></article>')
        if cards:
            replace(el, f'<div class="qm-hours">{"".join(cards)}</div>')
    # 9.1 / 10.3 之外的趋吉
    _run_kv_actions(soup, "9.1")


# ---------------- 06 八字 ----------------

def _bz_xiji(items):
    main = alt = score = None
    facts = []
    for lab, val, note in items:
        lp = strip_tags(lab).strip()
        if "用喜忌仇闲" in lp or ("推演链" in lp and "喜忌" not in lp and "用" in lp):
            alt = (lp, val, note)
        elif lp.startswith("喜忌"):
            main = (lp, val, note)
        elif "综合评分" in lp:
            score = (lp, val, note)
        else:
            facts.append((lp, val, note))

    def chips(val):
        segs = [x.strip() for x in re.split(r"[／/]", strip_tags(val)) if x.strip()]
        out = []
        for s in segs:
            m = re.match(r"^(\S+)\s+(.+)$", s)
            role, body = (m.group(1), m.group(2)) if m else (s, "")
            if re.search(r"喜|用|宜", role):
                cls = "fav"
            elif re.search(r"忌|仇", role):
                cls = "bad"
            else:
                cls = ""
            out.append(f'<span class="bz-xj-chip {cls}"><i>{esc(role)}</i>{esc(body)}</span>')
        return "".join(out)

    def card(item, alt_flag=False):
        if not item:
            return ""
        lp, val, note = item
        title = "喜忌 · 主路径" if not alt_flag else "用喜忌仇闲 · 推演链"
        tag = "扶抑口径" if not alt_flag else "身旺抑扶"
        return (f'<article class="bz-xj{" alt" if alt_flag else ""}"><header>'
                f'<i>{title}</i><b>{tag}</b></header>'
                f'<div class="bz-xj-chips">{chips(val)}</div>'
                f'<p>{note}</p></article>')
    pair = (f'<div class="bz-xiji-pair">{card(main)}'
            f'<div class="bz-xiji-mid">相反</div>{card(alt, True)}</div>')
    ft = []
    if score:
        lp, val, note = score
        vp = strip_tags(val).strip()
        m = re.match(r"^(.+?)[（(](.+?)[）)]$", vp)
        num, sub = (m.group(1).strip(), m.group(2).strip()) if m else (vp, "")
        ft.append(f'<div class="bz-fact score"><i>{esc(lp)}</i><span>'
                  f'<b>{esc(num)}</b><em>{esc(sub)}{(" · " if sub and note.strip() else "")}{note}</em></span></div>')
    for lp, val, note in facts:
        nt = f'<em>{note}</em>' if strip_tags(note).strip() not in ("", "—", "、") else ""
        ft.append(f'<div class="bz-fact"><i>{esc(lp)}</i>'
                  f'<div class="bz-fact-b"><p class="bz-fact-v">{val}</p>{nt}</div></div>')
    return f'<div class="bz-xiji">{pair}<div class="bz-facts">{"".join(ft)}</div></div>'


_BZ_WX_GAN = {"甲": "mu", "乙": "mu", "丙": "huo", "丁": "huo", "戊": "tu",
              "己": "tu", "庚": "jin", "辛": "jin", "壬": "shui", "癸": "shui"}
_BZ_WX_ZHI = {"寅": "mu", "卯": "mu", "巳": "huo", "午": "huo", "辰": "tu",
              "戌": "tu", "丑": "tu", "未": "tu", "申": "jin", "酉": "jin",
              "亥": "shui", "子": "shui"}

# 元局表的归档顺序：命中前面的组就不再往后找
_BZ_YJ_GROUPS = (
    ("时地", ("公历", "真太阳时", "性别", "命宫")),
    ("元局", ("日主", "格局")),
    ("旺衰", ("旺衰",)),
    ("喜忌", ("喜忌",)),
    ("运程与评估", ("调候", "起运", "综合")),
)


def _bz_gz(gz, cls=""):
    """干支两字各自按五行上色（干一字、支一字）。"""
    t = strip_tags(gz).strip()
    out = []
    for i, ch in enumerate(t[:2]):
        wx = (_BZ_WX_ZHI if i else _BZ_WX_GAN).get(ch, "")
        out.append(f'<b class="{cls}{(" wx-" + wx) if wx else ""}">{esc(ch)}</b>')
    return "".join(out)


def _bz_cang(raw):
    """藏干逐字上色；非干支字符（顿号、空格）原样保留。"""
    out = []
    for ch in strip_tags(raw):
        wx = _BZ_WX_GAN.get(ch, "")
        if wx:
            out.append(f'<b class="bz-cang-c wx-{wx}">{esc(ch)}</b>')
        else:
            out.append(esc(ch))
    return "".join(out)


def _bz_xiji_chips(val):
    """「喜 水、金／忌 土、木、火」→ 喜/忌各自成签，吉忌分色。"""
    out = []
    for seg in re.split(r"[／/]", strip_tags(val)):
        s = seg.strip()
        if not s:
            continue
        m = re.match(r"^([喜用宜忌仇])\s*(.*)$", s)
        if m:
            cls = "bad" if m.group(1) in "忌仇" else "fav"
            out.append(f'<span class="bz-yj-chip {cls}"><i>{esc(m.group(1))}</i>'
                       f'{esc(m.group(2))}</span>')
        else:
            out.append(f'<span class="bz-yj-chip">{esc(s)}</span>')
    return "".join(out)


def _bz_sizhu(rows):
    """表 A · 四柱全盘 → 四栏并置的四柱卡（干支大字 + 六项盘面字段）。"""
    cols = []
    for idx, (key, fields) in enumerate(rows, 1):
        name = strip_tags(key).strip()
        gz = strip_tags(_fget(fields, "干支")).strip()
        ss = strip_tags(_fget(fields, "十神")).strip()
        wx = strip_tags(_fget(fields, "五行")).strip()
        body = []
        for k, v in fields:
            kp = strip_tags(k).strip()
            if kp in ("干支", "十神", "五行"):
                continue
            val = _bz_cang(v) if "藏干" == kp else v
            body.append(f'<div class="bz-qp-r"><i>{esc(kp)}</i><span>{val}</span></div>')
        if not gz or not body:
            continue
        cols.append(
            f'<article class="bz-qp-col"><header><span class="bz-qp-no">{idx:02d}</span>'
            f'<b>{esc(name)}</b>{f"<em class=bz-qp-ss>{esc(ss)}</em>" if ss else ""}</header>'
            f'<div class="bz-qp-hero">{_bz_gz(gz, "bz-gz-c")}'
            f'{f"<em>{esc(wx)}</em>" if wx else ""}</div>'
            f'<div class="bz-qp-rows">{"".join(body)}</div></article>')
    if len(cols) < 2:
        return None
    return f'<div class="bz-qp">{"".join(cols)}</div>'


def _bz_yuanju(items):
    """表 B · 元局与判断层 → 分组的档案式键值表（时地/元局/旺衰/喜忌/运程）。"""
    buckets = {name: [] for name, _ in _BZ_YJ_GROUPS}
    buckets["其他"] = []
    for lab, val, note in items:
        lp = strip_tags(lab).strip()
        if not lp:
            continue
        target = "其他"
        for name, keys in _BZ_YJ_GROUPS:
            if any(k in lp for k in keys):
                target = name
                break
        body = _bz_xiji_chips(val) if "喜忌" in lp else val
        nt = "" if strip_tags(note).strip() in ("", "—") else \
            f'<em class="bz-yj-note">{note}</em>'
        buckets[target].append(f'<div class="bz-yj-r"><i>{esc(lp)}</i>'
                               f'<span>{body}{nt}</span></div>')
    blocks = []
    for name in [n for n, _ in _BZ_YJ_GROUPS] + ["其他"]:
        rows = buckets.get(name) or []
        if not rows:
            continue
        blocks.append(f'<section class="bz-yj-g"><h4>{esc(name)}</h4>'
                      f'<div class="bz-yj-rows">{"".join(rows)}</div></section>')
    if not blocks:
        return None
    return f'<div class="bz-yj">{"".join(blocks)}</div>'


def _bz_dayun9(rows):
    """表 C · 大运九步 → 九行一排的运程账表，当前步整行点亮。"""
    head = ('<div class="bz-dy9-h"><span>步</span><span>干支</span>'
            '<span class="bz-dy9-meta"><i>起始岁</i><i>起始年</i>'
            '<i>十神</i><i>地势</i></span><span>判</span></div>')
    body = []
    for idx, (key, fields) in enumerate(rows, 1):
        kp = strip_tags(key).strip()
        cur = "▲" in kp or "当前" in kp
        num = re.sub(r"\D", "", kp) or str(idx)
        gz = strip_tags(_fget(fields, "干支")).strip()
        age = strip_tags(_fget(fields, "起始岁", "年龄")).strip()
        year = strip_tags(_fget(fields, "起始年", "年份")).strip()
        ss = strip_tags(_fget(fields, "十神")).strip()
        pos = strip_tags(_fget(fields, "地势", "长生")).strip()
        judge = strip_tags(_fget(fields, "判", "判读")).strip()
        if not gz:
            continue
        body.append(
            f'<div class="bz-dy9-r{" current" if cur else ""}">'
            f'<span class="bz-dy9-no">{int(num):02d}'
            f'{"<em class=bz-dy9-now>▲</em>" if cur else ""}</span>'
            f'<span class="bz-dy9-gz">{_bz_gz(gz)}</span>'
            f'<span class="bz-dy9-meta"><span>{esc(age)}</span><span>{esc(year)}</span>'
            f'<span>{esc(ss)}</span><span>{esc(pos)}</span></span>'
            f'<em class="bz-dy9-j {tone_of(judge)}">{esc(judge)}</em></div>')
    if len(body) < 2:
        return None
    return f'<div class="bz-dy9">{head}{"".join(body)}</div>'


def _bz_quanbiao(soup):
    """1.2 盘面全量表：三张表各给专属版式。

    通用图鉴层按「有没有判定列/几列几行」猜版式，1.2 的三张表都会被压成
    at-dossiers / at-mosaic：列名（柱/项/步）一并丢失，四柱并置变成竖排，
    大运表的「步」还被当成卡片标题——读起来就是「只剩四柱卡，另外两张表没了」。
    这里在通用层之前先按表型接管，保住表头与列序。
    """
    try:
        tbs = blocks_after(soup, "1.2", ["tb"])
    except Exception:
        return
    for tb in tbs:
        if tb is None or tb.parent is None:
            continue
        frag = None
        try:
            if tb.select(".tb-kv"):
                items = _kv_items(tb)
                frag = _bz_yuanju(items) if items else None
            elif tb.select(".tb-rcs"):
                rows = _rc_items(tb)
                keys = [strip_tags(k).strip() for k, _ in rows]
                if rows and all(k.endswith("柱") for k in keys):
                    frag = _bz_sizhu(rows)
                elif len(rows) >= 3 and all(re.match(r"^\d", k) for k in keys):
                    frag = _bz_dayun9(rows)
        except Exception:
            frag = None
        if frag:
            replace(tb, frag)


def _bazi(soup):
    _run_terms(soup)
    # 1.2 盘面全量表（四柱 / 元局 / 大运九步）
    _bz_quanbiao(soup)
    # 1.4 刑冲合害
    el = _sec(soup, "1.4", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            name = strip_tags(title).strip()
            pos = _fget(fields, "位置")
            meaning = _fget(fields, "盘面含义")
            cls = " rest" if "其余" in name else ""
            cards.append(
                f'<article class="bz-rcard{cls}"><header><b>{esc(name)}</b></header>'
                f'<div class="bz-rcard-pos">{pos}</div><p>{meaning}</p></article>')
        replace(el, f'<div class="bz-rel">{"".join(cards)}</div>')
    # 1.5 旺衰两法
    el = _sec(soup, "1.5", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            algo = _fget(fields, "算法")
            score = _fget(fields, "得分")
            concl = _fget(fields, "结论")
            cards.append(
                f'<article class="bz-wm"><header><b>{title}</b></header>'
                f'<div class="bz-wm-algo"><i>算法</i>{algo}</div>'
                f'<div class="bz-wm-score"><b>{strip_tags(score)}</b>'
                f'<span>{concl}</span></div></article>')
        replace(el, f'<div class="bz-ws">{"".join(cards)}</div>')
    # 1.6 格局三说
    el = _sec(soup, "1.6", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            btxt = inner(badge) if badge else ""
            basis = ""
            for sp in vd.select(".tb-rc-body span"):
                basis = field_val(sp)
            take = "补判" in title or "本报告" in title
            why = f'<p class="bz-gj-why"><i>依据</i>{basis}</p>' if basis else ""
            cards.append(
                f'<article class="bz-gj{" take" if take else ""}"><header><b>{esc(title)}</b></header>'
                f'<p class="bz-gj-lead">{btxt}</p>{why}</article>')
        if cards:
            replace(el, f'<div class="bz-geju">{"".join(cards)}</div>')
    # 1.7 调候 / 喜忌 / 评分 / 病药
    el = _sec(soup, "1.7", "tb-kv")
    items = _kv_items(el)
    if items:
        replace(el, _bz_xiji(items))
    # 1.8 大运八步 → 大运阶梯
    el = _sec(soup, "1.8", "tb-jr")
    nodes = _jr_nodes(el)
    if nodes:
        cards = []
        for i, n in enumerate(nodes, 1):
            cur = n["current"]
            metas = []
            for k, v in n["metas"]:
                metas.append(f'<span><i>{esc(strip_tags(k))}</i>{v}</span>')
            cards.append(
                f'<article class="bz-dy{" current" if cur else ""}">'
                f'{"<em class=bz-dy-now>重点</em>" if cur else ""}'
                f'<div class="bz-dy-top"><span class="bz-dy-no">{i:02d}</span>'
                f'<span class="bz-dy-age">{esc(n["age"].replace("-", "–"))}</span></div>'
                f'<b class="bz-dy-name">{esc(n["title"])}</b>'
                f'<em class="bz-dy-year">{esc(n["year"])}</em>'
                f'<div class="bz-dy-meta">{"".join(metas)}</div></article>')
        replace(el, f'<div class="bz-dayun">{"".join(cards)}</div>')
    # 5.1 用神四法
    el = _sec(soup, "5.1", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            cards.append(
                f'<article class="bz-fs"><header><b>{esc(strip_tags(lab))}</b></header>'
                f'<div class="bz-fs-main">{val}</div>'
                f'<p class="bz-fs-res">{note}</p></article>')
        replace(el, f'<div class="bz-fasi">{"".join(cards)}</div>')
    # 5.2 五神
    el = _sec(soup, "5.2", "fc-grid")
    items = _fc_items(el)
    if items:
        tone_map = {"用神": "use", "喜神": "fav", "忌神": "bad", "仇神": "chou", "闲神": "chou"}
        cards = []
        for title, fields in items:
            name = strip_tags(title).strip()
            wx = strip_tags(_fget(fields, "五行")).strip()
            gz = _fget(fields, "具体干支")
            why = _fget(fields, "为什么")
            cards.append(
                f'<article class="bz-five {tone_map.get(name, "")}"><header><b>{esc(name)}</b></header>'
                f'<div class="bz-five-wx">{esc(wx)}</div>'
                f'<div class="bz-five-gz">{gz}</div><p>{why}</p></article>')
        replace(el, f'<div class="bz-fives">{"".join(cards)}</div>')
    # 5.4 六大十神组合
    el = _sec(soup, "5.4", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            vp = strip_tags(val).strip()
            if "✓" in vp or "√" in vp:
                if "弱" in vp:
                    cls, stamp = "mid", "弱成"
                else:
                    cls, stamp = "ji", "成立"
            elif "✗" in vp or "×" in vp:
                cls, stamp = "off", "不成"
            else:
                cls, stamp = "off", vp or "—"
            cards.append(
                f'<article class="bz-cb {cls}"><header><b>{esc(strip_tags(lab))}</b>'
                f'<em class="bz-cb-stamp">{esc(stamp)}</em></header>'
                f'<p>{note}</p></article>')
        replace(el, f'<div class="bz-combos">{"".join(cards)}</div>')
    # 5.5 格局三关
    el = _sec(soup, "5.5", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            btxt = txt(badge) if badge else ""
            expl = ""
            for sp in vd.select(".tb-rc-body span"):
                expl = field_val(sp)
            cards.append(
                f'<article class="bz-gate"><header><b>{esc(title)}</b>'
                f'<em class="bz-gate-stamp">{esc(btxt)}</em></header><p>{expl}</p></article>')
        if cards:
            replace(el, f'<div class="bz-gates">{"".join(cards)}</div>')
    # 确定性标注 四维交叉验证 → zw-cross
    el = _sec(soup, "确定性标注", "tb-vds")
    if el is not None:
        rows = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            b_html = inner(badge) if badge else ""
            b_txt = txt(badge) if badge else ""
            fields = []
            for sp in vd.select(".tb-rc-body span"):
                i = sp.find("i")
                fields.append((txt(i), field_val(sp)))
            rows.append((title, b_html, b_txt, fields))
        _render_zw_cross(el, rows)
    # 8.1 大运八步与人生四阶段
    el = _sec(soup, "8.1", "tb-jr")
    nodes = _jr_nodes(el)
    if nodes:
        cards = []
        for i, n in enumerate(nodes, 1):
            cur = n["current"]
            stage = ""
            rest = []
            for k, v in n["metas"]:
                if "阶段" in strip_tags(k):
                    stage = v
                else:
                    rest.append(f'<span><i>{esc(strip_tags(k))}</i>{v}</span>')
            cards.append(
                f'<article class="bz-dy phase{" current" if cur else ""}">'
                f'{"<em class=bz-dy-now>重点</em>" if cur else ""}'
                f'<div class="bz-dy-top"><span class="bz-dy-no">{i:02d}</span>'
                f'<span class="bz-dy-age">{esc(n["age"].replace("-", "–"))}</span></div>'
                f'<div class="bz-dy-stage">{strip_tags(stage)}</div>'
                f'<b class="bz-dy-name">{esc(n["title"])}</b>'
                f'<div class="bz-dy-meta">{"".join(rest)}</div></article>')
        replace(el, f'<div class="bz-dayun">{"".join(cards)}</div>')
    # 8.2 关键流年三档
    el = _sec(soup, "8.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            year = strip_tags(key).strip()
            gz = strip_tags(_fget(fields, "干支")).strip()
            score = strip_tags(_fget(fields, "八字分") or _fget(fields, "吉凶分") or _fget(fields, "分")).strip()
            rel = _fget(fields, "关系")
            tier = strip_tags(_fget(fields, "档位")).strip()
            read = _fget(fields, "读法")
            sc_cls = ""
            if "忌" in score and "喜" not in score:
                sc_cls = " xiong"
            elif "喜" in score:
                sc_cls = " ji"
            cur = " current" if year == "2026" else ""
            cards.append(
                f'<article class="bz-year{cur}"><header><b>{esc(year)}</b><em>{esc(gz)}</em></header>'
                f'<div class="bz-year-tags"><span>{esc(tier)}</span>'
                f'<span class="{sc_cls.strip()}">{esc(score)}</span></div>'
                f'<div class="bz-year-rel">{rel}</div>'
                f'<p>{read}</p></article>')
        replace(el, f'<div class="bz-years">{"".join(cards)}</div>')
    # 8.3 前事反推
    el = _sec(soup, "8.3", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            year = strip_tags(title).strip()
            age = strip_tags(_fget(fields, "年龄")).strip()
            score = strip_tags(_fget(fields, "异动分")).strip()
            direc = strip_tags(_fget(fields, "方向")).strip()
            domain = _fget(fields, "主要领域")
            dcls = " xiong" if "凶" in direc else (" ji" if "吉" in direc else "")
            cards.append(
                f'<article class="bz-rt"><header><b>{esc(year)}</b>'
                f'<em>{esc(age)} 岁</em></header>'
                f'<div class="bz-rt-score"><b>{esc(score)}</b><em>异动分</em>'
                f'<em class="bz-rt-dir{dcls}">{esc(direc)}</em></div>'
                f'<p>{domain}</p></article>')
        replace(el, f'<div class="bz-retro">{"".join(cards)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")
    # 八字专属设计层：把表格/定义清单/通用块升级为八字图鉴
    _bz_redesign(soup)




# ---------------- 06 八字：把独特产出升级为图鉴 ----------------

def _bz_sec_h3(soup, num):
    for h3 in soup.find_all("h3"):
        if h3.get_text(" ", strip=True).startswith(num + " "):
            return h3
    return None


def _bz_sec_blocks(soup, num):
    h3 = _bz_sec_h3(soup, num)
    out = []
    if h3 is None:
        return out
    el = h3.find_next_sibling()
    while el is not None and getattr(el, "name", None) not in ("h2", "h3"):
        out.append(el)
        el = el.find_next_sibling()
    return out


def _bz_def_pairs(dl):
    rows = []
    if dl is None:
        return rows
    for row in dl.select(".def-row"):
        k = row.select_one(".def-k")
        v = row.select_one(".def-v")
        if k is not None and v is not None:
            rows.append((inner(k).strip(), inner(v).strip(),
                         strip_tags(k).strip(), strip_tags(v).strip()))
    return rows


def _bz_build_legend(dl):
    rows = _bz_def_pairs(dl)
    if not rows:
        return ""
    cards = []
    for _kh, vh, kt, _vt in rows:
        cards.append(f'<article class="bz-lg"><span class="bz-lg-k">{esc(kt)}</span>'
                     f'<p class="bz-lg-v">{vh}</p></article>')
    return f'<div class="bz-legend">{"".join(cards)}</div>'


def _bz_build_wuxing(dl):
    rows = _bz_def_pairs(dl)
    if not rows:
        return ""
    data, leads = {}, []
    for _kh, vh, kt, vt in rows:
        if "五行" in kt and ("力量" in kt or "量化" in kt):
            for seg in re.split(r"[｜|；;]", vt):
                m = re.match(r"\s*([木火土金水])\s*([0-9]+(?:\.[0-9]+)?)?", seg)
                if m:
                    d = data.setdefault(m.group(1), {})
                    if m.group(2) is not None:
                        d["power"] = float(m.group(2))
        elif "五行" in kt and "计数" in kt:
            for seg in re.split(r"[｜|；;]", vt):
                m = re.match(r"\s*([木火土金水])\s*([0-9]+(?:\.[0-9]+)?)?\s*"
                             r"(?:[（(]([^）)]*)[）)])?", seg)
                if m:
                    d = data.setdefault(m.group(1), {})
                    if m.group(2) is not None:
                        d["count"] = float(m.group(2))
                    if m.group(3):
                        d["note"] = m.group(3)
        else:
            leads.append((kt, vh))
    if not data:
        cards = "".join(
            f'<article class="bz-note-card"><i>{esc(kt)}</i><p>{vh}</p></article>'
            for _kh, vh, kt, _vt in rows)
        return f'<div class="bz-notes">{"".join(cards)}</div>'
    maxp = max((d.get("power", 0.0) for d in data.values()), default=0.0)
    maxc = max((d.get("count", 0.0) for d in data.values()), default=0.0)
    order = [e for e in ("木", "火", "土", "金", "水") if e in data]
    order += [e for e in data if e not in order]
    items = []
    for e in order:
        d = data[e]
        p, c = d.get("power"), d.get("count")
        if maxp > 0 and p is not None:
            base, mx = p, maxp
        else:
            base, mx = (c or 0.0), (maxc or 1.0)
        pct = max(4, min(100, int(round(base / (mx or 1.0) * 100))))
        val = f"{p:g}" if p is not None else (f"{int(c)}" if c is not None else "—")
        bits = []
        if c is not None:
            bits.append(f"计 {int(c)}")
        if p is not None:
            bits.append(f"力 {p:g}")
        note = d.get("note", "")
        items.append(
            f'<article class="bz-wx-item" data-el="{e}">'
            f'<div class="bz-wx-el"><b>{e}</b><em>{esc(" · ".join(bits))}</em></div>'
            f'<div class="bz-wx-track"><i style="width:{pct}%"></i></div>'
            f'<div class="bz-wx-val"><b>{esc(val)}</b>'
            f'{f"<span>{esc(note)}</span>" if note else ""}</div></article>')
    lead_html = "".join(
        f'<div class="bz-wx-lead"><i>{esc(kt)}</i><div>{vh}</div></div>'
        for kt, vh in leads)
    return f'<div class="bz-wuxing">{lead_html}<div class="bz-wx-board">{"".join(items)}</div></div>'


def _bz_build_basis(dl):
    rows = _bz_def_pairs(dl)
    if not rows:
        return ""
    cards = []
    for _kh, vh, kt, _vt in rows:
        m = re.match(r"^\s*([^\s\d]+)\s*(.*)$", kt)
        lab, val = (m.group(1), m.group(2)) if m else (kt, "")
        cards.append(
            f'<article class="bz-bs"><header><b>{esc(lab)}</b>'
            f'{f"<em>{esc(val)}</em>" if val else ""}</header><p>{vh}</p></article>')
    return f'<div class="bz-ws-basis">{"".join(cards)}</div>'


def _bz_build_step_wing(title, rows, kind):
    seal = "药" if kind == "yao" else "病"
    sub = "药力三看" if kind == "yao" else "找病三步"
    steps = []
    for i, (_kh, vh, kt, _vt) in enumerate(rows, 1):
        steps.append(
            f'<li class="bz-by-step"><span class="bz-by-no">{i:02d}</span>'
            f'<div class="bz-by-txt"><b>{esc(kt)}</b><p>{vh}</p></div></li>')
    extra = ""
    tt = strip_tags(title).strip()
    if tt and tt not in (sub, "找病", "找药"):
        extra = f'<i>{esc(tt)}</i>'
    return (f'<section class="bz-by-wing {kind}"><header>'
            f'<span class="bz-by-seal">{seal}</span>'
            f'<div class="bz-by-h"><b>{esc(sub)}</b>{extra}</div></header>'
            f'<ol class="bz-by-steps">{"".join(steps)}</ol></section>')


def _bz_convert_bingyao(soup):
    blocks = _bz_sec_blocks(soup, "5.3")
    groups, remove, cur = [], [], ""
    for el in blocks:
        cls = el.get("class") or []
        if el.name == "p" and "grp-label" in cls:
            cur = strip_tags(el.get_text(" ", strip=True)).strip()
            remove.append(el)
        elif el.name == "div" and "def-list" in cls:
            rows = _bz_def_pairs(el)
            if rows:
                groups.append((cur, rows))
            remove.append(el)
    if not groups:
        return
    wings = []
    for i, (title, rows) in enumerate(groups):
        kind = "yao" if "药" in title else ("bing" if "病" in title else ("yao" if i % 2 else "bing"))
        wings.append(_bz_build_step_wing(title, rows, kind))
    frag = BeautifulSoup(f'<div class="bz-bingyao">{"".join(wings)}</div>', "html.parser").find()
    remove[0].insert_before(frag)
    for el in remove:
        el.decompose()


def _bz_enhance_rel(soup):
    for wrap in soup.select(".bz-rel"):
        for i, card in enumerate(wrap.select(".bz-rcard"), 1):
            h = card.find("header")
            b = h.find("b") if h else None
            name = txt(b)
            pos = card.select_one(".bz-rcard-pos")
            pos_txt = txt(pos)
            p = card.find("p")
            p_html = inner(p) if p else ""
            if "冲" in name:
                glyph, tone = "冲", "chong"
            elif "刑" in name:
                glyph, tone = "刑", "xing"
            elif "合" in name:
                glyph, tone = "合", "he"
            elif "害" in name:
                glyph, tone = "害", "hai"
            elif "破" in name:
                glyph, tone = "破", "po"
            else:
                glyph, tone = "余", "rest"
            brs = re.findall(r"[子丑寅卯辰巳午未申酉戌亥]", pos_txt)
            pair = ""
            if len(brs) >= 2:
                sym = {"冲": "⇄", "合": "∞", "刑": "⌁", "害": "×", "破": "◌"}.get(glyph, "·")
                pair = f'<div class="bz-rcard-pair"><b>{brs[0]}</b><i>{sym}</i><b>{brs[1]}</b></div>'
            replace(card,
                    f'<article class="bz-rcard tone-{tone}"><header>'
                    f'<em class="bz-rcard-no">{i:02d}</em><b>{esc(name)}</b>'
                    f'<i class="bz-rcard-glyph">{glyph}</i></header>{pair}'
                    f'<div class="bz-rcard-pos">{esc(pos_txt)}</div><p>{p_html}</p></article>')


def _bz_enhance_ws(soup):
    for wm in soup.select(".bz-wm"):
        hb = wm.select_one("header > b")
        if hb is not None and len(hb.contents) == 1 and getattr(hb.contents[0], "name", None) == "b":
            hb.replace_with(hb.contents[0])
        sb = wm.select_one(".bz-wm-score > b")
        if sb is None:
            continue
        m = re.search(r"-?\d+(?:\.\d+)?", txt(sb))
        if not m:
            continue
        raw = m.group(0)
        v = float(raw)
        if "." in raw and v <= 1:
            pct = v * 100
        elif v <= 100:
            pct = v
        else:
            pct = None
        if pct is not None and wm.select_one(".bz-wm-bar") is None:
            bar = BeautifulSoup(
                f'<div class="bz-wm-bar"><i style="width:{max(2, min(100, pct)):.1f}%"></i></div>',
                "html.parser").find()
            sb.insert_after(bar)


def _bz_enhance_geju_gates_combos(soup):
    for i, gj in enumerate(soup.select(".bz-geju .bz-gj"), 1):
        h = gj.find("header")
        if h is not None and h.select_one(".bz-gj-no") is None:
            h.insert(0, BeautifulSoup(f'<em class="bz-gj-no">{i:02d}</em>', "html.parser").find())
    for i, gate in enumerate(soup.select(".bz-gates .bz-gate"), 1):
        h = gate.find("header")
        if h is not None:
            if h.select_one(".bz-gate-no") is None:
                h.insert(0, BeautifulSoup(f'<em class="bz-gate-no">{i:02d}</em>', "html.parser").find())
            st = h.select_one(".bz-gate-stamp")
            if st is not None:
                sv = txt(st)
                if any(k in sv for k in ("中", "半", "成", "真")):
                    gate["class"] = [c for c in (gate.get("class") or []) if not c.startswith("tone-")] + ["tone-b"]
                elif any(k in sv for k in ("差", "低", "假", "破")):
                    gate["class"] = [c for c in (gate.get("class") or []) if not c.startswith("tone-")] + ["tone-c"]
    for i, cb in enumerate(soup.select(".bz-combos .bz-cb"), 1):
        h = cb.find("header")
        if h is not None and h.select_one(".bz-cb-no") is None:
            h.insert(0, BeautifulSoup(f'<em class="bz-cb-no">{i:02d}</em>', "html.parser").find())


def _bz_enhance_xiji(soup):
    for chip in list(soup.select(".bz-xj-chip")):
        i_el = chip.find("i")
        label = txt(i_el)
        body = chip.get_text("", strip=True)
        if label and body.startswith(label):
            body = body[len(label):]
        els = [x.strip() for x in re.split(r"[、,，/／\s]+", body) if x.strip()]
        if not els:
            continue
        cls = " ".join(chip.get("class") or [])
        els_html = "".join(
            f'<b class="bz-xj-el" data-el="{esc(x)}">{esc(x)}</b>' for x in els)
        replace(chip,
                f'<span class="{cls}"><i>{esc(label)}</i>'
                f'<span class="bz-xj-els">{els_html}</span></span>')
    for fact in list(soup.select(".bz-fact.score")):
        b = fact.select_one("span > b")
        if b is None:
            continue
        raw = b.get_text("", strip=True)
        m = re.match(r"^(\d+)\s*/\s*(\d+)\s*(.*)$", raw)
        if not m:
            continue
        n, den, rest = m.group(1), m.group(2), m.group(3).strip()
        lp = txt(fact.find("i"))
        em_el = fact.find("em")
        note_html = inner(em_el) if em_el is not None else ""
        tier = f'<span class="bz-score-tier">{esc(rest)}</span>' if rest else ""
        meter = (f'<div class="bz-score-meter"><i style="width:{min(100, int(n))}%"></i></div>'
                 if den == "100" else "")
        note = f'<em>{note_html}</em>' if note_html else ""
        replace(fact,
                f'<div class="bz-fact score"><i>{esc(lp)}</i><span>'
                f'<b class="bz-score-b"><span class="bz-score-num">{n}</span>'
                f'<span class="bz-score-den">/{den}</span></b>{tier}</span>'
                f'{meter}{note}</div>')


def _bz_convert_fives(soup):
    blocks = _bz_sec_blocks(soup, "5.2")
    if not blocks:
        return
    has = any("bz-fives" in (el.get("class") or []) for el in blocks)
    if not has:
        recs, target = [], None
        for el in blocks:
            if el.select_one(".rec") or el.select_one(".at-dossier"):
                recs = []
                for rec in el.select(".rec"):
                    hd = rec.find("header")
                    name = txt(hd.find("b")) if hd and hd.find("b") else ""
                    fields = {}
                    for f in rec.select(".rec-f"):
                        lab = txt(f.find("i"))
                        val = inner(f.find("span")) if f.find("span") else ""
                        fields[lab] = val
                    recs.append((name, fields))
                for dos in el.select(".at-dossier") if not recs else []:
                    hd = dos.find("header")
                    name = txt(hd.find("b")) if hd and hd.find("b") else ""
                    fields = {}
                    for f in dos.select(".at-f"):
                        lab = txt(f.find("i"))
                        val = inner(f.find("span")) if f.find("span") else ""
                        fields[lab] = val
                    recs.append((name, fields))
                if recs:
                    target = el
                    break
        if recs and target is not None:
            tone_map = {"用神": "use", "喜神": "fav", "忌神": "bad", "忌": "bad",
                        "仇神": "chou", "闲神": "chou", "闲": "chou"}
            cards = []
            for i, (name, fields) in enumerate(recs, 1):
                wx = strip_tags(fields.get("五行", "")).strip()
                gz = fields.get("具体干支", "")
                why = fields.get("为什么", "")
                tone = tone_map.get(name, "")
                cards.append(
                    f'<article class="bz-five {tone}" data-el="{esc(wx)}">'
                    f'<header><b>{esc(name)}</b>'
                    f'<span class="bz-five-seal">{esc(name[:1])}</span></header>'
                    f'<div class="bz-five-wx">{esc(wx)}</div>'
                    f'<div class="bz-five-gz">{gz}</div><p>{why}</p></article>')
            replace(target, f'<div class="bz-fives">{"".join(cards)}</div>')
    # 统一补编号/角色色
    tone_map = {"用神": "use", "喜神": "fav", "忌神": "bad", "忌": "bad",
                "仇神": "chou", "闲神": "chou", "闲": "chou"}
    for fives in soup.select(".bz-fives"):
        for i, card in enumerate(fives.select(".bz-five"), 1):
            h = card.find("header")
            if h is not None and card.select_one(".bz-five-no") is None:
                h.insert(0, BeautifulSoup(f'<em class="bz-five-no">{i:02d}</em>', "html.parser").find())
            if h is not None:
                nm = txt(h.find("b")) if h.find("b") else ""
                tone = tone_map.get(nm)
                if tone and tone not in (card.get("class") or []):
                    card["class"] = [c for c in (card.get("class") or []) if c not in ("use", "fav", "bad", "chou")] + [tone]
            w = card.select_one(".bz-five-wx")
            if w is not None and not card.get("data-el"):
                card["data-el"] = strip_tags(w.get_text()).strip()


def _bz_enhance_years(soup):
    for wrap in soup.select(".bz-years"):
        for i, y in enumerate(wrap.select(".bz-year"), 1):
            tags = y.select_one(".bz-year-tags")
            if tags is not None:
                for sp in list(tags.select("span")):
                    if not sp.get_text(strip=True):
                        sp.decompose()
            h = y.find("header")
            if h is not None and h.select_one(".bz-year-no") is None:
                h.insert(0, BeautifulSoup(f'<span class="bz-year-no">{i:02d}</span>', "html.parser").find())


def _bz_convert_year_break(soup):
    for el in _bz_sec_blocks(soup, "8.2"):
        if el.name == "div" and "def-list" in (el.get("class") or []):
            rows = _bz_def_pairs(el)
            if not rows:
                continue
            cards = []
            for i, (_kh, vh, kt, _vt) in enumerate(rows, 1):
                cards.append(
                    f'<article class="bz-yb"><span class="bz-yb-no">{i:02d}</span>'
                    f'<b>{esc(kt)}</b><p>{vh}</p></article>')
            replace(el, f'<div class="bz-year-break">{"".join(cards)}</div>')


def _bz_convert_retro(soup):
    blocks = _bz_sec_blocks(soup, "8.3")
    if not any("bz-retro" in (el.get("class") or []) for el in blocks):
        items, target = [], None
        for el in blocks:
            if el.select_one(".tb-rc"):
                for rc in el.select(".tb-rc"):
                    key = txt(rc.find(class_="tb-rc-k"))
                    body = rc.find(class_="tb-rc-body")
                    fields = {}
                    if body is not None:
                        for sp in body.find_all("span", recursive=False):
                            fields[txt(sp.find("i"))] = field_val(sp)
                    items.append((key, fields))
                target = el
                break
        if items and target is not None:
            cards = []
            for key, fields in items:
                year = strip_tags(key).strip()
                age = strip_tags(fields.get("年龄", "")).strip()
                score = strip_tags(fields.get("异动分", "")).strip()
                direc = strip_tags(fields.get("方向", "")).strip()
                domain = fields.get("主要领域", "")
                dcls = " xiong" if "凶" in direc else (" ji" if "吉" in direc else "")
                sm = re.search(r"\d+(?:\.\d+)?", score)
                pct = min(100, float(sm.group(0))) if sm else 0
                bar = f'<div class="bz-rt-bar"><i style="width:{pct:.0f}%"></i></div>' if sm else ""
                cards.append(
                    f'<article class="bz-rt"><header><b>{esc(year)}</b>'
                    f'<em>{esc(age)} 岁</em></header>'
                    f'<div class="bz-rt-score"><b>{esc(score)}</b><em>异动分</em>'
                    f'<em class="bz-rt-dir{dcls}">{esc(direc)}</em></div>{bar}'
                    f'<p>{domain}</p></article>')
            replace(target, f'<div class="bz-retro">{"".join(cards)}</div>')
    # 统一补条形
    for rt in soup.select(".bz-rt"):
        if rt.select_one(".bz-rt-bar"):
            continue
        sb = rt.select_one(".bz-rt-score > b")
        if sb is None:
            continue
        m = re.search(r"\d+(?:\.\d+)?", txt(sb))
        if m:
            pct = min(100, float(m.group(0)))
            bar = BeautifulSoup(
                f'<div class="bz-rt-bar"><i style="width:{pct:.0f}%"></i></div>',
                "html.parser").find()
            score = rt.select_one(".bz-rt-score")
            if score is not None:
                score.insert_after(bar)


def _bz_convert_future(soup):
    for el in _bz_sec_blocks(soup, "8.4"):
        jr = el if "tb-jr" in (el.get("class") or []) else el.select_one(".tb-jr")
        if jr is None:
            continue
        nodes = _jr_nodes(jr)
        if not nodes:
            continue
        cols = []
        for n in nodes:
            gz = ""
            obs = []
            for k, v in n["metas"]:
                if strip_tags(k).strip() == "干支":
                    gz = strip_tags(v).strip()
                else:
                    obs.append(f'<p>{v}</p>')
            year = n["year"] or n["title"]
            cols.append(
                f'<article class="bz-fu-col"><div class="bz-fu-year">'
                f'<b>{esc(year)}</b><span>{esc(gz)}</span></div>'
                f'<em class="bz-fu-period">{esc(n["title"])}</em>'
                f'<div class="bz-fu-note">{"".join(obs)}</div></article>')
        # replace outer .tb if exists
        target = el
        pdiv = el
        if el.name == "div" and "tb" in (el.get("class") or []):
            target = el
        elif el.find_parent("div", class_="tb") is not None:
            target = el.find_parent("div", class_="tb")
        replace(target, f'<div class="bz-future"><div class="bz-fu-grid">{"".join(cols)}</div></div>')


def _bz_convert_lucky(soup):
    for ac in soup.select(".at-actions"):
        cards = []
        for i, it in enumerate(ac.select(".ata-item"), 1):
            k = txt(it.select_one(".ata-k"))
            main = inner(it.select_one(".ata-main")) if it.select_one(".ata-main") else ""
            why_el = it.select_one(".ata-why")
            why = inner(why_el) if why_el else ""
            why = re.sub(r"^\s*<i>[^<]*</i>\s*", "", why, flags=re.S)
            cards.append(
                f'<article class="bz-lk"><header><span class="bz-lk-no">{i:02d}</span>'
                f'<b class="bz-lk-k">{esc(k)}</b></header>'
                f'<p class="bz-lk-main">{main}</p>'
                f'{f"<p class=\"bz-lk-why\"><i>据</i>{why}</p>" if why else ""}</article>')
        replace(ac, f'<div class="bz-lucky">{"".join(cards)}</div>')


def _bz_convert_avoid(soup):
    for el in _bz_sec_blocks(soup, "9.2"):
        cls = el.get("class") or []
        if el.name == "div" and "plain-list" in cls:
            ps = el.find_all("p")
            cards = []
            for i, p in enumerate(ps, 1):
                cards.append(
                    f'<article class="bz-av"><span class="bz-av-seal">避</span>'
                    f'<span class="bz-av-no">{i:02d}</span>'
                    f'<div class="bz-av-b"><p>{inner(p)}</p></div></article>')
            if cards:
                replace(el, f'<div class="bz-avoid">{"".join(cards)}</div>')
        elif el.name == "div" and "art-ledger" in cls:
            cards = []
            for i, li in enumerate(el.select(".art-li"), 1):
                k = li.select_one(".art-li-k")
                v = li.select_one(".art-li-v")
                head = inner(k) if k is not None else ""
                body = inner(v) if v is not None else ""
                cards.append(
                    f'<article class="bz-av"><span class="bz-av-seal">避</span>'
                    f'<span class="bz-av-no">{i:02d}</span><div class="bz-av-b">'
                    f'<b class="bz-av-h">{head}</b><p>{body}</p></div></article>')
            if cards:
                replace(el, f'<div class="bz-avoid">{"".join(cards)}</div>')




# ---------------- 06 八字：设计层 v2（去表格化 + 版面编排） ----------------

def _bz_v2_chip_elements(chip):
    i_el = chip.find("i")
    role = txt(i_el)
    body = chip.get_text("", strip=True)
    if role and body.startswith(role):
        body = body[len(role):]
    els = [x.strip() for x in re.split(r"[、,，/／\s]+", body) if x.strip()]
    return role, els


def _bz_v2_chips_html(chip_list, chip_cls="bz-yj-chip"):
    out = []
    for ch in chip_list:
        role, els = _bz_v2_chip_elements(ch)
        cls = " ".join([c for c in (ch.get("class") or []) if c in ("fav", "bad")])
        el_html = "".join(f'<b class="bz-xj-el" data-el="{esc(x)}">{esc(x)}</b>' for x in els)
        out.append(f'<span class="{chip_cls} {cls}"><i>{esc(role)}</i>'
                   f'<span class="bz-xj-els">{el_html}</span></span>')
    return "".join(out)


def _bz_v2_yuanju(soup):
    for yj in list(soup.select(".bz-yj")):
        groups = {}
        for sec in yj.select(".bz-yj-g"):
            h = sec.find("h4")
            name = txt(h)
            rows = []
            for r in sec.select(".bz-yj-r"):
                k = txt(r.find("i"))
                sp = r.find("span")
                val_el = r.find("span", recursive=False)
                rows.append((k, val_el))
            groups[name] = rows
        shidi = groups.get("时地", [])
        yuan = {k: v for k, v in groups.get("元局", [])}
        wss = groups.get("旺衰", [])
        xjs = groups.get("喜忌", [])
        qis = {k: v for k, v in groups.get("运程与评估", [])}
        # 日主
        rz_el = yuan.get("日主")
        rz_html = inner(rz_el) if rz_el is not None else ""
        rz_txt = strip_tags(rz_html).strip()
        m = re.match(r"^(.+?)[（(](.+?)[）)]", rz_txt)
        pillar, master = (m.group(1), m.group(2)) if m else (rz_txt, rz_txt)
        # 格局
        gj_el = yuan.get("格局")
        gj_txt = strip_tags(inner(gj_el)).strip() if gj_el is not None else ""
        gm = re.match(r"^(.+?)[（(](.+?)[）)]", gj_txt)
        gj_name, gj_note = (gm.group(1), gm.group(2)) if gm else (gj_txt, "")
        # 综合
        score = ""
        for k in qis:
            if "综合" in k and qis[k] is not None:
                st = strip_tags(inner(qis[k])).strip()
                sm = re.match(r"(\d+)\s*/\s*(\d+)\s*(.*)", st)
                if sm:
                    score = (sm.group(1), sm.group(2), sm.group(3))
        # 时地 tiles
        tiles = []
        for k, el in shidi:
            vh = inner(el) if el is not None else ""
            cls = " wide" if any(x in k for x in ("公历", "真太阳时")) else ""
            tiles.append(f'<div class="bz-yj-tile{cls}"><i>{esc(k)}</i><b>{vh}</b></div>')
        # 旺衰 rows
        ws_html = []
        for k, el in wss:
            vt = strip_tags(inner(el)).strip() if el is not None else ""
            sm = re.search(r"(\d+(?:\.\d+)?)\s*分", vt)
            sc = sm.group(1) if sm else ""
            concl = re.split(r"[（(]", vt)[0].strip()
            nm = re.search(r"[（(](.*?)[）)]", vt)
            note = nm.group(1) if nm else ""
            pct = min(100, float(sc)) if sc else 0
            ws_html.append(
                f'<div class="bz-yj-wsrow"><div class="bz-yj-ws-h">'
                f'<i>{esc(k.replace("旺衰·", ""))}</i>'
                f'{f"<b>{esc(sc)}<em>分</em></b>" if sc else ""}'
                f'<strong>{esc(concl)}</strong></div>'
                f'<div class="bz-yj-ws-track"><i style="width:{pct:.0f}%"></i></div>'
                f'{f"<p>{esc(note)}</p>" if note else ""}</div>')
        # 喜忌
        xj_html = []
        for k, el in xjs:
            if el is None:
                continue
            chips = el.select(".bz-yj-chip")
            xj_html.append(
                f'<div class="bz-yj-xjrow"><em>{esc(k)}</em>'
                f'<div class="bz-yj-xj-chips">{_bz_v2_chips_html(chips)}</div></div>')
        # 调候 / 起运
        qh_el = None
        qy_el = None
        for k, el in qis.items():
            if "调候" in k:
                qh_el = el
            elif "起运" in k:
                qy_el = el
        qh_html = inner(qh_el) if qh_el is not None else ""
        qy_txt = strip_tags(inner(qy_el)).strip() if qy_el is not None else ""
        qy_parts = [x.strip() for x in re.split(r"[｜|]", qy_txt) if x.strip()]
        qy_html = "".join(f'<span>{esc(x)}</span>' for x in qy_parts)
        score_html = ""
        if score:
            n, den, rest = score
            score_html = (
                f'<div class="bz-yj-score"><i>综合评分</i>'
                f'<b>{n}<em>/{den}</em></b><span>{esc(rest)}</span></div>')
        new = (
            f'<div class="bz-yj">'
            f'<div class="bz-yj-hero">'
            f'<div class="bz-yj-id"><i>日主</i><b class="bz-yj-master">{esc(master)}</b>'
            f'<em>{esc(pillar)}</em></div>'
            f'<div class="bz-yj-gj"><i>格局</i><b>{esc(gj_name)}</b>'
            f'{f"<span>{esc(gj_note)}</span>" if gj_note else ""}</div>'
            f'{score_html}</div>'
            f'<div class="bz-yj-grid">'
            f'<section class="bz-yj-sec bz-yj-sec-time"><h4><i></i>时地档案</h4>'
            f'<div class="bz-yj-tiles">{"".join(tiles)}</div></section>'
            f'<section class="bz-yj-sec bz-yj-sec-ws"><h4><i></i>旺衰三算</h4>'
            f'<div class="bz-yj-ws">{"".join(ws_html)}</div></section>'
            f'<section class="bz-yj-sec bz-yj-sec-xj"><h4><i></i>喜忌两说</h4>'
            f'<div class="bz-yj-xj">{ "".join(xj_html) }</div></section>'
            f'<section class="bz-yj-sec bz-yj-sec-qi"><h4><i></i>调候 · 起运</h4>'
            f'<div class="bz-yj-qi"><div class="bz-yj-qh"><i>调候</i><div>{qh_html}</div></div>'
            f'<div class="bz-yj-qy"><i>起运</i><div>{qy_html}</div></div></div></section>'
            f'</div></div>')
        replace(yj, new)


def _bz_v2_dy9(soup):
    for wrap in list(soup.select(".bz-dy9")):
        cards = []
        for i, r in enumerate(wrap.select(".bz-dy9-r"), 1):
            gz_el = r.select_one(".bz-dy9-gz")
            gz_html = inner(gz_el) if gz_el is not None else ""
            metas = [txt(s) for s in r.select(".bz-dy9-meta span")]
            age = metas[0] if len(metas) > 0 else ""
            year = metas[1] if len(metas) > 1 else ""
            ten = metas[2] if len(metas) > 2 else ""
            ds = metas[3] if len(metas) > 3 else ""
            j = r.select_one(".bz-dy9-j")
            jt = txt(j)
            jcls = ""
            if j is not None:
                jcls = " ".join(c for c in (j.get("class") or []) if c in ("ji", "xiong", "zhong"))
            cur = " current" if "current" in (r.get("class") or []) else ""
            cards.append(
                f'<article class="bz-dy9-card{cur} {jcls}">'
                f'<div class="bz-dy9-card-top"><span class="bz-dy9-no">{i:02d}</span>'
                f'<span class="bz-dy9-period">{esc(age)} 岁起 · {esc(year)}</span>'
                f'<em class="bz-dy9-j {jcls}">{esc(jt)}</em></div>'
                f'<div class="bz-dy9-hero"><span class="bz-dy9-gz">{gz_html}</span>'
                f'<div class="bz-dy9-sub"><span class="bz-dy9-ten">{esc(ten)}</span>'
                f'<span class="bz-dy9-stage">地势 · {esc(ds)}</span></div></div></article>')
        replace(wrap,
                f'<div class="bz-dy9"><div class="bz-dy9-bar"><b>大运九步</b>'
                f'<i>起运后每十年一步 · 高亮为当前大运</i></div>'
                f'<div class="bz-dy9-grid">{"".join(cards)}</div></div>')


def _bz_v2_votes(soup):
    for el in _bz_sec_blocks(soup, "1.5"):
        if el.name == "div" and "art-ledger" in (el.get("class") or []):
            cards = []
            for i, li in enumerate(el.select(".art-li"), 1):
                tone = "xiong" if "xiong" in (li.get("class") or []) else "ji"
                k = li.select_one(".art-li-k")
                v = li.select_one(".art-li-v")
                title = txt(k) if k is not None else ""
                body = inner(v) if v is not None else inner(li.select_one(".art-li-main"))
                if not title:
                    bt = strip_tags(body)
                    title = re.split(r"[（(。]", bt)[0].strip() or "一票"
                cards.append(
                    f'<article class="bz-vote {tone}"><span class="bz-vote-seal">票</span>'
                    f'<div class="bz-vote-body"><span class="bz-vote-no">{i:02d}</span>'
                    f'<b>{esc(title)}</b><p>{body}</p></div></article>')
            if cards:
                replace(el, f'<div class="bz-votes">{"".join(cards)}</div>')


def _bz_v2_geju(soup):
    for i, gj in enumerate(soup.select(".bz-geju .bz-gj"), 1):
        h = gj.find("header")
        title = inner(h.find("b")) if h is not None and h.find("b") is not None else ""
        lead = gj.select_one(".bz-gj-lead")
        seal = ""
        lead_rest = inner(lead) if lead is not None else ""
        if lead is not None:
            first_b = lead.find("b")
            first_text = ""
            for ch in lead.contents:
                if getattr(ch, "name", None) == "b":
                    break
                t = strip_tags(str(ch)).strip()
                if t:
                    first_text += t
            if first_text:
                seal = first_text.strip("—－–-，。；; ")
                parts = []
                skipped = False
                for ch in lead.contents:
                    if not skipped and getattr(ch, "name", None) is None and strip_tags(str(ch)).strip():
                        skipped = True
                        continue
                    parts.append(str(ch))
                lead_rest = "".join(parts).lstrip("—－–-，。；; ")
            elif first_b is not None:
                fb_txt = strip_tags(inner(first_b)).strip()
                if len(fb_txt) <= 5:
                    seal = fb_txt
                    parts, seen = [], False
                    for ch in lead.contents:
                        if not seen and ch is first_b:
                            seen = True
                            continue
                        parts.append(str(ch))
                    lead_rest = "".join(parts).lstrip("—－–-，。；; ")
        why = gj.select_one(".bz-gj-why")
        why_html = inner(why) if why is not None else ""
        why_html = re.sub(r"^\s*<i>.*?</i>\s*", "", why_html, flags=re.S)
        take = " take" if "take" in (gj.get("class") or []) else ""
        replace(gj,
                f'<article class="bz-gj{take}"><header><span class="bz-gj-no">{i:02d}</span>'
                f'<b>{title}</b></header>'
                f'<div class="bz-gj-core"><div class="bz-gj-seal"><b>{esc(seal)}</b></div>'
                f'<p class="bz-gj-lead">{lead_rest}</p></div>'
                f'<p class="bz-gj-why"><i>依据</i>{why_html}</p></article>')


def _bz_v2_why(soup):
    for w in list(soup.select("div.why")):
        b = w.find("b")
        p = w.find("p")
        title = inner(b) if b is not None else ""
        body = inner(p) if p is not None else ""
        replace(w,
                f'<aside class="why bz-why"><span class="bz-why-mark">辨</span>'
                f'<div class="bz-why-body"><b>{title}</b><p>{body}</p></div></aside>')


def _bz_v2_fasi(soup):
    for el in _bz_sec_blocks(soup, "5.1"):
        if el.name == "div" and (el.select_one(".at-dossier") is not None):
            cards = []
            for i, d in enumerate(el.select(".at-dossier"), 1):
                hd = d.find("header")
                name = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
                fields = {}
                for f in d.select(".at-f"):
                    fields[txt(f.find("i"))] = inner(f.find("span")) if f.find("span") is not None else ""
                proc = fields.get("推导过程", "")
                take = fields.get("取什么", "")
                force = ""
                for k, v in fields.items():
                    if "力" in k:
                        force = strip_tags(v).strip()
                fm = re.search(r"\d+(?:\.\d+)?", force)
                pct = min(100, float(fm.group(0)) * 10) if fm else None
                force_html = (f'<em class="bz-fs-force"><b>{esc(force)}</b><i>/10 力</i></em>'
                              if force else "")
                meter = (f'<div class="bz-fs-meter"><i style="width:{pct:.0f}%"></i></div>'
                         if pct is not None else "")
                cards.append(
                    f'<article class="bz-fs"><header><span class="bz-fs-no">{i:02d}</span>'
                    f'<b>{esc(name)}</b>{force_html}</header>{meter}'
                    f'<div class="bz-fs-main">{proc}</div>'
                    f'<p class="bz-fs-res"><i>取</i>{take}</p></article>')
            if cards:
                replace(el, f'<div class="bz-fasi">{"".join(cards)}</div>')
        if el.name == "div" and "art-compare" in (el.get("class") or []):
            items = el.select(".art-cmp")
            cards = []
            for it in items:
                hd = it.find("header")
                title = inner(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
                tag = txt(hd.find("em")) if hd is not None and hd.find("em") is not None else ""
                body = inner(it.select_one(".art-cmp-v")) if it.select_one(".art-cmp-v") is not None else ""
                take = " take" if "take" in (it.get("class") or []) else ""
                cards.append(
                    f'<article class="bz-clash-item{take}"><header>'
                    f'<span class="bz-clash-stamp">{esc(tag)}</span><b>{title}</b></header>'
                    f'<div class="bz-clash-body">{body}</div></article>')
            if cards:
                replace(el,
                        f'<div class="bz-clash"><div class="bz-clash-head">'
                        f'<b>两说对撞</b><i>冲突并列 · 不择一冒充定论</i></div>'
                        f'<div class="bz-clash-grid">{"".join(cards)}</div></div>')
    for i, fs in enumerate(soup.select(".bz-fasi .bz-fs"), 1):
        h = fs.find("header")
        if h is not None and h.select_one(".bz-fs-no") is None:
            h.insert(0, BeautifulSoup(f'<span class="bz-fs-no">{i:02d}</span>', "html.parser").find())


def _bz_v2_six(soup):
    for zw in list(soup.select(".zw-six")):
        cards = []
        for c in zw.select(".zsx-card"):
            no = txt(c.select_one(".zsx-no")) or ""
            dim = txt(c.select_one(".zsx-dim"))
            main = inner(c.select_one(".zsx-main")) if c.select_one(".zsx-main") is not None else ""
            evi = inner(c.select_one(".zsx-evi")) if c.select_one(".zsx-evi") is not None else ""
            cards.append(
                f'<article class="bz-sx"><div class="bz-sx-side">'
                f'<span class="bz-sx-no">{esc(no)}</span><b class="bz-sx-dim">{esc(dim)}</b></div>'
                f'<div class="bz-sx-main"><p>{main}</p>'
                f'<span class="bz-sx-evi">{evi}</span></div></article>')
        if cards:
            replace(zw, f'<div class="bz-six">{"".join(cards)}</div>')


def _bz_v2_combos(soup):
    for wrap in list(soup.select(".bz-combos")):
        cards = wrap.select(".bz-cb")
        pos, neg = [], []
        for c in cards:
            (neg if "off" in (c.get("class") or []) else pos).append(c)
        def grp(title, cls, arr):
            if not arr:
                return ""
            return (f'<section class="bz-cb-group {cls}"><header><b>{title}</b>'
                    f'<em>{len(arr)} 条</em></header>'
                    f'<div class="bz-cb-grid">{"".join(str(x) for x in arr)}</div></section>')
        replace(wrap,
                f'<div class="bz-combos">'
                f'{grp("成立 / 弱成", "pos", pos)}{grp("不成立", "neg", neg)}</div>')


def _bz_v2_life(soup):
    for wrap in list(soup.select(".bz-dayun")):
        if not wrap.select(".bz-dy.phase"):
            continue
        cards = []
        for i, d in enumerate(wrap.select(".bz-dy.phase"), 1):
            no = txt(d.select_one(".bz-dy-no")) or f"{i:02d}"
            age = txt(d.select_one(".bz-dy-age"))
            stage = txt(d.select_one(".bz-dy-stage"))
            name_el = d.select_one(".bz-dy-name")
            name = inner(name_el) if name_el is not None else ""
            judge = ""
            metas = []
            for sp in d.select(".bz-dy-meta span"):
                k = txt(sp.find("i"))
                v = inner(sp)
                v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S)
                if "判读" in k or k.strip() == "断":
                    judge = v
                else:
                    metas.append(f'<span><i>{esc(k)}</i>{v}</span>')
            cur = " current" if "current" in (d.get("class") or []) else ""
            cards.append(
                f'<article class="bz-dy phase{cur}">'
                f'<div class="bz-dy-rail"><span class="bz-dy-no">{esc(no)}</span><i></i></div>'
                f'<div class="bz-dy-body"><div class="bz-dy-top">'
                f'<span class="bz-dy-stage">{esc(stage)}</span>'
                f'<span class="bz-dy-age">{esc(age)}</span></div>'
                f'<div class="bz-dy-main"><b class="bz-dy-name">{name}</b>'
                f'<div class="bz-dy-meta">{"".join(metas)}</div></div>'
                f'{f"<p class=bz-dy-judge>{judge}</p>" if judge else ""}</div></article>')
        replace(wrap, f'<div class="bz-dayun bz-life">{"".join(cards)}</div>')


def _bz_v2_retro(soup):
    for wrap in list(soup.select(".bz-retro")):
        rows = []
        for rt in wrap.select(".bz-rt"):
            wh = rt.select_one(".bz-rt-when")
            h = rt.find("header")
            year = age = ""
            if wh is not None:
                yb = wh.find("b")
                ya = wh.find("span")
                year = txt(yb) if yb is not None else ""
                age = txt(ya) if ya is not None else ""
            elif h is not None:
                year = txt(h.find("b")) if h.find("b") is not None else ""
                age = txt(h.find("em")) if h.find("em") is not None else ""
            sb = rt.select_one(".bz-rt-score > b") or rt.select_one(".bz-rt-head > b")
            score = txt(sb)
            dir_el = rt.select_one(".bz-rt-dir")
            direc = txt(dir_el)
            dcls = "xiong" if "xiong" in (dir_el.get("class") if dir_el is not None else []) else (
                "ji" if "ji" in (dir_el.get("class") if dir_el is not None else []) else "")
            p = rt.find("p")
            p_html = inner(p) if p is not None else ""
            m = re.search(r"\d+(?:\.\d+)?", score)
            pct = min(100, float(m.group(0))) if m else 0
            rows.append(
                f'<article class="bz-rt bz-rt-row {dcls}">'
                f'<div class="bz-rt-when"><b>{esc(year)}</b><span>{esc(age)}</span></div>'
                f'<div class="bz-rt-axis"><i></i></div>'
                f'<div class="bz-rt-what"><div class="bz-rt-head"><b>{esc(score)}</b><em>异动分</em>'
                f'<div class="bz-rt-bar"><i style="width:{pct:.0f}%"></i></div>'
                f'<em class="bz-rt-dir {dcls}">{esc(direc)}</em></div>'
                f'<p>{p_html}</p></div></article>')
        if rows:
            replace(wrap, f'<div class="bz-retro">{"".join(rows)}</div>')


def _bz_v2_future(soup):
    for g in soup.select(".bz-future .bz-fu-grid"):
        for col in g.select(".bz-fu-col"):
            per = col.select_one(".bz-fu-period")
            if per is not None and "换" in txt(per) and col.select_one(".bz-fu-flag") is None:
                if "switch" not in (col.get("class") or []):
                    col["class"] = (col.get("class") or []) + ["switch"]
                de = BeautifulSoup('<em class="bz-fu-flag">换运</em>', "html.parser").find()
                per.insert_after(de)


def _bz_v2_lucky(soup):
    for wrap in list(soup.select(".bz-lucky")):
        cards = []
        for lk in wrap.select(".bz-lk"):
            no = txt(lk.select_one(".bz-lk-no"))
            k = txt(lk.select_one(".bz-lk-k"))
            main = inner(lk.select_one(".bz-lk-main")) if lk.select_one(".bz-lk-main") is not None else ""
            why_el = lk.select_one(".bz-lk-why")
            why = inner(why_el) if why_el is not None else ""
            why = re.sub(r"^\s*<i>[^<]*</i>\s*", "", why, flags=re.S)
            glyph = k[-1] if k else "行"
            cards.append(
                f'<article class="bz-lk"><span class="bz-lk-glyph">{esc(glyph)}</span>'
                f'<header><span class="bz-lk-no">{esc(no)}</span>'
                f'<b class="bz-lk-k">{esc(k)}</b></header>'
                f'<p class="bz-lk-main">{main}</p>'
                f'{f"<p class=bz-lk-why><i>据</i>{why}</p>" if why else ""}</article>')
        replace(wrap,
                f'<div class="bz-lucky"><div class="bz-lk-head">'
                f'<span class="bz-lk-seal">趋</span><div><b>趋吉七件套</b>'
                f'<em>顺用神之势 · 落到可执行动作</em></div></div>'
                f'<div class="bz-lk-grid">{"".join(cards)}</div></div>')


def _bz_v2_avoid(soup):
    for wrap in list(soup.select(".bz-avoid")):
        avs = wrap.select(".bz-av")
        if not avs:
            continue
        tiles = []
        for av in avs:
            no = txt(av.select_one(".bz-av-no"))
            p = av.select_one(".bz-av-b p")
            p_html = inner(p) if p is not None else ""
            tiles.append(
                f'<article class="bz-av"><span class="bz-av-no">{esc(no)}</span>'
                f'<div class="bz-av-b"><p>{p_html}</p></div></article>')
        mid = len(tiles) // 2
        left = "".join(tiles[:mid])
        right = "".join(tiles[mid:])
        hub = ('<div class="bz-av-hub"><span class="bz-av-seal">避</span>'
               '<b>避凶</b><em>四条，都对应具体结构</em></div>')
        replace(wrap,
                f'<div class="bz-avoid"><div class="bz-av-rail">'
                f'<div class="bz-av-col">{left}</div>{hub}'
                f'<div class="bz-av-col">{right}</div></div></div>')


def _bz_v2_marginals(soup):
    for num, mark in (("1.5", "辨"), ("1.7", "候")):
        for el in list(_bz_sec_blocks(soup, num)):
            cls = el.get("class") or []
            if el.name == "p" and "point" not in cls and ("source-p" in cls or not cls):
                html = inner(el)
                if html.strip():
                    replace(el, f'<aside class="bz-marginal"><span class="bz-marginal-mark">{mark}</span>'
                                f'<div>{html}</div></aside>')


def _bz_redesign_v2(soup):
    _bz_v2_yuanju(soup)
    _bz_v2_dy9(soup)
    _bz_v2_votes(soup)
    _bz_v2_geju(soup)
    _bz_v2_why(soup)
    _bz_v2_fasi(soup)
    _bz_v2_six(soup)
    _bz_v2_combos(soup)
    _bz_v2_life(soup)
    _bz_v2_retro(soup)
    _bz_v2_future(soup)
    _bz_v2_lucky(soup)
    _bz_v2_avoid(soup)
    _bz_v2_marginals(soup)
    _bz_redesign_v3(soup)
    _bz_redesign_v4(soup)
    _bz_redesign_v5(soup)
    _bz_redesign_v6(soup)
    _bz_redesign_v7(soup)




def _bz_v3_six(soup):
    dims = {"性格", "事业", "财运", "感情", "身心", "阶段"}
    for kv in list(soup.select(".tb-kv")):
        items = kv.select(".tb-kv-item")
        labels = [txt(it.find("i")) for it in items]
        if len(items) >= 6 and sum(1 for x in labels if x in dims) >= 5:
            cards = []
            for j, it in enumerate(items, 1):
                lab = txt(it.find("i"))
                bel = it.find("b")
                raw = inner(bel) if bel is not None else ""
                parts = re.split(r"\s*——\s*|\s*—\s*|\s*--\s*", raw, maxsplit=1)
                main = parts[0] if parts else raw
                evi = parts[1] if len(parts) > 1 else ""
                cards.append(
                    f'<article class="bz-sx"><div class="bz-sx-side">'
                    f'<span class="bz-sx-no">{j:02d}</span>'
                    f'<b class="bz-sx-dim">{esc(lab)}</b></div>'
                    f'<div class="bz-sx-main"><p>{main}</p>'
                    f'{f"<span class=bz-sx-evi>{evi}</span>" if evi else ""}'
                    f'</div></article>')
            replace(kv, f'<div class="bz-six">{"".join(cards)}</div>')


def _bz_v3_votes_ul(soup):
    for el in list(_bz_sec_blocks(soup, "1.5")):
        if el.name != "ul":
            continue
        lis = el.find_all("li", recursive=False)
        if len(lis) < 2:
            continue
        cards = []
        for i, li in enumerate(lis, 1):
            body = inner(li)
            bt = strip_tags(inner(li))
            if "——" in bt:
                title = bt.split("——", 1)[0].strip()
            elif "（" in bt:
                title = bt.split("（", 1)[0].strip()
            else:
                title = bt.split("。", 1)[0].strip()
            title = title[:36] or "一票"
            stripped = body.lstrip()
            for pref in (esc(title), title):
                if stripped.startswith(pref):
                    body = stripped[len(pref):].lstrip("——－-，。；; ")
                    break
            tone = "xiong" if i == 1 else "ji"
            cards.append(
                f'<article class="bz-vote {tone}"><span class="bz-vote-seal">票</span>'
                f'<div class="bz-vote-body"><span class="bz-vote-no">{i:02d}</span>'
                f'<b>{esc(title)}</b><p>{body}</p></div></article>')
        replace(el, f'<div class="bz-votes">{"".join(cards)}</div>')


def _bz_v3_fasi_rec(soup):
    for el in list(_bz_sec_blocks(soup, "5.1")):
        if el.name == "div" and el.select_one(".rec") is not None:
            cards = []
            for i, rec in enumerate(el.select(".rec"), 1):
                hd = rec.find("header")
                name = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
                fields = {}
                for f in rec.select(".rec-f"):
                    fields[txt(f.find("i"))] = inner(f.find("span")) if f.find("span") is not None else ""
                proc = fields.get("推导过程", "")
                take = fields.get("取什么", "")
                force = ""
                for k, v in fields.items():
                    if "力" in k:
                        force = strip_tags(v).strip()
                fm = re.search(r"\d+(?:\.\d+)?", force)
                pct = min(100, float(fm.group(0)) * 10) if fm else None
                force_html = (f'<em class="bz-fs-force"><b>{esc(force)}</b><i>/10 力</i></em>'
                              if force else "")
                meter = (f'<div class="bz-fs-meter"><i style="width:{pct:.0f}%"></i></div>'
                         if pct is not None else "")
                cards.append(
                    f'<article class="bz-fs"><header><span class="bz-fs-no">{i:02d}</span>'
                    f'<b>{esc(name)}</b>{force_html}</header>{meter}'
                    f'<div class="bz-fs-main">{proc}</div>'
                    f'<p class="bz-fs-res"><i>取</i>{take}</p></article>')
            if cards:
                replace(el, f'<div class="bz-fasi">{"".join(cards)}</div>')
        if el.name == "ul":
            lis = el.find_all("li", recursive=False)
            if len(lis) < 2:
                continue
            cards = []
            for i, li in enumerate(lis, 1):
                b = li.find("b")
                title = inner(b) if b is not None else ""
                parts, skipped = [], False
                for ch in li.contents:
                    if not skipped and b is not None and ch is b:
                        skipped = True
                        continue
                    parts.append(str(ch))
                body = "".join(parts).lstrip("。；; ，")
                if not title:
                    title = re.split(r"[。；;]", strip_tags(inner(li)))[0][:24]
                    body = inner(li)
                plain = strip_tags(inner(li))
                take = ("本报告取" in plain) or ("取主路径" in plain)
                tag = "取" if take else "说"
                cards.append(
                    f'<article class="bz-clash-item{" take" if take else ""}">'
                    f'<header><span class="bz-clash-stamp">{tag}</span><b>{title}</b></header>'
                    f'<div class="bz-clash-body">{body}</div></article>')
            prev = el.find_previous_sibling()
            if prev is not None and prev.name == "p" and "grp-label" in (prev.get("class") or []):
                pv = prev.get_text(" ", strip=True)
                if any(k in pv for k in ("冲突", "两处", "必须")):
                    prev.decompose()
            replace(el,
                    f'<div class="bz-clash"><div class="bz-clash-head">'
                    f'<b>两说对撞</b><i>冲突并列 · 不择一冒充定论</i></div>'
                    f'<div class="bz-clash-grid">{"".join(cards)}</div></div>')


def _bz_redesign_v3(soup):
    _bz_v3_six(soup)
    _bz_v3_votes_ul(soup)
    _bz_v3_fasi_rec(soup)




# ---------------- 06 八字：设计层 v4（对齐紫微金标的字号/边框/版式密度） ----------------

def _bz_v4_fix_geju(soup):
    for gj in soup.select(".bz-geju .bz-gj"):
        h = gj.find("header")
        title = txt(h.find("b")) if h is not None and h.find("b") is not None else ""
        seal_el = gj.select_one(".bz-gj-seal b")
        lead = gj.select_one(".bz-gj-lead")
        seal_html = inner(seal_el) if seal_el is not None else ""
        seal_txt = strip_tags(seal_html).strip()
        lead_html = inner(lead) if lead is not None else ""
        combined = False
        if seal_el is not None and (len(seal_txt) > 6 or not strip_tags(lead_html).strip()):
            full_html = f'<b>{seal_html}</b>{lead_html}' if seal_html else lead_html
            combined = True
        else:
            full_html = lead_html
        plain = (seal_txt + " " + strip_tags(full_html)).strip()
        if "不采" in title or "不采" in plain[:12]:
            short = "不采"
        elif "不成立" in plain[:24]:
            short = "未立"
        elif "没有定论" in plain or "未定义" in plain:
            short = "未定"
        elif "成格" in plain[:12]:
            short = "成格"
        elif "成立" in plain[:12]:
            short = "成立"
        elif "半真" in plain:
            short = "半真"
        else:
            short = "格"
        if seal_el is not None:
            seal_el.clear()
            seal_el.append(short)
        if combined and lead is not None:
            lead.clear()
            frag = BeautifulSoup(full_html, "html.parser")
            for ch in list(frag.contents):
                lead.append(ch)


def _bz_v4_score(soup):
    for fact in list(soup.select(".bz-fact.score")):
        if fact.select_one(".bz-score-hero"):
            continue
        num_el = fact.select_one(".bz-score-num")
        den_el = fact.select_one(".bz-score-den")
        if num_el is not None:
            num = txt(num_el)
            den = txt(den_el).lstrip("/") if den_el is not None else "100"
        else:
            raw = txt(fact)
            m = re.search(r"(\d+)\s*/\s*(\d+)", raw)
            if not m:
                continue
            num, den = m.group(1), m.group(2)
        tier_el = fact.select_one(".bz-score-tier")
        em_el = fact.find("em")
        if tier_el is not None:
            tier = inner(tier_el)
            note = inner(em_el) if em_el is not None else ""
        elif em_el is not None:
            tier = inner(em_el)
            note = ""
        else:
            tier, note = "", ""
        tier_txt = strip_tags(tier).strip()
        parts = re.findall(r"([\u4e00-\u9fff]{2,6})\s*(\d+)", tier_txt)
        parts = [(k, int(v)) for k, v in parts if v]
        if parts:
            total = sum(v for _, v in parts) or 1
            stack = "".join(
                f'<span class="s{(i % 3) + 1}" style="flex:{v}"></span>'
                for i, (_, v) in enumerate(parts))
            keys = "".join(
                f'<span><i class="k{(i % 3) + 1}"></i>{esc(k)}<b>{v}</b></span>'
                for i, (k, v) in enumerate(parts))
            stack_html = (f'<div class="bz-score-stack">{stack}</div>'
                          f'<div class="bz-score-keys">{keys}</div>')
        else:
            try:
                pct = max(0, min(100, int(num) * 100 / (int(den) or 100)))
            except Exception:
                pct = 0
            stack_html = (f'<div class="bz-score-stack"><span class="s1" '
                          f'style="flex:{pct:.0f}"></span></div>')
        note_html = (f'<p class="bz-score-note">{note}</p>' if note.strip() else "")
        lp = txt(fact.find("i")) or "综合评分"
        html = (f'<div class="bz-fact score"><div class="bz-score-hero">'
                f'<i>{esc(lp)}</i><b><span class="bz-score-num">{esc(num)}</span>'
                f'<span class="bz-score-den">/{esc(den)}</span></b>'
                f'{f"<span class=bz-score-tier>{tier}</span>" if tier_txt else ""}'
                f'</div>{stack_html}{note_html}</div>')
        replace(fact, html)


def _bz_v4_grade(soup):
    for sb in list(soup.select(".sb-list")):
        cards = []
        for row in sb.select(".sb-row"):
            name = txt(row.select_one(".sb-name"))
            num_txt = txt(row.select_one(".sb-num"))
            m = re.match(r"\s*([\d.]+)\s*/\s*([\d.]+)", num_txt)
            if m:
                score, den = m.group(1), m.group(2)
                try:
                    pct = max(0, min(100, float(score) / float(den) * 100))
                except Exception:
                    pct = 0
            else:
                score, den, pct = num_txt, "", 0
            p = row.find("p")
            p_html = inner(p) if p is not None else ""
            fill = row.select_one(".sb-fill")
            if fill is not None and fill.get("style"):
                fm = re.search(r"width:\s*([\d.]+)%", fill.get("style"))
                if fm:
                    pct = float(fm.group(1))
            cards.append(
                f'<article class="bz-sb"><header>'
                f'<span class="bz-sb-name">{esc(name)}</span>'
                f'<span class="bz-sb-num">{esc(score)}'
                f'{f"<em>/{esc(den)}</em>" if den else ""}</span></header>'
                f'<div class="bz-sb-track"><i style="width:{pct:.1f}%"></i></div>'
                f'<p>{p_html}</p></article>')
        if cards:
            replace(sb, f'<div class="bz-sb-grid">{"".join(cards)}</div>')


def _bz_v4_lucky(soup):
    areas = ["1/1", "1/2", "1/3", "2/3", "3/3", "3/2", "3/1"]
    for wrap in list(soup.select(".bz-lucky")):
        old_head = wrap.select_one(".bz-lk-head")
        relay = ""
        if old_head is not None:
            em = old_head.find("em")
            relay = txt(em) if em is not None else ""
        tiles = []
        for i, lk in enumerate(wrap.select(".bz-lk")):
            no = txt(lk.select_one(".bz-lk-no")) or f"{i + 1:02d}"
            k = txt(lk.select_one(".bz-lk-k"))
            main = inner(lk.select_one(".bz-lk-main")) if lk.select_one(".bz-lk-main") is not None else ""
            why_el = lk.select_one(".bz-lk-why")
            why = inner(why_el) if why_el is not None else ""
            why = re.sub(r"^\s*<i>[^<]*</i>\s*", "", why, flags=re.S).strip()
            area = areas[i] if i < len(areas) else "auto"
            why_html = f'<p class="bz-lk-why">{why}</p>' if why else ""
            tiles.append(
                f'<article class="bz-lk" style="grid-area:{area}">'
                f'<div class="bz-lk-head"><span class="bz-lk-no">{esc(no)}</span>'
                f'<b class="bz-lk-k">{esc(k)}</b></div>'
                f'<div class="bz-lk-main">{main}</div>{why_html}</article>')
        if not tiles:
            continue
        relay_html = ('<div class="bz-lk-relay"><span>取象原则</span>'
                      f'<p>{esc(relay)}</p></div>') if relay else (
                      '<div class="bz-lk-relay"><span>取象原则</span>'
                      '<p>顺用神之势 · 落到可执行动作</p></div>')
        hub = ('<div class="bz-lk-hub"><span class="bz-lk-seal">趋</span>'
               '<b>趋吉七件套</b><em>行动图版</em></div>')
        replace(wrap,
                f'<div class="bz-lucky">{"".join(tiles)}{hub}{relay_html}</div>')


def _bz_v4_avoid(soup):
    for wrap in list(soup.select(".bz-avoid")):
        avs = wrap.select(".bz-av")
        if not avs:
            continue
        tiles = []
        for i, av in enumerate(avs, 1):
            no = txt(av.select_one(".bz-av-no")) or f"{i:02d}"
            p = av.select_one(".bz-av-b p")
            title = ""
            body = ""
            if p is not None:
                b = p.find("b")
                if b is not None:
                    title = inner(b)
                parts, skipped = [], False
                for ch in p.contents:
                    if not skipped and b is not None and ch is b:
                        skipped = True
                        continue
                    parts.append(str(ch))
                body = "".join(parts).lstrip("（(）)——-，。；; ")
                if not title:
                    bt = strip_tags(inner(p))
                    title = re.split(r"[（(。]", bt)[0].strip()
                    body = inner(p)
            tiles.append(
                f'<article class="bz-av"><div class="bz-av-head">'
                f'<span class="bz-av-no">{esc(no)}</span>'
                f'<h5 class="bz-av-title">{esc(strip_tags(title))}</h5></div>'
                f'<div class="bz-av-b">{body}</div></article>')
        mid = len(tiles) // 2
        left = "".join(tiles[:mid])
        right = "".join(tiles[mid:])
        hub = ('<div class="bz-av-hub"><span class="bz-av-seal">避</span>'
               '<b>避凶</b><em>四条，都对应具体结构</em></div>')
        replace(wrap,
                f'<div class="bz-avoid"><div class="bz-av-rail">'
                f'<div class="bz-av-col">{left}</div>{hub}'
                f'<div class="bz-av-col">{right}</div></div></div>')


def _bz_redesign_v4(soup):
    _bz_v4_fix_geju(soup)
    _bz_v4_score(soup)
    _bz_v4_grade(soup)
    _bz_v4_lucky(soup)
    _bz_v4_avoid(soup)




# ---------------- 06 八字：设计层 v5（收敛字号 + 对齐紫微版式） ----------------

def _bz_v5_retro(soup):
    for wrap in list(soup.select(".bz-retro")):
        rows = []
        for rt in wrap.select(".bz-rt"):
            wh = rt.select_one(".bz-rt-when")
            h = rt.find("header")
            year = age = ""
            if wh is not None:
                yb = wh.find("b")
                ya = wh.find("span")
                year = txt(yb) if yb is not None else ""
                age = txt(ya) if ya is not None else ""
            elif h is not None:
                year = txt(h.find("b")) if h.find("b") is not None else ""
                age = txt(h.find("em")) if h.find("em") is not None else ""
            sb = rt.select_one(".bz-rt-score > b") or rt.select_one(".bz-rt-head > b")
            score = txt(sb)
            dir_el = rt.select_one(".bz-rt-dir")
            direc = txt(dir_el) if dir_el is not None else ""
            dcls = "xiong" if "xiong" in (dir_el.get("class") if dir_el is not None else []) else (
                "ji" if "ji" in (dir_el.get("class") if dir_el is not None else []) else "")
            p = rt.find("p")
            p_html = inner(p) if p is not None else ""
            short = strip_tags(p_html).split("、")[0].strip() or "前事"
            rows.append(
                f'<div class="zwr {dcls}">'
                f'<div class="zwr-when"><b>{esc(year)}</b><span>{esc(age)}</span></div>'
                f'<div class="zwr-dot"><i></i></div>'
                f'<div class="zwr-what"><h5>{esc(short)}<em>反推验证</em></h5>'
                f'<div class="zwr-signal">异动分 <b>{esc(score)}</b> · 方向 {esc(direc)}</div>'
                f'<p class="zwr-note">{p_html}</p></div></div>')
        if rows:
            replace(wrap, f'<div class="bz-retro zw-retro">{"".join(rows)}</div>')


def _bz_v5_future(soup):
    for wrap in list(soup.select(".bz-future")):
        cols = []
        for col in wrap.select(".bz-fu-col"):
            yr = col.select_one(".bz-fu-year")
            year = txt(yr.find("b")) if yr is not None and yr.find("b") is not None else ""
            gz = txt(yr.find("span")) if yr is not None and yr.find("span") is not None else ""
            per = txt(col.select_one(".bz-fu-period"))
            note_el = col.select_one(".bz-fu-note")
            note_html = inner(note_el) if note_el is not None else ""
            sw = " switch" if "switch" in (col.get("class") or []) else ""
            cols.append(
                f'<article class="zwf-col{sw}"><div class="zwf-year"><b>{esc(year)}</b>'
                f'<span>{esc(gz)}</span></div><em class="zwf-palace">{esc(per)}</em>'
                f'<p><span class="zwf-m"><i>观察点</i>{note_html}</span></p></article>')
        if cols:
            replace(wrap,
                    f'<div class="bz-future zw-future"><div class="zwf-grid">'
                    f'{"".join(cols)}</div></div>')


def _bz_v5_years(soup):
    for wrap in list(soup.select(".bz-years")):
        rows = []
        for card in wrap.select(".bz-year"):
            cur = " current" if "current" in (card.get("class") or []) else ""
            h = card.find("header")
            no = txt(h.find(class_="bz-year-no")) if h is not None and h.find(class_="bz-year-no") is not None else ""
            year = txt(h.find("b")) if h is not None and h.find("b") is not None else ""
            gz = txt(h.find("em")) if h is not None and h.find("em") is not None else ""
            tags = inner(card.select_one(".bz-year-tags")) if card.select_one(".bz-year-tags") is not None else ""
            rel = inner(card.select_one(".bz-year-rel")) if card.select_one(".bz-year-rel") is not None else ""
            p = card.find("p")
            p_html = inner(p) if p is not None else ""
            rows.append(
                f'<article class="bz-year-row{cur}">'
                f'<div class="bz-yr-side"><span class="bz-year-no">{esc(no)}</span>'
                f'<b class="bz-yr-year">{esc(year)}</b><em class="bz-yr-gz">{esc(gz)}</em>'
                f'<div class="bz-year-tags">{tags}</div></div>'
                f'<div class="bz-yr-main"><div class="bz-year-rel">{rel}</div>'
                f'<p>{p_html}</p></div></article>')
        if rows:
            replace(wrap, f'<div class="bz-years">{"".join(rows)}</div>')


def _bz_redesign_v5(soup):
    _bz_v5_retro(soup)
    _bz_v5_future(soup)
    _bz_v5_years(soup)




def _bz_v6_fasi(soup):
    for wrap in list(soup.select(".bz-fasi")):
        if wrap.select_one(".bz-fsi-head"):
            continue
        rows = []
        for i, fs in enumerate(wrap.select(".bz-fs"), 1):
            h = fs.find("header")
            name = txt(h.find("b")) if h is not None and h.find("b") is not None else ""
            f_el = fs.select_one(".bz-fs-force")
            f_html = inner(f_el) if f_el is not None else ""
            if not f_html:
                fm = re.search(r"\d+(?:\.\d+)?", txt(f_el) if f_el is not None else "")
                if fm:
                    f_html = f'<b>{fm.group(0)}</b><i>/10 力</i>'
            main = inner(fs.select_one(".bz-fs-main")) if fs.select_one(".bz-fs-main") is not None else ""
            res = inner(fs.select_one(".bz-fs-res")) if fs.select_one(".bz-fs-res") is not None else ""
            width = ""
            bar = fs.select_one(".bz-fs-meter i")
            if bar is not None and bar.get("style"):
                bm = re.search(r"width:\s*([\d.]+)%", bar.get("style"))
                if bm:
                    width = bm.group(1)
            if not width:
                fm = re.search(r"\d+(?:\.\d+)?", txt(f_el) if f_el is not None else "")
                width = f"{min(100, float(fm.group(0)) * 10):.0f}" if fm else "0"
            rows.append(
                f'<article class="bz-fs">'
                f'<span class="bz-fs-no">{i:02d}</span>'
                f'<b class="bz-fs-name">{esc(name)}</b>'
                f'<div class="bz-fs-gauge">{f"<em class=bz-fs-force>{f_html}</em>" if f_html else ""}'
                f'<div class="bz-fs-meter"><i style="width:{width}%"></i></div></div>'
                f'<div class="bz-fs-body"><div class="bz-fs-main">{main}</div>'
                f'<p class="bz-fs-res">{res}</p></div></article>')
        if rows:
            head = ('<div class="bz-fsi-head"><span>序</span><span>法</span>'
                    '<span>力度</span><span>推导与取神</span></div>')
            replace(wrap, f'<div class="bz-fasi">{head}{"".join(rows)}</div>')


def _bz_redesign_v6(soup):
    _bz_v6_fasi(soup)




def _bz_v7_dayun_to_dy9(soup):
    """把 1.8 大运八步（bz-dayun 非人生阶段版）统一成表丙 bz-dy9 的卡片排版。"""
    for wrap in list(soup.select(".bz-dayun:not(.bz-life)")):
        cards = []
        for i, d in enumerate(wrap.select(".bz-dy"), 1):
            no = txt(d.select_one(".bz-dy-no")) or f"{i:02d}"
            age = txt(d.select_one(".bz-dy-age"))
            year = txt(d.select_one(".bz-dy-year"))
            name = txt(d.select_one(".bz-dy-name"))
            gz_html = _bz_gz(name) if name else ""
            ten, stage = "", ""
            for sp in d.select(".bz-dy-meta span"):
                k = txt(sp.find("i"))
                v = inner(sp)
                v = re.sub(r"^\s*<i>.*?</i>\s*", "", v, flags=re.S).strip()
                if "十神" in k:
                    ten = v
                elif v:
                    stage = v
            cur = " current" if "current" in (d.get("class") or []) else ""
            period = f"{age} · {year} 起" if (age or year) else ""
            cards.append(
                f'<article class="bz-dy9-card{cur}">'
                f'<div class="bz-dy9-card-top"><span class="bz-dy9-no">{esc(no)}</span>'
                f'<span class="bz-dy9-period">{esc(period)}</span></div>'
                f'<div class="bz-dy9-hero"><span class="bz-dy9-gz">{gz_html}</span>'
                f'<div class="bz-dy9-sub">'
                f'{f"<span class=bz-dy9-ten>{ten}</span>" if ten else ""}'
                f'{f"<span class=bz-dy9-stage>地势 · {esc(stage)}</span>" if stage else ""}'
                f'</div></div></article>')
        if cards:
            replace(wrap,
                    f'<div class="bz-dy9"><div class="bz-dy9-bar"><b>大运八步</b>'
                    f'<i>起运后每十年一步 · 高亮为重点阶段</i></div>'
                    f'<div class="bz-dy9-grid">{"".join(cards)}</div></div>')


def _bz_redesign_v7(soup):
    _bz_v7_dayun_to_dy9(soup)


def _bz_redesign(soup):
    # 1.1 读法/符号 → 图例
    for el in list(_bz_sec_blocks(soup, "1.1")):
        if el.name == "div" and "def-list" in (el.get("class") or []):
            html = _bz_build_legend(el)
            if html:
                replace(el, html)
    # 1.2 五行计数/力量 → 五行力量图
    for el in list(_bz_sec_blocks(soup, "1.2")):
        if el.name == "div" and "def-list" in (el.get("class") or []):
            html = _bz_build_wuxing(el)
            if html:
                replace(el, html)
    # 1.5 旺衰两法 + 四维依据
    _bz_enhance_ws(soup)
    for el in list(_bz_sec_blocks(soup, "1.5")):
        if el.name == "div" and "def-list" in (el.get("class") or []):
            html = _bz_build_basis(el)
            if html:
                replace(el, html)
    # 1.4 刑冲合害
    _bz_enhance_rel(soup)
    # 1.6 / 5.5 / 5.4 补图鉴索引
    _bz_enhance_geju_gates_combos(soup)
    # 1.7 喜忌/评分
    _bz_enhance_xiji(soup)
    # 5.3 病药评级
    _bz_convert_bingyao(soup)
    # 5.2 五神
    _bz_convert_fives(soup)
    # 8.2 流年
    _bz_enhance_years(soup)
    _bz_convert_year_break(soup)
    # 8.3 前事
    _bz_convert_retro(soup)
    # 8.4 后事
    _bz_convert_future(soup)
    # 9.1 趋吉
    _bz_convert_lucky(soup)
    # 9.2 避凶
    _bz_convert_avoid(soup)
    # 引用块改为八字批注
    for bq in soup.select("blockquote.md-quote, blockquote.art-note-line"):
        cls = bq.get("class") or []
        if "bz-note" not in cls:
            bq["class"] = cls + ["bz-note"]
    # 去掉包在图鉴外的旧表壳
    for tb in list(soup.select("div.tb")):
        kids = [c for c in tb.children if getattr(c, "name", None)]
        if len(kids) == 1 and any(str(c).startswith("bz-") for c in (kids[0].get("class") or [])):
            tb.replace_with(kids[0])
    _bz_redesign_v2(soup)
    # 二次去旧表壳
    for tb in list(soup.select('div.tb')):
        kids = [c for c in tb.children if getattr(c, 'name', None)]
        if len(kids) == 1 and any(str(c).startswith('bz-') for c in (kids[0].get('class') or [])):
            tb.replace_with(kids[0])


# ---------------- 08 七政四余 ----------------

def _qz_planets(el, kind="seven"):
    recs = _rc_items(el)
    if not recs:
        return
    cards = []
    for key, fields in recs:
        name = strip_tags(key).strip()
        fm = [(strip_tags(k), v) for k, v in fields]
        def gv(*subs):
            for k, v in fm:
                if any(s in k for s in subs):
                    return v
            return ""
        pos = strip_tags(gv("宫位")).strip()
        branch = strip_tags(gv("地支")).strip()
        sudu = strip_tags(gv("宿度")).strip()
        wx = strip_tags(gv("五行")).strip()
        huang = gv("回归", "黄经")
        if "恒星" in " ".join(k for k, _ in fm):
            hx = gv("恒星")
            huang_html = (f'<span><i>黄经 · 回归</i><b>{esc(strip_tags(huang))}</b></span>'
                          f'<span><i>黄经 · 恒星</i><b>{esc(strip_tags(hx))}</b></span>')
        else:
            huang_html = f'<span><i>黄经</i><b>{esc(strip_tags(huang))}</b></span>'
        if kind == "seven":
            lv = strip_tags(gv("庙旺")).strip()
            lv_cls = "miao" if lv == "庙" else ("wang" if lv == "旺" else ("xian" if lv == "陷" else ""))
            lv_html = f'<em class="qz-lv {lv_cls}">{esc(lv or "—")}</em>' if lv else ""
            note_lab = "吉凶属性"
            note = gv("吉凶属性")
        else:
            lv_html = ""
            note_lab = "古义"
            note = gv("古义")
        cards.append(
            f'<article class="qz-planet"><header><b>{esc(name)}</b>{lv_html}</header>'
            f'<div class="qz-pos"><b>{esc(pos)}</b><em>{esc(branch)}</em></div>'
            f'<div class="qz-meta">{huang_html}'
            f'<span><i>宿度</i><b>{esc(sudu)}</b></span>'
            f'<span><i>五行</i><b>{esc(wx)}</b></span></div>'
            f'<p class="qz-note"><i>{note_lab}</i>{note}</p></article>')
    return cards


def _qizheng(soup):
    _run_terms(soup)
    # 1.2 七政落宫全表
    el = _sec(soup, "1.2", "tb-rcs")
    cards = _qz_planets(el, "seven")
    if cards:
        replace(el, f'<div class="qz-planets">{"".join(cards)}</div>')
    # 1.3 四余落宫全表
    el = _sec(soup, "1.3", "tb-rcs")
    cards = _qz_planets(el, "four")
    if cards:
        replace(el, f'<div class="qz-remainders">{"".join(cards)}</div>')
    # 1.4 相位全表
    el = _sec(soup, "1.4", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = []
        for key, fields in recs:
            kp = strip_tags(key).strip()
            m = re.match(r"^(.+?)\s+(\S+)$", kp)
            pair, asp = (m.group(1), m.group(2)) if m else (kp, "")
            angle = strip_tags(_fget(fields, "角度")).strip()
            tol = strip_tags(_fget(fields, "容许差")).strip()
            jixiong = strip_tags(_fget(fields, "吉凶")).strip()
            rel = _fget(fields, "落宫关系")
            read = _fget(fields, "判读")
            jcls = "ji" if "吉" in jixiong else ("xiong" if "凶" in jixiong else "")
            rows.append(
                f'<article class="qz-asp"><div class="qz-asp-h"><b>{esc(pair)}</b>'
                f'<em>{esc(asp)}</em></div>'
                f'<div class="qz-asp-x"><b>{esc(angle)}</b><span>容许差 {esc(tol)}</span></div>'
                f'<div class="qz-asp-b"><em class="qz-asp-j {jcls}">{esc(jixiong)}</em>'
                f'<span class="qz-asp-pal"><i>宫</i>{rel}</span>'
                f'<p class="qz-asp-read">{read}</p></div></article>')
        replace(el, f'<div class="qz-aspects">{"".join(rows)}</div>')
    # 1.5 十二宫 × 星曜 × 强弱
    el = _sec(soup, "1.5", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for idx, (key, fields) in enumerate(recs, 1):
            name = strip_tags(key).strip()
            branch = strip_tags(_fget(fields, "地支")).strip()
            stars = _fget(fields, "宫内星曜")
            zone_raw = strip_tags(_fget(fields, "强/弱")).strip()
            mz = re.match(r"^(强宫|弱宫|强|弱)(.*)$", zone_raw)
            zone = mz.group(1) if mz else zone_raw
            extra = mz.group(2).strip("（）() 　·") if mz else ""
            note = _fget(fields, "备注")
            if extra:
                note = f'{esc(extra)} · {note}'
            weak = "弱" in zone
            zcls = "weak" if weak else "strong"
            stars_plain = strip_tags(stars).strip()
            star_cls = " void" if "无星" in stars_plain else ""
            cards.append(
                f'<article class="qz-pal {zcls}"><div class="qz-pal-h">'
                f'<span class="qz-pal-i">{idx:02d}</span><b>{esc(name)}</b>'
                f'<em class="qz-pal-zone">{esc(zone)}</em></div>'
                f'<span class="qz-pal-branch">{esc(branch)}</span>'
                f'<div class="qz-pal-stars{star_cls}"><i>星曜</i>{stars}</div>'
                f'<p class="qz-pal-note"><i></i>{note}</p></article>')
        replace(el, f'<div class="qz-palaces">{"".join(cards)}</div>')
    # 1.6 星盘格局
    el = _sec(soup, "1.6", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            btxt = txt(badge) if badge else ""
            rows = []
            for sp in vd.select(".tb-rc-body span"):
                i = sp.find("i")
                rows.append((txt(i), field_val(sp)))
            is_ji = ("成立" in btxt and "不成立" not in btxt and "临界" not in btxt)
            cls = "ji" if is_ji else "mid"
            rh = "".join(f'<div class="qz-gj-row"><i>{esc(strip_tags(k))}</i>{v}</div>'
                         for k, v in rows)
            cards.append(
                f'<article class="qz-gj {cls}"><header><b>{esc(title)}</b>'
                f'<em class="qz-gj-stamp">{esc(btxt)}</em></header>{rh}</article>')
        if cards:
            replace(el, f'<div class="qz-geju">{"".join(cards)}</div>')
    # 5.1 七政逐个断强弱
    el = _sec(soup, "5.1", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            star = strip_tags(key).strip()
            rows = []
            total = ""
            for k, v in fields:
                kp = strip_tags(k).strip()
                if kp.startswith("综合") or "综合" in kp:
                    total = v
                    continue
                m = re.match(r"^([①②③④⑤])\s*(.*)$", kp)
                if m:
                    kk = m.group(2).strip()
                else:
                    kk = kp
                rows.append(f'<div class="qz-st-row"><i>{esc(kk)}</i><span>{v}</span></div>')
            tp = strip_tags(total).strip()
            tm = re.match(r"^([^：:]+?)[：:]\s*(.*)$", tp)
            if tm:
                verdict, body = tm.group(1).strip(), tm.group(2).strip()
            else:
                verdict, body = tp[:4], tp
            if re.search(r"最弱|弱", verdict) and "偏强" not in verdict:
                cls = "weak"
            elif re.search(r"强", verdict):
                cls = "strong"
            else:
                cls = ""
            sum_html = (f'<div class="qz-st-sum"><i>综合 · {esc(verdict)}</i>'
                        f'<b>{esc(body)}</b></div>') if total else ""
            cards.append(
                f'<article class="qz-st {cls}"><header><b>{esc(star)}</b>'
                f'<em class="qz-st-stamp">{esc(verdict)}</em></header>'
                f'{"".join(rows)}{sum_html}</article>')
        replace(el, f'<div class="qz-strength">{"".join(cards)}</div>')
    # 5.2 四余分述
    el = _sec(soup, "5.2", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            name = strip_tags(title).strip()
            pos = _fget(fields, "落宫")
            judge = _fget(fields, "断语")
            you = _fget(fields, "落到你")
            cards.append(
                f'<article class="qz-fc"><header><b>{esc(name)}</b><span>{esc(strip_tags(pos))}</span></header>'
                f'<p class="qz-fc-judge"><i>断语</i>{judge}</p>'
                f'<p class="qz-fc-you"><i>落到你</i>{you}</p></article>')
        replace(el, f'<div class="qz-four">{"".join(cards)}</div>')
    # 确定性标注 → zw-cross
    el = _sec(soup, "确定性标注", "tb-vds")
    if el is not None:
        rows = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            rows.append((title, inner(badge) if badge else "", txt(badge) if badge else "",
                         [(txt(sp.find("i")), field_val(sp)) for sp in vd.select(".tb-rc-body span")]))
        _render_zw_cross(el, rows)
    # 8.1 一生的限段
    el = _sec(soup, "8.1", "tb-rcs")
    if el is not None:
        cards = []
        for idx, rc in enumerate(el.select(".tb-rc"), 1):
            k_el = rc.find(class_="tb-rc-k")
            raw_k = inner(k_el) if k_el else ""
            title = strip_tags(raw_k).strip()
            fields = []
            body = rc.find(class_="tb-rc-body")
            if body:
                for sp in body.find_all("span", recursive=False):
                    fields.append((txt(sp.find("i")), field_val(sp)))
            age = strip_tags(_fget(fields, "年龄")).strip().replace("-", "–")
            pal = _fget(fields, "宫位")
            stars = _fget(fields, "宫内星")
            theme = _fget(fields, "主题")
            cur = ("<b" in raw_k) or ("当前" in strip_tags(theme))
            cards.append(
                f'<article class="qz-lm{" current" if cur else ""}"><div class="qz-lm-top">'
                f'<span>{esc(title)}</span><b>{esc(age)}</b></div>'
                f'<div class="qz-lm-pal">{pal}</div>'
                f'<div class="qz-lm-stars"><i>宫内星</i>{stars}</div>'
                f'<p>{theme}</p></article>')
        if cards:
            replace(el, f'<div class="qz-limits">{"".join(cards)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")


# ---------------- 09 金口诀 ----------------

def _jinkoujue(soup):
    _run_terms(soup)
    # 1.2 四位全量表 → 四位立盘
    el = _sec(soup, "1.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = []
        for idx, (key, fields) in enumerate(recs, 1):
            name = strip_tags(key).strip()
            content = _fget(fields, "内容")
            wx = strip_tags(_fget(fields, "五行")).strip()
            yy = strip_tags(_fget(fields, "阴阳")).strip()
            jx = strip_tags(_fget(fields, "吉凶")).strip()
            role = _fget(fields, "角色")
            role_plain = strip_tags(role).strip()
            why = _fget(fields, "主事")
            is_yong = "用" in role_plain or "主" in role_plain
            tags = []
            if wx:
                tags.append(f'<span>五行 · {esc(wx)}</span>')
            if yy:
                tags.append(f'<span>阴阳 · {esc(yy)}</span>')
            if jx and jx not in ("—", "-"):
                tags.append(f'<span>吉凶 · {esc(jx)}</span>')
            if role_plain:
                tags.append(f'<span class="role">角色 · {esc(role_plain)}</span>')
            rows.append(
                f'<article class="jk-row{" yong" if is_yong else ""}">'
                f'<div class="jk-row-name"><span class="jk-row-no">{idx:02d}</span>'
                f'<b>{esc(name)}</b></div>'
                f'<div class="jk-row-char">{content}</div>'
                f'<div class="jk-row-tags">{"".join(tags)}</div>'
                f'<div class="jk-row-why"><i>主事</i>{why}</div></article>')
        replace(el, f'<div class="jk-four">{"".join(rows)}</div>')
    # 1.3 五动三动
    el = _sec(soup, "1.3", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            trigger = txt(badge) if badge else ""
            fields = []
            for sp in vd.select(".tb-rc-body span"):
                fields.append((txt(sp.find("i")), field_val(sp)))
            benke = _fget(fields, "本课")
            main = _fget(fields, "主事")
            direc = _fget(fields, "对求财")
            neg = _fget(fields, "反例")
            bp = strip_tags(benke).strip()
            hit = ("命中" in bp) and ("未中" not in bp)
            cards.append(
                f'<article class="jk-dong{" hit" if hit else ""}"><header>'
                f'<b>{esc(title)}</b><em class="jk-dong-trigger">{esc(trigger)}</em>'
                f'<em class="jk-dong-stamp">{"命中" if hit else "未中"}</em></header>'
                f'<p class="jk-dong-main"><i>主事</i>{main}</p>'
                f'<p class="jk-dong-dir"><i>求财</i>{direc}</p>'
                f'<p class="jk-dong-evi"><i>本课</i>{benke}</p>'
                f'<p class="jk-dong-neg"><i>反例</i>{neg}</p></article>')
        if cards:
            replace(el, f'<div class="jk-dongs">{"".join(cards)}</div>')
    # 1.4 干神将方生克断
    el = _sec(soup, "1.4", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            np_ = strip_tags(note).strip()
            hit = ("✓" in np_ or "√" in np_) and "未中" not in np_
            if "克" in lp:
                kind = "ke"
            elif "比和" in lp:
                kind = "he"
            else:
                kind = ""
            ev = re.sub(r"^[✓√✗×\s]+", "", np_).strip()
            cards.append(
                f'<article class="jk-kec {kind}{" hit" if hit else ""}"><header>'
                f'<b>{esc(lp)}</b><em class="jk-kec-stamp">{"命中" if hit else "未中"}</em></header>'
                f'<p>{val}</p><em>{esc(ev)}</em></article>')
        replace(el, f'<div class="jk-ke">{"".join(cards)}</div>')
    # 1.5 用爻取法
    el = _sec(soup, "1.5", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            vp = strip_tags(val).strip()
            yong = "<b" in val or "用" in lp
            tag = '<em class="jk-yc-tag">用爻</em>' if yong else ""
            cards.append(
                f'<article class="jk-yc{" yong" if yong else ""}"><header>'
                f'<b>{esc(lp)}</b>{tag}</header>'
                f'<div class="jk-yc-val">{esc(vp)}</div>'
                f'<em>{note}</em></article>')
        replace(el, f'<div class="jk-yong">{"".join(cards)}</div>')
    # 1.6 旺相休囚
    el = _sec(soup, "1.6", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            vp = strip_tags(val).strip()
            np_ = strip_tags(note).strip()
            absent = "四位无" in np_
            state_cls = {"旺": "wang", "相": "xiang", "死": "si"}.get(vp, "")
            cards.append(
                f'<article class="jk-wxc {state_cls}{" absent" if absent else ""}">'
                f'<header><b>{esc(lp)}</b><em class="jk-wxc-st">{esc(vp)}</em></header>'
                f'<div class="jk-wxc-state">{"在位" if not absent else "无位"}</div>'
                f'<p>{note}</p></article>')
        replace(el, f'<div class="jk-wx">{"".join(cards)}</div>')
    # 1.8 图例（空标签 kv）
    el = _sec(soup, "1.8", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for i, (lab, val, note) in enumerate(items, 1):
            rows.append(f'<div class="jk-lg"><b>{i:02d}</b><span>{val}</span>'
                        f'<em>{note}</em></div>')
        replace(el, f'<div class="jk-legend">{"".join(rows)}</div>')
    # 3.12 应期合德
    el = _sec(soup, "3.12", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            cards.append(
                f'<article class="jk-hd"><i>{esc(strip_tags(lab))}</i>'
                f'<b>{val}</b><span>{note}</span></article>')
        replace(el, f'<div class="jk-hede">{"".join(cards)}</div>')
    # 4.2 七级评级 → 复用 07 的评分刻度 zw-scores
    el = _sec(soup, "4.2", "rec-list")
    items = _rec_items(el)
    if items:
        rows = []
        for title, fields in items:
            full = strip_tags(_fget(fields, "满分")).strip()
            score = strip_tags(_fget(fields, "得分")).strip()
            why = _fget(fields, "为什么")
            try:
                num = float(re.sub(r"[^\d.]", "", score) or 0)
                den = float(re.sub(r"[^\d.]", "", full) or 1) or 1.0
                pct = max(0, min(100, round(num / den * 100)))
            except Exception:
                pct = 0
            total = " total" if "合计" in strip_tags(title) else ""
            rows.append(
                f'<div class="zs-row{total}"><div class="zs-top">'
                f'<b>{esc(strip_tags(title))}</b>'
                f'<span class="zs-num">{esc(score)}<em>/{esc(full)}</em></span></div>'
                f'<div class="zs-track"><i style="width:{pct}%"></i></div>'
                f'<p class="zs-note">{why}</p></div>')
        replace(el, f'<div class="zw-scores">{"".join(rows)}</div>')
    # 分歧 M1/M2/M3/M4 → 方案比选卡
    el = _sec(soup, "M1", "fc-grid")
    _render_says(el, _fc_items(el))
    el = _sec(soup, "M2", "rec-list")
    _render_says(el, _rec_items(el))
    el = _sec(soup, "M3", "rec-list")
    _render_says(el, _rec_items(el))
    el = _sec(soup, "M4", "fc-grid")
    _render_says(el, _fc_items(el))
    # 确定性标注 → zw-cross
    el = _sec(soup, "确定性标注", "tb-vds")
    if el is not None:
        rows = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            rows.append((title, inner(badge) if badge else "", txt(badge) if badge else "",
                         [(txt(sp.find("i")), field_val(sp)) for sp in vd.select(".tb-rc-body span")]))
        _render_zw_cross(el, rows)
    # 8.1 应期四候选
    el = _sec(soup, "8.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            got = _fget(fields, "本课所得")
            date = _fget(fields, "换算公历")
            how = _fget(fields, "取法")
            conf = _fget(fields, "置信")
            cards.append(
                f'<article class="jk-cand"><header><b>{title}</b></header>'
                f'<div class="jk-cand-main">{got}</div>'
                f'<em class="jk-cand-date">{date}</em>'
                f'<p class="jk-cand-how"><i style="font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm">取法</i>{how}</p>'
                f'<div class="jk-cand-conf"><i>置信</i>{conf}</div></article>')
        replace(el, f'<div class="jk-cands">{"".join(cards)}</div>')
    # 8.2 时间轴
    el = _sec(soup, "8.2", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            m = re.match(r"^([^（(]+?)(?:[（(](.+?)[）)])?$", lp)
            when, sub = (m.group(1).strip(), (m.group(2) or "").strip()) if m else (lp, "")
            vp = strip_tags(val).strip()
            key = ("应期" in vp) or ("应期" in lp)
            rows.append(
                f'<article class="jk-tl-item{" key" if key else ""}">'
                f'<div class="jk-tl-when"><b>{esc(when)}</b>'
                f'{f"<em>{esc(sub)}</em>" if sub else ""}</div>'
                f'<div class="jk-tl-what"><b>{val}</b><p>{note}</p></div></article>')
        replace(el, f'<div class="jk-tl">{"".join(rows)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")


_MORE_ATLAS = {"qimen": _qimen, "bazi": _bazi,
               "qizheng": _qizheng, "jinkoujue": _jinkoujue}


# ===== PART SIX: 择日 / 风水 / 投资占验 / 太乙神数 =====

METHOD3_CSS_A = r"""
/* ===== 信息图层 F：择日 / 风水 ===== */
/* —— 共用：七级评级阶梯 —— */
.at-grades{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.at-gr{display:grid;grid-template-columns:26mm minmax(0,1fr) 48mm;gap:0 4.4mm;align-items:baseline;padding:2.2mm 0 2.2mm 2.6mm;border-bottom:.5pt solid var(--line);border-left:2pt solid transparent}
.at-gr:last-child{border-bottom:0}
.at-gr-name{display:flex;flex-direction:column;gap:.2mm}
.at-gr-name b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);line-height:1.4}
.at-gr-now{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--fox-deep)}
.at-gr-crit{font-size:8.2pt;line-height:1.68;color:var(--ink2)}
.at-gr-crit b{color:var(--ink)}
.at-gr-note{font-size:7.2pt;line-height:1.65;color:var(--muted)}
.at-gr-note b{color:var(--fox-deep)}
.at-gr.current{border-left-color:var(--fox-deep)}
.at-gr.current .at-gr-name b{color:var(--fox-deep)}
/* —— 10 择日 —— */
.zr-dayu{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.zr-pillars{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-bottom:.5pt solid var(--line)}
.zr-pill{display:flex;flex-direction:column;align-items:center;gap:.6mm;padding:2.8mm 1mm 2.4mm;border-right:.5pt solid var(--line);min-width:0}
.zr-pill:last-child{border-right:0}
.zr-pill i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.zr-pill b{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--ink);line-height:1.2}
.zr-pill.day b{color:var(--fox-deep)}
.zr-pill.day i{color:var(--fox-deep)}
.zr-dayu-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 7mm;padding:1.4mm 0 1.8mm}
.zr-fact{display:grid;grid-template-columns:17mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.6mm 0;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.68;color:var(--ink2)}
.zr-fact i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.zr-fact span{overflow-wrap:anywhere}
.zr-fact b{color:var(--ink)}
.zr-fact em{display:block;font-style:normal;font-size:7pt;line-height:1.6;color:var(--muted);margin-top:.2mm}
.zr-spirits{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm;margin:3mm 0 5.6mm}
.zr-sp-col{display:flex;flex-direction:column;min-width:0;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2)}
.zr-sp-col.ji{border-top-color:var(--jade-deep)}
.zr-sp-col.xiong{border-top-color:var(--cinnabar)}
.zr-sp-col>header{display:flex;align-items:baseline;gap:2mm;padding:1.6mm 0 1.4mm;border-bottom:.5pt solid var(--line)}
.zr-sp-col>header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.zr-sp-col.ji>header b{color:var(--jade-deep)}
.zr-sp-col.xiong>header b{color:var(--cinnabar)}
.zr-sp-col>header span{margin-left:auto;font-size:6.4pt;color:var(--muted)}
.zr-sp{padding:1.9mm 0 1.8mm;border-bottom:.5pt dotted var(--line2)}
.zr-sp:last-child{border-bottom:0}
.zr-sp-top{display:flex;align-items:baseline;gap:2mm}
.zr-sp-top b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
.zr-sp-top em{font-style:normal;font-size:6.8pt;color:var(--muted);border:.5pt solid var(--line2);padding:.05mm 1.1mm;white-space:nowrap}
.zr-sp-rel{margin:.8mm 0 0;font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.zr-sp-src{display:block;margin-top:.5mm;font-size:6.6pt;color:var(--faint)}
.zr-four{display:grid;grid-template-columns:repeat(auto-fit,minmax(50mm,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.zr-fc{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.zr-fc.bad{border-top-color:var(--cinnabar)}
.zr-fc header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.zr-fc header b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink)}
.zr-fc-lead{padding:1.5mm 0 1.2mm;font-family:var(--serif);font-size:9.6pt;font-weight:600;line-height:1.62;color:var(--ink)}
.zr-fc-lead b{color:var(--cinnabar)}
.zr-fc-row{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.1mm 0;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.62;color:var(--muted)}
.zr-fc-row i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.zr-fc-row span{overflow-wrap:anywhere}
.zr-cal{display:flex;flex-direction:column;margin:3mm 0 5.6mm}
.zr-cal-card{display:flex;flex-direction:column;padding:2.4mm 0 2.2mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line)}
.zr-cal-card:last-child{border-bottom:1.2pt solid var(--ink)}
.zr-cal-head{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.zr-cal-head b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.zr-cal-head em{margin-left:auto;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.1em;color:var(--fox-deep)}
.zr-cal-pair{display:grid;grid-template-columns:1fr 1fr;gap:0 6mm;padding:1.4mm 0 1mm}
.zr-cal-a,.zr-cal-b{padding:1.4mm 2mm;font-size:7.8pt;line-height:1.68;color:var(--ink2);border-left:1.5pt solid var(--line2)}
.zr-cal-b{border-left-color:var(--fox-deep)}
.zr-cal-a i,.zr-cal-b i,.zr-cal-d i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.4mm}
.zr-cal-a b,.zr-cal-b b{color:var(--ink)}
.zr-cal-d{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.65;color:var(--muted)}
.zr-yiji{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.zr-yj{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.zr-yj.good{border-top-color:var(--jade-deep)}
.zr-yj.bad{border-top-color:var(--cinnabar)}
.zr-yj header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.zr-yj header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
.zr-yj.good header b{color:var(--jade-deep)}
.zr-yj.bad header b{color:var(--cinnabar)}
.zr-yj header span{margin-left:auto;font-size:6.4pt;color:var(--muted)}
.zr-chips{display:flex;flex-wrap:wrap;gap:1.2mm 1.6mm;padding-top:1.6mm}
.zr-chip{display:inline-flex;align-items:center;padding:.8mm 1.8mm;border:.5pt solid var(--line2);font-family:var(--serif);font-size:8.4pt;font-weight:600;color:var(--ink);line-height:1.5}
.zr-yj.good .zr-chip{border-color:var(--jade-deep);color:var(--jade-deep)}
.zr-yj.bad .zr-chip{border-color:var(--cinnabar);color:var(--cinnabar)}
.zr-hours{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.zr-hc{display:flex;flex-direction:column;align-items:center;gap:.6mm;padding:2.4mm 1mm 2.2mm;border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);min-width:0}
.zr-hc:nth-child(6n){border-right:0}
.zr-hc:nth-last-child(-n+6){border-bottom:0}
.zr-hc-h{display:flex;align-items:baseline;gap:1.4mm}
.zr-hc-h b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.zr-hc-h em{font-style:normal;font-family:var(--num);font-size:6.4pt;color:var(--muted)}
.zr-hc-time{font-size:6.6pt;color:var(--muted);letter-spacing:.02em}
.zr-hc-j{margin-top:.8mm;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.08em;padding:.1mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.zr-hc.ji .zr-hc-j{border-color:var(--jade-deep);color:var(--jade-deep)}
.zr-hc.ji{border-top:1.5pt solid var(--jade-deep)}
.zr-hc.xiong .zr-hc-j{border-color:var(--cinnabar);color:var(--cinnabar)}
.zr-score{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.zr-srow{display:grid;grid-template-columns:minmax(0,1fr) 18mm;column-gap:4mm;padding:2.2mm 0;border-bottom:.5pt dotted var(--line2)}
.zr-srow:last-child{border-bottom:0}
.zr-sh{grid-column:1;display:flex;align-items:baseline;justify-content:space-between;gap:3mm}
.zr-sh b{font-family:var(--serif);font-size:9.2pt;font-weight:700;color:var(--ink);line-height:1.5}
.zr-delta{font-style:normal;font-family:var(--num);font-size:8.6pt;font-weight:700;letter-spacing:.02em;color:var(--ink2);white-space:nowrap}
.zr-srow.up .zr-delta{color:var(--jade-deep)}
.zr-srow.down .zr-delta{color:var(--cinnabar)}
.zr-srow.total .zr-delta{color:var(--fox-deep)}
.zr-track{grid-column:1;height:1.6mm;background:var(--line);margin:1.2mm 0 .8mm}
.zr-track i{display:block;height:100%;background:var(--ink2)}
.zr-srow.up .zr-track i{background:var(--jade-deep)}
.zr-srow.down .zr-track i{background:var(--cinnabar)}
.zr-srow.total .zr-track i{background:var(--fox-deep)}
.zr-sn{grid-column:2;grid-row:1/4;align-self:center;text-align:right}
.zr-sn b{display:block;font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.15}
.zr-srow.total .zr-sn b{color:var(--fox-deep)}
.zr-sn em{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.zr-sw{grid-column:1;margin:0;font-size:7.2pt;line-height:1.62;color:var(--muted)}
.zr-sw i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.zr-verdict{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.zr-vd{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.zr-vd.good{border-top-color:var(--jade-deep)}
.zr-vd.bad{border-top-color:var(--cinnabar)}
.zr-vd.mid{border-top-color:var(--fox-deep)}
.zr-vd header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.zr-vd header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.zr-vd.good header b{color:var(--jade-deep)}
.zr-vd.bad header b{color:var(--cinnabar)}
.zr-vd.mid header b{color:var(--fox-deep)}
.zr-vd header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.zr-vd-body{padding-top:1.5mm;font-size:8.2pt;line-height:1.72;color:var(--ink2)}
.zr-vd-body b{color:var(--ink)}
.zr-vd-body .zr-chips{padding-top:0}
.zr-pillars4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.zr-p4{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.zr-p4.day{border-top-color:var(--fox-deep)}
.zr-p4 header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.zr-p4 header b{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--muted);letter-spacing:.06em}
.zr-p4-gz{font-family:var(--serif);font-size:18pt;font-weight:700;color:var(--ink);line-height:1.2;margin:1.2mm 0 .8mm}
.zr-p4.day .zr-p4-gz{color:var(--fox-deep)}
.zr-p4-rd{font-size:7.6pt;line-height:1.7;color:var(--ink2);padding-bottom:1.1mm;border-bottom:.5pt dotted var(--line2)}
.zr-p4-ji{margin:.9mm 0 0;font-size:7.2pt;line-height:1.66;color:var(--muted)}
.zr-p4-rd i,.zr-p4-ji i{display:block;font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.3mm}
.zr-clash{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.zr-cl{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.zr-cl.bad{border-top-color:var(--cinnabar)}
.zr-cl.mid{border-top-color:var(--fox-deep)}
.zr-cl header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.zr-cl header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.zr-cl header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.zr-cl.bad header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.zr-cl.mid header em{border-color:var(--fox-deep);color:var(--fox-deep)}
.zr-cl p{margin:1.3mm 0 0;font-size:8pt;line-height:1.7;color:var(--ink2)}
.zr-cl p b{color:var(--ink)}
.zr-cl span{display:block;margin-top:.8mm;padding-top:.7mm;border-top:.5pt dotted var(--line2);font-size:6.8pt;line-height:1.6;color:var(--faint)}
.zr-wide{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.zr-wide-col{display:flex;flex-direction:column;min-width:0;border-top:1.5pt solid var(--ink)}
.zr-wide-col>h4{margin:0;padding:1.6mm 0 1.4mm;font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink);border-bottom:.5pt solid var(--line)}
.zr-wp{padding:1.8mm 0 1.6mm;border-bottom:.5pt dotted var(--line2)}
.zr-wp:last-child{border-bottom:0}
.zr-wp-top{display:flex;align-items:baseline;gap:2mm}
.zr-wp-top b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
.zr-wp.strict .zr-wp-top b{color:var(--cinnabar)}
.zr-wp.loose .zr-wp-top b{color:var(--jade-deep)}
.zr-wp-top em{margin-left:auto;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);white-space:nowrap}
.zr-wp p{margin:.9mm 0 0;font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.zr-wp p b{color:var(--ink)}
.zr-wp span{display:block;margin-top:.5mm;font-size:6.8pt;line-height:1.6;color:var(--muted)}
.zr-schools{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.zr-sc{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.zr-sc.xiong{border-top-color:var(--cinnabar)}
.zr-sc.ji{border-top-color:var(--jade-deep)}
.zr-sc header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.zr-sc header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.zr-sc header em{margin-left:auto;font-style:normal;font-size:8pt;font-weight:700;font-family:var(--serif);
 padding:.1mm 1.8mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.zr-sc.xiong header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.zr-sc.ji header em{border-color:var(--jade-deep);color:var(--jade-deep)}
.zr-sc p{margin:1.3mm 0 0;padding-right:1.4mm;font-size:8pt;line-height:1.7;color:var(--ink2);overflow-wrap:anywhere;word-break:break-word}
.zr-sc p b{color:var(--ink)}
.zr-sc span{display:block;margin-top:.8mm;font-size:6.8pt;color:var(--faint)}
.zr-cands{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.zr-cand{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.zr-cand.top{border-top-color:var(--fox-deep)}
.zr-cand.good{border-top-color:var(--jade-deep)}
.zr-cand.bad{border-top-color:var(--cinnabar)}
.zr-cand header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.zr-cand header b{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink)}
.zr-cand.top header b{color:var(--fox-deep)}
.zr-cand.bad header b{color:var(--cinnabar)}
.zr-cand header em{margin-left:auto;font-style:normal;font-size:7.8pt;font-weight:700;font-family:var(--serif);color:var(--muted)}
.zr-cand-date{display:flex;align-items:baseline;gap:2mm;padding:1.4mm 0 1.2mm}
.zr-cand-date b{font-family:var(--serif);font-size:14.4pt;font-weight:700;color:var(--ink);line-height:1.15}
.zr-cand-date em{font-style:normal;font-family:var(--serif);font-size:9pt;color:var(--muted)}
.zr-cand-row{display:grid;grid-template-columns:22mm minmax(0,1fr);gap:1.6mm;align-items:baseline;padding:1mm 0;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.6;color:var(--ink2)}
.zr-cand-row i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.04em;color:var(--faint)}
.zr-cand-row b{color:var(--ink)}
.zr-cand-split{padding:1.2mm 0;border-top:.5pt dotted var(--line2)}
.zr-cand-split p{margin:0;font-size:7.2pt;line-height:1.62;color:var(--ink2)}
.zr-cand-split p+p{margin-top:.8mm}
.zr-cand-split p.good i{color:var(--jade-deep)}
.zr-cand-split p.bad i{color:var(--cinnabar)}
.zr-cand-split i,.zr-cand-verdict i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.zr-cand-split b{color:var(--ink)}
.zr-cand-verdict{margin:auto 0 0;padding-top:1.4mm;border-top:.5pt solid var(--line);font-size:7.8pt;line-height:1.68;color:var(--ink)}
.zr-cand-verdict b{color:var(--cinnabar)}
.zr-cand-verdict b.ok{color:var(--jade-deep)}
/* —— 11 风水 —— */
.fs-you,.fs-fly{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.fs-ycell,.fs-fcell{display:flex;flex-direction:column;min-width:0;padding:2.6mm 3mm 2.4mm;border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#fff}
.fs-ycell:nth-child(3n),.fs-fcell:nth-child(3n){border-right:0}
.fs-ycell:nth-last-child(-n+3),.fs-fcell:nth-last-child(-n+3){border-bottom:0}
.fs-ycell.ji,.fs-fcell.ji{box-shadow:inset 0 1.6pt 0 var(--jade-deep)}
.fs-ycell.xiong,.fs-fcell.xiong{box-shadow:inset 0 1.6pt 0 var(--cinnabar)}
.fs-ycell-h{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.fs-ycell-h b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.fs-ycell-h span{font-style:normal;font-size:6.4pt;color:var(--muted)}
.fs-ycell-h em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.fs-ycell.ji .fs-ycell-h em{border-color:var(--jade-deep);color:var(--jade-deep)}
.fs-ycell.xiong .fs-ycell-h em{border-color:var(--cinnabar);color:var(--cinnabar)}
.fs-ycell-star{padding:1.4mm 0 1mm;font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--ink);line-height:1.3}
.fs-ycell.ji .fs-ycell-star{color:var(--jade-deep)}
.fs-ycell.xiong .fs-ycell-star{color:var(--cinnabar)}
.fs-ycell p{margin:0;font-size:7.6pt;line-height:1.66;color:var(--ink2);padding-bottom:1mm}
.fs-ycell-meta{display:flex;flex-wrap:wrap;gap:.8mm 1.6mm;margin-top:auto;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:6.4pt;color:var(--muted)}
.fs-ycell-meta i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:.8mm}
.fs-ycell-meta b{font-family:var(--serif);font-weight:700;color:var(--ink2)}
.fs-center{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.4mm;padding:2.6mm 2mm;border-right:.5pt solid var(--line);border-bottom:.5pt solid var(--line);text-align:center;min-width:0}
.fs-center i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.fs-center b{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1.2}
.fs-center span{font-size:6.2pt;color:var(--faint);letter-spacing:.04em}
.fs-fcell-h{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.fs-fcell-h b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink)}
.fs-fcell-h span{margin-left:auto;font-style:normal;font-size:6pt;color:var(--faint)}
.fs-fcell-star{padding:1.2mm 0 .8mm;font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);line-height:1.4}
.fs-fcell.ji .fs-fcell-star{color:var(--jade-deep)}
.fs-fcell.xiong .fs-fcell-star{color:var(--cinnabar)}
.fs-fcell-wx{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:.9mm}
.fs-fcell-wx em{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted)}
.fs-fcell.ji .fs-fcell-wx em{border-color:var(--jade-deep);color:var(--jade-deep)}
.fs-fcell.xiong .fs-fcell-wx em{border-color:var(--cinnabar);color:var(--cinnabar)}
.fs-fcell-wx span{font-size:7pt;color:var(--muted)}
.fs-fcell p{margin:0;font-size:7.4pt;line-height:1.66;color:var(--ink2)}
.fs-fcell.center{background:#fff}
.fs-fcell.center .fs-fcell-star{color:var(--ink)}
.fs-sha{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.fs-sha-c{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--cinnabar);border-bottom:.5pt solid var(--line2);background:#fff}
.fs-sha-c header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.fs-sha-c header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--cinnabar);line-height:1.35}
.fs-sha-c header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:9pt;font-weight:600;color:var(--ink);white-space:nowrap}
.fs-sha-c>p{margin:1.4mm 0 0;font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.fs-sha-c>p b{color:var(--ink)}
.fs-sha-c .fs-sh-res{margin-top:1.1mm;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.66;color:var(--ink)}
.fs-sha-c .fs-sh-res i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--jade-deep);margin-right:1.4mm}
.fs-sha-c span{display:block;margin-top:.8mm;font-size:6.6pt;color:var(--faint)}
.fs-sects{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.fs-sec{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.fs-sec.take{border-top-color:var(--fox-deep)}
.fs-sec.part{border-top-color:var(--jade-deep)}
.fs-sec header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.fs-sec header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.fs-sec header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.fs-sec.take header em{border-color:var(--fox-deep);color:var(--fox-deep)}
.fs-sec.part header em{border-color:var(--jade-deep);color:var(--jade-deep)}
.fs-sec-row{display:grid;grid-template-columns:18mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.25mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.66;color:var(--ink2)}
.fs-sec-row i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.fs-sec-row b{color:var(--ink)}
.fs-sec-take{margin-top:auto;padding-top:1.2mm;border-top:.5pt solid var(--line);font-size:7.6pt;line-height:1.66;color:var(--ink2)}
.fs-sec-take i{display:block;font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-bottom:.3mm}
.fs-sec-take b{color:var(--ink)}
.fs-diffs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.fs-diff{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.fs-diff header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.fs-diff header b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45}
.fs-drow{display:grid;grid-template-columns:11mm minmax(0,1fr);gap:1.6mm;align-items:baseline;padding:1.2mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.64;color:var(--ink2)}
.fs-drow i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--muted);border:.5pt solid var(--line2);padding:.05mm 1mm;text-align:center;white-space:nowrap}
.fs-drow.alt i{border-color:var(--fox-deep);color:var(--fox-deep)}
.fs-drow b{color:var(--ink)}
.fs-dwhy{margin:1mm 0 0;font-size:7.2pt;line-height:1.64;color:var(--muted)}
.fs-dwhy i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.fs-overlay{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.fs-ov{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.fs-ov.good{border-top-color:var(--jade-deep)}
.fs-ov.bad{border-top-color:var(--cinnabar)}
.fs-ov.mid{border-top-color:var(--fox-deep)}
.fs-ov header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.fs-ov header b{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.2}
.fs-ov header em{margin-left:auto;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;padding:.1mm 1.1mm;
 border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.fs-ov.good header em{border-color:var(--jade-deep);color:var(--jade-deep)}
.fs-ov.bad header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.fs-ov.mid header em{border-color:var(--fox-deep);color:var(--fox-deep)}
.fs-ov-row{display:grid;grid-template-columns:10mm minmax(0,1fr);gap:1.4mm;align-items:baseline;padding:1.1mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.6;color:var(--ink2)}
.fs-ov-row i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.fs-ov-sum{margin:1mm 0 0;font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.55;color:var(--ink)}
.fs-ov.good .fs-ov-sum{color:var(--jade-deep)}
.fs-ov.bad .fs-ov-sum{color:var(--cinnabar)}
.fs-ov-use{margin:1mm 0 0;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.62;color:var(--muted)}
.fs-ov-use i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1.2mm}
.fs-scores{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.fs-srow{display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:4mm;padding:2.2mm 0;border-bottom:.5pt dotted var(--line2)}
.fs-srow:last-child{border-bottom:0}
.fs-sh{grid-column:1;display:flex;align-items:baseline;justify-content:space-between;gap:3mm}
.fs-sh b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
.fs-snum{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink);white-space:nowrap}
.fs-srow.raw .fs-snum{font-size:9pt;color:var(--muted)}
.fs-strack{grid-column:1;height:1.6mm;background:var(--line);margin:1.1mm 0 .8mm}
.fs-strack i{display:block;height:100%;background:var(--jade-deep)}
.fs-snote{grid-column:1/-1;margin:0;font-size:7.4pt;line-height:1.66;color:var(--muted)}
.fs-snote b{color:var(--ink)}
.fs-certs{display:grid;grid-template-columns:1fr 1fr;gap:3.4mm 6mm;margin:3mm 0 5.6mm}
.fs-ct{display:flex;flex-direction:column;min-width:0;padding:2.2mm 0 2mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.fs-ct.ok{border-top-color:var(--jade-deep)}
.fs-ct.pending{border-top-color:var(--fox-deep)}
.fs-ct.doubt{border-top-color:var(--cinnabar)}
.fs-ct header{display:flex;align-items:baseline;gap:2mm;padding-bottom:.9mm;border-bottom:.5pt solid var(--line)}
.fs-ct header b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
.fs-ct header em{margin-left:auto;font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.08em;
 padding:.05mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.fs-ct.ok header em{border-color:var(--jade-deep);color:var(--jade-deep)}
.fs-ct.pending header em{border-color:var(--fox-deep);color:var(--fox-deep)}
.fs-ct.doubt header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.fs-ct-row{display:grid;grid-template-columns:20mm minmax(0,1fr);gap:1.8mm;align-items:baseline;padding:.9mm 0;font-size:7pt;line-height:1.6;color:var(--ink2)}
.fs-ct-row i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.04em;color:var(--faint)}
.fs-ct-row span{overflow-wrap:anywhere}
.fs-advice{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.fs-adv{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--jade-deep);border-bottom:.5pt solid var(--line2);background:#fff}
.fs-adv.bad{border-top-color:var(--cinnabar)}
.fs-adv header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.fs-adv header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.fs-adv.good header b{color:var(--jade-deep)}
.fs-adv.bad header b{color:var(--cinnabar)}
.fs-adv header em{font-style:normal;font-size:7pt;color:var(--muted);margin-left:1.2mm}
.fs-adv-main{font-size:8pt;line-height:1.7;color:var(--ink);padding:1.3mm 0 1mm}
.fs-adv-main i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.fs-adv-chips{display:flex;flex-wrap:wrap;gap:.8mm 1.4mm;padding-bottom:1mm;border-bottom:.5pt dotted var(--line2)}
.fs-adv-chips span{font-size:6.8pt;line-height:1.5;padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--ink2)}
.fs-adv-res{margin:.9mm 0 0;font-size:7.4pt;line-height:1.66;color:var(--jade-deep)}
.fs-adv-res i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.fs-adv-why{margin:.8mm 0 0;padding-top:.8mm;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.62;color:var(--muted)}
.fs-adv-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
@media screen and (max-width:760px){
 .at-gr{grid-template-columns:20mm minmax(0,1fr);row-gap:.6mm}
 .at-gr-note{grid-column:1/-1}
 .zr-pillars{grid-template-columns:repeat(2,minmax(0,1fr))}
 .zr-pill:nth-child(2){border-right:0}
 .zr-pill:nth-child(-n+2){border-bottom:.5pt solid var(--line)}
 .zr-dayu-grid,.zr-spirits,.zr-yiji,.zr-verdict,.zr-clash,.zr-wide,.zr-schools,.fs-sects,.fs-certs{grid-template-columns:1fr}
 .zr-four,.zr-cands,.zr-pillars4,.fs-sha,.fs-diffs{grid-template-columns:1fr}
 .zr-cal-pair{grid-template-columns:1fr;gap:1.4mm}
 .zr-hours{grid-template-columns:repeat(3,minmax(0,1fr))}
 .zr-hc:nth-child(6n){border-right:.5pt solid var(--line)}
 .zr-hc:nth-child(3n){border-right:0}
 .zr-hc:nth-last-child(-n+6){border-bottom:.5pt solid var(--line)}
 .zr-hc:nth-last-child(-n+3){border-bottom:0}
 .fs-you,.fs-fly{grid-template-columns:1fr}
 .fs-ycell,.fs-fcell{border-right:0}
 .fs-ycell:nth-last-child(-n+3),.fs-fcell:nth-last-child(-n+3){border-bottom:.5pt solid var(--line)}
 .fs-ycell:last-child,.fs-fcell:last-child{border-bottom:0}
 .fs-overlay{grid-template-columns:repeat(2,minmax(0,1fr))}
 .fs-advice{grid-template-columns:1fr}
}
"""


METHOD3_CSS_B = r"""
/* ===== 信息图层 G：投资占验 / 太乙神数 ===== */
.ats-sub{display:block;margin-top:1mm;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.68;color:var(--muted);font-family:var(--sans)}
/* —— 12 投资占验 —— */
.tz-meta{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.tz-mtc{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-mtc header i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.tz-mtc b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink);line-height:1.35;margin:1.2mm 0 .8mm}
.tz-mtc b b{font-size:11.4pt}
.tz-mtc p{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.68;color:var(--muted)}
.tz-lines{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.tz-lrow{display:grid;grid-template-columns:15mm 25mm 36mm 24mm minmax(0,1fr);gap:0 3.4mm;align-items:center;padding:2.5mm 0;border-bottom:.5pt solid var(--line)}
.tz-lrow.head{padding:1.5mm 0;border-bottom:.5pt solid var(--line2)}
.tz-lrow.head span{font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.tz-lrow:last-child{border-bottom:0}
.tz-ls{font-family:var(--serif);font-size:9.4pt;font-weight:600;color:var(--ink2)}
.tz-pos{display:flex;align-items:center;gap:2mm}
.tz-yao{display:flex;flex-direction:column;gap:.9mm;width:11mm;flex:0 0 auto}
.tz-yao i{display:block;height:1.3mm;background:var(--ink)}
.tz-yao i.yin{background:linear-gradient(90deg,var(--ink) 0 40%,transparent 40% 60%,var(--ink) 60% 100%)}
.tz-pos span{font-size:7pt;color:var(--muted);letter-spacing:.06em;white-space:nowrap}
.tz-main{display:flex;align-items:baseline;gap:1.6mm;min-width:0}
.tz-main b{font-family:var(--serif);font-size:11.2pt;font-weight:700;color:var(--ink)}
.tz-main em{font-style:normal;font-family:var(--num);font-size:7.6pt;color:var(--muted)}
.tz-img{font-size:7.4pt;line-height:1.64;color:var(--muted)}
.tz-meihua{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.tz-mh-top{display:grid;grid-template-columns:minmax(0,1fr) 8mm minmax(0,1fr) minmax(0,1.28fr);gap:0 3.4mm;align-items:center;padding:3mm 1mm 2.8mm;border-bottom:.5pt solid var(--line)}
.tz-mh-hex{display:flex;flex-direction:column;align-items:center;gap:.8mm;min-width:0;text-align:center}
.tz-mh-hex>i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.tz-mh-hex .mh-fig{margin:1.8mm 0 1mm}
.tz-mh-hex b{font-family:var(--serif);font-size:12.6pt;font-weight:700;color:var(--ink);line-height:1.3}
.tz-mh-hex em{font-style:normal;font-size:6.8pt;color:var(--muted);letter-spacing:.04em}
.tz-mh-arrow{font-family:var(--serif);font-size:15pt;color:var(--fox-deep);text-align:center}
.tz-mh-side{display:flex;flex-direction:column;gap:1.4mm;padding-left:3.4mm;border-left:.5pt solid var(--line);min-width:0}
.tz-mh-item{min-width:0}
.tz-mh-item span{overflow-wrap:anywhere}
.tz-mh-item b{overflow-wrap:anywhere;word-break:break-all;line-break:anywhere}
.tz-mh-item i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint);margin-bottom:.2mm}
.tz-mh-item b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink)}
.tz-mh-item span{font-size:7.4pt;line-height:1.65;color:var(--ink2)}
.tz-mh-item span b{font-size:7.4pt;color:var(--jade-deep)}
.tz-mh-facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 7mm;padding:1.4mm 0 1.8mm}
.tz-mh-f{display:grid;grid-template-columns:15mm minmax(0,1fr);gap:2.2mm;align-items:baseline;padding:1.4mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.66;color:var(--ink2)}
.tz-mh-f i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.tz-mh-f b{color:var(--ink)}
.tz-mh-f em{display:block;font-style:normal;font-size:6.8pt;line-height:1.6;color:var(--muted);margin-top:.2mm}
.tz-windows{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4mm 4.4mm;margin:3mm 0 5.6mm}
.tz-win{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-win.current{border-top-color:var(--fox-deep)}
.tz-win header{display:flex;align-items:baseline;gap:1.6mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.tz-win header b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink)}
.tz-win header em{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--fox-deep);white-space:nowrap}
.tz-win-dir{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink);line-height:1.35;padding:1.3mm 0 .9mm}
.tz-win-dir.up{color:var(--jade-deep)}
.tz-win-dir.down{color:var(--cinnabar)}
.tz-win-dir.mid{color:var(--ink2)}
.tz-win-tag{display:flex;flex-wrap:wrap;gap:.8mm;padding-bottom:1mm;border-bottom:.5pt dotted var(--line2)}
.tz-win-tag span{font-size:6.2pt;line-height:1.5;padding:.1mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.tz-win-tag span.key{border-color:var(--fox-deep);color:var(--fox-deep)}
.tz-win-row{padding:1mm 0;border-bottom:.5pt dotted var(--line2);font-size:6.9pt;line-height:1.58;color:var(--ink2)}
.tz-win-row:last-child{border-bottom:0}
.tz-win-row i{display:block;font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-bottom:.1mm}
.tz-win-row b{color:var(--ink)}
.tz-trials{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.tz-tr{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-tr header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.tz-tr header b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45}
.tz-tr-row{display:grid;grid-template-columns:16mm minmax(0,1fr);gap:1.6mm;align-items:baseline;padding:1.15mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.64;color:var(--ink2)}
.tz-tr-row i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.04em;color:var(--muted);border:.5pt solid var(--line2);padding:.05mm .8mm;text-align:center;white-space:nowrap}
.tz-tr-row.alt i{border-color:var(--fox-deep);color:var(--fox-deep)}
.tz-tr-row b{color:var(--ink)}
.tz-tr-diff{margin:1mm 0 0;font-size:7.2pt;line-height:1.64;color:var(--muted)}
.tz-tr-diff i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.tz-six{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4mm 4.6mm;margin:3mm 0 5.6mm}
.tz-sixc{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-sixc header{display:flex;align-items:baseline;gap:1.6mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.tz-sixc header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.tz-sixc header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.04em;
 padding:.1mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:normal;max-width:66%;
 text-align:right;line-height:1.45}
.tz-sixc.ji header em{border-color:var(--jade-deep);color:var(--jade-deep)}
.tz-sixc.bad header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.tz-sixc-meta{padding:1.1mm 0 .9mm;font-size:6.8pt;line-height:1.58;color:var(--muted)}
.tz-sixc-meta i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1.2mm}
.tz-sixc p{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.66;color:var(--ink2)}
.tz-says{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.tz-say{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-say header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.tz-say header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--fox-deep)}
.tz-say header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.tz-say header em.hi{border-color:var(--jade-deep);color:var(--jade-deep)}
.tz-say header em.mid{border-color:var(--fox-deep);color:var(--fox-deep)}
.tz-say-main{margin:1.4mm 0 0;font-family:var(--serif);font-size:9.6pt;font-weight:600;line-height:1.68;color:var(--ink)}
.tz-say-main b{color:var(--cinnabar)}
.tz-say-why{margin:1.2mm 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.66;color:var(--muted)}
.tz-say-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.tz-risks{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.tz-risk{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-risk.high{border-top-color:var(--cinnabar)}
.tz-risk.mid{border-top-color:var(--fox-deep)}
.tz-risks.odd .tz-risk:last-child{grid-column:1/-1}
.tz-risk header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.tz-risk header b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink)}
.tz-risk header em{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.tz-risk.high header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.tz-risk.mid header em{border-color:var(--fox-deep);color:var(--fox-deep)}
.tz-risk p{margin:1.4mm 0 0;font-size:8pt;line-height:1.7;color:var(--ink2)}
.tz-verify{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.tz-vf{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-vf header{padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.tz-vf header i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.tz-vf div{padding-top:1.5mm;font-family:var(--serif);font-size:10pt;font-weight:600;line-height:1.65;color:var(--ink)}
.tz-vf div b{color:var(--cinnabar)}
.tz-vf.none{border-top-color:var(--line2)}
.tz-vf.none div{color:var(--muted);font-family:var(--sans);font-size:8.2pt;font-weight:400;line-height:1.7}
.tz-vf.none div b{color:var(--muted)}
.tz-nodes{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4mm 4.4mm;margin:3mm 0 5.6mm}
.tz-node{position:relative;display:flex;flex-direction:column;min-width:0;padding:3.4mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-node.ji{border-top-color:var(--jade-deep)}
.tz-node-k{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.15}
.tz-node.ji .tz-node-k{color:var(--jade-deep)}
.tz-node-cond{margin:1.2mm 0 0;padding-bottom:1.1mm;border-bottom:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.66;color:var(--ink)}
.tz-node-row{padding:1mm 0;border-bottom:.5pt dotted var(--line2);font-size:7pt;line-height:1.6;color:var(--ink2)}
.tz-node-row:last-child{border-bottom:0}
.tz-node-row i{display:block;font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-bottom:.1mm}
.tz-qa{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.tz-qac{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.tz-qac header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.tz-qac header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.tz-qac-ans{margin:1.4mm 0 0;font-family:var(--serif);font-size:9.2pt;font-weight:600;line-height:1.7;color:var(--ink)}
.tz-qac-why{margin:1.1mm 0 0;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.62;color:var(--muted)}
.tz-qac-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.tz-sector{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.tz-sec-lead{display:flex;align-items:baseline;gap:3mm;padding:2.8mm 0 2.4mm;border-bottom:.5pt solid var(--line)}
.tz-sec-lead i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.tz-sec-lead b{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink)}
.tz-sec-two{padding:1.8mm 0;border-bottom:.5pt solid var(--line);font-size:8pt;line-height:1.7;color:var(--ink2)}
.tz-sec-two i{display:block;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.4mm}
.tz-sec-two b{color:var(--ink)}
.tz-sec-rows{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm;padding:1mm 0 1.6mm}
.tz-sec-row{display:grid;grid-template-columns:22mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.6mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.tz-sec-row:last-child{border-bottom:0}
.tz-sec-row i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.04em;color:var(--faint)}
.tz-sec-row b{color:var(--ink)}
.tz-gloss{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:1.4mm 0 1.8mm}
.tz-gl{display:grid;grid-template-columns:20mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.5mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.66;color:var(--ink2)}
.tz-gl i{font-style:normal;font-family:var(--serif);font-size:8.8pt;font-weight:700;color:var(--ink)}
.tz-gl span{overflow-wrap:anywhere}
/* —— 13 太乙神数 —— */
.ty-suan{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.ty-sc{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.ty-sc.zhu{border-top-color:var(--jade-deep)}
.ty-sc.ke{border-top-color:var(--cinnabar)}
.ty-sc.ding{border-top-color:var(--fox-deep)}
.ty-sc header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.ty-sc header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
.ty-sc.zhu header b{color:var(--jade-deep)}
.ty-sc.ke header b{color:var(--cinnabar)}
.ty-sc.ding header b{color:var(--fox-deep)}
.ty-sc-num{display:flex;align-items:baseline;gap:1.6mm;padding:1.2mm 0 1mm}
.ty-sc-num b{font-family:var(--serif);font-size:28pt;font-weight:700;color:var(--ink);line-height:1}
.ty-sc.zhu .ty-sc-num b{color:var(--jade-deep)}
.ty-sc.ke .ty-sc-num b{color:var(--cinnabar)}
.ty-sc.ding .ty-sc-num b{color:var(--fox-deep)}
.ty-sc-num em{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.ty-sc-row{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:1.8mm;align-items:baseline;padding:1.05mm 0;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.64;color:var(--ink2)}
.ty-sc-row i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.04em;color:var(--faint)}
.ty-sc-row b{color:var(--ink)}
.ty-sc-why{margin:auto 0 0;padding-top:1.3mm;border-top:.5pt solid var(--line);font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.ty-sc-why i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.ty-wufu{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.ty-wf{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ty-wufu.odd .ty-wf:last-child{grid-column:1/-1}
.ty-wf header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.ty-wf header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.ty-wf header span{margin-left:auto;font-size:7pt;color:var(--muted)}
.ty-wf-state{padding:1.4mm 0 1mm;font-family:var(--serif);font-size:9.4pt;font-weight:600;line-height:1.7;color:var(--ink)}
.ty-wf-state b{color:var(--ink)}
.ty-wf-why{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.68;color:var(--muted)}
.ty-wf-why i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.ty-gongs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4mm 4.6mm;margin:3mm 0 5.6mm}
.ty-gc{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.ty-gc.cur{border-top-color:var(--fox-deep)}
.ty-gc.wang{border-top-color:var(--jade-deep)}
.ty-gc.si{border-top-color:var(--cinnabar)}
.ty-gc.cur{border-top-color:var(--fox-deep);box-shadow:inset 0 1.4pt 0 var(--fox-deep)}
.ty-gc header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.ty-gc header b{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink)}
.ty-gc header span{margin-left:auto;font-size:6.4pt;color:var(--muted)}
.ty-gc-h{display:flex;align-items:baseline;gap:2mm;padding:1.2mm 0 .8mm}
.ty-gc-h b{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--ink);line-height:1.1}
.ty-gc.wang .ty-gc-h b{color:var(--jade-deep)}
.ty-gc.si .ty-gc-h b{color:var(--cinnabar)}
.ty-gc-h em{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.04em;padding:.1mm 1.1mm;border:.5pt solid var(--fox-deep);color:var(--fox-deep);white-space:nowrap}
.ty-gc p{margin:0;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.64;color:var(--ink2)}
.ty-duel{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.ty-dc{display:flex;flex-direction:column;min-width:0;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.ty-dc.zhu{border-top-color:var(--jade-deep)}
.ty-dc.ke{border-top-color:var(--cinnabar)}
.ty-dc header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.ty-dc header b{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink)}
.ty-dc header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:10pt;font-weight:700;
 padding:.1mm 1.8mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.ty-dc.zhu header em{border-color:var(--jade-deep);color:var(--jade-deep)}
.ty-dc.ke header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.ty-dc-score{display:flex;align-items:baseline;gap:2mm;padding:1.4mm 0 1.1mm}
.ty-dc-score b{font-family:var(--serif);font-size:26pt;font-weight:700;color:var(--ink);line-height:1}
.ty-dc.zhu .ty-dc-score b{color:var(--jade-deep)}
.ty-dc.ke .ty-dc-score b{color:var(--cinnabar)}
.ty-dc-score em{font-style:normal;font-size:8pt;color:var(--muted)}
.ty-dc-row{padding:1.2mm 0;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.66;color:var(--ink2)}
.ty-dc-row i{display:block;font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.2mm}
.ty-dc-row b{color:var(--ink)}
.ty-gates{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.ty-gates.odd .ty-gate:last-child{grid-column:1/-1}
.ty-gate{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line);background:#fff}
.ty-gate.hit{border-top-color:var(--cinnabar)}
.ty-gate header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.ty-gate header b{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink)}
.ty-gate.hit header b{color:var(--cinnabar)}
.ty-gate header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--faint);white-space:nowrap}
.ty-gate.hit header em{border-color:var(--cinnabar);color:var(--cinnabar)}
.ty-gate-cond{padding:1mm 0;font-size:7.2pt;line-height:1.62;color:var(--muted)}
.ty-gate-cond i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1.2mm}
.ty-gate-main{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:8.2pt;line-height:1.7;color:var(--ink)}
.ty-gate-main b{color:var(--cinnabar)}
.ty-gate-src{margin:.8mm 0 0;font-size:6.8pt;line-height:1.6;color:var(--faint)}
.ty-gate-src i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;margin-right:1.2mm}
.ty-cats{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.ty-cat{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ty-cat header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.ty-cat header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.ty-cat-method{padding:1mm 0;font-size:7pt;line-height:1.6;color:var(--muted)}
.ty-cat-method i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.ty-cat-concl{margin:0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:8.4pt;line-height:1.7;color:var(--ink);font-family:var(--serif);font-weight:600}
.ty-cat-why{margin:.9mm 0 0;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.68;color:var(--muted)}
.ty-cat-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.ty-checks{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:1mm 0 1.4mm}
.ty-ck{display:grid;grid-template-columns:5mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.7mm 0;border-bottom:.5pt dotted var(--line2)}
.ty-ck-mark{width:2.2mm;height:2.2mm;border:.6pt solid var(--line2);margin-top:1mm}
.ty-ck.ok .ty-ck-mark{border-color:var(--jade-deep);background:var(--jade-deep)}
.ty-ck-q{margin:0;font-family:var(--serif);font-size:8.8pt;font-weight:600;line-height:1.6;color:var(--ink)}
.ty-ck-q i{font-style:normal;font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--fox-deep);margin-right:1.6mm}
.ty-ck-a{margin:.5mm 0 0;font-size:7.2pt;line-height:1.65;color:var(--muted)}
.ty-ck-a i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.ty-cures{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.ty-cure{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.ty-cure .ty-bing{padding:0 0 1.2mm 2.4mm;border-left:1.8pt solid var(--cinnabar);font-size:8pt;line-height:1.68;color:var(--ink2)}
.ty-cure .ty-bing i{display:block;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--cinnabar);margin-bottom:.2mm}
.ty-cure .ty-arrow{padding:1mm 0 1mm 2.4mm;font-family:var(--serif);font-size:9pt;color:var(--faint)}
.ty-cure .ty-yao{padding:0 0 0 2.4mm;border-left:1.8pt solid var(--jade-deep);font-family:var(--serif);font-size:9.2pt;font-weight:600;line-height:1.65;color:var(--ink)}
.ty-cure .ty-yao i{display:block;font-style:normal;font-family:var(--sans);font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--jade-deep);margin-bottom:.2mm}
.ty-cure span{display:block;margin-top:1mm;font-size:6.8pt;color:var(--faint)}
.ty-donts{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.ty-dr{display:grid;grid-template-columns:7mm minmax(0,1fr);gap:2.6mm;padding:2.2mm 0;border-bottom:.5pt solid var(--line)}
.ty-dr:last-child{border-bottom:0}
.ty-dr>b{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--cinnabar);line-height:1.9}
.ty-dr-k{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.5}
.ty-dr-p{margin:.6mm 0 0;font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.ty-dr-em{display:block;margin-top:.5mm;font-style:normal;font-size:6.8pt;color:var(--faint)}
@media screen and (max-width:760px){
 .tz-meta,.tz-win,.tz-six,.tz-qa,.ty-suan,.ty-gongs{grid-template-columns:1fr 1fr}
 .tz-lrow{grid-template-columns:15mm 1fr;row-gap:1mm}
 .tz-lrow.head{display:none}
 .tz-ls{grid-column:1}.tz-pos{grid-column:2}
 .tz-main{grid-column:1/-1}
 .tz-tags{grid-column:1/-1}
 .tz-img{grid-column:1/-1;border-top:.5pt solid var(--line2);padding-top:1mm}
 .tz-mh-top{grid-template-columns:1fr;gap:2mm}
 .tz-mh-arrow{display:none}
 .tz-mh-side{border-left:0;border-top:.5pt solid var(--line);padding-left:0;padding-top:1.4mm;display:grid;grid-template-columns:1fr 1fr;gap:1.4mm 4mm}
 .tz-mh-facts{grid-template-columns:1fr}
 .tz-windows,.tz-trials,.tz-nodes,.ty-suan,.ty-cats{grid-template-columns:1fr}
 .tz-says,.tz-risks,.tz-verify,.ty-duel,.ty-gates,.ty-cures,.ty-checks,.ty-wufu,.tz-gloss{grid-template-columns:1fr}
 .tz-sec-rows{grid-template-columns:1fr}
 .ty-gongs{grid-template-columns:1fr 1fr}
}
"""


# ---------------- 共用：七级评级阶梯 ----------------

def _render_grades(soup, kw):
    el = _sec(soup, kw, "tb-kv")
    if el is None:
        return
    items = _kv_items(el)
    if not items:
        return
    rows = []
    for lab, val, note in items:
        raw_lab = lab
        lp = strip_tags(lab).strip()
        nt = strip_tags(note).strip()
        cur = ("<b" in raw_lab) or ("本档" in nt) or ("本日" in nt) or ("✓" in nt)
        tag = "本档" if "本档" in nt else ("本日" if "本日" in nt else ("当前" if cur else ""))
        tag_html = f'<em class="at-gr-now">{esc(tag)}</em>' if tag else ""
        note_html = "" if nt in ("", "—", "—（差两处硬煞）") else note
        rows.append(
            f'<div class="at-gr{" current" if cur else ""}">'
            f'<div class="at-gr-name"><b>{esc(lp)}</b>{tag_html}</div>'
            f'<div class="at-gr-crit">{val}</div>'
            f'<div class="at-gr-note">{note_html}</div></div>')
    replace(el, f'<div class="at-grades">{"".join(rows)}</div>')


def _plain_chips(val, cls="zr-chip"):
    parts = [x.strip() for x in re.split(r"[、,，]", strip_tags(val)) if x.strip()]
    return "".join(f'<span class="{cls}">{esc(x)}</span>' for x in parts), len(parts)


# ---------------- 10 择日 ----------------

def _zeri(soup):
    _run_terms(soup)
    # 1.2 日课全量 → 四柱 + 历法档案
    el = _sec(soup, "1.2", "tb-kv")
    items = _kv_items(el)
    if items:
        pillar_map = {}
        facts = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            if lp in ("年柱", "月柱", "时柱"):
                pillar_map[lp] = strip_tags(val).strip()
            elif lp == "干支":
                pillar_map["日柱"] = strip_tags(val).strip()
            else:
                facts.append((lp, val, note))
        pills = []
        for name in ("年柱", "月柱", "日柱", "时柱"):
            if name in pillar_map:
                pills.append(f'<div class="zr-pill{" day" if name == "日柱" else ""}">'
                             f'<i>{esc(name)}</i><b>{esc(pillar_map[name])}</b></div>')
        fh = []
        for lp, val, note in facts:
            nt = f'<em>{note}</em>' if strip_tags(note).strip() not in ("", "—", "、") else ""
            fh.append(f'<div class="zr-fact"><i>{esc(lp)}</i><span>{val}{nt}</span></div>')
        replace(el, f'<div class="zr-dayu"><div class="zr-pillars">{"".join(pills)}</div>'
                    f'<div class="zr-dayu-grid">{"".join(fh)}</div></div>')
    # 1.3 吉神凶煞 → 两类名录
    el = _sec(soup, "1.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        groups = {"ji": [], "xiong": []}
        for key, fields in recs:
            g = "xiong" if "凶" in strip_tags(key) else "ji"
            name = strip_tags(_fget(fields, "名")).strip()
            src = strip_tags(_fget(fields, "出处")).strip()
            what = strip_tags(_fget(fields, "主事")).strip()
            rel = _fget(fields, "与本问关系")
            groups[g].append(
                f'<article class="zr-sp"><div class="zr-sp-top"><b>{esc(name)}</b>'
                f'{f"<em>{esc(what)}</em>" if what else ""}</div>'
                f'<p class="zr-sp-rel">{rel}</p>'
                f'{f"<span class=zr-sp-src>{esc(src)}</span>" if src else ""}</article>')
        cols = []
        for g, title in (("ji", "吉神"), ("xiong", "凶煞")):
            if groups[g]:
                cols.append(f'<section class="zr-sp-col {g}"><header><b>{title}</b>'
                            f'<span>{len(groups[g])} 位</span></header>'
                            f'{"".join(groups[g])}</section>')
        if cols:
            replace(el, f'<div class="zr-spirits">{"".join(cols)}</div>')
    # 1.4 时空四件
    el = _sec(soup, "1.4", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            if not fields:
                continue
            lead_lab, lead_val = fields[0]
            rest = fields[1:]
            alltxt = strip_tags(title + " " + lead_val + " " + " ".join(v for _, v in fields))
            bad = "直撞" in alltxt or "必安床" in alltxt
            rows = "".join(
                f'<div class="zr-fc-row"><i>{esc(strip_tags(k))}</i><span>{v}</span></div>'
                for k, v in rest)
            cards.append(
                f'<article class="zr-fc{" bad" if bad else ""}"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="zr-fc-lead">{lead_val}</div>{rows}</article>')
        if cards:
            replace(el, f'<div class="zr-four">{"".join(cards)}</div>')
    # 1.5 口径校准
    el = _sec(soup, "1.5", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            a = _fget(fields, "盘面口径")
            b = _fget(fields, "原文口径")
            d = _fget(fields, "差在哪")
            cards.append(
                f'<article class="zr-cal-card"><div class="zr-cal-head">'
                f'<b>{esc(strip_tags(title))}</b><em>口径分歧</em></div>'
                f'<div class="zr-cal-pair">'
                f'<div class="zr-cal-a"><i>盘面口径</i>{a}</div>'
                f'<div class="zr-cal-b"><i>原文口径</i>{b}</div></div>'
                f'<p class="zr-cal-d"><i>差在哪</i>{d}</p></article>')
        replace(el, f'<div class="zr-cal">{"".join(cards)}</div>')
    # 1.6 宜忌
    el = _sec(soup, "1.6", "tb-kv")
    items = _kv_items(el)
    if items:
        panels = []
        for lab, val, _n in items:
            lp = strip_tags(lab).strip()
            good = "宜" in lp and "忌" not in lp
            chips, n = _plain_chips(val)
            panels.append(
                f'<section class="zr-yj {"good" if good else "bad"}"><header>'
                f'<b>{esc(lp)}</b><span>{n} 项</span></header>'
                f'<div class="zr-chips">{chips}</div></section>')
        replace(el, f'<div class="zr-yiji">{"".join(panels)}</div>')
    # 1.7 十二时辰
    el = _sec(soup, "1.7", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cells = []
        for key, fields in recs:
            name = strip_tags(key).strip()
            t = strip_tags(_fget(fields, "时间")).strip()
            gz = strip_tags(_fget(fields, "时柱")).strip()
            jx = strip_tags(_fget(fields, "吉凶")).strip()
            if "凶" in jx:
                tone, stamp = "xiong", "凶"
            elif "吉" in jx:
                tone, stamp = "ji", "吉"
            else:
                tone, stamp = "", "平"
            cells.append(
                f'<article class="zr-hc {tone}"><div class="zr-hc-h"><b>{esc(name)}</b>'
                f'<em>{esc(gz)}</em></div><span class="zr-hc-time">{esc(t)}</span>'
                f'<em class="zr-hc-j">{esc(stamp)}</em></article>')
        replace(el, f'<div class="zr-hours">{"".join(cells)}</div>')
    # 1.8 综合评分构成 → 分项瀑布
    el = _sec(soup, "1.8", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = []
        for key, fields in recs:
            label = strip_tags(key).strip()
            delta = strip_tags(_fget(fields, "加减")).strip()
            cum_raw = strip_tags(_fget(fields, "累计")).strip()
            basis = _fget(fields, "依据")
            m = re.search(r"-?\d+", cum_raw)
            cum = int(m.group(0)) if m else 0
            pct = max(0, min(100, cum))
            total = "合计" in label or "综合" in label or "总分" in label
            if total:
                cls = " total"
            elif delta.startswith("-") or "−" in delta:
                cls = " down"
            else:
                cls = " up"
            dshow = delta if (not total and delta not in ("", "—")) else ("合计" if total else delta)
            rows.append(
                f'<article class="zr-srow{cls}"><div class="zr-sh">'
                f'<b>{esc(label)}</b><em class="zr-delta">{esc(dshow)}</em></div>'
                f'<div class="zr-track"><i style="width:{pct}%"></i></div>'
                f'<div class="zr-sn"><b>{cum}</b><em>累计</em></div>'
                f'<p class="zr-sw"><i>依据</i>{basis}</p></article>')
        replace(el, f'<div class="zr-score">{"".join(rows)}</div>')
    # 4.2 宜忌总断
    el = _sec(soup, "4.2", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, _n in items:
            lp = strip_tags(lab).strip()
            stamp = lp.replace("本日", "")
            if stamp == "宜":
                tone = "good"
            elif stamp == "忌":
                tone = "bad"
            elif "不可退" in stamp:
                tone = "bad"
            else:
                tone = "mid"
            if stamp in ("宜", "忌"):
                chips, _ = _plain_chips(val, "zr-chip")
                body = f'<div class="zr-chips">{chips}</div>'
            else:
                body = val
            cards.append(
                f'<article class="zr-vd {tone}"><header><b>{esc(lp)}</b>'
                f'<em>{esc(stamp)}</em></header>'
                f'<div class="zr-vd-body">{body}</div></article>')
        replace(el, f'<div class="zr-verdict">{"".join(cards)}</div>')
    # 4.3 七级评级
    _render_grades(soup, "4.3")
    # 5.1 日课四柱各一句
    el = _sec(soup, "5.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            name = strip_tags(title).strip()
            gz = strip_tags(_fget(fields, "干支")).strip()
            rd = _fget(fields, "一句读法")
            ji = _fget(fields, "合忌")
            day = " day" if "日柱" in name else ""
            cards.append(
                f'<article class="zr-p4{day}"><header><b>{esc(name)}</b></header>'
                f'<div class="zr-p4-gz">{esc(gz)}</div>'
                f'<div class="zr-p4-rd"><i>一句读法</i>{rd}</div>'
                f'<p class="zr-p4-ji"><i>与婚嫁的合忌</i>{ji}</p></article>')
        replace(el, f'<div class="zr-pillars4">{"".join(cards)}</div>')
    # 6.1 三套口径打架
    el = _sec(soup, "6.1", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            vp = strip_tags(val).strip()
            if "硬忌" in vp or "诸事不宜" in vp:
                stamp, tone = "硬忌", "bad"
            elif "盘面" in vp and "原文" in vp:
                stamp, tone = "两说", "mid"
            else:
                stamp, tone = "口径", ""
            cards.append(
                f'<article class="zr-cl {tone}"><header><b>{esc(lp)}</b>'
                f'<em>{esc(stamp)}</em></header><p>{val}</p>'
                f'{f"<span>{note}</span>" if strip_tags(note).strip() not in ("", "、", "—") else ""}</article>')
        replace(el, f'<div class="zr-clash">{"".join(cards)}</div>')
    # 6.2 月破与三煞宽严两说
    el = _sec(soup, "6.2", "tb-kv")
    items = _kv_items(el)
    if items:
        topics = []
        grouped = {}
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            m = re.match(r"^(严说|宽说)[（(](.+?)[）)]$", lp)
            if m:
                stance, topic = m.group(1), m.group(2)
            else:
                stance, topic = lp, "总说"
            grouped.setdefault(topic, []).append((stance, val, note))
            if topic not in topics:
                topics.append(topic)
        cols = []
        for topic in topics:
            panels = []
            for stance, val, note in grouped[topic]:
                cls = "strict" if "严" in stance else "loose"
                tag = "从严兜底" if cls == "strict" else "从宽可用"
                panels.append(
                    f'<div class="zr-wp {cls}"><div class="zr-wp-top">'
                    f'<b>{esc(stance)}</b><em>{tag}</em></div>'
                    f'<p>{val}</p>{f"<span>{note}</span>" if note else ""}</div>')
            cols.append(
                f'<section class="zr-wide-col"><h4>{esc(topic)}</h4>{"".join(panels)}</section>')
        replace(el, f'<div class="zr-wide">{"".join(cols)}</div>')
    # 6.3 危日吉凶四家口径
    el = _sec(soup, "6.3", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            vp = strip_tags(val).strip()
            if "凶" in vp and "吉" not in vp:
                stamp, tone = "凶", "xiong"
            elif "吉" in vp:
                stamp, tone = "吉", "ji"
            else:
                stamp, tone = "两说", ""
            cards.append(
                f'<article class="zr-sc {tone}"><header><b>{esc(strip_tags(lab))}</b>'
                f'<em>{stamp}</em></header><p>{val}</p>'
                f'{f"<span>{note}</span>" if strip_tags(note).strip() not in ("", "、", "—") else ""}</article>')
        replace(el, f'<div class="zr-schools">{"".join(cards)}</div>')
    # 6.4 官修 vs 民俗
    el = _sec(soup, "6.4", "rec-list")
    _render_says(el, _rec_items(el))
    # 8.2 三档候选日
    el = _sec(soup, "8.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            stage = strip_tags(key).strip()
            date = strip_tags(_fget(fields, "日期")).strip()
            gz = strip_tags(_fget(fields, "干支")).strip()
            script = _fget(fields, "脚本")
            orig = _fget(fields, "原文口径")
            good = _fget(fields, "关键吉神")
            bad = _fget(fields, "关键凶煞")
            verdict = _fget(fields, "判", default=_fget(fields, "判"))
            if "推荐" in stage:
                tone, stamp = "top", "首推"
            elif "备选" in stage:
                tone, stamp = "good", "备选"
            else:
                tone, stamp = "bad", "止"
            okb = "可用" in strip_tags(verdict) and "不可" not in strip_tags(verdict)
            vcls = " ok" if okb else ""
            cards.append(
                f'<article class="zr-cand {tone}"><header><b>{esc(stage)}</b>'
                f'<em>{stamp}</em></header>'
                f'<div class="zr-cand-date"><b>{esc(date)}</b><em>{esc(gz)}</em></div>'
                f'<div class="zr-cand-row"><i>建除·黄道 · 脚本</i><span>{script}</span></div>'
                f'<div class="zr-cand-row"><i>建除·黄道 · 原文</i><span>{orig}</span></div>'
                f'<div class="zr-cand-split"><p class="good"><i>吉神</i>{good}</p>'
                f'<p class="bad"><i>凶煞忌</i>{bad}</p></div>'
                f'<p class="zr-cand-verdict"><i>判</i><b class="{vcls.strip()}">{verdict}</b></p></article>')
        replace(el, f'<div class="zr-cands">{"".join(cards)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")


# ---------------- 11 风水 ----------------

_FS_YOU_ORDER = ["巽", "离", "坤", "震", None, "兑", "艮", "坎", "乾"]
_FS_FLY_ORDER = ["东南", "正南", "西南", "正东", "中央", "正西", "东北", "正北", "西北"]


def _fengshui(soup):
    _run_terms(soup)
    # 1.3 游年九星 → 八宅九宫游年图
    el = _sec(soup, "1.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        by_gua = {}
        for key, fields in recs:
            kp = strip_tags(key).strip()
            m = re.match(r"^(.+?)[（(](.+?)[）)]$", kp)
            direction, gua = (m.group(1), m.group(2)) if m else (kp, kp)
            by_gua[gua] = (direction, fields)
        house = "本宅"
        try:
            hd = find_head(soup, "1.3")
            mh = re.search(r"([乾兑离震巽坎艮坤]宅)", txt(hd))
            if mh:
                house = mh.group(1)
        except Exception:
            pass
        cells = []
        for gua in _FS_YOU_ORDER:
            if gua is None:
                cells.append(f'<div class="fs-center"><i>本宅</i><b>{esc(house)}</b>'
                             f'<span>游年静态盘</span></div>')
                continue
            if gua not in by_gua:
                continue
            direction, fields = by_gua[gua]
            fm = [(strip_tags(k), v) for k, v in fields]
            star = strip_tags(_fget(fm, "游年九星")).strip()
            jx = strip_tags(_fget(fm, "吉凶")).strip()
            mean = _fget(fm, "含义")
            wx = strip_tags(_fget(fm, "五行")).strip()
            basis = strip_tags(_fget(fm, "依据")).strip()
            tone = "xiong" if "凶" in jx else "ji"
            cells.append(
                f'<article class="fs-ycell {tone}"><div class="fs-ycell-h">'
                f'<b>{esc(direction)}</b><span>{esc(gua)}</span>'
                f'<em>{esc(jx)}</em></div>'
                f'<div class="fs-ycell-star">{esc(star)}</div>'
                f'<p>{mean}</p>'
                f'<div class="fs-ycell-meta"><span><i>五行</i><b>{esc(wx)}</b></span>'
                f'{f"<span><i>据</i>{esc(basis)}</span>" if basis else ""}</div></article>')
        if cells:
            replace(el, f'<div class="fs-you">{"".join(cells)}</div>')
    # 1.4 流年飞星 → 九宫飞星图
    el = _sec(soup, "1.4", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        by_dir = {}
        for key, fields in recs:
            by_dir[strip_tags(key).replace(" ", "").strip()] = fields
        cells = []
        for pos, direction in enumerate(_FS_FLY_ORDER):
            if direction not in by_dir:
                continue
            fm = [(strip_tags(k), v) for k, v in by_dir[direction]]
            no = strip_tags(_fget(fm, "飞星号")).strip()
            star = strip_tags(_fget(fm, "星名")).strip()
            wx = strip_tags(_fget(fm, "五行")).strip()
            jx = strip_tags(_fget(fm, "吉凶")).strip()
            mean = _fget(fm, "含义")
            tone = "xiong" if "凶" in jx else "ji"
            center = " center" if direction == "中央" else ""
            cells.append(
                f'<article class="fs-fcell {tone}{center}"><div class="fs-fcell-h">'
                f'<b>{esc(direction)}</b><span>飞星 {esc(no)}</span></div>'
                f'<div class="fs-fcell-star">{esc(star)}</div>'
                f'<div class="fs-fcell-wx"><em>{esc(jx)}</em><span>五行 · {esc(wx)}</span></div>'
                f'<p>{mean}</p></article>')
        if cells:
            replace(el, f'<div class="fs-fly">{"".join(cells)}</div>')
    # 1.5 煞气全量
    el = _sec(soup, "1.5", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            fm = [(strip_tags(k), v) for k, v in fields]
            sha = strip_tags(_fget(fm, "煞")).strip()
            place = strip_tags(_fget(fm, "方位")).strip()
            mean = _fget(fm, "含义")
            fix = _fget(fm, "化解")
            basis = strip_tags(_fget(fm, "依据")).strip().strip("；; ")
            cards.append(
                f'<article class="fs-sha-c"><header><b>{esc(sha)}</b>'
                f'<em>{esc(place)}</em></header>'
                f'<p>{mean}</p>'
                f'<div class="fs-sh-res"><i>化解</i>{fix}</div>'
                f'{f"<span>{esc(basis)}</span>" if basis else ""}</article>')
        replace(el, f'<div class="fs-sha">{"".join(cards)}</div>')
    # 5.1 四派并行
    el = _sec(soup, "5.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            take = _fget(fields, "取谁")
            tp = strip_tags(take).strip()
            if "部分取" in tp:
                tone, stamp = "part", "部分取"
            elif tp.startswith("取") or tp.startswith("取——"):
                tone, stamp = "take", "取"
            elif tp.startswith("不") or "不取" in tp:
                tone, stamp = "off", "不取"
            else:
                tone, stamp = "", (tp[:4] if tp else "")
            rows = "".join(
                f'<div class="fs-sec-row"><i>{esc(strip_tags(k))}</i><span>{v}</span></div>'
                for k, v in fields if "取谁" not in strip_tags(k))
            footer = f'<div class="fs-sec-take"><i>取谁</i>{take}</div>' if take else ""
            st = f'<em>{esc(stamp)}</em>' if stamp else ""
            cards.append(
                f'<article class="fs-sec {tone}"><header><b>{title}</b>{st}</header>'
                f'{rows}{footer}</article>')
        replace(el, f'<div class="fs-sects">{"".join(cards)}</div>')
    # 5.2 流年飞星起法分歧
    el = _sec(soup, "5.2", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            a = _fget(fields, "排盘")
            b = _fget(fields, "另一派")
            d = _fget(fields, "差在哪")
            cards.append(
                f'<article class="fs-diff"><header><b>{title}</b></header>'
                f'<div class="fs-drow"><i>排盘</i><span>{a}</span></div>'
                f'<div class="fs-drow alt"><i>另派</i><span>{b}</span></div>'
                f'<p class="fs-dwhy"><i>差在哪</i>{d}</p></article>')
        replace(el, f'<div class="fs-diffs">{"".join(cards)}</div>')
    # 4.2 方位吉凶总断 → 游年 × 流年叠加阵列
    el = _sec(soup, "4.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            direction = strip_tags(key).strip()
            you = _fget(fields, "游年")
            liu = _fget(fields, "流年")
            summ = _fget(fields, "叠加结论")
            use = _fget(fields, "取用")
            sp = strip_tags(summ).strip()
            tag = re.split(r"[·・]", sp)[0].strip() if sp else ""
            if "冲突" in sp:
                tone = "mid"
            elif "大凶" in sp or ("凶" in tag and "吉" not in tag):
                tone = "bad"
            elif "吉" in sp:
                tone = "good"
            else:
                tone = "mid"
            cards.append(
                f'<article class="fs-ov {tone}"><header><b>{esc(direction)}</b>'
                f'<em>{esc(tag)}</em></header>'
                f'<div class="fs-ov-row"><i>游年</i><span>{you}</span></div>'
                f'<div class="fs-ov-row"><i>流年</i><span>{liu}</span></div>'
                f'<p class="fs-ov-sum">{summ}</p>'
                f'<p class="fs-ov-use"><i>取用</i>{use}</p></article>')
        replace(el, f'<div class="fs-overlay">{"".join(cards)}</div>')
    # 4.3 七级评级 + 分项得分
    _render_grades(soup, "4.3")
    el = _sec(soup, "4.3", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            vp = strip_tags(val).strip()
            m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", vp)
            if m:
                num, den = float(m.group(1)), float(m.group(2)) or 1.0
                pct = max(0, min(100, round(num / den * 100)))
                track = f'<div class="fs-strack"><i style="width:{pct}%"></i></div>'
                cls = ""
            else:
                track = ""
                cls = " raw"
            rows.append(
                f'<article class="fs-srow{cls}"><div class="fs-sh">'
                f'<b>{esc(lp)}</b><span class="fs-snum">{esc(vp)}</span></div>'
                f'{track}<p class="fs-snote">{note}</p></article>')
        replace(el, f'<div class="fs-scores">{"".join(rows)}</div>')
    # 确定性标注 → 双列确定性清单
    el = _sec(soup, "确定性标注", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            bt = txt(badge).strip() if badge else ""
            m = re.match(r"^([^（(，,]+)", bt)
            verdict = m.group(1).strip() if m else bt
            sub = re.sub(r"^[^（(]*", "", bt).strip()
            if "矛盾" in verdict or "冲突" in verdict:
                tone = "doubt"
            elif "不确定" in verdict:
                tone = "pending"
            elif "确定" in verdict:
                tone = "ok"
            else:
                tone = "pending"
            rows = []
            for sp in vd.select(".tb-rc-body span"):
                i = sp.find("i")
                k = re.sub(r"[（(].*?[）)]", "", strip_tags(txt(i))).strip()
                rows.append(f'<div class="fs-ct-row"><i>{esc(k)}</i>'
                            f'<span>{field_val(sp)}</span></div>')
            cards.append(
                f'<article class="fs-ct {tone}"><header><b>{esc(title)}</b>'
                f'<em>{esc(verdict or "标注")}</em></header>{"".join(rows)}</article>')
        if cards:
            replace(el, f'<div class="fs-certs">{"".join(cards)}</div>')
    # 8.1 三段
    el = _sec(soup, "8.1", "rec-list")
    items = _rec_items(el)
    if items:
        stages = []
        for title, fields in items:
            combo = strip_tags(_fget(fields, "飞星组合")).strip()
            read = _fget(fields, "读法")
            stages.append({"k": esc(strip_tags(title).strip()), "val": "",
                           "meta": f"飞星组合 · {esc(combo)}" if combo else "", "body": read})
        _render_stages(el, stages)
    # 9.1 趋吉
    el = _sec(soup, "9.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            do = _fget(fields, "做什么")
            put = _fget(fields, "摆什么")
            why = _fget(fields, "依据")
            chips, _ = _plain_chips(put, "")
            chips = chips.replace('<span class="">', '<span>')
            cards.append(
                f'<article class="fs-adv good"><header><b>{title}</b></header>'
                f'<p class="fs-adv-main"><i>做什么</i>{do}</p>'
                f'<div class="fs-adv-chips">{chips}</div>'
                f'<p class="fs-adv-why"><i>依据</i>{why}</p></article>')
        replace(el, f'<div class="fs-advice">{"".join(cards)}</div>')
    # 9.2 避凶
    el = _sec(soup, "9.2", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            avoid = _fget(fields, "忌讳")
            fix = _fget(fields, "化解")
            why = _fget(fields, "依据")
            cards.append(
                f'<article class="fs-adv bad"><header><b>{title}</b></header>'
                f'<p class="fs-adv-main"><i>忌讳</i>{avoid}</p>'
                f'<p class="fs-adv-res"><i>化解</i>{fix}</p>'
                f'<p class="fs-adv-why"><i>依据</i>{why}</p></article>')
        replace(el, f'<div class="fs-advice">{"".join(cards)}</div>')


# ---------------- 12 投资占验 ----------------

_TZ_SYM = {"天": "乾", "泽": "兑", "火": "离", "雷": "震", "风": "巽",
           "水": "坎", "山": "艮", "地": "坤"}


def _tz_trigrams(plain):
    """从「巽为风（巽上 巽下）」或「风山渐」解析 (卦名, 上卦, 下卦)。"""
    t = strip_tags(plain).strip()
    m = re.match(r"^(.+?)[（(](.+?)上\s*(.+?)下[）)]", t)
    if m:
        return m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
    for ch in (" ", "："):
        if ch in t and len(t.split(ch)) >= 2:
            t = t.split(ch)[0]
    if len(t) >= 2 and t[0] in _TZ_SYM and t[1] in _TZ_SYM:
        return t, _TZ_SYM[t[0]], _TZ_SYM[t[1]]
    return t, "", ""


def _touzi(soup):
    _run_terms(soup)
    # 0.2 七术像什么
    el = _sec(soup, "0.2", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            cards.append(
                f'<article class="tz-mtc"><header><i>{esc(strip_tags(lab))}</i></header>'
                f'<b>{val}</b><p>{note}</p></article>')
        replace(el, f'<div class="tz-meta">{"".join(cards)}</div>')
    # 1.2 六爻全量表 → 持仓六爻谱
    el = _sec(soup, "1.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = ['<div class="tz-lrow head"><span>六神</span><span>爻位 · 爻画</span>'
                '<span>六亲 · 干支</span><span>世应 · 标记</span><span>盘面读法</span></div>']
        for key, fields in recs:
            pos = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            ls = strip_tags(_fget(fm, "六神")).strip()
            yh = strip_tags(_fget(fm, "爻画")).strip()
            main_raw = strip_tags(_fget(fm, "六亲")).strip()
            parts = main_raw.replace("·", " ").split(None, 1)
            lq = parts[0] if parts else main_raw
            gz = parts[1] if len(parts) > 1 else ""
            sy = strip_tags(_fget(fm, "世应")).strip()
            mark = strip_tags(_fget(fm, "标记")).strip()
            read = strip_tags(_fget(fm, "盘面读法")).strip()
            tags = []
            for tk in [x for x in re.split(r"[\s、,，/／]+", sy + " " + mark) if x]:
                if tk in ("—", "-", "·"):
                    continue
                if tk == "世":
                    tags.append('<i class="ly-tag shi">世</i>')
                elif tk == "应":
                    tags.append('<i class="ly-tag ying">应</i>')
                elif re.search(r"破|冲|空|墓|伏", tk):
                    tags.append(f'<i class="ly-tag warn">{esc(tk)}</i>')
                else:
                    tags.append(f'<i class="ly-tag">{esc(tk)}</i>')
            yao = ('<div class="tz-yao"><i></i><i></i></div>' if yh == "阳"
                   else '<div class="tz-yao"><i></i><i class="yin"></i></div>')
            rows.append(
                f'<div class="tz-lrow"><span class="tz-ls">{esc(ls)}</span>'
                f'<span class="tz-pos">{yao}<span>{esc(pos)}</span></span>'
                f'<span class="tz-main"><b>{esc(lq)}</b><em>{esc(gz)}</em></span>'
                f'<span class="ly-tags">{"".join(tags)}</span>'
                f'<span class="tz-img">{esc(read)}</span></div>')
        replace(el, f'<div class="tz-lines">{"".join(rows)}</div>')
    # 1.3 梅花全量表 → 卦象牌
    el = _sec(soup, "1.3", "tb-kv")
    items = _kv_items(el)
    if items:
        d = {strip_tags(l).strip(): (v, n) for l, v, n in items}
        ben_name, ben_up, ben_low = _tz_trigrams(d.get("本卦", ("", ""))[0])
        bian_name, bian_up, bian_low = _tz_trigrams(d.get("变卦", ("", ""))[0])
        ben_fig = f'<div class="mh-fig">{_mh_bars(ben_up, ben_low)}</div>' if ben_up and ben_low else ""
        bian_fig = f'<div class="mh-fig">{_mh_bars(bian_up, bian_low)}</div>' if bian_up and bian_low else ""
        ben_sub = f"{ben_up}上 {ben_low}下" if ben_up and ben_low else ""
        bian_sub = f"{bian_up}上 {bian_low}下" if bian_up and bian_low else ""
        side = []
        for key in ("互卦", "动爻", "体用"):
            if key in d:
                v, n = d[key]
                if key == "体用":
                    side.append(f'<div class="tz-mh-item"><i>体用</i>'
                                f'<span>{strip_tags(v)}<br>{n}</span></div>')
                else:
                    extra = f"（{strip_tags(n)}）" if strip_tags(n).strip() and key == "动爻" else ""
                    side.append(f'<div class="tz-mh-item"><i>{key}</i>'
                                f'<b>{esc(strip_tags(v))}{esc(extra)}</b></div>')
        facts = []
        for key in ("起卦", "错综复", "卦气", "评分"):
            if key in d:
                v, n = d[key]
                nt = f'<em>{n}</em>' if strip_tags(n).strip() else ""
                facts.append(f'<div class="tz-mh-f"><i>{key}</i><span>{v}{nt}</span></div>')
        for l, (v, n) in d.items():
            if l not in ("本卦", "互卦", "变卦", "动爻", "体用", "起卦", "错综复", "卦气", "评分"):
                facts.append(f'<div class="tz-mh-f"><i>{esc(l)}</i><span>{v}</span></div>')
        html = (
            f'<div class="tz-meihua"><div class="tz-mh-top">'
            f'<div class="tz-mh-hex"><i>本卦</i>{ben_fig}<b>{esc(ben_name)}</b>'
            f'<em>{esc(ben_sub)}</em></div>'
            f'<div class="tz-mh-arrow">→</div>'
            f'<div class="tz-mh-hex"><i>变卦</i>{bian_fig}<b>{esc(bian_name)}</b>'
            f'<em>{esc(bian_sub)}</em></div>'
            f'<div class="tz-mh-side">{"".join(side)}</div></div>'
            f'<div class="tz-mh-facts">{"".join(facts)}</div></div>')
        replace(el, html)
    # 2.1 五档矩阵 → 时间窗条带
    el = _sec(soup, "2.1", "tb-rcs")
    if el is not None:
        cards = []
        for rc in el.select(".tb-rc"):
            k_el = rc.find(class_="tb-rc-k")
            raw = inner(k_el) if k_el else ""
            key = strip_tags(raw).strip()
            cur = "<b" in raw
            fields = []
            body = rc.find(class_="tb-rc-body")
            if body:
                for sp in body.find_all("span", recursive=False):
                    fields.append((txt(sp.find("i")), field_val(sp)))
            fm = [(strip_tags(k), v) for k, v in fields]
            direc = strip_tags(_fget(fm, "方向")).strip()
            rating = strip_tags(_fget(fm, "评级")).strip()
            conf = strip_tags(_fget(fm, "置信")).strip()
            node = strip_tags(_fget(fm, "关键节点")).strip()
            lq = _fget(fm, "六爻")
            mh = _fget(fm, "梅花")
            if re.search(r"跌|偏弱|走弱", direc):
                tone = "down"
            elif re.search(r"涨|偏强", direc):
                tone = "up"
            else:
                tone = "mid"
            cards.append(
                f'<article class="tz-win{" current" if cur else ""}"><header>'
                f'<b>{esc(key)}</b>{"<em>主判</em>" if cur else ""}</header>'
                f'<div class="tz-win-dir {tone}">{esc(direc)}</div>'
                f'<div class="tz-win-tag"><span>{esc(rating)}</span>'
                f'<span>置信 {esc(conf)}</span>'
                f'<span class="key">节点 {esc(node)}</span></div>'
                f'<div class="tz-win-row"><i>六爻</i><b>{lq}</b></div>'
                f'<div class="tz-win-row"><i>梅花</i><b>{mh}</b></div></article>')
        if cards:
            replace(el, f'<div class="tz-windows">{"".join(cards)}</div>')
    # 2.3 两次试排分歧
    el = _sec(soup, "2.3", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            a = _fget(fields, "单窗")
            b = _fget(fields, "多窗")
            d = _fget(fields, "差在哪")
            cards.append(
                f'<article class="tz-tr"><header><b>{title}</b></header>'
                f'<div class="tz-tr-row"><i>单窗</i><span>{a}</span></div>'
                f'<div class="tz-tr-row alt"><i>多窗</i><span>{b}</span></div>'
                f'<p class="tz-tr-diff"><i>差在哪</i>{d}</p></article>')
        replace(el, f'<div class="tz-trials">{"".join(cards)}</div>')
    # 4.1 六术落点
    el = _sec(soup, "4.1", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            name = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            scope = strip_tags(_fget(fm, "负责档位")).strip()
            real = _fget(fm, "本盘实值")
            direc = strip_tags(_fget(fm, "方向")).strip()
            if re.search(r"跌|偏弱", direc):
                tone = "bad"
            elif re.search(r"涨|偏强", direc):
                tone = "ji"
            else:
                tone = ""
            cards.append(
                f'<article class="tz-sixc {tone}"><header><b>{esc(name)}</b>'
                f'<em>{esc(re.sub(r"[（(].*?[）)]", "", direc).strip() or direc)}</em></header>'
                f'<div class="tz-sixc-meta"><i>负责档位</i>{esc(scope)}</div>'
                f'<p>{real}</p></article>')
        replace(el, f'<div class="tz-six">{"".join(cards)}</div>')
    # 5.2 两说对照
    el = _sec(soup, "5.2", "fc-grid")
    _render_says(el, _fc_items(el))
    # 7.1 方向断语
    el = _sec(soup, "7.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            no = strip_tags(title).strip()
            main = _fget(fields, "断语")
            why = _fget(fields, "依据")
            conf = strip_tags(_fget(fields, "置信")).strip()
            ccls = " hi" if conf == "高" else (" mid" if conf == "中" else "")
            wp = strip_tags(why).strip().strip("、；;，, ")
            why_html = (f'<p class="tz-say-why"><i>依据</i>{why}</p>'
                        if wp and len(wp) > 1 else "")
            cards.append(
                f'<article class="tz-say"><header><b>{esc(no)}</b>'
                f'<em class="{ccls.strip()}">置信 {esc(conf)}</em></header>'
                f'<p class="tz-say-main">{main}</p>{why_html}</article>')
        replace(el, f'<div class="tz-says">{"".join(cards)}</div>')
    # 7.2 风险断语
    el = _sec(soup, "7.2", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            sig = _fget(fields, "风险信号")
            lv = strip_tags(_fget(fields, "等级")).strip()
            form = _fget(fields, "现实形态")
            tone = "high" if "高" in lv else ("mid" if "中" in lv else "")
            cards.append(
                f'<article class="tz-risk {tone}"><header><b>{sig}</b>'
                f'<em>等级 {esc(lv)}</em></header><p>{form}</p></article>')
        odd = " odd" if len(cards) % 2 else ""
        replace(el, f'<div class="tz-risks{odd}">{"".join(cards)}</div>')
    # 7.3 数据交叉验证
    el = _sec(soup, "7.3", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, _n in items:
            vp = strip_tags(val).strip()
            none = any(k in vp for k in ("未取到", "不适用", "未接入"))
            cards.append(
                f'<article class="tz-vf{" none" if none else ""}"><header>'
                f'<i>{esc(strip_tags(lab))}</i></header><div>{val}</div></article>')
        replace(el, f'<div class="tz-verify">{"".join(cards)}</div>')
    # 8.1 五个观察节点
    el = _sec(soup, "8.1", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            classes = vd.get("class") or []
            tone = " ji" if "ji" in classes else ""
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            cond = inner(badge) if badge else ""
            fields = []
            for sp in vd.select(".tb-rc-body span"):
                fields.append((txt(sp.find("i")), field_val(sp)))
            see = _fget(fields, "看什么")
            basis = _fget(fields, "依据")
            bp = strip_tags(basis).strip().strip("、；;，, ")
            rows = f'<div class="tz-node-row"><i>看什么</i>{see}</div>'
            if bp and len(bp) > 1:
                rows += f'<div class="tz-node-row"><i>依据</i>{basis}</div>'
            cards.append(
                f'<article class="tz-node{tone}"><div class="tz-node-k">{esc(title)}</div>'
                f'<p class="tz-node-cond">{cond}</p>{rows}</article>')
        if cards:
            replace(el, f'<div class="tz-nodes">{"".join(cards)}</div>')
    # 9.1 术数能回答的三件事
    el = _sec(soup, "9.1", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            ans = _fget(fields, "本盘答案")
            why = _fget(fields, "依据")
            wp = strip_tags(why).strip().strip("、；;，, ")
            why_html = f'<p class="tz-qac-why"><i>依据</i>{why}</p>' if wp and len(wp) > 1 else ""
            cards.append(
                f'<article class="tz-qac"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<p class="tz-qac-ans">{ans}</p>{why_html}</article>')
        replace(el, f'<div class="tz-qa">{"".join(cards)}</div>')
    # 10.3 板块五行
    el = _sec(soup, "10.3", "tb-kv")
    items = _kv_items(el)
    if items:
        lead = ""
        two = ""
        rows = []
        for lab, val, _n in items:
            lp = strip_tags(lab).strip()
            if "标的行业" in lp:
                lead = f'<div class="tz-sec-lead"><i>{esc(lp)}</i><b>{val}</b></div>'
            elif "归行" in lp:
                two = f'<div class="tz-sec-two"><i>{esc(lp)}</i>{val}</div>'
            else:
                rows.append(f'<div class="tz-sec-row"><i>{esc(lp)}</i><span>{val}</span></div>')
        replace(el, f'<div class="tz-sector">{lead}{two}'
                    f'<div class="tz-sec-rows">{"".join(rows)}</div></div>')
    # 11.1 术语表
    el = _sec(soup, "11.1", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, _n in items:
            rows.append(f'<div class="tz-gl"><i>{esc(strip_tags(lab))}</i><span>{val}</span></div>')
        replace(el, f'<div class="tz-gloss">{"".join(rows)}</div>')


# ---------------- 13 太乙神数 ----------------

def _taiyi(soup):
    _run_terms(soup)
    # 2.1 主客定算
    el = _sec(soup, "2.1", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            name = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            num = strip_tags(_fget(fm, "数")).strip()
            rows = []
            for k, v in fm:
                if k in ("数", "意义"):
                    continue
                rows.append(f'<div class="ty-sc-row"><i>{esc(k)}</i><span>{v}</span></div>')
            why = _fget(fm, "意义")
            tone = "zhu" if "主" in name else ("ke" if "客" in name else "ding")
            cards.append(
                f'<article class="ty-sc {tone}"><header><b>{esc(name)}</b></header>'
                f'<div class="ty-sc-num"><b>{esc(num)}</b><em>算数</em></div>'
                f'{"".join(rows)}'
                f'<p class="ty-sc-why"><i>意义</i>{why}</p></article>')
        replace(el, f'<div class="ty-suan">{"".join(cards)}</div>')
    # 2.2 三才五福
    el = _sec(soup, "2.2", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            item = _fget(fields, "项")
            state = _fget(fields, "本盘状态")
            why = _fget(fields, "意义")
            cards.append(
                f'<article class="ty-wf"><header><b>{esc(strip_tags(title))}</b>'
                f'<span>{esc(strip_tags(item))}</span></header>'
                f'<div class="ty-wf-state">{state}</div>'
                f'<p class="ty-wf-why"><i>意义</i>{why}</p></article>')
        odd = " odd" if len(cards) % 2 else ""
        replace(el, f'<div class="ty-wufu{odd}">{"".join(cards)}</div>')
    # 2.3 八门八宫旺衰
    el = _sec(soup, "2.3", "tb-rcs")
    if el is not None:
        cards = []
        for rc in el.select(".tb-rc"):
            k_el = rc.find(class_="tb-rc-k")
            raw = inner(k_el) if k_el else ""
            key = strip_tags(raw).strip()
            cur = "<b" in raw
            fields = []
            body = rc.find(class_="tb-rc-body")
            if body:
                for sp in body.find_all("span", recursive=False):
                    fields.append((txt(sp.find("i")), field_val(sp)))
            fm = [(strip_tags(k), v) for k, v in fields]
            wx = strip_tags(_fget(fm, "宫五行")).strip()
            state = strip_tags(_fget(fm, "旺衰")).strip()
            rel = strip_tags(_fget(fm, "太乙相关")).strip()
            bai = _fget(fm, "白话")
            if state in ("旺",):
                tone = " wang"
            elif state in ("没", "死", "囚"):
                tone = " si"
            else:
                tone = ""
            cur_cls = " cur" if cur else ""
            tag = f'<em>{esc(rel)}</em>' if rel and rel not in ("—", "-") else ""
            cards.append(
                f'<article class="ty-gc{tone}{cur_cls}"><header><b>{esc(key)}</b>'
                f'<span>五行 · {esc(wx)}</span></header>'
                f'<div class="ty-gc-h"><b>{esc(state)}</b>{tag}</div>'
                f'<p>{bai}</p></article>')
        if cards:
            replace(el, f'<div class="ty-gongs">{"".join(cards)}</div>')
    # 5.1 主客评级
    el = _sec(soup, "5.1", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            name = strip_tags(title).strip()
            grade = strip_tags(_fget(fields, "评级")).strip()
            score = strip_tags(_fget(fields, "得分")).strip()
            m = re.match(r"^\s*([\d.]+)\s*/\s*([\d.]+)", score)
            num, den = (m.group(1), m.group(2)) if m else (score, "")
            idx = _fget(fields, "一级指标")
            why = _fget(fields, "为什么")
            tone = "ke" if "客" in name else "zhu"
            cards.append(
                f'<article class="ty-dc {tone}"><header><b>{esc(name)}</b>'
                f'<em>{esc(grade)}</em></header>'
                f'<div class="ty-dc-score"><b>{esc(num)}</b>'
                f'<em>/ {esc(den)}</em></div>'
                f'<div class="ty-dc-row"><i>一级指标（5 项）</i>{idx}</div>'
                f'<div class="ty-dc-row"><i>为什么</i>{why}</div></article>')
        replace(el, f'<div class="ty-duel">{"".join(cards)}</div>')
    # 模块 A 七格详判
    el = _sec(soup, "模块 A", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            bt = txt(badge).strip() if badge else ""
            hit = ("成立" in bt and "不成立" not in bt)
            fields = []
            for sp in vd.select(".tb-rc-body span"):
                fields.append((txt(sp.find("i")), field_val(sp)))
            cond = _fget(fields, "成立条件")
            src = _fget(fields, "依据")
            bai = _fget(fields, "白话")
            cards.append(
                f'<article class="ty-gate{" hit" if hit else ""}"><header>'
                f'<b>{esc(title)}</b><em>{esc(bt)}</em></header>'
                f'<div class="ty-gate-cond"><i>条件</i>{cond}</div>'
                f'<p class="ty-gate-main">{bai}</p>'
                f'{f"<p class=ty-gate-src><i>依据</i>{src}</p>" if strip_tags(src).strip() else ""}</article>')
        if cards:
            odd = " odd" if len(cards) % 2 else ""
            replace(el, f'<div class="ty-gates{odd}">{"".join(cards)}</div>')
    # 模块 C 分类占断
    el = _sec(soup, "模块 C", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            method = _fget(fields, "断法")
            concl = _fget(fields, "结论")
            bai = _fget(fields, "白话")
            cards.append(
                f'<article class="ty-cat"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="ty-cat-method"><i>断法</i>{method}</div>'
                f'<p class="ty-cat-concl">{concl}</p>'
                f'<p class="ty-cat-why"><i>白话</i>{bai}</p></article>')
        replace(el, f'<div class="ty-cats">{"".join(cards)}</div>')
    # 模块 D 事态进度三段
    el = _sec(soup, "模块 D", "fc-grid")
    items = _fc_items(el)
    if items:
        stages = []
        for title, fields in items:
            look = strip_tags(_fget(fields, "看什么")).strip()
            concl = _fget(fields, "结论")
            bai = _fget(fields, "白话")
            body = f'{concl}<span class="ats-sub">{bai}</span>'
            stages.append({"k": esc(strip_tags(title).strip()), "val": "",
                           "meta": f"看什么 · {esc(look)}" if look else "", "body": body})
        _render_stages(el, stages)
    # 模块 E 断法自检 12 问
    el = _sec(soup, "模块 E", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for i, (lab, val, note) in enumerate(items, 1):
            no = strip_tags(lab).strip() or str(i)
            ans = strip_tags(note).strip()
            ok = ans.startswith("是") or ans.startswith("有")
            rows.append(
                f'<div class="ty-ck{" ok" if ok else ""}"><span class="ty-ck-mark"></span>'
                f'<div><p class="ty-ck-q"><i>{esc(no)}</i>{val}</p>'
                f'<p class="ty-ck-a"><i>答</i>{note}</p></div></div>')
        replace(el, f'<div class="ty-checks">{"".join(rows)}</div>')
    # 8.1 病 → 药
    el = _sec(soup, "8.1", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            cards.append(
                f'<article class="ty-cure"><div class="ty-bing"><i>病</i>{lab}</div>'
                f'<div class="ty-arrow">↓ 药</div>'
                f'<div class="ty-yao"><i>药</i>{val}</div>'
                f'{f"<span>{note}</span>" if strip_tags(note).strip() not in ("", "、", "—") else ""}</article>')
        replace(el, f'<div class="ty-cures">{"".join(cards)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")
    # 9.2 避凶
    el = _sec(soup, "9.2", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for i, (lab, val, note) in enumerate(items, 1):
            rows.append(
                f'<article class="ty-dr"><b>{i:02d}</b><div>'
                f'<div class="ty-dr-k">{lab}</div>'
                f'<p class="ty-dr-p">{val}</p>'
                f'{f"<em class=ty-dr-em>{note}</em>" if strip_tags(note).strip() not in ("", "、", "—") else ""}'
                f'</div></article>')
        replace(el, f'<div class="ty-donts">{"".join(rows)}</div>')


_MORE2_ATLAS = {"zeri": _zeri, "fengshui": _fengshui,
                "touzi": _touzi, "taiyi": _taiyi}

METHOD3_CSS = METHOD3_CSS_A + "\n" + METHOD3_CSS_B


# ===== PART SEVEN: 合婚 / 射覆 / 失物寻人 / 测字 =====

METHOD4_CSS_A = r"""
/* ===== 信息图层 H：合婚 / 射覆 ===== */
/* —— 共用：分带等级尺 —— */
.at-bands{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.at-band{display:grid;grid-template-columns:24mm 22mm minmax(0,1fr) auto;gap:0 4mm;align-items:baseline;padding:2mm 0 2mm 2.4mm;border-bottom:.5pt solid var(--line);border-left:2pt solid transparent}
.at-band:last-child{border-bottom:0}
.at-band b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink)}
.at-band-band{font-family:var(--num);font-size:7.4pt;font-weight:600;color:var(--muted);letter-spacing:.02em;white-space:nowrap}
.at-band-crit{font-size:8pt;line-height:1.66;color:var(--ink2);overflow-wrap:anywhere}
.at-band-cur{font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.06em;color:var(--fox-deep);
 padding:.1mm 1.4mm;border:.5pt solid var(--fox-deep);white-space:nowrap}
.at-band.current{border-left-color:var(--fox-deep)}
.at-band.current b{color:var(--fox-deep)}
/* —— 14 合婚 —— */
.hh-pillars{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 4.6mm;margin:3mm 0 5.6mm}
.hh-p{display:flex;flex-direction:column;min-width:0;padding:2.6mm 2.6mm 2.2mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.hh-p header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line);text-align:center}
.hh-p header b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink);letter-spacing:.06em}
.hh-person{padding:1.5mm 0 1.3mm;border-bottom:.5pt dotted var(--line2)}
.hh-person:last-child{border-bottom:0}
.hh-person-top{display:flex;align-items:baseline;gap:1.6mm}
.hh-tag{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;padding:.05mm 1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.hh-person.m .hh-tag{border-color:var(--jade-deep);color:var(--jade-deep)}
.hh-person.f .hh-tag{border-color:var(--fox-deep);color:var(--fox-deep)}
.hh-person b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.2}
.hh-person.m b{color:var(--jade-deep)}
.hh-person.f b{color:var(--fox-deep)}
.hh-person p{margin:.7mm 0 0;font-size:6.8pt;line-height:1.6;color:var(--muted)}
.hh-dims{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.hh-dim{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.hh-dim.ji{border-top-color:var(--jade-deep)}
.hh-dim.xiong{border-top-color:var(--cinnabar)}
.hh-dim header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.hh-dim header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.hh-dim header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--muted);line-height:1}
.hh-dim.ji header em{color:var(--jade-deep)}
.hh-dim.xiong header em{color:var(--cinnabar)}
.hh-dim-rel{padding:1.3mm 0 1mm;font-family:var(--serif);font-size:9pt;font-weight:600;line-height:1.6;color:var(--ink)}
.hh-dim p{margin:0;padding-top:.9mm;padding-right:1.2mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.64;color:var(--muted);overflow-wrap:anywhere;word-break:break-word}
.hh-dim p b{color:var(--ink)}
.hh-total{grid-column:1/-1;display:flex;align-items:baseline;gap:3mm;padding:1.9mm 0;border-top:1.2pt solid var(--fox-deep);border-bottom:1.2pt solid var(--ink)}
.hh-total i{font-style:normal;font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);letter-spacing:.06em}
.hh-total b{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--ink);line-height:1}
.hh-total b.ji{color:var(--jade-deep)}
.hh-total b.xiong{color:var(--cinnabar)}
.hh-total span{font-size:7.6pt;line-height:1.65;color:var(--muted)}
.hh-compare{display:grid;grid-template-columns:repeat(auto-fit,minmax(38mm,1fr));gap:4.4mm 4.6mm;margin:3mm 0 5.6mm}
.hh-cm{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.hh-cm header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line);text-align:center}
.hh-cm header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
.hh-cm-pair{display:grid;grid-template-columns:1fr 1fr;gap:0 2mm;padding:1.4mm 0 1.2mm}
.hh-cm-pair span{display:flex;flex-direction:column;gap:.2mm;text-align:center;font-size:6.2pt;font-weight:700;color:var(--muted)}
.hh-cm-pair span b{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink);line-height:1.2}
.hh-cm-pair span.m b{color:var(--jade-deep)}
.hh-cm-pair span.f b{color:var(--fox-deep)}
.hh-cm-row{padding:1.1mm 0;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.6;color:var(--ink2)}
.hh-cm-row i{display:block;font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.1mm}
.hh-cm-row b{color:var(--ink)}
.hh-cm-score{margin-top:auto;padding-top:1.2mm;border-top:.5pt solid var(--line);text-align:right}
.hh-cm-score i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.hh-cm-score b{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1}
.hh-cm-score b.ji{color:var(--jade-deep)}
.hh-cm-score b.xiong{color:var(--cinnabar)}
.hh-clash{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.hh-cl{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.hh-cl header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.hh-cl header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.hh-cl header em{margin-left:auto;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.1em;color:var(--fox-deep)}
.hh-cl-main{padding:1.3mm 0 1mm;font-family:var(--serif);font-size:9.6pt;font-weight:600;line-height:1.6;color:var(--ink)}
.hh-cl-pair{display:grid;grid-template-columns:1fr 1fr;gap:0 4mm;padding:1mm 0}
.hh-cl-a,.hh-cl-b{padding-left:2mm;border-left:1.5pt solid var(--jade-deep);font-size:7.4pt;line-height:1.64;color:var(--ink2)}
.hh-cl-b{border-left-color:var(--cinnabar)}
.hh-cl-a i,.hh-cl-b i,.hh-cl-fix i{display:block;font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.2mm}
.hh-cl-a b,.hh-cl-b b{color:var(--ink)}
.hh-cl-fix{margin-top:auto;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.66;color:var(--ink)}
.hh-cl-fix i{color:var(--fox-deep)}
.hh-three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.hh-th{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.hh-th.ji{border-top-color:var(--jade-deep)}
.hh-th.xiong{border-top-color:var(--cinnabar)}
.hh-th.mid{border-top-color:var(--fox-deep)}
.hh-th header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.hh-th header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.hh-th-do{padding:1.1mm 0;font-size:7pt;line-height:1.6;color:var(--muted)}
.hh-th-do i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.hh-th-res{margin-top:auto;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-family:var(--serif);font-size:9pt;font-weight:600;line-height:1.68;color:var(--ink)}
.hh-th-res b{color:var(--cinnabar)}
.hh-years{display:grid;grid-template-columns:repeat(auto-fit,minmax(31mm,1fr));gap:4.4mm 3.6mm;margin:3mm 0 5.6mm}
.hh-yr{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.hh-yr.good{border-top-color:var(--jade-deep)}
.hh-yr.bad{border-top-color:var(--cinnabar)}
.hh-yr.mid{border-top-color:var(--fox-deep)}
.hh-yr header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.hh-yr header b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.15}
.hh-yr header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:8.6pt;color:var(--muted)}
.hh-yr-wx{display:inline-flex;align-self:flex-start;font-size:6.2pt;font-weight:700;letter-spacing:.06em;padding:.1mm 1.2mm;
 border:.5pt solid var(--line2);color:var(--muted);margin:1.1mm 0 .6mm}
.hh-yrp{padding:1.1mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.62;color:var(--ink2)}
.hh-yrp i{display:block;font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.1mm}
.hh-yrp b{color:var(--ink)}
.hh-yrp.m i{color:var(--jade-deep)}
.hh-yrp.f i{color:var(--fox-deep)}
.hh-yrp b.vgood{color:var(--jade-deep)}
.hh-yrp b.vbad{color:var(--cinnabar)}
.hh-yrp b.vmix{color:var(--ink)}
.hh-yr-obs{margin-top:auto;padding-top:1.1mm;border-top:.5pt solid var(--line);font-size:7.6pt;line-height:1.66;color:var(--ink)}
.hh-yr-obs i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.hh-yr-obs b{color:var(--ink)}
/* —— 15 射覆 —— */
.sf-chuans{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.sf-ch{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-ch.main{border-top-color:var(--fox-deep)}
.sf-ch header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.sf-ch header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.sf-ch header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.sf-ch.main header em{border-color:var(--fox-deep);color:var(--fox-deep)}
.sf-ch-name{font-family:var(--serif);font-size:23pt;font-weight:700;color:var(--ink);line-height:1.2;padding:1.2mm 0 1mm}
.sf-ch.main .sf-ch-name{color:var(--fox-deep)}
.sf-ch-track{height:1.6mm;background:var(--line);margin-bottom:1.2mm}
.sf-ch-track i{display:block;height:100%;background:var(--ink2)}
.sf-ch.main .sf-ch-track i{background:var(--fox-deep)}
.sf-ch-pos{margin-top:auto;font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.sf-ch-pos b{color:var(--ink)}
.sf-profile{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 7mm;margin:3mm 0 5.6mm}
.sf-pg{display:flex;flex-direction:column;min-width:0;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);padding:2mm 0 1.8mm}
.sf-pg>header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.sf-pg>header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.sf-pg>header span{margin-left:auto;font-size:6.4pt;color:var(--muted)}
.sf-pi{padding:1.5mm 0 1.4mm;border-bottom:.5pt dotted var(--line2)}
.sf-pi:last-child{border-bottom:0}
.sf-pi-top{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 2mm}
.sf-pi-top b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);line-height:1.5}
.sf-pi-conf{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.06em;padding:.05mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.sf-pi-conf.hi{border-color:var(--jade-deep);color:var(--jade-deep)}
.sf-pi-conf.mid{border-color:var(--fox-deep);color:var(--fox-deep)}
.sf-pi-w{margin-left:auto;font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--faint);white-space:nowrap}
.sf-pi-track{height:1mm;background:var(--line);margin:1.1mm 0 .8mm}
.sf-pi-track i{display:block;height:100%;background:var(--ink2)}
.sf-pi-src{margin:0;font-size:6.8pt;line-height:1.62;color:var(--muted)}
.sf-blind{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.sf-bl{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt dashed var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-bl header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.sf-bl header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--muted)}
.sf-bl header em{margin-left:auto;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;
 padding:.1mm 1.1mm;border:.5pt solid var(--cinnabar);color:var(--cinnabar);white-space:nowrap}
.sf-bl-quote{padding:1.2mm 1.4mm 1mm 0;font-family:var(--serif);font-size:8.6pt;line-height:1.65;color:var(--muted);overflow-wrap:anywhere;word-break:break-word}
.sf-bl-use{margin:auto 0 0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.sf-bl-use i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.sf-conds{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.sf-cd{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-cd header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.sf-cd header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.sf-cd-req{padding:1.2mm 0 1mm;font-family:var(--serif);font-size:8.2pt;line-height:1.65;color:var(--muted)}
.sf-cd-req i,.sf-cd-now i,.sf-cd-res i{display:block;font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.2mm}
.sf-cd-now{padding:1mm 0;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.65;color:var(--ink)}
.sf-cd-now b{color:var(--cinnabar)}
.sf-cd-res{margin:auto 0 0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:8pt;line-height:1.68;color:var(--ink)}
.sf-cd-res b{color:var(--cinnabar)}
.sf-cands{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.sf-cand{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-cand.top{border-top-color:var(--fox-deep)}
.sf-cand.good{border-top-color:var(--jade-deep)}
.sf-cand.blind{border-top-color:var(--cinnabar)}
.sf-cand header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.sf-cand-id{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--fox-deep);line-height:1.2}
.sf-cand header b{font-family:var(--serif);font-size:11.2pt;font-weight:700;color:var(--ink);line-height:1.4}
.sf-cand-prob{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.06em;
 padding:.15mm 1.3mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.sf-cand.top .sf-cand-prob{border-color:var(--fox-deep);color:var(--fox-deep)}
.sf-cand.good .sf-cand-prob{border-color:var(--jade-deep);color:var(--jade-deep)}
.sf-cand.blind .sf-cand-prob{border-color:var(--cinnabar);color:var(--cinnabar)}
.sf-cand-sub{margin:1mm 0 0;font-size:7pt;line-height:1.6;color:var(--muted)}
.sf-cr{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.05mm 0;border-bottom:.5pt dotted var(--line2)}
.sf-cr:last-child{border-bottom:0}
.sf-cr>i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.sf-cr-v b{font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.55;color:var(--ink)}
.sf-cr-v span{display:block;margin-top:.2mm;font-size:6.6pt;line-height:1.58;color:var(--muted)}
.sf-tiers{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.sf-tier{display:grid;grid-template-columns:26mm minmax(0,1fr);gap:4mm;align-items:baseline;padding:2.2mm 0;border-bottom:.5pt solid var(--line)}
.sf-tier:last-child{border-bottom:0}
.sf-tier-l{display:flex;align-items:baseline;gap:2mm}
.sf-tier-stamp{font-family:var(--serif);font-size:10.4pt;font-weight:700;padding:.1mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.sf-tier-stamp.top{border-color:var(--fox-deep);color:var(--fox-deep)}
.sf-tier-stamp.good{border-color:var(--jade-deep);color:var(--jade-deep)}
.sf-tier-stamp.blind{border-color:var(--cinnabar);color:var(--cinnabar)}
.sf-tier-l em{font-style:normal;font-size:6pt;color:var(--faint)}
.sf-tier-b b{font-family:var(--serif);font-size:9.8pt;font-weight:700;line-height:1.55;color:var(--ink)}
.sf-tier-b span{display:block;margin-top:.4mm;font-size:7pt;line-height:1.62;color:var(--muted)}
.sf-cert{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 4.6mm;margin:3mm 0 5.6mm}
.sf-ct{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-ct.ok{border-top-color:var(--jade-deep)}
.sf-ct.mid{border-top-color:var(--fox-deep)}
.sf-ct.bad{border-top-color:var(--cinnabar)}
.sf-ct header{padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.sf-ct header b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.sf-ct-row{padding:1mm 0;border-bottom:.5pt dotted var(--line2);font-size:7pt;line-height:1.62;color:var(--ink2)}
.sf-ct-row:last-child{border-bottom:0}
.sf-ct-row i{display:block;font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-bottom:.1mm}
.sf-ct-row b{color:var(--ink)}
.sf-ct-row em{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.05em;padding:.05mm 1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.sf-ct.ok em{border-color:var(--jade-deep);color:var(--jade-deep)}
.sf-ct.mid em{border-color:var(--fox-deep);color:var(--fox-deep)}
.sf-ct.bad em{border-color:var(--cinnabar);color:var(--cinnabar)}
.sf-flow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.sf-fl{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-fl header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.sf-fl header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.sf-fl-act{padding:1.2mm 0 1mm;font-size:7.6pt;line-height:1.65;color:var(--muted)}
.sf-fl-act i,.sf-fl-go i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.sf-fl-go{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:8pt;line-height:1.68;color:var(--ink)}
.sf-fl-go b{color:var(--fox-deep)}
.sf-qs{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.sf-q{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--fox-deep);border-bottom:.5pt solid var(--line2);background:#fff}
.sf-q header{padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.sf-q header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--fox-deep)}
.sf-q-main{padding:1.4mm 0 1mm;font-family:var(--serif);font-size:11pt;font-weight:600;line-height:1.6;color:var(--ink)}
.sf-q-why{margin:auto 0 0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.68;color:var(--ink2)}
.sf-q-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
@media screen and (max-width:760px){
 .at-band{grid-template-columns:20mm 1fr;row-gap:.4mm}
 .at-band-crit{grid-column:1/-1}
 .at-band-cur{grid-column:2;justify-self:start}
 .hh-pillars,.hh-compare,.hh-years,.sf-cert{grid-template-columns:1fr 1fr}
 .hh-dims,.hh-clash,.hh-three,.sf-chuans,.sf-blind,.sf-conds,.sf-flow{grid-template-columns:1fr}
 .hh-p,.hh-cm,.hh-yr,.sf-ct{padding-bottom:2mm}
 .sf-profile,.sf-cands,.sf-qs{grid-template-columns:1fr}
 .sf-tier{grid-template-columns:1fr;gap:1mm}
}
"""


METHOD4_CSS_B = r"""
/* ===== 信息图层 I：失物寻人 / 测字 ===== */
/* —— 16 失物寻人 —— */
.sw-rail{display:grid;grid-template-columns:repeat(3,minmax(0,1fr)) minmax(0,1.15fr);gap:4mm 4.6mm;margin:3mm 0 3.4mm}
.sw-st{display:flex;flex-direction:column;min-width:0;padding:2.4mm 0 2.2mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.sw-st.res{border-top-color:var(--fox-deep)}
.sw-st i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.sw-st > b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.3;margin:1mm 0 .6mm}
.sw-st.res > b{font-size:19pt;color:var(--fox-deep)}
.sw-st em{font-style:normal;font-size:6.8pt;line-height:1.58;color:var(--muted)}
.sw-tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4mm 4.6mm;margin:0 0 5.6mm}
.sw-tile{display:flex;flex-direction:column;min-width:0;padding:2mm 0 1.8mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.sw-tile.use{border-top-color:var(--fox-deep)}
.sw-tile i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--muted)}
.sw-tile b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45;margin:.8mm 0 .5mm}
.sw-tile.use b{color:var(--fox-deep)}
.sw-tile p{margin:0;font-size:7pt;line-height:1.62;color:var(--muted)}
.sw-tile p b{font-family:var(--sans);font-size:7pt;font-weight:700;color:var(--ink)}
.sw-panel{margin:3mm 0 5.6mm}
.sw-panel-lead{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 3mm;padding:2.6mm 0 2.2mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line)}
.sw-panel-lead i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.sw-panel-lead b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.3}
.sw-panel-lead b i{font-style:normal;color:var(--fox-deep);font-size:11pt;margin:0 1.4mm}
.sw-panel-lead em{font-style:normal;font-size:7.2pt;color:var(--muted)}
.sw-panel .sw-tiles{margin:3mm 0 0}
.sw-four{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 4.6mm;margin:3mm 0 3.4mm}
.sw-four-c{display:flex;flex-direction:column;min-width:0;padding:2.4mm 0 2.2mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.sw-four-c i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--muted)}
.sw-four-c b{font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--ink);line-height:1.35;margin:1mm 0 .6mm}
.sw-four-c em{font-style:normal;font-size:6.8pt;line-height:1.58;color:var(--muted)}
.sw-dongs{display:grid;grid-template-columns:1fr 1fr;gap:4mm 5mm;margin:3mm 0}
.sw-dong{display:flex;flex-direction:column;min-width:0;padding:2mm 0 1.8mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.sw-dong.core{border-top-color:var(--fox-deep)}
.sw-dong i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;color:var(--muted)}
.sw-dong b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);line-height:1.5;margin:.8mm 0 .5mm}
.sw-dong.core b{color:var(--fox-deep)}
.sw-dong p{margin:0;font-size:7.2pt;line-height:1.65;color:var(--ink2)}
.sw-dong p b{font-family:var(--sans);font-size:7.2pt;color:var(--cinnabar)}
.sw-jkf{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm;margin:0 0 5.6mm;padding:1mm 0;border-top:.5pt solid var(--line);border-bottom:1.2pt solid var(--ink)}
.sw-jkf .sw-tile{border-bottom:.5pt dotted var(--line2)}
.sw-splits{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.sw-sp{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.sw-sp header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.sw-sp header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.sw-sp-verdict{padding:1.3mm 0 1mm;font-family:var(--serif);font-size:11pt;font-weight:700;line-height:1.55;color:var(--ink)}
.sw-sp-verdict.ji{color:var(--jade-deep)}
.sw-sp-verdict.xiong{color:var(--cinnabar)}
.sw-sp-verdict b{color:inherit}
.sw-sp-why{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.66;color:var(--muted)}
.sw-sp-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.sw-sp-why b{color:var(--ink2)}
.sw-clash{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.sw-cl{padding:2.4mm 0;border-bottom:.5pt solid var(--line)}
.sw-cl:last-child{border-bottom:0}
.sw-cl header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.sw-cl header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.sw-cl header em{margin-left:auto;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--cinnabar)}
.sw-cl-two{padding:1.1mm 0;font-size:7.4pt;line-height:1.64;color:var(--muted)}
.sw-cl-two i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.sw-cl-fix{padding:1.1mm 0 0 2.4mm;border-left:1.8pt solid var(--fox-deep);font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.sw-cl-fix i{display:block;font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--fox-deep);margin-bottom:.2mm}
.sw-cl-fix b{color:var(--ink)}
/* —— 17 测字 —— */
.cz-sum{display:grid;grid-template-columns:44mm minmax(0,1fr);gap:0 6mm;margin:3mm 0 5.6mm;padding:2.8mm 0;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.cz-char{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.2mm;padding:2.6mm 2mm;border:.5pt solid var(--ink2);text-align:center}
.cz-char i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.16em;color:var(--muted)}
.cz-char b{font-family:var(--serif);font-size:52pt;font-weight:700;color:var(--ink);line-height:1}
.cz-char em{font-style:normal;font-size:6.4pt;line-height:1.55;color:var(--muted)}
.cz-facts{display:grid;grid-template-columns:1fr 1fr;gap:0 6mm;align-content:start}
.cz-fact{display:grid;grid-template-columns:18mm minmax(0,1fr);gap:2mm;align-items:baseline;padding:1.5mm 0;border-bottom:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.65;color:var(--ink2)}
.cz-fact:nth-last-child(-n+2){border-bottom:0}
.cz-fact i{font-style:normal;font-size:5.9pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.cz-fact b{color:var(--ink)}
.cz-fact em{display:block;font-style:normal;font-size:6.6pt;line-height:1.58;color:var(--muted);margin-top:.2mm}
.cz-grade{margin:3mm 0 5.6mm;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.cz-grade header{display:flex;align-items:baseline;gap:3mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.cz-grade header b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink)}
.cz-grade header b b{font-size:16pt}
.cz-grade header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--fox-deep);white-space:nowrap}
.cz-grade-track{height:1.6mm;background:var(--line);margin:1.4mm 0 1.2mm}
.cz-grade-track i{display:block;height:100%;background:var(--fox-deep)}
.cz-grade p{margin:0;font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.cz-grade p b{color:var(--ink)}
.cz-dim{display:flex;flex-direction:column;margin:0 0 5.6mm;padding:2.8mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.cz-dim header{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 2.4mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.cz-dim-no{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--fox-deep);letter-spacing:.04em}
.cz-dim header b{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--ink)}
.cz-dim header span{font-size:7.2pt;color:var(--muted);letter-spacing:.02em}
.cz-dim-concl{padding:1.4mm 0 1.2mm;font-family:var(--serif);font-size:10pt;font-weight:600;line-height:1.72;color:var(--ink);border-bottom:.5pt dotted var(--line2)}
.cz-dim-concl b{color:var(--ink)}
.cz-dim-mid{display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr);gap:0 6mm;padding:1.6mm 0;border-bottom:.5pt dotted var(--line2)}
.cz-dim-mid i,.cz-dim-src i,.cz-dim-neg i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.cz-dim-mid i{display:block;margin-bottom:.4mm}
.cz-dim-term{font-size:7.6pt;line-height:1.7;color:var(--ink2)}
.cz-dim-you{font-size:8.4pt;line-height:1.76;color:var(--ink)}
.cz-dim-src{padding:1.2mm 0 0;font-size:7pt;line-height:1.64;color:var(--muted)}
.cz-dim-src b{color:var(--ink2)}
.cz-dim-neg{margin:.9mm 0 0;padding:.9mm 0 .9mm 2.4mm;border-left:1.5pt solid var(--line2);font-size:7.2pt;line-height:1.66;color:var(--muted)}
.cz-sects{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.cz-sec{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.cz-sec header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.cz-sec header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.cz-sec-verdict{font-family:var(--serif);font-size:28pt;font-weight:700;color:var(--ink);line-height:1.2;padding:1.2mm 0 .8mm}
.cz-sec-verdict b{font-size:28pt}
.cz-sec-why{padding:1mm 1.4mm 1mm 0;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.68;color:var(--ink2);overflow-wrap:anywhere;word-break:break-word}
.cz-sec-why i,.cz-sec-res i{display:block;font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-bottom:.2mm}
.cz-sec-res{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-family:var(--serif);font-size:9pt;font-weight:600;line-height:1.65;color:var(--ink)}
.cz-split{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.cz-sp{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.cz-sp header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.cz-sp header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.cz-sp-key{padding:1.3mm 0 .9mm;font-family:var(--serif);font-size:12pt;font-weight:700;line-height:1.45;color:var(--ink)}
.cz-sp-dir{padding:1mm 0;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.65;color:var(--ink2)}
.cz-sp-dir i,.cz-sp-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.cz-sp-why{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.64;color:var(--muted)}
.cz-ges{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.cz-ge{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.cz-ge.ji{border-top-color:var(--jade-deep)}
.cz-ge.mid{border-top-color:var(--flex-fallback,var(--fox-deep))}
.cz-ge.take{border-top-color:var(--fox-deep)}
.cz-ge header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.cz-ge header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.cz-ge-verdict{display:flex;align-items:baseline;gap:2mm;padding:1.3mm 0 1mm}
.cz-ge-verdict b{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1.25}
.cz-ge.ji .cz-ge-verdict b{color:var(--jade-deep)}
.cz-ge.mid .cz-ge-verdict b,.cz-ge.take .cz-ge-verdict b{color:var(--fox-deep)}
.cz-ge-verdict em{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;padding:.1mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted)}
.cz-ge-why{margin:auto 0 0;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.66;color:var(--muted)}
.cz-ge-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.cz-advice{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.cz-adv{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--jade-deep);border-bottom:.5pt solid var(--line2);background:#fff}
.cz-adv.bad{border-top-color:var(--cinnabar)}
.cz-adv header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.cz-adv header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);line-height:1.45}
.cz-adv.good header b{color:var(--jade-deep)}
.cz-adv.bad header b{color:var(--cinnabar)}
.cz-adv-main{padding:1.3mm 0 1mm;font-size:8.2pt;line-height:1.7;color:var(--ink)}
.cz-adv-main i,.cz-adv-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.cz-adv-why{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.64;color:var(--muted)}
.cz-limits{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.cz-lim-h{display:grid;grid-template-columns:1fr 1fr;gap:0 6mm;padding:1.8mm 0 1.4mm;border-bottom:.5pt solid var(--line2)}
.cz-lim-h span{font-size:6.4pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.cz-lim-h span:first-child{color:var(--jade-deep)}
.cz-lim{display:grid;grid-template-columns:1fr 1fr;gap:0 6mm;padding:1.9mm 0;border-bottom:.5pt dotted var(--line2)}
.cz-lim:last-child{border-bottom:0}
.cz-lim-a{padding-left:2.4mm;border-left:1.8pt solid var(--jade-deep);font-size:7.8pt;line-height:1.68;color:var(--ink)}
.cz-lim-b{padding-left:2.4mm;border-left:1.8pt solid var(--line2);font-size:7.6pt;line-height:1.68;color:var(--muted)}
@media screen and (max-width:760px){
 .sw-rail,.sw-four{grid-template-columns:1fr 1fr}
 .sw-tiles,.sw-splits,.cz-advice{grid-template-columns:1fr}
 .sw-dongs,.sw-jkf{grid-template-columns:1fr}
 .cz-sum{grid-template-columns:1fr;gap:2.4mm}
 .cz-facts{grid-template-columns:1fr}
 .cz-fact:nth-last-child(-n+2){border-bottom:.5pt dotted var(--line2)}
 .cz-fact:last-child{border-bottom:0}
 .cz-dim-mid{grid-template-columns:1fr;gap:1.4mm}
 .cz-sects,.cz-split,.cz-ges{grid-template-columns:1fr}
 .cz-lim-h{display:none}
 .cz-lim{grid-template-columns:1fr;gap:1mm}
 .cz-lim-a{border-left-color:var(--jade-deep)}
}
"""


# ---------------- 共用：分带等级尺 ----------------

def _render_band_ladder(el, rows):
    if el is None or not rows:
        return
    out = []
    for r in rows:
        cur = r.get("cur")
        tag = f'<em class="at-band-cur">{esc(r.get("tag") or "本盘")}</em>' if cur else ""
        band = f'<span class="at-band-band">{esc(r.get("band") or "")}</span>' if r.get("band") else "<span></span>"
        out.append(
            f'<div class="at-band{" current" if cur else ""}">'
            f'<b>{esc(r.get("name") or "")}</b>{band}'
            f'<div class="at-band-crit">{r.get("crit") or ""}</div>{tag}</div>')
    replace(el, f'<div class="at-bands">{"".join(out)}</div>')


def _score_tone(txt):
    t = strip_tags(txt).strip()
    if re.search(r"\+|＋|^[1-9]", t) and not re.search(r"[-−]", t):
        return "ji"
    if re.search(r"[-−]", t) and "0" not in t:
        return "xiong"
    return ""


# ---------------- 14 合婚 ----------------

def _hehun(soup):
    _run_terms(soup)
    # 1.2 双方四柱全量表 → 双人四柱对照
    el = _sec(soup, "1.2", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            m_val = _fget(fields, "男方", default="")
            # 避免命中「男方十神（…）」
            for k, v in fields:
                kp = strip_tags(k)
                if kp == "男方":
                    m_val = v
            m_shen = _fget(fields, "男方十神")
            f_val = ""
            for k, v in fields:
                kp = strip_tags(k)
                if kp == "女方":
                    f_val = v
            f_shen = _fget(fields, "女方十神")
            cards.append(
                f'<article class="hh-p"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="hh-person m"><div class="hh-person-top"><em class="hh-tag">男</em>'
                f'<b>{esc(strip_tags(m_val))}</b></div><p>{m_shen}</p></div>'
                f'<div class="hh-person f"><div class="hh-person-top"><em class="hh-tag">女</em>'
                f'<b>{esc(strip_tags(f_val))}</b></div><p>{f_shen}</p></div></article>')
        replace(el, f'<div class="hh-pillars">{"".join(cards)}</div>')
    # 1.3 六维得分表
    el = _sec(soup, "1.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        total_html = ""
        for key, fields in recs:
            name = strip_tags(key).strip()
            rel = _fget(fields, "关系")
            score = strip_tags(_fget(fields, "分")).strip()
            note = _fget(fields, "备注")
            tone = _score_tone(score)
            if "合计" in name or "总分" in name:
                total_html = (
                    f'<div class="hh-total"><i>{esc(name)}</i>'
                    f'<b class="{tone}">{esc(score)}</b><span>{note}</span></div>')
                continue
            cards.append(
                f'<article class="hh-dim {tone}"><header><b>{esc(name)}</b>'
                f'<em>{esc(score)}</em></header>'
                f'<div class="hh-dim-rel">{rel}</div><p>{note}</p></article>')
        replace(el, f'<div class="hh-dims">{"".join(cards)}{total_html}</div>')
    # 1.4 四柱逐柱比对
    el = _sec(soup, "1.4", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            name = strip_tags(key).strip()
            mv = strip_tags(_fget(fields, "男")).strip()
            fv = strip_tags(_fget(fields, "女")).strip()
            g = _fget(fields, "干关系")
            z = _fget(fields, "支关系")
            sc = strip_tags(_fget(fields, "该柱分")).strip()
            tone = _score_tone(sc)
            cards.append(
                f'<article class="hh-cm"><header><b>{esc(name)}</b></header>'
                f'<div class="hh-cm-pair"><span class="m">男<b>{esc(mv)}</b></span>'
                f'<span class="f">女<b>{esc(fv)}</b></span></div>'
                f'<div class="hh-cm-row"><i>干关系</i>{g}</div>'
                f'<div class="hh-cm-row"><i>支关系</i>{z}</div>'
                f'<div class="hh-cm-score"><i>该柱分</i><b class="{tone}">{esc(sc)}</b></div></article>')
        replace(el, f'<div class="hh-compare">{"".join(cards)}</div>')
    # 1.6 盘面内部口径冲突
    el = _sec(soup, "1.6", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            what = _fget(fields, "冲突")
            a = _fget(fields, "一边说")
            b = _fget(fields, "另一边说")
            fix = _fget(fields, "本报告处理")
            cards.append(
                f'<article class="hh-cl"><header><b>{esc(strip_tags(title))}</b>'
                f'<em>口径冲突</em></header>'
                f'<div class="hh-cl-main">{what}</div>'
                f'<div class="hh-cl-pair">'
                f'<div class="hh-cl-a"><i>一边说</i>{a}</div>'
                f'<div class="hh-cl-b"><i>另一边说</i>{b}</div></div>'
                f'<div class="hh-cl-fix"><i>本报告处理</i>{fix}</div></article>')
        replace(el, f'<div class="hh-clash">{"".join(cards)}</div>')
    # 4.2 七级评级 → 分带尺
    el = _sec(soup, "4.2", "fc-grid")
    items = _fc_items(el)
    if items:
        rows = []
        for title, fields in items:
            band = strip_tags(_fget(fields, "分带")).strip()
            bp = strip_tags(_fget(fields, "本盘")).strip()
            crit = _fget(fields, "说明")
            cur = bp not in ("", "—", "-")
            bp_clean = re.sub(r"^[◀▶\s]*本盘\s*[·:：]?\s*", "", bp).strip()
            rows.append({"name": strip_tags(title).strip(), "band": band, "crit": crit,
                         "cur": cur, "tag": f"本盘 · {bp_clean}" if cur and bp_clean else ("本盘" if cur else "")})
        _render_band_ladder(el, rows)
    # 5.1 三法并列
    el = _sec(soup, "5.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            do = _fget(fields, "判什么")
            res = _fget(fields, "本盘结论")
            rp = strip_tags(res)
            if re.search(r"偏凶|凶", rp) and "吉" not in rp:
                tone = "xiong"
            elif re.search(r"吉", rp) and "偏凶" not in rp:
                tone = "ji"
            else:
                tone = "mid"
            cards.append(
                f'<article class="hh-th {tone}"><header><b>{title}</b></header>'
                f'<div class="hh-th-do"><i>判什么</i>{do}</div>'
                f'<p class="hh-th-res">{res}</p></article>')
        replace(el, f'<div class="hh-three">{"".join(cards)}</div>')
    # 8.1 婚事窗口
    el = _sec(soup, "8.1", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            year = strip_tags(key).strip()
            gz = strip_tags(_fget(fields, "干支")).strip()
            wx = strip_tags(_fget(fields, "五行")).strip()
            mv = _fget(fields, "男方")
            fv = _fget(fields, "女方")
            obs = _fget(fields, "观察点")
            def ptone(v):
                t = strip_tags(v)
                has_hi, has_ji = "喜" in t, "忌" in t
                if has_hi and not has_ji:
                    return "good"
                if has_ji and not has_hi:
                    return "bad"
                return "mix"
            mt, ft = ptone(mv), ptone(fv)
            if mt == "good" and ft == "good":
                tone = "good"
            elif mt == "bad" and ft == "bad":
                tone = "bad"
            else:
                tone = "mid"
            vmap = {"good": "vgood", "bad": "vbad", "mix": "vmix"}
            cards.append(
                f'<article class="hh-yr {tone}"><header><b>{esc(year)}</b><em>{esc(gz)}</em></header>'
                f'<span class="hh-yr-wx">五行 · {esc(wx)}</span>'
                f'<div class="hh-yrp m"><i>男方</i><b class="{vmap[mt]}">{mv}</b></div>'
                f'<div class="hh-yrp f"><i>女方</i><b class="{vmap[ft]}">{fv}</b></div>'
                f'<div class="hh-yr-obs"><i>观察点</i>{obs}</div></article>')
        replace(el, f'<div class="hh-years">{"".join(cards)}</div>')
    # 确定性标注 → zw-cross
    el = _sec(soup, "确定性标注", "tb-vds")
    if el is not None:
        rows = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            rows.append((title, inner(badge) if badge else "", txt(badge) if badge else "",
                         [(txt(sp.find("i")), field_val(sp)) for sp in vd.select(".tb-rc-body span")]))
        _render_zw_cross(el, rows)
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")


# ---------------- 15 射覆 ----------------

def _sf_prob_tone(p):
    t = strip_tags(p).strip("[]［］ ")
    if "不可判" in t:
        return "blind"
    if "中高" in t:
        return "top"
    if "中" in t:
        return "good"
    return ""


def _shefu(soup):
    _run_terms(soup)
    # 1.2 三传天将表
    el = _sec(soup, "1.2", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            name = strip_tags(title).strip()
            jiang = strip_tags(_fget(fields, "天将")).strip()
            weight = strip_tags(_fget(fields, "权重")).strip()
            pos = _fget(fields, "本报告定位")
            try:
                pct = max(0, min(100, round(float(re.sub(r"[^\d.]", "", weight) or 0) * 100)))
            except Exception:
                pct = 0
            main = " main" if "初传" in name else ""
            cards.append(
                f'<article class="sf-ch{main}"><header><b>{esc(name)}</b>'
                f'<em>权重 {esc(weight)}</em></header>'
                f'<div class="sf-ch-name">{esc(jiang)}</div>'
                f'<div class="sf-ch-track"><i style="width:{pct}%"></i></div>'
                f'<div class="sf-ch-pos">{pos}</div></article>')
        replace(el, f'<div class="sf-chuans">{"".join(cards)}</div>')
    # 1.3 六维画像表
    el = _sec(soup, "1.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        groups = []
        gmap = {}
        for key, fields in recs:
            dim = strip_tags(key).strip()
            if dim not in gmap:
                gmap[dim] = []
                groups.append(dim)
            fm = [(strip_tags(k), v) for k, v in fields]
            val = _fget(fm, "值")
            conf = strip_tags(_fget(fm, "置信")).strip()
            weight = strip_tags(_fget(fm, "权重")).strip()
            src = _fget(fm, "依据")
            try:
                pct = max(0, min(100, round(float(re.sub(r"[^\d.]", "", weight) or 0) * 100)))
            except Exception:
                pct = 0
            ccls = " hi" if conf == "高" else (" mid" if conf == "中" else "")
            gmap[dim].append(
                f'<div class="sf-pi"><div class="sf-pi-top"><b>{val}</b>'
                f'<em class="sf-pi-conf{ccls}">{esc(conf)}</em>'
                f'<span class="sf-pi-w">权重 {esc(weight)}</span></div>'
                f'<div class="sf-pi-track"><i style="width:{pct}%"></i></div>'
                f'<p class="sf-pi-src">{src}</p></div>')
        pgs = []
        for dim in groups:
            pgs.append(
                f'<section class="sf-pg"><header><b>{esc(dim)}</b>'
                f'<span>{len(gmap[dim])} 说</span></header>{"".join(gmap[dim])}</section>')
        replace(el, f'<div class="sf-profile">{"".join(pgs)}</div>')
    # 1.4 盲区
    el = _sec(soup, "1.4", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            quote = _fget(fields, "排盘原话")
            use = _fget(fields, "怎么用")
            cards.append(
                f'<article class="sf-bl"><header><b>{esc(strip_tags(title))}</b>'
                f'<em>盲区</em></header>'
                f'<div class="sf-bl-quote">{quote}</div>'
                f'<p class="sf-bl-use"><i>怎么用</i>{use}</p></article>')
        replace(el, f'<div class="sf-blind">{"".join(cards)}</div>')
    # 1.6 起例条件核对
    el = _sec(soup, "1.6", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            req = _fget(fields, "原文要求")
            now = _fget(fields, "本盘")
            res = _fget(fields, "结论")
            cards.append(
                f'<article class="sf-cd"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="sf-cd-req"><i>原文要求</i>{req}</div>'
                f'<div class="sf-cd-now"><i>本盘</i>{now}</div>'
                f'<p class="sf-cd-res"><i>结论</i>{res}</p></article>')
        replace(el, f'<div class="sf-conds">{"".join(cards)}</div>')
    # 4.2 七级评级 → 分带尺
    el = _sec(soup, "4.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = []
        for key, fields in recs:
            band = strip_tags(_fget(fields, "分带")).strip()
            bp = strip_tags(_fget(fields, "本盘")).strip()
            crit = _fget(fields, "说明")
            cur = bp not in ("", "—", "-")
            bp_clean = re.sub(r"^[◀▶\s]*本盘\s*[·:：]?\s*", "", bp).strip()
            rows.append({"name": strip_tags(key).strip(), "band": band, "crit": crit,
                         "cur": cur, "tag": f"本盘 · {bp_clean}" if cur and bp_clean else ("本盘" if cur else "")})
        _render_band_ladder(el, rows)
    # 5.1-5.6 六大候选 → 候选剖面牌
    cand_els = []
    cand_cards = []
    for kw in ("5.1", "5.2", "5.3", "5.4", "5.5", "5.6"):
        el = _sec(soup, kw, "tb-kv")
        if el is None:
            continue
        items = _kv_items(el)
        if not items:
            continue
        head = ""
        subh = ""
        try:
            hs = find_head(soup, kw)
            ht = hs.select_one(".h3-t")
            hsb = hs.select_one(".h3-s")
            head = txt(ht) if ht else txt(hs)
            subh = txt(hsb) if hsb else ""
        except Exception:
            pass
        m = re.search(r"候选\s*([A-F])[：:]\s*(.+)$", head)
        if m:
            cid, cname, csub = m.group(1), m.group(2).strip(), subh
        else:
            cid, cname, csub = "", head or kw, subh
        prob = ""
        prob_note = ""
        rows = []
        for lab, val, note in items:
            kp = strip_tags(lab).strip()
            if "概率" in kp:
                prob = strip_tags(val).strip("[]［］ ")
                prob_note = strip_tags(note).strip()
                continue
            rows.append(
                f'<div class="sf-cr"><i>{esc(kp)}</i><div class="sf-cr-v">'
                f'<b>{val}</b>{f"<span>{note}</span>" if strip_tags(note).strip() else ""}</div></div>')
        tone = _sf_prob_tone(prob)
        sub_html = csub or ""
        if prob_note:
            sub_html = (sub_html + " · " if sub_html else "") + prob_note
        cand_cards.append(
            f'<article class="sf-cand {tone}"><header>'
            f'<span class="sf-cand-id">{esc(cid)}</span><b>{esc(cname)}</b>'
            f'<em class="sf-cand-prob">命中 {esc(prob)}</em></header>'
            f'{f"<p class=sf-cand-sub>{sub_html}</p>" if sub_html else ""}'
            f'<div class="sf-cand-rows">{"".join(rows)}</div></article>')
        cand_els.append(el)
    if cand_cards and cand_els:
        replace(cand_els[0], f'<div class="sf-cands">{"".join(cand_cards)}</div>')
        for e in cand_els[1:]:
            e.decompose()
    # 5.7 命中概率分层
    el = _sec(soup, "5.7", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, note in items:
            tier = strip_tags(lab).strip().strip("[]［］ ")
            tone = _sf_prob_tone(tier)
            rows.append(
                f'<div class="sf-tier"><div class="sf-tier-l">'
                f'<em class="sf-tier-stamp {tone}">{esc(tier)}</em></div>'
                f'<div class="sf-tier-b"><b>{val}</b>'
                f'{f"<span>{note}</span>" if strip_tags(note).strip() else ""}</div></div>')
        replace(el, f'<div class="sf-tiers">{"".join(rows)}</div>')
    # 确定性标注 四层交叉验证
    el = _sec(soup, "确定性标注", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            content = _fget(fields, "内容")
            src = _fget(fields, "来源")
            state = _fget(fields, "本盘状态")
            sp = strip_tags(state)
            if re.search(r"确定|一致|可复算", sp) and not re.search(r"冲突|矛盾", sp):
                tone = "ok"
            elif re.search(r"冲突|矛盾", sp):
                tone = "bad"
            else:
                tone = "mid"
            cards.append(
                f'<article class="sf-ct {tone}"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="sf-ct-row"><i>内容</i>{content}</div>'
                f'<div class="sf-ct-row"><i>来源</i>{src}</div>'
                f'<div class="sf-ct-row"><i>本盘状态</i>{state}</div></article>')
        replace(el, f'<div class="sf-cert">{"".join(cards)}</div>')
    # 8.2 交互三阶段 + 辨识问答（同节两个 fc-grid）
    try:
        fcs = blocks_after(soup, "8.2", ["fc-grid"])
    except Exception:
        fcs = []
    if len(fcs) >= 1:
        items = _fc_items(fcs[0])
        if items:
            cards = []
            for title, fields in items:
                act = _fget(fields, "动作")
                go = _fget(fields, "本盘该怎么走")
                cards.append(
                    f'<article class="sf-fl"><header><b>{title}</b></header>'
                    f'<div class="sf-fl-act"><i>动作</i>{act}</div>'
                    f'<p class="sf-fl-go"><i>本盘走法</i>{go}</p></article>')
            replace(fcs[0], f'<div class="sf-flow">{"".join(cards)}</div>')
    if len(fcs) >= 2:
        items = _fc_items(fcs[1])
        if items:
            cards = []
            for title, fields in items:
                q = _fget(fields, "问题")
                ex = _fget(fields, "排除什么")
                cards.append(
                    f'<article class="sf-q"><header><b>{esc(strip_tags(title))}</b></header>'
                    f'<div class="sf-q-main">{q}</div>'
                    f'<p class="sf-q-why"><i>排除什么</i>{ex}</p></article>')
            replace(fcs[1], f'<div class="sf-qs">{"".join(cards)}</div>')
    # 9.1 趋吉
    _run_kv_actions(soup, "9.1")


# ---------------- 16 失物寻人 ----------------

def _sw_tile(lab, val, note, cls=""):
    nt = f'<p>{note}</p>' if strip_tags(note).strip() else ""
    return (f'<article class="sw-tile {cls}"><i>{esc(lab)}</i>'
            f'<b>{val}</b>{nt}</article>')


def _shiwu(soup):
    _run_terms(soup)
    # 1.1 小六壬 · 月日时三宫 → 落宫牌
    el = _sec(soup, "1.1", "tb-kv")
    items = _kv_items(el)
    if items:
        d = {strip_tags(l).strip(): (v, n) for l, v, n in items}
        steps = []
        for key in ("月宫", "日宫", "时宫"):
            if key in d:
                v, n = d[key]
                steps.append(
                    f'<article class="sw-st"><i>{key}</i><b>{esc(strip_tags(v))}</b>'
                    f'<em>{n}</em></article>')
        res_html = ""
        if "落宫" in d:
            v, n = d["落宫"]
            res_html = (
                f'<article class="sw-st res"><i>落宫</i><b>{esc(strip_tags(v))}</b>'
                f'<em>{n}</em></article>')
        tiles = []
        for l, (v, n) in d.items():
            if l in ("月宫", "日宫", "时宫", "落宫"):
                continue
            tiles.append(_sw_tile(l, v, n))
        replace(el, f'<div class="sw-panel"><div class="sw-rail">{"".join(steps)}{res_html}</div>'
                    f'<div class="sw-tiles">{"".join(tiles)}</div></div>')
    # 1.2 六爻 → 静卦盘面
    el = _sec(soup, "1.2", "tb-kv")
    items = _kv_items(el)
    if items:
        d = {strip_tags(l).strip(): (v, n) for l, v, n in items}
        ben = d.get("本卦", ("", ""))
        bian = d.get("变卦", ("", ""))
        lead = (f'<div class="sw-panel-lead"><i>本卦 → 变卦</i>'
                f'<b>{esc(strip_tags(ben[0]))}<i>→</i>{esc(strip_tags(bian[0]))}</b>'
                f'<em>{bian[1]}</em></div>')
        roles_order = ["世爻", "应爻", "官鬼", "子孙", "兄弟", "父母"]
        role_tiles = []
        for key in roles_order:
            if key in d:
                v, n = d[key]
                cls = "use" if ("用神" in strip_tags(n) or "持世" in strip_tags(n)) else ""
                role_tiles.append(_sw_tile(key, v, n, cls))
        facts = []
        for key in ("用神旺衰", "世应关系", "吉凶评分", "用神断语编译"):
            if key in d:
                v, n = d[key]
                facts.append(_sw_tile(key, v, n))
        for l, (v, n) in d.items():
            if l not in ("本卦", "变卦") and l not in roles_order and l not in ("用神旺衰", "世应关系", "吉凶评分", "用神断语编译"):
                facts.append(_sw_tile(l, v, n))
        replace(el, f'<div class="sw-panel">{lead}'
                    f'<div class="sw-tiles">{"".join(role_tiles)}</div>'
                    f'<div class="sw-jkf">{"".join(facts)}</div></div>')
    # 1.3 金口诀 → 四位 + 五动
    el = _sec(soup, "1.3", "tb-kv")
    items = _kv_items(el)
    if items:
        four = []
        dongs = []
        facts = []
        for lab, val, note in items:
            raw_lab = lab
            lp = strip_tags(lab).strip()
            if lp in ("人元", "贵神", "将神", "地分"):
                four.append(
                    f'<article class="sw-four-c"><i>{esc(lp)}</i>'
                    f'<b>{esc(strip_tags(val))}</b><em>{note}</em></article>')
            elif lp.startswith("五动") or lp.startswith("生克断"):
                core = ("<b" in raw_lab) or ("核心信号" in strip_tags(note))
                dongs.append(
                    f'<article class="sw-dong{" core" if core else ""}"><i>{esc(lp)}</i>'
                    f'<b>{val}</b><p>{note}</p></article>')
            else:
                facts.append(_sw_tile(lp, val, note))
        replace(el, f'<div class="sw-panel"><div class="sw-four">{"".join(four)}</div>'
                    f'<div class="sw-dongs">{"".join(dongs)}</div>'
                    f'<div class="sw-jkf">{"".join(facts)}</div></div>')
    # 3.1 / 3.2 / 3.3 三术分歧
    for kw in ("3.1", "3.2", "3.3"):
        el = _sec(soup, kw, "fc-grid")
        items = _fc_items(el)
        if not items:
            continue
        cards = []
        for title, fields in items:
            verdict = _fget(fields, "判什么")
            why = _fget(fields, "依据")
            vp = strip_tags(verdict)
            if re.search(r"难寻|凶", vp) and "吉" not in vp:
                tone = "xiong"
            elif "吉" in vp and "偏凶" not in vp:
                tone = "ji"
            else:
                tone = ""
            cards.append(
                f'<article class="sw-sp"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="sw-sp-verdict {tone}">{verdict}</div>'
                f'<p class="sw-sp-why"><i>依据</i>{why}</p></article>')
        replace(el, f'<div class="sw-splits">{"".join(cards)}</div>')
    # 3.4 排盘口径矛盾
    el = _sec(soup, "3.4", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            two = _fget(fields, "两值")
            fix = _fget(fields, "处理")
            cards.append(
                f'<article class="sw-cl"><header><b>{esc(strip_tags(title))}</b>'
                f'<em>盘面自相矛盾</em></header>'
                f'<div class="sw-cl-two"><i>盘面给的两值</i>{two}</div>'
                f'<div class="sw-cl-fix"><i>本报告处理</i>{fix}</div></article>')
        replace(el, f'<div class="sw-clash">{"".join(cards)}</div>')
    # 5.2 分项得分 → 复用 fs-scores
    el = _sec(soup, "5.2", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            vp = strip_tags(val).strip()
            m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", vp)
            if m:
                num, den = float(m.group(1)), float(m.group(2)) or 1.0
                pct = max(0, min(100, round(num / den * 100)))
                track = f'<div class="fs-strack"><i style="width:{pct}%"></i></div>'
                cls = ""
            else:
                track = ""
                cls = " raw"
            rows.append(
                f'<article class="fs-srow{cls}"><div class="fs-sh">'
                f'<b>{esc(lp)}</b><span class="fs-snum">{esc(vp)}</span></div>'
                f'{track}<p class="fs-snote">{note}</p></article>')
        replace(el, f'<div class="fs-scores">{"".join(rows)}</div>')
    # 5.5 七级定位 → 分带尺
    el = _sec(soup, "5.5", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, note in items:
            raw_lab = lab
            lp = strip_tags(lab).strip()
            vp = strip_tags(val).strip()
            nt = strip_tags(note).strip().lstrip("—－- ").strip()
            cur = ("<b" in raw_lab) or ("本盘" in nt) or ("42" in nt)
            rows.append({"name": lp, "band": vp, "crit": nt, "cur": cur,
                         "tag": "本盘 · 42" if ("42" in nt) else "本盘"})
        _render_band_ladder(el, rows)
    # 7.2 立刻去做 → 行动清单
    _run_kv_actions(soup, "7.2")


# ---------------- 17 测字 ----------------

_CZ_DIMS = ("维度一", "维度二", "维度三", "维度四", "维度五", "维度六")


def _cezi(soup):
    _run_terms(soup)
    # 1.2 测字总览 → 字卡 + 事实
    el = _sec(soup, "1.2", "tb-kv")
    items = _kv_items(el)
    if items:
        hero = ""
        facts = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            if "所测之字" in lp:
                ch = strip_tags(val).strip()
                hero = (f'<div class="cz-char"><i>{esc(lp)}</i>'
                        f'<b>{esc(ch)}</b><em>{note}</em></div>')
            else:
                nt = f'<em>{note}</em>' if strip_tags(note).strip() else ""
                facts.append(f'<div class="cz-fact"><i>{esc(lp)}</i>'
                             f'<span>{val}{nt}</span></div>')
        replace(el, f'<div class="cz-sum">{hero}<div class="cz-facts">{"".join(facts)}</div></div>')
    # 5.2 七级评级
    el = _sec(soup, "5.2", "rec-list")
    items = _rec_items(el)
    if items:
        title, fields = items[0]
        score = strip_tags(_fget(fields, "分数")).strip()
        expl = _fget(fields, "说明")
        m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", score)
        pct = 0
        if m:
            pct = max(0, min(100, round(float(m.group(1)) / (float(m.group(2)) or 1.0) * 100)))
        replace(el, f'<div class="cz-grade"><header><b>{esc(strip_tags(title))}</b>'
                    f'<em>{esc(score)}</em></header>'
                    f'<div class="cz-grade-track"><i style="width:{pct}%"></i></div>'
                    f'<p>{expl}</p></div>')
    # 维度一 ~ 六 → 六维字象卡
    for kw in _CZ_DIMS:
        el = _sec(soup, kw, "tb-kv")
        if el is None:
            continue
        items = _kv_items(el)
        if not items:
            continue
        d = {strip_tags(l).strip(): v for l, v, _n in items}
        head = ""
        subh = ""
        try:
            hs = find_head(soup, kw)
            ht = hs.select_one(".h3-t")
            hsb = hs.select_one(".h3-s")
            head = txt(ht) if ht else txt(hs)
            subh = txt(hsb) if hsb else ""
        except Exception:
            pass
        m = re.search(r"^(维度[一二三四五六])\s*[：:]\s*(.+)$", head)
        if m:
            no, name, sub = m.group(1), m.group(2).strip(), subh
        else:
            no, name, sub = kw, head or "", subh
        concl = d.get("结论", "")
        basis = d.get("依据", "")
        term = d.get("术语解读", "")
        you = d.get("落到你", "")
        neg = d.get("反例", "")
        html = (
            f'<article class="cz-dim"><header><span class="cz-dim-no">{esc(no)}</span>'
            f'<b>{esc(name)}</b>{f"<span>{esc(sub)}</span>" if sub else ""}</header>'
            f'<div class="cz-dim-concl">{concl}</div>'
            f'<div class="cz-dim-mid">'
            f'<div><i>术语解读</i><p class="cz-dim-term">{term}</p></div>'
            f'<div><i>落到你</i><p class="cz-dim-you">{you}</p></div></div>'
            f'{f"<div class=cz-dim-src><i>依据</i>{basis}</div>" if strip_tags(basis).strip() else ""}'
            f'{f"<div class=cz-dim-neg><i>反例</i>{neg}</div>" if strip_tags(neg).strip() else ""}'
            f'</article>')
        replace(el, html)
    # 分歧一：五行归属
    el = _sec(soup, "分歧一", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            basis = _fget(fields, "依据")
            concl = _fget(fields, "结论")
            tend = _fget(fields, "吉凶倾向")
            cards.append(
                f'<article class="cz-sec"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="cz-sec-verdict">{concl}</div>'
                f'<div class="cz-sec-why"><i>依据</i>{basis}</div>'
                f'<p class="cz-sec-res"><i>吉凶倾向</i>{tend}</p></article>')
        replace(el, f'<div class="cz-sects">{"".join(cards)}</div>')
    # 分歧二：拆法
    el = _sec(soup, "分歧二", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            basis = _fget(fields, "依据")
            key = _fget(fields, "拆出之义")
            direc = _fget(fields, "取义方向")
            cards.append(
                f'<article class="cz-sp"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="cz-sp-key">{key}</div>'
                f'<div class="cz-sp-dir"><i>取义方向</i>{direc}</div>'
                f'<p class="cz-sp-why"><i>依据</i>{basis}</p></article>')
        replace(el, f'<div class="cz-split">{"".join(cards)}</div>')
    # 分歧三：吉凶格
    el = _sec(soup, "分歧三", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            basis = _fget(fields, "依据")
            concl = _fget(fields, "结论")
            nm = strip_tags(title)
            cp = strip_tags(concl)
            if "本报告" in nm or "待定" in cp:
                tone = "take"
            elif "吉" in cp and "待定" not in cp:
                tone = "ji"
            else:
                tone = "mid"
            cards.append(
                f'<article class="cz-ge {tone}"><header><b>{esc(nm)}</b></header>'
                f'<div class="cz-ge-verdict"><b>{concl}</b></div>'
                f'<p class="cz-ge-why"><i>依据</i>{basis}</p></article>')
        replace(el, f'<div class="cz-ges">{"".join(cards)}</div>')
    # 8.2 前后事三段
    el = _sec(soup, "8.2", "fc-grid")
    items = _fc_items(el)
    if items:
        stages = []
        for title, fields in items:
            look = strip_tags(_fget(fields, "看什么")).strip()
            judge = _fget(fields, "判什么")
            basis = _fget(fields, "依据")
            body = f'{judge}<span class="ats-sub">依据 · {basis}</span>'
            stages.append({"k": esc(strip_tags(title).strip()), "val": "",
                           "meta": f"看什么 · {esc(look)}" if look else "", "body": body})
        _render_stages(el, stages)
    # 9.1 趋吉
    el = _sec(soup, "9.1", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            act = _fget(fields, "具体")
            why = _fget(fields, "为什么")
            cards.append(
                f'<article class="cz-adv good"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="cz-adv-main"><i>具体</i>{act}</div>'
                f'<p class="cz-adv-why"><i>为什么</i>{why}</p></article>')
        replace(el, f'<div class="cz-advice">{"".join(cards)}</div>')
    # 9.2 避凶
    el = _sec(soup, "9.2", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            avoid = _fget(fields, "规避")
            why = _fget(fields, "依据")
            cards.append(
                f'<article class="cz-adv bad"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="cz-adv-main"><i>规避</i>{avoid}</div>'
                f'<p class="cz-adv-why"><i>依据</i>{why}</p></article>')
        replace(el, f'<div class="cz-advice">{"".join(cards)}</div>')
    # 10.2 判断停在哪 → 能定 / 不能定
    el = _sec(soup, "10.2", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = ['<div class="cz-lim-h"><span>能确定的</span><span>不能确定的</span></div>']
        for lab, val, _n in items:
            rows.append(
                f'<div class="cz-lim"><div class="cz-lim-a">{strip_tags(lab)}</div>'
                f'<div class="cz-lim-b">{val}</div></div>')
        replace(el, f'<div class="cz-limits">{"".join(rows)}</div>')


_MORE3_ATLAS = {"hehun": _hehun, "shefu": _shefu,
                "shiwu": _shiwu, "cezi": _cezi}

METHOD4_CSS = METHOD4_CSS_A + "\n" + METHOD4_CSS_B


# ===== PART EIGHT: 相术 / 天文占 / 其他 =====

METHOD5_CSS_A = r"""
/* ===== 信息图层 J：相术 / 天文占 ===== */
/* —— 18 相术 —— */
.xs-facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4mm 4.6mm;margin:3mm 0 5.6mm}
.xs-f{display:flex;flex-direction:column;min-width:0;padding:2.4mm 0 2.2mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.xs-f.off{border-top-color:var(--line2)}
.xs-f header{display:flex;flex-direction:column;gap:.3mm;padding-bottom:.9mm;border-bottom:.5pt solid var(--line)}
.xs-f header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.xs-f header em{font-style:normal;font-size:6.2pt;line-height:1.5;color:var(--muted)}
.xs-f-val{padding-top:1mm;font-family:var(--serif);font-size:9pt;font-weight:600;line-height:1.62;color:var(--ink)}
.xs-f.off .xs-f-val{color:var(--faint);font-weight:400;font-family:var(--sans);font-size:7.6pt}
.xs-santing{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.xs-st{display:grid;grid-template-columns:18mm 44mm minmax(0,1fr);gap:0 4.4mm;align-items:start;padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.xs-st:last-child{border-bottom:0}
.xs-st> b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.3}
.xs-st.ji > b{color:var(--jade-deep)}
.xs-st.off > b{color:var(--muted)}
.xs-st-mid{display:flex;flex-direction:column;gap:.8mm}
.xs-st-mid span{display:block;font-size:7.4pt;line-height:1.62;color:var(--ink2)}
.xs-st-mid i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.xs-st-right{min-width:0}
.xs-st-judge{margin:0;font-family:var(--serif);font-size:9.2pt;font-weight:600;line-height:1.7;color:var(--ink)}
.xs-st-judge b{color:var(--cinnabar)}
.xs-ststamp{margin-top:1mm;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.08em;
 padding:.05mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);display:inline-block;white-space:nowrap}
.xs-st.off .xs-ststamp{border-color:var(--line2);color:var(--faint)}
.xs-st.ji .xs-ststamp{border-color:var(--jade-deep);color:var(--jade-deep)}
.xs-organs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 4.6mm;margin:3mm 0 5.6mm}
.xs-or g{}
.xs-org{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.xs-org.ji{border-top-color:var(--jade-deep)}
.xs-org.mid{border-top-color:var(--fox-deep)}
.xs-org.xiong{border-top-color:var(--cinnabar)}
.xs-org.off{border-top-color:var(--line2)}
.xs-org header{padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.xs-org header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.xs-org-tags{display:flex;flex-wrap:wrap;gap:.8mm;padding:1mm 0}
.xs-org-tags span{font-size:6.2pt;line-height:1.5;padding:.1mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted)}
.xs-org-state{margin:.4mm 0 0;padding-right:1mm;font-family:var(--serif);font-size:9pt;font-weight:700;line-height:1.5;color:var(--ink);overflow-wrap:anywhere;word-break:break-word}
.xs-org.ji .xs-org-state{color:var(--jade-deep)}
.xs-org.mid .xs-org-state{color:var(--fox-deep)}
.xs-org.xiong .xs-org-state{color:var(--cinnabar)}
.xs-org.off .xs-org-state{color:var(--faint);font-weight:600}
.xs-org p{margin:1mm 0 0;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:6.8pt;line-height:1.6;color:var(--muted)}
.xs-palaces{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4mm 4.6mm;margin:3mm 0 5.6mm}
.xs-pal{display:flex;flex-direction:column;min-width:0;padding:2.4mm 0 2.2mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.xs-pal.off{border-top-color:var(--line2)}
.xs-pal header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.xs-pal header b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.xs-pal header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.06em;
 padding:.05mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.xs-pal-judge{margin:1.2mm 0 1mm;font-family:var(--serif);font-size:8.8pt;font-weight:600;line-height:1.68;color:var(--ink)}
.xs-pal.off .xs-pal-judge{color:var(--faint);font-weight:400;font-family:var(--sans);font-size:7.4pt;line-height:1.6}
.xs-pal-why{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:6.8pt;line-height:1.6;color:var(--muted)}
.xs-pairs{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.xs-pair{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.xs-pair header{padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.xs-pair header b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink);line-height:1.45}
.xs-pair-main{padding:1.4mm 0 1.1mm;font-family:var(--serif);font-size:9.6pt;font-weight:600;line-height:1.68;color:var(--ink)}
.xs-pair-why{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.4pt;line-height:1.66;color:var(--muted)}
.xs-pair-why i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.xs-miss{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.xs-miss-row{display:grid;grid-template-columns:8mm minmax(0,1fr);gap:3mm;padding:2.2mm 0;border-bottom:.5pt solid var(--line)}
.xs-miss-row:last-child{border-bottom:0}
.xs-miss-no{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--fox-deep);line-height:1.3}
.xs-miss-t{padding-bottom:.8mm;border-bottom:.5pt dotted var(--line2);font-family:var(--serif);font-size:10px;font-size:10pt;font-weight:700;color:var(--ink)}
.xs-miss-row .xs-mf{padding:.8mm 0;font-size:7.4pt;line-height:1.66;color:var(--ink2)}
.xs-miss-row .xs-mf i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.4mm}
.xs-miss-row .xs-mf.why{color:var(--ink)}
.xs-times{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.xs-tm{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--jade-deep);border-bottom:.5pt solid var(--line2);background:#fff}
.xs-tm.off{border-top-color:var(--line2)}
.xs-tm header{padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.xs-tm header b{font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.xs-tm-val{padding:1.3mm 0 1mm;font-family:var(--serif);font-size:9.6pt;font-weight:600;line-height:1.65;color:var(--ink)}
.xs-tm.off .xs-tm-val{color:var(--faint);font-family:var(--sans);font-size:8pt;font-weight:400}
.xs-tm-why{margin:auto 0 0;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:6.8pt;line-height:1.6;color:var(--muted)}
/* —— 19 天文占 —— */
.tw-plate{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.tw-prow,.tw-phead{display:grid;grid-template-columns:20mm 36mm 34mm 18mm minmax(0,1fr);gap:0 3.4mm;align-items:center;padding:2.3mm 0;border-bottom:.5pt solid var(--line)}
.tw-phead{padding:1.5mm 0;border-bottom:.5pt solid var(--line2)}
.tw-phead span{font-size:5.8pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.tw-prow:last-child{border-bottom:0}
.tw-pname{display:flex;flex-direction:column;gap:.4mm;min-width:0}
.tw-pname b{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink);line-height:1.3}
.tw-pname em{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.04em;color:var(--muted)}
.tw-pdeg{display:flex;flex-direction:column;gap:.2mm;min-width:0}
.tw-pdeg b{font-family:var(--num);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.3}
.tw-pdeg em{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.tw-pdeg span{font-family:var(--num);font-size:6.8pt;color:var(--muted)}
.tw-palace{display:flex;flex-direction:column;gap:.2mm;min-width:0}
.tw-palace b{font-family:var(--serif);font-size:8.8pt;font-weight:600;color:var(--ink);line-height:1.45}
.tw-palace span{font-size:6.8pt;color:var(--muted)}
.tw-lv{justify-self:start;font-style:normal;font-size:7pt;font-weight:700;letter-spacing:.06em;
 padding:.1mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.tw-lv.miao{border-color:var(--fox-deep);color:var(--fox-deep)}
.tw-lv.wang{border-color:var(--jade-deep);color:var(--jade-deep)}
.tw-lv.xian{border-color:var(--cinnabar);color:var(--cinnabar)}
.tw-meaning{font-size:7.8pt;line-height:1.62;color:var(--ink2);min-width:0}
.tw-meaning i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1.2mm}
.tw-rems{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4.4mm 4.6mm;margin:3mm 0 5.6mm}
.tw-rem{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.tw-rem header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.tw-rem header b{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink)}
.tw-rem header em{margin-left:auto;font-style:normal;font-size:6.2pt;font-weight:700;padding:.1mm 1.1mm;border:.5pt solid var(--line2);color:var(--muted)}
.tw-rem-pos{display:flex;align-items:baseline;gap:1.8mm;padding:1.2mm 0 .9mm}
.tw-rem-pos b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink)}
.tw-rem-pos em{font-style:normal;font-size:6.8pt;color:var(--muted)}
.tw-rem-row{display:flex;align-items:baseline;justify-content:space-between;gap:1.6mm;padding:.8mm 0;border-top:.5pt dotted var(--line2);font-size:6.8pt;color:var(--ink2)}
.tw-rem-row i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.04em;color:var(--faint)}
.tw-rem p{margin:auto 0 0;padding-top:1mm;border-top:.5pt solid var(--line);font-size:7.4pt;line-height:1.64;color:var(--muted)}
.tw-aspects{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.tw-asp{display:grid;grid-template-columns:28mm 34mm minmax(0,1fr);gap:0 4.4mm;align-items:start;padding:2.4mm 0;border-bottom:.5pt solid var(--line)}
.tw-asp:last-child{border-bottom:0}
.tw-asp-h{display:flex;flex-direction:column;gap:.5mm}
.tw-asp-h b{font-family:var(--serif);font-size:12.4pt;font-weight:700;color:var(--ink);line-height:1.3}
.tw-asp-h em{font-style:normal;font-size:7pt;font-weight:700;letter-spacing:.04em;padding:.05mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);align-self:flex-start;white-space:nowrap}
.tw-asp-h em.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.tw-asp-h em.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.tw-asp-h span{font-size:6.8pt;line-height:1.55;color:var(--muted)}
.tw-asp-x{display:flex;flex-direction:column;gap:.2mm}
.tw-asp-x b{font-family:var(--num);font-size:11pt;font-weight:700;color:var(--ink);line-height:1.3}
.tw-asp-x span{font-size:6.8pt;color:var(--muted)}
.tw-asp-read{margin:0;font-size:8pt;line-height:1.7;color:var(--ink2)}
.tw-asp-read b{color:var(--ink)}
.tw-divs{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.tw-div{padding:2.4mm 0;border-bottom:.5pt solid var(--line)}
.tw-div:last-child{border-bottom:0}
.tw-div header{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 2mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.tw-div header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.tw-div-level{font-family:var(--serif);font-size:9pt;font-weight:600;color:var(--ink2)}
.tw-div-stamp{margin-left:auto;font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.1em;
 padding:.05mm 1.3mm;border:.5pt solid var(--jade-deep);color:var(--jade-deep);white-space:nowrap}
.tw-div.off .tw-div-stamp{border-color:var(--line2);color:var(--faint)}
.tw-div-why{padding:1mm 0;font-size:7.4pt;line-height:1.66;color:var(--muted)}
.tw-div-why i,.tw-div-take i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.tw-div-take{padding:1mm 0 0 2.4mm;border-left:1.8pt solid var(--jade-deep);font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.tw-div.off .tw-div-take{border-left-color:var(--line2)}
.tw-div-take b{color:var(--ink)}
.tw-says{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:3mm 0 5.6mm}
.tw-say{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.tw-say.take{border-top-color:var(--jade-deep)}
.tw-say.off{border-top-color:var(--line2)}
.tw-say header{padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.tw-say header b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45}
.tw-say-main{padding:1.2mm 0 1mm;font-family:var(--serif);font-size:9.4pt;font-weight:600;line-height:1.62;color:var(--ink)}
.tw-say-why{padding:1mm 0;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.64;color:var(--muted)}
.tw-say-why i,.tw-say-take i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.tw-say-take{margin:auto 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.66;color:var(--ink2)}
.tw-rates{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 2mm}
.tw-rate{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.tw-rate header{display:flex;flex-wrap:wrap;align-items:baseline;gap:.4mm 2mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.tw-rate header b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink)}
.tw-rate header span{font-size:6.8pt;color:var(--muted)}
.tw-rate-score{display:flex;align-items:baseline;gap:1.4mm;padding:1.2mm 0 .8mm}
.tw-rate-score b{font-family:var(--serif);font-size:21pt;font-weight:700;color:var(--ink);line-height:1}
.tw-rate-score em{font-style:normal;font-family:var(--num);font-size:8pt;color:var(--muted)}
.tw-rate-track{height:1.6mm;background:var(--line);margin-bottom:1.1mm}
.tw-rate-track i{display:block;height:100%;background:var(--fox-deep)}
.tw-rate-why{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.tw-rate-up,.tw-rate-dn{margin:.9mm 0 0;font-size:7pt;line-height:1.64;color:var(--muted)}
.tw-rate-up i,.tw-rate-dn i{font-style:normal;font-size:5.4pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1.2mm}
.tw-total{grid-column:1/-1;display:flex;align-items:baseline;gap:3mm;margin-top:1.4mm;padding:2mm 0;border-top:1.2pt solid var(--fox-deep);border-bottom:1.2pt solid var(--ink)}
.tw-total i{font-style:normal;font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink)}
.tw-total b{font-family:var(--serif);font-size:20pt;font-weight:700;color:var(--fox-deep);line-height:1}
.tw-total em{font-style:normal;font-family:var(--num);font-size:8pt;color:var(--muted)}
.tw-total span{font-family:var(--serif);font-size:10pt;font-weight:600;color:var(--ink)}
@media screen and (max-width:760px){
 .xs-facts,.xs-organs,.xs-palaces,.tw-rems{grid-template-columns:1fr 1fr}
 .xs-st{grid-template-columns:14mm minmax(0,1fr);row-gap:1mm}
 .xs-st-right{grid-column:1/-1}
 .xs-pairs,.xs-times,.tw-rates{grid-template-columns:1fr}
 .tw-phead{display:none}
 .tw-prow{grid-template-columns:1fr 1fr;gap:1mm 4mm}
 .tw-asp{grid-template-columns:1fr;gap:1mm}
 .tw-asp-x{flex-direction:row;align-items:baseline;gap:2mm}
 .tw-says{grid-template-columns:1fr}
}
"""


METHOD5_CSS_B = r"""
/* ===== 信息图层 K：其他（卦象通解） ===== */
.qt-sum{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qt-lead{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 3mm;padding:2.8mm 0 2.4mm;border-bottom:.5pt solid var(--line)}
.qt-lead i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.12em;color:var(--faint);flex:1 1 100%}
.qt-lead b{font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.3}
.qt-lead b em{font-style:normal;color:var(--fox-deep);font-size:11pt;margin:0 1.6mm}
.qt-lead span{font-size:7.4pt;color:var(--muted)}
.qt-tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3.6mm 4.2mm;padding:2mm 0 2.4mm}
.qt-tile{display:flex;flex-direction:column;min-width:0;padding:1.8mm 0 1.6mm;border-top:1.2pt solid var(--line2);border-bottom:.5pt solid var(--line)}
.qt-tile.use{border-top-color:var(--fox-deep)}
.qt-tile i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.08em;color:var(--muted)}
.qt-tile b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);line-height:1.45;margin:.7mm 0 .4mm}
.qt-tile.use b{color:var(--fox-deep)}
.qt-tile p{margin:0;font-size:7pt;line-height:1.62;color:var(--muted)}
.qt-tile p b{font-family:var(--sans);font-size:7pt;color:var(--ink)}
.qt-sects{display:grid;grid-template-columns:1fr 1fr;gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qt-sec{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
.qt-sec header{display:flex;flex-wrap:wrap;align-items:baseline;gap:.4mm 2mm;padding-bottom:1.1mm;border-bottom:.5pt solid var(--line)}
.qt-sec header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
.qt-sec header span{font-size:7.4pt;color:var(--muted)}
.qt-sec-judge{padding:1.3mm 0 1mm;font-family:var(--serif);font-size:9.6pt;font-weight:600;line-height:1.68;color:var(--ink)}
.qt-sec-why{padding:1mm 0 1.2mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.qt-sec-why i,.qt-sec-rel i{font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.08em;color:var(--faint);margin-right:1.2mm}
.qt-sec-why b{color:var(--ink)}
.qt-sec-rel{margin:auto 0 0;padding:1.1mm 0 0 2.4mm;border-left:1.8pt solid var(--fox-deep);border-top:0;font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.qt-sec-rel b{color:var(--ink)}
.qt-rates{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm;margin:3mm 0 5.6mm}
.qt-rate{display:flex;flex-direction:column;min-width:0;padding:2.6mm 0 2.4mm;border-top:1.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);background:#fff}
.qt-rate.ji{border-top-color:var(--jade-deep)}
.qt-rate.mid{border-top-color:var(--fox-deep)}
.qt-rate header{padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.qt-rate header b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
.qt-rate-score{display:flex;align-items:baseline;gap:2mm;padding:1.2mm 0 .8mm}
.qt-rate-score > b{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--ink);line-height:1}
.qt-rate.ji .qt-rate-score > b{color:var(--jade-deep)}
.qt-rate.mid .qt-rate-score > b{color:var(--fox-deep)}
.qt-rate-score > em{font-style:normal;font-size:6.8pt;font-weight:700;letter-spacing:.06em;
 padding:.05mm 1.2mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap;margin-left:auto}
.qt-rate-score > em b{font-family:var(--sans);font-size:inherit;font-weight:700;color:inherit;line-height:1}
.qt-rate-track{height:1.6mm;background:var(--line);margin-bottom:1.1mm}
.qt-rate-track i{display:block;height:100%;background:var(--ink2)}
.qt-rate.ji .qt-rate-track i{background:var(--jade-deep)}
.qt-rate.mid .qt-rate-track i{background:var(--fox-deep)}
.qt-rate p{margin:0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.6pt;line-height:1.68;color:var(--ink2)}
.qt-whys{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qt-why{display:grid;grid-template-columns:7mm 24mm minmax(0,1fr);gap:0 3.4mm;align-items:baseline;padding:2mm 0;border-bottom:.5pt dotted var(--line2)}
.qt-why:last-child{border-bottom:0}
.qt-why>b{font-family:var(--num);font-size:6.4pt;font-weight:600;color:var(--fox-deep);line-height:1.9}
.qt-why>b.qt-why-k{font-family:var(--serif);font-size:9.2pt;font-weight:700;color:var(--ink);line-height:1.55}
.qt-why span{font-size:7.8pt;line-height:1.7;color:var(--ink2)}
.qt-certs{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.qt-cert{padding:2mm 0;border-bottom:.5pt solid var(--line)}
.qt-cert:last-child{border-bottom:0}
.qt-cert-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:.9mm}
.qt-cert-h b{font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink)}
.qt-cert-h em{margin-left:auto;font-style:normal;font-family:var(--num);font-size:10.4pt;font-weight:700;color:var(--fox-deep);white-space:nowrap}
.qt-cert.ji .qt-cert-h em{color:var(--jade-deep)}
.qt-cert.low .qt-cert-h em{color:var(--cinnabar)}
.qt-cert-track{height:1.4mm;background:var(--line);margin-bottom:1mm}
.qt-cert-track i{display:block;height:100%;background:var(--fox-deep)}
.qt-cert.ji .qt-cert-track i{background:var(--jade-deep)}
.qt-cert.low .qt-cert-track i{background:var(--cinnabar)}
.qt-cert-val{margin:0;font-family:var(--serif);font-size:9pt;font-weight:600;line-height:1.68;color:var(--ink)}
.qt-cert-why{margin:.7mm 0 0;font-size:7.2pt;line-height:1.64;color:var(--muted)}
@media screen and (max-width:760px){
 .qt-tiles{grid-template-columns:1fr 1fr}
 .qt-rates{grid-template-columns:1fr}
 .qt-sects{grid-template-columns:1fr}
 .qt-why{grid-template-columns:6mm 1fr;}
 .qt-why>b.qt-why-k{grid-column:2}
 .qt-why span{grid-column:1/-1;margin-top:.4mm}
}
"""


# ---------------- 18 相术 ----------------

def _xiangshu(soup):
    _run_terms(soup)
    # 〇、结构化事实表 → 部位事实卡
    el = _sec(soup, "〇、", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            missing = "未提供" in strip_tags(val)
            cards.append(
                f'<article class="xs-f{" off" if missing else ""}"><header>'
                f'<b>{esc(strip_tags(lab))}</b><em>{note}</em></header>'
                f'<div class="xs-f-val">{val}</div></article>')
        replace(el, f'<div class="xs-facts">{"".join(cards)}</div>')
    # 2.2 三停 → 三停纵览
    el = _sec(soup, "2.2", "tb-vds")
    if el is not None:
        rows = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            bt = txt(badge).strip() if badge else ""
            b_html = inner(badge) if badge else ""
            fields = [(txt(sp.find("i")), field_val(sp)) for sp in vd.select(".tb-rc-body span")]
            part = _fget(fields, "部位")
            duty = _fget(fields, "主事")
            off = "未提供" in bt or "不作断" in bt
            ji = (not off) and bool(re.search(r"成|有基|有门", bt))
            tone = "off" if off else ("ji" if ji else "zhong")
            stamp = "不作断" if off else "有征"
            rows.append(
                f'<article class="xs-st {tone}"><b>{esc(title)}</b>'
                f'<div class="xs-st-mid">'
                f'<span><i>部位</i>{part}</span>'
                f'<span><i>主事</i>{duty}</span></div>'
                f'<div class="xs-st-right"><p class="xs-st-judge">{b_html}</p>'
                f'<em class="xs-ststamp">{stamp}</em></div></article>')
        if rows:
            replace(el, f'<div class="xs-santing">{"".join(rows)}</div>')
    # 2.4 已给五官概览 → 五官成器谱
    el = _sec(soup, "2.4", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            part = _fget(fields, "部位")
            duty = _fget(fields, "所主")
            state = _fget(fields, "本相成器否")
            basis = _fget(fields, "依据")
            sp = strip_tags(state)
            if "未给" in sp or "不作断" in sp:
                tone = "off"
            elif "破" in sp:
                tone = "xiong"
            elif "半成" in sp:
                tone = "mid"
            elif "成" in sp:
                tone = "ji"
            else:
                tone = "off"
            cards.append(
                f'<article class="xs-org {tone}"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="xs-org-tags"><span>{part}</span><span>所主 · {duty}</span></div>'
                f'<div class="xs-org-state">{state}</div>'
                f'<p>{basis}</p></article>')
        replace(el, f'<div class="xs-organs">{"".join(cards)}</div>')
    # 2.5 十二宫已给对应部位
    el = _sec(soup, "2.5", "tb-vds")
    if el is not None:
        cards = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            bt = txt(badge).strip() if badge else ""
            b_html = inner(badge) if badge else ""
            fields = [(txt(sp.find("i")), field_val(sp)) for sp in vd.select(".tb-rc-body span")]
            part = _fget(fields, "部位")
            duty = _fget(fields, "主事")
            off = "未给" in bt or "不作断" in bt
            cards.append(
                f'<article class="xs-pal{" off" if off else ""}"><header>'
                f'<b>{esc(title)}</b><em>{part}</em></header>'
                f'<div class="xs-pal-judge">{b_html}</div>'
                f'<p class="xs-pal-why"><i>主事 · </i>{duty}</p></article>')
        if cards:
            replace(el, f'<div class="xs-palaces">{"".join(cards)}</div>')
    # 4.1 / 4.2 / 4.3 典籍对读
    for kw in ("4.1", "4.2", "4.3"):
        el = _sec(soup, kw, "fc-grid")
        items = _fc_items(el)
        if not items:
            continue
        cards = []
        for title, fields in items:
            main = _fget(fields, "判什么")
            why = _fget(fields, "依据")
            cards.append(
                f'<article class="xs-pair"><header><b>{title}</b></header>'
                f'<div class="xs-pair-main">{main}</div>'
                f'<p class="xs-pair-why"><i>依据</i>{why}</p></article>')
        replace(el, f'<div class="xs-pairs">{"".join(cards)}</div>')
    # 7.1 评分明细 → fs-scores
    el = _sec(soup, "7.1", "rec-list")
    items = _rec_items(el)
    if items:
        rows = []
        for title, fields in items:
            lp = strip_tags(title).strip()
            score = strip_tags(_fget(fields, "分数")).strip()
            full = strip_tags(_fget(fields, "满分")).strip()
            why = _fget(fields, "依据")
            try:
                num = float(re.sub(r"[^\d.]", "", score) or 0)
                den = float(re.sub(r"[^\d.]", "", full) or 0)
                pct = max(0, min(100, round(num / den * 100))) if den else 0
            except Exception:
                pct = 0
            rows.append(
                f'<article class="fs-srow"><div class="fs-sh">'
                f'<b>{esc(lp)}</b><span class="fs-snum">{esc(score)}<em style="font-style:normal;font-size:7pt;color:var(--muted)"> / {esc(full)}</em></span></div>'
                f'<div class="fs-strack"><i style="width:{pct}%"></i></div>'
                f'<p class="fs-snote">{why}</p></article>')
        replace(el, f'<div class="fs-scores">{"".join(rows)}</div>')
    # 7.4 六维白话 → zw-six 卡片
    el = _sec(soup, "7.4", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for i, (lab, val, _n) in enumerate(items, 1):
            raw = val
            if "——" in raw:
                main, evi = raw.split("——", 1)
            elif "—" in raw:
                main, evi = raw.split("—", 1)
            else:
                main, evi = raw, ""
            cards.append(
                f'<article class="zsx-card"><span class="zsx-no">{i:02d}</span>'
                f'<b class="zsx-dim">{esc(strip_tags(lab))}</b>'
                f'<p class="zsx-main">{main.strip()}</p>'
                f'{f"<span class=zsx-evi>{evi.strip()}</span>" if evi.strip() else ""}</article>')
        replace(el, f'<div class="zw-six">{"".join(cards)}</div>')
    # 确定性标注 → zw-cross
    el = _sec(soup, "确定性标注", "tb-vds")
    if el is not None:
        rows = []
        for vd in el.select(".tb-vd"):
            h = vd.select_one(".tb-vd-h")
            title = txt(h.find("b")) if h and h.find("b") else ""
            badge = vd.select_one(".tb-vd-badge")
            rows.append((title, inner(badge) if badge else "", txt(badge) if badge else "",
                         [(txt(sp.find("i")), field_val(sp)) for sp in vd.select(".tb-rc-body span")]))
        _render_zw_cross(el, rows)
    # 9.1 相术能断到的时间
    el = _sec(soup, "9.1", "tb-kv")
    items = _kv_items(el)
    if items:
        cards = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            vp = strip_tags(val)
            off = "断不了" in vp or "未给" in vp
            cards.append(
                f'<article class="xs-tm{" off" if off else ""}"><header>'
                f'<b>{esc(lp)}</b></header>'
                f'<div class="xs-tm-val">{val}</div>'
                f'{f"<p class=xs-tm-why>{note}</p>" if strip_tags(note).strip() else ""}</article>')
        replace(el, f'<div class="xs-times">{"".join(cards)}</div>')
    # 10.4 典籍未收录清单
    el = _sec(soup, "10.4", "rec-list")
    items = _rec_items(el)
    if items:
        rows = []
        for title, fields in items:
            tp = strip_tags(title).strip()
            m = re.match(r"^(\d+)\s*(.+)$", tp)
            no, name = (m.group(1), m.group(2)) if m else ("·", tp)
            books = _fget(fields, "已查书目")
            deal = _fget(fields, "处理")
            rows.append(
                f'<article class="xs-miss-row"><div class="xs-miss-no">{esc(no)}</div>'
                f'<div><div class="xs-miss-t">{esc(name)}</div>'
                f'<div class="xs-mf"><i>已查书目</i>{books}</div>'
                f'<div class="xs-mf why"><i>处理</i>{deal}</div></div></article>')
        replace(el, f'<div class="xs-miss">{"".join(rows)}</div>')


# ---------------- 19 天文占 ----------------

def _tianwen(soup):
    _run_terms(soup)
    # 1.1 七政落位 → 七政星位谱
    el = _sec(soup, "1.1", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = ['<div class="tw-phead"><span>星曜</span><span>黄经（回归 / 恒星）</span>'
                '<span>黄道宫 · 地支 · 宿</span><span>庙旺</span><span>古义</span></div>']
        sky_marks = []
        for key, fields in recs:
            name = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            reg = strip_tags(_fget(fm, "回归")).strip()
            star = strip_tags(_fget(fm, "恒星")).strip()
            palace = strip_tags(_fget(fm, "黄道十二宫")).strip()
            branch = strip_tags(_fget(fm, "地支")).strip()
            xiu = strip_tags(_fget(fm, "二十八宿")).strip()
            miao = strip_tags(_fget(fm, "庙旺")).strip()
            wx = strip_tags(_fget(fm, "五行")).strip()
            gu = _fget(fm, "古义")
            lv_cls = "miao" if miao == "庙" else ("wang" if miao == "旺" else ("xian" if miao == "陷" else ""))
            md = re.search(r"\d+(?:\.\d+)?", reg)
            if md:
                sky_marks.append((float(md.group(0)) % 360.0, name, md.group(0)))
            rows.append(
                f'<article class="tw-prow">'
                f'<div class="tw-pname"><b>{esc(name)}</b><em>五行 · {esc(wx)}</em></div>'
                f'<div class="tw-pdeg"><b>{esc(reg)}</b><em>回归</em>'
                f'<span>恒星 {esc(star)}</span></div>'
                f'<div class="tw-palace"><b>{esc(palace)}</b>'
                f'<span>{esc(branch)} · {esc(xiu)}</span></div>'
                f'<em class="tw-lv {lv_cls}">{esc(miao)}</em>'
                f'<div class="tw-meaning"><i>古义</i>{gu}</div></article>')
        sky_html = ""
        if sky_marks:
            signs = ("白羊", "金牛", "双子", "巨蟹", "狮子", "处女",
                     "天秤", "天蝎", "人马", "摩羯", "宝瓶", "双鱼")
            zcells = "".join(f'<span class="tw-zsign"><b>{s}</b><em>{i * 30}°</em></span>'
                             for i, s in enumerate(signs))
            marks = "".join(
                f'<span class="tw-mk l{i % 3}" style="left:{deg / 360.0 * 100:.2f}%">'
                f'<i></i><b>{esc(name)}</b><em>{esc(deg_s)}°</em></span>'
                for i, (deg, name, deg_s) in enumerate(sorted(sky_marks)))
            sky_html = (
                '<div class="tw-sky"><div class="tw-sky-head"><b>黄道星位图</b>'
                '<span>回归黄经 0°–360° · 七政落点</span></div>'
                f'<div class="tw-sky-band"><div class="tw-zsigns">{zcells}</div>'
                f'<div class="tw-sky-track">{marks}</div></div></div>')
        replace(el, f'<div class="tw-wrap">{sky_html}<div class="tw-plate">{"".join(rows)}</div></div>')
    # 1.2 四余
    el = _sec(soup, "1.2", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        for key, fields in recs:
            name = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            wx = strip_tags(_fget(fm, "五行")).strip()
            hd = strip_tags(_fget(fm, "黄经")).strip()
            palace = strip_tags(_fget(fm, "落宫")).strip()
            branch = strip_tags(_fget(fm, "地支")).strip()
            xiu = strip_tags(_fget(fm, "宿度")).strip()
            gu = _fget(fm, "古义")
            cards.append(
                f'<article class="tw-rem"><header><b>{esc(name)}</b>'
                f'<em>五行 · {esc(wx)}</em></header>'
                f'<div class="tw-rem-pos"><b>{esc(palace)}</b><em>{esc(branch)}</em></div>'
                f'<div class="tw-rem-row"><i>黄经</i><span>{esc(hd)}</span></div>'
                f'<div class="tw-rem-row"><i>宿度</i><span>{esc(xiu)}</span></div>'
                f'<p><i style="font-style:normal;font-size:5.6pt;font-weight:700;letter-spacing:.06em;color:var(--faint);margin-right:1.2mm">古义</i>{gu}</p></article>')
        replace(el, f'<div class="tw-rems">{"".join(cards)}</div>')
    # 1.3 相位
    el = _sec(soup, "1.3", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        rows = []
        for key, fields in recs:
            aspect = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            stars = strip_tags(_fget(fm, "两星")).strip()
            angle = strip_tags(_fget(fm, "角度")).strip()
            tol = strip_tags(_fget(fm, "容许差")).strip()
            jx = strip_tags(_fget(fm, "吉凶")).strip()
            read = _fget(fm, "古法断语")
            tone = "xiong" if "凶" in jx else ("ji" if "吉" in jx else "")
            rows.append(
                f'<article class="tw-asp"><div class="tw-asp-h">'
                f'<b>{esc(aspect)}</b><em class="{tone}">{esc(jx)}</em>'
                f'<span>{esc(stars)}</span></div>'
                f'<div class="tw-asp-x"><b>{esc(angle)}</b><span>容许差 {esc(tol)}</span></div>'
                f'<p class="tw-asp-read">{read}</p></article>')
        replace(el, f'<div class="tw-aspects">{"".join(rows)}</div>')
    # 4.1 / 4.2 分歧逐条 → 取/不取对照
    for kw in ("4.1", "4.2"):
        el = _sec(soup, kw, "rec-list")
        if el is None:
            continue
        cards = []
        for rec in el.select("article.rec"):
            hd = rec.find("header")
            title = inner(hd) if hd else ""
            classes = rec.get("class") or []
            off = "mute" in classes
            fields = []
            for f in rec.select(".rec-f"):
                i = f.find("i")
                s = f.find("span")
                fields.append((txt(i), inner(s) if s else ""))
            level = ""
            for k, v in fields:
                if re.search(r"等级|吉凶", strip_tags(k)):
                    level = v
                    break
            if not level and fields:
                level = fields[0][1]
            why = _fget(fields, "依据")
            take = _fget(fields, "本象处理")
            tp = strip_tags(take).strip()
            if tp.startswith("不取") or "未收录" in tp:
                off = True
            cards.append(
                f'<article class="tw-div{" off" if off else ""}"><header>'
                f'<b>{esc(strip_tags(title))}</b>'
                f'<span class="tw-div-level">{level}</span>'
                f'<em class="tw-div-stamp">{"不取" if off else "取"}</em></header>'
                f'<div class="tw-div-why"><i>依据</i>{why}</div>'
                f'<div class="tw-div-take"><i>本象处理</i>{take}</div></article>')
        if cards:
            replace(el, f'<div class="tw-divs">{"".join(cards)}</div>')
    # 4.3 断语分歧 → 三说卡
    el = _sec(soup, "4.3", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            verdict = _fget(fields, "断语")
            why = _fget(fields, "依据")
            take = _fget(fields, "本象处理")
            tp = strip_tags(take).strip()
            if tp.startswith("取") and not tp.startswith("不取"):
                tone = " take"
            elif tp.startswith("不取") or "未收录" in tp:
                tone = " off"
            else:
                tone = ""
            cards.append(
                f'<article class="tw-say{tone}"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="tw-say-main">{verdict}</div>'
                f'<p class="tw-say-why"><i>依据</i>{why}</p>'
                f'<p class="tw-say-take"><i>本象处理</i>{take}</p></article>')
        replace(el, f'<div class="tw-says">{"".join(cards)}</div>')
    # 6.1 综合评级 → 项评分卡 + 合计
    el = _sec(soup, "6.1", "tb-rcs")
    recs = _rc_items(el)
    if recs:
        cards = []
        total_html = ""
        for key, fields in recs:
            kp = strip_tags(key).strip()
            fm = [(strip_tags(k), v) for k, v in fields]
            full = strip_tags(_fget(fm, "满分")).strip()
            score = strip_tags(_fget(fm, "本象得分")).strip()
            why = _fget(fm, "为什么")
            up = _fget(fm, "上一档")
            dn = _fget(fm, "下一档")
            try:
                num = float(re.search(r"-?\d+(?:\.\d+)?", score).group(0))
                den = float(re.sub(r"[^\d.]", "", full) or 0)
                pct = max(0, min(100, round(num / den * 100))) if den and num > 0 else 0
            except Exception:
                num, pct = 0, 0
            if "合计" in kp or "总分" in kp:
                total_html = (
                    f'<div class="tw-total"><i>合计</i><b>{esc(score)}</b>'
                    f'<em>/ {esc(full)}</em><span>{strip_tags(why)}</span></div>')
                continue
            m = re.match(r"^([^（(]+?)[（(](.+?)[）)]$", kp)
            name, sub = (m.group(1).strip(), m.group(2).strip()) if m else (kp, "")
            up_html = f'<p class="tw-rate-up"><i>为何不是上一档</i>{up}</p>' if strip_tags(up).strip() not in ("", "—") else ""
            dn_html = f'<p class="tw-rate-dn"><i>为何不是下一档</i>{dn}</p>' if strip_tags(dn).strip() not in ("", "—") else ""
            mn = re.match(r"^\s*([-−]?\d+(?:\.\d+)?)\s*(.*)$", score)
            score_num, score_suf = (mn.group(1), mn.group(2).strip()) if mn else (score, "")
            suf_html = f'<em>{esc(score_suf)}</em>' if score_suf else ""
            cards.append(
                f'<article class="tw-rate"><header><b>{esc(name)}</b>'
                f'{f"<span>{esc(sub)}</span>" if sub else ""}</header>'
                f'<div class="tw-rate-score"><b>{esc(score_num)}</b>{suf_html}<em>/ {esc(full)}</em></div>'
                f'<div class="tw-rate-track"><i style="width:{pct}%"></i></div>'
                f'<p class="tw-rate-why">{why}</p>{up_html}{dn_html}</article>')
        replace(el, f'<div class="tw-rates">{"".join(cards)}{total_html}</div>')


# ---------------- 20 其他（卦象通解） ----------------

def _qita(soup):
    _run_terms(soup)
    # 1.2 盘面字段解读 → 卦体档案
    el = _sec(soup, "1.2", "tb-kv")
    items = _kv_items(el)
    if items:
        d = {}
        order = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            d[lp] = (val, note)
            order.append(lp)
        ben = d.get("本卦", ("", ""))
        bian = d.get("变卦", ("", ""))
        lead = (f'<div class="qt-lead"><i>本卦 → 变卦</i>'
                f'<b>{esc(strip_tags(ben[0]))}<em>→</em>{esc(strip_tags(bian[0]))}</b>'
                f'<span>{ben[1]}</span></div>')
        tiles = []
        for key in order:
            if key in ("本卦", "变卦"):
                continue
            v, n = d[key]
            use = " use" if key == "用神" else ""
            nt = f'<p>{n}</p>' if strip_tags(n).strip() else ""
            tiles.append(
                f'<article class="qt-tile{use}"><i>{esc(key)}</i>'
                f'<b>{v}</b>{nt}</article>')
        replace(el, f'<div class="qt-sum">{lead}<div class="qt-tiles">{"".join(tiles)}</div></div>')
    # 分歧并列 → 注家对峙
    el = _sec(soup, "分歧并列", "rec-list")
    items = _rec_items(el)
    if items:
        cards = []
        for title, fields in items:
            tp = strip_tags(title).strip()
            m = re.match(r"^(.+?)[（(](.+?)[）)]$", tp)
            name, tag = (m.group(1).strip(), m.group(2).strip()) if m else (tp, "")
            judge = _fget(fields, "整体判断")
            why = _fget(fields, "代表言论")
            rel = _fget(fields, "与本卦的关系")
            cards.append(
                f'<article class="qt-sec"><header><b>{esc(name)}</b>'
                f'{f"<span>（{esc(tag)}）</span>" if tag else ""}</header>'
                f'<div class="qt-sec-judge">{judge}</div>'
                f'<div class="qt-sec-why"><i>代表言论</i>{why}</div>'
                f'<p class="qt-sec-rel"><i>与本卦的关系</i>{rel}</p></article>')
        replace(el, f'<div class="qt-sects">{"".join(cards)}</div>')
    # 5.1 吉凶评级 → 三层评级牌
    el = _sec(soup, "5.1", "fc-grid")
    items = _fc_items(el)
    if items:
        cards = []
        for title, fields in items:
            rating = _fget(fields, "评级")
            score = strip_tags(_fget(fields, "分值")).strip()
            why = _fget(fields, "说明")
            rp = strip_tags(rating)
            if "平" in rp:
                tone = "mid"
            elif "吉" in rp:
                tone = "ji"
            else:
                tone = ""
            m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", score)
            pct = 0
            if m:
                pct = max(0, min(100, round(float(m.group(1)) / (float(m.group(2)) or 1.0) * 100)))
            cards.append(
                f'<article class="qt-rate {tone}"><header><b>{esc(strip_tags(title))}</b></header>'
                f'<div class="qt-rate-score"><b>{esc(score)}</b><em>{rating}</em></div>'
                f'<div class="qt-rate-track"><i style="width:{pct}%"></i></div>'
                f'<p>{why}</p></article>')
        replace(el, f'<div class="qt-rates">{"".join(cards)}</div>')
    # 5.2 为什么是中平偏吉 → 五条归因
    el = _sec(soup, "5.2", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for i, (lab, val, _n) in enumerate(items, 1):
            rows.append(
                f'<div class="qt-why"><b>{i:02d}</b>'
                f'<b class="qt-why-k">{esc(strip_tags(lab))}</b>'
                f'<span>{val}</span></div>')
        replace(el, f'<div class="qt-whys">{"".join(rows)}</div>')
    # 确定性标注 → 置信阶梯
    el = _sec(soup, "确定性标注", "tb-kv")
    items = _kv_items(el)
    if items:
        rows = []
        for lab, val, note in items:
            lp = strip_tags(lab).strip()
            nt = strip_tags(note).strip()
            m = re.search(r"(\d+)\s*%", nt)
            pct = int(m.group(1)) if m else 100
            reason = re.sub(r"^\s*\d+\s*%\s*确定\s*[（(]?", "", nt).rstrip("）) ").strip()
            if pct >= 90:
                tone = "ji"
            elif pct >= 70:
                tone = "mid"
            else:
                tone = "low"
            rows.append(
                f'<article class="qt-cert {tone}">'
                f'<div class="qt-cert-h"><b>{esc(lp)}</b><em>{pct}%</em></div>'
                f'<div class="qt-cert-track"><i style="width:{pct}%"></i></div>'
                f'<p class="qt-cert-val">{val}</p>'
                f'{f"<p class=qt-cert-why>{esc(reason)}</p>" if reason else ""}</article>')
        replace(el, f'<div class="qt-certs">{"".join(rows)}</div>')


_MORE4_ATLAS = {"xiangshu": _xiangshu, "tianwen": _tianwen, "qita": _qita}

METHOD5_CSS = METHOD5_CSS_A + "\n" + METHOD5_CSS_B

BAZI_REDESIGN_CSS = r"""
/* ===== 06 八字：独特产出信息图 v2 ===== */
.bz-legend{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 7mm;margin:3mm 0 5.6mm;
 border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-lg{display:grid;grid-template-columns:22mm minmax(0,1fr);gap:0 4mm;align-items:baseline;
 padding:2.6mm 0;border-bottom:.5pt dotted var(--line2)}
.bz-lg:last-child{border-bottom:0}
.bz-lg-k{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--fox-deep);
 letter-spacing:.08em;border-left:2.4pt solid var(--fox);padding-left:2.4mm;line-height:1.4}
.bz-lg-v{margin:0;font-size:8.4pt;line-height:1.76;color:var(--ink2)}
.bz-lg-v b{color:var(--ink)}
.bz-wuxing{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);
 background:#fff;padding:2.8mm 0 3mm}
.bz-wx-lead{display:grid;grid-template-columns:22mm minmax(0,1fr);gap:0 4mm;align-items:baseline;
 padding:0 1mm 1.8mm;margin-bottom:2.4mm;border-bottom:.5pt solid var(--line)}
.bz-wx-lead i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.bz-wx-lead div{font-size:8.4pt;line-height:1.7;color:var(--ink2)}
.bz-wx-lead b{color:var(--ink)}
.bz-wx-board{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4.4mm 4mm;padding:0 1mm}
.bz-wx-item{--elc:var(--ink2);display:flex;flex-direction:column;min-width:0;padding:2mm 2mm 1.8mm;
 border-top:2pt solid var(--elc);background:#fff}
.bz-wx-item[data-el="木"]{--elc:var(--jade-deep)}
.bz-wx-item[data-el="火"]{--elc:var(--cinnabar)}
.bz-wx-item[data-el="土"]{--elc:#9A762B}
.bz-wx-item[data-el="金"]{--elc:#8C7B5E}
.bz-wx-item[data-el="水"]{--elc:#2F5F9E}
.bz-wx-el{display:flex;align-items:baseline;justify-content:space-between;gap:1.4mm}
.bz-wx-el b{font-family:var(--serif);font-size:26pt;font-weight:700;line-height:1;color:var(--elc)}
.bz-wx-el em{font-style:normal;font-size:6.2pt;color:var(--faint);white-space:nowrap}
.bz-wx-track{height:2.2mm;margin:1.6mm 0 1.2mm;background:var(--line2);overflow:hidden}
.bz-wx-track i{display:block;height:100%;background:var(--elc)}
.bz-wx-val{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:.4mm 1.4mm}
.bz-wx-val b{font-family:var(--num);font-size:11pt;font-weight:700;color:var(--elc);line-height:1.2}
.bz-wx-val span{font-size:6.4pt;line-height:1.5;color:var(--muted)}
.bz-notes{display:grid;grid-template-columns:repeat(auto-fit,minmax(48mm,1fr));gap:2.6mm 5mm;margin:3mm 0 5.6mm}
.bz-note-card{border-top:1pt solid var(--line2);padding-top:1.6mm}
.bz-note-card i{font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.bz-note-card p{margin:.8mm 0 0;font-size:8pt;line-height:1.7;color:var(--ink2)}
/* 1.4 刑冲合害 */
.bz-rel{grid-template-columns:repeat(auto-fit,minmax(50mm,1fr));gap:4.4mm 6mm}
.bz-rcard{--tone:var(--line2);position:relative;overflow:hidden;padding:2.8mm 0 2.6mm;
 border-top:2pt solid var(--tone);border-bottom:.5pt solid var(--line2);background:#fff}
.bz-rcard.tone-chong{--tone:var(--cinnabar)}
.bz-rcard.tone-he{--tone:var(--jade-deep)}
.bz-rcard.tone-xing{--tone:#9A762B}
.bz-rcard.tone-hai{--tone:var(--fox-deep)}
.bz-rcard.tone-po{--tone:var(--muted)}
.bz-rcard.tone-rest{--tone:var(--line2)}
.bz-rcard header{gap:1.6mm;border-bottom:0;padding-bottom:.6mm}
.bz-rcard-no{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--faint)}
.bz-rcard header b{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink)}
.bz-rcard-glyph{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:30pt;
 font-weight:700;line-height:.9;color:var(--tone);opacity:.22}
.bz-rcard-pair{display:flex;align-items:baseline;gap:3mm;padding:1.8mm 0 1mm}
.bz-rcard-pair b{font-family:var(--serif);font-size:28pt;font-weight:700;line-height:1;color:var(--ink)}
.bz-rcard-pair i{font-style:normal;font-family:var(--serif);font-size:16pt;color:var(--tone)}
.bz-rcard-pos{font-family:var(--serif);font-size:7.8pt;font-weight:600;color:var(--muted);
 padding:0 0 1.1mm;border-bottom:.5pt dotted var(--line2)}
.bz-rcard p{margin-top:1.2mm;font-size:7.8pt;line-height:1.72;color:var(--ink2)}
.bz-rcard p b{color:var(--ink)}
.bz-note{border-left:2.4pt solid var(--fox)!important;padding:1.6mm 0 1.6mm 4mm!important;
 font-family:var(--serif);font-size:9.2pt;line-height:1.8;color:var(--ink2);background:#fff}
/* 1.5 旺衰 */
.bz-ws{grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 6mm}
.bz-wm{border-top:1.8pt solid var(--ink);padding:3mm 0 2.8mm}
.bz-wm header b{font-size:11.4pt}
.bz-wm-score b{font-size:30pt;color:var(--fox-deep)}
.bz-wm-bar{height:2.2mm;margin:1.6mm 0 .8mm;background:var(--line2);overflow:hidden}
.bz-wm-bar i{display:block;height:100%;background:var(--fox)}
.bz-ws-basis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4mm 5mm;margin:-1.8mm 0 5.6mm}
.bz-bs{border-top:1.2pt solid var(--jade-deep);padding-top:1.8mm}
.bz-bs header{display:flex;align-items:baseline;justify-content:space-between;gap:2mm;
 padding-bottom:.8mm;border-bottom:.5pt dotted var(--line2)}
.bz-bs header b{font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink)}
.bz-bs header em{font-style:normal;font-family:var(--num);font-size:7.4pt;font-weight:700;color:var(--jade-deep)}
.bz-bs p{margin:1.1mm 0 0;font-size:7.4pt;line-height:1.7;color:var(--ink2)}
/* 1.6 格局三说 */
.bz-geju{grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:4.4mm 6mm}
.bz-gj{border-top:1.8pt solid var(--ink);padding:2.8mm 0 2.6mm}
.bz-gj.take{border-top-color:var(--fox-deep)}
.bz-gj header{display:flex;align-items:baseline;gap:1.8mm;border-bottom:.5pt solid var(--line);padding-bottom:1.1mm}
.bz-gj-no{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--faint)}
.bz-gj header b{font-size:10.8pt}
.bz-gj-lead{margin-top:1.3mm}
.bz-gj-lead > b:first-child{display:inline-block;padding:.15mm 1.6mm;margin-right:1.2mm;
 border:.5pt solid var(--ink);font-size:6.8pt;font-weight:700;letter-spacing:.06em;color:var(--ink);
 vertical-align:.1em;line-height:1.4}
.bz-gj.take .bz-gj-lead > b:first-child{background:var(--fox-deep);border-color:var(--fox-deep);color:#fff}
/* 1.7 喜忌/评分 */
.bz-xiji{padding:3mm 0 2.8mm}
.bz-xiji-pair{grid-template-columns:minmax(0,1fr) 13mm minmax(0,1fr);gap:0 5mm;padding-bottom:3mm}
.bz-xj{--tone:var(--jade-deep);padding:2.4mm 0 2mm;border-top:1.8pt solid var(--tone);background:#fff}
.bz-xj.alt{--tone:var(--cinnabar)}
.bz-xj header b{font-size:10pt}
.bz-xj-chips{gap:1.6mm;margin:2mm 0 1.4mm}
.bz-xj-chip{display:inline-flex;align-items:center;gap:1.8mm;padding:0;border:0;background:none}
.bz-xj-chip > i{font-style:normal;display:inline-grid;place-items:center;width:7mm;height:7mm;
 border:.5pt solid var(--tone);font-family:var(--serif);font-size:7.4pt;font-weight:700;color:var(--tone)}
.bz-xj-chip.fav{--tone:var(--jade-deep)}
.bz-xj-chip.bad{--tone:var(--cinnabar)}
.bz-xj-chip:not(.fav):not(.bad){--tone:var(--muted)}
.bz-xj-els{display:inline-flex;flex-wrap:wrap;gap:1.2mm}
.bz-xj-el{display:inline-grid;place-items:center;min-width:8mm;height:8mm;padding:0 1mm;
 border:.5pt solid var(--line2);font-family:var(--serif);font-size:13pt;font-weight:700;
 line-height:1;color:var(--tone);background:#FCFBF8}
.bz-xj-chip.fav .bz-xj-el{border-color:var(--jade-deep)}
.bz-xj-chip.bad .bz-xj-el{border-color:var(--cinnabar)}
.bz-xiji-mid{width:12mm;height:12mm;display:grid;place-items:center;font-family:var(--serif);
 font-size:8.4pt;color:var(--ink);border:1pt solid var(--ink);writing-mode:horizontal-tb;justify-self:center}
.bz-facts{grid-template-columns:repeat(2,minmax(0,1fr));gap:0 7mm;border-top:.5pt solid var(--line);padding-top:1.4mm}
.bz-fact{grid-template-columns:24mm minmax(0,1fr);padding:2mm 0;border-bottom:.5pt dotted var(--line2)}
.bz-fact.score{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:2.4mm;align-items:baseline;
 border-bottom:1.2pt solid var(--ink);padding:2mm 0 2.4mm;margin-bottom:1mm}
.bz-fact.score > i{font-size:6.2pt}
.bz-score-b{display:inline-flex;align-items:baseline;gap:.4mm}
.bz-score-num{font-family:var(--serif);font-size:30pt;font-weight:700;line-height:.95;color:var(--fox-deep)}
.bz-score-den{font-family:var(--num);font-size:9pt;font-weight:600;color:var(--muted)}
.bz-score-tier{display:inline-block;margin-left:2.6mm;font-size:7.4pt;line-height:1.6;color:var(--ink2)}
.bz-score-meter{grid-column:1/-1;height:2.2mm;background:var(--line2);overflow:hidden}
.bz-score-meter i{display:block;height:100%;background:var(--fox)}
.bz-fact.score > em{grid-column:1/-1;margin-top:0;font-size:7.4pt;color:var(--muted)}
/* 大运 */
.bz-dayun{position:relative;gap:4.4mm 5mm}
.bz-dy{border-top:1.8pt solid var(--line2);padding:2.6mm 0 2.4mm}
.bz-dy.current{border-top-color:var(--fox-deep);background:#FDFAF7}
.bz-dy-name{font-size:20pt}
.bz-dy-meta span{border:0;border-left:2pt solid var(--line2);padding:.1mm 0 .1mm 1.6mm;background:none}
.bz-dy.current .bz-dy-meta span{border-left-color:var(--fox)}
.bz-dy-now{font-size:6pt;letter-spacing:.1em;color:var(--fox-deep)}
/* 5.2 五神 */
.bz-fives{grid-template-columns:repeat(5,minmax(0,1fr));gap:4mm 4.4mm;margin:3mm 0 5.6mm}
.bz-five{--tone:var(--line2);position:relative;border-top:2pt solid var(--tone);padding:2.6mm 2.4mm 2.4mm}
.bz-five.use{--tone:var(--fox-deep)}
.bz-five.fav{--tone:var(--jade-deep)}
.bz-five.bad{--tone:var(--cinnabar)}
.bz-five.chou{--tone:var(--muted)}
.bz-five-no{position:absolute;right:2mm;top:2mm;font-style:normal;font-family:var(--num);
 font-size:6pt;font-weight:700;color:var(--faint)}
.bz-five header{gap:2mm;padding-right:4mm}
.bz-five header b{font-family:var(--serif);font-size:10pt}
.bz-five-seal{margin-left:auto;display:inline-grid;place-items:center;width:7mm;height:7mm;
 border:.5pt solid var(--tone);font-family:var(--serif);font-size:8pt;font-weight:700;color:var(--tone)}
.bz-five-wx{font-size:32pt;margin:1.4mm 0 .8mm;color:var(--tone);line-height:1}
.bz-five-gz{font-size:7pt;padding-bottom:1.2mm;border-bottom:.5pt dotted var(--line2)}
.bz-five p{font-size:7.2pt;line-height:1.68}
/* 5.3 病药 */
.bz-bingyao{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5.6mm 8mm;
 margin:3mm 0 5.6mm;padding:3mm 0;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-by-wing{--tone:var(--cinnabar);display:flex;flex-direction:column;min-width:0;padding:0 1mm}
.bz-by-wing.yao{--tone:var(--jade-deep)}
.bz-by-wing > header{display:flex;align-items:center;gap:3mm;padding-bottom:2mm;border-bottom:.5pt solid var(--line)}
.bz-by-seal{display:inline-grid;place-items:center;width:11mm;height:11mm;border:1.2pt solid var(--tone);
 font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--tone);line-height:1}
.bz-by-h{display:flex;flex-direction:column;gap:.4mm}
.bz-by-h b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink);letter-spacing:.04em}
.bz-by-h i{font-style:normal;font-size:6.2pt;color:var(--faint);letter-spacing:.08em}
.bz-by-steps{list-style:none;margin:1.6mm 0 0;padding:0}
.bz-by-step{display:grid;grid-template-columns:8mm minmax(0,1fr);gap:2mm;padding:1.8mm 0;
 border-bottom:.5pt dotted var(--line2)}
.bz-by-step:last-child{border-bottom:0}
.bz-by-no{font-family:var(--num);font-size:6.4pt;font-weight:700;color:var(--tone);padding-top:.4mm}
.bz-by-txt b{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink);line-height:1.5}
.bz-by-txt p{margin:.6mm 0 0;font-size:7.8pt;line-height:1.72;color:var(--ink2)}
.bz-by-txt p b{color:var(--ink)}
/* 5.5 三关 */
.bz-gates{grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm}
.bz-gate{--tone:var(--fox-deep);border-top:1.8pt solid var(--ink);padding:2.8mm 0 2.6mm}
.bz-gate.tone-b{--tone:var(--fox-deep)}
.bz-gate.tone-c{--tone:var(--cinnabar)}
.bz-gate header{gap:1.6mm}
.bz-gate-no{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--faint)}
.bz-gate header b{font-size:11.4pt}
.bz-gate-stamp{display:inline-grid;place-items:center;min-width:10mm;height:8mm;padding:0 1.4mm;
 border:1pt solid var(--tone);font-family:var(--serif);font-size:8.4pt;font-weight:700;color:var(--tone)}
/* 5.4 十神组合 */
.bz-combos{grid-template-columns:repeat(2,minmax(0,1fr));gap:4mm 6mm}
.bz-cb{--tone:var(--line2);border-top:1.8pt solid var(--tone);padding:2.4mm 0 2.2mm}
.bz-cb.ji{--tone:var(--jade-deep)}
.bz-cb.mid{--tone:var(--fox-deep)}
.bz-cb.off{--tone:var(--line2)}
.bz-cb header{gap:1.6mm}
.bz-cb-no{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--faint)}
.bz-cb header b{font-size:10.8pt}
.bz-cb-stamp{border:1pt solid var(--tone);color:var(--tone);font-size:6.8pt;padding:.2mm 1.6mm}
.bz-cb p{color:var(--ink2)}
.bz-cb.off p{color:var(--muted)}
/* 8.2 流年 */
.bz-years{grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm}
.bz-year{--tone:var(--ink);position:relative;border-top:2pt solid var(--tone);padding:2.8mm 0 2.4mm}
.bz-year.current{--tone:var(--fox-deep);background:#FDFAF7}
.bz-year-no{font-family:var(--num);font-size:6pt;font-weight:700;color:var(--faint);margin-right:1mm}
.bz-year header b{font-size:20pt}
.bz-year-tags span{border:0;border-left:2pt solid var(--line2);padding:.1mm 0 .1mm 1.4mm;font-size:6.8pt}
.bz-year-tags span.xiong{border-left-color:var(--cinnabar);color:var(--cinnabar)}
.bz-year-tags span.ji{border-left-color:var(--jade-deep);color:var(--jade-deep)}
.bz-year-rel{font-size:9pt}
.bz-year-break{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm;margin:2.4mm 0 5.6mm}
.bz-yb{position:relative;border-top:1.2pt solid var(--fox);padding:2.4mm 0 1.8mm}
.bz-yb-no{font-family:var(--num);font-size:6pt;font-weight:700;color:var(--fox-deep);margin-right:1.4mm}
.bz-yb b{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink)}
.bz-yb p{margin:.8mm 0 0;font-size:7.8pt;line-height:1.7;color:var(--ink2)}
/* 8.3 前事 */
.bz-retro{grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 5mm}
.bz-rt{border-top:1.8pt solid var(--ink);padding:2.4mm 0 2.2mm}
.bz-rt-score b{font-size:24pt;color:var(--fox-deep)}
.bz-rt-bar{height:2mm;margin:.4mm 0 1.2mm;background:var(--line2);overflow:hidden}
.bz-rt-bar i{display:block;height:100%;background:var(--fox)}
.bz-rt:has(.bz-rt-dir.xiong) .bz-rt-bar i{background:var(--cinnabar)}
.bz-rt:has(.bz-rt-dir.ji) .bz-rt-bar i{background:var(--jade-deep)}
/* 8.4 后事刻度 */
.bz-future{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);
 background:#fff;padding:3mm 0 2.8mm}
.bz-fu-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0 4mm;padding:0 1mm}
.bz-fu-col{position:relative;min-width:0;padding:3.4mm 0 0;border-top:.5pt solid var(--line)}
.bz-fu-col::before{content:"";position:absolute;left:0;top:-1.4mm;width:2.6mm;height:2.6mm;
 background:var(--ink)}
.bz-fu-col:first-child::before{background:var(--fox-deep)}
.bz-fu-year{display:flex;align-items:baseline;gap:2mm;padding-bottom:1mm}
.bz-fu-year b{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1}
.bz-fu-year span{font-family:var(--serif);font-size:8.4pt;color:var(--muted)}
.bz-fu-period{display:block;font-style:normal;font-family:var(--serif);font-size:8.4pt;font-weight:600;
 color:var(--fox-deep);line-height:1.55;padding-bottom:1.1mm;border-bottom:.5pt dotted var(--line2)}
.bz-fu-note{margin-top:1.2mm}
.bz-fu-note p{margin:0 0 .8mm;font-size:7.4pt;line-height:1.68;color:var(--ink2)}
.bz-fu-note p:last-child{margin-bottom:0}
.bz-fu-note p b{color:var(--ink)}
/* 9.1 趋吉七件套 */
.bz-lucky{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 7mm;margin:3mm 0 5.6mm}
.bz-lk{border-top:1.5pt solid var(--ink);padding:2.4mm 0 2.2mm;break-inside:avoid}
.bz-lk:nth-child(odd){border-top-color:var(--fox-deep)}
.bz-lk header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1mm;
 border-bottom:.5pt solid var(--line)}
.bz-lk-no{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--faint)}
.bz-lk-k{font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink);letter-spacing:.06em}
.bz-lk-main{margin:1.3mm 0 0;font-size:8.6pt;line-height:1.72;color:var(--ink)}
.bz-lk-main b{font-family:var(--serif);font-weight:700}
.bz-lk-why{margin:1mm 0 0;padding-top:.9mm;border-top:.5pt dotted var(--line2);
 font-size:7.2pt;line-height:1.68;color:var(--muted)}
.bz-lk-why i{font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.12em;color:var(--faint);margin-right:1.4mm}
/* 9.2 避凶 */
.bz-avoid{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);
 border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-av{display:grid;grid-template-columns:9mm 8mm minmax(0,1fr);gap:2.4mm;align-items:start;
 padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.bz-av:last-child{border-bottom:0}
.bz-av-seal{display:inline-grid;place-items:center;width:8.4mm;height:8.4mm;border:1pt solid var(--cinnabar);
 font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--cinnabar);line-height:1}
.bz-av-no{font-family:var(--num);font-size:6.4pt;font-weight:700;color:var(--faint);padding-top:1mm}
.bz-av-b p{margin:0;font-size:8pt;line-height:1.74;color:var(--ink2)}
.bz-av-b p > b:first-child{display:block;margin-bottom:.6mm;font-family:var(--serif);
 font-size:10.4pt;font-weight:700;color:var(--ink);line-height:1.5}
.bz-av-b b{color:var(--ink)}
@media screen and (max-width:760px){
 .bz-legend,.bz-ws-basis,.bz-wuxing .bz-wx-board,.bz-fives,.bz-gates,.bz-years,.bz-year-break,.bz-future .bz-fu-grid,.bz-bingyao,.bz-lucky{grid-template-columns:1fr}
 .bz-wx-board,.bz-fu-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
 .bz-xiji-pair{grid-template-columns:1fr}
 .bz-xiji-mid{writing-mode:horizontal-tb}
 .bz-av{grid-template-columns:8mm minmax(0,1fr)}
 .bz-av-no{display:none}
 .bz-lk{grid-template-columns:1fr}
}
"""


BAZI_REDESIGN_CSS_V2 = r"""
/* ===== 06 八字：v3 版面编排（去表格化） ===== */
body[data-shufa="bazi"] .source-p{font-family:var(--serif);font-size:9.2pt;line-height:1.88;color:var(--ink2);
 margin:2.4mm 0 4mm;padding-left:4mm;border-left:1pt solid var(--line2)}
body[data-shufa="bazi"] .source-p.point{border-left-color:var(--fox);padding-left:4.4mm}
body[data-shufa="bazi"] .source-p.point .p-label{display:block;margin-bottom:1mm;font-family:var(--serif);
 font-size:8.2pt;font-weight:700;letter-spacing:.1em;color:var(--fox-deep)}
body[data-shufa="bazi"] .lead-p{font-size:9pt;line-height:1.85;color:var(--ink2);margin:2.4mm 0 4mm}
body[data-shufa="bazi"] .lead-p > b{display:block;font-family:var(--serif);font-size:10pt;color:var(--ink);margin-bottom:.6mm}
body[data-shufa="bazi"] .bz-marginal{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:3mm;align-items:start;
 margin:2.6mm 0 4.6mm;padding:2.4mm 0;border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#FCFBF8}
.bz-marginal-mark{display:inline-grid;place-items:center;width:9mm;height:9mm;margin:0 auto;border:1pt solid var(--fox-deep);
 font-family:var(--serif);font-size:14pt;font-weight:700;color:var(--fox-deep);line-height:1}
.bz-marginal > div{font-size:8.8pt;line-height:1.85;color:var(--ink2)}
.bz-marginal > div b{color:var(--ink)}
/* 元局档案 */
.bz-yj{border-top:1.6pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:0 0 3mm;margin:3mm 0 5.6mm}
.bz-yj-hero{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1.3fr) auto;gap:0 7mm;align-items:stretch;
 border-bottom:.5pt solid var(--line);padding:3mm 0 2.8mm}
.bz-yj-hero > div{display:flex;flex-direction:column;justify-content:center;min-width:0;padding-right:5mm}
.bz-yj-hero > div + div{border-left:.5pt solid var(--line2);padding-left:5mm}
.bz-yj-hero i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.14em;color:var(--faint);margin-bottom:.8mm}
.bz-yj-id{flex-direction:row!important;align-items:baseline;gap:2.4mm;flex-wrap:wrap}
.bz-yj-id i{flex:100%}
.bz-yj-master{font-family:var(--serif);font-size:40pt;font-weight:700;line-height:.95;color:var(--ink)}
.bz-yj-id em{font-style:normal;font-family:var(--serif);font-size:12pt;color:var(--muted)}
.bz-yj-gj b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--fox-deep);line-height:1.35}
.bz-yj-gj span{font-size:7.2pt;line-height:1.6;color:var(--muted);margin-top:.6mm}
.bz-yj-score{flex-direction:row!important;flex-wrap:wrap;align-items:baseline;gap:0 1.2mm;padding-right:0;min-width:29mm}
.bz-yj-score i{flex:0 0 100%;margin-bottom:0}
.bz-yj-score b{font-family:var(--serif);font-size:28pt;font-weight:700;line-height:1;color:var(--fox-deep)}
.bz-yj-score b em{font-family:var(--num);font-size:8pt;font-style:normal;color:var(--muted)}
.bz-yj-score span{font-family:var(--serif);font-size:9pt;color:var(--ink2)}
.bz-yj-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 8mm;padding:3mm 0 0}
.bz-yj-sec{min-width:0}
.bz-yj-sec h4{display:flex;align-items:center;gap:1.8mm;margin:0 0 2mm;padding-bottom:1.2mm;
 border-bottom:.5pt solid var(--line);font-family:var(--serif);font-size:9.4pt;font-weight:700;
 letter-spacing:.12em;color:var(--ink)}
.bz-yj-sec h4 i{width:2.4mm;height:2.4mm;background:var(--fox);display:inline-block;flex:0 0 auto}
.bz-yj-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2mm 4mm}
.bz-yj-tile{display:flex;flex-direction:column;gap:.6mm;min-width:0;padding:1.4mm 0 1.2mm;border-top:.5pt solid var(--line2)}
.bz-yj-tile.wide{grid-column:1/-1}
.bz-yj-tile i{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.bz-yj-tile b{font-family:var(--serif);font-size:8.6pt;font-weight:600;line-height:1.55;color:var(--ink2)}
.bz-yj-ws{display:flex;flex-direction:column;gap:2mm}
.bz-yj-wsrow{display:flex;flex-direction:column;gap:.8mm;padding-bottom:1.6mm;border-bottom:.5pt dotted var(--line2)}
.bz-yj-wsrow:last-child{border-bottom:0}
.bz-yj-ws-h{display:flex;align-items:baseline;gap:2mm}
.bz-yj-ws-h i{font-style:normal;font-size:7.2pt;font-weight:700;color:var(--ink2);min-width:22mm}
.bz-yj-ws-h b{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--fox-deep);line-height:1}
.bz-yj-ws-h b em{font-family:var(--sans);font-size:6pt;font-style:normal;color:var(--muted);margin-left:.6mm}
.bz-yj-ws-h strong{font-family:var(--serif);font-size:8.8pt;font-weight:600;color:var(--ink)}
.bz-yj-ws-track{height:1.8mm;background:var(--line2);overflow:hidden}
.bz-yj-ws-track i{display:block;height:100%;background:var(--fox)}
.bz-yj-wsrow p{margin:0;font-size:6.8pt;line-height:1.55;color:var(--muted)}
.bz-yj-xj{display:flex;flex-direction:column;gap:2mm}
.bz-yj-xjrow{display:flex;flex-direction:column;gap:1mm;padding-bottom:1.6mm;border-bottom:.5pt dotted var(--line2)}
.bz-yj-xjrow:last-child{border-bottom:0}
.bz-yj-xjrow > em{font-style:normal;font-size:6.6pt;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.bz-yj-xj-chips{display:flex;flex-wrap:wrap;gap:1.4mm 2.4mm}
.bz-yj-chip{display:inline-flex;align-items:center;gap:1.6mm;border:0;padding:0;background:none}
.bz-yj-chip > i{display:inline-grid;place-items:center;width:6.6mm;height:6.6mm;border:.5pt solid var(--muted);
 font-style:normal;font-family:var(--serif);font-size:7pt;font-weight:700;color:var(--muted)}
.bz-yj-chip.fav > i{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-yj-chip.fav{--tone:var(--jade-deep)}
.bz-yj-chip.bad{--tone:var(--cinnabar)}
.bz-yj-chip:not(.fav):not(.bad){--tone:var(--muted)}
.bz-yj-chip.bad > i{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-yj-qi{display:grid;grid-template-columns:1fr;gap:2mm}
.bz-yj-qh,.bz-yj-qy{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2mm;align-items:baseline;
 padding-bottom:1.8mm;border-bottom:.5pt dotted var(--line2)}
.bz-yj-qy{border-bottom:0}
.bz-yj-qh > i,.bz-yj-qy > i{font-style:normal;font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.bz-yj-qh > div{font-family:var(--serif);font-size:9.4pt;font-weight:600;color:var(--ink);line-height:1.5}
.bz-yj-qy > div{display:flex;flex-wrap:wrap;gap:1mm 1.6mm}
.bz-yj-qy span{font-size:7pt;line-height:1.5;color:var(--ink2);border-left:1.5pt solid var(--line2);padding-left:1.6mm}
/* 大运九步卡片 */
.bz-dy9{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);padding:0 0 2.6mm;background:#fff}
.bz-dy9-bar{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;padding:2mm 2mm 1.4mm;border-bottom:.5pt solid var(--line)}
.bz-dy9-bar b{font-family:var(--serif);font-size:9.4pt;font-weight:700;letter-spacing:.12em;color:var(--ink)}
.bz-dy9-bar i{font-style:normal;font-size:6.2pt;color:var(--muted)}
.bz-dy9-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3.6mm 4.4mm;padding:2.4mm 2mm 0}
.bz-dy9-card{position:relative;display:flex;flex-direction:column;min-width:0;padding:2mm 2mm 1.8mm;
 border-top:1.2pt solid var(--line2);background:#fff}
.bz-dy9-card.current{background:#FDF8F4;border-top:2pt solid var(--fox-deep)}
.bz-dy9-card.ji{border-top-color:var(--jade-deep)}
.bz-dy9-card.xiong{border-top-color:var(--cinnabar)}
.bz-dy9-card.current.ji{border-top-color:var(--fox-deep)}
.bz-dy9-card-top{display:flex;align-items:baseline;gap:1.8mm}
.bz-dy9-no{font-family:var(--num);font-size:7pt;font-weight:700;color:var(--fox-deep)}
.bz-dy9-period{font-family:var(--num);font-size:6.4pt;color:var(--muted);letter-spacing:.02em}
.bz-dy9-j{margin-left:auto;font-style:normal;font-size:6.4pt;font-weight:700;letter-spacing:.08em;
 padding:.15mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted);white-space:nowrap}
.bz-dy9-j.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-dy9-j.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-dy9-j.zhong{border-color:var(--fox);color:var(--fox-deep)}
.bz-dy9-hero{display:flex;align-items:center;gap:3mm;padding:1.8mm 0 .8mm}
.bz-dy9-gz{display:inline-flex;gap:.6mm}
.bz-dy9-card .bz-dy9-gz b{font-family:var(--serif);font-size:26pt;font-weight:700;line-height:1;color:var(--wxc,var(--ink))}
.bz-dy9-sub{display:flex;flex-direction:column;gap:.8mm;min-width:0}
.bz-dy9-ten{font-size:7.2pt;line-height:1.45;color:var(--ink2)}
.bz-dy9-stage{font-size:6.4pt;color:var(--muted)}
/* 旺衰双法 + 四维柱 */
.bz-wm header{display:flex;align-items:baseline;gap:2mm}
.bz-wm header b{font-size:11.8pt}
.bz-wm-score{display:grid;grid-template-columns:auto 1fr;gap:1mm 3mm;align-items:center;padding-top:1.8mm}
.bz-wm-score > b{grid-column:1;grid-row:1;font-size:46pt;line-height:.9;letter-spacing:-.02em}
.bz-wm-score > span{grid-column:2;grid-row:1;font-family:var(--serif);font-size:10.8pt;color:var(--ink);line-height:1.4}
.bz-wm-score > .bz-wm-bar{grid-column:1/-1;grid-row:2;height:2.4mm;margin:1.4mm 0 0;background:var(--line2);
 position:relative;overflow:hidden}
.bz-wm-score > .bz-wm-bar i{display:block;height:100%;background:var(--fox)}
.bz-wm-score > .bz-wm-bar::after{content:"";position:absolute;inset:0;pointer-events:none;
 background:repeating-linear-gradient(90deg,transparent 0,transparent calc(10% - .4pt),#fff calc(10% - .4pt),#fff 10%)}
.bz-ws-basis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 6mm;margin:-1mm 0 5.6mm;
 border-top:.5pt solid var(--line);padding-top:2.6mm}
.bz-bs{border-top:0;padding-top:0}
.bz-bs header{padding-bottom:.6mm}
.bz-bs header b{font-size:10.2pt}
.bz-bs header em{font-family:var(--num);font-size:9pt;color:var(--fox-deep)}
.bz-bs-meter{height:22mm;display:flex;align-items:flex-end;background:
 linear-gradient(to top,var(--line2) .5pt,transparent .5pt) 0 100%/100% 25% repeat-y;
 margin:1.4mm 0 1.2mm;border-bottom:.5pt solid var(--line2);padding:0 1.4mm}
.bz-bs-meter i{display:block;width:100%;background:var(--jade-deep);min-height:1mm}
.bz-bs p{font-size:7.2pt;line-height:1.65}
/* 1.5 两票并置 */
.bz-votes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 7mm;margin:3mm 0 5.6mm}
.bz-vote{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:2.6mm;align-items:start;
 padding:2.8mm 0 2.4mm;border-top:2pt solid var(--cinnabar);background:#fff}
.bz-vote.ji{border-top-color:var(--jade-deep)}
.bz-vote-seal{display:inline-grid;place-items:center;width:10mm;height:10mm;border:1pt solid var(--cinnabar);
 font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--cinnabar);line-height:1}
.bz-vote.ji .bz-vote-seal{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-vote-no{display:block;font-family:var(--num);font-size:6pt;font-weight:700;color:var(--faint)}
.bz-vote-body > b{display:block;font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink);line-height:1.5;margin:.6mm 0 1mm}
.bz-vote-body p{margin:0;font-size:8pt;line-height:1.78;color:var(--ink2)}
/* 格局三说 */
.bz-gj-core{display:grid;grid-template-columns:16mm minmax(0,1fr);gap:3mm;align-items:center;margin-top:1.8mm}
.bz-gj-seal{display:inline-grid;place-items:center;width:15mm;height:15mm;border:1.2pt solid var(--ink);
 font-family:var(--serif);font-size:16pt;font-weight:700;color:var(--ink);line-height:1.05;text-align:center;padding:1mm}
.bz-gj.take .bz-gj-seal{background:var(--fox-deep);border-color:var(--fox-deep);color:#fff;font-size:14pt}
.bz-gj-lead{margin:0;font-family:var(--serif);font-size:9.2pt;line-height:1.76;color:var(--ink)}
.bz-gj-lead > b{color:var(--cinnabar)}
.bz-gj.take .bz-gj-lead > b{color:var(--fox-deep)}
.bz-gj-why{margin-top:1.4mm;padding-top:1.1mm;border-top:.5pt dotted var(--line2);font-size:7.2pt;line-height:1.68;color:var(--muted)}
.bz-why{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:3mm;align-items:start;margin:3mm 0 5.6mm;
 padding:2.8mm 0;border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line);background:#FCFBF8}
.bz-why-mark{display:inline-grid;place-items:center;width:11mm;height:11mm;margin:0 auto;border:1pt solid var(--ink);
 font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1}
.bz-why-body b{display:block;font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);line-height:1.5;margin-bottom:.8mm}
.bz-why-body p{margin:0;font-size:8.2pt;line-height:1.78;color:var(--ink2)}
/* 喜忌 + 评分 */
.bz-xj-chips{gap:1.8mm 2.6mm}
.bz-xj-chip > i{width:7.4mm;height:7.4mm;font-size:8pt}
.bz-xj-el{min-width:9mm;height:9mm;font-size:15pt}
.bz-xiji-mid{width:13mm;height:13mm;border-width:1.2pt;font-size:8pt}
.bz-facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3.6mm 7mm;border-top:.5pt solid var(--line);padding-top:2.4mm}
.bz-fact{display:flex;flex-direction:column;gap:.8mm;border-top:1pt solid var(--line2);padding:2mm 0 1.6mm;border-bottom:0}
.bz-fact > i{font-size:6pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.bz-fact-b p.bz-fact-v{font-family:var(--serif);font-size:10.4pt;font-weight:600;color:var(--ink);line-height:1.55;margin:0}
.bz-fact-b em{font-style:normal;font-size:6.8pt;line-height:1.55;color:var(--muted);margin-top:.6mm;display:block}
.bz-fact.score{grid-column:1/-1;display:grid;grid-template-columns:26mm minmax(0,1fr);gap:1mm 4mm;align-items:center;
 border-top:1.4pt solid var(--ink);border-bottom:.5pt solid var(--line);padding:2.4mm 0}
.bz-fact.score > i{grid-column:1;font-size:6.4pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.bz-fact.score > span{grid-column:2;display:flex;align-items:baseline;gap:2.6mm;flex-wrap:wrap}
.bz-score-b{display:inline-flex;align-items:baseline}
.bz-score-num{font-family:var(--serif);font-size:44pt;font-weight:700;line-height:.85;color:var(--fox-deep)}
.bz-score-den{font-family:var(--num);font-size:10pt;color:var(--muted)}
.bz-score-tier{font-family:var(--serif);font-size:8.4pt;color:var(--ink2);line-height:1.5}
.bz-fact.score > .bz-score-meter{grid-column:2;height:2.2mm;margin:0;background:var(--line2);position:relative}
.bz-fact.score > .bz-score-meter i{height:100%;display:block;background:var(--fox)}
.bz-fact.score > em{grid-column:2;font-size:6.8pt;color:var(--muted);margin-top:0}
/* 用神五法 / 对撞 */
.bz-fasi{grid-template-columns:repeat(auto-fit,minmax(42mm,1fr));gap:4.4mm 6mm}
.bz-fs{border-top:1.6pt solid var(--ink);padding:2.4mm 0 2.2mm;display:flex;flex-direction:column}
.bz-fs header{display:flex;align-items:baseline;gap:1.6mm;border-bottom:.5pt solid var(--line);padding-bottom:1mm}
.bz-fs-no{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--faint)}
.bz-fs header > b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
.bz-fs-force{margin-left:auto;font-style:normal;display:inline-flex;align-items:baseline;gap:.6mm}
.bz-fs-force b{font-family:var(--serif);font-size:18pt;font-weight:700;color:var(--fox-deep);line-height:1}
.bz-fs-force i{font-style:normal;font-size:5.8pt;color:var(--faint)}
.bz-fs-meter{height:2mm;background:var(--line2);margin:1.4mm 0 1.4mm;overflow:hidden}
.bz-fs-meter i{display:block;height:100%;background:var(--fox)}
.bz-fs-main{font-size:7.4pt;line-height:1.68;color:var(--ink2);padding:0 0 1.4mm;min-height:12mm}
.bz-fs-res{margin:auto 0 0;padding-top:1.2mm;border-top:.5pt dotted var(--line2);font-family:var(--serif);
 font-size:8.2pt;line-height:1.6;color:var(--jade-deep)}
.bz-fs-res i{display:inline-grid;place-items:center;width:5.4mm;height:5.4mm;margin-right:1.6mm;
 border:.5pt solid var(--jade-deep);font-style:normal;font-size:6.6pt;font-weight:700;color:var(--jade-deep)}
.bz-fs-res b{color:var(--jade-deep)}
.bz-clash{margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff;padding:0 0 2.4mm}
.bz-clash-head{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;padding:2mm 1mm 1.4mm;border-bottom:.5pt solid var(--line)}
.bz-clash-head b{font-family:var(--serif);font-size:9.4pt;font-weight:700;letter-spacing:.1em;color:var(--ink)}
.bz-clash-head i{font-style:normal;font-size:6.2pt;color:var(--muted)}
.bz-clash-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 7mm;padding:2.6mm 1mm 0}
.bz-clash-item{border-top:1.4pt solid var(--line2);padding-top:1.8mm;min-width:0}
.bz-clash-item.take{border-top-color:var(--fox-deep)}
.bz-clash-item header{display:flex;align-items:baseline;gap:2mm;margin-bottom:1.2mm}
.bz-clash-stamp{display:inline-grid;place-items:center;min-width:6.8mm;height:6.8mm;border:.5pt solid var(--line2);
 font-family:var(--serif);font-size:7.4pt;font-weight:700;color:var(--muted);flex:0 0 auto}
.bz-clash-item.take .bz-clash-stamp{border-color:var(--fox-deep);background:var(--fox-deep);color:#fff}
.bz-clash-item header b{font-family:var(--serif);font-size:9.4pt;font-weight:700;color:var(--ink);line-height:1.45}
.bz-clash-body{font-size:7.6pt;line-height:1.74;color:var(--ink2)}
.bz-clash-body b{color:var(--ink)}
/* 六维命谱 */
.bz-six{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 7mm;margin:2mm 0 5.6mm}
.bz-sx{display:grid;grid-template-columns:13mm minmax(0,1fr);gap:3mm;align-items:start;min-width:0;
 padding:2.4mm 0 2.2mm;border-top:1.4pt solid var(--ink);background:#fff}
.bz-sx:nth-child(2n){border-top-color:var(--fox-deep)}
.bz-sx-side{display:flex;flex-direction:column;align-items:center;gap:1mm;border-right:.5pt solid var(--line2);padding-right:2mm}
.bz-sx-no{font-family:var(--num);font-size:6pt;font-weight:700;color:var(--faint)}
.bz-sx-dim{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.15;
 writing-mode:vertical-rl;letter-spacing:.1em}
.bz-sx-main p{margin:0;font-family:var(--serif);font-size:9pt;line-height:1.72;color:var(--ink);font-weight:600}
.bz-sx-evi{display:block;margin-top:1.4mm;padding-top:1.1mm;border-top:.5pt dotted var(--line2);
 font-size:6.9pt;line-height:1.6;color:var(--muted)}
/* 十神组合分组 */
.bz-combos{display:flex;flex-direction:column;gap:5mm;margin:3mm 0 5.6mm}
.bz-cb-group{min-width:0}
.bz-cb-group > header{display:flex;align-items:baseline;gap:2.4mm;padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.bz-cb-group > header b{font-family:var(--serif);font-size:10pt;font-weight:700;letter-spacing:.1em;color:var(--jade-deep)}
.bz-cb-group.neg > header b{color:var(--muted)}
.bz-cb-group > header em{font-style:normal;font-family:var(--num);font-size:6.6pt;color:var(--faint)}
.bz-cb-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3.6mm 7mm;padding-top:2.4mm}
.bz-cb-grid .bz-cb{border-top:1.2pt solid var(--jade-deep);padding:1.8mm 0 1.6mm}
.bz-cb-grid .bz-cb.mid{border-top-color:var(--fox-deep)}
.bz-cb-grid .bz-cb.off{border-top-color:var(--line2);opacity:.82}
.bz-cb header b{font-size:11pt}
/* 8.1 人生阶段时间轴 */
.bz-dayun.bz-life{display:flex;flex-direction:column;gap:0;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);
 background:#fff;padding:0 0 2mm;margin:3mm 0 5.6mm}
.bz-dayun.bz-life .bz-dy.phase{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:3mm;align-items:stretch;
 padding:0;border:0;border-bottom:.5pt solid var(--line);background:#fff}
.bz-dayun.bz-life .bz-dy.phase:last-child{border-bottom:0}
.bz-dayun.bz-life .bz-dy.phase.current{background:#FDF8F4}
.bz-dy-rail{position:relative;display:flex;flex-direction:column;align-items:center;padding:2.4mm 0}
.bz-dy-rail::before{content:"";position:absolute;top:0;bottom:0;left:50%;width:.7pt;background:var(--line2)}
.bz-dy-rail .bz-dy-no{position:relative;z-index:1;display:inline-grid;place-items:center;width:9mm;height:9mm;
 border:1pt solid var(--ink);background:#fff;font-family:var(--num);font-size:7pt;font-weight:700;color:var(--ink)}
.bz-dy.current .bz-dy-rail .bz-dy-no{border-color:var(--fox-deep);background:var(--fox-deep);color:#fff}
.bz-dy-rail > i{position:relative;z-index:1;width:2mm;height:2mm;margin-top:1.6mm;background:var(--line2)}
.bz-dy-body{min-width:0;padding:2.4mm 2mm 2.4mm 0}
.bz-dy-body .bz-dy-top{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
 border-bottom:.5pt solid var(--line);padding-bottom:.8mm}
.bz-dy-body .bz-dy-stage{font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);margin:0}
.bz-dy-body .bz-dy-age{font-family:var(--num);font-size:7.4pt;color:var(--fox-deep);letter-spacing:.02em}
.bz-dy-body .bz-dy-main{display:flex;align-items:baseline;gap:4mm;flex-wrap:wrap;padding:1.2mm 0 .8mm}
.bz-dy-body .bz-dy-name{font-family:var(--serif);font-size:28pt;font-weight:700;color:var(--ink);line-height:1.1;margin:0}
.bz-dy-body .bz-dy-meta{display:flex;flex-wrap:wrap;gap:1mm 1.6mm;margin:0;padding:0;border:0}
.bz-dy-body .bz-dy-meta span{font-size:7.2pt;line-height:1.5;color:var(--ink2);border-left:2pt solid var(--line2);
 padding:.1mm 0 .1mm 1.8mm}
.bz-dy-judge{margin:.8mm 0 0;padding-top:1mm;border-top:.5pt dotted var(--line2);font-size:7.8pt;line-height:1.74;color:var(--ink2)}
.bz-dy-judge b{color:var(--ink)}
/* 8.2 流年窗口 */
.bz-years{grid-template-columns:repeat(2,minmax(0,1fr));gap:4.4mm 7mm}
.bz-year{border-top:1.8pt solid var(--line2);padding:2.6mm 0 2.4mm}
.bz-year.current{grid-column:1/-1;border-top:2.2pt solid var(--fox-deep);background:#FDF8F4;
 padding:3mm 3.2mm 2.8mm;display:grid;grid-template-columns:42mm minmax(0,1fr);gap:1mm 5mm;align-items:start}
.bz-year.current header{grid-column:1;flex-direction:column;align-items:flex-start;border-bottom:0;padding:0;gap:1mm}
.bz-year.current .bz-year-tags{grid-column:1;padding:0;border:0}
.bz-year.current .bz-year-rel{grid-column:2;padding:0 0 1mm;border:0}
.bz-year.current > p{grid-column:2;margin:0;padding-top:1.2mm;border-top:.5pt dotted var(--line2)}
.bz-year header b{font-size:24pt}
.bz-year header em{font-family:var(--serif);font-size:10pt;color:var(--muted)}
.bz-year-rel{font-family:var(--serif);font-size:9.4pt}
.bz-year p{font-size:8pt;line-height:1.78}
.bz-year-break{gap:4.4mm 6mm;margin-top:2.4mm}
.bz-yb{border-top:1.4pt solid var(--fox);padding:2mm 0 1.8mm}
.bz-yb b{font-family:var(--serif);font-size:11pt}
/* 8.3 前事时间轴 */
.bz-retro{display:flex;flex-direction:column;gap:0;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.bz-rt.bz-rt-row{display:grid;grid-template-columns:18mm 8mm minmax(0,1fr);gap:2mm;align-items:stretch;
 padding:0;border:0;border-bottom:.5pt solid var(--line);background:#fff}
.bz-rt.bz-rt-row:last-child{border-bottom:0}
.bz-rt-when{display:flex;flex-direction:column;justify-content:center;padding:2mm 0 2mm 1mm}
.bz-rt-when b{font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--ink);line-height:1.15}
.bz-rt-when span{font-size:6.4pt;color:var(--muted);margin-top:.4mm}
.bz-rt-axis{position:relative;display:flex;justify-content:center}
.bz-rt-axis::before{content:"";position:absolute;top:0;bottom:0;left:50%;width:.7pt;background:var(--line2)}
.bz-rt-axis i{position:relative;z-index:1;display:block;width:2.6mm;height:2.6mm;background:var(--ink);margin-top:4.2mm}
.bz-rt-row.xiong .bz-rt-axis i{background:var(--cinnabar)}
.bz-rt-row.ji .bz-rt-axis i{background:var(--jade-deep)}
.bz-rt-what{min-width:0;padding:2mm 1mm 2mm 0;border:0}
.bz-rt-head{display:flex;align-items:baseline;gap:2mm;margin-bottom:.8mm}
.bz-rt-head > b{font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--fox-deep);line-height:1}
.bz-rt-head > em{font-style:normal;font-size:6pt;font-weight:700;letter-spacing:.1em;color:var(--faint)}
.bz-rt-head .bz-rt-bar{flex:1;height:1.8mm;margin:0;background:var(--line2);overflow:hidden}
.bz-rt-head .bz-rt-bar i{display:block;height:100%;background:var(--cinnabar)}
.bz-rt-row.ji .bz-rt-bar i{background:var(--jade-deep)}
.bz-rt-head .bz-rt-dir{margin-left:0;font-style:normal;font-size:6.4pt;font-weight:700;
 padding:.1mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted)}
.bz-rt-head .bz-rt-dir.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
.bz-rt-head .bz-rt-dir.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
.bz-rt-row p{margin:0;padding-top:.8mm;border:0;font-size:7.8pt;line-height:1.7;color:var(--ink2)}
/* 8.4 后事刻度 */
.bz-fu-grid{gap:0 5mm;padding-top:1mm}
.bz-fu-col{padding-top:4mm}
.bz-fu-col::before{width:3mm;height:3mm;top:-1.6mm;border:1pt solid var(--ink);background:#fff}
.bz-fu-col.switch::before{background:var(--fox-deep);border-color:var(--fox-deep)}
.bz-fu-col.switch .bz-fu-year b{color:var(--fox-deep)}
.bz-fu-flag{display:inline-block;margin:1mm 0 0;font-style:normal;font-size:5.8pt;font-weight:700;letter-spacing:.1em;
 padding:.15mm 1.4mm;border:.5pt solid var(--fox-deep);color:var(--fox-deep)}
.bz-fu-period{font-size:8.2pt}
.bz-fu-note p{font-size:7.2pt}
/* 9.1 行动图版 */
.bz-lucky{display:block;margin:3mm 0 5.6mm}
.bz-lk-head{display:flex;align-items:center;gap:3mm;padding:2mm 0 2.4mm;border-top:1.5pt solid var(--ink);border-bottom:1pt solid var(--ink)}
.bz-lk-seal{display:inline-grid;place-items:center;width:11mm;height:11mm;border:1.2pt solid var(--fox-deep);
 font-family:var(--serif);font-size:18pt;font-weight:700;color:var(--fox-deep);line-height:1}
.bz-lk-head div{display:flex;flex-direction:column;gap:.4mm}
.bz-lk-head b{font-family:var(--serif);font-size:12pt;font-weight:700;letter-spacing:.14em;color:var(--ink)}
.bz-lk-head em{font-style:normal;font-size:6.6pt;color:var(--muted);letter-spacing:.06em}
.bz-lk-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4.4mm 6mm;padding-top:3mm}
.bz-lk{position:relative;overflow:hidden;border-top:1.4pt solid var(--line2);padding:2.2mm 0 2mm;min-width:0}
.bz-lk:nth-child(1),.bz-lk:nth-child(4),.bz-lk:nth-child(7){border-top-color:var(--fox-deep)}
.bz-lk-glyph{position:absolute;right:-1mm;top:-2mm;font-family:var(--serif);font-size:34pt;font-weight:700;
 line-height:1;color:var(--ink);opacity:.055;pointer-events:none}
.bz-lk header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.bz-lk-no{font-family:var(--num);font-size:6.2pt;font-weight:700;color:var(--faint)}
.bz-lk-k{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink);letter-spacing:.08em}
.bz-lk-main{margin:1.2mm 0 0;font-size:8.4pt;line-height:1.72;color:var(--ink);position:relative}
.bz-lk-why{margin:1mm 0 0;padding-top:.9mm;border-top:.5pt dotted var(--line2);font-size:7pt;line-height:1.65;color:var(--muted);position:relative}
/* 9.2 避凶双翼 */
.bz-avoid{display:block;margin:3mm 0 5.6mm;border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);padding:3mm 0 2.8mm;background:#fff}
.bz-av-rail{display:grid;grid-template-columns:minmax(0,1fr) 26mm minmax(0,1fr);gap:0 6mm;align-items:center}
.bz-av-col{display:flex;flex-direction:column;gap:3.4mm}
.bz-av-hub{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.2mm;text-align:center;
 min-height:40mm;border-left:.5pt solid var(--line);border-right:.5pt solid var(--line);padding:0 2mm}
.bz-av-hub .bz-av-seal{display:inline-grid;place-items:center;width:15mm;height:15mm;border:1.4pt solid var(--cinnabar);
 font-family:var(--serif);font-size:24pt;font-weight:700;color:var(--cinnabar);line-height:1}
.bz-av-hub b{font-family:var(--serif);font-size:10pt;font-weight:700;letter-spacing:.16em;color:var(--ink)}
.bz-av-hub em{font-style:normal;font-size:6.2pt;line-height:1.5;color:var(--muted)}
.bz-avoid .bz-av{display:flex;flex-direction:column;gap:.8mm;padding:1.8mm 0 1.6mm;border:0;border-top:1pt solid var(--line2)}
.bz-avoid .bz-av-no{font-family:var(--num);font-size:6.4pt;font-weight:700;color:var(--cinnabar)}
.bz-av-b p{margin:0;font-size:7.8pt;line-height:1.74;color:var(--ink2)}
.bz-av-b p > b:first-child{display:block;margin-bottom:.4mm;font-family:var(--serif);font-size:9.8pt;
 font-weight:700;color:var(--ink);line-height:1.5}
/* 响应式 */
@media screen and (max-width:760px){
 .bz-yj-hero{grid-template-columns:1fr;gap:1.6mm}
 .bz-yj-hero > div + div{border-left:0;padding-left:0;border-top:.5pt solid var(--line2);padding-top:1.4mm}
 .bz-yj-grid{grid-template-columns:1fr}
 .bz-dy9-grid{grid-template-columns:1fr}
 .bz-dayun.bz-life .bz-dy.phase{grid-template-columns:12mm minmax(0,1fr)}
 .bz-year.current{display:flex;flex-direction:column}
 .bz-rt.bz-rt-row{grid-template-columns:16mm 6mm minmax(0,1fr)}
 .bz-lk-grid{grid-template-columns:1fr}
 .bz-av-rail{grid-template-columns:1fr;gap:3mm}
 .bz-av-hub{min-height:0;border-left:0;border-right:0;border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line);padding:2mm 0}
 .bz-votes,.bz-clash-grid,.bz-six,.bz-cb-grid{grid-template-columns:1fr}
 .bz-why{border-bottom:0}
}
"""


BAZI_REDESIGN_CSS_V4 = r"""
/* ===== 06 八字：v4 对齐紫微金标（大字/衬线/边框密度） ===== */
/* 1.1 图例 */
.bz-legend{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:3mm 4mm!important;
 margin:3mm 0 5.6mm!important;padding:0!important;border:0!important;background:none!important}
.bz-lg{display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;gap:2.4mm!important;
 align-items:baseline;padding:2.8mm 3.4mm!important;border:.5pt solid var(--line2)!important;
 border-left:3pt solid var(--fox)!important;border-bottom:.5pt solid var(--line2)!important;
 background:#FCFBF8!important}
.bz-lg-k{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:900!important;
 letter-spacing:.08em;color:var(--fox-deep)!important;border:0!important;padding:0!important;line-height:1.4}
.bz-lg-v{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 line-height:1.74!important;color:var(--ink2)!important;margin:0}
/* 1.5 旺衰双法 */
.bz-ws{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:4mm 5mm!important;margin:3mm 0 4mm!important}
.bz-wm{border:.5pt solid var(--line2)!important;border-top:2pt solid var(--ink)!important;
 padding:3.6mm 4mm 3.4mm!important;background:#fff!important;display:flex;flex-direction:column}
.bz-wm header{padding-bottom:1.5mm!important;border-bottom:.5pt solid var(--line)!important;margin:0}
.bz-wm header b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:900!important;
 letter-spacing:.04em;color:var(--ink)!important;line-height:1.4}
.bz-wm-algo{padding:1.8mm 0!important;font-family:var(--serif)!important;font-size:8.9pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important;
 border-bottom:.5pt dotted var(--line2)!important}
.bz-wm-algo i{font-family:var(--sans)!important;font-size:6pt!important;letter-spacing:.12em;color:var(--faint)!important;margin-right:1.8mm}
.bz-wm-score{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;gap:1mm 3mm!important;
 align-items:center;padding-top:2mm!important}
.bz-wm-score > b{grid-column:1;grid-row:1;font-family:var(--serif)!important;font-size:48pt!important;
 font-weight:900!important;line-height:.85!important;color:var(--fox-deep)!important;letter-spacing:-.03em}
.bz-wm-score > span{grid-column:2;grid-row:1;font-family:var(--serif)!important;font-size:11.4pt!important;
 font-weight:800!important;line-height:1.45;color:var(--ink)!important}
.bz-wm-score > .bz-wm-bar{grid-column:1/-1!important;grid-row:2!important;height:2.8mm!important;
 margin:1.4mm 0 0!important;background:var(--line2)!important}
.bz-wm-score > .bz-wm-bar i{display:block;height:100%;background:var(--fox)}
.bz-ws-basis{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:3.6mm 4mm!important;
 margin:0 0 5.6mm!important;padding:0!important;border:0!important}
.bz-bs{border:.5pt solid var(--line2)!important;border-top:2pt solid var(--fox-deep)!important;
 padding:2.8mm 3.2mm 2.8mm!important;background:#FCFBF8!important;display:flex;flex-direction:column;min-width:0}
.bz-bs:nth-child(even){border-top-color:var(--jade-deep)!important}
.bz-bs header{display:flex!important;align-items:baseline;justify-content:space-between;gap:2mm;
 padding-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important;margin:0}
.bz-bs header b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:900!important;
 letter-spacing:.08em;color:var(--ink)!important}
.bz-bs header em{font-family:var(--serif)!important;font-size:11pt!important;font-weight:900!important;
 color:var(--fox-deep)!important;font-style:normal}
.bz-bs:nth-child(even) header em{color:var(--jade-deep)}
.bz-bs-meter{height:27mm!important;margin:1.8mm 0 1.6mm!important;border-bottom:.5pt solid var(--line2)!important;
 padding:0 1.4mm!important;background:none!important;display:flex;align-items:flex-end}
.bz-bs-meter i{display:block;width:100%;background:var(--fox-deep)!important;min-height:1mm}
.bz-bs:nth-child(even) .bz-bs-meter i{background:var(--jade-deep)!important}
.bz-bs p{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important;margin:0}
/* 1.6 格局三说 */
.bz-geju{gap:4mm 5mm!important}
.bz-gj{border:.5pt solid var(--line2)!important;border-top:2pt solid var(--ink)!important;
 padding:3.2mm 3.4mm 3mm!important;background:#fff!important}
.bz-gj.take{border-top-color:var(--fox-deep)!important;background:#FDF8F4!important}
.bz-gj header{gap:2mm!important;padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
.bz-gj-no{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:900!important;color:var(--fox)!important}
.bz-gj header b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:900!important;line-height:1.4}
.bz-gj-core{grid-template-columns:16mm minmax(0,1fr)!important;gap:3mm!important;align-items:start!important;margin-top:2mm!important}
.bz-gj-seal{width:16mm!important;min-height:16mm!important;height:auto!important;padding:1.2mm!important;
 border:1pt solid var(--ink)!important;background:#fff!important;font-family:var(--serif)!important;
 font-size:11.8pt!important;font-weight:900!important;line-height:1.18!important;color:var(--ink)!important;
 display:grid;place-items:center;text-align:center}
.bz-gj.take .bz-gj-seal{background:var(--fox-deep)!important;border-color:var(--fox-deep)!important;color:#fff!important}
.bz-gj-lead{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 line-height:1.78!important;color:var(--ink)!important;margin:0!important}
.bz-gj-lead b{color:inherit!important}
.bz-gj-why{font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--muted)!important;margin-top:1.6mm!important;padding-top:1.2mm!important;
 border-top:.5pt dotted var(--line2)!important}
/* 1.7 喜忌 + 评分 */
.bz-xiji{border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;padding:3.2mm 3.6mm 3mm!important}
.bz-xj header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:900!important}
.bz-xj header i{font-family:var(--sans)!important;font-size:6.4pt!important;letter-spacing:.1em;color:var(--muted)!important}
.bz-xj p{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
.bz-xiji-mid{width:13mm!important;height:13mm!important;border:1.2pt solid var(--ink)!important;border-radius:0!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:900!important;color:var(--ink)!important}
.bz-facts{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:3mm 4mm!important;
 border:0!important;padding:0!important;margin-top:1mm}
.bz-fact{display:flex!important;flex-direction:column!important;gap:.8mm!important;min-width:0;
 border:.5pt solid var(--line2)!important;border-top:2pt solid var(--line2)!important;
 padding:2.8mm 3.2mm 2.6mm!important;background:#FCFBF8!important}
.bz-facts > .bz-fact:nth-child(2){border-top-color:var(--fox-deep)!important}
.bz-facts > .bz-fact:nth-child(3){border-top-color:var(--jade-deep)!important}
.bz-facts > .bz-fact:nth-child(4){border-top-color:#9A762B!important}
.bz-fact > i{font-family:var(--serif)!important;font-size:9pt!important;font-weight:900!important;
 letter-spacing:.06em;color:var(--fox-deep)!important}
.bz-fact-b p.bz-fact-v{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
 line-height:1.62!important;color:var(--ink)!important;margin:0!important}
.bz-fact-b em{font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;
 line-height:1.65!important;color:var(--muted)!important;margin-top:.8mm!important}
.bz-fact.score{display:block!important;grid-column:1/-1!important;border:.5pt solid var(--line2)!important;
 border-top:2pt solid var(--ink)!important;padding:3.4mm 4mm 3.2mm!important;background:#fff!important;margin:0!important}
.bz-score-hero{display:flex!important;align-items:baseline!important;gap:3.4mm!important;flex-wrap:wrap}
.bz-score-hero > i{font-family:var(--serif)!important;font-size:9pt!important;font-weight:900!important;
 letter-spacing:.08em;color:var(--fox-deep)!important}
.bz-score-hero .bz-score-num{font-family:var(--serif)!important;font-size:48pt!important;font-weight:900!important;
 line-height:.82!important;color:var(--fox-deep)!important;letter-spacing:-.03em}
.bz-score-hero .bz-score-den{font-family:var(--num)!important;font-size:10pt!important;color:var(--muted)!important}
.bz-score-hero .bz-score-tier{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 line-height:1.6!important;color:var(--ink)!important}
.bz-score-stack{display:flex!important;height:5mm!important;gap:.8mm!important;margin:2.6mm 0 1.8mm!important;background:none!important}
.bz-score-stack span{display:block!important;height:100%!important;min-width:1mm}
.bz-score-stack .s1{background:var(--fox-deep)} .bz-score-stack .s2{background:var(--jade-deep)} .bz-score-stack .s3{background:#9A762B}
.bz-score-keys{display:flex!important;flex-wrap:wrap!important;gap:1.6mm 6mm!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;color:var(--ink2)!important}
.bz-score-keys span{display:inline-flex!important;align-items:baseline;gap:1.4mm}
.bz-score-keys i{display:inline-block!important;width:2.4mm!important;height:2.4mm!important;margin-right:1.2mm!important}
.bz-score-keys i.k1{background:var(--fox-deep)} .bz-score-keys i.k2{background:var(--jade-deep)} .bz-score-keys i.k3{background:#9A762B}
.bz-score-keys b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:900!important;color:var(--ink)!important}
.bz-score-note{margin:1.4mm 0 0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.65;color:var(--muted)!important}
/* 层次精讲三卡 */
.bz-sb-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3.4mm 4mm;margin:2.4mm 0 5.6mm}
.bz-sb{display:flex;flex-direction:column;border:.5pt solid var(--line2);border-top:2pt solid var(--ink);
 padding:3mm 3.4mm;background:#fff;min-width:0}
.bz-sb:nth-child(1){border-top-color:var(--fox-deep)}
.bz-sb:nth-child(2){border-top-color:var(--jade-deep)}
.bz-sb:nth-child(3){border-top-color:#9A762B}
.bz-sb header{display:flex;align-items:baseline;justify-content:space-between;gap:2mm;
 padding-bottom:1.2mm;border-bottom:.5pt solid var(--line)}
.bz-sb-name{font-family:var(--serif);font-size:12.4pt;font-weight:900;letter-spacing:.08em;color:var(--ink)}
.bz-sb-num{font-family:var(--serif);font-size:22pt;font-weight:900;color:var(--fox-deep);line-height:1}
.bz-sb-num em{font-family:var(--sans);font-size:7pt;font-weight:700;font-style:normal;color:var(--muted);margin-left:.4mm}
.bz-sb-track{height:2.4mm;margin:1.6mm 0 1.4mm;background:var(--line2);overflow:hidden}
.bz-sb-track i{display:block;height:100%;background:var(--fox-deep)}
.bz-sb:nth-child(2) .bz-sb-track i{background:var(--jade-deep)}
.bz-sb:nth-child(3) .bz-sb-track i{background:#9A762B}
.bz-sb p{font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.75;color:var(--ink2);margin:0}
.bz-sb p b{color:var(--ink)}
/* 元局细节 */
.bz-yj{border:.5pt solid var(--line2)!important;border-top:2pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important}
.bz-yj-hero{background:#FCFBF8!important;gap:0 6mm!important;padding:3.4mm 4mm!important}
.bz-yj-hero > div{padding-right:4mm!important}
.bz-yj-hero > div + div{padding-left:4mm!important}
.bz-yj-gj{border-left:.5pt solid var(--line2)!important;padding-left:4mm!important}
.bz-yj-gj b{font-family:var(--serif)!important;font-size:17pt!important;font-weight:900!important;color:var(--fox-deep)!important;line-height:1.35}
.bz-yj-gj span{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.62!important;color:var(--ink2)!important;margin-top:.8mm!important}
.bz-yj-sec h4{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:900!important;letter-spacing:.08em!important}
.bz-yj-tile{border-top:.5pt solid var(--line2)!important;padding:1.6mm 0 1.2mm!important}
.bz-yj-tile i{font-family:var(--sans)!important;font-size:6.2pt!important;letter-spacing:.1em;color:var(--faint)!important}
.bz-yj-tile b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;line-height:1.62!important;color:var(--ink2)!important}
.bz-yj-qh > div{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--ink)!important}
.bz-yj-qy span{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;
 color:var(--ink2)!important;border-left:2pt solid var(--fox)!important;padding:.3mm 0 .3mm 2mm!important}
.bz-yj-qy > div{gap:1.4mm 2mm!important}
/* 1.8 大运八步 */
.bz-dayun:not(.bz-life){grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:3.4mm 4mm!important}
.bz-dayun:not(.bz-life) .bz-dy{border:.5pt solid var(--line2)!important;border-top:2pt solid var(--ink)!important;
 padding:3mm 3.2mm 2.8mm!important;background:#fff!important;position:relative;min-width:0}
.bz-dayun:not(.bz-life) .bz-dy.current{background:#FDF8F4!important;border-top-color:var(--fox-deep)!important}
.bz-dayun:not(.bz-life) .bz-dy-top{gap:2mm!important}
.bz-dayun:not(.bz-life) .bz-dy-no{font-family:var(--serif)!important;font-size:12.4pt!important;
 font-weight:900!important;color:var(--fox)!important;line-height:1}
.bz-dayun:not(.bz-life) .bz-dy-age{font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:800!important;color:var(--fox-deep)!important;letter-spacing:.02em}
.bz-dayun:not(.bz-life) .bz-dy-name{font-family:var(--serif)!important;font-size:28pt!important;
 font-weight:900!important;line-height:1.1!important;color:var(--ink)!important;margin:1.4mm 0 .4mm!important}
.bz-dayun:not(.bz-life) .bz-dy-year{font-family:var(--num)!important;font-size:8pt!important;color:var(--muted)!important}
.bz-dayun:not(.bz-life) .bz-dy-meta{gap:1.2mm 1.6mm!important;padding-top:1.4mm!important;margin-top:1.4mm!important;
 border-top:.5pt dotted var(--line2)!important}
.bz-dayun:not(.bz-life) .bz-dy-meta span{font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.5!important;color:var(--ink2)!important;border:0!important;
 border-left:2pt solid var(--line2)!important;padding:.1mm 0 .1mm 1.6mm!important}
/* 5.1 用神法 */
.bz-fasi{grid-template-columns:repeat(auto-fit,minmax(42mm,1fr))!important;gap:3.6mm 4mm!important}
.bz-fs{border:.5pt solid var(--line2)!important;border-top:2pt solid var(--ink)!important;
 padding:3mm 3.2mm 2.8mm!important;background:#fff!important;display:flex;flex-direction:column}
.bz-fs:nth-child(2n){border-top-color:var(--fox-deep)!important}
.bz-fs header{padding-bottom:1.4mm!important;margin-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
.bz-fs header > b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:900!important;color:var(--ink)!important}
.bz-fs-no{font-family:var(--serif)!important;font-size:11pt!important;font-weight:900!important;color:var(--fox)!important}
.bz-fs-force b{font-family:var(--serif)!important;font-size:24pt!important;font-weight:900!important;color:var(--fox-deep)!important;line-height:1}
.bz-fs-meter{height:2.4mm!important;margin:0 0 1.6mm!important;background:var(--line2)!important}
.bz-fs-meter i{background:var(--fox-deep)!important}
.bz-fs-main{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important;min-height:13mm;padding-bottom:1.4mm!important}
.bz-fs-res{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 line-height:1.62!important;color:var(--jade-deep)!important;margin-top:auto!important;
 border-top:.5pt dotted var(--line2)!important;padding-top:1.4mm!important}
.bz-fs-res i{display:inline-grid!important;place-items:center;width:5.8mm;height:5.8mm;margin-right:1.6mm;
 background:var(--jade-deep)!important;border:0!important;color:#fff!important;font-style:normal;font-size:7pt;font-weight:700}
.bz-fs-res b{color:var(--jade-deep)!important}
/* 8.2 流年 */
.bz-years{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:3.6mm 4mm!important}
.bz-year{border:.5pt solid var(--line2)!important;border-top:2pt solid var(--ink)!important;
 padding:3mm 3.4mm!important;background:#fff!important}
.bz-year.current{grid-column:1/-1!important;border-top-color:var(--fox-deep)!important;background:#FDF8F4!important;
 padding:3.4mm 4mm!important}
.bz-year header{padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
.bz-year header b{font-family:var(--serif)!important;font-size:26pt!important;font-weight:900!important;line-height:1!important;color:var(--ink)!important}
.bz-year.current header b{color:var(--fox-deep)!important}
.bz-year header em{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;color:var(--ink2)!important}
.bz-year-tags{gap:1.4mm!important;padding:1.6mm 0 1.2mm!important}
.bz-year-tags span{font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 border:.5pt solid var(--line2)!important;padding:.3mm 1.8mm!important;color:var(--muted)!important}
.bz-year-tags span.xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF3F1}
.bz-year-tags span.ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:#F5FBF8}
.bz-year-rel{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:800!important;
 line-height:1.68!important;color:var(--ink)!important;margin:1.6mm 0!important;padding:1.2mm 0 1.2mm 2.4mm!important;
 border:0!important;border-left:2.4pt solid var(--fox)!important}
.bz-year p{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important;margin:1mm 0 0!important}
.bz-year p b{color:var(--ink)}
/* 8.3 前事 */
.bz-retro{border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important}
.bz-rt.bz-rt-row:nth-child(even){background:#FCFBF8}
.bz-rt-when b{font-family:var(--serif)!important;font-size:17pt!important;font-weight:900!important;color:var(--ink)!important}
.bz-rt-when span{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;color:var(--muted)!important}
.bz-rt-head > b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:900!important;color:var(--fox-deep)!important}
.bz-rt-head > em{font-family:var(--sans)!important;font-size:6.2pt!important;letter-spacing:.1em;color:var(--faint)!important}
.bz-rt-row p{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important}
/* 8.4 后事 */
.bz-future{border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;padding:3.4mm 4mm 3mm!important}
.bz-fu-col{padding:4mm 0 1mm!important}
.bz-fu-col.switch{background:#FDF8F4;padding:4mm 2mm 2mm!important;margin:0 -2mm}
.bz-fu-year b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:900!important;line-height:1!important}
.bz-fu-year span{font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;color:var(--ink2)!important}
.bz-fu-period{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:800!important;
 color:var(--fox-deep)!important;line-height:1.55!important}
.bz-fu-note p{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important}
/* 9.1 趋吉：对齐紫微 luopan（3×3 蛇形） */
.bz-lucky{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 grid-template-rows:repeat(3,auto)!important;gap:1px!important;padding:1px!important;
 margin:3mm 0 5.6mm!important;background:var(--line)!important;border:.5pt solid var(--line2)!important;
 border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;overflow:hidden}
.bz-lucky .bz-lk{position:relative!important;display:flex!important;flex-direction:column!important;
 min-width:0;padding:3.4mm 3.8mm 3.2mm!important;background:#fff!important;border:0!important;min-height:37mm}
.bz-lucky .bz-lk-head{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.5mm!important;margin-bottom:1.8mm!important;border-bottom:.5pt solid var(--line)!important}
.bz-lucky .bz-lk-no{font-family:var(--serif)!important;font-size:13pt!important;font-weight:900!important;
 line-height:1!important;color:var(--fox)!important;letter-spacing:-.02em}
.bz-lucky .bz-lk-k{font-family:var(--serif)!important;font-size:11.8pt!important;font-weight:900!important;
 letter-spacing:.14em;color:var(--ink)!important;line-height:1.3}
.bz-lucky .bz-lk-main{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 line-height:1.72!important;color:var(--ink)!important;margin:0!important;text-align:justify;text-justify:inter-ideograph}
.bz-lucky .bz-lk-why{display:flex;align-items:flex-start;gap:1.6mm;margin:auto 0 0!important;
 padding-top:2mm!important;border:0!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}
.bz-lucky .bz-lk-why::before{content:"";flex:0 0 auto;width:1.3mm;height:1.3mm;margin-top:1.4mm;background:var(--fox-deep)}
.bz-lk-hub{grid-area:2/2;position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;
 gap:1.6mm;padding:4mm 3mm;background:#FAF8F2;text-align:center}
.bz-lk-hub::before{content:"";position:absolute;inset:1.4mm;border:.5pt solid var(--line2);pointer-events:none}
.bz-lk-hub .bz-lk-seal{display:inline-flex;align-items:center;justify-content:center;width:8.6mm;height:8.6mm;
 background:var(--cinnabar);color:#fff;font-family:var(--serif);font-size:11pt;font-weight:700;line-height:1;transform:rotate(-3deg)}
.bz-lk-hub b{font-family:var(--serif);font-size:13.4pt;font-weight:900;letter-spacing:.14em;color:var(--ink);line-height:1.42}
.bz-lk-hub em{font-style:normal;font-family:var(--sans);font-size:6.6pt;font-weight:800;letter-spacing:.24em;color:var(--fox-deep)}
.bz-lk-relay{grid-area:2/1;display:flex;flex-direction:column;justify-content:center;gap:1.6mm;
 padding:3.6mm 3.8mm;background:#FCFBF8}
.bz-lk-relay span{font-family:var(--sans);font-size:6.2pt;font-weight:800;letter-spacing:.18em;color:var(--faint)}
.bz-lk-relay p{margin:0;font-family:var(--serif);font-size:8.6pt;font-weight:800;line-height:1.72;color:var(--ink2)}
/* 9.2 避凶：对齐紫微 zw-board--bi */
.bz-avoid{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;border:0!important;background:none!important}
.bz-av-rail{display:grid!important;grid-template-columns:minmax(0,1fr) 42mm minmax(0,1fr)!important;gap:3mm!important;align-items:stretch}
.bz-av-col{display:flex!important;flex-direction:column!important;gap:3mm!important;min-width:0}
.bz-avoid .bz-av{position:relative!important;flex:1 1 auto;display:flex!important;flex-direction:column!important;
 min-width:0;padding:3.4mm 3.8mm 3.2mm!important;background:#fff!important;border:.5pt solid var(--line2)!important;
 border-top:2px solid var(--cinnabar)!important;overflow:hidden;gap:0!important}
.bz-avoid .bz-av::after{content:"忌";position:absolute;right:2.6mm;bottom:.6mm;z-index:0;
 font-family:var(--serif);font-size:28pt;font-weight:900;line-height:1;color:rgba(192,57,43,.055);pointer-events:none}
.bz-av-head{position:relative;z-index:1;display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.5mm!important;margin-bottom:1.8mm!important;border-bottom:.5pt solid var(--line)!important}
.bz-avoid .bz-av-no{font-family:var(--serif)!important;font-size:13pt!important;font-weight:900!important;
 line-height:1!important;color:var(--cinnabar)!important;letter-spacing:-.02em;flex:0 0 auto}
.bz-av-title{margin:0!important;font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:900!important;
 line-height:1.42!important;letter-spacing:.04em;color:var(--ink)!important}
.bz-av-b{position:relative;z-index:1;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:700!important;line-height:1.72!important;color:var(--ink2)!important}
.bz-av-b p{margin:0!important;font:inherit!important;line-height:1.72!important;color:inherit!important;display:block!important}
.bz-av-b b{font:inherit!important;color:var(--ink)!important;display:inline!important;margin:0!important}
.bz-av-hub{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:1.6mm!important;padding:4mm 3mm!important;background:#FCF6F4!important;
 border:.5pt solid var(--line2)!important;min-height:0!important;text-align:center}
.bz-av-hub::before{content:"";position:absolute;inset:1.4mm;border:.5pt solid var(--line2);pointer-events:none}
.bz-av-hub .bz-av-seal{display:inline-flex!important;align-items:center;justify-content:center;
 width:8.6mm!important;height:8.6mm!important;border:0!important;background:var(--cinnabar)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-3deg)}
.bz-av-hub b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:900!important;letter-spacing:.14em;color:var(--ink)!important;line-height:1.42}
.bz-av-hub em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:800!important;letter-spacing:.06em!important;line-height:1.7!important;color:var(--cinnabar)!important}
@media screen and (max-width:760px){
 .bz-lucky{grid-template-columns:1fr!important;grid-template-rows:none!important}
 .bz-lucky .bz-lk{grid-area:auto!important;min-height:0}
 .bz-lk-hub,.bz-lk-relay{grid-area:auto!important}
 .bz-av-rail{grid-template-columns:1fr!important}
 .bz-sb-grid,.bz-facts{grid-template-columns:1fr!important}
 .bz-gj-core{grid-template-columns:14mm minmax(0,1fr)!important}
}
"""


BAZI_REDESIGN_CSS_V5 = r"""
/* ===== 06 八字：v5 字号收敛 + 紫微同构版式 ===== */
/* 1.5 旺衰：单框双栏，24pt 评分 */
.bz-ws{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;
 background:var(--line)!important;border:.5pt solid var(--line2)!important;
 border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
 padding:1px!important;margin:3mm 0 4mm!important}
.bz-wm{border:0!important;background:#fff!important;padding:3.4mm 4mm!important}
.bz-wm header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important;margin:0!important}
.bz-wm header b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;color:var(--ink)!important}
.bz-wm-algo{padding:1.4mm 0!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;line-height:1.66!important;color:var(--ink2)!important;border-bottom:.5pt dotted var(--line2)!important}
.bz-wm-algo i{font-family:var(--sans)!important;font-size:5.8pt!important;letter-spacing:.12em;color:var(--faint)!important;margin-right:1.6mm}
.bz-wm-score{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;gap:.8mm 2.4mm!important;
 align-items:center!important;padding-top:1.8mm!important}
.bz-wm-score > b{grid-column:1;grid-row:1;font-family:var(--serif)!important;font-size:26pt!important;
 font-weight:700!important;line-height:.95!important;color:var(--fox-deep)!important;letter-spacing:-.02em}
.bz-wm-score > span{grid-column:2;grid-row:1;font-family:var(--serif)!important;font-size:10.2pt!important;
 font-weight:600!important;line-height:1.45!important;color:var(--ink)!important}
.bz-wm-score > .bz-wm-bar{grid-column:1/-1!important;grid-row:2!important;height:2mm!important;
 margin:1.2mm 0 0!important;background:var(--line2)!important}
.bz-wm-score > .bz-wm-bar i{display:block;height:100%;background:var(--fox-deep)!important}
.bz-ws-basis{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;
 background:var(--line)!important;border:.5pt solid var(--line2)!important;padding:1px!important;
 margin:0 0 5.6mm!important}
.bz-bs{border:0!important;background:#fff!important;padding:2.8mm 3.2mm!important;display:flex;flex-direction:column;min-width:0}
.bz-bs header{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:2mm!important;padding-bottom:1mm!important;border-bottom:.5pt dotted var(--line2)!important;margin:0!important}
.bz-bs header b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.04em}
.bz-bs header em{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;font-style:normal}
.bz-bs:nth-child(even) header em{color:var(--jade-deep)!important}
.bz-bs-meter{height:18mm!important;margin:1.6mm 0 1.2mm!important;padding:0 1.2mm!important;
 border-bottom:.5pt solid var(--line2)!important;background:none!important;display:flex;align-items:flex-end}
.bz-bs-meter i{display:block;width:100%;background:var(--fox-deep)!important;min-height:.8mm}
.bz-bs:nth-child(even) .bz-bs-meter i{background:var(--jade-deep)!important}
.bz-bs p{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important;margin:0!important}
/* 1.7 综合评分：收敛到 24pt */
.bz-fact.score{border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 background:#fff!important;padding:3mm 3.6mm 2.8mm!important;margin:0 0 1mm!important}
.bz-score-hero{display:flex!important;align-items:baseline!important;gap:2.4mm!important;flex-wrap:wrap}
.bz-score-hero > i{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 letter-spacing:.06em;color:var(--ink)!important}
.bz-score-hero .bz-score-num{font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;
 line-height:1!important;color:var(--fox-deep)!important;letter-spacing:-.02em}
.bz-score-hero .bz-score-den{font-family:var(--num)!important;font-size:8pt!important;color:var(--muted)!important}
.bz-score-hero .bz-score-tier{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.65!important;color:var(--ink2)!important}
.bz-score-stack{display:flex!important;height:3mm!important;gap:1px!important;margin:2mm 0 1.4mm!important}
.bz-score-keys{display:flex!important;flex-wrap:wrap!important;gap:1.4mm 5mm!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;color:var(--ink2)!important}
.bz-score-keys b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 color:var(--ink)!important;margin-left:1mm}
.bz-score-note{font-family:var(--serif)!important;font-size:7.4pt!important;margin:1.2mm 0 0!important;
 padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;color:var(--muted)!important}
/* 元局：共享边框 2×2 四区，收敛字号 */
.bz-yj{border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;background:#fff!important;padding:0!important;margin:3mm 0 5.6mm!important}
.bz-yj-hero{grid-template-columns:minmax(0,1.15fr) minmax(0,1.35fr) auto!important;gap:0 6mm!important;
 align-items:center!important;padding:3.2mm 4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
.bz-yj-hero > div{padding-right:0!important;justify-content:center!important}
.bz-yj-hero > div + div{padding-left:4mm!important;border-left:.5pt solid var(--line2)!important}
.bz-yj-hero i{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;
 letter-spacing:.12em;color:var(--faint)!important;margin-bottom:.6mm!important}
.bz-yj-master{font-family:var(--serif)!important;font-size:26pt!important;font-weight:700!important;
 line-height:1!important;color:var(--ink)!important}
.bz-yj-id{gap:1.8mm!important}
.bz-yj-id em{font-family:var(--serif)!important;font-size:10pt!important;color:var(--muted)!important}
.bz-yj-gj b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.35!important}
.bz-yj-gj span{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.55!important;color:var(--muted)!important;margin-top:.5mm!important}
.bz-yj-score b{font-family:var(--serif)!important;font-size:18pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important}
.bz-yj-score b em{font-family:var(--num)!important;font-size:7pt!important;font-style:normal!important;color:var(--muted)!important}
.bz-yj-score span{font-family:var(--serif)!important;font-size:7.6pt!important;line-height:1.55!important;color:var(--ink2)!important}
.bz-yj-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;
 background:var(--line)!important;padding:0!important}
.bz-yj-sec{background:#fff!important;padding:3mm 3.6mm 3.2mm!important;min-width:0}
.bz-yj-sec h4{display:flex!important;align-items:center!important;gap:1.8mm!important;margin:0 0 2mm!important;
 padding:0 0 1.2mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--ink)!important}
.bz-yj-sec h4 i{width:2mm!important;height:2mm!important;background:var(--fox)!important;display:inline-block}
.bz-yj-tiles{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0 4mm!important}
.bz-yj-tile{padding:1.4mm 0 1.2mm!important;border-top:.5pt dotted var(--line2)!important}
.bz-yj-tile i{font-family:var(--sans)!important;font-size:5.8pt!important;letter-spacing:.1em;color:var(--faint)!important}
.bz-yj-tile b{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.65!important;color:var(--ink)!important}
.bz-yj-ws{display:flex!important;flex-direction:column!important;gap:1.6mm!important}
.bz-yj-wsrow{display:flex!important;flex-direction:column!important;gap:.6mm!important;
 padding-bottom:1.4mm!important;border-bottom:.5pt dotted var(--line2)!important}
.bz-yj-wsrow:last-child{border-bottom:0!important}
.bz-yj-ws-h{display:flex!important;align-items:baseline!important;gap:2mm!important}
.bz-yj-ws-h i{font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;
 color:var(--ink2)!important;min-width:18mm!important}
.bz-yj-ws-h b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important}
.bz-yj-ws-h b em{font-family:var(--sans)!important;font-size:5.8pt!important;font-style:normal!important;color:var(--muted)!important;margin-left:.4mm}
.bz-yj-ws-h strong{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;color:var(--ink2)!important}
.bz-yj-ws-track{height:1.6mm!important;background:var(--line2)!important;overflow:hidden}
.bz-yj-ws-track i{display:block;height:100%;background:var(--fox-deep)!important}
.bz-yj-wsrow p{margin:0!important;font-family:var(--serif)!important;font-size:6.8pt!important;
 line-height:1.55!important;color:var(--muted)!important}
.bz-yj-xj{display:flex!important;flex-direction:column!important;gap:1.6mm!important}
.bz-yj-xjrow{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 padding-bottom:1.4mm!important;border-bottom:.5pt dotted var(--line2)!important}
.bz-yj-xjrow:last-child{border-bottom:0!important}
.bz-yj-xjrow > em{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.06em;color:var(--muted)!important;font-style:normal!important}
.bz-yj-xj-chips{display:flex!important;flex-wrap:wrap!important;gap:1.2mm 2mm!important}
.bz-yj-chip{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;border:0!important;background:none!important;padding:0!important}
.bz-yj-chip > i{display:inline-grid!important;place-items:center;width:6.2mm!important;height:6.2mm!important;
 border:.5pt solid var(--muted)!important;font-style:normal;font-family:var(--serif)!important;
 font-size:6.8pt!important;font-weight:700!important;color:var(--muted)!important}
.bz-yj-chip.fav > i{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
.bz-yj-chip.bad > i{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
.bz-yj-chip .bz-xj-el{min-width:8mm!important;height:8mm!important;font-family:var(--serif)!important;
 font-size:12pt!important;font-weight:700!important;border:.5pt solid var(--line2)!important;background:#fff!important}
.bz-yj-qi{display:grid!important;grid-template-columns:1fr!important;gap:0!important}
.bz-yj-qh,.bz-yj-qy{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.8mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
.bz-yj-qy{border-bottom:0!important}
.bz-yj-qh > i,.bz-yj-qy > i{font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;
 letter-spacing:.06em;color:var(--muted)!important;font-style:normal!important}
.bz-yj-qh > div{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:600!important;
 line-height:1.6!important;color:var(--ink)!important}
.bz-yj-qy > div{display:flex!important;flex-wrap:wrap!important;gap:1mm 1.4mm!important}
.bz-yj-qy span{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.5!important;color:var(--ink2)!important;border-left:2pt solid var(--fox)!important;
 padding:.2mm 0 .2mm 1.8mm!important}
/* 六维：紫微同构 3×2 共享边框 */
.bz-six{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:0!important;
 border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;background:#fff!important;margin:2mm 0 5.6mm!important}
.bz-sx{display:flex!important;flex-direction:column!important;gap:1.2mm!important;align-items:stretch!important;
 min-width:0;padding:3.2mm 3.4mm!important;border:0!important;border-right:.5pt solid var(--line)!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
.bz-sx:nth-child(3n){border-right:0!important}
.bz-sx:nth-last-child(-n+3){border-bottom:0!important}
.bz-sx-side{display:flex!important;flex-direction:row!important;align-items:baseline!important;gap:1.8mm!important;
 border-right:0!important;padding:0 0 1mm!important;border-bottom:.5pt solid var(--line)!important}
.bz-sx-no{font-family:var(--num)!important;font-size:6.2pt!important;font-weight:600!important;
 color:var(--faint)!important;letter-spacing:.06em}
.bz-sx-dim{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important;writing-mode:horizontal-tb!important;letter-spacing:.02em}
.bz-sx-main p{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink)!important;margin:0!important}
.bz-sx-evi{display:block!important;margin-top:1.2mm!important;padding-top:1.2mm!important;
 border-top:.5pt dotted var(--line2)!important;font-family:var(--sans)!important;font-size:7.3pt!important;
 line-height:1.7!important;color:var(--muted)!important}
/* 用神各法：单框五栏，收敛字号 */
.bz-fasi{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(30mm,1fr))!important;gap:1px!important;
 background:var(--line)!important;border:.5pt solid var(--line2)!important;
 border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
 padding:1px!important;margin:3mm 0 5.6mm!important}
.bz-fs{border:0!important;background:#fff!important;padding:3mm 3.2mm 2.8mm!important;display:flex;flex-direction:column;min-width:0}
.bz-fs header{display:flex!important;align-items:baseline!important;gap:1.6mm!important;
 padding-bottom:1.2mm!important;margin-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
.bz-fs-no{font-family:var(--num)!important;font-size:6.4pt!important;font-weight:600!important;color:var(--faint)!important}
.bz-fs header > b{font-family:var(--serif)!important;font-size:11.8pt!important;font-weight:700!important;color:var(--ink)!important}
.bz-fs-force{margin-left:auto!important;font-style:normal!important;display:inline-flex!important;align-items:baseline!important;gap:.4mm}
.bz-fs-force b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important}
.bz-fs-force i{font-family:var(--sans)!important;font-size:5.6pt!important;font-style:normal!important;color:var(--faint)!important}
.bz-fs-meter{height:1.8mm!important;margin:0 0 1.4mm!important;background:var(--line2)!important;overflow:hidden}
.bz-fs-meter i{display:block;height:100%;background:var(--fox-deep)!important}
.bz-fs-main{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.74!important;color:var(--ink2)!important;min-height:13mm!important;padding:0 0 1.2mm!important}
.bz-fs-main b{color:var(--ink)}
.bz-fs-res{margin:auto 0 0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;
 line-height:1.6!important;color:var(--jade-deep)!important}
.bz-fs-res i{display:inline-grid!important;place-items:center;width:5.4mm!important;height:5.4mm!important;
 margin-right:1.4mm;background:var(--jade-deep)!important;border:0!important;color:#fff!important;
 font-style:normal!important;font-size:6.6pt!important;font-weight:700!important}
.bz-fs-res b{color:var(--jade-deep)!important}
/* 8.2 流年：竖排编年列表 */
.bz-years{display:flex!important;flex-direction:column!important;gap:0!important;
 margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;
 border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
 background:#fff!important;padding:0!important}
.bz-year-row{display:grid!important;grid-template-columns:38mm minmax(0,1fr)!important;gap:0 5mm!important;
 align-items:start;padding:3mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff}
.bz-year-row:last-child{border-bottom:0!important}
.bz-year-row.current{background:#FDF8F4!important;box-shadow:inset 2.4pt 0 0 var(--fox-deep)}
.bz-yr-side{display:flex!important;flex-direction:column!important;gap:.3mm!important;min-width:0}
.bz-yr-side .bz-year-no{font-family:var(--num)!important;font-size:5.8pt!important;font-weight:600!important;color:var(--faint)!important}
.bz-yr-year{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.15!important}
.bz-year-row.current .bz-yr-year{color:var(--fox-deep)!important}
.bz-yr-gz{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;color:var(--muted)!important;font-style:normal}
.bz-year-row .bz-year-tags{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;
 padding:1.2mm 0 0!important;border:0!important}
.bz-year-row .bz-year-tags span{font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;
 line-height:1.5!important;padding:.15mm 1.4mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
.bz-year-row .bz-year-tags span.xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF3F1}
.bz-year-row .bz-year-tags span.ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:#F5FBF8}
.bz-yr-main{min-width:0}
.bz-yr-main .bz-year-rel{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 line-height:1.62!important;color:var(--ink)!important;margin:0 0 1mm!important;padding:0 0 1mm 2.4mm!important;
 border:0!important;border-left:2.4pt solid var(--fox)!important}
.bz-yr-main p{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important;margin:0!important}
.bz-yr-main p b{color:var(--ink)}
/* 8.3 前事：直接采用紫微 zw-retro 结构 */
.bz-retro.zw-retro{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
 border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;background:#fff!important}
.bz-retro.zw-retro .zwr{display:grid!important;grid-template-columns:22mm 4mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:stretch!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important}
.bz-retro.zw-retro .zwr:last-child{border-bottom:0!important}
.bz-retro.zw-retro .zwr-when b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;color:var(--ink)!important}
.bz-retro.zw-retro .zwr-when span{font-family:var(--sans)!important;font-size:6.4pt!important;color:var(--muted)!important}
.bz-retro.zw-retro .zwr-dot::before{background:var(--line)!important}
.bz-retro.zw-retro .zwr-dot i{background:var(--cinnabar)!important}
.bz-retro.zw-retro .zwr.ji .zwr-dot i{background:var(--jade-deep)!important}
.bz-retro.zw-retro .zwr-what h5{display:flex!important;align-items:center!important;gap:2mm!important;
 margin:0 0 .8mm!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
.bz-retro.zw-retro .zwr-what h5 em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em;color:var(--muted)!important;border:.5pt solid var(--line2)!important;padding:.1mm 1.2mm!important}
.bz-retro.zw-retro .zwr-signal{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important}
.bz-retro.zw-retro .zwr-signal b{color:var(--ink)!important}
.bz-retro.zw-retro .zwr-note{margin:.6mm 0 0!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.75!important;color:var(--muted)!important}
/* 8.4 后事：直接采用紫微 zw-future 观察刻度 */
.bz-future.zw-future{display:block!important;margin:3mm 0 5.6mm!important;padding:4mm 4mm 3.4mm!important;
 border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;background:#fff!important}
.bz-future .zwf-grid{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;
 gap:0!important;padding-top:2mm!important;position:relative}
.bz-future .zwf-grid::before{content:"";position:absolute;left:0;right:0;top:2.6mm;height:.8pt;background:var(--ink)}
.bz-future .zwf-col{position:relative;min-width:0;padding:0 3mm!important}
.bz-future .zwf-col:first-child{padding-left:0!important}
.bz-future .zwf-col:last-child{padding-right:0!important}
.bz-future .zwf-year{position:relative;display:flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding-top:5.4mm!important;margin-bottom:1.4mm!important}
.bz-future .zwf-year::before{content:"";position:absolute;left:0;top:1.4mm;width:1.8mm;height:1.8mm;background:#fff;border:1pt solid var(--ink)}
.bz-future .zwf-col.switch .zwf-year::before{background:var(--fox-deep);border-color:var(--fox-deep)}
.bz-future .zwf-year b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.1!important}
.bz-future .zwf-col.switch .zwf-year b{color:var(--fox-deep)!important}
.bz-future .zwf-year span{font-family:var(--serif)!important;font-size:8pt!important;color:var(--muted)!important}
.bz-future .zwf-palace{display:block!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8.2pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.55!important;
 margin-bottom:1.2mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt dotted var(--line2)!important}
.bz-future .zwf-col p{margin:0!important;font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
.bz-future .zwf-m{display:block!important;font-size:7.6pt!important;line-height:1.7!important;color:var(--ink2)!important}
.bz-future .zwf-m i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.1em;color:var(--faint)!important;margin-right:1.2mm}
@media screen and (max-width:760px){
 .bz-ws,.bz-ws-basis,.bz-yj-grid,.bz-six,.bz-fasi{grid-template-columns:1fr!important}
 .bz-year-row{grid-template-columns:1fr!important;gap:1.4mm!important}
 .bz-future .zwf-grid{grid-template-columns:1fr!important;padding-top:0!important}
 .bz-future .zwf-grid::before{display:none!important}
 .bz-future .zwf-col{padding:2.6mm 0!important;border-top:.5pt solid var(--line)}
 .bz-sx:nth-child(3n){border-right:.5pt solid var(--line)!important}
 .bz-sx:nth-last-child(-n+3){border-bottom:.5pt solid var(--line)!important}
 .bz-sx:last-child{border-bottom:0!important}
}
"""


BAZI_REDESIGN_CSS_V6 = r"""
/* ===== 06 八字：v6 对齐紫微结构（大运共享格 / 层次行卡 / 用神行表） ===== */
/* 1.8 大运八步：紫微 zw-daxian 同构 4 列共享边框 */
.bz-dayun:not(.bz-life){display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:0!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;overflow:hidden}
.bz-dayun:not(.bz-life) .bz-dy{position:relative;display:flex!important;flex-direction:column!important;
 gap:1.2mm!important;min-width:0;padding:3mm 3.2mm 3.2mm!important;border:0!important;
 border-right:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
.bz-dayun:not(.bz-life) .bz-dy:nth-child(4n){border-right:0!important}
.bz-dayun:not(.bz-life) .bz-dy:nth-last-child(-n+4){border-bottom:0!important}
.bz-dayun:not(.bz-life) .bz-dy.current{background:#FDF8F3!important;box-shadow:none!important}
.bz-dayun:not(.bz-life) .bz-dy.current::before{content:"";position:absolute;left:0;right:0;top:0;height:1.8pt;background:var(--fox-deep)}
.bz-dayun:not(.bz-life) .bz-dy-now{display:none!important}
.bz-dayun:not(.bz-life) .bz-dy-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:2mm!important}
.bz-dayun:not(.bz-life) .bz-dy-no{font-family:var(--num)!important;font-size:6.2pt!important;
 font-weight:600!important;color:var(--faint)!important;letter-spacing:.06em;line-height:1.2!important}
.bz-dayun:not(.bz-life) .bz-dy-age{font-family:var(--serif)!important;font-size:13pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.1!important;letter-spacing:.02em}
.bz-dayun:not(.bz-life) .bz-dy-name{font-family:var(--serif)!important;font-size:18pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.2!important;margin:.2mm 0 0!important}
.bz-dayun:not(.bz-life) .bz-dy-year{font-family:var(--num)!important;font-size:6.8pt!important;
 font-style:normal!important;color:var(--muted)!important;line-height:1.3!important}
.bz-dayun:not(.bz-life) .bz-dy-meta{display:flex!important;flex-direction:column!important;gap:.6mm!important;
 padding-top:1.2mm!important;margin:0!important;border:0!important;border-top:.5pt dotted var(--line2)!important}
.bz-dayun:not(.bz-life) .bz-dy-meta span{font-family:var(--serif)!important;font-size:7.3pt!important;
 font-weight:600!important;line-height:1.65!important;color:var(--ink2)!important;
 border:0!important;padding:0!important;background:none!important}
.bz-dayun:not(.bz-life) .bz-dy-meta span i{font-family:var(--sans)!important;font-size:5.8pt!important;
 font-style:normal!important;letter-spacing:.08em;color:var(--faint)!important;margin-right:1.2mm}
/* 层次精讲：紫微 zw-scores 同构行卡 */
.bz-sb-grid{display:block!important;margin:2mm 0 5.6mm!important;padding:0!important;
 border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;background:#fff!important}
.bz-sb{display:block!important;padding:3.4mm 4mm 3.2mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;min-width:0}
.bz-sb:last-child{border-bottom:0!important}
.bz-sb header{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:0!important;margin:0 0 1.8mm!important;border:0!important}
.bz-sb-name{font-family:var(--serif)!important;font-size:11.2pt!important;font-weight:700!important;color:var(--ink)!important}
.bz-sb-num{font-family:var(--serif)!important;font-size:17pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important}
.bz-sb-num em{font-family:var(--num)!important;font-size:8pt!important;font-weight:600!important;
 font-style:normal!important;color:var(--muted)!important;margin-left:.6mm}
.bz-sb-track{height:1.8mm!important;margin:0 0 1.8mm!important;background:#F0ECE4!important;overflow:hidden}
.bz-sb-track i{display:block;height:100%;background:var(--fox-deep)!important}
.bz-sb:nth-child(2) .bz-sb-track i{background:var(--jade-deep)!important}
.bz-sb:nth-child(3) .bz-sb-track i{background:#8A7436!important}
.bz-sb p{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important;margin:0!important}
.bz-sb p b{color:var(--ink)}
/* 用神各法：单框行表（序/法/力度/推导与取神） */
.bz-fasi{display:flex!important;flex-direction:column!important;gap:0!important;margin:3mm 0 5.6mm!important;
 padding:0!important;background:#fff!important;border:.5pt solid var(--line2)!important;
 border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important}
.bz-fsi-head{display:grid!important;grid-template-columns:8mm 22mm 30mm minmax(0,1fr)!important;
 gap:0 4mm!important;padding:2mm 4mm 1.4mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important}
.bz-fsi-head span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--faint)!important}
.bz-fasi .bz-fs{display:grid!important;grid-template-columns:8mm 22mm 30mm minmax(0,1fr)!important;
 gap:0 4mm!important;align-items:start!important;padding:2.8mm 4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;min-width:0}
.bz-fasi .bz-fs:last-child{border-bottom:0!important}
.bz-fasi .bz-fs-no{font-family:var(--num)!important;font-size:6.2pt!important;font-weight:600!important;
 color:var(--faint)!important;padding-top:1.2mm!important;letter-spacing:.04em}
.bz-fasi .bz-fs-name{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important;padding-top:.4mm}
.bz-fsi-head + .bz-fs,
.bz-fasi .bz-fs:nth-child(3) .bz-fs-name,
.bz-fasi .bz-fs:nth-child(4) .bz-fs-name{color:var(--ink)!important}
.bz-fs-gauge{display:flex!important;flex-direction:column!important;gap:1mm!important;padding-top:.4mm;min-width:0}
.bz-fasi .bz-fs-force{display:flex!important;align-items:baseline!important;gap:.6mm!important;
 margin:0!important;font-style:normal!important}
.bz-fasi .bz-fs-force b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important}
.bz-fasi .bz-fs-force i{font-family:var(--sans)!important;font-size:5.8pt!important;
 font-style:normal!important;color:var(--muted)!important}
.bz-fasi .bz-fs-meter{height:1.8mm!important;margin:0!important;background:#F0ECE4!important;overflow:hidden}
.bz-fasi .bz-fs-meter i{display:block;height:100%;background:var(--fox-deep)!important}
.bz-fs-body{min-width:0}
.bz-fasi .bz-fs-main{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.74!important;color:var(--ink2)!important;margin:0 0 .8mm!important;min-height:0!important;padding:0!important}
.bz-fasi .bz-fs-main b{color:var(--ink)}
.bz-fasi .bz-fs-res{margin:0!important;padding:0!important;border:0!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;
 line-height:1.65!important;color:var(--jade-deep)!important}
.bz-fasi .bz-fs-res i{display:inline-grid!important;place-items:center;width:5.4mm!important;height:5.4mm!important;
 margin-right:1.4mm;background:var(--jade-deep)!important;border:0!important;color:#fff!important;
 font-style:normal!important;font-size:6.6pt!important;font-weight:700!important}
.bz-fasi .bz-fs-res b{color:var(--jade-deep)!important}
/* 元局：增加留白，降低密度 */
.bz-yj-hero{padding:4mm 5mm!important;gap:0 8mm!important}
.bz-yj-hero > div + div{padding-left:5mm!important}
.bz-yj-grid{background:var(--line)!important;gap:1px!important}
.bz-yj-sec{padding:4mm 4.8mm 4.2mm!important}
.bz-yj-sec h4{font-size:9.8pt!important;margin:0 0 2.6mm!important;padding-bottom:1.4mm!important;letter-spacing:.06em!important}
.bz-yj-tiles{gap:0 5mm!important}
.bz-yj-tile{padding:2mm 0 1.8mm!important}
.bz-yj-tile i{font-size:6pt!important;margin-bottom:.4mm!important}
.bz-yj-tile b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important}
.bz-yj-ws{gap:2.4mm!important}
.bz-yj-wsrow{padding-bottom:2mm!important;gap:.8mm!important}
.bz-yj-ws-h i{font-size:7.2pt!important;min-width:20mm!important}
.bz-yj-ws-h b{font-size:13pt!important;font-weight:700!important;color:var(--fox-deep)!important}
.bz-yj-ws-h strong{font-size:8.2pt!important;font-weight:600!important;color:var(--ink2)!important}
.bz-yj-ws-track{height:1.8mm!important}
.bz-yj-wsrow p{font-size:7.2pt!important;line-height:1.65!important}
.bz-yj-xj{gap:2.4mm!important}
.bz-yj-xjrow{padding-bottom:2mm!important;gap:1.2mm!important}
.bz-yj-xjrow > em{font-size:6.6pt!important}
.bz-yj-xj-chips{gap:1.4mm 2.2mm!important}
.bz-yj-chip .bz-xj-el{min-width:9mm!important;height:9mm!important;font-family:var(--serif)!important;
 font-size:13pt!important;font-weight:700!important;border:.5pt solid var(--line2)!important;background:#fff!important}
.bz-yj-qi{display:grid!important;grid-template-columns:1fr!important;gap:0!important}
.bz-yj-qh,.bz-yj-qy{padding:2.4mm 0!important}
.bz-yj-qh > div{font-size:10pt!important;line-height:1.65!important}
.bz-yj-qy > div{gap:1.2mm 1.8mm!important}
.bz-yj-qy span{font-size:8pt!important;line-height:1.55!important;padding:.3mm 0 .3mm 2mm!important}
@media screen and (max-width:760px){
 .bz-dayun:not(.bz-life){grid-template-columns:repeat(2,minmax(0,1fr))!important}
 .bz-dayun:not(.bz-life) .bz-dy:nth-child(4n){border-right:.5pt solid var(--line)!important}
 .bz-dayun:not(.bz-life) .bz-dy:nth-child(2n){border-right:0!important}
 .bz-dayun:not(.bz-life) .bz-dy:nth-last-child(-n+4){border-bottom:.5pt solid var(--line)!important}
 .bz-dayun:not(.bz-life) .bz-dy:nth-last-child(-n+2){border-bottom:0!important}
 .bz-fasi .bz-fsi-head{display:none!important}
 .bz-fasi .bz-fs{grid-template-columns:7mm minmax(0,1fr)!important;gap:1mm 2.4mm!important}
 .bz-fs-gauge{grid-column:2}
 .bz-fs-body{grid-column:2}
}
"""


LIUYAO_REDESIGN_CSS = r"""
/* ===== 01 六爻：v2 视觉重设计（1.1/1.2/1.4） ===== */
/* 1.1 读法图例 */
.ly-legend{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:3mm 4mm!important;
 margin:3mm 0 5.6mm!important;padding:0!important;border:0!important;background:none!important}
.ly-lg{display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;gap:2.4mm!important;
 align-items:baseline;padding:2.8mm 3.4mm!important;border:.5pt solid var(--line2)!important;
 border-left:3pt solid var(--fox)!important;background:#FCFBF8!important}
.ly-lg-k{font-family:var(--serif)!important;font-size:11.2pt!important;font-weight:700!important;
 letter-spacing:.08em;color:var(--fox-deep)!important;line-height:1.4}
.ly-lg-v{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:600!important;
 line-height:1.74!important;color:var(--ink2)!important;margin:0!important}
.ly-lg-v b{color:var(--ink)}
/* 1.2 本卦→变卦卦象眼 */
.ly-hero{display:grid!important;grid-template-columns:minmax(0,1fr) 12mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:stretch!important;margin:3mm 0 4mm!important;padding:3.4mm 4mm!important;
 border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;background:#fff!important;overflow:hidden}
.ly-hex-panel{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:2.2mm!important;min-width:0;padding:2.6mm 3mm!important;
 border:.5pt solid var(--line2)!important;background:#FCFBF8!important}
.ly-hex-glyph{display:flex!important;flex-direction:column!important;gap:1.5mm!important;
 width:28mm!important}
.ly-hex-yao{display:block!important;height:2.5mm!important;width:100%!important;background:var(--ink)!important;
 border:0!important;border-radius:0!important}
.ly-hex-yao.yin{background:linear-gradient(90deg,var(--ink) 0 42%,transparent 42% 58%,var(--ink) 58% 100%)!important}
.ly-hex-yao.moving{position:relative}
.ly-hex-yao.moving::after{content:"";position:absolute;right:-4mm;top:50%;width:1.6mm;height:1.6mm;
 transform:translateY(-50%);background:var(--fox-deep)}
.ly-hex-meta{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.3mm!important;text-align:center}
.ly-hex-meta i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.14em;color:var(--faint)!important}
.ly-hex-meta b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.35}
.ly-hex-meta span{font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;
 color:var(--muted)!important;line-height:1.5}
.ly-hex-arrow{display:grid!important;place-items:center!important;font-family:var(--serif)!important;
 font-size:16pt!important;color:var(--fox-deep)!important;background:none!important;border:0!important}
/* 1.2 六爻卦谱 */
.ly-lines{margin:0 0 4mm!important;padding:0!important;border:.5pt solid var(--line2)!important;
 border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
 background:#fff!important;overflow:hidden}
.ly-lines-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2mm 4mm 1.4mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important}
.ly-lines-cap b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 letter-spacing:.1em;color:var(--ink)!important}
.ly-lines-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em;color:var(--faint)!important}
.ly-lrow{display:grid!important;grid-template-columns:10mm 10mm 18mm 31mm 23mm minmax(22mm,auto) minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:center!important;padding:2.4mm 4mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff}
.ly-lrow:nth-child(even){background:#FCFBF8}
.ly-lrow:last-child{border-bottom:0!important}
.ly-ls{font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;color:var(--muted)!important}
.ly-pos{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.3}
.ly-line-glyph{display:block!important;width:14mm!important;height:2.6mm!important;background:var(--ink)!important}
.ly-line-glyph.yin{background:linear-gradient(90deg,var(--ink) 0 42%,transparent 42% 58%,var(--ink) 58% 100%)!important}
.ly-main{display:flex!important;align-items:baseline!important;gap:1.6mm!important;min-width:0}
.ly-main b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important}
.ly-main em{font-style:normal!important;font-family:var(--num)!important;font-size:8.4pt!important;
 font-weight:600!important;color:var(--fox-deep)!important;letter-spacing:.02em}
.ly-chg{font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;color:var(--muted)!important;line-height:1.55}
.ly-tags{display:flex!important;flex-wrap:wrap!important;gap:1mm!important}
.ly-tag{display:inline-flex!important;align-items:center;justify-content:center;min-width:6mm;height:6mm;
 padding:0 1.2mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;font-weight:700!important;line-height:1!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff}
.ly-tag.shi{border-color:var(--fox-deep)!important;background:var(--fox-deep)!important;color:#fff!important}
.ly-tag.ying{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
.ly-tag.warn{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
.ly-img{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;color:var(--muted)!important;line-height:1.65}
/* 1.2 卦体档案 */
.ly-sum{margin:0 0 5.6mm!important;padding:0!important;border:.5pt solid var(--line2)!important;
 border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
 background:#fff!important;overflow:hidden}
.ly-sum-lead{display:flex!important;align-items:baseline!important;gap:3mm!important;
 padding:3mm 4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;flex-wrap:wrap}
.ly-sum-lead span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.12em;color:var(--faint)!important}
.ly-sum-lead b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4}
.ly-sum-lead b i{font-style:normal!important;color:var(--fox-deep)!important;margin:0 2mm}
.ly-sum-lead em{font-style:normal!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;color:var(--muted)!important;margin-left:auto}
.ly-sum-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;padding:0!important}
.ly-sf{display:flex!important;flex-direction:column!important;gap:.8mm!important;min-width:0;
 padding:2.8mm 4mm!important;border:0!important;border-right:.5pt solid var(--line)!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
.ly-sf:nth-child(3n){border-right:0!important}
.ly-sf:nth-last-child(-n+3){border-bottom:0!important}
.ly-sf i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.1em;color:var(--faint)!important}
.ly-sf span{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important}
.ly-sf span b{color:var(--ink)!important}
/* 1.4 旺衰七查图谱 */
.ly-strength{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0!important;margin:3mm 0 5.6mm!important;padding:0!important;
 border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
 border-bottom:1.2pt solid var(--ink)!important;background:#fff!important;overflow:hidden}
.ly-str-cap{grid-column:1/-1!important;display:flex!important;align-items:baseline!important;
 justify-content:space-between!important;gap:3mm!important;padding:2mm 4mm 1.4mm!important;
 background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
.ly-str-cap b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 letter-spacing:.1em;color:var(--ink)!important}
.ly-str-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.04em;color:var(--faint)!important}
.ly-str{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 4mm 3.2mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important;gap:0!important}
.ly-strength .ly-str:nth-child(2),
.ly-strength .ly-str:nth-child(4){border-right:.5pt solid var(--line)!important}
.ly-strength .ly-str:last-child{grid-column:1/-1!important;border-bottom:0!important;border-right:0!important}
.ly-str header{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:2mm!important;padding:0 0 1.4mm!important;margin:0 0 1.6mm!important;
 border-bottom:.5pt solid var(--line)!important;background:none!important}
.ly-str header b{font-family:var(--serif)!important;font-size:11.2pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.35}
.ly-str header span{font-style:normal!important;font-family:var(--serif)!important;font-size:7.6pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;border:.5pt solid var(--line2)!important;
 padding:.15mm 1.4mm!important;white-space:nowrap}
.ly-str-row{display:grid!important;grid-template-columns:29mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:baseline;padding:1.1mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
.ly-str-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.02em!important;color:var(--muted)!important;line-height:1.6}
.ly-str-row span{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.65!important;color:var(--ink2)!important}
.ly-str-row span b{color:var(--ink)!important}
.ly-str-sum{display:flex!important;align-items:baseline!important;gap:2mm!important;
 margin-top:1.8mm!important;padding:1.4mm 2.2mm!important;background:#FDF8F4!important;
 border-left:2.4pt solid var(--fox-deep)!important}
.ly-str-sum i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.1em;color:var(--faint)!important}
.ly-str-sum b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important}
@media screen and (max-width:760px){
 .ly-legend,.ly-strength,.ly-sum-grid{grid-template-columns:1fr!important}
 .ly-strength .ly-str{border-right:0!important}
 .ly-strength .ly-str:nth-child(2),.ly-strength .ly-str:nth-child(4){border-right:0!important}
 .ly-lrow{grid-template-columns:8mm 8mm 14mm minmax(0,1fr) !important;gap:1.2mm 2mm!important}
 .ly-lrow .ly-chg,.ly-lrow .ly-img{display:none}
 .ly-hero{grid-template-columns:1fr!important;gap:2mm!important}
 .ly-hex-arrow{transform:rotate(90deg);padding:1mm 0}
}
"""


LIUYAO_REDESIGN_CSS_V2 = r"""
/* ===== 01 六爻：v3 4.1 吉凶矩阵 / 4.2 评级说明 ===== */
/* 4.1 吉凶矩阵：三查卡 → 初判带 → 修正双卡 → 综合落档带 */
.ly-matrix{margin:3mm 0 5.6mm;border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);
 border-bottom:1.2pt solid var(--ink);background:#fff;padding:0 0 3mm;overflow:hidden}
.ly-mx-cap{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
 padding:2mm 4mm 1.4mm;background:#FCFBF8;border-bottom:.5pt solid var(--line)}
.ly-mx-cap b{font-family:var(--serif);font-size:9.4pt;font-weight:700;letter-spacing:.1em;color:var(--ink)}
.ly-mx-cap span{font-family:var(--sans);font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.ly-mx-base{display:grid;grid-template-columns:repeat(auto-fit,minmax(46mm,1fr));gap:3mm;
 padding:3mm 4mm 2mm}
.ly-mx-card{--tone:var(--muted);display:flex;flex-direction:column;gap:1.2mm;min-width:0;
 padding:2.4mm 2.6mm 2.2mm;border:.5pt solid var(--line2);border-top:2pt solid var(--tone);background:#fff}
.ly-mx-card.bad{--tone:var(--cinnabar)}
.ly-mx-card.good{--tone:var(--jade-deep)}
.ly-mx-card.flat{--tone:var(--line2)}
.ly-mx-card header{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.ly-mx-no{font-family:var(--num);font-size:6.2pt;font-weight:600;color:var(--faint);letter-spacing:.04em}
.ly-mx-card header b{font-family:var(--serif);font-size:10.2pt;font-weight:700;color:var(--ink);line-height:1.4}
.ly-mx-card p{margin:0;font-family:var(--serif);font-size:8.2pt;font-weight:600;line-height:1.72;color:var(--ink2)}
.ly-mx-card .ly-mx-val{margin-top:auto;align-self:flex-start;display:inline-flex;align-items:center;
 padding:.5mm 1.8mm;border:.5pt solid var(--tone);font-style:normal;font-family:var(--serif);
 font-size:8.2pt;font-weight:700;color:var(--tone);line-height:1.4;background:#fff}
.ly-mx-val b{font:inherit}
.ly-mx-card.bad .ly-mx-val{background:#FDF4F2}
.ly-mx-card.good .ly-mx-val{background:#F4FAF7}
.ly-mx-card.flat .ly-mx-val{background:#FCFBF8;color:var(--muted)}
.ly-mx-band{display:grid;grid-template-columns:16mm minmax(0,1fr) auto;gap:0 3mm;align-items:center;
 margin:1mm 4mm 0;padding:2.2mm 3mm;border-top:.5pt solid var(--line2);border-bottom:.5pt solid var(--line2);
 background:#FDF8F4}
.ly-mx-band.final{margin-top:2mm;border-top:1.2pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#FDF8F2}
.ly-mx-band-k{display:inline-grid;place-items:center;width:14mm;height:8mm;border:1pt solid var(--fox-deep);
 font-family:var(--serif);font-size:8.2pt;font-weight:700;color:var(--fox-deep);line-height:1}
.ly-mx-band p{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.7;color:var(--ink2)}
.ly-mx-band > b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--cinnabar);white-space:nowrap}
.ly-mx-band.good > b{color:var(--jade-deep)}
.ly-mx-band.flat > b{color:var(--muted)}
.ly-mx-band.final > b{font-size:14pt;color:var(--fox-deep)}
.ly-mx-band.final.bad > b{color:var(--cinnabar)}
.ly-mx-mods{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3mm;padding:2.4mm 4mm 0}
.ly-mx-mod{--tone:var(--line2);display:grid;grid-template-columns:9mm minmax(0,1fr) auto;gap:0 2.4mm;
 align-items:center;padding:2.2mm 2.6mm;border:.5pt solid var(--line2);border-top:2pt solid var(--tone);background:#fff}
.ly-mx-mod.plus{--tone:var(--jade-deep)}
.ly-mx-mod.minus{--tone:var(--cinnabar)}
.ly-mx-mod-seal{display:inline-grid;place-items:center;width:8mm;height:8mm;border:.7pt solid var(--tone);
 font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--tone);line-height:1}
.ly-mx-mod em{display:block;font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;
 letter-spacing:.08em;color:var(--faint);margin-bottom:.4mm}
.ly-mx-mod p{margin:0;font-family:var(--serif);font-size:8.2pt;font-weight:600;line-height:1.7;color:var(--ink2)}
.ly-mx-mod > b{font-family:var(--serif);font-size:8.8pt;font-weight:700;color:var(--tone);white-space:nowrap}
/* 4.2 一句话定性 */
.ly-tldr{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:3mm;align-items:start;
 margin:3mm 0 4mm;padding:3mm 4mm;border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);
 border-bottom:1.2pt solid var(--ink);background:#FCFBF8}
.ly-tldr-seal{display:inline-grid;place-items:center;width:10mm;height:10mm;border:1.1pt solid var(--fox-deep);
 font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--fox-deep);line-height:1;margin-top:.4mm}
.ly-tldr em{display:block;font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;
 letter-spacing:.12em;color:var(--faint);margin-bottom:.8mm}
.ly-tldr p{margin:0;font-family:var(--serif);font-size:9.6pt;font-weight:600;line-height:1.82;color:var(--ink)}
/* 4.2 七级评级 */
.ly-grade{margin:3mm 0 4mm;padding:3mm 4mm 2.8mm;border:.5pt solid var(--line2);
 border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);background:#fff}
.ly-grade-h{display:flex;align-items:baseline;gap:3mm;flex-wrap:wrap;margin-bottom:2mm}
.ly-grade-h span{font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.12em;color:var(--faint)}
.ly-grade-h b{font-family:var(--serif);font-size:18pt;font-weight:700;color:var(--fox-deep);line-height:1}
.ly-grade-h em{font-style:normal;font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);
 margin-left:auto;line-height:1}
.ly-grade-h em i{font-style:normal;font-family:var(--num);font-size:8pt;font-weight:600;color:var(--muted);margin-left:.6mm}
.ly-grade-bar{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:1px;background:var(--line);
 border:.5pt solid var(--line2)}
.ly-grade-bar span{padding:1.4mm 0;text-align:center;font-family:var(--serif);font-size:7pt;
 font-weight:600;color:var(--muted);background:#fff;line-height:1.4}
.ly-grade-bar span.on{background:var(--fox-deep);color:#fff;font-weight:700}
/* 4.2 分项评分 */
.ly-scores{margin:0 0 4mm;padding:0;border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);
 border-bottom:1.2pt solid var(--ink);background:#fff;overflow:hidden}
.ly-scores-cap{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
 padding:2mm 4mm 1.4mm;background:#FCFBF8;border-bottom:.5pt solid var(--line)}
.ly-scores-cap b{font-family:var(--serif);font-size:9.4pt;font-weight:700;letter-spacing:.1em;color:var(--ink)}
.ly-scores-cap span{font-family:var(--sans);font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.ly-scores .zs-row{padding:3mm 4mm 2.8mm;border-bottom:.5pt solid var(--line)}
.ly-scores .zs-row:last-child{border-bottom:0}
.ly-scores .zs-top{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;margin-bottom:1.6mm}
.ly-scores .zs-top b{font-family:var(--serif);font-size:11.2pt;font-weight:700;color:var(--ink)}
.ly-scores .zs-top b small{margin-left:1.6mm;font-family:var(--sans);font-size:6.2pt;font-weight:700;
 letter-spacing:.1em;color:var(--muted)}
.ly-scores .zs-num{font-family:var(--serif);font-size:17pt;font-weight:700;color:var(--ink);line-height:1}
.ly-scores .zs-num em{font-style:normal;font-family:var(--num);font-size:8pt;font-weight:600;color:var(--muted);margin-left:.6mm}
.ly-scores .zs-track{height:1.8mm;margin-bottom:1.6mm;background:#F0ECE4;overflow:hidden}
.ly-scores .zs-track i{display:block;height:100%;background:var(--fox-deep)}
.ly-scores .zs-row:nth-of-type(2) .zs-track i{background:var(--jade-deep)}
.ly-scores .zs-row:nth-of-type(3) .zs-track i{background:#8A7436}
.ly-scores .zs-note{margin:0;padding-left:3mm;border-left:2pt solid var(--line2);
 font-family:var(--serif);font-size:8.6pt;font-weight:600;line-height:1.75;color:var(--ink2)}
/* 4.2 档位说明 */
.ly-why-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4mm 5mm;margin:3mm 0 5.6mm}
.ly-why{display:grid;grid-template-columns:12mm minmax(0,1fr);gap:2.6mm;align-items:start;
 padding:2.8mm 3mm;border:.5pt solid var(--line2);border-top:2pt solid var(--ink);background:#fff}
.ly-why-mark{display:inline-grid;place-items:center;width:10mm;height:10mm;border:1pt solid var(--cinnabar);
 font-family:var(--serif);font-size:15pt;font-weight:700;color:var(--cinnabar);line-height:1;margin-top:.2mm}
.ly-why-body b{display:block;font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--ink);
 line-height:1.5;margin-bottom:.8mm}
.ly-why-body p{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.76;color:var(--ink2)}
.ly-why-body p b{display:inline;font:inherit;color:var(--ink);margin:0}
@media screen and (max-width:760px){
 .ly-mx-base,.ly-mx-mods,.ly-why-grid{grid-template-columns:1fr}
 .ly-mx-band{grid-template-columns:12mm minmax(0,1fr);gap:1mm 2.4mm}
 .ly-mx-band > b{grid-column:2}
 .ly-grade-bar{grid-template-columns:repeat(4,minmax(0,1fr))}
}
"""


LIUYAO_REDESIGN_CSS_V3 = r"""
/* ===== 01 六爻：v4 7.1 病药 / 7.2 十字诀 / 7.3 应期 / 8.1 趋吉 / 8.2 避凶 ===== */
/* 7.1 病药定位 */
.ly-bingyao{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;margin:3mm 0 5.6mm;
 background:var(--line);border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);
 border-bottom:1.2pt solid var(--ink);overflow:hidden}
.ly-by-wing{--tone:var(--cinnabar);display:flex;flex-direction:column;min-width:0;background:#fff;
 padding:3.4mm 4mm 3mm}
.ly-by-wing.yao{--tone:var(--jade-deep)}
.ly-by-wing > header{display:flex;align-items:center;gap:3mm;padding-bottom:2mm;border-bottom:.5pt solid var(--line)}
.ly-by-seal{display:inline-grid;place-items:center;width:11mm;height:11mm;border:1.2pt solid var(--tone);
 font-family:var(--serif);font-size:19pt;font-weight:700;color:var(--tone);line-height:1}
.ly-by-wing > header div{display:flex;flex-direction:column;gap:.4mm}
.ly-by-wing > header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink);letter-spacing:.04em}
.ly-by-wing > header i{font-style:normal;font-family:var(--sans);font-size:6.2pt;letter-spacing:.1em;color:var(--faint)}
.ly-by-list{list-style:none;margin:1.6mm 0 0;padding:0}
.ly-by-list li{display:grid;grid-template-columns:8mm minmax(0,1fr);gap:2mm;align-items:baseline;
 padding:1.7mm 0;border-bottom:.5pt dotted var(--line2)}
.ly-by-list li:last-child{border-bottom:0}
.ly-by-mark{font-style:normal;font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--tone);line-height:1.4}
.ly-by-list p{margin:0;font-family:var(--serif);font-size:8.6pt;font-weight:600;line-height:1.74;color:var(--ink2)}
.ly-by-list p b{color:var(--ink)}
/* 7.2 十字诀：成立/不成立分组 */
.ly-shijue{display:flex;flex-direction:column;gap:4.4mm;margin:3mm 0 5.6mm}
.ly-sj-group{border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);
 background:#fff;overflow:hidden}
.ly-sj-group > header{display:flex;align-items:baseline;gap:2.4mm;padding:2mm 4mm 1.4mm;
 background:#FCFBF8;border-bottom:.5pt solid var(--line)}
.ly-sj-group > header b{font-family:var(--serif);font-size:10pt;font-weight:700;letter-spacing:.1em;color:var(--jade-deep)}
.ly-sj-group.off > header b{color:var(--muted)}
.ly-sj-group > header em{font-style:normal;font-family:var(--num);font-size:6.8pt;font-weight:600;color:var(--faint)}
.ly-sj-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
.ly-sj-grid .ly-sj{display:flex;flex-direction:column;gap:1mm;min-width:0;padding:2.8mm 4mm 2.6mm;
 border:0;border-bottom:.5pt solid var(--line);border-right:.5pt solid var(--line);background:#fff}
.ly-sj-grid .ly-sj:nth-child(2n){border-right:0}
.ly-sj-grid .ly-sj:last-child:nth-child(odd){grid-column:1/-1;border-right:0}
.ly-sj-grid .ly-sj:last-child{border-bottom:0}
.ly-sj-group .ly-sj-h{display:flex;align-items:baseline;gap:2mm;padding-bottom:1mm;border-bottom:.5pt solid var(--line)}
.ly-sj-group .ly-sj-h b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink);line-height:1.4}
.ly-sj-extra{font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.08em;
 padding:.1mm 1.4mm;border:.5pt solid var(--line2);color:var(--muted)}
.ly-sj-stamp{margin-left:auto;font-style:normal;font-family:var(--serif);font-size:7.8pt;font-weight:700;
 padding:.2mm 1.6mm;border:1pt solid var(--jade-deep);color:var(--jade-deep);white-space:nowrap;line-height:1.4}
.ly-sj.off .ly-sj-stamp{border-color:var(--line2);color:var(--muted)}
.ly-sj-group .ly-sj p{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.75;color:var(--ink2)}
.ly-sj.off p{color:var(--muted)}
/* 7.3 应期窗口：竖向时间刻度（对齐紫微 zw-retro） */
.ly-days{display:flex;flex-direction:column;margin:3mm 0 5.6mm;padding:0;
 border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);
 background:#fff;overflow:hidden}
.ly-day{position:relative;display:grid;grid-template-columns:18mm 5mm minmax(0,1fr);gap:0 3mm;
 align-items:stretch;border-bottom:.5pt solid var(--line);background:#fff}
.ly-day:last-child{border-bottom:0}
.ly-day.key{background:#FDF8F4;box-shadow:inset 2.4pt 0 0 var(--fox-deep)}
.ly-day-h{display:flex;flex-direction:column;justify-content:center;gap:.3mm;padding:2.4mm 0 2.2mm 4mm}
.ly-day-h b{font-family:var(--serif);font-size:13.4pt;font-weight:700;color:var(--ink);line-height:1.15}
.ly-day.key .ly-day-h b{color:var(--fox-deep)}
.ly-day-h em{font-style:normal;font-family:var(--serif);font-size:8pt;font-weight:600;color:var(--muted)}
.ly-day.key .ly-day-h em{color:var(--fox-deep)}
.ly-day-axis{position:relative;display:flex;justify-content:center}
.ly-day-axis::before{content:"";position:absolute;top:0;bottom:0;left:50%;width:.7pt;background:var(--line)}
.ly-day:last-child .ly-day-axis::before{height:4.4mm}
.ly-day-axis i{position:relative;z-index:1;display:block;width:1.8mm;height:1.8mm;margin-top:3.8mm;background:var(--cinnabar)}
.ly-day.key .ly-day-axis i{background:var(--fox-deep);width:2.4mm;height:2.4mm;margin-top:3.5mm}
.ly-day-body{min-width:0;padding:2.2mm 4mm 2.2mm 0}
.ly-day-body .ly-df{display:grid;grid-template-columns:29mm minmax(0,1fr);gap:0 3mm;align-items:baseline;
 padding:1mm 0;border-bottom:.5pt dotted var(--line2)}
.ly-day-body .ly-df:last-child{border-bottom:0}
.ly-day-body .ly-df i{font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;
 letter-spacing:.04em;color:var(--faint);line-height:1.65}
.ly-day-body .ly-df span{font-family:var(--serif);font-size:8.5pt;font-weight:600;line-height:1.72;color:var(--ink2)}
.ly-day-body .ly-df span b{color:var(--ink)}
/* 8.1 趋吉：3×2 行动图版 */
.ly-lucky{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(2,auto);
 gap:1px;padding:1px;margin:3mm 0 5.6mm;background:var(--line);border:.5pt solid var(--line2);
 border-top:1.5pt solid var(--ink);border-bottom:1.2pt solid var(--ink);overflow:hidden}
.ly-lucky .ly-lk{position:relative;display:flex;flex-direction:column;min-width:0;min-height:34mm;
 padding:3.4mm 3.8mm 3.2mm;background:#fff}
.ly-lk-head{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;margin-bottom:1.6mm;
 border-bottom:.5pt solid var(--line)}
.ly-lk-no{font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--fox);line-height:1;letter-spacing:-.02em}
.ly-lk-k{font-family:var(--serif);font-size:10.6pt;font-weight:700;line-height:1.42;letter-spacing:.04em;color:var(--ink)}
.ly-lk-main{font-family:var(--serif);font-size:8.6pt;font-weight:600;line-height:1.72;color:var(--ink2)}
.ly-lk-main b{color:var(--ink)}
.ly-lk-why{display:flex;align-items:flex-start;gap:1.6mm;margin:auto 0 0;padding-top:1.8mm;
 font-family:var(--serif);font-size:7.4pt;font-weight:600;line-height:1.68;color:var(--muted)}
.ly-lk-why::before{content:"";flex:0 0 auto;width:1.3mm;height:1.3mm;margin-top:1.3mm;background:var(--fox-deep)}
.ly-lk-hub{grid-area:2/2;position:relative;display:flex;flex-direction:column;align-items:center;
 justify-content:center;gap:1.4mm;padding:4mm 3mm;background:#FAF8F2;text-align:center}
.ly-lk-hub::before{content:"";position:absolute;inset:1.4mm;border:.5pt solid var(--line2);pointer-events:none}
.ly-lk-seal{display:inline-flex;align-items:center;justify-content:center;width:8.6mm;height:8.6mm;
 background:var(--cinnabar);color:#fff;font-family:var(--serif);font-size:11pt;font-weight:700;line-height:1;transform:rotate(-3deg)}
.ly-lk-hub b{font-family:var(--serif);font-size:12.6pt;font-weight:700;letter-spacing:.12em;color:var(--ink);line-height:1.42}
.ly-lk-hub em{font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.08em;color:var(--fox-deep)}
/* 8.2 避凶：双翼印盘（对齐紫微 zw-board--bi） */
.ly-avoid{display:block;margin:3mm 0 5.6mm}
.ly-av-rail{display:grid;grid-template-columns:minmax(0,1fr) 42mm minmax(0,1fr);gap:3mm;align-items:stretch}
.ly-av-col{display:flex;flex-direction:column;gap:3mm;min-width:0}
.ly-av{position:relative;flex:1 1 auto;display:flex;flex-direction:column;min-width:0;
 padding:3.4mm 3.8mm 3.2mm;background:#fff;border:.5pt solid var(--line2);border-top:2px solid var(--cinnabar);
 overflow:hidden}
.ly-av::after{content:"忌";position:absolute;right:2.6mm;bottom:.6mm;z-index:0;
 font-family:var(--serif);font-size:28pt;font-weight:700;line-height:1;color:rgba(192,57,43,.055);pointer-events:none}
.ly-av-head{position:relative;z-index:1;display:flex;align-items:baseline;gap:2mm;
 padding-bottom:1.5mm;margin-bottom:1.8mm;border-bottom:.5pt solid var(--line)}
.ly-av-no{font-family:var(--serif);font-size:13pt;font-weight:700;line-height:1;color:var(--cinnabar);flex:0 0 auto}
.ly-av-title{margin:0;font-family:var(--serif);font-size:10.8pt;font-weight:700;line-height:1.42;
 letter-spacing:.03em;color:var(--ink)}
.ly-av-b{position:relative;z-index:1;font-family:var(--serif);font-size:8.6pt;font-weight:600;
 line-height:1.74;color:var(--ink2)}
.ly-av-b b{color:var(--ink)}
.ly-av-hub{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;
 gap:1.6mm;padding:4mm 3mm;background:#FCF6F4;border:.5pt solid var(--line2);text-align:center}
.ly-av-hub::before{content:"";position:absolute;inset:1.4mm;border:.5pt solid var(--line2);pointer-events:none}
.ly-av-seal{display:inline-flex;align-items:center;justify-content:center;width:8.6mm;height:8.6mm;
 background:var(--cinnabar);color:#fff;font-family:var(--serif);font-size:11pt;font-weight:700;line-height:1;transform:rotate(-3deg)}
.ly-av-hub b{font-family:var(--serif);font-size:12.6pt;font-weight:700;letter-spacing:.14em;color:var(--ink);line-height:1.42}
.ly-av-hub em{font-style:normal;font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.06em;line-height:1.7;color:var(--cinnabar)}
@media screen and (max-width:760px){
 .ly-bingyao,.ly-sj-grid{grid-template-columns:1fr}
 .ly-sj-grid .ly-sj{border-right:0}
 .ly-days .ly-day{grid-template-columns:16mm 4mm minmax(0,1fr);gap:0 2.2mm}
 .ly-day-body .ly-df{grid-template-columns:1fr;gap:.4mm}
 .ly-lucky{grid-template-columns:1fr}
 .ly-lucky .ly-lk{grid-area:auto!important;min-height:0}
 .ly-lk-hub{grid-area:auto}
 .ly-av-rail{grid-template-columns:1fr}
 .ly-av-hub{border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line)}
}
"""


LIUYAO_REDESIGN_CSS_V4 = r"""
/* ===== 01 六爻：v5 1.6 缺项与降级声明 ===== */
.ly-gaps{margin:3mm 0 5.6mm;border:.5pt solid var(--line2);border-top:1.5pt solid var(--ink);
 border-bottom:1.2pt solid var(--ink);background:#fff;overflow:hidden}
.ly-gaps-cap{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
 padding:2mm 4mm 1.4mm;background:#FCFBF8;border-bottom:.5pt solid var(--line)}
.ly-gaps-cap b{font-family:var(--serif);font-size:9.4pt;font-weight:700;letter-spacing:.1em;color:var(--ink)}
.ly-gaps-cap span{font-family:var(--sans);font-size:5.8pt;font-weight:700;letter-spacing:.06em;color:var(--faint)}
.ly-gap{display:grid;grid-template-columns:11mm minmax(0,1fr);gap:0 3mm;align-items:start;
 padding:2.8mm 4mm;border-bottom:.5pt solid var(--line)}
.ly-gap:last-child{border-bottom:0}
.ly-gap:nth-child(even){background:#FCFBF8}
.ly-gap-mark{display:inline-grid;place-items:center;width:9mm;height:9mm;border:1pt solid var(--cinnabar);
 font-family:var(--serif);font-size:13pt;font-weight:700;color:var(--cinnabar);line-height:1;margin-top:.2mm}
.ly-gap > div{min-width:0}
.ly-gap b{display:block;font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink);
 line-height:1.5;margin-bottom:.6mm}
.ly-gap p{margin:0;font-family:var(--serif);font-size:8.4pt;font-weight:600;line-height:1.75;color:var(--ink2)}
.ly-gap p b{display:inline;font:inherit;font-weight:700;color:var(--ink);margin:0}
@media screen and (max-width:760px){
 .ly-gap{grid-template-columns:9mm minmax(0,1fr);gap:0 2mm;padding:2.4mm 3mm}
}
"""
