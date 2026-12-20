#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""术法厚解读底稿契约预检 CLI（10 术通用，含风水；择日仍用 zeri_preflight.py / 25 项）。

用法:
  python scripts/draft_preflight.py 六爻 <底稿.md> [--manifest <骨架.md>] [--strict] [--json]
  python scripts/draft_preflight.py 紫微 <底稿.md>
  python scripts/draft_preflight.py 风水 <底稿.md> --manifest <骨架.md> --strict
  （别名：梅花 / 小六壬 / 大六壬 / 奇门 / 八字 / 紫微 / 紫微斗数 / 七政 / 七政四余 / 金口诀 / 风水）

模板: docs/templates/<术法>_厚解读_模板.md
说明: cast.py <术法> --report-from 会自动先跑本预检；有 ✗ 即拒绝出报告。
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

from util import draft_preflight  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description="术法厚解读底稿契约预检（10 术）")
    ap.add_argument("art", help="术法名：六爻/梅花/小六壬/大六壬/奇门/八字/紫微/七政/金口诀/风水")
    ap.add_argument("draft", help="厚解读底稿 Markdown 路径")
    ap.add_argument("--manifest", default=None, help="盘面骨架 Markdown 路径（可选）")
    ap.add_argument("--strict", action="store_true", help="警告也判失败")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args(argv)
    if draft_preflight.profile_of(a.art) is None:
        print(f"未登记的术法：{a.art}（支持：{'、'.join(draft_preflight.PROFILES)}）", file=sys.stderr)
        return 2
    if not os.path.exists(a.draft):
        print(f"找不到底稿：{a.draft}", file=sys.stderr)
        return 2
    rep = draft_preflight.check_file(a.art, a.draft, a.manifest)
    ok = rep["ok"] and (not a.strict or not rep["warnings"])
    if a.json:
        out = dict(rep)
        out["ok"] = ok
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(draft_preflight.format_report(rep, a.art + " · " + os.path.basename(a.draft)))
        if rep["ok"] and a.strict and rep["warnings"]:
            print("  --strict：存在警告，按失败处理")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
