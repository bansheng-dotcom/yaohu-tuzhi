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
    _qz_dongwei(soup)


# ==== 七政四余专属：限运谱（qz-daxian）与洞微百六限谱（qz-dongwei）—— 纸本谱牒版式 =====
import re

from ._common import cards_of, esc, inner, insert_after_impact, pick_card, soup_of, txt

CSS_QZ_DONGWEI = r"""
/* ===== 七政四余：限运谱（qz-daxian）+ 洞微百六限谱（qz-dongwei）—— 纸本谱牒：左题签 + 右谱条，去卡片墙 ===== */
body .qz-daxian,body .qz-dongwei{display:flex!important;margin:3mm 0 5.6mm!important;padding:0!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .qz-daxian .qz-dx-rail,body .qz-dongwei .qz-dw-rail{flex:0 0 30mm!important;display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:1.6mm!important;padding:3.4mm 3.2mm!important;background:#FCFBF8!important;border-right:.5pt solid var(--line)!important}
body .qz-daxian .qz-dx-seal,body .qz-dongwei .qz-dw-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:8mm!important;height:8mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important}
body .qz-dongwei .qz-dw-seal{background:var(--fox-deep)!important}
body .qz-daxian .qz-dx-rail b,body .qz-dongwei .qz-dw-rail b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.45!important}
body .qz-daxian .qz-dx-rail i,body .qz-dongwei .qz-dw-rail i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.65!important}
body .qz-daxian .qz-dx-list{flex:1 1 auto!important;display:flex!important;flex-direction:column!important;min-width:0!important}
body .qz-daxian .qz-dx-row{display:grid!important;grid-template-columns:9mm 32mm 32mm minmax(0,1fr)!important;gap:0 4mm!important;align-items:baseline!important;padding:2.8mm 4mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .qz-daxian .qz-dx-row:last-child{border-bottom:0!important}
body .qz-daxian .qz-dx-row.current{background:#FDF8F3!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .qz-daxian .qz-dx-no{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .qz-daxian .qz-dx-age{display:inline-flex!important;align-items:baseline!important;gap:1mm!important;white-space:nowrap!important}
body .qz-daxian .qz-dx-age b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .qz-daxian .qz-dx-age span{font-family:var(--sans)!important;font-size:6.2pt!important;color:var(--muted)!important}
body .qz-daxian .qz-dx-palace{display:flex!important;align-items:baseline!important;gap:1.8mm!important;min-width:0!important}
body .qz-daxian .qz-dx-palace b{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important;white-space:nowrap!important}
body .qz-daxian .qz-dx-star{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;white-space:nowrap!important}
body .qz-daxian .qz-dx-star i{font-style:normal!important;color:var(--faint)!important;margin-right:.8mm!important}
body .qz-daxian .qz-dx-now{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;color:#fff!important;background:var(--fox-deep)!important;padding:.1mm 1.2mm!important;margin-left:1.2mm!important;letter-spacing:.06em!important}
body .qz-daxian .qz-dx-note{margin:0!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;line-height:1.75!important;color:var(--ink2)!important;min-width:0!important}
body .qz-daxian .qz-dx-note i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-right:1mm!important}
body .qz-dongwei .qz-dw-body{flex:1 1 auto!important;display:flex!important;flex-direction:column!important;min-width:0!important}
body .qz-dongwei .qz-dw-list{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0!important;background:#fff!important}
body .qz-dongwei .qz-dw-row{display:flex!important;flex-direction:column!important;gap:1.7mm!important;min-width:0!important;padding:2.8mm 4mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-row:nth-child(odd){border-right:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-row:nth-last-child(-n+2){border-bottom:0!important}
body .qz-dongwei .qz-dw-top{display:flex!important;align-items:baseline!important;gap:1.8mm!important;min-width:0!important}
body .qz-dongwei .qz-dw-no{flex:0 0 auto!important;font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-gong{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-gong em{font-style:normal!important;margin-left:1.4mm!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;color:var(--muted)!important;border:.5pt solid var(--line2)!important;padding:0 1.1mm!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-age{margin-left:auto!important;display:inline-flex!important;align-items:baseline!important;gap:.8mm!important;white-space:nowrap!important}
body .qz-dongwei .qz-dw-age b{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;color:var(--ink2)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-age span{font-family:var(--sans)!important;font-size:6pt!important;color:var(--muted)!important}
body .qz-dongwei .qz-dw-bar{height:1mm!important;background:var(--paper-deep)!important;border:0!important}
body .qz-dongwei .qz-dw-bar i{display:block!important;height:100%!important;background:var(--fox)!important}
body .qz-dongwei .qz-dw-stars{display:flex!important;flex-wrap:wrap!important;gap:.8mm 1.6mm!important;min-height:4.4mm!important;align-items:center!important}
body .qz-dongwei .qz-dw-stars span{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;line-height:1.5!important;color:var(--ink2)!important;border:.5pt solid var(--line2)!important;padding:.1mm 1.3mm!important;white-space:nowrap!important}
body .qz-dongwei .qz-dw-stars em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;color:var(--faint)!important;line-height:1.6!important}
body .qz-dongwei .qz-dw-maqian{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:3mm!important;align-items:start!important;padding:3mm 4mm!important;background:#FCFBF8!important;border-top:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-mq-k{display:inline-flex!important;align-items:center!important;gap:1.5mm!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--fox-deep)!important;line-height:1.8!important}
body .qz-dongwei .qz-dw-mq-k::before{content:""!important;width:1.4mm!important;height:1.4mm!important;background:var(--fox)!important}
body .qz-dongwei .qz-dw-mq-list{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important;border:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-mq{display:flex!important;align-items:baseline!important;gap:1mm!important;padding:1.8mm 2mm!important;background:#fff!important;font-family:var(--serif)!important;font-size:7.8pt!important;line-height:1.4!important;color:var(--ink2)!important;white-space:nowrap!important}
body .qz-dongwei .qz-dw-mq b{font-weight:700!important;color:var(--ink)!important}
body .qz-dongwei .qz-dw-mq em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;color:var(--faint)!important;margin-left:auto!important}
@media (max-width:760px){
 body .qz-daxian,body .qz-dongwei{flex-direction:column!important}
 body .qz-daxian .qz-dx-rail,body .qz-dongwei .qz-dw-rail{flex:0 0 auto!important;flex-direction:row!important;align-items:center!important;width:auto!important;border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .qz-daxian .qz-dx-row{grid-template-columns:8mm minmax(0,1fr) 30mm!important;row-gap:1mm!important}
 body .qz-daxian .qz-dx-note{grid-column:2/-1!important}
 body .qz-dongwei .qz-dw-list{grid-template-columns:1fr!important}
 body .qz-dongwei .qz-dw-row:nth-child(odd){border-right:0!important}
 body .qz-dongwei .qz-dw-row:nth-last-child(-n+2){border-bottom:.5pt solid var(--line)!important}
 body .qz-dongwei .qz-dw-row:last-child{border-bottom:0!important}
 body .qz-dongwei .qz-dw-maqian{grid-template-columns:1fr!important;gap:1.6mm!important}
 body .qz-dongwei .qz-dw-mq-list{grid-template-columns:repeat(3,minmax(0,1fr))!important}
}
"""

_QZ_DW_RE = re.compile(r"^(.+?)\((.+?)\)([\d.]+)\s*[–\-—~]\s*([\d.]+)岁\[(.*)\]$")
_QZ_MQ_RE = re.compile(r"^(.+?)→(.+?)\((.+?)\)$")
_CN_DIG = "零一二三四五六七八九"


def _cn_int(n):
    n = int(round(float(n)))
    if n < 10:
        return _CN_DIG[n]
    if n < 20:
        return "十" + (_CN_DIG[n % 10] if n % 10 else "")
    if n < 100:
        tens, ones = divmod(n, 10)
        return _CN_DIG[tens] + "十" + (_CN_DIG[ones] if ones else "")
    hundreds, rem = divmod(n, 100)
    out = _CN_DIG[hundreds] + "百"
    if rem == 0:
        return out
    if rem < 10:
        return out + "零" + _CN_DIG[rem]
    tens, ones = divmod(rem, 10)
    return out + _CN_DIG[tens] + "十" + (_CN_DIG[ones] if ones else "")


def _cn_num(s):
    s = str(s).strip()
    if "." in s:
        a, b = s.split(".", 1)
        return _cn_int(int(float(a))) + "点" + "".join(_CN_DIG[int(x)] for x in b if x.isdigit())
    return _cn_int(int(float(s)))


def _qz_numify(soup):
    for el in soup.select(".qz-daxian .zd-no"):
        tx = el.get_text(strip=True)
        if re.fullmatch(r"\d+", tx):
            el.string = _cn_int(int(tx))
    for el in soup.select(".qz-daxian .zd-age"):
        tx = el.get_text(strip=True)
        m = re.match(r"^(\d+)\s*[–\-—]\s*(\d+)$", tx)
        if m:
            el.string = _cn_num(m.group(1)) + "至" + _cn_num(m.group(2))
    for el in soup.select(".qz-daxian .zd-star"):
        for node in list(el.find_all(string=True)):
            tx = node.strip()
            if re.fullmatch(r"\d+", tx):
                node.replace_with(_cn_int(int(tx)))


def _qz_daxian_redesign(soup):
    """把既有 1.7 大限起行表重排为「限运谱」（左题签 + 右九条谱行），汉字数字、无阿拉伯数字。"""
    root = soup.select_one(".qz-daxian")
    if root is None or root.select_one(".qz-dx-rail") is not None:
        return
    steps = root.select(".zd-step")
    if not steps:
        return
    rows = []
    for st in steps:
        cur = "current" in (st.get("class") or [])
        no = txt(st.select_one(".zd-no"))
        age = txt(st.select_one(".zd-age"))
        pal = txt(st.select_one(".zd-palace"))
        star_el = st.select_one(".zd-star")
        star_html = inner(star_el)
        note_el = st.select_one(".zd-note")
        note_html = inner(note_el)
        now_html = '<em class="qz-dx-now">当前</em>' if cur else ""
        rows.append(
            f'<article class="qz-dx-row{" current" if cur else ""}">'
            f'<span class="qz-dx-no">{esc(no)}</span>'
            f'<span class="qz-dx-age"><b>{esc(age)}</b><span>岁</span></span>'
            f'<div class="qz-dx-palace"><b>{esc(pal)}</b>'
            f'<span class="qz-dx-star">{star_html}</span>{now_html}</div>'
            f'<p class="qz-dx-note">{note_html}</p></article>')
    n = len(rows)
    new_html = (
        '<div class="qz-daxian"><aside class="qz-dx-rail"><span class="qz-dx-seal">限</span>'
        '<b>限运</b><i>大限起行 · %s 步<br>起命宫顺行十二宫<br>取地支为准</i></aside>'
        '<div class="qz-dx-list">%s</div></div>'
        % (_cn_int(n), "".join(rows)))
    node = soup_of(new_html)
    if node is not None:
        root.replace_with(node)


def _qz_dongwei(soup):
    """解析 F 表「洞微大限」「马前神煞」卡 → 纸本「洞微百六限谱」（左题签 + 右两列谱条）。"""
    _qz_numify(soup)
    _qz_daxian_redesign(soup)
    if soup.select_one(".qz-dongwei"):
        return
    cards = cards_of(soup)
    if not cards:
        return
    dw = pick_card(cards, "洞微大限")
    mq = pick_card(cards, "马前神煞")
    if dw is None and mq is None:
        return
    steps = []
    if dw is not None:
        for raw in re.split(r"[；;]", dw["val"] or ""):
            raw = raw.strip()
            if not raw:
                continue
            m = _QZ_DW_RE.match(raw)
            if not m:
                continue
            steps.append({"gong": m.group(1).strip(), "zhi": m.group(2).strip(),
                          "start": m.group(3).strip(), "end": m.group(4).strip(),
                          "stars": [x.strip() for x in re.split(r"[、,，]", m.group(5)) if x.strip()]})
    rows = []
    if steps:
        max_span = max(float(s["end"]) - float(s["start"]) for s in steps) or 1.0
        for i, s in enumerate(steps, 1):
            span = float(s["end"]) - float(s["start"])
            pct = max(8, int(round(span / max_span * 100)))
            stars = s["stars"] if s["stars"] and s["stars"] != ["无星"] else []
            star_html = ("".join(f'<span>{esc(x)}</span>' for x in stars)
                         if stars else '<em>无星</em>')
            rows.append(
                f'<article class="qz-dw-row"><div class="qz-dw-top">'
                f'<span class="qz-dw-no">{_cn_int(i)}</span>'
                f'<b class="qz-dw-gong">{esc(s["gong"])}<em>{esc(s["zhi"])}</em></b>'
                f'<span class="qz-dw-age"><b>{_cn_num(s["start"])}至{_cn_num(s["end"])}</b>'
                f'<span>岁</span></span></div>'
                f'<div class="qz-dw-bar"><i style="width:{pct}%"></i></div>'
                f'<div class="qz-dw-stars">{star_html}</div></article>')
    mq_html = ""
    if mq is not None:
        chips = []
        for raw in re.split(r"[、,，]", mq["val"] or ""):
            raw = raw.strip()
            if not raw:
                continue
            m = _QZ_MQ_RE.match(raw)
            if m:
                chips.append(f'<span class="qz-dw-mq"><b>{esc(m.group(1))}</b>'
                             f'{esc(m.group(2))}<em>{esc(m.group(3))}</em></span>')
            else:
                chips.append(f'<span class="qz-dw-mq"><b>{esc(raw)}</b></span>')
        if chips:
            mq_html = ('<div class="qz-dw-maqian"><span class="qz-dw-mq-k">马前神煞</span>'
                       f'<div class="qz-dw-mq-list">{"".join(chips)}</div></div>')
    if not rows and not mq_html:
        return
    total_txt = "一百点五"
    if steps:
        total_txt = _cn_num(max(float(s["end"]) for s in steps))
    body = f'<div class="qz-dw-list">{"".join(rows)}</div>' if rows else ""
    node = soup_of(
        '<div class="qz-dongwei"><aside class="qz-dw-rail"><span class="qz-dw-seal">洞</span>'
        '<b>洞微百六限</b><i>十二限<br>共' + esc(total_txt) + '年<br>《星学大成》起例<br>条宽按年数比例</i></aside>'
        f'<div class="qz-dw-body">{body}{mq_html}</div></div>')
    if node is None:
        return
    anchor = soup.select_one(".qz-daxian")
    if anchor is not None:
        anchor.insert_after(node)
    else:
        insert_after_impact(soup, node)


CSS_V2 = CSS_V2 + "\n" + CSS_QZ_DONGWEI
