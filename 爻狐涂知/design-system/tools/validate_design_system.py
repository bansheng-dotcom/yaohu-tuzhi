# -*- coding: utf-8 -*-
"""爻狐涂知 · 报告设计系统校验器（v1.0）

用法:
    python design-system/tools/validate_design_system.py
    python design-system/tools/validate_design_system.py --json <out.json>

检查:
  1. tokens.json 与 tokens.css 关键令牌一致、无缺失；
  2. components.json 组件契约完整、ID 唯一、令牌引用合法；
  3. 两份紫微金标正文类名全部被组件注册表 / 全局修饰符覆盖；
  4. 20 份蓝图存在、路径有效、required/forbidden 合法、紫微必需类在金标中存在；
  5. block-types.json 的 mapsTo 全部可解析。
"""
import io
import json
import os
import re
import sys
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)

try:
    from bs4 import BeautifulSoup
except Exception:  # pragma: no cover
    BeautifulSoup = None

FAILS = []
WARNS = []


def fail(msg):
    FAILS.append(msg)
    print("  x " + msg)


def warn(msg):
    WARNS.append(msg)
    print("  ! " + msg)


def ok(msg):
    print("  . " + msg)


def load_json(rel):
    p = os.path.join(BASE, rel)
    if not os.path.exists(p):
        fail(f"缺文件: {rel}")
        return {}
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:  # noqa: BLE001
        fail(f"JSON 解析失败 {rel}: {exc}")
        return {}


def parse_tokens_css(text):
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", text))


def main(argv=None):
    argv = argv or sys.argv[1:]
    out_json = None
    if "--json" in argv:
        out_json = argv[argv.index("--json") + 1]

    print("[1/5] tokens")
    tokens = load_json("tokens/tokens.json")
    css_path = os.path.join(BASE, "tokens", "tokens.css")
    css = open(css_path, encoding="utf-8").read() if os.path.exists(css_path) else ""
    if not css:
        fail("缺 tokens/tokens.css")
    css_vars = parse_tokens_css(css)
    color_sets = [tokens.get("color", {}).get("core", {}), tokens.get("color", {}).get("semantic", {})]
    for group in color_sets:
        for k, v in group.items():
            if k in ("seal", "paper-warm", "card-wash"):
                vv = css_vars.get("--" + k)
                if vv is None:
                    # also allow raw value in tokens.css
                    if v.lower() not in css.lower():
                        fail(f"tokens.css 缺色彩 {k}={v}")
                continue
            vv = css_vars.get("--" + k)
            if vv is None:
                fail(f"tokens.css 缺色彩 --{k}")
            elif vv.strip().lower() != str(v).lower():
                fail(f"色彩不一致 --{k}: css={vv.strip()} json={v}")
    for key in ("serif", "sans", "num"):
        v = tokens.get("font", {}).get(key)
        if not v or v not in css:
            fail(f"tokens.css 缺字体栈 --{key}")
    if tokens.get("radius", {}).get("all") != "0px":
        fail("radius.all 必须为 0px")
    if "size" not in tokens or "spacing" not in tokens or "shadow" not in tokens:
        fail("tokens.json 缺 spacing/size/shadow")
    ok(f"tokens 键 {len(css_vars)} 个；核心色 {len(color_sets[0])} 个")

    print("[2/5] component registry")
    reg = load_json("registry/components.json")
    comps = reg.get("components", [])
    ids = [c.get("id") for c in comps]
    dup = [k for k, v in Counter(ids).items() if v > 1]
    if dup:
        fail(f"组件 ID 重复: {dup}")
    all_tokens = set(css_vars)
    class_universe = set()
    for c in comps:
        for field in ("id", "name", "family", "status", "role", "selector", "rootClass"):
            if not c.get(field):
                fail(f"组件 {c.get('id')} 缺字段 {field}")
        if c.get("family") not in ("core", "ziwei", "bazi", "liuyao", "qimen", "daliuren",
                                   "meihua", "qizheng", "xiaoliuren", "jinkoujue", "zeri",
                                   "fengshui", "touzi", "taiyi", "hehun", "shefu", "shiwu",
                                   "cezi", "xiangshu", "tianwen", "qita", "art-fallback"):
            fail(f"组件 {c.get('id')} family 非法: {c.get('family')}")
        for t in c.get("tokens", []):
            if t not in all_tokens:
                fail(f"组件 {c.get('id')} 引用未知令牌 {t}")
        for n in [c.get("rootClass")] + c.get("requiredParts", []) + c.get("optionalParts", []):
            if not n:
                continue
            for tok in re.findall(r"[A-Za-z][\w-]*", n):
                class_universe.add(tok)
    global_mods = set(reg.get("globalModifiers", []))
    known = class_universe | global_mods
    for c in comps:
        for part in c.get("requiredParts", []):
            if part not in class_universe:
                fail(f"组件 {c['id']} 的 requiredPart 未声明: {part}")
    ok(f"组件 {len(comps)} 个；类名词表 {len(known)} 个")

    print("[3/5] 金标类名覆盖")
    golds = ["07_紫微.html", "07_紫薇02样例.html"]
    coverage = {}
    for g in golds:
        p = os.path.join(ROOT, "examples", "html", g)
        if not os.path.exists(p):
            fail(f"缺金标 {g}")
            continue
        if BeautifulSoup is None:
            fail("缺 beautifulsoup4，无法扫描金标")
            continue
        soup = BeautifulSoup(open(p, encoding="utf-8").read(), "html.parser")
        cls = set()
        for el in soup.body.find_all(True):
            cls.update(el.get("class", []))
        unknown = sorted(cls - known)
        coverage[g] = {"classes": len(cls), "uncovered": unknown}
        if unknown:
            fail(f"{g} 有未注册类名 {len(unknown)} 个: {unknown[:12]}")
        else:
            ok(f"{g} 类名全覆盖 ({len(cls)})")

    print("[4/5] 蓝图")
    expected_slugs = {"liuyao", "meihua", "xiaoliuren", "daliuren", "qimen", "bazi", "ziwei", "qizheng",
                      "jinkoujue", "zeri", "fengshui", "touzi", "taiyi", "hehun", "shefu", "shiwu",
                      "cezi", "xiangshu", "tianwen", "qita", "duoshu"}
    shared = load_json("blueprints/_shared.json")
    bdir = os.path.join(BASE, "blueprints")
    found = {f[:-5] for f in os.listdir(bdir) if f.endswith(".json") and not f.startswith("_")}
    if found != expected_slugs:
        fail(f"蓝图集合不符: 缺 {sorted(expected_slugs - found)} 多 {sorted(found - expected_slugs)}")
    reg_ids = set(ids)
    ziwei_gold_classes = None
    if BeautifulSoup is not None:
        p = os.path.join(ROOT, "examples", "html", "07_紫微.html")
        if os.path.exists(p):
            s = BeautifulSoup(open(p, encoding="utf-8").read(), "html.parser")
            ziwei_gold_classes = set()
            for el in s.body.find_all(True):
                ziwei_gold_classes.update(el.get("class", []))
    for slug in sorted(found):
        bp = load_json(f"blueprints/{slug}.json")
        if not bp.get("art") or not bp.get("docFiles") or (
                bp.get("status") == "frozen" and not bp.get("sample")):
            fail(f"蓝图 {slug} 缺基础字段")
            continue
        for rel in bp.get("docFiles", []) + [bp.get("sample")] + bp.get("golds", []):
            if rel and not os.path.exists(os.path.join(ROOT, rel)):
                fail(f"蓝图 {slug} 引用不存在文件: {rel}")
        for cid in bp.get("requiredComponents", []):
            if cid not in reg_ids:
                fail(f"蓝图 {slug} requiredComponent 未注册: {cid}")
        bad_overlap = set(bp.get("requiredComponents", [])) & set(bp.get("forbiddenComponents", []))
        if bad_overlap:
            fail(f"蓝图 {slug} required 与 forbidden 冲突: {bad_overlap}")
        for cid in bp.get("observedComponents", []):
            if cid not in reg_ids:
                fail(f"蓝图 {slug} observedComponent 未注册: {cid}")
        if not bp.get("renderOutline"):
            fail(f"蓝图 {slug} 缺 renderOutline")
        if bp.get("status") == "frozen":
            golds = bp.get("golds") or []
            if len(golds) < 1:
                fail(f"冻结蓝图 {slug} 必须有至少一份金标（当前 {len(golds)}）")
            for g in golds:
                if not os.path.exists(os.path.join(ROOT, g)):
                    fail(f"冻结蓝图 {slug} 金标不存在: {g}")
        if slug == "ziwei":
            need_classes = ["pn-ziwei", "zw-gloss", "zw-palaces", "zw-huaflow", "zw-flying", "zw-geju",
                            "zw-daxian", "zw-impact", "zw-scores", "zw-six", "zw-skeleton", "zw-gates",
                            "zw-actions", "zw-years", "zw-retro", "zw-future", "art-diverge", "bh-summary",
                            "art-quote", "art-note-line"]
            if ziwei_gold_classes is not None:
                miss = [c for c in need_classes if c not in ziwei_gold_classes]
                if miss:
                    fail(f"紫微金标缺必需类: {miss}")
                if not ("zw-board" in ziwei_gold_classes or "zw-luopan" in ziwei_gold_classes):
                    warn("gold 07_紫微.html 无 zw-board/zw-luopan（02 样例有 zw-luopan，按双金标合取）")
            # forbidden in gold
            bad = [c for c in reg.get("forbiddenForZiwei", []) if ziwei_gold_classes and c in ziwei_gold_classes]
            if bad:
                fail(f"紫微金标出现禁止类: {bad}")
    ok(f"蓝图 {len(found)} 份通过引用与注册校验")

    print("[5/5] block-types")
    bt = load_json("registry/block-types.json")
    btypes = bt.get("blockTypes", [])
    bid = [b.get("id") for b in btypes]
    if len(bid) != len(set(bid)):
        fail("block type id 重复")
    for b in btypes:
        if not b.get("id") or not b.get("requiredFields") or not b.get("mapsTo"):
            fail(f"block type {b.get('id')} 缺字段")
        for target in b.get("mapsTo", []):
            base = target.split(".")[0]
            if base in reg_ids or base in class_universe or base in global_mods:
                continue
            fail(f"block type {b['id']} mapsTo 未解析: {target}")
    hard = bt.get("sharedHardRules", {})
    for k in ("layers", "originalCountMinimumByCategory", "plainParagraphMinChars",
              "panInfluenceTable", "panDiagramFoot", "tableTiers", "appendixSix"):
        if k not in hard:
            fail(f"sharedHardRules 缺 {k}")
    ok(f"block types {len(btypes)} 个")

    summary = {
        "ok": not FAILS,
        "fails": FAILS,
        "warnings": WARNS,
        "components": len(comps),
        "blueprints": len(found),
        "blockTypes": len(btypes),
        "goldClassCoverage": coverage,
        "tokens": len(css_vars),
    }
    if out_json:
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print("report ->", out_json)
    print()
    if FAILS:
        print(f"FAILED: {len(FAILS)} 项")
        return 1
    print(f"PASS: 组件 {len(comps)} / 蓝图 {len(found)} / block-types {len(btypes)} / 金标类名全覆盖")
    return 0


if __name__ == "__main__":
    sys.exit(main())
