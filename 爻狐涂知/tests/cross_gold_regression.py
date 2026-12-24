# -*- coding: utf-8 -*-
"""20 术 + 多术互参金标回归（duoshu 自 v1.23.0 冻结，单列金标校验，不纳入 20 术逐项基线）。"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import Checker, bootstrap  # noqa: E402

ROOT = bootstrap()
from util import report_adapter  # noqa: E402

CK = Checker("金标·")


def test_all_arts_gold():
    bdir = os.path.join(ROOT, "design-system", "blueprints")
    n = 0
    for fn in sorted(os.listdir(bdir)):
        if not fn.endswith(".json") or fn.startswith("_"):
            continue
        d = json.load(open(os.path.join(bdir, fn), encoding="utf-8"))
        slug = d.get("slug") or fn[:-5]
        if slug == "duoshu":
            # 多术互参金标（v1.23.0 冻结）：21_多术互参.html + 厚解读底稿；不纳入逐项 20 术金标基线
            CK.check("多术互参 蓝图冻结", d.get("status"), "frozen")
            dg = next((os.path.join(ROOT, g) for g in (d.get("golds") or [])
                       if os.path.isfile(os.path.join(ROOT, g))), None)
            CK.ck("多术互参 有金标", bool(dg), str(d.get("golds")))
            CK.ck("多术互参 金标底稿在位",
                  os.path.isfile(os.path.join(ROOT, d.get("sample") or "")), d.get("sample"))
            sigs = d.get("dedicatedSignatures") or []
            if dg and sigs:
                html = open(dg, encoding="utf-8").read()
                miss = [s for s in sigs
                        if not re.search(r'class="[^"]*\b' + re.escape(s) + r'\b', html)]
                CK.ck("多术互参 金标签名齐全", not miss, str(miss))
            continue
        n += 1
        CK.check(f"{slug} 蓝图冻结", d.get("status"), "frozen")
        golds = d.get("golds") or []
        CK.ck(f"{slug} 有金标", bool(golds) and any(os.path.isfile(os.path.join(ROOT, g)) for g in golds))
        gpath = next((os.path.join(ROOT, g) for g in golds if os.path.isfile(os.path.join(ROOT, g))), None)
        sigs = d.get("dedicatedSignatures") or []
        if gpath and sigs:
            html = open(gpath, encoding="utf-8").read()
            miss = [s for s in sigs if not re.search(r'class="[^"]*\b' + re.escape(s) + r'\b', html)]
            CK.ck(f"{slug} 金标签名齐全", not miss, str(miss))
    CK.check("20 术金标蓝图数量", n, 20)
    try:
        report_adapter._gate_structure(
            "梅花", "## 测试\n",
            '<html><body data-shufa="meihua"><div class="mh-hexes"></div></body></html>')
        CK.ck("缺专属签名被金标门拒绝", False)
    except Exception as e:
        CK.ck("缺专属签名被金标门拒绝", "缺专属图鉴签名" in str(e), str(e)[:160])


def main():
    test_all_arts_gold()
    return CK.finish("20 术金标最低标准回归")


if __name__ == "__main__":
    raise SystemExit(main())
