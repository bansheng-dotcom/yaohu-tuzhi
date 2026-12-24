"""逐术专属盘图：同一个 payload，按术法给出不同的盘面形态。

设计原则
- 这一层只管「盘长什么样」，不碰断法逻辑：数据全部来自 report_adapter 已经解析好的
  cells / groups / items，缺字段就退回通用渲染器，绝不猜。
- 每个盘都是独立的形态（爻线、五卦、六宫链、天地盘、四位、九宫、四柱、环、时辰轴…），
  不共用同一套卡片骨架，避免二十个术法长得一模一样。
- 颜色不在这里写死：主题色由 body[data-shufa] 上的 CSS 变量注入，盘图只用 var(--fox) 一族。
"""
import html
import re

# 八卦 → 三爻（上→下），1 阳 0 阴
_TRI = {
    "乾": [1, 1, 1], "兑": [0, 1, 1], "离": [1, 0, 1], "震": [0, 0, 1],
    "巽": [1, 1, 0], "坎": [0, 1, 0], "艮": [1, 0, 0], "坤": [0, 0, 0],
}

# 后天八卦方位盘（上南下北，左东右西）
_FANGWEI = ["巽", "离", "坤", "震", "中", "兑", "艮", "坎", "乾"]

_GUA_NAME = {"乾": "天", "兑": "泽", "离": "火", "震": "雷",
             "巽": "风", "坎": "水", "艮": "山", "坤": "地"}


def _pub_text(s):
    """盘面显示文本降噪：去内部 F 编号、seed、典籍行号与空括注。"""
    x = str(s or "")
    if not x:
        return ""
    if re.search(r"F\s*编号", x):
        return ""
    x = re.sub(r"\bseed=\d+\b", " ", x)
    x = re.sub(r"[（(][^（）()]*F\d{2}[^（）()]*[）)]", "", x)
    x = re.sub(r"(?<![A-Za-z])F\d{2}\s*[=＝]\s*", "", x)
    x = re.sub(r"(?<![A-Za-z])F\d{2}\s*[：:]\s*", "", x)
    x = re.sub(r"\s*(?<![A-Za-z])F\d{2}(?:\s*[/、／–—-]\s*F?\d{2})*\s*", "", x)
    x = re.sub(r"(《[^》]{2,30}》)\s*\d{1,4}\s*行\s*", r"\1", x)
    x = x.replace("脚本", "排盘")
    x = re.sub(r"[（(]\s*[·、，,;；\s]*[）)]", "", x)
    x = re.sub(r"\s*·\s*([）)])", r"\1", x)
    x = re.sub(r"\s{2,}", " ", x)
    x = re.sub(r"\s+([，。；、：！？）)」』】》])", r"\1", x)
    x = re.sub(r"([（(])\s+", r"\1", x)
    return x.strip()


def _e(s):
    return html.escape(_pub_text(s), quote=False)


def _t(s):
    """去掉底稿里带的轻量标签，盘面里只要纯文字。"""
    s = re.sub(r"<[^>]+>", "", str(s or ""))
    return s.replace("&nbsp;", " ").strip()


_WX_GAN = {"甲": "mu", "乙": "mu", "丙": "huo", "丁": "huo",
           "戊": "tu", "己": "tu", "庚": "jin", "辛": "jin",
           "壬": "shui", "癸": "shui"}
_WX_ZHI = {"寅": "mu", "卯": "mu", "巳": "huo", "午": "huo",
           "辰": "tu", "戌": "tu", "丑": "tu", "未": "tu",
           "申": "jin", "酉": "jin", "亥": "shui", "子": "shui"}


def _wx_span(ch, zhi=False, cls="sz-cang"):
    """给干支/藏干单字加五行色类，供报告盘图着色。"""
    wx = (_WX_ZHI if zhi else _WX_GAN).get(ch, "")
    extra = f" wx-{wx}" if wx else ""
    return f'<span class="{cls}{extra}">{_e(ch)}</span>'


def _frame(cls, cap, body, foot=None, extra=""):
    cap_html = ""
    if cap:
        cap_html = f'<figcaption class="pan-cap">{_e(cap)}</figcaption>'
    foot_html = ""
    if foot:
        spans = "".join(f'<span>{_e(_t(x))}</span>' for x in foot if _pub_text(_t(x)))
        if spans:
            foot_html = f'<div class="pan-foot">{spans}</div>'
    return f'<figure class="pan-card {cls}">{cap_html}{body}{extra}{foot_html}</figure>'


def _kv_panel(block, cap):
    """通用「属性盘」：几组标签—取值，供没有专属形态的盘兜底，标题按内容取。"""
    groups = block.get("groups") or []
    out = []
    for g in groups:
        title = _t(g.get("title"))
        if title:
            out.append(f'<div class="kvp-h">{_e(title)}</div>')
        for r in g.get("rows") or []:
            label = _t(r.get("label"))
            vals = [_t(v) for v in (r.get("vals") or []) if _t(v)]
            if not label and not vals:
                continue
            out.append(f'<div class="kvp-r"><i>{_e(label)}</i>'
                       f'<span>{_e(" ".join(vals))}</span></div>')
    if not out:
        return None
    return _frame("pn-kv", cap, f'<div class="kvp">{"".join(out)}</div>', block.get("foot"))


def _bars(bits, cls=""):
    out = []
    for bit in bits:
        if bit:
            out.append('<i class="pn-solid"><b></b></i>')
        else:
            out.append('<i class="pn-broken"><b></b><b></b></i>')
    return f'<div class="pn-yao {cls}">{"".join(out)}</div>'


# ---------------------------------------------------------------- 梅花：五卦并置
_GUA_NO = {"乾": 1, "兑": 2, "离": 3, "離": 3, "震": 4, "巽": 5, "坎": 6, "艮": 7, "坤": 8}


def _hex_full_name(up, dn, fallback=""):
    """由「X上／Y下」补全六十四卦全名（坎上坤下 → 水地比）；缺上下卦则退回原简称。"""
    u, d = _GUA_NO.get(up[:1]), _GUA_NO.get(dn[:1])
    if not (u and d):
        return fallback
    try:
        from gua import GUA64
    except Exception:
        return fallback
    return GUA64.get((u, d), fallback)


def pan_gua5(b):
    cells = b.get("cells") or []
    if len(cells) < 3:
        return None
    items = []
    for c in cells:
        lines = [_t(x.get("v")) for x in (c.get("lines") or [])]
        up = lines[1] if len(lines) > 1 else ""
        dn = lines[2] if len(lines) > 2 else ""
        bits = (_TRI.get(up[:1]) or []) + (_TRI.get(dn[:1]) or [])
        art = _bars(bits) if len(bits) == 6 else ""
        role = _t(c.get("name"))
        cls = " key" if role in ("本卦", "变卦") else ""
        hero = _hex_full_name(up, dn, lines[0] if lines else "")
        lcls = f" len{len(hero)}" if len(hero) >= 4 else ""
        items.append(
            f'<div class="g5-cell{cls}"><span class="g5-k">{_e(role)}</span>{art}'
            f'<b class="g5-hero{lcls}">{_e(hero)}</b>'
            f'<span class="g5-sub">{_e(up)}·{_e(dn)}</span></div>')
    body = f'<div class="g5-grid">{"".join(items)}</div>'
    return _frame("pn-gua5", b.get("cap") or "卦盘", body, b.get("foot"))


# ---------------------------------------------------------------- 小六壬：六宫链
def pan_wheel6(b):
    items = b.get("items") or []
    if len(items) < 4:
        return None
    route = b.get("route") or []
    on_route = {_t(r.get("palace")) for r in route}
    main = {_t(r.get("palace")) for r in route if r.get("main")}
    cells = []
    for it in items:
        name = _t(it.get("name"))
        roles = [_t(x) for x in (it.get("roles") or []) if _t(x)]
        cls = " main" if name in main else (" hit" if name in on_route else "")
        badge = "".join(f"<em>{_e(r)}</em>" for r in roles)
        cells.append(f'<div class="w6-cell{cls}"><b>{_e(name)}</b>'
                     f'<span>{_e(_t(it.get("attr")))}</span>{badge}</div>')
    steps = []
    for i, r in enumerate(route):
        steps.append(f'<div class="w6-step"><i>{_e(_t(r.get("step")))}</i>'
                     f'<b>{_e(_t(r.get("palace")))}</b></div>')
        if i < len(route) - 1:
            steps.append('<span class="w6-arrow">→</span>')
    body = f'<div class="w6-row">{"".join(cells)}</div>'
    extra = f'<div class="w6-route">{"".join(steps)}</div>' if steps else ""
    return _frame("pn-wheel6", b.get("cap") or "六宫盘", body, b.get("foot"), extra)


# ---------------------------------------------------------------- 大六壬：天地盘 + 四课 + 三传
def pan_tiandi(b):
    groups = b.get("groups") or []
    if len(groups) < 1:
        return None
    seq = {}
    for r in groups[0].get("rows") or []:
        txt = " ".join(_t(v) for v in (r.get("vals") or []))
        m = re.match(r"^(天盘|地盘|天将)\s+(.+)$", txt)
        if m:
            seq[m.group(1)] = list(re.sub(r"\s+", "", m.group(2)))
    if not seq.get("天盘") and not seq.get("地盘"):
        return None
    width = max(len(v) for v in seq.values())
    rows_html = []
    for key, cls in (("天盘", "up"), ("地盘", "down"), ("天将", "god")):
        vals = seq.get(key) or []
        if not vals:
            continue
        cells = "".join(f'<span>{_e(v)}</span>' for v in vals)
        cells += '<span class="td-pad"></span>' * (width - len(vals))
        rows_html.append(f'<div class="td-row {cls}"><i>{_e(key)}</i>'
                         f'<div class="td-cells">{cells}</div></div>')
    grid = f'<div class="td-grid">{"".join(rows_html)}</div>'

    def _split(txt):
        m = re.match(r"^(\S{1,3}课|\S{1,3}传)\s+(.+)$", txt)
        return (m.group(1), m.group(2)) if m else ("", txt)

    lessons = []
    for r in (groups[1].get("rows") if len(groups) > 1 else []) or []:
        name, val = _split(" ".join(_t(v) for v in (r.get("vals") or [])))
        if not name:
            continue
        up, _, rest = val.partition("/")
        lessons.append(f'<div class="td-lesson"><i>{_e(name)}</i>'
                       f'<b>{_e(up)}</b><s>∕</s><b>{_e(rest)}</b></div>')
    lessons_html = ""
    if lessons:
        lessons_html = f'<div class="td-lessons">{"".join(reversed(lessons))}</div>'
    chuan = []
    for r in (groups[2].get("rows") if len(groups) > 2 else []) or []:
        name, val = _split(" ".join(_t(v) for v in (r.get("vals") or [])))
        if not name:
            continue
        chuan.append(f'<div class="td-chuan"><i>{_e(name)}</i><b>{_e(val)}</b></div>')
    chuan_html = ""
    if chuan:
        chuan_html = ('<div class="td-trans"><span class="td-lab">三传</span>'
                      f'<div class="td-chain">{"".join(chuan)}</div></div>')
    body = grid + lessons_html + chuan_html
    return _frame("pn-tiandi", b.get("cap") or "课盘", body, b.get("foot"))


# ---------------------------------------------------------------- 金口诀：四位竖列
def pan_four(b):
    groups = b.get("groups") or []
    rows = (groups[0].get("rows") if groups else []) or []
    if len(rows) < 3:
        return None
    cells = []
    for r in rows:
        vals = [_t(v) for v in (r.get("vals") or [])]
        if not vals:
            continue
        big = vals[0]
        meta = " · ".join(v for v in vals[1:] if v)
        cells.append(f'<div class="f4-row"><span class="f4-k">{_e(_t(r.get("label")))}</span>'
                     f'<b class="f4-v">{_e(big)}</b><span class="f4-m">{_e(meta)}</span></div>')
    if not cells:
        return None
    return _frame("pn-four", b.get("cap") or "四位盘", f'<div class="f4-col">{"".join(cells)}</div>',
                  b.get("foot"))


# ---------------------------------------------------------------- 射覆：三传权重 + 六维
def pan_sanxiang(b):
    groups = b.get("groups") or []
    if len(groups) < 2:
        return None
    chuan = []
    for r in groups[0].get("rows") or []:
        vals = [_t(v) for v in (r.get("vals") or [])]
        if len(vals) < 2:
            continue
        weight = 1.0 if "★" in vals[1] else 0.6
        chuan.append((_t(r.get("label")), vals[0], weight, "★" in vals[1]))
    if not chuan:
        return None
    bars = "".join(
        f'<div class="sx-chuan{(" main" if star else "")}"><i>{_e(k)}</i><b>{_e(v)}</b>'
        f'<span class="sx-bar"><u style="width:{int(w * 100)}%"></u></span>'
        f'<em>{w:.1f}</em></div>' for k, v, w, star in chuan)
    dims = []
    for r in (groups[1].get("rows") or []):
        label = _t(r.get("label"))
        vals = [_t(v) for v in (r.get("vals") or []) if _t(v)]
        if not vals:
            continue
        body_txt = vals[0]
        tag = ""
        m = re.search(r"\[(高|中|低)\]", body_txt)
        if m:
            tag = f'<em class="sx-tag t{m.group(1)}">{m.group(1)}</em>'
            body_txt = re.sub(r"\[(高|中|低)\]", "", body_txt).strip()
        extra = "".join(f'<span>{_e(v)}</span>' for v in vals[1:])
        dims.append(f'<div class="sx-dim"><i>{_e(label)}</i><b>{_e(body_txt)}{tag}</b>{extra}</div>')
    blind = []
    for r in (groups[2].get("rows") if len(groups) > 2 else []) or []:
        for v in r.get("vals") or []:
            if _t(v):
                blind.append(_t(v))
    body = ('<div class="sx-chuans">' + bars + '</div>'
            + (f'<div class="sx-dims">{"".join(dims)}</div>' if dims else "")
            + (f'<div class="sx-blind">{_e(" · ".join(blind))}</div>' if blind else ""))
    return _frame("pn-sanxiang", b.get("cap") or "卦盘", body, b.get("foot"))


# ---------------------------------------------------------------- 失物：方位盘
def pan_fangwei(b):
    groups = b.get("groups") or []
    rows = (groups[0].get("rows") if groups else []) or []
    if not rows:
        return None
    steps, info, where = [], [], ""
    for r in rows:
        vals = [_t(v) for v in (r.get("vals") or []) if _t(v)]
        label = _t(r.get("label"))
        joined = " ".join(vals)
        m = re.search(r"方位[：:]\s*([乾兑离震巽坎艮坤中])", joined + " " + label)
        if m:
            where = m.group(1)
        if label in ("月", "日", "时", "落") and vals:
            palace = re.sub(r"^宫\s*→\s*", "", vals[0])
            steps.append((label, palace, vals[1] if len(vals) > 1 else ""))
            continue
        if any(k in joined + label for k in ("五行", "谋事数", "吉凶", "快慢", "方位")):
            info.append(f"{label} {joined}".strip())
    if not steps and not where:
        return None
    cells = []
    for name in _FANGWEI:
        cls = " on" if where and name == where else (" mid" if name == "中" else "")
        cells.append(f'<div class="fw-cell{cls}">{_e(name)}</div>')
    grid = f'<div class="fw-grid">{"".join(cells)}</div>'
    chain = ""
    if steps:
        parts = []
        for i, (k, palace, mark) in enumerate(steps):
            main = " main" if k == "落" else ""
            parts.append(f'<div class="fw-step{main}"><i>{_e(k)}</i><b>{_e(palace)}</b>'
                         f'<em>{_e(mark)}</em></div>')
            if i < len(steps) - 1:
                parts.append('<span class="fw-arrow">→</span>')
        chain = f'<div class="fw-chain">{"".join(parts)}</div>'
    info_html = ('<div class="fw-info">' + "".join(f"<span>{_e(x)}</span>" for x in info) + "</div>"
                 if info else "")
    body = f'<div class="fw-wrap">{grid}<div class="fw-side">{chain}{info_html}</div></div>'
    return _frame("pn-fangwei", b.get("cap") or "寻物盘", body, b.get("foot"))


# ---------------------------------------------------------------- 测字：米字格字卡
def pan_zi(b):
    groups = b.get("groups") or []
    rows = (groups[0].get("rows") if groups else []) or []
    if not rows:
        return None
    char, notes = "", []
    for r in rows:
        label = _t(r.get("label"))
        vals = [_t(v) for v in (r.get("vals") or []) if _t(v)]
        if not char and "：" in label:
            key, _, val = label.partition("：")
            if key.startswith("字"):
                char = val.strip()
                if vals:
                    notes.append(("问事", " ".join(vals)))
                continue
        if label:
            notes.append((label.rstrip("："), " ".join(vals)))
        elif vals:
            notes.append(("", " ".join(vals)))
    if not char:
        return None
    grid = (f'<div class="zi-ge"><b>{_e(char)}</b></div>')
    lines = "".join(
        f'<div class="zi-row"><i>{_e(k)}</i><span>{_e(v)}</span></div>'
        for k, v in notes)
    body = f'<div class="zi-wrap">{grid}<div class="zi-lines">{lines}</div></div>'
    return _frame("pn-zi", b.get("cap") or "字卡", body, b.get("foot"))


# ---------------------------------------------------------------- 相术：三停竖段
def pan_santing(b):
    groups = b.get("groups") or []
    if not groups:
        return None
    bands = []
    for g in groups:
        title = _t(g.get("title"))
        items = []
        for r in g.get("rows") or []:
            label = _t(r.get("label"))
            vals = [_t(v) for v in (r.get("vals") or []) if _t(v)]
            txt = " ".join([label] + vals).strip()
            if txt and txt not in (")", "）"):
                items.append(txt)
        if items:
            bands.append((title, items))
    if not bands:
        return None
    out = []
    for i, (title, items) in enumerate(bands):
        tag = ["上停", "中停", "下停"][i] if i < 3 else f"第{i + 1}段"
        rows = "".join(f'<li>{_e(x)}</li>' for x in items)
        out.append(f'<div class="st-band"><span class="st-tag">{_e(tag)}</span>'
                   f'<div class="st-body">{f"<b>{_e(title)}</b>" if title else ""}'
                   f'<ul>{rows}</ul></div></div>')
    return _frame("pn-santing", b.get("cap") or "形相盘", f'<div class="st-col">{"".join(out)}</div>',
                  b.get("foot"))


# ---------------------------------------------------------------- 合婚：两造对照
def pan_compare(b):
    rows = b.get("rows") or []
    head = b.get("head") or []
    if len(rows) < 3:
        return None
    man = _t(head[1]) if len(head) > 1 else "男"
    woman = _t(head[2]) if len(head) > 2 else "女"
    trs = []
    for r in rows:
        cells = [_t(x) for x in r]
        if not any(cells):
            continue
        if len([c for c in cells if c]) == 1:
            trs.append(f'<tr class="cp-total"><td colspan="3">{_e(cells[0])}</td></tr>')
            continue
        key = cells[0]
        left = cells[1] if len(cells) > 1 else ""
        right = cells[2] if len(cells) > 2 else ""
        same = " same" if left and left == right else ""
        trs.append(f'<tr><th>{_e(key)}</th><td class="m{same}">{_e(left)}</td>'
                   f'<td class="f{same}">{_e(right)}</td></tr>')
    if not trs:
        return None
    table = (f'<table class="cp-tbl"><thead><tr><th></th><th>{_e(man)}</th>'
             f'<th>{_e(woman)}</th></tr></thead><tbody>{"".join(trs)}</tbody></table>')
    return _frame("pn-compare", b.get("cap") or "两造对照", table, b.get("foot"))


# ---------------------------------------------------------------- 择日：十二时辰轴 + 日课头
def pan_hours2(b):
    items = b.get("items") or []
    if len(items) < 8:
        return None
    head = {}
    raw = b.get("raw") or ""

    def _grab(pat):
        m = re.search(pat, raw)
        if not m:
            return ""
        txt = " ".join(x for x in m.groups() if x)
        return re.sub(r"[（(]\s*F\d+\s*[）)]", "", txt).strip()

    for key, pat in (("日课", r"日课\s+([0-9\-]+)\s*(\S+)"),
                     ("建除", r"建除\s*([^\s（(])"),
                     ("黄道", r"黄道\s*([^\s（(]+)"),
                     ("值神", r"值神\s*([^\s（(]+)"),
                     ("宿", r"宿\s*([^\s（(]+)"),
                     ("评分", r"评分\s*([0-9/]+)")):
        val = _grab(pat)
        if val:
            head[key] = val
    head_html = ""
    if head:
        cells = "".join(f'<div class="hr-h"><i>{_e(k)}</i><b>{_e(v)}</b></div>'
                        for k, v in head.items())
        head_html = f'<div class="hr-head">{cells}</div>'
    cells = []
    for it in items:
        name = _t(it.get("name"))
        mark = _t(it.get("mark"))
        if mark in ("✅", "⭕", "○", "吉"):
            tone, mark = "good", "○"
        elif mark in ("❌", "✕", "✖", "×", "凶"):
            tone, mark = "bad", "×"
        elif not mark or mark in ("—", "-"):
            tone, mark = "flat", "—"
        else:
            tone = "flat"
        cells.append(f'<div class="hr-c {tone}"><b>{_e(name)}</b>'
                     f'<span>{_e(mark)}</span></div>')
    body = head_html + f'<div class="hr-axis">{"".join(cells)}</div>'
    return _frame("pn-hours", b.get("cap") or "十二时辰吉凶", body, b.get("foot"))


# ---------------------------------------------------------------- 太乙：十六宫环
def pan_ring(b):
    cells = b.get("cells") or []
    if len(cells) < 16:
        return None
    out = []
    for i, c in enumerate(cells[:25]):
        if not c:
            continue
        r, col = i // 5 + 1, i % 5 + 1
        name = _t(c.get("name"))
        marks = [_t(x) for x in (c.get("marks") or []) if _t(x)]
        cls = " hot" if marks else ""
        if name in ("乾", "坤", "艮", "巽"):
            cls += " corner"
        badges = "".join(f"<em>{_e(m)}</em>" for m in marks)
        out.append(f'<div class="rn-cell{cls}" style="--r:{r};--c:{col}">'
                   f'<b>{_e(name)}</b>{badges}</div>')
    raw = " ".join(_t(x) for x in (b.get("foot") or []))
    ju = re.search(r"局式[：:]\s*(\S*?局)", raw)
    ji = re.search(r"计式[：:]\s*(\S+)", raw)
    sub = " · ".join(x for x in ((ju.group(1) if ju else ""), (ji.group(1) if ji else "")) if x)
    out.append('<div class="rn-center"><div class="rn-plaque">'
               '<span class="rn-c-cap">太 乙</span>'
               '<b class="rn-c-name">十六宫</b>'
               '<i class="rn-c-rule"></i>'
               f'<span class="rn-c-sub">{_e(sub) if sub else "统宗神数"}</span>'
               '</div></div>')
    body = f'<div class="rn-grid">{"".join(out)}</div>'
    return _frame("pn-ring", b.get("cap") or "宫位环", body, b.get("foot"))


# ---------------------------------------------------------------- 八字：四柱竖排
def _sizhu_foot(foot):
    rows = []
    for x in foot or []:
        t = _t(x)
        if not t:
            continue
        m = re.match(r"^([^：:]{1,4})[：:]\s*(.+)$", t)
        label, content = (m.group(1), m.group(2)) if m else ("盘眼", t)
        rows.append(f'<span><i>{_e(label)}</i><b>{_e(content)}</b></span>')
    return f'<div class="pan-foot">{"".join(rows)}</div>' if rows else ""


def pan_sizhu(b):
    cells = b.get("cells") or []
    if len(cells) != 4:
        return None
    out = []
    for c in cells:
        hero = _t(c.get("hero"))
        if not hero:
            return None
        name = _t(c.get("name"))
        lines = [( _t(x.get("k")), _t(x.get("v")) ) for x in (c.get("lines") or [])]
        shishen = next((v for k, v in lines if k == "十神"), "")
        gz_html = "".join(_wx_span(ch, zhi=(i >= 1), cls="gz-c") for i, ch in enumerate(hero))
        rest_parts = []
        for k, v in lines:
            if k == "十神" or not v:
                continue
            if k == "藏干":
                val_html = "".join(_wx_span(ch) for ch in v)
            else:
                val_html = _e(v)
            rest_parts.append(f'<div class="sz-line"><i>{_e(k)}</i><span>{val_html}</span></div>')
        day = " day" if name.startswith("日") else ""
        out.append(f'<div class="sz-pillar{day}"><span class="sz-k">{_e(name)}</span>'
                   f'<span class="sz-ss">{_e(shishen)}</span>'
                   f'<b class="sz-gz">{gz_html}</b>{"".join(rest_parts)}</div>')
    return _frame("pn-sizhu", b.get("cap") or "四柱盘", f'<div class="sz-grid">{"".join(out)}</div>',
                  extra=_sizhu_foot(b.get("foot")))


# ---------------------------------------------------------------- 投资占验：时间轴
def pan_timeline(b):
    groups = b.get("groups") or []
    if not groups:
        return None
    tone = ""
    for line in b.get("foot") or []:
        if "方向" in line:
            tone = _t(line)
            break
    axis = []
    for line in b.get("foot") or []:
        if "数轴" in line:
            axis = re.findall(r"T\+\d+", _t(line))
            break
    rows = []
    for g in groups:
        for r in g.get("rows") or []:
            label = _t(r.get("label"))
            vals = [_t(v) for v in (r.get("vals") or []) if _t(v)]
            if not vals:
                continue
            rows.append(f'<div class="tl-row"><i>{_e(label)}</i>'
                        f'<span>{_e(" · ".join(vals))}</span></div>')
    if not rows:
        return None
    track = ""
    if len(axis) >= 2:
        segs = "".join(f'<div class="tl-tick"><b>{_e(a)}</b></div>' for a in axis)
        track = f'<div class="tl-track">{segs}</div>'
    body = (f'<div class="tl-axis">{_e(tone)}</div>' if tone else "") + track + \
           f'<div class="tl-rows">{"".join(rows)}</div>'
    return _frame("pn-timeline", b.get("cap") or "盘面", body, b.get("foot"))


# ---------------------------------------------------------------- 七政：十二宫横带
def pan_band12(b):
    cells = b.get("cells") or []
    if len(cells) < 12:
        return None
    ring = [c for c in cells if not c.get("center")][:12]
    center = next((c for c in cells if c.get("center")), None)
    if len(ring) < 12:
        return None

    def _vals(c):
        vals = [_t(x.get("v")) for x in (c.get("lines") or []) if _t(x.get("v"))]
        return [v for v in vals if not re.match(r"^F\d", v)]

    out = []
    for c in ring:
        parts = _vals(c)
        out.append(f'<div class="bd-cell"><b>{_e(_t(c.get("name")))}</b>'
                   + "".join(f"<span>{_e(p)}</span>" for p in parts[:3]) + "</div>")
    head = ""
    if center:
        head = (f'<div class="bd-head"><i>{_e(_t(center.get("name")))}</i>'
                f'<span>{_e(" · ".join(_vals(center)))}</span></div>')
    body = head + f'<div class="bd-grid">{"".join(out)}</div>'
    return _frame("pn-band12", b.get("cap") or "星盘", body, b.get("foot"))


# ---------------------------------------------------------------- 天文占：象目条
def pan_xiang(b):
    items = b.get("items") or []
    if len(items) < 2:
        return None
    out = []
    for it in items:
        no = _t(it.get("no"))
        head = _t(it.get("head"))
        lines = "".join(f'<span>{_e(_t(x))}</span>' for x in (it.get("lines") or []) if _t(x))
        out.append(f'<div class="tw-item"><span class="tw-no">{_e(no)}</span>'
                   f'<div class="tw-body"><b>{_e(head)}</b>{lines}</div></div>')
    return _frame("pn-xiang", b.get("cap") or "象目", f'<div class="tw-list">{"".join(out)}</div>',
                  b.get("foot"))


# ---------------------------------------------------------------- 投资占验：六爻 × 梅花双盘
_TZ_TRI_NATURE = {"天": "乾", "泽": "兑", "火": "离", "雷": "震",
                  "风": "巽", "水": "坎", "山": "艮", "地": "坤"}
_TZ_POS = ["上", "五", "四", "三", "二", "初"]


def _tz_names_in(text):
    """按出现顺序找 64 卦名，长名优先，避免子串误匹配。"""
    try:
        from gua import GUA64
        names = sorted(set(GUA64.values()), key=len, reverse=True)
    except Exception:
        names = []
    found, used = [], []
    for name in names:
        for m in re.finditer(re.escape(name), text or ""):
            if any(s <= m.start() < e for s, e in used):
                continue
            used.append((m.start(), m.end()))
            found.append((m.start(), name))
    return [n for _, n in sorted(found)]


def _tz_bits(name):
    try:
        from pan import najia
        u, d = najia._gua64_rev()[name]
        num = {1: "乾", 2: "兑", 3: "离", 4: "震",
               5: "巽", 6: "坎", 7: "艮", 8: "坤"}
        u = u if isinstance(u, str) else num.get(u)
        d = d if isinstance(d, str) else num.get(d)
        if u not in _TRI or d not in _TRI:
            return None
        return _TRI[u] + _TRI[d]
    except Exception:
        return None


def _tz_clean(s):
    s = re.sub(r"\bF\d+\s*", "", str(s or ""))
    s = re.sub(r"^(?:矩阵|主判|数据|数轴)\s*", "", s.strip())
    s = re.sub(r"^[：:·\s]+", "", s)
    return s.strip(" ｜|·")


def _tz_metrics(axis, foot):
    items, notes = [], []
    raw = " ｜ ".join([axis or ""] + list(foot or []))
    for part in re.split(r"[｜|]", raw):
        raw_p = str(part or "").strip()
        if not raw_p:
            continue
        m = re.search(r"数轴\s*(?:F\d+)?\s*[：:]\s*(.+)", raw_p)
        if m:
            val = re.sub(r"\s*[─—–-]{2,}\s*", " · ", m.group(1)).strip()
            items.append(("节点", val))
            continue
        p = _tz_clean(raw_p)
        if not p:
            continue
        # 同一段里并排的「评级 中下 48/100 强度中」拆成两个指标
        p = re.sub(r"(?<=\d)\s+(?=强度[高中低])", " · ", p)
        p = re.sub(r"\s+(?=(?:方向|评级|强度|置信|节点)\s*[：:])", " · ", p)
        if re.search(r"方向|评级|强度|置信|节点|数轴|T\+", p):
            bits = [x.strip() for x in re.split(r"\s*[·•]\s*", p) if x.strip()]
            for b in bits:
                b = _tz_clean(b)
                if not b:
                    continue
                m = re.match(r"^(方向|评级|强度|置信|节点|数轴)\s*[：:]?\s*(.+)$", b)
                if m:
                    items.append((m.group(1) if m.group(1) != "数轴" else "节点", m.group(2)))
                elif "行情" in b or "数据" in b:
                    notes.append(b)
        elif re.search(r"行情|数据|内置|外部|参考", p):
            notes.append(p)
    # 去重保序
    seen = set()
    uniq = []
    for k, v in items:
        key = (k, v)
        if key not in seen:
            seen.add(key)
            uniq.append((k, v))
    return uniq, notes


def _tz_note_row(rows, pred):
    for label, text in rows:
        if pred(label, text):
            return label, text
    return "", ""


def pan_touzi(b):
    """投资占验盘面：六爻纳甲卦（六亲/世应/动空）+ 梅花三卦（本互变/体用/卦气）。"""
    groups = b.get("groups") or []
    rows = []
    for g in groups:
        for r in g.get("rows") or []:
            label = _t(r.get("label"))
            text = " ".join(_t(x) for x in (r.get("vals") or []) if _t(x))
            if label or text:
                rows.append((label, text))
    if not rows:
        return None

    axis = ""
    for label, text in rows:
        if "方向" in label + text and "矩阵" in label + text:
            axis = label + " " + text
            break
    foot = [(_t(x)) for x in (b.get("foot") or []) if _t(x)]
    if not axis:
        for f in foot:
            if "方向" in f:
                axis = f
                break

    # ---------- 六爻
    hlabel, htext = _tz_note_row(rows, lambda l, t: "六爻" in l or "六爻" in t[:12])
    hnames = _tz_names_in(re.sub(r"[（(][^）)]*[）)]", " ", htext))
    if not hnames:
        return pan_timeline(b)
    ben = hnames[0]
    bian = next((n for n in hnames[1:] if n != ben), None)
    hbits = _tz_bits(ben) or []
    bbits = _tz_bits(bian) if bian else None
    if len(hbits) != 6:
        return pan_timeline(b)

    gong_name, gong_wx, shi = "", "", 0
    lines_bu = []
    try:
        from pan import najia
        gmap = najia._gong_map()
        if ben in gmap:
            gong_name, gong_wx, shi = gmap[ben]
        lines_bu = najia.najia_lines(ben)
    except Exception:
        pass
    if not lines_bu:
        return pan_timeline(b)
    ying = ((shi + 2) % 6) + 1 if shi else 0

    # 旬空
    xk = set()
    for _, text in rows:
        m = re.search(r"旬空\s*([子丑寅卯辰巳午未申酉戌亥]{2})", text)
        if m:
            xk = set(m.group(1))
            break

    # 六亲/干支自下而上 → 自上而下
    lines_td = list(reversed(lines_bu))
    hrow = []
    for i, gz in enumerate(lines_td):
        br = gz[1]
        try:
            from pan import najia
            q = najia.liuqin(gong_wx, br) if gong_wx else ""
        except Exception:
            q = ""
        pos_no = 6 - i  # 上=6 ... 初=1
        moving = bool(bbits and hbits[i] != bbits[i])
        tags = []
        if shi and pos_no == shi:
            tags.append("世")
        if ying and pos_no == ying:
            tags.append("应")
        if moving:
            tags.append("动")
        if br in xk:
            tags.append("空")
        solid = bool(hbits[i])
        bar_cls = "tz-bar" + ("" if solid else " broken") + (" moving" if moving else "")
        bar = f'<div class="{bar_cls}"><b></b></div>' if solid else f'<div class="{bar_cls}"><b></b><b></b></div>'
        tag_html = "".join(f'<em class="tz-tag {"hot" if t in ("动","世","应") else ""}">{_e(t)}</em>' for t in tags)
        hrow.append(
            f'<div class="tz-line{" moving" if moving else ""}">'
            f'<i class="tz-pos">{_e(_TZ_POS[i])}</i>'
            f'<span class="tz-q">{_e(q)}<b class="tz-br">{_e(br)}</b></span>'
            f'{bar}<span class="tz-tags">{tag_html}</span></div>')

    # 伏神/注记
    note_rows = []
    for label, text in rows:
        if "六爻" in label:
            continue
        if not re.search(r"[\u4e00-\u9fa5]", label):
            continue
        if re.search(r"伏|旬空", label + " " + text):
            note_rows.append((label, text))
    note_bits = []
    for label, text in note_rows:
        if label or text:
            t = " · ".join(x for x in (label, text) if x)
            if t and t not in note_bits:
                note_bits.append(t)
    # 只保留简短的伏神/旬空注
    note_bits = [x for x in note_bits if not re.search(r"風|风|→", x)][:2]
    # 去掉「平 ·」这类无信息的修饰，留「伏神 + 旬空」
    note_bits = [x.replace(" · 平 · ", " · ") for x in note_bits]
    hnote = " ｜ ".join(note_bits)

    # ---------- 梅花
    mlabel, mtext = _tz_note_row(rows, lambda l, t: "梅花" in l or ("本卦" in t and "变卦" in t))
    mnames_all = _tz_names_in(mtext)
    mben = mnames_all[0] if mnames_all else ""
    mbian = mnames_all[1] if len(mnames_all) > 1 else ""
    parent = re.search(r"[（(]([^）)]*)[）)]", mtext)
    hu_text = parent.group(1) if parent else ""
    hnames_m = [n for n in _tz_names_in(hu_text)]
    mhu = hnames_m[0] if hnames_m else (mnames_all[2] if len(mnames_all) > 2 else "")
    mben_bits = _tz_bits(mben) if mben else None
    mbian_bits = _tz_bits(mbian) if mbian else None
    mhu_bits = _tz_bits(mhu) if mhu else None

    def _gua_col(kind, name, bits, cmp_bits=None):
        if not name or not bits:
            return ""
        lines = []
        for i, bit in enumerate(bits):
            moving = bool(cmp_bits and bits[i] != cmp_bits[i])
            cls = "tz-gbar" + ("" if bit else " broken") + (" moving" if moving else "")
            bars = f'<div class="{cls}"><b></b></div>' if bit else f'<div class="{cls}"><b></b><b></b></div>'
            lines.append(bars)
        return (f'<div class="tz-gua"><span>{_e(kind)}</span><b>{_e(name)}</b>'
                f'<div class="tz-glines">{"".join(lines)}</div></div>')

    if mben_bits:
        cols = _gua_col("本卦", mben, mben_bits) + _gua_col("互卦", mhu, mhu_bits) + \
               _gua_col("变卦", mbian, mbian_bits, mben_bits)
    else:
        cols = ""

    # 体用 / 卦气
    mp_notes = []
    for label, text in rows:
        if re.search(r"体|用|卦气", label + " " + text):
            if any(x in label + text for x in ("六爻", "方向", "评级", "置信")):
                continue
            t = " · ".join(x for x in (label, text) if x)
            if t and t not in mp_notes:
                mp_notes.append(t)
    mp_html = "".join(f'<span>{_e(x)}</span>' for x in mp_notes[:3])

    metrics, notes = _tz_metrics(axis, foot)
    metric_html = "".join(
        f'<div class="tz-metric"><span>{_e(k)}</span><b>{_e(v)}</b></div>'
        for k, v in metrics[:6])
    data_note = ""
    if notes:
        data_note = f'<div class="tz-data">{_e("；".join(notes[:2]))}</div>'

    hex_panel = (
        '<div class="tz-panel tz-hex"><div class="tz-ph">'
        f'<b>六爻</b><span>{_e(ben)}{(" → " + _e(bian)) if bian else " · 静卦"}</span>'
        f'</div><div class="tz-hexbody">{"".join(hrow)}</div>'
        + (f'<div class="tz-hnote">{_e(hnote)}</div>' if hnote else "") + '</div>')
    mei_panel = (
        '<div class="tz-panel tz-mei"><div class="tz-ph"><b>梅花</b>'
        f'<span>{_e(mben)}{(" → " + _e(mbian)) if mbian else ""}</span></div>'
        + (f'<div class="tz-gua-grid">{cols}</div>' if cols else '')
        + (f'<div class="tz-mp">{mp_html}</div>' if mp_html else "") + '</div>')

    body = (f'<div class="tz-top"><div class="tz-title">主判盘 · 六爻 × 梅花</div>'
            f'<div class="tz-metrics">{metric_html}</div></div>'
            f'<div class="tz-grid">{hex_panel}{mei_panel}</div>{data_note}')
    return _frame("pn-touzi", b.get("cap") or "盘面", body)


# ---------------------------------------------------------------- 紫微：十二宫环 + 中宫
_ZW_POS = {
    "巳": (1, 1), "午": (1, 2), "未": (1, 3), "申": (1, 4),
    "酉": (2, 4), "戌": (3, 4), "亥": (4, 4), "子": (4, 3),
    "丑": (4, 2), "寅": (4, 1), "卯": (3, 1), "辰": (2, 1),
}


_ZW_PALACES = ("命宫", "兄弟", "夫妻", "子女", "财帛", "疾厄",
               "迁移", "交友", "官禄", "田宅", "福德", "父母")
_ZW_HUA_CLS = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}


def _zw_cell(c, style=""):
    name = _t(c.get("name"))
    br = next((ch for ch in name[:2] if ch in _ZW_POS), "")
    rest = name.replace(br, "", 1).strip() if br else name
    palace, inline_star = "", ""
    for p in _ZW_PALACES:
        if rest.startswith(p):
            palace, inline_star = p, rest[len(p):].strip()
            break
    if not palace:
        parts = rest.split(None, 1)
        palace = parts[0] if parts else ""
        inline_star = parts[1] if len(parts) > 1 else ""
    # 骨架字符画常写成「巳迁移宫」「亥命宫◎●」：剥掉宫名尾字与命身标记，避免被当成星曜
    inline_star = re.sub(r"^宫\s*", "", inline_star)
    shen_mark = "●" in inline_star or "●" in rest or "身" in rest
    inline_star = re.sub(r"[◎●]", "", inline_star).strip()
    raw_lines = []
    if inline_star:
        raw_lines.append(inline_star)
    for ln in c.get("lines") or []:
        k, v = _t(ln.get("k")), _t(ln.get("v"))
        txt = f"{k} {v}".strip() if k else v
        if txt:
            raw_lines.append(txt)
    stars, ranges, shen = [], [], shen_mark
    for txt in raw_lines:
        m = re.search(r"(\d+)\s*[-–—~]\s*(\d+)", txt)
        if m:
            ranges.append(f"{m.group(1)}–{m.group(2)}")
            if "身" in txt:
                shen = True
            txt = (txt[:m.start()] + txt[m.end():]).replace("身", " ").strip()
        if txt and not re.fullmatch(r"[\s—\-–—·•.]+", txt):
            stars.append(txt)
    star_html = []
    for i, s in enumerate(stars):
        cls = "zw-star" if i == 0 else "zw-star sub"
        if s.startswith("空宫"):
            tail = s[len("空宫"):].strip()
            inner = '<span class="zw-kong">空宫</span>' + (f' {_e(tail)}' if tail else "")
            star_html.append(f'<div class="{cls} empty">{inner}</div>')
        else:
            star_html.append(f'<div class="{cls}">{_e(s)}</div>')
    head = (f'<div class="zw-head"><b class="zw-br">{_e(br)}</b>'
            f'<span class="zw-pal">{_e(palace)}</span></div>')
    foot = ""
    if ranges or shen:
        bits = []
        if ranges:
            bits.append(f'<span class="zw-range">{" · ".join(ranges)}</span>')
        if shen:
            bits.append('<span class="zw-shen">身</span>')
        foot = f'<div class="zw-foot">{"".join(bits)}</div>'
    cls = "zw-cell" + (" noble" if "命" in palace else "")
    st = f' style="{style}"' if style else ""
    return (f'<div class="{cls}"{st}>{head}'
            f'<div class="zw-stars">{"".join(star_html)}</div>{foot}</div>')


def _zw_center(c, foot=None):
    name = _t(c.get("name"))
    val = ""
    m = re.search(r"五行局\s*(.+)", name)
    if m:
        val = m.group(1).strip()
    lines = []
    for ln in c.get("lines") or []:
        k, v = _t(ln.get("k")), _t(ln.get("v"))
        txt = f"{k} {v}".strip() if k else v
        if not txt:
            continue
        if txt.startswith("五行局"):
            val = txt[len("五行局"):].strip() or val
        else:
            lines.append(txt)
    # 五行局统一成金标写法：木3局（局数3）→ 木三局；土五局保持原样
    val = re.sub(r"[（(]局数\d+[）)]", "", val or "").strip()
    mj = re.match(r"^([木火土金水])([2-6])局$", val)
    if mj:
        val = mj.group(1) + "二三四五六"[int(mj.group(2)) - 2] + "局"
    # 四化：兼容中宫「禄太阳 权武曲」与脚注「四化：禄[巨门] 权[太阳]…」两种写法
    pairs, seen = [], set()
    scan = [_t(x) for x in lines] + [_t(x) for x in (foot or [])]
    for txt in scan:
        if "四化" not in txt and not re.match(r"^[禄权科忌]", txt):
            continue
        body = re.sub(r"^.*?四化[：:]\s*", "", txt)
        for m2 in re.finditer(
                r"([禄权科忌])\s*(?:[\[（(]([\u4e00-\u9fa5]{1,4})[\]）)]|([\u4e00-\u9fa5]{1,4}))",
                body):
            star = m2.group(2) or m2.group(3)
            key = (m2.group(1), star)
            if star and key not in seen:
                seen.add(key)
                pairs.append(key)
        if len(pairs) >= 4:
            break
    hua = "".join(
        f'<span class="zw-hua"><i class="zw-h-{_ZW_HUA_CLS.get(h, "ji")}">{_e(h)}</i>'
        f'{_e(s)}</span>' for h, s in pairs)
    inner = (f'<div class="zw-plaque"><span class="zw-c-cap">五 行 局</span>'
             f'<b class="zw-c-name">{_e(val or "—")}</b>'
             f'<i class="zw-c-rule"></i>'
             + (f'<div class="zw-hua-grid">{hua}</div>' if hua else "")
             + '</div>')
    return f'<div class="zw-cell center" style="--r:2;--c:2">{inner}</div>'


def pan_ziwei(b):
    cells = b.get("cells") or []
    if len(cells) < 12:
        return None
    outer, center = [], []
    for c in cells:
        name = _t(c.get("name"))
        br = next((ch for ch in name[:2] if ch in _ZW_POS), "")
        if c.get("center") or not br:
            center.append(c)
        elif br in _ZW_POS:
            outer.append((br, c))
        else:
            center.append(c)
    if len(outer) < 12:
        return None
    outer.sort(key=lambda x: _ZW_POS[x[0]])
    out = []
    for br, c in outer:
        r, col = _ZW_POS[br]
        out.append(_zw_cell(c, f"--r:{r};--c:{col}"))
    if center:
        # 骨架字符画的中宫可能被横划线拆成多带（五行局带 / 四化带）：合并成一个中宫，
        # 避免重复渲染出第二个空「五行局 —」牌位。
        merged = {"name": "；".join(x for x in (_t(c.get("name")) for c in center) if x),
                  "lines": [], "center": True}
        for c in center:
            merged["lines"].extend(c.get("lines") or [])
        out.append(_zw_center(merged, foot=b.get("foot") or []))
    body = f'<div class="zw-grid">{"".join(out)}</div>'
    return _frame("pn-ziwei", b.get("cap") or "紫微命盘", body, b.get("foot"))


# ---------------------------------------------------------------- 失物寻人：续盘专用
_SHEN6 = ("青龙", "朱雀", "勾陈", "腾蛇", "白虎", "玄武")
_YAO_ORD = {"上": 0, "五": 1, "四": 2, "三": 3, "二": 4, "初": 5}


def _mark_tone(t):
    if re.search(r"空|破|冲|刑|墓|煞|凶|失|绝|死", t):
        return "xiong"
    if re.search(r"吉|旺|相|生|成", t):
        return "ji"
    return ""


def _block_rows(b):
    rows = []
    for g in b.get("groups") or []:
        for r in g.get("rows") or []:
            label = _t(r.get("label"))
            text = " ".join(_t(x) for x in (r.get("vals") or []) if _t(x))
            if label or text:
                rows.append((label, text))
    return rows


def _pan_liuyao6(rows, cap="", foot=None):
    """失物寻人第二盘：把六神六爻行还原成爻盘（爻画 + 六亲干支 + 标注）。"""
    shens = [(l, t) for l, t in rows
             if l in _SHEN6 or re.match(r"^[青龙朱雀勾陈腾蛇白虎玄武]", l)]
    if len(shens) < 4:
        return None
    allt = " ".join(l + " " + t for l, t in rows)
    names = _tz_names_in(re.sub(r"[（(][^）)]*[）)]", " ", allt))
    ben = names[0] if names else ""
    bits = _tz_bits(ben) if ben else None
    if not bits or len(bits) != 6:
        return None
    xk = set()
    m = re.search(r"旬空[：:]?\s*([子丑寅卯辰巳午未申酉戌亥]{2})", allt)
    if m:
        xk = set(m.group(1))
    parsed = []
    for shen, text in shens:
        m = re.match(r"^\s*([上五四三二初])爻?\s*(?:[（(]([^）)]*)[）)])?\s*(.*)$", text)
        if not m:
            continue
        pos, paren, rest = m.group(1), m.group(2) or "", m.group(3)
        lq_m = re.search(r"(父母|兄弟|子孙|妻财|官鬼)", rest)
        lq = lq_m.group(1) if lq_m else ""
        gz_m = re.search(r"([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])", rest)
        gz = gz_m.group(1) if gz_m else ""
        residual = rest
        for part in (lq, gz):
            if part:
                residual = residual.replace(part, " ", 1)
        marks = []
        for tok in re.split(r"[\s、，,]+", (paren + " " + residual).strip()):
            tok = tok.strip("（）() ")
            if tok and re.search(r"^(?:世|应|空|破|冲|动|暗动|日冲|月破|旬空|墓|绝|伏|临日建)$", tok):
                if tok not in marks:
                    marks.append(tok)
        if gz and gz[-1] in xk and "空" not in marks:
            marks.append("空")
        parsed.append((pos, lq, gz, shen, marks))
    if len(parsed) < 4:
        return None
    parsed.sort(key=lambda x: _YAO_ORD.get(x[0], 9))
    out = []
    for pos, lq, gz, shen, marks in parsed:
        solid = bool(bits[_YAO_ORD[pos]])
        bars = "<i></i>" if solid else "<i></i><i></i>"
        glyph = "solid" if solid else "broken"
        role = " shiy" if "世" in marks else (" ying" if "应" in marks else "")
        mk = "".join(f'<span class="yao-mk {_mark_tone(x)}">{_e(x)}</span>' for x in marks)
        out.append(
            f'<div class="yao-row{role}"><span class="yao-pos">{_e(pos)}爻</span>'
            f'<span class="yao-glyph {glyph}">{bars}</span>'
            f'<span class="yao-lq">{_e(lq + gz)}</span>'
            f'<span class="yao-shen">{_e(shen)}</span>'
            f'<span class="yao-mks">{mk}</span></div>')
    title = cap or "六爻卦象"
    if ben and ben not in title:
        title += f" · {ben}"
    if "静卦" in allt and "静卦" not in title:
        title += " · 静卦"
    chips = []
    _pos_name = {"1": "初", "2": "二", "3": "三", "4": "四", "5": "五", "6": "上"}
    for l, t in rows:
        if l in _SHEN6:
            continue
        m_shi = re.fullmatch(r"世(\d)\s+应(\d)", l.strip())
        if m_shi:
            joined = (f"世爻在{_pos_name.get(m_shi.group(1), m_shi.group(1))}爻 · "
                      f"应爻在{_pos_name.get(m_shi.group(2), m_shi.group(2))}爻 · {t}")
        elif re.search(r"月建|日辰|旬空|用神|世|应|静卦", l + " " + t) and len(l + t) <= 46:
            joined = " · ".join(x for x in (l, t) if x)
        else:
            continue
        if joined and joined not in chips:
            chips.append(joined)
    for x in (foot or []):
        if _t(x) and _t(x) not in chips:
            chips.append(_t(x))
    return _frame("chart-yao pn-yao6", title,
                  f'<div class="yao-chart">{"".join(out)}</div>', chips)


def _pan_jinkou4(rows, cap="", foot=None):
    """失物寻人续盘：金口诀四位盘 + 五位断语，不再堆成键值列表。"""
    allt = " ".join(l + " " + t for l, t in rows)
    if not all(x in allt for x in ("人元", "贵神", "将神", "地分")):
        return None
    idx = next((i for i, (l, t) in enumerate(rows)
                if l == "人元" or (not l and t.startswith("人元"))), -1)
    if idx < 0 or idx + 2 >= len(rows):
        return None
    l0, t0 = rows[idx]
    headers = [x for x in ([l0] if l0 else []) + re.split(r"\s+", t0)
               if x in ("人元", "贵神", "将神", "地分")]
    if len(headers) < 4:
        return None
    r1l, r1t = rows[idx + 1]
    r2l, r2t = rows[idx + 2]
    t1 = re.split(r"\s+", r1t.strip())
    t2 = re.split(r"\s+", r2t.strip())
    if len(t1) < 3 or len(t2) < 3:
        return None
    pillars = [("人元", r1l, r2l)]
    for j, key in enumerate(("贵神", "将神", "地分")):
        if not t1[j] or not t2[j]:
            return None
        pillars.append((key, t1[j], t2[j]))
    f4 = "".join(
        f'<div class="f4-row"><span class="f4-k">{_e(k)}</span>'
        f'<b class="f4-v">{_e(v)}</b><span class="f4-m">{_e(m)}</span></div>'
        for k, v, m in pillars)
    chips = []
    for l, t in rows[:idx]:
        s = re.sub(r"^金口诀\s*", "", " ".join(x for x in (l, t) if x).strip())
        if s:
            chips.append(s)
    for x in (foot or []):
        if _t(x) and _t(x) not in chips:
            chips.append(_t(x))
    notes = []
    for l, t in rows[idx + 3:]:
        s = " · ".join(x for x in (l, t) if x).strip().strip("· ")
        if not s:
            continue
        key = bool(re.search(r"关键|总断|用爻", s))
        notes.append((s, key))
    notes_html = ""
    if notes:
        notes_html = ('<div class="jk-notes">' + "".join(
            f'<div class="jk-note{" key" if k else ""}">{_e(s)}</div>' for s, k in notes)
            + '</div>')
    if cap in ("", "续盘", "盘面"):
        cap = f"{cap} · 金口诀四位盘" if cap else "金口诀四位盘"
    body = f'<div class="f4-col">{f4}</div>{notes_html}'
    return _frame("pn-four pn-jinkou", cap, body, chips)


_RENDER = {
    ("梅花", "chart_cols"): pan_gua5,
    ("小六壬", "chart_wheel"): pan_wheel6,
    ("大六壬", "chart_panel"): pan_tiandi,
    ("金口诀", "chart_panel"): pan_four,
    ("射覆", "chart_panel"): pan_sanxiang,
    ("失物寻人", "chart_panel"): pan_fangwei,
    ("测字", "chart_panel"): pan_zi,
    ("相术", "chart_panel"): pan_santing,
    ("合婚", "chart_table"): pan_compare,
    ("择日", "chart_hours"): pan_hours2,
    ("太乙神数", "chart_ring"): pan_ring,
    ("八字", "chart_cols"): pan_sizhu,
    ("七政四余", "chart_cols"): pan_band12,
    ("紫微", "chart_cols"): pan_ziwei,
    ("投资占验", "chart_panel"): pan_touzi,
    ("天文占", "chart_list"): pan_xiang,
}


def _render_fn(shufa, typ):
    """术法名容错：方法名可能是「紫微斗数」「八字命理」这类全称，
    精确键未命中时按包含关系回落到专属盘渲染器（否则会退回通用字符画）。"""
    sn = str(shufa or "")
    fn = _RENDER.get((sn, typ))
    if fn:
        return fn
    for (key, t), cand in _RENDER.items():
        if t == typ and key and (key in sn or (sn and sn in key)):
            return cand
    return None


def render(shufa, block):
    """按术法挑专属盘；没有对应形态时返回 None，让上层退回通用渲染器。"""
    fn = _render_fn(shufa, str(block.get("type") or ""))
    if not fn:
        return None
    try:
        html = fn(block)
    except Exception:
        html = None
    if html:
        return html
    # 失物寻人是多盘术法：第一盘是方位盘，后续依次是六爻卦象、金口诀续盘。
    if str(shufa or "") == "失物寻人" and block.get("type") == "chart_panel":
        raw = repr(block.get("raw") or "")
        cap = "六爻卦象" if "六爻" in raw else ("应期盘" if "应期" in raw else "续盘")
        rows = _block_rows(block)
        for extra in (_pan_liuyao6, _pan_jinkou4):
            html = extra(rows, cap, block.get("foot") or [])
            if html:
                return html
        return _kv_panel(block, cap)
    return None
