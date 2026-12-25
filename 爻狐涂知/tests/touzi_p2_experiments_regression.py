# -*- coding: utf-8 -*-
"""投资占验 · P2 实验回归：置信度校准 + 数据过滤 A/B（全 mock，不打网络）。

覆盖：
  1. Fisher 精确检验 / Cochran-Armitage 趋势 / McNemar 配对检验；
  2. confidence_experiment：成立 / 不成立 / 证据不足 + holdout 样本外判定；
  3. data_filter_experiment：B 有增量（归因行情过滤层）/ 无冲突证据不足 / 缺趋势字段；
  4. _short_trend：只用 T-1 及更早收盘，多头/空头/缠绕/数据不足；
  5. summarize_calibration(--experiment) 与 format 输出。
"""
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

from data import calibration as cal  # noqa: E402
from data import backtest  # noqa: E402
from pan import touzi as _pt  # noqa: E402

CHECKS = []


def ok(name, cond, detail=""):
    CHECKS.append(bool(cond))
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))


def _s(date="2026-11-02", conf="中", degraded=False, clear="看涨", clear_hit=True,
       verdict="命中", pct=0.02, actual="涨", three="偏涨", trend=None):
    s = {
        "日期": date, "窗口": "1w", "窗名": "1周", "资产": "600519", "市场": "a",
        "方向": three, "三态方向": three, "明确方向": clear,
        "置信": conf, "降级": degraded,
        "三态裁决": verdict, "窗口期涨跌": pct, "实际三态": actual,
        "明确命中": clear_hit,
    }
    if trend is not None:
        s["短周期趋势"] = trend
    return s


def _conf_block(n_per=10, hi=9, mid=6, lo=2, start=dt.date(2026, 1, 1), span_days=None):
    """生成 n_per 个 高/中/低 样本（每日期各一组）。"""
    out = []
    for i in range(n_per * (span_days or 1)):
        d = (start + dt.timedelta(days=i)).isoformat()
        for conf, hit_n in (("高", hi), ("中", mid), ("低", lo)):
            # 用 i % n_per 决定该组命中与否（前 hit_n 个命中）
            hit = (i % n_per) < hit_n
            out.append(_s(date=d, conf=conf, clear="看涨" if hit else "看跌",
                          clear_hit=hit, verdict="命中" if hit else "未命中",
                          pct=0.02 if hit else -0.02, actual="涨" if hit else "跌"))
    return out


def main():
    print("[1/5] 统计检验：Fisher / Cochran-Armitage / McNemar")
    p1 = cal.fisher_exact_two_sided(20, 0, 0, 20)
    p2 = cal.fisher_exact_two_sided(0, 20, 20, 0)
    ok("Fisher 极显著表 p<1e-6", p1 is not None and p1 < 1e-6, str(p1))
    ok("Fisher 转置对称", p1 == p2, f"{p1} vs {p2}")
    ok("Fisher 相同表 p=1", cal.fisher_exact_two_sided(5, 5, 5, 5) == 1.0)
    ca = cal.cochran_armitage_trend([
        {"score": 3, "hit": 80, "n": 100},
        {"score": 2, "hit": 50, "n": 100},
        {"score": 1, "hit": 20, "n": 100},
    ])
    ok("CA 上升趋势 z>0 p<0.001", ca["z"] and ca["z"] > 0 and ca["p"] < 0.001, str(ca))
    ca2 = cal.cochran_armitage_trend([
        {"score": 3, "hit": 20, "n": 100},
        {"score": 2, "hit": 50, "n": 100},
        {"score": 1, "hit": 80, "n": 100},
    ])
    ok("CA 反向趋势 z<0", ca2["z"] and ca2["z"] < 0, str(ca2))
    ca3 = cal.cochran_armitage_trend([
        {"score": 3, "hit": 50, "n": 100},
        {"score": 2, "hit": 50, "n": 100},
        {"score": 1, "hit": 50, "n": 100},
    ])
    ok("CA 无差异 p=1", abs((ca3["p"] or 0) - 1.0) < 1e-6, str(ca3))
    ok("CA 全 0 返回 None", cal.cochran_armitage_trend([{"score": 3, "hit": 0, "n": 10}])["p"] is None)
    pairs = [(False, True)] * 10
    mc = cal.mcnemar_from_pairs(pairs)
    ok("McNemar b=10,c=0,p≈0.001953",
       mc["b"] == 10 and mc["c"] == 0 and abs(mc["p"] - 0.001953) < 1e-4, str(mc))
    ok("McNemar 无差异 p=1", cal.mcnemar_from_pairs([(True, True), (False, False)])["p"] == 1.0)

    print("[2/5] 置信度校准实验（H1：高>中>低）")
    good = _conf_block()
    exp = cal.confidence_experiment(good)
    ok("结论=成立（显著）", "成立" in (exp.get("结论") or "") and exp.get("支持假设") is True,
       f"{exp.get('结论')} / {exp.get('理由')}")
    ok("分组含 高/中/低", {"高", "中", "低"} <= set((exp.get("分组") or {})))
    mt = exp.get("单调性检验") or {}
    ok("单调性 90% > 60% > 20%",
       mt.get("明确率_高") == 0.9 and mt.get("明确率_中") == 0.6 and mt.get("明确率_低") == 0.2,
       str(mt))
    ok("未切分时标注探索性", exp.get("评估集") == "all" and "探索性" in (exp.get("说明") or ""))
    ok("校准含 Brier/ECE", (exp.get("校准") or {}).get("Brier") is not None)

    bad = _conf_block(hi=3, mid=8, lo=2)
    exp_bad = cal.confidence_experiment(bad)
    ok("非单调 → 不成立", exp_bad.get("支持假设") is False and "不成立" in (exp_bad.get("结论") or ""),
       str(exp_bad.get("结论")))

    tiny = _conf_block(n_per=2)
    exp_tiny = cal.confidence_experiment(tiny)
    ok("每组<5 → 证据不足", exp_tiny.get("支持假设") is None and "证据不足" in (exp_tiny.get("结论") or ""))

    # 样本外：40 个日期，每日期各一组；测试集=最近 12 个日期（12/组）
    out_split = []
    start = dt.date(2026, 1, 1)
    for i in range(40):
        d = (start + dt.timedelta(days=i)).isoformat()
        if i < 28:
            pat = {"高": True, "中": True, "低": True}
        else:
            j = i - 28
            pat = {"高": j < 10, "中": j < 6, "低": j < 2}
        for conf in ("高", "中", "低"):
            hit = pat[conf]
            out_split.append(_s(date=d, conf=conf, clear="看涨" if hit else "看跌",
                                clear_hit=hit, verdict="命中" if hit else "未命中",
                                pct=0.02 if hit else -0.02, actual="涨" if hit else "跌"))
    exp_sp = cal.confidence_experiment(out_split, split_spec="holdout:0.3")
    ok("样本外只在测试集判定", exp_sp.get("评估集") == "test" and exp_sp.get("切分") == "holdout:0.3")
    ok("测试集每组 12 条", (exp_sp["分组"].get("高") or {}).get("明确样本") == 12,
       str((exp_sp["分组"].get("高") or {}).get("明确样本")))
    ok("测试集结论=成立（显著）", "成立" in (exp_sp.get("结论") or ""), f"{exp_sp.get('结论')} / {exp_sp.get('理由')}")
    ok("附带训练集对照", (exp_sp.get("训练集") or {}).get("总体") is not None)

    print("[3/5] 数据过滤 A/B 实验（预注册规则 B1）")
    conflict_samples = []
    for i in range(20):
        conflict_samples.append(_s(
            date=(dt.date(2026, 1, 1) + dt.timedelta(days=i)).isoformat(),
            conf="中", clear="看涨", clear_hit=False, verdict="未命中", pct=-0.02,
            actual="跌", three="偏涨", trend="偏跌"))
    for i in range(10):
        conflict_samples.append(_s(
            date=(dt.date(2026, 1, 21) + dt.timedelta(days=i)).isoformat(),
            conf="中", clear="看涨", clear_hit=True, verdict="命中", pct=0.02,
            actual="涨", three="偏涨", trend="偏涨"))
    fexp = cal.data_filter_experiment(conflict_samples)
    ok("样本数 30 / 冲突 20", fexp.get("样本数") == 30 and fexp.get("冲突数") == 20,
       f"{fexp.get('样本数')}/{fexp.get('冲突数')}")
    A = fexp.get("A（纯术数）") or {}
    B = fexp.get("B（术数+短周期趋势过滤）") or {}
    ok("A 明确命中率=10/30≈33.3%", abs((A.get("明确涨跌命中率") or 0) - 0.3333) < 0.001,
       str(A.get("明确涨跌命中率")))
    ok("B 明确命中率=100%", B.get("明确涨跌命中率") == 1.0, str(B.get("明确涨跌命中率")))
    ok("结论=B 有增量且归因行情过滤层",
       "有增量" in (fexp.get("结论") or "") and "行情过滤层" in (fexp.get("归因") or ""),
       f"{fexp.get('结论')} / {fexp.get('说明')}")
    ok("差异含 McNemar", (fexp.get("差异") or {}).get("McNemar_明确", {}).get("p") is not None)

    no_conflict = [dict(s, 短周期趋势=s["三态方向"]) for s in conflict_samples]
    fexp2 = cal.data_filter_experiment(no_conflict)
    ok("无冲突 → 证据不足", "证据不足" in (fexp2.get("结论") or ""), str(fexp2.get("结论")))
    no_trend = [dict(s) for s in conflict_samples]
    for s in no_trend:
        s.pop("短周期趋势", None)
    fexp3 = cal.data_filter_experiment(no_trend)
    ok("缺趋势字段 → 证据不足", "证据不足" in (fexp3.get("结论") or "")
       and "短周期趋势" in (fexp3.get("说明") or ""))
    small = cal.data_filter_experiment(conflict_samples[:12])
    ok("<30 条 → 证据不足", "证据不足" in (small.get("结论") or ""))

    print("[4/5] 短周期趋势 _short_trend（只用 T-1 及更早）")
    up = [10 + i * 0.5 for i in range(20)]
    ok("上升序列 → 偏涨", backtest._short_trend(up, 15) == "偏涨")
    down = [20 - i * 0.5 for i in range(20)]
    ok("下降序列 → 偏跌", backtest._short_trend(down, 15) == "偏跌")
    flat = [10.0] * 20
    ok("横盘 → 震荡", backtest._short_trend(flat, 15) == "震荡")
    ok("数据不足 10 根 → 震荡", backtest._short_trend(up, 5) == "震荡")
    # 不含未来：把 idx 之后的收盘改掉，趋势结果不变
    t1 = backtest._short_trend(up, 12)
    up2 = list(up)
    for k in range(12, 20):
        up2[k] = 999.0
    ok("不含未来函数（改动 idx 之后数据结果不变）", backtest._short_trend(up2, 12) == t1)

    print("[5/5] summarize(--experiment) 与文本输出")
    ok("parse_asset_specs 支持逗号字符串",
       cal.parse_asset_specs("600519:a,518880:etf") == [("600519", "a"), ("518880", "etf")],
       str(cal.parse_asset_specs("600519:a,518880:etf")))
    ok("parse_asset_specs 裸代码用默认市场",
       cal.parse_asset_specs(["000001"], default_market="etf") == [("000001", "etf")])
    rep = cal.summarize_calibration(good, by="confidence", source="offline",
                                    experiments="confidence,data-filter")
    ok("报告含 实验.confidence", "confidence" in (rep.get("实验") or {}))
    ok("报告含 实验.data_filter", "data_filter" in (rep.get("实验") or {}))
    ok("JSON 可序列化", isinstance(json.dumps(rep, ensure_ascii=False, default=str), str))
    txt = cal.format_calibration(rep)
    ok("文本含置信度校准实验", "实验 · 置信度校准" in txt and "结论：" in txt)
    ok("文本含数据过滤 A/B", "实验 · 数据过滤 A/B" in txt)
    try:
        cal.run_experiments(good, ["bad-name"])
        ok("未知实验报错", False)
    except ValueError:
        ok("未知实验报错", True)
    rep_bad = cal.summarize_calibration(good, experiments="bad-name")
    ok("未知实验记警告不崩", any("实验未执行" in w for w in rep_bad.get("警告", [])),
       str(rep_bad.get("警告")))

    print("[6/6] 风险信号 vs 前向波动实验 + 时家缓存")
    # 置换检验：完全分离时 p 很小且确定性
    with_v = [0.03] * 10
    without_v = [0.01] * 10
    pp = cal.permutation_mean_diff_p(with_v, without_v, n_perm=500, seed=42)
    ok("置换检验完全分离 p 很小", pp is not None and pp <= 0.005, str(pp))
    ok("置换检验确定性可复现", pp == cal.permutation_mean_diff_p(with_v, without_v, n_perm=500, seed=42))
    # 组样本不等时，置换统计量必须按各自组均值归一（曾把第二组错除 na+nb）
    a_big = [0.03] * 30
    b_small = [0.01] * 10
    pp_uneq = cal.permutation_mean_diff_p(a_big, b_small, n_perm=500, seed=42)
    ok("置换检验不等样本组 p 很小", pp_uneq is not None and pp_uneq <= 0.01, str(pp_uneq))
    pp_zero = cal.permutation_mean_diff_p([0.02] * 15, [0.02] * 25, n_perm=300, seed=42)
    ok("置换检验零差异 p≈1", pp_zero is not None and pp_zero >= 0.9, str(pp_zero))

    up_samples = []
    for i in range(20):
        up_samples.append({"前向波动": 0.03 + (i % 3) * 0.001, "风险信号": ["六冲之卦"]})
        up_samples.append({"前向波动": 0.01 + (i % 3) * 0.001, "风险信号": []})
    rv = cal.risk_volatility_experiment(up_samples, n_perm=500)
    ok("风险波动实验：部分成立", rv.get("结论") == "部分成立" and rv.get("支持假设") is True,
       f"{rv.get('结论')} / {rv.get('理由')}")
    t_lc = next(t for t in rv["检验"] if t["信号"] == "六冲之卦")
    ok("六冲组波动显著更高", "成立" in t_lc.get("结论", "") and t_lc.get("Bonferroni校正p", 1) < 0.05,
       str(t_lc))

    same_samples = []
    for i in range(20):
        same_samples.append({"前向波动": 0.02, "风险信号": list(cal.RISK_SIGNALS)})
        same_samples.append({"前向波动": 0.02, "风险信号": []})
    rv2 = cal.risk_volatility_experiment(same_samples, n_perm=500)
    ok("无差异（全部信号可检验）→ 不成立", rv2.get("结论") == "不成立"
       and rv2.get("支持假设") is False, f"{rv2.get('结论')} / {rv2.get('理由')}")
    rv3 = cal.risk_volatility_experiment([{"前向波动": 0.02} for _ in range(40)])
    ok("缺风险信号字段 → 证据不足", rv3.get("结论") == "证据不足")
    rv4 = cal.risk_volatility_experiment([{"风险信号": ["六冲之卦"]} for _ in range(40)])
    ok("缺前向波动字段 → 证据不足", rv4.get("结论") == "证据不足")
    rv5 = cal.risk_volatility_experiment(up_samples[:12], n_perm=200)
    ok("波动样本 <30 → 证据不足", rv5.get("结论") == "证据不足")

    # 时家五术缓存：同一占时（分钟）第二次直接命中，结果一致
    _pt.clear_shijia_cache()
    d0 = dt.datetime(2026, 12, 25, 10, 0)
    sj1 = _pt.cast_shijia(d0)
    i1 = _pt.shijia_cache_info()
    sj2 = _pt.cast_shijia(d0)
    i2 = _pt.shijia_cache_info()
    ok("首次全 miss", i1 == {"size": 1, "hits": 0, "misses": 1}, str(i1))
    ok("同占时第二次 hit 且结果相同", i2["hits"] == 1 and i2["misses"] == 1 and sj1 is sj2,
       str(i2))
    _pt.cast_shijia(d0 + dt.timedelta(minutes=1))
    i3 = _pt.shijia_cache_info()
    ok("不同分钟各自 miss", i3["misses"] == 2 and i3["size"] == 2, str(i3))
    _pt.clear_shijia_cache()

    n = len(CHECKS)
    passed = sum(CHECKS)
    print(f"\n投资 P2 实验回归：{passed}/{n} 通过")
    if passed != n:
        sys.exit(1)


if __name__ == "__main__":
    main()
