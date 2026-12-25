# -*- coding: utf-8 -*-
"""投资占验 · 校准评估回归（P0：touzi-calibrate / calibration.py）。

全程 mock 数据，不打真实网络、不触发真实起盘。
覆盖：Wilson CI / 二项检验 / Brier·ECE / 分桶 / 时间切分 / 非重叠步长 /
      向前样本读取（排除 sim、pending 区分）/ 空池告警 / JSON 序列化。
"""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from data import calibration as cal  # noqa: E402
from data import backtest  # noqa: E402

CHECKS = []


def ok(name, cond, detail=""):
    CHECKS.append(bool(cond))
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))


def _mk(date="2026-11-02", asset="600519", market="a", window="1w", conf="中",
        degraded=False, verdict="命中", clear=True, pct=0.02, actual="涨"):
    return {
        "日期": date, "资产": asset, "市场": market, "窗口": window,
        "置信": conf, "降级": degraded, "三态裁决": verdict,
        "明确命中": clear, "窗口期涨跌": pct, "实际三态": actual,
        "明确方向": "看涨" if clear else "看跌", "方向": "震荡",
    }


def main():
    print("[1/4] 统计工具（Wilson CI / 二项检验 / Brier·ECE）")
    lo, hi = cal.wilson_ci(5, 10)
    ok("wilson_ci(5,10) ≈ (0.2366, 0.7634)",
       abs(lo - 0.2366) < 0.002 and abs(hi - 0.7634) < 0.002, f"{lo},{hi}")
    ok("wilson_ci(0,0) → (None,None)", cal.wilson_ci(0, 0) == (None, None))
    p0 = cal.binom_p_two_sided(0, 10, 0.5)
    ok("binom_p(0/10, 0.5) ≈ 0.001953", abs(p0 - 0.001953) < 1e-5, str(p0))
    ok("binom_p(5/10, 0.5) 接近 1", (cal.binom_p_two_sided(5, 10, 0.5) or 0) > 0.9)
    ok("binom_p(0, 0) → None", cal.binom_p_two_sided(0, 0, 0.5) is None)

    samples = []
    for i in range(10):
        samples.append(_mk(date=f"2026-11-{i + 2:02d}", conf="高" if i < 5 else "中",
                           verdict="命中" if i < 4 else ("部分命中" if i < 6 else "未命中"),
                           clear=True if i < 6 else False,
                           pct=0.02 if i < 5 else -0.02,
                           actual="涨" if i < 5 else "跌"))
    st = cal._stats_with_tests(samples)
    ok("三态命中率=0.4", st["命中率"] == 0.4, str(st["命中率"]))
    ok("有效命中率=(4+0.5*2)/10=0.5", st["有效命中率"] == 0.5, str(st["有效命中率"]))
    ok("明确涨跌命中率=0.6", st["明确涨跌命中率"] == 0.6, str(st["明确涨跌命中率"]))
    ok("命中率 CI 存在", st["命中率_CI95"][0] is not None and st["命中率_CI95"][1] is not None)
    ok("p 值存在", st["p_vs_随机三态"] is not None and st["p_vs_随机明确"] is not None)
    ok("明确多数类基线=0.5", st["多数类基线_明确"] == 0.5, str(st["多数类基线_明确"]))
    ok("Brier/ECE 存在", st["Brier"] is not None and st["ECE"] is not None)

    all_high = [_mk(conf="高", clear=True) for _ in range(10)]
    b, e, n = cal._brier_ece(all_high)
    ok("Brier(高置信全对)=(1-0.65)^2=0.1225", abs(b - 0.1225) < 1e-6, str(b))
    ok("ECE(高置信全对)=0.35", abs(e - 0.35) < 1e-6, str(e))
    ok("无明确样本 → Brier/ECE None", cal._brier_ece([_mk(clear=None)])[:2] == (None, None))

    print("[2/4] 分桶与时间切分")
    mix = [
        _mk(date="2026-11-02", window="1w", conf="高", degraded=False, clear=True),
        _mk(date="2026-11-03", window="1w", conf="中", degraded=False, clear=False, pct=-0.02, actual="跌"),
        _mk(date="2026-11-04", window="3d", conf="低", degraded=True, clear=True),
        _mk(date="2026-11-05", asset="518880", market="etf", window="1w", conf="高", degraded=False, clear=True),
        _mk(date="2026-11-06", asset="518880", market="etf", window="1w", conf="中", degraded=False, clear=False),
        _mk(date="2026-11-09", asset="BTC", market="crypto", window="1w", conf="低", degraded=True, clear=True),
        _mk(date="2026-11-10", asset="BTC", market="crypto", window="1w", conf="中", degraded=False, clear=True),
        _mk(date="2026-11-11", window="1w", conf="高", degraded=False, clear=True),
        _mk(date="2026-11-12", window="1w", conf="中", degraded=False, clear=False),
        _mk(date="2026-11-13", window="1w", conf="低", degraded=False, clear=True),
    ]
    bg = cal.bucket_stats(mix, "confidence")
    ok("confidence 分组含 高/中/低/已降级", {"高", "中", "低", "已降级"} <= set(bg))
    ok("分组样本数加总=10", sum(v["样本"] for v in bg.values()) == 10,
       str({k: v["样本"] for k, v in bg.items()}))
    ok("degraded 分桶含 已降级/未降级",
       {"已降级", "未降级"} <= set(cal.bucket_stats(mix, "degraded")))
    ok("asset 分桶含三资产", len(cal.bucket_stats(mix, "asset")) == 3)
    try:
        cal.bucket_stats(mix, "bad")
        ok("未知分桶维度报错", False)
    except ValueError:
        ok("未知分桶维度报错", True)

    sp = cal.split_samples(mix, "holdout:0.3")
    train_dates = {s["日期"] for s in sp["train"]}
    test_dates = {s["日期"] for s in sp["test"]}
    ok("holdout 日期不重叠", not (train_dates & test_dates))
    ok("holdout 测试集为最近日期", max(test_dates) == "2026-11-13" and min(test_dates) >= "2026-11-11",
       str(sorted(test_dates)))
    ok("holdout 训练+测试=全部", len(sp["train"]) + len(sp["test"]) == len(mix))
    wf = cal.split_samples(mix, "walk-forward:3")
    ok("walk-forward 三折", len(wf.get("folds") or []) == 3)
    ok("walk-forward 测试集非空", len(wf["test"]) > 0 and len(wf["train"]) > 0)
    try:
        cal.split_samples(mix, "bad")
        ok("非法切分报错", False)
    except ValueError:
        ok("非法切分报错", True)

    print("[3/4] 离线采集（非重叠步长）")
    calls = []

    def _fake_hb(code, market, windows=None, start=None, end=None, step=3,
                 threshold=0.01, hour=10):
        calls.append((code, market, windows, step))
        return {"ok": True, "样本": [_mk(date="2026-11-02", window=windows)]}

    _orig_hb = backtest.historical_backtest
    backtest.historical_backtest = _fake_hb
    try:
        smp, errs, meta = cal.collect_offline_samples(
            [("600519", "a"), ("518880", "etf")], windows="1w,3d", step=3, non_overlap=True)
        ok("两资产×两窗口=4 次回放", len(calls) == 4, str(calls))
        ok("1w 非重叠步长=5", all(step == 5 for _, _, w, step in calls if w == "1w"),
           str(calls))
        ok("3d 非重叠步长=3", all(step == 3 for _, _, w, step in calls if w == "3d"),
           str(calls))
        ok("样本带资产/市场", len(smp) == 4 and all(s.get("资产") and s.get("市场") for s in smp))
        ok("meta 标注 non_overlap", meta.get("non_overlap") is True and not errs)
        calls.clear()
        cal.collect_offline_samples([("600519", "a")], windows="1w", step=2, non_overlap=False)
        ok("allow-overlap 时步长=2", calls and calls[0][3] == 2, str(calls))
    finally:
        backtest.historical_backtest = _orig_hb

    print("[4/4] 向前样本读取 / 汇总报告 / 告警")
    tmpd = tempfile.mkdtemp(prefix="tz_cal_")
    outp = os.path.join(tmpd, "outcomes.jsonl")
    recs = [
        {"id": "O-1", "case": "C1", "method": "投资占验", "confidence": "高",
         "status": "adjudicated", "verdicts": ["命中"], "sim": False,
         "registered_at": "2026-11-02 10:00:00",
         "actual": "窗口期涨跌 +2.00%（期初 10.00 → 期末 10.20，口径：±1% 内为横盘）",
         "timing": {"text": "未来1周", "days": 5, "code": "600519", "market": "a",
                    "window": "1w", "direction": "偏涨", "明确方向": "看涨",
                    "降级": False, "registered_date": "2026-11-02"}},
        {"id": "O-2", "case": "C2", "method": "投资占验", "confidence": "中",
         "status": "adjudicated", "verdicts": ["未命中"], "sim": True,
         "registered_at": "2026-11-02 10:00:00",
         "actual": "窗口期涨跌 -2.00%（期初 10.00 → 期末 9.80，口径：±1% 内为横盘）",
         "timing": {"text": "未来1周", "days": 5, "code": "600519", "market": "a",
                    "window": "1w", "direction": "偏涨", "明确方向": "看涨",
                    "降级": False, "registered_date": "2026-11-02"}},
        {"id": "O-3", "case": "C3", "method": "投资占验", "confidence": "中",
         "status": "pending", "verdicts": [], "sim": False,
         "registered_at": "2026-11-03 10:00:00",
         "actual": "",
         "timing": {"text": "未来1周", "days": 5, "code": "600519", "market": "a",
                    "window": "1w", "direction": "震荡", "明确方向": "看跌",
                    "降级": True, "registered_date": "2026-11-03"}},
        {"id": "O-4", "case": "C4", "method": "投资占验", "confidence": "低",
         "status": "adjudicated", "verdicts": ["未命中"], "sim": False,
         "registered_at": "2026-11-04 10:00:00",
         "actual": "窗口期涨跌 -1.50%（期初 10.00 → 期末 9.85，口径：±1% 内为横盘）",
         "timing": {"text": "未来1周", "days": 5, "code": "000001", "market": "a",
                    "window": "1w", "direction": "偏涨", "registered_date": "2026-11-04"}},
        {"id": "O-5", "case": "C5", "method": "小六壬", "confidence": "中",
         "status": "adjudicated", "verdicts": ["命中"], "sim": False,
         "registered_at": "2026-11-04 10:00:00", "actual": "成",
         "timing": {"text": "本周"}},
    ]
    with open(outp, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    fs, fmeta = cal.load_forward_samples(outp)
    ok("向前只取投资占验已裁决", len(fs) == 2, str(len(fs)))
    ok("向前排除 sim 并统计 pending", fmeta.get("skipped_sim") == 1 and fmeta.get("pending") == 1,
       str({k: fmeta.get(k) for k in ("skipped_sim", "pending")}))
    s1 = next(s for s in fs if s.get("记录id") == "O-1")
    ok("向前解析涨跌幅与明确命中", s1["窗口期涨跌"] == 0.02 and s1["明确命中"] is True
       and s1["实际三态"] == "涨" and s1["置信"] == "高" and s1["降级"] is False,
       str(s1))
    s4 = next(s for s in fs if s.get("记录id") == "O-4")
    ok("旧记录缺明确方向 → 明确命中 None", s4["明确命中"] is None and s4["窗口期涨跌"] == -0.015,
       str(s4))

    rep = cal.summarize_calibration(fs, by="confidence,window", source="forward",
                                    protocol_id="TZ-CAL-TEST", meta=fmeta)
    ok("schema=touzi-calibration-v1", rep.get("schema") == cal.SCHEMA)
    ok("向前汇总样本数=2", rep.get("样本数") == 2)
    ok("分组含 confidence/window", set(rep.get("分组", {})) == {"confidence", "window"})
    ok("<30 条告警齐全", any("样本不足 30 条" in w for w in rep.get("警告", [])),
       str(rep.get("警告")))
    ok("JSON 可序列化", isinstance(json.dumps(rep, ensure_ascii=False, default=str), str))
    txt = cal.format_calibration(rep)
    ok("文本含schema/CI/警告", "touzi-calibration-v1" in txt and "95%CI" in txt and "样本不足 30" in txt)

    rep_empty = cal.summarize_calibration([], source="forward")
    ok("空池不报错且有告警", rep_empty.get("样本数") == 0
       and any("尚无真实后验样本" in w for w in rep_empty.get("警告", [])))
    ok("空池文本可输出", "无样本" in cal.format_calibration(rep_empty))

    rep_split = cal.summarize_calibration(mix, by="confidence", source="offline",
                                          split_spec="holdout:0.3")
    ok("带切分报告含 train/test", rep_split.get("切分", {}).get("type") == "holdout"
       and "train" in rep_split["切分"] and "test" in rep_split["切分"])
    rep_wf = cal.summarize_calibration(mix, by="window", source="offline",
                                       split_spec="walk-forward:3")
    ok("walk-forward 报告含 folds", len(rep_wf.get("切分", {}).get("folds") or []) == 3)

    n = len(CHECKS)
    passed = sum(CHECKS)
    print(f"\n投资校准评估 P0 回归：{passed}/{n} 通过")
    if passed != n:
        sys.exit(1)


if __name__ == "__main__":
    main()
