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
