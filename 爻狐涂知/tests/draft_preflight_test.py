# -*- coding: utf-8 -*-
"""十术底稿契约预检回归：10 份金标全过 + 10 份模板锚点 + 关键坑位拦截 + CLI 退出码。"""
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

from util import draft_preflight as dp  # noqa: E402

CASES = [
    ("六爻", "六爻", "01_六爻_厚解读.md", "liuyao"),
    ("梅花", "梅花", "02_梅花_厚解读.md", "meihua"),
    ("小六壬", "小六壬", "03_小六壬_厚解读.md", "xiaoliuren"),
    ("大六壬", "大六壬", "04_大六壬_厚解读.md", "liuren"),
    ("奇门", "奇门", "05_奇门_厚解读.md", "qimen"),
    ("八字", "八字", "06_八字_厚解读版.md", "bazi"),
    ("紫微斗数", "紫微", "07_紫微_厚解读.md", "ziwei"),
    ("七政四余", "七政", "08_七政四余_厚解读.md", "qizheng"),
    ("金口诀", "金口诀", "09_金口诀_厚解读.md", "jinkoujue"),
    ("风水", "风水", "11_风水_厚解读.md", "fengshui"),
]


def read(p):
    return io.open(p, encoding="utf-8").read()


def codes(rep):
    return " ".join(rep["errors"])


def mutate_remove_row(text, sec, header_kw, count=1):
    """在 ### sec 小节里，找到含 header_kw 的表，删掉末尾 count 行数据行。"""
    i = text.find("### " + sec)
    if i < 0:
        return text
    j = text.find("\n### ", i + 5)
    k = text.find("\n## ", i + 5)
    ends = [x for x in (j, k, len(text)) if x > 0]
    end = min(ends)
    lines = text[i:end].splitlines()
    hi = None
    for n, ln in enumerate(lines):
        if ln.strip().startswith("|") and header_kw in ln:
            hi = n
            break
    if hi is None:
        return text
    rows = []
    n = hi + 2
    while n < len(lines) and lines[n].strip().startswith("|"):
        rows.append(n)
        n += 1
    for r in reversed(rows[-count:]):
        lines.pop(r)
    return text[:i] + "\n".join(lines) + text[end:]


def main():
    fails, oks = [], []

    def ck(name, cond, detail=""):
        (oks if cond else fails).append(name + (f" — {detail}" if detail and not cond else ""))

    gold_texts = {}
    for art, short, fn, cmd in CASES:
        p = os.path.join(ROOT, "examples", "厚解读", fn)
        gold = read(p)
        gold_texts[art] = gold
        rep = dp.check_text(art, gold)
        ck(f"金标通过 {art}", rep["ok"] and not rep["errors"], str(rep["errors"]))
        # 别名 via profile
        ck(f"别名识别 {short}", dp.profile_of(short) is dp.profile_of(art))
        # 模板存在与锚点
        tp = os.path.join(ROOT, "docs", "templates", f"{short}_厚解读_模板.md")
        ck(f"模板存在 {short}", os.path.exists(tp))
        if os.path.exists(tp):
            tpl = read(tp)
            ck(f"模板头部占位 {short}", "{{事项}}" in tpl and "问事" in tpl and "{{原文" in tpl)
            code_sec = dp.PROFILES[art].get("code_sec", "1.1")
            ck(f"模板 {code_sec} 字符画 {short}", f"### {code_sec}" in tpl and "```text" in tpl)
            ck(f"模板八列总表表头 {short}", "| 编号 | 字段 | 盘面值 | 簇 | 通道 | 程度 | 落段 | 说明 |" in tpl)
            miss_h2 = [k for k in dp.PROFILES[art]["h2_required"] if k not in tpl]
            ck(f"模板 H2 槽位齐 {short}", not miss_h2, "、".join(miss_h2))
            miss_1x = [k for k in range(1, dp.PROFILES[art]["n1"] + 1) if f"### 1.{k}" not in tpl]
            ck(f"模板 1.x 齐 {short}", not miss_1x, str(miss_1x))
            ck(f"模板预检命令 {short}", f"draft_preflight.py {art}" in tpl)
            if dp.PROFILES[art].get("appendix_mode") == "letter":
                ck(f"模板附录 A–E {short}", "## 附录 A" in tpl and "## 附录 E" in tpl)
            else:
                ck(f"模板附六 {short}", "## 附六" in tpl and "## 附一" in tpl)

    # ——— 反例拦截 ———
    gold = gold_texts["六爻"]
    # 1) 占位符未替换
    r = dp.check_text("六爻", gold.replace("## ① 排盘（盘面事实）", "## ① 排盘（盘面事实）{{未填}}", 1))
    ck("拦 {{占位符}} 未替换", not r["ok"] and "E_PLACEHOLDER" in codes(r), codes(r))
    # 2) 缺 H2 段
    r = dp.check_text("六爻", gold.replace("## ⑥ 确定性标注", "## ⑥ 断语", 1))
    ck("拦 H2 段骨架缺失", not r["ok"] and "E_H2" in codes(r), codes(r))
    # 3) 1.1 无代码块
    r = dp.check_text("六爻", re.sub(r"```text\n.*?```", "（无盘图）", gold, count=1, flags=re.S))
    ck("拦 1.1 无字符画盘图", not r["ok"] and "E_1_1_CODE" in codes(r), codes(r))
    # 4) 1.x 强制表缺（六爻 1.2 六神表头改坏）
    r = dp.check_text("六爻", gold.replace("| 六神 | 爻位 | 本卦（六亲 干支） |", "| 神煞 | 位 | 卦 |", 1))
    ck("拦 1.x 强制表头缺失", not r["ok"] and "E_1X_TABLES" in codes(r), codes(r))
    # 5) 行数约束
    r = dp.check_text("紫微斗数", mutate_remove_row(gold_texts["紫微斗数"], "1.2", "宫位"))
    ck("拦 紫微 1.2 十二宫行数≠12", not r["ok"] and "E_1X_TABLES" in codes(r), codes(r))
    r = dp.check_text("小六壬", mutate_remove_row(gold_texts["小六壬"], "1.2", "起宫"))
    ck("拦 小六壬 1.2 三步掐指行数≠3", not r["ok"] and "E_1X_TABLES" in codes(r), codes(r))
    r = dp.check_text("八字", mutate_remove_row(gold_texts["八字"], "1.8", "大运"))
    ck("拦 八字 1.8 大运八步行数≠8", not r["ok"] and "E_1X_TABLES" in codes(r), codes(r))
    r = dp.check_text("大六壬", mutate_remove_row(gold_texts["大六壬"], "1.4", "天将"))
    ck("拦 大六壬 1.4 三传行数≠3", not r["ok"] and "E_1X_TABLES" in codes(r), codes(r))
    # 6) F 表程度非法
    r = dp.check_text("七政四余", gold_texts["七政四余"].replace("| 刻度 |", "| 中性 |", 1))
    ck("拦 F 表非法程度", not r["ok"] and "E_F_DEG" in codes(r), codes(r))
    # 7) 原文五步条数不足（删掉所有 逐句白话 使条数为 0）
    r = dp.check_text("奇门", gold_texts["奇门"].replace("逐句白话", "逐句说明"))
    ck("拦 原文五步条数不足", not r["ok"] and "E_ORIG" in codes(r), codes(r))
    # 8) 缺层次精讲（终身类）
    r = dp.check_text("八字", gold_texts["八字"].replace("层次精讲", "层次说明"))
    ck("拦 缺层次精讲", not r["ok"] and "E_GRADE_LAYER" in codes(r), codes(r))
    # 9) 缺确定性三类
    r = dp.check_text("金口诀", gold_texts["金口诀"].replace("❌", "×").replace("矛盾", "冲突"))
    ck("拦 缺❌矛盾类", not r["ok"] and "E_CERT" in codes(r), codes(r))
    # 10) 附四无未检得
    r = dp.check_text("六爻", gold_texts["六爻"].replace("未检得", "已检").replace("✗", "✓"))
    ck("拦 附四无未检得", not r["ok"] and "E_APP4" in codes(r), codes(r))
    # 11) 8.x 缺小节
    r = dp.check_text("小六壬", gold_texts["小六壬"].replace("### 8.3", "### 8.9"))
    ck("拦 8.x 缺小节", not r["ok"] and "E_8X" in codes(r), codes(r))
    # 12) 风水 1.3 游年八行不准少
    r = dp.check_text("风水", mutate_remove_row(gold_texts["风水"], "1.3", "游年九星"))
    ck("拦 风水 1.3 游年行数≠8", not r["ok"] and "E_1X_TABLES" in codes(r), codes(r))

    # CLI 烟测
    cli = os.path.join(ROOT, "scripts", "draft_preflight.py")
    gp = os.path.join(ROOT, "examples", "厚解读", "01_六爻_厚解读.md")
    r0 = subprocess.run([sys.executable, cli, "六爻", gp, "--strict"], capture_output=True, text=True, encoding="utf-8")
    ck("CLI 金标退出码 0", r0.returncode == 0, r0.stdout[-200:] + r0.stderr[-200:])
    tmpd = tempfile.mkdtemp(prefix="dpf_")
    bp = os.path.join(tmpd, "bad.md")
    io.open(bp, "w", encoding="utf-8", newline="\n").write(gold.replace("## ⑥ 确定性标注", "## ⑥ 断语", 1))
    r1 = subprocess.run([sys.executable, cli, "六爻", bp], capture_output=True, text=True, encoding="utf-8")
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
