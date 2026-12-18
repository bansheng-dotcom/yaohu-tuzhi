# -*- coding: utf-8 -*-
"""四术盘面层补齐回归（大六壬／奇门／太乙／金口诀）。

守护 2026-12-18 回查后补齐字段：
- 大六壬：旬首、旬空、三传遁干（《六壬大全》旬遁法，空亡两支无遁干）；
- 奇门：時家奇門 暗干入盘面（此前只打印不进 JSON）、九星还原天芮（芮·禽）；
- 金口诀：旬空、驿马 及四位逐位空亡/驿马标记（《六壬神课金口诀古本》）；
- 太乙：盘面顶层键 ≥100（kintaiyi 引擎全量接线无缺失）。

运行: python tests/sishu_audit_regression.py
"""
import os
import sys
import datetime
import io
import contextlib

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "libs")
sys.path.insert(0, LIB)

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

from pan import liuren, qimen, jinkoujue, taiyi

_DT = datetime.datetime(2026, 12, 18, 10, 0)


def main():
    ok = True
    with contextlib.redirect_stdout(io.StringIO()):
        lr = liuren.cast(_DT)
        qm = qimen.cast(_DT)
        jk = jinkoujue.cast(_DT)
        ty = taiyi.cast(_DT)

    # 1. 大六壬：旬首/旬空/三传遁干
    dg = lr["三传遁干"]
    c_lr = (bool(lr.get("旬首")) and bool(lr.get("旬空")) and len(dg) == 3
            and all("遁干" in v and "空亡" in v for v in dg.values())
            and sum(1 for v in dg.values() if v["遁干"]) >= 1)
    print(f"  {'✓' if c_lr else '✗'} 大六壬：旬首={lr.get('旬首')} 旬空={lr.get('旬空')} 三传遁干="
          + "/".join(f"{k}:{v['遁干'] or '空'}" for k, v in dg.items()))
    ok = ok and c_lr

    # 2. 奇门：暗干 / 九星还原
    sj = qm["時家奇門"]
    c_qm = bool(sj.get("暗干")) and isinstance(sj.get("暗干"), dict) and len(sj["暗干"]) == 9
    c_qm2 = isinstance(sj.get("九星还原"), dict) and len(sj.get("九星还原") or {}) >= 8
    print(f"  {'✓' if c_qm and c_qm2 else '✗'} 奇门：暗干 {len(sj.get('暗干') or {})} 宫入盘面 · "
          f"九星还原 {len(sj.get('九星还原') or {})} 项")
    ok = ok and c_qm and c_qm2

    # 3. 金口诀：旬空/驿马 + 四位标记
    four = jk["四位"]
    c_jk = (bool(jk.get("旬空")) and jk.get("驿马") in "子丑寅卯辰巳午未申酉戌亥"
            and all("空亡" in v and "驿马" in v for v in four.values()))
    print(f"  {'✓' if c_jk else '✗'} 金口诀：旬空={jk.get('旬空')} 驿马={jk.get('驿马')} "
          + " ".join(f"{k}{v['空亡']}{v['驿马']}" for k, v in four.items()))
    ok = ok and c_jk

    # 4. 太乙：全量键接线
    c_ty = len(ty) >= 100 and "釋格局" in ty and "局式" in ty and "太乙落宮" in ty
    print(f"  {'✓' if c_ty else '✗'} 太乙：盘面顶层 {len(ty)} 键（含局式/太乙落宫/释格局全量接线）")
    ok = ok and c_ty

    print(f"\n结果: {'通过' if ok else '失败'}（大六壬/奇门/金口诀补齐 + 太乙盘面层核验）")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
