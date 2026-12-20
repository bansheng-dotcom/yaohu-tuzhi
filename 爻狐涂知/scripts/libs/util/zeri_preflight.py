# -*- coding: utf-8 -*-
"""择日厚解读底稿契约预检（v1.16.33）。

把「择日 v5 同规格报告」的底稿写作契约固化成可执行检查：
  底稿模板 → docs/templates/择日_厚解读_模板.md
  CLI     → python scripts/zeri_preflight.py <底稿.md> [--manifest <骨架.md>] [--strict] [--json]
  程序入口 → check_text(text, manifest_text=None) / check_file(path, manifest_path=None)

返回字典：{"ok": bool, "errors": [..], "warnings": [..], "passed": [..], "stats": {...}}
只做静态契约检查（不重跑术法、不替代 fcfv --strict 与设计/Art 审计）。
"""
from __future__ import annotations

import io
import os
import re

try:
    from .report import _cell_clean  # noqa: WPS433 — 与渲染端一致的口径（1.5 卡片长度阈值）
except Exception:  # pragma: no cover — 作为顶层脚本导入时的回退
    try:
        from report import _cell_clean  # type: ignore
    except Exception:  # pragma: no cover
        def _cell_clean(s):
            return re.sub(r"[\s*`]", "", s or "")

HOUR_ZHI = "子丑寅卯辰巳午未申酉戌亥"
ALLOWED_MARKS = set("▲△○●·・∙•➖❌✗✖×⭕◯—–-＋+吉平凶")
ALLOWED_DEGREES = {"决定", "修正", "刻度", "取象", "不适用", "无影响"}
BOX_CHARS = "│┌┐└┘─├┤┬┴┼━┃┏┓┗┛═║"


def _clean(s: str) -> str:
    return re.sub(r"[*`]", "", s or "").strip()


def _plain(s: str) -> str:
    return re.sub(r"\s+", "", _clean(s))


def _norm_name(s: str) -> str:
    x = _clean(s)
    x = re.sub(r"[（(][^）)]*[）)]", "", x).strip()
    return re.sub(r"\s+", "", x)


def _lines(text: str):
    return text.splitlines()


def _find_head(lines, pat):
    for i, ln in enumerate(lines):
        if re.match(pat, ln):
            return i
    return -1


def _block_at(lines, i):
    lvl = len(re.match(r"^(#+)", lines[i]).group(1))
    j = i + 1
    while j < len(lines):
        m = re.match(r"^(#+)\s", lines[j])
        if m and len(m.group(1)) <= lvl:
            break
        j += 1
    return "\n".join(lines[i:j])


def block(text: str, pat: str) -> str:
    lines = _lines(text)
    i = _find_head(lines, pat)
    return "" if i < 0 else _block_at(lines, i)


def sub_block(text: str, num: str) -> str:
    """取 `### <num>` 小节（到下一个 ## / ### 为止）。"""
    return block(text, r"^###\s+" + re.escape(num) + r"\b")


def tables(blk: str):
    """抽出块内所有 Markdown 表格：[[header, row, ...], ...]。"""
    out, cur = [], []
    for ln in blk.splitlines():
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells):
                continue
            cur.append(cells)
        else:
            if cur:
                out.append(cur)
                cur = []
    if cur:
        out.append(cur)
    return out


def _find_col(header, *keys):
    for i, h in enumerate(header):
        for k in keys:
            if k in h:
                return i
    return -1


def check_text(text: str, manifest_text: str | None = None) -> dict:
    errors, warnings, passed = [], [], []
    stats = {}

    def E(code, msg):
        errors.append(f"[{code}] {msg}")

    def W(code, msg):
        warnings.append(f"[{code}] {msg}")

    def P(code):
        passed.append(code)

    text = text or ""

    # 1) 十段骨架 ①–⑩
    need_sec = [("①", "排盘"), ("②", "盘面"), ("③", "原文"), ("④", "结论"), ("⑤", "分步"),
                ("⑥", "分歧"), ("⑦", "确定"), ("⑧", "时间"), ("⑨", "行动"), ("⑩", "风险")]
    h2s = [ln for ln in text.splitlines() if ln.startswith("## ")]
    miss_sec = [f"{n}{k}" for n, k in need_sec if not any(n in h and k in h for h in h2s)]
    if miss_sec:
        E("E_SECTIONS", "十段骨架缺失：" + "、".join(miss_sec))
    else:
        P("十段骨架 ①–⑩ 齐全")

    # 2) 1.1 盘图
    b11 = sub_block(text, "1.1")
    if not b11:
        E("E_1_1", "缺少 ### 1.1 盘图小节")
    else:
        m = re.search(r"```[^\n]*\n(.*?)```", b11, re.S)
        if not m:
            E("E_1_1_FENCE", "1.1 缺少 ``` 字符画代码块（盘图 pn-hours 不会触发）")
        else:
            code = m.group(1)
            clines = code.splitlines()

            def _strip_box(s):
                return "".join((" " if c in BOX_CHARS else c) for c in s)

            hour_line = next((_strip_box(x) for x in clines if "时辰" in x and "吉凶" not in x), "")
            mark_line = next((_strip_box(x) for x in clines if "吉凶" in x), "")
            if not hour_line:
                E("E_1_1_HOURS", "1.1 缺「时辰 子 丑 … 亥」一行（12 刻漏格解析依赖此格式）")
            else:
                toks = hour_line.replace("时辰", " ", 1).split()
                if toks != [c for c in HOUR_ZHI]:
                    E("E_1_1_HOURS", f"1.1「时辰」行应为 12 地支顺序 子…亥，实得 {len(toks)} 个：{''.join(toks)[:24]}")
            if not mark_line:
                E("E_1_1_MARKS", "1.1 缺「吉凶」符号行")
            else:
                if re.search(r"F\d", mark_line) or re.search(r"[（(]", mark_line):
                    E("E_1_1_MARKS_NOTE",
                      "1.1「吉凶」行禁止夹带 F 号/括注（如（F12–F23））；F 号放在图后三行对照")
                toks = mark_line.replace("吉凶", " ", 1).split()
                bad = [t for t in toks if len(t) != 1 or t not in ALLOWED_MARKS]
                if len(toks) != 12:
                    E("E_1_1_MARKS", f"1.1「吉凶」行必须恰好 12 个符号（空格分隔），实得 {len(toks)} 个")
                elif bad:
                    E("E_1_1_MARKS", "1.1「吉凶」行含非法符号：" + "、".join(bad[:6]))
            tail = b11[m.end():]
            for lab in ("读法", "符号"):
                if lab not in tail:
                    E("E_1_1_TAIL", f"1.1 代码块后缺「{lab}」行")
            if "冲煞定谁避" not in tail and "冲煞" not in tail:
                E("E_1_1_TAIL", "1.1 代码块后缺「冲煞定谁避（F##）」行")
        if not errors or all(not e.startswith("[E_1_1") for e in errors):
            P("1.1 盘图字符画（时辰 12 格 / 吉凶 12 符号 / 三行图注）")

    # 3) 1.2 日课全量：2+5 格
    b12 = sub_block(text, "1.2")
    t12 = tables(b12)
    if not t12:
        E("E_1_2", "缺少 1.2 日课全量表格")
    else:
        rows = t12[0][1:]
        labels = [_plain(r[0]) if r else "" for r in rows]
        need12 = ["公历", "干支", "农历", "年柱", "月柱", "时柱", "建除", "二十八宿"]
        miss12 = [x for x in need12 if not any(x in l for l in labels)]
        if not any("黄道" in l for l in labels) or not any(("十二值神" in l or "值神" in l) for l in labels):
            miss12.append("黄道/十二值神")
        if miss12:
            E("E_1_2_COLS", "1.2 日课全量缺少行：" + "、".join(miss12))
        extra_bad = [l for l in labels if "日冲" in l or "日禄" in l]
        if extra_bad:
            E("E_1_2_EXTRA",
              f"1.2 不应放「{'、'.join(extra_bad)}」（会撑破历法 2+5 格：请移到 1.4 与 1.9 F 表）")
        pillars = {"干支", "年柱", "月柱", "时柱"}
        facts = [l for l in labels if l and l not in pillars]
        if len(facts) != 7:
            E("E_1_2_FACTS", f"1.2 历法格应为 2+5=7 项（去掉干支/年柱/月柱/时柱），实得 {len(facts)} 项：{'、'.join(facts)}")
        elif not (facts[0].startswith("公历") and facts[1].startswith("农历")):
            E("E_1_2_ORDER", f"1.2 前 2 项须为 公历、农历（上排 2 格），实为：{facts[0]}、{facts[1]}")
        if all(not e.startswith("[E_1_2") for e in errors):
            P("1.2 日课全量：四柱 + 历法 2+5 格")

    # 4) 1.3 吉神凶煞表
    b13 = sub_block(text, "1.3")
    t13 = tables(b13)
    names13 = []
    if not t13:
        E("E_1_3", "缺少 1.3 吉神、凶煞逐条表")
    else:
        h13 = t13[0][0]
        for k in ("类", "名", "出处", "主事", "与本问"):
            if not any(k in h for h in h13):
                E("E_1_3_HEAD", f"1.3 表头缺「{k}」列")
        i_name = _find_col(h13, "名")
        if i_name < 0:
            i_name = 1
        names13 = [_norm_name(r[i_name]) for r in t13[0][1:] if len(r) > i_name and _clean(r[i_name])]
        if not names13:
            E("E_1_3_EMPTY", "1.3 吉神凶煞表无数据行")
        else:
            P("1.3 吉神、凶煞逐条（出处/主事/与本问关系）")

    # 5) 1.4 时空四件
    b14 = sub_block(text, "1.4")
    t14 = tables(b14)
    if not t14:
        E("E_1_4", "缺少 1.4 时空四件表（彭祖/吉神方位/胎神/冲煞）")
    else:
        h14 = t14[0][0]
        for k in ("项", "值", "出处", "读法"):
            if not any(k in h for h in h14):
                E("E_1_4_HEAD", f"1.4 表头缺「{k}」列")
        body14 = [_plain(r[0]) for r in t14[0][1:] if r]
        if len(body14) < 4:
            W("W_1_4", f"1.4 只有 {len(body14)} 项（模板为 5 项：彭祖干/支、吉神方位、胎神、冲煞）")
        for k in ("彭祖", "方位", "胎神", "冲煞"):
            if not any(k in x for x in body14):
                W("W_1_4_ITEM", f"1.4 未见「{k}」项")
        P("1.4 时空四件")

    # 6) 1.5 口径校准（必须并排 + 卡片长度阈值）
    b15 = sub_block(text, "1.5")
    t15 = tables(b15)
    if not t15:
        E("E_1_5", "缺少 1.5 口径校准表（脚本口径 vs 原文口径）")
    else:
        h15 = t15[0][0]
        for k in ("字段", "脚本口径", "原文口径", "差在哪"):
            if not any(k in h for h in h15):
                E("E_1_5_HEAD", f"1.5 表头缺「{k}」列")
        rows15 = t15[0][1:]
        if len(rows15) < 3:
            E("E_1_5_ROWS", f"1.5 至少 3 行口径对照，实得 {len(rows15)} 行")
        maxlen = max((len(_cell_clean(c)) for r in rows15 for c in r), default=0)
        stats["1.5_max_cell"] = maxlen
        if maxlen <= 34:
            E("E_1_5_WIDE",
              f"1.5 表最长单元格仅 {maxlen} 字（≤34），会被渲染成 fc-grid 格盘、zr-cal 口径校准不触发；"
              "请把任一行「差在哪」写足 >34 字（含出处/源码位置）")
        bullets15 = [l for l in b15.splitlines() if re.match(r"^\s*(?:-|\d+\.)\s+", l)]
        if len(bullets15) < 2:
            E("E_1_5_RULES", f"1.5 表后「本报告的处置」列表至少 2 条，实得 {len(bullets15)} 条")
        elif len(bullets15) < 3:
            W("W_1_5_RULES", f"1.5 处置列表仅 {len(bullets15)} 条（金标/模板为 3 条）")
        if all(not e.startswith("[E_1_5") for e in errors):
            P(f"1.5 口径校准（双轨并排 + 卡片长度 {maxlen} 字 >34）")

    # 7) 1.6 宜忌
    b16 = sub_block(text, "1.6")
    t16 = tables(b16)
    if not t16:
        E("E_1_6", "缺少 1.6 宜忌表（协纪宜忌表）")
    else:
        labs = [_plain(r[0]) for r in t16[0][1:] if r]
        if not any("宜" == x or x.startswith("宜") for x in labs) or not any("忌" == x or x.startswith("忌") for x in labs):
            E("E_1_6_ROW", "1.6 表须含「宜」「忌」两行")
        else:
            P("1.6 宜忌（协纪宜忌表）")

    # 8) 1.7 十二时辰（12 行）
    b17 = sub_block(text, "1.7")
    t17 = tables(b17)
    if not t17:
        E("E_1_7", "缺少 1.7 十二时辰吉凶表")
    else:
        rows17 = t17[0][1:]
        if len(rows17) != 12:
            E("E_1_7_ROWS", f"1.7 须逐时列 12 行，实得 {len(rows17)} 行")
        else:
            zs = []
            for r in rows17:
                m = re.search(r"([子丑寅卯辰巳午未申酉戌亥])时", _clean(r[0]))
                zs.append(m.group(1) if m else "?")
            if "".join(zs) != HOUR_ZHI:
                E("E_1_7_ORDER", f"1.7 时辰顺序应为 子…亥，实得 {''.join(zs)}")
            else:
                P("1.7 十二时辰逐时列（12 行）")

    # 9) 1.8 评分分项（9 行，含合计）
    b18 = sub_block(text, "1.8")
    t18 = tables(b18)
    if not t18:
        E("E_1_8", "缺少 1.8 综合评分分项构成表")
    else:
        h18 = t18[0][0]
        for k in ("分项", "加减", "累计", "依据"):
            if not any(k in h for h in h18):
                E("E_1_8_HEAD", f"1.8 表头缺「{k}」列")
        rows18 = t18[0][1:]
        if len(rows18) != 9:
            E("E_1_8_ROWS", f"1.8 评分瀑布须 9 行（基础分…合计），实得 {len(rows18)} 行")
        elif "合计" not in _plain(rows18[-1][0]):
            E("E_1_8_TOTAL", "1.8 最后一行须为「合计」")
        else:
            P("1.8 综合评分瀑布（9 行，合计对账）")

    # 10) 1.9 盘面影响总表
    b19 = sub_block(text, "1.9")
    t19 = tables(b19)
    if not t19:
        E("E_1_9", "缺少 1.9 盘面影响总表（八列）")
    else:
        h19 = t19[0][0]
        for k in ("编号", "字段", "盘面值", "簇", "通道", "程度", "落段", "说明"):
            if not any(k in h for h in h19):
                E("E_1_9_HEAD", f"1.9 表头缺「{k}」列")
        rows19 = t19[0][1:]
        ids, fields, degs = [], [], []
        for r in rows19:
            if len(r) < 8:
                continue
            fid = _plain(r[0])
            ids.append(fid)
            fields.append(_clean(r[1]))
            degs.append(_plain(r[5]))
        stats["F_rows"] = len(ids)
        # 顺序 F01..
        seq = [f"F{i + 1:02d}" for i in range(len(ids))]
        if ids != seq:
            E("E_1_9_IDS", f"1.9 编号须从 F01 连续递增；实得 {ids[:3]}…{ids[-2:] if ids else ''}")
        bad_deg = sorted({d for d in degs if d not in ALLOWED_DEGREES})
        if bad_deg:
            E("E_1_9_DEG", "1.9 出现非法程度：" + "、".join(bad_deg) + "（仅 决定/修正/刻度/取象/不适用/无影响）")
        n_dec = degs.count("决定")
        n_fix = degs.count("修正")
        stats["decide"], stats["modify"] = n_dec, n_fix
        if n_dec + n_fix > 14:
            E("E_1_9_CAP",
              f"1.9 决定+修正共 {n_dec}+{n_fix}={n_dec + n_fix} 项 >14：影响权重图谱首屏上限 14，"
              "多出的决定/修正级会被折进 details；请把时辰等刻度项归「刻度」或压缩到 ≤14")
        if manifest_text:
            mrows = [r for r in (ln.strip() for ln in manifest_text.splitlines())
                     if r.startswith("|") and r.endswith("|")]
            mf = []
            for ln in mrows:
                cells = [_clean(c) for c in ln.strip("|").split("|")]
                if len(cells) >= 2 and re.fullmatch(r"F\d+", cells[0]):
                    mf.append(cells[1])
            miss_f = [x for x in mf if x and x not in fields]
            if miss_f:
                E("E_1_9_SKELETON", "1.9 F 表缺骨架字段：" + "、".join(miss_f[:8]))
            stats["manifest_fields"] = len(mf)
        # 引用提示（正式判定仍以 fcfv --strict 为准）
        cited = set()
        for ln in text.splitlines():
            if re.search(r"依\s", ln) and "未采信" not in ln:
                cited.update(re.findall(r"F\d{1,3}", ln))
        key_fields = [(f"F{i + 1:02d}", f, d) for i, (f, d) in enumerate(zip(fields, degs)) if d in ("决定", "修正")]
        uncited = [fid for fid, _f, _d in key_fields if fid not in cited]
        if uncited:
            W("W_1_9_CITE", "决定/修正级未见「依 F##」引用（fcfv 会拦）：" + "、".join(uncited[:8]))
        if all(not e.startswith("[E_1_9") for e in errors):
            P(f"1.9 盘面影响总表（{len(ids)} 行；决定 {n_dec} + 修正 {n_fix} = {n_dec + n_fix} ≤14）")

    # 11) ② 盘面解读 2.x
    b2 = block(text, r"^##\s*.*②")
    h2_subs = re.findall(r"^###\s+(2\.\d+[^\n]*)", b2, re.M)
    if len(h2_subs) < 3:
        E("E_2", f"② 盘面解读至少 3 个 2.x 子节，实得 {len(h2_subs)} 个")
    else:
        parts = re.split(r"^### ", b2, flags=re.M)[1:]
        miss_lab = []
        for pt in parts:
            for lab in ("术语解读", "白话", "落到你身上"):
                if lab not in pt:
                    miss_lab.append(pt.splitlines()[0][:14] + "缺" + lab)
        if miss_lab:
            W("W_2_LABEL", "② 部分小节缺「术语解读/白话/落到你身上」：" + "；".join(miss_lab[:4]))
        else:
            P(f"② 盘面解读（{len(parts)} 节，术语/白话/落到你身上齐全）")

    # 12) ③ 原文五步
    b3 = block(text, r"^##\s*.*③")
    h3_parts = re.split(r"^### ", b3, flags=re.M)[1:]
    h3_parts = [p for p in h3_parts if re.match(r"3\.\d+", p)]
    if len(h3_parts) < 4:
        E("E_3", f"③ 原文+原文解读至少 4 条五步法，实得 {len(h3_parts)} 条")
    else:
        if len(h3_parts) < 7:
            W("W_3_THICK", f"③ 原文五步共 {len(h3_parts)} 条；金标 9 条、实测 7 条，建议补厚")
        bad3 = []
        for pt in h3_parts:
            ttl = pt.splitlines()[0][:16]
            if ">" not in pt:
                bad3.append(ttl + " 缺原文引用")
            for lab in ("逐句白话", "套到本盘", "落到你身上"):
                if lab not in pt:
                    bad3.append(ttl + " 缺" + lab)
            if "算我错" not in pt and "反例" not in pt:
                bad3.append(ttl + " 缺「什么时候算我错/反例」")
        if bad3:
            E("E_3_FIELDS", "③ 原文五步缺项：" + "；".join(bad3[:6]))
        else:
            P(f"③ 原文五步法（{len(h3_parts)} 条，原文/逐句白话/套到本盘/落到你身上/可证伪齐全）")

    # 13) ④ 结论摘要
    b4 = block(text, r"^##\s*.*④")
    for sub in ("4.1", "4.2", "4.3", "4.4"):
        if not sub_block(text, sub):
            E("E_4", f"④ 结论摘要缺小节 ### {sub}")
    b42 = sub_block(text, "4.2")
    if b42:
        t42 = tables(b42)
        txt42 = _plain(b42)
        for lab in ("本日宜", "本日忌", "可退", "不可退"):
            if lab not in txt42:
                E("E_4_2", f"4.2 宜忌总断缺「{lab}」项（应为本日宜/本日忌/本日可退/本日不可退）")
        if not t42:
            E("E_4_2", "4.2 宜忌总断缺表格")
    b43 = sub_block(text, "4.3")
    if b43:
        for kw in ("本日", "层次精讲", "合计"):
            if kw not in b43:
                E("E_4_3", f"4.3 七级评级缺「{kw}」（评级表须标本日档 + 层次精讲含合计净分）")
    if all(not e.startswith("[E_4") for e in errors):
        P("④ 结论摘要（4.1–4.4、宜忌总断四件、评级与层次精讲）")

    # 14) ⑤ 分步解读（5.1 四柱表 / 5.2 神煞来源 / 5.3 判词帖）
    b51 = sub_block(text, "5.1")
    t51 = tables(b51)
    if not t51:
        E("E_5_1", "缺少 5.1 日课四柱表")
    else:
        h51 = t51[0][0]
        for k in ("柱", "干支", "读法", "合忌"):
            if not any(k in h for h in h51):
                E("E_5_1_HEAD", f"5.1 表头缺「{k}」列")
        if len(t51[0][1:]) != 4:
            E("E_5_1_ROWS", f"5.1 四柱应 4 行，实得 {len(t51[0][1:])} 行")
        else:
            P("5.1 日课四柱（4 行）")

    b52 = sub_block(text, "5.2")
    t52 = tables(b52)
    names52 = []
    if not t52:
        E("E_5_2", "缺少 5.2 神煞逐条来源表")
    else:
        h52 = t52[0][0]
        req = ["神煞", "吉凶", "出自", "主什么事", "成立"]
        for k in req:
            if not any(k in h for h in h52):
                E("E_5_2_HEAD", f"5.2 表头缺「{k}」列（须为：神煞 | 吉凶 | 出自 | 主什么事 | 本日成立否）")
        i_n = _find_col(h52, "神煞")
        i_g = _find_col(h52, "吉凶")
        if i_n < 0:
            i_n = 0
        rows52 = t52[0][1:]
        if not rows52:
            E("E_5_2_EMPTY", "5.2 神煞来源表无数据行")
        for r in rows52:
            if len(r) <= max(i_n, i_g):
                continue
            if i_n >= 0:
                names52.append(_norm_name(r[i_n]))
            if i_g >= 0:
                gx = _plain(r[i_g])
                if gx not in ("吉", "凶"):
                    E("E_5_2_TONE", f"5.2「{_clean(r[i_n])}」吉凶列须为 吉/凶，实得「{gx or '空'}」")
        if names13 and names52:
            missing52 = [x for x in names13 if x and x not in names52]
            if missing52:
                E("E_5_2_COVER", "1.3 已列神煞未写进 5.2（签谱会缺牌）：" + "、".join(missing52))
        if all(not e.startswith("[E_5_2") for e in errors):
            P(f"5.2 神煞逐条来源（{len(names52)} 张，吉/凶列齐全，覆盖 1.3）")

    b53 = sub_block(text, "5.3")
    h53 = block(text, r"^###\s+5\.3\b")
    if not h53:
        E("E_5_3", "缺少 ### 5.3 判词帖小节")
    else:
        first = h53.splitlines()[0]
        if ("置信度" not in first) and ("confidence" not in first.lower()):
            E("E_5_3_HEAD", "5.3 标题须含「置信度」或 confidence（否则判词帖 zr-vcard 不触发）")
        claims = list(re.finditer(r"^(\d+)\.\s+\*\*", h53, re.M))
        stats["claims"] = len(claims)
        if len(claims) < 3:
            E("E_5_3_CLAIMS", f"5.3 判词帖至少 3 条 claim，实得 {len(claims)} 条")
        else:
            if len(claims) < 5:
                W("W_5_3_CLAIMS", f"5.3 判词帖 {len(claims)} 条（金标/实测为 5 条）")
            lines53 = h53.splitlines()
            gaps_ok = True
            for k in range(1, len(claims)):
                prev_line_end = h53[:claims[k].start()].count("\n")  # 当前 claim 所在行号（0-based）
                if prev_line_end - 1 >= 0 and lines53[prev_line_end - 1].strip() != "":
                    gaps_ok = False
                    break
            if not gaps_ok:
                E("E_5_3_GAP", "5.3 各条 claim 之间必须留空行（否则多条会并成 1 张卡，zr-vcard 不触发）")
            parts53 = re.split(r"^\d+\.\s+\*\*", h53, flags=re.M)[1:]
            miss_lab = []
            for pt in parts53:
                if not any(x in pt for x in ("claim", "结论")):
                    miss_lab.append("缺 claim/结论")
                if not any(x in pt for x in ("evidence", "依据")):
                    miss_lab.append("缺 evidence/依据")
                if not any(x in pt for x in ("confidence", "置信度")):
                    miss_lab.append("缺 confidence/置信度")
            if miss_lab:
                W("W_5_3_LABEL", "5.3 部分 claim 缺五件套标签：" + "、".join(sorted(set(miss_lab))[:4]))
            if gaps_ok and all(not e.startswith("[E_5_3") for e in errors):
                P(f"5.3 判词帖（{len(claims)} 条 claim，空行分隔，标题可识别）")

    # 15) ⑥ 分歧并列 6.1–6.4
    b6 = block(text, r"^##\s*.*⑥")
    subs6 = [s for s in ("6.1", "6.2", "6.3", "6.4") if sub_block(text, s)]
    if len(subs6) < 4:
        E("E_6", f"⑥ 分歧并列须 6.1–6.4 四小节，实得 {subs6}")
    else:
        bad6 = []
        for s in subs6:
            bs = sub_block(text, s)
            if "本报告取谁" not in bs:
                bad6.append(s + " 缺「本报告取谁」")
            if "另一说留作什么" not in bs:
                bad6.append(s + " 缺「另一说留作什么」")
        if bad6:
            E("E_6_FIELDS", "⑥ 分歧并列缺项：" + "；".join(bad6))
        else:
            P("⑥ 分歧并列（6.1–6.4，取谁/为什么/另一说齐全）")

    # 16) ⑦ 确定性标注
    b7 = block(text, r"^##\s*.*⑦")
    miss7 = [m for m in ("✅", "⚠️", "❌") if m not in b7]
    if miss7:
        E("E_7", "⑦ 确定性标注缺标记：" + " ".join(miss7) + "（须并列确定/不确定/矛盾三类）")
    else:
        if "确定" not in b7 or "不确定" not in b7 or "矛盾" not in b7:
            W("W_7", "⑦ 三类标题词未齐（确定/不确定/矛盾）")
        P("⑦ 确定性标注（✅/⚠️/❌ 三类并列）")

    # 17) ⑧ 时间节奏（8.1 芯片 / 8.2 候选日表 / 8.3 应期三笺）
    b81 = sub_block(text, "8.1")
    b82 = sub_block(text, "8.2")
    b83 = sub_block(text, "8.3")
    if not b81:
        E("E_8_1", "缺少 ### 8.1 当日时辰取舍")
    else:
        times = re.findall(r"([子丑寅卯辰巳午未申酉戌亥])时[（(]\s*(\d{2}:\d{2})\s*[–—\-~至]\s*(\d{2}:\d{2})", b81)
        stats["8.1_times"] = len(times)
        if not times:
            E("E_8_1_CHIPS",
              "8.1 未抽到任何 `X时（HH:MM–HH:MM）` 时段；zr-window 时辰芯片会残缺（避某时请写成「避X时（…）」）")
        else:
            P(f"8.1 时辰取舍（抽出 {len(times)} 个时段芯片）")
    if not b82:
        E("E_8_2", "缺少 ### 8.2 三档候选日")
    else:
        t82 = tables(b82)
        if not t82:
            E("E_8_2_TABLE", "8.2 缺候选日表")
        else:
            h82 = t82[0][0]
            for k in ("档", "日期", "干支", "脚本", "原文口径", "关键吉神", "关键凶煞", "判"):
                if not any(k in h for h in h82):
                    E("E_8_2_HEAD", f"8.2 表头缺「{k}」列（须按模板：档/日期/干支/建除/黄道（脚本）/建除/黄道（原文口径）/关键吉神/关键凶煞/忌/判）")
            rows82 = t82[0][1:]
            stages = [_plain(r[0]) for r in rows82 if r]
            if len(rows82) < 3:
                E("E_8_2_ROWS", f"8.2 候选日至少 3 档（推荐/备选/忌），实得 {len(rows82)} 行")
            if not any("推荐" in x for x in stages) or not any("备选" in x for x in stages):
                E("E_8_2_STAGE", "8.2 档列须至少含「推荐…」与「备选…」各一行")
            bad_date = []
            i_date = _find_col(h82, "日期")
            for r in rows82:
                if i_date >= 0 and len(r) > i_date and not re.search(r"\d{4}-\d{2}-\d{2}", _clean(r[i_date])):
                    bad_date.append(_clean(r[i_date]))
            if bad_date:
                E("E_8_2_DATE", "8.2 日期列须为 YYYY-MM-DD：" + "、".join(bad_date))
            if all(not e.startswith("[E_8_2") for e in errors):
                P(f"8.2 三档候选日（{len(rows82)} 档，表头/档位/日期齐全）")
    if not b83:
        E("E_8_3", "缺少 ### 8.3 应期")
    else:
        b8_items = [l for l in b83.splitlines() if re.match(r"^\s*-\s+", l) and re.search(r"\d{1,2}-\d{1,2}", l)]
        stats["8.3_items"] = len(b8_items)
        if len(b8_items) < 3:
            E("E_8_3", f"8.3 应期须 3 笺（所选之日各自的应期与验证边界），带日期的条目实得 {len(b8_items)} 条")
        else:
            P(f"8.3 应期三笺（{len(b8_items)} 条）")

    # 18) ⑨ 行动建议
    for sub in ("9.1", "9.2", "9.3", "9.4"):
        if not sub_block(text, sub):
            E("E_9", f"⑨ 行动建议缺小节 ### {sub}")
    b91 = sub_block(text, "9.1")
    t91 = tables(b91)
    if not t91:
        E("E_9_1", "9.1 趋吉缺表格（项/具体做法/依据）")
    else:
        h91 = t91[0][0]
        for k in ("项", "具体做法", "依据"):
            if not any(k in h for h in h91):
                E("E_9_1_HEAD", f"9.1 表头缺「{k}」列")
        if len(t91[0][1:]) < 3:
            W("W_9_1", f"9.1 趋吉仅 {len(t91[0][1:])} 行（金标/实测为 5 行）")
    b92 = sub_block(text, "9.2")
    items92 = [l for l in b92.splitlines() if re.match(r"^\s*(?:-|\d+\.)\s+", l)]
    if len(items92) < 2:
        E("E_9_2", f"9.2 避凶至少 2 条，实得 {len(items92)} 条")
    b93 = sub_block(text, "9.3")
    if b93 and not any(ln.strip() and not ln.startswith("#") for ln in b93.splitlines()[1:]):
        E("E_9_3", "9.3 白话总结缺正文段")
    b94 = sub_block(text, "9.4")
    pairs94 = re.findall(r"(\d{1,2}-\d{1,2})\s*[（(]([^）)]+)[）)]", b94)
    stats["9.4_pairs"] = len(pairs94)
    if len(pairs94) < 2:
        E("E_9_4_PAIRS",
          "9.4 须写明「日期（首选/备选/拟取消）」映射（如 12-17（首选）、12-21（次选）），zr-brief 副标与清单才会对齐")
    if all(not e.startswith("[E_9") for e in errors):
        P(f"⑨ 行动建议（9.1–9.4；9.4 日期映射 {len(pairs94)} 组）")

    # 19) ⑩ 风险边界 + 免责声明
    b10 = block(text, r"^##\s*.*⑩")
    quote10 = [l for l in b10.splitlines() if l.strip().startswith(">")]
    if not quote10:
        E("E_10", "⑩ 风险边界缺末尾 blockquote 免责声明")
    elif not any(("仅供" in l) and ("参考" in l or "研习" in l) for l in quote10):
        E("E_10_QUOTE", "⑩ 免责声明须含「仅供…参考/研习」字样")
    else:
        P("⑩ 风险边界与免责声明")

    # 20) 附录附一–附六
    apps = [("附一", "信号簇"), ("附二", "被否分支"), ("附三", "复核三问"),
            ("附四", "检索留痕"), ("附五", "五率自评"), ("附六", "字段矩阵")]
    miss_app = []
    for a, k in apps:
        if not re.search(r"^##\s*" + a + r"\b.*" + k, text, re.M) and \
                not (re.search(r"^##\s*" + a + r"\b", text, re.M) and k in block(text, r"^##\s*" + a + r"\b")):
            miss_app.append(f"{a}·{k}")
    if miss_app:
        E("E_APP", "附录缺项：" + "、".join(miss_app))
    else:
        P("附一–附六（信号簇/被否分支/复核三问/检索留痕/五率自评/字段矩阵）")

    b_app2 = block(text, r"^##\s*附二\b")
    n_ruo = b_app2.count("若采用")
    if n_ruo < 2:
        E("E_APP2", f"附二被否分支须 ≥2 条且各带「若采用会怎样」，实得 {n_ruo} 处")
    b_app4 = block(text, r"^##\s*附四\b")
    hit_lines = [l for l in b_app4.splitlines() if re.search(r"[✓✗]|未检得|命中", l) and not l.strip().startswith("|---")]
    miss_lines = [l for l in hit_lines if re.search(r"✗|未检得", l)]
    if len(hit_lines) < 3 or not miss_lines:
        E("E_APP4", f"附四检索留痕须 ≥3 条（含 ≥1 条未检得/✗），实得 {len(hit_lines)} 条 / 未命中 {len(miss_lines)} 条")
    b_app6 = block(text, r"^##\s*附六\b")
    t6 = tables(b_app6)
    if not t6:
        E("E_APP6", "附六缺结论×字段矩阵表")
    else:
        rows6 = t6[0][1:]
        bad6 = [i + 1 for i, r in enumerate(rows6) if len([x for x in r if re.search(r"F\d{1,3}", x)]) < 1
                or len(re.findall(r"F\d{1,3}", " ".join(r))) < 2]
        if len(rows6) < 4:
            E("E_APP6_ROWS", f"附六矩阵至少 4 行，实得 {len(rows6)} 行")
        elif bad6:
            E("E_APP6_FIELDS", f"附六矩阵第 {bad6[:5]} 行未列足 ≥2 个 F 字段")
        if rows6:
            third = _find_col(t6[0][0], "采信")
            # 读过未采信列为第 3 列（0 基 2）
            skip_ok = any(len(r) > 2 and re.search(r"F\d{1,3}", r[2]) for r in rows6)
            if not skip_ok:
                W("W_APP6_SKIM", "附六矩阵「读过未采信」列未见 F 编号（fcfv 会要求至少 1 行）")
    if all(not e.startswith("[E_APP") for e in errors):
        P("附录质检（附二 ≥2 被否分支、附四留痕含未检得、附六矩阵字段齐）")

    # 厚度提示（非阻断）
    stats["chars"] = len(text)
    if len(text) < 25000:
        W("W_THICK", f"底稿 {len(text)} 字，低于金标样例（约 35K 字）与实测（约 31–32K 字），建议补厚至 ≥25K")

    return {"ok": not errors, "errors": errors, "warnings": warnings, "passed": passed, "stats": stats}


def check_file(path: str, manifest_path: str | None = None) -> dict:
    text = io.open(path, encoding="utf-8").read()
    man = io.open(manifest_path, encoding="utf-8").read() if manifest_path and os.path.exists(manifest_path) else None
    if manifest_path and man is None:
        rep = check_text(text)
        rep["errors"].insert(0, f"[E_MANIFEST] 找不到骨架文件：{manifest_path}")
        rep["ok"] = False
        return rep
    return check_text(text, man)


def format_report(rep: dict, title: str = "") -> str:
    lines = []
    if title:
        lines.append(f"【择日底稿预检】{title}")
    for p in rep.get("passed", []):
        lines.append(f"  ✓ {p}")
    for e in rep.get("errors", []):
        lines.append(f"  ✗ {e}")
    for w in rep.get("warnings", []):
        lines.append(f"  ⚠ {w}")
    lines.append(
        f"结果：通过 {len(rep.get('passed', []))} 项 / 失败 {len(rep.get('errors', []))} 项 / "
        f"警告 {len(rep.get('warnings', []))} 项 → {'通过' if rep.get('ok') else '未通过'}"
    )
    return "\n".join(lines)
