# -*- coding: utf-8 -*-
"""紫微斗数专属图鉴扩展（v1.16 视觉层）：十二宫杂曜谱 zw-zashi + 四组十二神谱 zw-shier。

与既有 1.2「十二宫全量表」合为一处：紧接 `.zw-palaces`（十二宫图鉴）之后，
按同一十二宫顺序（命 → 兄 → 夫 → 子 → 财 → 疾 → 迁 → 友 → 官 → 田 → 福 → 父）
排布；杂曜逐宫成格、四组十二神改为 12 行 × 4 组对照表，不再把 12 列挤成窄条。
数据取自报告 F 表十二宫卡的「杂曜…」「长生X·博士X·岁前X·将前X」，不编造盘面值；
旧报告无杂曜/十二神字段时不生成（零副作用）。
"""
import re

from ._common import cards_of, esc, soup_of, txt

CSS_V2 = r"""
/* ===== v1.16 紫微专属：十二宫杂曜谱（zw-zashi）+ 四组十二神谱（zw-shier）—— 1.2 十二宫全量表之后 ===== */
body .zw-zashi,body .zw-shier{margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .zw-zashi .zw-zs-cap,body .zw-shier .zw-se-cap{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;padding:2.2mm 4mm 1.6mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .zw-zashi .zw-zs-cap b,body .zw-shier .zw-se-cap b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .zw-zashi .zw-zs-cap b::before,body .zw-shier .zw-se-cap b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .zw-zashi .zw-zs-cap span,body .zw-shier .zw-se-cap span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}
body .zw-zashi .zw-zs-grid{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .zw-zashi .zw-zs-cell{display:flex!important;flex-direction:column!important;min-width:0!important;padding:2.6mm 3mm 2.4mm!important;background:#fff!important}
body .zw-zashi .zw-zs-cell.mark{background:#FDF8F3!important;box-shadow:inset 0 1.8pt 0 var(--fox-deep)!important}
body .zw-zashi .zw-zs-cell>header{display:flex!important;align-items:baseline!important;gap:1.4mm!important;padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .zw-zashi .zw-zs-idx{font-family:var(--num)!important;font-size:6.2pt!important;font-weight:600!important;color:var(--faint)!important;letter-spacing:.04em!important;line-height:1.2!important}
body .zw-zashi .zw-zs-cell>header b{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;line-height:1.4!important;color:var(--ink)!important}
body .zw-zashi .zw-zs-flag{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;line-height:1.5!important;color:#fff!important;background:var(--fox-deep)!important;padding:0 1mm!important}
body .zw-zashi .zw-zs-count{margin-left:auto!important;font-family:var(--num)!important;font-size:6.8pt!important;font-weight:700!important;color:var(--muted)!important;line-height:1.2!important}
body .zw-zashi .zw-zs-tags{display:flex!important;flex-wrap:wrap!important;gap:1mm!important;padding-top:1.8mm!important}
body .zw-zashi .zw-zs-tags span{font-family:var(--serif)!important;font-size:8pt!important;font-weight:600!important;line-height:1.5!important;color:var(--ink2)!important;border:.5pt solid var(--line2)!important;padding:.1mm 1.2mm!important;white-space:nowrap!important}
body .zw-zashi .zw-zs-tags span.none{border:0!important;color:var(--faint)!important;padding:0!important}
body .zw-shier .zw-se-wrap{overflow-x:auto!important}
body .zw-shier .zw-se-grid{display:flex!important;flex-direction:column!important;gap:1px!important;background:var(--line)!important}
body .zw-shier .zw-se-row{display:grid!important;grid-template-columns:28mm repeat(4,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .zw-shier .zw-se-h{display:flex!important;align-items:center!important;justify-content:center!important;padding:2mm 1.4mm!important;background:#F6F3EC!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.4!important;white-space:nowrap!important}
body .zw-shier .zw-se-head .zw-se-h:first-child{justify-content:flex-start!important;padding-left:3.4mm!important}
body .zw-shier .zw-se-k{display:flex!important;align-items:baseline!important;gap:1.2mm!important;padding:2.2mm 3.4mm!important;background:#FCFBF8!important}
body .zw-shier .zw-se-k b{font-family:var(--serif)!important;font-size:9.2pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.4!important}
body .zw-shier .zw-se-k em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;line-height:1.5!important;color:#fff!important;background:var(--fox-deep)!important;padding:0 1mm!important}
body .zw-shier .zw-se-v{display:flex!important;align-items:center!important;justify-content:center!important;padding:2.2mm 1.4mm!important;background:#fff!important;font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:600!important;color:var(--ink2)!important;line-height:1.4!important;white-space:nowrap!important}
body .zw-shier .zw-se-row.mark .zw-se-k{background:#FDF8F3!important;box-shadow:inset 2.2pt 0 0 var(--fox-deep)!important}
body .zw-shier .zw-se-row.mark .zw-se-v{background:#FEFCF9!important;color:var(--ink)!important}
@media (max-width:760px){
 body .zw-zashi .zw-zs-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 body .zw-shier .zw-se-row{grid-template-columns:22mm repeat(4,minmax(0,1fr))!important}
 body .zw-shier .zw-se-k{padding:2mm 2mm!important}
 body .zw-shier .zw-se-v{font-size:8pt!important;padding:2mm 1mm!important}
}
"""

CSS_V2 = CSS_V2 + r"""
/* ===== 紫微流年读法谱（zw-yread）：8.3「XXXX 年具体怎么读」→ 读法图版 ===== */
body .zw-yread{margin:3mm 0 5.6mm!important;border:.5pt solid var(--line2)!important;border-top:1pt solid var(--ink)!important;border-bottom:1pt solid var(--ink)!important;background:#fff!important;overflow:hidden!important}
body .zw-yread .zw-yread-head{display:grid!important;grid-template-columns:8.4mm minmax(0,1fr) auto!important;gap:1.4mm 3mm!important;align-items:center!important;padding:3.2mm 4mm 3mm!important;background:#FCFBF8!important;border-bottom:.5pt solid var(--line)!important}
body .zw-yread .zrd-seal{align-self:center!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:8.4mm!important;height:8.4mm!important;background:var(--ink)!important;color:#fff!important;font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;line-height:1!important}
body .zw-yread .zrd-tt{display:flex!important;flex-direction:column!important;gap:.4mm!important;min-width:0!important}
body .zw-yread .zrd-tt em{font-style:normal!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;letter-spacing:.2em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .zw-yread .zrd-tt b{font-family:var(--serif)!important;font-size:13.2pt!important;font-weight:800!important;letter-spacing:.04em!important;color:var(--ink)!important;line-height:1.35!important}
body .zw-yread .zrd-yr{display:flex!important;align-items:baseline!important;gap:1.4mm!important}
body .zw-yread .zrd-yr b{font-family:var(--serif)!important;font-size:21pt!important;font-weight:800!important;line-height:1!important;color:var(--fox-deep)!important;letter-spacing:.01em!important}
body .zw-yread .zrd-yr span{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:700!important;color:var(--muted)!important;letter-spacing:.08em!important}
body .zw-yread .zrd-chips{grid-column:2/4!important;display:flex!important;flex-wrap:wrap!important;gap:1.2mm 1.8mm!important}
body .zw-yread .zrd-chips span{display:inline-flex!important;align-items:center!important;padding:.3mm 1.8mm!important;border:.5pt solid var(--line2)!important;background:#fff!important;font-family:var(--sans)!important;font-size:6.4pt!important;line-height:1.7!important;color:var(--muted)!important;letter-spacing:.03em!important}
body .zw-yread .zrd-layers{display:flex!important;background:var(--line)!important;gap:1px!important;border-bottom:.5pt solid var(--line)!important}
body .zw-yread .zrd-layer{flex:1 1 0!important;min-width:0!important;display:flex!important;flex-direction:column!important;gap:1.6mm!important;padding:3.2mm 3.8mm 3.4mm!important;background:#fff!important}
body .zw-yread .zrd-layer>header{display:flex!important;align-items:flex-start!important;gap:2.2mm!important}
body .zw-yread .zrd-ltag{flex:0 0 auto!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:5.4mm!important;height:5.4mm!important;border:.6pt solid var(--fox-deep)!important;background:#fff!important;color:var(--fox-deep)!important;font-family:var(--serif)!important;font-size:8pt!important;font-weight:700!important;line-height:1!important}
body .zw-yread .zrd-layer>header b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.58!important}
body .zw-yread .zrd-lsub{margin:0!important;padding-left:7.6mm!important;font-size:8.2pt!important;line-height:1.82!important;color:var(--ink2)!important}
body .zw-yread .zrd-lsub b{color:var(--ink)!important;font-weight:700!important}
body .zw-yread .zrd-heat{padding:3.4mm 4mm 3.6mm!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
body .zw-yread .zrd-sec-h{display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:3mm!important;margin-bottom:2.6mm!important}
body .zw-yread .zrd-sec-h b{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;letter-spacing:.1em!important;color:var(--ink)!important;line-height:1.4!important}
body .zw-yread .zrd-sec-h b::before{content:""!important;flex:0 0 auto!important;width:1.6mm!important;height:1.6mm!important;background:var(--fox)!important}
body .zw-yread .zrd-sec-h span{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;letter-spacing:.06em!important;color:var(--faint)!important;line-height:1.5!important;text-align:right!important}
body .zw-yread .zrd-bars{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1.8mm 6mm!important}
body .zw-yread .zrd-bars.one{grid-template-columns:minmax(0,1fr)!important}
body .zw-yread .zrd-brow{display:grid!important;grid-template-columns:17mm minmax(0,1fr) 8.4mm 11mm!important;gap:0 2mm!important;align-items:center!important}
body .zw-yread .zrd-bname{font-family:var(--serif)!important;font-size:8.6pt!important;font-weight:700!important;color:var(--ink2)!important;line-height:1.4!important;white-space:nowrap!important}
body .zw-yread .zrd-btrack{display:block!important;height:2.4mm!important;background:#F0ECE4!important;overflow:hidden!important}
body .zw-yread .zrd-btrack i{display:block!important;height:100%!important;background:#B8B2A6!important}
body .zw-yread .zrd-brow.sev-4 .zrd-btrack i{background:var(--cinnabar)!important}
body .zw-yread .zrd-brow.sev-3 .zrd-btrack i{background:var(--fox-deep)!important}
body .zw-yread .zrd-brow.sev-2 .zrd-btrack i{background:#8A7436!important}
body .zw-yread .zrd-bval{font-family:var(--num)!important;font-size:8.4pt!important;font-weight:700!important;color:var(--ink)!important;text-align:right!important;line-height:1.4!important}
body .zw-yread .zrd-btag{font-style:normal!important;font-family:var(--sans)!important;font-size:5.6pt!important;font-weight:800!important;letter-spacing:.08em!important;color:var(--muted)!important;line-height:1.6!important;text-align:center!important;padding:0!important}
body .zw-yread .zrd-brow.hot .zrd-bname{color:var(--cinnabar)!important}
body .zw-yread .zrd-brow.hot .zrd-bval{color:var(--cinnabar)!important}
body .zw-yread .zrd-brow.hot .zrd-btag{color:#fff!important;background:var(--cinnabar)!important;padding:.2mm 0!important}
body .zw-yread .zrd-notes{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1px!important;background:var(--line)!important}
body .zw-yread .zrd-note{--tc:var(--fox-deep);display:flex!important;flex-direction:column!important;gap:1.6mm!important;min-width:0!important;padding:3mm 4mm 3.4mm!important;background:#fff!important;box-shadow:inset 0 1.6pt 0 var(--tc)!important}
body .zw-yread .zrd-note.judge{--tc:var(--cinnabar)!important}
body .zw-yread .zrd-note.good{--tc:var(--jade-deep)!important}
body .zw-yread .zrd-note.action{--tc:var(--fox-deep)!important}
body .zw-yread .zrd-note.next{--tc:#2F5F9E!important}
body .zw-yread .zrd-note.actnext{--tc:#7A4E6B!important}
body .zw-yread .zrd-note.data{--tc:#8A8578!important}
body .zw-yread .zrd-note:last-child:nth-child(odd){grid-column:1/-1!important}
body .zw-yread .zrd-note>header{display:flex!important;align-items:center!important;gap:2mm!important;padding-bottom:1.4mm!important;border-bottom:.5pt solid var(--line)!important}
body .zw-yread .zrd-nie{flex:0 0 auto!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:5.4mm!important;height:5.4mm!important;background:var(--tc)!important;color:#fff!important;font-family:var(--serif)!important;font-size:7.6pt!important;font-weight:700!important;line-height:1!important}
body .zw-yread .zrd-note>header b{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;letter-spacing:.08em!important;color:var(--ink)!important;line-height:1.4!important}
body .zw-yread .zrd-ntext{display:flex!important;flex-direction:column!important;gap:1mm!important}
body .zw-yread .zrd-ntext p{margin:0!important;font-size:8.2pt!important;line-height:1.88!important;color:var(--ink2)!important;text-align:justify!important;text-justify:inter-ideograph!important}
body .zw-yread .zrd-ntext p b{color:var(--ink)!important;font-weight:700!important}
body .zw-yread .zrd-note.judge .zrd-ntext p{font-family:var(--serif)!important;font-size:9.4pt!important;font-weight:600!important;line-height:1.9!important;color:var(--ink)!important}
@media (max-width:760px){
 body .zw-yread .zrd-layers{flex-direction:column!important}
 body .zw-yread .zrd-bars{grid-template-columns:minmax(0,1fr)!important}
 body .zw-yread .zrd-notes{grid-template-columns:minmax(0,1fr)!important}
 body .zw-yread .zrd-note:last-child:nth-child(odd){grid-column:auto!important}
}
"""

# ---- 流年读法谱（zw-yread）解析：把 8.3「XXXX 年具体怎么读」段落 → 年份/三层/压力热力谱/分类读法卡 ----
_Y_PAL_ALT = r"(?:命宫|兄弟宫?|夫妻宫?|子女宫?|财帛宫?|疾厄宫?|迁移宫?|交友宫?|官禄宫?|田宅宫?|福德宫?|父母宫?)"
_Y_HEAT_RE = re.compile(
    r"((?:" + _Y_PAL_ALT + r"(?:[/、])?)+)\s*(?:各\s*)?([0-9]+(?:\.[0-9]+)?)\s*([高中低]压)?\s*(?:[（(]\s*([^）)]{0,10})\s*[）)])?")
_Y_ORDER = ("命宫", "兄弟", "夫妻", "子女", "财帛", "疾厄", "迁移", "交友", "官禄", "田宅", "福德", "父母")
_Y_NOTE_META = {
    "judge": ("断", "一年定调"),
    "good": ("吉", "吉象 · 好消息"),
    "action": ("行", "今年的正确姿势"),
    "next": ("后", "后一年 · 前瞻"),
    "actnext": ("行", "姿势 · 前瞻"),
    "data": ("注", "读法底账"),
}


def _y_norm_pal(x):
    x = x.strip().rstrip("宫")
    return "命宫" if x == "命" else x


def _y_parse_heat(text):
    out = {}
    for m in _Y_HEAT_RE.finditer(text or ""):
        try:
            val = float(m.group(2))
        except Exception:
            continue
        if not (0.1 <= val <= 6.0):
            continue
        tier = m.group(3) or ""
        extra = m.group(4) or ""
        if not tier:
            for t in ("高压", "中压", "低压"):
                if t in extra:
                    tier = t
        for tok in re.split(r"[/、]", m.group(1)):
            tok = tok.strip()
            if not tok:
                continue
            pal = _y_norm_pal(tok)
            if pal not in _Y_ORDER:
                continue
            old = out.get(pal)
            if old is None or val > old["val"]:
                out[pal] = {"palace": pal, "val": val, "tier": tier, "extra": extra}
    return sorted(out.values(), key=lambda r: (-r["val"], _Y_ORDER.index(r["palace"])))


def _y_split_sentences(t):
    return [x.strip() for x in re.split(r"(?<=[。！？])", t or "") if x.strip()]


def _y_emph(text, bolds):
    s = str(text or "")
    phs = sorted({b for b in (bolds or []) if b and b in s}, key=len, reverse=True)
    s = esc(s)
    marks = []
    for i, ph in enumerate(phs):
        e = esc(ph)
        if e in s:
            mark = "\x00%d\x00" % i
            s = s.replace(e, mark)
            marks.append((mark, ph))
    for mark, ph in marks:
        s = s.replace(mark, "<b>%s</b>" % esc(ph))
    return s


def _zw_yearread_parse(p, soup):
    label_el = p.select_one(".p-label")
    label = txt(label_el) if label_el is not None else ""
    full = p.get_text("", strip=True)
    if label and full.startswith(label):
        full = full[len(label):].strip()
    chips = []
    m = re.match(r"^[（(]([^）)]{0,160})[）)]\s*[：:]?\s*", full)
    if m:
        chips = [x.strip() for x in re.split(r"[，,]", m.group(1)) if x.strip()]
        full = full[m.end():]
    bolds = [b.get_text("", strip=True) for b in p.find_all("b")]
    ym = re.search(r"(20\d{2})\s*年", label) or re.search(r"(20\d{2})", label) or re.search(r"(20\d{2})", full)
    if not ym:
        return None
    year = ym.group(1)
    title = label or ("%s 年具体怎么读" % year)
    gz = ""
    cur = None
    for card in soup.select(".zw-years .zwy, .zwy"):
        yy = txt(card.select_one(".zwy-y"))
        if yy == year:
            cur = card
            break
    if cur is None:
        cur = soup.select_one(".zw-years .zwy.current") or soup.select_one(".zwy.current")
    if cur is not None:
        gz = txt(cur.select_one(".zwy-gz"))
        if not chips:
            meta_el = cur.select_one(".zwy-meta")
            if meta_el is not None:
                html = re.sub(r'<div class="zwy-hua".*?</div>', "", str(meta_el), flags=re.S)
                pal_txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()
                if pal_txt:
                    pal_txt = re.sub(r"^\s*流年命宫\s*", "流年命宫 ", pal_txt)
                    chips = [pal_txt]
    if not gz:
        gzm = re.search(r"%s\s*([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])" % year, full)
        gz = gzm.group(1) if gzm else ""

    sentences = _y_split_sentences(full)
    heat_sent = next((s for s in sentences if re.search(r"压力热力|热力表|热力（", s)), "")
    heat = _y_parse_heat(heat_sent) if heat_sent else []
    if not heat:
        heat = _y_parse_heat(full)
        if len(heat) < 3:
            heat = []

    kept = []
    for s in sentences:
        if heat and s == heat_sent:
            cm = re.search(r"(压力热力(?:表)?(?:也)?(?:显示|印证)?|压力热力（[^）]*）?由高到低为|热力表(?:也)?(?:显示|印证)?)", s)
            if cm:
                before = s[:cm.start()].strip().rstrip("；;，,：:—— ")
                if len(before) > 4:
                    kept.append(before + "。")
                continue
            continue
        kept.append(s)

    layers, rest = [], []
    for s in kept:
        if (not layers) and ("——" in s) and ("三层" in s or "叠" in s or "小限" in s or "生年忌" in s):
            after = s.split("——", 1)[1]
            chunks = [x.strip() for x in after.split("；") if x.strip()]
            first = chunks[0] if chunks else ""
            if len(chunks) >= 2 and (re.search(r"生年忌|大限忌|流年忌", first)
                                     or (first.count("，") >= 2 and not re.search(r"小限|流年命宫", first))):
                items = [x.strip() for x in re.split(r"[，,](?=(?:生年|大限|流年|小限))", first) if x.strip()]
                leftover = "；".join(chunks[1:])
            else:
                items = chunks
                leftover = ""
            if 2 <= len(items) <= 4:
                for it in items:
                    mm = re.match(r"^(.*?)[，,]\s*是?「(.*?)」.*$", it)
                    if mm:
                        head, sub = mm.group(1).strip(), mm.group(2).strip()
                    elif "，" in it:
                        head, sub = [x.strip() for x in it.split("，", 1)]
                    else:
                        head, sub = it.strip(), ""
                    if "小限" in head:
                        tag = "限"
                    elif "大限" in head:
                        tag = "运"
                    elif "生年" in head:
                        tag = "生"
                    elif "流年" in head:
                        tag = "年"
                    else:
                        tag = "·"
                    layers.append({"tag": tag, "head": head, "sub": sub})
                if leftover and len(leftover.strip("；。 ")) > 3:
                    rest.append(leftover.rstrip("；") + "。")
                continue
        rest.append(s)

    groups, order = {}, []
    for s in rest:
        for clause in [x.strip() for x in s.split("；") if x.strip()]:
            c = clause.strip("；;。 ")
            if not c:
                continue
            years_in = [y for y in re.findall(r"20\d{2}", c) if y != year]
            has_next = bool(years_in) or bool(re.search(r"明年|后一年|下一年", c))
            has_action = bool(re.search(r"正确姿势|姿势|守规则|收尾|别硬顶|做干净|收干净|别碰|把合同|把睡眠|把身体|铺路|别把", c))
            has_good = bool(re.search(r"好消息|化禄|化科|化权|禄科|贵人|喘息|缓过来|机会|压得住", c))
            if re.search(r"本年压力最重|所以\s*20\d{2}\s*不是|耗神年|不是「灾年」|要防|化忌入命|把火气", c):
                g = "judge"
            elif has_next and (re.match(r"^(?:因为\s*)?(?:20\d{2}|明年)", c) or not has_action):
                g = "next"
            elif has_action and has_next:
                g = "actnext"
            elif has_action:
                g = "action"
            elif has_good:
                g = "good"
            else:
                g = "data"
            if g not in groups:
                groups[g] = []
                order.append(g)
            groups[g].append(c)
    return {"year": year, "gz": gz, "title": title, "chips": chips, "heat": heat,
            "layers": layers, "groups": groups, "order": order, "bolds": bolds}


def _zw_yearread(soup):
    if soup.select_one(".zw-yread"):
        return
    target = None
    for p in soup.select("p.source-p.point, p.source-p, p.lead-p"):
        lab = p.select_one(".p-label")
        t = txt(lab) if lab is not None else p.get_text(" ", strip=True)[:40]
        if re.search(r"20\d{2}\s*年具体怎么读", t):
            target = p
            break
    if target is None:
        return
    d = _zw_yearread_parse(target, soup)
    if d is None:
        return
    emph = lambda x: _y_emph(x, d["bolds"])
    chips_html = "".join(f"<span>{esc(c)}</span>" for c in d["chips"])
    head = (
        '<header class="zw-yread-head"><span class="zrd-seal">读</span>'
        f'<div class="zrd-tt"><em>流年读法</em><b>{esc(d["title"])}</b></div>'
        f'<div class="zrd-yr"><b>{esc(d["year"])}</b><span>{esc(d["gz"])}</span></div>'
        + (f'<div class="zrd-chips">{chips_html}</div>' if chips_html else "")
        + '</header>')
    parts = [head]
    # 三层 / 叠读
    if d["layers"]:
        cards = []
        for it in d["layers"]:
            sub = (f'<p class="zrd-lsub">{emph(it["sub"])}</p>' if it["sub"] else "")
            cards.append(
                f'<article class="zrd-layer"><header><span class="zrd-ltag">{esc(it["tag"])}</span>'
                f'<b>{emph(it["head"])}</b></header>{sub}</article>')
        parts.append(f'<div class="zrd-layers">{"".join(cards)}</div>')
    # 压力热力谱
    if d["heat"]:
        mx = max(r["val"] for r in d["heat"])
        pal_name = lambda x: x if x.endswith("宫") else x + "宫"
        rows = []
        for r in d["heat"]:
            val = r["val"]
            pct = max(8, int(round(val / mx * 100)))
            sev = 4 if val >= 4 else (3 if val >= 3 else (2 if val >= 2 else 1))
            hot = " hot" if val == mx else ""
            tag = "重点" if "重点" in (r["extra"] or "") else (r["tier"] or ("最高" if val == mx else ""))
            rows.append(
                f'<div class="zrd-brow sev-{sev}{hot}"><span class="zrd-bname">{esc(pal_name(r["palace"]))}</span>'
                f'<span class="zrd-btrack"><i style="width:{pct}%"></i></span>'
                f'<b class="zrd-bval">{val:.1f}</b><em class="zrd-btag">{esc(tag)}</em></div>')
        one = " one" if len(d["heat"]) <= 3 else ""
        top = next((r for r in d["heat"] if r["val"] == mx), d["heat"][0])
        sub = f"忌＋煞叠冲量化 · 由高到低 · 最高 {mx:.1f}（{pal_name(top['palace'])}）"
        parts.append(
            f'<section class="zrd-heat"><div class="zrd-sec-h"><b>压力热力谱</b><span>{esc(sub)}</span></div>'
            f'<div class="zrd-bars{one}">{"".join(rows)}</div></section>')
    # 分类读法卡
    prio = ["judge", "good", "action", "next", "actnext", "data"]
    notes = []
    for g in prio:
        arr = d["groups"].get(g)
        if not arr:
            continue
        glyph, lab = _Y_NOTE_META.get(g, ("注", "读法"))
        ps = "".join(f"<p>{emph(c)}。</p>" if not c.endswith(("。", "！", "？")) else f"<p>{emph(c)}</p>"
                     for c in arr)
        notes.append(
            f'<article class="zrd-note {g}"><header><span class="zrd-nie">{esc(glyph)}</span>'
            f'<b>{esc(lab)}</b></header><div class="zrd-ntext">{ps}</div></article>')
    if notes:
        parts.append(f'<div class="zrd-notes">{"".join(notes)}</div>')
    node = soup_of(f'<div class="zw-yread" data-art="yearread">{"".join(parts)}</div>')
    if node is not None:
        target.replace_with(node)

_ZW_PAL_RE = re.compile(r"^([^【]+宫)")
_ZW_ZA_RE = re.compile(r"杂曜([^｜]*)")
_ZW_SE_RE = re.compile(r"长生(.+?)·博士(.+?)·岁前(.+?)·将前(.+?)(?:｜|$)")
_ZW_SE_ROWS = (("长生", "长生十二神"), ("博士", "博士十二神"),
               ("岁前", "岁前十二神"), ("将前", "将前十二神"))
_ZW_ORDER = ("命宫", "兄弟宫", "夫妻宫", "子女宫", "财帛宫", "疾厄宫",
             "迁移宫", "交友宫", "官禄宫", "田宅宫", "福德宫", "父母宫")
_ZW_SHORT = {p: (p if p == "命宫" else p[:-1]) for p in _ZW_ORDER}


def _zw_palaces(soup):
    out = []
    for c in cards_of(soup):
        if "杂曜" not in c["val"] and "博士" not in c["val"]:
            continue
        m = _ZW_PAL_RE.match(c["title"])
        if not m:
            continue
        pal = m.group(1)
        marks = []
        if "【命】" in c["title"]:
            marks.append("命")
        if "【身】" in c["title"]:
            marks.append("身")
        za_m = _ZW_ZA_RE.search(c["val"])
        zashi = []
        if za_m:
            raw = za_m.group(1).strip()
            if raw and raw != "无":
                zashi = [x.strip() for x in re.split(r"[、,，]", raw) if x.strip()]
        se_m = _ZW_SE_RE.search(c["val"])
        shier = {}
        if se_m:
            for i, (k, _lab) in enumerate(_ZW_SE_ROWS):
                shier[k] = se_m.group(i + 1).strip()
        out.append({"palace": pal, "marks": marks, "zashi": zashi,
                    "shier": shier, "desc": c["desc"]})
    out.sort(key=lambda x: (_ZW_ORDER.index(x["palace"]) if x["palace"] in _ZW_ORDER else 99))
    return out


def _anchor(soup):
    return soup.select_one(".zw-palaces")


def _insert_after(soup, node, anchor_sel):
    if node is None:
        return
    a = soup.select_one(anchor_sel) if anchor_sel else None
    if a is not None:
        a.insert_after(node)
        return
    from ._common import insert_after_impact
    insert_after_impact(soup, node)


def _zw_zashi(soup):
    if soup.select_one(".zw-zashi"):
        return
    pals = _zw_palaces(soup)
    if not pals:
        return
    cells = []
    for i, p in enumerate(pals, 1):
        flags = "".join(f'<em class="zw-zs-flag">{esc(x)}</em>' for x in p["marks"])
        cls = "zw-zs-cell" + (" mark" if p["marks"] else "")
        if p["zashi"]:
            tags = "".join(f'<span>{esc(x)}</span>' for x in p["zashi"])
        else:
            tags = '<span class="none">无杂曜</span>'
        cells.append(
            f'<article class="{cls}"><header><span class="zw-zs-idx">{i:02d}</span>'
            f'<b>{esc(_ZW_SHORT.get(p["palace"], p["palace"]))}</b>{flags}'
            f'<span class="zw-zs-count">{len(p["zashi"]) if p["zashi"] else 0}</span></header>'
            f'<div class="zw-zs-tags">{tags}</div></article>')
    total = sum(len(p["zashi"]) for p in pals)
    sub = "逐宫杂曜 · 共 %d 颗 · 命宫 / 身宫高亮（与上表十二宫同序）" % total
    node = soup_of(
        '<div class="zw-zashi"><div class="zw-zs-cap"><b>十二宫杂曜谱</b>'
        f'<span>{esc(sub)}</span></div>'
        f'<div class="zw-zs-grid">{"".join(cells)}</div></div>')
    _insert_after(soup, node, ".zw-palaces")


def _zw_shier(soup):
    if soup.select_one(".zw-shier"):
        return
    pals = [p for p in _zw_palaces(soup) if p["shier"]]
    if not pals:
        return
    head = ['<div class="zw-se-row zw-se-head">'
            '<div class="zw-se-h">宫位</div>'
            + "".join(f'<div class="zw-se-h">{lab}</div>' for _k, lab in _ZW_SE_ROWS)
            + '</div>']
    rows = []
    for p in pals:
        flags = "".join(f'<em>{esc(x)}</em>' for x in p["marks"])
        cls = "zw-se-row" + (" mark" if p["marks"] else "")
        vals = "".join(
            f'<div class="zw-se-v">{esc(p["shier"].get(k, "") or "—")}</div>'
            for k, _lab in _ZW_SE_ROWS)
        rows.append(
            f'<div class="{cls}"><div class="zw-se-k">'
            f'<b>{esc(_ZW_SHORT.get(p["palace"], p["palace"]))}</b>{flags}</div>'
            f'{vals}</div>')
    sub = "长生 · 博士 · 岁前 · 将前 —— %d 宫逐行对照" % len(pals)
    node = soup_of(
        '<div class="zw-shier"><div class="zw-se-cap"><b>四组十二神谱</b>'
        f'<span>{esc(sub)}</span></div>'
        f'<div class="zw-se-wrap"><div class="zw-se-grid">'
        f'{"".join(head)}{"".join(rows)}</div></div></div>')
    _insert_after(soup, node, ".zw-zashi" if soup.select_one(".zw-zashi") else ".zw-palaces")


def polish(soup):
    _zw_zashi(soup)
    _zw_shier(soup)
    _zw_yearread(soup)
