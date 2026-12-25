# -*- coding: utf-8 -*-
"""测试统一入口：按分组调度 tests/ 下全部测试脚本。

用法：
  python tests/run_all.py --list
  python tests/run_all.py --group ci          # CI 正在执行的 14 个脚本
  python tests/run_all.py --group fast-extra  # 其余快速脚本（排除慢速/手工门禁）
  python tests/run_all.py --group manual      # 需浏览器/全量重渲染的慢门禁
  python tests/run_all.py --all               # 全部（含慢速）
  python tests/run_all.py --only regression_test,qimen_keying_regression
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

# 与 .github/workflows/ci.yml 保持一致
CI = [
    "architecture_test.py", "doc_path_test.py", "regression_test.py",
    "review_structured_regression.py", "gatewrap_regression.py", "gold_regression.py",
    "touzi_regression.py", "touzi_calibration_regression.py", "touzi_calibration_v2_regression.py",
    "touzi_forward_flow_regression.py", "touzi_p2_experiments_regression.py",
    "yongshen_coverage_regression.py", "judge_modules_regression.py",
    "duanyu_regression.py", "diagnostics_regression.py", "outcome_loop_regression.py",
    "reasoning_chain_regression.py", "report_regression.py",
]
# 慢速 / 需外部环境（Playwright、20 术全量重渲染、基线写入等）的手工门禁
MANUAL = [
    "render_coverage_test.py", "gray_gap_test.py", "mobile_layout_test.py",
    "design_snapshot_test.py", "design_system_test.py",
]
# 非独立测试（辅助/评测脚本/库模块）
HELPERS = {"_common.py", "run_all.py", "drift_scan.py", "fcfv_test.py"}


def _discover():
    return sorted(f for f in os.listdir(HERE)
                  if f.endswith(".py") and f not in HELPERS)


def _groups():
    allt = _discover()
    ci = [f for f in CI if f in allt]
    manual = [f for f in MANUAL if f in allt]
    fast_extra = [f for f in allt if f not in ci and f not in manual]
    return {"ci": ci, "fast-extra": fast_extra, "manual": manual,
            "fast": ci + fast_extra, "all": allt}


def _run(files, jobs=1):
    fails = []
    total = len(files)
    for i, fn in enumerate(files, 1):
        path = os.path.join(HERE, fn)
        t0 = time.time()
        p = subprocess.run([sys.executable, path], cwd=os.path.dirname(HERE))
        dt = time.time() - t0
        ok = p.returncode == 0
        print(f"[{i}/{total}] {'PASS' if ok else 'FAIL'} {fn}  ({dt:.1f}s)")
        if not ok:
            fails.append(fn)
    print(f"\n汇总: {total - len(fails)} 通过 / {len(fails)} 失败")
    if fails:
        print("失败脚本：" + "、".join(fails))
    return 1 if fails else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="tests 统一入口（按分组调度）")
    ap.add_argument("--list", action="store_true", help="列出分组与脚本，不执行")
    ap.add_argument("--group", default="ci",
                    choices=["ci", "fast-extra", "manual", "fast", "all"])
    ap.add_argument("--all", action="store_true", help="等同 --group all")
    ap.add_argument("--only", default="", help="逗号分隔的脚本名（可省略 .py）")
    ap.add_argument("--jobs", type=int, default=1, help="预留：串行执行（1）")
    a = ap.parse_args(argv)
    groups = _groups()
    if a.list:
        for g, fs in groups.items():
            print(f"[{g}] {len(fs)} 个：")
            for f in fs:
                print("  - " + f)
        return 0
    if a.only:
        names = [x.strip() if x.strip().endswith(".py") else x.strip() + ".py"
                 for x in a.only.split(",") if x.strip()]
        files = [f for f in names if os.path.isfile(os.path.join(HERE, f))]
        missing = [f for f in names if f not in files]
        if missing:
            print("未知测试：" + "、".join(missing))
            return 2
    else:
        files = groups["all"] if a.all else groups[a.group]
    return _run(files, jobs=a.jobs)


if __name__ == "__main__":
    sys.exit(main())
