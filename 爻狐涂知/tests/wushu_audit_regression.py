# -*- coding: utf-8 -*-
"""五术盘面层补齐回归（六爻／梅花／小六壬／择日／风水）。

守护 2026-12-18 回查古籍后补齐的字段：
- 六爻：卦位（八宫游魂归魂）、卦身（《易隐》起月卦身法）、卦体（六合/六冲）、
  反吟伏吟（《易隐》反吟卦目 + 六爻地支全冲/全同）、日冲分暗动/日破、月建旺衰；
- 梅花：pan_json 分析含 外应取象（体卦八卦取象）；
- 小六壬：pan_json 含 掌位／口诀（[其他] 小六壬.txt 原文）；
- 择日：日冲生肖、日禄；
- 风水：坐向解析兼容「子山午向」等二十四山写法（修复宅型/东西宅/游年九星落空）。

运行: python tests/wushu_audit_regression.py
"""
import os
import sys
import datetime

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "libs")
sys.path.insert(0, LIB)

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from pan import najia, meihua, xiaoliuren, zeri, fengshui


def main():
    ok = True

    # 1. 六爻
    r = najia.zhuang("地山谦", "山地剥", [], "戊午", "甲寅")
    c6 = (r.get("卦位") == "五世卦" and "卦身" in r and r.get("反吟伏吟", "").startswith("反吟")
          and isinstance(r.get("卦体"), list))
    r2 = najia.zhuang("乾为天", "巽为风", [1], "甲午", "壬午")
    c6b = "六冲卦" in (r2.get("卦体") or []) and "反吟" in (r2.get("反吟伏吟") or "")
    keys6 = {"日冲", "旺衰"} <= set(r["六爻"][0].keys())
    print(f"  {'✓' if c6 and c6b and keys6 else '✗'} 六爻：卦位/卦身/卦体/反吟伏吟/日冲(暗动日破)/月建旺衰")
    ok = ok and c6 and c6b and keys6

    # 2. 梅花 外应取象入 pan_json
    m = meihua.cast_time(datetime.datetime(2001, 9, 22, 4, 0))
    pj = meihua.pan_json(m)
    cm = bool(pj.get("分析", {}).get("外应取象", {}).get("方位"))
    print(f"  {'✓' if cm else '✗'} 梅花：pan_json 分析含外应取象（{pj.get('分析', {}).get('外应取象', {}).get('方位', '—')}）")
    ok = ok and cm

    # 3. 小六壬 掌位/口诀
    x = xiaoliuren.pan_json("大安", xiaoliuren.cast_detail(None, 2026, 11, 10, 5))
    cx = bool(x.get("掌位")) and x.get("口诀", "").startswith("大安事事昌")
    print(f"  {'✓' if cx else '✗'} 小六壬：掌位={x.get('掌位', '—')} · 口诀已入盘面")
    ok = ok and cx

    # 4. 择日 日冲生肖/日禄
    z = zeri.get_day_summary(2026, 12, 18, "婚嫁", 10)
    cz = z.get("日冲生肖", "").startswith("申猴") and z.get("日禄") == "巳"
    print(f"  {'✓' if cz else '✗'} 择日：日冲生肖={z.get('日冲生肖', '—')} · 日禄={z.get('日禄', '—')}")
    ok = ok and cz

    # 5. 风水 坐向解析
    f = fengshui.fengshui_pan(1990, "子山午向", "男")
    cf = f.get("宅型") == "坎宅" and f.get("东西宅") == "东四宅" and len(f.get("游年九星") or {}) == 8
    f2 = fengshui.fengshui_pan(1990, "坐北朝南", "男")
    cf2 = f2.get("宅型") == "坎宅"
    print(f"  {'✓' if cf and cf2 else '✗'} 风水：坐向解析 子山午向→{f.get('宅型')}／{f.get('东西宅')}／游年九星{len(f.get('游年九星') or {})} 项")
    ok = ok and cf and cf2

    # 6. 风水 玄空飞星（三元九运·下卦）
    xk = f.get("玄空飞星") or {}
    cxk = (xk.get("可用") and xk.get("元运") == f"{fengshui.get_sanyuan_yun(xk['公历年'])}运"
           and len(xk.get("运盘") or {}) == 9 and len(xk.get("山盘") or {}) == 8
           and len(xk.get("向盘") or {}) == 8 and xk.get("格局"))
    xk2026 = fengshui.get_xuan_kong_fei_xing(2026, "子山午向")
    cxk2 = xk2026.get("元运") == "9运" and xk2026.get("山星到坐") == 9 and xk2026.get("向星到向") == 9
    print(f"  {'✓' if cxk and cxk2 else '✗'} 玄空飞星：2026 子山午向 {xk2026.get('元运')} · "
          f"{xk2026.get('格局')}（山星到坐{xk2026.get('山星到坐')}／向星到向{xk2026.get('向星到向')}）")
    ok = ok and cxk and cxk2

    print(f"\n结果: {'通过' if ok else '失败'}（五术盘面层补齐：六爻/梅花/小六壬/择日/风水）")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
