# -*- coding: utf-8 -*-
"""三入口共享派发层：统一时间解析与术法 → 盘面事实层 JSON 的调用。

cast.py（命令行）、mcp_server.py（JSON-RPC）、api_server.py（HTTP）只需保留各自
协议适配，不再分别维护时间格式与术法派发表。排盘模块按 method 惰性导入。
"""
import contextlib
import datetime as _dt
import io

TIME_FORMATS = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d")


def parse_time(s):
    """解析时间字符串（三种格式）；空值返回 None；非法抛 ValueError。"""
    if not s:
        return None
    for fmt in TIME_FORMATS:
        try:
            return _dt.datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(f"时间格式不支持：{s}")


def quiet_call(fn, *args, **kwargs):
    """屏蔽排盘函数里的散文打印，只取返回值。"""
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args, **kwargs)


def load_pan(name):
    import importlib
    return importlib.import_module("pan." + name)


def cast_pan(method, p):
    """统一排盘派发：method 为术法名，p 为参数字典（缺省值由本函数补齐）。

    返回盘面事实层 JSON；未支持的方法或缺失必填参数抛 ValueError。
    """
    p = p or {}
    if method == "bazi":
        if not (p.get("y") and p.get("m") and p.get("d")):
            raise ValueError("bazi 需要 y/m/d")
        mod = load_pan("bazi_json")
        hh = 12 if p.get("h") is None else p.get("h")
        gender = 1 if p.get("gender") is None else p.get("gender")
        return mod.cast_json(p["y"], p["m"], p["d"], hh, p.get("mi") or 0,
                             p.get("ss") or 0, gender, lon=p.get("lon"))
    if method == "ziwei":
        if not (p.get("y") and p.get("m") and p.get("d") and p.get("h") is not None):
            raise ValueError("ziwei 需要 y/m/d/h")
        mod = load_pan("zhiwei")
        gender = 1 if p.get("gender") is None else p.get("gender")
        return {"schema": "ziwei-panfact-v1",
                **quiet_call(mod.cast, p["y"], p["m"], p["d"], p["h"], gender)}
    if method == "liuyao":
        mod = load_pan("liuyao")
        q = p.get("question") or "通用"
        ben, bian, dong, r = quiet_call(mod.cast, parse_time(p.get("time")),
                                        question=q, seed=p.get("seed"))
        return mod.pan_json(ben, bian, dong, r, q)
    if method == "qimen":
        mod = load_pan("qimen")
        return quiet_call(lambda: mod.pan_json(mod.cast(parse_time(p.get("time")))))
    if method == "liuren":
        mod = load_pan("liuren")
        return quiet_call(lambda: mod.pan_json(mod.cast(parse_time(p.get("time")))))
    if method == "meihua":
        mod = load_pan("meihua")
        if p.get("nums"):
            r = quiet_call(mod.cast_num, p["nums"])
        else:
            r = quiet_call(mod.cast_time, parse_time(p.get("time")))
        return mod.pan_json(r)
    if method == "xiaoliuren":
        mod = load_pan("xiaoliuren")
        d = quiet_call(mod.cast, parse_time(p.get("time")), full=True)
        return mod.pan_json(d["落宫"], d)
    if method == "jinkoujue":
        mod = load_pan("jinkoujue")
        return quiet_call(lambda: mod.pan_json(mod.cast(parse_time(p.get("time")))))
    if method == "taiyi":
        mod = load_pan("taiyi")
        return quiet_call(lambda: mod.pan_json(mod.cast(parse_time(p.get("time")))))
    if method == "qizheng":
        mod = load_pan("qizheng")
        return {"schema": "qizheng-panfact-v1", **mod.qizheng_pan(p.get("time"))}
    if method == "fengshui":
        mod = load_pan("fengshui")
        gender = "女" if p.get("gender") == 0 else "男"
        return mod.pan_json(mod.fengshui_pan(p.get("y") or 1990, p.get("direction"), gender))
    if method == "zeri":
        mod = load_pan("zeri")
        d = parse_time(p.get("time"))
        if d is not None:
            y, m, dd, h = d.year, d.month, d.day, d.hour
        else:
            n = _dt.datetime.now()
            y, m, dd, h = n.year, n.month, n.day, n.hour
        return mod.pan_json(mod.get_day_summary(y, m, dd, p.get("question") or "general", h))
    raise ValueError(f"未支持的方法：{method}")
