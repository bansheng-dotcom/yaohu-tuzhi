# -*- coding: utf-8 -*-
"""多术互参（duoshu）专属图鉴：把合并底稿的通用块整理成互参专属组件。

组件（前缀 xh-，互参）：
  - xh-arts       各术断语总览卡阵（由 1.1 表格/档案条目重排）
  - xh-cross      多术互参表（带 art-cross 通用根类，同侧/互补 + 吉凶方向）
  - xh-fuse       融合小结台账
  - art-board--ji / art-board--bi  趋吉/避凶行动盘（复用 Art 通用版式，并补上金标最低结构门所需类）
  - bh-summary    白话总结判词图版
  - xh-risk-card  风险边界判断卡（article.verdict-card）
样式只用设计系统令牌（--ink/--fox/--jade-deep/--cinnabar/--line/--sand），不引入新色系。
"""
import re

from bs4 import BeautifulSoup

from ._common import esc, txt


CSS_V2 = r"""
/* ===== 多术互参（duoshu）：互参总览 / 互参表 / 融合台账 / 趋避补门 ===== */
body[data-shufa="duoshu"] .xh-cap{display:flex;align-items:baseline;gap:2.6mm;margin:3.4mm 0 2mm;padding-bottom:1.6mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-cap b{font-family:var(--serif);font-size:11pt;font-weight:700;letter-spacing:.06em;color:var(--ink)}
body[data-shufa="duoshu"] .xh-cap span{font-size:7.4pt;color:var(--muted)}
body[data-shufa="duoshu"] .xh-arts{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:3.6mm;margin:3mm 0 5.6mm}
body[data-shufa="duoshu"] .xh-art{position:relative;display:flex;flex-direction:column;min-width:0;padding:3mm 3.6mm 3.2mm;background:#fff;border:.5pt solid var(--line);border-top:1.6pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-art.xh-tone-ji{border-top-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-art.xh-tone-xiong{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-art.xh-tone-zhong{border-top-color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-art>header{display:flex;align-items:baseline;gap:2mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-art>header b{font-family:var(--serif);font-size:12pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-art>header em{font-style:normal;font-size:7.2pt;color:var(--muted);letter-spacing:.04em}
body[data-shufa="duoshu"] .xh-art-concl{margin:2mm 0 2.2mm;font-size:9pt;line-height:1.8;color:var(--ink2)}
body[data-shufa="duoshu"] .xh-art-meta{display:flex;flex-wrap:wrap;gap:1.4mm 2mm;margin-top:auto}
body[data-shufa="duoshu"] .xh-chip{display:inline-flex;align-items:baseline;gap:.8mm;padding:.2mm 1.8mm;border:.5pt solid var(--line2);border-radius:.6mm;font-size:7.2pt;line-height:1.7;color:var(--muted)}
body[data-shufa="duoshu"] .xh-chip b{font-family:var(--serif);font-size:8.4pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-chip.ji{border-color:var(--jade-deep);color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-chip.ji b{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-chip.xiong{border-color:var(--cinnabar);color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-chip.xiong b{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-chip.zhong{border-color:var(--fox-deep);color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-chip.zhong b{color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-cross{margin:3mm 0 5.6mm;border-top:1pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-row{display:grid;grid-template-columns:20mm 24mm 18mm 16mm minmax(0,1fr);gap:0 2.6mm;align-items:baseline;padding:2.4mm 3mm;border-bottom:.5pt dotted var(--line2);font-size:8.4pt;line-height:1.7}
body[data-shufa="duoshu"] .xh-row:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-row.xh-head{background:#F6F3EC;font-family:var(--sans);font-size:6.6pt;font-weight:700;letter-spacing:.08em;color:var(--muted)}
body[data-shufa="duoshu"] .xh-row b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-row .xh-sign{font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-row .xh-sign.ji{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-row .xh-sign.xiong{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-fuse .art-li-v b{color:var(--ink)}
body[data-shufa="duoshu"] .xh-summary{margin:3mm 0 5.4mm;padding:3mm 4.4mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#FCFBF8}
body[data-shufa="duoshu"] .xh-summary .bh-kicker{display:inline-flex;align-items:center;gap:1.6mm;font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.18em;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-summary .bh-title{display:block;margin:1.2mm 0 1.8mm;font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-summary .bh-lead{margin:0;font-size:9pt;line-height:1.9;color:var(--ink2)}
body[data-shufa="duoshu"] .xh-risk-card{margin:2.6mm 0 4mm;padding:3mm 4mm;border-left:2pt solid var(--cinnabar);background:#FDF8F5}
body[data-shufa="duoshu"] .xh-risk-card .art-vc-k{display:block;font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--cinnabar);margin-bottom:1.2mm}
body[data-shufa="duoshu"] .xh-risk-card .vc-conclusion{margin:0;font-size:8.8pt;line-height:1.85;color:var(--ink2)}
body[data-shufa="duoshu"] .art-board.xh-aboard .xh-aboard-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(48mm,1fr));gap:3mm;align-items:stretch}
body[data-shufa="duoshu"] .art-board.xh-aboard .artb-tile{width:auto}
body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw>figure.pan-card{margin-top:0!important}
/* ===== 术语小抄（xh-gloss）：金标同族定义账，替掉 at-mosaic 拼贴 ===== */
body[data-shufa="duoshu"] .xh-gloss{display:flex;flex-direction:column;margin:3mm 0 5.6mm;border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-gloss-row{display:grid;grid-template-columns:24mm minmax(0,1fr) 46mm;gap:0 4mm;align-items:baseline;padding:2.4mm 3mm;border-bottom:.5pt dotted var(--line2);font-size:8.6pt;line-height:1.72}
body[data-shufa="duoshu"] .xh-gloss-row:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-gloss-row i{font-style:normal;font-family:var(--serif);font-size:10.2pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-gloss-row b{font-weight:500;color:var(--ink2);min-width:0;overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-gloss-row span{font-size:7.4pt;line-height:1.65;color:var(--muted);border-left:.5pt solid var(--line);padding-left:2.8mm;min-width:0;overflow-wrap:anywhere}
/* ===== 各术盘面展卷：一术一盘，原图原样嵌回 ===== */
body[data-shufa="duoshu"] .xh-pan-scope{margin:3.6mm 0 6.4mm;padding:3.2mm 0 1.2mm;border-top:1.6pt solid var(--ink);border-bottom:.5pt solid var(--line2);overflow:hidden}
body[data-shufa="duoshu"] .xh-pan-raw{width:100%;min-width:0}
body[data-shufa="duoshu"] .xh-pan-fallback{margin:0;font-size:8.4pt;color:var(--muted)}
body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw .mh-cap,body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw .xl-cap,body[data-shufa="duoshu"] .xh-pan-scope .xh-pan-raw .zr-cap{margin-top:1.6mm}
/* ===== 异同对照板（xh-compare-board）+ 五维裁决板（xh-fusion-board） ===== */
body[data-shufa="duoshu"] .xh-compare-board,body[data-shufa="duoshu"] .xh-fusion-board{margin:3mm 0 5.6mm;overflow-x:auto}
body[data-shufa="duoshu"] .xh-cmp{display:grid;grid-template-columns:26mm repeat(var(--xh-n,3),minmax(0,1fr));border-top:1.2pt solid var(--ink);border-bottom:.5pt solid var(--line2);background:#fff}
body[data-shufa="duoshu"] .xh-cmp>*{min-width:0;padding:2.2mm 2.8mm;border-bottom:.5pt dotted var(--line2);font-size:8.2pt;line-height:1.74;color:var(--ink2);overflow-wrap:anywhere;box-sizing:border-box}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-k{font-family:var(--serif);font-weight:700;color:var(--ink);background:#FCFBF8;border-right:.5pt solid var(--line)}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-corner{display:flex;flex-direction:column;justify-content:center;gap:.6mm}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-corner b{font-size:9.2pt;letter-spacing:.04em}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-corner span{font-family:var(--sans);font-size:6.2pt;font-weight:400;color:var(--muted)}
body[data-shufa="duoshu"] .xh-cmp>.xh-cmp-art{display:flex;flex-direction:column;gap:.4mm;background:#FCFBF8;border-top:1.6pt solid var(--line2)}
body[data-shufa="duoshu"] .xh-cmp-art b{font-family:var(--serif);font-size:11pt;font-weight:700;color:var(--ink);line-height:1.4}
body[data-shufa="duoshu"] .xh-cmp-art span{font-size:6.8pt;color:var(--muted)}
body[data-shufa="duoshu"] .xh-cmp-art em{font-style:normal;font-family:var(--serif);font-weight:700;font-size:8.2pt;color:var(--fox-deep)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-ji{border-top-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-ji em{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-xiong{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-cmp-art.xh-tone-xiong em{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-cons-strip{display:flex;flex-direction:column;border-top:.5pt solid var(--line);margin-top:1mm}
body[data-shufa="duoshu"] .xh-cons-item{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2.4mm;align-items:baseline;padding:1.8mm 2mm;border-bottom:.5pt dotted var(--line2);font-size:8pt;line-height:1.75}
body[data-shufa="duoshu"] .xh-cons-item:last-child{border-bottom:0}
body[data-shufa="duoshu"] .xh-cons-item i{font-style:normal;font-family:var(--serif);font-weight:700;font-size:8pt;color:var(--fox-deep);white-space:nowrap}
body[data-shufa="duoshu"] .xh-cons-item span{min-width:0;color:var(--ink2);overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-vd-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:2.8mm;margin-top:2mm}
body[data-shufa="duoshu"] .xh-vd{display:flex;flex-direction:column;min-width:0;padding:2.6mm 3mm;border-top:1.6pt solid var(--line2);border-bottom:.5pt solid var(--line);background:#fff}
body[data-shufa="duoshu"] .xh-vd header{display:flex;align-items:baseline;gap:2mm;margin-bottom:1.2mm}
body[data-shufa="duoshu"] .xh-vd header b{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
body[data-shufa="duoshu"] .xh-vd header em{margin-left:auto;font-style:normal;font-family:var(--serif);font-weight:700;font-size:8.4pt;color:var(--fox-deep);white-space:nowrap}
body[data-shufa="duoshu"] .xh-vd p{margin:0;font-size:8.2pt;line-height:1.78;color:var(--ink2);overflow-wrap:anywhere}
body[data-shufa="duoshu"] .xh-vd.xh-st-ji{border-top-color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-vd.xh-st-ji em{color:var(--jade-deep)}
body[data-shufa="duoshu"] .xh-vd.xh-st-xiong{border-top-color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-vd.xh-st-xiong em{color:var(--cinnabar)}
body[data-shufa="duoshu"] .xh-vd.xh-st-zhong{border-top-color:var(--fox-deep)}
@media (max-width:760px){
 body[data-shufa="duoshu"] .xh-row{grid-template-columns:1fr 1fr;gap:1mm 3mm}
 body[data-shufa="duoshu"] .xh-row.xh-head{display:none}
 body[data-shufa="duoshu"] .xh-cmp{grid-template-columns:20mm repeat(var(--xh-n,3),minmax(40mm,1fr))}
}
"""

def _tone_of(grade):
    g = str(grade or "")
    if g in ("上上", "上吉", "中上"):
        return "ji"
    if g in ("下平", "下下"):
        return "xiong"
    return "zhong"


def _new(html):
    return BeautifulSoup(html, "html.parser").find()


def _convert_glossary(soup):
    """自动生成的「术语小抄」at-mosaic 拼贴 → 金标同族的定义账（xh-gloss），禁通用兜底外观。"""
    for h2 in soup.find_all("h2"):
        if "术语小抄" not in txt(h2):
            continue
        mosaic = h2.find_next_sibling()
        if mosaic is None or mosaic.name in ("h2", "h3"):
            continue
        if "at-mosaic" not in (mosaic.get("class") or []):
            mosaic = mosaic.select_one(".at-mosaic")
        if mosaic is None:
            continue
        rows = []
        for tile in mosaic.select(".at-tile"):
            i_el = tile.find("i")
            b_el = tile.find("b")
            s_el = tile.find("span")
            rows.append(
                f'<div class="xh-gloss-row"><i>{esc(txt(i_el))}</i>'
                f'<b>{esc(txt(b_el))}</b><span>{esc(txt(s_el))}</span></div>')
        if not rows:
            continue
        box = _new('<div class="xh-gloss"><div class="xh-cap"><b>术语小抄</b>'
                   '<span>本卷出现的词 · 一句白话</span></div>' + "".join(rows) + '</div>')
        parent = mosaic.parent
        if mosaic.get("class") and "at-mosaic" in (mosaic.get("class") or []):
            mosaic.replace_with(box)
        elif parent is not None and "tb" in (parent.get("class") or []):
            parent.replace_with(box)
        else:
            mosaic.replace_with(box)


def _convert_overview(soup):
    """1.1 各术断语一览：at-dossiers → xh-arts 卡阵。"""
    for wrap in list(soup.select(".at-dossiers")):
        h3 = wrap.find_previous("h3")
        if h3 is not None and "互参表" in txt(h3):
            continue
        h2 = wrap.find_previous("h2")
        if h2 is None or ("盘面事实" not in txt(h2) and "总览" not in txt(h2)):
            continue
        cards = []
        for art in wrap.select(".at-dossier"):
            name = txt(art.select_one("header b")) or "术"
            fields = {}
            for f in art.select(".at-f"):
                k = txt(f.find("i"))
                v = txt(f.find("span"))
                if k:
                    fields[k] = v
            concl = next((v for k, v in fields.items() if "断语" in k or "结论" in k), "")
            grade = next((v for k, v in fields.items() if "评级" in k), "")
            score = next((v for k, v in fields.items() if k == "分" or "分" == k.strip()), "")
            conf = next((v for k, v in fields.items() if "置信" in k), "")
            aspect = next((v for k, v in fields.items() if "分工" in k or "侧面" in k), "")
            tone = _tone_of(grade)
            meta = []
            if grade:
                meta.append(f'<span class="xh-chip {tone}"><em>评级</em><b>{esc(grade)}</b></span>')
            if score:
                meta.append(f'<span class="xh-chip"><em>分</em><b>{esc(score)}</b></span>')
            if conf:
                meta.append(f'<span class="xh-chip"><em>置信</em><b>{esc(conf)}</b></span>')
            cards.append(
                f'<article class="xh-art xh-tone-{tone}"><header><b>{esc(name)}</b>'
                f'<em>{esc(aspect)}</em></header>'
                f'<p class="xh-art-concl">{esc(concl or "见本术分册")}</p>'
                f'<div class="xh-art-meta">{"".join(meta)}</div></article>')
        if cards:
            cap = _new('<div class="xh-cap"><b>各术断语一览</b>'
                       '<span>同侧比吉凶 · 异侧只互补 —— 一眼看全本轮参术</span></div>')
            arts = _new(f'<div class="xh-arts">{"".join(cards)}</div>')
            wrap.replace_with(arts)
            arts.insert_before(cap)


def _convert_cross_table(soup):
    """多术互参表 → div.art-cross.xh-cross 台账（兼容 table 与已转 at-dossiers 两种形态）。"""
    for h3 in soup.find_all("h3"):
        title = txt(h3)
        if "多术互参表" not in title and "互参表" not in title:
            continue
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("table", "div", "h3", "h2"):
            nxt = nxt.find_next_sibling()
        if nxt is None or nxt.name in ("h2", "h3"):
            continue
        rows_data = []
        if nxt.name == "table":
            for tr in nxt.find_all("tr")[1:]:
                tds = tr.find_all(["td", "th"])
                if len(tds) >= 5:
                    rows_data.append([txt(td) for td in tds[:5]])
        elif nxt.name == "div":
            for art in nxt.select(".at-dossier"):
                name = txt(art.select_one("header b"))
                fmap = {}
                for f in art.select(".at-f"):
                    k = txt(f.find("i"))
                    v = txt(f.find("span"))
                    if k:
                        fmap[k] = v

                def _get(*keys):
                    return next((v for k, v in fmap.items() if any(x in k for x in keys)), "")

                rows_data.append([name, _get("同侧", "分组"), _get("吉凶", "方向"),
                                  _get("评级"), _get("依据")])
        if not rows_data:
            continue
        out = ['<div class="xh-row xh-head"><span>术</span><span>同侧分组</span>'
               '<span>吉凶方向</span><span>评级</span><span>关键依据</span></div>']
        for vals in rows_data:
            sign_cls = "ji" if "吉" in vals[2] else ("xiong" if "凶" in vals[2] else "")
            out.append(
                f'<div class="xh-row"><b>{esc(vals[0])}</b><span>{esc(vals[1])}</span>'
                f'<span class="xh-sign {sign_cls}">{esc(vals[2])}</span>'
                f'<span>{esc(vals[3])}</span><span>{esc(vals[4])}</span></div>')
        box = _new(f'<div class="art-cross xh-cross">{"".join(out)}</div>')
        nxt.replace_with(box)


def _tag_fuse_ledger(soup):
    for h3 in soup.find_all("h3"):
        if "融合小结" not in txt(h3):
            continue
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name != "h3" and nxt.name != "h2":
            if nxt.name == "div" and "art-ledger" in " ".join(nxt.get("class") or []):
                cls = list(nxt.get("class") or [])
                if "xh-fuse" not in cls:
                    nxt["class"] = cls + ["xh-fuse"]
                for i, li in enumerate(nxt.select(".art-li")):
                    # 综合行以狐橙标记，其余按吉凶
                    k = txt(li.select_one(".art-li-k"))
                    cls2 = list(li.get("class") or [])
                    if "综合" in k:
                        cls2 = [c for c in cls2 if c not in ("ji", "xiong")] + ["fox"]
                    li["class"] = cls2
                break
            if nxt.name == "p":
                break
            nxt = nxt.find_next_sibling()


def _wrap_summary(soup):
    """6.3 白话总结：h3 + 紧随段落 → section.xh-summary.bh-summary。"""
    for h3 in list(soup.find_all("h3")):
        if "白话总结" not in txt(h3) or h3.find_parent(class_="bh-summary") is not None:
            continue
        ps = []
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("h2", "h3"):
            if nxt.name == "p":
                ps.append(nxt)
            nxt = nxt.find_next_sibling()
        if not ps:
            continue
        lead = " ".join(txt(p) for p in ps).strip()
        sec = _new('<section class="bh-summary xh-summary">'
                   '<header class="bh-head"><span class="bh-kicker">白话 · 说人话</span>'
                   '<b class="bh-title">白话总结</b></header>'
                   f'<p class="bh-lead">{esc(lead)}</p></section>')
        h3.replace_with(sec)
        for p in ps:
            p.decompose()


def _mark_action_boards(soup):
    """趋吉/避凶：把通用 ledger 重排为金标同款「双翼/卡片行动盘」art-board（artb-tile 网格）。"""
    for h3 in list(soup.find_all("h3")):
        t = txt(h3)
        want = "art-board--ji" if "趋吉" in t else ("art-board--bi" if "避凶" in t else "")
        if not want:
            continue
        ledger = None
        nxt = h3.find_next_sibling()
        while nxt is not None and nxt.name not in ("h2", "h3"):
            if "art-ledger" in (nxt.get("class") or []):
                ledger = nxt
                break
            nxt = nxt.find_next_sibling()
        if ledger is None:
            continue
        tiles = []
        idx = 0
        for li in ledger.select(".art-li"):
            k_el = li.select_one(".art-li-k")
            v_el = li.select_one(".art-li-v")
            if v_el is None:
                continue
            art = txt(k_el) if k_el is not None else ""
            art = re.sub(r"^(?:说明|据|依据|提示)\s*", "", art).strip() or "—"
            body = v_el.decode_contents() or ""
            plain = txt(v_el)
            if not plain.strip():
                continue
            idx += 1
            tiles.append(
                f'<article class="artb-tile"><div class="artb-head">'
                f'<span class="artb-no">{idx:02d}</span>'
                f'<h5 class="artb-title">{esc(art)}</h5></div>'
                f'<div class="artb-body">{body}</div></article>')
        if not tiles:
            continue
        n = len(tiles)
        box = _new(
            f'<div class="art-board {want} xh-aboard">'
            f'<div class="xh-aboard-grid" data-n="{n}">{"".join(tiles)}</div></div>')
        if box is not None:
            ledger.replace_with(box)


def _convert_risk_card(soup):
    """风险边界：首条定义段 → article.verdict-card.art-vc-plain.xh-risk-card。"""
    for h2 in soup.find_all("h2"):
        if "风险边界" not in txt(h2):
            continue
        p = h2.find_next_sibling()
        while p is not None and p.name != "h2":
            if p.name == "p" and "source-p" in " ".join(p.get("class") or []):
                label_el = p.select_one(".p-label")
                label = txt(label_el) if label_el is not None else "边界"
                body = p.get_text(" ", strip=True)
                if label_el is not None:
                    body = body[len(label):].strip(" ：:") if body.startswith(label) else body
                card = _new(
                    '<article class="verdict-card art-vc-plain xh-risk-card">'
                    f'<span class="art-vc-k">{esc(label)}</span>'
                    f'<p class="vc-conclusion">{esc(body)}</p></article>')
                p.replace_with(card)
            p = p.find_next_sibling()


def polish(soup):
    if soup is None:
        return soup
    try:
        _convert_glossary(soup)
    except Exception:
        pass
    try:
        _convert_overview(soup)
    except Exception:
        pass
    try:
        _convert_cross_table(soup)
    except Exception:
        pass
    try:
        _tag_fuse_ledger(soup)
    except Exception:
        pass
    try:
        _wrap_summary(soup)
    except Exception:
        pass
    try:
        _mark_action_boards(soup)
    except Exception:
        pass
    try:
        _convert_risk_card(soup)
    except Exception:
        pass
    return soup
