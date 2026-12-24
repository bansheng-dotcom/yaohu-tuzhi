# -*- coding: utf-8 -*-
"""多术互参合并报告回归测试（cross_report）。

覆盖：
  1. 同侧一致 / 同侧冲突降级 / 异侧互补 的融合裁决；
  2. 单份输入拒收、同术重复拒收；
  3. 端到端 `cross_report.build`：从单术报告 .md 与 .html 合成一份合并报告，
     过形制门并产出专属组件（xh-arts / art-cross / xh-fuse / art-board--ji|bi / bh-summary）。
"""
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import Checker, bootstrap  # noqa: E402

bootstrap()

from util import cross_report  # noqa: E402

CK = Checker("互参·")

MH_MD = """# 梅花断卦报告

| 项 | 内容 |
|---|---|
| 方法 | 梅花 |
| 占期 | 2026-12-23 21:20 |
| 问事 | 明日运势如何 |
| 综合结论 | 体克用小吉但体休，宜省力防收尾口舌。 |

## 五、一眼摘要

### 5.1 一句话定性与总断

**一句话结论**：体克用小吉但体休，宜省力防收尾口舌。

### 5.2 七级评级：中下（51/100）

七级评级：中下。综合 51/100。

## 八、应期

### 8.1 三法并列

卦数 6 日/周/月粗刻度；动爻 3 作近端观察点。

## 九、趋吉避凶

### 9.1 趋吉

- 抓关键少铺张：只盯一两件要紧事。

### 9.2 避凶

- 忌收尾硬争：开头把规矩说清。

### 9.4 今日可行的一小步

今晚写下明日最要紧的一件事与一条规矩。

## 风险边界

本报告只给明日走势顺逆与阻力参考，不给具体金额与承诺日期。
"""

ZR_MD = """# 择日断卦报告

| 项 | 内容 |
|---|---|
| 方法 | 择日 |
| 占期 | 2026-12-23 21:20 |
| 问事 | 明日运势如何 |
| 综合结论 | 成日、青龙、月德，宜出行入宅，忌动土安床。 |

## 4、一眼摘要

### 4.1 一句话总断

**一句话结论**：成日可用，宜出行入宅，忌动土安床。

### 4.3 七级评级：中上（72/100）

七级评级：本日「中上」。综合 72/100。

## 应期

当日十二时辰无吉时，退守平时。

## 趋吉避凶

### 趋吉

- 正事可办：出行入宅祭祀谈正事可用。

### 避凶

- 忌动土安床：本日硬忌，改天为宜。

### 今日可行的一小步

把要办的正事排在白天，动土安床改天。

## 风险边界

本报告只论当日宜忌，不替婚嫁立约定死日期。
"""

XL_GOOD_MD = MH_MD.replace("梅花", "小六壬").replace("体克用小吉但体休，宜省力防收尾口舌。",
                                                "前顺后空，前段可进后段防落空。")
XL_CONFLICT_MD = (MH_MD.replace("梅花", "小六壬")
                  .replace("体克用小吉但体休，宜省力防收尾口舌。", "时宫空亡收尾落空。")
                  .replace("七级评级：中下", "七级评级：下下")
                  .replace("中下（51/100）", "下下（18/100）").replace("51/100", "18/100"))
MH_GOOD_MD = (MH_MD.replace("七级评级：中下", "七级评级：上吉")
              .replace("中下（51/100）", "上吉（88/100）").replace("51/100", "88/100"))


def _write(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


def test_fusion(tmp):
    mh = cross_report.parse_source(_write(tmp, "梅花_明日运势.md", MH_MD))
    zr = cross_report.parse_source(_write(tmp, "择日_明日运势.md", ZR_MD))
    xl = cross_report.parse_source(_write(tmp, "小六壬_明日运势.md", XL_GOOD_MD))
    xlb = cross_report.parse_source(_write(tmp, "小六壬_冲突.md", XL_CONFLICT_MD))
    mhg = cross_report.parse_source(_write(tmp, "梅花_上吉.md", MH_GOOD_MD))

    CK.check("梅花识别", mh["art"], "梅花易数")
    CK.check("择日识别", zr["art"], "择日")
    CK.check("梅花评级", mh["grade"], "中下")
    CK.check("择日评级", zr["grade"], "中上")
    CK.check("一句话去噪", "涂青玉" not in mh["one_line"], True)

    f_ok = cross_report.fuse([mh, xl, zr])
    CK.check("同侧不同口径+异侧互补→分层并列", f_ok["verdict"], "分层并列")
    CK.check("无降级", f_ok["downgrade"], False)
    pair_ok = next(p for p in f_ok["pairs"] if p["a"] == "梅花" and p["b"] == "小六壬")
    CK.check("梅花×小六壬 同侧不同口径→并列", (pair_ok["relation"], pair_ok["mark"]), ("分层", "并列"))
    pair_c = next(p for p in f_ok["pairs"] if p["b"] == "择日")
    CK.check("梅花×择日 异侧互补", (pair_c["relation"], pair_c["mark"]), ("互补", "互补"))

    # 细盘 vs 粗档不再判冲突、不降级
    f_bad = cross_report.fuse([mhg, xlb])
    CK.check("细盘×粗档→分层并列", f_bad["verdict"], "分层并列")
    CK.check("口径差不判冲突、不降级", f_bad["downgrade"], False)
    CK.check("口径差置信不降", f_bad["confidence"], "中")
    md_bad = cross_report.compose_markdown([mhg, xlb], f_bad)
    CK.check("口径差正文不写降级结论", "（信号冲突，仅供参考）" in md_bad, False)

    # 同口径（细盘 vs 细盘）吉凶相反仍判信号冲突
    ly_bad = _write(tmp, "六爻_上吉.md", MH_GOOD_MD.replace("梅花", "六爻"))
    mh_worst = _write(tmp, "梅花_下下.md", MH_GOOD_MD.replace("上吉", "下下").replace("88/100", "12/100"))
    ly = cross_report.parse_source(ly_bad)
    mhw = cross_report.parse_source(mh_worst)
    f_pure = cross_report.fuse([ly, mhw])
    CK.check("同口径吉凶相反→信号冲突", f_pure["verdict"], "信号冲突")
    CK.check("同口径冲突强制降级", f_pure["downgrade"], True)


def test_guards(tmp):
    mh_p = _write(tmp, "梅花_明日运势.md", MH_MD)
    dup_p = _write(tmp, "梅花_副本.md", MH_MD)
    try:
        cross_report.build([mh_p], out_prefix="single")
        CK.ck("单份输入应拒绝", False)
    except ValueError as e:
        CK.ck("单份输入被拒", "至少需要两份" in str(e), str(e)[:40])
    try:
        cross_report.build([mh_p, dup_p], out_prefix="dup")
        CK.ck("同术重复应拒绝", False)
    except ValueError as e:
        CK.ck("同术重复被拒", "重复" in str(e), str(e)[:40])
    CK.ck("拒绝后未落盘", not os.path.exists(os.path.join(os.environ["YAOHU_WORKPLACE"], "report", "dup.html")))


def test_build(tmp):
    mh_p = _write(tmp, "梅花_明日运势.md", MH_MD)
    zr_p = _write(tmp, "择日_明日运势.md", ZR_MD)
    xl_p = _write(tmp, "小六壬_明日运势.md", XL_GOOD_MD)
    res = cross_report.build([mh_p, xl_p, zr_p], out_prefix="多术互参_明日运势",
                             question="明日运势如何", moment="2026-12-23 21:20", gate=True)
    CK.ck("输出 md 存在", os.path.isfile(res["md"]))
    CK.ck("输出 html 存在", os.path.isfile(res["html"]))
    CK.ck("合并底稿留档", os.path.isfile(res["draft"]) and os.path.dirname(res["draft"]).endswith("drafts"))
    md = open(res["md"], encoding="utf-8").read()
    html = open(res["html"], encoding="utf-8").read()
    for kw in ("对勘总表", "维度信号对照", "融合三态", "综合结论", "趋吉避凶", "风险边界",
               "梅花", "小六壬", "择日"):
        CK.ck("正文含「%s」" % kw, kw in md)
    for cls in ("xh-arts", "xh-art", "art-cross", "xh-compare-board", "xh-fusion-board",
                "art-board--ji", "art-board--bi", "bh-summary", "step-line", "art-note-line",
                # 表→图 重绘后的互参专属图版（2–20 术通用）
                "xh-role", "xh-caliber", "xh-duikan", "xh-ruling", "xh-why", "xh-yingqi",
                # 行动盘（卷首章 + 术签 + 动作题 + 依据）与五维裁决账（维度侧栏 + 逐条明细）
                "xh-ab-hub", "xh-ab-art", "xh-vd-side", "xh-vd-item"):
        CK.ck("HTML 含组件类 .%s" % cls, cls in html)
    CK.ck("HTML 无兜底盒 art-fallback", 'class="art-fallback' not in html and " art-fallback" not in html)
    body_only = re.sub(r"<style[\s\S]*?</style>", "", html.split("<body", 1)[-1])
    CK.ck("正文不泄漏 markdown 表格语法",
          "| 优先" not in body_only and "|---" not in body_only and "**" not in body_only)
    CK.ck("正文无裸表（表已重绘成图）", "<table" not in html.split("xh-embed-css")[0])
    CK.ck("章节题牌补齐副标题", html.count('class="h2-sub"') >= 6)
    CK.ck("展卷框与题牌样式晚于源样式注入",
          'id="xh-embed-css"' not in html or
          html.find('id="xh-embed-css"') < html.find('id="xh-layout-css"'))


def test_html_input(tmp):
    html_doc = """<html><body>
    <h1>小六壬断卦报告</h1>
    <p>问事：明日运势如何</p><p>占期：2026-12-23 21:20</p>
    <h2>一句话结论</h2><p>明日的走势是「前顺后空、收尾落空」。</p>
    <h2>5.2 七级评级：中下（52/100）</h2><p>七级评级：中下</p>
    <h2>应期</h2><p>三日内看近端动静，六日左右看主刻度。</p>
    <h2>趋吉避凶</h2><h3>趋吉</h3><ul><li>前段可推进要点先做</li></ul>
    <h3>避凶</h3><ul><li>后段别下重注防落空</li></ul>
    <h3>今日可行的一小步</h3><p>今天先把明日最要紧的一件事写下来。</p>
    <h2>风险边界</h2><p>本报告只给走势参考，不给具体金额与承诺日期。</p>
    </body></html>"""
    p = _write(tmp, "小六壬_明日运势.html", html_doc)
    r = cross_report.parse_source(p)
    CK.check("HTML 输入识别术法", r["art"], "小六壬")
    CK.check("HTML 输入评级", r["grade"], "中下")
    CK.ck("HTML 输入一句话", "前顺后空" in r["one_line"], r["one_line"])


def test_embed_panels(tmp):
    """HTML 输入：原盘图 / 本术图鉴 / 源样式应原样嵌入合并报告（一术一盘展卷）。"""
    css_pad = "/* pad */ .xl-pan{display:block} " + ("/*x*/ " * 4000)
    html_doc = f"""<html><head><style>{css_pad}
    body[data-shufa="xiaoliuren"] .xl-orbit{{color:red}}
    </style></head><body data-shufa="xiaoliuren">
    <section class="pan-essence"><div class="pe-grid">
      <div class="pe-item"><span>月宫</span><b>小吉</b></div>
      <div class="pe-item"><span>时宫</span><b>空亡</b></div>
    </div></section>
    <h2>盘面事实</h2>
    <h3>1.1 盘图</h3>
    <figure class="pan-card pn-wheel6 xl-pan"><div class="pan-cap">六宫盘图</div>
      <div class="xl-orbit"><b>大安</b><b>留连</b></div></figure>
    <div class="xl-legend">读法</div>
    <div class="xl-steps"><span>三步掐指</span></div>
    <div class="xl-palaces"><span>六宫全表</span></div>
    <h2>一句话结论</h2><p>前顺后空、收尾落空。</p>
    <h2>5.2 七级评级：中下（52/100）</h2><p>七级评级：中下</p>
    <h2>应期</h2><p>三日内看近端动静。</p>
    <h2>趋吉避凶</h2><h3>趋吉</h3><ul><li>先谈后定</li></ul>
    <h3>避凶</h3><ul><li>不押当天兑现</li></ul>
    <h3>今日可行的一小步</h3><p>写下明日最要紧的一件事。</p>
    <h2>风险边界</h2><p>本报告只给走势参考，不给具体金额与承诺日期。</p>
    </body></html>"""
    xl_p = _write(tmp, "小六壬_盘面.html", html_doc)
    zr_p = _write(tmp, "择日_明日运势.md", ZR_MD)
    res = cross_report.build([xl_p, zr_p], out_prefix="多术互参_展卷",
                             question="明日运势如何", moment="2026-12-23 21:20", gate=True)
    html = open(res["html"], encoding="utf-8").read()
    CK.ck("展卷容器 xh-pan-scope", 'class="xh-pan-scope"' in html and 'data-src="xiaoliuren"' in html)
    CK.ck("展卷题头 / 读图注脚到位",
          'class="xh-pan-head"' in html and 'class="xh-pan-hint"' in html)
    CK.ck("原盘图嵌入（figure.pan-card xl-pan）", "pan-card pn-wheel6 xl-pan" in html and "xl-orbit" in html)
    CK.ck("本术图鉴嵌入（xl-steps / xl-palaces）", "xl-steps" in html and "xl-palaces" in html)
    CK.ck("展卷不再夹带额外盘眼文本", "xh-pan-essence" not in html and "小吉" in html)
    CK.ck("源样式已注入并作用域化", "xh-embed-css" in html and
          '.xh-pan-scope[data-src="xiaoliuren"] .xl-orbit' in html)
    md = open(res["md"], encoding="utf-8").read()
    CK.ck("底稿七章骨架", all(k in md for k in ("## 一、", "## 二、", "## 三、同题合读",
                                            "## 四、同题对勘与分歧裁定", "## 五、时机与宜忌",
                                            "## 六、结论总结", "## 七、风险边界")))
    CK.ck("底稿含对勘与分歧裁定", "对勘总表" in md and "分歧归因与裁定" in md)


def test_facts_meta(tmp):
    """cross-facts-v1：结构化事实抽取 + 单术报告 meta 读取 + 节奏三段。"""
    from util import cross_facts
    f = cross_facts.build_facts("梅花易数", MH_MD)
    CK.check("facts 评级", f["grade"], "中下")
    CK.check("facts 等级带", f["band"], "偏弱")
    CK.check("facts 方向", f["sign"], "中")
    CK.ck("facts 宜忌非空", bool(f["dimensions"]["yiji"]["宜"]) and bool(f["dimensions"]["yiji"]["忌"]))
    mh_r = MH_MD + "\n## 盘面\n本卦 天风姤 乾上·巽下\n互卦 乾为天\n变卦 天水讼\n"
    fr = cross_facts.build_facts("梅花易数", mh_r)
    rh = fr["dimensions"]["rhythm"]
    CK.check("梅花节奏三段", [(x["phase"], x["label"], x["tone"]) for x in rh],
             [("开头", "天风姤", "中"), ("中段", "乾为天", "吉"), ("收尾", "天水讼", "凶")])
    xl_r = XL_GOOD_MD + "\n月宫 小吉\n日宫 大安\n时宫 空亡\n"
    fx = cross_facts.build_facts("小六壬", xl_r)
    CK.check("小六壬节奏三段", [(x["phase"], x["label"], x["tone"]) for x in fx["dimensions"]["rhythm"]],
             [("开头", "小吉", "吉"), ("中段", "大安", "吉"), ("收尾", "空亡", "凶")])

    import json as _json
    meta = {"schema": "cross-facts-v1", "art": "小六壬", "question": "明日运势如何",
            "moment": "2026-12-23 21:20", "one_line": "元数据一句话", "grade": "中上",
            "score": "75", "confidence": "高", "sign": "吉", "band": "偏强",
            "basis": "元数据依据", "dimensions": {"rhythm": [], "yiji": {"宜": ["A"], "忌": ["B"]},
                                               "timing": "T", "risk": "R"},
            "step": "S", "pan_essence": [], "source": "md"}
    html_doc = ('<html><head><meta name="yaohu-cross-facts" content="%s"></head><body>'
                '<h1>小六壬断卦报告</h1><p>占期：2026-12-23 21:20</p>'
                '<p>问事：明日运势如何</p></body></html>'
                % _json.dumps(meta, ensure_ascii=False).replace('"', "&quot;"))
    p = _write(tmp, "小六壬_元数据.html", html_doc)
    r = cross_report.parse_source(p)
    CK.check("优先读 meta facts", r["facts_source"], "meta")
    CK.check("meta 评级", r["grade"], "中上")
    CK.check("meta 一句话", r["one_line"], "元数据一句话")


def test_dimensions(tmp):
    """五维融合：方向档位差 vs 一致；节奏收尾共识；问事/占时不一致拒收。"""
    from util import cross_facts
    mh_p = _write(tmp, "梅花_节奏.md",
                  MH_MD + "\n## 盘面\n本卦 天风姤 乾上·巽下\n互卦 乾为天\n变卦 天水讼\n")
    xl_p = _write(tmp, "小六壬_节奏.md", XL_GOOD_MD + "\n月宫 小吉\n日宫 大安\n时宫 空亡\n")
    zr_p = _write(tmp, "择日_明日运势.md", ZR_MD)
    reps = [cross_report.parse_source(p) for p in (mh_p, xl_p, zr_p)]
    f = cross_report.fuse(reps)
    dims = cross_report.fuse_dimensions(reps, f)
    CK.check("五维齐", [d["dim"] for d in dims],
             ["方向（等级带）", "节奏（三段）", "宜忌（趋避）", "时机（应期）", "风险"])
    CK.check("方向不同口径不比（细盘×粗档）", dims[0]["state"], "无同侧方向")
    CK.ck("节奏收尾共识", any("收尾同趋「凶」" in x for x in dims[1]["shared"]), str(dims[1]["shared"]))
    md = cross_report.compose_markdown(reps, f, dims)
    CK.ck("正文含维度信号对照", "维度信号对照" in md and "五维裁决" in md)
    CK.ck("正文含收尾共识", "收尾同趋「凶」" in md)

    # 同侧同口径、同向不同档 → 同向档位差（不能叫一致）
    mh_mid = _write(tmp, "梅花_中平.md",
                    MH_MD.replace("七级评级：中下", "七级评级：中平")
                    .replace("中下（51/100）", "中平（65/100）").replace("51/100", "65/100"))
    ly_mid = _write(tmp, "六爻_中下.md", MH_MD.replace("梅花", "六爻"))
    r1 = cross_report.parse_source(mh_mid)
    r2 = cross_report.parse_source(ly_mid)
    f2 = cross_report.fuse([r1, r2])
    CK.check("同向档位差总判", f2["verdict"], "同向档位差")
    d2 = cross_report.fuse_dimensions([r1, r2], f2)
    CK.check("方向维度档位差", d2[0]["state"], "档位差（并列）")

    # 问事不一致拒收；allow_mismatch 放行
    xl_diff = _write(tmp, "小六壬_别事.md", XL_GOOD_MD.replace("问事 | 明日运势如何", "问事 | 下周出行如何"))
    try:
        cross_report.build([mh_p, xl_diff], out_prefix="mismatch_q")
        CK.ck("问事不一致应拒绝", False)
    except ValueError as e:
        CK.ck("问事不一致被拒", "问事不一致" in str(e), str(e)[:50])
    # 占时不一致
    zr_diff = _write(tmp, "择日_别时.md", ZR_MD.replace("占期 | 2026-12-23 21:20", "占期 | 2026-12-23 22:30"))
    try:
        cross_report.build([mh_p, zr_diff], out_prefix="mismatch_t")
        CK.ck("占时不一致应拒绝", False)
    except ValueError as e:
        CK.ck("占时不一致被拒", "占时不一致" in str(e), str(e)[:50])
    res = cross_report.build([mh_p, xl_diff], out_prefix="allow_mismatch", allow_mismatch=True, gate=False)
    CK.ck("allow_mismatch 放行", os.path.isfile(res["html"]))


def test_single_report_meta(tmp):
    """单术产线产出的 HTML 应带 yaohu-cross-facts meta。"""
    from util import report_adapter
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "examples", "厚解读", "02_梅花_厚解读.md")
    _md, html_p = report_adapter.emit_from_source("梅花", src, os.path.join(tmp, "mh_meta"), gate=False)
    html = open(html_p, encoding="utf-8").read()
    CK.ck("单术 HTML 带 yaohu-cross-facts", 'name="yaohu-cross-facts"' in html)


def test_p1_extras(tmp):
    """P1：证据引文摘录 / JSON 摘要 / 专项字段 / CSS 子集瘦身 / 异同对照板。"""
    from util import cross_facts
    q_text = MH_MD + """
## 四、原文依据

### 4.1 《易经》——体用总诀
> 「体克用，诸事吉；用克体，诸事凶。」
"""
    fq = cross_facts.build_facts("梅花易数", q_text)
    CK.ck("原文引文摘录", fq["quotes"] and fq["quotes"][0]["book"] == "易经"
          and "体克用" in fq["quotes"][0]["quote"], str(fq["quotes"]))
    bz = cross_facts.build_facts("八字", "大运 甲子起运，流年丙午\n前事 2018 年求学有成\n")
    CK.ck("命理专项（大运/前事）", bool(bz["lifetime"].get("dayun")) and bool(bz["lifetime"].get("retro")))
    cz = cross_facts.build_facts("测字", "## 盘面事实\n所测之字为「明」，日月相合，主光明。\n")
    CK.ck("无盘术说明摘录", "明" in cz.get("no_pan_note", ""), cz.get("no_pan_note", ""))
    tz = cross_facts.build_facts("投资占验", "3日 震荡偏弱\n5日 震荡偏弱\n10日 偏涨\n")
    CK.ck("投资五档摘要", "10日" in tz.get("windows", ""), tz.get("windows", ""))

    # 作用域化 CSS：按嵌入 DOM 实际类名保留规则（含变量/@media），改写进展卷作用域
    css = (".mh-pan{color:red}\n.zz-other{color:blue}\n"
           "@media(max-width:760px){.mh-pan{width:100%}.zz-other{display:none}}\n"
           "body{--wx-mu-c:#2F7A45}\n"
           "body[data-shufa=\"meihua\"] .mh-pan{color:green}")
    dom = '<figure class="pan-card mh-pan"><div class="mh-hexes">x</div></figure>'
    sub = cross_report._scoped_pan_css(css, "meihua", cross_report._dom_classes(dom))
    CK.ck("作用域 CSS 保留 mh- 与变量", ".mh-pan" in sub and "--wx-mu-c" in sub)
    CK.ck("作用域 CSS 剔除无关规则", ".zz-other" not in sub)
    CK.ck("选择器改写进展卷作用域", '.xh-pan-scope[data-src="meihua"] .mh-pan' in sub
          and 'body[data-shufa="meihua"]' not in sub)

    # 端到端：JSON 摘要 + 异同对照板/五维裁决板
    mh_p = _write(tmp, "梅花_节奏.md",
                  MH_MD + "\n## 盘面\n本卦 天风姤 乾上·巽下\n互卦 乾为天\n变卦 天水讼\n")
    zr_p = _write(tmp, "择日_明日运势.md", ZR_MD)
    res = cross_report.build([mh_p, zr_p], out_prefix="多术互参_板",
                             question="明日运势如何", moment="2026-12-23 21:20", gate=True)
    CK.ck("JSON 摘要落盘", os.path.isfile(res.get("json") or ""))
    import json as _json
    js = _json.load(open(res["json"], encoding="utf-8"))
    CK.check("JSON schema", js.get("schema"), "cross-report-v1")
    CK.ck("JSON 含维度与报告", len(js.get("dimensions") or []) == 5 and len(js.get("reports") or []) == 2)
    html = open(res["html"], encoding="utf-8").read()
    CK.ck("异同对照板在位", "xh-compare-board" in html and "xh-cmp" in html)
    CK.ck("五维裁决板在位", "xh-fusion-board" in html and "xh-vd" in html)


def main():
    tmp = tempfile.mkdtemp(prefix="xh_test_")
    old = os.environ.get("YAOHU_WORKPLACE")
    os.environ["YAOHU_WORKPLACE"] = os.path.join(tmp, "workplace")
    try:
        test_fusion(tmp)
        test_guards(tmp)
        test_build(tmp)
        test_html_input(tmp)
        test_embed_panels(tmp)
        test_facts_meta(tmp)
        test_dimensions(tmp)
        test_single_report_meta(tmp)
        test_p1_extras(tmp)
    finally:
        if old is None:
            os.environ.pop("YAOHU_WORKPLACE", None)
        else:
            os.environ["YAOHU_WORKPLACE"] = old
        shutil.rmtree(tmp, ignore_errors=True)
    return CK.finish("多术互参合并报告回归")


if __name__ == "__main__":
    raise SystemExit(main())
