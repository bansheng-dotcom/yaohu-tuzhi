# -*- coding: utf-8 -*-
"""多术互参 · 盘面展卷渲染器（Phase 2）。

职责：把单术成稿里的原盘面 DOM 原样包进 `.xh-pan-scope[data-src]`，
并把源样式严格作用域化（只保留命中嵌入 DOM 的规则 + 通用变量 + @media），
确保多术报告里的盘面与单术金标由同一套 DOM/CSS 产生，不靠事后猜前缀/补救。

对外 API：
  render_scope_html(slug, raw_blocks) -> str
  scoped_pan_css(css, slug, dom_classes) -> str
  split_css_rules(css) / dom_classes(html) / scope_selector(sel, slug)
"""
import re


def split_css_rules(css):
    out, i, n = [], 0, len(css or "")
    while i < n:
        while i < n and css[i].isspace():
            i += 1
        if i >= n:
            break
        if css.startswith("/*", i):
            j = css.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        start, j, depth, quote = i, i, 0, None
        while j < n:
            ch = css[j]
            if quote:
                if ch == "\\":
                    j += 2
                    continue
                if ch == quote:
                    quote = None
            else:
                if ch in ("\"", "'"):
                    quote = ch
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        j += 1
                        break
                elif ch == ";" and depth == 0:
                    j += 1
                    break
            j += 1
        out.append(css[start:j].strip())
        i = j
    return [x for x in out if x]


def dom_classes(html_snip):
    cls = set()
    for m in re.finditer(r'class="([^"]+)"', html_snip or ""):
        cls.update(x for x in m.group(1).split() if x)
    return cls


def scope_selector(sel, slug):
    scope = f'.xh-pan-scope[data-src="{slug}"]'
    s = sel.strip()
    s = re.sub(r'body\s*\[\s*data-shufa\s*=\s*["\']?' + re.escape(slug) + r'["\']?\s*\]',
               '', s).strip()
    if s in ("", "body", "html", ":root", "*"):
        return scope
    # 嵌入展卷位于 .page 内：剥掉前端 html / body / .page 祖先链（含直接子组合器）
    while True:
        new = re.sub(r'^(?:html|body(?:\[[^\]]*\])?|\.page)\s*(?:>\s*|\s+)', '', s)
        if new == s:
            break
        s = new.strip()
    s = re.sub(r'^(?:html|body|:root)\s*(?=[>+~.:#\[]|$)', '', s).strip()
    if not s or s == "*":
        return scope
    return f'body[data-shufa="duoshu"] {scope} {s}'


def scoped_pan_css(css, slug, dom_classes_set):
    """源成稿样式 → 只保留命中嵌入 DOM 的规则（含通用类 / 变量 / 媒体查询），
    并把每个选择器严格改写进该术展卷作用域，保留原规则顺序。"""
    out = []
    for ch in split_css_rules(css or ""):
        if ch.startswith(("@media", "@supports")):
            b0, b1 = ch.find("{"), ch.rfind("}")
            if b0 < 0 or b1 < 0:
                continue
            inner = scoped_pan_css(ch[b0 + 1:b1], slug, dom_classes_set)
            if inner.strip():
                out.append(ch[:b0 + 1] + inner + "}")
            continue
        if ch.startswith(("@keyframes", "@font-face")):
            out.append(ch)
            continue
        if ch.startswith("@"):
            continue
        if "{" not in ch:
            continue
        head, rest = ch.split("{", 1)
        body = rest.rsplit("}", 1)[0]
        kept = []
        for s in [x.strip() for x in head.split(",") if x.strip()]:
            cls = set(re.findall(r"\.([A-Za-z_][\w-]*)", s))
            is_base = bool(re.match(r"^(?:html\s*)?body(?:\[[^\]]*\])?\s*$", s)) or s in (
                "html", ":root", "*")
            has_var = "--" in body
            if (cls & dom_classes_set) or (is_base and has_var) or (slug and f'data-shufa="{slug}"' in s):
                kept.append(scope_selector(s, slug))
        if kept:
            out.append(", ".join(kept) + "{" + body + "}")
    return "\n".join(out)


def render_scope_html(slug, raw_blocks, head=None):
    """包原盘面 DOM；head 给定时加「盘卷题头 / 读图注脚」两层展卷框。

    head 只允许盘型、分工、读图要点这类结构性信息（由调用方从 PAN_META 取），
    不重复盘面里的断语，也不生成盘眼摘要（xh-pan-essence）。
    """
    inner = ('<div class="xh-pan-raw">' + "".join(raw_blocks) + "</div>"
             if raw_blocks else
             '<p class="xh-pan-fallback">（源报告未提供可嵌入盘面图，详见原分册）</p>')
    hd = ft = ""
    if head:
        hd = ('<header class="xh-pan-head">'
              f'<span class="xh-pan-no">{head.get("no", "")}</span>'
              f'<b class="xh-pan-name">{head.get("name", "")}</b>'
              f'<em class="xh-pan-role">{head.get("role", "")}</em>'
              f'<span class="xh-pan-shape">{head.get("shape", "")}</span>'
              '</header>')
        if head.get("hint"):
            ft = (f'<footer class="xh-pan-hint"><i>读图</i>'
                  f'<span>{head["hint"]}</span></footer>')
    return f'<section class="xh-pan-scope" data-src="{slug}">{hd}{inner}{ft}</section>'
