# -*- coding: utf-8 -*-
"""多术互参 · 单术标准包（ArtBundle，art-bundle-v1，Phase 1）。

每术进入合并前必须形成可追溯的标准包：盘面事实、结构化 cross_facts、
带锚点的原文引文、来源文件与 sha256。合参编译层只消费本结构，不再从任意
HTML 正则抓字段。
"""
import hashlib
import json
import os

SCHEMA = "art-bundle-v1"
REQUIRED = ("file", "art", "short", "grade", "confidence", "one_line", "sign", "band")
FORBIDDEN_DRAFT_TAGS = ("[代码]", "[映照]", "[原文推演]", "[逻辑]")


def _sha256(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return ""


def from_report(row):
    """由 cross_report.parse_source 的 row 生成单术标准包。"""
    quotes = []
    for i, q in enumerate(row.get("quotes") or [], 1):
        if isinstance(q, dict):
            quotes.append({
                "id": f"{row.get('short', row.get('art', ''))}-q{i}",
                "book": (q.get("book") or "").strip(),
                "quote": (q.get("quote") or "").strip(),
                "anchor": q.get("anchor") or f"quotes[{i - 1}]",
            })
    pan_fact = []
    for item in row.get("pan_essence") or []:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            pan_fact.append({"item": str(item[0]), "value": str(item[1])})
        elif isinstance(item, dict):
            pan_fact.append({"item": str(item.get("item") or ""),
                             "value": str(item.get("value") or "")})
    return {
        "schema": SCHEMA,
        "file": row.get("file") or "",
        "file_label": row.get("file_label") or "",
        "sha256": _sha256(row.get("file") or ""),
        "art": row.get("art") or "",
        "short": row.get("short") or "",
        "aspect": row.get("aspect") or "",
        "side": row.get("side") or "",
        "question": row.get("question") or "",
        "moment": row.get("moment") or "",
        "grade": row.get("grade") or "",
        "score": row.get("score") or 0,
        "confidence": row.get("confidence") or "",
        "sign": row.get("sign") or "",
        "band": row.get("band") or "",
        "one_line": row.get("one_line") or "",
        "basis": row.get("basis") or "",
        "quotes": quotes,
        "pan_fact": pan_fact,
        "shape": row.get("shape") or "",
        "focus": row.get("focus") or "",
        "rhythm": row.get("rhythm") or [],
        "yiji": {"宜": row.get("quji") or [], "忌": row.get("bixiong") or []},
        "timing": row.get("yingqi") or "",
        "risk": row.get("risk") or "",
        "actions": {"趋吉": row.get("quji") or [], "避凶": row.get("bixiong") or []},
        "step": row.get("step") or "",
        "lifetime": row.get("lifetime") or {},
        "facts_source": row.get("facts_source") or "",
    }


def validate_bundle(b):
    errs = []
    if not isinstance(b, dict) or b.get("schema") != SCHEMA:
        return ["ArtBundle schema 不是 %s" % SCHEMA]
    for k in REQUIRED:
        if not str(b.get(k) or "").strip():
            errs.append("ArtBundle 缺字段 %s" % k)
    if b.get("grade") and b.get("grade") not in (
            "上上", "上吉", "中上", "中平", "中下", "下平", "下下"):
        errs.append("ArtBundle 评级非法：%s" % b.get("grade"))
    if b.get("file") and not os.path.isfile(b["file"]):
        errs.append("ArtBundle 来源文件不存在：%s" % b["file"])
    for q in b.get("quotes") or []:
        if not (q.get("book") and q.get("quote")):
            errs.append("ArtBundle 引文条目不完整")
    return errs


def validate_all(bundles):
    errs = []
    seen = set()
    if len(bundles or []) < 2:
        errs.append("多术互参至少需要 2 份 ArtBundle")
    for b in bundles or []:
        e = validate_bundle(b)
        if e:
            errs.append(f"{b.get('short') or b.get('art') or '?'}: " + "；".join(e))
        key = (b.get("art"), b.get("moment"))
        if key in seen:
            errs.append("同术同占时重复入参：%s" % (key[0],))
        seen.add(key)
    if errs:
        raise ValueError("单术标准包验收失败：" + " | ".join(errs))
    return True


def save_bundles(path, bundles):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"schema": "art-bundles-v1", "count": len(bundles),
                   "bundles": bundles}, f, ensure_ascii=False, indent=2)
    return path
