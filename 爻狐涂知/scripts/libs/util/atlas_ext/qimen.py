# -*- coding: utf-8 -*-
"""奇门 v4 后置补齐（在 report_atlas 既有转换与 report_art.enrich 之后执行）。

- 趋吉避凶：章首按金标补 10.1 趋吉（七件套环阵 qm-actions）/ 10.2 避凶（双翼盘 qm-avoid），
  条目全部从原「方位倾向 / 时段倾向 / 八方逐宫五件套」的原文句子提炼；
  原 10.1 八方逐宫五件套 / 10.2 方位倾向 / 10.3 时段倾向 顺延为 10.3 / 10.4 / 10.5 保留；
  原 10.4 白话总结 → section.bh-summary.art-derived（保留全文）；原 10.5 一小步 → 10.7 保留 step-line。
- 风险边界：原 H3 10.6 风险边界提升为独立 H2「风险边界」，下接 verdict-card.art-vc-plain.qm-bound
  + blockquote.art-note-line（原免责原文），卷目同步重排。
- 空白格清零：qm-ju-grid 9 条双列末条跨整行、zwi-grid 奇数末卡跨整行、pan-card footer 单条跨满、
  卷目新增一节后 15 项奇数末项跨整行。
"""
import re
from ._common import (txt, inner, esc, soup_of, frag,
                      GOLD_UI_CSS, board_html, summary_html, risk_html)

CSS_V2 = GOLD_UI_CSS + r"""
/* ===== 05 奇门：第二轮整改（行动盘 / 风险边界由 GOLD_UI_CSS 提供；此处补空白格清零与卷目） ===== */

/* —— 1.1 九宫盘图 footer：单条说明跨满两列，不留右半空白 —— */
body figure.pan-card.qm-pan .pan-foot>span:last-child:nth-child(odd){grid-column:1/-1!important}

/* —— 1.3 局体牌 qm-ju-grid：9 条双列 → 末条跨整行拉满，上一行右格补回底线 —— */
body .qm-ju-grid>.qm-jf:last-child:nth-child(odd){grid-column:1/-1!important;border-right:0!important}
body .qm-ju-grid>.qm-jf:nth-last-child(2){border-bottom:.5pt solid var(--line)!important}

/* —— 1.4 盘面影响总表 zwi-grid：分组内奇数末卡跨整行，消除 2 列空格 —— */
body .zwi-grid>.zwi-card:last-child:nth-child(odd){grid-column:1/-1!important;border-right:0!important}

/* —— 卷目：新增「风险边界」后 15 项（奇数），末项跨整行 —— */
body .art-toc-list>.art-toc-item:last-child:nth-child(odd){grid-column:1/-1!important}
"""


def _h3_title(h3):
    el = h3.select_one(".h3-t") if h3 is not None else None
    return txt(el) if el is not None else txt(h3)


def _mk_h3(num, title, sub=""):
    html = ('<h3 class="source-sub"><span class="h3-plate">'
            '<span class="h3-n">%s</span><span class="h3-t">%s</span></span>'
            % (esc(num), esc(title)))
    if sub:
        html += '<span class="h3-s">%s</span>' % esc(sub)
    html += "</h3>"
    return soup_of(html)


def _section_nodes(h2):
    out = []
    n = h2.find_next_sibling()
    while n is not None and n.name != "h2":
        out.append(n)
        n = n.find_next_sibling()
    return out


def _lead_text(el):
    """取组件内层 HTML 并去掉开头 <i>标签</i>。"""
    if el is None:
        return ""
    return re.sub(r"^\s*<i>.*?</i>\s*", "", inner(el), flags=re.S).strip()


def _dirs_data(soup):
    out = []
    for card in soup.select(".qm-dirs .qm-dir"):
        out.append({
            "name": txt(card.select_one(".qm-dir-name")),
            "grade": txt(card.select_one(".qm-dir-grade")),
            "gong": _lead_text(card.select_one(".qm-dir-gong")),
            "use": _lead_text(card.select_one(".qm-dir-use")),
            "why": _lead_text(card.select_one(".qm-dir-why")),
            "bad": "bad" in (card.get("class") or []),
        })
    return out


def _dir8_map(soup):
    out = {}
    for card in soup.select(".qm-dirs8 .qm-dir8"):
        key = txt(card.select_one(".qm-d8-rail b")).split("·")[0].strip()
        rows = {}
        for row in card.select(".qm-d8-row"):
            k = "default"
            for c in ("evidence", "landing", "counter"):
                if c in (row.get("class") or []):
                    k = c
            cols = row.find_all("div", recursive=False)
            rows[k] = inner(cols[-1]) if cols else ""
        out[key] = {"conc": inner(card.select_one(".qm-d8-conc")), "rows": rows}
    return out


def _hours_data(soup):
    out = []
    for card in soup.select(".qm-hours .qm-hour"):
        hd = card.select_one(".qm-hour-h")
        b = hd.find("b") if hd is not None else None
        em = hd.find("em") if hd is not None else None
        tags = [txt(s) for s in card.select(".qm-hour-tags span")]
        out.append({
            "grade": txt(b),
            "sub": txt(em),
            "time": txt(card.select_one(".qm-hour-time")),
            "tags": [t for t in tags if t and t != "—"],
            "map": _lead_text(card.select_one(".qm-hour-map")),
            "judge": inner(card.select_one(".qm-hour-judge")),
            "bad": "bad" in (card.get("class") or []),
        })
    return out


def _board_items(soup):
    """从原 DOM 原文提炼：趋吉（可用方位 + 推荐/可用时辰）、避凶（避位 + 禁时 + 子时 + 空亡/反吟）。"""
    dirs = _dirs_data(soup)
    d8 = _dir8_map(soup)
    hours = _hours_data(soup)
    ji, bi = [], []
    for d in dirs:
        name, g = d["name"], d["gong"]
        meta = d8.get(name, {})
        rows = meta.get("rows", {})
        if d["bad"]:
            body = (meta.get("conc", "") or "") + (rows.get("landing", "") or "")
            ev = (rows.get("evidence", "") or "").strip()
            note = ("依据：" + ev) if ev.strip("。 ") else ""
            bi.append({"title": esc("%s · %s %s" % (d["grade"], name, g)),
                       "body": body, "note": note})
        else:
            body = "用途：%s。理由：%s。" % (esc(d["use"]), esc(d["why"]))
            ji.append({"title": esc("%s · %s %s" % (d["grade"], name, g)),
                       "body": body, "note": meta.get("conc", "")})
    for h in hours:
        tags = h["tags"]
        zhi = tags[0] if tags else ""
        mp = h["map"]
        if h["bad"]:
            if zhi:
                title = "禁 · %s" % zhi
                body = "%s · %s。宫位：%s。" % (esc(h["time"]), esc(" · ".join(tags)), esc(mp))
                note = h["judge"]
            else:
                title = "禁 · 五不遇时（%s）" % h["time"]
                body = h["judge"]
                note = ""
            bi.append({"title": esc(title), "body": body, "note": note})
        else:
            title = "%s · %s" % (h["sub"], zhi) if (h["sub"] and zhi) else (h["sub"] or zhi or "时辰")
            body = "%s · %s。宫位：%s。" % (esc(h["time"]), esc(" · ".join(tags)), esc(mp))
            ji.append({"title": esc(title), "body": body, "note": h["judge"]})
    # 子时：时段倾向结论里「不要选在 23:00–01:00（子时）谈任何事」
    for note_el in soup.select(".qm-notes .qm-note"):
        b = note_el.select_one(".qm-note-b > b")
        p = note_el.select_one(".qm-note-b > p")
        if b is None or p is None:
            continue
        bt = txt(b)
        if "子时" in bt and "不要选在" in bt:
            bi.append({"title": esc("忌 · 子时（23:00–01:00）"),
                       "body": "<b>%s</b>——%s" % (inner(b), inner(p)),
                       "note": ""})
            break
    # 空亡：2.3 空亡（四宫全空）原文
    for p in soup.select("p.source-p"):
        t = txt(p)
        if not t.startswith("时空午未"):
            continue
        h = inner(p)
        idx = h.find("八样关键件落空")
        if idx > 0:
            bi.append({"title": "空亡 · 四宫全空", "body": h[:idx].strip(), "note": h[idx:].strip()})
        else:
            bi.append({"title": "空亡 · 四宫全空", "body": h, "note": ""})
        break
    # 反吟：2.2 反吟原文（这条的份量在哪）
    rp = soup.select_one('p.source-p.point[data-k="这条的份量在哪"]')
    if rp is not None:
        h = inner(rp)
        h = re.sub(r'^\s*<span[^>]*class="p-label"[^>]*>.*?</span>\s*', "", h, flags=re.S)
        idx = h.find("门不反吟意味着")
        if idx > 0:
            tail = h[idx:].strip()
            j = tail.find("。")
            note = tail[:j + 1] if j > 0 else ""
            bi.append({"title": "反吟 · 九星俱反吟", "body": h[:idx].strip(), "note": note})
    return ji, bi


def _boards(soup, h2):
    ji, bi = _board_items(soup)
    first = None
    for n in _section_nodes(h2):
        if n.name == "h3":
            first = n
            break
    if first is None:
        return
    nodes = []
    if ji:
        html = board_html("qm-actions", "ji", "趋吉",
                          "首选正西 · 次选西北 · 备选西南 · 推荐己酉时", ji)
        if html:
            nodes.append(_mk_h3("10.1", "趋吉", "首选正西 · 次选西北 · 备选西南 · 推荐己酉时"))
            nodes.append(soup_of(html))
    if bi:
        html = board_html("qm-avoid", "bi", "避凶",
                          "四条避位 · 五不遇时 · 子时不用 · 空亡反吟", bi)
        if html:
            nodes.append(_mk_h3("10.2", "避凶", "四条避位 · 五不遇时 · 子时不用 · 空亡反吟"))
            nodes.append(soup_of(html))
    for nd in nodes:
        if nd is not None:
            first.insert_before(nd)


def _renumber(h2):
    i = 0
    for n in _section_nodes(h2):
        if n.name != "h3":
            continue
        i += 1
        t = n.select_one(".h3-n")
        if t is not None:
            t.string = "10.%d" % i


def _summary(soup, h2):
    """白话总结：H3 + 其后 source-p（含 point）→ section.bh-summary.art-derived（全文保留）。"""
    h3 = None
    for n in _section_nodes(h2):
        if n.name == "h3" and "白话总结" in _h3_title(n):
            h3 = n
            break
    if h3 is None:
        return
    num = txt(h3.select_one(".h3-n")) or "10.6"
    title = txt(h3.select_one(".h3-t")) or "白话总结"
    sub = txt(h3.select_one(".h3-s")) or "给你自己看的一段"
    ps = []
    s = h3.find_next_sibling()
    while s is not None and s.name not in ("h2", "h3"):
        if s.name == "p" and "source-p" in (s.get("class") or []):
            ps.append(s)
        s = s.find_next_sibling()
    if not ps:
        return
    lead = inner(ps[0])
    items = []
    for p in ps[1:]:
        h = inner(p)
        label_el = p.select_one(".p-label")
        label = txt(label_el) if label_el is not None else ""
        h = re.sub(r'^\s*<span[^>]*class="p-label"[^>]*>.*?</span>\s*', "", h, flags=re.S)
        if label:
            h = "<b>%s</b>：%s" % (esc(label), h)
        cut = h.find("别去东南")
        if label and cut > 0:
            items.append(h[:cut].strip())
            items.append(h[cut:].strip())
        elif h.strip():
            items.append(h.strip())
    sec = soup_of(summary_html(num, lead, [x for x in items if x], title=title, sub=sub))
    if sec is None:
        return
    h3.insert_before(sec)
    h3.decompose()
    for p in ps:
        if p.parent is not None:
            p.decompose()


def _risk(soup, h2):
    """原 H3 10.6 风险边界 → 独立 H2 风险边界 + verdict-card.art-vc-plain.qm-bound + art-note-line。"""
    h3 = None
    for n in _section_nodes(h2):
        if n.name == "h3" and _h3_title(n) == "风险边界":
            h3 = n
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
    for p in card.select(".vc-body > p.source-p"):
        cls = p.get("class") or []
        pl = p.select_one(".p-label")
        if "point" in cls and pl is not None:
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
    nodes = [soup_of('<h2><span class="h2-t">风险边界</span></h2>')]
    nodes += [x for x in frag(risk_html(entries, root_cls="qm-bound",
                                        disclaimer=disclaimer, head=head))
              if getattr(x, "name", None)]
    for nd in nodes:
        h3.insert_before(nd)
    h3.decompose()
    for j in junk:
        if getattr(j, "name", None):
            j.decompose()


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
            '<li class="art-toc-item"><a href="#%s">'
            '<span class="art-toc-no">%02d</span>'
            '<span class="art-toc-t">%s</span></a></li>' % (h["id"], i, esc(title)))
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
    h2 = None
    for h in soup.find_all("h2"):
        if "趋吉避凶" in txt(h):
            h2 = h
            break
    if h2 is not None:
        _risk(soup, h2)
        _boards(soup, h2)
        _renumber(h2)
        _summary(soup, h2)
        _sync_toc(soup)
    try:
        from . import qimen_v4
        qimen_v4.polish(soup)
    except Exception as exc:  # noqa: BLE001 视觉升级失败不阻断出报告
        import sys
        sys.stderr.write("[atlas_ext.qimen] v4 视觉升级失败：%s\n" % exc)
    return soup


try:
    from .qimen_v4 import CSS_V4 as _QM_V4_CSS
    CSS_V2 = CSS_V2 + "\n" + _QM_V4_CSS
except Exception:  # pragma: no cover
    pass
