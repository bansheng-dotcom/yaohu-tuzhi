# -*- coding: utf-8 -*-
"""投资占后验闭环：登记预测 + 到期自动拉行情回填四态裁决。

登记：占验带 --register 时，把方向预测写入当前工作区 `workplace/cases/outcomes.jsonl`（哈希锁，防事后改）。
回填：cast.py touzi-check 扫描到期的投资预测，拉真实行情计算窗口期涨跌，自动判定。

结构化字段（code/market/direction/days）存在 timing dict 里，回填时恢复；
timing 额外字段不影响 outcome 的结构校验（只要求 text 非空），也参与 pred_hash。
"""
import datetime as _dt
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))
_CASES = os.path.join(_ROOT, "cases")
if _CASES not in sys.path:
    sys.path.insert(0, _CASES)

import outcome  # noqa: E402
from data import get_kline  # noqa: E402

THRESHOLD = 0.01  # 方向判定阈值：窗口期 ±1% 以内视为横盘（部分命中）


def _window_days(window):
    from pan.touzi import WINDOWS
    return WINDOWS.get(window, WINDOWS["1w"])[1]


def register_prediction(pan, res, path=None, degraded=None):
    """从占验结果登记一条预测。返回 (rec_or_None, msg)。已登记过不报错，返回提示。

    timing 额外记录「明确方向」（看涨/看跌）与「降级」标记，供 touzi-calibrate 做
    明确涨跌命中率与置信度校准；旧记录缺这两项时向前统计会如实标为未知。
    """
    inp = pan["input"]
    code, market, window = inp["标的"], inp["市场"], inp["时间窗"]
    days = _window_days(window)
    direction = res.get("六爻", {}).get("direction", "震荡")
    confidence = "中"
    dc = res.get("数据交叉验证")
    if dc:
        if dc.get("boost"):
            confidence = "高"
        elif dc.get("degrade"):
            confidence = "低"
    case = f"TZ-{market}-{code}-{window}-{pan.get('fingerprint', '')[:10]}"
    pred_text = f"未来{inp['时间窗名']} {code}（{inp['市场名']}）方向「{direction}」"
    clear = res.get("明确方向") or ""
    if degraded is None:
        degraded = bool((res.get("交叉验证") or {}).get("degrade"))
    timing = {
        "text": inp["时间窗名"],
        "days": days,
        "code": code,
        "market": market,
        "window": window,
        "direction": direction,
        "明确方向": clear,
        "降级": bool(degraded),
        "registered_date": inp.get("占时", "")[:10],
    }
    try:
        rec = outcome.register(case, "投资占验", [{"text": pred_text}],
                               timing, confidence, path=path or outcome.PATH)
        return rec, f"已登记后验预测 {rec['id']}（到期自动回填，方向「{direction}」· 置信{confidence}）"
    except ValueError as e:
        return None, f"未登记后验预测：{e}"


def judge_outcome(pred_direction, window_pct):
    """根据预测方向与实际窗口期涨跌幅判定四态。window_pct 为小数（0.02 = +2%）。"""
    if window_pct is None:
        return "未知"
    if pred_direction == "偏涨":
        if window_pct > THRESHOLD:
            return "命中"
        if window_pct < -THRESHOLD:
            return "未命中"
        return "部分命中"
    if pred_direction == "偏跌":
        if window_pct < -THRESHOLD:
            return "命中"
        if window_pct > THRESHOLD:
            return "未命中"
        return "部分命中"
    # 震荡
    if abs(window_pct) <= THRESHOLD:
        return "命中"
    return "未命中"


def _window_pct(code, market, start_date, days):
    """按「登记日起连续 days 个交易日」拉行情，返回 (涨跌幅, 期初价, 期末价, 状态)。

    状态：ok / not_ready（交易日还不够，未到期）/ no_data（无行情或覆盖不足）。
    """
    r = get_kline(code, market, "daily", lookback_days=250)
    if not r["available"] or r["df"] is None or len(r["df"]) == 0:
        return None, None, None, "no_data"
    import pandas as pd
    df = r["df"]
    sd = pd.Timestamp(start_date)
    # 期初取登记日（含）之前最近一个交易日的收盘价；非交易日登记时回退到上一交易日
    hist = df[df["date"] <= sd]
    if len(hist) == 0:
        return None, None, None, "no_data"
    base = hist.iloc[-1]
    forward = df[df["date"] > base["date"]]
    if len(forward) < days:
        return None, None, None, "not_ready"
    end_row = forward.iloc[days - 1]
    open_price = float(base["close"])
    close_price = float(end_row["close"])
    if open_price == 0:
        return None, None, None, "no_data"
    return close_price / open_price - 1, open_price, close_price, "ok"


def auto_check(path=None):
    """扫描到期的投资预测，自动拉行情回填四态裁决。返回处理报告。"""
    path = path or outcome.PATH
    rows = outcome.load(path)
    report = {"scanned": 0, "filled": 0, "skipped": 0, "failed": 0, "details": []}
    for rec in rows:
        if rec.get("method") != "投资占验" or rec.get("status") != "pending":
            continue
        report["scanned"] += 1
        timing = rec.get("timing") or {}
        days = timing.get("days")
        reg_date = timing.get("registered_date") or (rec.get("registered_at") or "")[:10]
        if not days or not reg_date:
            report["skipped"] += 1
            report["details"].append(f"{rec['id']} 缺时间窗信息，跳过")
            continue
        try:
            start = _dt.datetime.strptime(reg_date, "%Y-%m-%d").date()
        except ValueError:
            report["skipped"] += 1
            continue
        code, market = timing.get("code"), timing.get("market")
        direction = timing.get("direction", "震荡")
        pct, open_p, close_p, status = _window_pct(code, market, start, days)
        if status == "not_ready":
            report["skipped"] += 1
            report["details"].append(f"{rec['id']} 未到期（交易日不足 {days} 个），跳过")
            continue
        if status == "no_data":
            # 临时拉取失败/数据暂缺不应写死为终局「未知」，保留 pending 以便下次重试
            report["skipped"] += 1
            report["details"].append(f"{rec['id']} 行情暂不可用或覆盖不足，保留待回填")
            continue
        verdict = judge_outcome(direction, pct)
        actual = (f"窗口期涨跌 {pct * 100:+.2f}%（期初 {open_p:.2f} → 期末 {close_p:.2f}，"
                  f"口径：±{THRESHOLD * 100:.0f}% 内为横盘）")
        try:
            outcome.fill(rec["id"], actual, [verdict], path=path)
            report["filled"] += 1
            report["details"].append(f"{rec['id']} {code} 回填：{verdict}")
        except ValueError as e:
            report["failed"] += 1
            report["details"].append(f"{rec['id']} 回填失败：{e}")
    return report


# ==================== 离线历史校准（确定性回放 · 对照真实窗口涨跌） ====================

def _to_three(direction):
    """五档方向 / 明确涨跌 → 四态裁决用的三态方向（偏涨 / 震荡 / 偏跌）。"""
    d = str(direction or "")
    if d in ("偏涨", "震荡偏强", "看涨"):
        return "偏涨"
    if d in ("偏跌", "震荡偏弱", "看跌"):
        return "偏跌"
    return "震荡"


def _clear_hit(clear, pct):
    """明确涨跌（看涨/看跌）的二元命中：看涨且收涨、看跌且收跌；平盘记未命中。"""
    if pct is None:
        return None
    if clear == "看涨":
        return pct > 0
    if clear == "看跌":
        return pct < 0
    return None


def _actual_three(pct, threshold=THRESHOLD):
    if pct > threshold:
        return "涨"
    if pct < -threshold:
        return "跌"
    return "横"


def _short_trend(closes, idx, fast=5, slow=10):
    """短周期客观趋势（只用 idx 之前、即 T-1 及更早的收盘，防未来函数）。

    · 多头：T-1 收盘 > MA5 > MA10 → 偏涨；
    · 空头：T-1 收盘 < MA5 < MA10 → 偏跌；
    · 其余 → 震荡；数据不足 slow 根 → 震荡（视同无趋势）。
    该字段只用于 P2 的「数据过滤 A/B」对照实验，不参与纯术数方向计算。
    """
    if idx < slow:
        return "震荡"
    prev = closes[:idx]
    c = prev[-1]
    ma_f = sum(prev[-fast:]) / fast
    ma_s = sum(prev[-slow:]) / slow
    if c > ma_f > ma_s:
        return "偏涨"
    if c < ma_f < ma_s:
        return "偏跌"
    return "震荡"


def summarize_samples(samples):
    """把样本汇总成命中率、有效命中率（部分命中折半）、明确涨跌命中率与基线对照。"""
    from collections import Counter
    n = len(samples or [])
    if not n:
        return {"样本": 0, "命中": 0, "部分命中": 0, "未命中": 0,
                "命中率": None, "有效命中率": None, "明确涨跌命中率": None,
                "实际分布": {}, "随机基线三态": round(1 / 3, 4),
                "多数类基线三态": None, "随机基线明确涨跌": 0.5}
    vc = Counter(s.get("三态裁决") for s in samples)
    hit, part, miss = vc.get("命中", 0), vc.get("部分命中", 0), vc.get("未命中", 0)
    graded = hit + part + miss
    clear_rows = [s for s in samples if s.get("明确命中") is not None]
    clear_hit = sum(1 for s in clear_rows if s.get("明确命中") is True)
    cls = Counter(s.get("实际三态") for s in samples if s.get("实际三态"))
    tot_cls = sum(cls.values()) or 1
    majority = max(cls.values()) / tot_cls if cls else None
    return {
        "样本": n,
        "命中": hit, "部分命中": part, "未命中": miss,
        "命中率": round(hit / graded, 4) if graded else None,
        "有效命中率": round((hit + 0.5 * part) / graded, 4) if graded else None,
        "明确涨跌命中率": round(clear_hit / len(clear_rows), 4) if clear_rows else None,
        "实际分布": dict(cls),
        "随机基线三态": round(1 / 3, 4),
        "多数类基线三态": round(majority, 4) if majority is not None else None,
        "随机基线明确涨跌": 0.5,
    }


def historical_backtest(code, market="a", windows=None, start=None, end=None,
                        step=3, threshold=THRESHOLD, hour=10):
    """离线历史校准：在历史交易日上用确定性指纹起卦，对照窗口期真实涨跌统计命中率。

    · 起卦走 `pan.touzi.cast_multi`（确定性指纹，不联网、不注入行情锚点），占时取该交易日 hour:00；
    · 涨跌用同一段真实 K 线事后对照：基期收盘 → 第 N 个交易日收盘（与 touzi-check 同口径）；
    · 方向取判定层的五档方向归一到三态（偏涨/震荡偏强→偏涨；偏跌/震荡偏弱→偏跌；震荡→震荡），
      按 ±threshold 判 命中/部分命中/未命中；同时统计「明确涨跌（看涨/看跌）」的二元命中率；
    · 基线：三态随机均匀基线 = 1/3、多数类基线（实际涨/跌/横最大占比）、明确涨跌随机基线 = 50%；
    · 样本不足 30 条时仍输出统计，但明确标注「准确率未知，仅供文化参考」。
    """
    import pandas as pd
    from pan import touzi as _pan_touzi
    from judge import touzi as _tj

    ws = _pan_touzi.normalize_windows(windows or "3d,1w,1m")
    span_days = 0
    if start:
        try:
            span_days = max(0, (_dt.date.today() - _dt.date.fromisoformat(start)).days)
        except ValueError:
            span_days = 0
    lookback = max(140, min(900, span_days + 160))
    r = get_kline(code, market, "daily", lookback_days=lookback)
    if not r.get("available") or r.get("df") is None or len(r["df"]) < 20:
        return {"ok": False, "reason": r.get("reason") or "行情数据不足（<20 根），无法做历史校准"}
    df = r["df"].reset_index(drop=True)
    df["date"] = pd.to_datetime(df["date"])
    max_need = max(_pan_touzi.WINDOWS[w][1] for w in ws)
    start_ts = pd.Timestamp(start) if start else None
    end_ts = pd.Timestamp(end) if end else None
    dates = list(df["date"])
    cand = []
    for i, d in enumerate(dates):
        if i + max_need >= len(df):
            continue
        if start_ts is not None and d < start_ts:
            continue
        if end_ts is not None and d > end_ts:
            continue
        cand.append((i, d))
    if not start_ts and not end_ts and len(cand) > 80:
        cand = cand[-80:]
    step = max(1, int(step or 1))
    cand = cand[::step]
    closes = [float(x) for x in df["close"].tolist()]
    samples, errors = [], []
    for idx, d in cand:
        dt = d.to_pydatetime().replace(hour=int(hour), minute=0, second=0, microsecond=0)
        try:
            mpan = _pan_touzi.cast_multi(code, market, ws, dt=dt, mode="auto", with_data=False)
            mres = _tj.judge_multi(mpan)
        except Exception as e:  # noqa: BLE001 — 单日异常跳过，不中断整轮回测
            errors.append(f"{d.strftime('%Y-%m-%d')}: {type(e).__name__}: {e}")
            continue
        row_by_w = {row["时间窗"]: row for row in mres["窗口"]}
        trend = _short_trend(closes, idx)
        for w in ws:
            n_days = _pan_touzi.WINDOWS[w][1]
            end_idx = idx + n_days
            if end_idx >= len(df):
                continue
            base, close_px = closes[idx], closes[end_idx]
            if not base:
                continue
            pct = close_px / base - 1
            row = row_by_w.get(w)
            if not row:
                continue
            three = _to_three(row.get("方向"))
            clear = row.get("明确方向") or ("看涨" if row.get("综合分", 0) > 0 else "看跌")
            # 前向波动（P2 风险信号实验用）：窗口内逐日绝对涨跌的平均值（只用收盘，防缺失）
            rets = []
            for t in range(idx + 1, end_idx + 1):
                if closes[t - 1]:
                    rets.append(abs(closes[t] / closes[t - 1] - 1.0))
            fwd_vol = round(sum(rets) / len(rets), 6) if rets else None
            risk_names = [str(x.get("signal") or x.get("信号") or "")
                          for x in (row.get("风险") or [])]
            samples.append({
                "日期": d.strftime("%Y-%m-%d"), "窗口": w, "窗名": row.get("窗名"),
                "方向": row.get("方向"), "明确方向": clear,
                "置信": row.get("置信"), "降级": bool(row.get("降级")),
                "评级": row.get("评级"), "综合分": row.get("综合分"),
                "六爻分": row.get("六爻分"),
                "三态方向": three, "窗口期涨跌": round(pct, 4),
                "三态裁决": judge_outcome(three, pct),
                "实际三态": _actual_three(pct, threshold),
                "明确命中": _clear_hit(clear, pct),
                "短周期趋势": trend,
                "风险信号": [x for x in risk_names if x],
                "前向波动": fwd_vol,
            })
    by_w = {}
    for w in ws:
        by_w[w] = summarize_samples([s for s in samples if s["窗口"] == w])
    overall = summarize_samples(samples)
    usable = len(samples) >= 30
    if not samples:
        return {"ok": False, "reason": "可用样本为 0（区间太短或数据不足），可放宽 --start/--end 或减小 --step",
                "errors": errors[:5]}
    return {
        "ok": True,
        "schema": "touzi-backtest-v1",
        "标的": str(code), "市场": market,
        "市场名": _pan_touzi.MARKETS.get(_pan_touzi.normalize_market(market), market),
        "窗口": ws, "窗口名": [_pan_touzi.WINDOW_SHORT.get(w, w) for w in ws],
        "起止": [samples[0]["日期"], samples[-1]["日期"]],
        "步长": step, "阈值": threshold, "占时": f"{int(hour):02d}:00",
        "数据来源": r.get("source"), "数据时间": str(df["date"].iloc[-1].date()),
        "总样本": len(samples), "可判": len(samples),
        "分窗": by_w, "总体": overall,
        "准确率可用": usable,
        "提示": ("" if usable else "样本不足 30 条：准确率未知，仅供文化参考。"),
        "样本": samples, "errors": errors[:10],
    }


def format_historical(rep):
    """历史校准报告 → 终端可读文本。"""
    if not rep.get("ok"):
        return f"【投资占验·历史校准】未能完成：{rep.get('reason')}"
    lines = [
        f"【投资占验·历史校准】{rep['标的']} · {rep['市场名']} · 窗口 {'/'.join(rep['窗口名'])}",
        f"  区间 {rep['起止'][0]} → {rep['起止'][1]}｜每 {rep['步长']} 个交易日取一点｜占时 {rep['占时']}"
        f"｜阈值 ±{rep['阈值'] * 100:.0f}%｜数据 {rep.get('数据来源')}（截至 {rep.get('数据时间')}）",
        "  口径：确定性指纹起卦（不注入行情），窗口期涨跌取基期收盘→第 N 个交易日收盘；"
        "三态=偏涨/震荡/偏跌，明确涨跌=看涨/看跌。",
        "",
        "  窗口        样本  命中  部分  未中  命中率   有效命中率  明确涨跌   多数类基线",
    ]

    def _pct(x):
        return f"{x * 100:.1f}%" if isinstance(x, (int, float)) else "—"

    for w in rep["窗口"]:
        s = rep["分窗"][w]
        name = _pan_touzi_short(w)
        lines.append(
            f"  {name:<10} {s['样本']:>4}  {s['命中']:>4}  {s['部分命中']:>4}  {s['未命中']:>4}  "
            f"{_pct(s['命中率']):>7}  {_pct(s['有效命中率']):>9}  {_pct(s['明确涨跌命中率']):>7}  "
            f"{_pct(s['多数类基线三态']):>7}")
    o = rep["总体"]
    lines.append(
        f"  {'合计':<10} {o['样本']:>4}  {o['命中']:>4}  {o['部分命中']:>4}  {o['未命中']:>4}  "
        f"{_pct(o['命中率']):>7}  {_pct(o['有效命中率']):>9}  {_pct(o['明确涨跌命中率']):>7}  "
        f"{_pct(o['多数类基线三态']):>7}")
    lines.append("")
    lines.append("  基线：三态随机乱猜 = 33.3%；多数类基线 = 实际涨/跌/横最大占比；明确涨跌随机 = 50%。")
    lines.append("  口径说明：本校准是离线回放（用历史占时重放指纹卦），只用于观察命中率是否明显高于基线，"
                 "不能替代 `--register` + `touzi-check` 的向前登记后验。")
    if not rep.get("准确率可用"):
        lines.append("  ⚠ 样本不足 30 条：准确率未知，仅供文化参考。")
    if rep.get("errors"):
        lines.append("  跳过：" + "；".join(rep["errors"][:3]))
    return "\n".join(lines)


def _pan_touzi_short(w):
    from pan.touzi import WINDOW_SHORT
    return WINDOW_SHORT.get(w, w)
