# -*- coding: utf-8 -*-
"""七政四余 专属图鉴扩展（第二轮设计整改）。

在原 bespoke 重排（_qz_v2_polish）与 report_art.enrich 之后执行：只重排结构、换金标
组件外壳，不改写原文事实与结论。
  - 9.1 趋吉（qz-actions，原 7 张 qz-act 卡）→ GOLD 七件套环阵（board_html kind="ji"），保留 qz-actions 与七条原文；
  - 9.2 避凶（qz-avoid，原 5 条 qz-avoid-item）→ GOLD 双翼盘（board_html kind="bi"），保留 qz-avoid 与五条原文；
  - 9.3 白话总结（section.bh-summary）→ summary_html 重建，保留全文与 <b>；
  - 风险边界旧 div.qz-bound → verdict-card.art-vc-plain.qz-bound + blockquote.art-note-line（risk_html）；
  - 空白格清零：删 qz-planets 白色补丁 ::after、七政 7 卡末卡跨列补满、大限 9 步改 3 列、
    宫制分歧 4 项口径改 2×2、盘脚注单条占满整行、卷目奇数末项跨列补满、窄屏评级条末格补满。
"""
from ._common import (txt, inner, esc, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 08 七政四余：第二轮整改（金标行动盘 / 白话总结 / 风险边界由 GOLD_UI_CSS 提供；此处补外观还原与空白格修复） ===== */

/* —— 风险边界：verdict-card 附加 qz-bound 时还原金标 verdict-card 外观 —— */
body .verdict-card.qz-bound{display:block!important;margin:3.6mm 0 5.4mm!important;padding:0!important;
 background:#fff!important;border:0!important;border-top:1pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;overflow:visible!important}

/* —— 趋吉 / 避凶行动盘：保留 qz-actions / qz-avoid 根类，撤销旧盒的 overflow 裁剪 —— */
body .art-board.qz-actions,body .art-board.qz-avoid{overflow:visible!important}
body .art-board .artb-note i{font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.8pt!important;font-weight:700!important;letter-spacing:.12em!important;
 color:var(--faint)!important;margin-right:1.4mm!important}

/* —— 空白格清零 —— */
/* 1.2 七政落宫：删掉白色补丁 ::after；7 张卡在 4 列下由末卡跨两列补满 */
body .qz-planets::after{display:none!important;content:none!important;background:none!important}
@media screen and (min-width:761px){
 body .qz-planets .qz-planet:last-child{grid-column:span 2!important}
}
/* 1.7 大限起行：9 步改 3 列 × 3 行铺满（原 5 列 9 项留 1 空格） */
body .qz-daxian{grid-template-columns:repeat(3,minmax(0,1fr))!important}
/* 5.5 宫制分歧：4 项口径在 3 列下留 2 空格 → 2 × 2 铺满（polish 给该组加 cols-4） */
body .qz-diverge .dv-sides.cols-4{grid-template-columns:repeat(2,minmax(0,1fr))!important}
/* 1.1 星盘盘图：单条盘脚注占满整行，不留半格空槽 */
body figure.pan-card .pan-foot.pan-foot--solo{grid-template-columns:1fr!important}
/* 卷目：13 节奇数时末项跨两列补满，不留半格空白 */
body .art-toc-list > .art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}


/* 2026-12-17 空白区收口：盘面影响总表（zwi-grid）奇数卡末张拉满整行，不留空格 */
body .zwi-grid > .zwi-card:last-child:nth-child(odd){grid-column:1/-1!important}

@media screen and (max-width:760px){
 body .qz-daxian{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qz-daxian .zd-step:last-child{grid-column:1/-1!important}
 body .qz-diverge .dv-sides.cols-4{grid-template-columns:1fr!important}
 body .qz-grade-bar span:last-child{grid-column:span 2!important}
}
"""

_CN_NUM = {1: "一", 2: "两", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八", 9: "九"}


def _is_board(el):
    return "art-board" in (el.get("class") or [])


def _h3_sub(h3, fallback=""):
    if h3 is None:
        return fallback
    el = h3.select_one(".h3-s")
    t = txt(el) if el is not None else ""
    return t or fallback


def _board_good(soup):
    """9.1 趋吉：.qz-actions（7 张 qz-act 卡）→ 金标七件套环阵（保留 qz-actions 与七条原文）。"""
    for box in list(soup.select("div.qz-actions")):
        if _is_board(box):
            continue
        items = []
        for a in box.select(".qz-act"):
            k = a.select_one(".qz-act-k")
            title = inner(k) if k is not None else ""
            main = a.select_one(".qz-act-main")
            body = inner(main) if main is not None else ""
            why = a.select_one(".qz-act-why")
            note = inner(why) if why is not None else ""
            if not (title or body):
                continue
            items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        sub = _h3_sub(box.find_previous("h3"), "顺盘面之势 · 落到可执行动作")
        html = board_html("qz-actions", "ji", "趋吉", sub, items)
        if html:
            box.replace_with(soup_of(html))


def _board_avoid(soup):
    """9.2 避凶：.qz-avoid（5 条 qz-avoid-item）→ 金标双翼盘（保留 qz-avoid 与五条原文）。"""
    for box in list(soup.select("div.qz-avoid")):
        if _is_board(box):
            continue
        items = []
        for av in box.select(".qz-avoid-item"):
            bh = av.select_one(".qz-avoid-b") or av
            b = bh.find("b")
            title = inner(b) if b is not None else ""
            p = bh.find("p")
            body = inner(p) if p is not None else ""
            if not (title or body):
                continue
            items.append({"title": title, "body": body, "note": ""})
        if not items:
            continue
        cnt = len(items)
        sub = "%s条，都对应具体结构" % _CN_NUM.get(cnt, str(cnt))
        html = board_html("qz-avoid", "bi", "避凶", sub, items)
        if html:
            box.replace_with(soup_of(html))


def _summary(soup):
    """9.3 白话总结：趋吉避凶章内的 section.bh-summary → summary_html 规范化重建（全文与 <b> 保留）。"""
    for sec in list(soup.select("section.bh-summary")):
        h2 = sec.find_previous("h2")
        if h2 is not None and "趋吉避凶" not in txt(h2):
            continue
        lead_el = sec.select_one("p.bh-lead")
        if lead_el is None:
            continue
        lead = inner(lead_el)
        if not lead:
            continue
        items = []
        for it in sec.select(".bh-list .bh-item"):
            v = it.select_one(".bh-v")
            if v is not None and inner(v):
                items.append(inner(v))
        head = sec.select_one(".bh-head")
        num = txt(head.select_one(".bh-num")) if head is not None and head.select_one(".bh-num") is not None else ""
        title = txt(head.select_one(".bh-title")) if head is not None and head.select_one(".bh-title") is not None else "白话总结"
        sub = txt(head.select_one(".bh-sub")) if head is not None and head.select_one(".bh-sub") is not None else "给你自己看的一段"
        kicker = txt(head.select_one(".bh-kicker")) if head is not None and head.select_one(".bh-kicker") is not None else "白话 · 说人话"
        new = soup_of(summary_html(num or "9.3", lead, items, title=title or "白话总结",
                                   sub=sub or "给你自己看的一段", kicker=kicker or "白话 · 说人话"))
        if new is not None:
            sec.replace_with(new)


def _risk_key(label):
    if "边界" in label:
        return "landing"
    if "风险" in label:
        return "counter"
    return "default"


def _risk(soup):
    """风险边界：旧 div.qz-bound → verdict-card.art-vc-plain.qz-bound + blockquote.art-note-line。"""
    for box in list(soup.select("div.qz-bound")):
        entries = []
        for sec in box.select("section.qz-bd"):
            head = sec.find("header")
            label = txt(head.find("b")) if head is not None and head.find("b") is not None else ""
            body_el = sec.select_one(".qz-bd-body") or sec
            ps = body_el.find_all("p", recursive=False)
            if len(ps) == 1:
                text = inner(ps[0])
                if label:
                    entries.append({"label": label, "text": text, "key": _risk_key(label)})
                elif text:
                    entries.append({"text": text})
            elif len(ps) > 1:
                if label:
                    entries.append({"label": label, "text": "", "key": _risk_key(label)})
                for p in ps:
                    t = inner(p)
                    if t:
                        entries.append({"text": t})
            elif label:
                entries.append({"label": label, "text": "", "key": _risk_key(label)})
        if not entries:
            continue
        bq = None
        sib = box.find_next_sibling()
        while sib is not None and sib.name != "h2":
            cls = sib.get("class") or []
            if sib.name == "blockquote" and "art-note-line" in cls:
                bq = sib
                break
            sib = sib.find_next_sibling()
        disc = inner(bq) if bq is not None else ""
        nodes = frag(risk_html(entries, root_cls="qz-bound", disclaimer=disc, head="逐句落到本盘"))
        for node in nodes:
            if getattr(node, "name", None):
                box.insert_before(node)
        box.decompose()
        if bq is not None:
            bq.decompose()


def _blank_fixes(soup):
    """空白格清零：单条盘脚注 / 4 项口径分歧组加标记类（CSS_V2 生效）。"""
    for foot in soup.select("figure.pan-card .pan-foot"):
        spans = foot.find_all("span", recursive=False)
        if len(spans) == 1:
            cls = list(foot.get("class") or [])
            if "pan-foot--solo" not in cls:
                foot["class"] = cls + ["pan-foot--solo"]
    for sides in soup.select(".qz-diverge .dv-sides"):
        kids = [c for c in sides.find_all(recursive=False) if getattr(c, "name", None)]
        if len(kids) == 4:
            cls = list(sides.get("class") or [])
            if "cols-4" not in cls:
                sides["class"] = cls + ["cols-4"]


def polish(soup):
    _board_good(soup)
    _board_avoid(soup)
    _summary(soup)
    _risk(soup)
    _blank_fixes(soup)
