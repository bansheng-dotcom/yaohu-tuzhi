# -*- coding: utf-8 -*-
"""投资占验 · 校准评估（touzi-calibration-v1）。

定位
----
只做测量与统计，不改卦法方向规则：
  · 离线回放样本：复用 `backtest.historical_backtest`（确定性指纹起卦 + 真实窗口涨跌）；
  · 真实向前样本：读取 `workplace/cases/outcomes.jsonl` 中 method=投资占验 且非 sim 的记录；
  · 分桶（置信 / 降级 / 窗口 / 资产 / 市场 / 状态）；
  · 统计：三态命中率、有效命中率、明确涨跌命中率、多数类基线、
          95% Wilson 置信区间、二项检验 p 值（纯标准库，不依赖 scipy）、Brier / ECE；
  · 切分：`holdout:0.3`（按日期最近 30% 为测试）或 `walk-forward:K`；
  · 口径约定：
      - 置信概率映射在代码常量 `CONF_PROB` 中预注册（高 0.65 / 中 0.55 / 低 0.45 / 已降级 0.40 /
        未知 0.50），不依结果反推；修改映射必须走协议与版本记录；
      - 样本 <30 条强制告警「准确率未知，仅供文化参考」；
      - offline 与 forward 永远分栏，不合并分数；sim=true 的模拟样本不计入真实证据。

预注册协议模板见 `docs/投资占验_准确率与置信度升级方案.md` 附录 A。
"""
from __future__ import annotations

import datetime as _dt
import math
import os
import random
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))          # scripts/libs/data
_LIBS = os.path.dirname(_HERE)                              # scripts/libs
if _LIBS not in sys.path:
    sys.path.insert(0, _LIBS)
_SKILL_ROOT = os.path.dirname(os.path.dirname(_LIBS))       # 爻狐涂知
_CASES = os.path.join(_SKILL_ROOT, "cases")
if _CASES not in sys.path:
    sys.path.insert(0, _CASES)

SCHEMA = "touzi-calibration-v1"
BUNDLE_SCHEMA = "touzi-calibration-bundle-v1"

# 预注册的「置信 → 判对概率」映射（固定，不按结果反调）
CONF_PROB = {"高": 0.65, "中": 0.55, "低": 0.45, "已降级": 0.40, "未知": 0.50}

DISCLAIMER = ("本统计只描述历史回放 / 真实后验样本的实测频率，不构成投资建议；"
              "投资占验不承诺准确率，样本不足 30 条时准确率未知，仅供文化参考。")

MIN_SAMPLE = 30
RECOMMEND_SAMPLE = 100


# ==================== 统计工具（纯标准库） ====================

def wilson_ci(k, n, z=1.96):
    """命中率 k/n 的 Wilson 95% 置信区间；n=0 返回 (None, None)。"""
    k, n = int(k or 0), int(n or 0)
    if n <= 0:
        return (None, None)
    p = max(0.0, min(1.0, k / n))
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    lo = max(0.0, center - half)
    hi = min(1.0, center + half)
    return (round(lo, 4), round(hi, 4))


def binom_p_two_sided(k, n, p0):
    """精确二项检验双侧 p 值：P0 下出现不比你观测结果更可能的概率之和。n=0 返回 None。"""
    k, n = int(k or 0), int(n or 0)
    if n <= 0 or not (0.0 < p0 < 1.0):
        return None
    probs = [math.comb(n, i) * (p0 ** i) * ((1.0 - p0) ** (n - i)) for i in range(n + 1)]
    obs = probs[max(0, min(n, k))]
    return round(min(1.0, sum(pr for pr in probs if pr <= obs + 1e-12)), 6)


def _conf_key(sample):
    """样本的置信分组键：已降级优先，其次 高/中/低，缺省「未知」。"""
    if sample.get("降级"):
        return "已降级"
    c = sample.get("置信")
    return c if c in ("高", "中", "低") else "未知"


def _brier_ece(samples):
    """明确涨跌（看涨/看跌）的 Brier 与 ECE（按预注册映射，不按结果调参）。

    返回 (brier, ece, n)；无明确命中样本时返回 (None, None, 0)。
    """
    rows = [s for s in samples if s.get("明确命中") is not None]
    n = len(rows)
    if not n:
        return (None, None, 0)
    buckets = {}
    brier = 0.0
    for s in rows:
        key = _conf_key(s)
        p = CONF_PROB.get(key, 0.50)
        y = 1.0 if s.get("明确命中") else 0.0
        brier += (p - y) ** 2
        b = buckets.setdefault(key, {"n": 0, "p": 0.0, "y": 0.0})
        b["n"] += 1
        b["p"] += p
        b["y"] += y
    brier = round(brier / n, 6)
    ece = 0.0
    for b in buckets.values():
        pm = b["p"] / b["n"]
        ym = b["y"] / b["n"]
        ece += (b["n"] / n) * abs(ym - pm)
    return (brier, round(ece, 6), n)


def _majority_clear_baseline(samples):
    """明确涨跌的多数类基线：实际收涨 / 收跌 / 平盘的最大占比（按窗口期涨跌符号）。"""
    ups = downs = flats = 0
    for s in samples:
        pct = s.get("窗口期涨跌")
        if pct is None:
            continue
        if pct > 0:
            ups += 1
        elif pct < 0:
            downs += 1
        else:
            flats += 1
    tot = ups + downs + flats
    if not tot:
        return None
    return round(max(ups, downs, flats) / tot, 4)


def _stats_with_tests(samples):
    """在一组样本上输出：原 summarize_samples 全部字段 + CI / p 值 / 明确多数类基线 / Brier·ECE。"""
    from data import backtest  # 复用已测口径，避免平行计算

    st = backtest.summarize_samples(samples)
    graded = st["命中"] + st["部分命中"] + st["未命中"]
    clear_rows = [s for s in samples if s.get("明确命中") is not None]
    clear_n = len(clear_rows)
    clear_hit = sum(1 for s in clear_rows if s.get("明确命中") is True)
    lo, hi = wilson_ci(st["命中"], graded)
    clo, chi = wilson_ci(clear_hit, clear_n)
    brier, ece, _bn = _brier_ece(samples)
    st.update({
        "可判三态": graded,
        "命中率_CI95": [lo, hi],
        "p_vs_随机三态": binom_p_two_sided(st["命中"], graded, 1.0 / 3.0),
        "明确样本": clear_n,
        "明确命中数": clear_hit,
        "明确涨跌命中率_CI95": [clo, chi],
        "p_vs_随机明确": binom_p_two_sided(clear_hit, clear_n, 0.5),
        "多数类基线_明确": _majority_clear_baseline(samples),
        "Brier": brier,
        "ECE": ece,
    })
    return st


# ==================== 样本采集 ====================

def parse_asset_specs(specs, default_market="a"):
    """把 ['600519:a', '000001'] 或 '600519:a,000001' 解析成 [(code, market), ...]。"""
    if isinstance(specs, str):
        specs = [specs]
    out = []
    for raw in specs or []:
        for tok in str(raw).replace("，", ",").split(","):
            tok = tok.strip()
            if not tok:
                continue
            if ":" in tok:
                code, mk = tok.rsplit(":", 1)
                out.append((code.strip(), (mk.strip() or default_market)))
            else:
                out.append((tok, default_market))
    return out


def collect_offline_samples(assets, windows="1w", start=None, end=None,
                            step=3, non_overlap=True, hour=10, threshold=0.01):
    """收集离线回放样本（多标的 × 多窗口）。

    `non_overlap=True` 时，每个窗口的采样步长取 `max(step, 窗口交易日数)`，
    保证同一标的同一窗口不重叠；返回 (samples, errors, meta)。
    """
    from data import backtest
    from pan import touzi as _pt

    ws = _pt.normalize_windows(windows or "1w")
    samples, errors, steps = [], [], {}
    for code, market in assets:
        for w in ws:
            eff_step = max(1, int(step or 1))
            if non_overlap:
                eff_step = max(eff_step, int(_pt.WINDOWS[w][1]))
            try:
                rep = backtest.historical_backtest(
                    code, market, windows=w, start=start, end=end,
                    step=eff_step, threshold=threshold, hour=hour)
            except Exception as e:  # noqa: BLE001 — 单资产失败不中断整批判校
                errors.append(f"{code}:{market}:{w}: {type(e).__name__}: {e}")
                continue
            if not rep.get("ok"):
                errors.append(f"{code}:{market}:{w}: {rep.get('reason')}")
                continue
            for s in rep.get("样本") or []:
                s2 = dict(s)
                s2["资产"] = str(code)
                s2["市场"] = market
                samples.append(s2)
            steps[w] = eff_step
    samples.sort(key=lambda s: (str(s.get("日期") or ""), str(s.get("资产") or ""),
                                str(s.get("窗口") or "")))
    meta = {"windows": ws, "non_overlap": bool(non_overlap), "step_used": steps,
            "hour": hour, "threshold": threshold, "assets": len(assets),
            "errors": errors}
    return samples, errors, meta


def _is_after_close(rec):
    """A股/ETF 盘后登记判定（>=15:00）：仅作数据标注，不改变回填口径。"""
    timing = rec.get("timing") or {}
    market = (timing.get("market") if isinstance(timing, dict) else "") or ""
    if market not in ("a", "etf"):
        return False
    m = re.search(r"\b(\d{2}):(\d{2})", str(rec.get("registered_at") or ""))
    if not m:
        return False
    return (int(m.group(1)), int(m.group(2))) >= (15, 0)


def load_forward_samples(path=None):
    """读取真实向前后验样本（outcomes.jsonl）：排除 sim=true，区分 pending / 已裁决。

    返回 (samples, meta)。旧记录若 timing 中缺「明确方向」，`明确命中` 会为 None；
    `窗口期涨跌` 从 actual 文本解析（回填口径与 touzi-check 一致：窗口期涨跌 ±x.xx%）。
    附加数据标注：`注册时点`、`盘后登记`（A/ETF >=15:00）、`窗口天数`、`缺失明确方向`。
    """
    import outcome  # cases/outcome.py

    p = path or outcome.PATH
    rows = outcome.load(p) if os.path.exists(p) else []
    samples = []
    pending = skipped_sim = missing_clear = after_close = 0
    for rec in rows:
        if rec.get("method") != "投资占验":
            continue
        if rec.get("sim"):
            skipped_sim += 1
            continue
        if rec.get("status") != "adjudicated":
            pending += 1
            continue
        timing = rec.get("timing") or {}
        if not isinstance(timing, dict):
            continue
        verdicts = rec.get("verdicts") or []
        if not verdicts:
            continue
        verdict = verdicts[0]
        if verdict not in ("命中", "部分命中", "未命中"):
            continue
        pct = None
        m = re.search(r"窗口期涨跌\s*([+-]?\d+(?:\.\d+)?)%", str(rec.get("actual") or ""))
        if m:
            try:
                pct = float(m.group(1)) / 100.0
            except ValueError:
                pct = None
        actual_three = None
        clear_hit = None
        if pct is not None:
            actual_three = "涨" if pct > 0.01 else ("跌" if pct < -0.01 else "横")
            clear = timing.get("明确方向") or ""
            if clear in ("看涨", "看跌"):
                clear_hit = (clear == "看涨" and pct > 0) or (clear == "看跌" and pct < 0)
        if not (timing.get("明确方向") or ""):
            missing_clear += 1
        late = _is_after_close(rec)
        after_close += 1 if late else 0
        samples.append({
            "日期": timing.get("registered_date") or (rec.get("registered_at") or "")[:10],
            "窗口": timing.get("window") or "",
            "窗名": timing.get("text") or "",
            "窗口天数": timing.get("days"),
            "资产": timing.get("code") or "",
            "市场": timing.get("market") or "",
            "方向": timing.get("direction") or "",
            "明确方向": timing.get("明确方向") or "",
            "置信": rec.get("confidence") or "",
            "降级": bool(timing.get("降级")) if "降级" in timing else None,
            "注册时点": rec.get("registered_at") or "",
            "盘后登记": bool(late),
            "三态裁决": verdict,
            "窗口期涨跌": pct,
            "实际三态": actual_three,
            "明确命中": clear_hit,
            "记录id": rec.get("id"),
        })
    samples.sort(key=lambda s: (str(s.get("日期") or ""), str(s.get("资产") or ""),
                                str(s.get("窗口") or "")))
    meta = {"path": p, "pending": pending, "skipped_sim": skipped_sim,
            "total_records": len(rows), "missing_clear": missing_clear,
            "after_close": after_close}
    return samples, meta


# ==================== 向前样本进度（P1） ====================

def _business_days_elapsed(reg_date, today, market=""):
    """估算登记日到 today 已过的交易日数：加密按自然日；其余按工作日（不含登记日）。"""
    try:
        d = _dt.date.fromisoformat(str(reg_date)[:10])
    except ValueError:
        return None
    if today <= d:
        return 0
    if (market or "") == "crypto":
        return (today - d).days
    n, cur = 0, d
    while cur < today:
        cur += _dt.timedelta(days=1)
        if cur.weekday() < 5:
            n += 1
    return n


def forward_progress(path=None, today=None):
    """只读向前后验池进度（touzi-progress-v1）：已裁决/待到期/目标差距/数据体检。"""
    import outcome  # cases/outcome.py

    p = path or outcome.PATH
    rows = outcome.load(p) if os.path.exists(p) else []
    today = today or _dt.date.today()
    real = [r for r in rows if r.get("method") == "投资占验" and not r.get("sim")]
    sim_rows = [r for r in rows if r.get("method") == "投资占验" and r.get("sim")]
    pending = [r for r in real if r.get("status") == "pending"]
    adjud = []
    missing_clear = after_close = 0
    by_window, by_asset = {}, {}
    for r in real:
        if r.get("status") != "adjudicated":
            continue
        vs = r.get("verdicts") or []
        if not vs or vs[0] not in ("命中", "部分命中", "未命中"):
            continue
        adjud.append(r)
        t = r.get("timing") or {}
        w = (t.get("window") if isinstance(t, dict) else "") or "未知"
        a = (t.get("code") if isinstance(t, dict) else "") or "未知"
        by_window[w] = by_window.get(w, 0) + 1
        by_asset[a] = by_asset.get(a, 0) + 1
        if not (isinstance(t, dict) and t.get("明确方向")):
            missing_clear += 1
        if _is_after_close(r):
            after_close += 1
    pending_items = []
    for r in sorted(pending, key=lambda x: str((x.get("timing") or {}).get("registered_date") or "")):
        t = r.get("timing") or {}
        if not isinstance(t, dict):
            t = {}
        days = t.get("days")
        reg_date = t.get("registered_date") or (r.get("registered_at") or "")[:10]
        elapsed = _business_days_elapsed(reg_date, today, t.get("market"))
        remain = None
        if isinstance(days, int):
            remain = max(0, days - (elapsed or 0))
        pending_items.append({
            "id": r.get("id"), "资产": t.get("code") or "", "市场": t.get("market") or "",
            "窗口": t.get("window") or "", "登记日": reg_date, "窗口天数": days,
            "已过约交易日": elapsed, "剩余约交易日": remain, "估算": True,
        })
    n = len(adjud)
    targets = {"最低": MIN_SAMPLE, "建议": RECOMMEND_SAMPLE,
               "距最低还差": max(0, MIN_SAMPLE - n), "距建议还差": max(0, RECOMMEND_SAMPLE - n)}
    if n == 0:
        status = "尚无真实已裁决样本：准确率未知，仅供文化参考。"
    elif n < MIN_SAMPLE:
        status = "样本不足 30 条：准确率未知，仅供文化参考。"
    elif n < RECOMMEND_SAMPLE:
        status = "样本 30–99 条：可作初步观察，统计仍不稳定，不宜作为准确率定论。"
    else:
        status = "样本 ≥100 条：可做样本外校准评估（需按协议冻结切分与映射）。"
    warnings = []
    if sim_rows:
        warnings.append(f"已排除模拟样本 {len(sim_rows)} 条（sim=true 不计入真实证据）。")
    if missing_clear:
        warnings.append(f"有 {missing_clear} 条旧记录缺 timing.明确方向，明确命中率会少算这些样本（不反推）。")
    if after_close:
        warnings.append(f"有 {after_close} 条为 A/ETF 盘后登记（≥15:00）：基期取当日收盘，仅作数据标注。")
    pending_no_days = sum(1 for x in pending_items if not isinstance(x.get("窗口天数"), int))
    if pending_no_days:
        warnings.append(f"有 {pending_no_days} 条待到期记录缺窗口天数，无法估算剩余交易日。")
    if n < MIN_SAMPLE:
        next_step = ("继续在起盘时加 --register 登记、到期运行 touzi-check 回填；"
                     "进入真实池的样本达 30 条后再跑 touzi-calibrate --source forward 看分组统计。")
    elif n < RECOMMEND_SAMPLE:
        next_step = "继续积累到 ≥100 条，同时按预注册协议做 holdout / walk-forward 校准。"
    else:
        next_step = "按预注册协议做样本外校准（--split holdout:0.3 或 walk-forward:3），结论不显著则如实写未知。"
    return {
        "schema": "touzi-progress-v1",
        "generated_at": _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "path": p,
        "真实记录": len(real), "已裁决": n, "可判": n, "待到期": len(pending),
        "排除模拟": len(sim_rows),
        "目标": targets, "状态": status,
        "按窗口": by_window, "按资产": by_asset,
        "待到期明细": pending_items,
        "数据体检": {"盘后登记": after_close, "缺明确方向旧记录": missing_clear,
                     "已排除模拟": len(sim_rows)},
        "警告": warnings, "下一步": next_step,
        "免责": DISCLAIMER,
    }


def format_progress(rep):
    """向前样本进度 → 终端可读文本。"""
    t = rep.get("目标") or {}
    lines = [
        f"【投资占验·向前样本进度】schema={rep.get('schema')}",
        f"  真实后验：已裁决 {rep.get('已裁决', 0)} 条（可判 {rep.get('可判', 0)}）"
        f"｜待到期 {rep.get('待到期', 0)} 条｜排除模拟 {rep.get('排除模拟', 0)} 条",
        f"  目标：最低 {t.get('最低', MIN_SAMPLE)} 条（还差 {t.get('距最低还差', 0)}）"
        f"｜建议 {t.get('建议', RECOMMEND_SAMPLE)} 条（还差 {t.get('距建议还差', 0)}）",
        f"  状态：{rep.get('状态')}",
    ]
    if rep.get("按窗口"):
        lines.append("  按窗口：" + "｜".join(f"{k} {v} 条" for k, v in sorted(rep["按窗口"].items())))
    if rep.get("按资产"):
        lines.append("  按资产：" + "｜".join(f"{k} {v} 条" for k, v in sorted(rep["按资产"].items())))
    pend = rep.get("待到期明细") or []
    if pend:
        lines.append(f"  待到期（{len(pend)} 条，估算值，以 touzi-check 实际回填为准）：")
        for it in pend:
            lines.append(
                f"    · {it.get('id')} {it.get('资产')}（{it.get('市场')}）{it.get('窗口')} "
                f"登记 {it.get('登记日')}：已过约 {it.get('已过约交易日')} 交易日 / "
                f"需 {it.get('窗口天数')}（剩余约 {it.get('剩余约交易日')}）")
    dc = rep.get("数据体检") or {}
    lines.append(
        f"  数据体检：盘后登记 {dc.get('盘后登记', 0)} 条｜缺明确方向旧记录 "
        f"{dc.get('缺明确方向旧记录', 0)} 条｜已排除模拟 {dc.get('已排除模拟', 0)} 条")
    for w in rep.get("警告") or []:
        lines.append(f"  ⚠ {w}")
    lines.append(f"  下一步：{rep.get('下一步')}")
    lines.append(f"  免责：{rep.get('免责') or DISCLAIMER}")
    return "\n".join(lines)


# ==================== 分桶 / 切分 / 汇总 ====================

VALID_BUCKETS = ("confidence", "degraded", "window", "asset", "market", "regime")


def _bucket_key(sample, by):
    if by == "confidence":
        return _conf_key(sample)
    if by == "degraded":
        return "已降级" if sample.get("降级") else ("未降级" if sample.get("降级") is False else "未知")
    if by == "window":
        return sample.get("窗口") or sample.get("窗名") or "未知"
    if by == "asset":
        return sample.get("资产") or "未知"
    if by == "market":
        return sample.get("市场") or "未知"
    if by == "regime":
        return sample.get("状态") or "未标注"
    return "全部"


def bucket_stats(samples, by="confidence"):
    """按维度分组输出统计（含 CI / p 值 / 校准）。返回 {组名: stats}。"""
    if by not in VALID_BUCKETS:
        raise ValueError(f"未知分桶维度「{by}」，可选：{'/'.join(VALID_BUCKETS)}")
    groups = {}
    for s in samples or []:
        groups.setdefault(_bucket_key(s, by), []).append(s)
    return {k: _stats_with_tests(v) for k, v in sorted(groups.items())}


def split_samples(samples, spec):
    """按时间切分样本。

    spec：
      · `holdout:0.3`   —— 按日期排序，最近 30% 交易日作测试集（训练集只用于定映射）；
      · `walk-forward:3`—— 日期分成 4 段，滚动 3 折（第 i 折训练=前 i 段，测试=第 i+1 段）。
    返回 dict：{"type","train","test","folds"?,"dates"...}（样本列表，不合并统计）。
    """
    spec = str(spec or "").strip()
    if ":" not in spec:
        raise ValueError("切分格式应为 holdout:0.3 或 walk-forward:3")
    kind, val = spec.split(":", 1)
    kind = kind.strip().lower()
    dates = sorted({str(s.get("日期") or "") for s in samples or [] if s.get("日期")})
    if len(dates) < 2:
        raise ValueError("样本日期不足 2 个交易日，无法按时间切分")

    def _pick(date_set):
        return [s for s in samples if str(s.get("日期") or "") in date_set]

    if kind == "holdout":
        try:
            ratio = float(val)
        except ValueError:
            raise ValueError("holdout 比例应为 0~1 小数，如 holdout:0.3")
        if not (0.0 < ratio < 1.0):
            raise ValueError("holdout 比例应在 (0,1) 之间")
        cut = len(dates) - int(round(len(dates) * ratio))
        cut = max(1, min(len(dates) - 1, cut))
        train_dates, test_dates = set(dates[:cut]), set(dates[cut:])
        return {"type": "holdout", "ratio": ratio, "train": _pick(train_dates),
                "test": _pick(test_dates),
                "train_dates": [dates[0], dates[cut - 1]],
                "test_dates": [dates[cut], dates[-1]]}
    if kind == "walk-forward":
        try:
            k = int(val)
        except ValueError:
            raise ValueError("walk-forward 折数应为整数，如 walk-forward:3")
        if k < 1 or len(dates) < k + 1:
            raise ValueError(f"walk-forward 折数 {k} 与日期数 {len(dates)} 不匹配（至少需 {k + 1} 个交易日）")
        # 将日期尽量均分为 k+1 段
        blocks = []
        n = len(dates)
        for i in range(k + 1):
            lo = int(round(i * n / (k + 1)))
            hi = int(round((i + 1) * n / (k + 1)))
            blocks.append(dates[lo:hi])
        folds, test_all = [], []
        for i in range(1, k + 1):
            tr = {d for b in blocks[:i] for d in b}
            te = set(blocks[i])
            te_samples = _pick(te)
            test_all.extend(te_samples)
            folds.append({"fold": i, "train_n": len(_pick(tr)), "test_n": len(te_samples),
                          "train_dates": [blocks[0][0], blocks[i - 1][-1]],
                          "test_dates": [blocks[i][0], blocks[i][-1]]})
        return {"type": "walk-forward", "folds_n": k,
                "train": _pick({d for b in blocks[:-1] for d in b}),
                "test": test_all, "folds": folds}

    raise ValueError("切分类型只支持 holdout / walk-forward")


# ==================== P2 实验：置信度校准 / 数据过滤 A/B ====================

def fisher_exact_two_sided(a, b, c, d):
    """2×2 Fisher 精确检验双侧 p 值：表 [[a,b],[c,d]]；纯标准库。"""
    a, b, c, d = int(a), int(b), int(c), int(d)
    n = a + b + c + d
    row1, col1 = a + b, a + c
    if n <= 0:
        return None
    if row1 == 0 or row1 == n or col1 == 0 or col1 == n:
        return 1.0
    lo = max(0, row1 + col1 - n)
    hi = min(row1, col1)
    probs = {}
    for x in range(lo, hi + 1):
        probs[x] = math.comb(col1, x) * math.comb(n - col1, row1 - x) / math.comb(n, row1)
    obs = probs.get(a, 0.0)
    return round(min(1.0, sum(p for p in probs.values() if p <= obs + 1e-12)), 6)


def cochran_armitage_trend(groups):
    """Cochran-Armitage 趋势检验（正态近似双侧）。

    groups: [{"score": 3, "hit": 8, "n": 10}, ...]（score 越大代表置信越高）。
    返回 {"z": float|None, "p": float|None, "pbar": float|None}。
    """
    rows = [(float(g.get("score", 0)), int(g.get("hit", 0)), int(g.get("n", 0)))
            for g in groups or [] if int(g.get("n", 0)) > 0]
    N = sum(n for _, _, n in rows)
    X = sum(h for _, h, _ in rows)
    if N <= 0 or X <= 0 or X >= N:
        return {"z": None, "p": None, "pbar": round(X / N, 4) if N else None}
    pbar = X / N
    T, sw, sw2 = 0.0, 0.0, 0.0
    for w, h, n in rows:
        T += w * (h - n * pbar)
        sw += n * w
        sw2 += n * w * w
    var = pbar * (1.0 - pbar) * (sw2 - (sw * sw) / N)
    if var <= 0:
        return {"z": None, "p": None, "pbar": round(pbar, 4)}
    z = T / math.sqrt(var)
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return {"z": round(z, 4), "p": round(min(1.0, p), 6), "pbar": round(pbar, 4)}


def mcnemar_from_pairs(pairs):
    """配对 McNemar 精确检验：pairs=[(A_hit, B_hit), ...]。返回 {'b','c','p'}。"""
    b = sum(1 for a, bh in pairs if (not a) and bh)
    c = sum(1 for a, bh in pairs if a and (not bh))
    if b + c == 0:
        return {"b": b, "c": c, "p": 1.0}
    return {"b": b, "c": c, "p": binom_p_two_sided(min(b, c), b + c, 0.5)}


def _exp_verdict_confidence(groups):
    """按预注册假设 H1 判定：高 > 中 > 低（明确涨跌命中率）。"""
    for key in ("高", "中", "低"):
        g = groups.get(key)
        if not g or g.get("明确样本", 0) < 5:
            return {"支持假设": None, "结论": "证据不足",
                    "理由": f"「{key}」组明确涨跌样本不足 5 条（需每组 ≥5），无法检验单调性"}
    rh = groups["高"]["明确涨跌命中率"]
    rm = groups["中"]["明确涨跌命中率"]
    rl = groups["低"]["明确涨跌命中率"]
    ca = cochran_armitage_trend([
        {"score": 3, "hit": groups["高"]["明确命中数"], "n": groups["高"]["明确样本"]},
        {"score": 2, "hit": groups["中"]["明确命中数"], "n": groups["中"]["明确样本"]},
        {"score": 1, "hit": groups["低"]["明确命中数"], "n": groups["低"]["明确样本"]},
    ])
    a, n1 = groups["高"]["明确命中数"], groups["高"]["明确样本"]
    c, n2 = groups["低"]["明确命中数"], groups["低"]["明确样本"]
    fish = fisher_exact_two_sided(a, n1 - a, c, n2 - c)
    detail = {"明确率_高": rh, "明确率_中": rm, "明确率_低": rl,
              "趋势检验": ca, "高低组Fisher_p": fish}
    if not (rh is not None and rm is not None and rl is not None and rh > rm > rl):
        return {**detail, "支持假设": False, "结论": "不成立",
                "理由": "明确涨跌命中率未呈「高 > 中 > 低」单调"}
    if ca.get("p") is not None and ca["p"] < 0.05 and fish is not None and fish < 0.05:
        return {**detail, "支持假设": True, "结论": "成立（显著）",
                "理由": f"高>中>低 单调且 Cochran-Armitage p={ca['p']}、高低组 Fisher p={fish}"}
    return {**detail, "支持假设": None, "结论": "证据不足",
            "理由": f"方向单调但未达显著（趋势 p={ca.get('p')}，高低组 Fisher p={fish}）"}


def confidence_experiment(samples, split_spec=None):
    """P2 实验 A：置信度校准（高 > 中 > 低 是否成立；样本外优先）。

    · 有 split_spec 时只在测试集判定假设（训练集仅作对照展示），避免看结果调映射；
    · 无 split_spec 时全量评估并标注「探索性（未做样本外切分）」；
    · 结论只影响展示层置信标签口径，不改方向规则。
    """
    samples = list(samples or [])
    eval_samples, train_stats, eval_on, note = samples, None, "all", \
        "未做样本外切分：本结论仅探索性，需 holdout / walk-forward 验证。"
    if split_spec and samples:
        try:
            sp = split_samples(samples, split_spec)
            eval_samples = sp["test"]
            train_stats = _stats_with_tests(sp["train"])
            eval_on = "test"
            note = f"样本外：假设只在测试集判定（{split_spec}；训练集仅作对照）。"
        except Exception as e:  # noqa: BLE001
            note = f"切分失败（{e}），退回全量探索性评估。"
    groups = bucket_stats(eval_samples, "confidence") if eval_samples else {}
    v = _exp_verdict_confidence(groups)
    supported = v.get("支持假设")
    if supported is True:
        rec = "可保留 高/中/低 置信标签，并在报告中注明校准依据（样本外显著）；仍需持续用新样本复核。"
    else:
        rec = "展示层应标为「规则置信（未校准）」或合并等级，禁止宣传「高置信=更准」；不得按结果反调映射。"
    overall = _stats_with_tests(eval_samples)
    return {
        "实验": "置信度校准",
        "假设": "H1：明确涨跌命中率 高 > 中 > 低",
        "评估集": eval_on, "切分": split_spec or None,
        "样本数": len(eval_samples), "分组": groups,
        "校准": {"Brier": overall.get("Brier"), "ECE": overall.get("ECE"),
                 "置信概率映射": CONF_PROB},
        "训练集": {"样本数": None, "总体": train_stats} if train_stats is not None else None,
        "单调性检验": {k: v.get(k) for k in ("明确率_高", "明确率_中", "明确率_低",
                                            "趋势检验", "高低组Fisher_p")},
        "支持假设": supported,
        "结论": v.get("结论"), "理由": v.get("理由"),
        "建议": rec,
        "说明": note,
    }


def _three_of(sample):
    t = sample.get("三态方向") or sample.get("方向") or ""
    if t in ("偏涨", "偏跌", "震荡"):
        return t
    if t in ("震荡偏强", "看涨"):
        return "偏涨"
    if t in ("震荡偏弱", "看跌"):
        return "偏跌"
    return "震荡"


def data_filter_experiment(samples, min_n=30):
    """P2 实验 B：数据过滤 A/B 对照（预注册规则 B1，只测不改方向规则）。

    A：纯术数（现行）；B：若术数三态方向与「短周期趋势」（T-1 收盘 / MA5 / MA10）
       反向，则 B 的三态转「震荡」、明确方向跟随短周期趋势；其余与 A 相同。
    归因纪律：若 B 有增益，只能归因「行情过滤层」，不得宣传为术数准确率提升。
    """
    from data import backtest

    samples = list(samples or [])
    A_list, B_list, conflicts = [], [], 0
    trend_present = 0
    pairs_three, pairs_clear = [], []
    for s in samples:
        if s.get("三态裁决") not in ("命中", "部分命中", "未命中"):
            continue
        pct = s.get("窗口期涨跌")
        trend = s.get("短周期趋势")
        if trend in ("偏涨", "偏跌", "震荡"):
            trend_present += 1
        a_three = _three_of(s)
        a_clear = s.get("明确方向") or (
            "看涨" if a_three == "偏涨" else ("看跌" if a_three == "偏跌" else ""))
        a_verdict = s.get("三态裁决")
        a_clear_hit = s.get("明确命中")
        conflict = (trend in ("偏涨", "偏跌") and a_three in ("偏涨", "偏跌")
                    and trend != a_three)
        if conflict:
            conflicts += 1
            b_three = "震荡"
            b_clear = "看涨" if trend == "偏涨" else "看跌"
        else:
            b_three, b_clear = a_three, a_clear
        if pct is not None:
            b_verdict = backtest.judge_outcome(b_three, pct)
            if b_clear in ("看涨", "看跌"):
                b_clear_hit = (b_clear == "看涨" and pct > 0) or (b_clear == "看跌" and pct < 0)
            else:
                b_clear_hit = None
        else:
            b_verdict = a_verdict
            b_clear_hit = None
        a_copy = dict(s)
        a_copy.update({"三态方向": a_three, "三态裁决": a_verdict,
                       "明确方向": a_clear, "明确命中": a_clear_hit})
        b_copy = dict(s)
        b_copy.update({"三态方向": b_three, "三态裁决": b_verdict,
                       "明确方向": b_clear, "明确命中": b_clear_hit})
        A_list.append(a_copy)
        B_list.append(b_copy)
        pairs_three.append((a_verdict == "命中", b_verdict == "命中"))
        if a_clear_hit is not None and b_clear_hit is not None:
            pairs_clear.append((bool(a_clear_hit), bool(b_clear_hit)))
    A = _stats_with_tests(A_list)
    B = _stats_with_tests(B_list)
    mc_three = mcnemar_from_pairs(pairs_three)
    mc_clear = mcnemar_from_pairs(pairs_clear)
    delta = {
        "三态命中率差": round((B["命中率"] or 0) - (A["命中率"] or 0), 4)
        if A["命中率"] is not None and B["命中率"] is not None else None,
        "有效命中率差": round((B["有效命中率"] or 0) - (A["有效命中率"] or 0), 4)
        if A["有效命中率"] is not None and B["有效命中率"] is not None else None,
        "明确涨跌命中率差": round((B["明确涨跌命中率"] or 0) - (A["明确涨跌命中率"] or 0), 4)
        if A["明确涨跌命中率"] is not None and B["明确涨跌命中率"] is not None else None,
        "McNemar_三态": mc_three, "McNemar_明确": mc_clear,
    }
    n = len(A_list)
    if trend_present == 0:
        conclusion, detail = "证据不足", "样本缺「短周期趋势」字段（forward 记录不含行情特征；请用 offline 回放抽样评估）。"
    elif n < min_n:
        conclusion, detail = "证据不足", f"可判样本 {n} 条 < {min_n}，不构成实验结论。"
    elif conflicts == 0:
        conclusion, detail = "证据不足", "术数与短周期趋势无冲突样本，B 与 A 完全一致，无法检验过滤增量。"
    else:
        ac, bc = A["明确涨跌命中率"], B["明确涨跌命中率"]
        ae, be = A["有效命中率"], B["有效命中率"]
        p_clear = mc_clear.get("p")
        if (bc is not None and ac is not None and bc > ac and p_clear is not None
                and p_clear < 0.05 and (ae is None or be is None or be >= ae)):
            conclusion = "B 有增量（归因行情过滤层，非术数准确率提升）"
            detail = f"明确涨跌命中率 {_pct(ac)}→{_pct(bc)}，McNemar p={p_clear}，有效命中率不下降。"
        elif (bc is not None and ac is not None and bc < ac and p_clear is not None
              and p_clear < 0.05):
            conclusion = "B 变差，不启用"
            detail = f"明确涨跌命中率 {_pct(ac)}→{_pct(bc)}，McNemar p={p_clear}。"
        else:
            conclusion = "无显著增益（不启用）"
            detail = f"明确涨跌命中率 {_pct(ac)}→{_pct(bc)}，McNemar p={p_clear}；未达显著或未同时改善。"
    return {
        "实验": "数据过滤 A/B",
        "规则": "预注册 B1：术数三态方向与短周期趋势（T-1 收盘/MA5/MA10）反向时，"
                "三态转震荡、明确方向跟随短周期趋势；其余与 A 相同。",
        "样本数": n, "趋势可用": trend_present, "冲突数": conflicts,
        "A（纯术数）": A, "B（术数+短周期趋势过滤）": B,
        "差异": delta,
        "结论": conclusion, "说明": detail,
        "归因": "行情过滤层（非术数准确率；若启用需新样本复核）",
    }


RISK_SIGNALS = ("六冲之卦", "官鬼发动", "兄弟发动", "用神月破", "用神旬空", "应克世")
RISK_COMPOSITE = "任一风险信号"


def _median(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return None
    mid = n // 2
    return s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2.0


def permutation_mean_diff_p(a, b, n_perm=2000, seed=42):
    """置换检验（双侧）：两组均值差的双侧 p 值；确定性种子。"""
    if not a or not b:
        return None
    na, nb = len(a), len(b)
    obs = sum(a) / na - sum(b) / nb
    pool = list(a) + list(b)
    rng = random.Random(seed)
    ge = 0
    for _ in range(int(n_perm)):
        rng.shuffle(pool)
        d = sum(pool[:na]) / na - sum(pool[na:]) / nb
        if abs(d) >= abs(obs) - 1e-15:
            ge += 1
    return round((ge + 1) / (int(n_perm) + 1), 6)


def risk_volatility_experiment(samples, signals=RISK_SIGNALS, min_group=10, n_perm=2000):
    """预注册实验 C：风险信号 vs 前向波动（不预测涨跌方向）。

    H2：出现指定风险信号（六冲之卦 / 官鬼发动 / 兄弟发动 / 用神月破 / 用神旬空 / 应克世 /
    或任一风险信号）的样本，其「前向波动」（窗口期逐日 |涨跌幅| 的平均值）显著高于无信号组。
    检验：置换检验 2000 次双侧、确定性种子 42；7 项预注册比较做 Bonferroni 校正。
    """
    samples = list(samples or [])
    vol_rows = [s for s in samples if isinstance(s.get("前向波动"), (int, float))]
    risk_present = sum(1 for s in samples if "风险信号" in s)
    base = {
        "实验": "风险信号 vs 前向波动",
        "假设": "H2：风险信号组的前向波动显著高于无信号组",
        "样本数": len(samples), "波动可用": len(vol_rows),
        "口径": "前向波动 = 窗口期逐日 |涨跌幅| 的平均值（基期收盘→第 1..N 个交易日收盘）；"
                "置换检验 2000 次双侧、种子 42；6 个预注册信号 + 1 个复合信号做 Bonferroni 校正。",
        "归因": "若成立，仅表示「风险信号提示波动」，不是「预测涨跌方向」，不得宣传为准确率提升。",
    }
    if len(vol_rows) < MIN_SAMPLE or risk_present == 0:
        return {**base, "检验": [],
                "结论": "证据不足", "支持假设": None,
                "说明": "样本缺「前向波动」或「风险信号」字段，或波动可用样本不足 30 条"
                        "（forward 记录不含风险/波动特征；请用 offline 回放抽样评估）。"}
    tests = []
    for sig in tuple(signals) + (RISK_COMPOSITE,):
        if sig == RISK_COMPOSITE:
            with_v = [s["前向波动"] for s in vol_rows if s.get("风险信号")]
            without_v = [s["前向波动"] for s in vol_rows if not s.get("风险信号")]
        else:
            with_v = [s["前向波动"] for s in vol_rows if sig in (s.get("风险信号") or [])]
            without_v = [s["前向波动"] for s in vol_rows if sig not in (s.get("风险信号") or [])]
        rec = {"信号": sig, "有信号n": len(with_v), "无信号n": len(without_v)}
        if len(with_v) < min_group or len(without_v) < min_group:
            rec.update({"结论": "证据不足", "说明": f"每组需 ≥{min_group} 条"})
        else:
            ma = sum(with_v) / len(with_v)
            mb = sum(without_v) / len(without_v)
            p = permutation_mean_diff_p(with_v, without_v, n_perm=n_perm, seed=42)
            rec.update({
                "有信号均值": round(ma, 6), "无信号均值": round(mb, 6),
                "差值": round(ma - mb, 6), "置换p": p,
                "有信号中位": round(_median(with_v), 6),
                "无信号中位": round(_median(without_v), 6),
            })
        tests.append(rec)
    tested = [t for t in tests if t.get("置换p") is not None]
    k = len(tested) or 1
    for t in tested:
        adj = round(min(1.0, t["置换p"] * k), 6)
        t["Bonferroni校正p"] = adj
        if adj < 0.05 and t["差值"] > 0:
            t["结论"] = "成立（信号组波动更高）"
        elif adj < 0.05 and t["差值"] < 0:
            t["结论"] = "反向（信号组波动更低）"
        else:
            t["结论"] = "不显著"
    sig_up = [t["信号"] for t in tested
              if t.get("Bonferroni校正p", 1.0) < 0.05 and t.get("差值", 0) > 0]
    if not tested:
        supported, verdict = None, "证据不足"
        detail = "所有信号分组样本不足（每组需 ≥10 条）。"
    elif sig_up:
        supported, verdict = True, "部分成立"
        detail = (f"存在信号组前向波动显著更高：{'、'.join(sig_up)}"
                  f"（Bonferroni 校正 p<0.05）；仅离线样本，需向前/新区间复核。")
    elif len(tested) < len(tests):
        supported, verdict = None, "证据不足"
        detail = "部分信号分组样本不足，且已检验信号均不显著。"
    else:
        supported, verdict = False, "不成立"
        detail = "全部预注册风险信号均未显示显著更高的前向波动（Bonferroni 校正后）。"
    return {**base, "检验": tests, "支持假设": supported, "结论": verdict,
            "说明": detail, "多重检验": f"Bonferroni（{k} 项已检验信号）"}


def run_experiments(samples, names, split_spec=None):
    """按名称跑 P2 实验：confidence / data-filter / risk-volatility。返回 {name: report}。"""
    out = {}
    for raw in names or []:
        nm = str(raw).strip().lower()
        if not nm:
            continue
        if nm in ("confidence", "conf", "置信度", "置信度校准"):
            out["confidence"] = confidence_experiment(samples, split_spec=split_spec)
        elif nm in ("data-filter", "data_filter", "filter", "数据过滤", "数据过滤ab"):
            out["data_filter"] = data_filter_experiment(samples)
        elif nm in ("risk-volatility", "risk_volatility", "risk-vol", "风险波动", "风险信号波动"):
            out["risk_volatility"] = risk_volatility_experiment(samples)
        else:
            raise ValueError(f"未知实验「{raw}」，可选：confidence / data-filter / risk-volatility")
    return out or None


def format_experiments(exp):
    """P2 实验报告 → 可读文本。"""
    if not exp:
        return []
    lines = []
    c = exp.get("confidence")
    if c:
        lines.append("")
        lines.append(f"  【实验 · 置信度校准】评估集={c.get('评估集')}｜样本 {c.get('样本数', 0)} 条"
                     f"｜结论：{c.get('结论')}（支持假设={c.get('支持假设')}）")
        lines.append(f"    假设：{c.get('假设')}")
        for name, g in (c.get("分组") or {}).items():
            lines.append(
                f"    {str(name):<5} n={g.get('样本', 0):>3}｜明确命中率 {_pct(g.get('明确涨跌命中率'))}"
                f" CI {_ci_txt(g.get('明确涨跌命中率_CI95'))}｜三态命中率 {_pct(g.get('命中率'))}")
        mt = c.get("单调性检验") or {}
        ca = mt.get("趋势检验") or {}
        lines.append(f"    单调性：高 {_pct(mt.get('明确率_高'))} > 中 {_pct(mt.get('明确率_中'))}"
                     f" > 低 {_pct(mt.get('明确率_低'))}｜CA z={ca.get('z')} p={ca.get('p')}"
                     f"｜高低 Fisher p={mt.get('高低组Fisher_p')}")
        cal = c.get("校准") or {}
        lines.append(f"    校准：Brier {cal.get('Brier')}｜ECE {cal.get('ECE')}")
        lines.append(f"    理由：{c.get('理由')}")
        lines.append(f"    建议：{c.get('建议')}")
        if c.get("说明"):
            lines.append(f"    说明：{c.get('说明')}")
    f = exp.get("data_filter")
    if f:
        lines.append("")
        lines.append(f"  【实验 · 数据过滤 A/B】样本 {f.get('样本数', 0)} 条｜冲突 {f.get('冲突数', 0)} 条"
                     f"｜结论：{f.get('结论')}")
        lines.append(f"    规则：{f.get('规则')}")
        A, B = f.get("A（纯术数）") or {}, f.get("B（术数+短周期趋势过滤）") or {}
        lines.append(f"    A 纯术数：明确命中率 {_pct(A.get('明确涨跌命中率'))}｜三态命中率 {_pct(A.get('命中率'))}"
                     f"｜有效命中率 {_pct(A.get('有效命中率'))}")
        lines.append(f"    B 过滤层：明确命中率 {_pct(B.get('明确涨跌命中率'))}｜三态命中率 {_pct(B.get('命中率'))}"
                     f"｜有效命中率 {_pct(B.get('有效命中率'))}")
        d = f.get("差异") or {}
        lines.append(f"    差异：明确 {d.get('明确涨跌命中率差')}｜有效 {d.get('有效命中率差')}"
                     f"｜McNemar明确 p={(d.get('McNemar_明确') or {}).get('p')}")
        lines.append(f"    说明：{f.get('说明')}｜归因：{f.get('归因')}")
    rv = exp.get("risk_volatility")
    if rv:
        lines.append("")
        lines.append(f"  【实验 · 风险信号 vs 前向波动】波动可用 {rv.get('波动可用', 0)} 条"
                     f"｜样本 {rv.get('样本数', 0)} 条｜结论：{rv.get('结论')}（支持假设={rv.get('支持假设')}）")
        lines.append(f"    假设：{rv.get('假设')}")
        for t in rv.get("检验") or []:
            if t.get("置换p") is None:
                lines.append(f"    {t.get('信号'):<8} n={t.get('有信号n')}/{t.get('无信号n')}｜{t.get('结论')}"
                             f"（{t.get('说明','')}）")
            else:
                lines.append(
                    f"    {t.get('信号'):<8} n={t.get('有信号n')}/{t.get('无信号n')}"
                    f"｜均值 {t.get('有信号均值')} vs {t.get('无信号均值')}"
                    f"｜差 {t.get('差值')}｜置换p={t.get('置换p')}｜校正p={t.get('Bonferroni校正p')}"
                    f"｜{t.get('结论')}")
        lines.append(f"    说明：{rv.get('说明')}")
        lines.append(f"    口径：{rv.get('口径')}")
        lines.append(f"    归因：{rv.get('归因')}")
    return lines


def summarize_calibration(samples, by=("confidence", "window"), source="offline",
                          protocol_id="", meta=None, split_spec=None, progress=None,
                          experiments=()):
    """生成 touzi-calibration-v1 报告（总体 + 分桶 + 校准 + 切分 + 警示）。

    offline 与 forward 分栏由调用方决定；本函数只接受单一来源的样本列表。
    """
    samples = list(samples or [])
    if isinstance(by, str):
        by = [x.strip() for x in by.split(",") if x.strip()]
    by = [b for b in (by or []) if b in VALID_BUCKETS] or ["confidence"]
    meta = dict(meta or {})
    warnings = []
    n = len(samples)
    if n == 0:
        warnings.append("无样本：没有可统计的校准数据。")
    elif n < MIN_SAMPLE:
        warnings.append("样本不足 30 条：准确率未知，仅供文化参考。")
    elif n < RECOMMEND_SAMPLE:
        warnings.append("样本 30–99 条：统计仍不稳定，不宜作为准确率定论。")
    if source == "forward" and n == 0:
        warnings.append("尚无真实后验样本：请用 --register 登记、到期用 touzi-check 回填；sim=true 模拟样本不计入。")
    overall = _stats_with_tests(samples) if n else _stats_with_tests([])
    groups = {}
    for b in by:
        if n:
            groups[b] = bucket_stats(samples, b)
        else:
            groups[b] = {}
    split_info = None
    if split_spec and n:
        try:
            sp = split_samples(samples, split_spec)
            split_info = {
                "type": sp["type"],
                "train": _stats_with_tests(sp["train"]),
                "test": _stats_with_tests(sp["test"]),
                "train_dates": sp.get("train_dates"),
                "test_dates": sp.get("test_dates"),
            }
            if sp.get("folds"):
                split_info["folds"] = sp["folds"]
        except Exception as e:  # noqa: BLE001 — 切分参数错只记警告，不中断主报告
            warnings.append(f"切分未执行：{e}")
    exp_result = None
    if isinstance(experiments, str):
        exp_names = [x.strip() for x in experiments.split(",") if x.strip()]
    else:
        exp_names = [str(x).strip() for x in (experiments or []) if str(x).strip()]
    if exp_names:
        try:
            exp_result = run_experiments(samples, exp_names, split_spec=split_spec)
        except Exception as e:  # noqa: BLE001 — 实验参数错只记警告，不中断主报告
            warnings.append(f"实验未执行：{e}")
    return {
        "schema": SCHEMA,
        "generated_at": _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": source,
        "protocol_id": protocol_id or "",
        "样本数": n,
        "可判": overall.get("可判三态", 0),
        "总体": overall,
        "分组": groups,
        "校准": {
            "置信概率映射": CONF_PROB,
            "Brier": overall.get("Brier"),
            "ECE": overall.get("ECE"),
            "说明": "Brier/ECE 仅对「明确涨跌」样本计算；概率映射为预注册常量，不按结果反调。",
        },
        "切分": split_info,
        "实验": exp_result,
        "meta": meta,
        "进度": progress,
        "警告": warnings,
        "免责": DISCLAIMER,
        "样本": samples,
    }


# ==================== 文本输出 ====================

def _pct(v):
    return f"{v * 100:.1f}%" if isinstance(v, (int, float)) else "—"


def _ci_txt(ci):
    if not ci or ci[0] is None:
        return "—"
    return f"{ci[0] * 100:.1f}%~{ci[1] * 100:.1f}%"


def _p_txt(p):
    return f"{p:.4f}" if isinstance(p, (int, float)) else "—"


def format_calibration(rep):
    """校准报告 → 终端可读文本。"""
    if rep.get("schema") == BUNDLE_SCHEMA:
        parts = ["【投资占验·校准报告（offline / forward 分栏，不合并）】"]
        if rep.get("offline"):
            parts.append("")
            parts.append("—— 离线回放（offline）——")
            parts.append(format_calibration(rep["offline"]))
        if rep.get("forward"):
            parts.append("")
            parts.append("—— 真实向前后验（forward）——")
            parts.append(format_calibration(rep["forward"]))
        return "\n".join(parts)
    lines = [
        f"【投资占验·校准报告】schema={rep.get('schema')}｜source={rep.get('source')}"
        f"｜protocol={rep.get('protocol_id') or '未填写'}｜样本 {rep.get('样本数', 0)} 条",
        f"  生成时间 {rep.get('generated_at')}｜口径：三态±1% 四态裁决；明确涨跌=看涨收涨/看跌收跌（平盘未中）。",
    ]
    if rep.get("进度"):
        pg = format_progress(rep["进度"])
        lines.append("  —— 向前样本进度 ——")
        lines.extend("  " + ln for ln in pg.splitlines())
    o = rep.get("总体") or {}
    lines += [
        "",
        "  【总体】",
        f"    三态命中率 {_pct(o.get('命中率'))}（{o.get('命中', 0)}/{o.get('可判三态', 0)}，"
        f"部分命中 {o.get('部分命中', 0)}）95%CI {_ci_txt(o.get('命中率_CI95'))} "
        f"p(vs 1/3)={_p_txt(o.get('p_vs_随机三态'))}",
        f"    有效命中率 {_pct(o.get('有效命中率'))}｜明确涨跌命中率 {_pct(o.get('明确涨跌命中率'))}"
        f"（{o.get('明确命中数', 0)}/{o.get('明确样本', 0)}）95%CI {_ci_txt(o.get('明确涨跌命中率_CI95'))} "
        f"p(vs 50%)={_p_txt(o.get('p_vs_随机明确'))}",
        f"    基线：随机三态 33.3%｜多数类三态 {_pct(o.get('多数类基线三态'))}｜随机明确 50%"
        f"｜多数类明确 {_pct(o.get('多数类基线_明确'))}",
        f"    校准：Brier {o.get('Brier') if o.get('Brier') is not None else '—'}"
        f"｜ECE {o.get('ECE') if o.get('ECE') is not None else '—'}"
        f"｜映射 {rep.get('校准', {}).get('置信概率映射')}",
    ]
    for b, groups in (rep.get("分组") or {}).items():
        lines.append("")
        lines.append(f"  【按 {b} 分组】")
        if not groups:
            lines.append("    （无样本）")
            continue
        lines.append("    组别      样本  命中 部分 未中  命中率  95%CI             明确命中率 95%CI             p(明确)")
        for name, s in groups.items():
            lines.append(
                f"    {str(name):<9} {s.get('样本', 0):>4}  {s.get('命中', 0):>4}  {s.get('部分命中', 0):>4}"
                f"  {s.get('未命中', 0):>4}  {_pct(s.get('命中率')):>6}  {_ci_txt(s.get('命中率_CI95')):<16}"
                f"  {_pct(s.get('明确涨跌命中率')):>8}  {_ci_txt(s.get('明确涨跌命中率_CI95')):<16}"
                f"  {_p_txt(s.get('p_vs_随机明确')):>7}")
    sp = rep.get("切分")
    if sp:
        lines.append("")
        lines.append(f"  【按时间切分：{sp.get('type')}】")
        for name in ("train", "test"):
            s = sp.get(name) or {}
            lines.append(
                f"    {name:<5} 样本 {s.get('样本', 0):>4}｜三态命中率 {_pct(s.get('命中率'))} "
                f"95%CI {_ci_txt(s.get('命中率_CI95'))}｜明确命中率 {_pct(s.get('明确涨跌命中率'))} "
                f"95%CI {_ci_txt(s.get('明确涨跌命中率_CI95'))}")
        if sp.get("folds"):
            for f in sp["folds"]:
                lines.append(f"    fold {f.get('fold')}: train {f.get('train_n')} / test {f.get('test_n')} "
                             f"({f.get('test_dates')})")
    exp_lines = format_experiments(rep.get("实验"))
    if exp_lines:
        lines.extend(exp_lines)
    warns = rep.get("警告") or []
    if warns:
        lines.append("")
        for w in warns:
            lines.append(f"  ⚠ {w}")
    lines.append(f"  免责：{rep.get('免责') or DISCLAIMER}")
    return "\n".join(lines)
