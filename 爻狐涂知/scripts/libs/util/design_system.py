# -*- coding: utf-8 -*-
"""报告设计系统运行时接口（design-system v1.0）。

把 design-system/ 里的 tokens、组件注册表、内容块契约、20 术蓝图接入渲染链路：
  1. 语义标签 canonical key 映射（显式 {key} 或 semanticPointKeys 别名）；
  2. 输出注入最终令牌与 data-key 语义配色 CSS（纸白/狐橙/青玉/朱砂来自 tokens.css）；
  3. audit_html：按蓝图校验必需/禁止组件与语义键覆盖（组件级防漂移）。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DS_DIR = os.path.join(ROOT, "design-system")
DS_VERSION = "1.0.0"
DS_CSS_MARKER = "/* design-system v%s */" % DS_VERSION

_CACHE = {}

_KEY_ORDER = ("plain", "landing", "counter", "evidence")
_EXPLICIT_RE = re.compile(r"^(.*?)\s*(?:\{([a-z_]+)\}|〔([a-z_]+)〕)\s*$")


def _load_json(rel):
    key = "json:" + rel
    if key not in _CACHE:
        p = os.path.join(DS_DIR, rel)
        try:
            with open(p, encoding="utf-8") as f:
                _CACHE[key] = json.load(f)
        except Exception:
            _CACHE[key] = {}
    return _CACHE[key]


def components():
    return _load_json(os.path.join("registry", "components.json"))


def block_types():
    return _load_json(os.path.join("registry", "block-types.json"))


def tokens():
    return _load_json(os.path.join("tokens", "tokens.json"))


def tokens_css():
    key = "tokens_css"
    if key not in _CACHE:
        p = os.path.join(DS_DIR, "tokens", "tokens.css")
        try:
            with open(p, encoding="utf-8") as f:
                _CACHE[key] = f.read()
        except Exception:
            _CACHE[key] = ""
    return _CACHE[key]


def _all_semantic_keys():
    """canonical key → 触发词列表（不含 default）。"""
    bt = block_types()
    kv = bt.get("semanticPointKeys") or {}
    out = {}
    for k in _KEY_ORDER:
        vals = [v for v in (kv.get(k) or []) if v]
        if vals:
            out[k] = vals
    # 其它自定义 key
    for k, vals in kv.items():
        if k in out or k == "default":
            continue
        vals = [v for v in (vals or []) if v]
        if vals:
            out[k] = vals
    return out


def semantic_key_for(label):
    """把任一中文字标签归一化为 canonical semantic key（plain/landing/counter/evidence/default）。"""
    t = re.sub(r"\s+", "", str(label or ""))
    if not t:
        return "default"
    for k, words in _all_semantic_keys().items():
        if any(w and w in t for w in words):
            return k
    return "default"


def split_label_key(label):
    """拆分显式语义键后缀：'说白了{plain}' → ('说白了','plain')。"""
    s = str(label or "").strip()
    m = _EXPLICIT_RE.match(s)
    if not m:
        return s, ""
    disp, k1, k2 = m.group(1).strip(), m.group(2) or m.group(3), ""
    k = str(k1 or "").strip().lower()
    valid = set(_all_semantic_keys()) | {"default"}
    if k in valid:
        return disp, k
    return s, ""


def normalize_label(label):
    """返回 (显示标签, canonical key)。显式键优先，否则按 semanticPointKeys 映射。"""
    disp, explicit = split_label_key(label)
    key = explicit or semantic_key_for(disp)
    return disp, key


def semantic_css():
    styles = block_types().get("semanticKeyStyles") or {}
    if not styles:
        styles = {
            "plain": {"fg": "--jade-deep", "bg": "--jade-wash"},
            "landing": {"fg": "--ochre", "bg": "--ochre-soft"},
            "counter": {"fg": "--cinnabar", "bg": "--cin-wash"},
            "evidence": {"fg": "--ink2", "bg": "--ink-wash"},
            "default": {"fg": "--fox-deep", "bg": "--fox-wash"},
        }
    rules = []
    for key, st in styles.items():
        fg, bg = st.get("fg"), st.get("bg")
        if not fg or not bg:
            continue
        rules.append('body .source-p.point[data-key="%s"]{--lpc:var(%s);--lps:var(%s)}' % (key, fg, bg))
    return "\n".join(rules)


def contract_css():
    return "\n".join([
        DS_CSS_MARKER,
        "/* canonical report tokens (design-system/tokens/tokens.css) */",
        tokens_css().strip(),
        "/* canonical semantic point-label keys */",
        semantic_css(),
    ])


def _shufa_slug(shufa):
    txt = str(shufa or "")
    pairs = (
        ("小六壬", "xiaoliuren"), ("大六壬", "daliuren"), ("六爻", "liuyao"),
        ("梅花", "meihua"), ("奇门", "qimen"), ("合婚", "hehun"),
        ("八字", "bazi"), ("紫微", "ziwei"), ("七政", "qizheng"),
        ("金口诀", "jinkoujue"), ("择日", "zeri"), ("风水", "fengshui"),
        ("投资", "touzi"), ("太乙", "taiyi"), ("射覆", "shefu"),
        ("失物", "shiwu"), ("测字", "cezi"), ("相术", "xiangshu"),
        ("天文", "tianwen"), ("多术互参", "duoshu"), ("其他", "qita"),
    )
    for k, s in pairs:
        if k in txt:
            return s
    return txt or "qita"


def blueprint_for(shufa):
    slug = _shufa_slug(shufa)
    p = os.path.join(DS_DIR, "blueprints", slug + ".json")
    key = "bp:" + slug
    if key not in _CACHE:
        try:
            with open(p, encoding="utf-8") as f:
                _CACHE[key] = json.load(f)
        except Exception:
            _CACHE[key] = {}
    return _CACHE[key]


def numeric_heading_title(slug, key):
    """按蓝图 sectionIndex 把编号（如 4.2）解析回规范节标题，供编号漂移时回退。"""
    bp = blueprint_for(slug)
    for item in bp.get("sectionIndex") or []:
        if str(item.get("no")) == str(key):
            return item.get("title") or ""
    return ""


def _root_class_map():
    out = {}
    for c in components().get("components") or []:
        rc = c.get("rootClass")
        if rc:
            out[c.get("id")] = rc
    return out


def inject_contract(html, shufa):
    """向已渲染 HTML 注入设计系统契约：最终令牌 + data-key 语义 CSS + data-ds-version。"""
    if not html or DS_CSS_MARKER in html:
        return html
    slug = _shufa_slug(shufa)
    # 先给真实 <body> 打契约属性，再注入契约样式——契约样式注释里含 <body ...> 示例文本，
    # 若先注入样式，正则的第一处命中会落到 <style> 注释里，真实 body 反而拿不到属性。
    def _mark_body(m):
        tag = m.group(0)
        if "data-ds-version=" in tag:
            return tag
        return tag[:-1].rstrip() + ' data-ds-version="%s" data-ds-art="%s">' % (DS_VERSION, slug)
    html = re.sub(r"<body\b[^>]*>", _mark_body, html, count=1)
    html = html.replace('</style>', "\n" + contract_css() + "\n</style>", 1)
    if '<meta name="ds-version"' not in html:
        html = html.replace("</head>",
                            '<meta name="ds-version" content="%s">\n<meta name="ds-blueprint" content="%s">\n</head>'
                            % (DS_VERSION, slug), 1)
    return html


def _has_component(soup, root_or_id, class_set=None, rc_map=None):
    """检查组件是否存在于 HTML（按注册表 rootClass 或直接 class）。"""
    rc_map = rc_map if rc_map is not None else _root_class_map()
    rc = rc_map.get(root_or_id, root_or_id)
    if "或" in str(rc):
        return any(_has_component(soup, x.strip(), class_set, rc_map)
                   for x in str(rc).split("或") if x.strip())
    if not rc:
        return False
    if rc in ("h2", "h3"):
        return soup.find(rc) is not None
    # 简单 class 名：直接查一次遍历得到的 class 集合，避免每个组件都整树 select
    if class_set is not None and re.match(r"^[A-Za-z][\w-]*$", str(rc)):
        return rc in class_set
    # 支持 "source-p" / "def-list.bound" / "zw-path.zw-luopan" 等复合选择器
    try:
        if re.match(r"^[A-Za-z]", rc):
            return bool(soup.select("." + rc))
        return bool(soup.select(rc))
    except Exception:
        return False


def audit_html(html, shufa, soup=None):
    """设计系统组件级审计：必需/禁止组件、data-key 语义键、令牌与版本注入。

    `soup` 可由调用方传入已解析的 BeautifulSoup，避免重复解析同一份 HTML。
    """
    fails, warns = [], []
    if not html:
        return {"ok": False, "fails": ["empty html"], "warnings": [], "metrics": {}}
    if DS_CSS_MARKER not in html:
        fails.append("未注入 design-system 契约样式（DS_CSS_MARKER 缺失）")
    if "body[data-shufa]" not in html or "--fox:" not in html:
        fails.append("未找到 design-system 最终令牌（body[data-shufa] / --fox）")
    if soup is None:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    rc_map = _root_class_map()
    class_set = set()
    for el in [body] + list(body.find_all(True)):
        cls = el.get("class")
        if cls:
            class_set.update(cls)
    if body.get("data-ds-version") != DS_VERSION:
        fails.append("body 缺 data-ds-version")
    if not body.get("data-shufa"):
        fails.append("body 缺 data-shufa")
    elif body.get("data-shufa") != _shufa_slug(shufa):
        fails.append("body data-shufa 与术法不符：%s ≠ %s" % (body.get("data-shufa"), _shufa_slug(shufa)))
    bp = blueprint_for(shufa)
    if not bp:
        warns.append("找不到蓝图：%s" % shufa)
    # 必需组件 / 必需类
    required_classes = list(bp.get("requiredClasses") or [])
    if body.get("data-shufa") == "ziwei" or _shufa_slug(shufa) == "ziwei":
        required_classes = list((components().get("ziweiRequired") or []))
    missing = []
    for token in required_classes:
        if token == "zw-board-or-zw-luopan":
            alts = ["zw-board", "zw-luopan"]
        else:
            alts = [x.strip() for x in str(token).split("或") if x.strip()]
        ok_any = False
        for alt in alts:
            if alt == "zw-luopan":
                if "zw-luopan" in class_set or "zw-path" in class_set:
                    ok_any = True
                    break
            elif alt in class_set:
                ok_any = True
                break
        if not ok_any:
            missing.append(token)
    if missing:
        fails.append("缺失必需组件/类：%s" % ", ".join(missing))
    # 对非紫微：按蓝图 requiredComponents 里 registry ids 检查
    if _shufa_slug(shufa) != "ziwei":
        miss_comp = []
        for cid in bp.get("requiredComponents") or []:
            if not _has_component(soup, cid, class_set=class_set, rc_map=rc_map):
                miss_comp.append(cid)
        if miss_comp:
            fails.append("缺失蓝图必需组件：%s" % ", ".join(miss_comp))
    # 禁止组件
    forbidden = list(bp.get("forbiddenComponents") or [])
    if _shufa_slug(shufa) == "ziwei":
        forbidden = list(components().get("forbiddenForZiwei") or forbidden)
    present_forbidden = []
    for c in forbidden:
        if c and c in class_set:
            present_forbidden.append(c)
    if present_forbidden:
        fails.append("出现禁止组件：%s" % ", ".join(present_forbidden))
    # 语义键覆盖
    labels, keys = [], []
    for p in soup.select(".source-p.point"):
        lab_el = p.select_one(".p-label")
        lab = lab_el.get_text(" ", strip=True) if lab_el else ""
        key = p.get("data-key") or ""
        if not key:
            key = semantic_key_for(lab)
        labels.append(lab)
        keys.append(key)
    total = len(labels)
    known = sum(1 for k in keys if k and k != "default")
    unknown = []
    default_words = set((block_types().get("semanticPointKeys") or {}).get("default") or [])
    for lab, k in zip(labels, keys):
        if k == "default" and lab and not any(w and w in lab for w in default_words):
            unknown.append(lab)
    if not total:
        warns.append("未发现 .source-p.point 语义标签行")
    if unknown:
        warns.append("语义键未命中标签 %d 个（例：%s）" % (len(unknown), "、".join(sorted(set(unknown))[:6])))
    metrics = {
        "requiredMissing": missing,
        "forbiddenFound": present_forbidden,
        "pointRows": total,
        "semanticKnown": known,
        "semanticCoverage": round(known / total, 3) if total else 1.0,
        "unknownLabels": sorted(set(unknown)),
    }
    return {"ok": not fails, "fails": fails, "warnings": warns, "metrics": metrics,
            "designSystemVersion": DS_VERSION, "blueprint": _shufa_slug(shufa)}


def main(argv=None):
    import sys
    argv = argv or sys.argv[1:]
    if len(argv) < 2:
        print("用法: python design_system.py <术法> <report.html>")
        return 2
    html = open(argv[1], encoding="utf-8").read()
    print(json.dumps(audit_html(html, argv[0]), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
