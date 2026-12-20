#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""择日厚解读底稿契约预检（CLI）。

用法:
  python scripts/zeri_preflight.py <底稿.md>
  python scripts/zeri_preflight.py <底稿.md> --manifest <骨架.md>
  python scripts/zeri_preflight.py <底稿.md> --strict      # 警告也视为失败
  python scripts/zeri_preflight.py <底稿.md> --json

模板: docs/templates/择日_厚解读_模板.md
说明: cast.py 择日 --report-from 会先自动跑本预检；不过即拒绝出报告。
"""
import argparse
import json
import os
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from util import zeri_preflight  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description="择日厚解读底稿契约预检")
    ap.add_argument("draft", help="厚解读底稿 Markdown 路径")
    ap.add_argument("--manifest", default=None, help="盘面骨架 Markdown 路径（可选，校验 F 表字段齐全）")
    ap.add_argument("--strict", action="store_true", help="警告也判失败")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args(argv)
    if not os.path.exists(a.draft):
        print(f"找不到底稿：{a.draft}", file=sys.stderr)
        return 2
    rep = zeri_preflight.check_file(a.draft, a.manifest)
    ok = rep["ok"] and (not a.strict or not rep["warnings"])
    if a.json:
        out = dict(rep)
        out["ok"] = ok
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(zeri_preflight.format_report(rep, os.path.basename(a.draft)))
        if rep["ok"] and a.strict and rep["warnings"]:
            print("  --strict：存在警告，按失败处理")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
