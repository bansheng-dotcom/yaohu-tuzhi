#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重算「金标最低产出标准」基线：从 20 术冻结蓝图指向的金标 HTML 提取指标 → design-system/gold_minimums.json。

用法：
  python scripts/build_gold_minimums.py          # 重算并写入
  python scripts/build_gold_minimums.py --check  # 只对比现有基线是否最新（不改文件，漂移即退出 1）
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from util import gold_minimum  # noqa: E402


def main(argv=None):
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    new = gold_minimum.build_baseline(ROOT)
    p = gold_minimum.baseline_path(ROOT)
    old = json.loads(io.open(p, encoding="utf-8").read()) if os.path.isfile(p) else {}
    same = old == new
    if "--check" in argv:
        print("金标基线：%s（%d 术）" % ("最新" if same else "已漂移，需重算", new.get("art_count")))
        if not same:
            for art in sorted(set(old.get("arts") or {}) | set(new.get("arts") or {})):
                a = (old.get("arts") or {}).get(art)
                b = (new.get("arts") or {}).get(art)
                if a != b:
                    print("  差异：%s" % art)
        return 0 if same else 1
    io.open(p, "w", encoding="utf-8").write(
        json.dumps(new, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print("金标基线已写入：%s（%d 术）" % (p, new.get("art_count")))
    for art, v in sorted(new["arts"].items()):
        print("  - %-6s 金标 %s｜指标 %d 项｜专属类 %d 个｜正文 %d 字" % (
            art, os.path.basename((v.get("gold_files") or [""])[0]),
            len(v.get("metrics") or {}), len(v.get("classes") or {}),
            (v.get("metrics") or {}).get("body_chars", 0)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
