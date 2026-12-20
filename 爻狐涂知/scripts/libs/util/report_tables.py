"""表 → 图：把底稿里的表按「表型」重画成可视组件。

原则
- 表里每一格都要落到图里，只换排法不删内容。
- 只在能明确识别表型时接管；识别不了就返回 None，交回原有的表/卡片分支。
- 颜色取自 body[data-shufa] 注入的 var(--fox) 一族，吉凶用朱砂/青玉，不另起一套。
"""
import html
import re


def _e(s):
    return html.escape(str(s or ""), quote=False)


def _plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(s or ""))).strip()


_TONE = (
    (("大吉", "吉", "旺", "成", "得", "通"), "ji"),
    (("大凶", "凶", "破", "败", "失", "绝", "空"), "xiong"),
    (("平", "中", "待定", "存疑", "无"), "zhong"),
)


def _tone(text):
    t = _plain(text)
    for keys, cls in _TONE:
        for k in keys:
            if k in t:
                return cls
    return "zhong"


def _col(heads, *names, default=-1):
    for name in names:
        for i, h in enumerate(heads):
            if name in h:
                return i
    return default


def _frame(cap, body, cls="tb"):
    cap_html = f'<div class="tb-cap">{_e(cap)}</div>' if cap else ""
    return f'<div class="{cls}">{cap_html}{body}</div>'


# ------------------------------------------------------------------ 神煞云
def t_shensha(heads, rows, cell, cap):
    i_cat = _col(heads, "类别", "类目", "分类", "类")
    i_item = _col(heads, "神煞", "名")
    if i_item < 0:
        return None
    i_pos = _col(heads, "位置", "落宫", "所在")
    i_tone = _col(heads, "吉凶", "性质")
    i_ok = _col(heads, "成立")
    used = {i_cat, i_item, i_pos, i_tone}
    groups, order = {}, []
    last_cat = ""
    for r in rows:
        cat = _plain(r[i_cat]) if 0 <= i_cat < len(r) else ""
        if cat:
            last_cat = cat
        cat = cat or last_cat
        if cat not in groups:
            groups[cat] = []
            order.append(cat)
        groups[cat].append(r)
    blocks = []
    for cat in order:
        items = []
        for r in groups[cat]:
            name = cell(r[i_item]) if i_item < len(r) else ""
            if not _plain(name):
                continue
            explicit_cat = 0 <= i_tone < len(heads)
            if 0 <= i_tone < len(r) and _plain(r[i_tone]):
                tone = _tone(r[i_tone])
            elif 0 <= i_ok < len(r) and _plain(r[i_ok]):
                val = _plain(r[i_ok])
                tone = "xiong" if "不" in val[:6] else ("ji" if "成立" in val else "zhong")
            elif "凶" in cat or "煞" in cat:
                tone = "xiong"
            elif "吉" in cat or "贵" in cat:
                tone = "ji"
            else:
                tone = "zhong"
            metas = []
            for i, h in enumerate(heads):
                if i in used or i >= len(r) or not _plain(r[i]):
                    continue
                metas.append(f'<span><i>{_e(h)}</i>{cell(r[i])}</span>')
            pos = ""
            if 0 <= i_pos < len(r) and _plain(r[i_pos]):
                pos = f'<em class="tb-ss-pos">{cell(r[i_pos])}</em>'
            cat_cls = " cat" if explicit_cat else ""
            items.append(f'<div class="tb-ss-item {tone}{cat_cls}"><i></i>'
                         f'<span class="tb-ss-name">{name}</span>'
                         f'<div class="tb-ss-meta">{pos}{"".join(metas)}</div></div>')
        if not items:
            continue
        cat_html = f'<span class="tb-ss-cat">{_e(cat)}</span>' if cat else ""
        grp_cls = "tb-ss-grp" if cat else "tb-ss-grp no-cat"
        blocks.append(f'<div class="{grp_cls}">{cat_html}'
                      f'<div class="tb-ss-list">{"".join(items)}</div></div>')
    if not blocks:
        return None
    return _frame(cap, f'<div class="tb-ss">{"".join(blocks)}</div>')


# ------------------------------------------------------------------ 运程轴
def t_journey(heads, rows, cell, cap):
    i_name = _col(heads, "大运", "大限", "阶段", "流年", "干支", "年份")
    i_age = _col(heads, "年龄", "年龄段")
    i_year = _col(heads, "起始年", "年份", "年")
    i_tone = _col(heads, "吉凶", "评价", "判读")
    if 0 <= i_tone < len(heads):
        _th = _plain(heads[i_tone])
        if len(_th) > 6 or "观察" in _th or "不预设" in _th:
            i_tone = -1
    if i_name < 0:
        return None
    if i_year == i_age:
        i_year = -1
    # 名称列若是纯序号（紫微大限的「1/2/3」），改用宫位列当标题
    names = [_plain(r[i_name]) for r in rows if i_name < len(r)]
    if names and all(re.fullmatch(r"\d+", n or "") for n in names if n):
        i_palace = _col(heads, "宫位", "宫")
        if i_palace >= 0 and i_palace != i_name:
            i_name = i_palace
    nodes = []
    for seq, r in enumerate(rows, 1):
        name = cell(r[i_name]) if i_name < len(r) else ""
        if not _plain(name):
            continue
        age = cell(r[i_age]) if 0 <= i_age < len(r) and _plain(r[i_age]) else ""
        year = cell(r[i_year]) if 0 <= i_year < len(r) and _plain(r[i_year]) and i_year != i_name else ""
        tone = _tone(r[i_tone]) if 0 <= i_tone < len(r) else "zhong"
        extras = []
        for i, h in enumerate(heads):
            if i in (i_name, i_age, i_year):
                continue
            _hh = _plain(h)
            if i == i_tone and not ("判读" in _hh or "评" in _hh):
                continue
            if i < len(r) and _plain(r[i]):
                extras.append(f'<span><i>{_e(h)}</i>{cell(r[i])}</span>')
        age_html = f'<em class="tb-jr-age">{age}</em>' if age else ""
        year_html = f'<em class="tb-jr-year">{year}</em>' if year else ""
        nodes.append(f'<div class="tb-jr-node {tone}"><span class="tb-jr-no">{seq:02d}</span>'
                     f'<div class="tb-jr-card"><b>{name}</b>{age_html}{year_html}'
                     f'<div class="tb-jr-meta">{"".join(extras)}</div></div></div>')
    if len(nodes) < 2:
        return None
    return _frame(cap, f'<div class="tb-jr">{"".join(nodes)}</div>')


# ------------------------------------------------------------------ 优先级 / 方位条
def t_rank(heads, rows, cell, cap):
    i_no = _col(heads, "优先级", "序", "排名", "优先")
    i_where = _col(heads, "方位", "方向", "宫")
    if i_where < 0:
        return None
    bars = []
    for idx, r in enumerate(rows, 1):
        where = cell(r[i_where]) if i_where < len(r) else ""
        no = _plain(r[i_no]) if 0 <= i_no < len(r) and _plain(r[i_no]) else str(idx)
        metas = []
        for i, h in enumerate(heads):
            if i in (i_no, i_where):
                continue
            if i < len(r) and _plain(r[i]):
                metas.append(f'<span><i>{_e(h)}</i>{cell(r[i])}</span>')
        bars.append(f'<div class="tb-rk"><span class="tb-rk-no">{_e(no)}</span>'
                    f'<b class="tb-rk-where">{where}</b>'
                    f'<div class="tb-rk-meta">{"".join(metas)}</div></div>')
    if not bars:
        return None
    return _frame(cap, f'<div class="tb-rks">{"".join(bars)}</div>')


# ------------------------------------------------------------------ 密表 → 记录卡
_WX_GAN = {"甲": "mu", "乙": "mu", "丙": "huo", "丁": "huo",
           "戊": "tu", "己": "tu", "庚": "jin", "辛": "jin",
           "壬": "shui", "癸": "shui"}
_WX_ZHI = {"寅": "mu", "卯": "mu", "巳": "huo", "午": "huo",
           "辰": "tu", "戌": "tu", "丑": "tu", "未": "tu",
           "申": "jin", "酉": "jin", "亥": "shui", "子": "shui"}


def _rc_wx_cls(text, zhi=False):
    ch = _plain(text)[:1]
    wx = (_WX_ZHI if zhi else _WX_GAN).get(ch, "")
    return f" wx-{wx}" if wx else ""


def _cang_html(raw, html_val):
    """藏干逐字加五行色；只有纯汉字/空格时才包裹，避免破坏已有标签。"""
    if "<" in raw:
        return html_val
    out = []
    for ch in raw:
        if ch.isspace():
            out.append(ch)
        else:
            wx = _WX_GAN.get(ch, "")
            out.append(f'<span class="sz-cang{" wx-" + wx if wx else ""}">{_e(ch)}</span>')
    return "".join(out)


def _is_pillar_table(heads, rows):
    labels = [_plain(h) for h in heads[1:]]
    if len(rows) != 4 or "干" not in labels or "支" not in labels:
        return False
    keys = [_plain(r[0]) for r in rows if r]
    return all(k in ("年", "月", "日", "时") for k in keys)


def _pillar_cards_html(rows, cell, heads, cap=""):
    labels = [_plain(h) for h in heads]
    i_gan = labels.index("干")
    i_zhi = labels.index("支")
    i_ss = next((i for i in range(1, len(labels)) if labels[i] == "十神"), -1)
    cards = []
    for idx, r in enumerate(rows, 1):
        key = _plain(r[0]) if r else ""
        name = key if key.endswith("柱") else key + "柱"
        shishen = cell(r[i_ss]) if 0 <= i_ss < len(r) and _plain(r[i_ss]) else ""
        ss_html = f'<span class="rcp-ss">{shishen}</span>' if shishen else ""
        gan = f'<div class="rcp-char{_rc_wx_cls(cell(r[i_gan]), False) if i_gan < len(r) else ""}">' \
              f'<i>{_e(labels[i_gan])}</i><b>{cell(r[i_gan]) if i_gan < len(r) else ""}</b></div>'
        zhi = f'<div class="rcp-char{_rc_wx_cls(cell(r[i_zhi]), True) if i_zhi < len(r) else ""}">' \
              f'<i>{_e(labels[i_zhi])}</i><b>{cell(r[i_zhi]) if i_zhi < len(r) else ""}</b></div>'
        row_html = []
        for i in range(1, len(labels)):
            if i in (i_gan, i_zhi, i_ss) or i >= len(r) or not _plain(r[i]):
                continue
            raw = str(r[i] or "")
            val = _cang_html(raw, cell(r[i])) if labels[i] == "藏干" else cell(r[i])
            row_html.append(f'<div class="rcp-row"><i>{_e(labels[i])}</i><span>{val}</span></div>')
        if not row_html:
            continue
        cards.append(f'<article class="rcp"><div class="rcp-top"><span class="rcp-no">{idx:02d}</span>'
                     f'<b class="rcp-name">{_e(name)}</b>{ss_html}</div>'
                     f'<div class="rcp-hero">{gan}{zhi}</div>'
                     f'<div class="rcp-rows">{"".join(row_html)}</div></article>')
    if len(cards) != 4:
        return None
    return _frame(cap, f'<div class="tb-rcs tb-pillars">{"".join(cards)}</div>')


def t_records(heads, rows, cell, cap):
    if len(heads) < 3 or len(rows) < 2:
        return None
    if _is_pillar_table(heads, rows):
        special = _pillar_cards_html(rows, cell, heads, cap)
        if special:
            return special
    i_key = 0
    cards = []
    keys = []
    for r in rows:
        if not any(_plain(x) for x in r):
            continue
        key = cell(r[i_key]) if i_key < len(r) and _plain(r[i_key]) else "—"
        pairs = []
        for i in range(1, len(heads)):
            if i < len(r) and _plain(r[i]):
                pairs.append(f'<span><i>{_e(heads[i])}</i>{cell(r[i])}</span>')
        if not pairs:
            continue
        cards.append(f'<div class="tb-rc"><b class="tb-rc-k">{key}</b>'
                     f'<div class="tb-rc-body">{"".join(pairs)}</div></div>')
        keys.append(_plain(r[i_key]))
    if len(cards) < 2:
        return None
    years = len(cards) == 3 and all(k.isdigit() and len(k) == 4 for k in keys)
    cls = "tb-rcs tb-rcs-years" if years else "tb-rcs"
    return _frame(cap, f'<div class="{cls}">{"".join(cards)}</div>')


# ------------------------------------------------------------------ 键值 / 术语 → 定义阵
def t_kv(heads, rows, cell, cap):
    blocks = []
    for r in rows:
        if len(r) < 2:
            continue
        if not _plain(r[0]) and not _plain(r[1]):
            continue
        note = cell(r[2]) if len(r) > 2 and _plain(r[2]) else ""
        note_html = f'<span class="tb-kv-note">{note}</span>' if note else ""
        blocks.append(f'<div class="tb-kv-item"><i>{cell(r[0])}</i>'
                      f'<b>{cell(r[1])}</b>{note_html}</div>')
    if len(blocks) < 2:
        return None
    return _frame(cap, f'<div class="tb-kv">{"".join(blocks)}</div>')


# ------------------------------------------------------------------ 判定表 → 判定卡
def t_verdict(heads, rows, cell, cap):
    i_judge = _col(heads, "判定")
    cards = []
    for r in rows:
        key = cell(r[0]) if r else ""
        if not _plain(key):
            continue
        judge = cell(r[i_judge]) if 0 <= i_judge < len(r) else ""
        tone = _tone(r[i_judge]) if 0 <= i_judge < len(r) else "zhong"
        pairs = []
        for i in range(1, len(heads)):
            if i == i_judge:
                continue
            if i < len(r) and _plain(r[i]):
                pairs.append(f'<span><i>{_e(heads[i])}</i>{cell(r[i])}</span>')
        badge = f'<em class="tb-vd-badge">{judge}</em>' if judge else ""
        cards.append(f'<div class="tb-vd {tone}"><div class="tb-vd-h"><b>{key}</b>{badge}</div>'
                     f'<div class="tb-rc-body">{"".join(pairs)}</div></div>')
    if len(cards) < 2:
        return None
    return _frame(cap, f'<div class="tb-vds">{"".join(cards)}</div>')


def render(shufa, heads, rows, cell, cap=""):
    """按表型挑可视组件；不认识的表返回 None（交回原有分支）。"""
    if not heads or not rows:
        return None
    sig = "".join(heads) + " " + str(cap or "")
    # 已有专门排法的表不在这里抢（九宫全量表在上游已单独处理）
    if any(k in sig for k in ("盘面事实", "判断项", "矩阵取值")):
        return None
    try:
        if "判定" in sig and len(rows) >= 2:
            return t_verdict(heads, rows, cell, cap)
        if "神煞" in sig or ("煞" in sig and "吉凶" in sig):
            return t_shensha(heads, rows, cell, cap)
        if ("大运" in sig or "大限" in sig or "流年" in sig or heads[0] == "阶段"):
            if any(k in sig for k in ("年龄", "起始年", "年份", "判读", "十神", "长生")):
                return t_journey(heads, rows, cell, cap)
        if heads[0] in ("优先级", "优先", "序", "序号", "排名") and "方位" in sig:
            return t_rank(heads, rows, cell, cap)
        if len(heads) == 2:
            return t_kv(heads, rows, cell, cap)
        if len(heads) == 3 and len(rows) >= 4:
            return t_kv(heads, rows, cell, cap)
        # 四化矩阵（宫（干）｜禄｜权｜科｜忌）：整盘十二宫也要逐宫成卡、叠成飞星矩阵，
        # 不落成通用记录堆——交给报告层按小表逐行卡处理。
        if len(heads) == 5 and all(k in sig for k in ("禄", "权", "科", "忌")):
            return None
        if len(heads) >= 6 or (len(heads) >= 4 and len(rows) >= 7):
            return t_records(heads, rows, cell, cap)
    except Exception:
        return None
    return None
