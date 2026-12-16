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


def _advice(soup):
    """9.1 趋吉 / 9.2 避凶：两块 fs-advice 图版 → 金标双翼行动盘（根类保留 fs-advice）。"""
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
            html = board_html("fs-advice", "ji", "趋吉", "2026 年全年 · 宜做与宜摆", items)
        else:
            html = board_html("fs-advice", "bi", "避凶", "2026 年全年 · 忌讳与化解", items)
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
