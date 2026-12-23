# -*- coding: utf-8 -*-
"""多术互参合并报告（P0：结构化互参事实 + 五维融合 + 可回指异同）。

设计要点（对齐 SKILL.md 第十节 + 投资占验多术并列范式）：
  1. **一术一盘原样展卷**：从各术成稿 HTML 抽原盘图 + 读法图例 + 本术独有盘面图鉴 + 源样式原样嵌入。
  2. **结构化互参信号（cross-facts-v1）**：优先读单术报告 `<meta name="yaohu-cross-facts">`，
     缺失时由 `util.cross_facts` 从文本兜底抽取（方向等级带 / 节奏三段 / 宜忌 / 时机 / 风险）。
  3. **合并前一致性校验**：各术问事、占时必须一致，不一致拒绝合并（`--allow-mismatch` 才放行）。
  4. **五维融合裁决**：方向（等级带）/ 节奏（三段）/ 宜忌 / 时机 / 风险分别裁决；
     同侧比方向时区分「一致 / 档位差 / 信号冲突」，冲突降级为「仅供参考」。
"""
from __future__ import annotations

import json as _json
import os
import re

from judge import cross as _cross
from judge import rules as _rules
from util import cross_facts as _xf

SHUFA = "多术互参"

ART_ALIASES = {
    "梅花易数": "梅花易数", "梅花": "梅花易数",
    "六爻纳甲": "六爻", "六爻": "六爻",
    "小六壬": "小六壬",
    "大六壬": "大六壬",
    "金口诀": "金口诀",
    "奇门遁甲": "奇门遁甲", "奇门": "奇门遁甲",
    "太乙神数": "太乙神数", "太乙": "太乙神数",
    "八字命理": "八字", "八字": "八字", "四柱": "八字",
    "紫微斗数": "紫微斗数", "紫微": "紫微斗数",
    "七政四余": "七政四余", "七政": "七政四余",
    "风水堪舆": "风水堪舆", "风水": "风水堪舆",
    "择日": "择日", "投资占验": "投资占验",
    "八字合婚": "合婚", "合婚": "合婚",
    "射覆": "射覆", "失物寻人": "失物寻人",
    "测字": "测字", "相术": "相术", "天文占": "天文占", "其他": "其他",
}
_SHORT = {"梅花易数": "梅花", "紫微斗数": "紫微", "奇门遁甲": "奇门",
          "太乙神数": "太乙", "风水堪舆": "风水"}

SLUGS = {
    "梅花易数": "meihua", "六爻": "liuyao", "小六壬": "xiaoliuren", "大六壬": "daliuren",
    "金口诀": "jinkoujue", "奇门遁甲": "qimen", "太乙神数": "taiyi", "八字": "bazi",
    "紫微斗数": "ziwei", "七政四余": "qizheng", "风水堪舆": "fengshui", "择日": "zeri",
    "投资占验": "touzi", "合婚": "hehun", "射覆": "shefu", "失物寻人": "shiwu",
    "测字": "cezi", "相术": "xiangshu", "天文占": "tianwen", "其他": "qita",
}

PAN_META = {
    "梅花易数": ("五卦并置盘（本卦 · 互卦 · 变卦 · 错卦 · 综卦）+ 体用 / 卦气",
              "体卦与用卦谁生谁克、卦气旺衰、动爻变卦，以及互卦过程与变卦落点"),
    "小六壬": ("六宫环 + 三步掐指（月宫 → 日宫 → 时宫）",
             "月、日、时三宫连续顺数，最终以时宫落宫定快慢吉凶"),
    "择日": ("日课盘（日课四柱 + 建除黄道值神 + 吉神凶煞 + 宜忌 + 十二时辰）",
           "当日建除、黄道值神、神煞、冲煞胎神、宜忌与十二时辰吉凶"),
    "六爻": ("六爻卦盘（本卦 / 变卦 + 六神六亲世应 + 动变）",
           "用神旺衰、世应生克、动爻变爻，定一事成败"),
    "大六壬": ("四课三传盘", "四课三传、天将神煞与课体，定人事情态与应期"),
    "奇门遁甲": ("九宫盘（八门 · 九星 · 八神 + 天地盘干）", "用神落宫、门星神组合，定方位与时机"),
    "金口诀": ("四位盘（人元 · 贵神 · 将神 · 地分）", "四位生克、五动三动与用爻，定事体与来意"),
    "太乙神数": ("太乙十六宫盘", "主客算、格局与太乙落宫，定主客胜负大势"),
    "八字": ("四柱命盘 + 大运流年", "日主旺衰、格局调候、喜忌与大运流年"),
    "紫微斗数": ("十二宫星盘 + 四化飞星", "命宫身宫、三方四正、四化飞星与大限流年"),
    "七政四余": ("七政四余星盘", "命宫、星曜落宫强弱、相位与行限"),
    "风水堪舆": ("九宫飞星盘 + 二十四山", "坐向、命卦、流年飞星与方位布局"),
    "投资占验": ("六爻 × 梅花双盘 + 五档时间窗矩阵", "方向倾向、时间窗、风险信号与六术加权合力"),
    "合婚": ("男女两造命盘合参", "日柱合配、五行互补与六维合婚"),
    "射覆": ("射覆取象盘", "取象特征画像与候选物"),
    "失物寻人": ("失物寻人盘", "方位、藏处、能否寻回"),
    "测字": ("拆字取格盘（无起盘）", "字形拆解、字义取格与六神主事"),
    "相术": ("面相骨相谱（无起盘）", "五官三停、骨相气色与神韵"),
    "天文占": ("星象占盘（无起盘）", "星曜位置、天象分类与占辞"),
    "其他": ("特殊占盘（灵棋 / 易林 / 解梦等）", "卦辞林辞与梦象取义"),
}

PAN_BLOCKS = {
    "梅花易数": [".mh-hexes", ".mh-tiyong", ".mh-camp"],
    "小六壬": [".xl-steps", ".xl-palaces"],
    "择日": [".zr-dayu", ".zr-spirits", ".zr-yiji", ".zr-hours"],
    "六爻": [".ly-lines", ".ly-fives"],
    "大六壬": [".lj-four", ".lj-three"],
    "奇门遁甲": [".qm-palaces"],
    "金口诀": [".jk-four"],
    "八字": [".bz-pillars"],
    "紫微斗数": [".zw-palaces"],
    "投资占验": [".tz-lines", ".tz-meihua"],
    "风水堪舆": [".fs-pan", ".fs-lp-grid"],
}

_DISCLAIMER = ("以上内容属传统术数文化研习，仅供娱乐与文化参考，不构成医疗、法律、投资、"
               "婚姻等任何专业决策依据。重大事项请咨询相应专业人士、理性判断。")


def short_name(art):
    return _SHORT.get(art, art)


def norm_art(name):
    raw = str(name or "").strip()
    if raw in ART_ALIASES:
        return ART_ALIASES[raw]
    for k in sorted(ART_ALIASES, key=len, reverse=True):
        if k and k in raw:
            return ART_ALIASES[k]
    return ""


def _pan_meta(art):
    return PAN_META.get(art, ("本术专属盘面", "本术所长维度"))


# ---------------- 读取与解析 ----------------

def _html_to_text(html):
    s = re.sub(r"<script[\s\S]*?</script>", "", html or "", flags=re.I)
    s = re.sub(r"<style[\s\S]*?</style>", "", s, flags=re.I)
    s = re.sub(r"<svg[\s\S]*?</svg>", "\n", s, flags=re.I)

    def _head(m):
        lv = int(m.group(1))
        txt = re.sub(r"<[^>]+>", "", m.group(2))
        return "\n" + ("#" * min(lv, 4)) + " " + txt + "\n"

    s = re.sub(r"<h([1-4])[^>]*>([\s\S]*?)</h\1>", _head, s, flags=re.I)
    s = re.sub(r"</(?:p|div|li|tr|section|table|blockquote|article|header)>", "\n", s, flags=re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    import html as _html
    s = _html.unescape(s)
    out = []
    for ln in s.split("\n"):
        ln = re.sub(r"[ \t\u3000]+", " ", ln).strip()
        if ln:
            out.append(ln)
    return "\n".join(out)


def read_text(path):
    ext = os.path.splitext(str(path))[1].lower()
    if ext in (".html", ".htm"):
        with open(path, encoding="utf-8", errors="ignore") as f:
            return _html_to_text(f.read())
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def _lines(text):
    return [re.sub(r"[ \t\u3000]+", " ", x).strip() for x in (text or "").split("\n")
            if x.strip()]


def _trim_brand(text, limit=220):
    return _xf.trim_brand(text, limit)


def _pick_art(path, text):
    stem = os.path.splitext(os.path.basename(str(path)))[0]
    stem2 = re.sub(r"^\d+[\s_\-\.·]*", "", stem)
    if "多术互参" in (text or "") or "多术互参" in stem2:
        return ""
    for tok in re.split(r"[_·\-\s（(]", stem2):
        art = norm_art(tok)
        if art:
            return art
    for name in sorted(ART_ALIASES, key=len, reverse=True):
        if stem2.startswith(name):
            return ART_ALIASES[name]
    lines = _lines(text)
    for ln in lines[:40]:
        m = re.search(r"方法[|\s：:]+([\u4e00-\u9fa5]{2,6})", ln)
        if m and norm_art(m.group(1)):
            return norm_art(m.group(1))
    # 标题/前 40 行里最早出现的术名（同位置取更长者），避免被正文里的其他术名带偏
    head = "\n".join(lines[:40])
    best = None
    for k in ART_ALIASES:
        i = head.find(k)
        if i >= 0 and (best is None or (i, -len(k)) < (best[0], -best[2])):
            best = (i, k, len(k))
    if best:
        return ART_ALIASES[best[1]]
    for k in sorted(ART_ALIASES, key=len, reverse=True):
        if k in (text or ""):
            return ART_ALIASES[k]
    return ""


def _extract_essence(soup):
    pe = soup.select_one("section.pan-essence")
    out = []
    if pe is not None:
        for it in pe.select(".pe-item"):
            s_el = it.find("span")
            b_el = it.find("b")
            lab = s_el.get_text(" ", strip=True) if s_el is not None else ""
            val = b_el.get_text(" ", strip=True) if b_el is not None else it.get_text(" ", strip=True)
            if lab and val:
                out.append((lab, val))
    return out[:6]


def _extract_embed(html, art):
    try:
        from bs4 import BeautifulSoup
    except Exception:
        return {}
    soup = BeautifulSoup(html, "html.parser")
    css = ""
    for st in soup.find_all("style"):
        if st.get("id") or any(k.startswith("data-") for k in st.attrs):
            continue
        t = st.get_text()
        if len(t) > 20000:
            css = t
            break
    page = soup.select_one(".page") or soup.body or soup
    h2 = next((h for h in page.find_all("h2") if "盘面事实" in h.get_text(" ", strip=True)), None)
    figure = legend = ""
    blocks = []
    if h2 is not None:
        nodes, n = [], h2.find_next_sibling()
        while n is not None and n.name != "h2":
            nodes.append(n)
            n = n.find_next_sibling()
        blob = '<div id="__xh_tmp">' + "".join(str(x) for x in nodes) + "</div>"
        tmp = BeautifulSoup(blob, "html.parser").find("div")
        if tmp is not None:
            fig_el = tmp.select_one("figure.pan-card") or tmp.find("figure")
            figure = str(fig_el) if fig_el is not None else ""
            leg_el = next((d for d in tmp.find_all("div")
                           if any(c.endswith("-legend") for c in (d.get("class") or []))), None)
            legend = str(leg_el) if leg_el is not None else ""
            for sel in PAN_BLOCKS.get(art, []):
                try:
                    els = tmp.select(sel)
                except Exception:
                    els = []
                for el in els[:2]:
                    blocks.append(str(el))
            if not blocks:
                for node in tmp.find_all("div", recursive=False):
                    cls = " ".join(node.get("class") or [])
                    if not cls:
                        continue
                    if any(bad in cls for bad in ("impact", "gaps", "legend", "imp-more")):
                        continue
                    if any(c.startswith(("mh-", "xl-", "zr-", "ly-", "lj-", "qm-", "bz-",
                                         "zw-", "qz-", "jk-", "fs-", "tz-", "ty-", "hh-",
                                         "sf-", "sw-", "cz-", "xs-", "tw-"))
                           for c in node.get("class") or []):
                        blocks.append(str(node))
                    if len(blocks) >= 3:
                        break
    return {"figure": figure, "legend": legend, "blocks": blocks, "css": css}


def _read_meta_facts(raw):
    """读单术报告 HTML 里的 <meta name="yaohu-cross-facts">（cross-facts-v1）。"""
    try:
        from bs4 import BeautifulSoup
        import json as _json
        soup = BeautifulSoup(raw, "html.parser")
        m = soup.find("meta", attrs={"name": "yaohu-cross-facts"})
        if m is not None and m.get("content"):
            data = _json.loads(m.get("content"))
            if isinstance(data, dict) and data.get("schema") == "cross-facts-v1":
                return data
    except Exception:
        pass
    return None


def parse_source(path):
    """解析一份单术报告 → 结构化 cross-facts + 原盘面展卷素材。"""
    raw = ""
    ext = os.path.splitext(str(path))[1].lower()
    if ext in (".html", ".htm"):
        with open(path, encoding="utf-8", errors="ignore") as f:
            raw = f.read()
        text = _html_to_text(raw)
    else:
        text = read_text(path)
    if not text.strip():
        raise ValueError(f"输入为空：{path}")
    art = _pick_art(path, text)
    if not art:
        raise ValueError(f"无法识别术法名：{path}（文件名或正文需含「梅花/小六壬/择日…」）")

    essence, embed, facts = [], {}, None
    if raw:
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(raw, "html.parser")
            essence = _extract_essence(soup)
        except Exception:
            essence = []
        embed = _extract_embed(raw, art)
        facts = _read_meta_facts(raw)
        facts_source = "meta"
    else:
        facts_source = "md"
    if facts is None:
        facts_source = "html-text" if raw else "md"
        facts = _xf.build_facts(art, text, essence=essence, source=facts_source)
    facts["art"] = art
    if essence and not facts.get("pan_essence"):
        facts["pan_essence"] = [[k, v] for k, v in essence]
    if not facts.get("grade"):
        raise ValueError(f"未在报告中找到七级评级：{path}（请先过标准产线出完整报告再合并）")

    dims = facts.get("dimensions") or {}
    yiji = dims.get("yiji") or {}
    shape, focus = _pan_meta(art)
    return {
        "file": os.path.abspath(str(path)),
        "art": art,
        "short": short_name(art),
        "aspect": _cross.ASPECT.get(art, "其他"),
        "side": _cross.side_of(art),
        "shape": shape,
        "focus": focus,
        "question": facts.get("question") or "",
        "moment": facts.get("moment") or "",
        "one_line": facts.get("one_line") or "（原报告未给出单句结论，详见原分册）",
        "grade": facts.get("grade") or "",
        "score": str(facts.get("score") or ""),
        "confidence": facts.get("confidence") or "中",
        "sign": facts.get("sign") or _xf.grade_sign(facts.get("grade")),
        "band": facts.get("band") or _xf.grade_band(facts.get("grade")),
        "basis": facts.get("basis") or "",
        "yingqi": dims.get("timing") or "以本术分册所列应期刻度为准。",
        "rhythm": dims.get("rhythm") or [],
        "quji": yiji.get("宜") or [],
        "bixiong": yiji.get("忌") or [],
        "step": facts.get("step") or "写下明日最要紧的一件事与一条规矩，明日照做并在收尾核对。",
        "risk": dims.get("risk") or "本术只就其盘面能断的范围作答，不推断具体金额、人名、精确事件与承诺日期。",
        "pan_essence": facts.get("pan_essence") or [[k, v] for k, v in essence],
        "quotes": facts.get("quotes") or [],
        "lifetime": facts.get("lifetime") or {},
        "windows": facts.get("windows") or "",
        "no_pan_note": facts.get("no_pan_note") or "",
        "file_label": os.path.splitext(os.path.basename(str(path)))[0],
        "facts_source": facts_source,
        "embed": embed,
    }


def grade_sign(grade):
    return _xf.grade_sign(grade)


# ---------------- 一致性校验 ----------------

def consistency_notes(reports):
    """列出问事 / 占时的不一致（空列表=一致）。"""
    notes = []
    qs = {r["short"]: (r.get("question") or "").strip() for r in reports if r.get("question")}
    if len({_xf.normalize_question(v) for v in qs.values()}) > 1:
        notes.append("问事不一致：" + "；".join(f"{k}「{v}」" for k, v in qs.items()))
    ms = {r["short"]: (r.get("moment") or "").strip() for r in reports if r.get("moment")}
    if len(set(ms.values())) > 1:
        notes.append("占时不一致：" + "；".join(f"{k} {v}" for k, v in ms.items()))
    return notes


def validate_consistency(reports, allow_mismatch=False):
    """合并前校验：各术问事、占时须一致；不一致拒绝（显式 allow_mismatch 才放行并带警告）。"""
    notes = consistency_notes(reports)
    if notes and not allow_mismatch:
        raise ValueError("不能合并：" + "；".join(notes)
                         + "（同一问事请统一问事/占时；确需合并加 --allow-mismatch）")
    return notes


# ---------------- 融合裁决 ----------------

def fuse(reports):
    reps = list(reports or [])
    pairs = []
    conflict = False
    for i in range(len(reps)):
        for j in range(i + 1, len(reps)):
            a, b = reps[i], reps[j]
            same = _cross.same_side(a["art"], b["art"])
            mark, _why = _rules.fusion_mark(a["sign"], b["sign"], same_aspect=same)
            if mark == "冲突":
                conflict = True
            if mark == "一致":
                if a.get("band") == b.get("band"):
                    why = f"两术同为{_sign_word(a['sign'])}且同档（{a.get('band')}）"
                else:
                    why = f"两术同向（{a.get('band')} / {b.get('band')}），档位不同，并列不硬合"
            elif mark == "冲突":
                why = f"两术吉凶相反（{_sign_word(a['sign'])} vs {_sign_word(b['sign'])}），须降级并说明分歧"
            elif same:
                why = (f"两术同侧但结论不同（{_sign_word(a['sign'])} vs {_sign_word(b['sign'])}），"
                       "非直接矛盾，并列保留")
            else:
                why = (f"两术分答不同侧面（{a['aspect']} vs {b['aspect']}），"
                       "互相补充不冲突，不强行比吉凶")
            pairs.append({
                "a": a["short"], "b": b["short"],
                "a_art": a["art"], "b_art": b["art"],
                "relation": "同侧" if same else "互补",
                "a_sign": a["sign"], "b_sign": b["sign"],
                "a_band": a.get("band", ""), "b_band": b.get("band", ""),
                "mark": mark, "why": why,
            })
    groups = {}
    for r in reps:
        groups.setdefault(r["side"], []).append(r)
    same_groups = {k: v for k, v in groups.items() if len(v) >= 2 and k != "其他"}
    conf_levels = [r.get("confidence") or "中" for r in reps]
    base_conf = "高" if all(c == "高" for c in conf_levels) else (
        "低" if all(c == "低" for c in conf_levels) else "中")
    # 只有真正的吉凶相反才叫冲突；同向不同档降为「档位差」
    band_diff = bool(same_groups) and not conflict and any(
        len({g.get("band") for g in grp}) > 1 or len({g["sign"] for g in grp}) > 1
        for grp in same_groups.values())
    if conflict:
        overall, downgrade = "信号冲突", True
        confidence = _cross.downgrade(base_conf)
    elif band_diff:
        overall, downgrade = "同向档位差", False
        confidence = base_conf
    elif same_groups:
        overall, downgrade = "一致", False
        confidence = base_conf
    else:
        overall, downgrade = "互补", False
        confidence = base_conf
    return {
        "verdict": overall,
        "consistent": not conflict,
        "downgrade": downgrade,
        "confidence": confidence,
        "pairs": pairs,
        "groups": groups,
        "same_groups": same_groups,
        "notes": [p["why"] for p in pairs],
    }


def _phase_str(rhythm):
    return " → ".join(
        f"{x.get('phase', '')} {x.get('label', '')}"
        + (f"（{x.get('tone')}）" if x.get("tone") else "")
        for x in rhythm or [])


def fuse_dimensions(reports, fusion):
    """五维融合：方向（等级带）/ 节奏（三段）/ 宜忌 / 时机 / 风险。"""
    dims = []

    # 1) 方向（等级带）
    dir_arts = [r for r in reports if r.get("side") == "一事成败"]
    if len(dir_arts) >= 2:
        signs = {r["sign"] for r in dir_arts}
        bands = {r.get("band") for r in dir_arts}
        detail = "；".join(f"{r['short']} {r['grade']}（{r.get('band')}）" for r in dir_arts)
        if "吉" in signs and "凶" in signs:
            state = "信号冲突"
            detail += " —— 同属一事成败侧面但吉凶相反，须降级"
        elif len(signs) == 1 and len(bands) == 1:
            state = "一致"
            detail += f" —— 同为{_sign_word(next(iter(signs)))}、同档「{next(iter(bands))}」"
        elif len(signs) == 1:
            state = "档位差（并列）"
            detail += " —— 同向不同档，按档位并列，不硬并成一档"
        else:
            state = "部分一致（档位差）"
            detail += " —— 方向同类但档位不同，并列不硬合"
    elif dir_arts:
        r = dir_arts[0]
        state, detail = "单术给方向", f"仅{r['short']}答方向：{r['grade']}（{r.get('band')}）"
    else:
        state, detail = "无同侧方向", "本次无同属「一事成败」侧面的术法，方向不强行比"
    dims.append({"dim": "方向（等级带）", "state": state, "detail": detail,
                 "group": [r["short"] for r in dir_arts], "shared": []})

    # 2) 节奏（三段）
    r_arts = [r for r in reports if r.get("rhythm")]
    if len(r_arts) >= 2:
        shared = []
        state = "并列对照"
        for ph in ("开头", "中段", "收尾"):
            items = []
            for r in r_arts:
                hit = next((x for x in r["rhythm"] if x.get("phase") == ph), None)
                if hit:
                    items.append((r["short"], hit.get("label", ""), hit.get("tone", "")))
            tones = {t for _, _, t in items if t}
            names = "、".join(f"{s}「{lb}」{('（' + t + '）') if t else ''}" for s, lb, t in items)
            if len(items) >= 2 and len(tones) == 1 and tones:
                shared.append(f"{ph}同趋「{next(iter(tones))}」：{names}")
                if state == "并列对照":
                    state = "部分一致"
            elif len(items) >= 2 and {"吉", "凶"} <= tones:
                state = "存在差异"
                shared.append(f"{ph}有差异：{names}")
        detail = "；".join(f"{r['short']}：{_phase_str(r['rhythm'])}" for r in r_arts)
        dims.append({"dim": "节奏（三段）", "state": state, "detail": detail,
                     "group": [r["short"] for r in r_arts], "shared": shared})
    elif r_arts:
        r = r_arts[0]
        dims.append({"dim": "节奏（三段）", "state": "单术给节奏",
                     "detail": f"仅{r['short']}给三段：{_phase_str(r['rhythm'])}",
                     "group": [r["short"]], "shared": []})
    else:
        dims.append({"dim": "节奏（三段）", "state": "未给三段",
                     "detail": "各术未提供开头 / 中段 / 收尾三段结构，不做节奏对齐",
                     "group": [], "shared": []})

    # 3) 宜忌（趋避）
    y_arts = [r for r in reports if (r.get("quji") or r.get("bixiong"))]
    themes = shared_themes(reports)
    common = [t for t in themes if len(t[1]) >= 2]
    if len(y_arts) >= 2:
        detail = "；".join(f"{r['short']} 宜{len(r['quji'])}条 / 忌{len(r['bixiong'])}条" for r in y_arts)
        if common:
            detail += "；共同主题：" + "、".join(f"{n}（{'、'.join(a)}）" for n, a, _ in common)
        state = "互补汇总"
    elif y_arts:
        state, detail = "单术宜忌", f"仅{y_arts[0]['short']}给宜忌"
    else:
        state, detail = "未给宜忌", "—"
    dims.append({"dim": "宜忌（趋避）", "state": state, "detail": detail,
                 "group": [r["short"] for r in y_arts],
                 "shared": [f"{n}（{'、'.join(a)}）" for n, a, _ in common]})

    # 4) 时机（应期）
    t_arts = [r for r in reports if r.get("yingqi")]
    if len(t_arts) >= 2:
        state = "并列观察刻度"
    elif t_arts:
        state = "单术给应期"
    else:
        state = "未给应期"
    dims.append({"dim": "时机（应期）", "state": state,
                 "detail": "；".join(f"{r['short']}：{_first_clause(r['yingqi'], 64)}" for r in t_arts),
                 "group": [r["short"] for r in t_arts], "shared": []})

    # 5) 风险
    rk_arts = [r for r in reports if r.get("bixiong") or r.get("risk")]
    if fusion["verdict"] == "信号冲突":
        state = "信号冲突（已降级）"
    elif len(rk_arts) >= 2:
        state = "汇总（逐术避忌）"
    elif rk_arts:
        state = "单术风险"
    else:
        state = "未给风险"
    dims.append({"dim": "风险", "state": state,
                 "detail": "；".join(f"{r['short']} 忌{len(r['bixiong'])}条" for r in rk_arts),
                 "group": [r["short"] for r in rk_arts], "shared": []})
    return dims


# ---------------- 主题归并 ----------------

_THEMES = (
    ("防收尾 / 防口舌争执", ("收尾", "口舌", "争执", "硬争", "翻口径", "临时改")),
    ("防落空 / 别过度期待", ("落空", "空亡", "无果", "落袋", "兑现", "重注")),
    ("动土 / 安床等硬忌", ("动土", "破土", "安床", "伐木", "造桥")),
    ("借力 / 谈和合作", ("借力", "配合", "和合", "谈和", "合作", "搭把手")),
    ("抓关键 / 少铺张", ("抓关键", "少铺张", "不铺张", "守成", "不乱动")),
    ("留凭据 / 立规矩", ("凭据", "立规矩", "说清", "口径", "写清", "文字")),
)


def shared_themes(reports):
    out = []
    for name, kws in _THEMES:
        hit_arts, hit_texts = [], []
        for r in reports:
            pool = list(r.get("bixiong") or []) + list(r.get("quji") or [])
            txt = " ".join(pool)
            if any(k in txt for k in kws):
                if r["short"] not in hit_arts:
                    hit_arts.append(r["short"])
                for it in pool:
                    if any(k in it for k in kws) and it not in hit_texts:
                        hit_texts.append(it[:60])
        if hit_arts:
            out.append((name, hit_arts, hit_texts[:3]))
    return out


def fusion_narrative(fusion):
    same, comp = [], []
    for side, grp in (fusion.get("same_groups") or {}).items():
        signs = {g["sign"] for g in grp}
        bands = {g.get("band") for g in grp}
        names = "、".join(g["short"] for g in grp)
        if len(signs) == 1 and len(bands) == 1:
            same.append(f"{names}同属「{side}」侧面，同为{_sign_word(next(iter(signs)))}、同档「{next(iter(bands))}」，方向一致")
        elif len(signs) == 1:
            same.append(f"{names}同属「{side}」侧面，同向不同档（{' / '.join(str(x) for x in sorted(bands) if x)}），并列不硬合")
        else:
            same.append(f"{names}同属「{side}」侧面，但方向不一致，按规则并列")
    for p in fusion.get("pairs") or []:
        if p["relation"] == "互补":
            comp.append(f"{p['a']}（{p['a_sign']}）与{p['b']}（{p['b_sign']}）分答不同侧面")
    if fusion["verdict"] == "信号冲突":
        return ("同侧吉凶相反，按规矩降级为「信号冲突，仅供参考」，不取有利一维硬下结论；"
                "各术分册仍保留原判，供事后核对。")
    parts = []
    if same:
        parts.append("；".join(same))
    if comp:
        parts.append("异侧各术分答不同侧面，互补并看不强行比吉凶")
    elif (fusion.get("same_groups") or {}):
        parts.append("本次无跨侧互补，按同侧口径执行")
    else:
        parts.append("各术分答不同侧面，属互补关系，分维度并看")
    return "；".join(parts) + "。"


def _grade_span_note(reports):
    scores = [int(r["score"]) for r in reports if str(r.get("score") or "").isdigit()]
    if not scores:
        return ""
    lo, hi = min(scores), max(scores)
    if lo >= 60:
        return f"三术评分都在 60 分以上（{lo}–{hi}），没有一术落入下平或下下——共识是「可办、可用」，但都未到上上。"
    if lo >= 50:
        return (f"各术评分都在 50 分以上（{lo}–{hi}），没有一术落到下平/下下——"
                "共识是「不是坏日子、有可为，但不到大顺，要按各术的节制项办事」。")
    return (f"各术评分跨度较大（{lo}–{hi}），有一术落入下平/下下——"
            "共识只到「有阻力，先守住底线」，不宜按有利面放手行事。")


# ---------------- 合成底稿 ----------------

def _join_names(reps):
    return " · ".join(r["short"] for r in reps)


def _sign_word(sign):
    return {"吉": "偏吉", "凶": "偏凶", "中": "中平偏谨慎"}.get(sign, sign)


def _first_clause(text, limit=44):
    s = _trim_brand(text, 200)
    s = re.split(r"[；。\n]", s, maxsplit=1)[0]
    return s[:limit]


def _note_line(why):
    return str(why or "").replace("两法", "两术").strip()


def _basis_text(r):
    """本术关键依据：优先取分册 basis；缺则用盘眼前两项直读；再无则用一句话结论。"""
    b = str(r.get("basis") or "").strip()
    if b:
        return b
    bits = []
    for item in (r.get("pan_essence") or [])[:2]:
        if isinstance(item, (list, tuple)) and len(item) >= 2 and item[0]:
            v = _trim_brand(item[1])
            bits.append(f"{item[0]}{('：' + v) if v else ''}")
    if bits:
        return f"本术盘面（{r.get('shape', '')}）盘眼直读：" + "；".join(bits) + "。"
    return f"本术盘面（{r.get('shape', '')}）直读：{r.get('one_line', '')}。"


def compose_markdown(reports, fusion, dims=None, question="", moment="", warnings=None):
    reps = list(reports)
    if dims is None:
        dims = fuse_dimensions(reps, fusion)
    question = question or next((r["question"] for r in reps if r.get("question")), "") or "本次问事"
    moment = moment or next((r["moment"] for r in reps if r.get("moment")), "")
    overall = fusion["verdict"]
    out = []
    out.append(f"# 多术互参报告 · {question}")
    out.append("")
    out.append(f"> 占时：{moment or '以各术起盘时间为准'}")
    out.append(f"> 问事：{question}")
    out.append(f"> 参术：{_join_names(reps)}")
    out.append("> 口径：各术独立起盘、独立断卦；先一术一盘看各自盘面，再按五维比同异，最后融合裁决。")
    out.append("")

    # ① 总览
    out.append("## ① 多术总览（盘面事实）")
    out.append("")
    out.append("### 1.1 各术断语一览")
    out.append("")
    out.append("| 术 | 分工（侧面） | 断语（一句话） | 七级评级 | 置信 |")
    out.append("|---|---|---|---|---|")
    for r in reps:
        out.append("| %s | %s | %s | %s（%s/100） | %s |" % (
            r["short"], r["aspect"], r["one_line"].replace("|", "／"),
            r["grade"], r["score"] or "—", r["confidence"]))
    out.append("")
    out.append("### 1.2 多术互参表")
    out.append("")
    out.append("| 术 | 同侧分组 | 吉凶方向 | 评级 | 关键依据 |")
    out.append("|---|---|---|---|---|")
    for r in reps:
        out.append("| %s | %s | %s | %s | %s |" % (
            r["short"], r["side"], _sign_word(r["sign"]), r["grade"],
            _first_clause(_basis_text(r), 64).replace("|", "／")))
    out.append("")
    out.append(f"**结论**：本次共参 {len(reps)} 术，融合判定为「{overall}」，综合置信 {fusion['confidence']}。")
    for w in (warnings or []):
        out.append("")
        out.append(f"**口径提示**：{w}（本报告按同一问事合并，时间差异请自行留意）。")
    out.append("")

    # ② 各术盘面展卷
    out.append("## ② 各术盘面展卷（一术一盘）")
    out.append("")
    for idx, r in enumerate(reps, 1):
        out.append(f"### 2.{idx} {r['short']} · 本术盘面")
        out.append("")
        out.append(f"**本术分工**：{r['aspect']}——{r['focus']}。")
        out.append("")
        out.append(f"**盘面形态**：{r['shape']}。")
        out.append("")
        if r.get("pan_essence"):
            out.append("**本术盘眼**：")
            out.append("")
            for item in r["pan_essence"]:
                k, v = (item[0], item[1]) if isinstance(item, (list, tuple)) and len(item) >= 2 else (str(item), "")
                if k:
                    out.append(f"- **{k}**：{_trim_brand(v)}")
            out.append("")
        else:
            out.append(f"**本术盘眼**：盘面直读——{r.get('shape', '')}；断语落在「{r.get('one_line', '')}」。")
            out.append("")
        out.append(f"**盘面图位 · {r['short']}**（原盘面图见本报告网页版）")
        out.append("")
        out.append(f"**本术结论**：{r['one_line']}（七级评级 {r['grade']}"
                   + (f"，{r['score']}/100" if r.get("score") else "") + f"，置信 {r['confidence']}）")
        out.append("")
        out.append("**依据**：" + _basis_text(r))
        out.append("")
        _qs = r.get("quotes") or []
        if _qs:
            out.append("**原文依据**：" + "；".join(
                f"《{q.get('book', '典籍')}》「{q.get('quote', '')}」" for q in _qs))
        else:
            out.append("**原文依据**：本术未直接引用典籍原句（依断法规则推演）。")
        out.append("")
        _src_lab = {"meta": "结构化互参元数据", "html-text": "分册正文", "md": "底稿正文"}.get(
            r.get("facts_source") or "", "分册正文")
        out.append(f"**分册锚点**：完整盘面、原文与推导见分册《{r.get('file_label') or r['short']}》；本报告该术字段取自{_src_lab}。")
        out.append("")
        _lt = r.get("lifetime") or {}
        if r["art"] in _xf.LIFETIME_ARTS and (_lt.get("dayun") or _lt.get("retro")):
            out.append("**命理视角**：" + "；".join(x for x in (
                ("大运/大限：" + _lt.get("dayun", "")) if _lt.get("dayun") else "",
                ("前事校验：" + _lt.get("retro", "")) if _lt.get("retro") else "") if x) + "。")
            out.append("")
        if r["art"] == "投资占验" and r.get("windows"):
            out.append("**五档时间窗摘要**：" + r["windows"] + "。")
            out.append("")
        if r["art"] in _xf.NO_PAN_ARTS and r.get("no_pan_note") and not (r.get("embed") or {}).get("figure"):
            out.append("**无盘术说明**：本术不起盘、无盘图；依据摘录：" + r["no_pan_note"] + "。")
            out.append("")
        out.append(f"**术语解读**：{r['short']}在本轮互参里负责「{r['aspect']}」这一面——{r['focus']}；结论按本术盘面独立得出。")
        out.append("")
        out.append(f"**落到你身上**：这一面先记「{r['one_line'][:60]}」；盘面细节看上方原图与图鉴，原文依据见上行及第④章。")
        out.append("")
        out.append("**反例**：若明日实际走向与本术判断相反，以本术分册所列证伪条件为准，本术结论降级。")
        out.append("")

    # ③ 异同对照
    out.append("## ③ 异同对照")
    out.append("")
    out.append("### 3.1 盘面形态对照")
    out.append("")
    out.append("| 术 | 盘面形态 | 本术盯什么 | 七级评级 | 一句话结论 |")
    out.append("|---|---|---|---|---|")
    for r in reps:
        out.append("| %s | %s | %s | %s | %s |" % (
            r["short"], r["shape"].replace("|", "／"), r["focus"].replace("|", "／"),
            r["grade"], r["one_line"][:40].replace("|", "／")))
    out.append("")
    out.append("### 3.2 维度信号对照（每术各看的维度）")
    out.append("")
    out.append("| 术 | 方向·等级带 | 节奏（开头→中段→收尾） | 宜 / 忌 | 时机（应期） |")
    out.append("|---|---|---|---|---|")
    for r in reps:
        out.append("| %s | %s·%s | %s | 宜 %d 条 / 忌 %d 条 | %s |" % (
            r["short"], _sign_word(r["sign"]), r.get("band") or "—",
            (_phase_str(r.get("rhythm")) or "—").replace("|", "／"),
            len(r.get("quji") or []), len(r.get("bixiong") or []),
            _first_clause(r.get("yingqi"), 34).replace("|", "／") or "—"))
    out.append("")
    out.append("### 3.3 融合三态（五维裁决）")
    out.append("")
    out.append("| 维度 | 融合结果 | 各术信号 / 说明 |")
    out.append("|---|---|---|")
    for d in dims:
        out.append(f"| {d['dim']} | {d['state']} | {str(d.get('detail', '')).replace('|', '／')} |")
    out.append("")
    if fusion["pairs"]:
        out.append("**两两关系**：")
        out.append("")
        for p in fusion["pairs"]:
            out.append(f"- **{p['a']} × {p['b']}（{p['relation']}）**：{p['mark']}——{_note_line(p['why'])}")
        out.append("")
    out.append("### 3.4 不同在哪（差异清单）")
    out.append("")
    out.append("- **盘面形态不同**：" + "；".join(f"{r['short']}是「{r['shape']}」" for r in reps) + "。")
    out.append("")
    out.append("- **关注维度不同**：" + "；".join(f"{r['short']}盯「{r['focus']}」" for r in reps) + "。")
    out.append("")
    grades_line = "、".join(f"{r['short']} {r['grade']}（{r['score'] or '—'}分，{r.get('band')}）" for r in reps)
    out.append(f"- **评级口径不同**：{grades_line}。")
    diff_pairs = [p for p in fusion["pairs"] if p["relation"] == "互补" and p["a_sign"] != p["b_sign"]]
    if diff_pairs:
        out.append("")
        out.append("  这类档差不是矛盾：" + "；".join(
            f"{p['a']}（{p['a_sign']}）与{p['b']}（{p['b_sign']}）属{p['relation']}——{_note_line(p['why'])}"
            for p in diff_pairs[:3]) + "。")
    out.append("")
    out.append("- **能断边界不同**：逐术边界已在第八节逐条列出；此处只记结论——同侧一致不改变各自边界，异侧互补各自守住本术能断范围。")
    out.append("")
    out.append("### 3.5 同在哪（共识汇总）")
    out.append("")
    if fusion["same_groups"]:
        for side, grp in fusion["same_groups"].items():
            signs = {g["sign"] for g in grp}
            bands = {g.get("band") for g in grp}
            state = "一致" if (len(signs) == 1 and len(bands) == 1) else (
                "同向档位差" if len(signs) == 1 else "存在分歧")
            out.append(f"- **同侧（{side}）**：" + "、".join(
                f"{g['short']}（{g['grade']}·{g.get('band')}）" for g in grp) + f" → {state}。")
    else:
        out.append("- **同侧关系**：本次各术分属不同侧面，无同侧对冲，按互补并看。")
    out.append("")
    span_line = _grade_span_note(reps)
    if span_line:
        out.append(f"- **共同等级区间**：{span_line}")
        out.append("")
    for d in dims:
        if d.get("shared"):
            out.append(f"- **{d['dim']}共识**：" + "；".join(d["shared"]) + "。")
            out.append("")
    themes = shared_themes(reps)
    common = [t for t in themes if len(t[1]) >= 2]
    single = [t for t in themes if len(t[1]) == 1]
    if common:
        out.append("- **多术共同提醒**：" + "；".join(
            f"{name}（{'、'.join(arts)}）" for name, arts, _ in common) + "。")
    else:
        out.append("- **共同提醒**：各术避忌主题不重叠，未见跨术同一提醒；逐术提醒见第七节。")
    if single:
        out.append("")
        out.append("- **单术特有提醒**：" + "；".join(f"{name}（{arts[0]}）" for name, arts, _ in single) + "。")
    out.append("")
    out.append("- **共通边界**：各术都只给倾向与观察刻度，不给具体金额、人名、精确事件与承诺日期；多术一致只增加可信度，不等于保证准确。")
    out.append("")
    out.append("### 3.6 融合小结")
    out.append("")
    for r in reps:
        out.append(f"- {r['short']}（{r['aspect']}）：{r['grade']}，{r['one_line']}")
    line = f"- 综合：融合判定「{overall}」"
    if fusion["downgrade"]:
        line += "（同侧吉凶相反，按规矩降级为「信号冲突，仅供参考」，不取有利一维硬下结论）"
    elif overall == "同向档位差":
        line += "（同侧同向但档位不同，按档位并列不硬合；异侧只互补，不强行比吉凶）"
    elif fusion["same_groups"]:
        line += "（同侧各术方向一致、同档，可信度相对加强；异侧只互补，不强行比吉凶）"
    else:
        line += "（各术分答不同侧面，属互补关系，分维度并看）"
    out.append(line)
    out.append("")

    # ④ 原文依据（各术取典对照：求同存异）
    out.append("## ④ 原文依据（各术取典对照）")
    out.append("")
    out.append("### 4.1 各术取典一览")
    out.append("")
    out.append("| 术 | 所选典籍 | 原文摘录 | 用在哪 |")
    out.append("|---|---|---|---|")
    _book_arts = {}
    for r in reps:
        _qs = r.get("quotes") or []
        if not _qs:
            out.append(f"| {r['short']} | — | 本术未直接引用典籍原句（依断法规则推演） | 断法规则 |")
            continue
        for q in _qs:
            bk = (q.get("book") or "典籍").strip()
            qt = (q.get("quote") or "").replace("|", "／").replace("\n", " ").strip()
            out.append(f"| {r['short']} | 《{bk}》 | 「{qt[:120]}」 | 本术断语与维度依据 |")
            _book_arts.setdefault(bk, [])
            if r['short'] not in _book_arts[bk]:
                _book_arts[bk].append(r['short'])
    out.append("")
    out.append("### 4.2 取典同异")
    out.append("")
    _same_books = [f"《{b}》（{'、'.join(a)}）" for b, a in _book_arts.items() if len(a) >= 2]
    _only_books = [f"《{b}》（{'、'.join(a)}）" for b, a in _book_arts.items() if len(a) == 1]
    out.append("- **共同取典**：" + ("；".join(_same_books) if _same_books else "各术各取本门典籍，无两术共引同一部。"))
    out.append("- **各术专取**：" + ("；".join(_only_books) if _only_books else "—"))
    out.append("- **取典原则**：每术只引本术断语实际用到的原句，不在合并时改写或混引；跨术互参只在维度层对照，选典差异保留在各自分册。")
    out.append("")

    # ⑤ 综合结论
    out.append("## ⑤ 综合结论")
    out.append("")
    _narr = fusion_narrative(fusion)
    out.append(f"**结论**：{overall}"
               + ("（信号冲突，仅供参考）" if fusion["downgrade"] else "")
               + f"；综合置信 {fusion['confidence']}。{_narr}")
    out.append("")
    out.append("**依据**：" + "；".join(f"{r['short']}「{r['grade']}·{r['one_line'][:36]}」" for r in reps))
    out.append("")
    out.append("**术语解读**：融合三态分「一致 / 冲突 / 互补」——同侧同向同档为一致，同向不同档为档位差并列，同侧吉凶相反为冲突并降级，异侧分答不同侧面为互补。")
    out.append("")
    if any(r["art"] in _xf.LIFETIME_ARTS for r in reps):
        out.append("**视角说明**：命理类术法（八字/紫微/七政）参的是终身大势与流年，不当作一事吉凶加权；与一事一占同参时按异侧互补并看。")
        out.append("")
    if any(r["art"] == "投资占验" for r in reps):
        out.append("**视角说明**：投资占验自带五档时间窗矩阵与风险信号，按方向倾向 / 时间窗 / 风险分维度看，不与一事吉凶混比。")
        out.append("")
    out.append("**落到你身上**：先按同侧一致的方向安排节奏；异侧各术补的宜忌、时机另立维度照做，不互相抵消。")
    out.append("")
    out.append("**反例**：若明日实况与同侧一致的方向明显相反，或某术起盘时间、交节口径有误，则本轮融合结论不成立，应重排对应术法再参。")
    out.append("")

    # ⑥ 应期
    out.append("## ⑥ 应期与观察刻度")
    out.append("")
    for r in reps:
        out.append(f"- **{r['short']}**：{r['yingqi']}")
    out.append("")
    out.append("**白话**：各术给的都是观察刻度，不是承诺日期；到点只核对信号是否兑现。")
    out.append("")

    # ⑦ 趋吉避凶
    out.append("## ⑦ 趋吉避凶")
    out.append("")
    out.append("### 7.1 趋吉")
    out.append("")
    for r in reps:
        for x in r["quji"][:3]:
            out.append(f"- **{r['short']}**：{x}")
    out.append("")
    out.append("### 7.2 避凶")
    out.append("")
    for r in reps:
        for x in r["bixiong"][:3]:
            out.append(f"- **{r['short']}**：{x}")
    out.append("")
    out.append("### 7.3 白话总结")
    out.append("")
    _sum = (f"本轮把 {len(reps)} 术放在一起看：融合判定为「{overall}」。"
            + fusion_narrative(fusion)
            + "先看每术自己的盘面：形态不同、盯的维度不同，所以给出的分数和提醒也不同；"
              "再按同侧一致的方向定节奏，异侧给出的宜忌与时机逐条照做。")
    out.append(_sum)
    out.append("")
    out.append("### 7.4 今日可行的一小步")
    out.append("")
    steps = [r["step"] for r in reps if r.get("step")]
    out.append((steps[0] if steps else "写下明日最要紧的一件事与一条规矩，明日照做并在收尾核对。")[:200])
    out.append("")

    # ⑧ 风险边界
    out.append("## ⑧ 风险边界")
    out.append("")
    out.append("**本盘边界**：本报告只作同一问事的多术交叉参考，不给具体金额、人名、精确事件与承诺日期；"
               "各术只能断其盘面能断的范围。")
    out.append("")
    out.append("**判断停在哪**：多术一致只增加可信度，不等于保证准确；出现信号冲突时已按规矩降级，不取有利一维硬下结论。")
    out.append("")
    for r in reps:
        out.append(f"- **{r['short']}边界**：{_trim_brand(r['risk'])[:120]}")
    out.append("")
    out.append(f"> {_DISCLAIMER}")
    out.append("")
    return "\n".join(out)


# ---------------- 原盘面图嵌入 + 异同对照板 ----------------

def _tone_of_grade(grade):
    g = str(grade or "")
    if g in ("上上", "上吉", "中上"):
        return "ji"
    if g in ("下平", "下下"):
        return "xiong"
    return "zhong"


def _dim_tone(state):
    s = str(state or "")
    if "冲突" in s or "差异" in s:
        return "xiong"
    if "一致" in s:
        return "ji"
    return "zhong"


def build_boards_html(reports, dims, fusion=None):
    """异同对照板 + 五维裁决板（HTML 组件，配合 duoshu CSS）。"""
    reps = list(reports)
    # ---- 异同对照板：横列各术、纵行维度 ----
    head = ['<div class="xh-cmp-k xh-cmp-corner"><b>异同对照</b><span>横看各术 · 纵看同一维度</span></div>']
    for r in reps:
        head.append(
            f'<div class="xh-cmp-art xh-tone-{_tone_of_grade(r["grade"])}">'
            f'<b>{_esc(r["short"])}</b><span>{_esc(r["aspect"])}</span>'
            f'<em>{_esc(r["grade"])} · {_esc(r.get("band", ""))}</em></div>')
    rows = [
        ("盘面形态", lambda r: r["shape"]),
        ("关注维度", lambda r: r["focus"]),
        ("方向 · 等级带", lambda r: f"{_sign_word(r['sign'])} · {r.get('band', '')}"),
        ("节奏（三段）", lambda r: _phase_str(r.get("rhythm")) or "—"),
        ("宜 / 忌", lambda r: f"宜 {len(r.get('quji') or [])} 条 / 忌 {len(r.get('bixiong') or [])} 条"),
        ("时机（应期）", lambda r: _first_clause(r.get("yingqi"), 34) or "—"),
    ]
    grid = list(head)
    for label, fn in rows:
        grid.append(f'<div class="xh-cmp-k">{_esc(label)}</div>')
        for r in reps:
            grid.append(f'<div class="xh-cmp-v">{_esc(fn(r))}</div>')
    # 共识 / 差异脚注
    foot = []
    themes = shared_themes(reps)
    common = [t for t in themes if len(t[1]) >= 2]
    same_txt = []
    if fusion:
        for _side, grp in (fusion.get("same_groups") or {}).items():
            signs = {g["sign"] for g in grp}
            bands = {g.get("band") for g in grp}
            state = "一致" if (len(signs) == 1 and len(bands) == 1) else (
                "同向档位差" if len(signs) == 1 else "存在分歧")
            same_txt.append(f"{'、'.join(g['short'] for g in grp)}（{state}）")
    shared_dims = [f"{d['dim']}：" + "；".join(d["shared"]) for d in dims if d.get("shared")]
    if same_txt:
        foot.append(f'<div class="xh-cons-item"><i>同侧</i><span>{_esc("；".join(same_txt))}</span></div>')
    for s in shared_dims:
        foot.append(f'<div class="xh-cons-item"><i>共识</i><span>{_esc(s)}</span></div>')
    if common:
        foot.append('<div class="xh-cons-item"><i>共提</i><span>' + _esc(
            "、".join(f"{n}（{'、'.join(a)}）" for n, a, _ in common)) + "</span></div>")
    span_line = _grade_span_note(reps)
    if span_line:
        foot.append(f'<div class="xh-cons-item"><i>区间</i><span>{_esc(span_line)}</span></div>')
    compare = ('<div class="xh-compare-board">'
               '<div class="xh-cap"><b>异同对照板</b>'
               '<span>盘面形态 · 关注维度 · 方向等级 · 节奏 · 宜忌 · 时机</span></div>'
               f'<div class="xh-cmp" style="--xh-n:{len(reps)}">{"".join(grid)}</div>'
               + (f'<div class="xh-cons-strip">{"".join(foot)}</div>' if foot else "")
               + '</div>')

    # ---- 五维裁决板 ----
    cards = []
    for d in dims:
        tone = _dim_tone(d.get("state"))
        cards.append(
            f'<article class="xh-vd xh-st-{tone}"><header><b>{_esc(d["dim"])}</b>'
            f'<em>{_esc(d["state"])}</em></header>'
            f'<p>{_esc(d.get("detail", ""))}</p></article>')
    fusion_board = ('<div class="xh-fusion-board">'
                    '<div class="xh-cap"><b>五维裁决板</b>'
                    '<span>方向（等级带）· 节奏（三段）· 宜忌 · 时机 · 风险</span></div>'
                    f'<div class="xh-vd-list">{"".join(cards)}</div></div>')
    return compare, fusion_board


def inject_panels(html_text, reports, dims=None, fusion=None):
    try:
        from bs4 import BeautifulSoup
    except Exception:
        return html_text
    soup = BeautifulSoup(html_text, "html.parser")
    css_parts = []
    for r in reports:
        emb = r.get("embed") or {}
        if not emb:
            continue
        slug = SLUGS.get(r["art"], "")
        marker = f"盘面图位 · {r['short']}"
        target = None
        for p in soup.find_all(["p", "div"]):
            if marker in p.get_text(" ", strip=True) and len(p.get_text(" ", strip=True)) < 80:
                target = p
                break
        if target is None:
            continue
        raw_blocks = []
        if emb.get("figure"):
            raw_blocks.append(emb["figure"])
        if emb.get("legend"):
            raw_blocks.append(emb["legend"])
        raw_blocks.extend(emb.get("blocks") or [])
        scope = BeautifulSoup(
            _pan_renderer.render_scope_html(_esc(slug), raw_blocks),
            "html.parser").find("section")
        if scope is None:
            continue
        target.replace_with(scope)
        # 严格同源作用域化：按嵌入 DOM 实际类名保留源样式（含通用类/变量/@media），
        # 全部选择器改写进 .xh-pan-scope 作用域，放在本卷基础样式之后以保持原优先级。
        raw_dom = "".join(x for x in (
            [emb.get("figure") or "", emb.get("legend") or ""] + list(emb.get("blocks") or [])) if x)
        css = _scoped_pan_css(emb.get("css") or "", slug, _dom_classes(raw_dom))
        if css:
            css_parts.append(css)
    if css_parts:
        st = soup.new_tag("style", id="xh-embed-css")
        st.string = "\n".join(css_parts)
        if soup.head is not None:
            soup.head.append(st)
        else:
            soup.append(st)

    # 异同对照板 / 五维裁决板：替换 3.2 / 3.3 的通用表格外观
    if dims:
        try:
            compare_html, fusion_html = build_boards_html(reports, dims, fusion)
            for h3 in soup.find_all("h3"):
                t = h3.get_text(" ", strip=True)
                if "维度信号对照" in t:
                    nxt = h3.find_next_sibling()
                    if nxt is not None and nxt.name in ("div", "table"):
                        box = BeautifulSoup(compare_html, "html.parser").find("div")
                        if box is not None:
                            nxt.replace_with(box)
                elif "融合三态" in t:
                    nxt = h3.find_next_sibling()
                    if nxt is not None and nxt.name in ("div", "table"):
                        box = BeautifulSoup(fusion_html, "html.parser").find("div")
                        if box is not None:
                            nxt.replace_with(box)
        except Exception:
            pass
    return str(soup)


def _esc(s):
    import html as _h
    return _h.escape(str(s or ""), quote=True)


MAX_CROSS_HTML_BYTES = 8 * 1024 * 1024


def gate_cross_html(html_text, reports=None):
    """合并报告 HTML 交付门：禁脚本 / 体积上限 / 有原盘嵌入时须有 scoped 嵌入样式。"""
    fails = []
    if re.search(r"<script\b", html_text or "", re.I):
        fails.append("合并报告 HTML 出现 <script>（报告禁止脚本）")
    size = len((html_text or "").encode("utf-8"))
    if size > MAX_CROSS_HTML_BYTES:
        fails.append("合并报告 HTML 体积 %.1fMB 超过上限 %.1fMB（检查是否整份源样式被嵌入）"
                     % (size / 1048576.0, MAX_CROSS_HTML_BYTES / 1048576.0))
    if reports and any((r.get("embed") or {}).get("css") for r in reports):
        if 'id="xh-embed-css"' not in (html_text or ""):
            fails.append("存在原盘面嵌入但缺少作用域样式 xh-embed-css")
    if fails:
        raise ValueError("多术互参 HTML 门未过：\n  · " + "\n  · ".join(fails))
    return True


_OUTCOME_VERDICTS = ("命中", "部分命中", "未命中", "未知", "待验")


def record_outcome(cross_source, actual="", verdict="待验", note=""):
    """把多术互参结论登记后验（追加到 workplace/cases/cross_outcomes.jsonl）。"""
    import datetime as _dt
    from util import workplace

    verdict = str(verdict or "待验").strip()
    if verdict not in _OUTCOME_VERDICTS:
        raise ValueError("verdict 必须是：%s" % " / ".join(_OUTCOME_VERDICTS))
    src = os.path.expanduser(str(cross_source or "").strip())
    cands = [src]
    if src and not src.endswith(".json"):
        cands.append(src + ".cross.json")
    try:
        cands.append(workplace.output_path(src, "report"))
        cands.append(workplace.output_path(src + ".cross.json", "report"))
    except Exception:
        pass
    path = next((p for p in cands if p and os.path.isfile(p)), None)
    if not path:
        raise ValueError("找不到多术互参摘要文件：%s（需为 .cross.json 或报告前缀）" % cross_source)
    try:
        with open(path, encoding="utf-8") as f:
            summary = _json.load(f)
    except Exception as e:  # noqa: BLE001
        raise ValueError("读取 cross.json 失败：%s" % e)
    if not isinstance(summary, dict) or summary.get("schema") != "cross-report-v1":
        raise ValueError("不是 cross-report-v1 摘要：%s" % path)
    fus = summary.get("fusion") or {}
    rec = {
        "schema": "cross-outcome-v1",
        "recorded_at": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": os.path.abspath(path),
        "question": summary.get("question") or "",
        "moment": summary.get("moment") or "",
        "fusion_verdict": fus.get("verdict") or "",
        "fusion_confidence": fus.get("confidence") or "",
        "reports": [{"art": r.get("short") or r.get("art"), "grade": r.get("grade"),
                     "sign": r.get("sign"), "band": r.get("band")}
                    for r in (summary.get("reports") or [])],
        "actual": str(actual or "").strip(),
        "verdict": verdict,
        "note": str(note or "").strip(),
    }
    out_dir = workplace.output_dir("cases")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "cross_outcomes.jsonl")
    with open(out_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(_json.dumps(rec, ensure_ascii=False) + "\n")
    return {"path": out_path, "record": rec}


# ---------------- 门禁与产出 ----------------

def check_cross_markdown(md_text, reports, fusion, dims):
    fails = []
    if len(reports) < 2:
        fails.append("少于两术，不能构成互参报告")
    arts = [r["art"] for r in reports]
    if len(set(arts)) != len(arts):
        fails.append("参术有重复：%s" % "、".join(arts))
    for r in reports:
        if not r.get("grade"):
            fails.append(f"{r['short']}缺七级评级")
        if not r.get("one_line"):
            fails.append(f"{r['short']}缺一句话结论")
        if f"盘面图位 · {r['short']}" not in md_text:
            fails.append(f"{r['short']}缺盘面展卷位")
    for key in ("## ② 各术盘面展卷", "### 3.2 维度信号对照", "### 3.3 融合三态",
                "### 3.4 不同在哪", "### 3.5 同在哪", "### 3.6 融合小结",
                "## ④ 原文依据（各术取典对照）", "## ⑤ 综合结论",
                "## ⑦ 趋吉避凶", "## ⑧ 风险边界"):
        if key not in md_text:
            fails.append("缺章节/小节：%s" % key)
    if len(dims) < 5:
        fails.append("五维裁决未齐（方向 / 节奏 / 宜忌 / 时机 / 风险）")
    if fusion["verdict"] == "信号冲突" and "仅供参考" not in md_text:
        fails.append("融合判定为信号冲突，但正文未写降级为「仅供参考」")
    if fails:
        raise ValueError("多术互参内容门未过：\n  · " + "\n  · ".join(fails))
    return True


def build(paths, out_prefix=None, question="", moment="", title="", gate=True,
          allow_mismatch=False):
    """读多份单术报告 → 校验一致性 → 融合 → 合成底稿 → 标准产线出 md/html → 嵌入原盘面并过门。"""
    from util import art_bundle, cross_fcfv, report_adapter, workplace

    paths = [os.path.expanduser(str(p)) for p in (paths or []) if str(p).strip()]
    if len(paths) < 2:
        raise ValueError("多术互参至少需要两份单术报告（--from 报告1 报告2 …）")
    reports = [parse_source(p) for p in paths]
    # Phase 1：每术先形成单术标准包并通过 bundle 验收，再进入合参编译
    bundles = [art_bundle.from_report(r) for r in reports]
    art_bundle.validate_all(bundles)
    for r, b in zip(reports, bundles):
        r["_bundle"] = b
    notes = validate_consistency(reports, allow_mismatch=allow_mismatch)
    fusion = fuse(reports)
    dims = fuse_dimensions(reports, fusion)
    md_text = compose_markdown(reports, fusion, dims, question=question, moment=moment,
                               warnings=notes)
    check_cross_markdown(md_text, reports, fusion, dims)
    cross_fcfv.assert_strict(md_text, reports, fusion, dims)

    if not out_prefix:
        slug = re.sub(r'[\\/:*?"<>|\s]+', "_", (question or "多术互参"))[:24].strip("_")
        out_prefix = f"多术互参_{slug}"
    out_prefix = workplace.output_path(out_prefix, "report")

    drafts_dir = workplace.output_dir("drafts")
    os.makedirs(drafts_dir, exist_ok=True)
    base = os.path.basename(out_prefix)
    draft_path = os.path.join(drafts_dir, base + "_厚解读.md")
    with open(draft_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_text)
    manifest_dir = os.path.join(os.path.dirname(drafts_dir), "manifest")
    os.makedirs(manifest_dir, exist_ok=True)
    bundle_path = art_bundle.save_bundles(os.path.join(manifest_dir, base + "_artbundle.json"), bundles)

    md_p, html_p = report_adapter.emit(
        SHUFA, md_text, out_prefix, question=question, moment=moment,
        title=title or f"多术互参报告 · {question or '同一问事'}", gate=False)
    with open(html_p, encoding="utf-8") as f:
        html_text = f.read()
    html_text = inject_panels(html_text, reports, dims=dims, fusion=fusion)
    if gate:
        try:
            gate_cross_html(html_text, reports)
            report_adapter._gate_structure(SHUFA, md_text, html_text)
        except Exception:
            for p in (md_p, html_p, draft_path):
                try:
                    os.remove(p)
                except OSError:
                    pass
            raise
    with open(html_p, "w", encoding="utf-8", newline="\n") as f:
        f.write(html_text)
    # 结构化互参摘要（供追溯 / 后验 / 程序消费；剥离内嵌盘图/CSS 等大字段）
    safe_fusion = {k: fusion.get(k) for k in ("verdict", "consistent", "downgrade",
                                            "confidence", "notes", "pairs")}
    safe_fusion["same_groups"] = {
        side: [{k2: r[k2] for k2 in ("art", "short", "grade", "score", "sign", "band")}
               for r in grp]
        for side, grp in (fusion.get("same_groups") or {}).items()
    }
    summary = {
        "schema": "cross-report-v1",
        "art": SHUFA,
        "question": question or next((r["question"] for r in reports if r.get("question")), ""),
        "moment": moment or next((r["moment"] for r in reports if r.get("moment")), ""),
        "fusion": safe_fusion,
        "dimensions": dims,
        "consistency_notes": notes,
        "reports": [{
            "file": r["file"], "art": r["art"], "short": r["short"],
            "aspect": r["aspect"], "side": r["side"],
            "grade": r["grade"], "score": r["score"], "confidence": r["confidence"],
            "sign": r["sign"], "band": r["band"], "one_line": r["one_line"],
            "basis": r["basis"], "quotes": r.get("quotes") or [],
            "rhythm": r.get("rhythm") or [],
            "yiji": {"宜": r.get("quji") or [], "忌": r.get("bixiong") or []},
            "timing": r.get("yingqi") or "", "risk": r.get("risk") or "",
            "pan_essence": r.get("pan_essence") or [],
            "file_label": r.get("file_label") or "",
            "facts_source": r.get("facts_source") or "",
            "bundle_schema": (r.get("_bundle") or {}).get("schema") or "",
            "bundle_sha256": (r.get("_bundle") or {}).get("sha256") or "",
        } for r in reports],
    }
    json_path = out_prefix + ".cross.json"
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        _json.dump(summary, f, ensure_ascii=False, indent=2)
    return {
        "draft": draft_path, "md": md_p, "html": html_p, "json": json_path,
        "bundles": bundle_path,
        "reports": [{k: r[k] for k in ("file", "art", "short", "aspect", "side",
                                       "shape", "focus", "grade", "score", "confidence",
                                       "sign", "band", "one_line", "facts_source")}
                    for r in reports],
        "fusion": fusion,
        "dimensions": dims,
        "consistency_notes": notes,
    }


# Phase 2：盘面展卷 DOM/CSS 渲染统一委托给 pan_renderer（保留旧私有名兼容测试）
from util import pan_renderer as _pan_renderer
_split_css_rules = _pan_renderer.split_css_rules
_dom_classes = _pan_renderer.dom_classes
_scope_selector = _pan_renderer.scope_selector
_scoped_pan_css = _pan_renderer.scoped_pan_css
