# -*- coding: utf-8 -*-
"""紫微逐星对拍回归：zhiwei.py 排盘 vs py-iztro。

逐星对拍硬维度——主星名、四化（mutagen）、庙旺（brightness）——必须与 iztro 一致。
v2（2026-12-18）新增硬维度：命主／身主、长生十二神、博士十二神、岁前十二神、将前十二神、
全部杂曜（天刑/红鸾/天喜由本技能辅星层承载，比对时并入）。均为逐盘 × 12 宫逐宫对拍。

运行: python tests/ziwei_iztro_regression.py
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

from pan import zhiwei

_ZHI = "子丑寅卯辰巳午未申酉戌亥"

_TEST = [
    (1990, 5, 15, 8, 1), (1984, 2, 4, 12, 0), (2000, 11, 11, 6, 1),
    (1976, 8, 8, 20, 0), (1965, 3, 3, 3, 0), (1955, 1, 1, 11, 1),
    (1999, 9, 9, 9, 0), (1988, 12, 12, 23, 0),
]


def _norm_sihua(m):
    return (m or "") if m is not None else ""


def main():
    try:
        from py_iztro import Astro
    except ImportError:
        print("[紫微] 未安装 py-iztro，跳过逐星对拍（可选慢依赖）")
        return 0
    diff_name = diff_sihua = diff_bright = 0
    diff_zhuzhu = diff_shen = diff_zashi = 0
    detail = []
    for sy, sm, sd, hour, gender in _TEST:
        gm = "男" if gender else "女"
        t = (hour + 1) // 2 % 12
        md = Astro().by_solar(f"{sy}-{sm:02d}-{sd:02d}", t, gm).model_dump()
        iz = md["palaces"]
        pan = zhiwei.cast(sy, sm, sd, hour, gender)
        zw = pan["十二宫"]
        # 命主 / 身主
        if (pan.get("命主"), pan.get("身主")) != (md.get("soul"), md.get("body")):
            diff_zhuzhu += 1
            detail.append((sy, "命主身主", (md.get("soul"), md.get("body")),
                           (pan.get("命主"), pan.get("身主"))))
        iz_by = {p["earthly_branch"]: p for p in iz}
        zw_by = {p["支"]: p for p in zw}
        for z in _ZHI:
            ip, zp = iz_by[z], zw_by[z]
            ims = [(s["name"], s["brightness"], _norm_sihua(s["mutagen"])) for s in ip["major_stars"]]
            zms = [(n, b, _norm_sihua(m)) for n, b, m in zp["主星"]]
            if [n for n, b, m in ims] != [n for n, b, m in zms]:
                diff_name += 1
                detail.append((sy, z, "主星名", [n for n, b, m in ims], [n for n, b, m in zms]))
            if [m for n, b, m in ims] != [m for n, b, m in zms]:
                diff_sihua += 1
                detail.append((sy, z, "四化", ims, zms))
            if [b for n, b, m in ims] != [b for n, b, m in zms]:
                diff_bright += 1
                detail.append((sy, z, "庙旺", ims, zms))
            # 四组十二神
            for key, ik in (("长生", "changsheng12"), ("博士", "boshi12"),
                            ("岁前", "suiqian12"), ("将前", "jiangqian12")):
                if zp.get(key) != ip.get(ik):
                    diff_shen += 1
                    detail.append((sy, z, f"十二神·{key}", ip.get(ik), zp.get(key)))
            # 杂曜（本技能把天刑/红鸾/天喜放在辅星层，比对时并入）
            iz_adj = {s["name"] for s in ip["adjective_stars"]}
            zw_adj = set(zp.get("杂曜") or []) | (set(zp["辅星"]) & {"天刑", "红鸾", "天喜"})
            if iz_adj != zw_adj:
                diff_zashi += 1
                detail.append((sy, z, "杂曜", sorted(iz_adj - zw_adj), sorted(zw_adj - iz_adj)))

    print(f"[紫微] 逐星对拍 {len(_TEST)} 盘 × 12 宫：zhiwei vs py-iztro")
    print(f"  主星名差异: {diff_name}")
    print(f"  四化差异:   {diff_sihua}")
    print(f"  庙旺差异:   {diff_bright}")
    print(f"  命主/身主差异: {diff_zhuzhu}")
    print(f"  十二神差异: {diff_shen}（长生／博士／岁前／将前）")
    print(f"  杂曜差异:   {diff_zashi}")
    if detail:
        print(f"\n  差异明细（前 8 条）：")
        for row in detail[:8]:
            print(f"    {row}")

    fail = (diff_name or diff_sihua or diff_bright or diff_zhuzhu or diff_shen or diff_zashi)
    print(f"\n结果: {'失败' if fail else '通过'}（主星名/四化/庙旺/命主身主/十二神/杂曜 全维度与 iztro 一致）")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
