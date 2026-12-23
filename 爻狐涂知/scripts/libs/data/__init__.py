# -*- coding: utf-8 -*-
"""行情数据层。统一入口 get_kline，上层不直接碰 akshare。

采用惰性导出（PEP 562）：导入 submodule（如 data.backtest）或 `import data`
不会连带加载 pandas/numpy 与整个数据层；只有真正读取下列名字时才加载对应模块。
"""
import importlib

_LAZY = {
    "get_kline": ("data.market_data", "get_kline"),
    "data_trend": ("data.indicators", "data_trend"),
    "snapshot": ("data.indicators", "snapshot"),
    "DataUnavailable": ("data.sources", "DataUnavailable"),
    "normalize_a_share_code": ("data.sources", "normalize_a_share_code"),
    "normalize_etf_code": ("data.sources", "normalize_etf_code"),
    "ROUTER": ("data.sources", "ROUTER"),
}

__all__ = list(_LAZY) + ["cache", "market_data", "indicators", "sources", "backtest"]


def __getattr__(name):
    if name in _LAZY:
        mod_name, attr = _LAZY[name]
        value = getattr(importlib.import_module(mod_name), attr)
        globals()[name] = value
        return value
    if name in ("cache", "market_data", "indicators", "sources", "backtest"):
        mod = importlib.import_module("data." + name)
        globals()[name] = mod
        return mod
    raise AttributeError("module 'data' has no attribute %r" % name)
