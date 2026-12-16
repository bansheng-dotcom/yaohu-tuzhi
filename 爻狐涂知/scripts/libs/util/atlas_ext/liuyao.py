# -*- coding: utf-8 -*-
"""六爻 专属图鉴扩展（第二轮设计整改）。

在原 bespoke 重排（_liuyao / _ly_v4_redesign / _ly_v6_polish / _ly_v7_polish）与
report_art.enrich 之后执行：只重排结构、换金标组件外壳，不改写原文事实与结论。
  - 8.1 趋吉（ly-lucky，原 3×3 图版）→ GOLD 双翼行动盘（board_html kind="ji"），保留五条原文；
  - 8.2 避凶（ly-avoid，原自建双翼盘）→ GOLD 双翼行动盘（board_html kind="bi"），保留四条原文；
  - 8.3 白话总结（plain-talk）→ section.bh-summary.art-derived（summary_html）；
  - 风险边界旧 def-list.bound → verdict-card.art-vc-plain + blockquote.art-note-line（risk_html）；
  - 空白格清零：旺衰七查偶数卡不再让末卡跨列留空、盘面影响总表奇数卡末张拉满、
    窄屏七级评级 / 卦谱行末格拉满（::after 白色补丁为零）。
"""
from ._common import (txt, inner, esc, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 01 六爻：第二轮整改（金标行动盘 / 白话总结 / 风险边界由 GOLD_UI_CSS 提供；此处只补空白格修复） ===== */

/* —— 1.4 旺衰七查：本盘偶数张卡（6 张）时取消末卡跨列，避免倒数第二行留空格 —— */
body .ly-strength.ly-str-even .ly-str:last-child{grid-column:auto!important}
body .ly-strength.ly-str-even .ly-str:nth-last-child(-n+2){border-bottom:0!important}

/* —— 1.5 盘面影响总表（zw-impact）：组内奇数张卡时末卡拉满整行，不留空格 —— */
body .zw-impact .zwi-grid > .zwi-card:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 7.2 十字诀：成立 / 不成立两栏条目数不等时等高伸展，较短一栏下方不留大块空白 —— */
body .ly-shijue{align-items:stretch!important}
body .ly-sj-group{display:flex!important;flex-direction:column!important}
body .ly-sj-group > .ly-sj-grid{flex:1 1 auto!important}
body .ly-sj-group .ly-sj-grid .ly-sj{flex:1 1 auto!important}

/* —— 窄屏：七级评级 4 列 × 7 格 → 末格跨两列补满；卦谱行补充信息整行铺满 —— */
@media screen and (max-width:760px){
 body .ly-grade-bar span:last-child{grid-column:span 2!important}
 body .ly-lrow .ly-chg,body .ly-lrow .ly-tags,body .ly-lrow .ly-img{grid-column:1/-1!important}
}
"""

_CN_NUM = {1: "一", 2: "两", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八"}


def _h3_sub(h3, fallback=""):
    if h3 is None:
        return fallback
    el = h3.select_one(".h3-s")
    t = txt(el) if el is not None else ""
    return t or fallback


def _is_board(el):
    return "art-board" in (el.get("class") or [])


def _board_lucky(soup):
    """8.1 趋吉：.ly-lucky（旧 3×3 图版）→ 金标双翼盘（保留 ly-lucky 根类与五条原文）。"""
    for el in list(soup.select(".ly-lucky")):
        if _is_board(el):
            continue
        items = []
        for lk in el.select(".ly-lk"):
            k = lk.select_one(".ly-lk-k")
            title = inner(k) if k is not None else ""
            main = lk.select_one(".ly-lk-main")
            body = inner(main) if main is not None else ""
            why = lk.select_one(".ly-lk-why")
            note = inner(why) if why is not None else ""
            if not title and not body:
                head = lk.select_one(".ly-lk-head")
                title = inner(head) if head is not None else ""
            if title or body or note:
                items.append({"title": title, "body": body, "note": note})
        if not items:
            continue
        sub = _h3_sub(el.find_previous("h3"), "五条，按盘面信号排优先级")
        html = board_html("ly-lucky", "ji", "趋吉", sub, items)
        if html:
            el.replace_with(soup_of(html))


def _board_avoid(soup):
    """8.2 避凶：.ly-avoid（原自建双翼盘）→ 金标双翼盘（保留 ly-avoid 根类与四条原文）。"""
    for el in list(soup.select(".ly-avoid")):
        if _is_board(el):
            continue
        items = []
        for av in el.select(".ly-av"):
            t = av.select_one(".ly-av-title")
            title = inner(t) if t is not None else ""
            b = av.select_one(".ly-av-b")
            body = inner(b) if b is not None else ""
            if not title and not body:
                head = av.select_one(".ly-av-head")
                title = inner(head) if head is not None else ""
            if title or body:
                items.append({"title": title, "body": body, "note": ""})
        if not items:
            continue
        cnt = len(items)
        sub = f"{_CN_NUM.get(cnt, str(cnt))}条，都对应具体结构"
        html = board_html("ly-avoid", "bi", "避凶", sub, items)
        if html:
            el.replace_with(soup_of(html))


def _summary(soup):
    """8.3 白话总结：趋吉避凶章内的 .plain-talk → section.bh-summary.art-derived（原文整段作 lead，不删改）。"""
    for pt in list(soup.select(".plain-talk")):
        h2 = pt.find_previous("h2")
        if h2 is None or "趋吉避凶" not in txt(h2):
            continue
        p = pt.find("p")
        lead = inner(p) if p is not None else inner(pt)
        if not lead:
            continue
        h3 = pt.find_previous("h3")
        num = ""
        if h3 is not None:
            n = h3.select_one(".h3-n")
            num = txt(n) if n is not None else ""
        sec = soup_of(summary_html(num or "8.3", lead, []))
        if sec is not None:
            pt.replace_with(sec)


def _risk_key(label):
    if "边界" in label:
        return "landing"
    return "default"


def _risk(soup):
    """风险边界：旧 div.def-list.bound → verdict-card.art-vc-plain + blockquote.art-note-line。"""
    for dl in list(soup.select("div.def-list.bound")):
        entries, disclaimer = [], ""
        for r in dl.select(".def-row"):
            k_el = r.select_one(".def-k")
            k = txt(k_el).strip() if k_el is not None else ""
            v_el = r.select_one(".def-v")
            vh = inner(v_el).strip() if v_el is not None else ""
            if not (k or vh):
                continue
            if "免责" in k:
                disclaimer = disclaimer or vh
                continue
            if k:
                entries.append({"label": k, "text": vh, "key": _risk_key(k)})
            else:
                entries.append({"text": vh})
        if not entries and not disclaimer:
            continue
        for node in frag(risk_html(entries, root_cls="", disclaimer=disclaimer)):
            dl.insert_before(node)
        dl.decompose()


def _blank_fixes(soup):
    """1.4 旺衰七查：偶数张卡时给根容器加 ly-str-even，取消末卡跨列（CSS_V2 生效）。"""
    for wrap in soup.select(".ly-strength"):
        cards = [c for c in wrap.find_all(recursive=False)
                 if "ly-str" in (c.get("class") or [])]
        if cards and len(cards) % 2 == 0:
            cls = list(wrap.get("class") or [])
            if "ly-str-even" not in cls:
                wrap["class"] = cls + ["ly-str-even"]


def polish(soup):
    _board_lucky(soup)
    _board_avoid(soup)
    _summary(soup)
    _risk(soup)
    _blank_fixes(soup)
