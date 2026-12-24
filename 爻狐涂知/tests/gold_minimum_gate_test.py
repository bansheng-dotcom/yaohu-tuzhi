# -*- coding: utf-8 -*-
"""金标最低产出标准回归（v1.18.0，用户定稿：金标是最低标准，不是上限）。

校验四件事：
1. `design-system/gold_minimums.json` 与 20 术金标 HTML 实时重算一致（改金标没重算即红）；
2. 20 术金标自身全部通过 gold_minimum.check（基线自洽）；
3. 结构残缺/偏薄 HTML 被拒，且 `report_adapter._gate_structure` 已接入该门（错误信息含「金标最低产出标准未达」）；
4. 底稿侧预检（draft_preflight / zeri_preflight）也已接入：低于金标底稿的行数/字数/原文五步条数即报 E_GOLD_MIN。

运行：python tests/gold_minimum_gate_test.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from util import gold_minimum as gm  # noqa: E402
from util import report_adapter, draft_preflight, zeri_preflight  # noqa: E402

FAILS, OKS = [], []


def ck(name, cond, detail=""):
    (OKS if cond else FAILS).append(name + (f" — {detail}" if detail and not cond else ""))
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))


def main():
    base = gm.baseline()
    ck("基线 schema", base.get("schema") == gm.SCHEMA, str(base.get("schema")))
    ck("基线覆盖 20 术", base.get("art_count") == 20 and len(base.get("arts") or {}) == 20,
       str(base.get("art_count")))
    fresh = gm.build_baseline(ROOT)
    drift = [a for a in sorted(set(fresh["arts"]) | set(base.get("arts") or {}))
             if (fresh["arts"].get(a) != (base.get("arts") or {}).get(a))]
    ck("基线与 20 术金标实时重算一致", not drift, "漂移：%s（跑 python scripts/build_gold_minimums.py）" % "、".join(drift))

    bad_gold = []
    for art, spec in sorted((base.get("arts") or {}).items()):
        gf = (spec.get("gold_files") or [""])[0]
        p = os.path.join(ROOT, gf)
        if not os.path.isfile(p):
            bad_gold.append(f"{art} 缺金标")
            continue
        rep = gm.check(open(p, encoding="utf-8").read(), art, root=ROOT)
        if not rep.get("ok"):
            bad_gold.append(f"{art}：{rep.get('fails')[:2]}")
    ck("20 术金标自身全部通过金标最低标准自检", not bad_gold, "；".join(bad_gold[:4]))

    thin = '<html><head></head><body><h2><span class="h2-t">盘面事实</span></h2></body></html>'
    rep_thin = gm.check(thin, "六爻", root=ROOT)
    ck("残缺/偏薄 HTML 被金标门拒绝", (not rep_thin.get("ok")) and rep_thin.get("fail_count", 0) > 0,
       str(rep_thin.get("fail_count")))
    ck("拒绝文案含「金标最低产出标准未达」", "金标最低产出标准未达" in gm.message(rep_thin))

    # 形制门接线：最小 HTML 除签名外，也必须报金标最低产出标准未达
    wired = False
    try:
        report_adapter._gate_structure("六爻", "## 测试\n", thin)
    except Exception as e:  # noqa: BLE001
        wired = "金标最低产出标准未达" in str(e)
    ck("report_adapter._gate_structure 已接入金标最低标准门", wired)

    # 底稿侧：金标底稿通过；缩到 60% 后必须报 E_GOLD_MIN
    p6 = os.path.join(ROOT, "examples", "厚解读", "01_六爻_厚解读.md")
    g6 = open(p6, encoding="utf-8").read()
    rep_g = draft_preflight.check_text("六爻", g6)
    ck("金标六爻底稿通过 draft_preflight（含金标最低标准）",
       rep_g.get("ok") and not rep_g.get("errors"), str(rep_g.get("errors"))[:160])
    cut = g6[: int(len(g6) * 0.6)]
    rep_cut = draft_preflight.check_text("六爻", cut)
    codes = [e.split("]")[0].strip("[") for e in rep_cut.get("errors") or []]
    ck("偏薄六爻底稿被 E_GOLD_MIN 拦下", "E_GOLD_MIN" in codes, str(codes[:6]))

    pz = os.path.join(ROOT, "examples", "厚解读", "10_择日_厚解读.md")
    gz = open(pz, encoding="utf-8").read()
    rep_z = zeri_preflight.check_text(gz)
    ck("金标择日底稿通过 zeri_preflight（含金标最低标准）",
       rep_z.get("ok") and not rep_z.get("errors"), str(rep_z.get("errors"))[:160])
    rep_zc = zeri_preflight.check_text(gz[: int(len(gz) * 0.6)])
    zcodes = [e.split("]")[0].strip("[") for e in rep_zc.get("errors") or []]
    ck("偏薄择日底稿被 E_GOLD_MIN 拦下", "E_GOLD_MIN" in zcodes, str(zcodes[:6]))

    print()
    print("金标最低产出标准回归：通过 %d 项 / 失败 %d 项 → %s" % (
        len(OKS), len(FAILS), "全部通过" if not FAILS else "未通过"))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    raise SystemExit(main())
