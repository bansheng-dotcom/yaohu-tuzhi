# -*- coding: utf-8 -*-
"""报告 CSS 级联清理：渲染期剔除被后置规则完全覆盖的死声明，保证样式表可维护。

分层样式（基础 _CSS → 编辑层 → Art 层 → 逐术图鉴 → 契约样式）以「后置覆盖」方式叠加。
本模块在输出 HTML 前做一次静态级联收敛，只删除**可证明等价**的死声明：

  A. 同上下文（同一 @media/@supports 作用域）、同选择器（逐选择器拆分后完全一致）、
     同属性、后置声明重要性不低于前置时，前置声明必然被覆盖，删除；
  B. 后置选择器为 `body ` + 前置选择器且后置带 !important 时，前置同属性声明被覆盖，删除；
  C. 后置为通配 `*`（或 `*::before` / `*::after`）的 !important 声明，删除前置非 !important 同属性声明。

只做声明级删除与空规则/空 @media 收敛，不改选择器、不改保留声明的值与顺序；注释保留。
`scan()` 用于回归门：清理后的 CSS 死声明数必须为 0。
"""
import re

_SHADOW_SRC = None


# ---------------------------------------------------------------- 基础解析

def _skip_ws_comments(css, i, n):
    while i < n:
        c = css[i]
        if c in " \t\r\n\f":
            i += 1
            continue
        if c == "/" and i + 1 < n and css[i + 1] == "*":
            j = css.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        break
    return i


def _strip_comments(s):
    if "/*" not in s:
        return s
    return re.sub(r"/\*.*?\*/", " ", s, flags=re.S)


def _iter_blocks(css, start, end):
    """按本层嵌套顺序给出块：dict(kind, pstart, prelude, open, close, end)。

    kind='at' 为 @ 规则；kind='rule' 为普通样式规则；无块 @ 规则（@import/@charset）跳过。
    """
    i = start
    while i < end:
        i = _skip_ws_comments(css, i, end)
        if i >= end:
            break
        pstart = i
        j = i
        depth = 0
        while j < end:
            c = css[j]
            if c == "/" and j + 1 < end and css[j + 1] == "*":
                k = css.find("*/", j + 2)
                j = end if k < 0 or k + 2 > end else k + 2
                continue
            if c in "\"'":
                q = c
                j += 1
                while j < end and css[j] != q:
                    if css[j] == "\\":
                        j += 1
                    j += 1
                j += 1
                continue
            if c in "([":
                depth += 1
            elif c in ")]":
                depth = max(0, depth - 1)
            elif depth == 0 and c in "{;}":
                break
            j += 1
        if j >= end:
            break
        if css[j] in ";}":
            # 无块 @ 规则，跳过
            i = j + 1
            continue
        prelude_raw = css[pstart:j]
        open_ = j
        d = 1
        k = j + 1
        while k < end and d > 0:
            c = css[k]
            if c == "/" and k + 1 < end and css[k + 1] == "*":
                e = css.find("*/", k + 2)
                k = end if e < 0 or e + 2 > end else e + 2
                continue
            if c in "\"'":
                q = c
                k += 1
                while k < end and css[k] != q:
                    if css[k] == "\\":
                        k += 1
                    k += 1
                k += 1
                continue
            if c == "{":
                d += 1
            elif c == "}":
                d -= 1
            k += 1
        close_ = k - 1
        prelude = _strip_comments(prelude_raw).strip()
        yield {
            "kind": "at" if prelude.startswith("@") else "rule",
            "pstart": pstart, "prelude_raw": prelude_raw, "prelude": prelude,
            "open": open_, "close": close_, "end": k,
        }
        i = k


def _norm_sel(s):
    return re.sub(r"\s+", " ", _strip_comments(s)).strip()


def _split_selectors(prelude):
    out, depth, cur, i, n = [], 0, [], 0, len(prelude)
    while i < n:
        ch = prelude[i]
        if ch in "\"'":
            q = ch
            cur.append(ch)
            i += 1
            while i < n and prelude[i] != q:
                cur.append(prelude[i])
                i += 1
            if i < n:
                cur.append(prelude[i])
        elif ch in "([":
            depth += 1
            cur.append(ch)
        elif ch in ")]":
            depth = max(0, depth - 1)
            cur.append(ch)
        elif ch == "," and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    if cur:
        out.append("".join(cur))
    return [_norm_sel(s) for s in out if _norm_sel(s)]


def _parse_decls(css, body_start, body_end):
    """解析一条规则体，返回声明列表（含绝对起止用于删除）。"""
    decls = []
    i = body_start
    n = body_end
    seg_start = i
    depth = 0
    while i <= n:
        at_end = i == n
        c = css[i] if not at_end else ";"
        if not at_end:
            if c == "/" and i + 1 < n and css[i + 1] == "*":
                k = css.find("*/", i + 2)
                i = n if k < 0 or k + 2 > n else k + 2
                continue
            if c in "\"'":
                q = c
                i += 1
                while i < n and css[i] != q:
                    if css[i] == "\\":
                        i += 1
                    i += 1
                i += 1
                continue
            if c in "([":
                depth += 1
                i += 1
                continue
            if c in ")]":
                depth = max(0, depth - 1)
                i += 1
                continue
        if c == ";" and depth == 0:
            raw = css[seg_start:i]
            semi = i
            clean = _strip_comments(raw)
            if ":" in clean:
                k0 = seg_start + (len(raw) - len(raw.lstrip()))
                # 精确收缩到声明文本的起止
                lead = len(raw) - len(raw.lstrip())
                trail = len(raw) - len(raw.rstrip())
                dstart = seg_start + lead
                dend = i - trail
                body = clean.strip()
                colon = body.find(":")
                prop = body[:colon].strip()
                val = body[colon + 1:].strip()
                if re.match(r"^[-a-zA-Z_][-a-zA-Z0-9_]*$", prop):
                    imp = bool(re.search(r"!\s*important\s*$", val, re.I))
                    decls.append({
                        "prop": prop.lower(), "val": val, "imp": imp,
                        "start": dstart, "end": dend, "semi_end": min(semi + 1, body_end),
                        "has_semi": semi < n,
                    })
            seg_start = i + 1
        i += 1
    return decls


# ---------------------------------------------------------------- 一级清洗

_RECURSE_AT = ("@media", "@supports")


def _collect(css, start, end, ctx, rules):
    for b in _iter_blocks(css, start, end):
        if b["kind"] == "rule":
            decls = _parse_decls(css, b["open"] + 1, b["close"])
            if not decls:
                continue
            sels = _split_selectors(b["prelude"])
            rules.append({"ctx": ctx, "block": b, "sels": sels, "decls": decls})
        else:
            low = b["prelude"].lower()
            if low.startswith(_RECURSE_AT):
                nctx = ctx + (re.sub(r"\s+", " ", b["prelude"]),)
                _collect(css, b["open"] + 1, b["close"], nctx, rules)


def _is_pseudo_only(sel):
    return bool(re.search(r"(::|:(?:before|after|first-line|first-letter)\b)", sel))


def _universal_cover(sel, later_sels):
    """通配 important 是否必然覆盖 sel：* 覆盖普通元素；*::before/*::after 覆盖对应伪元素。"""
    plain = [s for s in later_sels if s == "*"]
    if not _is_pseudo_only(sel) and "*" in later_sels:
        return True
    for tag in ("::before", ":before", "::after", ":after"):
        if sel.endswith(tag):
            return any(l.endswith(tag) and l.startswith("*") for l in later_sels) or tag in later_sels
    return False


def _plan(css):
    """收集规则与声明条目，返回 (rules, dead_by_rule)。dead_by_rule[r][di] = True 表示可删。"""
    import bisect
    rules = []
    _collect(css, 0, len(css), (), rules)
    # 条目：每条声明的每个选择器一条 (order, ctx, sel, prop, imp, ridx, didx)
    entries = []
    for ridx, r in enumerate(rules):
        for di, d in enumerate(r["decls"]):
            for sel in r["sels"]:
                entries.append((len(entries), r["ctx"], sel, d["prop"], d["imp"], ridx, di))
    groups = {}
    for e in entries:
        groups.setdefault((e[1], e[2], e[3]), []).append(e)
    dead_entry = [False] * len(entries)
    # A：同选择器同属性。逆序扫描：非 important 被任意后置声明覆盖；important 只被后置 important 覆盖。
    for _key, lst in groups.items():
        seen_any = False
        seen_imp = False
        for e in reversed(lst):
            imp = e[4]
            if (imp and seen_imp) or ((not imp) and seen_any):
                dead_entry[e[0]] = True
            seen_any = True
            if imp:
                seen_imp = True
    # B/C 的索引：后置 important 条目按 (ctx, prop, sel) 归组，取有序 order 列表供二分
    imp_by_sel = {}
    univ_by_prop = {}
    for e in entries:
        if not e[4]:
            continue
        imp_by_sel.setdefault((e[1], e[3], e[2]), []).append(e[0])
        if e[2] == "*" or re.match(r"^\*::?(?:before|after)$", e[2]):
            univ_by_prop.setdefault((e[1], e[3]), []).append((e[0], e[2]))
    def _any_later(orders, order):
        i = bisect.bisect_right(orders, order)
        return i < len(orders)
    for e in entries:
        if dead_entry[e[0]]:
            continue
        order, ctx, sel, prop, imp, ridx, didx = e
        # B：body 前缀 + !important
        body_orders = imp_by_sel.get((ctx, prop, "body " + sel))
        if body_orders and _any_later(body_orders, order):
            dead_entry[e[0]] = True
            continue
        # C：通配 !important 覆盖前置非 important
        if not imp:
            for u_order, u_sel in univ_by_prop.get((ctx, prop), ()):
                if u_order <= order:
                    continue
                if u_sel == "*":
                    if not _is_pseudo_only(sel):
                        dead_entry[e[0]] = True
                        break
                elif _universal_cover(sel, [u_sel]):
                    dead_entry[e[0]] = True
                    break
    # 声明级聚合：某条声明只有在它挂的每个选择器条目都判死时才能删
    dead_by_rule = []
    per_rule = [dict() for _ in rules]
    for e in entries:
        per_rule[e[5]].setdefault(e[6], []).append(dead_entry[e[0]])
    for ridx, r in enumerate(rules):
        per = per_rule[ridx]
        flags = [bool(per.get(di)) and all(per[di]) for di in range(len(r["decls"]))]
        dead_by_rule.append(flags)
    return rules, dead_by_rule


def clean_css(css):
    """清理一段 CSS，返回 (cleaned_css, stats)。"""
    rules, dead_by_rule = _plan(css)
    stats = {"css_in": len(css), "rules": len(rules), "decls_removed": 0,
             "rules_removed": 0, "media_removed": 0}
    if not rules:
        stats["css_out"] = len(css)
        stats["dead_left"] = 0
        return css, stats
    rmap = {}
    for ridx, r in enumerate(rules):
        rmap[id(r["block"])] = ridx
    # 规则级改写信息：block pstart/end → 新文本 or None(整条删除)
    repl = {}
    for ridx, r in enumerate(rules):
        b = r["block"]
        flags = dead_by_rule[ridx]
        if all(flags):
            repl[b["pstart"]] = None
            stats["rules_removed"] += 1
            stats["decls_removed"] += len(r["decls"])
            continue
        if not any(flags):
            continue
        body = css[b["open"] + 1:b["close"]]
        edits = []
        for di, d in enumerate(r["decls"]):
            if not flags[di]:
                continue
            stats["decls_removed"] += 1
            edits.append((d["start"] - (b["open"] + 1), d["semi_end"] - (b["open"] + 1)))
        edits.sort(reverse=True)
        nb = body
        for s, e in edits:
            nb = nb[:s] + nb[e:]
        repl[b["pstart"]] = b["prelude_raw"] + "{" + nb + "}"

    def rebuild(start, end):
        out = []
        pos = start
        for b in _iter_blocks(css, start, end):
            out.append(css[pos:b["pstart"]])
            if b["pstart"] in repl:
                r = repl[b["pstart"]]
                if r is not None:
                    out.append(r)
                pos = b["end"]
                continue
            if b["kind"] == "at" and b["prelude"].lower().startswith(_RECURSE_AT):
                inner = rebuild(b["open"] + 1, b["close"])
                if not any(ch == "{" for ch in inner):
                    stats["media_removed"] += 1
                else:
                    out.append(b["prelude_raw"] + "{" + inner + "}")
                pos = b["end"]
                continue
            out.append(css[b["pstart"]:b["end"]])
            pos = b["end"]
        out.append(css[pos:end])
        return "".join(out)

    cleaned = rebuild(0, len(css))
    stats["css_out"] = len(cleaned)
    stats["dead_left"] = scan(cleaned)["dead_decls_total"]
    return cleaned, stats


def scan(css):
    """扫描 CSS 中仍存在的可证明失效声明（应为 0）。"""
    rules, dead_by_rule = _plan(css)
    total = sum(1 for f in dead_by_rule for x in f if x)
    full_rules = sum(1 for f in dead_by_rule if f and all(f))
    return {"rules": len(rules), "dead_decls_total": total, "dead_full_rules": full_rules}


_STYLE_RE = re.compile(r"(<style\b[^>]*>)(.*?)(</style>)", re.S | re.I)
_CLEAN_CACHE = {}


def clean_html(html):
    """清理 HTML 内所有 <style> 的 CSS，返回 (html, stats)。"""
    agg = {"blocks": 0, "css_in": 0, "css_out": 0, "decls_removed": 0,
           "rules_removed": 0, "media_removed": 0, "dead_left": 0}

    def _sub(m):
        css = m.group(2)
        if not css.strip():
            return m.group(0)
        key = (len(css), hash(css))
        hit = _CLEAN_CACHE.get(key)
        if hit is None:
            hit = clean_css(css)
            if len(_CLEAN_CACHE) >= 4:
                _CLEAN_CACHE.clear()
            _CLEAN_CACHE[key] = hit
        cleaned, st = hit
        agg["blocks"] += 1
        for k in ("css_in", "css_out", "decls_removed", "rules_removed", "media_removed", "dead_left"):
            agg[k] += st.get(k, 0)
        return m.group(1) + cleaned + m.group(3)

    out = _STYLE_RE.sub(_sub, html)
    return out, agg
