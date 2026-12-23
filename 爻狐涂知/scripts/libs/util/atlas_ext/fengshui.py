# -*- coding: utf-8 -*-
"""风水 专属图鉴扩展（v2）。"""
import re

from bs4 import BeautifulSoup

from ._common import (GOLD_UI_CSS, board_html, summary_html, risk_html,
                      txt, inner, esc, cap, soup_of, frag)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 11 风水：v2 专属图鉴（仅风水注入；统一题头 / 九宫盘图 / 读法图例 / 游年九星 / 流年飞星 / 煞气 / 影响总表 / 两派 / 起法分歧 / 叠加总断 / 七级评级 / 分项评分 / 确定性 / 宅运三段 / 判定依据 / 趋吉避凶 / 今日一小步 / 风险边界） ===== */

/* —— 统一题头（.fs-cap） —— */
body .fs-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .fs-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-cap b::before{content:"";flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .fs-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}

/* —— 统一图鉴框 —— */
body .fs-pan,body .fs-legend,body .fs-you,body .fs-fly,body .fs-sha,
body .fs-impact,body .fs-sects,body .fs-diffs,body .fs-overlay,
body .fs-grade,body .fs-scores,body .fs-certs,body .fs-stages,
body .fs-basis,body .fs-todo{
 margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}

/* —— 1.2 九宫盘图（figure.pan-card.fs-pan）：3×3 铺满、收紧行高、盘脚三栏不留空槽 —— */
body figure.pan-card.fs-pan .fs-cap{margin:0!important;padding:2.2mm 4mm 1.6mm!important}
body figure.pan-card.fs-pan .palace-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;margin:0!important;padding:0!important;background:var(--line)!important;border:0!important;border-radius:0!important}
body figure.pan-card.fs-pan .palace{justify-content:flex-start!important;gap:.2mm!important;min-height:0!important;
 padding:2.4mm 2.8mm 2.2mm!important;border:0!important;border-radius:0!important;background:#fff!important;
 box-shadow:inset 0 1.8pt 0 var(--line2)!important}
body figure.pan-card.fs-pan .palace::before{display:none!important}
body figure.pan-card.fs-pan .palace.ji{box-shadow:inset 0 1.8pt 0 var(--jade-deep)!important}
body figure.pan-card.fs-pan .palace.xiong{box-shadow:inset 0 1.8pt 0 var(--cinnabar)!important}
body figure.pan-card.fs-pan .palace .p-name{margin:0!important;padding:0!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.16em!important;line-height:1.45!important;color:var(--muted)!important}
body figure.pan-card.fs-pan .palace .p-x{margin:0!important;font-family:var(--serif)!important;
 font-size:9.6pt!important;font-weight:700!important;line-height:1.4!important;color:var(--ink)!important}
body figure.pan-card.fs-pan .palace .p-x.tone.ji{color:var(--jade-deep)!important}
body figure.pan-card.fs-pan .palace .p-x.tone.xiong{color:var(--cinnabar)!important}
body figure.pan-card.fs-pan .palace .p-x.tone.blue{color:#2F5F9E!important}
body figure.pan-card.fs-pan .pan-foot{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1.2mm 4mm!important;margin:0!important;padding:2.2mm 4mm!important;border:0!important;
 border-top:.5pt solid var(--line)!important;background:#FCFBF8!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;
 line-height:1.65!important;color:var(--muted)!important}

/* —— 1.2 读法图例三行（fs-legend） —— */
body .fs-legend{display:flex!important;flex-direction:column!important}
body .fs-legend .fs-cap{margin:0!important}
body .fs-lg{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .fs-lg:last-child{border-bottom:0!important;background:#FCFBF8!important}
body .fs-lg-k{display:flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .fs-lg-k::before{content:"";flex:0 0 auto!important;width:2mm!important;height:2mm!important;background:var(--fox)!important}
body .fs-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .fs-lg-v b{color:var(--ink)!important}

/* —— 1.3 游年九星（fs-you / fs-ycell） —— */
body .fs-you,body .fs-fly{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .fs-you .fs-cap,body .fs-fly .fs-cap,
body .fs-sects .fs-cap,body .fs-overlay .fs-cap,
body .fs-impact .fs-cap,body .fs-stages .fs-cap{grid-column:1/-1!important}
body .fs-sha .fs-cap,body .fs-diffs .fs-cap,body .fs-certs .fs-cap{flex:0 0 100%!important;width:100%!important}
body .fs-ycell,body .fs-fcell{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.4mm 2.8mm!important;border:0!important;background:#fff!important}
body .fs-center{padding:3mm 2mm!important;border:0!important;background:#FCFBF8!important}
body .fs-sha{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .fs-sha-c{display:flex!important;flex-direction:column!important;flex:1 1 calc(33.333% - 1px)!important;
 min-width:calc(33.333% - 1px)!important;
 padding:3mm 3.4mm 2.8mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important}

/* —— 1.6 盘面影响总表（fs-impact） —— */
body .fs-impact{display:flex!important;flex-direction:column!important}
body .fs-imp-spec{display:flex!important;flex-direction:column!important;gap:1.6mm!important;
 padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .fs-imp-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:1mm 3mm!important;flex-wrap:wrap!important}
body .fs-imp-top b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--ink)!important}
body .fs-imp-top span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important}
body .fs-imp-bar{display:flex!important;height:2mm!important;gap:1px!important;background:var(--line)!important}
body .fs-imp-bar i{display:block!important;min-width:2mm!important;background:var(--line2)!important}
body .fs-imp-bar i.foxt{background:var(--fox-deep)!important}
body .fs-imp-bar i.jade{background:var(--jade-deep)!important}
body .fs-imp-legend{display:flex!important;flex-wrap:wrap!important;gap:1mm 4mm!important;
 font-size:6.4pt!important;color:var(--muted)!important}
body .fs-imp-legend span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important}
body .fs-imp-legend span>i{display:inline-block!important;width:2mm!important;height:2mm!important;background:var(--line2)!important}
body .fs-imp-legend span.foxt>i{background:var(--fox-deep)!important}
body .fs-imp-legend span.jade>i{background:var(--jade-deep)!important}
body .fs-imp-legend b{font-family:var(--num)!important;font-weight:700!important;color:var(--ink)!important}
body .fs-imp-group{display:flex!important;flex-direction:column!important}
body .fs-imp-gh{display:flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:2mm 4mm 1.6mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .fs-imp-gh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .fs-imp-gh span{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;color:var(--faint)!important}
body .fs-imp-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .fs-imp-card{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 flex:1 1 calc(25% - 1px)!important;min-width:calc(25% - 1px)!important;
 padding:2.8mm 3.2mm!important;border:0!important;background:#fff!important}
body .fs-imp-card.foxt{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .fs-imp-card.jade{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .fs-imp-card.mute{box-shadow:inset 0 1.6pt 0 var(--line2)!important}
body .fs-imp-card header{display:flex!important;align-items:center!important;gap:1.6mm!important}
body .fs-imp-no{font-family:var(--num)!important;font-size:6.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important}
body .fs-imp-tag{font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;
 letter-spacing:.08em!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;
 color:var(--muted)!important}
body .fs-imp-card.foxt .fs-imp-tag{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .fs-imp-card.jade .fs-imp-tag{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .fs-imp-card h5{margin:1mm 0 .2mm!important;font-family:var(--serif)!important;font-size:10.6pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-imp-val{display:block!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:700!important;line-height:1.62!important;color:var(--ink)!important}
body .fs-imp-desc{margin:1mm 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 line-height:1.68!important;color:var(--muted)!important}

/* —— 5.1 两派并列（fs-sects） —— */
body .fs-sects{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .fs-sec{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.6mm 2.8mm!important;border:0!important;background:#fff!important}
body .fs-sec.take{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .fs-sec.part{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .fs-sec.off{box-shadow:inset 0 1.6pt 0 var(--line2)!important}

/* —— 5.2 起法分歧（fs-diffs） —— */
body .fs-diffs{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .fs-diff{display:flex!important;flex-direction:column!important;
 flex:1 1 calc(33.333% - 1px)!important;min-width:calc(33.333% - 1px)!important;
 padding:3mm 3.4mm 2.8mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 1.6pt 0 var(--ink)!important}

/* —— 4.2 方位吉凶总断（fs-overlay） —— */
body .fs-overlay{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .fs-ov{display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:3mm 3.2mm 2.8mm!important;border:0!important;background:#fff!important}
body .fs-ov.good{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .fs-ov.bad{box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important}
body .fs-ov.mid{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}

/* —— 4.2 判定依据（fs-basis） —— */
body .fs-basis{display:flex!important;flex-direction:column!important}
body .fs-bs-row{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important}
body .fs-bs-row:last-child{border-bottom:0!important}
body .fs-bs-row.ji{box-shadow:inset 2pt 0 0 var(--jade-deep)!important}
body .fs-bs-row.xiong{box-shadow:inset 2pt 0 0 var(--cinnabar)!important}
body .fs-bs-no{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important;padding-top:.6mm!important}
body .fs-bs-b b.fs-bs-k{display:block!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.55!important;margin-bottom:.6mm!important}
body .fs-bs-v{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}
body .fs-bs-v b{color:var(--ink)!important}

/* —— 4.3 七级评级刻度（fs-grade） —— */
body .fs-grade{display:flex!important;flex-direction:column!important}
body .fs-grade-bar{display:grid!important;grid-template-columns:repeat(7,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .fs-gr{display:flex!important;flex-direction:column!important;gap:.8mm!important;
 min-width:0!important;padding:2.8mm 2.4mm!important;background:#fff!important}
body .fs-gr b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.3!important}
body .fs-gr.current{background:var(--fox-deep)!important}
body .fs-gr.current b{color:#fff!important}
body .fs-gr-crit{font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;
 line-height:1.6!important;color:var(--ink2)!important}
body .fs-gr-crit b{font-size:7.2pt!important;color:var(--ink)!important}
body .fs-gr.current .fs-gr-crit{color:#fff!important}
body .fs-gr.current .fs-gr-crit b{color:#fff!important}
body .fs-gr-now{align-self:flex-start!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;
 padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important}
body .fs-gr.current .fs-gr-now{border-color:rgba(255,255,255,.75)!important;color:#fff!important}
body .fs-gr-note{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .fs-gr.current .fs-gr-note{color:#fff!important}

/* —— 4.3 分项评分（fs-scores） —— */
body .fs-scores{display:flex!important;flex-direction:column!important}
body .fs-scores .fs-cap{margin:0!important}
body .fs-scores .fs-srow{display:grid!important;grid-template-columns:minmax(0,1fr)!important;
 column-gap:4mm!important;padding:2.8mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-scores .fs-srow:last-child{border-bottom:0!important}
body .fs-scores .fs-srow:nth-child(3) .fs-strack i{background:var(--jade-deep)!important}
body .fs-scores .fs-srow:nth-child(4) .fs-strack i{background:var(--fox-deep)!important}

/* —— 确定性标注（fs-certs） —— */
body .fs-certs{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .fs-ct{display:flex!important;flex-direction:column!important;
 flex:1 1 calc(50% - 1px)!important;min-width:calc(50% - 1px)!important;
 padding:3mm 4mm!important;border:0!important;background:#fff!important}
body .fs-ct.ok{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .fs-ct.pending{box-shadow:inset 0 1.6pt 0 var(--fox-deep)!important}
body .fs-ct.doubt{box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important}

/* —— 8.1 宅运三段（fs-stages） —— */
body .fs-stages{display:flex!important;flex-direction:column!important}
body .fs-stg-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .fs-stg{display:flex!important;flex-direction:column!important;gap:1.2mm!important;
 min-width:0!important;padding:3.2mm 3.6mm!important;background:#fff!important}
body .fs-stg.current{background:#FDF8F4!important;box-shadow:inset 0 2pt 0 var(--fox-deep)!important}
body .fs-stg header{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-stg-no{font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .fs-stg header b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important}
body .fs-stg-combo{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;
 line-height:1.62!important;color:var(--jade-deep)!important}
body .fs-stg-combo em{font-style:normal!important}
body .fs-stg-body{margin:0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important}
body .fs-stg-body b{color:var(--ink)!important}

/* —— 9.1 / 9.2 行动盘（fs-advice 为金标 art-board 根类，取自 GOLD_UI_CSS） —— */

/* —— 盘眼五格（pe-grid）：定宽五栏铺满，不留末格 —— */
body .pan-essence .pe-grid{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;
 gap:0 6mm!important}

/* —— 9.4 今日可行的一小步（fs-todo） —— */
body .fs-todo{display:flex!important;flex-direction:column!important}
body .fs-td{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important}
body .fs-td:last-child{border-bottom:0!important}
body .fs-td-no{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:8.6mm!important;height:8.6mm!important;background:var(--fox-deep)!important;color:#fff!important;
 font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;line-height:1!important}
body .fs-td-tag{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--fox-deep)!important;margin-right:2mm!important}
body .fs-td-v{display:inline!important;margin:0!important;font-family:var(--serif)!important;
 font-size:8.6pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}

/* —— 风险边界（fs-bound 挂在 verdict-card 上，样式取自金标同款） —— */
body .verdict-card.fs-bound{margin:3mm 0 3mm!important}

/* —— 窄屏：只重排，不隐藏 —— */
@media screen and (max-width:760px){
 body .fs-you,body .fs-fly,body .fs-sects,body .fs-stg-grid{grid-template-columns:1fr!important}
 body .fs-sha-c,body .fs-diff,body .fs-ct,body .fs-imp-card{flex:1 1 100%!important;min-width:100%!important}
 body .fs-overlay{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .fs-grade-bar{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .fs-lg{grid-template-columns:1fr!important;gap:1mm!important}
 body figure.pan-card.fs-pan .pan-foot{grid-template-columns:1fr!important;gap:1mm!important}
 body .pan-essence .pe-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .fs-imp-top{flex-direction:column!important;align-items:flex-start!important}
}
"""


def _add_cap(el, title, sub):
    if el is None:
        return
    for c in el.find_all(recursive=False):
        if "fs-cap" in (c.get("class") or []):
            return
    node = soup_of(
        f'<div class="fs-cap"><b>{esc(title)}</b><span>{esc(sub)}</span></div>')
    if node is not None:
        el.insert(0, node)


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
    if "fs-pan" not in cls:
        fig["class"] = cls + ["fs-pan"]
    capel = fig.find("figcaption", class_="pan-cap")
    if capel is not None and "fs-cap" not in (capel.get("class") or []):
        title = txt(capel) or "九宫飞星盘"
        capel.clear()
        capel["class"] = ["pan-cap", "fs-cap"]
        for piece in list(BeautifulSoup(
                f'<b>{esc(title)}</b>'
                f'<span>游年九星 × 流年飞星 · 坐向 / 读法 / 符号</span>',
                "html.parser").contents):
            capel.append(piece)
    foot = fig.select_one(".pan-foot")
    if foot is not None:
        fcls = list(foot.get("class") or [])
        if "fs-pan-foot" not in fcls:
            foot["class"] = fcls + ["fs-pan-foot"]


def _legend(soup):
    dl = soup.select_one("div.def-list")
    if dl is None:
        return
    dcls = dl.get("class") or []
    if "bound" in dcls:
        return
    cards = []
    for r in dl.select(".def-row"):
        k = txt(r.select_one(".def-k"))
        v_el = r.select_one(".def-v")
        vh = inner(v_el) if v_el is not None else ""
        if k or vh:
            cards.append(
                f'<article class="fs-lg"><span class="fs-lg-k">{esc(k)}</span>'
                f'<p class="fs-lg-v">{vh}</p></article>')
    if not cards:
        return
    cards.append(
        '<article class="fs-lg"><span class="fs-lg-k">本术要点</span>'
        '<p class="fs-lg-v">先看宅命相配（人宅是否同组），再看游年九星定八方位'
        '（静态底子），最后用流年飞星定当年吉凶（动态叠加）；'
        '吉方宜用、凶方宜静，形峦未勘只断理气。</p></article>')
    new = soup_of(
        '<div class="fs-legend"><div class="fs-cap"><b>盘图读法</b>'
        '<span>读法 · 符号 · 本术要点 —— 九宫双层盘怎么看</span></div>'
        + "".join(cards) + '</div>')
    if new is not None:
        dl.replace_with(new)


def _existing_caps(soup):
    for sel, title, sub in [
        (".fs-you", "游年九星 · 宅命静态盘",
         "八宅八方 · 四吉四凶 —— 生气 / 天医 / 延年 / 伏位 · 绝命 / 五鬼 / 六煞 / 祸害"),
        (".fs-fly", "流年飞星 · 当年动态盘",
         "玄空九星飞布九宫 —— 一白至九紫 · 吉凶逐年换位"),
        (".fs-sha", "煞气全量 · 理煞与形煞",
         "五黄 · 二黑 · 三煞 · 岁破 —— 形煞未勘不作断，只谈理气"),
        (".fs-sects", "两派并列 · 八宅与玄空",
         "取谁 · 部分取谁 · 不取谁 —— 两派并行，不强行归一"),
        (".fs-diffs", "起法分歧 · 盘面与另派",
         "排盘 · 另一派 · 差在哪 —— 逐年可校验"),
        (".fs-overlay", "方位吉凶总断 · 游年叠流年",
         "八方逐宫：静态底子 × 当年飞星 → 叠加结论与取用"),
        (".fs-scores", "层次精讲 · 分项评分",
         "宅命 · 游年 · 流年 · 形峦 —— 逐项得分与刻度"),
        (".fs-certs", "确定性标注 · 确定 / 不确定 / 矛盾",
         "逐项核实 —— 主路径 · 排盘差异 · 另一法"),
    ]:
        _add_cap(soup.select_one(sel), title, sub)


def _grade(soup):
    for g in list(soup.select(".at-grades")):
        cells = []
        cur_name = ""
        for it in g.select(".at-gr"):
            cur = "current" in (it.get("class") or [])
            nm = txt(it.select_one(".at-gr-name b"))
            if cur:
                cur_name = nm
            now = txt(it.select_one(".at-gr-now"))
            crit_el = it.select_one(".at-gr-crit")
            crit = inner(crit_el) if crit_el is not None else ""
            note = txt(it.select_one(".at-gr-note"))
            extra = ""
            if now:
                extra += f'<em class="fs-gr-now">{esc(now)}</em>'
            # 「✓ 本档」与 fs-gr-now 的「本档」是同一信息，去重，避免正文出现「本档 本档」
            if note and now and note.strip("✓✔ ").strip() == now.strip():
                note = ""
            elif note and not now and "本档" in note:
                note = ""
            if note:
                extra += f'<span class="fs-gr-note">{esc(note)}</span>'
            cells.append(
                f'<div class="fs-gr{" current" if cur else ""}">'
                f'<b>{esc(nm)}</b>{extra}'
                f'<div class="fs-gr-crit">{crit}</div></div>')
        if not cells:
            continue
        sub = "七档标尺：上上 / 上吉 / 中上 / 中平 / 中下 / 下平 / 下下"
        if cur_name:
            sub = f"七档标尺 · 本盘落「{cur_name}」—— 上上至下下逐档对照"
        new = soup_of(
            '<div class="fs-grade"><div class="fs-cap"><b>七级评级 · 档位标尺</b>'
            f'<span>{esc(sub)}</span></div>'
            f'<div class="fs-grade-bar">{"".join(cells)}</div></div>')
        if new is not None:
            g.replace_with(new)


def _impact(soup):
    mapping = {
        "zwi-spectrum": "fs-imp-spec",
        "zwi-spec-top": "fs-imp-top",
        "zwi-bar": "fs-imp-bar",
        "zwi-legend": "fs-imp-legend",
        "zwi-group": "fs-imp-group",
        "zwi-group-h": "fs-imp-gh",
        "zwi-grid": "fs-imp-grid",
        "zwi-card": "fs-imp-card",
        "zwi-no": "fs-imp-no",
        "zwi-tag": "fs-imp-tag",
        "zwi-val": "fs-imp-val",
        "zwi-desc": "fs-imp-desc",
    }
    for imp in list(soup.select(".zw-impact")):
        in_more = imp.find_parent("details", class_="imp-more") is not None
        cls = list(imp.get("class") or [])
        cls = ["fs-impact" if c == "zw-impact" else c for c in cls]
        imp["class"] = cls
        _rename_classes(imp, mapping)
        if in_more:
            _add_cap(imp, "影响权重图谱 · 余项细节",
                     "修正级 / 刻度级 —— 应期刻度、取象补充与自检记录")
        else:
            _add_cap(imp, "盘面影响总表 · 影响权重图谱",
                     "各盘面因素按决定力分层 —— 决定 / 修正 / 刻度")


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


def _ledgers(soup):
    for led in list(soup.select(".art-ledger")):
        classes = led.get("class") or []
        items = _ledger_items(led)
        if not items:
            continue
        if "art-ledger--conditions" in classes:
            rows = []
            for tone, no, tag, title, body in items:
                rows.append(
                    f'<div class="fs-td"><span class="fs-td-no">{esc(no)}</span>'
                    f'<div class="fs-td-b">'
                    f'{f"<em class=fs-td-tag>{esc(tag)}</em>" if tag else ""}'
                    f'{f"<b>{esc(title)}</b>" if title else ""}'
                    f'<p class="fs-td-v">{body}</p></div></div>')
            new = soup_of(
                '<div class="fs-todo"><div class="fs-cap"><b>今日可行的一小步 · 行动清单</b>'
                '<span>先化凶再催吉 —— 按序照做，一处一物</span></div>'
                + "".join(rows) + '</div>')
            if new is not None:
                led.replace_with(new)
        else:
            rows = []
            for tone, no, tag, title, body in items:
                k_html = f'<b class="fs-bs-k">{esc(title)}</b>' if title else ""
                rows.append(
                    f'<div class="fs-bs-row {tone}"><span class="fs-bs-no">{esc(no)}</span>'
                    f'<div class="fs-bs-b">{k_html}'
                    f'<p class="fs-bs-v">{body}</p></div></div>')
            new = soup_of(
                '<div class="fs-basis"><div class="fs-cap"><b>判定依据 · 叠加四条</b>'
                '<span>吉方叠吉星 · 吉方叠大凶 · 凶方叠凶星 · 平位 —— 逐条对照</span></div>'
                + "".join(rows) + '</div>')
            if new is not None:
                led.replace_with(new)


def _stages(soup):
    for st in list(soup.select(".at-stages")):
        cards = []
        for i, a in enumerate(st.select(".ats"), 1):
            k = txt(a.select_one(".ats-k"))
            b_el = a.select_one(".ats-b")
            combo = inner(b_el) if b_el is not None else ""
            p_el = a.select_one("p")
            body = inner(p_el) if p_el is not None else ""
            cur = "现在" in k
            cards.append(
                f'<article class="fs-stg{" current" if cur else ""}">'
                f'<header><span class="fs-stg-no">{i:02d}</span><b>{esc(k)}</b></header>'
                f'{f"<div class=fs-stg-combo>{combo}</div>" if combo.strip() else ""}'
                f'<p class="fs-stg-body">{body}</p></article>')
        if not cards:
            continue
        new = soup_of(
            '<div class="fs-stages"><div class="fs-cap"><b>宅运三段 · 已发生 / 现在 / 将发生</b>'
            '<span>过去飞星组合 · 眼下宅盘 · 未来飞星到方</span></div>'
            f'<div class="fs-stg-grid">{"".join(cards)}</div></div>')
        if new is not None:
            st.replace_with(new)


def _lab_content(el):
    """提取「<i>标签</i>正文」的标签与正文（保留正文内层 HTML）。"""
    if el is None:
        return "", ""
    i_el = el.find("i")
    lab = txt(i_el)
    if i_el is not None:
        i_el.extract()
    return lab, inner(el).strip()


def _report_year(soup):
    """从报告正文提取流年/干支年份，取不到时退回当前年份。"""
    import datetime as _dt
    text = soup.get_text(" ", strip=True)
    for pat in (r"流年飞星\s*(20\d{2})",
                r"(20\d{2})\s*[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]年",
                r"(20\d{2})\s*年"):
        m = re.search(pat, text)
        if m:
            return m.group(1)
    return str(_dt.date.today().year)


def _advice(soup):
    """9.1 趋吉 / 9.2 避凶：两块 fs-advice 图版 → 金标双翼行动盘（根类保留 fs-advice）。"""
    _year = _report_year(soup)
    for block in list(soup.select("div.fs-advice")):
        prev = block.find_previous(["h2", "h3"])
        kind = "bi" if "避凶" in txt(prev) else "ji"
        items = []
        for art in block.select("article.fs-adv"):
            head = art.find("header")
            title = esc(txt(head))
            main = art.select_one(".fs-adv-main")
            mlab, mhtml = _lab_content(main)
            why = art.select_one(".fs-adv-why")
            wlab, whtml = _lab_content(why)
            wlab = wlab or "依据"
            if kind == "ji":
                chips_el = art.select_one(".fs-adv-chips")
                chips = "、".join(
                    txt(s) for s in chips_el.select("span") if txt(s)) if chips_el is not None else ""
                body = f'<b>{esc(mlab or "做什么")}</b>：{mhtml}'
                if chips:
                    body += f'<br><b>摆什么</b>：{esc(chips)}'
            else:
                res = art.select_one(".fs-adv-res")
                rlab, rhtml = _lab_content(res)
                body = f'<b>{esc(mlab or "忌讳")}</b>：{mhtml}'
                if rhtml:
                    body += f'<br><b>{esc(rlab or "化解")}</b>：{rhtml}'
            note = f'<b>{esc(wlab)}</b> · {whtml}' if whtml else ""
            if title or mhtml or note:
                items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        if kind == "ji":
            html = board_html("fs-advice", "ji", "趋吉", f"{_year} 年全年 · 宜做与宜摆", items)
        else:
            html = board_html("fs-advice", "bi", "避凶", f"{_year} 年全年 · 忌讳与化解", items)
        if html:
            block.replace_with(soup_of(html))


def _h3_by_text(soup, key):
    for h3 in soup.select("h3"):
        if key in txt(h3):
            return h3
    return None


def _summary(soup):
    """9.3 白话总结：从已有「一句话定性 / 结论总结」原文聚合，不编造盘面事实。"""
    h2 = None
    for cand in soup.select("h2"):
        if "趋吉避凶" in txt(cand):
            h2 = cand
            break
    if h2 is None:
        return
    # 目标 H3：今日可行的一小步（顺移为 9.4）
    step_h3 = None
    has_summary = False
    n = h2.find_next_sibling()
    while n is not None and n.name != "h2":
        cls = n.get("class") or []
        if n.name == "section" and "bh-summary" in cls:
            has_summary = True
        if n.name == "h3" and "今日可行的一小步" in txt(n):
            step_h3 = n
        n = n.find_next_sibling()
    if step_h3 is not None:
        num_el = step_h3.select_one(".h3-n")
        if num_el is not None:
            num_el.string = "9.4"
    if has_summary:
        return
    # 导语：4.1 一句话定性原文
    lead = ""
    h = _h3_by_text(soup, "一句话定性")
    if h is not None:
        p = h.find_next_sibling("p")
        if p is not None:
            lead = inner(p)
    fv = soup.select_one(".final-verdict")
    if not lead and fv is not None:
        fm = fv.select_one(".fv-main")
        if fm is not None:
            lead = inner(fm)
    # 条目：结论总结已有正文（整件事怎么走到现在 + 关键几处）
    items = []
    if fv is not None:
        for part in fv.select(".fv-part"):
            ph = txt(part.select_one(".fv-h"))
            if "整件事" in ph:
                t = part.select_one(".fv-t")
                if t is not None and inner(t):
                    items.append(inner(t))
            elif "关键" in ph:
                lis = [inner(li) for li in part.select("li") if inner(li)]
                if lis:
                    items.append(lis[0])
                    if len(lis) >= 3:
                        items.append(lis[2])
                    elif len(lis) >= 2:
                        items.append(lis[1])
                break
    if not items and fv is not None:
        t = fv.select_one(".fv-t")
        if t is not None and inner(t):
            items.append(inner(t))
    if not lead and items:
        lead = items[0]
    if not (lead or items):
        return
    sec = soup_of(summary_html("9.3", lead, items[:3]))
    if sec is None:
        return
    if step_h3 is not None:
        step_h3.insert_before(sec)
    else:
        boards = h2.find_next_siblings(class_="art-board--bi")
        if boards:
            boards[-1].insert_after(sec)
        else:
            h2.insert_after(sec)


def _disclaimer_inner(soup):
    foot = soup.select_one(".end-note footer")
    if foot is not None:
        m = re.search(r"以上内容属传统术数文化研习.*", txt(foot))
        if m:
            return esc(m.group(0))
    return esc("以上内容属传统术数文化研习，仅供娱乐与文化参考，不构成医疗、法律、投资、"
               "婚姻等任何专业决策依据。重大事项请咨询相应专业人士、理性判断。")


def _risk_key(label):
    if any(w in label for w in ("边界", "只记录", "只到")):
        return "landing"
    if any(w in label for w in ("声明", "风险", "分歧", "局限")):
        return "counter"
    return "default"


def _risk_entries_from_dl(dl):
    entries = []
    for r in dl.select(".def-row"):
        k = txt(r.select_one(".def-k")).strip()
        v_el = r.select_one(".def-v")
        vh = inner(v_el).strip() if v_el is not None else ""
        if not (k or vh):
            continue
        if k:
            entries.append({"label": k, "text": vh, "key": _risk_key(k)})
        else:
            entries.append({"text": vh})
    return entries


def _risk_entries_from_box(box):
    entries = []
    for sec in box.select(".fs-bd"):
        hb = sec.find("header")
        k = txt(hb).strip() if hb is not None else ""
        body = sec.select_one(".fs-bd-body")
        p = body.select_one(".fs-bd-p") if body is not None else None
        vh = inner(p).strip() if p is not None else (inner(body).strip() if body is not None else "")
        if not (k or vh):
            continue
        if k:
            entries.append({"label": k, "text": vh, "key": _risk_key(k)})
        else:
            entries.append({"text": vh})
    return entries


def _bound(soup):
    """风险边界：旧 def-list.bound / fs-bound → 金标 verdict-card + art-note-line（根类保留 fs-bound）。"""
    disclaimer = _disclaimer_inner(soup)
    for dl in list(soup.select("div.def-list.bound")):
        entries = _risk_entries_from_dl(dl)
        if not entries:
            continue
        nodes = frag(risk_html(entries, root_cls="fs-bound", disclaimer=disclaimer))
        for node in nodes:
            dl.insert_before(node)
        dl.decompose()
    for box in list(soup.select("div.fs-bound")):
        entries = _risk_entries_from_box(box)
        if not entries:
            continue
        nodes = frag(risk_html(entries, root_cls="fs-bound", disclaimer=disclaimer))
        for node in nodes:
            box.insert_before(node)
        box.decompose()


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
            return any(c.startswith(("fs-", "at-", "art-", "zw-", "qz-", "qm-", "mh-", "lj-", "ly-", "bz-"))
                       for c in cls)

        if all(_ok(k) for k in kids):
            for k in list(kids):
                if "tbl-cap" in (k.get("class") or []):
                    k.decompose()
                    continue
                tb.insert_before(k)
            tb.decompose()


def polish(soup):
    """风水 v2：专属图鉴统一题头与重排，接管 def-list / art-ledger / at-grades / at-stages / zw-impact / tb 旧壳。"""
    _pan(soup)
    _legend(soup)
    _existing_caps(soup)
    _grade(soup)
    _impact(soup)
    _ledgers(soup)
    _stages(soup)
    _advice(soup)
    _summary(soup)
    _bound(soup)
    _unwrap_tb(soup)
    _fs_xk(soup)
    _fs_v3(soup)


# ==== 风水专属：流年飞星盘（fs-fly）与玄空飞星盘（fs-xk）—— 九宫纸本罗盘版式 =====
from ._common import cards_of, esc, inner, insert_after_impact, pick_card, soup_of, txt

CSS_FS_XK = r"""
/* ===== 风水：流年飞星盘（fs-fly）+ 玄空飞星盘（fs-xk）—— 同一套九宫纸本：题签 + 宫格 + 水印星号 ===== */
body .fs-fly{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;overflow:hidden!important}
body .fs-fly .fs-fly-cap{grid-column:1/-1!important;display:flex!important;align-items:center!important;gap:2.6mm!important;padding:2.4mm 4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .fs-fly .fs-fl-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:7.2mm!important;height:7.2mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;line-height:1!important}
body .fs-fly .fs-fl-ct{display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important}
body .fs-fly .fs-fl-ct b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-fly .fs-fl-ct span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body .fs-fly .fs-fcell{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.5mm!important;min-width:0!important;min-height:32mm!important;padding:3.6mm 4mm 3.4mm!important;background:#fff!important;border:0!important;overflow:hidden!important}
body .fs-fly .fs-fcell.ji{box-shadow:inset 0 1.6pt 0 var(--jade-deep)!important}
body .fs-fly .fs-fcell.xiong{box-shadow:inset 0 1.6pt 0 var(--cinnabar)!important}
body .fs-fly .fs-fcell.center{background:#FCFBF8!important;box-shadow:inset 0 1.6pt 0 var(--ochre)!important}
body .fs-fly .fs-fcell-wm{position:absolute!important;right:2mm!important;bottom:-2.6mm!important;font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;line-height:1!important;color:rgba(28,25,22,.055)!important;pointer-events:none!important}
body .fs-fly .fs-fcell-h{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:1.6mm!important}
body .fs-fly .fs-fcell-h b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-fly .fs-fcell-h span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.4!important}
body .fs-fly .fs-fcell-star{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:1.4mm!important}
body .fs-fly .fs-fcell-star b{font-family:var(--serif)!important;font-size:20pt!important;font-weight:700!important;line-height:1!important;color:var(--ink)!important}
body .fs-fly .fs-fcell.ji .fs-fcell-star b{color:var(--jade-deep)!important}
body .fs-fly .fs-fcell.xiong .fs-fcell-star b{color:var(--cinnabar)!important}
body .fs-fly .fs-fcell.center .fs-fcell-star b{color:var(--ochre)!important}
body .fs-fly .fs-fcell-star span{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;letter-spacing:.03em!important;color:var(--ink2)!important;line-height:1.4!important}
body .fs-fly .fs-fcell-wx{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:1.6mm!important}
body .fs-fly .fs-fcell-wx em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.04em!important;padding:.1mm 1.2mm!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;line-height:1.5!important}
body .fs-fly .fs-fcell.ji .fs-fcell-wx em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .fs-fly .fs-fcell.xiong .fs-fcell-wx em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .fs-fly .fs-fcell.center .fs-fcell-wx em{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .fs-fly .fs-fcell-wx span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;color:var(--muted)!important;line-height:1.5!important}
body .fs-fly .fs-fcell p{position:relative!important;z-index:1!important;margin:auto 0 0!important;font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .fs-xk{margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .fs-xk .fs-xk-cap{display:flex!important;align-items:center!important;gap:2.6mm!important;padding:2.4mm 4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .fs-xk .fs-xk-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:7.2mm!important;height:7.2mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;line-height:1!important}
body .fs-xk .fs-xk-ct{display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important}
body .fs-xk .fs-xk-ct b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-xk .fs-xk-ct span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body .fs-xk .fs-xk-meta{display:flex!important;flex-wrap:wrap!important;gap:2mm 5mm!important;align-items:baseline!important;padding:2.8mm 4mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .fs-xk .fs-xk-tag{display:inline-flex!important;align-items:baseline!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:9pt!important;line-height:1.5!important;color:var(--ink)!important;white-space:nowrap!important}
body .fs-xk .fs-xk-tag i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--faint)!important}
body .fs-xk .fs-xk-tag b{font-weight:700!important;color:var(--ink)!important;border:.5pt solid var(--line2)!important;padding:.1mm 1.8mm!important}
body .fs-xk .fs-xk-tag.ji b{color:var(--jade-deep)!important;border-color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .fs-xk .fs-xk-tag.xiong b{color:var(--cinnabar)!important;border-color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .fs-xk .fs-xk-tag.zhong b{color:var(--ochre)!important;border-color:var(--ochre)!important;background:var(--ochre-soft)!important}
body .fs-xk .fs-xk-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .fs-xk .fs-xk-cell{position:relative!important;display:flex!important;flex-direction:column!important;gap:3.2mm!important;min-width:0!important;min-height:33mm!important;padding:4mm 4mm 3.6mm!important;background:#fff!important}
body .fs-xk .fs-xk-cell.center{background:#FCFBF8!important}
body .fs-xk .fs-xk-cell.zuo{background:#FEFCF9!important;box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .fs-xk .fs-xk-cell.xiang{background:#FAFDFC!important;box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .fs-xk .fs-xk-cell.zuo.xiang{background:#FEFCF9!important;box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .fs-xk .fs-xk-hd{display:flex!important;align-items:baseline!important;gap:1.6mm!important;min-width:0!important}
body .fs-xk .fs-xk-pal{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;line-height:1.25!important;color:var(--ink)!important}
body .fs-xk .fs-xk-sub{font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.4!important}
body .fs-xk .fs-xk-badge{font-style:normal!important;margin-left:auto!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;line-height:1.5!important;color:#fff!important;padding:.1mm 1.2mm!important;letter-spacing:.08em!important}
body .fs-xk .fs-xk-badge.zuo{background:var(--fox-deep)!important}
body .fs-xk .fs-xk-badge.xiang{background:var(--jade-deep)!important}
body .fs-xk .fs-xk-nums{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:0!important;background:#FCFBF8!important;border:.5pt solid var(--line)!important}
body .fs-xk .fs-xk-nums.solo{grid-template-columns:minmax(0,1fr)!important}
body .fs-xk .fs-xk-n{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;gap:1.2mm!important;min-width:0!important;padding:2.4mm .8mm 2.2mm!important;background:transparent!important;border-left:.5pt solid var(--line)!important}
body .fs-xk .fs-xk-n:first-child{border-left:0!important}
body .fs-xk .fs-xk-n i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important;line-height:1.2!important}
body .fs-xk .fs-xk-n b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:800!important;letter-spacing:.06em!important;line-height:1.15!important;color:var(--ink2)!important;white-space:nowrap!important}
body .fs-xk .fs-xk-dang{position:absolute!important;top:1mm!important;right:1mm!important;display:inline-grid!important;place-items:center!important;width:3.6mm!important;height:3.6mm!important;background:var(--fox-deep)!important;color:#fff!important;font-style:normal!important;font-family:var(--serif)!important;font-size:5.6pt!important;font-weight:700!important;line-height:1!important}
body .fs-xk .fs-xk-n.xk-wx-shui b{color:var(--wx-shui-c)!important}
body .fs-xk .fs-xk-n.xk-wx-mu b{color:var(--wx-mu-c)!important}
body .fs-xk .fs-xk-n.xk-wx-huo b{color:var(--wx-huo-c)!important}
body .fs-xk .fs-xk-n.xk-wx-tu b{color:var(--wx-tu-c)!important}
body .fs-xk .fs-xk-n.xk-wx-jin b{color:var(--wx-jin-c)!important}
body .fs-xk .fs-xk-n.hot{background:var(--fox-soft)!important}
body .fs-xk .fs-xk-n.hot b{color:var(--fox-deep)!important}
body .fs-xk .fs-xk-n.xiang.hot{background:var(--jade-soft)!important}
body .fs-xk .fs-xk-n.xiang.hot b{color:var(--jade-deep)!important}
body .fs-xk .fs-xk-foot{display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:1.6mm 5mm!important;padding:2.6mm 4mm!important;background:#FCFBF8!important;border-top:.5pt solid var(--line)!important}
body .fs-xk .fs-xk-foot span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body .fs-xk .fs-xk-foot i{display:inline-block!important;width:1.8mm!important;height:1.8mm!important;background:var(--line2)!important}
body .fs-xk .fs-xk-foot .lg-yun i{background:var(--ink)!important}
body .fs-xk .fs-xk-foot .lg-shan i{background:var(--fox-deep)!important}
body .fs-xk .fs-xk-foot .lg-xiang i{background:var(--jade-deep)!important}
body .fs-xk .fs-xk-foot .lg-hot{color:var(--fox-deep)!important}
body .fs-xk .fs-xk-foot .lg-hot i{background:var(--fox)!important}
@media (max-width:760px){
 body .fs-fly .fs-fcell,body .fs-xk .fs-xk-cell{padding:2.8mm 2.6mm!important;min-height:0!important;gap:1.8mm!important}
 body .fs-fly .fs-fcell-star b{font-size:16pt!important}
 body .fs-xk .fs-xk-pal{font-size:10.6pt!important}
 body .fs-xk .fs-xk-n{padding:2mm .4mm 1.8mm!important}
 body .fs-xk .fs-xk-n b{font-size:9.4pt!important;letter-spacing:0!important}
}
"""

_XK_MAP_RE = re.compile(r"([乾兑艮离坎坤震巽中])\s*(\d)")
_XK_ORDER = ("巽", "离", "坤", "震", "中", "兑", "艮", "坎", "乾")
_XK_DIR = {"巽": "东南", "离": "正南", "坤": "西南", "震": "正东", "中": "中宫",
           "兑": "正西", "艮": "东北", "坎": "正北", "乾": "西北"}
_XK_STAR_WX = {"1": "shui", "2": "tu", "3": "mu", "4": "mu", "5": "tu",
               "6": "jin", "7": "jin", "8": "tu", "9": "huo"}
_XK_ZHI = "子丑寅卯辰巳午未申酉戌亥"
_XK_ZHI2PAL = {"子": "坎", "丑": "艮", "寅": "艮", "卯": "震", "辰": "巽", "巳": "巽",
               "午": "离", "未": "坤", "申": "坤", "酉": "兑", "戌": "乾", "亥": "乾"}
_XK_CN = {"0": "〇", "1": "一", "2": "二", "3": "三", "4": "四",
          "5": "五", "6": "六", "7": "七", "8": "八", "9": "九"}
_XK_NAME = {"1": "贪狼", "2": "巨门", "3": "禄存", "4": "文曲", "5": "廉贞",
            "6": "武曲", "7": "破军", "8": "左辅", "9": "右弼"}


def _xk_cn(s):
    return "".join(_XK_CN.get(c, c) for c in str(s))


def _xk_map(text):
    return {m.group(1): m.group(2) for m in _XK_MAP_RE.finditer(text or "")}


def _xk_tone(geju):
    if any(k in geju for k in ("旺山旺向", "双星到坐")):
        return "ji"
    if "上山下水" in geju:
        return "xiong"
    return "zhong"


def _xk_zhi_palace(text):
    for ch in text or "":
        if ch in _XK_ZHI:
            return _XK_ZHI2PAL.get(ch, "")
    return ""


def _fs_fly_redesign(soup):
    """1.4 流年飞星重排为「流年星曜 · 九宫星谱」：以星名为纲（贪狼…右弼），不显示星号数字；星官雅称 + 五行彩签 + 方签 + 图注。"""
    root = soup.select_one(".fs-fly")
    if root is None or root.select_one(".fs-fly-cap") is not None:
        return
    cells = root.select(".fs-fcell")
    if not cells:
        return
    cap_b = root.select_one(".fs-cap b")
    cap_s = root.select_one(".fs-cap span")
    title = txt(cap_b) or "流年飞星 · 当年动态盘"
    sub = txt(cap_s) or ""
    sub = re.sub(r"\s*[—\-]+\s*一白至九紫", "", sub).replace("一白至九紫", "").strip(" ·—-")
    if not sub:
        sub = "玄空九星飞布九宫 · 吉凶逐年换位"
    if "星名" not in sub:
        sub += " · 以星名为纲"
    out = ['<div class="fs-fly-cap fs-bd-cap"><span class="fs-fl-seal">飞</span>'
           f'<div class="fs-fl-ct"><b>{esc(title)}</b><span>{esc(sub)}</span></div></div>']
    tags = {"巨门": ("病符", "bing"), "文曲": ("文昌", "wen"), "廉贞": ("大煞", "sha"),
            "武曲": ("权星", "quan"), "左辅": ("旺星", "wang"), "右弼": ("旺星", "wang")}
    for cell in cells:
        cls = [c for c in (cell.get("class") or []) if c != "fs-fcell"]
        place = txt(cell.select_one(".fs-fcell-h b"))
        star_raw = txt(cell.select_one(".fs-fcell-star"))
        m = re.match(r"^([一二三四五六七八九])(.*)$", star_raw)
        num = m.group(1) if m else ""
        rest = m.group(2) if m else star_raw
        key2 = (num + rest[:1]) if num else ""
        info = _FS_FLY_INFO.get(key2)
        name = info[1] if info else (rest[:2] or rest)
        wx = info[2] if info else ""
        jx = info[3] if info else txt(cell.select_one(".fs-fcell-wx em"))
        epi = info[4] if info else ""
        meaning = inner(cell.find("p"))
        wm = name[-1:] if name else ""
        fx = _FS_FLY_WX.get(wx, "")
        tag_html = ""
        tg = tags.get(name)
        if tg and "center" not in cls:
            tag_html = f'<em class="fs-fcell-tag t-{tg[1]}">{tg[0]}</em>'
        extra_cls = (" fs-fly-" + fx) if fx else ""
        out.append(
            f'<article class="fs-fcell {" ".join(cls)}{extra_cls}" data-star="{esc(name)}" data-wx="{esc(wx)}">'
            + (f'<span class="fs-fcell-wm" aria-hidden="true">{esc(wm)}</span>' if wm else "")
            + f'<div class="fs-fcell-h"><b>{esc(place)}</b>{tag_html}'
              f'<span class="fs-fcell-flymark">流年星</span></div>'
              f'<div class="fs-fcell-star"><b>{esc(name)}</b>'
              + (f'<span class="fs-fcell-epi">{esc(epi)}</span>' if epi else "")
              + f'</div>'
              f'<div class="fs-fcell-wx"><em>{esc(jx)}</em>'
              + (f'<span class="fs-wx {_FS_WX_CLS.get(wx, "")}">{esc(wx)}</span>' if wx else "")
              + f'<span class="fs-fcell-wxlabel">五行 · {esc(wx)}</span></div>'
              f'<p>{meaning}</p></article>')
    out.append(
        '<div class="fs-fly-foot">'
        '<span><i>盘</i>上南下北 · 左东右西（洛书九宫）</span>'
        '<span><i>读</i>以星名为纲——贪狼、巨门、禄存、文曲、廉贞、武曲、破军、左辅、右弼</span>'
        '<span><i>符</i>青玉吉 · 朱砂凶 · 橙金中宫 · 旺星与煞另标</span></div>')
    node = soup_of('<div class="fs-fly" data-fs3="1">%s</div>' % "".join(out))
    if node is not None:
        root.replace_with(node)


def _fs_xk(soup):
    """解析 F 表玄空六卡 → 九宫纸本「玄空飞星盘」，放在 1.4 fs-fly 之后（独立成盘，不嵌套）。"""
    _fs_fly_redesign(soup)
    if soup.select_one(".fs-xk"):
        return
    cards = cards_of(soup)
    if not cards:
        return
    yy = pick_card(cards, "玄空元运")
    zx = pick_card(cards, "玄空坐向")
    gj = pick_card(cards, "玄空格局")
    yun = pick_card(cards, "玄空运星")
    shan = pick_card(cards, "玄空山星")
    xiang = pick_card(cards, "玄空向星")
    if not any((yun, shan, xiang)):
        return
    m_yun = _xk_map(yun["val"]) if yun else {}
    m_shan = _xk_map(shan["val"]) if shan else {}
    m_xiang = _xk_map(xiang["val"]) if xiang else {}
    dang = ""
    if yy is not None:
        m = re.search(r"([一二三四五六七八九1-9])运", yy["val"])
        if m:
            dang = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
                    "六": "6", "七": "7", "八": "8", "九": "9"}.get(m.group(1), m.group(1))
    zuo_pal = _xk_zhi_palace(zx["val"].split("向")[0] if zx and "向" in zx["val"] else "") if zx else ""
    xiang_pal = _xk_zhi_palace(zx["val"].split("向", 1)[1] if zx and "向" in zx["val"] else "") if zx else ""
    cells = []
    for pal in _XK_ORDER:
        y = m_yun.get(pal, "")
        s = m_shan.get(pal, "")
        x = m_xiang.get(pal, "")
        cls = ["fs-xk-cell"]
        badge = ""
        if pal == "中":
            cls.append("center")
        else:
            if pal == zuo_pal:
                cls.append("zuo")
                badge += '<em class="fs-xk-badge zuo">坐</em>'
            if pal == xiang_pal:
                cls.append("xiang")
                badge += '<em class="fs-xk-badge xiang">向</em>'

        def _pair(label, val, kind):
            if not val:
                return f'<span class="fs-xk-n {kind}"><i>{label}</i><b>—</b></span>'
            hot = " hot" if val == dang else ""
            wx = " xk-wx-" + _XK_STAR_WX.get(val, "") if _XK_STAR_WX.get(val) else ""
            star = _XK_NAME.get(val, _XK_CN.get(val, val))
            dang_html = '<em class="fs-xk-dang" aria-label="当令">令</em>' if hot else ""
            return (f'<span class="fs-xk-n {kind}{wx}{hot}" data-star="{esc(star)}"><i>{label}</i>'
                    f'<b>{esc(star)}</b>{dang_html}</span>')
        if pal == "中":
            nums = '<div class="fs-xk-nums solo">' + _pair("运星入中", y, "yun") + '</div>'
        else:
            nums = ('<div class="fs-xk-nums">'
                    f'{_pair("运", y, "yun")}{_pair("山", s, "shan")}{_pair("向", x, "xiang")}'
                    '</div>')
        cells.append(
            f'<article class="{" ".join(cls)}">'
            f'<div class="fs-xk-hd"><span class="fs-xk-pal">{pal}</span>'
            f'<span class="fs-xk-sub">{_XK_DIR.get(pal, "")}</span>{badge}</div>{nums}</article>')
    meta = []
    if yy is not None:
        meta.append(f'<span class="fs-xk-tag"><i>元运</i><b>{esc(_xk_cn(yy["val"]))}</b></span>')
    if zx is not None:
        meta.append(f'<span class="fs-xk-tag"><i>坐向</i><b>{esc(zx["val"])}</b></span>')
    if gj is not None:
        meta.append(f'<span class="fs-xk-tag {_xk_tone(gj["val"])}"><i>格局</i>'
                    f'<b>{esc(gj["val"])}</b></span>')
    foot = ['<span class="lg-yun"><i></i>运盘 · 星入中顺飞</span>',
            '<span class="lg-shan"><i></i>山盘 · 坐山宫起</span>',
            '<span class="lg-xiang"><i></i>向盘 · 向首宫起</span>']
    if dang:
        foot.append(f'<span class="lg-hot"><i></i>当令星 {esc(_XK_NAME.get(dang, ""))}</span>')
    if zuo_pal:
        foot.append(f'<span>坐山 · {esc(zuo_pal)}宫</span>')
    if xiang_pal:
        foot.append(f'<span>向首 · {esc(xiang_pal)}宫</span>')
    sub = "三元九运下卦 · 运盘 / 山盘 / 向盘"
    node = soup_of(
        '<div class="fs-xk" data-fs3="1"><div class="fs-xk-cap fs-bd-cap"><span class="fs-xk-seal">玄</span>'
        f'<div class="fs-xk-ct"><b>玄空飞星 · 三元九运盘</b><span>{esc(sub)}</span></div></div>'
        f'<div class="fs-xk-meta">{"".join(meta)}</div>'
        f'<div class="fs-xk-grid">{"".join(cells)}</div>'
        f'<div class="fs-xk-foot">{"".join(foot)}</div></div>')
    if node is None:
        return
    anchor = soup.select_one(".fs-fly")
    if anchor is not None:
        anchor.insert_after(node)
    else:
        insert_after_impact(soup, node)


# ==========================================================================
# 风水 v3 典藏重设计（2026-12-20）：九宫纸本罗盘 × 双层合盘
# 仅风水注入；未来全部风水报告自动生效（polish 末尾 _fs_v3，幂等 data-fs3）
# ==========================================================================

_FS_GUA_OF = {
    "正东": "震", "东南": "巽", "正南": "离", "西南": "坤",
    "正西": "兑", "西北": "乾", "正北": "坎", "东北": "艮",
    "中宫": "中", "中央": "中",
}
_FS_YOU_INFO = {
    "生气": ("大吉", "木"), "天医": ("大吉", "土"), "延年": ("大吉", "金"),
    "伏位": ("吉", "木"), "绝命": ("大凶", "金"), "五鬼": ("凶", "火"),
    "六煞": ("凶", "水"), "祸害": ("凶", "土"),
}
_FS_FLY_INFO = {
    "一白": ("一", "贪狼", "水", "吉", "天枢"), "二黑": ("二", "巨门", "土", "凶", "天璇"),
    "三碧": ("三", "禄存", "木", "凶", "天玑"), "四绿": ("四", "文曲", "木", "吉", "天权"),
    "五黄": ("五", "廉贞", "土", "大凶", "玉衡"), "六白": ("六", "武曲", "金", "吉", "开阳"),
    "七赤": ("七", "破军", "金", "凶", "摇光"), "八白": ("八", "左辅", "土", "大吉", "洞明"),
    "九紫": ("九", "右弼", "火", "大吉", "隐元"),
}
_FS_STAR_NAME = {"一": "贪狼", "二": "巨门", "三": "禄存", "四": "文曲", "五": "廉贞",
                 "六": "武曲", "七": "破军", "八": "左辅", "九": "右弼"}
_FS_STAR_RENAME = (
    ("一白贪狼", "贪狼"), ("二黑巨门", "巨门"), ("三碧禄存", "禄存"), ("四绿文曲", "文曲"),
    ("五黄廉贞", "廉贞"), ("六白武曲", "武曲"), ("七赤破军", "破军"), ("八白左辅", "左辅"),
    ("九紫右弼", "右弼"),
    ("一白", "贪狼"), ("二黑", "巨门"), ("三碧", "禄存"), ("四绿", "文曲"), ("五黄", "廉贞"),
    ("六白", "武曲"), ("七赤", "破军"), ("八白", "左辅"), ("九紫", "右弼"),
)


def _fs_star_rename(s):
    s = s or ""
    for a, b in _FS_STAR_RENAME:
        s = s.replace(a, b)
    return s
_FS_WX_CLS = {"木": "fs-wx-mu", "火": "fs-wx-huo", "土": "fs-wx-tu",
              "金": "fs-wx-jin", "水": "fs-wx-shui"}
_FS_FLY_WX = {"木": "mu", "火": "huo", "土": "tu", "金": "jin", "水": "shui"}
_FS_DIR_PIN = {
    "子": "正北", "癸": "正北", "壬": "正北", "丑": "东北", "艮": "东北", "寅": "东北",
    "甲": "正东", "卯": "正东", "乙": "正东", "辰": "东南", "巽": "东南", "巳": "东南",
    "丙": "正南", "午": "正南", "丁": "正南", "未": "西南", "坤": "西南", "申": "西南",
    "庚": "正西", "酉": "正西", "辛": "正西", "戌": "西北", "乾": "西北", "亥": "西北",
}
_FS_LUOSHU = ("东南", "正南", "西南", "正东", "正西", "东北", "正北", "西北")
_FS_CAP_SEAL = {
    "fs-pan": "罗", "fs-legend": "读", "fs-you": "宅", "fs-sha": "煞", "fs-impact": "权",
    "fs-sects": "派", "fs-diffs": "异", "fs-overlay": "断", "fs-basis": "据",
    "fs-grade": "阶", "fs-scores": "分", "fs-certs": "鉴", "fs-stages": "运", "fs-todo": "行",
}


def _fs_zh(s):
    return re.sub(r"[^\u4e00-\u9fa5]", "", s or "")


def _fs_jx_cls(jx):
    j = _fs_zh(jx)
    if "大凶" in j:
        return "jx-daxiong"
    if "凶" in j:
        return "jx-xiong"
    if "大吉" in j:
        return "jx-daji"
    if "吉" in j:
        return "jx-ji"
    return ""


def _fs_tone(jx):
    j = _fs_zh(jx)
    if "凶" in j:
        return "xiong"
    if "吉" in j:
        return "ji"
    return ""


def _fs_wx_html(wx, cls="fs-wx"):
    w = _fs_zh(wx)[:1]
    if not w:
        return ""
    return f'<span class="{cls} {_FS_WX_CLS.get(w, "")}">{esc(w)}</span>'


def _fs_cap_parts(cap):
    if cap is None:
        return "", ""
    b = cap.find("b", recursive=False)
    sp = cap.find("span", recursive=False)
    return (txt(b), txt(sp))


def _fs_cap_html(seal, title, sub):
    return (f'<div class="fs-cap fs-bd-cap"><span class="fs-bd-seal">{esc(seal)}</span>'
            f'<div class="fs-bd-ct"><b>{esc(title)}</b><span>{esc(sub)}</span></div></div>')


def _caps_v3(soup):
    """统一风水题头：墨方印（按组件取字）+ 衬线题 + 副标。"""
    for cap in list(soup.select(".fs-cap")):
        if "fs-bd-cap" in (cap.get("class") or []):
            continue
        par = cap.parent
        if par is not None and par.name == "figure":
            continue
        pcls = (par.get("class") or []) if par is not None else []
        seal = ""
        for c in pcls:
            if c in _FS_CAP_SEAL:
                seal = _FS_CAP_SEAL[c]
                break
        if not seal:
            continue
        title, sub = _fs_cap_parts(cap)
        if not title and not sub:
            continue
        new = soup_of(_fs_cap_html(seal, title, sub))
        if new is not None:
            cap.replace_with(new)


def _pan_v3(soup):
    """1.2 盘图：九宫双层罗盘——题头墨印 + 四格盘眼 + 3×3 双层宫格 + 三列图注。"""
    fig = soup.select_one("figure.pan-card.fs-pan")
    if fig is None or fig.get("data-fs3") == "1":
        return
    grid = fig.select_one(".palace-grid")
    if grid is None:
        return
    old_cells = grid.select(".palace")
    if not old_cells:
        return
    cap_el = fig.find("figcaption", recursive=False)
    title, sub = _fs_cap_parts(cap_el)
    title = title or "九宫飞星盘"
    sub = sub or "游年九星 × 流年飞星"
    foot_el = fig.select_one(".pan-foot")
    foot_txts = [txt(sp) for sp in foot_el.select("span")] if foot_el is not None else []
    info = next((t for t in foot_txts if not re.match(r"^\s*(读法|符号)\s*[：:]", t)), "")
    read = next((re.sub(r"^\s*读法\s*[：:]\s*", "", t)
                 for t in foot_txts if re.match(r"^\s*读法\s*[：:]", t)), "")
    symbol = next((re.sub(r"^\s*符号\s*[：:]\s*", "", t)
                   for t in foot_txts if re.match(r"^\s*符号\s*[：:]", t)), "")
    parts = [x.strip() for x in re.split(r"[·・]", info) if x.strip()]
    pei = next((x for x in parts if "相配" in x or "不配" in x), "")
    zhai = next((x for x in parts if "宅" in x and x != pei), "")
    ming = next((x for x in parts if "命" in x and x != pei and x != zhai), "")

    def _split_paren(s):
        m = re.match(r"^([^（(]+)[（(]([^）)]+)[）)]", s or "")
        return (m.group(1).strip(), m.group(2).strip()) if m else ((s or "").strip(), "")

    zhai_name, zhai_sub = _split_paren(zhai)
    ming_name, ming_sub = _split_paren(ming)
    cards = cards_of(soup)
    c_zx = pick_card(cards, "坐向")
    c_mg = pick_card(cards, "命卦")
    c_zx_val = c_zx["val"] if c_zx else ""
    c_mg_val = c_mg["val"] if c_mg else ""
    if not c_zx_val:
        c_xkzx = pick_card(cards, "玄空坐向")
        if c_xkzx:
            c_zx_val = c_xkzx["val"]
    zuo_dir = xiang_dir = ""
    mzx = re.search(r"([子丑寅卯辰巳午未申酉戌亥])\s*山\s*([子丑寅卯辰巳午未申酉戌亥])\s*向", c_zx_val)
    if mzx is None:
        mzx = re.search(r"坐([子丑寅卯辰巳午未申酉戌亥])\s*向([子丑寅卯辰巳午未申酉戌亥])", c_zx_val)
    if mzx:
        zuo_dir = _FS_DIR_PIN.get(mzx.group(1), "")
        xiang_dir = _FS_DIR_PIN.get(mzx.group(2), "")

    def _split_layers(cell):
        you = fly = ""
        extras = []
        for x in cell.select(".p-x"):
            t = _fs_zh(txt(x))
            if not you:
                hit = next((k for k in _FS_YOU_INFO if k in t), "")
                if hit:
                    you = hit
                    continue
            if not fly:
                hit = next((k for k in _FS_FLY_INFO if k in t), "")
                if hit:
                    fly = hit
                    continue
            if t and t not in extras:
                extras.append(t)
        return you, fly, extras

    def _extra_html(extras):
        if not extras:
            return ""
        return ('<div class="fs-lp-extra"><i class="fs-lp-k">记</i>'
                + "".join(f'<span>{esc(x)}</span>' for x in extras) + '</div>')

    cells_html = []
    for cell in old_cells:
        dir_name = txt(cell.select_one(".p-name")).strip()
        gua = _FS_GUA_OF.get(dir_name, "")
        you, fly, extras = _split_layers(cell)
        if not gua or gua == "中":
            cfly = ""
            if fly:
                _num, _fn, wx, jx, _epi = _FS_FLY_INFO[fly]
                cfly = (f'<span class="fs-lp-cfly"><i>中宫流年</i><b>{esc(_fn)}</b>'
                        f'{_fs_wx_html(wx)}<em class="fs-lp-jx {_fs_jx_cls(jx)}">{esc(jx)}</em></span>')
            csub = " · ".join(x for x in (zhai_sub, ming_sub) if x)
            cmatch = pei
            cells_html.append(
                f'<div class="palace fs-lp-cell fs-lp-center center" data-dir="中宫">'
                f'<span class="fs-lp-wm" aria-hidden="true">中</span>'
                f'<i class="fs-lp-cseal">宅</i>'
                f'<b class="fs-lp-cname">{esc(zhai_name or "本宅")}</b>'
                f'<span class="fs-lp-csub">{esc(csub or "游年静态盘")}</span>'
                + (f'<em class="fs-lp-cmatch">{esc(cmatch)}</em>' if cmatch else "")
                + cfly + _extra_html(extras) + '</div>')
            continue
        pins = ""
        if dir_name == zuo_dir:
            pins += '<em class="fs-lp-pin zuo">坐</em>'
        if dir_name == xiang_dir:
            pins += '<em class="fs-lp-pin xiang">向</em>'
        you_html = ""
        if you:
            jx, wx = _FS_YOU_INFO[you]
            you_html = (
                f'<div class="fs-lp-layer fs-lp-you {_fs_tone(jx)}"><i class="fs-lp-k">游年</i>'
                f'<b class="fs-lp-star">{esc(you)}</b>{_fs_wx_html(wx)}'
                f'<em class="fs-lp-jx {_fs_jx_cls(jx)}">{esc(jx)}</em></div>')
        fly_html = ""
        if fly:
            _num, _fn, wx, jx, _epi = _FS_FLY_INFO[fly]
            fly_html = (
                f'<div class="fs-lp-layer fs-lp-fly {_fs_tone(jx)}"><i class="fs-lp-k">流年</i>'
                f'<b class="fs-lp-star">{esc(_fn)}</b>{_fs_wx_html(wx)}'
                f'<em class="fs-lp-jx {_fs_jx_cls(jx)}">{esc(jx)}</em></div>')
        ty = _fs_tone(_FS_YOU_INFO[you][0]) if you else ""
        tf = _fs_tone(_FS_FLY_INFO[fly][3]) if fly else ""
        tone = "mix" if (ty and tf and ty != tf) else (ty or tf)
        cls = "palace fs-lp-cell" + ((" " + tone) if tone else "")
        cells_html.append(
            f'<article class="{cls}" data-dir="{esc(dir_name)}" data-gua="{esc(gua)}">'
            f'<span class="fs-lp-wm" aria-hidden="true">{esc(gua)}</span>'
            f'<header class="fs-lp-hd"><b class="fs-lp-dir">{esc(dir_name)}</b>'
            f'<span class="fs-lp-gua">{esc(gua)}宫</span>{pins}</header>'
            f'{you_html}{fly_html}{_extra_html(extras)}</article>')

    metas = []
    if c_zx_val:
        metas.append(("坐向", c_zx_val, False))
    if zhai:
        metas.append(("宅型", zhai, False))
    if ming:
        metas.append(("命卦", ming, False))
    elif c_mg_val:
        metas.append(("命卦", c_mg_val, False))
    if pei:
        metas.append(("宅命", pei, True))
    if not metas and info:
        metas.append(("盘眼", info, False))
    metas.append(("方位", "上南下北 · 左东右西", False))
    meta_html = ('<div class="fs-lp-meta">' + "".join(
        f'<div class="fs-lp-m{" is-key" if key else ""}"><i>{esc(lab)}</i><b>{esc(val)}</b></div>'
        for lab, val, key in metas) + '</div>') if metas else ""

    foot_items = []
    if info:
        foot_items.append(("盘眼", info))
    if read:
        foot_items.append(("读法", read + "；方位按洛书九宫：上南下北、左东右西"))
    if symbol:
        foot_items.append(("符号", symbol))
    if not foot_items:
        foot_items.append(("盘眼", "九宫双层盘 · 游年 × 流年"))
    foot_html = ('<div class="pan-foot fs-pan-foot" data-fs3="1">' + "".join(
        f'<div class="fs-lp-f"><i>{esc(k)}</i><p>{esc(v)}</p></div>'
        for k, v in foot_items) + '</div>')

    new = soup_of(
        '<figure class="pan-card fs-pan fs-luopan" data-fs3="1">'
        f'<figcaption class="pan-cap fs-cap fs-bd-cap"><span class="fs-bd-seal">罗</span>'
        f'<div class="fs-bd-ct"><b>{esc(title)}</b><span>{esc(sub)}</span></div></figcaption>'
        + meta_html
        + f'<div class="palace-grid fs-lp-grid">{"".join(cells_html)}</div>'
        + foot_html + '</figure>')
    if new is not None:
        fig.replace_with(new)


def _you_v3(soup):
    """1.3 游年九星：八宅纸本盘——水印卦字 + 吉凶方章 + 五行彩签 + 中宫墨印。"""
    root = soup.select_one(".fs-you")
    if root is None or root.get("data-fs3") == "1":
        return
    for cell in root.select(".fs-ycell"):
        if cell.get("data-fs3") == "1":
            continue
        hd = cell.select_one(".fs-ycell-h")
        dir_name = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
        gua = _fs_zh(txt(hd.find("span")) if hd is not None and hd.find("span") is not None else "")
        gua = gua or _FS_GUA_OF.get(dir_name, "")
        jx = txt(hd.find("em")) if hd is not None and hd.find("em") is not None else ""
        star_el = cell.select_one(".fs-ycell-star")
        star = txt(star_el) if star_el is not None else ""
        p_el = cell.find("p")
        mean = inner(p_el) if p_el is not None else ""
        meta_el = cell.select_one(".fs-ycell-meta")
        if meta_el is not None:
            for sp in meta_el.find_all("span"):
                if txt(sp.select_one("i")) == "五行":
                    b = sp.find("b")
                    if b is not None:
                        wx = _fs_zh(txt(b))[:1]
                        b["class"] = ["fs-wx", _FS_WX_CLS.get(wx, "")]
        meta_html = inner(meta_el) if meta_el is not None else ""
        jx = jx or _FS_YOU_INFO.get(star, ("", ""))[0]
        old_cls = cell.get("class") or []
        tone = _fs_tone(jx) or ("xiong" if "xiong" in old_cls else ("ji" if "ji" in old_cls else ""))
        cls = "fs-ycell" + ((" " + tone) if tone else "")
        new = soup_of(
            f'<article class="{cls}" data-dir="{esc(dir_name)}" data-gua="{esc(gua)}" data-fs3="1">'
            f'<span class="fs-ycell-wm" aria-hidden="true">{esc(gua)}</span>'
            f'<div class="fs-ycell-h"><b>{esc(dir_name)}</b><span>{esc(gua)}宫</span>'
            f'<em class="fs-ycell-jx {_fs_jx_cls(jx)}">{esc(jx)}</em></div>'
            f'<div class="fs-ycell-star">{esc(star)}</div>'
            f'<p>{mean}</p>'
            f'<div class="fs-ycell-meta">{meta_html}</div></article>')
        if new is not None:
            cell.replace_with(new)
    center = root.select_one(".fs-center")
    if center is not None and center.get("data-fs3") != "1":
        lab = txt(center.find("i"))
        name = txt(center.find("b"))
        subc = txt(center.find("span"))
        newc = soup_of(
            f'<div class="fs-center" data-fs3="1"><i class="fs-center-seal">宅</i>'
            f'<i class="fs-center-k">{esc(lab or "本宅")}</i>'
            f'<b>{esc(name or "本宅")}</b><span>{esc(subc or "游年静态盘")}</span></div>')
        if newc is not None:
            center.replace_with(newc)
    root["data-fs3"] = "1"


def _sha_v3(soup):
    """1.5 煞气：朱砂/赭金顶线 + 类章 + 大号淡序号。"""
    root = soup.select_one(".fs-sha")
    if root is None or root.get("data-fs3") == "1":
        return
    for i, card in enumerate(root.select(".fs-sha-c"), 1):
        if card.get("data-fs3") == "1":
            continue
        hd = card.find("header")
        if hd is not None and hd.select_one(".fs-sha-kind") is None:
            kind = card.get("data-kind") or ("形煞" if "未勘" in txt(card) else "理煞")
            hd.insert(0, soup_of(f'<em class="fs-sha-kind">{esc(kind)}</em>'))
        card.insert(0, soup_of(f'<span class="fs-sha-no" aria-hidden="true">{i:02d}</span>'))
        card["data-fs3"] = "1"
    root["data-fs3"] = "1"


def _overlay_v3(soup):
    """4.2 方位吉凶总断：八方位按洛书九宫排成叠断盘 + 中宫统计盘眼。"""
    root = soup.select_one(".fs-overlay")
    if root is None or root.get("data-fs3") == "1":
        return
    cap_el = root.find(class_="fs-bd-cap", recursive=False)
    cap_html = str(cap_el) if cap_el is not None else _fs_cap_html(
        "断", "方位吉凶总断 · 游年叠流年", "八方逐宫：静态底子 × 当年飞星 → 叠加结论与取用")
    cells = {}
    for cell in root.select(".fs-ov"):
        hd = cell.find("header")
        dir_name = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
        tag = txt(hd.find("em")) if hd is not None and hd.find("em") is not None else ""
        if not dir_name:
            continue
        rows_html = _fs_star_rename("".join(str(r) for r in cell.select(".fs-ov-row")))
        sum_el = cell.select_one(".fs-ov-sum")
        sum_html = _fs_star_rename(inner(sum_el)) if sum_el is not None else ""
        use_el = cell.select_one(".fs-ov-use")
        use_html = _fs_star_rename(inner(use_el)) if use_el is not None else ""
        cells[dir_name] = {"tag": tag, "rows": rows_html, "sum": sum_html, "use": use_html}
    if len(cells) < 4:
        return

    def _ov_tone(tag):
        t = tag or ""
        if any(k in t for k in ("最吉", "次吉")):
            return "good"
        if any(k in t for k in ("冲突", "平", "中")):
            return "mid"
        if any(k in t for k in ("大凶", "凶")):
            return "bad"
        return "mid"

    out, counts = [], {"good": 0, "mid": 0, "bad": 0}
    for dir_name in _FS_LUOSHU:
        d = cells.get(dir_name)
        if not d:
            continue
        tone = _ov_tone(d["tag"])
        counts[tone] += 1
        gua = _FS_GUA_OF.get(dir_name, "")
        out.append(
            f'<article class="fs-ov {tone} fs-ov-cell" data-dir="{esc(dir_name)}" data-gua="{esc(gua)}">'
            f'<span class="fs-ov-wm" aria-hidden="true">{esc(gua)}</span>'
            f'<header><b>{esc(dir_name)}</b><em class="fs-ov-tag">{esc(d["tag"])}</em></header>'
            f'{d["rows"]}<p class="fs-ov-sum">{d["sum"]}</p>'
            f'<p class="fs-ov-use">{d["use"]}</p></article>')
    if not out:
        return
    hub = (
        '<div class="fs-ov-hub">'
        '<span class="fs-ov-seal">断</span>'
        '<b>叠断总盘</b><span class="fs-ov-sub">游年 × 流年</span>'
        '<div class="fs-ov-stats">'
        f'<em class="good"><i>吉</i><b>{counts["good"]}</b></em>'
        f'<em class="mid"><i>平</i><b>{counts["mid"]}</b></em>'
        f'<em class="bad"><i>凶</i><b>{counts["bad"]}</b></em>'
        '</div></div>')
    # 洛书序：东南正南西南 / 正东 中宫 正西 / 东北正北西北 → 中宫位插盘眼
    ordered = out[:4] + [hub] + out[4:]
    new = soup_of(f'<div class="fs-overlay" data-fs3="1">{cap_html}{"".join(ordered)}</div>')
    if new is not None:
        root.replace_with(new)


def _legend_v3(soup):
    for lg in soup.select(".fs-legend .fs-lg"):
        k = lg.select_one(".fs-lg-k")
        if k is not None and not k.get("data-seal"):
            t = txt(k)
            k["data-seal"] = "读" if "读" in t else ("符" if "符" in t else ("要" if "要" in t else (t[:1] or "注")))


def _certs_v3(soup):
    seals = {"ok": "定", "pending": "疑", "doubt": "辨"}
    for ct in soup.select(".fs-certs .fs-ct"):
        cls = ct.get("class") or []
        seal = next((seals[c] for c in cls if c in seals), "定")
        hd = ct.find("header")
        if hd is not None and not hd.get("data-seal"):
            hd["data-seal"] = seal
        if not ct.get("data-seal"):
            ct["data-seal"] = seal


def _grade_v5(soup):
    """4.3 七级评级 → 七阶品第谱：台阶式七档（自左至右上上→下下，逐阶降高）+ 吉凶轴 + 当前档狐橙实底。"""
    root = soup.select_one(".fs-grade")
    if root is None or root.get("data-fs5") == "1":
        return
    bar = root.select_one(".fs-grade-bar")
    if bar is None:
        return
    items = bar.select(".fs-gr")
    if not items:
        return
    cap = root.find(class_="fs-bd-cap", recursive=False)
    cap_html = str(cap) if cap is not None else ""
    tiers = []
    for i, it in enumerate(items, 1):
        name = txt(it.find("b"))
        crit_el = it.select_one(".fs-gr-crit")
        crit = inner(crit_el) if crit_el is not None else ""
        now = txt(it.select_one(".fs-gr-now"))
        cur = ("current" in (it.get("class") or [])) or bool(now)
        if cur and not now:
            now = "本档"
        tiers.append(
            f'<div class="fs-gr{" current" if cur else ""}" data-tier="{i}">'
            f'<span class="fs-gr-idx">{i:02d}</span>'
            f'<b>{esc(name)}</b>'
            + (f'<em class="fs-gr-now">{esc(now)}</em>' if now else "")
            + f'<div class="fs-gr-crit">{crit}</div></div>')
    body_html = (
        '<div class="fs-grade-axis">'
        '<span class="fs-ga-side ji"><i></i>上 · 吉</span>'
        '<span class="fs-ga-mid">宅运品第 · 七阶对照</span>'
        '<span class="fs-ga-side xiong">下 · 凶<i></i></span></div>'
        f'<div class="fs-grade-bar">{"".join(tiers)}</div>')
    new = soup_of(f'<div class="fs-grade" data-fs5="1">{cap_html}{body_html}</div>')
    if new is not None:
        root.replace_with(new)


_CT_GROUPS = (
    ("ok", "定", "确定", "主路径与排盘 / 原文一致，可复核"),
    ("pending", "疑", "不确定", "未勘或流派并存，待实勘 / 另择口径"),
    ("doubt", "辨", "矛盾", "口径冲突或参数传递有误，独立披露"),
)


def _certs_v5(soup):
    """确定性标注 → 三鉴谱：三格统计总览 + 定 / 疑 / 辨 三组台账（序号轨 + 墨印 + 两行证词）。"""
    root = soup.select_one(".fs-certs")
    if root is None or root.get("data-fs5") == "1":
        return
    cap = root.find(class_="fs-bd-cap", recursive=False)
    cap_html = str(cap) if cap is not None else ""
    seal_of = {k: s for k, s, _, _ in _CT_GROUPS}
    items = []
    for art in root.select(".fs-ct"):
        cls = art.get("class") or []
        st = next((c for c in ("ok", "pending", "doubt") if c in cls), "ok")
        hd = art.find("header")
        seal = (hd.get("data-seal") if hd is not None else "") or seal_of.get(st, "定")
        title = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
        status = txt(hd.find("em")) if hd is not None and hd.find("em") is not None else ""
        rows = []
        for r in art.select(".fs-ct-row"):
            lab = txt(r.find("i"))
            val_el = r.find("span")
            val = inner(val_el) if val_el is not None else ""
            dash = " dash" if txt(val_el) == "—" else ""
            rows.append(
                f'<div class="fs-ct-row"><i>{esc(lab)}</i>'
                f'<span class="fs-ct-val{dash}">{val}</span></div>')
        items.append({"st": st, "seal": seal, "title": title, "status": status, "rows": "".join(rows)})
    if not items:
        return
    counts = {k: sum(1 for it in items if it["st"] == k) for k, _, _, _ in _CT_GROUPS}
    sums = []
    for k, seal, label, desc in _CT_GROUPS:
        if counts[k]:
            sums.append(
                f'<div class="fs-cs {k}"><span class="fs-cs-seal">{esc(seal)}</span>'
                f'<b>{counts[k]}</b><span class="fs-cs-lb">{esc(label)}</span>'
                f'<em>{esc(desc)}</em></div>')
    groups = []
    for k, seal, label, desc in _CT_GROUPS:
        rows = [it for it in items if it["st"] == k]
        if not rows:
            continue
        arts = []
        for it in rows:
            arts.append(
                f'<article class="fs-ct {k}" data-seal="{esc(it["seal"])}">'
                f'<header data-seal="{esc(it["seal"])}"><b>{esc(it["title"])}</b>'
                f'<em>{esc(it["status"] or label)}</em></header>'
                f'<div class="fs-ct-body">{it["rows"]}</div></article>')
        groups.append(
            f'<section class="fs-ct-group {k}">'
            f'<header class="fs-ct-gh"><span class="fs-ct-gseal">{esc(seal)}</span>'
            f'<b>{esc(label)}</b><em>{len(rows)} 项</em>'
            f'<span class="fs-ct-gdesc">{esc(desc)}</span></header>'
            f'<div class="fs-ct-list">{"".join(arts)}</div></section>')
    new = soup_of(
        f'<div class="fs-certs" data-fs5="1">{cap_html}'
        f'<div class="fs-certs-sum">{"".join(sums)}</div>'
        f'<div class="fs-certs-body">{"".join(groups)}</div></div>')
    if new is not None:
        root.replace_with(new)


_ST_SEALS = ("昔", "今", "来")


def _stages_v5(soup):
    """8.1 宅运三段 → 宅运时序谱：横轨节点 + 大年份 + 过去 / 现在 / 将发生三态色纸。"""
    root = soup.select_one(".fs-stages")
    if root is None or root.get("data-fs5") == "1":
        return
    grid = root.select_one(".fs-stg-grid")
    if grid is None:
        return
    cards = grid.select(".fs-stg")
    if not cards:
        return
    cap = root.find(class_="fs-bd-cap", recursive=False)
    cap_html = str(cap) if cap is not None else ""
    out = []
    for i, c in enumerate(cards):
        hd = c.find("header")
        raw = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
        no = txt(c.select_one(".fs-stg-no")) or f"{i + 1:02d}"
        m = re.match(r"^(.+?)[（(](.+?)[）)]\s*$", raw)
        if m:
            phase, years = m.group(1).strip(), m.group(2).strip()
        else:
            phase, years = raw, ""
        is_cur = ("current" in (c.get("class") or [])) or i == 1
        data_phase = "now" if is_cur else ("past" if i == 0 else "future")
        seal = _ST_SEALS[i] if i < len(_ST_SEALS) else ""
        combo_el = c.select_one(".fs-stg-combo")
        combo = inner(combo_el) if combo_el is not None else ""
        body_el = c.select_one(".fs-stg-body")
        body = inner(body_el) if body_el is not None else ""
        out.append(
            f'<article class="fs-stg{" current" if is_cur else ""}" data-phase="{data_phase}">'
            + (f'<span class="fs-stg-wm" aria-hidden="true">{esc(seal)}</span>' if seal else "")
            + '<div class="fs-stg-track" aria-hidden="true"><i></i></div>'
            + f'<header><span class="fs-stg-no">{esc(no)}</span>'
              f'<span class="fs-stg-phase">{esc(phase)}</span>'
            + (f'<b class="fs-stg-years">{esc(years)}</b>' if years else "")
            + '</header>'
            + f'<div class="fs-stg-combo">{combo}</div>'
            + f'<p class="fs-stg-body">{body}</p></article>')
    new = soup_of(
        f'<div class="fs-stages" data-fs5="1">{cap_html}'
        f'<div class="fs-stg-grid">{"".join(out)}</div></div>')
    if new is not None:
        root.replace_with(new)


_FS_STEP_NUMS = ("壹", "贰", "叁", "肆", "伍", "陆", "柒", "捌", "玖")
_FS_STEP_ORD = ("一", "二", "三", "四", "五", "六", "七", "八", "九")


def _fs_todo_action_tag(raw, body):
    """按行动文自动归一枚两字行动签（先查 / 悬挂 / 安放），替代原占位「说明 / 照做」。"""
    t = _fs_zh(body)
    if any(k in t for k in ("照片", "拍照", "拍摄", "确认", "检查", "核对", "查看", "清走")):
        return "先查"
    if any(k in t for k in ("挂", "贴", "悬")):
        return "悬挂"
    if any(k in t for k in ("放", "摆", "置", "移")):
        return "安放"
    raw = (raw or "").strip()
    if raw and raw not in ("说明", "照做"):
        return raw
    return "照做"


def _todo_v5(soup):
    """9.4 今日可行的一小步 → 行动帖：卷首收编 + 三步行动笺（第一事·行动签 / 完成后打勾 / 淡墨水印）。"""
    root = soup.select_one(".fs-todo")
    if root is None or root.get("data-fs6") == "1":
        return
    cap = root.find(class_="fs-bd-cap", recursive=False)
    cap_html = str(cap) if cap is not None else ""
    lead_html = ""
    prev = root.find_previous_sibling("div", class_="step-line")
    if prev is not None and not prev.get("data-fs5") and not prev.get("data-fs6"):
        lead_html = (
            '<div class="step-line fs-step" data-fs5="1" data-fs6="1">'
            '<span class="fs-step-seal">步</span>'
            f'<div class="fs-step-body"><p>{inner(prev)}</p></div></div>')
        prev.decompose()
    steps = []
    for i, td in enumerate(root.select(".fs-td")):
        orig_no = txt(td.select_one(".fs-td-no")) or f"{i + 1:02d}"
        tag_el = td.select_one(".fs-td-tag")
        raw_tag = txt(tag_el) if tag_el is not None else ""
        v_el = td.select_one(".fs-td-v")
        val = inner(v_el) if v_el is not None else ""
        tag = _fs_todo_action_tag(raw_tag, txt(v_el) if v_el is not None else "")
        cn = _FS_STEP_NUMS[i] if i < len(_FS_STEP_NUMS) else orig_no
        ordn = _FS_STEP_ORD[i] if i < len(_FS_STEP_ORD) else orig_no
        steps.append(
            f'<article class="fs-td" data-step="{i + 1}">'
            f'<span class="fs-td-wm" aria-hidden="true">{esc(cn)}</span>'
            f'<div class="fs-td-top"><span class="fs-td-no"><i>第</i><b>{esc(ordn)}</b><i>事</i></span>'
            f'<em class="fs-td-tag">{esc(tag)}</em></div>'
            f'<div class="fs-td-b"><p class="fs-td-v">{val}</p></div>'
            f'<div class="fs-td-foot"><span class="fs-td-check" aria-hidden="true"></span>'
            f'<span class="fs-td-fin">完成后打勾</span></div></article>')
    if not steps:
        return
    new = soup_of(
        f'<div class="fs-todo" data-fs5="1" data-fs6="1">{cap_html}{lead_html}'
        f'<div class="fs-td-grid">{"".join(steps)}</div></div>')
    if new is not None:
        root.replace_with(new)


def _fs_v5(soup):
    _grade_v5(soup)
    _certs_v5(soup)
    _stages_v5(soup)
    _todo_v5(soup)


def _fs_v3(soup):
    """风水 v3 典藏重设计入口（幂等）：统一墨印题头 + 九宫双层罗盘 / 八宅盘 / 流年盘 / 玄空盘 / 叠断盘。"""
    _caps_v3(soup)
    _pan_v3(soup)
    _you_v3(soup)
    _sha_v3(soup)
    _overlay_v3(soup)
    _legend_v3(soup)
    _certs_v3(soup)
    _fs_v5(soup)


CSS_FS_V3 = r"""
/* ===== 风水 v3 典藏重设计（2026-12-20）：九宫纸本罗盘 × 双层合盘 ===== */
/* —— 五行语义签（仅风水组件内使用） —— */
body .fs-wx{display:inline-flex!important;align-items:center!important;justify-content:center!important;padding:.05mm 1.1mm!important;font-family:var(--serif)!important;font-size:6pt!important;font-weight:700!important;line-height:1.45!important;background:var(--wx-s,#F7F4EC)!important;color:var(--wx-c,var(--muted))!important;border:.5pt solid var(--wx-b,var(--line2))!important;white-space:nowrap!important}
body .fs-wx-mu{--wx-c:var(--wx-mu-c)!important;--wx-s:var(--wx-mu-s)!important;--wx-b:var(--wx-mu-b)!important}
body .fs-wx-huo{--wx-c:var(--wx-huo-c)!important;--wx-s:var(--wx-huo-s)!important;--wx-b:var(--wx-huo-b)!important}
body .fs-wx-tu{--wx-c:var(--wx-tu-c)!important;--wx-s:var(--wx-tu-s)!important;--wx-b:var(--wx-tu-b)!important}
body .fs-wx-jin{--wx-c:var(--wx-jin-c)!important;--wx-s:var(--wx-jin-s)!important;--wx-b:var(--wx-jin-b)!important}
body .fs-wx-shui{--wx-c:var(--wx-shui-c)!important;--wx-s:var(--wx-shui-s)!important;--wx-b:var(--wx-shui-b)!important}

/* —— 统一谱头：墨方印 + 衬线题 + 副标（全部风水图鉴共用） —— */
body .fs-bd-cap{display:flex!important;align-items:center!important;justify-content:flex-start!important;gap:2.8mm!important;flex-wrap:nowrap!important;margin:0!important;padding:2.5mm 4.2mm 2.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important;text-align:left!important}
body .fs-bd-cap .fs-bd-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:7.2mm!important;height:7.2mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .fs-bd-cap .fs-bd-ct{display:flex!important;flex-direction:column!important;gap:.6mm!important;min-width:0!important;flex:1 1 auto!important}
body .fs-bd-cap .fs-bd-ct b{display:block!important;margin:0!important;padding:0!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important;text-align:left!important}
body .fs-bd-cap .fs-bd-ct b::before{display:none!important}
body .fs-bd-cap .fs-bd-ct span{display:block!important;margin:0!important;padding:0!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important;text-align:left!important}
body .fs-you>.fs-bd-cap,body .fs-sects>.fs-bd-cap,body .fs-diffs>.fs-bd-cap,body .fs-overlay>.fs-bd-cap{grid-column:1/-1!important}
body .fs-sha>.fs-bd-cap,body .fs-certs>.fs-bd-cap,body .fs-sects>.fs-bd-cap,body .fs-diffs>.fs-bd-cap{flex:0 0 100%!important;width:100%!important}

/* —— 1.2 九宫双层罗盘（figure.pan-card.fs-pan） —— */
body figure.pan-card.fs-pan{margin:3mm 0 4.4mm!important;padding:0!important;background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body figure.pan-card.fs-pan .fs-bd-cap{gap:2.8mm!important;padding:2.6mm 4.4mm 2.2mm!important}
body figure.pan-card.fs-pan .fs-lp-meta{display:flex!important;flex-wrap:wrap!important;gap:0!important;margin:0!important;padding:0!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body figure.pan-card.fs-pan .fs-lp-meta .fs-lp-m{flex:1 1 0!important;min-width:0!important;display:flex!important;flex-direction:column!important;gap:.8mm!important;padding:2.4mm 3.8mm!important;border-right:.5pt solid var(--line)!important;background:#fff!important}
body figure.pan-card.fs-pan .fs-lp-meta .fs-lp-m:last-child{border-right:0!important}
body figure.pan-card.fs-pan .fs-lp-meta .fs-lp-m i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.3!important}
body figure.pan-card.fs-pan .fs-lp-meta .fs-lp-m b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.45!important;overflow-wrap:anywhere!important}
body figure.pan-card.fs-pan .fs-lp-meta .fs-lp-m.is-key b{color:var(--fox-deep)!important;font-weight:800!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;margin:0!important;padding:0!important;background:var(--line)!important;border:0!important;border-radius:0!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-cell{position:relative!important;display:flex!important;flex-direction:column!important;justify-content:flex-start!important;gap:1.4mm!important;min-width:0!important;min-height:32mm!important;padding:3.4mm 3.6mm 3mm!important;background:#fff!important;border:0!important;border-radius:0!important;box-shadow:inset 0 2.2pt 0 var(--line2)!important;overflow:hidden!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-cell::before{display:none!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-cell.ji{box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-cell.xiong{box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-cell.mix{box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important;background:#FEFCF9!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-wm{position:absolute!important;right:1.6mm!important;top:.4mm!important;font-family:var(--serif)!important;font-size:26pt!important;font-weight:700!important;line-height:1!important;color:rgba(28,25,22,.065)!important;pointer-events:none!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-hd{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:1.4mm!important;min-width:0!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-dir{font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.2!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-gua{font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;letter-spacing:.06em!important;color:var(--muted)!important;line-height:1.4!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-pin{display:inline-flex!important;align-items:center!important;justify-content:center!important;margin-left:auto!important;flex:0 0 auto!important;min-width:5mm!important;height:5mm!important;padding:0 .9mm!important;font-style:normal!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:800!important;line-height:1!important;color:#fff!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-pin.zuo{background:var(--fox-deep)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-pin.xiang{background:var(--jade-deep)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:1.4mm!important;min-width:0!important;padding:1.2mm 0!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer.fs-lp-you{border-bottom:.5pt dotted var(--line2)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer .fs-lp-k{flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.1em!important;line-height:1.55!important;color:var(--muted)!important;padding:.05mm 1.1mm!important;border:.5pt solid var(--line2)!important;background:#fff!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer.fs-lp-fly .fs-lp-k{color:var(--fox-deep)!important;border-color:var(--fox)!important;background:var(--fox-soft)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer .fs-lp-star{font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:800!important;line-height:1.25!important;letter-spacing:.04em!important;color:var(--ink)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer.ji .fs-lp-star{color:var(--jade-deep)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer.xiong .fs-lp-star{color:var(--cinnabar)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer .fs-wx{margin-left:auto!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-jx{flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;font-size:6.4pt!important;font-weight:800!important;line-height:1.5!important;letter-spacing:.04em!important;padding:.1mm 1.3mm!important;white-space:nowrap!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-jx.jx-daji{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important;color:#fff!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-jx.jx-ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-jx.jx-xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-jx.jx-daxiong{background:var(--cinnabar)!important;border-color:var(--cinnabar)!important;color:#fff!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-extra{position:relative!important;z-index:1!important;display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.8mm 1.4mm!important;padding-top:.8mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;line-height:1.55!important;color:var(--muted)!important}
body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-extra span{color:var(--ink2)!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-center{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1mm!important;padding:3.4mm 2.4mm!important;background:#FCFBF8!important;box-shadow:none!important;text-align:center!important}
body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-center::after{content:""!important;position:absolute!important;inset:1.6mm!important;border:.5pt solid var(--line2)!important;pointer-events:none!important}
body figure.pan-card.fs-pan .fs-lp-center .fs-lp-cseal{position:relative!important;z-index:1!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:8.4mm!important;height:8.4mm!important;background:var(--ink)!important;color:#fff!important;font-style:normal!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important;margin-bottom:.4mm!important}
body figure.pan-card.fs-pan .fs-lp-center .fs-lp-cname{position:relative!important;z-index:1!important;font-family:var(--serif)!important;font-size:18pt!important;font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.2!important}
body figure.pan-card.fs-pan .fs-lp-center .fs-lp-csub{position:relative!important;z-index:1!important;font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;color:var(--muted)!important;letter-spacing:.04em!important;line-height:1.5!important}
body figure.pan-card.fs-pan .fs-lp-center .fs-lp-cmatch{position:relative!important;z-index:1!important;font-style:normal!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:800!important;letter-spacing:.08em!important;padding:.3mm 1.8mm!important;line-height:1.5!important;color:#fff!important;background:var(--fox-deep)!important}
body figure.pan-card.fs-pan .fs-lp-center .fs-lp-cfly{position:relative!important;z-index:1!important;display:inline-flex!important;align-items:baseline!important;gap:1.2mm!important;margin-top:.6mm!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;color:var(--ink2)!important;line-height:1.5!important}
body figure.pan-card.fs-pan .fs-lp-center .fs-lp-cfly i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.2pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important}
body figure.pan-card.fs-pan .fs-lp-center .fs-lp-cfly b{font-family:var(--serif)!important;font-size:8pt!important;font-weight:800!important;color:var(--ink)!important}
body figure.pan-card.fs-pan .pan-foot.fs-pan-foot{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:0!important;margin:0!important;padding:0!important;border:0!important;border-top:.5pt solid var(--line)!important;background:#fff!important}
body figure.pan-card.fs-pan .fs-pan-foot .fs-lp-f{min-width:0!important;padding:2.6mm 4mm 2.8mm!important;border-right:.5pt solid var(--line)!important}
body figure.pan-card.fs-pan .fs-pan-foot .fs-lp-f:last-child{border-right:0!important}
body figure.pan-card.fs-pan .fs-pan-foot .fs-lp-f>i{display:flex!important;align-items:center!important;gap:1.4mm!important;font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;letter-spacing:.14em!important;color:var(--fox-deep)!important;margin-bottom:1mm!important;line-height:1.4!important}
body figure.pan-card.fs-pan .fs-pan-foot .fs-lp-f>i::before{content:""!important;width:1.5mm!important;height:1.5mm!important;background:var(--fox)!important;flex:0 0 auto!important}
body figure.pan-card.fs-pan .fs-pan-foot .fs-lp-f p{margin:0!important;padding:0!important;border:0!important;background:transparent!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}

/* —— 1.3 游年九星 · 八宅纸本盘 —— */
body .fs-you{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.4mm!important;padding:0!important;background:var(--line)!important;gap:1px!important;overflow:hidden!important}
body .fs-you .fs-ycell{position:relative!important;display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important;min-height:34mm!important;padding:3.4mm 3.6mm 3mm!important;background:#fff!important;border:0!important;border-radius:0!important;overflow:hidden!important}
body .fs-you .fs-ycell.ji{box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .fs-you .fs-ycell.xiong{box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}
body .fs-you .fs-ycell .fs-ycell-wm{position:absolute!important;right:1.6mm!important;top:.6mm!important;font-family:var(--serif)!important;font-size:26pt!important;font-weight:700!important;line-height:1!important;color:rgba(28,25,22,.065)!important;pointer-events:none!important}
body .fs-you .fs-ycell .fs-ycell-h{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:1.6mm!important;padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-you .fs-ycell .fs-ycell-h b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.2!important}
body .fs-you .fs-ycell .fs-ycell-h span{font-style:normal!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .fs-you .fs-ycell .fs-ycell-h em.fs-ycell-jx{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:800!important;letter-spacing:.06em!important;padding:.1mm 1.4mm!important;line-height:1.5!important;white-space:nowrap!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important}
body .fs-you .fs-ycell .fs-ycell-h em.fs-ycell-jx.jx-daji{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important;color:#fff!important}
body .fs-you .fs-ycell .fs-ycell-h em.fs-ycell-jx.jx-ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .fs-you .fs-ycell .fs-ycell-h em.fs-ycell-jx.jx-xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body .fs-you .fs-ycell .fs-ycell-h em.fs-ycell-jx.jx-daxiong{background:var(--cinnabar)!important;border-color:var(--cinnabar)!important;color:#fff!important}
body .fs-you .fs-ycell .fs-ycell-star{position:relative!important;z-index:1!important;padding:1.2mm 0 .4mm!important;font-family:var(--serif)!important;font-size:16pt!important;font-weight:800!important;line-height:1.25!important;letter-spacing:.06em!important;color:var(--ink)!important}
body .fs-you .fs-ycell.ji .fs-ycell-star{color:var(--jade-deep)!important}
body .fs-you .fs-ycell.xiong .fs-ycell-star{color:var(--cinnabar)!important}
body .fs-you .fs-ycell p{position:relative!important;z-index:1!important;margin:0!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.65!important;color:var(--ink2)!important;padding-bottom:1mm!important}
body .fs-you .fs-ycell .fs-ycell-meta{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.8mm 1.8mm!important;margin-top:auto!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:6.8pt!important;line-height:1.6!important;color:var(--muted)!important}
body .fs-you .fs-ycell .fs-ycell-meta i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-right:.8mm!important}
body .fs-you .fs-center{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:.9mm!important;min-width:0!important;padding:3mm 2mm!important;background:#FCFBF8!important;border:0!important;text-align:center!important}
body .fs-you .fs-center::after{content:""!important;position:absolute!important;inset:1.6mm!important;border:.5pt solid var(--line2)!important;pointer-events:none!important}
body .fs-you .fs-center .fs-center-seal{position:relative!important;z-index:1!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:7.8mm!important;height:7.8mm!important;background:var(--ink)!important;color:#fff!important;font-style:normal!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important;margin-bottom:.4mm!important}
body .fs-you .fs-center .fs-center-k{position:relative!important;z-index:1!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .fs-you .fs-center b{position:relative!important;z-index:1!important;font-family:var(--serif)!important;font-size:18pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.2!important}
body .fs-you .fs-center span{position:relative!important;z-index:1!important;font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;color:var(--muted)!important;letter-spacing:.04em!important;line-height:1.5!important}

/* —— 1.4 流年飞星 · 九宫纸本罗盘（v3 强化） —— */
body .fs-fly{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.4mm!important;padding:0!important;background:var(--line)!important;gap:1px!important;overflow:hidden!important}
body .fs-fly .fs-fly-cap{display:flex!important;align-items:center!important;gap:2.8mm!important;padding:2.5mm 4.2mm 2.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .fs-fly .fs-fl-seal{width:8mm!important;height:8mm!important;font-size:11pt!important;transform:rotate(-2deg)!important}
body .fs-fly .fs-fl-ct b{font-size:10.4pt!important;font-weight:800!important;letter-spacing:.1em!important;line-height:1.4!important}
body .fs-fly .fs-fcell{min-height:34mm!important;padding:3.6mm 3.8mm 3.2mm!important;gap:1.4mm!important}
body .fs-fly .fs-fcell.ji{box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .fs-fly .fs-fcell.xiong{box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}
body .fs-fly .fs-fcell.center{background:#FCFBF8!important;box-shadow:inset 0 2.2pt 0 var(--ochre)!important}
body .fs-fly .fs-fcell-h{justify-content:flex-start!important;align-items:baseline!important;gap:1.4mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-fly .fs-fcell-h b{font-size:11.6pt!important;font-weight:800!important}
body .fs-fly .fs-fcell-h .fs-fcell-flymark{margin-left:auto!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--faint)!important}
body .fs-fly .fs-fcell-tag{flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.2pt!important;font-weight:800!important;letter-spacing:.08em!important;padding:.05mm 1.1mm!important;line-height:1.5!important;white-space:nowrap!important}
body .fs-fly .fs-fcell-tag.t-sha{background:var(--cinnabar)!important;color:#fff!important}
body .fs-fly .fs-fcell-tag.t-bing{color:var(--cinnabar)!important;border:.5pt solid var(--cinnabar)!important;background:#FDF6F4!important}
body .fs-fly .fs-fcell-tag.t-wang{background:var(--fox-deep)!important;color:#fff!important}
body .fs-fly .fs-fcell-tag.t-wen{color:var(--jade-deep)!important;border:.5pt solid var(--jade-deep)!important;background:var(--jade-soft)!important}
body .fs-fly .fs-fcell-tag.t-quan{color:var(--ochre)!important;border:.5pt solid var(--ochre)!important;background:var(--ochre-soft)!important}
body .fs-fly .fs-fcell-wm{right:1.8mm!important;bottom:-3.4mm!important;font-size:34pt!important;font-weight:800!important;color:rgba(28,25,22,.07)!important;line-height:1!important}
body .fs-fly .fs-fcell-star{gap:2mm!important;align-items:center!important}
body .fs-fly .fs-fcell-star b{font-size:21pt!important;font-weight:800!important;letter-spacing:.12em!important}
body .fs-fly .fs-fcell-star span.fs-fcell-epi{font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;letter-spacing:.14em!important;color:var(--muted)!important;padding-left:2mm!important;border-left:.5pt solid var(--line2)!important;line-height:1.4!important}
body .fs-fly .fs-fcell-wx .fs-wx{margin-left:.2mm!important;color:var(--wx-c)!important;background:var(--wx-s,#F7F4EC)!important;border:.5pt solid var(--wx-b,var(--line2))!important;font-family:var(--serif)!important;font-size:6pt!important;font-weight:700!important;line-height:1.45!important;padding:.05mm 1.1mm!important}
body .fs-fly .fs-fcell-wx .fs-fcell-wxlabel{font-family:var(--sans)!important;font-size:6pt!important;font-weight:600!important;letter-spacing:.02em!important;color:var(--muted)!important;line-height:1.5!important}
body .fs-fly .fs-fcell-wx em{font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:800!important}
body .fs-fly .fs-fcell.fs-fly-mu .fs-fcell-wx span{color:var(--wx-mu-c)!important}
body .fs-fly .fs-fcell.fs-fly-huo .fs-fcell-wx span{color:var(--wx-huo-c)!important}
body .fs-fly .fs-fcell.fs-fly-tu .fs-fcell-wx span{color:var(--wx-tu-c)!important}
body .fs-fly .fs-fcell.fs-fly-jin .fs-fcell-wx span{color:var(--wx-jin-c)!important}
body .fs-fly .fs-fcell.fs-fly-shui .fs-fcell-wx span{color:var(--wx-shui-c)!important}
body .fs-fly .fs-fly-foot{grid-column:1/-1!important;display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:1.4mm 5mm!important;padding:2.4mm 4.2mm!important;background:#FCFBF8!important;border-top:.5pt solid var(--line)!important}
body .fs-fly .fs-fly-foot span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;letter-spacing:.02em!important;color:var(--muted)!important;line-height:1.5!important}
body .fs-fly .fs-fly-foot i{font-style:normal!important;display:inline-grid!important;place-items:center!important;width:4.6mm!important;height:4.6mm!important;background:var(--fox-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;line-height:1!important}

/* —— 1.4 玄空飞星盘（fs-xk）题头对齐 —— */
body .fs-xk .fs-xk-cap.fs-bd-cap{display:flex!important;align-items:center!important;gap:2.8mm!important;padding:2.5mm 4.2mm 2.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .fs-xk .fs-xk-seal{width:8mm!important;height:8mm!important;font-size:11pt!important;transform:rotate(-2deg)!important}
body .fs-xk .fs-xk-ct b{font-size:10.4pt!important;font-weight:800!important;letter-spacing:.1em!important;line-height:1.4!important}

/* —— 1.5 煞气全录 —— */
body .fs-sha{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.4mm!important;padding:0!important;background:var(--line)!important;gap:1px!important;overflow:hidden!important}
body .fs-sha .fs-sha-c{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.2mm!important;padding:3.8mm 3.8mm 3.2mm!important;background:#fff!important;border:0!important;border-radius:0!important;box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important;overflow:hidden!important}
body .fs-sha .fs-sha-c.is-xing{background:#FCFBF8!important;box-shadow:inset 0 2.2pt 0 var(--ochre)!important}
body .fs-sha .fs-sha-c .fs-sha-no{position:absolute!important;right:1.8mm!important;bottom:.6mm!important;font-family:var(--num)!important;font-size:17pt!important;font-weight:700!important;line-height:1!important;color:rgba(192,57,43,.08)!important;pointer-events:none!important}
body .fs-sha .fs-sha-c.is-xing .fs-sha-no{color:rgba(142,98,32,.1)!important}
body .fs-sha .fs-sha-c header{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:1.6mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-sha .fs-sha-c header .fs-sha-kind{margin-left:0!important;flex:0 0 auto!important;border:0!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.1em!important;padding:.05mm 1.2mm!important;line-height:1.5!important;color:#fff!important;background:var(--cinnabar)!important;white-space:nowrap!important}
body .fs-sha .fs-sha-c.is-xing header .fs-sha-kind{background:var(--ochre)!important}
body .fs-sha .fs-sha-c header b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.3!important}
body .fs-sha .fs-sha-c header .fs-sha-dir{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--cinnabar)!important;white-space:nowrap!important}
body .fs-sha .fs-sha-c.is-xing header .fs-sha-dir{color:var(--muted)!important}
body .fs-sha .fs-sha-c>p{position:relative!important;z-index:1!important;margin:0!important;font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .fs-sha .fs-sha-c>p b{color:var(--ink)!important}
body .fs-sha .fs-sha-c .fs-sh-res{position:relative!important;z-index:1!important;margin-top:.4mm!important;padding:1.2mm 0 0!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.64!important;color:var(--ink)!important}
body .fs-sha .fs-sha-c .fs-sh-res i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--jade-deep)!important;margin-right:1.4mm!important}
body .fs-sha .fs-sha-c .fs-sha-basis{display:block!important;margin-top:.2mm!important;font-family:var(--sans)!important;font-size:6.4pt!important;line-height:1.55!important;color:var(--faint)!important}

/* —— 4.2 方位叠断 · 九宫合盘 —— */
body .fs-overlay{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;margin:3mm 0 5.6mm!important;padding:0!important;background:var(--line)!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .fs-overlay .fs-ov[data-dir="东南"]{grid-area:1/1!important}
body .fs-overlay .fs-ov[data-dir="正南"]{grid-area:1/2!important}
body .fs-overlay .fs-ov[data-dir="西南"]{grid-area:1/3!important}
body .fs-overlay .fs-ov[data-dir="正东"]{grid-area:2/1!important}
body .fs-overlay .fs-ov[data-dir="正西"]{grid-area:2/3!important}
body .fs-overlay .fs-ov[data-dir="东北"]{grid-area:3/1!important}
body .fs-overlay .fs-ov[data-dir="正北"]{grid-area:3/2!important}
body .fs-overlay .fs-ov[data-dir="西北"]{grid-area:3/3!important}
body .fs-overlay .fs-ov-hub{grid-area:2/2!important}
body .fs-overlay .fs-ov{position:relative!important;display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important;padding:3.4mm 3.6mm 3mm!important;background:#fff!important;border:0!important;border-radius:0!important;overflow:hidden!important}
body .fs-overlay .fs-ov.good{background:#FBFDFC!important;box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .fs-overlay .fs-ov.bad{background:#FEFBFB!important;box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}
body .fs-overlay .fs-ov.mid{background:#FEFCF9!important;box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .fs-overlay .fs-ov .fs-ov-wm{position:absolute!important;right:1.6mm!important;top:.4mm!important;font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;line-height:1!important;color:rgba(28,25,22,.055)!important;pointer-events:none!important}
body .fs-overlay .fs-ov header{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;gap:1.6mm!important;padding:0 0 1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-overlay .fs-ov header b{font-family:var(--serif)!important;font-size:13pt!important;font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.2!important}
body .fs-overlay .fs-ov header em{position:relative!important;z-index:1!important;margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.06em!important;padding:.1mm 1.3mm!important;line-height:1.5!important;white-space:nowrap!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important}
body .fs-overlay .fs-ov.good header em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .fs-overlay .fs-ov.bad header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body .fs-overlay .fs-ov.mid header em{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .fs-overlay .fs-ov-row{position:relative!important;z-index:1!important;display:grid!important;grid-template-columns:11mm minmax(0,1fr)!important;gap:1.2mm!important;align-items:baseline!important;padding:.9mm 0!important;border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.58!important;color:var(--ink2)!important}
body .fs-overlay .fs-ov-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .fs-overlay .fs-ov-sum{position:relative!important;z-index:1!important;margin:.5mm 0 0!important;font-family:var(--serif)!important;font-size:9pt!important;font-weight:800!important;line-height:1.5!important;color:var(--ink)!important}
body .fs-overlay .fs-ov.good .fs-ov-sum{color:var(--jade-deep)!important}
body .fs-overlay .fs-ov.bad .fs-ov-sum{color:var(--cinnabar)!important}
body .fs-overlay .fs-ov.mid .fs-ov-sum{color:var(--fox-deep)!important}
body .fs-overlay .fs-ov-use{position:relative!important;z-index:1!important;margin:auto 0 0!important;padding-top:1.1mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;line-height:1.62!important;color:var(--ink2)!important}
body .fs-overlay .fs-ov-use i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--fox-deep)!important;margin-right:1.2mm!important}
body .fs-overlay .fs-ov-hub{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1.2mm!important;min-width:0!important;padding:3.6mm 3mm!important;background:#FCFBF8!important;text-align:center!important}
body .fs-overlay .fs-ov-hub::before{content:""!important;position:absolute!important;inset:1.6mm!important;border:.5pt solid var(--line2)!important;pointer-events:none!important}
body .fs-overlay .fs-ov-seal{position:relative!important;z-index:1!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:8.4mm!important;height:8.4mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .fs-overlay .fs-ov-hub>b{position:relative!important;z-index:1!important;font-family:var(--serif)!important;font-size:13pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.3!important}
body .fs-overlay .fs-ov-hub>.fs-ov-sub{position:relative!important;z-index:1!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.12em!important;color:var(--muted)!important;line-height:1.4!important}
body .fs-overlay .fs-ov-stats{position:relative!important;z-index:1!important;display:flex!important;gap:1px!important;background:var(--line)!important;border:.5pt solid var(--line2)!important}
body .fs-overlay .fs-ov-stats em{display:flex!important;align-items:baseline!important;gap:1mm!important;padding:1.2mm 2.4mm!important;background:#fff!important;font-style:normal!important}
body .fs-overlay .fs-ov-stats i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--muted)!important}
body .fs-overlay .fs-ov-stats b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;line-height:1!important;color:var(--ink)!important}
body .fs-overlay .fs-ov-stats em.good i,body .fs-overlay .fs-ov-stats em.good b{color:var(--jade-deep)!important}
body .fs-overlay .fs-ov-stats em.mid i,body .fs-overlay .fs-ov-stats em.mid b{color:var(--fox-deep)!important}
body .fs-overlay .fs-ov-stats em.bad i,body .fs-overlay .fs-ov-stats em.bad b{color:var(--cinnabar)!important}

/* —— 4.3 七级评级 · 品阶阶梯 —— */
body .fs-grade{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-grade .fs-grade-bar{display:grid!important;grid-template-columns:repeat(7,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important;counter-reset:fsgr!important}
body .fs-grade .fs-gr{position:relative!important;display:flex!important;flex-direction:column!important;gap:.8mm!important;min-width:0!important;padding:3.6mm 2.6mm 3mm!important;background:#fff!important;counter-increment:fsgr!important}
body .fs-grade .fs-gr::before{content:counter(fsgr,decimal-leading-zero)!important;position:absolute!important;right:1.6mm!important;top:1.4mm!important;font-family:var(--num)!important;font-size:5.4pt!important;font-weight:700!important;color:var(--faint)!important;line-height:1!important}
body .fs-grade .fs-gr b{font-size:13.6pt!important;font-weight:800!important}
body .fs-grade .fs-gr.current::before{color:rgba(255,255,255,.72)!important}
body .fs-grade .fs-gr-crit{font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;line-height:1.6!important;color:var(--ink2)!important}
body .fs-grade .fs-gr.current .fs-gr-crit{color:#fff!important}
body .fs-grade .fs-gr.current .fs-gr-crit b{color:#fff!important}

/* —— 4.3 分项评分 · 刻度条 —— */
body .fs-scores{counter-reset:fssc!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-scores .fs-srow{position:relative!important;display:grid!important;grid-template-columns:minmax(0,1fr)!important;gap:0 4mm!important;padding:3mm 4mm 2.8mm 12mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important;counter-increment:fssc!important}
body .fs-scores .fs-srow::before{content:counter(fssc,decimal-leading-zero)!important;position:absolute!important;left:4mm!important;top:3.2mm!important;font-family:var(--num)!important;font-size:6.4pt!important;font-weight:700!important;color:var(--fox-deep)!important;letter-spacing:.02em!important}
body .fs-scores .fs-srow.raw::before{color:var(--muted)!important}
body .fs-scores .fs-sh b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;color:var(--ink)!important}
body .fs-scores .fs-snum{font-family:var(--serif)!important;font-size:15pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1!important}
body .fs-scores .fs-srow.raw .fs-snum{font-size:10.6pt!important;color:var(--cinnabar)!important;font-weight:700!important}
body .fs-scores .fs-strack{position:relative!important;height:2mm!important;margin:1.2mm 0 .9mm!important;background:#F0ECE4!important;overflow:hidden!important}
body .fs-scores .fs-strack::after{content:""!important;position:absolute!important;inset:0!important;pointer-events:none!important;background:repeating-linear-gradient(90deg,transparent 0,transparent calc(10% - .5pt),rgba(255,255,255,.72) calc(10% - .5pt),rgba(255,255,255,.72) 10%)!important}
body .fs-scores .fs-strack i{display:block!important;height:100%!important;background:var(--jade-deep)!important}
body .fs-scores .fs-srow:nth-of-type(2) .fs-strack i{background:var(--fox-deep)!important}
body .fs-scores .fs-srow:nth-of-type(3) .fs-strack i{background:var(--ochre)!important}
body .fs-scores .fs-snote{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--muted)!important}
body .fs-scores .fs-snote b{color:var(--ink)!important}

/* —— 5.1 两派并列 · 纸本对开 —— */
body .fs-sects{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.4mm!important;padding:0!important;background:var(--line)!important;gap:1px!important;overflow:hidden!important}
body .fs-sects .fs-sec{position:relative!important;display:flex!important;flex-direction:column!important;min-width:0!important;padding:3.6mm 3.8mm 3.2mm!important;background:#fff!important;border:0!important;overflow:hidden!important}
body .fs-sects .fs-sec.take{background:#FDF8F4!important;box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .fs-sects .fs-sec.part{background:#FAFDFC!important;box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .fs-sects .fs-sec.off{background:#FCFBF8!important;box-shadow:inset 0 2.4pt 0 var(--line2)!important}
body .fs-sects .fs-sec header{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1.3mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-sects .fs-sec header b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.35!important}
body .fs-sects .fs-sec header em{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:800!important;letter-spacing:.08em!important;padding:.1mm 1.4mm!important;line-height:1.5!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important;background:#fff!important}
body .fs-sects .fs-sec.take header em{background:var(--fox-deep)!important;border-color:var(--fox-deep)!important;color:#fff!important}
body .fs-sects .fs-sec.part header em{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important;color:#fff!important}
body .fs-sects .fs-sec-row{display:grid!important;grid-template-columns:18mm minmax(0,1fr)!important;gap:2mm!important;align-items:baseline!important;padding:1.2mm 0!important;border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.66!important;color:var(--ink2)!important}
body .fs-sects .fs-sec-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .fs-sects .fs-sec-take{margin-top:auto!important;padding-top:1.2mm!important;border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.66!important;color:var(--ink2)!important}
body .fs-sects .fs-sec-take i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.12em!important;color:var(--fox-deep)!important;margin-bottom:.3mm!important}

/* —— 5.2 起法分歧 —— */
body .fs-diffs{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.4mm!important;padding:0!important;background:var(--line)!important;gap:1px!important;overflow:hidden!important}
body .fs-diffs .fs-diff{position:relative!important;display:flex!important;flex-direction:column!important;padding:3.6mm 3.8mm 3.2mm!important;background:#fff!important;border:0!important;box-shadow:inset 0 2.2pt 0 var(--ink)!important;overflow:hidden!important}
body .fs-diffs .fs-diff header{padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-diffs .fs-diff header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.45!important}
body .fs-diffs .fs-drow{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:1.6mm!important;align-items:baseline!important;padding:1.2mm 0!important;border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.64!important;color:var(--ink2)!important}
body .fs-diffs .fs-drow i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--muted)!important;border:.5pt solid var(--line2)!important;padding:.05mm 1mm!important;text-align:center!important;white-space:nowrap!important}
body .fs-diffs .fs-drow.alt i{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .fs-diffs .fs-dwhy{margin:1mm 0 0!important;padding-top:1mm!important;border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.66!important;color:var(--muted)!important}
body .fs-diffs .fs-dwhy i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--fox-deep)!important;margin-right:1.2mm!important}

/* —— 确定性标注 · 三鉴谱 —— */
body .fs-certs{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;padding:0!important;background:var(--line)!important;gap:1px!important;overflow:hidden!important}
body .fs-certs .fs-ct{position:relative!important;display:flex!important;flex-direction:column!important;gap:.5mm!important;padding:3.2mm 3.8mm 3mm!important;background:#fff!important;border:0!important;box-shadow:inset 0 2.2pt 0 var(--line2)!important;overflow:hidden!important}
body .fs-certs .fs-ct.ok{box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .fs-certs .fs-ct.pending{box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .fs-certs .fs-ct.doubt{box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}
body .fs-certs .fs-ct header{display:flex!important;align-items:center!important;gap:1.8mm!important;padding-bottom:1.1mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-certs .fs-ct header::before{content:attr(data-seal)!important;display:inline-grid!important;place-items:center!important;flex:0 0 auto!important;width:5.8mm!important;height:5.8mm!important;background:var(--jade-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .fs-certs .fs-ct.pending header::before{background:var(--fox-deep)!important}
body .fs-certs .fs-ct.doubt header::before{background:var(--cinnabar)!important}
body .fs-certs .fs-ct header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-certs .fs-ct header em{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:800!important;letter-spacing:.08em!important;padding:.1mm 1.4mm!important;line-height:1.5!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important;background:#fff!important}
body .fs-certs .fs-ct.ok header em{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .fs-certs .fs-ct.pending header em{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:var(--fox-soft)!important}
body .fs-certs .fs-ct.doubt header em{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body .fs-certs .fs-ct-row{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;gap:1.8mm!important;align-items:baseline!important;padding:.8mm 0!important;border-bottom:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.62!important;color:var(--ink2)!important}
body .fs-certs .fs-ct-row:last-child{border-bottom:0!important}
body .fs-certs .fs-ct-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.2pt!important;font-weight:800!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.7!important}
body .fs-certs .fs-ct-row span{overflow-wrap:anywhere!important}

/* —— 8.1 宅运三段 · 运程纸本 —— */
body .fs-stages{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.4mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-stages .fs-stg-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .fs-stages .fs-stg{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.2mm!important;min-width:0!important;padding:3.6mm 3.8mm 3.2mm!important;background:#fff!important}
body .fs-stages .fs-stg.current{background:#FDF8F4!important;box-shadow:inset 0 2.4pt 0 var(--fox-deep)!important}
body .fs-stages .fs-stg header{display:flex!important;align-items:baseline!important;gap:2mm!important;padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-stages .fs-stg-no{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;color:var(--fox-deep)!important;letter-spacing:.02em!important}
body .fs-stages .fs-stg header b{font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;color:var(--ink)!important;line-height:1.3!important}
body .fs-stages .fs-stg-combo{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;line-height:1.6!important;color:var(--jade-deep)!important}
body .fs-stages .fs-stg-body{margin:0!important;padding-top:1.2mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.74!important;color:var(--ink2)!important}
body .fs-stages .fs-stg-body b{color:var(--ink)!important}

/* —— 1.2 读法图例 · 三行墨签 —— */
body .fs-legend{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-legend .fs-lg{display:grid!important;grid-template-columns:23mm minmax(0,1fr)!important;gap:3mm!important;align-items:start!important;padding:2.8mm 4.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .fs-legend .fs-lg:last-child{border-bottom:0!important;background:#FCFBF8!important}
body .fs-legend .fs-lg-k{display:flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .fs-legend .fs-lg-k::before{content:attr(data-seal)!important;display:inline-grid!important;place-items:center!important;flex:0 0 auto!important;width:5.4mm!important;height:5.4mm!important;background:var(--fox-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .fs-legend .fs-lg-v{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .fs-legend .fs-lg-v b{color:var(--ink)!important;font-weight:800!important}

/* —— 4.2 判定依据 / 9.4 行动清单 / 1.6 影响总表：纸本统一 —— */
body .fs-basis{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-basis .fs-bs-row{padding:3mm 4.2mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .fs-basis .fs-bs-row:last-child{border-bottom:0!important}
body .fs-basis .fs-bs-no{font-family:var(--num)!important;font-size:8.4pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .fs-basis .fs-bs-k{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;color:var(--ink)!important}
body .fs-basis .fs-bs-v{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.74!important;color:var(--ink2)!important}
body .fs-todo{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-todo .fs-td{padding:3mm 4.2mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .fs-todo .fs-td:last-child{border-bottom:0!important}
body .fs-impact{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-impact .fs-imp-gh{padding:2.4mm 4.2mm 1.8mm!important}
body .fs-impact .fs-imp-gh b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .fs-impact .fs-imp-card{padding:3mm 3.4mm!important}
body .fs-impact .fs-imp-card h5{font-family:var(--serif)!important;font-size:11pt!important;font-weight:800!important;color:var(--ink)!important}

/* —— 响应式：只改排布，不隐藏内容 —— */
@media screen and (max-width:760px){
 body figure.pan-card.fs-pan .fs-lp-meta .fs-lp-m{flex:1 1 50%!important;border-bottom:.5pt solid var(--line)!important}
 body figure.pan-card.fs-pan .palace-grid.fs-lp-grid .palace.fs-lp-cell{padding:2.8mm 2.6mm 2.6mm!important;min-height:0!important;gap:1mm!important}
 body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-dir{font-size:10.6pt!important}
 body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-hd{flex-wrap:wrap!important}
 body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-layer{flex-wrap:wrap!important;gap:.8mm 1.2mm!important}
 body figure.pan-card.fs-pan .fs-lp-cell .fs-lp-star{font-size:11pt!important}
 body figure.pan-card.fs-pan .fs-pan-foot{grid-template-columns:1fr!important}
 body figure.pan-card.fs-pan .fs-pan-foot .fs-lp-f{border-right:0!important;border-bottom:.5pt solid var(--line)!important;padding:2.4mm 3.6mm!important}
 body figure.pan-card.fs-pan .fs-pan-foot .fs-lp-f:last-child{border-bottom:0!important}
 body .fs-you,body .fs-fly{grid-template-columns:repeat(3,minmax(0,1fr))!important}
 body .fs-you .fs-ycell,body .fs-fly .fs-fcell{min-height:0!important;padding:2.8mm 2.6mm 2.6mm!important}
 body .fs-you .fs-ycell .fs-ycell-h{flex-wrap:wrap!important}
 body .fs-you .fs-ycell .fs-ycell-star{font-size:13pt!important}
 body .fs-fly .fs-fcell-h{flex-wrap:wrap!important}
 body .fs-fly .fs-fcell-star b{font-size:17pt!important}
 body .fs-overlay{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .fs-overlay .fs-ov[data-dir],body .fs-overlay .fs-ov-hub{grid-area:auto!important}
 body .fs-overlay .fs-ov-hub{grid-column:1/-1!important;order:-1!important;min-height:30mm!important}
 body .fs-overlay .fs-ov header{flex-wrap:wrap!important}
 body .fs-sha-c,body .fs-diff,body .fs-ct{flex:1 1 100%!important;min-width:100%!important}
 body .fs-sects,body .fs-stg-grid{grid-template-columns:1fr!important}
 body .fs-grade .fs-grade-bar{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .fs-legend .fs-lg{grid-template-columns:1fr!important;gap:1mm!important}
}
"""

CSS_FS_V5 = r"""
/* ===== 风水 v5 典藏重设计（2026-12-21）：七阶品第谱 / 三鉴谱 / 宅运时序谱 / 行动帖 ===== */

/* —— 4.3 七级评级 · 七阶品第谱（台阶式：上上最高，逐阶降高至下下） —— */
body .fs-grade{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-grade .fs-grade-axis{display:flex!important;align-items:center!important;gap:3mm!important;padding:2.6mm 4.2mm 2mm!important;background:#fff!important}
body .fs-grade .fs-ga-side{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;flex:0 0 auto!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.16em!important;line-height:1.4!important}
body .fs-grade .fs-ga-side i{display:inline-block!important;width:1.6mm!important;height:1.6mm!important;flex:0 0 auto!important}
body .fs-grade .fs-ga-side.ji{color:var(--jade-deep)!important}
body .fs-grade .fs-ga-side.ji i{background:var(--jade-deep)!important}
body .fs-grade .fs-ga-side.xiong{color:var(--cinnabar)!important}
body .fs-grade .fs-ga-side.xiong i{background:var(--cinnabar)!important}
body .fs-grade .fs-ga-mid{flex:1 1 auto!important;display:flex!important;align-items:center!important;gap:3mm!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;letter-spacing:.26em!important;color:var(--muted)!important;line-height:1.4!important;white-space:nowrap!important}
body .fs-grade .fs-ga-mid::before,body .fs-grade .fs-ga-mid::after{content:""!important;flex:1 1 auto!important;height:0!important;border-top:.5pt solid var(--line)!important}
body .fs-grade .fs-grade-bar{display:grid!important;grid-template-columns:repeat(7,minmax(0,1fr))!important;gap:1px!important;align-items:end!important;padding:0!important;background:#fff!important;counter-reset:none!important}
body .fs-grade .fs-gr{position:relative!important;display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important;padding:3.2mm 2.8mm 3mm!important;background:#FCFBF8!important;box-shadow:inset 0 2.4pt 0 var(--line2)!important;border:0!important;overflow:hidden!important;counter-increment:none!important}
body .fs-grade .fs-gr:nth-child(1){min-height:50mm!important}
body .fs-grade .fs-gr:nth-child(2){min-height:45mm!important}
body .fs-grade .fs-gr:nth-child(3){min-height:40mm!important}
body .fs-grade .fs-gr:nth-child(4){min-height:35mm!important}
body .fs-grade .fs-gr:nth-child(5){min-height:30mm!important}
body .fs-grade .fs-gr:nth-child(6){min-height:25mm!important}
body .fs-grade .fs-gr:nth-child(7){min-height:20mm!important;background:#F8F3F1!important}
body .fs-grade .fs-gr::before{display:none!important}
body .fs-grade .fs-gr-idx{position:absolute!important;right:1.8mm!important;bottom:1.4mm!important;font-family:var(--num)!important;font-size:9pt!important;font-weight:700!important;color:var(--faint)!important;line-height:1!important;opacity:.75!important}
body .fs-grade .fs-gr>b{font-family:var(--serif)!important;font-size:15.6pt!important;font-weight:800!important;letter-spacing:.06em!important;line-height:1.2!important;color:var(--ink)!important}
body .fs-grade .fs-gr:nth-child(1)>b,body .fs-grade .fs-gr:nth-child(2)>b{color:var(--jade-deep)!important}
body .fs-grade .fs-gr:nth-child(6)>b,body .fs-grade .fs-gr:nth-child(7)>b{color:var(--cinnabar)!important}
body .fs-grade .fs-gr-now{display:inline-flex!important;align-self:flex-start!important;font-style:normal!important;font-family:var(--serif)!important;font-size:6.6pt!important;font-weight:800!important;letter-spacing:.14em!important;line-height:1.5!important;padding:.2mm 1.6mm!important;color:var(--fox-deep)!important;background:#fff!important;border:.5pt solid rgba(255,255,255,.65)!important}
body .fs-grade .fs-gr-crit{margin-top:1.2mm!important;padding-top:1.3mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .fs-grade .fs-gr-crit b{font-weight:800!important;color:var(--ink)!important}
body .fs-grade .fs-gr.current{background:var(--fox-deep)!important;box-shadow:inset 0 2.6pt 0 var(--ink)!important}
body .fs-grade .fs-gr.current>b{color:#fff!important}
body .fs-grade .fs-gr.current .fs-gr-crit{color:rgba(255,255,255,.94)!important;border-top-color:rgba(255,255,255,.45)!important}
body .fs-grade .fs-gr.current .fs-gr-crit b{color:#fff!important}
body .fs-grade .fs-gr.current .fs-gr-idx{color:#fff!important;opacity:.55!important}

/* —— 确定性标注 · 三鉴谱（三格总览 + 定 / 疑 / 辨 三组台账） —— */
body .fs-certs{display:block!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-certs>.fs-bd-cap{display:flex!important}
body .fs-certs .fs-certs-sum{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important;border-bottom:.5pt solid var(--line)!important}
body .fs-certs .fs-cs{display:grid!important;grid-template-columns:9mm auto 1fr!important;grid-template-rows:auto auto!important;align-items:center!important;column-gap:2.2mm!important;row-gap:.6mm!important;min-width:0!important;padding:2.8mm 4mm!important;background:#FCFBF8!important}
body .fs-certs .fs-cs-seal{grid-row:1/span 2!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:8.4mm!important;height:8.4mm!important;background:var(--jade-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .fs-certs .fs-cs.pending .fs-cs-seal{background:var(--fox-deep)!important}
body .fs-certs .fs-cs.doubt .fs-cs-seal{background:var(--cinnabar)!important}
body .fs-certs .fs-cs b{grid-column:2!important;font-family:var(--serif)!important;font-size:21pt!important;font-weight:800!important;line-height:1!important;color:var(--ink)!important}
body .fs-certs .fs-cs-lb{grid-column:3!important;font-family:var(--serif)!important;font-size:9pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-certs .fs-cs em{grid-column:2/span 2!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.02em!important;color:var(--muted)!important;line-height:1.55!important}
body .fs-certs .fs-cs.ok b{color:var(--jade-deep)!important}
body .fs-certs .fs-cs.pending b{color:var(--fox-deep)!important}
body .fs-certs .fs-cs.doubt b{color:var(--cinnabar)!important}
body .fs-certs .fs-certs-body{display:block!important;background:#fff!important}
body .fs-certs .fs-ct-group{display:block!important;border-top:1pt solid var(--ink)!important;background:#fff!important}
body .fs-certs .fs-ct-group:first-child{border-top:0!important}
body .fs-certs .fs-ct-gh{display:flex!important;align-items:center!important;gap:2mm!important;padding:2.4mm 4.2mm 1.8mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .fs-certs .fs-ct-gseal{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:5.8mm!important;height:5.8mm!important;background:var(--jade-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .fs-certs .fs-ct-group.pending .fs-ct-gseal{background:var(--fox-deep)!important}
body .fs-certs .fs-ct-group.doubt .fs-ct-gseal{background:var(--cinnabar)!important}
body .fs-certs .fs-ct-gh b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .fs-certs .fs-ct-gh em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:700!important;color:var(--muted)!important;line-height:1.4!important}
body .fs-certs .fs-ct-gdesc{margin-left:auto!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.02em!important;color:var(--faint)!important;line-height:1.4!important;text-align:right!important}
body .fs-certs .fs-ct-list{display:block!important;counter-reset:fsc!important}
body .fs-certs .fs-ct{position:relative!important;display:grid!important;grid-template-columns:44mm minmax(0,1fr)!important;column-gap:4mm!important;align-items:center!important;min-width:0!important;padding:2.5mm 4.2mm 2.4mm 13mm!important;background:#fff!important;border:0!important;border-bottom:.5pt solid var(--line)!important;box-shadow:none!important;overflow:visible!important;counter-increment:fsc!important}
body .fs-certs .fs-ct:last-child{border-bottom:0!important}
body .fs-certs .fs-ct::before{content:counter(fsc,decimal-leading-zero)!important;position:absolute!important;left:4.2mm!important;top:50%!important;transform:translateY(-50%)!important;font-family:var(--num)!important;font-size:7pt!important;font-weight:700!important;color:var(--faint)!important;line-height:1!important}
body .fs-certs .fs-ct.ok{box-shadow:inset 2.2pt 0 0 var(--jade-deep)!important}
body .fs-certs .fs-ct.pending{background:#FEFCF8!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .fs-certs .fs-ct.doubt{background:#FEFBFA!important;box-shadow:inset 2.2pt 0 0 var(--cinnabar)!important}
body .fs-certs .fs-ct>header{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;column-gap:1.8mm!important;row-gap:.2mm!important;align-items:center!important;min-width:0!important;padding:0!important;border:0!important}
body .fs-certs .fs-ct>header::before{content:attr(data-seal)!important;grid-row:1/span 2!important;display:inline-grid!important;place-items:center!important;width:5.4mm!important;height:5.4mm!important;background:var(--jade-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .fs-certs .fs-ct.pending>header::before{background:var(--fox-deep)!important}
body .fs-certs .fs-ct.doubt>header::before{background:var(--cinnabar)!important}
body .fs-certs .fs-ct>header b{grid-column:2!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:800!important;line-height:1.4!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .fs-certs .fs-ct>header em{grid-column:2!important;justify-self:start!important;margin:0!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.06em!important;line-height:1.5!important;color:var(--jade-deep)!important;white-space:nowrap!important}
body .fs-certs .fs-ct.pending>header em{color:var(--fox-deep)!important}
body .fs-certs .fs-ct.doubt>header em{color:var(--cinnabar)!important}
body .fs-certs .fs-ct-body{display:flex!important;flex-direction:column!important;gap:0!important;min-width:0!important}
body .fs-certs .fs-ct-row{display:grid!important;grid-template-columns:25mm minmax(0,1fr)!important;column-gap:2mm!important;align-items:baseline!important;padding:.55mm 0!important;border:0!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.62!important;color:var(--ink2)!important}
body .fs-certs .fs-ct-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.2pt!important;font-weight:800!important;letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.7!important}
body .fs-certs .fs-ct-row .fs-ct-val{overflow-wrap:anywhere!important}
body .fs-certs .fs-ct-row .fs-ct-val.dash{color:var(--faint)!important}

/* —— 8.1 宅运三段 · 宅运时序谱 —— */
body .fs-stages{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 4.4mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-stages .fs-stg-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .fs-stages .fs-stg{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.6mm!important;min-width:0!important;padding:0 4mm 3.6mm!important;background:#FCFBF8!important;box-shadow:inset 0 2.2pt 0 var(--line2)!important;overflow:hidden!important}
body .fs-stages .fs-stg[data-phase="now"]{background:#FDF8F4!important;box-shadow:inset 0 2.6pt 0 var(--fox-deep)!important}
body .fs-stages .fs-stg[data-phase="future"]{background:#FAFDFC!important;box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .fs-stages .fs-stg-wm{position:absolute!important;right:2mm!important;top:5mm!important;font-family:var(--serif)!important;font-size:30pt!important;font-weight:700!important;line-height:1!important;color:rgba(28,25,22,.06)!important;pointer-events:none!important}
body .fs-stages .fs-stg[data-phase="now"] .fs-stg-wm{color:rgba(184,87,26,.1)!important}
body .fs-stages .fs-stg-track{position:relative!important;height:7mm!important;margin:0 -4mm!important;flex:0 0 auto!important}
body .fs-stages .fs-stg-track::before{content:""!important;position:absolute!important;left:0!important;right:0!important;top:50%!important;height:0!important;border-top:.75pt solid var(--line2)!important}
body .fs-stages .fs-stg[data-phase="now"] .fs-stg-track::before{border-top:1.1pt solid var(--fox-deep)!important}
body .fs-stages .fs-stg[data-phase="future"] .fs-stg-track::before{border-top:.75pt dashed var(--jade-deep)!important}
body .fs-stages .fs-stg-track i{position:absolute!important;left:4mm!important;top:50%!important;width:3.2mm!important;height:3.2mm!important;transform:translateY(-50%) rotate(45deg)!important;background:#fff!important;border:.75pt solid var(--line2)!important}
body .fs-stages .fs-stg[data-phase="now"] .fs-stg-track i{background:var(--fox-deep)!important;border-color:var(--fox-deep)!important;box-shadow:0 0 0 1.2mm rgba(184,87,26,.14)!important}
body .fs-stages .fs-stg[data-phase="future"] .fs-stg-track i{border-color:var(--jade-deep)!important}
body .fs-stages .fs-stg>header{position:relative!important;z-index:1!important;display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.6mm 2mm!important;padding:0 0 1.4mm!important;border:0!important}
body .fs-stages .fs-stg-no{font-family:var(--num)!important;font-size:7.4pt!important;font-weight:700!important;color:var(--muted)!important;letter-spacing:.04em!important;line-height:1.4!important}
body .fs-stages .fs-stg-phase{font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body .fs-stages .fs-stg-years{flex:0 0 100%!important;font-family:var(--serif)!important;font-size:19pt!important;font-weight:800!important;letter-spacing:.02em!important;color:var(--ink)!important;line-height:1.25!important}
body .fs-stages .fs-stg[data-phase="now"] .fs-stg-years{color:var(--fox-deep)!important}
body .fs-stages .fs-stg-combo{position:relative!important;z-index:1!important;margin:0!important;padding:1.8mm 2.2mm!important;background:#fff!important;border-left:1.6pt solid var(--line2)!important;font-family:var(--serif)!important;font-size:7.5pt!important;font-weight:600!important;line-height:1.68!important;color:var(--ink2)!important}
body .fs-stages .fs-stg-combo em{font-style:normal!important}
body .fs-stages .fs-stg[data-phase="now"] .fs-stg-combo{border-left-color:var(--fox-deep)!important}
body .fs-stages .fs-stg[data-phase="future"] .fs-stg-combo{border-left-color:var(--jade-deep)!important}
body .fs-stages .fs-stg-body{position:relative!important;z-index:1!important;margin:auto 0 0!important;padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important;font-family:var(--serif)!important;font-size:8.1pt!important;font-weight:600!important;line-height:1.76!important;color:var(--ink2)!important}
body .fs-stages .fs-stg-body b{color:var(--ink)!important;font-weight:800!important}
body .fs-stages .fs-stg[data-phase="now"] .fs-stg-body b{color:var(--fox-deep)!important}

/* —— 9.4 今日可行的一小步 · 行动帖（step-line 收编为卷首） —— */
body .fs-todo{border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;overflow:hidden!important}
body .fs-todo .step-line.fs-step{position:relative!important;display:flex!important;align-items:flex-start!important;gap:3mm!important;margin:0!important;padding:4mm 4.2mm 3.8mm!important;background:#FDF8F4!important;border:0!important;border-bottom:.5pt solid var(--line)!important;overflow:hidden!important}
body .fs-todo .step-line.fs-step::after{content:"行"!important;position:absolute!important;right:3mm!important;bottom:-3.4mm!important;font-family:var(--serif)!important;font-size:30pt!important;font-weight:700!important;line-height:1!important;color:rgba(184,87,26,.08)!important;pointer-events:none!important}
body .fs-todo .fs-step-seal{position:relative!important;z-index:1!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:8.4mm!important;height:8.4mm!important;background:var(--fox-deep)!important;color:#fff!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important;margin-top:.4mm!important}
body .fs-todo .fs-step-body{position:relative!important;z-index:1!important;display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important}
body .fs-todo .fs-step-k{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.18em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .fs-todo .fs-step-body p{margin:0!important;font-family:var(--serif)!important;font-size:12.6pt!important;font-weight:700!important;line-height:1.5!important;color:var(--ink)!important}
body .fs-todo .fs-step-body p b{font-family:var(--serif)!important;font-size:16pt!important;font-weight:800!important;color:var(--fox-deep)!important;padding:0 .6mm!important;border-bottom:1.4pt solid var(--fox)!important;line-height:1.25!important}
body .fs-todo .fs-td-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .fs-todo .fs-td{position:relative!important;display:flex!important;flex-direction:column!important;gap:2mm!important;min-width:0!important;padding:4mm 4mm 4.2mm!important;background:#fff!important;overflow:hidden!important}
body .fs-todo .fs-td-wm{position:absolute!important;right:2mm!important;bottom:-2.2mm!important;font-family:var(--serif)!important;font-size:30pt!important;font-weight:700!important;line-height:1!important;color:rgba(28,25,22,.05)!important;pointer-events:none!important}
body .fs-todo .fs-td-top{display:flex!important;align-items:center!important;gap:2mm!important}
body .fs-todo .fs-td-no{font-family:var(--serif)!important;font-size:20pt!important;font-weight:800!important;line-height:1!important;color:var(--fox-deep)!important;letter-spacing:.02em!important}
body .fs-todo .fs-td-tag{display:inline-flex!important;align-items:center!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.12em!important;line-height:1.5!important;padding:.1mm 1.4mm!important;color:var(--fox-deep)!important;border:.5pt solid var(--fox)!important;background:#fff!important;white-space:nowrap!important}
body .fs-todo .fs-td-check{margin-left:auto!important;display:inline-block!important;width:4.4mm!important;height:4.4mm!important;border:.75pt solid var(--line2)!important;background:#FCFBF8!important;flex:0 0 auto!important}
body .fs-todo .fs-td-b{position:relative!important;z-index:1!important;display:block!important;min-width:0!important}
body .fs-todo .fs-td-v{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;line-height:1.86!important;color:var(--ink2)!important}
body .fs-todo .fs-td-v b{color:var(--ink)!important;font-weight:800!important}

/* —— 响应式：只改排布，不隐藏内容 —— */
@media screen and (max-width:760px){
 body .fs-grade .fs-grade-axis{flex-wrap:wrap!important;gap:1.4mm 2.4mm!important}
 body .fs-grade .fs-ga-mid{flex:1 1 100%!important;order:2!important;font-size:6.2pt!important}
 body .fs-grade .fs-grade-bar{display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:1px!important}
 body .fs-grade .fs-gr{min-height:0!important;display:grid!important;grid-template-columns:10mm 20mm minmax(0,1fr)!important;align-items:baseline!important;gap:.4mm 2mm!important;padding:2.6mm 3.4mm!important}
 body .fs-grade .fs-gr-idx{position:static!important;grid-column:1!important;grid-row:1!important;font-size:7pt!important}
 body .fs-grade .fs-gr>b{grid-column:2!important;grid-row:1!important;font-size:13pt!important}
 body .fs-grade .fs-gr-now{grid-column:2!important;grid-row:2!important;justify-self:start!important}
 body .fs-grade .fs-gr-crit{grid-column:3!important;grid-row:1/span 2!important;margin-top:0!important;padding-top:0!important;border-top:0!important;align-self:center!important}
 body .fs-certs .fs-certs-sum{grid-template-columns:1fr!important}
 body .fs-certs .fs-ct-gh{flex-wrap:wrap!important}
 body .fs-certs .fs-ct-gdesc{margin-left:0!important;flex:1 1 100%!important;text-align:left!important}
 body .fs-certs .fs-ct{grid-template-columns:1fr!important;gap:1mm 0!important;padding:2.8mm 3.6mm 2.6mm 12mm!important}
 body .fs-certs .fs-ct::before{top:3.4mm!important;transform:none!important}
 body .fs-stages .fs-stg-grid{grid-template-columns:1fr!important}
 body .fs-todo .fs-td-grid{grid-template-columns:1fr!important}
 body .fs-todo .step-line.fs-step{padding:3.4mm 3.8mm 3.2mm!important;gap:2.4mm!important}
 body .fs-todo .fs-step-body p{font-size:11pt!important}
}
"""

CSS_FS_V6 = r"""
/* ===== 风水 v6 行动帖签条重设计（2026-12-21）：去橙块 / 照做块 / 孤立方块 —— 第一事 · 行动签 · 页脚打勾 ===== */
body .fs-todo .step-line.fs-step{align-items:center!important}
body .fs-todo .fs-step-seal{background:var(--ink)!important}
body .fs-todo .fs-step-body{gap:0!important;justify-content:center!important}
body .fs-todo .fs-td-top{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:2mm!important;padding:0 0 1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .fs-todo .fs-td-no{display:inline-flex!important;align-items:baseline!important;gap:1.1mm!important;min-width:0!important;font-family:var(--serif)!important;font-size:0!important;font-weight:400!important;color:var(--ink)!important;line-height:1!important;letter-spacing:0!important}
body .fs-todo .fs-td-no i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1!important;transform:translateY(-.5mm)!important}
body .fs-todo .fs-td-no b{font-family:var(--serif)!important;font-size:25pt!important;font-weight:800!important;line-height:1!important;color:var(--ink)!important}
body .fs-todo .fs-td-tag{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;flex:0 0 auto!important;border:0!important;background:transparent!important;padding:0!important;font-style:normal!important;font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:700!important;letter-spacing:.22em!important;line-height:1.4!important;color:var(--fox-deep)!important;white-space:nowrap!important}
body .fs-todo .fs-td-tag::before{content:""!important;display:inline-block!important;width:5mm!important;height:0!important;border-top:.5pt solid var(--line2)!important}
body .fs-todo .fs-td-b{padding-top:.2mm!important}
body .fs-todo .fs-td-foot{position:relative!important;z-index:1!important;display:flex!important;align-items:center!important;gap:1.8mm!important;margin-top:auto!important;padding-top:1.8mm!important;border-top:.5pt dotted var(--line2)!important}
body .fs-todo .fs-td-check{margin-left:0!important;width:3.6mm!important;height:3.6mm!important;border:.65pt solid var(--line2)!important;background:#fff!important;flex:0 0 auto!important}
body .fs-todo .fs-td-fin{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.1em!important;color:var(--faint)!important;line-height:1.4!important}
@media screen and (max-width:760px){
 body .fs-todo .fs-td-no b{font-size:21pt!important}
}
"""

CSS_V2 = CSS_V2 + "\n" + CSS_FS_XK + "\n" + CSS_FS_V3 + "\n" + CSS_FS_V5 + "\n" + CSS_FS_V6
