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
    "六爻": [".ly-hero", ".ly-lines"],
    "梅花易数": [".mh-hexes", ".mh-tiyong"],
    "小六壬": [".xl-steps", ".xl-palaces"],
    "大六壬": [".lj-plate-wrap"],
    "奇门遁甲": [".qm-l1", ".qm-palaces"],
    "八字": [".bz-wuxing"],
    "紫微斗数": [".zw-palaces"],
    "七政四余": [".qz-planets", ".qz-remainders"],
    "金口诀": [".jk-four", ".jk-tally"],
    "择日": [".zr-dayu", ".zr-spirits"],
    "风水堪舆": [".fs-you", ".fs-fly", ".fs-xk"],
    "投资占验": [".tz-lines", ".tz-meihua"],
    "合婚": [".hh-pillars", ".hh-notes", ".hh-dims"],
    "射覆": [".sf-chuans", ".sf-profile"],
    "失物寻人": [".sw-orbit", ".sw-gua"],
    "测字": [".cz-sum"],
    "其他": [".qt-sum"],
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
        "scale": _cross.scale_of(art),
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
        "quji": [t for t in (_xf.clean_yiji_item(x) for x in (yiji.get("宜") or [])) if t],
        "bixiong": [t for t in (_xf.clean_yiji_item(x) for x in (yiji.get("忌") or [])) if t],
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
    layered = False
    for i in range(len(reps)):
        for j in range(i + 1, len(reps)):
            a, b = reps[i], reps[j]
            same = _cross.same_side(a["art"], b["art"])
            comp = _cross.comparable(a["art"], b["art"])
            if same and not comp:
                # 同侧面但评分口径不同（如细盘 vs 落宫粗档）：并列保留，不互比、不降级
                layered = True
                mark = "并列"
                why = (f"两术同答「{a['aspect']}」，但口径不同"
                       f"（{a.get('scale', '')} vs {b.get('scale', '')}），"
                       "并列保留、不互比吉凶，也不据此降级")
            else:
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
                "relation": ("同侧" if comp else ("分层" if same else "互补")),
                "a_sign": a["sign"], "b_sign": b["sign"],
                "a_band": a.get("band", ""), "b_band": b.get("band", ""),
                "mark": mark, "why": why,
            })
    groups = {}
    for r in reps:
        groups.setdefault(r["side"], []).append(r)
    # 只有「同侧 + 同口径」的组才算可直接比较组（键用字符串，便于 JSON 序列化）
    cmp_groups = {}
    for r in reps:
        cmp_groups.setdefault((r["side"], r.get("scale", "")), []).append(r)
    same_groups = {}
    for (side, scale), grp in cmp_groups.items():
        if len(grp) < 2 or side == "其他":
            continue
        same_groups[side if side not in same_groups else f"{side}·{scale}"] = grp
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
    elif layered:
        overall, downgrade = "分层并列", False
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
        "layered": layered,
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

    # 1) 方向（等级带）：只让「同侧面 + 同口径（细盘）」的术直接比
    dir_all = [r for r in reports if r.get("side") == "一事成败"]
    dir_fine = [r for r in dir_all if r.get("scale") == "细盘"]
    dir_coarse = [r for r in dir_all if r.get("scale") not in ("细盘", "未标", "", None)]
    dir_arts = dir_fine if len(dir_fine) >= 2 else (dir_coarse if len(dir_coarse) >= 2 else [])
    coarse_note = ""
    if dir_coarse and dir_fine:
        coarse_note = "；" + "、".join(
            f"{r['short']}（{r.get('scale')} {r['grade']}）" for r in dir_coarse
        ) + " 口径不同，只入节奏层，不参与方向评级"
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
        detail += coarse_note
    elif dir_arts:
        r = dir_arts[0]
        state, detail = "单术给方向", f"仅{r['short']}答方向：{r['grade']}（{r.get('band')}）{coarse_note}"
    else:
        state = "无同侧方向"
        detail = "本次无口径相同的「一事成败」两术，方向不强行比"
        if dir_all:
            detail += "；" + "、".join(
                f"{r['short']} {r['grade']}（{r.get('scale')}）" for r in dir_all
            ) + " 分局不同口径，只作并列参考"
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
        detail = "；".join(
            f"{r['short']} 宜{len(r['quji'])}条／忌{len(r['bixiong'])}条，首条："
            f"{_item_head((r['quji'] or r['bixiong'])[0], 22)}" for r in y_arts)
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
                 "detail": "；".join(
                     (f"{r['short']} 忌{len(r['bixiong'])}条，先防：{_item_head(r['bixiong'][0], 24)}"
                      if r.get("bixiong") else f"{r['short']}：{_first_clause(r.get('risk'), 44)}")
                     for r in rk_arts),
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

def _sign_word(sign):
    return {"吉": "偏吉", "凶": "偏凶", "中": "中平偏谨慎"}.get(sign, sign)


def _first_clause(text, limit=44):
    s = _trim_brand(text, 200)
    s = re.split(r"[；。\n]", s, maxsplit=1)[0]
    if len(s) <= limit:
        return s
    # 超长时不硬切词：优先回退到最近的顿号 / 逗号处
    cut = max(s.rfind("、", 0, limit), s.rfind("，", 0, limit), s.rfind(",", 0, limit))
    return s[:cut] if cut >= max(8, limit - 14) else s[:limit]


def _item_head(x, limit=26):
    """宜忌条目的「标题头」：去掉 ** 与括注，在首个「够长的分隔处」截断，避免句中截断。"""
    s = re.sub(r"\*\*", "", str(x or "")).strip()
    head = s
    for m in re.finditer(r"[：:（(，,；;。——]", s):
        pre = s[:m.start()].strip()
        if len(pre) >= 4 or m.group(0) not in ("：", ":"):
            head = pre
            break
    return (head or s)[:limit]


def _split_action_item(x):
    """宜忌条目 → (动作标题, 依据正文)：标题与正文同源时去掉重复前缀。"""
    raw = re.sub(r"\*\*", "", str(x or "")).strip()
    head = _item_head(raw, limit=40)
    body = raw
    for sep in ("：", ":", " —— ", "——", " — "):
        if raw.startswith(head + sep):
            body = raw[len(head) + len(sep):].strip()
            break
    return head or raw[:24], body or raw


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
        return "盘眼直读：" + "；".join(bits) + "。"
    return f"盘面直读：{r.get('one_line', '')}。"


# ---------------- 合参骨架 v2：七章精简合参 ----------------

_CN_DIGITS = "〇一二三四五六七八九"

_ASPECT_Q = {
    "成败": "事情能成到什么程度",
    "体用动静": "跟事与人怎么相处、用什么力度",
    "快慢吉凶": "今天三段怎么走",
    "宜忌择吉": "当天哪些事可做、哪些别做",
    "方位时机": "往哪个方向、什么时候动",
    "人事情态应期": "事态怎么走、应期在何时",
    "主客胜负": "主客谁占先、大势如何",
    "四位速断": "事体与来意如何",
    "终身命理": "终身大势与流年",
    "阳宅方位": "宅向与方位布局",
    "方向时间窗": "方向倾向、时间窗与风险信号",
    "看相识人": "对面是什么样的人",
    "星象大势": "大势倾向与天象提醒",
    "报字测事": "所测之事的取象",
    "婚配合配": "两人合配度与互补",
    "取象射物": "所射之物的取象特征",
    "寻回方位": "能否寻回、方位与藏处",
    "特殊占": "本占法能断的一面",
}


def _cn_num(n):
    n = int(n)
    if n < 10:
        return _CN_DIGITS[n]
    if n == 10:
        return "十"
    if n < 20:
        return "十" + _CN_DIGITS[n - 10]
    if n < 100:
        return _CN_DIGITS[n // 10] + "十" + (_CN_DIGITS[n % 10] if n % 10 else "")
    return str(n)


def _art_roles(reps):
    """主参 / 辅参 / 节奏参 / 旁参 / 专项参：按侧面与评分口径分工，不按分数高低排座次。"""
    main = next((r for r in reps if r.get("side") == "一事成败" and r.get("scale") == "细盘"), None)
    roles = {}
    for r in reps:
        if main is not None and r is main:
            roles[r["art"]] = "主参"
        elif r["art"] in _xf.LIFETIME_ARTS:
            roles[r["art"]] = "旁参"
        elif r["art"] == "投资占验":
            roles[r["art"]] = "专项参"
        elif r.get("scale") == "粗档":
            roles[r["art"]] = "节奏参"
        else:
            roles[r["art"]] = "辅参"
    return roles


def _role_label(r, roles):
    return f"{roles.get(r['art'], '辅参')}·{r['aspect']}"


def _quote_line(r):
    qs = r.get("quotes") or []
    if not qs:
        return "本术未直接引用典籍原句（依断法规则推演）"
    return "；".join(f"《{q.get('book') or '典籍'}》「{(q.get('quote') or '')[:80]}」" for q in qs[:2])


def _label_of(text, limit=12):
    s = re.split(r"[（(：:，,；;。、]", str(text or ""), maxsplit=1)[0].strip()
    return s[:limit] or "一条"


def _join_items(items, limit=3, cap=34):
    vals = [str(x).strip().rstrip("。；;，,") [:cap] for x in (items or [])[:limit] if str(x).strip()]
    return "；".join(vals)


def _score_num(r):
    s = str(r.get("score") or "")
    return int(s) if s.isdigit() else None


def _score_txt(group):
    vals = [str(r.get("score")) for r in group if str(r.get("score") or "").isdigit()]
    return ("／".join(vals[:4]) + " 分") if vals else "无分"


def _rhythm_brief(r):
    rh = r.get("rhythm") or []
    if not rh:
        return "未给三段"
    return "→".join(str(x.get("label") or "") for x in rh)


def _anchor(r):
    src_lab = {"meta": "结构化互参元数据", "html-text": "分册正文", "md": "底稿正文"}.get(
        r.get("facts_source") or "", "分册正文")
    return (f"分册锚点：完整盘面、原文与推导见分册《{r.get('file_label') or r['short']}》"
            f"（本报告该术字段取自{src_lab}）；原文依据：{_quote_line(r)}。")


def _clean_fact(text, limit=0):
    """清掉事实抽取里残留的行号切片（如「、:41」）与多余空白，不改原意。"""
    s = re.sub(r"[、，；]?\s*:\d+", "", str(text or ""))
    s = re.sub(r"\s+", " ", s).strip(" ；，")
    return s[:limit] if limit else s


def _dim_art_line(r, key):
    if key == "dir":
        base = f"{r['grade']}（{r.get('score') or '—'}／100，{r.get('band') or '—'}）——{r['one_line']}"
        return base + f"；关键依据：{_first_clause(_basis_text(r), 76)}"
    if key == "rhythm":
        if r.get("rhythm"):
            return _phase_str(r["rhythm"]) + f"；本术盯「{r['focus']}」。"
        return (f"本术不给开头／中段／收尾三段，只按「{r['aspect']}」这一面作答："
                f"{_first_clause(r['one_line'], 46)}。")
    if key == "yiji":
        y, b = r.get("quji") or [], r.get("bixiong") or []
        parts = []
        if y:
            parts.append("宜：" + _join_items(y))
        if b:
            parts.append("忌：" + _join_items(b))
        return "；".join(parts) or "本术未给宜忌条目"
    if key == "timing":
        return _clean_fact(_trim_brand(r.get("yingqi"), 130)) or "本术未给应期"
    if key == "risk":
        b = r.get("bixiong") or []
        if b:
            return _join_items(b, cap=36)
        return _clean_fact(_trim_brand(r.get("risk"), 110))
    return r["one_line"]


def _dim_conclusion(reps, fusion, dims, key):
    verdict = fusion["verdict"]
    if key == "dir":
        d = dims[0]
        grp = [r for r in reps if r["short"] in (d.get("group") or [])]
        if verdict == "信号冲突":
            return ("**同侧面各术吉凶相反——方向层不取有利一维，按「信号冲突，仅供参考」处理："
                    "先按各术分册的证伪条件看，不据此下重手。**")
        if grp and verdict in ("一致", "同向档位差"):
            signs = {r["sign"] for r in grp}
            if len(signs) == 1:
                word = _sign_word(next(iter(signs)))
                extra = ("同档「%s」" % grp[0].get("band")) if verdict == "一致" else "档位并列、不硬合成一档"
                return (f"**{len(grp)}术同答「{grp[0]['aspect']}」，方向同为{word}（{extra}）——"
                        "方向可以按这个定，力度按各术扣分项收着用。**")
            return (f"**{'、'.join(r['short'] for r in grp)}同答成败但吉凶不同："
                    "方向并列保留，不硬取一边。**")
        if grp:
            r0 = grp[0]
            return (f"**方向只由 {'、'.join(r['short'] for r in grp)} 作答：{r0['grade']}——"
                    f"{_first_clause(r0['one_line'], 40)}；其余术不答成败，只补维度。**")
        dir_all = [r for r in reps if r.get("side") == "一事成败"]
        if dir_all:
            bits = "；".join(f"{r['short']} {r['grade']}（{r.get('scale') or '口径未标'}）" for r in dir_all)
            return (f"**方向只有 {'、'.join(r['short'] for r in dir_all)} 答，且口径不同（{bits}）——"
                    "并列参考，不横向比吉凶、也不据此降级。**")
        return ("**本次没有两术同答「一事成败」，方向不强行比：逐术各看，"
                "谁答哪一面就按那一面用。**")
    if key == "rhythm":
        d = dims[1]
        arts = [r for r in reps if r.get("rhythm")]
        if len(arts) >= 2 and d.get("shared"):
            return "**" + "；".join(d["shared"][:2]) + "——三段按共识排：能谈的段谈事，拖的段只做确认。**"
        if len(arts) >= 2:
            return ("**各术都给三段但落点不同，按并列对照：谁给的吉段先用，"
                    "凶段只做确认与收口。**")
        if arts:
            return (f"**只有 {arts[0]['short']} 给三段节奏：{_phase_str(arts[0]['rhythm'])}；"
                    "其余术不答时序，节奏按它排。**")
        return "**各术都没给开头／中段／收尾三段，节奏不强行编：按「时机」维度的观察点走。**"
    if key == "yiji":
        themes = [t for t in shared_themes(reps) if len(t[1]) >= 2]
        if themes:
            return ("**" + "；".join(f"{n}（{'、'.join(a)}）" for n, a, _ in themes[:3])
                    + " 是两术以上共同指向的同一件事——这几条按最硬的处理。**")
        return "**各术宜忌不重叠，按互补汇总：谁给的条目就照做，不互相抵消。**"
    if key == "timing":
        arts = [r for r in reps if r.get("yingqi")]
        if len(arts) >= 2:
            return ("**各术应期取法不同（" + "、".join(r["short"] for r in arts)
                    + "），只作并列观察刻度：不合成统一日期，到点只核对信号是否兑现。**")
        if arts:
            return f"**只有 {arts[0]['short']} 给应期：{_first_clause(arts[0]['yingqi'], 46)}；只作观察刻度。**"
        return "**各术未给应期：只按当天的观察点看，不编造承诺日期。**"
    if key == "risk":
        if verdict == "信号冲突":
            return "**本盘已判信号冲突：风险按「各术各守本术避忌」处理，不挑有利一维行动。**"
        themes = [t for t in shared_themes(reps) if len(t[1]) >= 2]
        if themes:
            return ("**最硬的共同风险：" + "；".join(f"{n}（{'、'.join(a)}）" for n, a, _ in themes[:3])
                    + "——这三类先按红线处理。**")
        return "**各术避忌不重叠：逐术各守本术红线，不把某一术的忌当成全体忌。**"
    return ""


def _dim_action(reps, dims, key, fusion):
    if key == "dir":
        if fusion["verdict"] == "信号冲突":
            return ("先只做可撤回的一步（问价、探口风、要个说法），不做不可逆的动作；"
                    "按各术分册的证伪条件逐条观察，等信号同向了再推。")
        return ("把事往前推一格即可，不按满额预期；各术的扣分项当成天花板，"
                "碰到扣分项指的情形就先停一下、把口径问清再动。")
    if key == "rhythm":
        tones = {}
        for r in reps:
            for x in (r.get("rhythm") or []):
                tones.setdefault(x.get("phase") or "", set()).add(x.get("tone") or "")
        ji = [p for p, t in tones.items() if "吉" in t and "凶" not in t]
        xiong = [p for p, t in tones.items() if "凶" in t and "吉" not in t]
        mixed = [p for p, t in tones.items() if "吉" in t and "凶" in t]
        parts = []
        if ji:
            parts.append(f"「{'、'.join(ji)}」用来谈事、定口径、动手")
        if mixed:
            parts.append(f"「{'、'.join(mixed)}」各家说法不一，只做可撤回的推进、把口径问清")
        if xiong:
            parts.append(f"「{'、'.join(xiong)}」只做确认、复述、收口，不押结果")
        if parts:
            return "；".join(parts) + "。"
        return "三段未成形：按「时机」维度给的观察点走，事到一段就先确认再往下推。"
    if key == "yiji":
        y = [str(x) for r in reps for x in (r.get("quji") or [])][:3]
        b = [str(x) for r in reps for x in (r.get("bixiong") or [])][:3]
        parts = []
        if y:
            parts.append("先做宜的三条：" + _join_items(y, cap=30))
        if b:
            parts.append("忌的三条按红线处理：" + _join_items(b, cap=30))
        return "；".join(parts) + "。" if parts else "宜忌未给，按本术分册照做。"
    if key == "timing":
        return "到观察点只核对信号是否兑现，不当承诺日期；不为了「等应期」把该做的一步拖过今天。"
    if key == "risk":
        b = [str(x) for r in reps for x in (r.get("bixiong") or [])][:3]
        if b:
            return "先防：" + _join_items(b, cap=30) + "；出现这些信号就先停下来，把口径写清再动。"
        return "先守边界：金额、人名、精确时间一概不猜；出现反证就回头核对本术分册的证伪条件。"
    return ""


def _pick_items(reps, field, limit=6, per_art=3):
    pool = [list(r.get(field) or [])[:per_art] for r in reps]
    picks = []
    while len(picks) < limit and any(pool):
        for k, r in enumerate(reps):
            if k < len(pool) and pool[k]:
                picks.append((r, pool[k].pop(0)))
                if len(picks) >= limit:
                    break
    return picks


def compose_markdown(reports, fusion, dims=None, question="", moment="", warnings=None):
    reps = list(reports)
    if dims is None:
        dims = fuse_dimensions(reps, fusion)
    n = len(reps)
    cn = _cn_num(n)
    question = question or next((r["question"] for r in reps if r.get("question")), "") or "本次问事"
    moment = moment or next((r["moment"] for r in reps if r.get("moment")), "")
    overall = fusion["verdict"]
    roles = _art_roles(reps)
    out = []

    _concl = [f"合参判定「{overall}」，综合置信 {fusion['confidence']}"]
    _rh = [r for r in reps if r.get("rhythm")]
    if len(_rh) >= 2 and dims[1].get("shared"):
        _concl.append(dims[1]["shared"][0])
    _themes = [t for t in shared_themes(reps) if len(t[1]) >= 2]
    if _themes:
        _concl.append("共同指向：" + "、".join(t[0] for t in _themes[:2]))
    _ji_top = [str(x) for r in reps for x in (r.get("quji") or [])][:2]
    _bi_top = [str(x) for r in reps for x in (r.get("bixiong") or [])][:2]
    if _ji_top:
        _concl.append("宜：" + "、".join(_first_clause(x, 16) for x in _ji_top))
    if _bi_top:
        _concl.append("忌：" + "、".join(_first_clause(x, 16) for x in _bi_top))

    out.append(f"# 多术互参报告 · {question}（精简合参版）")
    out.append("")
    out.append("| 项 | 内容 |")
    out.append("|---|---|")
    out.append(f"| 方法 | 多术互参（{' · '.join(r['short'] for r in reps)}） |")
    out.append(f"| 占期 | {moment or '以各术起盘时间为准'} |")
    out.append(f"| 问事 | {question} |")
    out.append(f"| 合参结论 | {'；'.join(_concl)}。 |")
    out.append("| 读法 | 先看第一章定分工与评级，再看第二章各术盘图，第三章按五维同题合读，"
               "第四章看分歧怎么裁，第五章看时机与宜忌，第六章收口。 |")
    out.append("")

    # 一、各术一览
    out.append(f"## 一、{cn}术一览")
    out.append("")
    out.append("### 1.1 各术断语一览")
    out.append("")
    out.append("| 术 | 分工（侧面） | 断语（一句话） | 七级评级 | 置信 |")
    out.append("|---|---|---|---|---|")
    for r in reps:
        out.append("| %s | %s | %s | %s（%s／100） | %s |" % (
            r["short"], _role_label(r, roles), r["one_line"].replace("|", "／"),
            r["grade"], r["score"] or "—", r["confidence"]))
    out.append("")
    out.append("### 1.2 多术互参表")
    out.append("")
    out.append("| 术 | 同侧分组 | 吉凶方向 | 评级 | 关键依据 |")
    out.append("|---|---|---|---|---|")
    for r in reps:
        out.append("| %s | %s（%s） | %s | %s | %s |" % (
            r["short"], r["side"], r.get("scale") or "口径未标", _sign_word(r["sign"]), r["grade"],
            _first_clause(_basis_text(r), 64).replace("|", "／")))
    out.append("")
    out.append(f"### 1.3 {cn}术分工与读法")
    out.append("")
    for r in reps:
        _q = _ASPECT_Q.get(r["aspect"], "本术所长的那一面")
        out.append(f"- **{r['short']}（{_role_label(r, roles)}）**：答「{_q}」——{r['focus']}；{_anchor(r)}")
    out.append("")
    _scales = {}
    for r in reps:
        _scales.setdefault(r.get("scale") or "口径未标", []).append(r)
    if len(_scales) >= 2:
        _p = "；".join(f"{'、'.join(x['short'] for x in g)} 按「{s}」口径（{_score_txt(g)}）"
                      for s, g in _scales.items())
        out.append(f"- **分数不可横比**：{_p}。不同口径的分数只说明各自那一面，"
                   "不横向比吉凶，也不因此把整份结论降级。")
    else:
        out.append(f"- **分数口径一致**：各术同为「{next(iter(_scales))}」口径，可以横向比档位，"
                   "但仍不把某一术的扣分项抹平。")
    out.append("")
    for r in reps:
        _lt = r.get("lifetime") or {}
        if r["art"] in _xf.LIFETIME_ARTS and (_lt.get("dayun") or _lt.get("retro")):
            out.append("- **命理视角 · %s**：%s。" % (r["short"], "；".join(x for x in (
                ("大运/大限：" + _lt.get("dayun", "")) if _lt.get("dayun") else "",
                ("前事校验：" + _lt.get("retro", "")) if _lt.get("retro") else "") if x)))
            out.append("")
        if r["art"] == "投资占验" and r.get("windows"):
            out.append(f"- **五档时间窗摘要 · {r['short']}**：{r['windows']}。")
            out.append("")
        if r["art"] in _xf.NO_PAN_ARTS and r.get("no_pan_note") and not (r.get("embed") or {}).get("figure"):
            out.append(f"- **无盘术说明 · {r['short']}**：本术不起盘、无盘图；取象依据：{r['no_pan_note']}。")
            out.append("")
    for w in (warnings or []):
        out.append(f"**口径提示**：{w}（本报告按同一问事合并，时间差异请自行留意）。")
        out.append("")

    # 二、各术盘图
    out.append(f"## 二、{cn}术盘图")
    out.append("")
    for idx, r in enumerate(reps, 1):
        out.append(f"### 2.{idx} {r['short']}盘图")
        out.append("")
        slug = SLUGS.get(r["art"], "")
        emb = r.get("embed") or {}
        if emb.get("figure") or emb.get("blocks"):
            out.append(f"【原盘图：{slug}】")
        else:
            out.append(f"本术无原盘图（{r['shape']}）；取象依据："
                       f"{_trim_brand(r.get('no_pan_note') or r['one_line'], 120)}")
        out.append("")

    # 三、同题合读（五维）
    out.append("## 三、同题合读（按五维）")
    out.append("")
    _DIMS = (
        ("dir", "3.1 方向：能不能成、成到什么程度"),
        ("rhythm", "3.2 节奏：起头、中段、收尾怎么走"),
        ("yiji", "3.3 宜忌：该做什么、别做什么"),
        ("timing", "3.4 时机：什么时候看、什么时候动"),
        ("risk", "3.5 风险：最该防的几件事"),
    )
    for key, title in _DIMS:
        out.append(f"### {title}")
        out.append("")
        out.append(f"- **结论**：{_dim_conclusion(reps, fusion, dims, key)}")
        for r in reps:
            out.append(f"- **{r['short']}**：{_dim_art_line(r, key)}")
        out.append(f"- **怎么做**：{_dim_action(reps, dims, key, fusion)}")
        out.append("")

    # 四、同题对勘与分歧裁定
    out.append("## 四、同题对勘与分歧裁定")
    out.append("")
    out.append("### 4.1 对勘总表")
    out.append("")
    out.append("| 共题 | " + " | ".join(r["short"] for r in reps) + " | 对勘结论 |")
    out.append("|" + "---|" * (n + 2))
    for i, (key, _t) in enumerate(_DIMS):
        cells = []
        for r in reps:
            if key == "dir":
                cells.append(f"{r['grade']} {r.get('score') or '—'}：{_first_clause(r['one_line'], 66)}")
            elif key == "rhythm":
                cells.append(_rhythm_brief(r))
            elif key == "yiji":
                _y, _b = r.get("quji") or [], r.get("bixiong") or []
                _first = (_item_head(_y[0]) if _y else (_item_head(_b[0]) if _b else "—"))
                cells.append(f"宜 {len(_y)} 条／忌 {len(_b)} 条：{_first}")
            elif key == "timing":
                cells.append(_first_clause(r.get("yingqi"), 44) or "—")
            else:
                _b = r.get("bixiong") or []
                cells.append((_item_head(_b[0]) if _b else _trim_brand(r.get("risk"), 34)) or "—")
        _v = fusion["verdict"] if key == "dir" else dims[i]["state"]
        out.append("| %s | %s | **%s** |" % (
            {"dir": "方向（等级带）", "rhythm": "节奏（三段）", "yiji": "宜忌（趋避）",
             "timing": "时机（应期）", "risk": "风险"}[key],
            " | ".join(str(c).replace("|", "／") for c in cells), _v))
    out.append("")
    out.append("### 4.2 维度信号对照")
    out.append("")
    out.append("| 维度 | " + " | ".join(r["short"] for r in reps) + " |")
    out.append("|" + "---|" * (n + 1))
    out.append("| 对照板占位 | " + " | ".join("—" for _ in reps) + " |")
    out.append("")
    out.append("### 4.3 分歧归因与裁定")
    out.append("")
    _rows = []
    _vals = [(r, _score_num(r)) for r in reps]
    _nums = [v for _, v in _vals if v is not None]
    if len(_nums) >= 2 and max(_nums) - min(_nums) >= 15:
        _lo = min(((r, v) for r, v in _vals if v is not None), key=lambda x: x[1])
        _hi = max(((r, v) for r, v in _vals if v is not None), key=lambda x: x[1])
        _rows.append((
            "评级差 %d 分" % (max(_nums) - min(_nums)),
            f"{_lo[0]['short']} {_lo[0]['grade']} {_lo[1]} vs {_hi[0]['short']} {_hi[0]['grade']} {_hi[1]}",
            f"**口径差**：{_lo[0]['short']} 走「{_lo[0].get('scale') or '未标'}」尺子，"
            f"{_hi[0]['short']} 走「{_hi[0].get('scale') or '未标'}」尺子，评的不是同一件事",
            "不构成信号冲突、不降级；低分那一术只在本术那一面生效，不参与成败评级"))
    if len(_scales) >= 2:
        _rows.append((
            "分数能不能横比",
            "；".join(f"{s}：{'、'.join(x['short'] for x in g)}" for s, g in _scales.items()),
            "**刻度差**：各术评分体系不同源，细盘带扣分项、粗档只给落宫吉凶",
            "并列各自解读，不折成统一分，也不拿粗档分压低整份结论"))
    if len([r for r in reps if r.get("yingqi")]) >= 2:
        _rows.append((
            "观察刻度不同尺",
            "；".join(f"{r['short']}：{_first_clause(r.get('yingqi'), 20)}" for r in reps if r.get("yingqi")),
            "**分工差**：应期取法各门不同，强行合并就是编造",
            "并列保留，只做观察点对照，不合成统一日期"))
    if dims[1].get("shared") or len([r for r in reps if r.get("rhythm")]) >= 2:
        _rows.append((
            "过程描述看似不一致",
            "；".join(f"{r['short']}：{_phase_str(r.get('rhythm')) or '未给三段'}" for r in reps),
            "**层面差**：有的术说事情本身，有的术说节奏快慢，两层可以同时为真",
            "合成看：事情本身与节奏分开处理，不互相否定"))
    _rows.append((
        "各术内部张力",
        "；".join(f"{r['short']}：{_first_clause(r['one_line'], 26)}" for r in reps),
        "各术分册已把自家扣分项并列保留，互参不重复降级",
        "并入方向与风险两行，不改写成单一吉凶"))
    out.append("| 分歧 | 表象 | 归因 | 裁定 |")
    out.append("|---|---|---|---|")
    for _a, _b, _c, _d in _rows:
        out.append("| %s | %s | %s | %s |" % (
            _a, str(_b).replace("|", "／"), str(_c).replace("|", "／"), str(_d).replace("|", "／")))
    out.append("")
    out.append("### 4.4 为什么不是信号冲突")
    out.append("")
    if fusion["verdict"] == "信号冲突":
        out.append("本盘**确实构成信号冲突**：同侧面、同口径的两术给出相反吉凶。按规矩不取有利一维，"
                   "整份结论降级为「仅供参考」，各术分册仍保留原判，供事后核对。")
        out.append("")
        out.append("冲突的处理方式是：先按各术分册列出的证伪条件同时观察，谁先被证伪就先放下谁；"
                   "在信号重新同向之前，只做可撤回的动作。")
    else:
        out.append("旧口径会把各术一股脑塞进「一事成败」一格比七级评级的吉凶方向，"
                   "很容易出现「几吉几凶 = 信号冲突」，然后把整份结论降级成「仅供参考」。本报告不这么算，原因有三：")
        out.append("")
        out.append("第一，**尺子不同**：" + "；".join(
            f"{s}口径为 {'、'.join(x['short'] for x in g)}" for s, g in _scales.items())
            + "。粗档分只说本术落点吉凶，细盘分带扣分项，两者不是同一把尺子，横向比就是拿口径差当矛盾。")
        out.append("")
        out.append("第二，**题目不同**：" + "；".join(
            f"{r['short']}答「{r['aspect']}」" for r in reps)
            + "。各答一面的事可以同时为真：事情底色好，不妨碍当天节奏慢；节奏慢，也不等于事不成。")
        out.append("")
        _same_sign = {r["sign"] for r in reps}
        _evid = "；".join(f"{r['short']}「{_first_clause(r['one_line'], 24)}」" for r in reps)
        if len(_same_sign) == 1:
            out.append(f"第三，**盘面证据同向而非相反**：{_evid}——本次各术没有出现一术大吉、"
                       "另一术同题大凶的直接对照，分歧都在口径与层面，不在吉凶方向。")
        else:
            out.append(f"第三，**盘面证据各守其面**：{_evid}——方向差异来自各术所答侧面不同，"
                       "不是同一题上的正反结论；同题同口径的反证本次没有出现。")
        out.append("")
        out.append("因此本盘不做信号冲突降级，只做分层采信与分歧解释；各术一致只增加相对可信度，不等于保证准确。")
    out.append("")
    out.append("### 4.5 融合三态（五维裁决）")
    out.append("")
    out.append("| 维度 | 状态 |")
    out.append("|---|---|")
    out.append("| 裁决板占位 | — |")
    out.append("")

    # 五、时机与宜忌（趋吉避凶）
    out.append("## 五、时机与宜忌（应期 · 趋吉避凶）")
    out.append("")
    out.append("本章把时机与趋吉避凶并看：先列各术应期刻度，再挑最要紧的趋吉、避凶条目。")
    out.append("")
    out.append("### 5.1 各术应期（只作观察刻度）")
    out.append("")
    for r in reps:
        out.append(f"- **{r['short']}**：{_clean_fact(_trim_brand(r.get('yingqi'), 160))}")
    out.append("")
    out.append("**白话**：各术给的都是观察刻度，不是承诺日期；到点只核对信号是否兑现。")
    out.append("")
    out.append("### 5.2 趋吉（挑最要紧的六条）")
    out.append("")
    _picks = _pick_items(reps, "quji")
    if _picks:
        for r, x in _picks:
            lab, body = _split_action_item(x)
            out.append(f"- **{r['short']} · {lab}**：{body}")
    else:
        out.append("- **共同**：今天只做可撤回的一步（问价、探口风、要个说法），别一把押上。")
    out.append("")
    out.append("### 5.3 避凶（挑最要紧的六条）")
    out.append("")
    _picks = _pick_items(reps, "bixiong")
    if _picks:
        for r, x in _picks:
            lab, body = _split_action_item(x)
            out.append(f"- **{r['short']} · {lab}**：{body}")
    else:
        out.append("- **共同**：金额、人名、精确时间一概不猜；出现反证就停下核对。")
    out.append("")
    out.append("### 5.4 白话总结")
    out.append("")
    out.append(f"这一盘把 {n} 术放在一起看：{_narr_short(reps, fusion)}"
               "分数高低只在各自那把尺子上成立，真正能拿去用的是方向、节奏、宜忌、时机、风险这五条。")
    out.append("")
    out.append("### 5.5 今日可行的一小步")
    out.append("")
    _steps = [r["step"] for r in reps if r.get("step")]
    out.append((_steps[0] if _steps else "写下明天最要紧的一件事与一条规矩，明天照做并在收尾核对。")[:200])
    out.append("")

    # 六、结论总结
    out.append("## 六、结论总结")
    out.append("")
    out.append(f"你问的是「{question}」。")
    out.append("")
    out.append("### 6.1 综合结论")
    out.append("")
    out.append(f"**结论**：{overall}"
               + ("（信号冲突，仅供参考）" if fusion["downgrade"] else "")
               + f"；综合置信 {fusion['confidence']}。{fusion_narrative(fusion)}")
    out.append("")
    out.append("**依据**：" + "；".join(
        f"{r['short']}「{r['grade']}·{_first_clause(r['one_line'], 36)}」" for r in reps))
    out.append("")
    out.append("**术语解读**：融合三态分「一致 / 冲突 / 互补」——同侧同口径同向同档为一致，"
               "同向不同档为档位差并列，同侧吉凶相反为冲突并降级，异侧分答不同侧面为互补。")
    out.append("")
    if any(r["art"] in _xf.LIFETIME_ARTS for r in reps):
        out.append("**视角说明**：命理类术法（八字／紫微／七政）参的是终身大势与流年，不当作一事吉凶加权；"
                   "与一事一占同参时按异侧互补并看。")
        out.append("")
    if any(r["art"] == "投资占验" for r in reps):
        out.append("**视角说明**：投资占验自带五档时间窗矩阵与风险信号，按方向倾向／时间窗／风险分维度看，"
                   "不与一事吉凶混比，也不构成投资建议。")
        out.append("")
    out.append("**落到你身上**：" + _dim_action(reps, dims, "yiji", fusion))
    out.append("")
    out.append("**反例**：若实况与同侧同口径各术的方向明显相反，或某术的起盘时间、交节口径有误，"
               "则本轮融合结论不成立，应重排对应术法再参。")
    out.append("")
    out.append("### 6.2 整件事怎么看")
    out.append("")
    out.append(_narr_short(reps, fusion)
               + "所以结论不是一个吉凶字，而是分工：谁答成色、谁答做法、谁答节奏，各取各的那一面，"
                 "再把分歧按第四章的裁定分层采信。")
    out.append("")
    out.append("### 6.3 现在就能做")
    out.append("")
    out.append(_dim_action(reps, dims, "timing", fusion))
    out.append("")

    # 七、风险边界与免责
    out.append("## 七、风险边界与免责")
    out.append("")
    out.append(f"**本盘边界**：本报告只作「{question}」的多术交叉参考，不给具体金额、人名、精确事件与承诺日期；"
               "各术只能断其盘面能断的范围。")
    out.append("")
    out.append("**判断停在哪**：多术一致只增加相对可信度，不等于保证准确；"
               + ("出现信号冲突时已按规矩降级，不取有利一维硬下结论。" if fusion["downgrade"]
                  else "出现分歧时按各术分工分层采信，不硬合成一个吉凶字。"))
    out.append("")
    for r in reps:
        out.append(f"- **{r['short']}边界**：{_trim_brand(r['risk'])[:120]}")
    out.append("")
    out.append(f"> {_DISCLAIMER}")
    out.append("")
    return "\n".join(out)


def _narr_short(reps, fusion):
    """一句话说清「各术不是冲突而是分工」。"""
    verdict = fusion["verdict"]
    head = {"一致": "同侧各术方向一致，可信度相对加强",
            "同向档位差": "同侧同向但档位不同，按档位并列不硬合",
            "分层并列": "同题不同口径的分层并列，各归各层读",
            "互补": "各术分答不同侧面，属互补关系",
            "信号冲突": "同侧同口径吉凶相反，已降级为仅供参考"}.get(verdict, "按互补并看")
    return head + "——" + "；".join(
        f"{r['short']}答「{r['aspect']}」{r['grade']}" for r in reps) + "。"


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
    # 2–4 术走横列对照格；≥5 术改「一术一卡」，卡内纵列同一批维度（2–20 术同一套组件）
    if len(reps) <= 4:
        board_body = (f'<div class="xh-cmp" style="--xh-n:{len(reps)}">'
                      f'{"".join(grid)}</div>')
    else:
        cards = []
        for r in reps:
            fs = "".join(f'<div class="xh-sa-f"><i>{_esc(label)}</i>'
                         f'<span>{_esc(fn(r))}</span></div>' for label, fn in rows)
            cards.append(
                f'<article class="xh-sa xh-tone-{_tone_of_grade(r["grade"])}">'
                f'<header><b>{_esc(r["short"])}</b><span>{_esc(r["aspect"])}</span>'
                f'<em>{_esc(r["grade"])} · {_esc(r.get("band", ""))}</em></header>'
                f'{fs}</article>')
        board_body = f'<div class="xh-sa-grid">{"".join(cards)}</div>'
    compare = ('<div class="xh-compare-board">'
               '<div class="xh-cap"><b>异同对照板</b>'
               '<span>盘面形态 · 关注维度 · 方向等级 · 节奏 · 宜忌 · 时机</span></div>'
               + board_body
               + (f'<div class="xh-cons-strip">{"".join(foot)}</div>' if foot else "")
               + '</div>')

    # ---- 五维裁决板：一维一行，左侧维度序 + 维度名 + 状态印，右侧逐条明细 ----
    cards = []
    for i, d in enumerate(dims, 1):
        tone = _dim_tone(d.get("state"))
        detail = re.sub(r"\s*—{2,}\s*", "；", str(d.get("detail") or ""))
        parts = [x.strip(" ；。") for x in re.split(r"[；;]", detail) if x.strip(" ；。")]
        items = "".join(f'<p class="xh-vd-item">{_esc(x)}</p>' for x in parts[:6]) \
            or '<p class="xh-vd-item">—</p>'
        cards.append(
            f'<article class="xh-vd xh-st-{tone}">'
            f'<div class="xh-vd-side"><span class="xh-vd-no">{i:02d}</span>'
            f'<b>{_esc(d["dim"])}</b><em>{_esc(d["state"])}</em></div>'
            f'<div class="xh-vd-body">{items}</div></article>')
    fusion_board = ('<div class="xh-fusion-board">'
                    '<div class="xh-cap"><b>五维裁决板</b>'
                    '<span>方向（等级带）· 节奏（三段）· 宜忌 · 时机 · 风险</span></div>'
                    f'<div class="xh-vd-list">{"".join(cards)}</div></div>')
    return compare, fusion_board


_AUTO_HEADS = ("术语小抄", "原文依据", "应期", "白话解读", "结论总结", "免责声明")


def strip_auto_sections_md(md_text, n_arts=0):
    """删掉渲染器按「单术骨架」自动追加的重复章，并还原两章被骨架改写的标题。

    渲染器会给每个 H2 自动补「一、二、…」序号，而合参底稿本身已带序号，
    因此这里同时去掉重复的前缀（「## 二、二、二术盘图」→「## 二、二术盘图」）。
    「结论总结」只保留合参骨架自己的那一章，后面骨架补的重复章丢弃。
    """
    cn = _cn_num(n_arts) if n_arts else ""
    out, skip, seen_concl = [], False, False
    for ln in str(md_text or "").split("\n"):
        m = re.match(r"^##\s+(.+?)\s*$", ln)
        if m:
            title = re.sub(r"^([一二三四五六七八九十]+、)\1+", r"\1", m.group(1).strip())
            base = title.split("、", 1)[1] if "、" in title else title
            skip = base in _AUTO_HEADS or base.startswith("边界（")
            if base == "结论总结":
                skip = seen_concl
                seen_concl = True
            if not skip and cn and base == "盘面事实":
                ln = f"## 一、{cn}术一览"
            elif not skip and base == "趋吉避凶":
                ln = "## 五、时机与宜忌"
            else:
                ln = "## " + title
        if not skip:
            out.append(ln)
    return "\n".join(out)


def _normalize_duoshu_heads(soup, n_arts):
    """把单术骨架追加的重复章删掉，并把被骨架改名的两章标题复原成合参章名。"""
    for h2 in list(soup.find_all("h2")):
        t = h2.select_one(".h2-t")
        name = t.get_text(strip=True) if t is not None else ""
        if name not in _AUTO_HEADS:
            continue
        nxt = h2.find_next_sibling()
        while nxt is not None and nxt.name != "h2":
            cur, nxt = nxt, nxt.find_next_sibling()
            cur.decompose()
        h2.decompose()

    cn = _cn_num(n_arts)
    want = {"盘面事实": f"一、{cn}术一览", "趋吉避凶": "五、时机与宜忌"}
    for h2 in soup.find_all("h2"):
        t = h2.select_one(".h2-t")
        if t is None:
            continue
        name = t.get_text(strip=True)
        if name not in want:
            continue
        t.string = want[name]
        hid = h2.get("id")
        if hid:
            for a in soup.select(f'a[href="#{hid}"] .art-toc-t'):
                a.string = want[name]

    # 目录：删掉指向已删章节的条目，剩下的重新编号
    alive = {h.get("id") for h in soup.find_all("h2") if h.get("id")}
    for li in list(soup.select("li.art-toc-item")):
        a = li.find("a")
        href = (a.get("href") or "").lstrip("#") if a is not None else ""
        if href and href not in alive:
            li.decompose()
    for i, no in enumerate(soup.select("li.art-toc-item .art-toc-no"), 1):
        no.string = "%02d" % i


_CH_SUBS = (
    ("一览", "先看各术各答哪一面 · 本轮参术与分工"),
    ("盘图", "一术一盘原样展卷 · 盘型、读法与落点"),
    ("同题合读", "五个维度分别裁决 · 不合成一个总分"),
    ("对勘", "同题不同尺 · 先对勘再加权，不做假冲突"),
    ("时机", "应期只作观察刻度 · 趋避按术分工落地"),
    ("结论", "把前五章合成一句话 · 能做什么、别做什么"),
    ("风险边界", "本盘哪里会错、哪里不承诺"),
)


def _decorate_heads(soup):
    """章题副标：没带 h2-sub 的章补一句固定导读（按章名映射，与参术数量/术种无关）。"""
    page = soup.select_one("div.page")
    if page is None:
        return
    for h2 in page.find_all("h2", recursive=False):
        t = h2.select_one(".h2-t")
        name = t.get_text(strip=True) if t is not None else h2.get_text(strip=True)
        if t is None:
            continue
        sub = next((v for k, v in _CH_SUBS if k in name), "")
        cur = h2.select_one(".h2-sub")
        if cur is not None:
            if sub and len(cur.get_text(strip=True)) <= 6:
                cur.string = sub
            continue
        if not sub:
            continue
        sp = soup.new_tag("span")
        sp["class"] = ["h2-sub"]
        sp.string = sub
        h2.append(sp)



def inject_panels(html_text, reports, dims=None, fusion=None):
    try:
        from bs4 import BeautifulSoup
    except Exception:
        return html_text
    soup = BeautifulSoup(html_text, "html.parser")
    try:
        _normalize_duoshu_heads(soup, len(reports))
    except Exception:
        pass
    try:
        _decorate_heads(soup)
    except Exception:
        pass
    css_parts = []
    for idx, r in enumerate(reports, 1):
        emb = r.get("embed") or {}
        if not emb:
            continue
        slug = SLUGS.get(r["art"], "")
        marker = re.compile(r"原盘图[：:\s]*" + re.escape(slug or "__none__") + r"\s*】?")
        target = None
        for p in soup.find_all(["p", "div"]):
            t = p.get_text(" ", strip=True)
            if slug and marker.search(t) and len(t) <= 40:
                target = p
                break
        if target is None:
            # 兼容旧骨架的「盘面图位 · 术名」行
            for p in soup.find_all(["p", "div"]):
                t = p.get_text(" ", strip=True)
                if f"盘面图位 · {r['short']}" in t and len(t) < 80:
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
            _pan_renderer.render_scope_html(
                _esc(slug), raw_blocks,
                head={"no": "盘 %02d" % idx,
                      "name": _esc(r["short"]),
                      "role": _esc(r.get("aspect") or ""),
                      "shape": _esc(_pan_meta(r["art"])[0]),
                      "hint": _esc(_pan_meta(r["art"])[1])}),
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
    # 展卷框与章节题牌的覆盖样式：必须晚于 xh-embed-css 注入，
    # 否则各术源稿自带 figure.pan-card / 图鉴块 margin（带 !important）会压回去，撑出灰带。
    try:
        from util.atlas_ext import duoshu as _duoshu
        st2 = soup.new_tag("style", id="xh-layout-css")
        st2.string = _duoshu.PAN_LAYOUT_CSS
        if soup.head is not None:
            soup.head.append(st2)
        else:
            soup.append(st2)
    except Exception:
        pass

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


def _design_coverage_fails(html_text):
    """正文（展卷之外）不得残留通用兜底块 / 裸表：表一律要重绘成互参图版。"""
    try:
        from bs4 import BeautifulSoup
    except Exception:
        return []
    soup = BeautifulSoup(html_text or "", "html.parser")
    for sc in soup.select(".xh-pan-scope"):
        sc.decompose()
    body = soup.body or soup
    fails = []
    for cls, why in (("at-dossiers", "通用档案卡兜底"),
                     ("at-mosaic", "通用拼贴兜底"),
                     ("art-ledger--conditions", "条件台账兜底"),
                     ("art-fallback", "兜底框")):
        if body.select("." + cls):
            fails.append("正文仍有 .%s（%s），须重绘为互参专属图版" % (cls, why))
    if body.find("table"):
        fails.append("正文仍有未转图的 <table>（表须渲染成图）")
    # 关键小节必须落到互参专属图版：防止转换时抛错被静默吞掉、整节内容丢失
    must = (("对勘总表", "xh-duikan"), ("维度信号对照", "xh-compare-board"),
            ("分歧归因与裁定", "xh-ruling"), ("融合三态", "xh-fusion-board"),
            ("各术应期", "xh-yingqi"))
    for h3 in body.find_all("h3"):
        t = h3.get_text(" ", strip=True)
        for kw, cls in must:
            if kw not in t:
                continue
            ok = False
            n = h3.find_next_sibling()
            while n is not None and n.name not in ("h2", "h3"):
                if cls in (n.get("class") or []) or n.select_one("." + cls):
                    ok = True
                    break
                n = n.find_next_sibling()
            if not ok:
                fails.append("「%s」未落到 .%s 图版（内容可能丢失）" % (t[:16], cls))
    return fails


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
    fails.extend(_design_coverage_fails(html_text))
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
    for idx, r in enumerate(reports, 1):
        if not r.get("grade"):
            fails.append(f"{r['short']}缺七级评级")
        if not r.get("one_line"):
            fails.append(f"{r['short']}缺一句话结论")
        if not re.search(r"^### 2\." + str(idx) + r"\s+" + re.escape(r["short"]) + r"盘图$",
                         md_text, flags=re.M):
            fails.append(f"{r['short']}缺盘图分卷（### 2.{idx} {r['short']}盘图）")
        if f"| {r['short']} |" not in md_text:
            fails.append(f"{r['short']}缺一览/对勘表行")
    for pat in (r"^## 一、[二三四五六七八九十]+术一览$",
                r"^## 二、[二三四五六七八九十]+术盘图$",
                r"^## 三、同题合读",
                r"^## 四、同题对勘与分歧裁定$",
                r"^## 五、时机与宜忌",
                r"^## 六、结论总结$",
                r"^## 七、风险边界",
                r"^### 4\.1 对勘总表$", r"^### 4\.2 维度信号对照$",
                r"^### 4\.3 分歧归因与裁定$", r"^### 4\.4 为什么不是信号冲突$",
                r"^### 4\.5 融合三态",
                r"^### 5\.4 白话总结$", r"^### 5\.5 今日可行的一小步$"):
        if not re.search(pat, md_text, flags=re.M):
            fails.append("缺章节/小节：%s" % pat)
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
    # 单术骨架会追加「术语小抄 / 原文依据 / 应期 / 结论总结 / 免责声明」等重复章：
    # 合参底稿这五处已有对应章，渲染后统一剥掉（md 与 html 同步），只留七章骨架。
    with open(md_p, encoding="utf-8") as f:
        emitted_md = f.read()
    cleaned_md = strip_auto_sections_md(emitted_md, len(reports))
    if cleaned_md != emitted_md:
        with open(md_p, "w", encoding="utf-8", newline="\n") as f:
            f.write(cleaned_md)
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
