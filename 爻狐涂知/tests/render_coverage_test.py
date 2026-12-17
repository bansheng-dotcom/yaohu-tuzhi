# -*- coding: utf-8 -*-
"""20 术渲染覆盖与防漂移回归。

验收：
1. examples/厚解读 20 份底稿全部可渲染，且无降级告警；
2. 每份报告 Art 审计通过：0 裸列表、0 裸表、Art 层样式已注入；
3. 20 术各自的专属图鉴签名仍在（专属重排未丢失）；
4. 每份报告都有「卷目」，锚点全部可跳转、无重复 id；
5. 裸列表全部转成语义组件（原 17 术的 ul/ol 不再裸露）；
6. 模拟结构漂移（未知术法 / 缺章节的紫微 HTML）时，Art 层仍能兜底，
   不退回默认列表或裸表，且不抛异常。
"""
import os
import re
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from bs4 import BeautifulSoup  # noqa: E402
from util import report_adapter, report_atlas, report_art, report as report_mod  # noqa: E402

FAILS = []

CASES = [
    ("01_六爻_厚解读.md", "六爻"),
    ("02_梅花_厚解读.md", "梅花"),
    ("03_小六壬_厚解读.md", "小六壬"),
    ("04_大六壬_厚解读.md", "大六壬"),
    ("05_奇门_厚解读.md", "奇门"),
    ("06_八字_厚解读版.md", "八字"),
    ("07_紫微_厚解读.md", "紫微"),
    ("08_七政四余_厚解读.md", "七政四余"),
    ("09_金口诀_厚解读.md", "金口诀"),
    ("10_择日_厚解读.md", "择日"),
    ("11_风水_厚解读.md", "风水"),
    ("12_投资占验_厚解读.md", "投资占验"),
    ("13_太乙神数_厚解读.md", "太乙神数"),
    ("14_合婚_厚解读.md", "合婚"),
    ("15_射覆_厚解读.md", "射覆"),
    ("16_失物寻人_厚解读.md", "失物寻人"),
    ("17_测字_厚解读.md", "测字"),
    ("18_相术_厚解读.md", "相术"),
    ("19_天文占_厚解读.md", "天文占"),
    ("20_其他_厚解读.md", "其他"),
]

SLUG = {
    "六爻": "liuyao", "梅花": "meihua", "小六壬": "xiaoliuren", "大六壬": "daliuren",
    "奇门": "qimen", "八字": "bazi", "紫微": "ziwei", "七政四余": "qizheng",
    "金口诀": "jinkoujue", "择日": "zeri", "风水": "fengshui", "投资占验": "touzi",
    "太乙神数": "taiyi", "合婚": "hehun", "射覆": "shefu", "失物寻人": "shiwu",
    "测字": "cezi", "相术": "xiangshu", "天文占": "tianwen", "其他": "qita",
}

# 各术专属组件类前缀（专属图鉴类名亦视为语义组件）
DEDICATED_PREFIX = {
    "六爻": "ly-", "梅花": "mh-", "小六壬": "xl-", "大六壬": "lj-",
    "奇门": "qm-", "八字": "bz-", "七政四余": "qz-", "金口诀": "jk-",
    "择日": "zr-", "风水": "fs-", "投资占验": "tz-", "太乙神数": "ty-",
    "合婚": "hh-", "射覆": "sf-", "失物寻人": "sw-", "测字": "cz-",
    "相术": "xs-", "天文占": "tw-", "其他": "qt-",
}


def ck(name, cond, detail=""):
    print(("  ✓ " if cond else "  ✗ ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def main():
    tmp = tempfile.mkdtemp(prefix="yaohu_render_cov_")
    try:
        print("[20 术] 厚解读底稿 → 报告")
        rendered = {}
        for fn, shufa in CASES:
            src = os.path.join(ROOT, "examples", "厚解读", fn)
            prefix = os.path.join(tmp, os.path.splitext(fn)[0] + "_" + shufa)
            import io
            err = io.StringIO()
            old = sys.stderr
            sys.stderr = err
            h = ""
            try:
                _m, h = report_adapter.emit_from_source(shufa, src, prefix)
                html = open(h, encoding="utf-8").read()
            except Exception as exc:  # noqa: BLE001
                html = ""
                err.write(f"EXC {type(exc).__name__}: {exc}")
            finally:
                sys.stderr = old
            warn = err.getvalue().strip()
            rendered[shufa] = html
            ck(f"{shufa} 渲染成功", bool(html) and os.path.exists(h))
            ck(f"{shufa} 无降级告警", not warn, warn[:120])
            ck(f"{shufa} 文件完整", len(html) > 200000, f"size={len(html)}")

        print("[Art 审计] 裸列表 / 裸表 / 样式 / 代码残留 / 未覆盖块")
        for _fn, shufa in CASES:
            rep = report_art.audit(rendered[shufa])
            ck(f"{shufa} 审计通过", rep.get("ok"),
               f"lists={rep.get('plain_lists')} tables={rep.get('bare_tables')} "
               f"leaks={rep.get('leaks')} uncovered={rep.get('uncovered_blocks')} "
               f"fallback={rep.get('fallback_blocks')} css={rep.get('css_has_art')}")
            ck(f"{shufa} 正文零代码残留", not rep.get("leaks"), str(rep.get("leaks")))
            ck(f"{shufa} 无 code 标签", "<code" not in rendered[shufa])
            ck(f"{shufa} 顶层块全部已设计", not rep.get("uncovered_blocks") and rep.get("fallback_blocks") == 0,
               f"uncovered={rep.get('uncovered_blocks')} fallback={rep.get('fallback_blocks')}")

        print("[专属图鉴] 20 术签名仍在")
        for _fn, shufa in CASES:
            slug = SLUG[shufa]
            sigs = report_art.SHUFA_SIGNATURES.get(slug, ())
            ck(f"{shufa} 专属签名", any(f'class="{s}' in rendered[shufa] or s in rendered[shufa] for s in sigs),
               f"缺 {sigs}")

        print("[卷目] 锚点与 id")
        for _fn, shufa in CASES:
            soup = BeautifulSoup(rendered[shufa], "html.parser")
            toc = soup.select(".art-toc .art-toc-item")
            ids = [e.get("id") for e in soup.find_all(attrs={"id": True})]
            links = [a.get("href", "") for a in soup.select(".art-toc a")]
            bad = [l for l in links if not l.startswith("#") or l[1:] not in ids]
            ck(f"{shufa} 卷目齐全", len(toc) >= 10, f"toc={len(toc)}")
            ck(f"{shufa} 卷目锚点有效", not bad, str(bad[:3]))
            seal = soup.select_one(".art-toc-seal")
            ck(f"{shufa} 卷目术法印记", seal is not None and bool(seal.get_text(strip=True)))

        print("[语义组件] 原先的裸列表已改写")
        for _fn, shufa in CASES:
            rep = report_art.audit(rendered[shufa])
            if shufa not in ("六爻", "紫微", "失物寻人"):
                pref = DEDICATED_PREFIX.get(shufa, "")
                ck(f"{shufa} 有专属语义组件",
                   rep["art_blocks"] > 0 or (bool(pref) and f'class="{pref}' in rendered[shufa]),
                   str(rep["art_kinds"]))
            ck(f"{shufa} 无裸露 ul/ol", not rep["plain_lists"], str(rep["plain_lists"][:2]))

        print("[防漂移] 未知术法 / 缺章节紫微仍能兜底")
        drift_html = """<!doctype html><html><head><meta charset="utf-8"><style></style></head>
        <body data-shufa="unknown"><div class="page">
        <h2><span class="h2-t">测试章</span></h2>
        <h3 class="source-sub"><span class="h3-t">混沌结构</span></h3>
        <ul><li><b>确定（可复算）</b>：可复算的事实</li><li><b>不确定（流派）</b>：存疑项</li></ul>
        <table><thead><tr><th>项</th><th>值</th></tr></thead><tbody><tr><td>A</td><td>B</td></tr></tbody></table>
        </div></body></html>"""
        out = report_atlas.apply(drift_html, shufa="unknown")
        rep = report_art.audit(out)
        ck("未知术法：无裸列表", not rep["plain_lists"], str(rep["plain_lists"]))
        ck("未知术法：裸表已包装", not rep["bare_tables"], str(rep["bare_tables"]))
        ck("未知术法：Art 层已注入", rep["css_has_art"] and rep["art_blocks"] >= 2,
           str(rep["art_kinds"]))

        zw_drift = """<!doctype html><html><head><meta charset="utf-8"><style></style></head>
        <body data-shufa="ziwei"><div class="page">
        <h2><span class="h2-t">盘面</span></h2>
        <h3 class="source-sub"><span class="h3-t">改了编号的紫微章节</span></h3>
        <ul><li><b>反例（什么时候算我错）</b>：如果盘面数据错了，这条不成立。</li></ul>
        </div></body></html>"""
        import io as _io
        _old = sys.stderr
        sys.stderr = _io.StringIO()
        try:
            out2 = report_atlas.apply(zw_drift, shufa="ziwei")
        finally:
            sys.stderr = _old
        rep2 = report_art.audit(out2)
        ck("紫微缺章节不抛异常且 Art 兜底", rep2["ok"] and rep2["art_blocks"] >= 1,
           str(rep2))

        ck("审计器能识别裸列表", bool(report_art.audit(drift_html)["plain_lists"]))

        print("[未来覆盖] 全块型压力底稿（不限当前厚解读写法）")
        stress_md = """# 压力测试 · 全块型底稿

## ① 盘面事实

### 1.1 盘图

```text
┌──┬──┐
│值│符│
└──┴──┘
```

| 项 | 值 |
|---|---|
| 用神 | 生门 |
| 落宫 | 兑7 |

| 优先级 | 方位 | 依据 |
|---|---|---|
| 1 | 正东 | 生门为吉 |

**用神**：`rules.xiaoliuren` 依 F12，脚本 bug、源码自注，起盘参数 --json。
> 「天地定位」——《易》

- 确定（可复算）：盘面事实
- 不确定（流派）：口径存疑
- 矛盾（信号冲突）：
- 一处冲突

## ② 结论摘要

七级评级：中平（58/100）

**为什么不是中上**：差在生门受制。

- 为什么不是「中上」（上一档）：差在两处。
- 兜底的是月令。

## ③ 行动建议

- 趋吉：向东行
- 避凶：勿南行

## ④ 风险边界

- 反例（什么时候算我错）：如果盘面不符。
"""
        for sf in ("奇门", "紫微"):
            try:
                _m4, h4 = report_adapter.emit(sf, stress_md, os.path.join(tmp, "stress_" + sf))
                rep4 = report_art.audit(open(h4, encoding="utf-8").read())
                ck(f"压力底稿（{sf}）审计通过", rep4["ok"],
                   f"leaks={rep4['leaks']} lists={rep4['plain_lists']} tables={rep4['bare_tables']} "
                   f"uncovered={rep4['uncovered_blocks']} fallback={rep4['fallback_blocks']}")
                h4_html = open(h4, encoding="utf-8").read()
                sem_ok = rep4["art_blocks"] >= 2 or (sf == "奇门" and ('class="qm-' in h4_html or rep4["art_blocks"] >= 2))
                ck(f"压力底稿（{sf}）有语义组件", sem_ok, str(rep4["art_kinds"]))
            except Exception as exc:  # noqa: BLE001
                ck(f"压力底稿（{sf}）渲染不抛异常", False, f"{type(exc).__name__}: {exc}")

        print("[未来覆盖] 章节编号整体漂移（专属编号全失配）")
        try:
            src_mei = open(os.path.join(ROOT, "examples", "厚解读", "02_梅花_厚解读.md"), encoding="utf-8").read()
            drifted = re.sub(r"(?m)^###\s+\d+\.(\d+)", r"### 9.\1", src_mei)
            import io as _io2
            _old2, sys.stderr = sys.stderr, _io2.StringIO()
            try:
                _m5, h5 = report_adapter.emit("梅花", drifted, os.path.join(tmp, "drift_meihua"))
            finally:
                sys.stderr = _old2
            rep5 = report_art.audit(open(h5, encoding="utf-8").read())
            ck("章节编号漂移后仍审计通过", rep5["ok"],
               f"leaks={rep5['leaks']} lists={rep5['plain_lists']} tables={rep5['bare_tables']} "
               f"uncovered={rep5['uncovered_blocks']} fallback={rep5['fallback_blocks']}")
        except Exception as exc:  # noqa: BLE001
            ck("章节编号漂移后不抛异常", False, f"{type(exc).__name__}: {exc}")

        print("[未来覆盖] 通用块库（旧 payload / 专题分支块）全部有样式")
        generic_html = """<!doctype html><html><head><meta charset="utf-8"><style></style></head>
        <body data-shufa="qita"><div class="page">
        <h2><span class="h2-t">通用块</span></h2>
        <aside class="notice"><h3>提示</h3><p>一条提示</p></aside>
        <section class="feature-group"><h3>专题</h3><div class="feature-items"><article class="feature-item"><header><strong>标题</strong></header><p>说明</p></article></div></section>
        <section class="reasoning-panel"><div class="reasoning-head"><b>综合结论</b><span>中</span></div><div class="reasoning-items"><article class="reasoning-item"><header><b>段</b></header><p>说明</p></article></div></section>
        <div class="summary-lead">摘要</div><div class="summary-grid"><div class="summary-card"><span class="k">项</span><span class="v">值</span></div></div>
        <div class="score-grid"><div class="score-card"><header><b>维度</b><span>8</span></header><p>说明</p></div></div>
        <div class="chain-flow"><div class="chain-step"><span class="chain-index">01</span><span class="chain-text">步骤</span></div></div>
        <div class="luck-block"><h3>运程</h3><div class="luck-cycle"><span>初中末</span></div></div>
        <div class="meta-grid"><div class="meta-cell"><span class="k">项</span><span class="v">值</span></div></div>
        <div class="natal-chart"><div class="natal-pillar"><div class="pillar-label">年</div><div class="ganzhi">甲子</div></div></div>
        <div class="meter-block"><h3>强度</h3><div class="meter-grid"><div class="meter"><div class="meter-head"><b>旺</b><span>80%</span></div><div class="meter-track"><span class="meter-fill" style="width:80%"></span></div></div></div></div>
        <div class="extra-sec">补充说明</div>
        <pre class="source-pre">字符画</pre>
        <details class="source-data"><summary>校验数据</summary><pre>a: 1</pre></details>
        <div class="card"><b>1.</b> 断语<span class="ev">依据</span></div>
        <div class="seg"><b>段</b>说明</div>
        <div class="hl"><ol class="buy-ok"><li>一句</li></ol></div>
        <div class="step">今日一步</div>
        <div class="warn">提醒</div>
        <div class="win"><div class="win-h"><b>窗口</b></div></div>
        </div></body></html>"""
        out6 = report_atlas.apply(generic_html, shufa="qita")
        rep6 = report_art.audit(out6)
        ck("通用块库审计通过", rep6["ok"], str({k: rep6[k] for k in ("leaks", "uncovered_blocks", "fallback_blocks")}))
        css6 = report_mod._CSS + "\n" + "\n".join(
            s.get_text() for s in BeautifulSoup(out6, "html.parser").find_all("style"))
        need_css = ["notice", "feature-group", "reasoning-panel", "summary-grid", "score-grid",
                    "chain-flow", "luck-block", "meta-grid", "natal-chart", "meter-block",
                    "extra-sec", "source-pre", "source-data", "card", "seg", "hl", "step", "warn", "win"]
        miss_css = [c for c in need_css if f".{c}" not in css6]
        ck("通用块库样式齐全", not miss_css, str(miss_css))

        print("[设计契约] 视觉规则由 Art 层统一注入（防跨报告漂移）")
        contract = {
            "语义色令牌": "--ochre:",
            "标签胶囊底色": "background:var(--lps)",
            "标签按语义词着色": '[data-k*="白话"]',
            "标签分歧色": '[data-k*="分歧"]',
            "导语段配色": "body .lead-p{",
            "卦谱并入同一网格": "yao-row{display:contents",
            "世应小印": "yao-pos::after",
            "时间轴均分列": "zwf-grid{display:flex",
            "引文无底色块": "art-quote{background:transparent",
        }
        for _fn, shufa in CASES:
            css = report_art.ART_CSS
            miss = [k for k, token in contract.items() if token not in css and token not in rendered[shufa]]
            ck(f"{shufa} 设计契约齐全", not miss, str(miss))
            ck(f"{shufa} 注入 Art 设计层", "--ochre:" in rendered[shufa])

        # —— 紫微报告最低标准（以后紫微产出不得低于 examples/html/07_紫微.html、07_紫薇02样例.html）——
        zw_html = rendered.get("紫微", "")
        zw_body = zw_html[zw_html.find("</style>"):] if "</style>" in zw_html else zw_html
        zw_need = ("pn-ziwei", "zw-gloss", "zw-palaces", "zw-huaflow", "zw-flying",
                   "zw-geju", "zw-daxian", "zw-impact", "zw-scores", "zw-six",
                   "zw-skeleton", "zw-gates", "zw-actions", "zw-years", "zw-retro",
                   "zw-future", "zw-board", "art-diverge", "bh-summary",
                   "art-quote", "art-note-line")
        zw_miss = [c for c in zw_need
                   if not re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', zw_body)]
        zw_bad = [c for c in ("at-mosaic", "at-dossiers", "art-ledger--conditions",
                              "chart-cols", "ch-grid", "art-fallback")
                  if re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', zw_body)]
        ck("紫微 金标最低标准（专属图鉴齐全 + 零通用兜底）", not zw_miss and not zw_bad,
           f"缺 {zw_miss} / 兜底 {zw_bad}")

        # —— 金标同款「趋吉避凶 / 风险边界」最低标准（2026-12-17）——
        # 18 份非金标术法必须与 06_八字 / 07_紫微 金标同构：
        #   趋吉盘(art-board--ji) + 避凶盘(art-board--bi) + 白话总结(bh-summary) + 一小步(step-line)
        #   独立 H2「风险边界」= verdict-card.art-vc-plain + art-note-line；
        #   且不得用白色 ::after 补丁格掩盖网格空白。
        layout_need = ("art-board--ji", "art-board--bi", "bh-summary", "step-line",
                       "verdict-card", "art-note-line")
        for _fn, shufa in CASES:
            if shufa in ("八字", "紫微"):
                continue
            html = rendered.get(shufa, "")
            body = html[html.find("</style>"):] if "</style>" in html else html
            miss = [c for c in layout_need
                    if not re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', body)]
            css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S))
            white_patch = len(re.findall(
                r"::after\s*\{[^}]*content\s*:\s*[\"']\s*[\"'][^}]*background\s*:\s*(?:#fff|#FFF|white)",
                css))
            ck(f"{shufa} 金标同款趋吉避凶/风险边界", not miss, f"缺 {miss}")
            ck(f"{shufa} 无白色补丁格", white_patch == 0, f"白补丁 ×{white_patch}")

        # —— 第三轮重点图鉴排版守护（2026-12-17）——
        # 题头不得占格（根栅格首格）、判词卡成组、分段推理链、去嵌套重复标签
        def _soup_of(name):
            return BeautifulSoup(rendered.get(name, ""), "html.parser")

        def _css_flat(name):
            return re.sub(r"\s+", "", "\n".join(
                re.findall(r"<style[^>]*>(.*?)</style>", rendered.get(name, ""), re.S)))

        _tzs = _soup_of("投资占验")
        tzr = _tzs.select(".tz-reason")
        ck("投资占验 分段推理链（5 段判词卡）",
           bool(tzr) and len(tzr[0].select(":scope > h3")) == 5
           and len(tzr[0].select(":scope > .verdict-card")) == 5,
           f"reason={len(tzr)}")
        ck("投资占验 六术/五档卡片齐（7 术 · 5 档）",
           len(_tzs.select(".tz-six > .tz-sixc")) == 7
           and len(_tzs.select(".tz-windows > .tz-win")) == 5)
        ck("投资占验 七图鉴改账册式排版（六术/五档/三问/应期轴）",
           "body.tz-six>.tz-sixc{display:grid!important" in _css_flat("投资占验")
           and "body.tz-windows>.tz-win{display:grid!important" in _css_flat("投资占验")
           and "body.tz-qa>.tz-qac{display:grid!important" in _css_flat("投资占验")
           and "body.tz-nodes>.tz-node::before" in _css_flat("投资占验"))

        _zrs = _soup_of("择日")
        ck("择日 5.3 判词卡成组（题头改结论 + 置信行）",
           len(_zrs.select(".zr-vcard")) >= 2 and len(_zrs.select(".zr-conf")) >= 1
           and len(_zrs.select(".zr-vcard .zr-conf-k")) >= 1,
           f"vcard={len(_zrs.select('.zr-vcard'))}")
        ck("择日 候选日/口径对撞/四家根容器回 block",
           "body.zr-cands,body.zr-clash,body.zr-schools{display:block!important}" in _css_flat("择日"))
        ck("择日 神煞来源三列铺满 15 条（无末格空格）",
           len(_zrs.select(".zr-src-grid > .zr-src")) == 15
           and "body.zr-src-grid>.zr-src:last-child:nth-child(odd){grid-column:auto!important}"
           in _css_flat("择日"))
        ck("择日 at-cert 状态签置顶",
           "flex-direction:column-reverse!important" in _css_flat("择日"))

        _jks = _soup_of("金口诀")
        nested_b = [1 for hb in _jks.select(".jk-cands .jk-cand header b") if hb.find("b")]
        ck("金口诀 应期四候选无嵌套 b", not nested_b, f"嵌套 {len(nested_b)}")
        ck("金口诀 应期候选无内联样式残留",
           not [i for i in _jks.select(".jk-cands .jk-cand-how i") if i.has_attr("style")])
        ck("金口诀 四维三态签 + 用爻方章",
           len(_jks.select(".jk-xc.jk-xc-ok")) >= 1
           and len(_jks.select(".jk-xc.jk-xc-warn")) >= 1
           and len(_jks.select(".jk-xc.jk-xc-unknown")) >= 1
           and bool(_jks.select_one(".jk-yong .jk-yc.yong .jk-yc-tag")))
        ck("金口诀 四维交叉验证九宫核验板（题签 + 朱印 + 九牌）",
           bool(_jks.select_one(".jk-cross .jk-xc-grid > .jk-xc-hero"))
           and bool(_jks.select_one(".jk-xc-hero .jk-xc-seal"))
           and len(_jks.select(".jk-xc-hero .jk-xc-key")) == 3
           and len(_jks.select(".jk-cross .jk-xc-grid > article.jk-xc")) == 9
           and _jks.select_one(".jk-xc-hero .t-total b") is not None
           and _jks.select_one(".jk-xc-hero .t-total b").get_text(strip=True) == "9"
           and "grid-template-columns:44mmrepeat(3,minmax(0,1fr))" in _css_flat("金口诀"))
        ck("金口诀 确定性清单（三段鉴别证书 + 题头 + 竖排方章）",
           bool(_jks.select_one(".at-cert.jk-cert > .jk-cap"))
           and len(_jks.select(".at-cert.jk-cert > .ac-item")) == 3
           and "counter-increment:jkcert" in _css_flat("金口诀")
           and "writing-mode:vertical-rl" in _css_flat("金口诀"))
        ck("金口诀 用爻取法/题头不占格",
           "body.jk-yong>.jk-cap{grid-column:1/-1!important" in _css_flat("金口诀"))

        _xls = _soup_of("小六壬")
        _xlc = _css_flat("小六壬")
        ck("小六壬 盘脚注改图注账册（无小方块 span）",
           bool(_xls.select_one("figure.xl-pan .pan-foot.xl-foot .xl-ft-notes"))
           and len(_xls.select("figure.xl-pan .pan-foot > span")) == 0
           and ".pan-footspan::before{display:none!important" in _xlc)
        ck("小六壬 分歧并列改合议·裁断谱（题签 + 分叉括线说栏 + 朱印判词）",
           len(_xls.select(".xl-diverge .xl-dv .xl-dv-meta .xl-dv-no")) >= 2
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-meta .xl-dv-title")) >= 2
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-mid .xl-dv-voices .xl-dv-voice")) >= 4
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-voice .xl-dv-wire.l")) >= 4
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-voice .xl-dv-wire.r")) >= 4
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-lane .xl-dv-k")) >= 4
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-lane .xl-dv-txt")) >= 4
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-verdict .xl-dv-vhead .xl-dv-seal")) >= 1
           and len(_xls.select(".xl-diverge .xl-dv .xl-dv-verdict .xl-dv-vtext")) >= 1
           and "grid-template-columns:44mmminmax(0,1fr)54mm!important" in _xlc
           and "--wire:#B9BFB8" in _xlc)
        ck("小六壬 取舍理由判·取·校权衡谱",
           len(_xls.select(".xl-reasons .xl-rs-row .xl-rs-mark")) >= 2
           and ".xl-rs-row::before{display:none!important;content:none!important}" in _xlc
           and "grid-template-columns:58mmminmax(0,1fr)!important" in _xlc)
        ck("小六壬 盘图读法改图谱（六宫环 + 符号签 + 三注）",
           len(_xls.select(".xl-legend .xl-lg-ring .xl-lg-node")) == 6
           and len(_xls.select(".xl-legend .xl-lg-ring .xl-lg-node.hit")) >= 1
           and len(_xls.select(".xl-legend .xl-lg-legend .xl-lg-sym")) >= 4
           and len(_xls.select(".xl-legend .xl-lg-notes > .xl-lg")) == 3
           and len(_xls.select(".xl-lg-notes .xl-lg-mark")) == 3)
        ck("小六壬 三步掐指改路径谱（节点 + 落宫牌 + 数位格 + 数步链）",
           len(_xls.select(".xl-steps .xl-step .xl-step-node")) == 3
           and len(_xls.select(".xl-steps .xl-step .xl-step-medal")) == 3
           and len(_xls.select(".xl-steps .xl-step-meta .xl-step-mf")) >= 6
           and len(_xls.select(".xl-steps .xl-step-toks .xl-tok")) >= 20
           and len(_xls.select(".xl-steps .xl-step-toks .xl-tok.hit")) == 3)
        ck("小六壬 缺项口径未落谱 + 取舍理由判取校权衡谱",
           len(_xls.select(".xl-gaps .xl-gap-strip .xl-gap-chip")) >= 1
           and len(_xls.select(".xl-gaps .xl-gap-strip .xl-gap-neq")) == 1
           and len(_xls.select(".xl-reasons .xl-rs-main .xl-rs-mark")) >= 1
           and len(_xls.select(".xl-reasons .xl-rs-half .xl-rs-mark")) >= 1
           and ".xl-rs-row.xl-rs-half::before" in _xlc)
        ck("小六壬 档案条目表→图（异文校勘谱 / 链点检 / 裁决牌）",
           "grid-template-columns:15mmminmax(0,1fr)!important" in _xlc
           and ".xl-dcl-rail{display:flex!important" in _xlc
           and ".xl-dcl-no::after" in _xlc
           and "grid-template-columns:minmax(0,1fr)11mmminmax(0,1fr)!important" in _xlc
           and 'content:"对"!important' in _xlc
           and "grid-template-columns:17mmminmax(0,1fr)!important" in _xlc
           and ".xl-ds-clash.xl-ds-verdict{display:grid!important" in _xlc
           and ".xl-ds-mesh{display:grid!important" in _xlc
           and ".xl-ds-sum{display:flex!important" in _xlc)
        ck("小六壬 确定性标注改三鉴谱（朱印题头 + 配比尺 + 竖排方章 + 水印）",
           len(_xls.select(".at-cert.xl-cert > .xl-cert-cap .xl-cert-seal")) == 1
           and len(_xls.select(".at-cert.xl-cert > .xl-cert-scale i")) == 3
           and len(_xls.select(".at-cert.xl-cert > .xl-cert-sec")) == 3
           and len(_xls.select(".xl-cert-sec .xl-cert-vseal")) >= 3
           and "writing-mode:vertical-rl!important" in _xlc
           and "content:attr(data-wm)!important" in _xlc)
        ck("小六壬 影响标签六档实心配色 + 补齐 --blue 令牌",
           ".xl-iw-tag.xl-tg-decide{background:var(--fox-deep)!important" in _xlc
           and ".xl-iw-tag.xl-tg-revise{background:var(--jade-deep)!important" in _xlc
           and ".xl-iw-tag.xl-tg-scale{background:var(--blue)!important" in _xlc
           and "--blue:#3A6C97" in _xlc)

        _tys = _soup_of("太乙神数")
        ck("太乙 病药对治题头整行 + 断法规则收签",
           bool(_tys.select(".ty-cure-note"))
           and "body.ty-cures>.ty-cap{grid-column:1/-1!important" in _css_flat("太乙神数"))
        ck("太乙 病药实心方章 + 四笺编号",
           len(_tys.select(".ty-cures .ty-cure .ty-bing i")) == 4
           and "counter-increment:tycure" in _css_flat("太乙神数"))

        # —— 六爻 旺衰七查图谱：任意张数自适应（偶段成对收尾 / 奇卡 3 列横排压轴 / 行等分 + 综合贴底）——
        _lys = _soup_of("六爻")
        _lyw = _lys.select_one(".ly-strength")
        _lyc = _lys.select(".ly-strength > article.ly-str")
        _lycss = _css_flat("六爻")
        ck("六爻 旺衰七查自适应任意张数（偶段成对 / 奇卡横排压轴）",
           _lyw is not None and len(_lyc) == 6
           and "ly-str-even" in (_lyw.get("class") or [])
           and "grid-template-columns:repeat(3,minmax(0,1fr))!important" in _lycss
           and "body.ly-strength.ly-str-odd>.ly-str:last-of-type>header{grid-column:1/-1!important"
           in _lycss
           and "flex:11auto!important" in _lycss
           and "margin-top:auto!important" in _lycss,
           f"wrap={_lyw.get('class') if _lyw else None} cards={len(_lyc)}")
        ck("六爻 旺衰七查奇数张补满（5 卡盘末卡整行不进 2 列）",
           "ly-str-odd" in _lycss and "ly-str-even" in _lycss
           and "ly-str-single" in _lycss)

        # —— 大六壬 v5/v6 视觉重做：课盘棋盘 / 十二宫环盘 / 传案牍 / 三鉴镜台 / 宗门谱 / 匾额格局志 / 批注笺 / 订正牍 / 并议牌 ——
        _dls = _soup_of("大六壬")
        _dlcss = _css_flat("大六壬")
        _dlring = _dls.select_one(".lj-plate-wrap .lj-ring")
        _dlcerts = _dls.select(".at-cert.lj-cert6")
        ck("大六壬 课盘改四课棋盘×三传链（lj-board）",
           bool(_dls.select_one("figure.lj-pan[data-ljv='5'] .lj-board"))
           and len(_dls.select("figure.lj-pan .lj-board .lj-bd-k")) == 4
           and len(_dls.select("figure.lj-pan .lj-board .lj-bd-chain .lj-bd-node")) == 3
           and bool(_dls.select_one("figure.lj-pan .lj-board .lj-bd-foot .lj-bd-chip"))
           and len(_dls.select("figure.lj-pan .lj-board .lj-bd-shen i.wx")) >= 8
           and "ch-panel" not in str(_dls.select_one("figure.lj-pan"))
           and ".lj-bd-k.first{background:#FDF8F4!important" in _dlcss)
        ck("大六壬 天地盘改十二宫环盘（lj-ring）",
           _dlring is not None and len(_dlring.select(".lj-pal")) == 12
           and bool(_dlring.select_one(".lj-ring-core"))
           and len(_dlring.select(".lj-pal .lj-pal-god")) == 12
           and len(_dlring.select(".lj-pal .lj-pal-di")) == 12
           and "grid-template-columns:repeat(4,minmax(0,1fr))!important" in _dlcss)
        ck("大六壬 排盘五行染色（学金标五行三色 + 天将吉凶色）",
           len(_dls.select("figure.lj-pan .lj-board .lj-bd-shen[class*='wx-']")) >= 8
           and len(_dls.select("figure.lj-pan .lj-board .lj-bd-node[class*='wx-']")) == 3
           and len(_dls.select("figure.lj-pan .lj-board .lj-bd-god.ji, figure.lj-pan .lj-board .lj-bd-god.xiong")) >= 1
           and len(_dls.select(".lj-four .lj-ke .lj-shen[class*='wx-']")) >= 8
           and len(_dls.select(".lj-four .lj-ke .lj-ke-jiang.ji, .lj-four .lj-ke .lj-ke-jiang.xiong")) >= 4
           and len(_dls.select(".lj-ring .lj-pal[class*='wx-']")) == 12
           and len(_dls.select(".lj-ring .lj-pal-god.ji, .lj-ring .lj-pal-god.xiong")) >= 6
           and len(_dls.select(".lj-ring-legend .rl-wx i")) == 5
           and "body.wx-jin{--wxc:var(--wx-jin-c);--wxs:var(--wx-jin-s);--wxb:var(--wx-jin-b)}" in _dlcss
           and ".lj-bd-shen.up{background:var(--wxs" in _dlcss
           and "linear-gradient(90deg,#FCFAF6" in _dlcss)
        ck("大六壬 三传详案改传案牍（ljcd6 · 竖签 + 水印 + 朱批）",
           len(_dls.select(".lj-chuan-detail.ljcd6")) == 3
           and len(_dls.select(".ljcd6-shell .ljcd6-rail .ljcd6-seal")) == 3
           and len(_dls.select(".ljcd6-shell .ljcd6-main .ljcd6-wm")) == 3
           and len(_dls.select(".ljcd6-list .ljcd6-row")) >= 9
           and len(_dls.select(".ljcd6-row.concl")) >= 2
           and "grid-template-columns:21mmminmax(0,1fr)!important" in _dlcss)
        ck("大六壬 确定性标注改三鉴长卷（lj-cert8 横带式）",
           len(_dls.select(".at-cert.lj-cert.lj-cert8")) == 1
           and len(_dlcerts[0].select(".ljc8-head .ljc8-legend span")) >= 2
           and len(_dlcerts[0].select(".ljc8-bands .ljc8-band")) >= 2
           and len(_dlcerts[0].select(".ljc8-band .ljc8-rail .ljc8-kseal")) >= 2
           and len(_dlcerts[0].select(".ljc8-band .ljc8-items .ljc8-it")) >= 3
           and len(_dlcerts[0].select(".ljc8-it .ljc8-it-h .ljc8-no")) >= 3
           and "grid-template-columns:33mmminmax(0,1fr)!important" in _dlcss
           and "grid-template-columns:repeat(2,minmax(0,1fr))!important" in _dlcss
           and not _dls.select(".at-cert .ljc6-cols"))
        ck("大六壬 课体逐门判定改宗门谱（成课牌 + 余门录门目疏录）",
           len(_dls.select(".lj-gates.ljgt6.ljgt8")) == 1
           and len(_dls.select(".ljgt6-ok .ljgt6-okgrid .ljgt6-card")) >= 1
           and len(_dls.select(".ljgt6-off.ljgt8-off .ljgt6-offlist.ljgt8-list .ljgt8-erow")) >= 5
           and len(_dls.select(".ljgt8-erow .ljgt8-eb .ljgt8-eh b")) >= 5
           and len(_dls.select(".ljgt8-erow .ljgt8-eb .ljgt8-cond")) >= 5
           and len(_dls.select(".ljgt8-erow .ljgt8-eb .ljgt8-why")) >= 5
           and "column-gap:9mm!important" in _dlcss
           and not _dls.select(".ljgt7-tbl"))
        ck("大六壬 课体神煞改格局志（ljsg7 纸本档案条）",
           bool(_dls.select_one(".lj-signs.ljsg7 .ljsg7-head .ljsg7-seal"))
           and bool(_dls.select_one(".lj-signs.ljsg7 .ljsg7-lead .ljsg7-lead-t b"))
           and len(_dls.select(".ljsg7 .ljsg7-grid .ljsg7-item")) >= 4
           and len(_dls.select(".ljsg7 .ljsg7-keys .ljsg7-item.key")) >= 1
           and len(_dls.select(".ljsg7 .ljsg7-item .ljsg7-k i")) >= 4
           and not _dls.select(".lj-signs.ljsg6"))
        ck("大六壬 应期观察改刻漏谱（ljtm6）",
           bool(_dls.select_one(".lj-timing.ljtm6 .ljtm6-head .ljtm6-hb b"))
           and len(_dls.select(".ljtm6 .ljtm6-list .ljtm6-row")) >= 4
           and len(_dls.select(".ljtm6-row .ljtm6-no")) >= 4
           and len(_dls.select(".ljtm6-row.mute .ljtm6-seal")) >= 1
           and len(_dls.select(".ljtm6-row .ljtm6-node")) >= 4)
        ck("大六壬 批注笺 + 三传订正牍 + 方案并议牌（ljnt6 / ljcr6 / ljdb6）",
           len(_dls.select(".lj-notes.ljnt6 .ljnt6-list .ljnt6-item")) >= 3
           and len(_dls.select(".lj-notes.ljnt6 .ljnt6-item .ljnt6-rail .ljnt6-no")) >= 3
           and len(_dls.select(".lj-correct.ljcr6 .ljcr6-list .ljcr6-row")) >= 3
           and "body.ljdb6-grid.cols-2.ljdb6-card:first-child::after" in _dlcss
           and len(_dls.select(".lj-debate .ljdb6-grid .ljdb6-card")) >= 2
           and len(_dls.select(".lj-debate .ljdb6-card .ljdb6-alpha")) >= 2
           and not _dls.select(".at-options:not(.lj-debate),.at-dossiers:not(.lj-debate):not(.lj-lookup)"))
        # —— 六爻 / 梅花 / 小六壬 v3 色彩升级：学金标五行三色令牌 + 暖纸层次 + 语义色 ——
        _lyc, _lyccss = _soup_of("六爻"), _css_flat("六爻")
        ck("六爻 五行染色 + 世应暖纸/青玉 + 六神五行",
           len(_lyc.select(".yao-chart .yao-lq[class*='wx-']")) >= 6
           and len(_lyc.select(".yao-chart .yao-shen[class*='wx-']")) >= 6
           and len(_lyc.select(".ly-lrow .ly-ls[class*='wx-']")) >= 6
           and len(_lyc.select(".ly-lrow .ly-main em[class*='wx-']")) >= 6
           and len(_lyc.select(".ly-five[class*='wx-']")) >= 3
           and "body.wx-jin{--wxc:var(--wx-jin-c);--wxs:var(--wx-jin-s);--wxb:var(--wx-jin-b)}" in _lyccss
           and ".yao-shen::before{" in _lyccss
           and ".yao-row.shiy{background:linear-gradient(90deg,#FDF7F0" in _lyccss)
        ck("六爻 卦象五行着色（爻画按纳甲地支五行 / 卦象眼本卦变卦 / 卦名五色）",
           len(_lyc.select(".yao-chart .yao-glyph[class*='wx-']")) == 6
           and len(_lyc.select(".ly-lrow .ly-line-glyph[class*='wx-']")) == 6
           and len(_lyc.select(".ly-hero .ly-hex-yao[class*='wx-']")) >= 12
           and len(_lyc.select(".ly-hero .ly-hex-panel[class*='wx-']")) == 2
           and ".ly-hex-yao.yin{background:linear-gradient(90deg,var(--wxc" in _lyccss
           and ".yao-glyphi{background:var(--wxc" in _lyccss)
        _mhc, _mhccss = _soup_of("梅花"), _css_flat("梅花")
        ck("梅花 五行染卦（五卦盘 / 五卦全字段 / 体用 / 体党用党）",
           len(_mhc.select(".mh-pan .g5-cell[class*='wx-']")) == 5
           and len(_mhc.select(".mh-pan .g5-cell[class*='wx2-']")) == 5
           and len(_mhc.select(".mh-hex[class*='wx-']")) >= 5
           and len(_mhc.select(".mh-tiyong .mh-side[class*='wx-']")) == 2
           and len(_mhc.select(".mh-camp-grid .mh-ci[class*='wx-']")) >= 4
           and "body.wx2-jin{--wx2c:var(--wx-jin-c);--wx2s:var(--wx-jin-s);--wx2b:var(--wx-jin-b)}" in _mhccss
           and ".mh-pan.g5-cell.pn-yaoi:nth-child(-n+3)b{background:var(--wxc" in _mhccss
           and ".mh-pan.g5-cell.key.g5-hero{color:var(--wxc" in _mhccss
           and "body.mh-hex:first-child.mh-hex-name{color:var(--wxc" in _mhccss
           and ".mh-hex.mh-hex:first-of-type.mh-hex-name{color:var(--wxc,#1C1916)" in _mhccss
           and "--wxc:#2C6EB3!important" in _mhccss
           and "--wxc:#8A4A20!important" in _mhccss
           and "--wxc:#D6A21A!important" in _mhccss
           and len(_mhc.select(".mh-pan .mh-wx-legend span")) == 5)
        _tri_ok = False
        try:
            from util.atlas_ext import meihua as _mhm
            _tri_ok = (_mhm._TRI_WX.get("离") == "huo" and _mhm._TRI_WX.get("離") == "huo"
                       and _mhm._TRI_WX.get("兑") == "jin" and _mhm._TRI_WX.get("乾") == "jin"
                       and _mhm._TRI_WX.get("震") == "mu" and _mhm._TRI_WX.get("巽") == "mu"
                       and _mhm._TRI_WX.get("坎") == "shui" and _mhm._TRI_WX.get("坤") == "tu"
                       and _mhm._TRI_WX.get("艮") == "tu")
        except Exception:
            _tri_ok = False
        ck("梅花 八卦五行映射正确（离→火，不再误染成金/黄）", _tri_ok)
        _xlc, _xlccss = _soup_of("小六壬"), _css_flat("小六壬")
        ck("小六壬 六宫环/卡片全五行三色 + 暖纸层次",
           len(_xlc.select(".xl-orbit .xl-on[class*='xl-wx-']")) == 6
           and len(_xlc.select(".xl-cards .xl-card[class*='xl-wx-']")) == 6
           and "linear-gradient(180deg,#fff0,var(--wx-w" in _xlccss
           and "border-top:2ptsolidvar(--wx-c" in _xlccss
           and "body.xl-card.hit{background:linear-gradient(180deg,#FFFDF9" in _xlccss)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    if FAILS:
        print(f"失败 {len(FAILS)} 项：", "；".join(FAILS[:8]))
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
