# -*- coding: utf-8 -*-
"""多术互参 20 术真实样例回归：解析 / 原盘嵌入 / 专项模板 / 成稿门禁 / 后验登记。"""
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import Checker, bootstrap  # noqa: E402

ROOT = bootstrap()

from util import cross_report  # noqa: E402

CK = Checker("20术·")
EX = os.path.join(ROOT, "examples", "html")
EXPECTED = {
    "01_六爻.html": "六爻", "02_梅花.html": "梅花易数", "03_小六壬.html": "小六壬",
    "04_大六壬.html": "大六壬", "05_奇门.html": "奇门遁甲", "06_八字.html": "八字",
    "07_紫微.html": "紫微斗数", "08_七政四余.html": "七政四余", "09_金口诀.html": "金口诀",
    "10_择日.html": "择日", "11_风水.html": "风水堪舆", "12_投资占验.html": "投资占验",
    "13_太乙神数.html": "太乙神数", "14_合婚.html": "合婚", "15_射覆.html": "射覆",
    "16_失物寻人.html": "失物寻人", "17_测字.html": "测字", "18_相术.html": "相术",
    "19_天文占.html": "天文占", "20_其他.html": "其他",
}


def _p(name):
    return os.path.join(EX, name)


def test_parse_all():
    parsed = {}
    for name, want in EXPECTED.items():
        r = cross_report.parse_source(_p(name))
        parsed[name] = r
        CK.check(f"{name} 术法识别", r["art"], want)
        CK.ck(f"{name} 评级", r["grade"] in ("上上", "上吉", "中高", "中上", "中平", "中下", "下平", "下下"),
              r["grade"])
        CK.ck(f"{name} 引文", len(r.get("quotes") or []) >= 1, str(r.get("quotes")))
        emb = r.get("embed") or {}
        CK.ck(f"{name} 原盘图/图鉴", bool(emb.get("figure")) or bool(emb.get("blocks")) or bool(r.get("no_pan_note")))
    CK.ck("梅花节奏三段", len(parsed["02_梅花.html"]["rhythm"]) == 3)
    CK.ck("小六壬节奏三段", len(parsed["03_小六壬.html"]["rhythm"]) == 3)
    CK.ck("八字命理专项", bool((parsed["06_八字.html"].get("lifetime") or {}).get("dayun")))
    CK.ck("投资五档摘要", bool(parsed["12_投资占验.html"].get("windows")))
    CK.ck("无盘术说明", bool(parsed["20_其他.html"].get("no_pan_note")) or
          bool((parsed["20_其他.html"].get("embed") or {}).get("blocks")))


def test_build_groups(tmp):
    combos = [
        ("一人事", ["01_六爻.html", "02_梅花.html", "03_小六壬.html"], ["xh-compare-board", "xh-fusion-board"]),
        ("二命理", ["06_八字.html", "07_紫微.html"], ["命理视角", "视角说明"]),
        ("三特殊", ["12_投资占验.html", "17_测字.html"], ["五档时间窗摘要", "视角说明"]),
    ]
    for label, files, needles in combos:
        res = cross_report.build([_p(f) for f in files], out_prefix=f"20术_{label}",
                                 allow_mismatch=True, gate=True)
        html = open(res["html"], encoding="utf-8").read()
        md = open(res["md"], encoding="utf-8").read()
        CK.ck(f"{label} 出报告", os.path.isfile(res["html"]) and os.path.isfile(res["md"]))
        CK.ck(f"{label} 门禁/体积", "<script" not in html and
              len(html.encode("utf-8")) <= cross_report.MAX_CROSS_HTML_BYTES)
        CK.ck(f"{label} 对照板", "xh-compare-board" in html and "xh-fusion-board" in html)
        CK.ck(f"{label} 证据锚点", "原文依据" in md and "分册锚点" in md)
        CK.ck(f"{label} 嵌入样式", 'id="xh-embed-css"' in html)
        for nd in needles:
            CK.ck(f"{label} 含「{nd}」", nd in md or nd in html)
        js = json.load(open(res["json"], encoding="utf-8"))
        CK.check(f"{label} JSON schema", js.get("schema"), "cross-report-v1")
        CK.ck(f"{label} JSON 无大字段", len(json.dumps(js, ensure_ascii=False)) < 200000)


def test_mcp_and_outcome(tmp):
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import mcp_server
    names = {t["name"] for t in mcp_server.TOOLS}
    CK.ck("MCP 暴露 cross_report", "cross_report" in names)
    CK.ck("MCP 暴露 cross_outcome", "cross_outcome" in names)
    resp = mcp_server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    CK.ck("MCP tools/list 正常", resp and len(resp["result"]["tools"]) >= 10)

    res = cross_report.build([_p("06_八字.html"), _p("07_紫微.html")],
                             out_prefix="20术_后验", allow_mismatch=True, gate=True)
    try:
        cross_report.record_outcome(res["json"], actual="x", verdict="乱填")
        CK.ck("非法 verdict 拒绝", False)
    except ValueError as e:
        CK.ck("非法 verdict 拒绝", "verdict" in str(e))
    out = cross_report.record_outcome(res["json"], actual="次日较顺", verdict="命中", note="回归测试")
    CK.ck("后验落盘", os.path.isfile(out["path"]))
    CK.check("后验 snapshot", out["record"]["fusion_verdict"],
             json.load(open(res["json"], encoding="utf-8"))["fusion"]["verdict"])
    line = open(out["path"], encoding="utf-8").read().strip().splitlines()[-1]
    CK.check("JSONL schema", json.loads(line)["schema"], "cross-outcome-v1")


def main():
    tmp = tempfile.mkdtemp(prefix="xh20_")
    old = os.environ.get("YAOHU_WORKPLACE")
    os.environ["YAOHU_WORKPLACE"] = os.path.join(tmp, "workplace")
    try:
        test_parse_all()
        test_build_groups(tmp)
        test_mcp_and_outcome(tmp)
    finally:
        if old is None:
            os.environ.pop("YAOHU_WORKPLACE", None)
        else:
            os.environ["YAOHU_WORKPLACE"] = old
        shutil.rmtree(tmp, ignore_errors=True)
    return CK.finish("多术互参 20 术真实样例回归")


if __name__ == "__main__":
    raise SystemExit(main())
