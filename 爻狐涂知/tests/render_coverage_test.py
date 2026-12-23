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
import hashlib
import io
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
from util import atlas_ext, css_clean, design_system, report_adapter, report_atlas, report_art, report as report_mod  # noqa: E402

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
    cache_dir = os.environ.get("YAOHU_RENDER_CACHE") or os.path.join(
        tempfile.gettempdir(), "yaohu_render_cache")
    # 代码指纹：渲染代码/规则一改，缓存自动失效（只缓存 HTML，断言每次照跑）
    _mt = []
    for _base in (os.path.join(ROOT, "scripts", "libs", "util"), os.path.join(ROOT, "scripts")):
        for _dp, _dn, _fns in os.walk(_base):
            for _fn in _fns:
                if _fn.endswith(".py"):
                    try:
                        _mt.append("%s:%s" % (_fn, os.path.getmtime(os.path.join(_dp, _fn))))
                    except OSError:
                        pass
    code_sig = hashlib.sha1(",".join(sorted(_mt)).encode("utf-8")).hexdigest()[:10]
    try:
        print("[20 术] 厚解读底稿 → 报告")
        rendered = {}
        for fn, shufa in CASES:
            src = os.path.join(ROOT, "examples", "厚解读", fn)
            prefix = os.path.join(tmp, os.path.splitext(fn)[0] + "_" + shufa)
            err = io.StringIO()
            old = sys.stderr
            sys.stderr = err
            h = ""
            try:
                _key = hashlib.sha1(
                    (code_sig + "\n" + shufa + "\n" + open(src, encoding="utf-8").read()
                     ).encode("utf-8")).hexdigest()[:16]
                cached = os.path.join(cache_dir, _key + ".html")
                if os.path.exists(cached) and os.path.getsize(cached) > 200000:
                    h = cached
                    html = open(cached, encoding="utf-8").read()
                else:
                    _m, h = report_adapter.emit_from_source(shufa, src, prefix)
                    html = open(h, encoding="utf-8").read()
                    try:
                        os.makedirs(cache_dir, exist_ok=True)
                        with open(cached, "w", encoding="utf-8") as _cf:
                            _cf.write(html)
                    except OSError:
                        pass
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

        ck("全局线框治理：各术图鉴外框去左右侧框 CSS 已注入",
           "全局线框治理" in report_art.ART_CSS
           and "border-left:0!important;border-right:0!important" in report_art.ART_CSS
           and all("全局线框治理" in rendered[s] for s in ("六爻", "风水", "金口诀", "投资占验", "紫微", "其他")))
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
        _zrcss = _css_flat("择日")
        ck("择日 v5 典藏重设计 CSS 已注入（谱头墨印/留说笺/判词帖）",
           "择日v5典藏重设计" in _zrcss
           and "content:attr(data-seal)!important" in _zrcss
           and "content:\"留\"!important" in _zrcss)
        ck("择日 at-cert 三鉴录：征信头 + 竖排双框章 + 三类统计",
           len(_zrs.select(".at-cert .zr-cert-head .zr-cert-stats > span")) == 3
           and len(_zrs.select(".at-cert .ac-item .zr-cert-rail .ac-stamp")) == 3
           and len(_zrs.select(".at-cert .zr-cert-main[data-wm]")) == 3)
        ck("择日 盘图：十二时辰刻漏条 + 盘头五格 + 三列图注",
           len(_zrs.select(".zr-pan .zr-clock > .zr-ck")) == 12
           and len(_zrs.select(".zr-pan .zr-phead .zr-ph-f")) == 5
           and len(_zrs.select(".zr-pan .zr-pfoot .zr-pf")) == 3
           and all(c.select_one(".zr-ck-t") is not None for c in _zrs.select(".zr-pan .zr-clock > .zr-ck")))
        ck("择日 日课全量：四柱牌（干支分列）+ 历法 2+5 格",
           len(_zrs.select(".zr-dayu .zr-pillars .zr-pill .zr-gzpair")) == 4
           and len(_zrs.select(".zr-dayu .zr-dy-top > .zr-fact")) == 2
           and len(_zrs.select(".zr-dayu .zr-dy-five > .zr-fact")) == 5)
        ck("择日 时空四件：九宫方位谱 + 五件账",
           len(_zrs.select(".zr-four .zr-compass > .zr-cp-cell")) == 9
           and len(_zrs.select(".zr-four .zr-fc-list > .zr-fc")) == 5
           and len(_zrs.select(".zr-four .zr-dt")) >= 7)
        ck("择日 口径校准双轨对照 + 同/异裁定",
           len(_zrs.select(".zr-cal .zr-cal-card")) == 5
           and len(_zrs.select(".zr-cal .zr-cal-card.same .zr-cal-tag")) >= 1
           and len(_zrs.select(".zr-cal .zr-cal-card.diff .zr-cal-tag")) >= 1)
        ck("择日 评分瀑布账：盘头总分 + 9 行瀑布轨",
           len(_zrs.select(".zr-score .zr-sc-head .zr-sc-gauge")) == 1
           and len(_zrs.select(".zr-score .zr-srow")) == 9
           and all(s.has_attr("style") and "--a:" in s.get("style", "")
                   for s in _zrs.select(".zr-score .zr-srow .zr-wf")))
        ck("择日 层次精讲：五层净分徽章 + 两条边界辨证",
           len(_zrs.select(".zr-rubric .zr-rub-net")) >= 5
           and len(_zrs.select(".zr-rubric .zr-rub-asides .zr-rub.aside")) == 2)
        ck("择日 神煞签谱：勘验总览 + 吉/凶两谱 + 三列竖名签牌 15 张",
           len(_zrs.select(".zr-sources .zrs-ov .zrs-ov-c > span")) == 4
           and len(_zrs.select(".zr-sources .zrs-ov-bar > i")) == 4
           and len(_zrs.select(".zr-sources .zrs-plate")) == 2
           and len(_zrs.select(".zr-sources .zr-src-gh.zrs-ph .zrs-gseal")) == 2
           and len(_zrs.select(".zr-sources .zr-src-grid > .zr-src")) == 15
           and len(_zrs.select(".zr-sources .zr-src-h b")) == 15
           and len(_zrs.select(".zr-sources .zr-src-f.zrs-f-act")) == 15
           and "writing-mode:vertical-rl!important" in _zrcss
           and "body.zr-sources.zrs-ov-bar.zrs-t-good" in _zrcss)
        ck("择日 应期三笺 / 时辰取舍芯片 / 判词置信三档",
           len(_zrs.select(".zr-timing .zr-tm-date")) == 3
           and len(_zrs.select(".zr-window .zr-wch")) >= 3
           and len(_zrs.select(".zr-vcard .zr-conf-gauge")) >= 1)
        ck("择日 神煞签谱弹性网格（data-n 自适应任意张数铺满）",
           all(g.has_attr("data-n") for g in _zrs.select(".zr-sources .zr-src-grid"))
           and "flex-basis:calc(50%-1px)!important" in _zrcss
           and "flex-wrap:wrap!important" in _zrcss)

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
        _jkc = _css_flat("金口诀")
        ck("金口诀 四位式盘 4 列通栏 + 空马跨全行（无空格）",
           len(_jks.select(".jk-four > .jk-row")) == 4
           and bool(_jks.select_one(".jk-four > .jk-cap"))
           and bool(_jks.select_one(".jk-four > .jk-kongma"))
           and "body.jk-four.jk-panel{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important" in _jkc
           and "body.jk-four.jk-panel>.jk-kongma{grid-column:1/-1!important" in _jkc)
        ck("金口诀 四位式盘五行语义色 + 用爻章 + 长字缩排",
           [r.get("data-wx") for r in _jks.select(".jk-four .jk-row")] == ["木", "金", "木", "金"]
           and len(_jks.select(".jk-four .jk-row.yong")) == 2
           and bool(_jks.select_one(".jk-four .jk-row-char.jk-longchar"))
           and "body.jk-four.jk-panel>.jk-row.yong::after{content:\"用爻\"!important" in _jkc)
        ck("金口诀 旺相五栏弹性铺满（无 jk-fill 空格）+ 五行/状态标",
           len(_jks.select(".jk-wx > .jk-wxc")) == 5
           and len(_jks.select(".jk-wx .jk-wxc.jk-fill")) == 0
           and [(c.get("data-wx"), c.get("data-st")) for c in _jks.select(".jk-wx .jk-wxc")]
           == [("水", "wang"), ("木", "xiang"), ("火", "si"), ("土", "qiu"), ("金", "xiu")]
           and "body.jk-wx.jk-panel{display:flex!important;flex-wrap:wrap!important" in _jkc)
        ck("金口诀 四查账册 2×2 左题签轨 + 四语义色顶线 + 序号",
           len(_jks.select(".jk-void .jk-void-item")) == 4
           and len([i for i in _jks.select(".jk-void .jk-void-item")
                    if any(c.startswith("jk-v-") for c in (i.get("class") or []))]) == 4
           and "body.jk-void-item{position:relative!important;display:grid!important;grid-template-columns:21mmminmax(0,1fr)!important" in _jkc
           and "counter-increment:jkvoid!important" in _jkc
           and "content:counter(jkvoid,decimal-leading-zero)!important" in _jkc)
        ck("金口诀 v3 四位式盘：左四位立盘 + 右 SVG 生克图 + 盘面提要",
           bool(_jks.select_one(".jk-pan-v3 .jk-vp .jk-vp-stack"))
           and len(_jks.select(".jk-pan-v3 .jk-vt")) == 4
           and len(_jks.select(".jk-pan-v3 .jk-rel-svg .jk-rel-node")) == 4
           and len(_jks.select(".jk-pan-v3 .jk-rel-svg path[marker-end]")) >= 2
           and bool(_jks.select_one(".jk-pan-v3 .jk-pan-meta .jk-pm"))
           and bool(_jks.select_one(".jk-pan-v3 .jk-vt.yong")))
        ck("金口诀 v3 纸本白底 + 五动谱横行 + 生克账单列",
           "body.jk-cap{background:#fff!important" in _jkc
           and "body.jk-dongs.jk-dong{display:grid!important" in _jkc
           and "body.jk-ke.jk-panel{display:block!important;padding:0!important;background:#fff!important" in _jkc)
        ck("金口诀 v6 五动谱账册（表头 + 序号 + 汇总条）",
           bool(_jks.select_one(".jk-dongs .jk-dongs-head"))
           and bool(_jks.select_one(".jk-dongs .jk-dongs-foot"))
           and len([c for c in _jks.select(".jk-dongs .jk-dong")
                    if any(x in (c.get("class") or []) for x in ("ji", "xiong", "san", "qing"))]) >= 4)
        ck("金口诀 v6 生克账（关系箭头 + 单列铺满 + 无灰块）",
           len(_jks.select(".jk-ke .jk-kec")) >= 4
           and len(_jks.select(".jk-ke .jk-ke-rel")) >= 1
           and "grid-template-areas:\"hdrelmain\"!important" in _jkc)
        ck("金口诀 v6 应期候选（首选标注 + 2×2 牙版）",
           len(_jks.select(".jk-cands .jk-cand")) >= 2
           and len(_jks.select(".jk-cands .jk-cand.first")) == 1
           and bool(_jks.select_one(".jk-cands .jk-cand-rank"))
           and "body.jk-cands.jk-cand-rank" in _jkc)
        _xc_rows = _jks.select(".jk-xc-grid > article.jk-xc.jk-xc-row")
        ck("金口诀 v8 三径核验谱（谱头分布条 + 通栏六列谱表）",
           "body.jk-cross.jk-panel.jk-xc-grid{display:block!important;background:#fff!important;padding:0!important;gap:0!important" in _jkc
           and len(_xc_rows) >= 4
           and all(r.select_one(".jk-xc-no") is not None
                   and r.select_one(".jk-xcr-head b") is not None
                   and len(r.select(".jk-xc-lanes .jk-xc-lane")) == 3
                   and r.select_one(".jk-xc-verdict") is not None for r in _xc_rows)
           and bool(_jks.select_one(".jk-xc-hero .jk-xc-seal"))
           and len(_jks.select(".jk-xc-hero .jk-xc-key")) == 3
           and bool(_jks.select_one(".jk-xcr-cols"))
           and len(_jks.select(".jk-xc-hero .jk-xcr-bar span")) == 3
           and "jk-xcr-cols" in _jkc)
        ck("金口诀 v6 四查账（末项通栏，无灰块）",
           "body.jk-void-grid>.jk-void-item:last-child:nth-child(odd){grid-column:1/-1!important" in _jkc
           and "body.jk-pan-meta{display:flex!important" in _jkc)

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

        # —— v1.16 视觉层：v1.7–v1.15 新盘面字段 9 项专属组件（八类字段，紫微拆二）——
        print("[新字段视觉层] v1.7–v1.15 新盘面字段专属组件")
        _nf_reg = design_system.components()
        _nf_byid = {c["id"]: c for c in _nf_reg.get("components", [])}
        _nf_ids = ("bz-shensha", "zw-zashi", "zw-shier", "qz-dongwei", "ly-guati",
                   "lr-xundun", "xlr-zhangjue", "jkj-kongma", "fs-xk")
        for _cid in _nf_ids:
            ck("新字段组件已登记 " + _cid, bool(_nf_byid.get(_cid)))
        _nf_bp = {"bazi": "bz-shensha", "ziwei": "zw-zashi", "qizheng": "qz-dongwei",
                  "liuyao": "ly-guati", "daliuren": "lr-xundun", "xiaoliuren": "xlr-zhangjue",
                  "jinkoujue": "jkj-kongma", "fengshui": "fs-xk"}
        for _slug, _cid in _nf_bp.items():
            _bp = design_system.blueprint_for(_slug)
            ck(f"新字段组件 {_cid} 入 {_slug} 蓝图",
               _cid in (_bp.get("dedicatedComponents") or []))
        # 8 术真实样张（底稿已补新字段）：组件命中 + 必需部件 + 专属 CSS 隔离 + 死声明 0
        _nf_real = {
            "六爻": ("liuyao", ["ly-guati"], "CSS_LY_GUATI", "卦身"),
            "小六壬": ("xiaoliuren", ["xl-zhangjue"], "CSS_XL_ZHANGJUE", "口诀"),
            "大六壬": ("daliuren", ["lj-xundun"], "CSS_LJ_XUNDUN", "遁干"),
            "八字": ("bazi", ["bz-shensha"], "CSS_V2", "天乙贵人"),
            "紫微": ("ziwei", ["zw-zashi", "zw-shier"], "CSS_V2", "龙池"),
            "七政四余": ("qizheng", ["qz-dongwei"], "CSS_QZ_DONGWEI", "洞微"),
            "金口诀": ("jinkoujue", ["jk-kongma"], "CSS_JK_KONGMA", "驿马"),
            "风水": ("fengshui", ["fs-xk"], "CSS_FS_XK", "旺山旺向"),
        }
        for _art, (_slug, _cls_list, _css_attr, _needle) in _nf_real.items():
            _s = _soup_of(_art)
            _mod = atlas_ext.module_for(_slug)
            ck(f"{_art} 新字段专属模块 CSS 存在", _mod is not None and hasattr(_mod, _css_attr))
            _ncss = getattr(_mod, _css_attr, "") if _mod is not None else ""
            ck(f"{_art} 新字段 CSS 死声明为 0",
               css_clean.scan(_ncss).get("dead_decls_total") == 0,
               str(css_clean.scan(_ncss)))
            for _cls in _cls_list:
                _el = _s.select_one("." + _cls)
                ck(f"{_art} 真实样张产出 .{_cls}", _el is not None)
                if _el is None:
                    continue
                _comp = next((c for c in _nf_reg["components"] if c["rootClass"] == _cls), None)
                _miss = [p for p in (_comp or {}).get("requiredParts", [])
                         if not _el.select_one("." + p) and p not in (_el.get("class") or [])]
                ck(f"{_art} .{_cls} 必需部件齐全", not _miss, str(_miss))
                ck(f"{_art} .{_cls} 专属 CSS 已注入", f"body .{_cls}" in rendered.get(_art, ""))
                ck(f"{_art} .{_cls} 只生成一次", len(_s.select("." + _cls)) == 1)
            ck(f"{_art} 新字段组件内容回填（{_needle}）", _needle in rendered.get(_art, ""))
            if _art == "风水":
                _xk = _s.select_one(".fs-xk")
                ck("风水 玄空九宫满铺 9 格", _xk is not None and len(_xk.select(".fs-xk-cell")) == 9)
        # 六爻卦身谱（v1.16.6 纸本重做）：墨方印题头 / 五行方印 / 八阶卦位谱 / 卦体章 / 账条
        _lyg = _soup_of("六爻").select_one(".ly-guati")
        _lyg_css = getattr(atlas_ext.module_for("liuyao"), "CSS_LY_GUATI", "")
        ck("六爻 卦身谱：墨方「身」印 + 五行方印（地支五行着色 + 角章 + 伏注）",
           _lyg is not None
           and len(_lyg.select(".ly-gt-cap > .ly-gt-seal")) == 1
           and _lyg.select_one(".ly-gt-cap > .ly-gt-seal").get_text(strip=True) == "身"
           and len(_lyg.select(".ly-gt-hero-h > .ly-gt-k")) == 1
           and len(_lyg.select(".ly-gt-tile.hero.wx-mu .ly-gt-glyph b.big")) == 1
           and _lyg.select_one(".ly-gt-glyph b.big").get_text(strip=True) == "卯"
           and _lyg.select_one(".ly-gt-glyph em").get_text(strip=True) == "木"
           and len(_lyg.select(".ly-gt-note")) == 1
           and "body .ly-guati .ly-gt-tile.wx-mu .ly-gt-glyph" in _lyg_css)
        ck("六爻 卦身谱：卦位八阶谱（当前阶唯一亮标）+ 卦体章语义色 + 日冲账条",
           _lyg is not None
           and len(_lyg.select(".ly-gt-tile.gw .ly-gt-steps > span")) == 8
           and len(_lyg.select(".ly-gt-tile.gw .ly-gt-steps > span.cur")) == 1
           and _lyg.select_one(".ly-gt-steps > span.cur b").get_text(strip=True) == "四世"
           and _lyg.select_one(".ly-gt-tile.gw .ly-gt-val").get_text(strip=True) == "四世卦"
           and len(_lyg.select(".ly-gt-tile.gt .ly-gt-chip.chong")) == 1
           and len(_lyg.select(".ly-gt-foot .ly-gt-row")) >= 1
           and len(_lyg.select(".ly-gt-row .ly-gt-chip b")) >= 1
           and ".ly-gt-steps > span.cur > i" in _lyg_css
           and ".ly-gt-chip.chong" in _lyg_css
           and ".ly-gt-chip.he" in _lyg_css)
        # 变体样张重出 + 旧底稿反算兜底（_ly_guati_derive）：从卦象眼/卦体档案 DOM 调纳甲内核实算五值
        _old_src = os.path.join(ROOT, "tests", "fixtures", "01_六爻_水山蹇样例_厚解读.md")
        _old_md, _old_html = report_adapter.emit_from_source(
            "六爻", _old_src, os.path.join(tmp, "ly_legacy_guati"))
        _old_txt = open(_old_html, encoding="utf-8").read()
        _old_soup = BeautifulSoup(_old_txt, "html.parser")
        _old_lyg = _old_soup.select_one(".ly-guati")
        _dv = atlas_ext.module_for("liuyao")._ly_guati_derive(BeautifulSoup(_old_txt, "html.parser"))
        ck("六爻 变体样张出卦身谱 + DOM 反算兜底一致（水山蹇→四世卦 / 卦身卯 / 非冲非合 / 反吟无）",
           _old_lyg is not None
           and _old_lyg.select_one(".ly-gt-val") is not None
           and _old_lyg.select_one(".ly-gt-val").get_text(strip=True) == "四世卦"
           and _old_lyg.select_one(".ly-gt-steps > span.cur b").get_text(strip=True) == "四世"
           and _old_lyg.select_one(".ly-gt-glyph b.big").get_text(strip=True) == "卯"
           and "非六合非六冲" in _old_lyg.select_one(".ly-gt-tile.gt").get_text(" ", strip=True)
           and bool(_dv)
           and _dv.get("卦位") == "四世卦"
           and _dv.get("卦身", "").startswith("卯")
           and _dv.get("卦体") == "无（非六合非六冲）"
           and _dv.get("反吟伏吟") == "无"
           and len(_old_soup.select(".zwi-card")) >= 30)
        # 无新字段时零副作用：最小盘面影响总表（只有普通卡）不生成任何新字段组件
        for _slug in _nf_bp:
            _min_html = ('<!doctype html><html><head><meta charset="utf-8"><style></style></head>'
                         '<body data-shufa="%s"><div class="page"><h2><span class="h2-t">盘面</span></h2>'
                         '<div class="zw-impact"><div class="zwi-group"><div class="zwi-grid">'
                         '<article class="zwi-card jade"><h5>问事</h5><span class="zwi-val">求财</span>'
                         '<p class="zwi-desc">x</p></article></div></div></div></div></body></html>' % _slug)
            _err = io.StringIO()
            _old = sys.stderr
            sys.stderr = _err
            try:
                _out = report_atlas.apply(_min_html, shufa=_slug)
            finally:
                sys.stderr = _old
            _ms = BeautifulSoup(_out, "html.parser")
            _hit = [c for c in _nf_ids if _ms.select_one("." + c)]
            ck(f"{_slug} 无新字段零副作用", not _hit, str(_hit))
        # 归位与合并：新字段组件进对应既有章节（不再堆在盘面影响总表之后）；八字两套神煞合并为一
        def _prev_h3(el):
            h = el.find_previous("h3") if el is not None else None
            return h.get_text(" ", strip=True) if h is not None else ""
        _nf_pos = {
            "六爻": ("ly-guati", "1.2"),
            "小六壬": ("xl-zhangjue", "1.3"),
            "大六壬": ("lj-xundun", "1.5"),
            "八字": ("bz-shensha", "1.3"),
            "紫微": ("zw-zashi", "1.2"),
            "七政四余": ("qz-dongwei", "1.7"),
            "金口诀": ("jk-kongma", "1.2"),
            "风水": ("fs-xk", "1.4"),
        }
        for _art, (_cls, _sec) in _nf_pos.items():
            _node = _soup_of(_art).select_one("." + _cls)
            ck(f"{_art} .{_cls} 归位 {_sec}", _node is not None and _sec in _prev_h3(_node),
               _prev_h3(_node)[:40])
        _nest = {
            "六爻": (".ly-sum", ".ly-guati"),
            "小六壬": (".xl-palaces", ".xl-zhangjue"),
            "大六壬": (".lj-signs", ".lj-xundun"),
            "金口诀": (".jk-four", ".jk-kongma"),
        }
        for _art, (_host, _inner) in _nest.items():
            _s3 = _soup_of(_art)
            ck(f"{_art} .{_inner} 并入既有组件 {_host}",
               bool(_s3.select(_host + " " + _inner)))
        ck("风水 .fs-xk 紧接 .fs-fly 独立成盘",
           bool(_soup_of("风水").select_one(".fs-fly + .fs-xk")))
        ck("七政四余 .qz-dongwei 紧接 .qz-daxian 独立成谱",
           bool(_soup_of("七政四余").select_one(".qz-daxian + .qz-dongwei")))
        _bzs = _soup_of("八字")
        _bznode = _bzs.select_one(".bz-shensha")
        ck("八字 神煞唯一金标群谱（1.3 bz-shensha.at-ss / 无独立旧块）",
           len(_bzs.select(".bz-shensha")) == 1 and len(_bzs.select(".at-ss")) == 1
           and _bznode is not None and "at-ss" in (_bznode.get("class") or [])
           and len(_bzs.select(".bz-shensha .at-ss-group")) >= 4
           and len(_bzs.select(".bz-shensha .at-ss-card")) >= 20
           and len(_bzs.select(".bz-shensha .at-ss-meta2")) >= 20)
        ck("八字 神煞群谱：命中全量 27 卡 + 未命中 34 清单，旧残缺段落已移除",
           len(_bzs.select(".bz-shensha .at-ss-card")) == 27
           and len(_bzs.select(".bz-shensha .bz-ss-miss-list span")) == 34
           and "未命中（余" not in rendered.get("八字", ""))
        _bz_variants = [
            ("06_八字_坤造19920318_报告.md", 19, 42),
            ("06_八字_坤造20000720_报告.md", 17, 44),
            ("06_八字_乾造19881103_报告.md", 11, 50),
            ("06_八字_坤造样例_厚解读.md", 17, 44),
        ]
        for _bi, (_bfn, _bcard, _bmiss) in enumerate(_bz_variants):
            _bsrc = os.path.join(ROOT, "tests", "fixtures", _bfn)
            _bm, _bh = report_adapter.emit_from_source(
                "八字", _bsrc, os.path.join(tmp, f"bz_variant_{_bi}"))
            _bhtml = open(_bh, encoding="utf-8").read()
            _bsoup = BeautifulSoup(_bhtml, "html.parser")
            _bnode = _bsoup.select_one(".bz-shensha")
            ck(f"八字变体「{_bfn}」神煞群谱：命中 {_bcard} 卡 + 未命中 {_bmiss} 清单",
               _bnode is not None
               and len(_bsoup.select(".bz-shensha")) == 1
               and len(_bsoup.select(".bz-shensha .at-ss-card")) == _bcard
               and len(_bsoup.select(".bz-shensha .bz-ss-miss-list span")) == _bmiss
               and "未命中（余" not in _bhtml
               and "未命中（本盘" not in _bhtml)
        _zws = _soup_of("紫微")
        _zws_first = _zws.select(".zw-zashi .zw-zs-cell header b")
        _zws_k = _zws.select(".zw-shier .zw-se-row:not(.zw-se-head) .zw-se-k b")
        ck("紫微 附曜谱与十二宫同序（命宫居首 / 四组十二神逐行）",
           len(_zws.select(".zw-zashi .zw-zs-cell")) == 12
           and bool(_zws_first) and _zws_first[0].get_text(strip=True) == "命宫"
           and len(_zws.select(".zw-shier .zw-se-row")) == 13
           and len(_zws.select(".zw-shier .zw-se-head .zw-se-h")) == 5
           and len(_zws_k) == 12 and _zws_k[0].get_text(strip=True) == "命宫")
        ck("紫微 杂曜谱/四组十二神谱内容齐全（35 杂曜 / 命身高亮 / 四组题头）",
           _zws.select_one(".zw-zashi .zw-zs-cap b") is not None
           and _zws.select_one(".zw-zashi .zw-zs-cap b").get_text(strip=True) == "十二宫杂曜谱"
           and _zws.select_one(".zw-shier .zw-se-cap b") is not None
           and _zws.select_one(".zw-shier .zw-se-cap b").get_text(strip=True) == "四组十二神谱"
           and len(_zws.select(".zw-zashi .zw-zs-tags span")) == 35
           and len([c for c in _zws.select(".zw-zashi .zw-zs-cell") if "mark" in (c.get("class") or [])]) == 2
           and len(_zws.select(".zw-shier .zw-se-row.mark")) == 2
           and len(_zws.select(".zw-shier .zw-se-v")) == 48)
        _zwa = _zws.select_one(".zw-acts")
        _zwa_cap = _zwa.select_one(".zwa-cap b") if _zwa else None
        _zwa_track = _zwa.select_one(".zwa-track") if _zwa else None
        ck("紫微 8.1 大限岁序谱：纸本谱牒行账（题签 + 岁序竖轨 + 4 段含判读 + 当前高亮）",
           _zwa is not None and _zwa_cap is not None
           and _zwa_cap.get_text(strip=True) == "大限岁序谱"
           and _zwa_track is not None
           and len(_zwa_track.select(".zwa")) == 4
           and len(_zwa_track.select(".zwa-detail")) == 4
           and len(_zwa_track.select(".zwa-note")) == 4
           and all(n.get_text(strip=True) for n in _zwa_track.select(".zwa-note"))
           and _zwa_track.select_one(".zwa.current") is not None
           and _zwa_track.select_one(".zwa.current .zwa-stage") is not None
           and ".zw-acts .zwa-track{display:flex;flex-direction:column" in report_atlas.ATLAS_CSS
           and ".zwa-detail{min-width:0;display:flex;flex-direction:column" in report_atlas.ATLAS_CSS)
        for _zg in ("07_紫微.html", "07_紫薇02样例.html"):
            _zgp = os.path.join(ROOT, "examples", "html", _zg)
            _zgs = BeautifulSoup(open(_zgp, encoding="utf-8").read(), "html.parser") if os.path.exists(_zgp) else None
            ck(f"紫微金标「{_zg}」含十二宫杂曜谱 + 四组十二神谱（12 宫 / 35 杂曜）",
               _zgs is not None
               and len(_zgs.select(".zw-zashi .zw-zs-cell")) == 12
               and len(_zgs.select(".zw-zashi .zw-zs-tags span")) == 35
               and len(_zgs.select(".zw-shier .zw-se-row")) == 13
               and len(_zgs.select(".zw-shier .zw-se-row.mark")) == 2)
            _zga = _zgs.select_one(".zw-acts") if _zgs is not None else None
            ck(f"紫微金标「{_zg}」大限岁序谱：题签 + 岁序行账 4 段含判读 + 当前高亮",
               _zga is not None
               and (_zga.select_one(".zwa-cap b").get_text(strip=True) == "大限岁序谱")
               and len(_zga.select(".zwa-track > .zwa")) == 4
               and len(_zga.select(".zwa-note")) == 4
               and _zga.select_one(".zwa.current") is not None)
        # 格局鉴定印文归一：短定级进印面、括注随注、余句并入本盘实况（不整句塞印、不与上排漂移）
        _gv = report_atlas._zw_split_verdict(
            "规则判凶·破格，原文与规则冲突（见⑤）；不入命格，只作兄弟宫取象")
        ck("紫微格局鉴定印文归一：短定级 / 括注随注 / 余句归实况",
           _gv == ("规则判凶·破格", "原文与规则冲突（见⑤）", "不入命格，只作兄弟宫取象")
           and report_atlas._zw_split_verdict("弱成（一明一暗又空亡，落子女不作主格）")
           == ("弱成", "一明一暗又空亡，落子女不作主格", "")
           and report_atlas._zw_split_verdict("规则判凶、原文判吉（冲突，见⑤）")
           == ("规则判凶、原文判吉", "冲突，见⑤", ""))
        # 粗体导语带括注：不再退化成裸文字，与金标同收敛为语义标签点
        _lead = report_mod._lead_html("<b>2026 年具体怎么读</b>（虚岁 49，小限回到命宫丙辰）：把三层叠起来看")
        _lsoup = BeautifulSoup(f'<div class="page">{_lead}</div>', "html.parser")
        report_art._normalize_structures(_lsoup)
        _lp = _lsoup.select_one("p.source-p.point")
        ck("带括注的粗体导语收敛为语义标签点（不再裸文字，与金标一致）",
           _lp is not None
           and _lp.select_one(".p-label") is not None
           and _lp.select_one(".p-label").get_text(strip=True) == "2026 年具体怎么读"
           and "（虚岁 49，小限回到命宫丙辰）：把三层叠起来看" in _lp.get_text(" ", strip=True))
        # 紫微流年读法谱（zw-yread）：8.3「XXXX 年具体怎么读」不再是裸文字段落
        _yw = _zws.select_one(".zw-yread")
        _ybar = _yw.select(".zrd-brow") if _yw else []
        _ynote = _yw.select(".zrd-note") if _yw else []
        ck("紫微 流年读法谱：题首年份/干支 + 压力热力谱 + 分类读法卡（不再裸文字）",
           _yw is not None
           and _yw.select_one(".zrd-tt b") is not None
           and _yw.select_one(".zrd-tt b").get_text(strip=True) == "2026 年具体怎么读"
           and "2026" in _yw.select_one(".zrd-yr").get_text(" ", strip=True)
           and len(_ybar) == 3
           and _ybar[0].get_text(" ", strip=True).startswith("官禄宫")
           and "hot" in (_ybar[0].get("class") or [])
           and len(_ynote) == 3
           and _yw.select_one(".zrd-note.good") is not None
           and _yw.select_one(".zrd-note.actnext") is not None
           and _yw.select_one(".zrd-note.data") is not None
           and ".zw-yread .zrd-notes{display:grid" in atlas_ext.module_for("ziwei").CSS_V2)
        for _zg in ("07_紫微.html", "07_紫薇02样例.html"):
            _zgp = os.path.join(ROOT, "examples", "html", _zg)
            _zgs = BeautifulSoup(open(_zgp, encoding="utf-8").read(), "html.parser") if os.path.exists(_zgp) else None
            _zy = _zgs.select_one(".zw-yread") if _zgs is not None else None
            ck(f"紫微金标「{_zg}」含流年读法谱 zw-yread（3 条热力条 + 3 张读法卡）",
               _zy is not None and len(_zy.select(".zrd-brow")) == 3
               and len(_zy.select(".zrd-note")) == 3)
        # 男性报告式段落（三层叠读 + 8 条热力 + 2027 前瞻）解析回归
        _ymod = atlas_ext.module_for("ziwei")
        _ysyn = BeautifulSoup(
            '<div class="page"><p class="source-p point" data-k="2026 年具体怎么读">'
            '<span class="p-label">2026 年具体怎么读</span>（虚岁 49，小限回到命宫丙辰）：'
            '把三层叠起来看——<b>小限回命宫（紫微天相陀罗）</b>，是「回到自己」的一年；'
            '<b>流年命宫落福德（七杀旺加擎羊）</b>，是「心弦绷紧」的一年；'
            '<b>大限命宫在官禄（廉贞庙）</b>，是「被规则缠住」的一年。'
            '好消息也同时在：流年天同化禄入疾厄。'
            '压力热力表显示：<b>官禄宫 4.0 高压（重点）、福德宫 3.0、财帛宫 3.0、命宫 2.5</b>。'
            '所以 2026 不是「大干一场」的年，是「<b>守规则、收尾</b>」的耗神年。'
            '<b>2027 年流年命宫转田宅、太阴化禄入子女</b>，家宅线会缓过来。'
            '</p></div>', "html.parser")
        _yd = _ymod._zw_yearread_parse(_ysyn.select_one("p.source-p.point"), _ysyn)
        ck("流年读法谱解析：三层叠读 3 条 / 压力热力 4 宫降序 / 定调·吉象·前瞻分组",
           _yd is not None and len(_yd["layers"]) == 3
           and [h["palace"] for h in _yd["heat"]] == ["官禄", "财帛", "福德", "命宫"]
           and _yd["heat"][0]["val"] == 4.0
           and {"judge", "good", "next"} <= set(_yd["groups"].keys()))
        # 分歧天平按派数自适应：4 派 2×2 铺满；5 派起自动换行等分（cols-many，甲乙丙丁戊）
        def _dv_fixture(n):
            _rows = ['<div class="def-row"><span class="def-k">各判什么</span><div class="def-v">诸家并列</div></div>']
            for _i in range(n):
                _rows.append('<div class="def-row"><span class="def-k dot">·</span><div class="def-v">'
                             f'<b>流派{_i + 1}</b>：各执一说，互有异同。</div></div>')
            _rows.append('<div class="def-row"><span class="def-k">取谁</span><div class="def-v">取第一说为准。</div></div>')
            _s = BeautifulSoup(f'<div class="page"><div class="def-list">{"".join(_rows)}</div></div>', "html.parser")
            report_art._enhance_diverge(_s)
            return _s
        _s4, _s5 = _dv_fixture(4), _dv_fixture(5)
        _g4 = _s4.select_one(".art-diverge .dv-sides")
        _g5 = _s5.select_one(".art-diverge .dv-sides")
        _tags4 = [t.get_text(strip=True) for t in _s4.select(".art-diverge .dv-tag")]
        _tags5 = [t.get_text(strip=True) for t in _s5.select(".art-diverge .dv-tag")]
        ck("分歧天平 4 派 2×2 铺满 / 5 派起自动换行等分（cols-4 / cols-many，甲乙丙丁戊）",
           _g4 is not None and _g4.get("class") == ["dv-sides", "cols-4"]
           and _tags4 == ["甲", "乙", "丙", "丁"]
           and _g5 is not None and _g5.get("class") == ["dv-sides", "cols-many"]
           and _tags5 == ["甲", "乙", "丙", "丁", "戊"]
           and ".dv-sides.cols-4{grid-template-columns:repeat(2,minmax(0,1fr))" in report_art.ART_CSS
           and ".dv-sides.cols-many{display:flex;flex-wrap:wrap" in report_art.ART_CSS)
        _fxs = _soup_of("风水")
        ck("风水 玄空九宫：中宫单运星 / 星数五行色 / 图例",
           len(_fxs.select(".fs-xk-cell.center .fs-xk-nums.solo")) == 1
           and len(_fxs.select(".fs-xk-foot > span")) >= 3
           and len(_fxs.select(".fs-xk-n[class*='xk-wx-']")) >= 8)
        ck("风水 玄空盘与流年飞星星号全用汉字（无阿拉伯数字）",
           not re.search(r"\d", _fxs.select_one(".fs-xk").get_text(" ", strip=True))
           and not re.search(r"\d", _fxs.select_one(".fs-fly").get_text(" ", strip=True)))
        # —— 风水 v3 典藏重设计（2026-12-20）：九宫纸本罗盘 × 双层合盘 ——
        _fsp = _fxs.select_one("figure.fs-pan.fs-luopan")
        ck("风水 v3 九宫双层罗盘（墨印题头 + 五格盘眼 + 3×3 双层宫格 + 三列图注）",
           _fsp is not None
           and _fsp.select_one(".fs-bd-cap .fs-bd-seal") is not None
           and len(_fsp.select(".fs-lp-meta .fs-lp-m")) >= 4
           and len(_fsp.select(".fs-lp-grid > .palace.fs-lp-cell")) == 9
           and len(_fsp.select(".fs-lp-cell .fs-lp-layer.fs-lp-you")) == 8
           and len(_fsp.select(".fs-lp-cell .fs-lp-layer.fs-lp-fly")) == 8
           and len(_fsp.select(".fs-lp-center .fs-lp-cfly")) == 1
           and len(_fsp.select(".fs-lp-center .fs-lp-cmatch")) == 1
           and len(_fsp.select(".fs-pan-foot .fs-lp-f")) == 3
           and len(_fsp.select(".fs-lp-cell .fs-lp-jx.jx-daji")) >= 4
           and _fsp.select_one('.fs-lp-cell[data-dir="正南"] .fs-lp-you .fs-lp-star').get_text(strip=True) == "延年"
           and _fsp.select_one('.fs-lp-cell[data-dir="正南"] .fs-lp-fly .fs-lp-star').get_text(strip=True) == "廉贞")
        ck("风水 v3 游年九星纸本盘（水印卦字 + 五行彩签 + 中宫墨印）",
           len(_fxs.select(".fs-you > .fs-bd-cap .fs-bd-seal")) == 1
           and len(_fxs.select(".fs-you .fs-ycell[data-fs3]")) == 8
           and len(_fxs.select(".fs-you .fs-ycell-wm")) == 8
           and len(_fxs.select(".fs-you .fs-ycell-meta .fs-wx")) == 8
           and len(_fxs.select(".fs-you .fs-center .fs-center-seal")) == 1)
        ck("风水 v3 流年飞星盘（旺/煞方签 + 三栏图注）",
           len(_fxs.select(".fs-fly .fs-fcell-tag")) >= 4
           and _fxs.select_one(".fs-fly .fs-fcell-tag.t-sha") is not None
           and len(_fxs.select(".fs-fly .fs-fly-foot span")) == 3)
        # —— 风水 v4（2026-12-20）：两张飞星图去星号数字，改星名为纲 ——
        _fs_names = {"贪狼", "巨门", "禄存", "文曲", "廉贞", "武曲", "破军", "左辅", "右弼"}
        _fly_stars = [x.get_text(strip=True) for x in _fxs.select(".fs-fly .fs-fcell-star b")]
        _xk_stars = [x.get_text(strip=True) for x in _fxs.select(".fs-xk .fs-xk-n b")]
        _ov_flow = " ".join(x.get_text(" ", strip=True) for x in _fxs.select(".fs-overlay .fs-ov-row"))
        ck("风水 v4 流年飞星盘：去星号数字，星名大字 + 星官雅称 + 五行彩签",
           _fly_stars and set(_fly_stars) == _fs_names
           and not any(re.fullmatch(r"[一二三四五六七八九\d]", s) for s in _fly_stars)
           and len(_fxs.select(".fs-fly .fs-fcell-star .fs-fcell-epi")) == 9
           and len(_fxs.select(".fs-fly .fs-fcell-wm")) == 9
           and not re.search(r"(?:一白|二黑|三碧|四绿|五黄|六白|七赤|八白|九紫)",
                             _fxs.select_one(".fs-fly .fs-fly-foot").get_text(" ", strip=True))
           and "星名" in _fxs.select_one(".fs-fly .fs-fly-cap").get_text(" ", strip=True))
        ck("风水 v4 玄空飞星盘：运/山/向三宫皆为星名，当令星带「令」章，图注去数字",
           len(_xk_stars) >= 25 and set(_xk_stars) <= _fs_names
           and not any(re.fullmatch(r"[一二三四五六七八九\d]", s) for s in _xk_stars)
           and _fxs.select_one(".fs-xk .fs-xk-n.hot .fs-xk-dang") is not None
           and _fxs.select_one(".fs-xk .fs-xk-cell.center .fs-xk-nums.solo .fs-xk-n b").get_text(strip=True) == "右弼"
           and "右弼" in _fxs.select_one(".fs-xk .fs-xk-foot").get_text(" ", strip=True)
           and not re.search(r"[一二三四五六七八九]", _fxs.select_one(".fs-xk .fs-xk-foot").get_text(" ", strip=True)))
        ck("风水 v4 1.2 盘图流年层与 4.2 叠断盘流年行同步改星名",
           _fsp.select_one('.fs-lp-cell[data-dir="东南"] .fs-lp-fly .fs-lp-star').get_text(strip=True) == "右弼"
           and _fsp.select_one(".fs-lp-center .fs-lp-cfly b").get_text(strip=True) == "贪狼"
           and "右弼" in _ov_flow and "廉贞" in _ov_flow
           and not re.search(r"(?:一白|二黑|三碧|四绿|五黄|六白|七赤|八白|九紫)", _ov_flow))
        _fsov = _fxs.select(".fs-overlay > .fs-ov.fs-ov-cell")
        ck("风水 v3 方位叠断九宫盘（洛书方位 + 中宫盘眼统计 + 平位归中）",
           [_c.get("data-dir") for _c in _fsov] == ["东南", "正南", "西南", "正东", "正西", "东北", "正北", "西北"]
           and len(_fxs.select(".fs-overlay .fs-ov-hub .fs-ov-stats em")) == 3
           and _fxs.select_one('.fs-overlay .fs-ov[data-dir="东北"].mid') is not None
           and _fxs.select_one('.fs-overlay .fs-ov[data-dir="正南"].mid') is not None)
        ck("风水 v3 统一墨印题头 + 煞气类章 + 确定性方印 + 评级去重",
           len(_fxs.select(".fs-sha .fs-sha-c .fs-sha-kind")) == 5
           and len(_fxs.select(".fs-sha .fs-sha-c .fs-sha-no")) == 5
           and len(_fxs.select(".fs-certs .fs-ct header[data-seal]")) >= 10
           and len(_fxs.select(".fs-legend .fs-lg-k[data-seal]")) == 3
           and len(_fxs.select(".fs-grade .fs-gr-note")) == 0
           and len(_fxs.select(".fs-sects .fs-sec header b b")) == 0)
        _fs_css_flat = _css_flat("风水")
        ck("风水 v3 专属 CSS 已注入（九宫双层罗盘 + 叠断盘 + 纸本谱头）",
           "风水v3典藏重设计" in _fs_css_flat
           and "fs-lp-grid.palace.fs-lp-cell" in _fs_css_flat
           and "fs-ov-hub{grid-area:2/2!important}" in _fs_css_flat
           and "fs-bd-seal" in _fs_css_flat)
        # —— 风水 v5 典藏重设计（2026-12-21）：七阶品第谱 / 三鉴谱 / 宅运时序谱 / 行动帖 ——
        _fsg = _fxs.select_one(".fs-grade")
        ck("风水 v5 七级评级：七阶品第谱（吉凶轴 + 台阶七档 + 本档狐橙实底）",
           _fsg is not None
           and len(_fsg.select(".fs-grade-axis .fs-ga-side")) == 2
           and len(_fsg.select(".fs-grade-bar > .fs-gr")) == 7
           and len(_fsg.select(".fs-gr > .fs-gr-idx")) == 7
           and [x.get_text(strip=True) for x in _fsg.select(".fs-grade-bar > .fs-gr > b")]
               == ["上上", "上吉", "中上", "中平", "中下", "下平", "下下"]
           and len(_fsg.select(".fs-gr.current .fs-gr-now")) == 1
           and len(_fsg.select(".fs-gr-note")) == 0
           and _fsg.select_one('.fs-gr[data-tier="3"].current') is not None
           and "fs-gr:nth-child(1){min-height:50mm!important}" in _fs_css_flat)
        _fsc = _fxs.select_one(".fs-certs")
        ck("风水 v5 确定性标注：三鉴谱（三格总览 + 定/疑/辨三组台账 + 序号轨 + 两行证词）",
           _fsc is not None
           and [x.get_text(" ", strip=True) for x in _fsc.select(".fs-certs-sum .fs-cs b")] == ["18", "4", "1"]
           and [x.get_text(" ", strip=True) for x in _fsc.select(".fs-ct-group .fs-ct-gh > b")]
               == ["确定", "不确定", "矛盾"]
           and [len(g.select(".fs-ct")) for g in _fsc.select(".fs-ct-group")] == [18, 4, 1]
           and len(_fsc.select(".fs-ct header[data-seal]")) == 23
           and len(_fsc.select(".fs-ct .fs-ct-body .fs-ct-row")) == 46
           and len(_fsc.select(".fs-ct-row .fs-ct-val.dash")) >= 10
           and _fsc.select_one(".fs-ct-group.doubt .fs-ct.doubt") is not None)
        _fsst = _fxs.select_one(".fs-stages")
        ck("风水 v5 宅运三段：宅运时序谱（三态轨道节点 + 大年份 + 昔/今/来水印）",
           _fsst is not None
           and [x.get("data-phase") for x in _fsst.select(".fs-stg")]
               == ["past", "now", "future"]
           and [x.get_text(strip=True) for x in _fsst.select(".fs-stg-years")]
               == ["2024–2025", "2026", "2027–2028"]
           and [x.get_text(strip=True) for x in _fsst.select(".fs-stg-phase")]
               == ["已发生", "现在", "将发生"]
           and [x.get_text(strip=True) for x in _fsst.select(".fs-stg-wm")] == ["昔", "今", "来"]
           and len(_fsst.select(".fs-stg-track > i")) == 3
           and len(_fsst.select(".fs-stg-combo")) == 3
           and len(_fsst.select(".fs-stg-body")) == 3
           and _fsst.select_one('.fs-stg[data-phase="now"].current') is not None)
        _fst = _fxs.select_one(".fs-todo")
        ck("风水 v5 今日行动帖：step-line 收编卷首 + 三步行动笺（序 / 签 / 壹贰叁水印）",
           _fst is not None
           and _fst.select_one(".step-line.fs-step .fs-step-seal") is not None
           and _fst.select_one(".step-line.fs-step .fs-step-seal").get_text(strip=True) == "步"
           and _fst.select_one(".fs-step-body p b").get_text(strip=True) == "30 分钟"
           and len(_fst.select(".fs-td-grid > .fs-td")) == 3
           and [x.get_text(strip=True) for x in _fst.select(".fs-td .fs-td-tag")] == ["先查", "悬挂", "安放"]
           and [x.get_text(strip=True) for x in _fst.select(".fs-td .fs-td-wm")] == ["壹", "贰", "叁"]
           and len(_fst.select(".fs-td .fs-td-check")) == 3
           and len(_fst.select(".fs-td .fs-td-v")) == 3
           and len(_fxs.select(".page > .step-line")) == 0)
        ck("风水 v6 行动帖签条重设计：去橙块 / 照做块 / 孤立方块 —— 第一事 · 行动签 · 页脚打勾",
           _fst is not None
           and [x.get_text(strip=True) for x in _fst.select(".fs-td .fs-td-no")] == ["第一事", "第二事", "第三事"]
           and [x.get_text(strip=True) for x in _fst.select(".fs-td .fs-td-no b")] == ["一", "二", "三"]
           and all(len(t.select(".fs-td-no, .fs-td-tag")) == 2 for t in _fst.select(".fs-td .fs-td-top"))
           and len(_fst.select(".fs-td-top .fs-td-check")) == 0
           and len(_fst.select(".fs-td-foot .fs-td-check")) == 3
           and [x.get_text(strip=True) for x in _fst.select(".fs-td-foot .fs-td-fin")] == ["完成后打勾", "完成后打勾", "完成后打勾"]
           and len(_fst.select(".fs-step-k")) == 0
           and "风水v6行动帖签条重设计" in _fs_css_flat
           and 'fs-td-tag::before{content:""!important' in _fs_css_flat
           and "fs-td-nob{font-family:var(--serif)!important;font-size:25pt!important" in _fs_css_flat
           and "fs-td-foot{position:relative!important" in _fs_css_flat)
        ck("风水 v5 专属 CSS 已注入（七阶品第谱 + 三鉴谱 + 宅运时序谱 + 行动帖）",
           "风水v5典藏重设计" in _fs_css_flat
           and "fs-grade-bar" in _fs_css_flat
           and "fs-certs-sum" in _fs_css_flat
           and "fs-stg-track" in _fs_css_flat
           and "step-line.fs-step" in _fs_css_flat)
        _qzs = _soup_of("七政四余")
        ck("七政四余 洞微百六限谱与大限牌全用汉字数字（无阿拉伯数字）",
           not re.search(r"\d", _qzs.select_one(".qz-dongwei").get_text(" ", strip=True))
           and not re.search(r"\d", _qzs.select_one(".qz-daxian").get_text(" ", strip=True)))
        # 七政 v3 典藏重设计断言（2026-12-19）：星盘 4×4 环 + 盘眼 / 五行星曜签 / 限段账册 / 流年与刻度谱
        _qz_pan = _qzs.select_one("figure.qz-pan")
        ck("七政四余 星盘：4×4 十二宫环 + 中央盘眼（12 宫格 + 命/身章 + 盘眼胶囊）",
           _qz_pan is not None
           and len(_qz_pan.select(".qz-pc-grid > .qz-pc-cell")) == 12
           and len(_qz_pan.select(".qz-pc-grid > .qz-pc-center")) == 1
           and len({c.get("data-branch") for c in _qz_pan.select(".qz-pc-cell")}) == 12
           and len(_qz_pan.select(".qz-pc-cell.is-ming")) == 1
           and len(_qz_pan.select(".qz-pc-cell.is-body")) == 1
           and len(_qz_pan.select(".qz-pc-tag--ming")) == 1
           and len(_qz_pan.select(".qz-pc-tag--body")) == 1
           and len(_qz_pan.select(".qz-pc-center .qz-pc-chip")) >= 4
           and len(_qz_pan.select(".qz-pc-star[class*='qz-wx-']")) >= 5)
        ck("七政四余 七政/四余档案：五行方章 + 庙旺印 + 命主/身宫章 + 4 列满铺",
           len(_qzs.select(".qz-planets .qz-planet")) == 7
           and len(_qzs.select(".qz-remainders .qz-planet")) == 4
           and all(h.get("data-elem") for h in _qzs.select(".qz-planets .qz-planet header"))
           and all(h.get("data-elem") for h in _qzs.select(".qz-remainders .qz-planet header"))
           and len(_qzs.select(".qz-planets .qz-planet[class*='qz-wx-']")) == 7
           and len(_qzs.select(".qz-remainders .qz-planet[class*='qz-wx-']")) == 4
           and len(_qzs.select(".qz-planets .qz-planet-tag")) >= 2)
        ck("七政四余 十二宫图鉴：命宫/身宫高亮章 + 五行星曜签 + 空宫虚签",
           len(_qzs.select(".qz-palaces .qz-pal")) == 12
           and len(_qzs.select(".qz-palaces .qz-pal.is-ming .qz-pal-mark--ming")) == 1
           and len(_qzs.select(".qz-palaces .qz-pal.is-body .qz-pal-mark--body")) == 1
           and len(_qzs.select(".qz-palaces .qz-pst[class*='qz-wx-']")) >= 10
           and len(_qzs.select(".qz-palaces .qz-pst--void")) >= 3
           and len(_qzs.select(".qz-palaces .qz-pal[class*='strong'],.qz-palaces .qz-pal[class*='weak']")) == 12)
        ck("七政四余 格局/逐星强弱：成立印 + 四件齐 + 五行方章",
           len(_qzs.select(".qz-geju .qz-gj")) >= 2
           and len(_qzs.select(".qz-geju .qz-gj-stamp")) >= 2
           and len(_qzs.select(".qz-strength .qz-st")) == 7
           and all(h.get("data-elem") for h in _qzs.select(".qz-strength .qz-st header"))
           and len(_qzs.select(".qz-strength .qz-st-sum")) == 7
           and len(_qzs.select(".qz-four .qz-fc header[data-elem]")) == 4)
        ck("七政四余 限段账册：九限一行一限 + 当前行高亮（无卡片墙）",
           len(_qzs.select(".qz-limits .qz-lm")) == 9
           and len(_qzs.select(".qz-limits .qz-lm.current")) == 1
           and "body .qz-limits .qz-lm{position:relative!important;display:grid!important" in rendered.get("七政四余", ""))
        ck("七政四余 流年与后事刻度：近三年走向 + 后事观察刻度（at-years 已转专属刻度谱）",
           len(_qzs.select(".qz-future.qz-future--years .qz-fyears .qz-fy-row")) == 5
           and len(_qzs.select(".qz-future.qz-future--obs .zwf-col")) >= 4
           and not _qzs.select(".at-years"))
        ck("七政四余 洞微百六限谱 12 限 + 马前神煞 12 神",
           len(_qzs.select(".qz-dongwei .qz-dw-row")) == 12
           and len(_qzs.select(".qz-dongwei .qz-dw-mq")) == 12)
        # 七政 v4（2026-12-19 第二轮反馈）：流年读法谱 / 近三年走向 / 九限岁序谱 / 逐星强弱自适应 / 洞微寿限谱
        _qzyr = _qzs.select_one(".qz-yread")
        ck("七政四余 流年读法谱 qz-yread：读印 + 年份干支 + 一年定调 + 分类读法卡（替代裸段落）",
           _qzyr is not None
           and not _qzs.select(".source-p.point[data-k*='年具体怎么读']")
           and len(_qzyr.select(".qz-yr-seal")) == 1
           and len(_qzyr.select(".qz-yr-yr b")) == 1
           and len(_qzyr.select(".qz-yr-lead .qz-yr-lseal")) == 1
           and len(_qzyr.select(".qz-yr-notes .qz-yr-note")) >= 2
           and len(_qzyr.select(".qz-yr-nie")) >= 2)
        _qzy_tbl = _qzs.select_one(".qz-fpages .qz-fyears")
        if _qzy_tbl is None:
            _qzy_tbl = _qzs.select_one(".qz-future--years .qz-fyears")
        _qzy_rows = _qzs.select(".qz-future--years .qz-fy-row")
        ck("七政四余 近三年走向：横向对齐流年对照表（年份头 + 大限/小限/流年星/判读四行，无大小不齐）",
           _qzy_tbl is not None and "qz-fy-col-3" in (_qzy_tbl.get("class") or [])
           and len(_qzy_rows) == 5
           and all(len(r.find_all(recursive=False)) == 4 for r in _qzy_rows)
           and len(_qzs.select(".qz-future--years .qz-fy-headrow .qz-fy-year")) == 3
           and all(y.select_one("span") is not None and y.select_one("span").get_text(strip=True)
                   for y in _qzs.select(".qz-future--years .qz-fy-headrow .qz-fy-year"))
           and len(_qzs.select(".qz-future--years .qz-fy-xxrow .qz-fy-cell")) == 3
           and all("&lt;b&gt;" not in str(x) and x.get_text(strip=True) for x in _qzs.select(".qz-future--years .qz-fy-xxrow .qz-fy-xx"))
           and len(_qzs.select(".qz-future--years .qz-fy-starrow .qz-fs")) >= 5
           and len(_qzs.select(".qz-future--years .qz-fy-readrow .qz-rd-t")) == 3
           and "body .qz-future--years .qz-fy-col-3 .qz-fy-row{grid-template-columns:22mm repeat(3,minmax(0,1fr))!important}" in rendered.get("七政四余", ""))
        _qzlim = _qzs.select_one(".qz-limits")
        ck("七政四余 九限岁序谱：九限时间轴（竖轨节点 + 当前节点）+ 宫星五行签",
           _qzlim is not None
           and len(_qzlim.select(".qz-lm")) == 9
           and len(_qzlim.select(".qz-lm.current")) == 1
           and len(_qzlim.select(".qz-lm-pst[class*='qz-wx-']")) >= 5
           and "body .qz-limits .qz-lm::before" in rendered.get("七政四余", ""))
        _qzst = _qzs.select_one(".qz-strength")
        ck("七政四余 逐星强弱：七行等高台账（左星印+5格力阶 / 中四件 2×2 / 右判词，无跨列大小格）",
           _qzst is not None
           and len(_qzst.select(".qz-st")) == 7
           and len(_qzst.select(".qz-st .qz-st-body")) == 7
           and all(len(b.select(".qz-st-row")) == 4 for b in _qzst.select(".qz-st-body"))
           and len(_qzst.select(".qz-st .qz-st-gauge")) == 7
           and all(len(g.select("i")) == 5 for g in _qzst.select(".qz-st-gauge"))
           and "body .qz-strength .qz-st{position:relative!important;display:grid!important" in rendered.get("七政四余", "")
           and "grid-template-columns:42mm minmax(0,1fr) 50mm!important" in rendered.get("七政四余", ""))
        _qzdw = _qzs.select_one(".qz-dongwei")
        ck("七政四余 洞微百六限：十二行寿限梯阶图（共同横轴 + 阶梯条 + 当前限高亮，非卡片墙）",
           _qzdw is not None and "qz-dw3" in (_qzdw.get("class") or [])
           and len(_qzdw.select(".qz-dw-ticks span")) == 6
           and len(_qzdw.select(".qz-dw-ladder .qz-dw-row")) == 12
           and len(_qzdw.select(".qz-dw-ladder .qz-dw-row.current")) == 1
           and len(_qzdw.select(".qz-dw-ladder .qz-dw-bar i")) == 12
           and all("%" in (i.get("style") or "") for i in _qzdw.select(".qz-dw-ladder .qz-dw-bar i"))
           and not _qzdw.select(".qz-dw-grid")
           and _qzdw.select_one(".qz-dw-now") is not None
           and _qzdw.select_one(".qz-dw-head .qz-dw-rail") is not None
           and len(_qzdw.select(".qz-dw-maqian")) == 1)
        ck("七政四余 七政/四余逐星档案：等高台账行（左星印 / 落宫 / 四格黄经宿度 / 右吉凶，无大小格）",
           len(_qzs.select(".qz-planets .qz-planet")) == 7
           and len(_qzs.select(".qz-remainders .qz-planet")) == 4
           and all(len(p.select(".qz-meta span")) == 4 for p in _qzs.select(".qz-planets .qz-planet"))
           and all(len(p.select(".qz-meta span")) == 3 for p in _qzs.select(".qz-remainders .qz-planet"))
           and "body .qz-planets .qz-planet, body .qz-remainders .qz-planet{display:grid!important" in rendered.get("七政四余", "")
           and "grid-template-columns:43mm 27mm minmax(0,1fr) 43mm!important" in rendered.get("七政四余", ""))
        _xls2 = _soup_of("小六壬")
        ck("小六壬 掌诀：最终落宫与掌位/口诀同宫 / 口诀分句成行",
           len(_xls2.select(".xl-zhangjue .xl-zj-gong")) == 1
           and _xls2.select_one(".xl-zhangjue .xl-zj-gong").get_text(strip=True) == "大安"
           and _xls2.select_one(".xl-zhangjue .xl-zj-pos") is not None
           and _xls2.select_one(".xl-zhangjue .xl-zj-pos").get_text(strip=True) == "食指根部（寅位）"
           and len(_xls2.select(".xl-zhangjue .xl-zj-verse p")) >= 2)
        _xl_variants = [
            ("03_小六壬_爻狐验收_厚解读.md", "速喜", "中指指尖（午位）", "速喜喜来临"),
            ("03_小六壬_爻狐推广_厚解读.md", "赤口", "无名指指尖（未位）", "赤口主口舌"),
            ("03_小六壬_爻狐交付_厚解读.md", "大安", "食指根部（寅位）", "大安事事昌"),
            ("03_小六壬_爻狐打磨_厚解读.md", "赤口", "无名指指尖（未位）", "赤口主口舌"),
        ]
        for _vi, (_vfn, _vgong, _vpos, _vjue) in enumerate(_xl_variants):
            _vsrc = os.path.join(ROOT, "tests", "fixtures", _vfn)
            _vm, _vh = report_adapter.emit_from_source(
                "小六壬", _vsrc, os.path.join(tmp, f"xlr_variant_{_vi}"))
            _vs = BeautifulSoup(open(_vh, encoding="utf-8").read(), "html.parser")
            _vz = _vs.select_one(".xl-zhangjue")
            ck(f"小六壬 变体「{_vfn}」落宫掌诀与落宫同宫",
               _vz is not None
               and _vz.select_one(".xl-zj-gong") is not None
               and _vz.select_one(".xl-zj-gong").get_text(strip=True) == _vgong
               and _vz.select_one(".xl-zj-pos") is not None
               and _vz.select_one(".xl-zj-pos").get_text(strip=True) == _vpos
               and _vz.select_one(".xl-zj-verse") is not None
               and _vjue in _vz.select_one(".xl-zj-verse").get_text(" ", strip=True))
        _ljx = _soup_of("大六壬").select_one(".lj-xundun")
        _ljseals = {_s.select_one("span").get_text(strip=True): _s.select_one("b").get_text(strip=True)
                    for _s in _ljx.select(".lj-xd-seal")} if _ljx else {}
        ck("大六壬 旬遁：旬首/旬空/三传遁干齐全（主样张）",
           _ljx is not None and _ljseals.get("旬首") == "甲子"
           and _ljseals.get("旬空") in ("戌亥", "戌、亥")
           and len(_ljx.select(".lj-xd-c")) == 3
           and _ljx.select_one(".lj-xd-gan") is not None
           and _ljx.select_one(".lj-xd-gan").get_text(strip=True) == "乙"
           and len(_ljx.select(".lj-xd-c.empty")) == 1)
        _dlr_variants = [
            ("04_大六壬_生意成交_厚解读.md", "戌、亥",
             [("初传", "乙", "木"), ("中传", "空亡", None), ("末传", "辛", "金")]),
            ("04_大六壬_感情心意_厚解读.md", "戌、亥",
             [("初传", "空亡", None), ("中传", "戊", "土"), ("末传", "空亡", None)]),
            ("04_大六壬_出行顺利_厚解读.md", "戌、亥",
             [("初传", "壬", "水"), ("中传", "空亡", None), ("末传", "丙", "火")]),
        ]
        for _di, (_dfn, _dxk, _dcs) in enumerate(_dlr_variants):
            _dsrc = os.path.join(ROOT, "tests", "fixtures", _dfn)
            _dm, _dh = report_adapter.emit_from_source(
                "大六壬", _dsrc, os.path.join(tmp, f"dlr_variant_{_di}"))
            _ds = BeautifulSoup(open(_dh, encoding="utf-8").read(), "html.parser")
            _dz = _ds.select_one(".lj-xundun")
            _dseals = {_s.select_one("span").get_text(strip=True): _s.select_one("b").get_text(strip=True)
                       for _s in _dz.select(".lj-xd-seal")} if _dz else {}
            _dc = []
            if _dz is not None:
                for _c in _dz.select(".lj-xd-c"):
                    _cno = _c.select_one(".lj-xd-cno").get_text(strip=True)
                    _cg = _c.select_one(".lj-xd-gan") or _c.select_one(".lj-xd-nil")
                    _cwx = _c.select_one(".lj-xd-wx")
                    _dc.append((_cno, _cg.get_text(strip=True) if _cg else None,
                                _cwx.get_text(strip=True) if _cwx else None))
            ck(f"大六壬 变体「{_dfn}」旬遁旬首/旬空/三传遁干齐全",
               _dz is not None and _dseals.get("旬首") == "甲子" and _dseals.get("旬空") == _dxk
               and len(_dc) == 3
               and all(_dc[_i][0] == _dcs[_i][0] and _dc[_i][1] == _dcs[_i][1]
                       and (_dcs[_i][2] is None or _dc[_i][2] == _dcs[_i][2])
                       for _i in range(3)))

        # —— 12–20 九术 v3 典藏重设计（2026-12-20）：盘图重做 + 墨印题头 + 六维分尺 ——
        print("[12–20 九术 v3 典藏重设计] 盘图与图鉴结构 / CSS 注入 / 防漂移")
        _v3_cases = [
            ("12 投资占验", "投资占验", "12投资占验v3典藏重设计"),
            ("13 太乙神数", "太乙神数", "13太乙神数v3典藏重设计"),
            ("14 合婚", "合婚", "14合婚v3典藏重设计"),
            ("15 射覆", "射覆", "15射覆v3典藏重设计"),
            ("16 失物寻人", "失物寻人", "16失物寻人v3典藏重设计"),
            ("17 测字", "测字", "17测字v3典藏重设计"),
            ("18 相术", "相术", "18相术v3典藏重设计"),
            ("19 天文占", "天文占", "19天文占v3典藏重设计"),
            ("20 其他", "其他", "20其他v3典藏重设计"),
        ]
        for _lab, _sf, _mk in _v3_cases:
            _s = _soup_of(_sf)
            _c = _css_flat(_sf)
            _caps = _s.select(".xv-cap")
            _sealed = [c for c in _caps if c.select_one(".xv-seal") is not None]
            _legacy_pan = _s.select_one("figure.pan-card")
            ck(f"{_lab} v3 墨印题头全覆盖（xv-cap 均带方印）",
               len(_caps) >= 15 and len(_sealed) == len(_caps))
            ck(f"{_lab} v3 专属样式已注入（含响应式 / 墨印内联不改题头线框）",
               _mk in _c and "@media" in _c and "xv-capb>.xv-seal" in _c)
            ck(f"{_lab} v3 盘图已重建（无旧表壳 / 无通用兜底）",
               _legacy_pan is not None
               and not _s.select("at-mosaic, at-dossiers, art-ledger, chart-cols, ch-grid, art-fallback"))
        _t12 = _soup_of("投资占验")
        ck("投资占验 v3 主判盘（4 KPI + 六爻六行带六神 + 梅花三卦）",
           len(_t12.select(".tzv-pan .tzv-kpi")) == 4
           and len(_t12.select(".tzv-pan .tzv-hrow")) == 6
           and len(_t12.select(".tzv-pan .tzv-gua")) == 3
           and len(_t12.select(".tzv-pan .tzv-hshen")) == 6)

        # —— 投资占验 v5 典藏重排（2026-12-21）：双窗校勘谱 / 定案判词 / 四断语谱 / 三行笺 / 问事回执 ——
        print("[12 投资占验 v5 典藏重排] 双窗校勘 / 定案判词 / 四断语校验尺 / 三行笺 / 问事回执")
        _t12v5 = _soup_of("投资占验")
        _c12v5 = _css_flat("投资占验")
        ck("投资占验 v5 双窗校勘谱（列头 4 列 + 四行画面 + 双行值 + 差在哪）",
           len(_t12v5.select(".tz-trials > .tz-tr-head > span")) == 4
           and len(_t12v5.select(".tz-trials > .tz-tr")) == 4
           and len(_t12v5.select(".tz-trials .tz-tr .tz-tr-row")) == 8
           and len(_t12v5.select(".tz-trials .tz-tr .tz-tr-diff")) == 4)
        ck("投资占验 v5 定案判词帖（双裁 + 序印 + 判词高亮）",
           len(_t12v5.select(".tz-rulings > .tz-rl")) == 2
           and all(r.select_one(".tz-rl-no") is not None and r.select_one(".tz-rl-v") is not None
                   for r in _t12v5.select(".tz-rulings > .tz-rl"))
           and "body.tz-rulings>.tz-rl:first-of-type>.tz-rl-no{background:var(--fox-deep)!important" in _c12v5)
        _says5 = _t12v5.select(".tz-says > .tz-say")
        ck("投资占验 v5 四断语谱（01–04 序号 + 置信三段尺）",
           len(_says5) == 4
           and [s.select_one("header > b").get_text("", strip=True) for s in _says5] == ["01", "02", "03", "04"]
           and "linear-gradient(90deg,var(--jade-deep)04.2mm" in _c12v5
           and "linear-gradient(90deg,var(--ochre)04.2mm" in _c12v5)
        _steps5 = _t12v5.select_one(".tz-steps")
        ck("投资占验 v5 三行笺（一二三序 + 注印尾注）",
           _steps5 is not None
           and [s.select_one(".tz-step-no").get_text("", strip=True) for s in _steps5.select(":scope > .tz-step")] == ["一", "二", "三"]
           and _steps5.select_one(".tz-steps-note > .tz-note-seal") is not None
           and _steps5.select_one(".tz-steps-note > .tz-note-body > p") is not None)
        _recap5 = _t12v5.select_one(".tz-recap")
        ck("投资占验 v5 问事回执（问 / 盘 / 记 三段，裸段已收编）",
           _recap5 is not None
           and len(_recap5.select(".tz-rc")) == 3
           and _recap5.select_one(".tz-rc--q .tz-rc-tag") is not None
           and _recap5.select_one(".tz-rc--a .tz-rc-v") is not None
           and _recap5.select_one(".tz-rc--m .tz-rc-v") is not None
           and not [p for p in _t12v5.select("p.source-p") if "你问的是" in p.get_text()])
        ck("投资占验 v5 CSS 已注入（含响应式 / 五件重排 / 无旧 2×2 卡片）",
           "投资占验v5典藏重排" in _c12v5
           and "body.tz-trials>.tz-tr>.tz-tr-diff::before" in _c12v5
           and "body.tz-steps>.tz-step>.tz-step-no::after" in _c12v5
           and "body.tz-recap>.tz-rc-list>.tz-rc>.tz-rc-tag" in _c12v5
           and "@media" in _c12v5)
        ck("投资占验 v6 线框治理（图鉴去左右侧框，只留上下墨线）",
           "投资占验v6线框治理" in _c12v5
           and "body.tz-trials,body.tz-rulings.tz-panel,body.tz-says,body.tz-steps.tz-panel" in _c12v5
           and "body.tz-qa,body.tz-nodes,body.tz-verify,body.tz-risks,body.tz-six,body.tz-windows" in _c12v5
           and "border-left:0!important;border-right:0!important" in _c12v5)
        # —— 投资占验 v7 八件典藏重排（2026-12-21）：要目谱 / 影响谱册 / KPI节点轴 / 观景谱 / 节奏谱 / 校核帖 / 归行帖 / 墨印题头 ——
        print("[12 投资占验 v7 八件典藏重排] 要目 / 影响谱 / 节点轴 / 观景 / 节奏 / 校核 / 归行 / 题头")
        _t12v7 = _soup_of("投资占验")
        _c12v7 = _css_flat("投资占验")
        ck("投资占验 v7 主判盘节点改时间轴筹码",
           _t12v7.select_one(".tzv-pan .tzv-kpi--nodes") is not None
           and len(_t12v7.select(".tzv-pan .tzv-kpi--nodes .tzv-node-chip")) >= 2)
        ck("投资占验 v7 双列谱格去灰底发丝线并补满行（要目/观景/影响/校核）",
           "body.tz-facts.tz-panel{display:grid!important" in _c12v7
           and "gap:0!important;background:#fff!important" in _c12v7
           and bool(_t12v7.select_one(".tzi-grid > .tzi-card.tz-full"))
           and bool(_t12v7.select_one(".tz-facts > .tz-fact.tz-col-r"))
           and bool(_t12v7.select_one(".tz-verify > .tz-vf--verdict")))
        ck("投资占验 v7 八件专属样式已注入（墨印题头 / 影响谱 / 观景 / 节奏 / 校核 / 归行）",
           "投资占验v7典藏重排" in _c12v7
           and "body.tzi-grid>.tzi-card::before" in _c12v7
           and "body.tzv-kpi--nodesb.tzv-node-track" in _c12v7
           and "body.tz-views>.tz-vw>.tz-vw-h{display:contents!important}" in _c12v7
           and "body.tz-phases>.tz-ph::after" in _c12v7
           and "body.tz-verify>.tz-vf--verdict" in _c12v7
           and "body.tz-sector>.tz-sec-rows>.tz-sec-row" in _c12v7)
        _t13 = _soup_of("太乙神数")
        _c13 = _css_flat("太乙神数")
        ck("太乙神数 v3 十六宫纸本罗盘（16 格 + 中宫三算 + 神煞落宫谱）",
           len(_t13.select(".tyv-pan .tyv-cell")) == 16
           and _t13.select_one(".tyv-pan .tyv-core .tyv-ckpis") is not None
           and len(_t13.select(".tyv-pan .tyv-ck")) == 3
           and len(_t13.select(".tyv-pan .tyv-side .tyv-lg")) >= 5)
        # —— 太乙神数 v4 图鉴重设计（2026-12-21）：九宫旺衰盘 / 编目谱册 / 分数量尺 / 流式药方笺 / 全量自适应 ——
        print("[13 太乙神数 v4 图鉴重设计] 九宫旺衰盘 / 编目卡 / 分数量尺 / 双栏自检 / 流式药方笺")
        _gongs13 = _t13.select_one(".ty-gongs .ty-gc-grid")
        ck("太乙 v4 八宫旺衰改洛书九宫盘（3×3 九格满铺 + 缺位未列格 + 旺衰语义色）",
           _gongs13 is not None
           and len(_gongs13.select(":scope > .ty-gc")) == 9
           and len(_t13.select(".ty-gongs .ty-gc--p1, .ty-gongs .ty-gc--p9")) == 2
           and len(_t13.select(".ty-gongs .ty-gc[class*='ty-gc--st-']")) == 9
           and len(_t13.select(".ty-gongs .ty-gc--empty")) >= 1
           and "grid-template-rows:repeat(3,minmax(32mm,auto))!important" in _c13)
        ck("太乙 v4 盘面影响总表改双列编目卡（任意张数自动铺满，不锁 22%）",
           "body.ty-imp-card{display:grid!important" in _c13
           and "flex:11calc(50%-1px)!important" in _c13
           and "body.ty-imp-grid{display:flex!important;flex-wrap:wrap!important" in _c13
           and len(_t13.select(".ty-impact .ty-imp-card")) >= 14)
        ck("太乙 v4 主客评级补分数量尺（按实际分数出条 + 80 分刻度）",
           len(_t13.select(".ty-duel .ty-dc-meter")) == 2
           and len(_t13.select(".ty-duel .ty-dc-scale")) == 2
           and any('width:66.0%' in str(x) for x in _t13.select(".ty-duel .ty-dc-meter i"))
           and any('width:17.0%' in str(x) for x in _t13.select(".ty-duel .ty-dc-meter i"))
           and "body.ty-dc-meter::after" in _c13)
        ck("太乙 v4 断法自检收双栏均衡清单（不靠末行选择器）",
           _t13.select_one(".ty-checks .ty-ck-grid") is not None
           and len(_t13.select(".ty-checks .ty-ck-grid > .ty-ck")) == 12
           and _t13.select_one(".ty-checks").get("data-total") == "12"
           and "columns:2!important" in _c13)
        ck("太乙 v4 药方笺流式化（无绝对定位 + 方序计数器）",
           len(_t13.select(".ty-cures > .ty-cure")) == 4
           and _t13.select_one(".ty-cures .ty-cure-note") is not None
           and "position:static!important" in _c13
           and "content:\"方\"counter(tycure,cjk-ideographic)!important" in _c13
           and "content:\"方\"counter(tycure,decimal-leading-zero)!important" not in _c13
           and "body.ty-cures>.ty-cap{grid-column:1/-1!important" in _c13)
        ck("太乙 v4 分档论证清理导语冒号 + 下档论证转青玉色",
           all(not x.get_text("", strip=True).startswith(("：", ":"))
               for x in _t13.select(".ty-reason-lead"))
           and len(_t13.select(".ty-reason.ji")) == 1
           and len(_t13.select(".ty-reason.xiong")) == 1)
        ck("太乙 v4 五维改维度卷页（序号 + 标题 + 结论带 + 依据标签）",
           len(_t13.select(".ty-dim")) == 5
           and len(_t13.select(".ty-dim-h .ty-dim-no")) == 5
           and len(_t13.select(".ty-dim-h .ty-dim-title")) == 5
           and "body.ty-dim.verdict-card.vc-head{display:flex!important" in _c13)
        ck("太乙 v4 专属样式已注入（四件重排 + 响应式 + 无十六进制硬编码色漂移）",
           "13太乙神数v4图鉴重设计" in _c13
           and "body.ty-wf{--tone:var(--fox-deep)" in _c13
           and "@media(max-width:760px)" in _c13)
        # —— 太乙神数 v5 汉字典藏（2026-12-21）：全报告可见文字零阿拉伯数字 ——
        print("[13 太乙神数 v5 汉字典藏] 全报告零阿拉伯数字 / 汉字数词 / CSS 计数器汉字化")
        _t13v = BeautifulSoup(rendered.get("太乙神数", ""), "html.parser")
        for _bad in _t13v(["style", "script"]):
            _bad.decompose()
        _vis13 = _t13v.get_text("", strip=True)
        _digs13 = re.findall(r"\d", _vis13)
        ck("太乙 v5 全报告可见文字零阿拉伯数字", not _digs13,
           f"残留 {len(_digs13)} 处：{''.join(_digs13[:12])}")
        ck("太乙 v5 核心数词全改汉字（主客定算 / 评级 / 九宫 / 序数 / 维度）",
           [e.get_text(strip=True) for e in _t13.select(".ty-suan .ty-sc-num b")] == ["十六", "三", "二十二"]
           and [e.get_text(strip=True) for e in _t13.select(".ty-duel .ty-dc-score b")] == ["六十六", "十七"]
           and all(e.get_text(strip=True) == "分" for e in _t13.select(".ty-duel .ty-dc-score em"))
           and [e.get_text(strip=True) for e in _t13.select(".ty-gongs .ty-gc-grid > .ty-gc header b")]
               == ["巽宫", "离宫", "坤宫", "震宫", "中宫", "兑宫", "艮宫", "坎宫", "乾宫"]
           and [e.get_text(strip=True) for e in _t13.select(".ty-dim-no")] == ["一", "二", "三", "四", "五"]
           and all(e.get_text(strip=True) == "维度" for e in _t13.select(".ty-dim-kick"))
           and all(not re.search(r"\d", e.get_text())
                   for e in _t13.select(".ty-impact .ty-imp-no, .ty-score .ty-rs-no, "
                                        ".ty-checks .ty-ck-q i, .ty-stages .ty-stg-no")))
        ck("太乙 v5 CSS 计数器全汉字（章节 / 盘眼 / 判词 / 分类 / 药方）",
           "13太乙神数v5汉字典藏" in _c13
           and "counter(sec,cjk-ideographic)!important" in _c13
           and "counter(pei,cjk-ideographic)!important" in _c13
           and "counter(fv,cjk-ideographic)!important" in _c13
           and "counter(tycat,cjk-ideographic)!important" in _c13
           and "counter(tycure,cjk-ideographic)!important" in _c13
           and "content:\"0\"counter(tycat)!important" not in _c13)
        ck("太乙 v5 汉字数词版式自适应（编目轨 / 评级 / 分档栏加宽）",
           "body.ty-imp-card{grid-template-columns:18mmminmax(0,1fr)!important" in _c13
           and "body.ty-sc-numb{font-size:29pt!important" in _c13
           and "body.ty-dc-scoreb{font-size:33pt!important" in _c13
           and "body.ty-rs-row,body.ty-dd-row{grid-template-columns:16mmminmax(0,1fr)!important" in _c13)
        _t14 = _soup_of("合婚")
        ck("合婚 v3 两造合婚双盘（男/女四柱各四 + 对看三行 + 六维分尺 + 合计）",
           len(_t14.select(".hhv-pan .hhv-pillars")) == 2
           and len(_t14.select(".hhv-pan .hhv-pillar")) == 8
           and len(_t14.select(".hhv-pan .hhv-irow")) == 3
           and len(_t14.select(".hhv-pan .hhv-mc")) == 6
           and _t14.select_one(".hhv-pan .hhv-total b") is not None
           and _t14.select_one("figure.pan-card.hh-pan table.cp-tbl") is None)
        ck("合婚 v4 六维评鉴（六卡定性方章 + 合览条 + 去数值分尺）",
           len(_t14.select(".hh-dims .hhv4-dim")) == 6
           and len(_t14.select(".hh-dims .hhv4-stamp")) == 6
           and len(_t14.select(".hh-dims .hhv4-dimsum")) == 1
           and len(_t14.select(".hh-dims .hhv-dmeter")) == 0
           and len(_t14.select(".hh-dims .hhv4-dim--ji")) >= 1
           and len(_t14.select(".hh-dims .hhv4-dim--xiong")) >= 1)
        ck("合婚 v4 双盘五行立牌 + 十神签 + 逐柱关系带 + 定性合计",
           len(_t14.select(".hhv4-pan .hhv4-relbar .hhv-rel")) == 4
           and len(_t14.select(".hhv4-pan .hhv4-ts")) == 8
           and len(_t14.select(".hhv4-pan .hhv4-gz")) == 16
           and len(_t14.select(".hhv4-pan .hhv-mc")) == 6
           and all(re.fullmatch(r"大吉|吉|小吉|平|小凶|凶|大凶", b.get_text(strip=True))
                   for b in _t14.select(".hhv4-pan .hhv-mc b"))
           and _t14.select_one(".hhv4-pan .hhv4-total .hhv4-tv") is not None
           and "下婚" in _t14.select_one(".hhv4-pan .hhv4-total .hhv4-tv").get_text())
        ck("合婚 v4 四柱全量谱（四栏 + 五行干支 + 主星/藏干）",
           len(_t14.select(".hhv4-pillars .hhv4-ph")) == 4
           and len(_t14.select(".hhv4-pillars .hhv4-gz")) == 16
           and len(_t14.select(".hhv4-pillars .hhp-main")) == 8
           and len(_t14.select(".hhv4-pillars .hhp-hg")) >= 20
           and _t14.select_one(".hhv4-pillars .hhv4-assume") is not None)
        ck("合婚 v4 逐柱校勘（三柱判词方章 + 无旧该柱分）",
           len(_t14.select(".hhv4-compare .hhv4-cm")) == 3
           and len(_t14.select(".hhv4-compare .hhv4-stamp")) == 3
           and all(l.get_text(strip=True) == "本柱判词"
                   for l in _t14.select(".hhv4-compare .hh-cm-score i"))
           and not any("该柱分" in t for t in _t14.stripped_strings))
        _rk14 = _t14.select(".hhv4-ranks .hhv4-step")
        ck("合婚 v4 品第谱（六阶阶梯 + 本盘落档 + 去数值分带）",
           len(_rk14) == 6
           and _rk14[0].select_one(".hh-rk-name").get_text(strip=True) == "下下"
           and _rk14[-1].select_one(".hh-rk-name").get_text(strip=True) == "上上"
           and _t14.select_one(".hhv4-ranks .hhv4-step.current .hh-rk-cur") is not None
           and len(_t14.select(".hhv4-ranks .hh-rk-band")) == 0
           and _t14.select_one(".hhv4-ranks .hhv4-rk-hero b") is not None)
        ck("合婚 v4 六维一句话按吉/平/凶着色（六卡六章）",
           len(_t14.select(".hhv4-six .hhv4-sx")) == 6
           and len(_t14.select(".hhv4-six .hhv4-sx-mark")) == 6
           and len(_t14.select(".hhv4-six .hhv4-sx--ji")) >= 1
           and len(_t14.select(".hhv4-six .hhv4-sx--xiong")) >= 1)
        _b14 = BeautifulSoup(str(_t14.select_one("body")), "html.parser")
        for _x in _b14.select("style,script,svg"):
            _x.decompose()
        _v14 = _b14.get_text("", strip=True)
        ck("合婚 v5 用户版数字口径：年份/日期用阿拉伯数字，评分数字与正负分退场",
           "2026" in _v14 and "2030" in _v14 and "1990年5月15日" in _v14
           and re.search(r"[〇一二三四五六七八九]{4}", _v14) is None
           and re.search(r"[+＋−]\s*\d|\d+\s*分\s*(?:判|→)|\d+\s*/\s*\d+\s*记分", _v14) is None
           and "计分" not in _v14 and "函数" not in _v14 and "总分与等级" not in _v14
           and "旺衰分、生肖" not in _v14,
           str(re.findall(r".{0,12}(?:[〇一二三四五六七八九]{4}|[+＋−]\s*\d|\d+\s*分).{0,12}", _v14)[:4]))
        ck("合婚 v5 纸本典藏重排（两造底色谱 + 2026 五年历书 + 六阶阶梯 + 六鉴）",
           (_t14.body.get("data-hh-v5") == "1")
           and len(_t14.select(".hh5-notes .hh5-nt")) == 2
           and len(_t14.select(".hh5-notes .hh5-nt-note")) == 1
           and [e.get_text(strip=True) for e in _t14.select(".hhv4-pillars .hh5-no")]
               == ["01", "02", "03", "04"]
           and [e.get_text(strip=True) for e in _t14.select(".hhv4-dims .hhv4-dim .hh5-no")]
               == ["01", "02", "03", "04", "05", "06"]
           and [e.get_text(strip=True) for e in _t14.select(".hhv4-six .hh-sx-no")]
               == ["01", "02", "03", "04", "05", "06"]
           and [e.get_text(strip=True) for e in _t14.select(".hh-triggers .hh-tg-no")]
               == ["01", "02", "03"]
           and len(_t14.select(".hh-years .hh5-yr--good")) == 1
           and [e.get_text(strip=True) for e in _t14.select(".hh-years .hh-yr > header b")]
               == ["2026", "2027", "2028", "2029", "2030"]
           and len(_t14.select(".hh-argue .hh5-pt .hh5-pk")) >= 3
           and len(_t14.select(".hh-cert .hh-ct-i")) == 3)
        ck("合婚 v5 合计横匾 + 四则对勘簿 + 读图三则（去 p 长段换行）",
           _t14.select_one(".hhv4-pan .hh5-total .hh5-tot-seal") is not None
           and len(_t14.select(".hhv4-pan .hh5-total .hh5-tt")) == 3
           and [e.get_text(strip=True) for e in _t14.select(".hh-clash .hh-cl > header b")]
               == ["冲突 01", "冲突 02", "冲突 03", "冲突 04"]
           and len(_t14.select(".hh-clash .hh-cl-pair .hh-cl-a")) == 4
           and len(_t14.select(".hh-clash .hh-cl-fix")) == 4
           and _t14.select_one(".hh-clash .hh-cl-a .hh5-mid") is not None
           and all("0" not in e.get_text() for e in _t14.select(".hh-clash .hh-cl-a, .hh-clash .hh-cl-b"))
           and len(_t14.select(".hh-legend .hh5-lg")) == 3
           and len(_t14.select(".hh-legend .hh5-lg-nav > div")) == 4
           and len(_t14.select(".hh-legend .hh5-lg-keys > div")) == 4
           and len(_t14.select(".hh-legend .hh5-lg-sent")) >= 3
           and _t14.select_one(".hh-legend .hh5-lg-sym") is not None
           and _t14.select_one(".hh-legend .hh5-lg-sym").get_text(strip=True) == "假"
           and len(_t14.select("p.source-p.point")) == len(_t14.select("p.source-p.point.hh5-pt"))
           and len(_t14.select("p.source-p.point.hh5-pt .hh5-pk")) == len(_t14.select("p.source-p.point"))
           and _t14.select_one(".hh-classic p.hh5-pt .hh5-pk") is not None
           and "网页图版" not in _v14 and "上列盘图为盘面骨架" not in _v14)
        _cm = _t14.select_one(".hhv4-compare.hh5-compare")
        ck("合婚 v5.3 四柱逐柱对勘谱（左轨行标 × 柱位列 + 男女分行 + 五行干支）",
           _cm is not None and _cm.get("data-cm-cols") == "3"
           and [e.get_text(strip=True) for e in _cm.select(".hh5-cm-rail .hh5-cmr")]
               == ["柱位", "男柱", "女柱", "干关系", "支关系", "判词"]
           and len(_cm.select("article.hhv4-cm")) == 3
           and [e.get_text(strip=True) for e in _cm.select(".hh5-cm-no")] == ["01", "02", "03"]
           and len(_cm.select(".hh5-cm-sub")) == 3
           and len(_cm.select(".hh5-cm-gz--m")) == 3
           and len(_cm.select(".hh5-cm-gz--f")) == 3
           and len(_cm.select(".hh5-cm-gz--m > b i")) == 6
           and len(_cm.select(".hh5-cm-gz--f > b i")) == 6
           and len(_cm.select(".hhv4-cm > .hh-cm-row.hh5-cm-zhi")) == 3
           and len(_cm.select(".hhv4-cm > .hh-cm-score.hh5-cm-vd .hhv4-stamp")) == 3
           and len(_cm.select(".hh-cm-pair")) == 0)
        ck("合婚 v5.3 盘面解读合规（六节均走 verdict-card 术语解读 + 白话/提醒点格）",
           len(_t14.select("section.hh-pos.hh5-pos")) == 6
           and all(sec.select_one(".verdict-card .vc-head .vc-conclusion") is not None
                   and all(p.select_one(".p-label") is not None and p.select_one(".hh5-pk") is not None
                           for p in sec.select(".verdict-card .source-p.point.hh5-pt"))
                   and len(sec.select(".verdict-card .source-p.point.hh5-pt")) >= 1
                   for sec in _t14.select("section.hh-pos.hh5-pos")))
        _c14 = _css_flat("合婚")
        ck("合婚 v5 CSS 已注入（v5 典藏重排 + 响应式）",
           "14合婚v5婚书合璧" in _c14 and "data-hh-v5" in _c14
           and ".hh5-yr--good" in _c14 and "@media" in _c14)
        _t15 = _soup_of("射覆")
        ck("射覆 v3 三传取象盘（三传权重牌 + 六维画像格 + 盲区签）",
           len(_t15.select(".sfv-pan .sfv-ch")) == 3
           and len(_t15.select(".sfv-pan .sfv-ch.main")) == 1
           and len(_t15.select(".sfv-pan .sfv-dim")) == 6
           and len(_t15.select(".sfv-pan .sfv-blind .sfv-bchips em")) >= 1)
        _t16 = _soup_of("失物寻人")
        ck("失物寻人 v3 三术盘图（九宫寻物盘 / 六爻卦象盘 / 金口诀四位立盘）",
           len(_t16.select("figure.pan-card.swv-pan")) == 3
           and len(_t16.select(".swv-fw .swv-grid .swv-cell")) == 9
           and _t16.select_one(".swv-fw .swv-cell--on .swv-cpin") is not None
           and len(_t16.select(".swv-fw .swv-step")) == 4
           and len(_t16.select(".swv-fw .swv-irow")) >= 3
           and len(_t16.select(".swv-yao .swv-hline")) == 6
           and len(_t16.select(".swv-yao .swv-row")) == 6
           and len(_t16.select(".swv-jk .swv-jk-cell")) == 4
           and len(_t16.select(".swv-jk .swv-jk-note")) >= 4)
        _t17 = _soup_of("测字")
        ck("测字 v3 纸本米字格测字帖（米字格 + 五栏账册）",
           len(_t17.select(".czv-pan .czv-mige")) == 1
           and len(_t17.select(".czv-pan .czv-mige .czv-diag")) == 2
           and len(_t17.select(".czv-pan .czv-row")) == 5
           and len(_t17.select(".czv-pan .czv-k .xv-seal")) == 5)
        _t18 = _soup_of("相术")
        ck("相术 v3 面相三停分区盘（左三停纵带 + 右已给/未给/断点三栏）",
           len(_t18.select(".xsv-pan .xsv-band")) == 3
           and len(_t18.select(".xsv-pan .xsv-obs")) >= 3
           and len(_t18.select(".xsv-pan .xsv-side .xsv-sb")) == 3
           and len(_t18.select(".xsv-pan .xsv-band-tag .xv-seal")) == 3)
        _t19 = _soup_of("天文占")
        ck("天文占 v3 天象象目谱（总览计数 + 2×3 象目格 + 吉凶分色）",
           len(_t19.select(".twv-pan .twv-item")) == 6
           and len(_t19.select(".twv-pan .twv-item.v-ji, .twv-pan .twv-item.v-xiong, "
                              ".twv-pan .twv-item.v-mix")) >= 3
           and len(_t19.select(".twv-pan .twv-sum .twv-sc")) == 4)
        _t20 = _soup_of("其他")
        ck("其他 v3 易林卦象盘（左大卦画立牌 + 右六爻账册）",
           len(_t20.select(".qtv-pan .qtv-hline")) == 6
           and len(_t20.select(".qtv-pan .qtv-row")) == 6
           and len(_t20.select(".qtv-pan .qtv-board .qtv-hpin")) >= 2
           and len(_t20.select(".qtv-pan .qtv-lq[class*='qtv-lq--']")) == 6)

        # —— 15–20 六术 v4 典藏册页（2026-12-22）——
        # 共用基座：body[data-xv4] + 册页框 + 统一题头 + 判词账（空点转小标，不留空栏）
        print("[15–20 六术 v4 典藏册页] 册页框 / 判词账 / 名物笺 / 逐术重排")
        for _lab, _sf in (("15 射覆", "射覆"), ("16 失物寻人", "失物寻人"),
                          ("17 测字", "测字"), ("18 相术", "相术"),
                          ("19 天文占", "天文占"), ("20 其他", "其他")):
            _vs = _soup_of(_sf)
            _vc = _css_flat(_sf)
            _pts = _vs.select("p.source-p.point.xv4-pt")
            _empty_pts = [p for p in _pts
                          if not (p.select_one(":scope > .xv4-pk")
                                  and p.select_one(":scope > .xv4-pk").get_text(strip=True))]
            ck(f"{_lab} v4 册页作用域已注入", _vs.body.get("data-xv4") == "1",
               str(_vs.body.get("data-xv4")))
            ck(f"{_lab} v4 册页框 / 统一题头齐全",
               len(_vs.select(".xv4-panel")) >= 10 and len(_vs.select(".xv4-cap")) >= 15,
               f"panel={len(_vs.select('.xv4-panel'))} cap={len(_vs.select('.xv4-cap'))}")
            ck(f"{_lab} v4 判词账无空栏（标签点转小标）",
               len(_pts) >= 30 and not _empty_pts,
               f"pts={len(_pts)} empty={len(_empty_pts)}")
            ck(f"{_lab} v4 共用基座样式已注入（判词账 / 名物笺 / 流式响应）",
               "xv4-pt" in _vc and "xv4-panel" in _vc and "at-gloss" in _vc)
            ck(f"{_lab} v4 名物笺（at-gloss 双栏改写）",
               ".at-gloss{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important" in _vc
               and "counter-reset:xv4gl!important" in _vc)

        _s15v = _soup_of("射覆")
        ck("射覆 v4 五关核验谱（表头 5 列 + 五行 + 语义左条）",
           len(_s15v.select(".sf4-conds .sf4-condhead > span")) == 5
           and len(_s15v.select(".sf4-conds .sf4-condrow")) == 5
           and len(_s15v.select(".sf4-conds .sf4-condrow--cin")) >= 1
           and len(_s15v.select(".sf4-conds .sf4-condrow--jade")) >= 1)
        ck("射覆 v4 候选牌（01–06 序号 + 双列取象账）+ 四鉴 2×2",
           len(_s15v.select(".sf-cands .sf4-cand-no")) == 6
           and ".sf-cert{grid-template-columns:repeat(2,minmax(0,1fr))!important" in _css_flat("射覆")
           and len(_s15v.select(".sf-bands .sf-band")) == 7
           and len(_s15v.select(".sf-imp-grid .sf-imp-card")) >= 8
           and "flex:11calc(50%-1px)!important" in _css_flat("射覆"))
        _s16v = _soup_of("失物寻人")
        ck("失物寻人 v4 六维维度卷页（左轨 + 右栏判词账）",
           len(_s16v.select(".sw-dim[data-sww4='1']")) == 6
           and 'grid-template-areas:"headvchead""headvcbody"!important' in _css_flat("失物寻人")
           and ".sw-dim.vc-head{grid-area:vchead!important" in _css_flat("失物寻人"))
        ck("失物寻人 v4 三术合议牌 01–03 + 七阶阶尺（data-step 1–7）",
           len(_s16v.select(".sw-splits .sw-sp .sw4-no")) == 9
           and len(_s16v.select(".sw-ladder .sw-band[data-step]")) == 7
           and "counter-reset:swband!important" in _css_flat("失物寻人"))
        ck("失物寻人 v4.2 金口诀式盘（主名/属性签/位注）+ 动象判词账 + 断案账",
           len(_s16v.select(".sw-jk .sw-four-c .sw-four-main")) == 4
           and len(_s16v.select(".sw-jk .sw-four-c .sw-four-meta")) == 4
           and len(_s16v.select(".sw-jk .sw-four-c .sw-four-note")) == 4
           and len(_s16v.select(".sw-jk .sw-four-meta.sw-meta--ji")) >= 1
           and len(_s16v.select(".sw-jk .sw4-sub")) >= 2
           and len(_s16v.select(".sw-jk .sw-dongs .sw-dong")) >= 2
           and all(x.find("i") is not None and x.find("b") is not None and x.find("p") is not None
                   for x in _s16v.select(".sw-jk .sw-dongs .sw-dong"))
           and len(_s16v.select(".sw-jk .sw-dongs .sw-dong.core .sw4-core-tag"))
           == len(_s16v.select(".sw-jk .sw-dongs .sw-dong.core"))
           and len(_s16v.select(".sw-jk .sw-jkf .sw-tile")) >= 3
           and "counter-reset:swdong!important" in _css_flat("失物寻人")
           and "grid-template-columns:8mm26mmminmax(0,1.02fr)minmax(0,1.24fr)!important" in _css_flat("失物寻人")
           and "counter-reset:swdan!important" in _css_flat("失物寻人")
           and "grid-template-columns:30mmminmax(0,1.04fr)minmax(0,1.2fr)!important" in _css_flat("失物寻人")
           and "五动·" not in _s16v.select_one(".sw-jk .sw-cap").get_text())
        ck("失物寻人 v4.2 影响索引账 + 七阶标尺刻度轨（动态分值 · 现位狐橙）",
           len(_s16v.select(".sw-impact .sw-imp-card")) >= 10
           and "grid-template-columns:13mm34mmminmax(0,1.02fr)minmax(0,1.16fr)!important" in _css_flat("失物寻人")
           and len(_s16v.select(".sw-ladder .sw-band.current")) == 1
           and "counter-reset:swband!important" in _css_flat("失物寻人")
           and "box-shadow:inset02.4pt0var(--fox-deep)!important" in _css_flat("失物寻人")
           and "落「" in _s16v.select_one(".sw-ladder .sw-cap").get_text()
           and "两档之间" not in _s16v.select_one(".sw-ladder .sw-cap").get_text())
        ck("失物寻人 v4.2 应期刻度牌（期牌轨 + 主句 + 括注 + 空刻度尺）",
           len(_s16v.select(".sw-forecast .sw-fc-rail")) == 1
           and len(_s16v.select(".sw-forecast .sw-fc-main .sw-fc-p")) == 1
           and len(_s16v.select(".sw-forecast .sw-fc-note")) == 1
           and len(_s16v.select(".sw-forecast .sw-fc-meter")) == 1
           and "grid-template-columns:24mmminmax(0,1fr)!important" in _css_flat("失物寻人")
           and "writing-mode:vertical-rl!important" in _css_flat("失物寻人"))
        _s17v = _soup_of("测字")
        ck("测字 v4 法帖卡（33mm 左题签轨 + 01–05 序）+ 维度卷页",
           len(_s17v.select(".cz-method > header .cz4-mno")) == 5
           and len(_s17v.select(".cz-dim")) == 6
           and ".cz-method{display:grid!important;grid-template-columns:33mmminmax(0,1fr)!important" in _css_flat("测字")
           and 'grid-template-areas:"headconcl""headmid""headsrc""headneg"!important' in _css_flat("测字"))
        ck("测字 v4 对勘牌甲乙签 + 三阶时序谱 + 七刻标尺",
           len(_s17v.select(".cz4-side")) == 6
           and len(_s17v.select(".cz-stages .cz-stg")) == 3
           and "repeating-linear-gradient(90deg,transparent0calc(14.2857%-.5pt)" in _css_flat("测字"))
        _s18v = _soup_of("相术")
        ck("相术 v4 五件套判词账（6×4 条 + 结论题头去圈号）+ 事实清册 2 列",
           len(_s18v.select(".xs-five .xv4-pt")) == 24
           and all((x.select_one(":scope > .p-label") is not None)
                   for x in _s18v.select(".xs-five .xv4-pt"))
           and _s18v.select_one(".xs-five .vc-head > span").get_text(strip=True) == "结论"
           and len(_s18v.select(".xs-facts .xs-f")) == 11
           and ".xs-facts{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important" in _css_flat("相术"))
        ck("相术 v4 三停谱 / 五官谱 / 十二宫谱 / 两说对勘",
           len(_s18v.select(".xs-santing .xs-st")) == 3
           and len(_s18v.select(".xs-organs .xs-org")) == 4
           and len(_s18v.select(".xs-palaces .xs-pal")) == 7
           and len(_s18v.select(".xs-pairs .xs4-side")) == 6
           and len(_s18v.select(".xs-six .xs-six-card")) == 6)
        _s19v = _soup_of("天文占")
        ck("天文占 v4 黄道星位谱（12 宫带 + 7 星位 + 7 政落位账）",
           len(_s19v.select(".tw-sky .tw-zsign")) == 12
           and len(_s19v.select(".tw-sky .tw-mk")) == 7
           and len(_s19v.select(".tw-plate .tw-prow")) == 7
           and ".tw-zsign:nth-child(even){background:#F7F4EC!important}" in _css_flat("天文占"))
        ck("天文占 v4 三阶品第谱 / 占辞案 / 四余 2×2 / 异说三栏",
           len(_s19v.select(".tw-tiers .tw-tier")) == 3
           and ".tw-tiers{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important" in _css_flat("天文占")
           and len(_s19v.select(".tw-rems .tw-rem")) == 4
           and len(_s19v.select(".tw-says .tw-say")) == 3
           and len(_s19v.select(".tw-clauses .tw-clause")) >= 5)
        _s20v = _soup_of("其他")
        ck("其他 v4 四步检索谱 / 取象链谱 / 林辞签",
           len(_s20v.select(".qt-lookup .qt-lk-col")) == 4
           and "grid-template-columns:repeat(4,minmax(0,1fr))!important" in _css_flat("其他")
           and len(_s20v.select(".qt-chain .qt-chain-row")) == 3
           and len(_s20v.select(".qt-chant .qt-chant-row")) >= 6
           and ".qt-chain{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important" in _css_flat("其他"))
        ck("其他 v4 卦体档案 2 列 / 两派并议 / 四层校分",
           len(_s20v.select(".qt-board .qt-tiles .qt-tile")) == 10
           and ".qt-tiles{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important" in _css_flat("其他")
           and len(_s20v.select(".qt-diverge .qt-sec")) == 2
           and len(_s20v.select(".qt-rates .qt-rate")) == 4
           and len(_s20v.select(".qt-whys .qt-why")) == 5)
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
