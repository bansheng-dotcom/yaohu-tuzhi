# -*- coding: utf-8 -*-
"""FCFV 五率验收 CLI（兼容包装）：实现已下沉到 scripts/libs/gate/fcfv.py。

用法（保持不变）：
    python tests/fcfv_test.py <文案.md> [--pan <pan.json>] [--manifest <骨架.md>] [--strict]
"""
import os
import sys

_LIBS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "libs")
if _LIBS not in sys.path:
    sys.path.insert(0, _LIBS)

from gate import fcfv  # noqa: E402

# 兼容旧调用方的函数导出（如 tests/pan_manifest_test.py 的 from fcfv_test import compare_manifest）
DEGREES = fcfv.DEGREES
CHANNELS = fcfv.CHANNELS
BANNED = fcfv.BANNED
norm = fcfv.norm
read = fcfv.read
parse_table = fcfv.parse_table
pan_fields = fcfv.pan_fields
compare_manifest = fcfv.compare_manifest


def main():
    return fcfv.main()


if __name__ == "__main__":
    sys.exit(main())
