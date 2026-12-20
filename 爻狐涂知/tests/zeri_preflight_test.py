# -*- coding: utf-8 -*-
"""择日厚解读底稿契约预检回归：金标/模板通过 + 关键坑位可被拦下。"""
import io
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from util import zeri_preflight as zp  # noqa: E402


def read(p):
    return io.open(p, encoding="utf-8").read()


def codes(rep):
    return " ".join(rep["errors"])


def main():
    fails, oks = [], []

    def ck(name, cond, detail=""):
        (oks if cond else fails).append(name + (f" — {detail}" if detail and not cond else ""))

    gold_p = os.path.join(ROOT, "examples", "厚解读", "10_择日_厚解读.md")
    tpl_p = os.path.join(ROOT, "docs", "templates", "择日_厚解读_模板.md")
    ck("模板存在", os.path.exists(tpl_p))
    gold = read(gold_p)

    rep = zp.check_text(gold)
    ck("金标样例预检通过（0 错误 0 警告）", rep["ok"] and not rep["warnings"], str(rep["errors"]) + str(rep["warnings"]))
    ck("金标预检 25 项全过", len(rep["passed"]) == 25, f"passed={len(rep['passed'])}")

    tpl = read(tpl_p) if os.path.exists(tpl_p) else ""
    for key in ["### 1.1", "### 1.2", "### 1.5", "### 1.9", "| 神煞 | 吉凶 | 出自 | 主什么事 | 本日成立否 |",
                "### 5.3", "### 8.1", "### 8.2", "### 9.4", "## 附六", "首选", "置信度"]:
        ck(f"模板含锚点 {key}", key in tpl)

    # 反例：1.1 吉凶行尾注
    bad = re.sub(r"(│ 吉凶 [^\n│]+)│", r"\1（F12–F23）│", gold, count=1)
    rep1 = zp.check_text(bad)
    ck("拦 1.1 吉凶行尾注", not rep1["ok"] and "E_1_1_MARKS_NOTE" in codes(rep1), codes(rep1))

    # 反例：1.2 多写日冲生肖
    i12, j13 = gold.find("### 1.2"), gold.find("### 1.3")
    b12 = gold[i12:j13]
    bad12 = b12.replace("| 二十八宿 |", "| 日冲生肖 | 亥猪 | 属猪避主位 |\n| 二十八宿 |", 1)
    rep12 = zp.check_text(gold[:i12] + bad12 + gold[j13:])
    ck("拦 1.2 日冲生肖/日禄（2+5 格）", not rep12["ok"] and "E_1_2_EXTRA" in codes(rep12), codes(rep12))

    # 反例：1.5 单元格过短 → zr-cal 不触发
    i15, j16 = gold.find("### 1.5"), gold.find("### 1.6")
    b15 = gold[i15:j16]
    short15 = "### 1.5 口径校准（脚本口径 vs 原文口径，必须并列）\n\n| 字段 | 脚本口径（cast.py 输出） | 原文口径（按月建/月支重推） | 差在哪 |\n|---|---|---|---|\n| 月建 | 丑 | 子 | 差 |\n| 建除 | 危 | 成 | 差 |\n| 黄道 | 天牢 | 青龙 | 差 |\n\n- 一：甲\n- 二：乙\n\n"
    rep15 = zp.check_text(gold[:i15] + short15 + gold[j16:])
    ck("拦 1.5 表单元格 ≤34 字（退格盘）", not rep15["ok"] and "E_1_5_WIDE" in codes(rep15), codes(rep15))

    # 反例：1.9 决定+修正 >14
    i19, j2 = gold.find("### 1.9"), gold.find("## ②")
    b19 = gold[i19:j2]
    b19_bad = b19.replace("| 刻度 |", "| 决定 |", 2)
    rep19 = zp.check_text(gold[:i19] + b19_bad + gold[j2:])
    ck("拦 1.9 决定+修正 >14", not rep19["ok"] and "E_1_9_CAP" in codes(rep19), codes(rep19))

    # 反例：1.9 缺骨架字段
    repm = zp.check_text(gold, "| F01 | 日期 |\n| F99 | 不存在的字段 |\n")
    ck("拦 1.9 骨架字段缺失", not repm["ok"] and "E_1_9_SKELETON" in codes(repm), codes(repm))

    # 反例：5.2 缺吉凶列
    i52, j53 = gold.find("### 5.2"), gold.find("### 5.3")
    b52 = gold[i52:j53].replace("| 神煞 | 吉凶 | 出自 | 主什么事 | 本日成立否 |", "| 神煞 | 出自 | 主什么事 | 本日成立否 |")
    lines = []
    for ln in b52.splitlines():
        s = ln.strip()
        if s.startswith("|") and "---" not in s and "神煞 |" not in s:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) == 5:
                cells.pop(1)
                ln = "| " + " | ".join(cells) + " |"
        lines.append(ln)
    rep52 = zp.check_text(gold[:i52] + "\n".join(lines) + "\n\n" + gold[j53:])
    ck("拦 5.2 缺吉凶列", not rep52["ok"] and "E_5_2_HEAD" in codes(rep52), codes(rep52))

    # 反例：5.3 claim 之间缺空行
    i53, j6 = gold.find("### 5.3"), gold.find("## ⑥")
    b53 = gold[i53:j6]
    b53_bad = re.sub(r"\n\n(2\. \*\*)", r"\n\1", b53, count=1)
    rep53 = zp.check_text(gold[:i53] + b53_bad + gold[j6:])
    ck("拦 5.3 claim 间缺空行", not rep53["ok"] and "E_5_3_GAP" in codes(rep53), codes(rep53))

    # 反例：5.3 标题缺置信度
    bad_h = gold[:i53] + gold[i53:j6].replace("claim / evidence / confidence（婚嫁专项）", "结论 / 依据）", 1) + gold[j6:]
    rep53h = zp.check_text(bad_h)
    ck("拦 5.3 标题缺置信度", not rep53h["ok"] and "E_5_3_HEAD" in codes(rep53h), codes(rep53h))

    # 反例：8.1 无 X时（HH:MM–HH:MM）
    i81, j82 = gold.find("### 8.1"), gold.find("### 8.2")
    b81_bad = re.sub(r"[子丑寅卯辰巳午未申酉戌亥]时[（(]\s*\d{2}:\d{2}\s*[–—\-~至]\s*\d{2}:\d{2}[）)]", "辰时", gold[i81:j82])
    rep81 = zp.check_text(gold[:i81] + b81_bad + gold[j82:])
    ck("拦 8.1 无时段芯片", not rep81["ok"] and "E_8_1_CHIPS" in codes(rep81), codes(rep81))

    # 反例：9.4 缺日期映射
    i94, j10 = gold.find("### 9.4"), gold.find("## ⑩")
    b94_bad = re.sub(r"\d{1,2}-\d{1,2}\s*[（(][^）)]+[）)]", "某日", gold[i94:j10])
    rep94 = zp.check_text(gold[:i94] + b94_bad + gold[j10:])
    ck("拦 9.4 缺日期（首选/备选）映射", not rep94["ok"] and "E_9_4_PAIRS" in codes(rep94), codes(rep94))

    # CLI 烟测：金标退出 0；坏稿退出 1
    cli = os.path.join(ROOT, "scripts", "zeri_preflight.py")
    r0 = subprocess.run([sys.executable, cli, gold_p, "--strict"], capture_output=True, text=True, encoding="utf-8")
    ck("CLI 金标退出码 0", r0.returncode == 0, r0.stdout[-200:] + r0.stderr[-200:])
    tmpd = tempfile.mkdtemp(prefix="zpre_")
    bp = os.path.join(tmpd, "bad.md")
    io.open(bp, "w", encoding="utf-8", newline="\n").write(bad)
    r1 = subprocess.run([sys.executable, cli, bp], capture_output=True, text=True, encoding="utf-8")
    ck("CLI 坏稿退出码 1", r1.returncode == 1, r1.stdout[-200:])
    try:
        os.remove(bp)
        os.rmdir(tmpd)
    except Exception:
        pass

    for x in oks:
        print("  ✓", x)
    if fails:
        print("FAILED %d 项：" % len(fails))
        for x in fails:
            print("  -", x)
        return 1
    print("全部通过（%d 项）" % len(oks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
