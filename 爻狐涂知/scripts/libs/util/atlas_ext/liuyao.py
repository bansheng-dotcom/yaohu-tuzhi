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
/* ===== 01 六爻：第二轮整改（金标行动盘 / 白话总结 / 风险边界由 GOLD_UI_CSS 提供） ===== */

/* —— 1.4 旺衰七查图谱：自适应任意张数（4/5/6/7/8…），不靠「刚好 6 张」的假设 ——
   底座：2 列等高网格，卡片内每行等分伸展、综合条贴底对齐，成对卡片底线与分隔线天生对齐。
   偶数张：奇数列发右细线，末行两卡去底线。
   奇数张 / 单张：末卡占满整行并升级为「压轴横卡」——内部 3 列七查格横排（6 行正好 3×2），
   补齐整行宽度，不再出现半行空白与横卡拉长的空荡感。 */
body .ly-strength{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
 gap:0!important;align-items:stretch!important}
body .ly-strength > .ly-str{display:flex!important;flex-direction:column!important;min-width:0!important;
 border-right:0!important}
body .ly-strength > .ly-str > .ly-str-row{flex:1 1 auto!important}
body .ly-strength > .ly-str > .ly-str-sum{margin-top:auto!important}

body .ly-strength.ly-str-even > .ly-str:nth-of-type(odd){border-right:.5pt solid var(--line)!important}
body .ly-strength.ly-str-even > .ly-str:nth-last-of-type(-n+2){border-bottom:0!important}

body .ly-strength.ly-str-odd > .ly-str:nth-of-type(odd){border-right:.5pt solid var(--line)!important}
body .ly-strength.ly-str-single > .ly-str:last-of-type{grid-column:1/-1!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type{grid-column:1/-1!important;display:grid!important;
 grid-template-columns:repeat(3,minmax(0,1fr))!important;column-gap:7mm!important;row-gap:0!important;
 align-items:stretch!important;padding:4.4mm 5mm 4.2mm!important;border-right:0!important;
 border-bottom:0!important;background:linear-gradient(180deg,#FFFEFC 0%,#FBF8F2 100%)!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type::after{content:"";position:absolute!important;
 left:0!important;top:0!important;bottom:0!important;width:2.2pt!important;background:var(--fox)!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type > header{grid-column:1/-1!important;
 display:flex!important;align-items:baseline!important;gap:2.6mm!important;
 padding:0 9mm 2.1mm 0!important;margin:0 0 2.4mm!important;
 border-bottom:.5pt solid var(--line2)!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type > header b{font-size:12.2pt!important;
 letter-spacing:.02em!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type > header span{font-size:7.8pt!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type > .ly-str-row{display:flex!important;
 flex-direction:column!important;align-items:flex-start!important;gap:.9mm!important;min-width:0!important;
 padding:2.1mm 0 2mm!important;border-bottom:.5pt dotted var(--line2)!important;border-right:0!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type > .ly-str-row i{font-size:6.1pt!important;
 letter-spacing:.1em!important;color:var(--faint)!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type > .ly-str-row span{font-family:var(--serif)!important;
 font-size:8.7pt!important;font-weight:600!important;line-height:1.7!important;color:var(--ink2)!important}
body .ly-strength.ly-str-odd > .ly-str:last-of-type > .ly-str-sum{grid-column:1/-1!important;
 margin-top:2.8mm!important;padding:1.9mm 2.6mm!important;align-items:baseline!important}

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
 body .ly-strength{grid-template-columns:1fr!important}
 body .ly-strength > .ly-str{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .ly-strength > .ly-str:last-of-type{border-bottom:0!important}
 body .ly-strength.ly-str-odd > .ly-str:last-of-type{grid-template-columns:1fr!important;
  padding:3.6mm 4mm 3.4mm!important}
 body .ly-strength.ly-str-odd > .ly-str:last-of-type > .ly-str-row{display:grid!important;
  grid-template-columns:26mm minmax(0,1fr)!important;gap:0 3mm!important;
  align-items:baseline!important;padding:1.25mm 0!important}
 body .ly-strength.ly-str-odd > .ly-str:last-of-type::after{display:none!important}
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
    """1.4 旺衰七查：按卡片实数打 parity 类——偶数（2/4/6/8…）成对收尾，
    奇数（3/5/7…）与单张由末卡横排补满整行（CSS_V2 生效），不再假设「刚好 6 张」。"""
    for wrap in soup.select(".ly-strength"):
        cards = [c for c in wrap.find_all(recursive=False)
                 if "ly-str" in (c.get("class") or [])]
        if not cards:
            continue
        cls = [c for c in (wrap.get("class") or [])
               if c not in ("ly-str-even", "ly-str-odd", "ly-str-single")]
        n = len(cards)
        if n == 1:
            cls.extend(("ly-str-odd", "ly-str-single"))
        else:
            cls.append("ly-str-odd" if n % 2 else "ly-str-even")
        wrap["class"] = cls


def polish(soup):
    _board_lucky(soup)
    _board_avoid(soup)
    _summary(soup)
    _risk(soup)
    _blank_fixes(soup)


# ================= 色彩升级（v3）：五行三色令牌 + 天将/六神五行字色 + 暖纸层次 =================
_LY_BR_WX = {"子": "shui", "亥": "shui", "寅": "mu", "卯": "mu", "巳": "huo", "午": "huo",
             "申": "jin", "酉": "jin", "辰": "tu", "戌": "tu", "丑": "tu", "未": "tu"}
_LY_SHEN_WX = {"青龙": "mu", "朱雀": "huo", "勾陈": "tu", "腾蛇": "tu", "螣蛇": "tu", "白虎": "jin", "玄武": "shui"}
_LY_WXC = {"木": "mu", "火": "huo", "土": "tu", "金": "jin", "水": "shui"}


def _ly_add(el, c):
    cs = list(el.get("class") or [])
    if c not in cs:
        cs.append(c)
    el["class"] = cs


def _ly_color(soup):
    import re as _re
    for row in soup.select(".yao-chart .yao-row"):
        lq = row.select_one(".yao-lq")
        if lq is not None:
            t = txt(lq).strip()
            ch = t[-1:] if t else ""
            if ch in _LY_BR_WX:
                _ly_add(lq, "wx-" + _LY_BR_WX[ch])
        sh = row.select_one(".yao-shen")
        if sh is not None:
            t = txt(sh).strip()
            wx = next((v for k, v in _LY_SHEN_WX.items() if k in t), None)
            if wx:
                _ly_add(sh, "wx-" + wx)
    for row in soup.select(".ly-lrow"):
        ls = row.select_one(".ly-ls")
        if ls is not None:
            t = txt(ls).strip()
            wx = next((v for k, v in _LY_SHEN_WX.items() if k in t), None)
            if wx:
                _ly_add(ls, "wx-" + wx)
        em = row.select_one(".ly-main em")
        if em is not None:
            t = txt(em).strip()
            ch = t[-1:] if t else ""
            if ch in _LY_BR_WX:
                _ly_add(em, "wx-" + _LY_BR_WX[ch])
    for five in soup.select(".ly-five"):
        for tg in five.select(".ly-five-tags i"):
            m = _re.search(r"五行[^木火土金水]*([木火土金水])", txt(tg))
            if m:
                _ly_add(five, "wx-" + _LY_WXC[m.group(1)])
                break


_polish_base = polish


def polish(soup):
    orig = soup
    res = _polish_base(soup)
    tgt = res if (res is not None and res is not orig) else orig
    try:
        _ly_color(tgt)
    except Exception:
        pass
    return tgt


CSS_V3 = r"""
/* ===== 六爻 v3 色彩升级：五行三色令牌（学金标）+ 六神五行 + 世应暖纸/青玉 ===== */
body .wx-mu{--wxc:var(--wx-mu-c);--wxs:var(--wx-mu-s);--wxb:var(--wx-mu-b)}
body .wx-huo{--wxc:var(--wx-huo-c);--wxs:var(--wx-huo-s);--wxb:var(--wx-huo-b)}
body .wx-tu{--wxc:var(--wx-tu-c);--wxs:var(--wx-tu-s);--wxb:var(--wx-tu-b)}
body .wx-jin{--wxc:var(--wx-jin-c);--wxs:var(--wx-jin-s);--wxb:var(--wx-jin-b)}
body .wx-shui{--wxc:var(--wx-shui-c);--wxs:var(--wx-shui-s);--wxb:var(--wx-shui-b)}

/* 题首 / 表头：暖纸渐变 */
body figure.pan-card .pan-cap.ly-cap.ly-cap,body .ly-cap.ly-cap.ly-cap{background:linear-gradient(90deg,#FCFAF6 0,#fff 72%)!important;border-bottom:.5pt solid var(--line2)!important}
body .ly-cap b{color:var(--ink)!important}
body .yao-chart .yao-head{background:linear-gradient(180deg,#FCFAF6 0,#FBF8F1 100%)!important;border-bottom:.5pt solid var(--ink)!important}
body .yao-chart .yao-head span{color:var(--muted)!important}

/* 六爻盘：世应暖纸/青玉左条；六亲干支按地支五行着色；六神按五行着色 */
body .yao-chart .yao-row{background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .yao-chart .yao-row.shi,body .yao-chart .yao-row.shiy{background:linear-gradient(90deg,#FDF7F0 0,#fff 46%)!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .yao-chart .yao-row.ying{background:linear-gradient(90deg,#F5FAF8 0,#fff 46%)!important;box-shadow:inset 2.2pt 0 0 var(--jade-deep)!important}
body .yao-chart .yao-row.shiy{background:linear-gradient(90deg,#FDF7F0 0,#fff 40%,#F5FAF8 100%)!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep),inset -2.2pt 0 0 var(--jade-deep)!important}
body figure.pan-card .yao-chart .yao-row .yao-lq,body .ly-pan .yao-chart .yao-row .yao-lq{color:var(--wxc,var(--ink))!important;font-weight:700!important}
body figure.pan-card .yao-chart .yao-row .yao-shen,body .ly-pan .yao-chart .yao-row .yao-shen{color:var(--wxc,var(--muted))!important;font-weight:700!important}
body figure.pan-card .yao-chart .yao-row.shi>span{background:linear-gradient(180deg,#FFFDF9 0,#FDF7F0 100%)!important}
body figure.pan-card .yao-chart .yao-row.ying>span{background:linear-gradient(180deg,#F9FCFA 0,#F2F9F6 100%)!important}
body figure.pan-card .yao-chart .yao-row.shiy>span{background:linear-gradient(90deg,#FDF7F0 0,#fff 52%,#F3FAF7 100%)!important}
body .yao-chart .yao-shen::before{content:""!important;display:inline-block!important;width:1.4mm!important;height:1.4mm!important;
 background:var(--wxc,var(--muted))!important;margin-right:1.2mm!important;vertical-align:middle!important}
body .yao-chart .yao-pos{color:var(--muted)!important}
body .yao-chart .yao-mk.shi{background:var(--fox-deep)!important;color:#fff!important}
body .yao-chart .yao-mk.ying{background:var(--jade-deep)!important;color:#fff!important}

/* 六爻行表（详盘） */
body .ly-lines .ly-lrow,body .ly-table .ly-lrow{background:#fff!important;border-bottom:.5pt solid var(--line)!important}
body .ly-lines .ly-lrow.shi-row,body .ly-table .ly-lrow.shi-row{background:linear-gradient(90deg,#FDF7F0 0,#fff 46%)!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .ly-lines .ly-lrow.ying-row,body .ly-table .ly-lrow.ying-row{background:linear-gradient(90deg,#F5FAF8 0,#fff 46%)!important;box-shadow:inset 2.2pt 0 0 var(--jade-deep)!important}
body .ly-lrow .ly-ls{color:var(--wxc,var(--muted))!important;font-weight:700!important}
body .ly-lrow .ly-ls::before{content:""!important;display:inline-block!important;width:1.4mm!important;height:1.4mm!important;
 background:var(--wxc,var(--muted))!important;margin-right:1.2mm!important;vertical-align:middle!important}
body .ly-lrow .ly-main em{color:var(--wxc,var(--ink))!important;font-weight:700!important}
body .ly-lrow .ly-main b{color:var(--ink)!important}
body .ly-lrow .ly-pos{color:var(--muted)!important}
body .ly-tag.shi{background:var(--fox-deep)!important;color:#fff!important;border-color:var(--fox-deep)!important}
body .ly-tag.ying{background:var(--jade-deep)!important;color:#fff!important;border-color:var(--jade-deep)!important}

/* 用神/五行牌：五行标签着色 */
body .ly-five .ly-five-tags i:last-child{color:var(--wxc,var(--ink))!important;border-color:var(--wxb,var(--line2))!important;background:var(--wxs,#fff)!important;font-weight:700!important}
body .ly-five .ly-five-main{color:var(--ink)!important}
body .ly-five{background:linear-gradient(180deg,#fff 0,#FCFBF8 100%)!important}
body .ly-five.use{background:linear-gradient(180deg,#FFFDF9 0,#FDF7F0 100%)!important;box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
"""

CSS_V2 = CSS_V2 + CSS_V3


# ================= 色彩升级（v4）：六爻卦象按纳甲地支五行着色 =================
_LY_TRI_WX = {"天": "jin", "乾": "jin", "泽": "jin", "兑": "jin", "雷": "mu", "震": "mu", "风": "mu", "巽": "mu",
              "水": "shui", "坎": "shui", "火": "huo", "离": "huo", "山": "tu", "地": "tu", "坤": "tu", "艮": "tu"}
_LY_IDX_POS = {"上": "上爻", "五": "五爻", "四": "四爻", "三": "三爻", "二": "二爻", "初": "初爻"}


def _ly_add4(el, c):
    cs = list(el.get("class") or [])
    if c not in cs:
        cs.append(c)
    el["class"] = cs


def _ly_color2(soup):
    pos_wx = {}
    for row in soup.select(".yao-chart .yao-row"):
        p_el, lq = row.select_one(".yao-pos"), row.select_one(".yao-lq")
        if lq is None:
            continue
        t = txt(lq).strip()
        ch = t[-1:] if t else ""
        if ch not in _LY_BR_WX:
            continue
        wx = _LY_BR_WX[ch]
        if p_el is not None:
            pos_wx[txt(p_el).strip()] = wx
        g = row.select_one(".yao-glyph")
        if g is not None:
            _ly_add4(g, "wx-" + wx)
    for row in soup.select(".ly-lrow"):
        pos = txt(row.select_one(".ly-pos")).strip()
        em = row.select_one(".ly-main em")
        if em is None:
            continue
        t = txt(em).strip()
        ch = t[-1:] if t else ""
        if ch not in _LY_BR_WX:
            continue
        wx = _LY_BR_WX[ch]
        if pos and pos not in pos_wx:
            pos_wx[pos] = wx
        g = row.select_one(".ly-line-glyph")
        if g is not None:
            _ly_add4(g, "wx-" + wx)
    for panel in soup.select(".ly-hex-panel"):
        meta = panel.select_one(".ly-hex-meta b")
        if meta is not None:
            t = txt(meta).strip()
            w = _LY_TRI_WX.get(t[:1]) if t else None
            if w:
                _ly_add4(panel, "wx-" + w)
        for hr in panel.select(".ly-hex-row"):
            idx = txt(hr.select_one(".ly-hex-idx")).strip()
            w = pos_wx.get(_LY_IDX_POS.get(idx, idx))
            ya = hr.select_one(".ly-hex-yao")
            if ya is not None and w:
                _ly_add4(ya, "wx-" + w)


_polish_v4_base = polish


def polish(soup):
    orig = soup
    res = _polish_v4_base(soup)
    tgt = res if (res is not None and res is not orig) else orig
    try:
        _ly_color2(tgt)
    except Exception:
        pass
    _ly_guati(tgt)
    return tgt


CSS_V4 = r"""
/* ===== 六爻 v4 卦象五行着色：每个爻按其纳甲地支五行上色（盘面 / 详盘 / 卦象眼），卦名按其卦五行着色 ===== */

/* 盘面六爻爻画 */
body figure.pan-card .yao-chart .yao-row .yao-glyph i,body .yao-chart .yao-row .yao-glyph i{background:var(--wxc,var(--ink))!important}

/* 详盘六爻爻画（压过世行狐橙强制色，保留世应行底与左条语义） */
body .ly-lines .ly-lrow .ly-line-glyph[class*="wx-"],body .ly-table .ly-lrow .ly-line-glyph[class*="wx-"]{background:var(--wxc,var(--ink))!important}
body .ly-lines .ly-lrow .ly-line-glyph.yin[class*="wx-"],body .ly-table .ly-lrow .ly-line-glyph.yin[class*="wx-"]{background:linear-gradient(90deg,var(--wxc,var(--ink)) 0 42%,transparent 42% 58%,var(--wxc,var(--ink)) 58% 100%)!important}

/* 卦象眼：本卦 / 变卦 六爻大卦画按爻位纳甲五行着色；爻位字取同色 */
body .ly-hero .ly-hex-panel .ly-hex-glyph .ly-hex-row .ly-hex-yao{background:var(--wxc,var(--ink))!important}
body .ly-hero .ly-hex-panel .ly-hex-glyph .ly-hex-row .ly-hex-yao.yin{background:linear-gradient(90deg,var(--wxc,var(--ink)) 0 43%,transparent 43% 57%,var(--wxc,var(--ink)) 57% 100%)!important}
body .ly-hero .ly-hex-row .ly-hex-idx{color:var(--wxc,var(--muted))!important;font-weight:700!important}
body .ly-hero .ly-hex-panel{background:linear-gradient(180deg,#fff 0,#FCFBF8 100%)!important}
body .ly-hero .ly-hex-panel.wx-tu,body .ly-hero .ly-hex-panel.wx-jin{background:linear-gradient(180deg,#fff 0,#FDFAF3 100%)!important}
body .ly-hero .ly-hex-panel.wx-mu,body .ly-hero .ly-hex-panel.wx-shui,body .ly-hero .ly-hex-panel.wx-huo{background:linear-gradient(180deg,#fff 0,#FCFBF8 100%)!important}

/* 卦名与标记：卦名五行字色 + 五行浅底签，世/应保留狐橙/青玉 */
body .ly-hero .ly-hex-meta b{color:var(--wxc,var(--ink))!important}
body .ly-hero .ly-hex-meta i{color:var(--wxc,var(--muted))!important;border-color:var(--wxb,var(--line2))!important;background:var(--wxs,#fff)!important}
"""

CSS_V2 = CSS_V2 + CSS_V4


# ==== v1.16.6 卦身卦体谱（ly-guati）—— 纸本谱牒版式，内嵌 1.2 卦体档案 .ly-sum 末段 ====
import re

from ._common import cards_of, esc, pick_card, soup_of

CSS_LY_GUATI = r"""
/* ===== v1.16.6 六爻专属：卦身卦体谱（ly-guati）—— 内嵌 1.2 卦体档案 .ly-sum 末段 =====
   题头墨方「身」印 + 左卦身五行方印（hero）｜右卦位八阶谱 + 卦体章｜下日冲旺衰 · 反吟伏吟账条 */
body .ly-guati{margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .ly-sum .ly-guati{margin:0!important;border:0!important;border-top:.5pt solid var(--line2)!important}

body .ly-guati .ly-gt-cap{display:flex!important;align-items:center!important;gap:2.6mm!important;padding:2.4mm 4mm!important;background:linear-gradient(90deg,#FCFBF8 0,#fff 78%)!important;border-bottom:.5pt solid var(--line)!important}
body .ly-guati .ly-gt-seal{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:7.2mm!important;height:7.2mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;line-height:1!important}
body .ly-guati .ly-gt-ct{display:flex!important;flex-direction:column!important;gap:.5mm!important;min-width:0!important}
body .ly-guati .ly-gt-ct b{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .ly-guati .ly-gt-ct span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:600!important;letter-spacing:.04em!important;color:var(--muted)!important;line-height:1.5!important}

body .ly-guati .ly-gt-main{display:grid!important;grid-template-columns:42mm minmax(0,1fr)!important;align-items:stretch!important;background:#fff!important}
body .ly-guati .ly-gt-main.no-hero{grid-template-columns:minmax(0,1fr)!important}
body .ly-guati .ly-gt-side{display:flex!important;flex-direction:column!important;min-width:0!important}
body .ly-guati .ly-gt-side.cols-2{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .ly-guati .ly-gt-tile{display:flex!important;flex-direction:column!important;gap:1.3mm!important;min-width:0!important;padding:3.2mm 4mm!important;background:#fff!important}
body .ly-guati .ly-gt-side > .ly-gt-tile{border-bottom:.5pt solid var(--line)!important}
body .ly-guati .ly-gt-side > .ly-gt-tile:last-child{border-bottom:0!important}
body .ly-guati .ly-gt-side.cols-2 > .ly-gt-tile:first-child{border-right:.5pt solid var(--line)!important;border-bottom:0!important}

/* 卦身印（hero）：暖纸底 + 五行双线方印 + 五行角章 */
body .ly-guati .ly-gt-tile.hero{align-items:center!important;justify-content:center!important;text-align:center!important;gap:1.9mm!important;padding:3.4mm 3mm 3.2mm!important;background:linear-gradient(160deg,#FFFEFC 0,#FAF5EC 100%)!important;border-right:.5pt solid var(--line)!important}
body .ly-guati .ly-gt-hero-h{display:flex!important;align-items:baseline!important;gap:1.6mm!important}
body .ly-guati .ly-gt-hero-h > i{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--faint)!important}
body .ly-guati .ly-gt-glyph{--gwx-c:var(--fox-deep);--gwx-s:var(--fox-soft);--gwx-b:var(--line2);position:relative!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:14.6mm!important;height:14.6mm!important;background:var(--gwx-s)!important;border:1pt solid var(--gwx-c)!important}
body .ly-guati .ly-gt-tile.wx-mu .ly-gt-glyph{--gwx-c:var(--wx-mu-c);--gwx-s:var(--wx-mu-s);--gwx-b:var(--wx-mu-b)}
body .ly-guati .ly-gt-tile.wx-huo .ly-gt-glyph{--gwx-c:var(--wx-huo-c);--gwx-s:var(--wx-huo-s);--gwx-b:var(--wx-huo-b)}
body .ly-guati .ly-gt-tile.wx-tu .ly-gt-glyph{--gwx-c:var(--wx-tu-c);--gwx-s:var(--wx-tu-s);--gwx-b:var(--wx-tu-b)}
body .ly-guati .ly-gt-tile.wx-jin .ly-gt-glyph{--gwx-c:var(--wx-jin-c);--gwx-s:var(--wx-jin-s);--gwx-b:var(--wx-jin-b)}
body .ly-guati .ly-gt-tile.wx-shui .ly-gt-glyph{--gwx-c:var(--wx-shui-c);--gwx-s:var(--wx-shui-s);--gwx-b:var(--wx-shui-b)}
body .ly-guati .ly-gt-glyph::after{content:""!important;position:absolute!important;inset:.9mm!important;border:.5pt solid var(--gwx-b)!important;pointer-events:none!important}
body .ly-guati .ly-gt-glyph b.big{position:relative!important;z-index:1!important;font-family:var(--serif)!important;font-size:22pt!important;font-weight:700!important;line-height:1!important;color:var(--gwx-c)!important}
body .ly-guati .ly-gt-glyph b.long{font-size:11pt!important}
body .ly-guati .ly-gt-glyph em{position:absolute!important;right:-1.9mm!important;bottom:-1.9mm!important;z-index:2!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:4.4mm!important;height:4.4mm!important;background:var(--gwx-c)!important;color:#fff!important;font-style:normal!important;font-family:var(--serif)!important;font-size:6.2pt!important;font-weight:700!important;line-height:1!important}
body .ly-guati .ly-gt-note{font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:600!important;line-height:1.5!important;color:var(--muted)!important}

body .ly-guati .ly-gt-k{display:inline-flex!important;align-items:center!important;gap:1.4mm!important;font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.14em!important;color:var(--faint)!important;line-height:1.5!important;white-space:nowrap!important}
body .ly-guati .ly-gt-k::before{content:""!important;flex:0 0 auto!important;width:1.3mm!important;height:1.3mm!important;background:var(--fox)!important}
body .ly-guati .ly-gt-hero-h .ly-gt-k{color:var(--fox-deep)!important}

/* 卦位：大字 + 八宫卦位阶（本宫 → 归魂，当前阶狐橙亮标） */
body .ly-guati .ly-gt-rowh{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;min-width:0!important}
body .ly-guati .ly-gt-val{font-family:var(--serif)!important;font-size:12.4pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.25!important}
body .ly-guati .ly-gt-steps{display:grid!important;grid-template-columns:repeat(8,minmax(0,1fr))!important;margin-top:1.6mm!important}
body .ly-guati .ly-gt-steps > span{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;gap:1.1mm!important;min-width:0!important}
body .ly-guati .ly-gt-steps > span::before{content:""!important;position:absolute!important;top:1.1mm!important;left:0!important;right:0!important;height:.5pt!important;background:var(--line2)!important}
body .ly-guati .ly-gt-steps > span:first-child::before{left:50%!important}
body .ly-guati .ly-gt-steps > span:last-child::before{right:50%!important}
body .ly-guati .ly-gt-steps > span > i{position:relative!important;z-index:1!important;display:block!important;width:2.2mm!important;height:2.2mm!important;border-radius:50%!important;border:.6pt solid var(--line2)!important;background:#fff!important}
body .ly-guati .ly-gt-steps > span > b{font-family:var(--serif)!important;font-size:6.6pt!important;font-weight:600!important;line-height:1.2!important;color:var(--faint)!important;white-space:nowrap!important}
body .ly-guati .ly-gt-steps > span.past > i{background:var(--line2)!important;border-color:var(--line2)!important}
body .ly-guati .ly-gt-steps > span.past > b{color:var(--muted)!important}
body .ly-guati .ly-gt-steps > span.cur > i{background:var(--fox-deep)!important;border-color:var(--fox-deep)!important;box-shadow:0 0 0 1mm var(--fox-soft)!important}
body .ly-guati .ly-gt-steps > span.cur > b{color:var(--fox-deep)!important;font-weight:700!important}

/* 卦体章 / 日冲旺衰 / 反吟伏吟：纸本方签，六冲朱砂 · 六合青玉 · 日破朱砂 */
body .ly-guati .ly-gt-chips{display:flex!important;flex-wrap:wrap!important;gap:1.2mm!important;align-items:center!important}
body .ly-guati .ly-gt-chip{display:inline-flex!important;align-items:baseline!important;gap:1.1mm!important;padding:.4mm 1.8mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;line-height:1.55!important;color:var(--ink2)!important;white-space:nowrap!important}
body .ly-guati .ly-gt-chip b{font-family:var(--serif)!important;font-size:8.2pt!important;font-weight:700!important;color:var(--fox-deep)!important}
body .ly-guati .ly-gt-chip.chong{color:var(--cinnabar)!important;border-color:var(--cinnabar)!important;background:var(--cin-wash)!important}
body .ly-guati .ly-gt-chip.he{color:var(--jade-deep)!important;border-color:var(--jade-deep)!important;background:var(--jade-soft)!important}
body .ly-guati .ly-gt-chip.chong b{color:inherit!important}
body .ly-guati .ly-gt-chip.he b{color:inherit!important}
body .ly-guati .ly-gt-chip em{font-style:normal!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;color:var(--muted)!important;padding-left:1.1mm!important;border-left:.5pt solid var(--line2)!important}
body .ly-guati .ly-gt-chip em.strong{color:var(--jade-deep)!important}
body .ly-guati .ly-gt-chip em.rest{color:var(--ochre)!important}
body .ly-guati .ly-gt-chip em.weak{color:var(--cinnabar)!important}

body .ly-guati .ly-gt-foot{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;background:#FCFBF8!important;border-top:.5pt solid var(--line)!important}
body .ly-guati .ly-gt-foot.cols-1{grid-template-columns:minmax(0,1fr)!important}
body .ly-guati .ly-gt-cap + .ly-gt-foot{border-top:0!important}
body .ly-guati .ly-gt-row{display:grid!important;grid-template-columns:20mm minmax(0,1fr)!important;gap:2.6mm!important;align-items:center!important;min-width:0!important;padding:2.6mm 4mm!important}
body .ly-guati .ly-gt-foot.cols-2 > .ly-gt-row + .ly-gt-row{border-left:.5pt solid var(--line)!important}
body .ly-guati .ly-gt-row .ly-gt-k{color:var(--fox-deep)!important}
body .ly-guati .ly-gt-row .ly-gt-k::before{background:var(--fox-deep)!important}

@media (max-width:760px){
 body .ly-guati .ly-gt-main{grid-template-columns:minmax(0,1fr)!important}
 body .ly-guati .ly-gt-tile.hero{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .ly-guati .ly-gt-side.cols-2{grid-template-columns:minmax(0,1fr)!important}
 body .ly-guati .ly-gt-side.cols-2 > .ly-gt-tile:first-child{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .ly-guati .ly-gt-foot{grid-template-columns:minmax(0,1fr)!important}
 body .ly-guati .ly-gt-foot.cols-2 > .ly-gt-row + .ly-gt-row{border-left:0!important;border-top:.5pt solid var(--line)!important}
}
"""

_LY_GS_RE = re.compile(r"^(.+?)（(.*)）$")
_LY_CHONG_RE = re.compile(r"^(.+?)[:：](.+?)/(.+)$")
_LY_GW_STEPS = ("本宫", "一世", "二世", "三世", "四世", "五世", "游魂", "归魂")
_LY_GW_CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5}
_LY_WX_CN = {"mu": "木", "huo": "火", "tu": "土", "jin": "金", "shui": "水"}
_LY_YAO_IDX = {"初": 1, "二": 2, "三": 3, "四": 4, "五": 5, "上": 6}
_LY_DAY_GZ_RE = re.compile(r"([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])日")
_LY_MONTH_RE = re.compile(r"月建\s*([子丑寅卯辰巳午未申酉戌亥])")


def _ly_gw_step(val):
    """「四世卦 / 游魂卦 / 本宫卦（八纯）」→ 八宫卦位阶序（0 本宫 … 7 归魂）；不识别返回 -1。"""
    v = (val or "").strip()
    if "归魂" in v:
        return 7
    if "游魂" in v:
        return 6
    if "本宫" in v or "八纯" in v or "纯卦" in v:
        return 0
    m = re.search(r"([一二三四五])世", v)
    if m:
        return _LY_GW_CN[m.group(1)]
    return -1


def _ly_fy_is_xiong(val):
    """反吟伏吟：真正出现（非「无 / 无反吟」）才按朱砂语义着色。"""
    v = (val or "").strip()
    if not v or v.startswith("无") or "无反吟" in v or "无伏吟" in v:
        return False
    return ("反吟" in v) or ("伏吟" in v)


def _ly_gt_chip_tone(val):
    """卦体章语义色：六冲朱砂 / 六合青玉 / 其余（含「无（非六合非六冲）」）素签。"""
    t = (val or "").strip()
    if not t or t.startswith("无") or "非六合" in t or "非六冲" in t:
        return ""
    if "六冲" in t:
        return " chong"
    if "六合" in t:
        return " he"
    return ""


def _ly_wx_tone(t):
    """日冲旺衰的旺衰字语义色：旺相青玉 / 休赭 / 囚死朱砂。"""
    t = (t or "").strip()
    if t in ("旺", "相"):
        return " strong"
    if t == "休":
        return " rest"
    if t in ("囚", "死"):
        return " weak"
    return ""


def _ly_guati_derive(soup):
    """旧底稿 / 旧样张未写新字段卡时，从报告 DOM 既有盘面事实确定性反算卦身卦体五值。

    读取 1.1 卦象眼的本卦 / 变卦 / 动爻（.ly-hex-panel 爻画 moving）与 1.2 卦体档案的占时
    （日干支 · 月建地支），调用 pan.najia.zhuang 同一套纳甲装卦内核重算；任一项取不齐返回 None
    （宁缺不误，不猜不编盘面值）。
    """
    ben = bian = ""
    for meta in soup.select(".ly-hero .ly-hex-meta"):
        lab = txt(meta.select_one("i"))
        nm = txt(meta.select_one("b"))
        if "变" in lab:
            bian = bian or nm
        elif "本" in lab:
            ben = ben or nm
    if not ben:
        lead = soup.select_one(".ly-sum-lead b")
        if lead is not None:
            parts = [x.strip() for x in re.split(r"(?:→|->|=>)", txt(lead)) if x.strip()]
            if len(parts) >= 2:
                ben, bian = parts[0], parts[1]
    if not ben:
        return None
    if not bian:
        bian = ben
    panel = soup.select_one(".ly-hero .ly-hex-panel.left") or soup.select_one(".ly-hero .ly-hex-panel")
    if panel is None:
        return None
    dong = []
    for row in panel.select(".ly-hex-row"):
        yao = row.select_one(".ly-hex-yao")
        if yao is None or "moving" not in (yao.get("class") or []):
            continue
        idx = txt(row.select_one(".ly-hex-idx"))
        n = _LY_YAO_IDX.get(idx[:1] if idx else "")
        if n and n not in dong:
            dong.append(n)
    dong.sort()
    day_gz = month_zhi = ""
    for sf in soup.select(".ly-sum .ly-sf"):
        if txt(sf.select_one("i")) != "占时":
            continue
        val = txt(sf.select_one("span"))
        m = _LY_DAY_GZ_RE.search(val)
        day_gz = m.group(1) if m else ""
        m2 = _LY_MONTH_RE.search(val)
        month_zhi = m2.group(1) if m2 else ""
        break
    if not day_gz:
        return None
    try:
        from pan import najia
        r = najia.zhuang(ben, bian, dong, day_gz, month_zhi)
    except Exception:
        return None
    rc = "；".join("%s:%s/%s" % (x.get("爻", ""), x.get("日冲", ""), x.get("旺衰", ""))
                   for x in (r.get("六爻") or []) if x.get("日冲"))
    return {
        "卦位": r.get("卦位") or "",
        "卦身": r.get("卦身") or "",
        "卦体": "、".join(r.get("卦体") or []) or "无（非六合非六冲）",
        "反吟伏吟": r.get("反吟伏吟") or "无",
        "日冲旺衰": rc,
    }


def _ly_guati(soup):
    """解析 F 表「卦位/卦身/卦体/反吟伏吟/日冲旺衰」卡 → 纸本卦身谱，内嵌 1.2 .ly-sum 末段。

    版式：墨方「身」印题头 → 左卦身五行方印（hero，按地支五行着色）+ 右卦位八阶谱 / 卦体章
    → 日冲旺衰 · 反吟伏吟账条。字段缺省不占位：无卦身则卦位卦体并排、无 footer 字段不出账条。
    旧底稿没有新字段卡（v1.7–v1.15 之前写的样张）时，按报告盘面事实调纳甲内核反算补齐，
    保证任何六爻报告都产出同款卦身谱。
    """
    if soup.select_one(".ly-guati"):
        return
    cards = cards_of(soup)
    if not cards:
        return
    gw = pick_card(cards, "卦位")
    gs = pick_card(cards, "卦身")
    gt = pick_card(cards, "卦体")
    fy = pick_card(cards, "反吟伏吟")
    rc = pick_card(cards, "日冲旺衰")
    if not any((gw, gs, gt, fy, rc)) or gw is None or gs is None or gt is None:
        dv = _ly_guati_derive(soup)
        if dv:
            if gw is None and dv["卦位"]:
                gw = {"val": dv["卦位"]}
            if gs is None and dv["卦身"]:
                gs = {"val": dv["卦身"]}
            if gt is None and dv["卦体"]:
                gt = {"val": dv["卦体"]}
            if fy is None and dv["反吟伏吟"]:
                fy = {"val": dv["反吟伏吟"]}
            if rc is None and dv["日冲旺衰"]:
                rc = {"val": dv["日冲旺衰"]}
    if not any((gw, gs, gt, fy, rc)):
        return

    hero = ""
    if gs is not None:
        m = _LY_GS_RE.match(gs["val"])
        base, note = (m.group(1).strip(), m.group(2).strip()) if m else (gs["val"].strip(), "")
        wx = _LY_BR_WX.get(base) if len(base) == 1 else None
        wx_cls = f" wx-{wx}" if wx else ""
        wx_tag = f"<em>{esc(_LY_WX_CN[wx])}</em>" if wx else ""
        long_cls = " long" if len(base) > 1 else ""
        note_html = f'<span class="ly-gt-note">{esc(note)}</span>' if note else ""
        hero = ('<article class="ly-gt-tile hero' + wx_cls + '">'
                '<div class="ly-gt-hero-h"><span class="ly-gt-k">卦身</span><i>月卦身</i></div>'
                f'<div class="ly-gt-glyph"><b class="big{long_cls}">{esc(base)}</b>{wx_tag}</div>'
                f'{note_html}</article>')

    tiles = []
    if gw is not None:
        steps_html = ""
        step = _ly_gw_step(gw["val"])
        if step >= 0:
            cells = []
            for idx, name in enumerate(_LY_GW_STEPS):
                scls = "cur" if idx == step else ("past" if idx < step else "")
                sattr = f' class="{scls}"' if scls else ""
                cells.append(f"<span{sattr}><i></i><b>{esc(name)}</b></span>")
            steps_html = f'<div class="ly-gt-steps">{"".join(cells)}</div>'
        tiles.append('<article class="ly-gt-tile gw">'
                     '<div class="ly-gt-rowh"><span class="ly-gt-k">卦位</span>'
                     f'<b class="ly-gt-val">{esc(gw["val"])}</b></div>{steps_html}</article>')
    if gt is not None:
        chips = "".join(f'<span class="ly-gt-chip{_ly_gt_chip_tone(x)}">{esc(x.strip())}</span>'
                        for x in re.split(r"[、,，/]", gt["val"]) if x.strip())
        tiles.append('<article class="ly-gt-tile gt">'
                     '<span class="ly-gt-k">卦体</span>'
                     f'<div class="ly-gt-chips">{chips}</div></article>')

    rows = []
    if rc is not None:
        chips = []
        for raw in re.split(r"[；;]", rc["val"] or ""):
            raw = raw.strip()
            if not raw:
                continue
            m = _LY_CHONG_RE.match(raw)
            if m:
                st = m.group(2).strip()
                st_tone = " chong" if "破" in st else ""
                wxt = m.group(3).strip()
                wxt_tone = _ly_wx_tone(wxt).strip()
                em_attr = f' class="{wxt_tone}"' if wxt_tone else ""
                chips.append(f'<span class="ly-gt-chip{st_tone}"><b>{esc(m.group(1).strip())}</b>'
                             f'<span>{esc(st)}</span><em{em_attr}>{esc(wxt)}</em></span>')
            else:
                chips.append(f'<span class="ly-gt-chip"><b>{esc(raw)}</b></span>')
        if chips:
            rows.append('<div class="ly-gt-row"><span class="ly-gt-k">日冲旺衰</span>'
                        f'<div class="ly-gt-chips">{"".join(chips)}</div></div>')
    if fy is not None:
        val = fy["val"].strip()
        tone = " chong" if _ly_fy_is_xiong(val) else ""
        rows.append('<div class="ly-gt-row fy"><span class="ly-gt-k">反吟伏吟</span>'
                    f'<div class="ly-gt-chips"><span class="ly-gt-chip{tone}">'
                    f'<b>{esc(val)}</b></span></div></div>')

    main_html = ""
    if hero or tiles:
        main_cls = "ly-gt-main" + ("" if hero else " no-hero")
        side_cls = "ly-gt-side" + (" cols-2" if (not hero and len(tiles) == 2) else "")
        main_html = (f'<div class="{main_cls}">{hero}'
                     f'<div class="{side_cls}">{"".join(tiles)}</div></div>')
    foot_html = ""
    if rows:
        fcls = "ly-gt-foot" + (" cols-1" if len(rows) == 1 else " cols-2")
        foot_html = f'<div class="{fcls}">{"".join(rows)}</div>'
    sub = "八宫卦位 · 月卦身 · 六合六冲 · 反吟伏吟（暗动日破见日冲行）"
    node = soup_of(
        '<div class="ly-guati">'
        '<div class="ly-gt-cap"><span class="ly-gt-seal">身</span>'
        f'<div class="ly-gt-ct"><b>卦身卦体 · 卦位与反吟</b><span>{esc(sub)}</span></div></div>'
        f'{main_html}{foot_html}</div>')
    if node is None:
        return
    anchor = soup.select_one(".ly-sum")
    if anchor is not None:
        anchor.append(node)
    else:
        from ._common import insert_after_impact
        insert_after_impact(soup, node)



CSS_V2 = CSS_V2 + "\n" + CSS_LY_GUATI
