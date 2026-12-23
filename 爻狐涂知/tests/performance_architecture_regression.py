# -*- coding: utf-8 -*-
"""性能与架构修复回归：惰性导入、语料异步同步、统一检索/派发、内容门下沉、预检合并等。

运行: python tests/performance_architecture_regression.py
"""
import ast
import io
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _common import Checker, bootstrap  # noqa: E402

ROOT = bootstrap()
LIB = os.path.join(ROOT, "scripts", "libs")
SCRIPTS = os.path.join(ROOT, "scripts")
CK = Checker()
check = CK.check
ck = CK.ck


def _sub_modules(code):
    """在干净子进程里跑代码，返回已加载模块名 sorted 列表（JSON）。"""
    p = subprocess.run([sys.executable, "-c", code], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        return None, p.stderr
    try:
        return json.loads(p.stdout.strip().splitlines()[-1]), ""
    except Exception:  # noqa: BLE001
        return None, p.stdout + p.stderr


def test_cast_lazy_imports():
    print("[F1] cast.py 顶层不再全量导入；按命令按需加载")
    code = (
        "import sys, json\n"
        "sys.path.insert(0, 'scripts')\n"
        "import cast\n"
        "heavy = [m for m in ('py_iztro','pandas','numpy','pan.ziwei_horoscope',"
        "'engines.taiyi.kintaiyi','pan.liuren','pan.xiaoliuren','pan.meihua') "
        "if m in sys.modules]\n"
        "print(json.dumps(heavy))\n"
    )
    mods, err = _sub_modules(code)
    if mods is None:
        check("import cast 子进程成功", False, err[-300:])
        return
    check("import cast 不加载重型/术法模块", mods, [])
    # 执行小六壬命令后：应加载 pan.xiaoliuren，但不加载 py_iztro / pandas / 太乙引擎
    code2 = (
        "import sys, io, json, contextlib\n"
        "sys.path.insert(0, 'scripts')\n"
        "import cast\n"
        "buf = io.StringIO()\n"
        "sys.argv = ['cast.py', 'xiaoliuren', '--time', '2026-10-07 10:00']\n"
        "with contextlib.redirect_stdout(buf):\n"
        "    cast.main()\n"
        "loaded = sorted(k for k in sys.modules if k.startswith(('pan.','judge.','engines.')))\n"
        "print(json.dumps({'heavy': [m for m in ('py_iztro','pandas','numpy',"
        "'engines.taiyi.kintaiyi','pan.liuren','pan.qimen','pan.bazi') if m in sys.modules],"
        "'xiaoliuren': 'pan.xiaoliuren' in sys.modules, 'out_len': len(buf.getvalue())}))\n"
    )
    info, err = _sub_modules(code2)
    if info is None:
        check("cast xiaoliuren 子进程成功", False, err[-300:])
        return
    check("小六壬仅加载所需模块（无 py_iztro/pandas/其它术法）", info["heavy"], [])
    check("小六壬实际已加载 pan.xiaoliuren", info["xiaoliuren"], True)
    check("小六壬有正常输出", info["out_len"] > 50, True)


def test_ziwei_horoscope_lazy():
    print("[F2] ziwei_horoscope 顶层不导入 py_iztro")
    code = (
        "import sys, json\n"
        "sys.path.insert(0, 'scripts/libs')\n"
        "import pan.ziwei_horoscope as z\n"
        "print(json.dumps({'iztro': 'py_iztro' in sys.modules, "
        "'tried': z._ASTRO_TRIED, 'has_mod': 'pythonmonkey' in sys.modules}))\n"
    )
    info, err = _sub_modules(code)
    if info is None:
        check("ziwei_horoscope 导入成功", False, err[-300:])
        return
    check("import ziwei_horoscope 未加载 py_iztro", info["iztro"], False)
    check("_astro() 尚未触发", info["tried"], False)


def test_data_lazy():
    print("[F3] data 包惰性导出：不触发 pandas/numpy")
    code = (
        "import sys, json\n"
        "sys.path.insert(0, 'scripts/libs')\n"
        "import data\n"
        "a = 'pandas' in sys.modules or 'numpy' in sys.modules\n"
        "try:\n"
        "    from data import backtest\n"
        "    b = 'pandas' in sys.modules or 'numpy' in sys.modules\n"
        "except ModuleNotFoundError:\n"
        "    b = None\n"
        "print(json.dumps({'after_data': a, 'after_backtest': b, "
        "'get_kline': callable(getattr(data, 'get_kline', None))}))\n"
    )
    info, err = _sub_modules(code)
    if info is None:
        check("data 包导入成功", False, err[-300:])
        return
    check("import data 不加载 pandas/numpy", info["after_data"], False)
    check("from data import backtest 不加载 pandas/numpy", info["after_backtest"] in (False, None), True)
    check("data.get_kline 惰性可用", info["get_kline"], True)


def test_taiyi_package_lazy():
    print("[F4] engines.taiyi 包初始化不再聚合导入 kintaiyi/config")
    code = (
        "import sys, json\n"
        "sys.path.insert(0, 'scripts/libs')\n"
        "from engines.taiyi.kinliuren import Liuren\n"
        "print(json.dumps({'kintaiyi': 'engines.taiyi.kintaiyi' in sys.modules, "
        "'config': 'engines.taiyi.config' in sys.modules, 'liuren': Liuren is not None}))\n"
    )
    info, err = _sub_modules(code)
    if info is None:
        check("engines.taiyi.kinliuren 导入成功", False, err[-300:])
        return
    check("导入 kinliuren 不加载 kintaiyi", info["kintaiyi"], False)
    check("导入 kinliuren 不加载 config", info["config"], False)
    check("kinliuren.Liuren 可用", info["liuren"], True)


def test_corpus_sync_nonblocking():
    print("[F5] txt_dir 热路径不等待同步")
    from util import corpus
    old = (corpus._CACHE, corpus._sync_cache, corpus._SYNC_STATE)
    tmp = tempfile.mkdtemp(prefix="yaohu_corpus_")
    cache_txt = os.path.join(tmp, "corpus", "国学czhengli", "txt")
    os.makedirs(cache_txt)
    io.open(os.path.join(cache_txt, "三命通会.txt"), "w", encoding="utf-8").write("占位\n")
    os.environ.pop("YAOHU_CORPUS", None)
    os.environ.pop("YAOHU_OFFLINE", None)
    os.environ["YAOHU_SYNC_TTL"] = "0"
    waited = {"n": 0}

    def slow_sync(_corpus):
        waited["n"] += 1
        time.sleep(0.5)
    try:
        corpus._CACHE = tmp
        corpus._sync_cache = slow_sync
        corpus._SYNC_STATE["thread"] = None
        t0 = time.time()
        got = corpus.txt_dir()
        dt = time.time() - t0
        check("txt_dir 返回缓存目录", got, cache_txt)
        check("txt_dir 不等后台同步（<0.2s）", dt < 0.2, True)
        time.sleep(0.05)
        check("后台线程已触发同步", waited["n"] >= 1, True)
    finally:
        corpus._CACHE, corpus._sync_cache, corpus._SYNC_STATE = old
        os.environ.pop("YAOHU_SYNC_TTL", None)


def test_unified_search():
    print("[F6] 统一检索层 corpus_search（线性 + FTS 优先）")
    from util import corpus_search, fts_index
    tmp = tempfile.mkdtemp(prefix="yaohu_search_")
    txt_dir = os.path.join(tmp, "txt")
    os.makedirs(txt_dir)
    with io.open(os.path.join(txt_dir, "[易藏] 示例书.txt"), "w", encoding="utf-8") as f:
        f.write("第一行\n伤官佩印，贵格\n第三行\n")
    rows = corpus_search.linear_search("伤官佩印", limit=5, root=txt_dir)
    check("线性检索命中行号", rows[0]["line"] if rows else None, 2)
    check("线性检索 ref", rows[0]["ref"] if rows else None, "示例书:2")
    check("线性检索 book", rows[0]["book"] if rows else None, "示例书")
    old_db = fts_index.DB
    try:
        db = os.path.join(tmp, "fts.db")
        info = fts_index.build(corpus=txt_dir, db=db)
        check("FTS 索引可建", info["文件数"], 1)
        fts_index.DB = db
        rows2 = corpus_search.search("伤官佩印", limit=5, root=txt_dir)
        check("FTS 优先路径命中", bool(rows2) and rows2[0]["line"] == 2, True)
        check("FTS 结果无 <b> 残留", ("<b>" in rows2[0]["text"]) if rows2 else True, False)
    finally:
        fts_index.DB = old_db
    # MCP 复用统一检索
    import mcp_server
    hits = mcp_server._search("伤官佩印", None, 5, txt_dir)
    check("MCP _search 复用统一检索", bool(hits) and hits[0]["ref"] == "示例书:2", True)
    bad = mcp_server._search("伤官佩印", None, 5, "")
    check("MCP 无语料目录时返回 error", bool(bad) and "error" in bad[0], True)


def test_gate_fcfv_lowered():
    print("[F8] 内容门下沉 gate.fcfv，report_adapter 不再依赖 tests 目录")
    from gate import fcfv
    from util import report_adapter
    src = io.open(os.path.join(SCRIPTS, "libs", "util", "report_adapter.py"),
                  encoding="utf-8").read()
    check("report_adapter 无 tests/fcfv_test 子进程引用", "fcfv_test" in src and "subprocess.run" in src, False)
    check("report_adapter 不含 _TESTS_DIR", "_TESTS_DIR" in src, False)
    tmp = tempfile.mkdtemp(prefix="yaohu_fcfv_")
    bad_draft = os.path.join(tmp, "bad.md")
    io.open(bad_draft, "w", encoding="utf-8").write("没有总表的内容\n")
    buf = io.StringIO()
    old = sys.stdout
    try:
        sys.stdout = buf
        rc = fcfv.main([bad_draft, "--strict"])
    finally:
        sys.stdout = old
    check("gate.fcfv 对无效底稿返回 1", rc, 1)
    # report_adapter._gate_content 应调用 gate.fcfv.main（不启子进程）
    man = os.path.join(tmp, "man.md")
    io.open(man, "w", encoding="utf-8").write("# 六爻 · 盘面骨架\n")
    called = {}

    def fake_main(argv=None):
        called["argv"] = list(argv or [])
        return 0
    old_main = fcfv.main
    try:
        fcfv.main = fake_main
        report_adapter._gate_content("六爻", bad_draft, skeleton=man)
    finally:
        fcfv.main = old_main
    check("_gate_content 进程内调用 gate.fcfv", called.get("argv", [None])[0], bad_draft)
    check("_gate_content 传 --strict --manifest", ("--strict" in called.get("argv", []) and "--manifest" in called.get("argv", [])), True)
    # CLI 包装仍可独立运行
    p = subprocess.run([sys.executable, os.path.join(HERE, "fcfv_test.py"), bad_draft],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    check("tests/fcfv_test.py CLI 包装仍可用", p.returncode, 1)


def test_dispatch_shared():
    print("[F13] 共享派发层 dispatch：时间解析与 MCP 术法调用")
    from util import dispatch
    check("parse_time 三种格式", bool(dispatch.parse_time("2026-10-07") and
                                    dispatch.parse_time("2026-10-07 10:00") and
                                    dispatch.parse_time("2026-10-07 10:00:05")), True)
    try:
        dispatch.parse_time("bad-time")
        check("非法时间抛 ValueError", False, True)
    except ValueError:
        check("非法时间抛 ValueError", True, True)
    import mcp_server
    r = mcp_server._cast("cast_meihua", {"time": "2026-10-07 10:00"})
    check("MCP cast_meihua 经共享派发返回盘面", r.get("schema"), "meihua-panfact-v1")
    r2 = mcp_server._cast("cast_xiaoliuren" if False else "cast_liuyao",
                          {"time": "2026-10-07 10:00", "seed": 20261212})
    check("MCP cast_liuyao 经共享派发返回盘面", r2.get("schema"), "liuyao-panfact-v1")


def test_preflight_shared():
    print("[F12] draft/zeri 预检共用 md_blocks 与共享 CLI")
    from util import draft_preflight as dp, zeri_preflight as zp, md_blocks, preflight_cli
    text = "# 标题\n\n## ① 盘面\n\n### 1.1 子节\n\n| 项 | 值 |\n|---|---|\n| a | b |\n\n## ② 下一章\n"
    check("block 结果一致", dp.block(text, r"^###\s+1\.1") == zp.block(text, r"^###\s+1\.1")
          == md_blocks.block(text, r"^###\s+1\.1"), True)
    check("tables 结果一致", dp.tables(dp.block(text, r"^###\s+1\.1")) ==
          zp.tables(zp.block(text, r"^###\s+1\.1")), True)
    check("常量由 md_blocks 提供", dp.HOUR_ZHI is md_blocks.HOUR_ZHI and
          zp.HOUR_ZHI is md_blocks.HOUR_ZHI, True)
    check("共享 CLI 模块可调用", callable(preflight_cli.run_draft) and callable(preflight_cli.run_zeri), True)


def test_htmlpan_single_liuren():
    print("[F14] htmlpan 仅保留一版 liuren_html，cast 不再顶层导入 htmlpan")
    src = io.open(os.path.join(SCRIPTS, "libs", "util", "htmlpan.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "liuren_html"]
    check("liuren_html 顶层定义恰为 1 个", len(names), 1)
    cast_src = io.open(os.path.join(SCRIPTS, "cast.py"), encoding="utf-8").read()
    tree2 = ast.parse(cast_src)
    top_imports = []
    for node in tree2.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            top_imports.append(ast.unparse(node))
    check("cast.py 顶层无 htmlpan/pan/judge import",
          any(("htmlpan" in x or "from pan" in x or "from judge" in x) for x in top_imports), False)


def test_audit_helpers():
    print("[F7/F8辅助] report_art/design_system 审计可复用 soup 且结果一致")
    from util import report_art, design_system
    from bs4 import BeautifulSoup
    samples = [
        "<html><body data-shufa='liuyao'><div class='page'><div class='brand-cover'></div>"
        "<p class='source-p point'>x</p></div></body></html>",
        "<html><body><div class='at-mosaic'><ul><li>裸列表</li></ul><table><tr><td>1</td></tr></table></div></body></html>",
    ]
    for i, html in enumerate(samples):
        soup = BeautifulSoup(html, "html.parser")
        a1 = report_art.audit(html)
        a2 = report_art.audit(html, soup=soup)
        a1.pop("inconsistent_blocks", None); a2.pop("inconsistent_blocks", None)
        check(f"report_art.audit 复用 soup 结果一致（样例{i+1}）", a1 == a2, True)
        d1 = design_system.audit_html(html, "六爻")
        d2 = design_system.audit_html(html, "六爻", soup=BeautifulSoup(html, "html.parser"))
        check(f"design_system.audit_html 复用 soup 结果一致（样例{i+1}）", d1 == d2, True)


def test_tests_infra():
    print("[F9/F10/F11] 测试公共模块、统一入口与 gray_gap 去硬编码")
    from _common import ROOT as CROOT, Checker as C2
    check("tests/_common 可用", CROOT, ROOT)
    c = C2()
    c.ck("x", True)
    check("Checker 计数", c.passed, 1)
    p = subprocess.run([sys.executable, os.path.join(HERE, "run_all.py"), "--list"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    check("run_all --list 可用", p.returncode, 0)
    check("run_all 列出 ci 分组", "[ci]" in p.stdout, True)
    gray = io.open(os.path.join(HERE, "gray_gap_test.py"), encoding="utf-8").read()
    check("gray_gap_test 无硬编码 D:\\卜算01 路径", "D:\\\\卜算01" in gray or "D:\\卜算01" in gray, False)
    check("gray_gap_test 支持环境变量额外目录", "YAOHU_GRAY_REPORT_DIR" in gray, True)
    zi = io.open(os.path.join(HERE, "ziwei_iztro_regression.py"), encoding="utf-8").read()
    check("ziwei_iztro_regression 顶层不再 import py_iztro",
          any(l.strip().startswith("from py_iztro") for l in zi.splitlines()[:24]), False)


def main():
    test_cast_lazy_imports()
    test_ziwei_horoscope_lazy()
    test_data_lazy()
    test_taiyi_package_lazy()
    test_corpus_sync_nonblocking()
    test_unified_search()
    test_gate_fcfv_lowered()
    test_dispatch_shared()
    test_preflight_shared()
    test_htmlpan_single_liuren()
    test_audit_helpers()
    test_tests_infra()
    sys.exit(CK.finish("结果"))


if __name__ == "__main__":
    main()
