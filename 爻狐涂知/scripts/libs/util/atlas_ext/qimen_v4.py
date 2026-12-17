# -*- coding: utf-8 -*-
"""奇门 v6 视觉：墨谱图鉴（仅奇门注入）。

在 report_atlas 的奇门专属重排之后执行 DOM 精修：
- 1.1 关键三宫（原 L1 主判）改用户可读命名，保留原始单元格内容；
- 1.3 局体牌（排局/四柱/九项关键事实）与四路用神（四道横栏）；
- 1.4 盘面影响总表（权重谱 + 分层卡片）重排为信息图；
- 2.1 四类逐项判定、2.5 定局法三说并列、竖看七层、横看生克、原文映照、条文/要点/条件；
- 事态三段、应期四则、八方五件套、方位倾向、时段倾向、吉凶因素对撞。

样式见 qimen_style.CSS_V6，由 qimen.py 追加到 CSS_V2 末尾。
"""
import re
from bs4 import BeautifulSoup

from ._common import txt, inner, esc, soup_of
from .qimen_style import CSS_V6

PAL_WX = {"巽": "木", "离": "火", "坤": "土", "震": "木", "中": "土",
          "兑": "金", "艮": "土", "坎": "水", "乾": "金"}
WX_CLASS = {"木": "wx-mu", "火": "wx-huo", "土": "wx-tu", "金": "wx-jin", "水": "wx-shui"}
WX_SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
WX_KE = {"木": "土", "火": "金", "土": "水", "金": "木", "水": "火"}
LO_SHU = [("巽", 4), ("离", 9), ("坤", 2), ("震", 3), ("中", 5),
          ("兑", 7), ("艮", 8), ("坎", 1), ("乾", 6)]
CN = "零一二三四五六七八九十"
CN_SEAL = "零壹贰叁肆伍陆柒捌玖拾"
PAL_RE = re.compile(r"([坎艮震巽离坤兑乾中])([1-9])")

_TIER_DESC = {
    "决定级": "定结论、定方向，错则全盘皆错",
    "修正级": "加减分与修饰，不改吉凶定性",
    "取象级": "只用于取象与场景映射",
    "刻度级": "给观察刻度与应期边界",
    "不适用": "本盘不参与判断",
}
_TAG_MAP = {"决定": "决定级", "修正": "修正级", "取象": "取象级",
            "刻度": "刻度级", "不适用": "不参与"}


def _cn_int(n):
    n = int(n)
    if n <= 10:
        return CN[n]
    if n < 20:
        return "十" + CN[n - 10]
    if n < 100:
        t, o = divmod(n, 10)
        return CN[t] + "十" + (CN[o] if o else "")
    return str(n)


def _cn_seal(n):
    n = int(n)
    if 0 <= n < len(CN_SEAL):
        return CN_SEAL[n]
    return _cn_int(n)


def _cn_word(n):
    n = int(n)
    if n == 0:
        return "无"
    if n == 2:
        return "两"
    if n <= 10:
        return CN[n]
    return _cn_int(n)


def _add_wx(el, wx):
    cls = WX_CLASS.get(wx or "")
    if cls and cls not in (el.get("class") or []):
        el["class"] = list(el.get("class") or []) + [cls]


def _pal_of(text):
    for ch in str(text or ""):
        if ch in PAL_WX:
            return ch
    return ""


def _cap(box):
    for c in box.find_all(recursive=False):
        if "qm-cap" in (c.get("class") or []):
            return c
    return None


def _wrap(card, rail_cls, rail_html, body_cls):
    if card.select_one("." + rail_cls):
        return
    body = soup_of(f'<div class="{body_cls}"></div>')
    for ch in list(card.contents):
        body.append(ch.extract())
    card.append(soup_of(f'<aside class="{rail_cls}">{rail_html}</aside>'))
    card.append(body)


def _split_node(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    m = re.match(r"^(.*?)[（(]\s*([^）)]+)\s*[）)]$", s)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return s, ""


# ============================================================ 五行着色 + 九宫盘结构
def _pan_struct(soup):
    for p in soup.select(".qm-pan .palace"):
        nm = p.select_one(".p-name")
        if nm is None or nm.select_one(".p-gate") is not None:
            continue
        parts = re.split(r"[\s　]+", txt(nm).strip(), maxsplit=1)
        if len(parts) < 2:
            continue
        pal, gate = parts[0].strip(), parts[1].strip()
        cs = [c for c in (p.get("class") or []) if not c.startswith("gate-")]
        if re.search(r"开|休|生", gate):
            cs.append("gate-ji")
        elif re.search(r"死|惊|伤", gate):
            cs.append("gate-xiong")
        else:
            cs.append("gate-mid")
        p["class"] = cs
        nm.clear()
        frag = BeautifulSoup(
            f'<span class="p-pal">{esc(pal)}</span><span class="p-gate">{esc(gate)}</span>',
            "html.parser")
        for ch in list(frag):
            nm.append(ch.extract())


def _pan_wx(soup):
    for p in soup.select(".qm-pan .palace"):
        nm = txt(p.select_one(".p-name"))
        _add_wx(p, PAL_WX.get(_pal_of(nm), ""))


def _palaces_wx(soup):
    for p in soup.select(".qm-pal"):
        b = p.select_one(".qm-pal-h b")
        _add_wx(p, PAL_WX.get(_pal_of(txt(b)), ""))


# ============================================================ 1.3 局体牌
def _ju(soup):
    for ju in soup.select(".qm-ju"):
        if ju.select_one(".qm-ju-body"):
            continue
        lead = ju.select_one(".qm-ju-lead")
        grid = ju.select_one(".qm-ju-grid")
        if lead is None or grid is None:
            continue
        cap = _cap(ju)
        lab_el = lead.find("i")
        lead_label = txt(lab_el) if lab_el is not None else "排局 · 节气"
        b_el = lead.find("b")
        sub = ""
        if b_el is not None:
            em = b_el.find("em")
            if em is not None:
                sub = re.sub(r"^[·•\s]+", "", txt(em)).strip()
                em.extract()
            main = txt(b_el)
        else:
            main = txt(lead)
        raw = txt(lead)
        pairs = re.findall(r"([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])([年月日时])?", raw)
        labels = ["年柱", "月柱", "日柱", "时柱"]
        unit_map = {"年": "年柱", "月": "月柱", "日": "日柱", "时": "时柱"}
        pillars = []
        for i, (gz, unit) in enumerate(pairs[:4]):
            u = unit_map.get(unit or "", labels[i])
            pillars.append(
                f'<div class="qm-gz-p"><i>{esc(u)}</i>'
                f'<div class="qm-gz-chars"><b>{esc(gz[0])}</b><b>{esc(gz[1])}</b></div></div>')
        eyebrow = re.sub(r"[（(].*?[)）]", "", lead_label).strip() or "排局 · 节气"
        tiles = []
        for t in grid.find_all("div", class_="qm-jf", recursive=False):
            lab2 = txt(t.find("i"))
            cls = [c for c in (t.get("class") or []) if c not in ("key", "void")]
            if re.search(r"值符|值使", lab2):
                cls.append("key")
            elif re.search(r"空|空亡", lab2):
                cls.append("void")
            t["class"] = cls
            tiles.append(str(t))
        sub_html = f'<em>节气 · {esc(sub)}</em>' if sub else ""
        gz_html = f'<div class="qm-ju-gz">{"".join(pillars)}</div>' if pillars else ""
        hero = (
            f'<div class="qm-ju-hero"><div class="qm-ju-titlewrap">'
            f'<span class="qm-ju-eyebrow">{esc(eyebrow)}</span>'
            f'<div class="qm-ju-title"><b>{esc(main)}</b>{sub_html}</div></div>'
            f'{gz_html}</div>')
        facts = f'<div class="qm-ju-grid">{"".join(tiles)}</div>'
        body = soup_of(f'<div class="qm-ju-body">{hero}{facts}</div>')
        for ch in list(ju.children):
            if cap is not None and ch is cap:
                continue
            try:
                ch.extract()
            except Exception:
                pass
        if cap is None:
            cap = soup_of('<div class="qm-cap"><b>局体牌</b>'
                          '<span>排局 · 节气 · 四柱 · 旬首 · 空亡 · 值符值使</span></div>')
            ju.insert(0, cap)
        ju.append(body)


# ============================================================ 1.3 四路用神
def _routes(soup):
    for box in soup.select(".qm-routes"):
        if box.select_one(".qm-rtlanes"):
            continue
        cards = box.select(".qm-route")
        if len(cards) < 2:
            continue
        cap = _cap(box)
        lanes = {}
        for i, c in enumerate(cards):
            h = c.find("header")
            b = h.find("b") if h is not None else None
            title = txt(b) if b is not None else ""
            m = re.match(r"^(一|二|三|四|五)路\s*(.*)$", title)
            if m:
                key, name = m.group(1), m.group(2)
            else:
                key, name = ["一", "二", "三", "四", "五"][min(i, 4)], title
            lanes.setdefault(key, {"name": name, "cards": []})["cards"].append(c)
        new = soup_of('<div class="qm-routes"></div>')
        if cap is not None:
            new.append(cap.extract())
        wrap = soup_of('<div class="qm-rtlanes"></div>')
        for li, (key, info) in enumerate(lanes.items(), 1):
            name = re.sub(r"^[（(]?[一二三四五]路\s*", "", info["name"]).strip() or info["name"]
            lane = soup_of(
                f'<section class="qm-rtlane"><header class="qm-rtlane-h">'
                f'<b>{_cn_seal(li)}</b><i>路</i><em>{esc(name)}</em>'
                f'</header><div class="qm-rtlane-b"></div></section>')
            body = lane.select_one(".qm-rtlane-b")
            for c in info["cards"]:
                t = txt(c)
                cls = list(c.get("class") or [])
                if "另一说" in t and "alt" not in cls:
                    cls.append("alt")
                if re.search(r"缺参数|缺项", t) and "void" not in cls:
                    cls.append("void")
                c["class"] = cls
                core = c.select_one(".qm-route-core")
                if core is not None:
                    pb = core.find("b")
                    pt = txt(pb) if pb is not None else ""
                    if not pt.strip() or re.fullmatch(r"\s*(?:见\s*[①-⑩⑪⑫]|—|–|-|·|\.+)\s*", pt):
                        core.extract()
                        cls2 = list(c.get("class") or [])
                        if "na" not in cls2:
                            cls2.append("na")
                        c["class"] = cls2
                    else:
                        pal = _pal_of(pt) or (pt[:1] if pt else "")
                        wx = PAL_WX.get(pal, "")
                        if wx:
                            _add_wx(c, wx)
                        if core.select_one(".qm-route-wx") is None and wx:
                            chip = soup_of(f'<span class="qm-route-wx {WX_CLASS.get(wx, "")}">{esc(wx)}</span>')
                            core.append(chip)
                body.append(c.extract())
            wrap.append(lane)
        new.append(wrap)
        box.replace_with(new)


# ============================================================ 2.5 三说并列
def _says(soup):
    for box in soup.select(".qm-says"):
        if box.select_one(".qm-says-bar"):
            continue
        cards = box.select(".qm-say")
        if len(cards) < 2:
            continue
        cap = _cap(box)
        seq = ["其一", "其二", "其三", "其四", "其五"]
        if len(cards) >= 3:
            cls0 = list(box.get("class") or [])
            if "qm-says--many" not in cls0:
                box["class"] = cls0 + ["qm-says--many"]
        for i, c in enumerate(cards):
            is_take = "take" in (c.get("class") or [])
            status = "采用" if is_take else "备参"
            if c.select_one(".qm-say-rail") is None:
                _wrap(c, "qm-say-rail",
                      f'<em>{seq[min(i, 4)]}</em><span>{status}</span>',
                      "qm-say-body")
            else:
                rail = c.select_one(".qm-say-rail")
                sp = rail.find("span") if rail is not None else None
                if sp is not None:
                    sp.clear()
                    sp.append(status)
            stamp = c.select_one(".qm-say-stamp")
            if stamp is not None:
                st = txt(stamp)
                if "不取" in st:
                    stamp.clear()
                    stamp.append("不采用")
                elif st in ("取", "采用"):
                    stamp.clear()
                    stamp.append("采用")
        take_card = box.select_one(".qm-say.take")
        take_name = ""
        if take_card is not None:
            b = take_card.select_one(".qm-say-h b")
            if b is not None:
                raw_title = txt(b)
                take_name = re.sub(r"[（(].*?[)）]", "", raw_title).strip()
                if re.search(r"本报告采用|本盘采用", raw_title):
                    cleaned = re.sub(r"[（(]?\s*(?:本报告|本盘)采用\s*[）)]?", "", raw_title).strip()
                    if cleaned:
                        b.clear()
                        b.append(cleaned)
        if take_name:
            barlab = (f'<span>本盘采用 <b>{esc(take_name)}</b></span>'
                      f'<em>其余各说完整保留，供对照取舍</em>')
        else:
            barlab = '<span>各说并列</span><em>三说并列，各给依据</em>'
        bar = soup_of(f'<div class="qm-says-bar">{barlab}</div>')
        if cap is not None:
            cap.insert_after(bar)
        else:
            box.insert(0, bar)


# ============================================================ 横看生克
def _cross(soup):
    for box in soup.select(".qm-cross"):
        if box.select_one(".qm-xgraph"):
            continue
        cards = box.select(".qm-xcard")
        if len(cards) < 2:
            continue
        cap = _cap(box)

        def pos_of(c):
            el = c.select_one(".qm-xpos")
            return re.sub(r"^宫位\s*", "", txt(el)).strip()

        p0, p1 = pos_of(cards[0]), pos_of(cards[1])
        left = p0.split("→")[0].strip() if "→" in p0 else p0
        center = p0.split("→")[-1].strip() if "→" in p0 else p0
        right = p1.split("→")[0].strip() if "→" in p1 else p1
        lm, lw = _split_node(left)
        cm, cw = _split_node(center)
        rm, rw = _split_node(right)

        def card_data(c):
            hb = c.select_one("header b")
            head = re.sub(r"\s+", " ", txt(hb)).strip() if hb is not None else ""
            rel_el = c.select_one(".qm-xrel")
            rel = txt(rel_el.find("b")) if rel_el is not None and rel_el.find("b") is not None else ""
            em_el = rel_el.find("em") if rel_el is not None else None
            em = txt(em_el).strip() if em_el is not None else ""
            body_el = c.select_one(".qm-xtxt")
            body = txt(body_el).strip() if body_el is not None else ""
            return {"head": head, "rel": rel, "em": em, "pos": pos_of(c), "body": body}

        groups = {}
        summary = None
        for c in cards:
            d = card_data(c)
            h = d["head"]
            if "三吉门" in h:
                summary = d
                continue
            if "用神" in h and ("日干" in h or "你" in h):
                key = "ri_yong"
            elif "时干" in h and "用神" in h:
                key = "shi_yong"
            elif "日干" in h and "时干" in h:
                key = "ri_shi"
            else:
                key = "other"
            g = groups.setdefault(key, {"rel": "", "ems": [], "bodies": []})
            if d["rel"] and not g["rel"]:
                g["rel"] = d["rel"]
            if d["em"] and d["em"] not in g["ems"]:
                g["ems"].append(d["em"])
            if d["body"]:
                g["bodies"].append(d["body"])

        def side_block(label, name, wx, align="left"):
            return (f'<div class="qm-xside {align}"><span class="qm-xside-k">{esc(label)}</span>'
                    f'<b class="qm-xside-p">{esc(name)}</b>'
                    f'<em class="qm-xside-wx">{esc(wx)}</em></div>')

        def band(key, left, right, default_rel):
            g = groups.get(key)
            if not g:
                return ""
            rel = g.get("rel", "") or default_rel
            tone = "ke" if "克" in rel else "sheng"
            ems = " · ".join([e for e in g.get("ems", []) if e])
            notes = "".join(f"<p>{esc(b)}</p>" for b in g.get("bodies", []))
            return (f'<article class="qm-xband {tone}">'
                    f'{side_block(left[0], left[1], left[2], "left")}'
                    f'<div class="qm-xmid"><div class="qm-xmid-top"><b>{esc(rel)}</b><span>{esc(ems)}</span></div>'
                    f'<div class="qm-xline"><i></i></div><div class="qm-xmid-note">{notes}</div></div>'
                    f'{side_block(right[0], right[1], right[2], "right")}'
                    f'</article>')

        ri_lbl, yong_lbl, shi_lbl = "日干 · 你", "用神宫", "时干 · 事"
        bands = (
            band("ri_yong", (ri_lbl, lm, lw), (yong_lbl, cm, cw), "水生木")
            + band("shi_yong", (shi_lbl, rm, rw), (yong_lbl, cm, cw), "土克水")
            + band("ri_shi", (shi_lbl, rm, rw), (ri_lbl, lm, lw), "金克木"))
        body_html = f'<div class="qm-xbands">{bands}</div>'
        sum_html = ""
        if summary is not None:
            raw = summary["rel"] or ""
            m = re.match(r"\s*(\d+)\s*/\s*3\s*可用", raw)
            if m:
                n = int(m.group(1))
                srel = {0: "三门无一可用", 1: "一门可用", 2: "两门可用", 3: "三门皆可用"}.get(n, raw)
            else:
                srel = raw or "三吉门分布"
            sum_html = (
                f'<div class="qm-xsummary"><span class="qm-xsum-k">三吉门分布</span>'
                f'<b>{esc(srel)}</b><em>{esc(summary["pos"])}</em>'
                f'<p>{esc(summary["body"])}</p></div>')
        for ch in list(box.children):
            if cap is not None and ch is cap:
                continue
            try:
                ch.extract()
            except Exception:
                pass
        if cap is None:
            cap = soup_of('<div class="qm-cap"><b>横看生克</b>'
                          '<span>日干宫 · 时干宫 · 用神宫 之间的生克关系</span></div>')
            box.insert(0, cap)
        box.append(soup_of(body_html))
        if sum_html:
            box.append(soup_of(sum_html))


# ============================================================ 应期四则
def _timing(soup):
    for box in soup.select(".qm-timing"):
        if box.select_one(".qm-taxis"):
            continue
        cards = box.select(".qm-tm")
        if len(cards) < 2:
            continue
        cap = _cap(box)
        marks = []
        for i, c in enumerate(cards, 1):
            lab_el = c.find("i", recursive=False)
            lab = txt(lab_el) if lab_el is not None else ""
            cls = [x for x in (c.get("class") or []) if not x.startswith("qm-tone")]
            c["class"] = cls + [f"qm-tone{i}"]
            seal = c.select_one(".qm-tm-seal")
            if seal is None:
                seal = soup_of('<span class="qm-tm-seal"></span>')
                c.insert(0, seal)
            seal.clear()
            seal.append(_cn_seal(i))
            p = c.find("p")
            if p is not None and p.select_one(".qm-date") is None:
                for node in list(p.find_all(string=True)):
                    raw = str(node)
                    new = re.sub(r"(\d{1,2}/\d{1,2}(?:\s*[–—-]\s*\d{1,2}/\d{1,2})?)",
                                 r'<span class="qm-date">\1</span>', raw)
                    if new != raw:
                        node.replace_with(BeautifulSoup(new, "html.parser"))
            marks.append(f'<i><em>{_cn_seal(i)}</em><span>{esc(lab)}</span></i>')
        axis = soup_of(
            f'<div class="qm-taxis"><div class="qm-taxis-line"></div>'
            f'<div class="qm-tmarks">{"".join(marks)}</div></div>')
        if cap is not None:
            cap.insert_after(axis)
        else:
            box.insert(0, axis)


# ============================================================ 2.1 四类逐项判定
def _judge(soup):
    for box in soup.select(".qm-judge"):
        if box.select_one(".qm-judge-bar"):
            continue
        cards = box.select(".qm-jcard")
        if len(cards) < 2:
            continue
        cap = _cap(box)
        flags = [c for c in cards if "flag" in (c.get("class") or [])]
        pips = "".join('<i class="hit"></i>' if "flag" in (c.get("class") or []) else '<i class="ok"></i>'
                       for c in cards)
        bar = soup_of(
            f'<div class="qm-judge-bar">'
            f'<div class="qm-jb-count"><span>硬伤成立</span>'
            f'<b>{_cn_seal(len(flags))}</b><span>项</span></div>'
            f'<div class="qm-jpips">{pips}</div>'
            f'<em>朱砂实印为成立 · 空心墨印为未成立</em></div>')
        if cap is not None:
            cap.insert_after(bar)
        else:
            box.insert(0, bar)
        for c in cards:
            on = "flag" in (c.get("class") or [])
            c["data-tone"] = "hit" if on else "ok"
            hb = c.find("header")
            title = txt(hb.find("b")) if hb is not None and hb.find("b") is not None else ""
            st_el = c.select_one(".qm-jcard-stamp")
            stamp = txt(st_el) if st_el is not None else ("成立" if on else "未成立")
            stamp = re.sub(r"(\d+)", lambda m: _cn_int(int(m.group(1))), stamp)
            note = ""
            if "不成立" in stamp and "成立" in stamp:
                short = "两说"
                note = stamp
            elif on:
                short = "成立"
                if stamp not in ("成立", "采用"):
                    note = stamp
            else:
                short = "未立"
                if stamp not in ("未成立", "不成立"):
                    note = stamp
            rows = c.select(".qm-jcard-row")
            rows_html = "".join(str(r.extract()) for r in rows)
            c.clear()
            cs = [x for x in (c.get("class") or []) if x not in ("flag", "qm-v6")]
            if on and "flag" not in cs:
                cs.append("flag")
            c["class"] = cs
            rail = soup_of(
                f'<div class="qm-jc-rail">'
                f'<em class="qm-jcard-stamp">{esc(short)}</em></div>')
            note_html = f'<em class="qm-jc-note">{esc(note)}</em>' if note else ""
            body = soup_of(
                f'<div class="qm-jc-body"><header><b>{esc(title)}</b>{note_html}</header>'
                f'{rows_html}</div>')
            c.append(rail)
            c.append(body)
        wrap = soup_of('<div class="qm-jcards"></div>')
        for c in cards:
            wrap.append(c.extract())
        bar.insert_after(wrap)


# ============================================================ 条文卷宗
def _notes(soup):
    seq = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]
    for box in soup.select(".qm-notes"):
        cap = _cap(box)
        capt = txt(cap) if cap is not None else ""
        if "条文" in capt:
            kind = "law"
        elif "条件" in capt or "说明" in capt:
            kind = "cond"
        elif "要点" in capt or "取舍" in capt:
            kind = "points"
        else:
            kind = "memo"
        cls = [c for c in (box.get("class") or []) if not c.startswith("qm-notes--")]
        box["class"] = cls + ["qm-notes--" + kind]
        for i, no in enumerate(box.select(".qm-note-no"), 1):
            no.clear()
            no.append(_cn_seal(i) if i <= 10 else _cn_int(i))
        if kind == "points":
            for note in box.select(".qm-note"):
                b = note.select_one(".qm-note-b > b")
                if b is None:
                    continue
                title = txt(b)

                def _rep(m):
                    n = int(m.group(1))
                    return "要点 " + (_cn_int(n) if n <= 99 else str(n))

                nt = re.sub(r"^要点\s*0*(\d+)\s*$", _rep, title)
                if nt != title and "<" not in inner(b):
                    b.clear()
                    b.append(nt)
                title2 = txt(b)
                extra = []
                if re.search(r"取谁|采用|取用", title2):
                    extra.append("pick")
                elif re.search(r"留作|另说|备", title2):
                    extra.append("keep")
                if extra:
                    note["class"] = list(note.get("class") or []) + extra


# ============================================================ 事态三段
def _stages(soup):
    for st in list(soup.select(".at-stages")):
        cards = []
        for i, a in enumerate(st.select(".ats")):
            k = txt(a.select_one(".ats-k")).strip("【】[] ")
            b = a.select_one(".ats-b")
            look = txt(b.find("em")) if b is not None and b.find("em") is not None else ""
            head = txt(b.find("b")) if b is not None and b.find("b") is not None else ""
            p = inner(a.find("p")) if a.find("p") is not None else ""
            h4 = f'<h4>{esc(head)}</h4>' if head else ""
            cards.append(
                f'<article class="qm-stage s{i}"><div class="qm-stage-rail">'
                f'<span class="qm-stage-idx">{_cn_seal(i + 1)}</span><em>{esc(k)}</em></div>'
                f'<div class="qm-stage-body"><span class="qm-stage-look">{esc(look)}</span>'
                f'{h4}<p>{p}</p></div></article>')
        if not cards:
            continue
        new = soup_of(
            '<div class="qm-stages"><div class="qm-cap"><b>事态进度 · 三段</b>'
            '<span>已发生 → 现在 → 将发生 · 盘内刻度，不是年份扫描</span></div>'
            '<div class="qm-stages-rail">' + "".join(cards) + '</div></div>')
        st.replace_with(new)


# ============================================================ 八方方位盘
def _dirs(soup):
    for box in soup.select(".qm-dirs"):
        if box.select_one(".qm-dirc"):
            continue
        cards = box.select(".qm-dir")
        if len(cards) < 6:
            continue
        cap = _cap(box)
        by_pal = {}
        for c in cards:
            gel = c.select_one(".qm-dir-gong")
            g = txt(gel) if gel is not None else ""
            m = re.search(r"([坎艮震巽离坤兑乾])\s*([1-9])", g)
            if m:
                by_pal[m.group(1)] = c
        if len(by_pal) < 6:
            continue
        counts = {"top": 0, "good": 0, "bad": 0}
        for pal, c in by_pal.items():
            g_el = c.select_one(".qm-dir-grade")
            gt = txt(g_el) if g_el is not None else ""
            cl = [x for x in (c.get("class") or []) if x not in ("top", "good", "bad")]
            if "首选" in gt:
                cl.append("top"); counts["top"] += 1
            elif "次选" in gt or "备选" in gt:
                cl.append("good"); counts["good"] += 1
            elif "大忌" in gt or "避" in gt or "忌" in gt:
                cl.append("bad"); counts["bad"] += 1
            c["class"] = cl
            if "bad" in cl:
                u = c.select_one(".qm-dir-use")
                if u is not None and txt(u).rstrip("—").strip() in ("用途", "用途—"):
                    u.clear()
                    for piece in list(BeautifulSoup('<i>用途</i>避忌', 'html.parser').contents):
                        u.append(piece)
            if c.select_one(".qm-dir-pal") is None:
                c.insert(0, soup_of(f'<span class="qm-dir-pal">{PAL_WX.get(pal, "")}</span>'))
            _add_wx(c, PAL_WX.get(pal, ""))
        new = soup_of('<div class="qm-dirs"></div>')
        if cap is not None:
            new.append(cap.extract())
        for pal, _n in LO_SHU:
            if pal == "中":
                center = soup_of(
                    '<div class="qm-dirc">'
                    '<div class="qm-dc-rose">'
                    '<span class="qm-dc-r qm-dc-top">南</span>'
                    '<span class="qm-dc-r qm-dc-left">东</span>'
                    '<span class="qm-dc-core">方位</span>'
                    '<span class="qm-dc-r qm-dc-right">西</span>'
                    '<span class="qm-dc-r qm-dc-bottom">北</span>'
                    '</div>'
                    '<b>方位取舍</b><em>洛书九宫 · 上南下北</em>'
                    '<div class="qm-dc-legend">'
                    f'<span><i class="top"></i>上选<b>{_cn_int(counts["top"])}</b></span>'
                    f'<span><i class="good"></i>备选<b>{_cn_int(counts["good"])}</b></span>'
                    f'<span><i class="bad"></i>避忌<b>{_cn_int(counts["bad"])}</b></span>'
                    '</div></div>')
                new.append(center)
            elif pal in by_pal:
                new.append(by_pal[pal].extract())
        box.replace_with(new)


# ============================================================ 时段牌位
def _hours(soup):
    for box in soup.select(".qm-hours"):
        if box.select_one(".qm-hours-bar"):
            continue
        cards = box.select(".qm-hour")
        if len(cards) < 2:
            continue
        cap = _cap(box)
        top = sum(1 for c in cards if "top" in (c.get("class") or []))
        good = sum(1 for c in cards if "good" in (c.get("class") or []))
        bad = sum(1 for c in cards if "bad" in (c.get("class") or []))

        def _pips(n, tone):
            return "".join(f'<i class="qm-hb-pip {tone}"></i>' for _ in range(n))

        bar = soup_of(
            f'<div class="qm-hours-bar"><span>推荐{_pips(top, "top")}</span>'
            f'<span>可用{_pips(good, "good")}</span>'
            f'<span>禁避{_pips(bad, "bad")}</span>'
            f'<em>按占时先后排 · 宫时同气为先</em></div>')
        if cap is not None:
            cap.insert_after(bar)
        else:
            box.insert(0, bar)


# ============================================================ 1.1 关键三宫（原 L1）
def _l1_trigger(grid, cells):
    names = [txt(c.select_one(".ch-name")) if c.select_one(".ch-name") is not None else txt(c)
             for c in cells[:9]]
    roles = any(re.search(r"用|日干|时干|^[坎艮震巽离坤兑乾中][^坎艮震巽离坤兑乾中]*[日用时]", n)
                for n in names)
    allpal = bool(names) and all(re.match(r"^\s*[坎艮震巽离坤兑乾中]", n) for n in names)
    h3 = grid.find_previous("h3")
    if h3 is not None and "L1" in txt(h3):
        return True
    fig = grid.find_parent("figure")
    if fig is not None:
        cap = fig.select_one(".pan-cap, figcaption")
        capt = txt(cap) if cap is not None else ""
        if any(k in capt for k in ("L1", "主判", "用神与三宫")):
            return True
    return bool(roles and allpal and len(cells) >= 9)


def _l1(soup):
    for grid in list(soup.select(".ch-grid")):
        cells = grid.select(".ch-cell")
        if len(cells) < 9:
            continue
        if not _l1_trigger(grid, cells):
            continue
        fig = grid.find_parent("figure")
        h3 = grid.find_previous("h3")
        if h3 is not None:
            ht = txt(h3)
            if "L1" in ht or "b 盘图" in ht or "压成" in ht:
                n_el = h3.select_one(".h3-n")
                t_el = h3.select_one(".h3-t")
                s_el = h3.select_one(".h3-s")
                if n_el is not None:
                    n_el.clear(); n_el.append("1.1b")
                if t_el is not None:
                    t_el.clear(); t_el.append("关键三宫")
                if s_el is not None:
                    s_el.clear(); s_el.append("用神看事、日干看你、时干看事势")
                hid = h3.get("id")
                if hid:
                    for a in soup.select(f'a[href="#{hid}"]'):
                        a.clear(); a.append("关键三宫")
        data = []
        for c in cells[:9]:
            nm = txt(c.select_one(".ch-name")) if c.select_one(".ch-name") is not None else txt(c)
            nm = re.sub(r"\s+", " ", nm).strip()
            pal = ""
            for ch in nm[:2]:
                if ch in PAL_WX:
                    pal = ch
                    break
            if not pal:
                pal = nm[:1] if nm else ""
            raw_mark = nm.replace(pal, "", 1) if pal else nm
            mark = re.sub(r"^[0-9一二三四五六七八九·•\-—:：.\s]+", "", raw_mark).strip()
            clean_mark = re.sub(r"(见实|实宫|虚宫|见虚)", "", mark)
            clean_mark = re.sub(r"(^|[ ·])实($|[ ·])", " ", clean_mark)
            clean_mark = re.sub(r"\s+", " ", clean_mark).strip(" ·•-—:：")
            if clean_mark in ("用", "用神", "用神宫", "日", "日干", "日干宫",
                              "时", "时干", "时干宫", "实", "见实", "虚", "见虚"):
                clean_mark = ""
            if re.search(r"用", nm):
                role, label, short = "yong", "用神宫", "用神宫"
            elif re.search(r"日", nm):
                role, label, short = "ri", "日干宫 · 你", "日干 · 你"
            elif re.search(r"时", nm):
                role, label, short = "shi", "时干宫 · 事", "时干 · 事"
            else:
                role, label, short = "dim", "", ""
            extra = []
            hero = c.select_one(".ch-hero")
            if hero is not None:
                extra.append(str(hero))
            for ln in c.select(".ch-line"):
                extra.append(str(ln))
            wx = PAL_WX.get(pal, "")
            data.append({
                "pal": pal, "wx": wx, "wxcls": WX_CLASS.get(wx, ""),
                "role": role, "label": label, "short": short,
                "clean_mark": clean_mark, "extra_html": "".join(extra),
            })
        by_role = {d["role"]: d for d in data if d["role"] != "dim"}
        map_cells = []
        for d in data:
            if d["role"] == "dim":
                map_cells.append(
                    f'<article class="qm-l1-mcell dim {d["wxcls"]}"><b>{esc(d["pal"])}</b></article>')
            else:
                map_cells.append(
                    f'<article class="qm-l1-mcell {d["role"]} {d["wxcls"]}">'
                    f'<header><b>{esc(d["pal"])}</b><span>{esc(d["wx"])}</span></header>'
                    f'<em>{esc(d["short"])}</em></article>')
        cards = []
        for role in ("yong", "ri", "shi"):
            d = by_role.get(role)
            if not d:
                continue
            body_inner = d["extra_html"] or (
                f'<p class="qm-l1-mark">{esc(d["clean_mark"])}</p>' if d["clean_mark"] else "")
            if not body_inner:
                body_inner = f'<p class="qm-l1-sub">落{esc(d["pal"])}宫 · 五行属{esc(d["wx"])}</p>'
            cards.append(
                f'<article class="qm-l1-card {role} {d["wxcls"]}">'
                f'<div class="qm-l1-ck"><b>{esc(d["pal"])}</b><span>{esc(d["wx"])}</span></div>'
                f'<div class="qm-l1-cb"><em>{esc(d["label"])}</em>{body_inner}</div></article>')
        names = {"yong": "用神", "ri": "日干", "shi": "时干"}
        rels = []
        for a, b in (("ri", "yong"), ("shi", "yong"), ("ri", "shi")):
            da, db = by_role.get(a), by_role.get(b)
            if not da or not db:
                continue
            wa, wb = da["wx"], db["wx"]
            if WX_SHENG.get(wa) == wb:
                rel, rt = "生", "sheng"
            elif WX_KE.get(wa) == wb:
                rel, rt = "克", "ke"
            elif WX_SHENG.get(wb) == wa:
                rel, rt = "受生", "shou"
            elif WX_KE.get(wb) == wa:
                rel, rt = "受克", "shou"
            elif wa == wb:
                rel, rt = "比和", "bi"
            else:
                continue
            rels.append(
                f'<span class="{rt}"><b>{esc(names[a])}</b>（{esc(wa)}）'
                f'<i>{rel}</i><b>{esc(names[b])}</b>（{esc(wb)}）</span>')
        rel_html = f'<div class="qm-l1-rel">{"".join(rels)}</div>' if rels else ""
        new = soup_of(
            '<div class="qm-l1">'
            '<div class="qm-cap"><b>关键三宫</b>'
            '<span>用神看事成不成、日干看你、时干看事势</span></div>'
            f'<div class="qm-l1-body"><div class="qm-l1-map">{"".join(map_cells)}</div>'
            f'<div class="qm-l1-side">{"".join(cards)}</div></div>{rel_html}</div>')
        if h3 is not None:
            new["class"] = list(new.get("class") or []) + ["qm-l1--titled"]
        if fig is not None:
            fig.replace_with(new)
        else:
            grid.replace_with(new)


# ============================================================ 7.0 原文映照谱
def _map(soup):
    for grp in list(soup.select(".at-dossiers")):
        rows = []
        for it in grp.select(".at-dossier"):
            fields = {}
            for f in it.select(".at-f"):
                k_el = f.find("i")
                s_el = f.find("span")
                fields[txt(k_el)] = inner(s_el) if s_el is not None else ""
            feat = fields.get("本局特征") or ""
            quote = fields.get("对应原文") or ""
            book = fields.get("书名:行号") or fields.get("书名") or ""
            if not feat and not quote:
                continue
            rows.append(
                f'<article class="qm-map-row">'
                f'<div class="qm-map-feat"><span>本局特征</span><p>{feat}</p></div>'
                f'<div class="qm-map-mid"><i>对读</i></div>'
                f'<div class="qm-map-quote"><span>对应原文</span>'
                f'<blockquote>{quote}</blockquote><cite>——{esc(book)}</cite></div></article>')
        if not rows:
            continue
        new = soup_of(
            f'<div class="qm-map"><div class="qm-cap"><b>原文映照 · 局象对读</b>'
            f'<span>凡 {_cn_int(len(rows))} 条 · 只映射不解读</span></div>'
            f'<div class="qm-map-list">{"".join(rows)}</div></div>')
        grp.replace_with(new)


# ============================================================ 1.4 盘面影响总表
def _impact(soup):
    for root in soup.select(".zw-impact"):
        cls = list(root.get("class") or [])
        if "qm-impact" not in cls:
            root["class"] = cls + ["qm-impact"]
        for spec in root.find_all("div", class_="zwi-spectrum", recursive=False):
            if spec.get("data-v6"):
                continue
            top_b = spec.select_one(".zwi-spec-top b")
            top_s = spec.select_one(".zwi-spec-top span")
            title = txt(top_b) or "影响权重图谱"
            sub = txt(top_s)
            m = re.search(r"共\s*(\d+)\s*项", sub)
            total = m.group(1) if m else ""
            legends = []
            for sp in spec.select(".zwi-legend span"):
                cl_list = [c for c in (sp.get("class") or []) if c in ("foxt", "jade", "blue", "mute")]
                cl = cl_list[0] if cl_list else ""
                cnt_el = sp.find("b")
                cnt = txt(cnt_el) if cnt_el is not None else ""
                parts = []
                for s in sp.find_all(string=True):
                    if s.parent is not None and s.parent.name in ("i", "b"):
                        continue
                    t = str(s).strip()
                    if t:
                        parts.append(t)
                lab = "".join(parts).strip()
                legends.append({"cls": cl, "label": lab, "count": cnt})
            vals = []
            for bi in spec.select(".zwi-bar i"):
                cl_list = [c for c in (bi.get("class") or []) if c in ("foxt", "jade", "blue", "mute")]
                cl = cl_list[0] if cl_list else ""
                fm = re.search(r"flex\s*:\s*(\d+)", bi.get("style") or "")
                fl = int(fm.group(1)) if fm else 1
                vals.append((cl, fl))
            total_flex = sum(v[1] for v in vals) or 1

            def _num_cn(v):
                s = str(v or "").strip()
                if s.isdigit():
                    return _cn_int(int(s))
                return s

            segs = []
            for i, (cl, fl) in enumerate(vals):
                info = next((x for x in legends if x["cls"] == cl), None)
                if info is None and i < len(legends):
                    info = legends[i]
                lab = info["label"] if info else cl
                cnt = _num_cn(info["count"] if info else fl)
                mini = " mini" if fl / total_flex < 0.12 else ""
                segs.append(f'<i class="{esc(cl)}{mini}" style="flex:{fl}">'
                            f'<b>{esc(lab)}</b><em>{esc(cnt)}</em></i>')
            chips = "".join(
                f'<span class="{esc(lg["cls"])}"><i></i>{esc(lg["label"])}'
                f'<b>{esc(_num_cn(lg["count"]))}</b></span>' for lg in legends)
            new = soup_of(
                '<div class="zwi-spectrum qm-iw-band" data-v6="1">'
                '<div class="qm-iw-head"><div class="qm-iw-title">'
                '<span class="qm-iw-kicker">盘面权重谱</span>'
                f'<b>{esc(title)}</b></div>'
                f'<div class="qm-iw-total"><b>{esc(_num_cn(total))}</b>'
                '<span>项盘面因素 · 按决定力分层</span></div></div>'
                f'<div class="qm-iw-bar">{"".join(segs)}</div>'
                f'<div class="qm-iw-legend">{chips}</div></div>')
            spec.replace_with(new)
        for gh in root.select(".zwi-group-h"):
            if gh.get("data-v6"):
                continue
            raw = txt(gh)
            m = re.match(r"^(.*?)[·・]\s*(\d+)\s*项", raw)
            if m:
                name, cnt = m.group(1).strip(), m.group(2)
            else:
                name, cnt = raw, ""
            b = gh.find("b")
            if b is not None:
                b.clear()
                b.append(name)
            sp = gh.find("span")
            if sp is not None:
                sp.clear()
                sp.append(f" · {_cn_int(int(cnt))} 项" if cnt.isdigit() else "")
            em = gh.find("em")
            if em is None:
                em = BeautifulSoup("<em></em>", "html.parser").find()
                gh.append(em)
            em.clear()
            em.append(_TIER_DESC.get(name, ""))
            gh["data-v6"] = "1"
        for tg in root.select(".zwi-tag"):
            t = txt(tg)
            if t in _TAG_MAP:
                tg.clear()
                tg.append(_TAG_MAP[t])
        for i, no in enumerate(root.select(".zwi-no"), 1):
            t = txt(no)
            m = re.search(r"\d+", t)
            v = int(m.group(0)) if m else i
            no.clear()
            no.append(_cn_seal(v))


# ============================================================ 八方五件套编号
def _dirs8(soup):
    for box in soup.select(".qm-dirs8"):
        for i, no in enumerate(box.select(".qm-d8-no"), 1):
            t = txt(no)
            m = re.search(r"\d+", t)
            v = int(m.group(0)) if m else i
            no.clear()
            no.append(_cn_seal(v))


# ============================================================ 竖看七层
def _layers(soup):
    for box in soup.select(".qm-layers"):
        for i, art in enumerate(box.select(".qm-layer"), 1):
            lno = art.select_one(".qm-lno")
            if lno is not None:
                lno.clear()
                lno.append(_cn_seal(i))
            lv = art.select_one(".qm-lv")
            tone = "mid"
            if lv is not None:
                cl = lv.get("class") or []
                if "ji" in cl:
                    tone = "ji"
                elif "xiong" in cl:
                    tone = "xiong"
            cs = [c for c in (art.get("class") or []) if not c.startswith("tone-")]
            art["class"] = cs + ["tone-" + tone]


# ============================================================ 汉字宫位（仅 qm 组件内）
def _in_qm(node, root):
    p = node.parent
    while p is not None and p is not root:
        for c in (p.get("class") or []):
            if c.startswith("qm-"):
                return True
        p = p.parent
    return False


def _cn_palaces_in_soup(soup):
    body = soup.find("body")
    if body is None:
        return
    for node in list(body.find_all(string=True)):
        parent = node.parent
        if parent is None:
            continue
        if parent.name in ("style", "script", "pre", "code", "textarea"):
            continue
        if not _in_qm(node, body):
            continue
        raw = str(node)
        if not PAL_RE.search(raw):
            continue
        node.replace_with(PAL_RE.sub(lambda m: m.group(1) + CN[int(m.group(2))], raw))


# ============================================================ 入口
def polish(soup):
    if soup is None:
        return soup
    for fn in (_pan_struct, _pan_wx, _palaces_wx, _ju, _routes, _says, _cross, _timing, _judge, _notes,
               _stages, _dirs, _hours, _l1, _map, _impact, _dirs8, _layers):
        try:
            fn(soup)
        except Exception:  # noqa: BLE001
            continue
    try:
        _cn_palaces_in_soup(soup)
    except Exception:  # noqa: BLE001
        pass
    return soup


CSS_V4 = CSS_V6
