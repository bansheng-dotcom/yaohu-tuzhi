# -*- coding: utf-8 -*-
"""术法专属图鉴扩展公用辅助（DOM 读取 / 题头插入）。"""
from bs4 import BeautifulSoup


def txt(el):
    return el.get_text("", strip=True) if el else ""


def inner(el):
    return "".join(str(c) for c in el.contents).strip() if el else ""


def esc(s):
    return (str(s or "").replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def cap(el, title, sub, cls="xx-cap"):
    """在组件元素顶部插入统一题头（已存在则跳过）。"""
    if el is None:
        return
    for c in el.find_all(recursive=False):
        if cls in (c.get("class") or []):
            return
    node = BeautifulSoup(
        f'<div class="{cls}"><b>{esc(title)}</b><span>{esc(sub)}</span></div>',
        "html.parser").find()
    el.insert(0, node)


def soup_of(html):
    """字符串 → 节点（取第一个标签）。"""
    return BeautifulSoup(html, "html.parser").find()


def frag(html):
    """字符串 → 节点列表（可含多个根）。"""
    return list(BeautifulSoup(html, "html.parser").contents)


# ==========================================================================
# 金标同款「趋吉避凶 / 风险边界 / 白话总结」公用组件（2026-12-17）
# 结构对齐四份金标：06_八字.html / 06_八字02样例.html / 07_紫微.html / 07_紫薇02样例.html
# ==========================================================================

GOLD_UI_CSS = r"""
/* ===== 金标同款：双翼行动盘（趋吉 / 避凶）+ 七件套环阵，任何条数都不留空白格 ===== */
body .art-board{display:block!important;margin:3mm 0 5.6mm;padding:0!important;border:0!important;background:none!important}
body .art-board .artb-rail{display:grid;grid-template-columns:minmax(0,1fr) 42mm minmax(0,1fr);gap:3mm;align-items:stretch}
body .art-board .artb-rail--solo{grid-template-columns:minmax(0,1fr) 42mm}
body .art-board .artb-col{display:flex;flex-direction:column;gap:3mm;min-width:0}
body .art-board .artb-tile{--tc:var(--fox);position:relative;flex:1 1 auto;display:flex!important;flex-direction:column;min-width:0;padding:3.4mm 3.8mm 3.2mm!important;background:#fff!important;border:.5pt solid var(--line2)!important;border-top:2px solid var(--tc)!important;overflow:hidden;gap:0!important}
body .art-board--bi .artb-tile{--tc:var(--cinnabar)}
body .art-board--bi .artb-tile::after{content:"忌";position:absolute;right:2.6mm;bottom:.6mm;z-index:0;font-family:var(--serif);font-size:28pt;font-weight:900;line-height:1;color:rgba(192,57,43,.055);pointer-events:none}
body .art-board .artb-head{position:relative;z-index:1;display:flex!important;align-items:baseline!important;gap:2mm!important;padding:0 0 1.5mm!important;margin:0 0 1.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .art-board .artb-no{font-family:var(--serif)!important;font-size:13pt!important;font-weight:900!important;line-height:1!important;color:var(--tc)!important;letter-spacing:-.02em;flex:0 0 auto}
body .art-board .artb-title{margin:0!important;font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:800!important;line-height:1.42!important;letter-spacing:.04em;color:var(--ink)!important}
body .art-board .artb-body{position:relative;z-index:1;flex:1 1 auto;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;line-height:1.72!important;letter-spacing:.01em;color:var(--ink)!important;text-align:justify;text-justify:inter-ideograph}
body .art-board .artb-body b{font:inherit!important;color:inherit!important}
body .art-board--bi .artb-body{font-family:var(--sans)!important;font-size:8.6pt!important;font-weight:400!important;line-height:1.86!important;color:var(--ink2)!important}
body .art-board--bi .artb-body b{font-weight:700!important;color:var(--ink)!important}
body .art-board .artb-note{position:relative;z-index:1;display:flex;align-items:flex-start;gap:1.6mm;margin:auto 0 0!important;padding:2mm 0 0!important;font-family:var(--sans)!important;font-size:7.5pt!important;line-height:1.7!important;color:var(--muted)!important}
body .art-board .artb-note::before{content:"";flex:0 0 auto;width:1.3mm;height:1.3mm;margin-top:1.2mm;background:var(--fox-deep)}
body .art-board--bi .artb-note::before{background:var(--cinnabar)}
body .art-board .artb-hub{position:relative;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1.6mm;padding:4mm 3mm!important;background:#FAF8F2!important;border:.5pt solid var(--line2)!important;text-align:center;min-height:0!important}
body .art-board--bi .artb-hub{background:#FCF6F4!important}
body .art-board .artb-hub::before{content:"";position:absolute;inset:1.4mm;border:.5pt solid var(--line2);pointer-events:none}
body .art-board .artb-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:8.6mm!important;height:8.6mm!important;border:0!important;background:var(--cinnabar)!important;color:#fff!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-3deg)}
body .art-board .artb-hub b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:900!important;letter-spacing:.14em;color:var(--ink)!important;line-height:1.42}
body .art-board .artb-hub em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:800!important;letter-spacing:.06em!important;line-height:1.7!important;color:var(--fox-deep)!important;max-width:100%}
body .art-board--bi .artb-hub em{color:var(--cinnabar)!important}
body .art-board .artb-extra{display:flex!important;flex-wrap:wrap;gap:3mm;margin-top:3mm}
body .art-board .artb-extra > .artb-tile{flex:1 1 100%;min-width:0}
body .art-board .artb-extra.count-2 > .artb-tile{flex:1 1 calc(50% - 1.5mm);min-width:calc(50% - 1.5mm)}
body .art-board .artb-extra.count-3 > .artb-tile{flex:1 1 calc(33.333% - 2mm);min-width:calc(33.333% - 2mm)}
/* 环阵（七件套）：3×3 九格全填满（7 牌 + 中宫 + 原则格） */
body .art-board--ring .artb-ring{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;grid-template-rows:repeat(3,auto)!important;gap:1px!important;padding:1px!important;background:var(--line)!important;border:.5pt solid var(--line2)!important;overflow:hidden}
body .art-board--ring .artb-ring > .artb-tile{min-height:37mm!important;border:0!important;background:#fff!important}
body .art-board--ring .artb-hub{grid-area:2/2;background:#FAF8F2!important;border:0!important}
body .art-board--ring .artb-hub::before{display:none}
body .art-board--ring .artb-relay{grid-area:2/1;display:flex;flex-direction:column;justify-content:center;gap:1.6mm;padding:3.6mm 3.8mm;background:#FCFBF8!important}
body .art-board--ring .artb-relay span{font-family:var(--sans);font-size:6.8pt;font-weight:800;letter-spacing:.18em;color:var(--faint)}
body .art-board--ring .artb-relay p{margin:0;font-family:var(--serif);font-size:9.4pt;font-weight:800;line-height:1.72;color:var(--ink2)}
/* 责任盘：风险边界统一 verdict-card 直出（金标 06_八字 形态） */
body .verdict-card.art-vc-plain .vc-body .source-p{font-family:var(--serif);font-size:9.3pt;line-height:1.95;color:var(--ink2)}
body .verdict-card.art-vc-plain .vc-body .source-p.point{margin-top:2.4mm}
@media (max-width:860px){
  body .art-board .artb-rail,body .art-board .artb-rail--solo{grid-template-columns:1fr!important}
  body .art-board .artb-hub{order:-1}
  body .art-board .artb-extra.count-2 > .artb-tile,body .art-board .artb-extra.count-3 > .artb-tile{flex:1 1 100%;min-width:100%}
  body .art-board--ring .artb-ring{grid-template-columns:1fr!important}
  body .art-board--ring .artb-ring > .artb-tile,body .art-board--ring .artb-hub,body .art-board--ring .artb-relay{grid-area:auto!important}
  body .art-board--ring .artb-ring > .artb-tile{min-height:0!important}
}
"""


def _tile_html(idx, item):
    title = item.get("title", "") or ""
    body = item.get("body", "") or ""
    note = item.get("note", "") or ""
    no = "%02d" % (idx + 1)
    style = item.get("style", "")
    st = f' style="{style}"' if style else ""
    note_html = f'<div class="artb-note">{note}</div>' if note else ""
    return (f'<article class="artb-tile"{st}><div class="artb-head">'
            f'<span class="artb-no">{no}</span><h5 class="artb-title">{title}</h5></div>'
            f'<div class="artb-body">{body}</div>{note_html}</article>')


def board_html(root_cls, kind, hub_title, hub_sub, items, relay="顺用神之势 · 落到可执行动作",
               seal=None):
    """金标同款趋吉/避凶行动盘。

    root_cls: 保留的专属根类（如 "xl-actions"），与 .art-board 并列输出
    kind    : "ji"（趋吉）/ "bi"（避凶）
    items   : [{"title": HTML, "body": HTML, "note": HTML(可空)}, ...]
    返回 HTML 字符串；不要给 items 传空。
    """
    items = [x for x in (items or []) if x]
    if not items:
        return ""
    seal = seal or ("趋" if kind == "ji" else "避")
    kind_cls = "art-board--ji" if kind == "ji" else "art-board--bi"
    hub = (f'<div class="artb-hub"><span class="artb-seal">{esc(seal)}</span>'
           f'<b>{esc(hub_title)}</b><em>{esc(hub_sub)}</em></div>')
    n = len(items)
    if kind == "ji" and n == 7:
        areas = ["1/1", "1/2", "1/3", "2/3", "3/3", "3/2", "3/1"]
        tiles = []
        for i, it in enumerate(items):
            d = dict(it)
            d["style"] = f"grid-area:{areas[i]}"
            tiles.append(_tile_html(i, d))
        relay_html = (f'<div class="artb-relay"><span>取象原则</span>'
                      f'<p>{relay}</p></div>')
        return (f'<div class="{root_cls} art-board art-board--ring {kind_cls}">'
                f'<div class="artb-ring">{"".join(tiles)}{relay_html}{hub}</div></div>')
    if n >= 5:
        lv = list(enumerate(items))[:2]
        rv = list(enumerate(items))[2:4]
        ev = list(enumerate(items))[4:]
    elif n == 4:
        lv = list(enumerate(items))[:2]
        rv = list(enumerate(items))[2:4]
        ev = []
    elif n == 3:
        lv = list(enumerate(items))[:2]
        rv = list(enumerate(items))[2:]
        ev = []
    elif n == 2:
        lv = list(enumerate(items))[:1]
        rv = list(enumerate(items))[1:]
        ev = []
    else:
        lv = list(enumerate(items))
        rv = []
        ev = []
    left = "".join(_tile_html(i, it) for i, it in lv)
    right = "".join(_tile_html(i, it) for i, it in rv)
    if rv:
        rail = (f'<div class="artb-rail"><div class="artb-col">{left}</div>'
                f'{hub}<div class="artb-col">{right}</div></div>')
    else:
        rail = (f'<div class="artb-rail artb-rail--solo"><div class="artb-col">{left}</div>'
                f'{hub}</div>')
    extra = ""
    if ev:
        cnt = min(len(ev), 3) if len(ev) != 1 else 1
        if len(ev) == 2:
            cnt = 2
        elif len(ev) >= 3:
            cnt = 3
        extra = (f'<div class="artb-extra count-{cnt}">'
                 + "".join(_tile_html(i, it) for i, it in ev) + "</div>")
    return f'<div class="{root_cls} art-board {kind_cls}">{rail}{extra}</div>'


def summary_html(num, lead, items, title="白话总结", sub="给你自己看的一段",
                 kicker="白话 · 说人话"):
    """金标同款 bh-summary 白话总结组件（section.bh-summary.art-derived）。"""
    nos = ["其一", "其二", "其三", "其四", "其五", "其六"]
    items = [x for x in (items or []) if x]
    lis = "".join(
        f'<article class="bh-item"><span class="bh-no">{nos[i] if i < len(nos) else "其" + str(i + 1)}</span>'
        f'<div class="bh-v">{v}</div></article>'
        for i, v in enumerate(items))
    list_html = f'<div class="bh-list">{lis}</div>' if lis else ""
    num_html = f'<span class="bh-num">{esc(num)}</span>' if num else ""
    return (f'<section class="bh-summary art-derived" data-art="baihua">'
            f'<header class="bh-head"><span class="bh-kicker">{esc(kicker)}</span>'
            f'<b class="bh-title">{esc(title)}</b><em class="bh-sub">{esc(sub)}</em>{num_html}</header>'
            f'<p class="bh-lead">{lead}</p>{list_html}</section>')


def risk_html(entries, root_cls="", disclaimer="", head="逐句落到本盘"):
    """金标同款风险边界：article.verdict-card.art-vc-plain（可带 root_cls 保留旧根类）。

    entries: [
      {"label": "本盘边界", "text": HTML, "key": "landing"},   # 带 p-label 的点
      {"text": HTML},                                          # 普通 source-p 段
    ]
    disclaimer: 原样传入的免责声明内层 HTML（输出为 blockquote.art-note-line），可空。
    """
    ps = []
    for e in entries:
        text = e.get("text", "") or ""
        label = e.get("label", "") or ""
        if label:
            key = e.get("key", "default") or "default"
            ps.append(
                f'<p class="source-p point" data-k="{esc(label)}" data-key="{key}">'
                f'<span class="p-label">{esc(label)}</span>{text}</p>')
        else:
            ps.append(f'<p class="source-p">{text}</p>')
    cls = "verdict-card art-vc-plain" + ((" " + root_cls) if root_cls else "")
    out = (f'<article class="{cls}">'
           f'<div class="vc-head art-vc-head-mini" data-k="{esc(head)}"><span>{esc(head)}</span></div>'
           f'<div class="vc-body">{"".join(ps)}</div></article>')
    if disclaimer:
        out += f'<blockquote class="quote md-quote art-note-line">{disclaimer}</blockquote>'
    return out


# ==========================================================================
# v1.16 新字段视觉层公用：盘面影响总表 F 表卡读取 + 挂载位置
# ==========================================================================

_CARD_SEL = ".zwi-card, .fs-imp-card, .xl-iw-card, .jki-card"
_VAL_SEL = ".zwi-val, .fs-imp-val, .xl-iw-val, .jki-val"
_DESC_SEL = ".zwi-desc, .fs-imp-desc, .xl-iw-desc, .jki-desc"
_TAG_SEL = ".zwi-tag, .fs-imp-tag, .xl-iw-tag, .jki-tag"
_IMPACT_SEL = ".zw-impact, .fs-impact, .xl-impact, .jk-impact"


def cards_of(soup):
    """取盘面影响总表全部 F 表卡（主表 + details.imp-more 余项）：title / val / desc / tag。"""
    out = []
    for el in soup.select(_CARD_SEL):
        h5 = el.find("h5")
        if h5 is None:
            continue
        out.append({
            "el": el,
            "title": txt(h5),
            "val": txt(el.select_one(_VAL_SEL)),
            "desc": txt(el.select_one(_DESC_SEL)),
            "tag": txt(el.select_one(_TAG_SEL)),
        })
    return out


def pick_card(cards, *titles):
    """按卡标题精确取第一张有盘面值的卡；取不到返回 None。"""
    for t in titles:
        for c in cards:
            if c["title"] == t and c["val"]:
                return c
    return None


def insert_after_impact(soup, node):
    """把组件插到主盘面影响总表（非 details.imp-more 内的那份）之后。"""
    if node is None:
        return
    main = None
    for imp in soup.select(_IMPACT_SEL):
        if imp.find_parent("details", class_="imp-more") is None:
            main = imp
            break
    if main is None:
        imp_list = soup.select(_IMPACT_SEL)
        main = imp_list[0] if imp_list else None
    if main is not None:
        main.insert_after(node)
    else:
        page = soup.select_one(".page") or soup.body or soup
        page.append(node)


# ==========================================================================
# 12–20 九术典藏 v3 共用基座（仅随 9 个术法模块的 CSS_V2 追加，不影响 01–11）
# 设计语言：纸白底 + 上下墨线 + 发丝分格 + 墨方印题头 + 五色语义（狐橙/青玉/朱砂/赭金/墨）
# ==========================================================================

V3_BASE_CSS = r"""
/* ===== 典藏 v3 共用基座（12–20 九术；仅随各术专属 CSS 注入） =====
   .xv-cap 只作语义标记：不改各术既有题头的线框 / 内距 / 底色 / 对齐（防线框漂移），
   仅隐藏旧方点，并把墨方印作为 b 的首个内联子元素放进题名（不改变题头高度与框线）。 */
body .xv-cap::before,body .xv-cap::after{content:none!important;display:none!important}
body .xv-cap b::before,body .xv-cap b::after{content:none!important;display:none!important}
body .xv-cap b>.xv-seal{width:4.8mm!important;height:4.8mm!important;font-size:6.8pt!important;
  margin:0 .4mm 0 0!important;transform:rotate(-2deg)!important}
body .xv-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  flex:0 0 auto!important;width:6.2mm!important;height:6.2mm!important;padding:0!important;
  background:var(--ink)!important;color:#fff!important;font-style:normal!important;
  font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:800!important;
  line-height:1!important;letter-spacing:0!important;border:0!important;border-radius:0!important;
  transform:rotate(-2deg)!important}
body .xv-seal--fox{background:var(--fox-deep)!important}
body .xv-seal--jade{background:var(--jade-deep)!important}
body .xv-seal--cin{background:var(--cinnabar)!important}
body .xv-seal--ochre{background:var(--ochre)!important}
body .xv-seal--line{background:#fff!important;color:var(--ink)!important;border:.6pt solid var(--ink)!important}
/* 盘面顶栏 KPI 槽 */
body .xv-kpis{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(30mm,1fr))!important;
  gap:1px!important;background:var(--line2)!important;border-bottom:.5pt solid var(--line2)!important}
body .xv-kpi{display:flex!important;flex-direction:column!important;gap:.7mm!important;min-width:0!important;
  padding:2.4mm 4mm 2.2mm!important;background:#fff!important}
body .xv-kpi i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
  font-weight:800!important;letter-spacing:.16em!important;color:var(--muted)!important;line-height:1.4!important}
body .xv-kpi b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:800!important;
  line-height:1.4!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .xv-kpi em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
  font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.55!important}
body .xv-kpi.fox b{color:var(--fox-deep)!important}
body .xv-kpi.jade b{color:var(--jade-deep)!important}
body .xv-kpi.cin b{color:var(--cinnabar)!important}
body .xv-kpi.ochre b{color:var(--ochre)!important}
/* 图注三列 */
body .xv-foot{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:0!important;margin:0!important;padding:0!important;border-top:.5pt solid var(--line)!important;background:#fff!important}
/* 上方区块已有底部分隔线的盘图，图注不再重复画顶线（防双线框漂移） */
body figure.tyv-pan .xv-foot,body figure.swv-pan .xv-foot,body figure.xsv-pan .xv-foot{border-top:0!important}
body .xv-foot>div{min-width:0!important;padding:2.6mm 4mm 2.8mm!important;border-right:.5pt solid var(--line)!important}
body .xv-foot>div:last-child{border-right:0!important}
body .xv-foot i{display:flex!important;align-items:center!important;gap:1.4mm!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;
  letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.4!important;margin-bottom:1mm!important}
body .xv-foot i::before{content:""!important;flex:0 0 auto!important;width:1.5mm!important;height:1.5mm!important;background:var(--fox)!important}
body .xv-foot p{margin:0!important;padding:0!important;border:0!important;background:transparent!important;
  font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
  line-height:1.74!important;color:var(--ink2)!important}
/* 语义小签 / 方章 */
body .xv-tag{display:inline-flex!important;align-items:center!important;justify-content:center!important;
  padding:.15mm 1.5mm!important;font-style:normal!important;font-family:var(--sans)!important;
  font-size:6.2pt!important;font-weight:800!important;letter-spacing:.06em!important;line-height:1.55!important;
  white-space:nowrap!important;border:.5pt solid var(--line2)!important;background:#fff!important;color:var(--muted)!important}
body .xv-tag.fox{border-color:var(--fox)!important;color:var(--fox-deep)!important;background:var(--fox-wash)!important}
body .xv-tag.jade{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:var(--jade-wash)!important}
body .xv-tag.cin{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .xv-tag.ochre{border-color:var(--ochre)!important;color:var(--ochre)!important;background:var(--ochre-wash)!important}
body .xv-tag.ink{border-color:var(--ink)!important;color:#fff!important;background:var(--ink)!important}
/* 分格网格：共享发丝边框，任意列数都由子项 ::after 或背景透出 */
body .xv-grid{display:grid!important;gap:1px!important;background:var(--line)!important;
  border:.5pt solid var(--line2)!important;margin:0!important;padding:0!important;border-radius:0!important;overflow:hidden!important}
body .xv-cell{position:relative!important;min-width:0!important;background:#fff!important;padding:2.8mm 3.4mm!important;
  border:0!important;border-radius:0!important;box-shadow:none!important}
/* 水平分值条 */
body .xv-meter{display:block!important;height:1.8mm!important;background:var(--line)!important;overflow:hidden!important;border-radius:0!important}
body .xv-meter>u{display:block!important;height:100%!important;background:var(--fox)!important;text-decoration:none!important}
@media (max-width:860px){
  body .xv-foot{grid-template-columns:1fr!important}
  body .xv-foot>div{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
  body .xv-foot>div:last-child{border-bottom:0!important}
  body .xv-kpis{grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media (max-width:640px){
  body .xv-kpis{grid-template-columns:1fr!important}
  body .xv-cap>span{flex:1 1 100%!important;text-align:left!important}
}
"""


def xv_seal(ch, tone=""):
    """典藏墨方印：tone 取 fox/jade/cin/ochre/line，默认墨。"""
    cls = "xv-seal" + ((" xv-seal--" + tone) if tone else "")
    return f'<i class="{cls}">{esc(ch)}</i>'


def xv_cap_html(seal, title, sub, seal_tone="", extra_cls=""):
    """统一题头：方印 + 衬线题 + 右副标。"""
    cls = "xv-cap" + ((" " + extra_cls) if extra_cls else "")
    return (f'<div class="{cls}">{xv_seal(seal, seal_tone)}<b>{esc(title)}</b>'
            f'<span>{esc(sub)}</span></div>')


def xv_foot(foot_items):
    """三列图注：foot_items = [(标签, 文本), ...] 或 [(标签, 文本, 列宽)]；标签自动补到三项。"""
    items = [(k, v) for k, v in (foot_items or []) if (k or v)]
    if not items:
        return ""
    while len(items) < 3:
        items.append(("", ""))
    return ('<div class="xv-foot">' + "".join(
        f'<div><i>{esc(k)}</i><p>{esc(v) if not str(v).lstrip().startswith("<") else v}</p></div>'
        for k, v in items[:3]) + '</div>')


# ==========================================================================
# 15–20 六术 v4「典藏册页」共用基座（2026-12-22）
# 仅由 15_射覆 / 16_失物寻人 / 17_测字 / 18_相术 / 19_天文占 / 20_其他 六个
# atlas_ext 模块追加并注入 body[data-xv4="1"]；不进入全局 ART_CSS，不影响 01–14。
# 设计语言：纸白底 + 上墨线下发丝线 + 墨方印题头 + 判词账 + 名物笺 + 语义五色。
# ==========================================================================

def xv4_activate(soup, slug=""):
    """在 body 上打 v4 作用域标记（幂等）。"""
    if soup is None:
        return soup
    body = getattr(soup, "body", None)
    if body is None and getattr(soup, "name", None) == "body":
        body = soup
    if body is not None:
        body["data-xv4"] = "1"
        if slug:
            body["data-xv4-art"] = slug
    return soup


def xv4_mark(soup, selectors, cls="xv4-panel"):
    """给匹配选择器的元素追加标记类（幂等）。"""
    if soup is None:
        return soup
    for sel in selectors:
        for el in soup.select(sel):
            if el.find_parent("figure", class_="pan-card") is not None:
                continue
            c = list(el.get("class") or [])
            if cls not in c:
                el["class"] = c + [cls]
    return soup


def xv4_caps(soup, selector=".xv-cap"):
    """给各术全部题头追加 .xv4-cap（统一 v4 题头版式）。"""
    if soup is None:
        return soup
    for el in soup.select(selector):
        c = list(el.get("class") or [])
        if "xv4-cap" not in c:
            el["class"] = c + ["xv4-cap"]
    return soup


_XV4_TONE_RULES = (
    ("ji", r"白话|一句话定性|释义|通俗|翻译|说人话|结论"),
    ("cin", r"反例|提醒|风险|边界|分歧|存疑|禁忌|注意|矛盾|盲|限制|不足|错"),
    ("ochre", r"落到|套到|本盘|本卦|本命|你身上|做法|建议|转折|行动|取舍"),
    ("ink", r"依据|原文|出处|读法|证据|凭据|来源|怎么读|原文推演|映照"),
    ("fox", r"术语解读|解释|功能|标记|标记点|问"),
)


def xv4_tone_of(label, key=""):
    """判词标签 → 语义色名（ji 青玉 / cin 朱砂 / ochre 赭金 / ink 墨灰 / fox 狐橙）。"""
    import re as _re
    t = (label or "") + " " + (key or "")
    for tone, pat in _XV4_TONE_RULES:
        if _re.search(pat, t):
            return tone
    return "fox"


def xv4_points(soup, selector="p.source-p.point"):
    """把 p.source-p.point 收敛为「判词账」：左轨标签 + 两位序 + 右栏正文。

    只增包裹层 span.xv4-pk 与语义属性，不改文字/不删节点/不碰已有 .p-label；
    幂等（已带 .xv4-pt 的跳过）。
    """
    if soup is None:
        return soup
    for p in list(soup.select(selector)):
        cls = list(p.get("class") or [])
        if "xv4-pt" in cls or "xv4-pt-head" in cls:
            continue
        lab = p.select_one(":scope > .p-label")
        if lab is None and selector != "p.source-p.point":
            continue
        label_txt = txt(lab) if lab is not None else ""
        key = p.get("data-k") or ""
        # 收集非标签内容（保持顺序），跳过空白节点；无正文者作「判词小标」处理
        rest = []
        for node in list(p.contents):
            if lab is not None and node is lab:
                continue
            if getattr(node, "name", None) is None and not str(node).strip():
                continue
            rest.append(node)
        has_body = any(
            (txt(node) if getattr(node, "get_text", None) is not None else str(node)).strip()
            for node in rest)
        if lab is not None and not has_body:
            p["class"] = cls + ["xv4-pt-head"]
            p["data-xv4-tone"] = xv4_tone_of(label_txt, key)
            continue
        pk = soup.new_tag("span")
        pk["class"] = ["xv4-pk"]
        for node in rest:
            pk.append(node.extract())
        p.append(pk)
        p["class"] = cls + ["xv4-pt"]
        p["data-xv4-haslabel"] = "1" if lab is not None else "0"
        p["data-xv4-tone"] = xv4_tone_of(label_txt, key)
    return soup


V4_BASE_CSS = r"""
/* ===== 15–20 六术 v4 典藏册页共用基座（2026-12-22） =====
   仅随 15–20 六术模块 CSS_V2 追加；作用域 body[data-xv4="1"]，不影响 01–14。 */

/* —— 通用排版治理：孤行/断行/长词 —— */
body[data-xv4="1"] .page p,body[data-xv4="1"] .page li{text-wrap:pretty}
body[data-xv4="1"] .page h2,body[data-xv4="1"] .page h3{text-wrap:balance}
body[data-xv4="1"] .page .source-p,body[data-xv4="1"] .page .gl-q,
body[data-xv4="1"] .page .gl-a,body[data-xv4="1"] .page .lead-p span{
  line-break:strict!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .art-board .artb-tile{overflow:visible!important}
body[data-xv4="1"] .art-board .artb-body{text-wrap:pretty!important;line-break:strict!important}

/* —— 顶层图鉴册页框：上 1pt 墨线 + 下 .5pt 发丝线；去侧框 / 圆角 / 阴影 —— */
body[data-xv4="1"] .xv4-panel{margin:3.6mm 0 6mm!important;padding:0!important;border:0!important;
  border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
  border-radius:0!important;box-shadow:none!important;overflow:hidden!important}
body[data-xv4="1"] .xv4-panel > .xv4-cap{background:#fff!important}

/* —— 统一题头：墨方印 + 11pt 衬线题 + 右附标 —— */
body[data-xv4="1"] .xv4-cap{display:flex!important;align-items:center!important;
  justify-content:space-between!important;flex-wrap:wrap!important;gap:1.4mm 4mm!important;
  padding:2.6mm 4mm 2.2mm!important;background:#fff!important;border:0!important;
  border-bottom:.5pt solid var(--ink)!important;text-align:left!important;min-height:0!important}
body[data-xv4="1"] .xv4-cap > b{display:inline-flex!important;align-items:center!important;
  gap:2.2mm!important;min-width:0!important;font-family:var(--serif)!important;
  font-size:11pt!important;font-weight:800!important;letter-spacing:.12em!important;
  line-height:1.35!important;color:var(--ink)!important;text-wrap:balance!important}
body[data-xv4="1"] .xv4-cap > b::before,body[data-xv4="1"] .xv4-cap > b::after{
  content:none!important;display:none!important}
body[data-xv4="1"] .xv4-cap > b > .xv-seal,body[data-xv4="1"] .xv4-cap > .xv-seal{
  flex:0 0 4.8mm!important;width:4.8mm!important;height:4.8mm!important;padding:0!important;
  margin:0!important;font-size:7.2pt!important;line-height:1!important;letter-spacing:0!important;
  transform:none!important;border-radius:0!important}
body[data-xv4="1"] .xv4-cap > span{margin-left:auto!important;max-width:68%!important;
  font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
  letter-spacing:.06em!important;line-height:1.55!important;color:var(--muted)!important;
  text-align:right!important;white-space:normal!important;overflow-wrap:anywhere!important}

/* —— 判词账：p.source-p.point → 左轨标签（两位序）+ 右栏正文 —— */
body[data-xv4="1"] .verdict-card,body[data-xv4="1"] .xv4-panel{counter-reset:xv4pt}
body[data-xv4="1"] .source-p.point.xv4-pt{display:grid!important;
  grid-template-columns:30mm minmax(0,1fr)!important;column-gap:0!important;row-gap:0!important;
  align-items:stretch!important;margin:0!important;padding:0!important;border:0!important;
  border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:transparent!important;
  font-family:var(--serif)!important}
body[data-xv4="1"] .source-p.point.xv4-pt:last-child{border-bottom:0!important}
body[data-xv4="1"] .source-p.point.xv4-pt > .p-label{display:flex!important;
  align-items:flex-start!important;justify-content:flex-start!important;gap:1.8mm!important;
  width:auto!important;max-width:none!important;margin:0!important;
  padding:2.4mm 2.6mm 2.4mm 3mm!important;position:static!important;white-space:normal!important;
  border:0!important;border-left:1.8pt solid var(--tone,var(--fox-deep))!important;
  border-radius:0!important;background:#FCFBF8!important;color:var(--tone,var(--fox-deep))!important;
  font-family:var(--serif)!important;font-size:8.3pt!important;font-weight:800!important;
  letter-spacing:.04em!important;line-height:1.55!important;vertical-align:baseline!important;
  text-wrap:balance!important}
body[data-xv4="1"] .source-p.point.xv4-pt > .p-label::before{counter-increment:xv4pt!important;
  content:counter(xv4pt,decimal-leading-zero)!important;display:block!important;
  flex:0 0 auto!important;width:auto!important;height:auto!important;margin-top:.5mm!important;
  background:none!important;border:0!important;font-family:var(--num)!important;
  font-size:6.4pt!important;font-weight:700!important;letter-spacing:.02em!important;
  color:var(--faint)!important;line-height:1.4!important}
body[data-xv4="1"] .source-p.point.xv4-pt > .xv4-pk{display:block!important;min-width:0!important;
  padding:2.4mm 0 2.4mm 4.2mm!important;font-family:var(--serif)!important;font-size:8.5pt!important;
  font-weight:600!important;line-height:1.86!important;letter-spacing:.01em!important;
  color:var(--ink2)!important;text-align:justify!important;text-justify:inter-ideograph!important;
  text-wrap:pretty!important;line-break:strict!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .source-p.point.xv4-pt > .xv4-pk b{font-weight:700!important;color:var(--ink)!important}
body[data-xv4="1"] .source-p.point.xv4-pt[data-xv4-tone="ji"]{--tone:var(--jade-deep)}
body[data-xv4="1"] .source-p.point.xv4-pt[data-xv4-tone="cin"]{--tone:var(--cinnabar)}
body[data-xv4="1"] .source-p.point.xv4-pt[data-xv4-tone="ochre"]{--tone:var(--ochre)}
body[data-xv4="1"] .source-p.point.xv4-pt[data-xv4-tone="ink"]{--tone:var(--ink2)}
body[data-xv4="1"] .source-p.point.xv4-pt[data-xv4-tone="fox"]{--tone:var(--fox-deep)}
body[data-xv4="1"] .source-p.point.xv4-pt[data-xv4-haslabel="0"]{grid-template-columns:minmax(0,1fr)!important}
body[data-xv4="1"] .source-p.point.xv4-pt[data-xv4-haslabel="0"] > .xv4-pk{padding-left:0!important}
/* 只有标签、没有正文的点（原为分节小标）：作判词小标，不占整行空栏 */
body[data-xv4="1"] .source-p.point.xv4-pt-head{display:flex!important;align-items:center!important;
  gap:2mm!important;margin:2.4mm 0 .8mm!important;padding:1.2mm 0 1mm 3mm!important;
  border:0!important;border-left:1.8pt solid var(--tone,var(--fox-deep))!important;
  background:transparent!important;font-family:var(--serif)!important;font-size:9.4pt!important;
  font-weight:800!important;letter-spacing:.06em!important;line-height:1.5!important;
  color:var(--ink)!important}
body[data-xv4="1"] .source-p.point.xv4-pt-head > .p-label{position:static!important;
  display:inline-flex!important;align-items:center!important;gap:1.8mm!important;width:auto!important;
  margin:0!important;padding:0!important;border:0!important;border-radius:0!important;
  background:transparent!important;color:var(--ink)!important;font-family:inherit!important;
  font-size:inherit!important;font-weight:inherit!important;letter-spacing:inherit!important;
  line-height:inherit!important;white-space:normal!important}
body[data-xv4="1"] .source-p.point.xv4-pt-head > .p-label::before{content:""!important;
  display:block!important;width:1.8mm!important;height:1.8mm!important;margin:0!important;
  background:var(--tone,var(--fox-deep))!important;border:0!important}
body[data-xv4="1"] .source-p.point.xv4-pt-head[data-xv4-tone="cin"]{--tone:var(--cinnabar)}
body[data-xv4="1"] .source-p.point.xv4-pt-head[data-xv4-tone="ji"]{--tone:var(--jade-deep)}
body[data-xv4="1"] .source-p.point.xv4-pt-head[data-xv4-tone="ochre"]{--tone:var(--ochre)}
body[data-xv4="1"] .source-p.point.xv4-pt-head[data-xv4-tone="ink"]{--tone:var(--ink2)}

/* —— 名物小抄（术语小抄）→ 双栏名物笺 —— */
body[data-xv4="1"] .at-gloss{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:1px!important;margin:3.6mm 0 6mm!important;padding:0!important;background:var(--line)!important;
  border:0!important;border-top:1pt solid var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;
  counter-reset:xv4gl!important}
body[data-xv4="1"] .atg-item{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;
  grid-template-areas:"term def" "term src"!important;gap:.8mm 3.2mm!important;align-items:start!important;
  min-width:0!important;padding:3mm 4mm 3.2mm!important;background:#fff!important;border:0!important}
body[data-xv4="1"] .atg-item b{grid-area:term!important;font-family:var(--serif)!important;
  font-size:10.4pt!important;font-weight:800!important;line-height:1.5!important;
  letter-spacing:.04em!important;color:var(--ink)!important}
body[data-xv4="1"] .atg-item p{grid-area:def!important;margin:0!important;font-family:var(--serif)!important;
  font-size:8.4pt!important;font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important;
  text-wrap:pretty!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .atg-item em{grid-area:src!important;font-style:normal!important;
  font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
  line-height:1.6!important;letter-spacing:.03em!important;color:var(--muted)!important;
  border:0!important;padding:0!important;margin-top:.6mm!important}
body[data-xv4="1"] .atg-item:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 经义对读 gloss：原句 / 白话 两栏账 —— */
body[data-xv4="1"] .page .gloss{margin:2.4mm 0 3.6mm!important}
body[data-xv4="1"] .page .gl-row{grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr)!important}
body[data-xv4="1"] .page .gl-q{padding:2.6mm 4mm!important;font-size:8.9pt!important;
  font-weight:600!important;line-height:1.88!important;background:#FCFBF8!important;
  text-wrap:pretty!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .page .gl-a{padding:2.6mm 4mm!important;font-size:8.7pt!important;
  line-height:1.88!important;background:#fff!important;text-align:justify!important;
  text-wrap:pretty!important;overflow-wrap:anywhere!important}
body[data-xv4="1"] .page .gl-a b{font-weight:700!important;color:var(--ink)!important}

/* —— 宽屏 / 窄屏 —— */
@media (max-width:860px){
  body[data-xv4="1"] .at-gloss{grid-template-columns:1fr!important}
  body[data-xv4="1"] .atg-item:last-child:nth-child(odd){grid-column:auto!important}
  body[data-xv4="1"] .page .gl-row{grid-template-columns:1fr!important}
  body[data-xv4="1"] .page .gl-q{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
  body[data-xv4="1"] .xv4-cap{align-items:flex-start!important}
  body[data-xv4="1"] .xv4-cap > span{flex:0 0 auto!important;max-width:100%!important;
    width:100%!important;margin-left:0!important;text-align:left!important}
}
@media (max-width:640px){
  body[data-xv4="1"] .source-p.point.xv4-pt{grid-template-columns:1fr!important}
  body[data-xv4="1"] .source-p.point.xv4-pt > .p-label{border-left:0!important;
    border-top:1.8pt solid var(--tone,var(--fox-deep))!important;padding:2mm 3mm!important}
  body[data-xv4="1"] .source-p.point.xv4-pt > .xv4-pk{padding:2.2mm 0 2.6mm!important}
  body[data-xv4="1"] .atg-item{grid-template-columns:1fr!important;grid-template-areas:"term" "def" "src"!important}
}
"""
