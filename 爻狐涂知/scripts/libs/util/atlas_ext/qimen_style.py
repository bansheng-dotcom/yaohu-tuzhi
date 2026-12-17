# -*- coding: utf-8 -*-
"""奇门 v10 视觉（玄墨·宣纸·朱砂·鎏金 —— 奇门专属色系）。

设计取向（回应「不要用色块填，要给奇门自己设计颜色与版式」）：
- 奇门主色不照搬其他术法的橙/绿/蓝彩虹，改用四色：
  玄墨 #17181A（结构与正文）、宣纸 #FBF9F4 / #F7F4EC（底与块）、
  朱砂 #B63628（用神、凶、成立、强调）、鎏金 #A37B35（值符值使、首选、采用）、
  辅以石青 #3D5A6C（日干 / 吉 / 次选）做冷调平衡；
- 五行只做「小面积点色」：宫殿名前 1.8mm 五行色方点、五行字用 muted 五色，不铺大色块；
- 判词与印章改「空心朱印 / 实心朱印」两级，克制用红；
- 版式沿用 01~04 金标语法：.5pt 纸线 + 上下 1pt 墨线、3mm/5.6mm 外边距、
  .xl-cap 题头（鎏金竖线 + 宋体宽字距 + 灰细副标）、金标字号尺度；
- 关键三宫为三幅白底描边大席（左侧 2pt 角色色线 + 24pt 主字），不铺色块；
- 八方位为白底九宫 + 墨顶线 + 小五行色点，中宫纸底罗盘（去深蓝重块）；
- 八方五件套为 30mm 彩线栏目 + 发丝线行，去掉整卡彩底。

作用域：body[data-shufa="qimen"]，最后追加覆盖旧层。
"""

CSS_V6 = r"""
/* ===== 05 奇门 · v10：玄墨宣纸朱砂鎏金（仅奇门注入） ===== */
body[data-shufa="qimen"]{
 --qm-ink:#17181A;--qm-ink2:#3B3E42;--qm-muted:#787D82;--qm-faint:#A5A9AD;
 --qm-line:#E4E1D8;--qm-line2:#CFC9BB;--qm-paper:#FBF9F4;--qm-paper2:#F7F4EC;
 --qm-fox:#B63628;--qm-fox-deep:#9A2B20;--qm-fox-soft:#F8EFEB;--qm-fox-line:#E3C0B8;
 --qm-jade:#3D5A6C;--qm-jade-deep:#304958;--qm-jade-soft:#EEF2F4;--qm-jade-line:#C4D1D8;
 --qm-red:#B63628;--qm-red-deep:#9A2B20;--qm-red-soft:#F8EFEB;--qm-red-line:#E3C0B8;
 --qm-blue:#3D5A6C;--qm-blue-deep:#304958;--qm-blue-soft:#EEF2F4;--qm-blue-line:#C4D1D8;
 --qm-gold:#A37B35;--qm-gold-deep:#86642A;--qm-gold-soft:#F6F0E1;--qm-gold-line:#E1D2B0;
 --qm-cinnabar:#B63628;--qm-cinnabar-deep:#9A2B20;--qm-cinnabar-soft:#F8EFEB;--qm-cinnabar-line:#E3C0B8;
 --qm-stone:#3D5A6C;--qm-stone-deep:#304958;--qm-stone-soft:#EEF2F4;--qm-stone-line:#C4D1D8;
 --qm-neutral:#787D82;--qm-neutral-soft:#F3F2EE;--qm-neutral-line:#DDDAD1;
 --wx-mu-c:#4E7D5B;--wx-mu-s:#F4F8F5;--wx-mu-b:#CBDCCF;
 --wx-huo-c:#B33C2E;--wx-huo-s:#FAF2F0;--wx-huo-b:#E2C0BA;
 --wx-tu-c:#94703C;--wx-tu-s:#F8F4EC;--wx-tu-b:#E0D2B8;
 --wx-jin-c:#B0923F;--wx-jin-s:#F8F4E6;--wx-jin-b:#E4D5A8;
 --wx-shui-c:#33566B;--wx-shui-s:#F1F5F7;--wx-shui-b:#C3D2DA;
}

/* —— 图鉴框 —— */
body[data-shufa="qimen"] .qm-ju,
body[data-shufa="qimen"] .qm-routes,
body[data-shufa="qimen"] .qm-legend,
body[data-shufa="qimen"] .qm-palaces,
body[data-shufa="qimen"] .qm-layers,
body[data-shufa="qimen"] .qm-cross,
body[data-shufa="qimen"] .qm-judge,
body[data-shufa="qimen"] .qm-says,
body[data-shufa="qimen"] .qm-notes,
body[data-shufa="qimen"] .qm-timing,
body[data-shufa="qimen"] .qm-dirs,
body[data-shufa="qimen"] .qm-hours,
body[data-shufa="qimen"] .qm-stages,
body[data-shufa="qimen"] .qm-dirs8,
body[data-shufa="qimen"] .qm-map,
body[data-shufa="qimen"] .qm-vs,
body[data-shufa="qimen"] .qm-impact,
body[data-shufa="qimen"] .qm-l1,
body[data-shufa="qimen"] figure.pan-card.qm-pan{
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--qm-line2)!important;border-top:1pt solid var(--qm-ink)!important;
 border-bottom:1pt solid var(--qm-ink)!important;box-shadow:none!important;overflow:hidden!important}

/* —— 题头：鎏金竖线 + 宋体宽字距 + 灰细副标 —— */
body[data-shufa="qimen"] .qm-cap,
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-cap.qm-cap{
 position:relative!important;display:flex!important;align-items:flex-end!important;justify-content:space-between!important;
 gap:4mm!important;margin:0!important;padding:3mm 4.2mm 2.2mm!important;background:#fff!important;
 border-bottom:.5pt solid var(--qm-line)!important;text-align:left!important}
body[data-shufa="qimen"] .qm-cap::after{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-cap b{display:inline-flex!important;align-items:center!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--qm-ink)!important;line-height:1.28!important;
 padding-left:2.8mm!important;border-left:2.2pt solid var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-cap b::before{display:none!important;content:none!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-cap::before{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-cap span{font-family:var(--sans)!important;font-size:5.7pt!important;font-weight:600!important;
 letter-spacing:.08em!important;color:var(--qm-faint)!important;line-height:1.55!important;text-align:right!important}

/* ============================================================ 1.1 九宫盘图（式盘） */
body[data-shufa="qimen"] .qm-pan .palace-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;padding:0!important;background:var(--qm-line)!important;border:0!important}
body[data-shufa="qimen"] .qm-pan .palace{position:relative!important;display:flex!important;flex-direction:column!important;
 align-items:center!important;justify-content:flex-start!important;text-align:center!important;gap:.9mm!important;
 min-width:0!important;min-height:31mm!important;padding:4mm 2mm 3.2mm!important;background:#fff!important;border:0!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-pan .palace[class*="wx-"]{background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-pan .palace:nth-child(5){background:var(--qm-paper2)!important;box-shadow:inset 0 0 0 .6pt var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-pan .p-name{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:700!important;
 color:var(--qm-ink)!important;line-height:1.2!important;letter-spacing:.06em!important}
body[data-shufa="qimen"] .qm-pan .p-name::before{content:""!important;flex:0 0 auto!important;
 width:1.8mm!important;height:1.8mm!important;background:var(--wxc,var(--qm-line2))!important}
body[data-shufa="qimen"] .qm-pan .p-gate{font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:700!important;color:var(--qm-ink)!important;line-height:1.28!important}
body[data-shufa="qimen"] .qm-pan .p-star,body[data-shufa="qimen"] .qm-pan .p-god{
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 color:var(--qm-muted)!important;line-height:1.45!important;letter-spacing:.02em!important}
body[data-shufa="qimen"] .qm-pan .p-gan{gap:1.4mm!important;padding-top:1.2mm!important;justify-content:center!important}
body[data-shufa="qimen"] .qm-pan .p-gan b{font-size:11.6pt!important;font-weight:700!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-pan .p-gan em{color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-pan .p-gan i{font-size:8.6pt!important;font-weight:700!important;color:var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-pan .p-mark{display:inline-flex!important;align-self:center!important;
 padding:.15mm 1.4mm!important;border:.5pt solid var(--qm-cinnabar)!important;border-radius:0!important;
 color:var(--qm-cinnabar-deep)!important;background:#fff!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-pan .p-x{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-pan .pan-art{padding:4.4mm 4.4mm 3.6mm!important;font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.82!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-pan .pan-foot{display:flex!important;flex-wrap:wrap!important;gap:1.8mm 5mm!important;
 padding:2.4mm 4.2mm 2.8mm!important;background:var(--qm-paper)!important;border-top:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-pan .pan-foot span{position:relative!important;display:inline-flex!important;align-items:baseline!important;
 border:0!important;background:none!important;padding:0 0 0 2.4mm!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.7!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-pan .pan-foot span::before{content:""!important;position:absolute!important;left:0!important;top:1mm!important;
 width:1.3mm!important;height:1.3mm!important;background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-pan .pan-foot b{color:var(--qm-ink)!important}

/* —— 1.1 盘图读法 —— */
body[data-shufa="qimen"] .qm-legend{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0!important;padding:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-legend>.qm-cap{grid-column:1/-1!important;margin:0!important}
body[data-shufa="qimen"] .qm-lg{display:grid!important;grid-template-columns:20mm minmax(0,1fr)!important;
 gap:2.6mm!important;align-items:start!important;padding:3mm 4mm 3.2mm!important;background:#fff!important;
 border:0!important;border-top:.5pt solid var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-lg:first-of-type{border-top:0!important}
body[data-shufa="qimen"] .qm-lg-k{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--qm-gold-deep)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-lg-k::before{content:""!important;width:1.5mm!important;height:1.5mm!important;background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-lg-v{font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-lg-v b{color:var(--qm-ink)!important}

/* —— 1.2 九宫全量表 —— */
body[data-shufa="qimen"] .qm-palaces{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;padding:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-palaces>.qm-cap{grid-column:1/-1!important;margin:0!important}
body[data-shufa="qimen"] .qm-pal{position:relative!important;display:flex!important;flex-direction:column!important;
 min-width:0!important;min-height:42mm!important;padding:3.4mm 3.2mm 3mm!important;background:#fff!important;
 border:0!important;border-right:.5pt solid var(--qm-line)!important;border-bottom:.5pt solid var(--qm-line)!important;
 border-top:1.6pt solid var(--wxc,var(--qm-line2))!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-pal:nth-child(3n){border-right:0!important}
body[data-shufa="qimen"] .qm-pal-h{display:flex!important;align-items:baseline!important;gap:1.6mm!important;
 padding:0 0 1.6mm!important;margin:0 0 2mm!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-pal-h b{font-family:var(--serif)!important;font-size:12.8pt!important;
 font-weight:700!important;color:var(--qm-ink)!important;line-height:1.15!important;letter-spacing:.05em!important}
body[data-shufa="qimen"] .qm-pal-h span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 color:var(--wxc,var(--qm-gold-deep))!important;border:.5pt solid var(--wxb,var(--qm-line2))!important;
 background:var(--wxs,#fff)!important;padding:.1mm 1.4mm!important;border-radius:0!important;letter-spacing:.04em!important}
body[data-shufa="qimen"] .qm-pal-h::after{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-pal-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;padding:0!important;margin:0 0 2mm!important;background:var(--qm-line)!important;border:0!important;overflow:hidden!important}
body[data-shufa="qimen"] .qm-pal-grid div{display:flex!important;flex-direction:column!important;gap:.2mm!important;
 min-width:0!important;padding:1.4mm 1.2mm 1.2mm!important;background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-pal-grid i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-pal-grid b{font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:700!important;color:var(--qm-ink)!important;line-height:1.45!important;overflow-wrap:anywhere!important}
body[data-shufa="qimen"] .qm-pal-ke{margin:0!important;padding:1.4mm 0 0!important;border-top:.5pt dotted var(--qm-line2)!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-pal-ke i{display:inline-block!important;margin-right:1.4mm!important;padding:0 1.2mm!important;
 border:.5pt solid var(--qm-line2)!important;background:#fff!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.4pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-muted)!important;vertical-align:.2mm!important}
body[data-shufa="qimen"] .qm-pal-ke.bad{color:var(--qm-cinnabar-deep)!important}
body[data-shufa="qimen"] .qm-pal-ke.good{color:var(--qm-stone-deep)!important}
body[data-shufa="qimen"] .qm-pal-ke.bad i{color:var(--qm-cinnabar-deep)!important;border-color:var(--qm-cinnabar-line)!important;background:var(--qm-cinnabar-soft)!important}
body[data-shufa="qimen"] .qm-pal-ke.good i{color:var(--qm-stone-deep)!important;border-color:var(--qm-stone-line)!important;background:var(--qm-stone-soft)!important}
body[data-shufa="qimen"] .qm-pal-hai{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;align-items:center!important;margin-top:1.6mm!important}
body[data-shufa="qimen"] .qm-pal-hai>i:first-child{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-hai-chip{font-style:normal!important;font-family:var(--serif)!important;font-size:6.4pt!important;
 font-weight:700!important;line-height:1.5!important;padding:.1mm 1.4mm!important;border-radius:0!important;
 color:var(--qm-cinnabar-deep)!important;background:#fff!important;border:.5pt solid var(--qm-cinnabar-line)!important}

/* ============================================================ 1.1b 关键三宫（白底三席） */
body[data-shufa="qimen"] .qm-l1{background:#fff!important}
body[data-shufa="qimen"] .qm-l1.qm-l1--titled>.qm-cap{display:none!important}
body[data-shufa="qimen"] .qm-l1-legend{display:flex!important;flex-wrap:wrap!important;gap:1.6mm 4mm!important;
 padding:2.4mm 4mm 2.2mm!important;background:var(--qm-paper)!important;border-bottom:.5pt solid var(--qm-line)!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-l1-legend span{display:inline-flex!important;align-items:center!important;gap:1.3mm!important}
body[data-shufa="qimen"] .qm-l1-legend i{display:inline-block!important;width:2.2mm!important;height:2.2mm!important;border-radius:0!important}
body[data-shufa="qimen"] .qm-l1-legend .lg-yong i{background:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-l1-legend .lg-ri i{background:var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-l1-legend .lg-shi i{background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-l1-legend .lg-dim i{background:#fff!important;border:.5pt solid var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-l1-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:3mm!important;padding:3.6mm 4mm 3.4mm!important;background:#fff!important}
body[data-shufa="qimen"] .qm-l1-cell{--l1c:var(--qm-cinnabar);
 position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;text-align:center!important;gap:1mm!important;min-width:0!important;min-height:38mm!important;
 padding:3.4mm 3mm 3mm!important;background:#fff!important;border:.5pt solid var(--qm-line2)!important;box-shadow:none!important;overflow:hidden!important}
body[data-shufa="qimen"] .qm-l1-role{order:1!important;display:inline-block!important;padding:.7mm 2.4mm!important;
 border:.8pt solid var(--l1c)!important;background:#fff!important;color:var(--l1c)!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.1em!important;line-height:1.3!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-l1-cell header{order:2!important;display:flex!important;align-items:baseline!important;justify-content:center!important;gap:1.4mm!important}
body[data-shufa="qimen"] .qm-l1-cell header b{font-family:var(--serif)!important;font-size:28pt!important;
 font-weight:700!important;color:var(--qm-ink)!important;line-height:1.08!important;letter-spacing:.04em!important}
body[data-shufa="qimen"] .qm-l1-cell header span{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;
 display:inline!important;width:auto!important;height:auto!important;border:0!important;background:none!important;
 color:var(--wxc,var(--qm-muted))!important;line-height:1!important}
body[data-shufa="qimen"] .qm-l1-cell .ch-hero{order:3!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-l1-cell .ch-line{order:3!important;display:flex!important;align-items:baseline!important;justify-content:center!important;
 gap:1.4mm!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.6!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-l1-cell .ch-line i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-l1-mark{order:3!important;margin:0!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:600!important;color:var(--qm-ink2)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-l1-water{display:none!important}
body[data-shufa="qimen"] .qm-l1-cell.yong{--l1c:var(--qm-cinnabar);border-top:1.6pt solid var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-l1-cell.ri{--l1c:var(--qm-stone);border-top:1.6pt solid var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-l1-cell.shi{--l1c:var(--qm-gold);border-top:1.6pt solid var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-l1-cell.dim{display:none!important}
body[data-shufa="qimen"] .qm-l1-foot{display:none!important}

/* ============================================================ 1.3 局体牌 */
body[data-shufa="qimen"] .qm-ju-body{display:flex!important;flex-direction:column!important}
body[data-shufa="qimen"] .qm-ju-hero{display:flex!important;align-items:center!important;justify-content:space-between!important;
 gap:4mm!important;flex-wrap:wrap!important;padding:3.6mm 4mm 3.2mm!important;
 background:var(--qm-paper)!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-ju-titlewrap{display:flex!important;flex-direction:column!important;gap:1.2mm!important;min-width:0!important}
body[data-shufa="qimen"] .qm-ju-eyebrow{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--qm-gold-deep)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-ju-title{display:flex!important;align-items:center!important;gap:2.6mm!important;flex-wrap:wrap!important}
body[data-shufa="qimen"] .qm-ju-title b{font-family:var(--serif)!important;font-size:20pt!important;
 font-weight:700!important;color:var(--qm-ink)!important;letter-spacing:.05em!important;line-height:1.15!important}
body[data-shufa="qimen"] .qm-ju-title em{font-style:normal!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:700!important;color:#fff!important;letter-spacing:.08em!important;padding:1mm 2.4mm!important;
 border-radius:0!important;background:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-ju-gz{display:flex!important;align-items:stretch!important;gap:1.8mm!important}
body[data-shufa="qimen"] .qm-gz-p{--pc:var(--qm-stone);
 display:flex!important;flex-direction:column!important;align-items:center!important;gap:1mm!important;
 min-width:13.4mm!important;padding:2mm 1.6mm 1.8mm!important;background:#fff!important;
 border:.5pt solid var(--qm-line2)!important;border-top:2pt solid var(--pc)!important}
body[data-shufa="qimen"] .qm-gz-p:nth-child(1){--pc:var(--qm-stone)}
body[data-shufa="qimen"] .qm-gz-p:nth-child(2){--pc:var(--wx-mu-c)}
body[data-shufa="qimen"] .qm-gz-p:nth-child(3){--pc:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-gz-p:nth-child(4){--pc:var(--qm-gold)}
body[data-shufa="qimen"] .qm-gz-p i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--pc)!important;line-height:1.3!important}
body[data-shufa="qimen"] .qm-gz-chars{display:flex!important;flex-direction:column!important;align-items:center!important;gap:0!important}
body[data-shufa="qimen"] .qm-gz-chars b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.18!important}
body[data-shufa="qimen"] .qm-ju-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;padding:0!important;background:var(--qm-line)!important;border:0!important}
body[data-shufa="qimen"] .qm-jf{position:relative!important;display:flex!important;flex-direction:column!important;
 gap:1mm!important;min-width:0!important;padding:2.8mm 3.4mm 2.6mm!important;background:#fff!important;border:0!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-jf i{display:flex!important;align-items:center!important;gap:1.4mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--qm-gold-deep)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-jf i::before{content:""!important;flex:0 0 auto!important;width:1.4mm!important;height:1.4mm!important;background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-jf span{display:block!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.68!important;color:var(--qm-ink)!important;overflow-wrap:anywhere!important}
body[data-shufa="qimen"] .qm-jf.key{background:var(--qm-paper)!important;box-shadow:inset 1.8pt 0 0 var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-jf.void{background:var(--qm-paper)!important}

/* ============================================================ 1.3 四路用神 */
body[data-shufa="qimen"] .qm-routes{background:#fff!important}
body[data-shufa="qimen"] .qm-rtlanes{display:flex!important;flex-direction:column!important}
body[data-shufa="qimen"] .qm-rtlane{--lc:var(--qm-stone);
 display:grid!important;grid-template-columns:25mm minmax(0,1fr)!important;align-items:stretch!important;
 border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-rtlane:nth-child(1){--lc:var(--qm-stone)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(2){--lc:var(--qm-gold-deep)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(3){--lc:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(4){--lc:var(--qm-ink2)}
body[data-shufa="qimen"] .qm-rtlane:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-rtlane-h{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:.3mm!important;padding:3mm 1.8mm!important;background:var(--qm-paper)!important;
 border-right:.5pt solid var(--qm-line)!important;box-shadow:inset 2pt 0 0 var(--lc)!important}
body[data-shufa="qimen"] .qm-rtlane-h b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;color:var(--lc)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-rtlane-h i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;color:var(--lc)!important;letter-spacing:.12em!important;line-height:1!important}
body[data-shufa="qimen"] .qm-rtlane-h em{font-style:normal!important;margin-top:1.4mm!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;font-weight:700!important;color:var(--qm-ink2)!important;text-align:center!important;line-height:1.45!important}
body[data-shufa="qimen"] .qm-rtlane-b{display:flex!important;flex-direction:row!important;min-width:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-route{position:relative!important;flex:1 1 0!important;display:flex!important;flex-direction:column!important;
 gap:1.8mm!important;min-width:0!important;padding:3mm 3.6mm 2.8mm!important;background:#fff!important;
 border:0!important;border-right:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-route:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-route.alt,body[data-shufa="qimen"] .qm-route.void{background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-route header{display:none!important}
body[data-shufa="qimen"] .qm-route::before{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-route.alt::before{display:inline-block!important;content:"另一说"!important;align-self:flex-start!important;
 padding:0 1.4mm!important;border:.5pt solid var(--qm-line2)!important;background:#fff!important;
 color:var(--qm-muted)!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-route.void::before{display:inline-block!important;content:"缺参数"!important;align-self:flex-start!important;
 padding:0 1.4mm!important;border:.5pt solid var(--qm-line2)!important;background:#fff!important;
 color:var(--qm-faint)!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-route-core{display:flex!important;align-items:center!important;gap:2.2mm!important;margin:0!important}
body[data-shufa="qimen"] .qm-route-core b{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 min-width:15mm!important;height:11mm!important;padding:0 2mm!important;
 border:1pt solid var(--qm-ink)!important;border-radius:0!important;background:#fff!important;color:var(--qm-ink)!important;
 font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:700!important;
 line-height:1!important;letter-spacing:.04em!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-route.alt .qm-route-core b{border:.5pt dashed var(--qm-line2)!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-route-core em{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.9pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-route-wx{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:5.6mm!important;height:5.6mm!important;border-radius:50%!important;border:.5pt solid var(--wxb,var(--qm-line2))!important;
 background:#fff!important;color:var(--wxc,var(--qm-muted))!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;line-height:1!important}
body[data-shufa="qimen"] .qm-route-f{display:grid!important;grid-template-columns:9mm minmax(0,1fr)!important;
 gap:0 2mm!important;align-items:baseline!important;padding:1mm 0 1mm 2.4mm!important;background:transparent!important;
 border-left:1.6pt solid var(--qm-gold)!important;font-family:var(--serif)!important;font-size:8.4pt!important;line-height:1.6!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-route-f i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-route-f span{font-weight:700!important}
body[data-shufa="qimen"] .qm-route-st{margin:0!important;font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important;padding-left:2.4mm!important}
body[data-shufa="qimen"] .qm-route-st b{color:var(--qm-ink)!important}

/* ============================================================ 1.4 盘面影响总表 */
body[data-shufa="qimen"] .qm-impact{display:flex!important;flex-direction:column!important;background:#fff!important}
body[data-shufa="qimen"] .qm-impact .zwi-spectrum{display:flex!important;flex-direction:column!important;
 padding:3.4mm 4mm 3.2mm!important;background:var(--qm-paper)!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-iw-head{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;margin-bottom:2mm!important}
body[data-shufa="qimen"] .qm-iw-title{display:flex!important;flex-direction:column!important;gap:.6mm!important}
body[data-shufa="qimen"] .qm-iw-kicker{display:none!important}
body[data-shufa="qimen"] .qm-iw-title b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;letter-spacing:.06em!important;line-height:1.3!important}
body[data-shufa="qimen"] .qm-iw-total{display:flex!important;align-items:baseline!important;gap:1.2mm!important}
body[data-shufa="qimen"] .qm-iw-total b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;color:var(--qm-cinnabar)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-iw-total span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-iw-bar{display:flex!important;gap:.5pt!important;height:2.6mm!important;padding:0!important;background:var(--qm-line2)!important;border:0!important}
body[data-shufa="qimen"] .qm-iw-bar i{display:flex!important;align-items:center!important;justify-content:center!important;
 min-width:0!important;overflow:hidden!important;font-style:normal!important;border-radius:0!important}
body[data-shufa="qimen"] .qm-iw-bar i b,body[data-shufa="qimen"] .qm-iw-bar i em{display:none!important}
body[data-shufa="qimen"] .qm-iw-bar i.foxt{background:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-iw-bar i.jade{background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-iw-bar i.blue{background:var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-iw-bar i.mute{background:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-iw-legend{display:flex!important;flex-wrap:wrap!important;gap:1.4mm 4mm!important;margin-top:2mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-iw-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;padding:0!important;border:0!important;background:none!important}
body[data-shufa="qimen"] .qm-iw-legend i{display:inline-block!important;width:1.5mm!important;height:1.5mm!important;border-radius:0!important}
body[data-shufa="qimen"] .qm-iw-legend span.foxt i,body[data-shufa="qimen"] .qm-iw-legend i.foxt{background:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-iw-legend span.jade i,body[data-shufa="qimen"] .qm-iw-legend i.jade{background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-iw-legend span.blue i,body[data-shufa="qimen"] .qm-iw-legend i.blue{background:var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-iw-legend span.mute i,body[data-shufa="qimen"] .qm-iw-legend i.mute{background:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-iw-legend b{font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;color:var(--qm-ink)!important;margin-left:.3mm!important}
body[data-shufa="qimen"] .qm-impact .zwi-group{display:block!important;margin:0!important;padding:0!important}
body[data-shufa="qimen"] .qm-impact .zwi-group-h{display:flex!important;align-items:center!important;gap:2mm!important;
 padding:2.2mm 4mm 1.8mm!important;background:var(--qm-paper)!important;border-top:.5pt solid var(--qm-line)!important;
 border-bottom:.5pt solid var(--qm-line)!important;margin:0!important}
body[data-shufa="qimen"] .qm-impact .zwi-group:first-of-type .zwi-group-h{border-top:0!important}
body[data-shufa="qimen"] .qm-impact .zwi-group-h b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--qm-ink)!important;letter-spacing:.08em!important;line-height:1.3!important}
body[data-shufa="qimen"] .qm-impact .zwi-group-h b::before{content:""!important;width:1.6mm!important;height:1.6mm!important;background:var(--qm-cinnabar)!important;flex:0 0 auto!important}
body[data-shufa="qimen"] .qm-impact .zwi-group-h span{font-family:var(--sans)!important;font-size:6pt!important;font-weight:600!important;color:var(--qm-muted)!important;letter-spacing:.04em!important}
body[data-shufa="qimen"] .qm-impact .zwi-group-h em{margin-left:auto!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:600!important;color:var(--qm-faint)!important;letter-spacing:.02em!important}
body[data-shufa="qimen"] .qm-impact .zwi-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;
 padding:0!important;background:var(--qm-line)!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card{display:flex!important;flex-direction:column!important;gap:.7mm!important;
 flex:1 1 calc(50% - 1px)!important;min-width:calc(50% - 1px)!important;padding:2.8mm 3.6mm!important;
 border:0!important;background:#fff!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.foxt{box-shadow:inset 2pt 0 0 var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.jade{box-shadow:inset 2pt 0 0 var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.blue{box-shadow:inset 2pt 0 0 var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.mute{box-shadow:inset 2pt 0 0 var(--qm-faint)!important;background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card header{display:flex!important;align-items:center!important;gap:1.6mm!important;margin:0!important;padding:0!important;border:0!important}
body[data-shufa="qimen"] .qm-impact .zwi-no{display:none!important}
body[data-shufa="qimen"] .qm-impact .zwi-tag{margin-left:auto!important;padding:.25mm 1.6mm!important;border:.5pt solid var(--qm-line2)!important;border-radius:0!important;
 background:#fff!important;color:var(--qm-muted)!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;line-height:1.5!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-impact .zwi-tag::before{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.foxt .zwi-tag{background:var(--qm-cinnabar)!important;border-color:var(--qm-cinnabar)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.jade .zwi-tag{background:var(--qm-gold)!important;border-color:var(--qm-gold)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.blue .zwi-tag{background:var(--qm-stone)!important;border-color:var(--qm-stone)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.mute .zwi-tag{background:var(--qm-paper)!important;border-color:var(--qm-line2)!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card h5{margin:0!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.45!important}
body[data-shufa="qimen"] .qm-impact .zwi-val{display:block!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-impact .zwi-val b{color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-impact .zwi-desc{margin:.6mm 0 0!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.76!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-impact .zwi-desc::before{display:none!important;content:none!important}
body[data-shufa="qimen"] details.imp-more{margin:3mm 0 5.6mm!important;border:.5pt solid var(--qm-line2)!important;border-top:1pt solid var(--qm-ink)!important;border-bottom:1pt solid var(--qm-ink)!important;background:#fff!important;box-shadow:none!important}
body[data-shufa="qimen"] details.imp-more>summary{display:flex!important;align-items:center!important;gap:2mm!important;
 padding:2.6mm 4.2mm!important;background:var(--qm-paper)!important;border-bottom:.5pt solid var(--qm-line)!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;color:var(--qm-ink2)!important;cursor:pointer!important;list-style:none!important}
body[data-shufa="qimen"] details.imp-more>summary::-webkit-details-marker{display:none!important}
body[data-shufa="qimen"] details.imp-more>summary::before{content:"＋"!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:4.6mm!important;height:4.6mm!important;border:.5pt solid var(--qm-gold-deep)!important;border-radius:0!important;background:#fff!important;
 color:var(--qm-gold-deep)!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;line-height:1!important}
body[data-shufa="qimen"] details.imp-more[open]>summary::before{content:"－"!important}
body[data-shufa="qimen"] details.imp-more .qm-impact{border:0!important;margin:0!important;box-shadow:none!important;border-top:0!important}

/* ============================================================ 2.1 四类逐项判定 */
body[data-shufa="qimen"] .qm-judge{display:flex!important;flex-direction:column!important;background:#fff!important}
body[data-shufa="qimen"] .qm-judge-bar{display:flex!important;align-items:center!important;gap:3.6mm!important;flex-wrap:wrap!important;
 padding:2.6mm 4mm!important;background:#fff!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-jb-count{display:flex!important;align-items:baseline!important;gap:1.4mm!important}
body[data-shufa="qimen"] .qm-jb-count b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;color:var(--qm-cinnabar)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-jb-count .qm-jb-k{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-jb-count span{font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-jpips{display:flex!important;gap:1.8mm!important;align-items:center!important}
body[data-shufa="qimen"] .qm-jpips i{display:block!important;width:4.4mm!important;height:4.4mm!important;border-radius:50%!important;
 border:.6pt solid var(--qm-line2)!important;background:#fff!important;box-sizing:border-box!important}
body[data-shufa="qimen"] .qm-jpips i.hit{background:var(--qm-cinnabar)!important;border-color:var(--qm-cinnabar)!important;box-shadow:inset 0 0 0 .75mm var(--qm-cinnabar-soft)!important}
body[data-shufa="qimen"] .qm-judge-bar em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:600!important;letter-spacing:.02em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-jcards{display:block!important;padding:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-jcard{position:relative!important;display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;
 gap:0 3.4mm!important;align-items:start!important;min-width:0!important;padding:3mm 4mm!important;
 border:0!important;border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important;box-shadow:none!important;overflow:visible!important}
body[data-shufa="qimen"] .qm-jcard:nth-child(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-jcard:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-jc-rail{display:flex!important;flex-direction:column!important;align-items:flex-start!important;
 justify-content:flex-start!important;padding:.2mm 0 0!important;background:none!important;border:0!important}
body[data-shufa="qimen"] .qm-jc-k{display:none!important}
body[data-shufa="qimen"] .qm-jcard-stamp{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 margin:0!important;width:9.4mm!important;height:9.4mm!important;padding:0!important;
 border:.8pt solid var(--qm-ink2)!important;border-radius:0!important;background:#fff!important;color:var(--qm-ink2)!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;
 line-height:1.1!important;text-align:center!important;white-space:normal!important;box-sizing:border-box!important;
 transform:rotate(-2deg)!important}
body[data-shufa="qimen"] .qm-jcard.flag .qm-jcard-stamp{border-color:var(--qm-cinnabar)!important;background:var(--qm-cinnabar)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-jc-body{min-width:0!important;padding:0!important}
body[data-shufa="qimen"] .qm-jc-body header{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:.6mm 2.4mm!important;
 padding:0 0 1.2mm!important;margin:0 0 1.2mm!important;border-bottom:.5pt dotted var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-jc-body header b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-jc-note{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;color:var(--qm-muted)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-jcard-row{display:block!important;padding:1.4mm 0!important;border-bottom:.5pt dotted var(--qm-line2)!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-jcard-row:last-child{border-bottom:0!important;padding-bottom:0!important}
body[data-shufa="qimen"] .qm-jcard-row i{display:inline-block!important;margin:0 1.6mm 0 0!important;padding:0!important;
 border:0!important;background:none!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.06em!important;
 color:var(--qm-faint)!important;line-height:1.5!important;vertical-align:.15mm!important}
body[data-shufa="qimen"] .qm-jcard.flag .qm-jcard-row i{color:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-jcard-row b{color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-jcard::after,
body[data-shufa="qimen"] .qm-tm::before,
body[data-shufa="qimen"] .qm-tm::after{display:none!important;content:none!important}

/* ============================================================ 2.5 三说并列 */
body[data-shufa="qimen"] .qm-says{display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;background:#fff!important}
body[data-shufa="qimen"] .qm-says>.qm-cap,body[data-shufa="qimen"] .qm-says>.qm-says-bar{flex:0 0 100%!important;width:100%!important}
body[data-shufa="qimen"] .qm-says-bar{display:flex!important;align-items:center!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.4mm 4mm!important;background:var(--qm-paper)!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-says-bar span{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-says-bar span b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--qm-gold-deep)!important;margin-left:1mm!important}
body[data-shufa="qimen"] .qm-says-bar em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-say{flex:1 1 40%!important;display:grid!important;grid-template-columns:11mm minmax(0,1fr)!important;
 align-items:stretch!important;min-width:0!important;padding:0!important;background:#fff!important;border-right:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-say:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-says--many .qm-say{flex:1 1 100%!important;border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-says--many .qm-say:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-say.take{background:var(--qm-paper)!important;box-shadow:inset 2pt 0 0 var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-say.off{background:#fff!important}
body[data-shufa="qimen"] .qm-say-rail{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:space-between!important;gap:2.4mm!important;padding:3.4mm 0 3mm!important;
 background:var(--qm-paper)!important;border-right:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-rail{background:#F5F0E4!important;border-right-color:var(--qm-gold-line)!important}
body[data-shufa="qimen"] .qm-say-rail em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 font-weight:700!important;color:var(--qm-muted)!important;writing-mode:vertical-rl!important;letter-spacing:.16em!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-rail em{color:var(--qm-gold-deep)!important}
body[data-shufa="qimen"] .qm-say-rail span{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:6.4mm!important;min-height:11mm!important;padding:1mm 0!important;border:.5pt solid var(--qm-line2)!important;
 border-radius:0!important;background:#fff!important;color:var(--qm-muted)!important;
 font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;
 writing-mode:vertical-rl!important;letter-spacing:.04em!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-rail span{border-color:var(--qm-gold)!important;background:var(--qm-gold)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-say-body{display:flex!important;flex-direction:column!important;min-width:0!important;padding:3mm 3.8mm 2.8mm!important}
body[data-shufa="qimen"] .qm-say-h{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:0 0 1.4mm!important;margin:0 0 1.2mm!important;border-bottom:.5pt dotted var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-say-h b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-h b{color:var(--qm-gold-deep)!important}
body[data-shufa="qimen"] .qm-say.off .qm-say-h b{color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-say-stamp{margin-left:auto!important;flex:0 0 auto!important;padding:.2mm 1.8mm!important;
 border:.5pt solid var(--qm-line2)!important;border-radius:0!important;background:#fff!important;color:var(--qm-muted)!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.06em!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-stamp{border-color:var(--qm-gold)!important;background:var(--qm-gold)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-say-f{display:grid!important;grid-template-columns:15mm minmax(0,1fr)!important;gap:0 2.4mm!important;
 align-items:baseline!important;padding:1.4mm 0!important;border-bottom:.5pt dotted var(--qm-line2)!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-say-f:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-say-f i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-say-f b{color:var(--qm-ink)!important}

/* ============================================================ 竖看七层 */
body[data-shufa="qimen"] .qm-layers{display:flex!important;flex-direction:column!important;background:#fff!important}
body[data-shufa="qimen"] .qm-layer{--tone:var(--qm-gold);
 position:relative!important;display:grid!important;grid-template-columns:25mm minmax(0,1fr)!important;
 gap:0 3.4mm!important;align-items:start!important;min-width:0!important;padding:3mm 4mm 3mm 4.6mm!important;
 border:0!important;border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-layer:nth-of-type(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-layer:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-layer::before{content:""!important;position:absolute!important;left:0!important;top:3.4mm!important;bottom:3.4mm!important;width:2pt!important;background:var(--tone)!important}
body[data-shufa="qimen"] .qm-layer.tone-ji{--tone:var(--qm-stone)}
body[data-shufa="qimen"] .qm-layer.tone-xiong{--tone:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-layer.tone-mid{--tone:var(--qm-gold)}
body[data-shufa="qimen"] .qm-layer-k{display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important}
body[data-shufa="qimen"] .qm-layer-k .qm-lno{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;color:var(--tone)!important;line-height:1!important;letter-spacing:0!important}
body[data-shufa="qimen"] .qm-layer-k b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-layer-b{min-width:0!important}
body[data-shufa="qimen"] .qm-layer-b p{margin:0!important}
body[data-shufa="qimen"] .qm-lc{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 line-height:1.6!important;color:var(--qm-ink)!important;padding-bottom:1.2mm!important;margin-bottom:1.2mm!important;
 border-bottom:.5pt dotted var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-lj{display:block!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-lj i{display:inline-block!important;margin-right:1.6mm!important;padding:0!important;
 border:0!important;background:none!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important;line-height:1.5!important;vertical-align:.15mm!important}
body[data-shufa="qimen"] .qm-lj .qm-lv{display:inline-block!important;margin-right:1.6mm!important;padding:.1mm 1.6mm!important;
 border:.5pt solid currentColor!important;border-radius:0!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;line-height:1.5!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-lv.ji{color:var(--qm-stone-deep)!important;background:var(--qm-stone-soft)!important;border-color:var(--qm-stone-line)!important}
body[data-shufa="qimen"] .qm-lv.xiong{color:var(--qm-cinnabar-deep)!important;background:var(--qm-cinnabar-soft)!important;border-color:var(--qm-cinnabar-line)!important}
body[data-shufa="qimen"] .qm-lv.mid{color:var(--qm-gold-deep)!important;background:var(--qm-gold-soft)!important;border-color:var(--qm-gold-line)!important}
body[data-shufa="qimen"] .qm-lj b{color:var(--qm-ink)!important;font-weight:700!important}
body[data-shufa="qimen"] .qm-lr{margin-top:1.2mm!important;padding-left:2.4mm!important;border-left:1.6pt solid var(--qm-line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.7!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-lr i{display:inline-block!important;margin-right:1.4mm!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important}

/* ============================================================ 横看生克 */
body[data-shufa="qimen"] .qm-cross{background:#fff!important}
body[data-shufa="qimen"] .qm-xnet{position:relative!important;display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:3mm!important;padding:3.6mm 4mm 3mm!important;background:#fff!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-xnet::before{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-xnode{--tc:var(--qm-ink2);position:relative!important;z-index:1!important;display:flex!important;
 flex-direction:column!important;align-items:center!important;text-align:center!important;gap:1mm!important;min-width:0!important;
 padding:3mm 2.6mm 2.6mm!important;background:var(--qm-paper)!important;border:.5pt solid var(--qm-line2)!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-xnode.x-l{--tc:var(--qm-stone);box-shadow:inset 0 2pt 0 var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-xnode.x-c{--tc:var(--qm-cinnabar);box-shadow:inset 0 2pt 0 var(--qm-cinnabar)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-xnode.x-r{--tc:var(--qm-gold);box-shadow:inset 0 2pt 0 var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-xnode span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--tc)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-xnode b{font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.15!important;overflow-wrap:anywhere!important}
body[data-shufa="qimen"] .qm-xnode em{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:5.8mm!important;height:5.8mm!important;margin-top:.2mm!important;border-radius:50%!important;
 border:.5pt solid var(--wxb,var(--qm-line2))!important;background:#fff!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;
 color:var(--wxc,var(--qm-muted))!important;line-height:1!important}
body[data-shufa="qimen"] .qm-xseal{position:absolute!important;right:2.2mm!important;top:2.2mm!important;
 display:inline-flex!important;align-items:center!important;justify-content:center!important;min-width:5.8mm!important;height:5mm!important;
 padding:0 1.4mm!important;border:.6pt solid var(--qm-cinnabar)!important;border-radius:0!important;background:#fff!important;
 color:var(--qm-cinnabar)!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.04em!important;line-height:1!important}
body[data-shufa="qimen"] .qm-xcards{display:flex!important;flex-wrap:wrap!important;gap:1px!important;
 padding:0!important;background:var(--qm-line)!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-xcard{position:relative!important;display:flex!important;flex-direction:column!important;gap:1mm!important;
 flex:1 1 calc(50% - 1px)!important;min-width:calc(50% - 1px)!important;padding:2.8mm 3.6mm 3mm!important;
 background:#fff!important;border:0!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-xcard.qm-x5{flex:1 1 100%!important;min-width:100%!important}
body[data-shufa="qimen"] .qm-xcard header{display:block!important;padding:0!important;margin:0!important;border:0!important}
body[data-shufa="qimen"] .qm-xcard header b{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-muted)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-xrel{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:.8mm 2mm!important;padding:0!important;margin:0!important}
body[data-shufa="qimen"] .qm-xrel b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.2!important;letter-spacing:.03em!important}
body[data-shufa="qimen"] .qm-xrel.ji b{color:var(--qm-stone-deep)!important}
body[data-shufa="qimen"] .qm-xrel.xiong b{color:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-xrel em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-xpos{padding:1.2mm 0 0!important;border-top:.5pt dotted var(--qm-line2)!important;
 font-family:var(--serif)!important;font-size:7.2pt!important;line-height:1.65!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-xpos i{display:inline-block!important;margin-right:1.4mm!important;padding:0!important;
 border:0!important;background:none!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;color:var(--qm-faint)!important;letter-spacing:.04em!important;vertical-align:.15mm!important}
body[data-shufa="qimen"] .qm-xtxt{margin:0!important;font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.72!important;color:var(--qm-ink2)!important}

/* ============================================================ 应期四则 */
body[data-shufa="qimen"] .qm-timing{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-timing>.qm-cap,body[data-shufa="qimen"] .qm-timing>.qm-taxis{grid-column:1/-1!important}
body[data-shufa="qimen"] .qm-taxis{position:relative!important;padding:3.4mm 4mm 2.6mm!important;background:#fff!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-taxis-line{position:absolute!important;left:12.5%!important;right:12.5%!important;top:7mm!important;height:.5pt!important;background:var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-tmarks{position:relative!important;display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:2mm!important}
body[data-shufa="qimen"] .qm-tmarks i{display:flex!important;flex-direction:column!important;align-items:center!important;gap:1.4mm!important;font-style:normal!important;min-width:0!important}
body[data-shufa="qimen"] .qm-tmarks em{--mc:var(--qm-cinnabar);display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:7.4mm!important;height:7.4mm!important;border:1pt solid var(--mc)!important;border-radius:50%!important;
 background:var(--qm-paper)!important;color:var(--mc)!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:700!important;box-shadow:0 0 0 1.2mm #fff!important}
body[data-shufa="qimen"] .qm-tmarks i:nth-child(1) em{--mc:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-tmarks i:nth-child(2) em{--mc:var(--qm-stone)}
body[data-shufa="qimen"] .qm-tmarks i:nth-child(3) em{--mc:var(--qm-gold)}
body[data-shufa="qimen"] .qm-tmarks i:nth-child(4) em{--mc:var(--qm-ink2)}
body[data-shufa="qimen"] .qm-tmarks span{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;
 letter-spacing:.02em!important;color:var(--qm-ink2)!important;text-align:center!important;line-height:1.45!important}
body[data-shufa="qimen"] .qm-tm{--tmc:var(--qm-cinnabar);
 position:relative!important;display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3.4mm 3.2mm 3.2mm!important;border:0!important;border-right:.5pt solid var(--qm-line)!important;
 border-top:1.6pt solid var(--tmc)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-tm:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-tm.qm-tone1{--tmc:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-tm.qm-tone2{--tmc:var(--qm-stone)}
body[data-shufa="qimen"] .qm-tm.qm-tone3{--tmc:var(--qm-gold)}
body[data-shufa="qimen"] .qm-tm.qm-tone4{--tmc:var(--qm-ink2)}
body[data-shufa="qimen"] .qm-tm-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 align-self:flex-start!important;width:6.6mm!important;height:6.6mm!important;margin-bottom:1.6mm!important;
 border:.8pt solid var(--tmc)!important;border-radius:50%!important;background:#fff!important;color:var(--tmc)!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:700!important;line-height:1!important}
body[data-shufa="qimen"] .qm-tm>i{display:flex!important;align-items:center!important;gap:1.4mm!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.42!important;padding:0!important}
body[data-shufa="qimen"] .qm-tm>em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:600!important;letter-spacing:.01em!important;color:var(--qm-muted)!important;margin:1.2mm 0 1.6mm!important;line-height:1.65!important}
body[data-shufa="qimen"] .qm-tm>p{margin:0!important;padding-top:1.8mm!important;border-top:.5pt dotted var(--qm-line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.8!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-tm>p b{color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-date{display:inline-block!important;margin:0 .3mm!important;padding:.1mm 1.2mm!important;
 border:.5pt solid var(--qm-cinnabar-line)!important;border-radius:0!important;background:var(--qm-cinnabar-soft)!important;
 font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;color:var(--qm-cinnabar-deep)!important;
 white-space:nowrap!important;line-height:1.5!important}

/* ============================================================ 条文 / 要点 / 条件 / 补记 */
body[data-shufa="qimen"] .qm-notes{--qa:var(--qm-cinnabar);--qas:var(--qm-cinnabar-soft);--qal:var(--qm-cinnabar-line);background:#fff!important}
body[data-shufa="qimen"] .qm-notes--law{--qa:var(--qm-cinnabar);--qas:var(--qm-cinnabar-soft);--qal:var(--qm-cinnabar-line)}
body[data-shufa="qimen"] .qm-notes--cond{--qa:var(--qm-stone);--qas:var(--qm-stone-soft);--qal:var(--qm-stone-line)}
body[data-shufa="qimen"] .qm-notes--memo{--qa:var(--qm-gold-deep);--qas:var(--qm-gold-soft);--qal:var(--qm-gold-line)}
body[data-shufa="qimen"] .qm-notes--points{--qa:var(--qm-gold-deep);--qas:var(--qm-gold-soft);--qal:var(--qm-gold-line)}
body[data-shufa="qimen"] .qm-notes .qm-cap b{border-left-color:var(--qa)!important}
body[data-shufa="qimen"] .qm-note{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:start!important;padding:2.8mm 4mm!important;
 border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-notes .qm-note:nth-of-type(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-notes .qm-note:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-note-no{display:inline-block!important;width:auto!important;height:auto!important;margin:0!important;
 border:0!important;background:none!important;
 font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;color:var(--qa)!important;line-height:1.3!important}
body[data-shufa="qimen"] .qm-note-b{min-width:0!important}
body[data-shufa="qimen"] .qm-note-tag{display:inline-block!important;margin:0 1.8mm .5mm 0!important;padding:.1mm 1.5mm!important;
 border:.5pt solid var(--qal)!important;border-radius:0!important;background:var(--qas)!important;color:var(--qa)!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;line-height:1.5!important;vertical-align:.1mm!important}
body[data-shufa="qimen"] .qm-note-b>b{display:inline!important;font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:700!important;color:var(--qm-ink)!important;line-height:1.55!important;letter-spacing:.01em!important}
body[data-shufa="qimen"] .qm-note-b p{display:block!important;margin:.7mm 0 0!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-note-b p b{color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.pick{background:#FBF7EE!important;box-shadow:inset 2pt 0 0 var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.pick .qm-note-b>b{color:var(--qm-gold-deep)!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.keep{background:#F2F6F8!important;box-shadow:inset 2pt 0 0 var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.keep .qm-note-b>b{color:var(--qm-stone-deep)!important}

/* ============================================================ 事态进度三段 */
body[data-shufa="qimen"] .qm-stages{display:flex!important;flex-direction:column!important;background:#fff!important}
body[data-shufa="qimen"] .qm-stages-rail{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;padding:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-stage{--sc:var(--qm-stone);position:relative!important;display:flex!important;flex-direction:column!important;
 min-width:0!important;padding:0!important;background:#fff!important;border:0!important;
 border-right:.5pt solid var(--qm-line)!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-stage:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-stage.s0{--sc:var(--qm-stone)}
body[data-shufa="qimen"] .qm-stage.s1{--sc:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-stage.s2{--sc:var(--qm-gold)}
body[data-shufa="qimen"] .qm-stage::after{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-stage-rail{display:flex!important;flex-direction:row!important;align-items:center!important;
 justify-content:flex-start!important;gap:2.2mm!important;padding:3.2mm 3.8mm 2.4mm!important;
 background:#fff!important;border:0!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-stage-idx{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:6.4mm!important;height:6.4mm!important;border-radius:50%!important;border:.8pt solid var(--sc)!important;
 background:#fff!important;color:var(--sc)!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;line-height:1!important}
body[data-shufa="qimen"] .qm-stage-rail em{font-style:normal!important;font-family:var(--serif)!important;font-size:10.4pt!important;
 font-weight:700!important;color:var(--sc)!important;letter-spacing:.08em!important;writing-mode:horizontal-tb!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-stage-body{display:flex!important;flex-direction:column!important;gap:1.4mm!important;padding:3mm 3.8mm 3.4mm!important;min-width:0!important}
body[data-shufa="qimen"] .qm-stage-look{display:inline-block!important;align-self:flex-start!important;margin:0!important;
 padding:0!important;border:0!important;background:none!important;color:var(--qm-muted)!important;
 font-family:var(--serif)!important;font-size:6.6pt!important;font-weight:600!important;line-height:1.6!important}
body[data-shufa="qimen"] .qm-stage-body h4{margin:0!important;font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-stage-body p{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.8!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-stage-body p b{color:var(--qm-ink)!important}

/* ============================================================ 八方逐宫五件套 */
body[data-shufa="qimen"] .qm-dirs8{display:flex!important;flex-direction:column!important;gap:0!important;padding:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-dirs8>.qm-cap{margin:0!important}
body[data-shufa="qimen"] .qm-dir8{--rc:var(--qm-cinnabar);
 position:relative!important;display:grid!important;grid-template-columns:30mm minmax(0,1fr)!important;
 margin:0!important;padding:3.4mm 4mm 3.4mm 4.4mm!important;background:#fff!important;border:0!important;
 border-bottom:.5pt solid var(--qm-line)!important;box-shadow:none!important;overflow:visible!important}
body[data-shufa="qimen"] .qm-dir8:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-dir8.top{--rc:var(--qm-gold)}
body[data-shufa="qimen"] .qm-dir8.good{--rc:var(--qm-stone)}
body[data-shufa="qimen"] .qm-dir8.bad{--rc:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-d8-rail{display:flex!important;flex-direction:column!important;justify-content:flex-start!important;
 gap:.9mm!important;padding:0 0 0 2.8mm!important;background:none!important;border:0!important;
 border-left:2pt solid var(--rc)!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-d8-no{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;line-height:1!important;color:var(--rc)!important;opacity:1!important}
body[data-shufa="qimen"] .qm-d8-rail b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.35!important;letter-spacing:.02em!important}
body[data-shufa="qimen"] .qm-d8-rail em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.2pt!important;
 font-weight:600!important;line-height:1.6!important;color:var(--rc)!important}
body[data-shufa="qimen"] .qm-d8-body{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:2mm 3.6mm!important;align-content:start!important;min-width:0!important;padding:0!important;background:none!important}
body[data-shufa="qimen"] .qm-d8-conc{grid-column:1/-1!important;font-family:var(--serif)!important;font-size:9pt!important;
 font-weight:700!important;line-height:1.68!important;color:var(--qm-ink)!important;padding:0!important;background:none!important;border:0!important}
body[data-shufa="qimen"] .qm-d8-conc b{font:inherit!important;color:inherit!important}
body[data-shufa="qimen"] .qm-d8-row{display:block!important;min-width:0!important;padding:1.8mm 0 0!important;
 border:0!important;border-top:.5pt dotted var(--qm-line2)!important;background:none!important}
body[data-shufa="qimen"] .qm-d8-row i{display:table!important;margin:0 0 .8mm!important;padding:0!important;
 border:0!important;background:none!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-d8-row>div{font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-d8-row b{color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-d8-row.evidence{grid-column:1!important}
body[data-shufa="qimen"] .qm-d8-row.default{grid-column:2!important}
body[data-shufa="qimen"] .qm-d8-row.landing{grid-column:1/-1!important;padding:2mm 2.6mm!important;background:var(--qm-paper)!important;
 border:0!important;border-left:2pt solid var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-d8-row.landing i{color:var(--qm-gold-deep)!important}
body[data-shufa="qimen"] .qm-d8-row.counter{grid-column:1/-1!important;padding:2mm 2.6mm!important;background:#FBF5F3!important;
 border:0!important;border-left:2pt solid var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-d8-row.counter i{color:var(--qm-cinnabar)!important}

/* ============================================================ 八方方位倾向 */
body[data-shufa="qimen"] .qm-dirs{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;padding:0!important;background:var(--qm-line)!important}
body[data-shufa="qimen"] .qm-dirs>.qm-cap{grid-column:1/-1!important;margin:0!important}
body[data-shufa="qimen"] .qm-dir{position:relative!important;display:flex!important;flex-direction:column!important;min-width:0!important;
 min-height:37mm!important;padding:3.8mm 3.4mm 3mm!important;background:#fff!important;border:0!important;box-shadow:none!important;overflow:hidden!important}
body[data-shufa="qimen"] .qm-dir-pal{position:absolute!important;top:2.8mm!important;right:2.8mm!important;display:inline-flex!important;
 align-items:center!important;justify-content:center!important;width:5.4mm!important;height:5.4mm!important;border-radius:50%!important;
 border:.5pt solid var(--wxb,var(--qm-line2))!important;background:#fff!important;color:var(--wxc,var(--qm-muted))!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;line-height:1!important}
body[data-shufa="qimen"] .qm-dir-top{display:flex!important;align-items:baseline!important;gap:1.6mm!important;padding:0 6mm 1.4mm 0!important;margin:0!important;
 flex-wrap:nowrap!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-dir-name{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;
 color:var(--qm-ink)!important;line-height:1.2!important;letter-spacing:.03em!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-dir-name::before{content:""!important;display:inline-block!important;width:1.6mm!important;height:1.6mm!important;
 margin-right:1.4mm!important;background:var(--wxc,var(--qm-line2))!important;vertical-align:.2mm!important}
body[data-shufa="qimen"] .qm-dir-grade{margin-left:auto!important;padding:.15mm 1.4mm!important;border:.5pt solid var(--qm-line2)!important;border-radius:0!important;
 background:#fff!important;color:var(--qm-muted)!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:700!important;letter-spacing:.02em!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-dir.top .qm-dir-grade{background:var(--qm-gold)!important;border-color:var(--qm-gold)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-dir.good .qm-dir-grade{background:#fff!important;border-color:var(--qm-stone)!important;color:var(--qm-stone-deep)!important}
body[data-shufa="qimen"] .qm-dir.bad .qm-dir-grade{background:#fff!important;border-color:var(--qm-cinnabar-line)!important;color:var(--qm-cinnabar-deep)!important}
body[data-shufa="qimen"] .qm-dir-gong{padding:1.2mm 0!important;border-bottom:.5pt dotted var(--qm-line2)!important;white-space:nowrap!important;
 font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:700!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-dir-gong i{vertical-align:middle!important}
body[data-shufa="qimen"] .qm-dir-gong i,body[data-shufa="qimen"] .qm-dir-use i,body[data-shufa="qimen"] .qm-dir-why i{
 display:inline-block!important;margin-right:1.4mm!important;padding:0 1mm!important;border:.5pt solid var(--qm-line2)!important;
 background:#fff!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-faint)!important;line-height:1.5!important;vertical-align:.15mm!important}
body[data-shufa="qimen"] .qm-dir-use{margin:1.4mm 0 0!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:700!important;line-height:1.62!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-dir-why{margin:.8mm 0 0!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.68!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-dirc{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:1.2mm!important;min-height:37mm!important;padding:3mm 2.6mm!important;text-align:center!important;
 overflow:hidden!important;border:0!important;background:var(--qm-paper2)!important;color:var(--qm-ink)!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-dirc::before{content:""!important;position:absolute!important;inset:2mm!important;
 border:.5pt solid var(--qm-line2)!important;pointer-events:none!important}
body[data-shufa="qimen"] .qm-dc-rose{position:relative!important;display:grid!important;grid-template-columns:8mm 8mm 8mm!important;
 grid-template-rows:4.4mm 8mm 4.4mm!important;align-items:center!important;justify-items:center!important;gap:0!important}
body[data-shufa="qimen"] .qm-dc-r{font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;color:var(--qm-cinnabar)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-dc-top{grid-area:1/2!important}
body[data-shufa="qimen"] .qm-dc-left{grid-area:2/1!important}
body[data-shufa="qimen"] .qm-dc-right{grid-area:2/3!important}
body[data-shufa="qimen"] .qm-dc-bottom{grid-area:3/2!important}
body[data-shufa="qimen"] .qm-dc-core{grid-area:2/2!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:7mm!important;height:7mm!important;border:.8pt solid var(--qm-cinnabar)!important;border-radius:50%!important;
 background:#fff!important;color:var(--qm-cinnabar)!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;line-height:1!important}
body[data-shufa="qimen"] .qm-dirc b{position:relative!important;font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--qm-ink)!important;line-height:1.3!important}
body[data-shufa="qimen"] .qm-dirc em{position:relative!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.6pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-dc-legend{position:relative!important;display:flex!important;gap:2.4mm!important;flex-wrap:wrap!important;justify-content:center!important;margin-top:.2mm!important}
body[data-shufa="qimen"] .qm-dc-legend span{display:inline-flex!important;align-items:center!important;gap:1mm!important;
 font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-dc-legend i{display:inline-block!important;width:1.5mm!important;height:1.5mm!important}
body[data-shufa="qimen"] .qm-dc-legend b{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;margin-left:.2mm!important}
body[data-shufa="qimen"] .qm-dc-legend i.top{background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-dc-legend i.good{background:var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-dc-legend i.bad{background:var(--qm-cinnabar)!important}

/* ============================================================ 时段倾向 */
body[data-shufa="qimen"] .qm-hours{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-hours>.qm-cap,body[data-shufa="qimen"] .qm-hours>.qm-hours-bar{grid-column:1/-1!important}
body[data-shufa="qimen"] .qm-hours-bar{display:flex!important;align-items:center!important;gap:3mm!important;flex-wrap:wrap!important;
 padding:2.4mm 4mm!important;background:var(--qm-paper)!important;border-bottom:.5pt solid var(--qm-line)!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-hours-bar span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
 padding:0 2mm 0 0!important;border:0!important;border-right:.5pt solid var(--qm-line2)!important;border-radius:0!important;background:none!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-hours-bar span:last-of-type{border-right:0!important}
body[data-shufa="qimen"] .qm-hb-pip{display:inline-block!important;width:2.2mm!important;height:2.2mm!important;border:0!important;border-radius:0!important;flex:0 0 auto!important}
body[data-shufa="qimen"] .qm-hb-pip.top{background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-hb-pip.good{background:var(--qm-stone)!important}
body[data-shufa="qimen"] .qm-hb-pip.bad{background:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-hours-bar span:first-child{color:var(--qm-gold-deep)!important}
body[data-shufa="qimen"] .qm-hours-bar span:nth-child(2){color:var(--qm-stone-deep)!important}
body[data-shufa="qimen"] .qm-hours-bar span:nth-child(3){color:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-hours-bar em{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:600!important;letter-spacing:.02em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-hour{--hc:var(--qm-ink2);
 position:relative!important;display:flex!important;flex-direction:column!important;gap:1.6mm!important;min-width:0!important;
 padding:3.4mm 3.8mm 3.2mm!important;border:0!important;border-right:.5pt solid var(--qm-line)!important;
 border-bottom:.5pt solid var(--qm-line)!important;border-top:1.6pt solid var(--hc)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-hour:nth-of-type(2n){border-right:0!important}
body[data-shufa="qimen"] .qm-hour:last-of-type{grid-column:1/-1!important;border-right:0!important;border-bottom:0!important}
body[data-shufa="qimen"] .qm-hour.top{--hc:var(--qm-gold);background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-hour.good{--hc:var(--qm-stone)}
body[data-shufa="qimen"] .qm-hour.bad{--hc:var(--qm-cinnabar)}
body[data-shufa="qimen"] .qm-hour-h{display:flex!important;flex-direction:row!important;align-items:center!important;gap:2mm!important;padding:0!important;border:0!important}
body[data-shufa="qimen"] .qm-hour-h b{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:9.4mm!important;height:9.4mm!important;flex:0 0 auto!important;border:.8pt solid var(--hc)!important;border-radius:0!important;
 background:#fff!important;color:var(--hc)!important;font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;line-height:1!important}
body[data-shufa="qimen"] .qm-hour.top .qm-hour-h b{background:var(--hc)!important;border-color:var(--hc)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-hour.good .qm-hour-h b{background:#fff!important;border-color:var(--hc)!important;color:var(--hc)!important}
body[data-shufa="qimen"] .qm-hour.bad .qm-hour-h b{background:#fff!important;border-color:var(--hc)!important;color:var(--hc)!important}
body[data-shufa="qimen"] .qm-hour-h em{margin:0!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;font-weight:700!important;line-height:1.5!important;text-align:left!important;color:var(--hc)!important}
body[data-shufa="qimen"] .qm-hour-time{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.42!important}
body[data-shufa="qimen"] .qm-hour-tags{display:flex!important;flex-wrap:wrap!important;gap:1mm 1.4mm!important;padding:0!important;border:0!important}
body[data-shufa="qimen"] .qm-hour-tags span{display:inline-block!important;padding:.1mm 1.4mm!important;border:.5pt solid var(--qm-line2)!important;
 border-radius:0!important;background:#fff!important;font-family:var(--serif)!important;font-size:6.6pt!important;font-weight:600!important;color:var(--qm-ink2)!important;line-height:1.55!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-hour-map{font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;
 line-height:1.65!important;color:var(--qm-muted)!important;padding:1.2mm 0 0!important;border-top:.5pt dotted var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-hour-map i{display:inline-block!important;margin-right:1.4mm!important;padding:0!important;
 border:0!important;background:none!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.6pt!important;font-weight:700!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-hour-judge{margin:auto 0 0!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.75!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-hour-judge b{color:var(--qm-ink)!important}

/* ============================================================ 原文映照 */
body[data-shufa="qimen"] .qm-map{background:#fff!important}
body[data-shufa="qimen"] .qm-map-list{display:flex!important;flex-direction:column!important;gap:2mm!important;padding:3mm 4mm 3.4mm!important;background:#fff!important}
body[data-shufa="qimen"] .qm-map-row{display:grid!important;grid-template-columns:minmax(0,1fr) 12mm minmax(0,1.2fr)!important;
 align-items:stretch!important;margin:0!important;background:#fff!important;border:.5pt solid var(--qm-line2)!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-map-feat{display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important;padding:2.8mm 3.4mm!important}
body[data-shufa="qimen"] .qm-map-feat span,body[data-shufa="qimen"] .qm-map-quote span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-map-feat span::before{content:""!important;width:1.4mm!important;height:1.4mm!important;background:var(--qm-gold)!important}
body[data-shufa="qimen"] .qm-map-quote span::before{content:""!important;width:1.4mm!important;height:1.4mm!important;background:var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-map-feat p{margin:0!important;font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.76!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-map-mid{display:flex!important;align-items:center!important;justify-content:center!important;
 background:var(--qm-paper)!important;border-left:.5pt dotted var(--qm-line2)!important;border-right:.5pt dotted var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-map-mid i{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:6mm!important;min-height:12mm!important;padding:.6mm 0!important;border:.6pt solid var(--qm-gold)!important;border-radius:0!important;
 background:#fff!important;font-style:normal!important;font-family:var(--serif)!important;font-size:6.4pt!important;font-weight:700!important;
 color:var(--qm-gold-deep)!important;writing-mode:vertical-rl!important;letter-spacing:.12em!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-map-quote{position:relative!important;display:flex!important;flex-direction:column!important;gap:1mm!important;
 min-width:0!important;padding:2.8mm 3.4mm 2.6mm 3.6mm!important;background:var(--qm-paper)!important;overflow:hidden!important}
body[data-shufa="qimen"] .qm-map-quote::after{content:"“"!important;position:absolute!important;right:2mm!important;bottom:-2mm!important;
 font-family:var(--serif)!important;font-size:28pt!important;font-weight:700!important;color:rgba(182,54,40,.08)!important;line-height:1!important;pointer-events:none!important}
body[data-shufa="qimen"] .qm-map-quote blockquote{position:relative!important;z-index:1!important;margin:0!important;padding:0 0 0 2.6mm!important;
 border:0!important;border-left:1.6pt solid var(--qm-cinnabar-line)!important;background:none!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-map-quote cite{position:relative!important;z-index:1!important;margin-top:auto!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;color:var(--qm-muted)!important;text-align:right!important}

/* ============================================================ 吉凶因素汇总 */
body[data-shufa="qimen"] .qm-vs{display:flex!important;flex-direction:column!important;gap:2.4mm!important;
 padding:3mm 4mm 3.4mm!important;background:#fff!important}
body[data-shufa="qimen"] .qm-vs>.qm-cap{margin:-3mm -4mm 0!important}
body[data-shufa="qimen"] .qm-vs-h{display:none!important}
body[data-shufa="qimen"] .qm-vs-row{display:grid!important;grid-template-columns:23mm minmax(0,1fr) minmax(0,1fr)!important;
 gap:2.6mm!important;align-items:stretch!important;min-width:0!important;padding:0!important;border:0!important;background:transparent!important}
body[data-shufa="qimen"] .qm-vs-row>i{position:relative!important;display:flex!important;flex-direction:column!important;
 align-items:center!important;justify-content:center!important;gap:.8mm!important;padding:2.4mm 1.6mm!important;
 background:var(--qm-paper)!important;border:.5pt solid var(--qm-line2)!important;border-left:2pt solid var(--qm-gold)!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 color:var(--qm-ink)!important;text-align:center!important;line-height:1.35!important}
body[data-shufa="qimen"] .qm-vs-row>i::before{content:"维度"!important;font-family:var(--sans)!important;font-size:5.4pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--qm-faint)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-vs-a,body[data-shufa="qimen"] .qm-vs-b{display:block!important;min-width:0!important;
 padding:2.6mm 3mm!important;border:.5pt solid var(--qm-line2)!important;border-radius:0!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.78!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-vs-a{background:var(--qm-stone-soft)!important;border-color:var(--qm-stone-line)!important}
body[data-shufa="qimen"] .qm-vs-b{background:var(--qm-cinnabar-soft)!important;border-color:var(--qm-cinnabar-line)!important}
body[data-shufa="qimen"] .qm-vs-a::before,body[data-shufa="qimen"] .qm-vs-b::before{display:table!important;width:auto!important;
 margin:0 0 1mm!important;padding:.1mm 1.6mm!important;border:0!important;border-radius:0!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.06em!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-vs-a::before{content:"有利面"!important;background:var(--qm-stone)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-vs-b::before{content:"不利面"!important;background:var(--qm-cinnabar)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-vs-a b,body[data-shufa="qimen"] .qm-vs-b b{color:var(--qm-ink)!important}

/* ============================================================ 覆盖旧版残留布局 */
body[data-shufa="qimen"] .qm-routes{display:block!important;grid-template-columns:none!important}
body[data-shufa="qimen"] .qm-cross{display:block!important;grid-template-columns:none!important}
body[data-shufa="qimen"] .qm-ju-grid>.qm-jf,
body[data-shufa="qimen"] .qm-ju-grid>.qm-jf:last-child:nth-child(odd){grid-column:auto!important;border:0!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-ju-grid>.qm-jf:nth-last-child(2){border-bottom:0!important}
body[data-shufa="qimen"] .qm-ju-grid>.qm-jf.key{box-shadow:inset 1.8pt 0 0 var(--qm-cinnabar)!important}
body[data-shufa="qimen"] .qm-impact .zwi-tag::before{display:none!important;content:none!important}

/* =====================================================================
   v10.1 主品牌色对齐（狐橙/青玉/朱砂/石青）+ 版式精修
   —— 保留 v10 的白纸无大色块结构，全部回到主体 4.0 色系
   ===================================================================== */
body[data-shufa="qimen"]{
 --qm-ink:#151515;--qm-ink2:#3E403E;--qm-muted:#767B77;--qm-faint:#A6ABA5;
 --qm-line:#E5E7E3;--qm-line2:#D3D7D1;--qm-paper:#FCFBF8;--qm-paper2:#F7F5EF;
 --qm-fox:#F06A22;--qm-fox-deep:#C84E12;--qm-fox-soft:#FFF1E8;--qm-fox-line:#F8C9A8;
 --qm-jade:#2B9B7C;--qm-jade-deep:#1E7A60;--qm-jade-soft:#EAF7F1;--qm-jade-line:#A9DFCE;
 --qm-red:#D64030;--qm-red-deep:#B33022;--qm-red-soft:#FBEAE7;--qm-red-line:#F0BDB6;
 --qm-blue:#2F5F9E;--qm-blue-deep:#254C83;--qm-blue-soft:#EAF1FB;--qm-blue-line:#BED0EA;
 --qm-gold:#C84E12;--qm-gold-deep:#B34410;--qm-gold-soft:#FFF1E8;--qm-gold-line:#F8C9A8;
 --qm-cinnabar:#D64030;--qm-cinnabar-deep:#B33022;--qm-cinnabar-soft:#FBEAE7;--qm-cinnabar-line:#F0BDB6;
 --qm-stone:#2F5F9E;--qm-stone-deep:#254C83;--qm-stone-soft:#EAF1FB;--qm-stone-line:#BED0EA;
}
body[data-shufa="qimen"] .qm-cap b{border-left-color:var(--qm-fox-deep)!important}

/* 1.1 九宫盘：加双线式盘外框与内边距 */
body[data-shufa="qimen"] .qm-pan .palace-grid{margin:2.6mm 3.6mm 2.2mm!important;border:.8pt solid var(--qm-ink)!important;border-radius:0!important}
body[data-shufa="qimen"] .qm-pan .palace{min-height:32mm!important;padding:4.4mm 2mm 3.4mm!important;background:#fff!important}
body[data-shufa="qimen"] .qm-pan .palace[class*="wx-"]{background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-pan .palace:nth-child(5){background:var(--qm-paper2)!important;box-shadow:inset 0 0 0 .6pt var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-pan .p-name{font-size:13.2pt!important}
body[data-shufa="qimen"] .qm-pan .p-gate{font-size:11pt!important}

/* 关键三宫：主品牌色角色线（用神狐橙 / 日干石青 / 时干青玉） */
body[data-shufa="qimen"] .qm-l1-legend .lg-yong i{background:var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-l1-legend .lg-ri i{background:var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-l1-legend .lg-shi i{background:var(--qm-jade)!important}
body[data-shufa="qimen"] .qm-l1-cell{--l1c:var(--qm-fox-deep)}
body[data-shufa="qimen"] .qm-l1-cell.yong{--l1c:var(--qm-fox-deep);border-top-color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-l1-cell.ri{--l1c:var(--qm-blue);border-top-color:var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-l1-cell.shi{--l1c:var(--qm-jade-deep);border-top-color:var(--qm-jade-deep)!important}

/* 四路用神：改为四栏并列对照（金标五列/三列同构） */
body[data-shufa="qimen"] .qm-rtlanes{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;align-items:stretch!important}
body[data-shufa="qimen"] .qm-rtlane{display:flex!important;flex-direction:column!important;min-width:0!important;
 border-bottom:0!important;border-right:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-rtlane:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-rtlane-h{flex-direction:row!important;flex-wrap:wrap!important;align-items:baseline!important;
 justify-content:flex-start!important;gap:1mm 2mm!important;padding:2.8mm 3mm 2.2mm!important;
 background:var(--qm-paper)!important;border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-rtlane-h b{font-size:16pt!important}
body[data-shufa="qimen"] .qm-rtlane-h em{margin-top:0!important;margin-left:auto!important;font-size:7.2pt!important;text-align:right!important}
body[data-shufa="qimen"] .qm-rtlane:nth-child(1){--lc:var(--qm-fox-deep)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(2){--lc:var(--qm-jade-deep)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(3){--lc:var(--qm-blue)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(4){--lc:var(--qm-ink2)}
body[data-shufa="qimen"] .qm-rtlane-b{flex-direction:column!important;flex:1!important}
body[data-shufa="qimen"] .qm-route{flex:1 1 auto!important;border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important;
 gap:1.6mm!important;padding:3mm 2.8mm 2.8mm!important}
body[data-shufa="qimen"] .qm-route:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-route-core{gap:1.8mm!important}
body[data-shufa="qimen"] .qm-route-core b{flex:1 1 auto!important;min-width:0!important;width:auto!important;height:12.4mm!important;font-size:14.6pt!important}
body[data-shufa="qimen"] .qm-route-core em{display:none!important}
body[data-shufa="qimen"] .qm-route-f{grid-template-columns:9mm minmax(0,1fr)!important;padding-left:2mm!important;font-size:8.2pt!important}
body[data-shufa="qimen"] .qm-route-st{font-size:8pt!important;padding-left:2mm!important}

/* 盘面影响总表：主色标签/分段条 */
body[data-shufa="qimen"] .qm-iw-bar i.foxt{background:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-iw-bar i.jade{background:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-iw-bar i.blue{background:var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-iw-legend span.foxt i,body[data-shufa="qimen"] .qm-iw-legend i.foxt{background:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-iw-legend span.jade i,body[data-shufa="qimen"] .qm-iw-legend i.jade{background:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-iw-legend span.blue i,body[data-shufa="qimen"] .qm-iw-legend i.blue{background:var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.foxt{box-shadow:inset 2pt 0 0 var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.jade{box-shadow:inset 2pt 0 0 var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.blue{box-shadow:inset 2pt 0 0 var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.foxt .zwi-tag{background:var(--qm-fox-deep)!important;border-color:var(--qm-fox-deep)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.jade .zwi-tag{background:var(--qm-jade-deep)!important;border-color:var(--qm-jade-deep)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-impact .zwi-card.blue .zwi-tag{background:var(--qm-blue)!important;border-color:var(--qm-blue)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-impact .zwi-card{padding:3.2mm 3.8mm!important}
body[data-shufa="qimen"] .qm-impact .zwi-card h5{font-size:10.8pt!important}

/* 三说并列：采用 = 狐橙 */
body[data-shufa="qimen"] .qm-says-bar span b{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-say.take{background:var(--qm-paper)!important;box-shadow:inset 2pt 0 0 var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-rail{background:#FDF8F4!important;border-right-color:var(--qm-fox-line)!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-rail em{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-rail span{border-color:var(--qm-fox)!important;background:var(--qm-fox)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-h b{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-say.take .qm-say-stamp{border-color:var(--qm-fox)!important;background:var(--qm-fox)!important;color:#fff!important}

/* 七层：吉青玉 / 凶朱砂 / 中石青 */
body[data-shufa="qimen"] .qm-layer.tone-ji{--tone:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-layer.tone-xiong{--tone:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-layer.tone-mid{--tone:var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-lv.ji{color:var(--qm-jade-deep)!important;background:var(--qm-jade-soft)!important;border-color:var(--qm-jade-line)!important}
body[data-shufa="qimen"] .qm-lv.xiong{color:var(--qm-red-deep)!important;background:var(--qm-red-soft)!important;border-color:var(--qm-red-line)!important}
body[data-shufa="qimen"] .qm-lv.mid{color:var(--qm-blue-deep)!important;background:var(--qm-blue-soft)!important;border-color:var(--qm-blue-line)!important}

/* 横看生克：节点狐橙/石青/青玉 + 空心朱印 */
body[data-shufa="qimen"] .qm-xnode.x-l{--tc:var(--qm-blue);box-shadow:inset 0 2pt 0 var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-xnode.x-c{--tc:var(--qm-fox-deep);box-shadow:inset 0 2pt 0 var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-xnode.x-r{--tc:var(--qm-jade-deep);box-shadow:inset 0 2pt 0 var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-xseal{border-color:var(--qm-fox-deep)!important;color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-xrel.ji b{color:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-xrel.xiong b{color:var(--qm-red)!important}

/* 应期四则：同色系狐橙/石青/青玉/墨灰 */
body[data-shufa="qimen"] .qm-tmarks i:nth-child(1) em{--mc:var(--qm-fox-deep)}
body[data-shufa="qimen"] .qm-tmarks i:nth-child(2) em{--mc:var(--qm-blue)}
body[data-shufa="qimen"] .qm-tmarks i:nth-child(3) em{--mc:var(--qm-jade-deep)}
body[data-shufa="qimen"] .qm-tmarks i:nth-child(4) em{--mc:var(--qm-ink2)}
body[data-shufa="qimen"] .qm-tm.qm-tone1{--tmc:var(--qm-fox-deep)}
body[data-shufa="qimen"] .qm-tm.qm-tone2{--tmc:var(--qm-blue)}
body[data-shufa="qimen"] .qm-tm.qm-tone3{--tmc:var(--qm-jade-deep)}
body[data-shufa="qimen"] .qm-tm.qm-tone4{--tmc:var(--qm-ink2)}
body[data-shufa="qimen"] .qm-date{border-color:var(--qm-fox-line)!important;background:var(--qm-fox-soft)!important;color:var(--qm-fox-deep)!important}

/* 条文/要点/条件/补记：主品牌色 + 放大留白 */
body[data-shufa="qimen"] .qm-notes{--qa:var(--qm-fox-deep);--qas:var(--qm-fox-soft);--qal:var(--qm-fox-line)}
body[data-shufa="qimen"] .qm-notes--law{--qa:var(--qm-red-deep);--qas:var(--qm-red-soft);--qal:var(--qm-red-line)}
body[data-shufa="qimen"] .qm-notes--cond{--qa:var(--qm-jade-deep);--qas:var(--qm-jade-soft);--qal:var(--qm-jade-line)}
body[data-shufa="qimen"] .qm-notes--memo{--qa:var(--qm-blue);--qas:var(--qm-blue-soft);--qal:var(--qm-blue-line)}
body[data-shufa="qimen"] .qm-notes--points{--qa:var(--qm-fox-deep);--qas:var(--qm-fox-soft);--qal:var(--qm-fox-line)}
body[data-shufa="qimen"] .qm-note{padding:3.4mm 4mm!important;grid-template-columns:11mm minmax(0,1fr)!important;gap:0 3.2mm!important}
body[data-shufa="qimen"] .qm-note-no{font-size:13pt!important}
body[data-shufa="qimen"] .qm-note-b>b{font-size:10.4pt!important}
body[data-shufa="qimen"] .qm-note-b p{font-size:8.6pt!important;line-height:1.82!important;margin-top:1mm!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.pick{background:#FDF8F4!important;box-shadow:inset 2pt 0 0 var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.pick .qm-note-b>b{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.keep{background:#F4FBF8!important;box-shadow:inset 2pt 0 0 var(--qm-jade)!important}
body[data-shufa="qimen"] .qm-notes--points .qm-note.keep .qm-note-b>b{color:var(--qm-jade-deep)!important}

/* 事态三段：石青/狐橙/青玉 */
body[data-shufa="qimen"] .qm-stage.s0{--sc:var(--qm-blue)}
body[data-shufa="qimen"] .qm-stage.s1{--sc:var(--qm-fox-deep)}
body[data-shufa="qimen"] .qm-stage.s2{--sc:var(--qm-jade-deep)}
body[data-shufa="qimen"] .qm-stage-rail em{font-size:11pt!important}
body[data-shufa="qimen"] .qm-stage-body p{font-size:8.6pt!important;line-height:1.85!important}
body[data-shufa="qimen"] .qm-stage-body{padding:3.4mm 4mm 3.8mm!important}

/* 八方逐宫五件套：留白放大 + 隔行暖纸 */
body[data-shufa="qimen"] .qm-dir8{grid-template-columns:32mm minmax(0,1fr)!important;padding:4mm 4.4mm 4mm 4.8mm!important}
body[data-shufa="qimen"] .qm-dir8:nth-child(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-dir8.top{--rc:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-dir8.good{--rc:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-dir8.bad{--rc:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-d8-no{font-size:15pt!important}
body[data-shufa="qimen"] .qm-d8-rail b{font-size:11.4pt!important}
body[data-shufa="qimen"] .qm-d8-conc{font-size:9.6pt!important;line-height:1.72!important}
body[data-shufa="qimen"] .qm-d8-row{padding-top:2.2mm!important}
body[data-shufa="qimen"] .qm-d8-row>div{font-size:8.4pt!important;line-height:1.82!important}
body[data-shufa="qimen"] .qm-d8-row.landing{border-left-color:var(--qm-fox-deep)!important;background:#FDF8F4!important}
body[data-shufa="qimen"] .qm-d8-row.landing i{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-d8-row.counter{background:#FDF6F4!important;border-left-color:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-d8-row.counter i{color:var(--qm-red-deep)!important}

/* 八方方位：添档位细顶线 + 放大方位字 */
body[data-shufa="qimen"] .qm-dir{--gc:var(--qm-line2);min-height:42mm!important;padding:4.2mm 3.6mm 3.4mm!important;
 box-shadow:inset 0 1.4pt 0 var(--gc)!important}
body[data-shufa="qimen"] .qm-dir.top{--gc:var(--qm-fox-deep)}
body[data-shufa="qimen"] .qm-dir.good{--gc:var(--qm-jade-deep)}
body[data-shufa="qimen"] .qm-dir.bad{--gc:var(--qm-red-line)}
body[data-shufa="qimen"] .qm-dir-name{font-size:18pt!important}
body[data-shufa="qimen"] .qm-dir.top .qm-dir-grade{background:var(--qm-fox-deep)!important;border-color:var(--qm-fox-deep)!important;color:#fff!important}
body[data-shufa="qimen"] .qm-dir.good .qm-dir-grade{background:var(--qm-jade-soft)!important;border-color:var(--qm-jade-deep)!important;color:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-dir.bad .qm-dir-grade{background:#fff!important;border-color:var(--qm-red-line)!important;color:var(--qm-red-deep)!important}
body[data-shufa="qimen"] .qm-dirc{min-height:42mm!important}
body[data-shufa="qimen"] .qm-dc-r{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-dc-core{border-color:var(--qm-fox-deep)!important;color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-dc-legend i.top{background:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-dc-legend i.good{background:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-dc-legend i.bad{background:var(--qm-red)!important}

/* 时段倾向：推荐狐橙 / 可用青玉 / 禁避朱砂 + 放大 */
body[data-shufa="qimen"] .qm-hours-bar span:first-child{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-hours-bar span:nth-child(2){color:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-hours-bar span:nth-child(3){color:var(--qm-red-deep)!important}
body[data-shufa="qimen"] .qm-hb-pip.top{background:var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-hb-pip.good{background:var(--qm-jade)!important}
body[data-shufa="qimen"] .qm-hb-pip.bad{background:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-hour{padding:3.8mm 4.2mm 3.6mm!important}
body[data-shufa="qimen"] .qm-hour.top{--hc:var(--qm-fox-deep);background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-hour.good{--hc:var(--qm-jade-deep)}
body[data-shufa="qimen"] .qm-hour.bad{--hc:var(--qm-red)}
body[data-shufa="qimen"] .qm-hour-h b{width:10.4mm!important;height:10.4mm!important;font-size:15pt!important}
body[data-shufa="qimen"] .qm-hour-time{font-size:10.6pt!important}
body[data-shufa="qimen"] .qm-hour-judge{font-size:8.4pt!important}

/* 原文映照：改编辑式分栏行（去卡片框堆叠） */
body[data-shufa="qimen"] .qm-map-list{gap:0!important;padding:0!important}
body[data-shufa="qimen"] .qm-map-row{border:0!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-map-row:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-map-feat,body[data-shufa="qimen"] .qm-map-quote{padding:3.2mm 4mm!important}
body[data-shufa="qimen"] .qm-map-feat span::before{background:var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-map-mid{background:var(--qm-paper)!important;border-left:.5pt solid var(--qm-line)!important;border-right:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-map-mid i{border-color:var(--qm-fox-deep)!important;color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-map-quote span::before{background:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-map-quote blockquote{border-left-color:var(--qm-red-line)!important}

/* 吉凶因素：石青/朱砂（极浅底 + 细线） */
body[data-shufa="qimen"] .qm-vs-a{background:#F3F9F6!important;border-color:var(--qm-jade-line)!important}
body[data-shufa="qimen"] .qm-vs-b{background:#FDF6F4!important;border-color:var(--qm-red-line)!important}
body[data-shufa="qimen"] .qm-vs-a::before{background:var(--qm-jade)!important}
body[data-shufa="qimen"] .qm-vs-b::before{background:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-vs-row>i{border-left-color:var(--qm-fox-deep)!important}

/* =====================================================================
   v10.2 结构重排：式盘大字 / 三宫淡彩 / 生克墨心 / 时段时刻表 / 细节放大
   ===================================================================== */
/* 九宫盘：宫名拆分为 宫字+五行点 与 大字门名（吉橙/凶红/平墨） */
body[data-shufa="qimen"] .qm-pan .palace{min-height:34mm!important;padding:4.6mm 2mm 3.6mm!important}
body[data-shufa="qimen"] .qm-pan .p-name{display:flex!important;flex-direction:column!important;align-items:center!important;
 gap:.7mm!important;font-size:inherit!important;color:inherit!important;letter-spacing:0!important;line-height:1!important}
body[data-shufa="qimen"] .qm-pan .p-name::before{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-pan .p-name .p-pal{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;
 letter-spacing:.14em!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-pan .p-name .p-pal::before{content:""!important;width:1.8mm!important;height:1.8mm!important;background:var(--wxc,var(--qm-line2))!important}
body[data-shufa="qimen"] .qm-pan .p-name .p-gate{font-family:var(--serif)!important;font-size:15.4pt!important;font-weight:700!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-pan .palace.gate-ji .p-gate{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-pan .palace.gate-xiong .p-gate{color:var(--qm-red-deep)!important}
body[data-shufa="qimen"] .qm-pan .palace.gate-mid .p-gate{color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-pan .p-star,body[data-shufa="qimen"] .qm-pan .p-god{font-size:6.8pt!important}
body[data-shufa="qimen"] .qm-pan .p-gan b{font-size:12.8pt!important}
body[data-shufa="qimen"] .qm-pan .p-gan i{font-size:9.4pt!important}

/* 关键三宫：淡彩三席（青玉/石青/狐橙），宫字 32pt 墨色，空心宫职签 */
body[data-shufa="qimen"] .qm-l1-cell{min-height:40mm!important;background:#fff!important}
body[data-shufa="qimen"] .qm-l1-cell.yong{--l1c:var(--qm-fox-deep);background:linear-gradient(180deg,#FFF2E7 0,#fff 74%)!important;
 border-color:var(--qm-fox-line)!important;border-top:2.4pt solid var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-l1-cell.ri{--l1c:var(--qm-blue);background:linear-gradient(180deg,#EEF4FC 0,#fff 74%)!important;
 border-color:var(--qm-blue-line)!important;border-top:2.4pt solid var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-l1-cell.shi{--l1c:var(--qm-jade-deep);background:linear-gradient(180deg,#EDF9F5 0,#fff 74%)!important;
 border-color:var(--qm-jade-line)!important;border-top:2.4pt solid var(--qm-jade)!important}
body[data-shufa="qimen"] .qm-l1-cell header b{font-size:32pt!important}
body[data-shufa="qimen"] .qm-l1-role{background:#fff!important;font-size:7pt!important}

/* 四路用神：去位占位方章后不留空卡 */
body[data-shufa="qimen"] .qm-route.na .qm-route-f{margin-top:.4mm!important}

/* 横看生克：用神节点墨底反白，形成视觉焦点 */
body[data-shufa="qimen"] .qm-xnode.x-c{background:#1B1B1B!important;border-color:#1B1B1B!important;border-top:0!important}
body[data-shufa="qimen"] .qm-xnode.x-c span{color:#FFB085!important}
body[data-shufa="qimen"] .qm-xnode.x-c b{color:#FFF9F4!important}
body[data-shufa="qimen"] .qm-xnode.x-c em{background:#2C2A28!important;border-color:#5A544C!important;color:#FFD8BF!important}
body[data-shufa="qimen"] .qm-xnode.x-c .qm-xseal{border-color:#FFB085!important;color:#FFB085!important;background:#1B1B1B!important}
body[data-shufa="qimen"] .qm-xnode.x-l b,body[data-shufa="qimen"] .qm-xnode.x-r b{font-size:20pt!important}

/* 事态三段：节点放大 + 淡纸题头 */
body[data-shufa="qimen"] .qm-stage-rail{padding:3.6mm 3.8mm 2.8mm!important;background:var(--qm-paper)!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-stage-idx{width:8mm!important;height:8mm!important;font-size:8.6pt!important;background:#fff!important}
body[data-shufa="qimen"] .qm-stage-rail em{font-size:12.6pt!important}
body[data-shufa="qimen"] .qm-stage-body{padding:3.6mm 4mm 4.2mm!important}
body[data-shufa="qimen"] .qm-stage-body p{font-size:8.8pt!important;line-height:1.85!important}

/* 应期四则：放大节点与正文 */
body[data-shufa="qimen"] .qm-tmarks em{width:8.6mm!important;height:8.6mm!important;font-size:9.4pt!important}
body[data-shufa="qimen"] .qm-taxis{padding:3.8mm 4mm 3.2mm!important}
body[data-shufa="qimen"] .qm-tm{padding:4.2mm 3.8mm 4mm!important}
body[data-shufa="qimen"] .qm-tm-seal{width:7.4mm!important;height:7.4mm!important;font-size:8.4pt!important}
body[data-shufa="qimen"] .qm-tm>p{font-size:8.6pt!important;line-height:1.86!important}
body[data-shufa="qimen"] .qm-date{font-size:7.4pt!important;padding:.15mm 1.4mm!important}

/* 方位倾向：罗盘放大 */
body[data-shufa="qimen"] .qm-dir{gap:.6mm!important}
body[data-shufa="qimen"] .qm-dir-use{font-size:8.4pt!important}
body[data-shufa="qimen"] .qm-dir-why{font-size:7.8pt!important;line-height:1.72!important}
body[data-shufa="qimen"] .qm-dirc b{font-size:10.6pt!important}
body[data-shufa="qimen"] .qm-dc-rose{grid-template-columns:9.4mm 9.4mm 9.4mm!important;grid-template-rows:5.2mm 9.4mm 5.2mm!important}
body[data-shufa="qimen"] .qm-dc-core{width:8.2mm!important;height:8.2mm!important;font-size:7.6pt!important}
body[data-shufa="qimen"] .qm-dc-r{font-size:7.6pt!important}

/* 时段倾向：改横向时刻表行（左等级章 / 中时间+标签 / 右宫位+判语） */
body[data-shufa="qimen"] .qm-hours{display:flex!important;flex-direction:column!important}
body[data-shufa="qimen"] .qm-hours>.qm-cap,body[data-shufa="qimen"] .qm-hours>.qm-hours-bar{width:100%!important}
body[data-shufa="qimen"] .qm-hour{display:grid!important;grid-template-columns:17mm minmax(0,1.08fr) minmax(0,1.35fr)!important;
 grid-template-areas:"h time map" "h tags judge"!important;gap:.8mm 4mm!important;align-items:start!important;
 padding:4.2mm 4.4mm!important;border:0!important;border-bottom:.5pt solid var(--qm-line)!important;border-top:0!important;
 border-radius:0!important;background:#fff!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-hour.top{background:var(--qm-paper)!important;box-shadow:inset 2.4pt 0 0 var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-hour.good{box-shadow:inset 2.4pt 0 0 var(--qm-jade)!important}
body[data-shufa="qimen"] .qm-hour.bad{box-shadow:inset 2.4pt 0 0 var(--qm-red)!important}
body[data-shufa="qimen"] .qm-hour:last-of-type{border-bottom:0!important}
body[data-shufa="qimen"] .qm-hour-h{grid-area:h!important;display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:flex-start!important;gap:1.2mm!important;align-self:stretch!important;padding:0!important}
body[data-shufa="qimen"] .qm-hour-h b{width:12mm!important;height:12mm!important;font-size:17pt!important;border-width:1pt!important}
body[data-shufa="qimen"] .qm-hour-h em{font-size:7.4pt!important;text-align:center!important}
body[data-shufa="qimen"] .qm-hour-time{grid-area:time!important;font-size:11.4pt!important;line-height:1.35!important}
body[data-shufa="qimen"] .qm-hour-tags{grid-area:tags!important;margin-top:.6mm!important}
body[data-shufa="qimen"] .qm-hour-map{grid-area:map!important;border-top:0!important;padding:0!important;font-size:8pt!important}
body[data-shufa="qimen"] .qm-hour-judge{grid-area:judge!important;margin:1mm 0 0!important;font-size:8.8pt!important;line-height:1.78!important}

/* 原文映照 / 吉凶因素：放大阅读字号 */
body[data-shufa="qimen"] .qm-map-feat,body[data-shufa="qimen"] .qm-map-quote{padding:3.6mm 4.2mm!important}
body[data-shufa="qimen"] .qm-map-feat span,body[data-shufa="qimen"] .qm-map-quote span{font-size:6.2pt!important}
body[data-shufa="qimen"] .qm-map-feat p,body[data-shufa="qimen"] .qm-map-quote blockquote{font-size:8.8pt!important;line-height:1.82!important}
body[data-shufa="qimen"] .qm-vs-row>i{font-size:10pt!important}
body[data-shufa="qimen"] .qm-vs-a,body[data-shufa="qimen"] .qm-vs-b{font-size:8.8pt!important;padding:3mm 3.4mm!important;line-height:1.82!important}

/* ============================================================ 响应式 */
@media screen and (max-width:980px){
 body[data-shufa="qimen"] .qm-ju-hero{gap:2.6mm!important}
 body[data-shufa="qimen"] .qm-ju-title b{font-size:17pt!important}
 body[data-shufa="qimen"] .qm-ju-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body[data-shufa="qimen"] .qm-xnet{gap:2.4mm!important}
 body[data-shufa="qimen"] .qm-xcard{flex-basis:100%!important;min-width:100%!important}
 body[data-shufa="qimen"] .qm-stages-rail{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-stage{border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-dir8{grid-template-columns:26mm minmax(0,1fr)!important}
}
@media screen and (max-width:760px){
 body[data-shufa="qimen"] .qm-rtlane{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-rtlane-h{flex-direction:row!important;gap:2mm!important;border-right:0!important;
  border-bottom:.5pt solid var(--qm-line2)!important;box-shadow:inset 2pt 0 0 var(--lc)!important}
 body[data-shufa="qimen"] .qm-rtlane-h em{margin-top:0!important;margin-left:1mm!important}
 body[data-shufa="qimen"] .qm-rtlane-b{flex-direction:column!important}
 body[data-shufa="qimen"] .qm-route{border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-say{flex:1 1 100%!important;border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-xnet{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-timing{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body[data-shufa="qimen"] .qm-taxis-line{display:none!important}
 body[data-shufa="qimen"] .qm-tmarks{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:2.4mm!important}
 body[data-shufa="qimen"] .qm-tm{border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-jcard{grid-template-columns:10mm minmax(0,1fr)!important;gap:0 2.4mm!important;padding:2.6mm 3.4mm!important}
 body[data-shufa="qimen"] .qm-jcard-stamp{width:8.4mm!important;height:8.4mm!important;font-size:7.6pt!important}
 body[data-shufa="qimen"] .qm-dirs{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-hours{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-hour{grid-column:auto!important;border-right:0!important}
 body[data-shufa="qimen"] .qm-dir8{grid-template-columns:1fr!important;gap:2mm!important;padding:3mm 3.6mm!important}
 body[data-shufa="qimen"] .qm-d8-rail{flex-direction:row!important;align-items:baseline!important;flex-wrap:wrap!important;gap:.8mm 2.6mm!important;
  border-left:0!important;border-bottom:2pt solid var(--rc)!important;padding:0 0 1.4mm!important}
 body[data-shufa="qimen"] .qm-d8-body{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-d8-row.evidence,body[data-shufa="qimen"] .qm-d8-row.default{grid-column:1/-1!important}
 body[data-shufa="qimen"] .qm-layer{grid-template-columns:1fr!important;gap:1.2mm!important}
 body[data-shufa="qimen"] .qm-layer-k{flex-direction:row!important;align-items:baseline!important;gap:2mm!important}
 body[data-shufa="qimen"] .qm-layer-k .qm-lno{font-size:14pt!important}
 body[data-shufa="qimen"] .qm-vs-row{grid-template-columns:1fr!important;gap:2mm!important}
 body[data-shufa="qimen"] .qm-vs-row>i{flex-direction:row!important;justify-content:flex-start!important}
 body[data-shufa="qimen"] .qm-map-row{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-map-mid{display:none!important}
 body[data-shufa="qimen"] .qm-legend{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-palaces{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-pal{border-right:0!important}
 body[data-shufa="qimen"] .qm-impact .zwi-card{flex-basis:100%!important;min-width:100%!important}
 body[data-shufa="qimen"] .qm-l1-grid{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-ju-title b{font-size:16pt!important}
 body[data-shufa="qimen"] .qm-ju-gz{gap:1.4mm!important}
 body[data-shufa="qimen"] .qm-gz-p{min-width:0!important;flex:1 1 0!important}
}
@media screen and (max-width:980px){
 body[data-shufa="qimen"] .qm-rtlanes{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body[data-shufa="qimen"] .qm-rtlane:nth-child(2n){border-right:0!important}
 body[data-shufa="qimen"] .qm-rtlane:nth-child(-n+2){border-bottom:.5pt solid var(--qm-line)!important}
}
@media screen and (max-width:760px){
 body[data-shufa="qimen"] .qm-rtlanes{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-rtlane{border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-rtlane-h{flex-direction:row!important;border-bottom:.5pt solid var(--qm-line)!important;box-shadow:none!important}
 body[data-shufa="qimen"] .qm-rtlane-h em{margin-left:auto!important}
 body[data-shufa="qimen"] .qm-hour{grid-template-columns:15mm minmax(0,1fr)!important;
  grid-template-areas:"h time" "h tags" "h map" "h judge"!important;gap:.6mm 3mm!important}
 body[data-shufa="qimen"] .qm-l1-cell header b{font-size:26pt!important}
}

/* =====================================================================
   v11 全组件去圆形化 + 版式重排（最后覆盖全部旧规则与媒体查询）
   ===================================================================== */
/* —— 0. 全局去圆形：方印 / 刻度 / 方章 —— */
body[data-shufa="qimen"] .qm-tmarks em,
body[data-shufa="qimen"] .qm-tm-seal,
body[data-shufa="qimen"] .qm-stage-idx,
body[data-shufa="qimen"] .qm-route-wx,
body[data-shufa="qimen"] .qm-dc-core,
body[data-shufa="qimen"] .qm-jpips i{border-radius:0!important}
body[data-shufa="qimen"] .qm-xnode em{width:auto!important;height:5.2mm!important;padding:0 1.8mm!important;border-radius:0!important;font-size:7.2pt!important}
body[data-shufa="qimen"] .qm-jpips{gap:1.4mm!important}
body[data-shufa="qimen"] .qm-jpips i{width:3mm!important;height:8mm!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-jpips i.hit{background:var(--qm-red)!important;border-color:var(--qm-red)!important}

/* —— 1.1 奇门九宫盘：左式盘 / 右「盘眼」提要栏 —— */
body[data-shufa="qimen"] figure.pan-card.qm-pan{display:grid!important;grid-template-columns:minmax(0,1fr) 46mm!important;
 grid-template-areas:"cap cap" "grid side"!important;align-items:stretch!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-cap{grid-area:cap!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .palace-grid{grid-area:grid!important;margin:2.6mm 2.8mm 2.8mm 3.4mm!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-art{grid-column:1/-1!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot{grid-area:side!important;display:flex!important;flex-direction:column!important;
 gap:0!important;padding:0!important;background:var(--qm-paper)!important;border-top:0!important;
 border-left:.5pt solid var(--qm-line2)!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot::before{content:"盘眼 · 关键提要"!important;display:block!important;
 padding:3.4mm 4mm 2.4mm!important;border-bottom:.5pt solid var(--qm-line)!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;letter-spacing:.12em!important;
 color:var(--qm-ink)!important;background:#fff!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span{display:flex!important;align-items:center!important;
 padding:2.4mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--qm-line)!important;
 font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;line-height:1.72!important;
 color:var(--qm-muted)!important;background:#fff!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span::before{display:none!important;content:none!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:nth-child(-n+2){order:9!important;font-size:6.4pt!important;
 color:var(--qm-faint)!important;padding-top:1.8mm!important;padding-bottom:1.8mm!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:nth-child(3){order:1!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:nth-child(4){order:2!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:nth-child(5){order:3!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:nth-child(3),
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:nth-child(4),
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:nth-child(5){flex:1 1 0!important;font-size:8.4pt!important;
 color:var(--qm-ink2)!important;background:var(--qm-paper)!important;padding:3mm 4mm!important;line-height:1.8!important}
body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot span:last-child{border-bottom:0!important}

/* —— 1.1b 关键三宫：左 3×3 落宫图 / 右三张宫卡 / 底部生克关系条 —— */
body[data-shufa="qimen"] .qm-l1-body{display:grid!important;grid-template-columns:minmax(0,1.12fr) minmax(0,1fr)!important;
 gap:4mm!important;align-items:stretch!important;padding:3.6mm 4mm 3.4mm!important}
body[data-shufa="qimen"] .qm-l1-map{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--qm-line)!important;border:.6pt solid var(--qm-line2)!important;overflow:hidden!important}
body[data-shufa="qimen"] .qm-l1-mcell{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:.4mm!important;min-height:17mm!important;padding:1.6mm .6mm!important;
 background:#fff!important;text-align:center!important}
body[data-shufa="qimen"] .qm-l1-mcell.dim{background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-l1-mcell.dim b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-l1-mcell header{display:flex!important;align-items:baseline!important;justify-content:center!important;gap:1mm!important}
body[data-shufa="qimen"] .qm-l1-mcell header b{font-family:var(--serif)!important;font-size:15.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.1!important}
body[data-shufa="qimen"] .qm-l1-mcell header span{font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;color:var(--wxc,var(--qm-muted))!important}
body[data-shufa="qimen"] .qm-l1-mcell em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.02em!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-l1-mcell.yong{background:#FFF5EC!important;box-shadow:inset 0 0 0 .8pt var(--qm-fox-line)!important}
body[data-shufa="qimen"] .qm-l1-mcell.ri{background:#F1F6FD!important;box-shadow:inset 0 0 0 .8pt var(--qm-blue-line)!important}
body[data-shufa="qimen"] .qm-l1-mcell.shi{background:#EFFAF6!important;box-shadow:inset 0 0 0 .8pt var(--qm-jade-line)!important}
body[data-shufa="qimen"] .qm-l1-mcell.yong em{color:var(--qm-fox-deep)!important}
body[data-shufa="qimen"] .qm-l1-mcell.ri em{color:var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-l1-mcell.shi em{color:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-l1-side{display:flex!important;flex-direction:column!important;gap:2.4mm!important;justify-content:stretch!important}
body[data-shufa="qimen"] .qm-l1-card{--cc:var(--qm-fox);flex:1 1 0!important;display:grid!important;
 grid-template-columns:21mm minmax(0,1fr)!important;align-items:center!important;gap:3mm!important;
 padding:2.6mm 3mm!important;background:#fff!important;border:.5pt solid var(--qm-line2)!important;
 border-left:2.6pt solid var(--cc)!important}
body[data-shufa="qimen"] .qm-l1-card.yong{--cc:var(--qm-fox)}
body[data-shufa="qimen"] .qm-l1-card.ri{--cc:var(--qm-blue)}
body[data-shufa="qimen"] .qm-l1-card.shi{--cc:var(--qm-jade)}
body[data-shufa="qimen"] .qm-l1-ck{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.4mm!important}
body[data-shufa="qimen"] .qm-l1-ck b{font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-l1-ck span{font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;color:var(--wxc,var(--qm-muted))!important;line-height:1!important}
body[data-shufa="qimen"] .qm-l1-cb{min-width:0!important}
body[data-shufa="qimen"] .qm-l1-cb em{display:inline-block!important;margin-bottom:.8mm!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--cc)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-l1-sub,body[data-shufa="qimen"] .qm-l1-mark{margin:0!important;font-family:var(--serif)!important;
 font-size:8.6pt!important;font-weight:600!important;line-height:1.56!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-l1-rel{display:flex!important;flex-wrap:wrap!important;background:var(--qm-paper)!important;
 border-top:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-l1-rel span{flex:1 1 30%!important;display:flex!important;align-items:center!important;justify-content:center!important;
 gap:1mm!important;padding:2.6mm 3mm!important;border-right:.5pt solid var(--qm-line)!important;
 font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;color:var(--qm-ink2)!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-l1-rel span:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-l1-rel b{font-weight:700!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-l1-rel i{font-style:normal!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:700!important;padding:0 1.4mm!important}
body[data-shufa="qimen"] .qm-l1-rel .sheng i{color:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-l1-rel .ke i{color:var(--qm-red-deep)!important}
body[data-shufa="qimen"] .qm-l1-rel .shou i{color:var(--qm-blue-deep)!important}
body[data-shufa="qimen"] .qm-l1-rel .bi i{color:var(--qm-gold-deep)!important}

/* —— 1.3 四路用神：回横栏（自适应填满，无空列） —— */
body[data-shufa="qimen"] .qm-rtlanes{display:flex!important;flex-direction:column!important;gap:0!important}
body[data-shufa="qimen"] .qm-rtlane{display:grid!important;grid-template-columns:28mm minmax(0,1fr)!important;
 align-items:stretch!important;min-width:0!important;border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-rtlane:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-rtlane:nth-child(1){--lc:var(--qm-fox-deep)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(2){--lc:var(--qm-jade-deep)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(3){--lc:var(--qm-blue)}
body[data-shufa="qimen"] .qm-rtlane:nth-child(4){--lc:var(--qm-ink2)}
body[data-shufa="qimen"] .qm-rtlane-h{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:.4mm!important;padding:3.4mm 2mm!important;background:var(--qm-paper)!important;
 border-right:.5pt solid var(--qm-line)!important;border-bottom:0!important;
 box-shadow:inset 2.4pt 0 0 var(--lc)!important}
body[data-shufa="qimen"] .qm-rtlane-h b{font-size:18pt!important}
body[data-shufa="qimen"] .qm-rtlane-h em{margin:1mm 0 0 0!important;font-size:8.4pt!important;text-align:center!important}
body[data-shufa="qimen"] .qm-rtlane-b{display:flex!important;flex-direction:row!important;flex:1!important;min-width:0!important}
body[data-shufa="qimen"] .qm-route{flex:1 1 0!important;border-right:.5pt solid var(--qm-line)!important;
 border-bottom:0!important;gap:1.8mm!important;padding:3.8mm 4.2mm 3.6mm!important}
body[data-shufa="qimen"] .qm-route:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-route-core{gap:2.4mm!important}
body[data-shufa="qimen"] .qm-route-core b{flex:0 0 auto!important;width:auto!important;min-width:21mm!important;height:14mm!important;
 font-size:18pt!important;padding:0 2.6mm!important}
body[data-shufa="qimen"] .qm-route-core em{display:inline!important;font-size:6.6pt!important}
body[data-shufa="qimen"] .qm-route-f{grid-template-columns:10mm minmax(0,1fr)!important;font-size:8.8pt!important;padding:1.2mm 0 1.2mm 2.6mm!important}
body[data-shufa="qimen"] .qm-route-st{font-size:8.6pt!important;line-height:1.82!important;padding-left:2.6mm!important}
body[data-shufa="qimen"] .qm-route.na .qm-route-f{margin-top:2mm!important}

/* —— 横看生克：节点无圆 + 关系改横向对照行 —— */
body[data-shufa="qimen"] .qm-xnet{gap:3.6mm!important;padding:4mm 4.2mm 3.4mm!important}
body[data-shufa="qimen"] .qm-xnode{padding:3.4mm 3mm 3.2mm!important;text-align:left!important;align-items:flex-start!important}
body[data-shufa="qimen"] .qm-xnode.x-c{background:#1B1B1B!important;border-color:#1B1B1B!important}
body[data-shufa="qimen"] .qm-xnode.x-l{border-top:0!important;box-shadow:inset 0 2.4pt 0 var(--qm-blue)!important}
body[data-shufa="qimen"] .qm-xnode.x-r{border-top:0!important;box-shadow:inset 0 2.4pt 0 var(--qm-jade)!important}
body[data-shufa="qimen"] .qm-xnode.x-c{box-shadow:none!important}
body[data-shufa="qimen"] .qm-xcards{display:flex!important;flex-direction:column!important;gap:0!important;background:#fff!important;border-bottom:0!important}
body[data-shufa="qimen"] .qm-xcard{display:grid!important;flex:none!important;min-width:0!important;width:100%!important;
 grid-template-columns:36mm 42mm minmax(0,1fr)!important;grid-template-areas:"h rel pos" "h rel txt"!important;
 align-items:center!important;gap:.6mm 4mm!important;padding:3.4mm 4.2mm!important;border:0!important;
 border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important;box-shadow:none!important}
body[data-shufa="qimen"] .qm-xcard:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-xcard:nth-child(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-xcard header{grid-area:h!important}
body[data-shufa="qimen"] .qm-xcard header b{font-size:6.8pt!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-xrel{grid-area:rel!important;flex-direction:column!important;align-items:flex-start!important;gap:.6mm!important}
body[data-shufa="qimen"] .qm-xrel b{font-size:19pt!important}
body[data-shufa="qimen"] .qm-xrel em{font-size:8pt!important}
body[data-shufa="qimen"] .qm-xpos{grid-area:pos!important;padding:0 0 1mm!important;border-top:0!important;font-size:7.6pt!important}
body[data-shufa="qimen"] .qm-xtxt{grid-area:txt!important;font-size:8.8pt!important;line-height:1.78!important}

/* —— 原文映照：上下对读式编辑行（去三栏框） —— */
body[data-shufa="qimen"] .qm-map-list{gap:0!important;padding:0!important}
body[data-shufa="qimen"] .qm-map-row{display:block!important;border:0!important;border-bottom:.5pt solid var(--qm-line)!important;
 padding:3.6mm 4.2mm!important;background:#fff!important}
body[data-shufa="qimen"] .qm-map-row:nth-child(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-map-row:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-map-feat{display:block!important;padding:0!important;min-width:0!important}
body[data-shufa="qimen"] .qm-map-feat span{display:inline-flex!important;margin-right:2mm!important;vertical-align:middle!important}
body[data-shufa="qimen"] .qm-map-feat p{display:inline!important;font-size:9pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.7!important}
body[data-shufa="qimen"] .qm-map-mid{display:none!important}
body[data-shufa="qimen"] .qm-map-quote{padding:1.8mm 0 0 3mm!important;background:none!important;display:block!important;
 border-left:1.8pt solid var(--qm-red-line)!important;margin-left:2px!important;overflow:visible!important}
body[data-shufa="qimen"] .qm-map-quote span{display:inline-flex!important;margin-bottom:.8mm!important}
body[data-shufa="qimen"] .qm-map-quote blockquote{display:inline!important;padding:0!important;border:0!important;
 font-size:8.8pt!important;line-height:1.82!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-map-quote cite{display:block!important;margin-top:1mm!important;text-align:right!important;font-size:6.6pt!important}
body[data-shufa="qimen"] .qm-map-quote::after{display:none!important;content:none!important}

/* —— 应期四则：方印刻度轴（去圆形） + 卡片顶栏式 —— */
body[data-shufa="qimen"] .qm-tmarks em{width:8.4mm!important;height:8.4mm!important;border-radius:0!important;
 background:#fff!important;font-size:9pt!important;box-shadow:0 0 0 1.1mm #fff!important;transform:rotate(-1.5deg)!important}
body[data-shufa="qimen"] .qm-tm-seal{display:inline-flex!important;width:8mm!important;height:8mm!important;border-radius:0!important;
 color:#fff!important;background:var(--tmc)!important;border:0!important;font-size:8.8pt!important;margin-bottom:2mm!important;transform:rotate(-1.5deg)!important}
body[data-shufa="qimen"] .qm-tm{padding:4.4mm 4mm 4.2mm!important}
body[data-shufa="qimen"] .qm-tm>i{font-size:10.6pt!important}
body[data-shufa="qimen"] .qm-tm>em{font-size:6.8pt!important;margin:1.4mm 0 2mm!important}

/* —— 事态三段：方印序号 —— */
body[data-shufa="qimen"] .qm-stage-idx{width:8.4mm!important;height:8.4mm!important;border-radius:0!important;
 border:0!important;background:var(--sc)!important;color:#fff!important;font-size:8.8pt!important;transform:rotate(-1.5deg)!important}

/* —— 八方逐宫：去圆形五行标，五行并入宫位行 —— */
body[data-shufa="qimen"] .qm-dir-pal{display:none!important}
body[data-shufa="qimen"] .qm-dir-top{padding-right:0!important}
body[data-shufa="qimen"] .qm-dir.wx-mu .qm-dir-gong::after{content:" · 木"!important;color:var(--wx-mu-c)!important}
body[data-shufa="qimen"] .qm-dir.wx-huo .qm-dir-gong::after{content:" · 火"!important;color:var(--wx-huo-c)!important}
body[data-shufa="qimen"] .qm-dir.wx-tu .qm-dir-gong::after{content:" · 土"!important;color:var(--wx-tu-c)!important}
body[data-shufa="qimen"] .qm-dir.wx-jin .qm-dir-gong::after{content:" · 金"!important;color:var(--wx-jin-c)!important}
body[data-shufa="qimen"] .qm-dir.wx-shui .qm-dir-gong::after{content:" · 水"!important;color:var(--wx-shui-c)!important}
body[data-shufa="qimen"] .qm-dir{min-height:38mm!important;padding:4mm 3.6mm 3.4mm!important}
body[data-shufa="qimen"] .qm-dir-why{font-size:8pt!important}

/* —— 方位盘：罗盘改方寸十字刻度（去圆） —— */
body[data-shufa="qimen"] .qm-dirc{background:var(--qm-paper)!important;color:var(--qm-ink)!important;box-shadow:inset 0 0 0 .6pt var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-dirc::before{content:""!important;position:absolute!important;left:50%!important;top:7.4mm!important;bottom:7.4mm!important;
 width:.5pt!important;transform:translateX(-.25pt)!important;background:var(--qm-line2)!important;border:0!important;inset:auto!important}
body[data-shufa="qimen"] .qm-dc-rose{position:relative!important;display:grid!important;grid-template-columns:9mm 9mm 9mm!important;
 grid-template-rows:5mm 9mm 5mm!important;align-items:center!important;justify-items:center!important;gap:0!important}
body[data-shufa="qimen"] .qm-dc-core{width:8.6mm!important;height:8.6mm!important;border:1pt solid var(--qm-fox-deep)!important;
 background:#fff!important;color:var(--qm-fox-deep)!important;font-size:7.6pt!important;z-index:1!important}
body[data-shufa="qimen"] .qm-dc-r{color:var(--qm-ink2)!important;font-size:7.6pt!important}
body[data-shufa="qimen"] .qm-dirc b{font-size:10.4pt!important;letter-spacing:.14em!important}
body[data-shufa="qimen"] .qm-dc-legend i{display:none!important}
body[data-shufa="qimen"] .qm-dc-legend span{color:var(--qm-muted)!important;gap:1.2mm!important}
body[data-shufa="qimen"] .qm-dc-legend b{color:var(--qm-ink)!important}

/* —— 时段倾向：保持时刻表结构，微调（去重圆） —— */
body[data-shufa="qimen"] .qm-hour-h b{border-radius:0!important}
body[data-shufa="qimen"] .qm-hour{background:#fff!important}
body[data-shufa="qimen"] .qm-hour.top{background:var(--qm-paper)!important}

/* —— 响应式（置底覆盖） —— */
@media screen and (max-width:760px){
 body[data-shufa="qimen"] figure.pan-card.qm-pan{grid-template-columns:1fr!important;grid-template-areas:"cap" "grid" "side"!important}
 body[data-shufa="qimen"] figure.pan-card.qm-pan .pan-foot{border-left:0!important;border-top:.5pt solid var(--qm-line2)!important}
 body[data-shufa="qimen"] .qm-l1-body{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-l1-rel span{flex:1 1 100%!important;border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-l1-rel span:last-child{border-bottom:0!important}
 body[data-shufa="qimen"] .qm-rtlane{grid-template-columns:24mm minmax(0,1fr)!important}
 body[data-shufa="qimen"] .qm-rtlane-b{flex-direction:column!important}
 body[data-shufa="qimen"] .qm-route{border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-route:last-child{border-bottom:0!important}
 body[data-shufa="qimen"] .qm-xcard{grid-template-columns:1fr!important;grid-template-areas:"h" "rel" "pos" "txt"!important;
  gap:1mm!important;padding:3.2mm 3.8mm!important}
 body[data-shufa="qimen"] .qm-xrel{flex-direction:row!important;align-items:baseline!important;gap:1mm 2mm!important}
}

/* =====================================================================
   v11.1 横看生克：三宫三角生克图（SVG）+ 三栏判读 + 三吉门总结条
   ===================================================================== */
body[data-shufa="qimen"] .qm-xgraph{padding:4.4mm 4.4mm 3.2mm!important;background:var(--qm-paper)!important;
 border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-xgraph svg{display:block!important;width:100%!important;height:auto!important}
body[data-shufa="qimen"] .qm-xgraph .qm-xg-s{font-family:var(--sans)!important;font-size:10px!important;font-weight:700!important;letter-spacing:.06em!important}
body[data-shufa="qimen"] .qm-xgraph .qm-xg-b{font-family:var(--serif)!important;font-size:21px!important;font-weight:700!important;letter-spacing:.02em!important}
body[data-shufa="qimen"] .qm-xgraph .qm-xg-w{font-family:var(--serif)!important;font-size:13px!important;font-weight:700!important}
body[data-shufa="qimen"] .qm-xgraph .qm-xg-r{font-family:var(--serif)!important;font-size:11.5px!important;font-weight:700!important}
body[data-shufa="qimen"] .qm-xnotes{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;background:#fff!important;border-bottom:.5pt solid var(--qm-line)!important}
body[data-shufa="qimen"] .qm-xnote{display:flex!important;flex-direction:column!important;gap:1.4mm!important;
 min-width:0!important;padding:4mm 4.4mm!important;border-right:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-xnote:nth-child(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-xnote:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-xnote header span{font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-xnote-rel{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:1mm 2.4mm!important}
body[data-shufa="qimen"] .qm-xnote-rel b{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;
 color:var(--qm-ink)!important;line-height:1.2!important}
body[data-shufa="qimen"] .qm-xnote-rel.ji b{color:var(--qm-jade-deep)!important}
body[data-shufa="qimen"] .qm-xnote-rel.xiong b{color:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-xnote-rel em{font-style:normal!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;color:var(--qm-muted)!important;line-height:1.6!important}
body[data-shufa="qimen"] .qm-xnote p{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.8!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-xsummary{display:flex!important;align-items:center!important;flex-wrap:wrap!important;
 gap:2mm 4mm!important;padding:3.4mm 4.2mm!important;background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-xsummary .qm-xsum-k{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--qm-muted)!important;padding:.4mm 1.8mm!important;
 border:.5pt solid var(--qm-line2)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-xsummary b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;color:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-xsummary em{font-style:normal!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-xsummary p{margin:0 0 0 auto!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:700!important;color:var(--qm-ink)!important}
@media screen and (max-width:760px){
 body[data-shufa="qimen"] .qm-xnotes{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-xnote{border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important}
 body[data-shufa="qimen"] .qm-xnote:last-child{border-bottom:0!important}
 body[data-shufa="qimen"] .qm-xgraph{overflow-x:auto!important}
 body[data-shufa="qimen"] .qm-xgraph svg{min-width:620px!important}
}

/* =====================================================================
   v11.2 四路用神：墨线双框宫印 + 单主色；横看生克：墨/纸/朱砂三色
   ===================================================================== */
body[data-shufa="qimen"] .qm-routes .qm-rtlanes{display:flex!important;flex-direction:column!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane{display:grid!important;grid-template-columns:42mm minmax(0,1fr)!important;
 align-items:stretch!important;border:0!important;border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h{position:relative!important;display:flex!important;flex-flow:row wrap!important;
 align-items:baseline!important;justify-content:flex-start!important;gap:.4mm 1.6mm!important;
 padding:4mm 3mm 4mm 5mm!important;background:var(--qm-paper)!important;border:0!important;
 border-right:.5pt solid var(--qm-line)!important;box-shadow:none!important;overflow:hidden!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h::before{content:""!important;position:absolute!important;left:0!important;
 top:4.4mm!important;bottom:4.4mm!important;width:2.4pt!important;background:var(--qm-fox)!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h b{font-family:var(--serif)!important;font-size:24pt!important;
 font-weight:700!important;color:var(--qm-ink)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.4pt!important;font-weight:700!important;color:var(--qm-muted)!important;letter-spacing:.14em!important;line-height:1!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h em{flex-basis:100%!important;margin:1.6mm 0 0 0!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;color:var(--qm-ink)!important;
 text-align:left!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-b{display:flex!important;flex-direction:row!important;min-width:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-routes .qm-route{position:relative!important;flex:1 1 0!important;display:grid!important;
 grid-template-columns:27mm minmax(0,1fr)!important;grid-template-rows:auto auto!important;gap:1mm 3.6mm!important;
 align-items:center!important;min-width:0!important;padding:4.4mm 4.6mm 4.4mm 4mm!important;border:0!important;
 border-right:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-routes .qm-route:last-child{border-right:0!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt{background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-routes .qm-route header{display:none!important}
body[data-shufa="qimen"] .qm-routes .qm-route::before{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt::before,
body[data-shufa="qimen"] .qm-routes .qm-route.void::before{display:inline-block!important;position:absolute!important;
 top:2.6mm!important;right:3mm!important;padding:.1mm 1.4mm!important;border:.5pt solid var(--qm-line2)!important;
 background:#fff!important;color:var(--qm-muted)!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.06em!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt::before{content:"另一说"!important}
body[data-shufa="qimen"] .qm-routes .qm-route.void::before{content:"缺参数"!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-routes .qm-route-core{grid-column:1!important;grid-row:1 / span 2!important;display:flex!important;
 flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1.2mm!important;margin:0!important}
body[data-shufa="qimen"] .qm-routes .qm-route-core b{position:relative!important;display:inline-flex!important;
 align-items:center!important;justify-content:center!important;width:24mm!important;height:20mm!important;
 min-width:0!important;padding:0!important;border:1pt solid var(--qm-ink)!important;background:#fff!important;
 color:var(--qm-ink)!important;font-family:var(--serif)!important;font-size:21pt!important;font-weight:700!important;
 line-height:1!important;letter-spacing:.04em!important}
body[data-shufa="qimen"] .qm-routes .qm-route-core b::after{content:""!important;position:absolute!important;
 inset:1.2mm!important;border:.5pt solid var(--qm-fox)!important;pointer-events:none!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt .qm-route-core b{border:.6pt dashed var(--qm-line2)!important;
 color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt .qm-route-core b::after{display:none!important}
body[data-shufa="qimen"] .qm-routes .qm-route-core em{display:none!important}
body[data-shufa="qimen"] .qm-routes .qm-route-wx{width:6.2mm!important;height:5mm!important;border:.5pt solid var(--qm-line2)!important;
 border-radius:0!important;background:#fff!important;color:var(--wxc,var(--qm-muted))!important;font-size:7.4pt!important}
body[data-shufa="qimen"] .qm-routes .qm-route-f{grid-column:2!important;grid-row:1!important;display:flex!important;
 align-items:baseline!important;gap:2.2mm!important;padding:0!important;border:0!important;background:none!important;
 font-family:var(--serif)!important;font-size:9.8pt!important;line-height:1.5!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-routes .qm-route-f i{font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-routes .qm-route-f span{font-weight:700!important}
body[data-shufa="qimen"] .qm-routes .qm-route-st{grid-column:2!important;grid-row:2!important;margin:0!important;
 padding:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.82!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-routes .qm-route.na{grid-template-columns:1fr!important;padding-left:8mm!important;gap:1mm!important}
body[data-shufa="qimen"] .qm-routes .qm-route.na .qm-route-f{grid-column:1!important;grid-row:1!important}
body[data-shufa="qimen"] .qm-routes .qm-route.na .qm-route-st{grid-column:1!important;grid-row:2!important}

/* 横看生克：全图只保留 墨 / 纸 / 朱砂 三色 */
body[data-shufa="qimen"] .qm-xnote-rel.ji b{color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-xnote-rel.xiong b{color:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-xnote-rel em{color:var(--qm-muted)!important}
body[data-shufa="qimen"] .qm-xsummary b{color:var(--qm-red)!important}
body[data-shufa="qimen"] .qm-xgraph{padding:5mm 5mm 3.4mm!important}

@media screen and (max-width:760px){
 body[data-shufa="qimen"] .qm-routes .qm-rtlane{grid-template-columns:1fr!important}
 body[data-shufa="qimen"] .qm-routes .qm-rtlane-h{border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important;
  padding:3.4mm 4mm!important}
 body[data-shufa="qimen"] .qm-routes .qm-rtlane-b{flex-direction:column!important}
 body[data-shufa="qimen"] .qm-routes .qm-route{border-right:0!important;border-bottom:.5pt solid var(--qm-line)!important;
  grid-template-columns:24mm minmax(0,1fr)!important;padding:3.6mm 3.8mm!important}
 body[data-shufa="qimen"] .qm-routes .qm-route:last-child{border-bottom:0!important}
}

/* =====================================================================
   v11.3 四路用神：2×2 牌局（墨字大宫 + 单狐橙主色）；横看生克：三组对读式留白版
   ===================================================================== */
body[data-shufa="qimen"] .qm-routes .qm-rtlanes{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:4mm!important;padding:4mm 4.4mm 4.6mm!important;background:#fff!important;align-items:stretch!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane{display:flex!important;flex-direction:column!important;min-width:0!important;
 border:.5pt solid var(--qm-line2)!important;border-top:2pt solid var(--qm-fox)!important;background:#fff!important;
 border-radius:0!important;overflow:hidden!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h{display:flex!important;flex-flow:row wrap!important;align-items:baseline!important;
 justify-content:flex-start!important;gap:.4mm 2mm!important;padding:2.8mm 3.6mm 2.2mm!important;
 background:var(--qm-paper)!important;border:0!important;border-bottom:.5pt solid var(--qm-line)!important;
 box-shadow:none!important;width:auto!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h::before{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h b{font-family:var(--serif)!important;font-size:20pt!important;
 font-weight:700!important;color:var(--qm-fox-deep)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h i{display:none!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-h em{flex:1 1 auto!important;margin:0!important;text-align:right!important;
 font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--qm-ink)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-routes .qm-rtlane-b{display:flex!important;flex-direction:column!important;flex:1!important;min-width:0!important;background:#fff!important}
body[data-shufa="qimen"] .qm-routes .qm-route{display:block!important;flex:1 1 auto!important;min-width:0!important;
 padding:3.4mm 3.8mm 3.2mm!important;border:0!important;border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-routes .qm-route:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt{background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-routes .qm-route-core{display:flex!important;flex-direction:row!important;align-items:baseline!important;
 justify-content:flex-start!important;gap:2mm!important;margin:0 0 1.4mm 0!important}
body[data-shufa="qimen"] .qm-routes .qm-route-core b{display:inline!important;width:auto!important;height:auto!important;
 min-width:0!important;padding:0!important;border:0!important;background:none!important;
 font-family:var(--serif)!important;font-size:21pt!important;font-weight:700!important;line-height:1.1!important;
 color:var(--qm-ink)!important;letter-spacing:.03em!important}
body[data-shufa="qimen"] .qm-routes .qm-route-core b::after{display:none!important;content:none!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt .qm-route-core b{color:var(--qm-muted)!important;border:0!important}
body[data-shufa="qimen"] .qm-routes .qm-route-wx{width:auto!important;height:auto!important;padding:.2mm 1.8mm!important;
 border:.5pt solid var(--qm-line2)!important;border-radius:0!important;background:#fff!important;
 font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:700!important;
 color:var(--wxc,var(--qm-muted))!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-routes .qm-route-f{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:0!important;margin:0 0 1mm 0!important;border:0!important;background:none!important;
 font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;line-height:1.5!important;color:var(--qm-ink)!important}
body[data-shufa="qimen"] .qm-routes .qm-route-f i{font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--qm-faint)!important}
body[data-shufa="qimen"] .qm-routes .qm-route-f span{font-weight:700!important}
body[data-shufa="qimen"] .qm-routes .qm-route-st{font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--qm-ink2)!important;margin:0!important;padding:0!important}
body[data-shufa="qimen"] .qm-routes .qm-route.alt::before,
body[data-shufa="qimen"] .qm-routes .qm-route.void::before{top:2.6mm!important;right:3.4mm!important}

/* 横看生克：三组对读式（左宫 / 中关系与释义 / 右宫），大留白 */
body[data-shufa="qimen"] .qm-xbands{display:flex!important;flex-direction:column!important}
body[data-shufa="qimen"] .qm-xband{display:grid!important;grid-template-columns:148px minmax(0,1fr) 148px!important;
 align-items:start!important;gap:0 5mm!important;padding:5.4mm 4.6mm!important;
 border-bottom:.5pt solid var(--qm-line)!important;background:#fff!important}
body[data-shufa="qimen"] .qm-xband:nth-child(even){background:var(--qm-paper)!important}
body[data-shufa="qimen"] .qm-xband:last-child{border-bottom:0!important}
body[data-shufa="qimen"] .qm-xside{display:flex!important;flex-direction:column!important;gap:1.4mm!important;min-width:0!important}
body[data-shufa="qimen"] .qm-xside.left{align-items:flex-start!important;text-align:left!important}
body[data-shufa="qimen"] .qm-xside.right{align-items:flex-end!important;text-align:right!important}
body[data-shufa="qimen"] .qm-xside-k{font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--qm-muted)!important;line-height:1.4!important}
body[data-shufa="qimen"] .qm-xside-p{font-family:var(--serif)!important;font-size:17pt!important;font-weight:700!important;
 color:var(--qm-ink)!important;line-height:1.25!important;letter-spacing:.02em!important;white-space:nowrap!important}
body[data-shufa="qimen"] .qm-xside-wx{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:6.4mm!important;height:5.4mm!important;border:.5pt solid var(--qm-line2)!important;background:#fff!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;color:var(--qm-ink2)!important;line-height:1!important}
body[data-shufa="qimen"] .qm-xmid{display:flex!important;flex-direction:column!important;align-items:center!important;
 gap:2.2mm!important;min-width:0!important;padding:0 2mm!important}
body[data-shufa="qimen"] .qm-xmid-top{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;
 justify-content:center!important;gap:1mm 3mm!important;text-align:center!important}
body[data-shufa="qimen"] .qm-xmid-top b{font-family:var(--serif)!important;font-size:20pt!important;font-weight:700!important;
 color:var(--qm-ink)!important;line-height:1.15!important;letter-spacing:.04em!important}
body[data-shufa="qimen"] .qm-xband.ke .qm-xmid-top b{color:var(--qm-red-deep)!important}
body[data-shufa="qimen"] .qm-xmid-top span{font-style:normal!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;color:var(--qm-muted)!important;line-height:1.5!important}
body[data-shufa="qimen"] .qm-xline{position:relative!important;width:100%!important;height:.8pt!important;background:var(--qm-line2)!important}
body[data-shufa="qimen"] .qm-xline i{position:absolute!important;left:50%!important;top:50%!important;width:2.4mm!important;height:2.4mm!important;
 transform:translate(-50%,-50%) rotate(45deg)!important;background:#fff!important;border:.8pt solid var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-xband.ke .qm-xline i{border-color:var(--qm-red)!important;background:var(--qm-red-soft)!important}
body[data-shufa="qimen"] .qm-xmid-note{display:flex!important;flex-direction:column!important;gap:1mm!important;width:100%!important;text-align:left!important}
body[data-shufa="qimen"] .qm-xmid-note p{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.86!important;color:var(--qm-ink2)!important}
body[data-shufa="qimen"] .qm-xsummary{padding:3.8mm 4.6mm!important;gap:2.4mm 4.4mm!important}
body[data-shufa="qimen"] .qm-xsummary b{font-size:14.6pt!important}

@media screen and (max-width:900px){
 body[data-shufa="qimen"] .qm-xband{grid-template-columns:1fr!important;gap:3mm!important;padding:4.4mm 4.2mm!important}
 body[data-shufa="qimen"] .qm-xside.right{align-items:flex-start!important;text-align:left!important}
 body[data-shufa="qimen"] .qm-xmid{padding:0!important}
 body[data-shufa="qimen"] .qm-xmid-top{justify-content:flex-start!important;text-align:left!important}
}
@media screen and (max-width:760px){
 body[data-shufa="qimen"] .qm-routes .qm-rtlanes{grid-template-columns:1fr!important}
}
"""
