# -*- coding: utf-8 -*-
"""盘面清单产线验收：骨架能生成、八列齐、图存在且不超宽、对拍无漏行。

用法：
    python tests/pan_manifest_test.py

校验七项：
    1 行数        六爻/奇门骨架 ≥30 行（字段组不到位即失败）
    2 编号        F01…Fn 连续、无重号
    3 八列        每条总表行都能切成 8 列，盘面值非空
    4 通道/程度   只能是「待判」或合法档位（不许出现别的写法）
    5 盘图        存在字符画框线，且每行显示宽度 ≤64（v4 §4）
    6 附录        五件齐全（簇表/被否分支/复核三问/检索留痕/五率）
    7 对拍        骨架 ↔ 两份样例总表 0 漏行；且骨架本身**不能**通过五率验收

最后一条是刻意的：骨架把通道/程度留白，若它也能过验收，说明校验器漏了口子。
"""
import os
import re
import subprocess
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "scripts", "libs")
sys.path.insert(0, LIB)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from util import pan_manifest  # noqa: E402

DEGREES = ("决定", "修正", "刻度", "取象", "无影响", "不适用")
CHANNELS = ("①", "②", "③", "④", "⑤", "⑥")
MOMENT = "2026-12-12 10:00"
ART_CHARS = "━│┌┐└┘├┤┬┴┼─→●○×"

# docs 作为单一事实源：各术法 md 的「盘式与字段全表」下 `### 骨架字段契约` 表
# 列出必须出现在 pan_manifest 生成骨架里的字段/取值标记；docs 升级而骨架没跟上会直接红。
DOC_FILE = {
    "六爻": "六爻纳甲.md", "奇门": "奇门遁甲.md", "小六壬": "小六壬.md",
    "八字": "八字命理.md", "紫微": "紫微斗数.md", "梅花": "梅花易数.md",
    "大六壬": "大六壬.md", "择日": "择日.md", "七政四余": "七政四余.md",
    "金口诀": "金口诀.md", "风水": "风水堪舆.md",
}
# 条件行：本盘无触发时骨架不出该行（如六爻无日冲/无反吟伏吟），不强制出现在本次骨架
CONDITIONAL_DOC_FIELDS = {"六爻": {"日冲旺衰", "反吟伏吟"}}


def doc_contract(name):
    """读 docs/<术>.md 的「骨架字段契约」表 → ([必须字段], [正表一致性错误])。"""
    fn = DOC_FILE.get(name)
    if not fn:
        return [], []
    path = os.path.join(ROOT, "docs", fn)
    if not os.path.isfile(path):
        return [], ["%s：找不到分册文档 %s" % (name, fn)]
    text = open(path, encoding="utf-8").read()
    errs = []
    # 盘式与字段全表正文（不含契约表本身）
    m = re.search(r"^## 盘式与字段全表\s*$(.*?)(?=^## )", text, re.M | re.S)
    main_sec = (m.group(1) if m else "").split("### 骨架字段契约")[0]
    if not main_sec:
        errs.append("%s：docs 缺「盘式与字段全表」正表" % name)
    i = text.find("### 骨架字段契约")
    if i < 0:
        errs.append("%s：docs 缺「骨架字段契约」表（单一事实源）" % name)
        return [], errs
    toks = []
    for line in text[i:].splitlines()[1:]:
        s = line.strip()
        if not s.startswith("|"):
            if toks:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells or cells[0].startswith("---") or cells[0].startswith("骨架"):
            continue
        first = cells[0].replace("*", "").strip()
        for t in re.split(r"[、/／]", first):
            t = t.strip()
            if t and t not in toks:
                toks.append(t)
    for t in toks:
        if t not in main_sec:
            errs.append("%s：契约字段「%s」未回写进 docs「盘式与字段全表」正表" % (name, t))
    return toks, errs


def _w(s):
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in s)


def capture(argv):
    """跑一遍术法，取回 JSON 盘面；输出里没有 JSON 则返回 None。"""
    p = subprocess.run([sys.executable, "cast.py"] + argv,
                       cwd=os.path.join(ROOT, "scripts"),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return pan_manifest.extract_pan(p.stdout)


def table_rows(doc):
    """骨架里的总表行（以 | F01 | 开头）。"""
    out = []
    for line in doc.splitlines():
        s = line.strip()
        if s.startswith("|") and s.strip("|").strip().startswith("F"):
            out.append([c.strip() for c in s.strip("|").split("|")])
    return out


def art_lines(doc):
    """取 ```text 围栏内的行（盘图）。"""
    out, inside = [], False
    for line in doc.splitlines():
        if line.strip().startswith("```text"):
            inside = True
            continue
        if inside and line.strip().startswith("```"):
            break
        if inside:
            out.append(line)
    return out


def check_case(name, argv, min_rows):
    problems = []
    pan = capture(argv)
    if not pan:
        return ["%s：拿不到盘面 JSON" % name], 0
    doc = pan_manifest.build(name, pan, question="求财", moment=MOMENT)
    rows = table_rows(doc)
    if len(rows) < min_rows:
        problems.append("%s：骨架仅 %d 行（< %d）" % (name, len(rows), min_rows))
    # docs 单一事实源对拍：契约字段必须出现在骨架（docs 升级而骨架未同步即失败）
    toks, doc_errs = doc_contract(name)
    problems += doc_errs
    cond = CONDITIONAL_DOC_FIELDS.get(name, set())
    miss_kw = [t for t in toks if t not in doc and t not in cond]
    if miss_kw:
        problems.append("%s：骨架缺少 docs 契约字段 %s" % (name, "、".join(miss_kw)))
    if name == "奇门":
        ang = [ln for ln in doc.splitlines() if ln.startswith("| F") and "| 暗干 |" in ln]
        if not ang or "缺参数" in ang[0]:
            problems.append("奇门：暗干仍标缺参数（pan JSON 已有暗干九宫值）")
        star = [ln for ln in doc.splitlines() if ln.startswith("| F") and "星（九宫）" in ln]
        if not star or "芮·禽" not in star[0]:
            problems.append("奇门：九星（九宫）未用九星还原（应含「芮·禽」）")
    ids = [r[0] for r in rows]
    if ids != ["F%02d" % i for i in range(1, len(ids) + 1)]:
        problems.append("%s：编号不连续或重号" % name)
    for r in rows:
        if len(r) != 8:
            problems.append("%s：%s 不是八列（%d 列）" % (name, r[0], len(r)))
            continue
        if not r[2].strip():
            problems.append("%s：%s 盘面值为空" % (name, r[0]))
        if r[4] not in CHANNELS + ("无", "待判"):
            problems.append("%s：%s 通道「%s」不合规" % (name, r[0], r[4]))
        if r[5] not in DEGREES + ("待判",):
            problems.append("%s：%s 程度「%s」不合规" % (name, r[0], r[5]))
    art = art_lines(doc)
    if not art:
        problems.append("%s：没有盘图" % name)
    else:
        over = [ln for ln in art if _w(ln) > 64]
        if over:
            problems.append("%s：盘图有 %d 行超出 64 列（首行宽 %d）" % (
                name, len(over), _w(over[0])))
        if not any(any(c in ln for c in ART_CHARS) for ln in art):
            problems.append("%s：盘图没有框线/爻画字符" % name)
    for key in ("附一", "附二", "附三", "附四", "附五"):
        if key not in doc:
            problems.append("%s：附录缺 %s" % (name, key))
    return problems, len(rows)


def check_samples():
    """骨架 ↔ 两份样例总表对拍，要求 0 漏行。"""
    from fcfv_test import compare_manifest

    here = os.path.join(ROOT, "examples")
    pairs = (
        ("六爻_FCFV样例.md", ["liuyao", "求财", "--json", "--time", MOMENT]),
        ("奇门_FCFV样例.md", ["qimen", "--json", "--time", MOMENT]),
    )
    problems = []
    for fname, argv in pairs:
        path = os.path.join(here, fname)
        if not os.path.isfile(path):
            print("  · 跳过 %s（未找到 %s）" % (fname, path))
            continue
        pan = capture(argv)
        if not pan:
            problems.append("%s：拿不到盘面 JSON" % fname)
            continue
        shufa = "六爻" if fname.startswith("六爻") else "奇门"
        doc = pan_manifest.build(shufa, pan, question="求财", moment=MOMENT)
        miss, extra = compare_manifest(open(path, encoding="utf-8").read(), doc)
        # 样本为 v1.14 冻结旧稿（只读），不含下午升级新增的「日冲旺衰／反吟伏吟」行；
        # 骨架保留升级字段，对拍时不把旧稿缺这两行算作漏行。
        miss = [m for m in miss if m not in ("日冲旺衰", "反吟伏吟")]
        if miss:
            problems.append("%s：漏行 %s" % (fname, "、".join(miss)))
        else:
            print("  · %s：对拍 0 漏行（样例另有 %d 行增补）" % (fname, len(extra)))
    return problems


def check_meihua_art_and_compare():
    """梅花骨架盘图必须是可被结构化解析的五卦方框图；样板总表 ↔ 骨架对拍 0 漏行。"""
    from util import report_adapter
    from fcfv_test import compare_manifest

    problems = []
    pan = capture(["meihua-time", "--json", "--time", MOMENT])
    if not pan:
        return ["梅花：拿不到盘面 JSON"]
    doc = pan_manifest.build("梅花", pan, question="求财", moment=MOMENT)
    art = "\n".join(art_lines(doc))
    blk = report_adapter._art_block(art, "梅花")
    if not blk or blk.get("kind") != "gua" or len(blk.get("cells") or []) < 5:
        problems.append("梅花：骨架盘图不能被解析成五卦方框图（应出 kind=gua、5 张卦卡）")
    else:
        print("  · 梅花骨架盘图：结构化解析出 5 张卦卡（pan-card/meihua-pan 可渲染）")
    sample = os.path.join(ROOT, "examples", "厚解读", "02_梅花_厚解读.md")
    if os.path.isfile(sample):
        miss, extra = compare_manifest(open(sample, encoding="utf-8").read(), doc)
        if miss:
            problems.append("梅花样板：对拍漏行 %s" % "、".join(miss))
        else:
            print("  · 02_梅花_厚解读.md：对拍 0 漏行（样板另有 %d 行增补）" % len(extra))
    # 正式 gate 必须强制骨架对拍：找不到骨架时不得静默放行
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp(prefix="yaohu_sk_")
    old = os.environ.get("YAOHU_WORKPLACE")
    os.environ["YAOHU_WORKPLACE"] = tmp
    try:
        man, why = report_adapter._resolve_skeleton("梅花", os.path.join(tmp, "draft.md"))
        if man is not None:
            problems.append("骨架对拍门禁：没有骨架时竟返回了 %s" % man)
        elif "未找到" not in (why or ""):
            problems.append("骨架对拍门禁：缺骨架提示不明确（%s）" % (why or ""))
        else:
            print("  · 骨架对拍门禁：缺骨架时明确拒绝（不静默跳过）")
    finally:
        if old is None:
            os.environ.pop("YAOHU_WORKPLACE", None)
        else:
            os.environ["YAOHU_WORKPLACE"] = old
        shutil.rmtree(tmp, ignore_errors=True)
    return problems


def check_hehun_art_and_legacy():
    """合婚骨架 1.1 必须是可被解析的两列纵排；旧四列横排由解析器兜底转置。"""
    from util import report_adapter

    problems = []
    pan = capture(["hehun", "2001", "9", "22", "2004", "2", "23", "4", "2", "--json"])
    if not pan:
        return ["合婚：拿不到盘面 JSON"]
    doc = pan_manifest.build("合婚", pan, question="合婚", moment=MOMENT)
    art = "\n".join(art_lines(doc))
    blk = report_adapter._art_block(art, "合婚")
    rows = (blk or {}).get("rows") or []
    if not blk or blk.get("kind") != "compare":
        problems.append("合婚：骨架 1.1 未被解析成两造对照（kind 应为 compare）")
    elif (blk.get("head") != ["", "男", "女"] or len(rows) != 10
          or rows[0][:3] != ["年", "辛巳", "甲申"]
          or rows[3][:3] != ["时", "甲寅", "辛丑"]
          or rows[4][:3] != ["日主", "戊土 弱30", "壬水 弱44"]
          or rows[7][0] != "生肖 +3"
          or rows[9][0] != "合计 7 分 → 中婚(吉)"):
        problems.append("合婚：骨架 1.1 解析结构不符（应为 4 柱 + 3 对看 + 2 行六维 + 合计，共 10 行）")
    else:
        print("  · 合婚骨架 1.1：两列纵排解析为 4 柱 + 3 行对看 + 2 行六维 + 合计（10 行）")

    legacy = "\n".join((
        "┌──────────────┬──────────────┬──────────────┬──────────────┐",
        "│ 年柱         │ 月柱         │ 日柱         │ 时柱         │",
        "├──────────────┼──────────────┼──────────────┼──────────────┤",
        "│ 男 辛巳      │ 男 丁酉      │ 男 戊子      │ 男 甲寅      │",
        "│ 女 甲申      │ 女 丙寅      │ 女 壬申      │ 女 辛丑      │",
        "└──────────────┴──────────────┴──────────────┴──────────────┘",
    ))
    blk2 = report_adapter._art_block(legacy, "合婚")
    rows2 = (blk2 or {}).get("rows") or []
    if (not blk2 or blk2.get("kind") != "compare" or len(rows2) != 4
            or rows2[0][:3] != ["年", "辛巳", "甲申"]
            or rows2[3][:3] != ["时", "甲寅", "辛丑"]):
        problems.append("合婚：旧四列横排骨架未被兜底转置为四柱两列纵排")
    else:
        print("  · 合婚旧四列横排：兜底转置为年/月/日/时四柱（不再误读成两对）")

    # 生时未给：骨架时柱标「假」，不冒充实排
    pan2 = capture(["hehun", "1990", "5", "15", "1992", "8", "20", "--json"])
    art2 = pan_manifest.render_art("八字合婚", pan2, {}) if pan2 else ""
    if not pan2 or "（假）" not in art2 or "符号：假" not in art2:
        problems.append("合婚：生时未给时骨架未把时柱标「假」或未写假定符号")
    else:
        print("  · 合婚生时未给：骨架时柱标「假」并写明按午时假定")
    return problems


def check_skeleton_fails():
    """骨架必须过不了五率验收——否则「待判」就能冒充已完成。"""
    tmp = os.path.join(os.environ.get("TEMP", "."), "_pan_manifest_check.md")
    pan = capture(["liuyao", "求财", "--json", "--time", MOMENT])
    if not pan:
        return ["拿不到六爻盘面 JSON"]
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(pan_manifest.build("六爻", pan, question="求财", moment=MOMENT))
    p = subprocess.run([sys.executable, os.path.join("tests", "fcfv_test.py"), tmp],
                       cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode == 0:
        return ["骨架未经人工判就能通过五率验收（校验器漏了口子）"]
    print("  · 骨架如实被判不合格（符合预期）")
    return []


def main():
    cases = (
        ("六爻", ["liuyao", "求财", "--json", "--time", MOMENT], 30),
        ("奇门", ["qimen", "--json", "--time", MOMENT], 30),
        ("小六壬", ["xiaoliuren", "--json", "--time", MOMENT], 12),
        ("八字", ["bazi", "1990", "5", "15", "14", "0", "0", "1", "--json"], 25),
        ("紫微", ["zhiwei", "1990", "5", "15", "14", "1", "--json"], 40),
        ("梅花", ["meihua-time", "--json", "--time", MOMENT], 16),
        ("大六壬", ["liuren", "--json", "--time", MOMENT], 20),
        ("择日", ["zeri", "婚嫁", "--json", "--time", MOMENT], 20),
        ("七政四余", ["qizheng", "--json", "--time", MOMENT], 30),
        ("金口诀", ["jinkoujue", "--json", "--time", MOMENT], 22),
        ("投资占验", ["touzi", "600519", "--seed", "1", "--json"], 55),
        ("风水", ["fengshui", "1990", "坐北朝南", "男", "--json"], 40),
        ("太乙", ["taiyi", "--json", "--time", MOMENT], 140),
        ("合婚", ["hehun", "2001", "9", "22", "2004", "2", "23", "4", "2", "--json"], 20),
    )
    problems, total = [], {}
    for name, argv, min_rows in cases:
        errs, n = check_case(name, argv, min_rows)
        problems += errs
        total[name] = n

    print("[盘面清单产线] 骨架行数：" + "　".join("%s %d 行" % (k, v) for k, v in total.items()))
    problems += check_samples()
    problems += check_meihua_art_and_compare()
    problems += check_hehun_art_and_legacy()
    problems += check_skeleton_fails()

    if problems:
        print("\n结果：不合格（%d 项）" % len(problems))
        for p in problems:
            print("  ✗ " + p)
        return 1
    print("\n结果：通过（行数/编号/八列/档位/盘图/附录/对拍）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
