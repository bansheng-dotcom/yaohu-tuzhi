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


# ================= 色彩升级（v3）：五行三色令牌 + 暖纸层次 + 语义色 =================
_TRI_WX = {"乾": "jin", "兑": "jin", "離": "huo", "离": "huo", "震": "mu", "巽": "mu", "坎": "shui", "艮": "tu", "坤": "tu"}
_WXC = {"木": "mu", "火": "huo", "土": "tu", "金": "jin", "水": "shui"}


def _mh_add(el, c):
    cs = list(el.get("class") or [])
    if c not in cs:
        cs.append(c)
    el["class"] = cs


def _mh_color(soup):
    import re as _re
    for cell in soup.select(".mh-pan .g5-cell"):
        sub = txt(cell.select_one(".g5-sub"))
        m = _re.findall(r"[乾兑离離震巽坎艮坤]", sub)
        if len(m) >= 2:
            _mh_add(cell, "wx-" + _TRI_WX[m[0]])
            _mh_add(cell, "wx2-" + _TRI_WX[m[1]])
    for cell in soup.select(".mh-hex"):
        sub = txt(cell.select_one(".mh-hex-sub"))
        m = _re.findall(r"[乾兑离離震巽坎艮坤]", sub)
        if len(m) >= 2:
            _mh_add(cell, "wx-" + _TRI_WX[m[0]])
            _mh_add(cell, "wx2-" + _TRI_WX[m[1]])
    for side in soup.select(".mh-tiyong .mh-side"):
        sm = side.select_one("small")
        wx = _WXC.get(txt(sm)[:1]) if sm is not None else None
        if wx:
            _mh_add(side, "wx-" + wx)
    for ci in soup.select(".mh-camp-grid .mh-ci"):
        iel = ci.find("i")
        wx = _WXC.get(txt(iel)[:1]) if iel is not None else None
        if wx:
            _mh_add(ci, "wx-" + wx)


_polish_base = polish


def polish(soup):
    orig = soup
    res = _polish_base(soup)
    tgt = res if (res is not None and res is not orig) else orig
    try:
        _mh_color(tgt)
    except Exception:
        pass
    return tgt


CSS_V3 = r"""
/* ===== 梅花 v3 色彩升级：五行三色令牌（学金标）+ 暖纸层次 + 语义色 ===== */
body .wx-mu{--wxc:var(--wx-mu-c);--wxs:var(--wx-mu-s);--wxb:var(--wx-mu-b)}
body .wx-huo{--wxc:var(--wx-huo-c);--wxs:var(--wx-huo-s);--wxb:var(--wx-huo-b)}
body .wx-tu{--wxc:var(--wx-tu-c);--wxs:var(--wx-tu-s);--wxb:var(--wx-tu-b)}
body .wx-jin{--wxc:var(--wx-jin-c);--wxs:var(--wx-jin-s);--wxb:var(--wx-jin-b)}
body .wx-shui{--wxc:var(--wx-shui-c);--wxs:var(--wx-shui-s);--wxb:var(--wx-shui-b)}
body .wx2-mu{--wx2c:var(--wx-mu-c);--wx2s:var(--wx-mu-s);--wx2b:var(--wx-mu-b)}
body .wx2-huo{--wx2c:var(--wx-huo-c);--wx2s:var(--wx-huo-s);--wx2b:var(--wx-huo-b)}
body .wx2-tu{--wx2c:var(--wx-tu-c);--wx2s:var(--wx-tu-s);--wx2b:var(--wx-tu-b)}
body .wx2-jin{--wx2c:var(--wx-jin-c);--wx2s:var(--wx-jin-s);--wx2b:var(--wx-jin-b)}
body .wx2-shui{--wx2c:var(--wx-shui-c);--wx2s:var(--wx-shui-s);--wx2b:var(--wx-shui-b)}

/* 题首：暖纸渐变 + 发丝线 */
body figure.pan-card .pan-cap.mh-cap,body .mh-cap.mh-cap.mh-cap{background:linear-gradient(90deg,#FCFAF6 0,#fff 72%)!important;border-bottom:.5pt solid var(--line2)!important}
body .mh-cap b{color:var(--ink)!important}

/* 五卦盘：五行染卦画（上三爻上卦色 / 下三爻下卦色）+ 暖纸本卦 */
body .mh-pan .g5-grid{gap:.5pt!important;background:var(--line2)!important;padding:0!important}
body .mh-pan .g5-cell{background:#fff!important;border:0!important;border-top:2pt solid var(--wxc,var(--line2))!important}
body .mh-pan .g5-cell.key{background:linear-gradient(180deg,#FFFDF9 0,#FDF7F0 100%)!important;border-top-color:var(--fox-deep)!important}
body .mh-pan .g5-hero{color:var(--wxc,var(--ink))!important}
body .mh-pan .g5-k{color:var(--muted)!important}
body .mh-pan .g5-cell .pn-yao i:nth-child(-n+3) b{background:var(--wxc,var(--ink))!important}
body .mh-pan .g5-cell .pn-yao i:nth-child(n+4) b{background:var(--wx2c,var(--ink))!important}

/* 五卦全字段：卦名五行色 + 上/下卦爻色 + 本卦暖纸 */
body .mh-hex{background:linear-gradient(180deg,#fff 0,#FCFBF8 100%)!important;border-color:var(--line2)!important}
body .mh-hex:first-child{background:linear-gradient(180deg,#FFFDF9 0,#FDF7F0 100%)!important;box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
body .mh-hex .mh-hex-name{color:var(--wxc,var(--ink))!important}
body .mh-hex .mh-hex-k{color:var(--muted)!important}
body .mh-hex .mh-hex-wx{color:var(--muted)!important;border-color:var(--wxb,var(--line2))!important;background:var(--wxs,#fff)!important}
body .mh-hex .mh-fig .mh-tri:first-child .mh-yao{background:var(--wxc,var(--ink))!important}
body .mh-hex .mh-fig .mh-tri:last-child .mh-yao{background:var(--wx2c,var(--ink))!important}
body .mh-hex .mh-fig .mh-tri:first-child .mh-yao.yin{background:linear-gradient(90deg,var(--wxc,var(--ink)) 0 42%,transparent 42% 58%,var(--wxc,var(--ink)) 58% 100%)!important}
body .mh-hex .mh-fig .mh-tri:last-child .mh-yao.yin{background:linear-gradient(90deg,var(--wx2c,var(--ink)) 0 42%,transparent 42% 58%,var(--wx2c,var(--ink)) 58% 100%)!important}

/* 体用：体/用卦五行浅底 + 五行字色（保留体青玉/用朱砂顶线语义） */
body .mh-tiyong .mh-side{background:var(--wxs,#fff)!important}
body .mh-tiyong .mh-side b{color:var(--wxc,var(--ink))!important}
body .mh-tiyong .mh-side b small{color:var(--wxc,var(--muted))!important;font-weight:700!important}
body .mh-tiyong .mh-rel.xiong{background:#FDF6F4!important;box-shadow:inset 0 0 0 .5pt #F3D4CE!important}
body .mh-tiyong .mh-rel.xiong b{color:var(--cinnabar)!important}
body .mh-tiyong .mh-rel.xiong em{color:var(--cinnabar)!important}

/* 体党/用党：成员条五行左缘 + 五行字色 */
body .mh-camp-grid .mh-camp-col{background:#fff!important}
body .mh-camp-grid .mh-ci{box-shadow:inset 2pt 0 0 var(--wxc,var(--line2))!important;padding-left:2mm!important;background:linear-gradient(90deg,var(--wxs,#fff) 0,#fff 44%)!important}
body .mh-camp-grid .mh-ci b{color:var(--wxc,var(--ink))!important}
body .mh-camp-grid .mh-ci i{color:var(--wxc,var(--muted))!important;font-weight:700!important}
"""

CSS_V2 = CSS_V2 + CSS_V3


CSS_V4 = r"""
/* ===== 梅花 v4 卦象五行配色加强：本卦卦名亦取五行色；五行签显色；吉向体用青玉；卦名前五行色方点 ===== */
body .pn-gua5 .g5-cell.key .g5-hero,body .mh-pan .g5-cell.key .g5-hero{color:var(--wxc,var(--ink))!important}
body .mh-hex.mh-hex:first-child .mh-hex-name,body .mh-hex:first-child .mh-hex-name{color:var(--wxc,var(--ink))!important}
body .mh-hex .mh-hex-name::before{content:""!important;display:inline-block!important;width:1.6mm!important;height:1.6mm!important;
 background:var(--wxc,var(--line2))!important;margin-right:1.8mm!important;vertical-align:.12em!important}
body .mh-hex .mh-hex-wx{color:var(--wxc,var(--muted))!important;border-color:var(--wxb,var(--line2))!important;
 background:var(--wxs,#fff)!important;font-weight:700!important;font-style:normal!important}
body .mh-hex .mh-hex-sub{color:var(--muted)!important}
body .mh-tiyong .mh-rel:not(.xiong){background:#F5FAF8!important;box-shadow:inset 0 0 0 .5pt #CFE7DD!important}
body .mh-tiyong .mh-rel:not(.xiong) b{color:var(--jade-deep)!important}
body .mh-tiyong .mh-rel:not(.xiong) em{color:var(--jade-deep)!important}
body .mh-pan .g5-cell .g5-sub{color:var(--muted)!important}
"""

CSS_V2 = CSS_V2 + CSS_V4


# ================= 梅花 v5 专属典藏五色：矿石低饱和五行色带 + 卡片色签（替换刺眼基础色） =================
CSS_V5 = r"""
/* ===== 梅花 v5 典藏五色：梅花组件内以矿石/国画颜料色替代全局高饱和五行色 =====
   木=松青 #3E6E57  火=朱砂 #B0473A  土=赭石 #96724A  金=古金 #9C7D3C  水=黛青 #44617F */
body .mh-pan .wx-mu,body .mh-hex.wx-mu,body .mh-side.wx-mu,body .mh-ci.wx-mu,body .mh-tiyong .wx-mu,body .mh-camp-grid .wx-mu{
 --wxc:#3E6E57!important;--wxs:#EAF3EE!important;--wxb:#B9D4C6!important}
body .mh-pan .wx-huo,body .mh-hex.wx-huo,body .mh-side.wx-huo,body .mh-ci.wx-huo,body .mh-tiyong .wx-huo,body .mh-camp-grid .wx-huo{
 --wxc:#B0473A!important;--wxs:#FBECE8!important;--wxb:#E8C2BA!important}
body .mh-pan .wx-tu,body .mh-hex.wx-tu,body .mh-side.wx-tu,body .mh-ci.wx-tu,body .mh-tiyong .wx-tu,body .mh-camp-grid .wx-tu{
 --wxc:#96724A!important;--wxs:#F7EFE4!important;--wxb:#DFC9AE!important}
body .mh-pan .wx-jin,body .mh-hex.wx-jin,body .mh-side.wx-jin,body .mh-ci.wx-jin,body .mh-tiyong .wx-jin,body .mh-camp-grid .wx-jin{
 --wxc:#9C7D3C!important;--wxs:#F8F1DF!important;--wxb:#E0D0A4!important}
body .mh-pan .wx-shui,body .mh-hex.wx-shui,body .mh-side.wx-shui,body .mh-ci.wx-shui,body .mh-tiyong .wx-shui,body .mh-camp-grid .wx-shui{
 --wxc:#44617F!important;--wxs:#EAF0F6!important;--wxb:#C1D0E0!important}
body .mh-pan .wx2-mu,body .mh-hex.wx2-mu{--wx2c:#3E6E57!important;--wx2s:#EAF3EE!important;--wx2b:#B9D4C6!important}
body .mh-pan .wx2-huo,body .mh-hex.wx2-huo{--wx2c:#B0473A!important;--wx2s:#FBECE8!important;--wx2b:#E8C2BA!important}
body .mh-pan .wx2-tu,body .mh-hex.wx2-tu{--wx2c:#96724A!important;--wx2s:#F7EFE4!important;--wx2b:#DFC9AE!important}
body .mh-pan .wx2-jin,body .mh-hex.wx2-jin{--wx2c:#9C7D3C!important;--wx2s:#F8F1DF!important;--wx2b:#E0D0A4!important}
body .mh-pan .wx2-shui,body .mh-hex.wx2-shui{--wx2c:#44617F!important;--wx2s:#EAF0F6!important;--wx2b:#C1D0E0!important}

/* 五卦盘：卦画用典藏五色；每格顶缘取上卦色；本卦格暖纸底但顶缘仍取上卦色 */
body .mh-pan .g5-cell{border-top:2pt solid var(--wxc,#3F3B36)!important;background:#FFFEFC!important}
body .mh-pan .g5-cell.key{background:linear-gradient(180deg,#FFFDF9 0,#FDF8F1 100%)!important;border-top-color:var(--wxc,var(--fox-deep))!important;box-shadow:inset 0 0 0 .5pt var(--wxb,#F0E2D2)!important}
body .mh-pan .g5-hero,body .mh-pan .g5-cell.key .g5-hero{color:var(--wxc,#1C1916)!important}
body .mh-pan .g5-cell .pn-yao i:nth-child(-n+3) b{background:var(--wxc,#1C1916)!important;border-radius:.4mm!important}
body .mh-pan .g5-cell .pn-yao i:nth-child(n+4) b{background:var(--wx2c,#1C1916)!important;border-radius:.4mm!important}

/* 五卦全字段：卡片顶缘取上卦色；上/下卦爻线分别用上/下卦色；本卦卡暖纸不抢色 */
body .mh-hex{border-top:2pt solid var(--wxc,#3F3B36)!important;background:#FFFEFC!important;box-shadow:inset 0 0 0 .5pt var(--line)!important}
body .mh-hex.mh-hex:first-child,body .mh-hex.mh-hex:first-of-type{background:linear-gradient(180deg,#FFFDF9 0,#FDF8F1 100%)!important;box-shadow:inset 0 0 0 .5pt var(--wxb,#EFE1D0)!important}
body .mh-hex .mh-hex-name,body .mh-hex.mh-hex:first-child .mh-hex-name,body .mh-hex.mh-hex:first-of-type .mh-hex-name{color:var(--wxc,#1C1916)!important}
body .mh-hex .mh-hex-k{color:var(--muted)!important}
body .mh-hex.mh-hex:first-child .mh-hex-k,body .mh-hex.mh-hex:first-of-type .mh-hex-k{color:var(--fox-deep)!important}
body .mh-hex .mh-hex-wx{color:var(--wxc,#96724A)!important;border:.5pt solid var(--wxb,#E0D0A4)!important;
 background:var(--wxs,#F8F1DF)!important;font-weight:700!important;font-style:normal!important;border-radius:.8mm!important;padding:.2mm 1.4mm!important}
body .mh-hex .mh-fig .mh-tri:first-child .mh-yao{background:var(--wxc,#1C1916)!important;border-radius:.4mm!important}
body .mh-hex .mh-fig .mh-tri:last-child .mh-yao{background:var(--wx2c,#1C1916)!important;border-radius:.4mm!important}
body .mh-hex .mh-fig .mh-tri:first-child .mh-yao.yin{background:linear-gradient(90deg,var(--wxc,#1C1916) 0 42%,transparent 42% 58%,var(--wxc,#1C1916) 58% 100%)!important}
body .mh-hex .mh-fig .mh-tri:last-child .mh-yao.yin{background:linear-gradient(90deg,var(--wx2c,#1C1916) 0 42%,transparent 42% 58%,var(--wx2c,#1C1916) 58% 100%)!important}

/* 体用 / 体党用党：沿用典藏五色浅底与字色 */
body .mh-tiyong .mh-side{background:var(--wxs,#fff)!important;box-shadow:inset 0 0 0 .5pt var(--wxb,var(--line))!important}
body .mh-tiyong .mh-side b{color:var(--wxc,#1C1916)!important}
body .mh-tiyong .mh-side b small{color:var(--wxc,#6E6A64)!important;font-weight:700!important}
body .mh-camp-grid .mh-ci{box-shadow:inset 2.2pt 0 0 var(--wxc,#96724A)!important;background:linear-gradient(90deg,var(--wxs,#fff) 0,#FFFEFC 46%)!important}
body .mh-camp-grid .mh-ci b{color:var(--wxc,#1C1916)!important}
body .mh-camp-grid .mh-ci i{color:var(--wxc,#6E6A64)!important;font-weight:700!important}
"""

CSS_V2 = CSS_V2 + CSS_V5


# ================= 梅花 v6 明丽五色：提高五色辨识度（翠/朱/赭/金/青）+ 五卦盘五行图例 =================
_mh_color_v5 = _mh_color


def _mh_color(soup):
    _mh_color_v5(soup)
    try:
        pan = soup.select_one(".mh-pan")
        if pan is not None and pan.select_one(".mh-wx-legend") is None:
            legend = soup_of(
                '<div class="mh-wx-legend"><b>五行色</b>'
                '<span class="wx-mu"><i></i>木 · 松翠</span>'
                '<span class="wx-huo"><i></i>火 · 朱砂</span>'
                '<span class="wx-tu"><i></i>土 · 赭褐</span>'
                '<span class="wx-jin"><i></i>金 · 明金</span>'
                '<span class="wx-shui"><i></i>水 · 石青</span></div>')
            if legend is not None:
                grid = pan.select_one(".g5-grid")
                if grid is not None:
                    grid.insert_after(legend)
                else:
                    pan.append(legend)
    except Exception:
        pass


CSS_V6 = r"""
/* ===== 梅花 v6 明丽五色（辨识度优先）：木翠绿 / 火朱红 / 土赭褐 / 金明金 / 水石青 ===== */
body .mh-pan .wx-mu,body .mh-hex.wx-mu,body .mh-side.wx-mu,body .mh-ci.wx-mu,body .mh-tiyong .wx-mu,body .mh-camp-grid .wx-mu{
 --wxc:#18945F!important;--wxs:#E4F5EC!important;--wxb:#A6DCC0!important}
body .mh-pan .wx-huo,body .mh-hex.wx-huo,body .mh-side.wx-huo,body .mh-ci.wx-huo,body .mh-tiyong .wx-huo,body .mh-camp-grid .wx-huo{
 --wxc:#D83A2A!important;--wxs:#FDECE8!important;--wxb:#F3BDB4!important}
body .mh-pan .wx-tu,body .mh-hex.wx-tu,body .mh-side.wx-tu,body .mh-ci.wx-tu,body .mh-tiyong .wx-tu,body .mh-camp-grid .wx-tu{
 --wxc:#A05A26!important;--wxs:#F8EDE2!important;--wxb:#E3C6A9!important}
body .mh-pan .wx-jin,body .mh-hex.wx-jin,body .mh-side.wx-jin,body .mh-ci.wx-jin,body .mh-tiyong .wx-jin,body .mh-camp-grid .wx-jin{
 --wxc:#C99612!important;--wxs:#FCF4D6!important;--wxb:#EBD58F!important}
body .mh-pan .wx-shui,body .mh-hex.wx-shui,body .mh-side.wx-shui,body .mh-ci.wx-shui,body .mh-tiyong .wx-shui,body .mh-camp-grid .wx-shui{
 --wxc:#2C6EB3!important;--wxs:#E7F0FA!important;--wxb:#B5CFEA!important}
body .mh-pan .wx2-mu,body .mh-hex.wx2-mu{--wx2c:#18945F!important;--wx2s:#E4F5EC!important;--wx2b:#A6DCC0!important}
body .mh-pan .wx2-huo,body .mh-hex.wx2-huo{--wx2c:#D83A2A!important;--wx2s:#FDECE8!important;--wx2b:#F3BDB4!important}
body .mh-pan .wx2-tu,body .mh-hex.wx2-tu{--wx2c:#A05A26!important;--wx2s:#F8EDE2!important;--wx2b:#E3C6A9!important}
body .mh-pan .wx2-jin,body .mh-hex.wx2-jin{--wx2c:#C99612!important;--wx2s:#FCF4D6!important;--wx2b:#EBD58F!important}
body .mh-pan .wx2-shui,body .mh-hex.wx2-shui{--wx2c:#2C6EB3!important;--wx2s:#E7F0FA!important;--wx2b:#B5CFEA!important}

/* 卦画加粗一档，五色更醒目 */
body .mh-pan .pn-yao i{height:2.4mm!important}
body .mh-pan .pn-yao i b{border-radius:.5mm!important}
body .mh-hex .mh-fig .mh-tri .mh-yao{height:2.6mm!important;border-radius:.5mm!important}

/* 五卦盘五行图例 */
body .mh-pan .mh-wx-legend{display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:1.8mm 4.2mm!important;
 padding:2.1mm 4mm 2.3mm!important;border-top:.5pt solid var(--line2)!important;background:#FCFBF8!important}
body .mh-pan .mh-wx-legend b{font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink2)!important;margin-right:1.2mm!important}
body .mh-pan .mh-wx-legend span{display:inline-flex!important;align-items:center!important;gap:1.3mm!important;
 font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.03em!important;
 color:var(--wxc,#1C1916)!important;line-height:1.5!important}
body .mh-pan .mh-wx-legend span i{display:inline-block!important;width:2.3mm!important;height:2.3mm!important;
 border-radius:.5mm!important;background:var(--wxc,#1C1916)!important}
"""

CSS_V2 = CSS_V2 + CSS_V6


# ================= 梅花 v7：修正离卦映射（离→火）+ 土/金强区分（深赭褐 vs 明鎏金） =================
CSS_V7 = r"""
/* ===== 梅花 v7：土=深赭褐 #8A4A20，金=明鎏金 #D6A21A（实爻渐变）；土金明度/色相双重拉开 ===== */
body .mh-pan .wx-mu,body .mh-hex.wx-mu,body .mh-side.wx-mu,body .mh-ci.wx-mu,body .mh-tiyong .wx-mu,body .mh-camp-grid .wx-mu{
 --wxc:#17945C!important;--wxs:#E3F5EB!important;--wxb:#A4DBC0!important}
body .mh-pan .wx-huo,body .mh-hex.wx-huo,body .mh-side.wx-huo,body .mh-ci.wx-huo,body .mh-tiyong .wx-huo,body .mh-camp-grid .wx-huo{
 --wxc:#D8392A!important;--wxs:#FDECE8!important;--wxb:#F3BDB4!important}
body .mh-pan .wx-tu,body .mh-hex.wx-tu,body .mh-side.wx-tu,body .mh-ci.wx-tu,body .mh-tiyong .wx-tu,body .mh-camp-grid .wx-tu{
 --wxc:#8A4A20!important;--wxs:#F6EADF!important;--wxb:#D9BE9F!important}
body .mh-pan .wx-jin,body .mh-hex.wx-jin,body .mh-side.wx-jin,body .mh-ci.wx-jin,body .mh-tiyong .wx-jin,body .mh-camp-grid .wx-jin{
 --wxc:#D6A21A!important;--wxs:#FBF3D4!important;--wxb:#EAD388!important}
body .mh-pan .wx-shui,body .mh-hex.wx-shui,body .mh-side.wx-shui,body .mh-ci.wx-shui,body .mh-tiyong .wx-shui,body .mh-camp-grid .wx-shui{
 --wxc:#2C6EB3!important;--wxs:#E7F0FA!important;--wxb:#B5CFEA!important}
body .mh-pan .wx2-mu,body .mh-hex.wx2-mu{--wx2c:#17945C!important;--wx2s:#E3F5EB!important;--wx2b:#A4DBC0!important}
body .mh-pan .wx2-huo,body .mh-hex.wx2-huo{--wx2c:#D8392A!important;--wx2s:#FDECE8!important;--wx2b:#F3BDB4!important}
body .mh-pan .wx2-tu,body .mh-hex.wx2-tu{--wx2c:#8A4A20!important;--wx2s:#F6EADF!important;--wx2b:#D9BE9F!important}
body .mh-pan .wx2-jin,body .mh-hex.wx2-jin{--wx2c:#D6A21A!important;--wx2s:#FBF3D4!important;--wx2b:#EAD388!important}
body .mh-pan .wx2-shui,body .mh-hex.wx2-shui{--wx2c:#2C6EB3!important;--wx2s:#E7F0FA!important;--wx2b:#B5CFEA!important}

/* 金行卦画用鎏金渐变，与深赭土、朱砂火一眼分开 */
body .mh-pan .g5-cell.wx-jin .pn-yao i:nth-child(-n+3) b{background:linear-gradient(180deg,#EFC94C 0,#C8920F 100%)!important}
body .mh-pan .g5-cell.wx2-jin .pn-yao i:nth-child(n+4) b{background:linear-gradient(180deg,#EFC94C 0,#C8920F 100%)!important}
body .mh-hex.wx-jin .mh-fig .mh-tri:first-child .mh-yao{background:linear-gradient(180deg,#EFC94C 0,#C8920F 100%)!important}
body .mh-hex.wx2-jin .mh-fig .mh-tri:last-child .mh-yao{background:linear-gradient(180deg,#EFC94C 0,#C8920F 100%)!important}
body .mh-hex.wx-jin .mh-fig .mh-tri:first-child .mh-yao.yin{background:linear-gradient(90deg,#D6A21A 0 42%,transparent 42% 58%,#D6A21A 58% 100%)!important}
body .mh-hex.wx2-jin .mh-fig .mh-tri:last-child .mh-yao.yin{background:linear-gradient(90deg,#D6A21A 0 42%,transparent 42% 58%,#D6A21A 58% 100%)!important}

/* 金行小字（五行签/图例/体用标签）用深一档金色保证可读；土行用深赭 */
body .mh-hex.wx-jin .mh-hex-name{color:#B88A10!important}
body .mh-hex.wx-jin .mh-hex-wx{color:#9C750E!important;border-color:#E6C868!important;background:#FCF4D6!important}
body .mh-pan .mh-wx-legend span.wx-jin{color:#9C750E!important}
body .mh-pan .mh-wx-legend span.wx-tu{color:#8A4A20!important}
body .mh-tiyong .mh-side.wx-jin b,body .mh-tiyong .mh-side.wx-jin b small{color:#B88A10!important}
body .mh-camp-grid .mh-ci.wx-jin b,body .mh-camp-grid .mh-ci.wx-jin i{color:#A07912!important}
body .mh-camp-grid .mh-ci.wx-tu b,body .mh-camp-grid .mh-ci.wx-tu i{color:#7A3F1A!important}
"""

CSS_V2 = CSS_V2 + CSS_V7


# ================= 梅花 v8 五卦盘卦名排版：全名（水地比 / 火天大有）衬线主标题 =================
CSS_V8 = r"""
/* ===== 梅花 v8：五卦盘卦名由单字简称改全名，按 3 字 / 4 字分档定字号，字距与行高统一 ===== */
body .mh-pan .g5-cell{gap:1.1mm!important;padding:3.2mm 1.8mm 3mm!important}
body .mh-pan .g5-hero{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;
 letter-spacing:.08em!important;line-height:1.2!important;white-space:nowrap!important;text-align:center!important;
 color:var(--wxc,#1C1916)!important}
body .mh-pan .g5-hero.len4{font-size:13.5pt!important;letter-spacing:.02em!important}
body .mh-pan .g5-sub{margin-top:.2mm!important;letter-spacing:.04em!important}
@media screen and (max-width:760px){
 body .mh-pan .g5-hero{font-size:13pt!important;letter-spacing:.04em!important}
 body .mh-pan .g5-hero.len4{font-size:11pt!important;letter-spacing:0!important}
}
"""

CSS_V2 = CSS_V2 + CSS_V8
