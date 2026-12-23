# -*- coding: utf-8 -*-
"""测试公共辅助：路径/编码初始化、断言输出与计数（供 tests/ 下脚本复用）。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
LIBS = os.path.join(SCRIPTS, "libs")


def bootstrap(extra=()):
    """把 scripts 与 scripts/libs 加入 sys.path，并统一 stdout/stderr 为 UTF-8。"""
    for p in (LIBS, SCRIPTS) + tuple(extra):
        if p not in sys.path:
            sys.path.insert(0, p)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    return ROOT


class Checker:
    """统一的断言输出与通过/失败计数。"""

    def __init__(self, prefix=""):
        self.passed = 0
        self.failed = 0
        self.fails = []
        self.prefix = prefix

    def check(self, name, got, want):
        ok = got == want
        if ok:
            self.passed += 1
        else:
            self.failed += 1
            self.fails.append(name)
        print(f"  {'✓' if ok else '✗'} {self.prefix}{name}: {got}"
              + ("" if ok else f"，期望 {want}"))
        return ok

    def ck(self, name, cond, detail=""):
        cond = bool(cond)
        if cond:
            self.passed += 1
        else:
            self.failed += 1
            self.fails.append(name)
        print(("  ✓ " if cond else "  ✗ ") + self.prefix + name
              + (f"  {detail}" if detail and not cond else ""))
        return cond

    def finish(self, label="结果"):
        print(f"\n{label}: {self.passed} 通过 / {self.failed} 失败")
        return 1 if self.failed else 0
