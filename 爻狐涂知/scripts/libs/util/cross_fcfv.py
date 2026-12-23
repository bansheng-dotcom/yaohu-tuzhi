# -*- coding: utf-8 -*-
"""多术互参 · 统一厚解读严格校验（cross_fcfv_test --strict，Phase 3）。

对齐单术 fcfv_test --strict 的检查维度：
  章节结构完整 / 每术字段完整 / 每术厚度底线 / 引文取典齐全 /
  链路与影响评估字段 / 去内部标签 / 无甩锅式占位。
"""
import re

SCHEMA = "cross-thick-v1"
REQUIRED_H2 = (
    "## ① 多术总览（盘面事实）",
    "## ② 各术盘面展卷（一术一盘）",
    "## ③ 异同对照",
    "## ④ 原文依据（各术取典对照）",
    "## ⑤ 综合结论",
    "## ⑥ 应期与观察刻度",
    "## ⑦ 趋吉避凶",
    "## ⑧ 风险边界",
)
REQUIRED_H3 = (
    "### 1.1 各术断语一览", "### 1.2 多术互参表",
    "### 3.1 盘面形态对照", "### 3.3 融合三态", "### 3.4 不同在哪",
    "### 3.5 同在哪", "### 3.6 融合小结",
    "### 4.1 各术取典一览", "### 4.2 取典同异",
    "### 7.1 趋吉", "### 7.2 避凶", "### 7.3 白话总结", "### 7.4 今日可行的一小步",
)
ART_FIELDS = ("本术分工", "盘面形态", "本术盘眼", "盘面图位", "本术结论",
              "依据", "原文依据", "分册锚点", "术语解读", "落到你身上", "反例")
FORBIDDEN = ("[代码]", "[映照]", "[原文推演]", "[逻辑]")
BAD_PLACEHOLDERS = ("见本术分册的盘面事实与原文依据", "见本术分册的盘面事实与原文依据。",
                    "依据：；", "依据**：；")


def _art_section(md, idx, short):
    """取 `### 2.{idx} {short} · 本术盘面` 到下一个 ###/## 之前。"""
    m = re.search(r'^### 2\.' + str(idx) + r'\s+' + re.escape(short) + r'[^\n]*\n',
                  md, flags=re.M)
    if not m:
        return ""
    start = m.start()
    nxt = re.search(r'^#{2,3}\s', md[m.end():], flags=re.M)
    end = m.end() + nxt.start() if nxt else len(md)
    return md[start:end]


def validate_draft(md_text, reports, fusion=None, dims=None):
    """返回错误列表；空列表即通过 cross_fcfv_test --strict。"""
    errs = []
    md = md_text or ""
    for h in REQUIRED_H2:
        if h not in md:
            errs.append("缺章节：%s" % h)
    for h in REQUIRED_H3:
        if h not in md:
            errs.append("缺子节：%s" % h)
    for tag in FORBIDDEN:
        if tag in md:
            errs.append("底稿残留内部标签：%s" % tag)
    for bad in BAD_PLACEHOLDERS:
        if bad in md:
            errs.append("出现甩锅/空占位：%s" % bad)
    if "{{" in md or "}}" in md:
        errs.append("底稿残留模板占位符 {{ }}")
    for i, r in enumerate(reports or [], 1):
        sec = _art_section(md, i, r.get("short") or r.get("art"))
        if not sec:
            errs.append("缺第 %d 术分卷：%s" % (i, r.get("short") or r.get("art")))
            continue
        for f in ART_FIELDS:
            if f == "盘面图位":
                ok = "**盘面图位 · " in sec or "**盘面图位**" in sec
            else:
                ok = f"**{f}**" in sec
            if not ok:
                errs.append("%s 分卷缺字段：%s" % (r.get("short"), f))
        if len(sec) < 260:
            errs.append("%s 分卷厚度不足（%d 字）" % (r.get("short"), len(sec)))
        lt = r.get("lifetime") or {}
        if r.get("art") in ("八字", "紫微斗数", "七政四余") and (lt.get("dayun") or lt.get("retro")):
            if "命理视角" not in sec:
                errs.append("%s 分卷缺命理视角/前事校验" % r.get("short"))
    min_total = max(1500, 600 * max(1, len(reports or [])))
    if len(md) < min_total:
        errs.append("统一厚解读总厚度不足（%d < %d 字）" % (len(md), min_total))
    # 取典章必须按术列出原句：每术至少一行，或有明确无引文说明
    quote_sec = md.split("### 4.1 各术取典一览", 1)[-1].split("### 4.2", 1)[0]
    for r in reports or []:
        short = r.get("short") or ""
        qs = r.get("quotes") or []
        if qs and f"| {short} |" not in quote_sec:
            errs.append("4.1 取典表缺 %s 的原文行" % short)
        if not qs and short and f"| {short} |" not in quote_sec:
            errs.append("4.1 取典表缺 %s 的规则推演说明行" % short)
    if "### 4.2 取典同异" in md:
        for k in ("共同取典", "各术专取", "取典原则"):
            if k not in md.split("### 4.2", 1)[1]:
                errs.append("4.2 取典同异缺：%s" % k)
    # 综合结论/融合链路字段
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
