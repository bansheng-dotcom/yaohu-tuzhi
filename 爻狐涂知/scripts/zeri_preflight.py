#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""择日厚解读底稿契约预检 CLI（薄包装：参数解析与输出统一由 util/preflight_cli.py 提供）。

用法：
  python scripts/zeri_preflight.py <底稿.md> [--manifest <骨架.md>] [--strict] [--json]
模板: docs/templates/择日_厚解读_模板.md
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from util import preflight_cli  # noqa: E402


def main(argv=None):
    preflight_cli._reconf()
    return preflight_cli.run_zeri(argv)


if __name__ == "__main__":
    raise SystemExit(main())
