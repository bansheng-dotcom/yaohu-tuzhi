# -*- coding: utf-8 -*-
"""大六壬 v4 后置补齐（在 report_atlas 既有转换与 report_art.enrich 之后执行）。

- 趋吉避凶：9.1 趋吉 / 9.2 避凶按金标重做双翼行动盘（保留 lj-actions / lj-avoid 根类）；
  9.3 白话总结 → section.bh-summary.art-derived（保留全文与 <b>）；9.4 step-line 保留。
- 风险边界：独立 H2 风险边界 + verdict-card.art-vc-plain（附加根类 lj-bound）+ art-note-line。
- 空白格清零：zwi-grid / lj-gates / lj-cd-grid / pan-foot 奇数末项跨整行；at-options 改弹性换行。
"""
import re
from ._common import (txt, inner, esc, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 大六壬 v4：行动盘 / 风险边界 / 空白格清零 ===== */

/* —— 9.1 / 9.2 金标双翼行动盘（lj-actions / lj-avoid 仅作附加根类，压掉旧面板网格） —— */
body .lj-actions.art-board,body .lj-avoid.art-board{display:block!important;margin:3mm 0 5.6mm!important;
 padding:0!important;border:0!important;background:none!important;overflow:visible!important}
body .art-board .artb-note b{font-family:var(--sans)!important;font-size:7pt!important;font-weight:800!important;
 letter-spacing:.1em!important;color:var(--fox-deep)!important}
body .art-board--bi .artb-note b{color:var(--cinnabar)!important}

/* —— 1.6 盘面影响总表（通用 zw-impact / zwi-grid）：2 列网格奇数末张卡跨整行，不留空格 —— */
body .zwi-grid>.zwi-card:last-child:nth-child(odd){grid-column:1/-1!important;border-right:0!important}

/* —— 2.2 课体逐门判定 lj-gates：25 门奇数末项跨整行，不留空格 —— */
body .lj-gates>.lj-gate:last-child:nth-child(even){grid-column:1/-1!important}

/* —— 3.1-3.3 逐传详案 lj-cd-grid：5 行奇数末行跨整行，不留空格 —— */
body .lj-cd-grid>.lj-cd-row:last-child:nth-child(odd){grid-column:1/-1!important;border-right:0!important;
 border-top:.5pt solid var(--line)!important}

/* —— 1.1 课盘 pan-foot：5 条脚注奇数末条跨整行，不留空格 —— */
body figure.pan-card .pan-foot>span:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 分歧并列 at-options：改弹性换行，任意条数末行自动拉满，不留空格 —— */
body .at-options{display:flex!important;flex-wrap:wrap!important;gap:4.4mm 6mm!important}
body .at-options>.ato{flex:1 1 52mm!important;min-width:52mm!important}
body .at-options.cols2>.ato{flex:1 1 calc(50% - 3mm)!important;min-width:calc(50% - 3mm)!important}

@media screen and (max-width:760px){
 body .at-options>.ato,body .at-options.cols2>.ato{flex:1 1 100%!important;min-width:100%!important}
}
"""


def _h3_sub(h3):
    el = h3.select_one(".h3-s") if h3 is not None else None
    return txt(el) if el is not None else ""


def _hub_sub(h3, block, default):
    """行动盘中宫副题：保留原题头（b + span）与 H3 副题，不丢原话。"""
    sub = _h3_sub(h3)
    cap_b = block.select_one(".lj-cap b") if block is not None else None
    cap = block.select_one(".lj-cap span") if block is not None else None
    cap_title = txt(cap_b) if cap_b is not None else ""
    cap_sub = txt(cap) if cap is not None else ""
    if not sub:
        body = cap_sub or default
    elif not cap_sub or cap_sub in sub:
        body = sub
    else:
        head, sep, tail = cap_sub.partition(" —— ")
        if sep and head and head in sub:
            body = sub + " —— " + tail
        else:
            body = sub + " · " + cap_sub
    return (cap_title + " · " + body) if cap_title else body


def _boards(soup):
    """9.1 趋吉 / 9.2 避凶 → 金标双翼行动盘（保留 lj-actions / lj-avoid 根类）。"""
    for act in list(soup.select("div.lj-actions")):
        if "art-board" in (act.get("class") or []):
            continue
        h3 = act.find_previous("h3")
        hub_sub = _hub_sub(h3, act, "时机 · 形态 · 文本 · 场合 · 中人 —— 按盘面给的着力点")
        items = []
        for a in act.select(".lj-act"):
            k = txt(a.select_one(".lj-act-k"))
            main_el = a.select_one(".lj-act-main")
            why_el = a.select_one(".lj-act-why")
            main_html = inner(main_el) if main_el is not None else ""
            b = main_el.find("b") if main_el is not None else None
            if b is not None and txt(b):
                main_title = esc(txt(b))
                rest = re.sub(r"^\s*<b>.*?</b>", "", main_html, count=1, flags=re.S)
                body = re.sub(r"^[\s，,、；;：:。]+", "", rest).strip()
            else:
                main_title = esc(txt(main_el)) if main_el is not None else ""
                body = ""
            if k and body:
                title = esc(k) + " · " + main_title
            elif k:
                title = esc(k)
                body = main_title
            else:
                title = main_title
            note = ""
            if why_el is not None:
                why = re.sub(r"^\s*<i>\s*据\s*</i>\s*", "", inner(why_el)).strip()
                if why:
                    note = f"<b>据</b> · {why}"
            if title or body or note:
                items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        html = board_html("lj-actions", "ji", "趋吉", hub_sub, items)
        if html:
            act.replace_with(soup_of(html))

    for av in list(soup.select("div.lj-avoid")):
        if "art-board" in (av.get("class") or []):
            continue
        h3 = av.find_previous("h3")
        hub_sub = _hub_sub(h3, av, "逐条忌事与盘面依据 —— 触碰即败，不碰才有回旋")
        items = []
        for it in av.select(".lj-avoid-item"):
            b = it.select_one(".lj-avoid-b > b")
            p_el = it.select_one(".lj-avoid-b p")
            tag_el = it.select_one(".lj-avoid-tag")
            title = esc(txt(b)) if b is not None else ""
            body = inner(p_el) if p_el is not None else ""
            tag = txt(tag_el)
            note = tag if (tag and tag != "说明") else ""
            if title or body:
                items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        html = board_html("lj-avoid", "bi", "避凶", hub_sub, items)
        if html:
            av.replace_with(soup_of(html))


def _summary(soup):
    """9.3 白话总结 → section.bh-summary.art-derived（保留全文与 <b> 加粗）。"""
    h3 = None
    for h in soup.select("h3.source-sub"):
        n = h.select_one(".h3-n")
        if n is not None and txt(n) == "9.3":
            h3 = h
            break
    if h3 is None:
        return
    p = None
    extra = []
    s = h3.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        cls = s.get("class") or []
        if s.name == "section" and "bh-summary" in cls:
            return
        if p is None and s.name == "p" and "source-p" in cls:
            p = s
        elif p is not None and s.name == "p":
            extra.append(s)
        s = s.find_next_sibling()
    if p is None:
        return
    lead = inner(p)
    items = [inner(x) for x in extra if inner(x).strip()]
    sec = soup_of(summary_html("9.3", lead, items))
    if sec is None:
        return
    p.insert_before(sec)
    p.decompose()
    for x in extra:
        x.decompose()
    h3.decompose()


def _risk(soup):
    """独立 H2 风险边界 → verdict-card.art-vc-plain（附加根类 lj-bound）+ art-note-line。"""
    h2 = None
    for h in soup.find_all("h2"):
        t = h.select_one(".h2-t")
        if (txt(t) if t is not None else txt(h)).strip() == "风险边界":
            h2 = h
            break
    if h2 is None:
        return
    sibs = []
    s = h2.find_next_sibling()
    while s is not None and s.name != "h2":
        sibs.append(s)
        s = s.find_next_sibling()
    card = bq = None
    for n in sibs:
        cls = n.get("class") or []
        if n.name == "article" and "verdict-card" in cls:
            card = n
        elif n.name == "blockquote" and "art-note-line" in cls:
            bq = n
    if card is None:
        return
    head = "逐句落到本盘"
    hc = card.select_one(".vc-head")
    if hc is not None and txt(hc):
        head = txt(hc)
    entries = []
    body_el = card.select_one(".vc-body") or card
    for p in body_el.find_all("p", recursive=False):
        cls = p.get("class") or []
        pl = p.select_one(".p-label")
        if "source-p" not in cls and pl is None:
            continue
        if pl is not None:
            label = txt(pl)
            key = p.get("data-key") or "default"
            pl.extract()
            entries.append({"label": label, "text": inner(p).strip(), "key": key})
        else:
            val = inner(p).strip()
            if val:
                entries.append({"text": val})
    if not entries:
        return
    disclaimer = inner(bq) if bq is not None else ""
    nodes = [n for n in frag(risk_html(entries, root_cls="lj-bound",
                                       disclaimer=disclaimer, head=head))
             if getattr(n, "name", None)]
    if not nodes:
        return
    anchor = card
    for n in nodes:
        anchor.insert_before(n)
    for n in sibs:
        if getattr(n, "name", None):
            n.decompose()


def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    if soup is None:
        return soup
    _boards(soup)
    _summary(soup)
    _risk(soup)
    return soup
