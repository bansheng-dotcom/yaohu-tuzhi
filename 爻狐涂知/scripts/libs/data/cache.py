# -*- coding: utf-8 -*-
"""行情本地缓存。与典籍语料缓存同级（~/.cache/yaohu-tuzhi/market）。

- 按 market + code + period 分片存 csv + meta.json
- TTL 默认 6 小时（环境变量 YAOHU_MARKET_TTL 秒，0=每次都重拉）
- load() 只返回未过期缓存；load_any() 忽略 TTL 用于网络失败降级
"""
import json
import os
import time

_CACHE_ROOT = os.environ.get("YAOHU_CACHE") or os.path.join(
    os.path.expanduser("~"), ".cache", "yaohu-tuzhi")
_CACHE_DIR = os.path.join(_CACHE_ROOT, "market")
TTL = int(os.environ.get("YAOHU_MARKET_TTL", "21600"))  # 6 小时


def _paths(code, market, period, lookback_days=None):
    os.makedirs(_CACHE_DIR, exist_ok=True)
    lb = f"_lb{int(lookback_days)}" if lookback_days is not None else ""
    key = f"{str(market).strip().lower()}_{str(code).strip().lower()}_{str(period).strip().lower()}{lb}"
    return (os.path.join(_CACHE_DIR, key + ".csv"),
            os.path.join(_CACHE_DIR, key + ".meta.json"))


def save(df, code, market, period, lookback_days=None):
    """写入缓存。df 须含 date 列。"""
    csv_path, meta_path = _paths(code, market, period, lookback_days)
    df.to_csv(csv_path, index=False, encoding="utf-8")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({"fetched_at": time.time(), "rows": int(len(df))}, f, ensure_ascii=False)


def load(code, market, period, ttl=None, lookback_days=None):
    """读取未过期缓存。返回 (df, meta) 或 (None, None)。"""
    ttl = TTL if ttl is None else ttl
    csv_path, meta_path = _paths(code, market, period, lookback_days)
    if not (os.path.exists(csv_path) and os.path.exists(meta_path)):
        return None, None
    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        if ttl > 0 and (time.time() - meta.get("fetched_at", 0)) > ttl:
            return None, None
        import pandas as pd
        df = pd.read_csv(csv_path, parse_dates=["date"])
        return df, meta
    except Exception:  # noqa: BLE001 — 损坏缓存当没有
        return None, None


def load_any(code, market, period, lookback_days=None):
    """降级用：忽略 TTL，只要有缓存文件就返回（标 stale=True）。"""
    csv_path, meta_path = _paths(code, market, period, lookback_days)
    if not os.path.exists(csv_path):
        return None, None
    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        import pandas as pd
        df = pd.read_csv(csv_path, parse_dates=["date"])
        meta["stale"] = True
        return df, meta
    except Exception:  # noqa: BLE001
        return None, None


def cache_dir():
    return _CACHE_DIR
