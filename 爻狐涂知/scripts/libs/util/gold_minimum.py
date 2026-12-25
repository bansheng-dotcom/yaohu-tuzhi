# -*- coding: utf-8 -*-
"""金标最低产出标准（gold-minimums-v1）——「金标是最低标准，不是上限」的可执行门。

用户定稿（2026-12-24，v1.18.0）：
  每一个术法的产出，对应金标（design-system/blueprints/*.json 的 golds）就是**最低产出标准**；
  正文体量、章节/卡片/逐句白话/引文/原文出处数量、专属模块数量任一低于该术金标，即判为未达金标、拒绝出报告。

基线来源：`design-system/gold_minimums.json`（由 `python scripts/build_gold_minimums.py` 从 20 术金标 HTML
自动提取，改任何金标 HTML 后必须重算并跑 `tests/gold_minimum_gate_test.py`）。

检查口径（全部为「≥ 金标」）：
  1) metrics：金标正文可见字数、章节数、小节牌数、判词卡、引文卡、逐句白话行、要点行、原文出处段、一小步行、盘图卡；
  2) classes：该术专属前缀的组件类（如 ly-* / mh-* / xl-* / w6-* 等）在金标中出现的每一个类及其数量；
     同一术多份金标时取逐类最小值（只保留每份金标都有的类）。

用法：
  from util import gold_minimum
  rep = gold_minimum.check(html_text, "六爻")   # {"ok", "fails", "art", "metrics", "classes"}
  base = gold_minimum.baseline()
  db = gold_minimum.draft_baseline("01_六爻_厚解读.md")  # 底稿侧门槛（行数/字数/原文五步条数）
"""
from __future__ import annotations

import io
import json
import os
import re

SCHEMA = "gold-minimums-v1"

# 各术「专属组件」的 CSS 类前缀（按 blueprint.art 名登记；只收本术专属，不混入别的术）
ART_PREFIXES = {
    "小六壬": [r"^xl-", r"^w6-"],
    "梅花": [r"^mh-"],
    "六爻": [r"^ly-"],
    "大六壬": [r"^lj-", r"^ljnt", r"^ljgt", r"^ljcd", r"^ljc\d"],
    "奇门": [r"^qm-"],
    "太乙神数": [r"^ty-", r"^tyv-"],
    "八字": [r"^bz-"],
    "紫微": [r"^zw-", r"^zwp"],
    "七政四余": [r"^qz-"],
    "风水": [r"^fs-"],
    "择日": [r"^zr-", r"^zrs"],
    "金口诀": [r"^jk-", r"^jki"],
    "投资占验": [r"^tz-", r"^tzi", r"^tzv-"],
    "合婚": [r"^hh-", r"^hhv4", r"^hh5"],
    "射覆": [r"^sf-", r"^sfv-"],
    "失物寻人": [r"^sw-", r"^swv-"],
    "测字": [r"^cz-", r"^czv-"],
    "相术": [r"^xs-", r"^xsv-"],
    "天文占": [r"^tw-", r"^twv-"],
    "其他": [r"^qt-", r"^qtv-"],
}

# 金标正文结构指标（按 class 计数；全部要求「本次 ≥ 金标」）
METRIC_CLASSES = {
    "h2_t": "h2-t",
    "h3_plate": "h3-plate",
    "verdict_card": "verdict-card",
    "art_quote": "art-quote",
    "gl_row": "gl-row",
    "point": "point",
    "source_p": "source-p",
    "step_row": "step-row",
    "pan_card": "pan-card",
}


def skill_root():
    """返回技能根目录（爻狐涂知/）。"""
    here = os.path.dirname(os.path.abspath(__file__))          # scripts/libs/util
    return os.path.dirname(os.path.dirname(os.path.dirname(here)))


def baseline_path(root=None):
    return os.path.join(root or skill_root(), "design-system", "gold_minimums.json")


def _read(path):
    with io.open(path, encoding="utf-8") as f:
        return f.read()


def strip_head(html_text):
    """去掉 <style>/<script> 块，只留可读正文（含标签）。"""
    t = re.sub(r"(?is)<style\b[^>]*>.*?</style>", " ", html_text or "")
    t = re.sub(r"(?is)<script\b[^>]*>.*?</script>", " ", t)
    return t[t.find("</head>"):] if "</head>" in t else t


def _class_tokens(body):
    out = []
    for m in re.finditer(r'class="([^"]+)"', body or ""):
        out.extend(x for x in m.group(1).split() if x)
    return out


def extract_metrics(html_text):
    body = strip_head(html_text)
    text = re.sub(r"<[^>]+>", "", body)
    text = re.sub(r"\s+", "", text)
    toks = _class_tokens(body)
    counts = {}
    for tk in toks:
        counts[tk] = counts.get(tk, 0) + 1
    out = {"body_chars": len(text)}
    for key, cls in METRIC_CLASSES.items():
        out[key] = counts.get(cls, 0)
    return out


def extract_classes(html_text, art):
    pats = [re.compile(p) for p in ART_PREFIXES.get(art, [])]
    if not pats:
        return {}
    counts = {}
    for tk in _class_tokens(strip_head(html_text)):
        if any(p.search(tk) for p in pats):
            counts[tk] = counts.get(tk, 0) + 1
    return counts


def _frozen_blueprints(root=None):
    """冻结蓝图中参与「逐项 ≥ 金标」基线计算的术法。

    多术互参（duoshu）虽有金标（21_多术互参），但一份合并报告的体量随参术数量
    2–20 术变化，不能拿 3 术金标的计数当 2 术报告的下限，故不纳入本基线；
    它的下限由专属图鉴签名门（dedicatedSignatures）+ 渲染覆盖门守。
    """
    root = root or skill_root()
    bpdir = os.path.join(root, "design-system", "blueprints")
    out = []
    for fn in sorted(os.listdir(bpdir)):
        if not fn.endswith(".json"):
            continue
        d = json.loads(_read(os.path.join(bpdir, fn)))
        if d.get("slug") == "duoshu":
            continue
        if d.get("status") == "frozen" and (d.get("golds") or []):
            out.append(d)
    return out


# 动态色签（由卦象/置信数据决定，同日同术不同盘数量会变）不作固定下限：
# 金标 HTML 只记录了「那一盘」的阴爻数、六亲五行色签分布与置信高/中/低的数量——
# 这些是状态色而不是结构厚度，若写死为下限，会让「乾为天」这类全阳卦的合格报告被误拒。
# 投资占验只对以下动态类豁免；其余结构类与全部内容指标仍按金标逐项 ≥ 守门。
DYNAMIC_CLASS_PATTERNS = {
    "投资占验": [r"^tz-cf-(?:high|mid|low)$", r"^tzv-bar--broken$", r"^tzv-hrow--[a-z]+$"],
}


def _is_dynamic_class(art, cls):
    for pat in DYNAMIC_CLASS_PATTERNS.get(art, []):
        if re.search(pat, cls):
            return True
    return False


def build_baseline(root=None):
    """从 20 术冻结蓝图指向的金标 HTML 重新提取基线。"""
    root = root or skill_root()
    arts = {}
    for bp in _frozen_blueprints(root):
        art = bp.get("art") or ""
        slug = bp.get("slug") or ""
        golds = [g for g in (bp.get("golds") or []) if os.path.isfile(os.path.join(root, g))]
        if not art or not golds:
            continue
        ms, cs = [], []
        for g in golds:
            h = _read(os.path.join(root, g))
            ms.append(extract_metrics(h))
            cs.append(extract_classes(h, art))
        metrics = {k: min(m.get(k, 0) for m in ms) for k in ms[0]}
        classes = {}
        common = set(cs[0])
        for c in cs[1:]:
            common &= set(c)
        for k in sorted(common):
            if _is_dynamic_class(art, k):
                continue
            v = min(c.get(k, 0) for c in cs)
            if v > 0:
                classes[k] = v
        arts[art] = {
            "slug": slug,
            "gold_files": golds,
            "metrics": metrics,
            "classes": classes,
        }
    return {"schema": SCHEMA, "art_count": len(arts), "arts": arts}


def baseline(root=None):
    p = baseline_path(root)
    if not os.path.isfile(p):
        return {}
    return json.loads(_read(p))


def _resolve_art(shufa, base):
    arts = (base or {}).get("arts") or {}
    name = str(shufa or "").strip()
    if name in arts:
        return name
    try:
        from . import design_system as _ds
        bp = _ds.blueprint_for(name) or {}
    except Exception:
        bp = {}
    for k, v in arts.items():
        if bp and (bp.get("art") == k or bp.get("slug") == v.get("slug")):
            return k
    for k, v in arts.items():
        if v.get("slug") and v.get("slug") == name.lower():
            return k
    return ""


def check(html_text, shufa, root=None, max_fails=14):
    """金标最低产出标准门：本次 HTML 的每项结构指标与专属组件数量都必须 ≥ 该术金标。"""
    base = baseline(root)
    art = _resolve_art(shufa, base)
    if not base or not art:
        return {"ok": True, "skipped": True, "fails": [], "art": "", "metrics": {}, "classes": {}}
    spec = base["arts"][art]
    metrics = extract_metrics(html_text)
    classes = extract_classes(html_text, art)
    fails = []
    for k, v in (spec.get("metrics") or {}).items():
        got = metrics.get(k, 0)
        if got < v:
            fails.append("%s：本次 %d < 金标 %d" % (k, got, v))
    for k, v in (spec.get("classes") or {}).items():
        got = classes.get(k, 0)
        if got < v:
            fails.append("专属组件 .%s：本次 %d < 金标 %d" % (k, got, v))
    note = ("金标即最低产出标准（%s 金标 %s）：逐项须 ≥ 金标；改金标后重算 "
            "python scripts/build_gold_minimums.py" % (art, ", ".join(spec.get("gold_files") or [])))
    return {
        "ok": not fails,
        "skipped": False,
        "art": art,
        "fails": fails[:max_fails],
        "fail_count": len(fails),
        "note": note,
        "metrics": {"gold": spec.get("metrics") or {}, "actual": metrics},
        "classes": {"gold": spec.get("classes") or {}, "actual": classes},
        "gold_files": spec.get("gold_files") or [],
    }


def message(rep, limit=8):
    """把 check() 结果压成给交付门用的一句可读失败说明。"""
    if rep.get("ok"):
        return ""
    fs = rep.get("fails") or []
    more = (rep.get("fail_count") or len(fs)) - len(fs[:limit])
    tail = ("；等共 %d 项" % (rep.get("fail_count") or len(fs))) if more > 0 else ""
    return "金标最低产出标准未达（%s）：%s%s。%s" % (
        rep.get("art") or "", "；".join(fs[:limit]), tail, rep.get("note") or "")


# —— 底稿侧门槛（供 draft_preflight / zeri_preflight 提前拦截）——
_DRAFT_CACHE = {}


def five_step_count(text):
    """原文五步条数：与 draft_preflight 同口径（h3 编号 3/4/7 且含「逐句白话」）。"""
    n = 0
    for pt in re.split(r"(?m)^### ", text or "")[1:]:
        first = pt.splitlines()[0] if pt.splitlines() else ""
        m = re.match(r"(\d+(?:\.\d+)?)", first)
        if m and m.group(1).split(".")[0] in ("3", "4", "7") and "逐句白话" in pt:
            n += 1
    return n


def draft_baseline(example_fn, root=None):
    """按金标厚解读底稿算底稿侧门槛：行数 / 字数 / 原文五步条数（均要求「≥ 金标」）。"""
    key = (example_fn, root or "")
    if key in _DRAFT_CACHE:
        return _DRAFT_CACHE[key]
    root = root or skill_root()
    p = os.path.join(root, "examples", "厚解读", example_fn)
    if not os.path.isfile(p):
        return {}
    t = _read(p)
    lines = len(t.splitlines())
    out = {"file": example_fn, "lines": lines, "chars": len(t), "five_step": five_step_count(t)}
    _DRAFT_CACHE[key] = out
    return out
