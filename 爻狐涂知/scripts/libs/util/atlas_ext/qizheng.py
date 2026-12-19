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
from bs4 import BeautifulSoup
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
    _qz_v3_enhance(soup)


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


CSS_V3 = r"""
/* ==========================================================================
   七政四余 v3 典藏重设计（2026-12-19）：纸本编辑 × 独立艺术书
   对齐 06_八字 / 07_紫微 金标：衬线大字、方章、发丝线、暖纸、五行语义色
   ========================================================================== */
/* —— 五行语义色（金标同源，仅作用于本术组件） —— */
body .qz-wx-mu{--qc:var(--wx-mu-c,#2F7A45)!important;--qs:var(--wx-mu-s,#EAF4EC)!important;--qb:var(--wx-mu-b,#B7DAC2)!important}
body .qz-wx-huo{--qc:var(--wx-huo-c,#C0392B)!important;--qs:var(--wx-huo-s,#FBEAE7)!important;--qb:var(--wx-huo-b,#EBC0B8)!important}
body .qz-wx-tu{--qc:var(--wx-tu-c,#A66428)!important;--qs:var(--wx-tu-s,#F9EFE2)!important;--qb:var(--wx-tu-b,#E3CBAE)!important}
body .qz-wx-jin{--qc:var(--wx-jin-c,#9A7416)!important;--qs:var(--wx-jin-s,#FBF3DB)!important;--qb:var(--wx-jin-b,#E4D3A2)!important}
body .qz-wx-shui{--qc:var(--wx-shui-c,#2F5F9E)!important;--qs:var(--wx-shui-s,#EAF1FB)!important;--qb:var(--wx-shui-b,#C2D4EC)!important}

/* —— 统一题头：更克制的字号与更清楚的层级 —— */
body .qz-cap{padding:2.6mm 4mm 1.9mm!important;background:#FCFBF8!important}
body .qz-cap b{font-size:10.2pt!important;letter-spacing:.1em!important;gap:2mm!important}
body .qz-cap b::before{width:1.9mm!important;height:1.9mm!important;background:var(--fox-deep)!important}
body .qz-cap span{font-size:5.9pt!important;color:var(--faint)!important}

/* ============================== 1.1 星盘盘图 ============================== */
body .qz-pan{padding:0!important;background:#fff!important}
body .qz-pan .qz-pc-grid{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 grid-template-rows:auto auto auto auto!important;gap:1px!important;margin:0!important;padding:1px!important;
 background:var(--line)!important;border:0!important}
body .qz-pan .qz-pc-cell{position:relative!important;display:flex!important;flex-direction:column!important;
 gap:1.1mm!important;min-width:0!important;min-height:29mm!important;padding:2.6mm 2.8mm 2.4mm!important;
 border:0!important;background:#fff!important;overflow:hidden!important}
body .qz-pan .qz-pc-cell.is-ming{background:#FDF8F4!important;box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .qz-pan .qz-pc-cell.is-body{background:#FCFAF6!important;box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .qz-pan .qz-pc-cell.is-ming.is-body{background:#FDF8F4!important;
 box-shadow:inset 0 2.2pt 0 var(--fox-deep),inset 2.2pt 0 0 var(--jade-deep)!important}
body .qz-pan .qz-pc-br{position:absolute!important;right:1.4mm!important;top:1mm!important;
 font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;line-height:1!important;
 color:rgba(31,42,55,.07)!important;pointer-events:none!important}
body .qz-pan .qz-pc-head{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;
 gap:1.4mm!important;padding:0 8mm 1.2mm 0!important;border-bottom:.5pt solid var(--line)!important}
body .qz-pan .qz-pc-idx{font-family:var(--num)!important;font-size:5.8pt!important;font-weight:600!important;
 color:var(--faint)!important;letter-spacing:.02em!important;flex:0 0 auto!important}
body .qz-pan .qz-pc-name{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.3!important;letter-spacing:.03em!important}
body .qz-pan .qz-pc-tag{font-style:normal!important;display:inline-flex!important;align-items:center!important;
 justify-content:center!important;width:4.4mm!important;height:4.4mm!important;flex:0 0 auto!important;
 font-family:var(--serif)!important;font-size:6.4pt!important;font-weight:700!important;line-height:1!important;
 color:#fff!important;background:var(--fox-deep)!important;transform:rotate(-2deg)!important}
body .qz-pan .qz-pc-tag--body{background:var(--jade-deep)!important}
body .qz-pan .qz-pc-zone{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.4pt!important;font-weight:700!important;letter-spacing:.04em!important;padding:.1mm 1mm!important;
 border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important;line-height:1.45!important}
body .qz-pan .qz-pc-cell[data-zone="强宫"] .qz-pc-zone{border-color:rgba(47,127,107,.55)!important;color:var(--jade-deep)!important}
body .qz-pan .qz-pc-cell[data-zone="弱宫"] .qz-pc-zone{border-color:rgba(192,57,43,.5)!important;color:var(--cinnabar)!important}
body .qz-pan .qz-pc-stars{position:relative!important;z-index:1!important;display:flex!important;flex-wrap:wrap!important;
 gap:1mm 1.1mm!important;min-height:5mm!important;align-content:flex-start!important}
body .qz-pan .qz-pc-star{display:inline-flex!important;align-items:baseline!important;gap:.7mm!important;
 padding:.25mm 1.2mm!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 line-height:1.45!important;color:var(--qc,var(--ink))!important;background:var(--qs,#F7F4EC)!important;
 border:.5pt solid var(--qb,var(--line2))!important;white-space:nowrap!important}
body .qz-pan .qz-pc-star em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;
 font-weight:700!important;color:var(--muted)!important}
body .qz-pan .qz-pc-star.is-good em{color:var(--jade-deep)!important}
body .qz-pan .qz-pc-star.is-bad em{color:var(--cinnabar)!important}
body .qz-pan .qz-pc-empty{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 color:var(--faint)!important;letter-spacing:.12em!important;line-height:1.6!important}
body .qz-pan .qz-pc-note{position:relative!important;z-index:1!important;margin:auto 0 0!important;
 font-family:var(--serif)!important;font-size:6.9pt!important;font-weight:600!important;line-height:1.55!important;
 color:var(--muted)!important}
body .qz-pan .qz-pc-center{grid-area:2/2/4/4!important;position:relative!important;display:flex!important;
 flex-direction:column!important;justify-content:center!important;gap:2.4mm!important;
 min-width:0!important;padding:4mm 4.6mm!important;background:#FCFBF8!important;border:0!important;overflow:hidden!important}
body .qz-pan .qz-pc-center::before{content:""!important;position:absolute!important;inset:1.6mm!important;
 border:.5pt solid var(--line2)!important;pointer-events:none!important}
body .qz-pan .qz-pc-center::after{content:"星盘"!important;position:absolute!important;right:3.4mm!important;bottom:1.4mm!important;
 font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;letter-spacing:.1em!important;
 color:rgba(31,42,55,.055)!important;line-height:1!important;pointer-events:none!important}
body .qz-pan .qz-pc-ct{position:relative!important;z-index:1!important;display:flex!important;align-items:center!important;gap:3mm!important}
body .qz-pan .qz-pc-cseal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:9.4mm!important;height:9.4mm!important;flex:0 0 auto!important;background:var(--ink)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:13.5pt!important;font-weight:700!important;line-height:1!important;
 transform:rotate(-2deg)!important}
body .qz-pan .qz-pc-ctt{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:.4mm 2mm!important;min-width:0!important}
body .qz-pan .qz-pc-ctt em{flex:1 0 100%!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6.2pt!important;font-weight:700!important;letter-spacing:.22em!important;color:var(--faint)!important;line-height:1.2!important}
body .qz-pan .qz-pc-ctt b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important;letter-spacing:.08em!important}
body .qz-pan .qz-pc-sign{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:var(--fox-deep)!important;letter-spacing:.04em!important}
body .qz-pan .qz-pc-chips{position:relative!important;z-index:1!important;display:flex!important;flex-wrap:wrap!important;gap:1.1mm 1.4mm!important}
body .qz-pan .qz-pc-chip{font-family:var(--serif)!important;font-size:7.1pt!important;font-weight:600!important;
 line-height:1.5!important;color:var(--ink2)!important;padding:.3mm 1.5mm!important;
 border:.5pt solid var(--line2)!important;background:#fff!important}
body .qz-pan .qz-pc-chip.is-key{border-color:var(--fox)!important;color:var(--fox-deep)!important;background:#FDF8F4!important;font-weight:700!important}
body .qz-pan .pan-foot{padding:2.2mm 4mm!important;font-size:7.4pt!important;background:#FCFBF8!important}

/* ============================== 1.2 七政逐星档案 ============================== */
body .qz-planets{gap:1px!important;background:var(--line)!important;grid-template-columns:repeat(4,minmax(0,1fr))!important}
body .qz-planets .qz-planet{position:relative!important;display:flex!important;flex-direction:column!important;gap:0!important;
 padding:0!important;border:0!important;background:#fff!important;overflow:hidden!important}
body .qz-planets .qz-planet.is-lord{background:#FEFBF8!important;box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .qz-planets .qz-planet.is-body{box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .qz-planets .qz-planet header{display:flex!important;align-items:center!important;gap:2mm!important;
 padding:3mm 3.2mm 2.2mm!important;border-bottom:0!important}
body .qz-planets .qz-planet header::before{content:attr(data-elem)!important;display:inline-flex!important;align-items:center!important;
 justify-content:center!important;width:6.8mm!important;height:6.8mm!important;flex:0 0 auto!important;
 background:var(--qc,var(--ink2))!important;color:#fff!important;font-family:var(--serif)!important;
 font-size:9.4pt!important;font-weight:700!important;line-height:1!important}
body .qz-planets .qz-planet header b{font-family:var(--serif)!important;font-size:14.4pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.25!important;letter-spacing:.05em!important}
body .qz-planets .qz-planet .qz-lv{margin-left:auto!important;display:inline-flex!important;align-items:center!important;
 justify-content:center!important;min-width:6.6mm!important;height:6.6mm!important;padding:0 1.2mm!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;
 line-height:1!important;color:var(--muted)!important;border:.6pt solid var(--line2)!important;background:#FCFBF8!important}
body .qz-planets .qz-planet .qz-lv.miao,body .qz-planets .qz-planet .qz-lv.wang{color:var(--jade-deep)!important;
 border-color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .qz-planets .qz-planet .qz-lv.xian{color:var(--cinnabar)!important;border-color:var(--cinnabar)!important;background:#FDF2EF!important}
body .qz-planets .qz-planet-tag{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;padding:.1mm 1.2mm!important;line-height:1.5!important;
 color:#fff!important;background:var(--fox-deep)!important}
body .qz-planets .qz-planet-tag--body{background:var(--jade-deep)!important}
body .qz-planets .qz-pos{display:flex!important;align-items:baseline!important;gap:2mm!important;padding:0 3.2mm 2mm!important}
body .qz-planets .qz-pos b{font-family:var(--serif)!important;font-size:17pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.15!important;letter-spacing:.05em!important}
body .qz-planets .qz-pos em{font-style:normal!important;font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:700!important;color:var(--qc,var(--muted))!important;background:var(--qs,#F7F4EC)!important;
 border:.5pt solid var(--qb,var(--line2))!important;padding:.1mm 1.5mm!important;line-height:1.4!important}
body .qz-planets .qz-meta{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0 3mm!important;margin:0 3.2mm 2mm!important;padding-top:1.4mm!important;border-top:.5pt solid var(--line)!important}
body .qz-planets .qz-meta span{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:1.2mm!important;padding:.7mm 0!important;border-bottom:.5pt dotted var(--line2)!important}
body .qz-planets .qz-meta i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.7pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body .qz-planets .qz-meta b{font-family:var(--serif)!important;font-size:7.9pt!important;font-weight:700!important;color:var(--ink2)!important}
body .qz-planets .qz-note{margin:auto 0 0!important;padding:2.1mm 3.2mm 2.6mm!important;background:#FCFBF8!important;
 border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.65!important;color:var(--ink2)!important}
body .qz-planets .qz-note i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-right:1.6mm!important}

/* ============================== 1.3 四余落宫 ============================== */
body .qz-remainders{gap:1px!important;background:var(--line)!important;grid-template-columns:repeat(4,minmax(0,1fr))!important}
body .qz-remainders .qz-planet{position:relative!important;display:flex!important;flex-direction:column!important;gap:0!important;
 padding:0!important;border:0!important;background:#fff!important;overflow:hidden!important}
body .qz-remainders .qz-planet.qz-rem-xiong{box-shadow:inset 0 2.2pt 0 rgba(192,57,43,.65)!important}
body .qz-remainders .qz-planet.qz-rem-ji{box-shadow:inset 0 2.2pt 0 rgba(47,127,107,.65)!important}
body .qz-remainders .qz-planet header{display:flex!important;align-items:center!important;gap:2mm!important;
 padding:3mm 3.4mm 2.2mm!important;border-bottom:0!important}
body .qz-remainders .qz-planet header::before{content:attr(data-elem)!important;display:inline-flex!important;align-items:center!important;
 justify-content:center!important;width:6.6mm!important;height:6.6mm!important;flex:0 0 auto!important;
 background:var(--qc,var(--ink2))!important;color:#fff!important;font-family:var(--serif)!important;
 font-size:9.2pt!important;font-weight:700!important;line-height:1!important}
body .qz-remainders .qz-planet header b{font-family:var(--serif)!important;font-size:13.6pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.06em!important;line-height:1.25!important}
body .qz-remainders .qz-planet .qz-pos{display:flex!important;align-items:baseline!important;gap:2mm!important;padding:0 3.4mm 2mm!important}
body .qz-remainders .qz-planet .qz-pos b{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.15!important;letter-spacing:.05em!important}
body .qz-remainders .qz-planet .qz-pos em{font-style:normal!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:700!important;color:var(--qc,var(--muted))!important;background:var(--qs,#F7F4EC)!important;
 border:.5pt solid var(--qb,var(--line2))!important;padding:.1mm 1.5mm!important;line-height:1.4!important}
body .qz-remainders .qz-planet .qz-meta{display:flex!important;flex-wrap:wrap!important;gap:1mm 2.4mm!important;
 margin:0 3.4mm 2mm!important;padding:1.4mm 0 0!important;border-top:.5pt solid var(--line)!important}
body .qz-remainders .qz-planet .qz-meta span{display:inline-flex!important;align-items:baseline!important;gap:1mm!important}
body .qz-remainders .qz-planet .qz-meta i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.7pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--faint)!important}
body .qz-remainders .qz-planet .qz-meta b{font-family:var(--serif)!important;font-size:7.9pt!important;font-weight:700!important;color:var(--ink2)!important}
body .qz-remainders .qz-planet .qz-note{margin:auto 0 0!important;padding:2.1mm 3.4mm 2.6mm!important;
 background:#FCFBF8!important;border-top:.5pt solid var(--line)!important;font-family:var(--serif)!important;
 font-size:8pt!important;font-weight:600!important;line-height:1.65!important;color:var(--ink2)!important}
body .qz-remainders .qz-planet .qz-note i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-right:1.6mm!important}

/* ============================== 1.4 相位谱 ============================== */
body .qz-aspects .qz-asp{display:grid!important;grid-template-columns:44mm 30mm minmax(0,1fr)!important;
 gap:0 4mm!important;align-items:center!important;padding:2.9mm 4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .qz-aspects .qz-asp:last-child{border-bottom:0!important}
body .qz-aspects .qz-asp:nth-of-type(even){background:#FCFBF8!important}
body .qz-aspects .qz-asp-h{display:flex!important;align-items:baseline!important;gap:1.6mm!important;min-width:0!important}
body .qz-aspects .qz-asp-h b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important;letter-spacing:.02em!important}
body .qz-aspects .qz-asp-h em{font-style:normal!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:700!important;padding:.1mm 1.4mm!important;line-height:1.45!important;white-space:nowrap!important;
 color:var(--fox-deep)!important;border:.5pt solid var(--fox)!important;background:#FDF8F4!important}
body .qz-aspects .qz-asp-x{display:flex!important;flex-direction:column!important;gap:.4mm!important}
body .qz-aspects .qz-asp-x b{font-family:var(--serif)!important;font-size:18pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.05!important;letter-spacing:.01em!important}
body .qz-aspects .qz-asp-x span{font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--faint)!important;line-height:1.5!important}
body .qz-aspects .qz-asp-b{display:flex!important;flex-direction:column!important;gap:.9mm!important;min-width:0!important}
body .qz-aspects .qz-asp-j{display:inline-flex!important;align-self:flex-start!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;line-height:1.4!important;
 padding:.2mm 1.6mm!important;color:#fff!important;background:var(--muted)!important}
body .qz-aspects .qz-asp-j.ji{background:var(--jade-deep)!important}
body .qz-aspects .qz-asp-j.xiong{background:var(--cinnabar)!important}
body .qz-aspects .qz-asp-pal{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;color:var(--muted)!important;line-height:1.5!important}
body .qz-aspects .qz-asp-pal i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.4mm!important}
body .qz-aspects .qz-asp-read{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}

/* ============================== 1.5 十二宫图鉴 ============================== */
body .qz-palaces{gap:1px!important;background:var(--line)!important;grid-template-columns:repeat(4,minmax(0,1fr))!important}
body .qz-palaces .qz-pal{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.2mm!important;
 min-width:0!important;min-height:29mm!important;padding:2.7mm 3.2mm 2.6mm!important;border:0!important;
 background:#fff!important;overflow:hidden!important}
body .qz-palaces .qz-pal.strong{box-shadow:inset 0 2pt 0 var(--jade-deep)!important}
body .qz-palaces .qz-pal.weak{box-shadow:inset 0 2pt 0 rgba(192,57,43,.55)!important}
body .qz-palaces .qz-pal.is-ming{background:#FDF8F4!important}
body .qz-palaces .qz-pal.is-body{background:#FCFAF6!important}
body .qz-palaces .qz-pal.void{background:#FCFBF8!important}
body .qz-palaces .qz-pal-zone{font-style:normal!important;margin-left:auto!important;font-family:var(--sans)!important;
 font-size:5.5pt!important;font-weight:700!important;letter-spacing:.05em!important;padding:.1mm 1.1mm!important;
 line-height:1.45!important;border:.5pt solid var(--line2)!important;color:var(--muted)!important;white-space:nowrap!important}
body .qz-palaces .qz-pal.strong .qz-pal-zone{border-color:rgba(47,127,107,.55)!important;color:var(--jade-deep)!important}
body .qz-palaces .qz-pal.weak .qz-pal-zone{border-color:rgba(192,57,43,.5)!important;color:var(--cinnabar)!important}
body .qz-palaces .qz-pal-mark{font-style:normal!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:4.4mm!important;height:4.4mm!important;flex:0 0 auto!important;font-family:var(--serif)!important;font-size:6.3pt!important;
 font-weight:700!important;line-height:1!important;color:#fff!important;transform:rotate(-2deg)!important}
body .qz-palaces .qz-pal-mark--ming{background:var(--fox-deep)!important}
body .qz-palaces .qz-pal-mark--body{background:var(--jade-deep)!important}
body .qz-palaces .qz-pal-branch{position:absolute!important;right:1.6mm!important;top:1mm!important;
 font-family:var(--serif)!important;font-size:26pt!important;font-weight:700!important;line-height:1!important;
 color:rgba(31,42,55,.07)!important;pointer-events:none!important}
body .qz-palaces .qz-pal-h{display:flex!important;align-items:baseline!important;gap:1.4mm!important;position:relative!important;z-index:1!important;
 padding-bottom:1.2mm!important;border-bottom:.5pt solid var(--line)!important;padding-right:6mm!important}
body .qz-palaces .qz-pal-i{font-family:var(--num)!important;font-size:5.8pt!important;font-weight:600!important;color:var(--faint)!important;letter-spacing:.02em!important}
body .qz-palaces .qz-pal-h b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.3!important;letter-spacing:.03em!important}
body .qz-palaces .qz-pal-stars{position:relative!important;z-index:1!important;display:flex!important;flex-wrap:wrap!important;
 align-items:center!important;gap:1mm 1.1mm!important;min-height:5mm!important}
body .qz-palaces .qz-pal-stars > i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--faint)!important;line-height:1.6!important}
body .qz-palaces .qz-pst-wrap{display:inline-flex!important;flex-wrap:wrap!important;gap:1mm 1.1mm!important}
body .qz-palaces .qz-pst{display:inline-flex!important;align-items:baseline!important;gap:.7mm!important;
 padding:.2mm 1.3mm!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 line-height:1.5!important;color:var(--qc,var(--ink))!important;background:var(--qs,#F7F4EC)!important;
 border:.5pt solid var(--qb,var(--line2))!important;white-space:nowrap!important}
body .qz-palaces .qz-pst b{font:inherit!important;color:inherit!important}
body .qz-palaces .qz-pst i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;color:var(--muted)!important}
body .qz-palaces .qz-pst i[data-lvl="庙"],body .qz-palaces .qz-pst i[data-lvl="旺"]{color:var(--jade-deep)!important}
body .qz-palaces .qz-pst i[data-lvl="陷"]{color:var(--cinnabar)!important}
body .qz-palaces .qz-pst--void{color:var(--faint)!important;background:transparent!important;border:.5pt dashed var(--line2)!important;font-weight:600!important;letter-spacing:.1em!important}
body .qz-palaces .qz-pal-note{position:relative!important;z-index:1!important;margin:auto 0 0!important;padding-left:2.6mm!important;
 font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:600!important;line-height:1.6!important;color:var(--muted)!important}
body .qz-palaces .qz-pal-note i{position:absolute!important;left:0!important;top:1.5mm!important;width:1.3mm!important;height:1.3mm!important;background:var(--fox)!important;border:0!important}
body .qz-palaces .qz-pal.void .qz-pal-note{color:var(--faint)!important}
body .qz-palaces .qz-pal.void .qz-pal-note i{background:var(--line2)!important}

/* ============================== 1.6 星盘格局 ============================== */
body .qz-geju{gap:1px!important;background:var(--line)!important;grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .qz-geju .qz-gj{display:flex!important;flex-direction:column!important;gap:0!important;padding:0!important;
 border:0!important;background:#fff!important}
body .qz-geju .qz-gj header{display:flex!important;align-items:center!important;gap:2.4mm!important;
 padding:3.2mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .qz-geju .qz-gj.ji header{background:#F6FAF8!important;box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .qz-geju .qz-gj.mid header{background:#FDF9EF!important;box-shadow:inset 0 2.2pt 0 var(--ochre,#8E6220)!important}
body .qz-geju .qz-gj.xiong header{background:#FDF5F3!important;box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}
body .qz-geju .qz-gj header b{font-family:var(--serif)!important;font-size:13.2pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.04em!important;line-height:1.3!important}
body .qz-geju .qz-gj-stamp{margin-left:auto!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
 min-width:11mm!important;padding:.6mm 1.8mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8.2pt!important;font-weight:700!important;line-height:1.4!important;color:#fff!important;
 background:var(--jade-deep)!important;transform:rotate(-1.5deg)!important;white-space:nowrap!important}
body .qz-geju .qz-gj.mid .qz-gj-stamp{background:var(--ochre,#8E6220)!important}
body .qz-geju .qz-gj.xiong .qz-gj-stamp{background:var(--cinnabar)!important}
body .qz-geju .qz-gj-row{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;gap:2.6mm!important;
 align-items:baseline!important;padding:2.1mm 4mm!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.9pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body .qz-geju .qz-gj-row:last-child{border-bottom:0!important;padding-bottom:2.8mm!important}
body .qz-geju .qz-gj-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .qz-geju .qz-gj-row b{color:var(--ink)!important;font-weight:700!important}

/* ============================== 2.5 四余四问 ============================== */
body .qz-fourqa{gap:1px!important;background:var(--line)!important;grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .qz-fourqa .qz-fq{position:relative!important;display:grid!important;grid-template-columns:11mm minmax(0,1fr)!important;
 gap:0 3mm!important;align-items:start!important;padding:3.2mm 4mm 3.4mm!important;background:#fff!important;
 box-shadow:inset 2.2pt 0 0 var(--fox)!important}
body .qz-fourqa .qz-fq.xiong{box-shadow:inset 2.2pt 0 0 var(--cinnabar)!important}
body .qz-fourqa .qz-fq.ji{box-shadow:inset 2.2pt 0 0 var(--jade-deep)!important}
body .qz-fourqa .qz-fq-no{position:relative!important;display:flex!important;align-items:center!important;justify-content:center!important;
 width:8.6mm!important;height:8.6mm!important;font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:700!important;line-height:1!important;color:#fff!important;background:var(--cinnabar)!important;
 padding:0!important;margin-top:.4mm!important}
body .qz-fourqa .qz-fq.ji .qz-fq-no{background:var(--jade-deep)!important}
body .qz-fourqa .qz-fq-b{display:flex!important;flex-direction:column!important;gap:0!important}
body .qz-fourqa .qz-fq-b b{display:block!important;font-family:var(--serif)!important;font-size:11.4pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.45!important;margin-bottom:1.4mm!important;letter-spacing:.02em!important}
body .qz-fourqa .qz-fq.xiong .qz-fq-b b{color:var(--cinnabar)!important}
body .qz-fourqa .qz-fq.ji .qz-fq-b b{color:var(--jade-deep)!important}
body .qz-fourqa .qz-fq-b p{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important;text-align:justify!important}
body .qz-fourqa .qz-fq-b p b{font-weight:700!important;color:var(--ink)!important}

/* ============================== 4.1 评级 / 评分 ============================== */
body .qz-grade{padding:0!important}
body .qz-grade-h{display:flex!important;align-items:center!important;gap:3mm!important;flex-wrap:wrap!important;
 margin:0!important;padding:3.4mm 4mm 2.8mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .qz-grade-h span{font-family:var(--sans)!important;font-size:6.3pt!important;font-weight:700!important;
 letter-spacing:.2em!important;color:var(--faint)!important}
body .qz-grade-h b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important;letter-spacing:.06em!important}
body .qz-grade-h em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:20pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1!important}
body .qz-grade-h em i{font-style:normal!important;font-family:var(--num)!important;font-size:8pt!important;
 font-weight:600!important;color:var(--muted)!important;margin-left:.8mm!important}
body .qz-grade-bar{display:grid!important;grid-template-columns:repeat(7,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;border:0!important}
body .qz-grade-bar span{padding:2.2mm 0 2mm!important;text-align:center!important;font-family:var(--serif)!important;
 font-size:8pt!important;font-weight:600!important;color:var(--muted)!important;background:#fff!important;line-height:1.4!important}
body .qz-grade-bar span.on{background:var(--fox-deep)!important;color:#fff!important;font-weight:700!important}
body .qz-scores .zs-row{padding:3.2mm 4mm 3mm!important;border-bottom:.5pt solid var(--line)!important}
body .qz-scores .zs-row:last-child{border-bottom:0!important}
body .qz-scores .zs-top b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .qz-scores .zs-top b small{font-family:var(--sans)!important;font-size:6pt!important;color:var(--faint)!important;margin-left:1.4mm!important;letter-spacing:.06em!important}
body .qz-scores .zs-num{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;color:var(--ink)!important}
body .qz-scores .zs-num em{font-style:normal!important;font-family:var(--num)!important;font-size:7pt!important;color:var(--muted)!important}
body .qz-scores .zs-track{height:1.2mm!important;background:var(--paper-deep)!important;margin:1.6mm 0 1.8mm!important}
body .qz-scores .zs-track i{display:block!important;height:100%!important;background:var(--fox-deep)!important}
body .qz-scores .zs-row:nth-child(2) .zs-track i{background:var(--fox-deep)!important}
body .qz-scores .zs-row:nth-child(3) .zs-track i{background:var(--jade-deep)!important}
body .qz-scores .zs-row:nth-child(4) .zs-track i{background:#8A7436!important}
body .qz-scores .zs-note{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}

/* 4.2 / 4.3 提降档说明 */
body .qz-why .qz-why-item{display:grid!important;grid-template-columns:12mm minmax(0,1fr)!important;gap:0 3.4mm!important;
 padding:3.2mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .qz-why .qz-why-item:last-child{border-bottom:0!important}
body .qz-why .qz-why-mark{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:9mm!important;height:9mm!important;background:var(--cinnabar)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;line-height:1!important;
 transform:rotate(-2deg)!important;margin-top:.2mm!important}
body .qz-why .qz-why-b b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.45!important;margin-bottom:1mm!important}
body .qz-why .qz-why-b p{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important}

/* 4.4 六维 */
body .qz-six{gap:1px!important;background:var(--line)!important;grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .qz-six .zsx-card{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.3mm!important;
 min-width:0!important;padding:3.4mm 3.8mm 3.4mm!important;border:0!important;background:#fff!important;overflow:hidden!important}
body .qz-six .zsx-card::before{content:""!important;position:absolute!important;left:0!important;right:0!important;top:0!important;height:2pt!important;background:var(--fox)!important}
body .qz-six .zsx-card:nth-child(3n+2)::before{background:var(--jade-deep)!important}
body .qz-six .zsx-card:nth-child(3n)::before{background:#8A7436!important}
body .qz-six .zsx-no{font-family:var(--num)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important}
body .qz-six .zsx-dim{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.06em!important}
body .qz-six .zsx-main{margin:0!important;font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;line-height:1.7!important;color:var(--ink)!important}
body .qz-six .zsx-evi{margin-top:auto!important;padding-top:1.4mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.6!important;color:var(--muted)!important}

/* ============================== 5.1 七政逐个断强弱 ============================== */
body .qz-strength{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .qz-strength .qz-cap{grid-column:1/-1!important}
body .qz-strength .qz-st{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.1mm!important;
 min-width:0!important;padding:3.2mm 4mm 3.4mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 2pt 0 var(--line2)!important}
body .qz-strength .qz-st.strong{box-shadow:inset 0 2.2pt 0 var(--jade-deep)!important}
body .qz-strength .qz-st.weak{box-shadow:inset 0 2.2pt 0 var(--cinnabar)!important}
body .qz-strength .qz-st:nth-last-child(1):nth-child(odd){grid-column:1/-1!important}
body .qz-strength .qz-st header{display:flex!important;align-items:center!important;gap:2.2mm!important;
 padding-bottom:1.6mm!important;margin-bottom:.8mm!important;border-bottom:.5pt solid var(--line)!important}
body .qz-strength .qz-st header::before{content:attr(data-elem)!important;display:inline-flex!important;align-items:center!important;
 justify-content:center!important;width:6.4mm!important;height:6.4mm!important;flex:0 0 auto!important;
 background:var(--qc,var(--ink2))!important;color:#fff!important;font-family:var(--serif)!important;
 font-size:9pt!important;font-weight:700!important;line-height:1!important}
body .qz-strength .qz-st header b{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.25!important;letter-spacing:.04em!important}
body .qz-strength .qz-st-stamp{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:700!important;padding:.3mm 1.8mm!important;line-height:1.4!important;
 color:var(--muted)!important;border:.6pt solid var(--line2)!important;background:#FCFBF8!important}
body .qz-strength .qz-st.strong .qz-st-stamp{border-color:var(--jade-deep)!important;color:#fff!important;background:var(--jade-deep)!important}
body .qz-strength .qz-st.weak .qz-st-stamp{border-color:var(--cinnabar)!important;color:#fff!important;background:var(--cinnabar)!important}
body .qz-strength .qz-st-row{display:grid!important;grid-template-columns:34mm minmax(0,1fr)!important;gap:2.4mm!important;
 align-items:baseline!important;padding:1.2mm 0!important;border-bottom:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;line-height:1.72!important;color:var(--ink2)!important}
body .qz-strength .qz-st-row i{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.05em!important;color:var(--faint)!important}
body .qz-strength .qz-st-row b{color:var(--ink)!important;font-weight:700!important}
body .qz-strength .qz-st-sum{display:grid!important;grid-template-columns:28mm minmax(0,1fr)!important;gap:2.4mm!important;
 align-items:baseline!important;margin-top:1.4mm!important;padding:2mm 2.6mm!important;background:#FCFBF8!important;
 border-left:2.2pt solid var(--fox-deep)!important}
body .qz-strength .qz-st.strong .qz-st-sum{border-left-color:var(--jade-deep)!important;background:#F6FAF8!important}
body .qz-strength .qz-st.weak .qz-st-sum{border-left-color:var(--cinnabar)!important;background:#FDF6F4!important}
body .qz-strength .qz-st-sum i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--fox-deep)!important}
body .qz-strength .qz-st-sum b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.65!important}

/* ============================== 5.2 四余分述 ============================== */
body .qz-four{gap:1px!important;background:var(--line)!important;grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .qz-four .qz-fc{display:flex!important;flex-direction:column!important;gap:0!important;min-width:0!important;
 padding:0!important;border:0!important;background:#fff!important;box-shadow:inset 0 2.2pt 0 var(--qc,var(--fox))!important}
body .qz-four .qz-fc header{display:flex!important;align-items:center!important;gap:2.2mm!important;
 padding:3mm 4mm 2.2mm!important;border-bottom:.5pt solid var(--line)!important}
body .qz-four .qz-fc header::before{content:attr(data-elem)!important;display:inline-flex!important;align-items:center!important;
 justify-content:center!important;width:6.4mm!important;height:6.4mm!important;flex:0 0 auto!important;
 background:var(--qc,var(--ink2))!important;color:#fff!important;font-family:var(--serif)!important;
 font-size:9pt!important;font-weight:700!important;line-height:1!important}
body .qz-four .qz-fc header b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.06em!important;line-height:1.25!important}
body .qz-four .qz-fc header span{margin-left:auto!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:700!important;color:var(--qc,var(--muted))!important;background:var(--qs,#F7F4EC)!important;
 border:.5pt solid var(--qb,var(--line2))!important;padding:.1mm 1.4mm!important;line-height:1.5!important}
body .qz-four .qz-fc p{margin:0!important;padding:2.4mm 4mm!important;font-family:var(--serif)!important;
 font-size:8.7pt!important;font-weight:600!important;line-height:1.8!important;color:var(--ink2)!important}
body .qz-four .qz-fc p.qz-fc-judge{border-bottom:.5pt dotted var(--line2)!important}
body .qz-four .qz-fc p.qz-fc-you{background:#FCFBF8!important;border-left:2.2pt solid var(--fox)!important;flex:1 1 auto!important}
body .qz-four .qz-fc p i{font-style:normal!important;display:inline-block!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;margin-right:1.6mm!important}
body .qz-four .qz-fc p b{color:var(--ink)!important;font-weight:700!important}

/* ============================== 8.1 一生的限段 ============================== */
body .qz-limits{display:flex!important;flex-direction:column!important;gap:0!important;background:#fff!important}
body .qz-limits .qz-cap{margin:0!important}
body .qz-limits .qz-lm{display:grid!important;grid-template-columns:15mm 26mm 36mm 40mm minmax(0,1fr)!important;
 gap:0 4mm!important;align-items:center!important;padding:2.7mm 4mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .qz-limits .qz-lm:last-child{border-bottom:0!important}
body .qz-limits .qz-lm:nth-of-type(even){background:#FCFBF8!important}
body .qz-limits .qz-lm.current{background:#FDF8F4!important;box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}
body .qz-limits .qz-lm-top{display:contents!important}
body .qz-limits .qz-lm-top span{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;letter-spacing:.08em!important;line-height:1.4!important}
body .qz-limits .qz-lm.current .qz-lm-top span::after{content:"当前"!important;margin-left:1.2mm!important;padding:.1mm .9mm!important;
 font-family:var(--sans)!important;font-size:5.2pt!important;font-weight:700!important;letter-spacing:.04em!important;
 color:#fff!important;background:var(--fox-deep)!important;vertical-align:middle!important}
body .qz-limits .qz-lm-top b{font-family:var(--serif)!important;font-size:18pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important;letter-spacing:.02em!important;white-space:nowrap!important}
body .qz-limits .qz-lm-top b::after{content:" 岁"!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;color:var(--muted)!important;letter-spacing:.04em!important}
body .qz-limits .qz-lm-pal{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.03em!important;line-height:1.4!important}
body .qz-limits .qz-lm-stars{display:flex!important;align-items:center!important;gap:1mm!important;flex-wrap:wrap!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.5!important;color:var(--ink2)!important}
body .qz-limits .qz-lm-stars i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:.8mm!important}
body .qz-limits .qz-lm-stars b{color:var(--ink)!important;font-weight:700!important}
body .qz-limits .qz-lm p{margin:0!important;font-family:var(--serif)!important;font-size:8.5pt!important;
 font-weight:600!important;line-height:1.65!important;color:var(--ink2)!important}
body .qz-limits .qz-lm p b{color:var(--ink)!important;font-weight:700!important}

/* ============================== 8.2 / 8.4 流年与观察刻度 ============================== */
body .qz-future .qz-cap{margin:0!important}
body .qz-future--years .zwf-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;padding:0!important;border:0!important}
body .qz-future--years .zwf-col{display:flex!important;flex-direction:column!important;gap:0!important;
 min-width:0!important;padding:0!important;background:#fff!important;border:0!important;overflow:hidden!important}
body .qz-future--years .zwf-year{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:3.2mm 3.6mm 2.4mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .qz-future--years .zwf-year b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important;letter-spacing:.01em!important}
body .qz-future--years .zwf-year span{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 color:var(--ink2)!important;border:.5pt solid var(--line2)!important;padding:.1mm 1.4mm!important;line-height:1.5!important}
body .qz-future--years .zwf-year span:empty{display:none!important}
body .qz-future--years .zwf-palace{display:block!important;margin:0!important;padding:2.2mm 3.6mm!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
 color:var(--ink)!important;border-bottom:.5pt dotted var(--line2)!important;line-height:1.5!important}
body .qz-future--years .zwf-col > p{display:flex!important;flex-direction:column!important;margin:0!important;padding:0!important}
body .qz-future--years .zwf-m{display:grid!important;grid-template-columns:24mm minmax(0,1fr)!important;gap:2mm!important;
 align-items:baseline!important;padding:1.9mm 3.6mm!important;font-family:var(--serif)!important;font-size:8.5pt!important;
 font-weight:600!important;line-height:1.75!important;color:var(--ink2)!important;border-bottom:.5pt dotted var(--line2)!important}
body .qz-future--years .zwf-m:last-child{display:block!important;margin-top:auto!important;background:#FCFBF8!important;
 border-bottom:0!important;border-left:2.4pt solid var(--fox-deep)!important;padding:2.6mm 3.6mm 3.2mm!important;
 font-size:8.7pt!important;color:var(--ink2)!important}
body .qz-future--years .zwf-m i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.7!important}
body .qz-future--years .zwf-m:last-child i{display:block!important;margin-bottom:1mm!important;color:var(--fox-deep)!important}
body .qz-future--years .zwf-m b{color:var(--ink)!important;font-weight:700!important}
body .qz-future--obs .zwf-grid{display:flex!important;flex-wrap:wrap!important;
 gap:1px!important;background:var(--line)!important;padding:0!important;border:0!important}
body .qz-future--obs .zwf-col{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.4mm!important;
 flex:1 1 40mm!important;min-width:40mm!important;padding:3.4mm 3.6mm 3.4mm!important;background:#fff!important;border:0!important}
body .qz-future--obs .zwf-col::before{content:""!important;position:absolute!important;left:0!important;right:0!important;top:0!important;
 height:2pt!important;background:var(--jade-deep)!important}
body .qz-future--obs .zwf-year{display:flex!important;align-items:baseline!important;gap:2mm!important}
body .qz-future--obs .zwf-year b{font-family:var(--serif)!important;font-size:18pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important;letter-spacing:.01em!important}
body .qz-future--obs .zwf-year span{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .qz-future--obs .zwf-palace{display:block!important;margin:0!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;color:var(--muted)!important;
 letter-spacing:.06em!important}
body .qz-future--obs .zwf-col > p{margin:0!important;padding:0!important}
body .qz-future--obs .zwf-m{display:block!important;margin:0!important;font-family:var(--serif)!important;
 font-size:8.3pt!important;font-weight:600!important;line-height:1.75!important;color:var(--ink2)!important}
body .qz-future--obs .zwf-m i{display:block!important;margin-bottom:.8mm!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .qz-future--obs .zwf-m b{color:var(--ink)!important;font-weight:700!important}

/* ============================== 8.3 前事反推 ============================== */
body .qz-retro{display:flex!important;flex-direction:column!important}
body .qz-retro .qz-cap{width:100%!important}
body .qz-retro .zwr{display:grid!important;grid-template-columns:24mm 9mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.6mm 4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .qz-retro .zwr:last-child{border-bottom:0!important}
body .qz-retro .zwr:nth-of-type(even){background:#FCFBF8!important}
body .qz-retro .zwr-when{display:flex!important;flex-direction:column!important;gap:.3mm!important}
body .qz-retro .zwr-when b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;color:var(--fox-deep)!important;line-height:1.05!important}
body .qz-retro .zwr-when span{font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;color:var(--muted)!important}
body .qz-retro .zwr-dot{position:relative!important;display:flex!important;align-items:flex-start!important;justify-content:center!important;padding-top:2mm!important}
body .qz-retro .zwr-dot::before{content:""!important;position:absolute!important;top:0!important;bottom:-3mm!important;left:50%!important;width:.5pt!important;background:var(--line2)!important}
body .qz-retro .zwr-dot i{position:relative!important;z-index:1!important;display:block!important;width:2.2mm!important;height:2.2mm!important;background:var(--fox-deep)!important;transform:rotate(45deg)!important}
body .qz-retro .zwr-what h5{margin:0 0 .8mm!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;color:var(--ink)!important}
body .qz-retro .zwr-signal{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;color:var(--ink2)!important;margin-bottom:.6mm!important}
body .qz-retro .zwr-signal i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.4mm!important}
body .qz-retro .zwr-note{margin:0!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .qz-retro .zwr-note i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-right:1mm!important}

/* ============================== 限运谱 / 洞微百六限：精修 ============================== */
body .qz-daxian,body .qz-dongwei{border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .qz-daxian .qz-dx-rail,body .qz-dongwei .qz-dw-rail{flex:0 0 31mm!important;padding:3.8mm 3.4mm!important;background:#FCFBF8!important}
body .qz-daxian .qz-dx-seal,body .qz-dongwei .qz-dw-seal{width:8.8mm!important;height:8.8mm!important;font-size:12pt!important;transform:rotate(-2deg)!important}
body .qz-daxian .qz-dx-rail b,body .qz-dongwei .qz-dw-rail b{font-size:12pt!important;letter-spacing:.1em!important}
body .qz-daxian .qz-dx-rail i,body .qz-dongwei .qz-dw-rail i{font-size:6pt!important;line-height:1.7!important}
body .qz-daxian .qz-dx-row{grid-template-columns:9mm 31mm 31mm minmax(0,1fr)!important;gap:0 4mm!important;padding:2.9mm 4mm!important}
body .qz-daxian .qz-dx-no{font-size:11pt!important}
body .qz-daxian .qz-dx-age b{font-size:10.6pt!important}
body .qz-daxian .qz-dx-palace b{font-size:11pt!important}
body .qz-daxian .qz-dx-note{font-size:8.4pt!important}
body .qz-dongwei .qz-dw-list{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .qz-dongwei .qz-dw-row{padding:3mm 4mm!important;background:#fff!important;border:0!important}
body .qz-dongwei .qz-dw-no{font-size:10.6pt!important;min-width:5mm!important}
body .qz-dongwei .qz-dw-gong{font-size:11.8pt!important;letter-spacing:.02em!important}
body .qz-dongwei .qz-dw-gong em{font-size:7.2pt!important;border-color:var(--line2)!important;color:var(--muted)!important}
body .qz-dongwei .qz-dw-age b{font-size:9.6pt!important}
body .qz-dongwei .qz-dw-age span{font-size:6pt!important}
body .qz-dongwei .qz-dw-bar{height:.9mm!important;background:var(--paper-deep)!important}
body .qz-dongwei .qz-dw-bar i{background:var(--fox)!important}
body .qz-dongwei .qz-dw-stars span{font-size:8pt!important;padding:.15mm 1.4mm!important;border-color:var(--line2)!important}
body .qz-dongwei .qz-dw-maqian{padding:3.2mm 4mm!important;gap:3mm!important}
body .qz-dongwei .qz-dw-mq-k{font-size:6.4pt!important}
body .qz-dongwei .qz-dw-mq{padding:1.9mm 2mm!important;font-size:8pt!important}
body .qz-dongwei .qz-dw-maqian{background:#FCFBF8!important}

/* ============================== 兜底响应式 ============================== */
@media screen and (max-width:960px){
 body .qz-pan .qz-pc-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qz-pan .qz-pc-cell{grid-area:auto!important;min-height:0!important}
 body .qz-pan .qz-pc-center{grid-area:auto!important;order:-1!important;grid-column:1/-1!important;min-height:28mm!important}
 body .qz-planets{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qz-planets .qz-planet:last-child{grid-column:1/-1!important}
 body .qz-remainders{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qz-palaces{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qz-strength{grid-template-columns:1fr!important}
 body .qz-six{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qz-future--years .zwf-grid{grid-template-columns:1fr!important}
 body .qz-limits .qz-lm{grid-template-columns:15mm 24mm minmax(0,1fr)!important;row-gap:1.2mm!important}
 body .qz-limits .qz-lm-pal,body .qz-limits .qz-lm-stars,body .qz-limits .qz-lm p{grid-column:1/-1!important}
 body .qz-aspects .qz-asp{grid-template-columns:1fr 30mm!important;gap:1.2mm 3mm!important}
 body .qz-aspects .qz-asp-b{grid-column:1/-1!important}
 body .qz-retro .zwr{grid-template-columns:20mm minmax(0,1fr)!important}
 body .qz-retro .zwr-dot{display:none!important}
}
@media screen and (max-width:760px){
 body .qz-pan .qz-pc-grid{grid-template-columns:1fr!important}
 body .qz-planets,body .qz-remainders,body .qz-palaces,body .qz-four,body .qz-fourqa,body .qz-geju,body .qz-why .qz-why-item{grid-template-columns:1fr!important}
}
"""


# ==========================================================================
# v3 DOM 增强：盘图 4×4 环重建 / 五行着色 / 局章 / 星曜标签 / 流年图谱
# ==========================================================================
_ELEM_OF_STAR = {
    "太阳": "火", "火星": "火", "罗睺": "火",
    "太阴": "水", "水星": "水", "月孛": "水",
    "木星": "木", "紫气": "木",
    "金星": "金", "土星": "土", "计都": "土",
}
_WX_SLUG = {"火": "huo", "水": "shui", "木": "mu", "金": "jin", "土": "tu"}
_STAR_ALIAS = {"日": "太阳", "月": "太阴", "木": "木星", "火": "火星", "土": "土星",
               "金": "金星", "水": "水星", "罗": "罗睺", "计": "计都", "孛": "月孛", "气": "紫气"}
_STAR_FULL_RE = r"(?:太阳|太阴|木星|火星|土星|金星|水星)"


def _qz_star_full(name):
    n = (name or "").strip()
    return _STAR_ALIAS.get(n, n)


def _qz_star_wx(name):
    full = _qz_star_full(name)
    elem = _ELEM_OF_STAR.get(full, "")
    return ("qz-wx-" + _WX_SLUG[elem], elem) if elem else ("", "")


def _qz_parse_stars(raw):
    """「太阳（平）·水星（平）」→ [(星名, 庙旺)]；无星返回 []。"""
    s = re.sub(r"^\s*星曜\s*", "", str(raw or "")).strip()
    if not s or s in ("无星", "—", "-", "空宫"):
        return []
    out = []
    for part in re.split(r"[·・、,，/]", s):
        p = part.strip()
        if not p:
            continue
        m = re.match(r"^([\u4e00-\u9fa5A-Za-z]{1,4})\s*[（(]([^）)]+)[）)]\s*$", p)
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
            continue
        mm = re.match(r"^([\u4e00-\u9fa5]{2})(.*)$", p)
        if mm and _qz_star_full(mm.group(1)) in _ELEM_OF_STAR:
            out.append((mm.group(1), mm.group(2).strip()))
            continue
        out.append((p, ""))
    return out


def _qz_cards(soup):
    try:
        return cards_of(soup) or []
    except Exception:
        return []


def _qz_card_val(cards, *titles):
    c = pick_card(cards, *titles)
    return c["val"] if c else ""


def _qz_pan_v3(soup):
    """1.1 星盘：以 1.5 十二宫表为事实源，重建 4×4 环盘 + 中央盘眼。"""
    fig = soup.select_one("figure.qz-pan")
    if fig is None:
        return
    old = fig.select_one(".bd-grid")
    if old is None or "qz-pc-grid" in (old.get("class") or []):
        return
    pals = {}
    for pal in soup.select(".qz-palaces .qz-pal"):
        name = txt(pal.select_one(".qz-pal-h b"))
        idx = txt(pal.select_one(".qz-pal-i"))
        branch = txt(pal.select_one(".qz-pal-branch")).strip()
        zone = txt(pal.select_one(".qz-pal-zone")).strip()
        stars_raw = txt(pal.select_one(".qz-pal-stars"))
        note = txt(pal.select_one(".qz-pal-note")).strip()
        toks = _qz_parse_stars(stars_raw)
        chips = []
        for nm, lvl in toks:
            wxc, _elem = _qz_star_wx(nm)
            lv_cls = " is-good" if lvl in ("庙", "旺") else (" is-bad" if lvl == "陷" else "")
            chips.append(
                f'<span class="qz-pc-star {wxc}{lv_cls}">{esc(nm)}'
                + (f"<em>{esc(lvl)}</em>" if lvl else "") + "</span>")
        stars_html = "".join(chips) if chips else '<span class="qz-pc-empty">空宫</span>'
        if branch:
            pals[branch] = {"idx": idx, "name": name, "zone": zone, "stars": stars_html,
                            "note": note, "has_stars": bool(toks)}
    if len(pals) < 12:
        return
    cards = _qz_cards(soup)
    head = fig.select_one(".bd-head")
    hi = txt(head.find("i")) if (head is not None and head.find("i") is not None) else ""
    hs = txt(head.find("span")) if (head is not None and head.find("span") is not None) else ""
    foot_el = fig.select_one(".pan-foot")
    foot_txt = txt(foot_el)
    all_txt = " ".join(x for x in (hi, hs, foot_txt) if x)
    c_ming = _qz_card_val(cards, "命宫")
    c_body = _qz_card_val(cards, "身宫")
    c_lord = _qz_card_val(cards, "命主", "命宫主星")
    c_deg = _qz_card_val(cards, "命度")
    c_zs = _qz_card_val(cards, "昼夜")
    c_sizhu = _qz_card_val(cards, "农历四柱", "四柱")
    ming_br = ""
    for src in (c_ming, hi, foot_txt):
        m = re.search(r"地支([子丑寅卯辰巳午未申酉戌亥])", src or "")
        if m:
            ming_br = m.group(1)
            break
        m = re.search(r"命宫\s*[（(]?\s*([子丑寅卯辰巳午未申酉戌亥])", src or "")
        if m:
            ming_br = m.group(1)
            break
        m = re.search(r"命宫\s+([子丑寅卯辰巳午未申酉戌亥])", src or "")
        if m:
            ming_br = m.group(1)
            break
    body_br = ""
    if c_body:
        m = re.search(r"地支([子丑寅卯辰巳午未申酉戌亥])", c_body)
        if m:
            body_br = m.group(1)
    if not body_br:
        bm = re.search(r"身宫[^｜|]*?(命宫|财帛|兄弟|田宅|男女|奴仆|夫妻|疾厄|迁移|官禄|福德|相貌)", all_txt)
        if bm:
            for br, pd in pals.items():
                if pd["name"] == bm.group(1):
                    body_br = br
                    break
    ring = [("巳", 1, 1), ("午", 1, 2), ("未", 1, 3), ("申", 1, 4),
            ("辰", 2, 1), ("酉", 2, 4), ("卯", 3, 1), ("戌", 3, 4),
            ("寅", 4, 1), ("丑", 4, 2), ("子", 4, 3), ("亥", 4, 4)]
    cells = []
    for br, r, c in ring:
        pd = pals[br]
        cls = ["bd-cell", "qz-pc-cell"]
        if br == ming_br:
            cls.append("is-ming")
        if br == body_br:
            cls.append("is-body")
        if not pd["has_stars"]:
            cls.append("void")
        marks = ""
        if br == ming_br:
            marks += '<em class="qz-pc-tag qz-pc-tag--ming">命</em>'
        if br == body_br and br != ming_br:
            marks += '<em class="qz-pc-tag qz-pc-tag--body">身</em>'
        elif br == body_br and br == ming_br:
            marks += '<em class="qz-pc-tag qz-pc-tag--body">身</em>'
        zone_html = (f'<em class="qz-pc-zone">{esc(pd["zone"])}</em>' if pd["zone"] else "")
        note_html = (f'<p class="qz-pc-note">{esc(pd["note"])}</p>'
                     if pd["note"] and pd["note"] not in ("—", "-") else "")
        cells.append(
            f'<div class="{" ".join(cls)}" data-branch="{br}" data-zone="{esc(pd["zone"])}" style="grid-area:{r}/{c}">'
            f'<span class="qz-pc-br">{br}</span>'
            f'<div class="qz-pc-head"><span class="qz-pc-idx">{esc(pd["idx"])}</span>'
            f'<b class="qz-pc-name">{esc(pd["name"])}</b>{marks}{zone_html}</div>'
            f'<div class="qz-pc-stars">{pd["stars"]}</div>{note_html}</div>')
    sign = ""
    msign = re.search(r"命宫[^（(]*[（(]([^）)]+)[）)]", hi or foot_txt)
    if msign:
        sign = msign.group(1)
    chips, seen = [], set()

    def _add_chip(t, key=False):
        t = (t or "").strip().strip("｜|· ")
        if not t or t in seen:
            return
        if re.match(r"^命宫", t) and len(t) <= 20:
            return
        seen.add(t)
        chips.append(f'<span class="qz-pc-chip{" is-key" if key else ""}">{esc(t)}</span>')

    if c_lord:
        _add_chip("命主 " + c_lord, True)
    if c_body:
        _add_chip("身宫 " + c_body)
    if c_deg:
        _add_chip("命度 " + c_deg)
    if c_zs:
        _add_chip("昼夜 " + c_zs)
    if c_sizhu:
        _add_chip("四柱 " + c_sizhu)
    if not chips:
        for piece in re.split(r"[·｜|]", hs):
            _add_chip(piece)
        for piece in re.split(r"[｜|]", foot_txt):
            _add_chip(piece)
    else:
        for piece in re.split(r"[·｜|]", hs):
            p = piece.strip()
            if p and not any(p in c for c in chips):
                _add_chip(p)
    chtml = (
        '<div class="bd-cell qz-pc-center" style="grid-area:2/2/4/4">'
        '<div class="qz-pc-ct"><span class="qz-pc-cseal">盘</span>'
        '<div class="qz-pc-ctt"><em>命宫</em>'
        f'<b>{esc(ming_br or "命")}</b>'
        + (f'<span class="qz-pc-sign">{esc(sign)}</span>' if sign else "")
        + "</div></div>"
        + (f'<div class="qz-pc-chips">{"".join(chips)}</div>' if chips else "")
        + "</div>")
    new = BeautifulSoup(f'<div class="bd-grid qz-pc-grid">{"".join(cells)}{chtml}</div>',
                        "html.parser").find()
    if new is not None:
        old.replace_with(new)
    if head is not None:
        head.decompose()


def _qz_planets_v3(soup):
    cards = _qz_cards(soup)
    lord_val = _qz_card_val(cards, "命主", "命宫主星")
    body_val = _qz_card_val(cards, "身宫")
    lord_star = (re.search(_STAR_FULL_RE, lord_val) or [None, ""])[0] if lord_val else ""
    body_star = ""
    if body_val:
        m = re.search(r"身主\s*(?:" + _STAR_FULL_RE + r")", body_val)
        mm = re.search(_STAR_FULL_RE, body_val)
        body_star = (m.group(0).replace("身主", "") if m else (mm.group(0) if mm else ""))
    for pl in soup.select(".qz-planets .qz-planet"):
        name = _qz_star_full(txt(pl.select_one("header b")))
        wxc, elem = _qz_star_wx(name)
        cls = [c for c in (pl.get("class") or []) if not c.startswith("qz-wx-")]
        if wxc:
            cls.append(wxc)
        if name and name == lord_star:
            cls.append("is-lord")
        if name and name == body_star:
            cls.append("is-body")
        pl["class"] = cls
        h = pl.find("header")
        if h is not None and elem:
            h["data-elem"] = elem
        if h is not None and pl.select_one(".qz-planet-tag") is None:
            if name and name == lord_star:
                h.append(soup_of('<span class="qz-planet-tag qz-planet-tag--lord">命主</span>'))
            elif name and name == body_star:
                h.append(soup_of('<span class="qz-planet-tag qz-planet-tag--body">身宫</span>'))
    for pl in soup.select(".qz-remainders .qz-planet"):
        name = _qz_star_full(txt(pl.select_one("header b")))
        wxc, elem = _qz_star_wx(name)
        cls = [c for c in (pl.get("class") or []) if not c.startswith("qz-wx-") and c not in ("qz-rem-ji", "qz-rem-xiong")]
        if wxc:
            cls.append(wxc)
        note = txt(pl.select_one(".qz-note"))
        if "凶" in note[:4]:
            cls.append("qz-rem-xiong")
        elif "吉" in note[:4]:
            cls.append("qz-rem-ji")
        pl["class"] = cls
        h = pl.find("header")
        if h is not None and elem:
            h["data-elem"] = elem


def _qz_palaces_v3(soup):
    cards = _qz_cards(soup)
    body_val = _qz_card_val(cards, "身宫")
    body_br = ""
    if body_val:
        m = re.search(r"地支([子丑寅卯辰巳午未申酉戌亥])", body_val)
        if m:
            body_br = m.group(1)
    if not body_br:
        foot = soup.select_one("figure.qz-pan .pan-foot")
        ft = txt(foot)
        bm = re.search(r"身宫[^｜|]*?(命宫|财帛|兄弟|田宅|男女|奴仆|夫妻|疾厄|迁移|官禄|福德|相貌)", ft)
        bname = bm.group(1) if bm else ""
    else:
        bname = ""
    for i, pal in enumerate(soup.select(".qz-palaces .qz-pal"), 1):
        name = txt(pal.select_one(".qz-pal-h b")).strip()
        branch = txt(pal.select_one(".qz-pal-branch")).strip()
        zone = txt(pal.select_one(".qz-pal-zone")).strip()
        cls = [c for c in (pal.get("class") or []) if c not in ("is-ming", "is-body", "void")]
        if i == 1 or name == "命宫":
            cls.append("is-ming")
        if (body_br and branch == body_br) or (bname and name == bname):
            cls.append("is-body")
        if zone:
            pal["data-zone"] = zone
        st = pal.select_one(".qz-pal-stars")
        if st is not None:
            toks = _qz_parse_stars(txt(st))
            st.clear()
            st.append(soup_of("<i>星曜</i>"))
            if toks:
                wrap = soup_of('<span class="qz-pst-wrap"></span>')
                for nm, lvl in toks:
                    wxc, _elem = _qz_star_wx(nm)
                    chip = f'<span class="qz-pst {wxc}"><b>{esc(nm)}</b>'
                    if lvl:
                        chip += f'<i data-lvl="{esc(lvl)}">{esc(lvl)}</i>'
                    chip += "</span>"
                    for node in frag(chip):
                        wrap.append(node)
                st.append(wrap)
            else:
                cls.append("void")
                for node in frag('<span class="qz-pst qz-pst--void">无星</span>'):
                    st.append(node)
        pal["class"] = cls
        h = pal.select_one(".qz-pal-h")
        if h is not None:
            for mk in h.select(".qz-pal-mark"):
                mk.decompose()
            if "is-ming" in cls and h.find(class_="qz-pal-mark--ming") is None:
                h.append(soup_of('<em class="qz-pal-mark qz-pal-mark--ming">命</em>'))
            if "is-body" in cls and h.find(class_="qz-pal-mark--body") is None:
                h.append(soup_of('<em class="qz-pal-mark qz-pal-mark--body">身</em>'))


def _qz_geju_v3(soup):
    for gj in soup.select(".qz-geju .qz-gj"):
        stamp = txt(gj.select_one(".qz-gj-stamp"))
        cls = [c for c in (gj.get("class") or []) if c not in ("ji", "mid", "xiong")]
        if "不成立" in stamp:
            cls.append("xiong")
        elif "成立" in stamp and "临界" not in stamp and "不成立" not in stamp:
            cls.append("ji")
        else:
            cls.append("mid")
        gj["class"] = cls


def _qz_strength_v3(soup):
    for idx, st in enumerate(soup.select(".qz-strength .qz-st"), 1):
        name = _qz_star_full(txt(st.select_one("header b")))
        wxc, elem = _qz_star_wx(name)
        cls = [c for c in (st.get("class") or []) if not c.startswith("qz-wx-")]
        if wxc:
            cls.append(wxc)
        st["class"] = cls
        h = st.find("header")
        if h is not None and elem:
            h["data-elem"] = elem
            st["data-elem"] = elem
        stamp_el = st.select_one(".qz-st-stamp")
        stamp = txt(stamp_el)
        if "最弱" in stamp:
            rank = 1
        elif "偏强" in stamp:
            rank = 4
        elif "强" in stamp:
            rank = 5
        elif "弱" in stamp:
            rank = 2
        else:
            rank = 3
        if h is not None and st.select_one(".qz-st-gauge") is None:
            blocks = "".join('<i%s></i>' % (' class="on"' if k <= rank else "") for k in range(1, 6))
            gauge = soup_of('<div class="qz-st-gauge" aria-hidden="true">%s</div>' % blocks)
            if stamp_el is not None:
                stamp_el.insert_before(gauge)
            else:
                h.append(gauge)
        # 逐星档案行：四件行账包进 .qz-st-body（2×2 网格），与左侧星印、右侧判词组成等高台账行
        if st.select_one(".qz-st-body") is None:
            rows = st.find_all(class_="qz-st-row", recursive=False)
            if rows:
                body = soup_of('<div class="qz-st-body"></div>')
                rows[0].insert_before(body)
                for r in rows:
                    body.append(r.extract())


def _qz_four_v3(soup):
    for fc in soup.select(".qz-four .qz-fc"):
        name = _qz_star_full(txt(fc.select_one("header b")))
        wxc, elem = _qz_star_wx(name)
        cls = [c for c in (fc.get("class") or []) if not c.startswith("qz-wx-")]
        if wxc:
            cls.append(wxc)
        fc["class"] = cls
        h = fc.find("header")
        if h is not None and elem:
            h["data-elem"] = elem


def _qz_obs_from_at_years(soup):
    """8.4 后事观察刻度：当节点 >5 时通用层落成 at-years 卡片墙，转成 qz 专属刻度谱。"""
    for ay in list(soup.select(".at-years")):
        h3 = ay.find_previous("h3")
        if h3 is None or "观察刻度" not in txt(h3):
            continue
        cols = []
        for art in ay.select("article.at-year"):
            head = art.select_one("header b")
            year = txt(head)
            fields = []
            for f in art.select(".at-f"):
                k = txt(f.find("i"))
                sp = f.find("span")
                fields.append((k, inner(sp) if sp is not None else inner(f)))
            gz = next((v for k, v in fields if "干支" in k), "")
            gong = next((v for k, v in fields if "宫位" in k), "")
            obs = " ".join(v for k, v in fields if "干支" not in k and "宫位" not in k)
            cols.append(
                f'<article class="zwf-col"><div class="zwf-year"><b>{esc(year)}</b>'
                f'<span>{gz}</span></div>'
                f'<em class="zwf-palace">{gong}</em>'
                f'<p><span class="zwf-m"><i>观察点</i>{obs}</span></p></article>')
        if cols:
            new = soup_of(
                '<div class="qz-future qz-future--obs">'
                '<div class="qz-cap"><b>后事观察刻度</b>'
                '<span>只看「有没有」，不看「多少」 —— 到点核验</span></div>'
                f'<div class="zwf-grid">{"".join(cols)}</div></div>')
            if new is not None:
                ay.replace_with(new)


def _qz_future_v3(soup):
    _qz_obs_from_at_years(soup)
    for fu in soup.select(".qz-future"):
        title = txt(fu.select_one(".qz-cap b"))
        cls = [c for c in (fu.get("class") or []) if c not in ("qz-future--years", "qz-future--obs")]
        if any(k in title for k in ("后事", "观察刻度")):
            cls.append("qz-future--obs")
        else:
            cls.append("qz-future--years")
        fu["class"] = cls
    # 8.2 近三年走向：流年干支上提年份头、小限单独成签、流年星要点拆签、判读成判词带
    for col in soup.select(".qz-future--years .zwf-col"):
        year_el = col.select_one(".zwf-year span")
        p = col.find("p")
        if p is None:
            continue
        for m in list(p.find_all("span", class_="zwf-m", recursive=False)):
            i_el = m.find("i")
            lab = txt(i_el)
            if i_el is not None:
                i_el.extract()
            body_html = inner(m)
            mcls = ["zwf-m"]
            if "流年星" in lab:
                mcls.append("zwf-m--stars")
                m.clear()
                if i_el is not None:
                    m.append(i_el)
                pieces = [x.strip(" ；;") for x in re.split(r"[；;]", body_html) if x.strip(" ；;")]
                grid = soup_of('<span class="qz-fs-grid"></span>')
                for piece in pieces:
                    for node in frag(f'<span class="qz-fs">{piece}</span>'):
                        grid.append(node)
                m.append(grid)
            elif "小限" in lab:
                mcls.append("zwf-m--xx")
                m.clear()
                if i_el is not None:
                    m.append(i_el)
                for node in frag(f'<span class="qz-xx-v">{body_html}</span>'):
                    m.append(node)
            elif "判读" in lab:
                mcls.append("zwf-m--read")
                m.clear()
                if i_el is not None:
                    m.append(i_el)
                for node in frag(f'<span class="qz-rd-t">{body_html}</span>'):
                    m.append(node)
            elif "流年" in lab:
                mcls.append("zwf-m--gz")
                if year_el is not None and not txt(year_el):
                    plain_gz = re.sub(r"<[^>]+>", "", body_html).strip()
                    if plain_gz:
                        year_el.string = plain_gz
                        if "hidden-gz" not in (m.get("class") or []):
                            m["class"] = mcls + ["hidden-gz"]
                            continue
            m["class"] = mcls
    _qz_future_table_v3(soup)


def _qz_future_table_v3(soup):
    """8.2 近三年走向：三列卡 → 横向对齐的流年对照表（行=大限/小限/流年星/判读，列=年）。"""
    for fu in soup.select(".qz-future--years"):
        if fu.select_one(".qz-fyears") is not None:
            continue
        grid = fu.select_one(".zwf-grid")
        if grid is None:
            continue
        cols = grid.find_all("article", class_="zwf-col", recursive=False)
        if len(cols) < 2:
            continue
        data = []
        for col in cols:
            y = txt(col.select_one(".zwf-year b"))
            gz = txt(col.select_one(".zwf-year span"))
            pal_el = col.select_one(".zwf-palace")
            xx_el = col.select_one(".zwf-m--xx .qz-xx-v")
            read_el = col.select_one(".zwf-m--read .qz-rd-t")
            data.append({
                "y": y, "gz": gz,
                "palace": inner(pal_el) if pal_el is not None else "",
                "xx": inner(xx_el) if xx_el is not None else "",
                "stars": [inner(x) for x in col.select(".zwf-m--stars .qz-fs")],
                "read": inner(read_el) if read_el is not None else "",
            })

        def _row(label_html, cells, cls=""):
            return (f'<div class="qz-fy-row {cls}"><div class="qz-fy-lab">{label_html}</div>'
                    + "".join(f'<div class="qz-fy-cell">{c}</div>' for c in cells) + "</div>")

        head = (
            '<div class="qz-fy-row qz-fy-headrow">'
            '<div class="qz-fy-lab qz-fy-lhead"><span class="qz-fy-seal">流</span>'
            '<b>近三年</b><i>一年一列</i></div>'
            + "".join(
                f'<div class="qz-fy-cell qz-fy-headcell"><div class="qz-fy-year">'
                f'<b>{esc(d["y"])}</b>'
                + (f'<span>{esc(d["gz"])}</span>' if d["gz"] else "")
                + "</div></div>" for d in data)
            + "</div>")
        parts = [f'<div class="qz-fyears qz-fy-col-{len(data)}">', head,
                 _row("<b>大限</b><i>行限落宫</i>",
                      [f'<div class="qz-fy-palace">{esc(d["palace"])}</div>' for d in data],
                      "qz-fy-palrow"),
                 _row("<b>小限</b><i>一年一宫</i>",
                      [f'<div class="qz-fy-xx">{d["xx"]}</div>' for d in data],
                      "qz-fy-xxrow"),
                 _row("<b>流年星</b><i>飞星要点</i>",
                      ["<div class=\"qz-fy-stars\">" + "".join(
                          f'<span class="qz-fs">{s}</span>' for s in d["stars"]) + "</div>"
                       for d in data], "qz-fy-starrow"),
                 _row("<b>判读</b><i>一年一句</i>",
                      [f'<div class="qz-rd-t">{d["read"]}</div>' for d in data],
                      "qz-fy-readrow"),
                 "</div>"]
        node = soup_of("".join(parts))
        if node is not None:
            grid.replace_with(node)


def _qz_v3_enhance(soup):
    """七政四余 v3 典藏重设计：先盘图后十二宫（盘图以十二宫原表为事实源）。"""
    try:
        _qz_pan_v3(soup)
    except Exception:
        pass
    try:
        _qz_palaces_v3(soup)
    except Exception:
        pass
    try:
        _qz_planets_v3(soup)
    except Exception:
        pass
    try:
        _qz_geju_v3(soup)
    except Exception:
        pass
    try:
        _qz_strength_v3(soup)
    except Exception:
        pass
    try:
        _qz_four_v3(soup)
    except Exception:
        pass
    try:
        _qz_future_v3(soup)
    except Exception:
        pass
    try:
        _qz_yread_v3(soup)
    except Exception:
        pass
    try:
        _qz_limits_v3(soup)
    except Exception:
        pass
    try:
        _qz_dongwei_v3(soup)
    except Exception:
        pass


CSS_V4 = r"""
/* ==========================================================================
   七政四余 v4（2026-12-19 第二轮反馈）：流年读法谱 / 近三年走向 / 限段岁序谱 /
   逐星强弱自适应 / 洞微百六限寿限谱
   ========================================================================== */

/* ============================== 流年读法谱 qz-yread ============================== */
body .qz-yread{margin:3mm 0 5.6mm!important;padding:0!important;border:.5pt solid var(--line2)!important;
 border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .qz-yread .qz-yr-head{display:grid!important;grid-template-columns:9.4mm minmax(0,1fr) auto!important;
 gap:1.4mm 3mm!important;align-items:center!important;padding:3.4mm 4mm 3mm!important;background:#FCFBF8!important;
 border-bottom:.5pt solid var(--line)!important}
body .qz-yread .qz-yr-seal{align-self:center!important;display:inline-flex!important;align-items:center!important;
 justify-content:center!important;width:9.4mm!important;height:9.4mm!important;background:var(--ink)!important;
 color:#fff!important;font-family:var(--serif)!important;font-size:12.5pt!important;font-weight:700!important;
 line-height:1!important;transform:rotate(-2deg)!important}
body .qz-yread .qz-yr-tt{display:flex!important;flex-direction:column!important;gap:.5mm!important;min-width:0!important}
body .qz-yread .qz-yr-tt em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;
 font-weight:700!important;letter-spacing:.22em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .qz-yread .qz-yr-tt b{font-family:var(--serif)!important;font-size:13.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.35!important}
body .qz-yread .qz-yr-yr{display:flex!important;align-items:baseline!important;gap:1.6mm!important}
body .qz-yread .qz-yr-yr b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;
 line-height:1!important;color:var(--fox-deep)!important;letter-spacing:.01em!important}
body .qz-yread .qz-yr-yr span{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 color:var(--ink)!important;border:.5pt solid var(--line2)!important;background:#fff!important;padding:.2mm 1.5mm!important;line-height:1.5!important}
body .qz-yread .qz-yr-chips{display:flex!important;flex-wrap:wrap!important;gap:1.2mm 1.6mm!important;
 padding:2.4mm 4mm 2.2mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .qz-yread .qz-yr-chips span{font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;
 line-height:1.5!important;color:var(--ink2)!important;padding:.3mm 1.6mm!important;
 border:.5pt solid var(--line2)!important;background:#FCFBF8!important}
body .qz-yread .qz-yr-lead{display:grid!important;grid-template-columns:9.4mm minmax(0,1fr)!important;
 gap:0 3.4mm!important;align-items:start!important;padding:3.4mm 4mm 3.4mm!important;
 background:#FDF8F4!important;border-bottom:.5pt solid var(--line)!important}
body .qz-yread .qz-yr-lseal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:8.4mm!important;height:8.4mm!important;margin-top:.4mm!important;background:var(--fox-deep)!important;
 color:#fff!important;font-family:var(--serif)!important;font-size:11.5pt!important;font-weight:700!important;
 line-height:1!important;transform:rotate(-2deg)!important}
body .qz-yread .qz-yr-lb em{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:6pt!important;font-weight:700!important;letter-spacing:.16em!important;color:var(--fox-deep)!important;line-height:1.5!important}
body .qz-yread .qz-yr-lb p{margin:.8mm 0 0!important;font-family:var(--serif)!important;font-size:9.6pt!important;
 font-weight:700!important;line-height:1.86!important;color:var(--ink)!important;text-align:justify!important}
body .qz-yread .qz-yr-lb p b{color:var(--fox-deep)!important;font-weight:700!important}
body .qz-yread .qz-yr-notes{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important}
body .qz-yread .qz-yr-note{position:relative!important;flex:1 1 calc(50% - 1px)!important;min-width:46%!important;
 display:flex!important;flex-direction:column!important;gap:1.4mm!important;padding:3.2mm 4mm 3.4mm!important;background:#fff!important}
body .qz-yread .qz-yr-note:last-child:nth-child(odd){flex-basis:100%!important}
body .qz-yread .qz-yr-note::before{content:""!important;position:absolute!important;left:0!important;top:0!important;bottom:0!important;width:2.2pt!important;background:var(--yc,var(--ochre))!important}
body .qz-yread .qz-yr-note header{display:flex!important;align-items:center!important;gap:2mm!important}
body .qz-yread .qz-yr-nie{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:6.8mm!important;height:6.8mm!important;flex:0 0 auto!important;background:var(--yc,var(--ochre))!important;
 color:#fff!important;font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;line-height:1!important}
body .qz-yread .qz-yr-note header b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.05em!important;line-height:1.4!important}
body .qz-yread .qz-yr-note p{margin:0!important;font-family:var(--serif)!important;font-size:8.9pt!important;
 font-weight:600!important;line-height:1.84!important;color:var(--ink2)!important;text-align:justify!important}
body .qz-yread .qz-yr-note p b{color:var(--ink)!important;font-weight:700!important}
body .qz-yread .qz-yr-note.tone-xiang{--yc:#8E6220!important}
body .qz-yread .qz-yr-note.tone-xing{--yc:var(--jade-deep)!important}
body .qz-yread .qz-yr-note.tone-ji{--yc:var(--cinnabar)!important}
body .qz-yread .qz-yr-note.tone-zhu{--yc:var(--muted)!important}

/* ============================== 8.2 近三年走向（升级） ============================== */
body .qz-future--years .zwf-col > p > .hidden-gz{display:none!important}
body .qz-future--years .zwf-year{align-items:center!important;gap:2.4mm!important;padding:3.4mm 3.8mm 2.8mm!important;
 background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .qz-future--years .zwf-year b{font-size:24pt!important;letter-spacing:-.01em!important}
body .qz-future--years .zwf-year span{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--ink)!important;background:#fff!important;border:.5pt solid var(--line2)!important;padding:.25mm 1.7mm!important}
body .qz-future--years .zwf-palace{position:relative!important;padding:2.4mm 3.8mm 2.2mm 9.4mm!important;
 font-size:10.2pt!important;background:#fff!important}
body .qz-future--years .zwf-palace::before{content:"大限"!important;position:absolute!important;left:3.8mm!important;top:2.6mm!important;
 font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .qz-future--years .zwf-col > p > .zwf-m--xx{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:2.2mm 3.8mm!important;background:#FCFAF6!important;border-bottom:.5pt solid var(--line)!important;
 border-top:0!important}
body .qz-future--years .zwf-m--xx i{flex:0 0 25mm!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .qz-future--years .qz-xx-v{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 color:var(--jade-deep)!important;line-height:1.5!important}
body .qz-future--years .qz-xx-v b{color:var(--jade-deep)!important}
body .qz-future--years .zwf-col > p > .zwf-m--stars{display:block!important;padding:2.6mm 3.8mm 2.8mm!important;
 border-bottom:.5pt dotted var(--line2)!important;font-size:8.2pt!important}
body .qz-future--years .zwf-m--stars > i{display:block!important;margin-bottom:1.4mm!important;font-family:var(--sans)!important;
 font-size:5.9pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .qz-future--years .qz-fs-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:.8mm 1.6mm!important}
body .qz-future--years .qz-fs{display:block!important;font-family:var(--serif)!important;font-size:8pt!important;
 font-weight:600!important;line-height:1.55!important;color:var(--ink2)!important;
 padding:.35mm 1.5mm!important;border:.5pt solid var(--line2)!important;background:#fff!important}
body .qz-future--years .qz-fs:last-child:nth-child(odd){grid-column:1/-1!important}
body .qz-future--years .zwf-col > p > .zwf-m--read{display:block!important;margin-top:auto!important;
 padding:2.8mm 3.8mm 3.4mm!important;background:#FCFBF8!important;border-left:2.4pt solid var(--fox-deep)!important;
 border-bottom:0!important}
body .qz-future--years .zwf-m--read > i{display:block!important;margin-bottom:1.2mm!important;font-family:var(--sans)!important;
 font-size:5.9pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--fox-deep)!important}
body .qz-future--years .qz-rd-t{display:block!important;font-family:var(--serif)!important;font-size:8.7pt!important;
 font-weight:600!important;line-height:1.82!important;color:var(--ink2)!important;text-align:justify!important}
body .qz-future--years .qz-rd-t > b:first-child{font-family:var(--serif)!important;font-size:9.8pt!important;
 font-weight:700!important;color:var(--fox-deep)!important}
body .qz-future--years .qz-rd-t b{color:var(--ink)!important;font-weight:700!important}

/* ============================== 8.1 限段·九限岁序谱（重做） ============================== */
body .qz-limits{display:flex!important;flex-direction:column!important;gap:0!important;background:#fff!important;
 overflow:hidden!important}
body .qz-limits .qz-cap{margin:0!important}
body .qz-limits .qz-lm{position:relative!important;display:grid!important;
 grid-template-columns:14mm 24mm 34mm 42mm minmax(0,1fr)!important;gap:0 4mm!important;
 align-items:center!important;padding:3mm 4mm 3mm 12mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;box-shadow:none!important;overflow:visible!important}
body .qz-limits .qz-lm:last-child{border-bottom:0!important}
body .qz-limits .qz-lm::before{content:""!important;position:absolute!important;left:4.9mm!important;top:0!important;
 bottom:0!important;width:.5pt!important;background:var(--line2)!important}
body .qz-limits .qz-lm:first-of-type::before{top:50%!important}
body .qz-limits .qz-lm:last-of-type::before{bottom:50%!important}
body .qz-limits .qz-lm::after{content:""!important;position:absolute!important;left:3.8mm!important;top:50%!important;
 width:2.4mm!important;height:2.4mm!important;margin-top:-1.2mm!important;background:#FDFBF6!important;
 border:.7pt solid var(--line2)!important;transform:rotate(45deg)!important}
body .qz-limits .qz-lm.current{background:#FDF8F4!important;box-shadow:none!important}
body .qz-limits .qz-lm.current::after{left:3.4mm!important;width:3.2mm!important;height:3.2mm!important;
 margin-top:-1.6mm!important;background:var(--fox-deep)!important;border-color:var(--fox-deep)!important}
body .qz-limits .qz-lm-top{display:contents!important}
body .qz-limits .qz-lm-top span{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;letter-spacing:.06em!important;line-height:1.4!important;white-space:nowrap!important}
body .qz-limits .qz-lm.current .qz-lm-top span::after{content:"当前"!important;margin-left:1.2mm!important;padding:.1mm 1mm!important;
 font-family:var(--sans)!important;font-size:5.2pt!important;font-weight:700!important;letter-spacing:.04em!important;
 color:#fff!important;background:var(--fox-deep)!important;vertical-align:middle!important}
body .qz-limits .qz-lm-top b{font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important;letter-spacing:.01em!important;white-space:nowrap!important}
body .qz-limits .qz-lm-top b::after{content:" 岁"!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;color:var(--muted)!important;letter-spacing:.04em!important}
body .qz-limits .qz-lm-pal{font-family:var(--serif)!important;font-size:11.8pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.03em!important;line-height:1.4!important}
body .qz-limits .qz-lm-stars{display:flex!important;align-items:center!important;gap:1mm 1.4mm!important;flex-wrap:wrap!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.5!important;color:var(--ink2)!important}
body .qz-limits .qz-lm-stars > i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important;margin-right:.2mm!important}
body .qz-limits .qz-lm-pst{display:inline-flex!important;align-items:baseline!important;gap:.7mm!important;
 padding:.2mm 1.3mm!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 line-height:1.5!important;color:var(--qc,var(--ink))!important;background:var(--qs,#F7F4EC)!important;
 border:.5pt solid var(--qb,var(--line2))!important;white-space:nowrap!important}
body .qz-limits .qz-lm-pst b{font:inherit!important;color:inherit!important}
body .qz-limits .qz-lm-pst i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;color:var(--muted)!important}
body .qz-limits .qz-lm-empty{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;color:var(--faint)!important}
body .qz-limits .qz-lm p{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;
 font-weight:600!important;line-height:1.65!important;color:var(--ink2)!important}
body .qz-limits .qz-lm p b{color:var(--ink)!important;font-weight:700!important}
body .qz-limits .qz-lm.current p b{color:var(--fox-deep)!important}

/* ============================== 5.1 逐星强弱（自适应 + 重设计） ============================== */
body .qz-strength{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .qz-strength .qz-st{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.1mm!important;
 min-width:0!important;padding:3.4mm 4mm 3.6mm!important;border:0!important;background:#fff!important;
 box-shadow:inset 0 2pt 0 var(--line2)!important;overflow:hidden!important}
body .qz-strength .qz-st > *{position:relative!important;z-index:1!important}
body .qz-strength .qz-st::after{content:attr(data-elem)!important;position:absolute!important;right:2mm!important;bottom:-4mm!important;
 z-index:0!important;font-family:var(--serif)!important;font-size:34pt!important;font-weight:700!important;
 line-height:1!important;color:rgba(31,42,55,.055)!important;pointer-events:none!important}
body .qz-strength .qz-st.strong{box-shadow:inset 0 2.4pt 0 var(--jade-deep)!important}
body .qz-strength .qz-st.weak{box-shadow:inset 0 2.4pt 0 var(--cinnabar)!important}
body .qz-strength .qz-st:nth-last-child(1):nth-child(odd){grid-column:auto!important}
body .qz-strength .qz-st:last-child:nth-child(even){grid-column:1/-1!important}
body .qz-strength .qz-st header{display:flex!important;align-items:center!important;gap:2.2mm!important;
 padding-bottom:1.8mm!important;margin-bottom:1mm!important;border-bottom:.5pt solid var(--line)!important}
body .qz-strength .qz-st header::before{width:7mm!important;height:7mm!important;font-size:10pt!important}
body .qz-strength .qz-st header b{font-size:15pt!important}
body .qz-strength .qz-st-gauge{display:flex!important;gap:.8mm!important;align-items:center!important;margin-left:auto!important}
body .qz-strength .qz-st-gauge i{display:block!important;width:2.5mm!important;height:2.5mm!important;
 border:.5pt solid var(--line2)!important;background:#fff!important}
body .qz-strength .qz-st.strong .qz-st-gauge i.on{background:var(--jade-deep)!important;border-color:var(--jade-deep)!important}
body .qz-strength .qz-st.weak .qz-st-gauge i.on{background:var(--cinnabar)!important;border-color:var(--cinnabar)!important}
body .qz-strength .qz-st:not(.strong):not(.weak) .qz-st-gauge i.on{background:var(--ochre,#8E6220)!important;border-color:var(--ochre,#8E6220)!important}
body .qz-strength .qz-st-stamp{margin-left:1.6mm!important;font-size:8.6pt!important;padding:.35mm 1.9mm!important;line-height:1.45!important}
body .qz-strength .qz-st-row{grid-template-columns:36mm minmax(0,1fr)!important;padding:1.35mm 0!important;font-size:8.6pt!important}
body .qz-strength .qz-st-sum{grid-template-columns:30mm minmax(0,1fr)!important;padding:2.2mm 3mm!important;margin-top:1.6mm!important}
body .qz-strength .qz-st-sum b{font-size:9pt!important}

/* ============================== 1.7 洞微百六限（寿限谱重做） ============================== */
body .qz-dongwei.qz-dw3{display:flex!important;flex-direction:column!important;gap:0!important;align-items:stretch!important;
 border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;overflow:hidden!important}
body .qz-dongwei .qz-dw-head{display:flex!important;align-items:center!important;gap:4mm!important;
 padding:3.4mm 4mm 3mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-rail{display:flex!important;flex-direction:row!important;align-items:center!important;gap:2.8mm!important;
 flex:0 0 auto!important;width:auto!important;padding:0!important;border:0!important;background:none!important}
body .qz-dongwei .qz-dw-seal{width:9.2mm!important;height:9.2mm!important;flex:0 0 auto!important;font-size:12.5pt!important;
 background:var(--fox-deep)!important;transform:rotate(-2deg)!important}
body .qz-dongwei .qz-dw-tt{display:flex!important;flex-direction:column!important;gap:.5mm!important;min-width:0!important}
body .qz-dongwei .qz-dw-tt b{font-family:var(--serif)!important;font-size:12.8pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.3!important}
body .qz-dongwei .qz-dw-tt i{font-style:normal!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.55!important}
body .qz-dongwei .qz-dw-now{margin-left:auto!important;display:flex!important;flex-direction:column!important;
 align-items:flex-end!important;gap:.4mm!important;padding-left:4mm!important;border-left:.5pt solid var(--line2)!important}
body .qz-dongwei .qz-dw-now span{display:inline-block!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:#fff!important;background:var(--fox-deep)!important;
 padding:.15mm 1.3mm!important;line-height:1.5!important}
body .qz-dongwei .qz-dw-now b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.35!important;letter-spacing:.02em!important}
body .qz-dongwei .qz-dw-now em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.6pt!important;
 font-weight:600!important;color:var(--muted)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-axis{display:flex!important;gap:1px!important;margin:0!important;padding:1px!important;
 background:var(--line)!important;border-bottom:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-seg{flex:1 1 0!important;display:flex!important;align-items:center!important;justify-content:center!important;
 min-width:0!important;min-height:11mm!important;padding:2.2mm 0!important;background:#fff!important;overflow:hidden!important}
body .qz-dongwei .qz-dw-seg:nth-child(even){background:#FCFBF8!important}
body .qz-dongwei .qz-dw-seg span{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--muted)!important;line-height:1!important}
body .qz-dongwei .qz-dw-seg.current{background:var(--fox-deep)!important}
body .qz-dongwei .qz-dw-seg.current span{color:#fff!important}
body .qz-dongwei .qz-dw-grid{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important;padding:0!important}
body .qz-dongwei .qz-dw-row{display:flex!important;flex-direction:column!important;gap:1.6mm!important;
 min-width:0!important;min-height:24mm!important;padding:3mm 3.6mm 2.8mm!important;border:0!important;
 background:#fff!important;overflow:hidden!important}
body .qz-dongwei .qz-dw-row:nth-child(even){background:#FCFBF8!important}
body .qz-dongwei .qz-dw-row.current{background:#FDF8F4!important;box-shadow:inset 0 2.2pt 0 var(--fox-deep)!important}
body .qz-dongwei .qz-dw-top{display:flex!important;align-items:baseline!important;gap:1.8mm!important;min-width:0!important}
body .qz-dongwei .qz-dw-no{flex:0 0 auto!important;font-family:var(--serif)!important;font-size:11pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-gong{font-family:var(--serif)!important;font-size:11.8pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.4!important;letter-spacing:.02em!important;white-space:nowrap!important}
body .qz-dongwei .qz-dw-gong em{font-style:normal!important;margin-left:1.4mm!important;font-family:var(--serif)!important;
 font-size:7.2pt!important;font-weight:700!important;color:var(--qc,var(--muted))!important;
 border:.5pt solid var(--qb,var(--line2))!important;background:var(--qs,#fff)!important;
 padding:0 1.1mm!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-cur{margin-left:auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.4pt!important;font-weight:700!important;letter-spacing:.06em!important;color:#fff!important;
 background:var(--fox-deep)!important;padding:.1mm 1.1mm!important;line-height:1.5!important;white-space:nowrap!important}
body .qz-dongwei .qz-dw-age{margin-left:auto!important;display:inline-flex!important;align-items:baseline!important;gap:.6mm!important;
 white-space:nowrap!important;flex:0 0 auto!important}
body .qz-dongwei .qz-dw-age b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;
 color:var(--ink2)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-age span{font-family:var(--sans)!important;font-size:5.8pt!important;color:var(--muted)!important}
body .qz-dongwei .qz-dw-bar{height:1mm!important;background:var(--paper-deep)!important}
body .qz-dongwei .qz-dw-bar i{display:block!important;height:100%!important;background:var(--fox)!important}
body .qz-dongwei .qz-dw-row.current .qz-dw-bar i{background:var(--fox-deep)!important}
body .qz-dongwei .qz-dw-stars{display:flex!important;flex-wrap:wrap!important;gap:.8mm 1.4mm!important;
 margin-top:auto!important;min-height:4.4mm!important;align-items:center!important}
body .qz-dongwei .qz-dw-stars span{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 line-height:1.5!important;color:var(--ink2)!important;border:.5pt solid var(--line2)!important;
 padding:.1mm 1.3mm!important;white-space:nowrap!important;background:#fff!important}
body .qz-dongwei .qz-dw-stars em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.2pt!important;
 font-weight:600!important;color:var(--faint)!important;letter-spacing:.08em!important;line-height:1.6!important}
body .qz-dongwei .qz-dw-maqian{display:grid!important;grid-template-columns:26mm minmax(0,1fr)!important;gap:3mm!important;
 align-items:start!important;padding:3mm 4mm!important;background:#FCFBF8!important;border-top:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-mq-k{font-size:6.4pt!important;padding-top:1.4mm!important}
body .qz-dongwei .qz-dw-mq-list{grid-template-columns:repeat(6,minmax(0,1fr))!important;gap:1px!important;
 background:var(--line)!important;border:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-mq{padding:1.8mm 2mm!important;font-size:7.8pt!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-mq b{font-weight:700!important;color:var(--ink)!important}
body .qz-dongwei .qz-dw-mq em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;color:var(--faint)!important}

/* ============================== 响应式 ============================== */
@media screen and (max-width:960px){
 body .qz-future--years .zwf-grid{grid-template-columns:1fr!important}
 body .qz-dongwei .qz-dw-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .qz-limits .qz-lm{grid-template-columns:14mm 24mm 1fr!important;row-gap:1.4mm!important;padding:3mm 4mm 3mm 12mm!important}
 body .qz-limits .qz-lm-pal,body .qz-limits .qz-lm-stars,body .qz-limits .qz-lm p{grid-column:1/-1!important}
 body .qz-yread .qz-yr-notes{display:flex!important}
}
@media screen and (max-width:760px){
 body .qz-strength{grid-template-columns:1fr!important}
 body .qz-dongwei .qz-dw-head{flex-wrap:wrap!important;gap:2mm 3mm!important}
 body .qz-dongwei .qz-dw-now{margin-left:0!important;align-items:flex-start!important;padding-left:0!important;border-left:0!important}
 body .qz-dongwei .qz-dw-grid{grid-template-columns:1fr!important}
 body .qz-dongwei .qz-dw-maqian{grid-template-columns:1fr!important}
 body .qz-yread .qz-yr-note{flex:1 1 100%!important;min-width:100%!important}
 body .qz-yread .qz-yr-head{grid-template-columns:9.4mm minmax(0,1fr)!important}
 body .qz-yread .qz-yr-yr{grid-column:2!important}
}
"""


_CN_DIGIT = {"零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5,
             "六": 6, "七": 7, "八": 8, "九": 9}
_WX_ZHI_BRANCH = {"子": "shui", "亥": "shui", "寅": "mu", "卯": "mu", "巳": "huo", "午": "huo",
                  "申": "jin", "酉": "jin", "辰": "tu", "戌": "tu", "丑": "tu", "未": "tu"}


def _qz_cn_int(s):
    s = (s or "").strip()
    if not s:
        return 0
    if "百" in s:
        a, b = s.split("百", 1)
        return (_CN_DIGIT.get(a, 1) if a else 1) * 100 + (_qz_cn_int(b) if b else 0)
    if "十" in s:
        a, b = s.split("十", 1)
        return (_CN_DIGIT.get(a, 1) if a else 1) * 10 + (_CN_DIGIT.get(b, 0) if b else 0)
    return sum(_CN_DIGIT.get(ch, 0) for ch in s)


def _qz_cn_num(s):
    s = (s or "").strip()
    if "点" in s:
        a, b = s.split("点", 1)
        frac = "".join(str(_CN_DIGIT.get(ch, 0)) for ch in b if ch in _CN_DIGIT)
        return float(("%d.%s" % (_qz_cn_int(a), frac)) if frac else _qz_cn_int(a))
    return float(_qz_cn_int(s))


def _qz_limits_v3(soup):
    """8.1 限段：宫内星拆五行签（保留原五列骨架，由 CSS 画岁序竖轨时间轴）。"""
    for row in soup.select(".qz-limits .qz-lm"):
        st = row.select_one(".qz-lm-stars")
        if st is None or st.select_one(".qz-lm-pst, .qz-lm-empty") is not None:
            continue
        raw = re.sub(r"^\s*宫内星\s*", "", txt(st)).strip()
        st.clear()
        st.append(soup_of("<i>宫内星</i>"))
        if not raw or raw in ("无星", "—", "-"):
            for node in frag('<span class="qz-lm-empty">无星</span>'):
                st.append(node)
            continue
        for part in re.split(r"[·・、,，]", raw):
            p = part.strip()
            if not p:
                continue
            m = re.match(r"^(太阳|太阴|木星|火星|土星|金星|水星|罗睺|计都|月孛|紫气)(.*)$", p)
            if m:
                nm, suf = m.group(1), m.group(2).strip()
                wxc, _e = _qz_star_wx(nm)
                chip = (f'<span class="qz-lm-pst {wxc}"><b>{esc(nm)}</b>'
                        + (f"<i>{esc(suf)}</i>" if suf else "") + "</span>")
            else:
                chip = f'<span class="qz-lm-pst"><b>{esc(p)}</b></span>'
            for node in frag(chip):
                st.append(node)


def _qz_yread_v3(soup):
    """8.2「XXXX 年具体怎么读」裸段落 → qz-yread 流年读法谱（对齐紫微 zw-yread 的七政专属版）。"""
    if soup.select_one(".qz-yread") is not None:
        return
    year = ""
    target = None
    for p in soup.select("p.source-p.point"):
        k = (p.get("data-k") or "").strip()
        if not k:
            k = txt(p.select_one(".p-label"))
        m = re.match(r"^\s*(\d{4})\s*年具体怎么读\s*$", k)
        if m:
            target = p
            year = m.group(1)
            break
    if target is None:
        return
    lbl = target.select_one(".p-label")
    if lbl is not None:
        lbl.extract()
    content = inner(target)
    extra_nodes = []
    sib = target.find_next_sibling()
    while sib is not None and sib.name == "p" and "source-p" in (sib.get("class") or []):
        stxt = txt(sib)
        if "正确姿势" in stxt or "姿势" in stxt:
            sib_html = inner(sib)
            sib_html = re.sub(r'<span class="p-label">(.*?)</span>', r'<b>\1</b>',
                              sib_html, count=1, flags=re.S)
            content += " " + sib_html
            extra_nodes.append(sib)
            sib = sib.find_next_sibling()
        else:
            break
    content = re.sub(r'<span class="p-label">.*?</span>', "", content, flags=re.S)
    sentences = [s.strip() for s in re.split(r"(?<=[。！？])", content) if s.strip()]
    if not sentences:
        return
    lead = ""
    groups = {"xiang": [], "xing": [], "ji": [], "zhu": []}
    risk_words = ("提醒", "守成", "扩张", "防", "忌", "别签", "别争", "别急",
                  "别硬", "别把", "不要", "慎")
    for s in sentences:
        plain = re.sub(r"<[^>]+>", "", s)
        if not lead and ("动点" in plain or "关键" in plain or "一句话" in plain):
            lead = s
            continue
        if "正确姿势" in plain or "姿势" in plain:
            s = re.sub(r'^\s*(?:<b>)?今?年的?正确姿势(?:</b>)?[：:]\s*', "", s)
            if s.strip():
                groups["xing"].append(s)
            continue
        if any(w in plain for w in risk_words):
            groups["ji"].append(s)
            continue
        if ("流年" in plain or "太岁" in plain or "小限" in plain or "洞微" in plain) and \
                any(w in plain for w in ("入", "回", "落", "在", "宫", "岁")):
            groups["xiang"].append(s)
            continue
        groups["zhu"].append(s)
    if not lead:
        if groups["xiang"]:
            lead = groups["xiang"].pop(0)
        else:
            lead = sentences[0]
    text_all = re.sub(r"<[^>]+>", "", content)
    chips = []
    m = re.search(r"太岁在([子丑寅卯辰巳午未申酉戌亥])(?:[（(]([^）)]*)[）)])?", text_all)
    if m:
        loc = re.split(r"[，,]", m.group(2) or "")[0].replace("本命", "").strip()
        chips.append("太岁 · " + m.group(1) + ((" · " + loc) if loc else ""))
    m = re.search(r"小限[^，。；]{0,14}", text_all)
    if m:
        chips.append(m.group(0).strip())
    m = re.search(r"(?:\d+\s*岁)?洞微[^，。；]{0,30}", text_all)
    if m:
        chips.append(m.group(0).split("——")[0].strip())
    m = re.search(r"流年\s*([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])", text_all)
    gz = m.group(1) if m else ""
    note_defs = [("xiang", "象", "盘面引动", "tone-xiang"),
                 ("xing", "行", "正确姿势", "tone-xing"),
                 ("ji", "忌", "守成提醒", "tone-ji"),
                 ("zhu", "注", "读法底账", "tone-zhu")]
    cards = []
    for key, seal, title, tone in note_defs:
        if not groups[key]:
            continue
        cards.append(
            f'<article class="qz-yr-note {tone}"><header><span class="qz-yr-nie">{seal}</span>'
            f'<b>{title}</b></header><p>{"".join(groups[key])}</p></article>')
    header = (
        '<header class="qz-yr-head"><span class="qz-yr-seal">读</span>'
        '<div class="qz-yr-tt"><em>流年读法</em>'
        f'<b>{esc(year)} 年具体怎么读</b></div>'
        f'<div class="qz-yr-yr"><b>{esc(year)}</b>'
        + (f"<span>{esc(gz)}</span>" if gz else "")
        + "</div></header>")
    chips_html = ('<div class="qz-yr-chips">' + "".join(f"<span>{esc(c)}</span>" for c in chips)
                  + "</div>") if chips else ""
    lead_html = (
        '<section class="qz-yr-lead"><span class="qz-yr-lseal">断</span>'
        f'<div class="qz-yr-lb"><em>一年定调</em><p>{lead}</p></div></section>') if lead else ""
    notes_html = ('<div class="qz-yr-notes">' + "".join(cards) + "</div>") if cards else ""
    node = soup_of(
        f'<div class="qz-yread" data-art="yearread">{header}{chips_html}{lead_html}{notes_html}</div>')
    if node is None:
        return
    target.replace_with(node)
    for n in extra_nodes:
        n.decompose()


def _qz_dongwei_v3(soup):
    """1.7 洞微百六限：左题签卡片墙 → 寿限谱（题头 + 比例寿限尺 + 十二限四列谱 + 马前神煞）。"""
    root = soup.select_one(".qz-dongwei")
    if root is None or "qz-dw3" in (root.get("class") or []):
        return
    rows = root.select(".qz-dw-row")
    if len(rows) < 6:
        return
    meta_txt = txt(soup.select_one(".meta-strip"))
    my = re.search(r"占期\s*(\d{4})", meta_txt)
    gy = re.search(r"生成时间\s*(\d{4})", meta_txt)
    age_now = None
    if my and gy:
        try:
            age_now = int(gy.group(1)) - int(my.group(1))
        except ValueError:
            age_now = None
    meta = []
    for r in rows:
        g_el = r.select_one(".qz-dw-gong")
        branch = txt(g_el.find("em")) if (g_el is not None and g_el.find("em") is not None) else ""
        name = (txt(g_el) if g_el is not None else "").replace(branch, "").strip()
        age_el = r.select_one(".qz-dw-age b")
        age_txt = txt(age_el)
        start = end = None
        if "至" in age_txt:
            a, b = age_txt.split("至", 1)
            start, end = _qz_cn_num(a), _qz_cn_num(b)
        meta.append({"row": r, "no": txt(r.select_one(".qz-dw-no")), "name": name,
                     "branch": branch, "age": age_txt, "start": start, "end": end})
    cur_idx = -1
    if age_now is not None:
        for i, m in enumerate(meta):
            if m["start"] is not None and m["end"] is not None and m["start"] <= age_now <= m["end"]:
                cur_idx = i
                break
    maqian = root.select_one(".qz-dw-maqian")
    if maqian is not None:
        maqian.extract()
    cur = meta[cur_idx] if cur_idx >= 0 else None
    now_html = ""
    if cur is not None:
        now_html = (f'<div class="qz-dw-now"><span>当前</span>'
                    f'<b>{esc(cur["no"])}限 · {esc(cur["name"])}（{esc(cur["branch"])}）</b>'
                    f'<em>{esc(cur["age"])}岁</em></div>')
    head = (
        '<header class="qz-dw-head"><aside class="qz-dw-rail">'
        '<span class="qz-dw-seal">洞</span>'
        '<div class="qz-dw-tt"><b>洞微百六限</b>'
        '<i>《星学大成》百六限起例 · 十二限 · 共一百点五年</i></div>'
        f'</aside>{now_html}</header>')
    # 寿限梯阶图：每限一根按 0–100.5 岁定位的横条，十二行自上而下排成阶梯
    tspan = 0.0
    for m in meta:
        if m["end"] is not None:
            tspan = max(tspan, m["end"])
    if tspan <= 0:
        tspan = 100.5
    ladder = soup_of('<div class="qz-dw-ladder"></div>')
    for i, m in enumerate(meta):
        row = m["row"]
        cls = list(row.get("class") or [])
        if i == cur_idx and "current" not in cls:
            cls.append("current")
        bwx = _WX_ZHI_BRANCH.get(m["branch"])
        if bwx and ("qz-wx-" + bwx) not in cls:
            cls.append("qz-wx-" + bwx)
        row["class"] = cls
        top = row.select_one(".qz-dw-top")
        age_el = row.select_one(".qz-dw-age")
        if top is not None and age_el is not None and age_el.parent is top:
            age_el.extract()
            top.insert_after(age_el)
        start = m["start"] if m["start"] is not None else 0.0
        end = m["end"] if m["end"] is not None else start + 1.0
        left = max(0.0, start / tspan * 100.0)
        width = max((end - start) / tspan * 100.0, 1.5)
        bar = row.select_one(".qz-dw-bar")
        if bar is not None:
            bar.clear()
            bi = soup_of(f'<i style="left:{left:.2f}%;width:{width:.2f}%"></i>')
            if bi is not None:
                bar.append(bi)
        if i == cur_idx and row.select_one(".qz-dw-cur") is None and top is not None:
            top.append(soup_of('<em class="qz-dw-cur">当前</em>'))
        ladder.append(row)
    ticks = (
        '<div class="qz-dw-axisline" aria-hidden="true">'
        '<span></span><span></span>'
        '<div class="qz-dw-ticks">'
        '<span style="left:0%">始</span><span style="left:20%">二十</span>'
        '<span style="left:40%">四十</span><span style="left:60%">六十</span>'
        '<span style="left:80%">八十</span><span style="left:100%">百岁</span>'
        '</div><span></span></div>')
    rcls = [c for c in (root.get("class") or []) if c != "qz-dw3"]
    root["class"] = rcls + ["qz-dw3"]
    root.clear()
    for node in frag(head + ticks):
        root.append(node)
    root.append(ladder)
    if maqian is not None:
        root.append(maqian)


CSS_V5 = r"""
/* ==========================================================================
   七政四余 v5（2026-12-19 第三轮反馈）：去卡片墙，全部改等高台账/对照表/梯阶谱
   —— 七政四余落宫改七行逐星档案台账；逐星强弱改等高台账行；近三年走向改横向对齐
   对照表；洞微百六限改十二行寿限梯阶图（共同 0–100.5 岁横轴）。
   ========================================================================== */

/* ============================== 1.2 / 1.3 逐星档案台账（等高七行，无大小格） ============================== */
body .qz-planets, body .qz-remainders{display:flex!important;flex-direction:column!important;gap:1px!important;
 background:var(--line)!important;padding:0!important}
body .qz-planets .qz-cap, body .qz-remainders .qz-cap{width:100%!important}
body .qz-planets .qz-planet, body .qz-remainders .qz-planet{display:grid!important;
 grid-template-columns:43mm 27mm minmax(0,1fr) 43mm!important;align-items:stretch!important;gap:0!important;
 padding:0!important;min-height:0!important;border:0!important;background:#fff!important;
 box-shadow:none!important;overflow:hidden!important}
body .qz-planets .qz-planet:nth-child(even), body .qz-remainders .qz-planet:nth-child(even){background:#FCFBF8!important}
body .qz-planets .qz-planet.is-lord{background:#FEFBF8!important;box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}
body .qz-planets .qz-planet.is-body:not(.is-lord){background:#FCFBF8!important;box-shadow:inset 2.4pt 0 0 var(--jade-deep)!important}
body .qz-planets .qz-planet header, body .qz-remainders .qz-planet header{display:flex!important;align-items:center!important;
 gap:1.2mm!important;padding:2.8mm 2.4mm!important;border:0!important;border-right:.5pt solid var(--line)!important;
 background:transparent!important}
body .qz-planets .qz-planet header::before, body .qz-remainders .qz-planet header::before{width:7.4mm!important;height:7.4mm!important;font-size:10pt!important}
body .qz-planets .qz-planet header b, body .qz-remainders .qz-planet header b{font-size:14.6pt!important;white-space:nowrap!important}
body .qz-planets .qz-planet .qz-lv{min-width:6.4mm!important;height:6.4mm!important;font-size:8.2pt!important}
body .qz-planets .qz-planet-tag{font-size:5.4pt!important;padding:.1mm 1mm!important}
body .qz-planets .qz-planet .qz-pos, body .qz-remainders .qz-planet .qz-pos{display:flex!important;align-items:center!important;
 gap:2mm!important;padding:2.8mm 2.6mm!important;border:0!important;border-right:.5pt solid var(--line)!important}
body .qz-planets .qz-planet .qz-pos b{font-size:18.4pt!important}
body .qz-remainders .qz-planet .qz-pos b{font-size:16.4pt!important}
body .qz-planets .qz-planet .qz-meta, body .qz-remainders .qz-planet .qz-meta{display:grid!important;
 grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:0 2.8mm!important;align-items:center!important;
 margin:0!important;padding:2.6mm 3.4mm!important;border:0!important;border-right:.5pt solid var(--line)!important;
 background:#FCFBF8!important}
body .qz-remainders .qz-planet .qz-meta{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .qz-planets .qz-planet .qz-meta span, body .qz-remainders .qz-planet .qz-meta span{display:flex!important;
 flex-direction:column!important;align-items:flex-start!important;gap:.7mm!important;padding:0!important;border:0!important}
body .qz-planets .qz-planet .qz-meta i, body .qz-remainders .qz-planet .qz-meta i{font-size:5.8pt!important;letter-spacing:.04em!important}
body .qz-planets .qz-planet .qz-meta b, body .qz-remainders .qz-planet .qz-meta b{font-size:8.8pt!important;line-height:1.3!important}
body .qz-planets .qz-planet .qz-note, body .qz-remainders .qz-planet .qz-note{display:flex!important;align-items:center!important;
 margin:0!important;padding:2.8mm 3.4mm!important;border:0!important;background:transparent!important;
 font-size:8.2pt!important;line-height:1.62!important;min-height:0!important}
body .qz-planets .qz-planet .qz-note i, body .qz-remainders .qz-planet .qz-note i{margin:0 1.6mm 0 0!important;white-space:nowrap!important}

/* ============================== 5.1 逐星强弱台账行（等高七行，无跨列大小） ============================== */
body .qz-strength{display:flex!important;flex-direction:column!important;gap:1px!important;background:var(--line)!important}
body .qz-strength .qz-cap{width:100%!important}
body .qz-strength .qz-st{position:relative!important;display:grid!important;
 grid-template-columns:42mm minmax(0,1fr) 50mm!important;align-items:stretch!important;gap:0!important;
 padding:0!important;min-height:0!important;border:0!important;background:#fff!important;
 box-shadow:none!important;overflow:hidden!important}
body .qz-strength .qz-st.strong{box-shadow:inset 2.4pt 0 0 var(--jade-deep)!important}
body .qz-strength .qz-st.weak{box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body .qz-strength .qz-st:not(.strong):not(.weak){box-shadow:inset 2.4pt 0 0 var(--ochre,#8E6220)!important}
body .qz-strength .qz-st::after{font-size:30pt!important;right:2mm!important;bottom:-3mm!important}
body .qz-strength .qz-st header{display:flex!important;flex-wrap:wrap!important;align-items:center!important;
 align-content:center!important;gap:1.2mm 1.6mm!important;padding:2.8mm 3mm!important;margin:0!important;
 border:0!important;border-right:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .qz-strength .qz-st.strong header{background:#F6FAF8!important}
body .qz-strength .qz-st.weak header{background:#FDF6F4!important}
body .qz-strength .qz-st header::before{width:7mm!important;height:7mm!important;font-size:9.8pt!important}
body .qz-strength .qz-st header b{font-size:14.6pt!important}
body .qz-strength .qz-st-gauge{flex:1 0 100%!important;order:5!important;margin-left:0!important;gap:.9mm!important}
body .qz-strength .qz-st-gauge i{width:2.6mm!important;height:2.6mm!important}
body .qz-strength .qz-st-stamp{margin-left:auto!important;font-size:8.4pt!important}
body .qz-strength .qz-st-body{display:flex!important;flex-direction:column!important;justify-content:center!important;
 gap:0!important;padding:2mm 3.4mm!important;border-right:.5pt solid var(--line)!important}
body .qz-strength .qz-st-row{display:grid!important;grid-template-columns:31mm minmax(0,1fr)!important;
 gap:2mm!important;align-items:baseline!important;padding:.85mm 0!important;
 border-bottom:.5pt dotted var(--line2)!important;font-size:8.4pt!important;line-height:1.62!important}
body .qz-strength .qz-st-row:last-child{border-bottom:0!important}
body .qz-strength .qz-st-sum{display:flex!important;flex-direction:column!important;justify-content:center!important;
 align-items:flex-start!important;gap:1.2mm!important;margin:0!important;padding:2.6mm 3.2mm!important;
 border:0!important;background:#FCFBF8!important;box-shadow:none!important}
body .qz-strength .qz-st.strong .qz-st-sum{background:#F6FAF8!important}
body .qz-strength .qz-st.weak .qz-st-sum{background:#FDF6F4!important}
body .qz-strength .qz-st-sum i{font-size:6.2pt!important;color:var(--fox-deep)!important}
body .qz-strength .qz-st-sum b{font-size:8.8pt!important;line-height:1.68!important}

/* ============================== 8.2 近三年走向 → 横向对齐对照表 ============================== */
body .qz-future--years .qz-fyears{display:flex!important;flex-direction:column!important;gap:1px!important;
 background:var(--line)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important}
body .qz-future--years .qz-fy-row{display:grid!important;gap:1px!important;background:var(--line)!important;
 align-items:stretch!important}
body .qz-future--years .qz-fy-col-2 .qz-fy-row{grid-template-columns:22mm repeat(2,minmax(0,1fr))!important}
body .qz-future--years .qz-fy-col-3 .qz-fy-row{grid-template-columns:22mm repeat(3,minmax(0,1fr))!important}
body .qz-future--years .qz-fy-col-4 .qz-fy-row{grid-template-columns:22mm repeat(4,minmax(0,1fr))!important}
body .qz-future--years .qz-fy-col-5 .qz-fy-row{grid-template-columns:22mm repeat(5,minmax(0,1fr))!important}
body .qz-future--years .qz-fy-lab{display:flex!important;flex-direction:column!important;justify-content:center!important;
 gap:.8mm!important;padding:2.4mm 2.6mm!important;background:#FCFBF8!important;border:0!important;min-width:0!important}
body .qz-future--years .qz-fy-lab b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.04em!important;line-height:1.35!important}
body .qz-future--years .qz-fy-lab i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.05em!important;color:var(--faint)!important;line-height:1.4!important}
body .qz-future--years .qz-fy-lhead{align-items:flex-start!important;gap:1.4mm!important;background:#F7F3EC!important}
body .qz-future--years .qz-fy-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:7.6mm!important;height:7.6mm!important;background:var(--fox-deep)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;line-height:1!important;
 transform:rotate(-2deg)!important}
body .qz-future--years .qz-fy-cell{display:flex!important;flex-direction:column!important;justify-content:center!important;
 padding:2.6mm 3.4mm!important;background:#fff!important;min-width:0!important;border:0!important}
body .qz-future--years .qz-fy-headrow .qz-fy-cell{background:#FCFBF8!important;padding:3mm 3.6mm 2.6mm!important}
body .qz-future--years .qz-fy-year{display:flex!important;align-items:baseline!important;gap:2.2mm!important}
body .qz-future--years .qz-fy-year b{font-family:var(--serif)!important;font-size:23pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important;letter-spacing:.01em!important}
body .qz-future--years .qz-fy-year span{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--ink)!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 padding:.2mm 1.6mm!important;line-height:1.5!important}
body .qz-future--years .qz-fy-palace{font-family:var(--serif)!important;font-size:10.2pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.5!important}
body .qz-future--years .qz-fy-xx{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
 color:var(--jade-deep)!important;line-height:1.5!important}
body .qz-future--years .qz-fy-stars{display:flex!important;flex-direction:column!important;gap:.9mm!important}
body .qz-future--years .qz-fy-stars .qz-fs{display:block!important;font-family:var(--serif)!important;
 font-size:8pt!important;font-weight:600!important;line-height:1.5!important;color:var(--ink2)!important;
 padding:.35mm 1.5mm!important;border:.5pt solid var(--line2)!important;background:#fff!important}
body .qz-future--years .qz-fy-readrow .qz-fy-cell{background:#FCFBF8!important}
body .qz-future--years .qz-fy-readrow .qz-rd-t{display:block!important;font-family:var(--serif)!important;
 font-size:8.5pt!important;font-weight:600!important;line-height:1.78!important;color:var(--ink2)!important}
body .qz-future--years .qz-fy-readrow .qz-rd-t > b:first-child{font-family:var(--serif)!important;
 font-size:9.6pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .qz-future--years .qz-fy-readrow .qz-rd-t b{color:var(--ink)!important;font-weight:700!important}

/* ============================== 1.7 洞微百六限 → 十二行寿限梯阶图 ============================== */
body .qz-dongwei .qz-dw-axisline{display:grid!important;grid-template-columns:30mm 22mm minmax(0,1fr) 32mm!important;
 gap:0 4mm!important;align-items:end!important;padding:1.6mm 4mm .4mm!important;background:#fff!important;
 border-bottom:.5pt solid var(--line)!important}
body .qz-dongwei .qz-dw-ticks{position:relative!important;height:5mm!important}
body .qz-dongwei .qz-dw-ticks span{position:absolute!important;bottom:.6mm!important;transform:translateX(-50%)!important;
 font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:700!important;letter-spacing:.04em!important;
 color:var(--faint)!important;white-space:nowrap!important}
body .qz-dongwei .qz-dw-ticks span:first-child{transform:none!important}
body .qz-dongwei .qz-dw-ticks span:last-child{transform:translateX(-100%)!important}
body .qz-dongwei .qz-dw-ladder{display:flex!important;flex-direction:column!important;gap:0!important;background:#fff!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-row{display:grid!important;
 grid-template-columns:30mm 22mm minmax(0,1fr) 32mm!important;gap:0 4mm!important;align-items:center!important;
 min-height:0!important;padding:2.4mm 4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important;box-shadow:none!important;overflow:visible!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-row:last-child{border-bottom:0!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-row:nth-child(even){background:#FCFBF8!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-row.current{background:#FDF8F4!important;
 box-shadow:inset 2.4pt 0 0 var(--fox-deep)!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-top{display:flex!important;align-items:baseline!important;gap:1.6mm!important;min-width:0!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-no{flex:0 0 auto!important;font-family:var(--serif)!important;font-size:11pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-gong{font-family:var(--serif)!important;font-size:12pt!important;
 font-weight:700!important;color:var(--ink)!important;line-height:1.4!important;letter-spacing:.03em!important;
 white-space:nowrap!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-gong em{font-style:normal!important;margin-left:1.2mm!important;
 font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:700!important;color:var(--qc,var(--muted))!important;
 border:.5pt solid var(--qb,var(--line2))!important;background:var(--qs,#fff)!important;
 padding:0 1.1mm!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-cur{margin-left:auto!important;font-style:normal!important;
 font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:700!important;letter-spacing:.06em!important;
 color:#fff!important;background:var(--fox-deep)!important;padding:.1mm 1.1mm!important;line-height:1.5!important;
 white-space:nowrap!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-age{margin-left:0!important;display:inline-flex!important;
 align-items:baseline!important;gap:.6mm!important;white-space:nowrap!important;flex:0 0 auto!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-age b{font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:700!important;color:var(--ink2)!important;line-height:1.4!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-age span{font-family:var(--sans)!important;font-size:5.8pt!important;color:var(--muted)!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-bar{position:relative!important;height:5mm!important;
 background:transparent!important;overflow:visible!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-bar::before{content:""!important;position:absolute!important;
 left:0!important;right:0!important;top:50%!important;height:.5pt!important;background:var(--line2)!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-bar i{position:absolute!important;top:50%!important;
 transform:translateY(-50%)!important;display:block!important;height:2.2mm!important;
 background:var(--ink2)!important;min-width:1.4mm!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-row.current .qz-dw-bar i{height:3mm!important;background:var(--fox-deep)!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-stars{display:flex!important;flex-wrap:wrap!important;gap:.8mm 1.4mm!important;
 margin:0!important;min-height:0!important;align-items:center!important;justify-content:flex-end!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-stars span{font-family:var(--serif)!important;font-size:7.8pt!important;
 font-weight:600!important;line-height:1.5!important;color:var(--ink2)!important;border:.5pt solid var(--line2)!important;
 padding:.1mm 1.3mm!important;white-space:nowrap!important;background:#fff!important}
body .qz-dongwei .qz-dw-ladder .qz-dw-stars em{font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.2pt!important;font-weight:600!important;color:var(--faint)!important;letter-spacing:.08em!important;line-height:1.6!important}

/* ============================== 响应式（台账/对照表/梯阶图） ============================== */
@media screen and (max-width:960px){
 body .qz-planets .qz-planet, body .qz-remainders .qz-planet{grid-template-columns:1fr 1fr!important}
 body .qz-planets .qz-planet header, body .qz-remainders .qz-planet header{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .qz-planets .qz-planet .qz-pos, body .qz-remainders .qz-planet .qz-pos{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .qz-planets .qz-planet .qz-meta, body .qz-remainders .qz-planet .qz-meta{grid-column:1/-1!important;border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .qz-planets .qz-planet .qz-note, body .qz-remainders .qz-planet .qz-note{grid-column:1/-1!important}
 body .qz-strength .qz-st{grid-template-columns:38mm minmax(0,1fr)!important}
 body .qz-strength .qz-st-sum{grid-column:1/-1!important;flex-direction:row!important;align-items:center!important;gap:2.4mm!important;border-top:.5pt solid var(--line)!important}
 body .qz-future--years .qz-fy-row{grid-template-columns:1fr!important}
 body .qz-future--years .qz-fy-lab{flex-direction:row!important;align-items:baseline!important;gap:2mm!important;background:#F7F3EC!important}
 body .qz-dongwei .qz-dw-axisline{grid-template-columns:26mm 1fr!important}
 body .qz-dongwei .qz-dw-ladder .qz-dw-row{grid-template-columns:26mm 22mm minmax(0,1fr)!important;row-gap:1mm!important}
 body .qz-dongwei .qz-dw-ladder .qz-dw-stars{grid-column:1/-1!important;justify-content:flex-start!important}
}
@media screen and (max-width:760px){
 body .qz-planets .qz-planet, body .qz-remainders .qz-planet{grid-template-columns:1fr!important}
 body .qz-planets .qz-planet .qz-pos, body .qz-remainders .qz-planet .qz-pos{border-right:0!important}
 body .qz-planets .qz-planet .qz-meta, body .qz-remainders .qz-planet .qz-meta{grid-template-columns:repeat(2,minmax(0,1fr))!important;row-gap:1.4mm!important}
 body .qz-strength .qz-st{grid-template-columns:1fr!important}
 body .qz-strength .qz-st header{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .qz-strength .qz-st-body{grid-template-columns:1fr!important;border-right:0!important}
 body .qz-strength .qz-st-row:nth-child(n+3){border-bottom:.5pt dotted var(--line2)!important}
 body .qz-dongwei .qz-dw-ladder .qz-dw-row{grid-template-columns:24mm 1fr!important}
 body .qz-dongwei .qz-dw-ladder .qz-dw-age{grid-column:2!important;justify-content:flex-end!important}
 body .qz-dongwei .qz-dw-ladder .qz-dw-bar, body .qz-dongwei .qz-dw-ladder .qz-dw-stars{grid-column:1/-1!important}
}
"""

CSS_V2 = CSS_V2 + "\n" + CSS_QZ_DONGWEI + "\n" + CSS_V3 + "\n" + CSS_V4 + "\n" + CSS_V5
