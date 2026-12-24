# -*- coding: utf-8 -*-
"""结构化互参事实（cross-facts-v1）：单术报告 / 底稿 → 多术互参可消费的信号层。

为什么要有这一层
----------------
多术互参如果只从渲染后的 HTML 里正则抓「评级 / 一句话 / 趋避」，既脆又浅：
没有方向等级带、没有节奏三段、没有可对齐的宜忌与时机。
本模块把每份单术报告抽成统一结构（同时写进单术报告 HTML 的
`<meta name="yaohu-cross-facts" content="...">`），合并报告优先读它，HTML 文本抽取只作兜底：

  {
    "schema": "cross-facts-v1",
    "art": "梅花易数", "question": "...", "moment": "...",
    "one_line": "...", "grade": "中下", "score": "51", "confidence": "中",
    "sign": "中", "band": "偏弱",
    "basis": "...",
    "dimensions": {
      "rhythm": [{"phase": "开头", "label": "姤", "tone": "中"}, ...],
      "yiji": {"宜": ["..."], "忌": ["..."]},
      "timing": "...",
      "risk": "..."
    },
    "step": "...",
    "pan_essence": [["体用", "..."], ...]
  }
"""
from __future__ import annotations

import re

GRADE_RE = r"(?:上上|上吉|中上|中平|中下|下平|下下)"

# 七级评级 → 三档方向 / 等级带
_GRADE_SIGN = {"上上": "吉", "上吉": "吉", "中上": "吉", "中平": "中", "中下": "中",
               "下平": "凶", "下下": "凶"}
_GRADE_BAND = {"上上": "强", "上吉": "强", "中上": "偏强", "中平": "中平", "中下": "偏弱",
               "下平": "弱", "下下": "凶"}

_SIX_PALACES = {"大安": "吉", "速喜": "吉", "小吉": "吉",
                "留连": "凶", "赤口": "凶", "空亡": "凶"}
_GUA_NEG = ("讼", "否", "剥", "困", "蹇", "明夷", "坎", "屯", "蒙")
_GUA_POS = ("乾", "泰", "谦", "益", "升", "复", "大有", "同人", "丰", "比", "咸", "恒", "晋")

_BRAND_RE = re.compile(r"(?:涂青玉|观象知机|一爻知几|爻狐涂知|个人命理典藏册).*$")
_LAYER_RE = re.compile(r"`?\[(?:代码|映照|原文推演|逻辑|规则推演)\]`?\s*")


def _clean(s):
    return _LAYER_RE.sub("", str(s or "")).strip()


def trim_brand(text, limit=180):
    s = str(text or "")
    s = _BRAND_RE.sub("", s).strip(" ·｜|，,。；;")
    return s[:limit]


def grade_sign(grade):
    return _GRADE_SIGN.get(str(grade or ""), "中")


def grade_band(grade):
    return _GRADE_BAND.get(str(grade or ""), "中平")


def normalize_question(q):
    s = re.sub(r"[\s，,。.？?！!、；;：:（）()\"'“”‘’]", "", str(q or ""))
    return s


def _lines(text):
    return [re.sub(r"[ \t\u3000]+", " ", x).strip() for x in (text or "").split("\n")
            if x.strip()]


def _after_label(lines, labels, max_join=2):
    for i, ln in enumerate(lines):
        bare = re.sub(r"[#*>\s]", "", ln)
        for lab in labels:
            m = re.match(r"^" + re.escape(lab) + r"[：:]\s*(.+)$", ln.strip())
            if m:
                return m.group(1).strip()
            if bare == lab or bare == lab + "：":
                buf = []
                for x in lines[i + 1:i + 1 + max_join]:
                    if x.startswith("#") or x.endswith("：") or x.endswith(":"):
                        break
                    buf.append(x)
                if buf:
                    return " ".join(buf).strip()
    return ""


def _section_lines(lines, keywords, stop_at_h2=True):
    out, on, lv = [], False, 0
    for ln in lines:
        m = re.match(r"^(#{1,4})\s*(.+)$", ln)
        if m:
            if on:
                if stop_at_h2 and len(m.group(1)) <= lv:
                    break
                out.append(ln)
                continue
            title = re.sub(r"^[\d.、①-⑩\s]+", "", m.group(2))
            if any(k in title for k in keywords):
                on, lv = True, len(m.group(1))
            continue
        if on:
            out.append(ln)
    return out


def _gua_tone(name):
    g = str(name or "").strip()
    if not g:
        return ""
    if any(x in g for x in _GUA_NEG):
        return "凶"
    if any(x in g for x in _GUA_POS):
        return "吉"
    return "中"


def _extract_rhythm(text, lines, art, essence):
    """节奏三段：小六壬月/日/时、梅花本/互/变；其余术未给三段则留空。"""
    out = []
    head = essence_map(essence)
    if art == "小六壬":
        labels = [("开头", "月宫"), ("中段", "日宫"), ("收尾", "时宫")]
        for phase, key in labels:
            lab = ""
            m = re.search(key + r"[^\n]{0,6}?(大安|留连|速喜|赤口|小吉|空亡)", text or "")
            if m:
                lab = m.group(1)
            elif key in head:
                v = head[key]
                p = next((p for p in _SIX_PALACES if p in v), "")
                lab = p or trim_brand(v, 18)
            tone = _SIX_PALACES.get(lab, "")
            if not tone and lab:
                tone = "" if "…" in lab else "中"
            if lab:
                out.append({"phase": phase, "label": lab, "tone": tone})
    elif art in ("梅花易数", "梅花"):
        names = {}
        _stop = ("本卦", "互卦", "变卦", "错卦", "综卦", "复卦", "乾上", "巽下", "坤上", "离下",
                 "上卦", "下卦", "卦盘", "五卦")
        for key in ("本卦", "互卦", "变卦"):
            if key in head:
                names[key] = trim_brand(head[key], 12)
                continue
            m = re.search(key + r"[\s：:|｜]{1,4}([\u4e00-\u9fa5]{1,4})", text or "")
            if m:
                cand = re.sub(r"(?:[乾坤震巽坎离艮兑][上下])+$", "", m.group(1))
                if cand and cand not in _stop:
                    names[key] = cand
        for phase, key in (("开头", "本卦"), ("中段", "互卦"), ("收尾", "变卦")):
            lab = names.get(key, "")
            if lab:
                out.append({"phase": phase, "label": lab, "tone": _gua_tone(lab)})
    return out


def essence_map(essence):
    out = {}
    for item in essence or []:
        try:
            k, v = item[0], item[1]
        except Exception:
            if isinstance(item, dict):
                k, v = item.get("label", ""), item.get("value", "")
            else:
                continue
        if k:
            out[str(k).strip()] = str(v)
    return out


_MD_TABLE_SEP = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$")
_MD_TABLE_HEAD = ("优先", "动作", "为什么", "序号", "条目", "依据", "说明", "优先级", "项")


def _md_table_item(ln):
    """markdown 表格行 → 一条宜忌（表头/分隔行丢弃；首列序号丢弃；「动作：依据」）。"""
    s = str(ln or "").strip()
    if not s.startswith("|"):
        return ""
    compact = re.sub(r"\s+", "", s)
    if _MD_TABLE_SEP.match(compact):
        return ""
    cells = [re.sub(r"\*\*|`", "", c).strip() for c in s.strip("|").split("|")]
    cells = [c for c in cells if c]
    if not cells:
        return ""
    if any(h in cells[0] for h in _MD_TABLE_HEAD):
        return ""
    if len(cells) >= 2 and re.fullmatch(r"[0-9一二三四五六七八九十①-⑳.、]+", cells[0]):
        cells = cells[1:]
    if not cells:
        return ""
    head = cells[0].strip(" ：:，,。")
    basis = cells[-1].strip(" ：:，,。") if len(cells) >= 2 else ""
    if basis and basis != head:
        return (_clean(head) + " —— " + _clean(basis))[:120]
    return _clean(head)[:110]


def clean_yiji_item(x):
    """宜忌条目清洗：markdown 表格行转文字、去 ** 粗体与内部层标签；非法行返回空串。"""
    s = str(x or "").strip()
    if not s:
        return ""
    if s.startswith("|"):
        return _md_table_item(s)
    return _clean(re.sub(r"\*\*", "", s))


def _extract_yiji(lines):
    quji, bixiong = [], []
    act_lines = _section_lines(lines, ["趋吉避凶", "行动建议"])
    bucket = None
    for ln in act_lines:
        is_head = ln.startswith("#")
        plain_ln = re.sub(r"^#{1,4}\s*", "", ln).strip()
        if "白话总结" in plain_ln or "一小步" in plain_ln:
            bucket = None
            continue
        if "趋吉" in plain_ln and (is_head or "图版" in plain_ln or len(plain_ln) < 30):
            bucket = quji
            continue
        if "避凶" in plain_ln and (is_head or "红线" in plain_ln or len(plain_ln) < 30):
            bucket = bixiong
            continue
        if bucket is None:
            continue
        if plain_ln.startswith("|"):
            # 底稿里的宜忌常写成 markdown 表：按单元格转成「动作：依据」，不把表格语法当条目
            item = _md_table_item(plain_ln)
            if len(item) >= 4 and item not in bucket:
                bucket.append(item[:110])
                if len(bucket) >= 6:
                    bucket = None
            continue
        if plain_ln.startswith(("说明：", "说明:")):
            if bucket:
                tail = re.sub(r"^说明[：:]\s*", "", plain_ln).strip()
                if tail and tail not in bucket[-1]:
                    bucket[-1] = (bucket[-1] + "：" + tail)[:110]
            continue
        if ("——" in plain_ln or " · " in plain_ln or "逐条" in plain_ln
                or plain_ln.startswith(("据", "避避凶", "趋趋吉"))):
            continue
        t = re.sub(r"^(?:[-*•]|\d{1,2}(?=[\u4e00-\u9fa5])|\d{1,2}[.、]|[①-⑳])\s*",
                   "", plain_ln).strip(" 、，,；;")
        t = re.sub(r"\*\*", "", t)
        if len(t) >= 4 and t not in bucket:
            bucket.append(t[:90])
            if len(bucket) >= 4:
                bucket = None
    return quji, bixiong


LIFETIME_ARTS = ("八字", "紫微斗数", "七政四余")
NO_PAN_ARTS = ("测字", "相术", "天文占", "其他")


def _extract_quotes(lines):
    """原文依据摘录（书名 + 引文），最多 2 条。

    规则：
      - 每个小节/每条牌记只取「主引文」（标题或《书名》后的第一条），
        「逐句白话」下的拆句小引不再当成第二张牌；
      - 引文允许嵌套「」，取最外层一对（避免从「大安」截断成半句）；
      - 优先取带 `### N.N《书名》` 标题的小节（成稿原文解读），不足再回落到汇总块。
    """
    sec = _section_lines(lines, ["原文依据", "原文 + 原文解读", "原文解读", "原文"])
    head_q, other_q = [], []
    book = ""
    fresh = False
    for ln in sec:
        if ln.startswith("#"):
            m = re.search(r"《([^》]{1,24})》", ln)
            if m:
                book = m.group(1)
            elif "易林" in ln:
                book = "焦氏易林"
            fresh = True
            continue
        mb = re.match(r"^《([^》]{1,24})》", ln.strip())
        if mb:
            book = mb.group(1)
            fresh = True
            continue
        if re.match(r"^逐句白话|^白话[：:]?$", ln.strip()):
            fresh = False
            continue
        m = re.search(r"[「“](.{8,300})[」”]", ln)
        if not m:
            continue
        if not fresh:
            continue
        fresh = False
        q = _clean(m.group(1))
        if len(q) < 8:
            continue
        rec = {"book": book or "典籍", "quote": q}
        bucket = head_q if book else other_q
        if rec not in bucket:
            bucket.append(rec)
    out = (head_q + other_q)[:2]
    return out


def _extract_special(art, lines, text, essence=None):
    """专项字段：命理三术前事/大运、投资占验五档摘要、无盘术说明。"""
    extra = {"lifetime": {}, "windows": "", "no_pan_note": ""}
    if art in LIFETIME_ARTS:
        dy = []
        for ln in lines:
            if ln.startswith("#"):
                continue
            if "大运" in ln or "大限" in ln or "流年" in ln:
                t = _clean(ln)
                if 6 <= len(t) <= 90 and t not in dy:
                    dy.append(t)
            if len(dy) >= 2:
                break
        rq = ""
        for ln in lines:
            if ln.startswith("#"):
                continue
            if "前事" in ln or "反推" in ln:
                rq = _clean(ln)[:90]
                break
        extra["lifetime"] = {"dayun": "；".join(dy), "retro": rq}
    if art == "投资占验":
        rows = []
        if essence:
            for item in essence[:5]:
                try:
                    k, v = item[0], item[1]
                except Exception:
                    continue
                if k and v:
                    rows.append(f"{k}：{_clean(v)[:30]}")
        if not rows:
            for ln in lines:
                if re.search(r"(?:3日|5日|10日|1月|3月)", ln) and re.search(r"偏涨|偏跌|震荡", ln):
                    t = _clean(ln)
                    if t and not re.search(r"留作|校验|另一说|若在|若 ", t) and t not in rows:
                        rows.append(t[:70])
                if len(rows) >= 5:
                    break
        extra["windows"] = "；".join(rows)
    if art in NO_PAN_ARTS:
        cand = [x for x in _section_lines(lines, ["起法/依据", "起法", "盘面事实"])
                if not x.startswith("#") and len(x) >= 8]
        extra["no_pan_note"] = _clean(" ".join(cand[:2]))[:160]
    return extra


def build_facts(art, text, question="", moment="", essence=None, source="md"):
    """从一份单术报告文本抽取 cross-facts-v1（找不到的字段留空，不编造）。"""
    text = str(text or "")
    lines = _lines(text)

    question = str(question or "").strip()
    if not question:
        for ln in lines[:60]:
            m = re.search(r"问事[：:\s]+(.+)$", ln)
            if m and not m.group(1).strip().startswith(("|", "-")):
                question = m.group(1).strip(" ：:|")
                break
        if not question:
            for ln in lines[:60]:
                if ln.startswith("|") and "问事" in ln:
                    cells = [c.strip() for c in ln.strip("|").split("|")]
                    if len(cells) >= 2 and cells[-1] and cells[-1] != "问事":
                        question = cells[-1]
                        break

    moment = str(moment or "").strip()
    if not moment:
        for ln in lines[:60]:
            m = re.search(r"(?:占期|占时|起盘时刻)[：:\s]*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", ln)
            if m:
                moment = m.group(1)
                break
        if not moment:
            m = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", text)
            if m:
                moment = m.group(1)

    one_line = ""
    for ln in lines[:80]:
        if ln.startswith("|") and ("综合结论" in ln or "一句话" in ln):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if len(cells) >= 2 and cells[-1]:
                one_line = cells[-1]
                break
        m = re.match(r"^(?:一句话(?:定性与总断|定性|总断|结论)?)[：:\s]+(.+)$", ln.strip())
        if m:
            one_line = m.group(1).strip()
            break
    if not one_line:
        one_line = _after_label(lines[:120], ["一句话结论", "一句话定性", "一句话总断", "一句话"])
    one_line = trim_brand(re.sub(r"^[「“\"]|[」”\"]$", "", (one_line or "").strip()))

    grade, score = "", ""
    _G2 = (r"(?:上上|上吉|中上|中平偏下|中平偏上|中平偏弱|中平偏强|中平偏吉|中平偏凶|"
           r"中平|中下|下平|下下|偏上|偏下)")
    # 1) 标准七级评级（优先行内紧跟数字的写法）
    for ln in lines:
        if "七级评级" in ln:
            m = re.search(r"七级评级[：:]?[^\n]{0,12}?[「“]?(" + _G2 + ")", ln)
            if m:
                grade = m.group(1)
                ms = re.search(r"(\d{1,3})\s*/\s*100", ln)
                if ms:
                    score = ms.group(1)
                break
    # 2) 各行变体：太乙主方 / 合婚六阶品第 / 投资占验「评级 中平·中」/ 天文占「综合评级：中平偏下」
    if not grade:
        for pat in (
            r"主方\s*[「“]?(" + _G2 + ")",
            r"(?:品第|落档)[：:\s]*[「“]?(" + _G2 + r")[」”]?",
            r"评级[：:\s·]*[「“]?(" + _G2 + r")",
            r"综合评级[：:\s]*[「“]?(" + _G2 + r")",
            r"\d{1,3}\s*/\s*100\s*[（(]?(" + _G2 + r")",
            r"落[「“]?(" + _G2 + r")[」”]?档?",
        ):
            m = re.search(pat, text)
            if m:
                grade = m.group(1)
                break
    if grade in ("中平偏下", "中平偏弱", "偏下", "中平偏凶"):
        grade = "中下"
    elif grade in ("中平偏上", "中平偏强", "偏上"):
        grade = "中上"
    elif grade == "中平偏吉":
        grade = "中平"
    if grade not in ("上上", "上吉", "中上", "中平", "中下", "下平", "下下"):
        grade = ""
    if not score:
        for ln in lines:
            if "评级" in ln or "综合" in ln or "评分" in ln or "分" in ln:
                m = re.search(r"(\d{1,3})\s*/\s*100", ln)
                if m:
                    score = m.group(1)
                    break
    if not score:
        m = re.search(r"(\d{1,3})\s*/\s*100", text)
        if m:
            score = m.group(1)

    conf = ""
    for i, ln in enumerate(lines[:80]):
        m = re.match(r"^置信度?[：:\s]*[🟢🟡🔴]?\s*([高中低])", ln)
        if m:
            conf = m.group(1)
            break
        if re.sub(r"[#*>\s]", "", ln) == "置信" and i + 1 < len(lines):
            nxt = re.sub(r"[#*>\s]", "", lines[i + 1])
            if nxt in ("高", "中", "低"):
                conf = nxt
                break
    conf = conf or "中"

    basis = ""
    for ln in _section_lines(lines, ["一眼摘要", "结论摘要"]):
        m = re.search(r"依据[：:]\s*(.+)$", ln)
        if m:
            basis = m.group(1).strip()
            break
    if not basis:
        for ln in lines[:80]:
            if "盘眼" in ln and "先抓住本术最关键" not in ln:
                basis = re.sub(r"^\**盘眼\**[:：]?\s*", "", ln).strip()
                break
    if not basis or "先抓住本术最关键" in basis:
        basis = ""
    basis = trim_brand(basis)

    yingqi = ""
    cand = [x for x in _section_lines(lines, ["应期", "时间节奏"])
            if not x.startswith("#") and len(x) >= 8
            and "——" not in x and " · " not in x and "逐条" not in x
            and not re.match(r"^0?\d+[.、]?\s*$", x)]
    yingqi = " ".join(cand[:2])[:180]

    quji, bixiong = _extract_yiji(lines)
    act_lines = _section_lines(lines, ["趋吉避凶", "行动建议"])
    step = ""
    for idx, ln in enumerate(act_lines):
        plain_ln = re.sub(r"^#{1,4}\s*", "", ln).strip()
        if "一小步" in plain_ln:
            rest = plain_ln.split("一小步", 1)[1].strip("：: ")
            if len(rest) >= 6:
                step = rest
            else:
                nxt = next((re.sub(r"^#{1,4}\s*", "", x).strip()
                            for x in act_lines[idx + 1:]
                            if len(re.sub(r"^#{1,4}\s*", "", x).strip()) >= 6), "")
                step = re.sub(r"^(?:[-*•]|\d{1,2}[.、]|[①-⑳])\s*", "", nxt).strip()
            break
    if not step:
        m = re.search(r"一小步[：:]\s*(.+)", text)
        if m:
            step = m.group(1).strip()
    step = trim_brand(step, 160)

    risk = ""
    cand = [x for x in _section_lines(lines, ["风险边界", "边界（不得往哪推断）", "边界"])
            if not x.startswith("#") and len(x) >= 10]
    risk = " ".join(cand[:2])[:220]

    rhythm = _extract_rhythm(text, lines, art, essence)
    one_line = _clean(one_line)
    basis = _clean(basis)
    yingqi = _clean(yingqi)
    step = _clean(step)
    risk = _clean(risk)
    quji = [clean_yiji_item(x) for x in quji]
    bixiong = [clean_yiji_item(x) for x in bixiong]
    quji = [x for x in quji if x]
    bixiong = [x for x in bixiong if x]
    for x in rhythm:
        x["label"] = _clean(x.get("label", ""))
    quotes = _extract_quotes(lines)
    special = _extract_special(art, lines, text, essence=essence)
    return {
        "schema": "cross-facts-v1",
        "art": art,
        "question": question,
        "moment": moment,
        "one_line": one_line or "（原报告未给出单句结论，详见原分册）",
        "grade": grade,
        "score": score,
        "confidence": conf,
        "sign": grade_sign(grade) if grade else "中",
        "band": grade_band(grade) if grade else "中平",
        "basis": basis,
        "dimensions": {
            "rhythm": rhythm,
            "yiji": {"宜": quji, "忌": bixiong},
            "timing": yingqi or "以本术分册所列应期刻度为准。",
            "risk": risk or "本术只就其盘面能断的范围作答，不推断具体金额、人名、精确事件与承诺日期。",
        },
        "step": step or "把本报告综合结论里最要紧的一条写下来，明日按此执行并观察是否兑现。",
        "quotes": quotes,
        "lifetime": special.get("lifetime") or {},
        "windows": special.get("windows") or "",
        "no_pan_note": special.get("no_pan_note") or "",
        "source": source,
    }
