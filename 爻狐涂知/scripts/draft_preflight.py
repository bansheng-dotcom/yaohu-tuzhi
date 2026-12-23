#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""术法厚解读底稿契约预检 CLI（10 术通用，含风水；择日走 zeri_preflight.py / 25 项）。

薄包装：参数解析与输出统一由 util/preflight_cli.py 提供。
用法：
  python scripts/draft_preflight.py 六爻 <底稿.md> [--manifest <骨架.md>] [--strict] [--json]
模板: docs/templates/<术法>_厚解读_模板.md
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from util import preflight_cli  # noqa: E402


def main(argv=None):
    preflight_cli._reconf()
    return preflight_cli.run_draft(argv)


if __name__ == "__main__":
    raise SystemExit(main())
