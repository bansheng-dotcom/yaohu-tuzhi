# -*- coding: utf-8 -*-
"""梅花易数 v3 后置补齐（在 report_atlas 既有转换与 report_art.enrich 之后执行）。

- 趋吉避凶：9.1 / 9.2 按金标重做双翼行动盘（保留 mh-actions / mh-avoid 根类）；
  9.3 原 plain-talk → section.bh-summary.art-derived（保留全文与 <b>）；9.4 step-line 保留。
- 风险边界：原 H2 趋吉避凶内的 H3「风险边界」提升为独立 H2，下接 verdict-card（根类 mh-bound）
  + art-note-line，卷目同步重排。
- 空白格清零：mh-hexes / mh-ty-facts / mh-watch / mh-dv-grid / mh-nums / mh-ticks 末行拉满，
  art-toc-list 奇数末项跨整行，mh-grade-bar 窄屏 flex 拉满。
"""
import re
from ._common import (txt, inner, esc, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 梅花 v3：行动盘 / 空白格清零 / 卷目补齐 ===== */

/* —— 9.1 / 9.2 金标双翼行动盘（mh-actions / mh-avoid 仅作附加根类，压掉旧面板网格） —— */
body .mh-actions.art-board,body .mh-avoid.art-board{display:block!important;margin:3mm 0 5.6mm!important;
 padding:0!important;border:0!important;background:none!important;overflow:visible!important}

/* —— 1.2 五卦全字段 mh-hexes：7 张卡改 flex 自动铺满（首行 5 + 次行 2 拉伸），不留空格 —— */
body .mh-hexes{display:flex!important;flex-wrap:wrap!important;gap:1px!important}
body .mh-hexes .mh-cap{flex:0 0 100%!important}
body .mh-hexes .mh-hex{flex:1 1 calc(20% - 1px)!important;min-width:0!important}

/* —— 1.3 体用卦气 mh-ty-facts：7 条末项跨 2 列拉满 —— */
body .mh-ty-facts .mh-tf:last-child:nth-child(odd){grid-column:1/-1!important;border-right:0!important}

/* —— 3.5 错综复三观 mh-watch：4 卡改 flex 两列自动拉满，消除 auto-fit 末行空白 —— */
body .mh-watch{display:flex!important;flex-wrap:wrap!important;gap:1px!important}
body .mh-watch .mh-cap{flex:0 0 100%!important}
body .mh-watch .mh-w{flex:1 1 calc(50% - 1px)!important;min-width:0!important}

/* —— 流派分歧 mh-dv-grid：2 / 3 / 4 卡均不留空白格 —— */
body .mh-dv-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important}
body .mh-dv-grid .mh-dv{flex:1 1 calc(50% - 1px)!important;min-width:0!important}

/* —— 8.1 应期三法 mh-nums / 8.3 观察刻度 mh-ticks：奇数末项跨整行 —— */
body .mh-nums .mh-num:last-child:nth-child(even){grid-column:1/-1!important}
body .mh-ticks .mh-tick:last-child:nth-child(even){grid-column:1/-1!important}

/* —— 1.5 盘面影响总表（通用 zw-impact / zwi-grid）：2 列网格奇数末张卡跨整行，不留空格 —— */
body .zwi-grid>.zwi-card:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 卷目：新增「风险边界」后 13 项，奇数末项跨整行，不留空格 —— */
body .art-toc-list>.art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 窄屏 —— */
@media screen and (max-width:760px){
  body .mh-hexes .mh-hex,body .mh-watch .mh-w,body .mh-dv-grid .mh-dv{flex:1 1 100%!important}
  body .mh-grade-bar{display:flex!important;flex-wrap:wrap!important}
  body .mh-grade-bar span{flex:1 1 calc(25% - 1px)!important}
}
"""


def _h3_sub(h3):
    el = h3.select_one(".h3-s") if h3 is not None else None
    return txt(el) if el is not None else ""


def _hub_sub(h3, block, default):
    """行动盘中宫副题：保留原题头（b + span）与 H3 副题，不丢原话。"""
    sub = _h3_sub(h3)
    cap_b = block.select_one(".mh-cap b") if block is not None else None
    cap = block.select_one(".mh-cap span") if block is not None else None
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
    """9.1 趋吉 / 9.2 避凶 → 金标双翼行动盘（保留 mh-actions / mh-avoid 根类）。"""
    for act in list(soup.select("div.mh-actions")):
        if "art-board" in (act.get("class") or []):
            continue
        h3 = act.find_previous("h3")
        hub_sub = _hub_sub(h3, act, "按盘面信号排优先级 —— 每条附「据」")
        items = []
        for a in act.select(".mh-act"):
            main_el = a.select_one(".mh-act-main")
            why_el = a.select_one(".mh-act-why")
            main_html = inner(main_el) if main_el is not None else ""
            b = main_el.find("b") if main_el is not None else None
            if b is not None and txt(b):
                title = esc(txt(b))
                rest = re.sub(r"^\s*<b>.*?</b>", "", main_html, count=1, flags=re.S)
                body = re.sub(r"^\s*[：:]\s*", "", rest).strip()
            else:
                title = esc(txt(main_el)) if main_el is not None else ""
                body = ""
            note = ""
            if why_el is not None:
                why = re.sub(r"<i>\s*据\s*</i>", "", inner(why_el)).strip()
                if why:
                    note = f"<b>据</b> · {why}"
            if title or body or note:
                items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        html = board_html("mh-actions", "ji", "趋吉", hub_sub, items)
        if html:
            act.replace_with(soup_of(html))

    for av in list(soup.select("div.mh-avoid")):
        if "art-board" in (av.get("class") or []):
            continue
        h3 = av.find_previous("h3")
        hub_sub = _hub_sub(h3, av, "逐条忌事与盘面依据 —— 触碰即败，不碰才有回旋")
        items = []
        for it in av.select(".mh-avoid-item"):
            b = it.select_one(".mh-avoid-b > b")
            tag_el = it.select_one(".mh-avoid-tag")
            p_el = it.select_one(".mh-avoid-b p")
            title = esc(txt(b)) if b is not None else ""
            tag = txt(tag_el) if tag_el is not None else ""
            phtml = inner(p_el) if p_el is not None else ""
            if not phtml:
                phtml = inner(it.select_one(".mh-avoid-b")) if it.select_one(".mh-avoid-b") is not None else ""
            if tag and phtml:
                body = f"<b>{esc(tag)}</b>：{phtml}"
            elif tag:
                body = f"<b>{esc(tag)}</b>"
            else:
                body = phtml
            if title or body:
                items.append({"title": title, "body": body, "note": ""})
        if not items:
            continue
        html = board_html("mh-avoid", "bi", "避凶", hub_sub, items)
        if html:
            av.replace_with(soup_of(html))


def _summary(soup):
    """9.3 白话总结：plain-talk + 其后段落 → section.bh-summary.art-derived（全文保留）。"""
    h3 = None
    for h in soup.select("h3.source-sub"):
        n = h.select_one(".h3-n")
        if n is not None and txt(n) == "9.3":
            h3 = h
            break
    if h3 is None:
        return
    pt = None
    extra = []
    s = h3.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        cls = s.get("class") or []
        if s.name == "section" and "bh-summary" in cls:
            return
        if "plain-talk" in cls:
            pt = s
        elif pt is not None and s.name == "p":
            extra.append(s)
        s = s.find_next_sibling()
    if pt is None:
        return
    p0 = pt.find("p")
    lead = inner(p0) if p0 is not None else inner(pt)
    items = [inner(p) for p in extra if inner(p).strip()]
    sec = soup_of(summary_html("9.3", lead, items))
    if sec is None:
        return
    pt.insert_before(sec)
    pt.decompose()
    for p in extra:
        p.decompose()


def _risk(soup):
    """趋吉避凶内的 H3「风险边界」→ 独立 H2 风险边界 + verdict-card（根类 mh-bound）+ 原免责。"""
    h3 = None
    for h in soup.select("h3.source-sub"):
        t_el = h.select_one(".h3-t")
        tt = txt(t_el) if t_el is not None else txt(h)
        if tt == "风险边界":
            h3 = h
            break
    if h3 is None:
        return
    card = bq = None
    junk = []
    s = h3.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        cls = s.get("class") or []
        if s.name == "article" and "verdict-card" in cls:
            card = s
        elif s.name == "blockquote" and "art-note-line" in cls:
            bq = s
        junk.append(s)
        s = s.find_next_sibling()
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
    h2_new = soup_of('<h2><span class="h2-t">风险边界</span></h2>')
    nodes = [h2_new]
    nodes += [n for n in frag(risk_html(entries, root_cls="mh-bound",
                                        disclaimer=disclaimer, head=head))
              if getattr(n, "name", None)]
    for n in nodes:
        h3.insert_before(n)
    h3.decompose()
    for n in junk:
        if getattr(n, "name", None):
            n.decompose()


def _sync_toc(soup):
    """H2 数量变化后重排卷目（编号 / 链接 / 「共 N 节」同步），H2 id 顺排。"""
    page = soup.select_one(".page")
    toc = soup.select_one("nav.art-toc")
    if page is None or toc is None:
        return
    h2s = [h for h in page.find_all("h2") if h.get_text(" ", strip=True)]
    if not h2s:
        return
    items = []
    for i, h in enumerate(h2s, 1):
        h["id"] = "art-sec-%02d" % i
        t_el = h.select_one(".h2-t")
        title = txt(t_el) if t_el is not None else txt(h)
        items.append(
            f'<li class="art-toc-item"><a href="#{h["id"]}">'
            f'<span class="art-toc-no">{i:02d}</span>'
            f'<span class="art-toc-t">{esc(title)}</span></a></li>')
    lst = toc.select_one(".art-toc-list")
    if lst is not None:
        new_ol = soup_of('<ol class="art-toc-list">' + "".join(items) + "</ol>")
        if new_ol is not None:
            lst.replace_with(new_ol)
    em = toc.select_one(".art-toc-h em")
    if em is not None:
        old = txt(em)
        em.string = re.sub(r"共\s*\d+\s*节", "共 %d 节" % len(h2s), old)


def polish(soup):
    """由 report_atlas.apply() 在通用 TRANSFORMS 与 report_art.enrich 之后调用。"""
    if soup is None:
        return soup
    _boards(soup)
    _summary(soup)
    _risk(soup)
    _sync_toc(soup)
    return soup
