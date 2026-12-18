# -*- coding: utf-8 -*-
"""八字神煞全量回归（52 神煞 7 类）：库完整性 + 典型盘命中 + 查法修正项。

守护：
1. SHEN_SHA_DB 与 SHEN_SHA_CATEGORIES 双向一致、条目均含 含义/吉凶；
2. 辛巳 丁酉 戊子 甲寅（2001-09-22 04:00 男）逐条命中与落柱定位
   （含旧版漏判的 福星贵人／流霞／月德贵人藏干／劫煞／九丑／童子煞／隔角／披麻／勾绞／八专／太极贵人）；
3. 旧版错表修正项：天赦四日、红艳壬日子、八专表、学堂词馆纳音表、九丑十日；
4. 未命中清单 = 库内未命中条目，统计数自洽。

运行: python tests/shensha_full_regression.py
"""
import os
import sys

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "libs")
sys.path.insert(0, LIB)

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from lunar_python import Solar
import shensha


def _hit_map(result):
    m = {}
    for cat in shensha.SHEN_SHA_CATEGORIES:
        for it in result.get(cat, []):
            m.setdefault(it["神煞"], []).extend(it["所在"])
    return m


def main():
    ok = True
    # 1. 库完整性
    all_names = [n for v in shensha.SHEN_SHA_CATEGORIES.values() for n in v]
    miss_def = [n for n in all_names if n not in shensha.SHEN_SHA_DB]
    miss_cat = [k for k in shensha.SHEN_SHA_DB if k not in all_names]
    bad_meta = [k for k, v in shensha.SHEN_SHA_DB.items()
                if not v.get("含义") or not v.get("吉凶") or not v.get("查法")]
    print(f"[神煞全量] 库条目 {len(shensha.SHEN_SHA_DB)} / 分类条目 {len(all_names)}")
    print(f"  {'✓' if not miss_def else '✗'} 分类→定义 无缺：{miss_def or '无'}")
    print(f"  {'✓' if not miss_cat else '✗'} 定义→分类 无缺：{miss_cat or '无'}")
    print(f"  {'✓' if not bad_meta else '✗'} 含义/吉凶/查法 元数据齐全：{bad_meta or '无'}")
    ok = ok and not miss_def and not miss_cat and not bad_meta

    # 2. 典型盘：辛巳 丁酉 戊子 甲寅
    b = Solar.fromYmdHms(2001, 9, 22, 4, 0, 0).getLunar().getEightChar()
    r = shensha.analyze(b, "男")
    hits = _hit_map(r)
    expect = {
        "太极贵人": ["时支寅"],
        "天德贵人": ["时支寅"],
        "月德贵人": ["年支巳藏庚"],
        "福星贵人": ["年支巳"],
        "学堂": ["年支巳", "时支寅"],
        "词馆": ["年支巳"],
        "禄神": ["年支巳"],
        "桃花": ["月支酉"],
        "驿马": ["时支寅"],
        "六秀": ["日柱戊子"],
        "将星": ["月支酉", "日支子"],
        "国印贵人": ["年支巳"],
        "九丑": ["日柱戊子"],
        "八专": ["时柱甲寅"],
        "飞刃": ["日支子"],
        "披头": ["月支酉"],
        "披麻": ["时支寅"],
        "劫煞": ["年支巳", "时支寅"],
        "勾绞煞": ["时支寅（绞）"],
        "隔角": ["时支寅（日支子隔一位）"],
        "流霞": ["年支巳"],
        "童子煞": ["日支子", "时支寅"],
        "天罗地网": ["年支巳（地网）"],
        "截路空亡": ["日支子"],
        "血刃": ["年支巳"],
        "孤虚": ["日支子"],
    }
    for name, want in expect.items():
        got = hits.get(name, [])
        good = got == want
        if not good:
            ok = False
        print(f"  {'✓' if good else '✗'} {name}：{'、'.join(got) if got else '（未命中）'}"
              + ("" if good else f"  ≠ 期望 {'、'.join(want)}"))
    # 不应命中项（旧版误报/查法过宽）
    for name in ("天乙贵人", "文昌", "羊刃", "金舆", "空亡", "红艳"):
        good = name not in hits
        if not good:
            ok = False
        print(f"  {'✓' if good else '✗'} {name} 不应命中：{'未命中' if good else '反而命中 ' + str(hits[name])}")

    # 2.5 未收录清单（诚实标注，不硬编）
    assert shensha.NOT_COLLECTED and all(v for v in shensha.NOT_COLLECTED.values())
    print(f"  ✓ 未收录清单 {len(shensha.NOT_COLLECTED)} 项（口径分歧/字形类/古籍残句）："
          + "、".join(shensha.NOT_COLLECTED.keys()))

    # 3. 旧版错表修正
    assert shensha.SHEN_SHA_DB["天赦"]["值"] == {"春": ["戊寅"], "夏": ["甲午"], "秋": ["戊申"], "冬": ["甲子"]}
    assert shensha.SHEN_SHA_DB["红艳"]["表"]["壬"] == "子"
    assert shensha.SHEN_SHA_DB["八专"]["值"] == ["甲寅", "乙卯", "丁未", "己未", "庚申", "辛酉", "戊戌", "癸丑"]
    assert shensha.SHEN_SHA_DB["学堂"]["纳音表"]["火"] == "寅"
    assert shensha.SHEN_SHA_DB["词馆"]["纳音表"]["火"] == "巳"
    assert len(shensha.SHEN_SHA_DB["九丑"]["值"]) == 10
    print("  ✓ 修正项：天赦/红艳壬/八专/学堂词馆纳音/九丑 表值符合《神峰通考》口径")

    # 4. 统计自洽 + 未命中
    cat_total = sum(len(r[k]) for k in shensha.SHEN_SHA_CATEGORIES)
    good = (cat_total == r["总数"] and r["库总数"] == len(all_names)
            and len(r["未命中"]) == len(all_names) - len({it["神煞"] for k in shensha.SHEN_SHA_CATEGORIES for it in r[k]}))
    print(f"  {'✓' if good else '✗'} 统计自洽：命中 {r['总数']} 条 / 库 {r['库总数']} 条 / 未命中 {len(r['未命中'])} 条")
    ok = ok and good
    print(f"  命中明细：吉神 {r['吉神数']} · 特殊格局 {r['特殊格局数']} · 凶煞 {r['凶煞数']}")

    print(f"\n结果: {'通过' if ok else '失败'}（神煞全量库 + 典型盘逐条落柱 + 错表修正 + 统计自洽）")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
