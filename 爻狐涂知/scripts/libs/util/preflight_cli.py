# -*- coding: utf-8 -*-
"""底稿契约预检共享 CLI：scripts/draft_preflight.py 与 scripts/zeri_preflight.py 的薄包装共用。

统一参数解析（--manifest / --strict / --json）与输出格式，避免两套等价的 argparse 实现。
"""
import argparse
import json
import os
import sys


def _reconf():
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass


def run_draft(argv=None):
    from util import draft_preflight as dp
    ap = argparse.ArgumentParser(description="术法厚解读底稿契约预检（10 术）")
    ap.add_argument("art", help="术法名：六爻/梅花/小六壬/大六壬/奇门/八字/紫微/七政/金口诀/风水")
    ap.add_argument("draft", help="厚解读底稿 Markdown 路径")
    ap.add_argument("--manifest", default=None, help="盘面骨架 Markdown 路径（可选）")
    ap.add_argument("--strict", action="store_true", help="警告也判失败")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args(argv)
    if dp.profile_of(a.art) is None:
        print(f"未登记的术法：{a.art}（支持：{'、'.join(dp.PROFILES)}）", file=sys.stderr)
        return 2
    if not os.path.exists(a.draft):
        print(f"找不到底稿：{a.draft}", file=sys.stderr)
        return 2
    rep = dp.check_file(a.art, a.draft, a.manifest)
    ok = rep["ok"] and (not a.strict or not rep["warnings"])
    if a.json:
        out = dict(rep)
        out["ok"] = ok
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(dp.format_report(rep, a.art + " · " + os.path.basename(a.draft)))
        if rep["ok"] and a.strict and rep["warnings"]:
            print("  --strict：存在警告，按失败处理")
    return 0 if ok else 1


def run_zeri(argv=None):
    from util import zeri_preflight as zp
    ap = argparse.ArgumentParser(description="择日厚解读底稿契约预检")
    ap.add_argument("draft", help="厚解读底稿 Markdown 路径")
    ap.add_argument("--manifest", default=None, help="盘面骨架 Markdown 路径（可选，校验 F 表字段齐全）")
    ap.add_argument("--strict", action="store_true", help="警告也判失败")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args(argv)
    if not os.path.exists(a.draft):
        print(f"找不到底稿：{a.draft}", file=sys.stderr)
        return 2
    rep = zp.check_file(a.draft, a.manifest)
    ok = rep["ok"] and (not a.strict or not rep["warnings"])
    if a.json:
        out = dict(rep)
        out["ok"] = ok
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(zp.format_report(rep, os.path.basename(a.draft)))
        if rep["ok"] and a.strict and rep["warnings"]:
            print("  --strict：存在警告，按失败处理")
    return 0 if ok else 1
