# -*- coding: utf-8 -*-
"""多术互参 · 统一厚解读严格校验（cross_fcfv_test --strict，合参骨架 v2）。

对齐单术 fcfv_test --strict 的检查维度，但按「七章精简合参」契约校验：
  一、各术一览 / 二、各术盘图 / 三、同题合读（五维）/ 四、同题对勘与分歧裁定 /
  五、时机与宜忌（趋吉避凶）/ 六、结论总结 / 七、风险边界与免责。

每术必须在：1.1 一览表、1.3 分工、2.x 盘图分卷、3.1–3.5 五维逐术行、4.1 对勘总表 各就其位，
且原文引文原样可查；缺一即拒绝出报告。
"""
import re

SCHEMA = "cross-thick-v1"

_CN_NUM = "[二三四五六七八九十]+"

H2_PATTERNS = (
    r"^## 一、" + _CN_NUM + r"术一览$",
    r"^## 二、" + _CN_NUM + r"术盘图$",
    r"^## 三、同题合读",
    r"^## 四、同题对勘与分歧裁定$",
    r"^## 五、时机与宜忌",
    r"^## 六、结论总结$",
    r"^## 七、风险边界",
)
H3_PATTERNS = (
    r"^### 1\.1 各术断语一览$",
    r"^### 1\.2 多术互参表$",
    r"^### 1\.3 " + _CN_NUM + r"术分工与读法$",
    r"^### 3\.1 方向",
    r"^### 3\.2 节奏",
    r"^### 3\.3 宜忌",
    r"^### 3\.4 时机",
    r"^### 3\.5 风险",
    r"^### 4\.1 对勘总表$",
    r"^### 4\.2 维度信号对照$",
    r"^### 4\.3 分歧归因与裁定$",
    r"^### 4\.4 为什么不是信号冲突$",
    r"^### 4\.5 融合三态",
    r"^### 5\.1 各术应期",
    r"^### 5\.2 趋吉",
    r"^### 5\.3 避凶",
    r"^### 5\.4 白话总结$",
    r"^### 5\.5 今日可行的一小步$",
    r"^### 6\.1 综合结论$",
    r"^### 6\.2 ",
    r"^### 6\.3 ",
)
DIM_KEYS = ("3.1", "3.2", "3.3", "3.4", "3.5")
FORBIDDEN = ("[代码]", "[映照]", "[原文推演]", "[逻辑]")
BAD_PLACEHOLDERS = ("见本术分册的盘面事实与原文依据", "见本术分册的盘面事实与原文依据。",
                    "依据：；", "依据**：；")


def _section(md, head_re):
    """取匹配到的三级/二级标题起、到下一个标题之前的片段。"""
    m = re.search(head_re, md, flags=re.M)
    if not m:
        return ""
    nxt = re.search(r"^#{2,3}\s", md[m.end():], flags=re.M)
    end = m.end() + nxt.start() if nxt else len(md)
    return md[m.start():end]


def validate_draft(md_text, reports, fusion=None, dims=None):
    """返回错误列表；空列表即通过 cross_fcfv_test --strict。"""
    errs = []
    md = md_text or ""
    for pat in H2_PATTERNS:
        if not re.search(pat, md, flags=re.M):
            errs.append("缺章节：%s" % pat)
    for pat in H3_PATTERNS:
        if not re.search(pat, md, flags=re.M):
            errs.append("缺子节：%s" % pat)
    for tag in FORBIDDEN:
        if tag in md:
            errs.append("底稿残留内部标签：%s" % tag)
    for bad in BAD_PLACEHOLDERS:
        if bad in md:
            errs.append("出现甩锅/空占位：%s" % bad)
    if "{{" in md or "}}" in md:
        errs.append("底稿残留模板占位符 {{ }}")

    dims_sec = [_section(md, r"^### " + k.replace(".", r"\.") + r"\s") for k in DIM_KEYS]
    for i, sec in enumerate(dims_sec, 1):
        if sec and len(sec) < 120:
            errs.append("3.%d 同题合读厚度不足（%d 字）" % (i, len(sec)))
    for idx, r in enumerate(reports or [], 1):
        short = r.get("short") or r.get("art") or ""
        if f"| {short} |" not in md:
            errs.append("%s 缺 1.1 一览/4.1 对勘表行" % short)
        if f"- **{short}（" not in md:
            errs.append("%s 缺 1.3 分工条目" % short)
        pan_head = r"^### 2\." + str(idx) + r"\s+" + re.escape(short) + r"盘图$"
        pan = _section(md, pan_head)
        if not pan:
            errs.append("缺第 %d 术盘图分卷：### 2.%d %s盘图" % (idx, idx, short))
        elif "【原盘图：" not in pan and "无原盘图" not in pan:
            errs.append("%s 盘图分卷既无原盘图占位、也未说明无盘" % short)
        for i, sec in enumerate(dims_sec, 1):
            if sec and f"- **{short}**：" not in sec:
                errs.append("3.%d 缺 %s 的逐术行" % (i, short))
        qs = r.get("quotes") or []
        if qs:
            frag = str(qs[0].get("quote") or "")[:10]
            if frag and frag not in md:
                errs.append("%s 原文引文未落正文：%s…" % (short, frag))
        lt = r.get("lifetime") or {}
        if r.get("art") in ("八字", "紫微斗数", "七政四余") and (lt.get("dayun") or lt.get("retro")):
            if "命理视角" not in md:
                errs.append("%s 缺命理视角/前事校验" % short)

    min_total = max(1800, 700 * max(1, len(reports or [])))
    if len(md) < min_total:
        errs.append("统一厚解读总厚度不足（%d < %d 字）" % (len(md), min_total))
    why = _section(md, r"^### 4\.4 为什么不是信号冲突$")
    if why and len(why) < 120:
        errs.append("4.4 为什么不是信号冲突说明过薄（%d 字）" % len(why))
    for k in ("**结论**", "**依据**", "**落到你身上**", "**反例**"):
        if k not in md:
            errs.append("综合结论缺字段：%s" % k)
    return errs


def assert_strict(md_text, reports, fusion=None, dims=None):
    errs = validate_draft(md_text, reports, fusion, dims)
    if errs:
        raise ValueError("cross_fcfv_test --strict 未通过：" + " | ".join(errs[:12])
                         + (" …共 %d 项" % len(errs) if len(errs) > 12 else ""))
    return True
