# -*- coding: utf-8 -*-
"""太乙引擎包：惰性导出 kintaiyi / config。

不在包初始化时导入子模块——`from engines.taiyi.kinliuren import Liuren`（大六壬）
不应连带加载整套太乙引擎（kintaiyi 2,554 行 + config 4,290 行）。
"""
import importlib

__all__ = ["kintaiyi", "config"]


def __getattr__(name):
    if name in __all__:
        mod = importlib.import_module("." + name, __name__)
        globals()[name] = mod
        return mod
    raise AttributeError("module %r has no attribute %r" % (__name__, name))
