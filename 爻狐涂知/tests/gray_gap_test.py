# -*- coding: utf-8 -*-
"""灰底缝隙网格防空洞回归门：任何 20 术/产出报告里，grid 容器不得因末行未铺满而露出成块灰底。

原理：多数组件用「容器 background:var(--line) + 子项 1px 缝隙」画发丝网格；
若子项数不能被列数整除且末项未补位，空单元格会直接露出成片灰块（如射覆六维 7 项落 3 列）。
本测试展开所有 details 后，逐个检查灰底 grid 容器的末行右侧空白；空白宽 > 30px 且行高 > 20px 即判失败。
"""
import glob
import json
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

try:
    from playwright.sync_api import sync_playwright
except Exception:
    print("[SKIP] 未安装 Playwright，无法执行灰块布局审计（退出码 2：手工门禁未执行）")
    sys.exit(2)

from util import report  # noqa: E402

# 静态契约：全 20 术总闸必须覆盖代表性可变条数组件
_css = getattr(report, "_GRID_FILL_CSS", "")
_need = [
    "body .page .sfv-dims > :last-child:nth-child(3n+1){grid-column:span 3!important}",
    "body .page .sf-profile > :last-child:nth-child(3n+2){grid-column:span 3!important}",
    "body .page .at-gloss > :last-child:nth-child(2n+1){grid-column:span 2!important}",
    "body .page .jk-dv-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}",
    "body .page .ly-dv-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}",
    "body .page .tw-rates",  # multi 网格跳过，不应硬塞
]
_missing = [x for x in _need[:-1] if x not in _css]
if _missing or _need[-1] in _css:
    print("FAILED: _GRID_FILL_CSS 缺失/越界规则:", _missing)
    sys.exit(1)
print(f"  ✓ _GRID_FILL_CSS 静态契约通过（{_css.count('grid-column:span')} 条补位规则）")

JS = r"""
() => {
  document.querySelectorAll('details').forEach(d => d.open = true);
  function parse(c){ const m = c.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/); if(!m) return null; return [ +m[1], +m[2], +m[3], m[4]===undefined?1:+m[4] ]; }
  const out = [];
  for (const el of document.querySelectorAll('.page *')) {
    const cs = getComputedStyle(el);
    if (cs.display !== 'grid') continue;
    const bg = parse(cs.backgroundColor);
    if (!bg || bg[3] < 0.9) continue;
    const [R,G,B] = bg;
    const mx = Math.max(R,G,B), mn = Math.min(R,G,B);
    if (!(mx - mn <= 34 && R >= 180 && R <= 247)) continue;
    const pr = el.getBoundingClientRect();
    if (pr.width < 100 || pr.height < 30) continue;
    const kids = [...el.children].filter(k => {
      const s = getComputedStyle(k);
      if (s.display === 'none' || s.position === 'absolute' || s.position === 'fixed') return false;
      const r = k.getBoundingClientRect();
      return r.width > 15 && r.height > 8;
    }).map(k => { const r = k.getBoundingClientRect(); return {x: Math.round(r.left - pr.left), y: Math.round(r.top - pr.top), w: Math.round(r.width), h: Math.round(r.height)}; });
    if (kids.length < 2) continue;
    const rows = [];
    for (const k of kids) { let row = rows.find(r => Math.abs(r.y - k.y) <= 6); if (!row) { row = {y: k.y, kids: []}; rows.push(row); } row.kids.push(k); }
    rows.sort((a,b)=>a.y-b.y);
    const last = rows[rows.length-1];
    const maxRight = Math.max(...last.kids.map(k => k.x + k.w));
    const rowH = Math.max(...last.kids.map(k=>k.h));
    const emptyW = Math.round(pr.width - maxRight);
    if (emptyW > 30 && rowH > 20) {
      out.push({cls: (el.getAttribute('class')||'').slice(0,70), emptyW, rowH, area: emptyW*rowH,
                cols: cs.gridTemplateColumns.slice(0,80), nKids: el.children.length,
                lastRow: last.kids.length, txt: (el.innerText||'').trim().slice(0,20)});
    }
  }
  return out;
}
"""

files = sorted(glob.glob(os.path.join(ROOT, "examples", "html", "*.html")))
# 额外报告目录：命令行参数或环境变量 YAOHU_GRAY_REPORT_DIR（不再硬编码开发机盘符路径）
_extra_dirs = [x for x in sys.argv[1:] if not x.startswith("-")]
_env_dir = os.environ.get("YAOHU_GRAY_REPORT_DIR", "").strip()
if _env_dir:
    _extra_dirs.append(_env_dir)
for _d in _extra_dirs:
    files += sorted(glob.glob(os.path.join(_d, "*.html")))
files = sorted(set(files))
if not files:
    print("未找到待测 HTML（默认 examples/html；可用参数或 YAOHU_GRAY_REPORT_DIR 指定报告目录）")
    sys.exit(2)
fails = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for f in files:
        ctx = b.new_context(viewport={"width": 1280, "height": 900})
        pg = ctx.new_page()
        pg.goto("file:///" + f.replace("\\", "/"), wait_until="load")
        pg.wait_for_timeout(120)
        res = pg.evaluate(JS)
        if res:
            for x in res:
                fails.append((os.path.basename(f), x))
            print("  ✗", os.path.basename(f), json.dumps(res, ensure_ascii=False))
        else:
            print("  ✓", os.path.basename(f))
        ctx.close()
    b.close()
if fails:
    print("FAILED: 存在灰底网格空洞", len(fails))
    sys.exit(1)
print(f"通过：{len(files)} 份报告灰底网格无空洞")
