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
    # v5 视觉重做：课盘 / 天地盘环盘 / 地盘查对带 / 三传详案 / 确定性三鉴谱 / 课体神煞 / 应期轨
    _pan(soup)
    _ring(soup)
    _lookup(soup)
    _chuan(soup)
    _cert(soup)
    _signs(soup)
    _timing(soup)
    polish_v6(soup)
    _lr_xundun(soup)
    return soup


# ==========================================================================
# v5 视觉重做（2026-12-17）：把大六壬 7 处「模板化 / 空白残留」组件重做为专属图鉴
#   1.1 lj-pan            → lj-board（四课棋盘 × 三传链）
#   1.2 lj-plate-wrap     → lj-ring（4×4 十二宫环盘 + 中宫题要）
#   1.2 at-dossiers       → at-dossiers.lj-lookup（地盘查对带）
#   3.x lj-chuan-detail   → 左竖签卷宗 + 全宽分行
#   7   at-cert           → at-cert.lj-cert（三鉴谱：确定 / 不确定 / 矛盾）
#   1.5 lj-signs          → 格局志（课体导语 + 弹性卡格）
#   8.2 lj-timing         → 应期轨（时间轴账册）
# ==========================================================================

_CANON = "子丑寅卯辰巳午未申酉戌亥"
_WX_CLS = {"木": "mu", "火": "huo", "土": "tu", "金": "jin", "水": "shui"}
_RING_POS = {
    "巳": (1, 1), "午": (1, 2), "未": (1, 3), "申": (1, 4),
    "辰": (2, 1), "酉": (2, 4),
    "卯": (3, 1), "戌": (3, 4),
    "寅": (4, 1), "丑": (4, 2), "子": (4, 3), "亥": (4, 4),
}
_BRANCH_WX = {
    "子": "shui", "亥": "shui", "寅": "mu", "卯": "mu", "巳": "huo", "午": "huo",
    "申": "jin", "酉": "jin", "辰": "tu", "戌": "tu", "丑": "tu", "未": "tu",
}
_TJ_JI = ("贵人", "青龙", "六合", "太常", "太阴", "天后", "贵", "龙", "合", "常", "阴", "后")
_TJ_XIONG = ("螣蛇", "朱雀", "勾陈", "天空", "白虎", "玄武", "蛇", "雀", "勾", "空", "虎", "玄")


def _tj_tone(name):
    """天将吉凶 → ji / xiong / mid（贵青常阴天后吉，螣朱勾空虎玄凶）。"""
    n = str(name or "").strip()
    if any(x in n for x in _TJ_JI):
        return "ji"
    if any(x in n for x in _TJ_XIONG):
        return "xiong"
    return "mid"


def _direct(el, name):
    if el is None:
        return None
    for c in el.find_all(recursive=False):
        if c.name == name:
            return c
    return None


def _wx_chip(em_text):
    """'土' / '木，日干' / '火（日干寄巳宫）' → (五行小签, 附注)。"""
    t = (em_text or "").strip()
    if not t or t[0] not in _WX_CLS:
        return "", t
    w = t[0]
    rest = re.sub(r"^[，,、\s（(]+", "", t[1:]).rstrip("）) ")
    chip = '<i class="wx wx-' + _WX_CLS[w] + '">' + esc(w) + '</i>'
    return chip, rest


def _pan(soup):
    """1.1 课盘：图框内重建「四课棋盘 × 三传链」，信息不丢（课体/日马/修正/图例尽收脚注条）。"""
    for fig in list(soup.select("figure.lj-pan")):
        if fig.get("data-ljv") == "5":
            continue
        lessons = []
        for ke in soup.select(".lj-four .lj-ke"):
            kraw = txt(ke.select_one(".lj-ke-k"))
            m = re.match(r"^([一二三四]课)\s*(?:[（(](.*?)[）)])?$", kraw)
            pos = m.group(1) if m else kraw.strip()
            sub = (m.group(2) or "").strip() if m else ""
            shens = ke.select(".lj-shen")
            if len(shens) < 2:
                continue
            up, dn = shens[0], shens[1]
            up_b, dn_b = txt(up.find("b")), txt(dn.find("b"))
            if not (up_b or dn_b):
                continue
            sheng = re.split(r"[（(]", txt(ke.select_one(".lj-sheng")))[0].strip()
            lessons.append({
                "pos": pos, "sub": sub,
                "up": up_b, "upe": txt(up.find("em")),
                "dn": dn_b, "dne": txt(dn.find("em")),
                "sheng": sheng, "god": txt(ke.select_one(".lj-ke-jiang b")),
            })
        nodes = []
        for ch in soup.select(".lj-three .lj-chuan"):
            kraw = txt(ch.select_one(".lj-chuan-k"))
            zhi = txt(ch.select_one(".lj-chuan-h b"))
            if not zhi:
                continue
            m = re.match(r"^(初传|中传|末传)\s*(?:[（(](.*?)[）)])?$", kraw)
            nk = m.group(1) if m else kraw.strip()
            nsub = (m.group(2) or "").strip() if m else ""
            chips = []
            for em in ch.select(".lj-chuan-tags em"):
                it = em.find("i")
                lab = txt(it) if it is not None else ""
                val = txt(em)
                if lab and val.startswith(lab):
                    val = val[len(lab):]
                val = val.strip()
                if not val:
                    continue
                if lab == "空":
                    if val.startswith("是"):
                        chips.append('<em class="kong">空亡</em>')
                    continue
                cls = {"将": "god", "亲": "qin", "长生": "ch"}.get(lab, "misc")
                tone_c = (" " + _tj_tone(val)) if cls == "god" else ""
                inner_lab = ('<i>' + esc(lab) + '</i>') if lab else ''
                chips.append('<em class="' + cls + tone_c + '">' + inner_lab + esc(val) + '</em>')
            nodes.append({"k": nk, "sub": nsub, "zhi": zhi, "chips": chips})
        if len(lessons) < 2 or not nodes:
            continue

        cap = _direct(fig, "figcaption")
        cap_html = str(cap) if cap is not None else (
            '<figcaption class="pan-cap lj-cap"><b>课盘 · 四课三传</b>'
            '<span>四课 → 三传 —— 图下附课体 / 日马 / 图例</span></figcaption>')

        foot_spans = [txt(s) for s in fig.select(".pan-foot span") if txt(s)]
        keti = rizhi_ma = ""
        corr = []
        for s in foot_spans:
            if "课体" in s:
                m = re.search(r"课体[：:]\s*([^\s　]+)", s)
                if m:
                    keti = m.group(1)
                m = re.search(r"日马[（(]?驿马[）)]?[：:]\s*([^\s　]+)", s) or re.search(r"日马[：:]\s*([^\s　]+)", s)
                if m:
                    rizhi_ma = m.group(1)
            elif "修正" in s or "原三传" in s:
                corr.append(s)

        ke_cards = []
        for i, ls in enumerate(lessons):
            upw, upr = _wx_chip(ls["upe"])
            dnw, dnr = _wx_chip(ls["dne"])
            ke_mark = " ke" if ("克" in ls["sheng"] and "无克" not in ls["sheng"]) else ""
            first = " first" if i == 0 else ""
            sub = ('<i>' + esc(ls["sub"]) + '</i>') if ls["sub"] else ''
            god_tone = (" " + _tj_tone(ls["god"])) if ls["god"] else ""
            god = ('<span class="lj-bd-god' + god_tone + '">' + esc(ls["god"]) + '</span>') if ls["god"] else ''
            rel = ('<span class="lj-bd-rel">' + esc(ls["sheng"]) + '</span>') if ls["sheng"] else '<span class="lj-bd-rel"></span>'
            up_tip = (' title="' + esc(upr) + '"') if upr else ''
            dn_tip = (' title="' + esc(dnr) + '"') if dnr else ''
            up_cls = _WX_CLS.get(ls["upe"][:1], "")
            dn_cls = _WX_CLS.get(ls["dne"][:1], "")
            up_wx = (" wx-" + up_cls) if up_cls else ""
            dn_wx = (" wx-" + dn_cls) if dn_cls else ""
            ke_cards.append(
                '<article class="lj-bd-k' + ke_mark + first + '">'
                '<span class="lj-bd-kt"><b>' + esc(ls["pos"]) + '</b>' + sub + '</span>' + god +
                '<div class="lj-bd-duo">'
                '<div class="lj-bd-shen up' + up_wx + '"' + up_tip + '><em>上</em><b>' + esc(ls["up"]) + '</b>' + upw + '</div>'
                '<div class="lj-bd-shen dn' + dn_wx + '"' + dn_tip + '><em>下</em><b>' + esc(ls["dn"]) + '</b>' + dnw + '</div>'
                '</div>' + rel + '</article>')

        chain = []
        for i, n in enumerate(nodes):
            tone = "first" if i == 0 else ("last" if i == len(nodes) - 1 else "mid")
            nsub = ('<em>' + esc(n["sub"]) + '</em>') if n["sub"] else ''
            nwx = _BRANCH_WX.get(n["zhi"], "")
            nwx_cls = (" wx-" + nwx) if nwx else ""
            chain.append(
                '<li class="lj-bd-node ' + tone + nwx_cls + '">'
                '<span class="lj-bd-nk">' + esc(n["k"]) + nsub + '</span>'
                '<b class="lj-bd-z">' + esc(n["zhi"]) + '</b>'
                '<span class="lj-bd-ft">' + "".join(n["chips"]) + '</span></li>')

        chips_foot = []
        if keti:
            chips_foot.append('<span class="lj-bd-chip"><i>课体</i><b>' + esc(keti) + '</b></span>')
        if rizhi_ma:
            chips_foot.append('<span class="lj-bd-chip"><i>日马</i><b>' + esc(rizhi_ma) + '</b></span>')
        for c in corr:
            c2 = re.sub(r"^三传[：:]\s*", "", c)
            chips_foot.append('<span class="lj-bd-chip warn"><i>三传复核</i><b>' + esc(c2) + '</b></span>')

        html = (
            '<figure class="pan-card chart-panel lj-pan" data-ljv="5">' + cap_html +
            '<div class="lj-board">'
            '<div class="lj-bd-col lj-bd-ke">'
            '<div class="lj-bd-h"><i>四课</i><span>上神 ↑ 下神 · 天将 · 发用标朱橙</span></div>'
            '<div class="lj-bd-kes">' + "".join(ke_cards) + '</div></div>'
            '<div class="lj-bd-col lj-bd-chuan">'
            '<div class="lj-bd-h"><i>三传</i><span>发端 → 中程 → 收尾</span></div>'
            '<ol class="lj-bd-chain">' + "".join(chain) + '</ol></div>'
            '<div class="lj-bd-foot">' + "".join(chips_foot) +
            '<span class="lj-bd-note">图例：四课牌面上神在上、下神在下，右上为天将，牌底一行标上下生克，'
            '首课即发用之源；三传链按初传→中传→末传排列，逐传列支神与天将 · 六亲 · 长生 · 空亡。</span>'
            '</div>'
            '</div></figure>')
        new = soup_of(html)
        if new is not None:
            fig.replace_with(new)


def _ring(soup):
    """1.2 天地盘：重建 4×4 十二宫环盘（巳午未申 / 辰…酉 / 卯…戌 / 寅丑子亥）+ 中宫题要。"""
    for wrap in list(soup.select(".lj-plate-wrap")):
        if wrap.get("data-ljv") == "5":
            continue
        cols = {}
        for col in wrap.select(".lj-col"):
            di = txt(col.select_one(".lj-di"))
            if di not in _RING_POS:
                continue
            cols[di] = {
                "tian": txt(col.select_one(".lj-tian")),
                "god": txt(col.select_one(".lj-jiang")),
                "mark": "mark" in (col.get("class") or []),
            }
        if len(cols) != 12:
            continue
        cap = None
        for c in wrap.find_all(recursive=False):
            if "lj-cap" in (c.get("class") or []):
                cap = c
                break
        cap_html = str(cap) if cap is not None else ''
        # 中宫题要：月将/占时取自本节 H3「（月将X加占时Y，…）」；日支/干寄宫取自旧图例 em
        rot_txt = ""
        h3 = wrap.find_previous("h3")
        if h3 is not None:
            m = re.search(r"月将(.)加(?:于)?(?:占时)?(.)", h3.get_text("", strip=True))
            if m:
                rot_txt = m.group(0)
        old_leg = wrap.select_one(".lj-plate-legend")
        em_txt = txt(old_leg.find("em")) if old_leg is not None and old_leg.find("em") is not None else ""
        marks = []
        for name, zhi in re.findall(r"([^\s·（）()]+)[（(](.)[）)]", em_txt):
            if zhi in _CANON:
                marks.append((name.strip(), zhi))
        pal_html = []
        for di in _CANON:
            c = cols[di]
            r, cc = _RING_POS[di]
            cls = " mark" if c["mark"] else ""
            pwx = _BRANCH_WX.get(c["tian"], "")
            pwx_cls = (" wx-" + pwx) if pwx else ""
            pal_html.append(
                '<div class="lj-pal' + cls + pwx_cls + '" style="grid-area:' + str(r) + '/' + str(cc) + '/span 1/span 1"'
                ' data-di="' + esc(di) + '">'
                '<em class="lj-pal-god ' + _tj_tone(c["god"]) + '">' + esc(c["god"]) + '</em>'
                '<b class="lj-pal-tian">' + esc(c["tian"]) + '</b>'
                '<span class="lj-pal-di">' + esc(di) + '</span></div>')
        # 中宫
        rot_html = ""
        if rot_txt:
            mm = re.search(r"月将(.)加(?:于)?(?:占时)?(.)", rot_txt)
            if mm:
                rot_html = ('<div class="lj-rc-rot"><span>月将</span><b>' + esc(mm.group(1)) +
                            '</b><em>加</em><span>占时</span><b>' + esc(mm.group(2)) + '</b></div>')
        marks_html = ""
        if marks:
            marks_html = ('<div class="lj-rc-marks">' + " · ".join(
                esc(n) + ' <b>' + esc(z) + '</b>' for n, z in marks) + '</div>')
        core_html = ('<div class="lj-ring-core" style="grid-area:2/2/4/4">'
                     '<div class="lj-rc-title">天地盘</div>' + rot_html + marks_html +
                     '<div class="lj-rc-note">上为天将 · 中为天盘 · 下为地盘</div></div>')
        legend_html = (
            '<div class="lj-ring-legend">'
            '<span><i class="rl-god">将</i>天将吉凶</span>'
            '<span><i>支</i>天盘支</span>'
            '<span><i>支</i>地盘支</span>'
            '<span class="rl-wx"><i class="wx-mu"></i><i class="wx-huo"></i><i class="wx-tu"></i>'
            '<i class="wx-jin"></i><i class="wx-shui"></i>五行字色</span>'
            + (('<em>' + esc(em_txt) + '</em>') if em_txt else '') +
            '</div>')
        html = ('<div class="lj-plate-wrap" data-ljv="5">' + cap_html + legend_html +
                '<div class="lj-ring">' + "".join(pal_html) + core_html + '</div></div>')
        new = soup_of(html)
        if new is not None:
            wrap.replace_with(new)


def _lookup(soup):
    """1.2 附表（天盘/天将 at-dossiers）→ 地盘查对带（子→亥 12 格）。"""
    for dos in list(soup.select("div.at-dossiers")):
        maps = {}
        for art in dos.select(".at-dossier"):
            b = _direct(art, "header")
            title = txt(b.find("b")) if b is not None and b.find("b") is not None else ""
            if not title:
                continue
            row = {}
            for f in art.select(".at-f"):
                k = txt(f.find("i"))
                v = txt(f.find("span"))
                if k and v:
                    row[k] = v
            if row:
                maps[title] = row
        tian = maps.get("天盘")
        god = maps.get("天将")
        if not tian and not god:
            continue
        cells = []
        for di in _CANON:
            t = (tian or {}).get(di, "")
            g = (god or {}).get(di, "")
            cells.append(
                '<div class="lj-lk-cell"><span class="lj-lk-di">' + esc(di) + '</span>'
                '<b class="lj-lk-tian">' + esc(t or "·") + '</b>'
                '<em class="lj-lk-god">' + esc(g or "·") + '</em></div>')
        cap_txt = " / ".join(maps.keys())
        html = ('<div class="at-dossiers lj-lookup">'
                '<div class="lj-cap"><b>地盘查对带</b><span>按地盘（子→亥）查头顶' +
                esc(cap_txt) + ' —— 每格上为地盘支、中为天盘支、下为天将</span></div>'
                '<div class="lj-lk-row">' + "".join(cells) + '</div></div>')
        new = soup_of(html)
        if new is not None:
            dos.replace_with(new)


def _chuan(soup):
    """3.1-3.3 三传逐传详案：左竖签「初/中/末」+ 右全宽分行（奇数行不再留空格）。"""
    for cd in list(soup.select("div.lj-chuan-detail")):
        if cd.get("data-ljv") in ("5", "6"):
            continue
        capn = None
        for c in cd.find_all(recursive=False):
            if "lj-cap" in (c.get("class") or []):
                capn = c
                break
        head = txt(capn.find("b")) if capn is not None and capn.find("b") is not None else ""
        rest = txt(capn.find("span")) if capn is not None and capn.find("span") is not None else ""
        pos = head[:1] if head[:1] in ("初", "中", "末") else "传"
        tone = {"初": "first", "中": "mid", "末": "last"}.get(pos, "mid")
        god = rest.split("·")[0].strip() if rest else ""
        rows = []
        for i, r in enumerate(cd.select(".lj-cd-row"), 1):
            k = txt(r.select_one(".lj-cd-k"))
            v = r.select_one(".lj-cd-v")
            vh = inner(v) if v is not None else ""
            rows.append(
                '<li class="lj-cd-row"><span class="lj-cd-idx">' + ("%02d" % i) + '</span>'
                '<i class="lj-cd-k">' + esc(k) + '</i>'
                '<div class="lj-cd-v">' + vh + '</div></li>')
        if not rows:
            continue
        rail = ('<aside class="lj-cd-rail ' + tone + '">'
                '<span class="lj-cd-seal">' + esc(pos) + '</span><i>传</i>'
                + (('<em>' + esc(god) + '</em>') if god else '') + '</aside>')
        main = ('<div class="lj-cd-main"><header class="lj-cd-head"><b>' + esc(head or "传案") + '</b>'
                + (('<span>' + esc(rest) + '</span>') if rest else '') +
                '</header><ol class="lj-cd-list">' + "".join(rows) + '</ol></div>')
        html = '<div class="lj-chuan-detail" data-ljv="5"><div class="lj-cd-shell">' + rail + main + '</div></div>'
        new = soup_of(html)
        if new is not None:
            cd.replace_with(new)


def _cert_tone(note_txt):
    best = None
    for tok, key in (("❌", "doubt"), ("⚠", "pending"), ("✅", "ok")):
        i = (note_txt or "").find(tok)
        if i >= 0 and (best is None or i < best[0]):
            best = (i, key)
    if best:
        return best[1]
    t = note_txt or ""
    if "矛盾" in t:
        return "doubt"
    if "不确定" in t:
        return "pending"
    if "确定" in t:
        return "ok"
    return "pending"


def _strip_verdict(h):
    s = h or ""
    s = re.sub(r"^\s*(?:✅|⚠️|⚠|❌)\s*", "", s)
    s = re.sub(r"^\s*(?:<b>)?\s*(?:确定|不确定|矛盾)(?:[（(][^）)]*[）)])?\s*(?:</b>)?\s*[：:]\s*", "", s)
    return s.strip()


def _cert(soup):
    """⑦ 确定性标注（at-cert）→ 三鉴谱：确定 / 不确定 / 矛盾 分组 + 配比尺 + 朱印卷签。"""
    for cert in list(soup.select("div.at-cert")):
        if "lj-cert" in (cert.get("class") or []):
            continue
        buckets = {"ok": [], "pending": [], "doubt": []}
        for it in cert.select(".ac-item"):
            t_el = it.select_one(".ac-h i")
            label = txt(t_el) if t_el is not None else ""
            b_el = it.select_one(".ac-b")
            body = inner(b_el) if b_el is not None else ""
            n_el = it.select_one(".ac-note")
            note_html = inner(n_el) if n_el is not None else ""
            key = _cert_tone(txt(n_el) if n_el is not None else "")
            note_clean = _strip_verdict(note_html)
            if not (label or body or note_clean):
                continue
            buckets[key].append({
                "label": label, "body": body, "note": note_clean,
            })
        total = sum(len(v) for v in buckets.values())
        if not total:
            continue
        meta = {"ok": ("确定", "确"), "pending": ("不确定", "疑"), "doubt": ("矛盾", "悖")}
        order = [k for k in ("ok", "pending", "doubt") if buckets[k]]
        segs, cols = [], []
        for k in order:
            nm, seal = meta[k]
            n = len(buckets[k])
            segs.append('<span class="lj-ct-seg ' + k + '" style="flex:' + str(n) + '">'
                        '<i>' + esc(nm) + '</i><b>' + str(n) + '</b></span>')
            items = []
            for ci in buckets[k]:
                items.append(
                    '<article class="lj-ct-item"><div class="lj-ct-top"><i>' + esc(ci["label"]) + '</i></div>'
                    '<div class="lj-ct-b">' + ci["body"] + '</div>'
                    + (('<p class="lj-ct-n">' + ci["note"] + '</p>') if ci["note"] else '') +
                    '</article>')
            cols.append(
                '<section class="lj-ct-col ' + k + '">'
                '<header class="lj-ct-h"><span class="lj-ct-seal">' + esc(seal) + '</span>'
                '<b>' + esc(nm) + '</b><em>' + str(n) + ' 项</em></header>'
                '<div class="lj-ct-items">' + "".join(items) + '</div></section>')
        html = ('<div class="at-cert lj-cert">'
                '<div class="lj-cap"><b>确定性标注 · 三鉴谱</b>'
                '<span>确定 · 不确定 · 矛盾 —— 盘面事实与释义分层</span></div>'
                '<div class="lj-ct-scale">' + "".join(segs) + '</div>'
                '<div class="lj-ct-cols cols-' + str(len(order)) + '">' + "".join(cols) + '</div></div>')
        new = soup_of(html)
        if new is not None:
            cert.replace_with(new)


_TONE_RE = re.compile(r"[，,（(]\s*(吉|凶|中)\s*[）)]")


def _signs(soup):
    """1.5 课体 · 旬空 · 神煞 → 格局志：课体大导语 + 弹性卡格（不再固定 2 列留空格）。"""
    for root in list(soup.select("div.lj-signs")):
        if root.get("data-ljv") in ("5", "6"):
            continue
        cap = None
        for c in root.find_all(recursive=False):
            if "lj-cap" in (c.get("class") or []):
                cap = c
                break
        cap_html = str(cap) if cap is not None else (
            '<div class="lj-cap"><b>课体 · 旬空 · 神煞</b><span>排盘格局认定与关键神煞</span></div>')
        lead = root.select_one(".lj-signs-lead")
        main_html = ""
        if lead is not None:
            li = _direct(lead, "i")
            lb = _direct(lead, "b")
            le = _direct(lead, "em")
            lp = _direct(lead, "p")
            parts = []
            if li is not None:
                parts.append('<i>' + esc(txt(li)) + '</i>')
            if lb is not None:
                parts.append('<b>' + inner(lb) + '</b>')
            if le is not None:
                parts.append('<em>' + inner(le) + '</em>')
            main_html = '<div class="lj-sl-main">' + "".join(parts) + '</div>'
            if lp is not None:
                main_html += '<p class="lj-sl-note">' + inner(lp) + '</p>'
            main_html = '<div class="lj-signs-lead">' + main_html + '</div>'
        cards_normal, cards_key = [], []
        for sg in root.select(".lj-sg"):
            lab = txt(sg.find("i"))
            sp = _direct(sg, "span")
            if sp is None:
                continue
            ems = sp.find_all("em")
            note_html = "".join(str(e) for e in ems)
            for e in ems:
                e.extract()
            val_html = inner(sp)
            vtxt = txt(sp)
            tones = set(_TONE_RE.findall(vtxt))
            seal = ""
            if len(tones) == 1:
                tg = next(iter(tones))
                cls = {"吉": "ji", "凶": "xiong", "中": "mid"}[tg]
                seal = '<em class="' + cls + '">' + tg + '</em>'
            key = " key" if "key" in (sg.get("class") or []) else ""
            card = ('<article class="lj-sg' + key + '">'
                    '<div class="lj-sg-h"><i>' + esc(lab) + '</i>' + seal + '</div>'
                    '<div class="lj-sg-b">' + val_html + note_html + '</div></article>')
            (cards_key if key else cards_normal).append(card)
        cards = cards_normal + cards_key
        if not cards and not main_html:
            continue
        html = ('<div class="lj-signs" data-ljv="5">' + cap_html + main_html +
                '<div class="lj-signs-grid">' + "".join(cards) + '</div></div>')
        new = soup_of(html)
        if new is not None:
            root.replace_with(new)


def _timing(soup):
    """8.2 应期观察 → 应期轨：竖轴节点账册（左：量级标题 / 右：说明），末行「不给的东西」朱止签。"""
    for tm in list(soup.select("div.lj-timing")):
        if tm.get("data-ljv") in ("5", "6"):
            continue
        cap = None
        for c in tm.find_all(recursive=False):
            if "lj-cap" in (c.get("class") or []):
                cap = c
                break
        cap_html = str(cap) if cap is not None else ''
        rows = []
        for it in tm.select(".lj-tm"):
            kids = {}
            for c in it.find_all(recursive=False):
                if c.name in ("i", "b", "span") and c.name not in kids:
                    kids[c.name] = c
            lab = txt(kids.get("i"))
            title_html = inner(kids.get("b"))
            body_html = inner(kids.get("span"))
            if not (lab or title_html or body_html):
                continue
            mute = " mute" if "mute" in (it.get("class") or []) else ""
            seal = '<span class="lj-tm-seal">不给</span>' if mute else ''
            rows.append(
                '<li class="lj-tm' + mute + '"><span class="lj-tm-dot"></span>'
                '<div class="lj-tm-h"><i>' + esc(lab) + '</i><b>' + title_html + '</b>' + seal + '</div>'
                '<div class="lj-tm-v">' + body_html + '</div></li>')
        if not rows:
            continue
        html = ('<div class="lj-timing" data-ljv="5">' + cap_html +
                '<ol class="lj-tr">' + "".join(rows) + '</ol></div>')
        new = soup_of(html)
        if new is not None:
            tm.replace_with(new)


# ==========================================================================
# v5 CSS（追加在 v4 之后，仅大六壬注入；同特异性后者生效）
# ==========================================================================

CSS_V5 = r"""
/* ===== 04 大六壬 v5：课盘盘面 / 天地盘环盘 / 地盘查对带 / 三传案卷 / 三鉴谱 / 格局志 / 应期轨 ===== */

/* —— 1.1 课盘盘面（lj-board：四课棋盘 × 三传链） —— */
body .lj-pan .lj-board{display:grid!important;grid-template-columns:minmax(0,1.14fr) minmax(0,1fr)!important;
 gap:1px!important;background:var(--line)!important;border:0!important}
body .lj-board .lj-bd-col{display:flex!important;flex-direction:column!important;min-width:0!important;background:#fff!important}
body .lj-board .lj-bd-h{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
 gap:3mm!important;padding:2mm 4mm 1.7mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .lj-board .lj-bd-h i{display:inline-flex!important;align-items:center!important;gap:1.5mm!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--ink)!important;line-height:1.4!important}
body .lj-board .lj-bd-h i::before{content:""!important;flex:0 0 auto!important;width:1.5mm!important;height:1.5mm!important;background:var(--fox)!important}
body .lj-board .lj-bd-h span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.05em!important;color:var(--faint)!important}
/* 四课 2×2 */
body .lj-bd-ke .lj-bd-kes{flex:1 1 auto!important;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .lj-bd-k{position:relative!important;display:flex!important;flex-direction:column!important;gap:1.2mm!important;
 min-width:0!important;padding:2.5mm 3mm 2.3mm!important;background:#fff!important}
body .lj-bd-k.first{background:#FDF8F4!important;box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
body .lj-bd-kt{display:flex!important;align-items:baseline!important;gap:1.4mm!important;padding-right:16mm!important}
body .lj-bd-kt b{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--ink)!important}
body .lj-bd-kt i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .lj-bd-god{position:absolute!important;top:2.3mm!important;right:3mm!important;
 display:inline-flex!important;align-items:center!important;padding:.2mm 1.3mm!important;
 border:.5pt solid var(--line2)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:7pt!important;font-weight:700!important;color:var(--ink2)!important;white-space:nowrap!important}
body .lj-bd-k.first .lj-bd-god{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important}
body .lj-bd-duo{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1.6mm!important}
body .lj-bd-shen{display:flex!important;align-items:baseline!important;gap:1.1mm!important;min-width:0!important;
 padding:1.5mm 1.8mm!important;border:.5pt solid var(--line2)!important;background:#fff!important}
body .lj-bd-shen.up{background:#FCFBF8!important}
body .lj-bd-shen em{flex:0 0 auto!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.4pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--faint)!important}
body .lj-bd-shen b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important}
body .lj-bd-shen.up b{font-size:18pt!important;color:var(--fox-deep)!important}
body .lj-bd-shen.dn b{color:var(--ink2)!important}
body .lj-bd-shen i.wx{flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:6.2pt!important;font-weight:700!important;line-height:1.35!important;padding:.05mm .9mm!important;
 border:.5pt solid currentColor!important}
body .lj-bd-shen i.wx-mu{color:var(--wx-mu-c)!important}
body .lj-bd-shen i.wx-huo{color:var(--wx-huo-c)!important}
body .lj-bd-shen i.wx-tu{color:var(--wx-tu-c)!important}
body .lj-bd-shen i.wx-jin{color:var(--wx-jin-c)!important}
body .lj-bd-shen i.wx-shui{color:var(--wx-shui-c)!important}
body .lj-bd-rel{font-family:var(--serif)!important;font-size:7pt!important;font-weight:600!important;
 color:var(--muted)!important;padding-top:.9mm!important;border-top:.5pt dotted var(--line2)!important;line-height:1.4!important}
body .lj-bd-k.ke .lj-bd-rel{color:var(--cinnabar)!important;font-weight:700!important}
/* 三传链 */
body .lj-bd-chuan .lj-bd-chain{flex:1 1 auto!important;display:flex!important;flex-direction:column!important;
 list-style:none!important;margin:0!important;padding:0!important}
body .lj-bd-node{flex:1 1 0!important;display:grid!important;grid-template-columns:15mm 24mm minmax(0,1fr)!important;
 align-items:center!important;gap:2.4mm!important;padding:2.4mm 4mm 2.2mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;min-width:0!important}
body .lj-bd-node:last-child{border-bottom:0!important}
body .lj-bd-node.first{background:#FDF8F4!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .lj-bd-nk{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ink2)!important;line-height:1.35!important}
body .lj-bd-nk em{display:block!important;font-style:normal!important;font-family:var(--sans)!important;
 font-size:5.4pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--fox-deep)!important;margin-top:.3mm!important}
body .lj-bd-node.first .lj-bd-nk{color:var(--fox-deep)!important}
body .lj-bd-z{font-family:var(--serif)!important;font-size:23pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important;text-align:center!important}
body .lj-bd-node.first .lj-bd-z{color:var(--fox-deep)!important}
body .lj-bd-ft{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;justify-content:flex-start!important;min-width:0!important}
body .lj-bd-ft em{font-style:normal!important;font-family:var(--serif)!important;font-size:7.2pt!important;
 font-weight:700!important;padding:.15mm 1.4mm!important;border:.5pt solid var(--line2)!important;
 background:#FCFBF8!important;color:var(--ink2)!important;white-space:nowrap!important;line-height:1.55!important}
body .lj-bd-ft em i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.2pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;margin-right:.8mm!important}
body .lj-bd-ft em.god{border-color:var(--fox-deep)!important;color:var(--fox-deep)!important;background:#FDF8F4!important}
body .lj-bd-ft em.kong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF5F3!important}
body .lj-bd-ft em.god i,body .lj-bd-ft em.kong i{color:inherit!important}
body .lj-bd-foot{grid-column:1/-1!important;display:flex!important;flex-wrap:wrap!important;align-items:center!important;
 gap:1.6mm 3mm!important;padding:2.4mm 4mm!important;background:#FCFBF8!important;border-top:.5pt solid var(--line)!important}
body .lj-bd-chip{display:inline-flex!important;align-items:baseline!important;gap:1.4mm!important;
 padding:.4mm 1.8mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.5!important}
body .lj-bd-chip i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .lj-bd-chip b{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;color:inherit!important}
body .lj-bd-chip.warn{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF5F3!important}
body .lj-bd-chip.warn i{color:var(--cinnabar)!important}
body .lj-bd-note{flex:1 1 100%!important;font-family:var(--serif)!important;font-size:7.2pt!important;
 font-weight:600!important;line-height:1.62!important;color:var(--muted)!important}

/* —— 1.2 天地盘环盘（lj-ring：4×4 十二宫 + 中宫题要） —— */
body .lj-plate-wrap .lj-ring-legend{display:flex!important;flex-wrap:wrap!important;align-items:center!important;
 gap:1mm 4mm!important;padding:1.8mm 4mm!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .lj-ring-legend span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important}
body .lj-ring-legend span i{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:4.4mm!important;height:4.4mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:6pt!important;font-weight:700!important;border:.5pt solid var(--line2)!important;color:var(--ink2)!important;background:#FCFBF8!important}
body .lj-ring-legend span i.rl-god{background:var(--fox-soft)!important;border-color:var(--fox)!important;color:var(--fox-deep)!important}
body .lj-ring-legend em{margin-left:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:600!important;color:var(--fox-deep)!important}
body .lj-ring{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
 grid-template-rows:repeat(4,minmax(18.6mm,auto))!important;gap:1px!important;background:var(--line)!important;
 padding:0!important;border:0!important}
body .lj-pal{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:.8mm!important;min-width:0!important;padding:2mm 1mm!important;background:#fff!important}
body .lj-pal-god{font-style:normal!important;font-family:var(--sans)!important;font-size:6.8pt!important;
 font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.2!important}
body .lj-pal-tian{font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1!important}
body .lj-pal-di{font-family:var(--num)!important;font-size:7.2pt!important;font-weight:600!important;
 color:var(--faint)!important;letter-spacing:.04em!important;line-height:1.2!important}
body .lj-pal.mark{background:#FDF8F4!important;box-shadow:inset 0 0 0 1.2pt var(--fox-deep)!important}
body .lj-pal.mark .lj-pal-di,body .lj-pal.mark .lj-pal-god{color:var(--fox-deep)!important}
body .lj-pal.mark .lj-pal-tian{color:var(--fox-deep)!important}
body .lj-ring-core{grid-area:2/2/4/4;display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;gap:1.8mm!important;padding:3mm 2mm!important;background:#FCFBF8!important;
 box-shadow:inset 0 0 0 .8pt var(--line2)!important;text-align:center!important;min-width:0!important}
body .lj-rc-title{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 letter-spacing:.34em!important;color:var(--ink)!important;border-bottom:.5pt solid var(--line2)!important;padding:0 0 1.2mm .34em!important;line-height:1.3!important}
body .lj-rc-rot{display:flex!important;align-items:baseline!important;justify-content:center!important;
 gap:1.2mm!important;flex-wrap:wrap!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 font-weight:600!important;color:var(--muted)!important;line-height:1.5!important}
body .lj-rc-rot b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .lj-rc-rot em{font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;color:var(--faint)!important}
body .lj-rc-marks{font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;
 color:var(--fox-deep)!important;line-height:1.6!important}
body .lj-rc-marks b{font-weight:700!important;color:var(--ink)!important}
body .lj-rc-note{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--faint)!important}

/* —— 1.2 地盘查对带（at-dossiers.lj-lookup） —— */
body .at-dossiers.lj-lookup{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
 background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important;gap:0!important}
body .at-dossiers.lj-lookup .lj-lk-row{display:grid!important;grid-template-columns:repeat(12,minmax(0,1fr))!important;
 gap:1px!important;background:var(--line)!important}
body .lj-lk-cell{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.7mm!important;
 padding:2.4mm 0 2.2mm!important;background:#fff!important;min-width:0!important}
body .lj-lk-di{font-family:var(--num)!important;font-size:6.8pt!important;font-weight:600!important;
 color:var(--faint)!important;line-height:1.2!important}
body .lj-lk-tian{font-family:var(--serif)!important;font-size:14pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.05!important}
body .lj-lk-god{font-style:normal!important;font-family:var(--sans)!important;font-size:6.6pt!important;
 font-weight:700!important;letter-spacing:.04em!important;color:var(--fox-deep)!important;line-height:1.2!important}

/* —— 3.1-3.3 三传逐传详案（左竖签卷宗 + 全宽分行） —— */
body .lj-chuan-detail[data-ljv="5"]{padding:0!important}
body .lj-cd-shell{display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;min-height:100%!important}
body .lj-cd-rail{display:flex!important;flex-direction:column!important;align-items:center!important;gap:1.6mm!important;
 padding:3.4mm 0 3mm!important;background:var(--ink2)!important;color:#fff!important}
body .lj-cd-rail.first{background:var(--fox-deep)!important}
body .lj-cd-rail.mid{background:var(--ink2)!important}
body .lj-cd-rail.last{background:var(--jade-deep)!important}
body .lj-cd-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:9.4mm!important;height:9.4mm!important;border:1pt solid rgba(255,255,255,.78)!important;
 font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;line-height:1!important;color:#fff!important}
body .lj-cd-rail>i{font-style:normal!important;font-family:var(--serif)!important;font-size:7pt!important;
 letter-spacing:.3em!important;color:rgba(255,255,255,.82)!important;line-height:1.4!important}
body .lj-cd-rail em{margin-top:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:700!important;writing-mode:vertical-rl!important;letter-spacing:.2em!important;
 color:rgba(255,255,255,.94)!important;line-height:1.35!important}
body .lj-cd-main{min-width:0!important;background:#fff!important}
body .lj-cd-head{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:1mm 3mm!important;
 padding:2.4mm 4mm 2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .lj-cd-head b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--ink)!important;line-height:1.45!important}
body .lj-cd-head span{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;color:var(--muted)!important;line-height:1.5!important}
body .lj-cd-list{list-style:none!important;margin:0!important;padding:0!important}
body .lj-cd-list .lj-cd-row{display:grid!important;grid-template-columns:8mm 23mm minmax(0,1fr)!important;
 gap:0 2.6mm!important;align-items:baseline!important;padding:2.4mm 4mm 2.2mm!important;border:0!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .lj-cd-list .lj-cd-row:last-child{border-bottom:0!important}
body .lj-cd-list .lj-cd-row:nth-child(even){background:#FCFBF8!important}
body .lj-cd-idx{font-family:var(--num)!important;font-size:6.4pt!important;font-weight:600!important;
 color:var(--faint)!important;letter-spacing:.04em!important;line-height:1.6!important}
body .lj-cd-list .lj-cd-k{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.05em!important;color:var(--muted)!important;line-height:1.6!important}
body .lj-cd-list .lj-cd-k::before{content:""!important;flex:0 0 auto!important;width:1.2mm!important;height:1.2mm!important;background:var(--fox)!important}
body .lj-cd-list .lj-cd-v{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;
 line-height:1.74!important;color:var(--ink2)!important;overflow-wrap:anywhere!important;min-width:0!important}
body .lj-cd-list .lj-cd-v b{color:var(--ink)!important}

/* —— 7 确定性标注 · 三鉴谱（at-cert.lj-cert） —— */
body .at-cert.lj-cert{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
 background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important;gap:0!important}
body .lj-cert .lj-ct-scale{display:flex!important;gap:1px!important;background:var(--line)!important}
body .lj-ct-seg{display:flex!important;align-items:baseline!important;gap:2mm!important;
 padding:2.3mm 4mm 2mm!important;background:#FCFBF8!important;min-width:0!important;border-top:1.8pt solid var(--line2)!important}
body .lj-ct-seg i{font-style:normal!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--ink2)!important;line-height:1.4!important}
body .lj-ct-seg b{margin-left:auto!important;font-family:var(--num)!important;font-size:13pt!important;
 font-weight:700!important;line-height:1!important;color:var(--ink)!important}
body .lj-ct-seg.ok{border-top-color:var(--jade-deep)!important;background:#F4FAF7!important}
body .lj-ct-seg.ok i,body .lj-ct-seg.ok b{color:var(--jade-deep)!important}
body .lj-ct-seg.pending{border-top-color:var(--ochre)!important;background:#FDF9F0!important}
body .lj-ct-seg.pending i,body .lj-ct-seg.pending b{color:var(--ochre)!important}
body .lj-ct-seg.doubt{border-top-color:var(--cinnabar)!important;background:#FDF5F3!important}
body .lj-ct-seg.doubt i,body .lj-ct-seg.doubt b{color:var(--cinnabar)!important}
body .lj-ct-cols{display:grid!important;gap:1px!important;background:var(--line)!important}
body .lj-ct-cols.cols-1{grid-template-columns:1fr!important}
body .lj-ct-cols.cols-2{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .lj-ct-cols.cols-3{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .lj-ct-col{background:#fff!important;min-width:0!important}
body .lj-ct-h{display:flex!important;align-items:center!important;gap:2mm!important;padding:2.2mm 3.4mm 1.8mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
body .lj-ct-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:6.8mm!important;height:6.8mm!important;flex:0 0 auto!important;background:var(--ink2)!important;
 font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;color:#fff!important;line-height:1!important}
body .lj-ct-col.ok .lj-ct-seal{background:var(--jade-deep)!important}
body .lj-ct-col.pending .lj-ct-seal{background:var(--ochre)!important}
body .lj-ct-col.doubt .lj-ct-seal{background:var(--cinnabar)!important}
body .lj-ct-h b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .lj-ct-h em{margin-left:auto!important;font-style:normal!important;font-family:var(--num)!important;
 font-size:7.4pt!important;font-weight:600!important;color:var(--muted)!important}
body .lj-ct-items{display:flex!important;flex-direction:column!important}
body .lj-ct-item{padding:2.6mm 3.4mm 2.4mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .lj-ct-item:last-child{border-bottom:0!important}
body .lj-ct-top{display:flex!important;align-items:baseline!important;gap:1.6mm!important;margin-bottom:.9mm!important}
body .lj-ct-top i{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-style:normal!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.02em!important;line-height:1.45!important}
body .lj-ct-top i::before{content:""!important;flex:0 0 auto!important;width:1.2mm!important;height:1.2mm!important;background:var(--muted)!important}
body .lj-ct-col.ok .lj-ct-top i::before{background:var(--jade-deep)!important}
body .lj-ct-col.pending .lj-ct-top i::before{background:var(--ochre)!important}
body .lj-ct-col.doubt .lj-ct-top i::before{background:var(--cinnabar)!important}
body .lj-ct-b{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .lj-ct-b b{color:var(--ink)!important}
body .lj-ct-n{margin:1mm 0 0!important;padding-top:1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.66!important;color:var(--muted)!important}
body .lj-ct-n b{color:var(--ink2)!important}

/* —— 1.5 课体 · 旬空 · 神煞（格局志） —— */
body .lj-signs[data-ljv="5"] .lj-signs-lead{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;
 gap:1mm 4mm!important;padding:3mm 4mm 2.8mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .lj-sl-main{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:1mm 3.4mm!important;
 flex:1 1 100%!important;min-width:0!important}
body .lj-sl-main i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.14em!important;color:var(--muted)!important;
 padding:.4mm 1.6mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;line-height:1.4!important}
body .lj-sl-main b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.2!important}
body .lj-sl-main em{font-style:normal!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:600!important;color:var(--muted)!important;line-height:1.5!important}
body .lj-sl-note{flex:1 1 100%!important;margin:0!important;padding-top:1.6mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .lj-signs[data-ljv="5"] .lj-signs-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;
 padding:0!important;background:var(--line)!important}
body .lj-signs[data-ljv="5"] .lj-sg{flex:1 1 calc(50% - 1px)!important;display:flex!important;flex-direction:column!important;
 gap:1.1mm!important;min-width:0!important;padding:2.8mm 4mm 2.6mm!important;border:0!important;
 background:#fff!important;box-shadow:none!important;grid-template-columns:none!important;margin:0!important}
body .lj-signs[data-ljv="5"] .lj-sg.key{flex:1 1 100%!important;background:#F4FAF7!important;
 box-shadow:inset 2.4pt 0 0 var(--jade-deep)!important;border:0!important}
body .lj-signs[data-ljv="5"] .lj-sg:last-child:nth-child(odd):not(.key){flex-basis:100%!important}
body .lj-signs[data-ljv="5"] .lj-sg:not(.key):nth-child(odd):nth-last-child(2){flex-basis:100%!important}
body .lj-sg-h{display:flex!important;align-items:baseline!important;gap:2mm!important}
body .lj-sg-h i{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.5!important}
body .lj-sg-h i::before{content:""!important;flex:0 0 auto!important;width:1.3mm!important;height:1.3mm!important;background:var(--fox)!important}
body .lj-sg.key .lj-sg-h i::before{background:var(--jade-deep)!important}
body .lj-sg-h em{font-style:normal!important;font-family:var(--serif)!important;font-size:6.6pt!important;
 font-weight:700!important;padding:0 1.2mm!important;border:.5pt solid var(--line2)!important;line-height:1.5!important;letter-spacing:.06em!important}
body .lj-sg-h em.ji{color:var(--jade-deep)!important;border-color:var(--jade-deep)!important;background:#F4FAF7!important}
body .lj-sg-h em.xiong{color:var(--cinnabar)!important;border-color:var(--cinnabar)!important;background:#FDF5F3!important}
body .lj-sg-h em.mid{color:var(--ochre)!important;border-color:var(--ochre)!important;background:#FDF9F0!important}
body .lj-signs[data-ljv="5"] .lj-sg-b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:600!important;
 line-height:1.7!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .lj-signs[data-ljv="5"] .lj-sg.key .lj-sg-b{font-size:9.8pt!important;color:var(--ink)!important}
body .lj-sg-b em{display:block!important;margin-top:.4mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;font-weight:600!important;line-height:1.64!important;color:var(--muted)!important}
body .lj-sg-b b{color:var(--ink)!important}

/* —— 8.2 应期观察（应期轨） —— */
body .lj-timing[data-ljv="5"]{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
 background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;
 border-bottom:1pt solid var(--ink)!important;overflow:hidden!important;gap:0!important}
body .lj-timing[data-ljv="5"] .lj-cap{grid-column:auto!important}
body .lj-tr{list-style:none!important;margin:0!important;padding:0!important;position:relative!important}
body .lj-tr::before{content:""!important;position:absolute!important;left:7.9mm!important;top:0!important;bottom:0!important;
 width:.5pt!important;background:var(--line2)!important}
body .lj-tr .lj-tm{position:relative!important;display:grid!important;grid-template-columns:9mm 46mm minmax(0,1fr)!important;
 align-items:baseline!important;gap:0 3mm!important;min-width:0!important;padding:2.8mm 4mm 2.6mm 0!important;
 border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important;box-shadow:none!important}
body .lj-tr .lj-tm:nth-child(even){background:#FCFBF8!important}
body .lj-tr .lj-tm:last-child{border-bottom:0!important}
body .lj-tm-dot{grid-column:1!important;justify-self:center!important;position:relative!important;z-index:1!important;
 width:2.6mm!important;height:2.6mm!important;background:#fff!important;border:.8pt solid var(--fox-deep)!important;
 border-radius:50%!important;transform:translateY(.5mm)!important}
body .lj-tr .lj-tm:first-child .lj-tm-dot{background:var(--fox-deep)!important}
body .lj-tr .lj-tm.mute .lj-tm-dot{border-color:var(--cinnabar)!important;background:#fff!important}
body .lj-tm-h{display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:.5mm!important;min-width:0!important}
body .lj-tm-h i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.1pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.5!important}
body .lj-tm-h b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.52!important}
body .lj-tm-h b b{font-size:inherit!important}
body .lj-tm-v{font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:600!important;
 line-height:1.72!important;color:var(--ink2)!important;min-width:0!important;overflow-wrap:anywhere!important}
body .lj-tm-v b{color:var(--ink)!important;font-weight:700!important}
body .lj-tr .lj-tm.mute{background:#FAF8F2!important;box-shadow:inset 2.2pt 0 0 var(--cinnabar)!important}
body .lj-tr .lj-tm.mute .lj-tm-h i{color:var(--cinnabar)!important}
body .lj-tr .lj-tm.mute .lj-tm-h b{color:var(--ink2)!important}
body .lj-tm-seal{display:inline-block!important;margin-top:.6mm!important;padding:.1mm 1.4mm!important;
 border:.7pt solid var(--cinnabar)!important;font-family:var(--serif)!important;font-size:6.8pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--cinnabar)!important;line-height:1.5!important}

/* —— 清掉全站 li 默认上下外边距，节点/账册行之间不留空 —— */
body .lj-board .lj-bd-chain>li,body .lj-cd-list>li,body .lj-tr>li{margin-top:0!important;margin-bottom:0!important;margin-left:0!important;margin-right:0!important}

/* —— 响应式：只改排布，不删内容 —— */
@media screen and (max-width:760px){
 body .lj-pan .lj-board{grid-template-columns:1fr!important}
 body .lj-bd-duo{grid-template-columns:1fr 1fr!important}
 body .lj-pan .lj-hint,body .lj-board .lj-bd-h span{display:none!important}
 body .lj-ring{grid-template-rows:repeat(4,minmax(16mm,auto))!important}
 body .at-dossiers.lj-lookup .lj-lk-row{grid-template-columns:repeat(6,minmax(0,1fr))!important}
 body .lj-ct-cols.cols-2,body .lj-ct-cols.cols-3{grid-template-columns:1fr!important}
 body .lj-signs[data-ljv="5"] .lj-sg{flex-basis:100%!important}
 body .lj-tr .lj-tm{grid-template-columns:8mm minmax(0,1fr)!important;gap:.4mm 2.4mm!important;padding-right:3mm!important}
 body .lj-tm-v{grid-column:2!important}
 body .lj-cd-shell{grid-template-columns:13mm minmax(0,1fr)!important}
 body .lj-cd-list .lj-cd-row{grid-template-columns:7mm 21mm minmax(0,1fr)!important;gap:0 2mm!important;padding:2.4mm 3mm!important}
}
"""

CSS_V2 = CSS_V2 + CSS_V5


# ==========================================================================
# v6 典藏重设计（2026-12-17 二次迭代）：用户反馈 v5 仍偏「卡片墙 / 表格感」，
# 对榜单 8 类组件改为「经折典藏 · 朱印批注」视觉语言：
#   ⑦ lj-cert       → 三鉴镜台（题首印 · 三数计 · 比脉带 · 分栏卷签）
#   ⑧ lj-timing     → 刻漏谱（墨底题首 · 汉字序 · 轴线 · 朱止带）
#   ③ lj-chuan-detail → 传案牍（竖签书脊 · 大水印 · 汉字条序 · 结论朱批）
#   ② lj-gates      → 宗门谱（成课牌 + 余门录双段，废除 47 连卡）
#   ① lj-signs      → 匾额格局志（课体大字 · 竖签条列 · 类神青玉带）
#   ① lj-notes      → 批注笺（汉字序号 · 笺纸 · 批字水印）
#   分歧B lj-correct  → 订正牍（订印题首 · 校记行 · 原/校/定 三记章）
#   分歧A/C at-options / at-dossiers → 两说/三说并议（甲乙立牌 · 对质印 · 并列朱印）
# 设计原则：以版心、墨线、竖签与印章建立层级；正文用衬线、标签用疏排小字；
# 全 grid/flex 自适应任意条数，不留空格；移动端单列；所有颜色走品牌令牌。
# ==========================================================================

_CN_DIGITS = "壹贰叁肆伍陆柒捌玖"


def _cn_no(i):
    """1→壹 … 10→拾 … 23→贰拾叁。"""
    try:
        n = int(i)
    except Exception:
        return str(i or "")
    if n <= 0:
        return str(i)
    if n <= 9:
        return _CN_DIGITS[n - 1]
    if n == 10:
        return "拾"
    if n < 20:
        return "拾" + _CN_DIGITS[n - 11]
    if n <= 99:
        tens, ones = divmod(n, 10)
        return _CN_DIGITS[tens - 1] + "拾" + (_CN_DIGITS[ones - 1] if ones else "")
    return str(n)


def _cn_from_text(text):
    """'01' / '1' / '一' → 汉字序号；非数字原样。"""
    t = (text or "").strip()
    if t.isdigit():
        return _cn_no(int(t))
    return t


def _inner_except(el, skip_tags=("i",)):
    """inner HTML 去掉开头若干标签（如 <i>标签</i>）后的正文。"""
    if el is None:
        return ""
    h = inner(el)
    for _ in range(3):
        h2 = re.sub(r"^\s*<(?:%s)\b[^>]*>.*?</(?:%s)>\s*[：:、·]?\s*" % ("|".join(skip_tags), "|".join(skip_tags)), "", h, count=1, flags=re.S)
        if h2 == h:
            break
        h = h2
    return h.strip()


# —— ⑦ 确定性标注：三鉴镜台 ——
def _cert6(soup):
    for cert in list(soup.select("div.at-cert.lj-cert")):
        if "lj-cert8" in (cert.get("class") or []):
            continue
        cols = []
        for col in cert.select(".lj-ct-col"):
            ccls = list(col.get("class") or [])
            tone = next((t for t in ("ok", "pending", "doubt") if t in ccls), "pending")
            header = col.select_one(".lj-ct-h")
            nm = txt(header.find("b")) if header is not None and header.find("b") is not None else {"ok": "确定", "pending": "不确定", "doubt": "矛盾"}[tone]
            seal = txt(header.select_one(".lj-ct-seal")) if header is not None else {"ok": "确", "pending": "疑", "doubt": "悖"}[tone]
            items = []
            for it in col.select(".lj-ct-item"):
                lab_el = it.select_one(".lj-ct-top")
                lab = txt(lab_el) if lab_el is not None else ""
                b_el = it.select_one(".lj-ct-b")
                body = inner(b_el) if b_el is not None else ""
                n_el = it.select_one(".lj-ct-n")
                note = inner(n_el) if n_el is not None else ""
                if lab or body or note:
                    items.append({"label": lab, "body": body, "note": note})
            if items:
                cols.append({"tone": tone, "name": nm, "seal": seal, "items": items})
        if not cols:
            continue
        legend, bands = [], []
        for c in cols:
            n = len(c["items"])
            legend.append(
                '<span class="' + c["tone"] + '"><i class="ljc8-swatch"></i>' + esc(c["name"]) +
                ' <b>' + str(n) + '</b></span>')
            items_html = []
            for i, it in enumerate(c["items"], 1):
                note_html = ('<p class="ljc8-it-n"><span class="ljc8-nk">案</span><span>' + it["note"] + '</span></p>') if it["note"] else ''
                items_html.append(
                    '<article class="ljc8-it"><div class="ljc8-it-h"><span class="ljc8-no">' + _cn_no(i) + '</span>'
                    '<b>' + esc(it["label"]) + '</b></div>'
                    '<div class="ljc8-it-b">' + it["body"] + '</div>' + note_html + '</article>')
            bands.append(
                '<section class="ljc8-band ' + c["tone"] + '">'
                '<aside class="ljc8-rail"><span class="ljc8-kseal">' + esc(c["seal"]) + '</span>'
                '<b>' + esc(c["name"]) + '</b><em>' + str(n) + ' 项</em></aside>'
                '<div class="ljc8-items">' + "".join(items_html) + '</div></section>')
        html = (
            '<div class="at-cert lj-cert lj-cert6 lj-cert8" data-ljv="8">'
            '<div class="ljc8-head"><span class="ljc8-seal">鉴</span>'
            '<div class="ljc8-ht"><b>确定性标注</b><i>三鉴谱 —— 确定 · 不确定 · 矛盾；盘面事实与释义分层</i></div>'
            '<div class="ljc8-legend">' + "".join(legend) + '</div></div>'
            '<div class="ljc8-bands">' + "".join(bands) + '</div></div>')
        new = soup_of(html)
        if new is not None:
            cert.replace_with(new)


# —— ⑧ 应期观察：刻漏谱 ——
def _timing6(soup):
    for box in list(soup.select("div.lj-timing")):
        if box.get("data-ljv") in ("6",):
            continue
        rows = box.select(".lj-tr .lj-tm")
        if not rows:
            continue
        outs = []
        for i, r in enumerate(rows, 1):
            mute = "mute" in (r.get("class") or [])
            lab_el = r.select_one(".lj-tm-h i")
            t_el = r.select_one(".lj-tm-h b")
            v_el = r.select_one(".lj-tm-v")
            seal_el = r.select_one(".lj-tm-seal")
            lab = txt(lab_el)
            title_html = inner(t_el) if t_el is not None else ""
            body_html = inner(v_el) if v_el is not None else ""
            seal = ('<span class="ljtm6-seal">' + esc(txt(seal_el) or "不给") + '</span>') if mute else ''
            navy = " zhi" if mute else ""
            outs.append(
                '<li class="ljtm6-row' + (" mute" if mute else "") + '">'
                '<div class="ljtm6-rail"><span class="ljtm6-no' + navy + '">' + _cn_no(i) + '</span>'
                '<em class="ljtm6-node"></em></div>'
                '<div class="ljtm6-main"><div class="ljtm6-h"><i>' + esc(lab) + '</i><b>' + title_html + '</b>' + seal + '</div>'
                '<div class="ljtm6-v">' + body_html + '</div></div></li>')
        html = (
            '<div class="lj-timing ljtm6" data-ljv="6">'
            '<div class="ljtm6-head"><span class="ljtm6-mark">候</span>'
            '<div class="ljtm6-hb"><b>应期观察</b><i>刻漏谱 · 快慢 · 出空 · 冲墓 · 类神值日 · 驿马 —— 只给窗口与观察点</i></div></div>'
            '<ol class="ljtm6-list">' + "".join(outs) + '</ol></div>')
        new = soup_of(html)
        if new is not None:
            box.replace_with(new)


# —— ③ 三传逐传详案：传案牍 ——
def _chuan6(soup):
    for cd in list(soup.select("div.lj-chuan-detail")):
        if cd.get("data-ljv") == "6":
            continue
        rail = cd.select_one(".lj-cd-rail")
        tone = "first"
        if rail is not None:
            rc = list(rail.get("class") or [])
            tone = next((x for x in ("first", "mid", "last") if x in rc), "mid")
        seal = txt(cd.select_one(".lj-cd-seal")) or {"first": "初", "mid": "中", "last": "末"}[tone]
        god = txt(cd.select_one(".lj-cd-rail em"))
        head = txt(cd.select_one(".lj-cd-head b"))
        rest = txt(cd.select_one(".lj-cd-head span"))
        m = re.match(r"^(初传|中传|末传)\s*([^\s]+)\s*(.*)$", head or "")
        pos, zhi, suffix = (m.group(1), m.group(2), m.group(3)) if m else (head or "", "", "详案")
        tags = []
        for t in [x.strip() for x in re.split(r"[·・]", rest or "") if x.strip()]:
            kc = " kong" if "空" in t else ""
            tags.append('<span class="ljcd6-tag' + kc + '">' + esc(t) + '</span>')
        trs = []
        for i, r in enumerate(cd.select(".lj-cd-list .lj-cd-row"), 1):
            k = txt(r.select_one(".lj-cd-k"))
            v_el = r.select_one(".lj-cd-v")
            vh = inner(v_el) if v_el is not None else ""
            concl = " concl" if ("合起来" in k or "一句" in k) else ""
            trs.append(
                '<li class="ljcd6-row' + concl + '"><div class="ljcd6-k"><span class="ljcd6-kno">' + _cn_no(i) + '</span>'
                '<i>' + esc(k) + '</i></div><div class="ljcd6-v">' + vh + '</div></li>')
        if not trs:
            continue
        html = (
            '<div class="lj-chuan-detail ljcd6" data-ljv="6"><div class="ljcd6-shell ' + tone + '">'
            '<aside class="ljcd6-rail ' + tone + '"><span class="ljcd6-seal">' + esc(seal) + '</span>'
            '<span class="ljcd6-chuan">传</span>'
            + (('<em class="ljcd6-god">' + esc(god) + '</em>') if god else '') + '</aside>'
            '<div class="ljcd6-main">'
            + (('<b class="ljcd6-wm" aria-hidden="true">' + esc(zhi) + '</b>') if zhi else '') +
            '<header class="ljcd6-head"><div class="ljcd6-ttl"><span>' + esc(pos) + '</span>'
            + (('<b>' + esc(zhi) + '</b>') if zhi else '') +
            '<em>' + esc(suffix or "详案") + '</em></div>'
            + (('<div class="ljcd6-tags">' + "".join(tags) + '</div>') if tags else '') +
            '</header><ol class="ljcd6-list">' + "".join(trs) + '</ol></div></div></div>')
        new = soup_of(html)
        if new is not None:
            cd.replace_with(new)


# —— ② 课体逐门判定：宗门谱 ——
def _gates6(soup):
    for box in list(soup.select("div.lj-gates")):
        if box.get("data-ljv") in ("6", "7", "8"):
            continue
        gates = box.select(".lj-gate")
        if not gates:
            continue
        ok, off = [], []
        for g in gates:
            cls = list(g.get("class") or [])
            is_on = ("ok" in cls) or ("mid" in cls)
            hd = g.find("header")
            name = txt(hd.find("b")) if hd is not None and hd.find("b") is not None else ""
            stamp = txt(hd.select_one(".lj-gate-stamp")) if hd is not None else ""
            ps = []
            for p in g.select("p"):
                lab = txt(p.find("i"))
                val = _inner_except(p)
                if lab or val:
                    ps.append((lab, val))
            (ok if is_on else off).append((name, stamp, ps, "mid" if "mid" in cls else "ok"))
        ok_cards = []
        for i, (name, stamp, ps, tone) in enumerate(ok, 1):
            rows = "".join('<p><i>' + esc(k) + '</i>' + v + '</p>' for k, v in ps)
            ok_cards.append(
                '<article class="ljgt6-card ' + tone + '">'
                '<div class="ljgt6-cardh"><span class="ljgt6-stamp">成</span>'
                '<b>' + esc(name) + '</b><em>' + esc(stamp) + '</em></div>' + rows + '</article>')
        off_rows = []
        for gi, (name, stamp, ps, tone) in enumerate(off, 1):
            cond = ""
            why_parts = []
            for k, v in ps:
                if "条件" in k and not cond:
                    cond = v
                else:
                    why_parts.append(v)
            why = "；".join(x for x in why_parts if x)
            off_rows.append(
                '<div class="ljgt8-erow"><span class="ljgt8-no">' + ("%02d" % gi) + '</span>'
                '<div class="ljgt8-eb"><div class="ljgt8-eh"><b>' + esc(name) + '</b>'
                + (('<span class="ljgt8-cond"><i>条</i>' + cond + '</span>') if cond else '') + '</div>'
                + (('<p class="ljgt8-why"><i>据</i>' + why + '</p>') if why else '') +
                '</div></div>')
        parts = []
        if ok_cards:
            parts.append(
                '<div class="ljgt6-ok"><div class="ljgt6-leg"><b>成课牌</b><em>' + str(len(ok_cards)) + ' 门成立</em>'
                '<span>成课条件 · 依据 —— 主课体与附课立牌</span></div>'
                '<div class="ljgt6-okgrid">' + "".join(ok_cards) + '</div></div>')
        if off_rows:
            parts.append(
                '<div class="ljgt6-off ljgt8-off"><div class="ljgt6-leg ljgt8-leg"><b>余门录</b><em>' + str(len(off_rows)) + ' 门不成立</em>'
                '<span>条件与依据备查 —— 逐门录此，非不审也</span></div>'
                '<div class="ljgt6-offlist ljgt8-list">' + "".join(off_rows) + '</div></div>')
        if not parts:
            continue
        html = (
            '<div class="lj-gates ljgt6 ljgt8" data-ljv="8">'
            '<div class="ljgt6-head"><span class="ljgt6-seal">宗</span>'
            '<div class="ljgt6-hb"><b>课体逐门判定 · 宗门谱</b><i>九宗门 · 六十四课 —— 成立者立牌，余门入录</i></div></div>'
            + "".join(parts) + '</div>')
        new = soup_of(html)
        if new is not None:
            box.replace_with(new)


# —— ① 课体神煞：匾额格局志 ——
def _signs6(soup):
    for root in list(soup.select("div.lj-signs")):
        if root.get("data-ljv") == "6":
            continue
        lead = root.select_one(".lj-signs-lead")
        lab = main_txt = rest = note = ""
        if lead is not None:
            mi = lead.select_one(".lj-sl-main")
            if mi is not None:
                lab = txt(mi.find("i"))
                main_txt = txt(mi.find("b"))
                rest = txt(mi.find("em"))
            note = txt(lead.select_one(".lj-sl-note"))
        cards = []
        for sg in root.select(".lj-signs-grid .lj-sg"):
            is_key = "key" in (sg.get("class") or [])
            li = txt(sg.select_one(".lj-sg-h i"))
            seal_el = sg.select_one(".lj-sg-h em")
            seal = ""
            if seal_el is not None:
                tone = next((c for c in ("ji", "xiong", "mid") if c in (seal_el.get("class") or [])), "mid")
                seal = '<em class="ljsg6-tone ' + tone + '">' + esc(txt(seal_el)) + '</em>'
            b_el = sg.select_one(".lj-sg-b")
            bh = inner(b_el) if b_el is not None else ""
            if not (li or bh):
                continue
            cards.append((is_key, '<article class="ljsg6-item' + (" key" if is_key else "") + '">'
                                '<div class="ljsg6-k"><i>' + esc(li) + '</i>' + seal + '</div>'
                                '<div class="ljsg6-b">' + bh + '</div></article>'))
        normal = [c for k, c in cards if not k]
        keys = [c for k, c in cards if k]
        head_html = (
            '<div class="ljsg6-plaque">'
            '<span class="ljsg6-seal">课</span>'
            '<div class="ljsg6-main"><i>' + esc(lab or "课体") + '</i><b>' + esc(main_txt or "—") + '</b>'
            + (('<em>' + esc(rest) + '</em>') if rest else '') + '</div>'
            + (('<p class="ljsg6-src">' + esc(note) + '</p>') if note else '') + '</div>')
        grid = (('<div class="ljsg6-grid">' + "".join(normal) + '</div>')
                if normal else '') + (('<div class="ljsg6-grid ljsg6-keys">' + "".join(keys) + '</div>') if keys else '')
        html = ('<div class="lj-signs ljsg6" data-ljv="6">'
                '<div class="ljsg6-head"><span class="ljsg6-hseal">格</span>'
                '<div class="ljsg6-hb"><b>课体 · 旬空 · 神煞</b><i>格局志 —— 排盘格局认定与关键神煞</i></div></div>'
                + head_html + grid + '</div>')
        new = soup_of(html)
        if new is not None:
            root.replace_with(new)


# —— ① 课体神煞：格局志 v7（遵规范：白纸墨线 / 字号克制 / 连续行表） ——
def _signs7(soup):
    for root in list(soup.select("div.lj-signs")):
        if "ljsg7" in (root.get("class") or []):
            continue
        lead = root.select_one(".lj-signs-lead")
        if lead is None:
            continue
        lab = main_txt = rest = note = ""
        mi = lead.select_one(".lj-sl-main")
        if mi is not None:
            lab = txt(mi.find("i"))
            main_txt = txt(mi.find("b"))
            rest = txt(mi.find("em"))
        note = txt(lead.select_one(".lj-sl-note"))
        cards, keys = [], []
        for sg in root.select(".lj-signs-grid .lj-sg"):
            is_key = "key" in (sg.get("class") or [])
            li = txt(sg.select_one(".lj-sg-h i"))
            seal_el = sg.select_one(".lj-sg-h em")
            seal = ""
            if seal_el is not None:
                tone = next((c for c in ("ji", "xiong", "mid") if c in (seal_el.get("class") or [])), "mid")
                seal = '<em class="ljsg7-tone ' + tone + '">' + esc(txt(seal_el)) + '</em>'
            b_el = sg.select_one(".lj-sg-b")
            bh = inner(b_el) if b_el is not None else ""
            if not (li or bh):
                continue
            item = ('<div class="ljsg7-item' + (" key" if is_key else "") + '"><div class="ljsg7-k"><span class="ljsg7-dot"></span>'
                    '<i>' + esc(li) + '</i>' + seal + '</div>'
                    '<div class="ljsg7-b">' + bh + '</div></div>')
            (keys if is_key else cards).append(item)
        lead_html = (
            '<div class="ljsg7-lead">'
            '<div class="ljsg7-lead-k"><span class="ljsg7-dot"></span><i>' + esc(lab or "课体") + '</i></div>'
            '<div class="ljsg7-lead-v"><div class="ljsg7-lead-t"><b>' + esc(main_txt or "—") + '</b>'
            + (('<em>' + esc(rest) + '</em>') if rest else '') + '</div>'
            + (('<p class="ljsg7-lead-src">' + esc(note) + '</p>') if note else '') + '</div></div>')
        grids = ''
        if cards:
            grids += '<div class="ljsg7-grid">' + "".join(cards) + '</div>'
        if keys:
            grids += '<div class="ljsg7-keys">' + "".join(keys) + '</div>'
        html = (
            '<div class="lj-signs ljsg7" data-ljv="7">'
            '<div class="ljsg7-head"><span class="ljsg7-seal">格</span>'
            '<div class="ljsg7-hb"><b>课体 · 旬空 · 神煞</b><i>格局志 —— 排盘格局认定与关键神煞</i></div></div>'
            + lead_html + grids + '</div>')
        new = soup_of(html)
        if new is not None:
            root.replace_with(new)


# —— ①/分歧 lj-notes：批注笺 ——
def _notes6(soup):
    for box in list(soup.select("div.lj-notes")):
        if box.get("data-ljv") == "6":
            continue
        cap = None
        for c in box.find_all(recursive=False):
            if "lj-cap" in (c.get("class") or []):
                cap = c
                break
        cb = txt(cap.find("b")) if cap is not None and cap.find("b") is not None else "批注笺"
        cs = txt(cap.find("span")) if cap is not None and cap.find("span") is not None else ""
        items = []
        for it in box.select(".lj-note"):
            no = _cn_from_text(txt(it.select_one(".lj-note-no")))
            nb = it.select_one(".lj-note-b")
            title = txt(nb.find("b")) if nb is not None and nb.find("b") is not None else ""
            ps = "".join(inner(p) for p in nb.find_all("p", recursive=False)) if nb is not None else ""
            if not (title or ps):
                continue
            items.append(
                '<article class="ljnt6-item"><div class="ljnt6-rail"><span class="ljnt6-no">' + esc(no or "·") + '</span>'
                '<em class="ljnt6-pi">批</em></div>'
                '<div class="ljnt6-body"><b>' + esc(title) + '</b><p>' + ps + '</p></div></article>')
        if not items:
            continue
        html = (
            '<div class="lj-notes ljnt6" data-ljv="6">'
            '<div class="ljnt6-head"><span class="ljnt6-seal">笺</span>'
            '<div class="ljnt6-hb"><b>' + esc(cb) + '</b><i>' + esc(cs or "逐条列清 · 看差别落在哪") + '</i></div></div>'
            '<div class="ljnt6-list">' + "".join(items) + '</div></div>')
        new = soup_of(html)
        if new is not None:
            box.replace_with(new)


# —— 分歧 B 三传修正复核：订正牍 ——
def _correct6(soup):
    for box in list(soup.select("div.lj-correct")):
        if box.get("data-ljv") == "6":
            continue
        cap = None
        for c in box.find_all(recursive=False):
            if "lj-cap" in (c.get("class") or []):
                cap = c
                break
        cb = txt(cap.find("b")) if cap is not None and cap.find("b") is not None else "三传修正复核"
        cs = txt(cap.find("span")) if cap is not None and cap.find("span") is not None else ""
        rows = []
        for r in box.select(".lj-corr-row"):
            rc = list(r.get("class") or [])
            bad = "bad" in rc
            lab = txt(r.find("i"))
            body = _inner_except(r.find("div")) if r.find("div") is not None else ""
            concl = ("判定" in lab) or ("结论" in lab)
            extra = (" bad" if bad else "") + (" concl" if concl else "")
            mark = "原" if bad else ("定" if concl else "校")
            rows.append(
                '<div class="ljcr6-row' + extra + '"><div class="ljcr6-k"><span class="ljcr6-mark">' + mark + '</span>'
                '<i>' + esc(lab) + '</i></div><div class="ljcr6-v">' + body + '</div></div>')
        if not rows:
            continue
        html = (
            '<div class="lj-correct ljcr6" data-ljv="6">'
            '<div class="ljcr6-head"><span class="ljcr6-seal">订</span>'
            '<div class="ljcr6-hb"><b>' + esc(cb) + '</b><i>' + esc(cs or "排盘给值 与 本报告复核") + '</i></div></div>'
            '<div class="ljcr6-list">' + "".join(rows) + '</div></div>')
        new = soup_of(html)
        if new is not None:
            box.replace_with(new)


# —— 分歧 A / C 方案比选：两说 / 三说并议 ——
def _debate_tone(verdict_text, orig_stamp=""):
    v = verdict_text or ""
    if "并列" in v:
        return "ping", "并列"
    s = v.strip()
    if s.startswith("不取"):
        return "off", "不取"
    if s.startswith("取") or "取（" in s or "取（" in s:
        return "qu", "取"
    if "不取" in (orig_stamp or ""):
        return "off", "不取"
    return "ping", orig_stamp or "存"


def _debate6(soup):
    # A. at-options（.ato 卡）
    for box in list(soup.select("div.at-options")):
        if box.get("data-ljv") == "6":
            continue
        cards = []
        for ato in box.select(".ato"):
            hd = ato.select_one(".ato-h")
            b_el = hd.find("b") if hd is not None else None
            title = txt(b_el) if b_el is not None else ""
            stamp0 = txt(hd.select_one(".ato-stamp")) if hd is not None else ""
            fs = []
            for f in ato.select(".ato-f"):
                lab = txt(f.find("i"))
                val_el = f.find("span")
                fs.append((lab, inner(val_el) if val_el is not None else ""))
            v_el = ato.select_one(".ato-v")
            vk = txt(v_el.find("i")) if v_el is not None and v_el.find("i") is not None else "本报告取谁"
            vb_el = v_el.find("b") if v_el is not None else None
            vb = inner(vb_el) if vb_el is not None else ""
            if title or fs or vb:
                cards.append({"title": title, "fields": fs, "vk": vk, "v": vb, "vtxt": txt(vb_el), "stamp0": stamp0})
        if not cards:
            continue
        new = _build_debate(cards, "at-options", "两说并议" if len(cards) == 2 else "%s说并议" % _cn_no(len(cards)),
                            "各判什么 → 依据 → 本报告取谁 —— 并陈不掩")
        if new is not None:
            box.replace_with(new)

    # B. 分歧类 at-dossiers（含「各判什么 / 本报告取谁」字段）
    for box in list(soup.select("div.at-dossiers")):
        if box.get("data-ljv") == "6" or "lj-lookup" in (box.get("class") or []):
            continue
        arts = box.select(".at-dossier")
        cards = []
        for art in arts:
            hd = art.find("header")
            b_el = hd.find("b") if hd is not None else None
            title = txt(b_el) if b_el is not None else ""
            fs, vk, vb = [], "", ""
            for f in art.select(".at-f"):
                lab = txt(f.find("i"))
                sp = f.find("span")
                val = inner(sp) if sp is not None else ""
                if "取谁" in lab:
                    vk, vb = lab, val
                else:
                    fs.append((lab, val))
            if not (title and (fs or vb)):
                continue
            cards.append({"title": title, "fields": fs, "vk": vk or "本报告取谁", "v": vb, "vtxt": "",
                          "stamp0": ""})
        if not cards:
            continue
        new = _build_debate(cards, "at-dossiers", "两说并议" if len(cards) == 2 else "%s说并议" % _cn_no(len(cards)),
                            "各判什么 → 依据 → 本报告取谁 —— 并陈不掩")
        if new is not None:
            box.replace_with(new)


_ALPHA = "甲乙丙丁戊己庚辛壬癸"


def _build_debate(cards, orig_cls, title, sub):
    n = len(cards)
    out = []
    for i, c in enumerate(cards, 1):
        tone, stamp = _debate_tone(c.get("vtxt") or c.get("v") or "", c.get("stamp0") or "")
        fs = "".join(
            '<div class="ljdb6-f"><i>' + esc(lab) + '</i><p>' + val + '</p></div>' for lab, val in c["fields"])
        out.append(
            '<article class="ljdb6-card ' + tone + '">'
            '<header class="ljdb6-ch"><span class="ljdb6-alpha">' + _ALPHA[(i - 1) % 10] + '</span>'
            '<b>' + esc(c["title"]) + '</b><em class="ljdb6-stamp">' + esc(stamp) + '</em></header>'
            '<div class="ljdb6-fs">' + fs + '</div>'
            '<footer class="ljdb6-v"><span>' + esc(c["vk"] or "本报告取谁") + '</span><div>' + c["v"] + '</div></footer></article>')
    html = (
        '<div class="' + orig_cls + ' lj-debate" data-ljv="6">'
        '<div class="ljdb6-head"><span class="ljdb6-seal">议</span>'
        '<div class="ljdb6-hb"><b>' + esc(title) + '</b><i>' + esc(sub) + '</i></div></div>'
        '<div class="ljdb6-grid cols-' + str(max(1, min(n, 3))) + '">' + "".join(out) + '</div></div>')
    return soup_of(html)


CSS_V6 = r"""
/* ===== 04 大六壬 v6 典藏重设计（仅大六壬注入；经折典藏 · 朱印批注 · 竖签匾额） ===== */

/* —— 通用：v6 题首 —— */
body .ljc6-head,body .ljtm6-head,body .ljgt6-head,body .ljnt6-head,body .ljcr6-head,body .ljdb6-head,
body .ljsg6-head{
 display:flex!important;align-items:center!important;justify-content:space-between!important;gap:3mm!important;
 padding:3mm 4mm 2.6mm!important;background:#FCFAF5!important;border-bottom:.5pt solid var(--line)!important}
body .ljc6-brand,body .ljtm6-hb,body .ljgt6-hb,body .ljnt6-hb,body .ljcr6-hb,body .ljdb6-hb,body .ljsg6-hb{
 display:flex!important;align-items:baseline!important;gap:2.4mm!important;flex-wrap:wrap!important;min-width:0!important}
body .ljc6-brand>div,body .ljtm6-hb,body .ljgt6-hb,body .ljnt6-hb,body .ljcr6-hb,body .ljdb6-hb,body .ljsg6-hb{
 display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:.7mm!important}
body .ljc6-ttl b,body .ljtm6-hb b,body .ljgt6-hb b,body .ljnt6-hb b,body .ljcr6-hb b,body .ljdb6-hb b,body .ljsg6-hb b{
 font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;letter-spacing:.14em!important;
 color:var(--ink)!important;line-height:1.35!important}
body .ljc6-ttl i,body .ljtm6-hb i,body .ljgt6-hb i,body .ljnt6-hb i,body .ljcr6-hb i,body .ljdb6-hb i,body .ljsg6-hb i{
 font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.5!important}
body .ljc6-seal,body .ljtm6-mark,body .ljgt6-seal,body .ljnt6-seal,body .ljcr6-seal,body .ljdb6-seal,body .ljsg6-hseal,body .ljsg6-seal{
 display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
 width:9.4mm!important;height:9.4mm!important;background:var(--cinnabar)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;line-height:1!important;
 box-shadow:inset 0 0 0 .6pt rgba(255,255,255,.45)!important}
body .ljtm6-mark{background:var(--fox-deep)!important}
body .ljgt6-seal{background:var(--ink)!important}
body .ljnt6-seal{background:var(--fox-deep)!important}
body .ljcr6-seal{background:var(--cinnabar)!important}
body .ljdb6-seal{background:var(--ink)!important}
body .ljsg6-hseal{background:var(--fox-deep)!important}

/* ===== ⑦ 三鉴镜台 ===== */
body .lj-cert.lj-cert6{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;position:relative!important;
 background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;
 border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .lj-cert6 .ljc6-tally{display:flex!important;align-items:baseline!important;gap:5mm!important;margin-left:auto!important}
body .ljc6-tal{display:flex!important;align-items:baseline!important;gap:1.4mm!important}
body .ljc6-tal b{font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;line-height:1!important;
 letter-spacing:.01em!important}
body .ljc6-tal i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--muted)!important;writing-mode:vertical-rl!important;line-height:1.2!important}
body .ljc6-tal.ok b{color:var(--jade-deep)!important}
body .ljc6-tal.pending b{color:var(--ochre)!important}
body .ljc6-tal.doubt b{color:var(--cinnabar)!important}
body .ljc6-ribbon{display:flex!important;gap:1px!important;height:2.1mm!important;background:#fff!important;padding:0 4mm 0!important;
 margin:0!important;position:relative!important}
body .ljc6-ribbon::before{content:""!important;position:absolute!important;inset:0 4mm!important;pointer-events:none!important;
 background:repeating-linear-gradient(90deg,transparent 0,transparent calc(5% - .4pt),rgba(255,255,255,.9) calc(5% - .4pt),rgba(255,255,255,.9) 5%)!important}
body .ljc6-seg{display:block!important;height:100%!important}
body .ljc6-seg.ok{background:var(--jade-deep)!important}
body .ljc6-seg.pending{background:var(--ochre)!important}
body .ljc6-seg.doubt{background:var(--cinnabar)!important}
body .ljc6-cols{display:grid!important;gap:1px!important;background:var(--line)!important;margin-top:1.6mm!important}
body .ljc6-cols.cols-1{grid-template-columns:1fr!important}
body .ljc6-cols.cols-2{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .ljc6-cols.cols-3{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .ljc6-col{background:#fff!important;min-width:0!important;display:flex!important;flex-direction:column!important}
body .ljc6-col.ok{background:#F7FBF9!important}
body .ljc6-col.pending{background:#FEFBF4!important}
body .ljc6-col.doubt{background:#FDF7F5!important}
body .ljc6-colh{display:flex!important;align-items:center!important;gap:2.6mm!important;padding:2.8mm 4mm 2.2mm!important;
 border-bottom:.5pt solid var(--line)!important}
body .ljc6-cseal{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
 width:8.2mm!important;height:8.2mm!important;border:1pt solid var(--jade-deep)!important;color:var(--jade-deep)!important;
 font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;line-height:1!important;
 background:#fff!important;transform:rotate(-2deg)!important}
body .ljc6-col.pending .ljc6-cseal{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .ljc6-col.doubt .ljc6-cseal{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .ljc6-chb{display:flex!important;align-items:baseline!important;gap:2mm!important;min-width:0!important}
body .ljc6-chb b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;
 letter-spacing:.22em!important;color:var(--ink)!important;line-height:1.3!important}
body .ljc6-chb i{font-style:normal!important;font-family:var(--num)!important;font-size:7pt!important;
 font-weight:600!important;color:var(--muted)!important;margin-left:auto!important}
body .ljc6-col.ok .ljc6-chb b{color:var(--jade-deep)!important}
body .ljc6-col.pending .ljc6-chb b{color:var(--ochre)!important}
body .ljc6-col.doubt .ljc6-chb b{color:var(--cinnabar)!important}
body .ljc6-items{display:flex!important;flex-direction:column!important}
body .ljc6-it{padding:2.8mm 4mm 2.6mm!important;border-bottom:.5pt dotted var(--line2)!important;background:transparent!important}
body .ljc6-it:last-child{border-bottom:0!important}
body .ljc6-it-top{display:flex!important;align-items:baseline!important;gap:2.2mm!important;margin-bottom:1mm!important}
body .ljc6-no{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important;flex:0 0 auto!important;letter-spacing:.02em!important}
body .ljc6-col.ok .ljc6-no{color:var(--jade-deep)!important}
body .ljc6-col.pending .ljc6-no{color:var(--ochre)!important}
body .ljc6-col.doubt .ljc6-no{color:var(--cinnabar)!important}
body .ljc6-it-top b{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.03em!important;line-height:1.5!important}
body .ljc6-it-b{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ljc6-it-b b{color:var(--ink)!important}
body .ljc6-it-n{display:flex!important;gap:1.8mm!important;align-items:baseline!important;margin:1.2mm 0 0!important;
 padding-top:1.1mm!important;border-top:.5pt solid var(--line)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .ljc6-an{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
 width:4.6mm!important;height:4.6mm!important;font-family:var(--serif)!important;font-size:6.6pt!important;font-weight:700!important;
 color:var(--cinnabar)!important;border:.5pt solid var(--cinnabar)!important;line-height:1!important;transform:translateY(.3mm)!important}

/* ===== ⑧ 刻漏谱 ===== */
body .lj-timing.ljtm6{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljtm6-head{background:var(--ink)!important;border-bottom:0!important;padding:3.4mm 4mm!important;align-items:flex-start!important}
body .ljtm6-head .ljtm6-hb b{color:#fff!important;font-size:13pt!important}
body .ljtm6-head .ljtm6-hb i{color:rgba(255,255,255,.62)!important}
body .ljtm6-mark{width:8.6mm!important;height:8.6mm!important;font-size:12pt!important;background:var(--fox-deep)!important;color:#fff!important;margin-top:.4mm!important}
body .ljtm6-list{list-style:none!important;margin:0!important;padding:0!important}
body .ljtm6-list>li{margin:0!important}
body .ljtm6-row{position:relative!important;display:grid!important;grid-template-columns:15mm minmax(0,1fr)!important;
 gap:0 3.4mm!important;padding:0 4mm 0 0!important;background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .ljtm6-row:nth-child(even){background:#FCFAF5!important}
body .ljtm6-row:last-child{border-bottom:0!important}
body .ljtm6-rail{position:relative!important;display:flex!important;align-items:flex-start!important;justify-content:center!important;
 padding:3.2mm 0 0!important}
body .ljtm6-rail::after{content:""!important;position:absolute!important;top:0!important;bottom:0!important;right:0!important;
 width:.5pt!important;background:var(--line)!important}
body .ljtm6-no{position:relative!important;z-index:1!important;font-family:var(--serif)!important;font-size:11.6pt!important;
 font-weight:700!important;color:var(--fox-deep)!important;line-height:1.2!important;background:inherit!important;padding:0 1mm!important}
body .ljtm6-no.zhi{color:var(--cinnabar)!important}
body .ljtm6-node{position:absolute!important;top:5.4mm!important;right:-1.1mm!important;width:2.2mm!important;height:2.2mm!important;
 background:#fff!important;border:.8pt solid var(--fox-deep)!important;transform:rotate(45deg)!important;z-index:2!important}
body .ljtm6-row:first-child .ljtm6-node{background:var(--fox-deep)!important}
body .ljtm6-row.mute .ljtm6-node{border-color:var(--cinnabar)!important;background:#fff!important}
body .ljtm6-main{display:grid!important;grid-template-columns:46mm minmax(0,1fr)!important;gap:0 4mm!important;
 align-items:baseline!important;padding:3mm 0 2.8mm 3.4mm!important;min-width:0!important}
body .ljtm6-h{display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:.6mm!important;min-width:0!important}
body .ljtm6-h i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.1pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.5!important}
body .ljtm6-h b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.52!important}
body .ljtm6-v{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important;min-width:0!important;overflow-wrap:anywhere!important}
body .ljtm6-v b{font-weight:700!important;color:var(--ink)!important;
 background:linear-gradient(transparent 66%,var(--fox-wash) 66%)!important;padding:0 .3mm!important}
body .ljtm6-row.mute{background:#FBF4F1!important;box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body .ljtm6-row.mute .ljtm6-h i{color:var(--cinnabar)!important}
body .ljtm6-seal{display:inline-block!important;margin-top:.8mm!important;padding:.1mm 1.6mm!important;
 border:.8pt solid var(--cinnabar)!important;font-family:var(--serif)!important;font-size:7.2pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--cinnabar)!important;line-height:1.5!important;background:#fff!important}

/* ===== ③ 传案牍 ===== */
body .lj-chuan-detail.ljcd6{margin:3mm 0 4.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljcd6-shell{display:grid!important;grid-template-columns:21mm minmax(0,1fr)!important;min-height:100%!important}
body .ljcd6-rail{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;
 gap:2mm!important;padding:4.4mm 0 3.4mm!important;color:#fff!important;background:var(--ink)!important}
body .ljcd6-rail.first{background:linear-gradient(180deg,var(--fox-deep) 0,#A8431A 100%)!important}
body .ljcd6-rail.mid{background:linear-gradient(180deg,#2E2A25 0,var(--ink) 100%)!important}
body .ljcd6-rail.last{background:linear-gradient(180deg,var(--jade-deep) 0,#1B5A49 100%)!important}
body .ljcd6-rail::before{content:""!important;position:absolute!important;inset:1.5mm!important;border:.5pt solid rgba(255,255,255,.32)!important;pointer-events:none!important}
body .ljcd6-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:11mm!important;height:11mm!important;border:1pt solid rgba(255,255,255,.82)!important;
 font-family:var(--serif)!important;font-size:19pt!important;font-weight:700!important;line-height:1!important;color:#fff!important;
 margin-top:.6mm!important}
body .ljcd6-chuan{font-family:var(--serif)!important;font-size:9pt!important;font-weight:700!important;
 letter-spacing:.3em!important;color:rgba(255,255,255,.86)!important;line-height:1.4!important;text-indent:.3em!important}
body .ljcd6-god{margin-top:auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8.6pt!important;font-weight:700!important;writing-mode:vertical-rl!important;letter-spacing:.24em!important;
 color:rgba(255,255,255,.95)!important;line-height:1.35!important;padding-bottom:1mm!important}
body .ljcd6-main{position:relative!important;min-width:0!important;background:#fff!important;padding:0 0 0 0!important;overflow:hidden!important}
body .ljcd6-wm{position:absolute!important;right:5mm!important;bottom:-6mm!important;font-family:var(--serif)!important;
 font-size:86pt!important;font-weight:700!important;line-height:1!important;color:rgba(28,25,22,.045)!important;
 pointer-events:none!important;user-select:none!important;z-index:0!important}
body .ljcd6-head{position:relative!important;z-index:1!important;display:flex!important;align-items:baseline!important;
 justify-content:space-between!important;gap:2mm 4mm!important;flex-wrap:wrap!important;
 padding:3mm 4mm 2.4mm!important;background:#FCFAF5!important;border-bottom:.5pt solid var(--line)!important}
body .ljcd6-ttl{display:flex!important;align-items:baseline!important;gap:2.2mm!important}
body .ljcd6-ttl span{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--ink)!important;line-height:1.3!important}
body .ljcd6-ttl b{font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1!important}
body .ljcd6-rail.last ~ .ljcd6-main .ljcd6-ttl b{color:var(--jade-deep)!important}
body .ljcd6-rail.mid ~ .ljcd6-main .ljcd6-ttl b{color:var(--ink)!important}
body .ljcd6-ttl em{font-style:normal!important;font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--faint)!important}
body .ljcd6-tags{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;align-items:center!important}
body .ljcd6-tag{display:inline-block!important;padding:.2mm 1.6mm!important;border:.5pt solid var(--line2)!important;
 background:#fff!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ink2)!important;line-height:1.55!important;white-space:nowrap!important}
body .ljcd6-tag.kong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body .ljcd6-list{list-style:none!important;margin:0!important;padding:0!important;position:relative!important;z-index:1!important}
body .ljcd6-list>li{margin:0!important}
body .ljcd6-row{display:grid!important;grid-template-columns:27mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:baseline!important;padding:2.8mm 4mm 2.6mm!important;border-bottom:.5pt solid var(--line)!important;background:transparent!important}
body .ljcd6-row:last-child{border-bottom:0!important}
body .ljcd6-k{display:flex!important;align-items:baseline!important;gap:1.8mm!important;min-width:0!important}
body .ljcd6-kno{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.3!important;flex:0 0 auto!important}
body .ljcd6-k i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.3pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--muted)!important;line-height:1.55!important}
body .ljcd6-v{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.82!important;color:var(--ink2)!important;overflow-wrap:anywhere!important;min-width:0!important}
body .ljcd6-v b{color:var(--ink)!important;font-weight:700!important}
body .ljcd6-row.concl{background:#FCF8F3!important;box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body .ljcd6-row.concl .ljcd6-kno{color:var(--cinnabar)!important}
body .ljcd6-row.concl .ljcd6-v{color:var(--ink)!important}

/* ===== ② 宗门谱 ===== */
body .lj-gates.ljgt6{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljgt6-leg{display:flex!important;align-items:baseline!important;gap:2.6mm!important;flex-wrap:wrap!important;
 padding:2.6mm 4mm 2mm!important;background:#FCFAF5!important;border-bottom:.5pt solid var(--line)!important;border-top:.5pt solid var(--line)!important}
body .ljgt6-leg b{font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 letter-spacing:.2em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .ljgt6-off .ljgt6-leg b{color:var(--muted)!important}
body .ljgt6-leg em{font-style:normal!important;font-family:var(--serif)!important;font-size:8.4pt!important;
 font-weight:700!important;color:var(--ink)!important;padding:.1mm 1.6mm!important;border:.5pt solid var(--line2)!important;line-height:1.5!important}
body .ljgt6-leg span{font-family:var(--sans)!important;font-size:6.1pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;margin-left:auto!important}
body .ljgt6-ok{padding:0!important}
body .ljgt6-okgrid{display:flex!important;flex-wrap:wrap!important;gap:3.4mm!important;padding:3.6mm 4mm 4mm!important;background:#fff!important}
body .ljgt6-card{position:relative!important;flex:1 1 58mm!important;min-width:0!important;padding:3mm 3.6mm 2.8mm!important;
 background:linear-gradient(180deg,#FCF8F2 0,#fff 100%)!important;border:.5pt solid var(--line2)!important;
 border-top:1.6pt solid var(--fox-deep)!important}
body .ljgt6-card.mid{border-top-color:var(--ochre)!important;background:linear-gradient(180deg,#FDFAF3 0,#fff 100%)!important}
body .ljgt6-cardh{display:flex!important;align-items:baseline!important;gap:2.2mm!important;margin-bottom:1.6mm!important}
body .ljgt6-stamp{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
 width:8mm!important;height:8mm!important;background:var(--jade-deep)!important;color:#fff!important;
 font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important;
 transform:rotate(-2deg)!important;margin-right:.2mm!important}
body .ljgt6-card.mid .ljgt6-stamp{background:var(--ochre)!important}
body .ljgt6-cardh b{font-family:var(--serif)!important;font-size:16pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.2!important}
body .ljgt6-cardh em{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;letter-spacing:.04em!important;
 padding:.15mm 1.4mm!important;border:.7pt solid var(--jade-deep)!important;color:var(--jade-deep)!important;line-height:1.5!important;white-space:nowrap!important}
body .ljgt6-card.mid .ljgt6-cardh em{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .ljgt6-card p{margin:1mm 0 0!important;font-family:var(--serif)!important;font-size:8.2pt!important;
 font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .ljgt6-card p i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--faint)!important;margin-right:1.6mm!important;padding:.1mm 1.1mm!important;
 border:.5pt solid var(--line)!important;background:#fff!important;line-height:1.5!important}
body .ljgt6-card p b{color:var(--ink)!important}
body .ljgt6-off{border-top:.5pt solid var(--line)!important}
body .ljgt6-offlist{columns:2!important;column-gap:8mm!important;padding:2.6mm 4mm 3mm!important;background:#fff!important}
body .ljgt6-orow{break-inside:avoid!important;page-break-inside:avoid!important;padding:1.8mm 0 1.7mm!important;
 border-bottom:.5pt dotted var(--line2)!important}
body .ljgt6-orow>b{display:inline-block!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:700!important;color:var(--ink2)!important;letter-spacing:.03em!important;line-height:1.5!important}
body .ljgt6-dot{display:inline-block!important;width:1.3mm!important;height:1.3mm!important;background:var(--line2)!important;
 margin-right:1.8mm!important;transform:rotate(45deg)!important;vertical-align:.2mm!important}
body .ljgt6-orow p{margin:.5mm 0 0!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 font-weight:600!important;line-height:1.62!important;color:var(--muted)!important}
body .ljgt6-orow p i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.4pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--faint)!important;margin-right:1.2mm!important}
body .ljgt6-orow p b{color:var(--ink2)!important}

/* ===== ① 匾额格局志 ===== */
body .lj-signs.ljsg6{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljsg6-plaque{position:relative!important;display:flex!important;align-items:center!important;gap:4mm!important;
 flex-wrap:wrap!important;padding:4.2mm 4mm 3.8mm!important;
 background:linear-gradient(180deg,#FBF6EE 0,#FDFAF5 100%)!important;border-bottom:.5pt solid var(--line)!important}
body .ljsg6-plaque .ljsg6-seal{width:11mm!important;height:11mm!important;font-size:15pt!important;transform:rotate(-2deg)!important;
 box-shadow:inset 0 0 0 .6pt rgba(255,255,255,.42)!important}
body .ljsg6-main{display:flex!important;flex-direction:column!important;gap:1mm!important;min-width:0!important;flex:1 1 80mm!important}
body .ljsg6-main i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.16em!important;color:var(--muted)!important}
body .ljsg6-main b{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;
 letter-spacing:.02em!important;color:var(--fox-deep)!important;line-height:1.22!important}
body .ljsg6-main em{font-style:normal!important;font-family:var(--serif)!important;font-size:10pt!important;
 font-weight:600!important;color:var(--muted)!important;line-height:1.5!important}
body .ljsg6-src{flex:1 1 100%!important;margin:0!important;padding-top:1.6mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.62!important;color:var(--muted)!important}
body .ljsg6-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;
 background:var(--line)!important;padding:0!important}
body .ljsg6-item{position:relative!important;display:grid!important;grid-template-columns:23mm minmax(0,1fr)!important;
 gap:0 3.2mm!important;align-items:start!important;min-width:0!important;padding:2.8mm 4mm 2.8mm 0!important;background:#fff!important}
body .ljsg6-item:nth-child(even){background:#FCFAF5!important}
body .ljsg6-k{display:flex!important;flex-direction:column!important;align-items:flex-end!important;gap:1.2mm!important;
 padding-left:3mm!important;min-width:0!important}
body .ljsg6-k i{font-style:normal!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--muted)!important;line-height:1.5!important;text-align:right!important;
 writing-mode:vertical-rl!important}
body .ljsg6-tone{font-style:normal!important;font-family:var(--serif)!important;font-size:6.6pt!important;font-weight:700!important;
 width:5mm!important;height:5mm!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;
 border:.7pt solid var(--line2)!important;line-height:1!important}
body .ljsg6-tone.ji{color:var(--jade-deep)!important;border-color:var(--jade-deep)!important;background:#F4FAF7!important}
body .ljsg6-tone.xiong{color:var(--cinnabar)!important;border-color:var(--cinnabar)!important;background:#FDF6F4!important}
body .ljsg6-tone.mid{color:var(--ochre)!important;border-color:var(--ochre)!important;background:#FDFAF3!important}
body .ljsg6-b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.76!important;color:var(--ink2)!important;overflow-wrap:anywhere!important;min-width:0!important}
body .ljsg6-b b{color:var(--ink)!important}
body .ljsg6-b em{display:block!important;margin-top:.6mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;font-weight:600!important;line-height:1.64!important;color:var(--muted)!important}
body .ljsg6-keys .ljsg6-item{grid-column:1/-1!important;background:#F3FAF6!important;
 box-shadow:inset 2.4pt 0 0 var(--jade-deep)!important;grid-template-columns:23mm minmax(0,1fr)!important}
body .ljsg6-keys .ljsg6-k i{color:var(--jade-deep)!important}
body .ljsg6-keys .ljsg6-b{font-size:9.4pt!important;color:var(--ink)!important}

/* ===== 批注笺 ===== */
body .lj-notes.ljnt6{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljnt6-list{display:flex!important;flex-direction:column!important}
body .ljnt6-item{position:relative!important;display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;
 gap:0 3.4mm!important;align-items:start!important;padding:3mm 4mm 2.8mm 0!important;border-bottom:.5pt solid var(--line)!important;
 background:#fff!important;overflow:hidden!important}
body .ljnt6-item:nth-child(even){background:#FCFAF5!important}
body .ljnt6-item:last-child{border-bottom:0!important}
body .ljnt6-item::after{content:"批"!important;position:absolute!important;right:3.4mm!important;bottom:-2.6mm!important;
 font-family:var(--serif)!important;font-size:26pt!important;font-weight:700!important;line-height:1!important;
 color:rgba(194,83,27,.06)!important;pointer-events:none!important}
body .ljnt6-rail{display:flex!important;flex-direction:column!important;align-items:center!important;gap:1.4mm!important;
 padding:0 0 0 3mm!important;border-right:.5pt solid var(--line)!important;min-height:100%!important}
body .ljnt6-no{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;
 color:var(--fox-deep)!important;line-height:1.1!important}
body .ljnt6-pi{font-style:normal!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;
 color:var(--cinnabar)!important;letter-spacing:.1em!important;writing-mode:vertical-rl!important;line-height:1.2!important;
 border:.5pt solid var(--cinnabar)!important;padding:.8mm .2mm!important;margin-top:.6mm!important}
body .ljnt6-body{position:relative!important;z-index:1!important;min-width:0!important}
body .ljnt6-body>b{display:block!important;font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
 letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.5!important;margin-bottom:.8mm!important}
body .ljnt6-body p{margin:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.86!important;color:var(--ink2)!important;text-align:justify!important;text-justify:inter-ideograph!important}
body .ljnt6-body p b{color:var(--ink)!important;font-weight:700!important}

/* ===== 订正牍 ===== */
body .lj-correct.ljcr6{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljcr6-list{display:flex!important;flex-direction:column!important}
body .ljcr6-row{position:relative!important;display:grid!important;grid-template-columns:30mm minmax(0,1fr)!important;
 gap:0 3.4mm!important;align-items:start!important;padding:3mm 4mm 2.8mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .ljcr6-row:nth-child(even){background:#FCFAF5!important}
body .ljcr6-row:last-child{border-bottom:0!important}
body .ljcr6-k{display:flex!important;align-items:flex-start!important;gap:2mm!important;min-width:0!important}
body .ljcr6-mark{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
 width:6.2mm!important;height:6.2mm!important;border:.8pt solid var(--line2)!important;font-family:var(--serif)!important;
 font-size:8.4pt!important;font-weight:700!important;color:var(--muted)!important;line-height:1!important;background:#fff!important}
body .ljcr6-k i{font-style:normal!important;font-family:var(--serif)!important;font-size:8.4pt!important;font-weight:700!important;
 letter-spacing:.08em!important;color:var(--ink2)!important;line-height:1.55!important}
body .ljcr6-v{font-family:var(--serif)!important;font-size:8.5pt!important;font-weight:600!important;
 line-height:1.8!important;color:var(--ink2)!important;overflow-wrap:anywhere!important;min-width:0!important}
body .ljcr6-v b{color:var(--ink)!important}
body .ljcr6-row.bad{background:#FDF6F4!important;box-shadow:inset 2.4pt 0 0 var(--cinnabar)!important}
body .ljcr6-row.bad .ljcr6-mark{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#fff!important}
body .ljcr6-row.bad .ljcr6-k i{color:var(--cinnabar)!important}
body .ljcr6-row.concl{background:#F3FAF6!important;box-shadow:inset 2.4pt 0 0 var(--jade-deep)!important}
body .ljcr6-row.concl .ljcr6-mark{border-color:var(--jade-deep)!important;color:#fff!important;background:var(--jade-deep)!important}
body .ljcr6-row.concl .ljcr6-k i{color:var(--jade-deep)!important}

/* ===== 两说 / 三说并议 ===== */
body .at-options.lj-debate,body .at-dossiers.lj-debate{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;
 background:#fff!important;border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;
 border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important;gap:0!important}
body .ljdb6-grid{position:relative!important;display:grid!important;gap:0!important;background:#fff!important;padding:0!important}
body .ljdb6-grid.cols-1{grid-template-columns:1fr!important}
body .ljdb6-grid.cols-2{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .ljdb6-grid.cols-3{grid-template-columns:repeat(3,minmax(0,1fr))!important}
body .ljdb6-card{position:relative!important;display:flex!important;flex-direction:column!important;min-width:0!important;
 padding:0 0 0!important;background:#fff!important;border-bottom:0!important}
body .ljdb6-grid.cols-2 .ljdb6-card+.ljdb6-card{border-left:1px dashed var(--line2)!important}
body .ljdb6-grid.cols-3 .ljdb6-card+.ljdb6-card{border-left:1px dashed var(--line2)!important}
body .ljdb6-grid.cols-2 .ljdb6-card:first-child::after{content:"对"!important;position:absolute!important;z-index:3!important;
 top:12mm!important;right:-3.5mm!important;width:7mm!important;height:7mm!important;display:flex!important;
 align-items:center!important;justify-content:center!important;background:#fff!important;border:.8pt solid var(--cinnabar)!important;
 font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;color:var(--cinnabar)!important;line-height:1!important}
body .ljdb6-card.ping{background:linear-gradient(180deg,#FCFAF4 0,#fff 26%)!important}
body .ljdb6-card.qu{background:linear-gradient(180deg,#F5FBF8 0,#fff 26%)!important}
body .ljdb6-card.off{background:linear-gradient(180deg,#F7F6F3 0,#fff 26%)!important}
body .ljdb6-ch{display:flex!important;align-items:center!important;gap:2.4mm!important;padding:3.2mm 4mm 2.4mm!important;
 border-bottom:.5pt solid var(--line)!important;flex-wrap:wrap!important}
body .ljdb6-alpha{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
 width:9mm!important;height:9mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;
 font-size:12pt!important;font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .ljdb6-card.qu .ljdb6-alpha{background:var(--jade-deep)!important}
body .ljdb6-card.ping .ljdb6-alpha{background:var(--fox-deep)!important}
body .ljdb6-card.off .ljdb6-alpha{background:var(--muted)!important}
body .ljdb6-ch b{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;
 letter-spacing:.03em!important;color:var(--ink)!important;line-height:1.4!important;min-width:0!important}
body .ljdb6-stamp{margin-left:auto!important;flex:0 0 auto!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:8pt!important;font-weight:700!important;letter-spacing:.12em!important;padding:.2mm 1.8mm!important;line-height:1.5!important;
 border:.8pt solid var(--line2)!important;color:var(--muted)!important;background:#fff!important;transform:rotate(-2deg)!important}
body .ljdb6-card.qu .ljdb6-stamp{border-color:var(--cinnabar)!important;background:var(--cinnabar)!important;color:#fff!important}
body .ljdb6-card.ping .ljdb6-stamp{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:#F4FAF7!important}
body .ljdb6-fs{display:flex!important;flex-direction:column!important;padding:1mm 4mm 1.4mm!important;flex:1 1 auto!important}
body .ljdb6-f{padding:2.4mm 0 2.2mm!important;border-bottom:.5pt dotted var(--line2)!important}
body .ljdb6-f:last-child{border-bottom:0!important}
body .ljdb6-f i{display:block!important;font-style:normal!important;font-family:var(--sans)!important;font-size:5.9pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--muted)!important;margin-bottom:.8mm!important;line-height:1.4!important}
body .ljdb6-f p{margin:0!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.78!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ljdb6-f p b{color:var(--ink)!important}
body .ljdb6-v{display:flex!important;align-items:baseline!important;gap:3mm!important;flex-wrap:wrap!important;
 margin:auto 0 0!important;padding:2.8mm 4mm 3mm!important;background:#FCFAF5!important;border-top:.5pt solid var(--line)!important}
body .ljdb6-v>span{flex:0 0 auto!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--cinnabar)!important;padding:.2mm 1.4mm!important;border:.5pt solid var(--cinnabar)!important;line-height:1.5!important}
body .ljdb6-v>div{flex:1 1 60mm!important;min-width:0!important;font-family:var(--serif)!important;font-size:8.8pt!important;
 font-weight:700!important;line-height:1.7!important;color:var(--ink)!important;overflow-wrap:anywhere!important}
body .ljdb6-card.qu .ljdb6-v>span{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important}
body .ljdb6-card.off .ljdb6-v>span{border-color:var(--muted)!important;color:var(--muted)!important}
body .ljdb6-card.off .ljdb6-v>div{color:var(--muted)!important}

/* —— v6 响应式 —— */
@media screen and (max-width:760px){
 body .ljc6-cols.cols-2,body .ljc6-cols.cols-3{grid-template-columns:1fr!important}
 body .ljtm6-main{grid-template-columns:1fr!important;gap:1mm!important;padding-left:3mm!important}
 body .ljcd6-shell{grid-template-columns:14mm minmax(0,1fr)!important}
 body .ljcd6-seal{width:8.4mm!important;height:8.4mm!important;font-size:14pt!important}
 body .ljcd6-row{grid-template-columns:1fr!important;gap:.8mm!important;padding:2.6mm 3mm!important}
 body .ljgt6-offlist{columns:1!important}
 body .ljsg6-grid{grid-template-columns:1fr!important}
 body .ljsg6-item{grid-template-columns:18mm minmax(0,1fr)!important;padding-right:3mm!important}
 body .ljcr6-row{grid-template-columns:1fr!important;gap:.8mm!important;padding:2.6mm 3mm!important}
 body .ljdb6-grid.cols-2,body .ljdb6-grid.cols-3{grid-template-columns:1fr!important}
 body .ljdb6-grid.cols-2 .ljdb6-card+.ljdb6-card{border-left:0!important;border-top:1px dashed var(--line2)!important}
 body .ljdb6-grid.cols-3 .ljdb6-card+.ljdb6-card{border-left:0!important;border-top:1px dashed var(--line2)!important}
 body .ljdb6-grid.cols-2 .ljdb6-card:first-child::after{display:none!important}
 body .ljnt6-item{grid-template-columns:14mm minmax(0,1fr)!important;padding-right:3mm!important}
 body .ljsg6-main b{font-size:18pt!important}
}
"""

CSS_V2 = CSS_V2 + CSS_V6


def polish_v6(soup):
    """v6 典藏重设计后置层（在 polish 之后由 report_atlas.apply 调用）。"""
    if soup is None:
        return soup
    _cert6(soup)
    _timing6(soup)
    _chuan6(soup)
    _gates6(soup)
    _signs7(soup)
    _notes6(soup)
    _correct6(soup)
    _debate6(soup)
    return soup


CSS_V7 = r"""
/* ===== 04 大六壬 v7 规范校准（严格对齐《报告视觉设计规范》：白纸墨线 / 字号克制 / 少色块 / 无渐变） ===== */

/* —— 章题字号收敛（大六壬专属；长章题如「分歧 乙 …」不再压版） —— */
body[data-shufa="daliuren"] h2 .h2-t{font-size:16.6pt!important;line-height:1.42!important;letter-spacing:.01em!important;font-weight:700!important}

/* —— 题首统一：白纸 + 下 0.5pt 发丝线 + 6.6mm 细线方章 + 10.8pt 衬线题（取消墨底/大色块/旋转） —— */
body .ljc6-head,body .ljtm6-head,body .ljgt6-head,body .ljnt6-head,body .ljcr6-head,body .ljdb6-head,body .ljsg7-head{
 background:#fff!important;border-bottom:.5pt solid var(--line2)!important;padding:2.6mm 4mm 2.3mm!important;
 justify-content:flex-start!important;align-items:center!important;gap:2.4mm!important}
body .ljc6-seal,body .ljtm6-mark,body .ljgt6-seal,body .ljnt6-seal,body .ljcr6-seal,body .ljdb6-seal,body .ljsg7-seal{
 width:6.6mm!important;height:6.6mm!important;background:#fff!important;box-shadow:none!important;
 font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;line-height:1!important;
 border:.8pt solid currentColor!important;transform:none!important;margin:0!important}
body .ljc6-seal{color:var(--cinnabar)!important}
body .ljtm6-mark{color:var(--fox-deep)!important}
body .ljgt6-seal{color:var(--ink)!important}
body .ljnt6-seal{color:var(--fox-deep)!important}
body .ljcr6-seal{color:var(--cinnabar)!important}
body .ljdb6-seal{color:var(--ink)!important}
body .ljsg7-seal{color:var(--fox-deep)!important}
body .ljc6-ttl b,body .ljtm6-hb b,body .ljgt6-hb b,body .ljnt6-hb b,body .ljcr6-hb b,body .ljdb6-hb b,body .ljsg7-hb b{
 font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;letter-spacing:.12em!important;
 color:var(--ink)!important;line-height:1.4!important}
body .ljc6-ttl i,body .ljtm6-hb i,body .ljgt6-hb i,body .ljnt6-hb i,body .ljcr6-hb i,body .ljdb6-hb i,body .ljsg7-hb i{
 font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--muted)!important;line-height:1.5!important}
body .ljtm6-head .ljtm6-hb b{color:var(--ink)!important}
body .ljtm6-head .ljtm6-hb i{color:var(--muted)!important}
body .ljc6-head{justify-content:space-between!important}
body .ljc6-tally{gap:4.4mm!important}
body .ljc6-tal b{font-size:14.6pt!important;font-weight:700!important}
body .ljc6-tal i{font-size:6pt!important;color:var(--muted)!important}
body .ljc6-cseal{width:7.4mm!important;height:7.4mm!important;font-size:10.4pt!important;transform:none!important;border-width:.8pt!important}
body .ljc6-chb b{font-size:10pt!important;letter-spacing:.16em!important}

/* —— 传案牍书脊改瓷白：取消饱和渐变，仅留 1 色 2.2pt 左缘 + 细线方印（初狐橙 / 中赭 / 末青玉） —— */
body .ljcd6-shell.first{--ljcd-ac:var(--fox-deep)}
body .ljcd6-shell.mid{--ljcd-ac:var(--ochre)}
body .ljcd6-shell.last{--ljcd-ac:var(--jade-deep)}
body .ljcd6-rail,body .ljcd6-rail.first,body .ljcd6-rail.mid,body .ljcd6-rail.last{
 background:#FCFAF5!important;color:var(--ink)!important;border-right:.5pt solid var(--line2)!important;
 box-shadow:inset 2.2pt 0 0 var(--ljcd-ac,var(--ink))!important}
body .ljcd6-rail::before{display:none!important}
body .ljcd6-seal{width:9.4mm!important;height:9.4mm!important;border:.9pt solid var(--ljcd-ac,var(--ink))!important;
 color:var(--ljcd-ac,var(--ink))!important;background:#fff!important;font-size:14pt!important;line-height:1!important}
body .ljcd6-chuan{color:var(--muted)!important;font-size:7pt!important;letter-spacing:.28em!important}
body .ljcd6-god{color:var(--ink2)!important;font-size:7.8pt!important}
body .ljcd6-ttl span{font-size:9.4pt!important;letter-spacing:.14em!important;color:var(--ink2)!important}
body .ljcd6-ttl b,body .ljcd6-rail.first ~ .ljcd6-main .ljcd6-ttl b,body .ljcd6-rail.mid ~ .ljcd6-main .ljcd6-ttl b,body .ljcd6-rail.last ~ .ljcd6-main .ljcd6-ttl b{
 font-size:13.6pt!important;color:var(--ljcd-ac,var(--ink))!important;font-weight:700!important}
body .ljcd6-ttl em{font-size:5.9pt!important}
body .ljcd6-wm{font-size:72pt!important;color:rgba(28,25,22,.04)!important}

/* —— 宗门谱：成课牌收敛 + 余门录改「规整行表」（序 / 门目 / 成课条件 / 依据 四列对齐） —— */
body .ljgt6-card{padding:2.8mm 3.4mm 2.6mm!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--jade-deep)!important}
body .ljgt6-card.mid{border-top-color:var(--ochre)!important;background:#fff!important}
body .ljgt6-cardh b{font-size:12.4pt!important;letter-spacing:.04em!important}
body .ljgt6-stamp{width:6.8mm!important;height:6.8mm!important;font-size:9.4pt!important;transform:none!important}
body .ljgt6-cardh em{font-size:6.8pt!important;padding:.1mm 1.2mm!important;border-width:.6pt!important}
body .ljgt6-card p{font-size:8pt!important;line-height:1.68!important}
body .ljgt6-offlist.ljgt7-tbl{columns:auto!important;display:block!important;padding:0!important;background:#fff!important}
body .ljgt7-tr{display:grid!important;grid-template-columns:9mm 31mm minmax(0,.9fr) minmax(0,1.25fr)!important;
 gap:0 3mm!important;align-items:start!important;padding:1.9mm 4mm 1.8mm!important;
 border-bottom:.5pt solid var(--line)!important;background:#fff!important;break-inside:auto!important;margin:0!important}
body .ljgt7-tr:nth-child(even){background:#FCFCFA!important}
body .ljgt7-th{background:#FCFAF5!important;border-top:.5pt solid var(--ink)!important;
 border-bottom:.5pt solid var(--line2)!important;padding:1.8mm 4mm!important;
 font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--muted)!important;line-height:1.5!important}
body .ljgt7-tr .ljgt7-no{font-style:normal!important;font-family:var(--num)!important;font-size:6.6pt!important;
 font-weight:600!important;color:var(--faint)!important;line-height:1.8!important;letter-spacing:.04em!important}
body .ljgt7-tr b.ljgt7-nm{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;
 color:var(--ink)!important;line-height:1.6!important;letter-spacing:.02em!important}
body .ljgt7-tr p.ljgt7-cond,body .ljgt7-tr p.ljgt7-why{margin:0!important;font-family:var(--serif)!important;
 font-size:7.6pt!important;font-weight:600!important;line-height:1.64!important;color:var(--muted)!important;
 overflow-wrap:anywhere!important}
body .ljgt7-tr p.ljgt7-cond{color:var(--ink2)!important}
body .ljgt7-tr:last-child{border-bottom:0!important}

/* —— 格局志 v7：白纸匾栏 + 细线引题 + 双栏档案条（无大字号、无满屏大色块） —— */
body .lj-signs.ljsg7{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljsg7-lead{display:grid!important;grid-template-columns:31mm minmax(0,1fr)!important;gap:0 3.4mm!important;
 align-items:start!important;padding:3.4mm 4mm 3.2mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .ljsg7-lead-k{display:flex!important;align-items:baseline!important;gap:1.6mm!important;padding-top:.6mm!important}
body .ljsg7-lead-k i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;
 font-weight:700!important;letter-spacing:.12em!important;color:var(--muted)!important;line-height:1.6!important}
body .ljsg7-lead-v{min-width:0!important}
body .ljsg7-lead-t{display:flex!important;align-items:baseline!important;gap:2.4mm!important;flex-wrap:wrap!important}
body .ljsg7-lead-t b{font-family:var(--serif)!important;font-size:13.4pt!important;font-weight:700!important;
 letter-spacing:.02em!important;color:var(--ink)!important;line-height:1.4!important}
body .ljsg7-lead-t em{font-style:normal!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:600!important;color:var(--muted)!important;line-height:1.5!important}
body .ljsg7-lead-src{margin:1.2mm 0 0!important;padding-top:1.1mm!important;border-top:.5pt dotted var(--line2)!important;
 font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:600!important;line-height:1.6!important;color:var(--muted)!important}
body .ljsg7-dot{display:inline-block!important;width:1.3mm!important;height:1.3mm!important;flex:0 0 auto!important;
 background:var(--fox)!important;transform:translateY(-.1mm)!important}
body .ljsg7-grid{display:flex!important;flex-wrap:wrap!important;gap:1px!important;background:var(--line)!important;padding:0!important}
body .ljsg7-grid>.ljsg7-item{flex:1 1 calc(50% - .5px)!important;min-width:calc(50% - .5px)!important;
 display:grid!important;grid-template-columns:27mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:2.8mm 4mm 2.6mm!important;background:#fff!important}
body .ljsg7-grid>.ljsg7-item:last-child:nth-child(odd){flex-basis:100%!important;min-width:100%!important}
body .ljsg7-k{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:.8mm 1.6mm!important;min-width:0!important}
body .ljsg7-k i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.3pt!important;
 font-weight:700!important;letter-spacing:.1em!important;color:var(--muted)!important;line-height:1.65!important}
body .ljsg7-tone{font-style:normal!important;font-family:var(--serif)!important;font-size:6.4pt!important;font-weight:700!important;
 display:inline-flex!important;align-items:center!important;justify-content:center!important;width:4.6mm!important;height:4.6mm!important;
 border:.6pt solid var(--line2)!important;line-height:1!important;background:#fff!important}
body .ljsg7-tone.ji{color:var(--jade-deep)!important;border-color:var(--jade-deep)!important}
body .ljsg7-tone.xiong{color:var(--cinnabar)!important;border-color:var(--cinnabar)!important}
body .ljsg7-tone.mid{color:var(--ochre)!important;border-color:var(--ochre)!important}
body .ljsg7-b{font-family:var(--serif)!important;font-size:8.8pt!important;font-weight:600!important;
 line-height:1.74!important;color:var(--ink2)!important;overflow-wrap:anywhere!important;min-width:0!important}
body .ljsg7-b b{color:var(--ink)!important;font-weight:700!important}
body .ljsg7-b em{display:block!important;margin-top:.5mm!important;font-style:normal!important;font-family:var(--serif)!important;
 font-size:7.4pt!important;font-weight:600!important;line-height:1.62!important;color:var(--muted)!important}
body .ljsg7-keys{background:#F5FAF8!important;box-shadow:inset 2.4pt 0 0 var(--jade-deep)!important}
body .ljsg7-keys .ljsg7-item{display:grid!important;grid-template-columns:27mm minmax(0,1fr)!important;gap:0 3mm!important;
 align-items:start!important;padding:3mm 4mm 2.8mm!important;background:transparent!important}
body .ljsg7-keys .ljsg7-dot{background:var(--jade-deep)!important}
body .ljsg7-keys .ljsg7-k i{color:var(--jade-deep)!important}
body .ljsg7-keys .ljsg7-b{font-size:9.2pt!important;color:var(--ink)!important}

/* —— 批注笺 / 订正牍 / 并议牌：字号与印章克减，回归纸本档案 —— */
body .ljnt6-no{font-size:12pt!important}
body .ljnt6-body>b{font-size:9.8pt!important}
body .ljnt6-body p{font-size:8.6pt!important;line-height:1.84!important}
body .ljcr6-mark{width:5.8mm!important;height:5.8mm!important;font-size:8pt!important;transform:none!important}
body .ljcr6-k i{font-size:8.2pt!important}
body .ljdb6-alpha{width:7.4mm!important;height:7.4mm!important;background:#fff!important;border:.9pt solid currentColor!important;
 font-size:10pt!important;transform:none!important}
body .ljdb6-card.ping .ljdb6-alpha{background:#fff!important;color:var(--fox-deep)!important}
body .ljdb6-card.qu .ljdb6-alpha{background:#fff!important;color:var(--jade-deep)!important}
body .ljdb6-card.off .ljdb6-alpha{background:#fff!important;color:var(--muted)!important}
body .ljdb6-ch b{font-size:11pt!important}
body .ljdb6-stamp{transform:none!important;font-size:7.2pt!important;letter-spacing:.1em!important}
body .ljdb6-card.ping,body .ljdb6-card.qu{background:#fff!important}
body .ljdb6-card.off{background:#FCFCFB!important}
body .ljdb6-f p{font-size:8.4pt!important;line-height:1.78!important}
body .ljdb6-v>div{font-size:8.6pt!important}

/* —— v7 响应式 —— */
@media screen and (max-width:760px){
 body .ljc6-head,body .ljtm6-head,body .ljgt6-head,body .ljnt6-head,body .ljcr6-head,body .ljdb6-head,body .ljsg7-head{
  flex-wrap:wrap!important;gap:1.2mm 2.4mm!important}
 body .ljc6-tally{margin-left:0!important;flex-basis:100%!important}
 body .ljgt7-tr{grid-template-columns:7mm minmax(0,1fr)!important;gap:.4mm 2.4mm!important;padding:2.2mm 3mm!important}
 body .ljgt7-th{display:none!important}
 body .ljgt7-tr .ljgt7-cond,body .ljgt7-tr .ljgt7-why{grid-column:2!important}
 body .ljsg7-lead{grid-template-columns:1fr!important;gap:1.2mm!important;padding:2.8mm 3mm!important}
 body .ljsg7-grid>.ljsg7-item,body .ljsg7-keys .ljsg7-item{grid-template-columns:1fr!important;gap:.9mm!important;padding:2.4mm 3mm!important}
 body .ljsg7-grid>.ljsg7-item{flex-basis:100%!important;min-width:100%!important}
}
"""

CSS_V2 = CSS_V2 + CSS_V7


CSS_V8 = r"""
/* ===== 04 大六壬 v8：确定性标注改「三鉴长卷」（横带式）+ 余门录改「门目疏录」（两栏字典式索引） ===== */

/* —— ⑦ 三鉴长卷：横带逐鉴满行、左鉴栏右双栏条文，留白充足 —— */
body .at-cert.lj-cert.lj-cert8{display:block!important;margin:3mm 0 5.6mm!important;padding:0!important;background:#fff!important;
 border:.5pt solid var(--line2)!important;border-top:1.4pt solid var(--ink)!important;border-bottom:1.4pt solid var(--ink)!important;overflow:hidden!important}
body .ljc8-head{display:flex!important;align-items:center!important;gap:2.4mm!important;padding:2.6mm 4mm 2.3mm!important;
 background:#fff!important;border-bottom:.5pt solid var(--line2)!important;flex-wrap:wrap!important}
body .ljc8-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
 width:6.6mm!important;height:6.6mm!important;border:.8pt solid var(--cinnabar)!important;color:var(--cinnabar)!important;
 font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;line-height:1!important;background:#fff!important}
body .ljc8-ht{display:flex!important;flex-direction:column!important;gap:.5mm!important;min-width:0!important}
body .ljc8-ht b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
 letter-spacing:.12em!important;color:var(--ink)!important;line-height:1.4!important}
body .ljc8-ht i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
 letter-spacing:.06em!important;color:var(--muted)!important;line-height:1.5!important}
body .ljc8-legend{margin-left:auto!important;display:flex!important;align-items:center!important;gap:4mm!important;flex-wrap:wrap!important}
body .ljc8-legend span{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;
 font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--muted)!important}
body .ljc8-legend span b{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--ink)!important;margin-left:.4mm!important}
body .ljc8-swatch{display:inline-block!important;width:1.6mm!important;height:1.6mm!important;background:var(--line2)!important}
body .ljc8-legend span.ok .ljc8-swatch{background:var(--jade-deep)!important}
body .ljc8-legend span.pending .ljc8-swatch{background:var(--ochre)!important}
body .ljc8-legend span.doubt .ljc8-swatch{background:var(--cinnabar)!important}
body .ljc8-legend span.ok b{color:var(--jade-deep)!important}
body .ljc8-legend span.pending b{color:var(--ochre)!important}
body .ljc8-legend span.doubt b{color:var(--cinnabar)!important}
body .ljc8-bands{display:flex!important;flex-direction:column!important}
body .ljc8-band{display:grid!important;grid-template-columns:33mm minmax(0,1fr)!important;gap:0!important;
 border-bottom:.5pt solid var(--line2)!important;background:#fff!important}
body .ljc8-band:last-child{border-bottom:0!important}
body .ljc8-rail{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:flex-start!important;
 gap:1.4mm!important;padding:4.2mm 2mm 3.4mm!important;text-align:center!important;border-right:.5pt solid var(--line2)!important}
body .ljc8-band.ok .ljc8-rail{background:#F5FAF8!important;box-shadow:inset 2.6pt 0 0 var(--jade-deep)!important}
body .ljc8-band.pending .ljc8-rail{background:#FDFAF3!important;box-shadow:inset 2.6pt 0 0 var(--ochre)!important}
body .ljc8-band.doubt .ljc8-rail{background:#FDF6F4!important;box-shadow:inset 2.6pt 0 0 var(--cinnabar)!important}
body .ljc8-kseal{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:10.4mm!important;height:10.4mm!important;border:1pt solid var(--jade-deep)!important;color:var(--jade-deep)!important;
 font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;line-height:1!important;background:#fff!important}
body .ljc8-band.pending .ljc8-kseal{border-color:var(--ochre)!important;color:var(--ochre)!important}
body .ljc8-band.doubt .ljc8-kseal{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important}
body .ljc8-rail b{font-family:var(--serif)!important;font-size:11.6pt!important;font-weight:700!important;
 letter-spacing:.2em!important;color:var(--ink)!important;line-height:1.4!important;text-indent:.2em!important}
body .ljc8-rail em{font-style:normal!important;font-family:var(--num)!important;font-size:7pt!important;font-weight:600!important;
 color:var(--muted)!important;letter-spacing:.04em!important}
body .ljc8-items{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0 8mm!important;
 padding:3mm 4mm 3mm 4.4mm!important;align-content:start!important}
body .ljc8-it{padding:2.4mm 0 2.2mm!important;border-top:.5pt dotted var(--line2)!important;min-width:0!important}
body .ljc8-it:nth-child(-n+2){border-top:0!important;padding-top:.8mm!important}
body .ljc8-it:last-child:nth-child(odd){grid-column:1/-1!important}
body .ljc8-it-h{display:flex!important;align-items:baseline!important;gap:2mm!important}
body .ljc8-no{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;line-height:1.3!important;
 flex:0 0 auto!important;color:var(--fox-deep)!important}
body .ljc8-band.ok .ljc8-no{color:var(--jade-deep)!important}
body .ljc8-band.pending .ljc8-no{color:var(--ochre)!important}
body .ljc8-band.doubt .ljc8-no{color:var(--cinnabar)!important}
body .ljc8-it-h b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;
 letter-spacing:.02em!important;color:var(--ink)!important;line-height:1.5!important}
body .ljc8-it-b{margin-top:.7mm!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;
 line-height:1.74!important;color:var(--ink2)!important;overflow-wrap:anywhere!important}
body .ljc8-it-b b{color:var(--ink)!important}
body .ljc8-it-n{display:flex!important;gap:1.7mm!important;align-items:baseline!important;margin:1mm 0 0!important;
 font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.68!important;color:var(--muted)!important}
body .ljc8-nk{flex:0 0 auto!important;font-family:var(--serif)!important;font-size:6.8pt!important;font-weight:700!important;
 letter-spacing:.1em!important;color:var(--fox-deep)!important;line-height:1.6!important}
body .ljc8-nk::after{content:"·"!important;margin-left:.4mm!important;color:var(--line2)!important}

/* —— ② 余门录：门目疏录（两栏字典式索引，门名 + 条·条件 + 据·依据，悬挂对齐） —— */
body .ljgt8-off .ljgt8-leg{background:#fff!important;border-top:0!important;border-bottom:.5pt solid var(--line2)!important;
 padding:2.7mm 4mm 2.2mm!important}
body .ljgt8-leg b{font-size:10.4pt!important;letter-spacing:.16em!important;color:var(--ink)!important}
body .ljgt8-leg em{font-size:8pt!important;color:var(--ink2)!important}
body .ljgt8-leg span{font-size:6pt!important;color:var(--faint)!important}
body .ljgt6-offlist.ljgt8-list{columns:2!important;column-gap:9mm!important;padding:2.6mm 4mm 3.2mm!important;
 background:#fff!important;display:block!important}
body .ljgt8-erow{break-inside:avoid!important;page-break-inside:avoid!important;display:grid!important;
 grid-template-columns:6.4mm minmax(0,1fr)!important;gap:0 2mm!important;align-items:start!important;
 padding:2.4mm 0 2.2mm!important;border-bottom:.5pt dotted var(--line2)!important;background:transparent!important}
body .ljgt8-erow:last-child{border-bottom:0!important}
body .ljgt8-no{font-family:var(--num)!important;font-size:6.6pt!important;font-weight:600!important;color:var(--faint)!important;
 letter-spacing:.04em!important;line-height:1.95!important}
body .ljgt8-eb{min-width:0!important}
body .ljgt8-eh{display:flex!important;align-items:baseline!important;flex-wrap:wrap!important;gap:.5mm 2.4mm!important}
body .ljgt8-eh b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;
 color:var(--ink)!important;letter-spacing:.02em!important;line-height:1.55!important}
body .ljgt8-cond{font-family:var(--serif)!important;font-size:7.8pt!important;font-weight:600!important;
 color:var(--muted)!important;line-height:1.55!important}
body .ljgt8-cond i,body .ljgt8-why i{font-style:normal!important;font-family:var(--serif)!important;font-size:6.4pt!important;
 font-weight:700!important;letter-spacing:.06em!important;color:var(--fox-deep)!important;margin-right:1.2mm!important}
body .ljgt8-why{margin:.6mm 0 0!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;
 line-height:1.66!important;color:var(--muted)!important}

/* —— v8 响应式 —— */
@media screen and (max-width:760px){
 body .ljc8-head{gap:1.2mm 2.4mm!important}
 body .ljc8-legend{margin-left:0!important;flex-basis:100%!important}
 body .ljc8-band{grid-template-columns:1fr!important}
 body .ljc8-rail{flex-direction:row!important;justify-content:flex-start!important;align-items:center!important;
  gap:2.4mm!important;padding:2.4mm 4mm!important;border-right:0!important;border-bottom:.5pt solid var(--line2)!important}
 body .ljc8-kseal{width:8mm!important;height:8mm!important;font-size:11.6pt!important}
 body .ljc8-items{grid-template-columns:1fr!important;padding:2.4mm 3mm!important}
 body .ljc8-it:nth-child(-n+2){border-top:.5pt dotted var(--line2)!important;padding-top:2.4mm!important}
 body .ljc8-it:first-child{border-top:0!important;padding-top:.8mm!important}
 body .ljc8-it:last-child:nth-child(odd){grid-column:auto!important}
 body .ljgt6-offlist.ljgt8-list{columns:1!important;padding:2.4mm 3mm!important}
}
"""

CSS_V2 = CSS_V2 + CSS_V8


CSS_V9 = r"""
/* ===== 04 大六壬 v9 色彩升级（学紫微/八字金标：五行三色令牌 + 暖纸层次 + 语义色细用） ===== */

/* —— 五行三色令牌（对齐金标 .wx-*：--wxc 字色 / --wxs 浅底 / --wxb 边框） —— */
body .wx-mu{--wxc:var(--wx-mu-c);--wxs:var(--wx-mu-s);--wxb:var(--wx-mu-b)}
body .wx-huo{--wxc:var(--wx-huo-c);--wxs:var(--wx-huo-s);--wxb:var(--wx-huo-b)}
body .wx-tu{--wxc:var(--wx-tu-c);--wxs:var(--wx-tu-s);--wxb:var(--wx-tu-b)}
body .wx-jin{--wxc:var(--wx-jin-c);--wxs:var(--wx-jin-s);--wxb:var(--wx-jin-b)}
body .wx-shui{--wxc:var(--wx-shui-c);--wxs:var(--wx-shui-s);--wxb:var(--wx-shui-b)}

/* —— 1.1 课盘盘面：五行染牌 + 天将吉凶签 + 发用狐橙 —— */
body .lj-pan .lj-board .lj-bd-k{background:#fff!important}
body .lj-pan .lj-board .lj-bd-k.first{background:linear-gradient(180deg,#fff 0,#FDF7F0 100%)!important;box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
body .lj-pan .lj-board .lj-bd-kt b{color:var(--ink)!important}
body .lj-pan .lj-board .lj-bd-k .lj-bd-god{border-color:var(--line2)!important;color:var(--ink2)!important;background:#fff!important}
body .lj-pan .lj-board .lj-bd-k .lj-bd-god.ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:#F5FAF8!important}
body .lj-pan .lj-board .lj-bd-k .lj-bd-god.xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body .lj-pan .lj-board .lj-bd-k .lj-bd-god.mid{border-color:var(--ochre)!important;color:var(--ochre)!important;background:#FDFAF3!important}
body .lj-pan .lj-board .lj-bd-shen{background:#fff!important;border-color:var(--wxb,var(--line2))!important}
body .lj-pan .lj-board .lj-bd-shen.up{background:var(--wxs,var(--paper-deep))!important}
body .lj-pan .lj-board .lj-bd-shen b{color:var(--wxc,var(--ink))!important}
body .lj-pan .lj-board .lj-bd-shen.up b{color:var(--wxc,var(--ink))!important}
body .lj-pan .lj-board .lj-bd-shen.dn b{color:var(--wxc,var(--ink2))!important}
body .lj-pan .lj-board .lj-bd-shen em{color:var(--wxc,var(--muted))!important;opacity:.74!important}
body .lj-pan .lj-board .lj-bd-shen i.wx{background:var(--wxc,var(--muted))!important;color:#fff!important;border-color:var(--wxc,var(--muted))!important}
body .lj-pan .lj-board .lj-bd-rel{color:var(--muted)!important}
body .lj-pan .lj-board .lj-bd-k.ke .lj-bd-rel{color:var(--cinnabar)!important;font-weight:700!important}
body .lj-pan .lj-board .lj-bd-node{background:#fff!important;box-shadow:inset 2.2pt 0 0 var(--wxc,var(--line2))!important}
body .lj-pan .lj-board .lj-bd-node.first{background:linear-gradient(90deg,#FDF7F0 0,#fff 46%)!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .lj-pan .lj-board .lj-bd-node .lj-bd-z{color:var(--wxc,var(--ink))!important}
body .lj-pan .lj-board .lj-bd-node.first .lj-bd-z{color:var(--wxc,var(--ink))!important}
body .lj-pan .lj-board .lj-bd-ft em{border-color:var(--line2)!important;color:var(--ink2)!important;background:#fff!important}
body .lj-pan .lj-board .lj-bd-ft em.god.ji{border-color:var(--jade-deep)!important;color:var(--jade-deep)!important;background:#F5FAF8!important}
body .lj-pan .lj-board .lj-bd-ft em.god.xiong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body .lj-pan .lj-board .lj-bd-ft em.god.mid{border-color:var(--ochre)!important;color:var(--ochre)!important;background:#FDFAF3!important}
body .lj-pan .lj-board .lj-bd-ft em.god i{color:inherit!important}
body .lj-pan .lj-board .lj-bd-ft em.kong{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}
body .lj-pan .lj-board .lj-bd-foot{background:linear-gradient(180deg,#FCFAF6 0,#FFFDF9 100%)!important}
body .lj-pan .lj-board .lj-bd-chip{background:#fff!important;border-color:var(--line2)!important}
body .lj-pan .lj-board .lj-bd-chip.warn{border-color:var(--cinnabar)!important;color:var(--cinnabar)!important;background:#FDF6F4!important}

/* —— 1.3 四课详表：五行染神 + 天将吉凶色 + 克标朱 —— */
body .lj-four .lj-ke{background:#fff!important}
body .lj-four .lj-ke.ke{background:linear-gradient(180deg,#fff 0,#FEF9F7 100%)!important;box-shadow:inset 0 2pt 0 var(--cinnabar)!important}
body .lj-four .lj-ke .lj-shen{background:#fff!important;border-color:var(--wxb,var(--line2))!important}
body .lj-four .lj-ke .lj-shen.top{background:var(--wxs,var(--paper-deep))!important}
body .lj-four .lj-ke .lj-shen b{color:var(--wxc,var(--ink))!important}
body .lj-four .lj-ke .lj-shen em{color:var(--wxc,var(--muted))!important;opacity:.76!important}
body .lj-four .lj-ke .lj-sheng{color:var(--muted)!important}
body .lj-four .lj-ke.ke .lj-sheng{color:var(--cinnabar)!important;font-weight:700!important}
body .lj-four .lj-ke .lj-ke-jiang{border-top-color:var(--line2)!important}
body .lj-four .lj-ke .lj-ke-jiang b{color:var(--ink2)!important}
body .lj-four .lj-ke .lj-ke-jiang.ji b{color:var(--jade-deep)!important}
body .lj-four .lj-ke .lj-ke-jiang.xiong b{color:var(--cinnabar)!important}
body .lj-four .lj-ke .lj-ke-jiang.mid b{color:var(--ochre)!important}
body .lj-four .lj-ke .lj-ke-note{color:var(--muted)!important}
body .lj-four .lj-ke .lj-ke-note b{color:var(--cinnabar)!important}

/* —— 题头 / 图例 / 环盘：纸本层次 + 五行字色 + 天将吉凶色 —— */
body .lj-plate-wrap .lj-cap,body .lj-four .lj-cap,body .lj-pan .lj-cap{background:linear-gradient(90deg,#FCFAF6 0,#fff 72%)!important;border-bottom:.5pt solid var(--line2)!important}
body .lj-plate-wrap .lj-ring-legend{background:#FCFAF6!important;padding:1.8mm 4mm!important;gap:1.4mm 3mm!important;border-bottom:.5pt solid var(--line2)!important}
body .lj-plate-wrap .lj-ring-legend>span{display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
 padding:.25mm 1.5mm .25mm .9mm!important;background:#fff!important;border:.5pt solid var(--line)!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.04em!important;
 color:var(--muted)!important;line-height:1.5!important}
body .lj-plate-wrap .lj-ring-legend span i{width:3.8mm!important;height:3.8mm!important;font-size:5.4pt!important;
 border-width:.5pt!important;background:#FCFBF8!important;color:var(--ink2)!important}
body .lj-plate-wrap .lj-ring-legend span i.rl-god{background:var(--fox-soft)!important;border-color:var(--fox)!important;color:var(--fox-deep)!important}
body .lj-plate-wrap .lj-ring-legend .rl-wx{padding-left:1.5mm!important;gap:.7mm!important}
body .lj-plate-wrap .lj-ring-legend .rl-wx i{width:2.4mm!important;height:2.4mm!important;border:0!important;
 background:var(--wxc)!important;color:transparent!important;font-size:0!important;padding:0!important;line-height:0!important}
body .lj-plate-wrap .lj-ring-legend em{margin-left:auto!important;font-family:var(--serif)!important;font-size:7.4pt!important;
 font-weight:600!important;color:var(--fox-deep)!important;background:#fff!important;
 border:.5pt solid var(--fox-soft)!important;padding:.3mm 1.8mm!important}
body .lj-plate-wrap .lj-ring{gap:.5pt!important;background:var(--line2)!important;border:.5pt solid var(--line2)!important;padding:0!important}
body .lj-plate-wrap .lj-pal{background:#fff!important}
body .lj-plate-wrap .lj-pal-tian{color:var(--wxc,var(--ink))!important}
body .lj-plate-wrap .lj-pal-di{color:var(--muted)!important;opacity:.8!important}
body .lj-plate-wrap .lj-pal-god{color:var(--muted)!important}
body .lj-plate-wrap .lj-pal-god.ji{color:var(--jade-deep)!important}
body .lj-plate-wrap .lj-pal-god.xiong{color:var(--cinnabar)!important}
body .lj-plate-wrap .lj-pal-god.mid{color:var(--ochre)!important}
body .lj-plate-wrap .lj-pal.mark{background:#FDF8F3!important;box-shadow:inset 0 0 0 1.2pt var(--fox-deep)!important}
body .lj-plate-wrap .lj-pal.mark .lj-pal-di{color:var(--fox-deep)!important;opacity:.9!important}
body .lj-plate-wrap .lj-pal.mark .lj-pal-tian{color:var(--wxc,var(--ink))!important}
body .lj-plate-wrap .lj-pal.mark .lj-pal-god.ji{color:var(--jade-deep)!important}
body .lj-plate-wrap .lj-pal.mark .lj-pal-god.xiong{color:var(--cinnabar)!important}
body .lj-plate-wrap .lj-pal.mark .lj-pal-god.mid{color:var(--ochre)!important}
body .lj-plate-wrap .lj-ring-core{background:linear-gradient(180deg,#FCFAF6 0,#F8F4EC 100%)!important}
body .lj-plate-wrap .lj-rc-title{color:var(--ink)!important}
body .lj-plate-wrap .lj-rc-rot b{color:var(--fox-deep)!important}
body .lj-plate-wrap .lj-rc-marks{color:var(--fox-deep)!important}
body .lj-plate-wrap .lj-rc-marks b{color:var(--ink)!important}
"""

CSS_V2 = CSS_V2 + CSS_V9


# ==== v1.16 新字段视觉层：旬遁三传（lj-xundun / id lr-xundun）—— 1.5 课体、旬空、神煞之后 ====
from ._common import cards_of, esc, pick_card, soup_of

CSS_LJ_XUNDUN = r"""
/* ===== v1.16 大六壬专属：旬遁三传（lj-xundun）—— 放在 1.5 lj-signs 之后，格局志同款纸本 ===== */
body .lj-xundun{margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .lj-xundun .lj-xd-cap{display:flex!important;align-items:center!important;gap:3mm!important;padding:2.4mm 4mm!important;background:linear-gradient(90deg,#FCFAF6 0,#fff 72%)!important;border-bottom:.5pt solid var(--line)!important}
body .lj-xundun .lj-xd-mark{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:6.8mm!important;height:6.8mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;line-height:1!important}
body .lj-xundun .lj-xd-hb{display:flex!important;flex-direction:column!important;gap:.8mm!important;min-width:0!important}
body .lj-xundun .lj-xd-hb b{font-family:var(--serif)!important;font-size:10.4pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .lj-xundun .lj-xd-hb i{font-style:normal!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}
body .lj-xundun .lj-xd-body{display:grid!important;grid-template-columns:54mm minmax(0,1fr)!important;align-items:stretch!important}
body .lj-xundun .lj-xd-meta{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important;border-right:.5pt solid var(--line)!important}
body .lj-xundun .lj-xd-seal{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1.2mm!important;padding:3.4mm 2mm!important;background:#FCFBF8!important;text-align:center!important}
body .lj-xundun .lj-xd-seal span{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body .lj-xundun .lj-xd-seal b{font-family:var(--serif)!important;font-size:15pt!important;font-weight:700!important;line-height:1.2!important;color:var(--fox-deep)!important}
body .lj-xundun .lj-xd-seal.kong b{color:var(--cinnabar)!important}
body .lj-xundun .lj-xd-chuan{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .lj-xundun .lj-xd-c{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1.2mm!important;min-width:0!important;padding:3.2mm 2mm!important;background:#fff!important;text-align:center!important}
body .lj-xundun .lj-xd-c.empty{background:#FCFBF8!important}
body .lj-xundun .lj-xd-cno{font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--muted)!important;line-height:1.4!important}
body .lj-xundun .lj-xd-gan{font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;line-height:1.05!important;color:var(--ink)!important}
body .lj-xundun .lj-xd-nil{font-family:var(--serif)!important;font-size:13pt!important;font-weight:700!important;line-height:1.2!important;color:var(--cinnabar)!important}
body .lj-xundun .lj-xd-wx{font-style:normal!important;font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:700!important;line-height:1.5!important;color:var(--muted)!important;border:.5pt solid var(--line2)!important;padding:0 1.2mm!important}
body .lj-xundun .lj-xd-wx.wu-mu{color:var(--wx-mu-c)!important;border-color:var(--wx-mu-b)!important}
body .lj-xundun .lj-xd-wx.wu-huo{color:var(--wx-huo-c)!important;border-color:var(--wx-huo-b)!important}
body .lj-xundun .lj-xd-wx.wu-tu{color:var(--wx-tu-c)!important;border-color:var(--wx-tu-b)!important}
body .lj-xundun .lj-xd-wx.wu-jin{color:var(--wx-jin-c)!important;border-color:var(--wx-jin-b)!important}
body .lj-xundun .lj-xd-wx.wu-shui{color:var(--wx-shui-c)!important;border-color:var(--wx-shui-b)!important}
body .lj-xundun .lj-xd-tag{font-family:var(--sans)!important;font-size:6pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important;line-height:1.4!important}
@media (max-width:760px){
 body .lj-xundun .lj-xd-body{grid-template-columns:1fr!important}
 body .lj-xundun .lj-xd-meta{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
}
"""

_LR_GAN_WX = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土",
              "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
_LR_ALIAS = {"初": "初传", "中": "中传", "末": "末传",
             "初传": "初传", "中传": "中传", "末传": "末传",
             "初傳": "初传", "中傳": "中传", "末傳": "末传"}
_LR_WX_CLS = {"木": "wu-mu", "火": "wu-huo", "土": "wu-tu", "金": "wu-jin", "水": "wu-shui"}
_LR_ORDER = ("初传", "中传", "末传")
_LR_BLANK = ("—", "-", "－", "不适用", "待判")


def _lr_parse_dungans(val):
    """「三传遁干」卡值 → {初传/中传/末传: {gan, wx, empty}}。

    兼容规范格式「初传遁乙(木)；中传空亡无遁干；末传空亡无遁干」与旧稿格式
    「初丑遁乙（比肩）；中戌旬空无遁干；末未遁辛（乙木之官鬼）」；
    括号内不是五行时按天干补五行（乙→木、辛→金）。
    """
    out = {}
    for raw in re.split(r"[；;]", val or ""):
        raw = raw.strip()
        if not raw:
            continue
        m = re.match(r"^(初传|中传|末传|初傳|中傳|末傳|初|中|末)", raw)
        if not m:
            continue
        name = _LR_ALIAS[m.group(1)]
        mg = re.search(r"遁([甲乙丙丁戊己庚辛壬癸])", raw)
        if mg is None:
            out[name] = {"gan": "", "wx": "", "empty": True}
            continue
        gan = mg.group(1)
        mwx = re.search(r"[（(]([木火土金水])[^)）]*[)）]", raw)
        wx = mwx.group(1) if mwx else _LR_GAN_WX.get(gan, "")
        out[name] = {"gan": gan, "wx": wx, "empty": False}
    return out


def _lr_xundun(soup):
    """解析 F 表「旬首/旬空/三传遁干」卡 → 1.5 lj-signs 之后「旬遁」纸本。旧稿仅旬空不触发。
body .lj-signs .lj-xundun,body .lj-three .lj-xundun{margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important}
"""
    if soup.select_one(".lj-xundun"):
        return
    cards = cards_of(soup)
    if not cards:
        return

    def _card(title):
        for c in cards:
            if c["title"] == title and c["val"] and c["val"] not in _LR_BLANK:
                return c
        return None

    xs = _card("旬首")
    xk = _card("旬空")
    dg = _card("三传遁干")
    if xs is None and dg is None:
        return
    chuan = _lr_parse_dungans(dg["val"]) if dg is not None else {}
    seals = []
    if xs is not None:
        seals.append('<div class="lj-xd-seal"><span>旬首</span>'
                     f'<b>{esc(xs["val"])}</b></div>')
    if xk is not None:
        seals.append('<div class="lj-xd-seal kong"><span>旬空</span>'
                     f'<b>{esc(xk["val"])}</b></div>')
    cs = []
    for name in _LR_ORDER:
        if name not in chuan:
            continue
        it = chuan[name]
        if it["empty"] or not it["gan"]:
            cs.append(f'<article class="lj-xd-c empty"><span class="lj-xd-cno">{name}</span>'
                      '<b class="lj-xd-nil">空亡</b><em class="lj-xd-wx">无遁干</em></article>')
        else:
            wx_cls = _LR_WX_CLS.get(it["wx"], "")
            wx_html = f'<em class="lj-xd-wx {wx_cls}">{esc(it["wx"])}</em>' if it["wx"] else ""
            cs.append(f'<article class="lj-xd-c"><span class="lj-xd-cno">{name}</span>'
                      f'<b class="lj-xd-gan">{esc(it["gan"])}</b>{wx_html}'
                      '<span class="lj-xd-tag">遁干</span></article>')
    body = ""
    if seals:
        body += f'<div class="lj-xd-meta">{"".join(seals)}</div>'
    if cs:
        body += f'<div class="lj-xd-chuan">{"".join(cs)}</div>'
    sub = "旬首 · 旬空 · 三传逐传遁干（空亡支无遁干）"
    node = soup_of(
        '<div class="lj-xundun"><div class="lj-xd-cap"><span class="lj-xd-mark">遁</span>'
        f'<div class="lj-xd-hb"><b>旬遁 · 三传遁干</b><i>{esc(sub)}</i></div></div>'
        f'<div class="lj-xd-body">{body}</div></div>')
    if node is None:
        return
    anchor = soup.select_one(".lj-signs") or soup.select_one(".lj-three")
    if anchor is not None:
        anchor.append(node)
    else:
        from ._common import insert_after_impact
        insert_after_impact(soup, node)



CSS_V2 = CSS_V2 + "\n" + CSS_LJ_XUNDUN
