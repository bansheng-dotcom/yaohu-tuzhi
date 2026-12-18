# -*- coding: utf-8 -*-
"""八字专属图鉴扩展：神煞谱 bz-shensha（1.3 神煞唯一组件）。

版式学习金标 `06_八字02_坤造19920318.html` 的 `.at-ss` 神煞群谱：
左 28mm 类别栏 + 右双列神煞卡（名 / 落点 / 吉凶 / 传统含义），不再自造另一套卡片墙。
数据源：盘面影响总表「神煞·{类}」「神煞未命中」F 卡（全量） + 旧 1.3 神煞表的
传统含义 + `shensha.SHEN_SHA_DB` 含义库；旧稿无 F 表神煞行时，由旧 1.3 表兜底升级。
数据只取自报告 DOM / 本地神煞库，不编造盘面值；旧报告无神煞可读时不生成（零副作用）。
"""
import re

from ._common import cards_of, esc, insert_after_impact, soup_of, txt

# 仅补微调：主体版式复用金标同源 .at-ss / .at-ss-group / .at-ss-card CSS
CSS_V2 = r"""
/* ===== 八字神煞谱（bz-shensha）：沿用金标 .at-ss 群谱版式，补落点短章/吉凶小字/未命中行 ===== */
body .bz-shensha.at-ss{margin:3mm 0 5.6mm!important;border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line2)!important;background:#fff!important;overflow:hidden!important}
body .bz-shensha .at-ss-grid{gap:0!important}
body .bz-shensha .at-ss-card .bz-ss-jx{font-family:var(--sans)!important;font-size:5.9pt!important;font-weight:700!important;letter-spacing:.04em!important;color:var(--muted)!important;margin-left:1.4mm!important;vertical-align:middle!important;white-space:nowrap!important}
body .bz-shensha .at-ss-card.xiong .bz-ss-jx{color:var(--cinnabar)!important}
body .bz-shensha .at-ss-card.zhong .bz-ss-jx{color:var(--ochre)!important}
body .bz-shensha .at-ss-card.ji .bz-ss-jx{color:var(--jade-deep)!important}
body .bz-shensha .at-ss-card .at-ss-meta2 i{white-space:nowrap!important;margin-right:1.2mm!important}
body .bz-shensha .bz-ss-miss-list{display:flex!important;flex-wrap:wrap!important;gap:1.2mm 2.6mm!important;min-width:0!important;padding:2.2mm 4mm 2.4mm!important;align-content:center!important}
body .bz-shensha .bz-ss-miss-list span{font-family:var(--serif)!important;font-size:8pt!important;font-weight:500!important;line-height:1.75!important;color:var(--muted)!important;white-space:nowrap!important}
body .bz-shensha .bz-ss-miss-group .at-ss-cat2{color:var(--muted)!important}
@media (max-width:760px){
 body .bz-shensha .at-ss-group{grid-template-columns:1fr!important}
 body .bz-shensha .at-ss-cat2{border-right:0!important;border-bottom:.5pt solid var(--line)!important}
 body .bz-shensha .at-ss-grid{grid-template-columns:1fr!important}
 body .bz-shensha .at-ss-card{border-right:0!important}
}
"""

_BZ_CATS = ("贵人吉神", "文星学业", "禄财", "婚姻感情", "动迁出行", "特殊格局", "凶煞")
_ZHU_ORDER = ("年", "月", "日", "时")
_SS_RE = re.compile(r"^(.+?)〔(.+?)〕(.*)$")


def _ss_tone(jx):
    if "凶" in jx:
        return "xiong"
    if "中" in jx:
        return "zhong"
    return "ji"


def _legacy_meanings(soup):
    out = {}
    for card in soup.select(".at-ss .at-ss-card"):
        h5 = card.find("h5")
        if h5 is None:
            continue
        name = txt(h5)
        meta = re.sub(r"^\s*传统含义\s*", "",
                      txt(card.select_one(".at-ss-meta2"))).strip()
        if name and meta:
            out[name] = meta
    return out


def _db_meanings():
    """本地《三命通会》神煞库（scripts/libs/shensha.py）里的「含义」字段，作传统含义补全。"""
    for modname in ("shensha", "libs.shensha"):
        try:
            mod = __import__(modname, fromlist=["SHEN_SHA_DB"])
            db = getattr(mod, "SHEN_SHA_DB", {}) or {}
            return {k: (v.get("含义") or "") for k, v in db.items() if isinstance(v, dict)}
        except Exception:
            continue
    return {}


def _legacy_cats(soup):
    """旧稿无 F 表神煞行时的兜底：用 1.3 旧神煞表（.at-ss）重组同一套数据。"""
    cats = {}
    for grp in soup.select(".at-ss .at-ss-group"):
        cat = txt(grp.select_one(".at-ss-cat2")) or "神煞"
        items = []
        for card in grp.select(".at-ss-card"):
            h5 = card.find("h5")
            if h5 is None:
                continue
            name = txt(h5)
            pos = card.select_one(".at-ss-pos2")
            # 旧表转出的短落点章把完整落点放在 title；优先取完整落点，便于后续再压缩成金标短章
            loc = (pos.get("title") if pos is not None and pos.get("title") else txt(pos))
            meta = re.sub(r"^\s*传统含义\s*", "",
                          txt(card.select_one(".at-ss-meta2"))).strip()
            cls = card.get("class") or []
            jx = "凶" if "xiong" in cls and "ji" not in cls else ("中" if "zhong" in cls else "吉")
            items.append({"name": name, "jx": jx, "loc": loc, "tone": _ss_tone(jx),
                          "zhus": [], "note": meta})
        if items:
            cats[cat] = items
    return cats


def _legacy_miss(soup):
    """旧稿 1.3 神煞表下方的「未命中（…）：A、B、C等」段落 → 完整未命中清单。"""
    for p in soup.select("p"):
        t = txt(p).strip()
        if not t.startswith("未命中"):
            continue
        m = re.search(r"[：:](.+?)(?:——|—|等|$)", t)
        if not m:
            continue
        names = [x.strip() for x in re.split(r"[、,，]", m.group(1)) if x.strip()]
        if names:
            return "、".join(names)
    return ""


def _drop_miss_para(soup, node):
    """组件内已出「未命中」清单，移除其后旧稿的同义段落，避免旧残缺清单与新清单打架。"""
    h3 = node.find_previous("h3")
    if h3 is None:
        return
    for sib in h3.find_next_siblings():
        if getattr(sib, "name", None) == "h3":
            break
        if getattr(sib, "name", None) == "p" and txt(sib).strip().startswith("未命中"):
            sib.decompose()


def _short_loc(loc):
    """把 F 表落点（年干庚、月支巳藏丙…）压成金标样式短章（庚·巳）；完整落点留在 title。"""
    out = []
    for seg in re.split(r"[、,，]", loc or ""):
        seg = seg.strip()
        if not seg:
            continue
        m = re.match(r"^(?:年|月|日|时)(?:干|支|柱|命)?([^藏（(]+)", seg)
        if m:
            v = m.group(1).strip()
        else:
            m2 = re.search(r"([甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥][^\s藏（(]*)", seg)
            v = m2.group(1).strip() if m2 else seg
        if v and v not in out:
            out.append(v)
    return "·".join(out)


def _bz_shensha(soup):
    if soup.select_one(".bz-shensha"):
        return
    cards = cards_of(soup)
    old_meanings = _legacy_meanings(soup)
    db_meanings = _db_meanings()
    cats = {}
    miss = ""
    for c in cards:
        if c["title"] == "神煞未命中":
            miss = c["val"]
            continue
        if not c["title"].startswith("神煞·"):
            continue
        cat = c["title"].split("·", 1)[1].strip()
        items = []
        for raw in re.split(r"[；;]", c["val"] or ""):
            raw = raw.strip()
            if not raw:
                continue
            m = _SS_RE.match(raw)
            if m:
                name, jx, loc = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
            else:
                name, jx, loc = raw, "", ""
            note = old_meanings.get(name) or db_meanings.get(name, "")
            items.append({"name": name, "jx": jx, "loc": loc, "tone": _ss_tone(jx),
                          "note": note})
        if items:
            cats[cat] = items
    if not cats:
        # 未来/旧稿只写了 1.3 神煞表而未带 F 表神煞行时，同样升级为金标群谱（不丢原表）
        cats = _legacy_cats(soup)
    if not miss:
        miss = _legacy_miss(soup)
    if not cats:
        return
    order = [c for c in _BZ_CATS if c in cats] + [c for c in cats if c not in _BZ_CATS]
    sections = []
    for cat in order:
        cards_html = []
        for it in cats[cat]:
            meta_html = ('<div class="at-ss-meta2"><span><i>传统含义</i>%s</span></div>'
                         % esc(it["note"])) if it["note"] else ""
            jx_html = ('<span class="bz-ss-jx">%s</span>' % esc(it["jx"])) if it["jx"] else ""
            short_loc = _short_loc(it["loc"])
            pos_html = ('<em class="at-ss-pos2" title="%s">%s</em>'
                        % (esc(it["loc"]), esc(short_loc))) if short_loc else ""
            cards_html.append(
                '<article class="at-ss-card %s"><h5>%s%s</h5>%s%s</article>'
                % (it["tone"], esc(it["name"]), jx_html, pos_html, meta_html))
        sections.append(
            '<section class="at-ss-group"><div class="at-ss-cat2">%s</div>'
            '<div class="at-ss-grid">%s</div></section>' % (esc(cat), "".join(cards_html)))
    miss_html = ""
    miss_items = [x.strip() for x in re.split(r"[、,，]", miss or "") if x.strip()]
    if miss_items:
        miss_html = ('<section class="at-ss-group bz-ss-miss-group">'
                     '<div class="at-ss-cat2">未命中 %d</div>'
                     '<div class="bz-ss-miss-list">%s</div></section>'
                     % (len(miss_items),
                        "".join('<span>%s</span>' % esc(x) for x in miss_items)))
    node = soup_of('<div class="at-ss bz-shensha">%s%s</div>'
                   % ("".join(sections), miss_html))
    if node is None:
        return
    old = soup.select_one(".at-ss:not(.bz-shensha)")
    if old is not None:
        wrap = old.find_parent("div", class_="tb")
        target = wrap if wrap is not None else old
        target.replace_with(node)
    else:
        insert_after_impact(soup, node)
    _drop_miss_para(soup, node)


def polish(soup):
    return _bz_shensha(soup)
