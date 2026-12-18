# -*- coding: utf-8 -*-
"""天文学 / 相术 盘面层回归。

- 天文学：复用七政四余天文精算输出七政四余宿度 + 二十八宿分野/十二次；校验 11 星宿度齐全、
  日月躔宿可判、分野映射合法（宿→次/州）。
- 相术：结构化基础盘（十二宫/三停/五官/五行形人/边界），校验条目数与形人判定。

运行: python tests/tianwen_xiangshu_regression.py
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

from pan import tianwen, xiangshu


def main():
    ok = True
    r = tianwen.cast("2026-12-18 10:00")
    ok_a = (len(r["七政宿度"]) == 11 and len(r["日月躔宿"]["太阳"]) == 5
            and len(r["日月躔宿"]["太阴"]) == 5 and all("州" in v for v in r["分野"].values())
            and bool(r["四柱"]))
    print(f"  {'✓' if ok_a else '✗'} 天文学：七政四余 {len(r['七政宿度'])} 星宿度；"
          f"日躔{r['日月躔宿']['太阳'].get('宿')}宿({r['日月躔宿']['太阳'].get('次')}次·{r['日月躔宿']['太阳'].get('州')})；"
          f"月躔{r['日月躔宿']['太阴'].get('宿')}宿({r['日月躔宿']['太阴'].get('次')}次·{r['日月躔宿']['太阴'].get('州')})")
    ok = ok and ok_a

    x = xiangshu.cast({"五行形人": "金"})
    ok_b = (len(x["十二宫"]) == 12 and len(x["三停"]) == 3 and len(x["五官"]) == 5
            and len(x["五行形人"]) == 5 and x.get("形人判定", {}).get("五行") == "金"
            and x["边界"]["可断"] and x["边界"]["不可断"])
    print(f"  {'✓' if ok_b else '✗'} 相术：十二宫 {len(x['十二宫'])} · 三停 {len(x['三停'])} · "
          f"五官 {len(x['五官'])} · 五行形人 {len(x['五行形人'])} · 形人判定={x.get('形人判定', {}).get('五行')}")
    ok = ok and ok_b

    print(f"\n结果: {'通过' if ok else '失败'}（天文学星占盘面层 + 相术结构化基础盘）")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
