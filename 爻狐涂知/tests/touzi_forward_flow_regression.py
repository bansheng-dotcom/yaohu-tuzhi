# -*- coding: utf-8 -*-
"""投资占验 · P1 向前样本流程回归（mock 行情，不打真实网络）。

覆盖：
  1. register_prediction 写入 timing.明确方向 / 降级；
  2. auto_check 到期回填后，向前样本可解析明确命中；
  3. load_forward_samples 数据标注（注册时点/盘后登记/窗口天数）；
  4. forward_progress：空池、待到期估算、目标差距、数据体检与告警；
  5. 30/100 条门槛状态切换；进度接入 forward 校准报告。
"""
import datetime as dt
import json
import os
import sys
import tempfile

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from data import backtest, calibration as cal  # noqa: E402

CHECKS = []


def ok(name, cond, detail=""):
    CHECKS.append(bool(cond))
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))


def _write(path, recs):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _adj(i, *, sim=False, clear="看涨", conf="中", degraded=False,
         reg_at="2026-11-26 10:00:00", reg_date="2026-11-26", code="600519",
         market="a", window="1w", days=5, verdict="命中", pct="+2.00%"):
    timing = {"text": "未来1周", "days": days, "code": code, "market": market,
              "window": window, "direction": "偏涨", "降级": degraded,
              "registered_date": reg_date}
    if clear:
        timing["明确方向"] = clear
    return {
        "id": f"O-20261130-{i:02d}", "case": f"C{i}", "method": "投资占验",
        "confidence": conf, "status": "adjudicated", "verdicts": [verdict],
        "sim": sim, "registered_at": reg_at,
        "actual": f"窗口期涨跌 {pct}（期初 10.00 → 期末 10.20，口径：±1% 内为横盘）",
        "timing": timing,
    }


def _pending(i, *, code="600519", market="a", window="1w", days=5,
             reg_date="2026-11-26", reg_at="2026-11-26 10:00:00"):
    return {
        "id": f"O-P-{i}", "case": f"P{i}", "method": "投资占验", "confidence": "中",
        "status": "pending", "verdicts": [], "sim": False, "registered_at": reg_at,
        "actual": "",
        "timing": {"text": f"未来{days}日", "days": days, "code": code, "market": market,
                   "window": window, "direction": "震荡", "明确方向": "看跌",
                   "降级": False, "registered_date": reg_date},
    }


def main():
    print("[1/5] register_prediction 写入明确方向 / 降级")
    tmpd = tempfile.mkdtemp(prefix="tz_ff_")
    path = os.path.join(tmpd, "outcomes.jsonl")
    pan = {"input": {"标的": "600519", "市场": "a", "时间窗": "1w", "时间窗名": "未来1周",
                     "占时": "2026-11-20 10:00", "市场名": "A股个股"},
           "fingerprint": "abcdef1234567890"}
    res = {"六爻": {"direction": "偏涨"}, "明确方向": "看涨",
           "交叉验证": {"degrade": False}}
    rec, msg = backtest.register_prediction(pan, res, path=path)
    ok("登记成功", rec is not None and "已登记" in msg, msg)
    ok("timing.明确方向=看涨", (rec or {}).get("timing", {}).get("明确方向") == "看涨")
    ok("timing.降级=False", (rec or {}).get("timing", {}).get("降级") is False)
    # 多窗降级标记透传
    rec2, _ = backtest.register_prediction(
        {**pan, "input": {**pan["input"], "时间窗": "1m", "时间窗名": "未来1月"},
         "fingerprint": "fedcba0987654321"}, res, path=path, degraded=True)
    ok("degraded=True 可透传", (rec2 or {}).get("timing", {}).get("降级") is True)

    print("[2/5] auto_check 回填 → 向前样本可解析明确命中")
    # 清空后重新只登记一条，mock 行情让它在 5 个交易日后 +20%
    os.remove(path)
    rec, _ = backtest.register_prediction(pan, res, path=path)
    dates = ["2026-11-20", "2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27",
             "2026-11-30", "2026-12-01"]
    closes = [10.0, 10.1, 10.2, 10.3, 10.5, 11.0, 11.5, 12.0]
    orig_get = backtest.get_kline
    backtest.get_kline = lambda *a, **k: {
        "available": True, "source": "mock",
        "df": pd.DataFrame({"date": [pd.Timestamp(x) for x in dates], "close": closes})}
    try:
        rep = backtest.auto_check(path=path)
    finally:
        backtest.get_kline = orig_get
    ok("auto_check 回填 1 条", rep["filled"] == 1 and rep["failed"] == 0, str(rep))
    with open(path, encoding="utf-8") as f:
        r = json.loads(f.readlines()[0])
    ok("回填状态 adjudicated + 命中", r["status"] == "adjudicated" and r["verdicts"] == ["命中"])
    fs, fmeta = cal.load_forward_samples(path)
    ok("向前样本 1 条", len(fs) == 1, str(len(fs)))
    s = fs[0] if fs else {}
    ok("解析窗口期涨跌=+10%（基期 10.0 → 第5个交易日 11.0）",
       abs((s.get("窗口期涨跌") or 0) - 0.1) < 1e-6, str(s.get("窗口期涨跌")))
    ok("明确命中=True", s.get("明确命中") is True)
    ok("实际三态=涨", s.get("实际三态") == "涨")
    ok("带数据标注字段",
       all(k in s for k in ("注册时点", "盘后登记", "窗口天数")) and s.get("窗口天数") == 5)
    ok("meta 含 missing_clear/after_close", "missing_clear" in fmeta and "after_close" in fmeta)

    print("[3/5] forward_progress 空池")
    empty = os.path.join(tmpd, "no_such.jsonl")
    pg0 = cal.forward_progress(path=empty, today=dt.date(2026, 12, 1))
    ok("schema=touzi-progress-v1", pg0.get("schema") == "touzi-progress-v1")
    ok("空池已裁决=0", pg0.get("已裁决") == 0 and pg0.get("待到期") == 0)
    ok("距最低 30 条还差 30", pg0.get("目标", {}).get("距最低还差") == 30)
    ok("空池状态提示准确率未知", "准确率未知" in (pg0.get("状态") or ""))
    ok("空池下一步含 --register", "--register" in (pg0.get("下一步") or ""))
    ok("空池文本可输出", "向前样本进度" in cal.format_progress(pg0))

    print("[4/5] forward_progress 混合池（已裁决/待到期/模拟/旧记录/盘后）")
    p2 = os.path.join(tmpd, "mix.jsonl")
    recs = [
        _adj(1, clear="看涨", conf="高", reg_at="2026-11-26 10:00:00"),
        _adj(2, clear="", conf="低", reg_at="2026-11-26 15:30:00", code="000001",
             verdict="未命中", pct="-1.50%"),
        _adj(3, sim=True),
        _adj(4, sim=True),
        _pending(1, code="600519", market="a", window="1w", days=5,
                 reg_date="2026-11-26"),
        _pending(2, code="BTC", market="crypto", window="3d", days=3,
                 reg_date="2026-11-30", reg_at="2026-11-30 10:00:00"),
        {"id": "O-X", "case": "X", "method": "小六壬", "confidence": "中",
         "status": "adjudicated", "verdicts": ["命中"], "sim": False,
         "registered_at": "2026-11-26 10:00:00", "actual": "成", "timing": {"text": "本周"}},
    ]
    _write(p2, recs)
    today = dt.date(2026, 12, 1)
    pg = cal.forward_progress(path=p2, today=today)
    ok("已裁决=2 / 待到期=2 / 排除模拟=2",
       pg["已裁决"] == 2 and pg["待到期"] == 2 and pg["排除模拟"] == 2,
       f"{pg['已裁决']}/{pg['待到期']}/{pg['排除模拟']}")
    ok("按窗口统计 1w=2", pg["按窗口"].get("1w") == 2, str(pg["按窗口"]))
    ok("按资产统计 600519/000001 各 1",
       pg["按资产"].get("600519") == 1 and pg["按资产"].get("000001") == 1, str(pg["按资产"]))
    ok("距最低还差 28 / 距建议还差 98",
       pg["目标"]["距最低还差"] == 28 and pg["目标"]["距建议还差"] == 98)
    ok("状态为样本不足 30 条", "样本不足 30 条" in pg["状态"])
    ok("数据体检：盘后登记 1 / 缺明确方向 1",
       pg["数据体检"]["盘后登记"] == 1 and pg["数据体检"]["缺明确方向旧记录"] == 1,
       str(pg["数据体检"]))
    warns = "；".join(pg["警告"])
    ok("警告含排除模拟/缺明确方向/盘后", all(k in warns for k in ("排除模拟", "缺", "盘后")), warns)
    pend = {x["资产"]: x for x in pg["待到期明细"]}
    ok("A股待到期：已过约 3 交易日 / 剩余约 2",
       pend["600519"]["已过约交易日"] == 3 and pend["600519"]["剩余约交易日"] == 2,
       str(pend.get("600519")))
    ok("加密待到期按自然日：已过 1 / 剩余 2",
       pend["BTC"]["已过约交易日"] == 1 and pend["BTC"]["剩余约交易日"] == 2,
       str(pend.get("BTC")))
    ok("文本含待到期与数据体检", "待到期" in cal.format_progress(pg)
       and "数据体检" in cal.format_progress(pg))
    ok("JSON 可序列化", isinstance(json.dumps(pg, ensure_ascii=False, default=str), str))

    print("[5/5] 30/100 门槛切换 + 进度接入 forward 校准")
    p30 = os.path.join(tmpd, "p30.jsonl")
    _write(p30, [_adj(i, code="600519") for i in range(1, 31)])
    pg30 = cal.forward_progress(path=p30, today=today)
    ok("30 条 → 距最低 0 / 距建议 70", pg30["目标"]["距最低还差"] == 0
       and pg30["目标"]["距建议还差"] == 70)
    ok("30 条状态为 30–99 条", "30–99 条" in pg30["状态"])
    p100 = os.path.join(tmpd, "p100.jsonl")
    _write(p100, [_adj(i, code="600519") for i in range(1, 101)])
    pg100 = cal.forward_progress(path=p100, today=today)
    ok("100 条状态为 ≥100 条", "≥100 条" in pg100["状态"])

    fs2, _m2 = cal.load_forward_samples(p2)
    rep = cal.summarize_calibration(fs2, source="forward", progress=pg)
    ok("forward 报告含进度字段", rep.get("进度", {}).get("已裁决") == 2)
    ok("文本输出含向前样本进度", "向前样本进度" in cal.format_calibration(rep))

    n = len(CHECKS)
    passed = sum(CHECKS)
    print(f"\n投资向前样本流程 P1 回归：{passed}/{n} 通过")
    if passed != n:
        sys.exit(1)


if __name__ == "__main__":
    main()
