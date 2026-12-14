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


def _e(s):
    return html.escape(str(s or ""), quote=False)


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
        spans = "".join(f'<span>{_e(_t(x))}</span>' for x in foot if _t(x))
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
        items.append(
            f'<div class="g5-cell{cls}"><span class="g5-k">{_e(role)}</span>{art}'
            f'<b class="g5-hero">{_e(lines[0] if lines else "")}</b>'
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
        tone = "good" if mark in ("✅", "⭕", "○") else ("bad" if mark in ("❌", "✕", "✖", "×") else "flat")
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
    for c in cells:
        if not c:
            out.append('<div class="rn-cell void"></div>')
            continue
        name = _t(c.get("name"))
        marks = [_t(x) for x in (c.get("marks") or []) if _t(x)]
        cls = " hot" if marks else (" mid" if name == "中" else "")
        badges = "".join(f"<em>{_e(m)}</em>" for m in marks)
        out.append(f'<div class="rn-cell{cls}"><b>{_e(name)}</b>{badges}</div>')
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
    ("投资占验", "chart_panel"): pan_timeline,
    ("天文占", "chart_list"): pan_xiang,
}


def render(shufa, block):
    """按术法挑专属盘；没有对应形态时返回 None，让上层退回通用渲染器。"""
    fn = _RENDER.get((str(shufa or ""), str(block.get("type") or "")))
    if not fn:
        return None
    try:
        html = fn(block)
    except Exception:
        html = None
    if html:
        return html
    # 失物寻人是多盘术法：第一盘是方位盘，后两盘按内容另取标题，避免三张盘同名
    if str(shufa or "") == "失物寻人" and block.get("type") == "chart_panel":
        raw = repr(block.get("raw") or "")
        cap = "六爻卦象" if "六爻" in raw else ("应期盘" if "应期" in raw else "续盘")
        return _kv_panel(block, cap)
    return None
