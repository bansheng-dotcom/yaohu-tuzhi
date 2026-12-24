# -*- coding: utf-8 -*-
"""术法厚解读底稿契约预检（v1.16.34，覆盖 9 术；v1.16.44 增风水共 10 术；择日仍走 zeri_preflight 更细的 25 项）。

用法:
  python scripts/draft_preflight.py <术法> <底稿.md> [--manifest <骨架.md>] [--strict] [--json]
  from util import draft_preflight
  rep = draft_preflight.check_text("六爻", text, manifest_text=None)
  rep = draft_preflight.check_file("六爻", path, manifest_path=None)

模板目录：docs/templates/<术法>_厚解读_模板.md
"""
from __future__ import annotations

import io
import os
import re

try:
    from .md_blocks import (HOUR_ZHI, ALLOWED_DEGREES, BOX_CHARS_FULL as BOX_CHARS,
                            block, sub_block, tables,
                            clean as _clean, plain as _plain, lines as _lines,
                            find_head as _find_head)
except ImportError:  # 作为顶层脚本导入时的回退
    from md_blocks import (HOUR_ZHI, ALLOWED_DEGREES, BOX_CHARS_FULL as BOX_CHARS,
                           block, sub_block, tables,
                           clean as _clean, plain as _plain, lines as _lines,
                           find_head as _find_head)


def h3_blocks(text):
    """返回 [(num_str_or_None, title, raw_block)]，只取 ### 级。"""
    out = []
    parts = re.split(r"(?m)^### ", text)
    for pt in parts[1:]:
        first = pt.splitlines()[0] if pt.splitlines() else ""
        m = re.match(r"(\d+(?:\.\d+)?|[A-Z][^\s]*)\s*(.*)", first)
        num = m.group(1) if m else None
        title = (m.group(2) if m else first).strip()
        out.append((num, title, "### " + pt))
    return out


# —— 10 术契约配置（9 术 + 风水）——
# tier: lifetime（八字/紫微/七政）/ onetime
# n1: 1.x 小节应有 1..n1；n8/n9: 8.x / 9.x 应有 1..n（0 表示无此段）
# appendix_mode: "letter" 时附录按「附录 A–E」（风水现行金标格式）；缺省为「附一–附六」
PROFILES = {
    "六爻": {
        "slug": "liuyao", "example": "01_六爻_厚解读.md", "tier": "onetime", "min_original": 4,
        "n1": 6, "f_sec": 5, "n8": 4, "n9": 0, "five_piece_sec": "分步解读", "require_cengci": False,
        "h2_required": ["排盘", "盘面解读", "原文", "结论摘要", "分步解读", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["六神", "爻位", "本卦"], "rows_eq": 6},
            {"sec": "1.2", "contains": ["项", "值"]},
            {"sec": "1.3", "contains": ["神", "六亲", "爻位"]},
            {"sec": "1.4", "contains": ["爻", "月令旺衰", "综合"]},
            {"sec": "1.6", "text_contains": ["缺项", "降级"]},
        ],
        "gold_lines": 769, "gold_chars": 36848,
    },
    "梅花": {
        "slug": "meihua", "example": "02_梅花_厚解读.md", "tier": "onetime", "min_original": 4,
        "n1": 6, "f_sec": 5, "n8": 3, "n9": 4, "five_piece_sec": "分步解读", "require_cengci": True,
        "h2_required": ["排盘", "体用生克解读", "卦象解读", "原文", "结论摘要", "分步解读", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["项", "卦", "上卦", "下卦"]},
            {"sec": "1.3", "contains": ["项", "值"]},
            {"sec": "1.4", "contains": ["卦位", "卦", "五行", "归属"]},
            {"sec": "1.6", "text_contains": ["缺项", "降级"]},
        ],
        "gold_lines": 700, "gold_chars": 29692,
    },
    "小六壬": {
        "slug": "xiaoliuren", "example": "03_小六壬_厚解读.md", "tier": "onetime", "min_original": 4,
        "n1": 4, "f_sec": 4, "n8": 3, "n9": 4, "five_piece_sec": "分步解读", "require_cengci": True,
        "h2_required": ["排盘", "盘面解读", "原文", "原文解读", "结论摘要", "分步解读", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["步", "起宫", "落宫"], "rows_eq": 3},
            {"sec": "1.3", "contains": ["宫", "五行", "配神", "吉凶"], "rows_eq": 6},
        ],
        "gold_lines": 626, "gold_chars": 30745,
    },
    "大六壬": {
        "slug": "daliuren", "example": "04_大六壬_厚解读.md", "tier": "onetime", "min_original": 4,
        "n1": 6, "f_sec": 6, "n8": 3, "n9": 4, "five_piece_sec": "分步解读", "require_cengci": True,
        "h2_required": ["排盘", "课体解读", "三传解读", "原文", "结论摘要", "分步解读", "确定性标注", "时间节奏", "行动建议", "风险边界", "分歧"],
        "table_specs": [
            {"sec": "1.2", "contains": ["地盘"], "min_cols": 13},
            {"sec": "1.3", "contains": ["课", "上神", "下神", "天将"]},
            {"sec": "1.4", "contains": ["传", "支", "天将", "六亲"], "rows_eq": 3},
            {"sec": "1.5", "contains": ["项", "值"]},
        ],
        "gold_lines": 727, "gold_chars": 38021,
    },
    "奇门": {
        "slug": "qimen", "example": "05_奇门_厚解读.md", "tier": "onetime", "min_original": 4,
        "n1": 4, "f_sec": 4, "n8": 3, "n9": 2, "five_piece_sec": None, "require_cengci": True,
        "h2_required": ["排盘", "盘外格局", "大环境", "值符值使", "竖看用神落宫", "横看生克", "原文", "综合判断", "事态进度", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["宫", "八门", "九星", "八神", "天盘干", "地盘干"], "rows_eq": 9},
            {"sec": "1.3", "contains": ["项", "值"]},
            {"sec": "1.3", "contains": ["路", "取法", "落宫"]},
        ],
        "gold_lines": 839, "gold_chars": 40983,
    },
    "八字": {
        "slug": "bazi", "example": "06_八字_厚解读版.md", "tier": "lifetime", "min_original": 6,
        "n1": 9, "f_sec": 9, "n8": 4, "n9": 4, "five_piece_sec": "专项断事", "require_cengci": True,
        "h2_required": ["排盘", "盘面解读", "原文", "命主概要", "用神体系", "专项断事", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["柱", "干", "支", "十神"], "rows_eq": 4},
            {"sec": "1.3", "contains": ["类别", "神煞", "位置"]},
            {"sec": "1.4", "contains": ["关系", "位置"]},
            {"sec": "1.5", "contains": ["法", "算法", "得分", "结论"]},
            {"sec": "1.6", "contains": ["说", "依据", "成格"]},
            {"sec": "1.7", "contains": ["项", "值"]},
            {"sec": "1.8", "contains": ["大运", "年龄", "起始年"], "rows_eq": 8},
        ],
        "gold_lines": 684, "gold_chars": 26850,
    },
    "紫微斗数": {
        "slug": "ziwei", "alias": "紫微", "example": "07_紫微_厚解读.md", "tier": "lifetime", "min_original": 6,
        "n1": 6, "f_sec": 6, "n8": 5, "n9": 4, "five_piece_sec": "专项断事", "require_cengci": True,
        "h2_required": ["排盘", "盘面解读", "原文", "命主概要", "命局骨架", "专项断事", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["宫位", "干支", "主星"], "rows_eq": 12},
            {"sec": "1.3", "contains": ["四化", "星曜", "落宫"]},
            {"sec": "1.3", "contains": ["禄", "权", "科", "忌"]},
            {"sec": "1.4", "contains": ["格局", "吉凶", "落宫", "成格条件"]},
            {"sec": "1.5", "contains": ["大限", "年龄", "宫位"], "rows_eq": 12},
        ],
        "gold_lines": 840, "gold_chars": 42859,
    },
    "七政四余": {
        "slug": "qizheng", "alias": "七政", "example": "08_七政四余_厚解读.md", "tier": "lifetime", "min_original": 6,
        "n1": 8, "f_sec": 8, "n8": 4, "n9": 4, "five_piece_sec": "专项断事", "require_cengci": True,
        "h2_required": ["排盘", "盘面解读", "原文", "命主概要", "星曜体系", "专项断事", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["星曜", "黄经", "宫位", "庙旺"], "rows_eq": 7},
            {"sec": "1.3", "contains": ["四余", "黄经", "宫位"], "rows_eq": 4},
            {"sec": "1.4", "contains": ["相位", "角度", "吉凶"]},
            {"sec": "1.5", "contains": ["宫位", "地支", "宫内星曜"], "rows_eq": 12},
            {"sec": "1.6", "contains": ["格局", "吉凶", "成立条件"]},
            {"sec": "1.7", "contains": ["大限", "年龄", "宫位"]},
        ],
        "gold_lines": 861, "gold_chars": 43360,
    },
    "金口诀": {
        "slug": "jinkoujue", "example": "09_金口诀_厚解读.md", "tier": "onetime", "min_original": 4,
        "n1": 8, "f_sec": 8, "n8": 4, "n9": 5, "five_piece_sec": "专项断事", "require_cengci": True,
        "h2_required": ["排盘", "盘面解读", "原文", "一眼摘要", "分歧并列", "专项断事", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.2", "contains": ["位", "内容", "五行", "阴阳", "吉凶"], "rows_eq": 4},
            {"sec": "1.3", "contains": ["动", "判定", "本课"]},
            {"sec": "1.4", "contains": ["生克", "主事", "本课"]},
            {"sec": "1.5", "contains": ["位", "阴阳", "说明"], "rows_eq": 4},
            {"sec": "1.6", "contains": ["五行", "状态", "本课"]},
            {"sec": "1.7", "text_contains": ["空亡"]},
        ],
        "gold_lines": 891, "gold_chars": 45050,
    },
    "风水": {
        "slug": "fengshui", "example": "11_风水_厚解读.md", "tier": "onetime", "min_original": 4,
        "n1": 6, "f_sec": 6, "n8": 2, "n9": 3, "five_piece_sec": "专项断事", "require_cengci": True,
        "appendix_mode": "letter", "grade_why_alt": ["差在哪"], "code_sec": "1.2",
        "h2_required": ["排盘", "盘面解读", "原文", "结论摘要", "原文五步法汇总", "专项断事", "确定性标注", "时间节奏", "行动建议", "风险边界"],
        "table_specs": [
            {"sec": "1.1", "contains": ["项", "值", "来源", "校验"]},
            {"sec": "1.3", "contains": ["方位", "游年九星", "吉凶"], "rows_eq": 8},
            {"sec": "1.4", "contains": ["方位", "星名", "五行", "吉凶"], "rows_eq": 9},
            {"sec": "1.5", "contains": ["类", "煞", "方位", "化解"]},
        ],
        "gold_lines": 634, "gold_chars": 29424,
    },
}

ALIASES = {}
for _k, _v in PROFILES.items():
    ALIASES[_k] = _k
    if _v.get("alias"):
        ALIASES[_v["alias"]] = _k

APPENDIX = [("附一", "信号簇"), ("附二", "被否分支"), ("附三", "复核三问"),
            ("附四", "检索留痕"), ("附五", "五率自评"), ("附六", "字段矩阵")]


def profile_of(art):
    raw = art or ""
    flat = re.sub(r"\s+", "", raw)
    # 合婚复用八字排盘，但不是八字厚解读底稿结构（无命主概要/用神体系/大运）；
    # 防止落入「八字」子串匹配而误用八字模板预检（其内容由 fcfv --strict + 骨架对拍 + 形制门守护）。
    if "合婚" in flat or flat.lower() in ("hehun", "bazihehun"):
        return None
    key = ALIASES.get(art) or ALIASES.get(flat)
    if key is None:
        for k in PROFILES:
            if art and (k in art or art in k):
                return PROFILES[k]
    return PROFILES.get(key)


def check_text(art, text, manifest_text=None):
    prof = profile_of(art)
    if prof is None:
        return {"ok": False, "errors": [f"[E_ART] 未登记的术法：{art}"], "warnings": [], "passed": [], "stats": {}}
    errors, warnings, passed = [], [], []
    stats = {}
    text = text or ""

    def E(code, msg):
        errors.append(f"[{code}] {msg}")

    def W(code, msg):
        warnings.append(f"[{code}] {msg}")

    def P(code):
        passed.append(code)

    # 占位符未替换
    if "{{" in text:
        E("E_PLACEHOLDER", "底稿仍含 {{占位符}}，请全部替换为当日盘面事实")

    lines = text.splitlines()
    stats["lines"], stats["chars"] = len(lines), len(text)

    # 标题与头部
    if not lines or not lines[0].lstrip().startswith("# "):
        E("E_HEADER", "缺 H1 标题行（# 术 · 事项——盘面）")
    head = "\n".join(lines[:24])
    if "问事" not in head:
        E("E_HEADER", "头部缺「问事：**…**」引用块")
    if "口径" not in head and "占时" not in head:
        W("W_HEADER", "头部未见「占时/口径」声明（建议补全）")

    # H2 段骨架
    h2s = [ln for ln in lines if ln.startswith("## ")]
    miss_h2 = [k for k in prof["h2_required"] if not any(k in h for h in h2s)]
    if miss_h2:
        E("E_H2", "段骨架缺 H2 段：" + "、".join(miss_h2))
    else:
        P(f"段骨架 H2（{len(prof['h2_required'])} 个槽位齐全）")

    # 1.x 小节齐全 + 1.1 盘图代码块
    n1 = prof["n1"]
    miss1 = [k for k in range(1, n1 + 1) if not sub_block(text, f"1.{k}")]
    if miss1:
        E("E_1X", "1.x 小节缺：" + "、".join(f"1.{k}" for k in miss1))
    else:
        P(f"1.x 盘面小节齐全（1.1–1.{n1}）")
    code_sec = prof.get("code_sec", "1.1")
    b11 = sub_block(text, code_sec)
    if b11:
        mcode = re.search(r"```[^\n]*\n(.*?)```", b11, re.S)
        if not mcode:
            E("E_1_1_CODE", f"{code_sec} 盘图缺 ``` 字符画代码块")
        else:
            body = mcode.group(1)
            boxn = sum(body.count(c) for c in BOX_CHARS)
            if len(body.splitlines()) < 5 or boxn < 6:
                E("E_1_1_CODE", f"{code_sec} 盘图字符画过短或非框线图（{len(body.splitlines())} 行 / 框线符 {boxn}）")
            else:
                P(f"{code_sec} 字符画盘图（{len(body.splitlines())} 行 / 框线符 {boxn}）")

    # 1.x 表格契约
    sec_tables = {}
    for k in range(1, n1 + 1):
        b = sub_block(text, f"1.{k}")
        if b:
            sec_tables[k] = tables(b)
    bad_tabs = []
    for spec in prof.get("table_specs", []):
        sec = spec["sec"]
        k = int(sec.split(".")[1])
        blk = sub_block(text, sec)
        if not blk:
            bad_tabs.append(f"{sec} 小节缺失")
            continue
        if spec.get("text_contains"):
            kws = spec["text_contains"]
            if not any(w in blk for w in kws):
                bad_tabs.append(f"{sec} 正文缺关键词（{'/'.join(kws)}）")
            continue
        tabs = sec_tables.get(k, [])
        ok = False
        for tb in tabs:
            hdr = " ".join(_clean(c) for c in tb[0])
            if all(cw in hdr for cw in spec["contains"]):
                rows = len(tb) - 1
                if "rows_eq" in spec and rows != spec["rows_eq"]:
                    bad_tabs.append(f"{sec}「{spec['contains'][0]}…」表应 {spec['rows_eq']} 行，实得 {rows} 行")
                    ok = None
                    break
                if "min_rows" in spec and rows < spec["min_rows"]:
                    bad_tabs.append(f"{sec}「{spec['contains'][0]}…」表至少 {spec['min_rows']} 行，实得 {rows}")
                    ok = None
                    break
                if "min_cols" in spec and len(tb[0]) < spec["min_cols"]:
                    bad_tabs.append(f"{sec} 表应 ≥{spec['min_cols']} 列（天地盘 12 支），实得 {len(tb[0])}")
                    ok = None
                    break
                ok = True
                break
        if ok is None:
            continue
        if not ok and not any(x.startswith(sec + " ") for x in bad_tabs):
            bad_tabs.append(f"{sec} 缺表：表头须含 {' / '.join(spec['contains'])}")
    if bad_tabs:
        E("E_1X_TABLES", "1.x 强制表缺失/不合格：" + "；".join(bad_tabs))
    else:
        P(f"1.x 强制盘面表（{len(prof.get('table_specs', []))} 签）")

    # F 总表（八列，位于 1.f_sec）
    f_sec = prof["f_sec"]
    fblk = sub_block(text, f"1.{f_sec}")
    ftabs = tables(fblk)
    ftab = None
    need_f = ("编号", "字段", "盘面值", "簇", "通道", "程度", "落段", "说明")
    for tb in ftabs:
        hdr = [_clean(c) for c in tb[0]]
        if all(any(k in h for h in hdr) for k in need_f):
            ftab = tb
            break
    if ftab is None:
        E("E_F_TABLE", f"1.{f_sec} 未找到八列盘面影响总表（编号/字段/盘面值/簇/通道/程度/落段/说明）")
    else:
        rows = ftab[1:]
        ids, fields, degs = [], [], []
        for r in rows:
            if len(r) < 8:
                continue
            ids.append(_plain(r[0]))
            fields.append(_clean(r[1]))
            degs.append(_plain(r[5]))
        stats["F_rows"] = len(ids)
        seq = [f"F{i + 1:02d}" for i in range(len(ids))]
        if ids != seq:
            E("E_F_IDS", f"F 编号须 F01 起连续递增，实得首尾 {ids[:2]}…{ids[-2:]}")
        bad_deg = sorted({d for d in degs if d not in ALLOWED_DEGREES})
        if bad_deg:
            E("E_F_DEG", "F 表出现非法程度：" + "、".join(bad_deg) + "（仅 决定/修正/刻度/取象/不适用/无影响）")
        if manifest_text:
            mf = []
            for ln in manifest_text.splitlines():
                s = ln.strip()
                if s.startswith("|") and s.endswith("|"):
                    cells = [_clean(c) for c in s.strip("|").split("|")]
                    if len(cells) >= 2 and re.fullmatch(r"F\d+", cells[0]):
                        mf.append(cells[1])
            miss_f = [x for x in mf if x and x not in fields]
            if miss_f:
                E("E_F_SKELETON", "F 表缺骨架字段：" + "、".join(miss_f[:8]))
        key = [(f"F{i + 1:02d}", d) for i, d in enumerate(degs) if d in ("决定", "修正")]
        cited = set()
        for ln in text.splitlines():
            if re.search(r"依\s", ln) and "未采信" not in ln:
                cited.update(re.findall(r"F\d{1,3}", ln))
        unc = [fid for fid, _d in key if fid not in cited]
        if unc:
            W("W_F_CITE", "决定/修正级未见「依 F##」引用（fcfv 会拦）：" + "、".join(unc[:8]))
        if all(not e.startswith("[E_F") for e in errors):
            P(f"盘面影响总表（1.{f_sec}，{len(ids)} 行；决定 {degs.count('决定')} / 修正 {degs.count('修正')}）")

    # ② 盘面/解读段：2.x ≥3 且带三段式
    b2s = [b for b in h3_blocks(text) if b[0] and b[0].startswith("2.")]
    # 兼容奇门式 H2 专属段（2.x 在 H2 ②-⑥ 下）
    if len(b2s) < 3:
        if b2s:
            W("W_2X", f"2.x 盘面解读节仅 {len(b2s)} 个（建议 ≥3）")
        else:
            P("2.x 盘面解读（本术采用专属段，不强制 2.x）")
    else:
        bad2 = []
        for num, _t, blk in b2s:
            if not any(l in blk for l in ("术语解读", "白话", "落到你")):
                bad2.append(num)
        if bad2:
            W("W_2X_LABEL", f"2.x 小节缺「术语解读/白话/落到你身上」：{'、'.join(bad2[:5])}")
        else:
            P(f"2.x 盘面解读（{len(b2s)} 节，三段式标签齐）")

    # 原文五步法
    min_orig = prof["min_original"]
    five_blocks = []
    for num, title, blk in h3_blocks(text):
        if "逐句白话" in blk and num and num.split(".")[0] in ("3", "4", "7"):
            five_blocks.append((num, title, blk))
    stats["five_step"] = len(five_blocks)
    if len(five_blocks) < min_orig:
        E("E_ORIG", f"原文五步条数 {len(five_blocks)} < 下限 {min_orig}（{'终身命理 ≥6 / 一事一占 ≥4'}，见 docs/解读层标准.md）")
    else:
        bad5 = []
        need_landing = art not in ("八字",)  # 八字金标原文五步为 原文/逐句/套盘/反例（无单列「落到你」）
        for num, title, blk in five_blocks:
            ttl = (num or "") + " " + title[:14]
            if ">" not in blk and "原文" not in blk and "「" not in blk:
                bad5.append(ttl + " 缺原文引用（> 「…」）")
            if "套到" not in blk:
                bad5.append(ttl + " 缺「套到本盘/本卦/本课」")
            if need_landing and "落到你" not in blk:
                bad5.append(ttl + " 缺「落到你身上」")
            if "算我错" not in blk and "反例" not in blk:
                bad5.append(ttl + " 缺「什么时候算我错/反例」")
        if bad5:
            E("E_ORIG_FIELDS", "原文五步缺项：" + "；".join(bad5[:6]))
        else:
            P(f"原文五步法（{len(five_blocks)} 条 ≥{min_orig}，五要素齐全）")
    if "逐句白话" not in text:
        E("E_ORIG_NONE", "全文未见「逐句白话」——原文五步法缺失")

    # 五件套（分步解读 / 专项断事）
    sec_fp = prof.get("five_piece_sec")
    if sec_fp:
        bfp = block(text, r"^##\s+[^\n]*" + re.escape(sec_fp))
        if not bfp:
            E("E_FIVEPIECE", f"缺「{sec_fp}」大段（每维五件套：结论/依据/术语解读/落到你/反例）")
        else:
            miss_fp = [k for k in ("术语解读", "反例", "依据") if k not in bfp]
            if not any(k in bfp for k in ("结论", "结论：")):
                miss_fp.append("结论")
            if "落到你" not in bfp:
                miss_fp.append("落到你")
            if miss_fp:
                W("W_FIVEPIECE", f"{sec_fp} 段五件套标签缺：{'、'.join(miss_fp)}")
            else:
                P(f"{sec_fp}（每维五件套标签齐）")
    n_terms = text.count("术语解读")
    n_land = len(re.findall(r"落到你", text))
    n_cnt = len(re.findall(r"反例|什么时候算我错", text))
    stats.update({"术语解读": n_terms, "落到你": n_land, "反例/算我错": n_cnt})
    if n_terms < 4 or n_land < 4 or n_cnt < 4:
        W("W_THICK_LABELS", f"解读层厚度标签偏少：术语解读 {n_terms} / 落到你 {n_land} / 反例+算我错 {n_cnt}（均建议 ≥4）")

    # 评级 + 层次精讲
    if "七级评级" not in text and "评级" not in text:
        E("E_GRADE", "缺「七级评级」（上上/上吉/中上/中平/中下/下平/下下）")
    else:
        if prof.get("require_cengci") and "层次精讲" not in text:
            E("E_GRADE_LAYER", "缺「层次精讲」（逐项打分 + 为什么不是上一档/下一档）")
        elif "层次精讲" in text:
            alt_why = any(k in text for k in prof.get("grade_why_alt", []))
            if "为什么不是" not in text and not alt_why:
                W("W_GRADE_WHY", "层次精讲未见「为什么不是…」（上一档/下一档比较）")
            P("七级评级 + 层次精讲")
        else:
            P("七级评级")

    # 分歧并列
    if ("分歧" not in text) or ("本报告取" not in text):
        E("E_DIVERGE", "分歧并列不足：需含「分歧」与「本报告取…」（各判什么 / 取谁 / 另一说留作什么）")
    else:
        if "另一说" not in text and "留作" not in text:
            W("W_DIVERGE", "分歧段未见「另一说留作什么」（严禁取一个不提另一个）")
        else:
            P("分歧并列（分歧 + 本报告取 + 另一说/留作）")

    # 确定性标注
    m_ok = bool(re.search(r"✅|确定", text))
    m_warn = bool(re.search(r"⚠️|不确定", text))
    m_x = bool(re.search(r"❌|矛盾", text))
    if not (m_ok and m_warn and m_x):
        E("E_CERT", "确定性标注须三类齐（✅确定 / ⚠️不确定 / ❌矛盾）")
    else:
        P("确定性标注（确定 / 不确定 / 矛盾 三类）")

    # 8.x / 9.x 小节
    nums8 = sorted({int(m.group(1)) for ln in lines for m in [re.match(r"^### 8\.(\d+)", ln)] if m})
    nums9 = sorted({int(m.group(1)) for ln in lines for m in [re.match(r"^### 9\.(\d+)", ln)] if m})
    if prof["n8"]:
        miss8 = [k for k in range(1, prof["n8"] + 1) if k not in nums8]
        if miss8:
            E("E_8X", "时间节奏 8.x 缺：" + "、".join(f"8.{k}" for k in miss8))
    if prof["n9"]:
        miss9 = [k for k in range(1, prof["n9"] + 1) if k not in nums9]
        if miss9:
            E("E_9X", "行动建议 9.x 缺：" + "、".join(f"9.{k}" for k in miss9))
    if 8 not in [k for k in []] and (prof["n8"] or prof["n9"]):
        if not any(e.startswith("[E_8X") or e.startswith("[E_9X") for e in errors):
            P(f"时间/行动小节（8.1–8.{prof['n8']}、9.1–9.{prof['n9']}）")

    # 附录
    if prof.get("appendix_mode") == "letter":
        # 风水现行金标格式：附录 A 盘面分歧 / B 字段矩阵 / C 检索留痕 / D 被否分支 / E 五率自评
        letter_apps = [("A", "分歧"), ("B", "字段矩阵"), ("C", "检索留痕"), ("D", "被否分支"), ("E", "五率自评")]
        miss_app = []
        for a, kw in letter_apps:
            pat = r"^##\s*附录\s*" + a + r"\b"
            if not re.search(pat, text, re.M):
                miss_app.append(f"附录 {a}·{kw}")
            elif kw not in block(text, pat):
                miss_app.append(f"附录 {a}·{kw}")
        if miss_app:
            E("E_APP", "附录缺项：" + "、".join(miss_app))
        else:
            P("附录 A–E（盘面分歧/字段矩阵/检索留痕/被否分支/五率自评）")
        b2 = block(text, r"^##\s*附录\s*D\b")
        if b2.count("若采用") < 2:
            E("E_APP2", f"附录 D 被否分支须 ≥2 条含「若采用会怎样」，实得 {b2.count('若采用')} 处")
        b4 = block(text, r"^##\s*附录\s*C\b")
        table_lines = [l for l in b4.splitlines() if l.strip().startswith("|") and not re.fullmatch(r"[\s|:\-]+", l)]
        hits = [l for l in table_lines if re.search(r"[✓✗✅❌]|未检得|命中", l) and "检索方式" not in l and "---" not in l]
        missl = [l for l in hits if re.search(r"✗|未检得", l)]
        if len(hits) < 3 or not missl:
            E("E_APP4", f"附录 C 检索留痕须 ≥3 条且含 ≥1 条未检得，实得 {len(hits)} 条 / 未检得 {len(missl)} 条")
        b6 = block(text, r"^##\s*附录\s*B\b")
        t6 = tables(b6)
        if not t6:
            E("E_APP6", "附录 B 缺结论×字段矩阵表")
        else:
            r6 = t6[0][1:]
            if len(r6) < 4:
                E("E_APP6_ROWS", f"附录 B 矩阵至少 4 行，实得 {len(r6)} 行")
            elif any(len(re.findall(r"F\d{1,3}", " ".join(r))) < 2 for r in r6):
                E("E_APP6_FIELDS", "附录 B 矩阵每行须列 ≥2 个 F 字段")
    else:
        miss_app = []
        for a, kw in APPENDIX:
            if not re.search(r"^##\s*" + a + r"\b", text, re.M):
                miss_app.append(f"{a}·{kw}")
            elif kw not in block(text, r"^##\s*" + a + r"\b"):
                miss_app.append(f"{a}·{kw}")
        if miss_app:
            E("E_APP", "附录缺项：" + "、".join(miss_app))
        else:
            P("附一–附六（信号簇/被否分支/复核三问/检索留痕/五率自评/字段矩阵）")
        b2 = block(text, r"^##\s*附二\b")
        if b2.count("若采用") < 2:
            E("E_APP2", f"附二被否分支须 ≥2 条含「若采用会怎样」，实得 {b2.count('若采用')} 处")
        b4 = block(text, r"^##\s*附四\b")
        hits = [l for l in b4.splitlines() if re.search(r"[✓✗]|未检得", l) and "---" not in l]
        missl = [l for l in hits if re.search(r"✗|未检得", l)]
        if len(hits) < 3 or not missl:
            E("E_APP4", f"附四检索留痕须 ≥3 条且含 ≥1 条未检得，实得 {len(hits)} 条 / 未检得 {len(missl)} 条")
        b6 = block(text, r"^##\s*附六\b")
        t6 = tables(b6)
        if not t6:
            E("E_APP6", "附六缺结论×字段矩阵表")
        else:
            r6 = t6[0][1:]
            if len(r6) < 4:
                E("E_APP6_ROWS", f"附六矩阵至少 4 行，实得 {len(r6)} 行")
            elif any(len(re.findall(r"F\d{1,3}", " ".join(r))) < 2 for r in r6):
                E("E_APP6_FIELDS", "附六矩阵每行须列 ≥2 个 F 字段")
    if all(not e.startswith("[E_APP") for e in errors):
        P("附录质检（被否分支 ≥2、检索留痕含未检得、字段矩阵行字段齐）")

    # 厚度
    tier_min_lines = 500 if prof["tier"] == "lifetime" else 300
    if len(lines) < tier_min_lines:
        W("W_LINES", f"底稿 {len(lines)} 行 < 参考量级 {tier_min_lines} 行（docs/解读层标准.md；金标 {prof['gold_lines']} 行）")
    if len(text) < prof["gold_chars"] * 0.45:
        W("W_CHARS", f"底稿 {len(text)} 字 < 金标 {prof['gold_chars']} 字的 45%，偏薄")

    # 金标最低产出标准（v1.18.0，用户定稿）：金标即最低线——底稿行数/字数/原文五步条数不得低于对应金标厚解读底稿
    try:
        from . import gold_minimum as _gm
    except Exception:  # pragma: no cover
        try:
            from util import gold_minimum as _gm  # type: ignore
        except Exception:
            _gm = None
    gb = _gm.draft_baseline(prof.get("example", "")) if _gm is not None else {}
    if gb:
        low = []
        if len(lines) < gb["lines"]:
            low.append(f"行数 {len(lines)} < 金标 {gb['lines']}")
        if len(text) < gb["chars"]:
            low.append(f"字数 {len(text)} < 金标 {gb['chars']}")
        if stats.get("five_step", 0) < gb["five_step"]:
            low.append(f"原文五步 {stats.get('five_step', 0)} 条 < 金标 {gb['five_step']} 条")
        if low:
            E("E_GOLD_MIN", "未达金标最低产出标准（金标 %s 即最低线：%s）" % (gb["file"], "；".join(low)))
        else:
            P(f"金标最低产出标准（≥ {gb['file']} 行数/字数/原文五步）")

    return {"ok": not errors, "errors": errors, "warnings": warnings, "passed": passed, "stats": stats}


def check_file(art, path, manifest_path=None):
    text = io.open(path, encoding="utf-8").read()
    man = io.open(manifest_path, encoding="utf-8").read() if manifest_path and os.path.exists(manifest_path) else None
    if manifest_path and man is None:
        rep = check_text(art, text)
        rep["errors"].insert(0, f"[E_MANIFEST] 找不到骨架文件：{manifest_path}")
        rep["ok"] = False
        return rep
    return check_text(art, text, man)


def format_report(rep, title=""):
    out = []
    if title:
        out.append(f"【{title} 底稿预检】")
    for p in rep.get("passed", []):
        out.append(f"  ✓ {p}")
    for e in rep.get("errors", []):
        out.append(f"  ✗ {e}")
    for w in rep.get("warnings", []):
        out.append(f"  ⚠ {w}")
    out.append(f"结果：通过 {len(rep.get('passed', []))} 项 / 失败 {len(rep.get('errors', []))} 项 / "
               f"警告 {len(rep.get('warnings', []))} 项 → {'通过' if rep.get('ok') else '未通过'}")
    return "\n".join(out)
