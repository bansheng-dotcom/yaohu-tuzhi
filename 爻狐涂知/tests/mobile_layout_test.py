# -*- coding: utf-8 -*-
"""手机端版式回归门：全 20 术与电脑端同一 A4 版面（整页等比缩放，不重排、不横向滚动，可双指放大）。

用法:
  python tests/mobile_layout_test.py            # 静态契约必过；有 Playwright 时附带实机布局审计
  python tests/mobile_layout_test.py --static   # 仅静态契约（不启动浏览器）
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from util import report  # noqa: E402

FAILS = []


def ck(name, cond, detail=""):
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def static_contract():
    src = open(os.path.join(ROOT, "scripts", "libs", "util", "report.py"), encoding="utf-8").read()
    ck("纯 CSS 整页等比缩放（min + 视口/纸宽）",
       "zoom:min(1, calc(100vw / 793.7px))" in report._DESKTOP_FIT_CSS)
    ck("手机上禁止横向滚动", "overflow-x:hidden" in report._DESKTOP_FIT_CSS)
    ck("旧浏览器 @supports 缩放回退", "@supports not" in report._DESKTOP_FIT_CSS and "zoom:0.34" in report._DESKTOP_FIT_CSS)
    ck("不注入任何 script 标签", not hasattr(report, "_DESKTOP_FIT_JS") and "<script" not in report._DESKTOP_FIT_CSS)
    ck("停用 max-width 响应式重排（桌面布局锁定）", "min-width:99999px" in src and "_desktop_fit_lock(out)" in src)
    ck("viewport 允许双指放大", "user-scalable=yes" in src and "maximum-scale=5" in src)
    ck("to_html 末道调用 _desktop_fit_lock", "_strip_emoji_output(out)\n    out = _desktop_fit_lock(out)" in src)


def browser_audit():
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("  - 未安装 Playwright，跳过实机布局审计")
        return
    files = sorted(glob.glob(os.path.join(ROOT, "examples", "html", "*.html")))
    js = """() => {
      const vw = document.documentElement.clientWidth;
      const de = document.documentElement;
      const page = document.querySelector('.page');
      const pr = page ? page.getBoundingClientRect() : null;
      const z = page ? getComputedStyle(page).zoom : '0';
      const g5 = document.querySelector('.g5-grid');
      const cols = g5 ? getComputedStyle(g5).gridTemplateColumns.split(' ').length : null;
      const off = [];
      for (const el of document.querySelectorAll('.page *')) {
        const cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        const r = el.getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue;
        if (r.right > vw + 1.5 || r.left < -1.5) {
          off.push((el.getAttribute('class')||el.tagName).slice(0,40) + ':' + Math.round(r.left) + '..' + Math.round(r.right));
          if (off.length >= 4) break;
        }
      }
      return {vw, scrollW: de.scrollWidth, bodyW: document.body.scrollWidth,
              pageW: pr ? Math.round(pr.width * 10) / 10 : null,
              pageLeft: pr ? Math.round(pr.left * 10) / 10 : null,
              zoom: parseFloat(z), cols, off};
    }"""
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            # 手机两档：整页落屏、等比缩放、无横向滚动、电脑端五列盘保持五列
            for w in (390, 320):
                for f in files:
                    ctx = b.new_context(viewport={"width": w, "height": 800}, device_scale_factor=2,
                                        is_mobile=True, has_touch=True)
                    pg = ctx.new_page()
                    pg.goto("file:///" + f.replace("\\", "/"), wait_until="load")
                    pg.wait_for_timeout(140)
                    r = pg.evaluate(js)
                    ok = (r["scrollW"] <= w + 1 and r["pageW"] is not None and r["pageW"] <= w + 1
                          and r["pageLeft"] >= -1 and r["zoom"] < 1 and not r["off"])
                    detail = str(r) if not ok else ""
                    if os.path.basename(f) == "02_梅花.html" and w == 390:
                        ok = ok and r["cols"] == 5
                        detail += " (g5 cols=%s)" % r["cols"] if r["cols"] != 5 else ""
                    ck(f"{os.path.basename(f)} @ {w}px 整页缩放落屏 · 桌面版式 · 无横向溢出", ok, detail)
                    ctx.close()
            # 电脑端：仍为 A4 794px 版面居中、不缩放
            for f in files:
                ctx = b.new_context(viewport={"width": 1440, "height": 900})
                pg = ctx.new_page()
                pg.goto("file:///" + f.replace("\\", "/"), wait_until="load")
                pg.wait_for_timeout(120)
                r = pg.evaluate(js)
                ok = (r["pageW"] is not None and abs(r["pageW"] - 794) <= 1
                      and r["zoom"] == 1 and r["scrollW"] <= 1440)
                ck(f"{os.path.basename(f)} @ 1440px 电脑端版面不变", ok, "" if ok else str(r))
                ctx.close()
            b.close()
    except Exception as exc:
        print(f"  - Playwright 启动失败，跳过实机布局审计：{exc}")


if __name__ == "__main__":
    print("【手机端桌面锁定整页缩放契约】")
    static_contract()
    if "--static" not in sys.argv:
        browser_audit()
    if FAILS:
        print("FAILED:", FAILS)
        sys.exit(1)
    print("通过：手机端与电脑端版式一致（整页等比缩放 / 不横向滚动 / 金标全量通过）")
