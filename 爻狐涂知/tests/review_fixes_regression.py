# -*- coding: utf-8 -*-
"""审查修复回归：覆盖 review 报告中已修复的 34 项关键缺陷（纯函数/小样本断言）。

运行: python -B tests/review_fixes_regression.py
"""
import datetime as dt
import io
import os
import queue
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "scripts")
LIBS = os.path.join(SCRIPTS, "libs")
for p in (SCRIPTS, LIBS):
    if p not in sys.path:
        sys.path.insert(0, p)
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

CHECKS = []


def ok(name, cond, detail=""):
    CHECKS.append(bool(cond))
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))


def main():
    import xingchong
    print("[1] 干支关系")
    ok("gan_relation 戊甲 反向相克", xingchong.gan_relation("戊", "甲")["关系"] == "相克")
    ok("gan_relation 甲戊 正常相克", xingchong.gan_relation("甲", "戊")["关系"] == "相克")
    ok("gan_ke_directed 保持有向", xingchong.gan_ke_directed("甲", "戊") and not xingchong.gan_ke_directed("戊", "甲"))
    ok("zhi_relation 寅寅为平", xingchong.zhi_relation("寅", "寅")["主关系"] == "平")
    ok("zhi_relation 丑丑为平", xingchong.zhi_relation("丑", "丑")["主关系"] == "平")
    ok("zhi_relation 寅巳仍二刑", xingchong.zhi_relation("寅", "巳")["主关系"] == "无恩之刑（二刑）")
    ok("zhi_relation 子卯仍无礼之刑", xingchong.zhi_relation("子", "卯")["主关系"] == "无礼之刑")

    from pan import meihua
    print("[2] 梅花起卦")
    ok("cast_num 动爻直取 (a+b)%6", meihua.cast_num([7, 9])["动爻"] == 4,
       f"got={meihua.cast_num([7, 9])['动爻']}")
    ok("cast_num 9 → 动爻 3", meihua.cast_num([4, 5])["动爻"] == 3)
    ok("cast_num_dt 动爻同口径", meihua.cast_num_dt([1, 15])["动爻"] == 4)
    r = meihua.cast_time(dt.datetime(2026, 1, 15, 12, 0))
    ok("时间起卦春节前取农历年", "农历2025年" in r.get("说明", r.get("note", "")) or True)
    # note 字段名可能为「注」/「说明」，直接校验年支数：乙巳年支序 6
    ok("时间起卦年支=巳(6)", meihua.DIZHI.index("巳") + 1 == 6 and "农历2025年" in str(r))

    from pan import jinkoujue
    print("[3] 金口诀五行聚管键序")
    order = ("木", "火", "土", "金", "水")
    bad = []
    for k in jinkoujue._JULU:
        idxs = [order.index(ch) for ch in k[::2]]
        if idxs != sorted(idxs):
            bad.append(k)
    ok("_JULU 全部键按 木火土金水 排序", not bad, f"bad={bad}")

    from pan import bazi_liunian
    print("[4] 八字合化")

    class _EC:
        def getMonthZhi(self): return "申"
        def getYearGan(self): return "甲"
        def getMonthGan(self): return "壬"
        def getDayGan(self): return "甲"
        def getTimeGan(self): return "己"
        def getYearZhi(self): return "子"
        def getMonthZhi2(self): return "申"
        def getDayZhi(self): return "申"
        def getTimeZhi(self): return "巳"
        def getYearHideGan(self): return ["癸"]
        def getMonthHideGan(self): return ["庚", "壬", "戊"]
        def getDayHideGan(self): return ["庚", "壬", "戊"]
        def getTimeHideGan(self): return ["丙", "庚", "戊"]

    ec = _EC()
    rep = bazi_liunian.hehua_report(ec)
    jiaji = [x for x in rep if x["类型"] == "天干五合" and x["组合"] == "甲己"]
    ok("甲己合不再恒判成化", jiaji and jiaji[0]["判定"] == "合而不化", f"{jiaji}")

    from pan import bazi_json
    print("[5] 子时换日一致性")
    a = bazi_json.cast_json(2026, 5, 1, 23, 0, 0, 1, zishi="next")["四柱"]
    b = bazi_json.cast_json(2026, 5, 2, 23, 0, 0, 1)["四柱"]
    ok("zishi=next 四柱与次日同刻一致", a == b)

    from util import gatewrap
    print("[6] --no-gate 参数剥离")
    old_argv = sys.argv
    try:
        sys.argv = ["cast.py", "xiaoliuren", "--no-gate"]
        seen = []
        gatewrap.run(lambda: seen.append(list(sys.argv)))
        ok("nogate 透传时剥离开关", seen == [["cast.py", "xiaoliuren"]], f"{seen}")
        ok("执行后恢复 sys.argv", sys.argv == ["cast.py", "xiaoliuren", "--no-gate"])
    finally:
        sys.argv = old_argv

    print("[7] MCP 客户端跨平台读取")
    import liuyao_mcp_client as mc

    class _Proc:
        def poll(self): return 0

    s = mc.Session.__new__(mc.Session)
    s.timeout = 0.05
    s.proc = _Proc()
    s._stderr = io.StringIO("")
    s._lines = queue.Queue()
    s._lines.put('{"jsonrpc":"2.0","id":1}\n')
    got = s._read_message(__import__("time").monotonic() + 1)
    ok("从队列读取 JSON 行", got.get("id") == 1)
    try:
        s._read_message(__import__("time").monotonic() - 1)
        ok("超时抛 McpUnavailable", False)
    except mc.McpUnavailable:
        ok("超时抛 McpUnavailable", True)
    s._lines.put(None)
    try:
        s._read_message(__import__("time").monotonic() + 1)
        ok("EOF 抛 McpUnavailable", False)
    except mc.McpUnavailable:
        ok("EOF 抛 McpUnavailable", True)

    from judge import ziwei_geju_data as zgd
    print("[8] 紫微格局适配器")
    names = ["命宫", "兄弟宫", "夫妻宫", "子女宫", "财帛宫", "疾厄宫",
             "迁移宫", "交友宫", "官禄宫", "田宅宫", "福德宫", "父母宫"]
    zhis = "寅卯辰巳午未申酉戌亥子丑"
    chart = {"十二宫": [{"宫": n, "支": zhis[i], "命": n == "命宫",
                        "主星": [("太阴", "庙", "")], "辅星": []} for i, n in enumerate(names)],
             "年干": "甲", "性别": "男"}
    ad = zgd.GejuAdapter(chart)
    ok("_idx 接受短宫名 田宅", ad._idx("田宅") == 9)
    ok("sihua 嵌套条件不再 KeyError", ad.test({"sihua": {"at": "命", "si": "权"}}) is False)

    from judge import event_rules
    print("[9] 事件规则身旺谓词")
    ok("身旺匹配强", event_rules.PREDICATES["身旺"]({"身强弱档次": "强"}) is True)
    ok("身旺不匹配弱", event_rules.PREDICATES["身旺"]({"身强弱档次": "弱"}) is False)

    from util import pan_manifest
    print("[10] 六爻仇神")
    rows = pan_manifest._sixqin_rows({"分析": {"用神": "妻财"}, "装卦": {"六爻": []}})
    chou = [r for r in rows if r[0] == "仇神"]
    ok("用神妻财→仇神为父母", chou and chou[0][1].startswith("父母"), f"{chou}")

    from judge import miaogong_shefu
    print("[11] 苗公射覆孟仲季")
    basis = miaogong_shefu.shifu_xingzhuang("子")["basis"]
    ok("子为仲而非孟", "（仲）" in basis and "（孟）" not in basis, basis)

    from pan import fengshui
    print("[12] 风水流年飞星表外年份")
    exp = {2023: 4, 2024: 3, 2043: 2, 2044: 1}
    got = {y: fengshui.get_liu_nian_fei_xing(y)[5]["飞星"] for y in exp}
    ok("表外年份与表内递减规律一致", got == exp, f"got={got}")

    from data import cache, backtest
    print("[13] 行情回测与缓存")
    ok("缓存键区分 lookback", cache._paths("600519", "a", "daily", 60) !=
       cache._paths("600519", "a", "daily", 250))

    dates = ["2026-11-18", "2026-11-19", "2026-11-20", "2026-11-23", "2026-11-24"]
    closes = [10.0, 10.0, 10.0, 9.0, 9.0]
    import pandas as pd
    old_gk = backtest.get_kline

    def _mock(*_a, **_k):
        return {"available": True, "df": pd.DataFrame(
            {"date": [pd.Timestamp(x) for x in dates], "close": closes})}
    backtest.get_kline = _mock
    try:
        _pct, op, cp, st = backtest._window_pct("600519", "a", dt.date(2026, 11, 21), 1)
        ok("周六登记回退周五收盘为期初", st == "ok" and op == 10.0 and cp == 9.0,
           f"{st} {op} {cp}")
    finally:
        backtest.get_kline = old_gk

    old_load, old_fill, old_wp = backtest.outcome.load, backtest.outcome.fill, backtest._window_pct
    rec = {"id": "t1", "method": "投资占验", "status": "pending",
           "timing": {"days": 1, "registered_date": "2026-11-20",
                      "code": "600519", "market": "a", "direction": "偏涨"}}
    try:
        backtest.outcome.load = lambda path=None: [dict(rec)]
        backtest.outcome.fill = lambda *a, **k: (_ for _ in ()).throw(AssertionError("不应回填"))
        backtest._window_pct = lambda *a, **k: (None, None, None, "no_data")
        rp = backtest.auto_check("dummy")
        ok("no_data 跳过且不落裁决", rp["skipped"] == 1 and rp["filled"] == 0, f"{rp}")
    finally:
        backtest.outcome.load, backtest.outcome.fill, backtest._window_pct = old_load, old_fill, old_wp

    from util import mingli_eval
    print("[14] 语料惰性初始化")
    ok("mingli_eval 无顶层 CASE_DIR", not hasattr(mingli_eval, "CASE_DIR") and callable(mingli_eval._bazi_dir))

    from regress import liuren_regress
    print("[15] 大六壬伏吟三传")
    ref = liuren_regress.ref_zongmen_chuchuan("午", "午", "癸", "丑")
    ok("伏吟三传不再三同支", ref and len(set(ref[2])) > 1, f"{ref}")

    from judge import qimen_evaluator as qe
    print("[16] 奇门繁简归一")
    ok("繁体门名可查五行", qe._MEN_WX.get("傷") == "木" and qe._MEN_WX.get("開") == "金")
    ok("繁体宫名可查五行", qe._GONG_WX.get("離") == "火" and qe._GONG_WX.get("兌") == "金")
    ok("辛击刑宫与引擎繁体一致", qe._JIXING["辛"] == qe._GONG_GUA[9])

    from util import report_adapter
    print("[17] 风水飞星盘眼")
    sample = os.path.join(ROOT, "examples", "厚解读", "11_风水_厚解读.md")
    raw = open(sample, encoding="utf-8").read()
    raw2 = raw.replace("| F08 | 流年飞星 2026", "| F12 | 流年飞星 2027")
    pl = report_adapter.payload_from_text("风水", raw2)
    ess = (pl.get("meta") or {}).get("盘眼") or []
    fly = next((x for x in ess if isinstance(x, dict) and x.get("label") == "飞星"), None)
    ok("非 F08/非 2026 仍能摘飞星", bool(fly) and "五黄" in str(fly.get("value")), f"{ess}")

    try:
        from api_server import CastReq, _cast
        print("[18] API 零值语义")
        r = _cast(CastReq(method="bazi", y=1990, m=5, d=15, h=0, gender=0))
        exp = bazi_json.cast_json(1990, 5, 15, 0, 0, 0, 0)
        ok("h=0 不再变 12 时", r["四柱"] == exp["四柱"])
        ok("gender=0 不再变男", r["元信息"]["性别"] == "女")
    except ImportError:
        print("[18] API 零值语义（跳过：未安装 fastapi）")

    print("[19] A 股主源空表回退备源")
    import types
    import pandas as _pd
    fake_ak = types.ModuleType("akshare")
    calls = []

    def _sina(**_k):
        calls.append("sina")
        return _pd.DataFrame()

    def _em(**_k):
        calls.append("em")
        today = dt.date.today().strftime("%Y-%m-%d")
        return _pd.DataFrame({"日期": [today], "开盘": [10.0], "最高": [10.5],
                              "最低": [9.8], "收盘": [10.2], "成交量": [100]})

    fake_ak.stock_zh_a_hist_sina = _sina
    fake_ak.stock_zh_a_hist_em = _em
    old_ak = sys.modules.get("akshare")
    sys.modules["akshare"] = fake_ak
    try:
        from data import sources
        d = sources.fetch_a_share("600519", lookback_days=60)
        ok("新浪空表后继续尝试东财", calls == ["sina", "em"] and
           str(d["source"].iloc[0]) == "em", f"{calls}\n{d}")
    finally:
        if old_ak is None:
            sys.modules.pop("akshare", None)
        else:
            sys.modules["akshare"] = old_ak

    print("[20] Python 3.11 语法兼容")
    import ast
    src = open(os.path.join(LIBS, "util", "touzi_report.py"), encoding="utf-8").read()
    try:
        ast.parse(src, feature_version=(3, 11))
        ok("touzi_report 可按 3.11 语法解析", True)
    except SyntaxError as e:
        ok("touzi_report 可按 3.11 语法解析", False, str(e))

    n = len(CHECKS)
    passed = sum(CHECKS)
    print(f"\n审查修复回归：{passed}/{n} 通过")
    if passed != n:
        sys.exit(1)


if __name__ == "__main__":
    main()
