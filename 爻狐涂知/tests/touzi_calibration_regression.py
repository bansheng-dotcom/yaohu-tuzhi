# -*- coding: utf-8 -*-
"""投资占验 · 离线历史校准回归（全程 mock 行情，不打真实网络）。

覆盖：
  1. 三态归一 / 明确涨跌命中 / 样本汇总（含有效命中率与基线）；
  2. historical_backtest：历史交易日确定性回放 → 真实窗口涨跌 → 分窗与总体统计；
  3. 输出 JSON 可序列化 + 样本不足 30 条时给出「准确率未知」提示。
"""
import datetime as dt
import json
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from data import backtest  # noqa: E402

CHECKS = []


def ok(name, cond, detail=""):
    CHECKS.append(bool(cond))
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))


def _mock_kline(dates, closes):
    df = pd.DataFrame({"date": [pd.Timestamp(d) for d in dates], "close": closes})
    return {"available": True, "df": df, "source": "mock"}


def main():
    print("[1/3] 三态归一 / 明确涨跌命中 / 汇总")
    ok("震荡偏强→偏涨", backtest._to_three("震荡偏强") == "偏涨")
    ok("震荡偏弱→偏跌", backtest._to_three("震荡偏弱") == "偏跌")
    ok("看涨/看跌归一", backtest._to_three("看涨") == "偏涨" and backtest._to_three("看跌") == "偏跌")
    ok("震荡→震荡", backtest._to_three("震荡") == "震荡")
    ok("看涨+2% 命中", backtest._clear_hit("看涨", 0.02) is True)
    ok("看涨-2% 未中", backtest._clear_hit("看涨", -0.02) is False)
    ok("看跌-1% 命中", backtest._clear_hit("看跌", -0.01) is True)
    ok("平盘不算命中", backtest._clear_hit("看涨", 0.0) is False)
    samples = [
        {"三态裁决": "命中", "明确命中": True, "实际三态": "涨"},
        {"三态裁决": "部分命中", "明确命中": False, "实际三态": "横"},
        {"三态裁决": "未命中", "明确命中": False, "实际三态": "跌"},
        {"三态裁决": "未命中", "明确命中": True, "实际三态": "涨"},
    ]
    st = backtest.summarize_samples(samples)
    ok("样本数", st["样本"] == 4)
    ok("命中率=1/4", st["命中率"] == 0.25)
    ok("有效命中率=(1+0.5)/4=0.375", st["有效命中率"] == 0.375)
    ok("明确涨跌命中率=2/4", st["明确涨跌命中率"] == 0.5)
    ok("多数类基线=涨/横/跌最大占比=0.5", st["多数类基线三态"] == 0.5)
    ok("随机基线固定 1/3 与 50%", st["随机基线三态"] == 0.3333 and st["随机基线明确涨跌"] == 0.5)
    ok("空样本不报错", backtest.summarize_samples([])["样本"] == 0)

    print("[2/3] historical_backtest（mock 行情 + 确定性回放）")
    # 26 个交易日（跳过周末），满足「≥20 根」行情门槛与窗口前推空间
    days = []
    d = dt.date(2026, 11, 2)
    while len(days) < 26:
        if d.weekday() < 5:
            days.append(d.isoformat())
        d += dt.timedelta(days=1)
    closes = [100 + (i % 5) * 1.5 + (i * 0.3) for i in range(26)]
    backtest.get_kline = lambda *a, **k: _mock_kline(days, closes)
    rep = backtest.historical_backtest("600519", "a", windows="3d", start=days[0], end=days[-1],
                                       step=3, hour=10)
    ok("回测可完成", rep.get("ok") is True, str(rep.get("reason")))
    ok("schema=touzi-backtest-v1", rep.get("schema") == "touzi-backtest-v1")
    ok("有样本落盘", rep.get("总样本", 0) == len(rep.get("样本") or []) and rep["总样本"] > 0,
       str(rep.get("总样本")))
    ok("分窗含 3d", "3d" in rep.get("分窗", {}))
    ok("样本字段齐全",
       all(all(k in s for k in ("日期", "窗口", "方向", "明确方向", "三态方向", "窗口期涨跌",
                                "三态裁决", "明确命中", "实际三态")) for s in rep["样本"]))
    ok("窗口期涨跌与真实收盘一致（首个样本）",
       abs(rep["样本"][0]["窗口期涨跌"] - (closes[3] / closes[0] - 1)) < 1e-6,
       str(rep["样本"][0]))
    ok("三态裁决只在四态内",
       all(s["三态裁决"] in ("命中", "部分命中", "未命中", "未知") for s in rep["样本"]))
    ok("样本不足 30 → 准确率不可用", rep.get("准确率可用") is False)
    ok("样本不足 30 → 提示含准确率未知", "准确率未知" in (rep.get("提示") or ""))
    txt = backtest.format_historical(rep)
    ok("文本含标题与基线说明", "历史校准" in txt and "基线" in txt and "准确率未知" in txt)
    ok("JSON 可序列化", isinstance(json.dumps(rep, ensure_ascii=False, default=str), str))

    print("[3/3] 行情不可用降级")
    backtest.get_kline = lambda *a, **k: {"available": False, "df": None, "reason": "模拟无数据"}
    rep2 = backtest.historical_backtest("600519", "a", windows="3d")
    ok("无行情 ok=False", rep2.get("ok") is False)
    ok("无行情 reason 透传", "模拟无数据" in (rep2.get("reason") or ""))
    ok("format 给失败提示", "未能完成" in backtest.format_historical(rep2))

    n = len(CHECKS)
    passed = sum(CHECKS)
    print(f"\n投资历史校准回归：{passed}/{n} 通过")
    if passed != n:
        sys.exit(1)


if __name__ == "__main__":
    main()
