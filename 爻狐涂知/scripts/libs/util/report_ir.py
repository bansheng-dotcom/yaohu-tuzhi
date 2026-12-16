# -*- coding: utf-8 -*-
"""厚解读内容契约（Content IR v1）：把厚解读 Markdown 解析为 typed blocks。

设计系统解决“长什么样”，本模块解决“内容是什么”：
  - 章节 → block-types 槽位（pan-facts / original-five-step / divergence / …）；
  - 段落 / 列表 / 表格 / 引文 / 盘图 → 块类型；
  - 导语标签 → 规范标签 + canonical semantic_key（显式 {key} 优先，其次别名表）；
  - 按 docs/解读层标准.md 检查五步链、五件套、未知语义标签、赘余/缺失字段。

输出既可作为渲染元数据（HTML meta），也可作为严格门禁（docs + block-types）。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for _p in (os.path.join(ROOT, "scripts"), os.path.join(ROOT, "scripts", "libs")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from util import design_system  # noqa: E402

_POINT_RE = re.compile(r"^\s*(?:<b>([^<>]{2,20})</b>|([^<>：:\n]{2,20}?))\s*[：:]\s*")
_STEP_RE = re.compile(r"^\s*(?:<b>)?([①-⑳])(?:</b>)?\s*")
_DANGER_RE = re.compile(r"注定|必然|绝对|大凶")

_SECTION_MAP = (
    ("pan-facts", ("盘面事实", "排盘")),
    ("original-five-step", ("原文", "起法/依据", "典籍")),
    ("rating", ("结论摘要", "一眼摘要", "命主概要", "总览")),
    ("action-plan", ("趋吉避凶", "行动建议", "行动清单", "应对建议", "该怎么用")),
    ("timeline", ("应期", "时间节奏", "时间观察", "流年")),
    ("divergence", ("分歧",)),
    ("certainty", ("确定性", "可信度")),
    ("risk-boundary", ("风险边界", "边界")),
    ("plain-summary", ("白话", "结论总结", "总评")),
    ("appendix-trust", ("附一", "附二", "附三", "附四", "附五", "附六", "信号簇", "被否分支", "复核三问", "检索留痕", "五率", "字段矩阵")),
)


def _plain(s):
    return re.sub(r"<[^>]+>|\*\*|__|`", "", str(s or "")).strip()


def _label_of(text):
    m = _POINT_RE.match(str(text or ""))
    if not m:
        return "", ""
    raw = (m.group(1) or m.group(2) or "").strip()
    disp, key = design_system.normalize_label(raw)
    if not (2 <= len(disp) <= 12) or re.search(r"[。，、；：！？「」『』（）()]+", disp):
        return "", ""
    if re.match(r"^[①-⑳]", disp):
        return "", ""
    return disp, key


def _section_types(title, role=""):
    t = str(title or "")
    out = []
    for bt, kws in _SECTION_MAP:
        if any(k in t for k in kws):
            out.append(bt)
    if role == "facts" and "pan-facts" not in out:
        out.append("pan-facts")
    if role == "quotes" and "original-five-step" not in out:
        out.append("original-five-step")
    if role == "summary" and "rating" not in out:
        out.append("rating")
    if role == "actions" and "action-plan" not in out:
        out.append("action-plan")
    if role == "timing" and "timeline" not in out:
        out.append("timeline")
    if role == "baihua" and "plain-summary" not in out:
        out.append("plain-summary")
    if not out:
        out.append("interpretation")
    return out


def _typed_block(b):
    typ = b.get("type")
    if typ in ("matrix", "rows"):
        rows = b.get("rows") or []
        cols = max((len(r) for r in rows), default=0)
        return {"type": "table", "columns": cols, "rows": max(0, len(rows) - (1 if b.get("header") else 0))}
    if typ == "blockquote":
        text = _plain(b.get("text"))
        return {"type": "original_quote", "chars": len(text), "text": text[:160]}
    if typ == "list":
        items = [_plain(x) for x in (b.get("items") or [])]
        labels = []
        for it in items:
            lab, key = _label_of(it)
            if lab:
                labels.append({"label": lab, "semantic_key": key})
        if labels:
            return {"type": "point_list", "items": labels, "count": len(items)}
        return {"type": "list", "count": len(items)}
    if typ == "paragraph":
        text = b.get("text") or ""
        lab, key = _label_of(text)
        if lab:
            body = _plain(text[_POINT_RE.match(str(text)).end():]) if _POINT_RE.match(str(text)) else ""
            return {"type": "point", "label": lab, "semantic_key": key, "chars": len(body)}
        plain = _plain(text)
        if _STEP_RE.match(plain):
            return {"type": "step", "chars": len(plain)}
        return {"type": "paragraph", "chars": len(plain)}
    if typ == "verdict_card":
        items = []
        for x in b.get("items") or []:
            lab, key = _label_of(x)
            if lab:
                items.append({"label": lab, "semantic_key": key})
        return {"type": "verdict_card", "items": items} if items else {"type": "verdict_card", "items": []}
    if typ == "subheading":
        return {"type": "subheading", "level": b.get("level") or 3, "text": _plain(b.get("text"))[:80]}
    if typ in ("diagram", "palace_grid", "code") or str(typ).endswith("_block") or typ in ("bazi_chart",):
        return {"type": "pan_diagram", "block": typ, "chars": len(str(b.get("raw") or b.get("text") or ""))}
    return {"type": str(typ or "unknown")}


def compile_content_ir(shufa, raw_text, sections=None):
    """编译内容 IR 并做契约诊断。sections 缺省时调用 report_adapter.source_sections。"""
    if sections is None:
        try:
            from util import report_adapter
            sections = report_adapter.source_sections(raw_text, shufa)
        except Exception:
            sections = []
    errors, warnings = [], []
    ir_sections = []
    total_points = 0
    known_points = 0
    unknown_labels = []
    for sec in sections or []:
        title = sec.get("title") or ""
        role = sec.get("role") or ""
        bts = _section_types(title, role)
        tblocks = []
        labels = []
        for b in sec.get("blocks") or []:
            tb = _typed_block(b)
            tblocks.append(tb)
            if tb["type"] == "point":
                labels.append((tb["label"], tb["semantic_key"]))
            elif tb["type"] == "point_list":
                labels.extend((x["label"], x["semantic_key"]) for x in tb["items"])
            elif tb["type"] == "verdict_card":
                labels.extend((x["label"], x["semantic_key"]) for x in tb["items"])
        for lab, key in labels:
            total_points += 1
            if key and key != "default":
                known_points += 1
            else:
                # default 只允许“结论/判断/综合/术语解读”等默认义，其余视作未命中
                if not any(w and w in lab for w in ("结论", "定性", "判断", "综合", "术语", "问事", "评级")):
                    unknown_labels.append(lab)
        # ---- 契约检查：原文五步链 ----
        if "original-five-step" in bts:
            has_quote = any(tb["type"] == "original_quote" for tb in tblocks)
            # 合并块文本特征（标签 + 引文 + 子标题）
            joined = " ".join(
                ([tb.get("text", "") for tb in tblocks if tb["type"] in ("subheading", "original_quote")]
                 + [lab for lab, _ in labels]
                 + [tb.get("text", "") for tb in tblocks if tb["type"] == "paragraph"])
            )
            checks = {
                "原文": has_quote or "原文" in joined or "引" in joined,
                "逐句白话": any(k in joined for k in ("逐句", "白话", "说白了")) or "plain" in [k for _, k in labels],
                "套到本盘": any(k in joined for k in ("套到", "放回", "本盘", "本卦", "本课", "本相", "本象")),
                "落到你身上": any(k in joined for k in ("落到你", "对你而言", "落到你身上")),
                "反例": any(k in joined for k in ("反例", "什么时候算我错", "何时算错", "证伪条件", "错")),
            }
            miss = [k for k, v in checks.items() if not v]
            if miss:
                warnings.append("小节「%s」原文五步链缺: %s" % (title[:24], "、".join(miss)))
        # ---- 契约检查：五件套 ----
        lab_keys = {lab: key for lab, key in labels}
        if any(k in lab_keys for k in ("结论", "总断")) and (
                "interpretation" in bts or "专项" in title or "断事" in title or role == "custom"):
            need = {
                "依据": any(k in lab_keys for k in ("依据", "凭据", "证据", "原文")),
                "术语解读": any("术语" in k or k in ("这个词",) for k in lab_keys),
                "落到你": any(k in lab_keys for k in ("落到你身上", "落到你", "对你而言", "套到本盘")),
                "反例": any(any(w in k for w in ("反例", "何时算错", "什么时候算我错", "证伪条件")) for k in lab_keys),
            }
            miss2 = [k for k, v in need.items() if not v]
            if miss2:
                warnings.append("小节「%s」五件套缺: %s" % (title[:24], "、".join(miss2)))
        ir_sections.append({
            "title": title,
            "role": role,
            "block_types": bts,
            "blocks": tblocks,
            "labels": [{"label": l, "semantic_key": k} for l, k in labels],
        })
    if not ir_sections:
        errors.append("未解析出任何章节（需 ## 段骨架）")
    if unknown_labels:
        warnings.append("语义键未命中标签 %d 个: %s" % (
            len(unknown_labels), "、".join(sorted(set(unknown_labels))[:10])))
    danger_hits = _DANGER_RE.findall(raw_text or "")
    if danger_hits:
        warnings.append("出现宿命词 %d 处（%s）" % (len(danger_hits), "/".join(sorted(set(danger_hits)))))
    summary = {
        "schema": "content-ir-v1",
        "art": shufa,
        "slug": design_system._shufa_slug(shufa),
        "section_count": len(ir_sections),
        "block_count": sum(len(s["blocks"]) for s in ir_sections),
        "point_count": total_points,
        "semantic_known": known_points,
        "semantic_coverage": round(known_points / total_points, 3) if total_points else 1.0,
        "errors": errors,
        "warnings": warnings,
    }
    return {"summary": summary, "sections": ir_sections}


def audit_text(shufa, raw_text, sections=None):
    ir = compile_content_ir(shufa, raw_text, sections=None if sections is None else sections)
    return ir["summary"]


def main(argv=None):
    import json
    argv = argv or sys.argv[1:]
    if len(argv) < 2:
        print("用法: python report_ir.py <术法> <厚解读.md>")
        return 2
    text = open(argv[1], encoding="utf-8").read()
    ir = compile_content_ir(argv[0], text)
    print(json.dumps(ir["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
