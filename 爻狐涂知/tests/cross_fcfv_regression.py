# -*- coding: utf-8 -*-
"""多术互参 P0–P3 回归（ArtBundle / pan_renderer / cross_fcfv --strict）。

覆盖：
  1. Phase 1 ArtBundle：组装、必填校验、评级校验、落盘；
  2. Phase 2 pan_renderer：选择器作用域化、DOM 匹配保留、不夹带自造文本；
  3. Phase 3 cross_fcfv --strict：合法统一厚解读通过；缺章 / 缺字段 /
     内部标签 / 甩锅占位 / 厚度不足 / 取典表缺行 必须拒绝。
"""
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import Checker, bootstrap  # noqa: E402

bootstrap()

from util import art_bundle, cross_fcfv, cross_report, pan_renderer  # noqa: E402

CK = Checker("P0-P3·")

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

## 四、原文依据

### 4.1 《易经》——体用总诀
> 「体克用，诸事吉；用克体，诸事凶。」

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

**一句话结论**：成日、青龙、月德，宜出行入宅，忌动土安床。

### 4.2 七级评级：中上（72/100）

七级评级：中上。综合 72/100。

## 四、原文依据

### 4.1 《协纪辨方书》——建除总诀
> 「成日百事吉，宜出行入宅。」

## 六、应期

### 6.1 应期

当日辰时至午时为宜。

## 七、趋吉避凶

### 7.1 趋吉

- 辰时至午时办要紧事。

### 7.2 避凶

- 忌动土安床。

### 7.4 今日可行的一小步

明日巳时动身，事情办完即止。

## 风险边界

本报告只给当日宜忌与时辰参考，不给具体金额与承诺日期。
"""


def _write(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


def _rows(tmp):
    mh = cross_report.parse_source(_write(tmp, "梅花_明日运势.md", MH_MD))
    zr = cross_report.parse_source(_write(tmp, "择日_明日运势.md", ZR_MD))
    return [mh, zr]


def test_art_bundle(tmp, rows):
    b = art_bundle.from_report(rows[0])
    CK.check("ArtBundle schema", b.get("schema"), "art-bundle-v1")
    CK.ck("ArtBundle 引文带锚点",
          b["quotes"] and b["quotes"][0]["id"].endswith("-q1")
          and "体克用" in b["quotes"][0]["quote"], str(b["quotes"]))
    CK.ck("ArtBundle sha256", len(b.get("sha256") or "") == 64)
    CK.check("ArtBundle 单包校验", art_bundle.validate_bundle(b), [])

    broken = dict(b, grade="超吉")
    CK.ck("ArtBundle 非法评级被拒", any("评级非法" in e for e in art_bundle.validate_bundle(broken)))
    empty = dict(b)
    empty.pop("one_line")
    CK.ck("ArtBundle 缺字段被拒", any("one_line" in e for e in art_bundle.validate_bundle(empty)))
    try:
        art_bundle.validate_all([b])
        CK.ck("ArtBundle 单份入参被拒", False)
    except ValueError as e:
        CK.ck("ArtBundle 单份入参被拒", "至少需要 2 份" in str(e), str(e)[:40])
    try:
        art_bundle.validate_all([b, b])
        CK.ck("ArtBundle 重复入参被拒", False)
    except ValueError as e:
        CK.ck("ArtBundle 重复入参被拒", "重复入参" in str(e), str(e)[:40])

    out = art_bundle.save_bundles(os.path.join(tmp, "bundle.json"), [b, art_bundle.from_report(rows[1])])
    data = json.load(open(out, encoding="utf-8"))
    CK.check("ArtBundle 落盘条数", data.get("count"), 2)


def test_pan_renderer():
    sel = pan_renderer.scope_selector('body[data-shufa="xiaoliuren"] .xl-palaces', "xiaoliuren")
    CK.ck("作用域剥离 data-shufa", 'body[data-shufa="xiaoliuren"]' not in sel
          and '.xh-pan-scope[data-src="xiaoliuren"] .xl-palaces' in sel, sel)
    sel2 = pan_renderer.scope_selector("body .page figure.pan-card", "meihua")
    CK.ck("作用域剥离 body/.page 祖先链",
          ".page" not in sel2 and "figure.pan-card" in sel2, sel2)
    css = '.xl-palaces{color:red}\n.zz-unused{color:blue}\nbody{--fox:#c65f2e}'
    dom = '<figure class="pan-card xl-pan"><div class="xl-palaces">x</div></figure>'
    scoped = pan_renderer.scoped_pan_css(css, "xiaoliuren", pan_renderer.dom_classes(dom))
    CK.ck("DOM 匹配保留盘面规则", ".xl-palaces" in scoped and "--fox" in scoped)
    CK.ck("无关规则被剔除", ".zz-unused" not in scoped)
    scope_html = pan_renderer.render_scope_html("xiaoliuren", [dom])
    CK.ck("展卷只含原盘面 DOM",
          '<section class="xh-pan-scope" data-src="xiaoliuren">' in scope_html
          and '<div class="xh-pan-raw">' in scope_html
          and "xh-pan-essence" not in scope_html
          and "xh-pan-scope-cap" not in scope_html)


def test_validator(tmp, rows):
    fusion = cross_report.fuse(rows)
    dims = cross_report.fuse_dimensions(rows, fusion)
    md = cross_report.compose_markdown(rows, fusion, dims,
                                       question="明日运势如何", moment="2026-12-23 21:20")
    CK.check("合法统一厚解读通过 strict", cross_fcfv.validate_draft(md, rows, fusion, dims), [])
    CK.ck("统一厚解读七章骨架", "## 三、同题合读" in md and "### 4.1 对勘总表" in md)
    CK.ck("4.1 对勘表按术列行", "| 梅花 |" in md and "| 择日 |" in md and "共题" in md)

    # 缺章节
    bad = md.replace("## 四、同题对勘与分歧裁定", "## 四、对勘")
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("缺章节被拒", any("缺章节" in e for e in errs), str(errs[:2]))

    # 缺盘图分卷
    bad = md.replace("### 2.1 梅花盘图", "### 2.1 梅花")
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("缺盘图分卷被拒", any("盘图分卷" in e for e in errs), str(errs[:2]))

    # 盘图分卷既无原盘图也未说明无盘
    bad = md.replace("本术无原盘图", "本术有盘", 1)
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("盘图占位缺失被拒", any("既无原盘图占位" in e for e in errs), str(errs[:2]))

    # 五维缺某术逐术行
    bad = md.replace("- **梅花**：", "- **梅花x**：", 1)
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("五维缺逐术行被拒", any("缺 梅花 的逐术行" in e for e in errs), str(errs[:2]))

    # 内部标签
    bad = md + "\n[代码] 残留\n"
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("内部标签被拒", any("内部标签" in e for e in errs))

    # 甩锅占位
    bad = md + "\n依据：见本术分册的盘面事实与原文依据。\n"
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("甩锅占位被拒", any("空占位" in e for e in errs))

    # 模板占位符
    bad = md + "\n{{question}}\n"
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("模板占位符被拒", any("{{" in e for e in errs))

    # 取典引文未落正文
    bad = md.replace("体克用，诸事吉；用克", "体用总诀（缺引文）")
    errs = cross_fcfv.validate_draft(bad, rows, fusion, dims)
    CK.ck("原文引文缺行被拒", any("原文引文未落正文" in e for e in errs), str(errs[:2]))

    # 过短（总厚度不足）
    errs = cross_fcfv.validate_draft("# 多术互参报告\n\n短\n", rows, fusion, dims)
    CK.ck("厚度不足/缺章被拒", len(errs) >= 3)

    # assert_strict 抛错
    try:
        cross_fcfv.assert_strict("# 空\n", rows, fusion, dims)
        CK.ck("assert_strict 拒绝残缺底稿", False)
    except ValueError as e:
        CK.ck("assert_strict 拒绝残缺底稿", "cross_fcfv_test --strict 未通过" in str(e))


def main():
    tmp = tempfile.mkdtemp(prefix="xh_fcfv_")
    old = os.environ.get("YAOHU_WORKPLACE")
    os.environ["YAOHU_WORKPLACE"] = os.path.join(tmp, "workplace")
    try:
        rows = _rows(tmp)
        test_art_bundle(tmp, rows)
        test_pan_renderer()
        test_validator(tmp, rows)
    finally:
        if old is None:
            os.environ.pop("YAOHU_WORKPLACE", None)
        else:
            os.environ["YAOHU_WORKPLACE"] = old
        shutil.rmtree(tmp, ignore_errors=True)
    return CK.finish("多术互参 P0–P3 回归")


if __name__ == "__main__":
    raise SystemExit(main())
