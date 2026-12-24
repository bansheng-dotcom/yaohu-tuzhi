# -*- coding: utf-8 -*-
"""多术互参机器化（cross）：把 SKILL.md 第十节「多术互参」从口头要求变成可执行函数。

分工（固定组合，见 SKILL.md 第十节）：
- 成败线：六爻（成败）+ 梅花（体用）+ 小六壬（快断）
- 时空线：奇门（方位时机）+ 大六壬（人事情态应期）+ 太乙（主客胜负）

规则（R-XV-01 交叉验证）：
- 同向（全吉/全凶）→ 一致，置信度不降；
- 吉凶直接相反 → 判「信号冲突」，置信度强制降一级，并追加「仅供参考」；
- 不同侧面（互补组合且不矛盾）→ 互补，不降级。

统一返回：
  {"verdict", "consistent", "downgrade", "confidence", "note", "conflicts"[]}

用法：
  from judge import cross
  cross.merge([{"术": "六爻", "吉凶": "吉"}, {"术": "梅花", "吉凶": "凶"}])
"""

# 固定互参组合（顺序即主次）
COMBOS = {
    "成败": ("六爻", "梅花", "小六壬"),
    "时空": ("奇门", "大六壬", "太乙"),
}
# 组合内各术回答的侧面（不同侧面 → 互补不冲突）
ASPECT = {
    "六爻": "成败", "梅花": "体用动静", "小六壬": "快慢吉凶",
    "梅花易数": "体用动静",
    "奇门": "方位时机", "奇门遁甲": "方位时机", "大六壬": "人事情态应期",
    "太乙": "主客胜负", "太乙神数": "主客胜负",
    "金口诀": "四位速断", "择日": "宜忌择吉", "八字": "终身命理",
    "紫微斗数": "终身命理", "紫微": "终身命理", "七政四余": "终身命理",
    "风水": "阳宅方位", "风水堪舆": "阳宅方位", "投资占验": "方向时间窗",
    "相术": "看相识人", "天文占": "星象大势", "测字": "报字测事",
    "合婚": "婚配合配", "射覆": "取象射物", "失物寻人": "寻回方位",
    "其他": "特殊占",
}

# 同侧分组：同组各术答「同一侧面」，可以直接比吉凶（吉凶相反即信号冲突）；不同组属互补，不强比吉凶
SIDE = {
    "梅花": "一事成败", "梅花易数": "一事成败", "六爻": "一事成败",
    "小六壬": "一事成败", "金口诀": "一事成败",
    "大六壬": "时机方位", "奇门": "时机方位", "奇门遁甲": "时机方位",
    "太乙": "时机方位", "太乙神数": "时机方位", "择日": "时机方位",
    "八字": "终身命理", "紫微斗数": "终身命理", "紫微": "终身命理",
    "七政四余": "终身命理", "风水": "阳宅方位", "风水堪舆": "阳宅方位",
    "投资占验": "方向时间窗", "相术": "看相识人", "天文占": "星象大势",
    "测字": "报字测事", "合婚": "婚配合配", "射覆": "取象射物",
    "失物寻人": "寻回方位", "其他": "特殊占",
}

# 评分口径：决定两份结论能不能直接比吉凶。
# 同侧但口径不同（如细盘 76 分 vs 落宫粗档 44 分）→ 只能并列，不判信号冲突、不降级。
SCALE = {
    "六爻": "细盘", "梅花": "细盘", "梅花易数": "细盘",
    "大六壬": "细盘", "奇门": "细盘", "奇门遁甲": "细盘",
    "太乙": "细盘", "太乙神数": "细盘", "金口诀": "细盘",
    "投资占验": "细盘",
    "小六壬": "粗档",
    "择日": "宜忌",
    "八字": "命理", "紫微斗数": "命理", "紫微": "命理", "七政四余": "命理",
    "风水": "方位", "风水堪舆": "方位",
    "合婚": "合配",
    "射覆": "取象", "失物寻人": "取象", "测字": "取象",
    "相术": "取象", "天文占": "取象", "其他": "取象",
}


def side_of(name):
    """某术所属的同侧分组（未知归「其他」）。"""
    return SIDE.get(str(name or ""), "其他")


def same_side(name_a, name_b):
    """两术是否答同一侧面（同侧才能进入「能不能比」的下一步）。"""
    sa, sb = side_of(name_a), side_of(name_b)
    return bool(sa) and sa == sb and sa != "其他"


def scale_of(name):
    """某术的评分口径（细盘 / 粗档 / 宜忌 / 命理 / 方位 / 合配 / 取象）。"""
    return SCALE.get(str(name or ""), "未标")


def comparable(name_a, name_b):
    """两术能否直接比吉凶：同侧面且同评分口径（细盘比细盘、粗档比粗档）。"""
    return same_side(name_a, name_b) and scale_of(name_a) == scale_of(name_b) != "未标"

_LEVELS = ("高", "中", "低")


def downgrade(conf):
    """置信度降一级（高→中→低，低仍为低）。"""
    if conf in _LEVELS:
        i = _LEVELS.index(conf)
        return _LEVELS[min(i + 1, len(_LEVELS) - 1)]
    return "低"


def _is(verdict, keys):
    return any(k in str(verdict) for k in keys)


def merge(verdicts, combo=None):
    """多术互参合并。

    verdicts: [{"术": 名称, "吉凶": 吉/凶/中/信号冲突, "置信": 可选}]
    combo: COMBOS 的键（"成败"/"时空"），或 None 按传入学法判断。
    """
    if not verdicts or not isinstance(verdicts, list):
        return {"verdict": "无信号", "consistent": False, "downgrade": False,
                "confidence": "低", "note": "未提供任何术法结论，不得下断",
                "conflicts": ["无输入"]}

    names = [str(v.get("术", "")) for v in verdicts]
    label = combo or next((k for k, v in COMBOS.items()
                           if sum(1 for n in names if n in v) >= 2), None)

    jx = [str(v.get("吉凶", "")) for v in verdicts]
    has_ji = any(_is(x, ("吉",)) and not _is(x, ("凶",)) for x in jx)
    has_xiong = any(_is(x, ("凶",)) for x in jx)
    base_conf = "高" if all(v.get("置信") in (None, "高") for v in verdicts) else "中"

    if has_ji and has_xiong:
        return {"verdict": "信号冲突", "consistent": False, "downgrade": True,
                "confidence": downgrade(base_conf),
                "note": f"{'、'.join(n for n in names)} 吉凶相反，降级为「信号冲突，仅供参考」",
                "conflicts": [f"{v.get('术')}={v.get('吉凶')}" for v in verdicts]}

    if has_ji:
        return {"verdict": "吉", "consistent": True, "downgrade": False,
                "confidence": base_conf,
                "note": f"{'、'.join(names)} 同向主吉" + (f"（{label}线互补）" if label else ""),
                "conflicts": []}
    if has_xiong:
        return {"verdict": "凶", "consistent": True, "downgrade": False,
                "confidence": base_conf,
                "note": f"{'、'.join(names)} 同向主凶" + (f"（{label}线互补）" if label else ""),
                "conflicts": []}

    return {"verdict": "中", "consistent": True, "downgrade": False,
            "confidence": "低", "note": f"{'、'.join(names)} 均非明确吉凶，按中平断",
            "conflicts": []}


def aspects(verdicts):
    """返回各术回答的侧面，用于判断「互补」还是「同侧面冲突」。"""
    return [{"术": v.get("术"), "侧面": ASPECT.get(str(v.get("术")), "未归类")}
            for v in verdicts or []]


def format_cross(r):
    """格式化互参结果（内部/校验用）。"""
    lines = [f"【多术互参】{r['verdict']}（置信 {r['confidence']}）"]
    lines.append(f"  {'降级' if r['downgrade'] else '未降级'}：{r['note']}")
    for c in r["conflicts"]:
        lines.append(f"  ⚠ {c}")
    return "\n".join(lines)
