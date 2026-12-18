# -*- coding: utf-8 -*-
"""天文学·星占盘面层（七政四余宿度 × 二十八宿分野 / 十二次）。

说明（诚实边界）：
- 星位黄经/宿度直接复用 `pan/qizheng.py` 的 PyEphem 天文精算（同一套天文基准，不另起算法）；
- 二十八宿 → 十二次 / 十二州（分野）采用通行分野表（《汉书·天文志》以来的星次分野系统）：
  角亢氐—寿星·兖州、房心—大火·豫州、尾箕—析木·幽州、斗牛女—星纪·扬州、
  虚危—玄枵·青州、室壁—娵訾·并州、奎娄胃—降娄·徐州、昴毕—大梁·冀州、
  觜参—实沈·益州、井鬼—鹑首·雍州、柳星张—鹑火·三河、翼轸—鹑尾·荆州；
- 本模块只给「星躔宿度 + 所属次/州」的盘面事实，断语仍须按古籍原文佐证，不在此硬断。

用法：
  from pan import tianwen
  r = tianwen.cast("2026-12-18 10:00")
  print(tianwen.format_output(r))
"""
from typing import Dict, Optional

# 二十八宿 → (十二次, 十二辰, 分野州, 分野国)
XIU_FENYE = {
    "角": ("寿星", "辰", "兖州", "郑"), "亢": ("寿星", "辰", "兖州", "郑"),
    "氐": ("寿星", "辰", "兖州", "郑"),
    "房": ("大火", "卯", "豫州", "宋"), "心": ("大火", "卯", "豫州", "宋"),
    "尾": ("析木", "寅", "幽州", "燕"), "箕": ("析木", "寅", "幽州", "燕"),
    "斗": ("星纪", "丑", "扬州", "吴越"), "牛": ("星纪", "丑", "扬州", "吴越"),
    "女": ("星纪", "丑", "扬州", "吴越"),
    "虚": ("玄枵", "子", "青州", "齐"), "危": ("玄枵", "子", "青州", "齐"),
    "室": ("娵訾", "亥", "并州", "卫"), "壁": ("娵訾", "亥", "并州", "卫"),
    "奎": ("降娄", "戌", "徐州", "鲁"), "娄": ("降娄", "戌", "徐州", "鲁"),
    "胃": ("降娄", "戌", "徐州", "鲁"),
    "昴": ("大梁", "酉", "冀州", "赵"), "毕": ("大梁", "酉", "冀州", "赵"),
    "觜": ("实沈", "申", "益州", "晋"), "参": ("实沈", "申", "益州", "晋"),
    "井": ("鹑首", "未", "雍州", "秦"), "鬼": ("鹑首", "未", "雍州", "秦"),
    "柳": ("鹑火", "午", "三河", "周"), "星": ("鹑火", "午", "三河", "周"),
    "张": ("鹑火", "午", "三河", "周"),
    "翼": ("鹑尾", "巳", "荆州", "楚"), "轸": ("鹑尾", "巳", "荆州", "楚"),
}


def _fenye_of(xiu_du_text: str) -> Dict:
    """宿度串（如「翼 10.72度」/「胃」）→ 分野信息。"""
    xiu = (xiu_du_text or "")[:1]
    fy = XIU_FENYE.get(xiu)
    if not fy:
        return {}
    return {"宿": xiu, "次": fy[0], "辰": fy[1], "州": fy[2], "国": fy[3]}


def cast(date_str: Optional[str] = None, lat: float = 39.9, lon: float = 116.4) -> Dict:
    """天文星占盘：七政四余宿度 + 日月躔宿 + 分野/十二次。"""
    from pan import qizheng
    import datetime as _dt
    dt = _dt.datetime.strptime(date_str, "%Y-%m-%d %H:%M") if date_str else _dt.datetime.now()
    qz = qizheng.qizheng_pan(dt.strftime("%Y-%m-%d %H:%M"), lat=lat, lon=lon)
    stars, fenye = {}, {}
    for sec in ("七政", "四余"):
        for name, v in (qz.get(sec) or {}).items():
            sd = v.get("宿度") or v.get("宿", "")
            stars[name] = {"宿度": sd, "宫": v.get("宫名", ""), "地支": v.get("地支", ""),
                           "状态": v.get("状态", "")}
            fy = _fenye_of(sd)
            if fy:
                fenye[name] = fy
    sun = stars.get("太阳", {})
    moon = stars.get("太阴", {})
    ri_chan = _fenye_of(sun.get("宿度", ""))
    yue_chan = _fenye_of(moon.get("宿度", ""))
    return {
        "时间": dt.strftime("%Y-%m-%d %H:%M"),
        "四柱": qz.get("农历四柱", ""),
        "地点": qz.get("地点", ""),
        "七政宿度": stars,
        "日月躔宿": {"太阳": ri_chan, "太阴": yue_chan},
        "分野": fenye,
        "口径": "星位宿度复用七政四余天文精算；宿→十二次/分野用通行分野表，只作盘面事实，断语须引古籍原文",
    }


def format_output(r: Dict) -> str:
    L = [f"【天文学·星占盘】{r.get('时间', '')}  四柱 {r.get('四柱', '')}", f"地点：{r.get('地点', '')}"]
    L.append("【七政四余宿度与分野】")
    for name, v in (r.get("七政宿度") or {}).items():
        fy = (r.get("分野") or {}).get(name) or {}
        fy_s = f"{fy.get('次', '')}次·{fy.get('州', '')}（{fy.get('国', '')}）" if fy else "—"
        L.append(f"  {name}：{v.get('宿度', '')}  {v.get('宫', '')}（{v.get('地支', '')}）  {fy_s}")
    R = r.get("日月躔宿") or {}
    if R.get("太阳"):
        L.append(f"【日躔】{R['太阳'].get('宿', '')}宿 → {R['太阳'].get('次', '')}次 / {R['太阳'].get('州', '')}")
    if R.get("太阴"):
        L.append(f"【月躔】{R['太阴'].get('宿', '')}宿 → {R['太阴'].get('次', '')}次 / {R['太阴'].get('州', '')}")
    L.append(f"口径：{r.get('口径', '')}")
    return "\n".join(L)


def pan_json(r: Dict) -> Dict:
    return {"schema": "tianwen-panfact-v1", **(r or {})}
