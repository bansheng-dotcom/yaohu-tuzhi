# -*- coding: utf-8 -*-
"""P4 结构快照门禁：20 术基线渲染的组件/语义键/DOM 结构指纹。

用法:
  python tests/design_snapshot_test.py           # 对比基线（漂移即失败）
  python tests/design_snapshot_test.py --update  # 人工确认后更新基线

基线文件: design-system/baselines/render_snapshots.json
"""
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from bs4 import BeautifulSoup  # noqa: E402
from util import design_system, report_adapter, report_art  # noqa: E402
import drift_scan as ds  # noqa: E402

BASE_FILE = os.path.join(ROOT, "design-system", "baselines", "render_snapshots.json")
ROOT_CLASSES = sorted({c.get("rootClass") for c in design_system.components().get("components", [])
                       if c.get("rootClass") and c.get("rootClass") not in ("h2",)})


def snapshot_of(html, art):
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    present = [rc for rc in ROOT_CLASSES if re.match(r"^[A-Za-z]", rc) and soup.select("." + rc)]
    h2s = []
    for h in soup.find_all("h2"):
        t = h.select_one(".h2-t")
        h2s.append((t.get_text(" ", strip=True) if t else h.get_text(" ", strip=True))[:40])
    point_keys = {}
    for p in soup.select(".source-p.point"):
        k = p.get("data-key") or "default"
        point_keys[k] = point_keys.get(k, 0) + 1
    metrics = {
        "h2": len(soup.find_all("h2")),
        "h3": len(soup.find_all("h3")),
        "verdictCards": len(soup.select(".verdict-card")),
        "tables": len(soup.find_all("table")),
        "pointRows": len(soup.select(".source-p.point")),
        "semanticKeys": point_keys,
        "components": present,
    }
    # 结构 hash：去动态时间 / 去 base64，保留组件结构与文字
    b2 = BeautifulSoup(str(body), "html.parser")
    for m in b2.select(".meta-strip"):
        m.decompose()
    norm = str(b2)
    norm = re.sub(r"data:image/[^;]+;base64,[A-Za-z0-9+/=]+", "DATA_URI", norm)
    norm = re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", "DATETIME", norm)
    norm = re.sub(r"\d{4}年\d{1,2}月\d{1,2}日(?: \d{2}:\d{2})?", "DATETIME", norm)
    norm = re.sub(r"[〇零一二三四五六七八九]{4}年[一二三四五六七八九十]{1,3}月"
                  r"[一二三四五六七八九十]{1,3}日(?:[一二三四五六七八九十]{1,3}时"
                  r"[一二三四五六七八九十]{1,3}分)?", "DATETIME", norm)
    norm = re.sub(r"\s+", " ", norm).strip()
    sha = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:20]
    ds_rep = design_system.audit_html(html, art)
    art_rep = report_art.audit(html)
    return {
        "hash": sha,
        "h2_titles": h2s,
        "metrics": metrics,
        "dsOk": bool(ds_rep.get("ok")),
        "artOk": bool(art_rep.get("ok")),
        "semanticCoverage": ds_rep.get("metrics", {}).get("semanticCoverage"),
    }


def main(argv=None):
    argv = argv or sys.argv[1:]
    update = "--update" in argv
    tmp = tempfile.mkdtemp(prefix="ds_snap_")
    current = {}
    fails = []
    try:
        for art, slug, fn in ds.CASES:
            src = os.path.join(ROOT, "examples", "厚解读", fn)
            err = io.StringIO()
            old = sys.stderr
            sys.stderr = err
            try:
                _m, h = report_adapter.emit_from_source(art, src, os.path.join(tmp, slug))
                html = open(h, encoding="utf-8").read()
            finally:
                sys.stderr = old
            snap = snapshot_of(html, art)
            current[slug] = snap
            print(f"  {art:<6} hash={snap['hash']} comps={len(snap['metrics']['components'])} "
                  f"points={snap['metrics']['pointRows']} cov={snap['semanticCoverage']} "
                  f"ds={snap['dsOk']} art={snap['artOk']}")
            if not snap["dsOk"] or not snap["artOk"]:
                fails.append(f"{art}: 审计未通过 dsOk={snap['dsOk']} artOk={snap['artOk']}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if update or not os.path.exists(BASE_FILE):
        os.makedirs(os.path.dirname(BASE_FILE), exist_ok=True)
        payload = {"version": design_system.DS_VERSION, "note": "20 术基线结构快照；改设计/渲染后需人工确认并 --update",
                   "arts": current}
        with open(BASE_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print("已写入基线快照:", BASE_FILE)
        if fails:
            print("FAILED:", fails)
            return 1
        return 0

    base = json.load(open(BASE_FILE, encoding="utf-8")).get("arts", {})
    for art, slug, _fn in ds.CASES:
        b = base.get(slug)
        c = current.get(slug)
        if not b:
            fails.append(f"{art}: 基线缺 {slug}")
            continue
        if b.get("hash") != c.get("hash"):
            diffs = []
            for k in ("h2_titles", "metrics", "dsOk", "artOk", "semanticCoverage"):
                if b.get(k) != c.get(k):
                    diffs.append(k)
            fails.append(f"{art}: 结构快照变化 ({', '.join(diffs) or 'hash'}) — 如属预期请人工确认后 --update")
    print()
    if fails:
        print(f"FAILED {len(fails)} 项：")
        for x in fails:
            print("  -", x)
        return 1
    print(f"通过：20 术结构快照一致（design-system v{design_system.DS_VERSION}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
