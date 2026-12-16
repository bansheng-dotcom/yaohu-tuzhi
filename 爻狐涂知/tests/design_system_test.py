# -*- coding: utf-8 -*-
"""设计系统接入回归：tokens/语义键/内容 IR/契约注入/组件级审计。"""
import io
import os
import re
import sys
import tempfile
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from util import design_system, report_ir, report, report_adapter, report_art, css_clean  # noqa: E402

FAILS = []


def ck(name, cond, detail=""):
    print(("  . " if cond else "  x ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def main():
    print("[1] 语义键归一化")
    ck("说白了→plain", design_system.normalize_label("说白了") == ("说白了", "plain"))
    ck("何时算错→counter", design_system.normalize_label("何时算错") == ("何时算错", "counter"))
    ck("对你而言→landing", design_system.normalize_label("对你而言") == ("对你而言", "landing"))
    ck("凭据→evidence", design_system.normalize_label("凭据") == ("凭据", "evidence"))
    ck("显式键优先", design_system.normalize_label("随便什么{landing}") == ("随便什么", "landing"))
    ck("白话→plain", design_system.normalize_label("白话") == ("白话", "plain"))
    ck("非法显式键忽略", design_system.normalize_label("x{bogus}")[0] == "x{bogus}")

    print("[2] _point_html 输出 data-key")
    html = report._point_html("<b>说白了{plain}</b>：hello")
    ck("data-key=plain", 'data-key="plain"' in html and 'data-k="说白了"' in html and "说白了{plain}" not in html, html)

    print("[3] 内容 IR")
    src = os.path.join(ROOT, "examples", "厚解读", "07_紫微_厚解读.md")
    md = open(src, encoding="utf-8").read()
    ir = report_ir.compile_content_ir("紫微", md)
    s = ir["summary"]
    ck("IR schema", s.get("schema") == "content-ir-v1")
    ck("IR 有章节与块", s.get("section_count", 0) >= 8 and s.get("block_count", 0) > 50, str(s))
    ck("IR 无硬错误", not s.get("errors"), str(s.get("errors")))
    ck("IR 有语义覆盖率", 0 <= s.get("semantic_coverage", -1) <= 1)

    print("[4] 渲染集成（紫微基线）")
    tmp = tempfile.mkdtemp(prefix="ds_test_")
    try:
        _m, h = report_adapter.emit_from_source("紫微", src, os.path.join(tmp, "zw"))
        out = open(h, encoding="utf-8").read()
        ck("注入设计系统样式标记", "design-system v1.0.0" in out)
        ck("body 带 data-ds-version", 'data-ds-version="1.0.0"' in out)
        from bs4 import BeautifulSoup as _BS
        _b = _BS(out, "html.parser").body
        ck("真实 body 带 data-shufa", _b.get("data-shufa") == "ziwei", str(_b.get("data-shufa")))
        ck("真实 body 带 data-ds-version/data-ds-art",
           _b.get("data-ds-version") == design_system.DS_VERSION and _b.get("data-ds-art") == "ziwei",
           str(dict(_b.attrs)))
        ck("契约样式注释未被注入改写", 'data-ds-art="' not in out[:out.find("</style>")])
        ck("含 IR meta", 'name="ir-schema"' in out and 'name="ir-semantic-coverage"' in out)
        ck("语义点带 data-key", len(re.findall(r'data-key="(?:plain|landing|counter|evidence|default)"', out)) > 50)
        rep = design_system.audit_html(out, "紫微")
        ck("设计系统审计通过", rep["ok"], str(rep.get("fails")))
        ck("Art 审计通过", report_art.audit(out).get("ok"))
        # 蓝图 + 必需组件
        ck("蓝图可解析", bool(design_system.blueprint_for("紫微")))
        # 20 术 blueprint 均存在
        miss_bp = [a for a in ("六爻", "梅花", "小六壬", "大六壬", "奇门", "八字", "紫微", "七政四余",
                               "金口诀", "择日", "风水", "投资占验", "太乙神数", "合婚", "射覆",
                               "失物寻人", "测字", "相术", "天文占", "其他")
                   if not design_system.blueprint_for(a)]
        ck("20 术蓝图齐全", not miss_bp, str(miss_bp))
        css_out = "".join(re.findall(r"<style[^>]*>(.*?)</style>", out, re.S))
        ck("渲染 CSS 无级联死声明", css_clean.scan(css_out)["dead_decls_total"] == 0,
           str(css_clean.scan(css_out)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("[6] CSS 级联清理")
    sample = """
/* keep-mark */
.a{color:red}
.a{color:blue}
.pad{padding:0!important;margin:1mm}
body .pad{padding:.4mm 2mm!important}
.r{border-radius:2mm}
*,*::before,*::after{border-radius:0!important}
@media (max-width:760px){.a{color:navy}}
"""
    cleaned, st = css_clean.clean_css(sample)
    ck("同选择器死声明已删", ".a{color:red}" not in cleaned and ".a{color:blue}" in cleaned, cleaned)
    ck("body 前缀 important 覆盖已删", "padding:0!important" not in cleaned and "margin:1mm" in cleaned, cleaned)
    ck("通配 important 覆盖已删", "border-radius:2mm" not in cleaned, cleaned)
    ck("注释与 @media 保留", "/* keep-mark */" in cleaned and "color:navy" in cleaned, cleaned)
    ck("清理后死声明为 0", css_clean.scan(cleaned)["dead_decls_total"] == 0, str(css_clean.scan(cleaned)))

    print("[5] 设计系统校验器")
    import subprocess
    p = subprocess.run([sys.executable, os.path.join(ROOT, "design-system", "tools", "validate_design_system.py")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ck("validate_design_system PASS", p.returncode == 0, (p.stdout or "")[-300:])

    print()
    if FAILS:
        print("FAILED:", len(FAILS), FAILS)
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
